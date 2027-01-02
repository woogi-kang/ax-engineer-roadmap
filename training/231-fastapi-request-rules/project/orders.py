from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query

from auth import CurrentUser, get_admin
from db import ORDER_COLS, PRODUCT_COLS, Conn
from errors import ShopError
from jobs import add_job
from models import Order, OrderFilter, OrderIn, OrderLine, OrderPatch, Page

router = APIRouter(prefix="/orders", tags=["주문"])
LINES = f"""
SELECT {ORDER_COLS}, products.name AS product_name
FROM orders JOIN products ON products.id = orders.product_id
"""


def find_mine(order_id, user, conn):
    sql = f"SELECT {ORDER_COLS}, user_id FROM orders WHERE id = %s"
    order = conn.execute(sql, (order_id,)).fetchone()
    if order is None or (order["user_id"] != user["id"] and not user["is_admin"]):
        raise ShopError(404, "NO_ORDER", f"{order_id}번 주문은 없어요")
    return order


@router.get("")
def read_orders(
    filters: Annotated[OrderFilter, Query()], user: CurrentUser, conn: Conn
) -> Page[OrderLine]:
    rules, values = ["orders.id < %s"], [filters.before]
    if not user["is_admin"]:
        rules.append("orders.user_id = %s")
        values.append(user["id"])
    if filters.status is not None:
        rules.append("orders.status = %s")
        values.append(filters.status)
    sql = f"{LINES} WHERE {' AND '.join(rules)} ORDER BY orders.id DESC LIMIT %s"
    rows = conn.execute(sql, (*values, filters.limit + 1)).fetchall()
    orders = rows[: filters.limit]
    next_before = orders[-1]["id"] if len(rows) > filters.limit else None
    return {"items": orders, "next_before": next_before}


@router.post("", status_code=201, responses={409: {"description": "그사이 품절된 상품"}})
def create_order(
    order: OrderIn,
    tasks: BackgroundTasks,
    user: CurrentUser,
    conn: Conn,
) -> Order:
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE id = %s"
    product = conn.execute(sql, (order.product_id,)).fetchone()
    if product is None:
        raise ShopError(400, "NO_PRODUCT", f"{order.product_id}번 상품은 없어요")
    if product["sold_out"]:
        raise ShopError(409, "SOLD_OUT", f"{product['name']} 상품은 품절이에요")
    sql = f"""
    INSERT INTO orders (product_id, user_id, qty, unit_price) VALUES (%s, %s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    saved = conn.execute(sql, (order.product_id, user["id"], order.qty, product["price"])).fetchone()
    tasks.add_task(add_job, "receipt", saved["id"])
    return saved


@router.get("/{order_id}")
def read_order(order_id: int, user: CurrentUser, conn: Conn) -> Order:
    return find_mine(order_id, user, conn)


@router.delete("/{order_id}", status_code=204)
def cancel_order(order_id: int, user: CurrentUser, conn: Conn):
    find_mine(order_id, user, conn)
    sql = "DELETE FROM orders WHERE id = %s AND status = '접수' RETURNING id"
    if conn.execute(sql, (order_id,)).fetchone() is None:
        raise ShopError(409, "ORDER_DONE", "이미 완료된 주문은 취소할 수 없어요")


@router.patch("/{order_id}", dependencies=[Depends(get_admin)])
def change_status(order_id: int, body: OrderPatch, conn: Conn) -> Order:
    sql = f"UPDATE orders SET status = %s WHERE id = %s RETURNING {ORDER_COLS}"
    order = conn.execute(sql, (body.status, order_id)).fetchone()
    if order is None:
        raise ShopError(404, "NO_ORDER", f"{order_id}번 주문은 없어요")
    return order
