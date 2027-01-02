"""모델에 요청 하나를 보내요."""

import asyncio
import os
import random
from collections import Counter

import httpx2

READ = float(os.environ.get("MODEL_SECONDS", 3))
TIMEOUT = httpx2.Timeout(READ, connect=2)
TRIES, MAX_WAIT, MAX_AFTER = 4, 8, 20
seen = Counter()


class CallFailed(Exception):
    """끝내 실패한 요청이에요. fatal이면 다른 요청을 보내도 똑같이 실패해요."""

    def __init__(self, status, message, fatal=False):
        super().__init__(f"{status} {message}")
        self.status, self.fatal = status, fatal


def worth_retry(response):
    """다시 보내 볼 만한 응답이면 True를 반환해요."""
    asked = response.headers.get("x-should-retry")
    if asked in ("true", "false"):
        return asked == "true"
    return response.status_code in (408, 409, 429) or response.status_code >= 500


def read_after(response):
    """retry-after 헤더에 적힌 초예요. 없거나 숫자가 아니면 0이에요."""
    try:
        return max(0, float(response.headers.get("retry-after", 0)))
    except ValueError:
        return 0


def wait_time(n, after=0):
    """n번째 실패 뒤에 기다릴 초예요. 서버가 알려 준 시간에 무작위 시간을 더해요."""
    return after + random.uniform(0, min(MAX_WAIT, 2 ** (n - 1)))


async def send(client, payload, pace=None):
    """성공하면 응답 본문을 반환하고, 끝내 실패하면 CallFailed를 내요."""
    for n in range(1, TRIES + 1):
        if pace:
            await pace.wait()
        after = 0
        try:
            response = await client.post("/chat/completions", json=payload)
        except httpx2.TransportError as error:
            seen[type(error).__name__] += 1
            problem = CallFailed(None, type(error).__name__)
        else:
            status = response.status_code
            seen[status] += 1
            if status == 200:
                return response.json()
            retry = worth_retry(response)
            fatal = status in (401, 402, 403, 404) or (status == 429 and not retry)
            problem = CallFailed(status, response.text[:200], fatal)
            after = read_after(response)
            if not retry or after > MAX_AFTER:
                raise problem
        if n < TRIES:
            await asyncio.sleep(wait_time(n, after))
    raise problem
