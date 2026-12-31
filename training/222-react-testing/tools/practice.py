"""Writes practice.json: what tools/demo.py really printed (tools/out/*.txt), one React cell and one JavaScript cell.
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
D = json.load(open(os.path.join(CH, "slides", "deck.json"), encoding="utf-8"))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], k, v["description"]) for k, v in D["sections"].items())


def head(cid, slide, title):
    a, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    return {"id": cid, "page": PAGE[slide], "part": f"{k[1:]} · {t}", "title": title}


def step(name, cmd, note, keep=None):
    """One command and its saved output. keep = needles: only the lines that hold one of them (a long output)."""
    ls = [l.rstrip() for l in open(os.path.join(HERE, "out", name + ".txt"), encoding="utf-8").read().rstrip("\n").split("\n") if not l.startswith("[exit")]
    if keep:
        ls = [next(l for l in ls if k in l) for k in keep]
    while ls and not ls[0]:
        ls.pop(0)
    while ls and not ls[-1]:
        ls.pop()
    return {"cmd": cmd, "out": ls, "cwd": "~/my-cafe", "note": note}


ONE, ALL = "npx vitest run src/components/Cart.test.tsx", "npx vitest run"
CUT = " 긴 출력에서 볼 줄만 옮겼어요."
with open(os.path.join(CH, "start", "src", "data", "menu.ts"), encoding="utf-8") as f:
    assert "soldOut" in f.read()
RESET = '''import { useState } from "react";

const menus = [
  { id: 1, name: "아메리카노", category: "커피" },
  { id: 2, name: "모카", category: "커피" },
  { id: 3, name: "녹차", category: "차" },
];
const categories = ["전체", "커피", "차"];

function App() {
  const [keyword, setKeyword] = useState("");
  const [category, setCategory] = useState("전체");

  const shown = menus.filter(
    (m) =>
      m.name.includes(keyword.trim()) &&
      (category === "전체" || m.category === category),
  );

  function reset() {
    setKeyword("");
  }

  return (
    <section className="max-w-md flex flex-col gap-2">
      <input
        className="rounded border border-gray-200 bg-white p-2 text-sm"
        placeholder="메뉴 찾기"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
      />
      <div className="flex gap-2">
        {categories.map((c) => (
          <button
            key={c}
            className="rounded border border-gray-200 bg-white p-2 text-sm"
            onClick={() => setCategory(c)}
          >
            {c === category ? `[${c}]` : c}
          </button>
        ))}
      </div>
      <button
        className="rounded border border-gray-200 bg-white p-2 text-sm"
        onClick={reset}
      >
        조건 지우기
      </button>
      <p className="text-sm">{shown.length}개</p>
      {shown.map((m) => (
        <p key={m.id} className="text-sm">
          {m.name}
        </p>
      ))}
    </section>
  );
}
'''
JS = '''const menus = ["아메리카노", "라떼", "녹차"];

// findBy를 흉내 낸 함수예요. 조금 기다린 뒤 찾고, 없으면 오류를 던져요.
async function findMenu(name) {
  await new Promise((resolve) => setTimeout(resolve, 100));
  if (!menus.includes(name)) {
    throw new Error("Unable to find " + name);
  }
  return name;
}

try {
  const bread = findMenu("붕어빵");
  bread.catch(() => {});
  console.log(bread ? "통과" : "실패");
} catch (error) {
  console.log(error.message);
}
'''
CELLS = [
    {**head("reset", "broke", "조건 지우기 고치기"), "kind": "react",
     "goal": "차를 누르고 조건 지우기를 눌러 보세요. 1개에서 그대로예요. reset 함수에 한 줄을 더해서 조건 지우기를 누르면 3개로 돌아오게 해요.", "code": RESET},
    {**head("first", "run", "첫 테스트 돌리기"), "steps": [step("first", ONE, "걸린 시간은 컴퓨터마다 달라요.")]},
    {**head("red", "red", "수량을 빼먹고 돌리기"), "steps": [step("first_red", ONE, "Cart.tsx에서 * c.qty를 지운 뒤예요." + CUT, ["× 합계", "Tests ", "Unable to find", "10000"])]},
    {**head("conf", "conf_err", "설정을 빠뜨리고 돌리기"), "steps": [step("no_env", ONE, "environment 줄을 지운 뒤예요." + CUT, ["FAIL", "document is not defined"]),
                                                              step("no_setup", ONE, "setupFiles 줄을 지운 뒤예요." + CUT, ["FAIL", "Invalid Chai"])]},
    {**head("caught", "caught", "조건 지우기 고장 잡기"), "steps": [step("m_reset", ALL, "setCategory(\"전체\"); 줄을 지운 뒤예요." + CUT, ["Cart.test.tsx", "App.test.tsx", "× 조건", "Tests "])]},
    {**head("await", "noawait", "가짜 통과 고치기"), "chain": "await", "kind": "js", "code": JS, "expect": ["Unable to find 붕어빵"],
     "diff": "없는 메뉴를 찾았는데 통과라고 나와요. `findMenu` 앞에 `await`를 붙여서 못 찾았다는 메시지가 나오게 해요."},
    {**head("miss", "url", "주소를 틀리게 적고 돌리기"), "steps": [step("m_url", ALL, "/api/menu.json으로 바꾼 뒤예요. 일곱 개가 모두 통과해서 고장을 몰라요." + CUT, ["Test Files", "Tests "]),
                                                         step("url_checked", ALL, "ask가 받은 주소를 확인하는 한 줄을 더한 뒤예요." + CUT, ["× 같은", "Expected:", "Received:"])]},
]
json.dump({"v": 1, "kind": "replay", "source": "222-react-testing/tools/practice.py. 터미널 칸은 tools/demo.py가 my-cafe에서 Vitest 5.1.2로 실제로 돌린 출력이에요. React 칸과 자바스크립트 칸은 이 실습을 위해 줄여 쓴 코드예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
