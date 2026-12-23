from typing import Literal

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class Item(BaseModel):
    menu: Literal["아메리카노", "라떼", "레몬 에이드"]
    qty: int = Field(ge=1, le=20)
    option: str = ""


class Order(BaseModel):
    items: list[Item]


model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
reader = model.with_structured_output(Order)  # LLM 5강의 format=과 검사를 한 번에 해 줘요.

order = reader.invoke("라떼 두 잔이랑 레몬 에이드 하나요. 라떼는 얼음 적게요.")
print(type(order).__name__, order)
for item in order.items:
    print("-", item.menu, item.qty, item.option)
