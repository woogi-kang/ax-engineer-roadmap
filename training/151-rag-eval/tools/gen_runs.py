"""tools/out의 실제 결과를 결과 파일(data/runs)로 옮기고, src/runs.py를 돌린 출력을 받아요. 모델은 호출하지 않아요.

    uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic tools/gen_runs.py

151-02(고치기 전)와 151-03(고친 뒤)을 data/runs/before.json, after.json으로 옮겨요. eval_answer.py가 남기는 모양과 같아요.
runs.py의 출력은 tools/out/151-06.txt에 저장해요. runs.py가 rag.py를 가져와서 패키지는 필요하지만 모델과 데이터베이스는 쓰지 않아요.
"""

import json
import subprocess
import sys
from pathlib import Path

LESSON = Path(__file__).resolve().parent.parent
OUT = LESSON / "tools" / "out"
RUNS = LESSON / "data" / "runs"
RUNS.mkdir(parents=True, exist_ok=True)

for case_id, name in (("151-02", "before.json"), ("151-03", "after.json")):
    records = []
    for line in (OUT / f"{case_id}.txt").read_text(encoding="utf-8").splitlines():
        if " | " in line:
            question, reply, marks = line.split(" | ")
            records.append({"question": question, "answer": reply, "marks": marks.split(" · ")})
    (RUNS / name).write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")

done = subprocess.run([sys.executable, "src/runs.py", "data/runs/before.json", "data/runs/after.json"],
                      capture_output=True, text=True, cwd=LESSON)
if done.returncode:
    sys.exit(done.stderr)
(OUT / "151-06.txt").write_text(done.stdout, encoding="utf-8")
print("저장 151-06")
