from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

menus = [
    {"id": 1, "name": "아메리카노", "price": 4500, "soldOut": False},
    {"id": 2, "name": "라떼", "price": 5000, "soldOut": True},
    {"id": 3, "name": "모카", "price": 5500, "soldOut": False},
    {"id": 4, "name": "녹차", "price": 4800, "soldOut": False},
]

orders = []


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


def find_menu(menu_id: int) -> dict | None:
    for m in menus:
        if m["id"] == menu_id:
            return m
    return None


def next_menu_id() -> int:
    biggest = 0
    for m in menus:
        if m["id"] > biggest:
            biggest = m["id"]
    return biggest + 1


@app.get("/")
def home():
    return {"message": "우리 카페 API예요"}


@app.get("/menus")
def read_menus(maxPrice: int | None = None) -> list[Menu]:
    if maxPrice is None:
        return menus
    return [m for m in menus if m["price"] <= maxPrice]


@app.get("/menus/{menu_id}")
def read_menu(menu_id: int) -> Menu:
    menu = find_menu(menu_id)
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    return menu


@app.post("/menus", status_code=201)
def create_menu(body: MenuIn) -> Menu:
    new = body.model_dump()
    new["id"] = next_menu_id()
    menus.append(new)
    return new


@app.put("/menus/{menu_id}")
def replace_menu(menu_id: int, body: MenuIn) -> Menu:
    menu = find_menu(menu_id)
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    menu.update(body.model_dump())
    return menu


@app.delete("/menus/{menu_id}", status_code=204)
def delete_menu(menu_id: int):
    menu = find_menu(menu_id)
    if menu is None:
        raise HTTPException(status_code=404, detail=f"{menu_id}번 메뉴는 없어요")
    menus.remove(menu)


@app.get("/orders")
def read_orders() -> list[Order]:
    return orders


@app.post("/orders", status_code=201)
def create_order(order: OrderIn) -> Order:
    menu = find_menu(order.menuId)
    if menu is None:
        raise HTTPException(status_code=400, detail=f"{order.menuId}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{menu['name']}는 품절이에요")
    new = {
        "id": len(orders) + 1,
        "menuId": order.menuId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
