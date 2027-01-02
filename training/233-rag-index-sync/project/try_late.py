"""고객이 볼 수 있는 조각을 찾기 전에 거를 때와 찾은 뒤에 거를 때를 비교해요."""

from pgvector import Vector

from common import EMBED_MODEL, connect, embed

QUESTIONS = ["반품을 자주 하면 어떻게 되나요?", "배송이 늦어졌는데 보상해 주나요?", "산 물건 며칠 안에 반품할 수 있어요?"]
LATE = """
SELECT count(*) FROM (
    SELECT scope FROM help_chunks WHERE model = %s ORDER BY embedding <=> %s LIMIT 3
) AS found WHERE scope = '고객'
"""
EARLY = """
SELECT count(*) FROM (
    SELECT scope FROM help_chunks WHERE model = %s AND scope = '고객' ORDER BY embedding <=> %s LIMIT 3
) AS found
"""

with connect() as conn:
    print("찾은 뒤 거르기 | WHERE에서 거르기 | 질문")
    for question in QUESTIONS:
        vector = Vector(embed([question])[0])
        late, early = (conn.execute(sql, (EMBED_MODEL, vector)).fetchone()[0] for sql in (LATE, EARLY))
        print(f"{late}개 | {early}개 | {question}")
