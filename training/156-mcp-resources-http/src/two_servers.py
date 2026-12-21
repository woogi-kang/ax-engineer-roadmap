import asyncio

from mcp import Client


async def main() -> None:
    # 같은 cafe_server.py를 8000번과 8001번에 하나씩 켜 둔 상태예요.
    async with Client("http://127.0.0.1:8000/mcp") as first:
        order = await first.call_tool("place_order", {"menu": "레몬 에이드", "qty": 1})
        order_id = order.structured_content["order_id"]
        print("8000번 서버에서 주문:", order.structured_content)

    async with Client("http://127.0.0.1:8001/mcp") as second:
        found = await second.call_tool("find_order", {"order_id": order_id})
        print("8001번 서버에서 찾기:", found.structured_content)


asyncio.run(main())
