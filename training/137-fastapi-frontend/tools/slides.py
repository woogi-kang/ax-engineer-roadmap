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
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">서버는 200을 보냈는데 화면에는 상품이 없어요<br>proxy와 CORS 설정으로 해결해요</p>']
cov.append(nbox(1100, 190, 700, 130, "브라우저", "#7FA6F2", ":5173", 2, fill="#252C3A", subc="#C9D2E3", mono=False))
cov.append(nbox(1100, 770, 700, 130, "FastAPI", "#5BC48A", ":8000", 2, fill="#252C3A", subc="#C9D2E3"))
cov.append(arrow(1260, 330, 1260, 760, "#E79A2C", 3, 5, 20))
cov.append(arrow(1640, 760, 1640, 330, "#4FC1C8", 4, 5, 20, dash=True))
cov.append(svgpath("cov-req", "M1260,340 L1260,520"))
cov.append(svgpath("cov-res", "M1640,750 L1640,600"))
cov.append(p(f"position:absolute;left:1100px;top:500px;width:320px;padding:8px 0;border-radius:12px;background:#E79A2C;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "GET /products", PATH(3, "cov-req", 1300)))
cov.append(p(f"position:absolute;left:1480px;top:580px;width:320px;padding:8px 0;border-radius:12px;background:#4FC1C8;text-align:center;font-family:{MONO};font-size:26px;font-weight:700;color:{INK}", "200 + 허용 헤더", PATH(4, "cov-res", 1300)))
W("cover", cov, "8강까지 만든 쇼핑몰 API를 React의 상품 목록과 Next.js의 서버 컴포넌트에 연결해요. fetch 주소만 바꾸면 될 것 같지만, 브라우저가 CORS 검사로 막아요. 서버가 보낸 응답을 화면 코드에 넘기지 않는 거예요. Vite proxy와 CORSMiddleware로 각각 해결해 보고, 상품 카드에 주문 버튼도 추가해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. CORS로 막힌 화면"

o = [sec("why")] + H(P1, "fetch 주소를 FastAPI로 바꾸자 상품 대신 오류가 나와요")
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
o.append(small_label(96, 196 + ed.h + 12, "시작 파일에서 이 한 줄만 바꿨어요 (/api/products.json → http://localhost:8000/products)", SUB, 1, 22))
bw = Browser(1140, 196, 684, Page(error="상품을 불러오지 못했어요"), h_css=440, attrs=rise(2))
o.append(bw.html())
o.append(drawn(1140, 196 + bw.h + 10, "브라우저 화면과 Console · 재구성 그림"))
cy = 196 + ed.h + 62
CORS_MSG = "Access to fetch at 'http://localhost:8000/products' from origin 'http://localhost:5173' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource."
o.append(console(96, cy, 1000, [("error", CORS_MSG, ""), ("error", "Failed to load resource: net::ERR_FAILED", ""), ("error", "TypeError: Failed to fetch", "")], 19, rise(3)))
W("why", o, "8강의 shop-api를 실행해 두고, my-shop의 fetch 주소 한 줄을 FastAPI 주소로 바꿨어요. my-shop은 새로 만든 Vite 프로젝트에 시작 파일을 덮어쓴 폴더이고, 코드는 React 14강을 마친 상태와 같아요. 저장하고 브라우저를 보면 상품 카드 대신 \"상품을 불러오지 못했어요\"가 나와요. F12의 Console에는 긴 오류가 있어요. 뒷부분에 Access-Control-Allow-Origin 헤더가 없어서 CORS 정책으로 막았다고 적혀 있어요. React 13강에서 본 오류예요. 맨 아래 TypeError: Failed to fetch는 catch의 console.error가 출력했어요. 개발 중에는 StrictMode 때문에 같은 줄이 두 번씩 나올 수 있어요." + RUNN + " Console의 CORS 문장은 실제 Chromium에서 이 화면을 열어 확인했어요.")

o = [sec("why_log")] + H(P1, "서버 로그에는 200이 남아 있어요")
st = sterm(96, 196, 1728, [l for l in SC["api_start_136"] if "Application startup" in l] + api_lines("why", 0), 24, tid="whylog")
o.append(st.html())
o.append(st.box(1, 1, '"GET /products HTTP/1.1" 200', GR))
o.append(tag(st.xs(1, st.lines[1][1]) + 30, st.y(1), "서버는 응답했어요", lt(GR), 1, 26))
tc = cterm(96, st.top + st.h + 32, 1728, "why", 0, 24, "터미널 · curl (브라우저처럼 Origin 헤더를 붙인 요청)", fade(2), min_fs=24)
o.append(tc.html())
o.append(tc.under(2, 0, "-H 'Origin: http://localhost:5173'", HDR))
o.append(tag(tc.xs(0, tc.lines[0][1]) + 30, tc.y(0), "브라우저가 붙이는 헤더", lt(HDR), 2, 24))
i_ct = tc.find("content-type")
x0, y0_, _, hh = tc.word(i_ct, tc.lines[i_ct][1])
o.append(outline(3, tc.x + 14, tc.ly(2) - 1, 700, (i_ct - 1) * tc.fs * tc.lh + 6, lt(HDR), 3, 10, dash=True))
o.append(tag(tc.x + 740, tc.y(3), "응답 헤더에 access-control-allow-origin이 없어요", lt(HDR), 3, 26))
o.append(caption(tc.top + tc.h + 30, "서버는 상품을 보냈고, 브라우저가 이 응답을 코드에 넘기지 않았어요", 4))
W("why_log", o, "FastAPI를 실행한 터미널에는 GET /products 200이 있어요. 요청이 서버에 도착했고 서버가 상품을 보냈다는 뜻이에요. 브라우저가 보낸 요청을 curl로 똑같이 보내 볼게요. 브라우저는 fetch를 보낼 때 화면의 출처인 http://localhost:5173을 Origin 헤더에 적어요. curl에서는 -H로 같은 헤더를 붙였어요. 응답은 200이고 본문에 상품 네 개가 모두 있지만, 헤더에 access-control-allow-origin이 없어요. 브라우저는 이 헤더가 있어야 다른 출처의 화면에 응답을 넘겨요. 이번에는 헤더가 없어서 fetch를 실패로 끝냈어요. curl은 브라우저가 아니라서 검사하지 않고 응답을 모두 보여 줘요.")

# =====================================================================================================================
# Part 2: the big picture
# =====================================================================================================================
P2 = "2. 출처와 CORS 검사"

o = [sec("big")] + H(P2, "CORS 검사는 브라우저만 해요")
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
o.append(label(960, 820, "서버끼리 주고받는 요청이에요", GR, 4, 24, mono=False))
o.append(caption(890, "CORS는 화면 속 코드가 다른 출처의 응답을 함부로 읽지 못하게 하는 브라우저의 규칙이에요", 5, SUB, 28))
W("big", o, "오른쪽이 8강까지 만든 FastAPI이고 포트는 8000번이에요. 왼쪽 위 브라우저는 5173번의 Vite에서 화면을 받았어요. 이 화면의 코드가 8000번에 fetch를 보내면 출처가 달라서 브라우저가 CORS 검사를 해요. 왼쪽 아래는 3000번의 Next 서버예요. Next.js 6강의 서버 컴포넌트는 Next 서버에서 실행되니, 같은 fetch라도 서버끼리 주고받는 요청이라 검사가 없어요. 앞 장의 curl이 막히지 않은 이유도 같아요. 모든 장에서 브라우저는 파랑, FastAPI는 초록, 화면을 보내는 Vite와 Next 서버는 갈색, 요청은 주황으로 표시해요.")

o = [sec("origin")] + H(P2, "프로토콜, 호스트, 포트가 모두 같아야 같은 출처예요")
PARTS_URL = [("http://", "프로토콜", GRAY), ("localhost", "호스트", CLI), (":5173", "포트", SRV), ("/api/products", "경로는 비교 안 함", "#8A92A0")]
x = 300
fs_u = 64
for k, (t_, nm, c) in enumerate(PARTS_URL):
    w_ = tw(t_, fs_u) + 40
    dash_ = "dashed" if k == 3 else "solid"
    o.append(p(f"position:absolute;left:{x:.0f}px;top:216px;width:{w_:.0f}px;height:100px;box-sizing:border-box;border-bottom:8px {dash_} {c};text-align:center;font-family:{MONO};font-size:{fs_u}px;line-height:90px;font-weight:700;color:{c};white-space:nowrap", e(t_), rise(1 + k) if k else ""))
    o.append(p(f"position:absolute;left:{x + w_ / 2 - 160:.0f}px;top:336px;width:320px;text-align:center;font-size:30px;font-weight:900;color:{c}", e(nm), fade(1 + k) if k else ""))
    x += w_ + 6
cols = [("http://localhost:5173 화면에서 요청한 주소", 980), ("같은 출처?", 300), ("다른 부분", 448)]
RW = [("http://localhost:5173/api/products", "같아요", "없어요 (경로만 달라요)"),
      ("http://localhost:8000/products", "달라요", "포트"),
      ("http://127.0.0.1:5173/api/products", "달라요", "호스트"),
      ("https://localhost:5173/api/products", "달라요", "프로토콜")]
clr = {}
for r, row in enumerate(RW):
    clr[(r, 1)] = GR if row[1] == "같아요" else RED
o.append(table(96, 440, 1728, cols, [[e(c) for c in row] for row in RW], 28, 84, colors=clr, mono_cols=(0,), attrs=STAGGER(5, 120)))
o.append(why("한 컴퓨터에서도 포트마다 다른 프로그램이 실행되기 때문에 포트까지 비교해요.", 6))
W("origin", o, "출처는 주소에서 프로토콜, 호스트, 포트까지예요. 경로는 비교하지 않아요. 화면을 http://localhost:5173에서 받았다면 같은 5173번의 /api/products는 같은 출처라 검사하지 않아요. 8000번은 포트가 다르고, https로 시작하는 주소는 프로토콜이 달라서 다른 출처예요. 127.0.0.1은 localhost와 같은 컴퓨터를 가리키지만, 브라우저는 주소에 적힌 문자로 비교하니까 역시 다른 출처예요. 2강에서 주소를 다섯 부분으로 나눴는데, 그중 앞의 세 부분이 출처예요.")

o = [sec("allow")] + H(P2, "브라우저는 허용 헤더를 보고 응답을 넘길지 정해요")
o.append(nbox(96, 236, 360, 610, "브라우저", CLI, ":5173의 화면", None, fs=38, mono=False))
o.append(nbox(1464, 236, 360, 610, "FastAPI", SRV, ":8000", None, fs=40))
o.append(arrow(466, 320, 1454, 320, REQ, 1, 5, 22, wipe=True))
o.append(label(960, 282, "GET /products", REQ, 1, 26))
o.append(label(960, 360, "Origin: http://localhost:5173", HDR, 1, 24))
o.append(arrow(1454, 520, 466, 520, RESP, 2, 5, 22, dash=True, wipe=True))
o.append(label(960, 482, "200 + 상품 네 개", RESP, 2, 26))
o.append(label(960, 558, "(허용 헤더 없음 · 8강 서버)", GRAY, 2, 24))
o.append(p(f"position:absolute;left:486px;top:592px;font-size:26px;font-weight:900;color:{RED};white-space:nowrap", "✕ fetch가 TypeError: Failed to fetch로 실패해요", fade(3)))
o.append(arrow(1454, 728, 466, 728, RESP, 4, 5, 22, dash=True, wipe=True))
o.append(label(960, 690, "200 + 상품 네 개", RESP, 4, 26))
o.append(label(960, 768, "access-control-allow-origin: http://localhost:5173", HDR, 4, 24))
o.append(p(f"position:absolute;left:486px;top:796px;font-size:26px;font-weight:900;color:{GR};white-space:nowrap", "✓ 코드가 res.json()으로 읽어요", fade(5)))
o.append(caption(880, "해결 방법은 두 가지예요. 같은 출처로 요청하거나(3파트), 서버가 허용 헤더를 붙여요(4파트)", 6, INK, 30))
W("allow", o, "브라우저는 다른 출처로 요청을 보낼 때 Origin 헤더에 화면의 출처를 적어요. 응답이 오면 access-control-allow-origin 헤더를 찾아요. 이 강의에서는 이 헤더를 허용 헤더라고 부를게요. 8강 서버의 응답에는 허용 헤더가 없어서, 상품이 왔는데도 fetch가 실패하고 catch가 실행됐어요. 서버가 허용 헤더에 우리 화면의 출처를 적어 보내면 코드가 res.json()으로 상품을 읽어요. 해결 방법은 두 가지예요. 3파트에서는 같은 출처로 요청하도록 Vite를 설정하고, 4파트에서는 서버가 허용 헤더를 붙이도록 해요.")

# =====================================================================================================================
# Part 3: Vite proxy
# =====================================================================================================================
P3 = "3. 방법 1: Vite proxy"

o = [sec("proxy_big")] + H(P3, "브라우저는 5173번에만 요청하고, Vite가 8000번에 전달해요")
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
cols = [("", 200), ("화면 코드의 fetch", 420), ("Vite가 전달하는 주소", 1108)]
RW = [("React 13강", '"/api/products.json"', "http://localhost:8000/api/products.json  (파이썬 http.server)"),
      ("이번 강의", '"/api/products"', "http://localhost:8000/products  (FastAPI, /api를 빼고)")]
o.append(table(96, 580, 1728, cols, [[e(c) for c in r] for r in RW], 28, 88, colors={(1, 0): MID, (1, 2): SRV}, mono_cols=(1, 2), attrs=fade(4)))
o.append(caption(850, "React 13강의 proxy 설정에, 전달할 때 경로를 바꾸는 한 줄을 추가해요", 5, SUB, 28))
W("proxy_big", o, "첫 번째 방법은 React 13강에서 쓴 Vite proxy예요. 화면 코드는 화면을 받은 5173번에만 요청해요. 같은 출처라서 브라우저가 검사하지 않아요. 5173번에서 실행 중인 Vite 개발 서버가 /api로 시작하는 요청을 받아 8000번에 전달해요. 이 구간은 서버끼리 주고받아서 역시 검사가 없어요. React 13강의 파이썬 서버에는 api 폴더가 있어서 /api/products.json을 그대로 전달해도 맞았어요. FastAPI의 주소는 /products라서, 전달할 때 앞의 /api를 빼야 해요. 서버 코드는 바꾸지 않아요.")

o = [sec("proxy_code")] + H(P3, "vite.config.ts에서 /api를 빼고 전달하도록 설정해요")
vc = res_file("my-shop/vite.config.ts")
ed = Ed(96, 196, 1000, vc, "vite.config.ts", 25, path="my-shop", lang="TS")
o.append(ed.html())
i_t = ed.find("target:")
i_r = ed.find("rewrite:")
o.append(ed.tint(1, ed.find('"/api": {'), 4, MID, 0.22))
o.append(tag(ed.end(i_t) + 24, ed.cy(i_t), "요청을 전달할 서버", lt(SRV), 2, 24))
o.append(ed.under(3, i_r, 'path.replace("/api", "")', REQ))
o.append(tag(ed.left, ed.top + ed.h + 30, "path.replace(\"/api\", \"\"): /api/products → /products", REQ, 3, 26, lead=False))
o.append(small_label(1150, 200, "React 13강의 한 줄", GRAY, 1, 24))
o.append(code_chip(1150, 240, '"/api": "http://localhost:8000",', GRAY, fade(1), 22))
vlog = do_logs("proxy", "vite")
vt = T(1150, 360, 674, [("out", l) for l in vlog], 21, "터미널 · npm run dev", fade(4), min_fs=21)
o.append(vt.html())
o.append(small_label(1150, 360 + vt.h + 14, "저장하면 Vite가 자동으로 다시 시작해요", MID, 4, 24))
o.append(why("FastAPI의 주소에는 /api가 없어서, 전달하기 전에 빼야 경로가 맞아요.", 5))
W("proxy_code", o, "React 13강의 vite.config.ts에는 \"/api\": \"http://localhost:8000\" 한 줄이 있었어요. 전달할 서버의 주소만 적는 짧은 형식이에요. 전달하면서 경로도 바꾸려면 이 값을 중괄호 객체로 써요. target에는 전달할 서버를, rewrite에는 전달하기 전에 경로를 바꾸는 함수를 적어요. path로 /api/products가 들어오면 replace가 /api를 빈 문자열로 바꿔서 /products가 돼요. 공식 문서는 정규식 /^\\/api/를 쓰지만, 처음 나온 /api 하나만 바꾸면 되니 replace에 문자열을 넣어도 돼요. 저장하면 npm run dev 터미널에 vite.config.ts changed, restarting server가 나오고 Vite가 자동으로 다시 시작해요.")

o = [sec("proxy_curl")] + H(P3, "5173번에 보낸 요청에 FastAPI가 응답해요")
o.append(small_label(96, 200, "ProductList.tsx의 fetch 주소도 바꿔요", MID, None, 24))
o.append(code_chip(700, 190, 'const res = await fetch("/api/products");', MID, "", 24))
tc = cterm(96, 270, 1728, "proxy", 0, 28, "터미널 · curl", tid="pxterm", min_fs=28)
o.append(tc.html())
o.append(tc.under(1, 0, "localhost:5173/api/products", CLI))
st = sterm(96, tc.top + tc.h + 96, 1728, api_lines("proxy", 0), 28, attrs=fade(2))
o.append(st.html())
o.append(arrow(1600, tc.top + tc.h + 6, 1600, st.top - 6, REQ, 2, 5, 16))
o.append(small_label(1626, tc.top + tc.h + 32, "Vite가 전달", MID, 2, 24))
o.append(st.box(3, 0, "GET /products", REQ))
o.append(tag(st.xs(0, st.lines[0][1]) + 30, st.y(0), "/api가 빠진 경로", lt(REQ), 3, 26))
o.append(caption(st.top + st.h + 36, "브라우저는 같은 출처인 5173번에만 요청해서, 서버 코드를 고치지 않아도 돼요", 4))
W("proxy_curl", o, "ProductList.tsx의 fetch 주소를 /api/products로 바꾸고, 브라우저가 보낼 요청을 curl로 보내요. 5173번에 /api/products를 요청했는데 FastAPI의 상품 네 개가 와요. FastAPI 로그에는 GET /products 200이 남아요. Vite가 rewrite에 적은 대로 /api를 빼고 전달했어요. 브라우저를 새로고침하면 상품 카드 네 장이 나와요. 데이터베이스의 상품에는 category가 없어서 문구나 소품 버튼을 누르면 0개로 나오니, 전체를 선택한 채로 봐요. 응답 JSON은 한 줄이지만 길어서 터미널 창 끝에서 줄이 바뀌었어요.")

# =====================================================================================================================
# Part 4: CORSMiddleware
# =====================================================================================================================
P4 = "4. 방법 2: CORSMiddleware"

o = [sec("cors_code")] + H(P4, "main.py에 여덟 줄을 추가해서 허용 헤더를 붙여요")
L137 = RES["main"]["s137"].rstrip("\n").split("\n")
pick = [0, 1, 2, 3, 4, None] + list(range(11, 19))
lines_ = [L137[k] if k is not None else "⋯" for k in pick]
nums_ = [k + 1 if k is not None else None for k in pick]
ed = Ed(96, 196, 1180, lines_, "main.py", 23, path="shop-api", lang="PY", nums=nums_)
o.append(ed.html())
o.append(ed.tint(1, 2, 1, SRV, 0.22))
i_m = lines_.index("app.add_middleware(")
o.append(ed.tint(1, i_m, 6, SRV, 0.22))
TAGS = [("allow_origins", "요청을 허용할 화면의 출처", HDR), ("allow_methods", "모든 메서드 허용", REQ), ("allow_headers", "모든 헤더 허용 (Content-Type 포함)", HDR)]
for k, (kw, txt, c) in enumerate(TAGS):
    i = next(j for j, l in enumerate(lines_) if kw in l)
    o.append(ed.under(2 + k, i, kw, c))
    o.append(tag(1300, ed.cy(i), txt, c, 2 + k, 24, lead=False))
rl = do_logs("cors", "api")
rows_ = [logrow(l) for l in rl if "WatchFiles" in l or "startup complete" in l]
rt = T(96, 196 + ed.h + 26, 1728, rows_, 22, "서버 터미널 · uv run fastapi dev", fade(5))
o.append(rt.html())
o.append(why("미들웨어는 모든 요청과 응답에 적용돼서, 경로 함수마다 헤더를 적지 않아도 돼요.", 6))
W("cors_code", o, "두 번째 방법은 서버가 허용 헤더를 붙이는 거예요. 3번 줄에서 CORSMiddleware를 불러오고, app = FastAPI() 바로 아래에서 app.add_middleware로 추가해요. 미들웨어는 모든 요청이 경로 함수에 도착하기 전과 응답이 나가기 전에 실행되는 코드예요. 그래서 경로 함수를 고치지 않아도 모든 경로에 적용돼요. allow_origins에는 허용할 화면의 출처를 적어요. 지금은 React 화면인 http://localhost:5173 하나예요. allow_methods와 allow_headers의 별표는 모든 메서드와 헤더를 허용한다는 뜻이고, JSON을 보낼 때 붙이는 Content-Type도 여기에 들어가요. 저장하면 fastapi dev가 서버를 자동으로 다시 시작해요. 6번부터 11번 줄은 8강과 같아서 생략했어요. 이 파일이 9강의 끝 코드예요.")

o = [sec("cors_curl")] + H(P4, "allow_origins에 적은 출처에만 허용 헤더가 붙어요")


def hdrs(rows):
    """Command, status line and headers (without date and server); the body is the same four products (notes say so)."""
    out = []
    for kind, t in no_date(rows):
        if kind in ("cmd", "ok", "err", "hdr"):
            out.append((kind, t))
    return out


t1 = cterm(96, 196, 1728, "cors", 0, 26, "터미널 · curl · 출처 5173", keep=hdrs)
o.append(t1.html())
o.append(t1.box(1, t1.find("access-control-allow-origin"), t1.lines[t1.find("access-control-allow-origin")][1], HDR))
o.append(tag(t1.xs(t1.find("access-control-allow-origin"), t1.lines[t1.find("access-control-allow-origin")][1]) + 30, t1.y(t1.find("access-control-allow-origin")), "허용 헤더", lt(HDR), 1, 26))
t2 = cterm(96, t1.top + t1.h + 30, 1728, "cors", 1, 26, "터미널 · curl · 출처 3000", fade(2), keep=lambda r: hdrs(r) + [("out", "")])
o.append(t2.html())
o.append(t2.under(2, 0, "http://localhost:3000", RED))
iv = t2.find("vary") + 1   # the empty line where the header would be
o.append(outline(3, t2.x + 14, t2.ly(iv) + 2, 760, t2.fs * t2.lh, lt(RED), 3, 8, dash=True))
o.append(tag(t2.x + 800, t2.y(iv), "허용 헤더가 없어요", lt(RED), 3, 26))
o.append(caption(t2.top + t2.h + 30, "목록에 없는 출처의 화면에서 요청하면 1파트처럼 브라우저가 막아요", 4))
W("cors_curl", o, "서버가 다시 시작된 뒤 같은 curl을 보내요. 출처가 http://localhost:5173이면 응답에 access-control-allow-origin: http://localhost:5173이 붙고, 브라우저는 응답을 화면 코드에 넘겨요. 출처를 3000번으로 바꿔도 상태 코드는 200이고 본문도 똑같이 와요. 하지만 허용 헤더가 없으니 3000번 화면에서 요청했다면 1파트처럼 막혀요. vary: Origin은 Origin 값에 따라 응답이 달라진다고 캐시에 알리는 헤더예요. 두 응답의 본문은 같은 상품 네 개라서 생략했고, date와 server 헤더도 뺐어요.")

o = [sec("preflight")] + H(P4, "JSON POST를 보내기 전에 OPTIONS 요청이 먼저 가요")
# a sequence diagram on the left
LX, RX = 180, 600
o.append(p(f"position:absolute;left:{LX - 90}px;top:200px;width:180px;text-align:center;font-size:28px;font-weight:900;color:{CLI}", "브라우저"))
o.append(p(f"position:absolute;left:{RX - 90}px;top:200px;width:180px;text-align:center;font-size:28px;font-weight:900;color:{SRV}", "FastAPI"))
o.append(f'<div style="position:absolute;left:{LX - 2}px;top:250px;width:4px;height:640px;background:{CLI};opacity:.35"></div>')
o.append(f'<div style="position:absolute;left:{RX - 2}px;top:250px;width:4px;height:640px;background:{SRV};opacity:.35"></div>')
SEQ = [(310, "OPTIONS /orders", REQ, False, "① 출처, 메서드, 헤더를 확인해요"), (450, "200 + 허용 헤더 3개", RESP, True, "② 서버가 허용해요"),
       (630, "POST /orders", REQ, False, "③ 허용된 뒤에 주문을 보내요"), (770, "201 + 허용 헤더", RESP, True, "④ 코드가 응답을 읽어요")]
for k, (yy, txt, c, back, cap) in enumerate(SEQ):
    o.append(arrow(RX - 10, yy, LX + 10, yy, c, k + 1, 4, 18, dash=True, wipe=True) if back else arrow(LX + 10, yy, RX - 10, yy, c, k + 1, 4, 18, wipe=True))
    o.append(label((LX + RX) / 2, yy - 30, txt, c, k + 1, 22))
    o.append(p(f"position:absolute;left:{LX + 10}px;top:{yy + 14}px;width:{RX - LX - 20}px;text-align:center;font-size:21px;color:{SUB}", e(cap), fade(k + 1)))
tp = cterm(700, 196, 1124, "cors", 3, 22, "터미널 · curl · 브라우저가 먼저 보내는 요청", keep=no_date, min_fs=20)
o.append(tp.html())
for k, nm in enumerate(("access-control-allow-origin", "access-control-allow-methods", "access-control-allow-headers")):
    i = tp.find(nm)
    o.append(tp.mark(2, i, tp.lines[i][1], HDR, 0, 0.30))
sl = api_lines("cors", 3) + api_lines("cors", 5)
st = sterm(700, tp.top + tp.h + 26, 1124, sl, 22, attrs=fade(3))
o.append(st.html())
o.append(why("JSON 본문은 HTML 폼으로 보낼 수 없던 형식이라, 서버가 허용하는지 먼저 확인해요.", 5))
W("preflight", o, "Content-Type: application/json을 붙인 POST를 다른 출처로 보내면, 브라우저가 OPTIONS 요청을 먼저 보내요. 이 요청을 사전 요청, 영어로 preflight라고 해요. 오른쪽은 같은 요청을 curl로 보낸 결과예요. 보내려는 메서드는 Access-Control-Request-Method에, 헤더는 Access-Control-Request-Headers에 적어요. CORSMiddleware는 200과 허용 헤더 세 개로 응답해요. 별표로 적은 allow_methods는 Starlette 1.11이 아는 메서드 전체로 바뀌어서 QUERY까지 나와요. max-age 600은 이 결과를 600초 동안 다시 확인하지 않아도 된다는 뜻이에요. 허용된 뒤에 POST가 가고 201이 와요. 서버 로그에도 OPTIONS와 POST가 차례로 남아요. 목록에 없는 3000번으로 보내면 400 Bad Request와 Disallowed CORS origin이 와요. Vite proxy를 쓸 때는 같은 출처라서 OPTIONS가 가지 않아요.")

# =====================================================================================================================
# Part 5: the two paths side by side
# =====================================================================================================================
P5 = "5. 두 방법 비교"

o = [sec("compare")] + H(P5, "개발할 때는 proxy, 화면과 API 주소가 다른 배포에서는 CORS")
cols = [("", 410), ("Vite proxy", 600), ("CORSMiddleware", 718)]
RW = [("고치는 파일", "my-shop/vite.config.ts (화면 쪽)", "shop-api/main.py (서버 쪽)"),
      ("fetch 주소", '"/api/products" · 같은 출처', '"http://localhost:8000/products" · 다른 출처'),
      ("브라우저 검사", "없어요", "있어요. 허용 헤더가 있어야 통과해요"),
      ("JSON POST 앞의 OPTIONS", "없어요", "있어요"),
      ("npm run build 뒤에는", "proxy가 없어요 (개발 서버 설정이라서)", "그대로 동작해요 (서버가 붙이는 헤더라서)")]
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in RW], 27, 92, colors={(0, 1): MID, (0, 2): SRV}, attrs=STAGGER(1, 110)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{200 + 60 + 5 * 92 + 40}px;width:1728px;height:120px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {RED};display:flex;flex-direction:row;align-items:center;gap:30px;padding:0 36px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{RED};white-space:nowrap", e('allow_origins=["*"]'))
         + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", "어느 사이트의 화면 코드든 우리 API의 응답을 읽을 수 있게 돼요. 허용할 출처를 하나씩 적으세요.") + '</div>')
o.append(caption(912, "끝 코드에는 둘 다 있어요. 화면은 proxy로 요청하고, 서버는 5173번만 허용해요", 3, SUB, 28))
W("compare", o, "proxy는 화면 쪽 설정이라 서버를 고치지 않아요. 브라우저가 보기에 같은 출처라서 CORS 검사도 OPTIONS도 없어요. 대신 npm run dev로 실행한 Vite 개발 서버에서만 동작해요. npm run build로 만든 파일을 배포하면 proxy가 없으니, 화면과 API의 주소가 다르면 서버가 허용 헤더를 붙여야 해요. 배포하는 방법은 이 과목에서 다루지 않아요. allow_origins에 별표를 적으면 어느 사이트의 화면 코드든 우리 API의 응답을 읽을 수 있으니 허용할 출처를 하나씩 적으세요. 끝 코드에서는 화면이 proxy로 요청하고, 서버도 5173번을 허용해요. 그래서 화면에서 8000번으로 바로 요청해도 동작해요.")
