from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query

from auth import get_admin, get_user
from db import MENU_COLS, ORDER_COLS, get_conn
from jobs import add_job
from models import Order, OrderIn, OrderLine, OrderPatch

router = APIRouter(prefix="/orders", tags=["주문"])
LAST_ID = 2_147_483_647
LINES = f"""
SELECT {ORDER_COLS}, menus.name AS "menuName"
FROM orders JOIN menus ON menus.id = orders.menu_id
"""


@router.get("")
def read_orders(
    limit: int = Query(default=20, ge=1, le=100),
    before: int = LAST_ID,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> list[OrderLine]:
    if user["isAdmin"]:
        sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"
        return conn.execute(sql, (before, limit)).fetchall()
    sql = f"{LINES} WHERE orders.user_id = %s AND orders.id < %s ORDER BY orders.id DESC LIMIT %s"
    return conn.execute(sql, (user["id"], before, limit)).fetchall()


@router.post("", status_code=201)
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
        raise HTTPException(status_code=400, detail=f"{menu['name']}는 품절이에요")
    sql = f"""
    INSERT INTO orders (menu_id, user_id, qty) VALUES (%s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    saved = conn.execute(sql, (order.menuId, user["id"], order.qty)).fetchone()
    tasks.add_task(add_job, "receipt", saved["id"])
    return saved


@router.patch("/{order_id}", dependencies=[Depends(get_admin)])
def change_status(
    order_id: int, body: OrderPatch, conn=Depends(get_conn, scope="function")
) -> Order:
    sql = f"UPDATE orders SET status = %s WHERE id = %s RETURNING {ORDER_COLS}"
    order = conn.execute(sql, (body.status, order_id)).fetchone()
    if order is None:
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order
