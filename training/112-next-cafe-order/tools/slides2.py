# Slides of deck 112, part 5 to the end, the table of contents and deck.json. Run through gen.py.
P5, P6, P7, P8 = "5. 상태는 어디에", "6. 비교하기", "7. 오류와 함정", "8. 실제 상황"

# =====================================================================================================================
# Part 5: where each state lives
# =====================================================================================================================
o = [sec("states")] + head(P5, "이 앱의 상태 다섯 가지는 사는 곳이 모두 달라요")
ST = [("메뉴, 가격, 품절", "서버 컴포넌트", "getMenus() · use cache", "가게(/admin), updateTag", SRV),
      ("검색어와 정렬", "URL", "/menu?q=카&sort=…", "손님 입력, router.replace", URLC),
      ("장바구니", "Zustand", "localStorage의 cart", "+ − 버튼, 주문 뒤 clear()", CART),
      ("주문 넣기와 결과", "Server Action", "placeOrder · useActionState", "주문하기 버튼", ACT),
      ("주문 목록과 상태", "TanStack Query", '["orders"] · 5초마다', "서버 파일, 가게의 PATCH", QRY)]
hd = (f'<div style="height:60px;display:flex;flex-direction:row;align-items:center;font-size:24px;font-weight:700;color:{GRAY}">'
      + p("width:380px", "상태") + p("width:700px", "어디에 두었나") + p("flex:1", "누가 바꾸나") + '</div>')
rows_ = []
for k, (s_, where, detail, who, c) in enumerate(ST):
    rows_.append(f'<div{rise(k + 1)}{DIM("st")} style="height:136px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:380px;font-size:32px;font-weight:700;color:{INK}", e(s_))
                 + f'<div style="width:700px;display:flex;flex-direction:column;gap:6px">'
                 + p(f"font-size:32px;font-weight:900;color:{c}", e(where)) + p(f"font-family:{MONO};font-size:22px;color:{SUB}", e(detail)) + '</div>'
                 + p(f"flex:1;font-size:26px;color:{SUB}", e(who)) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + hd + "".join(rows_) + '</div>')
W("states", o, "이 앱에 나온 상태를 한 표로 모았어요. 메뉴와 가격, 품절은 서버의 파일에 있어서 서버 컴포넌트가 getMenus()로 읽고, 가게가 바꾸면 updateTag로 캐시를 새로 해요. 검색어와 정렬은 주소에 둬서 주소를 보내면 같은 화면이 나와요. 장바구니는 이 손님의 브라우저에서만 쓰고 페이지를 옮겨도 남아야 해서 Zustand와 localStorage에 둬요. 주문 넣기는 폼 하나를 보내고 결과만 보여 주면 되니 Server Action과 useActionState로 해요. 주문 목록은 서버에 있고 가게가 바꾸니, 브라우저가 TanStack Query로 계속 새로 받아요.")

o = [sec("where")] + head(P5, "새 상태가 생기면 위에서부터 물어봐요")
QS = [("서버에 있고, 화면을 열어 둔 채 계속 새로 받아야 하나요?", "TanStack Query", QRY), ("서버에 있고, 화면을 열 때 한 번 읽으면 되나요?", "서버 컴포넌트", SRV),
      ("주소를 보내면 같은 화면이 나와야 하나요?", "URL", URLC), ("이 브라우저에서만 쓰고, 페이지를 옮겨도 남아야 하나요?", "Zustand", CART),
      ("폼 하나를 보내고 그 결과만 보여 주나요?", "Server Action", ACT)]
for k, (q, a_, c) in enumerate(QS):
    y = 200 + k * 140
    o.append(f'<div{rise(k + 1)}{DIM("q")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:112px;display:flex;flex-direction:row;align-items:center;gap:28px">'
             + p(f"width:56px;height:56px;flex:none;border-radius:50%;background:{c};color:#FFFFFF;font-size:30px;font-weight:900;line-height:56px;text-align:center", str(k + 1))
             + p(f"width:1000px;font-size:34px;font-weight:700;color:{INK};word-break:keep-all", e(q))
             + p(f"font-size:30px;color:{GRAY}", "예 →")
             + p(f"padding:8px 22px;border-radius:12px;border:3px solid {c};font-size:32px;font-weight:900;color:{c};white-space:nowrap", e(a_)) + '</div>')
