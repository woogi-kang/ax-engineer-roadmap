from typing import TypedDict

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

DB = "postgresql://postgres:cafe1234@localhost:5432/postgres"
# 환불 요청 하나가 대화 하나예요. 왼쪽이 thread_id예요.
REQUESTS = {"refund-1": ("케이크 1조각", 6500), "refund-2": ("라떼 2잔", 9000), "refund-3": ("스콘 1개", 3500)}


class RefundState(TypedDict):
    order: str
    amount: int
    approved: bool


def ask_owner(state: RefundState) -> dict:
    decision = interrupt({"order": state["order"], "amount": state["amount"]})
    return {"approved": decision["action"] == "approve"}


def refund(state: RefundState) -> dict:
    print(f"  환불 처리: {state['order']} {state['amount']:,}원")
    return {}


def after_ask(state: RefundState) -> str:
    if state["approved"]:
        return "refund"
    return END


def build_refund(checkpointer):
    builder = StateGraph(RefundState)
    builder.add_node("ask_owner", ask_owner)
    builder.add_node("refund", refund)
    builder.add_edge(START, "ask_owner")
    builder.add_conditional_edges("ask_owner", after_ask, ["refund", END])
    builder.add_edge("refund", END)
    return builder.compile(checkpointer=checkpointer)


if __name__ == "__main__":
    with PostgresSaver.from_conn_string(DB) as saver:
        saver.setup()
        graph = build_refund(saver)
        for thread_id, (order, amount) in REQUESTS.items():
            config = {"configurable": {"thread_id": thread_id}}
            graph.invoke({"order": order, "amount": amount}, config)
            print(f"멈춤 {thread_id}: {order} {amount:,}원")
