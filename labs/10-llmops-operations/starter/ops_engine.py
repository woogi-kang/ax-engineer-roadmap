"""Starter skeleton for Lab 10: AX Desk v1.0 LLMOps Observability, Canary & Kill-Switch Engine.

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 10-llmops-operations/tests
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence


@dataclass(frozen=True)
class TraceSpan:
    trace_id: str
    span_id: str
    operation: str
    model_version: str
    latency_ms: float
    cost_usd: float
    outcome: str  # "auto_guide" | "human_review" | "error"
    expected_outcome: str | None = None  # filled in by a human review; None = not reviewed yet
    fallback_reason: str | None = None
    timestamp: str = ""


@dataclass(frozen=True)
class SLOTarget:
    max_fagr: float = 0.0
    min_accuracy: float = 0.90
    max_error_rate: float = 0.05
    max_p95_latency_ms: float = 1500.0
    max_cost_per_1k_usd: float = 5.0


@dataclass(frozen=True)
class SLOReport:
    model_version: str
    total_count: int
    auto_guide_count: int
    false_auto_guide_count: int
    labeled_auto_guide_count: int  # auto-guided answers a human has reviewed
    fagr: float | None  # None = no auto-guided answer has been reviewed yet
    overall_false_auto_guide_rate: float | None
    accuracy: float | None  # None = no request has been reviewed yet
    error_rate: float
    p95_latency_ms: float
    cost_per_1k_usd: float
    slo_passed: bool
    breached_checks: tuple[str, ...]


@dataclass(frozen=True)
class CanaryDecision:
    promote: bool
    stable_report: SLOReport
    canary_report: SLOReport
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class IncidentMemo:
    incident_id: str
    triggered_at: str
    disabled_feature: str
    trigger_reason: str
    affected_version: str
    rolled_back_to: str
    affected_count: int
    remediation_status: str
    resume_approver: str


class TraceRecorder:
    """OpenTelemetry-compatible in-memory trace/span recorder."""

    def __init__(self) -> None:
        self._spans: list[TraceSpan] = []

    def record(
        self,
        *,
        operation: str,
        model_version: str,
        latency_ms: float,
        cost_usd: float,
        outcome: str,
        expected_outcome: str | None = None,
        fallback_reason: str | None = None,
        trace_id: str | None = None,
        span_id: str | None = None,
    ) -> TraceSpan:
        """Record a TraceSpan (auto-generating 32-hex trace_id and 16-hex span_id if omitted)."""
        raise NotImplementedError("Lab 10 starter TODO: implement TraceRecorder.record()")

    def record_review(self, span_id: str, expected_outcome: str) -> TraceSpan:
        """Attach a human review label to a recorded span (sample review, re-inquiry, correction).

        TODO:
        Accept only "auto_guide" or "human_review". Replace the stored span with a copy whose
        expected_outcome is set. Raise ValueError for an unknown span_id or label.
        """
        raise NotImplementedError("Lab 10 starter TODO: implement TraceRecorder.record_review()")

    def get_spans(self, model_version: str | None = None) -> list[TraceSpan]:
        raise NotImplementedError("Lab 10 starter TODO: implement TraceRecorder.get_spans()")

    def export_otlp_dict(self) -> dict[str, Any]:
        """Export recorded spans in OpenTelemetry OTLP/JSON format.

        TODO:
        Return {"resourceSpans": [{"resource": ..., "scopeSpans": [{"scope": ..., "spans": [...]}]}]}
        where each span has traceId, spanId, name, startTimeUnixNano, endTimeUnixNano,
        and typed attributes: [{"key": ..., "value": {"stringValue" | "doubleValue": ...}}].
        Use "gen_ai.provider.name" (not the deprecated "gen_ai.system") and "gen_ai.request.model",
        plus "ax_desk.outcome", "ax_desk.fallback_reason", "ax_desk.latency_ms", "ax_desk.cost_usd".
        """
        raise NotImplementedError("Lab 10 starter TODO: implement TraceRecorder.export_otlp_dict()")


def calculate_slo(
    spans: Sequence[TraceSpan],
    target: SLOTarget = SLOTarget(),
) -> SLOReport:
    """Calculate denominator-explicit SLI/SLO report from recorded spans.

    TODO:
    - Report model_version as "mixed" if spans contain multiple distinct model_version values.
    - FAGR denominator MUST be `labeled_auto_guide_count`, the auto-guided answers a human has
      reviewed (NOT total_count). When every answer is labeled this equals auto_guide_count.
    - With no reviewed auto-guided answer, fagr and overall_false_auto_guide_rate are None. If
      auto_guide_count > 0, add "fagr_unverified: ..." to breached_checks so slo_passed is False.
    - With no label at all, accuracy is None and "accuracy_unverified: ..." is a breach.
    - Compute overall_false_auto_guide_rate, accuracy, error_rate, nearest-rank p95 latency,
      and cost_per_1k_usd.
    - Check all thresholds in `target` and return SLOReport.
    """
    raise NotImplementedError("Lab 10 starter TODO: implement calculate_slo()")


def compare_canary(
    stable_spans: Sequence[TraceSpan],
    canary_spans: Sequence[TraceSpan],
    *,
    target: SLOTarget = SLOTarget(),
    max_p95_regression_ratio: float = 0.20,
    min_canary_requests: int = 20,
    min_labeled_auto_guide: int = 10,
) -> CanaryDecision:
    """Compare canary against stable and decide whether to promote.

    TODO:
    - Reject if canary has fewer than min_canary_requests requests ("canary_sample_too_small") or
      fewer than min_labeled_auto_guide reviewed auto-guided answers ("canary_unverified").
    - Reject if canary has any false auto-guide (fagr > target.max_fagr),
      fails composite SLO, or regresses p95 latency beyond max_p95_regression_ratio.
      Start those reasons with "canary_fagr_breach" and "p95_latency_regression".
    """
    raise NotImplementedError("Lab 10 starter TODO: implement compare_canary()")


class CircuitBreakerRollbackManager:
    """Automatic kill-switch, human_review router, version rollback, and incident memo emitter."""

    def __init__(
        self,
        *,
        active_version: str,
        last_known_good_version: str,
        feature_name: str = "ax_desk.auto_guide",
    ) -> None:
        self.active_version = active_version
        self.last_known_good_version = last_known_good_version
        self.feature_name = feature_name
        self.kill_switch_open = False
        self.incidents: list[IncidentMemo] = []

    def route_traffic(self, ticket_id: str) -> str:
        """Return 'human_review' when kill-switch is open, else 'auto_guide_pipeline'."""
        raise NotImplementedError("Lab 10 starter TODO: implement route_traffic()")

    def evaluate_and_protect(
        self,
        spans: Sequence[TraceSpan],
        *,
        max_false_auto_guide: int = 0,
        max_error_rate: float = 0.10,
    ) -> IncidentMemo | None:
        """Trip kill-switch, roll back active_version, and emit IncidentMemo on threshold breach.

        Error rate is visible right away. False guidance is visible only for spans a human has
        reviewed (expected_outcome), so callers run this again after every record_review().

        TODO:
        affected_count covers what the broken version already sent: every "auto_guide" span when
        false guidance tripped it, every "error" span when the error rate did (both if both did).
        """
        raise NotImplementedError("Lab 10 starter TODO: implement evaluate_and_protect()")

    def resume(self, approver: str, *, validation_passed: bool) -> None:
        """Close kill-switch only when validation_passed=True and approver is non-empty.

        TODO:
        Otherwise raise ValueError and name the missing condition (validation_passed or approver).
        """
        raise NotImplementedError("Lab 10 starter TODO: implement resume()")
