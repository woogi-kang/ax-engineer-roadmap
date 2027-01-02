"""리뷰 200건을 보내면서 동시에 보내는 수를 바꿔 봐요. 1분 반쯤 걸려요."""

import asyncio
import json
import time

import httpx2

import call
from ask import HEADERS, MODEL_URL, make_payload
from pace import Pace


async def run(reviews, at_once, pace=None):
    call.seen.clear()
    slots = asyncio.Semaphore(at_once)

    async def one(review):
        async with slots:
            return await call.send(client, make_payload(review["text"]), pace)

    start = time.monotonic()
    async with httpx2.AsyncClient(base_url=MODEL_URL, headers=HEADERS, timeout=call.TIMEOUT) as client:
        answers = await asyncio.gather(*(one(r) for r in reviews), return_exceptions=True)
    failed = sum(isinstance(a, Exception) for a in answers)
    sent = sum(call.seen.values())
    speed = "1초에 18건씩" if pace else "속도 제한 없이"
    print(f"동시에 {at_once:>3}건, {speed}: {time.monotonic() - start:4.1f}초, 보낸 요청 {sent}번, 429 {call.seen[429]}번, 실패 {failed}건")
    await asyncio.sleep(2)


async def main():
    with open("reviews.jsonl", encoding="utf-8") as f:
        reviews = [json.loads(line) for line in f][:200]
    for at_once in (3, 6, 20, 200):
        await run(reviews, at_once)
    await run(reviews, 8, Pace(18))


asyncio.run(main())
