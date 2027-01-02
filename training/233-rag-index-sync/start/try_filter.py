"""조각이 5,000개인 연습 테이블에서 HNSW 인덱스와 WHERE를 함께 쓸 때 몇 개가 나오는지 봐요.
벡터는 아무 숫자로 만들었어요. 100개 중 하나만 관리자용이에요."""

import random

from pgvector import Vector

from common import connect

random.seed(7)


def make_vector() -> Vector:
    return Vector([random.gauss(0, 1) for _ in range(128)])


FIND = "SELECT id FROM filter_lab WHERE scope = '관리자' ORDER BY embedding <=> %s LIMIT 10"

with connect() as conn:
    conn.execute("CREATE TEMP TABLE filter_lab (id int, scope text, embedding vector(128))")
    with conn.cursor().copy("COPY filter_lab FROM STDIN (FORMAT BINARY)") as copy:
        copy.set_types(["int4", "text", "vector"])
        for i in range(5000):
            copy.write_row((i, "관리자" if i % 100 == 0 else "고객", make_vector()))
    conn.execute("CREATE INDEX ON filter_lab USING hnsw (embedding vector_cosine_ops)")
    conn.execute("ANALYZE filter_lab")
    question = make_vector()
    conn.execute("SET enable_seqscan = off")  # 데이터가 적어도 인덱스를 쓰게 해요
    print("관리자용 조각:", conn.execute("SELECT count(*) FROM filter_lab WHERE scope = '관리자'").fetchone()[0])
    for mode in ("off", "strict_order"):
        conn.execute(f"SET hnsw.iterative_scan = {mode}")
        print(f"hnsw.iterative_scan = {mode}: {len(conn.execute(FIND, (question,)).fetchall())}개")
    plan = conn.execute("EXPLAIN " + FIND, (question,)).fetchall()
    print("인덱스 사용:", any("Index Scan" in line for (line,) in plan))
