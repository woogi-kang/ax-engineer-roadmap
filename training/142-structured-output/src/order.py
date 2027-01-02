from typing import Literal

import ollama
from pydantic import BaseModel, Field, ValidationError

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}


class Item(BaseModel):
    product: Literal["형광펜", "스프링노트", "볼펜"]
    qty: int = Field(ge=1, le=20)
    option: str = ""


class Order(BaseModel):
    items: list[Item]


def read_order(text: str, tries: int = 2) -> Order | None:
    """고객 말에서 주문을 뽑아 Order에 담아요. 형식이 틀리면 한 번 더 물어요."""
    messages = [
        {"role": "system", "content": "고객 말에서 주문 상품, 개수, 옵션을 뽑아요. 상품은 형광펜, 스프링노트, 볼펜뿐이에요."},
        {"role": "user", "content": text},
    ]
    for attempt in range(1, tries + 1):
        response = ollama.chat(
            model=MODEL,
            messages=messages,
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
    for text in ["스프링노트 두 개랑 볼펜 하나요. 스프링노트는 줄 없는 걸로요.",
                 "하이라이터 하나 주세요",
                 "미니 스프링노트 세 개요"]:
        print("고객:", text)
        order = read_order(text)
        if order is None:
            print("주문을 읽지 못했어요. 상담원이 다시 여쭤볼게요.")
        else:
            total = 0
            for item in order.items:
                total += PRICES[item.product] * item.qty
                print(f"- {item.product} {item.qty}개 {item.option}")
            print(f"합계 {total:,}원")
        print()
