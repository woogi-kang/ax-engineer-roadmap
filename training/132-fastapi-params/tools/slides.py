# Slides of FastAPI 4강, cover to part 4. Run through gen.py, which defines the helpers.

CUR = [""]
_sec = sec
_head = head


def sec(sid, transition="fade", bg="#F6F5F1"):
    CUR[0] = sid
    return _sec(sid, transition, bg)


def head(eyebrow, title, color=None):
    room_check(CUR[0] + ":title", title, sw(re.sub(r"<[^>]+>", "", title), 52), 1728)
    return _head(eyebrow, title, color)


def T(x, y, text, color, order=None, size=26, w=None, lead=True, mono=False, attrs=""):
    """A leader tag; without w it must end 40 px inside the right edge."""
    if not w:
        room_check(CUR[0] + ":tag", text, x + (tw if mono else sw)(("← " if lead else "") + text, size), 1880)
    return tag(x, y, text, color, order, size, lead, w, mono, attrs)


def srv_lines(scene, cmds=None, nth=None):
    """Server log lines printed for the given commands of a scene (all request rows when cmds is None)."""
    out = []
    seen = {}
    for r in SC[scene]:
        if "cmd" not in r:
            continue
        c = r["cmd"]
        seen[c] = seen.get(c, -1) + 1
        if cmds is None or (c in cmds and (nth is None or seen[c] == nth)):
            out += r["server"]
    return out


def reload_lines(scene, state):
    return next(r["server"] for r in SC[scene] if r.get("code") == state)


PATHN = lno("s132", '@app.get("/products/{product_id}")')      # 25 in the end code

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 4강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">경로와 쿼리<br>매개변수</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">주소에 담긴 값을<br>함수가 받아요</p>']
CV = [(250, "/products/", "3", "#F2B66D", "product_id: int", "3", "cov-a"), (600, "/products", "?maxPrice=5000", "#C4B2FF", "maxPrice", "5000", "cov-b")]
for k, (y, base_, part, c, prm, val, pid) in enumerate(CV):
    fs_ = 40
    x0 = 1060
    o_ = [p(f"position:absolute;left:{x0}px;top:{y}px;font-family:{MONO};font-size:{fs_}px;font-weight:700;color:#8C95A6;white-space:pre", e(base_) + f'<span style="color:{c}">{e(part)}</span>', fade(2 + k))]
    px = x0 + tw(base_, fs_) + tw(part, fs_) / 2
    cov += o_
    cov.append(p(f"position:absolute;left:{x0}px;top:{y + 170}px;width:720px;height:76px;box-sizing:border-box;padding:0 26px;border-radius:14px;background:#252C3A;border:3px solid {c};font-family:{MONO};font-size:34px;line-height:70px;font-weight:700;color:{c};white-space:nowrap", e(f"def …({prm}"), fade(2 + k)))
    name = prm.split(":")[0]
    pc = x0 + 29 + tw("def …(", 34) + tw(name, 34) / 2      # the value lands on the parameter's name
    cov.append(svgpath(pid, f"M{px:.0f},{y + 60} C{px:.0f},{y + 105} {pc:.0f},{y + 95} {pc:.0f},{y + 142}"))
    cov.append(p(f"position:absolute;left:{pc - 70:.0f}px;top:{y + 120}px;width:140px;padding:4px 0;border-radius:12px;background:{c};text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", e(val), PATH(3 + k, pid, 1100)))
W("cover", cov, "오늘은 주소에 담긴 값을 함수가 받는 법을 배워요. 3강에서 만든 우리 문구 API는 상품 목록 하나만 돌려줬어요. 2강에서 연습 서버에 보내던 /products/2나 ?maxPrice=5000 같은 주소를 우리 서버도 알아듣게 만들어요. 주소의 경로 칸에서 꺼내는 값은 경로 매개변수, 물음표 뒤에서 꺼내는 값은 쿼리 매개변수예요. 매개변수에 붙인 타입 힌트로 FastAPI가 값을 숫자로 바꾸고, 못 바꾸면 422로 막는 것도 봐요." + f" 기준 버전은 {VERS}예요.", ("intro", "들어가기"))
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. 왜 매개변수가 필요한가요"

o = [sec("why")] + head(P1, "상품 하나를 보려고 번호마다 함수를 하나씩 만들었어요")
ta = cterm(96, 196, 860, "why", "curl localhost:8000/products/1", 24, "터미널 · 3강 코드 그대로")
o.append(ta.html())
o.append(ta.box(1, 1, '{"detail":"Not Found"}', RED))
o.append(T(ta.end(1) + 24, ta.y(1), "/products/1은 만든 적이 없어요", lt(RED), 1, 24))
a, b = lno("why", '@app.get("/products/1")'), len(code_lines("why"))
ew = ed(96, ta.top + ta.h + 30, 860, "why", a, b, 28, attrs=fade(2))
o.append(ew.html())
o.append(ew.tint(2, 0, 3, PATHC, 0.16))
o.append(ew.tint(2, 5, 3, PATHC, 0.16))
rows = []
for c_ in ["curl localhost:8000/products/1", "curl localhost:8000/products/2", "curl localhost:8000/products/3"]:
    c2, out_, _ = cmdout("why", c_, 1 if c_.endswith("/1") else 0)
    rows += [("cmd", c2)] + out_rows(out_, 824, 22)
