# Slides of the extra deck, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5 = "1. 질문에서 시작", "2. 요청과 응답 (HTTP)", "3. 브라우저가 화면을 그리는 과정", "4. JS가 화면을 바꾸는 원리", "5. 정적 사이트에서 SPA까지"
WEB = shot_json("web")["eval"]
NAV, RSRC, PAINT_T = WEB["nav"], {r["name"]: r for r in WEB["res"]}, {p_["name"]: p_["t"] for p_ in WEB["paint"]}
ROWS = WEB["rows"]


def svg(inner, attrs=""):
    return f'<svg{attrs} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">{inner}</svg>'


def dot(path_id, x, y, color, order):
    return f'<div{PATH(order, path_id)} style="position:absolute;left:{x - 16:.0f}px;top:{y - 16:.0f}px;width:32px;height:32px;border-radius:50%;background:{color};border:4px solid #FFFFFF;box-shadow:0 2px 6px rgba(0,0,0,0.3)"></div>'


def num(x, y, n, color, attrs="", size=44):
    return p(f"position:absolute;left:{x - size / 2:.0f}px;top:{y - size / 2:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.55:.0f}px;font-weight:900;text-align:center;line-height:{size}px", str(n), attrs)


def web_b(left, top, w, name="web", h_css=232, tid=None, attrs="", url="localhost:8000"):
    return Browser(left, top, w, name, url, h_css=h_css, tid=tid, attrs=attrs)


def tbl(x, y, w, head_, body, widths, order=None, fs=26, rowh=74, colors=None, mono_cols=(), hl=None, attrs=""):
    """A plain comparison table: header row on a tint, rows split by thin lines. hl = {row index: color} paints one row."""
    at = (rise(order) if order else "") + attrs
    cols = "".join(p(f"width:{wd}px;flex:none;padding:0 18px;box-sizing:border-box;font-size:{fs - 2}px;font-weight:700;color:{(colors or {}).get(k, SUB)}", h)
                   for k, (h, wd) in enumerate(zip(head_, widths)))
    out = [f'<div style="display:flex;flex-direction:row;align-items:center;height:{rowh - 10}px;background:#ECEAE3;border-radius:12px 12px 0 0">{cols}</div>']
    for i, r in enumerate(body):
        bg = ""
        if hl and i in hl:
            c = hl[i].lstrip("#")
            bg = f"background:rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},0.10);"
        cells_ = "".join(p(f"width:{wd}px;flex:none;padding:0 18px;box-sizing:border-box;font-family:{MONO if k in mono_cols else SANS};font-size:{fs - (3 if k in mono_cols else 0)}px;line-height:1.35;color:{INK if k else (colors or {}).get('row', INK)};font-weight:{700 if k == 0 else 400};word-break:keep-all", c_)
                         for k, (c_, wd) in enumerate(zip(r, widths)))
        out.append(f'<div style="display:flex;flex-direction:row;align-items:center;min-height:{rowh}px;border-bottom:2px solid {LINE};{bg}">{cells_}</div>')
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#FFFFFF;border-radius:12px;box-shadow:0 2px 0 #D9D6CE">' + "".join(out) + '</div>'


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 번외</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:84px;font-weight:900;line-height:1.16;color:#F6F5F1">웹은 어떻게<br>동작하는가</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">주소를 치고 Enter를 누르면<br>화면이 뜨기까지</p>']
CX = 1180
steps = [("주소", "#7DD3F0", "https://…"), ("요청", "#7FA6F0", "GET /"), ("응답", "#5BC48A", "200 OK + HTML"), ("화면", "#E79A2C", "DOM → 페인트")]
for k, (t, c, sub) in enumerate(steps):
    y = 170 + k * 196
    cov.append(nbox(CX, y, 560, 140, t, c, sub, 2 + k, fs=40, fill="#252C3A", subc="#C9D2E3", mono=False))
    if k < 3:
        cov.append(arrow(CX + 280, y + 146, CX + 280, y + 190, "#8D97AA", 3 + k, 4, 14))
