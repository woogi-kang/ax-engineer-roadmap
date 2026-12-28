"""방문 횟수를 메모리와 파일에 세는 서버예요. 여러 대로 늘리거나 껐다 켜면 어떻게 되는지 봐요."""
import os
from pathlib import Path

from fastapi import FastAPI

app = FastAPI()
count = 0
BOX = Path("/tmp/visits.txt")


@app.get("/")
def visit():
    global count
    count += 1
    saved = int(BOX.read_text()) + 1 if BOX.exists() else 1
    BOX.write_text(str(saved))
    return {"server": os.uname().nodename[:4], "memory": count, "file": saved}
