from db import MENU_COLS, ORDER_COLS, USER_COLS


def find_menu(conn, menu_id):
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    return conn.execute(sql, (menu_id,)).fetchone()


def find_user(conn, user_id):
    sql = f"SELECT {USER_COLS} FROM users WHERE id = %s"
    return conn.execute(sql, (user_id,)).fetchone()


def add_order(conn, menu_id, user_id, qty):
    sql = f"""
    INSERT INTO orders (menu_id, user_id, qty) VALUES (%s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (menu_id, user_id, qty)).fetchone()


def list_orders(conn, user_id=None):
    if user_id is None:
        return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id = %s ORDER BY id"
    return conn.execute(sql, (user_id,)).fetchall()


def set_status(conn, order_id, status):
    sql = f"UPDATE orders SET status = %s WHERE id = %s RETURNING {ORDER_COLS}"
    return conn.execute(sql, (status, order_id)).fetchone()