W("cover", cov, "번외 덱이에요. 웹이 원래 어떻게 동작하는지 바닥부터 봐요. HTML과 CSS 1강, 7강, 자바스크립트 8강을 봤다면 언제 봐도 되고, React를 배우는 중이라면 더 잘 이어져요. 주소를 치고 Enter를 누르면 브라우저는 서버에 요청을 보내고, 서버는 응답으로 HTML을 돌려줘요. 브라우저는 그 글자를 읽어 화면을 그리고, JS가 그 화면을 바꿔요. 마지막에는 웹이 정적 사이트에서 서버 렌더링, SPA로 바뀐 까닭을 보면서 React가 왜 나왔는지까지 이어 가요. 따라 칠 실습 덱이 아니라 개념을 읽는 덱이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the question
# =====================================================================================================================
o = [sec("why")] + head(P1, "Enter를 누르고 0.06초 뒤에 화면이 떠요. 그 사이에 무슨 일이 있었을까요?")
bw = web_b(96, 214, 720, h_css=232, tid="why-b")
o.append(bw.html())
Q = [("주소만 보고 어느 컴퓨터를 찾아가나요?", "2파트", REQ), ("브라우저와 서버는 무엇을 주고받나요?", "2파트", REQ),
     ("받은 글자를 어떻게 그림으로 바꾸나요?", "3파트", PAINT), ("버튼을 누르면 화면은 어떻게 바뀌나요?", "4파트", JSC)]
o.append(f'<div{STAGGER(1, 110)} style="position:absolute;left:900px;top:214px;width:924px;display:flex;flex-direction:column">'
         + "".join(f'<div style="display:flex;flex-direction:row;align-items:center;gap:22px;height:88px;border-bottom:2px solid {LINE}">'
                   + p(f"width:48px;height:48px;flex:none;border-radius:50%;background:{c};color:#FFFFFF;font-size:26px;font-weight:900;text-align:center;line-height:48px", str(k + 1))
                   + p(f"flex:1;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", q) + p(f"font-size:24px;color:{GRAY};white-space:nowrap", t) + '</div>'
                   for k, (q, t, c) in enumerate(Q)) + '</div>')
# the real timeline of that load
TX, TW, TY, TMAX = 96, 1728, 820, 64.0


def tx(ms):
    return TX + ms / TMAX * TW


o.append(p(f"position:absolute;left:96px;top:{TY - 130}px;font-size:26px;font-weight:700;color:{SUB}", "이 페이지를 열 때 Chromium이 잰 시간 (밀리초)", fade(2)))
o.append(f'<div{WIPE(2)} style="position:absolute;left:{TX}px;top:{TY}px;width:{TW}px;height:6px;border-radius:3px;background:#C9CED8"></div>')
for ms in range(0, 61, 10):
    o.append(p(f"position:absolute;left:{tx(ms) - 30:.0f}px;top:{TY + 18}px;width:60px;text-align:center;font-family:{MONO};font-size:20px;color:{GRAY}", str(ms), fade(2)))
marks = [(0, NAV["responseEnd"], "HTML 받기", REQ, 3), (RSRC["style.css"]["start"], max(RSRC["style.css"]["end"], RSRC["main.js"]["end"]), "CSS·JS 받기", REQ, 4),
         (NAV["domInteractive"] - 1.2, NAV["domInteractive"], "DOM 완성", TREE, 5), (PAINT_T["first-paint"] - 1.2, PAINT_T["first-paint"], "첫 화면 그림", PAINT, 6)]
for k, (a, b, t, c, od) in enumerate(marks):
    y = TY - 54
    o.append(f'<div{WIPE(od)} style="position:absolute;left:{tx(a):.0f}px;top:{y}px;width:{max(10, tx(b) - tx(a)):.0f}px;height:36px;border-radius:6px;background:{c}"></div>')
    lx = tx(b) - (0 if k < 2 else 0)
    o.append(p(f"position:absolute;left:{tx(a) - (150 if k >= 2 else 0):.0f}px;top:{TY + 70 + (k % 2) * 56}px;width:{300 if k >= 2 else 320}px;text-align:{'center' if k >= 2 else 'left'};font-size:26px;font-weight:700;color:{c};white-space:nowrap",
               f"{t} · {b:.0f}ms" if k != 1 else f"{t} · {a:.0f}~{b:.0f}ms", fade(od) + DELAY(150)))
W("why", o, "주소창에 주소를 치고 Enter를 누르면 화면이 떠요. 너무 빨라서 한 번에 일어나는 일처럼 보여요. 이 작은 페이지를 열 때 브라우저가 잰 시간을 보면, 8밀리초쯤 HTML을 다 받고, 17밀리초부터 CSS와 JS 파일을 더 받고, 54밀리초에 DOM을 다 만들고, 60밀리초에 첫 화면을 그렸어요. 그 0.06초 안에 오른쪽 네 가지 질문의 답이 다 들어 있어요. 주소만 보고 어떻게 컴퓨터를 찾는지, 무엇을 주고받는지는 2파트, 글자를 그림으로 바꾸는 과정은 3파트, 버튼을 누르면 화면이 바뀌는 원리는 4파트에서 봐요." + SHOT + " 시간은 내 컴퓨터 안의 서버라서 아주 짧아요. 인터넷 너머의 서버라면 받는 시간이 훨씬 길어요. 숫자는 performance API가 알려 준 실제 값이에요.")

# ---------- the big map ----------
o = [sec("big")] + head(P1, "큰 그림: 이름으로 주소를 찾고, 묻고, 답을 받아 그려요")
o.append(zone(96, 210, 820, 720, "내 컴퓨터 · 브라우저 (클라이언트)", CLIENT, tid="z-cl"))
o.append(zone(1404, 210, 420, 720, "서버 컴퓨터", SERVER, tid="z-sv"))
o.append(nbox(150, 300, 520, 96, "https://example.com/", CLIENT, None, None, "b-url", fs=28))
o.append(tag(690, 348, "주소창", CLIENT, None, 26))
o.append(nbox(1020, 270, 300, 120, "DNS", OR, "이름 → 숫자 주소(IP)", 1, "b-dns", fs=34, mono=False))
o.append(arrow(670, 330, 1010, 310, OR, 1, 5, 18, wipe=True))
o.append(num(840, 290, 1, OR, fade(1)))
o.append(nbox(1460, 460, 310, 150, "서버 프로그램", SERVER, "파일을 찾거나 코드를 실행", 2, "b-srv", fs=30, mono=False))
REQY, RESY = 500, 590
o.append(svg(f'<path id="p-req" d="M680,{REQY} L1450,{REQY}" fill="none" stroke="none"/><path id="p-res" d="M1450,{RESY} L680,{RESY}" fill="none" stroke="none"/>'))
o.append(arrow(680, REQY, 1450, REQY, REQ, 2, 6, 20, wipe=True))
o.append(label(1060, REQY - 34, "요청  GET /", REQ, 2))
o.append(num(640, REQY, 2, REQ, fade(2)))
o.append(dot("p-req", 1450, REQY, REQ, 3))
o.append(arrow(1450, RESY, 680, RESY, RESP, 4, 6, 20, wipe=True))
o.append(label(1110, RESY + 36, "응답  200 OK + HTML", RESP, 4))
o.append(num(640, RESY, 3, RESP, fade(4)))
o.append(dot("p-res", 680, RESY, RESP, 4))
o.append(nbox(150, 690, 520, 96, "DOM · CSSOM · 페인트", PAINT, None, 5, "b-draw", fs=28, mono=False))
o.append(num(110 + 20, 738, 4, PAINT, fade(5)))
o.append(nbox(150, 810, 520, 84, "JS가 DOM을 바꿈", JSC, None, 6, "b-js", fs=28, mono=False))
o.append(num(130, 852, 5, JSC, fade(6)))
for t, y, c, od in (("2파트", 545, REQ, 2), ("3파트", 738, PAINT, 5), ("4파트", 852, JSC, 6)):
    o.append(p(f"position:absolute;left:700px;top:{y - 18}px;font-size:26px;font-weight:700;color:{GRAY}", t, fade(od)))
W("big", o, "오늘 볼 전체 지도예요. 왼쪽은 내 컴퓨터의 브라우저이고, 웹에서는 클라이언트라고 불러요. 오른쪽은 서버 컴퓨터예요. 1번, 브라우저는 주소에 적힌 이름(example.com)으로는 컴퓨터를 찾을 수 없어서 DNS에 숫자 주소를 물어봐요. 2번, 그 숫자 주소로 연결해서 요청을 보내요. 3번, 서버는 파일을 찾거나 코드를 실행해서 응답을 돌려줘요. 4번, 브라우저는 응답의 HTML과 CSS로 DOM을 만들고 화면을 그려요. 5번, JS가 DOM을 바꾸면 화면이 다시 그려져요. 1~3번은 2파트, 4번은 3파트, 5번은 4파트예요." + DRAW)

# =====================================================================================================================
# Part 2: HTTP
# =====================================================================================================================
o = [sec("url")] + head(P2, "주소(URL) 한 줄에 '어디의, 무엇을'이 다 적혀 있어요")
URLP = [("https", "://", CLIENT, "프로토콜", "어떤 규칙으로 말할지"), ("shop.example.com", "", OR, "호스트", "어느 컴퓨터인지 (이름)"), (":443", "", SLATE, "포트", "그 컴퓨터의 몇 번 문인지"),
        ("/menu/latte.html", "", BL, "경로", "어떤 파일·자원인지"), ("?size=L", "", MAG, "쿼리", "덧붙이는 값<br>(HTML과 CSS 5강의 폼)"), ("#price", "", GR, "조각", "페이지 안의 자리<br>(HTML과 CSS 3강의 id)")]
UF = 50
ux = 96 + (1728 - tw("".join(a + b for a, b, *_ in URLP), UF)) / 2
o.append(f'<div style="position:absolute;left:96px;top:300px;width:1728px;text-align:center;font-family:{MONO};font-size:{UF}px;font-weight:700;white-space:nowrap">'
         + "".join(f'<span id="u{k}" style="color:{c}">{e(a)}</span><span style="color:{GRAY}">{e(b)}</span>' for k, (a, b, c, *_r) in enumerate(URLP)) + '</div>')
cx_ = ux
for k, (a, b, c, name, desc) in enumerate(URLP):
    w_ = tw(a, UF)
    o.append(underline(k + 1, cx_ + 4, cx_ + w_ - 4, 380, c, 6))
    mid = cx_ + w_ / 2
    ly = 470 + (k % 2) * 190
    o.append(svg(f'<path d="M{mid:.0f},392 L{mid:.0f},{ly - 12}" stroke="{c}" stroke-width="3" fill="none"/>', fade(k + 1)))
    o.append(p(f"position:absolute;left:{mid - 160:.0f}px;top:{ly}px;width:320px;text-align:center;font-size:32px;font-weight:900;color:{c}", name, fade(k + 1)))
    o.append(p(f"position:absolute;left:{mid - 160:.0f}px;top:{ly + 48}px;width:320px;text-align:center;font-size:23px;line-height:1.4;color:{SUB};word-break:keep-all", desc, fade(k + 1)))
    cx_ += w_ + tw(b, UF)
o.append(card(96, 870, 1728, p(f"font-size:28px;line-height:1.45;color:{INK}", f"앞에서 쓴 <span style=\"font-family:{MONO};color:{OR}\">localhost:8000</span>도 같은 모양이에요. 호스트가 localhost(이 컴퓨터), 포트가 8000이고, https 대신 http, 경로는 <span style=\"font-family:{MONO};color:{BL}\">/</span>예요."), 7, left=OR))
W("url", o, "주소창에 치는 한 줄을 URL이라고 해요. 앞에서부터 읽으면 어디의 무엇인지가 다 들어 있어요. https는 어떤 규칙으로 말할지, 즉 프로토콜이에요. shop.example.com은 찾아갈 컴퓨터의 이름, 호스트예요. :443은 그 컴퓨터의 몇 번 문으로 들어갈지, 포트예요. https는 443, http는 80이 기본이라 보통은 생략해요. /menu/latte.html은 그 컴퓨터 안의 어떤 자원인지를 가리키는 경로예요. 물음표 뒤 size=L은 덧붙이는 값인데, HTML과 CSS 5강에서 폼을 보냈을 때 주소에 붙던 바로 그 모양이에요. 샵 뒤의 price는 페이지 안의 자리로, HTML과 CSS 3강에서 id로 건너뛰던 모양이에요. 조각은 서버로 보내지 않고 브라우저만 써요. React 13강의 localhost:8000/api/menus.json도 같은 규칙으로 읽으면 돼요." + DRAW + " 예시 주소는 설명용으로 지은 주소예요.")

# ---------- DNS ----------
o = [sec("dns")] + head(P2, "DNS는 이름을 숫자 주소(IP)로 바꿔 주는 전화번호부예요")
t_dns = TT(96, 214, 1728, [tcmd("dns", "~")] + rows(tl("dns")) + [("gap",), tcmd("dns_none", "~")] + rows(tl("dns_none")), fs=26, folder="~")
o.append(t_dns.html())
i_ip, i_nf = t_dns.find("github.com →", 1), t_dns.find("ENOTFOUND")
IP = RES["term"]["dns"]["out"].split("→ ")[1].strip()
o.append(t_dns.boxw(1, i_ip, IP, OR))
o.append(tag(t_dns.end(i_ip) + 30, t_dns.cy(i_ip), "숫자 주소 (IP)", OR, 1, 28))
o.append(t_dns.boxw(3, i_nf, "ENOTFOUND", ERR))
o.append(tag(t_dns.end(i_nf) + 30, t_dns.cy(i_nf), "그런 이름은 없어요", ERR, 3, 28))
PY = t_dns.top + t_dns.h + 70
o.append(nbox(96, PY, 330, 120, "github.com", CLIENT, "사람이 외우는 이름", 2, fs=32))
o.append(arrow(436, PY + 60, 516, PY + 60, OR, 2, 5, 18, wipe=True))
o.append(nbox(526, PY, 260, 120, "DNS", OR, "전화번호부", 2, fs=34, mono=False))
o.append(arrow(796, PY + 60, 876, PY + 60, OR, 2, 5, 18, wipe=True))
o.append(nbox(886, PY, 52 + int(tw(IP, 32)) + 20, 120, IP, SERVER, "컴퓨터가 쓰는 주소", 2, fs=32))
o.append(card(96, PY + 170, 1080, p(f"font-size:26px;line-height:1.5;color:{INK}", "localhost는 DNS에 묻지 않아도 늘 이 컴퓨터(127.0.0.1)예요."), 2, left=OR))
bd = Browser(1250, PY - 20, 574, "dnsfail", "my-cafe.invalid", h_css=220, y0=20, attrs=rise(4))
o.append(bd.html())
o.append(p(f"position:absolute;left:1250px;top:{PY - 20 + bd.h + 14}px;width:574px;font-size:23px;line-height:1.45;color:{SUB}", "이름을 못 찾으면 요청을 보내 보지도 못해요", fade(4)))
o.append(why("node -e는 파일을 만들지 않고 JS 한 줄을 바로 실행해요. 브라우저가 하는 이름 찾기만 따로 떼어 봤어요.", 5))
W("dns", o, "인터넷의 컴퓨터는 이름이 아니라 140.82.112.3 같은 숫자 주소로 서로를 찾아요. 이 숫자를 IP 주소라고 해요. 사람은 숫자를 외우기 어려워서 github.com 같은 이름을 쓰고, 이름을 숫자로 바꿔 주는 일은 DNS가 맡아요. 전화번호부에서 이름으로 번호를 찾는 것과 같아요. Node의 dns.lookup으로 브라우저가 하는 이 단계만 따로 해 보면, github.com은 숫자 주소가 나오고, 없는 이름 my-cafe.invalid는 ENOTFOUND가 나와요. 브라우저로 없는 이름을 열면 오른쪽처럼 사이트에 연결할 수 없음과 ERR_NAME_NOT_RESOLVED가 떠요. 서버가 꺼진 것이 아니라 찾아갈 주소 자체를 못 구한 거예요. localhost는 DNS에 묻지 않아도 늘 이 컴퓨터(127.0.0.1)예요." + REAL + " github.com의 IP는 물어볼 때마다 다른 숫자가 나올 수 있어요." + SHOT)

# ---------- client and server ----------
o = [sec("cs")] + head(P2, "클라이언트가 먼저 묻고, 서버는 물어 온 것에만 답해요")
LOG = [l for l in RES["log"]["http_server"].split("\n") if l.startswith("127.0.0.1") or l.startswith("Serving")][:2]
t_cs = TT(96, 214, 1728, [("cmd", "web-demo", "uv run python -m http.server 8000")] + [plain(l) for l in LOG], fs=26, prompt=False, folder="web-demo")
o.append(t_cs.html())
i_log = t_cs.find('"GET / HTTP/1.1"')
o.append(t_cs.boxw(3, i_log, '"GET / HTTP/1.1"', REQ))
o.append(t_cs.boxw(4, i_log, " 200 ", RESP, pad=0))
o.append(tag(t_cs.end(i_log) + 30, t_cs.cy(i_log), "요청이 와서 200으로 답했어요", REQ, 3, 26))
CY0 = t_cs.top + t_cs.h + 60
bcs = web_b(96, CY0, 560, attrs=rise(1))
o.append(bcs.html())
o.append(p(f"position:absolute;left:96px;top:{CY0 + bcs.h + 14}px;font-size:24px;font-weight:700;color:{CLIENT}", "브라우저로 localhost:8000을 열었을 때", rise(1)))
DX0 = 760
o.append(nbox(DX0, CY0, 380, 180, "클라이언트", CLIENT, "브라우저, curl, 앱", 2, fs=38, mono=False))
o.append(nbox(1444, CY0, 380, 180, "서버", SERVER, "기다렸다가 답해요", 2, fs=38, mono=False))
o.append(arrow(DX0 + 396, CY0 + 60, 1428, CY0 + 60, REQ, 3, 6, 20, wipe=True))
o.append(label(1292, CY0 + 26, "요청", REQ, 3, 28, mono=False))
o.append(arrow(1428, CY0 + 124, DX0 + 396, CY0 + 124, RESP, 4, 6, 20, wipe=True))
o.append(label(1292, CY0 + 160, "응답", RESP, 4, 28, mono=False))
o.append(card(DX0, CY0 + 240, 1064, p(f"font-size:27px;line-height:1.5;color:{INK}", "서버는 먼저 말을 걸지 않아요. 요청이 와야 답해요. 여기서는 내 컴퓨터 하나가 서버와 클라이언트를 같이 맡았어요(localhost)."), 5, left=SERVER))
W("cs", o, "웹에서 먼저 묻는 쪽을 클라이언트, 기다렸다가 답하는 쪽을 서버라고 해요. 브라우저가 대표 클라이언트이고, 나중에 볼 curl이나 휴대폰 앱도 클라이언트예요. React 13강에서 켠 파이썬 서버를 이 작은 페이지 폴더에서 켜고 브라우저로 localhost:8000을 열면, 서버 터미널에 GET / HTTP/1.1과 200이 한 줄 찍혀요. 브라우저가 슬래시 경로를 달라고 요청했고, 서버가 200으로 답했다는 기록이에요. 서버는 먼저 화면을 밀어 보내지 않고, 요청이 와야만 답해요. 여기서는 서버와 클라이언트가 한 컴퓨터에 있지만, 실제 서비스에서는 서버가 인터넷 너머의 다른 컴퓨터예요." + REAL + SHOT)

# ---------- the request message ----------
CV = tl("curl_v", drop=("Uses proxy env",))
o = [sec("req")] + head(P2, "요청은 글자로 된 편지예요: 첫 줄에 할 일, 그 아래에 헤더")
reqL = [l for l in CV if l[0][0].startswith(("*", ">"))]
_cut = next(i for i, l in enumerate(reqL) if "".join(x[0] for x in l).strip() == ">")
reqL = reqL[:_cut + 1]
t_req = TT(96, 214, 1100, [("cmd", "~", "curl -v http://localhost:8000/")] + rows(reqL) + [plain("…  (아래는 응답, 다음 장)", "brightblack")], fs=27, prompt=False, folder="~")
o.append(t_req.html())
i_get = t_req.find("> GET")
i_host = t_req.find("> Host")
i_end = max(i for i, it in enumerate(t_req.items) if it[0] == "line" and ltext(it[1]).strip() == ">")
o.append(t_req.lsp(1, i_get, 1, REQ))
o.append(t_req.boxw(2, i_get, "GET", REQ))
o.append(t_req.boxw(2, i_get, "/", OR, pad=4))
o.append(t_req.boxw(2, i_get, "HTTP/1.1", SLATE))
o.append(t_req.lsp(3, i_host, 3, REQ))
o.append(t_req.lsp(4, i_end, 1, REQ))
o.append(lspot_off(5))
RXq = 1260
for t, y, c, od in (("메서드: 가져와 줘", t_req.cy(i_get) - 24, REQ, 2), ("경로: 어떤 자원을", t_req.cy(i_get) + 24, OR, 2), ("헤더: 이름: 값", t_req.cy(i_host + 1), REQ, 3), ("빈 줄: 요청 끝", t_req.cy(i_end), REQ, 4)):
    o.append(tag(RXq, y, t, c, od, 30, lead=False))
o.append(p(f"position:absolute;left:{RXq}px;top:{t_req.cy(i_get) - 140:.0f}px;width:560px;font-size:24px;color:{GRAY}", "&gt; 로 시작하는 줄이 curl이 보낸 요청이에요", fade(1)))
o.append(why("curl은 브라우저가 화면 뒤에서 주고받는 요청과 응답 글자를 그대로 보여 줘요.", 5))
W("req", o, "브라우저가 서버에 보내는 요청은 사실 몇 줄짜리 글자예요. curl -v로 같은 요청을 보내면 그 글자가 보여요. 꺾쇠가 오른쪽을 가리키는 줄이 보낸 요청이에요. 첫 줄 GET / HTTP/1.1은 할 일이에요. GET은 가져와 달라는 메서드, 슬래시는 가져올 경로, HTTP/1.1은 말하는 규칙의 판이에요. 그 아래 Host, User-Agent, Accept는 헤더로, 이름 콜론 값 모양의 덧붙임 정보예요. Host는 어느 사이트에 묻는지, User-Agent는 누가 묻는지(여기서는 curl), Accept는 어떤 답이든 받겠다는 뜻이에요. 마지막 빈 줄이 요청이 끝났다는 표시예요. 별표 줄은 curl이 연결 과정을 알려 주는 안내라서 요청에 들어가지 않아요. 브라우저도 똑같은 모양으로 보내고, 헤더가 몇 줄 더 많을 뿐이에요." + REAL + " 이 컴퓨터의 프록시 설정을 알리는 안내 한 줄은 빼고 옮겼어요.")

# ---------- the response message ----------
o = [sec("res")] + head(P2, "응답도 글자예요: 상태 줄, 헤더, 빈 줄, 그리고 본문")
resL = [l for l in CV if l[0][0].startswith("< ") or l[0][0].strip() == "<"]
bodyL = [l for l in CV if not l[0][0].startswith(("*", ">")) and l not in resL]
t_res = TT(96, 214, 1100, rows(resL) + rows(bodyL[:6]) + [plain("    …  (464바이트, 18줄)", "brightblack")], fs=30, prompt=False, folder="~")
o.append(t_res.html())
i_st = t_res.find("< HTTP/1.0 200")
i_ct = t_res.find("Content-type")
i_cl = t_res.find("Content-Length")
i_blank = max(i for i, it in enumerate(t_res.items) if ltext(it[1]).strip() == "<")
i_body = i_blank + 1
o.append(t_res.boxw(1, i_st, "200 OK", RESP))
o.append(t_res.tint(2, t_res.find("Server"), i_blank - t_res.find("Server"), RESP, 0.22))
o.append(t_res.boxw(3, i_ct, "text/html", OR))
o.append(t_res.boxw(3, i_cl, "464", OR))
o.append(t_res.tint(4, i_body, len(t_res.items) - i_body, BL, 0.22))
RXr = 1260
o.append(tag(RXr, t_res.cy(i_st), "상태 줄: 잘됐어요(200)", RESP, 1, 30, lead=False))
o.append(tag(RXr, (t_res.cy(i_ct) + t_res.cy(i_cl)) / 2, "헤더: 본문은 HTML, 464바이트", OR, 3, 30, lead=False))
o.append(tag(RXr, t_res.cy(i_blank), "빈 줄: 여기부터 본문", RESP, 4, 30, lead=False))
o.append(tag(RXr, t_res.cy(i_body + 2), "본문: 파일 내용 그대로", BL, 4, 30, lead=False))
W("res", o, "서버의 답, 응답도 글자예요. 꺾쇠가 왼쪽을 가리키는 줄이 받은 응답이에요. 첫 줄은 상태 줄로, 200 OK는 잘됐다는 뜻이에요. 그 아래 헤더에는 서버 이름, 보낸 시각, 본문의 종류(Content-type: text/html), 본문 크기(Content-Length: 464바이트), 파일을 마지막으로 고친 시각이 있어요. 브라우저는 Content-type을 보고 본문을 HTML로 읽을지, 그림으로 볼지, 그냥 내려받을지 정해요. 빈 줄 다음부터가 본문이고, 여기서는 index.html 파일 내용이 한 글자도 다르지 않게 와요. 브라우저는 이 본문을 받아서 3파트의 과정으로 화면을 그려요. 이 서버는 HTTP/1.0으로 답했지만, 줄의 모양은 1.1과 같아요." + REAL + " 본문은 앞 여섯 줄만 보이고 나머지는 줄였어요.")

# ---------- status codes ----------
o = [sec("status")] + head(P2, "상태 코드의 첫 숫자만 봐도 결과를 알 수 있어요")
t_st = TT(96, 214, 1728, [tcmd("curl_i", "~")] + rows(tl("curl_i")[:1]) + [("gap",), tcmd("curl_304", "~")] + rows(tl("curl_304")[:1])
          + [("gap",), tcmd("curl_404", "~")] + rows(tl("curl_404")[:1]), fs=24, prompt=False, folder="~")
o.append(t_st.html())
for sub, c, od in (("200 OK", RESP, 2), ("304 Not Modified", OR, 3), ("404 File not found", ERR, 4)):
    o.append(t_st.boxw(od, t_st.find(sub), sub, c))
SY0 = t_st.top + t_st.h + 40
SC = [("2xx", "성공", "200 OK · 달라는 것을 줬어요", RESP), ("3xx", "다른 데를 봐", "304 · 갖고 있는 그대로 쓰세요", OR),
      ("4xx", "요청 쪽 잘못", "404 · 그런 경로는 없어요", ERR), ("5xx", "서버 쪽 잘못", "500 · 서버 코드가 터졌어요", PUR)]
for k, (cd, nm, ex, c) in enumerate(SC):
    y = SY0 + k * 76
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1000px;height:66px;display:flex;flex-direction:row;align-items:center;gap:26px;border-bottom:2px solid {LINE}">'
             + p(f"width:110px;flex:none;font-family:{MONO};font-size:36px;font-weight:700;color:{c}", cd) + p(f"width:250px;flex:none;font-size:29px;font-weight:700;color:{INK}", nm)
             + p(f"font-size:26px;color:{SUB};white-space:nowrap", ex) + '</div>')
