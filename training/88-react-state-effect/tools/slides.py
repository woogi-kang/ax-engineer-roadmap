# Slides of the state and effect deck (88), cover to part 3. Run through gen.py, which defines the helpers.

BW = 534            # browser width on the right
BX = 1920 - 96 - BW


def qty_span(state, shot, k=0):
    """Rect of the k-th '…잔' span on the page."""
    sp = [s for s in dom(state, shot)["span"] if s["text"].endswith("잔")]
    return sp[k]["rect"]


def btn(state, shot, text, k=0):
    b = [x for x in dom(state, shot)["button"] if x["text"] == text]
    return b[k]["rect"]


def code_chip(x, y, html_code, fs=30, attrs="", tid=None, w=None):
    idt = f' id="{tid}"' if tid else ""
    ws = f"width:{w}px;box-sizing:border-box;" if w else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;{ws}padding:16px 26px;border-radius:14px;background:{ED_BG};'
            f'font-family:{MONO};font-size:{fs}px;line-height:1.5;color:{SY["punc"]};white-space:pre">{html_code}</div>')


def col(text, color, bold=True):
    return f'<span style="color:{color};{"font-weight:700;" if bold else ""}">{e(text)}</span>'


def node_box(x, y, w, h, title, sub, color, attrs="", fs=28, mono=False):
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;'
            f'border:3px solid {color};display:flex;flex-direction:column;justify-content:center;padding:0 24px;gap:6px">'
            + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};line-height:1.3;white-space:nowrap", title)
            + (p(f"font-size:22px;color:{SUB};line-height:1.35;word-break:keep-all", sub) if sub else "") + '</div>')


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 9강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">useState와<br>useEffect</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">눌러서 바뀌는 값을 기억하고<br>그린 다음에 할 일을 맡겨요</p>']
CX, CY = 1180, 250
cov.append(f'<div{rise(2)} style="position:absolute;left:{CX}px;top:{CY}px;width:580px;height:300px;box-sizing:border-box;border-radius:22px;background:#FFFBF0;border:3px solid #E9D3A6;padding:36px 40px">'
           + p("font-size:40px;font-weight:700;color:#78350F", "아메리카노")
           + p("margin-top:8px;font-size:28px;color:#B45309", "4500원")
           + '<div style="margin-top:34px;display:flex;flex-direction:row;align-items:center;gap:30px">'
           + p("width:72px;height:60px;border-radius:12px;background:#B45309;color:#FFFFFF;font-size:36px;font-weight:700;text-align:center;line-height:60px", "−")
           + f'<p id="cov-n" data-start="0잔" style="width:110px;font-size:40px;font-weight:700;color:#78350F;text-align:center">2잔</p>'
           + p("width:72px;height:60px;border-radius:12px;background:#B45309;color:#FFFFFF;font-size:36px;font-weight:700;text-align:center;line-height:60px", "+", ' id="cov-plus"')
           + '</div></div>')
