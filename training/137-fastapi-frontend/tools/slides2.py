# Slides of deck 137, part 6 to the end, then the order, the toc and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 6: the order button
# =====================================================================================================================
P6 = "6. 주문 보내기"
MC = res_file("my-shop/src/components/ProductCard.tsx")

o = [sec("order_code")] + H(P6, "주문 버튼은 2강의 fetch POST를 그대로 보내요")
k0 = MC.index("  async function handleOrder() {")
k1 = k0 + MC[k0:].index("  }")
seg = MC[k0:k1 + 1]
ed = Ed(96, 196, 1100, seg, "ProductCard.tsx", 21, start=k0 + 1, path="my-shop/src/components")
o.append(ed.html())
i_fetch = ed.find("await fetch(")
o.append(ed.lsp(1, i_fetch, 5, REQ))
o.append(tag(1240, ed.cy(i_fetch + 2), "2강의 fetch와 같은 칸: method, headers, body", REQ, 1, 24, lead=False, w=580))
i_ok = ed.find("if (!res.ok)")
o.append(ed.lsp(2, i_ok, 4, RED))
o.append(tag(1240, ed.cy(i_ok + 1), "400이면 서버가 보낸 detail을 빨간 칸에", RED, 2, 24, lead=False, w=580))
i_msg = ed.find("setMessage(`")
o.append(ed.lsp(3, i_msg, 2, GR))
o.append(tag(1240, ed.cy(i_msg), "201이면 몇 번 주문인지 보여 주고 머리말 잔 수 +1", GR, 3, 24, lead=False, w=580))
i_c = ed.find("} catch (err) {")
o.append(ed.lsp(4, i_c, 3, GRAY))
o.append(tag(1240, ed.cy(i_c + 1), "답을 JSON으로 읽지 못했을 때", GRAY, 4, 24, lead=False, w=580))
o.append(lspot_off(5))
o.append(why("if 안의 return은 함수를 거기서 끝내서, 아래 성공 줄(setMessage)로 내려가지 않아요.", 5))
W("order_code", o, "이제 주문을 보내요. React 14강의 ProductCard에 있던 담기 버튼을 주문 버튼으로 바꾸고, 누르면 handleOrder가 돌아요. fetch의 두 번째 칸은 2강에서 node로 보낸 것과 같아요. method는 POST, headers에 Content-Type, body에는 JSON.stringify로 만든 글자를 넣어요. 주소는 /api/orders라서 3파트의 proxy를 타고 FastAPI의 /orders로 가요. 답은 성공이든 실패든 JSON이라 먼저 res.json()으로 읽어요. res.ok가 false면, 품절 같은 400이면 서버가 보낸 detail 글자를 error state에 넣고 return으로 함수를 끝내요. 성공이면 몇 번 주문인지 message에 넣고, 위에서 받은 onAdd로 머리말의 잔 수를 하나 올려요. FastAPI가 꺼져 있으면 Vite가 본문이 빈 502를 돌려줘서, res.json()이 실패하고 catch로 가요. React 14강의 try, catch 모양 그대로예요. ProductCard가 props로 받던 id를 productId로 보내요. ProductList는 fetch 주소 말고는 고칠 곳이 없어요. 코드는 저장할 때 Prettier가 정리한 모양이고, npx tsc --noEmit과 npm run build를 실제로 돌려 통과한 끝 코드예요.")

o = [sec("order_ok")] + H(P6, "스프링노트의 주문을 누르면 201과 주문 번호가 와요")
pg = Page(cards(PRODUCTS4, msgs={"스프링노트": "1번 주문을 받았어요"}), count=1)
bw = Browser(96, 196, 640, pg, h_css=570, y0=120)
o.append(bw.html())
o.append(drawn(96, 196 + bw.h + 8, "브라우저 화면 · 재구성 그림"))
bx, by, bww, bh = bw.rect("btn0", 0)
o.append(cursor(1, bx + bww / 2, by + bh / 2))
mx, my, mw, mh = bw.rect("msg0", 4)
o.append(box(2, mx, my, sw("1번 주문을 받았어요", 16) * bw.s * 0.92 + 12, mh, GR, 4, 8))
cx, cy_, cw_, ch_ = bw.rect("cart", 2)
o.append(box(2, cx, cy_, cw_, ch_, GR, 4, 12))
o.append(cursor_off(3))
tc = cterm(780, 196, 1044, "order", 0, 26, "터미널 · 고객 · 버튼과 같은 요청", fade(3), keep=lambda r: short(no_date(r)), min_fs=26)
tc.stretch(tc.h + 60)
o.append(tc.html())
o.append(tc.box(4, tc.find("201 Created"), "201 Created", RESP))
o.append(tc.mark(4, len(tc.lines) - 1, '"id":1', GR, 0, 0.35))
st = sterm(780, tc.top + tc.h + 26, 1044, api_lines("order", 0), 26, attrs=fade(5), min_fs=20)
st.stretch(st.h + 20)
o.append(st.html())
o.append(caption(st.top + st.h + 30, "화면의 한 번 누름이 서버 터미널의 POST 한 줄이에요", 6, SUB, 26, x=780, w=1044))
W("order_ok", o, "스프링노트 카드의 주문을 누르면 카드 아래에 1번 주문을 받았어요가 뜨고, 머리말의 장바구니가 1개가 돼요. 오른쪽은 버튼이 보내는 것과 같은 요청을 curl로 5173번에 보낸 결과예요. proxy를 거쳐 FastAPI에 닿고, 201 Created와 새 주문이 와요. 화면의 1번은 이 응답의 id예요. FastAPI 터미널에는 POST /orders 201이 찍혀요. 데이터베이스의 orders 표에도 한 줄이 생겼어요. 응답 헤더는 상태 줄만 남기고 줄였어요." + DRAWN + CURLN + VITEN)