b404 = Browser(1200, SY0, 624, "web_404", "localhost:8000/menu.html", h_css=150, attrs=rise(4))
o.append(b404.html())
o.append(p(f"position:absolute;left:1200px;top:{SY0 + b404.h + 12}px;width:624px;font-size:23px;line-height:1.45;color:{SUB}", "404일 때도 서버는 안내 페이지를 본문으로 같이 보내요", fade(4)))
o.append(card(1200, SY0 + b404.h + 60, 624, p(f"font-size:23px;line-height:1.45;color:{INK}", "304는 '이 시각 뒤로 고쳤나요?'라고 다시 물었을 때 와요. 그대로면 본문 없이 와서 저장해 둔 파일을 다시 써요(React 13강의 두 번째 요청)."), 5, left=OR))
o.append(why("-I는 본문 없이 상태 줄과 헤더만 받아요. 결과 번호만 볼 때 편해요.", 6))
W("status", o, "응답 첫 줄의 세 자리 숫자를 상태 코드라고 해요. 첫 숫자만 봐도 결과를 알 수 있어요. 2로 시작하면 성공, 3이면 다른 곳을 보라는 안내, 4면 요청한 쪽의 잘못, 5면 서버 쪽의 잘못이에요. curl -I로 세 경우를 실제로 받아 봤어요. 있는 경로는 200, 없는 경로 menu.html은 404예요. 304는 If-Modified-Since 헤더로 '이 시각 이후로 고쳤나요?'라고 물었을 때 고치지 않았다는 답이에요. 본문이 없어서 빨라요. React 13강에서 새로고침하면 200 다음에 304가 보였던 것이 이거예요. 500은 서버 코드가 오류로 멈췄을 때 나오는데, 이 단순한 파일 서버로는 만들 수 없어서 이름만 적었어요. 404일 때 브라우저 화면은 서버가 본문으로 보낸 안내 페이지예요." + REAL + SHOT)

