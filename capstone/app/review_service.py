"""Cross-source AX review service: Internal Docs (ACL+Latest) + Mock PMS/ERP + Korean Public APIs.

Evaluates any ACL-eligible policy document against any matched spec/contract/proposal
document across structured clause rules (liquidated damages, warranty/defect liability,
advance payment, and data security/subcontracting/access-control governance), while
preserving an extensible boundary for production LLM review adapters.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from .db import WorkbenchDB
from .retrieval import search_documents
from .skill_bridge import get_public_api_registry

POLICY_TITLE_KEYWORDS: tuple[str, ...] = ("기준", "정책", "규정", "지침", "policy")
SPEC_TITLE_KEYWORDS: tuple[str, ...] = ("시방서", "계약", "제안", "spec", "contract")

_SEGMENT_SPLIT_RE = re.compile(r"(?<!\d)\.(?!\d)|\n|;|,\s*(?:단|다만|그러나)\b")

# Rule 1: Liquidated damages rate (지체상금률 X%)
LIQUIDATED_DAMAGES_RE = re.compile(
    r"(?:지체상금률|지체상금|liquidated\s+damages)"
    r"(?:(?!선급금|하자보수|하자담보|보증기간)[^%\n]){0,40}?"
    r"(\d+(?:\.\d+)?)\s*%",
    re.IGNORECASE,
)

# Rule 2: Warranty / defect liability period (하자보수|하자담보|보증기간 X개월 / X년)
WARRANTY_RE = re.compile(
    r"(?:하자보수|하자담보|보증기간|무상유지보수|warranty)"
    r"(?:(?!지체상금|선급금)[^\n]){0,40}?"
    r"(\d+(?:\.\d+)?)\s*(개월|년|months?|years?)",
    re.IGNORECASE,
)

# Rule 3: Advance payment cap (선급금 X%)
ADVANCE_PAYMENT_RE = re.compile(
    r"(?:선급금률|선급금|선수금|advance\s+payment)"
    r"(?:(?!지체상금|하자보수|하자담보|보증기간)[^%\n]){0,40}?"
    r"(\d+(?:\.\d+)?)\s*%",
    re.IGNORECASE,
)

_WARRANTY_CAP_MARKERS: tuple[str, ...] = (
    "상한",
    "이하",
    "이내",
    "최대",
    "초과 금지",
    "초과 불가",
    "초과하는",
    "제한",
    "cap",
    "maximum",
    "max",
    "no more than",
    "not exceed",
)
_WARRANTY_FLOOR_MARKERS: tuple[str, ...] = (
    "하한",
    "이상",
    "최소",
    "미만 금지",
    "미만 불가",
    "미만",
    "확보",
    "floor",
    "minimum",
    "min",
    "at least",
)

# Rule 4: Data security / external transmission / subcontracting / access control markers
_EXT_TRANSFER_TOPICS: tuple[str, ...] = (
    "외부 전송",
    "외부전송",
    "외부 반출",
    "외부반출",
    "외부 클라우드",
    "외부 api",
    "외부 llm",
    "개인정보",
    "external transmission",
    "external transfer",
    "personal data",
)
_SUBCONTRACT_TOPICS: tuple[str, ...] = (
    "재위탁",
    "하도급",
    "외주 위탁",
    "subcontract",
)
_ACCESS_TOPICS: tuple[str, ...] = (
    "접근권한",
    "접근 권한",
    "열람 권한",
    "열람권한",
    "권한 관리",
    "access control",
    "acl",
)

_BAN_MARKERS: tuple[str, ...] = (
    "금지",
    "금한다",
    "불가",
    "불허",
    "차단",
    "허용하지 않",
    "허용 안",
    "prohibited",
    "forbidden",
    "not allowed",
    "no external transmission",
    "must not",
)
_PRIOR_APPROVAL_MARKERS: tuple[str, ...] = (
    "사전 승인",
    "사전승인",
    "서면 승인",
    "서면승인",
    "사전 동의",
    "사전동의",
    "서면 동의",
    "사전 허가",
    "사전허가",
    "발주처 승인",
    "승인을 받아",
    "승인 후",
    "prior approval",
    "written approval",
    "written consent",
)
_ACCESS_POLICY_MANDATE_MARKERS: tuple[str, ...] = (
    "최소 권한",
    "최소권한",
    "역할 기반",
    "역할기반",
    "차등 부여",
    "사전 승인",
    "사전승인",
    "통제",
    "금지",
    "필수",
    "분리",
    "least privilege",
    "rbac",
    "prior approval",
)

_NEGATION_MARKERS: tuple[str, ...] = (
    "금지",
    "금한다",
    "불가",
    "불허",
    "차단",
    "허용하지 않",
    "허용 안",
    "할 수 없",
    "전송하지 않",
    "위탁하지 않",
    "않는다",
    "prohibited",
    "forbidden",
    "not allowed",
    "must not",
    "cannot",
)
_UNAPPROVED_OR_UNRESTRICTED_MARKERS: tuple[str, ...] = (
    "제한 없이",
    "제한없이",
    "무제한",
    "승인 없이",
    "승인없이",
    "별도 승인 없이",
    "동의 없이",
    "동의없이",
    "무단",
    "임의",
    "자유롭게",
    "직접 전송",
    "원문 전송",
    "그대로 전송",
    "평문",
    "공용 계정",
    "공유 계정",
    "전체 허용",
    "권한 검증 생략",
    "acl 미적용",
    "unrestricted",
    "without approval",
    "without prior approval",
    "unapproved",
    "freely",
    "shared account",
)
_PERMISSIVE_MARKERS: tuple[str, ...] = (
    "허용",
    "가능",
    "전송할 수 있",
    "위탁할 수 있",
    "할 수 있",
    "allow",
    "permitted",
    "may transfer",
    "may subcontract",
)


def _classify_doc_kind(doc_family_id: str, doc_title: str) -> str:
    """Classify a document into 'policy', 'spec', or 'other' without double-classification."""
    fam_upper = doc_family_id.upper()
    title_lower = doc_title.lower()
    if fam_upper.startswith("POLICY-"):
        return "policy"
    if fam_upper.startswith(("SPEC-", "CONTRACT-")):
        return "spec"
    if any(kw in title_lower for kw in POLICY_TITLE_KEYWORDS):
        return "policy"
    if any(kw in title_lower for kw in SPEC_TITLE_KEYWORDS):
        return "spec"
    return "other"


def _clause_segments(chunk: dict[str, Any]) -> list[str]:
    """Split a clause's heading, body, and table rows into isolated analysis segments."""
    heading = str(chunk.get("heading", "")).strip()
    content = str(chunk.get("content", "")).strip()
    if heading and content and not content.startswith(heading):
        body_text = f"{heading} {content}"
    else:
        body_text = content or heading

    segments: list[str] = [
        seg.strip() for seg in _SEGMENT_SPLIT_RE.split(body_text) if seg.strip()
    ]
    for tbl in chunk.get("tables", []):
        for row in tbl:
            row_text = " ".join(str(cell).strip() for cell in row if str(cell).strip())
            if row_text:
                segments.append(row_text)
    return segments


