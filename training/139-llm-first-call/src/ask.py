import ollama

MODEL = "qwen3:4b"


def ask(question: str, temperature: float = 0.7) -> str:
    """질문 하나를 보내고 답 글자만 돌려줘요. 토큰 수와 걸린 시간은 화면에 찍어요."""
    try:
        response = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": question}],
            think=False,
            options={"temperature": temperature},
        )
    except ConnectionError:
        return "Ollama 서버가 꺼져 있어요. 서버를 켜고 다시 실행해 주세요."
    except ollama.ResponseError as error:
        return f"모델이 요청을 받지 못했어요: {error.error}"

    seconds = response.total_duration / 1_000_000_000
    print(f"[읽은 토큰 {response.prompt_eval_count} · 쓴 토큰 {response.eval_count} · {seconds:.1f}초]")
    return response.message.content


if __name__ == "__main__":
    menus = ["아메리카노", "바닐라 라떼", "레몬 에이드"]
    for menu in menus:
        print(menu)
        print(ask(f"{menu}를 메뉴판에 쓸 한 줄 소개로 써 주세요. 20자 안으로요.", temperature=0))
        print()
