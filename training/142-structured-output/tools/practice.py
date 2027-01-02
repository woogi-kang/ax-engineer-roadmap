"""142강 "직접 해 보기"(practice.json)를 만들어요. 모델은 호출하지 않고 tools/out에 받아 둔 답을 써요.

    python3 tools/practice.py   # pydantic이 있는 파이썬으로 실행해요
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARTS = ["주문 형식 정하기", "Ollama에 형식 넘기기", "받은 답 검사하기", "실패하면 다시 묻기", "검사를 통과한 틀린 답", "업무에 적용하기"]
CLS = '''from typing import Literal
from pydantic import BaseModel, Field, ValidationError

class Item(BaseModel):
    product: Literal["형광펜", "스프링노트", "볼펜"]
    qty: int = Field(ge=1, le=20)
    option: str = ""

class Order(BaseModel):
    items: list[Item]

'''
RAW6 = (HERE / "out/142-06.txt").read_text(encoding="utf-8").split("\n---\n")[0]
RAW9 = (HERE / "out/142-09.txt").read_text(encoding="utf-8").split("\n---\n")[0]
SAY = (HERE / "out/142-07.txt").read_text(encoding="utf-8").split("\n")[0].strip()

# (id, chain, page, part, title, 처음 코드, 고친 코드(없으면 처음 코드로 실행), 안내)
CELLS = [
    ("r2a", "a", 6, 0, "주문을 검사하고 수량 꺼내기",
     CLS + '''order = Order.model_validate_json('{"items": [{"product": "스프링노트", "qty": 2}]}')
print(order)
print(order.items[0].qty * 4500)''', None, None),
    ("r2b", "a", 7, 0, "정한 형식과 다른 값을 넣고 틀린 위치 찾기",
     '''raw = '{"items": [{"product": "미니 스프링노트", "qty": 0}]}'
try:
    Order.model_validate_json(raw)
except ValidationError as error:
    print(f"틀린 곳 {error.error_count()}개")
    for e in error.errors():
        print(e["loc"], "·", e["msg"])''', None, None),
    ("r2c", "c", 6, 0, "새 상품 바인더 받기",
     CLS + '''for raw in ['{"items": [{"product": "바인더", "qty": 1}]}',
            '{"items": [{"product": "미니 스프링노트", "qty": 1}]}']:
    try:
        print(Order.model_validate_json(raw))
    except ValidationError:
        print("검사에 실패했어요")''', ('"볼펜"]\n', '"볼펜", "바인더"]\n'),
     "바인더를 새로 팔기 시작했어요. 첫 번째 주문은 통과하고 미니 스프링노트는 그대로 실패하도록 Item을 고쳐 보세요."),
    ("r3a", "d", 8, 1, "옵션을 꼭 있어야 하는 필드로 바꾸기",
     CLS + '''schema = Order.model_json_schema()["$defs"]["Item"]
print("받는 상품:", schema["properties"]["product"]["enum"])
print("꼭 있어야 하는 필드:", schema["required"])''', ('option: str = ""', "option: str"),
     "required에 option도 나오도록 Item을 한 곳만 고쳐 보세요. 기본값이 있는 필드는 required에 들어가지 않아요."),
    ("r3b", "b", 10, 1, "스키마에 맞지 않는 후보 지우기",
     '''PRODUCTS = ["형광펜", "스프링노트", "볼펜"]
candidates = ["미", "스", "형", "볼"]  # 과정을 보려고 만든 후보예요

for piece in candidates:
    kept = []
    for product in PRODUCTS:
        if product.startswith(piece):
            kept.append(product)
    print(piece, "→", kept if kept else "지워요")''', None, None),
    ("r4a", "a", 12, 2, "모델이 쓴 답을 객체로 바꾸기",
     f'''raw = '{RAW6}'  # 모델이 실제로 쓴 답

order = Order.model_validate_json(raw)
print(repr(order))
print(order.items[0].product, order.items[0].qty)''', None, None),
    ("r4b", "a", 13, 2, "중간에 잘린 답 검사하기",
     '''raw = '{"items": [{"product": "스프링노트", "qty": 2, "opt'  # 길이 제한에 걸려 잘린 답
try:
    Order.model_validate_json(raw)
except ValidationError as error:
    print(error.errors()[0]["msg"])''', None, None),
    ("r5a", "a", 14, 3, "두 번째 답까지 확인하기",
     f'''def read_order(answers):
    """모델을 호출하지 않고 정해 둔 답을 차례로 검사해요"""
    for attempt, raw in enumerate(answers, 1):
        try:
            return Order.model_validate_json(raw)
        except ValidationError:
            print(f"[{{attempt}}번째 답이 형식에 맞지 않아요]")
            return None  # 여기를 고쳐요

BAD = "{SAY} 스프링노트 2개"
GOOD = '{{"items": [{{"product": "스프링노트", "qty": 2}}]}}'
print(read_order([BAD, GOOD]))
print(read_order([BAD, BAD]))''', ("            return None  # 여기를 고쳐요", "    return None"),
     "지금은 첫 번째 답이 틀리면 바로 None을 반환해요. 두 번째 답이 맞으면 주문을 반환하고, 둘 다 틀렸을 때만 None을 반환하게 고쳐 보세요."),
    ("r5b", "a", 15, 3, "다시 물을 때 필드 이름 알려 주기",
     f'''try:
    Order.model_validate_json("{SAY} 스프링노트 2개")
except ValidationError as error:
    message = f"형식이 틀렸어요. 다시 답해 주세요: {{error}}"  # 이 줄을 고쳐요

for name in ["items", "product", "qty", "option"]:
    print(name, "있어요" if f'"{{name}}"' in message else "없어요")''',
     ('{error}"  # 이 줄을 고쳐요', '{error}" + \'{"items": [{"product": "상품 이름", "qty": 1, "option": ""}]}\''),
     "오류 내용만으로는 필드 이름을 알 수 없어요. 원하는 JSON의 짧은 예시를 덧붙여 네 줄이 모두 \"있어요\"로 끝나게 고쳐 보세요."),
    ("r6a", "a", 17, 4, "검사를 통과한 빈 주문 찾기",
     f'''answers = {{"하이라이터 하나 주세요": '{{"items": []}}',
           "미니 스프링노트 세 개요": '{RAW9}'}}

for text, raw in answers.items():
    order = Order.model_validate_json(raw)
    if order is None:  # 이 줄을 고쳐요
        print(text, "→ 상담원에게 넘겨요")
    else:
        print(text, "→ 품목", len(order.items), "개")''', ("if order is None:", "if not order.items:"),
     "두 답 모두 검사를 통과했어요. 품목이 없는 첫 번째 주문은 상담원에게 넘기도록 조건을 고쳐 보세요. 상품이 바뀐 두 번째 주문은 이 조건으로 찾지 못해요."),
    ("r6b", "b", 18, 4, "목록에 없는 상품 건너뛰기",
     '''PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}
items = [("스프링노트", 1), ("없음", 3)]  # 직접 적은 예시예요

total = 0
for product, qty in items:
    total += PRICES[product] * qty
    print(f"- {product} {qty}개")
print(f"합계 {total:,}원")''',
     ("for product, qty in items:\n", 'for product, qty in items:\n    if product == "없음":\n        print("- 목록에 없는 상품이 있어요. 상담원이 다시 여쭤볼게요.")\n        continue\n'),
     "PRICES에 \"없음\"이 없어서 KeyError로 멈춰요. \"없음\"이 나오면 \"- 목록에 없는 상품이 있어요. 상담원이 다시 여쭤볼게요.\"를 출력하고 다음 품목으로 넘어가게 고쳐 보세요."),
    ("r7a", "a", 20, 5, "가격표로 합계 계산하기",
     f'''raw = '{RAW6}'
PRICES = {{"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}}

order = Order.model_validate_json(raw)
total = 0
for item in order.items:
    total += PRICES[item.product] * item.qty
    print(f"- {{item.product}} {{item.qty}}개 {{item.option}}")
print(f"합계 {{total:,}}원")''', None, None),
    ("r7b", "b", 21, 5, "하이픈이 없는 전화번호도 비교하기",
     '''def check(phone, text):
    if phone and phone in text:  # 이 줄을 고쳐요
        return "원문에 있어요"
    return "고객에게 다시 확인해요"

print(check("010-1234-5678", "번호는 010-1234-5678이에요"))
print(check("010-1234-5678", "번호는 01012345678이에요"))
print(check("010-1234-5679", "번호는 010-1234-5678이에요"))
print(check("", "내일 갈게요"))''', ("phone and phone in text", 'phone and phone.replace("-", "") in text.replace("-", "")'),
     "하이픈만 다른 번호는 같은 번호로 봐야 해요. 앞의 두 줄은 \"원문에 있어요\", 뒤의 두 줄은 \"고객에게 다시 확인해요\"가 나오게 고쳐 보세요. 번호는 모두 연습용이에요."),
]


def run(before, code):
    """앞 코드는 사이트처럼 고치지 않은 그대로 조용히 실행해요. 앞 코드의 오류는 넘어가요."""
    head = ["import io, contextlib", "with contextlib.redirect_stdout(io.StringIO()):", "    pass"]
    for b in before:
        head += ["    try:", f"        exec({b!r}, globals())", "    except Exception:", "        pass"]
    done = subprocess.run([sys.executable, "-c", "\n".join(head) + "\n" + code], capture_output=True, text=True)
    return done.stdout.rstrip("\n").split("\n"), done.returncode


chains, out = {}, []
for cid, chain, page, part, title, code, fix, diff in CELLS:
    before = chains.setdefault(chain, [])
    fixed = code
    if fix:
        assert code.count(fix[0]) == 1, (cid, fix[0])
        fixed = code.replace(*fix)
    expect, rc = run(before, fixed)
    assert rc == 0, cid
    if fix:
        assert run(before, code)[0] != expect, cid
    before.append(code)
    cell = {"id": cid, "chain": chain, "code": code, "expect": expect, "page": page, "title": title, "part": PARTS[part]}
    if diff:
        cell["diff"] = diff
    out.append(cell)
data = {"v": 1, "kind": "python", "source": "실습의 Item, Order 클래스에 미리 받아 둔 모델의 답을 넣어 봐요. 모델은 호출하지 않아요.", "packages": ["pydantic"], "cells": out}
(HERE.parent / "practice.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(out), "cells")
