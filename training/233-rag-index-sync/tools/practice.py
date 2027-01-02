"""Writes practice.json: what tools/demo.py really printed (tools/out/*.txt) and Python cells to fix.
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
D = json.load(open(os.path.join(CH, "slides", "deck.json"), encoding="utf-8"))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], k, v["description"]) for k, v in D["sections"].items())


def head(cid, slide, title):
    _, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    return {"id": cid, "page": PAGE[slide], "part": f"{k[1:]} · {t}", "title": title}


def step(name, note):
    """The command and the output saved in tools/out/<name>.txt."""
    with open(os.path.join(HERE, "out", name + ".txt"), encoding="utf-8") as f:
        cmd, *out = f.read().rstrip("\n").split("\n")
    return {"cmd": cmd.removeprefix("$ "), "out": [l.rstrip() for l in out], "cwd": "~/practice/shop-help", "note": note}


PLAN = '''def make_plan(source, index):
    plan = {"새것": [], "바뀐 것": [], "지워진 것": []}
    for key, text in source.items():
        if key not in index:
            plan["새것"].append(key)
        elif text != index[key]:
            plan["바뀐 것"].append(key)
    return plan


source = {"refund#1": "7일 안에 반품", "gift#1": "포장 1,500원"}
index = {"refund#1": "14일 안에 반품", "event#1": "30일 안에 교환"}
for name, keys in make_plan(source, index).items():
    print(name, keys)'''
DATES = '''from datetime import date

rules = [
    {"fee": 3000, "starts_on": date(2025, 3, 1), "ends_on": date(2027, 1, 31)},
    {"fee": 3500, "starts_on": date(2027, 2, 1), "ends_on": None},
]


def find(today):
    return [r["fee"] for r in rules if r["starts_on"] <= today]


print(find(date(2026, 12, 31)))
print(find(date(2027, 2, 1)))'''
LATE = '''found = [  # 가까운 순서
    ("abuse#1", "관리자"), ("agent#1", "상담팀"), ("refund#1", "고객"),
    ("refund#3", "고객"), ("refund#2", "고객"),
]


def search(scopes, k=3):
    nearest = found[:k]
    return [name for name, scope in nearest if scope in scopes]


print(search(["고객"]))'''
CELLS = [
    {**head("stale", "stale", "문서만 고치고 물어보기"), "steps": [step("stale_doc", "담당자는 문서를 7일로 고쳤어요."), step("stale_answer", "봇은 색인에 남은 14일로 답해요.")]},
    {**head("plan", "planc", "지워진 문서 찾기"), "chain": "plan", "kind": "python", "code": PLAN,
     "expect": ["새것 ['gift#1']", "바뀐 것 ['refund#1']", "지워진 것 ['event#1']"], "diff": "원본만 돌아서는 지워진 것을 찾지 못해요. `return` 앞에서 `index`를 돌며 `source`에 없는 키를 모아요."},
    {**head("sync", "again", "바뀐 만큼만 고치기"), "steps": [step("plan", "글은 한 문단만 고쳤지만 시행일이 네 조각에 모두 붙어 있어요."), step("sync", "벡터를 다시 쓸 수 있어서 임베딩은 3개예요."), step("sync_again", "한 번 더 실행하면 할 일이 없어요.")]},
    {**head("stop", "together", "중간에 꺼 보기"), "steps": [step("stop_each", "문장마다 저장하다가 꺼졌어요."), step("stop_each_plan", "색인에 두 조각이 모자라요."), step("stop_each_sync", "다시 동기화하면 채워져요."), step("stop_together", "이번에는 트랜잭션으로 묶었어요."), step("stop_together_plan", "지운 것까지 취소돼서 모두 그대로예요.")]},
    {**head("guard", "empty", "빈 폴더로 동기화하기"), "steps": [step("guard_none", "멈추는 조건이 없으면 모두 지워져요."), step("guard", "조건을 넣으면 색인을 그대로 두고 멈춰요.")]},
    {**head("late", "late", "거르는 순서 고치기"), "chain": "late", "kind": "python", "code": LATE,
     "expect": ["['refund#1', 'refund#3', 'refund#2']"], "diff": "3개를 먼저 자르고 걸러서 1개만 남았어요. 볼 수 있는 조각만 먼저 고른 다음 `[:k]`로 잘라요."},
    {**head("dates", "date", "오늘 적용되는 배송비만 고르기"), "chain": "dates", "kind": "python", "code": DATES,
     "expect": ["[3000]", "[3500]"], "diff": "2월 1일에 두 규정이 모두 나와요. 종료일이 `None`이거나 오늘 이후인 것만 고르는 조건을 더해요."},
    {**head("mix", "mix", "섞인 벡터의 검색 결과"), "steps": [step("model_count", "한 테이블에 두 모델의 벡터가 함께 있어요."), step("mix", "오류 없이 결과만 나빠져요.")]},
    {**head("check", "check", "색인 검사하기"), "steps": [step("check_before", "동기화하기 전이라 실패로 끝나요."), step("check_after", "동기화한 뒤에는 어긋난 조각이 없어요.")]},
]
with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "233-rag-index-sync/tools/practice.py. 터미널 셀은 tools/demo.py가 pgvector 1.0.0과 Ollama 0.40.25로 실제로 실행한 결과예요. 파이썬 셀은 이 실습에 맞게 줄인 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
