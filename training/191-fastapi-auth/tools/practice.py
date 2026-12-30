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
    d = {"cmd": r["cmd"], "out": [l.rstrip() for l in out], "cwd": "~/shop-api"}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


CELLS = [
    cell("open", "open", "로그인하지 않고 상품 삭제하기", [step("open", 1, "누가 보냈는지 확인하지 않아서 204가 와요."), step("open", 3, "4번 가위가 목록에서 사라졌어요. 스프링노트가 100원인 것은 이 요청 전에 PUT으로 가격도 바꿨기 때문이에요.")]),
    cell("hash", "hash", "같은 비밀번호로 해시 두 번 만들기", [step("hash", 0, "비밀번호가 같아도 앞의 두 해시는 서로 달라요. 아래 세 줄은 차례로 두 해시를 ==로 비교한 결과, 올바른 비밀번호를 verify로 확인한 결과, 틀린 비밀번호를 확인한 결과예요.")]),
    cell("login", "same", "틀린 비밀번호와 없는 이름의 응답 비교하기", [step("login", 1), step("login", 2, "상태 코드와 안내가 앞의 응답과 같아서 어느 쪽이 틀렸는지 알 수 없어요.")]),
    cell("me", "tries", "토큰을 네 가지로 바꿔 내 정보 요청하기", [step("me", 0), step("me", 1), step("me", 2, "FAKE는 내용의 sub를 2로 고친 토큰이에요. 서명이 맞지 않아요."), step("me", 3, "OLD는 1분 전에 만료된 토큰이에요.")]),
    cell("boss", "boss", "관리자로 바꾸고 같은 토큰으로 다시 보내기", [step("admin3", 0, "boss로 로그인했지만 아직 관리자가 아니에요."), step("admin3", 1), step("admin3", 2, "토큰을 새로 받지 않았는데 이번에는 204가 와요.")]),
    cell("mine", "mine", "세 사람의 토큰으로 주문 목록 요청하기", [step("orders", 3), step("orders", 4), step("orders", 5, "boss는 관리자라서 모든 주문을 받아요.")]),
    cell("brute", "brute", "틀린 비밀번호 100번 보내기", [step("brute", 0, "100번 모두 401이에요. 횟수를 제한하는 429는 한 번도 오지 않았어요. 이 명령은 내 컴퓨터의 연습 서버에만 보내세요."), step("brute", 1, "이어서 올바른 비밀번호를 보내면 바로 로그인돼요.")]),
]
ver = json.load(open(os.path.join(HERE, "out", "res.json")))["versions"]
json.dump({"v": 1, "kind": "replay", "source": "191-fastapi-auth/tools/practice.py. 출력은 tools/demo.py가 FastAPI 서버와 PostgreSQL 18.6에 실제로 요청을 보낸 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
