"""Korea Public Procurement Service (나라장터 / G2B) bid notice connector."""

from __future__ import annotations

import os
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from typing import Any

if __package__ in (None, ""):
    from base import (  # type: ignore
        BasePublicAPIConnector,
        PublicAPIRecord,
        fetch_json_response,
        normalize_service_key,
    )
else:
    from .base import (
        BasePublicAPIConnector,
        PublicAPIRecord,
        fetch_json_response,
        normalize_service_key,
    )

REPLAY_G2B_NOTICES: list[dict[str, Any]] = [
    {
        "bidNtceNo": "20260415001-00",
        "bidNtceNm": "2026년 사내 문서 활용 AI 검색 및 HWPX 보고서 자동화 포털 구축",
        "dminsttNm": "한국디지털행정진흥원",
        "ntceKindNm": "등록공고",
        "asignBdgtAmt": "480000000",
        "bidClseDt": "2026-05-12 14:00",
        "cntrctCnclsMthdNm": "협상에 의한 계약",
        "required_keywords": ["HWPX", "권한", "최신본", "시방서", "지체상금", "AI", "문서"],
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
        "required_keywords": ["도면", "스캔", "OCR", "시방서", "계약서", "AI"],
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
        "required_keywords": ["ERP", "PMS", "API", "승인", "감사로그", "AX"],
        "key_notes": "사내 PMS/ERP 읽기·쓰기 권한 분리 및 HITL 결재 승인 이력 저장 요구",
    },
]


class KrG2BConnector(BasePublicAPIConnector):
    """Connector for 나라장터(G2B) 입찰공고 정보.

    Uses ``getBidPblancListInfoServcPPSSrch`` when a keyword (``bidNtceNm``) is supplied,
    and ``getBidPblancListInfoServc`` for unfiltered recent notices.
    """

    connector_id = "kr_g2b"
    provider_name = "조달청 나라장터(G2B)"
    description = "입찰공고번호·공고명·발주기관·배정예산·마감일 조회 (키워드 검색 시 PPSSrch 엔드포인트 사용)"
    env_key = "DATA_GO_KR_SERVICE_KEY"
    official_endpoint = (
        "https://apis.data.go.kr/1230000/ad/BidPublicInfoService/"
        "getBidPblancListInfoServc"
    )
    search_endpoint = (
        "https://apis.data.go.kr/1230000/ad/BidPublicInfoService/"
        "getBidPblancListInfoServcPPSSrch"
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
        if not tokens:
            return [self._normalize(item) for item in REPLAY_G2B_NOTICES[:limit]]

        scored: list[tuple[int, dict[str, Any]]] = []
        for item in REPLAY_G2B_NOTICES:
            keywords = item.get("required_keywords", [])
            haystack = " ".join(
                [
                    str(item["bidNtceNo"]),
                    str(item["bidNtceNm"]),
                    str(item["dminsttNm"]),
                    str(item.get("key_notes", "")),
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
        service_key = normalize_service_key(os.getenv(self.env_key, ""))
        end_dt = datetime.now()
        start_dt = end_dt - timedelta(days=14)
        keyword = query.strip()
        endpoint = self.search_endpoint if keyword else self.official_endpoint

        params = {
            "serviceKey": service_key,
            "pageNo": "1",
            "numOfRows": str(limit),
            "type": "json",
            "inqryDiv": "1",
            "inqryBgnDt": start_dt.strftime("%Y%m%d0000"),
            "inqryEndDt": end_dt.strftime("%Y%m%d2359"),
        }
        if keyword:
            params["bidNtceNm"] = keyword
        url = f"{endpoint}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        payload = fetch_json_response(req, provider_name=self.provider_name, timeout=10)
        if not isinstance(payload, dict):
            raise RuntimeError(
                f"{self.provider_name} Open API 응답 형식이 올바르지 않습니다(JSON 객체 필요)."
            )

        response_obj = payload.get("response")
        if not isinstance(response_obj, dict):
            raise RuntimeError(
                f"{self.provider_name} Open API 응답에 'response' 객체가 없습니다."
            )
        header = response_obj.get("header")
        if isinstance(header, dict):
            result_code = str(header.get("resultCode", "")).strip()
            if result_code and result_code != "00":
                result_msg = str(header.get("resultMsg", "알 수 없는 오류"))
                raise RuntimeError(
                    f"{self.provider_name} Open API 오류(code={result_code}): {result_msg}"
                )

        body = response_obj.get("body")
        if not isinstance(body, dict):
            return []
        raw_items = body.get("items")
        if not raw_items:
            return []

        items: list[Any]
        if isinstance(raw_items, dict):
            if "item" in raw_items:
                inner = raw_items["item"]
                if isinstance(inner, list):
                    items = inner
                elif isinstance(inner, dict):
                    items = [inner]
                else:
                    items = []
            else:
                items = [raw_items]
        elif isinstance(raw_items, list):
            items = raw_items
        else:
            items = []

        return [
            self._normalize(item)
            for item in items[:limit]
            if isinstance(item, dict)
        ]
