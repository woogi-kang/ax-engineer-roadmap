"""158강 README의 응답 칸을 실제로 실행해서 만들어요.

    uv run --with ollama --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py

결과는 tools/out/158-NN.txt에만 저장해요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

OLD_IMPORTS = [
    "from langchain.chains import RetrievalQA",
    "from langchain.agents import AgentExecutor",
    "from langchain.llms import Ollama",
]


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(args: list[str]) -> str:
    done = subprocess.run(args, capture_output=True, text=True, cwd=SRC, timeout=300)
    return (done.stdout + done.stderr).strip()


save("158-01", run([sys.executable, "raw_loop.py"]))
save("158-02", run([sys.executable, "lc_agent.py"]))
lines = []
for code in OLD_IMPORTS:
    last = run([sys.executable, "-c", code]).splitlines()[-1]
    lines.append(f">>> {code}\n{last.split(' (/')[0]}")
save("158-03", "\n".join(lines))