o.append(caption(920, "아니오면 다음 질문으로 내려가요. 다섯 번 다 아니면 컴포넌트 안의 useState로 충분해요", 6, SUB, 28))
W("where", o, "새 상태가 생기면 이 질문을 위에서부터 차례로 해 봐요. 처음 예가 나오는 곳에 둬요. 서버에 있는 값은 둘로 나뉘어요. 주문 목록처럼 화면을 열어 둔 채 계속 새로 받아야 하면 TanStack Query예요. 메뉴처럼 화면을 열 때 한 번 읽으면 되면 서버 컴포넌트에서 읽어요. 주소로 공유해야 하면 URL, 이 손님 브라우저에서만 쓰고 페이지를 옮겨도 남아야 하면 Zustand예요. 폼을 보내고 결과만 보여 주면 Server Action과 useActionState예요. 다섯 번 다 아니면, 예를 들어 열고 닫는 메뉴 하나처럼 그 컴포넌트에서만 쓰는 값이면 React 9강에서 배운 useState로 충분해요.")

# =====================================================================================================================
# Part 6: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P6, "placeOrder와 POST /api/orders는 같은 addOrder로 저장해요")
LX, RX, CW = 96, 1004, 820
o.append(p(f"position:absolute;left:{LX}px;top:196px;font-size:30px;font-weight:900;color:{ACT}", "placeOrder (Server Action)"))
o.append(p(f"position:absolute;left:{RX}px;top:196px;font-size:30px;font-weight:900;color:{SRV}", "POST /api/orders (14강 Route Handler)"))
o.append(card(LX, 250, CW, 120, p(f"font-family:{MONO};font-size:24px;color:{INK}", "&lt;form action={formAction}&gt;") + p(f"margin-top:8px;font-size:22px;color:{SUB}", "우리 앱의 폼이 쓰라고 만든 입구, 밖에서도 불려요 · FormData")))
pc = 'curl -i -X POST localhost:3000/api/orders -H "Content-Type: application/json" -d \'{"customer":"바다","items":[{"menuId":4,"qty":1}]}\''
o.append(card(RX, 250, CW, 120, p(f"font-family:{MONO};font-size:17px;line-height:1.45;color:{INK};word-break:break-all", e(pc)) + p(f"margin-top:6px;font-size:22px;color:{SUB}", "fetch, curl, 다른 앱 누구나 · JSON 본문"), 1))
o.append(nbox(560, 420, 800, 110, "같은 모양의 zod → addOrder", SRV, "data/orders.ts (14강)", 2, fs=32))
o.append(arrow(LX + CW / 2, 378, 760, 412, ACT, 2, 4, 16))
o.append(arrow(RX + CW / 2, 378, 1160, 412, SRV, 2, 4, 16))
ok_ = RES["actions"]["post_ok"]["out"].replace("\r", "").split("\n")
bad_ = RES["actions"]["post_bad"]["out"].replace("\r", "").split("\n")
okb = next(l for l in ok_ if l.startswith("{"))
badb = next(l for l in bad_ if l.startswith("{"))
o.append(jcard(LX, 590, CW, "돌려받는 것: state", e(cart_post(1)) + "<br>" + e(cart_post(0)), ACT, rise(3), 20, sub="실패도 200 응답의 값이에요. pending은 useActionState가 줘요"))
o.append(jcard(RX, 590, CW, "돌려받는 것: 응답", f'<b style="color:{OKC}">{e(ok_[0])}</b><br>{e(okb)}<br><b style="color:{ERRC}">{e(bad_[0])}</b><br>{e(badb)}', SRV, rise(3), 18, sub="상태 코드로 성공과 실패를 나눠요. 기다리는 표시는 직접 만들어요"))
W("cmp1", o, "14강에서 만든 POST /api/orders도 주문을 받아요. 둘 다 같은 모양의 zod로 검사하고 같은 addOrder로 저장해요. 다른 점은 부르는 쪽과 돌려받는 모양이에요. placeOrder는 우리 앱의 폼이 쓰라고 만든 입구예요. 주소와 번호를 Next가 정해서 다른 앱이 쓰기에 불편할 뿐, 막힌 것은 아니에요. 11강에서 본 것처럼 번호를 알면 누구나 POST로 부를 수 있어요. 그래서 zod 검사를 API와 똑같이 해요. placeOrder는 FormData를 받아 결과를 state로 돌려줘요. 실패해도 응답은 200이고 값 안의 message와 errors로 알려요. POST /api/orders는 주소가 있어서 fetch, curl, 다른 앱 누구나 JSON으로 부를 수 있고, 201과 400 같은 상태 코드로 성공과 실패를 나눠요. 우리 앱의 주문 폼에는 placeOrder가, 다른 앱이나 키오스크가 주문할 때는 API가 맞아요. 왼쪽 두 값은 4파트에서 브라우저가 실제로 받은 응답이고, 오른쪽 두 응답은 그 curl 명령으로 받은 실제 응답의 첫 줄과 본문이에요(실패 쪽은 items를 []로 보냈어요). 머리글 줄은 뺐어요.")