o = [sec("order_400")] + H(P6, "서버가 거절하면, detail 글자를 그대로 빨간 칸에 보여 줘요")
tc = cterm(96, 196, 1728, "order", 1, 26, "터미널 · 고객 · 볼펜(2번) 주문", keep=lambda r: short(no_date(r)))
tc.stretch(tc.h + 50)
o.append(tc.html())
o.append(tc.box(1, tc.find("400 Bad Request"), "400 Bad Request", RED))
ib = len(tc.lines) - 1
o.append(tc.mark(1, ib, '"detail"', BODY, 0, 0.38))
dx, dy, dw, dh = tc.word(ib, '"detail"')
chip_y = tc.top + tc.h + 160
o.append(small_label(96, chip_y - 46, "ProductCard.tsx", GRAY, 2, 24))
o.append(code_chip(96, chip_y, "setError(data.detail);", RED, fade(2), 40))
o.append(link(2, dx + dw / 2, dy + dh, 96 + 21 + tw("setError(data.", 40) + tw("detail", 40) / 2, chip_y, BODY, 4))
o.append(arrow(700, chip_y + 38, 1000, chip_y + 38, RED, 3, 5, 18))
o.append(f'<div{rise(3)} style="position:absolute;left:1030px;top:{chip_y - 6}px;width:700px;box-sizing:border-box;padding:18px 24px;border-radius:16px;background:{R50};font-family:{PSANS};font-size:38px;line-height:1.4;font-weight:700;color:{R700}">볼펜 상품은 품절이에요</div>')
o.append(drawn(1030, chip_y + 98, "카드 아래 빨간 칸 · 재구성 그림"))
o.append(caption(chip_y + 180, "화면에서 볼펜은 품절이라 버튼이 없어요. 화면이 옛 값일 때 이 길로 와요 (9파트)", 4, SUB, 26))
W("order_400", o, "주문을 받지 않을 때 FastAPI는 400과 이유를 보내요. 6강에서 HTTPException의 detail에 적은 글자예요. 볼펜을 주문하면 볼펜 상품은 품절이에요가 와요. 우리 코드는 이 detail을 그대로 error state에 넣어서 카드 아래 빨간 칸에 보여 줘요. 화면에 띄울 말을 서버 한 곳에서 정하는 거예요. React 14강에서는 catch에서 고정 글자를 넣었지만, 오늘은 서버가 이유를 알려 주니 그 글자를 써요. 지금 화면에서 볼펜은 품절 표시가 떠서 주문 버튼이 없어요. 그래도 화면을 연 뒤에 품절이 되면 버튼이 남아 있어서 이 길로 와요. 그 장면은 9파트에서 봐요." + CURLN + DRAWN)

o = [sec("order_cmp")] + H(P6, "React 14강의 상품 받기와 오늘의 주문 보내기는 같은 틀이에요")
cols = [("", 300), ("React 14강 · 상품 받기", 690), ("오늘 · 주문 보내기", 738)]
RW = [("요청", "GET /api/products.json", "POST /api/orders + JSON 본문"),
      ("성공하면", "setProducts(data)", "setMessage(`${data.id}번 …`)"),
      ("서버가 거절하면", "throw → catch에서 정한 글자", "setError(data.detail) · 서버가 정한 글자"),
      ("서버에 못 닿으면", "catch → 상품을 불러오지 못했어요", "catch → 주문을 보내지 못했어요"),
      ("다시 하려면", "다시 시도 버튼 (tryCount)", "주문 버튼을 다시 눌러요")]
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in RW], 27, 104, colors={(2, 2): RED, (1, 2): GR}, attrs=STAGGER(1, 110)))
o.append(caption(200 + 60 + 5 * 104 + 50, "다른 점은 둘이에요. 보내는 본문이 있고, 실패 글자를 서버가 정해요", 2, SUB, 28))
W("order_cmp", o, "React 14강에서 상품을 받을 때와 오늘 주문을 보낼 때를 나란히 놓았어요. 둘 다 async 함수 안에서 try로 fetch를 감싸고, res.ok를 보고 나누고, 닿지 못하면 catch로 가요. 다른 점은 두 가지예요. 주문은 POST라서 본문이 있어요. 그리고 실패했을 때 보여 줄 글자를 서버가 detail로 정해 줘요. 상품 받기는 처음 그릴 때 저절로 가는 요청이고, 주문은 버튼을 누를 때 가는 요청이라 useEffect가 아니라 onClick에 붙였어요.")

# =====================================================================================================================
# Part 7: Next.js
# =====================================================================================================================
P7 = "7. Next.js 서버 컴포넌트"

