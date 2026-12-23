from openai import OpenAI

BASE_URL = "http://localhost:11434/v1"  # Ollama
MODEL = "cafe-guide"

client = OpenAI(base_url=BASE_URL, api_key="none")
response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "월요일에 가도 되나요?"}],
)
print(response.choices[0].message.content)