o = [sec("cmp2")] + head(P6, "useActionState는 폼 결과를, useMutation은 버튼의 요청을 맡아요")
e1 = edn("components/OrderForm.tsx", [(13, 13), None, (36, 36), None, (57, 57)], 96, 196, 1728, 22, tid="e1")
e2 = edn("components/OrderAdmin.tsx", [(13, 16), None, (33, 34)], 96, e1.top + e1.h + 20, 1728, 22, tid="e2")
o.append(e1.html())
o.append(f'<div{rise(1)}>{e2.html()}</div>')
o.append(e1.under(1, 0, "pending", ACT))
o.append(e1.under(1, row_of(e1, 57), "pending", ACT))
o.append(e2.under(2, row_of(e2, 33), "mutation.isPending", QRY))
o.append(e2.under(2, row_of(e2, 15), "invalidateQueries", QRY))
CT = [("보내는 것", "form의 FormData → placeOrder", "mutate(id) → fetch PATCH"),
      ("끝난 뒤", "돌려준 값이 state가 돼요", "onSuccess에서 invalidateQueries")]
ty = e2.top + e2.h + 30
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{ty}px;width:1728px;height:44px;display:flex;flex-direction:row;align-items:center">'
         + p("width:240px", "") + p(f"width:744px;font-size:26px;font-weight:900;color:{ACT}", "OrderForm (19강)") + p(f"flex:1;font-size:26px;font-weight:900;color:{QRY}", "OrderAdmin (18강)") + '</div>')
for k, (a_, b_, c_) in enumerate(CT):
    o.append(f'<div{rise(3)}{DELAY(k * 70)} style="position:absolute;left:96px;top:{ty + 50 + k * 76}px;width:1728px;height:76px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:240px;font-size:26px;font-weight:700;color:{GRAY}", e(a_))
             + p(f"width:744px;font-family:{MONO if k == 0 else SANS};font-size:25px;color:{ACT}", e(b_))
             + p(f"flex:1;font-family:{MONO if k == 0 else SANS};font-size:25px;color:{QRY}", e(c_)) + '</div>')
W("cmp2", o, "주문하기와 완료로 바꾸기는 둘 다 서버의 값을 바꾸는 버튼이에요. 주문은 폼이라서 useActionState를 썼어요. 폼의 FormData가 그대로 Server Action으로 가고, 결과가 state로 와서 화면이 다시 그려져요. 완료로 바꾸기는 목록의 버튼이고, 목록 자체가 TanStack Query의 [\"orders\"]에 있어서 useMutation을 썼어요. 끝나면 invalidateQueries로 목록을 다시 받아요. 기다리는 표시는 pending과 mutation.isPending으로 이름만 달라요. 폼 하나를 보내고 결과 문구 하나를 보여 줄 때는 useActionState가, 목록이 이미 TanStack Query에 있을 때는 useMutation이 잘 맞아요." + FOLD)

# =====================================================================================================================
# Part 7: errors and traps
# =====================================================================================================================


def build_rows(name, keep_from, keep_to, drop=()):
    ls = RES["builds"][name]["out"].split("\n")
    a = next(i for i, l in enumerate(ls) if keep_from in l)
    b = next(i for i, l in enumerate(ls) if keep_to in l and i >= a) + 1
    return [l for l in ls[a:b] if not any(d in l for d in drop)]


