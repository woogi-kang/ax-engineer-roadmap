from typing import Literal

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class Item(BaseModel):
    product: Literal["형광펜", "스프링노트", "볼펜"]
    qty: int = Field(ge=1, le=20)
    option: str = ""


class Order(BaseModel):
    items: list[Item]


model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)
reader = model.with_structured_output(Order)  # LLM API와 프롬프팅 5강의 format=과 검사를 대신해요.

order = reader.invoke("스프링노트 두 개랑 볼펜 하나요. 스프링노트는 줄 없는 걸로요.")
print(type(order).__name__, order)
for item in order.items:
    print("-", item.product, item.qty, item.option)
