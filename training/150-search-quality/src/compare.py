import psycopg
from pgvector.psycopg import register_vector

from hybrid import DSN, keyword_search, rrf, vector_search


def name(row) -> str:
    return f"{row[1]}#{row[2]}" if row else "(없음)"


questions = ["스콘", "2만 원", "테라스", "10분", "라스트 오더", "영수증 없어도 환불"]

with psycopg.connect(DSN) as conn:
    register_vector(conn)
    print("질문 | 뜻으로 1등 | 글자로 1등 | 섞어서 1~3등")
    for question in questions:
        by_vector = vector_search(conn, question)
        by_keyword = keyword_search(conn, question)
        mixed = rrf(by_vector, by_keyword)
        top_keyword = by_keyword[0] if by_keyword else None
        top3 = ", ".join(name(row) for row in mixed[:3])
        print(f"{question} | {name(by_vector[0])} | {name(top_keyword)} | {top3}")
