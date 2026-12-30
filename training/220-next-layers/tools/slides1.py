# Slides of 풀스택 코드 구조 2강, cover to part 2. Run through gen.py, which defines the helpers.
ACT0, ROUTE0, ORD0 = F("app/cart/actions.ts", "start"), F("app/api/orders/route.ts", "start"), F("data/orders.ts", "start")
ACT1, ROUTE1, ORD1, RULES, MENU1 = F("app/cart/actions.ts"), F("app/api/orders/route.ts"), F("data/orders.ts"), F("rules/order.ts"), F("data/menus.ts")
LIMIT = [l.replace(".positive(),", '.positive().max(10, "한 번에 1잔부터 10잔까지예요"),') for l in ACT0]
ORDER99 = json.loads(out_of("one_door_99", 1)[0])

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 풀스택 코드 구조 2강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:96px;font-weight:900;line-height:1.16;color:#F6F5F1">화면, 규칙,<br>저장 나누기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">길이 둘이어도<br>규칙은 한 파일에 적어요</p>']
DK = "#252C3A"
cov.append(nbox(1040, 250, 330, 130, "장바구니", "#8FB3FF", "Server Action", 2, fs=34, fill=DK, subc="#C9D2E3"))
cov.append(nbox(1040, 440, 330, 130, "주문 API", "#8FB3FF", "POST /api/orders", 2, fs=34, fill=DK, subc="#C9D2E3"))
cov.append(nbox(1500, 320, 300, 180, "규칙", "#7EE787", "rules/order.ts", 3, fs=46, fill=DK, subc="#C9D2E3"))
cov.append(nbox(1500, 700, 300, 130, "저장", "#E0A872", "data/", 4, fs=34, fill=DK, subc="#C9D2E3"))
cov.append(arrow(1380, 315, 1488, 375, "#8FB3FF", 3, 5, 18))
cov.append(arrow(1380, 505, 1488, 445, "#8FB3FF", 3, 5, 18))
cov.append(arrow(1650, 690, 1650, 512, "#E0A872", 4, 5, 18))
W("cover", cov, "이번에는 Next.js 카페 앱을 화면, 규칙, 저장으로 나눠요. 1강에서 FastAPI의 주문 규칙을 웹에서 떼어 낸 것과 같은 일이에요. Next.js에서는 주문이 장바구니와 주문 API 두 길로 들어와요. 두 길이 같은 규칙 파일을 부르게 하고, 저장하는 곳은 규칙과 화면을 건드리지 않고 바꿔 봐요. 원래 앱은 그대로 두고 복사한 폴더 ~/practice/next-layers에서 해요. " + f"쓴 버전은 Next.js {V['next']}, React {V['react']}, zod {V['zod']}, TypeScript {V['typescript']}, Node.js {V['node'][1:]}이에요.")
ORDER.append("toc")

# =====================================================================================================================
# part 1
# =====================================================================================================================
o = [sec("onedoor")] + head(P1, "주문은 10잔까지라고 장바구니 쪽에 적었어요")
n = at(LIMIT, ".max(10")
d = ed("app/cart/actions.ts", [(1, 4), None, (6, 17)], 96, 196, 1160, 23, src=LIMIT, tid="ed")
o.append(d.html())
o.append(d.tint(1, d.row(n), 1, ENT, 0.30))
o.append(cart_card(1300, 545, 524, "one_door_11", "장바구니에서 모카 11잔 주문", 2, 23))
o.append(arrow(1246, d.cy(d.row(n)), 1296, d.cy(d.row(n)), ENT, 2, 5, 16))
o.append(caption(930, "11잔을 주문하면 까닭이 적힌 문구가 나와요. 여기까지는 잘돼요", 3))
W("onedoor", o, "사장님이 한 번에 10잔까지만 받자고 했어요. 장바구니에서 주문하기를 누르면 app/cart/actions.ts의 placeOrder가 받으니, 그 파일의 zod 검사에 max(10)을 더했어요. 모카 11잔을 주문하면 한 번에 1잔부터 10잔까지예요라는 문구가 돌아와요. 화면에서는 이름 칸 아래에 빨간 글자로 보여요. 장바구니만 보면 다 고친 것 같아요." + REAL + CART + FOLD)

