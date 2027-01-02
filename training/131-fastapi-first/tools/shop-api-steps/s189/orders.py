from fastapi import APIRouter, Depends, HTTPException

from db import PRODUCT_COLS, ORDER_COLS, get_conn
from models import Order, OrderIn

router = APIRouter(prefix="/orders", tags=["주문"])


@router.get("")
def read_orders(conn=Depends(get_conn)) -> list[Order]:
    return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()


@router.post("", status_code=201)
def create_order(order: OrderIn, conn=Depends(get_conn)) -> Order:
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE id = %s"
    product = conn.execute(sql, (order.productId,)).fetchone()
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{product['name']} 상품은 품절이에요")
    sql = f"""
    INSERT INTO orders (product_id, qty) VALUES (%s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (order.productId, order.qty)).fetchone()
