"""163강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.

RAG 4강의 vdb 컨테이너를 켜고 이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_slides_extra.py

결과는 tools/out/163-07.txt~163-13.txt에 저장돼요. 기존 163-01~06과 review-42 기록은 건드리지 않아요.

- 163-07 멈춘 결과의 __interrupt__를 그대로 찍기 (모델 1번)
- 163-08 같은 대화의 get_state()로 본 저장된 값과 다음 노드
- 163-09 새 프로그램에서 메모리 체크포인터로 같은 thread_id를 찾기 (비어 있어요)
- 163-10 멈춘 적 없는 thread_id로 이어 가기 (모델 없이 KeyError)
- 163-11 DB 주소가 틀리거나 꺼졌을 때 (5432 대신 아무도 없는 5433번 포트, 모델 없이)
- 163-12 실제 상황: 환불 요청 세 건을 멈춰 두는 프로그램 (모델 없이)
- 163-13 실제 상황: 다른 프로그램이 대기 중인 환불을 찾아 하나만 승인 (모델 없이)

환불 예제는 refund-1~3 thread_id만 쓰고, 시작할 때와 끝날 때 그 기록만 지워요. 표 구조와 review-42 기록은 그대로예요.
"""

import subprocess
import sys
import traceback
from pathlib import Path
from typing import TypedDict

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SRC = HERE.parent / "src"
sys.path.insert(0, str(SRC))

from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.checkpoint.postgres import PostgresSaver  # noqa: E402
from langgraph.graph import END, START, StateGraph  # noqa: E402
from langgraph.types import Command, interrupt  # noqa: E402

DB = "postgresql://postgres:cafe1234@localhost:5432/postgres"


def need(case_id: str) -> bool:
    if (OUT / f"{case_id}.txt").exists():
        print("있어서 건너뛰어요", case_id)
        return False
    return True


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def last_lines(error: Exception) -> str:
    return "".join(traceback.format_exception_only(type(error), error)).replace("\t", "    ").strip()


# ---------------------------------------------------------------------------------------------------------------------
# 환불 승인 그래프 (실제 상황)
# ---------------------------------------------------------------------------------------------------------------------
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


REQUESTS = {"refund-1": ("케이크 1조각", 6500), "refund-2": ("라떼 2잔", 9000), "refund-3": ("스콘 1개", 3500)}


def refund_start() -> None:
    """첫째 프로그램: 환불 요청 세 건을 받아 사장님 확인에서 멈추고 끝나요."""
    with PostgresSaver.from_conn_string(DB) as saver:
        graph = build_refund(saver)
        for thread_id, (order, amount) in REQUESTS.items():
            config = {"configurable": {"thread_id": thread_id}}
            graph.invoke({"order": order, "amount": amount}, config)
            print(f"멈춤 {thread_id}: {order} {amount:,}원")


def show_waiting(graph) -> None:
    for thread_id in REQUESTS:
        saved = graph.get_state({"configurable": {"thread_id": thread_id}})
        if saved.next:
            print(f"대기 {thread_id}: {saved.values['order']} {saved.values['amount']:,}원 {saved.next}")


def refund_inbox() -> None:
    """둘째 프로그램: 대기 중인 환불을 찾아 refund-2만 승인해요."""
    with PostgresSaver.from_conn_string(DB) as saver:
        graph = build_refund(saver)
        print("== 대기 중인 환불")
        show_waiting(graph)
        print("== refund-2 승인")
        graph.invoke(Command(resume={"action": "approve"}), {"configurable": {"thread_id": "refund-2"}})
        print("== 남은 환불")
        show_waiting(graph)


def forget() -> None:
    """새 프로그램에서 메모리 체크포인터로 앞 프로그램의 대화를 찾아요."""
    from reply_graph import build

    graph = build(InMemorySaver())
    saved = graph.get_state({"configurable": {"thread_id": "review-1"}})
    print("values:", saved.values)
    print("next:", saved.next)


def clear_refunds() -> None:
    import psycopg

    with psycopg.connect(DB) as conn:
        for table in ["checkpoint_writes", "checkpoint_blobs", "checkpoints"]:
            conn.execute(f"DELETE FROM {table} WHERE thread_id = ANY(%s)", (list(REQUESTS),))


def program(name: str) -> str:
    done = subprocess.run([sys.executable, __file__, name], capture_output=True, text=True, cwd=SRC, timeout=900, stdin=subprocess.DEVNULL)
    return (done.stdout + done.stderr).strip("\n").rstrip()


def main() -> None:
    from reply_graph import build

    # 163-07, 163-08: 멈춘 결과와 저장된 상태 (모델 1번)
    if need("163-07") or need("163-08"):
        graph = build(InMemorySaver())
        config = {"configurable": {"thread_id": "review-1"}}
        result = graph.invoke({"review": "주문하고 20분을 기다렸어요."}, config)
        save("163-07", repr(result["__interrupt__"]))
        saved = graph.get_state(config)
        save("163-08", f"values: {saved.values}\nnext: {saved.next}")

    # 163-09: 새 프로그램에서는 메모리 체크포인터가 비어 있어요
    if need("163-09"):
        save("163-09", program("forget"))

    # 163-10: 멈춘 적 없는 thread_id로 이어 가기
    if need("163-10"):
        graph = build(InMemorySaver())
        try:
            graph.invoke(Command(resume={"action": "approve"}), {"configurable": {"thread_id": "review-99"}})
        except Exception as error:  # noqa: BLE001
            save("163-10", last_lines(error))

    # 163-11: DB에 닿지 않을 때 (5433번에는 아무 서버도 없어요)
    if need("163-11"):
        try:
            with PostgresSaver.from_conn_string("postgresql://postgres:cafe1234@localhost:5433/postgres") as saver:
                saver.setup()
        except Exception as error:  # noqa: BLE001
            save("163-11", last_lines(error))

    # 163-12, 163-13: 환불 승인, 두 프로그램
    if need("163-12") or need("163-13"):
        clear_refunds()
        save("163-12", program("refund-start"))
        save("163-13", program("refund-inbox"))
        clear_refunds()  # 163-06의 표 출력(gen_responses.py)이 늘 review-42 한 줄로 나오게 지워 둬요.


if __name__ == "__main__":
    if len(sys.argv) > 1:
        {"refund-start": refund_start, "refund-inbox": refund_inbox, "forget": forget}[sys.argv[1]]()
    else:
        main()
