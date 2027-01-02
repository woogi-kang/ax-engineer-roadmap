from typing import Literal

import ollama
from pydantic import BaseModel

from chunks import MANUAL, split_paragraphs

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


class Fact(BaseModel):
    product: str
    relation: Literal["들어감", "묻을 수 있음", "바꿀 수 있음"]
    material: str


class Facts(BaseModel):
    facts: list[Fact]


def extract(text: str) -> list[Fact]:
    """조각 하나에서 (상품, 관계, 소재) 사실을 뽑아요."""
    prompt = f"""[지시]
아래 자료에서 상품과 소재 사이의 사실을 모두 뽑아요.
- 들어감: 상품에 그 소재가 들어가요.
- 묻을 수 있음: 상품에 그 소재가 아주 적게 묻을 수 있어요.
- 바꿀 수 있음: 상품의 소재를 그 소재로 바꿀 수 있어요.
상품 이름과 소재 이름은 자료에 적힌 낱말 그대로 써요. 한 상품에 소재가 여럿이면 사실을 따로따로 적어요.

[자료]
<doc>
{text}
</doc>"""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format=Facts.model_json_schema(),
        options={"temperature": 0, "seed": 7},
    )
    return Facts.model_validate_json(response.message.content).facts


if __name__ == "__main__":
    for chunk in split_paragraphs(MANUAL / "allergy.md"):
        print(f"== allergy.md#{chunk['no']} ==")
        for fact in extract(chunk["content"]):
            print(f"  ({fact.product}) -[{fact.relation}]-> ({fact.material})")
