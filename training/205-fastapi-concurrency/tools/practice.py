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
    cell("three", "three", "async def에서 1초 쉬면 셋이 줄을 서요", [step("sleep_async", "uv run ask.py 1 /delivery-fees", "혼자면 1초예요."), step("sleep_async", FEES, "셋이 함께 물으면 셋째는 3초예요."),
                                                          step("sleep_async", FEES_PRODUCT, "배송비를 묻지 않은 상품 목록도 3초 가까이 기다려요.")]),
    cell("remove", "remove", "async를 지운 뒤 같은 요청 보내기", [step("sleep_def", FEES_PRODUCT, "셋 다 1초이고 상품 목록은 바로 열려요.")]),
    cell("forty", "forty", "고객 40명과 50명 견주기", [step("sleep_def", "uv run ask.py 40 /delivery-fees"), step("sleep_def", "uv run ask.py 50 /delivery-fees", "41번째부터는 앞의 40명이 끝나야 시작해요.")]),
    cell("still", "still", "await로 세 회사에 차례로 묻기", [step("seq_async", "uv run ask.py 1 /delivery-fees", "세 곳에 1초씩, 3초예요."), step("seq_async", FEES_PRODUCT, "상품 목록은 막히지 않지만 배송비는 그대로 3초예요.")]),
    cell("gather", "gather", "gather로 세 회사에 한꺼번에 묻기", [step("gather", "uv run ask.py 1 /delivery-fees", "3초가 1초가 됐어요."), step("gather", "curl localhost:8000/delivery-fees", "적은 순서대로 나와요.")]),
    cell("limit", "two_fees", "새벽배송이 10초 걸리는 날", [step("slow", "uv run ask.py 1 /delivery-fees", "제한 시간을 정하기 전이에요. 5초를 기다리고 500이에요."), step("limit", "uv run ask.py 1 /delivery-fees", "timeout=2와 except를 넣은 뒤예요."), step("limit", "curl localhost:8000/delivery-fees", "답한 두 곳만 보여요.")]),
    cell("compare", "compare", "차례로, 스레드, 프로세스로 같은 계산하기", [step("compare", "uv run compare.py", "지점마다 2천만 개예요. 프로세스만 짧아졌어요."), step("compare", "uv run compare.py 1000", "지점마다 1,000개면 프로세스가 가장 느려요.")]),
    cell("sales", "process", "프로세스에 나눈 매출과 상품 목록 함께 열기", [step("r_process", SALES, "매출을 계산하는 동안에도 상품 목록이 바로 열려요."), step("r_process", "curl localhost:8000/reports/sales", "토큰이 없으면 401이에요. 관리자만 보는 주소예요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "205-fastapi-concurrency/tools/practice.py. 출력은 tools/demo.py가 코어 네 개짜리 Linux에서 FastAPI 서버에 실제로 보낸 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
