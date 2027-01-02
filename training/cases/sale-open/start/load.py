"""판매를 시작하는 순간 고객이 몰리는 상황을 만들고 응답 시간을 재는 스크립트예요. 코드를 이해하지 않아도 실습할 수 있어요.

uv run load.py 200        5초 뒤에 판매를 시작하고, 고객 200명이 요청해요
uv run load.py 200 15     15초 뒤에 판매를 시작해요. 브라우저 화면도 함께 볼 때 써요

내 컴퓨터에서 실행한 서버에만 사용하세요.
"""

import asyncio
import random
import sys
import time

import httpx2

from cache import save, store

people = int(sys.argv[1])
wait = float(sys.argv[2]) if len(sys.argv) > 2 else 5
times = {"/popular": [], "/products": []}
failed = []


async def get(client, name, path):
    start = time.perf_counter()
    try:
        try:
            answer = await client.get(path)
        except (httpx2.ReadError, httpx2.RemoteProtocolError):
            # 오래 쓰지 않은 연결은 서버가 먼저 끊기도 해요. 브라우저처럼 새 연결로 한 번 더 요청해요
            answer = await client.get(path)
        ok = answer.status_code == 200
    except httpx2.HTTPError:
        ok = False
    times[name].append((time.perf_counter() - start) * 1000)
    if not ok:
        failed.append(path)


async def customer(client):
    sale = (await client.get("/sale")).json()
    left = sale["openAt"] - time.time()

    async def refresh_popular():
        await asyncio.sleep(left + random.random() * sale.get("spread", 0))
        await get(client, "/popular", "/popular")

    async def open_product():
        await asyncio.sleep(left + random.random())
        await get(client, "/products", f"/products/{random.randint(1, 3000)}")

    await asyncio.gather(refresh_popular(), open_product())


async def expire_list(open_at):
    await asyncio.sleep(open_at - time.time() - 0.05)
    store.delete("popular")


def show(title, name):
    took = sorted(times[name])
    median, p95 = took[len(took) // 2], took[len(took) * 95 // 100]
    print(f"{title}  {len(took):4}번  중앙값 {median:5.0f}ms  p95 {p95:5.0f}ms")


async def main():
    limits = httpx2.Limits(max_connections=people, max_keepalive_connections=people)
    async with httpx2.AsyncClient(base_url="http://127.0.0.1:8000", limits=limits, timeout=30) as client:
        store.delete("popular")
        try:
            await client.get("/popular")
        except httpx2.ConnectError:
            sys.exit("서버에 연결하지 못했어요. 다른 터미널에서 uv run fastapi run main.py 를 먼저 실행하세요")
        open_at = time.time() + wait
        save("open_at", open_at, 600)
        print(f"고객 {people}명, {wait:.0f}초 뒤 판매 시작")
        await asyncio.gather(expire_list(open_at), *[customer(client) for _ in range(people)])
    show("인기 목록", "/popular")
    show("상품 상세", "/products")
    print(f"실패      {len(failed):4}번")


asyncio.run(main())