o = [sec("er1")] + head(P7, "\"use server\"를 빠뜨리면 data 파일까지 브라우저 코드가 돼요")
et = Ed(96, 196, 900, RES["trapNoUseServer"].split("\n")[:2], fname="actions.ts", fs=24, path="next-cafe › app › cart › actions.ts")
o.append(et.html())
o.append(tag(96, et.top + et.h + 34, "맨 위의 \"use server\";가 없어요", ERRC, None, 26, lead=False))
L1 = build_rows("noUseServer", "> Build error", "Error: It is not allowed")
L2 = build_rows("noUseServer", "Client Component Browser:", "./components/OrderForm.tsx [Client Component Browser]")
rows = out_rows(L1, "npm run build") + [("dim", "  …")] + out_rows(L2)
TW = 1728
tt, tth, ttl = term(96, 420, TW, trunc(rows, TW, 20), 20, "next-cafe · npm run build", tid="t-er1")
o.append(f'<div{rise(1)}>{tt}</div>')
o.append(shake(2, "t-er1"))
ix = next(i for i, (k, l) in enumerate(rows) if "./data/orders.ts [Client" in l)
o.append(tint(3, 120, ttl(ix) - 15, 720, 30, ERRC, 0.35))
o.append(tint(3, 120, ttl(ix + 1) - 15, 720, 30, ERRC, 0.35))
o.append(tag(900, ttl(ix) + 15, "OrderForm이 부른 actions.ts와 그 아래 data 파일까지 브라우저용이 됐어요", ERRC, 3, 24, w=900))
other = [l for l in RES["builds"]["noUseServer"]["out"].split("\n") if l.startswith("Error:")]
o.append(caption(948, "같은 build에 cacheLife, cacheTag, node:fs/promises 오류도 나와요. 맨 위에 \"use server\";를 적으면 모두 사라져요", 4, SUB, 26))
W("er1", o, "actions.ts 맨 위의 \"use server\"를 빠뜨리고 build하면 4개 오류로 멈춰요. 첫 오류는 엉뚱하게 data/menus.ts의 \"use cache\"를 가리켜요. Import traces의 Client Component Browser를 읽으면 까닭이 보여요. \"use client\"인 OrderForm이 actions.ts를 불렀고, \"use server\"가 없으니 actions.ts는 평범한 모듈로 브라우저 코드에 묶여요. 그 아래 data/orders.ts와 data/menus.ts까지 브라우저로 따라가서, 서버에서만 되는 use cache, cacheLife, 파일 읽기가 모두 오류가 돼요. 오류가 가리키는 파일이 아니라 맨 아래 트레이스의 시작점 actions.ts를 고쳐요." + TERM + " 출력의 일부는 …로 줄였어요.")

o = [sec("er2")] + head(P7, "\"use server\" 파일에서는 async 함수만 export할 수 있어요")
src2 = RES["trapSync"].split("\n")
i29 = next(i for i, l in enumerate(src2) if l.startswith("export function emptyState"))
es2 = Ed(96, 196, 900, src2[i29:i29 + 3], fname="actions.ts", fs=24, start=i29 + 1, path="next-cafe › app › cart › actions.ts", squig={0: "emptyState"})
o.append(es2.html())
M2 = build_rows("syncExport", "> Build error", "31 |")
rows2 = out_rows(M2, "npm run build")
t2, t2h, t2l = term(96, 420, 1728, trunc(rows2, 1728, 22), 22, "next-cafe · npm run build")
o.append(f'<div{rise(1)}>{t2}</div>')
i_ = next(i for i, (k, l) in enumerate(rows2) if "must be async" in l)
o.append(underline(2, 120 + tw("Error: ", 22), 120 + tw("Error: Server Actions must be async functions.", 22), t2l(i_) + 16, ERRC, 5))
o.append(card(1030, 196, 794, 230, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "export한 함수는 모두 브라우저에서 부를 수 있는 Server Action이 돼요")
         + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "처음 값은 OrderForm 안에 두고, 이 파일은 async 함수와 type만 export해요"), 3, OKC))
W("er2", o, "처음 값 { message: \"\" }을 돌려주는 함수를 actions.ts에 만들어 export했더니 build가 Server Actions must be async functions.로 멈췄어요. \"use server\" 파일에서 export한 함수는 모두 브라우저가 부를 수 있는 Server Action이 되고, Server Action은 async여야 해요. 그래서 이 파일에서는 async 함수와 type만 export해요. 처음 값은 지금 코드처럼 OrderForm 안의 initialState 상수로 둬요. type은 실행되는 코드가 아니라서 export해도 괜찮아요." + TERM + " 같은 build의 나머지 두 오류는 같은 까닭으로 OrderForm의 import가 실패한 줄이라 뺐어요.")

