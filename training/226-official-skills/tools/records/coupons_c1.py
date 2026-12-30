from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from psycopg import Connection
from psycopg.errors import UniqueViolation

from auth import get_admin, get_user
from db import get_conn
from models import Coupon, CouponIn

router = APIRouter(prefix="/coupons", tags=["쿠폰"])
ConnDep = Annotated[Connection, Depends(get_conn, scope="function")]


@router.get("", dependencies=[Depends(get_user)])
def read_coupons(
    conn: ConnDep, code: Annotated[str | None, Query(min_length=4)] = None
) -> list[Coupon]:
    if code is None:
        return conn.execute("SELECT id, code, discount FROM coupons ORDER BY id").fetchall()
    sql = "SELECT id, code, discount FROM coupons WHERE code = %s"
    return conn.execute(sql, (code,)).fetchall()


@router.post("", status_code=201, dependencies=[Depends(get_admin)])
def create_coupon(body: CouponIn, conn: ConnDep) -> Coupon:
    sql = """
    INSERT INTO coupons (code, discount) VALUES (%s, %s)
    RETURNING id, code, discount
    """
    try:
        return conn.execute(sql, (body.code, body.discount)).fetchone()
    except UniqueViolation:
        raise HTTPException(status_code=400, detail="이미 있는 쿠폰 코드예요")