# ---------- methods and statelessness ----------
o = [sec("method")] + head(P2, "메서드는 '무엇을 해 달라'예요. 그리고 서버는 앞 요청을 기억하지 않아요")
o.append(tbl(96, 214, 1000, ["메서드", "뜻", "어디서 봤나"], [["GET", "가져와 줘", "주소창, 링크, React 13강의 fetch"], ["POST", "보내 줘 (내용은 본문에)", "HTML과 CSS 5강의 method=\"post\" 폼"],
                                                       ["PUT · PATCH", "고쳐 줘", "백엔드 수업에서"], ["DELETE", "지워 줘", "백엔드 수업에서"]],
             [205, 300, 495], 1, fs=26, mono_cols=(), colors={"row": REQ}))
SX = 1180
o.append(p(f"position:absolute;left:{SX}px;top:214px;font-size:30px;font-weight:700;color:{SERVER}", "서버가 받는 요청 두 개", rise(2)))
for k, (who, txt) in enumerate((("첫 요청", "GET /  ·  Host: localhost:8000"), ("두 번째 요청", "GET /  ·  Host: localhost:8000"))):
    y = 280 + k * 150
    o.append(card(SX, y, 644, p(f"font-size:22px;font-weight:700;color:{GRAY}", who) + p(f"font-family:{MONO};font-size:24px;color:{REQ};white-space:nowrap", txt), 2 + k, pad="16px 24px"))
