"""늦는 응답 두 가지에 제한 시간을 다르게 적어 봐요."""

import asyncio
import time

import httpx2

from ask import HEADERS, MODEL_URL, make_payload


async def ask(model, read, total):
    """read는 다음 조각을 기다리는 시간, total은 요청 전체에 쓰는 시간이에요."""
    start = time.monotonic()
    timeout = httpx2.Timeout(read, connect=2)
    try:
        async with asyncio.timeout(total), httpx2.AsyncClient(base_url=MODEL_URL, headers=HEADERS, timeout=timeout) as client:
            response = await client.post("/chat/completions", json=make_payload("필통 샀어요.") | {"model": model})
            result = response.status_code
    except (httpx2.TimeoutException, TimeoutError) as error:
        result = type(error).__name__
    print(f"{model} · read {read}초 · 전체 {total}초: {result}, {time.monotonic() - start:.1f}초 걸림")


async def main():
    await ask("always-slow", None, None)
    await ask("always-slow", 3, None)
    await ask("always-drip", 3, None)
    await ask("always-drip", 3, 4)


asyncio.run(main())
