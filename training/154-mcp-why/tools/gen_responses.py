"""154강 README에 넣을 출력을 실제로 실행해서 받아요.

    uv run --with "mcp==2.4.0" tools/gen_responses.py

결과는 tools/out/154-NN.txt에만 저장해요. 모델은 호출하지 않아요.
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


def run(args: list[str], stdin: str = "") -> str:
    done = subprocess.run(args, input=stdin, capture_output=True, text=True, cwd=SRC, timeout=60)
    return (done.stdout + done.stderr).strip()


save("154-01", run([sys.executable, "client.py"]))
save("154-02", run([sys.executable, "spy.py"]))
(SRC / "wire.log").unlink(missing_ok=True)

no_caps = '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_price","arguments":{"product":"스프링노트"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28"}}}\n'
save("154-03", run([sys.executable, "server.py"], no_caps))
old_style = '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}\n'
save("154-04", run([sys.executable, "server.py"], old_style))
