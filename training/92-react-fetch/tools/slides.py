# Slides of deck 92, cover to part 2. Run through gen.py, which defines the helpers.
JSON_DEF = ['[', '  { "id": 1, "name": "아메리카노", "price": 4500, "soldOut": false },', '  { "id": 2, "name": "라떼", "price": 5000, "soldOut": true },',
            '  { "id": 3, "name": "모카", "price": 5500, "soldOut": false },', '  { "id": 4, "name": "녹차", "price": 4800, "soldOut": false }', ']']
JSON_PRICE = [l.replace("4500", "4300") for l in JSON_DEF]
JSON_NEW = JSON_DEF[:-2] + [JSON_DEF[-2] + ","] + ['  { "id": 5, "name": "딸기라떼", "price": 6000, "soldOut": false }', ']']
SRV = " 서버 요청 줄과 브라우저 화면은 파이썬 서버(uv run python -m http.server 8000)와 npm run dev를 실제로 켜고 Chromium으로 찍은 값이에요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
NODEN = " 출력은 Node 26.14.0에서 node main.js를 실제로 실행한 결과예요."
PYN = " 출력은 uv 0.11과 Python 3.13으로 실제로 켠 결과예요."
CW = "#F6F5F1"   # slide ground


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    """One line under the focal object (say it once: the notes carry the rest)."""
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22, w=None):
    """A small pill that travels along a path (the player moves it; it is drawn at the path's end)."""
    ws = f"width:{w}px;" if w else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None):
    """A numbered step disc placed on a diagram node."""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def code_card(x, y, w, lines, fs=34, attrs="", tid=None, title="main.js", lang="JS", path=None):
    """A dark editor box whose lines are given as HTML (for code morphs). Returns (html, height, line center)."""
    lh = fs * 1.55
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    idt = f' id="{tid}"' if tid else ""
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:36px;font-family:{MONO};font-size:{fs}px;white-space:pre;color:{SY["punc"]}"><span style="white-space:pre">{l or "&#160;"}</span></div>' for l in lines)
    tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
           f'<div style="height:{ED_TABH - 8}px;min-width:280px;box-sizing:border-box;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
           + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3E9FD6", lang) + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(title)) + '</div>'
           + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(path or "")) + '</div>')
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def tt(s_, fs):
    """Terminal text width (JetBrains Mono renders about 0.585 em per ASCII letter here)."""
    return tw(s_, fs) * 0.976


def tmark(html_, needle, order, color, nth=0, alpha=0.38):
    """Wraps the nth match of needle inside a terminal/code html string in a MARK span (the tint fades in on its step)."""
    esc = e(needle).replace(" ", "&#160;")
    idx, start = -1, 0
    hits = []
    while True:
        idx = html_.find(esc, start)
        if idx < 0:
            break
        hits.append(idx)
        start = idx + 1
    i = hits[nth]
    c = color.lstrip("#")
    rgba = f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{alpha})"
    span = f'<span{MARK(order)} style="background:{rgba};border-radius:6px;box-shadow:0 0 0 3px {color}">{esc}</span>'
    return html_[:i] + span + html_[i + len(esc):]


