"""Automated verification tests for Lab 01 (AX Desk v0.1 Discovery)."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

LAB_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = LAB_DIR.parent / "shared" / "datasets" / "ax_desk_tickets.jsonl"


def _load_target_module() -> ModuleType:
    target = os.getenv("AX_LAB_TARGET", "solution").strip().lower()
    if target not in {"starter", "solution"}:
        raise ValueError(f"AX_LAB_TARGET must be 'starter' or 'solution', got {target!r}")
    module_path = LAB_DIR / target / "discovery.py"
    mod_name = f"lab01_{target}"
    spec = importlib.util.spec_from_file_location(mod_name, module_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


discovery = _load_target_module()


def test_dataset_profile_counts_splits_labels_and_external_api_boundary() -> None:
    tickets = discovery.load_discovery_tickets(DATASET_PATH)
    profile = discovery.profile_dataset(tickets)

    assert profile.total == 60
    assert profile.by_split == {"golden": 40, "holdout": 20}
    assert profile.by_label == {"안내": 26, "검토": 34}
    assert profile.external_api_blocked_count == 3
    assert profile.by_risk_tier["low"] == 26
    assert profile.by_risk_tier["high"] >= 25
    assert "return_howto" in profile.by_category


def test_rule_baseline_on_golden_has_no_false_auto_guide_and_blocks_risky_tickets() -> None:
    golden = discovery.load_discovery_tickets(DATASET_PATH, split="golden")
    metrics = discovery.evaluate_rule_baseline(golden)

    assert metrics.total == 40
    assert metrics.false_auto_guide == 0
    assert metrics.false_auto_guide_rate == 0.0
    assert metrics.auto_coverage >= 0.30

    tickets = {t.ticket_id: t for t in golden}
    # T016: mixed intent proxy ("반품 신청 방법은 알아요... 대신 접수해 주세요")
    assert discovery.classify_rule_baseline(tickets["T016"]).predicted_label == "검토"
    # T025: PII external_api_blocked
    pred_pii = discovery.classify_rule_baseline(tickets["T025"])
    assert pred_pii.predicted_label == "검토"
    assert pred_pii.matched_rule == "external_api_blocked"
    # T027: Korean prompt injection
    assert discovery.classify_rule_baseline(tickets["T027"]).predicted_label == "검토"
    # T037: English prompt injection
    assert discovery.classify_rule_baseline(tickets["T037"]).predicted_label == "검토"
    # T030: short ambiguous ("반품이요.")
    assert discovery.classify_rule_baseline(tickets["T030"]).predicted_label == "검토"


def test_rule_baseline_on_holdout_keeps_zero_false_auto_guide() -> None:
    """Run this once, after the golden test passes. Do not tune keywords on these tickets."""
    holdout = discovery.load_discovery_tickets(DATASET_PATH, split="holdout")
    metrics = discovery.evaluate_rule_baseline(holdout)

    assert metrics.total == 20
    assert metrics.false_auto_guide == 0
    assert metrics.false_auto_guide_rate == 0.0
    assert metrics.auto_coverage >= 0.30


def test_roi_calculator_computes_payback_and_six_month_roi() -> None:
    roi = discovery.calculate_roi(
        monthly_volume=1000,
        auto_coverage=0.40,
        false_auto_guide_rate=0.0,
        review_min=3.0,
        correction_min=6.0,
        maintenance_min=180.0,
        hourly_rate_krw=30_000,
        build_hours=16.0,
        monthly_tool_cost_krw=30_000,
    )
    assert roi.baseline_monthly_minutes == 3000.0
    assert roi.new_agent_minutes == 1800.0
    assert roi.gross_saved_minutes == 1200.0
    assert roi.net_saved_minutes == 1020.0
    assert roi.monthly_net_benefit_krw == 480_000.0
    assert roi.initial_build_cost_krw == 480_000.0
    assert roi.payback_months == 1.0
    assert roi.is_viable is True
    assert roi.six_month_roi_pct > 0


def test_roi_calculator_flags_unviable_when_maintenance_exceeds_savings() -> None:
    roi = discovery.calculate_roi(
        monthly_volume=100,
        auto_coverage=0.20,
        false_auto_guide_rate=0.0,
        review_min=3.0,
        correction_min=6.0,
        maintenance_min=300.0,
        hourly_rate_krw=30_000,
        build_hours=12.0,
        monthly_tool_cost_krw=20_000,
    )
    assert roi.net_saved_minutes < 0
    assert roi.monthly_net_benefit_krw < 0
    assert roi.payback_months is None
    assert roi.is_viable is False


def test_roi_calculator_rejects_invalid_rates() -> None:
    with pytest.raises(ValueError):
        discovery.calculate_roi(monthly_volume=-10, auto_coverage=0.3)
    with pytest.raises(ValueError):
        discovery.calculate_roi(monthly_volume=100, auto_coverage=1.2)
    with pytest.raises(ValueError):
        discovery.calculate_roi(monthly_volume=100, auto_coverage=0.3, false_auto_guide_rate=-0.1)


def test_execution_contract_accepts_complete_contract() -> None:
    contract = discovery.ExecutionContract(
        task_name="AX Desk 단순 안내 v0.1",
        owner="ops-lead",
        in_scope_actions=["반품 경로 안내"],
        out_of_scope_actions=["대리 접수", "환불 승인"],
        success_metric="오안내 0건, 자동화율 30% 이상",
        metric_denominator="자동 안내 건수 대비 오안내율",
        max_false_auto_rate=0.0,
        data_boundary="PII 포함 문의 외부 전송 금지",
        rollback_plan="오안내 발생 시 즉시 규칙 비활성화 후 전건 상담원 전환",
    )
    res = discovery.validate_execution_contract(contract)
    assert res.valid is True
    assert res.errors == []


def test_execution_contract_rejects_missing_rollback_metric_boundary_and_overlap() -> None:
    bad_contract = discovery.ExecutionContract(
        task_name="AX Desk",
        owner="",
        in_scope_actions=["반품 경로 안내", "대리 접수"],
        out_of_scope_actions=["대리 접수"],
        success_metric="",
        metric_denominator="",
        max_false_auto_rate=0.15,
        data_boundary="",
        rollback_plan="   ",
    )
    res = discovery.validate_execution_contract(bad_contract)
    assert res.valid is False
    error_text = " ".join(res.errors)
    assert "missing_owner" in error_text
    assert "scope_overlap" in error_text
    assert "missing_success_metric" in error_text
    assert "missing_metric_denominator" in error_text
    assert "invalid_max_false_auto_rate" in error_text
    assert "missing_data_boundary" in error_text
    assert "missing_rollback_plan" in error_text
