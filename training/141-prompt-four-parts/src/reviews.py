import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"

REVIEWS = [
    "스프링노트는 튼튼한데 배송이 너무 느려요.",
    "상담원분이 친절하고 볼펜이 부드러워서 또 살게요!",
    "주문하고 일주일을 기다렸어요.",
    "그냥 무난했어요.",
    "형광펜이 흐리지만 노트 종이가 좋아서 괜찮았어요.",
]


def prompt_v0(review: str) -> str:
    # 0번: 한 줄로 대충 묻기
    return f"이 리뷰 어때요? {review}"


def prompt_v1(review: str) -> str:
    # 1번: 역할, 지시, 자료, 출력 형식으로 나눠 쓰기
    return f"""[역할]
당신은 쇼핑몰 관리자를 돕는 리뷰 정리 담당이에요.

[지시]
고객 리뷰를 읽고 좋음, 나쁨, 섞임 중 하나로 나누고, 그렇게 본 이유를 낱말 두 개 안으로 적어요.

[자료]
<review>
{review}
</review>

[출력 형식]
분류: (좋음|나쁨|섞임)
이유: (낱말 1~2개)"""


EXAMPLES = """[예시]
<review>종이는 좋은데 너무 비싸요.</review>
분류: 섞임
이유: 종이, 가격

<review>상자가 찌그러진 채로 왔어요.</review>
분류: 나쁨
이유: 상자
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
