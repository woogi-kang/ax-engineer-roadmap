"""두 모델의 벡터가 섞이면 검색이 얼마나 틀리는지 재요. 먼저 두 모델로 sync.py를 실행해 둬요."""

from pgvector import Vector

from common import connect, embed

OLD, NEW = "qwen3-embedding:0.6b", "mxbai-embed-large"
ASKS = [
    ("산 물건 며칠 안에 반품할 수 있어요?", "refund.md#1"),
    ("볼펜 포장을 뜯었는데 반품돼요?", "refund.md#2"),
    ("환불한 돈은 언제 들어와요?", "refund.md#3"),
    ("오늘 주문하면 언제 와요?", "shipping.md#2"),
    ("제주도는 배송비를 더 내요?", "shipping.md#3"),
    ("일요일에 문의하면 답은 언제 와요?", "contact.md#2"),
    ("주문 번호는 어디서 봐요?", "contact.md#3"),
    ("적립금 몇 퍼센트 줘요?", "member.md#1"),
    ("포인트 유효 기간이 있어요?", "member.md#2"),
    ("생일 쿠폰 있어요?", "member.md#3"),
    ("선물용으로 싸 줄 수 있어요?", "gift-wrap.md#1"),
    ("선물 포장한 것도 환불돼요?", "gift-wrap.md#2"),
]
VISIBLE = "scope = '고객' AND starts_on <= '2026-12-31'"
CASES = {
    "모두 옛 모델": (OLD, f"model = '{OLD}'"),
    "모두 새 모델": (NEW, f"model = '{NEW}'"),
    "색인은 옛 모델, 질문만 새 모델": (NEW, f"model = '{OLD}'"),
    "번호가 홀수인 조각만 새 모델": (OLD, f"model = CASE WHEN no %% 2 = 1 THEN '{NEW}' ELSE '{OLD}' END"),
}

with connect() as conn:
    for name, (model, where) in CASES.items():
        top1 = top3 = 0
        for question, right in ASKS:
            rows = conn.execute(
                f"SELECT doc || '#' || no FROM help_chunks WHERE {where} AND {VISIBLE} ORDER BY embedding <=> %s LIMIT 3",
                (Vector(embed([question], model)[0]),),
            ).fetchall()
            found = [row[0] for row in rows]
            top1 += found[0] == right
            top3 += right in found
        print(f"{name}: 1등 {top1}/{len(ASKS)}, 3등 안 {top3}/{len(ASKS)}")
