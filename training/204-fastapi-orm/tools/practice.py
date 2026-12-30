"""Writes practice.json: terminal cells that replay what tools/demo.py really printed (tools/out/res.json).
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json")))["scenes"]
D = json.load(open(os.path.join(CH, "slides", "deck.json")))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], v["description"]) for v in D["sections"].values())


def step(scene, i, note=None):
    r = SC[scene][i]
    out = re.sub(r"\x1b\[[0-9;]*m", "", r["out"]).split("\n")
    d = {"cmd": r["cmd"], "out": [l.rstrip() for l in out], "cwd": "~/shop-orm"}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


CELLS = [
    cell("wipe", "wipe", "shop.sql을 다시 넣고 주문 세어 보기", [step("wipe", 1, "처음에는 주문이 3개예요."), step("wipe", 2, "DROP TABLE이 표를 지우고 새로 만들어요."), step("wipe", 3, "0줄이에요. 표와 함께 주문도 지워졌어요.")]),
    cell("try", "try", "번호로 상품 하나 꺼내기", [step("try", 0, "SELECT와 WHERE는 SQLAlchemy가 만들었어요. 그 아래 스프링노트 4500이 print로 찍은 줄이에요.")]),
    cell("first", "empty", "빈 데이터베이스에 표 만들기", [step("up_test", 0, "변경 파일 하나를 실행했어요."), step("dt", 0, "우리 표 3개와 alembic_version이 생겼어요."), step("dt", 1, "마지막으로 실행한 파일의 번호예요.")]),
    cell("stamp", "stamp", "이미 표가 있는 데이터베이스에 번호만 적기", [step("stamp", 0, "표는 건드리지 않아요."), step("stamp", 1, "끝까지 한 것으로 돼 있어요.")]),
    cell("memo", "apply", "주문을 남긴 채로 열 더하기", [step("up_both", 0, "테스트용 DB에 먼저 올려요."), step("up_both", 1, "주문이 있는 orm_demo에도 올려요."), step("rows", 0, "주문 3개가 그대로 있고 memo가 생겼어요.")]),
    cell("history", "history", "변경 파일의 순서와 지금 자리 보기", [step("history", 0, "위가 최근 파일이에요."), step("history", 1, "이 DB는 끝까지 왔어요."), step("history", 2, "클래스에 파일로 안 만든 변경이 없어요.")]),
    cell("lost", "lost", "만들어진 파일을 그대로 실행하면 사라지는 것", [step("rename_lost2", 0, "그대로 실행한 복사본이에요. 2번과 4번 주문에 요청 사항이 있었는데 request가 모두 비었어요."), step("rename_ok2", 0, "alter_column으로 고친 복사본이에요. 요청 사항이 남아 있어요.")]),
]
ver = json.load(open(os.path.join(HERE, "out", "res.json")))["versions"]
json.dump({"v": 1, "kind": "replay", "source": "204-fastapi-orm/tools/practice.py. 출력은 tools/demo.py가 PostgreSQL 18.7과 Alembic 1.20.1로 실제로 실행한 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
