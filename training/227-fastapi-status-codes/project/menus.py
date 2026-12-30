import psycopg
from fastapi import APIRouter, Depends, HTTPException

from auth import get_admin
from cache import forget, load, save
from db import MENU_COLS, connect, get_conn, wait_turn
from models import Menu, MenuIn

router = APIRouter(prefix="/menus", tags=["메뉴"])


def clear_menus():
    yield
    forget("menus")


change = [Depends(clear_menus, scope="function"), Depends(get_admin)]


@router.get("", dependencies=[Depends(wait_turn, scope="function")])
def read_menus(maxPrice: int | None = None) -> list[Menu]:
    if maxPrice is not None:
        sql = f"SELECT {MENU_COLS} FROM menus WHERE price <= %s ORDER BY id"
        with connect() as conn:
            return conn.execute(sql, (maxPrice,)).fetchall()
    menus = load("menus")
    if menus is None:
        with connect() as conn:
            menus = conn.execute(f"SELECT {MENU_COLS} FROM menus ORDER BY id").fetchall()
        save("menus", menus, 60)
    return menus


@router.get("/{menu_id}")
def read_menu(menu_id: int, conn=Depends(get_conn, scope="function")) -> Menu:
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    menu = conn.execute(sql, (menu_id,)).fetchone()
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    return menu


@router.post("", status_code=201, dependencies=change)
def create_menu(body: MenuIn, conn=Depends(get_conn, scope="function")) -> Menu:
    sql = f"""
    INSERT INTO menus (name, price, sold_out) VALUES (%s, %s, %s)
    RETURNING {MENU_COLS}
    """
    return conn.execute(sql, (body.name, body.price, body.soldOut)).fetchone()


@router.put("/{menu_id}", dependencies=change)
def replace_menu(menu_id: int, body: MenuIn, conn=Depends(get_conn, scope="function")) -> Menu:
    sql = f"""
    UPDATE menus SET name = %s, price = %s, sold_out = %s WHERE id = %s
    RETURNING {MENU_COLS}
    """
    values = (body.name, body.price, body.soldOut, menu_id)
    menu = conn.execute(sql, values).fetchone()
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    return menu


@router.delete("/{menu_id}", status_code=204, dependencies=change)
def delete_menu(menu_id: int, conn=Depends(get_conn, scope="function")):
    sql = "DELETE FROM menus WHERE id = %s RETURNING id"
    try:
        row = conn.execute(sql, (menu_id,)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=409, detail="주문이 있는 메뉴는 지울 수 없어요. 품절로 바꿔 주세요"
        )
    if row is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
