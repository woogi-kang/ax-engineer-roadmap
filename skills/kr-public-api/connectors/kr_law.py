"""Korea Ministry of Government Legislation (법제처 국가법령정보) Open API connector.

Endpoint distinction:
- ``lawSearch.do`` (`official_endpoint`): searches statute list metadata (법령ID, 법령일련번호 MST,
  법령명한글, 소관부처명, 시행일자).
- ``lawService.do`` (`article_endpoint`): retrieves full statute and article text (조문내용) for a
  specific statute MST/ID returned by ``lawSearch.do``.
"""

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

# Offline curated replay fixtures summarizing key statutory obligations.
# Live `lawSearch.do` returns statute list metadata; full article text requires `lawService.do`.
REPLAY_LAW_RECORDS: list[dict[str, Any]] = [
    {
        "법령ID": "001638",
        "법령명한글": "국가를 당사자로 하는 계약에 관한 법률 시행규칙",
        "소관부처명": "재정경제부",
        "시행일자": "20261210",
        "조문번호": "제75조",
        "핵심요지": (
            "지체상금률 기준을 규정하며, 용역 계약(물품 수리·가공·대여, 용역 및 기타)의 경우 "
            "지체일수당 1000분의 1.25(0.125%)를 적용한다."
        ),
        "keywords": ["지체상금", "지체상금률", "시방서", "계약", "입찰", "용역"],
    },
    {
        "법령ID": "011357",
        "법령명한글": "개인정보 보호법",
        "소관부처명": "개인정보보호위원회",
        "시행일자": "20250915",
        "조문번호": "제29조",
        "핵심요지": (
            "개인정보처리자는 개인정보가 분실·도난·유출·위조·변조 또는 훼손되지 아니하도록 "
            "내부 관리계획 수립, 접근권한 관리, 암호화, 접속기록 보관 등 안전성 확보에 필요한 "
            "기술적·관리적 및 물리적 조치를 하여야 한다."
        ),
        "keywords": ["권한", "ACL", "열람", "개인정보", "보안", "감사로그", "접속기록", "암호화", "안전조치"],
    },
    {
        "법령ID": "009308",
        "법령명한글": "전자정부법",
        "소관부처명": "행정안전부",
        "시행일자": "20250701",
        "조문번호": "제50조",
        "핵심요지": (
            "행정안전부장관은 행정업무의 효율적 처리와 상호운용성 확보를 위하여 "
            "행정기관등이 사용하는 전자문서·행정코드·정보시스템 등 행정업무 처리에 필요한 "
            "표준을 정하여 고시할 수 있다."
        ),
        "keywords": ["문서", "표준", "표준화", "전자문서", "상호운용성", "공공", "행정"],
    },
]


class KrLawConnector(BasePublicAPIConnector):
    """Connector for 법제처 국가법령정보 Open API.

    ``official_endpoint`` (``lawSearch.do``) queries statute list metadata.
    ``article_endpoint`` (``lawService.do``) fetches individual article text by MST/ID.
    """

    connector_id = "kr_law"
    provider_name = "법제처 국가법령정보"
    description = "법령 목록 메타데이터(lawSearch.do) 조회 및 조문 원문(lawService.do) 연계"
    env_key = "LAW_GO_KR_OC"
    official_endpoint = "https://www.law.go.kr/DRF/lawSearch.do"
    article_endpoint = "https://www.law.go.kr/DRF/lawService.do"

    @classmethod
    def build_article_url(cls, mst_or_id: str, oc_id: str) -> str:
        """Build the ``lawService.do`` URL to fetch full article text for a statute MST."""
        params = {
            "OC": oc_id,
            "target": "law",
            "type": "JSON",
            "MST": mst_or_id,
        }
        return f"{cls.article_endpoint}?{urllib.parse.urlencode(params)}"

    def _normalize(self, item: dict[str, Any]) -> PublicAPIRecord:
        law_id = str(item.get("법령ID", item.get("법령일련번호", "N/A")))
        mst = str(item.get("법령일련번호", "")).strip()
        name = str(item.get("법령명한글", "법령명 미상"))
        ministry = str(item.get("소관부처명", "관계부처"))
        eff_date = str(item.get("시행일자", ""))
        article = str(item.get("조문번호", "")).strip()
        summary_body = str(
            item.get(
                "핵심요지",
                f"{ministry} 소관 · 시행일 {eff_date} (조문 원문 조회는 lawService.do 사용)",
            )
        )
        article_suffix = f" {article}" if article else ""
        fields: dict[str, Any] = {
            "law_id": law_id,
            "law_name": name,
            "ministry": ministry,
            "effective_date": eff_date,
            "article": article,
            "key_summary": summary_body,
            "endpoint_scope": "lawSearch.do (list metadata); full article text via lawService.do",
        }
        if mst:
            fields["mst"] = mst
        return PublicAPIRecord(
            record_id=law_id,
            title=f"{name}{article_suffix}",
            summary=f"소관: {ministry} | 시행일: {eff_date} | {summary_body}",
            citation=f"[법제처 {name}{article_suffix} · 시행 {eff_date}]",
            fields=fields,
        )

    def replay_search(self, query: str, limit: int = 5) -> list[PublicAPIRecord]:
        tokens = [t.lower() for t in query.strip().split() if t.strip()]
        if not tokens:
            return [self._normalize(item) for item in REPLAY_LAW_RECORDS[:limit]]

        scored: list[tuple[int, dict[str, Any]]] = []
        for item in REPLAY_LAW_RECORDS:
            keywords = item.get("keywords", [])
            haystack = " ".join(
                [
                    str(item["법령명한글"]),
                    str(item["조문번호"]),
                    str(item["핵심요지"]),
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
        """Search statute list metadata via ``lawSearch.do`` (article text requires ``lawService.do``)."""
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
        payload = fetch_json_response(req, provider_name=self.provider_name, timeout=10)
        if not isinstance(payload, dict):
            raise RuntimeError(
                f"{self.provider_name} Open API 응답 형식이 올바르지 않습니다(JSON 객체 필요)."
            )

        law_search = payload.get("LawSearch")
        if not isinstance(law_search, dict):
            return []
        laws = law_search.get("law", [])
        if isinstance(laws, dict):
            laws = [laws]
        if not isinstance(laws, list):
            return []
        return [
            self._normalize(item)
            for item in laws[:limit]
            if isinstance(item, dict)
        ]
