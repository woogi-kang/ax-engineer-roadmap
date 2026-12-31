"""테이블에 없는 사진 파일을 지워요. 방금 만든 파일은 올리는 중일 수 있어서 남겨요.

쓰기: uv run sweep.py        만든 지 60분이 넘은 것만
      uv run sweep.py 0      연습할 때, 바로
"""

import sys
import time

from db import connect, pool
from photos import BOX, INBOX

minutes = int(sys.argv[1]) if len(sys.argv) > 1 else 60
old = time.time() - minutes * 60
files = [path for box in (BOX, INBOX) for path in box.glob("*.webp")]
files = [path for path in files if path.stat().st_mtime < old]
with pool, connect() as conn:
    names = {row["name"] for row in conn.execute("SELECT name FROM photos")}
left = [path for path in files if path.name not in names]
for path in left:
    path.unlink()
print(f"사진 파일 {len(files)}개 가운데 테이블에 없는 {len(left)}개를 지웠어요")