o = [sec("leak")] + head(P1, "같은 가게에 99잔 주문이 들어왔어요")
t = T(96, 210, 1728, rows("one_door_99", 1), 32, tid="tm", min_fs=32)
o.append(t.html())
i = t.find("HTTP 201")
o.append(t.box(1, i, "HTTP 201", ERR))
o.append(shake(1, "tm"))
o.append(bar(96, t.y + t.h + 70, 1100, f"모카 99잔, 합계 {b(format(ORDER99['total'], ',') + '원', ERR)}이 그대로 저장됐어요", ERR, 2, 36))
o.append(bar(96, t.y + t.h + 180, 1500, "이 요청은 장바구니가 아니라 주문 API로 들어왔어요. 거기에는 10잔 검사가 없어요", ENT, 3, 32))
W("leak", o, "이번에는 화면을 거치지 않고 주문 API로 보내요. Next.js 14강에서 만든 POST /api/orders예요. 99잔이 201로 저장됐어요. 같은 가게, 같은 주문인데 한쪽 길은 막고 다른 길은 받아요. 매장의 키오스크나 다른 회사의 앱이 이 주소를 부른다면 사장님이 정한 10잔은 지켜지지 않아요. 왜 이렇게 됐는지 두 파일을 나란히 놓고 봐요." + REAL)

o = [sec("twocopies")] + head(P1, "검사 코드가 두 파일에 한 벌씩 있어요")
da = ed("app/cart/actions.ts", [(6, 17)], 96, 196, 960, 20, src=LIMIT, tid="da")
dr = ed("app/api/orders/route.ts", [(5, 15)], 1084, 196, 740, 21, src=ROUTE0, tid="dr")
o += [da.html(), dr.html()]
ia, ir = da.row(at(LIMIT, ".max(10")), dr.row(at(ROUTE0, ".positive()"))
o.append(da.tint(1, ia, 1, RUL, 0.35))
o.append(dr.tint(1, ir, 1, ERR, 0.40))
o.append(tag(1084, dr.top + dr.h + 40, "여기는 그대로예요. 몇 잔이든 받아요", ERR, 1, 28, lead=False))
t = T(96, 760, 1100, rows("schemas"), 26, title="터미널 · ~/practice/next-layers")
o.append(t.html())
o.append(tag(1230, t.cy(1) + 20, "이름이 같은 검사가 두 개", INK, 2, 30))
W("twocopies", o, "왼쪽은 장바구니가 부르는 actions.ts, 오른쪽은 주문 API인 route.ts예요. 14강에서 API를 만들 때 적은 검사 코드를 19강에서 장바구니에도 한 벌 더 적었어요. 그때는 내용이 같아서 문제가 없었어요. 왼쪽에만 max(10)을 더하자 두 벌이 갈라졌어요. grep으로 찾으면 OrderSchema가 두 파일에서 나와요. 한쪽을 고칠 때 다른 쪽을 떠올려야 하는데, 컴퓨터는 알려 주지 않아요." + REAL)

o = [sec("soldout")] + head(P1, "품절은 두 길에서 모두 막혔어요. 왜 그럴까요?")
o.append(nbox(96, 230, 400, 120, "장바구니", ENT, "placeOrder", tid="d1", fs=32))
o.append(nbox(96, 420, 400, 120, "주문 API", ENT, "POST /api/orders", tid="d2", fs=32))
o.append(nbox(760, 270, 460, 230, "addOrder", RUL, "data/orders.ts<br>품절이면 멈춰요", tid="ao", fs=40, sfs=26, mono=True))
o.append(arrow(506, 290, 750, 350, ENT, None, 5, 18))
o.append(arrow(506, 480, 750, 420, ENT, None, 5, 18))
o.append(nbox(1420, 325, 404, 120, "orders.json", STO, "품절이면 여기까지 안 와요", fs=30, mono=True))
o.append(arrow(1230, 385, 1410, 385, GRAY, None, 4, 16, dash=True))
o.append(pulse(1, "ao"))
t = T(96, 590, 1728, rows("soldout_before", 1), 26, min_fs=26)
o.append(t.html())
o.append(t.under(1, t.find("품절이에요"), "라떼는 지금 품절이에요", OR))
o.append(caption(t.y + t.h + 40, "두 길이 함께 부르는 함수 안에 있으니, 품절 검사는 한 벌이면 충분해요", 2, RUL, 34))
W("soldout", o, "그런데 라떼는 두 길에서 모두 품절로 막혀요. 메뉴 화면에서는 품절이면 담기 버튼이 없지만, 담아 둔 사이에 품절이 될 수 있어서 서버가 다시 봐요. 장바구니의 요청에도 같은 문구가 나왔어요. 품절 검사는 data/orders.ts의 addOrder 안에 있고, 두 길이 모두 addOrder를 불러서 주문을 저장하기 때문이에요. 규칙이 한 곳에 있고 모두가 그곳을 지나면 갈라질 일이 없어요. 10잔 규칙도 이렇게 만들면 돼요. 오늘 할 일이 이거예요." + REAL + CART)

