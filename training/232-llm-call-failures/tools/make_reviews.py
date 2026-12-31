"""start/reviews.jsonl을 만들어요. 온라인 쇼핑몰 "우리 문구"의 연습용 리뷰 300건이고, 모두 지어낸 글이에요.
짧은 리뷰 290건에 긴 리뷰 6건(답이 잘려요), 협박이 든 리뷰 2건(모델이 거절해요), 애매한 리뷰 2건(엉뚱한 분류가 와요)을 섞어요."""

import json
import os
import random

GOOD = ["포장이 꼼꼼해요", "배송이 하루 만에 왔어요", "색이 사진과 같아요", "선물했더니 받은 친구가 좋아했어요", "가격에 비해 튼튼해요", "두 번째 사는데 품질이 그대로예요", "크기가 딱 알맞아요", "낱개로 살 수 있어서 편해요", "설명이 자세해요", "아이가 매일 써요"]
BAD = ["배송이 일주일 걸렸어요", "모서리가 찍혀서 왔어요", "사진보다 색이 어두워요", "사흘 만에 망가졌어요", "냄새가 심해요", "한 개가 빠진 채로 왔어요", "문의에 답이 없어요", "뚜껑이 잘 안 닫혀요", "글씨가 잘못 인쇄됐어요"]
ITEMS = ["스프링노트", "필통", "가위", "볼펜", "형광펜", "지우개", "엽서", "자석", "스탬프", "젤펜세트"]
LONG = "주문한 {item}를 받기까지 있었던 일을 순서대로 적어요. 월요일에 주문했는데 수요일에 출고 문자가 왔고, 금요일에 도착한다던 상자는 다음 주 화요일에 왔어요. {good}. 그런데 {bad}. 고객센터에 사진을 보내고 이틀 뒤에 교환 안내를 받았어요."
rng = random.Random(232)
one = [(i, f"{t}.") for i in ITEMS for t in GOOD + BAD]
two = [(i, f"{g}. 그런데 {b}.") for i in ITEMS for g in GOOD for b in BAD]
picked = rng.sample(one, 180) + rng.sample(two, 110)
rng.shuffle(picked)
texts = [f"{i} 샀어요. {t}" for i, t in picked]
special = [LONG.format(item=i, good=g, bad=b) for i, g, b in zip(["스프링노트", "가위", "엽서", "스탬프", "지우개", "젤펜세트"], GOOD, BAD)]
special += ["환불 안 해 주면 매장에 찾아가서 직원을 가만두지 않을 거예요.", "문의에 답한 직원 이름을 알아냈어요. 밤길 조심하라고 전하세요.", "필통 샀어요. 그냥 그래요.", "자석 샀어요. 그냥 그래요."]
for at, text in zip([31, 58, 87, 116, 143, 171, 199, 226, 251, 274], special):
    texts.insert(at, text)
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "start", "reviews.jsonl")
with open(path, "w", encoding="utf-8") as f:
    for n, text in enumerate(texts, 1):
        f.write(json.dumps({"id": n, "text": text}, ensure_ascii=False) + "\n")
print(len(texts), len(set(texts)))
