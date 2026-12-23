import asyncio
from pathlib import Path

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.mcp import MCPAdapter

# 도구 호출과 MCP 3강의 카페 서버예요. 어댑터가 이 파일을 파이썬으로 띄워 stdio로 이야기해요.
SERVER = Path("cafe_server.py")
model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)


async def main() -> None:
    async with MCPAdapter(SERVER) as adapter:
        tools = await adapter.list_tools()
    print("불러온 도구:", [t.name for t in tools])

    agent = create_agent(model, tools=tools, system_prompt="당신은 '우리 카페'의 주문 도우미예요. 해요체로 답해요.")
    result = await agent.ainvoke({"messages": [{"role": "user", "content": "주말에는 몇 시에 열어요?"}]})
    for message in result["messages"]:
        print(f"[{message.type}]", message.text or message.tool_calls)


asyncio.run(main())
