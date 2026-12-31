"""Writes practice.json: terminal cells that replay what tools/demo.py really printed (tools/out/res.json).
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json")))["scenes"]
D = json.load(open(os.path.join(CH, "slides", "deck.json")))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], v["description"]) for v in D["sections"].values())


def step(scene, cmd, note=None, nth=0):
    """The step whose command is cmd: named, not counted, so a changed demo.py cannot put another command here."""
    r = [r for r in SC[scene] if r["cmd"] == cmd][nth]
    out = re.sub(r"\x1b\[[0-9;]*m|\x1b\]8;;[^\x1b]*\x1b\\", "", r["out"]).split("\n")
    d = {"cmd": r["cmd"], "out": [l.rstrip() for l in out], "cwd": "~/practice/cafe-layers"}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


T, Q = "uv run pytest -q", "docker exec my-redis redis-cli -n 2 LLEN jobs:waiting"
CELLS = [
    cell("first", "noreceipt", "있던 함수로 전화 주문 넣어 보기", [step("first", "uv run first_try.py 2 1", "라떼는 품절이에요. 안내 대신 웹의 오류가 나와요."), step("first", "uv run first_try.py 3 2", "모카 두 잔은 저장돼요."), step("first", Q, "영수증 작업은 0개예요.")]),
    cell("moves", "steps48", "규칙을 옮긴 뒤 테스트 돌리기", [step("t_rules", T, "웹 손님이 받는 답은 그대로예요.")]),
    cell("phone", "doors", "전화 입구로 주문하기", [step("phone", "uv run phone_order.py 2 1", "웹과 같은 까닭을 한 줄로 알려 줘요."), step("phone", "uv run phone_order.py 3 2"), step("phone", Q, "이번에는 작업이 1개 줄을 섰어요.")]),
    cell("fifty", "fifty", "전화로 50잔 넣어 보기", [step("fifty", "uv run phone_order.py 3 50", "규칙에 잔 수가 없어서 표의 CHECK까지 갔어요."), step("fifty_fixed", "uv run phone_order.py 3 50", "check_order에 잔 수를 더한 뒤예요.")]),
    cell("times", "fast", "규칙 시험과 웹 시험의 시간", [step("time_rules", "uv run pytest -q test_order_rules.py", "서버도 데이터베이스도 없어요."), step("time_orders", "uv run pytest -q test_orders.py", "시험마다 회원을 만들고 로그인해요.")]),
    cell("direction", "broken", "방향을 깨 보고 되돌리기", [step("t_bad_orders", "uv run pytest -q test_orders.py", "규칙 파일에 HTTPException을 넣었는데 모두 통과해요."), step("t_bad_rules", "uv run pytest -q test_order_rules.py", "품절을 적어 둔 규칙 시험은 하나 실패해요."), step("t_bad", "uv run pytest -q test_layers.py", "방향 시험은 어느 파일이 무엇을 불렀는지 알려 줘요."), step("t_end", T, "두 줄을 되돌린 뒤예요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "219-fastapi-layers/tools/practice.py. 출력은 tools/demo.py가 Linux에서 실제로 실행한 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
