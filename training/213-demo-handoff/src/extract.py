from typing import Literal

import ollama
from pydantic import BaseModel, Field, ValidationError

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


class Item(BaseModel):
    product: str
    qty: int = Field(ge=0)


class Order(BaseModel):
    change: bool  # 바꾸기, 취소, 불만
    allergy: bool  # 알레르기나 피해야 하는 소재 이야기
    items: list[Item]
    day: str
    time: str
    way: Literal["방문 수령", "퀵", "없음"]


SYSTEM = """문구 쇼핑몰의 단체 주문 글에서 항목을 채워요. 글에 적힌 말을 그대로 옮겨요.
글에 정말 없을 때만 "없음"이라고 써요. 개수가 없으면 0이에요.
change는 이미 한 주문을 바꾸거나 취소하거나 불만을 말하면 true예요.
allergy는 알레르기나 피해야 하는 소재 이야기가 있으면 true예요.

글: 4월 2일 오전 11시에 가위 8개 가지러 갈게요.
답: {"change": false, "allergy": false, "items": [{"product": "가위", "qty": 8}], "day": "4월 2일", "time": "오전 11시", "way": "방문 수령"}
글: 테이프 40개 퀵 되나요? 다음 달 5일이에요.
답: {"change": false, "allergy": false, "items": [{"product": "테이프", "qty": 40}], "day": "다음 달 5일", "time": "없음", "way": "퀵"}
글: 지난주에 맞춘 명찰 취소할게요.
답: {"change": true, "allergy": false, "items": [{"product": "명찰", "qty": 0}], "day": "지난주", "time": "없음", "way": "없음"}"""


def read_order(text: str) -> Order | None:
    """글에서 주문 항목만 뽑아요. 판정은 하지 않아요."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"글: {text}\n답:"}],
        format=Order.model_json_schema(),
        options={"temperature": 0, "seed": 7, "num_predict": 300},
    )
    try:
        return Order.model_validate_json(response.message.content)
    except ValidationError:
        return None