o.append(p(f"position:absolute;left:{SX}px;top:600px;width:644px;font-size:28px;font-weight:700;line-height:1.45;color:{INK}", "두 요청에는 '같은 사람'이라는 표시가 없어요. 서버는 매번 처음 보는 손님처럼 답해요.", fade(4)))
o.append(card(SX, 760, 644, p(f"font-size:25px;line-height:1.5;color:{INK}", "로그인한 사람을 알아보려면 요청마다 표시를 같이 보내요. 그 표시가 쿠키예요(이름만, 백엔드 수업에서)."), 5, left=SERVER))
o.append(card(96, 640, 1000, p(f"font-size:26px;line-height:1.5;color:{INK}", "요청 첫 줄의 맨 앞 낱말이 메서드예요. 같은 경로라도 GET이면 가져오고, POST면 새로 만들어요. 주소창에 친 주소는 늘 GET이에요."), 3, left=REQ))
W("method", o, "요청 첫 줄의 맨 앞 낱말, GET 자리를 메서드라고 해요. 서버에게 무엇을 해 달라는지 알리는 말이에요. GET은 가져와 줘, POST는 새로 만들어 줘, PUT과 PATCH는 고쳐 줘, DELETE는 지워 줘예요. 주소창에 친 주소와 링크, React 13강의 fetch는 GET이고, HTML과 CSS 5강의 폼에 method post를 적으면 POST로 보내요. 하나 더, HTTP는 앞 요청을 기억하지 않아요. 같은 브라우저가 두 번 요청해도 요청 안에 같은 사람이라는 표시가 없으니, 서버는 매번 처음 보는 손님처럼 답해요. 이것을 상태가 없다(stateless)고 해요. 로그인한 사람을 알아보려면 요청마다 쿠키 같은 표시를 같이 보내는데, 자세한 것은 백엔드 수업에서 배워요." + DRAW)

# ---------- HTTPS ----------
o = [sec("https")] + head(P2, "HTTP는 엽서, HTTPS는 잠긴 상자예요. 바뀐 것은 포장 하나예요")
for k, (nm, c, locked, od) in enumerate((("http://", ERR, False, 1), ("https://", GR, True, 3))):
    y = 250 + k * 330
    o.append(p(f"position:absolute;left:96px;top:{y + 40}px;font-family:{MONO};font-size:40px;font-weight:700;color:{c}", nm, rise(od)))
    o.append(nbox(400, y, 300, 150, "브라우저", CLIENT, None, od, fs=34, mono=False))
    o.append(nbox(1524, y, 300, 150, "서버", SERVER, None, od, fs=34, mono=False))
    o.append(arrow(720, y + 75, 1504, y + 75, REQ, od, 6, 20, wipe=True))
    msg = "password=cafe1234" if not locked else "x9#Lq…2fK&amp;"
    o.append(chip(820, y + 20, msg, ERR if not locked else GR, rise(od + 1), 28))
    o.append(nbox(1010, y + 170, 300, 100, "중간의 누군가", GRAY, "공용 와이파이 등", od + 1, fs=26, mono=False))
    o.append(arrow(1160, y + 166, 1160, y + 100, GRAY, od + 1, 4, 14, dash=True))
    o.append(tag(1330, y + 220, "다 읽혀요" if not locked else "읽을 수 없어요", ERR if not locked else GR, od + 1, 30))
