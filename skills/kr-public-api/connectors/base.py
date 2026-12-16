"""Base abstractions for Korean public Open API connectors."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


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
