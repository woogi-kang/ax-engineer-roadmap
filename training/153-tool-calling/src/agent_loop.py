import ollama

from cafe_tools import TOOLS

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def run(question: str, max_steps: int = 5) -> str:
    messages = [{"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        response = ollama.chat(
            model=MODEL,
            messages=messages,
            tools=list(TOOLS.values()),
            options={"temperature": 0, "seed": 7},
        )
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content  # 도구를 더 안 부르면 그게 최종 답이에요.
        for call in response.message.tool_calls:
            name = call.function.name
            args = call.function.arguments
            if name not in TOOLS:
                result = f"{name}이라는 도구는 없어요."
            else:
                result = TOOLS[name](**args)
            print(f"  [{step}단계] {name}({args}) → {result}")
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "도구를 너무 많이 불러서 멈췄어요."


if __name__ == "__main__":
    questions = [
        "라떼 두 잔이면 얼마예요?",
        "토요일엔 몇 시까지 해요? 레몬 에이드 가격도 알려 주세요.",
        "녹차 라떼 있어요?",
        "안녕하세요!",
    ]
    for question in questions:
        print("질문:", question)
        print("답:", run(question))
        print()
