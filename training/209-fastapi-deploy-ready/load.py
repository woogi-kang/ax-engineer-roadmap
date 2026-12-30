"""여러 고객이 동시에 요청을 보내는 상황을 만들고, 응답과 걸린 시간을 재요. 코드는 읽지 않아도 돼요.

사용법: uv run load.py 150 1500 /products/1     고객 150명이 모두 합쳐 1,500번 요청해요
내 컴퓨터에서 실행한 서버에만 쓰세요.
"""

import asyncio
import sys
import time
from collections import Counter

import httpx2

people, total, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
answers, times = Counter(), []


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
    async with httpx2.AsyncClient(base_url="http://127.0.0.1:8000", limits=limits, timeout=20) as client:
        start = time.perf_counter()
        await asyncio.gather(*[customer(client, numbers) for _ in range(people)])
        seconds = time.perf_counter() - start
    times.sort()
    print("받은 응답     ", ", ".join(f"{answer} {count}번" for answer, count in answers.most_common()))
    print(f"걸린 시간    {seconds:.1f}초, 1초에 {total / seconds:.0f}번")
    print(f"가운데 고객  {times[total // 2] * 1000:.0f}ms")
    print(f"느린 5%      {times[total * 95 // 100] * 1000:.0f}ms부터")


asyncio.run(main())
