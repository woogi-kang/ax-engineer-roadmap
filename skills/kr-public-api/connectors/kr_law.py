"""Korea Ministry of Government Legislation (법제처 국가법령정보) Open API connector."""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from typing import Any

if __package__ in (None, ""):
    from base import BasePublicAPIConnector, PublicAPIRecord  # type: ignore
else:
    from .base import BasePublicAPIConnector, PublicAPIRecord

REPLAY_LAW_RECORDS: list[dict[str, Any]] = [
    {
        "법령ID": "001638",
        "법령명한글": "국가를 당사자로 하는 계약에 관한 법률 시행규칙",
        "소관부처명": "기획재정부",
        "시행일자": "20260101",
        "조문번호": "제75조",
        "핵심요지": "용역 계약의 지체상금률은 원칙적으로 1000분의 1.25(0.125%)를 적용하며, 특수조건으로 상향할 경우 사유와 산정 근거를 명확히 해야 함",
        "keywords": ["지체상금", "지체상금률", "시방서", "계약", "입찰", "용역"],
    },
    {
        "법령ID": "011357",
        "법령명한글": "개인정보 보호법",
        "소관부처명": "개인정보보호위원회",
        "시행일자": "20250915",
        "조문번호": "제29조",
        "핵심요지": "사내 문서 AI 검색·자동화 시스템은 접근권한(ACL) 관리, 접속기록 보관 및 개인정보 마스킹 등 안전조치 의무를 이행해야 함",
        "keywords": ["권한", "ACL", "열람", "개인정보", "보안", "감사로그", "AI"],
    },
    {
        "법령ID": "009308",
        "법령명한글": "전자정부법",
        "소관부처명": "행정안전부",
        "시행일자": "20250701",
        "조문번호": "제50조",
        "핵심요지": "행정기관 및 공공사업의 전자문서는 개방형 문서 표준(KS X 6101 HWPX 등)과 상호운용성 기준을 준수해 관리해야 함",
        "keywords": ["HWPX", "문서", "표준", "전자문서", "보고서", "공공"],
    },
]


class KrLawConnector(BasePublicAPIConnector):
    """Connector for 법제처 국가법령정보 Open API."""

    connector_id = "kr_law"
    provider_name = "법제처 국가법령정보"
    description = "계약법·개인정보보호법·전자정부법 등 관련 법령 및 조문 조회"
    env_key = "LAW_GO_KR_OC"
    official_endpoint = "https://www.law.go.kr/DRF/lawSearch.do"

    def _normalize(self, item: dict[str, Any]) -> PublicAPIRecord:
        law_id = str(item.get("법령ID", item.get("법령일련번호", "N/A")))
        name = str(item.get("법령명한글", "법령명 미상"))
        ministry = str(item.get("소관부처명", "관계부처"))
        eff_date = str(item.get("시행일자", ""))
        article = str(item.get("조문번호", "")).strip()
        summary_body = str(
            item.get("핵심요지", f"{ministry} 소관 · 시행일 {eff_date}")
        )
        article_suffix = f" {article}" if article else ""
        return PublicAPIRecord(
            record_id=law_id,
            title=f"{name}{article_suffix}",
            summary=f"소관: {ministry} | 시행일: {eff_date} | {summary_body}",
            citation=f"[법제처 {name}{article_suffix} · 시행 {eff_date}]",
            fields={
                "law_id": law_id,
                "law_name": name,
                "ministry": ministry,
                "effective_date": eff_date,
                "article": article,
                "key_summary": summary_body,
            },
        )

    def replay_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        tokens = [t.lower() for t in query.strip().split() if t.strip()]
        scored: list[tuple[int, dict[str, Any]]] = []
        for item in REPLAY_LAW_RECORDS:
            haystack = " ".join(
                [
                    str(item["법령명한글"]),
                    str(item["조문번호"]),
                    str(item["핵심요지"]),
                    " ".join(item.get("keywords", [])),
                ]
            ).lower()
            score = (
                sum(
                    1
                    for tok in tokens
                    if tok in haystack
                    or any(kw.lower() in tok for kw in item.get("keywords", []))
                )
                if tokens
                else 1
            )
            if score > 0:
                scored.append((score, item))
        if not scored:
            scored = [(1, item) for item in REPLAY_LAW_RECORDS]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [self._normalize(item) for _, item in scored[:limit]]

    def live_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        oc_id = os.getenv(self.env_key, "").strip()
        params = {
            "OC": oc_id,
            "target": "law",
            "type": "JSON",
            "display": str(limit),
            "query": query.strip() or "국가계약",
        }
        url = f"{self.official_endpoint}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            payload = json.loads(resp.read().decode("utf-8"))

        laws = payload.get("LawSearch", {}).get("law", [])
        if isinstance(laws, dict):
            laws = [laws]
        return [self._normalize(item) for item in laws[:limit]]
