from collections import defaultdict

import httpx2
from fastapi import APIRouter, Depends

from db import connect, wait_turn
from logs import log
from models import BoardLine
from settings import settings

router = APIRouter(tags=["상품 목록"])
photo_api = httpx2.Client(base_url=settings.photo_url, timeout=0.5)


def ask_photos(product_ids):
    try:
        res = photo_api.get("/photos", params={"productId": product_ids})
        res.raise_for_status()
    except httpx2.HTTPError as error:
        log.warning("사진을 못 받았어요 %r", error)
        return []
    return res.json()


@router.get("/board", dependencies=[Depends(wait_turn, scope="function")])
def read_board() -> list[BoardLine]:
    with connect() as conn:
        products = conn.execute("SELECT id, name FROM products ORDER BY id").fetchall()
    found = defaultdict(list)
    for photo in ask_photos([product["id"] for product in products]):
        found[photo["productId"]].append(photo["id"])
    return [{**product, "photoIds": found[product["id"]]} for product in products]
