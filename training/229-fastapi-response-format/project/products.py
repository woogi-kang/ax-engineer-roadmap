import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import ValidationError

from auth import get_admin
from cache import forget, load, save
from db import PRODUCT_COLS, connect, get_conn, wait_turn
from models import NumberedPage, Product, ProductIn, ProductPatch

router = APIRouter(prefix="/products", tags=["상품"])
router_v2 = APIRouter(prefix="/v2/products", tags=["상품"])


def clear_products():
    yield
    forget("products")


SET = {
    "name": "name = %s",
    "price": "price = %s",
    "soldOut": "sold_out = %s",
    "memo": "memo = %s",
}
change = [Depends(clear_products, scope="function"), Depends(get_admin)]


@router.get("", deprecated=True, dependencies=[Depends(wait_turn, scope="function")])
def read_products(maxPrice: int | None = None) -> list[Product]:
    if maxPrice is not None:
        sql = f"SELECT {PRODUCT_COLS} FROM products WHERE price <= %s ORDER BY id"
        with connect() as conn:
            return conn.execute(sql, (maxPrice,)).fetchall()
    products = load("products")
    if products is None:
        with connect() as conn:
            products = conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id").fetchall()
        save("products", products, 60)
    return products


@router_v2.get("")
def read_product_page(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    conn=Depends(get_conn, scope="function"),
) -> NumberedPage[Product]:
    sql = f"SELECT {PRODUCT_COLS} FROM products ORDER BY id LIMIT %s OFFSET %s"
    products = conn.execute(sql, (size, (page - 1) * size)).fetchall()
    total = conn.execute("SELECT count(*) AS total FROM products").fetchone()["total"]
    return {"items": products, "page": page, "size": size, "total": total}


@router.get("/{product_id}")
def read_product(product_id: int, conn=Depends(get_conn, scope="function")) -> Product:
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE id = %s"
    product = conn.execute(sql, (product_id,)).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@router.post("", status_code=201, dependencies=change)
def create_product(body: ProductIn, conn=Depends(get_conn, scope="function")) -> Product:
    sql = f"""
    INSERT INTO products (name, price, sold_out, memo) VALUES (%s, %s, %s, %s)
    RETURNING {PRODUCT_COLS}
    """
    values = (body.name, body.price, body.soldOut, body.memo)
    return conn.execute(sql, values).fetchone()


@router.put("/{product_id}", dependencies=change)
def replace_product(product_id: int, body: ProductIn, conn=Depends(get_conn, scope="function")) -> Product:
    sql = f"""
    UPDATE products SET name = %s, price = %s, sold_out = %s, memo = %s WHERE id = %s
    RETURNING {PRODUCT_COLS}
    """
    values = (body.name, body.price, body.soldOut, body.memo, product_id)
    product = conn.execute(sql, values).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@router.patch("/{product_id}", dependencies=change)
def change_product(product_id: int, body: ProductPatch, conn=Depends(get_conn, scope="function")) -> Product:
    changes = body.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="바꿀 값을 하나 이상 보내 주세요")
    columns = ", ".join(SET[name] for name in changes)
    sql = f"UPDATE products SET {columns} WHERE id = %s RETURNING {PRODUCT_COLS}"
    product = conn.execute(sql, (*changes.values(), product_id)).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@router.get("/{product_id}/sale", dependencies=[Depends(get_admin)])
def preview_sale(product_id: int, off: int, conn=Depends(get_conn, scope="function")) -> Product:
    product = Product.model_validate(read_product(product_id, conn))
    sale = product.model_copy(update={"price": product.price - off})
    try:
        ProductIn.model_validate(sale.model_dump(exclude={"id"}))
    except ValidationError:
        raise HTTPException(status_code=400, detail="할인한 가격은 0원보다 커야 해요")
    return sale


@router.delete("/{product_id}", status_code=204, dependencies=change)
def delete_product(product_id: int, conn=Depends(get_conn, scope="function")):
    sql = "DELETE FROM products WHERE id = %s RETURNING id"
    try:
        row = conn.execute(sql, (product_id,)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=409, detail="주문이 있는 상품은 지울 수 없어요. 품절로 바꿔 주세요"
        )
    if row is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
