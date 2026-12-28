from fastapi import APIRouter, Depends, HTTPException

from db import MENU_COLS, ORDER_COLS, get_conn
from models import Order, OrderIn

router = APIRouter(prefix="/orders", tags=["주문"])


@router.get("")
def read_orders(conn=Depends(get_conn)) -> list[Order]:
    return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()


@router.post("", status_code=201)
def create_order(order: OrderIn, conn=Depends(get_conn)) -> Order:
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    menu = conn.execute(sql, (order.menuId,)).fetchone()
    if menu is None:
        raise HTTPException(status_code=400, detail=f"{order.menuId}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{menu['name']}는 품절이에요")
    sql = f"""
    INSERT INTO orders (menu_id, qty) VALUES (%s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (order.menuId, order.qty)).fetchone()
