# Slides of deck 137, part 6 to the end, then the order, the toc and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 6: the order button
# =====================================================================================================================
P6 = "6. 주문 보내기"
MC = res_file("my-shop/src/components/ProductCard.tsx")

o = [sec("order_code")] + H(P6, "2강의 fetch POST로 주문을 보내는 버튼")
k0 = MC.index("  async function handleOrder() {")
k1 = k0 + MC[k0:].index("  }")
seg = MC[k0:k1 + 1]
ed = Ed(96, 196, 1100, seg, "ProductCard.tsx", 21, start=k0 + 1, path="my-shop/src/components")
o.append(ed.html())
i_fetch = ed.find("await fetch(")
o.append(ed.lsp(1, i_fetch, 5, REQ))
o.append(tag(1240, ed.cy(i_fetch + 2), "2강과 같은 옵션: method, headers, body", REQ, 1, 24, lead=False, w=580))
i_ok = ed.find("if (!res.ok)")
o.append(ed.lsp(2, i_ok, 4, RED))
o.append(tag(1240, ed.cy(i_ok + 1), "400이면 서버가 보낸 detail을 오류 안내로 표시", RED, 2, 24, lead=False, w=580))
i_msg = ed.find("setMessage(`")
o.append(ed.lsp(3, i_msg, 2, GR))
o.append(tag(1240, ed.cy(i_msg), "201이면 주문 번호를 표시하고 장바구니 개수 +1", GR, 3, 24, lead=False, w=580))
i_c = ed.find("} catch (err) {")
o.append(ed.lsp(4, i_c, 3, GRAY))
o.append(tag(1240, ed.cy(i_c + 1), "응답을 JSON으로 읽지 못했을 때", GRAY, 4, 24, lead=False, w=580))
o.append(lspot_off(5))
o.append(why("if 안의 return에서 함수가 끝나서, 아래의 setMessage는 실행되지 않아요.", 5))
W("order_code", o, "ProductCard의 담기 버튼을 주문 버튼으로 바꾸고, 누르면 handleOrder가 실행되게 해요. fetch에 넘기는 옵션은 2강에서 node로 보낸 것과 같아요. method에 POST, headers에 Content-Type, body에 JSON.stringify로 만든 문자열을 넣어요. 주소는 /api/orders라서 3파트의 proxy를 거쳐 FastAPI의 /orders로 가요. 응답은 성공이든 실패든 JSON이라 res.json()으로 먼저 읽어요. 품절 같은 400이면 res.ok가 false예요. 이때는 서버가 보낸 detail을 error state에 넣고 return으로 함수를 끝내요. 성공하면 주문 번호를 message에 넣고, props로 받은 onAdd를 호출해서 화면 위쪽의 장바구니 개수를 하나 올려요. FastAPI가 꺼져 있으면 Vite가 본문이 빈 502를 보내서 res.json()이 실패하고 catch가 실행돼요. ProductList에서는 fetch 주소 말고 고칠 곳이 없어요. 이 코드는 npx tsc --noEmit과 npm run build를 통과했어요.")

o = [sec("order_ok")] + H(P6, "스프링노트를 주문하면 201과 주문 번호가 와요")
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
tc = cterm(780, 196, 1044, "order", 0, 26, "터미널 · curl · 버튼과 같은 요청", fade(3), keep=lambda r: short(no_date(r)), min_fs=26)
tc.stretch(tc.h + 60)
o.append(tc.html())
o.append(tc.box(4, tc.find("201 Created"), "201 Created", RESP))
o.append(tc.mark(4, len(tc.lines) - 1, '"id":1', GR, 0, 0.35))
st = sterm(780, tc.top + tc.h + 26, 1044, api_lines("order", 0), 26, attrs=fade(5), min_fs=20)
st.stretch(st.h + 20)
o.append(st.html())
o.append(caption(st.top + st.h + 30, "버튼을 한 번 누르면 서버 로그에 POST가 한 줄 남아요", 6, SUB, 26, x=780, w=1044))
W("order_ok", o, "my-cafe에서 담은 상품이 장바구니에 남아 있으면 비우기를 먼저 눌러요. 출처가 같은 5173번이라 브라우저에 저장된 장바구니를 함께 써요. 스프링노트 카드의 주문을 누르면 카드 아래에 \"1번 주문을 받았어요\"가 나오고, 위쪽 장바구니가 1개로 바뀌어요. 오른쪽은 버튼이 보내는 것과 같은 요청을 curl로 5173번에 보낸 결과예요. proxy를 거쳐 FastAPI에 도착하고, 201 Created와 새 주문이 와요. 화면에 나온 1번은 이 응답의 id예요. FastAPI 로그에는 POST /orders 201이 남고, orders 테이블에도 행이 하나 생겨요. 응답 헤더는 상태 줄만 남기고 생략했어요.")

