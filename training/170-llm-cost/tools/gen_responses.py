"""170강 README의 응답 칸을 실제로 실행해서 만들어요.

이 폴더에서 실행해요.

    uv run --with ollama tools/gen_responses.py

결과는 tools/out/170-NN.txt에만 저장해요.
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
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=SRC, timeout=900)
    return (done.stdout + done.stderr).strip("\n").rstrip()


save("170-01", run("log_costs.py"))
save("170-02", run("shorter.py"))
save("170-03", run("cache_demo.py"))
