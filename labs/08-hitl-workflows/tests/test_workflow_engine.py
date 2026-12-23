"""Automated verification tests for Lab 08 (AX Desk v0.8 Durable HITL Workflow)."""

from __future__ import annotations

import importlib.util
import os
import sqlite3
import sys
import threading
import time
from collections.abc import Callable
from contextlib import closing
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


def _race(
    db_file: Path, call: Callable[[], object], rival: Callable[[], object] | None = None
) -> list[object]:
    """Run ``call`` and ``rival`` (default: ``call`` again) in two threads.

    Both threads read the database before either one can write.
    """
    outcomes: list[object] = []

    def run(target: Callable[[], object]) -> None:
        try:
            outcomes.append(target())
        except Exception as exc:  # noqa: BLE001 - the losing thread may raise
            outcomes.append(exc)

    threads = [threading.Thread(target=run, args=(target,)) for target in (call, rival or call)]
    with closing(sqlite3.connect(db_file, isolation_level=None)) as blocker:
        blocker.execute("BEGIN IMMEDIATE")  # readers pass, writers wait
        for thread in threads:
            thread.start()
        time.sleep(0.3)
        blocker.execute("ROLLBACK")
    for thread in threads:
        thread.join(timeout=30)
    assert len(outcomes) == 2
    return outcomes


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
            no_approvers.record_decision(
                "K1", decision="approve", reviewer_id="manager-kim", expected_version=1
            )

    engine = wf.DurableWorkflowEngine(
        ":memory:", create_return_fn=create_return, approver_ids=APPROVERS
    )
    engine.submit_action("K1", "R05", {"item": "키보드", "qty": 1}, requires_approval=True)

    # A service account, a bot, and a person without permission can neither approve nor reject
    for outsider in ("svc-ax-desk", "system", "batch-job", "manager-park"):
        for attempt in ("approve", "reject"):
            with pytest.raises(wf.ApprovalBoundaryError):
                engine.record_decision(
                    "K1", decision=attempt, reviewer_id=outsider, expected_version=1, reason="확인"
                )
    assert engine.get_state_history("K1") == ["PENDING_APPROVAL"]

    decision = engine.record_decision(
        "K1",
        decision="approve",
        reviewer_id="manager-kim",
        expected_version=1,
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
        expected_version=1,
        reason="반품 기한 초과",
    )
    assert decision.decision == "reject"

    with pytest.raises(ValueError, match="rejected"):
        engine.resume_action("K2")
    # A rejected request cannot be edited back into the approval queue
    with pytest.raises(ValueError, match="REJECTED"):
        engine.update_request_payload("K2", {"item": "모니터", "qty": 2})
    assert engine.get_state_history("K2") == ["PENDING_APPROVAL", "REJECTED"]
    assert called is False
    engine.close()


