from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class State(TypedDict):
    review: str
    approved: bool


def notify_and_wait(state: State) -> dict:
    print("  관리자에게 알림 문자를 보냈어요.")  # 멈추기 전에 한 일
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}


def notify(state: State) -> dict:
    print("  관리자에게 알림 문자를 보냈어요.")
    return {}


def wait(state: State) -> dict:
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}


def run(title: str, builder: StateGraph) -> None:
    graph = builder.compile(checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "t1"}}
    print(f"== {title}")
    print("처음 실행:")
    graph.invoke({"review": "주문하고 일주일을 기다렸어요."}, config)
    print("이어 가기:")
    graph.invoke(Command(resume={"action": "approve"}), config)
    print()


one = StateGraph(State)
one.add_node("notify_and_wait", notify_and_wait)
one.add_edge(START, "notify_and_wait")
one.add_edge("notify_and_wait", END)
run("알림과 멈춤을 한 노드에", one)

two = StateGraph(State)
two.add_node("notify", notify)
two.add_node("wait", wait)
two.add_edge(START, "notify")
two.add_edge("notify", "wait")
two.add_edge("wait", END)
run("알림 노드를 따로", two)
