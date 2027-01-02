"""쇼핑몰 서버에 없는 상품의 사진 번호를 찾아요. 지우지는 않아요.

쓰기: uv run orphans.py
"""

import httpx2

from main import pool, settings

with pool, pool.connection() as conn:
    photos = conn.execute("SELECT id, product_id FROM photos ORDER BY id").fetchall()
res = httpx2.get(f"{settings.shop_url}/products", timeout=5)
res.raise_for_status()
product_ids = {product["id"] for product in res.json()}
left = [photo["id"] for photo in photos if photo["product_id"] not in product_ids]
print(f"사진 {len(photos)}장 가운데 상품이 없는 것 {len(left)}장: {left}")
