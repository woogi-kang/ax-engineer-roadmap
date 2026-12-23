"""173강 README의 응답 칸을 실제로 실행해서 만들어요.

이 폴더에서 실행해요. LangChain이 필요한 173-04도 같이 돌려요.

    uv run --with ollama --with langchain --with langchain-ollama tools/gen_responses.py

결과는 tools/out/173-NN.txt에만 저장해요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

CASES = {
    "173-01": "mask_demo.py",
    "173-02": "filter_demo.py",
    "173-03": "order_agent.py",
    "173-04": "pii_middleware.py",
    "173-08": "mask_cases.py",
}

for case_id, script in CASES.items():
    done = subprocess.run([sys.executable, script], capture_output=True, text=True, cwd=SRC, timeout=900)
    text = (done.stdout + done.stderr).rstrip()
    (OUT / f"{case_id}.txt").write_text(text + "\n", encoding="utf-8")
    print("저장", case_id)
