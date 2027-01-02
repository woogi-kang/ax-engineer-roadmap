import asyncio
import json
import sys

from mcp import Client, StdioServerParameters


async def main() -> None:
    server = StdioServerParameters(command=sys.executable, args=["shop_server.py"])
    async with Client(server) as client:
        print("서버 안내:", client.instructions)
        for tool in (await client.list_tools()).tools:
            read_only = tool.annotations.read_only_hint if tool.annotations else None
            print(f"- {tool.name} (읽기만: {read_only})")
        place = next(t for t in (await client.list_tools()).tools if t.name == "place_order")
        print("place_order 인자:", json.dumps(place.input_schema, ensure_ascii=False))
        print("place_order 결과:", json.dumps(place.output_schema, ensure_ascii=False))

        result = await client.call_tool("place_order", {"product": "스프링노트", "qty": 2})
        print("주문:", result.structured_content)
        result = await client.call_tool("find_order", {"order_id": "A9"})
        print("없는 주문:", result.is_error, result.content[0].text)


asyncio.run(main())
