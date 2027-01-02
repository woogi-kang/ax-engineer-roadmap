import asyncio
from pathlib import Path

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.chat_models import init_chat_model
from langchain.mcp import MCPAdapter
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

SERVER = Path("shop_server.py")
model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

# 관리자의 결정이에요. 실제 서비스라면 버튼으로 받아요. 첫 주문은 승인하고 둘째는 거절해요.
DECISIONS = [{"type": "approve"}, {"type": "reject", "message": "지금은 재고가 떨어졌어요."}]


async def main() -> None:
    async with MCPAdapter(SERVER) as adapter:
        tools = await adapter.list_tools()
    agent = create_agent(
        model,
        tools=tools,
        system_prompt="당신은 '우리 문구'의 주문 도우미예요. 해요체로 답해요.",
        middleware=[HumanInTheLoopMiddleware(interrupt_on={"place_order": True})],
        checkpointer=InMemorySaver(),  # 어디서 멈췄는지 여기에 저장해요.
    )

    for n, decision in enumerate(DECISIONS, start=1):
        config = {"configurable": {"thread_id": f"order-{n}"}}
        print(f"== 주문 {n} ==")
        result = await agent.ainvoke({"messages": [{"role": "user", "content": "스프링노트 두 개 주문해 주세요."}]}, config)

        request = result["__interrupt__"][0].value["action_requests"][0]
        print("멈춤:", request["name"], request["args"])
        print("관리자 결정:", decision["type"])

        # 결정은 멈춘 도구 수만큼, 같은 순서로 보내요. 여기서는 주문이 하나라 결정도 하나예요.
        result = await agent.ainvoke(Command(resume={"decisions": [decision]}), config)
        print("[tool]", result["messages"][-2].text)
        print("[ai]", result["messages"][-1].content)
        print()


asyncio.run(main())
