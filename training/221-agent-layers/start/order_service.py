import order_store
from jobs import add_job
from order_rules import check_order


def place_order(conn, later, user_id, menu_id, qty):
    menu = order_store.find_menu(conn, menu_id)
    check_order(menu, menu_id, qty)
    order = order_store.add_order(conn, menu_id, user_id, qty)
    later(add_job, "receipt", order["id"])
    return order
