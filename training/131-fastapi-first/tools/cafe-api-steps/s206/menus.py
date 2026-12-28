import psycopg
from fastapi import APIRouter, Depends, HTTPException

from auth import get_admin
from db import MENU_COLS, get_conn
from models import Menu, MenuIn

router = APIRouter(prefix="/menus", tags=["메뉴"])


@router.get("")
def read_menus(maxPrice: int | None = None, conn=Depends(get_conn, scope="function")) -> list[Menu]:
    if maxPrice is None:
        return conn.execute(f"SELECT {MENU_COLS} FROM menus ORDER BY id").fetchall()
    sql = f"SELECT {MENU_COLS} FROM menus WHERE price <= %s ORDER BY id"
    return conn.execute(sql, (maxPrice,)).fetchall()


@router.get("/{menu_id}")
def read_menu(menu_id: int, conn=Depends(get_conn, scope="function")) -> Menu:
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    menu = conn.execute(sql, (menu_id,)).fetchone()
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    return menu


@router.post("", status_code=201, dependencies=[Depends(get_admin)])
def create_menu(body: MenuIn, conn=Depends(get_conn, scope="function")) -> Menu:
    sql = f"""
    INSERT INTO menus (name, price, sold_out) VALUES (%s, %s, %s)
    RETURNING {MENU_COLS}
    """
    return conn.execute(sql, (body.name, body.price, body.soldOut)).fetchone()


@router.put("/{menu_id}", dependencies=[Depends(get_admin)])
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


@router.delete("/{menu_id}", status_code=204, dependencies=[Depends(get_admin)])
def delete_menu(menu_id: int, conn=Depends(get_conn, scope="function")):
    sql = "DELETE FROM menus WHERE id = %s RETURNING id"
    try:
        row = conn.execute(sql, (menu_id,)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=400, detail="주문이 있는 메뉴는 지울 수 없어요. 품절로 바꿔 주세요"
        )
    if row is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