def S(c, t):
    return f'<span style="color:{SY[c]}">{e(t)}</span>'


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 13강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">서버에서<br>데이터 불러오기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">메뉴는 서버의 파일에 두고<br>앱은 fetch로 받아 와요</p>']
cov.append(nbox(1180, 190, 560, 130, "React 앱", "#7FA6F2", "localhost:5173", 2, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(1180, 560, 560, 130, "파이썬 서버", "#5BC48A", "localhost:8000", 2, fill="#252C3A", subc="#C9D2E3"))
cov.append(arrow(1330, 560, 1330, 330, "#E79A2C", 3, 5, 20, dash=True))
cov.append(svgpath("cov-up", "M1330,560 L1330,445"))
cov.append(arrow(1460, 330, 1460, 556, "#7FA6F2", 3, 5, 20))
cov.append(p(f"position:absolute;left:1230px;top:420px;width:200px;padding:8px 0;border-radius:12px;background:#2AA7A0;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "menus.json", PATH(4, "cov-up", 1400)))
cov.append(p(f"position:absolute;left:1180px;top:760px;width:560px;text-align:center;font-family:{MONO};font-size:26px;color:#8D97AA", 'fetch("/api/menus.json")', fade(3)))
W("cover", cov, "오늘은 메뉴를 코드 밖의 파일로 빼고, React 앱이 서버에서 받아 오는 방법을 배워요. 10강까지는 메뉴를 menu.ts 안에 적어 뒀어요. 이번에는 파이썬으로 간단한 서버를 켜서 menus.json을 내려 주고, 앱이 fetch로 그 파일을 불러와요. 포트가 달라서 생기는 CORS는 한 장으로만 보고, 자세한 건 백엔드에서 배워요. 느릴 때와 서버가 꺼졌을 때의 화면은 다음 챕터예요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: menus move to a server
# =====================================================================================================================
P1 = "1. 메뉴를 서버로"

# why: the same menu typed into two apps, only one of them fixed
o = [sec("why")] + head(P1, "메뉴를 앱마다 적어 두면, 고친 앱만 4300원이에요")
o.append(p(f"position:absolute;left:96px;top:196px;width:760px;box-sizing:border-box;padding:22px 28px;border-radius:20px 20px 20px 6px;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE;font-size:30px;line-height:1.45;color:{INK}",
           f'<span style="display:block;font-size:22px;font-weight:700;color:{GRAY};margin-bottom:6px">사장님</span>아메리카노를 4300원으로 바꿔 주세요'))
ew = ed("base_price", "data/menu.ts", a=8, b=14, top=380, w=760, fs=22)
o.append(ew.html())
o.append(ew.tint(1, 0, 1, FETC, 0.34))
o.append(tag(96, ew.top + ew.h + 34, "주문 앱의 menu.ts만 고쳤어요", FETC, 1, 28, lead=False))
o.append(p(f"position:absolute;left:96px;top:{ew.top + ew.h + 92}px;width:760px;font-size:26px;line-height:1.5;color:{SUB}", "키오스크 앱에도 같은 menu.ts가 하나 더 있어요", fade(2)))
BW_, BH_ = 450, 560
ba = Browser(900, 250, BW_, "base_price", h_css=BH_, y0=0)
bk = Browser(1374, 250, BW_, "base", h_css=BH_, y0=0, tid="kiosk")
o.append(sat_label(900, 200, "주문 앱", BRW, "", 28))
o.append(sat_label(1374, 200, "매장 키오스크", GRAY, "", 28))
o.append(ba.html())
o.append(bk.html())
pr = lambda shot: next(x for x in dom(shot)["p"] if x["text"].endswith("원"))
o.append(box(1, *ba.rect(pr("base_price")["rect"], 6), PYC, 5, 10))
o.append(box(3, *bk.rect(pr("base")["rect"], 6), RED, 5, 10))
o.append(shake(3, "kiosk"))
o.append(caption(890, "같은 메뉴를 두 곳에 적으면, 고칠 때마다 둘 다 찾아 고쳐야 해요", 4))
W("why", o, "메뉴를 앱 코드 안에 적어 두면 생기는 일이에요. 우리 카페에 손님용 주문 앱과 매장 키오스크가 있고, 둘 다 menu.ts를 하나씩 들고 있다고 해 봐요. 사장님이 아메리카노를 4300원으로 바꿔 달라고 해서 주문 앱의 menu.ts만 고쳤어요. 주문 앱은 4300원인데 키오스크는 아직 4500원이에요. 메뉴가 늘고 앱이 늘수록 이런 일이 잦아져요. 그리고 고칠 때마다 코드를 아는 사람이 앱을 열어야 해요." + SHOT + " 키오스크 화면은 menu.ts를 고치기 전의 같은 앱을 찍은 그림이에요." + PRET)

# why2: one file, both apps ask for it
o = [sec("why2")] + head(P1, "메뉴를 서버의 파일 하나로 빼면, 두 앱이 같은 메뉴를 받아요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "지금"))
for k, nm in enumerate(["주문 앱", "키오스크"]):
    y = 260 + k * 320
    o.append(nbox(96, y, 560, 270, nm, GRAY, None, None, fs=32))
    o.append(p(f"position:absolute;left:196px;top:{y + 180}px;width:360px;padding:10px 0;border-radius:12px;border:3px dashed {GRAY};text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{GRAY}", "data/menu.ts"))
o.append(p(f"position:absolute;left:96px;top:880px;width:560px;font-size:26px;color:{SUB}", "메뉴가 앱마다 하나씩, 두 벌이에요"))
o.append(f'<div style="position:absolute;left:760px;top:200px;width:2px;height:740px;background:{LINE}"></div>')
o.append(p(f"position:absolute;left:864px;top:196px;font-size:30px;font-weight:900;color:{FETC}", "오늘부터", fade(1)))
for k, nm in enumerate(["주문 앱", "키오스크"]):
    o.append(nbox(864, 260 + k * 320, 400, 270, nm, BRW, None, 1, fs=32))
o.append(nbox(1464, 380, 360, 300, "cafe-server", PYC, None, 2, fs=30))
o.append(p(f"position:absolute;left:1504px;top:592px;width:280px;padding:12px 0;border-radius:12px;background:{FILEC};text-align:center;font-family:{MONO};font-size:28px;font-weight:700;color:#FFFFFF", "menus.json", fade(2)))
for k in range(2):
    yc = 260 + k * 320 + 135
    o.append(arrow(1270, yc - 30, 1456, 500 - 40 + k * 80 - 20, FETC, 3, 5, 20, wipe=True))
    o.append(arrow(1456, 500 + k * 80 + 10, 1270, yc + 30, FETC, 4, 5, 20, dash=True, wipe=True))
o.append(label(1362, 330, "주세요", FETC, 3, 24, mono=False))
o.append(label(1362, 840, "여기요", FETC, 4, 24, mono=False))
o.append(caption(880, "menus.json 한 곳만 고치면 두 앱 모두 새 메뉴를 받아요", 5, x=864, w=960, size=28))
o.append(why("데이터를 코드와 따로 두면, 코드를 몰라도 메뉴를 고치고 앱 여러 개가 같은 값을 써요.", 6))
W("why2", o, "메뉴를 앱 밖의 파일로 빼요. 왼쪽이 지금이에요. 앱마다 menu.ts가 하나씩 있어서 메뉴가 두 벌이에요. 오른쪽이 오늘 만들 모양이에요. 메뉴는 서버의 menus.json 한 곳에만 두고, 두 앱은 필요할 때 서버에 달라고 해서 받아 와요. 메뉴 파일만 고치면 두 앱 모두 새 메뉴를 받아요. 오늘 실습은 주문 앱 하나로 해요.")

# big picture: the request travels right, the answer comes back
o = [sec("big")] + head(P1, "브라우저가 Vite에 묻고, Vite가 파이썬 서버에 넘겨요")
NY, NH, NW = 300, 200, 300
nodes = [(96, "브라우저", "앱 · :5173", BRW), (572, "Vite", "개발 서버 · :5173", VITE), (1048, "파이썬 서버", ":8000", PYC), (1524, "menus.json", "api 폴더 안", FILEC)]
for k, (x, t_, s_, c) in enumerate(nodes):
    o.append(nbox(x, NY, NW, NH, t_, c, s_, None, fs=34))
for k in range(3):
    x1, x2 = nodes[k][0] + NW, nodes[k + 1][0]
    o.append(arrow(x1 + 6, NY + 70, x2 - 6, NY + 70, FETC, 1, 5, 20))
    o.append(arrow(x2 - 6, NY + 140, x1 + 6, NY + 140, GRAY, 2, 5, 20, dash=True))
o.append(svgpath("big-go", f"M{96 + NW // 2},{NY + 70} L{1524 - 44},{NY + 70}"))
o.append(svgpath("big-back", f"M{1524 + 60},{NY + 140} L{96 + NW + 76},{NY + 140}"))
o.append(dot(1524 - 44, NY + 70, "요청", FETC, PATH(1, "big-go", 1800)))
o.append(dot(96 + NW + 76, NY + 140, "메뉴 4개", FILEC, PATH(2, "big-back", 1800)))
# how each part sees the address
SEE = [('fetch("/api/menus.json")', BRW), ("/api로 시작하면 넘겨요", VITE), ("GET /api/menus.json", PYC), ("파일 내용 그대로", FILEC)]
for k, (t_, c) in enumerate(SEE):
    x = nodes[k][0]
    o.append(p(f"position:absolute;left:{x}px;top:{NY + NH + 24}px;width:{NW}px;text-align:center;font-family:{MONO if k != 1 and k != 3 else SANS};font-size:{20 if k == 0 else 22}px;font-weight:700;color:{c};word-break:keep-all", e(t_), fade(3)))
# today's four steps, pinned on the node each one touches
STEPS = [(3, "파이썬 서버를 켜요", PYC, 2), (2, "fetch로 불러요", FETC, 0), (3, "useEffect에서 불러요", BRW, 0), (4, "proxy로 이어요", VITE, 1)]
o.append(p(f"position:absolute;left:96px;top:660px;font-size:30px;font-weight:900;color:{INK}", "오늘 할 일", fade(4)))
for k, (_, t_, c, node) in enumerate(STEPS):
    x = 96 + k * 440
    o.append(f'<div{rise(5 + k)} style="position:absolute;left:{x}px;top:720px;width:410px;height:120px;display:flex;flex-direction:row;align-items:center;gap:18px;border-top:4px solid {c}">'
             + p(f"width:52px;height:52px;flex:none;border-radius:50%;background:{c};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(k + 1))
             + p(f"font-size:30px;font-weight:700;color:{INK};line-height:1.3;word-break:keep-all", t_) + '</div>')
    same = sum(1 for kk in range(k) if STEPS[kk][3] == node)
    nx = nodes[node][0] + NW - 30 - same * 64
    o.append(badge(nx, NY - 26, k + 1, c, 5 + k))
o.append(caption(880, "요청은 오른쪽으로 가고, 메뉴는 같은 길로 돌아와요", 9, SUB, 28))
W("big", o, "오늘의 큰 그림이에요. 브라우저에서 앱이 /api/menus.json을 불러요. 이 요청은 먼저 앱을 띄운 Vite 개발 서버로 가요. Vite는 주소가 /api로 시작하는 걸 보고 8000번에서 켜 둔 파이썬 서버에 넘겨요. 파이썬 서버는 api 폴더의 menus.json을 찾아 내용을 돌려줘요. 답은 왔던 길로 되돌아가서 앱이 받아요. 오늘은 이 길을 네 걸음으로 만들어요. 파이썬 서버를 켜고, fetch로 불러 보고, useEffect에 넣고, 마지막으로 proxy로 Vite와 파이썬 서버를 이어요. 노드 위의 번호가 그 걸음이 손대는 곳이에요.")

# python server
o = [sec("pyserver")] + head(P1, "폴더에 menus.json을 두고, 서버를 한 줄로 켜요")
ex, ys, exh = explorer(96, 196, 560, [(0, "cafe-server", "open", None, ""), (1, "api", "open", None, ""), (2, "menus.json", "file", FILEC, fade(1))], 32, "CAFE-SERVER")
o.append(ex)
tm, th, tly = term(700, 196, 1124, [("cmd", "cd ~/cafe-server"), ("cmd", "uv run python -m http.server 8000"),
                                    ("out", "Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/) ...")], 27, "터미널 · cafe-server")
o.append(tmark(tm, "8000", 2, FETC, 0))
o.append(tag(700, tly(2) + 74, "8000은 이 서버의 문 번호(포트)예요", FETC, 2, 28, lead=False))
o.append(spot(3, 712, tly(2) - 22, 1100, 44, pad=8, dim=0.45))
o.append(spot_off(4))
o.append(sat_label(96, 196 + exh + 40, "주소창에 localhost:8000만 쳐도 폴더가 보여요", PYC, fade(4), 26))
bd = Browser(96, 196 + exh + 90, 880, "py_dir", url="localhost:8000", h_css=140)
o.append(bd.html().replace('<div style="position:absolute', f'<div{fade(4)} style="position:absolute', 1))
o.append(p(f"position:absolute;left:1040px;top:{196 + exh + 90}px;font-size:26px;font-weight:700;color:{SUB}", "끌 때는 이 터미널에서", fade(5)))
o.append(keys(5, 1040, 196 + exh + 140, "Ctrl+C", 30))
o.append(p(f"position:absolute;left:1040px;top:{196 + exh + 240}px;width:780px;font-size:26px;line-height:1.5;color:{SUB}", "서버가 도는 동안 이 터미널은 닫지 않고 둬요", fade(5)))
o.append(why("파이썬에 들어 있는 http.server로 폴더를 그대로 주소로 열어요. 설치할 것도 코드도 없어요.", 6))
W("pyserver", o, "파이썬 서버는 한 줄이면 켜져요. cafe-server 폴더 안에 api 폴더를 만들고 그 안에 menus.json을 둬요. 터미널에서 그 폴더로 가서 uv run python -m http.server 8000을 쳐요. Serving HTTP on 0.0.0.0 port 8000이 나오면 켜진 거예요. 8000은 포트라고 부르는 서버의 문 번호예요. 주소창에 localhost:8000만 쳐도 폴더 목록이 보여요. Docker와 데이터베이스 3강의 nginx가 폴더의 파일을 그대로 내주던 것과 같은 일이에요. 이 터미널은 서버가 도는 동안 닫지 않고, 끌 때는 그 터미널에서 Ctrl+C를 눌러요." + PYN + SRV)

# the file in the browser
o = [sec("pyjson")] + head(P1, "브라우저로 주소를 열면 파일 내용이 그대로 와요")
ej = Ed(96, 196, 820, JSON_DEF, fname="menus.json", fs=21, start=1, path="cafe-server › api › menus.json", lang="JSON")
o.append(ej.html())
bj = Browser(960, 196, 864, "py_json", url="localhost:8000/api/menus.json", h_css=126, y0=2)
o.append(bj.html().replace('<div style="position:absolute', f'<div{fade(1)} style="position:absolute', 1))
# the same line on both sides
jy = bj.pt(0, 58)[1]
o.append(ej.tint(2, 1, 1, FILEC, 0.36))
o.append(box(2, 960 + 8, jy - 16, 856, 32, FILEC, 4, 8))
o.append(link(2, ej.end(1) + 6, ej.cy(1), 968, jy, FILEC, 4))
sj = SH["py_json"]["server"][0]
tm, th, tly = term(96, 520, 1728, [("cmd", "uv run python -m http.server 8000"), ("out", "Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/) ..."), ("ok", sj)], 26, "터미널 · cafe-server", fade(3))
o.append(tmark(tmark(tm, "GET", 4, BRW, 0), "200 -", 4, PYC, -1))
o.append(tag(96, tly(2) + 80, "GET은 \"가져갈게요\", 200은 \"잘 보냈어요\"예요. 요청이 올 때마다 한 줄씩 찍혀요", SUB, 4, 26, lead=False))
o.append(caption(860, "앱도 이 주소로 같은 내용을 받아 와요", 5))
W("pyjson", o, "서버를 켰으니 브라우저로 먼저 열어 봐요. 주소창에 localhost:8000/api/menus.json을 치면 파일 내용이 그대로 보여요. 왼쪽 파일의 한 줄이 브라우저에도 같은 줄로 와요. menus.json은 자바스크립트 7강에서 배운 JSON이고, 메뉴 하나가 객체 하나인 배열이에요. 서버를 켠 터미널에는 요청이 올 때마다 한 줄이 찍혀요. GET은 가져가겠다는 요청이고 200은 성공이라는 번호예요. 앱도 이 주소로 같은 내용을 받아 와요." + SRV)

# =====================================================================================================================
# Part 2: fetch and async/await in Node
# =====================================================================================================================
P2 = "2. fetch와 async/await"
o = [sec("fetch1")] + head(P2, "fetch는 주소를 부르고, 답이 오면 Response를 줘요")
n1 = NR["n1"]
en = Ed(96, 196, 1180, n1["code"].rstrip("\n").split("\n"), fname="main.js", fs=30, start=1, path="js-basics › main.js", lang="JS")
o.append(en.html())
i_f, i_s = en.find("await fetch"), en.find("res.status")
o.append(en.lsp(1, i_f))
o.append(en.boxw(1, i_f, 'fetch("http://localhost:8000/api/menus.json")', FETC))
o.append(tag(1320, en.cy(i_f), "주소를 불러요. await로 답이 올 때까지 기다려요", FETC, 1, 28, w=500))
o.append(en.lsp(2, i_s))
o.append(tag(1320, en.cy(i_s) + 60, "서버가 준 번호와, 그 번호가 200번대인지", PYC, 2, 28, w=500))
o.append(lspot_off(3))
tm, th, tly = term(96, en.top + en.h + 40, 1180, [("cmd", "node main.js"), ("ok", n1["out"])], 40, "터미널 · js-basics", fade(3))
o.append(tmark(tm, n1["out"], 3, PYC, -1))
o.append(tag(96 + 24 + tt(n1["out"], 40) + 50, tly(1), "200은 성공, ok는 true", PYC, 3, 32))
o.append(why("fetch는 브라우저와 Node에 들어 있어서 설치하지 않아요. 답이 오기까지 시간이 걸려서 Promise를 줘요.", 4))
W("fetch1", o, "fetch는 주소를 불러서 서버의 답을 받는 함수예요. 자바스크립트 12강에서 배운 대로 답이 올 때까지 시간이 걸려서 Promise를 돌려줘요. 그래서 앞에 await를 붙이고, await를 쓰는 함수는 async로 만들어요. 먼저 브라우저 없이 node main.js로 불러 봐요. res.status는 서버가 준 번호이고, res.ok는 그 번호가 200번대인지를 알려 줘요. 200 true가 나오면 잘 받은 거예요." + NODEN)

o = [sec("fetch2")] + head(P2, "res.json()도 기다려야 하는 Promise예요")
for k, (key, x, label_, c) in enumerate([("n2", 96, "await 없이", RED), ("n3", 984, "await로 기다려요", PYC)]):
    r_ = NR[key]
    lines_ = r_["code"].rstrip("\n").split("\n")
    ee = Ed(x, 256, 840, lines_, fname="main.js", fs=26, start=1, path="js-basics › main.js", lang="JS", attrs=fade(1 + 2 * k))
    o.append(p(f"position:absolute;left:{x}px;top:196px;font-size:32px;font-weight:900;color:{c}", label_, fade(1 + 2 * k)))
    o.append(ee.html())
    outl = [("cmd", "node main.js")] + [("ok" if key == "n3" else "err", l) for l in r_["out"].split("\n")]
    tm, th, tly = term(x, 256 + ee.h + 24, 840, outl, 26 if key == "n2" else 22, "터미널 · js-basics", fade(2 + 2 * k))
    o.append(tm)
    if key == "n2":
        i_j = ee.find("res.json()")
        o.append(ee.boxw(1, i_j, "res.json()", RED))
        o[o.index(tm)] = tmark(tm, "Promise { <pending> }", 2, RED, 0)
        o.append(tag(96, tly(1) + 76, "아직 안 끝난 약속이 찍혀요", RED, 2, 26, lead=False))
    else:
        i_j = ee.find("await res.json()")
        o.append(ee.boxw(3, i_j, "await", PYC))
        o.append(tag(984, tly(2) + 66, "메뉴 4개, 첫 메뉴는 아메리카노", PYC, 4, 26, lead=False))
o.append(caption(910, "답이 온 뒤에 몸통(body)을 JSON으로 읽는 일도 시간이 걸려요", 5, SUB, 28))
W("fetch2", o, "res.json()도 await가 필요해요. 왼쪽처럼 await 없이 찍으면 Promise { <pending> }, 아직 끝나지 않은 약속이 나와요. 서버의 답은 먼저 도착하지만, 그 몸통을 JSON으로 읽는 일에도 시간이 걸려서 Promise를 돌려주기 때문이에요. 오른쪽처럼 await를 붙이면 메뉴 배열이 나와요. 4개이고 첫 메뉴는 아메리카노예요. 자바스크립트 7강의 JSON.parse와 같은 일인데, 받은 내용을 읽는 것이라 기다려야 해요." + NODEN)

# fetch3: 78's await shape morphs into 92's
o = [sec("fetch3")] + head(P2, "자바스크립트 12강에서 쓴 await 모양에 주소와 res.json()만 바꿔 넣어요")
A78 = [tok("af", S("kw", "async") + " " + S("kw", "function")) + " " + tok("fn", S("fn", "order")) + "() {",
       "  " + S("kw", "const") + " " + tok("v1", S("var", "coffee")) + " = " + tok("aw", S("ctl", "await")) + " " + tok("call", S("fn", "makeCoffee") + "(" + S("str", '"라떼"') + ")") + ";",
       "  " + tok("use", S("var", "console") + "." + S("fn", "log") + "(" + S("var", "coffee") + ", " + S("str", '"받아 가세요"') + ")") + ";",
       "}", "", tok("fn2", S("fn", "order")) + "();"]
A92 = [tok("af", S("kw", "async") + " " + S("kw", "function")) + " " + tok("fn", S("fn", "loadMenus")) + "() {",
       "  " + S("kw", "const") + " " + tok("v1", S("var", "res")) + " = " + tok("aw", S("ctl", "await")) + " " + tok("call", f'<span{MARK(2)} style="background:rgba(178,106,0,.35);border-radius:6px">' + S("fn", "fetch") + "(" + S("str", '"/api/menus.json"') + ")</span>") + ";",
       f'<span{MARK(3)} style="background:rgba(31,138,76,.35);border-radius:6px">' + "  " + S("kw", "const") + " " + S("var", "data") + " = " + S("ctl", "await") + " " + S("var", "res") + "." + S("fn", "json") + "();</span>",
       "  " + tok("use", S("fn", "setMenus") + "(" + S("var", "data") + ")") + ";",
       "}", "", tok("fn2", S("fn", "loadMenus")) + "();"]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "자바스크립트 12강 동기와 비동기", ' data-pdf="hide"'))
c78, h78, cy78 = code_card(96, 250, 1180, A78, 34, ' id="m78"' + MORPH_FROM(), title="main.js", path="자바스크립트 12강 · 진동벨 기다리기")
o.append(c78)
c92, h92, cy92 = code_card(96, 250, 1180, A92, 34, MORPH(1, "m78"), title="MenuList.tsx", lang="TSX", path="13강 · 메뉴 기다리기")
o.append(c92)
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{FETC};background:{CW};width:560px", "13강 서버에서 받기", fade(1)))
o.append(tag(1320, cy92(1), "기다리는 대상만 바뀌어요", FETC, 2, 28, w=500))
o.append(tag(1320, cy92(2), "한 번 더 기다려요 (새로 나온 줄)", PYC, 3, 28, w=500))
o.append(tag(1320, cy92(0), "async와 await는 그대로", BRW, 4, 28, w=500))
o.append(caption(250 + h92 + 50, "기다릴 일에는 await, await는 async 함수 안에서. 자바스크립트 12강과 같은 규칙이에요", 5))
W("fetch3", o, "fetch는 자바스크립트 12강에서 배운 것과 같은 모양이에요. 처음에 보이는 코드는 자바스크립트 12강에서 진동벨을 기다리던 order 함수예요. 한 번 넘기면 오늘의 loadMenus로 바뀌어요. makeCoffee가 진동벨을 주던 자리에 fetch가 서버의 답을 줘요. 기다릴 때 await를 붙이고, await는 async 함수 안에서만 쓰는 것도 같아요. 새로 나온 것은 주소와 res.json() 한 줄이에요. setMenus는 다음 파트에서 React 안으로 옮기면서 써요.")
