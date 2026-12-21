from typing import Literal

import ollama
from pydantic import BaseModel, Field, ValidationError

MODEL = "qwen3:4b"
PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}


class Item(BaseModel):
    menu: Literal["아메리카노", "라떼", "레몬 에이드"]
    qty: int = Field(ge=1, le=20)
    option: str = ""


class Order(BaseModel):
    items: list[Item]


def read_order(text: str, tries: int = 2) -> Order | None:
    """손님 말에서 주문을 뽑아 Order로 돌려줘요. 형식이 틀리면 한 번 더 물어요."""
    messages = [
        {"role": "system", "content": "손님 말에서 주문 메뉴, 개수, 옵션을 뽑아요. 메뉴는 아메리카노, 라떼, 레몬 에이드뿐이에요."},
        {"role": "user", "content": text},
    ]
    for attempt in range(1, tries + 1):
        response = ollama.chat(
            model=MODEL,
            messages=messages,
            think=False,
            format=Order.model_json_schema(),
            options={"temperature": 0, "seed": 7},
        )
        raw = response.message.content
        try:
            return Order.model_validate_json(raw)
        except ValidationError as error:
            print(f"[{attempt}번째 답이 형식에 맞지 않아요] {error.error_count()}곳")
            messages.append({"role": "assistant", "content": raw})
            messages.append({"role": "user", "content": f"형식이 틀렸어요. 다시 답해 주세요: {error}"})
    return None


if __name__ == "__main__":
    for text in ["라떼 두 잔이랑 레몬 에이드 하나요. 라떼는 얼음 적게요.",
                 "아아 하나 주세요",
                 "녹차 라떼 세 잔이요"]:
        print("손님:", text)
        order = read_order(text)
        if order is None:
            print("주문을 읽지 못했어요. 직원이 다시 여쭤볼게요.")
        else:
            total = 0
            for item in order.items:
                total += PRICES[item.menu] * item.qty
                print(f"- {item.menu} {item.qty}잔 {item.option}")
            print(f"합계 {total:,}원")
        print()
