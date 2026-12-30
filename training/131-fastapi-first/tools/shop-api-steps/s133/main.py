from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

products = [
    {"id": 1, "name": "스프링노트", "price": 4500, "soldOut": False},
    {"id": 2, "name": "볼펜", "price": 5000, "soldOut": True},
    {"id": 3, "name": "필통", "price": 5500, "soldOut": False},
    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},
]

orders = []


class OrderIn(BaseModel):
    productId: int
    qty: int = Field(default=1, ge=1, le=10)


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}


@app.get("/products")
def read_products(maxPrice: int | None = None):
    if maxPrice is None:
        return products
    return [m for m in products if m["price"] <= maxPrice]


@app.get("/products/{product_id}")
def read_product(product_id: int):
    for m in products:
        if m["id"] == product_id:
            return m
    return {"message": f"{product_id}번 상품은 없어요"}


@app.get("/orders")
def read_orders():
    return orders


@app.post("/orders")
def create_order(order: OrderIn):
    new = {
        "id": len(orders) + 1,
        "productId": order.productId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
