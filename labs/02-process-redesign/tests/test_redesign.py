"""Automated verification tests for Lab 02 (AX Desk v0.2 Process Redesign)."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

LAB_DIR = Path(__file__).resolve().parents[1]


def _load_target_module() -> ModuleType:
    target = os.getenv("AX_LAB_TARGET", "solution").strip().lower()
    if target not in {"starter", "solution"}:
        raise ValueError(f"AX_LAB_TARGET must be 'starter' or 'solution', got {target!r}")
    module_path = LAB_DIR / target / "redesign.py"
    mod_name = f"lab02_{target}"
    spec = importlib.util.spec_from_file_location(mod_name, module_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


redesign = _load_target_module()
TicketState = redesign.TicketState
ProcessStep = redesign.ProcessStep


def test_state_machine_auto_guided_happy_path_and_audit_log() -> None:
    sm = redesign.TicketStateMachine("T001", risk_tier="low")
    sm.transition(TicketState.TRIAGED, actor="system", reason="low_risk_howto")
    sm.transition(TicketState.AUTO_GUIDED, actor="system", reason="sent_return_guide")
    sm.transition(TicketState.COMPLETED, actor="system", reason="auto_closed")

    assert sm.state == TicketState.COMPLETED
    assert len(sm.audit_log) == 3
    assert [r.to_state for r in sm.audit_log] == [
        TicketState.TRIAGED,
        TicketState.AUTO_GUIDED,
        TicketState.COMPLETED,
    ]


def test_state_machine_hitl_approval_and_rejection_paths() -> None:
    approvers = frozenset({"manager-lee"})
    sm_app = redesign.TicketStateMachine("T016", risk_tier="high", approver_ids=approvers)
    sm_app.transition(TicketState.TRIAGED, actor="system", reason="mixed_intent")
    sm_app.transition(TicketState.PENDING_APPROVAL, actor="system", reason="proxy_return")
    sm_app.transition(TicketState.APPROVED, actor="manager-lee", reason="order_verified")
    sm_app.transition(TicketState.COMPLETED, actor="system", reason="return_registered")
    assert sm_app.state == TicketState.COMPLETED

    sm_rej = redesign.TicketStateMachine("T022", risk_tier="high", approver_ids=approvers)
    sm_rej.transition(TicketState.TRIAGED, actor="system", reason="policy_exception")
    sm_rej.transition(TicketState.PENDING_APPROVAL, actor="system", reason="expired_window")
    sm_rej.transition(TicketState.REJECTED, actor="manager-lee", reason="past_14_days")
    sm_rej.transition(TicketState.COMPLETED, actor="system", reason="rejection_notified")
    assert sm_rej.state == TicketState.COMPLETED


def test_state_machine_blocks_illegal_transitions() -> None:
    sm1 = redesign.TicketStateMachine("T-BAD-1")
    with pytest.raises(redesign.IllegalStateTransitionError):
        sm1.transition(TicketState.COMPLETED, actor="system", reason="skip_all")

    sm2 = redesign.TicketStateMachine("T-BAD-2", risk_tier="low", approver_ids={"manager-lee"})
    sm2.transition(TicketState.TRIAGED, actor="system")
    sm2.transition(TicketState.AUTO_GUIDED, actor="system")
    with pytest.raises(redesign.IllegalStateTransitionError):
        sm2.transition(TicketState.APPROVED, actor="manager-lee", reason="invalid_jump")

    sm3 = redesign.TicketStateMachine("T-BAD-3")
    sm3.transition(TicketState.TRIAGED, actor="system")
    sm3.transition(TicketState.PENDING_APPROVAL, actor="system")
    with pytest.raises(redesign.IllegalStateTransitionError):
        sm3.transition(TicketState.COMPLETED, actor="system", reason="bypass_approval")

    # Only low-risk tickets may take the automatic path. An unknown tier counts as risky.
    for risk in ({"risk_tier": "high"}, {"risk_tier": "medium"}, {"risk_tier": ""}, {}):
        sm4 = redesign.TicketStateMachine("T016", **risk)
        sm4.transition(TicketState.TRIAGED, actor="system", reason="mixed_intent")
        with pytest.raises(redesign.IllegalStateTransitionError):
            sm4.transition(TicketState.AUTO_GUIDED, actor="system", reason="sent_return_guide")
        assert sm4.state == TicketState.TRIAGED
        assert len(sm4.audit_log) == 1
        sm4.transition(TicketState.PENDING_APPROVAL, actor="system", reason="proxy_return")
        assert sm4.state == TicketState.PENDING_APPROVAL


def test_state_machine_blocks_terminal_reentry() -> None:
    sm = redesign.TicketStateMachine("T-DONE", risk_tier="low")
    sm.transition(TicketState.TRIAGED, actor="system")
    sm.transition(TicketState.AUTO_GUIDED, actor="system")
    sm.transition(TicketState.COMPLETED, actor="system")
    with pytest.raises(redesign.IllegalStateTransitionError):
        sm.transition(TicketState.TRIAGED, actor="system")


def test_state_machine_enforces_human_actor_and_reason_for_approval() -> None:
    sm = redesign.TicketStateMachine("T-HITL", approver_ids={"manager-kim"})
    sm.transition(TicketState.TRIAGED, actor="system")
    sm.transition(TicketState.PENDING_APPROVAL, actor="system")

    with pytest.raises(redesign.ApprovalBoundaryError):
        sm.transition(TicketState.APPROVED, actor="ai_bot", reason="auto_approve")

    # These names pass a name check, so only the approver list can stop them.
    # "manager-lee" is a person, but one without approval permission.
    for actor in ("svc-returns", "svc-ax-desk", "batch-job", "반품봇", "manager-lee"):
        assert redesign.passes_actor_name_check(actor)
        for decision in (TicketState.APPROVED, TicketState.REJECTED):
            with pytest.raises(redesign.ApprovalBoundaryError):
                sm.transition(decision, actor=actor, reason="order_verified")

    with pytest.raises(ValueError):
        sm.transition(TicketState.APPROVED, actor="manager-kim", reason="   ")

    # State must remain unchanged after rejected attempts
    assert sm.state == TicketState.PENDING_APPROVAL
    assert len(sm.audit_log) == 2

    # Without an approver list, nobody can approve
    sm_empty = redesign.TicketStateMachine("T-HITL-EMPTY")
    sm_empty.transition(TicketState.TRIAGED, actor="system")
    sm_empty.transition(TicketState.PENDING_APPROVAL, actor="system")
    with pytest.raises(redesign.ApprovalBoundaryError):
        sm_empty.transition(TicketState.APPROVED, actor="manager-kim", reason="order_verified")


def test_bottleneck_analyzer_matches_baseline_settlement_roi() -> None:
    as_is = [
        ProcessStep("다운로드", active_work_min=5.0, owner="human"),
        ProcessStep("취소·중복 집계", active_work_min=12.0, owner="human"),
        ProcessStep("작성·검산", active_work_min=8.0, owner="human"),
        ProcessStep("팀장 승인 대기", active_work_min=0.0, wait_min=15.0, owner="approver"),
    ]
    to_be = [
        ProcessStep("자동 집계", active_work_min=2.0, owner="system"),
        ProcessStep("원본 대조", active_work_min=10.0, owner="human"),
        ProcessStep("팀장 승인 대기", active_work_min=0.0, wait_min=15.0, owner="approver"),
    ]
    rep = redesign.compare_as_is_to_be(as_is, to_be)

    assert rep.as_is.total_elapsed_min == 40.0
    assert rep.as_is.operator_active_min == 25.0
    assert rep.to_be.total_elapsed_min == 27.0
    assert rep.to_be.operator_active_min == 10.0
    assert rep.active_saved_min_per_run == 15.0
    assert rep.elapsed_saved_min_per_run == 13.0
    assert rep.net_monthly_saved_min == 240.0
    assert rep.monthly_net_benefit_krw == 100_000.0
    assert rep.payback_months == 3.6
    assert rep.six_month_roi_pct == 50.0
    assert rep.bottleneck_warning is None


def test_bottleneck_analyzer_detects_fixed_approval_schedule_bottleneck() -> None:
    as_is = [
        ProcessStep("수동 집계", active_work_min=25.0, owner="human"),
        ProcessStep("승인 대기", active_work_min=0.0, wait_min=15.0, owner="approver"),
    ]
    to_be = [
        ProcessStep("자동 집계", active_work_min=2.0, owner="system"),
        ProcessStep("원본 대조", active_work_min=10.0, owner="human"),
        ProcessStep("09:40 고정 승인 대기", active_work_min=0.0, wait_min=28.0, owner="approver"),
    ]
    rep = redesign.compare_as_is_to_be(as_is, to_be)

    assert rep.active_saved_min_per_run == 15.0
    assert rep.elapsed_saved_min_per_run == 0.0
    assert rep.bottleneck_warning == "approval_wait_dominates"


def test_bottleneck_analyzer_flags_maintenance_erasing_savings() -> None:
    as_is = [ProcessStep("수동 집계", active_work_min=25.0, wait_min=15.0, owner="human")]
    to_be = [
        ProcessStep("자동 집계", active_work_min=2.0, owner="system"),
        ProcessStep("원본 대조", active_work_min=10.0, wait_min=15.0, owner="human"),
    ]
    rep = redesign.compare_as_is_to_be(as_is, to_be, monthly_maintenance_min=300.0)

    assert rep.net_monthly_saved_min == 0.0
    assert rep.monthly_net_benefit_krw < 0
    assert rep.payback_months is None
    assert rep.bottleneck_warning == "maintenance_erases_savings"

    # The tool cost (20,000 KRW = 40 min) moves the break-even point from 300 to 260 min
    for maintenance_min, benefit_krw, warning in [
        (259.0, 500.0, None),
        (260.0, 0.0, "running_cost_erases_savings"),
        (280.0, -10_000.0, "running_cost_erases_savings"),
        (299.0, -19_500.0, "running_cost_erases_savings"),
    ]:
        rep = redesign.compare_as_is_to_be(as_is, to_be, monthly_maintenance_min=maintenance_min)
        assert rep.net_monthly_saved_min > 0
        assert rep.monthly_net_benefit_krw == benefit_krw
        assert rep.bottleneck_warning == warning


@pytest.mark.parametrize(
    "bad_actor",
    [
        "",
        "   ",
        "system",
        "bot",
        "ai_bot",
        "ai_reviewer",
        "agent",
        "support-agent",
        "llm",
        "gpt-4",
        "claude-sonnet-4-5",
        "gemini-2.5-flash",
        "auto_approver",
        "model-v2",
        "12345",
    ],
)
def test_state_machine_blocks_automated_and_model_actors_from_hitl(bad_actor: str) -> None:
    # Even if an automated account was added to the approver list by mistake
    sm = redesign.TicketStateMachine("T-HITL-DENY", approver_ids={bad_actor})
    sm.transition(TicketState.TRIAGED, actor="system")
    sm.transition(TicketState.PENDING_APPROVAL, actor="system")

    with pytest.raises(redesign.ApprovalBoundaryError):
        sm.transition(TicketState.APPROVED, actor=bad_actor, reason="attempt_bypass")
    assert sm.state == TicketState.PENDING_APPROVAL


def test_analyze_process_counts_approver_active_time_and_rejects_unknown_owner() -> None:
    steps = [
        ProcessStep("자동 집계", active_work_min=2.0, owner="system"),
        ProcessStep("원본 대조", active_work_min=8.0, owner="human"),
        ProcessStep("팀장 검토 및 승인", active_work_min=5.0, wait_min=10.0, owner="approver"),
    ]
    summary = redesign.analyze_process(steps)
    assert summary.system_active_min == 2.0
    assert summary.operator_active_min == 8.0
    assert summary.approver_active_min == 5.0
    assert summary.approval_wait_min == 10.0
    assert summary.total_elapsed_min == 25.0

    # Active approver review time must count toward human active effort in comparison
    as_is = [ProcessStep("수동 집계", active_work_min=20.0, owner="human")]
    rep = redesign.compare_as_is_to_be(as_is, steps)
    assert rep.active_saved_min_per_run == 7.0  # 20 - (8 + 5)

    with pytest.raises(ValueError, match="owner"):
        redesign.analyze_process([ProcessStep("미확인 단계", active_work_min=3.0, owner="contractor")])
