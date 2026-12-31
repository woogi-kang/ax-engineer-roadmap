import sys
from datetime import date

from pgvector import Vector

from common import EMBED_MODEL, connect, embed, today_kst
from users import SCOPES, get_user


def search(conn, question, user, today, k=3, model=EMBED_MODEL) -> list[tuple]:
    """이 사용자가 오늘 볼 수 있는 조각 가운데 질문과 가까운 k개를 가져와요."""
    values = {
        "q": Vector(embed([question], model)[0]),
        "model": model,
        "scopes": SCOPES[user["role"]],
        "today": today,
        "k": k * 3,  # 내용이 같은 조각을 빼고도 k개가 남도록 넉넉히
    }
    rows = conn.execute(
        """
        SELECT doc, no, content, hash, embedding <=> %(q)s AS distance
        FROM help_chunks
        WHERE model = %(model)s
          AND scope = ANY(%(scopes)s)
          AND starts_on <= %(today)s
          AND (ends_on IS NULL OR ends_on >= %(today)s)
        ORDER BY distance
        LIMIT %(k)s
        """,
        values,
    ).fetchall()
    first = {}
    for row in rows:
        first.setdefault(row[3], row)  # 해시가 같으면 앞의 것만 남겨요
    return list(first.values())[:k]


if __name__ == "__main__":
    name, question = sys.argv[1:3]
    today = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else today_kst()
    with connect() as conn:
        for doc, no, content, _, distance in search(conn, question, get_user(name), today):
            print(f"{distance:.3f}  {doc}#{no}  {content[:34]}")
