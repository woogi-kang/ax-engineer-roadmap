"""Writes practice.json: what tools/demo.py really printed (tools/out/*.txt) and two Python cells to fix.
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
    return {"cmd": cmd.removeprefix("$ "), "out": [l.rstrip() for l in out], "cwd": "~/practice/shop-codes", "note": note}


ORDER = '''products = {1: False, 2: True, 3: False}  # 번호: 품절인가요


def answer(product_id, qty):
    if not 1 <= qty <= 10:
        return 422
    if product_id not in products:
        return 400
    if products[product_id]:
        return 400
    return 201


print("필통 한 개", answer(3, 1))
print("필통 0개", answer(3, 0))
print("99번 상품", answer(99, 1))
print("품절된 볼펜", answer(2, 1))'''
NEXT = '''def next_step(status):
    if status is None or status in (408, 429) or status >= 500:
        return "기다렸다 다시 보내기"
    if status >= 400:
        return "멈추고 요청 고치기"
    if status == 401:
        return "다시 로그인하기"
    if status == 409:
        return "최신 내용 다시 받기"
    return "그대로 쓰기"


for status in (201, 401, 409, 422, 503, None):
    print(status, next_step(status))'''
CELLS = [
    {**head("cards", "first_run", "상황 열세 가지를 한 번에 보내기"), "steps": [step("cards_start", "고치기 전이에요. 품절이 400이고 405가 셋, 마지막 줄이 404예요.")]},
    {**head("moved", "gone", "옮긴 주소로 주문 보내기"), "steps": [step("moved_302", "302로 옮겼을 때예요. 200이지만 주문 목록이 왔어요."), step("moved_308", "308로 바꾼 뒤예요. 같은 명령인데 새 주문이 생겼어요.")]},
    {**head("three", "three", "품절된 볼펜에 다른 번호 주기"), "chain": "three", "kind": "python", "code": ORDER,
     "expect": ["필통 한 개 201", "필통 0개 422", "99번 상품 400", "품절된 볼펜 409"], "diff": "99번 상품과 품절된 볼펜이 둘 다 `400`이에요. 지금 상태와 부딪친 쪽만 다른 번호로 바꿔요."},
    {**head("again", "again", "품절된 볼펜을 두 번 주문하기"), "steps": [step("sold_409", "409로 바꾼 뒤예요."), step("sold_409_again", "그대로 다시 보내도 409예요. 상품 목록을 새로 받아야 풀려요.")]},
    {**head("cancel", "six", "주문을 취소하고 한 번 더 취소하기"), "steps": [step("cancel_204", "내 접수 주문이라 지웠어요. 본문이 없어요."), step("cancel_404", "방금 지워서 없어요."), step("cancel_409", "2번은 이미 완료된 주문이에요.")]},
    {**head("down", "handler", "데이터베이스가 꺼진 때 부르기"), "steps": [step("down_500", "고치기 전이에요. 마지막 줄이 걸린 시간이에요."), step("down_503", "예외 처리기를 더한 뒤예요. 걸린 시간은 그대로예요.")]},
    {**head("next", "next", "닿지 못하는 줄 고치기"), "chain": "next", "kind": "python", "code": NEXT,
     "expect": ["201 그대로 쓰기", "401 다시 로그인하기", "409 최신 내용 다시 받기", "422 멈추고 요청 고치기", "503 기다렸다 다시 보내기", "None 기다렸다 다시 보내기"],
     "diff": "401과 409도 `멈추고 요청 고치기`로 나와요. 조건의 순서를 바꿔서 제 할 일이 나오게 해요."},
    {**head("end", "all", "고친 뒤에 다시 보내기"), "steps": [step("cards_project", "다섯 줄이 204, 409, 409, 404, 308로 바뀌었어요.")]},
]
with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "227-fastapi-status-codes/tools/practice.py. 터미널 칸은 tools/demo.py가 FastAPI 0.168.3 서버에 실제로 보낸 결과예요. 파이썬 칸은 이 실습을 위해 줄여 쓴 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
