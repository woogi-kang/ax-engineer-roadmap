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
    out = re.sub(r"\x1b\[[0-9;]*m", "", r["out"]).split("\n")
    d = {"cmd": r["cmd"], "out": [l.rstrip() for l in out], "cwd": "~/shop-api"}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


FEES, FEES_PRODUCT = "uv run ask.py 3 /delivery-fees", "uv run ask.py 3 /delivery-fees /products"
SALES = "TOKEN=$BOSS uv run ask.py 1 /reports/sales /products"
CELLS = [
    cell("three", "three", "async def에서 1초를 기다리면 요청이 차례로 밀려요", [step("sleep_async", "uv run ask.py 1 /delivery-fees", "요청이 하나면 1초예요."), step("sleep_async", FEES, "세 개를 동시에 보내면 세 번째 응답은 3초예요."),
                                                          step("sleep_async", FEES_PRODUCT, "배송비와 상관없는 상품 목록도 3초 가까이 걸려요.")]),
    cell("remove", "remove", "async를 지운 뒤 같은 요청 보내기", [step("sleep_def", FEES_PRODUCT, "세 요청 모두 1초이고 상품 목록은 바로 열려요.")]),
    cell("forty", "forty", "요청 40개와 50개 비교하기", [step("sleep_def", "uv run ask.py 40 /delivery-fees"), step("sleep_def", "uv run ask.py 50 /delivery-fees", "41번째부터는 앞의 40개가 끝나야 시작해요.")]),
    cell("still", "still", "await로 세 곳에 차례로 요청하기", [step("seq_async", "uv run ask.py 1 /delivery-fees", "세 곳에 1초씩, 모두 3초예요."), step("seq_async", FEES_PRODUCT, "상품 목록은 바로 열리지만 배송비는 그대로 3초예요.")]),
    cell("gather", "gather", "gather로 세 곳에 동시에 요청하기", [step("gather", "uv run ask.py 1 /delivery-fees", "3초가 1초로 줄었어요."), step("gather", "curl localhost:8000/delivery-fees", "gather에 적은 순서대로 나와요.")]),
    cell("limit", "two_fees", "새벽배송 응답이 10초 걸릴 때", [step("slow", "uv run ask.py 1 /delivery-fees", "제한 시간을 정하기 전이에요. 5초 뒤에 500이 와요."), step("limit", "uv run ask.py 1 /delivery-fees", "timeout=2와 except를 추가한 뒤예요."), step("limit", "curl localhost:8000/delivery-fees", "응답한 두 곳의 배송비만 나와요.")]),
    cell("compare", "compare", "차례로, 스레드, 프로세스로 같은 계산하기", [step("compare", "uv run compare.py", "지점마다 2천만 개를 더해요. 프로세스로 나눴을 때만 짧아졌어요."), step("compare", "uv run compare.py 1000", "지점마다 1,000개만 더하면 프로세스로 나눈 쪽이 가장 느려요.")]),
    cell("sales", "process", "매출을 프로세스로 나눠 계산하면서 상품 목록 열기", [step("r_process", SALES, "매출을 계산하는 동안에도 상품 목록이 바로 열려요."), step("r_process", "curl localhost:8000/reports/sales", "관리자만 요청할 수 있어서 토큰이 없으면 401이에요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "205-fastapi-concurrency/tools/practice.py. 출력은 tools/demo.py가 코어 네 개짜리 Linux에서 FastAPI 서버에 요청을 보내 받은 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