o = [sec("order_400")] + H(P6, "서버가 거절하면 detail을 카드에 그대로 보여 줘요")
tc = cterm(96, 196, 1728, "order", 1, 26, "터미널 · curl · 볼펜(2번) 주문", keep=lambda r: short(no_date(r)))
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
o.append(drawn(1030, chip_y + 98, "카드 아래 오류 안내 · 재구성 그림"))
o.append(caption(chip_y + 180, "볼펜은 품절이라 화면에 버튼이 없지만, 화면을 연 뒤 품절됐다면 이 응답을 받아요 (9파트)", 4, SUB, 26))
W("order_400", o, "볼펜을 주문하면 400과 \"볼펜 상품은 품절이에요\"가 와요. 6강에서 HTTPException의 detail에 적은 문구예요. ProductCard는 이 detail을 error state에 넣어서 카드 아래에 그대로 보여 줘요. React 14강에서는 catch에 적어 둔 문구를 보여 줬는데, 여기서는 서버가 거절한 이유를 알려 주니 그 문구를 써요. 안내 문구를 바꿀 때 서버만 고치면 돼요. 지금은 볼펜이 품절로 나와서 화면에 주문 버튼이 없어요. 화면을 연 뒤에 품절됐다면 버튼이 남아 있어서 이 응답을 받아요. 9파트에서 직접 확인해요.")

o = [sec("order_cmp")] + H(P6, "상품 조회(React 14강)와 주문 요청의 비교")
cols = [("", 300), ("React 14강 · 상품 조회", 690), ("이번 강의 · 주문 요청", 738)]
RW = [("요청", "GET /api/products.json", "POST /api/orders + JSON 본문"),
      ("성공하면", "setProducts(data)", "setMessage(`${data.id}번 …`)"),
      ("서버가 거절하면", "throw → catch에 적어 둔 문구", "setError(data.detail) · 서버가 정한 문구"),
      ("서버가 꺼져 있으면", "catch → 상품을 불러오지 못했어요", "catch → 주문을 보내지 못했어요"),
      ("다시 하려면", "다시 시도 버튼 (tryCount)", "주문 버튼을 다시 누르기")]
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in RW], 27, 104, colors={(2, 2): RED, (1, 2): GR}, attrs=STAGGER(1, 110)))
o.append(caption(200 + 60 + 5 * 104 + 50, "주문 요청에는 본문이 있고, 거절됐을 때 보여 줄 문구를 서버가 정해요", 2, SUB, 28))
W("order_cmp", o, "React 14강의 상품 조회와 이번 주문 요청은 구조가 비슷해요. 둘 다 async 함수 안에서 try로 fetch를 감싸고, res.ok로 성공과 실패를 나누고, 응답을 읽지 못하면 catch에서 처리해요. 주문은 POST라서 본문을 보내고, 거절됐을 때 보여 줄 문구를 서버가 detail로 정해요. 요청을 보내는 때도 달라요. 상품 조회는 화면을 처음 그릴 때 보내니 useEffect에 있고, 주문은 버튼을 눌렀을 때 보내니 onClick에 연결했어요.")

# =====================================================================================================================
# Part 7: Next.js
# =====================================================================================================================
P7 = "7. Next.js 서버 컴포넌트"

