from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from auth import get_user
from db import get_session
from models import Order, OrderIn
from tables import ProductRow, OrderRow

router = APIRouter(prefix="/orders", tags=["주문"])


@router.get("")
def read_orders(user=Depends(get_user), session=Depends(get_session)) -> list[Order]:
    query = select(OrderRow).order_by(OrderRow.id)
    if not user.isAdmin:
        query = query.where(OrderRow.userId == user.id)
    return session.scalars(query).all()


@router.post("", status_code=201)
def create_order(
    order: OrderIn, user=Depends(get_user), session=Depends(get_session)
) -> Order:
    product = session.get(ProductRow, order.productId)
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product.soldOut:
        raise HTTPException(status_code=400, detail=f"{product.name} 상품은 품절이에요")
    row = OrderRow(productId=order.productId, userId=user.id, qty=order.qty, memo=order.memo)
    session.add(row)
    session.commit()
    session.refresh(row)
    return row
