import asyncio

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

SERVERS = {
    "cafe": {
        "transport": "stdio",
        "command": "uv",
        "args": ["run", "--quiet", "--with", "mcp==2.4.0", "cafe_server.py"],
    }
}
model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

# 실제 화면이라면 버튼으로 받을 사장님의 결정이에요. 첫 주문은 승인, 둘째는 거절해요.
DECISIONS = [{"type": "approve"}, {"type": "reject", "message": "지금은 재료가 떨어졌어요."}]


async def main() -> None:
    tools = await MultiServerMCPClient(SERVERS).get_tools()
    agent = create_agent(
        model,
        tools=tools,
        system_prompt="당신은 '우리 카페'의 주문 도우미예요. 해요체로 답해요.",
        middleware=[HumanInTheLoopMiddleware(interrupt_on={"place_order": True})],
        checkpointer=InMemorySaver(),  # 멈춘 자리를 기억해 두는 곳이에요.
    )

    for n, decision in enumerate(DECISIONS, start=1):
        config = {"configurable": {"thread_id": f"order-{n}"}}
        print(f"== 주문 {n} ==")
        result = await agent.ainvoke({"messages": [{"role": "user", "content": "라떼 두 잔 주문해 주세요."}]}, config)

        request = result["__interrupt__"][0].value["action_requests"][0]
        print("멈춤:", request["name"], request["args"])
        print("사장님 결정:", decision["type"])

        result = await agent.ainvoke(Command(resume={"decisions": [decision]}), config)
        print("[tool]", result["messages"][-2].text)
        print("[ai]", result["messages"][-1].content)
        print()


asyncio.run(main())
