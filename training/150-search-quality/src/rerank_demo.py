import psycopg
from pgvector.psycopg import register_vector

from hybrid import DSN, keyword_search, rerank, rrf, vector_search

questions = ["10분", "견과류 알레르기 있어요", "애기 데리고 가도 되나요?"]

with psycopg.connect(DSN) as conn:
    register_vector(conn)
    for question in questions:
        candidates = rrf(vector_search(conn, question), keyword_search(conn, question))[:5]
        print("질문:", question)
        print("  섞은 후보 5개:", ", ".join(f"{row[1]}#{row[2]}" for row in candidates))
        for score, row in rerank(question, candidates):
            print(f"  {score}점  {row[1]}#{row[2]}  {row[3][:30]}")
        print()
