"""Writes practice.json from tools/out/res.json, with one JavaScript cell. Run gen.py first (page numbers). Usage: python3 tools/practice.py"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from lessoncheck import ANSI, parts_of

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json"), encoding="utf-8"))["scenes"]
_, PAGE, RANGES = parts_of(CH)
CUT = " 긴 출력에서 필요한 줄만 옮겼고, 서버 기록의 시각과 요청 번호는 뺐어요."


def step(scene, note, keep=None, cwd="~/my-shop", i=0):
    """One command and what it printed. keep: needles, in order; each keeps the first line after the last one kept that holds it."""
    r = SC[scene][i]
    ls = [l.split("\r")[-1].rstrip() for l in ANSI.sub("", r["out"]).split("\n")]
    if keep:
        got, at = [], 0
        for k in keep:
            j = next(j for j in range(at, len(ls)) if k in ls[j])
            l = re.sub(r"^\[WebServer\] \S+ \S+ (WARNING .+?): <.*", r"[WebServer] \1: …", re.sub(r" ─{3,}$", "", ls[j]))
            got.append(re.sub(r"^\[WebServer\] \S+ \S+ INFO \w+ [\d.]+ ", "[WebServer] INFO … ", l))
            at = j + 1
        ls = got
    return {"cmd": r["cmd"], "out": ls, "cwd": cwd, "note": note}


def cell(cid, slide, title, steps=None, **more):
    n = PAGE[slide]
    return {"id": cid, "page": n, "part": next(d for d, a, z in RANGES if a <= n <= z), "title": title} | ({"steps": steps} if steps else more)


HEADER = '''let token = "";

function saveToken(value) {
  token = value;
}

// 토큰이 있을 때만 헤더를 반환해요
function authHeader() {
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// 서버 역할을 하는 함수예요. 여기는 고치지 마세요
function order(headers) {
  return headers.Authorization ? "201 1번 주문을 받았어요" : "401 Not authenticated";
}

saveToken("haneul의-토큰");
const headers = { "Content-Type": "application/json" };
console.log(order(headers));
'''
API = "~/shop-api"
CELLS = [
    cell("green", "allgreen", "두 폴더에서 테스트 실행하기", [step("unit", "화면 테스트 여덟 개가 통과했어요. 필요한 줄만 옮겼어요.", ["✓ src/components", "✓ src/App", "Test Files", "Tests"]), step("api", "API 테스트 예순여섯 개가 통과했어요.", None, API)]),
    cell("together", "refused", "토큰 없이 주문하기", [step("together", "화면의 주문 버튼이 보내는 것과 같은 요청이에요. 토큰이 없어서 401로 거절돼요.")]),
    cell("guard", "guard", "데이터베이스를 만들고 안전장치 확인하기", [step("createdb", "아무것도 출력되지 않으면 만들어진 거예요.", None, API), step("guard", ".env에 적힌 데이터베이스가 shop_demo라서 지우지 않고 멈췄어요.", None, API)]),
    cell("first", "first", "두 서버를 켜고 첫 테스트 실행하기", [step("first", "명령 하나로 두 서버를 켜고, 테스트하고, 다시 꺼요." + CUT, ["Application startup complete", "GET /health", "Running", "✓", "1 passed"])]),
    cell("header", "header", "주문에 토큰 넣어 보내기", chain="header", kind="js", code=HEADER, expect=["201 1번 주문을 받았어요"],
         diff="토큰을 받고도 보내지 않아서 401이 나와요. `headers`를 만드는 줄에 `...authHeader()`를 추가해서 주문이 되게 고쳐 보세요."),
    cell("forgot", "forgot", "토큰을 빠뜨렸을 때와 고친 뒤 비교하기", [step("no_header", "LoginBox만 추가했을 때예요." + CUT, ["POST /token 200", "POST /orders 401", "✘", "Locator:", "Error: element(s) not found", "1 failed"]),
                                                step("order_ok", "ProductCard까지 고친 뒤예요." + CUT, ["POST /token 200", "POST /orders 201", "✓", "1 passed"])]),
    cell("fake", "fakereal", "실제 응답 확인하기", [step("products", "category가 없어요. 테스트의 가짜 응답도 이 형식으로 고쳐요.", None, API),
                                            step("unit_real", "가짜 응답에서 분류를 지운 뒤예요. 필요한 줄만 옮겼어요.", ["✓ 주문하면", "× 조건 지우기", "Tests  1 failed"])]),
    cell("lost", "lost", "저장되지 않은 주문 찾기", [step("e2e_commit", "db.py에서 COMMIT이 빠진 코드예요. 주문은 201인데 출고 화면에 나오지 않아요." + CUT, ["Running", "✓", "✓", "rolling back returned connection", "POST /orders 201", "✘", "✘", "Locator:", "2 failed", "2 passed"]),
                                         step("api_commit", "같은 코드로 실행해도 API 테스트는 모두 통과해요.", None, API)]),
]
json.dump({"v": 1, "kind": "replay", "source": "224-fullstack-e2e/tools/practice.py. 터미널 출력은 tools/demo.py를 Linux에서 실행한 결과예요. 자바스크립트 코드는 이 실습에 맞게 줄여 썼어요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
