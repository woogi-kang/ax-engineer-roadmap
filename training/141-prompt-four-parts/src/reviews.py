import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"

REVIEWS = [
    "라떼는 고소한데 자리가 너무 좁아요.",
    "직원분이 친절하고 레몬 에이드가 상큼해서 또 올게요!",
    "주문하고 20분을 기다렸어요.",
    "그냥 무난했어요.",
    "아메리카노가 쓰지만 빵이 맛있어서 괜찮았어요.",
]


def prompt_v0(review: str) -> str:
    # 0번: 한 줄로 대충 묻기
    return f"이 리뷰 어때요? {review}"


def prompt_v1(review: str) -> str:
    # 1번: 네 칸(역할, 지시, 자료, 출력 형식)으로 나눠 쓰기
    return f"""[역할]
당신은 카페 사장님을 돕는 리뷰 정리 담당이에요.

[지시]
손님 리뷰를 읽고 좋음, 나쁨, 섞임 중 하나로 나누고, 그렇게 본 까닭을 낱말 두 개 안으로 적어요.

[자료]
<review>
{review}
</review>

[출력 형식]
분류: (좋음|나쁨|섞임)
까닭: (낱말 1~2개)"""


EXAMPLES = """[예시]
<review>커피는 맛있는데 너무 비싸요.</review>
분류: 섞임
까닭: 맛, 가격

<review>의자가 불편해서 금방 나왔어요.</review>
분류: 나쁨
까닭: 의자
"""


def prompt_v2(review: str) -> str:
    # 2번: 1번의 [자료] 앞에 예시 두 개를 더하기
    head, tail = prompt_v1(review).split("[자료]")
    return head + EXAMPLES + "\n[자료]" + tail


def classify(prompt: str) -> str:
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content.strip()


if __name__ == "__main__":
    versions = [("0번", prompt_v0), ("1번", prompt_v1), ("2번", prompt_v2)]
    for name, make_prompt in versions:
        print(f"===== 프롬프트 {name} =====")
        for review in REVIEWS:
            print(f"리뷰: {review}")
            print(classify(make_prompt(review)))
            print()
