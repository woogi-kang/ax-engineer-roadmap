from usage import LOG, PRICES, ask, cost

REVIEWS = [
    "직원분이 친절해요!", "주문하고 20분을 기다렸어요.", "라떼는 고소한데 자리가 너무 좁아요.",
    "케이크가 맛있어서 또 왔어요.", "가격이 좀 비싸네요.",
]
CLASSIFY = "카페 리뷰를 좋음, 나쁨, 섞임 중 한 낱말로만 답해요."
REPLY = "당신은 '우리 카페' 사장님이에요. 리뷰에 답글을 써요."

for review in REVIEWS:
    ask(CLASSIFY, review, "분류")
ask(REPLY, REVIEWS[1], "답글")

print(f"{'일':<4} {'입력':>5} {'출력':>5} {'초':>6}")
for row in LOG:
    print(f"{row['label']:<4} {row['input']:>5} {row['output']:>5} {row['seconds']:>6.1f}")

total_in = sum(row["input"] for row in LOG)
total_out = sum(row["output"] for row in LOG)
print(f"합계 입력 {total_in}토큰, 출력 {total_out}토큰")
print()
print("하루에 이 묶음을 1만 번 돌린다면(달러):")
for model in PRICES:
    print(f"  {model:<10} {cost(total_in, total_out, model) * 10_000:>8.2f}")
