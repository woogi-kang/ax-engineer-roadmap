"""Writes practice.json: terminal cells that replay what tools/demo.py really printed (tools/out/res.json).
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SC = RES["scenes"]
D = json.load(open(os.path.join(CH, "slides", "deck.json")))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], v["description"]) for v in D["sections"].values())


def shown(cmd, out, note):
    out = re.sub(r"\x1b\[[0-9;]*m|\x1b\]8;;[^\x1b]*\x1b\\", "", out).replace("/Users/haneul/", "~/").split("\n")
    return {"cmd": cmd, "out": [l.rstrip() for l in out], "cwd": "~/practice/cafe-layers", "note": note}


def step(scene, start, note):
    """The step whose command starts with start: named, not counted, so a changed demo.py cannot put another command here."""
    r = next(r for r in SC[scene] if r["cmd"].startswith(start))
    return shown(r["cmd"], r["out"], note)


def asked(shape, task, note):
    a = next(a for a in RES["ask"] if (a["shape"], a["task"]) == (shape, task))
    return shown(a["cmd"], a["out"], note)


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


COUNT, PYTEST = "uv run python lab/count.py ", "uv run pytest"
CELLS = [
    cell("records", "same", "여섯 번의 기록에서 규칙이 든 파일 찾기", [step("records", "grep -rln", "mixed는 이름이 두 가지, split은 모두 order_rules.py예요.")]),
    cell("count", "count", "규칙 하나를 고칠 때 건넬 글 세기", [step("count", COUNT + "order_rules.py", "규칙 파일 하나예요."), step("count", COUNT + "lab/mixed", "나누지 않은 orders.py예요.")]),
    cell("both", "both", "주문 전체를 읽을 때 건넬 글 세기", [step("count", COUNT + "order_rules.py order_service.py", "네 파일을 합치면 섞인 파일보다 많아요.")]),
    cell("mixed", "first", "섞인 파일을 건네고 세 번 부탁하기", [asked("mixed", "mocha", "실제로 받은 결과예요. 내 컴퓨터에서 돌리면 맞은 횟수가 다를 수 있어요.")]),
    cell("wide", "wide", "규칙 파일만 건네고 세 번 부탁하기", [asked("wide", "mocha", "규칙 함수가 잔 수까지 받는 모양이에요.")]),
    cell("narrow", "forgot", "잔 수를 안 넘기는 모양으로 세 번 부탁하기", [asked("narrow", "mocha", "두 파일을 함께 고쳐야 하는 모양이에요.")]),
    cell("layers", "layers", "규칙 파일에 fastapi를 넣고 방향 시험 돌리기", [step("layers_ok", PYTEST, "그대로일 때예요."), step("layers_bad", PYTEST, "from fastapi import HTTPException을 맨 위에 넣은 뒤예요.")]),
    cell("hook", "hooktry", "에이전트 없이 훅만 시험하기", [step("hook_ok", "echo", "그대로일 때는 0이에요."), step("hook_bad", "echo", "fastapi를 넣으면 까닭을 적고 2로 끝나요.")]),
    cell("webonly", "webonly", "규칙을 웹 입구에만 넣었을 때", [step("web_only", PYTEST, "시험은 모두 통과해요."), step("web_only", "uv run python phone_order.py", "전화로는 모카 5잔이 들어가요.")]),
    cell("stat", "stat", "규칙 파일에 넣었을 때", [step("in_rules", "git diff --stat", "부탁한 칸의 파일 하나만 바뀌었어요."), step("in_rules", "uv run python phone_order.py", "전화 주문도 막혀요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "221-agent-layers/tools/practice.py. 출력은 tools/demo.py가 코어 네 개짜리 Linux에서 실제로 받은 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
