"""Starter skeleton for Lab 08: AX Desk v0.8 Durable HITL Workflow Engine.

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 08-hitl-workflows/tests
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

CreateReturnFn = Callable[[str, str, dict[str, Any]], str]
NotifyOrRefundFn = Callable[[str, str, dict[str, Any]], None]
CompensateFn = Callable[[str, str, str], str]


@dataclass(frozen=True)
class ActionResult:
    action_key: str
    ticket_id: str
    receipt_id: str | None
    state: str
    replayed: bool
    version: int
    error: str | None = None
    compensation_id: str | None = None


@dataclass(frozen=True)
class ApprovalDecision:
    action_key: str
    ticket_id: str
    decision: str
    reviewer_id: str
    reason: str
    approved_version: int
    decided_at: str


class ApprovalBoundaryError(PermissionError):
    """Raised when an actor without approval permission attempts an approval/rejection."""


class DownstreamRejectedError(RuntimeError):
    """Raised by a downstream function only when the other system clearly answered "no".

    Any other exception (timeout, dropped connection, unexpected error) means the outcome is unknown.
    """


def _default_create_return(action_key: str, ticket_id: str, payload: dict[str, Any]) -> str:
    return f"B-{ticket_id}-{action_key}"


def _default_compensate(receipt_id: str, ticket_id: str, reason: str) -> str:
    return f"COMP-{receipt_id}"


class DurableWorkflowEngine:
    """SQLite-backed durable HITL workflow engine with idempotency & compensation.

    TODO:
    1. Initialize SQLite tables (`workflows`, `approval_events`, `state_history`)
       so state survives process restarts.
    2. Implement `submit_action(...)`:
       - If `action_key` already exists in SQLite, return the stored result with
         `replayed=True` without calling `create_return_fn` again. If the stored `ticket_id`
         differs from the new one, raise `ValueError` with "conflict" in the message.
       - Two requests with the same key can both find no row. Let only one `INSERT` through
         (`ON CONFLICT (action_key) DO NOTHING`, then check `rowcount`). The late one reads the
         saved row and follows the same rule as above. The tests send two requests at once.
       - If `requires_approval=True`, persist a `PENDING_APPROVAL` checkpoint and return.
       - If `requires_approval=False`, execute immediately and persist `COMPLETED`
         (or `COMPENSATION_REQUIRED` / `COMPENSATED` on downstream failure).
    3. Implement `record_decision(...)`:
       - Validate `decision in {"approve", "reject"}` and non-empty `reviewer_id`.
       - Raise `ApprovalBoundaryError` if `reviewer_id.strip()` is not in `self._approver_ids`.
         In a real service, take the reviewer from the authenticated session on the server,
         never from a value the caller typed in, and look up the approval permission there.
       - Raise `ValueError` with "stale" in the message if `expected_version`, the version the
         reviewer actually saw, differs from the current `request_version`.
       - Transition `PENDING_APPROVAL` -> `APPROVED` (with `approved_version = expected_version`)
         or `REJECTED`, and record an immutable event in `approval_events`.
    4. Implement `update_request_payload(...)`:
       - Update payload, increment `request_version`, and reset `APPROVED` back to
         `PENDING_APPROVAL` so stale approvals cannot execute.
       - Accept edits only in `PENDING_APPROVAL` or `APPROVED`. In any other state raise
         `ValueError` with the state name in the message.
    5. Implement `resume_action(...)`:
       - If already `COMPLETED` or `COMPENSATED`, return existing result with `replayed=True`.
       - If the request was `REJECTED`, raise `ValueError` with "rejected" in the message.
       - Enforce atomic transition from `APPROVED` where `approved_version == request_version`.
         Check and change the state in one conditional `UPDATE`: the tests let two workers read
         the same `APPROVED` row before either one writes.
       - Commit `receipt_id` immediately after `create_return_fn` succeeds; if
         `simulate_response_drop=True`, raise `ConnectionError` AFTER commit.
       - If `notify_or_refund_fn` raises `DownstreamRejectedError`, mark `COMPENSATION_REQUIRED`
         and run idempotent compensation when `auto_compensate=True`.
       - If it raises anything else, the outcome is unknown: record the error, stay `IN_PROGRESS`,
         and return the current result without compensating.
    6. Implement `recover_in_progress_action(...)`:
       - Reconcile rows left stuck in `IN_PROGRESS` after a mid-execution crash to
         `COMPLETED` (when `downstream_succeeded=True`), `COMPENSATION_REQUIRED` / `COMPENSATED`
         (when a receipt exists and `downstream_succeeded=False`), or back to `APPROVED`
         (when no external receipt was created yet).
       - Put a row stuck in `COMPENSATING` back to `COMPENSATION_REQUIRED` and compensate again.
    7. Implement `compensate(...)`, `lookup_action(...)`, and `get_state_history(...)`,
       explicitly closing file-backed SQLite connections (e.g., via `contextlib.closing`).
       - `compensate(...)` first moves `COMPENSATION_REQUIRED` -> `COMPENSATING` with a conditional
         `UPDATE`, so only one of two workers calls `compensate_fn`, then records `COMPENSATED`.
    """

    def __init__(
        self,
        db_path: str | Path = ":memory:",
        *,
        create_return_fn: CreateReturnFn | None = None,
        notify_or_refund_fn: NotifyOrRefundFn | None = None,
        compensate_fn: CompensateFn | None = None,
        approver_ids: Iterable[str] = (),
    ) -> None:
        """Fail closed: without ``approver_ids`` nobody can approve or reject."""
        self.db_path = str(db_path)
        self._approver_ids = frozenset(approver_ids)
        self._create_return_fn = create_return_fn or _default_create_return
        self._notify_or_refund_fn = notify_or_refund_fn
        self._compensate_fn = compensate_fn or _default_compensate
        raise NotImplementedError("Lab 08 starter TODO: implement DurableWorkflowEngine.__init__()")

    def __enter__(self) -> DurableWorkflowEngine:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def close(self) -> None:
        raise NotImplementedError("Lab 08 starter TODO: implement close()")

    def submit_action(
        self,
        action_key: str,
        ticket_id: str,
        payload: dict[str, Any],
        *,
        requires_approval: bool = True,
        version: int = 1,
        simulate_response_drop: bool = False,
        auto_compensate: bool = False,
    ) -> ActionResult:
        raise NotImplementedError("Lab 08 starter TODO: implement submit_action()")

    def record_decision(
        self,
        action_key: str,
        *,
        decision: str,
        reviewer_id: str,
        expected_version: int,
        reason: str = "",
    ) -> ApprovalDecision:
        raise NotImplementedError("Lab 08 starter TODO: implement record_decision()")

    def update_request_payload(
        self,
        action_key: str,
        new_payload: dict[str, Any],
    ) -> int:
        raise NotImplementedError("Lab 08 starter TODO: implement update_request_payload()")

    def resume_action(
        self,
        action_key: str,
        *,
        simulate_response_drop: bool = False,
        auto_compensate: bool = False,
    ) -> ActionResult:
        raise NotImplementedError("Lab 08 starter TODO: implement resume_action()")

    def recover_in_progress_action(
        self,
        action_key: str,
        *,
        downstream_succeeded: bool,
        external_ref: str | None = None,
        reason: str = "crash_recovery",
        auto_compensate: bool = True,
    ) -> ActionResult:
        raise NotImplementedError("Lab 08 starter TODO: implement recover_in_progress_action()")

    def compensate(self, action_key: str) -> ActionResult:
        raise NotImplementedError("Lab 08 starter TODO: implement compensate()")

    def lookup_action(self, action_key: str) -> ActionResult | None:
        raise NotImplementedError("Lab 08 starter TODO: implement lookup_action()")

    def get_state_history(self, action_key: str) -> list[str]:
        raise NotImplementedError("Lab 08 starter TODO: implement get_state_history()")
