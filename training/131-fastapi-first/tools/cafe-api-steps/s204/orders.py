from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from auth import get_user
from db import get_session
from models import Order, OrderIn
from tables import MenuRow, OrderRow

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
    menu = session.get(MenuRow, order.menuId)
    if menu is None:
        raise HTTPException(status_code=400, detail=f"{order.menuId}번 메뉴는 없어요")
    if menu.soldOut:
        raise HTTPException(status_code=400, detail=f"{menu.name}는 품절이에요")
    row = OrderRow(menuId=order.menuId, userId=user.id, qty=order.qty, memo=order.memo)
    session.add(row)
    session.commit()
    session.refresh(row)
    return row
