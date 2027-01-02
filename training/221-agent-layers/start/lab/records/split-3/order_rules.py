MIN_QTY = 1
MAX_QTY = 10
MENU_MAX_QTY = {"모카": 3}


class OrderError(Exception):
    pass


def check_order(menu, menu_id, qty):
    if menu is None:
        raise OrderError(f"{menu_id}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise OrderError(f"{menu['name']}는 품절이에요")
    limit = MENU_MAX_QTY.get(menu["name"])
    if limit is not None and qty > limit:
        raise OrderError(f"{menu['name']}는 한 번에 {limit}잔까지예요")
    if not MIN_QTY <= qty <= MAX_QTY:
        raise OrderError(f"한 번에 {MIN_QTY}잔부터 {MAX_QTY}잔까지 주문할 수 있어요")
