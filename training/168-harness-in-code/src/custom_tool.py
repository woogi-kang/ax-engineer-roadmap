import asyncio

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool

from show import show

PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}


PRODUCT_SCHEMA = {
    "type": "object",
    "properties": {"product": {"type": "string", "description": "상품 이름. 형광펜, 스프링노트, 볼펜 중 하나예요."}},
    "required": ["product"],
}


@tool("get_price", "상품 이름을 받아 가격을 알려 줘요.", PRODUCT_SCHEMA)
async def get_price(args: dict) -> dict:
    product = args["product"]
    if product not in PRICES:
        return {"content": [{"type": "text", "text": f"'{product}'은(는) 상품 목록에 없어요."}], "is_error": True}
    return {"content": [{"type": "text", "text": f"{product}은(는) {PRICES[product]}원이에요."}]}


# 별도 프로그램 없이, 이 파이썬 프로그램 안에서 도는 MCP 서버예요.
shop = create_sdk_mcp_server("shop", tools=[get_price])

options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    tools=[],                                  # 기본 도구는 하나도 안 줘요
    mcp_servers={"shop": shop},
    allowed_tools=["mcp__shop__get_price"],
    system_prompt="당신은 '우리 문구'의 안내 도우미예요. 해요체로 짧게 답해요.",
)


async def main() -> None:
    async for message in query(prompt="get_price 도구로 볼펜과 스프링노트 가격을 확인해서 알려 주세요.", options=options):
        show(message)


asyncio.run(main())
