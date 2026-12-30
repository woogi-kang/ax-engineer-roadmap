from db import MENU_COLS, ORDER_COLS
from models import OrderIn

MOCHA_MAX = 3


class OrderRefused(Exception):
    pass


def place_order(conn, order: OrderIn, user_id: int):
    """웹 주문과 전화 주문이 함께 써요. 영수증 작업은 커밋한 뒤에 부르는 쪽에서 맡겨요."""
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    menu = conn.execute(sql, (order.menuId,)).fetchone()
    if menu is None:
        raise OrderRefused(f"{order.menuId}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise OrderRefused(f"{menu['name']}는 품절이에요")
    if menu["name"] == "모카" and order.qty > MOCHA_MAX:
        raise OrderRefused(f"모카는 한 번에 {MOCHA_MAX}잔까지예요")
    sql = f"""
    INSERT INTO orders (menu_id, user_id, qty) VALUES (%s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (order.menuId, user_id, order.qty)).fetchone()
