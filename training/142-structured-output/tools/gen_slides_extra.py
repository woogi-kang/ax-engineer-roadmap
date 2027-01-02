"""142강 슬라이드에만 쓰는 실제 출력을 받아요. README의 출력은 gen_responses.py가 받고, 파일 번호가 달라서 서로 덮어쓰지 않아요.

    uv run --with ollama --with pydantic tools/gen_slides_extra.py

src/order.py의 Order와, 거기서 쓰는 설정(temperature 0, seed 7)으로 주문을 읽어요. 결과는 tools/out/142-06.txt~142-13.txt에 저장해요. 이미 있는 파일은 건너뛰어요. 다시 받으려면 그 파일을 지우고 실행해요.
"""

import sys
from pathlib import Path
from typing import Literal

import ollama
from pydantic import BaseModel, Field, ValidationError

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "src"))
from order import MODEL, Order  # noqa: E402

SYSTEM = "고객 말에서 주문 상품, 개수, 옵션을 뽑아요. 상품은 형광펜, 스프링노트, 볼펜뿐이에요."
OPT = {"temperature": 0, "seed": 7}


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def todo(case_id: str) -> bool:
    return not (OUT / f"{case_id}.txt").exists()


def ask(text: str, fmt=None) -> str:
    kw = {"format": fmt} if fmt else {}
    r = ollama.chat(model=MODEL, messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}], options=OPT, **kw)
    return r.message.content


# 1. format을 붙였을 때 모델이 쓴 글자와 검사를 통과한 객체
if todo("142-06"):
    raw = ask("스프링노트 두 개랑 볼펜 하나요. 스프링노트는 줄 없는 걸로요.", Order.model_json_schema())
    order = Order.model_validate_json(raw)
    save("142-06", f"{raw}\n---\n{order!r}\n---\n{order.items[0].product} {order.items[0].qty}")

# 2. format 없이 받은 첫 답과 검사 오류
if todo("142-07"):
    raw = ask("스프링노트 두 개랑 볼펜 하나요. 스프링노트는 줄 없는 걸로요.")
    try:
        Order.model_validate_json(raw)
        err = "(검사를 통과했어요)"
    except ValidationError as error:
        err = f"{error}\n---\nerror_count: {error.error_count()}"
    save("142-07", f"{raw}\n---\n{err}")

# 3. 검사에서 걸리는 오류 두 가지: 직접 적은 틀린 JSON (모델 호출 없음)
try:
    Order.model_validate_json('{"items": [{"product": "미니 스프링노트", "qty": 0}]}')
except ValidationError as error:
    save("142-08", f"{error}\n---\nerror_count: {error.error_count()}")


# 3-1. 답이 중간에서 잘린 JSON과 범위를 넘는 개수 (모델 호출 없음)
for case_id, raw in (("142-12", '{"items": [{"product": "스프링노트", "qty": 2, "opt'), ("142-13", '{"items": [{"product": "스프링노트", "qty": 30}]}')):
    try:
        Order.model_validate_json(raw)
    except ValidationError as error:
        save(case_id, f"{raw}\n---\n{error}")


# 4. 목록에 없는 상품을 적을 값으로 "없음"을 추가하면
class Item2(BaseModel):
    product: Literal["형광펜", "스프링노트", "볼펜", "없음"]
    qty: int = Field(ge=1, le=20)
    option: str = ""


class Order2(BaseModel):
    items: list[Item2]


if todo("142-09"):
    raw = ask("미니 스프링노트 세 개요", Order2.model_json_schema())
    save("142-09", f"{raw}\n---\n{Order2.model_validate_json(raw)!r}")


# 5. 연락처 뽑기
class Contact(BaseModel):
    name: str
    phone: str
    pickup: str


text = "내일 오전 10시에 스탬프 찾으러 갈게요. 김하늘이고 번호는 010-1234-5678이에요."
if todo("142-10"):
    r = ollama.chat(model=MODEL, messages=[{"role": "user", "content": "고객 메시지에서 이름, 전화번호, 찾으러 오는 때를 뽑아요.\n\n" + text}],
                    format=Contact.model_json_schema(), options=OPT)
    save("142-10", f"{text}\n---\n{Contact.model_validate_json(r.message.content)!r}")

# 6. "없음" 값을 추가하고 system 메시지에도 규칙 한 줄을 적으면
if todo("142-11"):
    rule = SYSTEM + " 상품 목록에 없는 것을 주문하면 product를 없음으로 적어요."
    r = ollama.chat(model=MODEL, messages=[{"role": "system", "content": rule}, {"role": "user", "content": "미니 스프링노트 세 개요"}],
                    format=Order2.model_json_schema(), options=OPT)
    save("142-11", f"{rule}\n---\n{r.message.content}\n---\n{Order2.model_validate_json(r.message.content)!r}")
