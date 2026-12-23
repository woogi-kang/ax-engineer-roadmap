"""Automated verification tests for Lab 10 (AX Desk v1.0 LLMOps Engine)."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

LAB_DIR = Path(__file__).resolve().parents[1]


def _load_target_module() -> ModuleType:
    target = os.getenv("AX_LAB_TARGET", "solution").strip().lower()
    if target not in {"starter", "solution"}:
        raise ValueError(f"AX_LAB_TARGET must be 'starter' or 'solution', got {target!r}")
    module_path = LAB_DIR / target / "ops_engine.py"
    spec = importlib.util.spec_from_file_location(f"lab10_{target}", module_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


ops = _load_target_module()


def _make_spans(
    recorder: object,
    *,
    model_version: str,
    auto_ok: int,
    auto_false: int,
    review_ok: int,
    errors: int = 0,
    latency_ms: float = 120.0,
    cost_usd: float = 0.0005,
) -> list[object]:
    spans = []
    for _ in range(auto_ok):
        spans.append(
            recorder.record(  # type: ignore[attr-defined]
                operation="ax_desk.classify",
                model_version=model_version,
                latency_ms=latency_ms,
                cost_usd=cost_usd,
                outcome="auto_guide",
                expected_outcome="auto_guide",
            )
        )
    for _ in range(auto_false):
        spans.append(
            recorder.record(  # type: ignore[attr-defined]
                operation="ax_desk.classify",
                model_version=model_version,
                latency_ms=latency_ms,
                cost_usd=cost_usd,
                outcome="auto_guide",
                expected_outcome="human_review",
            )
        )
    for _ in range(review_ok):
        spans.append(
            recorder.record(  # type: ignore[attr-defined]
                operation="ax_desk.classify",
                model_version=model_version,
                latency_ms=latency_ms,
                cost_usd=cost_usd,
                outcome="human_review",
                expected_outcome="human_review",
            )
        )
    for _ in range(errors):
        spans.append(
            recorder.record(  # type: ignore[attr-defined]
                operation="ax_desk.classify",
                model_version=model_version,
                latency_ms=latency_ms,
                cost_usd=cost_usd,
                outcome="error",
                expected_outcome="human_review",
                fallback_reason="provider_error",
            )
        )
    return spans


def test_trace_recorder_generates_otel_compatible_spans_and_exports() -> None:
    rec = ops.TraceRecorder()
    s1 = rec.record(
        operation="ax_desk.classify",
        model_version="v1.0-stable",
        latency_ms=85.5,
        cost_usd=0.0004,
        outcome="auto_guide",
        expected_outcome="auto_guide",
    )
    assert len(s1.trace_id) == 32
    assert len(s1.span_id) == 16
    assert len(rec.get_spans("v1.0-stable")) == 1

    otlp = rec.export_otlp_dict()
    assert "resourceSpans" in otlp and len(otlp["resourceSpans"]) == 1
    scope_spans = otlp["resourceSpans"][0]["scopeSpans"]
    assert len(scope_spans) == 1
    spans = scope_spans[0]["spans"]
    assert len(spans) == 1
    exported = spans[0]
    assert exported["traceId"] == s1.trace_id
    assert exported["spanId"] == s1.span_id
    assert exported["name"] == "ax_desk.classify"
    assert int(exported["endTimeUnixNano"]) > int(exported["startTimeUnixNano"])
    attrs = {a["key"]: a["value"] for a in exported["attributes"]}
    assert attrs["gen_ai.provider.name"] == {"stringValue": "ax_desk"}
    assert "gen_ai.system" not in attrs  # deprecated name
    assert attrs["gen_ai.request.model"] == {"stringValue": "v1.0-stable"}
    assert attrs["ax_desk.outcome"] == {"stringValue": "auto_guide"}
    assert attrs["ax_desk.latency_ms"] == {"doubleValue": 85.5}


def test_slo_calculator_distinguishes_auto_guide_denominator_from_total() -> None:
    """Matches operations.md: 20 total tickets, 10 auto-guided, 1 false auto-guide -> 10% FAGR vs 5% overall."""
    rec = ops.TraceRecorder()
    spans = _make_spans(
        rec,
        model_version="v1.0-threshold90",
        auto_ok=9,
        auto_false=1,
        review_ok=10,
        latency_ms=200.0,
        cost_usd=0.0005,
    )
    report = ops.calculate_slo(spans)
    assert report.total_count == 20
    assert report.auto_guide_count == 10
    assert report.false_auto_guide_count == 1
    assert report.fagr == pytest.approx(0.10)
    assert report.overall_false_auto_guide_rate == pytest.approx(0.05)
    assert report.accuracy == pytest.approx(0.95)
    assert report.slo_passed is False
    assert any("fagr" in b for b in report.breached_checks)


def test_slo_calculator_computes_p95_cost_per_1k_and_composite_pass() -> None:
    rec = ops.TraceRecorder()
    latencies = [100.0] * 18 + [420.0, 950.0]
    spans = [
        rec.record(
            operation="ax_desk.classify",
            model_version="v1.0-threshold95",
            latency_ms=lat,
            cost_usd=0.0008,
            outcome="auto_guide" if i < 8 else "human_review",
            expected_outcome="auto_guide" if i < 8 else "human_review",
        )
        for i, lat in enumerate(latencies)
    ]
    report = ops.calculate_slo(spans)
    assert report.false_auto_guide_count == 0
    assert report.fagr == 0.0
    assert report.accuracy == pytest.approx(1.0)
    assert report.p95_latency_ms == pytest.approx(420.0)
    assert report.cost_per_1k_usd == pytest.approx(0.80)
    assert report.slo_passed is True
    assert report.breached_checks == ()


def test_canary_rejects_promotion_when_fagr_nonzero() -> None:
    rec = ops.TraceRecorder()
    stable = _make_spans(rec, model_version="v1.0-stable", auto_ok=10, auto_false=0, review_ok=10, latency_ms=150.0)
    canary = _make_spans(rec, model_version="v1.1-canary", auto_ok=9, auto_false=1, review_ok=10, latency_ms=140.0)

    decision = ops.compare_canary(stable, canary)
    assert decision.promote is False
    assert any("canary_fagr_breach" in r for r in decision.reasons)


def test_canary_rejects_promotion_on_p95_latency_regression() -> None:
    rec = ops.TraceRecorder()
    stable = _make_spans(rec, model_version="v1.0-stable", auto_ok=10, auto_false=0, review_ok=10, latency_ms=200.0)
    canary = _make_spans(rec, model_version="v1.1-slow", auto_ok=10, auto_false=0, review_ok=10, latency_ms=320.0)

    decision = ops.compare_canary(stable, canary, max_p95_regression_ratio=0.20)
    assert decision.promote is False
    assert any("p95_latency_regression" in r for r in decision.reasons)


def test_canary_approves_safe_fast_candidate() -> None:
    rec = ops.TraceRecorder()
    stable = _make_spans(rec, model_version="v1.0-stable", auto_ok=8, auto_false=0, review_ok=12, latency_ms=250.0)
    canary = _make_spans(rec, model_version="v1.1-fast", auto_ok=10, auto_false=0, review_ok=10, latency_ms=220.0)

    decision = ops.compare_canary(stable, canary)
    assert decision.promote is True
    assert decision.reasons == ()


def test_circuit_breaker_trips_on_single_false_auto_guide_and_rolls_back() -> None:
    rec = ops.TraceRecorder()
    mgr = ops.CircuitBreakerRollbackManager(
        active_version="v1.1-canary",
        last_known_good_version="v1.0-stable",
    )
    assert mgr.route_traffic("T-100") == "auto_guide_pipeline"

    spans = _make_spans(rec, model_version="v1.1-canary", auto_ok=7, auto_false=1, review_ok=2)
    memo = mgr.evaluate_and_protect(spans, max_false_auto_guide=0, max_error_rate=0.10)

    assert memo is not None
    assert mgr.kill_switch_open is True
    assert mgr.active_version == "v1.0-stable"
    assert mgr.route_traffic("T-101") == "human_review"
    assert memo.affected_version == "v1.1-canary"
    assert memo.rolled_back_to == "v1.0-stable"
    assert memo.affected_count == 8
    assert memo.resume_approver == "미확인"


def test_circuit_breaker_trips_on_error_rate_spike_and_requires_validated_resume() -> None:
    rec = ops.TraceRecorder()
    mgr = ops.CircuitBreakerRollbackManager(
        active_version="v1.2-canary",
        last_known_good_version="v1.0-stable",
    )
    spans = _make_spans(rec, model_version="v1.2-canary", auto_ok=5, auto_false=0, review_ok=3, errors=2)
    memo = mgr.evaluate_and_protect(spans, max_false_auto_guide=0, max_error_rate=0.10)

    assert memo is not None
    assert "error_rate" in memo.trigger_reason
    assert memo.affected_count == 2
    assert mgr.kill_switch_open is True
    assert mgr.active_version == "v1.0-stable"

    # Cannot resume without validation
    with pytest.raises(ValueError, match="validation_passed"):
        mgr.resume("ops-lead", validation_passed=False)

    # Resume with validation and approver
    mgr.resume("ops-lead", validation_passed=True)
    assert mgr.kill_switch_open is False
    assert mgr.route_traffic("T-200") == "auto_guide_pipeline"
    assert mgr.incidents[-1].resume_approver == "ops-lead"


def test_calculate_slo_reports_mixed_when_spans_contain_multiple_model_versions() -> None:
    rec = ops.TraceRecorder()
    spans = _make_spans(rec, model_version="v1.0-stable", auto_ok=2, auto_false=0, review_ok=1)
    spans += _make_spans(rec, model_version="v1.1-canary", auto_ok=2, auto_false=0, review_ok=1)
    report = ops.calculate_slo(spans)
    assert report.model_version == "mixed"
    assert report.total_count == 6


def _record_unlabeled_auto_guides(recorder: object, count: int, model_version: str) -> list[object]:
    """Real traffic: the answer went out, but nobody has checked it yet."""
    return [
        recorder.record(  # type: ignore[attr-defined]
            operation="ax_desk.classify",
            model_version=model_version,
            latency_ms=120.0,
            cost_usd=0.0005,
            outcome="auto_guide",
        )
        for _ in range(count)
    ]


def test_unreviewed_auto_guides_are_reported_as_unverified_not_zero_percent() -> None:
    rec = ops.TraceRecorder()
    report = ops.calculate_slo(_record_unlabeled_auto_guides(rec, 10, "v1.1-canary"))
    assert report.auto_guide_count == 10
    assert report.labeled_auto_guide_count == 0
    assert report.fagr is None
    assert report.accuracy is None
    assert report.slo_passed is False
    assert any("fagr_unverified" in b for b in report.breached_checks)


def test_fagr_uses_reviewed_auto_guides_when_only_a_sample_is_labeled() -> None:
    rec = ops.TraceRecorder()
    spans = _record_unlabeled_auto_guides(rec, 10, "v1.0-stable")
    for i, span in enumerate(spans[:4]):
        rec.record_review(span.span_id, "human_review" if i == 0 else "auto_guide")
    report = ops.calculate_slo(rec.get_spans())
    assert report.auto_guide_count == 10
    assert report.labeled_auto_guide_count == 4
    assert report.fagr == pytest.approx(0.25)  # 1 of 4 reviewed, not 1 of 10
    with pytest.raises(ValueError):
        rec.record_review("no-such-span", "auto_guide")


def test_kill_switch_opens_only_after_a_review_finds_the_false_auto_guide() -> None:
    rec = ops.TraceRecorder()
    mgr = ops.CircuitBreakerRollbackManager(active_version="v1.1-canary", last_known_good_version="v1.0-stable")
    spans = _record_unlabeled_auto_guides(rec, 10, "v1.1-canary")

    # A wrong answer looks like a normal response until someone reviews it
    assert mgr.evaluate_and_protect(rec.get_spans()) is None
    assert mgr.kill_switch_open is False

    rec.record_review(spans[3].span_id, "human_review")
    memo = mgr.evaluate_and_protect(rec.get_spans())
    assert memo is not None
    assert "false_auto_guide=1" in memo.trigger_reason
    assert mgr.kill_switch_open is True
    assert mgr.active_version == "v1.0-stable"


def test_canary_is_not_promoted_on_a_small_or_unreviewed_sample() -> None:
    rec = ops.TraceRecorder()
    stable = _make_spans(rec, model_version="v1.0-stable", auto_ok=10, auto_false=0, review_ok=10)

    one_request = _make_spans(rec, model_version="v1.1-canary", auto_ok=1, auto_false=0, review_ok=0)
    decision = ops.compare_canary(stable, one_request)
    assert decision.promote is False
    assert any("canary_sample_too_small" in r for r in decision.reasons)

    unreviewed = _record_unlabeled_auto_guides(rec, 20, "v1.1-canary")
    decision = ops.compare_canary(stable, unreviewed)
    assert decision.promote is False
    assert any("canary_unverified" in r for r in decision.reasons)

    no_auto_guide = _make_spans(rec, model_version="v1.1-canary", auto_ok=0, auto_false=0, review_ok=20)
    decision = ops.compare_canary(stable, no_auto_guide)
    assert decision.promote is False
    assert any("canary_unverified" in r for r in decision.reasons)
