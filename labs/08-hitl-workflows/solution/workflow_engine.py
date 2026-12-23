"""Reference production implementation for Lab 08: AX Desk v0.8 Durable HITL Workflow Engine."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterable, Iterator
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

CreateReturnFn = Callable[[str, str, dict[str, Any]], str]
NotifyOrRefundFn = Callable[[str, str, dict[str, Any]], None]
CompensateFn = Callable[[str, str, str], str]

STATE_PENDING_APPROVAL = "PENDING_APPROVAL"
STATE_APPROVED = "APPROVED"
STATE_REJECTED = "REJECTED"
STATE_IN_PROGRESS = "IN_PROGRESS"
STATE_COMPLETED = "COMPLETED"
STATE_COMPENSATION_REQUIRED = "COMPENSATION_REQUIRED"
STATE_COMPENSATING = "COMPENSATING"
STATE_COMPENSATED = "COMPENSATED"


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


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _default_create_return(action_key: str, ticket_id: str, payload: dict[str, Any]) -> str:
    return f"B-{ticket_id}-{action_key}"


def _default_compensate(receipt_id: str, ticket_id: str, reason: str) -> str:
    return f"COMP-{receipt_id}"


class DurableWorkflowEngine:
    """SQLite-backed durable HITL workflow engine with idempotency & compensation."""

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
        self._memory_conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._memory_conn = sqlite3.connect(self.db_path)
            self._memory_conn.row_factory = sqlite3.Row
        self._init_schema()

    def __enter__(self) -> DurableWorkflowEngine:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        if self._memory_conn is not None:
            yield self._memory_conn
            return
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            yield conn

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        with self._connection() as conn:
            with conn:
                yield conn

    def _init_schema(self) -> None:
        with self._transaction() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS workflows (
                    action_key TEXT PRIMARY KEY,
                    ticket_id TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    state TEXT NOT NULL,
                    request_version INTEGER NOT NULL,
                    approved_version INTEGER,
                    receipt_id TEXT,
                    compensation_id TEXT,
                    error TEXT,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS approval_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action_key TEXT NOT NULL,
                    ticket_id TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    reviewer_id TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    approved_version INTEGER NOT NULL,
                    decided_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS state_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action_key TEXT NOT NULL,
                    state TEXT NOT NULL,
                    recorded_at TEXT NOT NULL
                );
                """
            )

    def close(self) -> None:
        if self._memory_conn is not None:
            self._memory_conn.close()
            self._memory_conn = None

    def _record_state(self, conn: sqlite3.Connection, action_key: str, state: str) -> None:
        conn.execute(
            "INSERT INTO state_history (action_key, state, recorded_at) VALUES (?, ?, ?)",
            (action_key, state, _utc_now()),
        )

    def _row_to_result(self, row: sqlite3.Row, *, replayed: bool) -> ActionResult:
        return ActionResult(
            action_key=row["action_key"],
            ticket_id=row["ticket_id"],
            receipt_id=row["receipt_id"],
            state=row["state"],
            replayed=replayed,
            version=row["request_version"],
            error=row["error"],
            compensation_id=row["compensation_id"],
        )

    def _fetch_row(self, action_key: str) -> sqlite3.Row | None:
        with self._connection() as conn:
            return conn.execute(
                "SELECT * FROM workflows WHERE action_key = ?",
                (action_key,),
            ).fetchone()

    def _replay_submit(self, row: sqlite3.Row, ticket_id: str) -> ActionResult:
        """Answer a repeated ``action_key`` with the saved action, never with a new one."""
        if row["ticket_id"] != ticket_id:
            raise ValueError(
                f"Idempotency key conflict: {row['action_key']} belongs to {row['ticket_id']}, not {ticket_id}"
            )
        return self._row_to_result(row, replayed=True)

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
        if not action_key.strip():
            raise ValueError("action_key must not be empty")
        if not ticket_id.strip():
            raise ValueError("ticket_id must not be empty")

        existing = self._fetch_row(action_key)
        if existing is not None:
            return self._replay_submit(existing, ticket_id)

        payload_json = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        now = _utc_now()
        initial_state = STATE_PENDING_APPROVAL if requires_approval else STATE_APPROVED
        approved_version = None if requires_approval else version

        # Another request may have saved the same key after the lookup above. The primary key
        # lets only one INSERT through, and only that caller goes on to run the action.
        with self._transaction() as conn:
            cur = conn.execute(
                """
                INSERT INTO workflows (
                    action_key, ticket_id, payload_json, state,
                    request_version, approved_version, receipt_id,
                    compensation_id, error, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, NULL, NULL, NULL, ?)
                ON CONFLICT (action_key) DO NOTHING
                """,
                (
                    action_key,
                    ticket_id,
                    payload_json,
                    initial_state,
                    version,
                    approved_version,
                    now,
                ),
            )
            created = cur.rowcount == 1
            if created:
                self._record_state(conn, action_key, initial_state)

        if not created:
            existing = self._fetch_row(action_key)
            assert existing is not None
            return self._replay_submit(existing, ticket_id)

        if requires_approval:
            row = self._fetch_row(action_key)
            assert row is not None
            return self._row_to_result(row, replayed=False)

        return self.resume_action(
            action_key,
            simulate_response_drop=simulate_response_drop,
            auto_compensate=auto_compensate,
        )

    def record_decision(
        self,
        action_key: str,
        *,
        decision: str,
        reviewer_id: str,
        expected_version: int,
        reason: str = "",
    ) -> ApprovalDecision:
        """Record a decision on ``expected_version``, the version the reviewer actually saw."""
        if decision not in {"approve", "reject"}:
            raise ValueError(f"decision must be 'approve' or 'reject', got {decision!r}")
        if not reviewer_id.strip():
            raise ValueError("reviewer_id must not be empty")
        # In a real service, take the reviewer from the authenticated session on the server,
        # never from a value the caller typed in, and look up the approval permission there.
        if reviewer_id.strip() not in self._approver_ids:
            raise ApprovalBoundaryError(
                f"Reviewer {reviewer_id!r} cannot {decision} {action_key}"
            )

        row = self._fetch_row(action_key)
        if row is None:
            raise KeyError(f"Unknown action_key: {action_key}")
        if row["state"] != STATE_PENDING_APPROVAL:
            raise ValueError(
                f"Cannot record decision for {action_key} in state {row['state']}"
            )
        if row["request_version"] != expected_version:
            raise ValueError(
                f"Stale view of {action_key}: reviewer saw version {expected_version}, "
                f"current version is {row['request_version']}"
            )

        now = _utc_now()
        next_state = STATE_APPROVED if decision == "approve" else STATE_REJECTED
        approved_version = expected_version if decision == "approve" else 0
        error_msg = None if decision == "approve" else (reason or "rejected_by_reviewer")

        with self._transaction() as conn:
            cur = conn.execute(
                """
                UPDATE workflows
                SET state = ?, approved_version = ?, error = ?, updated_at = ?
                WHERE action_key = ? AND state = ? AND request_version = ?
                """,
                (
                    next_state,
                    approved_version if decision == "approve" else None,
                    error_msg,
                    now,
                    action_key,
                    STATE_PENDING_APPROVAL,
                    expected_version,
                ),
            )
            if cur.rowcount != 1:
                raise RuntimeError(f"Concurrent decision or edit detected for {action_key}")
            conn.execute(
                """
                INSERT INTO approval_events (
                    action_key, ticket_id, decision, reviewer_id,
                    reason, approved_version, decided_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    action_key,
                    row["ticket_id"],
                    decision,
                    reviewer_id.strip(),
                    reason,
                    approved_version,
                    now,
                ),
            )
            self._record_state(conn, action_key, next_state)

        return ApprovalDecision(
            action_key=action_key,
            ticket_id=row["ticket_id"],
            decision=decision,
            reviewer_id=reviewer_id.strip(),
            reason=reason,
            approved_version=approved_version,
            decided_at=now,
        )

    def update_request_payload(
        self,
        action_key: str,
        new_payload: dict[str, Any],
    ) -> int:
        row = self._fetch_row(action_key)
        if row is None:
            raise KeyError(f"Unknown action_key: {action_key}")
        # Once execution starts (or the request is rejected), a new request needs a new action_key.
        if row["state"] not in {STATE_PENDING_APPROVAL, STATE_APPROVED}:
            raise ValueError(f"Cannot modify payload of {action_key} in state {row['state']}")

        new_version = int(row["request_version"]) + 1
        payload_json = json.dumps(new_payload, ensure_ascii=False, sort_keys=True)
        now = _utc_now()

        with self._transaction() as conn:
            cur = conn.execute(
                """
                UPDATE workflows
                SET payload_json = ?, request_version = ?, state = ?, updated_at = ?
                WHERE action_key = ? AND state = ? AND request_version = ?
                """,
                (
                    payload_json,
                    new_version,
                    STATE_PENDING_APPROVAL,
                    now,
                    action_key,
                    row["state"],
                    row["request_version"],
                ),
            )
            if cur.rowcount != 1:
                raise RuntimeError(f"Concurrent transition detected for {action_key}")
            self._record_state(conn, action_key, STATE_PENDING_APPROVAL)

        return new_version

    def resume_action(
        self,
        action_key: str,
        *,
        simulate_response_drop: bool = False,
        auto_compensate: bool = False,
    ) -> ActionResult:
        row = self._fetch_row(action_key)
        if row is None:
            raise KeyError(f"Unknown action_key: {action_key}")

        # Idempotent replay for already-committed terminal states
        if row["state"] in {STATE_COMPLETED, STATE_COMPENSATED}:
            return self._row_to_result(row, replayed=True)

        if row["state"] == STATE_REJECTED:
            raise ValueError(f"Action {action_key} was rejected and cannot be resumed")

        if row["state"] == STATE_COMPENSATION_REQUIRED:
            if auto_compensate:
                return self.compensate(action_key)
            return self._row_to_result(row, replayed=True)

        if row["state"] != STATE_APPROVED:
            raise ValueError(
                f"Action {action_key} is in state {row['state']}, expected {STATE_APPROVED}"
            )

        if row["approved_version"] != row["request_version"]:
            raise ValueError(
                f"Stale approval for {action_key}: approved_version={row['approved_version']} "
                f"!= request_version={row['request_version']}"
            )

        # Optimistic concurrency guard: only one caller wins APPROVED -> IN_PROGRESS
        now = _utc_now()
        with self._transaction() as conn:
            cur = conn.execute(
                """
                UPDATE workflows
                SET state = ?, updated_at = ?
                WHERE action_key = ?
                  AND state = ?
                  AND approved_version = ?
                  AND request_version = ?
                """,
                (
                    STATE_IN_PROGRESS,
                    now,
                    action_key,
                    STATE_APPROVED,
                    row["approved_version"],
                    row["request_version"],
                ),
            )
            if cur.rowcount != 1:
                raise RuntimeError(f"Concurrent or stale transition detected for {action_key}")
            self._record_state(conn, action_key, STATE_IN_PROGRESS)

        payload = json.loads(row["payload_json"])
        ticket_id = row["ticket_id"]

        # Step 1: Create return and commit receipt_id durably BEFORE downstream steps
        receipt_id = self._create_return_fn(action_key, ticket_id, payload)
        with self._transaction() as conn:
            conn.execute(
                "UPDATE workflows SET receipt_id = ?, updated_at = ? WHERE action_key = ?",
                (receipt_id, _utc_now(), action_key),
            )

        # Step 2: Optional downstream notification / refund step.
        # Only a clear rejection leads to compensation. For any other error the refund may have
        # gone through, so stay IN_PROGRESS until someone looks up the result and calls
        # recover_in_progress_action().
        if self._notify_or_refund_fn is not None:
            try:
                self._notify_or_refund_fn(receipt_id, ticket_id, payload)
            except DownstreamRejectedError as exc:
                err_msg = f"downstream_rejected: {exc}"
                with self._transaction() as conn:
                    conn.execute(
                        """
                        UPDATE workflows
                        SET state = ?, error = ?, updated_at = ?
                        WHERE action_key = ?
                        """,
                        (STATE_COMPENSATION_REQUIRED, err_msg, _utc_now(), action_key),
                    )
                    self._record_state(conn, action_key, STATE_COMPENSATION_REQUIRED)
                if auto_compensate:
                    return self.compensate(action_key)
                failed_row = self._fetch_row(action_key)
                assert failed_row is not None
                return self._row_to_result(failed_row, replayed=False)
            except Exception as exc:  # noqa: BLE001 - the outcome is unknown, not failed
                with self._transaction() as conn:
                    conn.execute(
                        "UPDATE workflows SET error = ?, updated_at = ? WHERE action_key = ?",
                        (f"outcome_unknown: {exc}", _utc_now(), action_key),
                    )
                unknown_row = self._fetch_row(action_key)
                assert unknown_row is not None
                return self._row_to_result(unknown_row, replayed=False)

        # Step 3: Mark COMPLETED durably
        with self._transaction() as conn:
            conn.execute(
                """
                UPDATE workflows
                SET state = ?, error = NULL, updated_at = ?
                WHERE action_key = ?
                """,
                (STATE_COMPLETED, _utc_now(), action_key),
            )
            self._record_state(conn, action_key, STATE_COMPLETED)

        # Simulate network drop AFTER server has durably committed B-71
        if simulate_response_drop:
            raise ConnectionError(
                f"Simulated network drop after committing receipt {receipt_id} for {action_key}"
            )

        done_row = self._fetch_row(action_key)
        assert done_row is not None
        return self._row_to_result(done_row, replayed=False)

    def recover_in_progress_action(
        self,
        action_key: str,
        *,
        downstream_succeeded: bool,
        external_ref: str | None = None,
        reason: str = "crash_recovery",
        auto_compensate: bool = True,
    ) -> ActionResult:
        """Reconcile an action stuck in ``IN_PROGRESS`` after a crash or a lost reply.

        Call this only after looking up the result in the downstream system.

        - If ``downstream_succeeded=True``: commits ``external_ref`` (or persisted ``receipt_id``)
          and transitions ``IN_PROGRESS -> COMPLETED``.
        - If ``downstream_succeeded=False`` and a receipt/external_ref exists: transitions
          ``IN_PROGRESS -> COMPENSATION_REQUIRED`` (and executes ``compensate()`` to
          ``COMPENSATED`` when ``auto_compensate=True``).
        - If ``downstream_succeeded=False`` and no receipt exists: transitions safely back
          ``IN_PROGRESS -> APPROVED`` so the action can be retried via ``resume_action()``.
        - An action stuck in ``COMPENSATING`` goes back to ``COMPENSATION_REQUIRED``. The
          compensation then runs again, so ``compensate_fn`` must be idempotent per receipt.
        """
        row = self._fetch_row(action_key)
        if row is None:
            raise KeyError(f"Unknown action_key: {action_key}")

        if row["state"] in {STATE_COMPLETED, STATE_COMPENSATED}:
            return self._row_to_result(row, replayed=True)

        stuck_state = row["state"]
        if stuck_state not in {STATE_IN_PROGRESS, STATE_COMPENSATING}:
            raise ValueError(
                f"Cannot recover {action_key} in state {stuck_state}; expected {STATE_IN_PROGRESS}"
            )
        if stuck_state == STATE_COMPENSATING and downstream_succeeded:
            raise ValueError(f"{action_key} is already being compensated")

        resolved_receipt = (external_ref or row["receipt_id"] or "").strip() or None
        now = _utc_now()

        if downstream_succeeded:
            if not resolved_receipt:
                raise ValueError(
                    "external_ref or persisted receipt_id is required when downstream_succeeded=True"
                )
            with self._transaction() as conn:
                cur = conn.execute(
                    """
                    UPDATE workflows
                    SET state = ?, receipt_id = ?, error = NULL, updated_at = ?
                    WHERE action_key = ? AND state = ?
                    """,
                    (STATE_COMPLETED, resolved_receipt, now, action_key, STATE_IN_PROGRESS),
                )
                if cur.rowcount != 1:
                    raise RuntimeError(f"Concurrent recovery detected for {action_key}")
                self._record_state(conn, action_key, STATE_COMPLETED)
            recovered = self._fetch_row(action_key)
            assert recovered is not None
            return self._row_to_result(recovered, replayed=False)

        if resolved_receipt is not None:
            with self._transaction() as conn:
                cur = conn.execute(
                    """
                    UPDATE workflows
                    SET state = ?, receipt_id = ?, error = ?, updated_at = ?
                    WHERE action_key = ? AND state = ?
                    """,
                    (
                        STATE_COMPENSATION_REQUIRED,
                        resolved_receipt,
                        reason,
                        now,
                        action_key,
                        stuck_state,
                    ),
                )
                if cur.rowcount != 1:
                    raise RuntimeError(f"Concurrent recovery detected for {action_key}")
                self._record_state(conn, action_key, STATE_COMPENSATION_REQUIRED)
            if auto_compensate:
                return self.compensate(action_key)
            recovered = self._fetch_row(action_key)
            assert recovered is not None
            return self._row_to_result(recovered, replayed=False)

        with self._transaction() as conn:
            cur = conn.execute(
                """
                UPDATE workflows
                SET state = ?, error = ?, updated_at = ?
                WHERE action_key = ? AND state = ?
                """,
                (STATE_APPROVED, reason, now, action_key, STATE_IN_PROGRESS),
            )
            if cur.rowcount != 1:
                raise RuntimeError(f"Concurrent recovery detected for {action_key}")
            self._record_state(conn, action_key, STATE_APPROVED)
        recovered = self._fetch_row(action_key)
        assert recovered is not None
        return self._row_to_result(recovered, replayed=False)

    def compensate(self, action_key: str) -> ActionResult:
        row = self._fetch_row(action_key)
        if row is None:
            raise KeyError(f"Unknown action_key: {action_key}")

        if row["state"] == STATE_COMPENSATED:
            return self._row_to_result(row, replayed=True)

        if row["state"] != STATE_COMPENSATION_REQUIRED:
            raise ValueError(
                f"Cannot compensate {action_key} in state {row['state']}"
            )

        receipt_id = row["receipt_id"]
        if not receipt_id:
            raise ValueError(f"No receipt_id recorded for {action_key}")

        # Same guard as resume_action(): only one caller wins the right to run the compensation
        with self._transaction() as conn:
            cur = conn.execute(
                "UPDATE workflows SET state = ?, updated_at = ? WHERE action_key = ? AND state = ?",
                (STATE_COMPENSATING, _utc_now(), action_key, STATE_COMPENSATION_REQUIRED),
            )
            if cur.rowcount != 1:
                raise RuntimeError(f"Concurrent compensation detected for {action_key}")
            self._record_state(conn, action_key, STATE_COMPENSATING)

        comp_id = self._compensate_fn(receipt_id, row["ticket_id"], row["error"] or "")
        with self._transaction() as conn:
            conn.execute(
                """
                UPDATE workflows
                SET state = ?, compensation_id = ?, updated_at = ?
                WHERE action_key = ?
                """,
                (STATE_COMPENSATED, comp_id, _utc_now(), action_key),
            )
            self._record_state(conn, action_key, STATE_COMPENSATED)

        comp_row = self._fetch_row(action_key)
        assert comp_row is not None
        return self._row_to_result(comp_row, replayed=False)

    def lookup_action(self, action_key: str) -> ActionResult | None:
        row = self._fetch_row(action_key)
        if row is None:
            return None
        return self._row_to_result(row, replayed=True)

    def get_state_history(self, action_key: str) -> list[str]:
        with self._connection() as conn:
            rows = conn.execute(
                "SELECT state FROM state_history WHERE action_key = ? ORDER BY id ASC",
                (action_key,),
            ).fetchall()
        return [str(r["state"]) for r in rows]