o.append(card(96, 900, 1728, p(f"font-size:28px;line-height:1.45;color:{INK}", "요청과 응답의 글자 모양은 같아요. HTTPS는 그 글자를 암호로 잠가서 보내고, 서버가 진짜 그 주소의 주인인지도 확인해요. 크롬에서는 주소 왼쪽 아이콘을 누르면 연결이 안전한지 나와요."), 5, left=GR))
W("https", o, "HTTP의 요청과 응답은 앞에서 본 것처럼 그냥 글자예요. 엽서처럼 오가는 길에서 누구든 읽을 수 있어요. 카페 공용 와이파이에서 http 사이트에 비밀번호를 보내면, 같은 망의 누군가가 그 글자를 그대로 볼 수 있어요. HTTPS는 같은 요청과 응답을 암호로 잠근 상자에 넣어 보내요. 중간에서 가로채도 알아볼 수 없는 글자예요. 또 서버가 정말 그 주소의 주인인지 인증서로 확인해서, 가짜 서버에 속지 않게 해요. 크롬에서는 주소 왼쪽 아이콘을 누르면 이 연결이 안전한지 알려 줘요. 예전에 있던 자물쇠 그림은 2023년 크롬 117부터 다른 아이콘으로 바뀌었어요. http 사이트에는 주의 요함이 떠요. 요즘 실제 사이트는 거의 다 https이고, localhost에서 연습할 때만 http를 써요." + DRAW + " 이 장은 실제 암호화 화면을 찍지 않고 그림으로만 보여 줘요.")

# =====================================================================================================================
# Part 3: rendering
# =====================================================================================================================
o = [sec("crp")] + head(P3, "브라우저는 글자를 받아 다섯 단계를 거쳐 화면을 그려요")
ST = [("HTML", "DOM", HTMLC, "태그를 나무로"), ("CSS", "CSSOM", CSSC, "규칙을 표로"), ("렌더 트리", "", TREE, "보일 것만 모으기"), ("레이아웃", "", LAYOUT, "자리와 크기 계산"), ("페인트", "", PAINT, "픽셀 칠하기")]
o.append(nbox(96, 380, 200, 110, "HTML", HTMLC, None, 1, fs=34))
o.append(arrow(306, 435, 396, 435, HTMLC, 1, 5, 16, wipe=True))
o.append(nbox(406, 370, 300, 130, "DOM", HTMLC, "태그를 나무로", 1, "c-dom", fs=36))
o.append(nbox(96, 640, 200, 110, "CSS", CSSC, None, 2, fs=34))
o.append(arrow(306, 695, 396, 695, CSSC, 2, 5, 16, wipe=True))
o.append(nbox(406, 630, 300, 130, "CSSOM", CSSC, "규칙을 표로", 2, "c-cssom", fs=36))
o.append(arrow(716, 435, 820, 530, TREE, 3, 5, 16, wipe=True))
o.append(arrow(716, 695, 820, 600, TREE, 3, 5, 16, wipe=True))
o.append(nbox(830, 500, 300, 130, "렌더 트리", TREE, "보일 것만 모으기", 3, "c-rt", fs=34, mono=False))
o.append(arrow(1140, 565, 1210, 565, LAYOUT, 4, 5, 16, wipe=True))
o.append(nbox(1220, 500, 280, 130, "레이아웃", LAYOUT, "자리와 크기", 4, "c-lay", fs=34, mono=False))
o.append(arrow(1510, 565, 1570, 565, PAINT, 5, 5, 16, wipe=True))
o.append(nbox(1580, 500, 244, 130, "페인트", PAINT, "픽셀 칠하기", 5, "c-paint", fs=34, mono=False))
for k, (sid_, c, t) in enumerate((("dom", HTMLC, "다음 장"), ("cssom", CSSC, "다다음 장"), ("layout", LAYOUT, "그다음"))):
    pass
o.append(card(96, 860, 1728, p(f"font-size:28px;line-height:1.5;color:{INK}", "이 길을 주요 렌더링 경로(Critical Rendering Path)라고 불러요. JS가 DOM이나 CSS를 바꾸면 레이아웃이나 페인트를 다시 해요(4파트)."), 6, left=TREE))
W("crp", o, "응답으로 받은 HTML과 CSS는 아직 글자일 뿐이에요. 브라우저는 다섯 단계를 거쳐 이 글자를 화면으로 바꿔요. 먼저 HTML을 읽어 태그를 나무 모양으로 만든 것이 DOM이에요. CSS도 읽어서 어떤 규칙이 어디에 붙는지 정리한 것이 CSSOM이에요. 둘을 합쳐 실제로 보일 것만 모은 것이 렌더 트리예요. 렌더 트리의 상자마다 화면의 어느 자리에 얼마나 크게 놓일지 계산하는 단계가 레이아웃이고, 그 자리에 색과 글자를 픽셀로 칠하는 단계가 페인트예요. 이 길을 주요 렌더링 경로라고 불러요. 다음 장부터 한 단계씩 실제 값으로 봐요." + DRAW)

# ---------- HTML to DOM ----------
HTML_L = open(os.path.join(HERE, "site", "index.html")).read().rstrip("\n").split("\n")
o = [sec("dom")] + head(P3, "HTML 글자는 DOM이라는 나무가 돼요. 태그 하나가 가지 하나예요")
ed = Ed(96, 200, 900, HTML_L, fname="index.html", fs=24, path="web-demo › index.html", lang="html", folder="web-demo")
o.append(ed.html())
TREEX, TREEY, TRH = 1110, 206, 47


def tree_node(r, k, x0=TREEX, gone=False, order=None, attrs=""):
    lab = r["tag"] + (f"#{r['id']}" if r["id"] else "") + (f".{r['cls']}" if r["cls"] else "")
    txt = f' <span style="color:{GRAY};font-family:{SANS};font-weight:400">"{e(r["text"])}"</span>' if r["text"] and r["tag"] not in ("title",) else (f' <span style="color:{GRAY};font-family:{SANS};font-weight:400">"{e(r["text"])}"</span>' if r["text"] else "")
    x = x0 + r["d"] * 44
    y = TREEY + k * TRH
    col = HTMLC if not gone else "#B5B9C2"
    st = "text-decoration:line-through;" if gone else ""
    at = (fade(order) if order else "") + attrs
    s = ""
    if r["d"]:
        s += f'<div style="position:absolute;left:{x - 28}px;top:{y + 4}px;width:20px;height:18px;border-left:2px solid #C9CED8;border-bottom:2px solid #C9CED8"></div>'
    return s + p(f"position:absolute;left:{x}px;top:{y}px;font-family:{MONO};font-size:24px;font-weight:700;line-height:{TRH - 6}px;color:{col};white-space:nowrap;{st}", e(lab).replace("&quot;", '"') + txt, f' id="n{k}"' + at)


