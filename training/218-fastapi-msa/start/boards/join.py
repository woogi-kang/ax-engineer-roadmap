from fastapi import APIRouter, Depends

from db import connect, wait_turn
from models import BoardLine

router = APIRouter(tags=["상품 목록"])
SQL = """
SELECT id, name, ARRAY(
    SELECT photos.id FROM photos WHERE product_id = products.id ORDER BY photos.id
) AS "photoIds"
FROM products ORDER BY id
"""


@router.get("/board", dependencies=[Depends(wait_turn, scope="function")])
def read_board() -> list[BoardLine]:
    with connect() as conn:
        return conn.execute(SQL).fetchall()
