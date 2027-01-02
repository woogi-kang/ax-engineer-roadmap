"""client.py와 server.py 사이를 오가는 줄을 그대로 찍어 보는 연습용 파일이에요."""

import asyncio
import shlex
import sys

from mcp import Client, StdioServerParameters

# 서버를 켜되, 오가는 줄을 wire.log에 남기는 작은 셸 명령으로 감싸요.
# shlex.quote는 경로에 빈칸이나 역슬래시(Windows)가 있어도 셸이 그대로 읽게 따옴표로 감싸요.
SPY = f"tee -a wire.log | {shlex.quote(sys.executable)} server.py | tee -a wire.log"


async def main() -> None:
    open("wire.log", "w").close()
    server = StdioServerParameters(command="sh", args=["-c", SPY])
    async with Client(server) as client:
        await client.list_tools()
        await client.call_tool("get_price", {"product": "스프링노트"})
    for line in open("wire.log", encoding="utf-8"):
        print(line.rstrip())


asyncio.run(main())
