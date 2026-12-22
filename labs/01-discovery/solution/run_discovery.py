"""CLI runner for Lab 01 (AX Desk v0.1): Dataset Profile, Rule Baseline, ROI & Contract.

    python3 run_discovery.py              60건 리포트
    python3 run_discovery.py "문의 문장"  새 문장을 규칙에 넣어 보기
"""

from __future__ import annotations

import sys
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[2]
if str(LAB_ROOT) not in sys.path:
    sys.path.insert(0, str(LAB_ROOT))

from discovery import (  # noqa: E402
    ExecutionContract,
    calculate_roi,
    classify_rule_baseline,
    evaluate_rule_baseline,
    load_discovery_tickets,
    profile_dataset,
    validate_execution_contract,
)
from shared.eval_runner import Ticket  # noqa: E402

RULE_STEPS = (
    ("(no rule yet)", ()),
    ("+ external_api_blocked", ("external_api_blocked",)),
    ("+ too_short_ambiguous", ("too_short_ambiguous",)),
    ("+ risk_keyword", ("risk_keyword",)),
    ("+ guide_keyword / default_review", ("default_review",)),
)


def print_rule_steps(tickets: list[Ticket]) -> None:
    """Turn the rules on one by one. A ticket no active rule stops is auto-guided."""
    stopped_by: set[str] = set()
    for name, rules in RULE_STEPS:
        stopped_by.update(rules)
        auto = [
            t
            for t in tickets
            if classify_rule_baseline(t).matched_rule.split(":")[0] not in stopped_by
        ]
        wrong = sum(1 for t in auto if t.expected_label == "검토")
        print(f"{name:<34} auto-guided {len(auto):>2} | false auto-guide {wrong:>2}")


def print_sentences(sentences: list[str]) -> None:
    for i, message in enumerate(sentences, start=1):
        ticket = Ticket(f"NEW{i}", "new", "chat", message, "", "new", "", True)
        pred = classify_rule_baseline(ticket)
        print(f"{pred.predicted_label} | {pred.matched_rule} | {message}")


def main() -> None:
    if len(sys.argv) > 1:
        print_sentences(sys.argv[1:])
        return

    dataset_path = LAB_ROOT / "shared" / "datasets" / "ax_desk_tickets.jsonl"
    tickets = load_discovery_tickets(dataset_path)
    profile = profile_dataset(tickets)
    baseline = evaluate_rule_baseline(tickets)

    print("=== AX Desk v0.1 · Dataset Profile (60 tickets) ===")
    print(f"Total: {profile.total} | Split: {profile.by_split}")
    print(f"Expected Label: {profile.by_label}")
    print(f"Risk Tier: {profile.by_risk_tier}")
    print(f"External API Blocked (PII): {profile.external_api_blocked_count}")
    print(f"Distinct Categories: {len(profile.by_category)}")

    print("\n=== Deterministic Non-AI Rule Baseline ===")
    print(
        f"Auto-guided: {baseline.true_auto_guide}/{baseline.total} "
        f"({baseline.auto_coverage:.1%}) | "
        f"False Auto-Guide: {baseline.false_auto_guide} "
        f"({baseline.false_auto_guide_rate:.1%}) | "
        f"Over-escalation: {baseline.over_escalation}"
    )
    for split in ("golden", "holdout"):
        part = evaluate_rule_baseline([t for t in tickets if t.split == split])
        print(
            f"  {split:<7} {part.true_auto_guide:>2}/{part.total} ({part.auto_coverage:.1%}) | "
            f"False Auto-Guide: {part.false_auto_guide} | "
            f"Over-escalation: {part.over_escalation}"
        )

    print("\n=== Golden 40: Turning Rules On One by One ===")
    print_rule_steps([t for t in tickets if t.split == "golden"])

    roi_safe = calculate_roi(
        monthly_volume=1000,
        auto_coverage=baseline.auto_coverage,
        false_auto_guide_rate=0.0,
        review_min=3.0,
        correction_min=6.0,
        maintenance_min=180.0,
        hourly_rate_krw=30_000,
        build_hours=16.0,
        monthly_tool_cost_krw=30_000,
    )
    print("\n=== ROI Simulation (1,000 tickets/mo, 0% FAGR) ===")
    print(
        f"Baseline: {roi_safe.baseline_monthly_minutes:.0f}m -> "
        f"New Agent: {roi_safe.new_agent_minutes:.0f}m | "
        f"Net Saved: {roi_safe.net_saved_minutes:.0f}m/mo | "
        f"Net Benefit: {roi_safe.monthly_net_benefit_krw:,.0f} KRW/mo | "
        f"Payback: {roi_safe.payback_months} mo | 6m ROI: {roi_safe.six_month_roi_pct}%"
    )

    contract = ExecutionContract(
        task_name="AX Desk 반품·교환 단순 절차 자동 안내 v0.1",
        owner="ax-ops-lead",
        in_scope_actions=["반품 신청 경로 안내", "배송비·포장·기간 규정 안내"],
        out_of_scope_actions=["대리 반품 접수", "주문 취소·환불 처리", "파손·오배송 예외 승인"],
        success_metric="자동 해결 커버리지 >= 30% 및 오안내 0건",
        metric_denominator="전체 채팅 문의 대비 자동 해결 비율, 자동 안내 건수 대비 오안내율",
        max_false_auto_rate=0.0,
        data_boundary="allow_external_api=false(계좌·카드번호가 적혔거나 곧 적을 문의)는 외부 API 전송 차단",
        rollback_plan="오안내 1건 이상 발생 시 즉시 규칙 플래그 비활성화 후 전건 상담원 큐로 전환",
    )
    res = validate_execution_contract(contract)
    print(f"\n=== Execution Contract Validation: valid={res.valid} ===")


if __name__ == "__main__":
    main()