cov.append(text(3, "cov-n", "1잔"))
cov.append(text(4, "cov-n", "2잔"))
cov.append(code_chip(CX, CY + 340, col("const ", SY["kw"], False) + "[" + col("qty", "#7FB2FF") + ", " + col("setQty", "#F2B25C") + "] = " + col("useState", SY["fn"], False) + "(" + col("0", "#5FD3C8") + ");", 27, rise(2)))
cov.append(code_chip(CX, CY + 450, col("useEffect", SY["fn"], False) + "(() =&gt; { " + col("…", "#7EE0A1") + " }, " + col("[qty]", "#F28DC0") + ");", 27, rise(2)))
W("cover", cov, "오늘은 버튼을 누르면 바뀌는 화면을 만들어요. 8강에서 메뉴 배열을 map으로 그려 카드 네 장을 만들었어요. 오늘은 카드마다 + 버튼을 달아 몇 잔인지 세어 봐요. 그냥 변수로는 화면이 안 바뀌어서 useState를 써요. 그리고 화면을 그린 다음에 할 일, 예를 들어 탭 제목 바꾸기나 타이머는 useEffect에 맡겨요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why state
# =====================================================================================================================
P1 = "1. 왜 state가 필요할까요"
o = [sec("why")] + head(P1, "변수를 올렸는데 카드는 0잔 그대로예요")
ev = edf("var", fs=19, w=1120, top=190)
o.append(ev.html())
i_let = ev.find("let qty = 0")
i_add = ev.find("qty = qty + 1")
o.append(ev.tint(1, i_let, 1, VAL, 0.24))
o.append(ev.under(1, i_add, "qty = qty + 1", VAL, 5))
o.append(tag(ev.end(i_let) + 30, ev.cy(i_let), "그냥 변수", VAL, 1, 26))
bv = Browser(BX, 190, BW, "var3", h_css=300)
o.append(bv.html())
o.append(cursor(1, *[c + d / 2 for c, d in zip(bv.pt(*btn("var", "var3", "+")[:2]), (btn("var", "var3", "+")[2] * bv.s, btn("var", "var3", "+")[3] * bv.s))]))
o.append(cursor_off(2))
cv = logs("var", "var3")
o.append(console(BX, 190 + bv.h + 30, BW, cv, 21, rise(2)))
o.append(sat_label(BX, 190 + bv.h + 30 + 48 + len(cv) * 52 + 14, "+를 세 번 누른 뒤의 Console", GRAY, rise(2)))
o.append(box(3, *bv.rect(qty_span("var", "var3"), 4), RED, 4, 8))
o.append(tag(BX, 960, "Console은 1, 2, 3인데 화면은 0잔", RED, 3, 30, lead=False))
W("why", o, "변수 값을 바꿔도 화면은 그대로예요. 8강에서 만든 카드의 담기 버튼 자리에 + 버튼을 달았어요. 품절 안내를 고르는 삼항은 잠깐 빼 두고 6파트에서 다시 합쳐요. 그리고 몇 잔인지 담을 변수 qty를 let으로 만들었어요. 버튼을 누르면 qty에 1을 더하고 Console에 찍어요. 세 번 눌렀어요. Console에는 1, 2, 3이 찍혀서 값은 잘 올라가요. 그런데 카드에는 여전히 0잔이에요. 자바스크립트 8강, 9강에서는 textContent를 직접 바꿔서 화면을 고쳤어요. React에서는 화면을 React가 그려요. 그래서 값이 바뀌었다는 걸 React에게 알려야 해요." + SHOT + PRET + CONS, ("p1", "왜 state가 필요할까요"))

# big picture
o = [sec("big")] + head(P1, "React는 컴포넌트 함수를 다시 불러서 화면을 새로 그려요")
LY1, LY2 = 300, 640
o.append(p(f"position:absolute;left:96px;top:{LY1 - 60}px;font-size:30px;font-weight:700;color:{GRAY}", "그냥 변수", fade(1)))
o.append(p(f"position:absolute;left:96px;top:{LY2 - 60}px;font-size:30px;font-weight:700;color:{RC}", "state", fade(3)))
X0, NW, GAP = 96, 380, 70
lane1 = [("+ 누름", "", INK), ("qty = 1", "값은 바뀌어요", VAL), ("아무도 안 알려요", "React는 몰라요", GRAY), ("화면 0잔", "그대로예요", RED)]
lane2 = [("+ 누름", "", INK), ("setQty(1)", "React에게 부탁해요", SET), ("MenuCard() 다시", "함수를 다시 불러요", RC), ("화면 1잔", "새 값으로 그려요", GR)]
for lane, y, od in ((lane1, LY1, 1), (lane2, LY2, 3)):
    for k, (t_, s_, c_) in enumerate(lane):
        x = X0 + k * (NW + GAP)
        o.append(node_box(x, y, NW, 150, e(t_), e(s_), c_, rise(od + (1 if k >= 2 else 0)) + DELAY(k * 90), 30, mono=t_[0].isascii() and "(" in t_ or "=" in t_))
        if k:
            o.append(arrow(x - GAP + 8, y + 75, x - 10, y + 75, GRAY if lane is lane1 else RC, od + (1 if k >= 2 else 0), 4, 16, dash=(lane is lane1 and k == 2)))
o.append(f'<svg{WIPE(5)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M{X0 + 3 * (NW + GAP) + NW / 2},{LY2 + 160} C{X0 + 3 * (NW + GAP) + NW / 2},{LY2 + 250} {X0 + NW / 2},{LY2 + 250} {X0 + NW / 2},{LY2 + 160}" fill="none" stroke="{RC}" stroke-width="4" stroke-dasharray="10 10"/></svg>')
o.append(tag(X0 + NW + 60, LY2 + 256, "또 누르면 다시 처음부터 돌아요", RC, 5, 26, lead=False))
o.append(tag(96, 960, "다시 그리려면 값을 그냥 바꾸지 말고 React에게 부탁해요", INK, 6, 30, lead=False))
W("big", o, "React가 화면을 그리는 방법은 컴포넌트 함수를 부르는 거예요. MenuCard 함수가 돌려준 JSX가 화면이 돼요. 그냥 변수를 바꾸면 값은 바뀌지만 React는 그걸 몰라서 함수를 다시 부르지 않아요. 화면은 처음 그린 그대로 남아요. 다시 부른다고 해도 함수 첫 줄의 let qty = 0이 다시 실행되니 또 0이에요. state를 쓰면 setQty로 React에게 값을 바꿔 달라고 부탁해요. React는 값을 기억해 두고 MenuCard를 다시 불러요. 이번에는 qty가 1이라서 화면에 1잔이 그려져요. 이렇게 함수를 다시 불러 화면을 새로 그리는 일을 렌더링, 우리말로 다시 그리기라고 불러요.")

# smallest useState
o = [sec("smallest")] + head(P1, "useState로 바꾸니 누를 때마다 숫자가 올라가요")
es = edf("state", a=0, fs=19, w=1120, top=190, folds=[(2, 8)] + [(k, j) for k, j in [(next(i for i, l in enumerate(L("state")) if l.strip().startswith("<h2")), next(i for i, l in enumerate(L("state")) if "</h2>" in l) + 1)]])
o.append(es.html())
i_imp = es.find("import { useState }")
i_st = es.find("useState(0)")
i_on = es.find("setQty(qty + 1)")
i_sp = es.find("{qty}잔")
o.append(es.tint(1, i_imp, 1, RC, 0.22))
o.append(tag(es.end(i_imp) + 30, es.cy(i_imp), "react에서 가져와요", RC, 1, 26))
o.append(es.tint(2, i_st, 1, VAL, 0.22))
o.append(tag(es.end(i_st) + 30, es.cy(i_st), "값을 기억하는 칸", VAL, 2, 26))
o.append(es.tint(3, i_on, 1, SET, 0.24))
o.append(tag(es.end(i_on) + 30, es.cy(i_on), "누르면 1 올려 달라고 부탁", SET, 3, 26))
bs = Browser(BX, 190, BW, "state3", h_css=300)
o.append(bs.html())
pb = btn("state", "state3", "+")
o.append(cursor(4, *[a_ + b_ / 2 for a_, b_ in zip(bs.pt(pb[0], pb[1]), (pb[2] * bs.s, pb[3] * bs.s))]))
o.append(cursor_off(5))
o.append(box(5, *bs.rect(qty_span("state", "state3"), 4), GR, 4, 8))
o.append(tag(BX, 190 + bs.h + 50, "+를 세 번 누르면 3잔", GR, 5, 30, lead=False))
o.append(why("let은 함수가 다시 불릴 때 0으로 돌아가요. useState는 값을 React가 맡아 둬서 다음에도 남아요", 6))
W("smallest", o, "useState를 쓰면 화면이 따라 바뀌어요. 맨 위에서 react 패키지의 useState를 가져와요. 함수 안 첫 줄에서 useState(0)을 부르면 처음 값이 0인 칸이 생기고, 지금 값 qty와 값을 바꾸는 함수 setQty를 돌려줘요. 버튼의 onClick에서 setQty(qty + 1)을 부르면 React가 값을 1로 바꾸고 MenuCard를 다시 불러요. 세 번 누르니 3잔이에요. 변수 대신 이렇게 React가 기억하는 값을 state, 우리말로 상태라고 불러요. onClick에 함수를 넘기는 모양은 10강에서 자세히 봐요. 3번에서 8번 줄의 타입과 14번 줄의 이름 묶음은 접어서 ⋯로 보여 줘요." + SHOT + PRET)

# hook
o = [sec("hook")] + head(P1, "use로 시작하는 React 함수를 hook이라고 불러요")
o.append(code_chip(96, 220, col("import ", SY["ctl"], False) + "{ " + col("useEffect", SY["fn"], False) + ", " + col("useState", SY["fn"], False) + " } " + col("from ", SY["ctl"], False) + col('"react"', SY["str"], False) + ";", 40, rise(1), w=1100))
o.append(tag(96 + 1100 + 30, 220 + 50, "오늘 배우는 hook 두 개", RC, 1, 28))
HK = [("useState", "값을 기억해요", "누르면 바뀌는 수량, 입력창 글자", VAL, 2),
      ("useEffect", "그린 다음에 할 일을 맡겨요", "탭 제목 바꾸기, 타이머", FX, 3)]
for k, (nm, a_, b_, c_, od) in enumerate(HK):
    y = 400 + k * 190
    o.append(node_box(96, y, 520, 150, nm, "", c_, rise(od), 40, mono=True))
    o.append(p(f"position:absolute;left:660px;top:{y + 28}px;font-size:34px;font-weight:700;color:{INK}", e(a_), rise(od)))
    o.append(p(f"position:absolute;left:660px;top:{y + 86}px;font-size:26px;color:{SUB}", e(b_), rise(od)))
o.append(f'<div{rise(4)} style="position:absolute;left:1270px;top:400px;width:554px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};padding:28px 32px">'
         + p(f"font-size:28px;font-weight:700;color:{RED}", "hook을 부르는 자리")
         + p(f"margin-top:16px;font-size:26px;line-height:1.55;color:{INK};word-break:keep-all", "컴포넌트 함수 맨 위, return 앞에 적어요.")
         + p(f"margin-top:10px;font-size:26px;line-height:1.55;color:{INK};word-break:keep-all", "if 안, for 안, 컴포넌트 밖에는 적지 않아요.") + '</div>')
o.append(tag(96, 960, "hook은 컴포넌트에 기억과 할 일을 붙여 주는 React의 도구예요", INK, 5, 30, lead=False))
W("hook", o, "useState처럼 use로 시작하는 React 함수를 hook이라고 불러요. 갈고리라는 뜻처럼 컴포넌트 함수에 React의 기능을 걸어 줘요. 오늘은 두 개를 배워요. useState는 값을 기억하고, useEffect는 화면을 그린 다음에 할 일을 맡아요. 둘 다 react 패키지에서 중괄호로 가져와요. hook은 컴포넌트 함수 안에서 return보다 위에 적어요. if나 for 안에 넣으면 그릴 때마다 hook을 부르는 순서가 달라져서 React가 어느 칸이 어느 값인지 헷갈려요. 그래서 늘 함수 맨 위에 두는 것이 약속이에요.")

# =====================================================================================================================
# Part 2: useState one by one
# =====================================================================================================================
P2 = "2. useState 하나씩"
o = [sec("read")] + head(P2, "useState는 [지금 값, 바꾸는 함수] 두 칸을 돌려줘요")
LX, LY = 180, 300
big = (col("const ", SY["kw"], False) + "[" + f'<span id="r-val" style="color:#7FB2FF;font-weight:700">qty</span>' + ", "
       + f'<span id="r-set" style="color:#F2B25C;font-weight:700">setQty</span>' + "] = " + col("useState", SY["fn"], False) + "("
       + f'<span id="r-init" style="color:#5FD3C8;font-weight:700">0</span>' + ");")
o.append(code_chip(LX, LY, big, 60, "", "r-code"))
cw = 0.6 * 60
xs_val = LX + 26 + cw * len("const [")
xs_set = LX + 26 + cw * len("const [qty, ")
xs_init = LX + 26 + cw * len("const [qty, setQty] = useState(")
yb = LY + 16 + 90 + 20
for x_, w_, c_, t1, t2, od, lx in ((xs_val, 3, VAL, "", "", 1, 180), (xs_set, 6, SET, "", "", 2, 696), (xs_init, 1, INIT, "", "", 3, 1260)):
    o.append(underline(od, x_, x_ + w_ * cw, yb - 14, c_, 6))
    o.append(f'<svg{fade(od)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{x_ + w_ * cw / 2:.0f},{yb} L{x_ + w_ * cw / 2:.0f},{yb + 34} L{lx + 50},{yb + 34} L{lx + 50},{yb + 74}" fill="none" stroke="{c_}" stroke-width="3"/></svg>')
for x_, w_, c_, t1, t2, od, lx in ((xs_val, 3, VAL, "지금 값", "화면에 보여 줄 때 읽어요", 1, 180), (xs_set, 6, SET, "바꾸는 함수", "부르면 값을 바꾸고 다시 그려요", 2, 696), (xs_init, 1, INIT, "처음 값", "맨 처음 그릴 때만 써요", 3, 1260)):
    o.append(p(f"position:absolute;left:{lx}px;top:{yb + 84}px;font-size:34px;font-weight:700;color:{c_}", t1, fade(od)))
    o.append(p(f"position:absolute;left:{lx}px;top:{yb + 138}px;width:480px;font-size:26px;line-height:1.4;color:{SUB};white-space:nowrap", t2, fade(od)))
# 71 and 83 links
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:700px;width:820px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};padding:24px 30px">'
         + p(f"font-size:24px;font-weight:700;color:{GRAY}", "자바스크립트 6강에서 본 배열 구조 분해")
         + p(f"margin-top:14px;font-family:{MONO};font-size:28px;color:{INK}", light('const [a, b] = ["라떼", "모카"];')) + '</div>')
