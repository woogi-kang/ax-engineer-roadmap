import psycopg
from pgvector.psycopg import register_vector

from hybrid import DSN, vector_search

question = "케이크 괜찮을까요?"

with psycopg.connect(DSN) as conn:
    register_vector(conn)
    print("== 거르지 않고 ==")
    for chunk_id, source, no, content in vector_search(conn, question, k=3):
        print(f"{source}#{no}  {content[:30]}")
    print()
    print("== 알레르기 안내에서만 (WHERE source = 'allergy.md') ==")
    for chunk_id, source, no, content in vector_search(conn, question, k=3, source="allergy.md"):
        print(f"{source}#{no}  {content[:30]}")