def _format_months(months: float) -> str:
    if months == int(months):
        return f"{int(months)}개월"
    return f"{months:.1f}개월"


def _has_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(kw in text for kw in keywords)


@dataclass
class _DocRuleProfile:
    doc_family_id: str
    doc_title: str
    version: str
    kind: str
    citations: list[str] = field(default_factory=list)
    liquidated_damages: list[tuple[float, str]] = field(default_factory=list)
    warranty_months: list[tuple[float, str]] = field(default_factory=list)
    warranty_floors: list[tuple[float, str]] = field(default_factory=list)
    warranty_caps: list[tuple[float, str]] = field(default_factory=list)
    advance_payments: list[tuple[float, str]] = field(default_factory=list)
    policy_external_transfer: tuple[str, str] | None = None
    policy_subcontracting: tuple[str, str] | None = None
    policy_access_control: tuple[str, str] | None = None
    spec_external_transfer: tuple[str, str] | None = None
    spec_subcontracting: tuple[str, str] | None = None
    spec_access_control: tuple[str, str] | None = None


def _extract_profile(chunks: list[dict[str, Any]], kind: str) -> _DocRuleProfile:
    first = chunks[0]
    profile = _DocRuleProfile(
        doc_family_id=first["doc_family_id"],
        doc_title=first["doc_title"],
        version=first["version"],
        kind=kind,
    )

    for chunk in chunks:
        citation = chunk["citation"]
        if citation not in profile.citations:
            profile.citations.append(citation)

        for seg in _clause_segments(chunk):
            seg_lower = seg.lower()

            # Rule 1: Liquidated damages rate (%)
            for m in LIQUIDATED_DAMAGES_RE.finditer(seg):
                try:
                    profile.liquidated_damages.append((float(m.group(1)), citation))
                except ValueError:
                    pass

            # Rule 2: Warranty / defect liability period (normalized to months)
            for m in WARRANTY_RE.finditer(seg):
                try:
                    val = float(m.group(1))
                except ValueError:
                    continue
                unit = m.group(2).lower()
                months = val * 12.0 if (unit.startswith("년") or unit.startswith("year")) else val
                if kind == "spec":
                    profile.warranty_months.append((months, citation))
                else:
                    after = seg_lower[m.end() : min(len(seg_lower), m.end() + 14)].split(",")[0]
                    before = seg_lower[max(0, m.start() - 10) : m.end()]
                    local_ctx = f"{before}{after}"
                    has_cap = _has_any(local_ctx, _WARRANTY_CAP_MARKERS)
                    has_floor = _has_any(local_ctx, _WARRANTY_FLOOR_MARKERS)
                    if has_cap and not has_floor:
                        profile.warranty_caps.append((months, citation))
                    else:
                        profile.warranty_floors.append((months, citation))

            # Rule 3: Advance payment (%)
            for m in ADVANCE_PAYMENT_RE.finditer(seg):
                try:
                    profile.advance_payments.append((float(m.group(1)), citation))
                except ValueError:
                    pass

            # Rule 4: Data security / external transmission / subcontracting / access control
            if kind == "policy":
                if _has_any(seg_lower, _EXT_TRANSFER_TOPICS):
                    if _has_any(seg_lower, _BAN_MARKERS):
                        profile.policy_external_transfer = ("ban", citation)
                    elif _has_any(seg_lower, _PRIOR_APPROVAL_MARKERS):
                        if profile.policy_external_transfer is None:
                            profile.policy_external_transfer = ("prior_approval", citation)

                if _has_any(seg_lower, _SUBCONTRACT_TOPICS):
                    if _has_any(seg_lower, _BAN_MARKERS) and not _has_any(
                        seg_lower, _PRIOR_APPROVAL_MARKERS
                    ):
                        profile.policy_subcontracting = ("ban", citation)
                    elif _has_any(seg_lower, _PRIOR_APPROVAL_MARKERS) or _has_any(
                        seg_lower, _BAN_MARKERS
                    ):
                        if profile.policy_subcontracting is None:
                            profile.policy_subcontracting = ("prior_approval", citation)

                if _has_any(seg_lower, _ACCESS_TOPICS) and _has_any(
                    seg_lower, _ACCESS_POLICY_MANDATE_MARKERS
                ):
                    if profile.policy_access_control is None:
                        profile.policy_access_control = ("restricted", citation)

            elif kind == "spec":
                is_negated = _has_any(seg_lower, _NEGATION_MARKERS)
                if is_negated:
                    continue

                is_unapproved = _has_any(seg_lower, _UNAPPROVED_OR_UNRESTRICTED_MARKERS)
                is_permissive = _has_any(seg_lower, _PERMISSIVE_MARKERS)
                mentions_prior_approval = (
                    _has_any(seg_lower, _PRIOR_APPROVAL_MARKERS) and not is_unapproved
                )

                if _has_any(seg_lower, _EXT_TRANSFER_TOPICS):
                    if is_unapproved or (is_permissive and not mentions_prior_approval):
                        profile.spec_external_transfer = ("unrestricted", citation)
                    elif is_permissive and mentions_prior_approval:
                        if profile.spec_external_transfer is None:
                            profile.spec_external_transfer = ("conditional_approval", citation)

                if _has_any(seg_lower, _SUBCONTRACT_TOPICS):
                    if is_unapproved or (is_permissive and not mentions_prior_approval):
                        profile.spec_subcontracting = ("unrestricted", citation)
                    elif is_permissive and mentions_prior_approval:
                        if profile.spec_subcontracting is None:
                            profile.spec_subcontracting = ("conditional_approval", citation)

                if _has_any(seg_lower, _ACCESS_TOPICS) and is_unapproved:
                    profile.spec_access_control = ("unrestricted", citation)

    return profile


