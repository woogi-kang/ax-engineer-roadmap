"""Generates every slide of "E2E 테스트" (Next.js 21강) and slides/deck.json.

Story: the hidden field of the order form is renamed. Build, tsc and ESLint are all green and no guest can order.
Part 2 opens a real browser from code and lets Playwright start both servers. Part 3 walks one guest from the menu to the order board.
Part 4 runs it twice, finds the test's orders in our own file, and gives tests their own file. Part 5 adds an empty name and two people in
two browsers, and shows why server components are tested here. Part 6 catches the first scene, opens its trace, and counts what each test catches.

Real output: tools/demo.py (tools/out/*.txt) and tools/shots.js (tools/out/*.png). Code is read from start/ and project/.
Lines cut from an output are drawn as one dim "…" row, and the ───── after a test's name is trimmed.

Stageshow principles used: one focal object a slide (a screen, a code card, a terminal); labels sit on the line they explain;
notes explain and the slide keeps one caption; a comparison changes one thing (isVisible and expect).
Roles: test code blue, app code orange, pass green, fail red, servers and files purple.
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "222-react-testing", "tools"))
from base import *  # noqa: E402,F403
import llmdeck  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))   # base.py has a HERE of its own
llmdeck.RC = "#2B7A4B"
d = Deck(sys.argv[1], "E2E 테스트", subject="Next.js", n=21, created="2026-12-30T04:00:00Z")
TEST, APP, OK, ERR, SRV = BL, OR, GR, RED, PUR
RUNN = " 출력은 Playwright 1.66.1로 실제로 돌린 결과예요."

ORDER = ["cover", "toc", "broke", "green", "twofiles", "big", "install", "config", "first", "run", "timeline", "path1", "path2", "strict", "hiddenpage", "visible",
         "second", "mine", "reset", "parallel", "empty", "owner", "notice", "server", "caught", "trace", "faults", "howmany", "trouble", "recap", "cheatsheet"]


def PG(sid):
    return ORDER.index(sid) + 1


def src(path, a=None, b=None):
    with open(os.path.join(HERE, "..", path), encoding="utf-8") as f:
        ls = f.read().rstrip("\n").split("\n")
    return "\n".join(ls[(a or 1) - 1:b])


def block(path, start, end="});"):
    """Lines from the one that holds start to the next line that equals end."""
    ls = src(path).split("\n")
    i = next(k for k, l in enumerate(ls) if start in l)
    j = next(k for k in range(i, len(ls)) if ls[k] == end)
    return "\n".join(ls[i:j + 1])


def P(name, *spec):
    return [(k, re.sub(r"^    ", "", re.sub(r" ─{3,}$", "", v))) for k, v in pick(HERE, name, *spec)]


def took(name):
    """Whole seconds as printed, and the seconds the tests themselves took."""
    s = read_out(HERE, name)
    one = sum(float(a) / (1000 if u == "ms" else 1) for a, u in re.findall(r"^  [✓✘] .*\(([\d.]+)(ms|s)\)$", s, re.M))
    return float(re.search(r"passed \(([\d.]+)s\)", s)[1]), one


SPEC, CONF = "project/e2e/order.spec.ts", "project/playwright.config.ts"
NAMES = re.findall(r'^test\("(.+?)"', src(SPEC), re.M)
assert len(NAMES) == 4
UNIT = float(re.search(r"Duration\s+([\d.]+)s", read_out(os.path.join(HERE, "..", "..", "222-react-testing", "tools"), "all"))[1])

# =====================================================================================================================
art = []
for k, (n, bad) in enumerate(zip(["메뉴를 찾아요", "두 잔을 담아요", "장바구니로 가요", "이름을 적고 주문해요", "주문 현황에서 봐요"], [0, 0, 0, 1, 2])):
    y = 262 + k * 112
    col = lt(ERR) if bad == 1 else "#6B7488" if bad else lt(OK)
    art.append(plate(1040, y, 64, 64, "transparent", col, 32, rise(1) + DELAY(k * 80), cell("×" if bad == 1 else "" if bad else "✓", 34, col, True), 4))
    if k < 4:
        art.append(f'<div{fade(1)} style="position:absolute;left:1070px;top:{y + 68}px;width:4px;height:40px;background:#3A4356"></div>')
    art.append(T(1140, y + 8, n, 36, col if bad else "#DDE2EC", attrs=rise(1) + DELAY(k * 80), lh=1.3))
d.cover(["E2E", "테스트"], ["진짜 브라우저를 열어", "손님처럼 눌러 봐요"], art,
        "오늘은 진짜 브라우저를 코드로 열어요. 손님이 메뉴를 찾고, 담고, 주문하고, 주문 현황에서 확인하는 길을 처음부터 끝까지 걸어 봐요. 이렇게 끝에서 끝까지 보는 테스트를 E2E 테스트라고 해요. End to End의 줄임말이에요. 19강까지 만든 next-cafe를 그대로 써요. React 15강의 단위 테스트를 했다면 거기서 놓친 고장 두 가지를 오늘 잡아요. 안 했어도 따라올 수 있어요.")

# =====================================================================================================================
E1 = "1. 빌드는 되는데"
o = d.page("broke", E1, "담았는데 장바구니가 비어 있다고 해요")
s_, h_ = shot(HERE, "ordered_bad", 96, 200, 1100, (0, 0, 1800, 980), url="localhost:3000/cart")
k_ = 1100 / 1800
o += [s_, box(1, round(96 + 50 * k_), round(248 + 340 * k_), round(1700 * k_), round(70 * k_), OK, 5, 0), box(2, round(96 + 60 * k_), round(248 + 768 * k_), round(330 * k_), round(60 * k_), ERR, 5, 0)]
o.append(sides(1250, 380, 574, [("위에는 두 잔", "장바구니 줄과 합계는 맞아요.", OK, 1), ("아래에는 비었어요", "이름을 적고 주문하기를 눌렀더니 이 글이 떴어요.", ERR, 2)], 60, 32))
o.append(caption(890, "손님은 할 수 있는 일이 없어요. 몇 번을 눌러도 주문이 안 돼요.", 3))
d.save("broke", o, "19강까지 만든 카페에서 주문이 안 되는 화면이에요. 아메리카노 두 잔을 담았고 합계도 9000원으로 맞아요. 이름을 적고 주문하기를 누르면 장바구니가 비어 있어요라는 빨간 글이 떠요. 위에는 두 잔이 그대로 보이는데요. 손님이 잘못한 것은 없어요. 코드를 정리하다가 낱말 하나를 바꾼 것이 원인이에요. 화면은 실제로 그 낱말을 바꾸고 찍은 거예요.", part=("p1", "빌드는 되는데"))

o = d.page("green", E1, "빌드도, 타입 검사도, ESLint도 통과해요")
assert "exit 0" in read_out(HERE, "tsc") and "exit 0" in read_out(HERE, "eslint") and "[exit 0]" == read_out(HERE, "tsc").strip()
rows = [("cmd", "npm run build")] + P("build", ("ok", "Compiled successfully"), ("out", "Finished TypeScript"), ("dim", "…"), ("ok", "Generating static pages using 3 workers (20/20)")) + ["", ("cmd", "npx tsc --noEmit"), ("cmd", "npx eslint components app"), ("cmd", "")]
rows = [r if r != "" else ("out", "") for r in rows]
t = Term(96, 200, 1200, rows, 28, "터미널 · next-cafe", sid="green")
o += [t.html(), t.box(1, t.find("Compiled"), "Compiled successfully", OK), t.lsp(2, t.find("npx tsc"), 2), lspot_off(3)]
o.append(sides(1350, t.ly(1) - 8, 474, [("빌드", "20쪽을 모두 만들었어요.", OK, 1)]))
o.append(sides(1350, t.ly(t.find("npx tsc")) - 8, 474, [("타입 검사와 ESLint", "아무 말도 없으면 통과예요.", OK, 2)]))
o.append(caption(200 + t.h + 46, "세 가지는 코드가 규칙에 맞는지 봐요. 손님이 주문할 수 있는지는 묻지 않아요.", 3))
o.append(why("눌러 봐야 아는 고장은 눌러 보는 도구로 찾아요", 3))
d.save("green", o, "배포하기 전에 하는 세 가지를 다 돌려 봤어요. 빌드는 페이지를 모두 만들었고, 타입 검사와 ESLint는 아무 말 없이 끝났어요. 아무 말이 없으면 통과라는 뜻이에요. 이대로 배포하면 주문이 안 되는 카페가 나가요. 이 도구들이 나쁜 것은 아니에요. 문법과 타입이 맞는지를 보는 도구라서 주문이 되는지는 처음부터 보지 않아요. 가운데 줄은 줄여서 점으로 표시했어요. 고장 난 앱에서 실제로 돌린 출력이에요.")

o = d.page("twofiles", E1, "두 파일이 같은 이름을 쓰기로 약속했어요")
c1 = Code(96, 210, 830, '<input\n  type="hidden"\n  name="cart"\n  value={JSON.stringify(…)}\n/>', "OrderForm.tsx", "tsx", 30, "components")
c2 = Code(994, 210, 830, 'function readItems(formData: FormData) {\n  try {\n    return JSON.parse(\n      String(formData.get("items") ?? "[]"),\n    );', "actions.ts", "ts", 30, "app › cart")
assert 'formData.get("items") ?? "[]"' in src("start/app/cart/actions.ts")
o += [c1.html(), c2.html(), c1.box(1, 2, '"cart"', ERR), c2.box(1, 3, '"items"', SRV), c2.box(2, 3, '"[]"', ERR)]
o.append(T(96, 210 + c1.h + 24, "원래는 \"items\"였어요", 30, ERR, attrs=fade(1)))
y = 640
for k, (a_, b_, col, od) in enumerate((("폼이 보낸 이름", "cart", ERR, 1), ("서버가 찾는 이름", "items", SRV, 1), ("찾은 값", "없어서 []", ERR, 2), ("검사 결과", "장바구니가 비어 있어요", ERR, 2))):
    x = 96 + k * 440
    o.append(plate(x, y, 392, 150, "#FFFFFF", col, 16, rise(od), cell(a_, 26, SUB) + cell(b_, 32, col), 4))
    if k:
        o.append(arrow(x - 42, y + 75, x - 6, y + 75, SUB, od, 5, 16))
o.append(caption(890, "타입스크립트에게는 둘 다 그냥 글자예요. 서로 같아야 한다는 것을 몰라요.", 3))
d.save("twofiles", o, "원인은 이름이 어긋난 거예요. 11강에서 폼의 name은 서버가 값을 꺼낼 때 쓰는 이름이라고 배웠어요. OrderForm은 장바구니를 숨은 칸에 담아 보내는데, 그 이름을 items에서 cart로 바꿨어요. 서버 쪽 actions.ts는 여전히 items를 찾아요. 없으니 물음표 두 개 뒤의 빈 배열을 쓰고, 검사에서 장바구니가 비었다고 나와요. 두 이름은 서로 다른 파일에 있고 타입으로 이어져 있지 않아요. 그래서 화면과 서버를 함께 켜고 눌러 봐야만 보여요.")

o = d.page("big", E1, "E2E 테스트는 손님이 지나는 길을 전부 지나가요")
ST = [("화면 조각", "버튼과 폼", APP), ("진짜 브라우저", "CSS와 화면 이동", TEST), ("Next.js 서버", "페이지와 Server Action", SRV)]
for k, (h, t_, col) in enumerate(ST):
    x = 96 + k * 440
    o.append(plate(x, 226, 390, 200, "#FFFFFF", col, 18, "", cell(h, 36, col) + '<div style="height:8px"></div>' + cell(t_, 27, SUB), 4))
    if k:
        o.append(arrow(x - 46, 326, x - 6, 326, SUB, None, 5, 16))
for k, (h, t_) in enumerate((("파일", "orders.json"), ("파이썬 서버", "공지"))):
    y = 226 + k * 108
    o.append(plate(1416, y, 408, 92, "#FFFFFF", SRV, 16, "", cell(h, 30, SRV) + cell(t_, 24, SUB), 4))
    o.append(arrow(1370, 326 + (k * 2 - 1) * 14, 1410, y + 46, SUB, None, 5, 16))
for k, (nm, w, col, tx, od) in enumerate((("단위 테스트", 390, OR, "서버의 답은 우리가 적어 줘요", 1), ("E2E 테스트", 1728, GR, "전부 진짜를 켜고 지나가요", 2))):
    y = 490 + k * 150
    o.append(bar(96, y, w, 60, col, od))
    o.append(T(116, y + 9, nm, 30, "#FFFFFF", attrs=fade(od)))
    o.append(T(520, y + 8, tx, 30, INK if k == 0 else "#FFFFFF", attrs=fade(od)))
o.append(T(96, 806, "대신 서버를 켜고 브라우저를 여느라 느려요. 그래서 꼭 되어야 하는 길 몇 개만 골라요.", 32, INK, attrs=fade(3)))
o.append(why("어긋난 이름처럼 칸과 칸 사이에서 생긴 고장은 전부 지나가야 보여요", 3))
d.save("big", o, "손님이 주문 한 번을 할 때 지나는 칸을 늘어놓았어요. 화면 조각을 누르면 브라우저가 서버로 보내고, 서버가 파일에 적어요. 메뉴 화면은 파이썬 서버에서 공지도 받아 와요. React 15강의 단위 테스트는 첫 칸만 봐요. 서버의 답을 우리가 적어 주니 빠르지만 칸 사이의 약속은 못 봐요. E2E 테스트는 전부 진짜를 켜요. 그래서 방금 같은 고장이 보여요. 대신 느려서 모든 것을 이렇게 보지는 않아요. 몇 개를 쓸지는 " + f"{PG('howmany')}쪽에서 정해요.")

# =====================================================================================================================
E2 = "2. 브라우저를 여는 테스트"
o = d.page("install", E2, "Playwright와 브라우저를 한 번씩 받아요")
t = Term(96, 200, 1728, [("cmd", "cd ~/next-cafe"), ("cmd", "npm install -D @playwright/test"), ("cmd", "npx playwright install chromium")], 32, "터미널 · next-cafe", sid="install")
o += [t.html(), t.tag(1, 1, "테스트를 쓰고 돌리는 도구", TEST), t.tag(2, 2, "테스트가 열어 볼 브라우저", OR)]
y = 200 + t.h + 60
for k, (h, tx, col, od) in enumerate((("@playwright/test", "브라우저를 열고, 찾고, 누르고, 확인해요. React 15강의 Vitest와 Testing Library가 하던 일을 혼자 해요.", TEST, 1),
                                      ("Chromium", "크롬의 바탕이 되는 브라우저예요. 평소 쓰는 크롬과 따로 있어서, 내 북마크나 로그인은 섞이지 않아요.", OR, 2))):
    s_, _ = side(96 + k * 894, y, 834, h, tx, col, od, 34)
    o.append(s_)
o.append(caption(890, "브라우저 파일은 커요. 인터넷이 느리면 수업 전에 미리 받아 둬요.", 3))
d.save("install", o, "두 줄을 쳐요. 첫 줄은 Playwright를 개발용으로 설치해요. 둘째 줄은 테스트가 열 브라우저를 받아요. 평소 쓰는 크롬을 쓰지 않고 따로 받는 까닭은 모두가 같은 브라우저로 시험하기 위해서예요. 버전이 다르면 결과도 달라질 수 있거든요. 파이어폭스와 사파리 쪽 브라우저도 받을 수 있지만 오늘은 하나만 써요. 이 파일은 프로젝트 폴더가 아니라 컴퓨터의 다른 자리에 저장돼서 git에 올라가지 않아요.", part=("p2", "브라우저를 여는 테스트"))

o = d.page("config", E2, "서버 두 개는 Playwright가 켜고 꺼요")
conf = src(CONF).replace('      env: { ORDERS_FILE: "orders.e2e.json" },\n', "")
c = Code(96, 190, 1130, conf, "playwright.config.ts", "ts", 23, "next-cafe", lh=1.36)
o += [c.html(), c.band(1, c.find("testDir"), c.find("workers"), TEST), c.band(2, c.find("use: {"), c.find("trace:") + 1, OR), c.band(3, c.find("python") - 1, c.find("reuse") + 1, SRV), c.band(4, c.find("npm run build") - 1, c.find("timeout") + 1, GR)]
o.append(sides(1280, c.ly(c.find("testDir")) - 50, 544, [("e2e 폴더의 테스트를", "한 번에 하나씩 돌려요.", TEST, 1)], 26))
o.append(sides(1280, c.ly(c.find("use: {")) + 6, 544, [("열 주소", "3002번이에요. 실패하면 기록을 남겨요.", OR, 2)], 26))
o.append(sides(1280, c.ly(c.find("python")) - 10, 544, [("공지를 주는 파이썬 서버", "이미 켜져 있으면 그대로 써요.", SRV, 3)], 26))
o.append(sides(1280, c.ly(c.find("npm run build")) - 10, 544, [("우리 앱", "손님이 보는 것처럼 빌드해서 띄워요. 2분까지 기다려요.", GR, 4)], 26))
d.save("config", o, "next-cafe 폴더에 playwright.config.ts를 만들어요. testDir은 테스트를 둘 폴더예요. workers 1은 한 번에 하나씩 돌리라는 뜻이고 까닭은 " + f"{PG('parallel')}쪽에서 봐요." + " baseURL을 적어 두면 테스트에서 슬래시 menu처럼 짧게 적어요. 3000번은 개발 서버가 쓰니까 3002번을 골랐어요. trace는 실패한 테스트의 기록을 남기라는 말이에요. webServer에는 켤 서버를 적어요. url에 답이 올 때까지 기다렸다가 테스트를 시작하고, 끝나면 꺼 줘요. 개발 서버 대신 빌드한 앱을 쓰는 까닭은 손님이 보는 것이 빌드한 앱이기 때문이에요.")

o = d.page("first", E2, "첫 테스트는 품절인 라떼예요")
one = 'import { expect, test } from "@playwright/test";\n\n' + block(SPEC, 'test("품절인')
c = Code(96, 200, 1160, one, "order.spec.ts", "ts", 28, "next-cafe › e2e")
o += [c.html(), c.band(1, c.find("goto"), c.find("goto"), OR), c.band(2, c.find("toBeVisible"), c.find("toBeVisible"), GR), c.band(3, c.find("toHaveCount"), c.find("toHaveCount"), SRV)]
s_, h_ = shot(HERE, "soldout", 1310, 200, 514, None, url="localhost:3002/menu?q=라떼")
o.append(s_)
yy = 200 + c.h + 40
for k, (h, tx, col) in enumerate((("goto", "주소를 열어요. 앞부분은 baseURL이 채워요.", OR), ("toBeVisible", "손님 눈에 보여야 통과예요. CSS로 숨기면 실패해요.", GR), ("toHaveCount(0)", "더하기 버튼이 하나도 없어야 해요.", SRV))):
    s2, hh = side(96, yy, 1160, h, tx, col, 1 + k, 30)
    o.append(s2)
    yy += hh + 22
o.append(caption(966, "파일 이름은 .spec.ts로 끝내요. 브라우저에게 시키거나 확인하는 줄 앞에는 await를 붙여요.", 4))
d.save("first", o, "e2e 폴더에 order.spec.ts를 만들어요. 가장 짧은 것부터 써요. page는 새로 연 브라우저 탭이에요. goto로 라떼를 찾은 주소를 열고, 품절 안내가 보이는지 확인하고, 더하기 버튼이 없는지 확인해요. getByRole과 getByText는 React 15강에서처럼 역할과 글자로 찾는 말이에요. 새로 나온 것은 toBeVisible이에요. 진짜 브라우저라서 화면에 정말 보이는지까지 알아요. 브라우저에게 시키는 일은 모두 조금씩 걸려서 await가 붙어요.")

o = d.page("run", E2, "npx playwright test 한 줄이면 끝까지 돌아요")
t = Term(96, 200, 1728, [("cmd", "npx playwright test")] + P("first", ("out", "Running 1 test"), "", ("ok", "✓"), "", ("ok", "1 passed")), 30, "터미널 · next-cafe", sid="run")
o += [t.html(), t.box(1, t.find("✓"), "(" + t.rows[t.find("✓")][1].split("(")[-1], OR), t.box(2, t.find("1 passed"), t.rows[t.find("1 passed")][1].strip(), OK)]
y = 200 + t.h + 50
al, one_ = took("first")
for k, (h, b_, col) in enumerate((("테스트 하나", "브라우저를 열고 확인하는 데 1초가 안 걸렸어요.", OR), (f"모두 합쳐 {al:g}초", "나머지는 서버를 켜고 앱을 빌드한 시간이에요.", OK))):
    s_, _ = side(96 + k * 894, y, 834, h, b_, col, 1 + k, 32)
    o.append(s_)
o.append(T(96, y + 180, "눈으로 보고 싶을 때", 30, SUB, attrs=fade(3)))
t2 = Term(96, y + 230, 1728, [("cmd", "npx playwright test --headed"), ("cmd", "npx playwright test --ui")], 28, "터미널 · next-cafe", attrs=fade(3), sid="run")
o += [t2.html(), t2.tag(3, 0, "창을 띄우고 돌려요", TEST), t2.tag(3, 1, "돌린 뒤 한 걸음씩 되돌려 봐요", TEST)]
d.save("run", o, f"개발 서버를 따로 켜지 않아도 돼요. npx playwright test를 치면 설정에 적은 두 서버를 켜고, 브라우저를 열고, 끝나면 모두 꺼요. 체크 표시 줄이 테스트 하나예요. 괄호 안은 그 테스트가 걸린 시간이에요. 아래 {al:g}초에는 빌드하고 서버를 켠 시간이 들어 있어요. 시간은 컴퓨터마다 달라요. 보통은 창을 띄우지 않고 돌아요. 눈으로 보고 싶으면 headed를 붙이고, 돌린 뒤에 한 걸음씩 되돌려 보고 싶으면 ui를 붙여요. 결과 사이에 WebServer로 시작하는 줄이 섞여 나오기도 하는데, 켜 둔 서버가 남긴 말이라 넘겨도 돼요." + RUNN)

o = d.page("timeline", E2, "이 한 줄이 다섯 가지 일을 차례로 해요")
fa, fo = took("full")
SEQ = [("파이썬 서버 켜기", "8000번에서 공지를 줘요", SRV), ("빌드하고 앱 켜기", "3002번이 답할 때까지 기다려요", SRV), ("테스트마다 새 브라우저", "장바구니가 늘 0잔에서 시작해요", TEST), ("결과 적기", "통과와 실패를 세요", GR), ("모두 끄기", "켠 서버도 같이 꺼요", SUB)]
for k, (h, tx, col) in enumerate(SEQ):
    y = 206 + k * 118
    o.append(badge(96, y + 8, k + 1, col, 1 + k if k else None))
    o.append(T(180, y, h, 38, col, attrs=fade(1 + k) if k else ""))
    o.append(T(180, y + 54, tx, 28, SUB, weight=400, attrs=fade(1 + k) if k else ""))
W = 700
o.append(T(1020, 214, "테스트 네 개를 다 쓴 뒤에 잰 시간", 28, SUB, attrs=fade(3)))
a_ = round(W * (fa - fo) / fa)
o.append(plate(1020, 270, a_, 90, SRV, None, 10, fade(3), cell(f"{fa - fo:.1f}초", 34, "#FFFFFF")))
o.append(plate(1020 + a_ + 6, 270, W - a_, 90, TEST, None, 10, fade(3), cell(f"{fo:.1f}초", 34, "#FFFFFF")))
o.append(T(1020, 376, "준비", 28, SRV, attrs=fade(3)))
o.append(T(1020 + a_ + 6, 376, "테스트 네 개", 28, TEST, attrs=fade(3)))
o.append(sides(1020, 480, 780, [("새 브라우저라서", "앞 테스트가 담은 장바구니가 따라오지 않아요. 16강의 Zustand 저장소도 매번 처음부터예요.", TEST, 3), ("하지만 서버는 하나라서", "서버가 파일에 적은 주문은 남아요. 4파트에서 이 문제를 만나요.", ERR, 5)], 40))
o.append(caption(890, "개발 서버를 3000번에 켜 둔 채로 돌려도 돼요. 번호가 달라서 부딪치지 않아요.", 5))
d.save("timeline", o, "명령 한 줄이 하는 일을 순서대로 봐요. 먼저 파이썬 서버를 켜고, 앱을 빌드해서 3002번에 띄워요. 두 주소가 답하면 테스트를 시작해요. 테스트마다 새 브라우저를 열어서 쿠키도 장바구니도 비어 있어요. 끝나면 결과를 적고 자기가 켠 서버를 꺼요. 오른쪽 막대는 오늘 쓸 네 개를 모두 돌렸을 때 잰 시간이에요. 준비가 절반쯤이에요. 테스트를 하나 더 써도 준비 시간은 그대로예요. 기억할 것은 브라우저는 매번 새것이지만 서버와 파일은 하나라는 점이에요.")

# =====================================================================================================================
E3 = "3. 손님 한 명의 길"
pth = block(SPEC, 'test("아메리카노')
pl = pth.split("\n")
cut_ = pl.index("")
o = d.page("path1", E3, "메뉴를 찾고 두 잔을 담아요")
c = Code(96, 200, 1100, "\n".join(pl[:cut_]), "order.spec.ts", "ts", 27, "next-cafe › e2e")
o += [c.html(), c.lsp(1, c.find("fill")), c.lsp(2, c.find("const plus"), 2), c.lsp(3, c.find("plus.click"), 2), lspot_off(4)]
s_, h_ = shot(HERE, "menu", 1240, 200, 584, None, rise(3), url="localhost:3002/menu?q=아메리카노")
o.append(s_)
yy = 200 + c.h + 40
for k, (h, tx, col) in enumerate((("fill로 적기", "칸에 글자를 적으면 15강에서 만든 대로 주소가 바뀌고 목록이 줄어요.", OR), ("버튼이 하나가 될 때까지", f"목록이 줄기 전에는 버튼이 셋이라 누르지 못하고 멈춰요({PG('strict')}쪽). 하나 남을 때까지 기다려요.", GR), ("두 번 누르기", "손님이 하는 그대로예요.", TEST))):
    s2, hh = side(96, yy, 1100, h, tx, col, 1 + k, 29)
    o.append(s2)
    yy += hh + 24
d.save("path1", o, "이제 손님 한 명의 길을 처음부터 걸어요. 메뉴 화면을 열고 찾기 칸에 아메리카노라고 적어요. getByPlaceholder는 칸 안의 흐린 안내 글로 찾는 말이에요. 적으면 목록이 줄어드는데 아주 잠깐 걸려요. 그래서 더하기 버튼이 하나가 될 때까지 기다린 다음에 눌러요. const plus에는 버튼이 아니라 찾는 방법이 담겨요. 그래서 화면이 바뀐 뒤에 써도 그때의 버튼을 다시 찾아요. 이것을 로케이터라고 해요.", part=("p3", "손님 한 명의 길"))

o = d.page("path2", E3, "주문하고, 주문 현황에서 내 주문을 봐요")
c = Code(96, 196, 1130, "\n".join(pl[cut_ + 1:]), "order.spec.ts", "ts", 27, "이어서")
o += [c.html(), c.band(1, 0, 1, OR), c.band(2, c.find("하늘\")"), c.find("받았어요"), TEST), c.band(3, c.find("주문 현황 보기"), c.find("하늘 님"), GR)]
o.append(sides(1280, c.ly(0) - 36, 544, [("장바구니로", "링크 글자에 잔 수가 들어 있어요.", OR, 1)], 26))
o.append(sides(1280, c.ly(c.find("하늘\")")) + 6, 544, [("이름 적고 주문하기", "앞의 고장이면 여기서 멈춰요.", TEST, 2)], 26))
o.append(sides(1280, c.ly(c.find("주문 현황 보기")) - 8, 544, [("주문 현황", "이름, 메뉴, 잔 수를 한 줄로 봐요.", GR, 3)], 26))
y = 196 + c.h + 36
SC = (0, 90, 1800, 800)
for k, (nm, u) in enumerate((("cart", "/cart"), ("ordered_good", "/cart"), ("orders", "/orders"))):
    s_, h_ = shot(HERE, nm, 96 + k * 590, y, 548, SC, rise(1 + k), url="localhost:3002" + u)
    o.append(s_)
    if k:
        o.append(arrow(96 + k * 590 - 38, y + 130, 96 + k * 590 - 4, y + 130, SUB, 1 + k, 5, 16))
assert y + h_ < 1000, y + h_
d.save("path2", o, "같은 테스트의 뒷부분이에요. 장바구니 2잔이라고 적힌 링크를 눌러요. 글자에 잔 수가 들어 있어서 두 잔이 담겼는지도 함께 확인돼요. 합계를 보고, 이름을 적고, 주문하기를 눌러요. 1번 주문을 받았어요가 보이면 서버가 파일에 적었다는 뜻이에요. 끝으로 주문 현황에 가서 하늘 님 아메리카노 2잔이 있는지 봐요. 처음에 본 고장이 있으면 주문을 받았어요 줄에서 멈춰요. 아래 세 화면은 이 길을 실제로 걸으며 찍었어요.")

o = d.page("strict", E3, "더하기 버튼이 셋이면 누르지 않고 멈춰요")
c = Code(96, 200, 1728, 'await page.goto("/menu");\nawait page.getByRole("button", { name: "+" }).click();', "찾지 않고 바로 누르면", "tsx", 28)
rows = [(k, re.sub(r'<button class=.*?>', '<button class="…">', v)) for k, v in P("strict", ("err", "strict mode violation"), ("out", "1) <button"), ("out", "2) <button"), ("out", "3) <button"))]
t = Term(96, 200 + c.h + 24, 1728, rows, 24, "터미널 · next-cafe", attrs=fade(1), sid="strict")
o += [c.html(), t.html(), t.box(1, 0, "resolved to 3 elements", ERR)]
y = 200 + c.h + 24 + t.h + 44
for k, (h, code, tx, col) in enumerate((("먼저 좁히기", 'goto("/menu?q=모카")', "찾은 화면에서 누르면 하나뿐이에요", GR), ("카드 안에서 찾기", 'locator(…).getByRole(…)', "넓은 것부터 찾고 그 안에서 찾아요", TEST), ("순서로 고르기", ".first()", "메뉴 순서가 바뀌면 다른 것을 눌러요", ERR))):
    x = 96 + k * 590
    o.append(T(x, y, h, 34, col, attrs=rise(2)))
    o.append(T(x, y + 54, e(code), 28, INK, mono=True, attrs=rise(2)))
    o.append(T(x, y + 104, tx, 27, SUB, 540, weight=400, attrs=rise(2)))
o.append(caption(890, "아무거나 눌러 버리면 모카를 담고도 통과할 수 있어요. 멈춰 주는 편이 나아요.", 3))
d.save("strict", o, "메뉴 화면에서 바로 더하기를 누르려고 하면 이 메시지가 나와요. 더하기 버튼이 세 개라서 무엇을 누를지 모르겠다는 뜻이에요. Playwright는 하나로 정해지지 않으면 누르지 않아요. 답답해 보여도 엉뚱한 버튼을 누르고 통과하는 것보다 나아요. 가장 쉬운 방법은 손님처럼 먼저 찾아서 하나로 줄이는 거예요. 카드 하나를 찾고 그 안에서 버튼을 찾는 방법도 있어요. first로 첫 번째를 고르면 당장은 되지만 메뉴 순서가 바뀌면 다른 것을 눌러요. 버튼의 긴 클래스 이름은 점으로 줄였어요." + RUNN)

o = d.page("hiddenpage", E3, "앞 화면이 숨어 남아서 9000원이 두 개예요")
c = Code(96, 200, 1000, 'await expect(\n  page.getByText("9000원", { exact: true }),\n).toBeVisible();', "장바구니에서 값 찾기", "ts", 28)
rows = [(k, re.sub(r'<span class=.*?>…', '<span class="ml-auto …">…', v)) for k, v in P("twice", ("err", "strict mode violation"), ("out", "1) <span>"), ("out", "2) <span"))]
rows = [(k, v.replace("Error: strict mode violation: getByText('9000원', { exact: true })", "Error: strict mode violation: …")) for k, v in rows]
t = Term(96, 200 + c.h + 24, 1000, rows, 23, "터미널 · next-cafe", attrs=fade(1), sid="hiddenpage")
o += [c.html(), t.html(), t.box(1, 0, "resolved to 2 elements", ERR)]
y = 200 + c.h + 24 + t.h + 24
c2 = Code(96, y, 1000, 'await expect(page.getByText("합계 9000원")).toBeVisible();', "order.spec.ts", "ts", 28, "이렇게 적었어요", attrs=fade(2))
o += [c2.html(), c2.box(2, 0, '"합계 9000원"', GR)]
CR, CM = (30, 160, 1800, 520), (30, 1320, 1800, 1620)
kk = 660 / 1770
o.append(T(1164, 200, "지금 보이는 장바구니", 28, OK, attrs=fade(1)))
s1, h1 = shot(HERE, "cart", 1164, 248, 660, CR, fade(1), url="localhost:3002/cart")
yb = 248 + h1 + 36
o.append(T(1164, yb, "숨은 채 남은 메뉴 화면", 28, ERR, attrs=fade(1)))
s2, h2 = shot(HERE, "menu", 1164, yb + 48, 660, CM, fade(1))
o += [s1, s2, box(1, round(1164 + (1494 - 30) * kk), round(296 + (342 - 160) * kk), round(146 * kk), round(58 * kk), ERR, 4, 0)]
MB = (1558, 1500, 140, 66)   # 9000원 in menu.png
o.append(box(1, round(1164 + (MB[0] - 30) * kk), round(yb + 48 + (MB[1] - CM[1]) * kk), round(MB[2] * kk), round(MB[3] * kk), ERR, 4, 0))
o.append(sides(1164, y + 6, 660, [("합계라고 적으면 하나예요", "숨은 메뉴 화면에는 합계라는 글이 없어요.", GR, 2)], size=28))
o.append(caption(904, "getByText는 숨은 글까지 세고, 글의 일부만 같아도 찾아요. getByRole은 숨은 것을 빼고 찾아요.", 3))
d.save("hiddenpage", o, "장바구니에는 9000원만 적힌 글이 줄에 하나뿐이에요. 합계는 앞에 합계라는 글이 붙어 있으니까요. 그런데 두 개라고 해요. 둘째는 방금 떠나온 메뉴 화면의 값이에요. 우리 앱은 링크로 화면을 옮기면 앞 화면을 지우지 않고 숨겨 둬요. 7강에서 본 Cache Components 설정 때문이에요. getByText는 숨은 글까지 세어요. 그래서 합계라는 글자까지 붙여 하나로 정했어요. 하나 더 기억해요. React 15강의 getByText는 글 전체가 같아야 찾지만, Playwright의 getByText는 일부만 같아도 찾아요. 전체가 같은 것만 찾으려면 exact를 true로 줘요. 버튼과 링크, 제목은 getByRole로 찾는 편이 안전해요. 숨은 것을 빼고 찾거든요." + RUNN)

o = d.page("visible", E3, "expect는 나타날 때까지 5초를 기다려요")
V = [("바로 묻기", 'expect(\n  await page.getByText("1번 주문을 받았어요").isVisible(),\n).toBe(true);', "isVisible()", ERR, 1, "누르자마자 한 번만 봐요. 서버가 아직 답하기 전이라 없다고 해요."),
     ("기다리며 묻기", 'await expect(\n  page.getByText("1번 주문을 받았어요"),\n).toBeVisible();', "toBeVisible()", OK, 2, "보일 때까지 다시 봐요. 5초가 지나도 없으면 실패해요.")]
for k, (h, code, w_, col, od, tx) in enumerate(V):
    x = 96 + k * 894
    c = Code(x, 200, 834, code, h, "ts", 22.5, attrs=fade(od) if k else "")
    o += [c.html(), c.box(od, c.find(w_), w_, col), T(x, 200 + c.h + 22, tx, 29, INK, 834, attrs=fade(od), weight=400)]
rows = [("cmd", "npx playwright test")] + P("visible", ("err", "바로 묻기"), ("ok", "기다리며 묻기"), "", ("ok", "Expected: true"), ("err", "Received: false"))
t = Term(96, 200 + c.h + 150, 1728, rows, 28, "터미널 · next-cafe", attrs=fade(2), sid="visible")
o += [t.html(), t.tag(2, t.find("바로 묻기"), "주문은 잘 됐는데 실패했어요", ERR)]
o.append(caption(200 + c.h + 150 + t.h + 34, "\"3초 쉬기\"는 적지 않아요. 빠를 때는 시간을 버리고, 느릴 때는 모자라요.", 3))
d.save("visible", o, "주문하기를 누른 다음이 가장 헷갈리는 자리예요. 서버가 답하는 데 잠깐 걸리거든요. isVisible은 부르는 순간에 한 번만 보고 참이나 거짓을 돌려줘요. 그래서 주문이 잘 됐는데도 실패했어요. expect 뒤에 toBeVisible을 붙이면 나타날 때까지 조금씩 다시 봐요. 나타나면 바로 다음 줄로 가고, 5초가 지나면 실패해요. React 15강의 findBy와 같은 생각이에요. 두 코드의 다른 점은 await가 expect 앞에 있느냐예요. 몇 초를 무조건 쉬는 코드는 느리고 믿을 수도 없어서 쓰지 않아요." + RUNN)

# =====================================================================================================================
E4 = "4. 테스트끼리 안 섞이게"
o = d.page("second", E4, "한 번 더 돌렸더니 같은 테스트가 실패해요")
for k, (nm, sp, col) in enumerate((("no_reset1", [("ok", "✓"), ("ok", "1 passed")], OK), ("no_reset2", [("err", "✘"), ("err", "toBeVisible() failed"), ("out", "Locator:"), ("err", "1 failed")], ERR))):
    y = 200 if k == 0 else 200 + t.h + 26
    t = Term(96, y, 1728, [("cmd", 'npx playwright test -g "두 잔을"')] + P(nm, *sp), 27, "첫 번째" if k == 0 else "두 번째, 같은 명령", attrs=fade(1) if k else "", sid="second")
    o.append(t.html())
    if k:
        o.append(t.box(1, t.find("Locator"), "1번 주문을 받았어요", ERR))
y = y + t.h + 40
o.append(sides(96, y, 834, [("앱은 멀쩡해요", "화면에는 \"2번 주문을 받았어요\"가 떴어요.", ERR, 2)], size=32))
o.append(sides(990, y, 834, [("첫 번째 주문이 파일에 남아서", "새 주문의 번호는 가장 큰 번호 더하기 1이에요.", SRV, 2)], size=32))
o.append(why("혼자서도, 두 번째도, 순서가 바뀌어도 결과가 같아야 믿을 수 있어요", 3))
d.save("second", o, "같은 테스트를 두 번 돌렸어요. 처음에는 통과하고 두 번째는 실패해요. 코드는 한 글자도 안 바꿨는데요. 1번 주문을 받았어요를 기다렸는데 화면에는 2번 주문을 받았어요가 떴어요. 첫 번째 때 넣은 주문이 파일에 남아 있어서예요. 브라우저는 매번 새것이지만 서버의 파일은 그대로라고 했던 것이 이 일이에요. 19강에서 넣어 본 주문이 파일에 있으면 처음부터 실패해요. g를 붙이면 이름에 그 글자가 든 테스트만 돌려요. 결과가 이랬다저랬다 하는 테스트는 진짜 고장이 나도 믿지 않게 되니 꼭 고쳐요." + RUNN, part=("p4", "테스트끼리 안 섞이게"))

o = d.page("mine", E4, "내 주문 파일에 테스트 손님이 들어와 있어요")
mo = json.load(open(os.path.join(HERE, "out", "my_orders.json"), encoding="utf-8"))
assert [x["id"] for x in mo] == [1, 2] and all(x["customer"] == "하늘" for x in mo)
js = "[\n" + ",\n".join(f'  {{ "id": {x["id"]}, "customer": "{x["customer"]}", … }}' for x in mo) + "\n]"
c = Code(96, 200, 834, js, "orders.json", "json", 30, "next-cafe › data")
o += [c.html(), c.band(1, 1, 2, ERR)]
o.append(sides(990, 214, 834, [("하늘은 테스트가 만든 손님이에요", "돌릴 때마다 한 줄씩 늘어요. 연습으로 넣어 둔 내 주문과 섞여요.", ERR, 1), ("그렇다고 파일을 비우면", "내 주문까지 사라져요. 가게에서 쓰는 파일이면 큰일이에요.", ERR, 2)], 34, 30))
y = 200 + max(c.h, 330) + 30
old = 'const FILE = path.join(\n  process.cwd(),\n  "data",\n  process.env.ORDERS_FILE ?? "orders.json",\n);'
assert old in src("project/data/orders.ts")
c2 = Code(96, y, 834, old, "orders.ts", "ts", 27, "next-cafe › data", attrs=fade(3))
c3 = Code(990, y, 834, 'command: "npm run build && …",\nurl: "http://localhost:3002",\nenv: { ORDERS_FILE: "orders.e2e.json" },', "playwright.config.ts", "ts", 27, "webServer 두 번째", attrs=fade(4))
o += [c2.html(), c3.html(), c2.box(3, 3, "process.env.ORDERS_FILE", TEST), c2.box(3, 3, '"orders.json"', OR), c3.box(4, 2, '"orders.e2e.json"', TEST)]
o.append(T(990, y + c3.h + 24, "평소에는 orders.json,<br>테스트가 켠 서버만 orders.e2e.json을 써요.", 30, INK, 834, attrs=fade(4)))
d.save("mine", o, "data 폴더의 orders.json을 열어 보면 하늘이라는 손님이 두 번 들어 있어요. 테스트가 만든 주문이에요. 내가 연습하며 넣은 주문과 섞이면 곤란하고, 테스트 전에 파일을 비우면 내 주문까지 지워져요. 그래서 파일을 나눠요. orders.ts에서 파일 이름을 환경 변수로 받을 수 있게 고쳐요. 물음표 두 개는 없으면 뒤의 값을 쓰라는 뜻이라, 평소에는 원래 파일이에요. 설정의 env에 적은 값은 Playwright가 켠 서버에만 들어가요. 개발 서버는 아무것도 달라지지 않아요. 큰 서비스에서는 같은 생각으로 테스트용 데이터베이스를 따로 둬요. 주문 파일의 나머지 칸은 줄여서 점으로 적었어요.")

o = d.page("reset", E4, "테스트마다 빈 주문 파일로 시작해요")
c = Code(96, 200, 1040, src(SPEC, 1, 6), "order.spec.ts", "ts", 30, "맨 위에 더해요")
c2 = Code(1176, 200, 648, "# playwright\n/test-results/\n/playwright-report/\n/data/orders.e2e.json", ".gitignore", "text", 30, "next-cafe", attrs=fade(2))
assert "/data/orders.e2e.json" in src("project/.gitignore")
o += [c.html(), c.band(1, c.find("beforeEach"), c.find("beforeEach") + 2, GR), c2.html()]
y = 200 + c.h + 40
o.append(sides(96, y, 1040, [("beforeEach", "테스트마다 먼저 실행돼요. 테스트용 파일만 비워요.", GR, 1)], size=32))
o.append(sides(1176, y, 648, [("git에는 안 올려요", "돌릴 때마다 새로 생겨요.", SRV, 2)], size=32))
y += 160
FL = [("beforeEach", "[]로 비우기", GR), ("테스트 하나", "주문이 늘 1번", TEST), ("beforeEach", "[]로 비우기", GR), ("다음 테스트", "주문이 늘 1번", TEST)]
for k, (a_, b_, col) in enumerate(FL):
    x = 96 + k * 442
    o.append(plate(x, y, 392, 124, "#FFFFFF", col, 16, rise(3) + DELAY(k * 60), cell(a_, 28, col) + cell(b_, 26, SUB), 4))
    if k:
        o.append(arrow(x - 44, y + 62, x - 6, y + 62, SUB, 3, 5, 16))
o.append(caption(y + 166, "끝나고 치우는 대신 시작할 때 비워요. 앞 테스트가 도중에 멈춰도 괜찮아요.", 3))
d.save("reset", o, "이제 마음 놓고 비워도 돼요. 테스트 파일 맨 위에 beforeEach를 두고 orders.e2e.json에 빈 배열을 적어요. writeFile은 Node의 파일 쓰기 함수예요. 테스트 파일은 브라우저가 아니라 Node에서 돌아서 쓸 수 있어요. 파일이 없으면 만들어 줘요. 끝난 뒤에 치우지 않고 시작할 때 비우는 까닭이 있어요. 테스트가 도중에 실패하면 치우는 줄까지 못 갈 수 있거든요. gitignore에는 실패 기록 폴더와 테스트용 주문 파일을 적어요.")

o = d.page("parallel", E4, "넷을 한꺼번에 돌리면 서로의 주문을 봐요")
t = Term(96, 200, 1728, [("cmd", "npx playwright test --fully-parallel --workers=4")] + P("parallel", ("out", "Running 4 tests"), "", ("ok", "품절인"), ("err", "이름을 비우면"), ("ok", "사장님이"), ("err", "아메리카노")) + [("dim", "…")] + [(k, v) for k, v in P("parallel", ("err", '"customer": "바다"'))], 27, "터미널 · next-cafe", sid="parallel")
o += [t.html(), t.box(1, t.find("4 workers"), "4 workers", OR), t.tag(2, t.find("이름을 비우면"), "주문이 없어야 하는데", ERR), t.box(2, t.find("바다"), '"바다"', ERR), t.tag(2, t.find("바다"), "다른 테스트의 손님이 있어요", ERR)]
y = 200 + t.h + 44
o.append(sides(96, y, 834, [("파일이 하나뿐이라서", "네 테스트가 같은 orders.e2e.json을 쓰고 비워요.", ERR, 2)], size=30))
o.append(sides(990, y, 834, [("workers: 1", "한 번에 하나씩 돌려요. 오늘은 네 개라 이걸로 충분해요.", GR, 3)], size=30))
o.append(caption(890, "많아지면 테스트마다 다른 손님 이름을 쓰거나, 일꾼마다 저장하는 곳을 나눠서 한꺼번에 돌려요.", 3))
d.save("parallel", o, "설정에 workers 1을 적은 까닭이에요. 네 개를 한꺼번에 돌려 봤어요. 이름을 비우면 주문이 저장되지 않아요 테스트는 주문이 하나도 없어야 통과해요. 그런데 바다라는 손님의 주문이 들어 있었어요. 같은 때에 돌던 사장님 테스트가 넣은 거예요. 일꾼 네 명이 파일 하나를 같이 써서 생긴 일이에요. 한꺼번에 돌리면 빠르지만 저장하는 곳도 나눠야 해요. 오늘은 한 번에 하나씩 돌려요. 어떤 테스트가 실패하는지는 돌릴 때마다 달라질 수 있어요." + RUNN)

# =====================================================================================================================
E5 = "5. 손님이 가는 다른 길"
o = d.page("empty", E5, "주문이 안 되어야 할 때도 확인해요")
c = Code(96, 200, 1180, block(SPEC, 'test("이름을'), "order.spec.ts", "ts", 26, "next-cafe › e2e")
o += [c.html(), c.band(1, c.find("주문하기"), c.find("적어 주세요"), OR), c.band(2, c.find("const res"), c.find("toEqual"), SRV)]
o.append(sides(1320, c.ly(c.find("주문하기")) - 14, 504, [("화면에 안내가 떠요", "이름을 적지 않고 눌렀어요.", OR, 1)], size=30))
o.append(sides(1320, c.ly(c.find("const res")) - 14, 504, [("서버에도 물어봐요", "14강의 API로 주문이 없는지 확인해요.", SRV, 2)], size=30))
y = 200 + c.h + 50
for k, (a_, b_, col) in enumerate((("화면만 보면", "안내를 띄우고도 주문을 저장하는 고장을 몰라요", ERR), ("API까지 보면", "저장된 주문이 정말 0개인지 알아요", GR))):
    s_, _ = side(96 + k * 894, y, 834, a_, b_, col, 3, 32)
    o.append(s_)
o.append(caption(890, "page는 손님의 브라우저, request는 화면 없이 서버에 바로 묻는 길이에요.", 3))
d.save("empty", o, "되는 길만 보면 반쪽이에요. 막혀야 할 때 막히는지도 봐요. 이름을 비우고 주문하기를 누르면 안내가 떠야 해요. 그리고 주문이 저장되지 않아야 해요. 화면만 보면 두 번째를 알 수 없어서 서버에 직접 물어봐요. 괄호 안에 request를 같이 적으면 화면 없이 요청만 보내는 도구를 줘요. 14강에서 만든 주문 API로 목록을 받아서 빈 배열인지 확인해요. toEqual은 배열이나 객체의 안쪽까지 같은지 봐요.", part=("p5", "손님이 가는 다른 길"))

o = d.page("owner", E5, "브라우저 두 개로 손님과 사장님을 같이 열어요")
c = Code(96, 196, 1000, block(SPEC, 'test("사장님이'), "order.spec.ts", "ts", 24, "next-cafe › e2e", lh=1.42)
o += [c.html(), c.band(1, c.find("request.post"), c.find("data:") + 1, SRV), c.band(2, c.find('goto("/orders")'), c.find("준비 중"), OR), c.band(3, c.find("newPage"), c.find("완료로"), TEST), c.band(4, c.find('"완료", {'), c.find("timeout") + 1, GR)]
CO = (0, 184, 1800, 556)
for k, (nm, h, u, col, od) in enumerate((("guest_before", "손님", "/orders", OR, 2), ("owner", "사장님", "/admin/orders", TEST, 3), ("guest_after", "손님, 새로고침 없이", "/orders", GR, 4))):
    y = 196 + k * 262
    s_, h_ = shot(HERE, nm, 1164, y + 48, 660, CO, rise(od), url="localhost:3002" + u)
    o += [s_, T(1164, y, h, 30, col, attrs=fade(od))]
yy = 196 + c.h + 26
o.append(sides(96, yy, 1000, [("8초까지 기다려요", "17강에서 주문 현황은 5초마다 다시 받게 했어요. 보통의 5초로는 모자랄 수 있어요.", GR, 4)], size=28))
d.save("owner", o, "18강에서 만든 기능을 봐요. 사장님이 완료로 바꾸면 손님 화면도 바뀌어야 해요. 사람이 확인하려면 창 두 개를 띄워야 하는데, 코드로는 브라우저를 하나 더 열면 돼요. 주문은 화면으로 넣지 않고 API로 바로 넣었어요. 담고 주문하는 길은 앞 테스트가 이미 봤으니까요. browser.newPage는 쿠키도 장바구니도 따로인 새 브라우저를 열어요. 사장님이 버튼을 누르면 손님 화면이 새로고침 없이 완료로 바뀌는지 봐요. 5초마다 다시 받게 해 뒀으니 이 확인만 8초까지 기다리게 늘렸어요.")

o = d.page("notice", E5, "공지 서버가 꺼지면 메뉴 테스트도 실패해요")
t = Term(96, 200, 1230, [("dim", "webServer에서 파이썬 서버를 빼고"), ("cmd", "npx playwright test")] + P("no_notice", ("err", "품절인"), ("err", "아메리카노"), ("err", "이름을"), ("ok", "사장님이"), "", ("err", "3 failed"), ("ok", "1 passed")), 25, "터미널 · next-cafe", sid="notice")
o += [t.html(), t.box(1, t.find("3 failed"), "3 failed", ERR)]
s_, h_ = shot(HERE, "notice_off", 1364, 200, 460, (0, 0, 1000, 480), rise(2), url="localhost:3002/menu")
o += [s_, T(1364, 200 + h_ + 24, "메뉴 화면이 4강의 error.tsx로 바뀌었어요", 28, ERR, 460, attrs=fade(2))]
y = 200 + t.h + 50
o.append(sides(96, y, 834, [("메뉴를 여는 세 개가 실패", "/menu에는 파이썬 서버가 주는 공지가 있어요.", ERR, 1)], size=32))
o.append(sides(990, y, 834, [("필요한 서버를 모두 적어요", "그래서 webServer에 둘을 적었어요.", GR, 3)], size=32))
o.append(caption(890, "공지 하나 때문에 메뉴를 못 여는 것이 괜찮은지도 생각해 볼 만해요. 테스트가 알려 준 거예요.", 4))
d.save("notice", o, "파이썬 서버를 빼고 돌려 봤어요. 메뉴 화면을 여는 테스트 세 개가 실패했어요. 메뉴 화면의 공지가 7강에서 만든 대로 파이썬 서버에서 오기 때문이에요. 답이 없으니 메뉴 화면 전체가 오류 안내로 바뀌었어요. 주문 현황만 여는 네 번째는 통과했고요. 그래서 설정에 두 서버를 같이 적었어요. reuseExistingServer가 true라서 이미 켜 둔 서버가 있으면 그걸 써요. 이 실패는 앱에 대해서도 알려 줘요. 공지가 없다고 메뉴까지 못 보는 것이 맞는지는 만드는 사람이 정할 일이에요." + RUNN)

o = d.page("server", E5, "서버 컴포넌트는 E2E로 봐요")
COLS = [("앱의 조각", 560), ("도는 곳", 300), ("단위 테스트", 434), ("E2E", 434)]
R = [["OrderForm, QtyButton", "브라우저", "그릴 수 있어요", "볼 수 있어요"], ["MenuPage, Notice", "서버", "못 그려요", "볼 수 있어요"], ["placeOrder", "서버", "함수만 따로 불러요", "폼부터 파일까지"], ["화면 이동, 찾기 주소", "브라우저와 서버", "흉내만 내요", "진짜로 옮겨 가요"]]
o.append(table(96, 206, 1728, COLS, R, 31, 100, colors={(1, 2): ERR, (1, 3): OK, (2, 3): OK, (3, 3): OK, (0, 2): OK, (0, 3): OK}, attrs=STAGGER(1, 80)))
c = Code(96, 740, 834, "export default async function MenuPage(…)", "page.tsx", "tsx", 28, "app › menu", attrs=fade(2))
assert "export default async function MenuPage" in src("start/app/menu/page.tsx")
o += [c.html(), c.box(2, 0, "async", ERR)]
o.append(sides(990, 744, 834, [("async 컴포넌트", "서버에서 메뉴를 기다렸다가 그려요. React 15강의 render는 이것을 못 그려요. Next.js 문서도 E2E를 권해요.", ERR, 2)], size=30))
o.append(why("브라우저 조각은 단위 테스트, 서버를 지나는 길은 E2E로 나눠요", 3))
d.save("server", o, "Next.js 앱에서는 E2E가 더 필요해요. 5강에서 배운 서버 컴포넌트 때문이에요. MenuPage처럼 async가 붙은 컴포넌트는 서버에서 메뉴를 다 받은 뒤에 그려요. React 15강에서 쓴 render로 그려 보면 그려지지 않아요. Next.js 공식 문서도 async 서버 컴포넌트는 E2E로 보라고 권해요. 반대로 OrderForm이나 QtyButton처럼 use client가 붙은 조각은 단위 테스트로도 볼 수 있어요. 계산이 복잡한 조각은 단위 테스트로 촘촘하게, 서버를 지나는 길은 E2E로 몇 개만 봐요.")

# =====================================================================================================================
E6 = "6. 실제 상황"
o = d.page("caught", E6, "주문이 안 되던 고장을 테스트가 잡았어요")
rows = [("dim", 'OrderForm.tsx의 name="items"를 name="cart"로 바꾼 뒤'), ("cmd", "npx playwright test")] + P("bug_items", ("ok", "품절인"), ("err", "아메리카노"), ("ok", "이름을"), ("ok", "사장님이"), ("dim", "…"), ("out", "Locator:"), ("out", "Timeout:"), ("dim", "…"), ("err", "> 26"), ("dim", "…"), ("err", "1 failed"))
t = Term(96, 200, 1728, rows, 27, "터미널 · next-cafe", sid="caught")
o += [t.html(), t.tag(1, t.find("✘"), "어느 길이 막혔는지", ERR), t.box(2, t.find("Locator"), "1번 주문을 받았어요", ERR), t.tag(2, t.find("Locator"), "무엇을 기다렸는지", ERR), t.tag(2, t.find("> 26"), "어디서 멈췄는지", ERR)]
o.append(caption(200 + t.h + 36, "빌드와 타입 검사는 통과했던 고장이에요. 배포하기 전에 이 한 줄을 돌리면 손님보다 먼저 알아요.", 3))
d.save("caught", o, "처음 장면으로 돌아왔어요. 숨은 칸의 이름을 바꾸고 테스트를 돌리면 두 잔 주문 테스트만 실패해요. 이름을 보면 어느 길이 막혔는지 알고, Locator 줄을 보면 무엇을 기다리다 멈췄는지 알아요. 주문을 받았다는 글이 5초 동안 안 나왔다는 뜻이에요. 화살표가 붙은 줄이 멈춘 자리예요. 여기까지는 터미널로 충분해요. 왜 안 나왔는지는 그 순간의 화면을 보면 더 빨라요. 다음 쪽에서 열어 봐요. 가운데는 줄여서 점으로 표시했어요." + RUNN, part=("p6", "실제 상황"))

o = d.page("trace", E6, "실패한 순간의 화면을 다시 열어 봐요")
t = Term(96, 190, 1728, [("cmd", "npx playwright show-trace test-results/order-아메리카노…/trace.zip")], 27, "터미널 · next-cafe", sid="trace")
s_, h_ = shot(HERE, "trace", 96, 190 + t.h + 22, 1180, (0, 0, 3000, 1500))
y0 = 190 + t.h + 22
kk = 1180 / 3000
o += [t.html(), s_, box(1, 96 + 4, round(y0 + 350 * kk), round(496 * kk) - 6, round(868 * kk), TEST, 5, 0), box(2, round(96 + 1040 * kk), round(y0 + 800 * kk), round(190 * kk), round(46 * kk), ERR, 5, 0), box(3, round(96 + 4), round(y0 + 1124 * kk), round(496 * kk) - 6, round(94 * kk), OR, 5, 0)]
o.append(sides(1330, y0 + 20, 494, [("한 일의 목록", "누르고 적은 순서대로 있어요. 하나를 고르면 그때 화면이 나와요.", TEST, 1), ("그때의 화면", "\"장바구니가 비어 있어요\"가 떠 있어요. 서버가 장바구니를 못 받은 거예요.", ERR, 2), ("멈춘 걸음", "5초를 기다리다 끝났어요.", OR, 3)], 34, 28))
o.append(caption(y0 + h_ + 20, "주소는 실패한 테스트의 출력 아래쪽에 그대로 적혀 있어요. 복사해서 붙여요.", 3))
d.save("trace", o, "설정에 적은 trace 한 줄 덕분에 실패한 테스트는 기록이 남아요. 테스트 출력 아래쪽에 이 명령이 그대로 나와서 복사하면 돼요. 폴더 이름이 길어서 여기서는 점으로 줄였어요. 창이 열리면 왼쪽에 한 일이 차례로 있어요. 마지막 줄이 빨간색이에요. 고르면 그 순간의 화면이 나오는데, 장바구니가 비어 있어요가 보여요. 위에는 두 잔이 있는데 서버는 비었다고 하니, 화면에서 서버로 보내는 자리를 보면 되겠다고 좁힐 수 있어요. 실제 기록을 열어 찍은 화면이에요.")

o = d.page("faults", E6, "단위 테스트가 놓친 고장 두 가지도 잡아요")
F = [("숨은 칸의 이름을 바꿈", "bug_items", "빌드 통과"), ("담기 버튼을 CSS로 숨김", "bug_hidden", "React 15강에서 놓쳤어요"), ("주문 목록 주소를 틀리게 적음", "bug_url", "React 15강에서 놓쳤어요")]
o.append(T(96, 208, "일부러 낸 고장", 28, SUB))
SHORT = ["품절", "두 잔 주문", "빈 이름", "사장님"]
for j, h in enumerate(SHORT):
    o.append(T(760 + j * 170, 208, h, 28, SUB, 150, "center"))
total = 0
for k, (h, nm, was) in enumerate(F):
    y = 268 + k * 150
    res = re.findall(r"^  ([✓✘])\s+\d", read_out(HERE, nm), re.M)
    assert len(res) == 4 and "✘" in res, nm
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:0;border-top:2px solid {LINE}"></div>')
    o.append(T(96, y + 26, h, 34, INK) + T(96, y + 78, was, 27, GRAY, weight=400))
    for j, r in enumerate(res):
        bad = r == "✘"
        o.append(plate(760 + j * 170 + 35, y + 35, 80, 80, "#FFFFFF", ERR if bad else OK, 12, rise(1 + k), cell("×" if bad else "✓", 40, ERR if bad else OK, True), 4))
    o.append(T(1480, y + 50, f"{res.count('✘')}개가 알려 줘요", 32, ERR, attrs=fade(1 + k)))
o.append(T(96, 760, "숨은 버튼은 진짜 브라우저라서, 틀린 주소는 진짜 서버라서 보여요.", 34, INK, attrs=fade(4)))
o.append(caption(890, "사장님 테스트는 담는 버튼을 안 눌러서, 버튼을 숨겨도 통과해요. 길마다 보는 고장이 달라요.", 4))
d.save("faults", o, "고장 세 가지를 하나씩 내고 네 테스트를 돌렸어요. 첫 줄은 오늘의 고장이에요. 둘째와 셋째는 React 15강에서 단위 테스트 일곱 개가 모두 통과해 버린 것과 같은 종류예요. 버튼에 hidden 클래스를 붙이면 진짜 브라우저에서는 버튼이 없으니 담는 테스트가 실패해요. 주문 목록 주소에서 s를 빼면 진짜 서버가 404를 줘서 주문 현황을 보는 테스트가 실패해요. 실습에서 하나씩 내 보고 끝나면 꼭 되돌려요." + RUNN)

o = d.page("howmany", E6, "꼭 되어야 하는 길 서너 개만 E2E로 써요")
COLS = [("", 330), ("단위 테스트", 699), ("E2E 테스트", 699)]
R = [["돌려 본 시간", f"7개에 {UNIT:g}초", f"4개에 {fa:.0f}초"], ["실패했을 때", "어느 조각인지 바로 알아요", "어느 길인지 알고, 원인은 찾아야 해요"], ["잘 잡는 것", "계산, 조건, 오류 안내", "칸 사이의 약속, CSS, 화면 이동"], ["언제 돌려요", "저장할 때마다", "합치기 전, 배포하기 전"]]
o.append(table(96, 206, 1728, COLS, R, 31, 92, attrs=STAGGER(1, 80), colors={(0, 1): OR, (0, 2): GR}))
y = 700
o.append(T(96, y, "카페에서 고른다면", 30, SUB, attrs=fade(2)))
for k, (h, col, od) in enumerate((("주문하기", GR, 2), ("주문이 막혀야 할 때", GR, 2), ("완료가 손님에게 보이기", GR, 2), ("로그인", GR, 2), ("버튼 색", GRAY, 3), ("소개 글", GRAY, 3))):
    x = 96 + sum(sw(t_, 29, True) + 72 for t_ in ("주문하기", "주문이 막혀야 할 때", "완료가 손님에게 보이기", "로그인", "버튼 색")[:k])
    o.append(plate(x, y + 54, sw(h, 29, True) + 52, 70, "#FFFFFF", col, 35, rise(od), cell(h, 29, col), 4))
o.append(caption(890, "멈추면 돈을 못 받는 길부터 골라요. 나머지는 단위 테스트와 눈으로 봐요.", 3))
d.save("howmany", o, f"둘 중 하나를 고르는 것이 아니라 나눠 맡겨요. 같은 컴퓨터에서 잰 시간은 단위 테스트 일곱 개가 {UNIT:g}초, E2E 네 개가 빌드까지 {fa:.0f}초예요. E2E는 준비가 길고 실패했을 때 원인을 한 번 더 찾아야 해요. 그래서 멈추면 장사가 안 되는 길 몇 개만 골라요. 주문하기, 막혀야 할 때 막히기, 완료가 손님에게 보이기 정도예요. 로그인을 붙였다면 로그인도 좋은 후보예요. 버튼 색이나 소개 글은 여기까지 가져오지 않아요. 단위 테스트는 저장할 때마다, E2E는 합치거나 배포하기 전에 돌려요. 걸린 시간은 컴퓨터마다 달라요.")

# =====================================================================================================================
d.trouble([
    [e("Executable doesn't exist at …"), "브라우저를 안 받았어요", code_("npx playwright install chromium") + "을 한 번 쳐요"],
    [e("… is already used"), "3002번을 다른 것이 쓰고 있어요", "켜 둔 서버를 끄거나 번호 두 곳을 같이 바꿔요"],
    [e("Process from config.webServer was not able to start"), "빌드가 실패했거나 8000번을 다른 서버가 써요", code_("npm run build") + "를 따로 쳐서 오류를 봐요. 빌드가 되면 8000번을 쓰는 서버를 꺼요"],
    [e("strict mode violation … resolved to 3 elements"), "같은 것이 여러 개예요", "먼저 찾아서 줄이거나 앞의 글자까지 적어요"],
    [e("toBeVisible() failed … element(s) not found"), "5초 동안 안 나타났어요", code_("show-trace") + "로 그 순간의 화면을 봐요"],
    ["첫 번째는 통과, 두 번째는 실패", "앞에서 넣은 주문이 남았어요", code_("beforeEach") + "에서 테스트용 파일을 비워요"],
    [e("Failed to launch: … ENOENT"), "cafe-server 폴더를 못 찾았어요", "next-cafe 옆에 있는지, " + code_("cwd") + "의 이름이 맞는지 봐요"],
], "막혔을 때 보는 표예요. 위의 셋과 맨 아래는 준비가 안 된 경우, 가운데 둘은 찾기와 기다리기, 그다음은 남은 주문 문제예요. 메시지가 길면 첫 줄만 견줘 봐요. element not found가 나오면 코드부터 고치지 말고 기록을 열어 그때 화면을 먼저 봐요.", rowh=92)

d.recap([
    ("화면을 열 때", "goto", 'await page.goto("/menu")', OR),
    ("버튼과 링크를 찾을 때", "getByRole", 'page.getByRole("button", { name: "+" })', TEST),
    ("칸에 적을 때", "fill", '.fill("하늘")', TEST),
    ("보일 때까지 기다릴 때", "toBeVisible", "await expect(…).toBeVisible()", GR),
    ("서버에 바로 물을 때", "request", 'await request.get("/api/orders")', PUR),
    ("한 사람이 더 필요할 때", "newPage", "await browser.newPage()", TEST),
    ("시작을 똑같이 맞출 때", "beforeEach", 'writeFile("data/orders.e2e.json", "[]")', PUR),
], "Supabase로 가요. 데이터베이스가 있는 API 서버와 함께 켜 보는 테스트는 FastAPI 25강에서 해요.", "오늘 배운 것을 언제 쓰는지 모았어요. 열고, 찾고, 누르고, 보일 때까지 기다리는 네 가지가 대부분이에요. 데이터는 테스트마다 똑같이 맞추고, 화면으로 확인할 수 없는 것은 request로 서버에 물어요. FastAPI 과목 25강에서는 데이터베이스가 있는 진짜 API 서버까지 함께 켜고 같은 일을 해요.")

d.cheatsheet("E2E 테스트 한 장 요약", ("명령과 파일", TEST, [
    ("npx playwright test", "서버를 켜고 전부 돌려요"), ('… -g "두 잔을"', "이름이 맞는 것만 돌려요"), ("… --headed", "브라우저 창을 띄워요"), ("… --ui", "돌린 뒤 한 걸음씩 되돌려 봐요"),
    ("… show-trace 파일", "실패한 순간을 다시 봐요"), ("webServer", "켤 서버를 모두 적어요")]),
    ("테스트 안에서", GR, [
        ('page.goto("/menu")', "주소를 열어요"), (".click() .fill()", "누르고 적어요"), ("toBeVisible()", "보일 때까지 5초 기다려요"), ("toHaveCount(1)", "개수가 맞을 때까지 기다려요"),
        ("browser.newPage()", "다른 사람의 브라우저예요"), ("test.beforeEach", "테스트마다 먼저 해요")]),
    "한 장으로 모았어요. 왼쪽 아래의 webServer는 설정 파일의 칸 이름이고, 점 세 개는 npx playwright 부분을 줄인 거예요. 실패하면 이름, 기다린 글, 멈춘 줄, 기록 순서로 봐요. 새 길을 쓸 때는 손님이 누르는 순서를 먼저 말로 적고, 한 줄씩 코드로 옮겨요.", kw=(350, 350))

pg = d.finish(ORDER, [("Warning", ERR, "빌드는 되는데", "broke", "big"), ("Play", BL, "브라우저를 여는 테스트", "install", "timeline"), ("Activity", OR, "손님 한 명의 길", "path1", "visible"),
                      ("Database", PUR, "테스트끼리 안 섞이게", "second", "parallel"), ("Users", TEAL, "손님이 가는 다른 길", "empty", "server"), ("Star", GR, "실제 상황", "caught", "howmany")],
              "오늘의 순서예요. 1파트에서 빌드는 되는데 주문이 안 되는 장면을 봐요. 2파트에서 Playwright를 깔고 첫 테스트를 돌려요. 3파트에서 손님 한 명이 주문하는 길을 끝까지 걸어요. 4파트는 테스트가 남긴 주문이 다음 테스트에 섞이는 문제예요. 5파트에서 다른 길 두 개를 더하고, 6파트에서 처음의 고장을 잡아 기록을 열어 봐요.")
if "-p" in sys.argv:
    print({k: v for k, v in pg.items()})
