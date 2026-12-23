# Slides of deck 92, part 3 to the end, the table of contents and deck.json. Run through gen.py.

def tidy(html_, attrs):
    """Adds build attributes to the outer div of a Browser/Ed html string."""
    return html_.replace('<div style="position:absolute', f'<div{attrs} style="position:absolute', 1)


def stepbox(x, y, w, h, n, text, color, attrs="", fs=28):
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {color};display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 22px">'
            + p(f"width:46px;height:46px;flex:none;border-radius:50%;background:{color};color:#FFFFFF;font-size:24px;font-weight:900;line-height:46px;text-align:center", str(n))
            + p(f"font-size:{fs}px;font-weight:700;color:{INK};line-height:1.3;word-break:keep-all", text) + '</div>')


# =====================================================================================================================
# Part 3: in React
# =====================================================================================================================
P3 = "3. React에서 불러오기"

# state: [] first, filled later
o = [sec("state")] + head(P3, "처음에는 빈 배열로 그리고, 답이 오면 채워요")
es = ed("ok", "components/MenuList.tsx", a=8, b=12, top=196, w=1728, fs=32)
o.append(es.html())
i_m = es.find("useState<Menu[]>([])")
o.append(es.boxw(1, i_m, "useState<Menu[]>([])", BRW))
o.append(tag(es.end(i_m) + 28, es.cy(i_m), "처음 값은 빈 배열", BRW, 1, 30))
i_s = es.find("menus.filter")
o.append(es.under(2, i_s, "menus.filter", FILEC, 5))
o.append(tag(es.end(i_s) + 28, es.cy(i_s), "아래 코드는 10강 그대로", FILEC, 2, 30))
BY = 560
bw = 700
h_css = int((940 - BY - BAR) / (bw / 560))
bb = Browser(96, BY, bw, "e_off", h_css=h_css, y0=204)
ba = Browser(1124, BY, bw, "ok", h_css=h_css, y0=204)
o.append(sat_label(96, BY - 50, "처음 그릴 때  menus = []", GRAY, fade(3), 28))
o.append(tidy(bb.html(), fade(3)))
o.append(arrow(820, BY + bb.h / 2, 1100, BY + bb.h / 2, PYC, 4, 6, 22, wipe=True))
o.append(label(960, BY + bb.h / 2 - 50, "setMenus(data)", PYC, 4, 28))
o.append(sat_label(1124, BY - 50, "답이 온 뒤  menus = 메뉴 4개", BRW, fade(5), 28))
o.append(tidy(ba.html(), fade(5)))
o.append(why("서버 답은 나중에 와요. 먼저 빈 배열로 그려 두고, 답이 오면 state를 바꿔 다시 그려요(9강).", 6))
W("state", o, "서버의 답은 나중에 와요. 그래서 menus를 state로 만들고 처음 값은 빈 배열로 둬요. 처음 그릴 때는 배열이 비어 있어서 카드가 하나도 없고, 9강에서 만든 \"찾는 메뉴가 없어요\" 줄이 잠깐 보여요. 답이 오면 setMenus로 채우고, React가 화면을 다시 그려서 카드 네 장이 나와요. 아래의 검색과 map 코드는 10강 그대로예요. 10강에서 import하던 menus 자리를 이 state가 대신하고, data/menu.ts에는 Menu 타입만 남겨 둬요." + SHOT + " 왼쪽 그림은 파이썬 서버를 끈 채로 찍은 화면이에요. menus가 빈 배열일 때와 모양이 같아요." + PRET)

# effect: run the lines in the order they happen
o = [sec("effect")] + head(P3, "useEffect 안에 async 함수를 만들고, 바로 불러요")
ee = ed("ok", "components/MenuList.tsx", a=13, b=22, top=196, w=1150, fs=34)
o.append(ee.html())
RUN = [(0, "처음 그린 다음 effect가 실행돼요", BRW), (7, "만든 함수를 바로 불러요", FETC), (2, "서버의 답을 기다려요", FETC), (3, "JSON을 배열로 읽어요", PYC), (4, "state에 담으면 다시 그려요", BRW)]
for k, (i, t_, c) in enumerate(RUN):
    x, y, w_, h_ = ee.band(i)
    o.append(run(1 + k, x, y, w_, h_))
    o.append(stepbox(1290, 196 + k * 126, 534, 108, k + 1, t_, c, rise(1 + k) + DIM("fx"), 27))
o.append(run_off(6))
last = ee.find("}, []);")
o.append(ee.boxw(6, last, "[]", BRW))
o.append(caption(ee.top + ee.h + 40, "대괄호가 비어 있어서 처음 그릴 때 한 번만 실행해요", 6, BRW, 30, w=1150))
o.append(caption(ee.top + ee.h + 100, '실습에서는 주소 뒤에 { cache: "no-cache" }를 붙여, 바뀐 것이 있는지 서버에 꼭 물어봐요', 6, INK, 26, w=1150))
o.append(why("effect 함수 자체에는 async를 붙일 수 없어요(다음 장). 그래서 안에 만들어 바로 불러요.", 7))
W("effect", o, "useEffect 안에서 서버에 물어요. 실행되는 순서대로 따라가 봐요. 처음 그리고 나면 effect가 실행돼요. effect 안에서는 loadMenus라는 async 함수를 만들기만 하고, 아래 줄에서 바로 불러요. loadMenus 안에서 fetch로 서버의 답을 기다리고, res.json()으로 배열을 읽고, setMenus로 state에 담아요. 담으면 9강에서 배운 대로 화면이 다시 그려져요. 대괄호가 빈 배열이라서 처음 그릴 때 한 번만 실행돼요. 아래쪽 useEffect는 9강에서 만든 탭 제목 effect예요. effect는 이렇게 여러 개 둘 수 있어요. 실습에서는 fetch의 주소 뒤에 cache를 no-cache로 적은 중괄호를 하나 더 붙여요. 이 옵션이 없으면 브라우저가 전에 받아 둔 답을 다시 써서, menus.json을 고쳐도 한동안 옛 메뉴가 보일 수 있어요." + PRET)

# asyncfx: async straight on the effect
o = [sec("asyncfx")] + head(P3, "useEffect(async () => ...)로 쓰면 화면이 하얗게 비어요")
ea = ed("e_asyncfx", "components/MenuList.tsx", a=13, b=18, top=196, w=1100, fs=32, squig={0: "async"})
o.append(ea.html())
msg, code, _, ln, col = tsc_msg("e_asyncfx")
o.append(ea.boxw(1, 0, "async () =>", RED))
o.append(hover(96, ea.top + ea.h + 20, 1100, msg, code, 1, 22))
rows_a = [("error", "useEffect must not return anything besides a function, which is used for clean-up. It looks like you wrote useEffect(async () => ...) or returned a Promise. Instead, write the async function inside your effect and call it immediately:", ""),
          ("error", "Uncaught TypeError: destroy is not a function", "")]
