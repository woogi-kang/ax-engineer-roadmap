import ollama

from shop_tools import TOOLS

MODEL = "qwen3:4b-instruct-2507-q4_K_M"

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": "스프링노트 얼마예요?"}],
    tools=list(TOOLS.values()),
    options={"temperature": 0, "seed": 7},
)
print("답 글자:", repr(response.message.content))
for call in response.message.tool_calls or []:
    print("부르고 싶은 도구:", call.function.name, call.function.arguments)