o = [sec("next_code")] + H(P7, "Next.js 6강의 getProducts는 주소 한 줄만 바꿔요")
nm = res_file("next-shop/data/products.ts")
ed = Ed(96, 196, 1100, nm, "products.ts", 28, path="next-shop/data", lang="TS")
o.append(ed.html())
i_u = ed.find("await fetch(")
o.append(ed.tint(1, i_u, 1, REQ, 0.25))
o.append(ed.under(1, i_u, '"http://localhost:8000/products"', REQ))
o.append(small_label(1250, 200, "Next.js 6강", GRAY, 1, 24))
o.append(code_chip(1250, 240, '"http://localhost:8000/api/products.json"', GRAY, fade(1), 20))
o.append(nbox(1250, 400, 574, 120, "Next 서버", MID, ":3000에서 getProducts 실행", 2, fs=32, mono=False))
o.append(arrow(1537, 530, 1537, 640, REQ, 2, 5, 18))
o.append(nbox(1250, 650, 574, 120, "FastAPI", SRV, ":8000 /products", 2, fs=32))
o.append(small_label(1560, 568, "서버끼리 · 검사 없음", GR, 3, 22))
o.append(why("서버 컴포넌트는 Next 서버에서 돌아서, CORS가 없고 주소는 http://부터 끝까지 적어요(Next.js 6강).", 4))
W("next_code", o, "Next.js 6강의 next-shop도 붙여요. 6강 끝에서 상품은 data/products.ts의 getProducts가 파이썬 서버의 /api/products.json을 fetch해서 받았어요. 상품 page와 상세 page가 이 함수를 같이 써요. FastAPI의 주소는 /products라서 fetch 주소 한 줄만 http://localhost:8000/products로 바꿔요. 상품의 모양, 그러니까 id, name, price, soldOut이 2강부터 같아서 Product 타입도 page도 그대로예요. getProducts는 서버 컴포넌트에서 불려서 Next 서버에서 실행돼요. 서버가 서버에 묻는 일이라 CORS가 없고, proxy도 필요 없어요. 다만 서버에는 지금 주소가 없어서 http://부터 끝까지 적어요. Next.js 6강에서 본 Failed to parse URL을 떠올려요. 코드는 npx tsc --noEmit을 실제로 돌려 통과한 끝 코드예요.")

o = [sec("next_curl")] + H(P7, "CORS를 달기 전인 8강 서버도 Next 서버에는 답해요")
t1 = cterm(96, 196, 1728, "next", 0, 30, "터미널 · 고객")
t1.stretch(t1.h + 20)
o.append(t1.html())
o.append(t1.mark(1, 1, "가위", GR))
o.append(t1.mark(1, 2, "가위", GR))
o.append(tag(t1.xs(1, "가위") + 40, (t1.y(1) + t1.y(2)) / 2, "HTML 안에 상품 이름이 있어요", lt(GR), 1, 24))
t2 = sterm(96, t1.top + t1.h + 28, 1728, logs("next", 0, "next"), 28, "터미널 · next-shop · npm run dev", fade(2))
t2.stretch(t2.h + 16)
o.append(t2.html())
t3 = sterm(96, t2.top + t2.h + 28, 1728, api_lines("next", 0), 28, attrs=fade(3))
t3.stretch(t3.h + 16)
o.append(t3.html())
o.append(t3.box(4, 0, '"GET /products HTTP/1.1" 200', GR))
o.append(tag(t3.xs(0, t3.lines[0][1]) + 30, t3.y(0), "Origin 없는 요청", lt(SRV), 4, 24))
o.append(caption(t3.top + t3.h + 30, "같은 8000번인데, 브라우저가 아니라서 허락 표시가 없어도 받아요", 5, SUB, 28))
W("next_curl", o, "next-shop를 npm run dev로 켜고 3000번의 /products를 curl로 불러요. 받은 HTML에서 가위를 찾으면 두 번 나와요. 하나는 화면에 그린 글자이고, 하나는 브라우저가 이어받을 데이터 안에 있어요. Next.js 6강에서 소스 보기로 본 것과 같아요. Next 터미널에는 GET /products 200이, FastAPI 터미널에는 GET /products 200이 찍혀요. 이 장은 일부러 CORSMiddleware를 달기 전, 8강의 서버로 찍었어요. 허락 표시가 없어도 Next 서버는 받아요. Next 서버의 fetch는 Origin 헤더를 붙이지 않고, 받은 답을 검사하지도 않아요. 스프링노트로 찾아도 두 번 나와요." + CURLN + NEXTN)

o = [sec("next_table")] + H(P7, "어디서 fetch하느냐가 CORS를 정해요")
cols = [("", 360), ("서버 컴포넌트 (Next 서버)", 660), ("브라우저 코드 (Vite 앱, 'use client')", 708)]
RW = [("실행되는 곳", "Next 서버 (3000)", "브라우저 (화면의 출처)"),
      ("FastAPI에 바로 물으면", "검사 없음", "CORS 검사, 허락 표시가 있어야 받아요"),
      ("fetch 주소", '"http://localhost:8000/products" 끝까지', '"/api/products" (proxy) 또는 허락 받은 주소'),
      ("잘 맞는 일", "처음 그릴 상품 목록", "누를 때 보내는 주문, 검색칸"),
      ("우리 앱에서", "app/product/page.tsx의 getProducts", "ProductCard의 주문 버튼, KioskBoard")]
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in RW], 26, 100, colors={(1, 1): GR, (1, 2): RED}, attrs=STAGGER(1, 110)))
o.append(caption(200 + 60 + 5 * 100 + 50, "같은 fetch라도 브라우저에서 돌 때만 CORS를 생각해요", 2, SUB, 28))
W("next_table", o, "Next.js 5강의 서버 컴포넌트와 클라이언트 컴포넌트를 CORS 쪽에서 다시 봐요. 서버 컴포넌트의 fetch는 Next 서버에서 돌아서 검사가 없고, 주소를 끝까지 적어요. 'use client' 컴포넌트와 Vite 앱의 코드는 브라우저에서 돌아서, 다른 출처에 물으면 CORS 검사를 받아요. 그래서 처음 그릴 상품 목록은 서버 컴포넌트로 받고, 누를 때 보내는 주문 같은 일은 브라우저 코드에서 proxy나 허락 받은 주소로 보내요. Next.js 6강의 KioskBoard처럼 Next 안에서 /api/products Route Handler를 거쳐 받는 길도 있어요. 이 Route Handler가 proxy와 같은 다리 노릇을 하는데, 오늘은 이름만 알아 둬요.")