o.append(console(1240, 196, 584, rows_a, 21, rise(2)))
ch_ = con_h(rows_a, 584, 21)
FIX = ["useEffect(() => {", "  async function loadMenus() {", "    …", "  }", "  loadMenus();", "}, []);"]
fx = Ed(1240, 196 + ch_ + 70, 584, FIX, fname="이렇게 고쳐요", fs=24, start=13, path="", lang="TSX", attrs=rise(3))
o.append(fx.html())
o.append(fx.tint(3, 1, 4, PYC, 0.24))
o.append(caption(770, "async 함수는 늘 Promise를 돌려줘요. effect는 아무것도 안 돌려주거나 정리 함수만 돌려줘야 해요", 4, INK, 30, w=1100))
W("asyncfx", o, "effect 함수 앞에는 async를 붙일 수 없어요. async 함수는 늘 Promise를 돌려주는데, useEffect는 돌려받은 값을 정리 함수로 알고 나중에 부르려 해요. VS Code는 async 줄에 빨간 밑줄을 긋고, 저장하면 화면이 하얗게 비면서 Console에 useEffect must not return anything이 떠요. React가 고치는 법까지 알려 줘요. 오른쪽 아래처럼 effect 안에 async 함수를 따로 만들어 바로 불러요. 앞 장에서 쓴 모양이에요." + TSC + CONS + SRV)

# strict: two requests in dev
o = [sec("strict")] + head(P3, "개발 중에는 서버 터미널에 요청이 두 줄 찍혀요")
sl = SH["ok"]["server"][:2]
tm, th, tly = term(96, 196, 1728, [("cmd", "uv run python -m http.server 8000"), ("out", "Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/) ..."), ("out", sl[0]), ("out", sl[1])], 28, "터미널 · cafe-server")
o.append(tmark(tmark(tm, "200 -", 1, PYC, -1), "304 -", 2, GRAY, -1))
LY = 196 + th + 70
LN = [("effect 1번째", "처음 그린 다음", "200", "내용을 받아요", PYC), ("effect 2번째", "StrictMode가 한 번 더", "304", "지난번과 같아요 (내용은 안 보내요)", GRAY)]
for k, (a_, s_, c_, t_, col_) in enumerate(LN):
    y = LY + k * 170
    o.append(nbox(96, y, 520, 130, a_, BRW, s_, 1 + k, fs=34))
    o.append(arrow(630, y + 45, 1010, y + 45, FETC, 1 + k, 5, 20))
    o.append(label(820, y + 45, "GET /api/menus.json", FETC, 1 + k, 22))
    o.append(arrow(1010, y + 95, 630, y + 95, col_, 1 + k, 5, 20, dash=True))
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:1030px;top:{y}px;width:794px;height:130px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {col_};display:flex;flex-direction:row;align-items:center;gap:26px;padding:0 30px">'
             + p(f"font-family:{MONO};font-size:52px;font-weight:900;color:{col_}", c_) + p(f"font-size:30px;font-weight:700;color:{INK};word-break:keep-all", t_) + '</div>')
o.append(caption(LY + 360, "배포한 앱에서는 한 번만 가요. 두 번 받아도 같은 배열이 담겨서 화면은 그대로예요", 3, SUB, 28))
W("strict", o, "서버 터미널을 보면 요청 줄이 두 줄이에요. 개발 중에는 9강에서 본 StrictMode가 effect를 한 번 더 실행해 봐서 요청이 두 번 가요. 첫 줄 200은 내용을 받았다는 뜻이에요. 둘째 줄 304는 지난번과 같다는 뜻이라 서버가 내용을 다시 보내지 않고, 브라우저가 받아 둔 것을 써요. 같은 메뉴가 두 번 담겨도 화면은 그대로예요. 배포한 앱에서는 한 번만 가요. 실습 코드처럼 no-cache를 붙이면 새로고침할 때마다 두 줄이 찍혀요. 파일이 그대로면 두 줄 다 304예요." + SRV)

# result: fetched menus, 89's onAdd still works
o = [sec("result")] + head(P3, "받아 온 메뉴로 그려지고, 10강의 담기도 그대로 돼요")
RW = 700
br = Browser(96, 196, RW, "ok_add", h_css=int((960 - 196 - BAR) / (RW / 560)), y0=110)
o.append(br.html())
btn = next(b_ for b_ in dom("ok_add")["button"] if b_["text"] == "담기")
bx_, by_ = br.pt(btn["rect"][0] + btn["rect"][2] / 2, btn["rect"][1] + btn["rect"][3] / 2)
o.append(cursor(1, bx_, by_))
o.append(cursor(2, bx_ + 2, by_ + 2))
o.append(cursor_off(3))
o.append(box(2, *br.rect(bar("ok_add"), 8), BRW, 5, 16))
ej2 = Ed(900, 196, 924, JSON_DEF, fname="menus.json", fs=24, start=1, path="cafe-server › api › menus.json", lang="JSON", attrs=fade(3))
o.append(ej2.html())
o.append(ej2.tint(3, 2, 1, FILEC, 0.36))
h2r = next(x for x in dom("ok_add")["h2"] if x["text"].startswith("라떼"))["rect"]
rx, ry, rw_, rh_ = br.rect(h2r, 8)
o.append(box(4, rx, ry, rw_, rh_, FILEC, 5, 10))
o.append(link(4, 900 + 40, ej2.cy(2) + 20, rx + rw_ - 20, ry, FILEC, 4))
o.append(tag(900, ej2.top + ej2.h + 46, "라떼의 품절도 JSON의 \"soldOut\": true에서 와요", FILEC, 4, 28, lead=False))
o.append(caption(ej2.top + ej2.h + 120, "MenuCard는 그대로예요. 바뀐 건 menus가 오는 곳이에요. App의 handleAdd는 실습 3번에서 고쳐요", 5, INK, 30, x=900, w=924))
DY = ej2.top + ej2.h + 230
o.append(p(f"position:absolute;left:900px;top:{DY}px;width:924px;box-sizing:border-box;padding:16px 24px;border-radius:12px;background:#FBEAEA;font-family:{MONO};font-size:24px;color:{RED};white-space:pre;text-decoration:line-through", '10강  import { menus } from "../data/menu";', rise(5)))
o.append(p(f"position:absolute;left:900px;top:{DY + 84}px;width:924px;box-sizing:border-box;padding:16px 24px;border-radius:12px;background:#E6F4EC;font-family:{MONO};font-size:24px;color:{PYC};white-space:pre", '13강  const [menus, setMenus] = useState&lt;Menu[]&gt;([]);', rise(6)))
W("result", o, "받아 온 메뉴로 화면이 그려져요. 담기 버튼을 두 번 누르면 장바구니가 2잔이 돼요. 10강에서 만든 그대로예요. 라떼의 품절 표시는 menus.json의 soldOut 값에서 왔어요. 바뀐 것은 menus가 어디서 오는지예요. MenuCard는 한 글자도 고치지 않았어요. 화면의 앱은 장바구니 목록을 뺀 작은 앱이라 App도 그대로예요. 여러분의 App은 handleAdd에서 menus를 찾아 쓰니까, 실습 3번처럼 누른 메뉴를 통째로 받게 고쳐요. 안 고치면 menus를 가져올 수 없다는 오류가 나고 화면이 하얘져요." + SHOT + " 서버 요청 줄은 파이썬 서버(uv run python -m http.server 8000)를 실제로 켜고 찍힌 그대로예요.")

