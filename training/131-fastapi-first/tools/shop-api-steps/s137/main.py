import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"

PRODUCT_COLS = 'id, name, price, sold_out AS "soldOut"'
ORDER_COLS = 'id, product_id AS "productId", qty, status'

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


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}


@app.get("/products")
def read_products(maxPrice: int | None = None, conn=Depends(get_conn)) -> list[Product]:
    if maxPrice is None:
        return conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id").fetchall()
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE price <= %s ORDER BY id"
    return conn.execute(sql, (maxPrice,)).fetchall()


@app.get("/products/{product_id}")
def read_product(product_id: int, conn=Depends(get_conn)) -> Product:
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE id = %s"
    product = conn.execute(sql, (product_id,)).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@app.post("/products", status_code=201)
def create_product(body: ProductIn, conn=Depends(get_conn)) -> Product:
    sql = f"""
    INSERT INTO products (name, price, sold_out) VALUES (%s, %s, %s)
    RETURNING {PRODUCT_COLS}
    """
    return conn.execute(sql, (body.name, body.price, body.soldOut)).fetchone()


@app.put("/products/{product_id}")
def replace_product(product_id: int, body: ProductIn, conn=Depends(get_conn)) -> Product:
    sql = f"""
    UPDATE products SET name = %s, price = %s, sold_out = %s WHERE id = %s
    RETURNING {PRODUCT_COLS}
    """
    values = (body.name, body.price, body.soldOut, product_id)
    product = conn.execute(sql, values).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, conn=Depends(get_conn)):
    sql = "DELETE FROM products WHERE id = %s RETURNING id"
    try:
        row = conn.execute(sql, (product_id,)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=400, detail="주문이 있는 상품은 지울 수 없어요. 품절로 바꿔 주세요"
        )
    if row is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")


@app.get("/orders")
def read_orders(conn=Depends(get_conn)) -> list[Order]:
    return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()


@app.post("/orders", status_code=201)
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
