"""모델에 요청 하나를 보내요."""

import os
from collections import Counter

import httpx2

READ = float(os.environ.get("MODEL_SECONDS", 3))
TIMEOUT = None
seen = Counter()


class CallFailed(Exception):
    """끝내 실패한 요청이에요. fatal이면 다른 요청을 보내도 똑같이 실패해요."""

    def __init__(self, status, message, fatal=False):
        super().__init__(f"{status} {message}")
        self.status, self.fatal = status, fatal


async def send(client, payload, pace=None):
    """성공하면 응답 본문을 반환하고, 끝내 실패하면 CallFailed를 내요."""
    response = await client.post("/chat/completions", json=payload)
    seen[response.status_code] += 1
    if response.status_code != 200:
        raise CallFailed(response.status_code, response.text[:200])
    return response.json()
