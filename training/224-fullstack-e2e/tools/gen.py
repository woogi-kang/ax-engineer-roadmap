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
P1, P2, P3 = "1. 통과한 테스트와 거절된 주문", "2. 두 서버를 함께 실행하기", "3. 테스트부터 쓰고 로그인 추가하기"
P4, P5, P6 = "4. 고객 화면과 출고 화면 확인하기", "5. 가짜 응답과 실제 응답 맞추기", "6. 실패 원인 찾기"
UI, API, TEST = CLI, SRV, OR
RUN = " 이 덱의 출력은 Playwright 1.66.1, Vitest 5.1.2, FastAPI 0.168.3, PostgreSQL 18을 Linux에서 실행한 결과예요. 앱과 출고 화면도 직접 실행해서 찍었어요. 긴 출력에서는 필요한 줄만 옮겼고, 서버 기록의 시각과 요청 번호는 뺐어요."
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
        "화면 테스트와 API 테스트가 모두 통과했는데, 두 앱을 함께 켜면 주문이 안 돼요. 오늘은 두 테스트가 놓친 고장을 찾는 테스트를 만들어요. 명령 한 줄로 화면과 서버를 켜고, 실제 브라우저에서 고객처럼 로그인하고 주문한 다음, 그 주문이 출고 화면에 나오는지까지 확인해요. React 15강의 화면 테스트와 Next.js 21강의 Playwright를 이어서 쓰는데, 두 강의를 듣지 않았어도 필요한 내용은 다시 설명해요. 23강을 마친 ~/shop-api와 9강을 마친 ~/my-shop에서 시작해요.")

# ================================================================ part 1
o = d.page("allgreen", P1, "화면 테스트와 API 테스트가 모두 통과해요")
t1 = T(96, 200, 1728, lines("unit", ("ok", "✓ src/components/Cart"), ("ok", "✓ src/App.test"), ("ok", "Tests  8 passed")), 30, "~/my-shop", lh=1.6)
yy = t1.top + t1.h + 40
t2 = T(96, yy, 1728, [("cmd", "uv run pytest -q"), ("ok", out("api").split("\n")[-1])], 30, "~/shop-api", lh=1.6)
o += [t1.html(), t2.html(), t1.box(1, None, "8 passed", SRV), t2.box(1, None, "66 passed", SRV)]
yy = t2.top + t2.h + 60
o.append(note_box(96, yy, 830, "화면 테스트에는 " + b("“주문하면 주문 번호가 나와요”", UI) + "도 있어요.", UI, 2, 36))
o.append(note_box(990, yy, 834, "API 테스트는 " + b("로그인, 주문, 품절", API) + "을 모두 확인해요.", API, 2, 36))
o.append(caption(yy + 180, "주문을 확인하는 테스트가 양쪽에 다 있어요", 3, size=42))
d.save("allgreen", o, "두 폴더에서 테스트를 실행했어요. 화면 테스트는 React 15강에서 쓴 일곱 개를 9강의 주문 버튼에 맞춰 고치고, 주문 번호가 나오는지 확인하는 테스트를 하나 더해 여덟 개예요. API 테스트는 12강부터 써 온 예순여섯 개예요. 모두 통과했고, 주문에 관한 테스트도 양쪽에 있어요. 이 결과만 보면 배포해도 될 것 같아요. 시작 파일을 받은 뒤에 실행한 화면이고, 받는 방법은 7쪽에 있어요." + RUN, part=("p1", "통과한 테스트와 거절된 주문"))

o = d.page("refused", P1, "두 앱을 함께 켜면 주문이 거절돼요")
s_, h_ = shot("refused", 96, 200, 760, url="localhost:5173")
o.append(s_)
o.append(say(96, 200 + h_ + 26, "고객에게는 이 영어 한 줄만 보여요", RED, 32, order=1))
t1 = T(910, 200, 914, [("cmd", "uv run fastapi run"), ("dim", "…"), ("err", "POST /orders 401 " + re.search(r"401 (\d+ms)", " ".join(SC["together"][0]["server"]))[1])], 30, "서버 기록", lh=1.7)
o += [t1.html(), t1.box(1, 2, "401", RED)]
yy = t1.top + t1.h + 50
o.append(note_box(910, yy, 914, "13강부터 주문은 " + b("로그인한 사람만", API) + " 할 수 있어요.", API, 2, 36))
o.append(note_box(910, yy + 130, 914, "화면은 9강에서 만든 그대로라 " + b("로그인하는 곳이 없어요", RED) + ".", RED, 2, 36))
o.append(caption(880, "테스트 74개가 모두 통과했는데 주문을 한 건도 받지 못해요", 3, size=42))
d.save("refused", o, "shop-api와 my-shop을 둘 다 켜고 스프링노트의 주문 버튼을 눌렀어요. Not authenticated라는 영어 메시지가 나오고, 서버 기록에는 401이 남았어요. 13강에서 주문 API에 로그인 확인을 추가했는데, 화면은 9강에서 만든 그대로라 토큰 없이 주문을 보내요. 서버는 규칙대로 거절했고 화면은 받은 메시지를 그대로 보여 줬으니, 따로 보면 둘 다 고장이 아니에요. 화면에 로그인하고 토큰을 보내는 코드가 빠져서 생긴 문제예요.")

o = d.page("faked", P1, "두 테스트 모두 상대를 가짜로 바꿨어요")
FAKE = CODE["start/src/App.test.tsx"]
c1 = ts(96, 200, 844, "\n".join(l for l in block_of("beforeEach(", text=FAKE).split("\n")), "App.test.tsx", 27, "my-shop › src")
CONFT, TORD = step_file("s217", "conftest.py"), step_file("s217", "test_orders.py")
CUSTOMER = "@pytest.fixture\n" + part_of(CONFT, "def customer(")
USE = next(l for l in TORD.split("\n") if "headers=customer" in l and "post(" in l).strip()
USE = re.sub(r"\((\"/orders\"), (json=.*?\}), (headers=customer)\)", r"(\n    \1,\n    \2,\n    \3,\n)", USE)
c2 = C(980, 200, 844, CUSTOMER + "\n\n# test_orders.py\n" + USE, "conftest.py", 27)
o += [c1.html(), c2.html(), c1.box(1, None, "Response.json(saved, { status: 201 })", RED), c2.box(2, None, "headers=customer", RED)]
yy = max(c1.top + c1.h, c2.top + c2.h) + 44
o.append(note_box(96, yy, 844, "화면 테스트의 가짜 서버는 " + b("토큰을 확인하지 않고", UI) + " 201을 보내요.", UI, 1, 35))
o.append(note_box(980, yy, 844, "API 테스트는 " + b("항상 토큰을 넣어서", API) + " 요청해요. 화면이 토큰을 보내는지는 확인하지 않아요.", API, 2, 35))
o.append(caption(yy + 190, "가짜로 바꾼 상대가 실제와 다르면, 둘 다 통과해도 함께 켤 때 실패해요", 3, size=40))
d.save("faked", o, "두 테스트가 이 문제를 놓친 이유가 코드에 있어요. 왼쪽 화면 테스트는 fetch를 가짜 함수로 바꿨어요. 상품 목록 말고 다른 요청에는 무엇을 보내든 201로 응답해서, 토큰이 없어도 주문에 성공해요. 오른쪽 API 테스트의 customer는 가입하고 로그인까지 마친 고객의 헤더예요. 주문을 보낼 때 테스트가 이 헤더를 직접 넣으니, 항상 로그인한 고객의 요청만 확인하게 돼요. 맡은 쪽만 빠르게 확인하려고 상대를 가짜로 바꾼 것이라 잘못된 테스트는 아니에요. 다만 가짜가 실제와 같은지는 따로 확인해야 해요.")

o = d.page("path", P1, "E2E 테스트는 주문이 거치는 곳을 모두 켜요")
ST = [("브라우저", "버튼, 로그인", UI), ("Vite", "/api를 빼고 전달", UI), ("FastAPI", "토큰, 품절 확인", API), ("PostgreSQL", "저장", DB)]
for k, (h1, t_, c_) in enumerate(ST):
    x = 96 + k * 444
    o.append(f'<div style="position:absolute;left:{x}px;top:216px;width:396px;height:180px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">' + p(f"font-size:38px;font-weight:900;color:{c_}", h1) + p(f"font-size:28px;color:{SUB}", t_) + "</div>")
    if k:
        o.append(arrow(x - 44, 306, x - 6, 306, SUB, None, 5, 16))
for k, (n_, a, z, c_, od) in enumerate((("화면 테스트 8개", 96, 396, UI, 1), ("API 테스트 66개", 984, 1728 + 96 - 984, API, 2), ("E2E 테스트", 96, 1728, OR, 3))):
    o.append(block(a, 460 + k * 116, z, 86, n_, c_, od, 34))
