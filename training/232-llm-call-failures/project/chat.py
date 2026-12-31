"""고객의 문의에 답해요. 부르기 전에 한도를 확인하고, 부른 뒤에 실제로 쓴 만큼만 남겨요."""

import call
import quota
from ask import MODEL

RULES = "온라인 문구 쇼핑몰의 상담원이에요. 배송과 교환 문의에 다섯 문장 안으로 답해요."
MAX_TOKENS = 200
HANDOVER = "바로 답하기 어려운 문의라 상담원에게 전달했어요."


async def answer(client, customer, question):
    """답을 반환해요. 오늘 한도를 넘으면 None을 반환해요."""
    need = len(RULES) + len(question) + MAX_TOKENS
    day = quota.reserve(customer, need)
    if day is None:
        return None
    used = need  # 응답을 받지 못하면 미리 더한 만큼을 그대로 둬요
    try:
        messages = [{"role": "system", "content": RULES}, {"role": "user", "content": question}]
        body = await call.send(client, {"model": MODEL, "messages": messages, "max_tokens": MAX_TOKENS})
        used = body["usage"]["total_tokens"]
        choice = body["choices"][0]
        ok = choice["finish_reason"] == "stop" and not choice["message"].get("refusal")
        return choice["message"]["content"] if ok else HANDOVER
    except call.CallFailed as error:
        if error.status is not None:
            used = 0  # 오류 응답이면 답을 만들기 전에 끝났다고 봐요
        raise
    finally:
        quota.settle(day, customer, need, used)