# =====================================================================================================================
# Part 4: CORS and proxy
# =====================================================================================================================
P4 = "4. CORS와 proxy"

# cors: the server answered, the browser refused
o = [sec("cors")] + head(P4, "앱에서 8000번 주소를 바로 부르면 브라우저가 막아요")
ec = ed("e_cors", "components/MenuList.tsx", a=14, b=17, top=196, w=1100, fs=26)
o.append(ec.html())
i_u = ec.find("await fetch")
o.append(ec.boxw(1, i_u, '"http://localhost:8000/api/menus.json"', RED))
cons = [("error", "Access to fetch at 'http://localhost:8000/api/menus.json' from origin 'http://localhost:5173' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.", ""),
        ("error", "Uncaught (in promise) TypeError: Failed to fetch", "")]
cy0 = ec.top + ec.h + 26
o.append(console(96, cy0, 1100, cons, 21, rise(2)))
ty0 = cy0 + con_h(cons, 1100, 21) + 26
tm, th, tly = term(96, ty0, 1100, [("ok", SH["e_cors"]["server"][0])], 22, "터미널 · cafe-server", fade(3))
o.append(tmark(tm, "200 -", 3, PYC, -1))
o.append(tag(96, ty0 + th + 40, "서버는 200으로 답했어요. 막은 건 브라우저예요", PYC, 3, 28, lead=False))
# diagram: the answer reaches the browser and stops at its wall
o.append(nbox(1260, 196, 564, 130, "앱 (브라우저)", BRW, "localhost:5173", 4, fs=32))
o.append(nbox(1260, 700, 564, 130, "파이썬 서버", PYC, "localhost:8000", 4, fs=32))
o.append(arrow(1400, 330, 1400, 694, FETC, 5, 5, 20))
o.append(label(1400, 520, "요청", FETC, 5, 26, mono=False))
o.append(arrow(1690, 696, 1690, 420, PYC, 6, 5, 20, dash=True))
o.append(label(1690, 600, "답 200", PYC, 6, 26, mono=False))
o.append(f'<div{rise(7)} style="position:absolute;left:1560px;top:380px;width:264px;height:14px;border-radius:7px;background:{RED}"></div>')
o.append(label(1690, 354, "✕ 브라우저가 막아요", RED, 7, 26, mono=False))
o.append(caption(870, "포트가 다르면 다른 곳이에요", 8, INK, 28, x=1260, w=564))
W("cors", o, "앱에서 8000번 주소를 바로 부르면 브라우저가 막아요. Console에 blocked by CORS policy가 나와요. 그런데 서버 터미널을 보면 요청은 도착했고 200으로 답도 줬어요. 답은 브라우저까지 왔는데, 브라우저가 앱에 넘겨주지 않은 거예요. 앱은 5173번에서 열렸고 8000번은 포트가 다른 곳이라서, 그 서버가 허락 표시를 붙여 주지 않으면 브라우저가 막아요. 이 규칙이 CORS예요. 서버에 허락 표시를 다는 방법은 백엔드에서 배워요." + CONS + SRV)

# origin: three parts of the address
o = [sec("origin")] + head(P4, "같은 곳인지는 프로토콜, 호스트, 포트 세 가지로 봐요")
URL_ = [("http://", "프로토콜", BRW), ("localhost", "호스트", FILEC), (":5173", "포트", FETC)]
x = 96
for k, (t_, lab, c) in enumerate(URL_):
    wd = tw(t_, 72)
    o.append(p(f"position:absolute;left:{x:.0f}px;top:200px;font-family:{MONO};font-size:72px;font-weight:700;color:{c};white-space:pre", t_))
    o.append(f'<div style="position:absolute;left:{x + 4:.0f}px;top:304px;width:{wd - 8:.0f}px;height:6px;border-radius:3px;background:{c}"></div>')
    o.append(p(f"position:absolute;left:{x:.0f}px;top:320px;width:{wd:.0f}px;text-align:center;font-size:28px;font-weight:700;color:{c}", lab))
    x += wd
o.append(p(f"position:absolute;left:{x:.0f}px;top:200px;font-family:{MONO};font-size:72px;font-weight:700;color:{GRAY};white-space:pre", "/api/menus.json"))
o.append(p(f"position:absolute;left:{x:.0f}px;top:320px;font-size:26px;color:{GRAY}", "이 뒤는 상관없어요"))


def urlrow(parts, diff, order):
    out = ""
    for k, t_ in enumerate(parts):
        if k == diff:
            out += f'<span{MARK(order)} style="background:rgba(163,49,49,.22);color:{RED};border-radius:6px">{e(t_)}</span>'
        else:
            out += e(t_)
    return out


ROWS = [(["http://", "localhost", ":5173", "/api/menus.json"], None, "같은 곳", "세 가지가 모두 같아요", PYC),
        (["http://", "localhost", ":8000", "/api/menus.json"], 2, "다른 곳", "포트가 달라요", RED),
        (["https://", "localhost", ":5173", "/api/menus.json"], 0, "다른 곳", "프로토콜이 달라요", RED),
        (["http://", "127.0.0.1", ":5173", "/api/menus.json"], 1, "다른 곳", "호스트 이름이 달라요", RED)]
o.append(p(f"position:absolute;left:96px;top:400px;font-size:26px;font-weight:700;color:{SUB}", "앱이 열린 곳 http://localhost:5173 에서 부르면"))
for k, (parts, diff, verdict, why_, col_) in enumerate(ROWS):
    y = 450 + k * 110
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:110px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:900px;font-family:{MONO};font-size:34px;color:{INK};white-space:pre", urlrow(parts, diff, 1 + k))
             + p(f"width:220px;font-size:34px;font-weight:900;color:{col_}", verdict) + p(f"flex:1;font-size:30px;color:{SUB}", e(why_)) + '</div>')
