"""판매 시작 시각에 고객이 한꺼번에 몰리는 상황을 만들고, 응답 시간을 재요. 코드는 읽지 않아도 돼요.

사용법: uv run load.py 200        고객 200명이 5초 뒤에 열리는 판매를 기다려요
        uv run load.py 200 20     판매를 20초 뒤에 열어요. 브라우저로 함께 볼 때 써요
내 컴퓨터에서 실행한 서버에만 쓰세요.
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
            # 쉬는 동안 서버가 끊은 연결이에요. 브라우저처럼 새 연결로 한 번 더 보내요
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
    middle, slow = took[len(took) // 2], took[len(took) * 95 // 100]
    print(f"{title}  {len(took):4}번  가운데 {middle:5.0f}ms  느린 5% {slow:5.0f}ms부터")


async def main():
    limits = httpx2.Limits(max_connections=people, max_keepalive_connections=people)
    async with httpx2.AsyncClient(base_url="http://127.0.0.1:8000", limits=limits, timeout=30) as client:
        store.delete("popular")
        try:
            await client.get("/popular")
        except httpx2.ConnectError:
            sys.exit("서버가 꺼져 있어요. 다른 터미널에서 uv run fastapi run main.py 를 먼저 실행하세요")
        open_at = time.time() + wait
        save("open_at", open_at, 600)
        print(f"고객 {people}명이 {wait:.0f}초 뒤에 열리는 판매를 기다려요")
        await asyncio.gather(expire_list(open_at), *[customer(client) for _ in range(people)])
    show("인기 목록", "/popular")
    show("상품 상세", "/products")
    print(f"실패      {len(failed):4}번")


asyncio.run(main())
