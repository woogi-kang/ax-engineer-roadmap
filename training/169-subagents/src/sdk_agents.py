import asyncio

from claude_agent_sdk import AgentDefinition, ClaudeAgentOptions, query

from show import show

# .claude/agents/price-checker.md와 같은 내용을 코드로 정해요.
price_checker = AgentDefinition(
    description="main.py의 가격표(PRICES)와 products.md의 상품 목록 가격이 같은지 확인할 때 써요. 파일을 읽기만 해요.",
    prompt="당신은 가격 확인 담당이에요. main.py의 PRICES와 products.md의 표를 읽고, 가격이 다른 상품만 한 줄씩 적어요.",
    tools=["Read"],    # 이 에이전트는 읽기만 해요
    model="inherit",   # 부른 쪽과 같은 모델
)

options = ClaudeAgentOptions(
    model="qwen3-4b-32k",
    cwd="../shop-app",
    setting_sources=[],                   # 폴더의 .claude/agents는 읽지 않고, 코드로 정한 것만 써요
    tools=["Agent", "Read"],
    agents={"price-checker": price_checker},
)


async def main() -> None:
    question = "price-checker 에이전트에게 main.py와 products.md의 가격이 같은지 확인하게 하고, 결과를 알려 주세요."
    async for message in query(prompt=question, options=options):
        show(message)


asyncio.run(main())
