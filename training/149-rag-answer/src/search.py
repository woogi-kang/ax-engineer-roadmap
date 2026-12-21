import ollama
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

DSN = "postgresql://postgres:cafe1234@localhost:5432/postgres"
EMBED_MODEL = "qwen3-embedding:0.6b"


def search(conn, question: str, k: int = 3) -> list[tuple]:
    """질문을 벡터로 바꿔, 코사인 거리가 가까운 조각 k개를 가져와요."""
    q = ollama.embed(model=EMBED_MODEL, input=question).embeddings[0]
    return conn.execute(
        """
        SELECT source, no, content, embedding <=> %s AS distance
        FROM chunks
        ORDER BY distance
        LIMIT %s
        """,
        (Vector(q), k),
    ).fetchall()
