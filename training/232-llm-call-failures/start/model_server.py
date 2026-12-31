"""연습용 모델 서버예요. 진짜 모델 대신 정해진 규칙으로 답해요. 이 파일은 고치지 않아요.

한도: 요청 1초에 20건, 입력 토큰 1초에 3,000개, 동시에 10건. 넘으면 429를 보내요.
요청 100건에 두 번쯤 500, 두 번쯤 529, 한 번쯤 10초 걸리는 응답이 섞여요.
모델 이름을 always-500, always-529, always-slow로 적으면 늘 그 응답이 와요.
always-drip은 답을 0.5초마다 조금씩 여섯 초 동안 보내요.
"""

import asyncio
import json
import math
import random
import re
import time

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

AT_ONCE, MAX_BYTES = 10, 100_000
GOOD = ("꼼꼼", "하루 만에", "사진과 같", "좋아했", "튼튼", "그대로", "알맞", "편해요", "자세", "매일 써")
CHAT = ("주문하신 상품은 결제한 다음 날 출고하고, 보통 이틀 안에 도착해요. 도서와 산간 지역은 하루나 이틀이 더 걸려요. "
        "받은 상품에 문제가 있으면 7일 안에 사진과 함께 문의해 주세요. 확인한 뒤 새 상품으로 바꿔 드리거나 환불해 드려요. "
        "포장을 뜯어 사용한 상품은 바꿔 드리기 어려워요. 배송 상태는 내 주문 화면에서 주문 번호로 확인할 수 있어요.")
BAD = ("일주일", "찍혀", "어두워", "망가졌", "냄새", "빠진 채", "답이 없", "안 닫혀", "잘못 인쇄")
app, luck, working = FastAPI(), random.Random(232), 0


class Bucket:
    """1초에 rate만큼 다시 차고, 가득 차면 rate에서 멈춰요."""

    def __init__(self, rate):
        self.rate, self.left, self.at = rate, rate, time.monotonic()

    def fill(self):
        now = time.monotonic()
        self.left = min(self.rate, self.left + (now - self.at) * self.rate)
        self.at = now

    def wait(self, need):
        """need만큼 차기까지 남은 초. 0이면 지금 쓸 수 있어요."""
        return max(0, need - self.left) / self.rate


requests, tokens = Bucket(20), Bucket(3000)


def fail(status, kind, code, message, **headers):
    body = {"error": {"message": message, "type": kind, "param": None, "code": code}}
    return JSONResponse(body, status, {k.replace("_", "-"): str(v) for k, v in headers.items()})


def verdict(review):
    """리뷰를 (답 글자, 거절 글)로 바꿔요."""
    if "가만두지" in review or "밤길" in review:
        return None, "다른 사람을 위협하는 글이라 도와드릴 수 없어요."
    good, bad = any(w in review for w in GOOD), any(w in review for w in BAD)
    label = "섞임" if good and bad else "좋음" if good else "나쁨" if bad else "보통"
    return json.dumps({"label": label, "reason": review.split("샀어요. ")[-1]}, ensure_ascii=False), None


async def drip():
    for piece in ["{"] + [" "] * 10 + ["}"]:
        yield piece
        await asyncio.sleep(0.5)


@app.post("/v1/chat/completions")
async def chat(request: Request):
    global working
    raw = await request.body()
    key = request.headers.get("authorization", "")
    if key not in ("Bearer practice-key", "Bearer empty-key"):
        return fail(401, "invalid_request_error", "invalid_api_key", "API 키가 틀렸어요")
    if len(raw) > MAX_BYTES:
        return fail(413, "invalid_request_error", "request_too_large", "요청이 100KB보다 커요")
    body = json.loads(raw)
    model = body.get("model")
    if model not in ("practice-model", "always-500", "always-529", "always-slow", "always-drip"):
        return fail(404, "invalid_request_error", "model_not_found", f"{model} 모델이 없어요")
    if not body.get("messages"):
        return fail(400, "invalid_request_error", None, "messages가 비었어요")
    if key.endswith("empty-key"):
        return fail(429, "insufficient_quota", "credit_balance_exhausted", "남은 금액이 없어요", x_should_retry="false")

    text = "".join(m["content"] for m in body["messages"])
    need = math.ceil(len(text) * 0.6)
    requests.fill(), tokens.fill()
    busy = max(requests.wait(1), tokens.wait(need))
    if busy or working >= AT_ONCE:
        what = "동시에 10건" if working >= AT_ONCE else "토큰 1초에 3,000개" if tokens.wait(need) else "요청 1초에 20건"
        return fail(429, "rate_limit_error", "rate_limit_exceeded", f"한도를 넘었어요: {what}", retry_after=max(1, math.ceil(busy)))
    requests.left, tokens.left, working = requests.left - 1, tokens.left - need, working + 1
    try:
        dice, seconds = luck.random(), luck.uniform(0.2, 0.4)
        dice = {"always-500": 0.01, "always-529": 0.03, "always-slow": 0.045}.get(model, dice)
        if dice < 0.02:
            return fail(500, "server_error", None, "서버 안에서 오류가 났어요")
        if dice < 0.04:
            return fail(529, "overloaded_error", None, "지금은 요청이 너무 많아요")
        await asyncio.sleep(10 if dice < 0.05 else seconds)
    finally:
        working -= 1

    if model == "always-drip":
        return StreamingResponse(drip(), media_type="application/json")
    found = re.search(r"<review>(.*)</review>", body["messages"][-1]["content"], re.S)
    answer, refusal = verdict(found[1].strip()) if found else (CHAT, None)
    limit, reason, used = body.get("max_tokens", 1000), "stop", math.ceil(len(answer or refusal) * 0.6)
    if used > limit:
        answer, reason, used = answer[: int(limit / 0.6)], "length", limit
    message = {"role": "assistant", "content": answer, "refusal": refusal}
    return {"id": "chatcmpl-practice", "object": "chat.completion", "model": "practice-model",
            "choices": [{"index": 0, "message": message, "finish_reason": reason}],
            "usage": {"prompt_tokens": need, "completion_tokens": used, "total_tokens": need + used}}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=19200, log_level="warning")
