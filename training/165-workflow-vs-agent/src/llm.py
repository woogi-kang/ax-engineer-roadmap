import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
OPTIONS = {"temperature": 0, "seed": 7}


def ask(system: str, user: str, schema=None) -> str:
    """모델에 한 번 묻고 답 글자를 돌려줘요. schema를 주면 그 모양의 JSON으로 받아요."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        format=schema.model_json_schema() if schema else None,
        options=OPTIONS,
    )
    return response.message.content
