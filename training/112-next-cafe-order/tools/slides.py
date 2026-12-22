# Slides of deck 112, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 한 흐름으로 따라가기"
DEVLOG = RES["devLog"]
POSTS = [l for l in DEVLOG.split("\n") if l.startswith(" POST /cart") or l.startswith("  └─ ƒ placeOrder")]

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 19강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">미니 프로젝트:<br>카페 주문 앱</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">11~18강에서 만든 조각을<br>손님 한 명의 주문 흐름으로 이어요</p>']
CV = [("검색", "#7FD3DA", "?q=카"), ("담기", "#F0B860", "Zustand"), ("주문", "#B9A6F2", "placeOrder"), ("현황", "#E59AC0", "5초마다"), ("완료", "#E59AC0", "PATCH")]
for k, (t, c, sub) in enumerate(CV):
    cov.append(nbox(1290, 150 + k * 160, 420, 120, t, c, sub, 2 + k, fs=34, fill="#252C3A", subc="#C9D2E3"))
for k in range(4):
    cov.append(arrow(1500, 150 + k * 160 + 126, 1500, 150 + (k + 1) * 160 - 8, "#E79A2C", 3 + k, 4, 14))
W("cover", cov, "11강부터 18강까지 기능을 하나씩 만들었어요. 오늘은 새 파일 두 개로 그 조각들을 손님 한 명의 흐름으로 이어요. 손님이 메뉴를 검색하고, 장바구니에 담고, 주문하고, 주문 현황을 보고, 가게가 완료로 바꾸는 데까지예요. 끝에는 메뉴, 검색어, 장바구니, 주문 결과, 주문 목록을 각각 어디에 두었는지 한 표로 정리해요. 이 덱은 수업 내용을 복습하도록 정리했어요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, zod 4.6.7, zustand 5.1.0, @tanstack/react-query 5.108.7, Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("pieces")] + head(P1, "11강부터 18강까지 만든 조각이 주문 버튼 하나 앞에서 끊겨요")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:28px;font-weight:900;color:{INK}", "손님 화면"))
FL = [("검색", "/menu?q=카", "15강 · URL", URLC), ("담기", "− 2잔 +", "16강 · Zustand", CART), ("주문", "아직 없어요", "", ERRC),
      ("현황", "/orders", "17강 · useQuery", QRY), ("완료", "/admin/orders", "18강 · useMutation", QRY)]
FX = [96 + k * 352 for k in range(5)]
for k, (t, s, ch, c) in enumerate(FL):
    gap = k == 2
    o.append(nbox(FX[k], 250, 312, 170, t, c, s, None, tid="gap" if gap else None, fs=36, dash=gap, sfs=24, fill="#FFF4F4" if gap else "#FFFFFF"))
    o.append(p(f"position:absolute;left:{FX[k]}px;top:436px;width:312px;text-align:center;font-family:{MONO};font-size:22px;font-weight:700;color:{c}", ch))
for k in range(4):
    o.append(arrow(FX[k] + 318, 335, FX[k + 1] - 8, 335, ERRC if k in (1, 2) else GRAY, None, 4, 16, dash=k in (1, 2)))
o.append(p(f"position:absolute;left:96px;top:540px;font-size:28px;font-weight:900;color:{INK}", "가게와 서버", fade(1)))
SH = [("11강", "메뉴 추가", "Server Action", ACT, "s104"), ("12강", "오류 문구", "useActionState · zod", ACT, "s105"),
      ("13강", "품절 바로 바꾸기", "useOptimistic", ACT, "s106"), ("14강", "주문 API", "addOrder · POST", SRV, "s107")]
SX = [96 + k * 440 for k in range(4)]
for k, (n, t, s, c, tid) in enumerate(SH):
    o.append(f'<div id="{tid}"{rise(1)}{DELAY(k * 80)} style="position:absolute;left:{SX[k]}px;top:590px;width:400px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c};padding:18px 26px">'
             + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{c}", n)
             + p(f"margin-top:4px;font-size:32px;font-weight:900;color:{INK};white-space:nowrap", t)
             + p(f"margin-top:4px;font-family:{MONO};font-size:21px;color:{SUB};white-space:nowrap", s) + '</div>')
o.append(pulse(2, "gap"))
o.append(arrow(SX[1] + 200, 584, FX[2] + 100, 428, ACT, 3, 5, 18, wipe=True))
o.append(arrow(SX[3] + 120, 584, FX[2] + 212, 428, SRV, 3, 5, 18, wipe=True))
o.append(caption(800, "주문 칸을 채울 재료는 이미 있어요. 12강의 Server Action과 useActionState, 14강의 addOrder예요", 3, SUB, 30))
W("pieces", o, "지금까지 만든 것을 손님의 순서대로 놓아 봐요. 검색은 15강에서 URL로, 담기는 16강에서 Zustand로, 주문 현황은 17강에서 useQuery로, 완료로 바꾸기는 18강에서 useMutation으로 만들었어요. 그런데 담기와 현황 사이의 주문 칸이 비어 있어요. 장바구니에 담은 커피를 서버로 보낼 길이 없어요. 아래 줄은 가게와 서버 쪽에서 만든 것이에요. 11강과 12강에서 폼을 Server Action으로 보내고 useActionState로 결과를 받았고, 14강에서 addOrder로 주문을 파일에 저장했어요. 오늘은 이 재료로 빈 칸을 채워요.")