# =====================================================================================================================
# part 2
# =====================================================================================================================
o = [sec("doors")] + head(P2, "Next.js 앱에 들어오는 입구는 세 가지예요")
DO = [("주소를 열 때", "page.tsx", "app/menu/page.tsx", "메뉴를 읽어 화면을 그려요"),
      ("폼을 보낼 때", "Server Action", "app/cart/actions.ts", "FormData를 꺼내고 문구를 돌려줘요"),
      ("다른 프로그램이 부를 때", "Route Handler", "app/api/orders/route.ts", "JSON을 꺼내고 상태 코드를 돌려줘요")]
for k, (w_, n_, f_, s_) in enumerate(DO):
    y = 216 + k * 212
    o.append(f'<div{rise(k + 1)}{DIM("doors")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:180px;display:flex;flex-direction:row;align-items:center;gap:40px;border-bottom:2px solid {LINE}">'
             + p(f"width:400px;flex:none;font-size:34px;font-weight:700;color:{INK}", w_)
             + f'<div style="width:430px;flex:none;height:120px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {ENT};display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{ENT}", n_) + '</div>'
             + f'<div style="display:flex;flex-direction:column;gap:10px">' + p(f"font-family:{MONO};font-size:28px;color:{SUB}", f_) + p(f"font-size:32px;color:{INK}", s_) + '</div></div>')
o.append(caption(880, "입구가 할 일은 두 가지예요. 받은 것을 꺼내고, 답을 만들어요", 4, ENT, 34))
W("doors", o, "세 칸으로 나누기 전에 Next.js에서 무엇이 입구인지 정해요. 첫째는 page.tsx예요. 손님이 주소를 열면 메뉴를 읽어 화면을 그려요. 둘째는 Server Action이에요. 폼을 보내면 FormData에서 값을 꺼내요. 셋째는 Route Handler예요. 다른 프로그램이 JSON을 보내면 상태 코드로 답해요. 1강의 FastAPI에서 입구는 라우터 함수와 터미널 명령이었어요. 입구마다 받는 모양과 돌려주는 모양이 달라서, 그 두 가지만 입구에 남겨요. 몇 잔까지 되는지는 입구가 정할 일이 아니에요.")

o = [sec("big")] + head(P2, "안쪽은 바깥쪽을 몰라요")
BX = [(96, "입구", ENT, ["app/cart/actions.ts", "app/api/orders/route.ts"], "받은 것을 꺼내고 답을 만들어요"),
      (726, "규칙", RUL, ["rules/order.ts"], "몇 잔까지, 품절, 합계"),
      (1356, "저장", STO, ["data/orders.ts", "data/menus.ts"], "파일이나 API에서 읽고 써요")]
for k, (x, n_, c, fl, s_) in enumerate(BX):
    o.append(f'<div id="bx{k}"{rise(1)}{DELAY(k * 100)} style="position:absolute;left:{x}px;top:250px;width:468px;height:350px;box-sizing:border-box;border-radius:20px;background:{"#EEF7F1" if k == 1 else "#FFFFFF"};border:{6 if k == 1 else 4}px solid {c};padding:36px 34px;display:flex;flex-direction:column;gap:20px">'
             + p(f"font-size:52px;font-weight:900;color:{c}", n_) + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", s_)
             + "".join(p(f"font-family:{MONO};font-size:27px;font-weight:700;color:{SUB}", f_) for f_ in fl) + '</div>')
