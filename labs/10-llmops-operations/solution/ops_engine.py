"""Reference production implementation for Lab 10: AX Desk v1.0 LLMOps Engine."""

from __future__ import annotations

import math
import secrets
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import Any, Sequence

VALID_OUTCOMES = {"auto_guide", "human_review", "error"}
VALID_REVIEW_LABELS = {"auto_guide", "human_review"}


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


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _percentile(values: Sequence[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((pct / 100.0) * len(ordered)) - 1))
    return float(ordered[idx])


def _otlp_attribute(key: str, value: str | int | float | bool) -> dict[str, Any]:
    """Encode an attribute into OpenTelemetry OTLP/JSON KeyValue format."""
    if isinstance(value, bool):
        return {"key": key, "value": {"boolValue": value}}
    if isinstance(value, int):
        return {"key": key, "value": {"intValue": str(value)}}
    if isinstance(value, float):
        return {"key": key, "value": {"doubleValue": value}}
    return {"key": key, "value": {"stringValue": value}}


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
        if outcome not in VALID_OUTCOMES:
            raise ValueError(f"outcome must be one of {VALID_OUTCOMES}, got {outcome!r}")
        span = TraceSpan(
            trace_id=trace_id or secrets.token_hex(16),
            span_id=span_id or secrets.token_hex(8),
            operation=operation,
            model_version=model_version,
            latency_ms=float(latency_ms),
            cost_usd=float(cost_usd),
            outcome=outcome,
            expected_outcome=expected_outcome,
            fallback_reason=fallback_reason,
            timestamp=_utc_now(),
        )
        self._spans.append(span)
        return span

    def record_review(self, span_id: str, expected_outcome: str) -> TraceSpan:
        """Attach a human review label to a recorded span (sample review, re-inquiry, correction)."""
        if expected_outcome not in VALID_REVIEW_LABELS:
            raise ValueError(f"expected_outcome must be one of {VALID_REVIEW_LABELS}, got {expected_outcome!r}")
        for i, span in enumerate(self._spans):
            if span.span_id == span_id:
                self._spans[i] = replace(span, expected_outcome=expected_outcome)
                return self._spans[i]
        raise ValueError(f"unknown span_id: {span_id!r}")

    def get_spans(self, model_version: str | None = None) -> list[TraceSpan]:
        if model_version is None:
            return list(self._spans)
        return [s for s in self._spans if s.model_version == model_version]

    def export_otlp_dict(self) -> dict[str, Any]:
        """Export recorded spans as an OpenTelemetry OTLP/JSON ExportTraceServiceRequest."""
        otlp_spans: list[dict[str, Any]] = []
        for s in self._spans:
            dt = datetime.fromisoformat(s.timestamp) if s.timestamp else datetime.now(timezone.utc)
            start_ns = int(dt.timestamp() * 1_000_000_000)
            end_ns = start_ns + max(0, int(round(s.latency_ms * 1_000_000)))
            otlp_spans.append(
                {
                    "traceId": s.trace_id,
                    "spanId": s.span_id,
                    "name": s.operation,
                    "kind": 1,  # SPAN_KIND_INTERNAL
                    "startTimeUnixNano": str(start_ns),
                    "endTimeUnixNano": str(end_ns),
                    "attributes": [
                        # gen_ai.system is deprecated. "ax_desk" is a custom value for the in-house model;
                        # use a well-known value such as "openai" or "anthropic" for a hosted provider.
                        _otlp_attribute("gen_ai.provider.name", "ax_desk"),
                        _otlp_attribute("gen_ai.request.model", s.model_version),
                        _otlp_attribute("ax_desk.outcome", s.outcome),
                        _otlp_attribute("ax_desk.fallback_reason", s.fallback_reason or ""),
                        _otlp_attribute("ax_desk.latency_ms", s.latency_ms),
                        _otlp_attribute("ax_desk.cost_usd", s.cost_usd),
                    ],
                    "status": {
                        "code": 2 if s.outcome == "error" else 1,
                    },
                }
            )
        return {
            "resourceSpans": [
                {
                    "resource": {
                        "attributes": [
                            _otlp_attribute("service.name", "ax-desk"),
                        ]
                    },
                    "scopeSpans": [
                        {
                            "scope": {
                                "name": "ax_desk.llmops",
                                "version": "1.0.0",
                            },
                            "spans": otlp_spans,
                        }
                    ],
                }
            ]
        }


