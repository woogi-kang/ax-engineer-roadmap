"""155강 README의 출력 칸을 실제로 실행해서 만들어요.

    uv run --with "mcp==2.4.0" tools/gen_responses.py

MCP Inspector(npx)와 Claude Code(claude)가 설치된 컴퓨터에서 실행해요.
Claude Code 장면은 임시 폴더에서 서버를 등록했다가 지워요. 결과는 tools/out/155-NN.txt에만 저장해요.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
INSPECT = ["npx", "-y", "@modelcontextprotocol/inspector@2.20.0", "--cli", sys.executable, "cafe_server.py"]


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(args: list[str], cwd: Path = SRC) -> str:
    done = subprocess.run(args, capture_output=True, text=True, cwd=cwd, timeout=180)
    return (done.stdout + done.stderr).strip().replace(sys.executable, "python").replace(str(Path.home()), "~")


(SRC / "orders.json").unlink(missing_ok=True)
save("155-01", run([sys.executable, "test_client.py"]))

# README 순서대로 이어서 주문해요. test_client.py가 A1을 저장해 둬서 A2가 나와요.
save("155-02", run(INSPECT + ["--method", "tools/call", "--tool-name", "place_order",
                              "--tool-arg", "menu=레몬 에이드", "--tool-arg", "qty=3"]))
save("155-03", run(INSPECT + ["--method", "tools/call", "--tool-name", "place_order",
                              "--tool-arg", "menu=라떼", "--tool-arg", "qty=0"]))
save("155-04", run(INSPECT + ["--method", "tools/call", "--tool-name", "get_price",
                              "--tool-arg", "menu=녹차 라떼"]))
(SRC / "orders.json").unlink(missing_ok=True)

work = Path(tempfile.mkdtemp())
try:
    shutil.copy(SRC / "cafe_server.py", work / "cafe_server.py")
    add = run(["claude", "mcp", "add", "cafe", "--", sys.executable, "cafe_server.py"], cwd=work)
    listed = run(["claude", "mcp", "list"], cwd=work)
    run(["claude", "mcp", "remove", "cafe"], cwd=work)
    save("155-05", add.replace(str(work), "~/cafe-mcp") + "\n\n" + listed.replace(str(work), "~/cafe-mcp"))
finally:
    shutil.rmtree(work)