def test_same_key_creates_one_receipt_after_network_drop_and_when_two_workers_resume(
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
    engine.record_decision("K1", decision="approve", reviewer_id="manager-kim", expected_version=1)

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

    # Two workers read the same APPROVED row, then both try to resume it
    engine.submit_action("K3", "R03", {"item": "마우스", "qty": 1}, requires_approval=True)
    engine.record_decision("K3", decision="approve", reviewer_id="manager-kim", expected_version=1)
    engine.close()

    def resume_in_own_worker() -> object:
        with wf.DurableWorkflowEngine(db_file, create_return_fn=create_return) as worker:
            return worker.resume_action("K3")

    outcomes = _race(db_file, resume_in_own_worker)
    assert create_calls == 2, outcomes  # K1 once, K3 once


def test_payload_change_after_approval_invalidates_stale_version() -> None:
    engine = wf.DurableWorkflowEngine(":memory:", approver_ids=APPROVERS)
    engine.submit_action("K6", "R06", {"pickup_address": "서울시 강남구"}, requires_approval=True)
    engine.record_decision("K6", decision="approve", reviewer_id="manager-lee", expected_version=1)

    # Customer edits pickup address before execution (version 1 -> 2)
    new_ver = engine.update_request_payload("K6", {"pickup_address": "서울시 마포구"})
    assert new_ver == 2

    # Attempting to resume without re-approval must fail
    with pytest.raises(ValueError, match="PENDING_APPROVAL"):
        engine.resume_action("K6")

    # A reviewer whose screen still shows version 1 can neither approve nor reject version 2
    for attempt in ("approve", "reject"):
        with pytest.raises(ValueError, match="(?i)stale"):
            engine.record_decision(
                "K6", decision=attempt, reviewer_id="manager-lee", expected_version=1
            )
    assert engine.lookup_action("K6").state == "PENDING_APPROVAL"

    # Re-approve version 2 -> now resume succeeds
    decision = engine.record_decision(
        "K6", decision="approve", reviewer_id="manager-lee", expected_version=2
    )
    assert decision.approved_version == 2
    res = engine.resume_action("K6")
    assert res.state == "COMPLETED"
    assert res.version == 2
    engine.close()


def test_partial_failure_marks_compensation_required_and_compensates_idempotently(
    tmp_path: Path,
) -> None:
    db_file = tmp_path / "compensation.db"
    comp_calls = 0

    def create_return(action_key: str, ticket_id: str, payload: dict[str, object]) -> str:
        return "B-71"

    def failing_refund(receipt_id: str, ticket_id: str, payload: dict[str, object]) -> None:
        raise wf.DownstreamRejectedError("refund rejected: closed account")

    def compensate(receipt_id: str, ticket_id: str, reason: str) -> str:
        nonlocal comp_calls
        comp_calls += 1
        return f"COMP-{receipt_id}"

    engine = wf.DurableWorkflowEngine(
        db_file,
        create_return_fn=create_return,
        notify_or_refund_fn=failing_refund,
        compensate_fn=compensate,
        approver_ids=APPROVERS,
    )
    engine.submit_action("K7", "R07", {"amount": 46000}, requires_approval=True)
    engine.record_decision("K7", decision="approve", reviewer_id="manager-kim", expected_version=1)

    # Refund is clearly rejected after B-71 creation -> marks COMPENSATION_REQUIRED
    failed = engine.resume_action("K7", auto_compensate=False)
    assert failed.state == "COMPENSATION_REQUIRED"
    assert failed.receipt_id == "B-71"
    assert failed.error is not None and "closed account" in failed.error

    # B-71 exists already: editing and re-approving here would create a second receipt
    with pytest.raises(ValueError, match="COMPENSATION_REQUIRED"):
        engine.update_request_payload("K7", {"amount": 50000})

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

    # Two workers read the same COMPENSATION_REQUIRED row, then both try to compensate it
    engine.submit_action("K71", "R71", {"amount": 12000}, requires_approval=False)
    engine.close()

    def compensate_in_own_worker() -> object:
        with wf.DurableWorkflowEngine(db_file, compensate_fn=compensate) as worker:
            return worker.compensate("K71")

    outcomes = _race(db_file, compensate_in_own_worker)
    assert comp_calls == 2, outcomes  # K7 once, K71 once


def test_auto_compensate_records_full_state_history() -> None:
    def failing_notify(receipt_id: str, ticket_id: str, payload: dict[str, object]) -> None:
        raise wf.DownstreamRejectedError("SMS gateway rejected the number")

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
        "COMPENSATING",
        "COMPENSATED",
    ]
    engine.close()


def test_idempotency_key_conflict_with_different_ticket_raises() -> None:
    engine = wf.DurableWorkflowEngine(":memory:")
    engine.submit_action("K1", "R05", {"item": "키보드"}, requires_approval=True)
    with pytest.raises(ValueError, match="conflict"):
        engine.submit_action("K1", "R99", {"item": "다른주문"}, requires_approval=True)
    engine.close()


def test_simultaneous_submits_with_same_key_run_once_and_both_get_the_saved_action(
    tmp_path: Path,
) -> None:
    db_file = tmp_path / "submit_race.db"
    created: list[str] = []

    def create_return(action_key: str, ticket_id: str, payload: dict[str, object]) -> str:
        created.append(action_key)
        return "B-71"

    wf.DurableWorkflowEngine(db_file).close()  # create the tables before the race

    def submit(action_key: str, requires_approval: bool) -> object:
        with wf.DurableWorkflowEngine(db_file, create_return_fn=create_return) as worker:
            return worker.submit_action(
                action_key, "R05", {"item": "키보드", "qty": 1}, requires_approval=requires_approval
            )

    # Both requests find no K1 row, then both try to save one
    waiting = _race(db_file, lambda: submit("K1", True))
    assert [getattr(r, "state", r) for r in waiting] == ["PENDING_APPROVAL"] * 2
    assert sorted(r.replayed for r in waiting) == [False, True]

    # Without approval the winner goes on to create the return. The late request must not.
    executed = _race(db_file, lambda: submit("K2", False))
    assert [getattr(r, "action_key", r) for r in executed] == ["K2", "K2"]
    assert sorted(r.replayed for r in executed) == [False, True]
    assert next(r for r in executed if not r.replayed).receipt_id == "B-71"
    assert created == ["K2"]

    with wf.DurableWorkflowEngine(db_file) as engine:
        assert engine.get_state_history("K1") == ["PENDING_APPROVAL"]
        assert engine.get_state_history("K2") == ["APPROVED", "IN_PROGRESS", "COMPLETED"]


