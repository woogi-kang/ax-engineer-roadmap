import ollama
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

DSN = "postgresql://postgres:shop1234@localhost:5432/postgres"
EMBED_MODEL = "qwen3-embedding:0.6b"

q = Vector(ollama.embed(model=EMBED_MODEL, input="송장 번호").embeddings[0])

with psycopg.connect(DSN) as conn:
    register_vector(conn)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops)"
    )
    # 18행은 모두 읽는 비용이 더 적어서, 연습할 때만 Seq Scan을 꺼요.
    conn.execute("SET enable_seqscan = off")
    for op in ["<=>", "<->"]:
        print(f"== {op} 로 찾을 때 ==")
        rows = conn.execute(f"EXPLAIN SELECT id FROM chunks ORDER BY embedding {op} %s LIMIT 3", (q,)).fetchall()
        for (line,) in rows:
            # 질문 벡터의 숫자 1,024개가 모두 나와서 한 줄에 100글자까지만 출력해요.
            print(line[:100] + " …" if len(line) > 100 else line)
        print()
