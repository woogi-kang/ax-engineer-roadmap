"""National Tax Service (국세청) business registration status connector."""

from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request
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

# Fictional companies. The last (check) digit is wrong on purpose so no number matches a real business.
REPLAY_NTS_STATUS: dict[str, dict[str, Any]] = {
    "2118812345": {
        "b_no": "2118812345",
        "company_name": "(주)한빛시스템즈",
        "b_stt": "계속사업자",
        "b_stt_cd": "01",
        "tax_type": "부가가치세 일반과세자",
        "end_dt": "",
        "utcc_yn": "N",
    },
    "1208198765": {
        "b_no": "1208198765",
        "company_name": "(주)세움데이터",
        "b_stt": "휴업자",
        "b_stt_cd": "02",
        "tax_type": "부가가치세 일반과세자",
        "end_dt": "",
        "utcc_yn": "N",
    },
    "3148654320": {
        "b_no": "3148654320",
        "company_name": "(주)구일엔지니어링",
        "b_stt": "폐업자",
        "b_stt_cd": "03",
        "tax_type": "국세청에 등록되지 않은 사업자등록번호입니다.",
        "end_dt": "20251130",
        "utcc_yn": "N",
    },
}


def _clean_biz_no(raw: str) -> str:
    return re.sub(r"[^0-9]", "", raw)


class KrNtsBizConnector(BasePublicAPIConnector):
    """Connector for 국세청 사업자등록 상태조회 Open API."""

    connector_id = "kr_nts_biz"
    provider_name = "국세청 사업자등록 상태조회"
    description = "협력사·발주처 사업자등록번호의 계속/휴업/폐업 상태 및 과세유형 검증"
    env_key = "DATA_GO_KR_SERVICE_KEY"
    official_endpoint = "https://api.odcloud.kr/api/nts-businessman/v1/status"

    def _normalize(self, item: dict[str, Any]) -> PublicAPIRecord:
        b_no = str(item.get("b_no", ""))
        formatted_no = (
            f"{b_no[:3]}-{b_no[3:5]}-{b_no[5:]}" if len(b_no) == 10 else b_no
        )
        status = str(item.get("b_stt", "미등록")) or "미등록"
        tax_type = str(item.get("tax_type", "확인 불가"))
        end_dt = str(item.get("end_dt", ""))
        company = str(item.get("company_name", "")).strip()
        label = f"{company} ({formatted_no})" if company else formatted_no
        risk_flag = "정상" if item.get("b_stt_cd") == "01" else "계약 주의(휴·폐업/미등록)"
        summary = f"상태: {status} | 과세유형: {tax_type} | 판정: {risk_flag}"
        if end_dt:
            summary += f" | 폐업일: {end_dt}"
        return PublicAPIRecord(
            record_id=b_no or "unknown",
            title=label,
            summary=summary,
            citation=f"[국세청 사업자상태조회 {formatted_no}]",
            fields={
                "b_no": b_no,
                "formatted_b_no": formatted_no,
                "b_stt": status,
                "b_stt_cd": item.get("b_stt_cd", ""),
                "tax_type": tax_type,
                "end_dt": end_dt,
                "risk_flag": risk_flag,
            },
        )

    def replay_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        q_stripped = query.strip()
        if not q_stripped:
            return [
                self._normalize(item)
                for item in list(REPLAY_NTS_STATUS.values())[:limit]
            ]

        digits = _clean_biz_no(q_stripped)
        if digits and digits in REPLAY_NTS_STATUS:
            return [self._normalize(REPLAY_NTS_STATUS[digits])]

        q_lower = q_stripped.lower()
        matches = [
            item
            for item in REPLAY_NTS_STATUS.values()
            if q_lower in item.get("company_name", "").lower()
            or q_lower in item.get("b_stt", "").lower()
            or (digits and digits in item["b_no"])
        ]
        if matches:
            return [self._normalize(item) for item in matches[:limit]]

        # Unknown 10-digit number in replay mode mirrors live NTS unregistered response
        if len(digits) == 10:
            return [
                self._normalize(
                    {
                        "b_no": digits,
                        "b_stt": "",
                        "b_stt_cd": "",
                        "tax_type": "국세청에 등록되지 않은 사업자등록번호입니다.",
                        "end_dt": "",
                    }
                )
            ]
        return []

    def live_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        digits = _clean_biz_no(query)
        if len(digits) != 10:
            raise ValueError("국세청 Live 조회는 10자리 사업자등록번호가 필요합니다.")
        service_key = normalize_service_key(os.getenv(self.env_key, ""))
        url = f"{self.official_endpoint}?{urllib.parse.urlencode({'serviceKey': service_key})}"
        body = json.dumps({"b_no": [digits]}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        payload = fetch_json_response(req, provider_name=self.provider_name, timeout=10)
        if not isinstance(payload, dict):
            raise RuntimeError(
                f"{self.provider_name} Open API 응답 형식이 올바르지 않습니다(JSON 객체 필요)."
            )
        raw_items = payload.get("data", [])
        if isinstance(raw_items, dict):
            raw_items = [raw_items]
        if not isinstance(raw_items, list):
            return []
        return [
            self._normalize(item)
            for item in raw_items[:limit]
            if isinstance(item, dict)
        ]
