from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from reply_graph import build

graph = build(InMemorySaver())

# 관리자의 결정이에요. 실제 서비스라면 버튼과 입력창으로 받아요.
CASES = [
    ("주문하고 일주일을 기다렸어요.", {"action": "approve"}),
    ("스프링노트는 튼튼한데 배송이 너무 느려요.",
     {"action": "edit", "reply": "배송이 늦어 불편하셨죠, 죄송해요. 다음 달부터 출고를 하루 두 번으로 늘려요."}),
    ("상자가 찌그러져서 왔어요.", {"action": "reject"}),
]

for n, (review, decision) in enumerate(CASES, start=1):
    config = {"configurable": {"thread_id": f"review-{n}"}}
    result = graph.invoke({"review": review}, config)
    print(f"== 리뷰 {n}: {review}")
    print("멈춤:", result["__interrupt__"][0].value["draft"])
    print("다음 노드:", graph.get_state(config).next)

    result = graph.invoke(Command(resume=decision), config)
    print("결정:", decision["action"], "→ 승인" if result["approved"] else "→ 게시 안 함")
    print("최종 답글:", result["reply"])
    print()
