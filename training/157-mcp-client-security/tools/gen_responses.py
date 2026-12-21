"""157강 README의 응답 칸을 실제로 실행해서 만들어요.

    uv run --with "mcp==2.4.0" --with ollama tools/gen_responses.py

결과는 tools/out/157-NN.txt에만 저장해요.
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
    (SRC / "orders.json").unlink(missing_ok=True)
    done = subprocess.run([sys.executable, name], capture_output=True, text=True, cwd=SRC, timeout=600)
    (SRC / "orders.json").unlink(missing_ok=True)
    return (done.stdout + done.stderr).strip()


save("157-01", run("cancel_client.py"))
save("157-02", run("spy_cancel.py"))
(SRC / "wire.log").unlink(missing_ok=True)
save("157-03", run("mcp_agent.py"))
save("157-04", run("poisoned.py"))
save("157-05", run("review_tools.py"))
