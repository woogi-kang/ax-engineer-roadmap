# All slides of deck 90. Run through gen.py, which defines the helpers.
NODEV = " 출력은 Node.js " + NODE["node"] + "에서 같은 코드를 실제로 실행한 결과예요(수업은 Node.js 26)."
BX, BW = 1340, 480
_tag = tag


def tag(x, y, text, color, order=None, size=28, lead=True, w=None, **kw):
    """Same as base.tag, but a leader label that would run into the browser column (x >= 1320) is shrunk, and reported if still too long."""
    if w is None and lead and x < 1300:
        while size > 20 and x + size * 0.98 * len(text) + 50 > 1320:
            size -= 2
        if x + size * 0.98 * len(text) + 50 > 1320:
            print("TAGFIT too long:", text, round(x))
    return _tag(x, y, text, color, order, size, lead, w, **kw)


def seg(state, f, s, t=None, n=1):
    """(a, b) line indexes from the first line containing s through the line containing t (or n lines)."""
    lines = L(state, f)
    a = next(i for i, l in enumerate(lines) if s in l)
    b = a + n if t is None else next(i for i, l in enumerate(lines) if i >= a and t in l) + 1
    return a, b


def edm(state, f, s, t=None, n=1, **kw):
    a, b = seg(state, f, s, t, n)
    return ed(state, f, a=a, b=b, **kw)


def jsed(code, left, top, w, fs=22, a=None, b=None, **kw):
    lines = code.rstrip("\n").split("\n")[a:b]
    kw.setdefault("path", "js-basics › main.js")
    return Ed(left, top, w, lines, fname="main.js", fs=fs, start=(a or 0) + 1, folder="js-basics", min_fs=16, **kw)


def val(t):
    return {"true": "#569CD6", "false": "#569CD6"}.get(t, "#B5CEA8" if t.replace(".", "").isdigit() else "#D4D4D4")


def term(x, y, w, rows, fs=22, tid=None, attrs=""):
    lh = fs * 1.5
    h = int(46 + 28 + len(rows) * lh + 2)
    body = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:pre;color:#D4D4D4", e(r)) for r in rows)
    idt = f' id="{tid}"' if tid else ""
    return h, (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;background:#111418;border-radius:14px;overflow:hidden">'
               + p(f"height:46px;line-height:46px;padding-left:22px;background:#23272E;font-family:{MONO};font-size:20px;color:#9AA3B2", "$ node main.js")
               + f'<div style="padding:14px 22px">{body}</div></div>')


def swap(x, y, w, s1, s2, order, h_css, y0=0, tid=None):
    """A browser showing s1 that turns into s2 on step `order` (two real screenshots)."""
    b = Browser(x, y, w, s1, h_css=h_css, y0=y0, tid=tid)
    return b, b.html(b.img(s2, fade(order)))


def card_rect(shot, i):
    return dom(shot)["card"][i]["rect"]


def btn_rect(shot, i):
    return dom(shot)["button"][i]["rect"]


def pn(sid):
    return page[sid]


def txt_in(shot, kind="p", start=""):
    return next(x["rect"] for x in dom(shot)[kind] if x["text"].startswith(start))


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 11강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">목록 필터링<br>(filter)</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">원본 목록은 그대로 두고<br>조건에 맞는 것만 골라 그려요</p>']
RX0, RY0 = 1000, 200
cov.append(nbox(RX0, RY0, 220, 560, "menus", "#7FA6F2", "원본 8개", 2, fill="#252C3A", fs=30, subc="#C9D2E3"))
cov.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible"><path d="M{RX0 + 220},{RY0 + 280} L{RX0 + 330},{RY0 + 280}" stroke="#E79A2C" stroke-width="5"/>'
           f'<path d="M{RX0 + 590},{RY0 + 280} L{RX0 + 640},{RY0 + 280}" stroke="#E79A2C" stroke-width="5"/></svg>')