tb = Term(1000, 196, 824, rows, fit(rows, 824, 22), "터미널 · 고객", fade(3))
o.append(tb.html())
o.append(tb.mark(3, 1, '"name":"스프링노트"', SRV, 0, 0.3))
o.append(tb.mark(3, 3, '"name":"볼펜"', SRV, 0, 0.3))
o.append(tb.box(4, 5, '{"detail":"Not Found"}', RED))
o.append(T(tb.x, tb.top + tb.h + 34, "3번은 함수가 없어서 다시 404예요", RED, 4, 26, lead=False))
o.append(caption(ew.top + ew.h + 34, "되긴 해요. 그런데 상품이 늘 때마다 함수를 또 만들어야 해요", 5, size=28))
W("why", o, "3강에서 만든 서버에 상품 하나만 달라고 /products/1을 불러 봐요. 404와 Not Found가 와요. 3강 코드에는 /와 /products 두 주소만 있으니까요. 아는 방법으로 풀어 보면, 3강에서 배운 @app.get으로 /products/1과 /products/2 함수를 하나씩 만들 수 있어요. products[0]은 파이썬 프로그래밍 2강에서 배운 리스트 번호예요. 저장하면 dev 서버가 다시 켜지고, 1번과 2번은 잘 와요. 그런데 3번은 함수를 안 만들어서 다시 404예요. 상품이 넷이면 함수 넷, 상품이 늘면 함수도 늘어요." + CURLN)

o = [sec("why2")] + head(P1, "상품이 100개면 함수 100개, 가격으로 거르면 또 함수예요")
L = [("/products/1", "1", "read_product_1()"), ("/products/2", "2", "read_product_2()"), ("/products/3", "3", "read_product_3()"), ("/products/4", "4", "read_product_4()"), ("⋮", "", "⋮"), ("/products/100", "100", "read_product_100()")]
R = [("/products/under4500", "4500", "read_under_4500()"), ("/products/under5000", "5000", "read_under_5000()"), ("/products/under5500", "5500", "read_under_5500()"), ("⋮", "", "⋮")]


