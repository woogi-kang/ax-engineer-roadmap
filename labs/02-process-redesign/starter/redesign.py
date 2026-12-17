"""Starter skeleton for Lab 02: AX Desk v0.2 Process Redesign & State Machine.

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 02-process-redesign/tests
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum


class TicketState(str, Enum):
    RECEIVED = "RECEIVED"
    TRIAGED = "TRIAGED"
    AUTO_GUIDED = "AUTO_GUIDED"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    COMPLETED = "COMPLETED"


ALLOWED_TRANSITIONS: dict[TicketState, frozenset[TicketState]] = {
    TicketState.RECEIVED: frozenset({TicketState.TRIAGED}),
    TicketState.TRIAGED: frozenset({TicketState.AUTO_GUIDED, TicketState.PENDING_APPROVAL}),
    TicketState.AUTO_GUIDED: frozenset({TicketState.COMPLETED}),
    TicketState.PENDING_APPROVAL: frozenset({TicketState.APPROVED, TicketState.REJECTED}),
    TicketState.APPROVED: frozenset({TicketState.COMPLETED}),
    TicketState.REJECTED: frozenset({TicketState.COMPLETED}),
    TicketState.COMPLETED: frozenset(),
}

VALID_STEP_OWNERS: frozenset[str] = frozenset({"human", "system", "approver"})


def is_valid_human_actor(actor: str) -> bool:
    """Validate that an actor identifier represents an explicit human approver.

    TODO:
    - Require a well-formed non-empty identifier starting with a letter.
    - Reject automated/non-human identifiers: empty, ``system``, ``bot``, ``ai_*``,
      ``*agent*``, ``llm``, ``gpt*``, ``claude*``, ``gemini*``, ``auto*``, ``model*``, etc.
    """
    raise NotImplementedError("Lab 02 starter TODO: implement is_valid_human_actor()")


class IllegalStateTransitionError(ValueError):
    """Raised when an invalid ticket state transition is attempted."""


class ApprovalBoundaryError(PermissionError):
    """Raised when a non-human actor attempts an approval/rejection decision."""


@dataclass(frozen=True)
class TransitionRecord:
    ticket_id: str
    from_state: TicketState
    to_state: TicketState
    actor: str
    reason: str
    timestamp_utc: str


class TicketStateMachine:
    """Explicit state machine with audit trail for AX Desk tickets."""

    def __init__(self, ticket_id: str, initial_state: TicketState = TicketState.RECEIVED) -> None:
        self.ticket_id = ticket_id
        self._state = initial_state
        self._audit_log: list[TransitionRecord] = []

    @property
    def state(self) -> TicketState:
        return self._state

    @property
    def audit_log(self) -> tuple[TransitionRecord, ...]:
        return tuple(self._audit_log)

    def transition(self, to_state: TicketState, *, actor: str, reason: str = "") -> TransitionRecord:
        """Validate and execute a state transition, recording an audit entry.

        TODO:
        1. Check ALLOWED_TRANSITIONS[self._state]; if to_state is not allowed,
           raise IllegalStateTransitionError.
        2. If to_state in {TicketState.APPROVED, TicketState.REJECTED}:
           - Reject if not is_valid_human_actor(actor) (raise ApprovalBoundaryError).
           - Reject if not reason.strip() (raise ValueError).
        3. Update self._state and append a TransitionRecord with UTC ISO timestamp.
        4. Return the created TransitionRecord.
        """
        raise NotImplementedError("Lab 02 starter TODO: implement TicketStateMachine.transition()")


@dataclass(frozen=True)
class ProcessStep:
    name: str
    active_work_min: float
    wait_min: float = 0.0
    owner: str = "human"  # "human" | "system" | "approver"


@dataclass(frozen=True)
class ProcessSummary:
    total_elapsed_min: float
    operator_active_min: float
    system_active_min: float
    approval_wait_min: float
    approver_active_min: float = 0.0


@dataclass(frozen=True)
class ProcessComparisonReport:
    as_is: ProcessSummary
    to_be: ProcessSummary
    elapsed_saved_min_per_run: float
    active_saved_min_per_run: float
    gross_monthly_saved_min: float
    net_monthly_saved_min: float
    monthly_net_benefit_krw: float
    payback_months: float | None
    six_month_roi_pct: float
    bottleneck_warning: str | None


def analyze_process(steps: list[ProcessStep]) -> ProcessSummary:
    """Separate elapsed lead time, operator/approver active time, system time, and wait time.

    TODO:
    - Validate that active_work_min >= 0, wait_min >= 0, and owner in VALID_STEP_OWNERS.
    - total_elapsed_min = sum(s.active_work_min + s.wait_min for s in steps)
    - operator_active_min = sum(s.active_work_min for s in steps if s.owner == "human")
    - system_active_min = sum(s.active_work_min for s in steps if s.owner == "system")
    - approver_active_min = sum(s.active_work_min for s in steps if s.owner == "approver")
    - approval_wait_min = sum(s.wait_min for s in steps)
    """
    raise NotImplementedError("Lab 02 starter TODO: implement analyze_process()")


def compare_as_is_to_be(
    as_is_steps: list[ProcessStep],
    to_be_steps: list[ProcessStep],
    *,
    working_days_per_month: int = 20,
    monthly_maintenance_min: float = 60.0,
    hourly_rate_krw: int = 30_000,
    monthly_tool_cost_krw: int = 20_000,
    build_hours: float = 12.0,
) -> ProcessComparisonReport:
    """Compare AS-IS vs TO-BE process steps and compute net monthly savings and bottleneck warnings.

    TODO:
    - Analyze both as_is_steps and to_be_steps via analyze_process().
    - Compute elapsed_saved_min_per_run and active_saved_min_per_run.
    - gross_monthly_saved_min = active_saved_min_per_run * working_days_per_month
    - net_monthly_saved_min = gross_monthly_saved_min - monthly_maintenance_min
    - monthly_net_benefit_krw = (net_monthly_saved_min / 60.0) * hourly_rate_krw - monthly_tool_cost_krw
    - initial_build_cost_krw = build_hours * hourly_rate_krw
    - payback_months = round(initial_build_cost_krw / monthly_net_benefit_krw, 2) if monthly_net_benefit_krw > 0 else None
    - six_month_roi_pct = round(((monthly_net_benefit_krw * 6 - initial_build_cost_krw) / (initial_build_cost_krw + monthly_tool_cost_krw * 6)) * 100.0, 2)
    - Set bottleneck_warning:
      - If net_monthly_saved_min <= 0 -> "maintenance_erases_savings"
      - Else if active_saved_min_per_run > 0 and elapsed_saved_min_per_run <= 0 and to_be.approval_wait_min > as_is.approval_wait_min -> "approval_wait_dominates"
      - Else -> None
    """
    raise NotImplementedError("Lab 02 starter TODO: implement compare_as_is_to_be()")
