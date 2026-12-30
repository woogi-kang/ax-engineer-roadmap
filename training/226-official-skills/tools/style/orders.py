from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

import order_store
from auth import UserDep, get_admin
from db import ConnDep
from models import Order, OrderIn, OrderPatch
from order_rules import OrderError
from order_service import place_order

router = APIRouter(prefix="/orders", tags=["주문"])


@router.get("")
def read_orders(user: UserDep, conn: ConnDep) -> list[Order]:
    return order_store.list_orders(conn, None if user["isAdmin"] else user["id"])


@router.post("", status_code=201)
def create_order(
    order: OrderIn,
    tasks: BackgroundTasks,
    user: UserDep,
    conn: ConnDep,
) -> Order:
    try:
        return place_order(conn, tasks.add_task, user["id"], order.menuId, order.qty)
    except OrderError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.patch("/{order_id}", dependencies=[Depends(get_admin)])
def change_status(
    order_id: int, body: OrderPatch, conn: ConnDep
) -> Order:
    order = order_store.set_status(conn, order_id, body.status)
    if order is None:
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order
