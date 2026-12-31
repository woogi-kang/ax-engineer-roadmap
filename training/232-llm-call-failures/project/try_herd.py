"""100건을 한꺼번에 보낸 뒤 다시 보내요. 기다리는 시간이 모두 같을 때와 무작위일 때를 비교해요."""

import asyncio
import json
import random
import time

import httpx2

import call
from ask import HEADERS, MODEL_URL, make_payload


def same(n, after=0):
    return after + 2 ** (n - 1)


def mixed(n, after=0):
    return after + random.uniform(0, 2 ** (n - 1))


async def run(name, wait_time, reviews):
    call.wait_time = wait_time
    call.seen.clear()
    start = time.monotonic()
    async with httpx2.AsyncClient(base_url=MODEL_URL, headers=HEADERS, timeout=call.TIMEOUT) as client:
        calls = [call.send(client, make_payload(r["text"])) for r in reviews]
        answers = await asyncio.gather(*calls, return_exceptions=True)
    failed = sum(isinstance(a, Exception) for a in answers)
    print(f"{name}: 성공 {100 - failed}건, 실패 {failed}건, 429 {call.seen[429]}번, {time.monotonic() - start:.1f}초")
    await asyncio.sleep(2)


async def main():
    with open("reviews.jsonl", encoding="utf-8") as f:
        reviews = [json.loads(line) for line in f][:100]
    await run("모두 1, 2, 4초", same, reviews)
    await run("0초부터 1, 2, 4초 사이", mixed, reviews)


asyncio.run(main())