def test_simultaneous_submits_with_same_key_but_different_content_keep_the_first(
    tmp_path: Path,
) -> None:
    db_file = tmp_path / "submit_conflict_race.db"
    created: list[tuple[str, str, object]] = []

    def create_return(action_key: str, ticket_id: str, payload: dict[str, object]) -> str:
        created.append((action_key, ticket_id, payload["qty"]))
        return "B-71"

    wf.DurableWorkflowEngine(db_file).close()  # create the tables before the race

    def submit(action_key: str, ticket_id: str, qty: int) -> tuple[int, object]:
        with wf.DurableWorkflowEngine(db_file, create_return_fn=create_return) as worker:
            result = worker.submit_action(
                action_key, ticket_id, {"item": "키보드", "qty": qty}, requires_approval=False
            )
            return qty, result

    # Another ticket: the late request gets the same conflict error as a request sent later
    outcomes = _race(db_file, lambda: submit("K1", "R05", 1), lambda: submit("K1", "R99", 1))
    errors = [o for o in outcomes if isinstance(o, Exception)]
    assert len(errors) == 1, outcomes
    assert isinstance(errors[0], ValueError) and "conflict" in str(errors[0])
    _, saved = next(o for o in outcomes if isinstance(o, tuple))
    assert created == [("K1", saved.ticket_id, 1)]
    with wf.DurableWorkflowEngine(db_file) as engine:
        assert engine.lookup_action("K1").ticket_id == saved.ticket_id

    # Same ticket, another payload: the saved request stays and is the only one that runs
    created.clear()
    outcomes = _race(db_file, lambda: submit("K2", "R05", 1), lambda: submit("K2", "R05", 2))
    assert all(isinstance(o, tuple) for o in outcomes), outcomes
    saved_qty = [qty for qty, result in outcomes if not result.replayed]
    assert len(saved_qty) == 1, outcomes
    assert created == [("K2", "R05", saved_qty[0])]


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
        crashed_engine.record_decision(
            "K-OK", decision="approve", reviewer_id="manager-kim", expected_version=1
        )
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
        crashed_engine.record_decision(
            "K-COMP", decision="approve", reviewer_id="manager-kim", expected_version=1
        )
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
        crashed_engine.record_decision(
            "K-RETRY", decision="approve", reviewer_id="manager-kim", expected_version=1
        )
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

    # 4. The refund reply times out: the outcome is unknown, so nothing is compensated until
    #    someone looks up the refund. Here the lookup finds that the refund went through.
    cancelled: list[str] = []

    def refund_reply_lost(receipt_id: str, ticket_id: str, payload: dict[str, object]) -> None:
        raise TimeoutError("refund reply timed out")

    def cancel(receipt_id: str, ticket_id: str, reason: str) -> str:
        cancelled.append(receipt_id)
        if len(cancelled) == 1:
            raise RuntimeError("worker SIGKILL mid-compensation")
        return f"COMP-{receipt_id}"

    with wf.DurableWorkflowEngine(
        db_file, notify_or_refund_fn=refund_reply_lost, compensate_fn=cancel
    ) as engine:
        unknown = engine.submit_action(
            "K-PAID", "R13", {"amount": 46000}, requires_approval=False, auto_compensate=True
        )
        assert unknown.state == "IN_PROGRESS"
        assert unknown.receipt_id == "B-R13-K-PAID"
        assert cancelled == []
        paid = engine.recover_in_progress_action("K-PAID", downstream_succeeded=True)
        assert paid.state == "COMPLETED"
        assert paid.receipt_id == "B-R13-K-PAID"
        assert cancelled == []

        # The lookup finds no refund, but the worker dies while cancelling the receipt
        engine.submit_action("K-UNPAID", "R14", {"amount": 9000}, requires_approval=False)
        with pytest.raises(RuntimeError, match="mid-compensation"):
            engine.recover_in_progress_action("K-UNPAID", downstream_succeeded=False)
        stuck_comp = engine.lookup_action("K-UNPAID")
        assert stuck_comp is not None and stuck_comp.state == "COMPENSATING"
        settled = engine.recover_in_progress_action("K-UNPAID", downstream_succeeded=False)
        assert settled.state == "COMPENSATED"
        assert cancelled == ["B-R14-K-UNPAID", "B-R14-K-UNPAID"]