o.append(arrow(572, 450, 718, 450, INK, 2, 6, 22))
o.append(arrow(1348, 450, 1202, 450, INK, 2, 6, 22))
o.append(label(645, 410, "불러요", INK, 2, 26))
o.append(label(1275, 410, "불러요", INK, 2, 26))
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{GRAY}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M330,610 L330,700 L1590,700 L1590,616"/><path d="M1578,632 L1590,612 L1602,632"/></g></svg>')
o.append(label(960, 700, "입구는 저장도 불러요. 메뉴를 읽을 때처럼요", SUB, 3, 28))
o.append(bar(96, 800, 1600, f"{b('규칙', RUL)}에서 바깥으로 나가는 화살표는 없어요. 그래서 화면이 바뀌어도, 저장이 바뀌어도 그대로예요", RUL, 4, 34))
W("big", o, "오늘의 큰 그림이에요. 화살표는 누가 누구를 부르는지예요. 입구도 규칙을 부르고, 저장도 규칙을 불러요. 규칙에서 바깥으로 나가는 화살표는 없어요. 안쪽은 바깥쪽을 몰라요. 1강에서는 순서를 맡은 place_order가 규칙과 저장을 차례로 불렀어요. 이 앱에서는 그 순서를 data/orders.ts의 addOrder가 맡고 있어요. 파일을 하나 더 만들지 않고 addOrder가 규칙을 부르게만 해요. 저장이 규칙을 부르는 것은 괜찮아요. 거꾸로가 문제예요.")

o = [sec("paint")] + head(P2, "addOrder 안에 규칙과 저장이 섞여 있어요")
a0, z0 = at(ORD0, "export async function addOrder"), at(ORD0, "export async function updateOrderStatus") - 2
d = ed("data/orders.ts", [(a0, a0), None, (a0 + 4, a0 + 17), None, (a0 + 21, a0 + 21), None, (a0 + 24, z0)], 96, 190, 1080, 19, "start", tid="pd")
o.append(d.html())
s1, s2 = at(ORD0, "const menus = await getMenus()"), at(ORD0, "const items: OrderItem[]")
o.append(d.tint(1, d.row(s1), 1, STO, 0.45))
o.append(d.tint(2, d.row(s2), 10, RUL, 0.32))
g = at(ORD0, "const orders = await getOrders()")
o.append(d.tint(1, d.row(g), 1, STO, 0.45))
tot = at(ORD0, "total: items.reduce")
o.append(d.tint(2, d.row(tot), 1, RUL, 0.32))
sv = at(ORD0, "await saveOrders([")
o.append(d.tint(1, d.row(sv), 1, STO, 0.45))
TX = 1220
o.append(tag(TX, d.cy(d.row(s1)), "메뉴를 읽어 와요", STO, 1, 28))
o.append(tag(TX, d.cy(d.row(s2) + 4), "메뉴가 있는지, 품절인지<br>보고 가격을 채워요", RUL, 2, 28, w=560))
o.append(tag(TX, d.cy(d.row(g)), "지금까지의 주문을 읽어요", STO, 1, 28))
o.append(tag(TX, d.cy(d.row(tot)), "합계를 내요", RUL, 2, 28))
o.append(tag(TX, d.cy(d.row(sv)), "파일에 적어요", STO, 1, 28))
o.append(caption(960, f"{b('갈색', STO)}은 저장, {b('초록', RUL)}은 규칙이에요. 초록만 떼어 내요", 3))
W("paint", o, "옮기기 전에 색부터 칠해요. addOrder를 줄마다 보면 하는 일이 둘이에요. 메뉴와 주문을 읽고 파일에 적는 줄은 저장이에요. 메뉴가 있는지, 품절인지 보고 가격을 채우고 합계를 내는 줄은 규칙이에요. 규칙 줄은 JSON 파일이 FastAPI로 바뀌어도 그대로예요. 나머지 줄은 번호와 시각을 붙여 주문 모양을 만드는 일이라 그대로 둬요. 초록 줄만 rules/order.ts로 옮겨요." + FOLD)