o.append(say(540, 482, "서버의 응답은 가짜로 만들어요", INK, 30, order=1)); o.append(say(96, 598, "화면 대신 테스트가 요청을 보내요", INK, 30, 860, 2, align="right"))
o.append(note_box(96, 850, 1728, "화면에서 데이터베이스까지 모두 실행하는 테스트를 " + b("E2E", OR) + "(End to End) 테스트라고 해요. " + b("가짜로 바꾸는 부분이 없어요", OR) + ".", OR, 4, 37))
d.save("path", o, "주문 버튼을 누르면 요청이 네 곳을 거쳐요. 브라우저가 Vite 개발 서버로 보내면, Vite가 주소에서 /api를 빼고 FastAPI로 전달하고, FastAPI가 데이터베이스에 저장해요. 화면 테스트는 첫 번째만 확인하는데, 실제 브라우저 대신 브라우저를 흉내 낸 jsdom에서 실행해요. API 테스트는 뒤의 두 곳을 확인해요. 네 곳이 서로 맞게 연결됐는지 확인하는 테스트는 아직 없어요. 오늘 만드는 E2E 테스트는 네 곳을 모두 실제로 켜고, Redis도 실제로 써요. Next.js 21강에서는 주문을 파일에 저장하는 앱으로 해 봤고, 오늘은 데이터베이스가 있는 서버를 함께 켜요.")

# ================================================================ part 2
o = d.page("files", P2, "시작 파일을 받고 Playwright를 설치해요")
t1 = T(96, 200, 1100, [("cmd", "cd ~/my-shop"), ("cmd", "npm install -D vitest jsdom @testing-library/react \\"), ("out", "    @testing-library/user-event @testing-library/jest-dom \\"), ("out", "    @playwright/test"), ("cmd", "npx playwright install chromium")], 28, lh=1.55)
o.append(t1.html()); o.append(t1.under(1, 4, "chromium", OR))
o.append(note_box(1250, 230, 574, "마지막 명령은 테스트에 쓸 " + b("브라우저", OR) + "를 내려받아요. 한 번만 하면 돼요.", OR, 1, 34))
o.append(table(96, 540, 1728, [("시작 파일", 760), ("내용", 968)],
               [["my-shop/src", "9강을 마친 화면과, 주문 버튼에 맞춘 테스트 8개"], ["my-shop/src/components/LoginBox.tsx", "로그인 화면. 3파트에서 추가해요"], ["my-shop/src/token.ts", "로그인하고 받은 토큰을 보관해요. 3파트에서 써요"], ["shop-api/e2e_reset.py", "테스트용 데이터베이스를 처음 상태로 되돌려요"]],
               30, 88, attrs=STAGGER(2, 80), mono_cols=(0,), colors={(0, 0): UI, (1, 0): UI, (2, 0): UI, (3, 0): API}))
d.save("files", o, "홈 폴더 아래에 my-shop과 shop-api가 나란히 있어야 해요. 시작 파일의 압축을 풀면 두 폴더에 파일이 들어가요. 화면은 9강을 마친 상태와 같고, React 15강의 테스트가 추가돼 있어요. 9강에서 담기 버튼이 주문 버튼으로 바뀌어서 테스트가 찾는 글자도 주문으로 고쳤어요. LoginBox와 token.ts는 미리 넣어 두었지만 아직 가져다 쓰는 코드가 없어요. 위의 명령은 화면 테스트 도구와 Playwright를 함께 설치해요. Playwright는 코드로 브라우저를 조작하는 도구예요. Next.js 21강에서 브라우저를 이미 받았어도 이 폴더에 설치한 버전에 맞는 브라우저가 필요할 수 있으니 한 번 더 실행해요.", part=("p2", "두 서버를 함께 실행하기"))

o = d.page("twoservers", P2, "설정 파일에 서버 두 개를 적어요")
WS = CONF[CONF.index("export default"):].rstrip()
c1 = ts(96, 190, 1000, WS, "playwright.config.ts", 27, lh=1.43)
o.append(c1.html())
sp, last_ = lspots(c1, [("uv run e2e_reset.py", 3, API), ('npm run dev', 2, UI), ("workers: 1", 1, OR)])
o += sp
o.append(note_box(1150, 230, 674, "테이블을 새로 만든 다음 " + b("shop-api", API) + "를 켜요. " + m("/health", API) + "가 응답할 때까지 기다려요.", API, 1, 34))
o.append(note_box(1150, 480, 674, b("my-shop", UI) + "을 켜요. 테스트는 이 주소로 접속해요.", UI, 2, 34))
o.append(note_box(1150, 660, 674, "테스트를 " + b("한 번에 하나씩", OR) + " 실행해요. 데이터베이스 하나를 함께 쓰기 때문이에요.", OR, 3, 34))
o.append(caption(850, "테스트가 끝나면 두 서버도 꺼져요.<br>터미널은 하나만 쓰면 돼요", last_, size=40, x=1150, w=674))
d.save("twoservers", o, "playwright.config.ts의 아래쪽이에요. webServer에 서버 두 개를 적었어요. cwd는 명령을 실행할 폴더예요. 옆 폴더인 shop-api에서 테이블을 새로 만들고 서버를 켜요. 서버가 준비됐는지는 19강에서 만든 /health로 확인하는데, 이 주소는 데이터베이스에 연결돼야 200을 응답해요. 화면은 평소처럼 npm run dev로 켜요. 9강에서 적은 proxy 설정이 개발 서버에 있기 때문이에요. workers를 1로 적으면 테스트를 하나씩 차례로 실행해요. 동시에 실행하면 한 테스트가 테이블을 비우는 동안 다른 테스트가 주문을 넣을 수 있어요.")

o = d.page("threedb", P2, "테스트용 데이터베이스를 하나 더 만들어요")
for k, (n_, s1, s2, c_) in enumerate((("shop_demo", "실습용", "넣어 둔 주문이 남아 있어요", CLI), ("shop_test", "API 테스트", "테스트가 끝나면 되돌려요", SRV), ("shop_e2e", "E2E 테스트", "테스트마다 테이블을 새로 만들어요", OR))):
    x = 96 + k * 594
    o.append(cyl(x + 60, 200, 420, 190, n_, c_, s1, fs=36, attrs=rise(1) if k == 2 else ""))
    o.append(say(x, 410, s2, INK, 30, 540, 1 if k == 2 else None, align="center"))
t1 = T(96, 490, 1728, [("cmd", SC["createdb"][0]["cmd"])], 30, lh=1.7)
HEADC = CONF[CONF.index("process.loadEnvFile"):CONF.index("\n\nexport")]
c1 = ts(96, 640, 1728, HEADC, "playwright.config.ts 위쪽", 29, lh=1.6)
o += [t1.html(), c1.html(), c1.box(2, 0, '"../shop-api/.env"', API), c1.box(3, None, '"shop_demo", "shop_e2e"', OR), c1.box(3, None, "6379/2", OR)]
o.append(caption(c1.top + c1.h + 30, "비밀번호는 .env에서 읽고, 설정 파일에는 적지 않아요", 4, size=38))
d.save("threedb", o, "실습하며 넣어 둔 주문을 테스트가 지우면 안 돼요. API 테스트는 shop_test에 쓰고 끝나면 ROLLBACK으로 되돌렸어요. E2E 테스트에서는 서버가 주문을 실제로 저장해야 출고 화면에서도 보이니 되돌리는 방법을 쓸 수 없어요. 그래서 지워도 되는 데이터베이스를 하나 더 만들어요. 설정 파일 위쪽 세 줄은 shop-api의 .env를 읽고, 접속 주소에서 데이터베이스 이름만 바꾸고, Redis는 2번 데이터베이스를 쓰게 해요. 여기서 바꾼 환경 변수는 Playwright가 켜는 서버에도 전달돼요. 11강에서 본 것처럼 환경 변수가 .env보다 먼저 적용돼요.")

o = d.page("resetpy", P2, "테스트마다 테이블을 처음 상태로 되돌려요")
RS = CODE["s224/e2e_reset.py"]
c1 = C(96, 190, 1728, RS[RS.index("FILES"):].rstrip(), "e2e_reset.py", 27, lh=1.42)
o.append(c1.html())
sp, last_ = lspots(c1, [('if "dbname=shop_e2e"', 2, RED), ('conn.execute("DROP TABLE', 4, DB), ('sql = "INSERT', 3, UI), ("flushdb", 1, PUR)])
o += sp
o.append(caption(c1.top + c1.h + 24, "데이터베이스 이름이 shop_e2e가 아니면 아무것도 지우지 않아요", last_, size=38))
d.save("resetpy", o, "가운데의 if는 다른 데이터베이스를 지우지 않게 막아요. 데이터베이스 이름이 shop_e2e이고 Redis가 2번일 때만 다음으로 넘어가요. 그다음 사진 테이블을 지우고 SQL 파일 네 개를 차례로 실행해요. 사진 테이블이 상품 테이블을 참조하고 있어서 먼저 지워야 해요. 고객 haneul과 관리자 boss도 미리 넣는데, 비밀번호는 13강처럼 해시로 바꿔서 저장해요. 마지막 줄은 Redis의 2번 데이터베이스를 비워요. 17강에서 상품 목록을 60초 동안 캐시에 저장하게 했으니, 비우지 않으면 앞 테스트의 상품이 나올 수 있어요.")

