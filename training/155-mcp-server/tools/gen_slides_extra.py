"""155강 슬라이드에만 쓰는 실제 출력을 받아요. README의 출력은 gen_responses.py가 받아요.

    uv run --with "mcp==2.4.0" tools/gen_slides_extra.py

MCP Inspector(npx)와 Claude Code(claude)가 설치된 컴퓨터에서 실행해요. 모델은 실행하지 않아요.
서버는 임시 폴더(~/shop-mcp로 바꿔 적음)에 복사해서 켜요. src/와 그 안의 orders.json은 건드리지 않아요.
결과는 tools/out/155-06.txt~155-13.txt에 저장돼요.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
INSPECT = ["npx", "-y", "@modelcontextprotocol/inspector@2.20.0", "--cli", sys.executable, "shop_server.py"]


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


work = Path(tempfile.mkdtemp())


def run(args, cwd=work):
    done = subprocess.run(args, capture_output=True, text=True, cwd=cwd, timeout=180, stdin=subprocess.DEVNULL)
    return (done.stdout + done.stderr).strip().replace(sys.executable, "python").replace(str(work), "~/shop-mcp").replace(str(Path.home()), "~")


try:
    shutil.copy(SRC / "shop_server.py", work / "shop_server.py")

    # 06: 도구 목록 (annotations, inputSchema, outputSchema)
    save("155-06", run(INSPECT + ["--method", "tools/list"]))

    # 07: 주문 두 개를 넣고, A1을 찾고, orders.json을 봐요.
    a = run(INSPECT + ["--method", "tools/call", "--tool-name", "place_order", "--tool-arg", "product=스프링노트", "--tool-arg", "qty=2"])
    b = run(INSPECT + ["--method", "tools/call", "--tool-name", "place_order", "--tool-arg", "product=형광펜", "--tool-arg", "qty=1"])
    save("155-07", a + "\n\n" + b)
    save("155-08", run(INSPECT + ["--method", "tools/call", "--tool-name", "find_order", "--tool-arg", "order_id=A1"]))
    save("155-09", (work / "orders.json").read_text(encoding="utf-8"))

    # 10: Literal 밖의 값
    save("155-10", run(INSPECT + ["--method", "tools/call", "--tool-name", "get_hours", "--tool-arg", "day=토요일"]))

    # 11: 팀과 나누는 등록(--scope project): .mcp.json과 claude mcp list
    add = run(["claude", "mcp", "add", "--scope", "project", "shop", "--", "uv", "run", "shop_server.py"])
    mcp_json = (work / ".mcp.json").read_text(encoding="utf-8")
    listed = run(["claude", "mcp", "list"])
    run(["claude", "mcp", "remove", "--scope", "project", "shop"])
    save("155-11", add + "\n\n" + mcp_json.strip() + "\n\n" + listed)

    # 12: 도구 목록에서 이름과 읽기만 힌트 줄만 골라 보기
    cmd = f"npx -y @modelcontextprotocol/inspector@2.20.0 --cli {sys.executable} shop_server.py --method tools/list | grep -E '\"name\"|readOnlyHint'"
    done = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=work, timeout=180, stdin=subprocess.DEVNULL)
    save("155-12", done.stdout.rstrip())

    # 13: ORDERS_FILE을 상대 경로로 바꾼 사본(app/shop_server.py)을 바깥 폴더에서 켜면
    host = Path(tempfile.mkdtemp())
    try:
        (host / "app").mkdir()
        rel = (SRC / "shop_server.py").read_text(encoding="utf-8").replace('Path(__file__).resolve().parent / "orders.json"', 'Path("orders.json")')
        (host / "app" / "shop_server.py").write_text(rel, encoding="utf-8")
        run(INSPECT[:4] + [sys.executable, "app/shop_server.py", "--method", "tools/call", "--tool-name", "place_order",
                           "--tool-arg", "product=스프링노트", "--tool-arg", "qty=1"], cwd=host)
        save("155-13", run(["sh", "-c", "find . -type f | sort"], cwd=host))
    finally:
        shutil.rmtree(host)
finally:
    shutil.rmtree(work)
