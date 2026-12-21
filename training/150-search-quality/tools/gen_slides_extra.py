"""150강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.

4강의 pgvector 컨테이너(vdb)를 켜고, 이 폴더에서 실행해요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_slides_extra.py
    uv run ... tools/gen_slides_extra.py 150-09 150-10   # 몇 개만 다시 받을 때

결과는 tools/out/150-05.txt ~ 150-11.txt에 저장돼요(150-08은 비워 뒀어요).
150-10은 pg_trgm을 켜지 않은 임시 데이터베이스 tmp150_notrgm을 만들어 받고, 끝나면 그 데이터베이스만 지워요.
"""

import io
import subprocess
import sys
import traceback
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import ollama  # noqa: E402
import psycopg  # noqa: E402
from pgvector import Vector  # noqa: E402
from pgvector.psycopg import register_vector  # noqa: E402

from hybrid import DSN, EMBED_MODEL, keyword_search, rerank, rrf, vector_search  # noqa: E402

OUT = HERE / "out"
ONLY = sys.argv[1:]


def want(case_id):
    return not ONLY or case_id in ONLY


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def capture(fn):
    buf = io.StringIO()
    with redirect_stdout(buf):
        fn()
    return buf.getvalue()


def psql(sql, db="postgres"):
    done = subprocess.run(["docker", "exec", "-i", "vdb", "psql", "-U", "postgres", "-d", db], input=sql,
                          capture_output=True, text=True)
    return (done.stdout + done.stderr).strip("\n").rstrip()


# 150-05: 글자 세 개 묶음 보기와 '라스트 오더'의 글자 점수
if want("150-05"):
    save("150-05", psql("SELECT show_trgm('스콘');\n"
                        "SELECT source, no, round(word_similarity('라스트 오더', content)::numeric, 2) AS score\n"
                        "FROM chunks ORDER BY score DESC LIMIT 3;"))

with psycopg.connect(DSN) as conn:
    register_vector(conn)

    # 150-06: '10분'의 두 검색 순위와 RRF 점수
    def rrf_detail():
        question = "10분"
        by_vector = vector_search(conn, question)
        by_keyword = keyword_search(conn, question)
        print("뜻으로:", ", ".join(f"{r[1]}#{r[2]}" for r in by_vector))
        print("글자로:", ", ".join(f"{r[1]}#{r[2]}" for r in by_keyword))
        scores = {}
        for results in (by_vector, by_keyword):
            for rank, row in enumerate(results, start=1):
                scores[f"{row[1]}#{row[2]}"] = scores.get(f"{row[1]}#{row[2]}", 0) + 1 / (60 + rank)
        for row in rrf(by_vector, by_keyword)[:3]:
            print(f"{row[1]}#{row[2]}  {scores[f'{row[1]}#{row[2]}']:.5f}")
    if want("150-06"):
        save("150-06", capture(rrf_detail))

    # 150-07: 거리와 글자 점수는 단위가 달라요 ('10분'의 두 1등)
    if want("150-07"):
        q = Vector(ollama.embed(model=EMBED_MODEL, input="10분").embeddings[0])
        rows = conn.execute(
            """SELECT source, no, round((embedding <=> %s)::numeric, 3) AS distance,
                      round(word_similarity('10분', content)::numeric, 2) AS similarity
               FROM chunks WHERE (source, no) IN (('groups.md', 1), ('refund.md', 1))
               ORDER BY source""",
            (q,),
        ).fetchall()
        save("150-07", "\n".join(f"{s}#{n}  거리 {dist}  글자 점수 {sim}" for s, n, dist, sim in rows))

    # 150-09: source 이름을 틀리게 주면 ('allergy.md' 대신 'allergy')
    def narrow():
        found = vector_search(conn, "케이크 괜찮을까요?", k=3, source="allergy")
        print("찾은 조각 수:", len(found))
    if want("150-09"):
        save("150-09", capture(narrow))

# 150-10: pg_trgm을 켜지 않은 데이터베이스에서 keyword_search()
if want("150-10"):
    psql("DROP DATABASE IF EXISTS tmp150_notrgm;\nCREATE DATABASE tmp150_notrgm;")
    psql("CREATE TABLE chunks (id bigserial PRIMARY KEY, source text, no int, content text);", db="tmp150_notrgm")
    try:
        with psycopg.connect(DSN.rsplit("/", 1)[0] + "/tmp150_notrgm") as conn:
            keyword_search(conn, "스콘")
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        save("150-10", "\n".join(tb[next(i for i, l in enumerate(tb) if l.startswith("psycopg.")):]))
    finally:
        psql("DROP DATABASE IF EXISTS tmp150_notrgm;")

# 150-11: 저장된 source 이름 확인
if want("150-11"):
    save("150-11", psql("SELECT DISTINCT source FROM chunks ORDER BY source;"))
