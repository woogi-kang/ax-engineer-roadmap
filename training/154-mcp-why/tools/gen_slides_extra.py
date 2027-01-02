"""154강 슬라이드에만 쓰는 실제 출력을 받아요. README에 넣는 출력(gen_responses.py)과 따로 둬요.

    uv run --with "mcp==2.4.0" tools/gen_slides_extra.py

모델은 호출하지 않아요. src/ 코드는 바꾸지 않고, 고쳐 본 서버는 임시 폴더에 만들어요.
결과는 tools/out/154-05.txt~154-08.txt에 저장돼요.
"""

import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(args, stdin="", cwd=SRC):
    done = subprocess.run(args, input=stdin, capture_output=True, text=True, cwd=cwd, timeout=60)
    return (done.stdout + done.stderr).strip().replace(sys.executable, "python")


# 05: 옛 방식(2025-11-25)으로 연결 절차를 먼저 하고 도구 목록을 물어요.
old = "\n".join([
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"old-client","version":"1.0"}}}',
    '{"jsonrpc":"2.0","method":"notifications/initialized"}',
    '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}',
]) + "\n"
# 표준 입력을 바로 닫으면 서버가 마지막 줄에 답하기 전에 끝날 수 있어서, 2초 열어 둔 뒤 닫아요.
proc = subprocess.Popen([sys.executable, "server.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=SRC)
proc.stdin.write(old)
proc.stdin.flush()
time.sleep(2)
proc.stdin.close()
save("154-05", proc.stdout.read().strip())
proc.wait(timeout=30)

# 06: 서버 도구 안에서 print()를 하면 (임시 폴더의 고친 사본)
work = Path(tempfile.mkdtemp())
try:
    text = (SRC / "server.py").read_text(encoding="utf-8")
    text = text.replace('    if product not in PRICES:', '    print("가격을 찾아요:", product)\n    if product not in PRICES:', 1)
    (work / "server.py").write_text(text, encoding="utf-8")
    shutil.copy(SRC / "client.py", work / "client.py")
    out = run([sys.executable, "client.py"], cwd=work)
    save("154-06", out.replace(str(work), "~/shop-mcp"))
    # 08: 같은 print를 표준 오류로 보내면
    text = text.replace('print("가격을 찾아요:", product)', 'print("가격을 찾아요:", product, file=sys.stderr)').replace("from mcp", "import sys\n\nfrom mcp", 1)
    (work / "server.py").write_text(text, encoding="utf-8")
    save("154-08", run([sys.executable, "client.py"], cwd=work))
finally:
    shutil.rmtree(work)

# 07: 인터넷의 옛 예제(SDK 1.x)를 2.4.0에서 따라 하면
save("154-07", run([sys.executable, "-c", "from mcp.server.fastmcp import FastMCP"]).splitlines()[-1])
