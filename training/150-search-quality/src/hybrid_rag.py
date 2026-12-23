import ollama
import psycopg
from pgvector.psycopg import register_vector

from hybrid import DSN, MODEL, keyword_search, rerank, rrf, vector_search
from rag import NOT_FOUND, Answer, build_prompt, check
from search import search


def find(conn, question: str) -> list[tuple]:
    """섞어 찾은 후보 5개를 다시 골라, build_prompt()가 읽는 칸 순서로 돌려줘요."""
    candidates = rrf(vector_search(conn, question), keyword_search(conn, question))[:5]
    ranked = rerank(question, candidates)
    # row는 (id, source, no, content)예요. id를 빼고, 거리 자리는 None으로 채워요
    return [(row[1], row[2], row[3], None) for score, row in ranked if score > 0]


def answer(question: str, rows: list[tuple]) -> tuple[Answer, list[str]]:
    if not rows:
        return Answer(answer=NOT_FOUND, sources=[]), []
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": build_prompt(question, rows)}],
        format=Answer.model_json_schema(),
        options={"temperature": 0, "seed": 7, "num_predict": 500},
    )
    if response.done_reason == "length":  # 같은 글자를 되풀이하면 500토큰에서 잘려요
        return Answer(answer=NOT_FOUND, sources=[]), ["답이 끝나지 않아 500토큰에서 잘랐어요"]
    result = Answer.model_validate_json(response.message.content)
    return result, check(result, names(rows))


def names(rows: list[tuple]) -> list[str]:
    return [f"{source}#{no}" for source, no, content, distance in rows]


if __name__ == "__main__":
    questions = ["10분", "애기 데리고 가도 되나요?", "아이스크림 팔아요?"]
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        for question in questions:
            rows = find(conn, question)
            result, problems = answer(question, rows)
            print("질문:", question)
            print("  5강에서 넘긴 조각:", ", ".join(names(search(conn, question))))
            print("  고친 뒤 넘긴 조각:", ", ".join(names(rows)) or "(없음)")
            print("답:", result.answer)
            print("출처:", ", ".join(result.sources) or "(없음)")
            for problem in problems:
                print("  [확인 필요]", problem)
            print()