o = d.page("guard", P2, "직접 실행해도 실습용 데이터는 남아요")
t1 = T(96, 200, 1728, rows("guard", kind="ok"), 32, "~/shop-api", lh=1.7)
t2 = T(96, 440, 1728, [("cmd", "npx playwright test"), ("err", out("busy"))], 28, "~/my-shop · 서버를 켜 둔 채로 실행하면", lh=1.65, min_fs=28)
o += [t1.html(), t2.html(), t1.box(1, 1, "지우지 않았어요", SRV), t2.box(2, None, "already used", RED)]
yy = t2.top + t2.h + 54
o.append(note_box(96, yy, 830, "직접 실행하면 " + m(".env", API) + "의 " + b("shop_demo", CLI) + "에 연결해요. 그래서 지우지 않고 멈췄어요.", CLI, 1, 35))
o.append(note_box(990, yy, 834, "내가 켜 둔 서버는 " + b("shop_demo", CLI) + "를 써요. 그 서버로는 테스트하지 않고 멈춰요.", RED, 2, 35))
o.append(caption(yy + 190, "둘 다 고장이 아니에요. 켜 둔 서버를 끄고 다시 실행해요", 3, size=40))
d.save("guard", o, "shop-api 폴더에서 e2e_reset.py를 직접 실행하면 .env에 적힌 shop_demo를 확인하고 멈춰요. 실습용 데이터를 지우지 않는지 보려고 일부러 실행했어요. 두 번째는 앞으로 자주 볼 메시지예요. fastapi dev나 npm run dev를 켜 둔 채로 테스트를 실행하면 이미 쓰고 있는 주소라고 나와요. reuseExistingServer를 켜라는 안내도 함께 나오지만 켜지 마세요. 켜면 이미 실행 중인 서버로 테스트하는데, 그 서버는 shop_demo를 쓰기 때문에 테스트 주문이 실습용 데이터에 쌓여요. 서버를 끄고 다시 실행하세요.")

o = d.page("first", P2, "상품 네 개가 보이는지 확인하는 첫 테스트")
FS = CODE["v/first.spec.ts"].rstrip()
c1 = ts(96, 196, 1728, FS, "e2e/order.spec.ts", 29, lh=1.55)
t1 = T(96, c1.top + c1.h + 34, 1728, lines("first", ("ok", "✓"), ("ok", "1 passed")), 29, lh=1.6)
o += [c1.html(), t1.html(), c1.box(1, None, 'getByText("4개", { exact: true })', TEST), t1.box(2, None, "1 passed", SRV)]
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 830, b("4개", TEST) + "는 데이터베이스에서 받은 상품의 수예요.", TEST, 1, 34))
o.append(note_box(990, yy, 834, "두 서버를 켜고 끄는 시간까지 " + b(f"{took('first'):.0f}초쯤", SRV) + " 걸려요.", SRV, 2, 34))
d.save("first", o, "가장 짧은 테스트부터 써요. page.goto로 첫 화면을 열고, 4개라는 글자와 가위라는 제목이 보이는지 확인해요. 이 상품은 테스트에 적어 둔 가짜 값이 아니라, shop.sql로 넣은 것을 FastAPI가 읽어서 보낸 거예요. exact는 글자 전체가 같은 것만 찾는 옵션이에요. 없으면 14개나 4개월도 찾아요. toBeVisible은 글자가 나타날 때까지 최대 5초 동안 다시 확인해요. 실제 출력에는 [WebServer]로 시작하는 서버 기록도 함께 나와요. 원인을 찾을 때 이 줄을 봐요.")

o = d.page("vitestpick", P2, "Vitest가 Playwright 테스트까지 실행해요")
t1 = T(96, 200, 1728, lines("vitest_e2e", ("err", "FAIL"), ("err", "Error: Playwright Test did not expect"), ("dim", "…")), 28, lh=1.65)
VC = CODE["end/vite.config.ts"]
c1 = ts(96, t1.top + t1.h + 36, 1100, VC[VC.index("  test: {"):VC.index("\n});")], "vite.config.ts", 29, lh=1.55)
o += [t1.html(), c1.html(), t1.box(1, None, "e2e/order.spec.ts", RED), c1.box(2, None, 'include: ["src/**/*.test.tsx"]', SRV)]
o.append(note_box(1250, c1.top + 40, 574, "Vitest는 이름에 " + m(".spec", RED) + "이나 " + m(".test", RED) + "가 들어간 파일을 모두 실행해요.", RED, 1, 33))
o.append(note_box(1250, c1.top + 220, 574, "화면 테스트는 " + m("src", UI) + " 안에서만 찾도록 적어요.", SRV, 2, 33))
o.append(caption(c1.top + c1.h + 50, "npx vitest run은 화면 테스트, npx playwright test는 E2E 테스트만 실행해요", 3, size=40))
d.save("vitestpick", o, "e2e 폴더를 만든 뒤에 화면 테스트를 실행하면 갑자기 실패해요. Vitest가 파일 이름만 보고 Playwright의 테스트 파일까지 실행했기 때문이에요. 두 도구에 모두 test라는 함수가 있지만 서로 다른 함수예요. vite.config.ts의 test에 include 한 줄을 추가해서 src 안의 .test.tsx 파일만 찾게 하면 다시 여덟 개가 통과해요. Next.js 21강에서는 Vitest를 설치하지 않아서 이 문제가 없었어요.")

# ================================================================ part 3
o = d.page("testfirst", P3, "고객이 하는 일을 테스트로 먼저 적어요")
c2 = ts(96, 200, 1728, CODE["v/order"].rstrip(), "e2e/order.spec.ts", 32, lh=1.65)
o.append(c2.html())
for k, (n_, t_, c_) in enumerate((('login(page, "haneul")', "이름과 비밀번호로 로그인해요", UI), ('productCard(page, "필통")', "필통 카드의 주문 버튼을 눌러요", UI), ("1번 주문을 받았어요", "주문 번호가 나오면 통과예요", TEST))):
    o.append(c2.box(k + 1, None, n_, c_))
    o.append(note_box(96 + k * 594, c2.top + c2.h + 60, 540, b(t_, c_), c_, k + 1, 34))
o.append(caption(c2.top + c2.h + 210, "화면을 아직 고치지 않았으니 지금은 실패해야 해요", 4, size=42))
d.save("testfirst", o, "화면을 고치기 전에 테스트부터 써요. 첫 화면을 열고, 로그인하고, 필통의 주문 버튼을 누르고, 1번 주문을 받았어요라는 메시지를 기다려요. 고객이 하는 순서 그대로예요. login과 productCard는 다음 쪽에서 만드는 함수예요. 아직 화면에 로그인하는 곳이 없으니 이 테스트는 실패해야 해요. 지금까지는 기능을 만든 다음에 테스트를 추가했는데, 오늘은 순서를 바꿔서 이 테스트가 통과할 때까지 화면을 고쳐요.", part=("p3", "테스트부터 쓰고 로그인 추가하기"))

o = d.page("helpers", P3, "초기화와 로그인을 함수로 만들어요")
LG = SPEC[:SPEC.index('test("데이터베이스')].rstrip()
c1 = ts(96, 186, 1100, LG, "e2e/order.spec.ts", 24, lh=1.42)
o.append(c1.html())
sp, last_ = lspots(c1, [("test.beforeEach", 3, DB), ("async function login", 6, UI), ("function productCard", 4, TEST)])
o += sp
o.append(note_box(1250, 220, 574, "테스트마다 먼저 " + b("테이블을 되돌려요", DB) + ". 옆 폴더의 파이썬 파일을 실행해요.", DB, 1, 33))
o.append(note_box(1250, 420, 574, "라벨이 " + b("이름", UI) + "과 " + b("비밀번호", UI) + "인 입력란에 값을 넣어요.", UI, 2, 33))
o.append(note_box(1250, 610, 574, "주문 버튼이 상품마다 있어서 " + b("어느 카드", TEST) + "인지 먼저 골라요.", TEST, 3, 33))
o.append(note_box(1250, 800, 574, "맨 위 네 줄은 아래에서 쓸 " + b("도구와 값", INK) + "이에요. 첫 테스트의 import 줄을 이 코드로 바꿔요.", SUB, last_, 33))
d.save("helpers", o, "앞 쪽의 테스트에서 호출한 두 함수와 준비 코드예요. beforeEach에 적은 함수는 테스트를 하나 실행할 때마다 먼저 실행돼요. execSync는 터미널 명령을 실행하고 끝날 때까지 기다리는 Node의 함수예요. cwd에 적은 옆 폴더 shop-api에서 실행해요. login은 라벨의 글자로 입력란을 찾아 값을 넣고, 어서 오세요라는 인사가 나올 때까지 기다려요. 기다리지 않으면 토큰을 받기 전에 주문 버튼을 누를 수 있어요. productCard는 필통이라는 제목이 들어 있는 div를 찾아요. 카드를 감싼 div가 여러 겹이라 가장 안쪽인 마지막 것을 골라요. 카드를 고르지 않으면 주문 버튼이 세 개나 있어서 어느 것을 누를지 정할 수 없다는 오류가 나요. Next.js 21강에서 본 strict mode예요.")

