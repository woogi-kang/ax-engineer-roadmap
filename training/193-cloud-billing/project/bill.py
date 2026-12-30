"""가상의 청구서를 큰 금액부터 보여 줘요. 지울 이름을 뒤에 적으면 그만큼 뺀 합계도 내요.

    python3 bill.py
    python3 bill.py 이름 이름
"""
import csv
import sys

rows = list(csv.DictReader(open("bill.csv", encoding="utf-8")))
for row in rows:
    row["금액"] = float(row["사용량"]) * float(row["단가"])

total = sum(row["금액"] for row in rows)
for row in sorted(rows, key=lambda row: -row["금액"]):
    print(f"${row['금액']:6.2f}  {row['기능']} | {row['이름']} | {row['상태']}")
print(f"${total:6.2f}  합계")

if sys.argv[1:]:
    left = sum(row["금액"] for row in rows if row["이름"] not in sys.argv[1:])
    print(f"${left:6.2f}  {', '.join(sys.argv[1:])}을(를) 지운 뒤")
