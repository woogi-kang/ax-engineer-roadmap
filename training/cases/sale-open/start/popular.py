from fastapi import APIRouter, Depends

from cache import load, save
from db import pool, wait_turn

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


@router.get("/popular", dependencies=[Depends(wait_turn, scope="function")])
def read_popular():
    popular = load("popular")
    if popular is None:
        popular = count_popular()
        save("popular", popular, 60)
    return popular