o.append(caption(910, "하나라도 다르면 다른 곳이에요. 오늘은 앱 쪽에서 피해 가요", 5, INK, 30))
W("origin", o, "같은 곳인지는 세 가지로 봐요. 프로토콜인 http, 호스트인 localhost, 포트인 5173이에요. 셋을 합쳐 출처라고 불러요. 하나라도 다르면 브라우저는 다른 곳이라고 봐요. 앱이 열린 곳이 localhost:5173이라서 8000번 주소는 포트가 달라 다른 곳이에요. https로 바꾸거나 localhost를 127.0.0.1로 바꿔도 다른 곳이 돼요. 서버에 허락 표시를 다는 방법은 백엔드에서 배우고, 오늘은 앱 쪽에서 피해 가요.")

# proxy: Vite fetches for the browser
o = [sec("proxy")] + head(P4, "/api는 Vite가 대신 8000번에 다녀와요")
ep = ed("ok", "@vite.config.ts", a=4, b=11, top=196, w=1000, fs=30)
o.append(ep.html())
i_p = ep.find('"/api"')
o.append(ep.tint(1, ep.find("server:"), 5, VITE, 0.30))
o.append(ep.boxw(1, i_p, '"/api"', FETC))
tm, th, tly = term(96, ep.top + ep.h + 30, 1000, [("out", "4:57:43 AM [vite] vite.config.ts changed, restarting server..."), ("out", "4:57:43 AM [vite] server restarted.")], 22, "터미널 · my-cafe (npm run dev)", fade(2))
o.append(tm)
o.append(tag(96, ep.top + ep.h + 30 + th + 40, "저장하면 Vite가 스스로 다시 켜져요", GRAY, 2, 26, lead=False))
NX, NW2 = 1180, 644
o.append(nbox(NX, 196, NW2, 120, "브라우저 (앱)", BRW, None, 3, fs=32))
o.append(nbox(NX, 480, NW2, 120, "Vite :5173", VITE, None, 3, fs=32))
o.append(nbox(NX, 764, NW2, 120, "파이썬 서버 :8000", PYC, None, 3, fs=32))
for (y1, y2) in ((320, 476), (604, 760)):
    o.append(arrow(1330, y1, 1330, y2, FETC, 3, 5, 20))
    o.append(arrow(1690, y2, 1690, y1, PYC, 3, 5, 20, dash=True))
o.append(label(1330, 398, '"/api/menus.json"', FETC, 3, 24))
o.append(label(1330, 682, "localhost:8000/api/menus.json", FETC, 3, 22))
o.append(svgpath("px-go", "M1330,336 L1330,730"))
o.append(svgpath("px-back", "M1690,740 L1690,350"))
o.append(dot(1330, 730, "요청", FETC, PATH(4, "px-go", 1800)))
o.append(dot(1690, 350, "메뉴 4개", FILEC, PATH(5, "px-back", 1800)))
o.append(why("브라우저는 5173번에만 물으니 같은 곳이에요. 8000번에는 Vite가 대신 다녀와요.", 6))
W("proxy", o, "Vite의 proxy를 쓰면 이 문제를 피해 가요. vite.config.ts의 defineConfig 안에 server와 proxy를 적고, /api로 시작하는 주소는 http://localhost:8000으로 넘기라고 써요. 그러면 앱은 fetch에 /api/menus.json만 적어요. 브라우저는 5173번에만 묻고, Vite가 대신 8000번에 다녀와서 답을 전해 줘요. 브라우저가 보기에는 같은 곳이라 CORS가 일어나지 않아요. config를 저장하면 Vite가 스스로 다시 켜지는 것도 터미널에서 볼 수 있어요. 이 두 줄은 따로 실행해서 옮겼어요." + PRET)

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
P5 = "5. 오류와 함정"

# e_loop: fetch in the body
o = [sec("e_loop")] + head(P5, "fetch를 effect 밖에 두면 요청이 끝없이 가요")
el = ed("e_loop", "components/MenuList.tsx", a=13, b=16, top=196, w=1000, fs=32)
o.append(el.html())
o.append(el.tint(1, 0, 3, RED, 0.24))
o.append(tag(96, el.top + el.h + 34, "컴포넌트 함수 몸통에서 바로 불러요", RED, 1, 28, lead=False))
sl3 = SH["e_loop"]["server"][:4]
TY = el.top + el.h + 80
tm, th, tly = term(96, TY, 1000, [("out", l) for l in sl3] + [("dim", "⋮")], 20, "터미널 · cafe-server", fade(6))
o.append(tm)
NT = SH["e_loop"]["serverTotal"]
NY_ = TY + th + 50
o.append(p(f"position:absolute;left:96px;top:{NY_}px;font-size:140px;font-weight:900;line-height:1.3;color:{RED}", f"{NT}", COUNT(7, 1600)))
o.append(p(f"position:absolute;left:{96 + int(tw(str(NT), 140)) + 40}px;top:{NY_ + 40}px;width:620px;font-size:30px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", "줄. 이 화면을 찍는 몇 초 동안 서버에 찍힌 요청이에요", fade(7)))
CYC = [("그려요", BRW, 1180, 230), ("fetch", FETC, 1544, 230), ("setMenus", PYC, 1544, 600), ("다시 그려요", BRW, 1180, 600)]
for k, (t_, c, xx, yy) in enumerate(CYC):
    o.append(p(f"position:absolute;left:{xx}px;top:{yy}px;width:280px;height:110px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", t_, rise(2 + k)))
o.append(arrow(1466, 285, 1538, 285, GRAY, 3, 5, 20))
o.append(arrow(1684, 346, 1684, 594, GRAY, 4, 5, 20))
o.append(arrow(1538, 655, 1466, 655, GRAY, 5, 5, 20))
o.append(arrow(1320, 594, 1320, 346, RED, 5, 6, 22, dash=True))
o.append(label(1320, 470, "또", RED, 5, 30, mono=False))
o.append(caption(800, "서버 요청처럼 그리기 밖에서 할 일은 useEffect 안에 둬요", 8, INK, 30, x=1180, w=644))
W("e_loop", o, f"fetch를 useEffect 밖, 컴포넌트 함수 몸통에 바로 쓰면 요청이 끝없이 가요. 그릴 때마다 fetch를 부르고, 답이 오면 setMenus가 다시 그리게 하고, 다시 그리면 또 fetch를 불러요. 고리가 닫히지 않아요. 서버 터미널에 요청 줄이 쉬지 않고 찍혀서, 이 장면을 찍는 몇 초 동안 {NT}줄이 찍혔어요. 화면은 멀쩡해 보여서 터미널을 봐야 알아요. 브라우저가 받아 둔 답을 다시 쓰면 터미널에 줄이 안 찍힐 수도 있어요. 그때는 실습처럼 fetch에 cache: no-cache를 붙이면 줄이 찍혀요. 서버 요청처럼 그리기 밖에서 할 일은 늘 useEffect 안에 둬요. 코드의 then은 자바스크립트 12강에서 본 Promise의 then이에요." + PRET + SRV)