def addr_rows(x, rows, color, order, w=820):
    out = []
    for k, (ad, part, fn) in enumerate(rows):
        y = 290 + k * 92
        if ad == "⋮":
            out.append(p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;text-align:center;font-size:34px;color:{GRAY}", "⋮", fade(order)))
            continue
        i = ad.rindex(part)
        txt = e(ad[:i]) + f'<span{MARK(order + 1)} style="background:rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.22);border-radius:6px;color:{color}">{e(part)}</span>'
        out.append(f'<div{fade(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:72px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:22px;padding:0 22px;border-radius:12px;background:#FFFFFF;border:2px solid {LINE}">'
                   + p(f"width:330px;flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:pre", txt)
                   + p(f"font-family:{SANS};font-size:26px;color:{GRAY}", "→") + p(f"font-family:{MONO};font-size:26px;color:{SUB};white-space:nowrap", e(fn)) + '</div>')
    return out


o.append(p(f"position:absolute;left:96px;top:210px;font-size:30px;font-weight:900;color:{PATHC}", "번호마다 함수"))
o += addr_rows(96, L, PATHC, 1)
o.append(p(f"position:absolute;left:1004px;top:210px;font-size:30px;font-weight:900;color:{QRYC}", "가격 조건마다 함수", fade(2)))
o += addr_rows(1004, R, QRYC, 2)
o.append(p(f"position:absolute;left:1004px;top:{290 + 4 * 92 + 10}px;width:820px;font-size:26px;line-height:1.5;color:{SUB}", "모두 이렇게 짰다고 생각해 본 그림이에요. 실제로 만들지는 않아요", fade(2)))
o.append(caption(900, "바뀌는 것은 주소 속 숫자 하나뿐이에요. 그 칸을 값으로 받으면 함수는 하나면 돼요", 4, size=28))
W("why2", o, "앞 장 방법을 끝까지 밀고 가 봐요. 상품이 100개면 함수도 100개예요. 고객이 5000원 이하 상품만 보고 싶어 하면, 가격마다 또 함수를 만들어야 해요. 4500원, 5000원, 5500원, 끝이 없어요. 두 번째 클릭에서 주소마다 바뀌는 칸을 칠해 봐요. 바뀌는 건 숫자 하나뿐이고 나머지 코드는 똑같아요. 그 숫자를 주소에서 값으로 꺼내 함수에 넘겨 받으면 함수 하나로 끝나요. 오늘 배울 매개변수가 그 일을 해요. 이 장은 생각해 보는 그림이라 실행 결과는 없어요.")

# big picture
o = [sec("big")] + head(P1, "FastAPI가 주소를 잘라서 함수의 매개변수에 넣어 줘요")
UROWS = [(206, [("localhost:8000", GRAY, None), ("/products/3", PATHC, "경로 칸 (path)")], "def read_product(product_id: int):", "product_id", "3", "3", PATHC, "big-p"),
         (566, [("localhost:8000", GRAY, None), ("/products", PATHC, "경로 칸"), ("?maxPrice=5000", QRYC, "쿼리 칸 (query)")], "def read_products(maxPrice: int | None = None):", "maxPrice", "5000", "5000", QRYC, "big-q")]
for k, (y, parts, code, prm, val, show_, c, pid) in enumerate(UROWS):
    x = 96
    fs_ = 50
    vx = None
    for t_, col, nm in parts:
        w_ = tw(t_, fs_) + 36
        o.append(p(f"position:absolute;left:{x:.0f}px;top:{y}px;width:{w_:.0f}px;height:84px;box-sizing:border-box;border-bottom:7px solid {col};text-align:center;font-family:{MONO};font-size:{fs_}px;line-height:76px;font-weight:700;color:{col};white-space:nowrap", e(t_), rise(1 + 2 * k) if k else ""))
        if nm:
            o.append(p(f"position:absolute;left:{x + w_ / 2 - 170:.0f}px;top:{y + 96}px;width:340px;text-align:center;font-size:26px;font-weight:900;color:{col}", e(nm), fade(1 + 2 * k)))
        if val in t_ and col == c:
            vx = x + 18 + tw(t_[:t_.rindex(val)], fs_) + tw(val, fs_) / 2
        x += w_ + 6
    cy = y + 190
    cfs = 36
    cx0 = 96
    o.append(f'<div{rise(1 + 2 * k)} style="position:absolute;left:{cx0}px;top:{cy}px;width:1728px;height:88px;box-sizing:border-box;padding:0 30px;border-radius:14px;background:{ED_BG};display:flex;align-items:center">'
             + p(f"font-family:{MONO};font-size:{cfs}px;white-space:pre", py_line(code)) + '</div>')
    pxm = cx0 + 30 + tw(code[:code.index(prm)], cfs) + tw(prm, cfs) / 2
    o.append(underline(2 + 2 * k, cx0 + 30 + tw(code[:code.index(prm)], cfs), cx0 + 30 + tw(code[:code.index(prm)], cfs) + tw(prm, cfs), cy + 70, lt(c), 5))
    o.append(svgpath(pid, f"M{vx:.0f},{y + 84} C{vx:.0f},{y + 140} {pxm:.0f},{cy - 80} {pxm:.0f},{cy - 24}"))
    o.append(dot(pxm, cy - 24, e(show_), c, PATH(2 + 2 * k, pid, 1300), 26))
o.append(caption(916, "경로 칸의 값은 경로 매개변수, ? 뒤의 값은 쿼리 매개변수예요", 5, SUB, 28))
W("big", o, "오늘의 큰 그림이에요. 2강에서 주소를 조각으로 나눠 읽었어요. 경로는 무엇을, 물음표 뒤의 쿼리는 어떤 조건으로를 말했어요. 위 줄은 /products/3이에요. 경로 끝의 3이 함수 read_product의 매개변수 product_id로 들어가요. 아래 줄은 /products?maxPrice=5000이에요. 물음표 뒤의 5000이 read_products의 매개변수 maxPrice로 들어가요. 주소를 자르고 값을 매개변수에 넣어 주는 일은 FastAPI가 해요. 우리는 함수에 매개변수를 적기만 하면 돼요. 경로에서 꺼내는 값을 경로 매개변수, 쿼리에서 꺼내는 값을 쿼리 매개변수라고 불러요. 이 장의 코드 줄은 오늘 끝 코드에서 그대로 가져왔어요. 함수 이름 read_products와 read_product는 s 하나 차이니 잘 봐요.")

# =====================================================================================================================
# Part 2: the path parameter
# =====================================================================================================================
P2 = "2. 경로 매개변수"

o = [sec("path_code")] + head(P2, "주소에 {product_id}를 적고, 같은 이름을 매개변수로 받아요")
a = lno("path", '@app.get("/products/{product_id}")')
ep = ed(96, 196, 1180, "path", a, a + 5, 36, lh=1.9)
o.append(ep.html())
x0_, y0_, w0_, h0_ = ep.word(0, "{product_id}")
o.append(tint(1, x0_ - 3, y0_ + 10, w0_ + 6, h0_ - 20, PATHC, 0.38, dark=True))
x1_, y1_, w1_, h1_ = ep.word(1, "product_id")
o.append(tint(1, x1_ - 3, y1_ + 10, w1_ + 6, h1_ - 20, PATHC, 0.38, dark=True))
o.append(link(1, x0_ + w0_ / 2, y0_ + h0_ - 9, x1_ + w1_ / 2, y1_ + 9, lt(PATHC), 4))
o.append(T(ep.left + ep.w + 24, ep.cy(0), "중괄호 안이 바뀌는 칸의 이름", PATHC, 1, 26))
o.append(T(ep.left + ep.w + 24, ep.cy(1), "같은 이름이라 짝이 맞아요", PATHC, 2, 26))
o.append(ep.under(3, 1, ": int", HINT))
o.append(T(ep.left + ep.w + 24, ep.cy(1) + 46, ": int는 3파트에서 봐요", HINT, 3, 24, lead=False))
rl = reload_lines("hint", "path")
keep_ = [rl[0], rl[-1]]
ts = sterm(96, ep.top + ep.h + 40, 1180, keep_, 24, "서버 터미널 · uv run fastapi dev", fade(4))
o.append(ts.html())
o.append(T(ts.x + ts.w + 24, ts.y(0) + 18, "저장하면 dev 서버가 알아서 다시 켜져요", GR, 4, 24, w=520))
o.append(why("주소의 바뀌는 칸에 이름을 붙여 두면, 함수 하나가 모든 번호를 받아요.", 5))
W("path_code", o, "앞 장의 함수 여러 개를 지우고 이 함수 하나로 바꿔요. 데코레이터의 주소 /products/ 뒤에 중괄호로 product_id를 적었어요. 이 칸에는 아무 글자나 올 수 있고, 그 칸의 이름이 product_id라는 뜻이에요. 그리고 함수의 매개변수에도 같은 이름 product_id를 적어요. 이름이 같아야 FastAPI가 주소의 그 칸 값을 이 매개변수에 넣어 줘요. 이름이 다르면 어떻게 되는지는 7파트에서 실제로 봐요. 뒤의 : int는 타입 힌트예요. 3파트에서 이게 왜 꼭 필요한지 봐요. 파일을 저장하면 서버 터미널에 WatchFiles detected changes가 찍히고 다시 켜져요. 3강에서 켠 uv run fastapi dev가 파일을 지켜보고 있어서, 서버를 껐다 켤 필요가 없어요. 서버 터미널은 다시 켜지는 줄 여덟 줄 중 처음과 끝 줄만 보여 줬어요." + CURLN)

# the value goes in
o = [sec("path_in")] + head(P2, "/products/3을 부르면 product_id에 3이 들어와요")
fsb = 60
o.append(p(f"position:absolute;left:96px;top:206px;font-size:26px;font-weight:700;color:{GRAY}", "데코레이터의 주소"))
o.append(p(f"position:absolute;left:96px;top:250px;font-family:{MONO};font-size:{fsb}px;font-weight:700;color:{INK};white-space:pre", "/products/"))
cx3 = 96 + tw("/products/", fsb) + 14
o.append(p(f"position:absolute;left:{cx3:.0f}px;top:250px;font-family:{MONO};font-size:{fsb}px;font-weight:700;color:{PATHC};white-space:pre", "{product_id}"))
o.append(p(f"position:absolute;left:96px;top:376px;font-size:26px;font-weight:700;color:{GRAY}", "고객이 부른 주소", fade(1)))
o.append(p(f"position:absolute;left:96px;top:420px;font-family:{MONO};font-size:{fsb}px;font-weight:700;color:{INK};white-space:pre", "/products/", fade(1)))
o.append(p(f"position:absolute;left:{cx3:.0f}px;top:420px;font-family:{MONO};font-size:{fsb}px;font-weight:700;color:{PATHC};white-space:pre", "3", fade(1)))
o.append(outline(1, cx3 - 8, 250, tw("{product_id}", fsb) + 16, 84, PATHC, 4, 12, dash=True))
o.append(outline(1, cx3 - 8, 420, tw("3", fsb) + 16, 84, PATHC, 4, 12))
o.append(T(cx3 + tw("{product_id}", fsb) + 30, 292, "이 칸의 글자가 값이 돼요", PATHC, 1, 26))
dcx = 96 + 30 + tw("def read_product(", 36) + tw("product_id", 36) / 2
o.append(svgpath("pin", f"M{cx3 + tw('3', fsb) / 2:.0f},510 C{cx3 + tw('3', fsb) / 2:.0f},580 {dcx:.0f},580 {dcx:.0f},650"))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:690px;width:860px;height:100px;box-sizing:border-box;padding:0 30px;border-radius:14px;background:{ED_BG};display:flex;align-items:center">'
         + p(f"font-family:{MONO};font-size:36px;white-space:pre", py_line("def read_product(product_id: int):")) + '</div>')
