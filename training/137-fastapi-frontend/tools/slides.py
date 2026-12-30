# Slides of deck 137, cover to part 5. Run through gen.py, which defines the helpers.
TITLES = []


def H(eyebrow, title):
    """head() that also checks the title stays on one line (the content starts at 196px)."""
    plain = re.sub(r"<[^>]+>", "", title)
    TITLES.append(plain)
    assert sw(plain, 52) <= 1728, ("title too long", plain, sw(plain, 52))
    return head(eyebrow, title)


def code_chip(x, y, text, color, attrs="", fs=26, tid=None, fill="#FFFFFF", lang="TSX"):
    """One line of code on the slide ground, colored like a light editor."""
    idt = f' id="{tid}"' if tid else ""
    inner = light(text) if lang == "TSX" else e(text)
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:8px 18px;border-radius:12px;background:{fill};border:3px solid {color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:{INK};white-space:pre", inner, idt + attrs)


def small_label(x, y, text, color, order=None, size=24, attrs=""):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", e(text), at)


api_lines = lambda scene, i: [l for l in logs(scene, i, "api") if '"GET / HTTP' not in l]

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 9강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">React와 Next.js에<br>붙이기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">서버는 답했는데 브라우저가 막았어요<br>다리를 놓거나, 허락 표시를 달아요</p>']
cov.append(nbox(1100, 190, 700, 130, "브라우저", "#7FA6F2", ":5173", 2, fill="#252C3A", subc="#C9D2E3", mono=False))
cov.append(nbox(1100, 770, 700, 130, "FastAPI", "#5BC48A", ":8000", 2, fill="#252C3A", subc="#C9D2E3"))
cov.append(arrow(1260, 330, 1260, 760, "#E79A2C", 3, 5, 20))
cov.append(arrow(1640, 760, 1640, 330, "#4FC1C8", 4, 5, 20, dash=True))
cov.append(svgpath("cov-req", "M1260,340 L1260,520"))
cov.append(svgpath("cov-res", "M1640,750 L1640,600"))
cov.append(p(f"position:absolute;left:1100px;top:500px;width:320px;padding:8px 0;border-radius:12px;background:#E79A2C;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "GET /products", PATH(3, "cov-req", 1300)))
cov.append(p(f"position:absolute;left:1480px;top:580px;width:320px;padding:8px 0;border-radius:12px;background:#4FC1C8;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "200 + 허락 표시", PATH(4, "cov-res", 1300)))
W("cover", cov, "FastAPI 9강이에요. 8강까지 FastAPI와 PostgreSQL로 쇼핑몰 API를 만들었어요. 오늘은 그 API를 React 13강과 14강의 상품 목록 앱, Next.js 6강의 서버 컴포넌트에 붙여요. 주소만 바꾸면 될 것 같지만 브라우저에서 CORS라는 검사에 막혀요. 서버는 답했는데 브라우저가 코드에 넘기지 않는 거예요. 화면 서버가 대신 다녀오는 길(Vite proxy)과 서버가 허락 표시를 다는 길(CORSMiddleware) 두 가지로 풀고, 주문 버튼까지 붙여요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. 왜 막히나요"

o = [sec("why")] + H(P1, "React 앱의 주소를 FastAPI로 바꾸면, 상품 대신 오류가 떠요")
ml = src_lines("my-shop/src/components/ProductList.tsx", "start")
k0 = ml.index("  useEffect(() => {")
seg = ml[k0:k0 + 9]
seg = [l.replace('fetch("/api/products.json", { cache: "no-cache" })', 'fetch("http://localhost:8000/products")') for l in seg]
ed = Ed(96, 196, 1000, seg, "ProductList.tsx", 23, start=k0 + 1, path="my-shop/src/components")
o.append(ed.html())
i_f = ed.find("fetch(")
o.append(ed.tint(1, i_f, 1, REQ, 0.25))
x_, y_, w_, h_ = ed.word(i_f, '"http://localhost:8000/products"')
o.append(underline(1, x_, x_ + w_, y_ + h_ - 4, lt(REQ), 5))
o.append(small_label(96, 196 + ed.h + 12, "React 14강 끝 모양에서 이 한 줄만 바꿨어요 (/api/products.json → http://localhost:8000/products)", SUB, 1, 22))
bw = Browser(1140, 196, 684, Page(error="상품을 불러오지 못했어요"), h_css=440, attrs=rise(2))
o.append(bw.html())
o.append(drawn(1140, 196 + bw.h + 10, "브라우저 화면과 Console · 재구성 그림"))
cy = 196 + ed.h + 62
CORS_MSG = "Access to fetch at 'http://localhost:8000/products' from origin 'http://localhost:5173' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource."
o.append(console(96, cy, 1000, [("error", CORS_MSG, ""), ("error", "Failed to load resource: net::ERR_FAILED", ""), ("error", "TypeError: Failed to fetch", "")], 19, rise(3)))
W("why", o, "8강의 shop-api를 켜 두고, React 14강의 my-shop에서 fetch 주소 한 줄을 우리 FastAPI 주소로 바꿔요. 상품 파일 대신 데이터베이스의 상품을 받으려는 거예요. 저장하고 브라우저를 보면 카드 대신 React 14강에서 만든 빨간 안내, 상품을 불러오지 못했어요가 떠요. F12의 Console에는 긴 빨간 줄이 있어요. 끝부분을 읽으면 Access-Control-Allow-Origin 헤더가 없어서 CORS 정책으로 막았다는 말이에요. React 13강에서 한 장으로 본 그 오류예요. 그 아래 TypeError: Failed to fetch는 React 14강의 catch에서 console.error가 찍은 줄이에요. 개발 중에는 StrictMode 때문에 같은 줄이 두 번씩 보일 수 있어요." + DRAWN + " Console의 CORS 문장은 실제 Chromium에서 이 화면을 열어 확인한 문장이에요.")

o = [sec("why_log")] + H(P1, "그런데 서버 터미널에는 200이 찍혀 있어요")
st = sterm(96, 196, 1728, [l for l in SC["api_start_136"] if "Application startup" in l] + api_lines("why", 0), 24, tid="whylog")
o.append(st.html())
o.append(st.box(1, 1, '"GET /products HTTP/1.1" 200', GR))
o.append(tag(st.xs(1, st.lines[1][1]) + 30, st.y(1), "서버는 답했어요", lt(GR), 1, 26))
tc = cterm(96, st.top + st.h + 32, 1728, "why", 0, 24, "터미널 · 고객 (브라우저처럼 Origin을 붙여 보내기)", fade(2), min_fs=24)
o.append(tc.html())
o.append(tc.under(2, 0, "-H 'Origin: http://localhost:5173'", HDR))
o.append(tag(tc.xs(0, tc.lines[0][1]) + 30, tc.y(0), "브라우저가 붙이는 헤더", lt(HDR), 2, 24))
i_ct = tc.find("content-type")
x0, y0_, _, hh = tc.word(i_ct, tc.lines[i_ct][1])
o.append(outline(3, tc.x + 14, tc.ly(2) - 1, 700, (i_ct - 1) * tc.fs * tc.lh + 6, lt(HDR), 3, 10, dash=True))
o.append(tag(tc.x + 740, tc.y(3), "응답 헤더에 access-control-allow-origin이 없어요", lt(HDR), 3, 26))
o.append(caption(tc.top + tc.h + 30, "서버는 상품을 보냈어요. 받은 답을 코드에 넘기지 않은 쪽은 브라우저예요", 4))
W("why_log", o, "FastAPI를 켠 터미널을 보면 GET /products 200이 찍혀 있어요. 요청은 서버에 닿았고 서버는 상품을 돌려줬어요. 브라우저가 보낸 요청을 curl로 똑같이 보내 봐요. 브라우저는 fetch를 보낼 때 Origin 헤더에 지금 화면의 출처, http://localhost:5173을 적어서 보내요. -H로 같은 헤더를 붙였어요. 응답은 200이고 본문에 상품 네 개가 다 있어요. 헤더를 보면 access-control-allow-origin이라는 줄이 없어요. 브라우저는 이 줄을 보고 다른 출처의 화면에 답을 넘겨도 되는지 정해요. 이 줄이 없으니 받은 답을 버리고 fetch를 실패로 끝냈어요. curl은 브라우저가 아니라서 이 검사를 하지 않고 다 보여 줘요." + CURLN)

# =====================================================================================================================
# Part 2: the big picture
# =====================================================================================================================
P2 = "2. 큰 그림"

o = [sec("big")] + H(P2, "다른 출처로 가는 요청을 검사하는 건 브라우저뿐이에요")
o.append(nbox(96, 236, 440, 210, "브라우저", CLI, "화면은 localhost:5173", None, fs=40, mono=False))
o.append(nbox(96, 600, 440, 210, "Next 서버", MID, "localhost:3000", None, fs=40, mono=False))
o.append(nbox(1384, 236, 440, 574, "FastAPI", SRV, "localhost:8000", None, fs=44))
o.append(arrow(546, 341, 1374, 341, REQ, 1, 5, 22, wipe=True))
o.append(label(960, 300, "fetch(\"http://localhost:8000/products\")", REQ, 1, 24))
o.append(p(f"position:absolute;left:810px;top:372px;width:300px;padding:8px 0;border-radius:12px;background:{RED};text-align:center;font-size:26px;font-weight:900;color:#FFFFFF", "CORS 검사", fade(2)))
o.append(label(960, 456, "출처가 달라요: 5173 → 8000", RED, 2, 24, mono=False))
o.append(arrow(546, 705, 1374, 705, REQ, 3, 5, 22, wipe=True))
o.append(label(960, 664, "fetch(\"http://localhost:8000/products\")", REQ, 3, 24))
o.append(p(f"position:absolute;left:810px;top:736px;width:300px;padding:8px 0;border-radius:12px;background:{GR};text-align:center;font-size:26px;font-weight:900;color:#FFFFFF", "검사 없음", fade(4)))
o.append(label(960, 820, "서버에서 서버로 묻는 일이에요", GR, 4, 24, mono=False))
o.append(caption(890, "CORS는 화면 속 코드가 다른 사이트의 답을 몰래 읽지 못하게 브라우저가 하는 검사예요. curl과 서버는 하지 않아요", 5, SUB, 28))
W("big", o, "오늘의 큰 그림이에요. 오른쪽이 8강까지 만든 FastAPI, 8000번이에요. 왼쪽 위는 브라우저예요. 화면은 Vite가 5173번에서 내줬어요. 이 화면 속 코드가 8000번에 fetch를 보내면 출처가 달라서 브라우저가 CORS 검사를 해요. 왼쪽 아래는 Next 서버, 3000번이에요. Next.js 6강의 서버 컴포넌트는 Next 서버에서 실행되니까 같은 fetch라도 서버가 서버에 묻는 일이에요. 여기에는 검사가 없어요. CORS는 내가 연 화면의 코드가 다른 사이트의 데이터를 몰래 읽지 못하게 브라우저가 거는 규칙이에요. 그래서 앞 장의 curl처럼 브라우저가 아닌 쪽은 아무것도 막히지 않아요. 색은 브라우저 파랑, FastAPI 초록, 화면을 내주는 Vite와 Next 서버 갈색, 요청 주황으로 모든 장에서 같아요.")

o = [sec("origin")] + H(P2, "출처는 프로토콜, 호스트, 포트 세 칸이 다 같아야 같아요")
PARTS_URL = [("http://", "프로토콜", GRAY), ("localhost", "호스트", CLI), (":5173", "포트", SRV), ("/api/products", "경로는 안 봐요", "#8A92A0")]
x = 300
fs_u = 64
for k, (t_, nm, c) in enumerate(PARTS_URL):
    w_ = tw(t_, fs_u) + 40
    dash_ = "dashed" if k == 3 else "solid"
    o.append(p(f"position:absolute;left:{x:.0f}px;top:216px;width:{w_:.0f}px;height:100px;box-sizing:border-box;border-bottom:8px {dash_} {c};text-align:center;font-family:{MONO};font-size:{fs_u}px;line-height:90px;font-weight:700;color:{c};white-space:nowrap", e(t_), rise(1 + k) if k else ""))
    o.append(p(f"position:absolute;left:{x + w_ / 2 - 160:.0f}px;top:336px;width:320px;text-align:center;font-size:30px;font-weight:900;color:{c}", e(nm), fade(1 + k) if k else ""))
    x += w_ + 6
cols = [("화면 출처 http://localhost:5173 에서 부른 주소", 980), ("같은 출처?", 300), ("다른 칸", 448)]
RW = [("http://localhost:5173/api/products", "같아요", "없어요 (경로만 달라요)"),
      ("http://localhost:8000/products", "달라요", "포트"),
      ("http://127.0.0.1:5173/api/products", "달라요", "호스트 글자"),
      ("https://localhost:5173/api/products", "달라요", "프로토콜")]
clr = {}
for r, row in enumerate(RW):
    clr[(r, 1)] = GR if row[1] == "같아요" else RED
o.append(table(96, 440, 1728, cols, [[e(c) for c in row] for row in RW], 28, 84, colors=clr, mono_cols=(0,), attrs=STAGGER(5, 120)))
o.append(why("포트까지 따지는 건, 한 컴퓨터에서도 포트마다 다른 프로그램이 다른 주인으로 돌 수 있어서예요.", 6))
W("origin", o, "출처는 주소의 앞 세 칸, 프로토콜과 호스트와 포트예요. 경로는 보지 않아요. 화면을 http://localhost:5173에서 받았다면, 같은 5173번의 /api/products는 같은 출처라서 검사가 없어요. 8000번은 포트가 달라서 다른 출처예요. 같은 컴퓨터를 가리키는 127.0.0.1도 글자가 다르니 다른 출처예요. https로 바뀌어도 달라요. React 13강에서 본 세 칸을 오늘은 서버 쪽에서 다시 써요. 2강의 주소 다섯 조각에서 앞 세 조각이 출처예요.")

o = [sec("allow")] + H(P2, "브라우저는 응답의 허락 표시를 보고 코드에 넘길지 정해요")
o.append(nbox(96, 236, 360, 610, "브라우저", CLI, ":5173의 화면", None, fs=38, mono=False))
o.append(nbox(1464, 236, 360, 610, "FastAPI", SRV, ":8000", None, fs=40))
o.append(arrow(466, 320, 1454, 320, REQ, 1, 5, 22, wipe=True))
o.append(label(960, 282, "GET /products", REQ, 1, 26))
o.append(label(960, 360, "Origin: http://localhost:5173", HDR, 1, 24))
o.append(arrow(1454, 520, 466, 520, RESP, 2, 5, 22, dash=True, wipe=True))
o.append(label(960, 482, "200 + 상품 네 개", RESP, 2, 26))
o.append(label(960, 558, "(허락 표시 없음 · 8강 서버)", GRAY, 2, 24))
o.append(p(f"position:absolute;left:486px;top:592px;font-size:26px;font-weight:900;color:{RED};white-space:nowrap", "✕ 코드에는 TypeError: Failed to fetch", fade(3)))
o.append(arrow(1454, 728, 466, 728, RESP, 4, 5, 22, dash=True, wipe=True))
o.append(label(960, 690, "200 + 상품 네 개", RESP, 4, 26))
o.append(label(960, 768, "access-control-allow-origin: http://localhost:5173", HDR, 4, 24))
o.append(p(f"position:absolute;left:486px;top:796px;font-size:26px;font-weight:900;color:{GR};white-space:nowrap", "✓ 코드가 res.json()으로 받아요", fade(5)))
o.append(caption(880, "고칠 길은 둘이에요. 같은 출처로 부르거나(3파트), 서버가 허락 표시를 달거나(4파트)", 6, INK, 30))
W("allow", o, "브라우저는 다른 출처로 요청을 보낼 때 Origin 헤더에 화면의 출처를 적어요. 서버는 답을 보내고, 브라우저는 그 답의 헤더에서 access-control-allow-origin을 찾아요. 8강 서버처럼 이 줄이 없으면 답이 왔어도 버리고 fetch를 실패로 끝내요. 그래서 1파트에서 catch로 갔어요. 서버가 이 줄에 우리 화면의 출처를 적어 주면 브라우저가 코드에 넘겨서 res.json()으로 읽을 수 있어요. 고칠 길은 둘이에요. 처음부터 같은 출처로 부르게 다리를 놓거나, 서버가 이 허락 표시를 달아요. 3파트와 4파트에서 하나씩 해요.")

# =====================================================================================================================
# Part 3: Vite proxy
# =====================================================================================================================
P3 = "3. 길 하나: Vite proxy"

o = [sec("proxy_big")] + H(P3, "브라우저는 5173번에만 묻고, Vite가 8000번에 다녀와요")
o.append(nbox(96, 236, 400, 220, "브라우저", CLI, "localhost:5173", None, fs=40, mono=False))
o.append(nbox(760, 236, 400, 220, "Vite", MID, "localhost:5173", None, fs=40))
o.append(nbox(1424, 236, 400, 220, "FastAPI", SRV, "localhost:8000", None, fs=40))
o.append(arrow(506, 316, 750, 316, REQ, 1, 5, 20, wipe=True))
o.append(arrow(1170, 316, 1414, 316, REQ, 2, 5, 20, wipe=True))
o.append(arrow(1414, 386, 1170, 386, RESP, 3, 5, 20, dash=True, wipe=True))
o.append(arrow(750, 386, 506, 386, RESP, 3, 5, 20, dash=True, wipe=True))
o.append(label(628, 276, "/api/products", REQ, 1, 22))
o.append(label(1292, 276, "/products", REQ, 2, 22))
o.append(small_label(520, 470, "같은 출처 · 검사 없음", GR, 1, 24))
o.append(small_label(1190, 470, "서버끼리 · 검사 없음", GR, 2, 24))
cols = [("", 200), ("화면 코드의 fetch", 420), ("Vite가 넘기는 곳", 1108)]
RW = [("React 13강", '"/api/products.json"', "http://localhost:8000/api/products.json  (파이썬 http.server)"),
      ("오늘", '"/api/products"', "http://localhost:8000/products  (FastAPI, 앞의 /api를 떼고)")]
o.append(table(96, 580, 1728, cols, [[e(c) for c in r] for r in RW], 28, 88, colors={(1, 0): MID, (1, 2): SRV}, mono_cols=(1, 2), attrs=fade(4)))
o.append(caption(850, "React 13강에서 쓴 다리를 그대로 쓰고, 넘기는 주소만 맞춰요", 5, SUB, 28))
W("proxy_big", o, "첫째 길은 React 13강에서 이미 쓴 Vite proxy예요. 화면 코드는 5173번, 화면을 받은 그 출처에만 물어요. 같은 출처라서 브라우저가 검사하지 않아요. 5173번을 지키는 Vite 개발 서버가 /api로 시작하는 요청을 받아 8000번에 대신 다녀와요. 이 구간은 서버끼리라서 검사가 없어요. React 13강에서는 /api/products.json을 그대로 파이썬 서버에 넘겼어요. 그 서버는 api 폴더의 파일을 내주는 서버라 주소가 맞았어요. FastAPI의 주소는 /products라서, Vite가 넘길 때 앞의 /api를 떼어 줘야 해요. 서버 코드는 하나도 안 바꿔요.")

o = [sec("proxy_code")] + H(P3, "vite.config.ts에서 /api를 떼고 넘기게 해요")
vc = res_file("my-shop/vite.config.ts")
ed = Ed(96, 196, 1000, vc, "vite.config.ts", 25, path="my-shop", lang="TS")
o.append(ed.html())
i_t = ed.find("target:")
i_r = ed.find("rewrite:")
o.append(ed.tint(1, ed.find('"/api": {'), 4, MID, 0.22))
o.append(tag(ed.end(i_t) + 24, ed.cy(i_t), "어디로 넘길지", lt(SRV), 2, 24))
o.append(ed.under(3, i_r, 'path.replace("/api", "")', REQ))
o.append(tag(ed.left, ed.top + ed.h + 30, "path.replace(\"/api\", \"\"): /api/products → /products", REQ, 3, 26, lead=False))
o.append(small_label(1150, 200, "React 13강의 한 줄", GRAY, 1, 24))
o.append(code_chip(1150, 240, '"/api": "http://localhost:8000",', GRAY, fade(1), 22))
vlog = do_logs("proxy", "vite")
vt = T(1150, 360, 674, [("out", l) for l in vlog], 21, "터미널 · npm run dev", fade(4), min_fs=21)
o.append(vt.html())
o.append(small_label(1150, 360 + vt.h + 14, "저장하면 Vite가 스스로 다시 켜져요", MID, 4, 24))
o.append(why("FastAPI의 주소에는 /api가 없어서, 넘기기 전에 앞의 /api를 떼어 줘야 같은 경로가 돼요.", 5))
W("proxy_code", o, "React 13강의 vite.config.ts에는 \"/api\": \"http://localhost:8000\" 한 줄이 있었어요. 넘길 곳 주소 하나만 적은 짧은 모양이에요. 넘기면서 주소를 바꾸려면 이 자리를 중괄호 객체로 바꿔요. target은 넘길 서버, rewrite는 넘기기 전에 경로를 고치는 함수예요. path에는 /api/products 같은 경로가 들어오고, replace로 앞의 /api를 빈 글자로 바꾸면 /products가 돼요. 공식 문서는 같은 일을 정규식 /^\\/api/로 적는데, 우리는 처음 한 번만 바꾸는 replace로 충분해요. 저장하면 npm run dev 터미널에 vite.config.ts changed, restarting server가 찍히고 Vite가 스스로 다시 켜져요. 코드는 저장할 때 Prettier가 정리한 모양이에요." + VITEN)

o = [sec("proxy_curl")] + H(P3, "5173번에 물었는데, 답은 FastAPI가 했어요")
o.append(small_label(96, 200, "ProductList.tsx의 fetch 주소도 /api/products로", MID, None, 24))
o.append(code_chip(700, 190, 'const res = await fetch("/api/products");', MID, "", 24))
tc = cterm(96, 270, 1728, "proxy", 0, 28, "터미널 · 고객", tid="pxterm", min_fs=28)
o.append(tc.html())
o.append(tc.under(1, 0, "localhost:5173/api/products", CLI))
st = sterm(96, tc.top + tc.h + 96, 1728, api_lines("proxy", 0), 28, attrs=fade(2))
o.append(st.html())
o.append(arrow(1600, tc.top + tc.h + 6, 1600, st.top - 6, REQ, 2, 5, 16))
o.append(small_label(1626, tc.top + tc.h + 32, "Vite가 대신", MID, 2, 24))
o.append(st.box(3, 0, "GET /products", REQ))
o.append(tag(st.xs(0, st.lines[0][1]) + 30, st.y(0), "/api가 떨어진 주소", lt(REQ), 3, 26))
o.append(caption(st.top + st.h + 36, "브라우저는 5173번하고만 얘기해서, 고칠 서버 코드가 없어요", 4))
W("proxy_curl", o, "ProductList.tsx의 fetch 주소를 /api/products로 바꾸고, 브라우저가 보낼 요청을 curl로 똑같이 보내 봐요. 5173번에 /api/products를 물었는데 FastAPI의 상품 네 개가 와요. FastAPI 터미널에는 GET /products 200이 찍혀요. /api가 떨어진 주소예요. Vite가 rewrite대로 고쳐서 넘긴 거예요. 브라우저를 새로고침하면 데이터베이스의 상품 네 장이 그려져요. 데이터베이스의 상품에는 category가 없어서 문구, 차, 소품 버튼을 누르면 0개로 보여요. 오늘은 전체로 두고 봐요. 브라우저는 처음부터 끝까지 5173번하고만 얘기해서 CORS 검사가 없어요. 그래서 이 길은 서버 코드를 바꾸지 않아요. 터미널에서는 응답 JSON이 한 줄로 길어서 창 끝에서 다음 줄로 넘어가요." + CURLN + VITEN)

# =====================================================================================================================
# Part 4: CORSMiddleware
# =====================================================================================================================
P4 = "4. 길 둘: CORSMiddleware"

o = [sec("cors_code")] + H(P4, "서버에 허락 표시를 다는 건 main.py 여덟 줄이에요")
L137 = RES["main"]["s137"].rstrip("\n").split("\n")
pick = [0, 1, 2, 3, 4, None] + list(range(11, 19))
lines_ = [L137[k] if k is not None else "⋯" for k in pick]
nums_ = [k + 1 if k is not None else None for k in pick]
ed = Ed(96, 196, 1180, lines_, "main.py", 23, path="shop-api", lang="PY", nums=nums_)
o.append(ed.html())
o.append(ed.tint(1, 2, 1, SRV, 0.22))
i_m = lines_.index("app.add_middleware(")
o.append(ed.tint(1, i_m, 6, SRV, 0.22))
TAGS = [("allow_origins", "들어와도 되는 화면의 출처", HDR), ("allow_methods", "메서드는 전부", REQ), ("allow_headers", "헤더도 전부 (Content-Type 포함)", HDR)]
for k, (kw, txt, c) in enumerate(TAGS):
    i = next(j for j, l in enumerate(lines_) if kw in l)
    o.append(ed.under(2 + k, i, kw, c))
    o.append(tag(1300, ed.cy(i), txt, c, 2 + k, 24, lead=False))
rl = do_logs("cors", "api")
rows_ = [logrow(l) for l in rl if "WatchFiles" in l or "startup complete" in l]
rt = T(96, 196 + ed.h + 26, 1728, rows_, 22, "서버 터미널 · uv run fastapi dev", fade(5))
o.append(rt.html())
o.append(why("미들웨어는 모든 요청과 응답이 지나가는 문이라, 경로 함수마다 헤더를 적지 않아도 돼요.", 6))
W("cors_code", o, "둘째 길은 서버가 허락 표시를 다는 거예요. FastAPI에 들어 있는 CORSMiddleware를 3번 줄처럼 불러오고, app = FastAPI() 바로 아래에서 app.add_middleware로 붙여요. 미들웨어는 모든 요청이 경로 함수에 닿기 전과 응답이 나가기 전에 지나가는 문이에요. 그래서 경로 함수를 하나도 안 고쳐도 모든 응답에 헤더가 붙어요. allow_origins는 허락할 화면의 출처 목록이에요. 우리 React 화면, http://localhost:5173 하나만 적었어요. allow_methods와 allow_headers의 별표는 메서드와 헤더를 가리지 않고 허락한다는 뜻이에요. JSON을 보낼 때 붙이는 Content-Type 헤더도 여기서 허락돼요. 저장하면 fastapi dev가 바뀐 파일을 보고 서버를 스스로 다시 켜요. 이 코드가 오늘 끝 코드예요. 6번에서 11번 줄은 8강과 같아서 접었어요." + CURLN)

o = [sec("cors_curl")] + H(P4, "허락 표시는 목록에 있는 출처에만 붙어요")


def hdrs(rows):
    """Command, status line and headers (without date and server); the body is the same four products (notes say so)."""
    out = []
    for kind, t in no_date(rows):
        if kind in ("cmd", "ok", "err", "hdr"):
            out.append((kind, t))
    return out


t1 = cterm(96, 196, 1728, "cors", 0, 26, "터미널 · 고객 · 출처 5173", keep=hdrs)
o.append(t1.html())
o.append(t1.box(1, t1.find("access-control-allow-origin"), t1.lines[t1.find("access-control-allow-origin")][1], HDR))
o.append(tag(t1.xs(t1.find("access-control-allow-origin"), t1.lines[t1.find("access-control-allow-origin")][1]) + 30, t1.y(t1.find("access-control-allow-origin")), "허락 표시", lt(HDR), 1, 26))
t2 = cterm(96, t1.top + t1.h + 30, 1728, "cors", 1, 26, "터미널 · 고객 · 출처 3000", fade(2), keep=lambda r: hdrs(r) + [("out", "")])
o.append(t2.html())
o.append(t2.under(2, 0, "http://localhost:3000", RED))
iv = t2.find("vary") + 1   # the empty line where the header would be
o.append(outline(3, t2.x + 14, t2.ly(iv) + 2, 760, t2.fs * t2.lh, lt(RED), 3, 8, dash=True))
o.append(tag(t2.x + 800, t2.y(iv), "허락 표시가 없어요", lt(RED), 3, 26))
o.append(caption(t2.top + t2.h + 30, "목록에 없는 출처의 화면이 부르면, 브라우저는 1파트처럼 막아요", 4))
W("cors_curl", o, "서버를 다시 켠 뒤 같은 curl을 보내요. 출처가 http://localhost:5173이면 응답에 access-control-allow-origin: http://localhost:5173이 붙어요. 브라우저는 이 줄을 보고 우리 화면 코드에 답을 넘겨요. 출처를 3000번으로 바꿔 보내면 상태는 그대로 200이고 본문도 똑같이 오지만 허락 표시가 없어요. 목록에 없는 출처의 화면이라면 1파트처럼 막혀요. vary: Origin은 Origin에 따라 답이 달라진다는 표시라서 캐시가 섞이지 않게 해 줘요. 두 응답의 본문은 상품 네 개로 같아서 줄였고, date와 server 줄도 뺐어요." + CURLN)

o = [sec("preflight")] + H(P4, "JSON을 보내는 POST 앞에는 OPTIONS가 먼저 가요")
# a sequence diagram on the left
LX, RX = 180, 600
o.append(p(f"position:absolute;left:{LX - 90}px;top:200px;width:180px;text-align:center;font-size:28px;font-weight:900;color:{CLI}", "브라우저"))
o.append(p(f"position:absolute;left:{RX - 90}px;top:200px;width:180px;text-align:center;font-size:28px;font-weight:900;color:{SRV}", "FastAPI"))
o.append(f'<div style="position:absolute;left:{LX - 2}px;top:250px;width:4px;height:640px;background:{CLI};opacity:.35"></div>')
o.append(f'<div style="position:absolute;left:{RX - 2}px;top:250px;width:4px;height:640px;background:{SRV};opacity:.35"></div>')
SEQ = [(310, "OPTIONS /orders", REQ, False, "① 이 출처, POST, content-type 돼요?"), (450, "200 + 허락 세 줄", RESP, True, "② 돼요"),
       (630, "POST /orders", REQ, False, "③ 그제야 진짜 주문"), (770, "201 + 허락 표시", RESP, True, "④ 코드가 받아요")]
for k, (yy, txt, c, back, cap) in enumerate(SEQ):
    o.append(arrow(RX - 10, yy, LX + 10, yy, c, k + 1, 4, 18, dash=True, wipe=True) if back else arrow(LX + 10, yy, RX - 10, yy, c, k + 1, 4, 18, wipe=True))
    o.append(label((LX + RX) / 2, yy - 30, txt, c, k + 1, 22))
    o.append(p(f"position:absolute;left:{LX + 10}px;top:{yy + 14}px;width:{RX - LX - 20}px;text-align:center;font-size:21px;color:{SUB}", e(cap), fade(k + 1)))
tp = cterm(700, 196, 1124, "cors", 3, 22, "터미널 · 고객 · 브라우저가 먼저 보내는 요청", keep=no_date, min_fs=20)
o.append(tp.html())
for k, nm in enumerate(("access-control-allow-origin", "access-control-allow-methods", "access-control-allow-headers")):
    i = tp.find(nm)
    o.append(tp.mark(2, i, tp.lines[i][1], HDR, 0, 0.30))
sl = api_lines("cors", 3) + api_lines("cors", 5)
st = sterm(700, tp.top + tp.h + 26, 1124, sl, 22, attrs=fade(3))
o.append(st.html())
o.append(why("JSON 본문은 서버가 미리 준비하지 못한 요청일 수 있어서, 브라우저가 먼저 되는지 물어봐요.", 5))
W("preflight", o, "주문처럼 Content-Type: application/json을 붙인 POST를 다른 출처로 보내면, 브라우저는 진짜 요청 전에 OPTIONS 요청을 먼저 보내요. 이것을 사전 요청, preflight라고 해요. 오른쪽은 브라우저가 보내는 OPTIONS를 curl로 똑같이 보낸 거예요. Access-Control-Request-Method에 POST를, Access-Control-Request-Headers에 content-type을 적어서 이 출처에서 이런 요청을 보내도 되는지 물어요. CORSMiddleware가 200과 허락 세 줄로 답해요. access-control-allow-methods에 QUERY까지 있는 건 별표를 Starlette 1.11이 아는 메서드 전부로 풀어 적어서예요. max-age 600은 이 답을 600초 동안 기억해서 다시 묻지 않는다는 뜻이에요. 허락이 오면 그제야 진짜 POST가 가고 201에 허락 표시가 붙어요. 서버 터미널에 OPTIONS와 POST 두 줄이 찍혀요. 목록에 없는 3000번 출처로 같은 OPTIONS를 보내면 400 Bad Request와 Disallowed CORS origin이 와요. Vite proxy 길에서는 같은 출처라서 OPTIONS가 가지 않아요." + CURLN)

# =====================================================================================================================
# Part 5: the two paths side by side
# =====================================================================================================================
P5 = "5. 두 길 비교"

o = [sec("compare")] + H(P5, "개발할 때는 proxy, 화면과 API 주소가 다른 배포에서는 CORS")
cols = [("", 410), ("Vite proxy", 600), ("CORSMiddleware", 718)]
RW = [("고치는 파일", "my-shop/vite.config.ts (화면 쪽)", "shop-api/main.py (서버 쪽)"),
      ("fetch 주소", '"/api/products" · 같은 출처', '"http://localhost:8000/products" · 다른 출처'),
      ("브라우저 검사", "없어요", "있어요. 허락 표시를 보고 통과해요"),
      ("JSON POST 앞의 OPTIONS", "없어요", "있어요"),
      ("npm run build 뒤에는", "proxy가 없어요 (개발 서버 설정이라서)", "그대로 동작해요 (서버가 다는 헤더라서)")]
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in RW], 27, 92, colors={(0, 1): MID, (0, 2): SRV}, attrs=STAGGER(1, 110)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{200 + 60 + 5 * 92 + 40}px;width:1728px;height:120px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {RED};display:flex;flex-direction:row;align-items:center;gap:30px;padding:0 36px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{RED};white-space:nowrap", e('allow_origins=["*"]'))
         + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", "아무 사이트의 화면이나 우리 API 답을 읽을 수 있게 돼요. 허락할 출처를 하나씩 적어요.") + '</div>')
o.append(caption(912, "오늘 끝 코드는 둘 다 둬요. 화면은 proxy로 부르고, 서버는 5173만 허락해요", 3, SUB, 28))
W("compare", o, "두 길을 나란히 놓았어요. proxy는 화면 쪽 설정이라 서버를 안 고치고, 브라우저 입장에서는 같은 출처라 검사도 OPTIONS도 없어요. 대신 npm run dev로 켠 Vite 개발 서버가 있어야만 동작해요. npm run build로 만든 파일을 배포하면 그 파일을 내주는 서버에는 이 proxy가 없어요. 그래서 화면 주소와 API 주소가 다르게 배포되면 서버가 CORS 허락 표시를 달아야 해요. 배포는 이 과목에서 다루지 않고, 이런 차이가 있다는 것만 알아 둬요. 별표로 모든 출처를 허락하면 아무 사이트의 화면 코드나 우리 API의 답을 읽을 수 있게 돼요. 허락할 출처를 하나씩 적어요. 오늘 끝 코드는 화면이 proxy로 부르고, 서버도 5173을 허락해 두는 모양이에요. 그래서 둘 중 어느 주소로 불러도 돼요.")
