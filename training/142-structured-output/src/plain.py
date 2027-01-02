import json

import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": "스프링노트 두 개랑 볼펜 하나 주문을 JSON으로 정리해 주세요."}],
    options={"temperature": 0, "seed": 7},
)
raw = response.message.content
print(raw)
print("---")
order = json.loads(raw)
print(order)
