"""Base abstractions and HTTP diagnostics for Korean public Open API connectors."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

_PERCENT_ENCODED_RE = re.compile(r"%[0-9A-Fa-f]{2}")


def normalize_service_key(raw_key: str) -> str:
    """Decode a percent-encoded data.go.kr service key once so urlencode never double-encodes it."""
    cleaned = raw_key.strip()
    if _PERCENT_ENCODED_RE.search(cleaned):
        return urllib.parse.unquote(cleaned)
    return cleaned


def extract_xml_error_detail(body: str) -> str | None:
    """Return a concise diagnostic string if an API response body is XML instead of JSON."""
    stripped = body.lstrip()
    if not stripped.startswith("<"):
        return None
    try:
        root = ET.fromstring(stripped)
    except ET.ParseError:
        return stripped[:240]

    interest = (
        "returnAuthMsg",
        "errMsg",
        "returnReasonCode",
        "resultMsg",
        "resultCode",
        "message",
    )
    found: dict[str, str] = {}
    for elem in root.iter():
        local = elem.tag.rsplit("}", 1)[1] if "}" in elem.tag else elem.tag
        if local in interest and elem.text and elem.text.strip():
            found.setdefault(local, elem.text.strip())
    if found:
        return " / ".join(f"{k}={v}" for k, v in found.items())
    root_name = root.tag.rsplit("}", 1)[1] if "}" in root.tag else root.tag
    return f"XML response <{root_name}>"


def fetch_json_response(
    req: urllib.request.Request,
    *,
    provider_name: str,
    timeout: int = 10,
) -> Any:
    """Execute a live Open API HTTP request and decode JSON with clear RuntimeError diagnostics."""
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_bytes = resp.read()
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")[:400]
        except Exception:
            err_body = ""
        xml_detail = extract_xml_error_detail(err_body)
        detail = xml_detail or err_body.strip() or str(exc.reason)
        raise RuntimeError(
            f"{provider_name} Open API HTTP {exc.code} 오류: {detail}"
        ) from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(
            f"{provider_name} Open API 네트워크 호출 실패: {exc}"
        ) from exc

    text = raw_bytes.decode("utf-8", errors="replace")
    xml_detail = extract_xml_error_detail(text)
    if xml_detail is not None:
        raise RuntimeError(
            f"{provider_name} Open API XML 오류 응답: {xml_detail}"
        )

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        snippet = text.strip()[:200]
        raise RuntimeError(
            f"{provider_name} Open API JSON 응답 파싱 실패: {exc} (응답 일부: {snippet})"
        ) from exc


@dataclass
class PublicAPIRecord:
    """Normalized record returned by any Korean public API connector."""

    record_id: str
    title: str
    summary: str
    citation: str
    fields: dict[str, Any] = field(default_factory=dict)


@dataclass
class ConnectorResponse:
    """Standardized envelope returned by connectors."""

    connector_id: str
    provider_name: str
    mode: str  # "replay" | "live"
    query: str
    fetched_at: str
    records: list[PublicAPIRecord]
    notice: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class BasePublicAPIConnector(ABC):
    """Abstract base class for pluggable public API connectors."""

    connector_id: str = ""
    provider_name: str = ""
    description: str = ""
    env_key: str = "DATA_GO_KR_SERVICE_KEY"
    official_endpoint: str = ""

    def has_live_key(self) -> bool:
        return bool(os.getenv(self.env_key, "").strip())

    def resolve_mode(self, requested_mode: str = "auto") -> str:
        req = (requested_mode or "auto").lower()
        if req == "replay":
            return "replay"
        if req == "live":
            if not self.has_live_key():
                raise ValueError(
                    f"'{self.connector_id}' Live 모드를 사용하려면 환경 변수 {self.env_key}가 필요합니다."
                )
            return "live"
        return "live" if self.has_live_key() else "replay"

    def search(self, query: str, mode: str = "auto", limit: int = 5) -> ConnectorResponse:
        effective_mode = self.resolve_mode(mode)
        fetched_at = datetime.now(timezone.utc).isoformat()
        if effective_mode == "live":
            records = self.live_search(query=query, limit=limit)
            notice = f"공식 Open API({self.official_endpoint}) 실시간 조회 결과"
        else:
            records = self.replay_search(query=query, limit=limit)
            notice = (
                f"Replay 샘플 데이터({self.env_key} 설정 시 공식 Open API Live 모드로 전환)"
            )
        return ConnectorResponse(
            connector_id=self.connector_id,
            provider_name=self.provider_name,
            mode=effective_mode,
            query=query,
            fetched_at=fetched_at,
            records=records[:limit],
            notice=notice,
        )

    @abstractmethod
    def replay_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        """Return realistic offline replay records matching the official API schema."""

    @abstractmethod
    def live_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        """Call the official public Open API using the configured service key."""
