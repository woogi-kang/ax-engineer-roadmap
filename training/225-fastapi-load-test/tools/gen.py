"""Generates every slide of the deck "부하 테스트" (FastAPI 26강) and slides/deck.json.

Story: every test passes and one customer gets the product in milliseconds, yet at noon the product takes a second. Part 1: why the load.py of 19강 did not
see it. Part 2: a customer written as code (Locust). Part 3: reading the numbers and writing the limit first. Part 4: the logins hold all ten turns,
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
P1, P2, P3 = "1. 점심시간에만 느린 상품 목록", "2. 고객을 코드로 적기", "3. 숫자를 읽고 기준 정하기"
P4, P5, P6 = "4. 상품 목록이 왜 기다릴까", "5. 부하의 네 가지 모양", "6. 언제 무엇을 돌릴까"
HASH = PUR
L = FACTS["load"]
RUN = f" 출력은 Locust {V['packages']['locust']}, FastAPI {V['packages']['fastapi']}, PostgreSQL {V['server'].split()[0]}로 코어 네 개짜리 Linux에서 실제로 돌린 결과예요. 숫자는 컴퓨터마다 달라요."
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
d.cover(["부하 테스트"], ["고객 쉰 명이 한꺼번에 오는 점심시간을", "내 컴퓨터에서 미리 만들어 봐요"], art,
        "한 명이 열면 바로 뜨는 상품 목록이, 쉰 명이 함께 로그인하는 순간에는 1초 가까이 걸려요. 틀린 답을 준 것이 아니라서 지금까지의 테스트는 모두 통과해요. 오늘은 고객을 코드로 적어서 점심시간을 만들어 보고, 상품 목록이 왜 기다리는지 찾아 고쳐요. 도구는 파이썬으로 쓰는 Locust예요. 25강 끝의 ~/shop-api에서 시작해요. 부하 테스트는 내 컴퓨터에서 켠 서버에만 해요.")

# ================================================================ part 1
o = d.page("allgreen", P1, "맞는지는 다 봤는데, 빠른지는 안 봤어요")
o.append(table(96, 200, 1728, [("지금까지의 테스트", 560), ("보는 것", 760), ("결과", 408)],
               [["화면 테스트 8개", "버튼을 누르면 화면이 맞게 바뀌는지", "8 passed"], ["API 테스트 66개", "맞는 값과 상태 코드를 주는지", re.search(r"66 passed", out("api"))[0]], ["E2E 테스트 4개", "주문이 출고까지 가는지", "4 passed"]],
               34, 104, attrs=STAGGER(1, 90), colors={(0, 2): SRV, (1, 2): SRV, (2, 2): SRV}))
o.append(note_box(96, 660, 830, "세 가지 모두 고객이 " + b("한 번에 한 명", CLI) + "이에요.", CLI, 2, 37))
o.append(note_box(990, 660, 834, "느려도 답이 맞으면 " + b("통과", SRV) + "해요.", SRV, 2, 37))
o.append(caption(820, "쇼핑몰이 가장 바쁜 시간은 아직 한 번도 안 만들어 봤어요", 3, size=42))
d.save("allgreen", o, "25강까지 만든 테스트를 모아 봤어요. 화면, API, E2E가 모두 통과해요. 세 가지 테스트에는 공통점이 있어요. 고객이 늘 한 명이에요. 테스트를 하나씩 차례로 돌리니까요. 그리고 답이 맞는지만 봐요. 1초가 걸려도 맞으면 통과예요. 쇼핑몰에는 점심시간이 있어요. 고객이 한꺼번에 들어와서 로그인하고 상품을 고르는 시간이에요. 그때 서버가 어떤지는 어떤 테스트도 안 알려 줘요.", part=("p1", "점심시간에만 느린 상품 목록"))

o = d.page("noon", P1, "쉰 명이 들어오자 상품 목록이 1초 가까이 걸려요")
o.append(big(96, 210, 760, f"{PRODUCT1:.0f}", "ms", "혼자 " + m("GET /products", CLI) + "를 불렀을 때", SRV, None, 130))
o.append(big(990, 210, 834, f"{B95 / 1000:.1f}", "초", "쉰 명이 함께 로그인할 때 상품 목록. 100명을 줄 세우면 " + b("95번째 고객", RED) + "의 시간이에요", RED, 1, 130))
slog = [re.sub(r"^\S+ \S+ INFO \w+ [\d.]+ ", "", l) for l in SC["before"][0]["server"]]
t1 = T(96, 540, 1728, [("err", l) for l in slog], 30, "서버 기록 · 그 순간의 상품 목록", lh=1.6)
o += [f'<div{rise(2)} style="position:absolute;left:0;top:0">{t1.html()}</div>']
yy = t1.top + t1.h + 40
o.append(note_box(96, yy, 830, "모두 " + b("200", SRV) + "이에요. 틀린 답은 하나도 없어요.", SRV, 3, 36))
o.append(note_box(990, yy, 834, "상품 목록만 보려던 고객도 " + b("함께 기다려요", RED) + ".", RED, 3, 36))
d.save("noon", o, f"왼쪽은 아무도 없을 때 상품 목록을 부른 시간이에요. {PRODUCT1:.0f}밀리초예요. 오른쪽은 쉰 명이 한꺼번에 가입하고 로그인하는 동안 잰 거예요. 빠른 순서로 줄을 세웠을 때 95번째 고객의 시간이 {sec(B95)}예요. 뒤의 다섯 명은 그보다 더 기다렸어요. 서버 기록에는 1초를 넘긴 상품 목록도 남아 있어요. 상태 코드는 모두 200이에요. 상품 목록은 17강에서 Redis에 넣어 두어서 원래 아주 빠른 주소예요. 그런데도 로그인하는 사람들 때문에 함께 느려졌어요. 어떻게 쟀는지는 이제부터 하나씩 따라 해 봐요. 서버 기록은 시각과 번호를 빼고 적었어요." + RUN)

o = d.page("loadpy", P1, "19강의 부하 테스트로는 이걸 못 봤어요")
t1 = T(96, 200, 1728, rows("loadpy", kind="ok"), 31, "~/shop-api", lh=1.6)
o += [t1.html(), t1.box(1, None, "200 1500번", SRV), t1.box(1, None, f"1초에 {LP}번", OR)]
yy = t1.top + t1.h + 54
o.append(note_box(96, yy, 830, "상품 목록 하나만 불렀어요. " + b("로그인하는 고객이 없어요", RED) + ".", RED, 2, 36))
o.append(note_box(990, yy, 834, "쉬지 않고 불렀어요. 쉰 명이 1초에 " + b(f"{LP}번", OR) + "을 누른 셈이에요.", OR, 2, 36))
o.append(caption(yy + 190, "서버가 어디까지 버티는지 재는 데는 좋지만, 점심시간의 모습은 아니에요", 3, size=40))
d.save("loadpy", o, f"19강에서 쓰고 20강에서 새것으로 바꾼 load.py예요. 고객 쉰 명이 상품 목록을 모두 1,500번 불렀어요. 전부 200이고 느린 5%도 {LP95}밀리초예요. 이것만 보면 쉰 명은 문제가 없어 보여요. 그런데 이 쉰 명은 이상한 고객이에요. 답을 받자마자 쉬지 않고 또 눌러요. 그리고 아무도 로그인하지 않아요. 진짜 고객은 상품을 읽느라 몇 초씩 쉬고, 가입하고, 로그인하고, 주문해요. 여러 주소가 섞여 있을 때 생기는 문제는 주소 하나만 불러서는 안 보여요." + RUN)

o = d.page("person", P1, "진짜 고객은 누르고, 읽고, 또 눌러요")
SEQ = [("가입", "/users", HASH, 170), ("로그인", "/token", HASH, 170), ("상품 목록", "/products", CLI, 150), ("", "읽는 중", LINE, 330), ("상품 하나", "/products/3", CLI, 170), ("", "고르는 중", LINE, 300), ("주문", "/orders", SRV, 150)]
x = 96
for k, (h1, s_, c_, w) in enumerate(SEQ):
    if h1:
        o.append(block(x, 250, w, 130, h1, c_, 1, 32)); o.append(say(x, 392, m(s_, c_), c_, 24, w, 1, align="center"))
    else:
        o.append(f'<div{rise(1)} style="position:absolute;left:{x}px;top:250px;width:{w}px;height:130px;box-sizing:border-box;border:4px dashed #B9B6AC;border-radius:10px;display:flex;align-items:center;justify-content:center">' + p(f"font-size:30px;font-weight:700;color:{SUB}", s_) + "</div>")
        o.append(say(x, 392, "1~3초", SUB, 26, w, 1, align="center"))
    x += w + 40
o.append(note_box(96, 520, 830, "쉬는 시간이 있어서, 쉰 명이 와도 요청은 1초에 " + b(f"{RPS:.0f}번쯤", CLI) + "이에요.", CLI, 2, 37))
o.append(note_box(990, 520, 834, "대신 " + b("여러 주소가 섞여요", HASH) + ". 누가 로그인할 때 누구는 상품을 봐요.", HASH, 2, 37))
o.append(caption(720, "이 고객을 코드로 적고, 쉰 명으로 늘려 볼 거예요", 3, size=44))
d.save("person", o, f"고객 한 명이 하는 일을 왼쪽부터 적었어요. 가입하고 로그인하고 상품 목록을 보고, 1초에서 3초쯤 읽고, 상품을 하나 눌러 보고, 또 고민하다가 주문해요. 쉬는 시간이 있으니 쉰 명이 와도 서버가 받는 요청은 1초에 {RPS:.0f}번 정도예요. load.py의 {LP}번보다 훨씬 적어요. 그런데 느려지는 쪽은 이쪽이에요. 요청의 수보다 어떤 요청이 섞여 있는지가 중요했어요. 그래서 고객이 하는 일을 적어서 테스트해야 해요.")

# ================================================================ part 2
o = d.page("rules", P2, "부하는 내 컴퓨터에서 켠 서버에만 보내요")
o.append(card(96, 200, 834, 250, RED, "남의 서버에는 안 돼요", "허락 없이 요청을 몰아 보내면 공격이에요. 배포한 우리 서버도 클라우드 회사의 규칙과 요금이 있어서 오늘은 안 써요.", None, 38, 31))
o.append(card(990, 200, 834, 250, SRV, "지워도 되는 데이터베이스에만", "부하 테스트는 고객과 주문을 수백 개 넣어요. 25강의 " + m("shop_e2e", DB) + "를 다시 써요.", 1, 38, 31))
t1 = T(96, 500, 1728, [("cmd", c) for c in ("cd ~/shop-api", "sed 's/shop_demo/shop_e2e/; /REDIS_URL/d' .env > .env.load", "echo 'REDIS_URL=redis://localhost:6379/2' >> .env.load", "echo .env.load | tee -a .gitignore .dockerignore")], 29, lh=1.65)
o += [t1.html(), t1.box(2, 1, "s/shop_demo/shop_e2e/", DB), t1.box(2, 2, "6379/2", RED), t1.box(3, 3, ".gitignore", OR)]
o.append(note_box(96, t1.top + t1.h + 44, 1728, m(".env", SRV) + "를 베껴서 데이터베이스 이름과 Redis 칸만 바꿨어요. 비밀번호가 들어 있으니 " + b("커밋하지도, 이미지에 넣지도 않아요", OR) + ".", OR, 3, 36))
d.save("rules", o, "시작하기 전에 두 가지를 정해요. 첫째, 부하는 내 컴퓨터에서 켠 서버에만 보내요. 19강에서도 말한 규칙이에요. 남의 서버에 하면 공격이고, 처벌받을 수도 있어요. 둘째, 지워도 되는 데이터베이스에만 해요. 테스트할 때마다 고객 수십 명이 가입하고 주문을 넣거든요. 25강에서 만든 shop_e2e와 Redis 2번 칸을 그대로 써요. .env를 고치지 않고 .env.load라는 파일을 따로 만들어요. sed는 글자를 바꿔 주는 명령이에요. 이름을 바꾸고 REDIS_URL 줄은 지운 다음, 2번 칸을 가리키는 줄을 새로 넣었어요. 이 파일에도 데이터베이스 비밀번호가 있으니 .gitignore와 .dockerignore에 적어요. 25강을 안 했으면 README에 데이터베이스를 만드는 명령이 있어요.", part=("p2", "고객을 코드로 적기"))

o = d.page("install", P2, "Locust를 깔고 서버를 켜요")
t1 = T(96, 200, 1728, [("cmd", "uv add --dev locust"), ("cmd", "uv run --env-file .env.load e2e_reset.py"), ("cmd", "uv run --env-file .env.load fastapi run --host 127.0.0.1")], 31, "첫 번째 터미널 · ~/shop-api", lh=1.75)
o += [t1.html(), t1.under(1, 0, "--dev", OR), t1.under(2, 1, "--env-file .env.load", DB), t1.box(3, 2, "fastapi run", SRV)]
yy = t1.top + t1.h + 60
for k, (h1, t_, c_) in enumerate((("--dev", "테스트할 때만 쓰는 도구예요. 배포하는 이미지에는 안 들어가요.", OR), ("--env-file", "이 파일의 값을 환경 변수로 넣고 실행해요. 환경 변수가 .env보다 먼저예요.", DB), ("run", "dev는 파일을 저장하면 서버가 다시 켜져요. 재는 도중에 끊기지 않게 run으로 켜요.", SRV))):
    o.append(card(96 + k * 594, yy, 540, 270, c_, m(h1, c_), t_, k + 1, 36, 31))
o.append(caption(yy + 320, "테스트할 때마다 표를 새로 만들고 서버도 새로 켜요. 그래야 견줄 수 있어요", 4, size=40))
d.save("install", o, "Locust는 메뚜기라는 뜻이에요. 떼로 몰려오는 고객을 파이썬으로 적는 도구예요. --dev로 넣으면 pytest처럼 개발할 때만 쓰는 도구가 돼요. 23강의 Dockerfile은 --no-dev로 설치하니 이미지에는 안 들어가요. uv run의 --env-file은 파일에 적힌 값을 환경 변수로 넣고 실행하라는 뜻이에요. 11강에서 본 대로 환경 변수가 .env보다 먼저라서 서버가 shop_e2e를 봐요. 25강의 되돌리기 파일도 같은 방법으로 돌려요. 이제 이름이 shop_e2e라서 지우고 새로 만들어요. 서버는 켠 채로 두고 다른 터미널에서 테스트해요.")

o = d.page("guest", P2, "고객 한 명을 클래스 하나로 적어요")
HEAD = "from locust import HttpUser, between, task\n\n\n" + FIRST[FIRST.index("class Customer"):FIRST.index("    def on_start")].rstrip()
PRODUCT = FIRST[FIRST.index("    @task(6)"):FIRST.index("    @task(3)")].rstrip().replace("@task(6)", "@task")
c1 = C(96, 196, 1040, HEAD + "\n\n" + PRODUCT, "locustfile.py", 34, lh=1.65)
o.append(c1.html())
sp, last_ = lspots(c1, [("class Customer", 1, CLI), ("host =", 1, SRV), ("wait_time", 1, OR), ("@task", 3, CLI)])
o += sp
for k, (t_, c_) in enumerate(((m("HttpUser", CLI) + ": 요청을 보낼 줄 아는 " + b("고객 한 명", CLI) + "이에요.", CLI), ("보낼 곳은 " + b("내 컴퓨터", SRV) + "로 적어 둬요.", SRV), ("누를 때마다 " + b("1~3초", OR) + " 쉬어요.", OR), (m("@task", CLI) + "를 되풀이해요. " + m("self.client", CLI) + "가 시간을 재요.", CLI))):
    o.append(note_box(1190, 230 + k * 165, 634, t_, c_, k + 1, 34))
o.append(caption(c1.top + c1.h + 40, "쉰 명이면 이 클래스를 쉰 개 만들어 함께 돌려요", last_, size=42))
d.save("guest", o, "locustfile.py는 Locust가 찾는 파일 이름이에요. 클래스 하나가 고객 한 명이에요. HttpUser는 requests처럼 요청을 보내는 client를 하나씩 들고 있어요. host에 우리 서버 주소를 적어요. localhost 대신 127.0.0.1로 적으면 다른 서버로 갈 일이 없어요. wait_time의 between은 1초에서 3초 사이로 아무 때나 쉬라는 뜻이에요. @task를 붙인 함수를 되풀이해요. 앞 장의 그림에서 상품 목록을 보고 쉬는 부분이에요. 답을 받는 데 걸린 시간은 client가 알아서 적어 둬요. 이 상태로도 돌릴 수 있지만, 아직 로그인하는 고객이 없어요.")

o = d.page("onstart", P2, "쇼핑몰에 들어오면 먼저 로그인해요")
ONS = "class Customer(HttpUser):\n    # …\n" + FIRST[FIRST.index("    def on_start"):FIRST.index("    @task(6)")].rstrip()
c1 = C(96, 196, 1728, ONS, "locustfile.py", 30, lh=1.55)
o.append(c1.html())
sp, last_ = lspots(c1, [("uuid4()", 1, OR), ('post("/users"', 1, HASH), ('post("/token"', 1, HASH), ("token = res", 2, SRV)])
o += sp
yy = c1.top + c1.h + 50
o.append(note_box(96, yy, 540, "이름이 겹치면 가입이 안 돼요. " + b("고객마다 다른 이름", OR) + "을 지어요.", OR, 1, 34))
o.append(note_box(690, yy, 540, "가입은 JSON, 로그인은 " + b("폼 모양", HASH) + "이에요. " + m("data", HASH) + "로 보내요.", HASH, 3, 34))
o.append(note_box(1284, yy, 540, "토큰을 달아 두면 뒤의 요청에 " + b("늘 실려요", SRV) + ".", SRV, 4, 34))
o.append(caption(yy + 200, "on_start는 고객마다 처음에 한 번만 해요", last_, size=42))
d.save("onstart", o, "on_start는 고객이 들어올 때 한 번만 도는 함수예요. 진짜 고객처럼 가입하고 로그인해요. uuid4로 아무 글자나 만들어서 이름이 안 겹치게 했어요. 같은 이름을 쓰면 가입이 400으로 거절돼요. 그리고 17강에서 로그인을 이름마다 1분에 다섯 번으로 막아 뒀으니, 이름 하나로 쉰 명이 로그인하면 429가 나와요. 로그인은 13강에서 본 대로 JSON이 아니라 폼 모양이라 data로 보내요. 받은 토큰은 client의 헤더에 달아 둬요. 그러면 이 고객이 보내는 모든 요청에 실려요. 고객마다 client가 따로라서 토큰이 섞이지 않아요.")

o = d.page("weights", P2, "상품은 자주, 주문은 가끔 눌러요")
TS = FIRST[FIRST.index("    @task(6)"):].rstrip()
c1 = C(96, 196, 1100, "\n".join(l[4:] for l in TS.split("\n")), "locustfile.py", 28, lh=1.5)
o.append(c1.html())
o += [c1.box(1, None, "@task(6)", CLI), c1.box(1, None, "@task(3)", CLI), c1.box(1, None, "@task(1)", SRV), c1.box(2, None, 'name="/products/{id}"', OR)]
o.append(say(1250, 206, "열 번 가운데", INK, 34, 574, 1))
for k, (n_, t_, c_) in enumerate(((6, "상품 목록 보기", CLI), (3, "상품 하나 보기", CLI), (1, "주문하고 내 주문 보기", SRV))):
    o.append(block(1250, 276 + k * 84, 46 * n_ + 8, 62, str(n_), c_, 1, 30)); o.append(say(1250 + 46 * n_ + 26, 284 + k * 84, t_, INK, 29, None, 1))
o.append(note_box(1250, 570, 574, "주소에 번호가 들어가면 " + b("이름을 하나로", OR) + " 묶어요. 안 그러면 상품마다 한 줄씩 나와요.", OR, 2, 33))
yy = c1.top + c1.h + 44
o.append(caption(yy, "숫자는 우리 쇼핑몰 고객을 보고 정해요. 서버 기록에서 셀 수 있어요", 3, size=40))
d.save("weights", o, "@task 옆의 숫자는 얼마나 자주 하는지예요. 6, 3, 1이면 열 번 가운데 여섯 번은 상품 목록을 보고, 세 번은 상품을 하나 눌러 보고, 한 번은 주문해요. 주문한 고객은 내 주문 목록도 봐요. 이 비율은 아직 짐작이에요. 문을 연 쇼핑몰이라면 19강에서 남긴 서버 기록에서 주소마다 몇 번씩 불렸는지 세어서 맞춰요. name은 결과를 묶는 이름이에요. products/1, products/2처럼 번호마다 따로 세면 줄이 많아지고 한 줄에 몇 번 안 돼서 숫자를 믿기 어려워요.")

o = d.page("run", P2, "쉰 명을 한꺼번에 들여보내요")
CMD = SC["before"][0]["cmd"]
ls = [shorter(l) for l in out("before").split("\n") if "haneul/INFO" in l]
t1 = T(96, 200, 1728, [("cmd", CMD)] + [("dim", l) for l in ls], 28, "두 번째 터미널 · ~/shop-api", lh=1.6)
o += [t1.html(), t1.box(1, 0, "-u 50", CLI), t1.box(2, 0, "-r 50", OR), t1.box(3, 0, "-t 15s", SRV)]
yy = t1.top + t1.h + 50
for k, (h1, t_, c_) in enumerate((("-u 50", "고객 수예요. users의 u예요.", CLI), ("-r 50", "1초에 몇 명씩 들어올지예요. 50이면 한꺼번에 와요.", OR), ("-t 15s", "15초 동안 재고 멈춰요.", SRV))):
    o.append(card(96 + k * 594, yy, 540, 230, c_, m(h1, c_), t_, k + 1, 38, 31))
o.append(caption(yy + 280, "--headless는 화면 없이, --only-summary는 끝난 뒤의 표만 보여 달라는 뜻이에요", 4, size=36))
d.save("run", o, "서버를 켜 둔 채로 다른 터미널에서 쳐요. u는 고객 수, r은 1초에 들어오는 사람 수, t는 재는 시간이에요. r을 50으로 하면 쉰 명이 한순간에 들어와요. 점심시간이 시작되는 모습이에요. 5로 하면 10초에 걸쳐 들어와요. 잘 안 될 때는 먼저 -u 1로 한 명만 보내서 오류가 없는지 봐요. 표는 다음 파트에서 읽어요. Locust가 앞에 붙이는 시각과 컴퓨터 이름은 뺐어요." + RUN)

o = d.page("webui", P2, "화면으로 보면 언제 느린지 보여요")
s_, h1 = base.shot(HERE, "ui", 96, 190, 1130, (150, 0, 2400, 170), url="127.0.0.1:8089")
s2, h2 = base.shot(HERE, "ui", 96, 190 + h1 + 14, 1130, (150, 655, 1520, 1012))
h_ = h1 + 14 + h2
o += [s_, s2]
o.append(note_box(1290, 210, 534, m("--headless", CLI) + "를 빼면 브라우저로 볼 수 있어요.", CLI, None, 33))
o.append(note_box(1290, 340, 534, "모든 요청을 합친 그래프예요. 보라 선이 느린 5%이고, " + b("처음에 솟았다가", RED) + " 가라앉아요.", RED, 1, 32))
o.append(note_box(1290, 530, 534, "느린 때는 " + b("모두가 로그인할 때", HASH) + "예요. 최근 10초를 묶어 그려서 선은 늦게 내려와요.", HASH, 2, 32))
t1 = T(96, 190 + h_ + 34, 1130, [("cmd", "uv run locust --web-host 127.0.0.1")], 29, lh=1.6)
o.append(t1.html())
d.save("webui", o, "같은 테스트를 화면으로도 볼 수 있어요. --headless를 빼고 켜면 127.0.0.1:8089에서 열려요. 고객 수와 1초에 들어올 수를 적고 시작을 누르면 돼요. --web-host로 내 컴퓨터에서만 열리게 했어요. 안 적으면 같은 와이파이의 다른 사람도 이 화면을 열어 부하를 시작할 수 있어요. Charts 탭에서 걸린 시간 그래프의 앞쪽만 잘라 왔어요. 노란 선이 가운데 고객이고 보라 선이 느린 5%예요. 상품 목록과 로그인을 모두 합친 숫자라 로그인이 대부분을 차지해요. 그래도 언제 느린지는 보여요. 처음에 높이 솟았다가 바닥으로 내려와요. 이 그래프는 최근 10초를 묶어서 그리니 실제보다 늦게 내려와요. 모두가 로그인을 마친 다음에는 빨라요. 표에는 이 모양이 안 나오니 원인을 찾을 때는 그래프를 함께 봐요. 화면은 실제로 돌리고 찍은 거예요.")

# ================================================================ part 3
o = d.page("result", P3, "표 두 개가 나와요")
KEYS = ["GET /products", "GET /products/{id}", "GET /orders", "POST /orders", "POST /token", "POST /users"]
t1 = T(96, 196, 1728, summary("before", *KEYS, "Aggregated"), 27, "걸린 시간의 평균과 가운데 · ms", lh=1.42)
t2 = T(96, t1.top + t1.h + 22, 1728, pct("before", *KEYS), 27, "빠른 순서로 줄 세웠을 때 · ms", lh=1.42)
o += [t1.html(), t2.html(), t1.lsp(1, 1, 1, SRV), t2.lsp(2, 1, 1, RED), lspot_off(3)]
yy = t2.top + t2.h + 24
o.append(note_box(96, yy, 830, "상품 목록의 가운데 고객은 " + b(f"{st('before', key='med')}ms", SRV) + "예요. 멀쩡해 보여요.", SRV, 1, 34))
o.append(note_box(990, yy, 834, "그런데 " + m("95%", RED) + " 칸은 " + b(f"{B95:,}ms", RED) + "예요. 같은 줄이에요.", RED, 2, 34))
d.save("result", o, f"끝나면 표가 두 개 나와요. 위의 표에서 reqs는 보낸 횟수, fails는 실패한 횟수예요. Avg는 평균, Med는 가운데 값이에요. req/s는 1초에 보낸 횟수고요. 실패는 하나도 없어요. 상품 목록 줄의 가운데 값은 {st('before', key='med')}밀리초라서 이것만 보면 빠른 서버예요. 아래 표는 빠른 순서로 줄을 세웠을 때 몇 번째 고객이 얼마나 기다렸는지예요. 같은 상품 목록인데 95퍼센트 칸이 {B95:,}밀리초예요. Aggregated는 모두 합친 줄인데, 로그인과 상품 목록을 섞은 숫자라 거의 볼 일이 없어요. 칸을 줄여서 옮겨 적었고 숫자는 그대로예요." + RUN, part=("p3", "숫자를 읽고 기준 정하기"))

o = d.page("p95", P3, "가운데 고객 말고 느린 고객을 봐요")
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
o.append(note_box(96, 480, 830, "상품 목록을 본 100명을 " + b("빠른 순서로", SRV) + " 세웠다고 해 봐요. 90명 가까이는 바로 봤어요.", SRV, 3, 36))
o.append(note_box(990, 480, 834, "뒤쪽 고객은 1초 안팎을 기다렸어요. 평균은 " + b(f"{B['avg']}ms", OR) + "라서 아무도 겪지 않은 숫자예요.", RED, 3, 36))
o.append(caption(700, "95번째 고객의 시간을 “느린 5%”라고 부르고, 오늘은 이것만 봐요", 4, size=44))
o.append(say(96, 790, "다른 책이나 도구에서는 p95라고 적어요", SUB, 32, 1728, 4, 400))
d.save("p95", o, f"상품 목록을 본 고객 백 명을 빠른 순서로 세웠다고 생각해요. 초록은 금방 본 고객이고 노랑과 빨강은 기다린 고객이에요. 50번째 고객이 가운데 값이에요. {B['p50']}밀리초예요. 95번째 고객은 {B['p95']:,}밀리초예요. 평균은 {B['avg']}밀리초인데, 바로 본 고객도 아니고 기다린 고객도 아닌 숫자예요. 불평은 늘 뒤쪽 고객이 해요. 그래서 부하 테스트에서는 95번째 고객을 봐요. 19강의 load.py가 보여 준 느린 5%도 같은 값이에요. 100번째는 어쩌다 한 번 느린 것까지 들어가서 돌릴 때마다 크게 달라져요. 그림의 점은 비율에 맞춰 그린 거예요.")

o = d.page("time", P3, "오래 재면 같은 고장이 작아 보여요")
o.append(table(96, 200, 1728, [("재는 시간", 480), ("상품 목록을 본 횟수", 500), ("느린 5%", 748)],
               [["15초", f"{st('before', key='reqs')}번", f"{B95:,}ms"], ["30초", f"{st('before30', key='reqs')}번", f"{B30:,}ms"]], 38, 120, attrs=STAGGER(1, 90), colors={(0, 2): RED, (1, 2): OR}))
o.append(note_box(96, 580, 830, "느린 때는 처음 몇 초뿐이에요. 오래 잴수록 " + b("빠른 답이 더 많이 섞여요", SRV) + ".", SRV, 2, 37))
o.append(note_box(990, 580, 834, "서버는 하나도 안 바뀌었어요. " + b("재는 법", OR) + "만 바뀌었어요.", OR, 2, 37))
o.append(caption(790, "견줄 때는 고객 수, 들어오는 속도, 재는 시간을 똑같이 맞춰요", 3, size=44))
d.save("time", o, f"같은 서버를 15초 재면 느린 5%가 {B95:,}밀리초이고, 30초 재면 {B30:,}밀리초예요. 고친 것이 없는데 숫자가 좋아졌어요. 느린 답은 모두 로그인하는 처음 몇 초에 몰려 있고, 시간이 갈수록 빠른 답이 쌓여서 비율이 줄어요. 그래서 고치기 전과 뒤를 견줄 때는 조건을 똑같이 맞춰요. 다른 사람이 보여 준 숫자도 몇 명을 몇 초 동안 잰 건지 모르면 견줄 수 없어요. 우리는 느린 때를 보려는 것이니 짧게 15초만 재요. 여러 번 돌려서 가운데 값을 적었어요." + RUN)

o = d.page("criterion", P3, "얼마면 괜찮은지 먼저 적어요")
CK = LOC[LOC.index("@events.quitting"):].rstrip()
c1 = C(96, 196, 1728, CK, "locustfile.py", 28, lh=1.5)
o.append(c1.html())
sp, last_ = lspots(c1, [("get_response_time_percentile", 1, RED), ("fail_ratio", 1, OR), ("if slow > 500", 2, SRV)])
o += sp
t1 = T(96, c1.top + c1.h + 30, 1728, [("cmd", CMD), ("err", limit_line("check")), ("cmd", "echo $?"), ("err", str(SC["check"][0]["exit"]))], 28, lh=1.55)
o.append(f'<div{rise(last_)} style="position:absolute;left:0;top:0">{t1.html()}</div>')
o.append(note_box(96, t1.top + t1.h + 34, 1728, "기준: 상품 목록의 느린 5%가 " + b("500ms", SRV) + " 안. 넘거나 실패가 하나라도 있으면 1로 끝나서 " + b("실패한 명령", RED) + "이 돼요.", SRV, last_, 36))
d.save("criterion", o, "숫자를 보고 나서 이 정도면 됐지라고 하면 늘 통과해요. 그래서 재기 전에 기준을 적어요. 우리 쇼핑몰은 상품 목록의 느린 5%가 0.5초 안이면 괜찮다고 정했어요. 정답은 없어요. 고객이 답답해하지 않는 시간을 골라요. events.quitting에 붙인 함수는 테스트가 끝날 때 한 번 돌아요. stats에서 상품 목록 줄을 꺼내 95번째 값을 봐요. 넘으면 process_exit_code를 1로 바꿔요. 명령은 끝날 때 숫자를 하나 남겨요. 0이면 성공이고 나머지는 실패예요. 23강에서 GitHub이 빨간 X를 붙인 것도 이 숫자를 보고 한 일이에요. 실패한 요청이 하나라도 있으면 Locust가 알아서 1로 끝내요. 그런데 느린 것은 따지지 않아서, 우리가 적어야 해요. 달러와 물음표는 방금 끝난 명령의 숫자를 보여 줘요." + RUN)

# ================================================================ part 4
o = d.page("suspect", P4, "로그인이 상품 목록보다 스무 배 무거워요")
t1 = T(96, 200, 1728, [("cmd", 'curl … localhost:8000/products'), ("ok", out("alone", 0)), ("cmd", 'curl … localhost:8000/token -d "username=haneul" -d "password=…"'), ("err", out("alone", 1))], 30, "아무도 없을 때 한 번씩", lh=1.6)
o += [t1.html()]
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "13강의 비밀번호 해시는 " + b("일부러 느리게", HASH) + " 만들었어요. 훔쳐 가도 하나씩 맞혀 보기 어렵게요.", HASH, 1, 36))
o.append(note_box(990, yy, 834, "그동안 " + b("CPU를 꽉 써요", RED) + ". 기다리는 일이 아니라 계산하는 일이에요.", RED, 2, 36))
o.append(caption(yy + 220, "로그인이 무거운 건 맞는데, 상품 목록은 왜 함께 기다릴까요?", 3, size=44))
d.save("suspect", o, f"원인부터 좁혀 봐요. 아무도 없을 때 하나씩 재면 상품 목록은 {PRODUCT1:.0f}밀리초, 로그인은 {LOGIN1:.0f}밀리초예요. 로그인에서 무거운 일은 비밀번호 해시예요. 13강에서 쓴 argon2는 일부러 계산을 많이 해요. 데이터베이스가 새어 나가도 비밀번호를 하나씩 넣어 보기 어렵게 하려는 거예요. 그러니 이 계산을 빠르게 만드는 것은 답이 아니에요. 그리고 이 일은 데이터베이스를 기다리는 일과 달라요. 그동안 CPU를 써요. 그래도 이상해요. 상품 목록은 해시를 안 하는데 왜 느려질까요? curl의 긴 옵션은 줄여 적었어요. 전체는 README에 있어요." + TIMEN, part=("p4", "상품 목록이 왜 기다릴까"))

o = d.page("turns", P4, "로그인이 번호표 열 장을 다 쥐고 있어요")
c1 = C(96, 196, 760, "\n".join([l for l in DBPY.split("\n") if l.startswith(("SIZE", "turns"))]) + "\n\n\n" + part_of(DBPY, "def get_conn"), "db.py", 27, lh=1.5)
c2 = C(96, c1.top + c1.h + 24, 760, '@router.get(\n    "",\n    dependencies=[\n        Depends(wait_turn, scope="function")\n    ],\n)', "products.py", 27, lh=1.5)
assert '@router.get("", dependencies=[Depends(wait_turn, scope="function")])' in step_file("s224", "products.py")
o += [c1.html(), c2.html(), c1.box(1, None, "Semaphore(SIZE)", DB), c1.box(2, None, "wait_turn", DB), c2.box(3, None, "wait_turn", DB)]
o.append(say(930, 196, "번호표 열 장", DB, 32, 894, 1))
for k in range(10):
    o.append(block(930 + (k % 5) * 180, 256 + (k // 5) * 108, 164, 92, "로그인", HASH, 2, 28))
o.append(say(930, 494, "줄 서 있는 요청", SUB, 32, 894, 3))
for k in range(10):
    q = k in (3, 7)
    o.append(block(930 + (k % 5) * 180, 554 + (k // 5) * 108, 164, 92, "상품 목록" if q else "로그인", CLI if q else "#B9A9D6", 3, 28))
o.append(note_box(930, 800, 894, "해시하는 동안에도 표를 쥐고 있어요. 상품 목록은 " + b("앞의 로그인이 끝나야", RED) + " 표를 받아요.", RED, 4, 34))
d.save("turns", o, "19강에서 연결 풀을 넣으면서 번호표 열 장을 만들었어요. 요청은 번호표를 받아야 데이터베이스 연결을 쓸 수 있어요. 로그인도 get_conn을 쓰니 번호표를 받아요. 문제는 그다음이에요. 로그인은 사용자를 찾고 나서도 비밀번호를 계산하는 내내 번호표를 안 돌려줘요. 쉰 명이 한꺼번에 로그인하면 로그인이 열 장을 모두 쥐고 있어요. 상품 목록은 Redis에서 바로 읽을 때도 번호표를 먼저 받게 되어 있어요. 그래서 로그인 뒤에 줄을 서요. 19강에서 서버가 멈추지 않게 하려고 만든 번호표 때문에, 무거운 일과 가벼운 일이 한 줄에 선 거예요. products.py의 긴 줄은 나눠 적었어요.")

o = d.page("bigger", P4, "연결이나 서버를 늘리면 될까요?")
o.append(table(96, 196, 1728, [("50명이 한꺼번에", 760), ("상품 목록의 느린 5%", 484), ("가장 느린 고객", 484)],
               [["그대로", f"{B95:,}ms", sec(st('before', key='max'))], ["연결 10개를 40개로", f"{st('pool40')}ms", sec(st('pool40', key='max'))], ["서버를 네 개로 (--workers 4)", f"{st('workers4')}ms", sec(st('workers4', key='max'))]],
               36, 108, attrs=STAGGER(1, 90), colors={(0, 1): RED, (1, 1): OR, (2, 1): OR}))
o.append(note_box(96, 640, 830, "크게 나아졌어요. 그런데 로그인이 " + b("마흔 개까지 함께 계산", HASH) + "하느라 CPU를 다 써요.", HASH, 2, 36))
o.append(note_box(990, 640, 834, "고객이 더 오면 마흔 장도 " + b("로그인이 다 쥐어요", RED) + ". 5파트에서 200명을 보내 봐요.", RED, 3, 36))
o.append(caption(850, "번호표를 늘려도 모두 한 줄에 서는 것은 그대로예요", 4, size=44))
d.save("bigger", o, f"가장 먼저 떠오르는 방법을 해 봤어요. db.py의 SIZE를 40으로 바꾸면 느린 5%가 {st('pool40')}밀리초로 줄어요. fastapi run에 --workers 4를 붙여 서버를 네 개로 늘리면 {st('workers4')}밀리초예요. 기준 안에 들어왔으니 끝난 것 같지요? 그런데 상품 목록과 로그인이 같은 줄에 서는 것은 그대로예요. 고객이 늘면 다시 막혀요. 연결을 마냥 늘릴 수도 없어요. 19강에서 본 것처럼 PostgreSQL이 받아 주는 연결은 기본이 100개이고, 서버 수를 곱해야 해요." + RUN)

TICK = " ".join(f"{n}장이면 상품 목록의 느린 5%가 {st(k)}밀리초, 로그인이 {sec(st(k, "POST /token"))}였어요." for n, k in (("한 ", "tickets1"), ("두 ", "after"), ("네 ", "tickets4"), ("여덟 ", "tickets8"))).replace(" 장이면", " 장이면")
o = d.page("fix", P4, "로그인은 따로 줄을 세워요")
FX = AUTH[AUTH.index("login_turns ="):AUTH.index("def make_token")].rstrip() + "\n\n\n# …\n" + '@router.post("/users", status_code=201, dependencies=slow)\n# …\n@router.post("/token", dependencies=slow)'
assert all(l in AUTH for l in FX.split("\n") if l and l != "# …")
c1 = C(96, 196, 1100, FX, "auth.py", 29, lh=1.48)
o.append(c1.html())
sp, last_ = lspots(c1, [("Semaphore(2)", 1, HASH), ("async def wait_login", 3, SRV), ("slow =", 1, OR), ('@router.post("/users"', 3, HASH)])
o += sp
o.append(note_box(1250, 216, 574, "로그인용 번호표를 " + b("두 장", HASH) + "만 따로 만들어요.", HASH, 1, 34))
o.append(note_box(1250, 376, 574, "19강의 " + m("wait_turn", SRV) + "과 같은 모양이에요.", SRV, 2, 34))
o.append(note_box(1250, 536, 574, "답을 만들면 " + b("바로 돌려줘요", OR) + ".", OR, 3, 34))
o.append(note_box(1250, 660, 574, "무거운 주소 " + b("두 곳", HASH) + "에만 달아요.", HASH, 4, 34))
o.append(caption(c1.top + c1.h + 36, "서버를 늘리지 않고, 무거운 일이 가벼운 일을 막지 못하게 해요", last_, size=40))
d.save("fix", o, "auth.py에 로그인만 쓰는 번호표 두 장을 만들어요. asyncio.Semaphore는 19강에서 쓴 그 번호표예요. wait_login은 표를 받고, 일을 시키고, 끝나면 돌려줘요. 비밀번호를 계산하는 주소는 가입과 로그인 두 곳이에요. 그래서 두 곳의 dependencies에 달아요. 돌려주는 값을 쓰지 않으니 함수의 인자로 안 받아도 돼요. scope를 function으로 적으면 함수가 끝나는 대로 돌려줘요. 몇 장으로 할지는 재 보고 정했어요. " + TICK + " 두 장이면 상품 목록이 빠르고 로그인도 손해가 거의 없어요. 여러분 컴퓨터에서는 숫자가 다를 수 있으니 재 보고 정해요.")

o = d.page("order", P4, "로그인 표를 먼저, 연결 표는 나중에 받아요")
XS = [("로그인", 246, HASH), ("로그인 표 2장", 720, HASH), ("연결 표 10장", 1194, DB), ("상품 목록", 1674, CLI)]
for n_, x, c_ in XS:
    o.append(lane(x, 196, 300, n_, c_)); o.append(vline(x, 274, 700))
o.append(step_on(246, 712, 370, "먼저 줄을 서요", HASH, 1, 28))
o.append(step_on(720, 1186, 450, "두 명만 지나가요", HASH, 2, 28))
o.append(step_on(1674, 1202, 530, "빈 표가 늘 있어요", CLI, 3, 28))
o.append(block(1054, 590, 280, 84, "로그인 2 · 빈 표 8", DB, 3, 28))
o.append(note_box(96, 740, 830, m("dependencies", OR) + "에 단 것이 함수의 인자보다 " + b("먼저", OR) + " 돌아요. 그래서 순서가 맞아요.", OR, 4, 36))
o.append(note_box(990, 740, 834, "거꾸로 받으면 로그인이 연결 표를 " + b("쥔 채로 기다려요", RED) + ". 처음과 똑같아져요.", RED, 5, 36))
d.save("order", o, "번호표가 두 종류가 됐으니 받는 순서가 중요해요. 로그인은 먼저 로그인 번호표를 기다려요. 이때는 연결 번호표를 아직 안 쥐고 있어요. 두 명만 지나가서 연결 표를 받으니, 연결 표 열 장 가운데 여덟 장은 늘 남아요. 상품 목록은 기다리지 않아요. FastAPI는 데코레이터의 dependencies에 적은 것을 함수의 인자에 적은 것보다 먼저 돌려요. 그래서 우리 코드는 순서가 맞아요. 거꾸로 연결 표부터 받고 로그인 표를 기다리면, 열 명이 연결 표를 쥔 채 서 있게 돼요. 번호표가 두 종류일 때는 장수가 적은 쪽을 먼저 받아요.")

o = d.page("after", P4, "로그인은 그대로인데 상품 목록이 빨라졌어요")
o.append(table(96, 196, 1728, [("50명이 한꺼번에 · 느린 5%", 720), ("고치기 전", 504), ("고친 뒤", 504)],
               [["상품 목록", f"{B95:,}ms", f"{A95}ms"], ["상품 하나", f"{st('before', 'GET /products/{id}'):,}ms", f"{st('after', 'GET /products/{id}')}ms"], ["로그인", f"{st('before', 'POST /token'):,}ms", f"{st('after', 'POST /token'):,}ms"]],
               38, 108, attrs=STAGGER(1, 90), colors={(0, 1): RED, (0, 2): SRV, (1, 1): RED, (1, 2): SRV}))
t1 = T(96, 660, 1728, [("cmd", CMD), ("ok", limit_line("after")), ("cmd", "echo $?"), ("ok", str(SC["after"][0]["exit"]))], 28, lh=1.5)
o.append(f'<div{rise(2)} style="position:absolute;left:0;top:0">{t1.html()}</div>')
o.append(note_box(96, t1.top + t1.h + 30, 1728, "계산할 비밀번호의 수가 그대로라 " + b("로그인 시간은 거의 같아요", HASH) + ". 대신 아무도 다른 고객을 막지 않아요.", HASH, 3, 36))
d.save("after", o, f"조건을 똑같이 맞춰 다시 쟀어요. 상품 목록의 느린 5%가 {B95:,}밀리초에서 {A95}밀리초로 줄었어요. 로그인은 {st('before', 'POST /token'):,}밀리초에서 {st('after', 'POST /token'):,}밀리초로 거의 그대로예요. 해야 할 계산이 줄지 않았으니까요. 로그인을 두 명씩만 받는데도 훨씬 느려지지 않은 것은, 컴퓨터의 코어가 네 개라 열 명이 함께 계산해도 어차피 나눠 썼기 때문이에요. 이제 명령은 0으로 끝나요. 기준을 먼저 적어 두었으니 됐는지 안 됐는지를 두고 다툴 일이 없어요. 고치기 전과 뒤 모두 다섯 번씩 돌려 가운데 값을 적었어요." + RUN)

o = d.page("again", P4, "빨라졌으면 틀리지 않았는지도 봐요")
t1 = T(96, 200, 1728, [("cmd", "uv run pytest -q"), ("ok", out("api_after").split("\n")[-1])], 30, "~/shop-api", lh=1.65)
t2 = T(96, t1.top + t1.h + 36, 1728, [("cmd", "npx playwright test")] + [("ok", l) for l in out("e2e_after").split("\n")], 28, "~/my-shop · 켜 둔 서버는 끄고", lh=1.6)
o += [t1.html(), t2.html(), t1.box(1, None, "66 passed", SRV), t2.box(2, None, "4 passed", SRV)]
yy = t2.top + t2.h + 50
o.append(note_box(96, yy, 830, "로그인 코드를 건드렸으니 " + b("로그인 테스트", SRV) + "가 가장 먼저 걱정돼요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, "E2E는 서버를 직접 켜요. " + b("켜 둔 서버를 끄고", RED) + " 돌려요.", RED, 2, 36))
d.save("again", o, "빠르게 만들려고 고치다가 답이 틀려지는 일이 많아요. 순서를 바꾸거나 저장해 둔 답을 쓰다 보면 그래요. 그래서 고친 다음에는 맞는지를 보는 테스트를 다시 돌려요. API 테스트 예순여섯 개와 25강의 E2E 네 개가 모두 통과해요. 부하 테스트용으로 켜 둔 서버가 있으면 E2E가 이미 쓰는 주소라고 하니 먼저 꺼요. 이제 커밋해요. locustfile.py도 함께 커밋해요. 다음에 누가 로그인 코드를 바꾸면 같은 테스트를 할 수 있어요." + RUN)

# ================================================================ part 5
o = d.page("kinds", P5, "점심시간 말고도 볼 것이 있어요")
KN = [("부하", "예상만큼 오면?", "-u 50 -r 50 -t 15s", "기준 안에 드는지", CLI, [40, 78, 78, 78, 78, 78]), ("스트레스", "계속 늘리면?", "-u 50, 100, 200, 400", "어디부터 느려지는지", OR, [20, 40, 60, 84, 108, 130]),
      ("스파이크", "갑자기 몰리면?", "-u 200 -r 200 -t 20s", "버티고 돌아오는지", RED, [14, 14, 130, 130, 14, 14]), ("오래 켜기", "계속 켜 두면?", "-u 50 -r 50 -t 5m", "메모리와 연결이 안 느는지", SRV, [60, 60, 60, 60, 60, 60])]
for k, (h1, q_, a_, s_, c_, hs) in enumerate(KN):
    x = 96 + k * 444
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:200px;width:396px;height:560px;box-sizing:border-box;background:#FFFFFF;border:3px solid {LINE};border-top:8px solid {c_};border-radius:0 0 16px 16px"></div>')
    for j, h_ in enumerate(hs):
        o.append(f'<div{fade(k + 1)} style="position:absolute;left:{x + 36 + j * 55}px;top:{380 - h_}px;width:46px;height:{h_}px;border-radius:6px 6px 0 0;background:{c_}"></div>')
    o += [say(x + 30, 408, h1, c_, 40, 340, k + 1, 900), say(x + 30, 476, q_, INK, 32, 340, k + 1), say(x + 30, 556, m(a_, c_), c_, 24, 350, k + 1), say(x + 30, 636, s_, SUB, 29, 340, k + 1, 400)]
o.append(caption(820, "고객을 적은 파일은 하나예요. 명령의 숫자만 바꿔요", 5, size=44))
d.save("kinds", o, "지금까지 한 것은 부하 테스트 가운데 첫 번째 모양이에요. 예상한 만큼 고객이 왔을 때 기준 안에 드는지를 봐요. 두 번째 스트레스는 고객을 점점 늘려서 어디부터 느려지는지를 찾아요. 세 번째 스파이크는 갑자기 몰려왔다가 빠질 때예요. 행사 문자를 보낸 직후 같은 때예요. 네 번째는 오래 켜 두는 거예요. 메모리가 조금씩 새거나 연결을 안 돌려주는 고장은 몇 분 만에는 안 보여요. 회사에서는 몇 시간씩 하기도 하는데 우리는 5분만 해 봐요. 영어로는 load, stress, spike, soak라고 불러요. 막대는 시간에 따른 고객 수를 나타낸 그림이에요.", part=("p5", "부하의 네 가지 모양"))

EM = L["empty"]["table"]
o = d.page("empty", P5, "200명을 보냈더니 0ms로 통과했어요")
t1 = T(96, 196, 1728, [("cmd", SC["empty"][0]["cmd"]), ("ok", limit_line("empty"))] + summary("empty", *[k for k in EM if k != "Aggregated"]) + [("cmd", "echo $?"), ("ok", str(SC["empty"][0]["exit"]))], 28, "고치기 전의 코드로", lh=1.5)
o += [t1.html(), t1.box(1, 1, "0ms", RED), t1.box(2, t1.find("/products"), "0", RED)]
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 830,  m("/products", CLI) + "를 잰 횟수가 " + b("0번", RED) + "이에요. 8초 동안 아무도 상품 목록까지 못 갔어요.", RED, 2, 36))
o.append(note_box(990, yy, 834, "잰 것이 없으니 0ms이고, 0은 500보다 작아서 " + b("통과", OR) + "예요.", OR, 3, 36))
o.append(caption(yy + 180, "통과했을 때도 몇 번을 잰 결과인지 봐요", 4, size=44))
d.save("empty", o, "고치기 전의 코드에 200명을 한꺼번에 보냈어요. 50명도 못 버틴 코드인데 통과래요. 느린 5%가 0밀리초예요. 표를 보면 까닭이 나와요. 상품 목록 줄의 # reqs가 0이에요. 200명이 모두 가입하고 로그인하느라 8초가 지나도록 아무도 상품 목록을 못 열었어요. 쇼핑몰이 완전히 막혔는데 테스트는 통과한 거예요. 25강에서 처음부터 통과하는 테스트는 무엇을 보는지 알 수 없다고 했지요. 부하 테스트도 같아요. 결과를 볼 때는 몇 번을 잰 숫자인지부터 봐요." + RUN)

o = d.page("viewer", P5, "상품 목록만 보는 고객 열 명을 따로 둬요")
VW = LOC[LOC.index("class Viewer"):LOC.index("@events.quitting")].rstrip()
c1 = C(96, 200, 960, VW, "locustfile.py", 32, lh=1.55)
o += [c1.html(), c1.box(1, None, "Viewer", CLI), c1.box(2, None, "fixed_count = 10", OR)]
o.append(note_box(1120, 230, 704, "로그인하지 않고 " + b("상품 목록만 보는 고객", CLI) + "이에요. 쇼핑몰 고객 대부분이 이래요.", CLI, 1, 36))
o.append(note_box(1120, 440, 704, m("fixed_count", OR) + ": 전체가 몇 명으로 늘어도 " + b("늘 열 명", OR) + "이에요. 가장 먼저 들어와요.", OR, 2, 36))
o.append(caption(c1.top + c1.h + 60, "로그인하는 고객과 따로, 상품 목록을 재는 고객을 둬요", 3, size=44))
o.append(say(96, c1.top + c1.h + 150, "이제 로그인이 아무리 밀려도 상품 목록을 재는 사람이 있어요", SUB, 34, 1728, 3, 400))
d.save("viewer", o, "고객 종류를 하나 더 만들어요. Viewer는 로그인하지 않고 상품 목록만 봐요. 실제 쇼핑몰에도 이런 고객이 훨씬 많아요. fixed_count를 10으로 적으면 전체가 50명이든 200명이든 이 고객은 늘 열 명이에요. Locust가 다른 고객보다 먼저 들여보내요. 이렇게 하면 로그인이 밀려 있는 동안에도 상품 목록을 재는 사람이 있어요. 우리가 지키고 싶은 것은 상품 목록이니, 그걸 재는 고객을 따로 둔 거예요. 한 파일에 클래스를 여러 개 적으면 Locust가 모두 섞어서 돌려요.")

o = d.page("spike", P5, "200명이 몰려도 상품 목록은 바로 떠요")
o.append(table(96, 196, 1728, [("200명이 한꺼번에 · 느린 5%", 720), ("상품 목록", 504), ("로그인", 504)],
               [["고치기 전", sec(st("spike_before")), sec(st("spike_before", "POST /token"))], ["연결만 40개로", sec(st("spike_pool40")), sec(st("spike_pool40", "POST /token"))], ["서버만 네 개로 (--workers 4)", sec(st("spike_workers4")), sec(st("spike_workers4", "POST /token"))], ["로그인 표 두 장", sec(st("spike_after")), sec(st("spike_after", "POST /token"))]],
               37, 94, attrs=STAGGER(1, 90), colors={(0, 1): RED, (1, 1): RED, (2, 1): RED, (3, 1): SRV}))
o.append(note_box(96, 680, 830, "수만 늘린 두 방법은 50명일 때는 괜찮았는데 " + b("200명에서 다시 느려졌어요", RED) + ".", RED, 2, 37))
o.append(note_box(990, 680, 834, "줄을 나눈 쪽은 고객이 네 배가 돼도 " + b("거의 그대로", SRV) + "예요.", SRV, 3, 37))
o.append(caption(880, "로그인하는 고객은 여전히 오래 기다려요. 이건 따로 풀어야 해요", 4, size=44))
d.save("spike", o, f"상품 목록만 보는 고객을 넣고 200명을 한꺼번에 보냈어요. 고치기 전에는 상품 목록도 {sec(st('spike_before'))}가 걸려요. 4파트에서 괜찮아 보였던 연결 40개는 {sec(st('spike_pool40'))}예요. 마흔 장도 로그인이 다 쥐어 버린 거예요. 서버를 네 개로 늘려도 {sec(st('spike_workers4'))}예요. 로그인 표를 따로 둔 코드는 {sec(st('spike_after'))}예요. 로그인은 7초에서 9초 사이예요. 가입과 로그인을 합쳐 비밀번호를 380번 계산해야 하는데, 이 컴퓨터는 1초에 스물다섯 번쯤 하거든요. 이건 줄을 나눠서 풀 수 없어요. 다음 장에서 봐요." + RUN)

o = d.page("stress", P5, "어디부터 못 버티는지 늘려 가며 봐요")
UPS = [50, 100, 200, 400]
tb = [[f"{n}명", f"{st(f'up{n}')}ms", sec(st(f"up{n}", "POST /token", "med")), f"{n - 10}명 가운데 {st(f'up{n}', 'POST /token', 'reqs')}명"] for n in UPS]
o.append(table(96, 196, 1728, [("한꺼번에 온 고객", 440), ("상품 목록의 느린 5%", 440), ("로그인의 가운데 값", 440), ("30초 안에 로그인한 고객", 408)], tb, 37, 98, attrs=STAGGER(1, 90), colors={(k, 2): (SRV if k == 0 else OR if k < 2 else RED) for k in range(4)} | {(k, 1): SRV for k in range(4)}))
o.append(note_box(96, 700, 830, "상품 목록은 버텨요. 로그인은 고객이 두 배면 " + b("시간도 두 배쯤", OR) + "이에요.", OR, 2, 36))
o.append(note_box(990, 700, 834, b("CPU가 모자란 것", RED) + "이에요. 여기서부터는 컴퓨터를 늘려야 줄어요.", RED, 3, 36))
o.append(caption(890, "줄은 코드로 나누고, 모자란 CPU는 컴퓨터를 늘려서 채워요", 4, size=42))
d.save("stress", o, "고친 코드로 고객을 두 배씩 늘려 봤어요. 30초씩 쟀어요. 상품 목록은 고객이 늘어도 기준 안에 있어요. 고객 가운데 열 명은 로그인하지 않는 고객이라, 앞에서 쉰 명을 쟀을 때보다 로그인이 조금 짧아요. 로그인은 고객 수를 따라 길어져요. 줄을 나눠도 계산할 비밀번호의 수는 그대로니까요. 이제 원인이 분명해졌으니 컴퓨터를 늘릴 때예요. 4파트의 --workers는 같은 컴퓨터에서 서버만 늘리는 거라 CPU는 그대로예요. 코어가 더 많은 컴퓨터를 쓰거나 컴퓨터를 여러 대 둬요. 코어가 늘면 로그인 번호표의 수도 다시 재서 정해요. 24강에서 사진을 떼어 냈듯이 로그인만 떼어 내는 방법도 있어요. 그런데 우리 쇼핑몰에 400명이 1초 안에 로그인할 일이 있는지부터 물어봐요. 없다면 여기서 멈춰도 돼요. 오래 기다릴 고객에게는 화면에서 기다려 달라고 알려 주는 것도 방법이에요." + RUN)

SK = L["soak"]
o = d.page("soak", P5, "5분을 켜 두고 메모리와 연결을 봐요")
o.append(table(96, 196, 1100, [("지난 시간", 340), ("서버 메모리", 380), ("데이터베이스 연결", 380)], [[f"{t_ // 60}분 {t_ % 60}초" if t_ >= 60 else f"{t_}초", f"{r_}MB", f"{c_}개"] for t_, r_, c_ in SK["marks"]], 32, 82, attrs=STAGGER(1, 60)))
o.append(note_box(1260, 230, 564, "메모리가 " + b("더 늘지 않아요", SRV) + ". 새는 곳이 있으면 켜 둔 내내 올라가요.", SRV, 2, 35))
o.append(note_box(1260, 470, 564, "연결을 안 돌려주면 " + b("10개까지 차고", DB) + " 그다음 요청이 멈춰요. 지금은 여유가 있어요.", DB, 3, 35))
t1 = T(96, 830, 1728, [("cmd", SC["soak"][0]["cmd"]), ("ok", limit_line("soak"))], 27, lh=1.55)
o.append(t1.html())
d.save("soak", o, f"50명을 5분 동안 그대로 두고 서버의 메모리와 데이터베이스 연결 수를 봤어요. 메모리는 20초 때와 5분 때가 거의 같아요. 비밀번호 하나를 계산할 때 메모리를 64MB쯤 쓰지만 끝나면 돌려줘요. 연결은 풀의 크기인 열 개 안이에요. 만약 빌린 연결을 돌려주지 않는 코드가 있으면, 이 숫자가 10까지 차고 그다음 요청은 연결을 못 받아요. 15초만 재면 안 보일 수 있어요. 회사에서는 밤새 켜 두기도 해요. 5분은 방법을 익히는 정도예요. 메모리는 서버 프로세스를 봤어요. 여러분은 작업 관리자나 활성 상태 보기에서 python을 찾아보면 돼요. 연결은 pg_stat_activity를 봤고, 명령은 README에 있어요." + RUN)

# ================================================================ part 6
o = d.page("when", P6, "준비할 것이 많은 테스트일수록 가끔 돌려요")
for k, (h1, w_, t_, c_, wd) in enumerate((("화면, API 테스트", "저장할 때마다, PR마다", f"화면 1초, API {nums('api', unit='s')[-1]:.0f}초쯤. API는 23강의 자동 검사가 돌려요", SRV, 1728), ("E2E 테스트", "내보내기 전에", "네 개에 8초쯤. 서버 둘과 브라우저를 함께 켜야 해요", OR, 1300), ("부하 테스트", "무거운 일을 넣거나 큰 행사 전에", "몇 분. 다른 프로그램을 끄고 내 컴퓨터에서", RED, 872))):
    y = 210 + k * 190
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:420px;height:150px;border-radius:16px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:40px;font-weight:900;color:#FFFFFF", h1) + "</div>")
    o += [say(560, y + 20, w_, INK, 38, 1260, 1), say(560, y + 84, t_, SUB, 31, 1260, 1, 400)]
o.append(note_box(96, 800, 1728, "GitHub의 컴퓨터는 그날그날 빠르기가 달라요. 부하 테스트를 PR마다 돌리면 " + b("까닭 없이 빨간불", RED) + "이 켜져요.", RED, 2, 37))
o.append(caption(920, "대신 locustfile.py는 커밋해서, 누구나 같은 조건으로 다시 재게 해요", 3, size=40))
d.save("when", o, "세 가지 테스트를 언제 돌릴지 정해요. 명령 하나로 끝나는 테스트는 자주 돌려요. API 테스트는 23강에서 PR마다 자동으로 돌게 했지요. E2E는 서버 둘과 브라우저를 함께 켜야 하니 내보내기 전에 돌려요. 부하 테스트는 가끔이면 돼요. 로그인처럼 무거운 일을 새로 넣었을 때나, 고객이 몰릴 행사 전에 해요. GitHub Actions에 넣고 싶을 수 있는데, 빌려 쓰는 컴퓨터라 다른 사람의 일과 자리를 나눠 써요. 같은 코드가 어떤 날은 통과하고 어떤 날은 실패해요. 그런 빨간불이 잦으면 사람들이 안 보게 돼요. 내 컴퓨터에서 고치기 전과 뒤를 나란히 재는 편이 믿을 만해요.", part=("p6", "언제 무엇을 돌릴까"))

o = d.page("faults", P6, "이 고장은 어떤 테스트가 알려 줄까요?")
FQ = [("합계에서 수량을 빼먹었어요", "화면 테스트", CLI), ("남의 주문까지 보여 줘요", "API 테스트", SRV), ("화면이 토큰을 안 보내요", "E2E 테스트", OR), ("저장하지 않고 번호만 줬어요", "E2E 테스트", OR), ("로그인이 몰리면 상품 목록이 느려요", "부하 테스트", RED), ("새로 온 고객이 버튼을 못 찾아요", "사람이 봐요", SUB)]
for k, (t_, a_, c_) in enumerate(FQ):
    x, y = 96 + (k % 2) * 888, 200 + (k // 2) * 200
    o.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:168px;box-sizing:border-box;background:#FFFFFF;border:3px solid {LINE};border-radius:16px;padding:26px 34px">' + p(f"font-size:36px;font-weight:700;color:{INK}", t_) + "</div>")
    o.append(say(x + 34, y + 92, a_, c_, 36, 770, k // 2 + 1, 900))
o.append(caption(830, "먼저 짐작해 보고 한 줄씩 열어요", None, size=38, color=SUB))
o.append(caption(910, "테스트 하나로 다 볼 수는 없어요. 고장마다 알려 주는 테스트가 달라요", 4, size=42))
d.save("faults", o, "지금까지 본 고장을 모았어요. 답을 보기 전에 어떤 테스트가 알려 줄지 짐작해 봐요. 합계 계산은 React 15강의 화면 테스트가, 남의 주문이 보이는 것은 23강의 API 테스트가 알려 줬어요. 토큰을 안 보내는 것과 저장이 안 되는 것은 25강에서 E2E만 알아챘어요. 로그인이 몰릴 때 상품 목록이 느려지는 것은 오늘의 부하 테스트예요. 이 고장이 있어도 나머지 테스트는 모두 통과했어요. 마지막은 어떤 테스트도 못 알려 줘요. 버튼은 있고 눌리는데 고객이 못 찾는 거니까요. 옆 사람에게 한번 써 보라고 하는 것이 가장 빨라요.")

d.trouble([("ConnectionRefusedError", "서버가 안 켜졌어요", "첫 번째 터미널에서 fastapi run 켜기"), ("KeyError: 'access_token'", "로그인이 거절됐어요", "locust Customer … -u 1로 한 명만 보내기"), ("테스트용 저장소가 아니라서 …", "--env-file을 빼먹었어요", "uv run --env-file .env.load e2e_reset.py"),
           ("POST /token 429", "같은 이름으로 여러 번 로그인했어요", "이름에 uuid4를 넣기"), ("느린 5% 0ms로 통과", "상품 목록을 잰 적이 없어요", "Viewer를 넣고 # reqs 보기"), ("돌릴 때마다 숫자가 달라요", "다른 프로그램도 CPU를 써요", "프로그램을 끄고 세 번 재서 가운데 값"),
           ("Address already in use (8089)", "켜 둔 Locust 화면이 있어요", "그 터미널에서 Ctrl+C")],
          "오늘 만날 수 있는 문제예요. 두 번째가 가장 자주 나와요. 로그인이 안 되면 토큰을 꺼내는 줄에서 오류가 나요. locust 뒤에 Customer를 적고 -u 1로 한 명만 보내서, 어느 주소가 실패하는지 표에서 먼저 봐요. Customer를 안 적으면 상품 목록만 보는 고객이 먼저 들어와요. 숫자가 흔들리는 것은 정상이에요. 화상 회의를 끄고 브라우저 탭을 닫은 다음 세 번 재서 가운데 값을 써요.")
d.recap([("고객이 몰릴 일이 있을 때", "고객을 코드로 적기", "HttpUser, on_start, @task(6)", CLI),
         ("결과를 볼 때", "느린 5%와 잰 횟수", "95% 칸, # reqs", RED),
         ("됐는지 정할 때", "기준을 먼저", "events.quitting, process_exit_code", OR),
         ("가벼운 일이 함께 느릴 때", "줄 나누기", "Semaphore(2), dependencies=slow", HASH),
         ("줄을 나눠도 느릴 때", "컴퓨터 늘리기", "먼저 그만큼 올지 묻기", SRV)],
        "테스트는 여기까지예요. 화면, API, E2E, 부하 네 가지를 우리 문구에 모두 붙였어요.",
        "오늘 배운 것을 언제 쓰는지 모았어요. 느려졌다는 말을 들으면 컴퓨터부터 늘리고 싶어져요. 그 전에 무엇이 줄을 막고 있는지 봐요. 해 보기로는 영수증 받기나 사진 올리기 가운데 하나를 골라 고객이 하는 일로 적어 봐요. 상품 목록이 또 느려지는지 확인해요. 이걸로 네 가지 테스트를 모두 우리 문구에 붙였어요.")
d.cheatsheet("부하 테스트", ("Locust", CLI, [("class Customer(HttpUser)", "고객 한 명"), ("wait_time = between(1, 3)", "누르고 쉬는 시간"), ("def on_start(self)", "들어올 때 한 번"), ("@task(6)", "얼마나 자주"), ("fixed_count = 10", "늘 열 명"), ("-u 50 -r 50 -t 15s", "고객 수, 속도, 시간")]),
             ("약속", RED, [("내 컴퓨터에만", "남의 서버에 하면 공격"), ("shop_e2e에만", "지워도 되는 데이터베이스"), ("기준을 먼저", "느린 5%가 500ms 안"), ("조건을 똑같이", "수, 속도, 시간"), ("잰 횟수 보기", "0번이면 0ms로 통과"), ("고친 뒤 다시", "API 66개, E2E 4개")]),
             "왼쪽은 Locust에서 쓴 것이고 오른쪽은 지킬 약속이에요. 셋만 외운다면 내 컴퓨터의 서버에만 보내기, 느린 5%를 보기, 기준을 먼저 적기예요.", kw=(400, 290))
ORDER = ["cover", "toc", "allgreen", "noon", "loadpy", "person", "rules", "install", "guest", "onstart", "weights", "run", "webui", "result", "p95", "time", "criterion",
         "suspect", "turns", "bigger", "fix", "order", "after", "again", "kinds", "empty", "viewer", "spike", "stress", "soak", "when", "faults", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Activity", RED, "점심시간에만 느린 상품 목록", "allgreen", "person"), ("Code", CLI, "고객을 코드로 적기", "rules", "webui"), ("Search", OR, "숫자를 읽고 기준 정하기", "result", "criterion"),
                 ("Key", HASH, "상품 목록이 왜 기다릴까", "suspect", "again"), ("Warning", RED, "부하의 네 가지 모양", "kinds", "soak"), ("Tool", SRV, "언제 무엇을 돌릴까", "when", "faults")],
         "혼자서는 빠른 상품 목록이 점심시간에 느려지는 장면에서 시작해요. 2파트에서 고객이 하는 일을 코드로 적고 쉰 명을 보내요. 3파트에서 표를 읽고 기준을 정해요. 4파트에서 원인을 찾아 고쳐요. 5파트에서 200명까지 늘려 보고, 6파트에서 네 가지 테스트를 언제 돌릴지 정해요.")
