from datetime import datetime, timezone

from common import EMBED_MODEL, connect
from plan import make_plan, read_index
from source import DOCS, read_docs

with connect() as conn:
    plan = make_plan(read_docs(), read_index(conn, EMBED_MODEL))
    last = conn.execute("SELECT max(finished_at) FROM help_syncs WHERE model = %s", (EMBED_MODEL,)).fetchone()[0]

now = datetime.now(timezone.utc)
print("원본에 없는 조각:", len(plan["지워진 것"]))
print("색인에 없거나 옛 내용인 조각:", len(plan["새것"]) + len(plan["바뀐 것"]))

late = {doc for name in ("새것", "바뀐 것") for doc, no in plan[name]}
for doc in sorted(late):
    saved = datetime.fromtimestamp((DOCS / doc).stat().st_mtime, timezone.utc)
    print(f"  {doc}: 고친 지 {(now - saved).total_seconds() / 60:.0f}분 지났어요")
print("마지막 동기화:", f"{(now - last).total_seconds() / 60:.0f}분 전" if last else "기록이 없어요")

if plan["지워진 것"] or late:
    raise SystemExit("색인이 원본과 달라요")
