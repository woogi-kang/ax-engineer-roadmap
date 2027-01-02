"""149강 슬라이드에만 쓰는 실제 출력을 받아요. README의 출력은 gen_responses.py가 받아요.

4강의 pgvector 컨테이너(vdb)를 켜고, 이 폴더에서 실행해요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_slides_extra.py

결과는 tools/out/149-04.txt ~ 149-09.txt에 저장돼요. 슬라이드에 보이는 코드를 그대로 실행해요.
"""

import io
import sys
import traceback
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import ollama  # noqa: E402
import psycopg  # noqa: E402
from pgvector.psycopg import register_vector  # noqa: E402

from rag import MODEL, Answer, build_prompt  # noqa: E402
from search import DSN, search  # noqa: E402

OUT = HERE / "out"


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def capture(fn):
    buf = io.StringIO()
    with redirect_stdout(buf):
        fn()
    return buf.getvalue()


with psycopg.connect(DSN) as conn:
    register_vector(conn)

    # 149-04: search()가 찾은 조각 3개와 거리 (송장 번호, 선물 포장)
    def peek():
        for question in ["송장 번호는 어디서 봐요?", "선물 포장도 해 주나요?"]:
            print("질문:", question)
            rows = search(conn, question)
            for source, no, content, distance in rows:
                print(f"  {source}#{no}  {distance:.3f}  {content[:22]}")
            print()
    save("149-04", capture(peek))

    question = "송장 번호는 어디서 봐요?"
    rows = search(conn, question)

    # 149-05: build_prompt()로 만든 프롬프트
    save("149-05", build_prompt(question, rows))

    # 149-06: format에 스키마를 넘겨서 받은 JSON 문자열과, 거기서 꺼낸 값
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": build_prompt(question, rows)}],
        format=Answer.model_json_schema(),
        options={"temperature": 0, "seed": 7},
    )
    raw = response.message.content
    result = Answer.model_validate_json(raw)
    save("149-06", "\n".join([repr(raw), repr(result.answer), repr(result.sources)]))

    # 149-07: <doc>에 id를 붙이지 않고 같은 질문 두 개를 보냈을 때의 sources
    def no_id():
        for q in ["송장 번호는 어디서 봐요?", "생일인 달에 할인이 있나요?"]:
            rs = search(conn, q)
            prompt = build_prompt(q, rs)
            for source, no, content, distance in rs:
                prompt = prompt.replace(f'<doc id="{source}#{no}">', "<doc>")
            r = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}],
                            format=Answer.model_json_schema(), options={"temperature": 0, "seed": 7})
            res = Answer.model_validate_json(r.message.content)
            print("질문:", q)
            print("답:", res.answer)
            print("출처:", ", ".join(res.sources) or "(없음)")
            print()
    save("149-07", capture(no_id))

# 149-08: chunks 테이블이 없는 데이터베이스에서 search()를 호출하면 (빈 스키마를 search_path로 지정해 재현)
try:
    with psycopg.connect(DSN, options="-c search_path=no_such_schema") as conn:
        register_vector(conn)
        search(conn, "선물 포장도 해 주나요?")
except Exception:
    save("149-08", traceback.format_exc().strip().splitlines()[-1])

# 149-09: 답이 정해 둔 문장과 같은지 코드로 비교하기 (149-01, 149-02에서 받은 선물 포장 답)
from rag import NOT_FOUND  # noqa: E402

lines = []
for reply in ["매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요.", "죄송합니다, 선물 포장에 대한 정보가 자료에 없어요."]:
    lines.append(f">>> {reply!r} == NOT_FOUND")
    lines.append(repr(reply == NOT_FOUND))
save("149-09", "\n".join(lines))
