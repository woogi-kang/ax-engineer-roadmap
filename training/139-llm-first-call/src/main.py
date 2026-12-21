import ollama

MODEL = "qwen3:4b"

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}],
    think=False,
)

print(response.message.content)
