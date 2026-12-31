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


CLEAN = '''def clean_code(value):
    value = value.strip().upper()
    if not value.isalnum():
        raise ValueError("글자와 숫자만 적어 주세요")


for code in (" new2027 ", "새해!"):
    try:
        print(clean_code(code))
    except ValueError as error:
        print(error)'''
MONEY = '''def discount(price, rate):
    return int(price * rate)


for price in (1300, 1400, 1900):
    print(price, discount(price, 0.7))'''
ZONE = '''from datetime import datetime, timezone

opens = datetime.fromisoformat("2027-01-01T00:00:00")
now = datetime(2026, 12, 31, 16, 0, tzinfo=timezone.utc)

try:
    print("열렸어요" if opens <= now else "아직이에요")
except TypeError:
    print("시간대가 없어서 비교할 수 없어요")'''
CELLS = [
    {**head("lost", "lost", "사라진 수량 찾기"), "steps": [step("old_qty", "Qty는 버려지고 qty에 기본값 1이 들어갔어요."), step("old_limit", "Limit도 버려져서 기본값 20건이 왔어요.")]},
    {**head("forbid", "forbid", "틀린 이름에 422 받기"), "steps": [step("new_qty", "어떤 이름이 틀렸는지 fields에 나와요."), step("new_limit", "주소의 물음표 뒤에 적은 이름도 확인해요.")]},
    {**head("hook", "webhook", "택배사가 필드를 추가했을 때"), "steps": [step("try_webhook", "forbid를 적은 Strict는 거절하고, Loose는 필요한 필드만 읽어요.")]},
    {**head("clean", "clean", "쿠폰 코드가 None이 되는 문제 고치기"), "chain": "clean", "kind": "python", "code": CLEAN,
     "expect": ["NEW2027", "글자와 숫자만 적어 주세요"], "diff": "`if` 블록 다음에 함수가 끝나서 정리한 값을 반환하지 않아요. 함수 마지막에 `return value`를 추가해요."},
    {**head("period", "period", "쿠폰의 규칙 확인하기"), "steps": [step("coupon_period", "두 값을 비교하는 규칙이라 칸 이름 대신 body가 나와요."), step("coupon_two", "틀린 칸이 두 개면 안내도 칸마다 하나씩 나와요.")]},
    {**head("alias", "stream", "직접 만든 JSON의 이름 확인하기"), "steps": [step("stream_snake", "model_dump()로 보내면 파이썬 이름이 나가요."), step("stream_ok", "by_alias=True를 적으면 화면에서 쓰는 이름이 나가요.")]},
    {**head("zone", "zone", "새해 쿠폰이 열렸는지 비교하기"), "chain": "zone", "kind": "python", "code": ZONE,
     "expect": ["열렸어요"], "diff": "`opens`에 시간대가 없어요. 한국 시간 0시가 되도록 날짜 문자열 끝에 `+09:00`을 붙여요."},
    {**head("money", "money", "1원이 모자란 할인 고치기"), "chain": "money", "kind": "python", "code": MONEY,
     "expect": ["1300 910", "1400 980", "1900 1330"], "diff": "0.7을 곱하면 1,300원과 1,400원을 할인한 가격이 1원씩 모자라요. `rate`를 70처럼 정수로 넘기고 `price * rate // 100`으로 계산해요."},
]
with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "231-fastapi-request-rules/tools/practice.py. 터미널 셀은 tools/demo.py가 FastAPI 0.168.3 서버에 실제로 보낸 결과예요. 파이썬 셀은 이 실습에 맞게 줄인 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
