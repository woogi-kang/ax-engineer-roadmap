"""상품 설명이 카드 한 장에 하나씩 흩어져 있을 때, 조각 몇 개로 상품을 몇 개까지 볼 수 있는지 세요.

모델과 데이터베이스는 쓰지 않아요. 찾기가 완벽해서 니켈이 든 카드만 앞에 온다고 가정해요.
카드는 연습용으로 지은 상품이에요.
"""

CARDS = {
    "스프링노트": ["종이", "니켈"],
    "바인더": ["종이", "니켈", "플라스틱"],
    "금속 필통": ["철", "니켈", "스펀지"],
    "책갈피": ["황동", "니켈"],
    "집게": ["철", "니켈"],
    "금속 자": ["철", "니켈"],
    "형광펜": ["플라스틱"],
    "볼펜": ["플라스틱", "잉크"],
}

nickel = [product for product, materials in CARDS.items() if "니켈" in materials]

for k in (3, 5):
    found = nickel[:k]
    print(f"조각 {k}개를 넘기면: {len(found)}/{len(nickel)}개 ({', '.join(found)})")

facts = [(product, "들어감", item) for product, materials in CARDS.items() for item in materials]
found = [product for product, relation, item in facts if item == "니켈"]
print(f"사실에서 꺼내면: {len(found)}/{len(nickel)}개 ({', '.join(found)})")
