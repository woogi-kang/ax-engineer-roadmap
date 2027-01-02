def save_order(conn, key, product_id, qty):
    row = conn.execute(
        "SELECT id FROM shop_order WHERE idem_key = %s", (key,)
    ).fetchone()
    if row is None:
        row = conn.execute(
            "INSERT INTO shop_order (idem_key, product_id, qty)"
            " VALUES (%s, %s, %s) RETURNING id",
            (key, product_id, qty),
        ).fetchone()
    return 201, {"id": row[0], "productId": product_id, "qty": qty}
