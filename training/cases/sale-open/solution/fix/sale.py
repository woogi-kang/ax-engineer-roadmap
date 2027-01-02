import time

from fastapi import APIRouter

from cache import load

router = APIRouter(tags=["판매"])


@router.get("/sale")
def read_sale():
    return {"now": time.time(), "openAt": load("open_at"), "spread": 3}
