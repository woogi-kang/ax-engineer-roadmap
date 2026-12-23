import asyncio
import sys

import ollama
from mcp import Client, StdioServerParameters
from mcp.types import ElicitResult

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def to_ollama_tool(tool) -> dict:
    """MCP 도구 설명을 1강에서 본 ollama 도구 모양으로 옮겨요."""
    return {
        "type": "function",
        "function": {"name": tool.name, "description": tool.description, "parameters": tool.input_schema},
    }


async def ask(client: Client, question: str, max_steps: int = 5, approve=None) -> str:
    tools = [to_ollama_tool(t) for t in (await client.list_tools()).tools]
    messages = [{"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        response = ollama.chat(model=MODEL, messages=messages, tools=tools, options={"temperature": 0, "seed": 7})
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content
        for call in response.message.tool_calls:
            if approve and not approve(call.function.name, call.function.arguments):
                messages.append({"role": "tool", "tool_name": call.function.name, "content": "사람이 실행을 허락하지 않았어요."})
                continue
            # 1강과 달리 도구를 내 함수가 아니라 MCP 서버에 맡겨 실행해요.
            result = await client.call_tool(call.function.name, call.function.arguments)
            text = result.content[0].text if result.content else ""
            print(f"  [{step}단계] {call.function.name}({call.function.arguments}) → {text}")
            messages.append({"role": "tool", "tool_name": call.function.name, "content": text})
    return "도구를 너무 많이 불러서 멈췄어요."


async def ask_person(context, params) -> ElicitResult:
    """서버가 되물은 질문을 화면에 띄우고 사람의 대답을 돌려줘요."""
    ok = input(f"  [서버가 물어요] {params.message} y/n: ").strip().lower() == "y"
    return ElicitResult(action="accept", content={"ok": ok})


async def main(server_file: str, questions: list[str], approve=None) -> None:
    server = StdioServerParameters(command=sys.executable, args=[server_file])
    async with Client(server, elicitation_callback=ask_person) as client:
        for question in questions:
            print("질문:", question)
            print("답:", await ask(client, question, approve=approve))
            print()


if __name__ == "__main__":
    asyncio.run(main("cafe_server.py", [
        "레몬 에이드 두 잔 주문해 주세요.",
        "방금 주문한 거 다시 확인해 줄래요? 주문 번호는 A1이에요.",
    ]))