o.append(dot(dcx, 650, "product_id = 3", PATHC, PATH(3, "pin", 1200), 24))
tr = cterm(1100, 206, 724, "hint", "curl localhost:8000/products/3", 30, "터미널 · 고객", fade(4), nth=2)
o.append(tr.html())
o.append(tr.mark(4, 1, '"name":"필통"', SRV, 0, 0.3))
t4 = cterm(1100, tr.top + tr.h + 24, 724, "query", "curl localhost:8000/products/4", 30, "터미널 · 고객", fade(5))
o.append(t4.html())
o.append(t4.mark(5, 1, '"name":"가위"', SRV, 0, 0.3))
o.append(caption(900, "주소의 숫자만 바꾸면 같은 함수가 다른 상품을 찾아요", 5, size=28))
W("path_in", o, "주소가 어떻게 짝지어지는지 봐요. 위는 데코레이터에 적은 주소, 아래는 고객이 부른 주소예요. FastAPI는 /products/까지 같은지 보고, 중괄호 자리에 온 글자를 그 칸의 값으로 꺼내요. 그래서 /products/3이면 product_id에 3이 들어가요. 오른쪽은 실제 결과예요. 3을 부르면 필통, 숫자만 4로 바꾸면 같은 함수가 가위를 찾아 줘요. 함수는 그대로이고 주소의 값만 달라졌어요." + CURLN)

# the for loop
o = [sec("path_loop")] + head(P2, "for 문이 상품을 하나씩 보며 번호가 같은 것을 찾아요")
a = lno("path", "for m in products:")
el = ed(96, 210, 1080, "path", a - 1, a + 3, 36, lh=1.9)
o.append(el.html())
bx, by, bw, bh = el.band(1)
run_y = [el.ly(2), el.ly(2), el.ly(2), el.ly(3)]
o.append(run(1, bx, el.ly(1), bw, bh))
o.append(run(2, bx, el.ly(2), bw, bh))
o.append(run(3, bx, el.ly(2), bw, bh))
o.append(run(4, bx, el.ly(2), bw, bh))
o.append(run(5, bx, el.ly(3), bw, bh))
o.append(run_off(6))
# the products on the right, one row lights per step
MN = [(1, "스프링노트"), (2, "볼펜"), (3, "필통"), (4, "가위")]
o.append(p(f"position:absolute;left:1240px;top:206px;font-size:26px;font-weight:700;color:{GRAY}", 'm["id"] == product_id (product_id = 3)'))
for k, (i_, nm) in enumerate(MN):
    y = 260 + k * 116
    if k < 3:
        res_ = "True" if i_ == 3 else "False"
        cmp_ = p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{GR if i_ == 3 else GRAY};white-space:nowrap", f"{i_} == 3 → {res_}", fade(2 + k))
    else:
        cmp_ = p(f"font-size:24px;color:{GRAY};white-space:nowrap", "안 봐요", fade(5))
    o.append(f'<div style="position:absolute;left:1240px;top:{y}px;width:584px;height:96px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 24px;border-radius:12px;background:#FFFFFF;border:2px solid {LINE}">'
             + p(f"width:70px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{INK}", str(i_)) + p(f"width:170px;flex:none;font-size:28px;color:{INK}", nm) + cmp_ + '</div>')
