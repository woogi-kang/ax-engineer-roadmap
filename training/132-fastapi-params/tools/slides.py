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
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">주소에 든 번호와 조건을<br>매개변수로 받기</p>']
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
W("cover", cov, "온라인 쇼핑몰 우리 문구의 상품 API에 상품 하나만 조회하는 주소와 가격으로 거르는 조건을 추가해요. 3강에서 만든 서버는 상품 목록 전체만 보내서, 2강의 연습 서버가 처리하던 /products/2나 ?maxPrice=5000에 맞는 응답을 보내지 못해요. 주소의 경로에서 꺼내는 값은 경로 매개변수로, 물음표 뒤에서 꺼내는 값은 쿼리 매개변수로 받아요. 매개변수에 타입 힌트를 붙이면 FastAPI가 값을 숫자로 바꾸고, 바꿀 수 없을 때 422로 응답하는 것까지 확인해요.", ("intro", "들어가기"))
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. 매개변수가 필요한 이유"

o = [sec("why")] + head(P1, "상품마다 함수를 만들면 3번은 또 404예요")
ta = cterm(96, 196, 860, "why", "curl localhost:8000/products/1", 24, "요청을 보내는 터미널 · 3강 코드")
o.append(ta.html())
o.append(ta.box(1, 1, '{"detail":"Not Found"}', RED))
o.append(T(ta.end(1) + 24, ta.y(1), "이 주소를 받는 함수가 없어요", lt(RED), 1, 24))
a, b = lno("why", '@app.get("/products/1")'), len(code_lines("why"))
ew = ed(96, ta.top + ta.h + 30, 860, "why", a, b, 28, attrs=fade(2))
o.append(ew.html())
o.append(ew.tint(2, 0, 3, PATHC, 0.16))
o.append(ew.tint(2, 5, 3, PATHC, 0.16))
rows = []
for c_ in ["curl localhost:8000/products/1", "curl localhost:8000/products/2", "curl localhost:8000/products/3"]:
    c2, out_, _ = cmdout("why", c_, 1 if c_.endswith("/1") else 0)
    rows += [("cmd", c2)] + out_rows(out_, 824, 22)
tb = Term(1000, 196, 824, rows, fit(rows, 824, 22), "요청을 보내는 터미널", fade(3))
o.append(tb.html())
o.append(tb.mark(3, 1, '"name":"스프링노트"', SRV, 0, 0.3))
o.append(tb.mark(3, 3, '"name":"볼펜"', SRV, 0, 0.3))
o.append(tb.box(4, 5, '{"detail":"Not Found"}', RED))
o.append(T(tb.x, tb.top + tb.h + 34, "3번 상품을 보내는 함수는 아직 없어요", RED, 4, 26, lead=False))
o.append(caption(ew.top + ew.h + 34, "1번과 2번은 나오지만, 상품이 늘 때마다 함수를 추가해야 해요", 5, size=28))
W("why", o, "3강에서 만든 서버에 /products/1을 요청하면 404와 Not Found가 와요. 3강 코드에는 /와 /products 두 주소만 있기 때문이에요. 그래서 @app.get으로 /products/1과 /products/2 함수를 하나씩 만들었어요. products[0]은 파이썬 프로그래밍 2강에서 배운 대로 리스트의 첫 번째 상품을 꺼내요. 저장하면 개발 서버가 다시 시작되고 1번과 2번은 잘 나와요. 하지만 3번은 함수가 없어서 여전히 404예요. 상품이 네 개면 함수도 네 개가 필요하고, 새 상품이 들어올 때마다 함수를 또 추가해야 해요." + CURLN)

o = [sec("why2")] + head(P1, "상품이 100개면 함수도 100개를 만들어야 해요")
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


