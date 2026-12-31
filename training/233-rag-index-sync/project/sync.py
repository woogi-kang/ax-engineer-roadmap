import sys
import time

from pgvector import Vector

from common import EMBED_MODEL, connect, embed
from plan import make_plan, read_index, show
from source import read_docs

LOCK = 233  # 이 동기화에만 쓰는 번호
SAVE = """
INSERT INTO help_chunks (doc, no, title, scope, starts_on, ends_on, content, hash, model, embedding)
VALUES (%(doc)s, %(no)s, %(title)s, %(scope)s, %(starts_on)s, %(ends_on)s, %(content)s, %(hash)s, %(model)s, %(embedding)s)
ON CONFLICT (model, doc, no) DO UPDATE SET
    title = EXCLUDED.title, scope = EXCLUDED.scope, starts_on = EXCLUDED.starts_on, ends_on = EXCLUDED.ends_on,
    content = EXCLUDED.content, hash = EXCLUDED.hash, embedding = EXCLUDED.embedding
"""


def get_vectors(conn, chunks: list[dict], model: str) -> tuple[dict, int]:
    """내용이 같은 벡터가 색인에 있으면 다시 쓰고, 없는 내용만 임베딩해요."""
    texts = {c["hash"]: c["content"] for c in chunks}
    rows = conn.execute(
        "SELECT hash, embedding FROM help_chunks WHERE model = %s AND hash = ANY(%s)", (model, list(texts))
    ).fetchall()
    vectors = dict(rows)
    missing = [h for h in texts if h not in vectors]
    made = embed([texts[h] for h in missing], model)
    vectors.update((h, Vector(v)) for h, v in zip(missing, made))
    return vectors, len(missing)


def sync(conn, model: str, force: bool = False) -> str:
    source, index = read_docs(), read_index(conn, model)
    plan = make_plan(source, index)
    gone = plan["지워진 것"]
    if len(gone) > len(index) / 2 and not force:
        raise SystemExit(f"조각 {len(index)}개 중 {len(gone)}개가 지워질 뻔해서 멈췄어요. 원본 폴더를 확인해 주세요.")
    chunks = [source[key] for key in plan["새것"] + plan["바뀐 것"]]
    vectors, count = get_vectors(conn, chunks, model)  # 오래 걸리는 임베딩을 먼저 끝내요
    summary = f"{show(plan)} / 임베딩 {count}개"
    with conn.transaction():
        for doc, no in gone:
            conn.execute("DELETE FROM help_chunks WHERE model = %s AND doc = %s AND no = %s", (model, doc, no))
        for c in chunks:
            conn.execute(SAVE, c | {"model": model, "embedding": vectors[c["hash"]]})
        conn.execute("INSERT INTO help_syncs (model, summary) VALUES (%s, %s)", (model, summary))
    return summary


def main() -> None:
    names = [a for a in sys.argv[1:] if a != "--force"]
    with connect() as conn:
        if not conn.execute("SELECT pg_try_advisory_lock(%s)", (LOCK,)).fetchone()[0]:
            print("다른 동기화가 실행 중이라 이번에는 건너뛰어요")
            return
        begin = time.perf_counter()
        summary = sync(conn, names[0] if names else EMBED_MODEL, force="--force" in sys.argv)
        print(f"{summary} ({time.perf_counter() - begin:.2f}초)")


if __name__ == "__main__":
    main()
