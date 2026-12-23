"""153강 README의 응답 칸을 실제로 실행해서 만들어요.

    uv run --with ollama tools/gen_responses.py

결과는 tools/out/153-NN.txt에만 저장해요.
"""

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
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=SRC)
    return (done.stdout + done.stderr).strip()


save("153-01", run("schema.py"))
save("153-02", run("one_step.py"))
save("153-03", run("agent_loop.py"))