# e_noawait
o = [sec("e_noawait")] + head(P5, "res.json() 앞에 await를 빼면 data는 배열이 아니에요")
en2 = ed("e_noawait", "components/MenuList.tsx", a=14, b=18, top=196, w=1728, fs=32, squig={3: "data"})
o.append(en2.html())
i_n = en2.find("res.json()")
o.append(en2.boxw(1, i_n, "res.json()", RED))
o.append(tag(en2.end(i_n) + 28, en2.cy(i_n), "await가 빠졌어요", RED, 1, 30))
msg, code, _, ln, col = tsc_msg("e_noawait")
o.append(hover(96, en2.top + en2.h + 24, 1100, msg, code, 2, 22))
ce = [("error", "Uncaught TypeError: menus.filter is not a function", "")]
o.append(console(1240, en2.top + en2.h + 24, 584, ce, 22, rise(3)))
o.append(note(1240, en2.top + en2.h + 24 + con_h(ce, 584, 22) + 20, 584, "저장하면 화면이 하얗게 비어요", SUB, 26, rise(3)))
CMP = [("const data = res.json();", "Promise { <pending> }", RED), ("const data = await res.json();", "메뉴 4개짜리 배열", PYC)]
for k, (c_, r_, col_) in enumerate(CMP):
    y = 730 + k * 100
    o.append(f'<div{rise(4 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:70px;display:flex;flex-direction:row;align-items:center;gap:30px">'
             + p(f"width:820px;font-family:{MONO};font-size:32px;color:{INK};white-space:pre", light(c_).replace("await", f'<span style="background:rgba(31,138,76,.25);border-radius:6px">await</span>') if k else light(c_))
             + p(f"font-size:34px;color:{GRAY}", "→") + p(f"font-family:{MONO if k == 0 else SANS};font-size:32px;font-weight:700;color:{col_}", e(r_)) + '</div>')
W("e_noawait", o, "res.json() 앞에 await를 빼면 data는 배열이 아니라 아직 끝나지 않은 Promise예요. 2파트의 node 실행에서 본 Promise { <pending> }와 같아요. VS Code는 setMenus(data)에 빨간 밑줄을 긋고, Promise를 Menu 배열 자리에 넣을 수 없다고 알려 줘요. 그대로 저장하면 menus.filter is not a function이 나고 화면이 하얗게 비어요. await를 붙이면 고쳐져요." + TSC + CONS + SRV)

# e_404: the server sent HTML
o = [sec("e_404")] + head(P5, "주소를 잘못 적으면 404인데, 오류는 JSON에서 나요")
e4 = ed("e_404", "components/MenuList.tsx", a=14, b=17, top=196, w=1100, fs=28)
o.append(e4.html())
i_4 = e4.find("await fetch")
o.append(e4.boxw(1, i_4, '"/api/menu.json"', RED))
o.append(tag(96, e4.top + e4.h + 30, "menus의 s가 빠졌어요", RED, 1, 28, lead=False))
c404 = [("error", "Failed to load resource: the server responded with a status of 404 (File not found)", ""), ("error", "Uncaught (in promise) SyntaxError: Unexpected token '<', \"<!DOCTYPE \"... is not valid JSON", "")]
cy4 = e4.top + e4.h + 76
o.append(console(96, cy4, 1100, c404, 22, rise(2)))
ty4 = cy4 + con_h(c404, 1100, 22) + 24
tm, th, tly = term(96, ty4, 1100, [("err", SH["e_404"]["server"][0]), ("err", SH["e_404"]["server"][1])], 21, "터미널 · cafe-server", fade(3))
o.append(tm)
# what res.json() expected and what it got
o.append(p(f"position:absolute;left:1260px;top:196px;font-size:28px;font-weight:900;color:{PYC}", "res.json()이 기다린 것", fade(4)))
o.append(p(f"position:absolute;left:1260px;top:250px;width:564px;box-sizing:border-box;padding:18px 24px;border-radius:14px;background:#FFFFFF;border:3px solid {PYC};font-family:{MONO};font-size:30px;color:{INK};white-space:pre", '<span style="color:#1F8A4C;font-weight:900">[</span> { "id": 1, …', fade(4)))
o.append(p(f"position:absolute;left:1260px;top:400px;font-size:28px;font-weight:900;color:{RED}", "서버가 보낸 것 (오류 안내 페이지)", fade(5)))
o.append(p(f"position:absolute;left:1260px;top:454px;width:564px;box-sizing:border-box;padding:18px 24px;border-radius:14px;background:#FFFFFF;border:3px solid {RED};font-family:{MONO};font-size:30px;color:{INK};white-space:pre", f'<span id="lt404" style="color:{RED};font-weight:900">&lt;</span>!DOCTYPE …', fade(5)))
o.append(box(6, 1280, 468, 34, 56, RED, 4, 8))
o.append(note(1260, 580, 564, "JSON은 [ 나 { 로 시작해요. 첫 글자 < 에서 읽기를 멈춰요.", INK, 28, rise(6)))
o.append(note(1260, 740, 564, "fetch는 404여도 오류를 던지지 않아요. 번호 확인은 다음 챕터에서 해요.", SUB, 26, rise(7)))
W("e_404", o, "주소를 잘못 적으면 서버는 404, 그런 파일이 없다고 답해요. 파이썬 터미널에도 code 404와 File not found가 찍혀요. 그런데 fetch는 404여도 오류를 던지지 않고 그대로 끝나요. 서버가 함께 보낸 것은 오류 안내 페이지라서 HTML이에요. res.json()은 [나 {로 시작하는 JSON을 기다렸는데 첫 글자가 <라서 Unexpected token '<'로 멈춰요. 이 메시지가 보이면 주소부터 확인해요. 응답 번호를 확인하는 res.ok는 다음 챕터에서 배워요." + CONS + SRV)

# e_noproxy: the same '<' error, told apart by case and by the terminal
o = [sec("e_noproxy")] + head(P5, "proxy를 빠뜨려도 '<' 오류예요. 대문자와 소문자로 구별해요")
enp = ed("e_noproxy", "@vite.config.ts", a=4, b=7, top=196, w=880, fs=30)
o.append(enp.html())
o.append(enp.tint(1, 1, 1, RED, 0.24))
o.append(tag(96, enp.top + enp.h + 34, "server.proxy가 없어요", RED, 1, 28, lead=False))
tm, th, tly = term(1020, 196, 804, [("cmd", "uv run python -m http.server 8000"), ("out", "Serving HTTP on 0.0.0.0 port 8000 ..."), ("dim", "(요청 줄이 하나도 안 찍혀요)")], 24, "터미널 · cafe-server", fade(2))
o.append(tm)
o.append(box(2, 1032, tly(2) - 20, 520, 40, GRAY, 4, 8))
CASES = [("주소가 틀렸을 때 (앞 장)", "<!", "DOCTYPE", " ", "파이썬 서버의 오류 안내 페이지", "파이썬 터미널에 404 줄이 찍혀요", GRAY),
         ("proxy가 없을 때", "<!", "doctype", " ", "Vite가 돌려준 앱의 index.html", "파이썬 터미널은 조용해요", RED)]
