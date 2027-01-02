"""151강 슬라이드에만 쓰는 실제 출력을 받아요. README의 출력(gen_responses.py)과 따로 둬요.

4강의 pgvector 컨테이너(vdb)를 켜고, 이 폴더에서 실행해요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_slides_extra.py

결과는 tools/out/151-04.txt, 151-05.txt에 저장돼요.
"""

import io
import sys
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import ollama  # noqa: E402
import psycopg  # noqa: E402
from pgvector import Vector  # noqa: E402
from pgvector.psycopg import register_vector  # noqa: E402

from search import DSN, EMBED_MODEL, search  # noqa: E402

OUT = HERE / "out"


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def capture(fn):
    buf = io.StringIO()
    with redirect_stdout(buf):
        fn()
    return buf.getvalue()


# 151-04: 고객 말투와 매뉴얼 말투로 물었을 때 정답 조각까지의 거리와 1등
PAIRS = [
    ("shipping.md#1", "택배 조회 번호 어디 있어요?", "송장 번호는 어디에 적혀 있어요?"),
    ("points.md#1", "포인트 얼마부터 쓸 수 있어요?", "적립금이 얼마 넘게 모이면 다음 주문에서 쓸 수 있나요?"),
    ("points.md#3", "생일 혜택 있어요?", "생일이 있는 달에 할인 쿠폰이 있나요?"),
]

with psycopg.connect(DSN) as conn:
    register_vector(conn)

    def phrasing():
        for gold, customer, manual in PAIRS:
            source, no = gold.split("#")
            for label, question in (("고객 말투", customer), ("매뉴얼 말투", manual)):
                q = Vector(ollama.embed(model=EMBED_MODEL, input=question).embeddings[0])
                dist = conn.execute("SELECT embedding <=> %s FROM chunks WHERE source = %s AND no = %s",
                                    (q, source, int(no))).fetchone()[0]
                top = search(conn, question)[0]
                print(f"{label} | {question} | 정답까지 {dist:.3f} | 1등 {top[0]}#{top[1]}")
    save("151-04", capture(phrasing))

    # 151-05: 심판이 판정 이유로 적은 글 (시험하려고 직접 쓴 두 답)
    # eval_answer.py는 불러오면 평가를 바로 돌려서, 판정 함수 부분만 떼어 실행해요(같은 코드).
    code = (HERE.parent / "src" / "eval_answer.py").read_text(encoding="utf-8")
    ns = {}
    exec(code[:code.index("none_total = ")], ns)
    judge = ns["judge"]

    def reasons():
        for question, reply in [
            ("아침 몇 시에 열어요?", "아침 10시에 열어요. 주말과 공휴일에는 오전 10시부터 오후 8시까지 운영돼요."),
            ("이번 달 첫 월요일에 가도 돼요?", "아니요, 매달 첫째 월요일은 정기 휴무이에요. sources: ['hours.md#3']"),
        ]:
            verdict = judge(search(conn, question), reply)
            print("질문:", question)
            print("판정:", verdict.label)
            print("이유:", verdict.reason)
            print()
    save("151-05", capture(reasons))
