"""CLI runner for Lab 02 (AX Desk v0.2): State Machine & AS-IS/TO-BE Bottleneck Analysis."""

from __future__ import annotations

from redesign import (
    ApprovalBoundaryError,
    IllegalStateTransitionError,
    ProcessStep,
    TicketState,
    TicketStateMachine,
    compare_as_is_to_be,
    passes_actor_name_check,
)


def main() -> None:
    print("=== AX Desk v0.2 · Ticket State Machine Audit Demo ===")
    sm = TicketStateMachine("T016", risk_tier="high", approver_ids={"ops-manager-kim"})
    sm.transition(TicketState.TRIAGED, actor="system", reason="mixed_intent_detected")
    try:
        sm.transition(TicketState.AUTO_GUIDED, actor="system", reason="sent_return_guide")
    except IllegalStateTransitionError as exc:
        print(f"  blocked: {exc}")
    sm.transition(TicketState.PENDING_APPROVAL, actor="system", reason="proxy_return_request")
    for actor in ("ai_bot", "svc-returns", "batch-job", "반품봇"):
        name_check = "pass" if passes_actor_name_check(actor) else "fail"
        try:
            sm.transition(TicketState.APPROVED, actor=actor, reason="order_verified")
        except ApprovalBoundaryError:
            print(f"  blocked: {actor} (name check: {name_check}, not in approver_ids)")
    sm.transition(TicketState.APPROVED, actor="ops-manager-kim", reason="verified_order_and_customer")
    sm.transition(TicketState.COMPLETED, actor="system", reason="return_ticket_issued")
    for rec in sm.audit_log:
        print(f"  {rec.ticket_id}: {rec.from_state.value} -> {rec.to_state.value} (by {rec.actor}: {rec.reason})")

    as_is = [
        ProcessStep("주문 파일 내려받기", active_work_min=5.0, owner="human"),
        ProcessStep("취소·중복 확인과 합산", active_work_min=12.0, owner="human"),
        ProcessStep("보고서 작성과 검산", active_work_min=8.0, owner="human"),
        ProcessStep("팀장 승인 대기", active_work_min=0.0, wait_min=15.0, owner="approver"),
    ]
    to_be_normal = [
        ProcessStep("자동 수집·집계", active_work_min=2.0, owner="system"),
        ProcessStep("원본 대조·검산", active_work_min=10.0, owner="human"),
        ProcessStep("팀장 승인 대기", active_work_min=0.0, wait_min=15.0, owner="approver"),
    ]
    to_be_fixed_approval = [
        ProcessStep("자동 수집·집계", active_work_min=2.0, owner="system"),
        ProcessStep("원본 대조·검산", active_work_min=10.0, owner="human"),
        ProcessStep("팀장 09:40 고정 승인 대기", active_work_min=0.0, wait_min=28.0, owner="approver"),
    ]

    rep1 = compare_as_is_to_be(as_is, to_be_normal)
    rep2 = compare_as_is_to_be(as_is, to_be_fixed_approval)
    rep3 = compare_as_is_to_be(as_is, to_be_normal, monthly_maintenance_min=280.0)
    rep4 = compare_as_is_to_be(as_is, to_be_normal, monthly_maintenance_min=300.0)

    print("\n=== AS-IS vs TO-BE Scenarios ===")
    for label, rep in [
        ("Normal TO-BE (15m wait, 60m/mo maint)", rep1),
        ("Fixed 09:40 Approval (28m wait)", rep2),
        ("Past Break-even (280m/mo maint)", rep3),
        ("High Maintenance (300m/mo maint)", rep4),
    ]:
        print(
            f"- {label}: elapsed {rep.as_is.total_elapsed_min:.0f}m -> {rep.to_be.total_elapsed_min:.0f}m | "
            f"active {rep.as_is.operator_active_min:.0f}m -> {rep.to_be.operator_active_min:.0f}m | "
            f"net_saved={rep.net_monthly_saved_min:.0f}m/mo | "
            f"net_benefit={rep.monthly_net_benefit_krw:,.0f} KRW | "
            f"payback={rep.payback_months}m | 6m_ROI={rep.six_month_roi_pct}% | "
            f"warning={rep.bottleneck_warning}"
        )


if __name__ == "__main__":
    main()
