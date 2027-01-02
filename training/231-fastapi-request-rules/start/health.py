from fastapi import APIRouter
from psycopg import Error
from psycopg_pool import PoolTimeout

from db import pool
from errors import ShopError

router = APIRouter(tags=["상태"])


@router.get("/health")
def check_health():
    try:
        with pool.connection(timeout=2) as conn:
            conn.execute("SELECT 1")
    except (Error, PoolTimeout):
        raise ShopError(503, "DATABASE_DOWN", "데이터베이스에 닿지 않아요")
    return {"status": "ok"}
