import psycopg

from chunks import SPLIT, all_chunks

DSN = "postgresql://postgres:cafe1234@localhost:5432/manual_bot"

chunks = all_chunks(SPLIT)
print("조각 수:", len(chunks))

with psycopg.connect(DSN) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    # 다시 돌려도 줄이 겹치지 않게 지우고 새로 만들어요
    conn.execute("DROP TABLE IF EXISTS chunks")
    # 2단계: README의 표대로 chunks 표를 만들어요

    for chunk in chunks:
        # 2단계: 조각 하나를 한 줄로 넣어요. embedding은 비워 둬요
        pass

    count = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    empty = conn.execute("SELECT count(*) FROM chunks WHERE embedding IS NULL").fetchone()[0]
    print("저장한 줄:", count)
    print("벡터가 빈 줄:", empty)
