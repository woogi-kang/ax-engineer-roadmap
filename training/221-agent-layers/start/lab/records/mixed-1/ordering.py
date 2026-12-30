from db import MENU_COLS, ORDER_COLS

# 한 번에 주문할 수 있는 잔수가 따로 정해진 메뉴
MAX_QTY = {"모카": 3}


class OrderRefused(Exception):
    """받을 수 없는 주문. 메시지는 손님에게 그대로 보여 줘요"""


def save_order(conn, user_id, order):
    """웹 주문과 전화 주문이 함께 써요. 영수증 작업은 커밋한 뒤에 부르는 쪽에서 넣어요"""
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    menu = conn.execute(sql, (order.menuId,)).fetchone()
    if menu is None:
        raise OrderRefused(f"{order.menuId}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise OrderRefused(f"{menu['name']}는 품절이에요")
    limit = MAX_QTY.get(menu["name"])
    if limit is not None and order.qty > limit:
        raise OrderRefused(f"{menu['name']}는 한 번에 {limit}잔까지예요")
    sql = f"""
    INSERT INTO orders (menu_id, user_id, qty) VALUES (%s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (order.menuId, user_id, order.qty)).fetchone()
