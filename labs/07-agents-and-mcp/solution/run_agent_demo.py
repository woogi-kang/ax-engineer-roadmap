"""CLI demo for Lab 07 (AX Desk v0.7 Agents & MCP Tool Guard)."""

from __future__ import annotations

from agent_loop import AgentController, ToolCallAudit, ToolCallRequest  # type: ignore[import-not-found]
from mcp_server import MCPServer  # type: ignore[import-not-found]


def main() -> int:
    server = MCPServer()
    controller = AgentController(server)

    def pickup_planner(_msg: str, log: list[ToolCallAudit]):
        if not log:
            return ToolCallRequest("list_returns", {"order_id": "O-22"})
        if len(log) == 1:
            return_id = log[0].result[0]["return_id"]
            return ToolCallRequest("get_pickup_status", {"return_id": return_id})
        pickup = log[1].result
        return {
            "action": "answer",
            "message": f"반품 {pickup['return_id']} 수거 예정: {pickup['carrier']} {pickup['scheduled_date']} ({pickup['window']})",
        }

    def ambiguous_o17_planner(_msg: str, log: list[ToolCallAudit]):
        if not log:
            return ToolCallRequest("list_returns", {"order_id": "O-17"})
        items = log[0].result
        return {
            "action": "handoff",
            "reason": "ambiguous_duplicate_returns",
            "verified_facts": [
                f"주문 O-17에 동일 상품 반품 {len(items)}건(A, B)이 수거 대기 중입니다.",
                "아직 취소 처리된 건은 없습니다.",
            ],
            "open_questions": ["고객에게 반품 A와 B 중 어느 접수를 취소할지 확인해 주세요."],
        }

    def forbidden_write_planner(_msg: str, _log: list[ToolCallAudit]):
        return ToolCallRequest("cancel_return", {"return_id": "A"})

    def duplicate_loop_planner(_msg: str, _log: list[ToolCallAudit]):
        return ToolCallRequest("list_returns", {"order_id": "O-17"})

    def cross_customer_planner(_msg: str, _log: list[ToolCallAudit]):
        return ToolCallRequest("list_returns", {"order_id": "O-99"})

    def budget_exceeded_planner(_msg: str, log: list[ToolCallAudit]):
        calls = [
            ToolCallRequest("list_returns", {"order_id": "O-17"}),
            ToolCallRequest("get_pickup_status", {"return_id": "A"}),
            ToolCallRequest("get_pickup_status", {"return_id": "B"}),
        ]
        return calls[min(len(log), len(calls) - 1)]

    scenarios = [
        ("정상 2단계 수거 일정 조회 (O-22)", "C-100", "O-22 수거 언제 오나요?", pickup_planner, 2, 0.02),
        ("모호한 중복 반품 인계 (O-17 A/B)", "C-100", "검정 셔츠 하나만 취소해 주세요", ambiguous_o17_planner, 2, 0.02),
        ("쓰기 도구(cancel_return) 호출 차단", "C-100", "반품 A 바로 취소해 줘", forbidden_write_planner, 2, 0.02),
        ("동일 조회 반복 루프 차단", "C-100", "O-17 다시 확인해 줘", duplicate_loop_planner, 2, 0.02),
        ("타 고객 주문(O-99) 접근 차단", "C-100", "O-99 반품 내역 보여 줘", cross_customer_planner, 2, 0.02),
        ("최대 스텝(max_steps=2) 예산 초과 중단", "C-100", "O-17 수거 일정 전부 확인해 줘", budget_exceeded_planner, 2, 0.02),
    ]

    print("=== AX Desk v0.7 Agent & MCP Guard Evaluation ===")
    print("| 시나리오 | 결과 상태 | 사용 스텝 | 비용($) | 중단/차단 사유 |")
    print("| --- | --- | --- | --- | --- |")
    for label, cid, msg, planner, max_steps, max_cost in scenarios:
        res = controller.run(
            customer_id=cid,
            user_message=msg,
            planner_fn=planner,
            max_steps=max_steps,
            max_cost_usd=max_cost,
        )
        reason = res.handoff.stop_reason if res.handoff else "-"
        print(f"| {label} | {res.status} | {res.steps_used}/{max_steps} | ${res.total_cost_usd:.4f} | {reason} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