o = [sec("nocart")] + head(P1, "장바구니에 3잔을 담았는데 주문할 버튼이 없어요")
bc = Browser(96, 240, 700, "cart111", url="localhost:3000/cart", h_css=560)
o.append(p(f"position:absolute;left:96px;top:196px;font-size:24px;font-weight:700;color:{GRAY}", "18강 끝 모양"))
o.append(bc.html())
gx, gy = bc.pt(40, 384)
o.append(outline(1, gx, gy, 480 * bc.s, 120 * bc.s, ERRC, 4, 14, dash=True))
o.append(tag(830, gy + 60 * bc.s, "여기에 주문하기가 와야 해요", ERRC, 1, 28))
o.append(p(f"position:absolute;left:1000px;top:250px;font-size:28px;font-weight:900;color:{CART}", "이 장바구니는 어디에 있나요?", fade(2)))
cart_val = SP["cart111"]["cart"]
cj = json.loads(cart_val)
lsrows = [f'<span style="color:#5F6368">Key</span>  <span style="color:#1F1F1F;font-weight:700">cart</span>',
          '<span style="color:#5F6368">Value</span>'] + [e(json.dumps(i, ensure_ascii=False, separators=(",", ":"))) for i in cj["state"]["items"]]
o.append(devtools(1000, 310, 824, "Application", lsrows, 19, rise(2)))
o.append(tag(1000, 640, "손님 브라우저의 localStorage에만 있어요(16강)", CART, 3, 26, lead=False))
o.append(tag(1000, 690, "서버는 이 장바구니를 몰라요", CART, 3, 26, lead=False))
o.append(caption(880, "서버로 보내려면 폼에 실어야 해요. 그 폼과 받는 함수를 오늘 만들어요", 4, INK, 30, x=1000, w=824))
W("nocart", o, "18강까지 만든 앱에서 아메리카노 2잔과 모카 1잔을 담고 장바구니로 왔어요. 목록과 합계까지 나오고 비우기 버튼으로 끝나요. 주문하기 버튼이 없어요. 장바구니는 16강에서 만든 Zustand 저장소예요. 손님 브라우저의 메모리와 localStorage의 cart 칸에 있어서 서버는 이 내용을 몰라요. 그래서 서버로 보내려면 폼에 실어서 보내야 해요. 오늘 그 폼(OrderForm)과 폼을 받는 Server Action(placeOrder)을 만들어요." + SHOT + " 오른쪽 Application 칸은 같은 화면의 localStorage 값(cart)을 옮겨 그린 그림이에요.")

# big picture
o = [sec("big")] + head(P1, "손님 한 명의 흐름에 새 파일 두 개를 끼워 넣어요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{INK}", "브라우저"))
o.append(p(f"position:absolute;left:1180px;top:196px;font-size:28px;font-weight:900;color:{SRV}", "Next 서버"))
BR = [("/menu?q=카", "검색어는 주소에 · 15강", URLC), ("− 2잔 +", "장바구니는 브라우저에만 · 16강", CART), ("/cart · OrderForm", "새 파일 · useActionState", ACT),
      ("/orders", "5초마다 받기 · 17강", QRY), ("/admin/orders", "완료로 바꾸기 · 18강", QRY)]
SV = [("menu/page.tsx", "getMenus()로 읽고 q로 거르기", SRV), None, ("cart/actions.ts · placeOrder", "새 파일 · zod, addOrder → data/orders.json", ACT),
      ("GET /api/orders", "getOrders()", SRV), ("PATCH /api/orders/1", "updateOrderStatus()", SRV)]
YS = [250, 395, 540, 700, 845]
for k in range(5):
    t, s, c = BR[k]
    o.append(nbox(96, YS[k], 600, 118, t, c, s, 1 if k < 2 else (2 if k == 2 else 4), tid=f"b{k}", fs=30, sfs=21, dash=False))
    if SV[k]:
        t2, s2, c2 = SV[k]
        o.append(nbox(1180, YS[k], 644, 118, t2, c2, s2, 1 if k < 2 else (2 if k == 2 else 4), tid=f"v{k}", fs=30, sfs=21))
        if k != 2:
            o.append(arrow(704, YS[k] + 59, 1170, YS[k] + 59, c, 1 if k < 2 else 4, 4, 16))
