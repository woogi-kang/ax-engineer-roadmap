import psycopg
from pgvector.psycopg import register_vector

from eval_set import EVAL_SET
from hybrid import DSN, keyword_search, rrf, vector_search


def name(row) -> str:
    return f"{row[1]}#{row[2]}"


def evaluate(conn, label: str, find) -> None:
    """정답 조각이 있는 질문만 골라, 1등에 들었는지 3등 안에 들었는지 세요."""
    hit1 = 0
    hit3 = 0
    total = 0
    misses = []
    for question, gold in EVAL_SET:
        if not gold:
            continue
        total += 1
        found = [name(row) for row in find(conn, question)[:3]]
        if found[0] == gold:
            hit1 += 1
        if gold in found:
            hit3 += 1
        if found[0] != gold:
            misses.append(f"  1등이 아님: {question} → 정답 {gold}, 찾은 것 {', '.join(found)}")
    print(f"== {label} ==")
    print(f"1등이 정답 {hit1}/{total}, 3등 안에 정답 {hit3}/{total}")
    for line in misses:
        print(line)
    print()


def by_vector(conn, question):
    return vector_search(conn, question)


def by_mix(conn, question):
    return rrf(vector_search(conn, question), keyword_search(conn, question))


with psycopg.connect(DSN) as conn:
    register_vector(conn)
    evaluate(conn, "뜻으로 찾기", by_vector)
    evaluate(conn, "섞어 찾기", by_mix)
