from fastapi import APIRouter, Depends
from psycopg.errors import UniqueViolation

from auth import get_admin
from db import Conn
from errors import ShopError
from models import Coupon, CouponIn

router = APIRouter(prefix="/coupons", tags=["쿠폰"], dependencies=[Depends(get_admin)])
COUPON_COLS = "id, code, amount, starts_at, ends_at"


@router.post("", status_code=201)
def create_coupon(body: CouponIn, conn: Conn) -> Coupon:
    sql = f"""
    INSERT INTO coupons (code, amount, starts_at, ends_at)
    VALUES (%(code)s, %(amount)s, %(starts_at)s, %(ends_at)s)
    RETURNING {COUPON_COLS}
    """
    try:
        return conn.execute(sql, body.model_dump()).fetchone()
    except UniqueViolation:
        raise ShopError(409, "CODE_TAKEN", f"{body.code} 쿠폰은 이미 있어요")


@router.get("/{coupon_id}")
def read_coupon(coupon_id: int, conn: Conn) -> Coupon:
    sql = f"SELECT {COUPON_COLS} FROM coupons WHERE id = %s"
    coupon = conn.execute(sql, (coupon_id,)).fetchone()
    if coupon is None:
        raise ShopError(404, "NO_COUPON", f"{coupon_id}번 쿠폰은 없어요")
    return coupon
