"""Korea Bizinfo (중소벤처기업부 기업마당) government support programs Open API connector."""

from __future__ import annotations

import os
import urllib.parse
import urllib.request
from typing import Any

if __package__ in (None, ""):
    from base import (  # type: ignore
        BasePublicAPIConnector,
        PublicAPIRecord,
        fetch_json_response,
    )
else:
    from .base import (
        BasePublicAPIConnector,
        PublicAPIRecord,
        fetch_json_response,
    )

REPLAY_BIZINFO_PROGRAMS: list[dict[str, Any]] = [
    {
        "pblancId": "PBLN_2026_000142",
        "pblancNm": "2026년 중소·중견기업 AI 전환(AX) 바우처 지원사업",
        "jrsdInsttNm": "과학기술정보통신부 · 정보통신산업진흥원(NIPA)",
        "pldirSportRealmLclasCodeNm": "기술",
        "reqstBeginEndDe": "20260401 ~ 20260529",
        "trgetNm": "사내 문서 AI·업무 자동화 솔루션을 도입하려는 국내 중소·중견기업",
        "bsnsSumryCn": "HWPX·PDF 사내 문서 AI 검색, 보고서 자동 생성 등 AX 솔루션 도입 비용 최대 2억원(자부담 20%) 지원",
        "keywords": ["AI", "AX", "문서", "HWPX", "바우처", "보고서", "자동화"],
    },
    {
        "pblancId": "PBLN_2026_000188",
        "pblancNm": "2026년 제조·건설 현장 도면·시방서 AI 판독 실증 지원사업",
        "jrsdInsttNm": "중소벤처기업부 · 중소기업기술정보진흥원",
        "pldirSportRealmLclasCodeNm": "기술",
        "reqstBeginEndDe": "20260410 ~ 20260612",
        "trgetNm": "도면·스캔·시방서 검토 자동화 및 ERP/PMS 연계를 추진하는 기업",
        "bsnsSumryCn": "비정형 도면·스캔 문서 전처리 및 사내 PMS/ERP 연계 AI 검토 워크플로우 구축 최대 3억원 지원",
        "keywords": ["시방서", "도면", "스캔", "PMS", "ERP", "건설", "제조", "계약"],
    },
    {
        "pblancId": "PBLN_2026_000215",
        "pblancNm": "2026년 클라우드·SaaS 기반 업무 자동화 도입 지원사업",
        "jrsdInsttNm": "한국지능정보사회진흥원(NIA)",
        "pldirSportRealmLclasCodeNm": "경영",
        "reqstBeginEndDe": "20260415 ~ 20260630",
        "trgetNm": "공공 API 연계 및 사내 업무 포털 전환을 추진하는 중소기업",
        "bsnsSumryCn": "클라우드 기반 업무 자동화·보안 권한 관리(ACL) 구축 비용 최대 8,000만원 지원",
        "keywords": ["클라우드", "권한", "ACL", "보안", "포털", "API"],
    },
]


class KrBizinfoConnector(BasePublicAPIConnector):
    """Connector for 기업마당(Bizinfo) 정부 지원사업 공고 Open API."""

    connector_id = "kr_bizinfo"
    provider_name = "기업마당 정부 지원사업"
    description = "중소·중견기업 대상 AX 바우처·AI 실증·클라우드 도입 등 정부 지원사업 공고 조회"
    env_key = "BIZINFO_API_KEY"
    official_endpoint = "https://www.bizinfo.go.kr/uss/rss/bizinfoApi.do"

    def _normalize(self, item: dict[str, Any]) -> PublicAPIRecord:
        program_id = str(item.get("pblancId", "N/A"))
        title = str(item.get("pblancNm", "지원사업명 미상"))
        agency = str(item.get("jrsdInsttNm", "소관기관 미상"))
        period = str(item.get("reqstBeginEndDe", "상시/미정"))
        summary_body = str(item.get("bsnsSumryCn", item.get("trgetNm", "")))
        return PublicAPIRecord(
            record_id=program_id,
            title=title,
            summary=f"소관: {agency} | 접수기간: {period} | {summary_body}",
            citation=f"[기업마당 지원사업 {program_id} · {agency}]",
            fields={
                "pblancId": program_id,
                "pblancNm": title,
                "jrsdInsttNm": agency,
                "reqstBeginEndDe": period,
                "trgetNm": item.get("trgetNm", ""),
                "bsnsSumryCn": summary_body,
            },
        )

    def replay_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        tokens = [t.lower() for t in query.strip().split() if t.strip()]
        if not tokens:
            return [self._normalize(item) for item in REPLAY_BIZINFO_PROGRAMS[:limit]]

        scored: list[tuple[int, dict[str, Any]]] = []
        for item in REPLAY_BIZINFO_PROGRAMS:
            keywords = item.get("keywords", [])
            haystack = " ".join(
                [
                    str(item["pblancNm"]),
                    str(item["jrsdInsttNm"]),
                    str(item["bsnsSumryCn"]),
                    " ".join(keywords),
                ]
            ).lower()
            score = sum(
                1
                for tok in tokens
                if tok in haystack or any(kw.lower() in tok for kw in keywords)
            )
            if score > 0:
                scored.append((score, item))
        if not scored:
            return []
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [self._normalize(item) for _, item in scored[:limit]]

    def live_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        api_key = os.getenv(self.env_key, "").strip()
        params = {
            "crtfcKey": api_key,
            "dataType": "json",
            "searchCnt": str(max(limit * 3, 15)),
        }
        url = f"{self.official_endpoint}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        payload = fetch_json_response(req, provider_name=self.provider_name, timeout=10)
        if not isinstance(payload, dict):
            raise RuntimeError(
                f"{self.provider_name} Open API 응답 형식이 올바르지 않습니다(JSON 객체 필요)."
            )

        raw_items = payload.get("jsonArray", [])
        if isinstance(raw_items, dict):
            raw_items = [raw_items]
        if not isinstance(raw_items, list):
            return []
        items = [it for it in raw_items if isinstance(it, dict)]

        q_tokens = [t.lower() for t in query.strip().split() if t.strip()]
        if q_tokens:
            items = [
                it
                for it in items
                if any(
                    tok in f"{it.get('pblancNm', '')} {it.get('bsnsSumryCn', '')}".lower()
                    for tok in q_tokens
                )
            ]
        return [self._normalize(item) for item in items[:limit]]
