from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query

from auth import get_admin, get_user
from db import PRODUCT_COLS, ORDER_COLS, get_conn
from jobs import add_job
from models import Order, OrderIn, OrderLine, OrderPatch, Page

router = APIRouter(prefix="/orders", tags=["주문"])
LAST_ID = 2_147_483_647
LINES = f"""
SELECT {ORDER_COLS}, products.name AS "productName"
FROM orders JOIN products ON products.id = orders.product_id
"""


def find_mine(order_id, user, conn):
    sql = f"SELECT {ORDER_COLS}, user_id FROM orders WHERE id = %s"
    order = conn.execute(sql, (order_id,)).fetchone()
    if order is None or (order["user_id"] != user["id"] and not user["isAdmin"]):
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order


@router.get("")
def read_orders(
    limit: int = Query(default=20, ge=1, le=100),
    before: int = LAST_ID,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> Page[OrderLine]:
    if user["isAdmin"]:
        sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"
        rows = conn.execute(sql, (before, limit + 1)).fetchall()
    else:
        sql = f"{LINES} WHERE orders.user_id = %s AND orders.id < %s ORDER BY orders.id DESC LIMIT %s"
        rows = conn.execute(sql, (user["id"], before, limit + 1)).fetchall()
    orders = rows[:limit]
    next_before = orders[-1]["id"] if len(rows) > limit else None
    return {"items": orders, "nextBefore": next_before}


@router.post("", status_code=201, responses={409: {"description": "그사이 품절된 상품"}})
def create_order(
    order: OrderIn,
    tasks: BackgroundTasks,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> Order:
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE id = %s"
    product = conn.execute(sql, (order.productId,)).fetchone()
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product["soldOut"]:
        raise HTTPException(status_code=409, detail=f"{product['name']} 상품은 품절이에요")
    sql = f"""
    INSERT INTO orders (product_id, user_id, qty, unit_price) VALUES (%s, %s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    saved = conn.execute(sql, (order.productId, user["id"], order.qty, product["price"])).fetchone()
    tasks.add_task(add_job, "receipt", saved["id"])
    return saved


@router.get("/{order_id}")
def read_order(
    order_id: int, user=Depends(get_user), conn=Depends(get_conn, scope="function")
) -> Order:
    return find_mine(order_id, user, conn)


@router.delete("/{order_id}", status_code=204)
def cancel_order(
    order_id: int, user=Depends(get_user), conn=Depends(get_conn, scope="function")
):
    find_mine(order_id, user, conn)
    sql = "DELETE FROM orders WHERE id = %s AND status = '접수' RETURNING id"
    if conn.execute(sql, (order_id,)).fetchone() is None:
        raise HTTPException(status_code=409, detail="이미 완료된 주문은 취소할 수 없어요")


@router.patch("/{order_id}", dependencies=[Depends(get_admin)])
def change_status(
    order_id: int, body: OrderPatch, conn=Depends(get_conn, scope="function")
) -> Order:
    sql = f"UPDATE orders SET status = %s WHERE id = %s RETURNING {ORDER_COLS}"
    order = conn.execute(sql, (body.status, order_id)).fetchone()
    if order is None:
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order
