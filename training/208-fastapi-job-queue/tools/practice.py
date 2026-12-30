"""Writes practice.json: terminal cells that replay what tools/demo.py really printed (tools/out/res.json).
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json")))["scenes"]
D = json.load(open(os.path.join(CH, "slides", "deck.json")))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], v["description"]) for v in D["sections"].values())


def step(scene, start, note=None, nth=0, log=None):
    """The step whose command begins with start: named, not counted, so a changed demo.py cannot put another command here.
    log: (scene row, key) of a server whose lines are this step's output, for a program that keeps running."""
    rows = [r for r in SC[scene] if r["cmd"].startswith(start)]
    if log:
        cmd, out = start, [l for i in log[1:] for l in SC[scene][i][log[0]]]
    else:
        cmd, out = rows[nth]["cmd"], re.sub(r"\x1b\[[0-9;]*m|\x1b\]8;;[^\x1b]*\x1b\\", "", rows[nth]["out"]).split("\n")
    d = {"cmd": cmd, "out": [l.rstrip() for l in out], "cwd": "~/shop-api"}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


ORDER, CLI, CRASH = "curl -w", "docker exec my-redis redis-cli ", "uv run crash.py "
CELLS = [
    cell("wait", "wait", "메일을 보낸 뒤 응답하는 주문", [step("wait", ORDER, "메일 서버가 응답할 때까지 기다려서 3초가 걸려요.")]),
    cell("bg", "bg", "먼저 응답하고 메일을 보내는 주문", [step("bg", ORDER, "같은 주문인데 0.1초 안에 응답이 와요.")]),
    cell("lost", "lost", "주문 세 건을 넣고 서버 강제 종료하기", [step("lost3", "for i in"), step("lost3", CRASH + "fastapi", "메일을 만드는 2초 안에 종료했어요."), step("lost3", "docker exec my-pg", "주문은 세 건 모두 저장됐지만 메일은 한 통도 나가지 않았어요.")]),
    cell("hand", "hand", "redis-cli로 큐 만들어 보기", [step("hand", CLI + "LPUSH todo A"), step("hand", CLI + "LPUSH todo B"), step("hand", CLI + "LRANGE todo", "나중에 넣은 B가 왼쪽에 있어요."), step("hand", CLI + "BLMOVE", "오른쪽 끝의 A를 doing으로 옮기고, 옮긴 값을 출력해요."), step("hand", CLI + "LRANGE doing")]),
    cell("peek", "peek", "작업자를 실행하기 전의 큐", [step("queue", CLI + "LRANGE jobs:waiting"), step("queue", CLI + "HGETALL job:1", "필드 이름과 값이 한 줄씩 번갈아 나와요.")]),
    cell("work", "work", "작업자를 실행하고 다시 조회하기", [step("work", "uv run worker.py", "큐에 있던 두 건을 차례로 처리해요.", log=("work", 0)), step("work", CLI + "HGETALL job:1", "상태가 끝으로 바뀌고 result가 생겼어요.")]),
    cell("report", "post", "보고서를 요청하고 상태 조회하기", [step("report", "curl -i -X POST", "202와 상태를 확인할 주소가 와요."), step("report", "curl localhost:8000/jobs/", "작업자를 실행하기 전이에요."), step("report", "curl localhost:8000/jobs/", "작업자를 실행하고 바로 조회했어요.", 1), step("report", "curl localhost:8000/jobs/", "몇 초 뒤에 조회한 결과예요.", 2)]),
    cell("die", "die", "처리 중인 작업자 강제 종료하기", [step("die", "curl localhost:8000/orders"), step("die", CRASH + "worker.py"), step("die", CLI + "LRANGE jobs:working", "처리 중 목록에 번호가 남았어요."), step("die", "curl localhost:8000/jobs/", "상태도 하는 중에서 바뀌지 않아요.")]),
    cell("back", "back", "bring_back을 추가한 작업자 실행하기", [step("back", "uv run worker.py", "중단된 작업부터 대기 큐로 되돌려요.", log=("work", 0)), step("back", "curl localhost:8000/jobs/", "중단됐던 작업이 끝났어요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "208-fastapi-job-queue/tools/practice.py. 출력은 tools/demo.py가 Linux에서 FastAPI 서버, 작업자, Redis를 실제로 실행한 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
