"""Cross-source AX review service: Internal Docs (ACL+Latest) + Mock PMS/ERP + Korean Public APIs."""

from __future__ import annotations

import re
from typing import Any

from .db import WorkbenchDB
from .retrieval import search_documents
from .skill_bridge import get_public_api_registry

PERCENT_RE = re.compile(r"지체상금률[^\d]*(\d+(?:\.\d+)?)%")


def _extract_penalty_rate(text: str) -> float | None:
    match = PERCENT_RE.search(text)
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def run_cross_review(
    db: WorkbenchDB,
    *,
    question: str,
    role: str = "staff",
    public_api_mode: str = "replay",
    vendor_biz_no: str | None = None,
) -> dict[str, Any]:
    """Run a grounded cross-review across internal docs, Mock PMS/ERP, and public APIs."""
    # 1. Governed internal document retrieval (Pre-Retrieval ACL + Latest version only)
    doc_result = search_documents(db, query=question, role=role, top_k=6, latest_only=True)

    # 2. Internal PMS/ERP lookup (also ACL-filtered)
    pms_records = db.list_pms_projects(role=role)

    # 3. Korean Public Open API connectors (kr_g2b, kr_nts_biz, kr_law, kr_bizinfo)
    api_registry = get_public_api_registry()
    g2b_res = api_registry.query_connector(
        "kr_g2b", query=question, mode=public_api_mode, limit=2
    )
    target_biz_no = vendor_biz_no or (
        pms_records[0]["vendor_biz_no"] if pms_records else "211-88-12345"
    )
    nts_res = api_registry.query_connector(
        "kr_nts_biz", query=target_biz_no, mode=public_api_mode, limit=2
    )
    law_res = api_registry.query_connector(
        "kr_law", query=question, mode=public_api_mode, limit=2
    )
    bizinfo_res = api_registry.query_connector(
        "kr_bizinfo", query=question, mode=public_api_mode, limit=2
    )

    findings: list[dict[str, str]] = []
    citations: list[str] = []

    # Analyze internal documents
    spec_rate: float | None = None
    policy_cap: float | None = None
    spec_citation = ""
    policy_citation = ""

    for hit in doc_result.hits:
        citations.append(hit["citation"])
        combined = hit["heading"] + " " + hit["content"] + " " + str(hit["tables"])
        rate = _extract_penalty_rate(combined)
        if hit["doc_family_id"] == "SPEC-AX-PORTAL" and rate is not None:
            spec_rate = rate
            spec_citation = hit["citation"]
        if hit["doc_family_id"] == "POLICY-CONTRACT-RISK" and rate is not None:
            policy_cap = rate
            policy_citation = hit["citation"]

    if spec_rate is not None and policy_cap is not None:
        if spec_rate > policy_cap:
            findings.append(
                {
                    "category": "계약 리스크 (사내 규정 충돌)",
                    "severity": "HIGH",
                    "detail": (
                        f"최신 시방서 지체상금률({spec_rate:.2f}%)이 "
                        f"사내 법무·계약 기준 상한({policy_cap:.2f}%)을 초과합니다. "
                        "입찰 전 발주처 질의 또는 임원 예외 승인이 필요합니다."
                    ),
                    "citation": f"{spec_citation}, {policy_citation}",
                }
            )
    elif spec_rate is not None and doc_result.excluded_by_acl > 0:
        findings.append(
            {
                "category": "열람 권한 안내 (ACL 경계)",
                "severity": "INFO",
                "detail": (
                    f"현재 역할('{role}')에서는 최신 시방서 지체상금률({spec_rate:.2f}%)만 조회되었습니다. "
                    f"열람 권한이 제한된 사내 규정 조항 {doc_result.excluded_by_acl}건이 제외되어 "
                    "법무/임원 기준과의 자동 대조는 'legal' 또는 'exec' 권한에서 확인해야 합니다."
                ),
                "citation": spec_citation,
            }
        )

    # Analyze public API: G2B bid notice
    for rec in g2b_res.records:
        citations.append(rec.citation)
        findings.append(
            {
                "category": "공공 API · 나라장터 입찰공고",
                "severity": "INFO",
                "detail": f"{rec.title} — {rec.summary}",
                "citation": rec.citation,
            }
        )

    # Analyze public API: NTS business status
    for rec in nts_res.records:
        citations.append(rec.citation)
        severity = "HIGH" if rec.fields.get("b_stt_cd") != "01" else "LOW"
        findings.append(
            {
                "category": "공공 API · 국세청 협력사 상태검증",
                "severity": severity,
                "detail": f"{rec.title} — {rec.summary}",
                "citation": rec.citation,
            }
        )

    # Analyze public API: Ministry of Government Legislation (법제처)
    for rec in law_res.records:
        citations.append(rec.citation)
        findings.append(
            {
                "category": "공공 API · 법제처 관련 법령",
                "severity": "MEDIUM" if "지체상금" in rec.summary else "INFO",
                "detail": f"{rec.title} — {rec.summary}",
                "citation": rec.citation,
            }
        )

    # Analyze public API: Bizinfo government grants (기업마당 지원사업)
    for rec in bizinfo_res.records:
        citations.append(rec.citation)
        findings.append(
            {
                "category": "공공 API · 기업마당 연계 지원사업",
                "severity": "INFO",
                "detail": f"{rec.title} — {rec.summary}",
                "citation": rec.citation,
            }
        )

    # Analyze internal PMS/ERP history
    for proj in pms_records:
        pms_cit = f"[PMS {proj['project_code']} · {proj['vendor_name']}]"
        citations.append(pms_cit)
        findings.append(
            {
                "category": "사내 PMS/ERP 수행 이력",
                "severity": "MEDIUM" if "지연" in proj["risk_notes"] or "주의" in proj["risk_notes"] else "LOW",
                "detail": (
                    f"{proj['project_name']} (예산 {proj['budget_krw']:,}원, 상태: {proj['status']}) "
                    f"— {proj['risk_notes']}"
                ),
                "citation": pms_cit,
            }
        )

    # Deduplicate citations preserving order
    unique_citations = list(dict.fromkeys(citations))

    high_count = sum(1 for f in findings if f["severity"] == "HIGH")
    summary = (
        f"역할 '{role}' 기준으로 최신 사내 문서 {len(doc_result.hits)}건"
        f"(구버전 {doc_result.excluded_superseded}건 자동 제외, 권한 제한 {doc_result.excluded_by_acl}건 차단), "
        f"사내 PMS {len(pms_records)}건, 공공 API({g2b_res.mode} 모드) 4종을 교차 검토했습니다. "
        f"주요 고위험(HIGH) 항목은 {high_count}건입니다."
    )

    db.add_audit_log(
        actor_role=role,
        action="CROSS_REVIEW_QUERY",
        target_type="review",
        target_id="ad-hoc",
        detail={
            "question": question,
            "doc_hits": len(doc_result.hits),
            "excluded_superseded": doc_result.excluded_superseded,
            "excluded_by_acl": doc_result.excluded_by_acl,
            "high_findings": high_count,
            "public_api_mode": g2b_res.mode,
        },
    )

    return {
        "question": question,
        "role": role,
        "summary": summary,
        "governance": {
            "latest_only_enforced": True,
            "excluded_superseded_chunks": doc_result.excluded_superseded,
            "excluded_acl_chunks": doc_result.excluded_by_acl,
            "public_api_mode": g2b_res.mode,
        },
        "findings": findings,
        "citations": unique_citations,
        "matched_clauses": doc_result.hits,
        "pms_records": pms_records,
        "public_api_results": {
            "kr_g2b": g2b_res.to_dict(),
            "kr_nts_biz": nts_res.to_dict(),
            "kr_law": law_res.to_dict(),
            "kr_bizinfo": bizinfo_res.to_dict(),
        },
    }
