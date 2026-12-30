# Slides of deck 134, cover to part 3. Run through gen.py, which defines the helpers.
import json as _json

WHY_MAX = 1190      # room for the text of a "왜 이렇게 쓰나요?" line (24px)
CHECKS = []         # (slide, what, width, room): checked at the end of slides2.py


def need(sid, what, width, room):
    CHECKS.append((sid, what, width, room))


BOXES = {}         # slide -> [(name, x, y, w, h)] of the big boxes (terminals, editors, cards): overlap check at the end
CUR = [None]


def _reg(kind):
    def wrap_(cls):
        old = cls.html
        def html(self, *a, **k):
            if CUR[0]:
                x = getattr(self, "x", getattr(self, "left", 0))
                BOXES.setdefault(CUR[0], []).append((kind, x, self.top, self.w, self.h))
            return old(self, *a, **k)
        cls.html = html
    return wrap_


for _c, _k in ((Term, "term"), (Ed, "editor"), (Card, "card")):
    _reg(_k)(_c)


def H(sid, eyebrow, title):
    CUR[0] = sid
    need(sid, "title", sw(title, 52), 1728)
    return [sec(sid)] + head(eyebrow, e(title))


def WHY(sid, text, order=None):
    need(sid, "why", sw(text, 24), WHY_MAX)
    return why(text, order)


def short_i(rows):
    """Keeps the command, the status line and the body of an -i output (the notes say the headers were cut)."""
    return [r for r in rows if r[0] != "hdr" and r[1].strip()]


def status_body(rows):
    return [r for r in rows if r[0] != "hdr" and r[0] != "cmd" and r[1].strip()]


def trows(scene, i, keep=None, cmd=True):
    c, out, _ = cmdout(scene, i)
    rows = ([("cmd", c)] if cmd else []) + (kinds(out) if out else [])
    return keep(rows) if keep else rows


def body_line(rows):
    return [k for k, r in enumerate(rows) if r[1].startswith(("{", "["))][-1]


def status_line(rows, nth=0):
    return [k for k, r in enumerate(rows) if r[1].startswith("HTTP/1.1")][nth]


TB_KEEP = ("Traceback", "fastapi.exceptions", "  {'type'", '  File "/Users/haneul/shop-api/main.py"', "During handling",
           "TypeError", "NameError")


def tb_short(lines, cut="  (라이브러리 내부의 줄은 줄였어요)"):
    """The lines of a server traceback a student needs: the request line, the error, our own file's line.
    Library frames in between become one gray line (the notes say so)."""
    out, cutting = [], False
    for l in lines:
        if "▕" in l or any(l.startswith(k) for k in TB_KEEP):
            if l.startswith("  {'type'") and out and out[-1].startswith("  {'type'"):
                continue  # one validation error line is enough when they repeat
            out.append(l); cutting = False
            if l.startswith("Traceback"):
                out.append(cut); cutting = True
        elif l.startswith("    ") and out and out[-1].startswith('  File "/Users/haneul/shop-api/main.py"'):
            out.append(l)
    return out


def logrows(lines):
    rows = []
    for l in lines:
        if l.startswith("  (") and l.endswith(")"):
            rows.append(("dim", l))
        else:
            rows.append((logkind(l), l))
    return rows


def lterm(x, y, w, lines, fs=21, title="서버 터미널 · uv run fastapi dev", attrs="", tid=None, lh=1.5):
    return Term(x, y, w, wrap(logrows(lines), w, fs), fs, title, attrs, tid, lh)


def jsed(x, y, w, code, fs=22, attrs="", tid=None, fname="main.js"):
    lines = code.rstrip("\n").split("\n")
    return Ed(x, y, w, lines, fname=fname, fs=fs, start=1, tid=tid, attrs=attrs, path="http-lab › " + fname, lang="JS", min_fs=16)


def nterm(x, y, w, out, fs=24, title="터미널 · http-lab", attrs="", tid=None):
    rows = [("cmd", "node main.js")] + [("out", l) for l in out.split("\n")]
    return Term(x, y, w, wrap(rows, w, fs), fs, title, attrs, tid)


def mcard(x, y, w, lines, fs=26, title=None, color=LINE, attrs="", tid=None, bg="#FFFFFF"):
    """Plain code lines on a light card (no line numbers), with Term-like geometry."""
    return Card(x, y, w, lines, fs, title, color, attrs, tid, json_colors=False, bg=bg)


def jcard(x, y, w, lines, fs=26, title=None, color=LINE, attrs="", tid=None):
    return Card(x, y, w, lines, fs, title, color, attrs, tid, json_colors=True)


