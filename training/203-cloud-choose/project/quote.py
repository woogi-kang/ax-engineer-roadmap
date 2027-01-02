"""prices.json의 단가로 한 달 견적을 내요.

    python3 quote.py plan-server.json
"""
import json
import sys
from datetime import date

prices = json.load(open("prices.json", encoding="utf-8"))
plan = json.load(open(sys.argv[1], encoding="utf-8"))
rows = {row["key"]: row for row in prices["rows"]}

print(plan["title"])
for cloud in ("aws", "gcp"):
    print(f"\n[{cloud.upper()}]")
    total = 0
    for key, amount in plan.get("use") or plan[cloud]:
        item = rows[key][cloud]
        cost = item["usd"] * amount
        total += cost
        print(f"{item['name']}: {amount:,} {rows[key]['unit']} x ${item['usd']} = ${cost:.2f}")
    print(f"합계 ${total:.2f}")

days = (date.today() - date.fromisoformat(prices["checked"])).days
print(f"\n단가 확인한 날 {prices['checked']}, {prices['region']}")
if days > 90:
    print(f"확인한 지 {days}일이 지났어요. 공식 가격표를 다시 보세요.")
