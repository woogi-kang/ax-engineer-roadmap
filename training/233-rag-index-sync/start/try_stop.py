"""refund.md를 지우고 다시 넣다가, 두 조각만 넣은 순간에 프로그램이 꺼진 상황을 만들어요.
uv run try_stop.py each      문장마다 저장하기
uv run try_stop.py together  트랜잭션으로 묶기"""

import os
import sys
from contextlib import nullcontext

from common import EMBED_MODEL, connect

COLUMNS = "doc, no, title, scope, starts_on, ends_on, content, hash, model, embedding"
INSERT = f"INSERT INTO help_chunks ({COLUMNS}) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"

conn = connect()
with conn.transaction() if sys.argv[1] == "together" else nullcontext():
    rows = conn.execute(
        f"DELETE FROM help_chunks WHERE doc = 'refund.md' AND model = %s RETURNING {COLUMNS}", (EMBED_MODEL,)
    ).fetchall()
    print(f"refund.md 조각 {len(rows)}개를 지웠어요")
    for count, row in enumerate(sorted(rows, key=lambda row: row[1]), start=1):
        conn.execute(INSERT, row)
        if count == 2:
            print("2개를 넣은 순간 프로그램이 꺼졌어요", flush=True)
            os._exit(1)  # 정리하는 코드를 실행하지 않고 바로 끝내요
