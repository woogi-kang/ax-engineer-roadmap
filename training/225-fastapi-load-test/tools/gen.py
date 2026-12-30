"""Generates every slide of the deck "부하 테스트" (FastAPI 26강) and slides/deck.json.

Story: every test passes and one customer gets the product list in milliseconds, yet at noon, when coupons open and everybody logs in, the list takes a second. Part 1: why the load.py of 19강 did not
see it. Part 2: a customer written as code (Locust). Part 3: reading the numbers and writing the limit first. Part 4: the logins hold all ten slots of the semaphore,
two obvious fixes that only help a little, and the one that works. Part 5: four kinds of load, and a run that passed because nobody looked at the product.
Part 6: which test for which fault.

Real output: tools/demo.py (tools/out/res.json) and tools/shots.js (tools/out/ui.png). Code is read from the lesson steps s224 and s225.
Roles: customers blue, our server green, database brown, password work purple, slow or refused red, the limit orange.
Usage: python3 tools/gen.py slides
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "222-react-testing", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import base  # noqa: E402  (shot)
from apideck import *  # noqa: E402,F403
from shoplab import step_file  # noqa: E402

use(__file__)
d = Deck(sys.argv[1], "부하 테스트", subject="FastAPI", n=26, created="2026-12-30T16:00:00Z")
P1, P2, P3 = "1. 낮 12시에만 느린 상품 목록", "2. 고객의 행동을 코드로 적기", "3. 결과 읽고 통과 기준 정하기"
P4, P5, P6 = "4. 상품 목록이 느려지는 원인 고치기", "5. 부하 테스트의 네 종류", "6. 테스트마다 실행하는 시점"
HASH = PUR
L = FACTS["load"]
RUN = f" 앞으로 나오는 출력은 Locust {V['packages']['locust']}, FastAPI {V['packages']['fastapi']}, PostgreSQL {V['server'].split()[0]}을 코어 네 개짜리 Linux에서 실행한 결과예요. 숫자는 컴퓨터마다 달라요."
LOC, FIRST = CODE["s225/locustfile.py"], CODE["v/first"]
AUTH, DBPY = CODE["s225/auth.py"], CODE["s224/db.py"]


def st(name, row="GET /products", key="p95"):
    return L[name]["table"][row][key]


def sec(v):
    return f"{v / 1000:.1f}초" if v >= 1000 else f"{v}ms"


def shorter(t):
    """Locust writes the time and the computer before each message; a slide keeps the message."""
    return re.sub(r"^\[[^\]]*\] haneul/INFO/", "", t)


def summary(name, *want):
    """The first table of a run with fewer columns."""
    o = [("dim", f"{'Type':<6}{'Name':<16}{'# reqs':>8}{'# fails':>9}{'Avg':>8}{'Med':>8}{'req/s':>9}")]
    for r_ in want:
        t = L[name]["table"][r_]
        a, _, n = r_.partition(" ")
        o.append(("out", f"{a if n else '':<6}{n or a:<16}{t['reqs']:>8}{t['fails']:>9}{t['avg']:>8}{t['med']:>8}{t['rps']:>9.2f}"))
    return o


def pct(name, *want):
    o = [("dim", f"{'Type':<6}{'Name':<16}{'50%':>8}{'75%':>8}{'90%':>8}{'95%':>8}{'99%':>8}{'100%':>8}")]
    for r_ in want:
        t = L[name]["table"][r_]
        a, _, n = r_.partition(" ")
        o.append(("out", f"{a if n else '':<6}{n or a:<16}" + "".join(f"{t[k]:>8}" for k in ("p50", "p75", "p90", "p95", "p99", "p100"))))
    return o


def limit_line(name):
    return next(l for l in out(name).split("\n") if l.startswith("상품 목록 느린"))


B95, A95, B30 = st("before"), st("after"), st("before30")
RPS = L["before"]["table"]["Aggregated"]["rps"]
LP = next(int(x) for x in re.findall(r"1초에 (\d+)번", out("loadpy")))
LP95 = next(int(x) for x in re.findall(r"느린 5%\s+(\d+)ms", out("loadpy")))
PRODUCT1, LOGIN1 = nums("alone", 0)[0] * 1000, nums("alone", 1)[0] * 1000

# ---------------------------------------------------------------- cover
art = []
for k, (t, s_, c_) in enumerate((("고객 1명", f"{PRODUCT1:.0f}ms", lt(SRV)), ("고객 50명", sec(B95), lt(RED)))):
    art.append(f'<div{rise(1 + k)} style="position:absolute;left:1040px;top:{330 + k * 210}px;width:660px;height:166px;box-sizing:border-box;border-radius:16px;background:#2A3342;border:3px solid {c_ if k else "#475164"};display:flex;align-items:center;justify-content:space-between;padding:0 40px">'
               + p("font-size:38px;font-weight:700;color:#F6F5F1", t) + p(f"font-size:56px;font-weight:900;color:{c_}", s_) + "</div>")
d.cover(["부하 테스트"], ["고객 50명이 한꺼번에 로그인하는 상황을", "내 컴퓨터에서 만들고 느린 원인을 고쳐요"], art,
        "낮 12시에 할인 쿠폰을 나눠 주는 쇼핑몰을 떠올려 보세요. 쿠폰을 받으려고 50명이 함께 로그인하면, 혼자 열 때는 바로 나오던 상품 목록이 1초 가까이 걸려요. 응답 내용은 맞기 때문에 지금까지 만든 테스트는 모두 통과해요. 고객의 행동을 코드로 적어서 이 상황을 만들고, 상품 목록이 느려지는 원인을 찾아 고칠 거예요. 도구는 파이썬으로 쓰는 Locust이고, 25강 끝의 ~/shop-api에서 시작해요. 부하는 내 컴퓨터에서 켠 서버에만 보내요.")

# ================================================================ part 1
o = d.page("allgreen", P1, "응답이 맞는지만 확인했고, 빠른지는 재지 않았어요")
o.append(table(96, 200, 1728, [("지금까지 만든 테스트", 560), ("확인하는 것", 760), ("결과", 408)],
               [["화면 테스트 8개", "버튼을 누르면 화면이 맞게 바뀌는지", "8 passed"], ["API 테스트 66개", "응답의 값과 상태 코드가 맞는지", re.search(r"66 passed", out("api"))[0]], ["E2E 테스트 4개", "화면에서 넣은 주문이 출고 화면까지 가는지", "4 passed"]],
               34, 104, attrs=STAGGER(1, 90), colors={(0, 2): SRV, (1, 2): SRV, (2, 2): SRV}))
o.append(note_box(96, 660, 830, "세 테스트 모두 요청을 " + b("한 번에 하나씩", CLI) + " 보내요.", CLI, 2, 37))
o.append(note_box(990, 660, 834, "느려도 응답 내용이 맞으면 " + b("통과", SRV) + "해요.", SRV, 2, 37))
o.append(caption(820, "고객이 한꺼번에 몰리는 낮 12시는 아직 테스트한 적이 없어요", 3, size=42))
d.save("allgreen", o, "25강까지 만든 테스트를 모았어요. 화면, API, E2E 테스트가 모두 통과해요. 세 테스트는 하나씩 차례로 실행되기 때문에 서버가 받는 고객은 늘 한 명이에요. 또 응답 내용이 맞는지만 확인해서, 1초가 걸려도 내용이 맞으면 통과해요. 낮 12시에 쿠폰을 나눠 주면 고객이 한꺼번에 로그인하고 상품을 봐요. 그때 서버가 얼마나 느려지는지는 지금 있는 테스트로 알 수 없어요.", part=("p1", "낮 12시에만 느린 상품 목록"))

o = d.page("noon", P1, "50명이 함께 로그인하자 상품 목록이 1초 가까이 걸려요")
o.append(big(96, 210, 760, f"{PRODUCT1:.0f}", "ms", "혼자 " + m("GET /products", CLI) + "를 요청했을 때", SRV, None, 130))
o.append(big(990, 210, 834, f"{B95 / 1000:.1f}", "초", "50명이 함께 로그인할 때. 빠른 순서로 세운 요청 100개 가운데 " + b("95번째 요청", RED) + "이에요", RED, 1, 130))
slog = [re.sub(r"^\S+ \S+ INFO \w+ [\d.]+ ", "", l) for l in SC["before"][0]["server"]]
t1 = T(96, 540, 1728, [("err", l) for l in slog], 30, "서버 로그 · 같은 때의 상품 목록 요청", lh=1.6)
o += [f'<div{rise(2)} style="position:absolute;left:0;top:0">{t1.html()}</div>']
yy = t1.top + t1.h + 40
o.append(note_box(96, yy, 830, "상태 코드는 모두 " + b("200", SRV) + "이에요. 잘못된 응답은 없어요.", SRV, 3, 36))
o.append(note_box(990, yy, 834, "로그인을 마치고 상품을 보는 고객도 " + b("함께 기다려요", RED) + ".", RED, 3, 36))
d.save("noon", o, f"왼쪽은 아무도 없을 때 상품 목록을 한 번 요청한 시간이고, {PRODUCT1:.0f}밀리초예요. 오른쪽은 50명이 한꺼번에 가입하고 로그인하는 동안 잰 시간이에요. 상품 목록 요청 100개를 빠른 순서로 세웠을 때 95번째 요청이 {sec(B95)} 걸렸고, 뒤의 다섯 개는 그보다 더 걸렸어요. 서버 로그에도 1초를 넘긴 상품 목록 요청이 남아 있는데 상태 코드는 모두 200이에요. 상품 목록은 17강에서 Redis에 저장해 두어서 원래 빠른 주소예요. 그런데도 로그인이 몰리자 함께 느려졌어요. 로그는 시각과 요청 번호를 빼고 옮겼어요." + RUN)

o = d.page("loadpy", P1, "19강의 load.py로는 이 문제가 보이지 않아요")
t1 = T(96, 200, 1728, rows("loadpy", kind="ok"), 30, "~/shop-api", lh=1.6)
o += [t1.html(), t1.box(1, None, "200 1500번", SRV), t1.box(1, None, f"1초에 {LP}번", OR)]
yy = t1.top + t1.h + 54
o.append(note_box(96, yy, 830, "상품 목록 하나만 요청했어요. " + b("로그인하는 고객이 없어요", RED) + ".", RED, 2, 36))
o.append(note_box(990, yy, 834, "50명이 쉬지 않고 1초에 " + b(f"{LP}번", OR) + "을 요청했어요.", OR, 2, 36))
o.append(caption(yy + 190, "서버의 최대 처리량은 알 수 있지만, 실제 고객이 몰린 상황과는 달라요", 3, size=40))
d.save("loadpy", o, f"19강에서 쓰고 20강에서 고친 load.py를 다시 실행했어요. 50명이 상품 목록을 모두 1,500번 요청했고, 전부 200에 느린 5%도 {LP95}밀리초예요. 이 결과만 보면 50명은 문제없어 보여요. 하지만 load.py의 고객은 응답을 받자마자 쉬지 않고 다시 요청하고, 아무도 로그인하지 않아요. 실제 고객은 가입하고 로그인한 뒤에 상품을 읽느라 몇 초씩 쉬다가 주문해요. 로그인이 상품 목록을 느리게 만드는 문제는 두 요청을 함께 보내야 나타나요.")

o = d.page("person", P1, "실제 고객은 누르고, 읽고, 다시 눌러요")
SEQ = [("가입", "/users", HASH, 170), ("로그인", "/token", HASH, 170), ("상품 목록", "/products", CLI, 150), ("", "읽는 중", LINE, 330), ("상품 하나", "/products/3", CLI, 170), ("", "고르는 중", LINE, 300), ("주문", "/orders", SRV, 150)]
x = 96
for k, (h1, s_, c_, w) in enumerate(SEQ):
    if h1:
        o.append(block(x, 250, w, 130, h1, c_, 1, 32)); o.append(say(x, 392, m(s_, c_), c_, 24, w, 1, align="center"))
    else:
        o.append(f'<div{rise(1)} style="position:absolute;left:{x}px;top:250px;width:{w}px;height:130px;box-sizing:border-box;border:4px dashed #B9B6AC;border-radius:10px;display:flex;align-items:center;justify-content:center">' + p(f"font-size:30px;font-weight:700;color:{SUB}", s_) + "</div>")
        o.append(say(x, 392, "1~3초", SUB, 26, w, 1, align="center"))
    x += w + 40
o.append(note_box(96, 520, 830, "몇 초씩 쉬기 때문에 50명이 와도 요청은 1초에 " + b(f"{RPS:.0f}번쯤", CLI) + "이에요.", CLI, 2, 37))
o.append(note_box(990, 520, 834, "대신 " + b("여러 주소가 섞여요", HASH) + ". 누가 로그인하는 동안 다른 고객은 상품을 봐요.", HASH, 2, 37))
o.append(caption(720, "이 순서를 코드로 적고, 고객을 50명으로 늘려서 재요", 3, size=44))
d.save("person", o, f"고객 한 명이 하는 일을 왼쪽부터 순서대로 적었어요. 가입하고 로그인한 다음 상품 목록을 보고, 1초에서 3초쯤 읽다가 상품을 하나 열어 보고, 다시 고민한 뒤에 주문해요. 쉬는 시간이 있어서 50명이 와도 서버가 받는 요청은 1초에 {RPS:.0f}번 정도예요. load.py의 {LP}번보다 훨씬 적은데도 상품 목록은 이쪽에서 더 느려요. 요청 수가 적어도 로그인처럼 오래 걸리는 요청이 섞여 있으면 느려지기 때문이에요.")

# ================================================================ part 2
o = d.page("rules", P2, "부하는 내 컴퓨터에서 켠 서버에만 보내요")
o.append(card(96, 200, 834, 250, RED, "다른 사람의 서버에는 금지", "허락 없이 요청을 몰아 보내면 공격이에요. 배포한 우리 서버도 클라우드 회사의 규칙과 요금이 있어서 쓰지 않아요.", None, 38, 31))
o.append(card(990, 200, 834, 250, SRV, "지워도 되는 데이터베이스만", "테스트하는 동안 고객과 주문이 수백 개 저장돼요. 25강의 " + m("shop_e2e", DB) + "를 다시 써요.", 1, 38, 31))
t1 = T(96, 500, 1728, [("cmd", c) for c in ("cd ~/shop-api", "sed 's/shop_demo/shop_e2e/; /REDIS_URL/d' .env > .env.load", "echo 'REDIS_URL=redis://localhost:6379/2' >> .env.load", "echo .env.load | tee -a .gitignore .dockerignore")], 30, lh=1.6)
o += [t1.html(), t1.box(2, 1, "s/shop_demo/shop_e2e/", DB), t1.box(2, 2, "6379/2", RED), t1.box(3, 3, ".gitignore", OR)]
o.append(note_box(96, t1.top + t1.h + 44, 1728, m(".env", SRV) + "를 복사하면서 데이터베이스 이름과 Redis 번호만 바꿔요. 비밀번호가 있으니 " + b("커밋하거나 이미지에 넣으면 안 돼요", OR) + ".", OR, 3, 36))
d.save("rules", o, "시작하기 전에 두 가지를 정해요. 첫째, 부하는 내 컴퓨터에서 켠 서버에만 보내요. 19강에서도 말한 규칙이에요. 다른 사람의 서버에 보내면 공격이고, 처벌받을 수도 있어요. 둘째, 지워도 되는 데이터베이스만 써요. 테스트할 때마다 고객 수십 명이 가입하고 주문을 넣기 때문이에요. 25강에서 만든 shop_e2e와 Redis 2번 데이터베이스를 그대로 써요. .env는 고치지 않고 .env.load 파일을 따로 만들어요. sed는 글자를 찾아 바꾸는 명령이에요. 데이터베이스 이름을 바꾸고 REDIS_URL 줄은 지운 다음, 2번 데이터베이스를 가리키는 줄을 새로 넣어요. 이 파일에도 데이터베이스 비밀번호가 있으니 .gitignore와 .dockerignore에 적어요. 25강을 안 했으면 README에 데이터베이스를 만드는 명령이 있어요.", part=("p2", "고객의 행동을 코드로 적기"))

o = d.page("install", P2, "Locust 설치하고 서버 켜기")
t1 = T(96, 200, 1728, [("cmd", "uv add --dev locust"), ("cmd", "uv run --env-file .env.load e2e_reset.py"), ("cmd", "uv run --env-file .env.load fastapi run --host 127.0.0.1")], 30, "첫 번째 터미널 · ~/shop-api", lh=1.75)
o += [t1.html(), t1.under(1, 0, "--dev", OR), t1.under(2, 1, "--env-file .env.load", DB), t1.box(3, 2, "fastapi run", SRV)]
yy = t1.top + t1.h + 60
for k, (h1, t_, c_) in enumerate((("--dev", "개발할 때만 쓰는 도구로 설치해요. 배포하는 이미지에는 들어가지 않아요.", OR), ("--env-file", "파일의 값을 환경 변수로 넣고 실행해요. 환경 변수가 .env보다 먼저 쓰여요.", DB), ("run", "dev는 파일을 저장하면 서버가 다시 시작돼요. 도중에 끊기지 않게 run으로 켜요.", SRV))):
    o.append(card(96 + k * 594, yy, 540, 270, c_, m(h1, c_), t_, k + 1, 36, 31))
o.append(caption(yy + 320, "테스트할 때마다 테이블을 새로 만들고 서버도 새로 켜야 결과를 비교할 수 있어요", 4, size=40))
d.save("install", o, "Locust는 메뚜기라는 뜻이고, 한꺼번에 몰려오는 고객을 파이썬 코드로 만드는 도구예요. --dev로 넣으면 pytest처럼 개발할 때만 쓰는 도구가 돼요. 23강의 Dockerfile은 --no-dev로 설치하기 때문에 이미지에는 들어가지 않아요. uv run의 --env-file은 파일에 적힌 값을 환경 변수로 넣고 실행하는 옵션이에요. 11강에서 본 대로 환경 변수가 .env보다 먼저 쓰여서 서버가 shop_e2e에 접속해요. 25강의 e2e_reset.py도 같은 옵션으로 실행하면 shop_e2e의 테이블을 지우고 새로 만들어요. 서버는 켜 둔 채로 두고 다른 터미널에서 테스트해요.")

o = d.page("guest", P2, "고객 한 명을 클래스 하나로 적기")
HEAD = "from locust import HttpUser, between, task\n\n\n" + FIRST[FIRST.index("class Customer"):FIRST.index("    def on_start")].rstrip()
PRODUCT = FIRST[FIRST.index("    @task(6)"):FIRST.index("    @task(3)")].rstrip().replace("@task(6)", "@task")
c1 = C(96, 196, 1040, HEAD + "\n\n" + PRODUCT, "locustfile.py", 34, lh=1.65)
o.append(c1.html())
sp, last_ = lspots(c1, [("class Customer", 1, CLI), ("host =", 1, SRV), ("wait_time", 1, OR), ("@task", 3, CLI)])
o += sp
for k, (t_, c_) in enumerate(((m("HttpUser", CLI) + ": 서버에 요청을 보내는 " + b("고객 한 명", CLI) + "이에요.", CLI), ("요청을 보낼 곳은 " + b("내 컴퓨터", SRV) + "로 적어요.", SRV), ("요청한 다음 " + b("1~3초", OR) + "를 쉬어요.", OR), (m("@task", CLI) + " 함수를 반복해요. 걸린 시간은 " + m("self.client", CLI) + "가 기록해요.", CLI))):
    o.append(note_box(1190, 230 + k * 165, 634, t_, c_, k + 1, 34))
o.append(caption(c1.top + c1.h + 40, "50명으로 실행하면 Locust가 이 클래스로 고객 50명을 만들어요", last_, size=42))
d.save("guest", o, "Locust는 locustfile.py라는 이름의 파일을 찾아서 실행해요. 클래스 하나가 고객 한 명이고, HttpUser에는 요청을 보내는 client가 들어 있어요. host에는 우리 서버 주소를 적어요. 127.0.0.1은 항상 내 컴퓨터를 가리켜서, 다른 서버로 요청이 나갈 일이 없어요. wait_time의 between은 1초에서 3초 사이의 시간을 무작위로 골라 쉬게 해요. @task가 붙은 함수는 테스트가 끝날 때까지 반복해서 실행돼요. 6쪽의 그림에서 상품 목록을 보고 쉬는 부분이에요. 응답을 받을 때까지 걸린 시간은 client가 기록해요. 이 상태로도 실행되지만 아직 로그인하는 고객이 없어요.")

o = d.page("onstart", P2, "접속하면 먼저 가입하고 로그인해요")
ONS = "class Customer(HttpUser):\n    # …\n" + FIRST[FIRST.index("    def on_start"):FIRST.index("    @task(6)")].rstrip()
c1 = C(96, 196, 1728, ONS, "locustfile.py", 30, lh=1.55)
o.append(c1.html())
sp, last_ = lspots(c1, [("uuid4()", 1, OR), ('post("/users"', 1, HASH), ('post("/token"', 1, HASH), ("token = res", 2, SRV)])
o += sp
yy = c1.top + c1.h + 50
o.append(note_box(96, yy, 540, "이름이 겹치면 가입할 수 없어서 " + b("고객마다 다른 이름", OR) + "을 만들어요.", OR, 1, 34))
o.append(note_box(690, yy, 540, "가입은 JSON으로, 로그인은 " + b("폼 형식", HASH) + "이라 " + m("data", HASH) + "로 보내요.", HASH, 3, 34))
o.append(note_box(1284, yy, 540, "토큰을 헤더에 넣으면 다음 요청부터 " + b("함께 보내요", SRV) + ".", SRV, 4, 34))
o.append(caption(yy + 200, "on_start는 고객마다 처음에 한 번만 실행돼요", last_, size=42))
d.save("onstart", o, "on_start는 고객이 접속할 때 한 번만 실행되는 함수예요. 여기에 가입과 로그인을 적어요. 같은 이름으로 가입하면 400으로 거절되기 때문에 uuid4로 무작위 글자를 만들어 이름이 겹치지 않게 해요. 17강에서 이름마다 로그인을 1분에 다섯 번으로 제한해 둔 것도 이유예요. 한 이름으로 50명이 로그인하면 429가 나와요. 로그인은 13강에서 본 대로 폼 형식으로 받기 때문에 json 대신 data에 넣어 보내요. 받은 토큰을 client의 헤더에 넣으면 이 고객이 보내는 모든 요청에 토큰이 들어가요. client는 고객마다 따로 있어서 토큰이 섞이지 않아요.")

o = d.page("weights", P2, "상품 조회는 자주, 주문은 가끔")
TS = FIRST[FIRST.index("    @task(6)"):].rstrip()
c1 = C(96, 196, 1140, "\n".join(l[4:] for l in TS.split("\n")), "locustfile.py", 25, lh=1.5)
o.append(c1.html())
o += [c1.box(1, None, "@task(6)", CLI), c1.box(1, None, "@task(3)", CLI), c1.box(1, None, "@task(1)", SRV), c1.box(2, None, 'name="/products/{id}"', OR)]
o.append(say(1250, 206, "열 번에 실행하는 횟수", INK, 34, 574, 1))
for k, (n_, t_, c_) in enumerate(((6, "상품 목록 보기", CLI), (3, "상품 하나 보기", CLI), (1, "주문하고 내 주문 보기", SRV))):
    o.append(block(1250, 276 + k * 84, 46 * n_ + 8, 62, str(n_), c_, 1, 30)); o.append(say(1250 + 46 * n_ + 26, 284 + k * 84, t_, INK, 29, None, 1))
o.append(note_box(1250, 570, 574, "번호가 든 주소는 " + b("이름 하나로", OR) + " 묶어요. 묶지 않으면 상품마다 결과가 따로 나와요.", OR, 2, 33))
yy = c1.top + c1.h + 44
o.append(caption(yy, "이 비율은 실제 서버 로그에서 주소별 요청 수를 세어 맞춰요", 3, size=40))
d.save("weights", o, "@task 옆의 숫자는 그 함수를 고르는 비율이에요. 6, 3, 1이면 열 번에 여섯 번은 상품 목록을 보고, 세 번은 상품을 하나 열어 보고, 한 번은 주문해요. 주문한 고객은 내 주문 목록도 봐요. 여기 적은 비율은 짐작으로 정한 값이에요. 운영 중인 쇼핑몰이라면 19강에서 남긴 서버 로그에서 주소마다 몇 번씩 요청이 왔는지 세어서 맞춰요. name은 결과를 묶는 이름이에요. products/1, products/2를 따로 세면 결과가 여러 줄로 나뉘고, 한 줄에 몇 번 안 되는 숫자로는 판단하기 어려워요.")

o = d.page("run", P2, "고객 50명을 한꺼번에 보내기")
CMD = SC["before"][0]["cmd"]
ls = [shorter(l) for l in out("before").split("\n") if "haneul/INFO" in l]
t1 = T(96, 200, 1728, [("cmd", CMD)] + [("dim", l) for l in ls], 30, "두 번째 터미널 · ~/shop-api", lh=1.6)
o += [t1.html(), t1.box(1, 0, "-u 50", CLI), t1.box(2, 0, "-r 50", OR), t1.box(3, 0, "-t 15s", SRV)]
yy = t1.top + t1.h + 50
for k, (h1, t_, c_) in enumerate((("-u 50", "고객 수예요. users의 u예요.", CLI), ("-r 50", "1초에 접속하는 고객 수예요. 50이면 한꺼번에 들어와요.", OR), ("-t 15s", "15초 동안 재고 끝나요.", SRV))):
    o.append(card(96 + k * 594, yy, 540, 230, c_, m(h1, c_), t_, k + 1, 38, 31))
o.append(caption(yy + 280, "--headless는 웹 화면 없이 실행하고, --only-summary는 끝난 뒤에 표만 출력해요", 4, size=36))
d.save("run", o, "서버를 켜 둔 채로 다른 터미널에서 실행해요. u는 고객 수, r은 1초에 접속하는 고객 수, t는 재는 시간이에요. r을 50으로 하면 50명이 1초 안에 모두 접속해서, 쿠폰을 나눠 주기 시작하는 순간과 비슷해요. 5로 하면 10초에 걸쳐 들어와요. 오류가 나면 먼저 -u 1로 한 명만 보내서 원인을 찾아요. 결과 표는 다음 파트에서 읽어요. Locust가 줄 앞에 붙이는 시각과 컴퓨터 이름은 뺐어요.")

o = d.page("webui", P2, "웹 화면에서는 언제 느렸는지 보여요")
s_, h1 = base.shot(HERE, "ui", 96, 190, 1130, (150, 0, 2400, 170), url="127.0.0.1:8089")
s2, h2 = base.shot(HERE, "ui", 96, 190 + h1 + 14, 1130, (150, 655, 1562, 1012))
h_ = h1 + 14 + h2
o += [s_, s2]
o.append(note_box(1290, 210, 534, m("--headless", CLI) + "를 빼면 브라우저에서 볼 수 있어요.", CLI, None, 33))
o.append(note_box(1290, 340, 534, "모든 요청을 합친 그래프예요. 보라색 선이 느린 5%이고, " + b("처음에 높이 올랐다가", RED) + " 내려가요.", RED, 1, 32))
o.append(note_box(1290, 530, 534, b("모두가 로그인할 때", HASH) + " 가장 느려요. 최근 10초를 묶어 그려서 선은 늦게 내려와요.", HASH, 2, 32))
t1 = T(96, 190 + h_ + 34, 1130, [("cmd", "uv run locust --web-host 127.0.0.1")], 29, lh=1.6)
o.append(t1.html())
d.save("webui", o, "같은 테스트를 웹 화면으로도 볼 수 있어요. --headless를 빼고 실행한 뒤 127.0.0.1:8089를 열어요. 고객 수와 1초에 접속할 고객 수를 적고 시작을 누르면 돼요. --web-host는 이 화면을 내 컴퓨터에서만 열리게 하는 옵션이에요. 적지 않으면 같은 와이파이를 쓰는 다른 사람도 이 화면을 열어 부하를 보낼 수 있어요. 그림은 Charts 탭의 응답 시간 그래프에서 앞쪽만 잘랐어요. 주황색 선이 가운데 값이고 보라색 선이 느린 5%예요. 모든 요청을 합친 숫자라서 오래 걸리는 로그인이 큰 비중을 차지해요. 선은 처음에 높이 올랐다가 바닥까지 내려와요. 최근 10초를 묶어서 그리기 때문에 실제보다 늦게 내려오고, 모두가 로그인을 마친 다음에는 빨라요. 표에는 언제 느렸는지가 나오지 않으니 원인을 찾을 때는 그래프도 같이 봐요.")

# ================================================================ part 3
o = d.page("result", P3, "결과 표 두 개 읽기")
KEYS = ["GET /products", "GET /products/{id}", "GET /orders", "POST /orders", "POST /token", "POST /users"]
t1 = T(96, 196, 1728, summary("before", *KEYS, "Aggregated"), 27, "평균과 가운데 값 · ms", lh=1.42)
t2 = T(96, t1.top + t1.h + 22, 1728, pct("before", *KEYS), 27, "빠른 순서로 세웠을 때 · ms", lh=1.42)
o += [t1.html(), t2.html(), t1.lsp(1, 1, 1, SRV), t2.lsp(2, 1, 1, RED), lspot_off(3)]
yy = t2.top + t2.h + 24
o.append(note_box(96, yy, 830, "상품 목록의 가운데 값은 " + b(f"{st('before', key='med')}ms", SRV) + "라서 빨라 보여요.", SRV, 1, 34))
o.append(note_box(990, yy, 834, "같은 상품 목록인데 " + m("95%", RED) + " 열은 " + b(f"{B95:,}ms", RED) + "예요.", RED, 2, 34))
d.save("result", o, f"테스트가 끝나면 표가 두 개 나와요. 위의 표에서 reqs는 보낸 요청 수, fails는 실패한 요청 수예요. Avg는 평균, Med는 가운데 값, req/s는 1초에 보낸 요청 수예요. 실패한 요청은 없어요. 상품 목록의 가운데 값은 {st('before', key='med')}밀리초라서 이 표만 보면 빠른 서버예요. 아래 표는 요청을 빠른 순서로 세웠을 때 몇 번째가 얼마나 걸렸는지예요. 같은 상품 목록인데 95퍼센트 열이 {B95:,}밀리초예요. Aggregated는 모든 요청을 합친 줄이에요. 로그인과 상품 목록이 섞인 숫자라서 어느 쪽이 느린지 알 수 없으니 주소별 줄을 봐요. 표는 열을 줄여서 옮겼고 숫자는 그대로예요.", part=("p3", "결과 읽고 통과 기준 정하기"))

o = d.page("p95", P3, "가운데 값 대신 느린 5%를 봐요")
N = 100
VAL = [("p50", 50), ("p90", 90), ("p95", 95)]
for i in range(N):
    slow_ = i >= 88
    col_ = RED if i >= 95 else (OR if slow_ else SRV)
    o.append(f'<div{rise(1 if i < 88 else 2) if i in (0, 88) else fade(1 if i < 88 else 2)} style="position:absolute;left:{96 + (i % 50) * 34.4:.0f}px;top:{230 + (i // 50) * 78}px;width:24px;height:54px;border-radius:12px;background:{col_}"></div>')
B = L["before"]["table"]["GET /products"]
for t_, i, v, c_, od in (("50번째", 49, B["p50"], SRV, 1), ("90번째", 89, B["p90"], OR, 2), ("95번째", 94, B["p95"], RED, 2)):
    xx = 96 + (i % 50) * 34.4 + 12
    up = i < 50
    o.append(say(xx - 330 if up else xx - 150, 176 if up else 376, f"{t_} · {v:,}ms", c_, 28, 342 if up else 300, od, align="right" if up else "center") if i != 89 else say(xx - 330, 376, f"{t_} · {v:,}ms", c_, 28, 300, od, align="right"))
o.append(note_box(96, 480, 830, "상품 목록을 본 100명을 " + b("빠른 순서로", SRV) + " 세운 그림이에요. 90명 가까이는 바로 봤어요.", SRV, 3, 36))
o.append(note_box(990, 480, 834, "뒤쪽 고객은 1초 안팎을 기다렸어요. 평균 " + b(f"{B['avg']}ms", OR) + "로는 이 고객들이 보이지 않아요.", RED, 3, 36))
o.append(caption(700, "95번째 고객이 기다린 시간을 “느린 5%”라고 부르고, 이 값으로 판단해요", 4, size=44))
o.append(say(96, 790, "책이나 다른 도구에서는 p95라고 적어요", SUB, 32, 1728, 4, 400))
d.save("p95", o, f"상품 목록을 본 고객 100명을 빠른 순서로 세운 그림이에요. 초록은 바로 본 고객이고 주황과 빨강은 기다린 고객이에요. 50번째 고객의 시간이 가운데 값이고 {B['p50']}밀리초예요. 95번째 고객은 {B['p95']:,}밀리초를 기다렸어요. 평균은 {B['avg']}밀리초인데, 바로 본 고객의 시간과도 기다린 고객의 시간과도 멀어요. 느리다는 문의는 뒤쪽 고객이 하기 때문에 부하 테스트에서는 95번째 고객의 시간을 봐요. 19강의 load.py가 출력한 느린 5%도 같은 값이에요. 100번째 값은 어쩌다 한 번 느린 요청까지 들어가서 실행할 때마다 크게 달라져요. 50명이 보낸 상품 목록 요청은 {B['reqs']}번이고, 그림은 비율에 맞춰 100명으로 바꿔 그렸어요.")

o = d.page("time", P3, "오래 재면 느린 5%가 작게 나와요")
o.append(table(96, 200, 1728, [("재는 시간", 480), ("상품 목록 요청 수", 500), ("느린 5%", 748)],
               [["15초", f"{st('before', key='reqs')}번", f"{B95:,}ms"], ["30초", f"{st('before30', key='reqs')}번", f"{B30:,}ms"]], 38, 120, attrs=STAGGER(1, 90), colors={(0, 2): RED, (1, 2): OR}))
o.append(note_box(96, 580, 830, "느린 요청은 처음 몇 초에만 나와요. 오래 잴수록 " + b("빠른 요청이 더 많이 섞여요", SRV) + ".", SRV, 2, 37))
o.append(note_box(990, 580, 834, "서버 코드는 그대로이고 " + b("재는 시간", OR) + "만 바꿨어요.", OR, 2, 37))
o.append(caption(790, "비교할 때는 고객 수, 접속 속도, 재는 시간을 똑같이 맞춰요", 3, size=44))
d.save("time", o, f"같은 서버를 15초 재면 느린 5%가 {B95:,}밀리초이고, 30초 재면 {B30:,}밀리초예요. 코드를 고치지 않았는데 숫자가 좋아졌어요. 느린 요청은 로그인이 몰리는 처음 몇 초에만 나오고, 그 뒤로는 빠른 요청이 쌓여서 느린 요청의 비율이 줄기 때문이에요. 그래서 고치기 전과 후를 비교할 때는 조건을 똑같이 맞춰요. 다른 사람이 보여 준 숫자도 몇 명을 몇 초 동안 쟀는지 모르면 비교할 수 없어요. 여기서는 로그인이 몰리는 순간을 보려고 15초만 재요. 15초는 다섯 번, 30초는 세 번 실행해서 가운데 값을 적었어요.")

o = d.page("criterion", P3, "통과 기준은 재기 전에 적어요")
CK = LOC[LOC.index("@events.quitting"):].rstrip()
c1 = C(96, 196, 1728, CK, "locustfile.py", 28, lh=1.5)
o.append(c1.html())
sp, last_ = lspots(c1, [("get_response_time_percentile", 1, RED), ("fail_ratio", 1, OR), ("if slow > 500", 2, SRV)])
o += sp
t1 = T(96, c1.top + c1.h + 30, 1728, [("cmd", CMD), ("err", limit_line("check")), ("cmd", "echo $?"), ("err", str(SC["check"][0]["exit"]))], 28, lh=1.55)
o.append(f'<div{rise(last_)} style="position:absolute;left:0;top:0">{t1.html()}</div>')
o.append(note_box(96, t1.top + t1.h + 34, 1728, "상품 목록의 느린 5%가 " + b("500ms", SRV) + "를 넘거나 실패한 요청이 있으면 " + b("종료 코드 1", RED) + "로 끝나요.", SRV, last_, 36))
d.save("criterion", o, "결과를 먼저 보면 나온 숫자에 맞춰 기준을 느슨하게 잡기 쉬워요. 그래서 재기 전에 기준을 적어요. 여기서는 상품 목록의 느린 5%가 0.5초 이하면 통과로 정했어요. 서비스마다 고객이 기다릴 수 있는 시간이 다르니 상황에 맞게 정하면 돼요. events.quitting에 등록한 함수는 테스트가 끝날 때 한 번 실행돼요. stats에서 상품 목록의 기록을 꺼내 95번째 값을 구하고, 기준을 넘으면 process_exit_code를 1로 바꿔요. 명령은 끝날 때 종료 코드라는 숫자를 하나 남겨요. 0이면 성공이고 나머지는 실패예요. 23강에서 GitHub이 빨간 X를 표시한 것도 이 숫자를 보고 한 일이에요. 실패한 요청이 있으면 Locust가 스스로 1로 끝내지만, 느린 것은 확인하지 않아서 직접 적어야 해요. echo 달러 물음표는 방금 끝난 명령의 종료 코드를 출력해요.")

# ================================================================ part 4
o = d.page("suspect", P4, "로그인은 상품 목록보다 스무 배 넘게 걸려요")
t1 = T(96, 200, 1728, [("cmd", 'curl … localhost:8000/products'), ("ok", out("alone", 0)), ("cmd", 'curl … localhost:8000/token -d "username=haneul" -d "password=…"'), ("err", out("alone", 1))], 30, "아무도 없을 때 한 번씩", lh=1.6)
o += [t1.html()]
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "13강의 비밀번호 해시는 " + b("일부러 느리게", HASH) + " 만들어져 있어요. 유출돼도 원래 비밀번호를 알아내기 어렵게 하려는 거예요.", HASH, 1, 36))
o.append(note_box(990, yy, 834, "해시를 계산하는 동안 " + b("CPU를 계속 써요", RED) + ". 데이터베이스를 기다리는 시간과는 달라요.", RED, 2, 36))
o.append(caption(yy + 220, "상품 목록은 해시를 계산하지 않는데도 함께 느려졌어요", 3, size=44))
d.save("suspect", o, f"원인을 좁히려고 아무도 없을 때 하나씩 쟀어요. 상품 목록은 {PRODUCT1:.0f}밀리초, 로그인은 {LOGIN1:.0f}밀리초예요. 로그인에서 오래 걸리는 부분은 비밀번호 해시예요. 13강에서 쓴 argon2는 일부러 계산을 많이 해요. 데이터베이스가 유출돼도 비밀번호를 하나씩 넣어 보기 어렵게 하려는 거라서, 이 계산을 가볍게 바꾸면 안 돼요. 데이터베이스를 기다리는 일과 달리 해시는 계산하는 내내 CPU를 써요. 그런데 상품 목록은 해시를 계산하지 않아요. 왜 함께 느려졌는지는 다음 장에서 코드를 보며 찾아요. curl의 긴 옵션은 줄여 적었고, 전체 명령은 README에 있어요." + TIMEN, part=("p4", "상품 목록이 느려지는 원인 고치기"))

o = d.page("turns", P4, "로그인이 연결 자리 열 개를 모두 차지해요")
c1 = C(96, 196, 760, "\n".join([l for l in DBPY.split("\n") if l.startswith(("SIZE", "turns"))]) + "\n\n\n" + part_of(DBPY, "def get_conn"), "db.py", 27, lh=1.5)
c2 = C(96, c1.top + c1.h + 24, 760, '@router.get(\n    "",\n    dependencies=[\n        Depends(wait_turn, scope="function")\n    ],\n)', "products.py", 25, lh=1.5)
assert '@router.get("", dependencies=[Depends(wait_turn, scope="function")])' in step_file("s224", "products.py")
o += [c1.html(), c2.html(), c1.box(1, None, "Semaphore(SIZE)", DB), c1.box(2, None, "wait_turn", DB), c2.box(3, None, "wait_turn", DB)]
o.append(say(930, 196, "연결을 쓸 수 있는 자리 10개", DB, 32, 894, 1))
for k in range(10):
    o.append(block(930 + (k % 5) * 180, 256 + (k // 5) * 108, 164, 92, "로그인", HASH, 2, 28))
o.append(say(930, 494, "기다리는 요청", SUB, 32, 894, 3))
for k in range(10):
    q = k in (3, 7)
    o.append(block(930 + (k % 5) * 180, 554 + (k // 5) * 108, 164, 92, "상품 목록" if q else "로그인", CLI if q else "#B9A9D6", 3, 28))
o.append(note_box(930, 800, 894, "해시를 계산하는 동안에도 자리를 차지해요. 상품 목록은 " + b("앞의 로그인이 끝나야", RED) + " 실행돼요.", RED, 4, 34))
d.save("turns", o, "19강에서 연결 풀을 넣으면서 asyncio.Semaphore로 데이터베이스 연결을 쓰는 요청을 한 번에 열 개로 제한했어요. 이렇게 동시에 실행되는 수를 제한하는 도구를 세마포어라고 해요. 자리가 열 개 있고, 자리를 얻은 요청만 연결을 쓴다고 보면 돼요. 로그인도 get_conn을 쓰기 때문에 자리를 하나 차지해요. 그런데 고객 정보를 조회한 다음 비밀번호를 해시하는 동안에도 자리를 돌려주지 않아요. 50명이 한꺼번에 로그인하면 로그인이 열 자리를 모두 써요. 상품 목록은 Redis에서 바로 읽을 때도 자리를 먼저 얻어야 해서 앞의 로그인이 끝날 때까지 기다려요. products.py의 긴 줄은 나눠 적었어요.")

o = d.page("bigger", P4, "연결 수나 서버 프로세스를 늘려 보기")
o.append(table(96, 196, 1728, [("50명이 한꺼번에", 760), ("상품 목록의 느린 5%", 484), ("가장 느린 고객", 484)],
               [["고치기 전", f"{B95:,}ms", sec(st('before', key='max'))], ["연결 10개를 40개로", f"{st('pool40')}ms", sec(st('pool40', key='max'))], ["서버 프로세스 네 개 (--workers 4)", f"{st('workers4')}ms", sec(st('workers4', key='max'))]],
               36, 108, attrs=STAGGER(1, 90), colors={(0, 1): RED, (1, 1): OR, (2, 1): OR}))
o.append(note_box(96, 640, 830, "500ms 기준을 통과했어요. 대신 로그인 " + b("40개를 함께 계산", HASH) + "하느라 CPU를 모두 써요.", HASH, 2, 36))
o.append(note_box(990, 640, 834, "고객이 더 늘면 40자리도 " + b("로그인이 모두 차지해요", RED) + ". 5파트에서 200명을 보내서 확인해요.", RED, 3, 36))
o.append(caption(850, "자리를 늘려도 로그인과 상품 목록은 여전히 같은 자리를 써요", 4, size=44))
d.save("bigger", o, f"먼저 떠오르는 두 가지 방법을 해 봤어요. db.py의 SIZE를 40으로 바꾸면 느린 5%가 {st('pool40')}밀리초로 줄어요. fastapi run에 --workers 4를 붙여 서버 프로세스를 네 개로 늘리면 {st('workers4')}밀리초예요. 둘 다 기준을 통과하지만 상품 목록과 로그인이 같은 자리를 쓰는 것은 그대로라서, 고객이 늘면 다시 기다려야 해요. 연결 수를 계속 늘릴 수도 없어요. 19강에서 본 것처럼 PostgreSQL이 받는 연결은 기본값이 100개이고, 프로세스마다 연결 풀이 따로 생기기 때문에 프로세스 수를 곱해서 계산해야 해요.")

TICK = " ".join(f"{n} 개면 상품 목록의 느린 5%가 {st(k)}밀리초, 로그인이 {sec(st(k, "POST /token"))}였어요." for n, k in (("한", "tickets1"), ("두", "after"), ("네", "tickets4"), ("여덟", "tickets8")))
o = d.page("fix", P4, "가입과 로그인은 한 번에 두 개만 처리하기")
FX = AUTH[AUTH.index("login_turns ="):AUTH.index("def make_token")].rstrip() + "\n\n\n# …\n" + '@router.post("/users", status_code=201, dependencies=slow)\n# …\n@router.post("/token", dependencies=slow)'
assert all(l in AUTH for l in FX.split("\n") if l and l != "# …")
c1 = C(96, 196, 1100, FX, "auth.py", 29, lh=1.48)
o.append(c1.html())
sp, last_ = lspots(c1, [("Semaphore(2)", 1, HASH), ("async def wait_login", 3, SRV), ("slow =", 1, OR), ('@router.post("/users"', 3, HASH)])
o += sp
o.append(note_box(1250, 216, 574, "로그인용 세마포어를 " + b("자리 두 개", HASH) + "로 따로 만들어요.", HASH, 1, 34))
o.append(note_box(1250, 376, 574, "19강의 " + m("wait_turn", SRV) + "과 같은 방식이에요.", SRV, 2, 34))
o.append(note_box(1250, 536, 574, "함수가 끝나면 " + b("바로 자리를 돌려줘요", OR) + ".", OR, 3, 34))
o.append(note_box(1250, 660, 574, "해시하는 주소 " + b("두 곳", HASH) + "에만 넣어요.", HASH, 4, 34))
o.append(caption(c1.top + c1.h + 36, "로그인이 몰려도 연결 자리 여덟 개는 다른 요청이 쓸 수 있어요", last_, size=40))
d.save("fix", o, "auth.py에 로그인만 쓰는 세마포어를 자리 두 개로 만들어요. 19강에서 쓴 asyncio.Semaphore와 같아요. wait_login은 자리를 얻은 다음 요청을 실행하고, 끝나면 자리를 돌려줘요. 비밀번호를 해시하는 주소는 가입과 로그인 두 곳이라서 두 곳의 dependencies에 넣어요. 함수 안에서 쓸 값이 없기 때문에 매개변수로 받지 않아도 돼요. scope를 function으로 적으면 함수가 끝나는 대로 자리를 돌려줘요. 자리 수는 재 보고 정했어요. " + TICK + " 두 개일 때 상품 목록이 빠르고 로그인도 느려지지 않았어요. 알맞은 수는 컴퓨터마다 다르니 직접 재서 정해요.")

o = d.page("order", P4, "연결 자리보다 로그인 자리를 먼저 얻어요")
XS = [("로그인", 246, HASH), ("로그인 자리 2개", 720, HASH), ("연결 자리 10개", 1194, DB), ("상품 목록", 1674, CLI)]
for n_, x, c_ in XS:
    o.append(lane(x, 196, 300, n_, c_)); o.append(vline(x, 274, 700))
o.append(step_on(246, 712, 370, "로그인 자리를 기다려요", HASH, 1, 28))
o.append(step_on(720, 1186, 450, "한 번에 두 개만 들어가요", HASH, 2, 28))
o.append(step_on(1674, 1202, 530, "빈자리가 있어 바로 실행돼요", CLI, 3, 28))
o.append(block(1054, 590, 280, 84, "로그인 2 · 빈자리 8", DB, 3, 28))
o.append(note_box(96, 740, 830, "데코레이터의 " + m("dependencies", OR) + "가 매개변수의 " + m("Depends", OR) + "보다 " + b("먼저", OR) + " 실행돼요.", OR, 4, 36))
o.append(note_box(990, 740, 834, "순서가 반대면 로그인이 연결 자리를 " + b("차지한 채 기다려서", RED) + " 고치기 전과 같아져요.", RED, 5, 36))
d.save("order", o, "제한이 두 개가 됐으니 어느 자리를 먼저 얻는지가 중요해요. 로그인은 먼저 로그인 자리를 기다리고, 이때는 연결 자리를 차지하지 않아요. 한 번에 두 개만 연결 자리로 넘어가니 열 자리 가운데 여덟 자리는 로그인이 몰려도 비어 있어요. 그래서 상품 목록이 바로 실행돼요. FastAPI는 데코레이터의 dependencies에 적은 것을 함수의 매개변수에 적은 Depends보다 먼저 실행해요. 지금 코드는 이 순서를 따라요. 반대로 연결 자리를 먼저 얻고 로그인 자리를 기다리면, 로그인 열 개가 연결 자리를 모두 차지하고 그 가운데 여덟 개는 기다리기만 해요. 세마포어를 두 개 쓸 때는 자리가 적은 쪽을 먼저 얻게 해요.")

o = d.page("after", P4, "로그인 시간은 그대로이고 상품 목록은 빨라졌어요")
o.append(table(96, 196, 1728, [("50명이 한꺼번에 · 느린 5%", 720), ("고치기 전", 504), ("고친 후", 504)],
               [["상품 목록", f"{B95:,}ms", f"{A95}ms"], ["상품 하나", f"{st('before', 'GET /products/{id}'):,}ms", f"{st('after', 'GET /products/{id}')}ms"], ["로그인", f"{st('before', 'POST /token'):,}ms", f"{st('after', 'POST /token'):,}ms"]],
               38, 108, attrs=STAGGER(1, 90), colors={(0, 1): RED, (0, 2): SRV, (1, 1): RED, (1, 2): SRV}))
t1 = T(96, 660, 1728, [("cmd", CMD), ("ok", limit_line("after")), ("cmd", "echo $?"), ("ok", str(SC["after"][0]["exit"]))], 28, lh=1.5)
o.append(f'<div{rise(2)} style="position:absolute;left:0;top:0">{t1.html()}</div>')
o.append(note_box(96, t1.top + t1.h + 30, 1728, "계산할 비밀번호 수가 그대로라서 " + b("로그인 시간은 거의 같아요", HASH) + ". 대신 다른 요청이 로그인을 기다리지 않아요.", HASH, 3, 36))
d.save("after", o, f"조건을 똑같이 맞춰 다시 쟀어요. 상품 목록의 느린 5%가 {B95:,}밀리초에서 {A95}밀리초로 줄었어요. 로그인은 {st('before', 'POST /token'):,}밀리초에서 {st('after', 'POST /token'):,}밀리초로 거의 그대로예요. 계산할 비밀번호 수가 줄지 않았기 때문이에요. 한 번에 두 개씩만 처리하는데도 로그인이 더 느려지지 않은 이유는 CPU 코어가 네 개뿐이라서, 전에 열 개를 함께 계산할 때도 코어를 나눠 썼기 때문이에요. 종료 코드는 0으로 바뀌었어요. 고치기 전과 후 모두 다섯 번씩 실행해서 가운데 값을 적었어요.")

o = d.page("again", P4, "고친 뒤 기능 테스트 다시 실행하기")
t1 = T(96, 200, 1728, [("cmd", "uv run pytest -q"), ("ok", out("api_after").split("\n")[-1])], 30, "~/shop-api", lh=1.65)
t2 = T(96, t1.top + t1.h + 36, 1728, [("cmd", "npx playwright test")] + [("ok", l) for l in out("e2e_after").split("\n")], 28, "~/my-shop · 켜 둔 서버는 끄고", lh=1.6)
o += [t1.html(), t2.html(), t1.box(1, None, "66 passed", SRV), t2.box(2, None, "4 passed", SRV)]
yy = t2.top + t2.h + 50
o.append(note_box(96, yy, 830, "로그인 코드를 고쳤으니 " + b("로그인 테스트", SRV) + "가 통과하는지부터 봐요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, "E2E 테스트가 서버를 직접 켜니 " + b("켜 둔 서버를 끄고", RED) + " 실행해요.", RED, 2, 36))
d.save("again", o, "속도를 높이려고 실행 순서를 바꾸거나 응답을 저장해 쓰다 보면 응답 내용이 틀려질 수 있어요. 그래서 고친 다음에는 기능 테스트를 다시 실행해요. API 테스트 66개와 25강의 E2E 테스트 4개가 모두 통과해요. 부하 테스트에 쓴 서버가 켜져 있으면 E2E 테스트가 이미 사용 중인 주소라고 알려 주니 먼저 꺼요. 통과하면 locustfile.py까지 함께 커밋해요. 다음에 로그인 코드를 고치는 사람도 같은 조건으로 다시 잴 수 있어요.")

# ================================================================ part 5
o = d.page("kinds", P5, "목적에 따라 나눈 부하 테스트 네 종류")
KN = [("부하", "예상만큼 올 때", "-u 50 -r 50 -t 15s", "기준을 지키는지", CLI, [40, 78, 78, 78, 78, 78]), ("스트레스", "계속 늘릴 때", "-u 50, 100, 200, 400", "몇 명부터 느려지는지", OR, [20, 40, 60, 84, 108, 130]),
      ("스파이크", "갑자기 몰릴 때", "-u 200 -r 200 -t 20s", "버티고 회복하는지", RED, [14, 14, 130, 130, 14, 14]), ("오래 켜기", "오래 유지할 때", "-u 50 -r 50 -t 5m", "메모리와 연결이 안 느는지", SRV, [60, 60, 60, 60, 60, 60])]
for k, (h1, q_, a_, s_, c_, hs) in enumerate(KN):
    x = 96 + k * 444
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:200px;width:396px;height:560px;box-sizing:border-box;background:#FFFFFF;border:3px solid {LINE};border-top:8px solid {c_};border-radius:0 0 16px 16px"></div>')
    for j, h_ in enumerate(hs):
        o.append(f'<div{fade(k + 1)} style="position:absolute;left:{x + 36 + j * 55}px;top:{380 - h_}px;width:46px;height:{h_}px;border-radius:6px 6px 0 0;background:{c_}"></div>')
    o += [say(x + 30, 408, h1, c_, 40, 340, k + 1, 900), say(x + 30, 476, q_, INK, 32, 340, k + 1), say(x + 30, 556, m(a_, c_), c_, 24, 350, k + 1), say(x + 30, 636, s_, SUB, 29, 340, k + 1, 400)]
o.append(caption(820, "locustfile.py 하나로 네 종류를 모두 실행하고, 명령의 숫자만 바꿔요", 5, size=44))
d.save("kinds", o, "지금까지는 첫 번째인 부하 테스트를 했어요. 예상한 만큼 고객이 왔을 때 기준을 지키는지 확인했어요. 두 번째 스트레스 테스트는 고객을 점점 늘려서 몇 명부터 느려지는지 찾아요. 세 번째 스파이크 테스트는 행사 문자를 보낸 직후처럼 고객이 갑자기 몰렸다가 빠지는 상황을 만들어요. 네 번째는 같은 부하를 오래 유지해요. 메모리가 조금씩 늘거나 연결을 돌려주지 않는 문제는 몇 분 만에는 드러나지 않아서, 회사에서는 몇 시간씩 실행하기도 해요. 이 강의에서는 5분만 해요. 영어로는 load, stress, spike, soak라고 불러요. 막대는 시간에 따른 고객 수예요.", part=("p5", "부하 테스트의 네 종류"))

EM = L["empty"]["table"]
o = d.page("empty", P5, "200명을 보냈더니 0ms로 통과했어요")
t1 = T(96, 196, 1728, [("cmd", SC["empty"][0]["cmd"]), ("ok", limit_line("empty"))] + summary("empty", *[k for k in EM if k != "Aggregated"]) + [("cmd", "echo $?"), ("ok", str(SC["empty"][0]["exit"]))], 30, "고치기 전의 코드로", lh=1.45)
o += [t1.html(), t1.box(1, 1, "0ms", RED), t1.box(2, t1.find("/products"), "0", RED)]
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 830,  m("/products", CLI) + "의 요청 수가 " + b("0", RED) + "이에요. 8초 동안 아무도 상품 목록을 요청하지 못했어요.", RED, 2, 36))
o.append(note_box(990, yy, 834, "잰 값이 없으면 0ms로 나와요. 0은 500보다 작아서 " + b("통과", OR) + "로 끝났어요.", OR, 3, 36))
o.append(caption(yy + 180, "통과했을 때도 요청 수(# reqs)를 먼저 확인해요", 4, size=44))
d.save("empty", o, "고치기 전의 코드로 200명을 한꺼번에 보냈어요. 50명일 때도 기준을 넘었던 코드인데 느린 5%가 0밀리초로 나오고 통과했어요. 이유는 표에 있어요. 상품 목록 줄의 # reqs가 0이에요. 200명이 모두 가입하고 로그인하느라 8초가 지나도록 아무도 상품 목록을 요청하지 못했어요. 고객이 상품을 하나도 못 봤는데 테스트는 통과했어요. 25강에서 처음부터 통과하는 테스트는 무엇을 확인하는지 알기 어렵다고 한 것과 같은 문제예요. 결과를 읽을 때는 요청 수부터 확인해요.")

o = d.page("viewer", P5, "상품 목록만 보는 고객 열 명 추가하기")
VW = LOC[LOC.index("class Viewer"):LOC.index("@events.quitting")].rstrip()
c1 = C(96, 200, 960, VW, "locustfile.py", 32, lh=1.55)
o += [c1.html(), c1.box(1, None, "Viewer", CLI), c1.box(2, None, "fixed_count = 10", OR)]
o.append(note_box(1120, 230, 704, "로그인하지 않고 " + b("상품 목록만 보는 고객", CLI) + "이에요. 접속하자마자 목록을 요청해요.", CLI, 1, 36))
o.append(note_box(1120, 440, 704, m("fixed_count", OR) + "는 전체 고객 수와 상관없이 이 고객을 " + b("항상 열 명", OR) + "으로 유지해요.", OR, 2, 36))
o.append(caption(c1.top + c1.h + 60, "로그인이 밀려 있어도 상품 목록의 응답 시간을 계속 재요", 3, size=44))
o.append(say(96, c1.top + c1.h + 150, "200명을 보내도 상품 목록의 요청 수가 0이 되지 않아요", SUB, 34, 1728, 3, 400))
d.save("viewer", o, "고객 종류를 하나 더 만들어요. Viewer는 로그인하지 않고 상품 목록만 봐요. 실제 쇼핑몰에도 로그인하지 않고 둘러보는 고객이 많아요. fixed_count를 10으로 적으면 전체가 50명이든 200명이든 이 고객은 항상 열 명이고, Locust가 다른 고객보다 먼저 접속시켜요. 그래서 로그인이 밀려 있는 동안에도 상품 목록의 응답 시간이 기록돼요. 한 파일에 클래스를 여러 개 적으면 Locust가 모두 섞어서 실행해요.")

o = d.page("spike", P5, "200명이 몰려도 상품 목록은 바로 나와요")
o.append(table(96, 196, 1728, [("200명이 한꺼번에 · 느린 5%", 720), ("상품 목록", 504), ("로그인", 504)],
               [["고치기 전", sec(st("spike_before")), sec(st("spike_before", "POST /token"))], ["연결만 40개로", sec(st("spike_pool40")), sec(st("spike_pool40", "POST /token"))], ["서버 프로세스만 네 개로", sec(st("spike_workers4")), sec(st("spike_workers4", "POST /token"))], ["로그인 자리 두 개", sec(st("spike_after")), sec(st("spike_after", "POST /token"))]],
               37, 94, attrs=STAGGER(1, 90), colors={(0, 1): RED, (1, 1): RED, (2, 1): RED, (3, 1): SRV}))
o.append(note_box(96, 680, 830, "연결이나 프로세스만 늘린 방법은 " + b("200명에서 다시 느려졌어요", RED) + ". 50명일 때는 기준을 통과했어요.", RED, 2, 37))
o.append(note_box(990, 680, 834, "로그인 자리를 따로 두면 고객이 네 배로 늘어도 상품 목록이 " + b("거의 그대로", SRV) + "예요.", SRV, 3, 37))
o.append(caption(880, "로그인은 여전히 7초 넘게 걸려요. 다음 장에서 이유를 확인해요", 4, size=44))
d.save("spike", o, f"상품 목록만 보는 고객을 추가하고 200명을 한꺼번에 보냈어요. 고치기 전에는 상품 목록도 {sec(st('spike_before'))}가 걸려요. 4파트에서 기준을 통과했던 연결 40개는 {sec(st('spike_pool40'))}예요. 로그인이 40자리도 모두 차지했기 때문이에요. 서버 프로세스를 네 개로 늘려도 {sec(st('spike_workers4'))}예요. 로그인 자리를 따로 둔 코드는 {sec(st('spike_after'))}예요. 로그인은 네 경우 모두 7초에서 9초 사이예요. 가입과 로그인을 합쳐 비밀번호를 380번 계산해야 하는데, 이 컴퓨터는 1초에 스물다섯 번쯤 계산하기 때문이에요. 이 시간은 자리를 나눠서 줄일 수 없어요.")

o = d.page("stress", P5, "고객을 두 배씩 늘리며 한계 찾기")
UPS = [50, 100, 200, 400]
tb = [[f"{n}명", f"{st(f'up{n}')}ms", sec(st(f"up{n}", "POST /token", "med")), f"{n - 10}명 가운데 {st(f'up{n}', 'POST /token', 'reqs')}명"] for n in UPS]
o.append(table(96, 196, 1728, [("한꺼번에 온 고객", 440), ("상품 목록의 느린 5%", 440), ("로그인의 가운데 값", 440), ("30초 안에 로그인한 고객", 408)], tb, 37, 98, attrs=STAGGER(1, 90), colors={(k, 2): (SRV if k == 0 else OR if k < 2 else RED) for k in range(4)} | {(k, 1): SRV for k in range(4)}))
o.append(note_box(96, 700, 830, "상품 목록은 기준을 지켰어요. 로그인은 고객이 두 배면 " + b("시간도 두 배쯤", OR) + " 걸려요.", OR, 2, 36))
o.append(note_box(990, 700, 834, "로그인이 느린 이유는 " + b("CPU가 부족해서", RED) + "예요. 코어를 늘려야 시간이 줄어요.", RED, 3, 36))
o.append(caption(890, "비용을 들이기 전에, 이만큼 몰릴 일이 실제로 있는지 확인해요", 4, size=42))
d.save("stress", o, "고친 코드로 고객을 두 배씩 늘리며 30초씩 쟀어요. 상품 목록은 고객이 늘어도 기준을 지켜요. 이번에는 고객 가운데 열 명이 로그인하지 않아서, 앞에서 50명을 쟀을 때보다 로그인이 조금 짧아요. 로그인 시간은 고객 수를 따라 길어져요. 자리를 나눠도 계산할 비밀번호 수는 그대로이기 때문이에요. 로그인까지 빠르게 하려면 CPU 코어가 더 많은 컴퓨터를 쓰거나 컴퓨터를 여러 대 써야 해요. 4파트의 --workers는 같은 컴퓨터에서 프로세스만 늘려서 CPU는 그대로예요. 코어를 늘리면 로그인 자리 수도 다시 재서 정해요. 24강에서 사진 기능을 다른 서버로 나눈 것처럼 로그인만 따로 떼어 내는 방법도 있어요. 다만 400명이 1초 안에 로그인할 일이 실제로 있는지 먼저 확인해요. 없다면 여기서 멈춰도 되고, 가끔 있다면 화면에 기다려 달라는 안내를 보여 주는 방법도 있어요.")

SK = L["soak"]
o = d.page("soak", P5, "5분 동안 메모리와 연결 수 확인하기")
o.append(table(96, 196, 1100, [("지난 시간", 340), ("서버 메모리", 380), ("데이터베이스 연결", 380)], [[f"{t_ // 60}분 {t_ % 60}초" if t_ >= 60 else f"{t_}초", f"{r_}MB", f"{c_}개"] for t_, r_, c_ in SK["marks"]], 32, 82, attrs=STAGGER(1, 60)))
o.append(note_box(1260, 230, 564, "메모리가 " + b("거의 늘지 않았어요", SRV) + ". 메모리 누수가 있으면 시간이 갈수록 계속 늘어요.", SRV, 2, 35))
o.append(note_box(1260, 470, 564, "연결은 다섯 개로 그대로예요. 돌려주지 않는 코드가 있으면 " + b("10개까지 차고", DB) + " 다음 요청이 멈춰요.", DB, 3, 35))
t1 = T(96, 830, 1728, [("cmd", SC["soak"][0]["cmd"]), ("ok", limit_line("soak"))], 27, lh=1.55)
o.append(t1.html())
d.save("soak", o, f"50명을 5분 동안 유지하면서 서버의 메모리와 데이터베이스 연결 수를 봤어요. 메모리는 20초가 지났을 때와 5분이 다 됐을 때가 거의 같아요. 비밀번호 하나를 해시할 때 메모리를 64MB쯤 쓰지만 끝나면 반납해요. 연결 수도 풀의 크기인 열 개를 넘지 않았어요. 빌린 연결을 돌려주지 않는 코드가 있으면 이 숫자가 10까지 차고, 그다음 요청은 연결을 받지 못해요. 이런 문제는 15초만 재면 보이지 않을 수 있어요. 회사에서는 밤새 실행하기도 하는데, 이 강의에서는 방법을 익히려고 5분만 했어요. 메모리는 작업 관리자나 활성 상태 보기에서 python을 찾아 확인해요. 연결 수는 pg_stat_activity에서 조회했고, 명령은 README에 있어요.")

# ================================================================ part 6
o = d.page("when", P6, "준비할 것이 많은 테스트일수록 가끔 실행해요")
for k, (h1, w_, t_, c_, wd) in enumerate((("화면, API 테스트", "저장할 때마다, PR마다", f"화면 1초, API {nums('api', unit='s')[-1]:.0f}초쯤. API는 23강의 자동 검사가 실행해요", SRV, 1728), ("E2E 테스트", "배포하기 전에", "네 개에 8초쯤. 서버 두 개와 브라우저를 함께 켜야 해요", OR, 1300), ("부하 테스트", "오래 걸리는 기능을 추가했을 때, 큰 행사 전에", "몇 분. 다른 프로그램을 끄고 내 컴퓨터에서 실행해요", RED, 872))):
    y = 210 + k * 190
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:420px;height:150px;border-radius:16px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:40px;font-weight:900;color:#FFFFFF", h1) + "</div>")
    o += [say(560, y + 20, w_, INK, 38, 1260, 1), say(560, y + 84, t_, SUB, 31, 1260, 1, 400)]
o.append(note_box(96, 800, 1728, "GitHub Actions는 실행할 때마다 속도가 달라서, PR마다 부하 테스트를 하면 " + b("코드가 같아도 실패", RED) + "할 수 있어요.", RED, 2, 37))
o.append(caption(920, "locustfile.py를 커밋해 두면 누구나 같은 조건으로 다시 잴 수 있어요", 3, size=40))
d.save("when", o, "세 가지 테스트를 언제 실행할지 정해요. 화면 테스트와 API 테스트는 명령 하나로 끝나니 자주 실행해요. API 테스트는 23강에서 PR마다 자동으로 실행되게 했어요. E2E 테스트는 서버 두 개와 브라우저를 함께 켜야 해서 배포하기 전에 실행해요. 부하 테스트는 로그인처럼 오래 걸리는 기능을 추가했을 때나 고객이 몰릴 행사를 앞두고 실행해요. GitHub Actions는 다른 사람의 작업과 컴퓨터를 나눠 써요. 같은 코드가 어떤 날은 통과하고 어떤 날은 실패하는데, 그런 일이 잦으면 진짜 문제가 생겨도 실패 표시를 무시하게 돼요. 내 컴퓨터에서 고치기 전과 후를 이어서 재는 편이 더 정확해요.", part=("p6", "테스트마다 실행하는 시점"))

o = d.page("faults", P6, "이 문제는 어떤 테스트가 찾아낼까요?")
FQ = [("합계를 계산할 때 수량을 빼먹었어요", "화면 테스트", CLI), ("다른 고객의 주문까지 보여 줘요", "API 테스트", SRV), ("화면이 토큰을 보내지 않아요", "E2E 테스트", OR), ("저장하지 않고 주문 번호만 응답해요", "E2E 테스트", OR), ("로그인이 몰리면 상품 목록이 느려요", "부하 테스트", RED), ("새로 온 고객이 주문 버튼을 못 찾아요", "사람이 직접 확인", SUB)]
for k, (t_, a_, c_) in enumerate(FQ):
    x, y = 96 + (k % 2) * 888, 200 + (k // 2) * 200
    o.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:168px;box-sizing:border-box;background:#FFFFFF;border:3px solid {LINE};border-radius:16px;padding:26px 34px">' + p(f"font-size:36px;font-weight:700;color:{INK}", t_) + "</div>")
    o.append(say(x + 34, y + 92, a_, c_, 36, 770, k // 2 + 1, 900))
o.append(caption(830, "먼저 짐작해 보고 한 줄씩 확인해요", None, size=38, color=SUB))
o.append(caption(910, "테스트마다 찾아내는 문제가 달라서 하나로는 부족해요", 4, size=42))
d.save("faults", o, "지금까지 본 문제를 모았어요. 정답을 보기 전에 어떤 테스트가 찾아낼지 짐작해 봐요. 합계 계산은 React 15강의 화면 테스트가, 다른 고객의 주문이 보이는 문제는 23강의 API 테스트가 찾아냈어요. 토큰을 보내지 않거나 저장하지 않는 문제는 25강의 E2E 테스트에서만 드러났어요. 로그인이 몰릴 때 상품 목록이 느려지는 문제는 이번 부하 테스트로 찾았고, 그동안 나머지 테스트는 모두 통과했어요. 마지막은 버튼이 있고 눌리기도 하는데 고객이 어디 있는지 모르는 경우라서 어떤 테스트로도 알 수 없어요. 다른 사람에게 직접 써 보게 하는 것이 가장 빨라요.")

d.trouble([("ConnectionRefusedError", "서버가 켜져 있지 않아요", "첫 번째 터미널에서 fastapi run 실행하기"), ("KeyError: 'access_token'", "로그인이 거절됐어요", "locust Customer … -u 1로 한 명만 보내기"), ("테스트용 저장소가 아니라서 …", "--env-file을 빠뜨렸어요", "uv run --env-file .env.load e2e_reset.py"),
           ("POST /token 429", "같은 이름으로 여러 번 로그인했어요", "이름에 uuid4 넣기"), ("느린 5% 0ms로 통과", "상품 목록을 한 번도 요청하지 못했어요", "Viewer를 추가하고 # reqs 확인하기"), ("실행할 때마다 숫자가 달라요", "다른 프로그램도 CPU를 써요", "프로그램을 끄고 세 번 재서 가운데 값 쓰기"),
           ("Address already in use (8089)", "Locust 웹 화면이 이미 켜져 있어요", "그 터미널에서 Ctrl+C 누르기")],
          "두 번째 줄의 KeyError가 가장 자주 나와요. 로그인에 실패하면 응답에 토큰이 없어서, 토큰을 꺼내는 줄에서 오류가 나요. locust 뒤에 Customer를 적고 -u 1로 한 명만 보낸 다음, 어느 주소가 실패하는지 표에서 확인해요. Customer를 적지 않으면 상품 목록만 보는 고객이 먼저 접속해서 로그인을 확인할 수 없어요. 숫자가 조금씩 달라지는 것은 정상이에요. 화상 회의를 끄고 브라우저 탭을 닫은 다음 세 번 재서 가운데 값을 써요.")
d.recap([("고객이 한꺼번에 몰릴 때", "고객을 코드로 적기", "HttpUser, on_start, @task(6)", CLI),
         ("결과를 읽을 때", "느린 5%와 요청 수", "95% 열, # reqs", RED),
         ("통과를 판단할 때", "기준 먼저 적기", "events.quitting, process_exit_code", OR),
         ("가벼운 요청도 느릴 때", "로그인 자리 따로 두기", "Semaphore(2), dependencies=slow", HASH),
         ("로그인까지 빨라야 할 때", "CPU 코어 늘리기", "그만큼 몰릴지 먼저 확인", SRV)],
        "27강에서는 상황에 맞는 상태 코드를 골라요. 이제 쇼핑몰에는 화면, API, E2E, 부하 테스트가 모두 있어요.",
        "이번 강의에서 쓴 방법을 상황별로 모았어요. 서비스가 느려지면 서버부터 늘리기 쉬운데, 그 전에 어떤 요청이 다른 요청을 기다리게 하는지 확인해요. 더 해 보고 싶으면 영수증 받기나 사진 올리기 가운데 하나를 골라 고객의 행동에 추가하고, 상품 목록이 다시 느려지는지 재 보세요. 다음 27강에서는 상황에 맞는 상태 코드를 골라요.")
d.cheatsheet("부하 테스트", ("Locust", CLI, [("class Customer(HttpUser)", "고객 한 명"), ("wait_time = between(1, 3)", "요청한 뒤 쉬는 시간"), ("def on_start(self)", "접속할 때 한 번 실행"), ("@task(6)", "함수를 고르는 비율"), ("fixed_count = 10", "항상 유지하는 고객 수"), ("-u 50 -r 50 -t 15s", "고객 수, 접속 속도, 재는 시간")]),
             ("지킬 것", RED, [("내 컴퓨터에만", "남의 서버에 보내면 공격이에요"), ("shop_e2e에만", "지워도 되는 데이터베이스예요"), ("기준 먼저", "느린 5%가 500ms 이하"), ("조건을 똑같이", "고객 수, 접속 속도, 재는 시간"), ("요청 수 확인", "0번이어도 0ms로 통과해요"), ("고친 뒤 다시", "API 66개, E2E 4개 실행")]),
             "왼쪽은 Locust 코드와 옵션이고 오른쪽은 부하 테스트를 할 때 지킬 것이에요. 먼저 기억할 것은 내 컴퓨터의 서버에만 보내기, 느린 5% 보기, 기준을 먼저 적기예요.", kw=(400, 290))
ORDER = ["cover", "toc", "allgreen", "noon", "loadpy", "person", "rules", "install", "guest", "onstart", "weights", "run", "webui", "result", "p95", "time", "criterion",
         "suspect", "turns", "bigger", "fix", "order", "after", "again", "kinds", "empty", "viewer", "spike", "stress", "soak", "when", "faults", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Activity", RED, "낮 12시에만 느린 상품 목록", "allgreen", "person"), ("Code", CLI, "고객의 행동을 코드로 적기", "rules", "webui"), ("Search", OR, "결과 읽고 통과 기준 정하기", "result", "criterion"),
                 ("Key", HASH, "상품 목록이 느려지는 원인 고치기", "suspect", "again"), ("Warning", RED, "부하 테스트의 네 종류", "kinds", "soak"), ("Tool", SRV, "테스트마다 실행하는 시점", "when", "faults")],
         "1파트에서는 혼자 볼 때 빠른 상품 목록이 낮 12시에만 느려지는 상황을 확인해요. 2파트에서 고객의 행동을 코드로 적어 50명을 보내고, 3파트에서 결과 표를 읽고 통과 기준을 정해요. 4파트에서는 느려지는 원인을 찾아 고쳐요. 5파트에서 고객을 400명까지 늘려 보고, 6파트에서 테스트마다 언제 실행할지 정해요.")
