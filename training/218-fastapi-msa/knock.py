"""상품 목록을 0.1초마다 열어 보고 몇 번 실패했는지 세요. 사진을 함께 보낼 수도 있어요.

쓰기: uv run knock.py http://localhost:8000 8          8초 동안 상품 목록만
      uv run knock.py http://localhost:8000 8 20       사진 스무 장을 한꺼번에 보내면서
사진을 보내려면 samples 폴더의 사진과 export BOSS=관리자_토큰이 있어야 해요. 내 컴퓨터에서 켠 서버에만 써요.
"""

import asyncio
import os
import sys
import time
from pathlib import Path

import httpx2

url, seconds = sys.argv[1], float(sys.argv[2])
count = int(sys.argv[3]) if len(sys.argv) > 3 else 0
paths = sorted(Path("samples").glob("product*.jpg"))[:count]
headers = {"Authorization": f"Bearer {os.environ.get('BOSS', '')}"}


async def open_products(client):
    try:
        return (await client.get("/products", timeout=2)).is_success
    except httpx2.HTTPError:
        return False


async def send(client, path):
    files = {"file": (path.name, path.read_bytes(), "image/jpeg")}
    try:
        res = await client.post("/products/1/photos", files=files, headers=headers, timeout=60)
        return res.is_success
    except httpx2.HTTPError:
        return False


async def main():
    async with httpx2.AsyncClient(base_url=url) as client:
        sending = [asyncio.create_task(send(client, path)) for path in paths]
        opening = []
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            opening.append(asyncio.create_task(open_products(client)))
            await asyncio.sleep(0.1)
        opened = await asyncio.gather(*opening)
        sent = await asyncio.gather(*sending)
    print(f"상품 목록  {len(opened)}번 가운데 {opened.count(False)}번 실패")
    if sent:
        print(f"사진    {len(sent)}장 가운데 {sent.count(False)}장 실패")


asyncio.run(main())