cov.append(nbox(RX0 + 330, RY0 + 190, 260, 180, "filter", "#E79A2C", "조건", 3, fill="#252C3A", fs=34, subc="#C9D2E3"))
cov.append(nbox(RX0 + 640, RY0 + 100, 190, 360, "shown", "#4FC3CC", "맞는 것만", 4, fill="#252C3A", fs=28, subc="#C9D2E3"))
W("cover", cov, "오늘은 메뉴를 조건으로 걸러 보여 주는 방법을 배워요. 9강에서는 검색어 하나로 filter를 썼어요. 이번에는 분류 버튼과 품절 빼기, 가격 조건까지 더해요. 원본 menus는 그대로 두고, 그릴 때마다 조건에 맞는 것만 shown으로 만들어요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1
# =====================================================================================================================
P1 = "1. 왜 필요한가"
o = [sec("why")] + head(P1, "커피만 모은 목록을 복사했더니 라떼가 어긋났어요")
ew = ed("why", "data/menu.ts", a=7, top=196, w=1180, fs=24)
o.append(ew.html())
i1 = ew.find("라떼", 0)
i2 = ew.find("라떼", 1)
o.append(ew.tint(1, i1, 1, ERRC, 0.30))
o.append(tag(ew.end(i1) + 30, ew.cy(i1), "여기는 품절로 고쳤어요", ERRC, 1, 24))
o.append(ew.tint(2, i2, 1, ERRC, 0.30))
o.append(tag(ew.end(i2) + 30, ew.cy(i2), "복사본은 그대로예요", ERRC, 2, 24))
bw = Browser(BX, 196, BW, "why", h_css=800, y0=0)
o.append(bw.html())
for k, st in ((1, 1), (5, 2)):
    o.append(box(st, *bw.rect(card_rect("why", k), 6), ERRC, 4, 18))
o.append(tag(96, ew.top + ew.h + 40, "목록을 복사해 둘수록 고칠 곳이 늘어서, 한 곳을 빠뜨려요", INK, 3, 30, lead=False))
W("why", o, "목록을 복사해 두면 고칠 때마다 모든 복사본을 찾아야 해요. 메뉴 전체 목록 menus에서 라떼를 품절로 바꿨어요. 그런데 커피만 모아 둔 coffeeMenus는 복사본이라 그대로 남았어요. 화면의 전체 목록에서는 라떼에 품절이 붙고, 커피만 목록에서는 주문할 수 있는 것처럼 보여요. 분류가 차, 디저트로 늘어나면 복사본도 그만큼 늘어나요. 원본은 하나만 두고, 보여 줄 때 걸러 내는 방법이 필요해요." + SHOT + PRET)

o = [sec("why2")] + head(P1, "분류와 품절 빼기마다 목록을 만들면 끝이 없어요")
LISTS = [("전체", "all", 8, 6), ("커피", "coffee", 3, 2), ("차", "tea", 2, 2), ("디저트", "dessert", 3, 2)]
cells = []
for r, suf in enumerate(("Menus", "OnSale")):
    for nm, vn, n1, n2 in LISTS:
        col = DATA if r == 0 else TEAL
        cells.append(f'<div style="width:270px;height:196px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {col};padding:20px 22px;display:flex;flex-direction:column;gap:8px">'
                     + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{col}", vn + suf)
                     + p(f"font-size:24px;color:{SUB}", nm + (" · 품절 빼기" if r else ""))
                     + p(f"margin-top:auto;font-size:40px;font-weight:900;color:{INK}", f"{n2 if r else n1}개") + '</div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:220px;width:1170px;display:flex;flex-direction:row;flex-wrap:wrap;gap:30px">' + "".join(cells) + '</div>')
RX2 = 1360
o.append(p(f"position:absolute;left:{RX2}px;top:230px;font-size:36px;font-weight:700;color:{INK}", "분류 4가지", fade(2)))
o.append(p(f"position:absolute;left:{RX2}px;top:290px;font-size:36px;font-weight:700;color:{INK}", "× 품절 빼기 2가지", fade(2)))
o.append(p(f"position:absolute;left:{RX2}px;top:340px;font-size:120px;font-weight:900;line-height:1.45;color:{DATA}", "8개", COUNT(2) + DELAY(200)))
o.append(p(f"position:absolute;left:{RX2}px;top:520px;font-size:28px;color:{SUB}", "목록 8개를 따로 고쳐야 해요", fade(2)))
YK = 700
for k, t_ in enumerate(('keyword "라" · 또 8개', 'keyword "모" · 또 8개', "글자마다 또 …")):
    o.append(f'<div{rise(3)}{DELAY(k * 120)} style="position:absolute;left:{96 + k * 400}px;top:{YK}px;width:370px;height:110px;box-sizing:border-box;border-radius:14px;border:3px dashed {ERRC};background:#FFFFFF;display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{ERRC}", e(t_)) + '</div>')
o.append(p(f"position:absolute;left:{RX2}px;top:{YK - 4}px;width:464px;font-size:30px;font-weight:700;line-height:1.45;color:{ERRC};word-break:keep-all", "검색어까지 더하면 손님이 칠 글자만큼 늘어나서 셀 수 없어요", fade(3)))
o.append(tag(96, 900, "목록은 menus 하나만 두고, 손님이 고른 조건을 기억해 둬요", INK, 4, 32, lead=False))
W("why2", o, "목록을 조건마다 미리 만들어 두는 방법은 조건이 늘면 감당할 수 없어요. 분류가 전체, 커피, 차, 디저트 네 가지이고 품절 빼기를 켜고 끄는 두 가지면 목록이 여덟 개 필요해요. 라떼 하나를 품절로 바꾸면 라떼가 든 목록을 모두 찾아 고쳐야 해요. 검색어까지 더하면 손님이 어떤 글자를 칠지 모르니 미리 만들 수가 없어요. 그래서 목록은 원본 하나만 두고, 손님이 고른 조건을 state로 기억해 둔 다음 그릴 때 걸러요.")

o = [sec("big")] + head(P1, "원본은 하나, 조건에 맞는 것만 걸러 그려요")
Y = 380
o.append(nbox(96, Y, 340, 190, "menus", DATA, "원본 8개 · 그대로", 1, fs=40, tid="bg-menus"))
o.append(arrow(446, Y + 95, 546, Y + 95, GRAY, 2, 5, 18, wipe=True))
o.append(f'<div{rise(2)} style="position:absolute;left:556px;top:{Y - 70}px;width:560px;height:330px;box-sizing:border-box;border-radius:16px;border:4px solid {FN};background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:556px;top:{Y - 52}px;width:560px;text-align:center;font-family:{MONO};font-size:34px;font-weight:700;color:{FN}", "filter", fade(2)))
for k, (nm, sub) in enumerate((("keyword", "이름에 글자가 있나"), ("category", "고른 분류인가"), ("hideSold", "품절을 뺄까"))):
    yy = Y - 4 + k * 82
    o.append(chip(580, yy, nm, BL, fade(3), 28, tid=f"bg-c{k}"))
    o.append(p(f"position:absolute;left:790px;top:{yy + 8}px;font-size:26px;color:{SUB}", sub, fade(3)))
o.append(p(f"position:absolute;left:556px;top:{Y + 270}px;width:560px;text-align:center;font-size:24px;font-weight:700;color:{BL}", "세 값은 모두 state", fade(3)))
o.append(arrow(1126, Y + 95, 1226, Y + 95, GRAY, 4, 5, 18, wipe=True))
o.append(nbox(1236, Y, 280, 190, "shown", SHOWN, "걸러 낸 결과", 4, fs=40))
o.append(arrow(1526, Y + 95, 1596, Y + 95, GRAY, 5, 5, 18, wipe=True))
o.append(nbox(1606, Y, 218, 190, "map", CARDC, "카드로", 5, fs=36))
o.append(tag(96, 840, "원본 menus는 고치지 않아요. 조건이 바뀌면 shown만 새로 만들어요", INK, 6, 30, lead=False))
o.append(pulse(6, "bg-menus"))
W("big", o, "오늘의 큰 그림이에요. 메뉴 원본 menus는 하나만 두고 건드리지 않아요. 검색어 keyword, 분류 category, 품절 빼기 hideSold 세 값을 state로 두고, 그 값으로 filter를 돌려서 조건에 맞는 shown을 만들어요. shown을 map으로 카드로 그려요. 조건이 바뀌면 다시 그리면서 shown도 새로 만들어요. 그래서 복사본이 없고 고칠 곳은 menus 한 곳이에요.")

o = [sec("smallest")] + head(P1, "분류를 state로 두고 filter 한 번이면 돼요")
e1 = edm("min", "components/MenuList.tsx", "export default function", n=6, top=196, w=1150, fs=26)
o.append(e1.html())
i_c = e1.find("useState")
o.append(e1.tint(1, i_c, 1, DATA, 0.30))
o.append(tag(e1.end(i_c) + 30, e1.cy(i_c), "고른 분류를 기억해요", DATA, 1, 24))
i_s = e1.find("const shown")
o.append(e1.tint(2, i_s, 3, FN, 0.30))
o.append(tag(e1.end(i_s) + 30, e1.cy(i_s), "맞는 것만 골라요", FN, 2, 24))
a2, _ = seg("min", "components/MenuList.tsx", "{categories.map")
e2 = ed("min", "components/MenuList.tsx", a=a2, b=a2 + 6, top=e1.top + e1.h + 24, w=1150, fs=24)
o.append(e2.html())
i_k = e2.find("onClick")
o.append(e2.boxw(3, i_k, "setCategory(c)", FN))
o.append(tag(e2.end(i_k) + 30, e2.cy(i_k), "누르면 분류가 바뀌어요", FN, 3, 24))
bm, html_ = swap(BX, 196, BW, "min0", "min_tea", 3, 700)
o.append(html_)
bt = btn_rect("min0", 2)
cx, cy = bm.pt(bt[0] + bt[2] / 2, bt[1] + bt[3] / 2)
o.append(cursor(3, cx, cy))
o.append(cursor_off(4))
o.append(tag(BX, 196 + bm.h + 30, "차를 누르면 차 2개만 남아요", SHOWN, 4, 28, lead=False))
o.append(why('분류가 바뀌면 목록을 새로 만들지 말고, 같은 menus에서 shown만 다시 걸러요.', 4))
W("smallest", o, "가장 작은 예제로 분류만 걸러 봐요. MenuList에 category state를 만들고 처음 값은 전체로 둬요. shown은 menus.filter로 만들어요. 전체를 골랐거나 메뉴의 category가 고른 분류와 같으면 통과해요. 버튼을 누르면 setCategory로 분류가 바뀌고, 다시 그리면서 shown도 새로 만들어져요. 차를 누르면 녹차와 유자차 두 장만 남아요. 아래 menus 원본은 하나도 바뀌지 않았어요. 화면은 거르기만 보이도록 담기 버튼을 뺀 카드로 찍었어요. 여러분의 MenuList는 10강에서 받은 onAdd를 그대로 두고, 카드에 넘기는 id와 onAdd도 지우지 마세요." + SHOT + PRET + CLIP)

o = [sec("rerender")] + head(P1, "버튼을 누르면 MenuList가 다시 불려서 shown을 새로 걸러요")
er = edm("min_log", "components/MenuList.tsx", "const [category", "console.log", top=196, w=1150, fs=26)
o.append(er.html())
i_sh = er.find("const shown")
o.append(er.tint(3, 0, len(er.lines), DATA, 0.16))
o.append(er.tint(4, i_sh, 3, FN, 0.30))
i_lg = er.find("console.log")
o.append(er.tint(5, i_lg, 1, SHOWN, 0.30))
FLOW = [("1", "차를 눌러요"), ("2", "setCategory로 차를 담아요"), ("3", "MenuList를 처음부터 다시 불러요"), ("4", "filter가 shown을 2개로"), ("5", "카드 2장을 그려요")]
FY = er.top + er.h + 60
fc = [GRAY, DATA, DATA, FN, CARDC]
for k, (n_, t_) in enumerate(FLOW):
    x = 96 + k * 232
    o.append(f'<div{rise(k + 1)}{DIM("flow")} style="position:absolute;left:{x}px;top:{FY}px;width:206px;height:200px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {fc[k]};padding:18px 14px;display:flex;flex-direction:column;gap:10px">'
             + p(f"font-size:36px;font-weight:900;color:{fc[k]}", n_)
             + p(f"font-size:24px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all;overflow-wrap:anywhere", e(t_)) + '</div>')
    if k < 4:
        o.append(arrow(x + 208, FY + 100, x + 230, FY + 100, GRAY, k + 2, 4, 10))
logs = [x["text"] for x in SH["minlog_tea"]["console"] if x["type"] == "log"]
src = f"MenuList.tsx:{er.start + i_lg}"
CXR, CWR = 1290, 534
o.append(console(CXR, 196, CWR, [("info", t_, src) for t_ in logs], fs=20))
o.append(box(5, CXR + 4, 196 + 48 + 2 * 50, CWR - 8, 2 * 50 + 4, SHOWN, 4, 10))
bmr, html_ = swap(CXR, 196 + 48 + 4 * 50 + 30, CWR, "minlog0", "minlog_tea", 1, 370)
o.append(html_)
btr = btn_rect("minlog0", 2)
cx, cy = bmr.pt(btr[0] + btr[2] / 2, btr[1] + btr[3] / 2)
o.append(cursor(1, cx, cy))
o.append(cursor_off(2))
o.append(tag(96, FY + 270, "누를 때마다 함수가 맨 위부터 다시 돌아서, shown도 그때마다 새로 만들어져요", INK, 5, 28, lead=False))
W("rerender", o, "버튼을 누르면 함수 전체가 다시 실행되고, 그때마다 shown을 새로 걸러요. 차 버튼을 누르면 setCategory로 category가 차로 바뀌어요. React는 MenuList 함수를 처음부터 다시 불러요. 이번에는 category가 차라서 filter가 녹차와 유자차 두 개만 남기고, 카드도 두 장만 그려요. 오른쪽 Console에 다시 불릴 때마다 찍은 줄이 보여요. 같은 줄이 두 번씩 찍힌 것은 7강에서 본 것처럼 개발 중에 React가 한 번 더 그려 보며 실수를 찾기 때문이에요." + SHOT + PRET + CONS)

# =====================================================================================================================
# Part 2
# =====================================================================================================================
P2 = "2. filter 하나씩"
o = [sec("table")] + head(P2, "filter는 칸마다 true, false를 물어서 true만 남겨요")
code = NODE["table"]["code"]
et = jsed(code, 96, 196, 1000, fs=22)
o.append(et.html())
iF = et.find("const flags")
o.append(et.lsp(1, iF, 2))
o.append(et.lsp(5, et.find("const cheap"), 2))
o.append(lspot_off(6))
h1, t1 = term(96, et.top + et.h + 24, 1000, [r for r in NODE["table"]["out"].strip().split("\n")], 22)
o.append(t1)
# the four rows on the right: a run band walks down them and each gets its answer
menus4 = [("아메리카노", "4500", True), ("라떼", "5000", True), ("모카", "5500", False), ("녹차", "4800", True)]
RXr = 1220
o.append(p(f"position:absolute;left:{RXr}px;top:200px;font-family:{MONO};font-size:26px;font-weight:700;color:{FN}", "(m) =&gt; m.price &lt;= 5000"))
for k, (nm, pr, ok) in enumerate(menus4):
    yy = 260 + k * 112
    c = SHOWN if ok else RED
    o.append(f'<div id="tb-r{k}" style="position:absolute;left:{RXr}px;top:{yy}px;width:604px;height:90px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {LINE};display:flex;flex-direction:row;align-items:center;padding:0 24px;gap:20px">'
             + p(f"flex:1;font-size:30px;font-weight:700;color:{INK}", nm) + p(f"font-family:{MONO};font-size:26px;color:{SUB}", pr)
             + p(f"width:110px;text-align:center;padding:4px 0;border-radius:999px;background:{c};font-family:{MONO};font-size:26px;font-weight:700;color:#FFFFFF", "true" if ok else "false", fade(k + 1)) + '</div>')
    o.append(run(k + 1, RXr - 8, yy - 8, 620, 106))
o.append(run_off(5))
o.append(p(f"position:absolute;left:{RXr}px;top:730px;font-family:{MONO};font-size:26px;font-weight:700;color:{FN}", "cheap", fade(5)))
for j, k in enumerate((0, 1, 3)):
    o.append(chip(RXr + (0, 188, 298)[j], 780, menus4[k][0], SHOWN, fly(5, f"tb-r{k}"), 26, mono=False))
o.append(p(f"position:absolute;left:{RXr}px;top:870px;width:604px;font-size:26px;font-weight:700;color:{SHOWN}", "true인 세 칸만 새 배열에 담겨요", fade(5)))
W("table", o, "filter는 배열 칸마다 함수를 한 번씩 불러서 true가 나온 칸만 새 배열에 담아요. 위 코드는 같은 조건을 두 가지로 보여 줘요. map으로 칸마다 결과만 뽑으면 true, true, false, true가 나와요. 그 조건을 filter에 넣으면 true인 세 칸만 남아요. 이름에 쓴 m은 칸 하나를 부르는 이름이에요. 모카는 5500원이라 false가 나와서 빠졌어요." + NODEV + PRET)

o = [sec("prices")] + head(P2, "filter는 새 배열을 돌려주고, 원본은 그대로예요")
ep = jsed(NODE["prices"]["code"], 96, 196, 900, fs=26)
o.append(ep.html())
o.append(ep.tint(1, ep.find("const cheap"), 1, FN, 0.28))
o.append(ep.tint(2, ep.find("console.log(prices)"), 1, DATA, 0.28))
h2, t2 = term(96, ep.top + ep.h + 24, 900, NODE["prices"]["out"].strip().split("\n"), 26)
o.append(t2)
NUMS = [4500, 5000, 5500, 4800]
for k, nv in enumerate(NUMS):
    o.append(f'<div id="pr-o{k}" style="position:absolute;left:{1100 + k * 175}px;top:260px;width:160px;height:90px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:4px solid {DATA};display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{DATA}", str(nv)) + "</div>")
o.append(p(f"position:absolute;left:1100px;top:210px;font-family:{MONO};font-size:26px;font-weight:700;color:{DATA}", "prices", ""))
keep = [0, 1, 3]
o.append(p(f"position:absolute;left:1100px;top:530px;font-family:{MONO};font-size:26px;font-weight:700;color:{FN}", "cheap", fade(1)))
for j, k in enumerate(keep):
    o.append(f'<div id="pr-n{j}"{fly(1, f"pr-o{k}")} style="position:absolute;left:{1100 + j * 175}px;top:580px;width:160px;height:90px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:4px solid {FN};display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{FN}", str(NUMS[k])) + "</div>")
o.append(p(f"position:absolute;left:1100px;top:440px;font-size:26px;color:{SUB}", "원본 prices는 그대로", fade(2)))
o.append(pulse(2, "pr-o2"))
o.append(tag(96, 900, "그래서 menus를 여러 번 걸러도 원본은 안 줄어들어요", INK, 3, 30, lead=False))
W("prices", o, "filter는 원본을 고치지 않고 새 배열을 만들어 돌려줘요. 4500, 5000, 5500, 4800에서 5000 이하만 걸렀더니 cheap에는 세 개가 담겨요. 그런데 prices를 다시 찍으면 네 개가 그대로 있어요. 그래서 화면에서 분류를 바꿔 가며 계속 걸러도 menus는 줄어들지 않아요. 이 성질이 오늘 구조의 바탕이에요. 원본을 고치는 경우는 5파트 오류 장에서 봐요." + NODEV + PRET)

o = [sec("includes")] + head(P2, "includes는 빈 글자와 공백 때문에 결과가 달라져요")
ei = jsed(NODE["empty"]["code"], 96, 196, 960, fs=26, lh=2.6)
o.append(ei.html())
outs = NODE["empty"]["out"].strip().split("\n")
notes_ = ["이름에 라가 있어요", "빈 글자는 늘 true예요", "끝의 공백도 글자라서 false", "trim()으로 공백을 지우면 true", "대문자 L이 달라서 false", "소문자로 바꾸면 true"]
for k in range(6):
    o.append(ei.tint(k + 1, k, 1, TEAL if outs[k] == "true" else RED, 0.22))
    o.append(p(f"position:absolute;left:{ei.left + ei.w + 28}px;top:{ei.cy(k) - 20:.0f}px;width:100px;text-align:center;padding:2px 0;border-radius:999px;background:{TEAL if outs[k] == 'true' else RED};font-family:{MONO};font-size:26px;font-weight:700;color:#FFFFFF", outs[k], fade(k + 1)))
    o.append(tag(ei.left + ei.w + 150, ei.cy(k), notes_[k], INK, k + 1, 28, lead=False))
o.append(why('검색어가 비어 있어도 includes("")가 true라서, 검색칸이 비면 전부 나와요. 따로 if를 쓰지 않아요.', 2))
W("includes", o, "includes는 글자 안에 그 글자가 들어 있는지 true, false로 알려 줘요. 빈 글자를 찾으면 늘 true예요. 그래서 검색칸이 비어 있으면 모든 메뉴가 통과해서, 검색어가 없을 때 따로 처리하지 않아도 돼요. 반대로 끝에 공백이 하나 붙은 라 는 false가 나와요. trim을 하면 앞뒤 공백이 지워져서 true가 돼요. 영어는 대문자와 소문자를 다르게 봐서, 비교하기 전에 toLowerCase로 맞춰요. 우리 메뉴는 한글이라 trim만 써요." + NODEV + PRET)

o = [sec("search")] + head(P2, "9강의 검색도 같은 filter 한 줄이었어요")
es = edm("search", "components/MenuList.tsx", "const [keyword", n=3, top=196, w=1150, fs=26)
o.append(es.html())
i_f = es.find("const shown")
es2_top = es.top + es.h + 24
o.append(es.boxw(1, i_f, "m.name.includes(keyword)", FN))
o.append(tag(96, es2_top + 350, "이름에 검색어가 들어 있으면 통과해요", FN, 1, 28, lead=False))
es2 = edm("search", "components/MenuList.tsx", "<input", "/>", top=es.top + es.h + 24, w=1150, fs=26)
o.append(es2.html())
o.append(es2.boxw(2, es2.find("onChange"), "setKeyword", DATA))
o.append(tag(96, es2_top + 410, "onChange가 친 글자를 keyword state에 담아요", DATA, 2, 28, lead=False))
bs, html_ = swap(BX, 196, BW, "search0", "search_ra", 2, 700)
o.append(html_)
o.append(tag(BX, 196 + bs.h + 30, "라를 치면 라떼만 남아요", SHOWN, 3, 28, lead=False))
W("search", o, "9강에서 만든 검색이에요. keyword state에 친 글자를 담고, shown은 menus.filter로 이름에 keyword가 들어 있는 것만 걸러요. 처음에는 keyword가 빈 글자라서 includes가 모두 true를 돌려주고, 여덟 장이 다 보여요. 라를 치면 라떼 하나만 남아요. 오늘은 이 filter에 조건을 더해 가요." + SHOT + PRET + CLIP)

# =====================================================================================================================
# Part 3
# =====================================================================================================================
P3 = "3. 조건 넓히기"
o = [sec("cat")] + head(P3, "분류 버튼도 배열을 map으로 돌려 만들어요")
ec = edm("full", "components/MenuList.tsx", 'const categories', n=3, top=196, w=1150, fs=22)
o.append(ec.html())
o.append(ec.boxw(1, 0, "categories", DATA))
o.append(tag(ec.end(0) + 30, ec.cy(0), "버튼 이름을 배열로 모아요", DATA, 1, 24))
ec2 = edm("full", "components/MenuList.tsx", '<div className="mt-4 flex', "</div>", top=ec.top + ec.h + 20, w=1150, fs=24)
o.append(ec2.html())
ik = ec2.find("className={category")
o.append(ec2.tint(2, ik, 1, FN, 0.28))
o.append(tag(96, ec2.top + ec2.h + 30, "진한 버튼이 지금 고른 분류예요", FN, 2, 28, lead=False))
bcb, html_ = swap(BX, 196, BW, "full0", "full_tea", 3, 700)
o.append(html_)
bt = btn_rect("full0", 2)
cx, cy = bcb.pt(bt[0] + bt[2] / 2, bt[1] + bt[3] / 2)
o.append(cursor(3, cx, cy))
o.append(cursor_off(4))
o.append(why("버튼을 하나씩 손으로 적으면 분류가 늘 때마다 줄이 늘어요. 배열에 이름만 더하면 돼요.", 4))
W("cat", o, "분류 버튼은 이름 배열을 map으로 돌려서 만들어요. 8강에서 카드를 map으로 그린 것과 같아요. categories 배열에 전체, 커피, 차, 디저트를 적고, 버튼마다 누르면 setCategory로 그 이름을 담아요. 지금 고른 분류와 같은 버튼만 진한 색으로 칠해요. 분류가 하나 늘면 배열에 이름 하나만 더하면 돼요. 차를 누르면 목록이 차 두 장으로 바뀌어요." + SHOT + PRET + CLIP)

o = [sec("hide")] + head(P3, "품절 빼기는 체크하지 않으면 모두 통과시켜요")
ah, _ = seg("full", "components/MenuList.tsx", "type=\"checkbox\"")
eh = ed("full", "components/MenuList.tsx", a=ah - 1, b=ah + 4, top=196, w=1150, fs=24)
o.append(eh.html())
o.append(eh.boxw(1, eh.find("checked"), "checked={hideSold}", DATA))
o.append(tag(eh.end(eh.find("checked")) + 30, eh.cy(eh.find("checked")), "체크하면 true", DATA, 1, 22))
eh2 = edm("full", "components/MenuList.tsx", "const matchSold", n=1, top=eh.top + eh.h + 24, w=1150, fs=28)
o.append(eh2.html())
o.append(eh2.boxw(2, 0, "!hideSold || !m.soldOut", FN))
# truth table
TX, TY = 96, eh2.top + eh2.h + 30
cols = ["hideSold", "m.soldOut", "통과"]
rows_ = [("false", "아무거나", "통과", True), ("true", "false", "통과", True), ("true", "true", "빠져요", False)]
o.append(f'<div{fade(3)} style="position:absolute;left:{TX}px;top:{TY}px;width:1150px;height:{54 + 3 * 52 + 8}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};overflow:hidden">'
         + "".join(f'<div style="display:flex;flex-direction:row;height:{54 if r < 0 else 52}px;align-items:center;padding:0 28px;border-top:{0 if r < 0 else 2}px solid {LINE};background:{"#F1EFE8" if r < 0 else "#FFFFFF"}">'
                   + "".join(p(f"flex:1;font-family:{MONO};font-size:24px;font-weight:700;color:{(SHOWN if row[3] else RED) if (r >= 0 and ci == 2) else INK}", c_) for ci, c_ in enumerate(cols if r < 0 else row[:3])) + '</div>'
                   for r, row in [(-1, None)] + list(enumerate(rows_))) + '</div>')
bh, html_ = swap(BX, 196, BW, "full0", "full_hide", 4, 700)
o.append(html_)
cb = dom("full0")["input"]
chk = next(x["rect"] for x in cb if x["rect"][2] < 40)
cx, cy = bh.pt(chk[0] + chk[2] / 2, chk[1] + chk[3] / 2)
o.append(cursor(4, cx, cy))
o.append(cursor_off(5))
o.append(tag(BX, 196 + bh.h + 30, "라떼와 마들렌이 빠져요", SHOWN, 5, 28, lead=False))
o.append(why("체크 안 했으면 !hideSold가 true라서 품절이어도 통과해요. 둘 중 하나만 true면 돼요.", 3))
W("hide", o, "품절 빼기 체크박스도 state 하나로 둬요. checked에는 hideSold를 넣고, 바뀔 때 e.target.checked를 담아요. 조건은 hideSold가 아니거나, 품절이 아닐 때 통과예요. 체크하지 않았으면 앞쪽이 true라서 품절이어도 통과하고, 체크했을 때만 품절인 메뉴가 빠져요. 아래 표처럼 세 경우로 나눠 읽으면 돼요. 체크하면 라떼와 마들렌 두 장이 빠져서 여섯 장이 남아요." + SHOT + PRET + CLIP)

o = [sec("full")] + head(P3, "조건 셋이 모두 true인 메뉴만 남겨요")
ef = edm("full", "components/MenuList.tsx", "const shown", "});", top=196, w=1230, fs=21)
o.append(ef.html())
for k, (ln, col, lab) in enumerate(((1, DATA, "이름에 검색어"), (2, FN, "고른 분류"), (3, TEAL, "품절 빼기"))):
    o.append(ef.tint(k + 1, ln, 1, col, 0.26))
    o.append(tag(ef.end(ln) + 30, ef.cy(ln), lab, col, k + 1, 26))
o.append(ef.boxw(4, 4, "matchName && matchCategory && matchSold", ERRC))
o.append(tag(ef.left, ef.top + ef.h + 40, "세 질문에 모두 true일 때만 return이 true예요", INK, 4, 30, lead=False))
bf, html_ = swap(BX, 196, BW, "full0", "full_combo", 4, 560)
o.append(html_)
o.append(tag(BX, 196 + bf.h + 30, "커피 + 품절 빼기: 2개", SHOWN, 4, 28, lead=False))
o.append(why("조건마다 이름을 붙이면 return 한 줄이 문장처럼 읽혀서, 조건을 더하거나 뺄 때 한 줄만 고쳐요.", 4))
W("full", o, "세 조건을 한 callback에 모아요. 조건마다 true나 false를 담는 변수를 만들고, 마지막에 &&로 이어서 돌려줘요. 세 개가 모두 true인 메뉴만 남아요. 커피를 누르고 품절 빼기를 체크하면 아메리카노와 모카 두 장이 남아요. 조건을 하나 더 넣고 싶으면 변수 한 줄과 && 뒤에 이름 하나만 더하면 돼요. 중괄호를 쓴 callback은 반드시 return을 써야 해요. 오류 장에서 다시 봐요." + SHOT + PRET + CLIP)

o = [sec("truth")] + head(P3, "메뉴마다 세 질문에 답하고, 모두 true인 것만 남아요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:26px;font-weight:700;color:{GRAY}", "지금 조건"))
for k, (t_, x) in enumerate((('keyword ""', 240), ('category "커피"', 470), ("hideSold true", 770))):
    o.append(chip(x, 190, e(t_), FN, fs=24))
TR8 = [l.split() for l in NODE["truth"]["out"].strip().split("\n")]
TCX = [96, 430, 790, 1190, 1520]
TCW = [334, 360, 400, 330, 304]
heads_ = [("메뉴", INK), ("matchName", DATA), ("matchCategory", FN), ("matchSold", TEAL), ("return", INK)]
TY0 = 270
o.append(f'<div style="position:absolute;left:96px;top:{TY0}px;width:1728px;height:58px;border-radius:12px;background:#ECEAE3"></div>')
for ci, (h_, col) in enumerate(heads_):
    o.append(p(f"position:absolute;left:{TCX[ci] + 20}px;top:{TY0 + 12}px;font-family:{MONO if ci else SANS};font-size:25px;font-weight:700;color:{col}", h_, fade(ci) if ci else ""))
for r, row in enumerate(TR8):
    yy = TY0 + 66 + r * 70
    nm, vals = row[0], row[1:]
    res = all(v == "true" for v in vals)
    o.append(f'<div style="position:absolute;left:96px;top:{yy}px;width:1728px;height:62px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:{TCX[0] + 20}px;top:{yy + 12}px;font-size:26px;font-weight:700;color:{INK}", nm))
    for ci, v in enumerate(vals + ["true" if res else "false"]):
        c_ = TEAL if v == "true" else RED
        o.append(p(f"position:absolute;left:{TCX[ci + 1] + 20}px;top:{yy + 12}px;width:96px;text-align:center;padding:1px 0;border-radius:999px;background:{c_};font-family:{MONO};font-size:22px;font-weight:700;color:#FFFFFF", v, fade(ci + 1)))
    if res:
        o.append(outline(4, 90, yy - 6, 1740, 74, SHOWN, 4, 14))
lat = next(k for k, row in enumerate(TR8) if row[0] == "라떼")
o.append(box(3, TCX[3] + 10, TY0 + 66 + lat * 70 + 5, 116, 52, ERRC, 4, 12))
o.append(tag(TCX[3] + 140, TY0 + 66 + lat * 70 + 31, "품절이라 false", ERRC, 3, 24))
o.append(tag(96, TY0 + 66 + 8 * 70 + 50, "세 칸이 모두 true인 아메리카노와 모카만 shown에 남아요", INK, 4, 30, lead=False))
W("truth", o, "커피와 품절 빼기를 고른 순간, filter가 메뉴마다 묻는 세 질문의 답을 표로 모았어요. 검색어가 비어 있어서 matchName은 모두 true예요. matchCategory는 커피 세 개만 true예요. matchSold는 품절인 라떼와 마들렌만 false예요. return은 셋을 &&로 이으니까 한 칸이라도 false면 false가 돼요. 그래서 아메리카노와 모카 두 개만 남아요. 앞 장의 화면에서 본 2개와 같아요. 표의 값은 같은 조건을 Node.js에서 메뉴마다 찍어 본 실제 출력이에요." + NODEV)

o = [sec("chain")] + head(P3, "한 번에 && 로 쓰든 filter를 이어 쓰든 결과가 같아요")
ea = edm("full", "components/MenuList.tsx", "const shown", "});", top=250, w=1230, fs=26)
eb = edm("chain", "components/MenuList.tsx", "const shown", "!m.soldOut);", top=ea.top + ea.h + 70, w=1230, fs=26)
o.append(sat_label(96, ea.top - 40, "한 번에 걸러요 (&&)", FN, size=26))
o.append(ea.html())
o.append(sat_label(96, eb.top - 40, "filter를 이어 써요", TEAL, size=26))
o.append(eb.html())
h3, t3 = term(1400, ea.top, 424, NODE["twoWays"]["out"].strip().split("\n"), 24)
o.append(t3)
o.append(p(f"position:absolute;left:1400px;top:{ea.top + h3 + 24}px;width:424px;font-size:28px;font-weight:700;line-height:1.45;color:{INK}", "두 방법의 결과가 같아요", fade(1)))
o.append(p(f"position:absolute;left:1400px;top:{ea.top + h3 + 80}px;width:424px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "한 번에 쓰면 callback이 하나, 이어 쓰면 줄마다 조건이 하나예요.", fade(2)))
W("chain", o, "같은 조건을 두 가지로 쓸 수 있어요. 왼쪽은 callback 하나에서 변수 세 개를 만들어 &&로 이어요. 오른쪽은 filter를 줄마다 하나씩 이어 써요. 앞의 filter가 돌려준 새 배열에 다음 filter를 부르는 것이라서 결과는 같아요. 아래 Node 출력도 두 방법의 결과가 같아요. 조건이 두세 개면 이어 쓰기가 읽기 쉽고, 조건끼리 변수를 주고받아야 하면 한 번에 쓰는 쪽이 편해요. 이 덱은 한 번에 쓰는 모양으로 이어 가요." + NODEV + PRET)

o = [sec("count")] + head(P3, "걸러 낸 개수와 없을 때 안내도 shown에서 얻어요")
en = edm("full", "components/MenuList.tsx", "{shown.length}개", n=2, top=196, w=1150, fs=26)
o.append(en.html())
o.append(en.boxw(1, 0, "shown.length", SHOWN))
o.append(tag(en.end(0) + 30, en.cy(0), "걸러 낸 개수", SHOWN, 1, 24))
i0 = en.find("=== 0")
o.append(en.boxw(2, i0, "shown.length === 0", FN))
o.append(tag(en.end(i0) + 30, en.cy(i0), "0개면 안내 글", FN, 2, 24))
bn, html_ = swap(BX, 196, BW, "full0", "full_none", 2, 560)
o.append(html_)
nt = txt_in("full_none", "p", "찾는")
o.append(box(3, *bn.rect(nt, 8), FN, 4, 12))
o.append(tag(BX, 196 + bn.h + 30, "쿠키쿠키를 쳤더니 0개", FN, 3, 28, lead=False))
o.append(tag(96, en.top + en.h + 40, "shown은 그냥 배열이라서 length로 바로 셀 수 있어요", INK, 3, 30, lead=False))
CN = [("처음 열었어요", "8개", GRAY), ("커피 + 품절 빼기", "2개", FN), ('"쿠키쿠키"를 쳤어요', "0개 · 찾는 메뉴가 없어요", ERRC)]
CNY = en.top + en.h + 120
rows_c = "".join(f'<div style="height:96px;display:flex;flex-direction:row;align-items:center;gap:30px;border-bottom:2px solid {LINE}">'
                 + p(f"width:420px;font-size:30px;font-weight:700;color:{INK}", e(a_)) + p(f"font-size:30px;font-weight:700;color:{c_}", e(b_)) + '</div>' for a_, b_, c_ in CN)
o.append(f'<div{STAGGER(4, 120)} style="position:absolute;left:96px;top:{CNY}px;width:1150px;display:flex;flex-direction:column;border-top:2px solid {LINE}">' + rows_c + '</div>')
W("count", o, "shown은 걸러 낸 결과를 담은 평범한 배열이에요. 그래서 shown.length로 몇 개인지 바로 알 수 있어요. 0개일 때는 찾는 메뉴가 없어요라는 안내를 보여 줘요. 아무 안내가 없으면 목록이 비었는지 안 불러졌는지 손님이 알 수 없어요. 쿠키쿠키처럼 없는 이름을 치면 0개가 되고 안내 글이 나와요. 숫자를 따로 state로 두지 않아도 돼요." + SHOT + PRET + CLIP)

# =====================================================================================================================
# Part 4
# =====================================================================================================================
P4 = "4. state가 아니라 계산"
o = [sec("shownstate")] + head(P4, "shown도 state에 담았더니 한 글자씩 늦어요")
e4 = edm("e_shownstate", "components/MenuList.tsx", "const [keyword", "}", n=None, top=196, w=1150, fs=26) if False else None
a4, b4 = seg("e_shownstate", "components/MenuList.tsx", "const [keyword", "setShown(menus") 
e4 = ed("e_shownstate", "components/MenuList.tsx", a=a4, b=b4 + 2, top=196, w=1150, fs=22)
o.append(e4.html())
j1 = e4.find("setKeyword(text)")
j2 = e4.find("setShown(")
o.append(e4.tint(1, j1, 1, DATA, 0.28))
o.append(tag(e4.end(j1) + 30, e4.cy(j1), "keyword를 바꾸고", DATA, 1, 24))
o.append(e4.tint(2, j2, 1, ERRC, 0.28))
o.append(tag(e4.end(j2) + 30, e4.cy(j2), "아직 옛 값이에요", ERRC, 2, 24))
bs4 = Browser(BX, 196, BW, "e_shownstate", h_css=700)
o.append(bs4.html())
inp = next(x["rect"] for x in dom("e_shownstate")["input"])
o.append(box(3, *bs4.rect(inp, 6), ERRC, 4, 12))
o.append(box(3, *bs4.rect(card_rect("e_shownstate", 0), 6), ERRC, 4, 18))
o.append(tag(BX, 196 + bs4.h + 30, "라를 쳤는데 8장이 그대로예요", ERRC, 3, 28, lead=False))
o.append(tag(96, e4.top + e4.h + 40, "9강에서 본 것처럼 set 바로 다음 줄의 값은 아직 옛 값이에요", INK, 3, 30, lead=False))
W("shownstate", o, "걸러 낸 결과를 state에 따로 담으면 한 글자씩 늦어요. 글자를 칠 때 setKeyword로 keyword를 바꾸고, 바로 다음 줄에서 keyword로 filter를 돌렸어요. 그런데 set을 불러도 이 줄의 keyword는 아직 옛 값이에요. 그래서 라를 쳤는데 빈 글자로 걸러서 여덟 장이 그대로 보여요. 한 글자를 더 치면 그제야 라로 걸러서 한 글자 늦게 따라와요. 화면은 라를 한 번에 넣고 찍었어요. 한글 자판으로 치면 ㄹ, 라처럼 나눠 들어가서 장수가 다를 수 있어요. state를 두 개로 나눠 맞추려 하지 말고, 있는 값으로 만들 수 있는 것은 그릴 때 계산해요." + SHOT + PRET + CLIP)

o = [sec("lag")] + head(P4, "화면은 늘 한 번 전의 검색어로 걸러져요")
LCX = [96, 380, 640, 900]
LCW = [284, 260, 260, 196]
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1000px;height:58px;border-radius:12px;background:#ECEAE3"></div>')
for ci, (h_, col) in enumerate((("한 일", INK), ("keyword", DATA), ("filter에 쓴 값", ERRC), ("카드", SHOWN))):
    o.append(p(f"position:absolute;left:{LCX[ci] + 18}px;top:212px;font-size:25px;font-weight:700;color:{col}", h_))
LROWS = [("처음 열었어요", '""', '""', "8장"), ("모를 쳤어요", '"모"', '""', "8장"), ("모를 지웠어요", '""', '"모"', "모카 1장")]
for r, row in enumerate(LROWS):
    yy = 266 + r * 84
    bad = r > 0
    o.append(f'<div{rise(r) if r else ""} style="position:absolute;left:96px;top:{yy}px;width:1000px;height:74px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:2px solid {ERRC if bad else LINE}">'
             + "".join(p(f"position:absolute;left:{LCX[ci] - 96 + 18}px;top:18px;font-family:{MONO if ci in (1, 2) else SANS};font-size:26px;font-weight:700;color:{(ERRC if (ci == 2 and bad) else (DATA if ci == 1 else INK))}", e(v)) for ci, v in enumerate(row)) + '</div>')
el = edm("e_shownstate", "components/MenuList.tsx", "function handleSearch", n=4, top=560, w=1000, fs=24)
o.append(el.html())
ik = el.find("setKeyword")
iS = el.find("setShown")
o.append(el.tint(1, ik, 1, DATA, 0.26))
o.append(el.tint(1, iS, 1, ERRC, 0.26))
o.append(el.boxw(3, iS, "keyword", ERRC))
o.append(tag(96, el.top + el.h + 40, "set 바로 다음 줄의 keyword는 아직 옛 값이에요", ERRC, 3, 28, lead=False))
b1 = Browser(1130, 200, 330, "lag_mo", h_css=600)
b2 = Browser(1500, 200, 330, "lag_back", h_css=600)
o.append(b1.html(b1.img(None, "")) if False else b1.html())
o.append(b2.html())
o.append(f'<div{fade(1)} style="position:absolute;left:1124px;top:194px;width:342px;height:{b1.h + 12}px;border-radius:18px;border:4px solid {ERRC};box-sizing:border-box"></div>')
o.append(f'<div{fade(2)} style="position:absolute;left:1494px;top:194px;width:342px;height:{b2.h + 12}px;border-radius:18px;border:4px solid {ERRC};box-sizing:border-box"></div>')
o.append(tag(1130, 200 + b1.h + 36, "모를 쳤는데 8장", ERRC, 1, 26, lead=False))
o.append(tag(1500, 200 + b2.h + 36, "다 지웠는데 모카만", ERRC, 2, 26, lead=False))
o.append(note(1130, 200 + b1.h + 90, 694, "keyword로 만들 수 있는 shown은 state에 담지 말고 그릴 때 계산해요.", INK, 28, fade(4)))
o.append(p(f"position:absolute;left:96px;top:{el.top + el.h + 92}px;width:1000px;font-size:25px;line-height:1.5;color:{SUB}", "자판으로 치면 \"ㅁ\"과 \"모\"가 차례로 들어가서 장수가 표와 달라요.<br>표대로 보려면 \"모\"를 복사해 붙여 넣어요.", fade(4)))
W("lag", o, "shown을 state로 두면 화면이 한 번씩 늦게 따라와요. 처음에는 keyword도 shown도 전체라서 여덟 장이에요. 모를 치면 keyword는 모가 되지만, 같은 함수 안의 다음 줄은 아직 옛 값인 빈 글자로 걸러서 여덟 장이 그대로예요. 그다음 모를 지우면 keyword는 빈 글자가 되는데, 이번에는 옛 값인 모로 걸러서 모카 한 장만 남아요. 검색칸은 비었는데 모카만 보이는 이상한 화면이에요. 오른쪽 두 화면은 모를 한 번에 넣고 지운 뒤 찍은 캡처예요. 한글 자판으로 치면 ㅁ과 모가 차례로 들어가서 장수가 달라져요. 그래도 늘 한 번 전의 값으로 걸러지는 것은 같아요." + SHOT + PRET)

o = [sec("derived")] + head(P4, "바뀌는 값만 state에 두고, 나머지는 그릴 때 계산해요")
SX = 96
for k, (nm, col) in enumerate((("keyword", DATA), ("category", DATA), ("hideSold", DATA))):
    o.append(nbox(SX, 280 + k * 150, 300, 110, nm, col, "state", 1, fs=34))
o.append(f'<svg{fade(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible">'
         + "".join(f'<path d="M{SX + 300},{335 + k * 150} L{SX + 480},{480}" stroke="{GRAY}" stroke-width="4" fill="none"/>' for k in range(3)) + '</svg>')
o.append(nbox(SX + 480, 400, 460, 160, "shown", SHOWN, "그릴 때마다 계산", 2, fs=40))
o.append(arrow(SX + 950, 480, SX + 1030, 480, GRAY, 3, 5, 18))
o.append(nbox(SX + 1040, 400, 300, 160, "shown.length", SHOWN, "개수도 계산", 3, fs=30))
TY2 = 690
rows2 = [("state에 둬요", "사용자가 바꾸는 값", "keyword, category, hideSold", DATA), ("계산해요", "그 값으로 만들 수 있는 값", "shown, shown.length, 개수 문장", SHOWN)]
for k, (a_, b_, c_, col) in enumerate(rows2):
    yy = TY2 + k * 110
    o.append(f'<div{fade(4)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:92px;display:flex;flex-direction:row;align-items:center;gap:36px;border-bottom:2px solid {LINE}">'
             + p(f"width:260px;font-size:34px;font-weight:900;color:{col}", a_) + p(f"width:520px;font-size:30px;color:{INK}", b_) + p(f"flex:1;font-family:{MONO};font-size:28px;color:{col}", c_) + '</div>')
o.append(why("shown을 state로 따로 두면 keyword와 어긋날 때를 맞춰야 해요. 계산하면 어긋날 수가 없어요.", 4))
W("derived", o, "state는 사용자가 바꾸는 값만 둬요. keyword, category, hideSold 세 개가 그래요. 걸러 낸 shown과 그 개수는 이 세 값으로 언제든 만들 수 있어서 state로 두지 않아요. 컴포넌트 함수는 값이 바뀔 때마다 다시 불리니까, 그때마다 shown을 새로 계산하면 늘 최신이에요. 계산해서 쓰면 두 값이 어긋나는 일이 없어요. 메뉴가 수백 개로 늘어도 filter 한 번이라 걱정하지 않아도 돼요." + PRET)

o = [sec("compare")] + head(P4, "filter는 pandas의 조건 고르기, SQL의 WHERE와 같은 일이에요")
CMP = [("조건 두 개", 'menus.filter((m) => m.price <= 5000 && !m.soldOut)', 'df[(df["price"] <= 5000) & (~df["soldOut"])]', "SELECT * FROM menus\nWHERE price <= 5000 AND NOT sold_out;"),
       ("이름에 글자", 'menus.filter((m) => m.name.includes("라"))', 'df[df["name"].str.contains("라")]', "SELECT * FROM menus\nWHERE name LIKE '%라%';")]
cx0 = [96, 700, 1250]
CW = [580, 520, 574]
heads = [("JavaScript", FN, "자바스크립트 5·6강, React 11강"), ("pandas", DATA, "데이터 분석 1강"), ("SQL", SHOWN, "SQL 1강")]
for k, (nm, col, ch) in enumerate(heads):
    o.append(p(f"position:absolute;left:{cx0[k]}px;top:190px;white-space:nowrap;font-size:32px;font-weight:900;color:{col}", f"{nm}  <span style='font-size:22px;font-weight:700;color:{GRAY}'>{ch}</span>", fade(1)))
for r, row in enumerate(CMP):
    yy = 310 + r * 290
    o.append(p(f"position:absolute;left:96px;top:{yy - 24}px;font-size:26px;font-weight:700;color:{GRAY}", row[0], fade(r + 1)))
    for k in range(3):
        w_ = [580, 520, 574][k]
        o.append(f'<div{fade(r + 1)} style="position:absolute;left:{cx0[k]}px;top:{yy + 30}px;width:{w_}px;height:200px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {heads[k][1]};padding:22px 24px;overflow:hidden">'
                 + p(f"font-family:{MONO};font-size:{[24, 24, 24][k]}px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere;color:{INK}", e(row[k + 1])) + '</div>')
o.append(tag(96, 900, "도구는 달라도 조건에 true인 줄만 남긴다는 생각은 같아요", INK, 3, 30, lead=False))
W("compare", o, "도구는 달라도 하는 일이 같아요. 자바스크립트의 filter는 칸마다 조건을 물어서 true인 칸만 남겨요. pandas에서 df에 조건을 넣어 고르는 것도 같고, SQL의 WHERE도 같아요. 조건 두 개를 이을 때 자바스크립트는 &&, pandas는 괄호를 씌운 &, SQL은 AND를 써요. 이름에 글자가 들어 있는지 볼 때는 includes, str.contains, LIKE를 써요. 코드는 각 강의에서 배운 모양을 나란히 적은 것이고, 이 장에서는 실행하지 않았어요.")

# =====================================================================================================================
# Part 5
# =====================================================================================================================
P5 = "5. 오류와 함정"
o = [sec("ereturn")] + head(P5, "중괄호를 열고 return을 빼면 아무것도 안 남아요", ERRC)
en2 = jsed(NODE["noreturn"]["code"], 96, 196, 1180, fs=26, a=7)
o.append(en2.html())
ia = en2.find("const a")
ib = en2.find("const b")
o.append(en2.tint(1, ia, 1, ERRC, 0.28))
o.append(en2.tint(2, ib, 1, SHOWN, 0.28))
h5, t5 = term(96, en2.top + en2.h + 24, 1180, NODE["noreturn"]["out"].strip().split("\n"), 28)
o.append(t5)
yb = en2.top + en2.h + 24 + h5 + 40
o.append(tag(96, yb, "a: return이 없어서 0개", ERRC, 1, 30, lead=False))
o.append(tag(96, yb + 60, "b: return이 있어서 3개", SHOWN, 2, 30, lead=False))
o.append(tag(96, yb + 120, "오류 메시지도, VS Code의 빨간 줄도 없어요", INK, 3, 30, lead=False))
bre = Browser(BX, 196, BW, "e_return", h_css=330, tid="re-b")
o.append(bre.html())
o.append(shake(3, "re-b"))
o.append(tag(BX, 196 + bre.h + 20, "카드가 하나도 안 나와요", ERRC, 3, 26, lead=False, w=BW))
o.append(why("화살표 함수는 중괄호를 열면 return을 직접 써야 해요. 한 줄로 쓰면 return이 저절로 붙어요.", 3))
W("ereturn", o, "중괄호를 열고 return을 빼면 filter는 모든 칸을 false로 봐요. a는 중괄호 안에 조건만 적고 return이 없어서 undefined가 돌아와요. undefined는 false처럼 읽혀서 0개가 남아요. b는 return을 썼더니 세 개가 남아요. 오류 메시지가 없어서 화면은 그냥 비어 있어요. 고치는 방법은 두 가지예요. return을 쓰거나, 중괄호를 빼고 한 줄로 써요. 8강의 map에서 본 것과 같은 함정이에요." + NODEV + SHOT + PRET)

o = [sec("emap")] + head(P5, "filter 결과를 만들고 menus를 그리면 걸러지지 않아요", ERRC)
e5 = edm("e_mapmenus", "components/MenuList.tsx", "const shown", n=1, top=196, w=1150, fs=28)
o.append(e5.html())
o.append(e5.tint(1, 0, 1, SHOWN, 0.26))

e5b = edm("e_mapmenus", "components/MenuList.tsx", "{shown.length}개", n=1, top=e5.top + e5.h + 24, w=1150, fs=28)
o.append(e5b.html())
e5c = edm("e_mapmenus", "components/MenuList.tsx", "menus.map", n=3, top=e5b.top + e5b.h + 24, w=1150, fs=28)
o.append(e5c.html())
o.append(e5c.boxw(2, 0, "menus.map", ERRC))
o.append(tag(96, e5c.top + e5c.h + 30, "초록: shown으로 잘 걸러요. 빨강: 그런데 그릴 때는 원본 menus예요", INK, 2, 28, lead=False, w=1180))
be = Browser(BX, 196, BW, "e_mapmenus", h_css=700)
o.append(be.html())
o.append(box(3, *be.rect(txt_in("e_mapmenus", "p", "1개"), 8), SHOWN, 4, 12))
o.append(tag(BX, 196 + be.h + 30, "1개라는데 카드는 8장이에요", ERRC, 3, 28, lead=False))
W("emap", o, "shown을 만들어 놓고 menus를 그리면 걸러도 화면이 안 바뀌어요. 개수는 shown.length를 쓰니까 라를 치면 1개라고 나와요. 그런데 카드는 menus.map으로 그려서 여덟 장이 그대로예요. 숫자와 카드가 맞지 않으면 어디서 menus를 쓰고 있는지 찾아봐요. 걸러서 쓰는 곳은 모두 shown이어야 해요. menus.map을 shown.map으로 바꿀 때 카드에 넘기는 id와 onAdd는 10강 그대로 둬요. 이름이 비슷한 변수를 만들었다면 쓸 일 없는 변수는 지워요." + SHOT + PRET + CLIP)

o = [sec("eover")] + head(P5, "원본을 걸러서 덮어쓰면 지워도 메뉴가 안 돌아와요", ERRC)
e6 = ed("e_overwrite", "components/MenuList.tsx", a=4, b=8, top=196, w=1000, fs=24)
o.append(e6.html())
i6 = e6.find("useState(menus)")
o.append(e6.tint(1, i6, 1, DATA, 0.28))

e6b = edm("e_overwrite", "components/MenuList.tsx", "onChange", n=3, top=e6.top + e6.h + 24, w=1000, fs=24)
o.append(e6b.html())
o.append(e6b.boxw(2, 1, "setList(list.filter(", ERRC))
o.append(tag(96, e6b.top + e6b.h + 36, "list를 걸러 낸 목록으로 덮어써서 빠진 메뉴는 어디에도 없어요", INK, 3, 26, lead=False, w=1000))
b1 = Browser(1130, 196, 330, "e_overwrite0", h_css=330)
b2 = Browser(1500, 196, 330, "e_overwrite", h_css=330)
o.append(b1.html())
o.append(b2.html())
o.append(tag(1130, 196 + b1.h + 20, "라떼를 쳤어요", GRAY, 2, 26, lead=False))
o.append(tag(1500, 196 + b2.h + 20, "다 지웠는데 라떼뿐", ERRC, 3, 26, lead=False))
o.append(arrow(1466, 196 + b1.h / 2, 1494, 196 + b1.h / 2, GRAY, 3, 4, 14))
W("eover", o, "걸러 낸 결과를 원본 state에 덮어쓰면 되돌릴 수 없어요. list의 처음 값은 menus 전체예요. 그런데 글자를 칠 때마다 list.filter 결과를 setList로 list에 덮어써요. 라떼를 치면 list가 라떼 하나로 줄어요. 글자를 다 지워도 지금 list에는 라떼 하나뿐이라서 메뉴가 안 돌아와요. 원본 menus는 그대로 두고, 검색어 state만 바꾸고, 걸러 낸 결과는 shown으로 따로 만들어요. 이 구조를 지키면 이 오류는 생기지 않아요." + SHOT + PRET + CLIP)

o = [sec("etrim")] + head(P5, "검색어 끝의 공백이 메뉴를 가려요", ERRC)
e7 = edm("e_trim", "components/MenuList.tsx", "const matchName", n=1, top=196, w=1000, fs=24)
o.append(e7.html())
o.append(e7.boxw(1, 0, "keyword", ERRC))
e7b = edm("full", "components/MenuList.tsx", "const matchName", n=1, top=e7.top + e7.h + 24, w=1000, fs=24)
o.append(e7b.html())
o.append(e7b.boxw(2, 0, "keyword.trim()", SHOWN))
o.append(tag(96, e7b.top + e7b.h + 40, "trim이 없으면 공백도 글자로 찾아요", ERRC, 1, 28, lead=False))
o.append(tag(96, e7b.top + e7b.h + 90, "trim을 쓰면 앞뒤 공백을 지워서 찾아요", SHOWN, 2, 28, lead=False))
bt1 = Browser(1130, 196, 330, "e_trim", h_css=330)
bt2 = Browser(1500, 196, 330, "full_space", h_css=330)
o.append(bt1.html())
o.append(bt2.html())
o.append(tag(1130, 196 + bt1.h + 20, "trim 없이: 0개", ERRC, 1, 26, lead=False))
o.append(tag(1500, 196 + bt2.h + 20, "trim 있이: 1개", SHOWN, 2, 26, lead=False))
o.append(tag(96, e7b.top + e7b.h + 140, '"라떼 "(공백 포함)는 이름 "라떼"에 없어서 includes가 false예요', INK, 3, 26, lead=False, w=1000))
W("etrim", o, "검색어 끝에 공백이 붙으면 includes가 못 찾아요. 라떼 다음에 스페이스를 하나 눌렀더니 카드가 하나도 안 나와요. includes는 공백도 글자로 보고 라떼 공백을 이름에서 찾기 때문이에요. 검색어에 trim을 붙이면 앞뒤 공백이 지워져서 라떼가 나와요. 손님은 글자 뒤에 공백을 자주 남겨요. 검색칸에는 trim을 습관으로 붙여요." + SHOT + PRET + CLIP)

# =====================================================================================================================
# Part 6
# =====================================================================================================================
P6 = "6. 실제 상황"
o = [sec("board")] + head(P6, "가격 조건과 지우기 버튼을 더해 메뉴판을 완성해요")
eb1 = edm("board", "components/MenuList.tsx", "const shown", "});", top=196, w=1150, fs=26)
o.append(eb1.html())
im = eb1.find("matchPrice =")
o.append(eb1.tint(1, im, 1, FN, 0.30))
o.append(tag(eb1.end(im) + 30, eb1.cy(im), "가격 조건 한 줄", FN, 1, 24))
o.append(eb1.boxw(2, eb1.find("return"), "matchPrice", FN))
eb2 = edm("board", "components/MenuList.tsx", "function reset", "}", top=eb1.top + eb1.h + 24, w=1150, fs=26)
eb2 = ed("board", "components/MenuList.tsx", a=seg("board", "components/MenuList.tsx", "function reset")[0], b=seg("board", "components/MenuList.tsx", "function reset")[0] + 6, top=eb1.top + eb1.h + 24, w=1150, fs=26)
o.append(eb2.html())
o.append(eb2.tint(3, 1, 4, DATA, 0.26))
o.append(tag(eb2.end(2) + 30, eb2.cy(2), "state 네 개를 처음으로", DATA, 3, 24))
bb, html_ = swap(BX, 196, BW, "board0", "board_set", 4, 700)
o.append(html_)
o.append(tag(BX, 196 + bb.h + 30, "디저트 + 5000원 이하: 2개", SHOWN, 4, 28, lead=False))
W("board", o, "조건이 하나 더 늘어도 구조는 그대로예요. maxPrice state를 만들고, 이름과 분류, 품절 조건 옆에 가격이 maxPrice 이하인지 묻는 변수 한 줄을 더해요. return의 &&에 이름 하나만 더하면 끝이에요. 지우기 버튼은 reset 함수에서 state 네 개를 처음 값으로 되돌려요. 디저트와 5000원 이하를 고르면 마들렌과 쿠키 두 장이 남아요. 마들렌은 품절이지만 품절 빼기를 체크하지 않아서 보여요." + SHOT + PRET + CLIP)

o = [sec("board2")] + head(P6, "조건 지우기를 누르면 처음 메뉴판으로 돌아와요")
shots3 = [("board0", "처음 · 8개", GRAY), ("board_set", "디저트 + 5000원 이하 · 2개", FN), ("board_reset", "조건 지우기 · 8개", SHOWN)]
bws = []
for k, (sn, lab, col) in enumerate(shots3):
    bx = 96 + k * 470
    bb_ = Browser(bx, 196, 440, sn, h_css=700)
    bws.append(bb_)
    o.append(bb_.html().replace('<div style="position', '<div style="position', 1) if False else bb_.html())
    o.append(tag(bx, 196 + bb_.h + 20, lab, col, None, 24, lead=False, w=440))
    if k < 2:
        o.append(arrow(bx + 444, 196 + bb_.h / 2, bx + 466, 196 + bb_.h / 2, GRAY, 3, 4, 14))
btn_ = dom("board_set")["button"]
# the clear button in the third picture
clr = next(x["rect"] for x in dom("board_set")["button"] if x["text"].startswith("조건"))
o.append(box(1, *bws[1].rect(clr, 6), FN, 4, 12))
RXX = 96 + 3 * 470 + 10
o.append(sat_label(RXX, 200, "고칠 곳은 한 곳", GRAY))
o.append(note(RXX, 250, 1824 - RXX, "원본 menus는 8개 그대로예요. 조건만 바꿔서 shown을 다시 걸러요.", INK, 28))
W("board2", o, "세 번 눌러 본 화면이에요. 처음에는 여덟 장이에요. 디저트와 5000원 이하를 고르면 두 장이 남아요. 조건 지우기를 누르면 여덟 장으로 돌아와요. 걸러 내는 동안 원본 menus는 한 번도 고치지 않았기 때문에 돌아올 수 있어요. 5파트에서 본 덮어쓰기 오류와 비교해 보세요. 같은 화면이라도 원본을 지키면 되돌릴 수 있어요." + SHOT)

o = [sec("picks")] + head(P6, "오늘의 추천도 같은 menus에서 따로 걸러요")
ep_ = edm("picks", "components/MenuList.tsx", "const shown", "</p>", top=196, w=1150, fs=22, clip=True)
o.append(ep_.html())
ipk = ep_.find("const picks")
o.append(ep_.tint(1, 0, ipk, DATA, 0.16))
o.append(ep_.tint(1, ipk, 1, FN, 0.32))
o.append(tag(96, ep_.top + ep_.h + 40, "picks는 품절이 아니고 4500원 이하인 메뉴, shown과 다른 조건이에요", FN, 1, 28, lead=False))
iu = ep_.find("picks.map")
xw, yw, ww, hw = ep_.word(iu, "picks.map((m) => m.name).join(\", \")")
o.append(box(2, xw - 10, yw + 3, ww + 14, hw - 6, SHOWN, 4, 8))
o.append(tag(96, ep_.top + ep_.h + 96, '화면에는 자바스크립트 5강의 map과 join으로 이름만 이어 적어요', SHOWN, 2, 28, lead=False))
bp, html_ = swap(BX, 196, BW, "picks0", "picks_tea", 3, 560)
o.append(html_)
btp = btn_rect("picks0", 2)
cx, cy = bp.pt(btp[0] + btp[2] / 2, btp[1] + btp[3] / 2)
o.append(cursor(3, cx, cy))
o.append(cursor_off(4))
o.append(box(4, *bp.rect(txt_in("picks_tea", "p", "오늘의"), 6), SHOWN, 4, 12))
o.append(tag(BX, 196 + bp.h + 30, "차를 눌러도 추천은 그대로예요", SHOWN, 4, 28, lead=False))
o.append(tag(96, ep_.top + ep_.h + 152, "원본이 그대로라서 걸러 낸 목록을 몇 개든 만들 수 있어요", INK, 4, 30, lead=False))
W("picks", o, "같은 menus에서 다른 조건으로 한 번 더 걸러도 돼요. 오늘의 추천은 품절이 아니고 4500원 이하인 메뉴예요. picks는 menus.filter로 따로 만들어서 아메리카노와 쿠키가 담겨요. 화면에는 map으로 이름만 뽑고 join으로 쉼표를 넣어 한 줄로 적어요. 차를 누르면 shown은 차 두 장으로 바뀌지만 picks는 분류 조건을 쓰지 않아서 그대로예요. filter가 원본을 고치지 않기 때문에, 걸러 낸 목록을 여러 개 만들어도 서로 섞이지 않아요." + SHOT + PRET + CLIP)

# =====================================================================================================================
# wrap
# =====================================================================================================================
o = [sec("trouble")] + head("정리", "이렇게 보이면 이렇게 살펴봐요")
TR = [("카드가 하나도 안 나와요", "filter callback에 중괄호만 있고 return이 없어요", "return을 쓰거나 한 줄로 써요"),
      ("걸러도 화면이 그대로예요", "shown이 아니라 menus를 map으로 그려요", "그리는 곳을 shown으로 바꿔요"),
      ("지워도 메뉴가 안 돌아와요", "걸러 낸 결과를 원본 state에 덮어썼어요", "원본은 두고 조건 state만 바꿔요"),
      ("한 글자 늦게 걸러져요", "shown을 state에 담고 set 바로 다음 줄에서 써요", "shown은 그릴 때 계산해요"),
      ("글자 뒤에 공백이 붙으면 0개예요", "includes가 공백도 글자로 찾아요", "keyword.trim()을 써요")]
for k, (a_, b_, c_) in enumerate(TR):
    yy = 210 + k * 145
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:120px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:30px;padding:0 32px">'
             + p(f"width:500px;font-size:30px;font-weight:700;color:{ERRC}", a_) + p(f"flex:1;font-size:27px;line-height:1.4;color:{INK}", b_) + p(f"width:470px;font-size:27px;font-weight:700;color:{SHOWN}", c_) + '</div>')
W("trouble", o, "막혔을 때 살펴볼 곳을 모았어요. 증상이 같아도 원인이 달라서, 이 표의 가운데 칸을 먼저 읽어요. 카드가 안 나오면 return부터 봐요. 걸러도 그대로면 map에 무엇을 넘겼는지 봐요. 지워도 안 돌아오면 원본을 덮어쓴 곳을 찾아요. 한 글자씩 늦으면 shown을 state로 두고 있는지 봐요. 마지막으로 공백이 문제면 trim을 붙여요.")

o = [sec("recap")] + head("정리", "한 장 요약")
RC_ = [("원본", "const menus = [...]", "하나만 두고 고치지 않아요"),
       ("조건", 'const [category, setCategory] = useState("전체");', "바뀌는 값만 state"),
       ("걸러 내기", "const shown = menus.filter((m) => 조건);", "그릴 때마다 계산"),
       ("조건 여러 개", "return matchName && matchCategory && matchSold;", "모두 true일 때만 남아요"),
       ("그리기", "{shown.map((m) => <MenuCard key={m.id} ... />)}", "shown을 그려요"),
       ("개수와 안내", "{shown.length}개 · {shown.length === 0 && ...}", "shown에서 바로 얻어요")]
for k, (a_, b_, c_) in enumerate(RC_):
    yy = 200 + k * 118
    o.append(f'<div{rise(1)}{DELAY(k * 60)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:240px;font-size:28px;font-weight:700;color:{SUB}", a_) + p(f"flex:1;font-family:{MONO};font-size:25px;white-space:pre;color:{INK}", light(b_)) + p(f"width:460px;font-size:26px;color:{SHOWN};font-weight:700", c_) + '</div>')
o.append(p(f"position:absolute;left:96px;top:930px;font-size:28px;color:{SUB}", "메뉴를 menu.ts가 아니라 서버에서 받아 오는 일은 13강에서 해요.", fade(2)))
W("recap", o, "오늘 쓴 줄을 한 장에 모았어요. 원본 menus는 하나만 두고 고치지 않아요. 바뀌는 값인 검색어, 분류, 품절 빼기는 state로 둬요. 그 값으로 filter를 돌려 shown을 그릴 때마다 만들어요. 조건이 여럿이면 true를 담는 변수를 만들어 &&로 이어요. 그리기와 개수, 없을 때 안내도 모두 shown을 써요. 메뉴를 서버에서 받아 오는 일은 13강에서 해요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", FN, "왜 필요한가", "why", "rerender"), ("Search", DATA, "filter 하나씩", "table", "search"),
         ("Wrench", CARDC, "조건 넓히기", "cat", "count"), ("Key", SHOWN, "state가 아니라 계산", "shownstate", "compare"),
         ("Warning", ERRC, "오류와 함정", "ereturn", "etrim"), ("Star", TEAL, "실제 상황", "board", "picks")]
SECTIONS["p2"] = {"description": "filter 하나씩", "start": "table"}
SECTIONS["p3"] = {"description": "조건 넓히기", "start": "cat"}
SECTIONS["p4"] = {"description": "state가 아니라 계산", "start": "shownstate"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "ereturn"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "board"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "smallest", "rerender", "table", "prices", "includes", "search", "cat", "hide", "full", "truth", "chain", "count",
        "shownstate", "lag", "derived", "compare", "ereturn", "emap", "eover", "etrim", "board", "board2", "picks", "trouble", "recap"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("recap", 0)}쪽은 막힐 때와 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 복사한 목록이 어긋나는 장면과 조건마다 목록이 늘어나는 장면에서 시작해요. 원본 하나와 조건으로 걸러 그리는 큰 그림을 보고, 버튼을 누르면 함수가 다시 불리는 순서를 Console로 확인해요. 2파트는 filter가 true와 false로 고르는 방법과 새 배열을 돌려주는 성질, includes와 trim을 실제 출력으로 봐요. 3파트는 분류 버튼, 품절 빼기, 조건 셋을 모으는 방법을 메뉴마다 표로 따라가요. 4파트는 걸러 낸 결과를 state에 담으면 화면이 한 칸씩 밀리는 까닭이에요. 5파트는 자주 나는 오류 네 가지, 6파트는 가격 조건과 지우기 버튼, 오늘의 추천을 더한 메뉴판이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-09T05:00:00Z"}, "lists": "js", "title": "목록 필터링 (filter)", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
