"""카페 서버에 없는 메뉴의 사진 번호를 찾아요. 지우지는 않아요.

쓰기: uv run orphans.py
"""

import httpx2

from main import pool, settings

with pool, pool.connection() as conn:
    photos = conn.execute("SELECT id, menu_id FROM photos ORDER BY id").fetchall()
res = httpx2.get(f"{settings.cafe_url}/menus", timeout=5)
res.raise_for_status()
menu_ids = {menu["id"] for menu in res.json()}
left = [photo["id"] for photo in photos if photo["menu_id"] not in menu_ids]
print(f"사진 {len(photos)}장 가운데 메뉴가 없는 것 {len(left)}장: {left}")
