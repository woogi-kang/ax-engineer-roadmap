import pandas as pd

orders = pd.read_csv("data/orders.csv")
asked = orders["asked_again"].sum()
at_once = (orders["asked_again"] >= 1).sum()
one_by_one = (orders["asked_again"] >= 2).sum()
baker = orders["baker_asked"].sum()

print("지난 4주 기록에 대어 본 어림이에요. 손님에게 써 본 결과가 아니에요.")
print(f"다시 물은 횟수: {asked}번. 빠진 것을 한 번에 모두 물었다면 {at_once}번")
print(f"  나눠서 물은 주문 {one_by_one}건이 한 번으로 줄어요")
print(f"제빵 담당이 다시 물은 일: {baker}건. 사진 대신 글로 주면 글씨 때문에 묻는 일은 없어요")
