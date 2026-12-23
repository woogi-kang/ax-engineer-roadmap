"""CLI demo for Lab 10 (AX Desk v1.0): one exported span and a canary day replayed step by step."""

from __future__ import annotations

import json

from ops_engine import (  # type: ignore[import-not-found]
    CircuitBreakerRollbackManager,
    TraceRecorder,
    compare_canary,
)

DAILY_REQUESTS = 200  # fictional AX Desk traffic; half of the answers go out as auto guidance


def replay(canary_percent: int, errors: int, false_guides: int) -> dict[str, object]:
    """Replay one day: the system measures errors first, then people review the auto guidance."""
    canary_total = DAILY_REQUESTS * canary_percent // 100
    canary_auto = canary_total // 2
    recorder = TraceRecorder()

    def record(version: str, count: int, outcome: str, latency_ms: float, label: str | None = None) -> None:
        for _ in range(count):
            recorder.record(
                operation="ax_desk.classify",
                model_version=version,
                latency_ms=latency_ms,
                cost_usd=0.0005,
                outcome=outcome,
                expected_outcome=label,
                fallback_reason="provider_error" if outcome == "error" else None,
            )

    stable_total = DAILY_REQUESTS - canary_total
    record("v1.0-stable", stable_total // 2, "auto_guide", 200.0, label="auto_guide")
    record("v1.0-stable", stable_total - stable_total // 2, "human_review", 200.0)
    record("v1.1-canary", canary_auto, "auto_guide", 210.0)
    record("v1.1-canary", errors, "error", 210.0)
    record("v1.1-canary", canary_total - canary_auto - errors, "human_review", 210.0)

    manager = CircuitBreakerRollbackManager(active_version="v1.1-canary", last_known_good_version="v1.0-stable")
    result: dict[str, object] = {"requests": canary_total, "auto_guide": canary_auto}

    # 1. Error rate is known right away.
    memo = manager.evaluate_and_protect(recorder.get_spans("v1.1-canary"))
    opened_at = "error_rate" if memo else None

    # 2. False guidance is known only after people review the answers.
    answers = [s for s in recorder.get_spans("v1.1-canary") if s.outcome == "auto_guide"]
    for i, span in enumerate(answers):
        recorder.record_review(span.span_id, "human_review" if i < false_guides else "auto_guide")
    if memo is None:
        memo = manager.evaluate_and_protect(recorder.get_spans("v1.1-canary"))
        opened_at = "review" if memo else None

    decision = compare_canary(recorder.get_spans("v1.0-stable"), recorder.get_spans("v1.1-canary"))
    result |= {
        "opened_at": opened_at,
        "affected": memo.affected_count if memo else 0,
        "route": manager.route_traffic("T-next"),
        "promote": decision.promote and memo is None,
        "reasons": [r.split(":")[0] for r in decision.reasons],
    }
    return result


def main() -> int:
    recorder = TraceRecorder()
    recorder.record(
        operation="ax_desk.classify",
        model_version="v1.1-canary",
        latency_ms=320.0,
        cost_usd=0.0008,
        outcome="auto_guide",
        fallback_reason="schema_retry",
    )
    exported = recorder.export_otlp_dict()["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    print("=== 1. One exported span: attributes ===")
    for attribute in exported["attributes"]:
        print(json.dumps(attribute, ensure_ascii=False))

    print(f"\n=== 2. Canary day ({DAILY_REQUESTS} requests, every canary answer reviewed) ===")
    print("| 카나리 비율 | 카나리 요청 | 오류 | 검수에서 찾은 오안내 | 스위치가 열린 때 | 다음 문의 | 승격 | 승격 거부 사유 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for percent, errors, false_guides in ((10, 0, 0), (10, 2, 0), (10, 3, 0), (10, 0, 1), (5, 0, 0)):
        r = replay(percent, errors, false_guides)
        print(
            f"| {percent}% | {r['requests']} | {errors} | {false_guides} | {r['opened_at'] or '-'} "
            f"| {r['route']} | {r['promote']} | {', '.join(r['reasons']) or '-'} |"  # type: ignore[arg-type]
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
