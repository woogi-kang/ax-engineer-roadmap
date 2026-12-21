from typing import Literal

import ollama
from pydantic import BaseModel

from chunks import MANUAL, split_paragraphs

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


class Fact(BaseModel):
    menu: str
    relation: Literal["들어감", "섞일 수 있음", "바꿀 수 있음"]
    ingredient: str


class Facts(BaseModel):
    facts: list[Fact]


def extract(text: str) -> list[Fact]:
    """조각 하나에서 (메뉴, 관계, 재료) 사실을 뽑아요."""
    prompt = f"""[지시]
아래 자료에서 메뉴와 재료 사이의 사실을 모두 뽑아요.
- 들어감: 메뉴에 그 재료가 들어가요.
- 섞일 수 있음: 메뉴에 그 재료가 아주 적게 섞일 수 있어요.
- 바꿀 수 있음: 메뉴의 재료를 그 재료로 바꿀 수 있어요.
메뉴 이름과 재료 이름은 자료에 적힌 낱말 그대로 써요. 한 메뉴에 재료가 여럿이면 사실을 따로따로 적어요.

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
            print(f"  ({fact.menu}) -[{fact.relation}]-> ({fact.ingredient})")