# =====================================================================================================================
# Part 8: errors
# =====================================================================================================================
P8 = "8. 자주 나는 오류"

o = [sec("e_rewrite")] + H(P8, "proxy에서 /api를 떼지 않으면 FastAPI가 404를 줘요")
o.append(small_label(96, 200, "React 13강 모양 그대로 둔 vite.config.ts", GRAY, None, 24))
o.append(code_chip(700, 190, '"/api": "http://localhost:8000",', RED, "", 24))
tc = cterm(96, 270, 1728, "e_rewrite", 0, 26, "터미널 · 고객", keep=no_date)
o.append(tc.html())
o.append(tc.box(1, 1, "404 Not Found", RED))
o.append(tc.mark(1, len(tc.lines) - 1, '{"detail":"Not Found"}', RED, 0, 0.3))
st = sterm(96, tc.top + tc.h + 28, 1728, api_lines("e_rewrite", 0), 26, attrs=fade(2))
o.append(st.html())
o.append(st.box(2, 0, "GET /api/products", RED))
o.append(tag(st.xs(0, st.lines[0][1]) + 30, st.y(0), "/api가 붙은 채로 왔어요", lt(RED), 2, 24))
o.append(small_label(96, st.top + st.h + 40, "고치기", GR, 3, 26))
o.append(code_chip(240, st.top + st.h + 30, 'rewrite: (path) => path.replace("/api", ""),', GR, fade(3), 24))
W("e_rewrite", o, "React 13강의 vite.config.ts를 그대로 두고 fetch만 /api/products로 바꾸면 404가 와요. 본문의 detail이 Not Found예요. 이 404는 Vite가 아니라 FastAPI가 보냈어요. FastAPI 터미널에 GET /api/products 404가 찍혀 있어요. Vite는 경로를 그대로 넘겼고, FastAPI에는 /api/products라는 경로가 없어요. 3파트의 rewrite를 넣으면 /products로 넘어가요. React 13강의 파이썬 서버는 api 폴더가 있어서 /api가 붙어도 맞았던 거예요. date와 server 줄은 줄였어요." + CURLN + VITEN)

o = [sec("e_origin")] + H(P8, "출처 글자가 하나라도 다르면 허락 표시가 안 붙어요")
o.append(small_label(96, 200, "끝에 / 를 붙인 allow_origins", RED, None, 24))
o.append(code_chip(560, 190, 'allow_origins=["http://localhost:5173/"],', RED, "", 24, lang="PY"))
sl_x = 560 + 21 + tw('allow_origins=["http://localhost:5173', 24)
o.append(box(1, sl_x - 1, 200, tw("/", 24) + 2, 36, RED, 3, 5))
t1 = cterm(96, 270, 1728, "e_slash", 0, 24, "터미널 · 고객 · 끝 슬래시 서버", keep=lambda r: hdrs(r) + [("out", "")])
o.append(t1.html())
iv = t1.find("vary") + 1   # the empty line where the header would be
o.append(outline(1, t1.x + 14, t1.ly(iv) + 2, 600, t1.fs * t1.lh, lt(RED), 3, 8, dash=True))
o.append(tag(t1.x + 640, t1.y(iv), "허락 표시 없음", lt(RED), 1, 24))
t2 = cterm(96, t1.top + t1.h + 60, 1728, "cors", 6, 24, "터미널 · 고객 · 끝 코드 서버, 출처 127.0.0.1:5173", fade(2), keep=lambda r: hdrs(r) + [("out", "")])
o.append(small_label(96, t1.top + t1.h + 16, "주소창에 127.0.0.1:5173으로 열었을 때", RED, 2, 24))
o.append(t2.html())
o.append(t2.under(2, 0, "http://127.0.0.1:5173", RED))
iv = t2.find("vary") + 1
o.append(outline(3, t2.x + 14, t2.ly(iv) + 2, 600, t2.fs * t2.lh, lt(RED), 3, 8, dash=True))
o.append(tag(t2.x + 640, t2.y(iv), "허락 표시 없음", lt(RED), 3, 24))
W("e_origin", o, "CORSMiddleware는 Origin 헤더의 글자와 allow_origins의 글자를 그대로 맞춰 봐요. 위는 allow_origins 끝에 슬래시를 붙인 서버예요. 브라우저가 보내는 Origin에는 끝 슬래시가 없어서 글자가 달라요. 오류 없이 200이 오지만 허락 표시가 없어서 브라우저는 막아요. 아래는 끝 코드 서버에 127.0.0.1:5173 출처로 보낸 경우예요. 같은 컴퓨터지만 글자가 달라서 다른 출처예요. npm run dev가 보여 준 주소, http://localhost:5173으로 화면을 열어요. 두 응답 모두 본문은 상품 그대로라 줄였고, date와 server 줄도 뺐어요." + CURLN)

