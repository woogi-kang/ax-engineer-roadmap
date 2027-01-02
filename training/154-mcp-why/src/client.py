import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main() -> None:
    # 서버를 이 컴퓨터에서 하위 프로그램으로 켜고, 표준 입출력으로 메시지를 주고받아요.
    server = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with Client(server) as client:
        print("맞춘 명세 버전:", client.protocol_version)
        listed = await client.list_tools()
        for tool in listed.tools:
            print("도구:", tool.name, "-", tool.description)
        result = await client.call_tool("get_price", {"product": "스프링노트"})
        print("결과:", result.content[0].text)


asyncio.run(main())
