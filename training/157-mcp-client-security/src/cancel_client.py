import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.types import ElicitResult

# 실제 앱이라면 화면에 질문과 버튼을 띄워요. 연습이라 미리 정한 대답을 차례로 써요.
ANSWERS = [True, False]


async def ask_person(context, params) -> ElicitResult:
    ok = ANSWERS.pop(0)
    print(f"  [사람에게 묻기] {params.message} → {'예' if ok else '아니요'}")
    return ElicitResult(action="accept", content={"ok": ok})


async def main() -> None:
    server = StdioServerParameters(command=sys.executable, args=["shop_server.py"])
    async with Client(server, elicitation_callback=ask_person) as client:
        order_ids = []
        for product in ["스프링노트", "볼펜"]:
            placed = await client.call_tool("place_order", {"product": product, "qty": 1})
            order_ids.append(placed.structured_content["order_id"])  # 번호는 서버가 정해요. 받은 번호를 써요.
        for order_id in order_ids + ["A9"]:  # A9는 없는 주문이에요.
            result = await client.call_tool("cancel_order", {"order_id": order_id})
            print(f"{order_id}:", result.content[0].text)


asyncio.run(main())
