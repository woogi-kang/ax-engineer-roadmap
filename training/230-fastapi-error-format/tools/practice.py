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


RAISE = '''class HTTPException(Exception):
    def __init__(self, status_code, detail):
        self.status_code = status_code
        self.detail = detail


class ShopError(HTTPException):
    def __init__(self, status_code, code, detail):
        super().__init__(status_code, detail)


try:
    raise ShopError(409, "SOLD_OUT", "볼펜 상품은 품절이에요")
except HTTPException as error:
    print(error.status_code, error.detail)
    print(getattr(error, "code", "code가 없어요"))'''
FIELDS = '''problems = [
    {"type": "missing", "loc": ("body", "name"), "input": {"password": "sea-1"}},
    {"type": "string_too_short", "loc": ("body", "password"), "input": "sea-1", "ctx": {"min_length": 8}},
]
MESSAGES = {"missing": "꼭 적어야 해요"}

for problem in problems:
    text = MESSAGES.get(problem["type"], "값을 확인해 주세요")
    name = ".".join(problem["loc"][1:])
    print(name, text.format(**problem.get("ctx", {})))'''
CELLS = [
    {**head("shapes", "shapes", "오류마다 모양이 다른 detail 확인하기"), "steps": [step("old_sold", "detail이 문장이라 화면에 그대로 보여 주면 돼요."), step("old_qty", "이번에는 detail이 리스트예요. 화면에 그대로 보여 주면 [object Object]가 나와요."), step("old_address", "우리가 적지 않은 오류라서 FastAPI가 영어로 안내를 보내요.")]},
    {**head("error", "shoperror", "ShopError에 code 저장하기"), "chain": "error", "kind": "python", "code": RAISE,
     "expect": ["409 볼펜 상품은 품절이에요", "SOLD_OUT"], "diff": "`code`를 받기만 하고 저장하지 않았어요. `__init__`의 마지막 줄에서 `self`에 저장해요."},
    {**head("same", "raised", "고친 서버에 같은 요청 보내기"), "steps": [step("new_sold", "code와 requestId가 추가됐고, detail은 그대로예요."), step("new_qty", "fields에 틀린 칸과 고칠 방법이 있어요."), step("new_address", "없는 주소의 404도 같은 모양으로 와요.")]},
    {**head("half", "starlette", "없는 주소만 예전 모양인 서버"), "steps": [step("half_none", "우리 함수에서 낸 404는 새 모양이에요."), step("half_address", "Starlette이 낸 404에는 처리기가 실행되지 않았어요. starlette.exceptions의 HTTPException에 연결해야 해요.")]},
    {**head("fields", "messages", "어긴 규칙에 맞는 문구 추가하기"), "chain": "fields", "kind": "python", "code": FIELDS,
     "expect": ["name 꼭 적어야 해요", "password 8자 이상 적어 주세요"], "diff": "`MESSAGES`에 `string_too_short`의 문구가 없어요. 숫자 자리에 `{min_length}`를 적으면 `ctx`의 값이 들어가요."},
    {**head("leak", "noecho", "응답에 비밀번호가 있는지 확인하기"), "steps": [step("old_password", "input에 방금 보낸 비밀번호가 있어요."), step("new_password", "고친 서버는 틀린 칸과 고칠 방법만 보내요. sea-1은 없어요.")]},
    {**head("trace", "trace", "문의 번호로 기록 찾기"), "steps": [step("new_bug", "고객은 원인 대신 문의 번호를 받아요. 개발자는 이 번호를 서버 기록에서 검색해요.")]},
]
with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "230-fastapi-error-format/tools/practice.py. 터미널 셀은 tools/demo.py가 FastAPI 0.168.3 서버에 실제로 보낸 결과예요. 파이썬 셀은 이 실습에 맞게 줄인 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