o.append(arrow(704, YS[2] + 40, 1170, YS[2] + 40, ACT, 2, 5, 18))
o.append(label(937, YS[2] + 18, "FormData", ACT, 2, 22))
o.append(arrow(1170, YS[2] + 84, 704, YS[2] + 84, OKC, 3, 5, 18, dash=True))
o.append(label(937, YS[2] + 108, "{ message, orderId }", OKC, 3, 22))
o.append(svgpath("big-p", f"M400,{YS[1] + 59} L400,{YS[2] + 40} L1130,{YS[2] + 40}"))
o.append(dot(1130, YS[2] + 40, "주문", ACT, PATH(3, "big-p", 1800), 22))
o.append(outline(5, 80, YS[2] - 14, 632, 146, ACT, 4, 20, dash=True))
o.append(outline(5, 1164, YS[2] - 14, 676, 146, ACT, 4, 20, dash=True))
o.append(tag(96, 1000, "보라 점선 두 칸만 새로 써요", ACT, 5, 26, lead=False))
W("big", o, "오늘의 큰 그림이에요. 왼쪽은 손님 브라우저, 오른쪽은 Next 서버예요. 검색어는 주소의 q에 있고, 서버 컴포넌트가 그 값으로 메뉴를 걸러요. 장바구니는 브라우저에만 있어요. 주문하기를 누르면 OrderForm이 장바구니를 FormData에 실어 placeOrder로 보내고, placeOrder는 검사한 뒤 addOrder로 data/orders.json에 한 줄 더해요. 결과는 message와 orderId로 돌아와요. 주문 현황은 17강의 useQuery가 5초마다 받고, 가게는 18강의 useMutation으로 완료로 바꿔요. 새로 쓰는 파일은 보라 점선 두 칸, app/cart/actions.ts와 components/OrderForm.tsx뿐이에요. app/cart/page.tsx에는 OrderForm을 불러오는 두 줄만 더해요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "app/cart/actions.ts: 폼을 받아 검사하고 addOrder로 저장해요")
ea = edn("app/cart/actions.ts", [(1, 1), None, (37, 57), None, (64, 64)], 96, 192, 1180, 19, tid="ea")
o.append(ea.html())
TX = 1310
o.append(ea.lsp(1, row_of(ea, 1)))
o.append(tag(TX, ea.cy(row_of(ea, 1)), "이 파일의 함수는 서버에서만 실행돼요(11강)", ACT, 1, 24, w=520))
o.append(ea.lsp(2, row_of(ea, 41), 5))
o.append(tag(TX, ea.cy(row_of(ea, 43)), "이름과 장바구니를 꺼내 zod로 검사해요", INK, 2, 24, w=520))
o.append(ea.lsp(3, row_of(ea, 47), 7))
o.append(tag(TX, ea.cy(row_of(ea, 50)), "틀리면 문구와 칸별 오류를 돌려줘요", ERRC, 3, 24, w=520))
o.append(ea.lsp(4, row_of(ea, 55), 3))
o.append(tag(TX, ea.cy(row_of(ea, 56)), "맞으면 addOrder로 저장하고 주문 번호를 돌려줘요", OKC, 4, 24, w=520))
o.append(lspot_off(5))
W("min1", o, "첫 파일은 app/cart/actions.ts예요. 맨 위 \"use server\"가 이 파일의 함수를 서버에서만 실행하게 해요. 11강에서 메뉴 추가에 쓴 방법과 같아요. placeOrder는 12강의 createMenu처럼 앞의 결과(prevState)와 FormData를 받아요. 먼저 이름(customer)과 장바구니(items)를 꺼내 zod로 검사해요. 틀리면 손님에게 보일 문구와 칸별 오류를 돌려줘요. 맞으면 14강에서 만든 addOrder로 저장하고 주문 번호를 돌려줘요. 접어 둔 18~35줄의 zod 모양과 readItems, 58~63줄의 catch는 3파트에서 하나씩 봐요." + FOLD)

o = [sec("min2")] + head(P2, "OrderForm.tsx: useActionState로 placeOrder를 폼에 연결해요")
eo = edn("components/OrderForm.tsx", [(1, 1), None, (10, 13), None, (35, 36), None, (56, 61), None, (65, 67)], 96, 192, 1180, 21, tid="eo")
o.append(eo.html())
i13 = row_of(eo, 13)
o.append(eo.under(1, i13, "state"))
o.append(tag(TX, eo.cy(i13) - 40, "state: placeOrder가 돌려준 값", ACT, 1, 24, w=520))
o.append(eo.under(2, i13, "formAction", ACT))
o.append(eo.under(2, row_of(eo, 36), "formAction", ACT))
o.append(tag(TX, eo.cy(row_of(eo, 36)), "form의 action에 넘기면 주문하기가 placeOrder를 불러요", ACT, 2, 24, w=520))
o.append(eo.under(3, i13, "pending", OKC))
o.append(eo.under(3, row_of(eo, 57), "pending", OKC))
o.append(eo.under(3, row_of(eo, 60), "pending", OKC))
pa, pah = shot_img(TX, 760, 300, "cart_pending", (100, 940, 380, 1036), rise(3))
o.append(pa)
pb, pbh = shot_img(TX + 330, 760, 186, "cart3", (100, 876, 300, 972), rise(3))
o.append(pb)
o.append(p(f"position:absolute;left:{TX}px;top:{760 + max(pah, pbh) + 12}px;font-size:21px;color:{SUB};white-space:nowrap", "보내는 동안", fade(3)))
o.append(p(f"position:absolute;left:{TX + 330}px;top:{760 + max(pah, pbh) + 12}px;font-size:21px;color:{SUB};white-space:nowrap", "평소", fade(3)))
o.append(tag(TX, 700, "보내는 동안 버튼을 막아 두 번 주문을 막아요", OKC, 3, 24, w=520, lead=False))
W("min2", o, "두 번째 파일은 components/OrderForm.tsx예요. 장바구니를 읽어야 하니 \"use client\" 컴포넌트예요. 12강에서 배운 useActionState에 sendOrder와 처음 값을 넘기면 세 가지를 돌려줘요. sendOrder는 placeOrder를 부르고 그 답을 그대로 돌려주는 함수예요. 주문이 들어가면 장바구니도 비워요(14쪽). state는 placeOrder가 돌려준 값, formAction은 form의 action에 넘길 함수, pending은 보내는 중인지예요. 주문하기 버튼은 pending일 때 막히고 글자가 주문하는 중...으로 바뀌어요. 손님이 두 번 눌러도 주문이 두 번 들어가지 않아요. 접어 둔 줄의 숨은 칸, 이름 칸, 오류 문구는 3파트에서 봐요." + FOLD + " 오른쪽 아래 두 버튼은 실제 캡처예요. 보내는 동안의 모습은 요청을 1.5초 늦춰 찍었어요.")

o = [sec("min3")] + head(P2, "하늘로 주문하면 1번 주문이 orders.json에 들어가요")
bd = Browser(96, 196, 640, "cart_done", url="localhost:3000/cart", h_css=300)
o.append(bd.html())
r1 = R("cart_done", "p", "1번 주문을 받았어요")
x_, y_, w_, h_ = bd.rect(r1, 4)
o.append(box(1, x_, y_, 170 * bd.s + 8, h_, OKC, 4, 8))
get1 = RES["actions"]["get1"]["out"].strip()
cw = 1020
crow = [("cmd", "curl -s localhost:3000/api/orders")] + [("out", l) for l in wrap(get1, cw, 19)]
tc, tch, tcl = term(804, 196, cw, crow, 19, "터미널 2")
o.append(f'<div{rise(2)}>{tc}</div>')
DL = [l for l in POSTS][:4]
drow = [("dim", "npm run dev")] + [("out", l) for l in DL]
td, tdh, tdl = term(96, 640, 1728, trunc(drow, 1728, 19), 19, "터미널 1 · npm run dev")
o.append(f'<div{rise(3)}>{td}</div>')
o.append(label(1640, tdl(2), "이름 빈칸", ERRC, 3, 21, mono=False, bg="#1E1E1E"))
o.append(label(1640, tdl(4), "하늘", OKC, 3, 21, mono=False, bg="#1E1E1E"))
o.append(caption(910, "Server Action을 부르면 dev 터미널에 함수 이름과 받은 인자가 찍혀요. FormData는 {}로만 보여요", 4, SUB, 26))
W("min3", o, "앞 강의에서 넣은 주문은 echo \"[]\" > data/orders.json으로 지우고 시작했어요. 장바구니에 아메리카노 2잔과 모카 1잔을 담고, 이름을 비운 채 한 번, 하늘로 한 번 주문했어요. 화면에 1번 주문을 받았어요와 주문 현황 보기 링크가 나와요. 다른 터미널에서 /api/orders를 curl로 열면 주문이 하나 들어 있어요. 이름과 가격, 합계 14500원은 서버가 채웠어요. npm run dev 터미널에는 POST /cart 줄 밑에 placeOrder를 부른 줄이 찍혀요. 첫 인자는 앞의 결과(prevState)라서 처음에는 {\"message\":\"\"}이고, 두 번째에는 이름 빈칸 오류가 들어 있어요. FormData는 {}로만 보여요." + SHOT + TERM + " curl 줄은 터미널 폭에서 접혀 보여요. 만든 곳은 3112번 포트였고 명령은 수강생 기준 3000번으로 적었어요.")

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("hidden")] + head(P3, "장바구니를 JSON 글자로 바꿔 숨은 칸 items에 실어요")
eh = edn("components/OrderForm.tsx", [(37, 43)], 96, 196, 1000, 26, tid="eh")
o.append(eh.html())
o.append(eh.under(1, row_of(eh, 40), "JSON.stringify", ACT))
o.append(eh.under(1, row_of(eh, 41), "menuId: i.menuId, qty: i.qty", ACT))
o.append(tag(1130, eh.cy(row_of(eh, 41)), "번호와 잔 수만 골라 글자로", ACT, 1, 26, w=600))
items = json.loads(SP["cart3"]["cart"])["state"]["items"]


