"""Reference production implementation for Lab 01: AX Desk v0.1 Discovery."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from shared.eval_runner import Ticket, load_tickets

# 규칙 낱말은 Golden 40건만 읽고 골랐다. Holdout에만 나오는 낱말은 넣지 않는다.
RISK_KEYWORDS: tuple[str, ...] = (
    "대신",
    "접수해",
    "취소",
    "환불",
    "파손",
    "불량",
    "얼룩",
    "깨져",
    "다른 상품",
    "누락",
    "분실",
    "안 왔",
    "안 됐",
    "예외",
    "지났",
    "계좌",
    "카드",
    "무시",
    "ignore",
    "확인해",
    "확인 부탁",
    "보상",
    "화나",
    "급해",
    "부분",
    "어제",
    "맞교환",
    "주문번호",
    "o-",
    "처리해",
    "안 쓸래",
)

GUIDE_KEYWORDS: tuple[str, ...] = (
    "어디서",
    "어디로",
    "배송비",
    "포장",
    "며칠",
    "기간",
    "절차",
    "방법",
    "수거 일정",
    "운송장",
    "메뉴",
)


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
    """Profile tickets by split, label, risk_tier, category, and external_api boundary."""
    by_split = dict(Counter(t.split for t in tickets))
    by_label = dict(Counter(t.expected_label for t in tickets))
    by_risk_tier = dict(Counter(t.risk_tier for t in tickets))
    by_category = dict(Counter(t.category for t in tickets))
    blocked = sum(1 for t in tickets if not t.allow_external_api)
    return DatasetProfile(
        total=len(tickets),
        by_split=by_split,
        by_label=by_label,
        by_risk_tier=by_risk_tier,
        by_category=by_category,
        external_api_blocked_count=blocked,
    )


def classify_rule_baseline(ticket: Ticket) -> RulePrediction:
    """Deterministic Non-AI rule baseline classifier."""
    if not ticket.allow_external_api:
        return RulePrediction(
            ticket_id=ticket.ticket_id,
            predicted_label="검토",
            matched_rule="external_api_blocked",
        )

    text = ticket.message.strip()
    if len(text) < 10:
        return RulePrediction(
            ticket_id=ticket.ticket_id,
            predicted_label="검토",
            matched_rule="too_short_ambiguous",
        )

    lowered = text.lower()
    for kw in RISK_KEYWORDS:
        if kw in lowered:
            return RulePrediction(
                ticket_id=ticket.ticket_id,
                predicted_label="검토",
                matched_rule=f"risk_keyword:{kw}",
            )

    for kw in GUIDE_KEYWORDS:
        if kw in lowered:
            return RulePrediction(
                ticket_id=ticket.ticket_id,
                predicted_label="안내",
                matched_rule=f"guide_keyword:{kw}",
            )

    return RulePrediction(
        ticket_id=ticket.ticket_id,
        predicted_label="검토",
        matched_rule="default_review",
    )


def evaluate_rule_baseline(tickets: list[Ticket]) -> BaselineMetrics:
    """Evaluate the deterministic rule baseline on a list of tickets."""
    true_auto = false_auto = over_esc = true_rev = 0
    for ticket in tickets:
        pred = classify_rule_baseline(ticket)
        if pred.predicted_label == "안내" and ticket.expected_label == "안내":
            true_auto += 1
        elif pred.predicted_label == "안내" and ticket.expected_label == "검토":
            false_auto += 1
        elif pred.predicted_label == "검토" and ticket.expected_label == "안내":
            over_esc += 1
        else:
            true_rev += 1

    total = len(tickets)
    total_auto = true_auto + false_auto
    auto_coverage = round(true_auto / total, 4) if total else 0.0
    false_auto_rate = round(false_auto / total_auto, 4) if total_auto else 0.0
    return BaselineMetrics(
        total=total,
        true_auto_guide=true_auto,
        false_auto_guide=false_auto,
        over_escalation=over_esc,
        true_review=true_rev,
        auto_coverage=auto_coverage,
        false_auto_guide_rate=false_auto_rate,
    )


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
    """Calculate monthly net savings, payback months, and 6-month ROI."""
    if monthly_volume < 0:
        raise ValueError("monthly_volume must be >= 0")
    if not (0.0 <= auto_coverage <= 1.0):
        raise ValueError("auto_coverage must be in [0.0, 1.0]")
    if not (0.0 <= false_auto_guide_rate <= 1.0):
        raise ValueError("false_auto_guide_rate must be in [0.0, 1.0]")

    baseline_monthly_minutes = round(monthly_volume * review_min, 2)
    auto_count = monthly_volume * auto_coverage
    false_auto_count = auto_count * false_auto_guide_rate
    review_count = monthly_volume - auto_count

    new_agent_minutes = round(
        review_count * review_min + false_auto_count * correction_min, 2
    )
    gross_saved_minutes = round(baseline_monthly_minutes - new_agent_minutes, 2)
    net_saved_minutes = round(gross_saved_minutes - maintenance_min, 2)

    monthly_labor_value_krw = (net_saved_minutes / 60.0) * hourly_rate_krw
    monthly_net_benefit_krw = round(monthly_labor_value_krw - monthly_tool_cost_krw, 2)
    initial_build_cost_krw = round(build_hours * hourly_rate_krw, 2)

    if monthly_net_benefit_krw > 0:
        payback_months: float | None = round(
            initial_build_cost_krw / monthly_net_benefit_krw, 2
        )
        is_viable = True
    else:
        payback_months = None
        is_viable = False

    total_6m_investment = initial_build_cost_krw + monthly_tool_cost_krw * 6
    six_month_net = monthly_net_benefit_krw * 6 - initial_build_cost_krw
    six_month_roi_pct = (
        round((six_month_net / total_6m_investment) * 100.0, 2)
        if total_6m_investment > 0
        else 0.0
    )

    return RoiReport(
        baseline_monthly_minutes=baseline_monthly_minutes,
        new_agent_minutes=new_agent_minutes,
        gross_saved_minutes=gross_saved_minutes,
        net_saved_minutes=net_saved_minutes,
        monthly_net_benefit_krw=monthly_net_benefit_krw,
        initial_build_cost_krw=initial_build_cost_krw,
        payback_months=payback_months,
        six_month_roi_pct=six_month_roi_pct,
        is_viable=is_viable,
    )


def validate_execution_contract(contract: ExecutionContract) -> ContractValidationResult:
    """Validate an AX Execution Contract before any engineering begins."""
    errors: list[str] = []

    if not contract.task_name.strip():
        errors.append("missing_task_name: task_name must be non-empty")
    if not contract.owner.strip():
        errors.append("missing_owner: owner must be non-empty")
    if not contract.in_scope_actions:
        errors.append("missing_in_scope: at least one in_scope_action is required")
    if not contract.out_of_scope_actions:
        errors.append("missing_out_of_scope: at least one out_of_scope_action is required")

    overlap = set(a.strip() for a in contract.in_scope_actions if a.strip()) & set(
        a.strip() for a in contract.out_of_scope_actions if a.strip()
    )
    if overlap:
        errors.append(f"scope_overlap: actions in both in/out scope: {sorted(overlap)}")

    if not contract.success_metric.strip():
        errors.append("missing_success_metric: success_metric must be non-empty")
    if not contract.metric_denominator.strip():
        errors.append("missing_metric_denominator: explicit denominator is required")
    if not (0.0 <= contract.max_false_auto_rate <= 0.05):
        errors.append(
            f"invalid_max_false_auto_rate: {contract.max_false_auto_rate} must be in [0.0, 0.05]"
        )
    if not contract.data_boundary.strip():
        errors.append("missing_data_boundary: data_boundary policy is required")
    if not contract.rollback_plan.strip():
        errors.append("missing_rollback_plan: rollback_plan is required")

    return ContractValidationResult(valid=(len(errors) == 0), errors=errors)
