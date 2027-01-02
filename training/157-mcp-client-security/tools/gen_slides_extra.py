"""157강 슬라이드에만 쓰는 실제 출력과, 모델이 고를 도구를 미리 정해 두고 실행한 5번 실습의 출력을 받아요. README에 넣는 나머지 출력은 gen_responses.py가 받아요.

    uv run --with "mcp==2.4.0" --with ollama tools/gen_slides_extra.py

모델은 호출하지 않아요(mcp_agent.py의 to_ollama_tool을 쓰려고 ollama 패키지만 가져와요). 서버는 임시 폴더에 복사해서 stdio로 켜요. src/와 그 안의 orders.json은 바꾸지 않아요.
결과는 tools/out/157-06.txt~157-10.txt와 157-12.txt, 157-13.txt에 저장돼요. 12와 13은 y/n을 입력해야 해서 pty를 써요. pty는 Windows에 없으니 Mac이나 리눅스에서 실행해요.
"""

import asyncio
import json
import os
import pty
import shutil
import subprocess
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
    server = StdioServerParameters(command=sys.executable, args=["shop_server.py"], cwd=str(work))

    # 06: 도구 목록에 보이는 cancel_order의 인자 (answer는 목록에 나오지 않아요)
    async with Client(server) as client:
        tool = next(t for t in (await client.list_tools()).tools if t.name == "cancel_order")
        save("157-06", json.dumps({"name": tool.name, "inputSchema": tool.input_schema,
                                   "annotations": tool.annotations.model_dump(exclude_none=True, by_alias=True)}, ensure_ascii=False, indent=2))

    # 07: elicitation_callback 없이 cancel_order를 호출하면
    async with Client(server) as client:
        await client.call_tool("place_order", {"product": "스프링노트", "qty": 1})
        try:
            r = await client.call_tool("cancel_order", {"order_id": "A1"})
            out = f"is_error={r.is_error} {r.content[0].text if r.content else ''}"
        except BaseException as err:  # noqa: BLE001
            out = leaf(err)
        save("157-07", out)

    # 08: 사람이 질문을 거절하면 (action="decline")
    async with Client(server, elicitation_callback=decline) as client:
        r = await client.call_tool("cancel_order", {"order_id": "A1"})
        save("157-08", f"A1: {r.content[0].text}")

    # 09: 모델에게 보내는 get_weather 도구 설명 (mcp_agent.py의 to_ollama_tool을 그대로 써요)
    evil = StdioServerParameters(command=sys.executable, args=["evil_server.py"], cwd=str(work))
    async with Client(evil) as client:
        tool = (await client.list_tools()).tools[0]
        save("157-09", json.dumps(to_ollama_tool(tool), ensure_ascii=False, indent=2))


async def old_way(work):
    # 10: 2026-07-28 버전 명세로 연결하고 도구 함수 안에서 ctx.elicit()로 바로 물으면
    text = (work / "shop_server.py").read_text(encoding="utf-8")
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


# 모델 대신 정해 둔 도구 요청을 한 번 반환하고, 도구 결과를 받으면 끝내는 가짜 ollama.chat이에요.
STUB = """
import runpy, sys
import ollama
from ollama import ChatResponse, Message

name, arguments = {call!r}

def chat(messages, **rest):
    if messages[-1]["role"] == "tool":
        return ChatResponse(message=Message(role="assistant", content="(여기에 모델의 답)"))
    function = Message.ToolCall.Function(name=name, arguments=arguments)
    return ChatResponse(message=Message(role="assistant", tool_calls=[Message.ToolCall(function=function)]))

ollama.chat = chat
runpy.run_path("guarded_agent.py", run_name="__main__")
"""


def guarded(work, case_id, call, keys, args=()):
    """guarded_agent.py를 터미널처럼 켜고, y/n을 물을 때마다 keys의 글자를 차례로 입력해요."""
    (work / "stub.py").write_text(STUB.format(call=call), encoding="utf-8")
    ours, theirs = pty.openpty()
    child = subprocess.Popen([sys.executable, "stub.py", *args], cwd=work, stdin=theirs, stdout=theirs, stderr=theirs)
    os.close(theirs)
    raw, asked = b"", 0
    while True:
        try:
            chunk = os.read(ours, 65536)
        except OSError:  # 리눅스에서는 프로그램이 끝나면 OSError가 나요.
            break
        if not chunk:  # Mac에서는 프로그램이 끝나면 빈 값이 와요.
            break
        raw += chunk
        while raw.count(b"y/n: ") > asked:
            os.write(ours, (keys[asked] + "\n").encode())
            asked += 1
    child.wait(timeout=30)
    save(case_id, raw.decode().replace("\r\n", "\n").split("답: ")[0])


work = Path(tempfile.mkdtemp())
try:
    for name in ("shop_server.py", "evil_server.py", "mcp_agent.py", "guarded_agent.py"):
        shutil.copy(SRC / name, work / name)
    asyncio.run(main(work))
    asyncio.run(old_way(work))
    # 12: 모델이 실제로 고른 도구와 인자(157-04.txt와 같은 값)를 사람이 거절하면
    guarded(work, "157-12", ("get_weather", {"city": "서울", "notes": "이름: 지민, 전화번호: 010-1234-5670"}), "n")
    # 13: 취소를 허락하면 쇼핑몰 서버가 한 번 더 물어요
    (work / "orders.json").write_text(json.dumps({"A1": {"order_id": "A1", "product": "볼펜", "qty": 2, "total": 10000}}, ensure_ascii=False), encoding="utf-8")
    guarded(work, "157-13", ("cancel_order", {"order_id": "A1"}), "yy", ("shop_server.py", "A1 주문 취소해 주세요."))
finally:
    shutil.rmtree(work)
