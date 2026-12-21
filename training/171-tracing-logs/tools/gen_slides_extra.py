"""171강 슬라이드에만 쓰는 출력을 실제로 받아요(README 응답 칸과 따로).

이 폴더에서 실행해요.

    uv run --with ollama tools/gen_slides_extra.py

171-03: try/except 없이 받지 않은 모델(qwen3:14b)을 부르고 그 뒤에 기록을 남기는 짧은 파일(NO_TRY)을 빈 임시 폴더에서
돌려요. 프로그램이 오류로 멈춰서 기록 파일이 생기지 않는 것을 보여 줘요. 트레이스백은 끝 두 줄만 남겨요.
결과는 tools/out/171-03.txt에만 저장해요. README 응답 칸(171-01, 02)은 건드리지 않아요.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"

NO_TRY = '''import json

import ollama

record = {"request_id": "75cc7de0", "model": "qwen3:14b"}
response = ollama.chat(model="qwen3:14b", messages=[{"role": "user", "content": "생일인 달에 할인이 있나요?"}])
record["status"] = "ok"

with open("requests.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps(record, ensure_ascii=False) + "\\n")
'''

work = Path(tempfile.mkdtemp(prefix="notry-"))
(work / "no_try.py").write_text(NO_TRY, encoding="utf-8")
done = subprocess.run([sys.executable, "no_try.py"], capture_output=True, text=True, cwd=work, timeout=120, stdin=subprocess.DEVNULL)
tail = done.stderr.rstrip().split("\n")[-1]
ls = subprocess.run(["ls", "requests.jsonl"], capture_output=True, text=True, cwd=work)
text = "\n".join(["Traceback (most recent call last):", "  …", tail, "$ ls requests.jsonl", (ls.stdout + ls.stderr).strip()])
shutil.rmtree(work)
(OUT / "171-03.txt").write_text(text + "\n", encoding="utf-8")
print(text)
