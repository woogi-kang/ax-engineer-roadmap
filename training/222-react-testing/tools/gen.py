"""Generates every slide of "화면 단위 테스트" (React 15강) and slides/deck.json.

Story: the reset button of React 11강 loses one line and nobody notices, because checking it by hand means 32 combinations.
Part 2 writes one test for Cart and breaks it on purpose. Part 3 finds things the way a guest does (role and text) and clicks.
Part 4 renders the whole App without a server by answering fetch ourselves, and the reset test catches the first scene.
Part 5 is the other side: tests that pass although something is wrong (no await, a wrong address, a button hidden by CSS).
Part 6 breaks the app six ways, counts four caught and two missed, and says what to test first.

Real output: tools/demo.py (tools/out/*.txt) and tools/shots.js (tools/out/*.png). Code is read from start/ and project/.
Lines cut from an output are drawn as one dim "…" row. The number of combinations counts the search box as empty or not.

Stageshow principles used: one focal object a slide (a screen, a code card, a terminal); labels sit on the line they explain;
notes explain and the slide keeps one caption; a comparison changes one thing (with and without await).
Roles: test code blue, app code orange, pass green, fail red, fake answers purple.
Usage: python3 tools/gen.py slides
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa: E402,F403
import llmdeck  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
llmdeck.RC = "#0E7CA8"
d = Deck(sys.argv[1], "화면 단위 테스트", subject="React", n=15, created="2026-12-30T03:00:00Z")
TEST, APP, OK, ERR, FAKE = BL, OR, GR, RED, PUR
RUNN = " 출력은 Vitest 5.1.2로 실제로 돌린 결과예요."


ORDER = ["cover", "toc", "broke", "combos", "big", "install", "config", "setup", "first", "run", "red", "conf_err", "roles", "three", "click", "classname",
         "noserver", "fake", "wait", "twice", "search", "retry", "caught", "clean", "noawait", "url", "hidden", "faults", "what", "watch", "trouble", "recap", "cheatsheet"]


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
    return pick(HERE, name, *spec)


AT, CT = "project/src/App.test.tsx", "project/src/components/Cart.test.tsx"
NAMES = ["합계는 가격과 수량을 곱해 더해요", "빼기를 누르면 그 메뉴 번호를 알려 줘요", "같은 메뉴를 두 번 담으면 한 줄에 두 잔이에요", "품절 메뉴에는 담기 버튼이 없어요",
         "이름으로 찾으면 맞는 메뉴만 남아요", "서버가 500이면 안내와 다시 시도가 나와요", "조건 지우기를 누르면 처음 목록으로 돌아가요"]
for n in NAMES:
    assert n in src(AT) + src(CT), n

# =====================================================================================================================
art = []
for k, n in enumerate(NAMES):
    bad = k == 6
    y = 250 + k * 84
    art.append(T(1010, y, "×" if bad else "✓", 44, lt(ERR if bad else OK), mono=True, attrs=rise(1 + (1 if bad else 0)) + DELAY(k * 70 if not bad else 0), lh=1.3))
    art.append(T(1072, y + 5, n, 32, lt(ERR) if bad else "#DDE2EC", attrs=rise(1 + (1 if bad else 0)) + DELAY(k * 70 if not bad else 0), lh=1.4))
d.cover(["화면 단위", "테스트"], ["버튼을 눌러 보고 확인하는 일을", "코드가 대신 해요"], art,
        "오늘은 버튼을 눌러 보고 확인하는 일을 코드에게 맡겨요. 오른쪽은 오늘 쓸 테스트 일곱 개의 이름이에요. 마지막 하나가 실패했다고 알려 주는데, 이 고장은 화면을 열어 보는 것만으로는 아무도 몰랐던 거예요. 14강까지 만든 my-cafe를 그대로 써요. 서버를 켜지 않아도 테스트는 돌아가요. 파이썬 프로그래밍 19강의 pytest를 들었다면 같은 생각이고, 안 들었어도 처음부터 하나씩 적어요.")

# =====================================================================================================================
E1 = "1. 눈으로만 확인하면"
o = d.page("broke", E1, "조건 지우기를 눌렀는데 '차' 버튼이 그대로예요")
CROP = (110, 510, 1010, 1420)
s1, h1 = shot(HERE, "picked", 96, 256, 500, CROP)
s2, h2 = shot(HERE, "reset_bad", 660, 256, 500, CROP, rise(1), tid="after")
o += [T(96, 200, "녹을 적고 '차'를 고른 화면", 28, SUB), s1, T(660, 200, "조건 지우기를 누른 뒤", 28, SUB, attrs=fade(1)), s2]
bad = src("start/src/components/MenuList.tsx").split("\n")
i = next(k for k, l in enumerate(bad) if "function reset" in l)
now = "\n".join(l[2:] for l in bad[i:i + 6] if "setCategory" not in l)
c = Code(1224, 256, 600, now, "MenuList.tsx", "tsx", 26, attrs=fade(2))
o += [c.html(), sides(1224, 256 + c.h + 34, 600, [("setCategory(\"전체\"); 한 줄이 없어요", "코드를 정리하다 같이 지웠어요. 검색어는 지워지고 메뉴도 나와서 멀쩡해 보여요.", ERR, 2)])]
k_ = 500 / 900
for cx, cy, w_, h_ in ((614, 700, 66, 48), (560, 954, 66, 42)):   # '차' and '1개' in the file's pixels
    o.append(box(1, round(660 + (cx - 110) * k_ - w_ / 2), round(256 + (cy - 510) * k_ - h_ / 2), w_, h_, ERR, 5, 20))
o.append(caption(890, "빌드도 되고 빨간 줄도 없어요. 분류를 고르고 지워 본 사람만 알 수 있어요.", 2))
d.save("broke", o, "조건 지우기를 고치다 한 줄을 같이 지운 화면이에요. 왼쪽은 녹이라고 적고 차 분류를 고른 모습이에요. 조건 지우기를 누르면 검색어는 비워지는데, 차 버튼은 그대로 눌려 있고 개수도 1개예요. 네 개가 다 나와야 맞아요. 코드를 보면 setCategory 한 줄이 없어요. 타입스크립트도 빌드도 아무 말을 안 해요. 분류를 고른 다음에 지우기를 눌러 본 사람만 알 수 있어서, 보통은 손님이 먼저 알게 돼요. 화면은 실제로 그 줄을 지우고 찍었어요.", part=("p1", "눈으로만 확인하면"))

o = d.page("combos", E1, "메뉴 찾기의 조건 네 가지를 섞으면 32가지예요")
DIMS = [("검색어", ["비움", "적음"], BL), ("분류", ["전체", "커피", "차", "디저트"], OR), ("가격", ["전체", "5000원"], PUR), ("품절", ["보기", "빼기"], TEAL)]
y = 214
for k, (h, vals, col) in enumerate(DIMS):
    o.append(T(96, y + 12, h, 34, col, attrs=rise(1)))
    x = 250
    for v in vals:
        w = 24 + sw(v, 28, True) + 24
        o.append(plate(x, y, w, 68, "#FFFFFF", col, 34, rise(1) + DELAY(k * 60), cell(v, 28, col)))
        x += w + 14
    o.append(T(800, y + 10, f"{len(vals)}가지", 36, INK, attrs=rise(1), mono=False))
    y += 104
o.append(T(96, y + 40, "2 × 4 × 2 × 2", 56, INK, mono=True, attrs=fade(2)))
o.append(T(630, y + 40, "= 32", 56, ERR, mono=True, attrs=fade(2)))
for n in range(32):
    x, yy = 1200 + (n % 8) * 78, 236 + (n // 8) * 118
    good = n < 8
    if n % 8 == 0:
        o.append(T(1080, yy + 26, DIMS[1][1][n // 8], 28, OR, attrs=fade(2)))
    o.append(plate(x, yy, 64, 94, "#FFFFFF", OK if good else ERR, 10, fade(2) + (DELAY(n // 8 * 60)), cell("✓" if good else "×", 34, OK if good else ERR, True), 3))
o.append(T(1080, 730, "앞의 고장은 분류가 '전체'일 때만<br>지워 봤다면 안 보여요", 30, INK, 760, attrs=fade(3)))
o.append(caption(890, "한 줄 고칠 때마다 32가지를 다시 눌러 보기는 어려워요. 그래서 눌러 보는 일을 코드로 적어 둬요.", 3))
d.save("combos", o, "11강에서 만든 메뉴 찾기에는 조건이 네 가지 있어요. 검색어는 비웠을 때와 적었을 때 두 가지로 쳐요. 분류는 네 가지, 가격은 두 가지, 품절도 두 가지예요. 섞으면 32가지 화면이에요. 오른쪽은 32칸에서 조건 지우기를 눌러 본 결과예요. 분류가 전체인 첫 줄 여덟 칸은 멀쩡해 보여요. 여기만 눌러 본 사람은 방금 같은 고장을 몰라요. 눌러 보는 순서를 코드로 적어 두면 컴퓨터가 고칠 때마다 다시 눌러 줘요. 이것이 테스트예요.")

o = d.page("big", E1, "테스트는 그리고, 누르고, 확인하는 세 걸음이에요")
STEP = [("그려요", "render(<App />)", "앱을 화면에 올려요", TEST), ("눌러요", "userEvent.click(담기)", "손님이 하는 일을 해요", OR), ("확인해요", "expect(장바구니 1잔)", "나와야 할 글이 있는지 봐요", OK)]
for k, (h, cc, t_, col) in enumerate(STEP):
    x = 96 + k * 596
    o.append(plate(x, 212, 536, 296, "#FFFFFF", col, 18, rise(1 + k), cell(h, 52, col) + f'<div style="height:18px"></div>' + cell(e(cc), 30, INK, True) + f'<div style="height:10px"></div>' + cell(t_, 28, SUB), 4))
    if k:
        o.append(arrow(x - 54, 360, x - 10, 360, SUB, 1 + k, 6, 20))
o.append(plate(96, 580, 1728, 236, "#ECEAE3", None, 18, fade(4)))
o.append(T(136, 604, "이 일이 일어나는 곳", 28, SUB, attrs=fade(4)))
for k, (h, t_, col) in enumerate((("Vitest", "테스트 파일을 찾아 돌리고 결과를 알려 줘요", TEST), ("jsdom", "브라우저 창 없이 만든 가짜 화면이에요", FAKE), ("Testing Library", "그 화면에 그리고, 찾고, 눌러요", OR))):
    o.append(T(136 + k * 570, 664, h, 40, col, attrs=fade(4), mono=True))
    o.append(T(136 + k * 570, 732, t_, 27, INK, 500, attrs=fade(4), weight=400))
o.append(caption(890, "브라우저도 서버도 켜지 않아서 일곱 개를 돌리는 데 2초가 안 걸려요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 테스트 하나는 늘 세 걸음이에요. 앱을 그리고, 손님이 할 일을 하고, 나와야 할 글이 있는지 확인해요. 가운데 줄의 담기와 장바구니 1잔은 읽기 쉽게 줄여 적은 말이고, 진짜 코드는 다음 파트부터 써요. 아래는 도구 세 가지예요. Vitest는 테스트를 돌려 주는 도구이고 Vite 설정을 같이 써요. jsdom은 Node 안에 만든 가짜 화면이에요. Testing Library는 그 화면에 컴포넌트를 그리고 버튼을 찾아 눌러요. 창을 띄우지 않아서 빨라요. 대신 진짜 브라우저가 아니라서 못 보는 것이 있고, 5파트에서 직접 겪어요.")

# =====================================================================================================================
E2 = "2. 첫 테스트"
o = d.page("install", E2, "도구 다섯 개를 개발용으로 설치해요")
rows = [("cmd", "cd ~/my-cafe"), ("cmd", "npm install -D vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom")]
ins = out_lines(HERE, "install")
rows += [("out", next(l for l in ins if l.startswith("added"))), ("ok", next(l for l in ins if l.startswith("found")))]
t = Term(96, 200, 1728, rows, 26, "터미널 · my-cafe", sid="install")
o.append(t.html())
y = 200 + t.h + 44
for k, (n_, v_, col) in enumerate((("vitest", "테스트를 돌려요", TEST), ("jsdom", "브라우저 창 대신 쓰는 가짜 화면이에요", FAKE), ("@testing-library/react", "컴포넌트를 그리고 화면에서 찾아요", OR),
                                   ("@testing-library/user-event", "사람처럼 누르고 글자를 적어요", OR), ("@testing-library/jest-dom", "\"화면에 있어요\" 같은 확인 말을 더해요", OK))):
    o.append(T(96, y + k * 72, n_, 32, col, mono=True, attrs=rise(1) + DELAY(k * 60)))
    o.append(T(760, y + k * 72 + 2, v_, 30, INK, weight=400, attrs=rise(1) + DELAY(k * 60)))
o.append(why("-D로 넣으면 package.json에서 앱이 쓰는 것과 만들 때만 쓰는 것이 나뉘어요", 2))
d.save("install", o, "my-cafe 폴더에서 도구 다섯 개를 설치해요. 이름이 길어도 하는 일은 하나씩이에요. vitest가 테스트를 돌리고, jsdom이 가짜 화면이 되고, testing-library 세 개가 그리기, 누르기, 확인하기를 맡아요. -D는 개발할 때만 쓰는 도구라는 표시예요. added 뒤의 숫자는 그때그때 달라요. 여기 적은 다섯 개는 모두 널리 쓰는 것이고, 버전은 README에 적어 뒀어요.", part=("p2", "첫 테스트"))

o = d.page("config", E2, "설정은 두 곳이에요: vite.config.ts와 setup.ts")
conf = src("project/vite.config.ts").split("\n")
short = "\n".join([conf[0], "", "export default defineConfig({", "  // plugins와 server는 14강 그대로예요"] + conf[next(k for k, l in enumerate(conf) if "test: {" in l):])
c1 = Code(96, 200, 1010, short, "vite.config.ts", "ts", 28, "my-cafe")
o += [c1.html(), c1.box(1, 0, '"vitest/config"', TEST), c1.box(2, c1.find("test: {"), "test: {", TEST), c1.band(2, c1.find("test: {"), c1.find("test: {") + 3, TEST)]
o.append(sides(1150, c1.ly(0) - 8, 674, [("불러오는 곳을 바꿔요", "vite에서 가져오면 test 칸에 빨간 줄이 생기고 빌드가 멈춰요.", TEST, 1)]))
o.append(sides(1150, c1.ly(c1.find("test: {")) - 26, 674, [("environment", "가짜 화면 jsdom을 켜요.", FAKE, 2), ("setupFiles", "테스트보다 먼저 읽을 파일이에요. 다음 쪽에서 써요.", OK, 2)], 22))
c2_t = {"scripts": 1}
c2 = Code(96, 200 + c1.h + 28, 1010, '"scripts": {\n  "dev": "vite",\n  "test": "vitest",', "package.json", "json", 28, "my-cafe", attrs=fade(3))
o += [c2.html(), c2.band(3, 2, 2, TEST)]
o.append(sides(1150, c2.ly(1) - 4, 674, [("npm test", "이제 이 두 낱말로 테스트가 돌아요.", TEST, 3)]))
d.save("config", o, "설정 파일은 있던 것에 조금만 더해요. vite.config.ts에서 첫 줄의 vite를 vitest/config로 바꿔요. vite에서 그대로 가져오면 타입스크립트가 test라는 칸을 몰라서 빨간 줄을 긋고 npm run build도 멈춰요. test 칸에는 두 줄이에요. environment는 가짜 화면을 켜는 말이고, setupFiles는 테스트를 시작하기 전에 읽을 파일이에요. 플러그인과 proxy는 14강까지 쓰던 그대로예요. package.json의 scripts에는 test 한 줄을 더해요. dev 아래에 넣고, 나머지 줄은 지우지 않아요.")

o = d.page("setup", E2, "setup.ts는 테스트가 끝날 때마다 자리를 치워요")
c = Code(96, 210, 1040, src("project/src/setup.ts"), "setup.ts", "ts", 31, "my-cafe › src")
o += [c.html(), c.lsp(1, 0), c.lsp(2, c.find("cleanup();")), c.lsp(3, c.find("localStorage")), c.lsp(4, c.find("unstub")), lspot_off(5)]
o.append(sides(1180, 216, 644, [("확인하는 말 더하기", "toBeInTheDocument 같은 말을 expect 뒤에 쓸 수 있어요.", OK, 1), ("그린 화면 지우기", "앞 테스트의 버튼이 남지 않아요.", TEST, 2),
                                 ("저장한 장바구니 지우기", "12강부터 localStorage에 담겨요.", OR, 3), ("가짜로 바꾼 것 되돌리기", "4파트에서 fetch를 가짜로 바꿔요.", FAKE, 4)], 30))
o.append(caption(890, f"이 줄들이 없으면 어떻게 되는지는 {PG('clean')}쪽에서 직접 봐요.", 5))
o.append(why("테스트가 앞 테스트의 흔적을 보면, 순서만 바뀌어도 결과가 달라져요", 5))
d.save("setup", o, "src 폴더에 setup.ts를 만들어요. 첫 줄은 확인하는 말을 더해 줘요. toBeInTheDocument는 화면에 있어야 한다는 뜻이에요. afterEach는 테스트 하나가 끝날 때마다 실행돼요. 여기서 세 가지를 치워요. cleanup은 그려 둔 화면을 지우고, localStorage.clear는 12강에서 넣은 장바구니 저장을 지우고, unstubAllGlobals는 4파트에서 가짜로 바꿀 fetch를 되돌려요. 지금은 자리만 잡아 두면 돼요.")

o = d.page("first", E2, "첫 테스트는 장바구니 합계예요")
import importlib.util  # noqa: E402
spec_ = importlib.util.spec_from_file_location("demo", os.path.join(HERE, "demo.py"))
demo = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(demo)
c = Code(96, 200, 1190, demo.ONE, "Cart.test.tsx", "tsx", 27, "my-cafe › src › components")
o += [c.html(), c.band(1, 4, 7, OR), c.band(2, c.find("render(<Cart"), c.find("render(<Cart"), TEST), c.band(3, c.find("expect(screen"), c.find("expect(screen"), GR)]
o.append(sides(1330, c.ly(4) - 14, 494, [("넣을 것", "두 잔짜리와 한 잔짜리를 손으로 적어요.", OR, 1)]))
o.append(sides(1330, c.ly(9) - 14, 494, [("그리기", "Cart 하나만 그려요. 누를 일이 없는 함수는 비워 둬요.", TEST, 2), ("확인하기", "4500 × 2 + 5500 = 14500", GR, 3)], 26))
o.append(T(96, 200 + c.h + 34, "파일 이름이 .test.tsx로 끝나면 Vitest가 알아서 찾아요. 테스트할 파일 옆에 둬요.", 30, INK, attrs=fade(4)))
o.append(why("기대하는 값은 손으로 계산해 적어요. 코드로 또 계산하면 같이 틀려도 몰라요", 4))
d.save("first", o, "첫 테스트는 서버도 버튼도 필요 없는 장바구니 합계예요. test의 첫 칸은 이름이고 한국어로 문장처럼 적어요. 실패했을 때 이 이름이 그대로 나와요. 넣을 것은 메뉴 두 줄이에요. render로 Cart만 그리고, screen.getByText로 합계 14500원이라는 글을 찾아요. screen은 방금 그린 가짜 화면 전체예요. 14500은 손으로 계산한 값이에요. 여기에 가격 곱하기 수량을 코드로 다시 적으면 앱과 테스트가 같은 실수를 해도 통과해요. onRemove와 onClear는 꼭 줘야 하는 props라서 아무것도 안 하는 함수를 넣었어요.")

o = d.page("run", E2, "초록 줄이 나오면 통과예요")
t = Term(96, 200, 1728, [("cmd", "npx vitest run src/components/Cart.test.tsx")] + P("first", ("out", "RUN"), "", ("ok", "Cart.test.tsx"), "", ("out", "Test Files"), ("ok", "Tests"), ("dim", "Duration")), 28, "터미널 · my-cafe", sid="run")
o += [t.html(), t.box(1, t.find("✓"), "(1 test)", OK), t.box(2, t.find("Tests  1"), "1 passed (1)", OK), t.box(3, t.find("Duration"), t.rows[t.find("Duration")][1].split("(")[0].split()[-1], OR)]
y = 200 + t.h + 50
for k, (h, b_, col) in enumerate((("파일 하나", "그 안의 테스트 수를 적어요", OK), ("모두 통과", "하나라도 실패하면 빨간 글로 바뀌어요", OK), ("1초쯤", "거의 다 가짜 화면을 켜는 시간이에요", OR))):
    s_, _ = side(96 + k * 590, y, 540, h, b_, col, 1 + k, 30)
    o.append(s_)
o.append(caption(890, "vitest run은 한 번 돌고 끝나요. npm test는 켜 둔 채 파일을 고칠 때마다 다시 돌아요.", 3))
d.save("run", o, "파일 하나만 돌려 봤어요. npx vitest run 뒤에 파일 이름을 적으면 그 파일만, 안 적으면 전부 돌아요. 체크 표시 줄에는 파일 이름과 테스트 수가 나와요. Tests 줄이 전체 결과예요. Duration은 걸린 시간인데 대부분 가짜 화면을 켜는 데 쓰였어요. 시간은 컴퓨터마다 달라요. run을 붙이면 한 번 돌고 끝나고, 안 붙이면 켜진 채로 기다려요. 켜 두고 쓰는 방법은 " + f"{PG('watch')}쪽에서 해요." + RUNN)

o = d.page("red", E2, "수량을 빼먹으면 어느 글이 없는지 알려 줘요")
c = Code(96, 200, 1728, "const total = items.reduce((sum, c) => sum + c.price, 0);", "Cart.tsx", "tsx", 30, "곱하기 수량을 지웠어요")
o += [c.html(), c.box(1, 0, "c.price", ERR)]
rows = P("first_red", ("err", "× 합계"), "", ("err", "Unable to find"), ("dim", "…"), ("out", "합계"), ("warn", "10000"), ("out", "원"), ("dim", "…"), ("out", "12|"), ("err", "^"))
rows = [(k, v[:98] + ("…" if len(v) > 98 else "")) for k, v in rows]
t = Term(96, 200 + c.h + 26, 1728, [("cmd", "npx vitest run src/components/Cart.test.tsx")] + rows, 27, "터미널 · my-cafe", sid="red")
o += [t.html(), t.box(2, t.find("Unable"), "합계 14500원", ERR), t.box(3, t.find("10000"), "10000", OR), t.tag(2, t.find("× 합계"), "실패한 테스트의 이름", ERR), t.tag(3, t.find("10000"), "지금 화면에 있는 값", OR), t.tag(3, t.find("12|"), "멈춘 줄", ERR)]
d.save("red", o, "테스트를 믿으려면 한 번은 실패하는 것을 봐야 해요. Cart.tsx에서 곱하기 수량을 지우고 다시 돌렸어요. 먼저 실패한 테스트의 이름이 나와요. 다음 줄은 합계 14500원이라는 글을 못 찾았다는 뜻이에요. 그 아래에는 지금 화면에 무엇이 있는지 통째로 나와요. 길어서 겁나지만 합계라는 글자만 찾아 가면 10000이 보여요. 두 잔을 한 잔으로 친 값이에요. 마지막은 멈춘 줄 번호예요. 확인했으면 c.qty를 되돌려요. 가운데 줄은 줄여서 점으로 표시했어요." + RUNN)

o = d.page("conf_err", E2, "설정을 빠뜨리면 이 두 메시지가 나와요")
for k, (nm, need, h, fix, frag, col) in enumerate((("no_env", "document is not defined", "가짜 화면이 안 켜졌어요", 'environment: "jsdom"', "document", ERR), ("no_setup", "Invalid Chai property", "확인하는 말을 못 읽었어요", 'setupFiles: "./src/setup.ts"', "toBeInTheDocument", ERR))):
    y = 204 + k * 340
    t = Term(96, y, 1728, P(nm, ("err", "FAIL"), ("err", need)), 30, "터미널 · my-cafe", sid="conf_err")
    o += [t.html(), t.box(1 + k, 1, frag, ERR)]
    o.append(T(96, y + t.h + 26, h, 34, ERR, attrs=fade(1 + k)))
    o.append(arrow(560, y + t.h + 50, 640, y + t.h + 50, OK, 1 + k, 5, 18))
    o.append(T(670, y + t.h + 28, e(fix), 32, OK, mono=True, attrs=fade(1 + k)))
    o.append(T(1290, y + t.h + 29, "줄이 test 칸에 있는지 봐요", 30, INK, attrs=fade(1 + k), weight=400))
o.append(caption(896, "vite.config.ts를 고쳤는데도 같으면 파일을 저장했는지, test 칸이 defineConfig 안에 있는지 봐요.", 2))
d.save("conf_err", o, "처음에 가장 자주 만나는 두 메시지예요. document is not defined는 가짜 화면이 없어서 그릴 곳이 없다는 뜻이에요. environment 줄이 빠졌거나 오타가 난 거예요. 아래에 clear를 읽을 수 없다는 오류가 하나 더 나와도 원인은 같아요. Invalid Chai property는 toBeInTheDocument라는 말을 모르겠다는 뜻이에요. setup.ts를 안 읽었으니 setupFiles 줄을 봐요. Chai는 Vitest 안에서 확인을 맡는 부품 이름이에요. 설정을 한 줄씩 지우고 실제로 돌려서 옮긴 메시지예요.")

# =====================================================================================================================
E3 = "3. 손님처럼 찾고 누르기"
o = d.page("roles", E3, "손님이 보는 이름으로 찾아요: 역할과 글자")
s_, h_ = shot(HERE, "start", 96, 220, 860, (150, 1110, 970, 1490))
o.append(s_)
kk = 860 / 820
TAGS = [(1190, "heading", "아메리카노", 'getByRole("heading", { name: "아메리카노" })', OR, 0.17), (0, "글자", "4500원", 'getByText("4500원")', TEAL, 0.42), (0, "button", "담기", 'getByRole("button", { name: "담기" })', GR, 0.68)]
for k, (_, role, nm, code, col, fy) in enumerate(TAGS):
    y = 236 + k * 150
    o.append(T(1040, y, role, 30, col, mono=role != "글자", attrs=rise(1 + k)))
    o.append(T(1220, y, nm, 30, INK, attrs=rise(1 + k)))
    o.append(T(1040, y + 50, e(code), 26 if len(code) < 46 else 25, col, mono=True, attrs=rise(1 + k)))
    o.append(arrow(1024, y + 26, 450 if k == 0 else 316 if k == 1 else 350, 220 + h_ * fy, col, 1 + k, 4, 16))
o.append(T(96, 690, "역할(role)은 태그가 화면에서 맡은 일이에요.", 32, INK, attrs=fade(4)))
o.append(T(96, 746, "&lt;h2&gt;는 heading, &lt;button&gt;은 button이에요. 눈이 안 보이는 손님의 화면 읽기 프로그램도 이 이름으로 읽어 줘요.", 30, SUB, 1700, attrs=fade(4), weight=400))
o.append(why("역할과 이름으로 찾으면 색이나 태그 안쪽을 고쳐도 테스트가 안 깨져요", 4))
d.save("roles", o, "화면에서 무엇을 찾을 때는 손님이 부르는 이름으로 찾아요. 손님은 초록색 rounded-full 버튼을 찾지 않고 담기 버튼을 찾아요. getByRole의 첫 칸은 역할이고, name은 그 위에 적힌 글자예요. h2 태그는 heading이라는 역할이 이미 있고 button 태그는 button이에요. 따로 적지 않아도 돼요. 버튼도 제목도 아닌 글은 getByText로 찾아요. 가격 4500원처럼요. HTML 강의에서 배운 의미 있는 태그를 쓰면 테스트도 쉬워져요.", part=("p3", "손님처럼 찾고 누르기"))

o = d.page("three", E3, "getBy, queryBy, findBy는 못 찾았을 때가 달라요")
COLS = [("이름", 330), ("못 찾으면", 430), ("기다리나요", 420), ("이럴 때 써요", 548)]
R3 = [[code_("getBy…", TEST), "바로 실패해요", "안 기다려요", "지금 꼭 있어야 하는 것"],
      [code_("queryBy…", PUR), code_("null", PUR) + "을 돌려줘요", "안 기다려요", "없어야 하는 것을 확인할 때"],
      [code_("findBy…", GR), "1초 뒤에 실패해요", "1초까지 기다려요", "서버 답처럼 늦게 뜨는 것. 앞에 " + code_("await", GR)]]
o.append(table(96, 206, 1728, COLS, R3, 32, 112, colors={(0, 1): ERR, (1, 1): PUR, (2, 2): OK}, attrs=STAGGER(1, 90)))
c = Code(96, 660, 1728, 'screen.getByRole("heading", { name: "녹차" })\nexpect(screen.queryByRole("heading", { name: "아메리카노" })).not.toBeInTheDocument()\nawait screen.findByRole("heading", { name: "녹차" })', "이렇게 써요", "tsx", 28, attrs=fade(2))
o += [c.html(), c.mark(2, 0, "getByRole", TEST), c.mark(2, 1, "queryByRole", PUR), c.mark(2, 2, "findByRole", GR)]
o.append(T(96, 906, "여러 개를 찾을 때는 getAllBy, findAllBy예요. 배열로 돌려줘요.", 30, INK, attrs=fade(3)))
d.save("three", o, "찾는 말의 앞부분이 세 가지예요. 뒤의 ByRole과 ByText는 같아요. getBy는 지금 있어야 해요. 없으면 그 자리에서 실패해요. queryBy는 없으면 null을 돌려줘요. 없어야 맞는 것을 확인할 때만 써요. findBy는 1초까지 기다려요. 서버에서 온 메뉴처럼 조금 뒤에 뜨는 것에 써요. findBy는 Promise를 돌려주니 await가 꼭 있어야 해요. 이 await를 빠뜨리면 생기는 일은 " + f"{PG('noawait')}쪽에서 봐요." + " 담기 버튼처럼 여러 개면 getAllBy로 찾아서 배열로 받아요.")

o = d.page("click", E3, "빼기를 누르면 몇 번 메뉴인지 알려 주는지 봐요")
c = Code(96, 200, 1180, block(CT, 'test("빼기'), "Cart.test.tsx", "tsx", 27, "my-cafe › src › components")
o += [c.html(), c.band(1, 1, 1, PUR), c.band(2, 3, 3, OR), c.band(3, 4, 4, GR)]
o.append(sides(1320, c.ly(0) - 6, 504, [("기록하는 가짜 함수", "vi.fn()은 언제, 무엇을 받고 불렸는지 적어 둬요.", PUR, 1), ("둘째 빼기 누르기", "[1]은 두 번째예요. 모카 줄이에요.", OR, 2), ("3번을 받았나요", "모카의 id가 3이에요.", GR, 3)], 26))
rows = [("dim", "onRemove(c.id)를 onRemove(c.qty)로 바꾸면")] + P("remove_red", ("err", "× 빼기"), ("err", "AssertionError"), ("dim", "…"), ("ok", "-   3,"), ("err", "+   1,"))
t = Term(96, 200 + c.h + 30, 1180, rows, 26, "터미널 · my-cafe", attrs=fade(4), sid="click")
o += [t.html(), t.tag(4, t.find("-   3"), "받았어야 하는 값", GR), t.tag(4, t.find("+   1"), "실제로 받은 값", ERR)]
o.append(sides(1320, 200 + c.h + 150, 504, [("async와 await", "누르기는 사람처럼 조금 걸려요. 다 누를 때까지 기다린 다음 확인해요.", TEST, 4)]))
o.append(why("Cart는 지우는 일을 부모에게 맡겨요. 그래서 부모에게 무엇을 말했는지만 봐요", 4))
d.save("click", o, "이번에는 눌러 봐요. Cart는 목록을 직접 지우지 않고 부모가 준 onRemove를 불러요. 10강에서 props로 함수를 넘긴 그 모양이에요. 그래서 부모 대신 vi.fn으로 만든 가짜 함수를 줘요. 이 함수는 불릴 때마다 받은 값을 적어 둬요. 빼기 버튼이 두 개라서 getAllByRole로 찾고 두 번째를 눌러요. 모카의 번호 3을 받았으면 통과예요. 코드를 잘못 고쳐 수량을 넘기면 3 대신 1을 받았다고 알려 줘요. 빼기 표시가 기대한 값, 더하기 표시가 받은 값이에요. userEvent는 await와 같이 써요." + RUNN)

o = d.page("classname", E3, "클래스로 찾으면 색만 바꿔도 깨져요")
c1 = Code(96, 200, 846, 'container.querySelector(\n  ".bg-green-700",\n)', "클래스로 찾기", "tsx", 30)
c2 = Code(978, 200, 846, 'screen.getByRole(\n  "button", { name: "담기" },\n)', "역할과 글자로 찾기", "tsx", 30)
o += [c1.html(), c2.html(), c1.box(1, 1, '".bg-green-700"', ERR), c2.box(1, 1, '"담기"', GR)]
rows = [("dim", "담기 버튼을 bg-green-700에서 bg-amber-700으로 바꾼 뒤"), ("cmd", "npx vitest run src/components/Class.test.tsx")] + P("class_ok", ("err", "× 클래스로"), ("ok", "✓ 역할과"), "", ("err", "Tests"))
t = Term(96, 200 + c1.h + 40, 1728, rows, 30, "터미널 · my-cafe", attrs=fade(2), sid="classname")
o += [t.html(), t.tag(2, t.find("× 클래스로"), "버튼은 멀쩡한데 실패했어요", ERR), t.tag(2, t.find("✓ 역할과"), "색이 바뀌어도 담기는 담기예요", GR)]
o.append(caption(880, "손님에게 달라진 것이 없는데 실패하는 테스트가 쌓이면, 진짜 실패도 안 보게 돼요.", 3))
d.save("classname", o, "같은 버튼을 두 가지로 찾아 놓고 색만 바꿔 봤어요. 왼쪽의 container는 render가 돌려주는, 그린 화면을 담은 상자예요. 거기서 클래스로 찾은 테스트는 실패해요. 담기는 그대로 되는데도요. 오른쪽처럼 역할과 글자로 찾으면 통과해요. 이유 없이 실패하는 테스트가 많아지면 사람들은 빨간 줄을 그냥 넘기게 돼요. 그래서 테스트는 손님에게 달라진 것이 있을 때만 실패하는 편이 좋아요. 비교하려고 잠깐 만든 파일이라 실습 파일에는 없어요." + RUNN)

# =====================================================================================================================
E4 = "4. 서버 없이 App 전체 보기"
o = d.page("noserver", E4, "App을 그리면 메뉴 대신 오류 안내가 나와요")
c = Code(96, 200, 1060, "\n".join(demo.S["no_server"][0][demo.TA].strip("\n").split("\n")[4:]), "App.test.tsx", "tsx", 24, "my-cafe › src")
t = Term(96, 200 + c.h + 26, 1060, P("no_server", ("err", "× 메뉴가"), ("dim", "…"), ("err", "Failed to parse URL"), ("dim", "…"), ("err", "Unable to find role")), 22.5, "터미널 · my-cafe", attrs=fade(1), sid="noserver")
s_, h_ = shot(HERE, "error", 1230, 200, 594, (110, 930, 1010, 1360), rise(2))
o += [c.html(), t.html(), t.box(1, t.find("parse URL"), "/api/menus.json", ERR), s_]
o.append(T(1230, 200 + h_ + 24, "가짜 화면에도 이 안내가 떴어요", 28, ERR, 594, attrs=fade(2)))
o.append(sides(1230, 200 + h_ + 100, 594, [("테스트에는 주소가 없어요", "브라우저는 /api 앞에 localhost:5173을 붙여 줘요. 테스트는 붙일 주소를 몰라서 14강의 catch로 갔어요.", ERR, 2)]))
o.append(caption(890, "서버를 켜도 똑같이 실패해요. 그래서 fetch를 가짜로 바꾸고 답을 직접 적어요.", 3))
d.save("noserver", o, "이제 App 전체를 그려 봐요. App 안의 MenuList는 켜지자마자 fetch로 메뉴를 물어봐요. 적은 주소는 슬래시 api로 시작해요. 브라우저에서는 지금 열린 주소를 앞에 붙여 주는데, 테스트에는 열린 주소가 없어요. 그래서 주소를 읽을 수 없다는 오류가 나고, 14강에서 만든 메뉴를 불러오지 못했어요 안내가 가짜 화면에 떴어요. 오른쪽은 같은 화면을 브라우저에서 찍은 거예요. 서버를 켜고 테스트하는 방법은 Next.js 21강에서 해요. 오늘은 서버의 답까지 우리가 적어요." + RUNN, part=("p4", "서버 없이 App 전체 보기"))

o = d.page("fake", E4, "fetch를 가짜로 바꾸고, 답도 직접 적어요")
top = src(AT)
c = Code(96, 200, 1240, top[top.index("const menus"):top.index('\ntest("같은')].rstrip(), "App.test.tsx", "tsx", 24, "my-cafe › src", sid="fake")
o += [c.html(), c.band(1, 1, 3, OR), c.band(2, c.find("const ask"), c.find("const ask"), PUR), c.band(3, c.find("mockImpl"), c.find("mockImpl"), GR), c.band(4, c.find("stubGlobal"), c.find("stubGlobal"), PUR)]
o.append(sides(1370, c.ly(0) - 4, 454, [("서버가 줄 메뉴 셋", "품절 하나를 꼭 넣어요.", OR, 1), ("가짜 fetch", "불린 기록도 남아요.", PUR, 2), ("답하는 법", "진짜 서버처럼 JSON을 돌려줘요.", GR, 3), ("바꿔 끼우기", "앱이 fetch를 부르면 ask가 받아요.", PUR, 4)], 24))
y = 200 + c.h + 46
for k, (nm, col) in enumerate((("App", OR), ("fetch(…)", OR), ("ask", PUR), ("menus 3개", GR))):
    x = 96 + k * 320
    o.append(plate(x, y, 220, 84, "#FFFFFF", col, 14, fade(5), cell(nm, 28, col, True)))
    if k:
        o.append(arrow(x - 90, y + 42, x - 12, y + 42, SUB, 5, 5, 18))
o.append(T(96, y + 106, "beforeEach는 테스트마다 먼저 실행돼요. 앞 테스트가 바꾼 답이 남지 않아요.", 28, INK, attrs=fade(5)))
d.save("fake", o, "App은 fetch라는 이름만 불러요. 그래서 그 이름에 우리 함수를 끼우면 서버 없이도 답이 와요. 먼저 서버가 줄 메뉴를 세 개만 적어요. 라떼는 일부러 품절로 뒀어요. ask는 기록하는 가짜 함수예요. mockImplementation에는 불렸을 때 할 일을 적어요. Response.json은 진짜 서버의 답과 같은 모양을 만들어 줘서 res.ok와 res.json이 그대로 돼요. vi.stubGlobal이 전체에서 쓰는 fetch를 ask로 바꿔요. mockReset은 앞 테스트에서 적어 둔 답과 기록을 비우는 말이에요. beforeEach로 감싸면 테스트마다 새로 끼워요. 끝나면 setup.ts의 unstubAllGlobals가 되돌려요.")

o = d.page("wait", E4, "메뉴는 조금 뒤에 뜨니까 findBy로 기다려요")
X = lambda v: 160 + v * 1600  # noqa: E731
o.append(f'<div style="position:absolute;left:160px;top:330px;width:1600px;height:8px;border-radius:4px;background:#C9CED8"></div>')
for v, h, b_, col in ((0.0, "render", "첫 화면", TEST), (0.42, "가짜 답 도착", "setMenus", PUR), (0.6, "다시 그림", "메뉴 카드 3장", OK)):
    o.append(plate(X(v) - 14, 320, 28, 28, col, None, 14))
    o.append(T(X(v) - 60 if v else X(v) - 14, 232, h, 32, col))
    o.append(T(X(v) - 60 if v else X(v) - 14, 276, b_, 26, SUB, weight=400))
o.append(plate(X(0) + 20, 372, X(0.6) - X(0) - 40, 60, "#FFF3D6", None, 8, "", cell("메뉴를 불러오는 중이에요…", 26, OR)))
o.append(plate(X(0.6) + 4, 372, X(1) - X(0.6), 60, "#DDF1E3", None, 8, "", cell("아메리카노 · 라떼 · 녹차", 26, OK)))
o.append(T(X(0) + 4, 470, "↑ getBy는 여기서 바로 봐요", 30, ERR, attrs=fade(1)))
o.append(T(X(0.6) - 10, 470, "↑ findBy는 여기까지 기다려요", 30, OK, attrs=fade(2)))
rows = [("cmd2", 'const tea = screen.getByRole("heading", { name: "녹차" });')] + P("getby_now", ("err", "× 메뉴가"), ("err", "Unable to find an accessible"))
t = Term(96, 540, 1728, rows, 26, "바로 찾으면", attrs=fade(1), sid="wait")
c = Code(96, 540 + t.h + 26, 1728, 'const tea = await screen.findByRole("heading", { name: "녹차" });', "App.test.tsx", "tsx", 28, attrs=fade(2))
o += [t.html(), c.html(), c.box(2, 0, "await screen.findByRole", GR)]
d.save("wait", o, "가짜 답도 바로 오지는 않아요. 앱은 먼저 불러오는 중 화면을 그리고, 답이 오면 메뉴를 다시 그려요. 14강에서 본 순서 그대로예요. render 바로 다음 줄에서 getBy로 찾으면 아직 불러오는 중이라 녹차가 없어요. 그래서 실패해요. findBy는 나타날 때까지 조금씩 다시 찾아보고, 나타나면 바로 다음 줄로 가요. 처음 한 번만 findBy로 기다리면 그다음부터는 getBy를 써도 돼요. 시간 막대의 길이는 순서를 보이려고 그린 거라 실제 시간과는 달라요." + RUNN)

o = d.page("twice", E4, "같은 메뉴를 두 번 담으면 한 줄에 두 잔이에요")
c = Code(96, 200, 1300, block(AT, 'test("같은'), "App.test.tsx", "tsx", 26, "my-cafe › src")
o += [c.html(), c.lsp(1, c.find("americano]")), c.lsp(2, c.find("click(americano)"), 2), c.lsp(3, c.find("장바구니 2잔"), 2), lspot_off(4)]
o.append(sides(1430, c.ly(1) - 4, 394, [("첫 번째 담기", "담기가 여러 개라 배열로 받아요.", OR, 1), ("두 번 누르기", "사람이 누르듯 한 번씩이에요.", TEST, 2), ("두 곳 확인", "위쪽 숫자와 아래쪽 줄.", GR, 3)], 26))
y = 200 + c.h + 50
o.append(plate(96, y, 560, 90, "#7B3306", None, 14, fade(3), cell("장바구니 2잔", 34, "#FFFFFF")))
o.append(T(96, y + 104, "Header", 26, SUB, mono=True, attrs=fade(3)))
o.append(plate(720, y, 676, 90, "#FFFFFF", LINE, 14, fade(3), cell("아메리카노 × 2 · 9000원", 34, "#7B3306")))
o.append(T(720, y + 104, "Cart", 26, SUB, mono=True, attrs=fade(3)))
o.append(T(1430, y + 6, "슬래시로 감싼<br>/아메리카노 × 2/는<br>이 글이 들어 있기만<br>하면 찾아요.", 26, INK, 394, attrs=fade(3), weight=400))
o.append(caption(900, "버튼 하나를 눌렀을 때 Header와 Cart가 같이 바뀌는지는 App을 그려야 볼 수 있어요.", 4))
d.save("twice", o, "장바구니의 규칙 하나를 테스트로 옮겼어요. 같은 메뉴를 또 담으면 줄이 늘지 않고 수량이 늘어야 해요. findAllByRole로 담기 버튼들을 기다렸다가 첫 번째를 꺼내요. 대괄호로 꺼내는 것은 배열의 첫 칸을 이름에 담는 문법이에요. 두 번 누르고 두 곳을 봐요. 위쪽의 장바구니 2잔과 아래쪽의 아메리카노 곱하기 2예요. 아래 글은 뒤에 가격이 붙어 있어서, 슬래시로 감싸 그 글이 들어 있기만 하면 찾게 했어요. Cart만 따로 그리면 위쪽 숫자가 같이 바뀌는지는 알 수 없어요.")

o = d.page("search", E4, "찾기와 품절은 '없어야 하는 것'까지 확인해요")
c = Code(96, 200, 1300, block(AT, 'test("이름으로'), "App.test.tsx", "tsx", 25, "이름으로 찾기")
c2 = Code(96, 200 + c.h + 26, 1300, block(AT, 'test("품절'), "App.test.tsx", "tsx", 25, "품절")
o += [c.html(), c2.html(), c.band(1, 3, 3, OR), c.band(2, 5, 6, PUR), c2.band(3, 2, 3, GR)]
o.append(sides(1430, c.ly(2) - 4, 394, [("적기", "type은 글자를 하나씩 쳐요.", OR, 1), ("사라졌나요", "getBy로 찾으면 없는 순간 실패해서, queryBy로 물어요.", PUR, 2)], 26))
o.append(sides(1430, c2.ly(0), 394, [("담기는 두 개", "메뉴 셋 가운데 라떼가 품절이에요.", GR, 3)]))
o.append(caption(936, "녹차가 남았는지만 보면, 아무것도 안 걸러져도 통과해요.", 3))
d.save("search", o, "걸러 주는 기능은 두 가지를 확인해요. 남아야 할 것이 남았는지, 없어져야 할 것이 없어졌는지예요. 녹만 치고 녹차가 있는지만 보면 검색이 고장 나서 전부 나와도 통과해요. 그래서 아메리카노가 없는지도 봐요. 없어야 하는 것은 queryBy로 찾고 not을 붙여요. 아래는 품절 테스트예요. 메뉴는 셋인데 담기 버튼은 둘이어야 해요. toHaveLength는 배열의 길이를 봐요. 가짜 메뉴에 품절을 하나 넣어 둔 덕분에 확인할 수 있어요.")

o = d.page("retry", E4, "서버가 500인 날도 만들어 볼 수 있어요")
c = Code(96, 196, 1180, block(AT, 'test("서버가'), "App.test.tsx", "tsx", 25, "my-cafe › src")
o += [c.html(), c.band(1, 1, 3, ERR), c.band(2, 5, 7, OR), c.band(3, 8, 9, GR)]
o.append(sides(1320, c.ly(0), 504, [("첫 답만 500", "Once가 붙으면 한 번만 이렇게 답해요.", ERR, 1), ("안내와 다시 시도", "글을 확인하고 버튼을 눌러요.", OR, 2), ("이번에는 메뉴", "두 번째부터는 원래 답이에요.", GR, 3)], 24))
y = 196 + c.h + 34
SEQ = [("1번째 fetch", "500", ERR, 1), ("화면", "불러오지 못했어요", ERR, 1), ("다시 시도", "누르기", OR, 2), ("2번째 fetch", "메뉴 3개", GR, 3), ("화면", "녹차", GR, 3)]
for k, (a_, b_, col, od) in enumerate(SEQ):
    x = 96 + k * 354
    o.append(plate(x, y, 312, 140, "#FFFFFF", col, 16, rise(od), cell(a_, 25, SUB) + cell(b_, 32, col), 4))
    if k:
        o.append(arrow(x - 36, y + 70, x - 8, y + 70, SUB, od, 5, 16))
o.append(caption(y + 164, "진짜 서버로는 원할 때 500을 내기 어려워요. 가짜 답이 가장 쓸모 있는 자리예요.", 3))
d.save("retry", o, "14강에서는 서버를 껐다 켜며 다시 시도 버튼을 확인했어요. 가짜 답을 쓰면 껐다 켤 필요가 없어요. mockResolvedValueOnce는 다음 한 번만 이렇게 답하라는 뜻이에요. 첫 번째 fetch는 500을 받고, 화면에 안내와 다시 시도 버튼이 떠요. 버튼만 보면 안내 글이 빠져도 모르니 글도 확인해요. 그 버튼을 누르면 두 번째 fetch가 가고, 이번에는 beforeEach에 적어 둔 원래 답이 와서 녹차가 보여요. 14강의 res.ok 확인을 지우면 이 테스트가 실패해요. 이때 터미널에 빨간 글로 서버 응답 오류 500이 같이 나오는데, 앱의 console.error가 찍은 거라 테스트가 통과했으면 괜찮아요.")

o = d.page("caught", E4, "맨 처음 고장은 이 테스트가 잡아요")
c = Code(96, 200, 1180, block(AT, 'test("조건'), "App.test.tsx", "tsx", 26, "my-cafe › src")
o += [c.html(), c.band(1, 3, 4, OR), c.band(2, 5, 6, GR)]
o.append(sides(1320, c.ly(2) - 2, 504, [("차를 고르면 1개", "먼저 걸러진 것을 확인해요.", OR, 1), ("지우면 3개", "처음 개수로 돌아와야 해요.", GR, 2)], 28))
rows = [("dim", "reset()에서 setCategory(\"전체\"); 줄을 지운 뒤"), ("cmd", "npx vitest run")] + P("m_reset", ("ok", "Cart.test.tsx"), ("err", "App.test.tsx"), ("err", "× 조건"), "", ("err", "Tests"))
t = Term(96, 200 + c.h + 34, 1728, rows, 28, "터미널 · my-cafe", attrs=fade(3), sid="caught")
o += [t.html(), t.box(3, t.find("× 조건"), "조건 지우기를 누르면 처음 목록으로 돌아가요", ERR), t.tag(3, t.find("× 조건"), f"{PG('broke')}쪽의 그 고장이에요", ERR)]
d.save("caught", o, "처음에 아무도 몰랐던 고장으로 돌아왔어요. 차를 골라 1개가 된 것을 먼저 확인하고, 조건 지우기를 눌러 3개로 돌아오는지 봐요. 중간에 1개를 확인하지 않으면 차 버튼이 아예 안 눌려도 통과해 버려요. 이 테스트는 분류만 봐요. 검색어와 품절은 실습에서 같은 모양으로 더해요. setCategory 줄을 지우고 전체를 돌리면 이 테스트만 빨간색이에요. 나머지 여섯 개는 통과라서 어디를 볼지도 바로 알아요. 줄을 되돌리면 다시 일곱 개 모두 초록색이에요." + RUNN)

o = d.page("clean", E4, "치우지 않으면 앞 테스트의 장바구니가 남아요")
c = Code(96, 200, 800, "// setup.ts에서 이 줄을 빼면\nlocalStorage.clear();", "setup.ts", "ts", 28)
o += [c.html(), c.band(1, 1, 1, ERR)]
cut = lambda rs: [(k, v[:100] + ("…" if len(v) > 100 else "")) for k, v in rs]  # noqa: E731
t = Term(96, 200 + c.h + 26, 1728, [("cmd2", "손님 두 명이 차례로 한 잔씩 담는 테스트")] + cut(P("leak", ("ok", "✓ 1번째"), ("err", "× 2번째"), ("err", "Unable to find"), ("dim", "…"), ("warn", "장바구니"), ("warn", "2"), ("out", "잔"))), 26, "터미널 · my-cafe", attrs=fade(1), sid="clean")
o += [t.html(), t.tag(1, t.find("× 2번째"), "1잔이어야 하는데 2잔이에요", ERR)]
o.append(sides(960, 212, 864, [("12강의 저장이 테스트끼리도 이어져요", "앱은 켜질 때 저장된 장바구니를 읽어요. 가짜 화면의 localStorage는 파일 하나가 끝날 때까지 같은 것을 써요.", ERR, 1)]))
yy = 200 + c.h + 26 + t.h + 30
t2 = Term(96, yy, 1728, P("no_cleanup", ("err", "Found multiple elements")), 26, "cleanup();을 빼면", attrs=fade(2), sid="clean")
o += [t2.html()]
d.save("clean", o, "setup.ts에 적은 줄이 왜 필요한지 지워 보면 알아요. localStorage.clear를 지우고 두 손님이 한 잔씩 담는 테스트를 돌렸어요. 첫 손님은 1잔이라 통과해요. 둘째 손님은 자기가 한 잔만 담았는데 2잔이에요. 앞 테스트가 저장한 장바구니를 읽은 거예요. cleanup을 지우면 앞에서 그린 화면이 남아서 녹차가 여러 개 있다는 오류가 나요. 테스트 하나만 돌리면 통과하는데 전부 돌리면 실패할 때는 대개 이런 흔적 때문이에요. 두 손님 테스트는 보여 주려고 잠깐 만든 거예요." + RUNN)

# =====================================================================================================================
E5 = "5. 통과했는데 틀린 경우"
o = d.page("noawait", E5, "await를 빠뜨리면 없는 메뉴를 찾아도 통과해요")
for k, (nm, code, spec, col, od) in enumerate((("no_await", 'const bread = screen.findByRole("heading", { name: "붕어빵" });\nexpect(bread).toBeTruthy();', [("ok", "✓ src"), ("ok", "Tests")], ERR, 1),
                                               ("yes_await", 'const bread = await screen.findByRole("heading", { name: "붕어빵" });\nexpect(bread).toBeTruthy();', [("err", "× 없는"), ("err", "Unable to find role")], GR, 3))):
    y = 196 + k * 366
    c = Code(96, y, 1728, code, "await가 없어요" if k == 0 else "await를 붙였어요", "tsx", 26, attrs=fade(od) if k else "")
    t = Term(96, y + c.h + 4, 1728, P(nm, *spec), 25, "터미널 · my-cafe", attrs=fade(od), sid="noawait")
    o += [c.html(), t.html()]
    if k == 0:
        o += [c.box(2, 1, "bread", ERR), t.tag(2, 1, "붕어빵은 메뉴에 없는데 통과했어요", ERR)]
    else:
        o += [c.box(3, 0, "await", GR)]
o.append(caption(916, "findBy가 돌려준 것은 Promise예요. 비어 있지 않으니 toBeTruthy를 통과해요.", 2))
o.append(why("새 테스트는 일부러 한 번 실패시켜 보면, 이런 가짜 통과를 바로 찾아요", 3))
d.save("noawait", o, "통과했다고 다 맞는 것은 아니에요. 메뉴에 없는 붕어빵을 찾았는데 초록색이에요. await가 없어서 메뉴가 아니라 Promise를 확인했기 때문이에요. 자바스크립트 12강에서 본 아직 안 끝난 약속이에요. 약속은 비어 있는 값이 아니니 toBeTruthy가 참이에요. await를 붙이면 1초를 기다린 뒤 못 찾았다고 실패해요. 뒤에 오래 걸리는 테스트가 있으면 Unhandled Rejection이라는 글로 늦게 나타나기도 해요. 이런 실수는 눈으로 찾기 어려워요. 그래서 테스트를 새로 쓰면 앱을 일부러 고장 내서 빨간색이 되는지 한 번 봐요." + RUNN, part=("p5", "통과했는데 틀린 경우"))

o = d.page("url", E5, "주소를 틀리게 적어도 일곱 개가 모두 통과해요")
c = Code(96, 200, 1060, 'const res = await fetch("/api/menu.json", {', "MenuList.tsx", "tsx", 28, "s가 빠졌어요")
o += [c.html(), c.box(1, 0, '"/api/menu.json"', ERR)]
t = Term(96, 200 + c.h + 20, 1060, [("cmd", "npx vitest run")] + P("m_url", ("ok", "Test Files"), ("ok", "Tests")), 28, "터미널 · my-cafe", attrs=fade(1), sid="url")
o += [t.html()]
o.append(sides(1200, 214, 624, [("가짜는 주소를 안 봐요", "ask는 무엇을 물어도 메뉴 셋을 줘요. 실제로 켜면 404예요.", ERR, 1)], 26))
y = 200 + c.h + 20 + t.h + 40
c2 = Code(96, y, 1060, 'expect(ask.mock.calls[0][0]).toBe("/api/menus.json");', "App.test.tsx", "tsx", 28, "한 줄 더하면", attrs=fade(2))
t2 = Term(96, y + c2.h + 20, 1060, P("url_checked", ("ok", "Expected:"), ("err", "Received:")), 28, "터미널 · my-cafe", attrs=fade(2), sid="url")
o += [c2.html(), t2.html(), c2.box(2, 0, "ask.mock.calls[0][0]", PUR)]
o.append(sides(1200, y + 14, 624, [("첫 번째 부름의 첫 칸", "ask가 적어 둔 기록에서 주소를 꺼내 확인해요.", PUR, 2), ("그래도 남는 빈틈", "서버가 주소나 답 모양을 바꾸면 이 테스트는 몰라요. 함께 켜 보는 E2E가 필요해요.", OR, 3)], 26))
d.save("url", o, "메뉴를 받는 주소에서 s를 빠뜨렸어요. 진짜로 켜면 404가 나와서 메뉴가 안 떠요. 그런데 테스트 일곱 개는 모두 통과해요. 우리가 만든 가짜 fetch는 주소를 보지 않고 늘 메뉴 셋을 주거든요. 가짜는 내가 적은 대로만 답해요. 주소가 걱정되면 ask의 기록을 꺼내 확인할 수 있어요. mock.calls의 첫 0은 첫 번째 부름, 다음 0은 첫 번째 칸이에요. 이렇게 해도 서버 쪽에서 주소를 바꾸면 알 수 없어요. 그건 화면과 서버를 함께 켜 보는 테스트의 몫이고, Next.js 21강에서 배워요." + RUNN)

o = d.page("hidden", E5, "버튼이 화면에서 사라져도 통과해요")
c = Code(96, 200, 1060, 'className="hidden mt-4 rounded-full bg-green-700 …"', "MenuCard.tsx", "tsx", 28, "담기 버튼")
t = Term(96, 200 + c.h + 20, 1060, [("cmd", "npx vitest run")] + P("m_hidden", ("ok", "Test Files"), ("ok", "Tests")), 28, "터미널 · my-cafe", attrs=fade(1), sid="hidden")
o += [c.html(), c.box(1, 0, "hidden", ERR), t.html()]
yy = 200 + c.h + 20 + t.h + 50
o.append(T(96, yy, "손님의 브라우저", 32, ERR, attrs=fade(2)))
o.append(T(600, yy, "Tailwind가 만든 display: none을 읽고 버튼을 숨겨요", 30, INK, attrs=fade(2), weight=400))
o.append(T(96, yy + 76, "가짜 화면 jsdom", 32, PUR, attrs=fade(2)))
o.append(T(600, yy + 76, "CSS 파일을 안 읽어서 hidden이라는 글자만 봐요", 30, INK, attrs=fade(2), weight=400))
s_, h_ = shot(HERE, "hidden_btn", 1250, 200, 574, (150, 975, 970, 1410), rise(1))
o += [s_, T(1250, 200 + h_ + 20, "담기 버튼이 없는 화면", 28, ERR, attrs=fade(1))]
o.append(caption(890, "모양과 자리는 단위 테스트가 못 봐요. 진짜 브라우저로 눌러 보는 E2E가 봐요.", 3))
d.save("hidden", o, "담기 버튼에 hidden 클래스를 붙였어요. 손님 화면에는 버튼이 없어서 주문할 수 없어요. 그런데 테스트는 모두 통과해요. Tailwind는 hidden이라는 이름을 보고 CSS를 만들고, 브라우저가 그 CSS를 읽어서 버튼을 숨겨요. jsdom은 이 CSS를 읽지 않아요. 버튼 태그가 있으니 눌러 버려요. 글자가 상자 밖으로 나가거나 버튼이 다른 것에 가려진 것도 마찬가지로 몰라요. 이런 것은 진짜 브라우저를 여는 테스트로 봐요." + RUNN)

# =====================================================================================================================
E6 = "6. 실제 상황"
o = d.page("faults", E6, "고장 여섯 개를 냈더니 넷은 잡고 둘은 놓쳤어요")
F6 = [("두 번 담아도 수량이 그대로", "m_qty", "같은 메뉴를 두 번 담으면…"), ("조건 지우기가 분류를 안 지움", "m_reset", "조건 지우기를 누르면…"), ("합계에 수량을 안 곱함", "m_total", "합계는 가격과 수량을…"),
      ("500 답을 확인하지 않음", "m_resok", "서버가 500이면…"), ("메뉴 주소를 틀리게 적음", "m_url", None), ("담기 버튼을 CSS로 숨김", "m_hidden", None)]
o.append(T(96, 204, "일부러 낸 고장", 28, SUB) + T(760, 204, "7개 가운데", 28, SUB) + T(1090, 204, "실패로 알려 준 테스트", 28, SUB))
for k, (h, nm, who) in enumerate(F6):
    y = 256 + k * 98
    m = re.search(r"Tests\s+(?:(\d) failed \| )?(\d) passed", read_out(HERE, nm))
    nf = int(m[1] or 0)
    assert (nf == 1) == bool(who), nm
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:0;border-top:2px solid {LINE}"></div>')
    o.append(T(96, y + 24, h, 34, INK))
    for j in range(7):
        o.append(plate(760 + j * 38, y + 32, 28, 28, ERR if j < nf else OK, None, 6, fade(1 if who else 2)))
    o.append(T(1090, y + 24, who or "없어요. 모두 통과했어요", 32, ERR if who else GRAY, attrs=fade(1 if who else 2)))
o.append(caption(890, "못 잡은 둘은 서버와 브라우저가 있어야 보여요. 다음에 배울 E2E로 이어져요.", 2))
d.save("faults", o, "우리 테스트가 얼마나 쓸모 있는지 직접 재 봤어요. 앱에 고장을 하나씩 내고 일곱 개를 다시 돌렸어요. 빨간 칸이 실패한 테스트예요. 계산, 조건, 실패 화면의 고장 네 개는 바로 잡았고, 어느 테스트가 실패했는지만 봐도 자리를 알 수 있었어요. 주소와 CSS 고장 두 개는 놓쳤어요. 앞에서 본 대로 진짜 서버와 진짜 브라우저가 있어야 보이는 고장이에요. 실습에서 여러분도 하나씩 내 보고, 끝나면 꼭 되돌려요." + RUNN, part=("p6", "실제 상황"))

o = d.page("what", E6, "틀리면 손님이 손해 보는 것부터 적어요")
L6 = [("먼저 적어요", OK, [("계산", "합계, 개수, 할인"), ("조건", "품절, 찾기, 지우기"), ("실패했을 때", "500, 빈 목록, 다시 시도"), ("고친 적 있는 고장", "다시 안 생기게 하나 남겨요")]),
      ("안 적어도 돼요", GRAY, [("색과 여백", "눈으로 봐요"), ("늘 같은 글", "가게 주소, 영업 시간"), ("남이 만든 도구", "React와 Tailwind는 거기서 확인해요"), ("속에 숨은 state 값", "화면에 나온 결과만 봐요")])]
for k, (h, col, items) in enumerate(L6):
    x = 96 + k * 894
    o.append(T(x, 206, h, 40, col, attrs=fade(1 + k)))
    for j, (a_, b_) in enumerate(items):
        y = 284 + j * 138
        o.append(f'<div{rise(1 + k)}{DELAY(j * 60)} style="position:absolute;left:{x}px;top:{y}px;width:834px;height:118px;border-top:3px solid {col if k == 0 else LINE}">'
                 + p(f"margin-top:16px;font-size:34px;font-weight:700;line-height:1.35;color:{INK if k == 0 else SUB}", a_) + p(f"font-size:28px;line-height:1.4;color:{SUB}", b_) + '</div>')
o.append(caption(890, "고장을 고칠 때는 그 고장으로 실패하는 테스트를 먼저 적고, 그다음에 고쳐요.", 3))
d.save("what", o, "모든 것을 테스트할 수는 없어요. 틀렸을 때 손님이 돈을 더 내거나 주문을 못 하는 것부터 적어요. 계산과 조건이 여기 들어가요. 서버가 실패했을 때의 화면도 평소에 안 보게 되니 적어 두면 좋아요. 오른쪽은 안 적어도 되는 것이에요. 색은 자주 바뀌고 눈으로 보는 편이 빨라요. React가 다시 그려 주는지는 React를 만든 사람들이 확인해요. 고장을 고칠 때는 순서를 바꿔 봐요. 먼저 그 고장으로 빨간색이 되는 테스트를 쓰고 고치면, 고쳐졌다는 것을 초록색으로 확인해요.")

o = d.page("watch", E6, "npm test를 켜 두면 저장할 때마다 알려 줘요")
WATCH = out_lines(HERE, "watch")
rows = [("cmd", "npm test")] + [("ok" if "PASS" in l or "✓" in l else "err" if "×" in l or "❯" in l else "warn" if "RERUN" in l else "dim" if "press" in l else "out", l.rstrip()) for l in WATCH]
t = Term(96, 200, 1240, rows, 28, "터미널 · my-cafe", sid="watch")
o += [t.html(), t.lsp(1, t.find("Waiting"), 2), t.lsp(2, t.find("RERUN")), t.lsp(3, t.find("Cart.test.tsx"), 2), lspot_off(4)]
o.append(sides(1380, t.ly(t.find("Waiting")) - 6, 444, [("기다리는 중", "끄려면 q를 눌러요.", OK, 1), ("저장하자마자", "Cart.tsx를 저장한 순간이에요.", OR, 2), ("바로 빨간 줄", "방금 고친 곳이 원인이에요.", ERR, 3)], 30))
o.append(caption(200 + t.h + 40, "npm run dev와 npm test를 터미널 두 개에 켜 두고, 커밋 전에는 npx vitest run으로 한 번 더 돌려요.", 4))
o.append(why("한참 뒤에 돌리면 그사이 고친 것 가운데 무엇이 원인인지 찾아야 해요", 4))
d.save("watch", o, "평소에는 이렇게 써요. 터미널 하나에는 npm run dev, 다른 하나에는 npm test를 켜 둬요. npm test는 끝나지 않고 기다려요. 파일을 저장하면 그 파일과 이어진 테스트만 다시 돌아요. 화면은 Cart.tsx에서 수량 곱하기를 지우고 저장한 순간이에요. 저장하자마자 빨간 줄이 떠서, 방금 고친 줄이 원인이라는 것을 바로 알아요. 끌 때는 q를 눌러요. 커밋하기 전에는 vitest run으로 전부 한 번 돌려요. 터미널에 적힌 걸린 시간은 컴퓨터마다 달라요.")

# =====================================================================================================================
d.trouble([
    [e("ReferenceError: document is not defined"), "가짜 화면이 안 켜졌어요", code_('environment: "jsdom"') + "을 " + code_("test") + " 칸에 적어요"],
    [e("Invalid Chai property: toBeInTheDocument"), "setup.ts를 안 읽었어요", code_("setupFiles") + " 줄과 파일 자리를 봐요"],
    [e("Unable to find … role \"heading\""), "아직 안 떴거나 이름이 달라요", "늦게 뜨는 것은 " + code_("await findBy") + ", 아니면 출력의 화면에서 글자를 봐요"],
    [e("Found multiple elements …"), "여러 개이거나 앞 화면이 남았어요", code_("getAllBy") + "로 받거나 " + code_("cleanup()") + "을 확인해요"],
    [e("Failed to parse URL from /api/…"), "fetch를 가짜로 안 바꿨어요", code_("beforeEach") + "에 " + code_('vi.stubGlobal("fetch", ask)') + "를 둬요"],
    ["하나만 돌리면 통과, 전부 돌리면 실패", "앞 테스트의 흔적이에요", "localStorage를 " + code_("afterEach") + "에서 비워요"],
    ["앱을 고장 내도 통과", "await가 빠졌거나 가짜 답만 봤어요", "먼저 빨간색이 되는지 확인해요"],
], "막혔을 때 보는 표예요. 메시지의 앞부분만 견줘 보면 돼요. 위의 둘은 설정, 가운데 셋은 찾기와 가짜 답, 아래 둘은 테스트끼리 섞이거나 가짜로 통과한 경우예요. Unable to find가 나오면 출력에 붙은 화면 내용을 먼저 읽어요. 거기에 지금 있는 글자가 다 있어요.", rowh=92)

d.recap([
    ("컴포넌트 하나를 볼 때", "render", "render(<Cart items={items} … />)", TEST),
    ("버튼이나 제목을 찾을 때", "getByRole", 'screen.getByRole("button", { name: "비우기" })', TEST),
    ("없어야 할 때", "queryByRole", "expect(…).not.toBeInTheDocument()", PUR),
    ("서버 답을 기다릴 때", "findByRole", "await screen.findByRole(…)", GR),
    ("손님처럼 누르고 적을 때", "userEvent", 'await userEvent.type(칸, "녹")', OR),
    ("서버 답을 정할 때", "vi.stubGlobal", 'vi.stubGlobal("fetch", ask)', PUR),
    ("부모에게 알린 것을 볼 때", "vi.fn", "expect(onRemove).toHaveBeenCalledWith(3)", PUR),
], "Next.js로 가요. 오늘 놓친 것 같은 고장은 Next.js 21강에서 진짜 브라우저를 열어 잡아요.", "오늘 배운 것을 언제 쓰는지 모았어요. 찾을 때는 getByRole부터 떠올리고, 없어야 하면 queryBy, 늦게 뜨면 findBy로 바꿔요. 서버가 필요하면 fetch를 가짜로 바꾸고, 부모에게 알려 주는 일은 vi.fn으로 기록해요. 다음 과목은 Next.js예요. 오늘 못 잡은 주소와 CSS 같은 고장은 Next.js 21강에서 Playwright로 잡아요.")

d.cheatsheet("화면 단위 테스트 한 장 요약", ("명령과 파일", TEST, [
    ("npm test", "켜 두고 저장할 때마다 돌려요. 끄기는 q"), ("npx vitest run", "전부 한 번 돌리고 끝나요"), ("npx vitest run 파일", "그 파일만 돌려요"), ("Cart.test.tsx", "테스트할 파일 옆에 둬요"),
    ("vite.config.ts", "test 칸에 environment와 setupFiles"), ("src/setup.ts", "테스트마다 화면, 저장, 가짜를 치워요")]),
    ("테스트 안에서", GR, [
        ('test("이름", …)', "실패하면 이 이름이 나와요"), ("render(<App />)", "가짜 화면에 그려요"), ("await userEvent.click", "사람처럼 눌러요"), ("toBeInTheDocument()", "화면에 있어야 해요"),
        ("toHaveLength(2)", "개수를 봐요"), ("mockResolvedValueOnce", "다음 한 번만 다르게 답해요")]),
    "한 장으로 모았어요. 왼쪽은 터미널과 파일, 오른쪽은 테스트 안에서 쓰는 말이에요. 새 테스트를 쓸 때는 오른쪽 위에서부터 이름, 그리기, 누르기, 확인하기 순서로 적으면 돼요. 다 썼으면 앱을 일부러 고장 내서 빨간색이 되는지 보고 되돌려요.", kw=(330, 370))

pg = d.finish(ORDER, [("Search", ERR, "눈으로만 확인하면", "broke", "big"), ("Code", BL, "첫 테스트", "install", "conf_err"), ("Activity", OR, "손님처럼 찾고 누르기", "roles", "classname"),
                      ("Cloud", PUR, "서버 없이 App 전체 보기", "noserver", "clean"), ("Warning", RED, "통과했는데 틀린 경우", "noawait", "hidden"), ("Star", GR, "실제 상황", "faults", "watch")],
              "오늘의 순서예요. 1파트에서 손으로 확인하기 어려운 까닭을 보고, 2파트에서 도구를 깔고 첫 테스트를 써요. 3파트는 화면에서 찾고 누르는 법이에요. 4파트에서 서버 없이 앱 전체를 그려 테스트 다섯 개를 더해요. 5파트는 통과했는데 사실은 틀린 경우이고, 6파트에서 고장 여섯 개를 내 보며 우리 테스트를 시험해요.")
if "-p" in sys.argv:
    print({k: v for k, v in pg.items()})
