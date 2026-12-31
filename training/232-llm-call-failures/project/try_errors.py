"""여러 가지 틀린 요청을 보내고 서버가 보낸 상태 코드와 오류 본문을 출력해요."""

import asyncio

import httpx2

from ask import HEADERS, MODEL_URL, make_payload

GOOD = make_payload("필통 샀어요. 포장이 꼼꼼해요.")
CASES = [
    ("올바른 요청", {}, HEADERS),
    ("빈 messages", {"messages": []}, HEADERS),
    ("틀린 API 키", {}, {"Authorization": "Bearer wrong-key"}),
    ("없는 모델", {"model": "practice-modle"}, HEADERS),
    ("너무 큰 요청", {"user": "가" * 40000}, HEADERS),
    ("서버 오류", {"model": "always-500"}, HEADERS),
    ("몰린 서버", {"model": "always-529"}, HEADERS),
    ("금액을 다 쓴 키", {}, {"Authorization": "Bearer empty-key"}),
]


def show(name, response):
    error = response.json().get("error", {})
    hints = {k: response.headers[k] for k in ("retry-after", "x-should-retry") if k in response.headers}
    print(response.status_code, name, "·", error.get("message", "답을 받았어요"), hints or "")


async def main():
    async with httpx2.AsyncClient(base_url=MODEL_URL, timeout=30) as client:
        for name, change, headers in CASES:
            show(name, await client.post("/chat/completions", json=GOOD | change, headers=headers))
        for name, text, count in (("한꺼번에 40건", "포장이 꼼꼼해요.", 40), ("긴 글 두 건", "포장이 꼼꼼해요. " * 400, 2)):
            await asyncio.sleep(1)
            calls = [client.post("/chat/completions", json=make_payload(text), headers=HEADERS) for _ in range(count)]
            show(name, next(r for r in await asyncio.gather(*calls) if r.status_code == 429))


asyncio.run(main())