o = [sec("rules1")] + head(P2, "규칙은 필요한 것을 인자로 받아요")
a1, z1 = at(RULES, "export class OrderError"), len(RULES)
d = ed("rules/order.ts", [(a1, z1)], 96, 190, 1200, 25, tid="r1")
o.append(d.html())
i = d.row(at(RULES, "export function fillItems"))
o.append(d.under(1, i, "menus: MenuInfo[]", OR))
o.append(tag(1330, d.cy(i), "메뉴 목록은 부르는 쪽이<br>읽어서 넘겨요", OR, 1, 28, w=500))
o.append(d.lsp(2, d.row(at(RULES, "if (!menu)")), 6))
o.append(tag(1330, d.cy(d.row(at(RULES, "if (menu.soldOut)"))), "안 되는 까닭은<br>OrderError로 알려요", RUL, 2, 28, w=500))
o.append(lspot_off(3))
o.append(tag(1330, d.cy(d.row(at(RULES, "export function sumItems"))), "합계 계산도 여기로 와요", RUL, 3, 28))
o.append(why("getMenus를 여기서 부르면 규칙이 저장을 알게 돼요. 인자로 받으면 저장이 바뀌어도 그대로예요."))
W("rules1", o, "새 폴더 rules에 order.ts를 만들고 초록 줄을 옮겨요. fillItems는 손님이 고른 번호와 잔 수, 메뉴 목록을 받아서 이름과 가격을 채워요. 원래 코드는 안에서 getMenus를 불렀어요. 이제 메뉴 목록은 인자로 들어와요. 이 함수는 메뉴가 파일에서 왔는지 API에서 왔는지 몰라요. 없는 메뉴와 품절은 OrderError로 던져요. 상태 코드 400이나 화면 문구로 바꾸는 일은 입구가 해요. 1강의 check_order와 OrderError가 하던 일과 같아요." + FOLD.replace(" 코드의 ⋯ 줄은 접어 둔 자리이고,", ""))

o = [sec("rules2")] + head(P2, "10이라는 숫자는 이제 한 번만 적혀 있어요")
z2 = at(RULES, "export class OrderError") - 2
d = ed("rules/order.ts", [(1, 3), None, (13, z2)], 96, 180, 1180, 21, tid="r2")
o.append(d.html())
o.append(d.boxw(1, d.row(at(RULES, "MAX_QTY = 10")), "MAX_QTY = 10", RUL))
o.append(tag(1310, d.cy(d.row(at(RULES, "MAX_QTY = 10"))), "바꿀 곳은 이 줄이에요", RUL, 1, 30))
iq = d.row(at(RULES, "(lines) => lines.reduce"))
o.append(d.tint(2, iq - 1, 4, RUL, 0.32))
o.append(tag(1310, d.cy(iq) + 14, "장바구니에는 메뉴가 여러 개라<br>잔 수를 더해서 봐요", RUL, 2, 30, w=520))
im = d.row(at(RULES, "qtyMessage ="))
o.append(tag(1310, d.cy(im), "문구에도 숫자를 넣어 줘요", RUL, 2, 30))
o.append(tag(1310, d.cy(d.row(at(RULES, "import { z }"))), "zod는 불러도 돼요", GRAY, 3, 28))
o.append(why("zod는 값의 모양을 검사하는 도구예요. 화면도 저장도 아니라서 규칙 파일이 불러도 어디서나 돌아요."))
W("rules2", o, "같은 파일의 위쪽이에요. 두 벌이던 OrderSchema를 한 벌로 옮기고, 10은 MAX_QTY로 이름을 붙였어요. 문구도 이 이름을 써서 만들어요. 그래서 12잔으로 늘릴 때 고칠 곳은 한 줄이에요. 옮기면서 하나를 고쳤어요. 장바구니에 적었던 max(10)은 메뉴 하나의 잔 수만 봐서, 모카 10잔과 아메리카노 10잔을 함께 담으면 20잔이 들어왔어요. 그래서 refine으로 모든 메뉴의 잔 수를 더해서 봐요. refine은 우리가 적은 조건이 참이 아니면 뒤의 문구를 돌려주는 zod 함수예요. 규칙이 한 곳에 있으니 이런 빈틈도 한 번만 고치면 돼요. zod를 부르는 것은 괜찮을까요? 규칙 파일이 피해야 하는 것은 next, 화면, 저장이에요. zod는 값의 모양을 검사하는 도구라 Next.js가 없어도 돌아요. 1강의 order_rules.py는 라이브러리를 하나도 안 썼어요. 여기서는 zod 하나를 허락하기로 정한 거예요." + FOLD)