def pill(x, y, text, color, attrs="", fs=26, solid=True):
    bg = color if solid else "#FFFFFF"
    fg = "#FFFFFF" if solid else color
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:6px 18px;border-radius:999px;background:{bg};border:3px solid {color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap", e(text), attrs)


def elbow(order, x1, y1, x2, y2, color, r=20):
    """A pen line straight down from (x1, y1), then left to (x2, y2): it goes around the command line instead of over it."""
    return (f'<svg data-build-in="draw order {order}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<g fill="none" stroke="{lt(color)}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M{x1:.0f},{y1:.0f} L{x1:.0f},{y2 - r:.0f} Q{x1:.0f},{y2:.0f} {x1 - r:.0f},{y2:.0f} L{x2:.0f},{y2:.0f}"/></g></svg>')


V_FASTAPI = f"FastAPI {V['fastapi']}"

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 6강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">응답 모델과<br>상태 코드</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">실패는 상태 코드와 이유로 알리고<br>성공은 정해 둔 형식으로 보내요</p>']
cov.append(nbox(1120, 190, 300, 130, "curl", "#7FA6F2", "클라이언트", 2, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(1480, 190, 300, 130, "FastAPI", "#5BC48A", ":8000", 2, fill="#252C3A", subc="#C9D2E3"))
for lx in (1270, 1630):   # a line down from each side; the request goes right, the response comes back left
    cov.append(f'<div style="position:absolute;left:{lx - 2}px;top:320px;width:4px;height:420px;background:#4A5570"></div>')
cov.append(arrow(1284, 490, 1616, 490, "#E79A2C", 3, 5, 20))
cov.append(arrow(1616, 670, 1284, 670, "#4FC1C8", 4, 5, 20, dash=True))
cov.append(svgpath("cov-req", "M1300,440 L1450,440"))
cov.append(svgpath("cov-res", "M1600,620 L1450,620"))
cov.append(p(f"position:absolute;left:1310px;top:414px;width:280px;padding:8px 0;border-radius:12px;background:#E79A2C;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "GET /products/9", PATH(3, "cov-req", 1300)))
cov.append(p(f"position:absolute;left:1310px;top:594px;width:280px;padding:8px 0;border-radius:12px;background:#FF8A80;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "404 Not Found", PATH(4, "cov-res", 1300)))
W("cover", cov, "5강에서 만든 서버는 없는 상품을 주문해도, 품절인 볼펜을 주문해도 200으로 응답해요. 그래서 쇼핑몰 화면은 실패한 주문에도 주문 번호를 보여 줘요. 실패하면 raise HTTPException으로 404나 400을, 주문이 만들어지면 201을 보내도록 이 서버를 고쳐요. 응답에 들어갈 필드는 응답 모델로 정해요. 1강에서 배운 raise와 반환 타입 문법을 그대로 써요." + f" 사용한 버전은 {V_FASTAPI}, Pydantic {V['pydantic']}, Uvicorn {V['uvicorn']}, fastapi-cli {V['fastapi-cli']}, Python {V['python']}, uv 0.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why, the big picture
# =====================================================================================================================
P1 = "1. 상태 코드를 직접 정하는 이유"

o = H("why", P1, "없는 상품도 품절 상품도 주문이 되는 5강 서버")
rows, st, bd = [], [], []
for i in range(4):
    rr = trows("start", i, short_i)
    st.append(len(rows) + status_line(rr))
    bd.append(len(rows) + body_line(rr))
    rows += rr
need("why", "terminal", max(tw(("$ " if k == "cmd" else "") + t, 23) for k, t in rows), 1728 - 54)
tc = Term(96, 196, 1728, rows, 23, "터미널 · 요청 보내기")
o.append(tc.html())
WHY_TAGS = ["없는 99번 상품이 주문됐어요", "품절인 볼펜도 주문됐어요", "없는 상품인데 200이에요", "주문을 새로 만들었는데 201이 아니에요"]
for k in range(4):
    o.append(tc.box(k + 1, st[k], "200 OK", RED))
    xb = tc.xs(bd[k], tc.lines[bd[k]][1]) + 48
    o.append(tag(xb, tc.y(bd[k]), WHY_TAGS[k], lt(RED), k + 1, 26))
    need("why", "tag", xb + sw("← " + WHY_TAGS[k], 26), 1800)
logs = [l for i in range(4) for l in slog("start", i)]
ts = sterm(96, tc.top + tc.h + 24, 1728, logs, 22, attrs=fade(5))
o.append(ts.html())
need("why", "bottom", ts.top + ts.h, 1030)
W("why", o, "5강의 완성 코드를 그대로 실행하고 curl을 네 번 보냈어요. 없는 99번 상품을 주문하자 200 OK와 함께 1번 주문이 만들어졌고, 품절인 2번 볼펜도 2번 주문으로 저장됐어요. 없는 9번 상품을 조회하면 본문에는 없다는 안내가 있지만 상태 코드는 200이에요. 마지막으로 스프링노트 2개를 제대로 주문한 요청에도 200이 왔어요. 2강에서 데이터를 새로 만들면 201 Created로 응답한다고 배웠어요. 5강 코드에는 상태 코드를 정한 곳이 없어서 FastAPI가 모두 기본값 200으로 보냈어요. 이 강의의 슬라이드는 응답 헤더를 빼고 상태 줄과 본문만 보여 주는 곳이 많고, 긴 줄은 터미널처럼 다음 줄로 넘겼어요." + CURLN)

# the client cannot tell
o = H("why_app", P1, "res.ok만 확인하는 화면은 실패를 알 수 없어요")
je = jsed(96, 196, 940, NR["product9_start"]["code"], 26)
o.append(je.html())
o.append(je.tint(1, je.find("res.ok"), 1, OR))
nt = nterm(1080, 196, 744, NR["product9_start"]["out"], 26)
o.append(nt.html().replace('<div style="position:absolute', f'<div{fade(1)} style="position:absolute', 1))
o.append(nt.box(2, 1, "true", RED))
o.append(tag(nt.xs(1, "200 true") + 30, nt.y(1), "res.ok가 true", lt(RED), 2, 26))
TBL_Y = max(je.top + je.h, nt.top + nt.h) + 40
cols = [("요청", 620), ("2강에서 배운 상태 코드", 520), ("5강 서버가 보낸 상태 코드", 588)]
RW = [("GET /products/9 · 없는 상품", "404 Not Found", "200 OK"), ("POST /orders · 99번 상품", "400 Bad Request", "200 OK"),
      ("POST /orders · 품절된 볼펜", "400 Bad Request", "200 OK"), ("POST /orders · 새 주문", "201 Created", "200 OK")]
o.append(table(96, TBL_Y, 1728, cols, [[e(a), e(b), e(c)] for a, b, c in RW], 26, 62,
               colors={**{(r, 1): RESP for r in range(4)}, **{(r, 2): RED for r in range(4)}}, mono_cols=(0, 1, 2), attrs=STAGGER(3, 90)))
need("why_app", "bottom", TBL_Y + 50 + 4 * 62, 1030)
W("why_app", o, "2강과 React 14강에서는 fetch 응답이 성공인지 res.ok로 판단했어요. 상태 코드가 200번대면 true, 아니면 false예요. 없는 9번 상품을 요청했는데 res.ok가 true로 나와서, 화면은 이름도 가격도 없는 객체로 상품 상세를 그리게 돼요. 아래 표에는 2강에서 배운 상태 코드와 5강 서버가 보낸 상태 코드를 나란히 적었어요. 네 요청에 모두 200이 왔어요. 어떤 상황에 어떤 상태 코드를 보낼지는 서버 코드에서 정해야 해요." + NODEN)

# big picture
o = H("big", P1, "실패는 raise로, 성공은 return으로 응답해요")
o.append(nbox(96, 440, 250, 160, "클라이언트", CLI, "요청", 1, fs=36, mono=False))
o.append(arrow(356, 520, 446, 520, REQ, 1, 5, 18))
o.append(nbox(456, 410, 400, 220, "경로 함수", SRV, "find_product로 조회", 1, fs=34))
o.append(arrow(866, 470, 1000, 330, RED, 2, 5, 18))
o.append(nbox(1010, 250, 470, 160, "raise HTTPException", RED, "status_code, detail", 2, fs=28))
o.append(arrow(1490, 330, 1540, 330, RED, 2, 5, 16))
o.append(nbox(1550, 250, 274, 160, "404", RED, '{"detail": …}', 2, fs=44))
o.append(arrow(866, 570, 1000, 700, GR, 3, 5, 18))
o.append(nbox(1010, 620, 470, 160, "return product", GR, "정상일 때", 3, fs=30))
o.append(arrow(1490, 700, 1540, 700, MDL, 4, 5, 16))
o.append(nbox(1550, 620, 274, 160, "-> Product", MDL, "형식 검사", 4, fs=36))
o.append(label(1687, 810, "status_code=201", RESP, 4, 24))
o.append(caption(880, "실패하면 상태 코드와 이유를, 성공하면 정해 둔 형식의 값을 보내요", 5, SUB, 28))
W("big", o, "이번에 고칠 서버가 요청을 처리하는 순서예요. 요청이 오면 경로 함수가 실행되고 find_product로 상품을 찾아요. 상품이 없거나 품절이면 raise HTTPException으로 함수를 끝내고, FastAPI가 여기에 적힌 상태 코드와 이유로 응답을 만들어 보내요. 문제가 없으면 return으로 값을 반환해요. 이때 FastAPI는 반환 타입에 적힌 Product와 비교해서 필드와 타입이 맞는지 검사해요. Product처럼 응답 형식을 적은 클래스를 응답 모델이라고 해요. 성공했을 때의 상태 코드는 200이 기본값이고, 주문처럼 새로 만드는 요청에는 status_code=201을 적어요. 위쪽 실패 경로는 2파트에서, 아래쪽 성공 경로는 3파트에서 만들어요.")

# =====================================================================================================================
# Part 2: HTTPException
# =====================================================================================================================
P2 = "2. HTTPException으로 실패 알리기"

o = H("find", P2, "상품 조회를 find_product 함수로 분리하기")
e1 = ed(96, 236, 820, "start", 33, 38, 24, lh=2)
o.append(sat_label(96, 196, "5강 · read_product 안에서 조회", GRAY, size=24))
o.append(e1.html())
o.append(e1.tint(1, 2, 3, OR))
o.append(e1.tint(2, 5, 1, RED))
e2 = ed(1000, 236, 824, "find", 21, 25, 24, attrs=fade(1), lh=2)
o.append(sat_label(1000, 196, "6강 · 조회만 하는 함수", GRAY, size=24, attrs=fade(1)))
o.append(e2.html())
o.append(arrow(926, e1.cy(3), 990, e2.cy(2), OR, 1, 5, 16))
o.append(e2.tint(1, 1, 3, OR))
o.append(e2.tint(2, 4, 1, GRAY, 0.3))
o.append(e2.under(3, 0, "-> dict | None", MDL))
x_, y_, w_, h_ = e2.word(0, "-> dict | None")
o.append(tag(1000, e2.top + e2.h + 40, "찾으면 상품 dict, 없으면 None을 반환해요 (1강의 X | None)", MDL, 3, 28, lead=False))
o.append(note(96, e1.top + e1.h + 110, 1728, "read_product에는 상품이 없을 때 할 일만 남아요. 주문을 받는 create_order에서도 find_product를 호출해요.", INK, 28, fade(4)))
o.append(WHY("find", "상품을 찾는 방법이 바뀌어도 find_product 한 곳만 고치면 돼요.", 5))
need("find", "bottom", e1.top + e1.h + 110 + 90, 960)
W("find", o, "먼저 상품을 찾는 코드를 함수로 분리해요. 5강의 read_product는 for로 상품을 하나씩 확인하다가 번호가 같으면 그 상품을 반환하고, 끝까지 없으면 message를 반환했어요. 이 for 문을 find_product로 옮겨요. 찾으면 상품 딕셔너리를, 없으면 None을 반환하니 반환 타입은 dict | None이에요. 1강에서 배운 X | None과 같은 표기예요. 이제 read_product는 find_product를 호출하고, None이 왔을 때 할 일만 정하면 돼요. 주문을 받는 create_order에서도 같은 함수를 써요. find_product 위에는 @app.get 같은 데코레이터가 없어서 주소로 요청할 수 없고, 경로 함수 안에서만 호출해요.")

# the smallest raise
o = H("raise", P2, "상품이 없으면 raise HTTPException으로 404 보내기")
ef = ed(96, 196, 1728, "find", 40, 45, 28)
o.append(ef.html())
i_r = 4
o.append(ef.tint(1, i_r, 1, RED, 0.18))
tc = cterm(96, ef.top + ef.h + 36, 1060, "find", 0, 24)
o.append(tc.html().replace('<div style="position:absolute', f'<div{fade(2)} style="position:absolute', 1))
i_s, i_b = status_line(tc.lines), body_line(tc.lines)
o.append(ef.boxw(3, i_r, "status_code=404", RESP))
o.append(tc.box(3, i_s, "404 Not Found", RESP))
xa, ya, wa, ha = ef.word(i_r, "status_code=404")
xb_, yb_, wb_, hb_ = tc.word(i_s, "404 Not Found")
o.append(elbow(3, xa + wa / 2, ya + ha, xb_ + wb_ + 8, yb_ + hb_ / 2, RESP))
o.append(ef.boxw(4, i_r, 'detail=f"{product_id}번 상품은 없어요"', BODY))
o.append(tc.box(4, i_b, '{"detail":"9번 상품은 없어요"}', BODY))
xa, ya, wa, ha = ef.word(i_r, 'detail=f"{product_id}번 상품은 없어요"')
xb_, yb_, wb_, hb_ = tc.word(i_b, '{"detail":"9번 상품은 없어요"}')
o.append(elbow(4, xa + wa / 2, ya + ha, xb_ + wb_ + 8, yb_ + hb_ / 2, BODY))
sx_ = int(xa + wa / 2) + 36      # right of the pink line that runs down to the detail
o.append(chip(sx_, tc.top + 10, "from fastapi import FastAPI, HTTPException", MDL, fade(5), 20))
o.append(note(sx_, tc.top + 80, 1824 - sx_, "HTTPException은 FastAPI에 들어 있는 클래스예요. 파일 맨 위에서 import해요.", SUB, 24, fade(5)))
o.append(WHY("raise", "상태 코드와 이유만 적으면 FastAPI가 상태 줄과 JSON 본문을 만들어 보내요.", 6))
need("raise", "bottom", tc.top + tc.h, 960)
W("raise", o, "find_product가 None을 반환하면 raise HTTPException을 실행해요. 1강에서 raise ValueError로 오류를 직접 일으켰던 것과 문법이 같아요. 괄호 안의 status_code에는 응답의 상태 코드를, detail에는 이유를 적어요. curl -i로 9번을 다시 요청하면 상태 줄이 404 Not Found로 바뀌고, 본문의 detail에 우리가 적은 이유가 들어 있어요. HTTPException은 FastAPI에 들어 있는 클래스라서 맨 윗줄 import에 FastAPI와 나란히 적어요.")

# lines after raise
o = H("after", P2, "raise 아래 줄은 실행되지 않아요")
ea = ed(96, 196, 1120, "after", 40, 47, 24, lh=1.8)
o.append(ea.html())
for k, (i, col) in enumerate([(2, GR), (3, GR), (4, GR), (5, RED)]):
    x_, y_, w_, h_ = ea.band(i)
    o.append(run(k + 1, x_, y_, w_, h_) if col == GR else tint(k + 1, x_, y_, w_, h_, RED, 0.28, dark=True))
o.append(run_off(4))
o.append(ea.tint(5, 6, 1, GRAY, 0.35))
o.append(tag(ea.end(6) + 40, ea.cy(6), "실행되지 않아요", lt(GRAY), 5, 26))
o.append(ea.tint(5, 7, 1, GRAY, 0.35))
lg = lterm(96, ea.top + ea.h + 32, 1120, [l for l in slog("after", 0)], 24, attrs=fade(5), lh=1.7)
o.append(lg.html())
o.append(lg.mark(5, 0, "없는 번호: 9", GR))
o.append(tag(lg.xs(0, "없는 번호: 9") + 30, lg.y(0), "raise 위의 print만 출력됐어요", lt(GR), 5, 24))
e129 = mcard(1260, 236, 564, ["def check_qty(qty):", "    if qty < 1:", '        raise ValueError(', '            "수량은 1개 이상이에요")', "    return qty"], 24, "1강의 check_qty", attrs=fade(6))
o.append(e129.html())
o.append(e129.mark(6, 2, "raise", RED))
o.append(note(1260, e129.top + e129.h + 20, 564, "raise가 실행되면 return qty는 실행되지 않아요. read_product의 return product도 마찬가지예요.", SUB, 24, fade(6)))
need("after", "bottom", lg.top + lg.h, 1030)
W("after", o, "raise 앞뒤에 print를 하나씩 넣고 9번을 요청했어요. find_product가 None을 반환해서 if 안으로 들어가고, 첫 번째 print가 서버 터미널에 \"없는 번호: 9\"를 출력해요. 다음 줄의 raise에서 함수가 끝나기 때문에 바로 아래 print도, 맨 아래 return product도 실행되지 않아요. 서버 터미널에는 첫 print의 출력과 404로 끝나는 요청 기록만 남아요. 1강의 check_qty에서도 raise ValueError가 실행되면 return qty는 실행되지 않았어요. 1강에서는 except로 오류를 처리했지만, HTTPException은 FastAPI가 처리해서 응답으로 바꿔요. 그래서 우리 코드에는 try를 쓰지 않아요. 확인이 끝나면 두 print는 지우세요.")

# return next to raise
o = H("ret_raise", P2, "return과 raise 비교")
o.append(mono_chip(96, 196, "return product", GR, "", 30))
o.append(mono_chip(984, 196, "raise HTTPException(...)", RED, fade(2), 30))
tl = cterm(96, 270, 840, "find", 1, 23, keep=short_i)
tr = cterm(984, 270, 840, "find", 0, 23, keep=short_i, attrs=fade(2))
o.append(tl.html())
o.append(tr.html())
o.append(tl.mark(1, status_line(tl.lines), "200 OK", GR))
o.append(tr.mark(2, status_line(tr.lines), "404 Not Found", RED))
TY = max(tl.top + tl.h, tr.top + tr.h) + 36
cols = [("", 300), ("return", 714), ("raise", 714)]
RR = [("함수 실행", "이 줄에서 끝나요", "이 줄에서 끝나요"), ("FastAPI가 받는 것", "응답으로 보낼 값", "상태 코드와 이유"),
      ("상태 코드", "데코레이터에 적은 값, 없으면 200", "괄호 안에 적은 status_code"), ("본문", "반환한 값 (응답 모델로 검사)", '{"detail": 괄호 안에 적은 이유}')]
o.append(table(96, TY, 1728, cols, [[e(a), e(b), e(c)] for a, b, c in RR], 26, 74,
               colors={**{(r, 1): GR for r in range(1, 4)}, **{(r, 2): RED for r in range(1, 4)}}, attrs=STAGGER(3, 90)))
need("ret_raise", "bottom", TY + 62 + 4 * 74, 1030)
W("ret_raise", o, "왼쪽은 2번 상품을 조회한 응답이에요. 상품이 있어서 return product까지 실행됐고 200 OK와 상품이 왔어요. 오른쪽은 없는 9번이라 raise에서 끝났고 404와 detail이 왔어요. return과 raise는 그 줄에서 함수를 끝낸다는 점이 같고, FastAPI가 받는 것이 달라요. return을 쓰면 반환한 값이 본문이 되고, 상태 코드는 데코레이터에 적은 값이나 기본값 200이에요. raise HTTPException을 쓰면 괄호 안에 적은 상태 코드와 이유로 응답이 만들어져요. 자바스크립트 10강에서 throw와 return -1을 비교한 내용과 이어져요.")

# 400 in the body
o = H("body400", P2, "없는 상품이나 품절 상품을 주문하면 400으로 거절해요")
eb = ed(96, 196, 1728, "body400", 53, 59, 26)
o.append(eb.html())
o.append(eb.tint(1, 2, 1, GR, 0.16))
o.append(eb.tint(2, 3, 2, OR))
o.append(eb.tint(3, 5, 2, BODY, 0.18))
rows = trows("body400", 0, short_i) + trows("body400", 1, short_i)
tb = Term(96, eb.top + eb.h + 32, 1728, wrap(rows, 1728, 23), 23, "터미널 · 요청 보내기", fade(2))
o.append(tb.html())
b1 = [k for k, r in enumerate(tb.lines) if r[1].startswith("{")]
o.append(tb.box(2, b1[0], '{"detail":"99번 상품은 없어요"}', OR))
o.append(tb.box(3, b1[1], '{"detail":"볼펜 상품은 품절이에요"}', BODY))
o.append(tag(tb.xs(b1[0], tb.lines[b1[0]][1]) + 40, tb.y(b1[0]), "find_product가 None을 반환했어요", lt(OR), 2, 26))
o.append(tag(tb.xs(b1[1], tb.lines[b1[1]][1]) + 40, tb.y(b1[1]), 'product["soldOut"]이 True예요', lt(MAG), 3, 26))
need("body400", "bottom", tb.top + tb.h, 1030)
W("body400", o, "주문을 받는 create_order에도 검사를 넣어요. 본문의 productId로 find_product를 호출하고, None이면 그 번호의 상품이 없다는 이유와 함께 400을 보내요. 상품이 있어도 soldOut이 True면 품절이라는 이유로 400을 보내요. 두 if를 모두 통과해야 주문을 만드는 코드가 실행돼요. 99번 상품과 볼펜을 주문하면 둘 다 400 Bad Request이고, detail에 적힌 이유로 구분해요. 품절 안내에 나온 볼펜은 상품 딕셔너리의 name 값이에요.")

# 404 or 400
o = H("why400", P2, "주소가 가리키는 상품이 없으면 404, 본문 값이 틀리면 400")
def lane(y, req_parts, msg, code, col, order):
    out = []
    x = 96
    for t_, c in req_parts:
        w_ = tw(t_, 30) + 40
        out.append(p(f"position:absolute;left:{x:.0f}px;top:{y}px;height:64px;padding:0 20px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {c};font-family:{MONO};font-size:30px;line-height:58px;font-weight:700;color:{c};white-space:nowrap", e(t_), rise(order)))
        x += w_ + 14
    out.append(arrow(x + 2, y + 32, x + 72, y + 32, GRAY, order, 4, 14))
    out.append(p(f"position:absolute;left:{x + 88:.0f}px;top:{y}px;height:64px;font-size:30px;line-height:64px;font-weight:700;color:{INK};white-space:nowrap", e(msg), fade(order)))
    mx = x + 88 + sw(msg, 30) * 0.93 + 16
    out.append(arrow(mx, y + 32, mx + 70, y + 32, GRAY, order, 4, 14))
    out.append(p(f"position:absolute;left:{mx + 86:.0f}px;top:{y}px;height:64px;padding:0 20px;box-sizing:border-box;border-radius:12px;background:{col};border:3px solid {col};font-family:{MONO};font-size:30px;line-height:58px;font-weight:700;color:#FFFFFF;white-space:nowrap", e(code), fade(order)))
    need("why400", "lane", mx + 86 + tw(code, 30) + 40, 1824)
    return out
o += lane(230, [("GET", REQ), ("/products/9", RED)], "주소가 가리키는 상품이 없어요", "404", RED, 1)
o += lane(360, [("POST", REQ), ("/orders", GR), ('{"productId": 99}', RED)], "주소는 맞고 본문 값이 틀렸어요", "400", RED, 2)
o.append(tag(96, 470, "/orders라는 주소는 있으니 본문을 고쳐야 해요", GR, 2, 24, lead=False))
o.append(sat_label(96, 560, "2강 연습 서버에 같은 주문을 보냈을 때", GRAY, fade(3), 24))
tp = cterm(96, 600, 1728, "practice", 1, 23, keep=short_i, title="터미널 · 2강 연습 서버", attrs=fade(3))
o.append(tp.html())
o.append(tp.box(3, status_line(tp.lines), "400 Bad Request", RED))
o.append(caption(tp.top + tp.h + 30, "둘 다 요청을 보낸 쪽이 고쳐요. 404면 주소를, 400이면 본문을 확인해요", 4, SUB, 28))
need("why400", "bottom", tp.top + tp.h + 30 + 44, 1030)
W("why400", o, "둘 다 없는 상품인데 조회는 404, 주문은 400으로 응답해요. GET /products/9에서는 주소가 9번 상품을 가리키는데 그 상품이 없으니 404를 보내요. POST /orders의 주소는 주문 목록이고, 이 주소는 서버에 있어요. 본문에 적힌 productId 값이 틀렸기 때문에 요청 내용이 잘못됐다는 뜻의 400을 보내요. 2강의 연습 서버에 없는 상품을 주문했을 때도 400이 왔어요. 4로 시작하는 상태 코드는 요청을 보낸 쪽이 고쳐야 한다는 뜻이에요. 404를 받으면 주소의 번호를, 400을 받으면 본문의 값을 고쳐요.")

# 422 and 400
o = H("v422", P2, "422는 함수 실행 전에, 400은 함수 안에서 보내요")
o.append(nbox(96, 210, 250, 130, "요청", REQ, "POST /orders", None, fs=32))
o.append(arrow(356, 275, 436, 275, REQ, None, 5, 16))
o.append(nbox(446, 200, 470, 150, "OrderIn 검사", MDL, "FastAPI가 실행 (5강)", 1, fs=30))
o.append(arrow(926, 275, 1006, 275, GR, 2, 5, 16))
o.append(nbox(1016, 200, 470, 150, "create_order", SRV, "find_product, soldOut", 2, fs=30))
o.append(arrow(1496, 275, 1566, 275, GR, 3, 5, 16))
o.append(nbox(1576, 210, 248, 130, "201", GR, "주문 완료", 3, fs=40))
o.append(arrow(681, 360, 681, 430, RED, 1, 5, 16))
o.append(mono_chip(633, 440, "422", RED, fade(1), 30, fill=RED))
o.append(arrow(1251, 360, 1251, 430, RED, 2, 5, 16))
o.append(mono_chip(1203, 440, "400", RED, fade(2), 30, fill=RED))
rows = trows("final", 7, short_i) + trows("final", 4, short_i)
t4 = Term(96, 540, 1728, wrap(rows, 1728, 22), 22, "터미널 · 요청 보내기", fade(4))
o.append(t4.html())
o.append(t4.box(4, status_line(t4.lines, 0), "422 Unprocessable Content", RED))
o.append(t4.box(4, status_line(t4.lines, 1), "400 Bad Request", RED))
need("v422", "bottom", t4.top + t4.h, 1030)
W("v422", o, "4강과 5강에서 본 422는 이번에 만든 400보다 먼저 나와요. 요청이 오면 FastAPI가 본문을 OrderIn과 비교해요. qty가 0이면 1 이상이라는 규칙에 맞지 않아서 create_order를 호출하지 않고 422를 보내요. 형식이 맞으면 create_order가 실행되고, 상품이 없거나 품절이면 우리 코드가 400을 보내요. 그래서 422의 detail에는 FastAPI가 만든 영어 오류 목록이, 400의 detail에는 우리가 적은 한국어 문장이 들어 있어요. FastAPI는 products에 어떤 상품이 있는지 모르기 때문에, 상품이 있는지와 품절인지는 create_order에서 검사해야 해요.")

# 201
o = H("s201", P2, "주문 성공은 status_code=201로 알리기")
eb0 = ed(96, 236, 900, "body400", 53, 54, 28)
eb1 = ed(96, 520, 900, "s201", 53, 54, 28, attrs=fade(2))
o.append(sat_label(96, 196, "status_code를 적기 전", GRAY, size=24))
o.append(sat_label(96, 480, "status_code=201을 적은 뒤", GRAY, fade(2), 24))
o.append(eb0.html())
o.append(eb1.html())
o.append(eb1.boxw(3, 0, "status_code=201", RESP))
t0 = cterm(1040, 236, 784, "body400", 2, 21, keep=short_i)
t1 = cterm(1040, 520, 784, "s201", 0, 21, keep=short_i, attrs=fade(2))
o.append(t0.html())
o.append(t1.html())
o.append(t0.box(1, status_line(t0.lines), "200 OK", GRAY))
o.append(t1.box(3, status_line(t1.lines), "201 Created", RESP))
o.append(note(96, max(eb1.top + eb1.h, t1.top + t1.h) + 40, 1728, "데코레이터의 status_code는 성공했을 때만 써요. raise로 끝나면 HTTPException에 적은 상태 코드를 보내요.", INK, 28, fade(4)))
o.append(WHY("s201", "성공 상태 코드를 데코레이터에 적어 두면 함수에서는 반환할 값만 만들면 돼요.", 5))
need("s201", "bottom", max(eb1.top + eb1.h, t1.top + t1.h) + 40 + 44, 960)
W("s201", o, "2강에서 POST로 데이터를 새로 만들면 201 Created로 응답한다고 배웠어요. 경로 함수 위의 @app.post에 status_code=201을 추가하면 돼요. 같은 주문을 보냈을 때 추가하기 전에는 200 OK, 추가한 뒤에는 201 Created가 왔어요. 이 값은 함수가 return까지 실행됐을 때만 쓰여요. 함수 안에서 raise HTTPException이 실행되면 거기에 적은 400이나 404를 보내요. 2강의 연습 서버는 Location 헤더도 보냈지만, 이번에는 상태 코드만 맞춰요.")

# =====================================================================================================================
# Part 3: response models
# =====================================================================================================================
P3 = "3. 응답 모델로 응답 형식 정하기"

o = H("models", P3, "응답 형식을 클래스로 만들고 반환 타입에 적어요")
em = ed(96, 196, 760, "final", 16, 32, 24)
o.append(em.html())
o.append(em.tint(1, 0, 5, MDL, 0.2))
o.append(em.tint(1, 12, 5, MDL, 0.2))
o.append(em.tint(1, 7, 3, GRAY, 0.18))
o.append(tag(em.end(7) + 30, em.cy(7), "5강에서 만든 요청 모델", lt(GRAY), 1, 22))
DEFS = ["# 1강", "def total(price: int, qty: int) -> int:", "", "# 6강", "def read_products(maxPrice: int | None = None) -> list[Product]:",
        "def read_product(product_id: int) -> Product:", "def read_orders() -> list[Order]:", "def create_order(order: OrderIn) -> Order:"]
mc = mcard(920, 196, 904, DEFS, 21, "함수마다 적은 반환 타입", attrs=fade(2))
o.append(mc.html())
o.append(mc.mark(2, 1, "-> int", GRAY, alpha=0.3))
for k, tt in ((4, "-> list[Product]"), (5, "-> Product"), (6, "-> list[Order]"), (7, "-> Order")):
    o.append(mc.mark(3, k, tt, MDL, alpha=0.28))
need("models", "card", max(tw(l, 21) for l in DEFS) + 60, 904)
o.append(note(920, mc.top + mc.h + 30, 904, "list[Product]는 Product가 여러 개 들어 있는 리스트예요. 1강의 list[str]와 표기가 같아요.", INK, 26, fade(4)))
o.append(WHY("models", "응답 형식을 적어 두면 FastAPI가 보내기 전에 검사하고 /docs에도 표시해요.", 5))
need("models", "bottom", max(em.top + em.h, mc.top + mc.h + 30 + 80), 960)
W("models", o, "이번에는 성공했을 때 보내는 응답의 형식을 정해요. 5강에서 주문 요청의 형식을 OrderIn 클래스로 적은 것처럼 응답도 클래스로 적어요. 상품에는 id, name, price, soldOut 필드가 있어서 class Product를, 주문에는 id, productId, qty, status 필드가 있어서 class Order를 만들어요. 그다음 경로 함수의 반환 타입에 클래스 이름을 적어요. 1강에서 -> int를 적었던 자리예요. 상품 하나를 반환하는 함수에는 Product를, 여러 개를 반환하는 함수에는 list[Product]를 적어요. 데코레이터에 response_model= 인자로 적는 방법도 있지만 이 강의에서는 반환 타입만 써요.")

# in and out
o = H("in_out", P3, "OrderIn은 요청 모델, Order는 응답 모델")
reqb = '{"productId": 1, "qty": 2}'
rq = jcard(96, 250, 470, [reqb], 26, "요청 본문", REQ)
o.append(rq.html())
o.append(arrow(576, 320, 626, 320, REQ, None, 5, 16))
ei = ed(636, 220, 660, "final", 23, 25, 22, lh=1.8)
o.append(ei.html())
o.append(sat_label(636, 186, "요청 모델", MDL, size=22))
o.append(arrow(1306, 320, 1356, 320, GR, 1, 5, 16))
o.append(nbox(1366, 236, 458, 170, "create_order", SRV, "id와 status를 추가", 1, fs=30))
o.append(arrow(1595, 416, 1595, 520, GR, 2, 5, 16))
eo = ed(1164, 580, 660, "final", 28, 32, 28, attrs=fade(2), lh=1.6)
o.append(eo.html())
o.append(sat_label(1164, 546, "응답 모델", MDL, fade(2), 22))
o.append(eo.tint(3, 1, 1, MDL, 0.25))
o.append(eo.tint(3, 4, 1, MDL, 0.25))
resb = body_of("final", 6)
rs = jcard(96, 640, 900, [resb], 26, "응답 본문 · 201 Created", RESP, attrs=fade(4))
o.append(rs.html())
o.append(arrow(1154, 710, 1006, 710, RESP, 4, 5, 16, dash=True))
o.append(rs.mark(4, 0, '"id":1', MDL))
o.append(rs.mark(4, 0, '"status":"접수"', MDL))
o.append(tag(96, rs.top + rs.h + 40, "id와 status는 서버가 정하는 값이라 응답 모델에만 있어요", MDL, 4, 26, lead=False))
o.append(tag(636, ei.top + ei.h + 40, "수량 1~10 규칙은 요청에서만 검사해요", MDL, 3, 24, lead=False))
need("in_out", "json", tw(resb, 26) + 60, 900)
W("in_out", o, "주문 하나를 따라가며 두 모델을 비교해요. 요청 본문에는 productId와 qty가 있고, FastAPI가 OrderIn으로 검사해요. 수량이 1부터 10까지인지도 이때 확인해요. create_order는 여기에 주문 번호 id와 처리 상태 status를 추가해서 반환해요. 그래서 응답 모델 Order의 필드는 네 개예요. 주문 번호와 상태를 고객이 정하면 안 되기 때문에 OrderIn에는 id와 status를 넣지 않았어요. 요청과 응답에 필요한 필드가 달라서 클래스도 두 개로 나눴어요.")

# three jobs
o = H("jobs", P3, "응답 모델이 하는 세 가지 일")
JOBS = [("1", "문서", "/docs에 응답 형식이 표시돼요", "화면 개발자가 서버 코드를 열지 않고도 필드를 확인해요"),
        ("2", "제외", "모델에 없는 필드는 응답에서 빠져요", "관리자 메모 같은 내부 정보가 고객에게 나가지 않아요"),
        ("3", "검사", "형식이 틀리면 값 대신 500을 보내요", "가격이 빠진 상품이 화면까지 가지 않아요")]
rows_ = "".join(f'<div{DIM("jobs")} style="height:200px;display:flex;flex-direction:row;align-items:center;gap:40px;border-top:2px solid {LINE}">'
                + p(f"width:90px;flex:none;font-size:80px;font-weight:900;color:{MDL}", n)
                + p(f"width:220px;flex:none;font-size:46px;font-weight:900;color:{INK}", e(t_))
                + f'<div style="display:flex;flex-direction:column;gap:10px">' + p(f"font-size:34px;font-weight:700;color:{INK}", e(a_)) + p(f"font-size:28px;color:{SUB}", e(b_)) + '</div></div>'
                for n, t_, a_, b_ in JOBS)
o.append(f'<div{STAGGER(1, 160)} style="position:absolute;left:96px;top:220px;width:1728px;display:flex;flex-direction:column">' + rows_ + '</div>')
o.append(caption(880, "17쪽부터 19쪽까지 한 가지씩 실행해서 확인해요", 2, SUB, 28))
W("jobs", o, "반환 타입에 응답 모델을 적으면 FastAPI가 세 가지 일을 해요. 먼저 openapi.json과 /docs에 응답 형식을 적어요. 요청을 처리할 때는 반환한 딕셔너리에 모델에 없는 키가 있으면 빼고 보내요. 반환한 값이 모델과 맞지 않으면 그 값을 보내지 않고 500으로 응답해요.")

# /docs (reconstruction)
o = H("docs", P3, "/docs에 Product의 필드가 표시돼요")
OA_S = RES["openapi"]["start"]["paths"]["/products/{product_id}"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]
OA_F = RES["openapi"]["final"]["paths"]["/products/{product_id}"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]
c5 = jcard(96, 196, 760, ['"schema": ' + _json.dumps(OA_S)], 24, "5강 · openapi.json의 GET /products/{product_id} 200", LINE)
c6 = jcard(96, 196 + c5.h + 40, 760, ['"schema": {', '  "$ref": "' + OA_F["$ref"] + '"', "}"], 24, "6강 · 같은 위치", MDL, attrs=fade(1))
o.append(c5.html())
o.append(c6.html())
o.append(c6.mark(1, 1, "Product", MDL, alpha=0.3))
MS = RES["openapi"]["final"]["components"]["schemas"]["Product"]
EX = {"integer": "0", "string": '"string"', "boolean": "true"}
ex_lines = ["{"] + [f'  "{k}": {EX[v["type"]]}' + ("," if n < len(MS["properties"]) - 1 else "") for n, (k, v) in enumerate(MS["properties"].items())] + ["}"]
SX, SY_, SWD = 920, 196, 904
sw_ = [f'<div{rise(2)} style="position:absolute;left:{SX}px;top:{SY_}px;width:{SWD}px;height:760px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid #D8DCE3;overflow:hidden">',
       f'<div style="height:64px;display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 20px;background:#EBF3FB;border-bottom:2px solid #61AFFE">'
       + p(f"padding:4px 14px;border-radius:6px;background:#61AFFE;font-family:{SANS};font-size:22px;font-weight:700;color:#FFFFFF", "GET")
       + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:#3B4151", e("/products/{product_id}")) + p(f"font-family:{SANS};font-size:22px;color:#3B4151", "Read Product") + '</div>',
       p(f"margin:22px 24px 6px;font-family:{SANS};font-size:26px;font-weight:700;color:#3B4151", "Responses"),
       f'<div style="margin:0 24px;height:48px;display:flex;flex-direction:row;align-items:center;gap:60px;border-bottom:2px solid #D8DCE3">'
       + p(f"font-family:{SANS};font-size:20px;font-weight:700;color:#3B4151", "Code") + p(f"font-family:{SANS};font-size:20px;font-weight:700;color:#3B4151", "Description") + '</div>',
       f'<div style="margin:16px 24px 0;display:flex;flex-direction:row;gap:72px">' + p(f"font-family:{SANS};font-size:24px;color:#3B4151", "200")
       + f'<div style="display:flex;flex-direction:column;gap:10px">' + p(f"font-family:{SANS};font-size:22px;color:#3B4151", "Successful Response")
       + p(f"font-family:{SANS};font-size:20px;font-weight:700;color:#3B4151", "Example Value")
       + f'<div id="docs-ex" style="width:560px;padding:16px 20px;box-sizing:border-box;border-radius:8px;background:#333333">'
       + "".join(p(f"font-family:{MONO};font-size:22px;line-height:1.5;color:#FFFFFF;white-space:pre", e(l)) for l in ex_lines) + '</div></div></div>',
       f'<div style="margin:20px 24px 0;display:flex;flex-direction:row;gap:72px">' + p(f"font-family:{SANS};font-size:24px;color:#3B4151", "422")
       + p(f"font-family:{SANS};font-size:22px;color:#3B4151", "Validation Error") + '</div>',
       p(f"margin:30px 24px 10px;font-family:{SANS};font-size:26px;font-weight:700;color:#3B4151", "Schemas"),
       f'<div style="margin:0 24px;display:flex;flex-direction:row;flex-wrap:wrap;gap:12px">'
       + "".join(p(f"padding:6px 14px;border-radius:8px;border:2px solid {'#8B5A2B' if n in ('Product', 'Order') else '#D8DCE3'};font-family:{MONO};font-size:20px;color:#3B4151", e(n)) for n in RES["openapi"]["final"]["components"]["schemas"]) + '</div>',
       '</div>']
o += sw_
o.append(p(f"position:absolute;left:{SX + SWD - 170}px;top:{SY_ + 76}px;font-size:20px;font-weight:700;color:{GRAY}", "재구성 그림", fade(2)))
o.append(spot(3, target="docs-ex", pad=14))
o.append(spot_off(4))
o.append(note(96, c6.top + c6.h + 40, 760, "\"schema\": {}는 정해진 형식이 없다는 뜻이에요. 그래서 5강의 /docs에서는 필드를 확인할 수 없었어요.", SUB, 24, fade(4)))
need("docs", "schemas", sum(tw(n, 20) + 28 + 12 for n in RES["openapi"]["final"]["components"]["schemas"]), SWD - 48)
W("docs", o, "/docs 화면은 FastAPI가 만든 openapi.json을 읽어서 그려요. 5강 코드의 openapi.json을 보면 GET /products/{product_id}의 200 응답 schema가 빈 중괄호예요. 형식이 정해지지 않았다는 뜻이라 /docs를 봐도 어떤 필드가 오는지 알 수 없었어요. 반환 타입에 Product를 적으면 schema가 Product를 가리키고, /docs의 Example Value에 id, name, price, soldOut이 나와요. 숫자는 0, 문자열은 string, 불리언은 true로 채운 예시예요. 아래 Schemas 목록에도 Product와 Order가 생기고, POST /orders의 성공 응답은 201로 바뀌어요. raise로 보내는 404는 문서에 자동으로 표시되지 않아요. 왼쪽은 실제 openapi.json에서 옮긴 내용이고, 오른쪽은 그 내용으로 /docs 화면을 다시 그린 재구성 그림이에요.")

# leaving out keys
o = H("filter", P3, "모델에 없는 필드는 응답에서 빠져요")
emm = ed(96, 196, 1728, "memo_yes", 7, 7, 26)
o.append(emm.html())
o.append(emm.boxw(1, 0, '"memo": "노트 발주하기"', OR))
o.append(tag(emm.word(0, '"memo"')[0] - 3, emm.top + emm.h + 30, "관리자만 볼 메모를 추가했어요", OR, 1, 24, lead=False))
o.append(sat_label(96, 410, "반환 타입이 없을 때", GRAY, fade(2), 24))
ta = cterm(96, 446, 1728, "memo_no", 0, 24, attrs=fade(2))
o.append(ta.html())
o.append(ta.box(2, 1, '"memo":"노트 발주하기"', RED))
o.append(sat_label(96, ta.top + ta.h + 30, "-> Product를 적었을 때", MDL, fade(3), 24))
tb_ = cterm(96, ta.top + ta.h + 66, 1728, "memo_yes", 0, 24, attrs=fade(3))
o.append(tb_.html())
xe = tb_.xs(1, tb_.lines[1][1])
o.append(tag(xe + 40, tb_.y(1), "memo가 빠졌어요", lt(MDL), 3, 26))
o.append(caption(tb_.top + tb_.h + 36, "class Product에 적은 id, name, price, soldOut만 응답에 들어가요", 4, MDL, 28))
need("filter", "bottom", tb_.top + tb_.h + 36 + 44, 1030)
W("filter", o, "1번 스프링노트에 관리자만 볼 memo를 추가했어요. 공급처에 노트를 더 주문해야 한다는 메모예요. 반환 타입이 없으면 반환한 딕셔너리가 그대로 나가서 고객도 memo를 보게 돼요. -> Product를 적으면 같은 딕셔너리를 반환해도 memo가 빠져요. FastAPI가 Product에 적힌 필드 네 개만 골라 보내기 때문이에요. 상품 목록도 반환 타입이 list[Product]라서 memo가 나가지 않아요. 나중에 데이터베이스에서 조회한 행에 원가나 직원 메모가 있어도, 응답 모델에 없는 필드는 응답에 들어가지 않아요. 확인이 끝나면 memo를 지우세요.")

# the 500 check
o = H("check500", P3, "반환한 값이 모델과 다르면 500, 원인은 서버 로그에")
ep = ed(96, 196, 1728, "prise", 9, 9, 26)
o.append(ep.html())
o.append(ep.boxw(1, 0, '"prise"', RED))
o.append(tag(ep.cx(0, ep.lines[0]) + 40, ep.cy(0), "price를 prise로 잘못 적었어요", lt(RED), 1, 24))
t5 = cterm(96, ep.top + ep.h + 36, 720, "prise", 0, 22, attrs=fade(2), lh=1.75)
o.append(t5.html())
o.append(t5.box(2, status_line(t5.lines), "500 Internal Server Error", RED))
lg = lterm(860, ep.top + ep.h + 36, 964, tb_short(slog("prise", 0)), 19, attrs=fade(3), lh=1.8)
o.append(lg.html())
i_v = lg.find("ResponseValidationError")
o.append(lg.box(4, i_v, "ResponseValidationError", RED))
i_l = lg.find("'loc'")
o.append(lg.box(4, i_l, "('response', 'price')", OR))
i_f = lg.find("main.py")
o.append(lg.under(5, i_f, "line 54, in read_product", OR))
o.append(caption(max(t5.top + t5.h, lg.top + lg.h) + 30, "응답에는 이유가 없어요. 서버 로그를 읽고 서버 코드를 고쳐요", 5, INK, 28))
need("check500", "bottom", max(t5.top + t5.h, lg.top + lg.h) + 30 + 44, 1030)
W("check500", o, "3번 필통의 price를 prise로 잘못 적었어요. 파이썬은 딕셔너리의 키 이름을 검사하지 않아서 서버는 정상으로 실행돼요. 그런데 3번 상품을 요청하면 500 Internal Server Error가 와요. Product에는 price가 꼭 있어야 하는데 반환한 값에 없어서, FastAPI가 상품 대신 500을 보낸 거예요. 요청한 쪽은 이유를 알 수 없고, 서버 터미널에만 ResponseValidationError가 출력돼요. loc의 response와 price는 응답에 price 필드가 없다는 뜻이고, 그 아래에 우리 코드의 위치인 main.py 54번째 줄 read_product가 나와요. 5강의 422는 요청을 보낸 쪽이 고쳐야 했지만, 이 오류는 서버 코드를 고쳐야 해서 5로 시작해요. 상품 목록 /products도 같은 이유로 500이 되고, 이때는 loc에 2가 함께 나와요. 목록에서 인덱스 2, 그러니까 세 번째 상품이 틀렸다는 뜻이에요. 서버 로그에서 라이브러리 내부의 줄은 줄였어요.")
