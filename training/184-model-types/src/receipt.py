import sys

import ollama
from pydantic import BaseModel

MODEL = "qwen3.5:2b"
PROMPT = "영수증에 적힌 가게 이름, 날짜, 품목, 합계를 그대로 옮겨 주세요. amount는 그 줄의 금액이에요."


class Item(BaseModel):
    name: str
    qty: int
    amount: int


class Receipt(BaseModel):
    store: str
    date: str
    items: list[Item]
    total: int


def read_receipt(path):
    """영수증 사진을 읽어 Receipt로 돌려줘요"""
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "user", "content": PROMPT, "images": [path]},
        ],
        format=Receipt.model_json_schema(),
        think=False,
        options={"temperature": 0, "num_ctx": 4096},
    )
    return Receipt.model_validate_json(response.message.content)


def check(receipt):
    """품목 금액을 코드로 더해 합계와 견줘요"""
    added = sum(item.amount for item in receipt.items)
    return added == receipt.total, added


if __name__ == "__main__":
    receipt = read_receipt(sys.argv[1])
    print(receipt.store, receipt.date or "날짜 없음")
    for item in receipt.items:
        print(f"  {item.name} {item.qty}개 {item.amount:,}원")
    ok, added = check(receipt)
    print(f"적힌 합계 {receipt.total:,}원, 더한 합계 {added:,}원")
    print("맞아요" if ok else "사람이 다시 봐요")
