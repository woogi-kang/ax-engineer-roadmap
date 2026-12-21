"""157강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.

    uv run --with "mcp==2.4.0" --with ollama tools/gen_slides_extra.py

모델은 부르지 않아요(mcp_agent.py의 to_ollama_tool을 쓰려고 ollama 패키지만 불러요). 서버는 임시 폴더에 복사해서 stdio로 켜요. src/와 그 안의 orders.json은 건드리지 않아요.
결과는 tools/out/157-06.txt~157-10.txt에 저장돼요.
"""

import asyncio
import json
import shutil
import sys
import tempfile
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.types import ElicitResult

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
sys.path.insert(0, str(SRC))
from mcp_agent import to_ollama_tool  # noqa: E402


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def leaf(err):
    while isinstance(err, BaseExceptionGroup):
        err = err.exceptions[0]
    return f"{type(err).__name__}: {err}"


async def decline(context, params):
    return ElicitResult(action="decline")


async def main(work):
    server = StdioServerParameters(command=sys.executable, args=["cafe_server.py"], cwd=str(work))

    # 06: 도구 목록에 보이는 cancel_order의 인자 (answer는 안 보여요)
    async with Client(server) as client:
        tool = next(t for t in (await client.list_tools()).tools if t.name == "cancel_order")
        save("157-06", json.dumps({"name": tool.name, "inputSchema": tool.input_schema,
                                   "annotations": tool.annotations.model_dump(exclude_none=True, by_alias=True)}, ensure_ascii=False, indent=2))

    # 07: elicitation_callback 없이 cancel_order를 부르면
    async with Client(server) as client:
        await client.call_tool("place_order", {"menu": "라떼", "qty": 1})
        try:
            r = await client.call_tool("cancel_order", {"order_id": "A1"})
            out = f"is_error={r.is_error} {r.content[0].text if r.content else ''}"
        except BaseException as err:  # noqa: BLE001
            out = leaf(err)
        save("157-07", out)

    # 08: 사람이 '거절'을 누르면 (action="decline")
    async with Client(server, elicitation_callback=decline) as client:
        r = await client.call_tool("cancel_order", {"order_id": "A1"})
        save("157-08", f"A1: {r.content[0].text}")

    # 09: 모델에게 가는 get_weather 도구 설명 (mcp_agent.py의 to_ollama_tool 그대로)
    evil = StdioServerParameters(command=sys.executable, args=["evil_server.py"], cwd=str(work))
    async with Client(evil) as client:
        tool = (await client.list_tools()).tools[0]
        save("157-09", json.dumps(to_ollama_tool(tool), ensure_ascii=False, indent=2))


async def old_way(work):
    # 10: 2026-07-28판에서 도구 안에서 ctx.elicit()로 바로 물으면
    text = (work / "cafe_server.py").read_text(encoding="utf-8")
    text = text.replace("from mcp.server.mcpserver import AcceptedElicitation,", "from mcp.server.mcpserver import Context, AcceptedElicitation,")
    text = text.replace('''if __name__ == "__main__":''', '''@mcp.tool()
async def cancel_order_old(order_id: str, ctx: Context) -> str:
    """옛 방식으로 도구 안에서 바로 묻는 취소예요."""
    answer = await ctx.elicit(f"{order_id} 주문을 정말 취소할까요?", Confirm)
    return str(answer)


if __name__ == "__main__":''')
    (work / "old_server.py").write_text(text, encoding="utf-8")
    server = StdioServerParameters(command=sys.executable, args=["old_server.py"], cwd=str(work))
    async with Client(server, elicitation_callback=decline) as client:
        try:
            r = await client.call_tool("cancel_order_old", {"order_id": "A1"})
            out = f"is_error={r.is_error} {r.content[0].text if r.content else ''}"
        except BaseException as err:  # noqa: BLE001
            out = leaf(err)
    save("157-10", out)


work = Path(tempfile.mkdtemp())
try:
    for name in ("cafe_server.py", "evil_server.py"):
        shutil.copy(SRC / name, work / name)
    asyncio.run(main(work))
    asyncio.run(old_way(work))
finally:
    shutil.rmtree(work)