o.append(f'<div{fade(4)} style="position:absolute;left:1240px;top:{260 + 2 * 116 - 4}px;width:584px;height:104px;box-sizing:border-box;border:4px solid {GR};border-radius:14px"></div>')
o.append(p(f"position:absolute;left:1240px;top:{260 + 4 * 116 + 6}px;width:584px;font-size:24px;line-height:1.5;color:{SUB}", "3번에서 return으로 함수가 끝나서 4번은 안 봐요", fade(5)))
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:{el.top + el.h + 40}px;width:1080px;height:100px;box-sizing:border-box;padding:0 28px;border-radius:14px;background:#FFFFFF;border:3px solid {RESP};display:flex;align-items:center;gap:20px">'
         + p(f"font-size:26px;font-weight:900;color:{RESP};white-space:nowrap", "응답") + p(f"font-family:{MONO};font-size:26px;color:{INK};white-space:pre", e('{"id":3,"name":"필통","price":5500,"soldOut":false}')) + '</div>')
o.append(why("찾자마자 return으로 끝내면, 남은 상품을 더 보지 않아요.", 6))
W("path_loop", o, "함수 안을 한 줄씩 따라가요. product_id에는 3이 들어 있어요. for 문이 products에서 상품을 하나씩 꺼내 m에 담아요. 첫 상품의 id는 1이라 1 == 3은 False, 다음은 2라 False, 세 번째 필통에서 3 == 3이 True예요. 그러면 return m으로 필통을 돌려주고 함수가 바로 끝나요. 4번 가위는 보지도 않아요. 응답 칸의 글자는 앞 장에서 curl로 받은 실제 응답이고, 오른쪽 비교 칸은 코드가 도는 순서를 그린 그림이에요.")

# a missing product
o = [sec("path_none")] + head(P2, "없는 9번에도 200 OK로 답해요")
def no_headers(rows):
    """Keeps the command, the status line and the body; the header lines are cut (said in the notes)."""
    return [r for r in rows if r[0] != "hdr" and r[1].strip()]


t9 = cterm(96, 230, 1728, "hint", "curl -i localhost:8000/products/9", 34, "터미널 · 4강 우리 서버", keep=no_headers)
o.append(t9.html())
o.append(t9.box(1, 1, "200 OK", OR))
o.append(t9.mark(1, len(t9.lines) - 1, "9번 상품은 없어요", RESP, 0, 0.35))
r2 = R2["scenes"]["read"][4]
rows2 = no_headers([("cmd", r2["cmd"])] + kinds(clean(r2["out"]).rstrip("\n")))
t2_ = Term(96, t9.top + t9.h + 60, 1728, rows2, fit(rows2, 1728, 34), "터미널 · 2강 연습 서버(shop_server.py)", fade(2))
o.append(t2_.html())
o.append(t2_.box(2, 1, "404 Not Found", RED))
o.append(T(t9.end(1) + 26, t9.y(1), "없다는 말은 본문에만 있어요", lt(OR), 1, 26))
o.append(T(t2_.end(1) + 26, t2_.y(1), "2강 연습 서버는 번호도 404였어요", lt(RED), 2, 26))
o.append(caption(t2_.top + t2_.h + 34, "번호가 200이면 fetch의 res.ok도 true라서 성공으로 읽어요. 6강에서 404로 고쳐요", 3, size=28))
W("path_none", o, "없는 9번을 불러 봐요. for 문이 넷을 다 봐도 못 찾으면 마지막 줄 return이 9번 상품은 없어요를 돌려줘요. 그런데 -i로 보면 상태 줄이 200 OK예요. 없다는 말은 본문에만 있고, 번호는 잘 됐다고 말해요. 2강의 연습 서버는 같은 요청에 404 Not Found를 줬어요. React 14강에서 res.ok로 성공을 가렸는데, 200이 오면 res.ok가 true라 화면은 성공으로 읽어요. 함수에서 404를 돌려주는 방법은 6강에서 배워요. 오늘은 이 어색함을 남겨 둬요. 아래 터미널은 2강 덱을 만들 때 연습 서버로 실제로 실행한 결과예요. 두 터미널 모두 헤더 줄은 줄이고 상태 줄과 본문만 남겼어요." + CURLN)

# =====================================================================================================================
# Part 3: the type hint
# =====================================================================================================================
P3 = "3. 타입 힌트가 하는 일"


def hint_slide(sid, state, title, cmds, nths, log_cmds, mark_word, mark_col, tag_txt, notes, extra=None, transition="fade"):
    o = [sec(sid, transition)] + head(P3, title)
    a = lno(state, '@app.get("/products/{product_id}")')
    eh = ed(96, 196, 980, state, a, a + 6, 28, tid="h-ed")
    o.append(eh.html())
    rows = []
    for c_, n_ in zip(cmds, nths):
        c2, out_, _ = cmdout("hint", c_, n_)
        rows += [("cmd", c2)] + out_rows(out_, 708, 22)
    tr = Term(1116, 196, 708, rows, fit(rows, 708, 24), "터미널 · 고객", tid="h-t")
    o.append(tr.html())
    lines = []
    for c_, n_ in zip(log_cmds, nths):
        lines += step("hint", c_, n_)["server"]
    ts = sterm(96, max(eh.top + eh.h, tr.top + tr.h) + 40, 1728, lines, 26, tid="h-s")
    o.append(ts.html())
    return o, eh, tr, ts


o, eh, tr, ts = hint_slide("hint_trap", "nohint_print", "힌트를 빼면, 있는 3번도 없다고 해요",
                           ["curl localhost:8000/products/3", "curl localhost:8000/products/1"], [0, 0], ["curl localhost:8000/products/3", "curl localhost:8000/products/1"], None, None, None, "")
