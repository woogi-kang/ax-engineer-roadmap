import asyncio

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool

from show import show

PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}


MENU_SCHEMA = {
    "type": "object",
    "properties": {"menu": {"type": "string", "description": "메뉴 이름. 아메리카노, 라떼, 레몬 에이드 중 하나예요."}},
    "required": ["menu"],
}


@tool("get_price", "메뉴 이름을 받아 가격을 알려 줘요.", MENU_SCHEMA)
async def get_price(args: dict) -> dict:
    menu = args["menu"]
    if menu not in PRICES:
        return {"content": [{"type": "text", "text": f"'{menu}'은(는) 메뉴에 없어요."}], "is_error": True}
    return {"content": [{"type": "text", "text": f"{menu}은(는) {PRICES[menu]}원이에요."}]}


# 별도 프로그램 없이, 이 파이썬 프로그램 안에서 도는 MCP 서버예요.
cafe = create_sdk_mcp_server("cafe", tools=[get_price])

options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    tools=[],                                  # 기본 도구는 하나도 안 줘요
    mcp_servers={"cafe": cafe},
    allowed_tools=["mcp__cafe__get_price"],
    system_prompt="당신은 '우리 카페'의 안내 도우미예요. 해요체로 짧게 답해요.",
)


async def main() -> None:
    async for message in query(prompt="get_price 도구로 레몬 에이드와 라떼 가격을 확인해서 알려 주세요.", options=options):
        show(message)


asyncio.run(main())
