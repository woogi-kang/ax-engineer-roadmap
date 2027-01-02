from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

import order_store
from auth import get_admin, get_user
from db import get_conn
from jobs import add_job
from models import Order, OrderIn, OrderPatch
from order_rules import OrderError, check_order

router = APIRouter(prefix="/orders", tags=["주문"])


@router.get("")
def read_orders(user=Depends(get_user), conn=Depends(get_conn, scope="function")) -> list[Order]:
    return order_store.list_orders(conn, None if user["isAdmin"] else user["id"])


@router.post("", status_code=201)
def create_order(
    order: OrderIn,
    tasks: BackgroundTasks,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> Order:
    menu = order_store.find_menu(conn, order.menuId)
    try:
        check_order(menu, order.menuId)
    except OrderError as error:
        raise HTTPException(status_code=400, detail=str(error))
    saved = order_store.add_order(conn, order.menuId, user["id"], order.qty)
    tasks.add_task(add_job, "receipt", saved["id"])
    return saved


@router.patch("/{order_id}", dependencies=[Depends(get_admin)])
def change_status(
    order_id: int, body: OrderPatch, conn=Depends(get_conn, scope="function")
) -> Order:
    order = order_store.set_status(conn, order_id, body.status)
    if order is None:
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order
