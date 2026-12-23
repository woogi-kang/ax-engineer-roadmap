import json

import psycopg

from send_all import DSN
from send_order import send

with psycopg.connect(DSN) as conn:
    rows = conn.execute(
        "SELECT id, idem_key, body FROM dead_letter WHERE resent_at IS NULL ORDER BY id"
    ).fetchall()

if not rows:
    print("다시 보낼 주문이 없어요")
for no, key, body in rows:
    print(f"dead_letter {no}번 {key} {body}")
    status, text, tries = send(key, json.loads(body))
    with psycopg.connect(DSN) as conn:
        if status == 201:
            conn.execute("UPDATE dead_letter SET resent_at = now() WHERE id = %s", (no,))
        else:
            conn.execute(
                "UPDATE dead_letter SET reason = %s, tries = tries + %s WHERE id = %s",
                (f"{status} {text}", tries, no),
            )
