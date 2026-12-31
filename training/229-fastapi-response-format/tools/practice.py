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


PAGE_ONE = '''orders = [5, 4, 3, 2, 1]


def read_orders(before, limit):
    rows = [n for n in orders if n < before][:limit]
    next_before = rows[-1] if len(rows) == limit else None
    return {"items": rows, "nextBefore": next_before}


print(read_orders(99, 3))
print(read_orders(3, 2))'''
WRAP = '''products = {1: "스프링노트", 2: "볼펜"}


def answer(product_id):
    if product_id not in products:
        return 200, {"success": False, "data": None, "error": {"message": "없는 상품이에요"}}
    return 200, {"success": True, "data": products[product_id], "error": None}


for product_id in (1, 99):
    status, body = answer(product_id)
    print(status, "성공" if status < 400 else "실패", body["success"])'''
CELLS = [
    {**head("empty", "empty", "마지막 페이지를 빈 목록으로 확인하기"), "steps": [step("list_last", "마지막 두 건이에요. 응답만 보고는 끝인지 알 수 없어요."), step("list_empty", "한 번 더 요청해서 빈 목록을 받은 뒤에야 끝인 것을 알 수 있어요.")]},
    {**head("plus", "plus_one", "딱 맞게 끝나는 목록 고치기"), "chain": "plus", "kind": "python", "code": PAGE_ONE,
     "expect": ["{'items': [5, 4, 3], 'nextBefore': 3}", "{'items': [2, 1], 'nextBefore': None}"], "diff": "2번과 1번이 마지막인데 `nextBefore`가 1이에요. `limit`보다 한 건을 더 꺼내서 다음 페이지가 있는지 확인하고, 보낼 때는 `limit`건만 남겨요."},
    {**head("run", "run", "nextBefore로 이어서 받기"), "steps": [step("page_first", "다음 요청에는 before=19를 넣어요."), step("page_last", "마지막 페이지라서 nextBefore가 null이에요.")]},
    {**head("numbered", "numbered", "페이지 번호로 상품 목록 보기"), "steps": [step("v2_1", "전체 4개 가운데 첫 페이지예요."), step("v2_2", "두 번째 페이지에는 한 개만 남아요.")]},
    {**head("wrap", "three", "같은 상품을 두 가지 모양으로 받기"), "steps": [step("plain_one", "감싸지 않은 응답이에요."), step("wrap_one", "모두 감싼 응답이에요. 상품은 data 안에 있어요.")]},
    {**head("status", "always200", "감싼 응답의 상태 코드 고치기"), "chain": "status", "kind": "python", "code": WRAP,
     "expect": ["200 성공 True", "404 실패 False"], "diff": "없는 상품인데 상태 코드가 200이라 화면이 성공으로 처리해요. 실패했을 때 보내는 상태 코드를 바꿔요."},
    {**head("leak", "cost_leak", "원가가 보이는 응답 찾기"), "steps": [step("cost_safe", "SQL에서 원가를 조회했지만 반환 타입 Product에 없어서 빠졌어요."), step("cost_leak", "JSONResponse를 직접 반환해서 원가 2,100원이 나갔어요.")]},
]
with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "229-fastapi-response-format/tools/practice.py. 터미널 셀은 tools/demo.py가 FastAPI 0.168.3 서버에 실제로 보낸 결과예요. 파이썬 셀은 이 실습에 맞게 줄인 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