o.append(p(f"position:absolute;left:96px;top:210px;font-size:30px;font-weight:900;color:{PATHC}", "번호마다 함수 하나"))
o += addr_rows(96, L, PATHC, 1)
o.append(p(f"position:absolute;left:1004px;top:210px;font-size:30px;font-weight:900;color:{QRYC}", "가격 조건마다 함수 하나", fade(2)))
o += addr_rows(1004, R, QRYC, 2)
o.append(p(f"position:absolute;left:1004px;top:{290 + 4 * 92 + 10}px;width:820px;font-size:26px;line-height:1.5;color:{SUB}", "앞 장의 방법을 100개까지 늘렸을 때를 그렸어요. 실행한 코드는 아니에요", fade(2)))
o.append(caption(900, "주소마다 다른 부분은 숫자뿐이에요. 이 숫자를 매개변수로 받으면 함수를 늘리지 않아도 돼요", 4, size=28))
W("why2", o, "상품이 100개면 함수도 100개를 만들어야 해요. 5,000원 이하인 상품만 보여 주는 화면을 만들려면 함수가 또 필요하고, 기준 가격을 4,500원이나 5,500원으로 바꿀 때마다 하나씩 늘어나요. 클릭했을 때 색칠되는 부분을 보면 주소마다 달라지는 것은 숫자 하나예요. 이 숫자를 매개변수로 받으면 번호로 찾는 함수 하나, 가격으로 거르는 함수 하나로 모두 처리해요. 앞 장의 방법을 100개까지 늘렸다고 보고 그린 그림이라 실행 결과는 없어요.")

# big picture
o = [sec("big")] + head(P1, "FastAPI가 주소의 값을 꺼내 매개변수에 넣어요")
UROWS = [(206, [("localhost:8000", GRAY, None), ("/products/3", PATHC, "경로 (path)")], "def read_product(product_id: int):", "product_id", "3", "3", PATHC, "big-p"),
         (566, [("localhost:8000", GRAY, None), ("/products", PATHC, "경로"), ("?maxPrice=5000", QRYC, "쿼리 (query)")], "def read_products(maxPrice: int | None = None):", "maxPrice", "5000", "5000", QRYC, "big-q")]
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
o.append(caption(916, "경로에 든 값은 경로 매개변수로, ? 뒤의 값은 쿼리 매개변수로 받아요", 5, SUB, 28))
W("big", o, "2강에서 주소를 나눠 읽을 때 경로는 무엇을 요청하는지, 물음표 뒤의 쿼리는 어떤 조건인지를 나타냈어요. 위 줄의 /products/3에서는 경로 끝의 3이 read_product 함수의 매개변수 product_id로 들어가요. 아래 줄의 /products?maxPrice=5000에서는 물음표 뒤의 5000이 read_products 함수의 매개변수 maxPrice로 들어가요. 주소를 나누고 값을 꺼내는 일은 FastAPI가 하니까 함수에는 매개변수만 적으면 돼요. 두 코드는 이번 강의에서 완성할 main.py에서 가져왔어요. 두 함수 이름 read_products와 read_product는 s 한 글자만 다르니 구분해서 보세요.")

# =====================================================================================================================
# Part 2: the path parameter
# =====================================================================================================================
P2 = "2. 경로 매개변수"

o = [sec("path_code")] + head(P2, "주소와 매개변수에 같은 이름 product_id를 적어요")
a = lno("path", '@app.get("/products/{product_id}")')
ep = ed(96, 196, 1180, "path", a, a + 5, 36, lh=1.9)
o.append(ep.html())
x0_, y0_, w0_, h0_ = ep.word(0, "{product_id}")
o.append(tint(1, x0_ - 3, y0_ + 10, w0_ + 6, h0_ - 20, PATHC, 0.38, dark=True))
x1_, y1_, w1_, h1_ = ep.word(1, "product_id")
o.append(tint(1, x1_ - 3, y1_ + 10, w1_ + 6, h1_ - 20, PATHC, 0.38, dark=True))
o.append(link(1, x0_ + w0_ / 2, y0_ + h0_ - 9, x1_ + w1_ / 2, y1_ + 9, lt(PATHC), 4))
o.append(T(ep.left + ep.w + 24, ep.cy(0), "번호가 들어올 자리의 이름", PATHC, 1, 26))
o.append(T(ep.left + ep.w + 24, ep.cy(1), "매개변수에도 같은 이름", PATHC, 2, 26))
o.append(ep.under(3, 1, ": int", HINT))
o.append(T(ep.left + ep.w + 24, ep.cy(1) + 46, ": int는 3파트에서 설명해요", HINT, 3, 24, lead=False))
rl = reload_lines("hint", "path")
keep_ = [rl[0], rl[-1]]
ts = sterm(96, ep.top + ep.h + 40, 1180, keep_, 24, "서버 터미널 · uv run fastapi dev", fade(4))
o.append(ts.html())
o.append(T(ts.x + ts.w + 24, ts.y(0) + 18, "저장하면 개발 서버가 다시 시작돼요", GR, 4, 24, w=520))
o.append(why("주소에서 달라지는 자리에 이름을 붙이면, 함수 하나로 모든 번호를 처리해요.", 5))
W("path_code", o, "앞에서 만든 함수 두 개를 지우고 이 함수 하나로 바꿔요. 데코레이터 주소의 /products/ 뒤에 중괄호로 product_id를 적으면, 이 자리에 온 값을 product_id라는 이름으로 꺼내요. 함수의 매개변수에도 같은 이름을 적어야 FastAPI가 꺼낸 값을 이 매개변수에 넣어요. 이름이 다를 때 나는 오류는 7파트에서 확인해요. 뒤에 붙은 : int는 타입 힌트이고, 꼭 필요한 이유는 3파트에서 설명해요. 파일을 저장하면 서버 터미널에 WatchFiles detected changes가 나오고 서버가 다시 시작돼요. uv run fastapi dev가 파일이 바뀌는지 계속 확인하고 있어서 직접 종료했다가 다시 실행하지 않아도 돼요. 다시 시작할 때 나오는 여덟 줄 가운데 첫 줄과 마지막 줄만 옮겼어요.")

