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
    cell("count", "every", "상품 목록을 100번 조회하고 접속 횟수 세기", [step("count_db", COUNT, "캐시가 없어서 조회할 때마다 접속해요.")]),
    cell("life", "life", "5초 뒤에 만료되는 값 저장하기", [step("life", "set note 4500 ex 5", "redis-cli 안에서 입력해요."), step("life", "ttl note"), step("life", "ttl note", "2초쯤 뒤에 다시 확인했어요.", 1), step("life", "get note", "5초가 지나서 키가 지워졌어요.")]),
    cell("incr", "incr", "횟수를 세고 만료 시간 정하기", [step("incr", "incr visits"), step("incr", "incr visits", None, 1), step("incr", "expire visits 60"), step("incr", "ttl visits")]),
    cell("hit", "saved", "접속 횟수를 다시 세고 캐시 확인하기", [step("count_redis", COUNT, "캐시가 빈 상태에서 시작했어요. 접속이 100번에서 1번으로 줄었어요."), step("hit", PRODUCTS, "Redis에 저장한 목록으로 응답해요."), step("hit_redis", "ttl products", "60초 가운데 남은 시간이에요.")]),
    cell("stale", "stale", "가격을 바꾸고 상품 목록 다시 조회하기", [step("stale", PUT), step("stale", PRODUCTS, "캐시를 지우지 않아서 아직 4,500원이에요."), step("stale_redis", "ttl products", "이 시간이 지날 때까지 옛 가격이 나와요.")]),
    cell("race", "zero", "커밋하기 전에 지울 때와 커밋한 뒤에 지울 때", [step("race_early_slow", RACE, "UPDATE 바로 다음 줄에서 지웠어요. 커밋은 1초 늦췄어요."), step("race_end_slow", RACE, "커밋한 다음에 지웠어요.")]),
    cell("limit", "six", "틀린 비밀번호 일곱 번 보내기", [step("limit", find("limit", "for n in $(seq 7)"), "여섯 번째부터 429예요."), step("limit_redis", "get login:haneul"), step("limit_right", find("limit_right", "curl -i"), "맞는 비밀번호로 보내도 1분 동안은 429예요.")]),
    cell("off", "guard", "Redis를 끄고 상품 목록 조회하기", [step("off500", "curl -i localhost:8000/products", "except가 없을 때의 응답이에요."), step("guard", find("guard", "curl -s -o"), "except를 추가한 뒤의 응답이에요. 데이터베이스에서 읽었어요.", 2)]),
    cell("rooms", "joined", "서버 두 개에서 메시지 주고받기", [step("two_old", ROOMS, "rooms가 파이썬 변수일 때예요."), step("two_new", ROOMS, "Redis로 publish하고 subscribe한 뒤예요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "207-fastapi-redis/tools/practice.py. 출력은 tools/demo.py가 코어 네 개짜리 Linux에서 FastAPI 서버와 Redis에 실제로 보낸 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