def _evaluate_policy_vs_spec(
    spec: _DocRuleProfile,
    policy: _DocRuleProfile,
) -> tuple[list[dict[str, str]], list[str]]:
    """Compare one spec/contract profile against one policy profile across all 4 clause rules."""
    findings: list[dict[str, str]] = []
    extra_citations: list[str] = []

    spec_label = f"{spec.doc_title} {spec.version}"
    policy_label = f"{policy.doc_title} {policy.version}"

    # 1. Liquidated damages rate cap (HIGH)
    if spec.liquidated_damages and policy.liquidated_damages:
        spec_rate, spec_cit = max(spec.liquidated_damages, key=lambda x: x[0])
        policy_cap, policy_cit = min(policy.liquidated_damages, key=lambda x: x[0])
        if spec_rate > policy_cap:
            extra_citations.extend([spec_cit, policy_cit])
            findings.append(
                {
                    "category": "계약 리스크 (사내 규정 충돌 · 지체상금률)",
                    "severity": "HIGH",
                    "detail": (
                        f"최신 '{spec_label}'의 지체상금률({spec_rate:.2f}%)이 "
                        f"'{policy_label}' 허용 상한({policy_cap:.2f}%)을 초과합니다. "
                        "입찰 전 발주처 질의 또는 임원 예외 승인이 필요합니다."
                    ),
                    "citation": f"{spec_cit}, {policy_cit}",
                }
            )

    # 2. Warranty / defect liability period floor (MEDIUM) & cap (HIGH)
    if spec.warranty_months:
        if policy.warranty_floors:
            spec_min_m, spec_cit = min(spec.warranty_months, key=lambda x: x[0])
            policy_floor_m, policy_cit = max(policy.warranty_floors, key=lambda x: x[0])
            if spec_min_m < policy_floor_m:
                extra_citations.extend([spec_cit, policy_cit])
                findings.append(
                    {
                        "category": "계약 리스크 (사내 규정 충돌 · 하자보수 기간)",
                        "severity": "MEDIUM",
                        "detail": (
                            f"최신 '{spec_label}'의 하자보수·보증 기간({_format_months(spec_min_m)})이 "
                            f"'{policy_label}' 최소 기준({_format_months(policy_floor_m)})에 미달합니다. "
                            "보증 기간 보완 협의를 검토하세요."
                        ),
                        "citation": f"{spec_cit}, {policy_cit}",
                    }
                )

        if policy.warranty_caps:
            spec_max_m, spec_cit = max(spec.warranty_months, key=lambda x: x[0])
            policy_cap_m, policy_cit = min(policy.warranty_caps, key=lambda x: x[0])
            if spec_max_m > policy_cap_m:
                extra_citations.extend([spec_cit, policy_cit])
                findings.append(
                    {
                        "category": "계약 리스크 (사내 규정 충돌 · 하자보수 기간 상한)",
                        "severity": "HIGH",
                        "detail": (
                            f"최신 '{spec_label}'의 하자보수·보증 기간({_format_months(spec_max_m)})이 "
                            f"'{policy_label}' 허용 상한({_format_months(policy_cap_m)})을 초과합니다. "
                            "장기 무상 유지보수 부담에 대한 발주처 질의 또는 임원 예외 승인이 필요합니다."
                        ),
                        "citation": f"{spec_cit}, {policy_cit}",
                    }
                )

    # 3. Advance payment cap (MEDIUM)
    if spec.advance_payments and policy.advance_payments:
        spec_adv, spec_cit = max(spec.advance_payments, key=lambda x: x[0])
        policy_adv_cap, policy_cit = min(policy.advance_payments, key=lambda x: x[0])
        if spec_adv > policy_adv_cap:
            extra_citations.extend([spec_cit, policy_cit])
            findings.append(
                {
                    "category": "계약 리스크 (사내 규정 충돌 · 선급금 상한)",
                    "severity": "MEDIUM",
                    "detail": (
                        f"최신 '{spec_label}'의 선급금 비율({spec_adv:.1f}%)이 "
                        f"'{policy_label}' 허용 상한({policy_adv_cap:.1f}%)을 초과합니다. "
                        "선급금 보증증권 확보 및 재무·법무 사전 검토가 필요합니다."
                    ),
                    "citation": f"{spec_cit}, {policy_cit}",
                }
            )

    # 4a. Data security / external transmission governance (MEDIUM)
    if policy.policy_external_transfer and spec.spec_external_transfer:
        pol_mode, pol_cit = policy.policy_external_transfer
        spec_mode, spec_cit = spec.spec_external_transfer
        if spec_mode == "unrestricted" or (
            pol_mode == "ban" and spec_mode == "conditional_approval"
        ):
            extra_citations.extend([spec_cit, pol_cit])
            findings.append(
                {
                    "category": "계약 리스크 (사내 규정 충돌 · 데이터 보안·외부 전송)",
                    "severity": "MEDIUM",
                    "detail": (
                        f"최신 '{spec_label}'이 개인정보·데이터의 제한 없는 외부 전송을 허용하고 있어 "
                        f"'{policy_label}'의 외부 전송 통제 기준과 충돌합니다. "
                        "내부망 처리, 비식별화 또는 사전 서면 승인 조항을 명시해야 합니다."
                    ),
                    "citation": f"{spec_cit}, {pol_cit}",
                }
            )

    # 4b. Subcontracting governance (MEDIUM)
    if policy.policy_subcontracting and spec.spec_subcontracting:
        pol_mode, pol_cit = policy.policy_subcontracting
        spec_mode, spec_cit = spec.spec_subcontracting
        if spec_mode == "unrestricted" or (
            pol_mode == "ban" and spec_mode == "conditional_approval"
        ):
            extra_citations.extend([spec_cit, pol_cit])
            findings.append(
                {
                    "category": "계약 리스크 (사내 규정 충돌 · 재위탁 통제)",
                    "severity": "MEDIUM",
                    "detail": (
                        f"최신 '{spec_label}'이 사전 승인 없는 재위탁·하도급을 허용하고 있어 "
                        f"'{policy_label}'의 재위탁 통제 기준과 충돌합니다. "
                        "발주처·사내 사전 서면 승인 조항으로 보완이 필요합니다."
                    ),
                    "citation": f"{spec_cit}, {pol_cit}",
                }
            )

    # 4c. Access control governance (MEDIUM)
    if policy.policy_access_control and spec.spec_access_control:
        _, pol_cit = policy.policy_access_control
        _, spec_cit = spec.spec_access_control
        extra_citations.extend([spec_cit, pol_cit])
        findings.append(
            {
                "category": "계약 리스크 (사내 규정 충돌 · 접근권한 통제)",
                "severity": "MEDIUM",
                "detail": (
                    f"최신 '{spec_label}'의 접근권한 조건(제한 없는 허용 또는 공용 계정 등)이 "
                    f"'{policy_label}'의 최소권한·역할기반 접근통제 기준과 충돌합니다."
                ),
                "citation": f"{spec_cit}, {pol_cit}",
            }
        )

    return findings, extra_citations


