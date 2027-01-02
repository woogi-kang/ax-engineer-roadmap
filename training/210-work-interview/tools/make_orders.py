"""Writes data/orders.csv: four weeks of made-up group orders (2026-02-09 ~ 2026-03-08). Same seed, same file.

The numbers are built to disagree a little with what the manager remembers (src/manager_card.md):
"three or four a day", "missing details now and then", "over 30 once or twice a month".
"""
import csv
import random
import sys
from datetime import datetime, timedelta

random.seed(210)
PRODUCTS = ["형광펜", "스프링노트", "볼펜", "엽서", "바인더", "지우개", "스탬프"]
PER_DAY = [2, 3, 3, 4, 7, 6, 2]  # 월 ~ 일
rows = []
n = 0
for d in range(28):
    day = datetime(2026, 2, 9) + timedelta(days=d)
    count = max(1, PER_DAY[day.weekday()] + random.choice([-1, 0, 0, 1]))
    for got in sorted(day.replace(hour=random.randint(9, 19), minute=random.randint(0, 59)) for _ in range(count)):
        n += 1
        product = random.choice(PRODUCTS)
        qty = random.choice([1, 1, 2]) if product == "스탬프" else random.choice([8, 10, 12, 15, 15, 20, 20, 24, 25, 30])
        big = product != "스탬프" and random.random() < 0.11
        if big:
            qty = random.choice([35, 40, 45, 60, 80])
        asked = random.choices([0, 1, 2, 3], [58, 25, 13, 4])[0]
        first = random.randint(2, 16)
        confirm = first + sum(random.randint(45, 210) for _ in range(asked)) + (random.randint(60, 240) if big else 0)
        reread = 1 if random.random() < 0.19 else 0
        rows.append([n, got.strftime("%Y-%m-%d %H:%M"), product, qty, first, asked, confirm, reread])
with open(sys.argv[1], "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["no", "received", "product", "qty", "first_reply_min", "asked_again", "confirm_min", "maker_asked"])
    w.writerows(rows)
print(len(rows), "orders")
