"""Writes practice.json: what tools/demo.py really printed (tools/out/*.txt) and two JavaScript cells.
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
D = json.load(open(os.path.join(CH, "slides", "deck.json"), encoding="utf-8"))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], k, v["description"]) for k, v in D["sections"].items())


def head(cid, slide, title):
    a, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    return {"id": cid, "page": PAGE[slide], "part": f"{k[1:]} · {t}", "title": title}


def step(name, cmd, note, keep=None):
    """One command and its saved output. keep = needles: only the lines that hold one of them, in order (a long output)."""
    ls = [re.sub(r" ─{3,}$", "", l.rstrip()) for l in open(os.path.join(HERE, "out", name + ".txt"), encoding="utf-8").read().rstrip("\n").split("\n") if not l.startswith("[exit")]
    if keep:
        got, at = [], 0
        for k in keep:
            i = next(i for i in range(at, len(ls)) if k in ls[i])
            got.append(ls[i])
            at = i + 1
        ls = got
    while ls and not ls[0]:
        ls.pop(0)
    while ls and not ls[-1]:
        ls.pop()
    return {"cmd": cmd, "out": ls, "cwd": "~/next-cafe", "note": note}


ALL, TWO = "npx playwright test", 'npx playwright test -g "두 잔을"'
CUT = " 긴 출력에서 볼 줄만 옮겼어요."
NAME = '''// 폼이 보내는 값이에요
const formData = new FormData();
formData.append("cart", JSON.stringify([{ menuId: 1, qty: 2 }]));

// 서버가 꺼내는 코드예요. 여기는 고치지 않아요
const items = JSON.parse(String(formData.get("items") ?? "[]"));

if (items.length === 0) {
  console.log("장바구니가 비어 있어요");
} else {
  console.log(items[0].qty + "잔 주문을 받았어요");
}
'''
WAIT = '''const page = { text: "주문하는 중..." };

// 주문하기를 누르면 서버가 0.3초 뒤에 답해요
function order() {
  setTimeout(() => (page.text = "1번 주문을 받았어요"), 300);
}

// 한 번만 봐요
function isVisible(text) {
  return page.text === text;
}

// 5초 동안 조금씩 다시 봐요
async function toBeVisible(text) {
  for (let i = 0; i < 50; i++) {
    if (page.text === text) return true;
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  return false;
}

order();
const ok = isVisible("1번 주문을 받았어요");
console.log(ok ? "통과" : "실패");
'''
CELLS = [
    {**head("name", "twofiles", "어긋난 이름 고치기"), "chain": "name", "kind": "js", "code": NAME, "expect": ["2잔 주문을 받았어요"],
     "diff": "두 잔을 보냈는데 장바구니가 비어 있다고 해요. 폼이 보내는 쪽의 이름을 고쳐서 주문이 되게 해요."},
    {**head("first", "run", "첫 테스트 돌리기"), "steps": [step("first", ALL, "걸린 시간은 컴퓨터마다 달라요.")]},
    {**head("strict", "strict", "버튼이 셋일 때 돌리기"), "steps": [step("strict", ALL, "메뉴를 찾지 않고 바로 +를 누르게 쓴 테스트예요. 버튼의 클래스 이름도 그대로 나와요." + CUT, ["✘", "strict mode violation", "1) <button", "2) <button", "3) <button", "1 failed"])]},
    {**head("wait", "visible", "기다렸다가 확인하기"), "chain": "wait", "kind": "js", "code": WAIT, "expect": ["통과"],
     "diff": "주문은 잘 되는데 실패라고 나와요. 밑에서 둘째 줄을 `await toBeVisible(...)`로 바꿔서 통과하게 해요."},
    {**head("second", "second", "같은 테스트를 두 번 돌리기"), "steps": [step("no_reset1", TWO, "첫 번째예요. 주문 파일이 비어 있었어요. 걸린 시간에는 빌드도 들어 있어요.", ["Running", "✓", "1 passed"]),
                                                                step("no_reset2", TWO, "두 번째예요. 앞에서 넣은 주문이 남아 있어요." + CUT, ["Running", "✘", "Error:", "Locator:", "1 failed"])]},
    {**head("all", "server", "테스트 네 개를 모두 돌리기"), "steps": [step("full", ALL, "주문 파일을 나누고 두 개를 더한 뒤예요.")]},
    {**head("caught", "caught", "주문이 안 되는 고장 잡기"), "steps": [step("bug_items", ALL, 'OrderForm.tsx의 name="items"를 name="cart"로 바꾼 뒤예요.' + CUT, ["Running", "✓", "✘", "✓", "✓", "Locator:", "> 26", "1 failed", "3 passed"])]},
    {**head("miss", "faults", "단위 테스트가 놓친 고장 잡기"), "steps": [step("bug_hidden", ALL, "QtyButton.tsx에 hidden을 넣은 뒤예요." + CUT, ["Running", "✓", "✘", "✘", "✓", "2 failed", "2 passed"]),
                                                             step("bug_url", ALL, 'order-api.ts의 주소를 "/api/order"로 바꾼 뒤예요.' + CUT, ["Running", "✓", "✘", "✓", "✘", "2 failed", "2 passed"])]},
]
json.dump({"v": 1, "kind": "replay", "source": "223-next-e2e/tools/practice.py. 터미널 칸은 tools/demo.py가 next-cafe에서 Playwright 1.66.1로 실제로 돌린 출력이에요. 자바스크립트 칸은 이 실습을 위해 줄여 쓴 코드예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
