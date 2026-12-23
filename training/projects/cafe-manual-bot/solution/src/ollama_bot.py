import ollama
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

from eval_bot import evaluate
from rag import Answer
from search import DSN, all_rows, keyword_search, rrf

EMBED_MODEL = "qwen3-embedding:0.6b"
MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def fill_vectors(conn) -> None:
    """저장해 둔 조각을 벡터로 바꿔 비워 둔 embedding 칸을 채워요."""
    rows = all_rows(conn)
    vectors = ollama.embed(model=EMBED_MODEL, input=[row[3] for row in rows]).embeddings
    for i, row in enumerate(rows):
        conn.execute("UPDATE chunks SET embedding = %s WHERE id = %s", (Vector(vectors[i]), row[0]))


def vector_search(conn, question: str, k: int = 3) -> list[tuple]:
    """뜻으로 찾기. 질문 벡터와 코사인 거리가 가까운 조각부터 k개를 가져와요."""
    q = Vector(ollama.embed(model=EMBED_MODEL, input=question).embeddings[0])
    sql = "SELECT id, source, no, content FROM chunks ORDER BY embedding <=> %s LIMIT %s"
    return conn.execute(sql, (q, k)).fetchall()


def mix_search(conn, question: str, k: int = 3) -> list[tuple]:
    """섞어 찾기. 뜻으로 찾은 5개와 글자로 찾은 5개를 순위로 섞어요."""
    return rrf(vector_search(conn, question, 5), keyword_search(conn, question, 5))[:k]


def ollama_chat(prompt: str) -> str:
    """fake_chat() 자리에 넣는 진짜 모델이에요. 프롬프트를 받아 JSON 글자를 돌려줘요."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format=Answer.model_json_schema(),
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content


if __name__ == "__main__":
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        fill_vectors(conn)
        filled = conn.execute("SELECT count(*) FROM chunks WHERE embedding IS NOT NULL").fetchone()[0]
        print("벡터를 채운 줄:", filled)
        print()
        evaluate(conn, "뜻으로 찾기", vector_search, ollama_chat)
        evaluate(conn, "섞어 찾기", mix_search, ollama_chat)