def keep_marks(o_, order):
    s = json.dumps(o_, ensure_ascii=False, separators=(",", ":"))
    s = e(s)
    s = re.sub(r'("name":"[^"]*",)', lambda m: f'<span{MARK(order)} style="color:#9AA0AA;text-decoration:line-through">{m.group(1)}</span>', s)
    s = re.sub(r'("price":\d+,)', lambda m: f'<span{MARK(order)} style="color:#9AA0AA;text-decoration:line-through">{m.group(1)}</span>', s)
    return s


o.append(p(f"position:absolute;left:96px;top:{eh.top + eh.h + 24}px;font-size:26px;font-weight:900;color:{CART}", "Zustand 장바구니 items (16강)", fade(2)))
o.append(p(f"position:absolute;left:96px;top:{eh.top + eh.h + 70}px;width:1728px;font-family:{MONO};font-size:24px;line-height:1.6;color:{INK}", "[" + ",<br>&#160;".join(keep_marks(i, 2) for i in items) + "]", fade(2)))
o.append(arrow(400, 690, 400, 764, ACT, 3, 5, 18))
o.append(label(560, 727, "JSON.stringify", ACT, 3, 22))
hid = SP["cart3"]["hiddenHtml"]
hid_chrome = '<input type="hidden" value="' + SP["cart3"]["hidden"] + '" name="items">'
o.append(devtools(96, 774, 1728, "Elements", [ehtml("<form …>"), "  " + ehtml(hid_chrome)], 23, rise(3)))
o.append(why("FormData에는 글자만 담겨서 배열은 JSON 글자로 바꿔 실어요", 4))
W("hidden", o, "장바구니는 브라우저에 있으니 폼에 실어서 보내야 해요. FormData의 값은 글자만 되니 배열을 자바스크립트 7강에서 배운 JSON.stringify로 글자로 바꿔 숨은 칸(type=\"hidden\") items의 value에 넣어요. 이름과 가격은 빼고 메뉴 번호(menuId)와 잔 수(qty)만 골라 담아요. 이름과 가격은 서버가 메뉴에서 다시 찾을 거라서예요. 개발자 도구의 Elements에서 보면 숨은 칸에 [{\"menuId\":1,\"qty\":2},{\"menuId\":3,\"qty\":1}]이 들어 있어요. 손님이 +나 −를 누르면 items가 바뀌고 이 값도 같이 바뀌어요." + DEVT + " 위의 장바구니 값은 같은 화면의 localStorage(cart)에서 읽은 실제 값이에요.")

o = [sec("parse")] + head(P3, "서버는 JSON.parse로 되돌리고 zod로 검사해요")
ep = edn("app/cart/actions.ts", [(6, 17), None, (29, 35)], 96, 192, 1010, 22, tid="ep")
o.append(ep.html())
PX = 1150
CASES = [("items", "[]", act("empty"), row_of(ep, 16), "errors.items"), ("items", "abc", act("bad"), row_of(ep, 14), "errors.items"),
         ("customer", '""', act("noname"), row_of(ep, 7), "errors.customer")]
for k, (fld, val, res_, li, which) in enumerate(CASES):
    y = 220 + k * 230
    d = json.loads(res_)
    msg = (d["errors"].get("items") or d["errors"].get("customer"))[0]
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{PX}px;top:{y}px;width:674px;height:190px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};padding:18px 24px">'
             + p(f"font-family:{MONO};font-size:24px;color:{INK};white-space:nowrap", f'{fld} = <b style="color:{ACT}">{e(val)}</b>')
             + p(f"margin-top:10px;font-family:{MONO};font-size:20px;color:{SUB};white-space:nowrap", which)
             + p(f"margin-top:6px;font-size:27px;font-weight:700;color:{ERRC};white-space:nowrap", e(msg)) + '</div>')
    x1, y1 = ep.end(li) + 12, ep.cy(li)
    o.append(link(k + 1, x1, y1, PX - 6, y + 95, ERRC, 3))
