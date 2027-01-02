from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from auth import get_admin
from db import get_session
from models import Product, ProductIn
from tables import ProductRow

router = APIRouter(prefix="/products", tags=["상품"])


def find_product(product_id, session):
    product = session.get(ProductRow, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@router.get("")
def read_products(maxPrice: int | None = None, session=Depends(get_session)) -> list[Product]:
    query = select(ProductRow).order_by(ProductRow.id)
    if maxPrice is not None:
        query = query.where(ProductRow.price <= maxPrice)
    return session.scalars(query).all()


@router.get("/{product_id}")
def read_product(product_id: int, session=Depends(get_session)) -> Product:
    return find_product(product_id, session)


@router.post("", status_code=201, dependencies=[Depends(get_admin)])
def create_product(body: ProductIn, session=Depends(get_session)) -> Product:
    product = ProductRow(name=body.name, price=body.price, soldOut=body.soldOut)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.put("/{product_id}", dependencies=[Depends(get_admin)])
def replace_product(product_id: int, body: ProductIn, session=Depends(get_session)) -> Product:
    product = find_product(product_id, session)
    product.name = body.name
    product.price = body.price
    product.soldOut = body.soldOut
    session.commit()
    session.refresh(product)
    return product


@router.delete("/{product_id}", status_code=204, dependencies=[Depends(get_admin)])
def delete_product(product_id: int, session=Depends(get_session)):
    product = find_product(product_id, session)
    session.delete(product)
    try:
        session.commit()
    except IntegrityError:
        raise HTTPException(
            status_code=400, detail="주문이 있는 상품은 지울 수 없어요. 품절로 바꿔 주세요"
        )