o = d.page("nofield", P3, "이름 입력란을 찾지 못해서 실패해요")
t1 = T(96, 200, 1728, lines("no_login", ("err", "✘"), ("dim", "…"), ("err", "locator.fill"), ("out", "waiting for getByLabel"), ("dim", "…"), ("out", "> 12 |"), ("err", "1 failed")), 30, lh=1.65)
o += [t1.html(), t1.box(1, None, "waiting for getByLabel('이름')", RED), t1.box(2, None, "(30.0s)", OR)]
yy = t1.top + t1.h + 54
o.append(note_box(96, yy, 830, "이름 입력란이 나타나기를 " + b("30초 동안", OR) + " 기다리다가 실패했어요.", OR, 2, 36))
o.append(note_box(990, yy, 834, "예상한 실패예요. 화면에 " + b("로그인하는 곳이 아직 없어요", UI) + ".", UI, 3, 36))
o.append(caption(yy + 180, "다음에 만들 것은 로그인 화면이에요", 4, size=42))
d.save("nofield", o, "테스트를 실행하면 이름이라는 라벨이 붙은 입력란을 기다리다가 멈춰요. 고객도 로그인할 곳을 찾지 못하는 상태예요. fill처럼 값을 넣거나 누르는 동작은 테스트 하나의 제한 시간인 30초를 다 쓸 때까지 기다리고, expect는 5초까지 기다려요. 로그인 기능이 없을 때 이 테스트가 정말 실패하는지 확인하려고 화면을 고치기 전에 실행했어요. 처음부터 통과하는 테스트는 무엇을 확인하는지 알기 어려워요. 첫 테스트는 빼고 이 테스트만 실행한 결과예요.")

o = d.page("loginbox", P3, "LoginBox를 화면에 추가해요")
LB = CODE["end/src/components/LoginBox.tsx"] if "end/src/components/LoginBox.tsx" in CODE else CODE["start/src/components/LoginBox.tsx"]
HL = LB[LB.index("  async function handleLogin"):LB.index("  if (name)")].rstrip()
c1 = ts(96, 190, 1040, "\n".join(l[2:] for l in HL.split("\n")), "LoginBox.tsx", 25, "my-shop › src › components", lh=1.36)
o.append(c1.html())
o += [c1.box(1, None, "new URLSearchParams({ username, password })", OR), c1.box(2, None, "saveToken(data.access_token)", SRV)]
s_, h_ = shot("login", 1180, 190, 644, (180, 420, 1340, 960))
o.append(s_)
o.append(note_box(1180, 190 + h_ + 40, 644, "13강의 " + m("/token", API) + "은 JSON 대신 " + b("폼 형식", OR) + "으로 받아요.", OR, 1, 33))
o.append(note_box(1180, 190 + h_ + 190, 644, "받은 토큰은 " + m("token.ts", SRV) + "에 저장해요.", SRV, 2, 33))
c2 = ts(1180, 190 + h_ + 290, 644, "<LoginBox />\n<ProductList onAdd={handleAdd} />", "App.tsx", 27, "src")
o.append(f'<div{rise(3)} style="position:absolute;left:0;top:0">{c2.html()}</div>')
d.save("loginbox", o, "받아 둔 LoginBox를 App.tsx의 상품 목록 위에 추가해요. import 한 줄과 태그 한 줄이면 돼요. LoginBox의 코드에서는 두 곳을 봐요. 첫째는 요청 형식이에요. 13강의 로그인은 OAuth2PasswordRequestForm을 써서 JSON 대신 폼 형식으로 받아요. body에 URLSearchParams를 넣으면 브라우저가 폼 형식으로 보내요. 비밀번호가 틀리면 서버가 보낸 이름이나 비밀번호가 달라요라는 메시지를 그대로 보여 줘요. 둘째는 로그인에 성공했을 때예요. 받은 토큰을 token.ts에 저장하고 이름을 화면에 보여 줘요.")

o = d.page("header", P3, "주문할 때 토큰을 함께 보내요")
c1 = ts(96, 196, 1728, CODE["start/src/token.ts"].rstrip(), "token.ts", 25, "my-shop › src", lh=1.38)
MC = CODE["end/src/components/ProductCard.tsx"]
FE = MC[MC.index('      const res = await fetch("/api/orders"'):MC.index("        body: JSON")] + "        // …\n      });\n      // …\n" + MC[MC.index("      if (!res.ok) {"):MC.index("      setMessage(`")].rstrip()
c2 = ts(96, c1.top + c1.h + 30, 1728, "\n".join(l[6:] for l in FE.split("\n")), "ProductCard.tsx", 24, "my-shop › src › components", lh=1.3)
o += [c1.html(), c2.html(), c1.box(1, None, "Authorization: `Bearer ${token}`", SRV), c2.box(2, None, "...authHeader()", SRV), c2.box(3, None, "로그인하고 주문해 주세요", UI)]
d.save("header", o, "token.ts는 토큰을 변수 하나에 저장해요. authHeader를 호출하면 토큰이 있을 때는 Authorization 헤더를, 없을 때는 빈 객체를 반환해요. ProductCard에서는 headers 안에 점 세 개를 붙여 그 객체를 펼쳐 넣어요. 객체를 펼쳐서 합치는 문법은 React 10강에서 장바구니를 고칠 때 썼어요. 응답이 401이면 Not authenticated라는 영어 대신 로그인하고 주문해 주세요라고 안내하고, 품절 같은 나머지 오류는 서버가 보낸 메시지를 그대로 보여 줘요.")

o = d.page("forgot", P3, "토큰을 빠뜨리면 주문이 401로 거절돼요")
t1 = T(96, 200, 1728, lines("no_header", ("out", "POST /token 200"), ("err", "POST /orders 401"), ("err", "✘"), ("dim", "…"), ("out", "Locator:"), ("err", "element(s) not found"), ("dim", "…"), ("err", "1 failed")), 27, "LoginBox만 추가하고 ProductCard는 그대로 둔 상태", lh=1.62)
o += [t1.html(), t1.box(1, None, "POST /token 200", SRV), t1.box(2, None, "POST /orders 401", RED)]
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "로그인에 성공해서 " + b("토큰을 받았어요", SRV) + ".", SRV, 1, 36))
o.append(note_box(990, yy, 834, "받은 토큰을 " + b("보내지 않아서", RED) + " 주문이 거절됐어요.", RED, 2, 36))
o.append(caption(yy + 150, "서버 기록 두 줄로 어느 요청이 실패했는지 알 수 있어요", 3, size=42))
d.save("forgot", o, "LoginBox만 추가하고 ProductCard 고치는 것을 빠뜨린 상태로 실행했어요. 화면에는 haneul 님, 어서 오세요가 나와서 눈으로 보면 다 된 것 같지만, 테스트는 주문 번호를 기다리다가 실패해요. 출력에 섞여 나오는 [WebServer] 줄을 보면 토큰 요청은 200이고 주문은 401이에요. 토큰을 받는 데까지는 성공했으니 고칠 곳은 주문을 보내는 코드예요. 첫 테스트는 빼고 이 테스트만 실행한 결과예요.")

o = d.page("orderok", P3, "토큰을 보내면 주문이 저장돼요")
t1 = T(96, 200, 1040, lines("order_ok", ("out", "POST /token 200"), ("ok", "POST /orders 201"), ("ok", "✓"), ("ok", "1 passed")), 26, lh=1.75)
s_, h_ = shot("ordered", 1180, 200, 644, url="localhost:5173")
o += [t1.html(), s_, t1.box(1, None, "201", SRV)]
yy = max(t1.top + t1.h, 200 + h_) + 60
o.append(note_box(96, yy, 830, "화면, Vite, FastAPI, PostgreSQL을 " + b("모두 거친", SRV) + " 주문이에요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, "테이블을 새로 만들어서 몇 번을 실행해도 " + b("1번 주문", TEST) + "이에요.", TEST, 2, 36))
o.append(caption(yy + 180, "먼저 써 둔 테스트가 통과했으니 로그인 기능은 완성이에요", 3, size=42))
d.save("orderok", o, "ProductCard까지 고치고 다시 실행하면 통과해요. 주문 요청이 201을 받았고 화면에 1번 주문을 받았어요가 나왔어요. 4쪽에서 거절되던 그 주문이에요. beforeEach가 테이블을 새로 만들어서 주문 번호는 항상 1번부터 시작해요. 테이블을 비우지 않으면 앞 테스트가 넣은 주문이 남아서, 다음 테스트의 주문은 2번이 되고 테스트가 실패해요. Next.js 21강에서 주문 파일로 겪은 문제와 같아요. 왼쪽은 첫 테스트를 빼고 이 테스트만 실행한 결과예요.")

o = d.page("reload", P3, "새로고침하면 로그인이 풀려요")
RL = [("await login(page, \"haneul\");", ""), ("await page.reload();", ""), ("await expect(page.getByText(\"haneul 님, 어서 오세요\")).toBeVisible();", "")]
c1 = ts(96, 200, 1728, "\n".join(a for a, _ in RL), "해 보기 · 새로고침한 뒤에도 로그인이 유지되는지 확인", 29, lh=1.6)
t1 = T(96, c1.top + c1.h + 30, 1728, lines("reload", ("err", "✘"), ("out", "Locator:"), ("err", "element(s) not found")), 28, lh=1.6)
o += [c1.html(), t1.html(), c1.box(1, 1, "page.reload()", OR), t1.box(1, None, "✘", RED)]
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 830, "토큰이 " + b("자바스크립트 변수", UI) + "에 있어서, 새로고침하면 사라져요.", UI, 2, 35))
o.append(note_box(990, yy, 834, "오늘은 이대로 둬요. " + b("다시 로그인하면 되고", SRV) + ", 토큰이 브라우저에 남지 않아요.", SRV, 3, 35))
o.append(caption(yy + 180, "오늘 만드는 화면에서는 고장이 아니에요", 4, size=40))
d.save("reload", o, "새로고침한 다음에도 로그인이 유지되는지 확인하는 테스트를 써 봤더니 실패해요. 토큰을 변수에만 저장해서 화면을 다시 열면 사라져요. 브라우저가 값을 보관하는 localStorage에 저장하면 유지되지만, 화면에 몰래 들어온 악성 스크립트가 토큰을 읽어 갈 수 있어요. 로그인을 유지해야 하면 서버가 토큰을 쿠키에 담아 보내는 방법을 많이 쓰고, Next.js 20강에서 그렇게 만들었어요. 우리 문구는 주문할 때 한 번 로그인하면 되니 변수로 충분해요. 지금 앱의 동작과 맞지 않는 테스트이니 실행해 보고 지우세요.")

