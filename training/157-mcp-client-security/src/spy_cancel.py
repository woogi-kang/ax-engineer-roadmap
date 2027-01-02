"""주문 하나를 넣고 취소할 때, 클라이언트와 서버 사이를 오가는 tools/call 줄만 출력하는 연습용 파일이에요."""

import asyncio
import json
import shlex
import sys

from mcp import Client, StdioServerParameters
from mcp.types import ElicitResult

SPY = f"tee -a wire.log | {shlex.quote(sys.executable)} shop_server.py | tee -a wire.log"


async def yes(context, params) -> ElicitResult:
    return ElicitResult(action="accept", content={"ok": True})


async def main() -> None:
    open("wire.log", "w").close()
    server = StdioServerParameters(command="sh", args=["-c", SPY])
    async with Client(server, elicitation_callback=yes) as client:
        placed = await client.call_tool("place_order", {"product": "스프링노트", "qty": 1})
        open("wire.log", "w").close()  # 주문 줄은 지우고 취소 줄만 남겨요.
        await client.call_tool("cancel_order", {"order_id": placed.structured_content["order_id"]})
    for line in open("wire.log", encoding="utf-8"):
        message = json.loads(line)
        message.get("params", {}).pop("_meta", None)  # _meta는 2강에서 봤으니 빼고 출력해요.
        if "result" in message:
            message["result"].pop("_meta", None)
        for part in (message.get("params", {}), message.get("result", {})):
            if "requestState" in part:
                part["requestState"] = part["requestState"][:12] + "…(줄임)"  # 서버가 암호화한 긴 문자열이에요.
        print(json.dumps(message, ensure_ascii=False))


asyncio.run(main())
