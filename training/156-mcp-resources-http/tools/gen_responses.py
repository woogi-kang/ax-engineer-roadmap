"""156강 README에 옮길 출력을 실제로 실행해서 받아요.

    uv run --with "mcp==2.4.0" tools/gen_responses.py

shop_server.py를 8000번과 8001번에 HTTP로 켜고, 클라이언트와 curl을 실행한 뒤 서버를 꺼요.
결과는 tools/out/156-NN.txt에만 저장해요. 모델은 실행하지 않아요.
"""

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
META = '"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}'


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(args: list[str]) -> str:
    done = subprocess.run(args, capture_output=True, text=True, cwd=SRC, timeout=60)
    return (done.stdout + done.stderr).strip()


def curl(method: str, name: str, body: str) -> str:
    out = run(["curl", "-s", "-i", "-X", "POST", "http://127.0.0.1:8000/mcp",
               "-H", "content-type: application/json",
               "-H", "accept: application/json, text/event-stream",
               "-H", "mcp-protocol-version: 2026-07-28",
               "-H", f"mcp-method: {method}", "-H", f"mcp-name: {name}", "-d", body])
    lines = [line for line in out.splitlines() if not line.lower().startswith(("date:", "server:"))]
    return "\n".join(lines)


(SRC / "orders.json").unlink(missing_ok=True)
servers = [
    subprocess.Popen([sys.executable, "shop_server.py", "--http"], cwd=SRC,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
    subprocess.Popen([sys.executable, "shop_server.py", "--http", "--port", "8001"], cwd=SRC,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
]
try:
    time.sleep(5)
    save("156-01", run([sys.executable, "http_client.py"]))
    # README 순서대로 이어서 주문해요. http_client.py가 A1을 저장해 둬서 A2가 나와요.
    save("156-02", run([sys.executable, "two_servers.py"]))
    read_body = '{"jsonrpc":"2.0","id":1,"method":"resources/read","params":{"uri":"products://today",' + META + "}}"
    save("156-03", curl("resources/read", "products://today", read_body))
    save("156-04", curl("tools/call", "find_order", read_body))
finally:
    for server in servers:
        server.terminate()
    (SRC / "orders.json").unlink(missing_ok=True)
