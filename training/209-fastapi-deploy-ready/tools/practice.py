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
    d = {"cmd": r["cmd"], "out": [l.rstrip() for l in out], "cwd": "~/shop-api"}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


LOAD = "uv run load.py {} /products/1"
CELLS = [
    cell("crowd", "crowd", "고객 50명과 150명 보내기", [step("before", LOAD.format("50 1500"), "50명까지는 모두 200이에요."), step("before", LOAD.format("150 1500"), "150명이면 셋 중 하나가 답을 못 받아요. 내 컴퓨터에서 켠 서버에만 해요.")]),
    cell("limit", "clients", "데이터베이스가 받는 연결 수 보기", [step("max", "docker exec my-pg psql -U postgres -c 'SHOW max_connections'", "한꺼번에 100개까지예요.")]),
    cell("stuck", "stuck", "풀만 넣고 40명과 60명 보내기", [step("pool_only", LOAD.format("40 40"), "40명은 괜찮아요."), step("pool_only", LOAD.format("60 60"), "60명이면 5초를 멈췄다가 500이에요.")]),
    cell("turn", "fixed", "번호표를 세운 뒤 다시 보내기", [step("turn", LOAD.format("60 60"), "앞에서 멈췄던 60명이에요."), step("turn", LOAD.format("150 1500"), "1,500번이 모두 200이에요.")]),
    cell("client", "limits", "요청 도구의 자리 수 바꾸기", [step("client_default", "uv run ask.py 100 /delivery-fees", "하나를 같이 쓰고 자리가 100개일 때예요."), step("client_one", "uv run ask.py 100 /delivery-fees", "자리를 300개로 맞춘 뒤예요.")]),
    cell("health", "ask_health", "데이터베이스를 껐다 켜며 상태 묻기", [step("health", "curl -i localhost:8000/health", "켜져 있을 때예요."), step("health", "curl -i localhost:8000/health", "docker stop my-pg로 끈 뒤예요.", 1), step("health", "curl -i localhost:8000/health", "docker start my-pg로 켜고 몇 초 뒤예요.", 2)]),
    cell("proxy", "forwarded", "프록시가 붙이는 헤더 흉내 내기", [step("proxy", "curl -i localhost:8000/products/", "location이 http로 시작해요."), step("proxy", "curl -i localhost:8000/products/ -H 'X-Forwarded-For: 203.0.113.7' -H 'X-Forwarded-Proto: https'", "https로 바뀌었어요.")]),
    cell("workers", "workers", "서버 네 개로 같은 시험 하기", [step("workers", LOAD.format("150 1500"), "uv run fastapi run --workers 4로 켰어요."), step("workers_used", "docker exec my-pg psql -U postgres -c \"SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_demo'\"", "서버 네 개에 연결 열 개씩이에요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "209-fastapi-deploy-ready/tools/practice.py. 출력은 tools/demo.py가 코어 네 개짜리 Linux에서 FastAPI 서버에 실제로 보낸 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
