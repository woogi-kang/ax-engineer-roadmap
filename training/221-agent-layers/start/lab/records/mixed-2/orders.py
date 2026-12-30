from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from auth import get_admin, get_user
from db import ORDER_COLS, get_conn
from jobs import add_job
from models import Order, OrderIn, OrderPatch
from place_order import OrderRefused, place_order

router = APIRouter(prefix="/orders", tags=["주문"])


@router.get("")
def read_orders(user=Depends(get_user), conn=Depends(get_conn, scope="function")) -> list[Order]:
    if user["isAdmin"]:
        return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id = %s ORDER BY id"
    return conn.execute(sql, (user["id"],)).fetchall()


@router.post("", status_code=201)
def create_order(
    order: OrderIn,
    tasks: BackgroundTasks,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> Order:
    try:
        saved = place_order(conn, order, user["id"])
    except OrderRefused as reason:
        raise HTTPException(status_code=400, detail=str(reason))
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
