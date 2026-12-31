import os

from fastapi import FastAPI, HTTPException
from psycopg import Error
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool, PoolTimeout
from pydantic import BaseModel, Field

VERSION = os.environ.get("VERSION", "v1")
pool = ConnectionPool(os.environ["DSN"], max_size=5, timeout=2, kwargs={"row_factory": dict_row}, open=False)


async def open_pool(app):
    pool.open()
    yield
    pool.close()


app = FastAPI(lifespan=open_pool)
DISCOUNTS = {1: 10, 2: 0, 3: 20}


class OrderIn(BaseModel):
    product_id: int
    qty: int = Field(default=1, ge=1, le=10)


@app.get("/")
def read_root():
    return {"version": VERSION}


@app.get("/health")
def check_health():
    try:
        with pool.connection() as conn:
            conn.execute("SELECT 1")
    except (Error, PoolTimeout):
        raise HTTPException(status_code=503, detail="데이터베이스에 연결하지 못했어요")
    return {"status": "ok"}


@app.get("/products")
def read_products():
    with pool.connection() as conn:
        return conn.execute("SELECT id, name, price FROM products ORDER BY id").fetchall()


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):
    with pool.connection() as conn:
        product = conn.execute("SELECT price FROM products WHERE id = %s", (order.product_id,)).fetchone()
        if product is None:
            raise HTTPException(status_code=404, detail="상품이 없어요")
        price = product["price"] * (100 - DISCOUNTS.get(order.product_id, 0)) // 100
        sql = "INSERT INTO orders (product_id, qty, paid_price) VALUES (%s, %s, %s) RETURNING id"
        saved = conn.execute(sql, (order.product_id, order.qty, price)).fetchone()
    return {"id": saved["id"], "total": order.qty * price}