# the value goes in
o = [sec("path_in")] + head(P2, "/products/3을 요청하면 product_id는 3이에요")
fsb = 60
o.append(p(f"position:absolute;left:96px;top:206px;font-size:26px;font-weight:700;color:{GRAY}", "데코레이터에 적은 주소"))
o.append(p(f"position:absolute;left:96px;top:250px;font-family:{MONO};font-size:{fsb}px;font-weight:700;color:{INK};white-space:pre", "/products/"))
cx3 = 96 + tw("/products/", fsb) + 14
o.append(p(f"position:absolute;left:{cx3:.0f}px;top:250px;font-family:{MONO};font-size:{fsb}px;font-weight:700;color:{PATHC};white-space:pre", "{product_id}"))
o.append(p(f"position:absolute;left:96px;top:376px;font-size:26px;font-weight:700;color:{GRAY}", "요청한 주소", fade(1)))
o.append(p(f"position:absolute;left:96px;top:420px;font-family:{MONO};font-size:{fsb}px;font-weight:700;color:{INK};white-space:pre", "/products/", fade(1)))
o.append(p(f"position:absolute;left:{cx3:.0f}px;top:420px;font-family:{MONO};font-size:{fsb}px;font-weight:700;color:{PATHC};white-space:pre", "3", fade(1)))
o.append(outline(1, cx3 - 8, 250, tw("{product_id}", fsb) + 16, 84, PATHC, 4, 12, dash=True))
o.append(outline(1, cx3 - 8, 420, tw("3", fsb) + 16, 84, PATHC, 4, 12))
o.append(T(cx3 + tw("{product_id}", fsb) + 30, 292, "이 자리에 온 값을 꺼내요", PATHC, 1, 26))
dcx = 96 + 30 + tw("def read_product(", 36) + tw("product_id", 36) / 2
o.append(svgpath("pin", f"M{cx3 + tw('3', fsb) / 2:.0f},510 C{cx3 + tw('3', fsb) / 2:.0f},580 {dcx:.0f},580 {dcx:.0f},650"))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:690px;width:860px;height:100px;box-sizing:border-box;padding:0 30px;border-radius:14px;background:{ED_BG};display:flex;align-items:center">'
         + p(f"font-family:{MONO};font-size:36px;white-space:pre", py_line("def read_product(product_id: int):")) + '</div>')
o.append(dot(dcx, 650, "product_id = 3", PATHC, PATH(3, "pin", 1200), 24))
tr = cterm(1100, 206, 724, "hint", "curl localhost:8000/products/3", 30, "요청을 보내는 터미널", fade(4), nth=2)
o.append(tr.html())
o.append(tr.mark(4, 1, '"name":"필통"', SRV, 0, 0.3))
t4 = cterm(1100, tr.top + tr.h + 24, 724, "query", "curl localhost:8000/products/4", 30, "요청을 보내는 터미널", fade(5))
o.append(t4.html())
o.append(t4.mark(5, 1, '"name":"가위"', SRV, 0, 0.3))
o.append(caption(900, "주소의 숫자만 바꿔도 같은 함수가 다른 상품을 찾아요", 5, size=28))
W("path_in", o, "위는 데코레이터에 적은 주소, 아래는 실제로 요청한 주소예요. FastAPI는 두 주소의 /products/가 같은지 확인하고, 중괄호 자리에 온 값을 꺼내 product_id에 넣어요. 그래서 /products/3을 요청하면 product_id는 3이에요. 오른쪽 터미널을 보면 3을 요청했을 때는 필통이, 숫자를 4로 바꿨을 때는 가위가 나왔어요. 두 요청 모두 같은 함수가 처리했고 product_id에 들어간 값만 달랐어요." + ONELINE)