o.append(tag(PX, 950, "띄어쓰기만 적은 이름도 trim() 뒤 빈칸이라 같은 문구예요", SUB, 4, 22, lead=False))
o.append(why("JSON.parse의 오류를 null로 바꿔 두면 zod가 손님에게 보일 문구로 알려 줘요", 4))
W("parse", o, "서버에서는 숨은 칸의 글자를 JSON.parse로 배열로 되돌려요. 그런데 누가 items에 JSON이 아닌 글자를 넣어 보내면 JSON.parse가 오류를 던져요. 그대로 두면 Server Action이 터지고 손님에게 오류 화면이 떠요. 그래서 readItems가 try, catch로 감싸서 JSON이 아니면 null을 돌려줘요. null은 배열이 아니니 zod가 장바구니 내용을 읽지 못했어요를 칸 오류로 알려 줘요. 빈 배열 []은 min(1)에 걸려 장바구니가 비어 있어요, 빈 이름은 trim 뒤 min(1)에 걸려 주문하는 분 이름을 적어 주세요가 돼요. 오른쪽 세 칸은 그렇게 보냈을 때 placeOrder가 돌려준 값의 문구예요." + FOLD + STATE)

o = [sec("addorder")] + head(P3, "저장은 14강에서 만든 addOrder가 해요")
es = edn("app/cart/actions.ts", [(55, 57)], 96, 192, 1060, 22, tid="es")
o.append(es.html())
eo2 = edn("data/orders.ts", [(36, 42), None, (46, 49), None, (57, 57), None, (61, 63)], 96, 412, 1060, 19, tid="eo2")
o.append(eo2.html())
o.append(arrow(es.cx(1, "    const order = await ") + 90, es.top + es.h + 4, es.cx(1, "    const order = await ") + 90, eo2.top - 6, SRV, 1, 4, 16))
o.append(tag(1190, es.cy(1), "같은 함수를 14강의 POST /api/orders도 불러요", SRV, 1, 24, w=630))
AX = 1190
o.append(eo2.lsp(2, row_of(eo2, 40)))
o.append(tag(AX, eo2.cy(row_of(eo2, 40)), "메뉴를 새로 읽어요", SRV, 2, 24))
o.append(eo2.lsp(3, row_of(eo2, 46), 3))
o.append(tag(AX, eo2.cy(row_of(eo2, 47)), "품절이면 OrderError", ERRC, 3, 24))
o.append(eo2.lsp(4, row_of(eo2, 49)))
o.append(tag(AX, eo2.cy(row_of(eo2, 49)), "이름과 가격은 메뉴에서", SRV, 4, 24))
o.append(eo2.lsp(5, row_of(eo2, 57)))
o.append(tag(AX, eo2.cy(row_of(eo2, 57)), "합계도 서버가 계산해요", SRV, 5, 24))
o.append(lspot_off(6))
o.append(tag(AX, eo2.cy(row_of(eo2, 61)), "data/orders.json에 한 줄 더해요", SRV, 6, 24))
W("addorder", o, "placeOrder가 직접 파일을 쓰지는 않아요. 14강에서 만든 data/orders.ts의 addOrder에 이름과 [{ menuId, qty }] 목록을 넘겨요. addOrder는 getMenus()로 메뉴를 새로 읽고, 번호마다 메뉴를 찾아요. 없는 번호면 OrderError, 품절이면 OrderError를 던져요. 이름과 가격은 손님이 보낸 값이 아니라 찾은 메뉴에서 가져오고, 합계도 서버가 계산해요. 마지막으로 orders.json에 주문을 한 줄 더하고 그 주문을 돌려줘요. 14강의 POST /api/orders도 같은 addOrder를 불러서, 어느 쪽으로 주문해도 같은 검사와 저장을 거쳐요." + FOLD)

o = [sec("refill")] + head(P3, "숨은 칸은 누구나 고칠 수 있어서 서버가 이름과 가격을 다시 채워요")
sent = STRIP["sent"]
stripped = STRIP["items"]
o2 = json.loads(RES["ordersAfter2"])[1]
stored = json.dumps(o2["items"], ensure_ascii=False, separators=(",", ":"))
RW = [("손님 브라우저가 보낸 items", e(sent).replace('"price":100', f'<span{MARK(1)} style="color:{ERRC};background:rgba(163,49,49,.14);border-radius:4px">"price":100</span>'), ERRC, "개발자 도구로 고친 값"),
      ("zod를 지난 result.data.items", e(stripped), ACT, "모르는 칸 name, price는 버려요"),
      ("addOrder가 저장한 items", e(stored).replace('"price":4500', f'<span{MARK(3)} style="color:{OKC};background:rgba(31,138,76,.14);border-radius:4px">"price":4500</span>'), SRV, f"getMenus()에서 채우고 합계 {o2['total']}원")]
for k, (t, v, c, s) in enumerate(RW):
    y = 200 + k * 270
    o.append(jcard(96, y, 1180, t, v, c, rise(k + 1) if k else "", 26))
    o.append(tag(1310, y + 70, s, c, k + 1 if k else None, 28, lead=True, w=520))
    if k < 2:
        o.append(arrow(400, y + 168, 400, y + 262, GRAY, k + 2, 4, 16))
o.append(caption(1000 - 40, "29쪽에서 실제로 고쳐 보내 봐요", 3, SUB, 26))
W("refill", o, "숨은 칸은 화면에 안 보일 뿐이에요. 개발자 도구의 Elements에서 value를 고치거나 curl로 직접 보내면 누구나 바꿀 수 있어요. 그래서 items에는 번호와 잔 수만 싣고, 서버는 그 밖의 값을 믿지 않아요. 누가 이름과 가격 100원을 더 넣어 보내도 zod의 z.object는 모양에 없는 칸을 버려요. 남은 menuId와 qty로 addOrder가 메뉴를 찾아 이름과 가격 4500원을 채우고 합계를 계산해요. 품절인지도 여기서 다시 봐요." + " 가운데 값은 같은 모양의 zod 스키마로 첫 줄을 검사한 실제 결과(tools/strip.cjs)이고, 아래 값은 이렇게 보낸 주문이 data/orders.json에 저장된 실제 값이에요.")

