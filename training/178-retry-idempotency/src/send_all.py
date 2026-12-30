import json

import psycopg

from send_order import send

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"


def keep(key, order, reason, tries):
    """201을 받지 못한 주문을 dead_letter 테이블에 남겨요. 같은 키가 이미 있으면 이유와 횟수만 고쳐요."""
    with psycopg.connect(DSN) as conn:
        conn.execute(
            """
            INSERT INTO dead_letter (idem_key, body, reason, tries)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (idem_key) DO UPDATE
            SET reason = excluded.reason, tries = dead_letter.tries + excluded.tries
            """,
            (key, json.dumps(order), reason, tries),
        )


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
