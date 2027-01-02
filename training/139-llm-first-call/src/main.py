import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}],
)

print(response.message.content)
