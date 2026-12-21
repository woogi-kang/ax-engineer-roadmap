import ollama
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

from chunks import all_chunks

DSN = "postgresql://postgres:cafe1234@localhost:5432/postgres"
EMBED_MODEL = "qwen3-embedding:0.6b"

chunks = all_chunks()
response = ollama.embed(model=EMBED_MODEL, input=[c["content"] for c in chunks])
vectors = response.embeddings
print("조각 수:", len(chunks), "/ 벡터 길이:", len(vectors[0]))

with psycopg.connect(DSN) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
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
    for i, chunk in enumerate(chunks):
        conn.execute(
            "INSERT INTO chunks (source, title, no, content, embedding) VALUES (%s, %s, %s, %s, %s)",
            (chunk["source"], chunk["title"], chunk["no"], chunk["content"], Vector(vectors[i])),
        )
    count = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    print("저장한 줄:", count)
