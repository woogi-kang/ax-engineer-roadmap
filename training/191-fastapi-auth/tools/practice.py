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
    d = {"cmd": r["cmd"], "out": [l.rstrip() for l in out], "cwd": "~/cafe-api"}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


CELLS = [
    cell("open", "open", "로그인 없이 메뉴를 지워 보기", [step("open", 0, "204예요. 서버가 누구인지 묻지 않았어요."), step("open", 2, "녹차가 없어졌어요.")]),
    cell("hash", "hash", "같은 비밀번호로 해시를 두 번 만들기", [step("hash", 0, "앞의 두 줄은 달라요. 아래 셋은 두 해시가 같은지, 맞는 비밀번호, 틀린 비밀번호예요.")]),
    cell("login", "same", "틀린 비밀번호와 없는 이름의 답을 견주기", [step("login", 1), step("login", 2, "상태 코드와 문구가 앞의 답과 같아요.")]),
    cell("me", "tries", "토큰 네 가지로 누구인지 묻기", [step("me", 0), step("me", 1), step("me", 2, "FAKE는 sub만 2로 고친 토큰이에요."), step("me", 3, "OLD는 기한이 1분 지난 토큰이에요.")]),
    cell("boss", "boss", "사장님으로 바꾸고 같은 토큰으로 다시 보내기", [step("admin3", 0, "boss로 로그인했지만 아직 손님이에요."), step("admin3", 1), step("admin3", 2, "토큰은 그대로인데 이제 204예요.")]),
    cell("mine", "mine", "같은 주소를 세 사람의 토큰으로 열기", [step("orders", 3), step("orders", 4), step("orders", 5, "boss는 사장님이라 둘 다 보여요.")]),
    cell("brute", "brute", "틀린 비밀번호를 100번 보내기", [step("brute", 0, "401이 100번이에요. 막는 답은 한 번도 없었어요. 내 컴퓨터의 연습 서버에만 보내요."), step("brute", 1)]),
]
ver = json.load(open(os.path.join(HERE, "out", "res.json")))["versions"]
json.dump({"v": 1, "kind": "replay", "source": "191-fastapi-auth/tools/practice.py. 출력은 tools/demo.py가 FastAPI 서버와 PostgreSQL 18.6에 실제로 보낸 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
