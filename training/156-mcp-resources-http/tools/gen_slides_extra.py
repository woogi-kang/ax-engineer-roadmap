"""156강 슬라이드에만 쓰는 실제 출력을 받아요. README 출력 칸(gen_responses.py)과 따로 둬요.

    uv run --with "mcp==2.4.0" tools/gen_slides_extra.py

모델은 부르지 않아요. 서버는 임시 폴더에 복사해서 127.0.0.1의 8000번과 8001번에 켜고, 끝나면 모두 꺼요.
src/와 그 안의 orders.json은 건드리지 않아요. 결과는 tools/out/156-05.txt~156-10.txt에 저장돼요.
"""

import asyncio
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from mcp import Client, StdioServerParameters

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def clean(text, work):
    return text.replace(sys.executable, "python").replace(str(work), "~/cafe-mcp")


def start(work, *args):
    return subprocess.Popen([sys.executable, "cafe_server.py", "--http", *args], cwd=work, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL)


def stop(proc):
    proc.terminate()
    try:
        out, _ = proc.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, _ = proc.communicate()
    return out


async def stdio_errors(work):
    lines = []
    server = StdioServerParameters(command=sys.executable, args=["cafe_server.py"], cwd=str(work))
    async with Client(server) as client:
        try:
            await client.read_resource("orders://A9")
        except Exception as err:  # noqa: BLE001
            lines.append(f"orders://A9 → {type(err).__name__}: {err}")
        try:
            await client.get_prompt("review_reply", {})
        except Exception as err:  # noqa: BLE001
            lines.append(f"review_reply 인자 없이 → {type(err).__name__}: {err}")
        got = await client.get_prompt("review_reply", {"review": "자리가 좁아요.", "tone": "정중하게 사과하며"})
        lines.append("tone을 채우면 →")
        lines.append(got.messages[0].content.text.split("\n")[4])
    return "\n".join(lines)


async def call(url, tool, args):
    async with Client(url) as client:
        r = await client.call_tool(tool, args)
        return r.structured_content if not r.is_error else "is_error " + r.content[0].text


work = Path(tempfile.mkdtemp())
procs = []
try:
    shutil.copy(SRC / "cafe_server.py", work / "cafe_server.py")

    # 05: 없는 주문 리소스, 필수 인자 없는 프롬프트, tone을 채운 프롬프트 (stdio)
    save("156-05", clean(asyncio.run(stdio_errors(work)), work))

    # 06: HTTP 서버를 켜면 찍히는 줄
    first = start(work)
    time.sleep(4)
    # 07: 같은 포트에 하나 더 켜면
    dup = subprocess.run([sys.executable, "cafe_server.py", "--http"], cwd=work, capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
    save("156-07", clean((dup.stdout + dup.stderr).strip(), work))
    # 08: 주소 끝 /mcp를 빠뜨리면
    try:
        asyncio.run(call("http://127.0.0.1:8000", "find_order", {"order_id": "A1"}))
        miss = "오류 없음"
    except BaseException as err:  # noqa: BLE001
        while isinstance(err, BaseExceptionGroup):
            err = err.exceptions[0]
        miss = f"{type(err).__module__}.{type(err).__name__}: {err}"
    save("156-08", miss)
    log = stop(first)
    head = log.split("Shutting down")[0].strip().splitlines()
    save("156-06", clean("\n".join(l for l in head if not l.startswith("INFO:     127.0.0.1") and l.strip() != "INFO:"), work))

    # 09: 주문을 파일 대신 서버 메모리(변수)에 둔 사본을 두 대 켜면
    mem = (work / "cafe_server.py").read_text(encoding="utf-8")
    mem = mem.replace('''def load_orders() -> dict:
    if not ORDERS_FILE.exists():
        return {}
    return json.loads(ORDERS_FILE.read_text(encoding="utf-8"))''', '''MEMORY: dict = {}


def load_orders() -> dict:
    return MEMORY''').replace('''    ORDERS_FILE.write_text(json.dumps(orders, ensure_ascii=False, indent=2), encoding="utf-8")''', '''    MEMORY.update(orders)''')
    memdir = work / "memory"
    memdir.mkdir()
    (memdir / "cafe_server.py").write_text(mem, encoding="utf-8")
    procs = [start(memdir), start(memdir, "--port", "8001")]
    time.sleep(4)
    a = asyncio.run(call("http://127.0.0.1:8000/mcp", "place_order", {"menu": "레몬 에이드", "qty": 1}))
    b = asyncio.run(call("http://127.0.0.1:8001/mcp", "find_order", {"order_id": "A1"}))
    c = asyncio.run(call("http://127.0.0.1:8000/mcp", "find_order", {"order_id": "A1"}))
    save("156-09", f"8000번 서버에서 주문: {a}\n8001번 서버에서 찾기: {b}\n8000번 서버에서 찾기: {c}")
    for p_ in procs:
        stop(p_)
    procs = []
finally:
    for p_ in procs:
        stop(p_)
    shutil.rmtree(work)
