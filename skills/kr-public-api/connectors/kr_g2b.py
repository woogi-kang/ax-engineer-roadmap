"""Korea Public Procurement Service (나라장터 / G2B) bid notice connector."""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from typing import Any

if __package__ in (None, ""):
    from base import BasePublicAPIConnector, PublicAPIRecord  # type: ignore
else:
    from .base import BasePublicAPIConnector, PublicAPIRecord

REPLAY_G2B_NOTICES: list[dict[str, Any]] = [
    {
        "bidNtceNo": "20260415001-00",
        "bidNtceNm": "2026년 사내 문서 활용 AI 검색 및 HWPX 보고서 자동화 포털 구축",
        "dminsttNm": "한국디지털행정진흥원",
        "ntceKindNm": "등록공고",
        "asignBdgtAmt": "480000000",
        "bidClseDt": "2026-05-12 14:00",
        "cntrctCnclsMthdNm": "협상에 의한 계약",
        "required_keywords": ["HWPX", "권한", "최신본", "시방서", "지체상금"],
        "key_notes": "열람 권한(ACL) 반영 검색, 최신본 관리, 지체상금률 0.15% 특수조건 포함",
    },
    {
        "bidNtceNo": "20260418042-00",
        "bidNtceNm": "공공 건설 시방서·도면 판독 AI 검토 지원 시스템 시범사업",
        "dminsttNm": "국토인프라안전관리공단",
        "ntceKindNm": "긴급공고",
        "asignBdgtAmt": "720000000",
        "bidClseDt": "2026-05-20 17:00",
        "cntrctCnclsMthdNm": "협상에 의한 계약",
        "required_keywords": ["도면", "스캔", "OCR", "시방서", "계약서"],
        "key_notes": "스캔 PDF·도면 전처리 및 조항별 근거 출처 표시 필수",
    },
    {
        "bidNtceNo": "20260422019-00",
        "bidNtceNm": "ERP·PMS 연계 전사 업무 자동화(AX) 에이전트 플랫폼 고도화",
        "dminsttNm": "한국산업기술정보원",
        "ntceKindNm": "등록공고",
        "asignBdgtAmt": "650000000",
        "bidClseDt": "2026-06-02 15:00",
        "cntrctCnclsMthdNm": "제한경쟁",
        "required_keywords": ["ERP", "PMS", "API", "승인", "감사로그"],
        "key_notes": "사내 PMS/ERP 읽기·쓰기 권한 분리 및 HITL 결재 승인 이력 저장 요구",
    },
]


class KrG2BConnector(BasePublicAPIConnector):
    """Connector for 나라장터(G2B) 입찰공고 정보."""

    connector_id = "kr_g2b"
    provider_name = "조달청 나라장터(G2B)"
    description = "입찰공고번호·공고명·발주기관·배정예산·마감일 조회"
    env_key = "DATA_GO_KR_SERVICE_KEY"
    official_endpoint = (
        "https://apis.data.go.kr/1230000/ad/BidPublicInfoService/"
        "getBidPblancListInfoServc"
    )

    def _normalize(self, item: dict[str, Any]) -> PublicAPIRecord:
        bid_no = str(item.get("bidNtceNo", "N/A"))
        title = str(item.get("bidNtceNm", "제목 없음"))
        org = str(item.get("dminsttNm", "미상"))
        budget_raw = str(item.get("asignBdgtAmt", "0"))
        try:
            budget_fmt = f"{int(budget_raw):,}원"
        except ValueError:
            budget_fmt = budget_raw
        close_dt = str(item.get("bidClseDt", "미정"))
        notes = str(item.get("key_notes", item.get("cntrctCnclsMthdNm", "")))
        return PublicAPIRecord(
            record_id=bid_no,
            title=title,
            summary=f"발주기관: {org} | 배정예산: {budget_fmt} | 마감: {close_dt} | {notes}",
            citation=f"[나라장터 공고 {bid_no} · {org}]",
            fields={
                "bidNtceNo": bid_no,
                "bidNtceNm": title,
                "dminsttNm": org,
                "asignBdgtAmt": budget_raw,
                "bidClseDt": close_dt,
                "cntrctCnclsMthdNm": item.get("cntrctCnclsMthdNm", ""),
                "key_notes": notes,
            },
        )

    def replay_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        tokens = [t.lower() for t in query.strip().split() if t.strip()]
        scored: list[tuple[int, dict[str, Any]]] = []
        for item in REPLAY_G2B_NOTICES:
            haystack = " ".join(
                [
                    str(item["bidNtceNo"]),
                    str(item["bidNtceNm"]),
                    str(item["dminsttNm"]),
                    str(item.get("key_notes", "")),
                    " ".join(item.get("required_keywords", [])),
                ]
            ).lower()
            score = sum(1 for tok in tokens if tok in haystack) if tokens else 1
            if score > 0:
                scored.append((score, item))
        if not scored:
            scored = [(1, item) for item in REPLAY_G2B_NOTICES]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [self._normalize(item) for _, item in scored[:limit]]

    def live_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        service_key = os.getenv(self.env_key, "").strip()
        end_dt = datetime.now()
        start_dt = end_dt - timedelta(days=14)
        params = {
            "serviceKey": service_key,
            "pageNo": "1",
            "numOfRows": str(limit),
            "type": "json",
            "inqryDiv": "1",
            "inqryBgnDt": start_dt.strftime("%Y%m%d0000"),
            "inqryEndDt": end_dt.strftime("%Y%m%d2359"),
        }
        if query.strip():
            params["bidNtceNm"] = query.strip()
        url = f"{self.official_endpoint}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            payload = json.loads(resp.read().decode("utf-8"))

        items = (
            payload.get("response", {})
            .get("body", {})
            .get("items", [])
        )
        if isinstance(items, dict):
            items = [items]
        return [self._normalize(item) for item in items[:limit]]
