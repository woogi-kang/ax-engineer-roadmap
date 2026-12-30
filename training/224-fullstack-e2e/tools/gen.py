"""Generates every slide of the deck "화면과 API를 함께 보기" (FastAPI 25강) and slides/deck.json.

Story: eight screen tests and sixty-six API tests pass, and no customer can order. Part 1: each side tested against a made-up other side. Part 2: one command
that starts both servers on a database of its own. Part 3: the test first, then the login it asks for. Part 4: a customer and the packing in two browsers.
Part 5: what the made-up answer hid. Part 6: an order that is answered and never saved, where to look first, and which test tells which fault.

Real output: tools/demo.py (tools/out/res.json) and tools/shots.js (tools/out/*.png). Code is read from start/, project/ and the lesson steps.
Roles: screen blue, API green, database brown, test code orange, failure red.
Usage: python3 tools/gen.py slides
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "222-react-testing", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import base  # noqa: E402  (the TypeScript colors and shot)
from apideck import *  # noqa: E402,F403
from shoplab import step_file  # noqa: E402

use(__file__)
d = Deck(sys.argv[1], "화면과 API를 함께 보기", subject="FastAPI", n=25, created="2026-12-30T14:00:00Z")
P1, P2, P3 = "1. 따로는 모두 통과하는데", "2. 서버 둘을 켜고 한 번에", "3. 테스트가 시키는 대로 로그인 붙이기"
P4, P5, P6 = "4. 고객과 출고를 함께 열기", "5. 가짜 답이 가린 것", "6. 어디가 고장인지 찾기"
UI, API, TEST = CLI, SRV, OR
RUN = " 출력은 Playwright 1.66.1, Vitest 5.1.2, FastAPI 0.168.3, PostgreSQL 18로 Linux에서 실제로 돌린 결과예요."
CUT = " 서버 기록의 시각과 번호, 겹치는 줄은 줄였어요."
SPEC, CONF = CODE["end/e2e/order.spec.ts"], CODE["end/playwright.config.ts"]
G = FACTS["grid"]


def ts(x, y, w, code, title, fs=27, path="my-shop", **k):
    return C(x, y, w, code, title, fs, lang="tsx" if title.endswith("x") else "ts", path=path, **k)


def shot(*a, **k):
    return base.shot(HERE, *a, **k)


def lines(scene, *want):
    """Rows of a run: (kind, needle) takes the first line after the last one taken that holds needle; "…" is a cut."""
    ls, o, at = out(scene).split("\n"), [("cmd", SC[scene][0]["cmd"])], 0
    for k, n in want:
        if n == "…":
            o.append(("dim", "…"))
            continue
        i = next(i for i in range(at, len(ls)) if n in ls[i])
        l = re.sub(r"^\[WebServer\] \S+ \S+ INFO \w+ [\d.]+ ", "[WebServer] INFO … ", ls[i])
        l = re.sub(r"^\[WebServer\] \S+ \S+ (WARNING .+?): <.*", r"[WebServer] \1: …", l)
        o.append((k, re.sub(r" ─{3,}$", "", l)))
        at = i + 1
    return o


def block_of(start, end="});", text=SPEC):
    ls = text.split("\n")
    i = next(k for k, l in enumerate(ls) if start in l)
    return "\n".join(ls[i:next(k for k in range(i, len(ls)) if ls[k] == end) + 1])


def took(scene):
    return float(re.search(r"passed \(([\d.]+)s\)", out(scene))[1])


UNIT_S = float(re.search(r"Duration\s+([\d.]+)(m?s)", out("unit"))[1]) / (1000 if "ms" in re.search(r"Duration\s+[\d.]+(m?s)", out("unit"))[1] else 1)
API_S, E2E_S = nums("api", unit="s")[-1], took("all")

# ---------------------------------------------------------------- cover
art = []
for k, (t, s_, ok) in enumerate((("화면 테스트", "8개 통과", 1), ("API 테스트", "66개 통과", 1), ("둘을 함께 켜면", "주문이 안 돼요", 0))):
    c_ = lt(SRV) if ok else lt(RED)
    art.append(f'<div{rise(1 + (k > 1))}{DELAY(k * 90) if k < 2 else ""} style="position:absolute;left:1040px;top:{290 + k * 170}px;width:660px;height:134px;box-sizing:border-box;border-radius:16px;background:#2A3342;border:3px solid {"#475164" if ok else c_};display:flex;align-items:center;justify-content:space-between;padding:0 36px">'
               + p("font-size:36px;font-weight:700;color:#F6F5F1", t) + p(f"font-size:32px;font-weight:700;color:{c_}", s_) + "</div>")
d.cover(["화면과 API를", "함께 보기"], ["화면, 서버, 데이터베이스를 모두 켜고", "고객처럼 주문해 봐요"], art,
        "화면 테스트도 통과하고 API 테스트도 통과하는데, 막상 둘을 함께 켜면 주문이 안 돼요. 오늘은 이런 고장을 잡는 테스트를 만들어요. 명령 한 줄로 화면과 서버를 모두 켜고, 진짜 브라우저가 고객처럼 로그인하고 주문해요. 출고 화면에 주문이 뜨는 것까지 봐요. React 15강의 화면 테스트와 Next.js 21강의 Playwright를 여기에 이어 써요. 안 들었어도 필요한 만큼 다시 설명해요. 23강 끝의 ~/shop-api와 9강 끝의 ~/my-shop에서 시작해요.")

# ================================================================ part 1
o = d.page("allgreen", P1, "화면도 통과, 서버도 통과예요")
t1 = T(96, 200, 1728, lines("unit", ("ok", "✓ src/components/Cart"), ("ok", "✓ src/App.test"), ("ok", "Tests  8 passed")), 30, "~/my-shop", lh=1.6)
yy = t1.top + t1.h + 40
t2 = T(96, yy, 1728, [("cmd", "uv run pytest -q"), ("ok", out("api").split("\n")[-1])], 30, "~/shop-api", lh=1.6)
o += [t1.html(), t2.html(), t1.box(1, None, "8 passed", SRV), t2.box(1, None, "66 passed", SRV)]
yy = t2.top + t2.h + 60
o.append(note_box(96, yy, 830, "화면 테스트에는 " + b("“주문하면 주문 번호가 나와요”", UI) + "도 있어요.", UI, 2, 36))
o.append(note_box(990, yy, 834, "API 테스트에는 " + b("로그인, 주문, 품절", API) + "이 다 있어요.", API, 2, 36))
o.append(caption(yy + 180, "그럼 이제 고객이 주문할 수 있을까요?", 3, size=42))
d.save("allgreen", o, "두 폴더에서 테스트를 돌렸어요. 화면 쪽은 React 15강에서 쓴 테스트를 9강의 주문 버튼에 맞춰 고치고, 주문 번호가 나오는지 보는 테스트를 하나 더해서 여덟 개예요. 서버 쪽은 12강부터 써 온 예순여섯 개예요. 둘 다 초록이에요. 주문에 관한 테스트도 양쪽에 다 있어요. 이만하면 배포해도 될 것 같지요? 시작 파일을 받은 다음의 화면이에요. 받는 법은 7쪽에 있어요." + RUN, part=("p1", "따로는 모두 통과하는데"))

o = d.page("refused", P1, "함께 켜면 아무도 주문을 못 해요")
s_, h_ = shot("refused", 96, 200, 760, url="localhost:5173")
o.append(s_)
o.append(say(96, 200 + h_ + 26, "고객에게는 이 영어 한 줄만 보여요", RED, 32, order=1))
t1 = T(910, 200, 914, [("cmd", "uv run fastapi run"), ("dim", "…"), ("err", "POST /orders 401 " + re.search(r"401 (\d+ms)", " ".join(SC["together"][0]["server"]))[1])], 30, "서버 기록", lh=1.7)
o += [t1.html(), t1.box(1, 2, "401", RED)]
yy = t1.top + t1.h + 50
o.append(note_box(910, yy, 914, "13강부터 주문은 " + b("로그인한 사람만", API) + " 할 수 있어요.", API, 2, 36))
o.append(note_box(910, yy + 130, 914, "그런데 화면에는 " + b("로그인하는 곳이 없어요", RED) + ". 9강에서 만든 그대로예요.", RED, 2, 36))
o.append(caption(880, "테스트 74개가 모두 통과했는데 쇼핑몰이 멈췄어요", 3, size=42))
d.save("refused", o, "shop-api와 my-shop를 둘 다 켜고 스프링노트의 주문 버튼을 눌렀어요. Not authenticated라는 영어가 떠요. 서버 기록에는 401이 찍혔어요. 13강에서 주문에 로그인을 붙였는데 화면은 9강 모양 그대로라서, 토큰 없이 주문을 보내요. 서버는 맞게 거절했고 화면도 받은 글을 그대로 보여 줬어요. 어느 쪽도 잘못은 없어요. 둘을 잇는 코드가 빠진 거예요. 화면은 실제로 켜고 찍은 거예요. 서버 기록은 시각과 요청 번호를 빼고 적었어요.")

o = d.page("faked", P1, "양쪽 다 상대를 가짜로 두고 봤어요")
FAKE = CODE["start/src/App.test.tsx"]
c1 = ts(96, 200, 844, "\n".join(l for l in block_of("beforeEach(", text=FAKE).split("\n")), "App.test.tsx", 27, "my-shop › src")
CONFT, TORD = step_file("s217", "conftest.py"), step_file("s217", "test_orders.py")
CUSTOMER = "@pytest.fixture\n" + part_of(CONFT, "def customer(")
USE = next(l for l in TORD.split("\n") if "headers=customer" in l and "post(" in l).strip()
USE = re.sub(r"\((\"/orders\"), (json=.*?\}), (headers=customer)\)", r"(\n    \1,\n    \2,\n    \3,\n)", USE)
c2 = C(980, 200, 844, CUSTOMER + "\n\n# test_orders.py\n" + USE, "conftest.py", 27)
o += [c1.html(), c2.html(), c1.box(1, None, "Response.json(saved, { status: 201 })", RED), c2.box(2, None, "headers=customer", RED)]
yy = max(c1.top + c1.h, c2.top + c2.h) + 44
o.append(note_box(96, yy, 844, "화면 테스트에서는 " + b("서버가 늘 받아 줘요", UI) + ". 토큰이 있는지 묻지 않아요.", UI, 1, 35))
o.append(note_box(980, yy, 844, "API 테스트에서는 " + b("고객이 늘 토큰을 들고 와요", API) + ". 진짜 화면이 그러는지는 몰라요.", API, 2, 35))
o.append(caption(yy + 190, "가짜로 둔 상대가 진짜와 다르면, 둘 다 통과해도 함께 켜면 고장 나요", 3, size=40))
d.save("faked", o, "왜 못 잡았는지 테스트 코드를 봐요. 왼쪽은 화면 테스트예요. fetch를 가짜로 바꿔서 상품이 아니면 무엇을 보내도 201을 줘요. 토큰을 안 보내도 받아 줘요. 오른쪽은 API 테스트예요. customer는 가입하고 로그인까지 마친 고객의 헤더예요. 주문을 보낼 때 그 헤더를 테스트가 직접 넣어요. 그래서 API 테스트의 고객은 처음부터 로그인한 고객이에요. 틀린 테스트는 아니에요. 자기 쪽만 빠르게 보려고 상대를 가짜로 둔 거예요. 대신 가짜가 진짜와 같은지는 따로 확인해야 해요.")

o = d.page("path", P1, "주문 하나가 지나는 칸을 전부 켜 봐요")
ST = [("브라우저", "버튼, 로그인", UI), ("Vite", "/api를 떼요", UI), ("FastAPI", "토큰, 품절", API), ("PostgreSQL", "저장", DB)]
for k, (h1, t_, c_) in enumerate(ST):
    x = 96 + k * 444
    o.append(f'<div style="position:absolute;left:{x}px;top:216px;width:396px;height:180px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">' + p(f"font-size:38px;font-weight:900;color:{c_}", h1) + p(f"font-size:28px;color:{SUB}", t_) + "</div>")
    if k:
        o.append(arrow(x - 44, 306, x - 6, 306, SUB, None, 5, 16))
for k, (n_, a, z, c_, od) in enumerate((("화면 테스트 8개", 96, 396, UI, 1), ("API 테스트 66개", 984, 1728 + 96 - 984, API, 2), ("E2E 테스트", 96, 1728, OR, 3))):
    o.append(block(a, 460 + k * 116, z, 86, n_, c_, od, 34))
o.append(say(540, 482, "서버의 답은 우리가 적어 줘요", INK, 30, order=1)); o.append(say(96, 598, "고객은 테스트가 대신해요", INK, 30, 860, 2, align="right"))
o.append(note_box(96, 850, 1728, "끝에서 끝까지 지나가는 테스트를 " + b("E2E", OR) + "(End to End) 테스트라고 해요. 여기서는 " + b("아무것도 가짜로 두지 않아요", OR) + ".", OR, 4, 37))
d.save("path", o, "주문 버튼을 누르면 요청이 네 칸을 지나가요. 브라우저가 Vite 개발 서버로 보내고, Vite가 /api를 떼어 FastAPI로 넘기고, FastAPI가 데이터베이스에 적어요. 화면 테스트는 첫 칸만 봐요. 그것도 진짜 브라우저가 아니라 jsdom이라는 흉내 낸 브라우저에서요. API 테스트는 뒤의 두 칸을 봐요. 칸과 칸이 서로 맞는지는 아무도 안 봤어요. 오늘 만드는 E2E 테스트는 네 칸을 모두 진짜로 켜고 지나가요. Next.js 21강에서는 파일에 주문을 적는 앱으로 해 봤고, 오늘은 데이터베이스가 있는 서버를 함께 켜요. Redis도 진짜를 써요.")

# ================================================================ part 2
o = d.page("files", P2, "시작 파일을 받고 Playwright를 깔아요")
t1 = T(96, 200, 1100, [("cmd", "cd ~/my-shop"), ("cmd", "npm install -D vitest jsdom @testing-library/react \\"), ("out", "    @testing-library/user-event @testing-library/jest-dom \\"), ("out", "    @playwright/test"), ("cmd", "npx playwright install chromium")], 28, lh=1.55)
o.append(t1.html()); o.append(t1.under(1, 4, "chromium", OR))
o.append(note_box(1250, 230, 574, "마지막 줄은 테스트가 열 " + b("브라우저", OR) + "를 받아요. 처음 한 번이면 돼요.", OR, 1, 34))
o.append(table(96, 540, 1728, [("시작 파일", 760), ("무엇", 968)],
               [["my-shop/src", "9강 끝의 화면과, 주문 버튼에 맞춘 테스트 8개"], ["my-shop/src/components/LoginBox.tsx", "로그인하는 칸. 3파트에서 붙여요"], ["my-shop/src/token.ts", "받은 토큰을 들고 있는 곳. 3파트에서 써요"], ["shop-api/e2e_reset.py", "테스트용 데이터베이스를 처음 모양으로 되돌려요"]],
               30, 88, attrs=STAGGER(2, 80), mono_cols=(0,), colors={(0, 0): UI, (1, 0): UI, (2, 0): UI, (3, 0): API}))
d.save("files", o, "두 폴더가 나란히 있어야 해요. 홈 아래에 my-shop와 shop-api예요. 시작 파일을 풀면 두 폴더에 파일이 들어가요. 화면 쪽은 9강 끝 모양과 같은데, React 15강의 테스트가 함께 들어 있어요. 9강에서 담기 버튼이 주문 버튼으로 바뀌었으니 테스트의 글자도 거기에 맞췄어요. LoginBox와 token은 미리 넣어 두었지만 아직 아무 데서도 부르지 않아요. 가운데 명령은 React 15강의 화면 테스트 도구와 Playwright를 함께 깔아요. 이미 깐 것은 그대로 둬요. Playwright는 코드로 브라우저를 여는 도구예요. Next.js 21강에서 브라우저를 이미 받았어도 이 폴더에 맞는 판이 필요할 수 있으니 한 번 더 쳐요.", part=("p2", "서버 둘을 켜고 한 번에"))

o = d.page("twoservers", P2, "설정 파일에 서버 두 대를 적어요")
WS = CONF[CONF.index("export default"):].rstrip()
c1 = ts(96, 190, 1000, WS, "playwright.config.ts", 27, lh=1.43)
o.append(c1.html())
sp, last_ = lspots(c1, [("uv run e2e_reset.py", 3, API), ('npm run dev', 2, UI), ("workers: 1", 1, OR)])
o += sp
o.append(note_box(1150, 230, 674, b("shop-api", API) + "를 켜요. 켜기 전에 표를 새로 만들어요. " + m("/health", API) + "가 답하면 준비된 거예요.", API, 1, 34))
o.append(note_box(1150, 480, 674, b("my-shop", UI) + "를 켜요. 테스트는 이 주소로 들어가요.", UI, 2, 34))
o.append(note_box(1150, 660, 674, "테스트를 " + b("한 번에 하나씩", OR) + " 돌려요. 데이터베이스 하나를 함께 쓰거든요.", OR, 3, 34))
o.append(caption(850, "다 돌면 두 서버를 알아서 꺼요.<br>터미널은 하나면 돼요", last_, size=40, x=1150, w=674))
d.save("twoservers", o, "playwright.config.ts의 아래쪽이에요. webServer에 서버 두 대를 적었어요. cwd는 명령을 칠 폴더예요. 옆 폴더의 shop-api로 가서, 표를 새로 만들고 서버를 켜요. 준비가 됐는지는 19강에서 만든 /health로 봐요. 이 주소는 데이터베이스까지 닿아야 200을 줘요. 화면은 평소처럼 npm run dev로 켜요. 9강의 proxy 설정이 개발 서버에 있으니까요. workers가 1이면 테스트를 하나씩 차례로 돌려요. 나란히 돌리면 한 테스트가 표를 비우는 동안 다른 테스트가 주문을 넣어요.")

o = d.page("threedb", P2, "데이터베이스를 하나 더 만들어요")
for k, (n_, s1, s2, c_) in enumerate((("shop_demo", "내가 연습하는 곳", "넣어 둔 주문이 남아 있어요", CLI), ("shop_test", "API 테스트", "끝나면 되돌려서 늘 처음 그대로예요", SRV), ("shop_e2e", "오늘의 테스트", "테스트마다 표를 새로 만들어요", OR))):
    x = 96 + k * 594
    o.append(cyl(x + 60, 200, 420, 190, n_, c_, s1, fs=36, attrs=rise(1) if k == 2 else ""))
    o.append(say(x, 410, s2, INK, 30, 540, 1 if k == 2 else None, align="center"))
t1 = T(96, 490, 1728, [("cmd", SC["createdb"][0]["cmd"])], 30, lh=1.7)
HEADC = CONF[CONF.index("process.loadEnvFile"):CONF.index("\n\nexport")]
c1 = ts(96, 640, 1728, HEADC, "playwright.config.ts 위쪽", 29, lh=1.6)
o += [t1.html(), c1.html(), c1.box(2, 0, '"../shop-api/.env"', API), c1.box(3, None, '"shop_demo", "shop_e2e"', OR), c1.box(3, None, "6379/2", OR)]
o.append(caption(c1.top + c1.h + 30, "비밀번호는 .env에서 읽어요. 설정 파일에는 적지 않아요", 4, size=38))
d.save("threedb", o, "테스트가 내 연습용 주문을 지우면 곤란해요. API 테스트는 shop_test에 쓰고 끝나면 ROLLBACK으로 되돌렸어요. E2E는 그렇게 못 해요. 진짜 서버가 진짜로 저장해야 출고 화면에서도 보이니까요. 그래서 마음껏 지워도 되는 데이터베이스를 하나 더 만들어요. 설정 파일 위쪽 세 줄은 shop-api의 .env를 읽고, 접속 주소에서 데이터베이스 이름만 바꾸고, Redis도 2번 칸을 써요. 여기서 바꾼 환경 변수가 켜지는 서버에 그대로 전해져요. 11강에서 본 것처럼 환경 변수가 .env보다 먼저예요.")

o = d.page("resetpy", P2, "테스트마다 표를 처음 모양으로 되돌려요")
RS = CODE["s224/e2e_reset.py"]
c1 = C(96, 190, 1728, RS[RS.index("FILES"):].rstrip(), "e2e_reset.py", 27, lh=1.42)
o.append(c1.html())
sp, last_ = lspots(c1, [('if "dbname=shop_e2e"', 2, RED), ('conn.execute("DROP TABLE', 4, DB), ('sql = "INSERT', 3, UI), ("flushdb", 1, PUR)])
o += sp
o.append(caption(c1.top + c1.h + 24, "이름이 shop_e2e가 아니면 아무것도 지우지 않아요", last_, size=38))
d.save("resetpy", o, "받은 파일을 읽어 봐요. 가운데의 if가 안전장치예요. 데이터베이스 이름이 shop_e2e이고 Redis가 2번 칸일 때만 지워요. 그다음 사진 표를 지우고 SQL 파일 네 개를 차례로 넣어요. 사진 표가 상품 표를 가리키고 있어서 먼저 지워야 해요. 고객 haneul과 관리자 boss도 미리 넣어요. 비밀번호는 13강처럼 해시로 바꿔서 넣어요. 마지막 줄은 Redis의 2번 칸을 비워요. 17강에서 상품 목록을 60초 동안 기억하게 했으니, 안 비우면 앞 테스트의 상품이 나올 수 있어요.")

o = d.page("guard", P2, "잘못 쳐도 연습용 표는 안 지워져요")
t1 = T(96, 200, 1728, rows("guard", kind="ok"), 32, "~/shop-api", lh=1.7)
t2 = T(96, 440, 1728, [("cmd", "npx playwright test"), ("err", out("busy"))], 28, "~/my-shop · 서버를 켜 둔 채로 돌리면", lh=1.65, min_fs=28)
o += [t1.html(), t2.html(), t1.box(1, 1, "지우지 않았어요", SRV), t2.box(2, None, "already used", RED)]
yy = t2.top + t2.h + 54
o.append(note_box(96, yy, 830, "그냥 치면 " + m(".env", API) + "의 " + b("shop_demo", CLI) + "를 봐요. 그래서 멈췄어요.", CLI, 1, 35))
o.append(note_box(990, yy, 834, "내가 켜 둔 서버는 " + b("shop_demo", CLI) + "를 써요. 그 서버로 테스트하지 않게 막아 줘요.", RED, 2, 35))
o.append(caption(yy + 190, "둘 다 고장이 아니에요. 켜 둔 서버를 끄고 다시 쳐요", 3, size=40))
d.save("guard", o, "안전장치가 도는지 일부러 확인해요. shop-api 폴더에서 되돌리기 파일을 그냥 쳐 보면, .env에 적힌 shop_demo를 보고 멈춰요. 두 번째는 자주 만나는 메시지예요. fastapi dev나 npm run dev를 켜 둔 채로 테스트를 돌리면 이미 쓰고 있는 주소라고 알려 줘요. reuseExistingServer를 켜라는 안내가 함께 나오지만 켜지 않아요. 그러면 내가 켜 둔 서버로 테스트가 돌아요. 그 서버는 shop_demo를 쓰니 주문이 거기에 쌓여요. 서버를 끄고 다시 돌려요." + RUN)

o = d.page("first", P2, "첫 테스트는 상품 네 개가 보이는지예요")
FS = CODE["v/first.spec.ts"].rstrip()
c1 = ts(96, 196, 1728, FS, "e2e/order.spec.ts", 29, lh=1.55)
t1 = T(96, c1.top + c1.h + 34, 1728, lines("first", ("ok", "✓"), ("ok", "1 passed")), 29, lh=1.6)
o += [c1.html(), t1.html(), c1.box(1, None, 'getByText("4개", { exact: true })', TEST), t1.box(2, None, "1 passed", SRV)]
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 830, b("4개", TEST) + "라는 글은 데이터베이스에서 받은 상품을 센 거예요.", TEST, 1, 34))
o.append(note_box(990, yy, 834, "서버 둘을 켜고 끄는 것까지 " + b(f"{took('first'):.0f}초쯤", SRV) + " 걸려요.", SRV, 2, 34))
d.save("first", o, "가장 짧은 테스트부터 써요. page.goto로 첫 화면을 열고, 4개라는 글과 가위라는 제목이 보이는지 확인해요. 이 상품은 이제 우리가 적어 준 것이 아니에요. shop.sql이 넣은 것을 FastAPI가 읽어서 준 거예요. exact는 글 전체가 같은 것만 찾으라는 뜻이에요. 없으면 14개나 4개월 같은 글도 찾아요. toBeVisible은 나타날 때까지 5초 동안 다시 봐요. 실제 출력에는 서버의 기록이 [WebServer]라는 글과 함께 나와요. 나중에 원인을 찾을 때 이 줄이 쓸모 있어요." + RUN + CUT)

o = d.page("vitestpick", P2, "화면 테스트가 새 파일까지 돌리려 해요")
t1 = T(96, 200, 1728, lines("vitest_e2e", ("err", "FAIL"), ("err", "Error: Playwright Test did not expect"), ("dim", "…")), 28, lh=1.65)
VC = CODE["end/vite.config.ts"]
c1 = ts(96, t1.top + t1.h + 36, 1100, VC[VC.index("  test: {"):VC.index("\n});")], "vite.config.ts", 29, lh=1.55)
o += [t1.html(), c1.html(), t1.box(1, None, "e2e/order.spec.ts", RED), c1.box(2, None, 'include: ["src/**/*.test.tsx"]', SRV)]
o.append(note_box(1250, c1.top + 40, 574, "Vitest는 이름에 " + m(".spec", RED) + "이나 " + m(".test", RED) + "가 든 파일을 모두 돌려요.", RED, 1, 33))
o.append(note_box(1250, c1.top + 220, 574, "화면 테스트는 " + m("src", UI) + " 안에서만 찾으라고 적어요.", SRV, 2, 33))
o.append(caption(c1.top + c1.h + 50, "npx vitest run은 화면만, npx playwright test는 전부 켜고 봐요", 3, size=40))
d.save("vitestpick", o, "e2e 폴더를 만들고 나서 화면 테스트를 돌리면 갑자기 실패해요. Vitest가 이름만 보고 Playwright의 파일까지 가져갔어요. 두 도구 모두 test라는 함수를 쓰지만 서로 다른 함수예요. vite.config.ts의 test 칸에 include 한 줄을 더해서 src 안의 .test.tsx만 보게 해요. 그러면 다시 여덟 개가 통과해요. Next.js 21강에서는 Vitest를 안 깔았으니 이 문제가 없었어요." + RUN + CUT)

# ================================================================ part 3
o = d.page("testfirst", P3, "되어야 하는 일을 먼저 적어요")
c2 = ts(96, 200, 1728, CODE["v/order"].rstrip(), "e2e/order.spec.ts", 32, lh=1.65)
o.append(c2.html())
for k, (n_, t_, c_) in enumerate((('login(page, "haneul")', "이름과 비밀번호를 적고 들어가요", UI), ('productCard(page, "필통")', "필통 카드에 있는 버튼을 눌러요", UI), ("1번 주문을 받았어요", "번호가 뜨면 통과예요", TEST))):
    o.append(c2.box(k + 1, None, n_, c_))
    o.append(note_box(96 + k * 594, c2.top + c2.h + 60, 540, b(t_, c_), c_, k + 1, 34))
o.append(caption(c2.top + c2.h + 210, "화면은 아직 안 고쳤어요. 지금은 실패해야 맞아요", 4, size=42))
d.save("testfirst", o, "화면을 고치기 전에 테스트부터 써요. 고객이 하는 일을 그대로 적어요. 첫 화면을 열고, 로그인하고, 필통의 주문 버튼을 누르고, 1번 주문을 받았어요라는 글을 기다려요. login과 productCard는 다음 장에서 만드는 도우미 함수예요. 아직 화면에는 로그인하는 칸이 없으니 이 테스트는 실패해야 해요. 되어야 하는 일을 먼저 적어 두면, 이 테스트를 통과시키는 것이 오늘 할 일이 돼요. 지금까지는 기능을 만든 다음에 테스트를 붙였어요. 오늘은 순서를 바꿔 봐요.", part=("p3", "테스트가 시키는 대로 로그인 붙이기"))

o = d.page("helpers", P3, "되돌리기와 로그인을 함수로 묶어요")
LG = SPEC[:SPEC.index('test("데이터베이스')].rstrip()
c1 = ts(96, 186, 1100, LG, "e2e/order.spec.ts", 24, lh=1.42)
o.append(c1.html())
sp, last_ = lspots(c1, [("test.beforeEach", 3, DB), ("async function login", 6, UI), ("function productCard", 4, TEST)])
o += sp
o.append(note_box(1250, 220, 574, "테스트마다 먼저 " + b("표를 되돌려요", DB) + ". 파이썬 파일을 옆 폴더에서 불러요.", DB, 1, 33))
o.append(note_box(1250, 420, 574, "라벨이 " + b("이름", UI) + "과 " + b("비밀번호", UI) + "인 칸을 찾아 적어요.", UI, 2, 33))
o.append(note_box(1250, 610, 574, "주문 버튼이 상품마다 있어요. " + b("어느 카드", TEST) + "인지 먼저 골라요.", TEST, 3, 33))
o.append(note_box(1250, 800, 574, "맨 위 네 줄은 아래에서 쓸 " + b("도구와 값", INK) + "이에요. 첫 테스트의 import 줄을 이걸로 바꿔요.", SUB, last_, 33))
d.save("helpers", o, "테스트에서 부른 두 함수와 준비 코드예요. beforeEach는 테스트마다 먼저 도는 함수예요. execSync는 터미널 명령을 치고 끝날 때까지 기다리는 Node의 함수예요. cwd로 옆 폴더의 shop-api에서 치게 해요. login은 라벨의 글자로 칸을 찾아 적고, 어서 오세요라는 인사가 뜰 때까지 기다려요. 기다리지 않으면 토큰을 받기 전에 주문 버튼을 누를 수 있어요. productCard는 필통이라는 제목이 들어 있는 div를 찾아요. 카드를 감싼 div가 여러 겹이라 가장 안쪽인 마지막 것을 골라요. 이렇게 안 하면 주문 버튼이 세 개라서 어느 것을 누를지 모른다고 실패해요. Next.js 21강에서 본 strict mode예요.")

o = d.page("nofield", P3, "돌려 보면 이름 칸이 없대요")
t1 = T(96, 200, 1728, lines("no_login", ("err", "✘"), ("dim", "…"), ("err", "locator.fill"), ("out", "waiting for getByLabel"), ("dim", "…"), ("out", "> 12 |"), ("err", "1 failed")), 30, lh=1.65)
o += [t1.html(), t1.box(1, None, "waiting for getByLabel('이름')", RED), t1.box(2, None, "(30.0s)", OR)]
yy = t1.top + t1.h + 54
o.append(note_box(96, yy, 830, "브라우저가 이름을 적을 칸을 " + b("30초 동안", OR) + " 찾다가 멈췄어요.", OR, 2, 36))
o.append(note_box(990, yy, 834, "맞는 실패예요. 화면에 " + b("로그인하는 칸이 아직 없으니까요", UI) + ".", UI, 3, 36))
o.append(caption(yy + 180, "실패 메시지가 다음에 할 일을 알려 줘요", 4, size=42))
d.save("nofield", o, "테스트를 돌리면 이름이라는 라벨이 붙은 칸을 기다리다가 멈춰요. 고객도 똑같이 로그인할 곳을 찾다가 나갈 거예요. fill처럼 누르거나 적는 동작은 테스트에 정해진 30초를 다 쓸 때까지 기다려요. expect는 5초예요. 일부러 실패부터 봤어요. 로그인이 없다는 것을 이 테스트가 정말로 알아채는지 확인한 거예요. 처음부터 통과하는 테스트는 무엇을 보고 있는지 알 수 없어요. 첫 테스트는 빼고 이 테스트만 돌린 화면이에요." + RUN + CUT)

o = d.page("loginbox", P3, "로그인 칸을 화면에 붙여요")
LB = CODE["end/src/components/LoginBox.tsx"] if "end/src/components/LoginBox.tsx" in CODE else CODE["start/src/components/LoginBox.tsx"]
HL = LB[LB.index("  async function handleLogin"):LB.index("  if (name)")].rstrip()
c1 = ts(96, 190, 1040, "\n".join(l[2:] for l in HL.split("\n")), "LoginBox.tsx", 25, "my-shop › src › components", lh=1.36)
o.append(c1.html())
o += [c1.box(1, None, "new URLSearchParams({ username, password })", OR), c1.box(2, None, "saveToken(data.access_token)", SRV)]
s_, h_ = shot("login", 1180, 190, 644, (180, 420, 1340, 960))
o.append(s_)
o.append(note_box(1180, 190 + h_ + 40, 644, "13강의 " + m("/token", API) + "은 JSON이 아니라 " + b("폼 모양", OR) + "으로 받아요.", OR, 1, 33))
o.append(note_box(1180, 190 + h_ + 190, 644, "받은 토큰은 " + m("token.ts", SRV) + "에 맡겨요.", SRV, 2, 33))
c2 = ts(1180, 190 + h_ + 290, 644, "<LoginBox />\n<ProductList onAdd={handleAdd} />", "App.tsx", 27, "src")
o.append(f'<div{rise(3)} style="position:absolute;left:0;top:0">{c2.html()}</div>')
d.save("loginbox", o, "받아 둔 LoginBox를 App.tsx의 상품 목록 위에 붙여요. import 한 줄과 태그 한 줄이면 돼요. 코드에서 볼 곳은 두 군데예요. 먼저 보내는 모양이에요. 13강의 로그인은 OAuth2PasswordRequestForm이라 JSON이 아니라 폼 모양으로 받아요. URLSearchParams를 body에 넣으면 브라우저가 그 모양으로 보내요. 비밀번호가 틀리면 서버가 준 이름이나 비밀번호가 달라요라는 글을 그대로 보여 줘요. 맞으면 받은 토큰을 token.ts에 맡기고 이름을 화면에 보여 줘요. 화면은 실제로 켜고 찍은 거예요.")

o = d.page("header", P3, "주문할 때 토큰을 함께 보내요")
c1 = ts(96, 196, 1728, CODE["start/src/token.ts"].rstrip(), "token.ts", 25, "my-shop › src", lh=1.38)
MC = CODE["end/src/components/ProductCard.tsx"]
FE = MC[MC.index('      const res = await fetch("/api/orders"'):MC.index("        body: JSON")] + "        // …\n      });\n      // …\n" + MC[MC.index("      if (!res.ok) {"):MC.index("      setMessage(`")].rstrip()
c2 = ts(96, c1.top + c1.h + 30, 1728, "\n".join(l[6:] for l in FE.split("\n")), "ProductCard.tsx", 24, "my-shop › src › components", lh=1.3)
o += [c1.html(), c2.html(), c1.box(1, None, "Authorization: `Bearer ${token}`", SRV), c2.box(2, None, "...authHeader()", SRV), c2.box(3, None, "로그인하고 주문해 주세요", UI)]
d.save("header", o, "token.ts는 토큰을 변수 하나에 들고 있어요. authHeader를 부르면 토큰이 있을 때는 Authorization 헤더를, 없을 때는 빈 객체를 줘요. ProductCard에서는 헤더 자리에 점 세 개를 붙여 펼쳐 넣어요. 객체를 펼쳐서 합치는 문법은 React 10강에서 장바구니를 고칠 때 썼어요. 그리고 401일 때는 Not authenticated라는 영어 대신 우리말로 무엇을 하면 되는지 알려 줘요. 나머지 오류는 서버가 적어 준 글을 그대로 보여 줘요. 품절이에요 같은 글이에요.")

o = d.page("forgot", P3, "토큰 보내기를 빼먹으면 바로 알려 줘요")
t1 = T(96, 200, 1728, lines("no_header", ("out", "POST /token 200"), ("err", "POST /orders 401"), ("err", "✘"), ("dim", "…"), ("out", "Locator:"), ("err", "element(s) not found"), ("dim", "…"), ("err", "1 failed")), 27, "LoginBox만 붙이고 ProductCard는 그대로", lh=1.62)
o += [t1.html(), t1.box(1, None, "POST /token 200", SRV), t1.box(2, None, "POST /orders 401", RED)]
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "로그인은 됐어요. " + b("토큰도 받았어요", SRV) + ".", SRV, 1, 36))
o.append(note_box(990, yy, 834, "주문은 거절됐어요. 받은 토큰을 " + b("안 보냈어요", RED) + ".", RED, 2, 36))
o.append(caption(yy + 150, "서버 기록 두 줄이면 어디서 끊겼는지 보여요", 3, size=42))
d.save("forgot", o, "로그인 칸만 붙이고 ProductCard 고치는 것을 잊었다고 해 봐요. 정말 자주 있는 일이에요. 화면에는 haneul 님, 어서 오세요가 잘 떠요. 그래서 눈으로 보면 다 된 것 같아요. 테스트는 주문 번호를 기다리다가 실패해요. 테스트 사이에 끼어 나오는 [WebServer] 줄을 봐요. 토큰을 받는 것까지는 200이고 주문에서 401이에요. 그러면 고칠 곳은 주문을 보내는 코드예요. 첫 테스트는 빼고 이 테스트만 돌린 화면이에요." + RUN + CUT)

o = d.page("orderok", P3, "이제 진짜로 주문이 돼요")
t1 = T(96, 200, 1040, lines("order_ok", ("out", "POST /token 200"), ("ok", "POST /orders 201"), ("ok", "✓"), ("ok", "1 passed")), 26, lh=1.75)
s_, h_ = shot("ordered", 1180, 200, 644, url="localhost:5173")
o += [t1.html(), s_, t1.box(1, None, "201", SRV)]
yy = max(t1.top + t1.h, 200 + h_) + 60
o.append(note_box(96, yy, 830, "화면, Vite, FastAPI, PostgreSQL을 " + b("전부 지나갔어요", SRV) + ".", SRV, 1, 36))
o.append(note_box(990, yy, 834, "표를 새로 만들었으니 몇 번을 돌려도 " + b("1번 주문", TEST) + "이에요.", TEST, 2, 36))
o.append(caption(yy + 180, "빨간 테스트가 초록이 되면 할 일이 끝난 거예요", 3, size=42))
d.save("orderok", o, "ProductCard까지 고치고 다시 돌리면 통과해요. 주문이 201로 저장됐고 화면에 1번 주문을 받았어요가 떴어요. 시작할 때 막혀 있던 그 주문이에요. beforeEach가 표를 새로 만드니 주문 번호는 늘 1번부터예요. 표를 안 비우면 앞 테스트가 넣은 주문이 남아서, 다음 테스트의 주문은 2번이 되고 실패해요. Next.js 21강에서 파일로 겪은 일과 같아요. 오른쪽 화면은 같은 코드를 켜고 찍은 거예요. 왼쪽 출력은 첫 테스트를 빼고 이 테스트만 돌린 거예요." + RUN + CUT)

o = d.page("reload", P3, "새로고침하면 로그인이 풀려요")
RL = [("await login(page, \"haneul\");", ""), ("await page.reload();", ""), ("await expect(page.getByText(\"haneul 님, 어서 오세요\")).toBeVisible();", "")]
c1 = ts(96, 200, 1728, "\n".join(a for a, _ in RL), "해 보기 · 새로고침해도 로그인이 남을까요?", 29, lh=1.6)
t1 = T(96, c1.top + c1.h + 30, 1728, lines("reload", ("err", "✘"), ("out", "Locator:"), ("err", "element(s) not found")), 28, lh=1.6)
o += [c1.html(), t1.html(), c1.box(1, 1, "page.reload()", OR), t1.box(1, None, "✘", RED)]
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 830, "토큰이 " + b("자바스크립트 변수", UI) + "에 있어요. 화면을 다시 열면 변수도 처음부터예요.", UI, 2, 35))
o.append(note_box(990, yy, 834, "오늘은 이대로 둬요. " + b("다시 로그인하면 되고", SRV) + ", 토큰이 브라우저에 남지 않아요.", SRV, 3, 35))
o.append(caption(yy + 180, "고장이 아니라 일부러 이렇게 뒀어요", 4, size=40))
d.save("reload", o, "새로고침한 다음에도 로그인이 남는지 확인하는 테스트를 써 봤어요. 실패해요. 토큰을 변수에만 들고 있어서 화면을 다시 열면 사라져요. localStorage에 넣으면 남지만, 그러면 화면에 끼어든 나쁜 스크립트가 토큰을 읽어 갈 수 있어요. 제대로 남기려면 서버가 쿠키에 담아 주는 방법을 많이 써요. Next.js 20강에서 그렇게 했어요. 우리 문구는 주문할 때 한 번 로그인하면 되니 변수로 충분해요. 이 테스트는 지금 맞는 동작이 아니니 해 보고 지워요." + RUN + CUT)

# ================================================================ part 4
KT = block_of('test("고객의 주문이')
o = d.page("twopeople", P4, "주문은 다른 사람의 화면에도 떠야 해요")
s1, h1 = shot("ordered", 96, 240, 700, url="고객 · localhost:5173")
s2, h2 = shot("packing", 1000, 240, 824, (60, 40, 1460, 500), url="출고 · localhost:8000/packing")
o += [s1, s2, arrow(812, 400, 984, 400, SRV, 1, 8, 26), say(800, 330, "1초쯤 뒤", SRV, 30, 196, 1, align="center")]
yy = 240 + max(h1, h2) + 60
o.append(note_box(96, yy, 830, "고객은 " + b("필통을 주문", UI) + "하고 번호를 받아요.", UI, 1, 36))
o.append(note_box(990, yy, 834, "관리자의 출고 화면에 " + b("같은 번호", SRV) + "가 떠야 쇼핑몰이 돌아가요.", SRV, 1, 36))
o.append(caption(yy + 170, "고객 화면만 보고는 출고에 떴는지 알 수 없어요", 2, size=42))
d.save("twopeople", o, "주문 번호가 나왔다고 끝이 아니에요. 출고에서 만들어야 문구가 나와요. 16강에서 만든 출고 화면에는 서버가 새 주문을 계속 보내 줘요. 고객과 관리자는 서로 다른 컴퓨터에서 다른 사람으로 로그인해요. 화면도 달라요. 고객은 React 앱이고, 출고는 FastAPI가 주는 packing.html이에요. 이 두 화면을 한 테스트에서 함께 열어 봐요. 화면은 실제로 켜고 찍은 거예요.", part=("p4", "고객과 출고를 함께 열기"))

o = d.page("kitchencode", P4, "브라우저를 두 개 열고 번갈아 봐요")
c1 = ts(96, 186, 1140, KT, "e2e/order.spec.ts", 24, lh=1.33)
o.append(c1.html())
sp, last_ = lspots(c1, [("const packing = await browser.newPage()", 6, SRV), ('await page.goto("/")', 4, UI), ("1번 주문 · 상품 3번 1개", 3, TEST)])
o += sp
o.append(note_box(1290, 236, 534, b("출고부터", SRV) + " 열어요. 관리자로 로그인하고 기다리는 글까지 봐요.", SRV, 1, 32))
o.append(note_box(1290, 470, 534, b("고객", UI) + "이 로그인하고 필통을 주문해요.", UI, 2, 32))
o.append(note_box(1290, 640, 534, "출고에 " + b("뜨는지", TEST) + ", 완료를 누르면 " + b("사라지는지", TEST) + " 봐요.", TEST, 3, 32))
o.append(caption(c1.top + c1.h + 26, "browser.newPage()는 아무도 로그인하지 않은 새 브라우저예요", last_, size=36))
d.save("kitchencode", o, "테스트 하나에 화면이 둘이에요. page는 Playwright가 주는 고객 화면이고, browser.newPage로 하나를 더 열어 출고로 써요. 새로 연 것은 쿠키도 저장된 것도 없는 새 브라우저라서 두 사람이 섞이지 않아요. 출고는 아이디 칸에 라벨이 없고 안내 글만 있어서 getByPlaceholder로 찾아요. 로그인한 다음 새 주문을 기다려요라는 글까지 확인하고 넘어가요. toHaveCount(0)은 그 글이 하나도 없을 때까지 기다린다는 뜻이에요. 사라지는 것을 볼 때 써요. 끝나면 따로 연 출고 화면은 직접 닫아요.")

o = d.page("sequence", P4, "2초 동안 두 화면이 주고받은 것이에요")
XS = {"출고": 260, "고객": 700, "FastAPI": 1180, "DB": 1640}
for n_, x in XS.items():
    o.append(lane(x, 186, 250, "PostgreSQL" if n_ == "DB" else n_, {"출고": SRV, "고객": UI, "FastAPI": API, "DB": DB}[n_])); o.append(vline(x, 264, 800))
o.append(step_on(260, 1172, 330, "GET /packing/orders · 이어 둔 채 기다려요", SRV, 1))
o.append(step_on(700, 1172, 420, "POST /orders", UI, 2)); o.append(step_on(1180, 1632, 420, "INSERT", DB, 2))
o.append(step_on(1172, 708, 510, "201 · 1번", UI, 2))
o.append(step_on(1180, 1632, 600, "1초마다 새 주문 찾기", DB, 3)); o.append(step_on(1172, 268, 600, "1번 주문 · 상품 3번", SRV, 3))
o.append(step_on(260, 1172, 700, "PATCH /orders/1 · 완료", SRV, 4)); o.append(step_on(1180, 1632, 700, "UPDATE", DB, 4))
r_ = lines("packing", ("ok", "✓"), ("ok", "1 passed"))
t1 = T(96, 826, 1728, r_, 26, lh=1.5)
o.append(f'<div{rise(5)} style="position:absolute;left:0;top:0">{t1.html()}</div>')
d.save("sequence", o, "방금 테스트가 도는 동안 오간 것을 그렸어요. 출고는 먼저 연결해 두고 기다려요. 16강에서 배운 SSE예요. 서버가 10초마다 답을 마치면 화면이 1초 쉬고 다시 이어요. 고객이 주문하면 데이터베이스에 저장되고 고객은 바로 번호를 받아요. 서버는 1초마다 새 주문을 찾아서 출고에 흘려보내요. 그래서 출고에는 보통 1초 안팎이면 떠요. 테스트에 1초를 쉬라고 적지 않았어요. toBeVisible이 나타날 때까지 기다리니까요. 마지막으로 출고에서 완료를 누르면 상태가 바뀌고 줄이 사라져요. 두 화면이 데이터베이스를 거쳐 이어져 있어서, 진짜로 저장되지 않으면 이 테스트는 통과할 수 없어요." + RUN + CUT)

# ================================================================ part 5
o = d.page("coffee", P5, "문구 버튼을 누르면 아무것도 없어요")
s_, h_ = shot("note", 96, 196, 760, (320, 520, 1200, 1200), url="localhost:5173")
o.append(s_)
t1 = T(900, 196, 924, lines("note", ("err", "✘"), ("out", "Locator:"), ("err", "element(s) not found")), 27, "E2E: 문구를 누르면 문구만 남아요", lh=1.7)
o += [t1.html(), t1.box(1, None, "'필통'", RED)]
yy = t1.top + t1.h + 40
t2 = T(900, yy, 924, lines("unit", ("ok", "✓ src/App.test"), ("ok", "Tests  8 passed")), 27, "화면 테스트", lh=1.7)
o += [t2.html(), t2.box(2, None, "8 passed", SRV)]
yy = t2.top + t2.h + 50
o.append(note_box(900, yy, 924, "화면 테스트는 분류 버튼도 눌러 봐요. 그런데 " + b("통과해요", SRV) + ".", SRV, 2, 35))
o.append(caption(yy + 160, "같은 버튼인데 왜 결과가 다를까요?", 3, size=42, x=900, w=924))
d.save("coffee", o, "주문이 되니까 다른 버튼도 눌러 봐요. 문구를 누르면 찾는 상품이 없어요가 떠요. 9강에서 이미 본 일이에요. 그때는 전체로 두고 넘어갔어요. E2E 테스트로 써 보면 필통이 안 보인다고 실패해요. 그런데 화면 테스트에는 분류 버튼을 누르고 개수가 하나로 줄어드는지 보는 테스트가 있고, 그건 통과해요. 같은 코드의 같은 버튼이에요. 다른 것은 받은 상품이에요. 화면은 실제로 찍은 거예요." + RUN + CUT, part=("p5", "가짜 답이 가린 것"))

o = d.page("fakereal", P5, "가짜 답에만 분류가 적혀 있어요")
F1 = FAKE[FAKE.index("const products"):FAKE.index("const saved")].rstrip()
c1 = ts(96, 200, 1728, F1, "App.test.tsx · 우리가 적어 준 답", 28, "my-shop › src", lh=1.55)
import json as _j
real = _j.loads(out("products"))
t1 = T(96, c1.top + c1.h + 34, 1728, [("cmd", "curl localhost:8000/products")] + [("out", ("[" if k == 0 else " ") + _j.dumps(r_, ensure_ascii=False) + ("]" if k == 3 else ",")) for k, r_ in enumerate(real)], 28, "진짜 서버의 답", lh=1.55)
o += [c1.html(), t1.html(), c1.box(1, 1, 'category: "문구"', RED), c1.box(1, 3, 'category: "차"', RED)]
o.append(note_box(96, t1.top + t1.h + 44, 1728, "8강에서 데이터베이스로 옮길 때 " + b("분류 칸은 만들지 않았어요", DB) + ". 화면 테스트의 가짜 답은 아직 옛날 " + m("products.json", UI) + "의 모양이에요.", RED, 2, 35))
d.save("fakereal", o, "두 답을 나란히 봐요. 위는 테스트에 우리가 적어 준 상품이에요. 문구, 차라는 분류가 있어요. 아래는 진짜 서버가 준 상품이에요. 분류가 없어요. React 13강의 파이썬 서버가 주던 products.json에는 분류가 있었고, 8강에서 데이터베이스 표를 만들 때는 넣지 않았어요. 서버는 바뀌었는데 테스트 속의 가짜 서버는 그대로예요. 이렇게 어긋나도 오류 메시지가 안 나와서 오래 모르고 지나가요. 진짜 답은 한 줄에 하나씩 보이게 나눠 적었어요. 로컬에서 실행한 결과예요.")

o = d.page("realunit", P5, "가짜 답을 진짜에서 복사해 와요")
F2 = CODE["v/App.test.tsx"]; F2 = F2[F2.index("const products"):F2.index("const saved")].rstrip()
c1 = ts(96, 196, 1728, F2, "App.test.tsx", 28, "my-shop › src", lh=1.4)
t1 = T(96, c1.top + c1.h + 26, 1728, lines("unit_real", ("ok", "주문하면 주문 번호가"), ("dim", "…"), ("err", "× 조건 지우기"), ("err", "Tests  1 failed")), 27, lh=1.45)
o += [c1.html(), t1.html(), t1.box(1, None, "조건 지우기를 누르면 처음 목록으로 돌아가요", RED)]
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 830, "이제 화면 테스트도 " + b("1초 만에", SRV) + " 같은 문제를 알려 줘요.", SRV, 1, 35))
o.append(note_box(990, yy, 834, "가짜 답은 지어내지 말고 " + m("curl", API) + "로 받은 것을 " + b("붙여 넣어요", API) + ".", API, 2, 35))
o.append(caption(yy + 160, "E2E가 찾아 준 어긋남은 빠른 테스트에도 옮겨 적어요", 3, size=40))
d.save("realunit", o, "가짜 상품에서 분류를 지워 진짜 답과 같은 모양으로 만들었어요. 그러자 화면 테스트 하나가 실패해요. 차 버튼을 누르면 한 개가 남아야 하는데 하나도 안 남아요. 고객이 겪는 것과 같은 일이에요. 이제 서버를 안 켜도 1초 만에 알 수 있어요. E2E는 느린 대신 진짜를 보여 줘요. 거기서 알게 된 것은 빠른 테스트에 옮겨 적어요. 가짜 답을 새로 적을 일이 있으면 지어내지 말고 진짜 서버의 답을 받아서 붙여 넣어요. 서버가 주는 답의 모양이 바뀌면 가짜도 함께 바꿔요." + RUN + CUT)

o = d.page("fixui", P5, "분류가 없으면 분류 버튼도 안 보여 줘요")
ML = CODE["end/src/components/ProductList.tsx"].split("\n")
i_ = next(k for k, l in enumerate(ML) if "hasCategory && (" in l)
c1 = ts(96, 196, 1100, "\n".join([next(l for l in ML if "const hasCategory" in l).strip(), "// …"] + [l[6:] for l in ML[i_:i_ + 13]]), "ProductList.tsx", 24, "my-shop › src › components", lh=1.36)
o += [c1.html(), c1.box(1, 0, "products.some((p) => p.category)", SRV), c1.box(2, 2, "hasCategory", SRV)]
o.append(note_box(1250, 220, 574, "분류가 적힌 상품이 " + b("하나라도", SRV) + " 있는지 봐요.", SRV, 1, 34))
o.append(note_box(1250, 390, 574, "없으면 버튼 줄을 " + b("통째로", SRV) + " 안 그려요. 테스트도 분류 대신 " + b("품절 빼기", TEST) + "로 바꿔요.", SRV, 2, 34))
o.append(note_box(1250, 600, 574, m("Product", UI) + "의 " + m("category", UI) + "에도 물음표를 붙여요. 없을 수 있다는 뜻이에요.", UI, 3, 34))
t1 = T(96, c1.top + c1.h + 34, 1728, [("cmd", "npx vitest run"), ("ok", next(l for l in out("unit_end").split("\n") if "Tests  " in l))], 28, lh=1.55)
o.append(f'<div{rise(4)} style="position:absolute;left:0;top:0">{t1.html()}</div>')
d.save("fixui", o, "고치는 방법은 두 가지예요. 데이터베이스에 분류 칸을 만들거나, 분류가 없을 때 버튼을 감춰요. 오늘은 화면만 고쳐요. some은 하나라도 맞는 것이 있으면 true를 주는 배열 함수예요. 분류가 적힌 상품이 하나도 없으면 버튼 줄을 그리지 않아요. 나중에 서버가 분류를 주기 시작하면 버튼이 저절로 다시 나와요. 조건 지우기 테스트는 이제 분류 버튼 대신 품절 빼기를 켰다가 지우는 것으로 바꿔요. 그리고 첫 E2E 테스트에 문구 버튼이 없다는 한 줄을 더해요. " + RUN)

o = d.page("soldout", P5, "보는 사이에 품절되는 일도 만들어 봐요")
SO = block_of('test("보는 사이에')
c1 = ts(96, 190, 1120, SO, "e2e/order.spec.ts", 25, lh=1.38)
o.append(c1.html())
sp, last_ = lspots(c1, [('await login(page, "haneul")', 1, UI), ("const form", 7, SRV), ('productCard(page, "스프링노트")', 2, TEST)])
o += sp
s_, h_ = shot("soldout", 1262, 200, 562, url="localhost:5173")
o.append(f'<div{rise(3)} style="position:absolute;left:0;top:0">{s_}</div>')
yy = max(c1.top + c1.h, 200 + h_) + 36
o.append(note_box(96, yy, 830, "고객 화면에는 아직 " + b("주문 버튼", UI) + "이 있어요. 그 사이에 " + b("API로 품절", SRV) + "을 켜요.", SRV, 2, 34))
o.append(note_box(990, yy, 834, "버튼은 눌리고, 서버가 거절하고, " + b("까닭이 화면에", TEST) + " 떠요.", TEST, 3, 34))
d.save("soldout", o, "사람이 많은 쇼핑몰에서는 상품 목록을 보는 사이에 마지막 한 개가 팔려요. 손으로 해 보려면 창 두 개를 열고 때를 맞춰야 해서 번거로워요. 테스트로는 쉬워요. 고객 화면을 열어 둔 채로, request로 관리자 대신 스프링노트를 품절로 바꿔요. request는 화면 없이 API만 부르는 도구예요. 준비하는 일까지 화면을 눌러 가며 할 필요는 없어요. 바꾼 것이 200인지 꼭 확인해요. 준비가 실패했는데 모르고 넘어가면 엉뚱한 곳에서 실패해요. 그다음 고객이 주문을 누르면 서버가 400으로 거절하고 스프링노트는 품절이에요가 떠요.")

# ================================================================ part 6
o = d.page("lost", P6, "번호는 받았는데 출고에는 안 떠요")
t1 = T(96, 196, 1728, lines("e2e_commit", ("ok", "✓  2"), ("dim", "rolling back returned connection"), ("out", "POST /orders 201"), ("err", "✘  3"), ("dim", "…"), ("out", '> 49 |' if '> 49 |' in out("e2e_commit") else "> 5"), ("dim", "…")), 27, "동료가 db.py를 다듬은 다음", lh=1.5)
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", "uv run pytest -q"), ("ok", out("api_commit").split("\n")[-1])], 27, "~/shop-api", lh=1.5)
o += [t1.html(), t2.html(), t1.box(1, None, "201", OR), t1.box(1, None, "packing.getByText", RED), t2.box(2, None, "66 passed", SRV)]
yy = t2.top + t2.h + 46
o.append(note_box(96, yy, 830, "고객은 " + b("201과 1번", OR) + "을 받았어요. 출고는 5초를 기다려도 비어 있어요.", RED, 1, 35))
o.append(note_box(990, yy, 834, "그런데 API 테스트 66개는 " + b("모두 통과", SRV) + "해요.", SRV, 2, 35))
o.append(caption(yy + 150, "주문은 어디로 갔을까요?", 3, size=42))
d.save("lost", o, "동료가 데이터베이스 연결 코드를 다듬었어요. E2E를 돌리니 고객의 주문이 출고에 안 떠요. 서버 기록을 보면 주문은 201이에요. 그 바로 위에 WARNING이 한 줄 있어요. 돌려받은 연결에서 하던 일을 되돌렸다는 말인데, 뜻은 다음 장에서 봐요. 고객은 1번 주문을 받았어요라는 글까지 봤어요. 쇼핑몰에서 이런 일이 생기면 고객은 기다리고 출고는 놀아요. API 테스트를 돌려 보면 예순여섯 개가 모두 통과해요. 그러니 23강의 자동 검사도 초록이고 병합도 돼요. 일부러 고장 낸 코드로 실제로 돌린 결과예요." + CUT, part=("p6", "어디가 고장인지 찾기"))

o = d.page("commit", P6, "저장하지 않고 연결을 돌려줬어요")
BADDB = part_of(CODE["fault/commit"], "def get_conn")
OKDB = part_of(step_file("s217", "db.py"), "def get_conn")
c1 = C(96, 196, 844, OKDB, "db.py · 원래", 27, lh=1.55)
c2 = C(980, 196, 844, BADDB, "db.py · 다듬은 뒤", 27, lh=1.55)
o += [c1.html(), c2.html(), c1.box(1, 1, "with connect() as conn", SRV), c2.box(2, None, "pool.putconn(conn)", RED)]
yy = max(c1.top + c1.h, c2.top + c2.h) + 40
o.append(note_box(96, yy, 844, b("with", SRV) + "는 끝날 때 " + b("COMMIT", SRV) + "까지 해 줘요. 그래야 다른 사람에게 보여요.", SRV, 1, 34))
o.append(note_box(980, yy, 844, "돌려주기만 하면 저장한 적이 없으니 " + b("없던 일", RED) + "이 돼요.", RED, 2, 34))
c3 = C(96, yy + 150, 844, "app.dependency_overrides[get_conn] = get_test_conn", "conftest.py", 27)
o.append(f'<div{rise(3)} style="position:absolute;left:0;top:0">{c3.html()}</div>')
o.append(note_box(980, yy + 180, 844, "API 테스트는 " + m("get_conn", OR) + "을 " + b("다른 함수로 바꿔 두고", OR) + " 돌아요. 고장 난 함수를 한 번도 안 불렀어요.", OR, 3, 34))
d.save("commit", o, "원인은 db.py예요. 원래는 with로 연결을 빌렸어요. with는 끝날 때 COMMIT을 하고 풀에 돌려줘요. 동료는 빌리고 돌려주는 것을 눈에 보이게 적었는데, COMMIT이 빠졌어요. 저장하지 않고 돌려주면 풀은 그 연결에서 하던 일을 취소하고 받아요. 앞 장의 WARNING이 그 말이었어요. 그래서 번호까지 받은 주문이 사라져요. API 테스트는 왜 몰랐을까요? 12강에서 테스트용 연결을 끼우려고 get_conn을 다른 함수로 바꿔 뒀어요. 게다가 테스트는 연결 하나로 넣고 읽으니, 저장 안 한 것도 보여요. 바꿔 끼운 자리는 API 테스트가 못 봐요. E2E는 아무것도 안 바꾸니 여기서 걸려요.")

o = d.page("trace", P6, "실패한 순간을 열어 상태 코드를 봐요")
s_, h_ = shot("trace", 96, 190, 960, (0, 330, 3000, 1720))
z_, zh = shot("trace", 96, 190 + h_ + 30, 1180, (0, 1512, 1000, 1692))
o += [s_, z_]
k_ = 1180 / 1000
o.append(box(1, 96, round(190 + h_ + 30 + (1630 - 1512) * k_) - 2, 1180, round(56 * k_) + 4, RED, 4, 4))
o.append(note_box(1110, 210, 714, "실패하면 " + b("그 순간의 화면", UI) + "과 요청 목록이 파일로 남아요.", UI, None, 34))
o.append(note_box(1110, 400, 714, "맨 아래 " + b("Network", RED) + "를 키워 보면 orders가 " + b("401", RED) + "이에요.", RED, 1, 34))
yy = 190 + h_ + 30 + zh + 26
t1 = T(96, yy, 1728, [("cmd", "npx playwright show-trace test-results/…/trace.zip")], 28, lh=1.6)
o.append(t1.html())
o.append(note_box(1320, 190 + h_ + 40, 504, "이 화면을 여는 명령은 " + b("실패 메시지 끝", OR) + "에 있어요. 그대로 복사해서 쳐요.", OR, 2, 32))
d.save("trace", o, "토큰 보내기를 빼먹었던 코드로 돌린 테스트의 기록이에요. 설정의 trace에 retain-on-failure라고 적어서 실패한 테스트만 남아요. 실패 메시지의 끝에 나오는 명령을 치면 이 화면이 열려요. 왼쪽은 테스트가 한 일을 순서대로 적은 거예요. 가운데는 그 순간의 화면이고, 필통 카드에 로그인하고 주문해 주세요가 떠 있어요. 아래의 Network에서 Fetch만 골라 보면 서버에 보낸 요청이 나와요. orders가 401로 빨갛게 표시돼요. 화면만 보지 말고 이 상태 코드부터 봐요. 다음 장에서 숫자로 고칠 곳을 좁혀요. 연습용 비밀번호도 기록에 남으니 이 파일은 공개하지 않아요. 실제 화면이에요.")

o = d.page("status", P6, "상태 코드로 고칠 곳을 좁혀요")
o.append(table(96, 196, 1728, [("주문이 안 될 때 orders의 답", 560), ("어디까지 갔나요", 520), ("먼저 볼 곳", 648)],
               [["요청이 없어요", "브라우저에서 멈췄어요", "버튼, Console의 빨간 글"], ["404", "서버에는 닿았어요", "fetch에 적은 주소, vite.config.ts"], ["401", "토큰을 확인하다 멈췄어요", "보내는 헤더, 로그인"], ["400, 422", "값을 보고 거절했어요", "응답의 detail, 보낸 본문"], ["500, 502", "서버 안의 오류, 꺼진 서버", "[WebServer] 기록"], ["201인데 화면이 이상해요", "받은 것까지는 됐어요", "[WebServer]의 WARNING, 그리는 코드"]], 31, 104, attrs=STAGGER(1, 80), mono_cols=(),
               colors={(0, 0): UI, (1, 0): OR, (2, 0): RED, (3, 0): OR, (4, 0): RED, (5, 0): SRV}))
o.append(caption(960, "E2E는 고장 났다고만 알려 줘요. 고칠 곳은 상태 코드로 좁혀요", 2, size=40))
d.save("status", o, "E2E 테스트의 약점은 실패해도 원인이 어디인지 바로 안 나온다는 거예요. 칸이 네 개나 되니까요. 그래서 요청의 상태 코드부터 봐요. 요청 자체가 없으면 브라우저 안의 일이에요. 404면 주소를 잘못 적었거나 proxy에서 /api가 안 떼어진 거예요. 401이면 토큰이 안 갔거나 오래됐어요. 400이나 422는 서버가 값을 읽고 거절한 것이라 응답의 detail에 까닭이 있어요. 500은 파이썬 안에서 난 오류라 서버 기록을 봐요. 502는 FastAPI가 꺼져 있을 때 Vite가 주는 답이에요. 201인데 이상하면 방금처럼 저장이 빠졌거나 화면이 잘못 그린 거예요.")

o = d.page("matrix", P6, "고장 다섯 가지를 세 가지 테스트로 봤어요")
u, a_, z_ = "못 봐요", "안 돌려요", ""


def cell_(n):
    return f"{n[1]}개 실패" if n[1] else "모두 통과"


FN = [("주문에 토큰을 안 보내요", "header"), ("주문 주소를 잘못 적어요", "url"), ("저장하지 않고 돌려줘요", "commit"), ("남의 주문까지 보여 줘요", "where"), ("합계에서 수량을 빼먹어요", "total")]
rr, col = [], {}
for k, (t, f) in enumerate(FN):
    g = G[f]
    row_ = [t] + [cell_(g[w]) if w in g else "안 돌렸어요" for w in ("unit", "api", "e2e")]
    for j, w in enumerate(("unit", "api", "e2e")):
        if w in g:
            col[(k, j + 1)] = SRV if g[w][1] else SUB
    rr.append(row_)
o.append(table(96, 196, 1728, [("일부러 낸 고장", 620), (f"화면 8개 · {UNIT_S:.0f}초", 369), (f"API 66개 · {API_S:.0f}초", 369), (f"E2E 4개 · {E2E_S:.0f}초", 370)], rr, 33, 106, attrs=STAGGER(1, 90), colors=col))
o.append(note_box(96, 880, 830, "이어진 자리의 고장 셋은 " + b("E2E만", OR) + " 알려 줬어요.", OR, 2, 36))
o.append(note_box(990, 880, 834, "나머지 둘은 E2E가 " + b("통과했어요", RED) + ". 거기까지 안 봤으니까요.", RED, 3, 36))
d.save("matrix", o, "코드를 한 군데씩 일부러 고장 내고, 고친 쪽의 테스트와 E2E를 돌렸어요. 초록 글자가 알아챈 거예요. 위의 세 줄은 화면과 서버, 서버와 데이터베이스를 잇는 자리예요. 고친 쪽의 테스트는 모두 통과했고 E2E만 실패했어요. 아래 두 줄은 반대예요. 남의 주문이 보이는 것은 23강에서 본 고장인데, E2E에는 주문 목록을 보는 테스트가 없어서 몰라요. 합계도 마찬가지예요. E2E에 다 넣으면 되지 않느냐고 할 수 있지만, 그러면 느려져서 아무도 안 돌려요. 세 가지 테스트를 함께 써요. 다른 폴더의 코드는 그대로라서 그쪽 테스트는 안 돌렸어요. 로컬에서 실행한 결과예요.")

o = d.page("howmany", P6, "E2E는 멈추면 안 되는 기능만 몇 개 써요")
for k, (h1, n_, t_, z_, c_, w) in enumerate((("E2E", "몇 개", "로그인해서 주문하고 출고에 뜨기, 품절", "느려요. 대신 전부 진짜예요", OR, 620), ("API", "많이", "권한, 저장, 거절하는 까닭 하나하나", "화면은 몰라요", SRV, 1100), ("화면", "많이", "계산, 조건, 오류 안내", "서버의 답은 우리가 적어요", UI, 1580))):
    y = 200 + k * 176
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:360px;height:150px;border-radius:16px;background:{c_};display:flex;flex-direction:column;align-items:center;justify-content:center">' + p("font-size:40px;font-weight:900;color:#FFFFFF", h1) + p("font-size:28px;color:#FFFFFF", n_) + "</div>")
    o.append(say(500, y + 22, t_, INK, 36, 1320, 1)); o.append(say(500, y + 84, z_, SUB, 30, 1320, 1, 400))
o.append(note_box(96, 760, 1728, "PR마다 돌리려면 GitHub의 컴퓨터가 " + b("레포 두 개", PUR) + "를 함께 받아야 해요. 두 폴더를 한 레포에 두는 모노레포(24강)가 여기서 편해요.", PUR, 2, 36))
o.append(caption(930, "네 개만 돌려도 주문이 막히는 고장을 미리 알아요", 3, size=42))
d.save("howmany", o, f"어떤 것을 E2E로 쓸지 정하는 법이에요. 멈추면 고객이 주문을 못 하거나 출고가 주문을 모르게 되는 기능을 골라요. 우리 문구는 네 개면 돼요. 거절하는 까닭 하나하나, 조건 하나하나는 빠른 테스트에 맡겨요. 오늘 E2E 네 개는 {E2E_S:.0f}초쯤 걸렸어요. 23강의 자동 검사에 넣으려면 GitHub의 빈 컴퓨터가 shop-api와 my-shop를 둘 다 받아야 해요. 지금은 폴더가 따로라 워크플로가 조금 길어져요. 오늘은 내 컴퓨터에서 돌리는 데까지만 해요. 그리고 이 테스트는 개발 서버로 돌아요. 배포한 뒤의 주소나 CORS는 배포한 화면에서 따로 봐야 해요.")

d.trouble([("8000/health is already used", "켜 둔 서버가 있어요", "fastapi dev와 npm run dev를 끄기"), ("Executable doesn't exist at …", "브라우저를 안 받았어요", "npx playwright install chromium"), ("ENOENT … ../shop-api/.env", "폴더 두 개가 나란히 있지 않아요", "~/shop-api와 ~/my-shop로 두기"),
           ('database "shop_e2e" does not exist', "데이터베이스를 안 만들었어요", "createdb로 shop_e2e 만들기"), ("테스트용 저장소가 아니라서 …", "그냥 쳤거나 .env의 이름이 달라요", ".env의 dbname이 shop_demo인지 보기"), ("did not expect test() to be called", "Vitest가 e2e 폴더를 돌렸어요", "vite.config.ts에 include 적기"),
           ("Test timeout … waiting for getByLabel", "그 칸이 화면에 없어요", "라벨의 글자와 LoginBox 확인하기")],
          "오늘 만난 문제를 메시지로 찾아요. 첫 줄이 가장 자주 나와요. 내가 켜 둔 서버를 끄고 다시 돌리면 돼요. reuseExistingServer를 켜라는 안내는 따르지 않아요. 네 번째는 데이터베이스를 만드는 명령을 빼먹은 거예요. 서버가 못 켜졌다는 글과 함께 나와요. 테스트가 실패했을 때는 이 표보다 상태 코드 표를 먼저 봐요.")
d.recap([("화면과 서버를 함께 볼 때", "webServer 두 칸", 'cwd: "../shop-api", npm run dev', API),
         ("시작을 늘 같게 할 때", "테스트용 데이터베이스", "shop_e2e, beforeEach, e2e_reset.py", DB),
         ("두 사람이 이어질 때", "브라우저 두 개", "await browser.newPage()", UI),
         ("순간을 맞춰야 할 때", "API로 준비하기", "await request.put(…, { data })", OR),
         ("어디인지 모를 때", "상태 코드부터", "show-trace의 Network, [WebServer] 줄", RED)],
        "26강에서는 고객이 한 명이 아니라 쉰 명일 때를 봐요. 모두 통과하는 서버가 점심시간에 느려져요.",
        "오늘 배운 것을 언제 쓰는지 모았어요. 로그인처럼 화면과 서버에 걸친 기능을 만들 때는 E2E를 먼저 써 봐요. 실패 메시지가 다음에 할 일을 알려 줘요. 해 보기로는 완료된 주문이 출고를 새로 열어도 안 나오는지 테스트로 써 봐요. 다음 강의에서는 고객을 늘려요. 기능은 다 맞는데 느린 서버를 봐요.")
d.cheatsheet("화면과 API를 함께 보기", ("Playwright", OR, [("webServer: [ … ]", "켤 서버와 기다릴 주소"), ("test.beforeEach", "테스트마다 먼저 할 일"), ("browser.newPage()", "다른 사람의 브라우저"), ("request.put(주소, …)", "화면 없이 API만 부르기"), ("toHaveCount(0)", "사라질 때까지 기다리기"), ("show-trace 파일", "실패한 순간 열기")]),
             ("약속", SRV, [("shop_e2e", "지워도 되는 데이터베이스"), ("이름 확인하고 지우기", "연습용 표를 지키는 if"), ("가짜 답은 복사해서", "curl로 받은 모양 그대로"), ("이어진 자리는 E2E", "토큰, 주소, 저장"), ("규칙은 API 테스트", "권한, 거절하는 까닭"), ("계산은 화면 테스트", "합계, 조건")]),
             "왼쪽은 오늘 쓴 Playwright의 기능이고 오른쪽은 지킬 약속이에요. 셋만 외운다면 webServer에 서버를 모두 적는 것, 지워도 되는 데이터베이스를 따로 두는 것, 실패하면 상태 코드부터 보는 것이에요.", kw=(340, 330))
ORDER = ["cover", "toc", "allgreen", "refused", "faked", "path", "files", "twoservers", "threedb", "resetpy", "guard", "first", "vitestpick", "testfirst", "helpers", "nofield", "loginbox", "header", "forgot", "orderok", "reload",
         "twopeople", "kitchencode", "sequence", "coffee", "fakereal", "realunit", "fixui", "soldout", "lost", "commit", "trace", "status", "matrix", "howmany", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, "따로는 모두 통과하는데", "allgreen", "path"), ("Settings", SRV, "서버 둘을 켜고 한 번에", "files", "vitestpick"), ("Key", CLI, "테스트가 시키는 대로 로그인 붙이기", "testfirst", "reload"),
                 ("Users", CLI, "고객과 출고를 함께 열기", "twopeople", "sequence"), ("Search", OR, "가짜 답이 가린 것", "coffee", "soldout"), ("Tool", RED, "어디가 고장인지 찾기", "lost", "howmany")],
         "모두 통과하는데 주문이 안 되는 장면에서 시작해요. 2파트에서 명령 한 줄로 서버 둘을 켜요. 3파트에서 테스트를 먼저 쓰고 로그인을 붙여요. 4파트에서 고객과 출고를 함께 열어요. 5파트에서 가짜 답이 가리고 있던 문제를 찾아요. 6파트에서 실패했을 때 어디를 볼지, 어떤 테스트를 몇 개 쓸지 정해요.")
