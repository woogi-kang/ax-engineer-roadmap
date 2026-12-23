def save_order(conn, key, menu_id, qty):
    """주문을 저장하고 (상태 코드, 돌려줄 내용)을 돌려줘요. 같은 키는 한 번만 저장해요."""
    if not key:
        return 400, {"error": "Idempotency-Key가 빠졌어요"}
    row = conn.execute(
        """
        INSERT INTO cafe_order (idem_key, menu_id, qty)
        VALUES (%s, %s, %s)
        ON CONFLICT (idem_key) DO NOTHING
        RETURNING id
        """,
        (key, menu_id, qty),
    ).fetchone()
    if row is None:
        row = conn.execute(
            "SELECT id, menu_id, qty FROM cafe_order WHERE idem_key = %s", (key,)
        ).fetchone()
        if (row[1], row[2]) != (menu_id, qty):
            return 422, {"error": "이 키로 받은 주문과 내용이 달라요"}
    return 201, {"id": row[0], "menuId": menu_id, "qty": qty}
