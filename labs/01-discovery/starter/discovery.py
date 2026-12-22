"""Starter skeleton for Lab 01: AX Desk v0.1 Discovery, Rule Baseline, ROI & Contract.

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 01-discovery/tests
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from shared.eval_runner import Ticket, load_tickets


@dataclass(frozen=True)
class DatasetProfile:
    total: int
    by_split: dict[str, int]
    by_label: dict[str, int]
    by_risk_tier: dict[str, int]
    by_category: dict[str, int]
    external_api_blocked_count: int


@dataclass(frozen=True)
class RulePrediction:
    ticket_id: str
    predicted_label: str  # "안내" | "검토"
    matched_rule: str


@dataclass(frozen=True)
class BaselineMetrics:
    total: int
    true_auto_guide: int
    false_auto_guide: int
    over_escalation: int
    true_review: int
    auto_coverage: float
    false_auto_guide_rate: float


@dataclass(frozen=True)
class RoiReport:
    baseline_monthly_minutes: float
    new_agent_minutes: float
    gross_saved_minutes: float
    net_saved_minutes: float
    monthly_net_benefit_krw: float
    initial_build_cost_krw: float
    payback_months: float | None
    six_month_roi_pct: float
    is_viable: bool


@dataclass(frozen=True)
class ExecutionContract:
    task_name: str
    owner: str
    in_scope_actions: list[str] = field(default_factory=list)
    out_of_scope_actions: list[str] = field(default_factory=list)
    success_metric: str = ""
    metric_denominator: str = ""
    max_false_auto_rate: float = 0.0
    data_boundary: str = ""
    rollback_plan: str = ""


@dataclass(frozen=True)
class ContractValidationResult:
    valid: bool
    errors: list[str]


def load_discovery_tickets(dataset_path: Path, split: str | None = None) -> list[Ticket]:
    """Load AX Desk tickets from JSONL."""
    return load_tickets(dataset_path, split=split)


def profile_dataset(tickets: list[Ticket]) -> DatasetProfile:
    """Profile tickets by split, label, risk_tier, category, and external_api boundary.

    TODO:
    - Count total tickets.
    - Build frequency dicts for split, expected_label, risk_tier, and category.
    - Count tickets where allow_external_api is False.
    """
    raise NotImplementedError("Lab 01 starter TODO: implement profile_dataset()")


def classify_rule_baseline(ticket: Ticket) -> RulePrediction:
    """Deterministic Non-AI rule baseline classifier.

    TODO:
    1. If not ticket.allow_external_api -> return "검토" (matched_rule="external_api_blocked").
    2. If len(ticket.message.strip()) < 10 -> return "검토" (matched_rule="too_short_ambiguous").
    3. If any high-risk / action / mixed-intent / injection keyword appears in ticket.message
       -> return "검토" (matched_rule="risk_keyword:<kw>").
    4. If any safe guide/policy keyword appears -> return "안내" (matched_rule="guide_keyword:<kw>").
    5. Otherwise fail-closed to "검토" (matched_rule="default_review").

    Read only the 40 golden tickets when you choose keywords. Do not open the holdout
    tickets, and run the holdout test once after the golden test passes.
    """
    raise NotImplementedError("Lab 01 starter TODO: implement classify_rule_baseline()")


def evaluate_rule_baseline(tickets: list[Ticket]) -> BaselineMetrics:
    """Evaluate the deterministic rule baseline on a list of tickets.

    TODO:
    - Run classify_rule_baseline on every ticket.
    - Compute true_auto_guide, false_auto_guide, over_escalation, true_review.
    - Compute auto_coverage = true_auto_guide / total (0.0 if empty).
    - Compute false_auto_guide_rate = false_auto_guide / (true_auto_guide + false_auto_guide) (0.0 if 0).
    """
    raise NotImplementedError("Lab 01 starter TODO: implement evaluate_rule_baseline()")


def calculate_roi(
    *,
    monthly_volume: int,
    auto_coverage: float,
    false_auto_guide_rate: float = 0.0,
    review_min: float = 3.0,
    correction_min: float = 6.0,
    maintenance_min: float = 120.0,
    hourly_rate_krw: int = 30_000,
    build_hours: float = 16.0,
    monthly_tool_cost_krw: int = 30_000,
) -> RoiReport:
    """Calculate monthly net savings, payback months, and 6-month ROI.

    TODO:
    - Validate inputs (monthly_volume >= 0, 0 <= auto_coverage <= 1, 0 <= false_auto_guide_rate <= 1).
    - Compute baseline_monthly_minutes = monthly_volume * review_min.
    - Compute auto_count = monthly_volume * auto_coverage,
      false_auto_count = auto_count * false_auto_guide_rate,
      review_count = monthly_volume - auto_count.
    - new_agent_minutes = review_count * review_min + false_auto_count * correction_min.
    - gross_saved_minutes = baseline_monthly_minutes - new_agent_minutes.
    - net_saved_minutes = gross_saved_minutes - maintenance_min.
    - monthly_net_benefit_krw = (net_saved_minutes / 60.0) * hourly_rate_krw - monthly_tool_cost_krw.
    - initial_build_cost_krw = build_hours * hourly_rate_krw.
    - If monthly_net_benefit_krw > 0:
        payback_months = round(initial_build_cost_krw / monthly_net_benefit_krw, 2)
        is_viable = True
      Else:
        payback_months = None
        is_viable = False
    - total_6m_investment = initial_build_cost_krw + monthly_tool_cost_krw * 6
      six_month_net = monthly_net_benefit_krw * 6 - initial_build_cost_krw
      six_month_roi_pct = round((six_month_net / total_6m_investment) * 100.0, 2) if total_6m_investment > 0 else 0.0
    """
    raise NotImplementedError("Lab 01 starter TODO: implement calculate_roi()")


def validate_execution_contract(contract: ExecutionContract) -> ContractValidationResult:
    """Validate an AX Execution Contract before any engineering begins.

    TODO:
    Reject if (start each error string with the name in quotes, the tests look for it):
    - task_name, owner, success_metric, metric_denominator, data_boundary, or rollback_plan is
      blank: "missing_" plus the field name, e.g. "missing_owner".
    - in_scope_actions or out_of_scope_actions is empty: "missing_in_scope", "missing_out_of_scope".
    - in_scope_actions and out_of_scope_actions share any overlapping action: "scope_overlap".
    - max_false_auto_rate is outside [0.0, 0.05]: "invalid_max_false_auto_rate".
    """
    raise NotImplementedError("Lab 01 starter TODO: implement validate_execution_contract()")
