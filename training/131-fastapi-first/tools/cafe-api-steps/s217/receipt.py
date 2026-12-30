import httpx2

from db import connect
from settings import settings

SQL = """
SELECT menus.name, orders.qty, menus.price * orders.qty AS total
FROM orders JOIN menus ON menus.id = orders.menu_id
WHERE orders.id = %s
"""


def send_receipt(order_id):
    with connect() as conn:
        order = conn.execute(SQL, (order_id,)).fetchone()
    text = f"{order_id}번 주문 {order['name']} {order['qty']}잔 {order['total']}원"
    res = httpx2.post(
        settings.mail_url,
        json={"text": text},
        headers={"Idempotency-Key": f"receipt-{order_id}"},
        timeout=10,
    )
    res.raise_for_status()
    return text
