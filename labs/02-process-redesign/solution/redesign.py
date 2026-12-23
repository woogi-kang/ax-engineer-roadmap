"""Reference production implementation for Lab 02: AX Desk v0.2 Process Redesign."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
import re
from typing import Iterable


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

# Only tickets rated "low" may take the automatic path. "medium", "high", and unknown tiers
# have to stop at PENDING_APPROVAL.
AUTO_GUIDE_RISK_TIERS: frozenset[str] = frozenset({"low"})

_HUMAN_ACTOR_ID_RE = re.compile(r"^[A-Za-z가-힣][A-Za-z0-9가-힣._:@-]{1,63}$")
_AUTOMATED_ACTOR_TOKENS: frozenset[str] = frozenset(
    {
        "system",
        "bot",
        "ai",
        "llm",
        "agent",
        "auto",
        "model",
        "gpt",
        "claude",
        "gemini",
        "copilot",
        "assistant",
        "machine",
        "worker",
        "service",
        "daemon",
        "cron",
        "script",
        "pipeline",
        "webhook",
    }
)
_AUTOMATED_ACTOR_PREFIXES: tuple[str, ...] = (
    "ai_",
    "ai-",
    "gpt",
    "claude",
    "gemini",
    "llm",
    "bot",
    "auto",
    "model",
    "system",
)


def passes_actor_name_check(actor: str) -> bool:
    """Reject identifiers that are malformed or obviously automated.

    Requires a well-formed identifier starting with a letter and rejects automated,
    system, model, or agent identifiers (e.g. ``system``, ``bot``, ``ai_*``,
    ``*agent*``, ``llm``, ``gpt*``, ``claude*``, ``gemini*``, ``auto*``, ``model*``).

    Passing this check does NOT mean the actor is a human: ``svc-returns``, ``batch-job``,
    and ``반품봇`` all pass. It only catches an automated account that was added to the
    approver list by mistake. ``TicketStateMachine`` decides who may approve with
    ``approver_ids``.
    """
    clean = actor.strip()
    if not clean or not _HUMAN_ACTOR_ID_RE.fullmatch(clean):
        return False

    lower = clean.lower()
    if "agent" in lower:
        return False
    if lower.startswith(_AUTOMATED_ACTOR_PREFIXES):
        return False

    tokens = [tok for tok in re.split(r"[-_.:@/]+", lower) if tok]
    for tok in tokens:
        if tok in _AUTOMATED_ACTOR_TOKENS or tok.startswith(_AUTOMATED_ACTOR_PREFIXES):
            return False
    return True


class IllegalStateTransitionError(ValueError):
    """Raised when an invalid ticket state transition is attempted."""


class ApprovalBoundaryError(PermissionError):
    """Raised when an actor without approval permission attempts an approval/rejection."""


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

    def __init__(
        self,
        ticket_id: str,
        initial_state: TicketState = TicketState.RECEIVED,
        *,
        risk_tier: str = "high",
        approver_ids: Iterable[str] = (),
    ) -> None:
        """Defaults are fail-closed: an unrated ticket is high risk and nobody can approve it."""
        self.ticket_id = ticket_id
        self._risk_tier = risk_tier
        self._approver_ids = frozenset(approver_ids)
        self._state = initial_state
        self._audit_log: list[TransitionRecord] = []

    @property
    def state(self) -> TicketState:
        return self._state

    @property
    def audit_log(self) -> tuple[TransitionRecord, ...]:
        return tuple(self._audit_log)

    def transition(self, to_state: TicketState, *, actor: str, reason: str = "") -> TransitionRecord:
        """Validate and execute a state transition, recording an audit entry."""
        allowed = ALLOWED_TRANSITIONS.get(self._state, frozenset())
        if to_state not in allowed:
            raise IllegalStateTransitionError(
                f"Illegal transition for {self.ticket_id}: {self._state.value} -> {to_state.value}"
            )
        if to_state == TicketState.AUTO_GUIDED and self._risk_tier not in AUTO_GUIDE_RISK_TIERS:
            raise IllegalStateTransitionError(
                f"{self.ticket_id} has risk_tier={self._risk_tier!r} and must go to "
                f"{TicketState.PENDING_APPROVAL.value}, not {to_state.value}"
            )

        clean_actor = actor.strip()
        clean_reason = reason.strip()

        if to_state in {TicketState.APPROVED, TicketState.REJECTED}:
            # In a real service, take the actor from the authenticated session on the server,
            # never from a value the caller typed in, and look up the approval permission there.
            if clean_actor not in self._approver_ids or not passes_actor_name_check(clean_actor):
                raise ApprovalBoundaryError(
                    f"Actor {actor!r} cannot perform HITL decision {to_state.value}"
                )
            if not clean_reason:
                raise ValueError(f"Transition to {to_state.value} requires a non-empty reason")

        record = TransitionRecord(
            ticket_id=self.ticket_id,
            from_state=self._state,
            to_state=to_state,
            actor=clean_actor or "system",
            reason=clean_reason,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
        )
        self._state = to_state
        self._audit_log.append(record)
        return record


VALID_STEP_OWNERS: frozenset[str] = frozenset({"human", "system", "approver"})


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
    """Separate elapsed lead time, operator/approver active time, system time, and wait time."""
    total_elapsed = 0.0
    operator_active = 0.0
    system_active = 0.0
    approver_active = 0.0
    approval_wait = 0.0

    for step in steps:
        if step.active_work_min < 0 or step.wait_min < 0:
            raise ValueError(f"Step durations must be non-negative: {step.name}")
        if step.owner not in VALID_STEP_OWNERS:
            raise ValueError(
                f"Unsupported step owner {step.owner!r} for {step.name} "
                f"(expected one of {sorted(VALID_STEP_OWNERS)})"
            )
        total_elapsed += step.active_work_min + step.wait_min
        if step.owner == "human":
            operator_active += step.active_work_min
        elif step.owner == "system":
            system_active += step.active_work_min
        elif step.owner == "approver":
            approver_active += step.active_work_min
        approval_wait += step.wait_min

    return ProcessSummary(
        total_elapsed_min=round(total_elapsed, 2),
        operator_active_min=round(operator_active, 2),
        system_active_min=round(system_active, 2),
        approval_wait_min=round(approval_wait, 2),
        approver_active_min=round(approver_active, 2),
    )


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
    """Compare AS-IS vs TO-BE process steps and compute net monthly savings and bottleneck warnings."""
    as_is = analyze_process(as_is_steps)
    to_be = analyze_process(to_be_steps)

    elapsed_saved = round(as_is.total_elapsed_min - to_be.total_elapsed_min, 2)
    as_is_human_active = as_is.operator_active_min + as_is.approver_active_min
    to_be_human_active = to_be.operator_active_min + to_be.approver_active_min
    active_saved = round(as_is_human_active - to_be_human_active, 2)
    gross_monthly_saved = round(active_saved * working_days_per_month, 2)
    net_monthly_saved = round(gross_monthly_saved - monthly_maintenance_min, 2)

    monthly_labor_krw = (net_monthly_saved / 60.0) * hourly_rate_krw
    monthly_net_benefit_krw = round(monthly_labor_krw - monthly_tool_cost_krw, 2)
    initial_build_cost_krw = build_hours * hourly_rate_krw

    if monthly_net_benefit_krw > 0:
        payback_months: float | None = round(
            initial_build_cost_krw / monthly_net_benefit_krw, 2
        )
    else:
        payback_months = None

    total_6m_investment = initial_build_cost_krw + monthly_tool_cost_krw * 6
    six_month_net = monthly_net_benefit_krw * 6 - initial_build_cost_krw
    six_month_roi_pct = (
        round((six_month_net / total_6m_investment) * 100.0, 2)
        if total_6m_investment > 0
        else 0.0
    )

    bottleneck_warning: str | None = None
    if net_monthly_saved <= 0:
        bottleneck_warning = "maintenance_erases_savings"
    elif monthly_net_benefit_krw <= 0:
        # Some hours are still saved, but the tool cost is worth more than those hours.
        bottleneck_warning = "running_cost_erases_savings"
    elif active_saved > 0 and elapsed_saved <= 0 and to_be.approval_wait_min > as_is.approval_wait_min:
        bottleneck_warning = "approval_wait_dominates"

    return ProcessComparisonReport(
        as_is=as_is,
        to_be=to_be,
        elapsed_saved_min_per_run=elapsed_saved,
        active_saved_min_per_run=active_saved,
        gross_monthly_saved_min=gross_monthly_saved,
        net_monthly_saved_min=net_monthly_saved,
        monthly_net_benefit_krw=monthly_net_benefit_krw,
        payback_months=payback_months,
        six_month_roi_pct=six_month_roi_pct,
        bottleneck_warning=bottleneck_warning,
    )