o = [sec("e_off")] + H(P8, "FastAPI가 꺼져 있으면, 어느 길이든 ECONNREFUSED예요")
tl = cterm(96, 196, 850, "e_off", 0, 28, "터미널 · 고객 · Vite 길", keep=lambda r: short(no_date(r)), min_fs=18)
o.append(tl.html())
o.append(tl.box(1, 1, "502 Bad Gateway", RED))
vt = T(96, tl.top + tl.h + 24, 850, [("warn" if "proxy error" in l else ("err" if "ECONNREFUSED" in l else "dim"), l) for l in logs("e_off", 0, "vite")], 22, "터미널 · my-shop · npm run dev", fade(2), min_fs=22)
nl = logs("e_off", 2, "next")
nl = nl[:5] + [f"(중간 {len(nl) - 6}줄은 줄였어요)"] + nl[-1:]
nt = T(974, 196, 850, [("err" if ("⨯" in l or "ECONNREFUSED" in l) else ("dim" if l.startswith((" GET", "(중간")) else "out"), l) for l in nl], 20, "터미널 · next-shop · npm run dev", fade(3), min_fs=16)
vt.stretch(max(vt.h, nt.top + nt.h - vt.top))
o.append(vt.html())
o.append(vt.under(2, vt.find("ECONNREFUSED"), "ECONNREFUSED", RED))
o.append(nt.html())
o.append(nt.under(3, nt.find("TypeError: fetch failed"), "TypeError: fetch failed", RED))
cy2 = max(vt.top + vt.h, nt.top + nt.h) + 30
o.append(console(974, cy2, 850, [("error", "Failed to load resource: net::ERR_CONNECTION_REFUSED", ""), ("error", "TypeError: Failed to fetch", "")], 19, rise(4)))
o.append(drawn(974, cy2 + 160, "CORS 길(8000번을 바로 부를 때)의 Console · 재구성 그림"))
o.append(caption(cy2 + 10, "고치기: 서버 터미널에서 uv run fastapi dev", 5, GR, 26, x=96, w=850))
W("e_off", o, "FastAPI를 Ctrl+C로 끈 채 화면을 열면 길마다 모양이 달라요. Vite proxy 길에서는 Vite가 8000번에 다녀오려다 연결을 거절당해서, 5173번이 502 Bad Gateway를 돌려줘요. npm run dev 터미널에는 http proxy error와 ECONNREFUSED가 찍혀요. 이때 경로가 /products로 찍히는 건 rewrite가 이미 고친 뒤라서예요. Next 쪽은 서버 컴포넌트의 fetch가 TypeError: fetch failed로 실패하고 원인에 ECONNREFUSED가 있어요. AggregateError는 localhost의 두 주소 ::1과 127.0.0.1에 모두 붙지 못했다는 묶음이에요. Next.js 6강처럼 error.tsx 화면이 떠요. 8000번을 바로 부르는 CORS 길에서는 브라우저 Console에 연결 거절과 React 14강의 catch가 찍은 TypeError: Failed to fetch가 보여요. 모두 서버를 다시 켜면 고쳐져요. Console 그림은 재구성이고, 나머지는 실제로 서버를 끄고 찍은 출력이에요." + CURLN + VITEN + NEXTN)

o = [sec("e_422")] + H(P8, "headers를 빼먹고 보내면 FastAPI는 422를 줘요")
bad = ['      const res = await fetch("/api/orders", {', '        method: "POST",', "        body: JSON.stringify({ productId: id, qty: 1 }),", "      });"]
ed = Ed(96, 196, 1100, bad, "ProductCard.tsx", 30, nums=[19, 20, 22, 23], path="my-shop/src/components")
o.append(ed.html())
o.append(tag(1240, ed.ly(2), "headers 줄이 빠졌어요", RED, 1, 26, lead=False))
o.append(f'<div{fade(1)} style="position:absolute;left:{ed.left + ed.gut - 8}px;top:{ed.ly(2) - 2:.0f}px;width:{ed.w - ed.gut}px;height:4px;background:{lt(RED)}"></div>')
tc = cterm(96, 196 + ed.h + 30, 1728, "order", 3, 24, "터미널 · 고객 · fetch가 보내는 Content-Type 그대로", fade(2), keep=lambda r: short(no_date(r)), min_fs=23)
tc.stretch(tc.h + 50)
o.append(tc.html())
o.append(tc.box(3, tc.find("422"), "422 Unprocessable Content", RED))
il = tc.find("Input should be")
o.append(tc.mark(3, il, "Input should be a valid dictionary", RED, 0, 0.3))
o.append(caption(tc.top + tc.h + 30, "고치기: headers: { \"Content-Type\": \"application/json\" }", 4, GR, 28))
W("e_422", o, "주문 fetch에서 headers 줄을 빼먹으면 어떻게 될까요? fetch는 글자 본문에 text/plain;charset=UTF-8이라는 Content-Type을 붙여 보내요. 2강에서 본 것과 같아요. FastAPI는 본문을 JSON으로 읽지 않고 글자 한 덩어리로 봐서, OrderIn 모양의 객체를 만들 수 없다는 422를 줘요. 2강의 연습 서버는 같은 실수에 415를 줬어요. 서버마다 번호는 달라도 원인은 같아요. 이때 detail은 글자가 아니라 목록이에요. 목록을 error state에 넣으면 React가 그리지 못해서 화면 전체가 하얘지고, Console에 Objects are not valid as a React child가 떠요. headers를 다시 넣으면 201이 와요. 터미널은 fetch가 붙이는 Content-Type을 그대로 붙여 curl로 보낸 결과이고, 헤더 줄은 줄였어요." + CURLN)

