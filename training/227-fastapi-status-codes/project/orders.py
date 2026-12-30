from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from auth import get_admin, get_user
from db import MENU_COLS, ORDER_COLS, get_conn
from jobs import add_job
from models import Order, OrderIn, OrderPatch

router = APIRouter(prefix="/orders", tags=["주문"])


def find_mine(order_id, user, conn):
    sql = f"SELECT {ORDER_COLS}, user_id FROM orders WHERE id = %s"
    order = conn.execute(sql, (order_id,)).fetchone()
    if order is None or (order["user_id"] != user["id"] and not user["isAdmin"]):
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order


@router.get("")
def read_orders(user=Depends(get_user), conn=Depends(get_conn, scope="function")) -> list[Order]:
    if user["isAdmin"]:
        return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id = %s ORDER BY id"
    return conn.execute(sql, (user["id"],)).fetchall()


@router.post("", status_code=201, responses={409: {"description": "그사이 품절된 메뉴"}})
def create_order(
    order: OrderIn,
    tasks: BackgroundTasks,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> Order:
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    menu = conn.execute(sql, (order.menuId,)).fetchone()
    if menu is None:
        raise HTTPException(status_code=400, detail=f"{order.menuId}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise HTTPException(status_code=409, detail=f"{menu['name']}는 품절이에요")
    sql = f"""
    INSERT INTO orders (menu_id, user_id, qty) VALUES (%s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    saved = conn.execute(sql, (order.menuId, user["id"], order.qty)).fetchone()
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
