"""Writes practice.json: what tools/demo.py really printed (tools/out/*.txt) and Python cells to fix.
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)
Each Python cell is run here with its fix, and the output must be what the cell expects."""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
D = json.load(open(os.path.join(CH, "slides", "deck.json"), encoding="utf-8"))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], k, v["description"]) for k, v in D["sections"].items())


def head(cid, slide, title):
    _, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    return {"id": cid, "page": PAGE[slide], "part": f"{k[1:]} · {t}", "title": title}


def step(name, note, keep=None):
    """The command and the output saved in tools/out/<name>.txt. keep picks its lines."""
    with open(os.path.join(HERE, "out", name + ".txt"), encoding="utf-8") as f:
        cmd, *out = f.read().rstrip("\n").split("\n")
    return {"cmd": cmd.removeprefix("$ "), "out": [l.rstrip() for l in (keep(out) if keep else out)], "cwd": "~/practice/review-job", "note": note}


def cell(cid, slide, title, code, fix, diff):
    """A cell to fix. fix is a list of (old, new); the fixed code gives the expected output, the first code must give something else."""
    good = code
    for a, b in fix:
        assert good.count(a) == 1, (cid, a)
        good = good.replace(a, b)
    first, want = (subprocess.run([sys.executable, "-c", c], capture_output=True, text=True, check=True).stdout.rstrip("\n").split("\n") for c in (code, good))
    assert first != want, cid
    return {**head(cid, slide, title), "chain": cid, "kind": "python", "code": code, "expect": want, "diff": diff}


RETRY = '''def worth_retry(status, headers):
    return status >= 400


answers = [
    (400, {}),
    (401, {}),
    (429, {"retry-after": "1"}),
    (429, {"x-should-retry": "false"}),
    (529, {}),
]
for status, headers in answers:
    print(status, "다시 보내기" if worth_retry(status, headers) else "멈추기")'''
WAIT = '''import random
from collections import Counter

random.seed(7)


def wait_time(n, after=0):
    return after + 2 ** (n - 1)


# 요청 100건이 두 번째 실패 뒤에 기다리는 시간을 0.1초 단위로 모아요
times = Counter(round(wait_time(2, after=1), 1) for _ in range(100))
print("가장 많이 몰린 순간:", max(times.values()), "건")
print("가장 빨리 보낸 요청:", min(times), "초 뒤")'''
READ = '''import json

LABELS = ("좋음", "나쁨", "섞임")


def read_answer(content, finish_reason):
    try:
        answer = json.loads(content)
    except ValueError:
        return "확인 필요(모양이 틀림)"
    if answer["label"] not in LABELS:
        return "확인 필요(모양이 틀림)"
    return answer["label"]


print(read_answer('{"label": "좋음", "reason": "포장이 꼼꼼해요"}', "stop"))
print(read_answer('{"label": "섞임", "reason": "월요일에 주문했는', "length"))
print(read_answer('{"label": "보통", "reason": "그냥 그래요"}', "stop"))'''
SETTLE = '''LIMIT = 3000
usage = 0


def reserve(need):
    global usage
    if usage + need > LIMIT:
        return False
    usage += need
    return True


# 문의 하나에 320토큰을 예상하고, 실제로는 184토큰을 써요
passed = 0
for _ in range(30):
    if reserve(320):
        passed += 1
        used = 184

print("답한 문의", passed, "건")
print("쓴 토큰", usage)'''
CELLS = [
    {**head("rush", "rush", "300건을 한꺼번에 보내기"), "steps": [step("rush", "300건 가운데 10건만 200을 받았고, 오류로 멈춰서 answers.json은 만들어지지 않았어요. 가운데 오류 줄은 줄였어요.", lambda o: [o[0], o[1], "  …"] + [l for l in o if l.startswith("httpx2.")])]},
    {**head("errors", "errors", "오류마다 다른 상태 코드 보기"), "steps": [step("errors", "429가 세 줄이지만 이유가 달라요. 남은 금액이 없는 429는 기다려도 풀리지 않아요."), step("timeouts", "always-drip은 0.5초마다 조각을 보내서 read 3초에 걸리지 않아요.")]},
    cell("retry", "credit", "다시 보낼 오류만 고르기", RETRY, [("    return status >= 400", '    if headers.get("x-should-retry") == "false":\n        return False\n    return status in (408, 409, 429) or status >= 500')],
         "400과 401까지 다시 보내고 있어요. `x-should-retry`가 `false`면 멈추고, 408, 409, 429와 500 이상만 다시 보내게 고쳐요."),
    cell("wait", "after", "몰리지 않게 기다리기", WAIT, [("return after + 2 ** (n - 1)", "return after + random.uniform(0, 2 ** (n - 1))")],
         "100건이 모두 3초 뒤에 다시 보내요. `after`는 그대로 두고 `random.uniform(0, 2 ** (n - 1))`을 더해요."),
    {**head("layers", "layers", "겹친 재시도 세어 보기"), "steps": [step("layers", "내 코드가 네 번, 그 안에서 SDK처럼 세 번씩 보냈어요.")]},
    cell("read", "read", "잘린 답 먼저 골라내기", READ, [("    try:\n        answer", '    if finish_reason == "length":\n        return "확인 필요(잘림)"\n    try:\n        answer')],
         "잘린 답도 “모양이 틀림”으로 나와요. JSON을 읽기 전에 `finish_reason`이 `length`인지 확인하고 `확인 필요(잘림)`을 반환해요."),
    {**head("resume", "resume", "멈춘 작업 이어서 하기"), "steps": [step("stop", "7초 뒤에 Ctrl+C로 멈췄어요. 끝난 리뷰는 results.db에 남아 있어요."), step("resume", "끝난 번호를 빼고 남은 리뷰만 보냈어요."), step("again", "모두 끝나서 보낼 리뷰가 없어요.")]},
    {**head("quota", "race", "동시에 온 문의 30건"), "steps": [step("quota", "답을 받은 뒤에 더하면 30건이 모두 통과해요. 먼저 더하면 한도가 차는 순간부터 거절해요.")]},
    cell("settle", "settle", "쓴 만큼만 남기기", SETTLE, [("        used = 184\n", "        used = 184\n        usage += used - 320\n")],
         "예상한 320토큰이 그대로 남아서 9건만 답했어요. 답을 받은 뒤 `usage`에 `used - 320`을 더해 실제로 쓴 양으로 바꿔요."),
]
with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "232-llm-call-failures/tools/practice.py. 터미널 셀은 tools/demo.py가 연습용 서버에 실제로 보낸 결과예요. 파이썬 셀은 이 실습에 맞게 줄인 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
for c in CELLS:
    print(c["page"], c["id"], c.get("expect", ""))