def calculate_slo(
    spans: Sequence[TraceSpan],
    target: SLOTarget = SLOTarget(),
) -> SLOReport:
    """Calculate denominator-explicit SLI/SLO report from recorded spans."""
    if not spans:
        raise ValueError("spans must not be empty")

    distinct_versions = {s.model_version for s in spans}
    model_version = next(iter(distinct_versions)) if len(distinct_versions) == 1 else "mixed"
    total_count = len(spans)
    auto_guide_count = sum(1 for s in spans if s.outcome == "auto_guide")
    false_auto_guide_count = sum(
        1
        for s in spans
        if s.outcome == "auto_guide" and s.expected_outcome == "human_review"
    )
    labeled_auto_guide_count = sum(
        1 for s in spans if s.outcome == "auto_guide" and s.expected_outcome is not None
    )
    error_count = sum(1 for s in spans if s.outcome == "error")

    # Explicit denominator: reviewed auto-guided answers (NOT total_count).
    # Unreviewed answers are unknown, not correct, so report None instead of 0%.
    fagr = (false_auto_guide_count / labeled_auto_guide_count) if labeled_auto_guide_count > 0 else None
    overall_fagr = (false_auto_guide_count / total_count) if labeled_auto_guide_count > 0 else None
    error_rate = error_count / total_count

    labeled = [s for s in spans if s.expected_outcome is not None]
    if labeled:
        correct = sum(1 for s in labeled if s.outcome == s.expected_outcome)
        accuracy = correct / len(labeled)
    else:
        accuracy = None

    p95_latency_ms = _percentile([s.latency_ms for s in spans], 95.0)
    cost_per_1k_usd = (sum(s.cost_usd for s in spans) / total_count) * 1000.0

    breached: list[str] = []
    if fagr is None:
        if auto_guide_count > 0:
            breached.append(f"fagr_unverified: labeled_auto_guide=0/{auto_guide_count}")
    elif fagr > target.max_fagr:
        breached.append(f"fagr={fagr:.4f} > {target.max_fagr:.4f}")
    if accuracy is None:
        breached.append(f"accuracy_unverified: labeled=0/{total_count}")
    elif accuracy < target.min_accuracy:
        breached.append(f"accuracy={accuracy:.4f} < {target.min_accuracy:.4f}")
    if error_rate > target.max_error_rate:
        breached.append(f"error_rate={error_rate:.4f} > {target.max_error_rate:.4f}")
    if p95_latency_ms > target.max_p95_latency_ms:
        breached.append(f"p95_latency_ms={p95_latency_ms:.1f} > {target.max_p95_latency_ms:.1f}")
    if cost_per_1k_usd > target.max_cost_per_1k_usd:
        breached.append(f"cost_per_1k_usd={cost_per_1k_usd:.4f} > {target.max_cost_per_1k_usd:.4f}")

    return SLOReport(
        model_version=model_version,
        total_count=total_count,
        auto_guide_count=auto_guide_count,
        false_auto_guide_count=false_auto_guide_count,
        labeled_auto_guide_count=labeled_auto_guide_count,
        fagr=fagr,
        overall_false_auto_guide_rate=overall_fagr,
        accuracy=accuracy,
        error_rate=error_rate,
        p95_latency_ms=p95_latency_ms,
        cost_per_1k_usd=cost_per_1k_usd,
        slo_passed=len(breached) == 0,
        breached_checks=tuple(breached),
    )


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

    A canary with too few requests or too few reviewed auto-guided answers is rejected:
    "no false guidance found" means nothing when nobody has looked.
    """
    stable_report = calculate_slo(stable_spans, target=target)
    canary_report = calculate_slo(canary_spans, target=target)

    reasons: list[str] = []
    if canary_report.total_count < min_canary_requests:
        reasons.append(f"canary_sample_too_small: requests={canary_report.total_count} < {min_canary_requests}")
    if canary_report.labeled_auto_guide_count < min_labeled_auto_guide:
        reasons.append(
            f"canary_unverified: labeled_auto_guide={canary_report.labeled_auto_guide_count} "
            f"< {min_labeled_auto_guide}"
        )
    if canary_report.fagr is not None and (
        canary_report.false_auto_guide_count > 0 or canary_report.fagr > target.max_fagr
    ):
        reasons.append(
            f"canary_fagr_breach: {canary_report.false_auto_guide_count}/{canary_report.labeled_auto_guide_count} "
            f"({canary_report.fagr:.1%})"
        )
    if not canary_report.slo_passed:
        for check in canary_report.breached_checks:
            if not check.startswith("fagr"):
                reasons.append(f"canary_slo_breach: {check}")

    if stable_report.p95_latency_ms > 0:
        max_allowed_p95 = stable_report.p95_latency_ms * (1.0 + max_p95_regression_ratio)
        if canary_report.p95_latency_ms > max_allowed_p95:
            reasons.append(
                f"p95_latency_regression: canary={canary_report.p95_latency_ms:.1f}ms "
                f"> limit={max_allowed_p95:.1f}ms (stable={stable_report.p95_latency_ms:.1f}ms)"
            )

    return CanaryDecision(
        promote=len(reasons) == 0,
        stable_report=stable_report,
        canary_report=canary_report,
        reasons=tuple(reasons),
    )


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
        if self.kill_switch_open:
            return "human_review"
        return "auto_guide_pipeline"

    def evaluate_and_protect(
        self,
        spans: Sequence[TraceSpan],
        *,
        max_false_auto_guide: int = 0,
        max_error_rate: float = 0.10,
    ) -> IncidentMemo | None:
        """Trip the kill-switch on threshold breach.

        Error rate is visible right away. False guidance is visible only for spans a human has
        reviewed (``expected_outcome``), so call this again after every ``record_review()``.
        """
        if not spans:
            return None

        false_auto_guides = sum(
            1
            for s in spans
            if s.outcome == "auto_guide" and s.expected_outcome == "human_review"
        )
        error_count = sum(1 for s in spans if s.outcome == "error")
        error_rate = error_count / len(spans)

        fagr_tripped = false_auto_guides > max_false_auto_guide
        error_tripped = error_rate > max_error_rate

        reasons: list[str] = []
        if fagr_tripped:
            reasons.append(f"false_auto_guide={false_auto_guides} > {max_false_auto_guide}")
        if error_tripped:
            reasons.append(f"error_rate={error_rate:.2%} > {max_error_rate:.2%}")

        if not reasons:
            return None

        affected_count = sum(
            1
            for s in spans
            if (fagr_tripped and s.outcome == "auto_guide")
            or (error_tripped and s.outcome == "error")
        )

        affected_version = self.active_version
        self.kill_switch_open = True
        self.active_version = self.last_known_good_version

        memo = IncidentMemo(
            incident_id=f"INC-{len(self.incidents) + 1:04d}",
            triggered_at=_utc_now(),
            disabled_feature=self.feature_name,
            trigger_reason="; ".join(reasons),
            affected_version=affected_version,
            rolled_back_to=self.last_known_good_version,
            affected_count=affected_count,
            remediation_status="미확인",
            resume_approver="미확인",
        )
        self.incidents.append(memo)
        return memo

    def resume(self, approver: str, *, validation_passed: bool) -> None:
        if not validation_passed:
            raise ValueError("Cannot resume before validation_passed is True")
        if not approver.strip():
            raise ValueError("approver must not be empty")
        self.kill_switch_open = False
        if self.incidents:
            self.incidents[-1] = replace(
                self.incidents[-1],
                remediation_status="검증 완료",
                resume_approver=approver.strip(),
            )