# the for loop
o = [sec("path_loop")] + head(P2, "for 문으로 번호가 같은 상품 찾기")
a = lno("path", "for p in products:")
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
o.append(p(f"position:absolute;left:1240px;top:206px;font-size:26px;font-weight:700;color:{GRAY}", 'p["id"] == product_id (product_id = 3)'))
for k, (i_, nm) in enumerate(MN):
    y = 260 + k * 116
    if k < 3:
        res_ = "True" if i_ == 3 else "False"
        cmp_ = p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{GR if i_ == 3 else GRAY};white-space:nowrap", f"{i_} == 3 → {res_}", fade(2 + k))
    else:
        cmp_ = p(f"font-size:24px;color:{GRAY};white-space:nowrap", "비교하지 않아요", fade(5))
    o.append(f'<div style="position:absolute;left:1240px;top:{y}px;width:584px;height:96px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 24px;border-radius:12px;background:#FFFFFF;border:2px solid {LINE}">'
             + p(f"width:70px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{INK}", str(i_)) + p(f"width:170px;flex:none;font-size:28px;color:{INK}", nm) + cmp_ + '</div>')
o.append(f'<div{fade(4)} style="position:absolute;left:1240px;top:{260 + 2 * 116 - 4}px;width:584px;height:104px;box-sizing:border-box;border:4px solid {GR};border-radius:14px"></div>')
o.append(p(f"position:absolute;left:1240px;top:{260 + 4 * 116 + 6}px;width:584px;font-size:24px;line-height:1.5;color:{SUB}", "3번에서 return을 실행해 함수가 끝났어요", fade(5)))
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:{el.top + el.h + 40}px;width:1080px;height:100px;box-sizing:border-box;padding:0 28px;border-radius:14px;background:#FFFFFF;border:3px solid {RESP};display:flex;align-items:center;gap:20px">'
         + p(f"font-size:26px;font-weight:900;color:{RESP};white-space:nowrap", "응답") + p(f"font-family:{MONO};font-size:26px;color:{INK};white-space:pre", e('{"id":3,"name":"필통","price":5500,"soldOut":false}')) + '</div>')
o.append(why("return을 실행하면 함수가 끝나서, 남은 상품은 비교하지 않고 바로 응답해요.", 6))
W("path_loop", o, "product_id에 3이 들어온 상태에서 함수를 한 줄씩 실행해요. for 문은 products에서 상품을 하나씩 꺼내 p에 넣어요. 첫 상품의 id는 1이라 1 == 3은 False이고, 두 번째도 False예요. 세 번째 필통에서 3 == 3이 True가 되어 return p를 실행해요. 함수가 여기서 끝나기 때문에 4번 가위는 비교하지 않아요. 왼쪽 아래의 응답은 앞 장에서 curl로 받은 값이고, 오른쪽 비교는 실행 순서를 보여 주려고 그린 그림이에요.")

# a missing product
o = [sec("path_none")] + head(P2, "없는 9번을 요청해도 200 OK가 와요")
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
o.append(T(t9.end(1) + 26, t9.y(1), "상품이 없다는 내용은 본문에만 있어요", lt(OR), 1, 26))
o.append(T(t2_.end(1) + 26, t2_.y(1), "2강 연습 서버는 404로 응답했어요", lt(RED), 2, 26))
o.append(caption(t2_.top + t2_.h + 34, "상태 코드가 200이면 fetch의 res.ok가 true라서 화면은 상품을 찾은 것으로 처리해요. 6강에서 고쳐요", 3, size=28))
W("path_none", o, "없는 9번을 요청하면 for 문이 상품 네 개를 모두 비교하고도 찾지 못해서 마지막 줄의 return이 실행돼요. 본문에는 9번 상품은 없어요라고 나오지만 -i로 상태 줄을 보면 200 OK예요. 2강의 연습 서버는 같은 요청에 404 Not Found로 응답했어요. React 14강에서는 res.ok로 요청이 성공했는지 확인했는데, 상태 코드가 200이면 res.ok도 true라서 화면은 상품을 찾은 것으로 처리해요. 함수에서 404로 응답하는 방법은 6강에서 배우니 이번에는 그대로 둬요. 두 터미널 모두 헤더는 빼고 상태 줄과 본문만 옮겼어요. 이 강의에 나오는 연습 서버의 결과는 모두 2강 슬라이드를 만들 때 실행한 거예요.")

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
    tr = Term(1116, 196, 708, rows, fit(rows, 708, 24), "요청을 보내는 터미널", tid="h-t")
    o.append(tr.html())
    lines = []
    for c_, n_ in zip(log_cmds, nths):
        lines += step("hint", c_, n_)["server"]
    ts = sterm(96, max(eh.top + eh.h, tr.top + tr.h) + 40, 1728, lines, 26, tid="h-s")
    o.append(ts.html())
    return o, eh, tr, ts


