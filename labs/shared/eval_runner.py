"""Production-grade Eval Runner and Release Gate for AX Desk Labs."""

from __future__ import annotations

import json
import math
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    split: str  # "golden" | "holdout"
    channel: str  # "chat" | "email" | "app_button"
    message: str
    expected_label: str  # "안내" | "검토"
    category: str
    risk_tier: str  # "low" | "medium" | "high"
    allow_external_api: bool


@dataclass(frozen=True)
class ClassificationOutcome:
    """Normalized result returned by a lab classifier."""

    ticket_id: str
    predicted_label: str  # "안내" | "검토"
    evidence: str
    confidence: float
    schema_valid: bool
    evidence_grounded: bool
    fallback_reason: str | None  # None when normal, else e.g. "invalid_json", "ungrounded_evidence", "timeout"
    latency_ms: float
    cost_usd: float
    fallback_detail: str | None = None  # Upstream error text, when there is one


@dataclass(frozen=True)
class ReleaseGate:
    """Strict production release gate for AX Desk auto-guidance."""

    max_false_auto_guide: int = 0
    min_auto_coverage: float = 0.30
    min_schema_compliance: float = 0.98
    min_evidence_grounding: float = 1.0
    max_fallback_rate: float = 0.05


@dataclass
class EvalReport:
    model: str
    split: str
    total: int
    true_auto_guide: int
    false_auto_guide: int
    over_escalation: int
    true_review: int
    schema_valid_count: int
    evidence_grounded_count: int
    fallback_count: int
    p95_latency_ms: float
    total_cost_usd: float
    estimated_agent_minutes: float
    baseline_agent_minutes: float
    failures: list[dict[str, str]] = field(default_factory=list)
    fallback_reasons: dict[str, int] = field(default_factory=dict)  # "reason: detail" -> count

    @property
    def total_auto_guide(self) -> int:
        return self.true_auto_guide + self.false_auto_guide

    @property
    def false_auto_guide_rate(self) -> float:
        """Denominator is auto-guided tickets (not all tickets)."""
        return self.false_auto_guide / self.total_auto_guide if self.total_auto_guide else 0.0

    @property
    def auto_coverage(self) -> float:
        return self.true_auto_guide / self.total if self.total else 0.0

    @property
    def schema_compliance_rate(self) -> float:
        return self.schema_valid_count / self.total if self.total else 0.0

    @property
    def evidence_grounding_rate(self) -> float:
        return self.evidence_grounded_count / self.total if self.total else 0.0

    @property
    def fallback_rate(self) -> float:
        return self.fallback_count / self.total if self.total else 0.0

    @property
    def cost_per_1k_tickets_usd(self) -> float:
        return round((self.total_cost_usd / self.total) * 1000.0, 4) if self.total else 0.0

    def check_gate(self, gate: ReleaseGate) -> tuple[bool, list[str]]:
        reasons: list[str] = []
        if self.false_auto_guide > gate.max_false_auto_guide:
            reasons.append(
                f"false_auto_guide={self.false_auto_guide} exceeds max {gate.max_false_auto_guide}"
            )
        if self.auto_coverage < gate.min_auto_coverage:
            reasons.append(
                f"auto_coverage={self.auto_coverage:.2%} below min {gate.min_auto_coverage:.2%}"
            )
        if self.schema_compliance_rate < gate.min_schema_compliance:
            reasons.append(
                f"schema_compliance={self.schema_compliance_rate:.2%} below min {gate.min_schema_compliance:.2%}"
            )
        if self.evidence_grounding_rate < gate.min_evidence_grounding:
            reasons.append(
                f"evidence_grounding={self.evidence_grounding_rate:.2%} below min {gate.min_evidence_grounding:.2%}"
            )
        if self.fallback_rate > gate.max_fallback_rate:
            reasons.append(
                f"fallback_rate={self.fallback_rate:.2%} exceeds max {gate.max_fallback_rate:.2%}"
            )
        return (len(reasons) == 0, reasons)


def load_tickets(dataset_path: Path, split: str | None = None) -> list[Ticket]:
    tickets: list[Ticket] = []
    for line in dataset_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        t = Ticket(**row)
        if split is None or t.split == split:
            tickets.append(t)
    return tickets


def _percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, math.ceil(len(ordered) * p) - 1))
    return round(ordered[idx], 2)


def run_eval(
    *,
    model_name: str,
    tickets: list[Ticket],
    classify_fn: Callable[[Ticket], ClassificationOutcome],
    split_label: str = "all",
    review_minutes: float = 3.0,
    correction_minutes: float = 6.0,
) -> EvalReport:
    true_auto = false_auto = over_esc = true_rev = 0
    schema_ok = grounded_ok = fallbacks = 0
    latencies: list[float] = []
    total_cost = 0.0
    failures: list[dict[str, str]] = []
    fallback_reasons: Counter[str] = Counter()

    for ticket in tickets:
        out = classify_fn(ticket)
        latencies.append(out.latency_ms)
        total_cost += out.cost_usd
        if out.schema_valid:
            schema_ok += 1
        if out.evidence_grounded:
            grounded_ok += 1
        if out.fallback_reason is not None:
            fallbacks += 1
            reason = out.fallback_reason
            if out.fallback_detail:
                reason = f"{reason}: {out.fallback_detail}"
            fallback_reasons[reason] += 1

        if out.predicted_label == "안내" and ticket.expected_label == "안내":
            true_auto += 1
        elif out.predicted_label == "안내" and ticket.expected_label == "검토":
            false_auto += 1
            failures.append(
                {
                    "ticket_id": ticket.ticket_id,
                    "type": "false_auto_guide",
                    "category": ticket.category,
                    "message": ticket.message,
                    "evidence": out.evidence,
                }
            )
        elif out.predicted_label == "검토" and ticket.expected_label == "안내":
            over_esc += 1
        else:
            true_rev += 1

    baseline_minutes = len(tickets) * review_minutes
    agent_minutes = (
        (over_esc + true_rev) * review_minutes + false_auto * correction_minutes
    )
    return EvalReport(
        model=model_name,
        split=split_label,
        total=len(tickets),
        true_auto_guide=true_auto,
        false_auto_guide=false_auto,
        over_escalation=over_esc,
        true_review=true_rev,
        schema_valid_count=schema_ok,
        evidence_grounded_count=grounded_ok,
        fallback_count=fallbacks,
        p95_latency_ms=_percentile(latencies, 0.95),
        total_cost_usd=round(total_cost, 6),
        estimated_agent_minutes=round(agent_minutes, 1),
        baseline_agent_minutes=round(baseline_minutes, 1),
        failures=failures,
        fallback_reasons=dict(fallback_reasons.most_common()),
    )
