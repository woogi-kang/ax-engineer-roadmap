"""Writes practice.json from tools/out/res.json, with one Python cell. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import ANSI, parts_of

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json"), encoding="utf-8"))["scenes"]
_, PAGE, RANGES = parts_of(CH)
CUT = " Locust가 줄 앞에 붙이는 시각과 컴퓨터 이름, 표의 일부 열은 뺐어요."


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
    return [{"cmd": SC[scene][0]["cmd"], "out": o, "cwd": "~/shop-api", "note": note + CUT}, {"cmd": "echo $?", "out": [str(SC[scene][0]["exit"])], "cwd": "~/shop-api", "note": "0이면 기준을 통과한 것이고, 1이면 기준을 넘었거나 실패한 요청이 있는 거예요."}]


def cell(cid, slide, title, steps=None, **more):
    n = PAGE[slide]
    return {"id": cid, "page": n, "part": next(d for d, a, z in RANGES if a <= n <= z), "title": title} | ({"steps": steps} if steps else more)


P95 = '''# 고객 20명이 상품 목록을 기다린 시간 (ms)
times = [3, 4, 2, 3, 900, 3, 5, 2, 3, 4, 3, 1400, 2, 3, 3, 4, 2, 3, 5, 3]


def percentile(times, percent):
    ordered = times
    return ordered[len(ordered) * percent // 100 - 1]


print("평균", sum(times) // len(times))
print("50%", percentile(times, 50))
print("95%", percentile(times, 95))
'''
TURNS = '''TURNS = 10  # 연결을 쓸 수 있는 자리 수
LOGIN_MS = 45  # 로그인 하나가 비밀번호를 해시하는 시간


def product_wait(logins):
    holding = min(logins, TURNS)  # 로그인이 차지한 자리
    if holding < TURNS:
        return 0  # 빈자리가 있으면 바로 실행돼요
    return logins // TURNS * LOGIN_MS  # 앞의 로그인이 모두 끝날 때까지 기다려요


for logins in (1, 50, 200):
    print(f"로그인 {logins}명일 때 상품 목록이 기다리는 시간 {product_wait(logins)}ms")
'''
CELLS = [
    cell("loadpy", "loadpy", "상품 목록 하나만 쉬지 않고 요청하기", [step("loadpy", "모두 200이고 빨라요. 로그인하는 고객이 없어서 상품 목록이 느려지지 않아요.")]),
    cell("env", "rules", "테스트용 설정 파일 만들기", [{"cmd": "sed 's/shop_demo/shop_e2e/; /REDIS_URL/d' .env > .env.load\necho 'REDIS_URL=redis://localhost:6379/2' >> .env.load", "out": [], "cwd": "~/shop-api", "note": ".env에서 데이터베이스 이름과 Redis 번호만 바꾼 파일이에요."}, step("env", "만든 파일을 비밀번호만 가리고 출력했어요.")]),
    cell("alone", "suspect", "아무도 없을 때 응답 시간 재기", [step("alone", "상품 목록이에요.", 0), step("alone", "로그인이에요. 비밀번호를 해시하느라 상품 목록보다 오래 걸려요.", 1)]),
    cell("p95", "p95", "느린 5% 직접 구하기", kind="python", code=P95, expect=["평균 117", "50% 3", "95% 900"], diff="값을 정렬하지 않고 19번째를 골라서 `95%`가 5로 나와요. `ordered`를 빠른 순서로 정렬해서 고쳐요."),
    cell("before", "criterion", "고객 50명을 한꺼번에 보내기", load("check", "고치기 전이에요. 상품 목록 줄에서 50% 열과 95% 열을 비교해 봐요.")),
    cell("turns", "fix", "로그인이 쓰는 자리 제한하기", kind="python", code=TURNS, expect=[f"로그인 {n}명일 때 상품 목록이 기다리는 시간 0ms" for n in (1, 50, 200)],
         diff="로그인이 연결 자리 10개를 모두 차지해서 상품 목록이 기다려요. `LOGIN_TURNS = 2`를 만들고, `holding`이 그보다 커지지 않게 `min`에 넣어요. 원리만 보려고 간단하게 만든 계산이라 실제 시간과는 달라요."),
    cell("after", "after", "고친 뒤 같은 조건으로 보내기", load("after", "로그인 시간은 거의 그대로이고 상품 목록만 빨라졌어요.")),
    cell("empty", "empty", "0ms로 통과한 테스트", load("empty", "상품 목록의 요청 수가 0이에요. 200명이 모두 가입과 로그인을 기다리느라 상품 목록은 한 번도 요청하지 못했어요.", ("/products ", "/token", "/users"))),
]
json.dump({"v": 1, "kind": "replay", "source": "225-fastapi-load-test/tools/practice.py. 터미널 셀은 tools/demo.py를 Linux에서 실행한 출력이에요. 파이썬 셀 두 개는 이 실습에 맞게 줄여 쓴 코드예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
