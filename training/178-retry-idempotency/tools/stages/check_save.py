def save_order(conn, key, menu_id, qty):
    row = conn.execute(
        "SELECT id FROM cafe_order WHERE idem_key = %s", (key,)
    ).fetchone()
    if row is None:
        row = conn.execute(
            "INSERT INTO cafe_order (idem_key, menu_id, qty)"
            " VALUES (%s, %s, %s) RETURNING id",
            (key, menu_id, qty),
        ).fetchone()
    return 201, {"id": row[0], "menuId": menu_id, "qty": qty}
