"""메뉴 설명이 카드 한 장에 하나씩 흩어져 있을 때, 조각 몇 개로 메뉴를 몇 개까지 볼 수 있는지 세요.

모델과 데이터베이스는 쓰지 않아요. 찾기가 완벽해서 우유가 든 카드만 앞에 온다고 쳐요.
카드는 연습용으로 지은 메뉴예요.
"""

CARDS = {
    "라떼": ["에스프레소", "우유"],
    "바닐라 라떼": ["에스프레소", "우유", "바닐라 시럽"],
    "카페 모카": ["에스프레소", "우유", "초콜릿"],
    "밀크티": ["홍차", "우유"],
    "딸기 스무디": ["딸기", "우유"],
    "고구마 라떼": ["고구마", "우유"],
    "아메리카노": ["에스프레소"],
    "레몬 에이드": ["레몬", "탄산수"],
}

milk = [menu for menu, ingredients in CARDS.items() if "우유" in ingredients]

for k in (3, 5):
    found = milk[:k]
    print(f"조각 {k}개를 넘기면: {len(found)}/{len(milk)}개 ({', '.join(found)})")

facts = [(menu, "들어감", item) for menu, ingredients in CARDS.items() for item in ingredients]
found = [menu for menu, relation, item in facts if item == "우유"]
print(f"사실에서 꺼내면: {len(found)}/{len(milk)}개 ({', '.join(found)})")