o.append(eh.under(1, 1, "product_id", lt(GRAY)))
o.append(T(eh.end(1) + 20, eh.cy(1), "힌트 없음", lt(GRAY), 1, 24))
o.append(eh.tint(1, 2, 1, "#F2C94C", 0.16))
o.append(tr.box(2, 1, "3번 상품은 없어요", RED))
o.append(tr.box(2, 3, "1번 상품은 없어요", RED))
i_s = ts.find("product_id: 3")
o.append(ts.box(3, i_s, "<class 'str'>", RED))
o.append(ts.box(3, ts.find("product_id: 1"), "<class 'str'>", RED))
o.append(T(ts.end(i_s) + 30, ts.y(i_s), "주소에서 꺼낸 3은 글자 \"3\"이에요", lt(RED), 3, 26))
o.append(why("print로 값과 type()을 찍으면 서버 터미널에서 함수 안을 들여다볼 수 있어요.", 4))
W("hint_trap", o, "타입 힌트 : int를 빼면 어떻게 될까요? 확인하려고 함수 첫 줄에 print를 하나 넣었어요. 파이썬 프로그래밍 1강에서 배운 type()으로 product_id의 종류도 같이 찍어요. 3번 필통은 분명히 있는데, curl을 보내면 3번 상품은 없어요가 와요. 1번도 없다고 해요. 서버 터미널을 보면 이유가 나와요. product_id는 3인데 class str, 글자예요. 주소는 처음부터 끝까지 글자라서, 힌트가 없으면 FastAPI는 글자 그대로 넘겨줘요. print는 서버 터미널에 찍혀요. 고객 터미널에는 안 나와요. 서버 로그의 포트 번호(127.0.0.1 뒤)는 요청마다 바뀌어요." + CURLN)

