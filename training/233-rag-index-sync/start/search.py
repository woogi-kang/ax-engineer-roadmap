import sys
from datetime import date

from pgvector import Vector

from common import EMBED_MODEL, connect, embed, today_kst
from users import get_user


def search(conn, question, user, today, k=3, model=EMBED_MODEL) -> list[tuple]:
    """질문과 가까운 조각 k개를 가져와요. user와 today는 아직 쓰지 않아요."""
    values = {"q": Vector(embed([question], model)[0]), "k": k}
    return conn.execute(
        """
        SELECT doc, no, content, hash, embedding <=> %(q)s AS distance
        FROM help_chunks
        ORDER BY distance
        LIMIT %(k)s
        """,
        values,
    ).fetchall()


if __name__ == "__main__":
    name, question = sys.argv[1:3]
    today = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else today_kst()
    with connect() as conn:
        for doc, no, content, _, distance in search(conn, question, get_user(name), today):
            print(f"{distance:.3f}  {doc}#{no}  {content[:34]}")