o = [sec("thin")] + head(P2, "옮긴 자리에는 부르는 줄만 남아요")
a2 = at(ORD1, "export async function addOrder"); z3 = at(ORD1, "export async function updateOrderStatus") - 2
d = ed("data/orders.ts", [(a2, z3)], 96, 196, 960, 24, tid="th")
o.append(d.html())
o.append(d.boxw(1, d.row(at(ORD1, "fillItems(lines")), "fillItems(lines, await getMenus())", RUL))
o.append(d.boxw(1, d.row(at(ORD1, "total: sumItems")), "sumItems(items)", RUL))
LN = FACTS["lines"]
o.append(p(f"position:absolute;left:1120px;top:200px;font-size:30px;font-weight:900;color:{INK}", "파일마다 줄 수", fade(2)))
SCALE = 6.2
for k, (f_, c, nm) in enumerate((("app/cart/actions.ts", ENT, "actions.ts"), ("app/api/orders/route.ts", ENT, "route.ts"), ("data/orders.ts", STO, "orders.ts"), ("rules/order.ts", RUL, "rules/order.ts"))):
    y = 270 + k * 150
    was, now = LN[f_]
    o.append(p(f"position:absolute;left:1120px;top:{y}px;font-family:{MONO};font-size:26px;font-weight:700;color:{c}", nm, fade(2)))
    if was:
        o.append(f'<div{WIPE(2)} style="position:absolute;left:1120px;top:{y + 42}px;width:{was * SCALE:.0f}px;height:24px;border-radius:6px;background:#D6DAE2"></div>')
        o.append(p(f"position:absolute;left:{1120 + was * SCALE + 14:.0f}px;top:{y + 36}px;font-size:24px;line-height:36px;color:{SUB}", f"{was}줄", fade(2)))
    yy = y + (74 if was else 42)
    o.append(f'<div{WIPE(3)} style="position:absolute;left:1120px;top:{yy}px;width:{now * SCALE:.0f}px;height:24px;border-radius:6px;background:{c}"></div>')
    o.append(p(f"position:absolute;left:{1120 + now * SCALE + 14:.0f}px;top:{yy - 6}px;font-size:24px;line-height:36px;font-weight:700;color:{c}", f"{now}줄" + ("" if was else " · 새 파일"), fade(3)))
T0, T1 = sum(v[0] for v in LN.values()), sum(v[1] for v in LN.values())
o.append(caption(935, f"네 파일을 더하면 {T0}줄에서 {T1}줄이에요. 줄 수를 줄이려고 나누는 것은 아니에요", 4))
W("thin", o, f"addOrder를 다시 봐요. 열 줄이던 규칙이 fillItems를 부르는 한 줄이 됐고, 합계도 sumItems를 불러요. 두 입구에서는 OrderSchema를 지우고 rules에서 불러와요. 줄 수를 세면 actions.ts는 {LN['app/cart/actions.ts'][0]}줄에서 {LN['app/cart/actions.ts'][1]}줄, route.ts는 {LN['app/api/orders/route.ts'][0]}줄에서 {LN['app/api/orders/route.ts'][1]}줄, orders.ts는 {LN['data/orders.ts'][0]}줄에서 {LN['data/orders.ts'][1]}줄이 됐어요. 대신 rules/order.ts {LN['rules/order.ts'][1]}줄이 새로 생겼어요. 회색 막대가 처음, 색 막대가 옮긴 뒤예요. 네 파일을 더하면 줄 수는 {sum(v[0] for v in LN.values())}줄에서 {sum(v[1] for v in LN.values())}줄로 거의 그대로예요.")

o = [sec("both")] + head(P2, "이제 99잔은 두 길에서 모두 막혀요")
o.append(cart_card(96, 210, 830, "two_doors_99", "장바구니에서 모카 99잔 주문", 1, 28))
t = T(994, 210, 830, rows("two_doors_99", 1), 23, attrs=rise(1), min_fs=22)
o.append(t.html())
o.append(t.box(2, t.find("HTTP 400"), "HTTP 400", RUL))
o.append(nbox(610, 660, 700, 150, "rules/order.ts", RUL, "MAX_QTY = 10", 2, tid="ru", fs=40, sfs=28, mono=True, fill="#EEF7F1"))
o.append(arrow(511, 472, 740, 652, ENT, 2, 6, 20))
o.append(arrow(1409, 480, 1180, 652, ENT, 2, 6, 20))
o.append(caption(890, "조금 전에 201이던 주문이에요. 두 답이 같은 파일에서 나왔어요", 3, RUL, 34))
W("both", o, "조금 전과 같은 주문 두 개를 다시 보내요. 장바구니는 그대로 막고, 201을 돌려주던 주문 API도 이제 400이에요. 두 입구가 rules/order.ts의 OrderSchema 하나를 부르기 때문이에요. 2잔 주문은 여전히 201로 들어와요. 모카 10잔과 아메리카노 10잔을 함께 넣은 20잔도 두 길에서 모두 막혀요. 실습에서는 2잔과 품절인 라떼도 보내 봐요." + REAL + CART)

