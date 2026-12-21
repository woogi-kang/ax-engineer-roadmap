import json

import ollama

MODEL = "qwen3:4b"

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": "라떼 두 잔이랑 레몬 에이드 하나 주문을 JSON으로 정리해 주세요."}],
    think=False,
    options={"temperature": 0, "seed": 7},
)
raw = response.message.content
print(raw)
print("---")
order = json.loads(raw)
print(order)
