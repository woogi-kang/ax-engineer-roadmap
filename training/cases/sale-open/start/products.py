from fastapi import APIRouter, Depends, HTTPException

from db import get_conn

router = APIRouter(tags=["상품"])


@router.get("/products/{product_id}")
def read_product(product_id: int, conn=Depends(get_conn, scope="function")):
    sql = "SELECT id, name, price FROM products WHERE id = %s"
    product = conn.execute(sql, (product_id,)).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product
