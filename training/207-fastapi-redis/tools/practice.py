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
    """The nth step whose command is cmd: named, not counted, so a changed demo.py cannot put another command here.
    A line typed into redis-cli has the folder line redis-cli."""
    r = [r for r in SC[scene] if r["cmd"] == cmd][nth]
    out = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", r["out"]).split("\n")
    d = {"cmd": r["cmd"], "out": [l.rstrip() for l in out], "cwd": "redis-cli" if r.get("redis") else "~/shop-api"}
    if note:
        d["note"] = note
    return d


def find(scene, start, nth=0):
    """The full command of the nth step that starts with start."""
    return [r["cmd"] for r in SC[scene] if r["cmd"].startswith(start)][nth]


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


COUNT = "uv run count.py 100"
RACE = "TOKEN=$BOSS uv run race.py 5"
PRODUCTS, ROOMS = "curl localhost:8000/products", "uv run two_rooms.py $CUSTOMER $BOSS"
PUT = find("stale", "curl -X PUT")
CELLS = [
    cell("count", "every", "상품 목록 100번에 접속 몇 번인지 세기", [step("count_db", COUNT, "담아 둔 곳이 없어서 매번 접속해요.")]),
    cell("life", "life", "5초만 사는 값 넣기", [step("life", "set note 4500 ex 5", "redis-cli 안에서 쳐요."), step("life", "ttl note"), step("life", "ttl note", "2초쯤 뒤예요.", 1), step("life", "get note", "5초가 지나서 스스로 지워졌어요.")]),
    cell("incr", "incr", "횟수를 세고 수명 붙이기", [step("incr", "incr visits"), step("incr", "incr visits", None, 1), step("incr", "expire visits 60"), step("incr", "ttl visits")]),
    cell("hit", "saved", "다시 세고 담긴 목록 보기", [step("count_redis", COUNT, "캐시가 빈 채로 시작했어요. 100번이 1번이 됐어요."), step("hit", PRODUCTS, "이번에는 Redis에 담긴 목록이 와요."), step("hit_redis", "ttl products", "60초에서 줄어드는 중이에요.")]),
    cell("stale", "stale", "가격을 바꾸고 상품 목록 다시 열기", [step("stale", PUT), step("stale", PRODUCTS, "캐시를 지우지 않아서 아직 4,500원이에요."), step("stale_redis", "ttl products", "이만큼 더 옛 가격이 보여요.")]),
    cell("race", "zero", "저장보다 먼저 지울 때와 나중에 지울 때", [step("race_early_slow", RACE, "UPDATE 바로 아래에서 지웠어요. 저장은 1초 늦췄어요."), step("race_end_slow", RACE, "저장한 다음에 지웠어요.")]),
    cell("limit", "six", "일곱 번 틀려 보기", [step("limit", find("limit", "for n in $(seq 7)"), "여섯 번째부터 429예요."), step("limit_redis", "get login:haneul"), step("limit_right", find("limit_right", "curl -i"), "맞는 비밀번호도 1분 동안은 받지 않아요.")]),
    cell("off", "guard", "Redis를 끄고 상품 목록 열기", [step("off500", "curl -i localhost:8000/products", "except가 없을 때예요."), step("guard", find("guard", "curl -s -o"), "except를 더한 뒤예요. 데이터베이스가 답해요.", 2)]),
    cell("rooms", "joined", "서버 두 개의 대화방", [step("two_old", ROOMS, "rooms가 파이썬 변수일 때예요."), step("two_new", ROOMS, "Redis로 publish하고 subscribe한 뒤예요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "207-fastapi-redis/tools/practice.py. 출력은 tools/demo.py가 코어 네 개짜리 Linux에서 FastAPI 서버와 Redis에 실제로 보낸 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
