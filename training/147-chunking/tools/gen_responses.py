"""147강 README에 넣을 출력을 실제로 실행해서 받아요.

    uv run --with ollama tools/gen_responses.py

결과는 tools/out/147-NN.txt에만 저장해요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

done = subprocess.run([sys.executable, "compare.py"], capture_output=True, text=True, cwd=SRC)
(OUT / "147-01.txt").write_text((done.stdout + done.stderr).strip() + "\n", encoding="utf-8")
print("저장 147-01")