o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">' + "".join(tree_node(r, k) for k, r in enumerate(ROWS)) + '</div>')
o.append(p(f"position:absolute;left:{TREEX}px;top:{TREEY + len(ROWS) * TRH + 10}px;font-size:24px;color:{SUB}", "Chromium이 만든 DOM을 그대로 옮겼어요", fade(1)))
ih1 = ed.find("<h1>")
o.append(ed.tint(2, ih1, 1, HTMLC, 0.35))
k_h1 = next(k for k, r in enumerate(ROWS) if r["tag"] == "h1")
o.append(box(2, TREEX + 2 * 44 - 8, TREEY + k_h1 * TRH - 4, 300, TRH, HTMLC, 4, 8))
o.append(link(2, ed.end(ih1) + 16, ed.cy(ih1), TREEX + 2 * 44 - 12, TREEY + k_h1 * TRH + TRH / 2 - 4, HTMLC, 3))
iul = ed.find("<ul>")
o.append(ed.tint(3, iul, 4, HTMLC, 0.22))
k_ul = next(k for k, r in enumerate(ROWS) if r["tag"] == "ul")
o.append(box(3, TREEX + 2 * 44 - 8, TREEY + k_ul * TRH - 4, 310, TRH * 3, HTMLC, 4, 8))
o.append(tag(TREEX + 410, TREEY + (k_ul + 1.5) * TRH - 2, "안의 태그는 아래 가지", HTMLC, 3, 24))
W("dom", o, "HTML을 받으면 브라우저는 맨 위부터 태그를 읽으며 나무를 만들어요. 이 나무가 DOM(Document Object Model)이에요. 자바스크립트 8강에서 document.querySelector로 찾던 바로 그 나무예요. html 아래에 head와 body가 있고, body 아래에 h1, p, ul, button이 가지로 붙어요. ul 안에 적은 두 li는 ul의 아래 가지가 되고, button 안의 span은 button의 아래 가지가 돼요. HTML에서 태그 안에 태그를 넣은 모양이 그대로 위아래 관계가 되는 거예요. 오른쪽 나무는 Chromium이 실제로 만든 DOM을 그대로 옮겨 그린 거예요. head 안의 meta, title, link와 body 끝의 script도 DOM에는 다 들어 있어요." + SHOT.replace("브라우저 화면은", "DOM 목록은 Chromium이 알려 준 실제 값이고, 화면은"))

# ---------- CSSOM and the render tree ----------
CSS_L = open(os.path.join(HERE, "site", "style.css")).read().rstrip("\n").split("\n")
o = [sec("cssom", "magic")] + head(P3, "CSS 규칙을 붙이고, 보이지 않을 가지는 빼면 렌더 트리예요")
ec = Ed(96, 200, 640, CSS_L, fname="style.css", fs=26, path="web-demo › style.css", lang="css", folder="web-demo")
o.append(ec.html())
gone = {k for k, r in enumerate(ROWS) if r["display"] == "none"}
o.append("".join(tree_node(r, k) for k, r in enumerate(ROWS)))
for k in gone:
    r = ROWS[k]
    x = TREEX + r["d"] * 44 - 6
    wd = tw(r["tag"] + (f".{r['cls']}" if r["cls"] else ""), 24) + (tw(f' "{r["text"]}"', 22) if r["text"] else 0) + 12
    o.append(f'<div{fade(3)} style="position:absolute;left:{x:.0f}px;top:{TREEY + k * TRH - 2}px;width:{wd:.0f}px;height:{TRH - 4}px;background:rgba(246,245,241,0.45)"></div>')
    o.append(f'<div{fade(3)} style="position:absolute;left:{x:.0f}px;top:{TREEY + k * TRH + TRH / 2 - 5:.0f}px;width:{wd:.0f}px;height:4px;border-radius:2px;background:{ERR}"></div>')
k_sec = next(k for k, r in enumerate(ROWS) if r["cls"] == "secret")
h1r = ROWS[k_h1]
o.append(ec.tint(1, ec.find("h1 {"), 4, CSSC, 0.30))
o.append(tag(TREEX + 2 * 44 + 300, TREEY + k_h1 * TRH + 20, f"color {h1r['color']} · {h1r['fontSize']}", CSSC, 1, 24))
o.append(ec.tint(2, ec.find(".secret"), 3, CSSC, 0.30))
o.append(tag(TREEX + 2 * 44 + 360, TREEY + k_sec * TRH + 20, "display: none", ERR, 2, 24))
o.append(f'<div{fade(3)} style="position:absolute;left:96px;top:{ec.top + ec.h + 40}px;width:900px">'
         + p(f"font-size:30px;font-weight:700;line-height:1.45;color:{TREE}", "렌더 트리에서 빠지는 가지") + p(f"font-size:26px;line-height:1.6;color:{INK}", "head와 그 안의 태그, script, display: none인 p.secret<br>'관리자 메모'는 DOM에는 있지만 화면에는 없어요") + '</div>')
W("cssom", o, "CSS도 HTML처럼 읽어서 정리해 둬요. 선택자마다 어떤 속성이 붙는지 정리한 것을 CSSOM이라고 해요. 그다음 DOM의 가지마다 맞는 규칙을 찾아 붙여요. h1에는 color와 font-size 규칙이 붙어서, 브라우저가 계산한 값은 rgb(36, 89, 201), 32px예요. HTML과 CSS 7강에서 F12 Styles 탭으로 보던 그 계산된 값이에요. .secret에는 display: none이 붙어요. 이렇게 규칙을 붙인 뒤 화면에 보이지 않을 가지는 빼고 보일 것만 모은 것이 렌더 트리예요. head와 그 안의 태그, script, 그리고 display: none인 관리자 메모가 빠져요. 관리자 메모는 DOM에는 그대로 있어서 JS로 찾을 수는 있지만, 화면에는 그려지지 않아요. 계산된 값은 Chromium의 getComputedStyle이 알려 준 실제 값이에요.")

# ---------- layout ----------
o = [sec("layout")] + head(P3, "레이아웃: 상자마다 화면의 어느 자리에, 얼마나 크게 놓일지 계산해요")
BLX, BLY, BLW = 96, 214, 1000
bl = web_b(BLX, BLY, BLW, h_css=232, tid="lay-b")
LR = [r for r in ROWS if r["tag"] in ("h1", "p", "ul", "button") and r["display"] != "none"]
over = ""
for k, r in enumerate(LR):
    x, y, w_, h_ = bl.rect(r["rect"], 0)
    over += outline(k + 1, x - bl.left, y - bl.top, w_, h_, LAYOUT, 3, 4)
o.append(bl.html(over))
for k, r in enumerate(LR):
    x, y, w_, h_ = bl.rect(r["rect"], 0)
    lab = r["tag"] + (f".{r['cls']}" if r["cls"] else "")
    o.append(p(f"position:absolute;left:1150px;top:{230 + k * 92}px;font-family:{MONO};font-size:27px;color:{INK};white-space:nowrap",
               f'<b style="color:{LAYOUT}">{e(lab)}</b>  x {r["rect"][0]}  y {r["rect"][1]}  {r["rect"][2]} × {r["rect"][3]}', fade(k + 1)))
o.append(card(96, BLY + bl.h + 50, 1000, p(f"font-size:27px;line-height:1.5;color:{INK}", "글자 크기, 여백, 창 너비가 정해져야 자리가 나와요. 창 너비를 바꾸면 레이아웃을 다시 계산해요."), 5, left=LAYOUT))
o.append(card(1150, 640, 674, p(f"font-size:26px;line-height:1.5;color:{INK}", "body의 margin 24px 때문에 모든 상자가 x 24에서 시작해요(HTML과 CSS 8강의 박스 모델). 창 너비 560에서 양옆 24를 빼서 너비가 512예요."), 6, left=LAYOUT))
W("layout", o, "렌더 트리가 생기면 이제 상자마다 화면의 어느 자리에 얼마나 크게 놓을지 계산해요. 이 단계가 레이아웃이에요. HTML과 CSS 8강에서 배운 박스 모델의 margin, padding, 글자 크기, 그리고 창 너비를 모두 넣어 계산해요. 이 페이지를 너비 560 창으로 열었을 때 Chromium이 계산한 값을 그대로 적었어요. h1은 x 24, y 24에 너비 512, 높이 44예요. body의 margin이 24px라서 모든 상자가 왼쪽 24에서 시작하고, 너비는 560에서 양쪽 24를 뺀 512예요. button은 글자만큼만 차지하는 inline-block이라 너비가 67이에요. 창 너비가 바뀌면 이 숫자가 다 바뀌어서 레이아웃을 다시 해요." + SHOT + " 상자 테두리와 숫자는 getBoundingClientRect가 알려 준 실제 값으로 그렸어요.")