o = [sec("words")] + head(P2, "규칙은 하나, 말하는 방법은 입구마다 달라요")
a3 = at(ACT1, "if (!result.success)"); a4 = at(ROUTE1, "if (!result.success)")
da = ed("app/cart/actions.ts", [(a3, a3 + 6)], 96, 240, 850, 24)
dr = ed("app/api/orders/route.ts", [(a4, a4 + 5)], 974, 240, 850, 24)
o.append(p(f"position:absolute;left:96px;top:192px;font-size:28px;font-weight:900;color:{ENT}", "장바구니는 칸마다 문구를 돌려줘요"))
o.append(p(f"position:absolute;left:974px;top:192px;font-size:28px;font-weight:900;color:{ENT}", "주문 API는 한 문장과 400을 돌려줘요"))
o += [da.html(), dr.html()]
o.append(da.under(1, da.row(at(ACT1, "flattenError")), "fieldErrors", OR))
o.append(dr.under(1, dr.row(at(ROUTE1, "status: 400")), "status: 400", OR))
y = max(da.top + da.h, dr.top + dr.h) + 50
o.append(cart_card(96, y, 850, "two_doors_11", "손님이 보는 문구", 2, 26))
t = T(974, y, 850, rows("two_doors_11", 1, cmd=False), 28, attrs=rise(2))
o.append(t.html())
o.append(caption(910, "무엇이 안 되는지는 규칙이 정하고, 어떻게 말할지는 입구가 정해요", 3, INK, 34))
W("words", o, "두 입구의 답이 달랐던 것을 봤나요? 장바구니는 어느 칸이 왜 틀렸는지 돌려줘요. 화면이 그 칸 옆에 빨간 글자로 보여 줘야 하니까요. 주문 API는 원래대로 한 문장과 400만 돌려줘요. 부르는 프로그램이 상태 코드를 보고 처리하기 때문이에요. 규칙을 모은다고 답까지 똑같이 만들 필요는 없어요. 무엇이 안 되는지는 규칙이 정하고, 어떻게 말할지는 입구가 정해요. API에서도 까닭을 알려 주고 싶다면 route.ts만 고치면 돼요." + REAL + CART)

o = [sec("screen")] + head(P2, "규칙 파일은 브라우저에서도 돌아요")
CL = F("components/CartList.tsx")
d = ed("components/CartList.tsx", [(1, 4), None, (at(CL, "const items"), at(CL, "sumItems(items)"))], 96, 190, 1000, 25)
o.append(d.html())
o.append(d.boxw(1, d.row(at(CL, "sumItems(items)")), "sumItems(items)", RUL))
o.append(tag(1130, d.cy(d.row(at(CL, "sumItems(items)"))), "화면의 합계도 같은 함수예요", RUL, 1, 30))
o.append(nbox(96, 700, 560, 180, "손님 브라우저", ENT, "장바구니의 합계를 보여 줘요", 2, fs=34, sfs=26))
o.append(nbox(1264, 700, 560, 180, "Next 서버", INK, "주문을 받을지 정해요", 3, fs=34, sfs=26))
o.append(nbox(770, 720, 380, 140, "rules/order.ts", RUL, None, 2, fs=32, mono=True, fill="#EEF7F1"))
o.append(arrow(666, 790, 760, 790, ENT, 2, 5, 18))
o.append(arrow(1254, 790, 1160, 790, INK, 3, 5, 18))
o.append(caption(930, "화면에 검사를 더해도 손님을 돕는 용도예요. 화면을 안 거치는 주문은 서버만 막을 수 있어요", 4, INK, 32))
W("screen", o, "CartList는 use client가 붙은 화면 조각이에요. 여기서 합계를 내던 reduce도 sumItems로 바꿨어요. 규칙 파일이 next나 파일 시스템을 부르지 않아서 브라우저에서도 그대로 돌아요. 이 앱의 화면은 합계만 내고, 10잔 검사는 장바구니에서 주문해도 서버에서 돌아요. Server Action은 서버의 함수니까요. 그러면 검사를 화면으로 옮겨도 될까요? 아니에요. 아까 99잔은 화면을 거치지 않고 들어왔어요. 화면에 검사를 더하면 손님이 빨리 알 수 있지만, 받을지 말지는 서버가 정해요. 같은 파일을 쓰니 두 곳의 답이 갈라지지 않아요.")
