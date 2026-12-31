"""Writes practice.json: what tools/demo.py really printed (tools/out/*.txt) and Python cells to fix.
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
D = json.load(open(os.path.join(CH, "slides", "deck.json"), encoding="utf-8"))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], k, v["description"]) for k, v in D["sections"].items())


def head(cid, slide, title):
    _, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    return {"id": cid, "page": PAGE[slide], "part": f"{k[1:]} · {t}", "title": title}


def step(name, note):
    """The command and the output saved in tools/out/<name>.txt."""
    with open(os.path.join(HERE, "out", name + ".txt"), encoding="utf-8") as f:
        cmd, *out = f.read().rstrip("\n").split("\n")
    return {"cmd": cmd.removeprefix("$ "), "out": [l.rstrip() for l in out], "cwd": "~/practice/shop-format", "note": note}


MERGE = '''saved = {"name": "볼펜", "price": 5000, "soldOut": True, "memo": "1월 8일 입고"}
defaults = {"name": None, "price": None, "soldOut": None, "memo": None}


def change(sent):
    body = defaults | sent
    return saved | body


print(change({"price": 5300}))
print(change({"memo": None}))'''
COPY = '''from copy import copy

BASE = {"mail": True, "kinds": ["주문 접수", "배송 시작"]}


def make_alerts(sale):
    mine = copy(BASE)
    if sale:
        mine["kinds"].append("할인 소식")
    return mine


print("첫 고객", make_alerts(False)["kinds"])
print("동의한 고객", make_alerts(True)["kinds"])
print("다음 고객", make_alerts(False)["kinds"])'''
NEST = '''alerts = {"mail": True, "night": {"start": 21, "end": 8}}
sent = {"night": {"start": 22}}

new = alerts | sent
print(new)'''
CELLS = [
    {**head("put", "put", "PUT으로 볼펜 가격만 고치기"), "steps": [step("pen_before", "고치기 전의 볼펜이에요. 품절이고 입고 안내가 있어요."), step("put_price", "이름과 가격만 보냈어요. 품절이 풀리고 안내 문구가 null이 됐어요.")]},
    {**head("dump", "options", "model_dump() 옵션 비교하기"), "steps": [step("try_dump", "첫 세 줄이 옵션별 결과예요. 마지막 오류는 날짜를 그대로 json.dumps()에 넣어서 일부러 낸 거예요.")]},
    {**head("merge", "patch", "보내지 않은 값을 지키는 코드로 고치기"), "chain": "merge", "kind": "python", "code": MERGE,
     "expect": ["{'name': '볼펜', 'price': 5300, 'soldOut': True, 'memo': '1월 8일 입고'}", "{'name': '볼펜', 'price': 5000, 'soldOut': True, 'memo': None}"],
     "diff": "`defaults`의 `None`이 저장된 값을 덮어썼어요. 보낸 값인 `sent`만 저장된 값에 합치도록 고쳐요."},
    {**head("null", "after", "null을 보낸 요청 세 가지"), "steps": [step("ok_null", "가격은 null이 될 수 없어서 422예요."), step("ok_memo", "memo는 null을 보내도 되는 필드라서 안내 문구가 지워졌어요."), step("ok_empty", "고칠 값이 하나도 없어서 400이에요.")]},
    {**head("sale", "minus", "할인가가 0원보다 작을 때"), "steps": [step("sale_minus", "사본을 검사하지 않은 코드예요. 가격이 -500원인데 200이 왔어요."), step("sale_400", "ProductIn으로 다시 검사한 뒤예요.")]},
    {**head("copy", "copies", "다음 고객의 설정이 바뀌지 않게 고치기"), "chain": "copy", "kind": "python", "code": COPY,
     "expect": ["첫 고객 ['주문 접수', '배송 시작']", "동의한 고객 ['주문 접수', '배송 시작', '할인 소식']", "다음 고객 ['주문 접수', '배송 시작']"],
     "diff": "동의하지 않은 다음 고객에게도 할인 소식이 있어요. `copy`는 바깥 딕셔너리만 새로 만들어서 안쪽 리스트를 `BASE`와 같이 써요. 안쪽까지 새로 만드는 함수로 바꿔요."},
    {**head("trycopy", "trycopy", "복사 방법마다 출력 비교하기"), "steps": [step("try_copy", "mail은 shallow에서만 바뀌었고, 할인 소식은 base와 same에도 들어갔어요.")]},
    {**head("nest", "nested", "안쪽 값 하나만 바꾸기"), "chain": "nest", "kind": "python", "code": NEST,
     "expect": ["{'mail': True, 'night': {'start': 22, 'end': 8}}"], "diff": "끝나는 시각 `end`가 사라졌어요. 안쪽 `night`를 먼저 합친 다음 바깥에 넣어요."},
]
with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "228-fastapi-partial-update/tools/practice.py. 터미널 셀은 tools/demo.py가 FastAPI 0.168.3 서버에 실제로 보낸 결과예요. 파이썬 셀은 이 실습에 맞게 줄인 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
