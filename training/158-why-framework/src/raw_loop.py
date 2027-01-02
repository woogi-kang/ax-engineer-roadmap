"""도구 호출과 MCP 1강에서 직접 만든 반복문이에요. 비교하려고 그대로 가져왔어요."""

import ollama

from shop_tools import TOOLS

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def run(question: str, max_steps: int = 5) -> str:
    messages = [{"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        response = ollama.chat(model=MODEL, messages=messages, tools=list(TOOLS.values()),
                               options={"temperature": 0, "seed": 7})
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content
        for call in response.message.tool_calls:
            name = call.function.name
            result = TOOLS[name](**call.function.arguments) if name in TOOLS else f"{name}이라는 도구는 없어요."
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "도구를 너무 많이 호출해서 멈췄어요."


print(run("토요일엔 수령 창구 몇 시까지 해요? 볼펜 가격도 알려 주세요."))
