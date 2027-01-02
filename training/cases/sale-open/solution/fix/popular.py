from fastapi import APIRouter, Depends

from cache import load, save, store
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
    if popular is not None:
        return popular

    old = load("popular:old")
    if old is not None and not store.set("popular:lock", 1, nx=True, ex=10):
        return old

    popular = count_popular()
    save("popular", popular, 60)
    save("popular:old", popular, 600)
    store.delete("popular:lock")
    return popular