o = [sec("soldout")] + head(P3, "품절이면 addOrder가 던진 OrderError 문구를 placeOrder가 돌려줘요")
ez = edn("data/orders.ts", [(46, 48)], 96, 192, 1060, 22, tid="ez")
o.append(ez.html())
ec = edn("app/cart/actions.ts", [(55, 64)], 96, 430, 1060, 22, tid="ec")
o.append(ec.html())
o.append(ez.tint(1, row_of(ez, 47), 1, ERRC, 0.25))
o.append(arrow(626, ez.top + ez.h + 6, 626, ec.top - 8, ERRC, 1, 4, 14))
o.append(ec.tint(1, row_of(ec, 59), 2, ERRC, 0.25))
lat = act("latte")
o.append(p(f"position:absolute;left:1200px;top:430px;width:624px;font-size:24px;color:{SUB};line-height:1.45;word-break:keep-all", "라떼 1잔과 모카 1잔을 바다 이름으로 보냈을 때 (라떼는 처음부터 품절)", fade(2)))
o.append(jcard(1200, 520, 624, "placeOrder가 돌려준 값", e(lat), ERRC, rise(2), 19))
o.append(tag(1200, ec.cy(row_of(ec, 62)) + 140, "다른 오류는 다시 던져요(4강의 error.tsx)", GRAY, 3, 22, lead=False))
o.append(ec.tint(3, row_of(ec, 62), 1, GRAY, 0.25))
W("soldout", o, "addOrder는 품절 메뉴를 만나면 OrderError를 던져요. placeOrder는 그 오류를 catch로 잡아서 error.message를 message로 돌려줘요. 이름도 같이 돌려줘서 이름 칸에 적은 이름이 남아요. OrderError가 아닌 오류, 예를 들어 파일을 못 읽는 오류는 손님이 고칠 수 없으니 다시 던져서 4강의 error.tsx가 보여 주게 둬요. 오른쪽은 라떼(품절)와 모카를 바다 이름으로 보냈을 때 placeOrder가 실제로 돌려준 값이에요. orderId가 없으니 장바구니도 그대로예요." + STATE)

o = [sec("clear")] + head(P3, "주문이 들어가면 sendOrder가 장바구니를 비워요")
ecl = edn("components/OrderForm.tsx", [(12, 13), None, (15, 19), None, (21, 24)], 96, 196, 1040, 20, tid="ecl")
o.append(ecl.html())
o.append(ecl.lsp(1, row_of(ecl, 15), 5))
o.append(lspot_off(2))
NAVY = 230
NV = [("cart3", "주문하기 전", "3잔", None), ("cart_done", "1번 주문을 받은 뒤", "0잔", OKC), ("cart_mocha_err", "품절로 실패한 뒤", "1잔", ERRC)]
for k, (st, t, n, c) in enumerate(NV):
    y = NAVY + k * 220
    im, ih = shot_img(1190, y + 44, 634, st, (0, 0, 1120, 108), rise(k + 1) if k else "")
    o.append(p(f"position:absolute;left:1190px;top:{y}px;font-size:26px;font-weight:700;color:{c or SUB}", t, fade(k + 1) if k else ""))
    o.append(im)
    rr = R(st, "a", "장바구니")
    s_ = 634 / 560
    if c:
        o.append(ring(k + 1, 1190 + rr[0] * s_ - 10, y + 44 + rr[1] * s_ - 8, rr[2] * s_ + 20, rr[3] * s_ + 16, c, 5))
o.append(tag(96, ecl.top + ecl.h + 50, "완료 화면은 장바구니가 비었을 때만 나와요. 새로 담으면 폼이 다시 나와요", ACT, 2, 26, lead=False))
o.append(tag(1190, 900, "실패하면 orderId가 없어서 그대로 남아요", ERRC, 3, 24, lead=False))
o.append(why("서버는 손님 브라우저의 장바구니를 못 만지니 결과를 받은 브라우저가 비워요", 3))
W("clear", o, "주문이 들어가면 장바구니를 비워야 해요. 그런데 장바구니는 브라우저에 있어서 서버의 placeOrder가 비울 수 없어요. 그래서 placeOrder는 성공했을 때만 orderId를 돌려주고, OrderForm의 sendOrder가 그 답을 받아 orderId가 있으면 16강의 clear()를 불러요. 이름 빈칸이나 품절로 실패하면 orderId가 없으니 장바구니가 그대로 남아서 손님이 고쳐서 다시 보낼 수 있어요. 비우는 일을 useEffect에 두면 두 번째 주문을 못 해요. Next.js는 떠난 페이지를 숨겨 두었다가 돌아오면 state까지 그대로 다시 보여 주고, useEffect는 그때 또 돌아요. 1번 주문의 orderId가 남아 있어서 새로 담은 커피까지 지워져요. 완료 문구와 주문 현황 링크는 orderId가 있고 장바구니가 비었을 때만 보여 줘요. 새로 담아 오면 폼이 다시 나와요. 오른쪽은 메뉴 막대의 장바구니 수예요." + FOLD + SHOT)

