from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from reply_graph import build

graph = build(InMemorySaver())

# 실제 화면이라면 버튼과 입력 칸으로 받을 사장님의 결정이에요.
CASES = [
    ("주문하고 20분을 기다렸어요.", {"action": "approve"}),
    ("라떼는 고소한데 자리가 너무 좁아요.",
     {"action": "edit", "reply": "자리가 좁아 불편하셨죠, 죄송해요. 다음 달부터 2층 자리를 넓혀요."}),
    ("화장실이 지저분했어요.", {"action": "reject"}),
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