# ---------- paint ----------
o = [sec("paint")] + head(P3, "페인트: 계산한 자리에 색과 글자를 픽셀로 칠해요")
PW, PH = 800, 380
PS = PW / 560
wire = ""
for r in LR + [r for r in ROWS if r["tag"] == "li"]:
    x, y, w_, h_ = [v * PS for v in r["rect"]]
    wire += f'<div style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w_:.0f}px;height:{h_:.0f}px;box-sizing:border-box;border:3px solid {LAYOUT};border-radius:4px;background:rgba(178,106,0,0.06)"></div>'
o.append(f'<div style="position:absolute;left:96px;top:250px;width:{PW}px;height:{PH}px;border-radius:14px;background:#FFFFFF;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">{wire}</div>')
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:700;color:{LAYOUT}", "레이아웃만 끝난 상태"))
o.append(arrow(916, 440, 1000, 440, PAINT, 1, 5, 16, wipe=True))
o.append(f'<img{rise(1)} src="{img_uri(os.path.join(SHOTS, "web.png"), (0, 0, 1120, int(PH / PS * 2)))}" style="position:absolute;left:1024px;top:250px;width:{PW}px;height:{PH}px;border-radius:14px;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">')
o.append(p(f"position:absolute;left:1024px;top:196px;font-size:28px;font-weight:700;color:{PAINT}", "페인트까지 끝난 화면", rise(1)))
for k, (t, d, c) in enumerate((("레이아웃", "상자의 자리와 크기", LAYOUT), ("페인트", "글자, 색, 테두리를 픽셀로", PAINT), ("합성", "여러 겹을 포개 화면에 내보내기", SLATE))):
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{96 + k * 584}px;top:680px;width:560px;height:110px;border-left:8px solid {c};padding-left:26px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center">'
             + p(f"font-size:30px;font-weight:900;color:{c}", t) + p(f"font-size:25px;color:{SUB}", d) + '</div>')
o.append(card(96, 830, 1728, p(f"font-size:27px;line-height:1.5;color:{INK}", f"이 페이지의 첫 페인트는 {PAINT_T['first-paint']:.0f}ms였어요. 그 순간 사람 눈에 처음으로 무언가가 보여요. 움직이는 부분은 겹(레이어)으로 따로 칠해 두면, 다시 칠하지 않고 겹만 다시 포갤 수 있어요."), 4, left=PAINT))
W("paint", o, "레이아웃이 끝나면 자리와 크기만 정해진 빈 상자들이에요. 왼쪽 그림처럼요. 이제 그 자리에 글자를 쓰고 색을 칠하고 테두리를 그려서 실제 픽셀로 만드는데, 이 단계가 페인트예요. 왼쪽의 레이아웃만 끝난 상태와 오른쪽의 페인트까지 끝난 화면을 비교해 보세요. 상자 자리는 똑같고, 칠한 것만 달라요. 이 페이지는 60밀리초에 첫 페인트를 했어요. 사람 눈에 처음 무언가 보이는 순간이에요. 복잡한 페이지는 화면을 여러 겹(레이어)으로 나눠 칠한 뒤 마지막에 포개서 내보내는데, 이것을 합성이라고 해요. 움직이는 메뉴처럼 자주 바뀌는 부분은 따로 겹으로 두면, 다시 칠하지 않고 겹만 다시 포개서 빨라요." + SHOT + " 레이아웃 상자 그림은 실제 상자 값으로 그린 그림이고, 첫 페인트 시각은 performance API의 실제 값이에요.")

# ---------- resource order ----------
o = [sec("order")] + head(P3, "HTML을 먼저 받아 읽어야 CSS와 JS가 필요하다는 걸 알아요")
WX, WW, WY, WMAX = 420, 1300, 260, 64.0


def wx(ms):
    return WX + ms / WMAX * WW


RW = [("index.html", 0.0, NAV["responseEnd"], HTMLC), ("style.css", RSRC["style.css"]["start"], RSRC["style.css"]["end"], CSSC), ("main.js", RSRC["main.js"]["start"], RSRC["main.js"]["end"], JSC)]
for k, (nm, a, b, c) in enumerate(RW):
    y = WY + k * 100
    o.append(p(f"position:absolute;left:96px;top:{y + 6}px;font-family:{MONO};font-size:30px;font-weight:700;color:{c}", nm, fade(k + 1)))
    o.append(f'<div style="position:absolute;left:{WX}px;top:{y + 24}px;width:{WW}px;height:2px;background:{LINE}"></div>')
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:{wx(a):.0f}px;top:{y + 8}px;width:{max(12, wx(b) - wx(a)):.0f}px;height:36px;border-radius:6px;background:{c}"></div>')
    o.append(p(f"position:absolute;left:{wx(b) + 18:.0f}px;top:{y + 8}px;font-family:{MONO};font-size:24px;color:{SUB}", f"{a:.1f} – {b:.1f}ms", fade(k + 1) + DELAY(150)))
for ms, nm, c, od in ((NAV["domInteractive"], "DOM 완성", TREE, 4), (PAINT_T["first-paint"], "첫 페인트", PAINT, 4)):
    o.append(f'<div{fade(od)} style="position:absolute;left:{wx(ms):.0f}px;top:{WY - 20}px;width:0;height:330px;border-left:3px dashed {c}"></div>')
    o.append(p(f"position:absolute;left:{wx(ms) - 120:.0f}px;top:{WY + 316 + (0 if nm == 'DOM 완성' else 40)}px;width:240px;text-align:center;font-size:24px;font-weight:700;color:{c}", f"{nm} {ms:.0f}ms", fade(od)))
for ms in range(0, 61, 10):
    o.append(p(f"position:absolute;left:{wx(ms) - 30:.0f}px;top:{WY - 56}px;width:60px;text-align:center;font-family:{MONO};font-size:20px;color:{GRAY}", str(ms)))
ei = Ed(96, 690, 1000, HTML_L[5:6] + ["    …"] + HTML_L[16:17], fname="index.html", fs=24, start=6, nums=[6, "", 17], path="web-demo › index.html", lang="html", folder="web-demo")
o.append(ei.html())
o.append(card(1150, 690, 674, p(f"font-size:26px;line-height:1.5;color:{INK}", "HTML을 읽다가 link와 script를 만나야 그 파일을 달라고 해요. script는 읽기를 멈추게 해서, 자바스크립트 8강에서 body 맨 끝에 두었어요."), 5, left=JSC))
W("order", o, "브라우저가 받은 순서를 시간 막대로 그렸어요. index.html을 8.6밀리초에 다 받고, 그다음에야 style.css와 main.js를 요청해요. HTML 안에 link와 script가 적혀 있어서, HTML을 읽어 봐야 이 파일들이 필요하다는 걸 알 수 있거든요. 그래서 HTML 한 장이 늘 먼저예요. CSS와 JS는 거의 동시에 받았고, 54밀리초에 DOM이 완성되고 60밀리초에 첫 페인트를 했어요. 하나 더, 브라우저는 script 태그를 만나면 HTML 읽기를 멈추고 그 JS를 먼저 받아 실행해요. 자바스크립트 8강에서 script를 body 맨 끝에 둔 까닭이에요. 위에 두면 아직 만들어지지 않은 태그를 찾다가 null이 나와요. defer와 async라는 다른 방법도 있지만 여기서는 이름만 적어 둬요." + " 시간은 performance API가 알려 준 실제 값이고, 막대 그림은 그 값으로 그렸어요.")