# =====================================================================================================================
# Part 4: one flow, in the browser
# =====================================================================================================================
o = [sec("f1", "magic")] + head(P4, "손님이 검색칸에 카를 적으면 주소가 /menu?q=카로 바뀌어요") + strip_(0)
bq = Browser(96, 290, 720, "menu_q", url="localhost:3000/menu?q=카", h_css=520)
o.append(bq.html())
ri = R("menu_q", "input", "카")
cx_, cy_ = bq.pt(ri[0] + 60, ri[1] + ri[3] / 2)
o.append(cursor(1, cx_, cy_))
o.append(cursor_off(2))
x_, y_, w_, h_ = bq.rect(ri, 6)
o.append(box(2, x_, y_, w_, h_, URLC, 4, 10))
o.append(box(2, bq.left + 124, bq.top + 8, 262, 40, URLC, 4, 10))
emf = edn("app/menu/page.tsx", [(14, 17)], 900, 300, 924, 21, tid="emf")
o.append(f'<div{rise(3)}>{emf.html()}</div>')
o.append(emf.tint(3, row_of(emf, 17), 1, URLC, 0.25))
o.append(tag(900, emf.top + emf.h + 40, "서버 컴포넌트가 q로 메뉴를 걸러요(15강)", URLC, 3, 26, lead=False))
o.append(tag(900, emf.top + emf.h + 90, "아메리카노와 모카만 남아요. 주소를 보내면 같은 화면이에요", SUB, 3, 24, lead=False))
W("f1", o, "이제 손님이 되어 처음부터 따라가요. /menu의 검색칸에 카를 적으면 15강의 MenuFilter가 router.replace로 주소를 /menu?q=카로 바꿔요. 서버 컴포넌트인 메뉴 페이지가 searchParams의 q를 읽어 이름에 카가 들어간 메뉴만 남겨요. 아메리카노와 모카만 남아요. 검색어가 주소에 있으니 이 주소를 친구에게 보내도 같은 목록이 나와요." + SHOT)

o = [sec("f2", "magic")] + head(P4, "+를 누를 때마다 Zustand 장바구니가 늘고 메뉴 막대 숫자가 따라 바뀌어요") + strip_(1)
nav, nh = shot_img(96, 300, 1000, "menu_q3", (0, 0, 1120, 108))
o.append(nav)
ra = R("menu_q3", "button", "+", 0)
rm = R("menu_q3", "button", "+", 1)
cA, cAh = shot_img(96, 440, 800, "menu_q3", (80, 1312, 1040, 1616))
cM, cMh = shot_img(96, 440 + cAh + 30, 800, "menu_q3", (80, 2344, 1040, 2598))
o.append(cA)
o.append(cM)
sA = 800 / 960
pxA = 96 + ((ra[0] + ra[2] / 2) * 2 - 80) * sA
pyA = 440 + ((ra[1] + ra[3] / 2) * 2 - 1312) * sA
pyM = 440 + cAh + 30 + ((rm[1] + rm[3] / 2) * 2 - 2344) * sA
o.append(cursor(1, pxA, pyA))
o.append(cursor(2, pxA, pyM))
o.append(cursor_off(3))
rn = R("menu_q3", "a", "장바구니")
o.append(ring(3, 96 + rn[0] * 2 * 1000 / 1120 - 12, 300 + rn[1] * 2 * 1000 / 1120 - 8, rn[2] * 2 * 1000 / 1120 + 24, rn[3] * 2 * 1000 / 1120 + 16, CART, 5))
cv = json.loads(SP["menu_q3"]["cart"])["state"]["items"]
o.append(p(f"position:absolute;left:1160px;top:300px;font-size:26px;font-weight:900;color:{CART}", "localStorage의 cart", fade(4)))
o.append(p(f"position:absolute;left:1160px;top:350px;width:664px;font-family:{MONO};font-size:21px;line-height:1.6;color:{INK}", "<br>".join(e(json.dumps(i, ensure_ascii=False, separators=(",", ":"))) for i in cv), fade(4)))
o.append(tag(1160, 560, "새로고침하거나 /cart로 가도 남아요(16강)", CART, 4, 24, lead=False))
W("f2", o, "아메리카노의 +를 두 번, 모카의 +를 한 번 눌러요. 16강의 QtyButton이 Zustand 장바구니에 담고, 같은 저장소를 읽는 메뉴 막대의 CartCount가 장바구니 3잔으로 바뀌어요. 서버에는 아무 요청도 가지 않아요. 장바구니는 persist로 localStorage의 cart에도 적혀서 새로고침하거나 다른 페이지로 가도 남아요." + SHOT + " 위 막대와 두 카드는 같은 캡처에서 잘라 왔어요.")

o = [sec("f3", "magic")] + head(P4, "이름을 비우면 문구가 나오고, 적어서 보내면 버튼이 잠시 잠겨요") + strip_(2)
bn = Browser(96, 290, 720, "cart_noname", url="localhost:3000/cart", h_css=530)
o.append(bn.html())
re_ = R("cart_noname", "p", "주문하는 분 이름을")
x_, y_, w_, h_ = bn.rect(re_, 2)
o.append(underline(1, x_, x_ + 196 * bn.s, y_ + h_, ERRC, 5))
o.append(jcard(920, 290, 904, "state (placeOrder가 돌려준 값)", e(cart_post(0)), ERRC, rise(1), 22))
o.append(p(f"position:absolute;left:920px;top:620px;font-size:26px;font-weight:700;color:{OKC}", "이름에 하늘을 적고 주문하기", fade(2)))
pk, pkh = shot_img(920, 670, 420, "cart_pending", (60, 760, 900, 1040), rise(2))
o.append(pk)
o.append(tag(1370, 670 + pkh - 46, "pending 동안 회색, 다시 못 눌러요", OKC, 2, 24, w=440))
W("f3", o, "장바구니 3잔을 눌러 /cart로 와요. 이름을 비운 채 주문하기를 누르면 placeOrder가 이름 칸 오류를 돌려주고, 칸 아래에 주문하는 분 이름을 적어 주세요가 나와요. 장바구니는 그대로예요. 이름에 하늘을 적고 다시 누르면 응답이 올 때까지 버튼이 회색 주문하는 중...으로 바뀌어요. 12강의 useActionState가 준 pending 덕분이에요. 앞의 오류 문구는 새 결과가 올 때까지 남아 있어요." + SHOT + " 오른쪽 아래 캡처는 요청을 1.5초 늦춰서 보내는 중인 순간을 찍었어요." + " 위 state 값은 그때 브라우저가 받은 실제 응답이에요.")