o, eh, tr, ts = hint_slide("hint_trap", "nohint_print", "타입 힌트를 빼면 3번 상품을 찾지 못해요",
                           ["curl localhost:8000/products/3", "curl localhost:8000/products/1"], [0, 0], ["curl localhost:8000/products/3", "curl localhost:8000/products/1"], None, None, None, "")
o.append(eh.under(1, 1, "product_id", lt(GRAY)))
o.append(T(eh.end(1) + 20, eh.cy(1), "타입 힌트 없음", lt(GRAY), 1, 24))
o.append(eh.tint(1, 2, 1, "#F2C94C", 0.16))
o.append(tr.box(2, 1, "3번 상품은 없어요", RED))
o.append(tr.box(2, 3, "1번 상품은 없어요", RED))
i_s = ts.find("product_id: 3")
o.append(ts.box(3, i_s, "<class 'str'>", RED))
o.append(ts.box(3, ts.find("product_id: 1"), "<class 'str'>", RED))
o.append(T(ts.end(i_s) + 30, ts.y(i_s), "주소에서 꺼낸 3은 문자열 \"3\"이에요", lt(RED), 3, 26))
o.append(why("print로 값과 type()을 출력하면, 함수에 어떤 값이 들어왔는지 서버 터미널에 나와요.", 4))
W("hint_trap", o, "타입 힌트 : int를 빼고, 함수 첫 줄에 product_id의 값과 타입을 출력하는 print를 넣었어요. type()은 파이썬 프로그래밍 1강에서 배웠어요. products에 3번 필통이 있는데도 3번 상품은 없어요라는 응답이 와요. 1번을 요청해도 마찬가지예요. 서버 터미널을 보면 product_id의 값은 3이지만 타입은 class str, 문자열이에요. 주소는 전체가 문자열이라서 타입 힌트가 없으면 FastAPI가 꺼낸 값을 문자열 그대로 전달해요. print의 출력은 서버 터미널에만 나오고 curl을 실행한 터미널에는 나오지 않아요. 서버 기록에서 127.0.0.1 뒤의 포트 번호는 요청할 때마다 달라요.")