for k, (who, a_, b_, c_, src, clue, col_) in enumerate(CASES):
    y = 500 + k * 220
    o.append(f'<div{rise(3 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:190px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:3px solid {col_ if k else LINE};display:flex;flex-direction:row;align-items:center;gap:40px;padding:0 40px">'
             + p(f"width:360px;font-size:30px;font-weight:900;color:{col_};word-break:keep-all", who)
             + p(f"width:560px;font-family:{MONO};font-size:54px;font-weight:700;color:{INK};white-space:pre", f'"{e(a_)}<span{MARK(3 + k)} style="background:rgba(178,106,0,.28);border-radius:8px">{b_}</span>{c_}"...')
             + f'<div style="flex:1;display:flex;flex-direction:column;gap:10px">' + p(f"font-size:28px;font-weight:700;color:{INK}", src) + p(f"font-size:26px;color:{SUB}", clue) + '</div></div>')
W("e_noproxy", o, "vite.config.ts에 proxy를 빠뜨려도 같은 Unexpected token '<' 오류가 나요. 이번에는 Console에 doctype이 소문자로 찍혀요. Vite는 모르는 주소를 받으면 앱의 첫 화면인 index.html을 돌려주기 때문이에요. 앞 장의 404 페이지는 파이썬 서버가 만든 것이라 DOCTYPE이 대문자예요. 더 확실한 단서는 파이썬 터미널이에요. 요청 줄이 하나도 안 찍혀 있으면 요청이 8000번까지 가지 못한 거예요." + CONS + SRV)

# e_off: the python server is off
o = [sec("e_off")] + head(P5, "파이썬 서버가 꺼져 있으면 Vite가 502를 돌려줘요")
bo = Browser(96, 196, 520, "e_off", h_css=560, y0=0)
o.append(bo.html())
pr_ = next(x for x in dom("e_off")["p"] if x["text"].startswith("찾는"))["rect"]
o.append(box(1, *bo.rect(pr_, 8), GRAY, 4, 10))
o.append(sat_label(96, 196 + bo.h + 16, "카드가 하나도 없어요", GRAY, fade(1), 26))
dl = SH["e_off"]["dev"]
tm, th, tly = term(680, 196, 1144, [("cmd", "npm run dev"), ("dim", "⋮"), ("out", dl[0]), ("err", dl[1])], 26, "터미널 · my-cafe (npm run dev)", fade(2))
o.append(tmark(tm, "ECONNREFUSED", 3, RED, 0))
xe = 704
o.append(tag(xe, tly(3) + 70, "연결을 거절당했어요. 8000번에서 듣는 서버가 없어요", RED, 3, 28, lead=False))
cof = [("error", "Failed to load resource: the server responded with a status of 502 (Bad Gateway)", ""), ("error", "Uncaught (in promise) SyntaxError: Failed to execute 'json' on 'Response': Unexpected end of JSON input", "")]
o.append(p(f"position:absolute;left:{xe}px;top:{tly(3) + 110}px;width:1120px;font-size:24px;color:{SUB}", "컴퓨터에 따라 AggregateError [ECONNREFUSED]로 나와요. ECONNREFUSED만 찾으면 돼요", fade(3)))
cy5 = 196 + th + 150
o.append(console(680, cy5, 1144, cof, 22, rise(4)))
fy = cy5 + con_h(cof, 1144, 22) + 40
o.append(p(f"position:absolute;left:680px;top:{fy}px;font-size:28px;font-weight:700;color:{PYC}", "고치기: 서버 터미널에서 다시 켜요", fade(5)))
o.append(chip(680, fy + 54, "$ uv run python -m http.server 8000", PYC, fade(5), 28))
W("e_off", o, "파이썬 서버를 켜지 않았거나 꺼졌으면 카드가 하나도 없는 화면이 돼요. Vite가 8000번에 다녀오려 했지만 연결을 거절당했어요. 앱을 켠 터미널에 http proxy error와 ECONNREFUSED가 찍혀요. 컴퓨터에 따라 Error 자리에 AggregateError가 나오기도 하니 ECONNREFUSED라는 글자를 찾아요. Vite는 브라우저에 Bad Gateway라는 502 번호를 돌려줘요. Console에는 502와 Unexpected end of JSON input이 나와요. 서버 터미널에서 uv run python -m http.server 8000을 다시 치면 고쳐져요. 이럴 때 빈 화면 대신 안내를 보여 주는 방법은 다음 챕터에서 배워요." + CONS + SRV)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
P6 = "6. 실제 상황"

# x_price: edit one number, drag to compare
o = [sec("x_price")] + head(P6, "사장님 부탁: menus.json의 숫자만 고치고 새로고침해요")
ex1 = Ed(96, 196, 860, JSON_PRICE, fname="menus.json", fs=24, start=1, path="cafe-server › api › menus.json", lang="JSON")
o.append(ex1.html())
o.append(ex1.tint(1, 1, 1, FETC, 0.34))
o.append(tag(96, ex1.top + ex1.h + 40, "4500을 4300으로 고치고 저장해요", FETC, 1, 30, lead=False))
o.append(note(96, ex1.top + ex1.h + 100, 860, "앱 코드(App, MenuList, MenuCard)는 열지도 않았어요", INK, 28, rise(2)))
KY = ex1.top + ex1.h + 220
o.append(p(f"position:absolute;left:96px;top:{KY}px;font-size:26px;font-weight:700;color:{SUB}", "1파트의 두 앱이 같은 파일을 부르면", fade(3)))
for k, nm in enumerate(["주문 앱", "매장 키오스크"]):
    o.append(nbox(96 + k * 440, KY + 50, 400, 130, nm, PYC, "4300원", 3, fs=30))
