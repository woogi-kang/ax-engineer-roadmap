"""145강 README에 넣을 결과를 실제로 실행해서 만들어요.

    uv run --with ollama tools/gen_responses.py

결과는 tools/out/145-NN.txt에만 저장해요.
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


save("145-01", run("no_rag.py"))
save("145-02", run("stuff_all.py"))
