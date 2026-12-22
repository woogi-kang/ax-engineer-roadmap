from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import Command

from refund_start import DB, REQUESTS, build_refund


def show_waiting(graph) -> None:
    for thread_id in REQUESTS:
        saved = graph.get_state({"configurable": {"thread_id": thread_id}})
        if saved.next:
            print(f"대기 {thread_id}: {saved.values['order']} {saved.values['amount']:,}원 {saved.next}")


with PostgresSaver.from_conn_string(DB) as saver:
    graph = build_refund(saver)
    print("== 대기 중인 환불")
    show_waiting(graph)
    print("== refund-2 승인")
    graph.invoke(Command(resume={"action": "approve"}), {"configurable": {"thread_id": "refund-2"}})
    print("== 남은 환불")
    show_waiting(graph)