# ================================================================ part 4
KT = block_of('test("고객의 주문이')
o = d.page("twopeople", P4, "고객의 주문은 출고 화면에도 나와야 해요")
s1, h1 = shot("ordered", 96, 240, 700, url="고객 · localhost:5173")
s2, h2 = shot("packing", 1000, 240, 824, (60, 40, 1460, 500), url="출고 · localhost:8000/packing")
o += [s1, s2, arrow(812, 400, 984, 400, SRV, 1, 8, 26), say(800, 330, "1초쯤 뒤", SRV, 30, 196, 1, align="center")]
yy = 240 + max(h1, h2) + 60
o.append(note_box(96, yy, 830, "고객은 " + b("필통을 주문", UI) + "하고 번호를 받아요.", UI, 1, 36))
o.append(note_box(990, yy, 834, "출고 화면에 " + b("같은 번호의 주문", SRV) + "이 나와야 상품을 보낼 수 있어요.", SRV, 1, 36))
o.append(caption(yy + 170, "고객 화면만 확인하면 출고 화면에 나왔는지 알 수 없어요", 2, size=42))
d.save("twopeople", o, "고객이 주문 번호를 받아도 출고 담당자가 그 주문을 보지 못하면 상품을 보낼 수 없어요. 16강에서 만든 출고 화면에는 서버가 새 주문을 계속 보내요. 고객과 출고 담당자는 서로 다른 컴퓨터에서 다른 계정으로 로그인하고, 보는 화면도 달라요. 고객 화면은 React 앱이고, 출고 화면은 FastAPI가 보내는 packing.html이에요. 이 두 화면을 테스트 하나에서 함께 열어요.", part=("p4", "고객 화면과 출고 화면 확인하기"))

o = d.page("kitchencode", P4, "테스트 하나에서 브라우저 두 개를 열어요")
c1 = ts(96, 186, 1140, KT, "e2e/order.spec.ts", 24, lh=1.33)
o.append(c1.html())
sp, last_ = lspots(c1, [("const packing = await browser.newPage()", 6, SRV), ('await page.goto("/")', 4, UI), ("1번 주문 · 상품 3번 1개", 3, TEST)])
o += sp
o.append(note_box(1290, 236, 534, b("출고 화면부터", SRV) + " 열어요. 관리자로 로그인하고 안내가 나올 때까지 기다려요.", SRV, 1, 32))
o.append(note_box(1290, 470, 534, b("고객", UI) + "이 로그인하고 필통을 주문해요.", UI, 2, 32))
o.append(note_box(1290, 640, 534, "출고 화면에 주문이 " + b("나오는지", TEST) + ", 완료를 누르면 " + b("사라지는지", TEST) + " 확인해요.", TEST, 3, 32))
o.append(caption(c1.top + c1.h + 26, "browser.newPage()는 로그인 정보가 없는 새 브라우저를 열어요", last_, size=36))
d.save("kitchencode", o, "page는 Playwright가 열어 주는 고객 화면이에요. browser.newPage로 하나를 더 열어 출고 화면으로 써요. 새로 연 브라우저에는 쿠키나 저장된 값이 없어서 두 사람의 로그인이 섞이지 않아요. 출고 화면의 입력란에는 라벨이 없고 안내 글자만 있어서 getByPlaceholder로 찾아요. 로그인한 다음에는 새 주문을 기다려요라는 안내가 나올 때까지 기다렸다가 고객 화면으로 넘어가요. toHaveCount(0)은 그 글자가 하나도 없을 때까지 기다리는 확인이라, 주문이 사라졌는지 볼 때 써요. 따로 연 출고 화면은 끝날 때 직접 닫아요.")

o = d.page("sequence", P4, "두 화면이 2초 동안 주고받은 요청")
XS = {"출고": 260, "고객": 700, "FastAPI": 1180, "DB": 1640}
for n_, x in XS.items():
    o.append(lane(x, 186, 250, {"출고": "출고 화면", "고객": "고객 화면", "DB": "PostgreSQL"}.get(n_, n_), {"출고": SRV, "고객": UI, "FastAPI": API, "DB": DB}[n_])); o.append(vline(x, 264, 800))
o.append(step_on(260, 1172, 330, "GET /packing/orders · 연결한 채 대기", SRV, 1))
o.append(step_on(700, 1172, 420, "POST /orders", UI, 2)); o.append(step_on(1180, 1632, 420, "INSERT", DB, 2))
o.append(step_on(1172, 708, 510, "201 · 1번", UI, 2))
o.append(step_on(1180, 1632, 600, "1초마다 새 주문 조회", DB, 3)); o.append(step_on(1172, 268, 600, "1번 주문 · 상품 3번", SRV, 3))
o.append(step_on(260, 1172, 700, "PATCH /orders/1 · 완료", SRV, 4)); o.append(step_on(1180, 1632, 700, "UPDATE", DB, 4))
r_ = lines("packing", ("ok", "✓"), ("ok", "1 passed"))
t1 = T(96, 826, 1728, r_, 26, lh=1.5)
o.append(f'<div{rise(5)} style="position:absolute;left:0;top:0">{t1.html()}</div>')
d.save("sequence", o, "방금 테스트가 실행되는 동안 오간 요청이에요. 출고 화면은 먼저 연결해 두고 기다려요. 16강에서 배운 SSE예요. 서버가 10초마다 응답을 끝내면 화면이 1초 쉬고 다시 연결해요. 고객이 주문하면 데이터베이스에 저장되고 고객은 바로 번호를 받아요. 서버는 1초마다 새 주문을 조회해서 출고 화면에 보내니, 보통 1초 안팎이면 나와요. toBeVisible이 나타날 때까지 기다리기 때문에 테스트에 1초를 쉬라고 적지 않았어요. 마지막으로 출고 화면에서 완료를 누르면 상태가 바뀌고 그 주문이 사라져요. 출고 화면은 데이터베이스에 저장된 주문만 읽어서, 주문이 저장되지 않으면 이 테스트는 실패해요.")

# ================================================================ part 5
o = d.page("coffee", P5, "문구 버튼을 누르면 상품이 모두 사라져요")
s_, h_ = shot("note", 96, 196, 760, (320, 520, 1200, 1200), url="localhost:5173")
o.append(s_)
t1 = T(900, 196, 924, lines("note", ("err", "✘"), ("out", "Locator:"), ("err", "element(s) not found")), 27, "E2E: 문구를 누르면 문구만 남아요", lh=1.7)
o += [t1.html(), t1.box(1, None, "'필통'", RED)]
yy = t1.top + t1.h + 40
t2 = T(900, yy, 924, lines("unit", ("ok", "✓ src/App.test"), ("ok", "Tests  8 passed")), 27, "화면 테스트", lh=1.7)
o += [t2.html(), t2.box(2, None, "8 passed", SRV)]
yy = t2.top + t2.h + 50
o.append(note_box(900, yy, 924, "화면 테스트에도 분류 버튼을 누르는 테스트가 있지만 " + b("통과해요", SRV) + ".", SRV, 2, 35))
o.append(caption(yy + 160, "두 테스트가 받은 상품이 달라요", 3, size=42, x=900, w=924))
d.save("coffee", o, "주문이 되니 다른 버튼도 눌러 봐요. 문구를 누르면 찾는 상품이 없어요가 나와요. 9강에서 이미 본 문제인데, 그때는 전체를 선택한 채로 두고 넘어갔어요. E2E 테스트로 쓰면 필통이 보이지 않아서 실패해요. 화면 테스트에도 분류 버튼을 누르고 상품이 한 개로 줄어드는지 확인하는 테스트가 있는데, 이 테스트는 통과해요. 코드와 버튼은 같고, 테스트가 받은 상품 데이터만 달라요.", part=("p5", "가짜 응답과 실제 응답 맞추기"))

