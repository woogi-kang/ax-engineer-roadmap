import json

import psycopg

from send_order import send

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"


# 해설 6단계에서 여기에 keep을 적어요


if __name__ == "__main__":
    with open("orders.json", encoding="utf-8") as f:
        orders = json.load(f)
    for row in orders:
        order = {"productId": row["productId"], "qty": row["qty"]}
        print(row["key"], order)
        status, text, tries = send(row["key"], order)
        if status != 201:
            keep(row["key"], order, f"{status} {text}", tries)
            print("  dead_letter에 남겼어요")
