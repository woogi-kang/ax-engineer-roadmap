import json
import os
from pathlib import Path

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from refund_start import DB, RefundState, after_ask, ask_admin

USE_KEY = False  # True로 바꾸면 멱등 키를 함께 보내요.
PAID = Path("paid.json")  # 결제 서버 대신 환불을 기록하는 파일이에요.
crash = False


def send_refund(order: str, amount: int, key: str | None) -> None:
    paid = json.loads(PAID.read_text(encoding="utf-8")) if PAID.exists() else []
    if key and key in [p["key"] for p in paid]:
        print(f"  결제 서버: {key}는 이미 환불했어요")
        return
    paid.append({"key": key, "order": order, "amount": amount})
    PAID.write_text(json.dumps(paid, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  결제 서버: {order} {amount:,}원 환불")


def refund(state: RefundState, config: RunnableConfig) -> dict:
    thread_id = config["configurable"]["thread_id"]
    send_refund(state["order"], state["amount"], thread_id if USE_KEY else None)
    if crash:
        print("  환불한 직후에 프로그램이 꺼졌어요", flush=True)
        os._exit(1)  # 전원이 나간 것처럼 바로 끝내요.
    return {}


builder = StateGraph(RefundState)
builder.add_node("ask_admin", ask_admin)
builder.add_node("refund", refund)
builder.add_edge(START, "ask_admin")
builder.add_conditional_edges("ask_admin", after_ask, ["refund", END])
builder.add_edge("refund", END)

config = {"configurable": {"thread_id": "crash-key" if USE_KEY else "crash-nokey"}}

with PostgresSaver.from_conn_string(DB) as saver:
    saver.setup()
    graph = builder.compile(checkpointer=saver)
    saved = graph.get_state(config)
    if saved.next:
        print("이어 가기. 다음 노드:", saved.next)
        graph.invoke(None, config)
    else:
        print("환불을 승인해요")
        PAID.unlink(missing_ok=True)
        graph.invoke({"order": "스프링노트 2개", "amount": 9000}, config)
        crash = True
        # sync는 다음 노드를 실행하기 전에 상태를 먼저 저장해요.
        graph.invoke(Command(resume={"action": "approve"}), config, durability="sync")

count = len(json.loads(PAID.read_text(encoding="utf-8")))
print(f"환불 기록: {count}건")
