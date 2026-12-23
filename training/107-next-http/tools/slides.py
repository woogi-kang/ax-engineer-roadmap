# Slides of deck 107, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 쓰기 API 만들기"


def trunc(rows, w, fs):
    """Terminal rows cut with … where a line is wider than the window (a long HTML body the terminal would wrap)."""
    room = w - 48
    out = []
    for k, l in rows:
        pre = tw("$ ", fs) if k == "cmd" else 0
        if tw(l, fs) + pre > room:
            while l and tw(l + "…", fs) + pre > room:
                l = l[:-1]
            l = l + "…"
        out.append((k, l))
    return out


def tword(tx, fs, wr, lc, needle, nth=0):
    """(x, y, w, h) of a word inside a terminal drawn by T(): the nth wrapped row holding it."""
    hits = [j for j, (k, l) in enumerate(wr) if needle in l]
    j = hits[nth]
    k, l = wr[j]
    pre = tw("$ ", fs) if k == "cmd" else 0
    x = tx + 24 + pre + tw(l[:l.index(needle)], fs)
    return x, lc(j) - fs * 0.75, tw(needle, fs), fs * 1.5


def crow(name, drop=()):
    """Console rows of a real run as cons() items. A network error is drawn the way DevTools shows it: method, address,
    status (the protocol's own text is 'Failed to load resource: ...')."""
    out = []
    reqs = RES["console"][name]["requests"]
    for r in RES["console"][name]["rows"]:
        if any(d in r["text"] for d in drop):
            continue
        if r["kind"] == "net":
            m = next((q["method"] for q in reqs if q["url"] == r["url"]), "GET")
            out.append(("net", f'{m} {r["url"]} {r["status"]} ({r["statusText"]})'))
        else:
            out.append(({"log": "log", "error": "err", "uncaught": "unc"}[r["kind"]], r["text"]))
    return out


def body(name):
    return C(name)["out"].partition("\n\n")[2].strip()


def status(name):
    return C(name)["out"].split("\n")[0]


