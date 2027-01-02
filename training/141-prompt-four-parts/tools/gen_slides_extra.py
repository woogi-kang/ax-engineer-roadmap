"""141강 슬라이드에만 쓰는 실제 출력을 받아요. README에 싣는 답은 gen_responses.py가 받고, 파일 번호가 달라서 서로 덮어쓰지 않아요.

    uv run --with ollama tools/gen_slides_extra.py

src/reviews.py의 REVIEWS, prompt_v1(), classify()를 그대로 쓰고, 결과는 tools/out/141-03.txt~141-06.txt에 저장해요.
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


# 1. 1번 프롬프트에서 [출력 형식]만 뺀 것
def prompt_no_format(review: str) -> str:
    return prompt_v1(review).split("\n\n[출력 형식]")[0]


rows = []
for review in REVIEWS:
    rows.append(f"리뷰: {review}\n{classify(prompt_no_format(review))}\n")
save("141-03", "\n".join(rows))

# 2. 네 부분으로 나눠 쓴 상품 소개 프롬프트
PRODUCT = """[역할]
당신은 온라인 문구 쇼핑몰의 상품 소개 글을 쓰는 담당이에요.

[지시]
아래 상품을 처음 보는 고객에게 소개하는 글을 써요. 재료에 없는 내용은 지어내지 말아요.

[자료]
<product>
이름: 한지 스프링노트
재료: 한지 표지, 재생 종이 속지, 플라스틱 링, 무명 책갈피 끈
가격: 5,500원
</product>

[출력 형식]
해요체 한 문장, 30자 안으로. 다른 말은 쓰지 마세요."""
save("141-04", classify(PRODUCT))

# 3. 네 부분으로 나눠 쓴 공지 다듬기 프롬프트
NOTICE = """[역할]
당신은 쇼핑몰 관리자의 공지 문장을 다듬는 담당이에요.

[지시]
아래 메모를 고객에게 보여 줄 공지로 바꿔요. 날짜와 시간은 메모 그대로 둬요.

[자료]
<memo>
12/24 서버 점검 오후 2~4시 결제 안됨 상품 보기랑 장바구니는 됨
</memo>

[출력 형식]
해요체 두 문장. 다른 말은 쓰지 마세요."""
save("141-05", classify(NOTICE))

# 4. 역할과 지시는 system 메시지로, 자료와 출력 형식은 user 메시지로 보내기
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
