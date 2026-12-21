"""164강 README의 응답 칸을 실제로 실행해서 만들어요.

이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py

결과는 tools/out/164-NN.txt에만 저장해요. LangSmith 계정이 있어야 하는 164-05, 164-06은
여기서 만들지 않아요. 계정이 있는 컴퓨터에서 README의 명령을 실행하고 출력을 넣어요.
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(name: str) -> str:
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=SRC, timeout=900)
    return (done.stdout + done.stderr).strip("\n").rstrip()


save("164-01", run("trace_graph.py"))
save("164-02", run("local_eval.py"))
save("164-03", run("pii_trace.py"))

first = json.loads((SRC / "traces_hidden.jsonl").read_text(encoding="utf-8").splitlines()[0])
save("164-04", json.dumps(first["inputs"], ensure_ascii=False, indent=2))

for path in SRC.glob("traces_*.jsonl"):
    path.unlink()
