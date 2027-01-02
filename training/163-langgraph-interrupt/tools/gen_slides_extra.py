"""163강 슬라이드에만 쓰는 실제 출력을 받아요. README에 넣는 출력(gen_responses.py)과 따로 둬요.

RAG 4강의 vdb 컨테이너를 켜고 이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_slides_extra.py

결과는 tools/out/163-07.txt~163-13.txt에 저장돼요. 기존 163-01~06과 review-42 기록은 건드리지 않아요.

- 163-07 멈춘 결과의 __interrupt__를 그대로 출력하기 (모델 1번)
- 163-08 같은 대화의 get_state()로 본 저장된 값과 다음 노드
- 163-09 새 프로그램에서 메모리 체크포인터로 같은 thread_id를 찾기 (비어 있어요)
- 163-10 멈춘 적 없는 thread_id로 이어 가기 (모델 없이 KeyError)
- 163-11 DB 주소가 틀리거나 꺼졌을 때 (5432 대신 아무도 없는 5433번 포트, 모델 없이)
- 163-12 실제 상황: 환불 요청 세 건을 멈춰 두는 프로그램 (모델 없이)
- 163-13 실제 상황: 다른 프로그램이 대기 중인 환불을 찾아 하나만 승인 (모델 없이)

환불 예제는 refund-1~3 thread_id만 쓰고, 시작할 때와 끝날 때 그 기록만 지워요. 테이블 구조와 review-42 기록은 그대로예요.
"""

import subprocess
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SRC = HERE.parent / "src"
sys.path.insert(0, str(SRC))

from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.checkpoint.postgres import PostgresSaver  # noqa: E402
from langgraph.types import Command  # noqa: E402

DB = "postgresql://postgres:shop1234@localhost:5432/postgres"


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


REFUNDS = ["refund-1", "refund-2", "refund-3"]


def clear_refunds() -> None:
    import psycopg

    with psycopg.connect(DB) as conn:
        for table in ["checkpoint_writes", "checkpoint_blobs", "checkpoints"]:
            conn.execute(f"DELETE FROM {table} WHERE thread_id = ANY(%s)", (REFUNDS,))


def program(name: str) -> str:
    """수강생이 치는 것과 같은 src의 파일을 새 프로그램으로 돌려요."""
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=SRC, timeout=900, stdin=subprocess.DEVNULL)
    return (done.stdout + done.stderr).strip("\n").rstrip()


def main() -> None:
    from reply_graph import build

    # 163-07, 163-08: 멈춘 결과와 저장된 상태 (모델 1번)
    if need("163-07") or need("163-08"):
        graph = build(InMemorySaver())
        config = {"configurable": {"thread_id": "review-1"}}
        result = graph.invoke({"review": "주문하고 일주일을 기다렸어요."}, config)
        save("163-07", repr(result["__interrupt__"]))
        saved = graph.get_state(config)
        save("163-08", f"values: {saved.values}\nnext: {saved.next}")

    # 163-09: 새 프로그램에서는 메모리 체크포인터가 비어 있어요
    if need("163-09"):
        save("163-09", program("forget.py"))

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
            with PostgresSaver.from_conn_string("postgresql://postgres:shop1234@localhost:5433/postgres") as saver:
                saver.setup()
        except Exception as error:  # noqa: BLE001
            save("163-11", last_lines(error))

    # 163-12, 163-13: 환불 승인, 두 프로그램
    if need("163-12") or need("163-13"):
        clear_refunds()
        save("163-12", program("refund_start.py"))
        save("163-13", program("refund_inbox.py"))
        clear_refunds()  # 163-06의 테이블 출력(gen_responses.py)이 늘 review-42 한 줄로 나오게 지워 둬요.


if __name__ == "__main__":
    main()
