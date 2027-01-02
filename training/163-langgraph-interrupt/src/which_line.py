import sys
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, StateGraph
from langgraph.types import Command, interrupt


class State(TypedDict):
    review: str
    approved: bool


def notify_and_wait(state: State) -> dict:
    print("  관리자에게 알림 문자를 보냈어요.")
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}


builder = StateGraph(State)
builder.add_node("notify_and_wait", notify_and_wait)
builder.add_edge(START, "notify_and_wait")
graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "t1"}}


def show_line(frame, event, arg):
    # 파이썬이 한 줄을 실행하기 직전마다 호출해요. 위 노드 안의 줄만 출력해요.
    if frame.f_code.co_name != "notify_and_wait":
        return None
    if event == "line":
        print(f"{frame.f_lineno}번 줄")
    return show_line


def run(title: str, given) -> None:
    print(f"== {title}")
    sys.settrace(show_line)
    graph.invoke(given, config)
    sys.settrace(None)
    saved = graph.get_state(config)
    print("저장된 값:", saved.values)
    print("다음 노드:", saved.next)
    print()


run("처음 실행", {"review": "주문하고 일주일을 기다렸어요."})
run("이어 가기", Command(resume={"action": "approve"}))