o = [sec("er3")] + head(P7, "숨은 칸에 배열을 그대로 넣으면 타입 검사에서 막혀요")
src3 = RES["trapArray"].split("\n")
i40 = next(i for i, l in enumerate(src3) if "value={items.map" in l)
ea3 = Ed(96, 196, 1100, src3[i40 - 3:i40 + 2], fname="OrderForm.tsx", fs=22, start=i40 - 2, path="next-cafe › components › OrderForm.tsx", squig={3: "value"})
o.append(ea3.html())
M3 = build_rows("array", "Running TypeScript", "Failed to type check")
rows3 = out_rows(M3, "npm run build")
t3, t3h, t3l = term(96, 470, 1100, trunc(rows3, 1100, 19), 19, "next-cafe · npm run build")
o.append(f'<div{rise(1)}>{t3}</div>')
o.append(p(f"position:absolute;left:1250px;top:196px;width:574px;font-size:26px;font-weight:700;color:{ERRC};line-height:1.45;word-break:keep-all", "String(배열)로 감싸 넘기면 build는 되지만", fade(2)))
CT0 = 90   # crop top, css px
sx, sxh = shot_img(1250, 290, 574, "cart_objobj", (0, CT0 * 2, 1120, 940), rise(2))
o.append(sx)
ro = R("cart_objobj", "p", "장바구니 내용을")
s_ = 574 / 560
o.append(underline(3, 1250 + ro[0] * s_, 1250 + (ro[0] + 200) * s_, 290 + (ro[1] - CT0 + ro[3]) * s_ + 4, ERRC, 5))
o.append(tag(1250, 290 + sxh + 44, "숨은 칸 value가 \"[object Object]\"예요", ERRC, 3, 24, lead=False))
o.append(tag(1250, 290 + sxh + 94, "JSON.stringify(...)로 감싸요", OKC, 4, 26, lead=False))
W("er3", o, "숨은 칸 value에 배열을 그대로 넣으면 npm run build의 타입 검사에서 error TS2322로 멈춰요. input의 value는 글자, 숫자, 글자 배열만 받아요. 타입 오류를 없애려고 String(...)으로 감싸면 build는 지나가지만, 객체 배열을 글자로 바꾸면 \"[object Object]\"가 돼요. 이 글자는 JSON이 아니라서 readItems가 null을 돌려주고, 손님 화면에는 장바구니 내용을 읽지 못했어요가 떠요. 담은 내용을 그대로 실으려면 JSON.stringify(...)로 감싸요." + TERM + SHOT + " 오른쪽 화면은 value를 String(...)으로 바꿔 dev로 띄우고 아메리카노 1잔을 하늘 이름으로 주문한 실제 캡처예요.")

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P8, "담아 둔 사이에 모카가 품절되면 주문이 거절되고 장바구니는 남아요")
am, amh = shot_img(96, 250, 760, "admin_mocha", (0, 640, 1120, 1080))
o.append(p(f"position:absolute;left:96px;top:196px;font-size:26px;font-weight:700;color:{SRV}", "가게: /admin에서 모카를 품절로(13강)"))
o.append(am)
rmo = R("admin_mocha", "button", "품절", 1)
s_ = 760 / 1120
o.append(ring(1, 96 + rmo[0] * 2 * s_ - 12, 250 + (rmo[1] * 2 - 640) * s_ - 10, rmo[2] * 2 * s_ + 24, rmo[3] * 2 * s_ + 20, ERRC, 5))
bm = Browser(1064, 250, 760, "cart_mocha_err", url="localhost:3000/cart", h_css=480)
o.append(p(f"position:absolute;left:1064px;top:196px;font-size:26px;font-weight:700;color:{CART}", "손님: 모카 1잔을 담아 둔 채 주문", fade(2)))
bm.attrs = rise(2)
o.append(bm.html())
rme = R("cart_mocha_err", "p", "모카는 지금")
x_, y_, w_, h_ = bm.rect(rme, 4)
o.append(underline(3, x_, x_ + 140 * bm.s, y_ + h_, ERRC, 5))
rnv = R("cart_mocha_err", "a", "장바구니")
x_, y_, w_, h_ = bm.rect(rnv, 6)
o.append(ring(4, x_, y_, w_, h_, CART, 5))
o.append(tag(96, 250 + amh + 50, "장바구니는 브라우저에 있어서 품절을 몰라요", CART, 4, 26, lead=False))
o.append(tag(96, 250 + amh + 100, "addOrder가 새로 읽은 메뉴에서 품절을 봐요", SRV, 4, 26, lead=False))
o.append(tag(96, 250 + amh + 150, "orderId가 없으니 1잔이 남아요. 빼기 버튼을 달아 모카만 빼요", ERRC, 4, 26, lead=False))
W("rt1", o, "하늘이 모카 1잔을 담아 두었어요. 그 사이에 가게가 /admin에서 모카를 품절로 바꿨어요(13강의 toggleSoldOut과 updateTag(\"menus\")). 장바구니는 하늘 브라우저에 있으니 모카가 그대로 남아 있어요. 그대로 주문하면 addOrder가 getMenus()로 새로 읽은 메뉴에서 품절을 보고 OrderError를 던지고, placeOrder가 모카는 지금 품절이에요를 돌려줘요. orderId가 없으니 장바구니는 비지 않아요. 지금 /cart에는 비우기만 있으니, CartList의 줄마다 store의 remove를 부르는 빼기 버튼을 달아요. 그러면 모카만 빼고 다시 주문할 수 있어요. 품절 검사를 브라우저의 카드에만 맡겼다면 이 주문이 그대로 들어갔을 거예요." + SHOT)

