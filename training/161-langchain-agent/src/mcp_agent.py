import asyncio

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient

# 3과목 3강의 카페 서버를 따로 띄워요. 서버는 mcp 2.4.0으로 돌아요.
SERVERS = {
    "cafe": {
        "transport": "stdio",
        "command": "uv",
        "args": ["run", "--quiet", "--with", "mcp==2.4.0", "cafe_server.py"],
    }
}
model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)


async def main() -> None:
    client = MultiServerMCPClient(SERVERS)
    tools = await client.get_tools()
    print("불러온 도구:", [t.name for t in tools])

    agent = create_agent(model, tools=tools, system_prompt="당신은 '우리 카페'의 주문 도우미예요. 해요체로 답해요.")
    result = await agent.ainvoke({"messages": [{"role": "user", "content": "주말에는 몇 시에 열어요?"}]})
    for message in result["messages"]:
        print(f"[{message.type}]", message.text or message.tool_calls)


asyncio.run(main())
