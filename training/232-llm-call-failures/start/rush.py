"""리뷰 300건을 한꺼번에 보내요. 처음에 만든 코드라 실패를 다루지 않아요."""

import asyncio
import json
from collections import Counter

import httpx2

from ask import HEADERS, MODEL_URL, make_payload

seen = Counter()


async def ask(client, review):
    response = await client.post("/chat/completions", json=make_payload(review["text"]))
    seen[response.status_code] += 1
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


async def main():
    with open("reviews.jsonl", encoding="utf-8") as f:
        reviews = [json.loads(line) for line in f]
    async with httpx2.AsyncClient(base_url=MODEL_URL, headers=HEADERS) as client:
        answers = await asyncio.gather(*(ask(client, r) for r in reviews), return_exceptions=True)
    print("상태 코드마다 받은 응답:", dict(seen))
    for answer in answers:
        if isinstance(answer, Exception):
            raise answer
    with open("answers.json", "w", encoding="utf-8") as f:
        json.dump(answers, f, ensure_ascii=False)


asyncio.run(main())