o = [sec("next_code")] + H(P7, "Next.js의 getProducts에서 바꿀 주소 한 줄")
nm = res_file("next-shop/data/products.ts")
ed = Ed(96, 196, 1100, nm, "products.ts", 28, path="next-shop/data", lang="TS")
o.append(ed.html())
i_u = ed.find("await fetch(")
o.append(ed.tint(1, i_u, 1, REQ, 0.25))
o.append(ed.under(1, i_u, '"http://localhost:8000/products"', REQ))
o.append(small_label(1250, 200, "시작 파일", GRAY, 1, 24))
o.append(code_chip(1250, 240, '"http://localhost:8000/api/products.json"', GRAY, fade(1), 20))
o.append(nbox(1250, 400, 574, 120, "Next 서버", MID, ":3000에서 getProducts 실행", 2, fs=32, mono=False))
o.append(arrow(1537, 530, 1537, 640, REQ, 2, 5, 18))
o.append(nbox(1250, 650, 574, 120, "FastAPI", SRV, ":8000 /products", 2, fs=32))
o.append(small_label(1560, 568, "서버끼리 · 검사 없음", GR, 3, 22))
o.append(p(f"position:absolute;left:1250px;top:812px;width:574px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "~/next-shop은 새로 만든 뒤 시작 파일을 덮어써요<br>(README 실습 6). ~/next-cafe는 그대로 둬요"))
o.append(why("서버 컴포넌트는 Next 서버에서 실행돼서 CORS 검사가 없고, 주소는 http://부터 모두 적어야 해요.", 4))
W("next_code", o, "next-shop도 새로 만들어요. npx create-next-app@latest next-shop으로 프로젝트를 만들고 시작 파일을 덮어쓰면 코드의 구조가 Next.js 6강을 마친 상태와 같아져요. 명령은 README의 실습 6에 있어요. 시작 파일의 data/products.ts에서 getProducts는 파이썬 서버의 /api/products.json을 요청해요. 이 주소를 http://localhost:8000/products로 바꿔요. 상품 목록 page와 상세 page가 모두 이 함수를 쓰고, 상품의 id, name, price, soldOut은 그대로라서 Product 타입과 page는 고치지 않아요. getProducts는 서버 컴포넌트에서 호출되니 Next 서버에서 실행돼요. 서버끼리 주고받는 요청이라 CORS 검사도 proxy도 필요 없어요. 다만 서버에는 기준이 되는 화면 주소가 없어서 http://부터 모두 적어야 해요. 줄여 적으면 Next.js 6강에서 본 Failed to parse URL이 나와요. 이 코드는 npx tsc --noEmit을 통과했어요.")

o = [sec("next_curl")] + H(P7, "CORS 설정이 없는 8강 서버에서도 Next 서버는 상품을 받아요")
t1 = cterm(96, 196, 1728, "next", 0, 30, "터미널 · curl")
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
o.append(tag(t3.xs(0, t3.lines[0][1]) + 30, t3.y(0), "Origin 헤더가 없는 요청", lt(SRV), 4, 24))
o.append(caption(t3.top + t3.h + 30, "Next 서버는 브라우저가 아니라서 허용 헤더가 없는 응답도 읽어요", 5, SUB, 28))
W("next_curl", o, "~/next-shop에서 npm run dev를 실행하고 3000번의 /products를 curl로 요청해요. 받은 HTML에서 가위를 찾으면 두 번 나와요. 하나는 화면에 보이는 상품 이름이고, 다른 하나는 브라우저가 이어서 쓸 데이터에 들어 있어요. Next 터미널과 FastAPI 터미널에 각각 GET /products 200이 남아요. 이 장은 CORSMiddleware를 추가하기 전인 8강 서버로 실행했어요. Next 서버의 fetch는 Origin 헤더를 붙이지 않고 허용 헤더도 검사하지 않아서 상품을 그대로 받아요.")

o = [sec("next_table")] + H(P7, "서버 컴포넌트와 브라우저 코드의 fetch 비교")
cols = [("", 360), ("서버 컴포넌트 (Next 서버)", 660), ("브라우저 코드 (Vite 앱, 'use client')", 708)]
RW = [("실행되는 곳", "Next 서버 (3000)", "브라우저 (화면의 출처)"),
      ("FastAPI에 바로 요청하면", "검사 없음", "CORS 검사. 허용 헤더가 있어야 읽어요"),
      ("fetch 주소", '"http://localhost:8000/products"', '"/api/products" (proxy) 또는 FastAPI 전체 주소'),
      ("알맞은 일", "처음 보여 줄 상품 목록", "버튼을 눌러 보내는 주문, 상품 검색"),
      ("우리 앱에서", "app/products/page.tsx의 getProducts", "ProductCard의 주문 버튼, KioskBoard")]
o.append(table(96, 200, 1728, cols, [[e(c) for c in r] for r in RW], 26, 100, colors={(1, 1): GR, (1, 2): RED}, attrs=STAGGER(1, 110)))
o.append(caption(200 + 60 + 5 * 100 + 50, "브라우저에서 실행되는 fetch만 CORS 검사를 받아요", 2, SUB, 28))
W("next_table", o, "Next.js 5강에서 배운 서버 컴포넌트와 클라이언트 컴포넌트를 CORS 기준으로 비교한 표예요. 서버 컴포넌트의 fetch는 Next 서버에서 실행돼서 검사가 없고, 주소를 http://부터 적어요. use client를 적은 컴포넌트와 Vite 앱의 코드는 브라우저에서 실행돼서 다른 출처에 요청하면 CORS 검사를 받아요. 그래서 처음 보여 줄 상품 목록은 서버 컴포넌트에서 받고, 버튼을 눌러 보내는 주문은 브라우저 코드에서 proxy나 서버가 허용한 주소로 보내요. Next.js 6강의 KioskBoard처럼 Next의 Route Handler인 /api/products를 거치는 방법도 있어요. Route Handler도 proxy처럼 요청을 대신 전달하는데, 여기서는 직접 만들지 않아요.")

# =====================================================================================================================
# Part 8: errors
# =====================================================================================================================
P8 = "8. 자주 나는 오류"

o = [sec("e_rewrite")] + H(P8, "proxy에서 /api를 빼지 않으면 404가 와요")
o.append(small_label(96, 200, "React 13강 설정을 그대로 둔 vite.config.ts", GRAY, None, 24))
o.append(code_chip(700, 190, '"/api": "http://localhost:8000",', RED, "", 24))
tc = cterm(96, 270, 1728, "e_rewrite", 0, 26, "터미널 · curl", keep=no_date)
o.append(tc.html())
o.append(tc.box(1, 1, "404 Not Found", RED))
o.append(tc.mark(1, len(tc.lines) - 1, '{"detail":"Not Found"}', RED, 0, 0.3))
st = sterm(96, tc.top + tc.h + 28, 1728, api_lines("e_rewrite", 0), 26, attrs=fade(2))
o.append(st.html())
o.append(st.box(2, 0, "GET /api/products", RED))
o.append(tag(st.xs(0, st.lines[0][1]) + 30, st.y(0), "/api가 그대로 붙어 있어요", lt(RED), 2, 24))
o.append(small_label(96, st.top + st.h + 40, "고치기", GR, 3, 26))
o.append(code_chip(240, st.top + st.h + 30, 'rewrite: (path) => path.replace("/api", ""),', GR, fade(3), 24))
W("e_rewrite", o, "React 13강의 vite.config.ts를 그대로 두고 fetch 주소만 /api/products로 바꾸면 404가 와요. 본문의 detail은 Not Found예요. FastAPI 로그에 GET /api/products 404가 있으니, 이 404를 보낸 쪽은 FastAPI예요. Vite가 경로를 그대로 전달했는데 FastAPI에는 /api/products라는 경로가 없어요. 3파트처럼 rewrite를 추가하면 /products로 전달돼요. React 13강의 파이썬 서버에는 api 폴더가 있어서 /api가 붙은 주소로도 파일을 찾았어요. date와 server 헤더는 생략했어요.")

o = [sec("e_origin")] + H(P8, "출처가 한 글자만 달라도 허용 헤더가 붙지 않아요")
o.append(small_label(96, 200, "끝에 /를 붙인 allow_origins", RED, None, 24))
o.append(code_chip(560, 190, 'allow_origins=["http://localhost:5173/"],', RED, "", 24, lang="PY"))
sl_x = 560 + 21 + tw('allow_origins=["http://localhost:5173', 24)
o.append(box(1, sl_x - 1, 200, tw("/", 24) + 2, 36, RED, 3, 5))
t1 = cterm(96, 270, 1728, "e_slash", 0, 24, "터미널 · curl · allow_origins 끝에 /를 붙인 서버", keep=lambda r: hdrs(r) + [("out", "")])
o.append(t1.html())
iv = t1.find("vary") + 1   # the empty line where the header would be
o.append(outline(1, t1.x + 14, t1.ly(iv) + 2, 600, t1.fs * t1.lh, lt(RED), 3, 8, dash=True))
o.append(tag(t1.x + 640, t1.y(iv), "허용 헤더 없음", lt(RED), 1, 24))
t2 = cterm(96, t1.top + t1.h + 60, 1728, "cors", 6, 24, "터미널 · curl · 완성 코드 서버, 출처 127.0.0.1:5173", fade(2), keep=lambda r: hdrs(r) + [("out", "")])
o.append(small_label(96, t1.top + t1.h + 16, "주소창에 127.0.0.1:5173을 입력했을 때", RED, 2, 24))
o.append(t2.html())
o.append(t2.under(2, 0, "http://127.0.0.1:5173", RED))
iv = t2.find("vary") + 1
o.append(outline(3, t2.x + 14, t2.ly(iv) + 2, 600, t2.fs * t2.lh, lt(RED), 3, 8, dash=True))
o.append(tag(t2.x + 640, t2.y(iv), "허용 헤더 없음", lt(RED), 3, 24))
W("e_origin", o, "CORSMiddleware는 Origin 헤더와 allow_origins의 값을 문자 그대로 비교해요. 위쪽은 allow_origins 끝에 슬래시를 붙인 서버예요. 브라우저가 보내는 Origin에는 끝 슬래시가 없어서 서로 다른 값이 돼요. 서버는 오류 없이 200을 보내지만 허용 헤더가 없으니 브라우저가 막아요. 아래쪽은 완성 코드 서버에 127.0.0.1:5173 출처로 요청한 결과예요. 가리키는 컴퓨터는 같아도 적힌 문자가 달라서 다른 출처예요. 화면은 npm run dev가 알려 준 http://localhost:5173으로 여세요. 두 응답의 본문과 date, server 헤더는 생략했어요.")

o = [sec("e_off")] + H(P8, "FastAPI가 꺼져 있을 때 나오는 연결 거절 오류")
tl = cterm(96, 196, 850, "e_off", 0, 28, "터미널 · curl · Vite proxy", keep=lambda r: short(no_date(r)), min_fs=18)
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
o.append(drawn(974, cy2 + 160, "8000번에 바로 요청했을 때의 Console · 재구성 그림"))
o.append(caption(cy2 + 10, "고치기: ~/shop-api에서 uv run fastapi dev", 5, GR, 26, x=96, w=850))
W("e_off", o, "FastAPI를 Ctrl+C로 종료한 뒤 화면을 열면 요청하는 방법마다 다른 메시지가 나와요. Vite proxy를 쓰면 Vite가 8000번에 연결하지 못해서 502 Bad Gateway를 보내요. npm run dev 터미널에는 http proxy error와 ECONNREFUSED가 나와요. 경로가 /products인 이유는 rewrite가 /api를 이미 뺐기 때문이에요. Next에서는 서버 컴포넌트의 fetch가 TypeError: fetch failed로 실패하고, 그 원인으로 ECONNREFUSED가 나와요. AggregateError는 localhost의 두 주소인 ::1과 127.0.0.1에 모두 연결하지 못했다는 뜻이에요. 화면에는 Next.js 6강에서 만든 error.tsx가 나와요. 8000번에 바로 요청했다면 브라우저 Console에 연결 거절 오류와 catch가 출력한 TypeError: Failed to fetch가 나와요. 셋 다 서버를 다시 실행하면 해결돼요.")

o = [sec("e_422")] + H(P8, "headers를 빠뜨리면 422가 와요")
bad = ['      const res = await fetch("/api/orders", {', '        method: "POST",', "        body: JSON.stringify({ productId: id, qty: 1 }),", "      });"]
ed = Ed(96, 196, 1100, bad, "ProductCard.tsx", 30, nums=[19, 20, 22, 23], path="my-shop/src/components")
o.append(ed.html())
o.append(tag(1240, ed.ly(2), "headers 줄이 빠졌어요", RED, 1, 26, lead=False))
o.append(f'<div{fade(1)} style="position:absolute;left:{ed.left + ed.gut - 8}px;top:{ed.ly(2) - 2:.0f}px;width:{ed.w - ed.gut}px;height:4px;background:{lt(RED)}"></div>')
tc = cterm(96, 196 + ed.h + 30, 1728, "order", 3, 24, "터미널 · curl · headers가 없을 때 fetch가 붙이는 Content-Type", fade(2), keep=lambda r: short(no_date(r)), min_fs=23)
tc.stretch(tc.h + 50)
o.append(tc.html())
o.append(tc.box(3, tc.find("422"), "422 Unprocessable Content", RED))
il = tc.find("Input should be")
o.append(tc.mark(3, il, "Input should be a valid dictionary", RED, 0, 0.3))
o.append(caption(tc.top + tc.h + 30, "고치기: headers: { \"Content-Type\": \"application/json\" }", 4, GR, 28))
W("e_422", o, "주문 fetch에서 headers를 빠뜨리면 브라우저는 문자열 본문에 text/plain;charset=UTF-8이라는 Content-Type을 붙여요. 2강에서 본 것과 같아요. FastAPI는 이 본문을 JSON으로 읽지 않아서, OrderIn에 맞는 객체가 아니라는 422를 보내요. 2강의 연습 서버는 같은 실수에 415를 보냈어요. 서버마다 상태 코드는 달라도 원인은 같아요. 422의 detail은 문자열이 아니라 객체가 든 목록이에요. 이 목록을 error state에 넣으면 React가 그리지 못해서 화면 전체가 비고, Console에 Objects are not valid as a React child가 나와요. headers를 다시 넣으면 201이 와요. 터미널은 fetch가 붙이는 Content-Type을 curl에 그대로 적어 보낸 결과이고, 응답 헤더는 생략했어요.")

o = [sec("e_bottom")] + H(P8, "add_middleware를 파일 맨 아래에 둬도 적용돼요")
LB = RES["main"]["bottom"].rstrip("\n").split("\n")
n = len(LB)
pick = list(range(n - 9, n))
lines_ = [LB[k] if k is not None else "⋯" for k in pick]
ed = Ed(96, 196, 1100, lines_, "main.py", 21, path="shop-api", lang="PY", nums=[k + 1 if k is not None else None for k in pick])
o.append(ed.html())
o.append(ed.tint(1, lines_.index("app.add_middleware("), 6, SRV, 0.22))
o.append(tag(1240, ed.cy(lines_.index("app.add_middleware(") + 2), "모든 경로 함수보다 아래", SRV, 1, 26, lead=False))
tc = cterm(96, 196 + ed.h + 30, 1728, "e_bottom", 0, 22, "터미널 · curl", fade(2), keep=hdrs)
o.append(tc.html())
ia = tc.find("access-control-allow-origin")
o.append(tc.box(3, ia, tc.lines[ia][1], HDR))
o.append(caption(tc.top + tc.h + 30, "서버가 시작되기 전에만 추가하면 돼요. 찾기 쉽게 app = FastAPI() 바로 아래에 둬요", 4, SUB, 28))
W("e_bottom", o, "add_middleware를 파일 맨 끝으로 옮긴 서버에 요청해도 허용 헤더가 그대로 붙어요. 위에 있는 경로 함수에도 적용된다는 뜻이에요. uv run fastapi dev는 main.py를 끝까지 읽은 다음 서버를 시작하고, 그 전에 추가한 미들웨어는 모든 경로에 적용돼요. 완성 코드에서는 앱에 무엇을 추가했는지 찾기 쉽도록 app = FastAPI() 바로 아래에 뒀어요. 응답 본문과 date, server 헤더는 생략했어요.")

# =====================================================================================================================
# Part 9: real situations
# =====================================================================================================================
P9 = "9. 실제 상황"

o = [sec("x_yuja")] + H(P9, "지우개를 등록하고 새로고침하면 새 카드가 나와요")
t1 = cterm(96, 196, 1040, "x_eraser", 0, 24, "터미널 · 관리자", keep=lambda r: short(no_date(r)), min_fs=24)
o.append(t1.html())
o.append(t1.mark(1, len(t1.lines) - 1, '"id":5', SRV, 0, 0.35))
t2 = cterm(96, t1.top + t1.h + 26, 1040, "x_eraser", 1, 24, "터미널 · 고객 화면이 받는 응답", fade(2), min_fs=24)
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
W("x_yuja", o, "관리자가 8강처럼 POST /products로 지우개를 등록해요. 데이터베이스가 정한 id 5번이 응답에 있어요. 화면 코드는 고치지 않았어요. 고객이 새로고침하면 ProductList가 /api/products를 다시 요청하고, 지우개가 다섯 번째 카드로 나와요. React 13강에서는 상품을 추가하려고 JSON 파일을 직접 고쳤는데, 이제는 API 요청 하나로 끝나요. 오른쪽 화면은 아래로 스크롤해서 가위와 지우개가 보이는 상태예요.")

o = [sec("x_latte")] + H(P9, "볼펜의 품절을 풀면 주문 버튼이 생겨요")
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
W("x_latte", o, "볼펜이 다시 입고돼서 관리자가 PUT /products/2로 soldOut을 false로 바꿔요. PUT은 상품 전체를 바꾸는 메서드라서 이름과 가격도 함께 보내요. 고객이 새로고침하면 볼펜의 품절 표시가 사라지고 주문 버튼이 생겨요. 주문을 누르면 201이 오고 \"1번 주문을 받았어요\"가 나와요. 관리자가 GET /orders로 조회하면 볼펜 주문이 있어요. 그 사이 지우개도 주문해서 주문이 두 건이에요. 데이터베이스는 앞 장에서 지우개를 등록한 상태 그대로 이어서 썼어요.")

o = [sec("x_stale")] + H(P9, "화면을 연 뒤 품절된 상품을 주문하면 400이 와요")
t1 = cterm(96, 196, 1040, "x_stale", 0, 22, "터미널 · 관리자", min_fs=22)
o.append(t1.html())
o.append(t1.mark(1, len(t1.lines) - 1, '"soldOut":true', RED, 0, 0.3))
t2 = cterm(96, t1.top + t1.h + 26, 1040, "x_stale", 1, 22, "터미널 · 고객의 주문 버튼과 같은 요청", fade(2), keep=lambda r: short(no_date(r)), min_fs=22)
o.append(t2.html())
o.append(t2.box(2, t2.find("400 Bad Request"), "400 Bad Request", RED))
t3 = cterm(96, t2.top + t2.h + 26, 1040, "x_stale", 2, 22, "터미널 · 관리자", fade(4), min_fs=22)
o.append(t3.html())
o.append(tag(t3.x, t3.top + t3.h + 30, "주문은 그대로 두 건이에요", SUB, 4, 24, lead=False))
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
W("x_stale", o, "고객이 상품 목록을 열어 둔 사이 볼펜 재고가 떨어져서, 관리자가 soldOut을 다시 true로 바꿨어요. 고객의 화면은 아까 받은 상품 정보를 보여 주니까 볼펜에 주문 버튼이 남아 있어요. 버튼을 누르면 FastAPI가 데이터베이스를 다시 조회하고 400과 \"볼펜 상품은 품절이에요\"를 보내요. 6파트에서 만든 대로 이 문구가 카드 아래에 나오고, 주문은 그대로 두 건이에요. 화면의 품절 표시는 상품을 받았을 때의 값이라서, 서버가 주문을 저장하기 전에 다시 확인해야 해요. 새로고침하면 볼펜이 품절로 바뀌어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + H(PW, "오류 메시지로 원인 찾기")
cols = [("메시지", 800), ("원인", 460), ("해결", 468)]
TRB = [("blocked by CORS policy: No 'Access-Control-Allow-Origin'", "다른 출처에 요청했고, 허용 헤더가 없어요", "/api 주소로 요청하거나 allow_origins에 화면 출처 추가"),
       ('404 {"detail":"Not Found"} · GET /api/products', "proxy가 /api를 붙인 채 전달했어요", "rewrite로 /api 빼기"),
       ("200인데 access-control-allow-origin이 없어요", "끝에 /를 붙였거나 127.0.0.1로 열었어요", "allow_origins와 주소창의 출처를 똑같이 맞추기"),
       ("502 Bad Gateway · http proxy error · ECONNREFUSED", "FastAPI가 꺼져 있어요", "uv run fastapi dev"),
       ("TypeError: fetch failed (Next 터미널)", "FastAPI가 꺼져 있어요", "uv run fastapi dev"),
       ("422 Input should be a valid dictionary", "fetch에 headers가 없어요", "Content-Type: application/json 추가"),
       ("400 볼펜 상품은 품절이에요", "화면을 연 뒤에 품절됐어요", "detail을 보여 주고 새로고침 안내")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "화면이나 터미널에 나온 메시지를 왼쪽 열에서 찾아보세요. CORS 메시지가 보이면 FastAPI 로그부터 확인해요. 200이 남아 있으면 요청은 도착했으니 허용 헤더를 확인하고, 아무 줄도 없으면 fetch 주소와 proxy 설정을 확인해요. ECONNREFUSED가 보이면 FastAPI가 실행 중인지 확인해요.")

o = [sec("recap")] + H(PW, "상황별로 쓰는 코드")
RCP = [("개발 중에 Vite 앱에서 API에 요청하기", "Vite proxy", '"/api": { target, rewrite }', MID),
       ("화면과 API의 주소가 다르게 배포하기", "CORSMiddleware", 'allow_origins=["http://localhost:5173"]', SRV),
       ("허용 헤더가 붙는지 확인하기", "curl -i -H Origin", "curl -i localhost:8000/products -H 'Origin: …'", HDR),
       ("화면에서 주문 보내기", "fetch POST", 'fetch("/api/orders", { method, headers, body })', REQ),
       ("서버가 거절한 이유 보여 주기", "data.detail", "if (!res.ok) { setError(data.detail); return; }", RED),
       ("처음 보여 줄 상품 목록 받기", "서버 컴포넌트", 'fetch("http://localhost:8000/products")', MID)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;flex:none;font-size:31px;color:{INK};word-break:keep-all", e(when)) + p(f"width:340px;flex:none;font-family:{MONO};font-size:27px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "개발 중에 Vite 앱에서 API에 요청할 때는 proxy로 같은 출처를 만들어요. 화면과 API의 주소가 다르게 배포한다면 CORSMiddleware에 화면의 출처를 적어요. 허용 헤더가 붙는지는 curl -i에 Origin 헤더를 넣어서 확인해요. 주문은 2강에서 본 fetch POST로 보내고, 서버가 거절하면 detail을 보여 줘요. 처음 보여 줄 상품 목록은 서버 컴포넌트에서 전체 주소로 받아요.")

o = [sec("map")] + H("FastAPI 정리", "1강부터 9강까지 만든 것")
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
         + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", "10강에서는 응답을 받지 못해 다시 보낸 주문도 한 건만 저장되게 만들어요. 11강부터 shop-api로 돌아오고, 13강에서 로그인을 추가해요.") + '</div>')
W("map", o, "1강에서는 파이썬으로 주문을 파일에 저장했고, 2강에서는 클라이언트와 서버가 주고받는 HTTP를 curl로 확인했어요. 3강부터 7강까지 FastAPI로 경로와 쿼리, POST와 BaseModel, 상태 코드와 HTTPException, 상품 CRUD를 차례로 만들었어요. 8강에서는 PostgreSQL에 저장해서 서버를 다시 시작해도 주문이 남게 했고, 9강에서는 이 API를 React와 Next.js 화면에 연결했어요. 10강은 새 폴더에서 진행하고, 주문을 다시 보내도 한 건만 저장되게 해요. 11강부터 shop-api로 돌아와 파일을 나누고 비밀번호를 .env로 옮겨요. 12강에서 테스트를, 13강에서 로그인을 추가해요. 쿠키와 credentials, 배포는 이 강의에서 다루지 않았어요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "CORS로 막힌 화면", "why", "why_log"), ("Lightbulb", CLI, "출처와 CORS 검사", "big", "allow"),
         ("Link", MID, "방법 1: Vite proxy", "proxy_big", "proxy_curl"), ("Settings", SRV, "방법 2: CORSMiddleware", "cors_code", "preflight"),
         ("Search", TEAL, "두 방법 비교", "compare", "compare"), ("PaperPlane", REQ, "주문 보내기", "order_code", "order_cmp"),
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
t.append(f'<p style="position:absolute;left:980px;top:{210 + 4 * 132 + 30}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["map"]}쪽은 오류 메시지 표, 상황별 코드, 1~9강 정리예요.</p>')
# 준비: the two front-end projects are made anew (the React and Next.js lessons' my-cafe and next-cafe stay as they are)
t.append(f'<div style="position:absolute;left:96px;top:868px;width:1728px;height:146px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};padding:16px 30px">'
         + p(f"font-size:24px;line-height:36px;font-weight:700;color:{INK}", "준비: ~/my-cafe와 ~/next-cafe는 그대로 두고, 새 폴더를 만들어 시작 파일을 덮어써요 (전체 명령은 README 실습 1, 6)")
         + "".join(p(f"font-family:{MONO};font-size:21px;line-height:38px;color:{SUB};white-space:pre", e(l)) for l in (
             "npm create vite@latest my-shop -- --template react-ts --no-interactive  →  cp -R shop-start/my-shop/. my-shop/",
             "npx create-next-app@latest next-shop  →  cp -R shop-start/next-shop/. next-shop/")) + "</div>")
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 CORS로 막히는 화면을 만들고, 2파트에서 출처와 허용 헤더로 원인을 찾아요. 3파트와 4파트에서 Vite proxy와 CORSMiddleware로 각각 해결하고, 5파트에서 두 방법을 비교해요. 6파트에서는 주문 버튼을 추가하고, 7파트에서는 Next.js 서버 컴포넌트를 연결해요. 8파트에서는 자주 나는 오류를, 9파트에서는 상품이 바뀌었을 때의 화면을 확인해요. 시작하기 전에 폴더 두 개를 준비해요. React와 Next.js 강의에서 만든 my-cafe와 next-cafe는 고치지 않아요. my-shop과 next-shop을 새로 만들고, 이 강의의 시작 파일을 받아 덮어써요. my-shop을 만든 뒤에는 npm install과 npm install tailwindcss @tailwindcss/vite도 실행해야 해요. my-cafe의 npm run dev가 켜져 있으면 종료하세요. 그대로 두면 Vite가 5173번 대신 다른 포트를 골라서 화면의 출처가 달라져요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "React와 Next.js에 붙이기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
