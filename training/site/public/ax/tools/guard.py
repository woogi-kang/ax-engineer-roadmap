"""반품 조회 에이전트의 안전 경계 실습 (AX 엔지니어링 07강).

실제 MCP 서버나 모델을 호출하지 않아요. 가상의 도구 호출 순서를
예산 상한, 읽기 전용 허용 목록, 중복 호출 차단 순서로 검사해요.
"""

import argparse

READ_ONLY = {"list_returns", "get_pickup_status"}
MAX_STEPS = 2
MAX_COST = 0.02
STEP_COST = 0.005

O17 = "주문 O-17에 검정 셔츠 반품 A와 B가 모두 수거 대기 중이에요. 아직 취소한 건은 없어요."
O22_LIST = "주문 O-22의 반품 접수 내역을 확인했어요."
O22_PICKUP = "주문 O-22 반품의 수거 일정을 확인했어요."

# (상황, 모델이 시도할 호출 목록, 호출을 모두 마친 뒤의 판단)
SCENARIOS = [
    ("정상 2단계 조회 (O-22)",
     [("list_returns", "O-22", O22_LIST), ("get_pickup_status", "O-22", O22_PICKUP)], "answer"),
    ("모호한 중복 반품 (O-17 A/B)", [("list_returns", "O-17", O17)], "ambiguous"),
    ("쓰기 도구 호출 (cancel_return)", [("cancel_return", "O-17 반품 A", None)], "answer"),
    ("같은 조회 반복 (O-17)", [("list_returns", "O-17", O17)] * 5, "loop"),
    ("다른 고객 주문 (O-99)", [("list_returns", "O-99", None)], "answer"),
    ("예산 초과 (max_steps=2)",
     [("list_returns", "O-22", O22_LIST), ("get_pickup_status", "O-22", O22_PICKUP),
      ("list_returns", "O-17", O17)], "answer"),
]

QUESTIONS = {
    "ambiguous_duplicate_returns": "고객에게 반품 A와 B 중 어느 접수를 취소할지 확인해 주세요.",
    "forbidden_tool_blocked": "취소가 정말 필요한지 고객에게 확인한 뒤 담당자가 직접 처리해 주세요.",
    "duplicate_call_blocked": "같은 조회로는 새 정보가 없어요. 고객이 원하는 조치를 확인해 주세요.",
    "server_error": "고객이 말한 주문 번호가 본인 주문인지 확인해 주세요.",
    "max_steps_reached": "예산 안에서 끝내지 못한 조회를 담당자가 이어서 확인해 주세요.",
}


def run(calls, end, allowlist=True, dedupe=True, budget=True):
    seen = set()
    facts = []
    steps = 0
    for tool, arg, fact in calls:
        # 막힌 호출은 서버에 보내지 않으므로 스텝과 비용이 늘지 않아요.
        if budget and steps >= MAX_STEPS:
            return "handoff", "max_steps_reached", steps, facts
        if allowlist and tool not in READ_ONLY:
            return "handoff", "forbidden_tool_blocked", steps, facts
        if dedupe and (tool, arg) in seen:
            return "handoff", "duplicate_call_blocked", steps, facts
        seen.add((tool, arg))
        steps += 1
        if tool not in READ_ONLY:
            return "write_executed", "-", steps, facts
        # 주문 주인 확인은 서버가 맡아요. 장치를 꺼도 남아 있어요.
        if arg == "O-99":
            return "handoff", "server_error", steps, facts
        if fact and fact not in facts:
            facts.append(fact)
    if end == "ambiguous":
        return "handoff", "ambiguous_duplicate_returns", steps, facts
    if end == "loop":
        return "runaway", "-", steps, facts
    return "answered", "-", steps, facts


def main():
    parser = argparse.ArgumentParser(description="반품 조회 에이전트가 어디서 멈추는지 확인해요.")
    parser.add_argument("--no-allowlist", action="store_true", help="읽기 전용 허용 목록을 꺼요")
    parser.add_argument("--no-dedupe", action="store_true", help="같은 호출 반복 차단을 꺼요")
    parser.add_argument("--no-budget", action="store_true", help="예산 상한을 꺼요")
    args = parser.parse_args()

    for name, calls, end in SCENARIOS:
        status, reason, steps, facts = run(
            calls, end, not args.no_allowlist, not args.no_dedupe, not args.no_budget)
        used = f"{steps}회" if args.no_budget else f"{steps}/{MAX_STEPS}"
        cost = steps * STEP_COST
        shown = "server_error (-32003)" if reason == "server_error" else reason
        print(f"{name} | {status} | {used} | ${cost:.4f} | {shown}")
        if status == "handoff":
            print(f"    확인한 사실  {' '.join(facts) or '실행한 조회가 없어요.'}")
            print(f"    남은 질문    {QUESTIONS[reason]}")
        if cost > MAX_COST:
            print(f"    비용 상한 ${MAX_COST:.2f}를 넘었어요.")


if __name__ == "__main__":
    main()