PRACT = RES["console"]["practice"]["code"].split("\n")
POSTC = PRACT[:PRACT.index("") ]   # the POST part of the README's Console code
ORD1 = json.loads(body("patch_200"))

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 14강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">HTTP 요청과<br>API 만들기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">주문을 넣고, 바꾸고, 지우는 주소를<br>직접 만들고 요청 한 통씩 읽어요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("POST /api/orders", "#8FD9A8", "Console · curl"), ("route.ts", "#7FA6F2", "GET · POST · PATCH · DELETE"), ("201 Created", "#6FD3DA", "content-type: application/json")]):
    cov.append(nbox(CX, 170 + k * 260, 560, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 280, 170 + k * 260 + 150, CX + 280, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "13강까지 next-cafe는 Server Action으로만 데이터를 바꿨어요. 오늘은 키오스크나 주방 화면, 다른 앱도 부를 수 있는 주문 API를 만들어요. Docker와 데이터베이스 3강과 React 13강에서 본 HTTP 요청을 다시 꺼내 메서드, 상태 코드, Content-Type과 JSON 본문을 정리하고, app/api/orders에 주문을 넣고 바꾸고 지우는 Route Handler를 만들어요. 요청은 브라우저 Console의 fetch와 터미널의 curl로 보내요. 끝에는 Server Action도 결국 POST 요청이라는 것을 확인해요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, zod 4.6.7, Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "13강까지의 앱에 주문을 보내면 405와 404가 와요")
FS = 23
rows = [("cmd", C("before_menus")["cmd"]), ("err", status("before_menus")), ("out", "")]
hd = C("before_orders")["out"].split("\n")
rows += [("cmd", C("before_orders")["cmd"]), ("err", hd[0]), ("hdr", next(l for l in hd if l.startswith("Content-Type"))), ("out", ""), ("dim", body("before_orders"))]
TW_ = 1180
wr, idx = wrap_rows(rows[:-1], TW_, FS)
wr = wr + trunc([rows[-1]], TW_, FS)
th, thh, tl = term(96, 196, TW_, wr, FS, "터미널 · 13강의 next-cafe")
o.append(th)
j405 = next(j for j, (k, l) in enumerate(wr) if l.startswith("HTTP/1.1 405"))
j404 = next(j for j, (k, l) in enumerate(wr) if l.startswith("HTTP/1.1 404"))
o.append(underline(1, 120, 120 + tw(wr[j405][1], FS), tl(j405) + 16, ERRC, 4))
o.append(tag(120 + tw(wr[j405][1], FS) + 50, tl(j405), "/api/menus는 GET만 있어요", ERRC, 1, 24))
o.append(underline(2, 120, 120 + tw(wr[j404][1], FS), tl(j404) + 16, ERRC, 4))
o.append(tag(120 + tw(wr[j404][1], FS) + 50, tl(j404), "/api/orders는 아직 없어요", ERRC, 2, 24))
LG = [("out", l) for l in logl("before", "/api/") ]
tg, tgh, _ = term(96, 196 + thh + 26, TW_, LG, FS, "npm run dev", rise(3))
o.append(tg)
bw = Browser(1330, 196, 494, "before_404", url="localhost:3000/api/orders", h_css=330, attrs=rise(4))
o.append(bw.html())
o.append(tag(1330, 196 + bw.h + 40, "404 본문의 HTML은 이 페이지예요", SRV, 4, 24, lead=False, w=494))
W("why", o, "13강까지 만든 next-cafe에 주문을 보내 볼게요. 6강에서 만든 /api/menus에 POST를 보내면 405 Method Not Allowed가 와요. 그 주소의 route.ts에는 GET 함수만 있어서 Next가 POST를 막아요. 주문용 주소라고 생각한 /api/orders로 보내면 404 Not Found가 오고, 본문은 JSON이 아니라 긴 HTML이에요. 그 주소에는 route.ts가 없어서 Next가 없는 페이지 화면을 돌려준 거예요. 같은 주소를 브라우저로 열면 오른쪽의 없는 주소예요 화면이 나와요. 지금 앱에는 밖에서 주문을 넣을 문이 없어요." + TERM + " 404 본문 HTML은 한 줄만 남기고 …로 줄였어요." + SHOT)

o = [sec("why2")] + head(P1, "Server Action의 주소와 번호는 Next가 정해요")
ba = Browser(96, 196, 560, "admin_before", url="localhost:3000/admin", h_css=470, tid="adm")
o.append(ba.html())
bt = RES["shots"]["admin_before"]["button"][3]["rect"]
cx_, cy_ = ba.pt(bt[0] + bt[2] / 2, bt[1] + bt[3] / 2)
o.append(cursor(1, cx_, cy_))
o.append(tag(96, 196 + ba.h + 40, "버튼을 누르면 toggleSoldOut(3)", ACTC, 1, 26, lead=False))
RX = 760
o.append(p(f"position:absolute;left:{RX}px;top:200px;font-size:28px;font-weight:900;color:{ACTC}", "toggleSoldOut을 부르는 번호", rise(2)))
for k, (lab, v) in enumerate([("npm run dev", RES["devActionId"]), ("npm run build", RES["buildActionId"])]):
    y = 270 + k * 150
    o.append(p(f"position:absolute;left:{RX}px;top:{y}px;font-size:24px;font-weight:700;color:{SUB}", lab, rise(2 + k)))
    o.append(chip(RX, y + 44, e(v), ACTC, rise(2 + k), fs=28))
o.append(sat_label(RX, 590, "server-reference-manifest.json에서 찾은 실제 번호", GRAY, rise(3), 22))
o.append(card(RX, 660, 1064, 250, p(f"font-size:30px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "번호가 바뀌어 키오스크나 주방 화면이 쓰기에 불편할 뿐, 막힌 것은 아니에요. 번호를 알면 누구나 불러요")
              + p(f"margin-top:14px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "그래서 값은 Server Action 안에서도 검사해요. 다른 앱이 쓸 주소는 우리가 정해서 만들고, 그게 Route Handler예요"), 4, SRV))
W("why2", o, "Server Action을 부르는 주소와 번호는 우리가 아니라 Next가 정해요. 관리 화면의 판매 중 버튼을 누르면 toggleSoldOut(3)이 불려요. 이때 브라우저는 함수 이름이 아니라 Next가 붙인 번호로 함수를 골라요. 이 프로젝트에서 그 번호를 찾아보니 npm run dev일 때와 npm run build 뒤가 서로 달랐어요. 코드를 고치거나 다시 build하면 바뀔 수 있는 번호라서, 키오스크나 주방 화면 같은 다른 앱이 쓰기에는 불편해요. 그렇다고 막힌 것은 아니에요. Server Action은 누구나 부를 수 있는 공개 POST 주소라고 11강 22~23쪽에서 배웠어요. 이 번호를 알면 curl로도 불려요. 이따 23쪽에서 toggleSoldOut을 그렇게 불러 봐요. 그래서 들어온 값은 Server Action 안에서도 검사해요. 밖에서 부를 주소는 우리가 정해서 만들고, 그게 6강에서 본 Route Handler예요." + SHOT + " 두 번호는 .next 폴더의 server-reference-manifest.json에서 읽은 실제 값이에요.")

# big picture
o = [sec("big")] + head(P1, "요청 한 통과 응답 한 통이 오가요")
for k, (x, t, sub, c) in enumerate([(96, "브라우저 Console", "fetch · curl", SND), (726, "Next 서버", "app/api/orders/route.ts", SRV), (1356, "data/orders.json", "주문을 더해요", FIL)]):
    o.append(nbox(x, 200, 468, 130, t, c, sub, None if k < 2 else 3, fs=32))
o.append(arrow(570, 265, 716, 265, SND, None, 5, 18))
o.append(arrow(1200, 265, 1346, 265, FIL, 3, 5, 18))
PV = C("post_v")
REQB = '{"customer":"하늘","items":[{"menuId":1,"qty":2},{"menuId":3,"qty":1}]}'


def anat(x, y, w, title, color, rows, order, tid):
    out = [f'<div id="{tid}"{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:3px solid {color}">'
           + p(f"font-size:30px;font-weight:900;color:{color};margin-bottom:12px", title)]
    for lab, val, c in rows:
        out.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start;gap:20px;padding:14px 0;border-top:2px solid {LINE}">'
                   + p(f"width:130px;flex:none;font-size:24px;font-weight:700;color:{SUB};line-height:1.5", lab)
                   + p(f"flex:1;font-family:{MONO};font-size:25px;line-height:1.55;color:{c};overflow-wrap:anywhere", e(val).replace(",", ",&#8203;")) + '</div>')
    return "".join(out) + '</div>'


RESB = C("post_v")["out"].strip().split(',"createdAt"')[0] + ",…}"
o.append(anat(96, 380, 840, "요청 한 통", SND, [("메서드", "POST", SND), ("주소", "/api/orders", INK), ("헤더", "Content-Type: application/json", HDR), ("본문", REQB, INK)], 1, "req"))
o.append(anat(984, 380, 840, "응답 한 통", SRV, [("상태 코드", "201 Created", OKC), ("헤더", "content-type: application/json", HDR), ("본문", RESB, INK)], 2, "res"))
o.append(svgpath("big-p", "M610,236 L670,236"))
o.append(dot(670, 236, "POST", SND, PATH(1, "big-p", 900), 20))
o.append(svgpath("big-q", "M670,296 L610,296"))
o.append(dot(610, 296, "201", OKC, PATH(2, "big-q", 900), 20))
o.append(caption(960, "메서드와 상태 코드, Content-Type, JSON 본문을 오늘 하나씩 읽어요", 4, SUB, 30))
W("big", o, "오늘의 큰 그림이에요. 왼쪽의 브라우저 Console이나 터미널의 curl이 요청 한 통을 보내요. 요청은 메서드, 주소, 헤더, 본문으로 되어 있어요. 여기서는 POST로 /api/orders에, Content-Type은 application/json, 본문은 손님 이름과 메뉴 번호, 수량을 담은 JSON 글자예요. Next 서버는 app/api/orders/route.ts의 POST 함수로 받아 data/orders.json에 주문을 더하고 응답 한 통을 돌려줘요. 응답은 상태 코드, 헤더, 본문이에요. 201 Created와 만든 주문 JSON이 와요. 이 값은 오늘 만든 API에 실제로 보낸 요청과 응답이에요. 응답 본문의 createdAt 뒤는 줄였어요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "curl -i로 GET 하나를 보내고 응답을 통째로 읽어요")
FS = 27
hl_ = C("get_empty")["out"].split("\n")
rows = [("cmd", C("get_empty")["cmd"]), ("ok2", hl_[0])] + [("hdr" if l.startswith("content-type") else "dim", l) for l in hl_[1:hl_.index("")]] + [("out", ""), ("out", body("get_empty"))]
th, thh, tl, idx, wr = T(96, 196, 1240, rows, FS, "터미널")
o.append(th)
jb = len(wr) - 1
GRP = [(1, 1, "상태 줄", OKC), (2, jb - 2, "헤더", HDR), (jb - 1, jb - 1, "빈 줄", GRAY), (jb, jb, "본문", INK)]
for k, (a_, b_, t_, c_) in enumerate(GRP):
    y1, y2 = tl(a_) - FS * 0.7, tl(b_) + FS * 0.7
    o.append(f'<div{fade(1)}{DELAY(k * 180)} style="position:absolute;left:1360px;top:{y1:.0f}px;width:8px;height:{y2 - y1:.0f}px;border-radius:4px;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:1390px;top:{(y1 + y2) / 2 - 18:.0f}px;font-size:{30 if b_ > a_ else 26}px;line-height:36px;font-weight:900;color:{c_};white-space:nowrap", t_, fade(1) + DELAY(k * 180 + 100)))
jc = next(j for j, (k, l) in enumerate(wr) if l.startswith("content-type"))
o.append(box(2, 112, tl(jc) - 18, tw(wr[jc][1], FS) + 18, 36, HDR, 4, 8))
o.append(tag(1390, 196 + thh + 50, "본문은 JSON, 빈 목록 [ ]", HDR, 2, 26, lead=False))
o.append(why("-i를 붙이면 본문만이 아니라 상태 줄과 헤더까지 같이 봐서 무엇이 왔는지 알아요", 3))
W("min1", o, "가장 작은 예제부터 해요. 오늘 만든 GET /api/orders에 curl -i로 요청을 보내요. -i를 빼면 본문 []만 보여요. -i를 붙이면 응답 한 통이 통째로 보여요. 첫 줄은 상태 줄이에요. HTTP/1.1 200 OK는 잘 줬다는 뜻이에요. 그 아래는 헤더예요. 이름: 값 모양으로 한 줄에 하나씩 와요. 그중 content-type: application/json이 본문은 JSON 글자라는 표시예요. Vary, Date 같은 줄은 Next와 Node가 붙이는 줄이라 오늘은 지나가요. 헤더가 끝나면 빈 줄이 하나 있고, 그 아래가 본문이에요. 아직 주문이 없어서 빈 배열이에요." + TERM)

o = [sec("min2")] + head(P2, "Console에서 fetch로 주문 하나를 넣으면 201이 와요")
items = [("in", "\n".join(POSTC))] + [crow("practice")[0]]
FC = 22
ch, chh, cg = cons(96, 196, 1260, items, FC, url="localhost:3000")
o.append(ch)
ry, rh = cg[1]
LOGT = items[1][1]
lx = 96 + 18 + 26 + 8
o.append(underline(1, lx, lx + tw("201", FC), ry + rh - 12, OKC, 5))
o.append(tag(1380, ry + rh / 2 - 60, "201 · 새로 만들었어요", OKC, 1, 28, lead=False))
o.append(underline(2, lx + tw("201 ", FC), lx + tw("201 true", FC), ry + rh - 12, OKC, 5))
o.append(tag(1380, ry + rh / 2, "res.ok는 true", OKC, 2, 28, lead=False))
o.append(underline(3, lx + tw(LOGT[:LOGT.index("total")], FC), lx + tw(LOGT[:LOGT.index("total") + len("total: 14500")], FC), ry + rh - 12, SRV, 5))
o.append(tag(1380, ry + rh / 2 + 60, "합계는 서버가 계산", SRV, 3, 28, lead=False))
o.append(sat_label(1380, ry + rh / 2 + 110, "4500 × 2 + 5500", SRV, fade(3), 24))
o.append(why("Console에서 먼저 보내 보면 화면을 만들기 전에 API가 맞게 답하는지 알아요", 4))
W("min2", o, "이번에는 브라우저에서 보내요. localhost:3000을 연 탭에서 F12를 눌러 Console을 열고 fetch를 쳐요. method는 POST, headers에는 Content-Type: application/json, body에는 JSON.stringify로 바꾼 주문을 넣어요. 보낸 것은 손님 이름과 메뉴 번호, 수량뿐이에요. 응답의 res.status는 201, 새로 만들었다는 뜻이에요. res.ok는 200번대라서 true예요. 받은 주문에는 서버가 채운 id, 합계, 상태가 들어 있어요. 합계 14500은 아메리카노 4500원 두 잔과 모카 5500원이에요. README의 실습 코드는 이어서 PATCH, DELETE, 틀린 주문까지 보내요. 다음 장들에서 하나씩 봐요." + CONS + " Console이 접어 보여 주는 items: Array(2)는 펼치면 메뉴 두 줄이 나와요.")

o = [sec("min3")] + head(P2, "dev 서버 터미널에는 요청마다 한 줄이 찍혀요")
L0 = logl("console_practice", "/api/")
first = L0[0].strip()
m_ = re.match(r"(\S+) (\S+) (\d+) in (\S+) (.*)", first)
parts_ = [(m_.group(1), "메서드", SND), (m_.group(2), "주소", INK), (m_.group(3), "상태 코드", OKC), ("in " + m_.group(4), "걸린 시간", GRAY)]
x = 96
for k, (t_, lab, c_) in enumerate(parts_):
    wdt = tw(t_, 44) + 44
    o.append(p(f"position:absolute;left:{x}px;top:220px;padding:10px 22px;border-radius:12px;background:#FFFFFF;border:3px solid {c_};font-family:{MONO};font-size:44px;font-weight:700;color:{c_};white-space:nowrap", e(t_)))
    o.append(p(f"position:absolute;left:{x}px;top:322px;font-size:28px;font-weight:700;color:{c_}", lab, fade(1) + DELAY(k * 150)))
    x += wdt + 30
o.append(p(f"position:absolute;left:{x}px;top:240px;font-family:{MONO};font-size:26px;color:{GRAY};white-space:nowrap", e(m_.group(5))))
LR = [("dim", l) if "menus.json" in l else ("err" if " 400 " in l else "out", l) for l in logl("console_practice")]
tg, tgh, tgl = term(96, 430, 1728, LR, 27, "npm run dev", rise(2))
o.append(tg)
j4 = next(j for j, (k, l) in enumerate(LR) if " 400 " in l)
o.append(tag(96 + 24 + tw(LR[j4][1], 27) + 40, tgl(j4), "qty가 0인 주문이라 zod에 걸렸어요", ERRC, 3, 26))
jm = next(j for j, (k, l) in enumerate(LR) if "menus.json" in l)
o.append(tag(96 + 24 + tw(LR[jm][1], 27) + 40, tgl(jm), "addOrder가 메뉴를 읽을 때 찍은 줄(7강)", GRAY, 4, 24))
o.append(why("응답이 이상하면 이 줄부터 봐요. 서버가 무슨 메서드와 주소를 받았는지 바로 보여요", 5))
W("min3", o, "Console에서 요청을 보내는 동안 npm run dev 터미널을 보면 요청마다 한 줄이 찍혀요. 맨 앞이 메서드, 그다음이 주소, 그다음이 상태 코드, in 뒤가 걸린 시간이에요. 괄호 안은 그 시간 중 Next가 쓴 시간과 우리 코드가 쓴 시간이에요. README 실습 코드의 네 요청이 차례로 POST 201, PATCH 200, DELETE 204, POST 400으로 찍혔어요. 마지막 400은 qty를 0으로 보낸 주문이에요. 그 위의 menus.json에서 메뉴를 읽어요는 7강에서 getMenus에 넣어 둔 로그예요. 주문을 넣을 때 메뉴를 읽어서 찍혔어요. 응답이 이상하면 브라우저보다 이 줄을 먼저 보면 서버가 무엇을 받았는지 알 수 있어요." + DEVLOG + " 저장된 메뉴를 쓸 때 앞에 붙는 Cache 줄은 뺐어요.")

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("methods")] + head(P3, "같은 주소라도 메서드가 다르면 다른 일을 해요")
MT = [("GET", "읽기", "없어요", "/api/orders", "200과 주문 목록", OKC), ("POST", "새로 넣기", "손님 이름, 메뉴 번호, 수량", "/api/orders", "201과 만든 주문", OKC),
      ("PATCH", "일부만 바꾸기", '{"status":"완료"}', "/api/orders/1", "200과 바뀐 주문", OKC), ("DELETE", "지우기", "없어요", "/api/orders/1", "204, 본문 없음", OKC)]
hdrs = ["메서드", "하는 일", "본문", "주소", "잘되면"]
WS = [240, 290, 470, 360, 368]
RH = 150
rows_ = ['<div style="height:70px;display:flex;flex-direction:row;align-items:center">' + "".join(p(f"width:{w_}px;font-size:24px;font-weight:700;color:{GRAY}", h_) for w_, h_ in zip(WS, hdrs)) + '</div>']
for k, (m1, d1, b1, a1, r1, c1) in enumerate(MT):
    rows_.append(f'<div style="height:{RH}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + f'<div style="width:{WS[0]}px">' + p(f"display:inline-block;padding:6px 16px;border-radius:10px;background:{SND};font-family:{MONO};font-size:32px;font-weight:700;color:#FFFFFF", m1) + '</div>'
                 + p(f"width:{WS[1]}px;font-size:34px;font-weight:700;color:{INK}", d1)
                 + p(f"width:{WS[2]}px;font-family:{MONO if b1.startswith('{') else SANS};font-size:26px;color:{SUB}", e(b1))
                 + p(f"width:{WS[3]}px;font-family:{MONO};font-size:28px;color:{INK}", e(a1))
                 + p(f"flex:1;font-size:28px;color:{c1};font-weight:700", e(r1)) + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
AX = 96 + sum(WS[:3])
o.append(box(2, AX - 12, 196 + 70 + 14, 330, 2 * RH - 28, SRV, 4, 10))
o.append(box(3, AX - 12, 196 + 70 + 2 * RH + 14, 330, 2 * RH - 28, SRV, 4, 10))
o.append(caption(900, "HTML과 CSS 5강의 form method=\"get\"과 \"post\"에 PATCH와 DELETE가 더해졌어요", 4, SUB, 30))
W("methods", o, "요청의 첫 칸은 메서드예요. 메서드는 이 요청으로 무엇을 하고 싶은지 말해요. GET은 읽기, POST는 새로 넣기, PATCH는 일부만 바꾸기, DELETE는 지우기예요. 우리 API는 GET과 POST가 /api/orders 한 주소를 같이 써요. 같은 주소라도 메서드가 다르면 다른 일을 해요. PATCH와 DELETE는 3강에서 배운 [id] 폴더를 써서 /api/orders/1처럼 주문 번호가 붙은 주소를 써요. HTML과 CSS 5강에서 form의 method로 get과 post를 봤죠. HTML 폼은 그 둘만 보낼 수 있고, fetch와 curl은 PATCH와 DELETE도 보내요. 본문은 POST와 PATCH에만 있어요. PATCH는 바꿀 칸만 보내요. 이 덱의 PATCH는 주문 상태만 바꿔요.")

o = [sec("status")] + head(P3, "상태 코드 첫 자리로 어디를 고칠지 알아요")
GR3 = [("2", "잘됐어요", OKC, [("200", "OK", "GET, PATCH"), ("201", "Created", "POST"), ("204", "No Content", "DELETE")]),
       ("4", "보낸 쪽이 틀렸어요", ERRC, [("400", "Bad Request", body("post_soldout")), ("404", "Not Found", body("patch_404")), ("405", "Method Not Allowed", "PUT /api/orders")]),
       ("5", "서버 코드가 터졌어요", ERRC, [("500", "Internal Server Error", "orders.json이 깨짐, return 빠뜨림")])]
for g, (d_, mean, c_, items_) in enumerate(GR3):
    x = 96 + g * 586
    at = rise(g + 1)
    o.append(p(f"position:absolute;left:{x}px;top:196px;font-size:34px;font-weight:900;color:{c_}", f"{d_}로 시작 · {mean}", at))
    for k, (n_, t_, ex_) in enumerate(items_):
        y = 262 + k * 222
        o.append(card(x, y, 556, 200, p(f"font-family:{MONO};font-size:54px;font-weight:900;color:{c_};line-height:1", n_ + p(f"display:inline;font-family:{SANS};font-size:26px;font-weight:700;color:{INK};margin-left:16px", t_).replace("<p", "<span").replace("</p>", "</span>"))
                      + p(f"margin-top:16px;font-family:{MONO if ex_.startswith('{') else SANS};font-size:22px;line-height:1.4;color:{SUB};word-break:break-all", e(ex_)), None, c_, at + f' id="st{n_}"'))
o.append(card(96 + 2 * 586, 484, 556, 422, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "4로 시작하면 보내는 쪽을, 5로 시작하면 서버 코드를 고쳐요")
              + p(f"margin-top:14px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "fetch와 curl은 어느 번호든 응답이 오면 받아요. 번호는 우리가 읽어야 해요"), 4, GRAY))
W("status", o, "응답의 첫 칸은 상태 코드예요. Docker와 데이터베이스 3강에서 200과 404를 봤어요. 오늘은 여섯 개와 405를 써요. 2로 시작하면 잘된 거예요. GET과 PATCH는 200, 새로 만든 POST는 201, 지운 DELETE는 줄 본문이 없어서 204예요. 4로 시작하면 보낸 쪽이 틀린 거예요. 품절 메뉴나 형식이 틀린 주문은 400, 없는 주문 번호는 404, 만들지 않은 메서드는 405예요. 5로 시작하면 서버 코드가 터진 거예요. 첫 자리만 봐도 손님 쪽과 서버 쪽 중 어디를 고칠지 알아요. 카드 아래의 예시는 오늘 만든 API에서 실제로 받은 응답이에요.")

o = [sec("ctype")] + head(P3, "Content-Type은 본문이 무슨 글자인지 알려 줘요")
FS = 21
er = [l for l in C("post_v")["err"].split("\n") if l.startswith(">") or l.startswith("<")]
er = [l for l in er if not any(s in l for s in ("Vary", "Date", "Connection", "Keep-Alive", "Transfer-Encoding"))]
rows = [("cmd", C("post_v")["cmd"].replace("-X POST ", ""))]
for l in er:
    k_ = "hdr" if "ontent-Type" in l or "ontent-type" in l else ("ok2" if "201" in l else ("cmdc" if l.startswith(">") else "out"))
    rows.append((k_, l))
rows.append(("out", C("post_v")["out"].strip()))
th, thh, tl, idx, wr = T(96, 196, 1240, rows, FS, "터미널 · curl -v")
o.append(th)
jq = next(j for j, (k, l) in enumerate(wr) if l.startswith("> Content-Type"))
jr = next(j for j, (k, l) in enumerate(wr) if l.startswith("< content-type"))
o.append(tag(1370, tl(jq), "보내는 본문은 JSON 글자예요", HDR, 1, 26, lead=False))
o.append(link(1, 120 + tw(wr[jq][1], FS) + 14, tl(jq), 1360, tl(jq), HDR, 4))
o.append(tag(1370, tl(jr), "받는 본문도 JSON이에요", HDR, 2, 26, lead=False))
o.append(link(2, 120 + tw(wr[jr][1], FS) + 14, tl(jr), 1360, tl(jr), HDR, 4))
o.append(card(1370, tl(jr) + 70, 454, 150, p(f"font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", "응답 헤더는 Response.json이 붙여 줘요. 요청 헤더는 보내는 쪽이 적어요"), 3, HDR))
W("ctype", o, "curl에 -v를 붙이면 보내는 요청까지 보여요. 꺾쇠 >로 시작하는 줄이 내가 보낸 요청, <로 시작하는 줄이 받은 응답이에요. 요청 첫 줄에 메서드 POST와 주소가 있고, 아래에 헤더가 있어요. -H로 적은 Content-Type: application/json은 본문이 JSON 글자라는 표시예요. Content-Length 73은 본문의 바이트 수예요. 글자는 69자인데 한글 하늘이 한 자에 3바이트라 73이에요. 응답의 content-type: application/json은 Route Handler의 Response.json이 붙여 줬어요. 요청 헤더는 보내는 쪽이 직접 적어야 하고, 응답 헤더는 Response.json이 알아서 붙여요. curl은 -d가 있으면 POST로 보내서 -X POST가 없어도 같아요. -v에서는 그런 안내가 한 줄 나와서 이 장의 명령은 -X POST를 빼고 보냈어요." + TERM + " -v의 연결 안내 줄(*)과 Vary, Date 같은 헤더 줄은 줄였어요.")

o = [sec("fetchopts")] + head(P3, "fetch의 method, headers, body가 요청 한 통이 돼요")
ef = Ed(96, 196, 900, POSTC[:12], fname="Console", fs=26, path="localhost:3000 · F12 · Console")
o.append(ef.html())
REQ0 = RES["console"]["practice"]["requests"][0]
SECS = [("General", [("Request URL", REQ0["url"], INK), ("Request Method", REQ0["method"], SND)]),
        ("Request Headers", [("content-type", REQ0["headers"]["content-type"], HDR)]),
        ("Request Payload", [("", REQ0["body"], INK)])]
NX = 1036
nh, nhh, ng = netp(NX, 196, 1824 - NX, SECS, 22, name="orders")
o.append(nh)
ytop = lambda k_: ng[k_][0] + ng[k_][1] / 2
EX_ = ef.left + ef.w + 8
o.append(link(1, EX_, ef.cy(ef.find("method")), NX + 40, ytop("Request Method"), SND, 4))
o.append(link(2, EX_, ef.cy(ef.find("headers")), NX + 40, ytop("content-type"), HDR, 4))
o.append(link(3, EX_, ef.cy(ef.find("body")), NX + 40, ng[""][0] + 16, INK, 4))
o.append(why("body에 객체를 그대로 못 넣어서 JSON.stringify로 글자를 만들고, 그 글자라고 Content-Type에 적어요", 4))
W("fetchopts", o, "fetch의 두 번째 인자에 적은 세 칸이 요청 한 통이 돼요. method에 적은 POST가 요청의 메서드, headers에 적은 Content-Type이 요청 헤더, body가 본문이에요. 오른쪽은 Chrome이 실제로 보낸 요청을 Network 탭 모양으로 그린 거예요. body에 넣은 객체는 JSON.stringify가 JSON 글자로 바꿔서, Payload에 따옴표가 붙은 글자로 보여요. method를 적지 않으면 GET, headers를 적지 않으면 브라우저가 정한 값이 가요. 그 둘을 빠뜨리면 어떻게 되는지는 7파트에서 봐요." + NET + " 코드 칸은 Console에 친 코드를 VS Code처럼 색을 입혀 보여 줘요.")

o = [sec("resok")] + head(P3, "fetch는 404가 와도 멈추지 않아요")
NF = RES["console"]["notfound"]["code"]
OK_ = RES["console"]["okcheck"]["code"]
FR = 23
CW = 1240
c1, c1h, g1 = cons(96, 196, CW, [("in", NF)] + crow("notfound"), FR)
Y2 = 196 + c1h + 34
c2, c2h, g2 = cons(96, Y2, CW, [("in", OK_)] + crow("okcheck"), FR, attrs=rise(2))
o.append(c1)
o.append(c2)
y_, h_ = g1[2]
LX = 96 + 18 + 26 + 8
o.append(underline(1, LX, LX + tw("404 false", FR), y_ + h_ - 10, ERRC, 5))
o.append(tag(1380, y_ + h_ / 2 - 40, "확인하지 않으면 다음 줄로 그냥 가요", ERRC, 1, 26, lead=False, w=444))
y2_, h2_ = g2[0]
o.append(box(2, 96 + 52 - 8, y2_ + 10 + 1 * FR * 1.45 - 4, tw("if (!res.ok) {", FR) + 16, FR * 1.45 + 8, SND, 4, 8))
o.append(tag(1380, y2_ + 10 + 1.5 * FR * 1.45 - 20, "res.ok로 실패일 때만 따로 처리해요", SND, 2, 26, lead=False, w=444))
o.append(card(96, max(Y2 + c2h + 40, 860), 1728, 96, p(f"font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "빨간 첫 줄은 응답이 4xx라고 브라우저가 알려 주는 줄이에요. 코드를 멈추는 오류가 아니에요"), 3, GRAY, pad="22px 30px"))
W("resok", o, "fetch에서 꼭 알아 둘 점이에요. fetch는 응답이 오기만 하면 400이든 404든 멈추지 않아요. 위 창은 없는 99번 주문을 지운 거예요. 응답 404가 왔지만 res.json()까지 그대로 실행되고 false와 오류 본문이 찍혀요. React 14강에서 본 res.ok가 여기서 쓰여요. res.ok는 상태 코드가 200번대면 true, 아니면 false예요. 아래 창처럼 if (!res.ok)로 실패일 때만 따로 처리해요. 두 창 모두 빨간 줄은 Chrome이 4xx 응답을 받았다고 알려 주는 줄이고, 코드를 멈추는 오류는 아니에요. fetch가 멈추는 건 서버에 닿지 못했을 때예요." + CONS + " 빨간 첫 줄은 DevTools가 보여 주는 모양대로 메서드, 주소, 상태로 그렸어요.")

o = [sec("curlopts")] + head(P3, "curl은 -X, -H, -d로 fetch와 같은 세 칸을 채워요")
CMD = C("patch_200")["cmd"]
TOK = [("curl", None, INK), ("-i", "상태 줄과 헤더도", GRAY), ("-X PATCH", "method", SND), ("http://localhost:3000/api/orders/1", "주소", INK),
       ('-H "Content-Type: application/json"', "headers", HDR), ("-d '{\"status\":\"완료\"}'", "body", INK)]
x, y = 96, 220
for k, (t_, lab, c_) in enumerate(TOK):
    wdt = max(tw(t_, 30) + 30, tw(lab, 26) if lab else 0)
    if x + wdt > 1824:
        x, y = 96, y + 150
    o.append(p(f"position:absolute;left:{x}px;top:{y}px;padding:8px 14px;border-radius:10px;background:#FFFFFF;border:3px solid {c_ if lab else LINE};font-family:{MONO};font-size:30px;font-weight:700;color:{c_};white-space:nowrap", e(t_)))
    if lab:
        o.append(p(f"position:absolute;left:{x}px;top:{y + 74}px;font-family:{MONO if lab in ('method', 'headers', 'body') else SANS};font-size:26px;font-weight:700;color:{c_}", e(lab), fade(1) + DELAY(k * 120)))
    x += wdt + 22
TY = y + 150
rows = http_rows("patch_200", cmd=False)
th, thh, tl, idx, wr = T(96, TY, 1728, rows, 25, "터미널 · 응답", rise(2))
o.append(th)
xx, yy, ww, hh = tword(96, 25, wr, tl, '"status":"완료"')
o.append(box(3, xx - 4, yy + 2, ww + 8, hh - 4, OKC, 4, 8))
o.append(why("-d를 쓰면 curl이 알아서 POST로 보내요. PATCH와 DELETE는 -X로 꼭 적어요", 4))
W("curlopts", o, "터미널의 curl도 같은 세 칸을 채워요. -X 뒤가 메서드, -H 뒤가 헤더 한 줄, -d 뒤가 본문이에요. fetch의 method, headers, body와 짝이 맞아요. -i는 응답의 상태 줄과 헤더도 보여 달라는 뜻이에요. -X를 빼면 curl은 GET으로 보내고, -d가 있으면 POST로 보내요. 그래서 PATCH와 DELETE는 -X로 꼭 적어요. 본문의 JSON은 작은따옴표로 감싸서 안의 큰따옴표가 그대로 가게 해요. 이 명령으로 주문 1번의 상태를 완료로 바꿨고 200과 바뀐 주문이 왔어요. 이 장의 명령은 macOS 터미널과 Windows Git Bash에서 쳐요." + TERM + HCUT)

# =====================================================================================================================
# Part 4: write API
# =====================================================================================================================
o = [sec("routefile")] + head(P4, "route.ts에서 내보낸 함수 이름이 곧 메서드예요")
EX = [(0, "app", "open", None), (1, "api", "open", None), (2, "orders", "open", None), (3, "route.ts", "file", SRV, ' id="r1"'), (3, "[id]", "open", None), (4, "route.ts", "file", SRV, ' id="r2"'),
      (0, "data", "open", None), (1, "orders.json", "file", FIL), (1, "orders.ts", "file", FIL)]
eh, eys, ehh = explorer(96, 196, 440, EX, 24)
o.append(eh)
MAP = [("GET", "export async function GET()", "/api/orders", 0), ("POST", "export async function POST(request: Request)", "/api/orders", 0),
       ("PATCH", "export async function PATCH(request, { params })", "/api/orders/[id]", 1), ("DELETE", "export async function DELETE(_request, { params })", "/api/orders/[id]", 1)]
for k, (m1, sig, addr, f_) in enumerate(MAP):
    y = 210 + k * 120 + (30 if f_ else 0)
    at = rise(1 if f_ == 0 else 2)
    o.append(p(f"position:absolute;left:600px;top:{y}px;padding:6px 16px;border-radius:10px;background:{SND};font-family:{MONO};font-size:26px;font-weight:700;color:#FFFFFF", m1, at))
    o.append(p(f"position:absolute;left:770px;top:{y + 4}px;font-family:{MONO};font-size:24px;color:{SRV};white-space:nowrap", e(sig), at))
    o.append(p(f"position:absolute;left:770px;top:{y + 44}px;font-family:{MONO};font-size:22px;color:{SUB};white-space:nowrap", e(addr), at))
o.append(arrow(540, eys[3], 590, 236, SRV, 1, 4, 14))
o.append(arrow(540, eys[5], 590, 506, SRV, 2, 4, 14))
FS = 24
rows = [("cmd", C("put_405")["cmd"]), ("err", status("put_405")), ("cmd", C("get_id_405")["cmd"]), ("err", status("get_id_405"))]
th, thh, tl, idx, wr = T(96, 710, 1728, rows, FS, "터미널 · 함수가 없는 메서드", rise(3))
o.append(th)
o.append(why("파일 위치가 주소, 함수 이름이 메서드라서 어떤 요청을 받는지 파일만 보고 알아요", 4))
W("routefile", o, "Route Handler는 6강에서 GET 하나로 처음 만들었어요. 규칙은 두 가지예요. 폴더 위치가 주소예요. app/api/orders/route.ts는 /api/orders, app/api/orders/[id]/route.ts는 /api/orders/1 같은 주소예요. 그리고 그 파일에서 내보낸 함수 이름이 받는 메서드예요. GET 함수가 GET 요청을, POST 함수가 POST 요청을 받아요. 함수가 없는 메서드로 보내면 Next가 405로 막아요. /api/orders에는 PUT이 없고, /api/orders/1에는 GET이 없어서 둘 다 405가 왔어요. 주문 데이터는 data/orders.json에 두고, 읽고 쓰는 함수는 data/orders.ts에 모아요." + TERM)

o = [sec("get")] + head(P4, "GET은 await connection()으로 요청마다 실행해요")
eg = ed("app/api/orders/route.ts", left=96, top=196, w=900, fs=30, lines=[F("app/api/orders/route.ts")[0], ""] + F("app/api/orders/route.ts")[16:21], name="route.ts")
o.append(eg.html())
o.append(eg.lsp(1, eg.find("connection();")))
o.append(eg.lsp(2, eg.find("getOrders")))
o.append(eg.lsp(3, eg.find("Response.json")))
o.append(lspot_off(4))
BL_ = RES["build"]["out"].split("\n")
RT = [l for l in BL_ if l.startswith("Route (app)") or any(s in l for s in ("/admin", "/api/menus", "/api/orders"))]
LEG = [l for l in BL_ if l.startswith("○  (Static)") or l.startswith("ƒ  (Dynamic)")]
rows = [("cmd", "npm run build"), ("dim", "…")] + [("out", l) for l in RT] + [("out", "")] + [("dim", l) for l in LEG]
tb_, tbh_, tbl_ = term(1040, 196, 784, rows, 23, "next-cafe · npm run build", rise(4))
o.append(tb_)
jo = next(j for j, (k, l) in enumerate(rows) if l.endswith("/api/orders"))
jm = next(j for j, (k, l) in enumerate(rows) if "/api/menus" in l)
o.append(box(5, 1052, tbl_(jo) - 19, 350, 23 * 1.5 * 2 + 4, SRV, 4, 8))
o.append(tag(1040, 196 + tbh_ + 44, "ƒ 요청마다 · ○ 1h 1d는 7강의 저장", SRV, 5, 24, lead=False))
o.append(why("await connection()을 적어 두면 주문 목록은 늘 새로 읽는다는 뜻이 코드에 남아요", 5))
W("get", o, "GET부터 봐요. await connection()은 next/server에서 가져오는 함수예요. 이 GET은 손님 요청이 올 때마다 실행한다는 뜻이에요. 그다음 getOrders로 orders.json을 읽고 Response.json으로 돌려줘요. Response.json은 상태 코드를 적지 않으면 200이에요. npm run build의 Route 표를 보면 /api/menus는 ○에 1h 1d, 7강에서 붙인 저장이에요. /api/orders와 /api/orders/[id]는 ƒ, 요청마다 실행이에요. 주문은 계속 바뀌니까 미리 만들어 두면 안 돼요. 사실 지금 코드는 readFile만으로도 ƒ가 돼요. connection()을 빼고 build해 봐도 ƒ였어요. 그래도 주문 목록은 늘 새로 읽는다는 뜻을 코드에 남겨 둬요." + TERM + " build 출력은 Route 표의 관련 줄만 남겼어요.")

o = [sec("post")] + head(P4, "POST는 request.json()으로 읽고 zod로 검사해요")
ep = ed("app/api/orders/route.ts", left=96, top=196, w=1000, fs=25, a=22, b=31, name="route.ts")
o.append(ep.html())
es = ed("app/api/orders/route.ts", left=1130, top=196, w=694, fs=22, a=4, b=15, name="route.ts", attrs=rise(2))
o.append(es.html())
o.append(ep.lsp(1, ep.find("request.json")))
o.append(ep.lsp(2, ep.find("safeParse")))
o.append(ep.lsp(3, ep.find("if (!result"), 5, ERRC))
o.append(lspot_off(4))
FS = 21
rows = http_rows("post_zod")
TY_ = 196 + ep.h + 28
th, thh, tl, idx, wr = T(96, TY_, 1000, rows, FS, "터미널", rise(4))
o.append(th)
o.append(tag(1130, TY_ + 60, "이름이 비고 메뉴가 없어서 400", ERRC, 4, 26, lead=False, w=694))
o.append(why(".catch(() => null)을 붙이면 JSON이 아닌 본문도 500 대신 400으로 답해요", 5))
W("post", o, "POST 함수는 request를 받아요. await request.json()이 요청 본문을 JSON으로 읽어 객체로 만들어요. 본문이 JSON이 아니면 request.json()이 오류를 던지는데, .catch(() => null)로 잡아서 body를 null로 둬요. 그다음 12강에서 배운 zod로 검사해요. 손님 이름은 공백을 빼고 한 글자 이상, items는 메뉴 번호와 1 이상의 수량이 든 배열이고 하나 이상이에요. 검사에 떨어지면 400과 오류 문구를 돌려줘요. 오른쪽 위가 검사 규칙이에요. 아래 터미널처럼 이름이 비고 메뉴가 없는 주문은 400이 와요. 손님이 보낸 값은 믿지 않고 서버에서 다시 검사해요. 화면의 폼이 막아도 Console이나 curl로는 무엇이든 보낼 수 있어요." + TERM + HCUT)

o = [sec("fill")] + head(P4, "이름과 가격은 손님이 아니라 서버가 채워요")
ea = ed("data/orders.ts", left=96, top=196, w=1000, fs=25, a=39, b=50, name="orders.ts")
o.append(ea.html())
o.append(ea.lsp(1, ea.find("menus.find")))
o.append(ea.lsp(2, ea.find("if (!menu)"), 3, ERRC))
o.append(ea.lsp(3, ea.find("if (menu.soldOut)"), 3, ERRC))
o.append(ea.lsp(4, ea.find("return {"), 1, SRV))
FS = 22
rows = http_rows("post_price")
th, thh, tl, idx, wr = T(1130, 196, 694, rows, FS, "터미널")
o.append(th)
x1 = tword(1130, FS, wr, tl, '"price":100')
o.append(box(5, x1[0] - 4, x1[1] + 2, x1[2] + 8, x1[3] - 4, ERRC, 4, 8))
x2 = tword(1130, FS, wr, tl, '"price":4800')
o.append(box(5, x2[0] - 4, x2[1] + 2, x2[2] + 8, x2[3] - 4, OKC, 4, 8))
o.append(tag(1130, 196 + thh + 40, "100원을 보내도 4800원", SRV, 5, 26, lead=False))
o.append(sat_label(1130, 196 + thh + 84, "zod의 z.object는 정하지 않은 칸(price)을 버려요", GRAY, fade(5), 22))
o.append(sat_label(1130, 196 + thh + 124, "id는 남아 있는 주문의 가장 큰 번호에 1을 더한 값이에요", GRAY, fade(5), 22))
o.append(why("가격과 합계를 서버가 메뉴에서 채워야 아무나 값을 바꿔 보내도 소용없어요", 5))
W("fill", o, "검사를 통과한 주문은 data/orders.ts의 addOrder로 가요. 손님이 보낸 것은 메뉴 번호와 수량뿐이에요. addOrder는 getMenus로 메뉴를 읽어 번호에 맞는 메뉴를 찾아요. 없는 번호면 OrderError를 던지고, 품절이면 역시 OrderError를 던져요. OrderError는 Error를 이어받은 우리 오류예요. 이름과 가격은 메뉴에서 채워요. 이 장에는 가운데 부분만 보이고, data/orders.ts 전체는 이 챕터 README의 실습 1에 있어요. 오른쪽은 가격을 100원으로 몰래 보낸 주문이에요. zod의 z.object는 스키마에 없는 칸을 버려서 price는 서버에 닿지도 않고, 메뉴의 4800원이 들어갔어요. 가격과 합계를 손님이 보낸 값으로 정하면 누구나 100원에 살 수 있어요. 주문 번호는 남아 있는 주문의 가장 큰 번호에 1을 더해요. 이 장면은 1번 주문이 남아 있을 때라 2번이고, 1번을 지운 뒤에 보냈다면 다시 1번이에요." + TERM + HCUT)

o = [sec("r201")] + head(P4, "잘되면 201, 우리가 던진 OrderError는 400이에요")
er_ = ed("app/api/orders/route.ts", left=96, top=196, w=1300, fs=24, a=32, b=41, name="route.ts")
o.append(er_.html())
o.append(er_.lsp(1, er_.find("status: 201"), 1, OKC))
o.append(er_.lsp(3, er_.find("instanceof"), 3, ERRC))
o.append(er_.lsp(4, er_.find("throw error"), 1, GRAY))
o.append(lspot_off(5))
FS = 22
rows = []
for k, l in http_rows("post_soldout", keep=(), blank=False) + http_rows("post_nomenu", keep=(), blank=False):
    a, d, b = l.partition(" -d ")
    rows += [(k, a + " \\"), ("cmdc", "  -d " + b)] if d else [(k, l)]
th, thh, tl, idx, wr = T(96, 196 + er_.h + 28, 1728, rows, FS, "터미널", rise(2))
o.append(th)
o.append(tag(1440, er_.cy(er_.find("throw error")) - 20, "그 밖의 오류는 다시 던져서 500으로", GRAY, 4, 26, lead=False, w=384))
W("r201", o, "addOrder를 try로 감싸요. 잘되면 Response.json의 두 번째 인자에 status: 201을 적어 돌려줘요. 새로 만들었다는 뜻이에요. addOrder가 OrderError를 던지면 catch로 와요. 자바스크립트 10강에서 본 try와 catch예요. instanceof로 우리가 던진 OrderError인지 확인하고, 맞으면 그 메시지를 400으로 돌려줘요. 품절인 라떼(2번)를 보내면 라떼는 지금 품절이에요, 없는 9번을 보내면 9번 메뉴는 없어요가 와요. 둘 다 보낸 쪽이 고칠 일이라 400이에요. 그 밖의 오류, 예를 들어 orders.json이 깨진 경우는 throw error로 다시 던져요. 그러면 Next가 500으로 답하고 터미널에 오류를 찍어요. 그 장면은 8파트에서 봐요." + TERM + " 응답 헤더는 상태 줄만 남겼어요.")

o = [sec("patch")] + head(P4, "[id]의 PATCH는 상태만 바꾸고, 없는 번호는 404예요")
eP = ed("app/api/orders/[id]/route.ts", left=96, top=196, w=900, fs=21, a=3, b=27, name="route.ts", path="next-cafe › app › api › orders › [id] › route.ts")
o.append(eP.html())
o.append(eP.lsp(1, eP.find("z.enum")))
o.append(eP.lsp(2, eP.find("await params")))
o.append(eP.lsp(3, eP.find("if (!order)"), 3, ERRC))
o.append(lspot_off(4))
FS = 19
rows = []
for n_ in ("patch_200", "patch_400", "patch_404"):
    rows += http_rows(n_, keep=(), blank=False) + [("out", "")]
th, thh, tl, idx, wr = T(1030, 196, 794, rows[:-1], FS, "터미널", rise(4))
o.append(th)
W("patch", o, "주문 번호가 붙은 주소는 app/api/orders/[id]/route.ts가 받아요. 3강에서 배운 [id] 폴더예요. PATCH는 주문의 일부만 바꾸는 메서드예요. 우리 PATCH는 상태 하나만 받아요. zod의 z.enum으로 준비 중이나 완료만 통과시키고, 다른 값이면 400이에요. 주소의 번호는 await params로 꺼내요. 주소에서 온 값은 글자라서 Number로 바꿔 찾아요. 그런 주문이 없으면 404, 있으면 바꾼 주문을 200으로 돌려줘요. 오른쪽은 1번을 완료로 바꾼 200, 배달 중이라는 없는 상태의 400, 없는 99번의 404예요. 이 주소는 17강과 18강의 주방 화면이 그대로 써요." + TERM + " 응답 헤더는 상태 줄만 남겼어요." + " RouteContext는 Next가 폴더 이름을 보고 params의 모양을 알려 주는 타입이에요. 위쪽 import 두 줄과 아래쪽 DELETE까지 든 파일 전체는 README의 실습 3에 있어요.")

o = [sec("delete")] + head(P4, "DELETE는 본문 없는 204로 답해요")
eD = ed("app/api/orders/[id]/route.ts", left=96, top=196, w=900, fs=28, a=28, b=39, name="route.ts", path="next-cafe › app › api › orders › [id] › route.ts")
o.append(eD.html())
o.append(eD.boxw(1, eD.find("new Response"), "new Response(null, { status: 204 })", OKC))
FS = 24
d2 = C("delete_204")["out"].split("\n")
rows = [("cmd", C("delete_204")["cmd"]), ("ok2", d2[0]), ("dim", "(content-type 줄도 본문도 없어요)"), ("out", ""),
        ("cmd", C("delete_404")["cmd"])] + http_rows("delete_404", cmd=False, blank=False)
th, thh, tl, idx, wr = T(1040, 196, 784, rows, FS, "터미널", rise(2))
o.append(th)
o.append(tag(1040, 196 + thh + 40, "같은 번호를 한 번 더 지우면 404", ERRC, 3, 26, lead=False))
o.append(sat_label(1040, 196 + thh + 84, "주소 끝에는 201 응답에서 받은 id를 넣어요. 1번을 먼저 지웠다면 여기도 1번이에요", GRAY, fade(3), 22))
o.append(why("204는 '했고, 줄 본문은 없어요'라서 new Response(null)로 보내요", 4))
W("delete", o, "DELETE는 지우기예요. deleteOrder가 그 번호를 찾아 지우고, 없으면 false를 돌려줘요. 없으면 404, 지웠으면 204 No Content예요. 204는 했고, 줄 본문은 없다는 뜻이에요. 그래서 Response.json이 아니라 new Response(null, { status: 204 })로 본문 없이 보내요. curl -i로 보면 상태 줄만 있고 content-type 줄도 본문도 없어요. 같은 번호를 한 번 더 지우면 이미 없어서 404예요. 주소 끝의 번호는 내가 넣은 주문의 201 응답에서 본 id로 바꿔요. 실습처럼 1번을 먼저 지우고 새로 넣었다면 1번이에요. DELETE 함수의 첫 인자는 쓰지 않아서 이름 앞에 _를 붙였어요. 쓰지 않는 값이라는 표시예요." + TERM + " 204 응답의 Vary, Date 같은 헤더 줄은 줄였어요.")
