"""161강 README에 넣을 출력을 실제로 실행해서 받아요.

이 폴더에서 실행해요.

    uv run --with "langchain[mcp]==1.7.0" --with langchain-ollama==1.2.0 --with mcp==2.4.0 tools/gen_responses.py

결과는 tools/out/161-NN.txt에만 저장해요. 쇼핑몰 서버가 쓴 src/orders.json은 끝나면 지워요.
"""

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

# uv의 옛 환경 변수 경고가 출력에 섞이지 않게 빼요.
CLEAN_ENV = {k: v for k, v in os.environ.items() if k not in ("UV_NATIVE_TLS", "VIRTUAL_ENV")}


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(args: list[str]) -> str:
    done = subprocess.run(args, capture_output=True, text=True, cwd=SRC, env=CLEAN_ENV, timeout=900)
    # langchain.mcp의 베타 경고는 stderr로 나와요. 잘 끝났으면 화면 출력만 남겨요.
    text = done.stdout if done.returncode == 0 else done.stdout + done.stderr
    return text.strip("\n").rstrip()


orders = SRC / "orders.json"
orders.unlink(missing_ok=True)

save("161-01", run([sys.executable, "show_tools.py"]))
save("161-02", run([sys.executable, "agent.py"]))
save("161-03", run([sys.executable, "mcp_agent.py"]))
save("161-04", run([sys.executable, "limits.py"]))
save("161-05", run([sys.executable, "approval.py"]))
save("161-06", orders.read_text(encoding="utf-8"))
orders.unlink(missing_ok=True)
