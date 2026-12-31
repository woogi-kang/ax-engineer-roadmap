"""리뷰를 분류해서 results.db에 저장해요. 사용법: uv run classify.py [건수]"""

import asyncio
import json
import os
import sys
import time

import httpx2

import call
import store
from ask import HEADERS, MODEL, MODEL_URL, make_payload
from pace import Pace
from verdict import BadAnswer, read_answer

JOB = f"reviews-v1 {MODEL}"  # 프롬프트를 고치면 v2로 바꿔요
AT_ONCE, PER_SECOND = int(os.environ.get("AT_ONCE", 8)), 18
JOB_SECONDS = call.READ * 10
slots, pace, stop, failed = asyncio.Semaphore(AT_ONCE), Pace(PER_SECOND), asyncio.Event(), {}


async def judge(client, text):
    """(상태, 답, 토큰 수)를 반환해요. 잘린 답은 최대 길이를 늘려 한 번만 더 받아요."""
    tokens = 0
    for max_tokens in (80, 320):
        body = await call.send(client, make_payload(text, max_tokens), pace)
        tokens += body["usage"]["total_tokens"]
        try:
            return "완료", read_answer(body), tokens
        except BadAnswer as problem:
            reason = str(problem)
        if reason != "잘림":
            break
    return f"확인 필요({reason})", None, tokens


async def work(client, review):
    async with slots:
        if stop.is_set():
            return
        try:
            async with asyncio.timeout(JOB_SECONDS):
                status, answer, tokens = await judge(client, review["text"])
        except (call.CallFailed, TimeoutError) as error:
            failed[review["id"]] = str(error) or "전체 시간 초과"
            if getattr(error, "fatal", False):
                stop.set()
            return
        except (LookupError, TypeError, ValueError) as error:  # 응답의 모양이 달라도 다른 리뷰는 계속 처리해요
            failed[review["id"]] = f"응답을 읽지 못했어요: {error!r}"
            return
        store.save(JOB, review["id"], status, answer, tokens)


async def main():
    with open("reviews.jsonl", encoding="utf-8") as f:
        reviews = [json.loads(line) for line in f][: int(sys.argv[1]) if sys.argv[1:] else None]
    done = store.done_ids(JOB)
    todo = [r for r in reviews if r["id"] not in done]
    print(f"전체 {len(reviews)}건, 이미 끝난 {len(reviews) - len(todo)}건, 보낼 {len(todo)}건")
    start = time.monotonic()
    async with httpx2.AsyncClient(base_url=MODEL_URL, headers=HEADERS, timeout=call.TIMEOUT) as client:
        await asyncio.gather(*(work(client, r) for r in todo))
    print(f"{time.monotonic() - start:.1f}초, 받은 응답: {dict(call.seen)}")
    print(f"저장하지 못한 리뷰 {len(failed)}건", list(failed.items())[:3])
    for status, label, count in store.summary(JOB):
        print(f"{count:>4}건 {status} {label or ''}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n멈췄어요. 저장한 결과 {len(store.done_ids(JOB))}건")