o = [sec("e_bottom")] + H(P8, "add_middleware를 파일 맨 아래에 둬도 허락 표시는 붙어요")
LB = RES["main"]["bottom"].rstrip("\n").split("\n")
n = len(LB)
pick = list(range(n - 9, n))
lines_ = [LB[k] if k is not None else "⋯" for k in pick]
ed = Ed(96, 196, 1100, lines_, "main.py", 21, path="shop-api", lang="PY", nums=[k + 1 if k is not None else None for k in pick])
o.append(ed.html())
o.append(ed.tint(1, lines_.index("app.add_middleware("), 6, SRV, 0.22))
o.append(tag(1240, ed.cy(lines_.index("app.add_middleware(") + 2), "모든 경로 함수보다 아래", SRV, 1, 26, lead=False))
tc = cterm(96, 196 + ed.h + 30, 1728, "e_bottom", 0, 22, "터미널 · 고객", fade(2), keep=hdrs)
o.append(tc.html())
ia = tc.find("access-control-allow-origin")
o.append(tc.box(3, ia, tc.lines[ia][1], HDR))
o.append(caption(tc.top + tc.h + 30, "서버가 켜지기 전에만 붙이면 돼요. 읽기 좋게 app = FastAPI() 바로 아래에 둬요", 4, SUB, 28))
W("e_bottom", o, "수업에서 자주 나오는 질문이에요. add_middleware를 경로 함수들보다 아래, 파일 맨 끝에 두면 위의 경로에는 안 붙을까요? 실제로 맨 끝에 옮긴 서버에 보내 보면 허락 표시가 붙어요. uv run fastapi dev가 main.py를 끝까지 읽은 뒤에 서버를 켜서, 그 전에 붙인 미들웨어는 모든 경로에 적용돼요. 그래도 사람이 읽을 때 앱을 만들자마자 무엇을 붙였는지 보이는 게 좋아서, 끝 코드는 app = FastAPI() 바로 아래에 둬요. 본문은 상품 그대로라 줄였고, date와 server 줄도 뺐어요." + CURLN)

# =====================================================================================================================
# Part 9: real situations
# =====================================================================================================================
P9 = "9. 실제 상황"

o = [sec("x_yuja")] + H(P9, "8강처럼 지우개를 넣으면, 새로고침만으로 화면에 나와요")
t1 = cterm(96, 196, 1040, "x_eraser", 0, 24, "터미널 · 관리자", keep=lambda r: short(no_date(r)), min_fs=24)
o.append(t1.html())
o.append(t1.mark(1, len(t1.lines) - 1, '"id":5', SRV, 0, 0.35))
t2 = cterm(96, t1.top + t1.h + 26, 1040, "x_eraser", 1, 24, "터미널 · 고객 화면이 받는 것", fade(2), min_fs=24)
o.append(t2.html())
iy = t2.find("지우개")
o.append(t2.mark(2, iy, "지우개", SRV, 0, 0.4))
m5 = products_from(cmdout("x_eraser", 1)[1])
pg = Page(cards(m5))
bw = Browser(1180, 196, 644, pg, h_css=pg.height - pg.rects["card3"][1] + 12, y0=pg.rects["card3"][1] - 12, attrs=rise(3))
o.append(bw.html())
o.append(drawn(1180, 196 + bw.h + 8, "새로고침한 화면 · 재구성 그림"))
x4, y4, w4, h4 = bw.rect("card4", 6)
o.append(box(4, x4, y4, w4, h4, GR, 4, 14))
W("x_yuja", o, "관리자가 8강에서 한 것처럼 POST /products로 지우개를 넣어요. 데이터베이스가 5번을 붙여 돌려줘요. 고객 화면은 아무것도 안 고쳤어요. 새로고침하면 ProductList가 /api/products를 다시 부르고, Vite가 FastAPI에 다녀와서 다섯 번째 카드로 지우개가 그려져요. React 13강에서 products.json 파일을 고쳐야 했던 일을 이제 API 요청 하나로 해요. 오른쪽 화면은 아래로 내려서 가위와 지우개가 보이게 그렸어요." + CURLN + VITEN + DRAWN)

o = [sec("x_latte")] + H(P9, "관리자가 볼펜 품절을 풀면, 고객이 바로 주문할 수 있어요")
t1 = cterm(96, 196, 1040, "x_pen", 0, 22, "터미널 · 관리자", keep=lambda r: short(no_date(r)), min_fs=22)
o.append(t1.html())
o.append(t1.mark(1, len(t1.lines) - 1, '"soldOut":false', SRV, 0, 0.35))
t2 = cterm(96, t1.top + t1.h + 26, 1040, "x_pen", 2, 22, "터미널 · 고객의 주문 버튼과 같은 요청", fade(3), keep=lambda r: short(no_date(r)), min_fs=22)
o.append(t2.html())
o.append(t2.box(3, t2.find("201 Created"), "201 Created", RESP))
t3 = cterm(96, t2.top + t2.h + 26, 1040, "x_pen", 4, 22, "터미널 · 관리자", fade(4), min_fs=22)
o.append(t3.html())
o.append(t3.mark(4, t3.find('"productId":2'), '"productId":2', SRV, 0, 0.35))
pg = Page(cards(products_from(cmdout("x_pen", 1)[1]), msgs={"볼펜": "1번 주문을 받았어요"}), count=1)
bw = Browser(1180, 196, 644, pg, h_css=586, y0=120, attrs=rise(2))
o.append(bw.html())
o.append(drawn(1180, 196 + bw.h + 8, "새로고침하고 주문한 화면 · 재구성 그림"))
bx, by, bww, bh = bw.rect("btn1", 0)
o.append(cursor(3, bx + bww / 2, by + bh / 2))
o.append(cursor_off(4))
W("x_latte", o, "볼펜 우유가 들어왔어요. 관리자가 8강의 PUT /products/2로 soldOut을 false로 바꿔요. PUT은 통째로 바꾸는 메서드라 이름과 가격도 같이 보내요. 고객이 새로고침하면 볼펜의 품절 표시가 사라지고 주문 버튼이 생겨요. 주문을 누르면 201과 함께 1번 주문을 받았어요가 떠요. 관리자가 GET /orders로 보면 볼펜 주문이 있어요. 같은 고객이 지우개도 주문해서 주문이 두 줄이에요. 데이터베이스는 실제 상황 1의 지우개를 넣은 채로 이어서 썼어요." + CURLN + VITEN + DRAWN)

