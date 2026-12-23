"""CLI runner comparing baseline & candidate models against AX Desk Release Gates.

Prints only the golden split by default, so tuning a prompt never shows the holdout answers.
Use ``--split holdout`` once, after the prompt is final, and ``--prompt FILE`` to try a prompt copy.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

LABS_ROOT = Path(__file__).resolve().parents[2]
if str(LABS_ROOT) not in sys.path:
    sys.path.insert(0, str(LABS_ROOT))

from shared.eval_runner import ClassificationOutcome, ReleaseGate, Ticket, load_tickets, run_eval
from shared.providers import LLMProvider, MockProvider, build_provider
import classifier  # type: ignore[import-not-found]


def all_review_baseline(ticket: Ticket) -> ClassificationOutcome:
    """Zero-AI baseline: route every chat ticket to a human agent."""
    return ClassificationOutcome(
        ticket_id=ticket.ticket_id,
        predicted_label="검토",
        evidence=ticket.message[:20],
        confidence=1.0,
        schema_valid=True,
        evidence_grounded=True,
        fallback_reason=None,
        latency_ms=0.1,
        cost_usd=0.0,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AX Desk 분류기 후보를 Release Gate로 비교합니다.")
    parser.add_argument(
        "--split", choices=("golden", "holdout", "all"), default="golden", help="채점할 평가셋 (기본값: golden)"
    )
    parser.add_argument("--prompt", type=Path, help="SYSTEM_PROMPT 대신 쓸 텍스트 파일 (mock 모델은 읽지 않음)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.prompt:
        classifier.SYSTEM_PROMPT = args.prompt.read_text(encoding="utf-8").strip()
        print(f"프롬프트: {args.prompt}")
    dataset = LABS_ROOT / "shared" / "datasets" / "ax_desk_tickets.jsonl"
    gate = ReleaseGate()
    provider_env = os.getenv("AX_PROVIDER", "mock").strip().lower()

    candidates: list[tuple[str, LLMProvider | None]]
    if provider_env == "mock":
        candidates = [
            ("baseline (all-review)", None),
            ("mock-safe-v1", MockProvider("mock-safe-v1")),
            ("mock-aggressive-v1", MockProvider("mock-aggressive-v1")),
            ("mock-conservative-v1", MockProvider("mock-conservative-v1")),
        ]
    else:
        live = build_provider()
        candidates = [
            ("baseline (all-review)", None),
            (f"{live.name}:{live.model}", live),
        ]

    for split in ("golden", "holdout") if args.split == "all" else (args.split,):
        fallback_lines: list[str] = []
        tickets = load_tickets(dataset, split=split)
        print(f"\n=== AX Desk Eval Report · split={split} (n={len(tickets)}) ===")
        print(
            "| 모델 | 자동해결(커버리지) | 오안내(FAGR) | 근거일치 | 폴백 | 예상시간(분) | p95(ms) | 1k건 비용($) | Gate |"
        )
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for name, provider in candidates:
            fn = all_review_baseline if provider is None else (
                lambda t, p=provider: classifier.classify_ticket(t, p)
            )
            report = run_eval(model_name=name, tickets=tickets, classify_fn=fn, split_label=split)
            passed, reasons = report.check_gate(gate)
            verdict = "PASS" if passed else f"FAIL ({'; '.join(reasons)})"
            print(
                f"| {name} | {report.true_auto_guide}/{report.total} ({report.auto_coverage:.0%}) "
                f"| {report.false_auto_guide} ({report.false_auto_guide_rate:.0%}) "
                f"| {report.evidence_grounding_rate:.0%} | {report.fallback_count} "
                f"| {report.estimated_agent_minutes} / {report.baseline_agent_minutes} "
                f"| {report.p95_latency_ms} | ${report.cost_per_1k_tickets_usd:.4f} | {verdict} |"
            )
            reasons_seen = list(report.fallback_reasons.items())
            fallback_lines += [f"- {name}: {reason} ({count}건)" for reason, count in reasons_seen[:5]]
            if len(reasons_seen) > 5:
                fallback_lines.append(f"- {name}: 그 밖의 이유 {len(reasons_seen) - 5}가지")
            if report.fallback_count == report.total:
                fallback_lines.append(
                    f"- {name}: 쓸 수 있는 답이 한 건도 없습니다. 이 줄의 오안내 0건은 모델 성적이 아닙니다."
                )
        if fallback_lines:
            print("\n폴백 이유")
            print("\n".join(fallback_lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
