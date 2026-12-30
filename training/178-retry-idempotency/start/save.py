def save_order(conn, key, product_id, qty):
    """주문을 저장하고 (상태 코드, 돌려줄 내용)을 돌려줘요."""
    row = conn.execute(
        "INSERT INTO shop_order (product_id, qty) VALUES (%s, %s) RETURNING id",
        (product_id, qty),
    ).fetchone()
    return 201, {"id": row[0], "productId": product_id, "qty": qty}