CW_ = 824
hc = int((900 - 196 - BAR) / (CW_ / 560))
before = Browser(0, 0, CW_, "ok", h_css=hc, y0=110).html()
after = Browser(0, 0, CW_, "ok_price", h_css=hc, y0=110).html()
hb = Browser(0, 0, CW_, "ok", h_css=hc, y0=110).h
o.append(compare("cmp-price", 1000, 196, CW_, hb, before, after, 8))
o.append(p(f"position:absolute;left:1000px;top:{196 + hb + 20}px;width:{CW_}px;font-size:26px;font-weight:700;color:{BRW}", "파란 막대를 오른쪽으로 끌면 고치기 전(4500원)이 보여요"))
W("x_price", o, "첫 번째 실제 상황이에요. 1파트의 사장님 부탁을 다시 해 봐요. menus.json에서 4500을 4300으로 고치고 저장해요. 앱을 켜 둔 브라우저를 새로고침하면 4300원이 보여요. 오른쪽 그림의 막대를 끌면 고치기 전과 비교할 수 있어요. 앱 코드는 열지도 않았어요. 실습 코드의 fetch에는 no-cache를 붙여 두었으니 새로고침 한 번이면 새 가격을 받아요. 옛 가격이 그대로면 그 옵션이 빠졌는지 봐요. 키오스크도 같은 파일을 부르게 하면 한 번에 같이 바뀌어요. 메뉴를 코드 밖으로 뺀 이유예요." + SHOT + " 서버 요청 줄은 파이썬 서버(uv run python -m http.server 8000)를 실제로 켜고 찍힌 그대로예요.")

# x_add: one line in, one card out
o = [sec("x_add")] + head(P6, "menus.json에 한 줄을 더하면 카드가 한 장 늘어요")
ex2 = Ed(96, 196, 1000, JSON_NEW, fname="menus.json", fs=24, start=1, path="cafe-server › api › menus.json", lang="JSON")
o.append(ex2.html())
bx_, by__, bw__, bh__ = ex2.band(5)
o.append(f'<div id="x-newline"{fade(1)} style="position:absolute;left:{bx_:.0f}px;top:{by__:.0f}px;width:{bw__:.0f}px;height:{bh__:.0f}px;border-radius:6px;background:rgba(31,138,76,.34)"></div>')
o.append(ex2.tint(1, 4, 1, FETC, 0.22))
o.append(tag(96, ex2.top + ex2.h + 40, "앞 줄 끝에 쉼표를 붙이고, id는 겹치지 않게 5번", FETC, 1, 28, lead=False))
BX = 1180
bx2 = Browser(BX, 196, 644, "ok_new", h_css=int((900 - 196 - BAR) / (644 / 560)), y0=690)
o.append(bx2.html())
cr = bx2.rect(dom("ok_new")["card"][-1]["rect"], 8)
o.append(f'<div{fly(2, "x-newline")} style="position:absolute;left:{cr[0]:.0f}px;top:{cr[1]:.0f}px;width:{cr[2]:.0f}px;height:{cr[3]:.0f}px;box-sizing:border-box;border:5px solid {PYC};border-radius:18px;background:rgba(31,138,76,.08)"></div>')
o.append(sat_label(BX, 196 + bx2.h + 20, "새로고침한 화면의 맨 아래", GRAY, "", 24))
o.append(caption(ex2.top + ex2.h + 130, "이번에도 앱 코드는 그대로예요. key로 쓰는 id(8강)만 겹치지 않으면 돼요", 3, INK, 28, w=1000))
W("x_add", o, "두 번째 실제 상황이에요. 새 메뉴 딸기라떼를 더해요. menus.json에 한 줄을 더하되, 앞 줄 끝에 쉼표를 붙이는 걸 잊지 않아요. 쉼표가 빠지면 JSON이 깨져서 앱이 메뉴를 못 읽어요. id는 8강에서 key로 쓴 값이라 겹치지 않게 5번을 붙여요. 새로고침하면 카드가 한 장 늘어요. 이번에도 앱 코드는 그대로예요." + SHOT + " 서버 요청 줄은 파이썬 서버(uv run python -m http.server 8000)를 실제로 켜고 찍힌 그대로예요.")

# x_search: 88's search on fetched menus
o = [sec("x_search")] + head(P6, "9강의 검색도 받아 온 메뉴에서 그대로 돼요")
bs = Browser(96, 196, 640, "ok_search", h_css=int((960 - 196 - BAR) / (640 / 560)), y0=204)
o.append(bs.html())
inp = dom("ok_search")["input"][0]["rect"]
ix, iy = bs.pt(inp[0] + 60, inp[1] + inp[3] / 2)
o.append(cursor(1, ix, iy))
o.append(cursor_off(2))
cards_ = dom("ok_search")["card"]
r1, r2 = bs.rect(cards_[0]["rect"], 10), bs.rect(cards_[-1]["rect"], 10)
o.append(spot(2, r1[0], r1[1], r1[2], r2[1] + r2[3] - r1[1], pad=4, dim=0.45))
o.append(spot_off(3))
ey = ed("ok", "components/MenuList.tsx", a=9, b=12, top=196, w=1024, fs=26, left=800)
o.append(ey.html())
LEG = [("useState<Menu[]>([])", "menus는 서버에서 받은 배열", FILEC), ('useState("")', "keyword는 입력창 글자 (9강)", BRW), ("menus.filter", "shown은 거른 배열 (9강)", PYC)]
for k, (nd, t_, c) in enumerate(LEG):
    ii = ey.find(nd)
    o.append(ey.under(3 + k, ii, nd, c, 5))
    o.append(stepbox(800, ey.top + ey.h + 40 + k * 108, 1024, 90, k + 1, t_, c, rise(3 + k), 28))
