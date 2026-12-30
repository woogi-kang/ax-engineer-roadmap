from collections import defaultdict

import httpx2
from fastapi import APIRouter, Depends

from db import connect, wait_turn
from models import BoardLine
from settings import settings

router = APIRouter(tags=["메뉴판"])
photo_api = httpx2.Client(base_url=settings.photo_url)


def ask_photos(menu_ids):
    res = photo_api.get("/photos", params={"menuId": menu_ids})
    res.raise_for_status()
    return res.json()


@router.get("/board", dependencies=[Depends(wait_turn, scope="function")])
def read_board() -> list[BoardLine]:
    with connect() as conn:
        menus = conn.execute("SELECT id, name FROM menus ORDER BY id").fetchall()
    found = defaultdict(list)
    for photo in ask_photos([menu["id"] for menu in menus]):
        found[photo["menuId"]].append(photo["id"])
    return [{**menu, "photoIds": found[menu["id"]]} for menu in menus]
