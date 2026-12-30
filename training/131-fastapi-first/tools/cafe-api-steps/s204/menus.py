from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from auth import get_admin
from db import get_session
from models import Menu, MenuIn
from tables import MenuRow

router = APIRouter(prefix="/menus", tags=["메뉴"])


def find_menu(menu_id, session):
    menu = session.get(MenuRow, menu_id)
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    return menu


@router.get("")
def read_menus(maxPrice: int | None = None, session=Depends(get_session)) -> list[Menu]:
    query = select(MenuRow).order_by(MenuRow.id)
    if maxPrice is not None:
        query = query.where(MenuRow.price <= maxPrice)
    return session.scalars(query).all()


@router.get("/{menu_id}")
def read_menu(menu_id: int, session=Depends(get_session)) -> Menu:
    return find_menu(menu_id, session)


@router.post("", status_code=201, dependencies=[Depends(get_admin)])
def create_menu(body: MenuIn, session=Depends(get_session)) -> Menu:
    menu = MenuRow(name=body.name, price=body.price, soldOut=body.soldOut)
    session.add(menu)
    session.commit()
    session.refresh(menu)
    return menu


@router.put("/{menu_id}", dependencies=[Depends(get_admin)])
def replace_menu(menu_id: int, body: MenuIn, session=Depends(get_session)) -> Menu:
    menu = find_menu(menu_id, session)
    menu.name = body.name
    menu.price = body.price
    menu.soldOut = body.soldOut
    session.commit()
    session.refresh(menu)
    return menu


@router.delete("/{menu_id}", status_code=204, dependencies=[Depends(get_admin)])
def delete_menu(menu_id: int, session=Depends(get_session)):
    menu = find_menu(menu_id, session)
    session.delete(menu)
    try:
        session.commit()
    except IntegrityError:
        raise HTTPException(
            status_code=400, detail="주문이 있는 메뉴는 지울 수 없어요. 품절로 바꿔 주세요"
        )