o = [sec("f4", "magic")] + head(P4, "1번 주문을 받았어요가 나오고 장바구니는 0잔이 돼요") + strip_(3)
bdn = Browser(96, 290, 900, "cart_done", url="localhost:3000/cart", h_css=330)
o.append(bdn.html())
rn = R("cart_done", "a", "장바구니")
x_, y_, w_, h_ = bdn.rect(rn, 6)
o.append(ring(1, x_, y_, w_, h_, OKC, 5))
rl = R("cart_done", "a", "주문 현황 보기")
lx, ly = bdn.pt(rl[0] + rl[2] / 2, rl[1] + rl[3] / 2)
o.append(cursor(2, lx, ly))
o.append(cursor_off(3))
o.append(jcard(1060, 290, 764, "state", e(cart_post(1)), OKC, rise(1), 24))
o.append(tag(1060, 520, "orderId가 있고 장바구니가 비어서 완료 문구", OKC, 1, 24, lead=False))
o.append(tag(1060, 570, "sendOrder가 clear()를 불러 0잔", OKC, 1, 24, lead=False))
o.append(tag(1060, 700, "주문 현황 보기는 /orders로 가는 Link예요", QRY, 2, 24, lead=False))
W("f4", o, "이번에는 1번 주문을 받았어요와 주문 현황 보기 링크가 나와요. sendOrder가 orderId 1을 보고 clear()를 불러서 메뉴 막대가 장바구니 0잔이 됐어요. state에 orderId가 있고 장바구니가 비었으니 OrderForm은 폼 대신 완료 문구를 그려요. 목록 자리에는 CartList가 장바구니가 비어 있어요를 보여 줘요. 메뉴로 돌아가 새로 담으면 폼이 다시 나와서 한 번 더 주문할 수 있어요. 주문 현황 보기를 눌러 /orders로 가요." + SHOT + " 오른쪽 state는 그때 브라우저가 받은 실제 응답이에요.")

o = [sec("f5", "magic")] + head(P4, "/orders는 5초마다 다시 받아서 가게가 바꾼 상태를 따라가요") + strip_(4)
b1 = Browser(96, 300, 840, "orders1", url="localhost:3000/orders", h_css=270)
b2 = Browser(984, 300, 840, "orders2", url="localhost:3000/orders", h_css=270, attrs=rise(2))
o.append(b1.html())
o.append(b2.html())
for b, st, c in ((b1, "orders1", CART), (b2, "orders2", OKC)):
    rs = R(st, "span", "준비 중" if st == "orders1" else "완료", exact=True)
    x_, y_, w_, h_ = b.rect(rs, 6)
    o.append(ring(1 if st == "orders1" else 2, x_, y_, w_, h_, c, 5))
    rt = R(st, "p", "오후")
    x_, y_, w_, h_ = b.rect(rt, 2)
    o.append(underline(1 if st == "orders1" else 2, x_, x_ + 190 * b.s, y_ + h_, QRY, 4))
fm = RES["followMs"] / 1000
o.append(p(f"position:absolute;left:984px;top:{300 + b2.h + 40}px;font-size:30px;font-weight:700;color:{QRY}", f'가게가 누르고 <span{COUNT(3)}>{fm:.1f}</span>초 뒤 화면이 바뀌었어요', fade(3)))
o.append(tag(96, 300 + b1.h + 60, "새로고침하지 않아요. refetchInterval: 5000(17강)", QRY, 3, 26, lead=False))
W("f5", o, "/orders의 OrderBoard는 17강에서 만든 useQuery예요. refetchInterval: 5000이라 5초마다 /api/orders를 다시 받아요. 처음에는 1번이 준비 중이에요. 다음 장에서 가게가 완료로 바꾸면, 손님은 아무것도 누르지 않아도 다음 번 받을 때 완료로 바뀌어요. 이번에는 가게가 누르고 " + f"{fm:.1f}초 뒤에 바뀌었어요. 받아 온 시각 줄이 오후 1:58:55에서 1:59:05로 바뀐 것도 보여요. 기다리는 시간은 5초 안에서 그때그때 달라요." + SHOT + " 시각은 한국 시간으로 찍었어요.")

o = [sec("f6", "magic")] + head(P4, "가게는 /admin/orders에서 완료로 바꿔요") + strip_(5)
a1 = Browser(96, 300, 840, "admin1", url="localhost:3000/admin/orders", h_css=250)
a2 = Browser(984, 300, 840, "admin2", url="localhost:3000/admin/orders", h_css=250, attrs=rise(2))
o.append(a1.html())
o.append(a2.html())
rb = R("admin1", "button", "완료로 바꾸기")
bx_, by_ = a1.pt(rb[0] + rb[2] / 2, rb[1] + rb[3] / 2)
o.append(cursor(1, bx_, by_))
o.append(cursor_off(2))
rd = R("admin2", "span", "완료", exact=True)
o.append(ring(2, *a2.rect(rd, 14), OKC, 5))
PL = [l for l in RES["devPatch"].split("\n") if l.strip()]
tp, tph, tpl = term(96, 764, 1728, [("dim", "npm run dev")] + [("out", l) for l in PL], 21, "터미널 1 · npm run dev")
o.append(f'<div{rise(3)}>{tp}</div>')
o.append(tint(3, 96 + 24, tpl(1) - 16, 1000, 32, QRY, 0.30))
o.append(tag(1190, tpl(1), "useMutation이 보낸 PATCH(18강)", QRY, 3, 21))
o.append(tag(1190, tpl(2), "invalidateQueries로 다시 받기", QRY, 3, 21))
W("f6", o, "가게 화면 /admin/orders에서 1번의 완료로 바꾸기를 눌러요. 18강의 OrderAdmin이 useMutation으로 PATCH /api/orders/1을 보내고, 성공하면 invalidateQueries로 [\"orders\"]를 다시 받아 버튼 자리가 완료로 바뀌어요. dev 터미널에 PATCH 줄과 바로 뒤의 GET 줄이 찍혀요. 손님의 /orders는 앞 장에서 본 것처럼 5초 안에 완료로 따라와요. 검색, 담기, 주문, 현황, 완료까지 한 흐름이 이어졌어요." + SHOT + TERM)
