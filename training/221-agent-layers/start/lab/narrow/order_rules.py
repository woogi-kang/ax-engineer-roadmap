MAX_QTY = 10


class OrderError(Exception):
    pass


def check_order(menu, menu_id):
    if menu is None:
        raise OrderError(f"{menu_id}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise OrderError(f"{menu['name']}는 품절이에요")
