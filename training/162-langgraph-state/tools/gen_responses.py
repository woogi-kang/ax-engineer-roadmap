"""162강 README의 응답 칸을 실제로 실행해서 만들어요.

이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py

결과는 tools/out/162-NN.txt에만 저장해요.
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


save("162-01", run("review_graph.py"))
save("162-02", run("draw.py"))
save("162-03", run("steps.py"))
save("162-04", run("memory_chat.py"))
