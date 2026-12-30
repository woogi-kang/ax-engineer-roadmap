from db import MENU_COLS, ORDER_COLS

ONCE_LIMITS = {"모카": 3}


class OrderRefused(Exception):
    pass


def place_order(conn, user_id, order):
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    menu = conn.execute(sql, (order.menuId,)).fetchone()
    if menu is None:
        raise OrderRefused(f"{order.menuId}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise OrderRefused(f"{menu['name']}는 품절이에요")
    limit = ONCE_LIMITS.get(menu["name"])
    if limit is not None and order.qty > limit:
        raise OrderRefused(f"{menu['name']}는 한 번에 {limit}잔까지예요")
    sql = f"""
    INSERT INTO orders (menu_id, user_id, qty) VALUES (%s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (order.menuId, user_id, order.qty)).fetchone()