o.append(f'<div{rise(5)} style="position:absolute;left:960px;top:700px;width:864px;height:170px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};padding:24px 30px">'
         + p(f"font-size:24px;font-weight:700;color:{GRAY}", "이름 짓는 약속")
         + p(f"margin-top:14px;font-size:28px;line-height:1.45;color:{INK}", "값이 <b style='color:" + VAL + "'>qty</b>면 함수는 <b style='color:" + SET + "'>setQty</b>. 처음 값이 0이라 TypeScript가 qty를 number로 알아요") + '</div>')
o.append(why("두 칸을 한 줄에 이름 붙여 받으려고 자바스크립트 6강의 배열 구조 분해를 써요", 6))
W("read", o, "useState를 부르는 줄을 하나씩 읽어 봐요. useState(0)의 0은 처음 값이에요. 맨 처음 그릴 때 한 번만 쓰여요. useState는 두 칸짜리 배열을 돌려줘요. 첫 칸은 지금 값이고, 둘째 칸은 값을 바꾸는 함수예요. 자바스크립트 6강에서 배운 배열 구조 분해로 두 칸에 qty와 setQty라는 이름을 붙여 받아요. 이름은 마음대로 지어도 되지만 값 이름 앞에 set을 붙이는 것이 약속이에요. 처음 값이 숫자 0이라서 TypeScript는 qty를 number로 알아서 타입을 따로 안 적어도 돼요. qty는 const라서 qty = 1처럼 직접 바꾸지 않고 늘 setQty로 바꿔요.")

