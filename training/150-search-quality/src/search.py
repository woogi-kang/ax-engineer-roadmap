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


if __name__ == "__main__":
    questions = [
        "와이파이 비밀번호는 어디서 봐요?",
        "생일인 달에 할인이 있나요?",
        "애기 데리고 가도 되나요?",
    ]
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        for question in questions:
            print("질문:", question)
            for source, no, content, distance in search(conn, question):
                first_line = content.splitlines()[0][:30]
                print(f"  {distance:.3f}  {source} {no}번  {first_line}")
            print()
