import psycopg

from chunks import SPLIT, all_chunks

DSN = "postgresql://postgres:cafe1234@localhost:5432/manual_bot"

chunks = all_chunks(SPLIT)
print("조각 수:", len(chunks))

with psycopg.connect(DSN) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    # 7단계에서 더했어요. word_similarity()가 여기 들어 있어요
    conn.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    # 다시 돌려도 줄이 겹치지 않게 지우고 새로 만들어요
    conn.execute("DROP TABLE IF EXISTS chunks")
    conn.execute("""
        CREATE TABLE chunks (
            id        bigserial PRIMARY KEY,
            source    text,
            title     text,
            no        int,
            content   text,
            embedding vector(1024)
        )
    """)
    for chunk in chunks:
        conn.execute(
            "INSERT INTO chunks (source, title, no, content) VALUES (%s, %s, %s, %s)",
            (chunk["source"], chunk["title"], chunk["no"], chunk["content"]),
        )
    count = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    empty = conn.execute("SELECT count(*) FROM chunks WHERE embedding IS NULL").fetchone()[0]
    print("저장한 줄:", count)
    print("벡터가 빈 줄:", empty)
