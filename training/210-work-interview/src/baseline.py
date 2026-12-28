import pandas as pd

orders = pd.read_csv("data/orders.csv")
total = len(orders)
orders["day"] = orders["received"].str[:10]
per_day = orders["day"].value_counts()

missing = orders[orders["asked_again"] >= 1]
complete = orders[orders["asked_again"] == 0]
big = orders[orders["qty"] > 30]
baker = orders[orders["baker_asked"] == 1]

print(f"기록: 4주, {total}건")
print(f"하루 평균 {total / 28:.1f}건, 가장 많은 날 {per_day.max()}건")
print(f"첫 답장까지 가운데 값 {orders['first_reply_min'].median():.0f}분")
print(f"다시 물은 주문 {len(missing)}건 / {total}건 ({len(missing) / total:.0%})")
print(f"  두 번 이상 물은 주문 {(orders['asked_again'] >= 2).sum()}건")
print("확정까지 가운데 값")
print(f"  한 번에 다 적힌 주문 {complete['confirm_min'].median():.0f}분")
print(f"  다시 물은 주문 {missing['confirm_min'].median():.0f}분")
print(f"30개가 넘는 주문 {len(big)}건")
print(f"제빵 담당이 다시 물은 주문 {len(baker)}건 / {total}건 ({len(baker) / total:.0%})")