o = d.page("fakereal", P5, "가짜 응답에만 분류가 들어 있어요")
F1 = FAKE[FAKE.index("const products"):FAKE.index("const saved")].rstrip()
c1 = ts(96, 200, 1728, F1, "App.test.tsx · 테스트에 적은 가짜 응답", 28, "my-shop › src", lh=1.55)
import json as _j
real = _j.loads(out("products"))
t1 = T(96, c1.top + c1.h + 34, 1728, [("cmd", "curl localhost:8000/products")] + [("out", ("[" if k == 0 else " ") + _j.dumps(r_, ensure_ascii=False) + ("]" if k == 3 else ",")) for k, r_ in enumerate(real)], 28, "실제 서버의 응답", lh=1.55)
o += [c1.html(), t1.html(), c1.box(1, 1, 'category: "문구"', RED), c1.box(1, 3, 'category: "소품"', RED)]
o.append(note_box(96, t1.top + t1.h + 44, 1728, "8강에서 데이터베이스로 옮길 때 " + b("분류 열은 만들지 않았어요", DB) + ". 화면 테스트의 가짜 응답은 그전에 쓰던 " + m("products.json", UI) + "의 형식 그대로예요.", RED, 2, 35))
d.save("fakereal", o, "위는 테스트에 직접 적은 상품이고 문구, 소품이라는 분류가 있어요. 아래는 실제 서버가 보낸 상품인데 분류가 없어요. FastAPI를 연결하기 전에 화면이 읽던 products.json에는 분류가 있었지만, 8강에서 데이터베이스 테이블을 만들 때는 넣지 않았어요. 서버의 응답은 바뀌었는데 테스트의 가짜 응답은 예전 형식 그대로 남은 거예요. 화면 테스트는 이 가짜 응답만 받으니, 두 형식이 달라진 뒤에도 계속 여덟 개가 모두 통과했어요. 실제 응답은 읽기 쉽게 상품마다 줄을 나눠 적었어요.")

o = d.page("realunit", P5, "가짜 응답을 실제 응답과 같게 고쳐요")
F2 = CODE["v/App.test.tsx"]; F2 = F2[F2.index("const products"):F2.index("const saved")].rstrip()
c1 = ts(96, 196, 1728, F2, "App.test.tsx", 28, "my-shop › src", lh=1.4)
t1 = T(96, c1.top + c1.h + 26, 1728, lines("unit_real", ("ok", "주문하면 주문 번호가"), ("dim", "…"), ("err", "× 조건 지우기"), ("err", "Tests  1 failed")), 27, lh=1.45)
o += [c1.html(), t1.html(), t1.box(1, None, "조건 지우기를 누르면 처음 목록으로 돌아가요", RED)]
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 830, "이제 화면 테스트도 " + b("1초 만에", SRV) + " 같은 문제를 찾아요.", SRV, 1, 35))
o.append(note_box(990, yy, 834, "가짜 응답에는 " + m("curl", API) + "로 받은 " + b("실제 응답", API) + "을 붙여 넣어요.", API, 2, 35))
o.append(caption(yy + 160, "E2E 테스트로 찾은 문제는 빠른 화면 테스트에도 추가해요", 3, size=40))
d.save("realunit", o, "가짜 상품에서 분류를 지워 실제 응답과 같은 형식으로 고쳤어요. 그러자 화면 테스트 하나가 실패해요. 소품 버튼을 누르면 한 개가 남아야 하는데 하나도 남지 않아요. 고객이 화면에서 겪는 문제를 이제 서버를 켜지 않고도 1초 만에 찾아요. E2E 테스트로 찾은 문제를 화면 테스트에도 추가해 두면, 같은 문제가 다시 생겼을 때 더 빨리 알 수 있어요. 가짜 응답을 새로 만들 때는 실제 서버의 응답을 받아서 붙여 넣고, 서버의 응답 형식이 바뀌면 가짜 응답도 함께 고쳐요.")

o = d.page("fixui", P5, "분류가 없으면 분류 버튼을 숨겨요")
ML = CODE["end/src/components/ProductList.tsx"].split("\n")
i_ = next(k for k, l in enumerate(ML) if "hasCategory && (" in l)
c1 = ts(96, 196, 1100, "\n".join([next(l for l in ML if "const hasCategory" in l).strip(), "// …"] + [l[6:] for l in ML[i_:i_ + 13]]), "ProductList.tsx", 24, "my-shop › src › components", lh=1.36)
o += [c1.html(), c1.box(1, 0, "products.some((p) => p.category)", SRV), c1.box(2, 2, "hasCategory", SRV)]
o.append(note_box(1250, 220, 574, "분류가 있는 상품이 " + b("하나라도", SRV) + " 있는지 확인해요.", SRV, 1, 34))
o.append(note_box(1250, 390, 574, "없으면 분류 버튼을 " + b("모두", SRV) + " 숨겨요. 테스트도 분류 대신 " + b("품절 빼기", TEST) + "를 눌러요.", SRV, 2, 34))
o.append(note_box(1250, 600, 574, m("Product", UI) + "의 " + m("category", UI) + "에도 물음표를 붙여요. 값이 없을 수도 있다는 뜻이에요.", UI, 3, 34))
t1 = T(96, c1.top + c1.h + 34, 1728, [("cmd", "npx vitest run"), ("ok", next(l for l in out("unit_end").split("\n") if "Tests  " in l))], 28, lh=1.55)
o.append(f'<div{rise(4)} style="position:absolute;left:0;top:0">{t1.html()}</div>')
d.save("fixui", o, "데이터베이스에 분류 열을 만들어도 되고, 분류가 없을 때 버튼을 숨겨도 돼요. 오늘은 화면만 고쳐요. some은 조건에 맞는 값이 하나라도 있으면 true를 반환하는 배열 함수예요. 분류가 있는 상품이 하나도 없으면 분류 버튼을 그리지 않아요. 나중에 서버가 분류를 보내면 버튼이 다시 나와요. 조건 지우기 테스트는 분류 버튼 대신 품절 빼기를 켰다가 지우는 것으로 바꿔요. 첫 E2E 테스트에는 문구 버튼이 없는지 확인하는 한 줄을 추가해요.")

o = d.page("soldout", P5, "화면을 보는 사이에 품절된 상품 주문하기")
SO = block_of('test("보는 사이에')
c1 = ts(96, 190, 1120, SO, "e2e/order.spec.ts", 25, lh=1.38)
o.append(c1.html())
sp, last_ = lspots(c1, [('await login(page, "haneul")', 1, UI), ("const form", 7, SRV), ('productCard(page, "스프링노트")', 2, TEST)])
o += sp
s_, h_ = shot("soldout", 1262, 200, 562, url="localhost:5173")
o.append(f'<div{rise(3)} style="position:absolute;left:0;top:0">{s_}</div>')
yy = max(c1.top + c1.h, 200 + h_) + 36
o.append(note_box(96, yy, 830, "고객 화면에는 아직 " + b("주문 버튼", UI) + "이 있어요. 그사이 " + b("API에 요청해 품절", SRV) + "로 바꿔요.", SRV, 2, 34))
o.append(note_box(990, yy, 834, "주문 버튼을 누르면 서버가 거절하고 " + b("이유가 화면에", TEST) + " 나와요.", TEST, 3, 34))
d.save("soldout", o, "고객이 상품 목록을 보는 사이에 마지막 한 개가 팔릴 수 있어요. 손으로 확인하려면 창 두 개를 열고 순서를 맞춰야 해서 번거로워요. 테스트에서는 고객 화면을 열어 둔 채로 request로 관리자의 요청을 보내 스프링노트를 품절로 바꿔요. request는 화면 없이 API에 바로 요청하는 도구라서, 준비 단계까지 화면을 눌러 가며 할 필요가 없어요. 품절로 바꾼 요청이 200인지는 꼭 확인해요. 확인하지 않으면 준비가 실패했을 때 엉뚱한 줄에서 테스트가 실패해요. 그다음 고객이 주문을 누르면 서버가 400으로 거절하고 화면에 스프링노트 상품은 품절이에요가 나와요.")

