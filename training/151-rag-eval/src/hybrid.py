from typing import Literal

import ollama
from pgvector import Vector
from pydantic import BaseModel

DSN = "postgresql://postgres:cafe1234@localhost:5432/postgres"
MODEL = "qwen3:4b-instruct-2507-q4_K_M"
EMBED_MODEL = "qwen3-embedding:0.6b"


def vector_search(conn, question: str, k: int = 5, source: str = "") -> list[tuple]:
    """뜻으로 찾기. source를 주면 그 파일의 조각 안에서만 찾아요."""
    q = Vector(ollama.embed(model=EMBED_MODEL, input=question).embeddings[0])
    if source:
        sql = """SELECT id, source, no, content FROM chunks
                 WHERE source = %s
                 ORDER BY embedding <=> %s LIMIT %s"""
        return conn.execute(sql, (source, q, k)).fetchall()
    sql = "SELECT id, source, no, content FROM chunks ORDER BY embedding <=> %s LIMIT %s"
    return conn.execute(sql, (q, k)).fetchall()


def keyword_search(conn, question: str, k: int = 5) -> list[tuple]:
    """글자로 찾기. 질문 글자가 조각 안에 얼마나 비슷하게 들어 있는지(0~1)로 줄 세워요."""
    sql = """SELECT id, source, no, content FROM chunks
             WHERE word_similarity(%s, content) > 0.3
             ORDER BY word_similarity(%s, content) DESC LIMIT %s"""
    return conn.execute(sql, (question, question, k)).fetchall()


def rrf(*result_lists: list[tuple], k: int = 60) -> list[tuple]:
    """두 검색 결과를 순위로 섞어요. 어느 쪽에서든 앞에 있을수록 점수가 커요."""
    scores = {}
    rows = {}
    for results in result_lists:
        for rank, row in enumerate(results, start=1):
            chunk_id = row[0]
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)
            rows[chunk_id] = row
    order = sorted(scores, key=lambda chunk_id: scores[chunk_id], reverse=True)
    return [rows[chunk_id] for chunk_id in order]


class Relevance(BaseModel):
    score: Literal[0, 1, 2, 3]


def rerank(question: str, rows: list[tuple], keep: int = 3) -> list[tuple[int, tuple]]:
    """후보 조각마다 모델에게 0~3점을 받아, 점수가 높은 순서로 keep개를 남겨요."""
    scored = []
    for row in rows:
        prompt = f"""[지시]
손님 질문에 답하는 데 아래 자료가 얼마나 쓸모 있는지 0~3점으로 매겨요.
3: 이 자료만으로 답할 수 있어요. 2: 답의 일부가 있어요. 1: 주제만 비슷해요. 0: 상관없어요.

[질문]
{question}

[자료]
<doc>
{row[3]}
</doc>"""
        response = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            format=Relevance.model_json_schema(),
            options={"temperature": 0, "seed": 7},
        )
        score = Relevance.model_validate_json(response.message.content).score
        scored.append((score, row))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:keep]
