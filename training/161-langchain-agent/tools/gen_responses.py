"""161강 README의 응답 칸을 실제로 실행해서 만들어요.

이 폴더에서 실행해요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-mcp-adapters==0.3.2 tools/gen_responses.py

결과는 tools/out/161-NN.txt에만 저장해요. 카페 서버가 쓴 src/orders.json은 끝나면 지워요.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

# uv의 옛 환경 변수 경고가 출력에 섞이지 않게 빼요.
CLEAN_ENV = {k: v for k, v in os.environ.items() if k not in ("UV_NATIVE_TLS", "VIRTUAL_ENV")}
# MCP stdio 클라이언트는 서버에 PATH, HOME 같은 몇 개만 넘겨요.
# 작업 컴퓨터는 프록시와 인증서 설정이 있어야 uv가 패키지를 받으므로, 실행용 복사본에만 env를 붙여요.
ENV_LINE = '"transport": "stdio", "env": {k: v for k, v in os.environ.items() if k not in ("UV_NATIVE_TLS", "VIRTUAL_ENV")},'


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(args: list[str]) -> str:
    done = subprocess.run(args, capture_output=True, text=True, cwd=SRC, env=CLEAN_ENV, timeout=900)
    return (done.stdout + done.stderr).strip("\n").rstrip()


def run_with_env(name: str) -> str:
    code = (SRC / name).read_text(encoding="utf-8").replace('"transport": "stdio",', ENV_LINE)
    with tempfile.NamedTemporaryFile("w", suffix=".py", dir=SRC, delete=False, encoding="utf-8") as f:
        f.write("import os\n" + code)
    try:
        return run([sys.executable, Path(f.name).name])
    finally:
        Path(f.name).unlink()


orders = SRC / "orders.json"
orders.unlink(missing_ok=True)

save("161-01", run([sys.executable, "show_tools.py"]))
save("161-02", run([sys.executable, "agent.py"]))
save("161-03", run_with_env("mcp_agent.py"))
save("161-04", run([sys.executable, "limits.py"]))
save("161-05", run_with_env("approval.py"))
save("161-06", orders.read_text(encoding="utf-8"))
orders.unlink(missing_ok=True)
