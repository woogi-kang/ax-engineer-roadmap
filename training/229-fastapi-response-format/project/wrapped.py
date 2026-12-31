from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel

from auth import get_user
from db import get_conn
from models import OrderLine, Page, Product
from orders import LAST_ID, read_orders
from products import read_product

router = APIRouter(prefix="/wrapped", tags=["모두 감싸기"])


class Problem(BaseModel):
    message: str


class ApiResponse[T](BaseModel):
    success: bool
    data: T | None = None
    error: Problem | None = None


@router.get("/orders")
def wrapped_orders(
    limit: int = Query(default=20, ge=1, le=100),
    before: int = LAST_ID,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> ApiResponse[Page[OrderLine]]:
    return {"success": True, "data": read_orders(limit, before, user, conn)}


@router.get("/products/{product_id}")
def wrapped_product(
    product_id: int, response: Response, conn=Depends(get_conn, scope="function")
) -> ApiResponse[Product]:
    try:
        return {"success": True, "data": read_product(product_id, conn)}
    except HTTPException as error:
        response.status_code = error.status_code
        return {"success": False, "error": {"message": error.detail}}
