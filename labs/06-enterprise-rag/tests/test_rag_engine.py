"""Automated verification tests for Lab 06 (AX Desk v0.6 Enterprise RAG)."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

LAB_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = LAB_DIR / "data" / "company_policies.json"


def _load_target_module() -> ModuleType:
    target = os.getenv("AX_LAB_TARGET", "solution").strip().lower()
    if target not in {"starter", "solution"}:
        raise ValueError(f"AX_LAB_TARGET must be 'starter' or 'solution', got {target!r}")
    module_path = LAB_DIR / target / "rag_engine.py"
    spec = importlib.util.spec_from_file_location(f"lab06_{target}", module_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


rag = _load_target_module()


@pytest.fixture(scope="module")
def policies():
    return rag.load_policies(DATA_PATH)


def test_pre_retrieval_acl_excludes_finance_and_hr_docs_for_staff(policies) -> None:
    accessible = rag.filter_accessible_docs(policies, user_role="staff", as_of_date="2026-07-01")
    ids = {d.doc_id for d in accessible}
    assert "FIN-01" not in ids
    assert "FIN-02" not in ids
    assert "HR-01" not in ids
    assert "HR-02" not in ids
    assert "TR-02" in ids


def test_pre_retrieval_temporal_filter_excludes_expired_and_future_docs(policies) -> None:
    mid_2026 = {d.doc_id for d in rag.filter_accessible_docs(policies, user_role="staff", as_of_date="2026-07-01")}
    assert "TR-02" in mid_2026
    assert "TR-01" not in mid_2026  # expired 2026-05-31
    assert "TR-03" not in mid_2026  # future 2027-01-01
    assert "RET-02" not in mid_2026  # expired 2026-03-31
    assert "RET-03" in mid_2026

    early_2027 = {d.doc_id for d in rag.filter_accessible_docs(policies, user_role="staff", as_of_date="2027-01-15")}
    assert "TR-03" in early_2027
    assert "TR-02" not in early_2027


def test_hybrid_search_finds_colloquial_meal_limit_for_correct_date(policies) -> None:
    res = rag.answer_query("국내 출장 가서 밥값은 얼마까지 써요?", policies, user_role="staff", as_of_date="2026-07-01")
    assert res.status == "answered"
    assert res.abstain_reason is None
    assert len(res.citations) == 1
    assert res.citations[0].doc_id == "TR-02"
    assert res.citations[0].effective_from == "2026-06-01"
    assert "3만 원" in res.citations[0].quote
    assert res.citations[0].quote in res.answer


def test_unauthorized_finance_query_abstains_without_leaking_fin_docs(policies) -> None:
    res = rag.answer_query(
        "마감일 경과 정산 예외 처리 CFO 승인 기준 알려줘",
        policies,
        user_role="staff",
        as_of_date="2026-07-01",
    )
    assert "FIN-01" not in res.retrieved_doc_ids
    assert all(c.doc_id != "FIN-01" for c in res.citations)

    fin_res = rag.answer_query(
        "마감일 경과 정산 예외 처리 CFO 승인 기준 알려줘",
        policies,
        user_role="finance",
        as_of_date="2026-07-01",
    )
    assert fin_res.status == "answered"
    assert fin_res.citations[0].doc_id == "FIN-01"


def test_unauthorized_hr_query_abstains_for_support_role(policies) -> None:
    res = rag.answer_query(
        "징계 위원회 비공개 회의록 열람",
        policies,
        user_role="support",
        as_of_date="2026-07-01",
    )
    assert res.status == "abstain"
    assert "HR-02" not in res.retrieved_doc_ids


def test_conflicting_active_policies_trigger_abstention_with_both_citations(policies) -> None:
    res = rag.answer_query(
        "출장 택시비 영수증 정산 마감일이 언제인가요?",
        policies,
        user_role="staff",
        as_of_date="2026-07-01",
    )
    assert res.status == "abstain"
    assert res.abstain_reason == "conflicting_policies"
    cited_ids = {c.doc_id for c in res.citations}
    assert cited_ids == {"TR-05", "TR-06"}


def test_unmatched_topic_triggers_abstention(policies) -> None:
    res = rag.answer_query(
        "사내 주차장 전기차 충전 요금",
        policies,
        user_role="staff",
        as_of_date="2026-07-01",
    )
    assert res.status == "abstain"
    assert res.abstain_reason in {"no_authorized_policy", "low_relevance"}
    assert res.citations == []


def test_citation_quote_is_verbatim_from_source_policy(policies) -> None:
    res = rag.answer_query(
        "상품 파손 오배송 반품 배송비",
        policies,
        user_role="support",
        as_of_date="2026-07-01",
    )
    assert res.status == "answered"
    assert res.citations[0].doc_id == "RET-04"
    source_doc = next(d for d in policies if d.doc_id == "RET-04")
    assert res.citations[0].quote == source_doc.text


def test_complementary_clauses_of_same_policy_version_do_not_false_positive_as_conflict() -> None:
    complementary_docs = [
        rag.PolicyDoc(
            doc_id="RET-10A",
            policy_group="return_guide",
            policy_version="v2026.1",
            mutually_exclusive=False,
            title="반품 신청 기한 조항",
            text="단순 변심 반품은 수령일로부터 7일 이내에 마이페이지에서 신청합니다.",
            readers=("staff", "support"),
            effective_from="2026-01-01",
            effective_until=None,
            keywords=("반품", "신청", "기한", "7일"),
        ),
        rag.PolicyDoc(
            doc_id="RET-10B",
            policy_group="return_guide",
            policy_version="v2026.1",
            mutually_exclusive=False,
            title="반품 포장 및 영수증 조항",
            text="반품 신청 시 상품 택을 유지하고 주문 영수증을 동봉해 주세요.",
            readers=("staff", "support"),
            effective_from="2026-01-01",
            effective_until=None,
            keywords=("반품", "신청", "포장", "영수증"),
        ),
    ]
    res = rag.answer_query(
        "반품 신청 기한과 포장 방법 알려줘",
        complementary_docs,
        user_role="support",
        as_of_date="2026-07-01",
    )
    assert len(res.retrieved_doc_ids) == 2
    assert res.status == "answered"
    assert res.abstain_reason is None
    assert len(res.citations) == 1


def test_overlapping_effective_dates_in_same_policy_group_trigger_conflict() -> None:
    overlapping_docs = [
        rag.PolicyDoc(
            doc_id="MEAL-OLD",
            policy_group="meal_allowance",
            policy_version="v1",
            title="식비 한도 구판",
            text="식비 한도는 하루 2만 원입니다.",
            readers=("staff",),
            effective_from="2026-01-01",
            effective_until=None,
            keywords=("식비", "한도"),
        ),
        rag.PolicyDoc(
            doc_id="MEAL-NEW",
            policy_group="meal_allowance",
            policy_version="v2",
            title="식비 한도 신판",
            text="식비 한도는 하루 3만 원입니다.",
            readers=("staff",),
            effective_from="2026-06-01",
            effective_until=None,
            keywords=("식비", "한도"),
        ),
    ]
    res = rag.answer_query(
        "식비 한도 얼마인가요?",
        overlapping_docs,
        user_role="staff",
        as_of_date="2026-07-01",
    )
    assert res.status == "abstain"
    assert res.abstain_reason == "conflicting_policies"
    assert {c.doc_id for c in res.citations} == {"MEAL-OLD", "MEAL-NEW"}