def _summarize_spec_highlights(spec: _DocRuleProfile) -> list[str]:
    highlights: list[str] = []
    if spec.liquidated_damages:
        rate = max(r for r, _ in spec.liquidated_damages)
        highlights.append(f"지체상금률 {rate:.2f}%")
    if spec.warranty_months:
        months = min(m for m, _ in spec.warranty_months)
        highlights.append(f"하자보수 {_format_months(months)}")
    if spec.advance_payments:
        adv = max(r for r, _ in spec.advance_payments)
        highlights.append(f"선급금 {adv:.1f}%")
    return highlights


def run_cross_review(
    db: WorkbenchDB,
    *,
    question: str,
    role: str = "staff",
    public_api_mode: str = "replay",
    vendor_biz_no: str | None = None,
) -> dict[str, Any]:
    """Run a grounded cross-review across internal docs, Mock PMS/ERP, and public APIs."""
    # 1. Governed internal document retrieval (Pre-Retrieval ACL + Latest version + BM25/TF-IDF)
    doc_result = search_documents(
        db, query=question, role=role, top_k=12, latest_only=True
    )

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
    citations: list[str] = [hit["citation"] for hit in doc_result.hits]

    # 4. Generalized policy-vs-spec clause cross-checking across all matched documents
    spec_chunks_by_family: dict[str, list[dict[str, Any]]] = {}
    policy_chunks_by_family: dict[str, list[dict[str, Any]]] = {}
    seen_policy_keys: set[tuple[int, str]] = set()

    for hit in doc_result.hits:
        kind = _classify_doc_kind(hit["doc_family_id"], hit["doc_title"])
        if kind == "spec":
            spec_chunks_by_family.setdefault(hit["doc_family_id"], []).append(hit)
        elif kind == "policy":
            policy_chunks_by_family.setdefault(hit["doc_family_id"], []).append(hit)
            seen_policy_keys.add((int(hit["document_id"]), str(hit["clause_id"])))

    # When at least one spec/contract matched, also load remaining ACL-authorized latest policy clauses
    # so uploaded policies whose wording differs from the spec domain are still enforced.
    if spec_chunks_by_family:
        all_authorized = search_documents(
            db, query="", role=role, top_k=200, latest_only=True
        )
        for chunk in all_authorized.hits:
            if _classify_doc_kind(chunk["doc_family_id"], chunk["doc_title"]) != "policy":
                continue
            key = (int(chunk["document_id"]), str(chunk["clause_id"]))
            if key not in seen_policy_keys:
                policy_chunks_by_family.setdefault(chunk["doc_family_id"], []).append(chunk)
                seen_policy_keys.add(key)

    spec_profiles = [
        _extract_profile(chunks, "spec") for chunks in spec_chunks_by_family.values()
    ]
    policy_profiles = [
        _extract_profile(chunks, "policy") for chunks in policy_chunks_by_family.values()
    ]

    for spec_profile in spec_profiles:
        for policy_profile in policy_profiles:
            rule_findings, rule_citations = _evaluate_policy_vs_spec(
                spec_profile, policy_profile
            )
            findings.extend(rule_findings)
            citations.extend(rule_citations)

    # ACL boundary info finding triggers cleanly for ANY matched spec document when chunks were ACL-blocked
    if spec_profiles and doc_result.excluded_by_acl > 0:
        spec_names = ", ".join(
            f"{sp.doc_title} {sp.version}" for sp in spec_profiles[:3]
        )
        all_highlights: list[str] = []
        spec_cits: list[str] = []
        for sp in spec_profiles:
            all_highlights.extend(_summarize_spec_highlights(sp))
            if sp.citations:
                spec_cits.append(sp.citations[0])
        highlight_suffix = (
            f"의 주요 조건({', '.join(dict.fromkeys(all_highlights))})이 조회되었으나, "
            if all_highlights
            else "만 조회되었습니다. "
        )
        findings.append(
            {
                "category": "열람 권한 안내 (ACL 경계)",
                "severity": "INFO",
                "detail": (
                    f"현재 역할('{role}')에서는 최신 대상 문서({spec_names}){highlight_suffix}"
                    f"열람 권한이 제한된 사내 규정 조항 {doc_result.excluded_by_acl}건이 제외되어 "
                    "법무/임원 기준과의 전체 자동 대조는 'legal' 또는 'exec' 권한에서 확인해야 합니다."
                ),
                "citation": ", ".join(dict.fromkeys(spec_cits)),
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
                "severity": (
                    "MEDIUM"
                    if "지연" in proj["risk_notes"] or "주의" in proj["risk_notes"]
                    else "LOW"
                ),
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
        f"역할 '{role}' 기준으로 최신 사내 조항 {len(doc_result.hits)}건"
        f"(구버전 조항 {doc_result.excluded_superseded}건 자동 제외, 권한 제한 조항 {doc_result.excluded_by_acl}건 차단), "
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
