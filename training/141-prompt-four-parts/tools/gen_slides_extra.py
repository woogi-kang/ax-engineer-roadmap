"""141강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬서 그 결과를 덮지 않아요.

    uv run --with ollama tools/gen_slides_extra.py

src/reviews.py의 REVIEWS, prompt_v1(), classify()를 그대로 불러 쓰고, 결과는 tools/out/141-03.txt~141-06.txt에 저장해요.
"""

import sys
from pathlib import Path

import ollama

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "src"))
from reviews import MODEL, REVIEWS, classify, prompt_v1  # noqa: E402


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


# 1. 1번 프롬프트에서 [출력 형식] 칸만 뺀 것
def prompt_no_format(review: str) -> str:
    return prompt_v1(review).split("\n\n[출력 형식]")[0]


rows = []
for review in REVIEWS:
    rows.append(f"리뷰: {review}\n{classify(prompt_no_format(review))}\n")
save("141-03", "\n".join(rows))

# 2. 네 칸으로 쓴 메뉴 소개 문구
MENU = """[역할]
당신은 동네 카페의 메뉴판 문구를 쓰는 담당이에요.

[지시]
아래 메뉴를 처음 보는 손님에게 소개하는 문구를 써요. 재료에 없는 맛은 지어내지 말아요.

[자료]
<menu>
이름: 흑임자 라떼
재료: 우유, 에스프레소, 볶은 흑임자, 꿀
가격: 5,500원
</menu>

[출력 형식]
해요체 한 문장, 30자 안으로. 다른 말은 쓰지 마세요."""
save("141-04", classify(MENU))

# 3. 네 칸으로 다듬은 공지
NOTICE = """[역할]
당신은 카페 사장님의 공지 문장을 다듬는 담당이에요.

[지시]
아래 메모를 손님에게 붙일 공지로 바꿔요. 날짜와 시간은 메모 그대로 둬요.

[자료]
<memo>
12/24 기계 점검 오후 2~4시 커피 안됨 에이드랑 차는 됨
</memo>

[출력 형식]
해요체 두 문장. 다른 말은 쓰지 마세요."""
save("141-05", classify(NOTICE))

# 4. 역할과 지시는 system 규칙으로, 자료와 출력 형식은 user 말로
SYSTEM = prompt_v1("").split("\n\n[자료]")[0]


def classify_system(review: str) -> str:
    user = "[자료]\n<review>\n" + review + "\n</review>\n\n[출력 형식]" + prompt_v1("").split("[출력 형식]")[1]
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content.strip()


rows = []
for review in REVIEWS:
    rows.append(f"리뷰: {review}\n{classify_system(review)}\n")
save("141-06", "\n".join(rows))
