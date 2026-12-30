"""Writes practice.json from tools/out/res.json, with one Python cell. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import ANSI, parts_of

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json"), encoding="utf-8"))["scenes"]
_, PAGE, RANGES = parts_of(CH)
CUT = " Locust가 앞에 붙이는 시각과 컴퓨터 이름은 뺐고, 표의 뒤쪽 칸은 줄였어요."


def lines(scene, i=0):
    return [l.split("\r")[-1].rstrip() for l in ANSI.sub("", SC[scene][i]["out"]).split("\n")]


def step(scene, note, i=0, cmd=None):
    return {"cmd": cmd or SC[scene][i]["cmd"], "out": lines(scene, i), "cwd": "~/shop-api", "note": note}


def load(scene, note, rows=("/products ", "/token")):
    """A Locust run: the line our check printed, the rows named in rows of both tables, then echo $?."""
    ls, o, second = lines(scene), [], False
    for l in ls:
        if l.startswith("상품 목록 느린"):
            o.append(l)
        elif l.startswith("Response time"):
            second = True
        elif l.startswith("Type"):
            o += [] if not second else [""]
            o.append(f"{'Type':<6}{'Name':<10}{'# reqs':>8}{'# fails':>9}{'Med':>8}" if not second else f"{'Type':<6}{'Name':<10}{'50%':>8}{'90%':>8}{'95%':>8}{'100%':>8}")
        elif any(r in l for r in rows) and re.match(r"(GET|POST)", l):
            f = l.replace("|", " ").split()
            o.append(f"{f[0]:<6}{f[1]:<10}{f[2]:>8}{f[3].split('(')[0]:>9}{f[7]:>8}" if not second else f"{f[0]:<6}{f[1]:<10}{f[2]:>8}{f[6]:>8}{f[7]:>8}{f[12]:>8}")
    return [{"cmd": SC[scene][0]["cmd"], "out": o, "cwd": "~/shop-api", "note": note + CUT}, {"cmd": "echo $?", "out": [str(SC[scene][0]["exit"])], "cwd": "~/shop-api", "note": "0이면 기준 안, 1이면 기준을 넘었어요."}]


def cell(cid, slide, title, steps=None, **more):
    n = PAGE[slide]
    return {"id": cid, "page": n, "part": next(d for d, a, z in RANGES if a <= n <= z), "title": title} | ({"steps": steps} if steps else more)


P95 = '''# 상품 목록을 연 고객 스무 명이 기다린 시간이에요 (ms)
times = [3, 4, 2, 3, 900, 3, 5, 2, 3, 4, 3, 1400, 2, 3, 3, 4, 2, 3, 5, 3]


def percentile(times, percent):
    ordered = times
    return ordered[len(ordered) * percent // 100 - 1]


print("평균", sum(times) // len(times))
print("50%", percentile(times, 50))
print("95%", percentile(times, 95))
'''
TURNS = '''TURNS = 10  # 연결 번호표
LOGIN_MS = 45  # 로그인 하나가 비밀번호를 계산하는 시간


def product_wait(logins):
    holding = min(logins, TURNS)  # 로그인이 쥐고 있는 번호표
    if holding < TURNS:
        return 0  # 남은 표가 있으면 상품 목록은 바로 떠요
    return logins // TURNS * LOGIN_MS  # 앞의 로그인이 다 지나가야 해요


for logins in (1, 50, 200):
    print(f"로그인 {logins}명일 때 상품 목록이 기다리는 시간 {product_wait(logins)}ms")
'''
CELLS = [
    cell("loadpy", "loadpy", "상품 목록 하나만 쉬지 않고 부르기", [step("loadpy", "모두 200이고 빨라요. 로그인하는 고객이 없어요.")]),
    cell("env", "rules", "테스트용 설정 파일 만들기", [{"cmd": "sed 's/shop_demo/shop_e2e/; /REDIS_URL/d' .env > .env.load\necho 'REDIS_URL=redis://localhost:6379/2' >> .env.load", "out": [], "cwd": "~/shop-api", "note": "데이터베이스 이름과 Redis 칸만 바꾼 파일이에요."}, step("env", "비밀번호는 가리고 봤어요.")]),
    cell("alone", "suspect", "아무도 없을 때 한 번씩 재기", [step("alone", "상품 목록이에요.", 0), step("alone", "로그인이에요. 비밀번호를 계산하느라 오래 걸려요.", 1)]),
    cell("p95", "p95", "느린 5% 직접 구하기", kind="python", code=P95, expect=["평균 117", "50% 3", "95% 900"], diff="줄을 안 세우고 자리만 골라서 `95%`가 5예요. `ordered`를 빠른 순서로 세워서 고쳐요."),
    cell("before", "criterion", "쉰 명을 한꺼번에 보내기", load("check", "고치기 전이에요. 상품 목록의 50% 칸과 95% 칸을 견줘 봐요.")),
    cell("turns", "fix", "로그인만 따로 줄 세우기", kind="python", code=TURNS, expect=[f"로그인 {n}명일 때 상품 목록이 기다리는 시간 0ms" for n in (1, 50, 200)],
         diff="로그인이 연결 번호표 열 장을 다 쥐어서 상품 목록이 기다려요. 로그인용 번호표 `LOGIN_TURNS = 2`를 만들고, `holding`이 그보다 커지지 않게 `min`에 넣어요. 계산을 간단하게 줄인 그림이라 실제 시간과는 달라요."),
    cell("after", "after", "고친 다음 똑같이 보내기", load("after", "로그인 시간은 거의 그대로인데 상품 목록이 빨라졌어요.")),
    cell("empty", "empty", "0ms로 통과한 테스트", load("empty", "상품 목록을 잰 횟수가 0번이에요. 아무도 상품 목록까지 못 갔어요.", ("/products ", "/token", "/users"))),
]
json.dump({"v": 1, "kind": "replay", "source": "225-fastapi-load-test/tools/practice.py. 터미널 칸은 tools/demo.py가 Linux에서 실제로 돌린 출력이에요. 파이썬 칸 두 개는 이 실습을 위해 줄여 쓴 코드예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
