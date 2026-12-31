import time
from pathlib import Path

from pgvector import Vector

from common import EMBED_MODEL, connect, embed
from source import read_docs

INSERT = """
INSERT INTO help_chunks (doc, no, title, scope, starts_on, ends_on, content, hash, model, embedding)
VALUES (%(doc)s, %(no)s, %(title)s, %(scope)s, %(starts_on)s, %(ends_on)s, %(content)s, %(hash)s, %(model)s, %(embedding)s)
"""

with connect() as conn:
    conn.execute(Path("tables.sql").read_text(encoding="utf-8"))
    chunks = list(read_docs().values())
    begin = time.perf_counter()
    vectors = embed([c["content"] for c in chunks])
    seconds = time.perf_counter() - begin
    with conn.transaction():
        conn.execute("DELETE FROM help_chunks")
        for chunk, vector in zip(chunks, vectors):
            conn.execute(INSERT, chunk | {"model": EMBED_MODEL, "embedding": Vector(vector)})
    print(f"문서 {len({c['doc'] for c in chunks})}개, 조각 {len(chunks)}개를 모두 임베딩했어요 ({seconds:.2f}초)")