o.append(caption(900, "\"라\"를 치면 라떼와 방금 더한 딸기라떼가 남아요. 검색 코드는 한 줄도 안 고쳤어요", 6, INK, 28, x=800, w=1024))
W("x_search", o, "세 번째 실제 상황이에요. 9강에서 만든 검색이 서버에서 받아 온 메뉴에서도 그대로 돼요. 입력창에 라를 치면 라떼와 방금 JSON에 더한 딸기라떼가 남아요. menus가 어디서 왔든 배열이기만 하면 filter로 거를 수 있기 때문이에요. 검색 코드는 한 줄도 고치지 않았어요." + SHOT + " 서버 요청 줄은 파이썬 서버(uv run python -m http.server 8000)를 실제로 켜고 찍힌 그대로예요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면")
TR = [("Unexpected token '<', \"<!doctype \"... is not valid JSON", "proxy가 없어서 앱의 HTML이 왔어요", "vite.config.ts에 server.proxy를 적어요. 파이썬 터미널에 요청 줄이 안 찍혀요"),
      ("Unexpected token '<', \"<!DOCTYPE \"... is not valid JSON", "주소가 틀려서 404 페이지가 왔어요", "fetch 주소의 철자를 맞춰요"),
      ("blocked by CORS policy", "8000번 주소를 앱에서 바로 불렀어요", "fetch(\"/api/menus.json\")로 적고 proxy를 써요"),
      ("502 (Bad Gateway) · http proxy error · ECONNREFUSED", "파이썬 서버가 꺼져 있어요", "uv run python -m http.server 8000"),
      ("menus.filter is not a function", "res.json() 앞의 await가 빠졌어요", "await res.json()으로 고쳐요"),
      ("useEffect must not return anything besides a function", "useEffect(async () => ...)로 썼어요", "안에 async 함수를 만들어 불러요"),
      ("요청 줄이 끝없이 찍혀요", "fetch가 useEffect 밖에 있어요", "useEffect(() => { ... }, []) 안으로 옮겨요")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:780px;box-sizing:border-box;padding-right:24px;font-family:{MONO};font-size:21px;font-weight:700;line-height:1.35;color:{RED}", e(a_))
                 + p(f"width:430px;box-sizing:border-box;padding-right:24px;font-size:25px;line-height:1.4;color:{SUB}", e(b_))
                 + p(f"flex:1;font-family:{SANS};font-size:24px;line-height:1.4;font-weight:700;color:{GR}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "막혔을 때 보는 표예요. Unexpected token '<'가 보이면 JSON 자리에 HTML이 온 거예요. doctype이 소문자이면 proxy가 없는 것이고 대문자이면 주소가 틀린 거예요. 파이썬 터미널에 요청 줄이 찍히는지도 같이 봐요. CORS가 보이면 8000번 주소를 바로 부른 거예요. 502와 ECONNREFUSED는 파이썬 서버가 꺼진 거예요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("메뉴를 코드 밖으로 빼고 싶어요", "파일과 서버", "uv run python -m http.server 8000", PYC),
       ("서버에 물어봐요", "await fetch", 'const res = await fetch("/api/menus.json");', FETC),
       ("받은 JSON을 배열로 읽어요", "await res.json", "const data = await res.json();", FETC),
       ("처음 한 번만 불러요", "useEffect와 []", "useEffect(() => { loadMenus(); }, []);", BRW),
       ("받은 걸 화면에 그려요", "setMenus", "setMenus(data);", BRW),
       ("포트가 달라서 막혀요", "proxy", '"/api": "http://localhost:8000"', VITE)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;font-size:28px;color:{INK}", e(when)) + p(f"width:340px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", light(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:160px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "10~13강 한 줄로")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "함수를 넘겨 부모의 값을 바꾸던 앱이(10강), 메뉴를 코드 밖의 서버에서 받아 와요(13강). 느릴 때와 꺼졌을 때의 화면은 다음 챕터예요.") + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 메뉴를 코드 밖으로 빼고 싶으면 폴더에 menus.json을 두고 파이썬 서버로 열어요. 앱에서는 fetch로 주소를 부르고, res.json()으로 읽어요. 둘 다 await로 기다려요. 부르는 일은 useEffect 안에서 처음 한 번만 하고, 받은 값은 setMenus로 state에 담아요. 포트가 달라서 막히면 Vite의 proxy로 풀어요. 다음 챕터에서는 서버가 느리거나 꺼졌을 때 보여 줄 화면을 만들어요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "서버에서 메뉴를 불러올 때 쓰는 줄")
CA = [("서버 폴더", "cafe-server/api/menus.json"), ("서버 켜기", "uv run python -m http.server 8000"), ("state", "const [menus, setMenus] = useState<Menu[]>([]);"),
      ("불러오기", "useEffect(() => {\n  async function loadMenus() {\n    const res = await fetch(\"/api/menus.json\", {\n      cache: \"no-cache\",\n    });\n    const data = await res.json();\n    setMenus(data);\n  }\n\n  loadMenus();\n}, []);")]
CB = [("vite.config.ts", "server: {\n  proxy: {\n    \"/api\": \"http://localhost:8000\",\n  },\n},"), ("확인", "브라우저로 localhost:8000/api/menus.json"),
      ("하지 않기", "useEffect(async () => ...)"), ("하지 않기", "컴포넌트 몸통에서 fetch 바로 부르기"), ("하지 않기", "res.json() 앞에 await 빼기")]


def sheet(x, title, color, rows):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 80 + 30 * b_.count("\n")
        bad = a_ == "하지 않기"
        code = not ("브라우저로" in b_ or "컴포넌트 몸통" in b_ or "빼기" in b_)
        body = light(b_) if code and not bad else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:200px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO if code else SANS};font-size:21px;line-height:30px;color:{RED if bad else INK};white-space:pre", body) + '</div>')
        y += hh
    return out


o += sheet(96, "서버와 앱", PYC, CA)
o += sheet(984, "proxy, 확인, 하지 않기", VITE, CB)
W("cheatsheet", o, "서버에서 메뉴를 불러올 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 서버 폴더와 켜는 명령, 앱의 state와 불러오기 코드예요. 오른쪽은 vite.config.ts의 proxy와 주소로 먼저 확인하는 방법, 하지 않을 일 세 가지예요. 막히면 앞 장의 오류 표와 함께 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", BRW, "메뉴를 서버로", "why", "pyjson"), ("PaperPlane", FETC, "fetch와 async/await", "fetch1", "fetch3"),
         ("Key", PYC, "React에서 불러오기", "state", "result"), ("Users", VITE, "CORS와 proxy", "cors", "proxy"),
         ("Warning", RED, "오류와 함정", "e_loop", "e_off"), ("Star", TEAL, "실제 상황", "x_price", "x_search")]
SECTIONS["p1"] = {"description": "메뉴를 서버로", "start": "why"}
SECTIONS["p2"] = {"description": "fetch와 async/await", "start": "fetch1"}
SECTIONS["p3"] = {"description": "React에서 불러오기", "start": "state"}
SECTIONS["p4"] = {"description": "CORS와 proxy", "start": "cors"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "e_loop"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "x_price"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "pyserver", "pyjson", "fetch1", "fetch2", "fetch3", "state", "effect", "asyncfx", "strict", "result",
        "cors", "origin", "proxy", "e_loop", "e_noawait", "e_404", "e_noproxy", "e_off", "x_price", "x_add", "x_search", "trouble", "recap", "cheatsheet"]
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
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 주문 앱과 키오스크의 가격이 어긋나는 장면에서 시작해서, 메뉴를 파이썬 서버의 menus.json으로 빼는 큰 그림을 보고 서버를 켜요. 2파트는 브라우저 없이 node로 fetch와 async await를 먼저 써 봐요. 3파트는 이 모양을 MenuList의 useEffect에 넣어서 앱이 서버에서 메뉴를 받게 해요. 4파트는 포트가 달라서 막히는 CORS를 한 장으로 보고 Vite proxy로 풀어요. 5파트는 자주 나는 오류 다섯 가지를 읽어요. 6파트는 가격 바꾸기, 메뉴 더하기, 검색으로 마무리해요. 로딩 화면과 오류 화면은 다음 챕터예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-09T05:00:00Z"}, "lists": "js", "title": "서버에서 데이터 불러오기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
