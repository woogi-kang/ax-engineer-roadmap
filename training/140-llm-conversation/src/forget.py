import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def once(text: str) -> str:
    # 매번 새 리스트를 보내요. 앞에서 한 말은 들어 있지 않아요.
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": text}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content


print(once("안녕하세요, 저는 지민이에요."))
print("---")
print(once("제 이름이 뭐였죠?"))
