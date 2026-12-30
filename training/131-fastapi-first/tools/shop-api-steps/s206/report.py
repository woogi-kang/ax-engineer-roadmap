from concurrent.futures import ProcessPoolExecutor

from fastapi import APIRouter, Depends

from auth import get_admin
from sales import ORDER_COUNTS, total_sales

router = APIRouter(prefix="/reports", tags=["매출"])


@router.get("/sales", dependencies=[Depends(get_admin)])
def read_sales() -> list[int]:
    with ProcessPoolExecutor(max_workers=4) as pool:
        return list(pool.map(total_sales, ORDER_COUNTS))
