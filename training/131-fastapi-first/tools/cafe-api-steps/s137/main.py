import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"

MENU_COLS = 'id, name, price, sold_out AS "soldOut"'
ORDER_COLS = 'id, menu_id AS "menuId", qty, status'

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_conn():
    with psycopg.connect(DSN, row_factory=dict_row) as conn:
        yield conn


class MenuIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False


class Menu(BaseModel):
    id: int
    name: str
    price: int
    soldOut: bool


class OrderIn(BaseModel):
    menuId: int
    qty: int = Field(default=1, ge=1, le=10)


class Order(BaseModel):
    id: int
    menuId: int
    qty: int
    status: str


@app.get("/")
def home():
    return {"message": "우리 카페 API예요"}


@app.get("/menus")
def read_menus(maxPrice: int | None = None, conn=Depends(get_conn)) -> list[Menu]:
    if maxPrice is None:
        return conn.execute(f"SELECT {MENU_COLS} FROM menus ORDER BY id").fetchall()
    sql = f"SELECT {MENU_COLS} FROM menus WHERE price <= %s ORDER BY id"
    return conn.execute(sql, (maxPrice,)).fetchall()


@app.get("/menus/{menu_id}")
def read_menu(menu_id: int, conn=Depends(get_conn)) -> Menu:
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    menu = conn.execute(sql, (menu_id,)).fetchone()
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    return menu


@app.post("/menus", status_code=201)
def create_menu(body: MenuIn, conn=Depends(get_conn)) -> Menu:
    sql = f"""
    INSERT INTO menus (name, price, sold_out) VALUES (%s, %s, %s)
    RETURNING {MENU_COLS}
    """
    return conn.execute(sql, (body.name, body.price, body.soldOut)).fetchone()


@app.put("/menus/{menu_id}")
def replace_menu(menu_id: int, body: MenuIn, conn=Depends(get_conn)) -> Menu:
    sql = f"""
    UPDATE menus SET name = %s, price = %s, sold_out = %s WHERE id = %s
    RETURNING {MENU_COLS}
    """
    values = (body.name, body.price, body.soldOut, menu_id)
    menu = conn.execute(sql, values).fetchone()
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    return menu


@app.delete("/menus/{menu_id}", status_code=204)
def delete_menu(menu_id: int, conn=Depends(get_conn)):
    sql = "DELETE FROM menus WHERE id = %s RETURNING id"
    try:
        row = conn.execute(sql, (menu_id,)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=400, detail="주문이 있는 메뉴는 지울 수 없어요. 품절로 바꿔 주세요"
        )
    if row is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")


@app.get("/orders")
def read_orders(conn=Depends(get_conn)) -> list[Order]:
    return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()


@app.post("/orders", status_code=201)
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