o = [sec("x_stale")] + H(P9, "화면을 연 사이에 다시 품절되면, 주문은 400으로 돌아와요")
t1 = cterm(96, 196, 1040, "x_stale", 0, 22, "터미널 · 관리자", min_fs=22)
o.append(t1.html())
o.append(t1.mark(1, len(t1.lines) - 1, '"soldOut":true', RED, 0, 0.3))
t2 = cterm(96, t1.top + t1.h + 26, 1040, "x_stale", 1, 22, "터미널 · 고객의 주문 버튼과 같은 요청", fade(2), keep=lambda r: short(no_date(r)), min_fs=22)
o.append(t2.html())
o.append(t2.box(2, t2.find("400 Bad Request"), "400 Bad Request", RED))
t3 = cterm(96, t2.top + t2.h + 26, 1040, "x_stale", 2, 22, "터미널 · 관리자", fade(4), min_fs=22)
o.append(t3.html())
o.append(tag(t3.x, t3.top + t3.h + 30, "주문은 그대로 두 줄이에요", SUB, 4, 24, lead=False))
stale = [(n_, pr, False if n_ == "볼펜" else s_) for n_, pr, s_ in products_from(cmdout("x_pen", 1)[1])]
pg = Page(cards(stale, msgs={}, errs={"볼펜": "볼펜 상품은 품절이에요"}), count=2)
bw = Browser(1180, 196, 644, pg, h_css=522, y0=208, attrs=rise(1))
o.append(bw.html())
o.append(drawn(1180, 196 + bw.h + 8, "새로고침 전 화면 · 재구성 그림"))
bx, by, bww, bh = bw.rect("btn1", 0)
o.append(cursor(2, bx + bww / 2, by + bh / 2))
ex, ey, ew, eh = bw.rect("err1", 4)
o.append(box(3, ex, ey, ew, eh, RED, 4, 10))
o.append(cursor_off(3))
W("x_stale", o, "고객이 볼펜 카드를 띄워 둔 사이에 우유가 다 떨어져서, 관리자가 다시 soldOut을 true로 바꿨어요. 고객 화면은 아까 받아 온 상품이라서 볼펜에 주문 버튼이 그대로 있어요. 누르면 FastAPI가 데이터베이스를 다시 보고 400과 볼펜 상품은 품절이에요를 돌려줘요. 6파트에서 만든 길로 카드 아래 빨간 칸에 그 글자가 떠요. 주문 목록은 그대로 두 줄이에요. 화면의 품절 표시는 받아 온 순간의 값이고, 마지막 판단은 서버가 해요. 그래서 화면에서 막았더라도 서버의 검사를 빼면 안 돼요. 새로고침하면 볼펜이 다시 품절로 보여요." + CURLN + VITEN + DRAWN)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + H(PW, "막힐 때 보는 표")
cols = [("메시지", 800), ("원인", 460), ("해결", 468)]
TRB = [("blocked by CORS policy: No 'Access-Control-Allow-Origin'", "다른 출처에 fetch했고, 허락 표시가 없어요", "/api 주소로 proxy를 타거나 allow_origins에 화면 출처"),
       ('404 {"detail":"Not Found"} · GET /api/products', "proxy가 /api를 안 뗐어요", "rewrite로 /api를 떼요"),
       ("200인데 access-control-allow-origin이 없어요", "끝 슬래시, 127.0.0.1과 localhost", "주소창의 출처 글자 그대로 적어요"),
       ("502 Bad Gateway · http proxy error · ECONNREFUSED", "FastAPI가 꺼져 있어요", "uv run fastapi dev"),
       ("TypeError: fetch failed (Next 터미널)", "FastAPI가 꺼져 있어요", "uv run fastapi dev"),
       ("422 Input should be a valid dictionary", "fetch의 headers가 빠졌어요", "Content-Type: application/json"),
       ("400 볼펜 상품은 품절이에요", "화면이 옛 값이에요", "detail을 보여 주고 새로고침")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 만난 오류를 한 표에 모았어요. 메시지 칸의 글자로 찾아서 원인과 해결을 봐요. CORS 문장이 보이면 서버 터미널부터 봐요. 200이 찍혀 있으면 서버가 아니라 허락 표시 문제예요. 아무 줄도 안 찍혔으면 주소나 proxy 문제예요. ECONNREFUSED가 보이면 FastAPI가 켜져 있는지 봐요.")

o = [sec("recap")] + H(PW, "오늘 배운 것을 언제 쓰나요")
RCP = [("개발 중에 Vite 앱에서 API를 불러요", "Vite proxy", '"/api": { target, rewrite }', MID),
       ("화면과 API 주소가 다른 채로 서비스해요", "CORSMiddleware", 'allow_origins=["http://localhost:5173"]', SRV),
       ("허락 표시가 붙었는지 봐요", "curl -i -H Origin", "curl -i localhost:8000/products -H 'Origin: …'", HDR),
       ("화면에서 주문을 보내요", "fetch POST", 'fetch("/api/orders", { method, headers, body })', REQ),
       ("서버가 거절한 이유를 보여 줘요", "data.detail", "if (!res.ok) { setError(data.detail); return; }", RED),
       ("처음 그릴 상품 목록을 받아요", "서버 컴포넌트", 'fetch("http://localhost:8000/products")', MID)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;flex:none;font-size:31px;color:{INK};word-break:keep-all", e(when)) + p(f"width:340px;flex:none;font-family:{MONO};font-size:27px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 개발 중에 Vite 앱에서 API를 부를 때는 proxy로 같은 출처를 만들어요. 화면과 API 주소가 다른 채로 서비스할 때는 서버의 CORSMiddleware에 화면 출처를 적어요. 허락 표시가 붙는지는 curl -i에 Origin 헤더를 붙여 확인해요. 화면에서 주문을 보낼 때는 2강의 fetch POST 모양 그대로 보내고, 서버가 거절하면 detail을 보여 줘요. 처음 그릴 상품 목록은 서버 컴포넌트에서 끝까지 적은 주소로 받아요.")

o = [sec("map")] + H("FastAPI 정리", "1강부터 9강까지: 파일에서 화면까지 이어졌어요")
STG = [("파일", "1강", ["예외 처리", "파일과 JSON", "타입 힌트"], GRAY),
       ("HTTP", "2강", ["curl과 메서드", "상태 코드", "REST 주소"], REQ),
       ("FastAPI", "3~7강", ["첫 FastAPI와 /docs", "경로·쿼리 매개변수", "POST와 BaseModel", "상태 코드와 HTTPException", "상품 CRUD"], SRV),
       ("DB", "8강", ["PostgreSQL에 저장", "psycopg와 Depends"], BL),
       ("화면", "9강", ["Vite proxy", "CORSMiddleware", "주문 버튼, Next 서버"], MID)]
bx_w, gap = 300, 57
for k, (nm, rng, items, c) in enumerate(STG):
    x = 96 + k * (bx_w + gap)
    o.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:{x}px;top:210px;width:{bx_w}px;height:520px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {c};padding:28px 26px;display:flex;flex-direction:column;gap:14px">'
             + p(f"font-size:44px;font-weight:900;color:{c}", e(nm)) + p(f"font-size:24px;font-weight:700;color:{GRAY}", e(rng))
             + "".join('<div style="display:flex;flex-direction:row;gap:10px">' + p(f"flex:none;width:8px;height:8px;margin-top:13px;border-radius:50%;background:{c}", "")
                       + p(f"font-size:25px;line-height:1.35;color:{INK};word-break:keep-all", e(t)) + '</div>' for t in items) + '</div>')
    if k < len(STG) - 1:
        o.append(arrow(x + bx_w + 8, 470, x + bx_w + gap - 8, 470, SUB, 1, 4, 14))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:780px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음에 배울 것")
         + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", "10강에서는 답이 오지 않아 다시 보낸 주문이 두 건이 되지 않게 막아요. 11강부터 shop-api로 돌아와 13강에서 로그인을 붙여요.") + '</div>')
W("map", o, "1강부터 오늘까지를 한 장으로 정리해요. 1강에서 파이썬으로 파일에 주문을 저장했고, 2강에서 고객과 서버가 주고받는 HTTP를 curl로 읽었어요. 3강부터 7강까지 FastAPI로 그 서버를 직접 만들었어요. 경로와 쿼리, POST와 BaseModel, 상태 코드와 HTTPException, 상품 CRUD 순서였어요. 8강에서 메모리 대신 PostgreSQL에 저장해서 서버를 다시 켜도 주문이 남게 했고, 오늘 9강에서 그 API를 React와 Next.js 화면에 붙였어요. 상품 목록은 파일에서 시작해 데이터베이스까지 왔고, 화면은 같은 상품을 API로 받아요. 다음 10강에서는 새 폴더에서 주문을 다시 보내도 한 건만 남게 막아 봐요. 11강부터는 shop-api로 돌아와 파일을 나누고 비밀번호를 .env로 옮긴 다음, 12강에서 테스트를, 13강에서 로그인을 붙여요. 쿠키, credentials, 배포는 이 과목에서 다루지 않아요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "왜 막히나요", "why", "why_log"), ("Lightbulb", CLI, "큰 그림", "big", "allow"),
         ("Link", MID, "길 하나: Vite proxy", "proxy_big", "proxy_curl"), ("Settings", SRV, "길 둘: CORSMiddleware", "cors_code", "preflight"),
         ("Search", TEAL, "두 길 비교", "compare", "compare"), ("PaperPlane", REQ, "주문 보내기", "order_code", "order_cmp"),
         ("Code", MID, "Next.js 서버 컴포넌트", "next_code", "next_table"), ("Warning", RED, "자주 나는 오류", "e_rewrite", "e_bottom"),
         ("Star", TEAL, "실제 상황", "x_yuja", "x_stale")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why_log", "big", "origin", "allow", "proxy_big", "proxy_code", "proxy_curl", "cors_code", "cors_curl", "preflight",
        "compare", "order_code", "order_ok", "order_400", "order_cmp", "next_code", "next_curl", "next_table",
        "e_rewrite", "e_origin", "e_off", "e_422", "e_bottom", "x_yuja", "x_latte", "x_stale", "trouble", "recap", "map"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    raise SystemExit(f"missing: {[w for w in want if w not in ORDER]} extra: {[w for w in ORDER if w not in want]}")
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 5) * 884, 210 + (i % 5) * 132
    rng = f"{page[a_]}쪽" if a_ == b_ else f"{page[a_]}–{page[b_]}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:112px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:980px;top:{210 + 4 * 132 + 30}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["map"]}쪽은 막힐 때, 정리, 과목 지도예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 React 앱의 주소를 FastAPI로 바꾸자 브라우저가 막는 장면이에요. 2파트는 브라우저, FastAPI, Next 서버의 큰 그림과 출처, 허락 표시예요. 3파트와 4파트는 두 길, Vite proxy와 CORSMiddleware를 하나씩 해요. 5파트에서 둘을 비교하고, 6파트에서 주문 버튼을 붙여요. 7파트는 Next.js 서버 컴포넌트, 8파트는 자주 나는 오류, 9파트는 쇼핑몰의 실제 상황이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "React와 Next.js에 붙이기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