o = [sec("rt2")] + head(P8, "숨은 칸의 가격을 100원으로 고쳐 보내도 4500원으로 저장돼요")
tb = json.loads(RES["tamperBefore"])
ts = RES["tamperSent"]
el = ['<input type="hidden" value="' + ts + '" name="items">']
o.append(p(f"position:absolute;left:96px;top:196px;font-size:26px;font-weight:700;color:{ERRC}", "Elements에서 value를 고쳤어요"))
dv = devtools(96, 244, 1728, "Elements", ["  " + ehtml(el[0]).replace("price", f'<span{MARK(1)} style="background:rgba(163,49,49,.18);border-radius:4px">price</span>', 1)], 22)
o.append(dv)
btd = Browser(96, 420, 720, "cart_tamper_done", url="localhost:3000/cart", h_css=300, attrs=rise(2))
o.append(btd.html())
o.append(p(f"position:absolute;left:96px;top:{420 + btd.h + 20}px;font-size:24px;color:{SUB}", "바다 이름으로 주문하기", fade(2)))
saved = RES["ordersAfter2"].rstrip("\n").split("\n")
a_ = max(i for i, l in enumerate(saved) if '"id": 2' in l)
part = saved[a_ - 1:a_ + 15]
ej = Ed(900, 420, 924, part, fname="orders.json", fs=20, start=a_, path="next-cafe › data › orders.json", attrs=rise(3))
o.append(ej.html())
ip = next(i for i, l in enumerate(part) if '"price"' in l)
it = next(i for i, l in enumerate(part) if '"total"' in l)
o.append(ej.tint(4, ip, 1, OKC, 0.30))
o.append(ej.tint(4, it, 1, OKC, 0.30))
o.append(tag(ej.left + ej.w - 300, ej.cy(it), "200원이 아니라 9000원", OKC, 4, 24, lead=False))
W("rt2", o, "바다가 아메리카노 2잔을 담고 개발자 도구의 Elements에서 숨은 칸 value에 이름과 \"price\":100을 더해 보냈어요. 화면에는 2번 주문을 받았어요가 나와요. 그런데 data/orders.json에 저장된 2번 주문의 가격은 4500원, 합계는 9000원이에요. zod가 모르는 칸을 버리고 addOrder가 메뉴에서 가격을 다시 채웠기 때문이에요. 숨은 칸에 가격을 실어 그대로 믿었다면 200원짜리 주문이 들어갔을 거예요." + SHOT + DEVT + " 값은 같은 화면에서 숨은 칸의 value를 바꾼 뒤 실제로 보내 저장된 결과예요.")