# ================================================================ part 6
o = d.page("lost", P6, "주문 번호는 받았는데 출고 화면에는 없어요")
t1 = T(96, 196, 1728, lines("e2e_commit", ("ok", "✓  2"), ("dim", "rolling back returned connection"), ("out", "POST /orders 201"), ("err", "✘  3"), ("dim", "…"), ("out", '> 49 |' if '> 49 |' in out("e2e_commit") else "> 5"), ("dim", "…")), 27, "동료가 db.py를 고친 뒤", lh=1.5)
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", "uv run pytest -q"), ("ok", out("api_commit").split("\n")[-1])], 27, "~/shop-api", lh=1.5)
o += [t1.html(), t2.html(), t1.box(1, None, "201", OR), t1.box(1, None, "packing.getByText", RED), t2.box(2, None, "66 passed", SRV)]
yy = t2.top + t2.h + 46
o.append(note_box(96, yy, 830, "고객은 " + b("201과 1번", OR) + "을 받았지만, 출고 화면은 5초를 기다려도 비어 있어요.", RED, 1, 35))
o.append(note_box(990, yy, 834, "같은 코드인데 API 테스트 66개는 " + b("모두 통과", SRV) + "해요.", SRV, 2, 35))
o.append(caption(yy + 150, "서버는 주문을 받았다고 응답했지만 저장하지 않았어요", 3, size=42))
d.save("lost", o, "동료가 데이터베이스 연결 코드를 고친 뒤 E2E 테스트를 실행하니 고객의 주문이 출고 화면에 나오지 않아요. 서버 기록에서 주문은 201이고, 바로 위에 WARNING이 한 줄 있어요. 반납된 연결에서 하던 일을 취소했다는 뜻이고, 다음 쪽에서 자세히 봐요. 고객은 1번 주문을 받았어요라는 메시지까지 봤으니 상품을 기다리지만, 출고 담당자는 주문이 있는 줄도 몰라요. 그런데 API 테스트는 예순여섯 개가 모두 통과해요. 23강에서 만든 자동 검사도 통과해서 병합까지 돼요. 일부러 고장 낸 코드로 실행한 결과예요.", part=("p6", "실패 원인 찾기"))

o = d.page("commit", P6, "COMMIT하지 않고 연결을 반납했어요")
BADDB = part_of(CODE["fault/commit"], "def get_conn")
OKDB = part_of(step_file("s217", "db.py"), "def get_conn")
c1 = C(96, 196, 844, OKDB, "db.py · 원래", 27, lh=1.55)
c2 = C(980, 196, 844, BADDB, "db.py · 고친 뒤", 27, lh=1.55)
o += [c1.html(), c2.html(), c1.box(1, 1, "with connect() as conn", SRV), c2.box(2, None, "pool.putconn(conn)", RED)]
yy = max(c1.top + c1.h, c2.top + c2.h) + 40
o.append(note_box(96, yy, 844, b("with", SRV) + "는 끝날 때 " + b("COMMIT", SRV) + "까지 해요. 그래야 다른 연결에서도 주문이 보여요.", SRV, 1, 34))
o.append(note_box(980, yy, 844, "COMMIT 없이 반납하면 INSERT한 주문이 " + b("취소", RED) + "돼요.", RED, 2, 34))
c3 = C(96, yy + 150, 844, "app.dependency_overrides[get_conn] = get_test_conn", "conftest.py", 27)
o.append(f'<div{rise(3)} style="position:absolute;left:0;top:0">{c3.html()}</div>')
o.append(note_box(980, yy + 180, 844, "API 테스트는 " + m("get_conn", OR) + "을 " + b("다른 함수로 바꿔 두고", OR) + " 실행해요. 고장 난 함수는 호출하지 않아요.", OR, 3, 34))
d.save("commit", o, "원인은 db.py에 있어요. 원래 코드는 with로 연결을 빌렸고, with는 블록이 끝날 때 COMMIT을 한 뒤 연결을 풀에 반납해요. 동료는 빌리고 반납하는 코드를 직접 적으면서 COMMIT을 빠뜨렸어요. COMMIT하지 않은 연결을 반납하면 풀은 그 연결에서 하던 일을 취소해요. 앞 쪽의 WARNING이 그 뜻이고, 그래서 번호까지 받은 주문이 사라졌어요. API 테스트는 12강에서 get_conn을 테스트용 함수로 바꿔 두었기 때문에 고장 난 함수를 실행하지 않아요. 게다가 연결 하나로 주문을 넣고 읽어서, 저장하지 않은 주문도 그대로 보여요. E2E 테스트는 아무것도 바꾸지 않으니 이 고장을 찾아요.")

o = d.page("trace", P6, "실패 기록을 열어 상태 코드를 확인해요")
s_, h_ = shot("trace", 96, 190, 960, (0, 330, 3000, 1720))
z_, zh = shot("trace", 96, 190 + h_ + 30, 1180, (0, 1512, 1000, 1692))
o += [s_, z_]
k_ = 1180 / 1000
o.append(box(1, 96, round(190 + h_ + 30 + (1630 - 1512) * k_) - 2, 1180, round(56 * k_) + 4, RED, 4, 4))
o.append(note_box(1110, 210, 714, "실패하면 " + b("그 순간의 화면", UI) + "과 요청 목록이 파일로 남아요.", UI, None, 34))
o.append(note_box(1110, 400, 714, "맨 아래 " + b("Network", RED) + "를 확대하면 orders가 " + b("401", RED) + "이에요.", RED, 1, 34))
yy = 190 + h_ + 30 + zh + 26
t1 = T(96, yy, 1728, [("cmd", "npx playwright show-trace test-results/…/trace.zip")], 28, lh=1.6)
o.append(t1.html())
o.append(note_box(1320, 190 + h_ + 40, 504, "이 화면을 여는 명령은 " + b("실패 메시지 끝", OR) + "에 있어요. 복사해서 실행해요.", OR, 2, 32))
d.save("trace", o, "19쪽처럼 토큰을 빠뜨린 코드로 실행한 테스트의 기록이에요. 설정의 trace에 retain-on-failure라고 적어서 실패한 테스트의 기록만 남아요. 실패 메시지 끝에 나오는 명령을 실행하면 이 화면이 열려요. 왼쪽에는 테스트가 한 일이 순서대로 나오고, 가운데에는 그 순간의 화면이 있어요. 필통 카드에 로그인하고 주문해 주세요가 나와 있어요. 아래의 Network에서 Fetch만 고르면 서버에 보낸 요청이 나오고, orders가 401로 빨갛게 표시돼요. 화면만 보지 말고 이 상태 코드부터 확인하세요. 테스트에 쓴 비밀번호도 기록에 남으니 이 파일은 공개하지 마세요.")

o = d.page("status", P6, "상태 코드로 고칠 곳을 좁혀요")
o.append(table(96, 196, 1728, [("주문이 안 될 때 orders의 응답", 560), ("실패한 곳", 520), ("먼저 볼 곳", 648)],
               [["요청이 없음", "브라우저 안의 코드", "버튼의 onClick, Console의 오류"], ["404", "서버에 없는 주소", "fetch에 적은 주소, vite.config.ts"], ["401", "서버의 토큰 확인", "보내는 헤더, 로그인"], ["400, 422", "서버의 값 검사", "응답의 detail, 보낸 본문"], ["500, 502", "서버 안의 오류, 꺼진 서버", "[WebServer] 기록"], ["201인데 화면이 이상함", "저장 또는 화면 표시", "[WebServer]의 WARNING, 그리는 코드"]], 31, 104, attrs=STAGGER(1, 80), mono_cols=(),
               colors={(0, 0): UI, (1, 0): OR, (2, 0): RED, (3, 0): OR, (4, 0): RED, (5, 0): SRV}))
o.append(caption(960, "E2E 테스트는 실패했다고만 알려 줘요. 고칠 곳은 상태 코드로 좁혀요", 2, size=40))
d.save("status", o, "E2E 테스트는 네 곳을 한꺼번에 확인하기 때문에, 실패해도 원인이 어디인지 바로 나오지 않아요. 그래서 요청의 상태 코드부터 확인해요. 요청이 없으면 브라우저 안의 문제예요. 404면 주소를 잘못 적었거나 proxy가 /api를 빼지 않은 거예요. 401이면 토큰을 보내지 않았거나 토큰이 만료됐어요. 400이나 422는 서버가 값을 검사하고 거절한 것이라 응답의 detail에 이유가 있어요. 500은 파이썬 코드에서 난 오류이니 서버 기록을 봐요. 502는 FastAPI가 꺼져 있을 때 Vite가 보내는 응답이에요. 201인데 결과가 이상하면 30쪽처럼 저장이 빠졌거나 화면이 응답을 잘못 표시한 거예요.")

o = d.page("matrix", P6, "고장 다섯 가지를 찾아낸 테스트")

def cell_(n):
    return f"{n[1]}개 실패" if n[1] else "모두 통과"


FN = [("주문에 토큰을 안 보내요", "header"), ("주문 주소를 잘못 적었어요", "url"), ("COMMIT 없이 반납해요", "commit"), ("다른 고객의 주문도 보여요", "where"), ("합계에 수량을 안 곱해요", "total")]
rr, col = [], {}
for k, (t, f) in enumerate(FN):
    g = G[f]
    row_ = [t] + [cell_(g[w]) if w in g else "실행 안 함" for w in ("unit", "api", "e2e")]
    for j, w in enumerate(("unit", "api", "e2e")):
        if w in g:
            col[(k, j + 1)] = SRV if g[w][1] else SUB
    rr.append(row_)
