def save_order(conn, key, menu_id, qty):
    """주문을 저장하고 (상태 코드, 돌려줄 내용)을 돌려줘요."""
    row = conn.execute(
        "INSERT INTO cafe_order (menu_id, qty) VALUES (%s, %s) RETURNING id",
        (menu_id, qty),
    ).fetchone()
    return 201, {"id": row[0], "menuId": menu_id, "qty": qty}