# which card draws again
o = [sec("render")] + head(P2, "누른 카드의 함수만 다시 불려요")
er = edf("render", fs=24, w=980, top=190, b=next(k for k, l in enumerate(L("render")) if l.strip() == "return (") + 1)
o.append(er.html())
i_log = er.find("console.log")
o.append(er.tint(1, i_log, 1, RC, 0.24))
o.append(tag(er.left, er.top + er.h + 40, "함수가 불릴 때마다 한 줄 찍어요", RC, 1, 26, lead=False))
r0 = logs("render", "render0")
r1 = logs("render", "render1")
CXr, CWr = 1130, 694
o.append(sat_label(CXr, 190, "처음 열었을 때", GRAY, rise(2), 24))
o.append(console(CXr, 230, CWr, r0, 20, rise(2)))
y1 = 230 + 48 + len(r0) * 49 + 40
o.append(sat_label(CXr, y1, "아메리카노 카드의 +를 한 번 누른 뒤", GRAY, rise(3), 24))
o.append(console(CXr, y1 + 40, CWr, r1, 20, rise(3)))
o.append(box(3, CXr - 6, y1 + 40 + 48 - 4, CWr + 12, len(r1) * 49 + 8, GR, 4, 10))
brd = Browser(96, 590, 520, "render1", h_css=330)
o.append(f'<div{rise(3)}>' + brd.html() + '</div>')
o.append(box(3, *brd.rect(qty_span("render", "render1"), 4), GR, 4, 8))
o.append(tag(660, 700, "라떼, 모카, 녹차는 다시 불리지 않아요", GR, 4, 28, lead=False, w=420))
o.append(tag(660, 830, "같은 줄이 두 번씩 찍히는 까닭은 4파트에서 봐요", GRAY, 5, 24, lead=False, w=420))
W("render", o, "setQty를 부르면 어느 함수가 다시 불리는지 Console로 확인해 봐요. MenuCard 맨 위에 console.log를 넣어 함수가 불릴 때마다 메뉴 이름과 qty를 찍어요. 처음 열면 카드 네 장을 그리느라 네 메뉴가 모두 찍혀요. 아메리카노 카드의 +를 한 번 누르면 아메리카노 1만 찍혀요. qty는 그 카드의 state라서 그 카드의 함수만 다시 불렸어요. state를 가진 컴포넌트가 다시 불리면 그 안에서 그리는 자식도 따라 불려요. 여기서는 카드 안에 자식이 없어서 카드 하나로 끝났어요. 19쪽의 검색어는 MenuList의 state라서, 검색어가 바뀌면 MenuList와 그 안의 카드가 같이 불려요. 같은 줄이 두 번씩 찍히는 건 개발할 때만 React가 일부러 두 번 불러 보기 때문이에요. 4파트에서 자세히 봐요." + PRET + CONS)

