"""상태 코드가 200인 응답에서 쓸 수 있는 답만 꺼내요."""

from typing import Literal

from pydantic import BaseModel, ValidationError


class Verdict(BaseModel):
    label: Literal["좋음", "나쁨", "섞임"]
    reason: str


class BadAnswer(Exception):
    """200을 받았지만 쓸 수 없는 답이에요."""


def read_answer(body):
    """응답 본문에서 Verdict를 꺼내요. 쓸 수 없으면 BadAnswer를 내요."""
    choice = body["choices"][0]
    if choice["message"].get("refusal") or choice["finish_reason"] == "content_filter":
        raise BadAnswer("거절")
    if choice["finish_reason"] == "length":
        raise BadAnswer("잘림")
    try:
        return Verdict.model_validate_json(choice["message"]["content"])
    except ValidationError:
        raise BadAnswer("모양이 틀림") from None
