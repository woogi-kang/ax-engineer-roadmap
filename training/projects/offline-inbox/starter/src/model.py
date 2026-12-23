"""모델에 묻는 부분이에요. 받아서 그대로 써요.

LIVE가 False면 recorded.json에 적어 둔 실제 답을 돌려줘요. 그래서 누가 돌려도 결과가 같아요.
7단계에서 LIVE를 True로 바꾸면 내 컴퓨터의 Ollama에 물어요."""

import base64
import json
from pathlib import Path

from labels import LABELS, PHOTO_QUESTION

LIVE = False
MODEL = "d3:2b"
RECORDED = json.loads((Path(__file__).parent / "recorded.json").read_text(encoding="utf-8"))


def ask_label(text):
    """문의 하나를 묻고 {분류: 확률}을 돌려줘요"""
    if not LIVE:
        return RECORDED["labels"][text]
    import ollama

    response = ollama.systemone(
        model=MODEL,
        state=text,
        questions={
            "label": {
                "type": "choice",
                "instructions": "꽃집에 온 이 문의는 어느 분류에 맞나요?",
                "criteria": LABELS,
            }
        },
    )
    return response.answers["label"].probabilities


def ask_photo(path):
    """상자 사진에 찢어진 곳이 있을 확률을 돌려줘요"""
    if not LIVE:
        return RECORDED["photos"][Path(path).name]
    import ollama

    image = base64.b64encode(Path(path).read_bytes()).decode()
    response = ollama.systemone(
        model=MODEL,
        state="손님이 보낸 상자 사진이에요.",
        images=[image],
        questions={"q": {"type": "noul", "instructions": PHOTO_QUESTION}},
    )
    return response.answers["q"].noul
