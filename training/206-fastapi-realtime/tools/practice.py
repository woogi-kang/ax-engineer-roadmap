"""Writes practice.json: terminal cells that replay what tools/demo.py really printed (tools/out/res.json).
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json")))["scenes"]
D = json.load(open(os.path.join(CH, "slides", "deck.json")))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], v["description"]) for v in D["sections"].values())


def step(scene, cmd, note=None):
    """The step whose command is cmd: named, not counted, so a changed demo.py cannot put another command here."""
    r = next(r for r in SC[scene] if r["cmd"] == cmd)
    out = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b[78]", "", r["out"].replace("> \r\x1b[K", "")).rstrip("\n").split("\n")
    d = {"cmd": r["cmd"], "out": [l.rstrip() for l in out], "cwd": "~/shop-api"}
    if note:
        d["note"] = note
    return d


def last(scene, note):
    """The last step of a scene (its command stands there twice)."""
    r = SC[scene][-1]
    return {"cmd": r["cmd"], "out": r["out"].split("\n"), "cwd": "~/shop-api", "note": note}


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


def cmd(scene, k=0):
    return SC[scene][k]["cmd"]


BOSS = '-H "Authorization: Bearer $BOSS"'
WATCH = "curl -N localhost:8000/packing/orders " + BOSS
CELLS = [
    cell("still", "still", "주문하기 전과 후에 주문 목록 요청하기", [step("still", cmd("still", 0), "주문이 들어오기 전이라 비어 있어요."), step("still", cmd("still", 1), "고객이 주문했어요. 출고 화면에는 아직 나오지 않아요."), last("still", "다시 요청하면 1번 주문이 나와요.")]),
    cell("tick", "tiny", "1초마다 숫자 하나씩 받기", [step("tick", "curl -N localhost:8000/tick", "실제로는 1초 간격으로 한 줄씩 나와요."), step("tick", "curl -i -N localhost:8000/tick", "content-type이 text/event-stream이에요.")]),
    cell("packing", "kitchen_run", "연결해 둔 터미널에서 새 주문 받기", [step("packing", WATCH, "연결해 둔 동안 다른 터미널에서 주문했어요. \\uc811\\uc218는 접수예요."), step("packing_order", cmd("packing_order"), "고객 터미널에서 이 주문을 넣었어요.")]),
    cell("patch", "patch", "주문 상태를 바꿀 때의 200, 422, 403", [step("patch", cmd("patch", 0), "관리자가 완료로 바꿨어요."), step("patch", cmd("patch", 1), "Literal에 없는 값이라 422가 와요."), step("patch", cmd("patch", 2), "고객이 보내면 403이 와요.")]),
    cell("resume", "resume", "마지막 번호 다음부터 받기", [step("resume_all", cmd("resume_all"), "번호를 보내지 않으면 접수된 주문이 모두 와요."), step("resume_last", cmd("resume_last"), "3번까지 받았다고 보내면 4번부터 와요.")]),
    cell("held", "scope", "화면 20개를 열었을 때의 데이터베이스 연결 수", [step("held", cmd("held"), "scope를 적기 전이에요."), step("freed", cmd("freed"), 'scope="function"을 적은 뒤예요.')]),
    cell("closed", "closed", "다른 고객의 방과 틀린 토큰", [step("closed_other", cmd("closed_other"), "고객이 옆 번호의 방에 연결했어요."), step("closed_wrong", cmd("closed_wrong"), "첫 메시지로 틀린 토큰을 보냈어요.")]),
    cell("inside", "e_200", "yield 함수 안에서 낸 401", [step("e_inside", cmd("e_inside"), "함수 안에서 401을 냈지만 200이 왔어요."), step("e_outside", cmd("e_outside"), "Depends(get_admin)으로 확인하면 401이 와요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "206-fastapi-realtime/tools/practice.py. 출력은 tools/demo.py가 Linux에서 FastAPI 서버에 실제로 요청을 보내 받은 결과예요. 토큰은 고객_토큰으로 바꿔 적었어요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
