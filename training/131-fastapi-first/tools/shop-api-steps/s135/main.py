from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

products = [
    {"id": 1, "name": "스프링노트", "price": 4500, "soldOut": False},
    {"id": 2, "name": "볼펜", "price": 5000, "soldOut": True},
    {"id": 3, "name": "필통", "price": 5500, "soldOut": False},
    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},
]

orders = []


class ProductIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False


class Product(BaseModel):
    id: int
    name: str
    price: int
    soldOut: bool


class OrderIn(BaseModel):
    productId: int
    qty: int = Field(default=1, ge=1, le=10)


class Order(BaseModel):
    id: int
    productId: int
    qty: int
    status: str


def find_product(product_id: int) -> dict | None:
    for m in products:
        if m["id"] == product_id:
            return m
    return None


def next_product_id() -> int:
    biggest = 0
    for m in products:
        if m["id"] > biggest:
            biggest = m["id"]
    return biggest + 1


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}


@app.get("/products")
def read_products(maxPrice: int | None = None) -> list[Product]:
    if maxPrice is None:
        return products
    return [m for m in products if m["price"] <= maxPrice]


@app.get("/products/{product_id}")
def read_product(product_id: int) -> Product:
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@app.post("/products", status_code=201)
def create_product(body: ProductIn) -> Product:
    new = body.model_dump()
    new["id"] = next_product_id()
    products.append(new)
    return new


@app.put("/products/{product_id}")
def replace_product(product_id: int, body: ProductIn) -> Product:
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    product.update(body.model_dump())
    return product


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    product = find_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    products.remove(product)


@app.get("/orders")
def read_orders() -> list[Order]:
    return orders


@app.post("/orders", status_code=201)
def create_order(order: OrderIn) -> Order:
    product = find_product(order.productId)
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{product['name']} 상품은 품절이에요")
    new = {
        "id": len(orders) + 1,
        "productId": order.productId,
        "qty": order.qty,
        "status": "접수",
    }
    orders.append(new)
    return new
