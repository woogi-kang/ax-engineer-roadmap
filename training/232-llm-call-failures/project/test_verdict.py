import pytest

from verdict import BadAnswer, read_answer

GOOD = '{"label": "좋음", "reason": "포장이 꼼꼼해요"}'


def body(content, reason="stop", refusal=None):
    return {"choices": [{"message": {"content": content, "refusal": refusal}, "finish_reason": reason}]}


def test_good():
    assert read_answer(body(GOOD)).label == "좋음"


@pytest.mark.parametrize(
    "answer, kind",
    [
        (body(GOOD[:20], "length"), "잘림"),
        (body(GOOD, "length"), "잘림"),
        (body(None, refusal="도와드릴 수 없어요"), "거절"),
        (body("", "content_filter"), "거절"),
        (body(GOOD.replace("좋음", "보통")), "모양이 틀림"),
        (body("좋음이에요"), "모양이 틀림"),
        (body(None), "모양이 틀림"),
    ],
)
def test_bad(answer, kind):
    with pytest.raises(BadAnswer, match=kind):
        read_answer(answer)