o.append(table(96, 196, 1728, [("일부러 낸 고장", 620), (f"화면 8개 · {UNIT_S:.0f}초", 369), (f"API 66개 · {API_S:.0f}초", 369), (f"E2E 4개 · {E2E_S:.0f}초", 370)], rr, 33, 106, attrs=STAGGER(1, 90), colors=col))
o.append(note_box(96, 880, 830, "화면, 서버, 데이터베이스 사이의 고장 셋은 " + b("E2E만", OR) + " 찾았어요.", OR, 2, 36))
o.append(note_box(990, 880, 834, "나머지 둘은 E2E가 " + b("통과했어요", RED) + ". 확인하는 테스트가 없기 때문이에요.", RED, 3, 36))
d.save("matrix", o, "코드를 한 곳씩 일부러 고장 내고, 고친 쪽의 테스트와 E2E 테스트를 실행했어요. 초록 글자가 고장을 찾은 결과예요. 위의 세 줄은 화면과 서버, 서버와 데이터베이스가 연결되는 곳의 고장이에요. 고친 쪽의 테스트는 모두 통과했고 E2E 테스트만 실패했어요. 아래 두 줄은 반대예요. 다른 고객의 주문이 보이는 것은 23강에서 본 고장인데, E2E 테스트에는 주문 목록을 확인하는 테스트가 없어서 찾지 못해요. 합계도 마찬가지예요. 그렇다고 모든 기능을 E2E 테스트로 확인하면 너무 느려지니 세 가지 테스트를 함께 써요. 고치지 않은 폴더의 테스트는 결과가 그대로라서 실행하지 않았어요.")

o = d.page("howmany", P6, "E2E 테스트는 멈추면 안 되는 기능에만 써요")
for k, (h1, n_, t_, z_, c_, w) in enumerate((("E2E", "몇 개", "로그인, 주문, 출고 화면, 품절", "느리지만 모두 실제로 실행해요", OR, 620), ("API", "많이", "권한, 저장, 거절하는 이유", "화면은 확인하지 못해요", SRV, 1100), ("화면", "많이", "계산, 조건, 오류 안내", "서버의 응답은 가짜예요", UI, 1580))):
    y = 200 + k * 176
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:360px;height:150px;border-radius:16px;background:{c_};display:flex;flex-direction:column;align-items:center;justify-content:center">' + p("font-size:40px;font-weight:900;color:#FFFFFF", h1) + p("font-size:28px;color:#FFFFFF", n_) + "</div>")
    o.append(say(500, y + 22, t_, INK, 36, 1320, 1)); o.append(say(500, y + 84, z_, SUB, 30, 1320, 1, 400))
o.append(note_box(96, 760, 1728, "PR마다 실행하려면 GitHub의 컴퓨터가 " + b("레포 두 개", PUR) + "를 함께 받아야 해요. 24강의 모노레포처럼 한 레포에 두면 한 번에 받아요.", PUR, 2, 36))
o.append(caption(930, "네 개만 실행해도 주문이 막히는 고장을 배포 전에 찾아요", 3, size=42))
d.save("howmany", o, f"멈추면 고객이 주문하지 못하거나 출고 담당자가 주문을 모르게 되는 기능을 골라 E2E 테스트로 써요. 우리 문구는 네 개면 돼요. 거절하는 이유나 조건을 하나씩 확인하는 일은 빠른 API 테스트와 화면 테스트에 맡겨요. 오늘 만든 E2E 테스트 네 개는 {E2E_S:.0f}초쯤 걸렸어요. 23강의 자동 검사에 넣으려면 GitHub의 빈 컴퓨터가 shop-api와 my-shop을 둘 다 받아야 해요. 지금은 레포가 따로라 워크플로가 조금 길어져서, 오늘은 내 컴퓨터에서 실행하는 데까지만 해요. 이 테스트는 개발 서버로 실행했으니, 배포한 뒤의 주소나 CORS 설정은 배포한 화면에서 따로 확인해야 해요.")

d.trouble([("8000/health is already used", "서버가 이미 켜져 있어요", "fastapi dev와 npm run dev를 끄기"), ("Executable doesn't exist at …", "브라우저를 받지 않았어요", "npx playwright install chromium"), ("ENOENT … ../shop-api/.env", "두 폴더가 나란히 있지 않아요", "~/shop-api와 ~/my-shop에 두기"),
           ('database "shop_e2e" does not exist', "테스트용 데이터베이스가 없어요", "createdb로 shop_e2e 만들기"), ("테스트용 저장소가 아니라서 …", "직접 실행했거나 .env의 이름이 달라요", ".env의 dbname이 shop_demo인지 확인"), ("did not expect test() to be called", "Vitest가 e2e 폴더까지 실행했어요", "vite.config.ts에 include 적기"),
           ("Test timeout … waiting for getByLabel", "그 입력란이 화면에 없어요", "라벨의 글자와 LoginBox 확인하기")],
          "가장 자주 나오는 것은 첫 줄이에요. 켜 둔 서버를 끄고 다시 실행하면 돼요. reuseExistingServer를 켜라는 안내는 따르지 마세요. 네 번째는 데이터베이스를 만드는 명령을 빠뜨렸을 때 서버를 켜지 못했다는 메시지와 함께 나와요. 다섯 번째는 e2e_reset.py를 직접 실행했을 때는 정상이고, 테스트를 실행했는데 나왔다면 .env의 데이터베이스 이름을 확인해요. 서버는 켜졌는데 테스트가 실패했다면 이 표보다 33쪽의 상태 코드 표를 먼저 보세요.")
d.recap([("화면과 서버를 함께 확인할 때", "webServer에 서버 두 개", 'cwd: "../shop-api", npm run dev', API),
         ("항상 같은 데이터로 시작할 때", "테스트용 데이터베이스", "shop_e2e, beforeEach, e2e_reset.py", DB),
         ("두 사람의 화면을 확인할 때", "브라우저 두 개", "await browser.newPage()", UI),
         ("특정 상황을 만들 때", "API로 준비하기", "await request.put(…, { data })", OR),
         ("실패한 원인을 찾을 때", "상태 코드부터", "show-trace의 Network, [WebServer] 줄", RED)],
        "26강에서는 고객 50명이 함께 들어올 때 서버가 얼마나 느려지는지 재요.",
        "로그인처럼 화면과 서버를 함께 고쳐야 하는 기능을 만들 때는 E2E 테스트부터 써 보세요. 실패한 곳을 차례로 고치다 보면 기능이 완성돼요. 완료한 주문이 출고 화면을 새로 열어도 나오지 않는지 확인하는 테스트는 직접 써 보세요. 방법은 README의 변형 실습에 있어요. 다음 강의에서는 요청을 보내는 고객을 50명으로 늘려서, 기능은 맞는데 느린 서버를 찾아 고쳐요.")
d.cheatsheet("화면과 API를 함께 보기", ("Playwright", OR, [("webServer: [ … ]", "켤 서버와 기다릴 주소"), ("test.beforeEach", "테스트마다 먼저 실행할 코드"), ("browser.newPage()", "다른 사람의 브라우저"), ("request.put(주소, …)", "화면 없이 API에 요청하기"), ("toHaveCount(0)", "사라질 때까지 기다리기"), ("show-trace 파일", "실패한 순간의 기록 열기")]),
             ("테스트할 때 지킬 것", SRV, [("shop_e2e", "지워도 되는 데이터베이스"), ("이름 확인하고 지우기", "실습용 데이터가 지워지지 않게"), ("가짜 응답은 복사해서", "curl로 받은 형식 그대로"), ("연결은 E2E 테스트", "토큰, 주소, 저장"), ("규칙은 API 테스트", "권한, 거절하는 이유"), ("계산은 화면 테스트", "합계, 조건")]),
             "왼쪽은 오늘 쓴 Playwright의 기능이고 오른쪽은 테스트를 쓸 때 지킬 것이에요. webServer에는 필요한 서버를 모두 적고, 지워도 되는 데이터베이스를 따로 두고, 테스트가 실패하면 상태 코드부터 확인해요.", kw=(340, 330))
ORDER = ["cover", "toc", "allgreen", "refused", "faked", "path", "files", "twoservers", "threedb", "resetpy", "guard", "first", "vitestpick", "testfirst", "helpers", "nofield", "loginbox", "header", "forgot", "orderok", "reload",
         "twopeople", "kitchencode", "sequence", "coffee", "fakereal", "realunit", "fixui", "soldout", "lost", "commit", "trace", "status", "matrix", "howmany", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, "통과한 테스트와 거절된 주문", "allgreen", "path"), ("Settings", SRV, "두 서버를 함께 실행하기", "files", "vitestpick"), ("Key", CLI, "테스트부터 쓰고 로그인 추가하기", "testfirst", "reload"),
                 ("Users", CLI, "고객 화면과 출고 화면 확인하기", "twopeople", "sequence"), ("Search", OR, "가짜 응답과 실제 응답 맞추기", "coffee", "soldout"), ("Tool", RED, "실패 원인 찾기", "lost", "howmany")],
         "테스트가 모두 통과하는데 주문이 안 되는 상황에서 시작해요. 2파트에서 명령 한 줄로 두 서버를 켜고, 3파트에서 테스트를 먼저 쓴 다음 로그인을 추가해요. 4파트에서는 고객 화면과 출고 화면을 함께 열고, 5파트에서는 가짜 응답 때문에 찾지 못한 문제를 고쳐요. 6파트에서는 실패했을 때 어디부터 볼지, 어떤 테스트를 몇 개 쓸지 정해요.")
