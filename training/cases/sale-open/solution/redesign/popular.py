from fastapi import APIRouter

from cache import load
from db import pool

router = APIRouter(tags=["인기 상품"])

SQL = """
SELECT products.id, products.name, sum(orders.qty)::int AS sold
FROM orders JOIN products ON products.id = orders.product_id
GROUP BY products.id
ORDER BY sold DESC, products.id LIMIT 10
"""


def count_popular():
    with pool.connection() as conn:
        return conn.execute(SQL).fetchall()


@router.get("/popular")
def read_popular():
    return load("popular:ready") or []
