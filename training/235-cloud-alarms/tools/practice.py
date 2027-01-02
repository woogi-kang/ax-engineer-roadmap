"""Writes practice.json: what tools/demo.py really printed (tools/out/*.txt) and two Python cells to fix.
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
D = json.load(open(os.path.join(CH, "slides", "deck.json"), encoding="utf-8"))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], k, v["description"]) for k, v in D["sections"].items())
CWD = "~/practice/cloud-alarms"


def head(cid, slide, title):
    _, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    return {"id": cid, "page": PAGE[slide], "part": f"{k[1:]} · {t}", "title": title}


def out(name):
    with open(os.path.join(HERE, "out", name + ".txt"), encoding="utf-8") as f:
        return f.read().rstrip("\n").split("\n")


def steps(name, note):
    """Every "$ command" of tools/out/<name>.txt with its output. The note goes under the last one."""
    rows = []
    for l in out(name):
        if l.startswith("$ "):
            rows.append({"cmd": l[2:], "out": [], "cwd": CWD})
        else:
            rows[-1]["out"].append(l.rstrip())
    rows[-1]["note"] = note
    return rows


RATE = '''def should_ring(failed, total):
    return failed / total > 0.05


print("낮", should_ring(30, 120))
print("새벽", should_ring(1, 4))'''
BUDGET = '''orders = 10000
target = 99.5
failed = 32

budget = orders * (100 - target)
print("오류 예산", round(budget), "건")
print("남은 예산", round(budget - failed), "건")'''
CELLS = [
    {**head("three", "three", "데이터베이스를 멈추고 주소마다 확인하기"), "steps": [{"cmd": "docker compose stop db", "out": [], "cwd": CWD}] + steps("check_db", "/는 데이터베이스를 쓰지 않아서 그대로 200이에요.")},
    {**head("rename", "three", "/health가 찾지 못하는 장애"), "steps": steps("rename", "") + steps("check_rename", "연결은 되니까 /health는 200인데 주문은 500이에요.")},
    {**head("raw", "raw", "앱이 남긴 지표 읽기"), "steps": steps("raw", "실패한 주문은 아직 0건이에요. shop으로 시작하는 줄 가운데 일부만 옮겼어요.")},
    {**head("first", "first", "첫 알람 받기"), "steps": steps("first", "첫 줄은 멈춘 시각이에요. 데이터베이스를 다시 켠 뒤에 해결 알람이 왔어요.")},
    {**head("least", "least", "새벽에 울리지 않게 고치기"), "chain": "rate", "kind": "python", "code": RATE,
     "expect": ["낮 True", "새벽 False"], "diff": "요청이 4건뿐이면 1건만 실패해도 25%예요. `return` 뒤에 `total >= 20 and`를 붙여요."},
    {**head("budget", "slo", "오류 예산 계산 고치기"), "chain": "budget", "kind": "python", "code": BUDGET,
     "expect": ["오류 예산 50 건", "남은 예산 18 건"], "diff": "퍼센트를 비율로 바꾸지 않아서 예산이 100배 커졌어요. `(100 - target) / 100`을 곱해요."},
    {**head("path", "tryit", "시험 알람 보내기"), "steps": [{**steps("test_alarm", "")[0], "out": out("test_alarm_in"), "note": "둘째 터미널의 담당자 화면에 나온 줄이에요."}]},
    {**head("drill", "drill1", "무엇이 멈췄는지 찾기"), "steps": steps("drill_check", "주문과 상품 목록이 실패해요. runbook의 다음 줄로 가요.") + steps("drill_ps", "db가 Exited예요. docker compose start db로 다시 켜요.")},
    {**head("rules", "field", "알람 규칙 테스트하기"), "steps": steps("rules_test", "새벽 4건과 낮의 장애를 모두 통과했어요.")},
    {**head("aws", "aws", "CloudWatch 알람 시험하기"), "steps": steps("aws_test", "흉내 AWS에서 상태를 잠깐 ALARM으로 바꿨어요.")},
]
for c in CELLS:
    for s in c.get("steps", []):
        if not s.get("note"):
            s.pop("note", None)
with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "235-cloud-alarms/tools/practice.py. 터미널 셀은 tools/demo.py가 2026-12-31에 Docker에서 실제로 실행한 결과예요. 파이썬 셀은 이 실습에 맞게 줄인 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
