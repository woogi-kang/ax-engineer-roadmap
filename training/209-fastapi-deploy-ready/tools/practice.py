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
    cell("crowd", "crowd", "50명과 150명으로 부하 테스트하기", [step("before", LOAD.format("50 1500"), "50명일 때는 모두 200이에요."), step("before", LOAD.format("150 1500"), "150명이면 셋 중 하나가 실패해요. 내 컴퓨터에서 실행한 서버에만 하세요.")]),
    cell("limit", "clients", "데이터베이스의 최대 연결 수 조회하기", [step("max", "docker exec my-pg psql -U postgres -c 'SHOW max_connections'", "동시에 100개까지 연결할 수 있어요.")]),
    cell("stuck", "stuck", "풀만 넣고 40명과 60명으로 테스트하기", [step("pool_only", LOAD.format("40 40"), "40명일 때는 모두 성공해요."), step("pool_only", LOAD.format("60 60"), "60명이면 5초 동안 멈췄다가 40번이 500이에요.")]),
    cell("turn", "fixed", "세마포어를 넣고 다시 테스트하기", [step("turn", LOAD.format("60 60"), "앞에서 5초 동안 멈췄던 테스트예요."), step("turn", LOAD.format("150 1500"), "1,500번이 모두 200이에요.")]),
    cell("client", "limits", "AsyncClient의 최대 연결 수 늘리기", [step("client_default", "uv run ask.py 100 /delivery-fees", "최대 연결 수가 기본값 100일 때예요."), step("client_one", "uv run ask.py 100 /delivery-fees", "최대 연결 수를 300으로 늘린 뒤예요.")]),
    cell("health", "ask_health", "데이터베이스를 종료하고 /health 확인하기", [step("health", "curl -i localhost:8000/health", "데이터베이스가 실행 중일 때예요."), step("health", "curl -i localhost:8000/health", "docker stop my-pg로 종료한 뒤예요.", 1), step("health", "curl -i localhost:8000/health", "docker start my-pg로 다시 실행하고 몇 초 지난 뒤예요.", 2)]),
    cell("proxy", "forwarded", "프록시가 붙이는 헤더를 직접 보내기", [step("proxy", "curl -i localhost:8000/products/", "location이 http로 시작해요."), step("proxy", "curl -i localhost:8000/products/ -H 'X-Forwarded-For: 203.0.113.7' -H 'X-Forwarded-Proto: https'", "location이 https로 시작해요.")]),
    cell("workers", "workers", "서버 프로세스 네 개로 테스트하기", [step("workers", LOAD.format("150 1500"), "서버는 uv run fastapi run --workers 4로 실행했어요."), step("workers_used", "docker exec my-pg psql -U postgres -c \"SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_demo'\"", "서버 네 개가 연결을 10개씩 열었어요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "209-fastapi-deploy-ready/tools/practice.py. 출력은 tools/demo.py가 코어 네 개짜리 Linux에서 FastAPI 서버에 실제로 요청을 보낸 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