# why "3" != 3
o = [sec("hint_why")] + head(P3, "문자열 \"3\"과 숫자 3은 == 결과가 False예요")
o.append(p(f"position:absolute;left:96px;top:210px;font-size:28px;font-weight:700;color:{SUB}", 'products의 p["id"]'))
o.append(p(f"position:absolute;left:1180px;top:210px;font-size:28px;font-weight:700;color:{SUB}", "주소에서 꺼낸 product_id"))
rows_ = []
for k, (i_, nm) in enumerate(MN):
    y = 270 + k * 118
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:560px;height:96px;box-sizing:border-box;display:flex;align-items:center;gap:22px;padding:0 26px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
             + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:#098658", str(i_)) + p(f"font-size:26px;color:{SUB}", f"int · {nm}") + '</div>')
    o.append(p(f"position:absolute;left:700px;top:{y + 24}px;width:440px;text-align:center;font-family:{MONO};font-size:34px;font-weight:700;color:{RED}", f'{i_} == "3" → False', rise(1) + DELAY(k * 160)))
    o.append(f'<div style="position:absolute;left:1180px;top:{y}px;width:400px;height:96px;box-sizing:border-box;display:flex;align-items:center;gap:22px;padding:0 26px;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
             + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:#A31515", '"3"') + p(f"font-size:26px;color:{SUB}", "str") + '</div>')
o.append(box(2, 85, 270 + 2 * 118 - 11, 1506, 118, RED, 5, 18))
o.append(T(1620, 270 + 2 * 118 + 48, "숫자와 문자열이라 타입이 달라요", RED, 2, 26, w=240))
o.append(caption(790, "네 번 모두 False라서 for 문이 끝나고, 마지막 줄의 \"3번 상품은 없어요\"를 보내요", 3, size=28))
o.append(note(96, 870, 1728, "파이썬 프로그래밍 1강에서 int()로 타입을 바꿨어요. 3 == int(\"3\")처럼 숫자로 바꿔서 비교하면 True가 나와요.", None, 26, fade(3)))
W("hint_why", o, "for 문 안에서 어떤 비교를 했는지 펼쳐 봤어요. products의 id는 숫자 1, 2, 3, 4이고 product_id는 따옴표가 붙은 문자열 3이에요. 파이썬에서 정수와 문자열을 ==로 비교하면 False라서, 세 번째 줄의 3과 문자열 3도 같지 않아요. 그래서 상품 네 개를 모두 비교한 뒤 마지막 줄의 return이 실행되고, 없다는 응답이 와요. 서버는 오류 없이 200으로 응답하기 때문에 상태 코드만 봐서는 원인을 알 수 없고, 앞 장처럼 타입을 출력해 봐야 해요. 이 장은 비교 과정을 그린 그림이에요.")

# with : int
o, eh, tr, ts = hint_slide("hint_int", "int_print", "product_id: int를 붙이면 정수로 바꿔서 전달해요",
                           ["curl localhost:8000/products/3", "curl localhost:8000/products/9"], [1, 0], ["curl localhost:8000/products/3", "curl localhost:8000/products/9"], None, None, None, "", transition="magic")
xh, yh, wh, hh = eh.word(1, ": int")
o.append(f'<span{MARK(1)} style="position:absolute;left:{xh - 3:.0f}px;top:{yh + 4:.0f}px;width:{wh + 6:.0f}px;height:{hh - 8:.0f}px;border-radius:6px;background:rgba(162,59,114,0.55);mix-blend-mode:screen"></span>')
o.append(T(eh.end(1) + 20, eh.cy(1), "타입 힌트", lt(HINT), 1, 24))
o.append(tr.mark(2, 1, '"name":"필통"', SRV, 0, 0.3))
i_s = ts.find("product_id: 3")
o.append(ts.box(3, i_s, "<class 'int'>", GR))
o.append(T(ts.end(i_s) + 30, ts.y(i_s), "정수 3으로 바뀌었어요", lt(GR), 3, 26))
o.append(why("FastAPI가 타입 힌트를 보고 정수로 바꿔서 전달하니, 함수에 int()를 적지 않아도 돼요.", 4))
W("hint_int", o, "앞 장의 코드에 : int만 붙이고 저장한 다음 같은 요청을 보냈어요. 이번에는 필통이 오고, 서버 터미널에는 product_id가 3, class int로 나와요. FastAPI가 매개변수의 타입 힌트를 읽고 주소에서 꺼낸 문자열 3을 정수로 바꿔서 전달했기 때문에 id와 비교한 결과가 True가 됐어요. 없는 9번도 정수로 바뀌지만 for 문에서 같은 id를 찾지 못해 없다는 응답이 와요. 확인을 마치면 print 줄은 지우세요. 이번 강의에서 완성할 코드에는 print가 없어요.")

# compare the three kinds of hints
o = [sec("hint_cmp")] + head(P3, "타입 힌트 비교: 파이썬, FastAPI, TypeScript")
cols = [("", 290), ("FastAPI 1강 · 파이썬 함수", 476), ("FastAPI 4강 · 매개변수", 500), ("React 4강 · TypeScript", 462)]
CR = [("적는 방법", C("price: int", HINT), C("product_id: int", HINT), C("price: number", BL)),
      ("검사하는 때", "검사하지 않아요", "요청이 올 때마다", "실행하기 전에 tsc와 VS Code가"),
      ("틀린 값이 오면", "그대로 실행돼요", "함수를 실행하지 않고 422로 응답해요", "빨간 밑줄이 생기고 빌드 오류가 나요"),
      ("타입 변환", "하지 않아요", '"3"을 3으로 바꿔요', "하지 않아요"),
      ("함께 쓰이는 곳", "VS Code의 설명과 자동 완성", "/docs의 매개변수 설명", "VS Code의 설명과 자동 완성")]
colors = {(r, 2): HINT for r in (1, 2, 3)}
o.append(table(96, 200, 1728, cols, [list(r) for r in CR], 26, 104, attrs=STAGGER(1, 110), colors=colors))
o.append(f'<div{fade(2)} style="position:absolute;left:{96 + 290 + 476 - 26}px;top:192px;width:{500 + 2}px;height:{92 + 5 * 104 + 16}px;box-sizing:border-box;border:4px solid {HINT};border-radius:16px"></div>')
o.append(caption(856, "파이썬은 타입 힌트를 검사하지 않고 실행하지만, FastAPI는 요청마다 읽어서 변환하고 검사해요", 3, size=28))
W("hint_cmp", o, "타입 힌트를 적는 방법은 비슷하지만 하는 일은 서로 달라요. 1강에서 파이썬 함수에 타입 힌트를 붙였을 때는 다른 타입을 넣어도 그대로 실행됐어요. 그때 힌트는 사람과 VS Code가 참고하는 정보였어요. React 4강의 TypeScript는 실행하기 전에 tsc와 VS Code가 타입을 검사하고, 실행할 때는 타입이 사라져요. FastAPI는 요청이 올 때마다 매개변수의 타입 힌트를 읽고 주소의 값을 그 타입으로 바꿔요. 바꿀 수 없으면 함수를 실행하지 않고 422로 응답해요. print를 넣은 앞 장의 코드에 /products/abc를 보냈을 때도 서버 터미널에는 product_id 줄 없이 422 한 줄만 나왔어요.")

# =====================================================================================================================
# Part 4: reading a 422
# =====================================================================================================================
P4 = "4. 422 응답 읽기"

o = [sec("e422")] + head(P4, "번호 자리에 abc를 보내면 422가 와요")
te = cterm(96, 200, 1728, "hint", "curl -i localhost:8000/products/abc", 30, "요청을 보내는 터미널", nth=0)
o.append(te.html())
o.append(te.box(1, 1, "422 Unprocessable Content", RED))
o.append(T(te.end(1) + 26, te.y(1), "내용을 처리할 수 없다는 뜻이에요", lt(RED), 1, 26))
o.append(te.mark(2, te.find('"detail"'), '"detail"', RED, 0, 0.35))
o.append(T(te.end(te.find('"detail"')) + 26, te.y(te.find('"detail"')), "틀린 값을 알려 주는 목록", lt(RED), 2, 26))
ts = sterm(96, te.top + te.h + 36, 1728, step("hint", "curl -i localhost:8000/products/abc", 0)["server"], 28, "서버 터미널 · uv run fastapi dev", fade(3))
o.append(ts.html())
o.append(T(ts.x + 20, ts.top + ts.h + 40, "서버 터미널에도 422가 나와요. read_product 함수는 실행되지 않았어요", RED, 3, 26, lead=False))
W("e422", o, "product_id를 int로 받는 함수에 숫자가 아닌 abc를 보내면 상태 줄에 422 Unprocessable Content가 나와요. 요청은 받았지만 안에 든 값을 처리할 수 없다는 뜻이에요. 본문의 detail에는 어떤 값이 왜 틀렸는지 적혀 있어요. 2.5처럼 소수를 보내도 같은 422가 와요. 서버 터미널에도 422가 한 줄 나오지만 read_product 함수는 실행되지 않았어요. 3파트에서 print를 넣은 코드에 같은 요청을 보냈을 때 product_id 줄이 나오지 않은 것도 함수가 실행되지 않았기 때문이에요.")

# the detail tags
o = [sec("detail")] + head(P4, "detail의 네 필드에서 틀린 값 찾기")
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
TAGS = [(3, f'"type": "{d["type"]}",', "종류: 정수로 바꾸지 못함", 1), (4, PRETTY[4].strip(), "위치: 경로의 product_id", 2),
        (6, PRETTY[6].strip(), "보낸 값: abc", 4)]
tx_ = max(dx("      " + t_) for _, t_, _, _ in TAGS) + 40
for i, t_, txt, od in TAGS:
    o.append(underline(od, dx("      "), dx("      " + t_.rstrip(",")), dy(i) + 19, RED, 4))
    o.append(T(tx_, dy(i), txt, RED, od, 26))
o.append(underline(3, dx("      "), dx(PRETTY[5].rstrip(",")), dy(5) + 19, RED, 4))
o.append(p(f"position:absolute;left:96px;top:{206 + len(PRETTY) * lhd + 48 + 24:.0f}px;width:1728px;font-size:26px;line-height:1.5;color:{RED};font-weight:700",
           "msg: 정수가 와야 하는데, 받은 문자열을 정수로 바꿀 수 없다는 설명이에요", fade(3)))
o.append(note(96, 206 + len(PRETTY) * lhd + 48 + 74, 1728, "loc의 첫 번째 값은 꺼낸 위치(path는 경로), 두 번째 값은 매개변수 이름이에요. 틀린 값이 여러 개면 detail에 항목도 여러 개 와요.", None, 26, fade(5)))
W("detail", o, "앞 장에서 받은 본문 한 줄을 읽기 쉽게 들여 썼어요. 내용은 실제 응답과 같아요. detail은 목록이고, 틀린 값 하나마다 항목이 하나씩 들어 있어요. type의 int_parsing은 정수로 바꾸다가 실패했다는 뜻이에요. loc은 틀린 값의 위치예요. 첫 번째 값 path는 경로에서 꺼냈다는 뜻이고, 두 번째 값 product_id는 매개변수 이름이에요. msg에는 틀린 이유가 영어 문장으로 적혀 있고, input에는 실제로 보낸 값 abc가 들어 있어요. 422가 오면 loc에서 위치를 찾고 input에서 보낸 값을 확인하세요.")

# who fixes a 422
o = [sec("who422")] + head(P4, "422는 요청을 보낸 쪽에서 고쳐요")
W4 = [("400", "Bad Request", "요청에 든 값이 잘못됐어요", "2강"), ("404", "Not Found", "요청한 주소가 없어요", "2강, 4강 1파트"), ("405", "Method Not Allowed", "그 주소에서 받지 않는 메서드예요", "2강"),
      ("415", "Unsupported Media Type", "받을 수 없는 Content-Type이에요", "2강"), ("422", "Unprocessable Content", "값이 정해 둔 타입과 맞지 않아요", "4강")]
rows4 = "".join(f'<div{" " + MARK(2) if n == "422" else ""} style="height:96px;display:flex;flex-direction:row;align-items:center;gap:26px;border-top:2px solid {LINE};{"background:rgba(163,49,49,0.08);" if n == "422" else ""}">'
                + p(f"width:110px;flex:none;padding-left:12px;font-family:{MONO};font-size:40px;font-weight:900;color:{OR if n != '422' else RED}", n)
                + p(f"width:470px;flex:none;font-family:{MONO};font-size:26px;color:{SUB};white-space:nowrap", e(nm))
                + p(f"width:560px;flex:none;font-size:28px;font-weight:700;color:{INK}", e(m)) + p(f"font-size:24px;color:{GRAY};white-space:nowrap", e(w_)) + '</div>' for n, nm, m, w_ in W4)
o.append(p(f"position:absolute;left:96px;top:200px;font-size:32px;font-weight:900;color:{OR}", "4xx · 요청을 고쳐서 다시 보내요"))
o.append(f'<div{STAGGER(1, 110)} style="position:absolute;left:96px;top:256px;width:1728px;display:flex;flex-direction:column">' + rows4 + '</div>')
r2a = R2["scenes"]["read"][6]
DETAIL_SHORT = e('{"detail": [ … ]}')
body2 = clean(r2a["out"]).rstrip("\n").split("\n")[-1]
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:790px;width:1728px;height:120px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:column;justify-content:center;gap:6px">'
         + p(f"font-size:26px;color:{SUB}", "2강 연습 서버는 오류 내용을 error에, FastAPI는 detail에 담아 보내요")
         + p(f"font-family:{MONO};font-size:26px;color:{INK};white-space:pre", e(body2) + "   " + f'<span style="color:{RED}">{DETAIL_SHORT}</span>') + '</div>')
W("who422", o, "2강에서 4로 시작하는 상태 코드는 요청을 보낸 쪽에서 고쳐야 한다고 배웠어요. 422도 마찬가지라서 주소의 abc를 숫자로 고쳐 다시 보내면 해결돼요. FastAPI는 주소나 본문에 든 값이 정해 둔 타입과 맞지 않을 때 422를 써요. 오류 본문의 모양도 2강과 달라요. 연습 서버는 error에 한국어 문장 하나를 담았고, FastAPI는 detail에 목록을 담아요. 화면에서 fetch로 받은 오류 내용을 보여 줄 때도 error 대신 detail을 읽어야 해요. 아래에 적은 연습 서버의 본문은 ?maxPrice=abc를 보냈을 때 받은 응답이에요.")
