"""Automated verification tests for Lab 08 (AX Desk v0.8 Durable HITL Workflow)."""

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
    module_path = LAB_DIR / target / "workflow_engine.py"
    spec = importlib.util.spec_from_file_location(f"lab08_{target}", module_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


wf = _load_target_module()

APPROVERS = frozenset({"manager-kim", "manager-lee"})


def test_high_risk_action_pauses_at_pending_approval_and_survives_restart(tmp_path: Path) -> None:
    db_file = tmp_path / "ax_desk_wf.db"
    engine1 = wf.DurableWorkflowEngine(db_file)
    res = engine1.submit_action("K1", "R05", {"item": "키보드", "qty": 1}, requires_approval=True)
    assert res.state == "PENDING_APPROVAL"
    assert res.receipt_id is None
    assert res.replayed is False
    engine1.close()

    # Reopen from disk — checkpoint must still be present
    engine2 = wf.DurableWorkflowEngine(db_file)
    loaded = engine2.lookup_action("K1")
    assert loaded is not None
    assert loaded.state == "PENDING_APPROVAL"
    assert loaded.ticket_id == "R05"
    engine2.close()


def test_approve_and_resume_completes_return_and_records_reviewer() -> None:
    calls: list[str] = []

    def create_return(action_key: str, ticket_id: str, payload: dict[str, object]) -> str:
        calls.append(action_key)
        return "B-71"

    # Without an approver list, nobody can approve
    with wf.DurableWorkflowEngine(":memory:") as no_approvers:
        no_approvers.submit_action("K1", "R05", {"item": "키보드", "qty": 1}, requires_approval=True)
        with pytest.raises(wf.ApprovalBoundaryError):
            no_approvers.record_decision("K1", decision="approve", reviewer_id="manager-kim")

    engine = wf.DurableWorkflowEngine(
        ":memory:", create_return_fn=create_return, approver_ids=APPROVERS
    )
    engine.submit_action("K1", "R05", {"item": "키보드", "qty": 1}, requires_approval=True)

    # A service account, a bot, and a person without permission can neither approve nor reject
    for outsider in ("svc-ax-desk", "system", "batch-job", "manager-park"):
        for attempt in ("approve", "reject"):
            with pytest.raises(wf.ApprovalBoundaryError):
                engine.record_decision("K1", decision=attempt, reviewer_id=outsider, reason="확인")
    assert engine.get_state_history("K1") == ["PENDING_APPROVAL"]

    decision = engine.record_decision(
        "K1",
        decision="approve",
        reviewer_id="manager-kim",
        reason="주문 및 수량 확인 완료",
    )
    assert decision.decision == "approve"
    assert decision.reviewer_id == "manager-kim"
    assert decision.approved_version == 1

    res = engine.resume_action("K1")
    assert res.state == "COMPLETED"
    assert res.receipt_id == "B-71"
    assert res.replayed is False
    assert calls == ["K1"]
    engine.close()


def test_reject_prevents_execution_and_blocks_resume() -> None:
    called = False

    def create_return(action_key: str, ticket_id: str, payload: dict[str, object]) -> str:
        nonlocal called
        called = True
        return "B-99"

    engine = wf.DurableWorkflowEngine(
        ":memory:", create_return_fn=create_return, approver_ids=APPROVERS
    )
    engine.submit_action("K2", "R08", {"item": "모니터", "qty": 1}, requires_approval=True)
    decision = engine.record_decision(
        "K2",
        decision="reject",
        reviewer_id="manager-lee",
        reason="반품 기한 초과",
    )
    assert decision.decision == "reject"

    with pytest.raises(ValueError, match="rejected"):
        engine.resume_action("K2")
    assert called is False
    engine.close()


def test_idempotent_retry_after_network_drop_returns_existing_b71_without_duplicate(
    tmp_path: Path,
) -> None:
    db_file = tmp_path / "idempotency.db"
    create_calls = 0

    def create_return(action_key: str, ticket_id: str, payload: dict[str, object]) -> str:
        nonlocal create_calls
        create_calls += 1
        return "B-71"

    engine = wf.DurableWorkflowEngine(
        db_file, create_return_fn=create_return, approver_ids=APPROVERS
    )
    engine.submit_action("K1", "R05", {"item": "키보드", "qty": 1}, requires_approval=True)
    engine.record_decision("K1", decision="approve", reviewer_id="manager-kim")

    # Server commits B-71, then network response drops before reaching client
    with pytest.raises(ConnectionError):
        engine.resume_action("K1", simulate_response_drop=True)

    # Client retries with the same action_key K1 -> must return B-71 without calling create_return again
    retry_via_submit = engine.submit_action("K1", "R05", {"item": "키보드", "qty": 1})
    assert retry_via_submit.receipt_id == "B-71"
    assert retry_via_submit.state == "COMPLETED"
    assert retry_via_submit.replayed is True

    retry_via_resume = engine.resume_action("K1")
    assert retry_via_resume.receipt_id == "B-71"
    assert retry_via_resume.replayed is True
    assert create_calls == 1
    engine.close()


def test_payload_change_after_approval_invalidates_stale_version() -> None:
    engine = wf.DurableWorkflowEngine(":memory:", approver_ids=APPROVERS)
    engine.submit_action("K6", "R06", {"pickup_address": "서울시 강남구"}, requires_approval=True)
    engine.record_decision("K6", decision="approve", reviewer_id="manager-lee")

    # Customer edits pickup address before execution (version 1 -> 2)
    new_ver = engine.update_request_payload("K6", {"pickup_address": "서울시 마포구"})
    assert new_ver == 2

    # Attempting to resume without re-approval must fail
    with pytest.raises(ValueError, match="PENDING_APPROVAL"):
        engine.resume_action("K6")

    # Re-approve version 2 -> now resume succeeds
    decision = engine.record_decision("K6", decision="approve", reviewer_id="manager-lee")
    assert decision.approved_version == 2
    res = engine.resume_action("K6")
    assert res.state == "COMPLETED"
    assert res.version == 2
    engine.close()


def test_partial_failure_marks_compensation_required_and_compensates_idempotently() -> None:
    comp_calls = 0

    def create_return(action_key: str, ticket_id: str, payload: dict[str, object]) -> str:
        return "B-71"

    def failing_refund(receipt_id: str, ticket_id: str, payload: dict[str, object]) -> None:
        raise RuntimeError("PG timeout")

    def compensate(receipt_id: str, ticket_id: str, reason: str) -> str:
        nonlocal comp_calls
        comp_calls += 1
        return f"COMP-{receipt_id}"

    engine = wf.DurableWorkflowEngine(
        ":memory:",
        create_return_fn=create_return,
        notify_or_refund_fn=failing_refund,
        compensate_fn=compensate,
        approver_ids=APPROVERS,
    )
    engine.submit_action("K7", "R07", {"amount": 46000}, requires_approval=True)
    engine.record_decision("K7", decision="approve", reviewer_id="manager-kim")

    # Downstream fails after B-71 creation -> marks COMPENSATION_REQUIRED
    failed = engine.resume_action("K7", auto_compensate=False)
    assert failed.state == "COMPENSATION_REQUIRED"
    assert failed.receipt_id == "B-71"
    assert failed.error is not None and "PG timeout" in failed.error

    # Execute compensation once
    comp1 = engine.compensate("K7")
    assert comp1.state == "COMPENSATED"
    assert comp1.compensation_id == "COMP-B-71"
    assert comp1.replayed is False

    # Re-running compensation must be idempotent
    comp2 = engine.compensate("K7")
    assert comp2.state == "COMPENSATED"
    assert comp2.compensation_id == "COMP-B-71"
    assert comp2.replayed is True
    assert comp_calls == 1
    engine.close()


def test_auto_compensate_records_full_state_history() -> None:
    def failing_notify(receipt_id: str, ticket_id: str, payload: dict[str, object]) -> None:
        raise RuntimeError("SMS gateway 503")

    engine = wf.DurableWorkflowEngine(":memory:", notify_or_refund_fn=failing_notify)
    res = engine.submit_action(
        "K8",
        "R09",
        {"item": "마우스"},
        requires_approval=False,
        auto_compensate=True,
    )
    assert res.state == "COMPENSATED"
    assert res.compensation_id is not None

    history = engine.get_state_history("K8")
    assert history == [
        "APPROVED",
        "IN_PROGRESS",
        "COMPENSATION_REQUIRED",
        "COMPENSATED",
    ]
    engine.close()


def test_idempotency_key_conflict_with_different_ticket_raises() -> None:
    engine = wf.DurableWorkflowEngine(":memory:")
    engine.submit_action("K1", "R05", {"item": "키보드"}, requires_approval=True)
    with pytest.raises(ValueError, match="conflict"):
        engine.submit_action("K1", "R99", {"item": "다른주문"}, requires_approval=True)
    engine.close()


def test_crash_recovery_reconciles_in_progress_actions_to_completed_compensated_or_retryable(
    tmp_path: Path,
) -> None:
    db_file = tmp_path / "crash_recovery.db"

    def crashing_create(action_key: str, ticket_id: str, payload: dict[str, object]) -> str:
        raise RuntimeError("worker SIGKILL mid-request")

    # 1. Worker crashes while K-OK is IN_PROGRESS; reconciliation finds downstream succeeded with B-901
    with wf.DurableWorkflowEngine(
        db_file, create_return_fn=crashing_create, approver_ids=APPROVERS
    ) as crashed_engine:
        crashed_engine.submit_action("K-OK", "R10", {"item": "키보드"}, requires_approval=True)
        crashed_engine.record_decision("K-OK", decision="approve", reviewer_id="manager-kim")
        with pytest.raises(RuntimeError, match="SIGKILL"):
            crashed_engine.resume_action("K-OK")
        stuck = crashed_engine.lookup_action("K-OK")
        assert stuck is not None and stuck.state == "IN_PROGRESS"

    with wf.DurableWorkflowEngine(db_file) as recovered_engine:
        done = recovered_engine.recover_in_progress_action(
            "K-OK",
            downstream_succeeded=True,
            external_ref="B-901",
        )
        assert done.state == "COMPLETED"
        assert done.receipt_id == "B-901"
        assert done.replayed is False
        # Idempotent replay on subsequent recovery call
        replay = recovered_engine.recover_in_progress_action(
            "K-OK",
            downstream_succeeded=True,
            external_ref="B-901",
        )
        assert replay.replayed is True

    # 2. Worker crashes after partial downstream side effect; recovery compensates to COMPENSATED
    with wf.DurableWorkflowEngine(
        db_file, create_return_fn=crashing_create, approver_ids=APPROVERS
    ) as crashed_engine:
        crashed_engine.submit_action("K-COMP", "R11", {"item": "마우스"}, requires_approval=True)
        crashed_engine.record_decision("K-COMP", decision="approve", reviewer_id="manager-kim")
        with pytest.raises(RuntimeError, match="SIGKILL"):
            crashed_engine.resume_action("K-COMP")

    with wf.DurableWorkflowEngine(db_file) as recovered_engine:
        comp = recovered_engine.recover_in_progress_action(
            "K-COMP",
            downstream_succeeded=False,
            external_ref="B-902",
            auto_compensate=True,
        )
        assert comp.state == "COMPENSATED"
        assert comp.receipt_id == "B-902"
        assert comp.compensation_id == "COMP-B-902"

    # 3. Worker crashes before downstream call; recovery resets to APPROVED so resume succeeds
    with wf.DurableWorkflowEngine(
        db_file, create_return_fn=crashing_create, approver_ids=APPROVERS
    ) as crashed_engine:
        crashed_engine.submit_action("K-RETRY", "R12", {"item": "모니터"}, requires_approval=True)
        crashed_engine.record_decision("K-RETRY", decision="approve", reviewer_id="manager-kim")
        with pytest.raises(RuntimeError, match="SIGKILL"):
            crashed_engine.resume_action("K-RETRY")

    with wf.DurableWorkflowEngine(db_file) as recovered_engine:
        requeued = recovered_engine.recover_in_progress_action(
            "K-RETRY",
            downstream_succeeded=False,
            external_ref=None,
        )
        assert requeued.state == "APPROVED"
        retried = recovered_engine.resume_action("K-RETRY")
        assert retried.state == "COMPLETED"
        assert retried.receipt_id == "B-R12-K-RETRY"