# every card keeps its own
o = [sec("each")] + head(P2, "카드마다 자기 qty를 따로 가져요")
be = Browser(96, 190, 440, "state-each", h_css=880)
o.append(be.html())
sps = [s for s in dom("state", "state-each")["span"] if s["text"].endswith("잔")]
names = ["아메리카노", "라떼", "모카", "녹차"]
for k, s_ in enumerate(sps):
    x_, y_, w_, h_ = be.rect(s_["rect"], 6)
    o.append(box(1 + (k // 2), x_, y_, w_, h_, VAL, 4, 8))
    yy = y_ + h_ / 2
    o.append(f'<svg{fade(1 + k // 2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{x_ + w_ + 8:.0f},{yy:.0f} L{700:.0f},{yy:.0f}" stroke="{VAL}" stroke-width="2" stroke-dasharray="6 6"/><circle cx="{x_ + w_ + 8:.0f}" cy="{yy:.0f}" r="5" fill="{VAL}"/></svg>')
    o.append(p(f"position:absolute;left:720px;top:{yy - 34:.0f}px;padding:10px 22px;border-radius:12px;background:#FFFFFF;border:3px solid {VAL};font-family:{MONO};font-size:28px;font-weight:700;color:{VAL};white-space:nowrap",
               f"{names[k]} 카드의 qty = {s_['text'][:-1]}", fade(1 + k // 2)))
o.append(tag(1150, 650, "MenuCard를 네 번 그렸으니 qty 칸도 네 개예요", INK, 3, 30, lead=False, w=720))
W("each", o, "카드 네 장은 같은 MenuCard 함수로 그렸지만 qty는 따로따로예요. 아메리카노에서 +를 세 번, 모카에서 한 번 눌렀더니 아메리카노는 3잔, 모카는 1잔이고 라떼와 녹차는 0잔 그대로예요. React는 화면에 놓인 MenuCard 하나하나에 state 칸을 따로 만들어 줘요. 붕어빵 틀은 하나지만 붕어빵마다 속이 다른 것과 같아요. 그래서 카드 코드를 한 번만 적어도 카드마다 수량을 셀 수 있어요." + SHOT)

# stale read
o = [sec("stale")] + head(P2, "setQty 바로 다음 줄의 qty는 아직 옛값이에요")
et = edf("stale", fs=21, w=1060, top=190, a=next(k for k, l in enumerate(L("stale")) if "useState(0)" in l), b=next(k for k, l in enumerate(L("stale")) if "{qty}잔" in l) + 1, folds="h2")
o.append(et.html())
i1 = et.find("setQty(qty + 1)")
i2 = et.find("console.log")
o.append(et.lsp(1, i1, 1, SET))
o.append(et.lsp(2, i2, 1, RC))
o.append(lspot_off(3))
bt = Browser(BX, 190, BW, "stale", h_css=300)
o.append(bt.html())
o.append(box(3, *bt.rect(qty_span("stale", "stale"), 4), GR, 4, 8))
cs = logs("stale", "stale")
o.append(console(BX, 190 + bt.h + 30, BW, cs, 21, rise(3)))
o.append(sat_label(BX, 190 + bt.h + 30 + 48 + len(cs) * 52 + 14, "+를 세 번 누른 뒤", GRAY, rise(3)))
o.append(tag(96, 950, "화면은 3잔, Console은 0, 1, 2. 바뀐 값은 다음에 그릴 때 보여요", INK, 4, 30, lead=False))
W("stale", o, "setQty를 부른 바로 다음 줄에서 qty를 찍으면 옛값이 나와요. 버튼을 세 번 눌렀더니 화면은 3잔인데 Console에는 0, 1, 2가 찍혔어요. setQty는 지금 있는 qty 변수를 바꾸지 않아요. 다음에 그릴 때 쓸 값을 React에게 맡겨 둘 뿐이에요. 이번 클릭에서 qty는 끝까지 이번에 그릴 때 받은 값이에요. 새 값은 MenuCard가 다시 불릴 때 받는 qty에 들어 있어요." + SHOT + PRET + CONS)

# twice
o = [sec("twice")] + head(P2, "setQty(qty + 1)을 두 번 불러도 1만 올라가요")
ew = edf("twice", fs=21, w=1060, top=190, a=next(k for k, l in enumerate(L("twice")) if "useState(0)" in l), b=next(k for k, l in enumerate(L("twice")) if "{qty}잔" in l) + 1)
o.append(ew.html())
iw = [k for k, l in enumerate(ew.lines) if "setQty(qty + 1)" in l]
o.append(ew.tint(1, iw[0], 2, SET, 0.24))
o.append(tag(ew.end(iw[0]) + 30, ew.cy(iw[0]) + ew.fs * 0.75, "qty는 둘 다 0", SET, 2, 26))
bw = Browser(BX, 190, BW, "twice1", h_css=300)
o.append(bw.html())
o.append(box(3, *bw.rect(qty_span("twice", "twice1"), 4), RED, 4, 8))
o.append(tag(BX, 190 + bw.h + 50, "+2를 한 번 눌렀는데 1잔", RED, 3, 30, lead=False))
o.append(code_chip(96, 830, col("setQty", "#F2B25C") + "(" + col("0", "#7FB2FF") + " + 1);  " + col("// 1로", SY["com"], False) + "\n" + col("setQty", "#F2B25C") + "(" + col("0", "#7FB2FF") + " + 1);  " + col("// 또 1로", SY["com"], False), 26, rise(4)))
o.append(tag(720, 880, "이번에 그릴 때 받은 qty는 0이라서 두 번 다 1로 바꿔 달래요", INK, 4, 26, lead=False, w=1100))
W("twice", o, "한 번에 두 잔씩 올리려고 setQty(qty + 1)을 두 줄 적었어요. 눌러 보면 2잔이 아니라 1잔이에요. 앞 장에서 본 것처럼 이번 클릭 동안 qty는 0으로 그대로예요. 그래서 두 줄 모두 setQty(0 + 1), 곧 1로 바꿔 달라는 부탁이에요. 같은 부탁을 두 번 했으니 결과는 1이에요. 한 번 더 누르면 2잔이 돼요." + SHOT + PRET)

# prev
o = [sec("prev")] + head(P2, "setQty((prev) => prev + 1)은 앞의 결과에 이어서 더해요")
ep = edf("prev", fs=21, w=1060, top=190, a=next(k for k, l in enumerate(L("prev")) if "useState(0)" in l), b=next(k for k, l in enumerate(L("prev")) if "{qty}잔" in l) + 1)
o.append(ep.html())
ip = [k for k, l in enumerate(ep.lines) if "prev + 1" in l]
o.append(ep.tint(1, ip[0], 2, GR, 0.24))
bp = Browser(BX, 190, BW, "prev1", h_css=300)
o.append(bp.html())
o.append(box(3, *bp.rect(qty_span("prev", "prev1"), 4), GR, 4, 8))
o.append(tag(BX, 190 + bp.h + 50, "+2를 한 번 누르니 2잔", GR, 3, 30, lead=False))
# chain
CY_ = 820
chain = [("0", VAL), ("prev => prev + 1", SET), ("1", VAL), ("prev => prev + 1", SET), ("2", GR)]
xx = 96
for k, (t_, c_) in enumerate(chain):
    w_ = 90 if len(t_) == 1 else 340
    o.append(p(f"position:absolute;left:{xx}px;top:{CY_}px;width:{w_}px;height:80px;box-sizing:border-box;border-radius:14px;border:3px solid {c_};background:#FFFFFF;font-family:{MONO};font-size:{34 if len(t_) == 1 else 26}px;font-weight:700;color:{c_};text-align:center;line-height:74px;white-space:nowrap", e(t_), rise(2) + DELAY(k * 120)))
    xx += w_ + 30
o.append(tag(96, CY_ + 130, "앞 부탁의 결과가 다음 prev로 들어가요", INK, 2, 26, lead=False))
o.append(why("앞에서 바꾼 값에 이어서 계산해야 할 때 지금 값 대신 prev를 받아요", 4))
W("prev", o, "setQty에 값 대신 함수를 넘기면 앞에서 부탁한 결과에 이어서 계산해요. (prev) => prev + 1은 자바스크립트 4강의 화살표 함수예요. React가 이 함수를 부를 때 그때까지의 가장 새로운 값을 prev로 넣어 줘요. 첫 번째 부탁은 0을 받아 1을 돌려주고, 두 번째 부탁은 그 1을 받아 2를 돌려줘요. 그래서 +2를 한 번 누르면 2잔이 돼요. prev라는 이름은 이전 값이라는 뜻의 약속이에요. 지금 값으로 다음 값을 계산할 때는 이 모양을 쓰면 안전해요." + SHOT + PRET)

# array: push
o = [sec("push")] + head(P2, "push로 배열을 고치면 화면이 그대로예요")
eh = edf("push", "components/OrderLog.tsx", fs=21, w=1060, top=190, folds=None)
o.append(eh.html())
i_push = eh.find("orders.push")
o.append(eh.tint(1, i_push, 2, RED, 0.22))
o.append(tag(eh.end(i_push) + 30, eh.cy(i_push), "같은 배열을 고쳐서 다시 넘김", RED, 1, 24))
bh = Browser(BX, 190, BW, "push", h_css=300)
o.append(bh.html())
ch_ = logs("push", "push")
o.append(console(BX, 190 + bh.h + 30, BW, ch_, 21, rise(2)))
o.append(sat_label(BX, 190 + bh.h + 30 + 48 + len(ch_) * 52 + 14, "라떼 담기를 두 번 누른 뒤", GRAY, rise(2)))
o.append(box(3, *bh.rect([x for x in dom("push", "push")["p"] if x["text"].startswith("주문")][0]["rect"], 6), RED, 4, 8))
o.append(tag(BX, 960, "배열에는 라떼 두 잔, 화면은 비어 있어요", RED, 3, 28, lead=False))
W("push", o, "배열도 state에 담을 수 있어요. 주문한 메뉴를 쌓는 OrderLog를 만들어요. useState<string[]>([])로 글자 배열 칸을 만들고, 라떼 담기를 누르면 자바스크립트 5강에서 배운 push로 라떼를 넣은 뒤 setOrders에 넘겼어요. 두 번 누르니 Console의 배열에는 라떼가 두 개 들어 있어요. 그런데 화면은 주문 칸이 비어 있고 모두 0잔이에요. push는 원래 배열을 고쳐요. setOrders에 넘긴 것이 처음 받은 배열과 같은 배열이라서 React는 바뀐 게 없다고 보고 다시 그리지 않아요." + SHOT + PRET + CONS)

# array: spread
o = [sec("spread")] + head(P2, "펼치기로 새 배열을 만들어 넘기면 화면이 바뀌어요")
ed_ = edf("spread", "components/OrderLog.tsx", fs=21, w=1060, top=190, folds=None)
o.append(ed_.html())
i_sp2 = ed_.find("setOrders([...orders")
o.append(ed_.tint(1, i_sp2, 1, GR, 0.24))
o.append(ed_.under(2, i_sp2, "...orders", GR, 5))
o.append(tag(ed_.end(i_sp2) + 30, ed_.cy(i_sp2), "자바스크립트 11강의 펼치기", GR, 2, 26))
bsd = Browser(BX, 190, BW, "spread", h_css=300)
o.append(bsd.html())
o.append(box(3, *bsd.rect([x for x in dom("spread", "spread")["p"] if x["text"].startswith("주문")][0]["rect"], 6), GR, 4, 8))
# old/new array picture
AY = 190 + bsd.h + 60
o.append(p(f"position:absolute;left:{BX}px;top:{AY}px;padding:12px 20px;border-radius:12px;border:3px solid {GRAY};font-family:{MONO};font-size:24px;color:{GRAY};white-space:nowrap", '["라떼"]', rise(4)))
o.append(arrow(BX + 170, AY + 30, BX + 250, AY + 30, GR, 4, 4, 14))
o.append(p(f"position:absolute;left:{BX + 262}px;top:{AY}px;padding:12px 20px;border-radius:12px;border:3px solid {GR};font-family:{MONO};font-size:24px;font-weight:700;color:{GR};white-space:nowrap", '["라떼", "라떼"]', rise(4)))
o.append(tag(BX, AY + 110, "새 배열이라 React가 바뀐 걸 알아요", GR, 4, 24, lead=False))
o.append(why("원래 배열을 고치면 React가 바뀐 줄 몰라요. 새 배열을 넘겨야 다시 그려요", 5))
W("spread", o, "원래 배열은 그대로 두고 새 배열을 만들어 넘겨요. [...orders, \"라떼\"]는 자바스크립트 11강에서 배운 펼치기예요. 지금 orders의 칸을 모두 펼쳐 담고 맨 끝에 라떼를 더한 새 배열이에요. setOrders에 새 배열을 넘기면 React는 전과 다른 배열이 왔으니 다시 그려요. 라떼 담기를 두 번 누르니 주문: 라떼, 라떼, 모두 2잔이 보여요. state에 담은 배열과 객체는 직접 고치지 않고 늘 새로 만들어 넘겨요." + SHOT + PRET)

# angle brackets
o = [sec("angle")] + head(P2, "빈 배열로 시작할 때는 꺾쇠 안에 타입을 적어요")
msg, code, fl, ln, cl = tsc_msg("noangle")
en_ = edf("noangle", "components/OrderLog.tsx", fs=26, w=1100, top=190, folds=None,
          b=next(k for k, l in enumerate(L("noangle", "components/OrderLog.tsx")) if "return (" in l))
i_ua = en_.find("useState([])")
i_sq = en_.find("setOrders([...orders")
en_.squig = {i_sq: '"라떼"'}
o.append(en_.html())
o.append(en_.boxw(1, i_ua, "useState([])", RED))
o.append(hover(en_.left + 300, en_.ly(i_sq) + en_.fs * 1.6, 760, msg, code, 2))
o.append(tag(96, 730, "빈 배열 [ ]만 보고는 무엇을 담을지 몰라서 never(아무것도 못 담음)로 정해요", INK, 3, 26, lead=False))
o.append(code_chip(96, 800, col("const ", SY["kw"], False) + "[orders, setOrders] = " + col("useState", SY["fn"], False) + f'<span style="color:{"#7EE0A1"};font-weight:700">&lt;string[]&gt;</span>' + "([]);", 34, rise(4)))
o.append(tag(96, 930, "글자를 담는 배열이라고 알려 줘요", GR, 4, 26, lead=False))
W("angle", o, "빈 배열로 시작하는 state는 꺾쇠 안에 무엇을 담을지 적어요. 꺾쇠를 빼고 useState([])로 적으면 VS Code가 setOrders 줄의 \"라떼\"에 빨간 밑줄을 그어요. TypeScript는 빈 배열만 보고는 무엇을 담을 배열인지 몰라서 아무것도 담을 수 없는 never 배열로 정해요. 그래서 글자를 넣으려고 하면 오류예요. useState<string[]>([])처럼 꺾쇠 안에 string[], 곧 4강에서 본 글자 배열 타입을 적으면 돼요. 처음 값이 0이나 \"\"처럼 내용이 있으면 TypeScript가 알아서 정하니 꺾쇠가 필요 없어요." + TSC + PRET)

# object state
o = [sec("object")] + head(P2, "객체도 펼치기로 새 객체를 만들어 바꿔요")
LB = [("objbad", 'option.size = "L";\nsetOption(option);', RED, "직접 고침", "objbad"), ("objgood", 'setOption({ ...option, size: "L" });', GR, "새 객체", "objgood")]
for k, (stt, codeline, c_, lab, shot) in enumerate(LB):
    x = 96 + k * 880
    o.append(p(f"position:absolute;left:{x}px;top:200px;font-size:30px;font-weight:700;color:{c_}", e(lab), rise(1 + k * 2)))
    o.append(code_chip(x, 256, "<br>".join(tsx_lines(codeline.split("\n"))), 24, rise(1 + k * 2), w=840))
    bo = Browser(x, 420, 640, shot, h_css=300)
    o.append(f'<div{rise(1 + k * 2)}>' + bo.html() + '</div>')
    pr = [y for y in dom(stt, shot)["p"] if y["text"].startswith("라떼")][0]["rect"]
    o.append(box(2 + k * 2, *bo.rect(pr, 4), c_, 4, 8))
    o.append(tag(x, 420 + bo.h + 50, "L로 바꾸기를 누른 뒤 " + ("M 그대로" if k == 0 else "L로 바뀜"), c_, 2 + k * 2, 26, lead=False))
o.append(tag(96, 960, "같은 객체를 넘기면 바뀐 줄 몰라요. 같은 키는 뒤에 적은 값이 이겨요(자바스크립트 11강)", INK, 5, 28, lead=False))
W("object", o, "객체 state도 배열과 같아요. 라떼의 크기와 샷을 option 객체 하나에 담았어요. 왼쪽처럼 option.size에 L을 넣고 그 객체를 setOption에 넘기면 화면은 M 그대로예요. Console에 찍어 보면 객체 안은 L로 바뀌었지만, 넘긴 객체가 처음 받은 그 객체라서 React는 다시 그리지 않아요. 오른쪽처럼 자바스크립트 11강의 객체 펼치기로 { ...option, size: \"L\" }을 넘기면 샷은 그대로 두고 크기만 L인 새 객체가 돼요. 같은 키를 두 번 적으면 뒤에 적은 값이 이긴다는 것도 자바스크립트 11강에서 봤어요." + SHOT + PRET)

# compare with 75 and variables
o = [sec("vs75")] + head(P2, "자바스크립트 9강에서는 화면을 직접 고쳤고, React에서는 state만 바꿔요")
VX = [("자바스크립트 9강", "count = count + 1;\ncountEl.textContent = `${count}잔`;", "값을 바꾸고 화면도 내가 직접 고쳐요", GRAY),
      ("React 9강", "setQty(qty + 1);", "값만 바꾸면 화면은 React가 다시 그려요", RC)]
for k, (h_, c_, s_, cc) in enumerate(VX):
    y = 210 + k * 250
    o.append(p(f"position:absolute;left:96px;top:{y + 40}px;width:260px;font-size:32px;font-weight:700;color:{cc}", e(h_), rise(1 + k)))
    o.append(code_chip(380, y, "<br>".join(tsx_lines(c_.split("\n"))), 30, rise(1 + k), w=860))
    o.append(p(f"position:absolute;left:1280px;top:{y + 30}px;width:544px;font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", e(s_), rise(1 + k)))
TB = [("", "그냥 변수 (let)", "state (useState)"), ("다시 그릴 때", "처음 값으로 돌아가요", "바꾼 값이 남아요"), ("값을 바꾸면", "화면은 그대로", "React가 다시 그려요"), ("바꾸는 법", "qty = qty + 1", "setQty(qty + 1)")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TB):
    hd = k == 0
    rows_.append(f'<div style="height:76px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:340px;font-size:26px;font-weight:700;color:{SUB}", e(a_))
                 + p(f"width:690px;font-size:{26}px;font-weight:{700 if hd else 400};color:{GRAY if hd else INK};font-family:{MONO if b_[0].isascii() and not hd else SANS}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:{700 if hd else 400};color:{RC if hd else INK};font-family:{MONO if c_[0].isascii() and not hd else SANS}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(3, 70)} style="position:absolute;left:96px;top:690px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("vs75", o, "자바스크립트 9강에서 버튼 카운터를 만들 때는 count를 올리고 textContent로 화면 글자를 직접 고쳤어요. 값과 화면을 둘 다 내가 챙겨야 해서 한 곳을 빠뜨리면 숫자가 어긋나요. React에서는 setQty로 값만 바꿔요. 화면을 어떻게 고칠지는 React가 컴포넌트 함수를 다시 불러서 알아서 해요. 아래 표는 그냥 변수와 state를 나란히 놓은 거예요. 화면에 보이는 값, 바뀌면 화면이 따라 바뀌어야 하는 값은 state에 담아요.")

# =====================================================================================================================
# Part 3: input
# =====================================================================================================================
P3 = "3. 입력창과 state"
o = [sec("input")] + head(P3, "입력창의 글자도 state에 담아요")
ei = edf("input", "components/MenuList.tsx", fs=21, w=1100, top=190, a=next(k for k, l in enumerate(L("input", "components/MenuList.tsx")) if l.startswith("function")),
         b=next(k for k, l in enumerate(L("input", "components/MenuList.tsx")) if "찾는 말" in l) + 1, folds=[(k, k + 3) for k, l in enumerate(L("input", "components/MenuList.tsx")) if "<h1" in l])
o.append(ei.html())
i_kw = ei.find("useState(\"\")")
i_val = ei.find("value={keyword}")
i_ch = ei.find("onChange")
i_show = ei.find("찾는 말")
o.append(ei.tint(1, i_kw, 1, VAL, 0.22))
o.append(tag(ei.end(i_kw) + 30, ei.cy(i_kw), "처음은 빈 글자", INIT, 1, 24))
o.append(ei.under(2, i_val, "value={keyword}", VAL, 5))
o.append(tag(ei.end(i_val) + 30, ei.cy(i_val), "칸에 보일 글자", VAL, 2, 24))
o.append(ei.under(3, i_ch, "onChange={(e) => setKeyword(e.target.value)}", SET, 5))
o.append(tag(ei.left + 60, ei.top + ei.h + 36, "onChange: 글자가 바뀔 때마다, e.target.value: 칸에 친 글자", SET, 3, 24, lead=False))
bi = Browser(BX, 190, BW, "input1", h_css=230)
o.append(bi.html())
o.append(box(4, *bi.rect(dom("input", "input1")["input"][0]["rect"], 6), VAL, 4, 10))
o.append(box(4, *bi.rect([x for x in dom("input", "input1")["p"] if x["text"].startswith("찾는 말")][0]["rect"], 4), GR, 4, 8))
o.append(tag(BX, 190 + bi.h + 50, "라떼를 치면 아래 글자도 따라 바뀌어요", GR, 4, 26, lead=False))
o.append(why("칸의 글자를 state에 두면 그 글자로 목록을 거르고, 비우는 일도 setKeyword 한 줄이에요", 5))
W("input", o, "입력창에 친 글자도 state에 담아요. 8강에서 만든 MenuList에 keyword state를 만들고 처음 값은 빈 글자예요. input의 value에 keyword를 넣으면 칸에는 늘 keyword가 보여요. onChange는 칸의 글자가 바뀔 때마다 불리는 함수예요. 자바스크립트 9강에서 배운 input 이벤트와 같아요. e는 자바스크립트 9강의 이벤트 객체이고, e.target은 그 입력창, e.target.value는 지금 칸에 든 글자예요. 글자를 칠 때마다 setKeyword로 state를 바꾸니 MenuList가 다시 그려지고 아래 찾는 말: 줄도 같이 바뀌어요. 이렇게 칸의 글자를 state가 쥐고 있는 입력창을 제어 컴포넌트라고 불러요." + SHOT + PRET)

# search
o = [sec("search")] + head(P3, "친 글자로 메뉴를 걸러 map으로 그려요")
eq = edf("search", "components/MenuList.tsx", fs=23, w=1100, top=190, a=next(k for k, l in enumerate(L("search", "components/MenuList.tsx")) if l.startswith("function")),
         b=max(k for k, l in enumerate(L("search", "components/MenuList.tsx")) if "))}" in l) + 1, folds=[(k, k + 3) for k, l in enumerate(L("search", "components/MenuList.tsx")) if "<h1" in l] + [(k, k + 6) for k, l in enumerate(L("search", "components/MenuList.tsx")) if "<MenuCard" in l])
o.append(eq.html())
i_f = eq.find("menus.filter")
i_m = eq.find("shown.map")
o.append(eq.tint(1, i_f, 1, GR, 0.22))
o.append(tag(eq.end(i_f) + 24, eq.cy(i_f), "자바스크립트 5강", GR, 1, 21))
o.append(eq.tint(2, i_m, 1, GR, 0.22))
o.append(tag(eq.end(i_m) + 24, eq.cy(i_m), "8강의 map", GR, 2, 24))
bq = Browser(0, 0, 520, "search1", h_css=330)
bq2 = Browser(0, 0, 520, "search2", h_css=330)
o.append(compare("cmp-search", BX, 190, 520, bq.h, bq.html(), bq2.html(), 50))
o.append(sat_label(BX, 190 + bq.h + 14, "← 라를 쳤을 때 | 카를 쳤을 때(아래에 모카도 있어요) →", GRAY, rise(3)))
FL = ["글자를 쳐요", "setKeyword", "MenuList 다시 불러요", "filter로 걸러요", "map으로 그려요"]
for k, t_ in enumerate(FL):
    x = 96 + k * 352
    o.append(p(f"position:absolute;left:{x}px;top:860px;width:300px;height:70px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:2px solid {RC};font-family:{MONO if t_.isascii() else SANS};font-size:24px;font-weight:700;color:{RC};text-align:center;line-height:66px;white-space:nowrap", e(t_), rise(4) + DELAY(k * 90)))
    if k:
        o.append(arrow(x - 48, 895, x - 6, 895, RC, 4, 4, 12))
W("search", o, "검색창을 완성해요. MenuList가 다시 그려질 때마다 menus.filter로 이름에 keyword가 들어 있는 메뉴만 골라 shown에 담아요. 자바스크립트 5강의 filter와 자바스크립트 1강의 includes예요. 그리고 8강에서 menus.map으로 그리던 자리를 shown.map으로 바꿔요. 라를 치면 라떼만 남아요. 카를 치면 이름에 카가 든 아메리카노와 모카가 남아요. 오른쪽 막대를 끌어 두 화면을 비교해 봐요. 그림에는 맨 위 카드까지만 보여요. 걸러 낸 목록은 따로 state에 담지 않아요. keyword만 있으면 언제든 계산할 수 있으니까요. 칸을 비우면 빈 글자는 모든 이름에 들어 있어서 네 메뉴가 다 보여요." + SHOT + PRET)
