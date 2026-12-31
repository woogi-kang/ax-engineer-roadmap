"""한 고객이 문의 30건을 동시에 보내요. 하루 한도 3,000토큰이 지켜지는지 비교해요."""

import asyncio

import httpx2

import call
import chat
import quota
from ask import HEADERS, MODEL_URL

QUESTION = "어제 주문한 스프링노트가 아직 도착하지 않았어요. 언제 받을 수 있나요? 그리고 상자가 찍혀서 오면 교환할 수 있나요?"


async def check_then_add(client, customer):
    """먼저 확인하고, 답을 받은 뒤에 더해요."""
    if quota.used_today(customer) >= quota.LIMIT:
        return None
    messages = [{"role": "system", "content": chat.RULES}, {"role": "user", "content": QUESTION}]
    body = await call.send(client, {"model": chat.MODEL, "messages": messages, "max_tokens": chat.MAX_TOKENS})
    quota.conn.execute(
        "INSERT INTO usage VALUES (date('now', '+9 hours'), ?, ?) "
        "ON CONFLICT (day, customer) DO UPDATE SET tokens = tokens + excluded.tokens",
        (customer, body["usage"]["total_tokens"]),
    )
    return "답"


async def main():
    quota.conn.execute("DELETE FROM usage")
    async with httpx2.AsyncClient(base_url=MODEL_URL, headers=HEADERS, timeout=call.TIMEOUT) as client:
        first = await asyncio.gather(*(check_then_add(client, "haneul") for _ in range(30)))
        await asyncio.sleep(2)
        second = await asyncio.gather(*(chat.answer(client, "sora", QUESTION) for _ in range(30)))
    for name, customer, answers in (("확인한 뒤 나중에 더하기", "haneul", first), ("먼저 더하고 정산하기", "sora", second)):
        passed = sum(a is not None for a in answers)
        print(f"{name}: 답 {passed}건, 거절 {30 - passed}건, 쓴 토큰 {quota.used_today(customer):,}개")


asyncio.run(main())