# why "3" != 3
o = [sec("hint_why")] + head(P3, "글자 \"3\"과 숫자 3은 달라서, == 가 늘 False예요")
o.append(p(f"position:absolute;left:96px;top:210px;font-size:28px;font-weight:700;color:{SUB}", 'products의 m["id"]'))
o.append(p(f"position:absolute;left:1180px;top:210px;font-size:28px;font-weight:700;color:{SUB}", "주소에서 온 product_id"))
rows_ = []
for k, (i_, nm) in enumerate(MN):
    y = 270 + k * 118
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:560px;height:96px;box-sizing:border-box;display:flex;align-items:center;gap:22px;padding:0 26px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
             + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:#098658", str(i_)) + p(f"font-size:26px;color:{SUB}", f"int · {nm}") + '</div>')
    o.append(p(f"position:absolute;left:700px;top:{y + 24}px;width:440px;text-align:center;font-family:{MONO};font-size:34px;font-weight:700;color:{RED}", f'{i_} == "3" → False', rise(1) + DELAY(k * 160)))
    o.append(f'<div style="position:absolute;left:1180px;top:{y}px;width:400px;height:96px;box-sizing:border-box;display:flex;align-items:center;gap:22px;padding:0 26px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
             + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:#A31515", '"3"') + p(f"font-size:26px;color:{SUB}", "str") + '</div>')
o.append(box(2, 85, 270 + 2 * 118 - 11, 1506, 118, RED, 5, 18))
o.append(T(1620, 270 + 2 * 118 + 48, "생긴 건 같아도 종류가 달라요", RED, 2, 26, w=240))
o.append(caption(790, "넷 다 False라 for 문이 끝나고, 마지막 줄 \"3번 상품은 없어요\"가 나가요", 3, size=28))
o.append(note(96, 870, 1728, "파이썬 프로그래밍 1강의 type()과 int(), str()을 떠올려요. 3과 \"3\"은 종류가 달라서 서로 같은지 물으면 False예요.", None, 26, fade(3)))
W("hint_why", o, "왜 없다고 했는지 for 문 안의 비교를 펼쳐 봐요. products의 id는 숫자 1, 2, 3, 4예요. product_id는 따옴표가 붙은 글자 3이에요. 숫자와 글자를 ==로 비교하면 생긴 게 같아도 False예요. 세 번째 줄, 3과 글자 3도 False라서 for 문이 넷을 다 보고 끝나요. 그러면 마지막 줄 return이 없어요를 보내요. 오류가 나지 않고 틀린 답이 와서 찾기 어려운 함정이에요. 이 장의 비교는 파이썬 규칙을 그린 그림이고, 앞 장의 서버 터미널 class str이 실제 증거예요.")

# with : int
o, eh, tr, ts = hint_slide("hint_int", "int_print", "product_id: int를 붙이면 FastAPI가 숫자로 바꿔 줘요",
                           ["curl localhost:8000/products/3", "curl localhost:8000/products/9"], [1, 0], ["curl localhost:8000/products/3", "curl localhost:8000/products/9"], None, None, None, "", transition="magic")
xh, yh, wh, hh = eh.word(1, ": int")
o.append(f'<span{MARK(1)} style="position:absolute;left:{xh - 3:.0f}px;top:{yh + 4:.0f}px;width:{wh + 6:.0f}px;height:{hh - 8:.0f}px;border-radius:6px;background:rgba(162,59,114,0.55);mix-blend-mode:screen"></span>')
o.append(T(eh.end(1) + 20, eh.cy(1), "타입 힌트", lt(HINT), 1, 24))
o.append(tr.mark(2, 1, '"name":"필통"', SRV, 0, 0.3))
i_s = ts.find("product_id: 3")
o.append(ts.box(3, i_s, "<class 'int'>", GR))
o.append(T(ts.end(i_s) + 30, ts.y(i_s), "이번에는 숫자 3이에요", lt(GR), 3, 26))
o.append(why("힌트 하나로 FastAPI가 글자를 int로 바꿔 줘서, 함수 안에서는 숫자로만 생각하면 돼요.", 4))
W("hint_int", o, "같은 코드에 : int 하나만 붙였어요. 저장하고 같은 요청을 보내 봐요. 이번엔 필통이 와요. 서버 터미널을 보면 product_id가 3, class int, 숫자예요. FastAPI가 매개변수의 타입 힌트를 읽고, 주소에서 꺼낸 글자 3을 int로 바꿔서 넘겨준 거예요. 그래서 m의 id와 비교가 맞아요. 9번처럼 없는 번호는 숫자로 바뀐 뒤 for 문이 못 찾아서 없어요가 가요. 확인이 끝났으면 print 줄은 지워요. 오늘 끝 코드에는 print가 없어요." + CURLN)

# compare the three kinds of hints
o = [sec("hint_cmp")] + head(P3, "같은 타입 힌트인데, FastAPI는 바꾸고 검사까지 해요")
cols = [("", 290), ("FastAPI 1강 · 파이썬 함수", 476), ("오늘 · FastAPI 매개변수", 500), ("React 4강 · TypeScript", 462)]
CR = [("모양", C("price: int", HINT), C("product_id: int", HINT), C("price: number", BL)),
      ("언제 검사하나요", "검사하지 않아요", "요청이 올 때마다", "실행 전에 tsc와 VS Code가"),
      ("틀린 값이 오면", "그대로 실행돼요", "422로 막아요. 함수는 안 불려요", "빨간 밑줄과 빌드 오류"),
      ("값을 바꾸나요", "안 바꿔요", '"3"을 3으로 바꿔요', "안 바꿔요"),
      ("그 밖에", "VS Code 말풍선, 자동 완성", "/docs의 칸 설명", "말풍선, 자동 완성")]
colors = {(r, 2): HINT for r in (1, 2, 3)}
o.append(table(96, 200, 1728, cols, [list(r) for r in CR], 26, 104, attrs=STAGGER(1, 110), colors=colors))
o.append(f'<div{fade(2)} style="position:absolute;left:{96 + 290 + 476 - 26}px;top:192px;width:{500 + 2}px;height:{92 + 5 * 104 + 16}px;box-sizing:border-box;border:4px solid {HINT};border-radius:16px"></div>')
o.append(caption(856, "파이썬은 힌트를 읽지 않지만, FastAPI는 힌트를 읽고 일해요", 3, size=28))
W("hint_cmp", o, "1강에서 파이썬 함수에 타입 힌트를 붙였을 때는, 다른 타입을 넣어도 파이썬이 그대로 실행했어요. 힌트는 사람과 VS Code가 읽는 메모였어요. React 4강의 TypeScript는 실행하기 전에 tsc와 VS Code가 검사해서 빨간 밑줄을 그어 줬고, 실행할 때는 타입이 사라졌어요. FastAPI는 둘과 달라요. 요청이 올 때마다 매개변수의 힌트를 읽고, 주소의 글자를 그 타입으로 바꿔요. 바꿀 수 없으면 함수를 부르지도 않고 422로 막아요. 앞 장의 print 코드에 /products/abc를 보냈더니 서버 터미널에 product_id 줄 없이 422 한 줄만 찍혔어요. 함수가 불리지 않았다는 증거예요. 다음 파트에서 그 422를 읽어요.")

# =====================================================================================================================
# Part 4: reading a 422
# =====================================================================================================================
P4 = "4. 422 읽기"

o = [sec("e422")] + head(P4, "숫자 자리에 abc를 보내면 422가 와요")
te = cterm(96, 200, 1728, "hint", "curl -i localhost:8000/products/abc", 30, "터미널 · 고객", nth=0)
o.append(te.html())
o.append(te.box(1, 1, "422 Unprocessable Content", RED))
o.append(T(te.end(1) + 26, te.y(1), "처리할 수 없는 내용이에요", lt(RED), 1, 26))
o.append(te.mark(2, te.find('"detail"'), '"detail"', RED, 0, 0.35))
o.append(T(te.end(te.find('"detail"')) + 26, te.y(te.find('"detail"')), "무엇이 틀렸는지 적힌 목록", lt(RED), 2, 26))
ts = sterm(96, te.top + te.h + 36, 1728, step("hint", "curl -i localhost:8000/products/abc", 0)["server"], 28, "서버 터미널 · uv run fastapi dev", fade(3))
o.append(ts.html())
o.append(T(ts.x + 20, ts.top + ts.h + 40, "서버 터미널에도 422가 찍혀요. 함수에 들어가기 전에 막혔어요", RED, 3, 26, lead=False))
W("e422", o, "product_id가 int라고 했으니 숫자가 아닌 abc를 보내 봐요. 상태 줄이 422 Unprocessable Content예요. 요청은 받았는데 안에 든 내용을 처리할 수 없다는 뜻이에요. 본문에는 detail이라는 이름 아래 무엇이 틀렸는지가 적혀 있어요. 2.5처럼 소수를 보내도 같은 422가 와요. 서버 터미널에도 422가 찍혀요. 3파트의 print를 넣은 코드로 같은 요청을 보냈을 때는 product_id 줄 없이 422 한 줄만 찍혔어요. FastAPI가 함수를 부르기 전에 막았기 때문이에요." + ONELINE + CURLN)

# the detail tags
o = [sec("detail")] + head(P4, "detail의 네 칸이 어디서 무엇이 틀렸는지 알려 줘요")
_, out_abc, _ = cmdout("hint", "curl localhost:8000/products/abc", 1)
d = json.loads(out_abc)["detail"][0]
PRETTY = ['{', '  "detail": [', '    {', f'      "type": "{d["type"]}",', f'      "loc": ["{d["loc"][0]}", "{d["loc"][1]}"],',
          f'      "msg": "{d["msg"]}",', f'      "input": "{d["input"]}"', '    }', '  ]', '}']
fsd = 31
lhd = fsd * 1.62
cw_ = int(max(tw(l, fsd) for l in PRETTY) + 64)
o.append(f'<div id="dcard" style="position:absolute;left:96px;top:206px;width:{cw_}px;height:{int(len(PRETTY) * lhd + 48)}px;box-sizing:border-box;padding:24px 32px;border-radius:16px;background:#FFFFFF;border:3px solid {RED}">'
         + "".join(p(f"height:{lhd:.0f}px;font-family:{MONO};font-size:{fsd}px;line-height:{lhd:.0f}px;color:{INK};white-space:pre", e(l)) for l in PRETTY) + '</div>')
dy = lambda i: 206 + 24 + i * lhd + lhd / 2
dx = lambda s: 96 + 3 + 32 + tw(s, fsd)
TAGS = [(3, f'"type": "{d["type"]}",', "어떤 검사: 정수로 바꾸기 실패", 1), (4, PRETTY[4].strip(), "어디: 경로 칸의 product_id", 2),
        (6, PRETTY[6].strip(), "보낸 값: abc", 4)]
tx_ = max(dx("      " + t_) for _, t_, _, _ in TAGS) + 40
for i, t_, txt, od in TAGS:
    o.append(underline(od, dx("      "), dx("      " + t_.rstrip(",")), dy(i) + 19, RED, 4))
    o.append(T(tx_, dy(i), txt, RED, od, 26))
o.append(underline(3, dx("      "), dx(PRETTY[5].rstrip(",")), dy(5) + 19, RED, 4))
o.append(p(f"position:absolute;left:96px;top:{206 + len(PRETTY) * lhd + 48 + 24:.0f}px;width:1728px;font-size:26px;line-height:1.5;color:{RED};font-weight:700",
           "msg: 정수여야 하는데, 글자를 정수로 바꿀 수 없어요", fade(3)))
o.append(note(96, 206 + len(PRETTY) * lhd + 48 + 74, 1728, "틀린 곳이 여럿이면 detail 목록에 칸이 여러 개 와요. loc의 첫 칸은 어디서 꺼낸 값인지(path는 경로), 둘째 칸은 매개변수 이름이에요.", None, 26, fade(5)))
W("detail", o, "앞 장의 본문 한 줄을 들여쓰기만 해서 펼쳤어요. 글자는 실제 응답 그대로예요. detail은 목록이고 틀린 곳 하나가 칸 하나예요. type은 어떤 검사에서 걸렸는지예요. int_parsing은 정수로 바꾸다 실패했다는 뜻이에요. loc은 위치예요. 첫 칸 path는 경로에서 꺼낸 값이라는 뜻이고, 둘째 칸 product_id는 매개변수 이름이에요. msg는 영어 설명이에요. 정수여야 하는데 글자를 정수로 바꿀 수 없다고 해요. input은 고객이 실제로 보낸 값 abc예요. 422가 오면 loc으로 어디인지, input으로 무엇을 보냈는지부터 봐요.")

# who fixes a 422
o = [sec("who422")] + head(P4, "422도 4xx예요. 요청을 보낸 고객이 고쳐요")
W4 = [("400", "Bad Request", "본문이 잘못됐어요", "2강"), ("404", "Not Found", "그런 주소가 없어요", "2강, 오늘 1파트"), ("405", "Method Not Allowed", "그 주소에 없는 메서드예요", "2강"),
      ("415", "Unsupported Media Type", "Content-Type이 달라요", "2강"), ("422", "Unprocessable Content", "받은 값이 타입에 안 맞아요", "오늘")]
rows4 = "".join(f'<div{" " + MARK(2) if n == "422" else ""} style="height:96px;display:flex;flex-direction:row;align-items:center;gap:26px;border-top:2px solid {LINE};{"background:rgba(163,49,49,0.08);" if n == "422" else ""}">'
                + p(f"width:110px;flex:none;padding-left:12px;font-family:{MONO};font-size:40px;font-weight:900;color:{OR if n != '422' else RED}", n)
                + p(f"width:470px;flex:none;font-family:{MONO};font-size:26px;color:{SUB};white-space:nowrap", e(nm))
                + p(f"width:560px;flex:none;font-size:28px;font-weight:700;color:{INK}", e(m)) + p(f"font-size:24px;color:{GRAY};white-space:nowrap", e(w_)) + '</div>' for n, nm, m, w_ in W4)
o.append(p(f"position:absolute;left:96px;top:200px;font-size:32px;font-weight:900;color:{OR}", "4xx · 요청을 고쳐요"))
o.append(f'<div{STAGGER(1, 110)} style="position:absolute;left:96px;top:256px;width:1728px;display:flex;flex-direction:column">' + rows4 + '</div>')
r2a = R2["scenes"]["read"][6]
DETAIL_SHORT = e('{"detail": [ … ]}')
body2 = clean(r2a["out"]).rstrip("\n").split("\n")[-1]
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:790px;width:1728px;height:120px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:column;justify-content:center;gap:6px">'
         + p(f"font-size:26px;color:{SUB}", "2강 연습 서버는 오류를 error 칸에 적었어요. FastAPI는 detail 칸에 적어요")
         + p(f"font-family:{MONO};font-size:26px;color:{INK};white-space:pre", e(body2) + "   " + f'<span style="color:{RED}">{DETAIL_SHORT}</span>') + '</div>')
W("who422", o, "2강에서 4로 시작하는 번호는 요청을 보낸 고객이 고친다고 했어요. 오늘 만난 422도 4xx예요. 주소의 abc를 숫자로 고쳐 보내면 풀려요. 400과 비슷하지만, FastAPI는 본문이나 주소의 값이 정해 둔 타입에 안 맞을 때 422를 써요. 오류 본문 모양도 달라요. 2강 연습 서버는 error라는 이름에 한국어 문장 하나를 줬어요. FastAPI는 detail이라는 이름에 목록을 줘요. 그래서 fetch로 받을 때도 error가 아니라 detail을 읽어야 해요. 아래 연습 서버 줄은 2강 덱을 만들 때 ?maxPrice=abc에 실제로 받은 본문이에요.")
