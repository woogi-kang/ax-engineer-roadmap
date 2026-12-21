import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
SYSTEM = "당신은 '우리 카페'의 주문 도우미예요. 메뉴는 아메리카노 4,000원, 라떼 4,500원, 레몬 에이드 5,000원뿐이에요. 해요체로 두 문장 안에 답해요."
KEEP = 6  # 시스템 규칙 말고 최근 몇 개의 말만 남길지


def trim(history: list[dict]) -> list[dict]:
    """맨 앞의 시스템 규칙은 두고, 그 뒤로는 최근 KEEP개만 남겨요."""
    return [history[0]] + history[1:][-KEEP:]


def talk(history: list[dict], text: str) -> str:
    history.append({"role": "user", "content": text})
    response = ollama.chat(
        model=MODEL,
        messages=trim(history),
        options={"temperature": 0, "seed": 7},
    )
    answer = response.message.content
    history.append({"role": "assistant", "content": answer})
    print(f"손님: {text}")
    print(f"도우미: {answer}")
    print(f"[이번에 읽은 토큰 {response.prompt_eval_count}]")
    print()
    return answer


if __name__ == "__main__":
    history = [{"role": "system", "content": SYSTEM}]
    talk(history, "안녕하세요, 저는 지민이에요. 라떼 두 잔 주세요.")
    talk(history, "하나는 레몬 에이드로 바꿀게요. 모두 얼마예요?")
    talk(history, "제 이름이 뭐였죠?")
