"""고객 여러 명이 쉬지 않고 요청을 보내는 부하 테스트예요. 코드는 읽지 않아도 돼요.

사용법: uv run load.py 150 1500 /products/1     고객 150명이 모두 1,500번
로그인이 필요한 주소는 토큰을 앞에 적어요: TOKEN=$CUSTOMER uv run load.py 50 500 /orders
내 컴퓨터에서 실행한 서버에만 쓰세요.
"""

import asyncio
import os
import sys
import time
from collections import Counter

import httpx2

people, total, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
answers, times = Counter(), []
token = os.environ.get("TOKEN")
headers = {"Authorization": f"Bearer {token}"} if token else {}


async def customer(client, numbers):
    for _ in numbers:
        start = time.perf_counter()
        try:
            answers[(await client.get(path)).status_code] += 1
        except httpx2.HTTPError as error:
            answers[type(error).__name__] += 1
        times.append(time.perf_counter() - start)


async def main():
    numbers = iter(range(total))
    limits = httpx2.Limits(max_connections=people)
    async with httpx2.AsyncClient(
        base_url="http://127.0.0.1:8000", headers=headers, limits=limits, timeout=60
    ) as client:
        start = time.perf_counter()
        await asyncio.gather(*[customer(client, numbers) for _ in range(people)])
        seconds = time.perf_counter() - start
    times.sort()
    print("받은 응답     ", ", ".join(f"{answer} {count}번" for answer, count in answers.most_common()))
    print(f"걸린 시간    {seconds:.1f}초, 1초에 {total / seconds:.0f}번")
    print(f"가운데 고객  {times[total // 2] * 1000:.0f}ms")
    print(f"느린 5%      {times[total * 95 // 100] * 1000:.0f}ms부터")


asyncio.run(main())