o = [sec("rt3")] + head(P8, "Vercel에서는 data/orders.json에 주문을 쓸 수 없어요")
o.append(nbox(96, 220, 820, 170, "내 컴퓨터 · npm run dev", OR, "data/orders.json 읽고 쓰기", None, fs=34, sfs=24))
o.append(nbox(1004, 220, 820, 170, "Vercel (10강)", PUR, "배포한 파일은 고쳐 쓸 수 없어요", 1, fs=34, sfs=24, subc=ERRC))
o.append(arrow(924, 305, 994, 305, GRAY, 1, 4, 16))
ORF = [l for l in F("data/orders.ts") if l.startswith("export ")]
MNF = [l for l in F("data/menus.ts") if l.startswith("export async")]
names = [re.match(r"export (?:async )?(?:function|class|type) (\w+)", l).group(1) for l in ORF + MNF]
fn = [n for n in names if n[0].islower()]
o.append(p(f"position:absolute;left:96px;top:450px;font-size:30px;font-weight:900;color:{SRV}", "그대로 두는 것: data 파일의 함수 이름", fade(2)))
for k, n in enumerate(fn):
    o.append(chip(96 + (k % 4) * 430, 510 + (k // 4) * 80, n + "()", SRV, rise(2) + DELAY(k * 50), 28))
o.append(p(f"position:absolute;left:96px;top:700px;font-size:30px;font-weight:900;color:{ACT}", "그대로 쓰는 것: placeOrder, OrderForm, /api/orders", fade(3)))
o.append(p(f"position:absolute;left:96px;top:770px;width:1728px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "함수 안쪽만 파일 읽기에서 Supabase 데이터베이스 묻기로 바꿔요. 부르는 쪽은 이름만 알면 돼요", fade(3)))
W("rt3", o, "지금 주문은 data/orders.json 파일에 적혀요. 10강처럼 Vercel에 올리면 메뉴는 열리지만 주문은 저장되지 않아요. Vercel 서버에서는 배포한 프로젝트의 파일을 고쳐 쓸 수 없기 때문이에요. 품절 바꾸기와 메뉴 추가도 같은 까닭으로 저장되지 않아요. 다음 챕터에서는 Supabase 데이터베이스로 옮겨요. 이때 data/orders.ts와 data/menus.ts의 함수 이름은 그대로 두고 함수 안쪽만 바꿔요. placeOrder, OrderForm, /api/orders는 이름만 알고 부르니 고치지 않아도 돼요. 아래 이름은 지금 두 파일이 export하는 실제 함수 이름이에요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("not allowed to define inline \"use cache\"…", "actions.ts에 \"use server\"가 없어요", "1줄에 \"use server\";"),
      ("Server Actions must be async functions.", "async가 아닌 함수를 export", "OrderForm 안으로 옮겨요"),
      ("error TS2322 … readonly string[]", "숨은 칸에 배열 그대로", "JSON.stringify(...)"),
      ("장바구니 내용을 읽지 못했어요", "items가 JSON 배열이 아니에요", "JSON.stringify(...)"),
      ("장바구니가 비어 있어요 · 이름을 적어 주세요", "zod 검사에 걸렸어요", "담고 오기, 이름 적기"),
      ("모카는 지금 품절이에요", "담아 둔 메뉴가 품절", "빼기를 누르고 다시 주문"),
      ("주문했는데 장바구니가 그대로", "sendOrder가 clear()를 안 불러요", "orderId가 있으면 clear()")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;font-family:{MONO};font-size:22px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:520px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "주문 앱을 만들다 막히면 이 표를 봐요. 왼쪽 메시지를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 셋은 7파트의 build 오류이고, 아래 넷은 손님 화면에 빨간 글자로 나오는 문구예요. /orders에 새 주문이 바로 안 보이면 5초 기다려요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("폼으로 서버의 값을 바꿔요", "Server Action", "\"use server\" 파일의 async 함수", ACT),
       ("보낸 결과와 기다리는 중을 보여 줘요", "useActionState", "[state, formAction, pending]", ACT),
       ("브라우저의 배열을 폼에 실어요", "숨은 칸 + JSON.stringify", "서버에서 JSON.parse와 zod", ACT),
       ("가격과 품절은 서버가 정해요", "addOrder가 메뉴에서 다시 읽기", "번호와 잔 수만 받아요", SRV),
       ("성공한 뒤 브라우저 상태를 정리해요", "orderId를 보고 비워요", "sendOrder 안에서 clear()", CART),
       ("새 상태를 둘 곳을 골라요", "질문 다섯 개", "Query, 서버, URL, Zustand, Action", INK)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:640px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:560px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:22px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 만든 것을 언제 쓰는지로 정리해요. 폼으로 서버의 값을 바꿀 때는 \"use server\" 파일의 async 함수, 결과와 기다리는 중은 useActionState예요. 브라우저에 있는 배열은 JSON.stringify로 숨은 칸에 싣고 서버에서 JSON.parse와 zod로 되돌려요. 가격과 품절은 손님이 보낸 값이 아니라 서버가 메뉴에서 다시 읽어요. 성공한 뒤 브라우저 상태는 답을 받은 sendOrder가 orderId를 보고 정리해요. 다음 챕터에서는 data 파일의 안쪽을 Supabase 데이터베이스로 바꿔서 Vercel에서도 주문이 저장되게 해요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "주문 한 번에 지나가는 코드")
CA = [("actions.ts", "\"use server\";\nexport async function placeOrder(prevState, formData)\n  OrderSchema.safeParse({ customer, items: readItems(formData) })\n  await addOrder(customer, items) → { message, orderId }"),
      ("OrderForm.tsx", "const [state, formAction, pending] =\n  useActionState(sendOrder, initialState);\n<input type=\"hidden\" name=\"items\" value={JSON.stringify(…)} />\nsendOrder: placeOrder → orderId가 있으면 clear()")]
CB = [("확인", "npm run dev → /menu → /cart → /orders\ncurl -s localhost:3000/api/orders\necho \"[]\" > data/orders.json"),
      ("하지 않기", "숨은 칸에 가격 싣고 믿기\nactions.ts에서 async 아닌 함수 export\n\"use server\" 빠뜨리기")]


def sheet(x, title, color, rows, w=840, lw=200):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 60 + 36 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:{lw}px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{SANS if a_ == '하지 않기' else MONO};font-size:{22 if a_ == '하지 않기' else 20}px;line-height:36px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "새로 쓴 두 파일", ACT, CA, 1060)
o += sheet(1210, "확인과 함정", SRV, CB, 614, 140)
W("cheatsheet", o, "주문 한 번에 지나가는 코드를 한 장에 모았어요. 왼쪽은 새로 쓴 두 파일의 뼈대예요. 오른쪽 위는 확인할 때 쓰는 명령이에요. 연습한 주문을 지우려면 data/orders.json을 []로 되돌려요. 오른쪽 아래는 하지 말아야 할 세 가지예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "pieces", "big"), ("Play", ACT, "가장 작은 예제", "min1", "min3"), ("Search", ACT, "하나씩 보기", "hidden", "clear"),
         ("PaperPlane", OKC, "한 흐름으로 따라가기", "f1", "f6"), ("Database", SRV, "상태는 어디에", "states", "where"), ("Activity", OR, "비교하기", "cmp1", "cmp2"),
         ("Warning", RED, "오류와 함정", "er1", "er3"), ("Star", QRY, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "pieces", "nocart", "big", "min1", "min2", "min3", "hidden", "parse", "addorder", "refill", "soldout", "clear",
        "f1", "f2", "f3", "f4", "f5", "f6", "states", "where", "cmp1", "cmp2", "er1", "er2", "er3", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 160
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:900px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 11~18강에서 만든 조각과 주문 버튼이 없는 장바구니, 큰 그림이에요. 2파트는 새 파일 두 개를 쓰고 첫 주문을 넣어요. 3파트는 숨은 칸, JSON.parse와 zod, addOrder, 서버가 가격을 다시 채우는 까닭, 품절 문구, 장바구니 비우기를 하나씩 봐요. 4파트는 손님이 되어 검색부터 가게의 완료까지 브라우저로 따라가요. 5파트는 상태 다섯 가지를 어디에 두었는지 정리하고, 6파트는 Route Handler와 useMutation과 비교해요. 7파트는 자주 나는 오류 셋, 8파트는 품절, 가격을 고친 주문, Vercel에 올릴 때의 문제예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T05:00:00Z"}, "lists": "js", "title": "미니 프로젝트: 카페 주문 앱", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
