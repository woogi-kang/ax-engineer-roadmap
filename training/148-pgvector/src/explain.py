import ollama
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

DSN = "postgresql://postgres:cafe1234@localhost:5432/postgres"
EMBED_MODEL = "qwen3-embedding:0.6b"

q = Vector(ollama.embed(model=EMBED_MODEL, input="와이파이 비밀번호").embeddings[0])

with psycopg.connect(DSN) as conn:
    register_vector(conn)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops)"
    )
    # 줄이 18개뿐이면 인덱스보다 다 훑는 쪽이 빨라서, 연습할 때만 훑기를 꺼요.
    conn.execute("SET enable_seqscan = off")
    for op in ["<=>", "<->"]:
        print(f"== {op} 로 찾을 때 ==")
        rows = conn.execute(f"EXPLAIN SELECT id FROM chunks ORDER BY embedding {op} %s LIMIT 3", (q,)).fetchall()
        for (line,) in rows:
            # 질문 벡터 숫자 1,024개가 줄에 그대로 찍혀서 앞부분만 보여 줘요.
            print(line[:100] + " …" if len(line) > 100 else line)
        print()
