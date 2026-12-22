from typing import Literal, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)


class AskState(TypedDict):
    question: str
    topic: str
    answer: str


class Topic(BaseModel):
    topic: Literal["주문", "환불", "기타"]


classifier = model.with_structured_output(Topic)


def sort_question(state: AskState) -> dict:
    result = classifier.invoke(
        "카페 손님 문의를 주문, 환불, 기타 중 하나로 분류해요.\n\n"
        f"<question>\n{state['question']}\n</question>"
    )
    return {"topic": result.topic}


def order_desk(state: AskState) -> dict:
    return {"answer": "주문 담당: 메뉴와 수량을 확인하고 주문을 받을게요."}


def refund_desk(state: AskState) -> dict:
    return {"answer": "환불 담당: 영수증 사진을 보내 주시면 사장님이 확인해요."}


def other_desk(state: AskState) -> dict:
    return {"answer": "기타: 매장 안내 페이지를 보내 드릴게요."}


def pick_desk(state: AskState) -> str:
    if state["topic"] == "주문":
        return "order_desk"
    if state["topic"] == "환불":
        return "refund_desk"
    return "other_desk"


builder = StateGraph(AskState)
builder.add_node("sort_question", sort_question)
builder.add_node("order_desk", order_desk)
builder.add_node("refund_desk", refund_desk)
builder.add_node("other_desk", other_desk)
builder.add_edge(START, "sort_question")
builder.add_conditional_edges("sort_question", pick_desk,
                              ["order_desk", "refund_desk", "other_desk"])
builder.add_edge("order_desk", END)
builder.add_edge("refund_desk", END)
builder.add_edge("other_desk", END)
graph = builder.compile()

if __name__ == "__main__":
    for question in ["아이스 라떼 두 잔 포장돼요?", "어제 산 케이크가 상해서 돈을 돌려받고 싶어요.", "가게 앞에 주차할 수 있나요?"]:
        print("문의:", question)
        for update in graph.stream({"question": question}, stream_mode="updates"):
            for node, change in update.items():
                print(f"[{node}]", change)
        print()
