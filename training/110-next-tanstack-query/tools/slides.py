# Slides of deck 110, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 캐시와 다시 받기"
POST1 = 'curl -s -X POST localhost:3000/api/orders -H "Content-Type: application/json" -d \'{"customer":"하늘","items":[{"menuId":1,"qty":2}]}\''
POST2 = 'curl -s -X POST localhost:3000/api/orders -H "Content-Type: application/json" -d \'{"customer":"바다","items":[{"menuId":3,"qty":1},{"menuId":4,"qty":1}]}\''
PATCH1 = 'curl -s -X PATCH localhost:3000/api/orders/1 -H "Content-Type: application/json" -d \'{"status":"완료"}\''


def B(left, top, w, st, h_css, url="localhost:3000/orders", attrs="", tid=None, y0=0):
    return Browser(left, top, w, st, url=url, h_css=h_css, attrs=attrs, tid=tid, y0=y0)


def label(x, y, text, color, order=None, size=24, mono=True):
    """A short label centred on x."""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translateX(-50%);font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, fade(order) if order else "")


def head_label(x, y, text, color, order=None, size=26):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-size:{size}px;font-weight:900;color:{color};white-space:nowrap", text, fade(order) if order else "")


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 17강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.22;color:#F6F5F1">TanStack Query:<br>조회와 캐시</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">서버에 있는 주문 목록을<br>새로 고침 없이 5초마다 받아요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("data/orders.json", "#7FA6F2", "Next 서버 · 주문의 주인"), ("QueryClient", "#7FD3D9", "캐시 · [\"orders\"]"), ("/orders", "#8FD6A8", "주문 현황 화면")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3", mono_title=k != 1))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
cov.append(p(f"position:absolute;left:{CX + 300}px;top:{170 + 150 + 30}px;font-family:{MONO};font-size:24px;font-weight:700;color:#E3A0C4", "5초마다", fade(4)))
W("cover", cov, "오늘은 서버에 있는 주문 목록을 TanStack Query로 받아 주문 현황 화면을 만들어요. 16강에서 장바구니를 Zustand에 담았죠. 장바구니는 내 브라우저가 주인이지만, 주문 목록은 서버의 data/orders.json이 주인이고 다른 손님이 주문하면 바뀌어요. 그래서 화면에 있는 건 언제든 낡을 수 있는 사본이에요. useQuery 하나로 받는 중, 실패, 다시 받기를 맡기고, 받은 데이터를 담아 두는 캐시를 들여다봐요. 이 덱은 수업 내용을 복습하도록 정리했어요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, @tanstack/react-query 5.108.7, Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "다른 손님이 주문해도 F5를 눌러야 내 화면에 나와요")
WB = [(96, "why_empty", "① /orders를 열어요", BRW), (700, "why_after", "② 하늘 님이 주문하고 10초 뒤", ERRC), (1304, "why_reload", "③ F5를 누르면", BRW)]
for k, (x, st, lab, c) in enumerate(WB):
    bw = B(x, 250, 520, st, 250, attrs=rise(1 + k) if k else "")
    o.append(head_label(x, 200, lab, c, 1 + k if k else None))
    o.append(bw.html())
    if st == "why_after":
        o.append(box(2, *bw.rect(domp(st, "아직 주문이 없어요"), 12), ERRC, 5, 12))
    if st == "why_reload":
        o.append(box(3, *bw.rect(domp(st, "1번"), 6), BRW, 5, 12))
tq_rows = trunc([("cmd", POST1), ("out", RES["whyPost"].strip())], 1728, 20)
tq, tqh, _ = term(96, 600, 1728, tq_rows, 20, "다른 터미널 · 14강의 POST /api/orders", rise(2))
o.append(tq)
o.append(caption(600 + tqh + 40, "React 13강처럼 useEffect로 한 번 받은 주문은, 서버가 바뀌어도 그대로예요", 4, SUB, 30))
W("why", o, "16강까지 만든 next-cafe에 주문 현황 화면 /orders를 만들어요. React 13강에서 배운 대로 useEffect 안에서 fetch로 /api/orders를 한 번 받아 그렸어요. 처음엔 주문이 없어요. 다른 터미널에서 14강처럼 curl로 하늘 님 주문을 넣어요. 서버의 data/orders.json에는 1번 주문이 생겼는데, 10초가 지나도 내 화면은 아직 주문이 없다고 해요. F5를 눌러야 1번이 나와요. 카운터에 띄워 둔 화면이라면 바리스타가 계속 F5를 눌러야 해요. 왜 이런지, 직접 고치려면 무엇이 필요한지 이어서 봐요." + SHOT + TERM)

# owner: cart vs orders
o = [sec("owner")] + head(P1, "장바구니는 내가 주인이고, 주문 목록은 서버가 주인이에요")
o.append(outline(None, 96, 220, 900, 620, BRW, 4, 22))
o.append(head_label(130, 244, "내 브라우저", BRW))
o.append(nbox(150, 320, 380, 200, "장바구니", ZUS, "Zustand (16강)", 1, fs=38))
o.append(tag(150, 560, "내가 담을 때만 바뀌어요", ZUS, 1, 26, lead=False))
o.append(tag(150, 600, "내가 주인이라 늘 맞아요", ZUS, 1, 26, lead=False))
o.append(nbox(580, 320, 380, 200, "주문 목록 사본", OLD, "화면에 그린 것", 3, fs=36, attrs=' id="copy"'))
o.append(tag(580, 560, "받은 뒤로 서버가 바뀌면", OLD, 3, 26, lead=False))
o.append(tag(580, 600, "모르는 채 낡아요", ERRC, 3, 26, lead=False))
o.append(outline(None, 1300, 220, 524, 620, SRV, 4, 22))
o.append(head_label(1334, 244, "Next 서버", SRV))
o.append(nbox(1350, 320, 424, 200, "data/orders.json", SRV, "주문의 진짜 주인", 2, fs=32, mono_title=True))
o.append(arrow(1340, 420, 980, 420, SRV, 2, 5, 20))
o.append(label(1160, 390, "GET /api/orders", SRV, 2, 22))
o.append(nbox(1350, 640, 424, 150, "다른 손님 · 바리스타", ERRC, "POST · PATCH", 4, fs=30))
o.append(arrow(1562, 632, 1562, 530, ERRC, 4, 5, 20))
o.append(caption(880, "서버 데이터는 받는 중, 실패, 낡음, 다시 받기를 챙겨야 해요", 5, INK, 34))
W("owner", o, "왜 이런 일이 생길까요. 16강의 장바구니는 내 브라우저에 있고 내가 담을 때만 바뀌어요. 내가 주인이라 화면과 값이 어긋날 일이 없어요. 주문 목록은 달라요. 진짜 주인은 Next 서버의 data/orders.json이고, 다른 손님이 주문하거나 바리스타가 완료를 누르면 서버에서 바뀌어요. 내 화면은 받아 온 순간의 사본이라 그 뒤의 변화를 몰라요. 이런 서버 데이터는 받는 중, 실패, 낡음, 다시 받기를 늘 챙겨야 해요. 이 일을 맡는 도구가 오늘 배우는 TanStack Query예요.")

# effect: the useEffect version needs
o = [sec("effect")] + head(P1, "useEffect로 직접 만들면 챙길 일이 네 가지예요")
EL = V("effect", "components/OrderBoard.tsx")
ee = ed("components/OrderBoard.tsx", left=96, top=190, w=1080, fs=19, lines=EL[6:31], a=6, lh=1.48)
o.append(ee.html())
for order, (a_, n_, c, t, yk) in enumerate([(1, 3, QRY, "① 받는 중 · 실패 · 받은 시각 state를 따로", 2), (8, 3, QRY, "② 실패하면 catch, 끝나면 finally", 9), (22, 2, REF, "③ 5초마다 다시: setInterval과 정리", 22.5)], 1):
    o.append(ee.tint(order, a_, n_, c, 0.24))
    o.append(tag(1210, ee.cy(yk), t, c, order, 26))
o.append(card(1210, 560, 614, 200, p(f"font-size:26px;font-weight:900;color:{ERRC}", "④ 같은 주문을 쓰는 컴포넌트가 하나 더")
         + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{INK};word-break:keep-all", "이 코드를 또 쓰고, 요청도 두 번 나가요 (20쪽)"), 4, ERRC))
W("effect", o, "React 13강과 14강에서 배운 것만으로 F5 없이 바뀌게 만들 수는 있어요. 대신 챙길 일이 많아요. 첫째, 주문, 받는 중, 실패, 받은 시각을 state 네 개로 따로 둬요. 둘째, fetch를 try로 감싸 실패하면 catch에서 표시하고, finally에서 받는 중을 꺼요. 셋째, 5초마다 다시 받으려면 setInterval을 걸고, 화면에서 사라질 때 clearInterval로 정리해야 해요. 넷째, 머리말에 주문 건수를 보여 주는 컴포넌트가 하나 더 생기면 이 코드를 또 쓰고, 같은 주소로 요청도 두 번 나가요. 이 네 가지를 한 번의 호출로 맡기는 게 useQuery예요." + PRET + " 그리는 부분(return)은 다음 줄부터 이어져요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("install")] + head(P2, "두 패키지를 설치해요. Devtools는 개발할 때만 보여요")
NI = NPMI.rstrip("\n").split("\n")
ni_tail = NI[next(i for i, l in enumerate(NI) if l.startswith("added")):]
rows = [("cmd", "npm install @tanstack/react-query @tanstack/react-query-devtools"), ("dim", f"npm warn … (eslint 버전 경고 {sum(1 for l in NI if l.startswith('npm warn'))}줄은 줄였어요)")] + [("out", l) for l in ni_tail]
ti, tih, til = term(96, 196, 1728, rows, 21, "~/next-cafe")
o.append(ti)
o.append(tint(1, 112, til(2) - 18, 1696, 36, "#7EE787", 0.16))
PJ = RES["packageJson"].rstrip("\n").split("\n")
pa = next(i for i, l in enumerate(PJ) if '"dependencies"' in l)
pb = next(i for i in range(pa, len(PJ)) if PJ[i].strip().startswith("}"))
pe = Ed(96, 196 + tih + 30, 1000, PJ[pa:pa + 5], fname="package.json", fs=22, start=pa + 1, path="next-cafe › package.json", attrs=rise(2))
o.append(pe.html().replace(">TSX</p>", ">{ }</p>"))
for i, l in enumerate(pe.lines):
    if "@tanstack" in l:
        o.append(pe.tint(2, i, 1, QRY, 0.28))
o.append(tag(1130, pe.cy(pe.find("react-query\"")), "useQuery, QueryClient가 든 본체", QRY, 2, 22))
o.append(tag(1130, pe.cy(pe.find("devtools")), "캐시를 들여다보는 도구 (22쪽)", QRY, 2, 22))
o.append(why("서버 데이터를 받는 일(받는 중, 실패, 다시 받기)을 직접 짜지 않고 한 도구에 맡겨요", 3))
W("install", o, "~/next-cafe에서 두 패키지를 설치해요. @tanstack/react-query가 본체이고, useQuery와 QueryClient가 여기 들어 있어요. TanStack Query는 예전 이름인 React Query로도 많이 불러요. @tanstack/react-query-devtools는 캐시에 무엇이 들었는지 보여 주는 개발용 도구예요. 설치하면 package.json의 dependencies에 두 줄이 생겨요. 위의 npm warn 줄들은 create-next-app이 넣은 eslint 버전 경고라 이번 설치와 상관없어요." + TERM + " npm install 출력은 README를 쓸 때 npm 10.9.9로 실제로 받은 출력이에요.")

# providers + layout
o = [sec("providers")] + head(P2, "app/providers.tsx에 QueryClient를 하나 만들고 앱을 감싸요")
pv = ed("app/providers.tsx", left=96, top=190, w=1010, fs=18, lh=1.45)
o.append(pv.html())
o.append(pv.tint(1, pv.find("useState("), 10, CACHE, 0.22))
o.append(pv.tint(2, pv.find("<QueryClientProvider"), 4, QRY, 0.22))
LY = F("app/layout.tsx")
la = next(i for i, l in enumerate(LY) if "<Providers>" in l)
lb = next(i for i, l in enumerate(LY) if "</Providers>" in l)
ly_lines = [l[6:] for l in LY[la:lb + 1]]
le = Ed(1150, 190, 674, ly_lines, fname="layout.tsx", fs=18, start=la + 1, path="app › layout.tsx", attrs=rise(3), clip=True, min_fs=15)
o.append(le.html())
o.append(le.tint(3, le.find("<Providers>"), 1, QRY, 0.3))
o.append(le.tint(3, le.find("</Providers>"), 1, QRY, 0.3))
o.append(le.tint(4, le.find("/orders"), 1, BRW, 0.3))
RY2 = le.top + le.h + 50
for k, (t, c, order) in enumerate([("① useState: 캐시 보관함을 처음 한 번만 (10쪽)", CACHE, 1), ("② QueryClientProvider로 앱을 감싸요", QRY, 2),
                                    ("③ layout은 서버 컴포넌트 그대로, Providers만 'use client'", QRY, 3), ("④ 메뉴 줄에 주문 현황 링크를 더해요", BRW, 4)]):
    o.append(tag(1150, RY2 + k * 52, t, c, order, 23, lead=False, w=674))
W("providers", o, "app/providers.tsx를 새로 만들어요. 맨 위에 use client를 적어요. QueryClient는 받은 데이터를 담아 두는 캐시 보관함이에요. useState에 함수로 넘겨서 처음 한 번만 만들어요. defaultOptions의 staleTime 60초는 4파트에서 봐요. QueryClientProvider에 이 보관함을 넘겨 감싸면, 그 아래 컴포넌트는 모두 같은 보관함을 써요. 16강의 CartStoreProvider도 여기 안으로 옮겼어요. 오른쪽은 app/layout.tsx예요. CartStoreProvider 자리를 Providers로 바꾸고, 메뉴 줄에 주문 현황 링크를 더했어요. layout은 metadata를 내보내는 서버 컴포넌트 그대로 두고, 브라우저에서 돌아야 하는 감싸개만 따로 파일로 뺀 거예요." + PRET + " layout.tsx는 바뀐 곳만 보여 주려고 들여쓰기를 줄였어요.")

# fetchOrders + useQuery
o = [sec("usequery")] + head(P2, "받는 함수를 따로 두고, useQuery에 캐시 이름과 함께 넘겨요")
oa = ed("lib/order-api.ts", left=96, top=210, w=830, fs=21)
o.append(oa.html())
o.append(oa.tint(1, oa.find("fetch("), 1, SRV, 0.24))
o.append(oa.tint(1, oa.find("throw"), 1, ERRC, 0.24))
o.append(tag(96, oa.top + oa.h + 40, "React 14강처럼 res.ok가 아니면 throw (12쪽)", ERRC, 1, 24, lead=False))
ob = ed("components/OrderBoard.tsx", left=970, top=210, w=854, fs=21, a=0, b=11)
o.append(ob.html())
for order, (needle, c, t) in enumerate([("queryKey", QRY, "캐시 칸의 이름 (11쪽)"), ("queryFn", SRV, "받는 함수"), ("refetchInterval", REF, "5초마다 다시 받기 (18쪽)")], 2):
    i = ob.find(needle)
    o.append(ob.tint(order, i, 1, c, 0.26))
o.append(tag(970, ob.top + ob.h + 40, "queryKey · queryFn · refetchInterval", QRY, 2, 24, lead=False, mono=True))
o.append(tag(970, ob.top + ob.h + 84, "돌려받는 값: data, isPending, isError, dataUpdatedAt", SUB, 3, 22, lead=False))
o.append(why("받는 법(queryFn)과 담을 칸(queryKey)만 알려 주면 언제 받을지는 useQuery가 정해요", 4))
W("usequery", o, "주문을 받아 오는 함수는 lib/order-api.ts에 따로 둬요. fetch로 /api/orders를 부르고, React 14강처럼 res.ok가 아니면 throw해요. 그다음 components/OrderBoard.tsx에서 useQuery를 불러요. 객체 하나를 넘기는데, queryKey는 받은 데이터를 담을 캐시 칸의 이름이고, queryFn은 그 데이터를 받는 함수예요. 괄호 없이 함수 이름만 넘겨요. refetchInterval 5000은 5초마다 다시 받으라는 뜻이에요. useQuery는 data, isPending, isError, dataUpdatedAt 같은 값을 돌려줘요. 하나씩은 3파트에서 봐요. useQuery는 hook이라 이 파일도 맨 위에 use client가 있어요." + PRET)

# the screen + curl
o = [sec("screen")] + head(P2, "주문을 넣으면 새로 고침 없이 5초 안에 화면에 나와요")
b1 = B(96, 250, 560, "orders_empty", 250)
o.append(head_label(96, 200, f"처음 열었을 때 · {timeof('orders_empty')}", BRW))
o.append(b1.html())
b2 = B(1264, 250, 560, "poll_after", 300, attrs=rise(2))
o.append(head_label(1264, 200, f"주문 뒤 첫 다시 받기 · {timeof('poll_after')}", BRW, 2))
o.append(b2.html())
o.append(box(3, *b2.rect(domp("poll_after", "1번"), 6), BRW, 5, 12))
o.append(arrow(690, 420, 1230, 420, REF, 2, 5, 20, dash=True))
o.append(label(960, 380, "refetchInterval: 5000", REF, 2, 24))
o.append(label(960, 462, "F5 없음", REF, 2, 24, mono=False))
ts_rows = trunc([("cmd", POST1), ("out", RES["postHaneul"].strip()), ("cmd", "curl -s localhost:3000/api/orders"), ("out", RES["curlOne"].strip())], 1728, 20)
ts, tsh, _ = term(96, 640, 1728, ts_rows, 20, "다른 터미널", rise(1))
o.append(ts)
W("screen", o, "npm run dev를 켜고 /orders를 열어요. 받은 시각과 아직 주문이 없다는 줄이 보여요. 화면을 연 채 다른 터미널에서 curl로 하늘 님 주문을 넣어요. 새로 고침하지 않아도 주문 뒤 첫 다시 받기 때 1번 하늘 님 줄이 나타나요. 이 화면에서는 " + f"{timeof('orders_empty')}에 처음 받았고 {timeof('poll_after')}에 주문이 보였어요." + " 브라우저가 받는 것과 같은 응답은 curl -s localhost:3000/api/orders로 볼 수 있어요. 5쪽의 useEffect 버전과 비교하면 state와 useEffect 자리에 useQuery 한 번이 들어갔어요." + SHOT + TERM + " 긴 출력 줄은 끝을 …로 줄였어요.")

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("client")] + head(P3, "QueryClient는 useState로 처음 한 번만 만들어요")
qa = ed("app/providers.tsx", left=96, top=200, w=860, fs=22, a=8, b=18)
o.append(qa.html())
o.append(qa.under(1, qa.find("useState("), "useState(", CACHE, 5))
CS = "  const [store] = useState(() => createCartStore());"
cs = Ed(1010, 200, 814, [CS.strip()], fname="CartStoreProvider.tsx", fs=21, start=12, path="components › CartStoreProvider.tsx (16강)", attrs=rise(2))
o.append(cs.html())
o.append(tag(1010, cs.top + cs.h + 36, "16강의 장바구니 store와 같은 모양이에요", ZUS, 2, 24, lead=False))
RY = 450
o.append(head_label(1010, RY - 8, "React가 다시 그릴 때마다 함수가 다시 불려요", SUB, 3, 24))
for k in range(3):
    x = 1010 + k * 280
    o.append(nbox(x, RY + 40, 240, 64, f"그리기 {k + 1}", SLATE, None, 3, fs=24))
o.append(head_label(1010, RY + 130, "useState(() => new …)", CACHE, 4, 22))
o.append(nbox(1010, RY + 170, 800, 64, "보관함 하나를 계속 써요", CACHE, None, 4, fs=26))
o.append(head_label(1010, RY + 256, "함수 안에 그냥 new QueryClient()", ERRC, 5, 22))
for k in range(3):
    o.append(nbox(1010 + k * 280, RY + 296, 240, 64, f"새 보관함 {k + 1}", ERRC, None, 5, fs=24))
o.append(why("다시 그릴 때마다 새 보관함을 만들면 받아 둔 주문이 비어요", 6))
W("client", o, "QueryClient를 왜 useState로 만들까요. React는 state가 바뀌거나 부모가 다시 그리면 컴포넌트 함수를 다시 불러요. 함수 안에 그냥 new QueryClient()라고 쓰면 다시 그릴 때마다 새 보관함이 생겨서, 그때까지 받아 둔 주문이 담긴 캐시가 비어요. useState에 함수를 넘기면 그 함수는 처음 한 번만 불리고, 다음부터는 처음 만든 보관함을 그대로 돌려줘요. 16강의 CartStoreProvider가 store를 만든 모양과 똑같아요. 파일 맨 위, 함수 밖에 만들면 안 되느냐고요. 그러면 Next 서버에서는 여러 손님의 요청이 보관함 하나를 같이 쓰게 돼요. TanStack Query 공식 문서의 Pages Router 예제도 이렇게 useState로 만들어요. App Router 안내는 같은 일을 getQueryClient라는 함수로 해요. 오른쪽 아래 그림은 이 규칙을 나타낸 그림이에요." + PRET)

# queryKey
o = [sec("querykey")] + head(P3, "queryKey는 캐시 칸의 이름이에요. 같은 이름이면 같은 칸을 봐요")
o.append(outline(None, 700, 230, 520, 560, CACHE, 4, 22))
o.append(head_label(730, 252, "QueryClient (캐시 보관함)", CACHE))
o.append(nbox(740, 320, 440, 170, '["orders"]', QRY, "주문 2건 · " + timeof("orders_two"), 1, fs=40, mono_title=True, tid="slot"))
o.append(nbox(740, 540, 440, 100, '["orders", 1]', OLD, None, 4, fs=30, mono_title=True))
o.append(p(f"position:absolute;left:740px;top:660px;width:440px;font-size:22px;color:{GRAY};line-height:1.4;word-break:keep-all", "주문 하나는 다른 이름의 칸에 담을 수 있어요 (이 덱에서는 만들지 않아요)", fade(4)))
o.append(nbox(96, 300, 460, 120, "OrderBoard", QRY, 'queryKey: ["orders"]', 2, fs=32))
o.append(nbox(96, 470, 460, 120, "OrderCount", QRY, 'queryKey: ["orders"]', 3, fs=32))
o.append(arrow(566, 360, 728, 390, QRY, 2, 5, 18))
o.append(arrow(566, 530, 728, 430, QRY, 3, 5, 18))
o.append(tag(96, 650, "같은 칸의 데이터를 같이 보고, 요청도 한 번 (20쪽)", QRY, 3, 24, lead=False))
dh, dhh = shot_img(1290, 300, 534, "dt_detail", (0, 622, 520, 668), rise(5))
o.append(head_label(1290, 252, "Devtools에서 본 칸 이름", QRY, 5, 24))
o.append(dh)
o.append(tag(1290, 300 + dhh + 40, "배열 하나가 칸 이름이에요", SUB, 5, 22, lead=False))
o.append(why("이름으로 칸을 찾으니, 어느 컴포넌트에서 불러도 같은 데이터를 나눠 써요", 6))
W("querykey", o, "QueryClient 안에는 칸이 여러 개 있고, queryKey가 그 칸의 이름이에요. OrderBoard가 queryKey에 [\"orders\"]를 주면, 받은 주문은 [\"orders\"] 칸에 담겨요. 머리말에서 주문 건수를 보여 주는 OrderCount가 같은 이름을 쓰면 같은 칸의 데이터를 같이 봐요. 이미 받는 중이면 새로 받지 않고 그 결과를 기다려요. 이름은 글자가 아니라 배열이에요. 나중에 주문 하나를 받을 때는 [\"orders\", 1]처럼 칸을 더 나눌 수 있어요. 오른쪽은 Devtools에서 본 실제 칸이에요." + DTL + " 가운데 그림은 캐시를 나타낸 그림이고, OrderCount는 20쪽의 실험에서 만든 컴포넌트예요.")

# queryFn and throw
o = [sec("queryfn")] + head(P3, "queryFn이 throw해야 useQuery가 실패로 알아요")
qf = ed("lib/order-api.ts", left=96, top=200, w=980, fs=24)
o.append(qf.html())
o.append(qf.lsp(1, qf.find("fetch("), 1, SRV))
o.append(qf.lsp(2, qf.find("if (!res.ok)"), 3, ERRC))
o.append(qf.lsp(3, qf.find("return res.json()"), 1, BRW))
o.append(lspot_off(4))
FX = 1160
o.append(nbox(FX, 210, 664, 110, "queryFn()", SRV, "fetchOrders", 1, fs=32, mono_title=True))
o.append(arrow(FX + 160, 330, FX + 160, 470, BRW, 3, 5, 18))
o.append(arrow(FX + 500, 330, FX + 500, 470, ERRC, 2, 5, 18))
o.append(nbox(FX, 480, 320, 130, "돌려줌", BRW, "data · 성공", 3, fs=30))
o.append(nbox(FX + 344, 480, 320, 130, "throw", ERRC, "error · 실패", 2, fs=30))
o.append(card(FX, 660, 664, 220, p(f"font-size:26px;font-weight:900;color:{ERRC}", "fetch는 404, 500에도 throw하지 않아요 (React 14강)")
         + p(f"margin-top:10px;font-family:{MONO};font-size:21px;color:{SUB}", short(logl(RES["typoLog"], "GET /api/order ")[0]["l"]))
         + p(f"margin-top:10px;font-size:23px;line-height:1.5;color:{INK};word-break:keep-all", "res.ok를 보고 직접 throw해야 실패로 넘어가요"), 4, ERRC))
W("queryfn", o, "queryFn은 데이터를 받는 함수예요. useQuery는 이 함수가 값을 돌려주면 성공으로, throw하면 실패로 봐요. 그런데 React 14강에서 봤듯이 fetch는 서버가 404나 500으로 답해도 throw하지 않아요. 응답이 왔으니 성공이라고 보는 거예요. 그래서 res.ok가 아니면 직접 throw해야 해요. 이 줄을 빼면 404 응답 본문을 주문 목록으로 알고 그리려다 엉뚱한 화면이 돼요. 오른쪽 아래 줄은 주소를 /api/order로 잘못 적었을 때 dev 터미널에 찍힌 실제 줄이에요. 21쪽에서 이어서 봐요." + PRET + TERM)

# three branches
o = [sec("branches")] + head(P3, "isPending, isError, data 세 갈래로 나눠 그려요")
BR = ob_lines = F("components/OrderBoard.tsx")
bi = next(i for i, l in enumerate(BR) if "if (isPending)" in l)
be = ed("components/OrderBoard.tsx", left=96, top=196, w=1728, fs=19, a=bi, b=bi + 12)
o.append(be.html())
for order, (needle, c) in enumerate([("if (isPending)", QRY), ("if (isError)", ERRC), ("return (", BRW)], 1):
    i = max(k for k, l in enumerate(be.lines) if l.startswith("  return (")) if needle == "return (" else be.find(needle)
    o.append(be.tint(order, i, 1, c, 0.3))
BY = be.top + be.h + 70
for k, (st, lab, c) in enumerate([("typo_wait", "isPending · 받는 중", QRY), ("typo_err", "isError · 세 번 더 해 보고 실패", ERRC), ("orders_two", "성공 · data로 그리기", BRW)]):
    x = 96 + k * 600
    bb = B(x, BY, 528, st, 190, attrs=rise(k + 1), y0=80)
    o.append(head_label(x, BY - 44, lab, c, k + 1, 24))
    o.append(bb.html())
W("branches", o, "useQuery가 돌려주는 값으로 화면을 세 갈래로 나눠요. 처음 받는 동안은 isPending이 true라 주문을 불러오는 중이라는 줄을 그려요. 실패하면 isError가 true예요. 바로 실패가 되지 않고 세 번 더 해 본 뒤에 그래요(21쪽). 둘 다 아니면 data에 주문 배열이 들어 있어요. 위의 두 if를 먼저 적어 두면 그 아래에서 TypeScript도 data가 있다고 알아요. 빼면 30쪽의 오류가 나요. 왼쪽 두 화면은 주소를 /api/order로 잘못 적어 실패하게 만든 화면이에요." + PRET + SHOT)

# dataUpdatedAt
o = [sec("updated")] + head(P3, "dataUpdatedAt은 마지막으로 받은 시각이에요")
ul = ed("components/OrderBoard.tsx", left=96, top=200, w=1728, fs=26, a=next(i for i, l in enumerate(BR) if "dataUpdatedAt)" in l) - 1, b=next(i for i, l in enumerate(BR) if "dataUpdatedAt)" in l) + 2)
o.append(ul.html())
o.append(ul.under(1, 1, "dataUpdatedAt", QRY, 5))
o.append(tag(96, ul.top + ul.h + 40, "받은 시각(밀리초 숫자)을 우리 말 시각으로 바꿔 보여 줘요", QRY, 1, 26, lead=False))
TY = 560
seq = [("orders_empty", "처음"), ("poll_before", "+5초"), ("poll_after", "+10초"), ("orders_two", "+15초")]
for k, (st, lab) in enumerate(seq):
    x = 96 + k * 440
    im, ih = shot_img(x, TY, 400, st, (70, 322, 560, 378), rise(2))
    o.append(head_label(x, TY - 44, lab, REF, 2, 24))
    o.append(im)
    if k < 3:
        o.append(arrow(x + 404, TY + 30, x + 436, TY + 30, REF, 2, 4, 12))
o.append(tag(96, TY + 130, "주문이 그대로여도 다시 받으면 시각이 바뀌어요", REF, 3, 26, lead=False))
o.append(tag(96, TY + 180, "toLocaleTimeString(\"ko-KR\"): 내 컴퓨터 시계로 \"오후 2:09:44\" 모양", SUB, 3, 22, lead=False))
o.append(why("화면이 낡았는지 손님과 바리스타가 시각으로 바로 알아요", 4))
W("updated", o, "useQuery는 data와 함께 dataUpdatedAt도 돌려줘요. 마지막으로 받아 온 시각이고 1970년부터 센 밀리초 숫자예요. new Date로 날짜로 만들고 toLocaleTimeString에 ko-KR을 주면 오후 몇 시 몇 분 몇 초 모양이 돼요. 이 화면에서는 " + " → ".join(timeof(s) for s, _ in seq) + "로 5초마다 바뀌었어요. 주문이 그대로여도 다시 받으면 시각이 바뀌어요. 그래서 이 줄만 봐도 화면이 지금도 살아 있는지 알 수 있어요. 시각은 내 컴퓨터 시계로 찍혀서 수강생 화면과 달라요." + PRET + SHOT)

# the first HTML
o = [sec("firsthtml")] + head(P3, "처음 받은 HTML에는 주문 대신 \"불러오는 중\"만 있어요")
tg_rows = [("cmd", 'curl -s localhost:3000/orders | grep -o "주문을 불러오는 중이에요"')] + [("out", l) for l in RES["curlGrep"]]
tg, tgh, tgl = term(96, 200, 1728, tg_rows, 26, "~/next-cafe")
o.append(tg)
o.append(tint(1, 112, tgl(1) - 20, 1696, 40, "#E3B341", 0.22))
FY = 200 + tgh + 80
steps = [("HTML", "불러오는 중", SRV), ("JS 실행", "useQuery 시작", BRW), ("GET /api/orders", "주문 JSON", SRV), ("다시 그리기", "주문 줄", BRW)]
for k, (t, s, c) in enumerate(steps):
    x = 96 + k * 446
    o.append(nbox(x, FY, 400, 140, t, c, s, 2 + k, fs=30))
    if k < 3:
        o.append(arrow(x + 404, FY + 70, x + 442, FY + 70, c, 2 + k + 1, 4, 14))
o.append(card(96, FY + 190, 1728, 150, p(f"font-size:26px;line-height:1.55;color:{INK};word-break:keep-all", f'6강의 /menu는 서버 컴포넌트라 메뉴가 HTML에 들어 있었어요. <b style="color:{QRY}">useQuery는 브라우저에서 받아서</b> 주문은 HTML에 없어요. build의 Route 표에서도 /orders는 ○(미리 만든 HTML)예요.'), 6))
W("firsthtml", o, "/orders를 curl로 받아 보면 주문 대신 주문을 불러오는 중이라는 줄이 들어 있어요. useQuery는 브라우저에서 도는 hook이에요. 그래서 처음 받은 HTML에는 isPending일 때의 화면만 있고, 브라우저가 JS를 실행한 뒤에 /api/orders를 따로 받아 다시 그려요. 6강의 메뉴판은 서버 컴포넌트에서 받아서 소스 보기에도 메뉴가 있었죠. 그래서 검색에 나와야 하는 메뉴판은 서버 컴포넌트가, 열어 둔 채 계속 바뀌는 주문 현황은 useQuery가 맞아요. 25쪽에서 다시 비교해요." + TERM)

# =====================================================================================================================
# Part 4: cache and refetch
# =====================================================================================================================
o = [sec("fresh")] + head(P4, "받은 데이터는 신선했다가, staleTime이 지나면 낡은 것으로 쳐요")
TL_X, TL_W, TL_Y = 160, 1300, 320
o.append(f'<div{WIPE(1)} style="position:absolute;left:{TL_X}px;top:{TL_Y}px;width:{TL_W * 0.6:.0f}px;height:56px;border-radius:12px 0 0 12px;background:{CACHE}"></div>')
o.append(f'<div{WIPE(2)} style="position:absolute;left:{TL_X + TL_W * 0.6:.0f}px;top:{TL_Y}px;width:{TL_W * 0.4:.0f}px;height:56px;border-radius:0 12px 12px 0;background:#C7CBD3"></div>')
o.append(p(f"position:absolute;left:{TL_X + 20}px;top:{TL_Y + 8}px;font-size:28px;font-weight:900;color:#FFFFFF", "신선 (fresh)", fade(1)))
o.append(p(f"position:absolute;left:{TL_X + TL_W * 0.6 + 20:.0f}px;top:{TL_Y + 8}px;font-size:28px;font-weight:900;color:{INK}", "낡음 (stale)", fade(2)))
for t, x in (("받은 순간", TL_X), ("60초 (staleTime)", TL_X + TL_W * 0.6)):
    o.append(p(f"position:absolute;left:{x:.0f}px;top:{TL_Y + 70}px;transform:translateX(-50%);font-size:24px;font-weight:700;color:{SUB};white-space:nowrap", t))
o.append(card(160, 520, 620, 240, p(f"font-size:28px;font-weight:900;color:{CACHE}", "신선할 때 화면에 다시 나오면")
         + p(f"margin-top:12px;font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", "캐시를 바로 보여 주고 서버에 묻지 않아요"), 1, CACHE))
o.append(card(840, 520, 620, 240, p(f"font-size:28px;font-weight:900;color:{OLD}", "낡았을 때 화면에 다시 나오면")
         + p(f"margin-top:12px;font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", "캐시를 먼저 보여 주고, 뒤에서 다시 받아 바꿔요"), 2, OLD))
fi, fih = shot_img(1560, 320, 200, "dt_detail", (1866, 500, 2000, 620), rise(3))
o.append(fi)
o.append(tag(1560, 320 + fih + 36, "Devtools의 표시", CACHE, 3, 22, lead=False))
o.append(card(160, 800, 1300, 130, p(f"font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", f'낡았다고 바로 받지는 않아요. <b style="color:{REF}">받을 기회</b>(화면에 다시 나올 때, 창으로 돌아올 때, refetchInterval)가 와야 받아요.'), 4))
W("fresh", o, "TanStack Query는 받은 데이터를 신선한 것과 낡은 것으로 나눠요. 받은 순간부터 staleTime 동안은 신선해요. 우리는 providers.tsx에서 60초로 정했어요. 신선한 동안 같은 칸을 쓰는 화면이 다시 나오면 서버에 묻지 않고 캐시를 바로 보여 줘요. 60초가 지나면 낡은 것으로 쳐요. 그래도 바로 다시 받지는 않아요. 화면에 다시 나올 때, 다른 창에 갔다가 돌아올 때, refetchInterval 같은 받을 기회가 와야 받아요. 그동안은 캐시를 먼저 보여 주고 뒤에서 받아 바꿔요. staleTime을 정하지 않으면 0이라 받자마자 낡은 것이 돼요." + DTL + " 막대 그림은 이 규칙을 나타낸 그림이에요.")

# staleTime 60 s, measured
o = [sec("staletime")] + head(P4, "refetchInterval을 빼 보면 staleTime 60초가 보여요")
F0 = RES["niFirst"]["t"]
NL = [x for x in RES["niLog"] if re.search(r"(GET|POST) /(api/orders|orders|menu)\b", x["l"]) and x["t"] >= F0 - 0.05]
nrows = [("dim", f"{x['t'] - F0:5.1f}초  " + short(x["l"])) for x in NL]
tn, tnh, tnl = term(96, 196, 1000, nrows, 22, "npm run dev (refetchInterval을 지운 OrderBoard)")
o.append(tn)
for i, (k, l) in enumerate(nrows):
    if "GET /api/orders" in l:
        o.append(tint(1, 112, tnl(i) - 17, 968, 33, "#E3A0C4", 0.25))
back = [x for x in NL if x["l"].strip().startswith("GET /orders")]
bk = B(1150, 236, 674, "ni_back", 220, attrs=rise(2), y0=70)
o.append(head_label(1150, 190, f"{back[0]['t'] - F0:.1f}초에 돌아왔을 때 (신선)", CACHE, 2, 24))
o.append(bk.html())
o.append(box(2, *bk.rect(domp("ni_back", "아직 주문이 없어요"), 12), CACHE, 5, 12))
by2 = 236 + bk.h + 90
bk2 = B(1150, by2, 674, "ni_back60", 220, attrs=rise(3), y0=70)
o.append(head_label(1150, by2 - 46, f"{back[1]['t'] - F0:.1f}초에 돌아왔을 때 (낡음)", OLD, 3, 24))
o.append(bk2.html())
o.append(box(3, *bk2.rect(domp("ni_back60", "1번"), 6), BRW, 5, 12))
ZL = [x for x in RES["zLog"] if re.search(r"GET /(api/orders|orders)\b", x["l"])][-2:]
zt, zth, _ = term(96, 196 + tnh + 90, 1000, [("dim", f"{x['t'] - ZL[0]['t']:5.1f}초  " + short(x["l"])) for x in ZL], 22, "staleTime: 0으로 바꾸고 같은 일을", rise(4))
o.append(head_label(96, 196 + tnh + 44, "staleTime 0이면 돌아오자마자 다시 받아요", OLD, 4, 24))
o.append(zt)
W("staletime", o, "staleTime만 따로 보려고 OrderBoard에서 refetchInterval 줄을 지웠어요. 0초에 /orders가 처음 주문을 받고, 곧바로 curl로 하늘 님 주문을 넣었어요. 화면은 그대로예요. 메뉴에 갔다가 몇 초 뒤 돌아와도 그대로이고, dev 터미널에 GET /api/orders도 찍히지 않아요. 받은 지 60초가 안 돼서 신선하니 캐시를 보여 준 거예요. 60초가 지나 다시 돌아오면 그때 GET /api/orders가 찍히고 1번 하늘 님이 나와요. staleTime을 0으로 바꾸면 돌아오자마자 다시 받아요. 왼쪽 터미널 줄 앞의 초는 처음 /api/orders를 받은 때부터 센 시간이고, 실험을 돌린 스크립트가 붙인 표시예요. 아래 터미널은 돌아온 GET /orders 줄부터 셌어요." + SHOT + TERM)

# refetchInterval 5 s
o = [sec("interval")] + head(P4, "refetchInterval은 신선하든 낡든 5초마다 다시 받아요")
IY = 300
o.append(f'<div style="position:absolute;left:160px;top:{IY}px;width:1600px;height:6px;border-radius:3px;background:{LINE}"></div>')
ticks = [("orders_empty", "처음"), ("poll_before", "+5초"), ("poll_after", "+10초"), ("orders_two", "+15초")]
for k, (st, lab) in enumerate(ticks):
    x = 300 + k * 440
    o.append(f'<div{fade(1 + k) if k else ""} style="position:absolute;left:{x - 14}px;top:{IY - 11}px;width:28px;height:28px;border-radius:50%;background:{REF}"></div>')
    o.append(p(f"position:absolute;left:{x}px;top:{IY - 60}px;transform:translateX(-50%);font-size:26px;font-weight:900;color:{REF};white-space:nowrap", f"{lab} · {timeof(st)}", fade(1 + k) if k else ""))
    im, ih = shot_img(x - 205, IY + 50, 410, st, (40, 320, 1080, 700), rise(1 + k) if k else "")
    o.append(im)
o.append(dot(300 + 440 + 220, IY - 110, "POST 하늘", ERRC, fade(1), 22))
o.append(arrow(300 + 440 + 220, IY - 86, 300 + 440 + 220, IY - 12, ERRC, 1, 4, 12))
o.append(dot(300 + 880 + 220, IY - 110, "POST 바다 · PATCH 1", ERRC, fade(2), 22))
o.append(arrow(300 + 880 + 220, IY - 86, 300 + 880 + 220, IY - 12, ERRC, 2, 4, 12))
o.append(caption(580, "주문이 들어온 때와 상관없이, 다음 5초 차례에 화면이 따라와요", 4, INK, 32))
o.append(why("열어 둔 채 계속 바뀌는 화면은 받을 기회를 기다리지 않고 직접 정해요", 5))
W("interval", o, "주문 현황처럼 열어 둔 채 보는 화면은 받을 기회가 잘 오지 않아요. 화면을 옮기지도 않고 창을 바꾸지도 않으니까요. refetchInterval 5000은 신선하든 낡든 5초마다 다시 받으라는 뜻이에요. 위의 네 칸은 실제로 5초 간격으로 찍힌 화면이에요. 하늘 님 주문은 +5초 차례가 지난 직후에 들어와서 +10초 차례에 보였고, 바다 님 주문과 1번 완료는 +15초 차례에 함께 보였어요. 그래서 화면은 길게는 5초까지 늦을 수 있어요. staleTime과 refetchInterval은 따로 움직여요. staleTime은 얼마 동안 믿을지, refetchInterval은 몇 초마다 받을지예요." + SHOT)

# dev log every 5 s
o = [sec("devlog")] + head(P4, "dev 터미널에 GET /api/orders가 5초에 한 줄씩 찍혀요")
DL = RES["devLesson"]
g0 = next(i for i, x in enumerate(DL) if "GET " in x["l"])   # startup lines carry the server's own clock
cut = next((i for i in range(g0 + 1, len(DL)) if DL[i]["t"] < DL[i - 1]["t"]), len(DL))   # the Devtools step restarts the clock
PL = logl(DL[:cut], "GET /api/orders")
# the browser's own refetches: lines about 5 s apart (curl's lines fall between them)
pl = [PL[-1]]
for x in reversed(PL[:-1]):
    if abs(pl[0]["t"] - x["t"] - 5.0) < 0.4:
        pl.insert(0, x)
    if len(pl) == 6:
        break
prow = [("out", short(x["l"])) for x in pl]
tp, tph, tpl = term(96, 210, 1200, prow, 26, "~/next-cafe · npm run dev")
o.append(tp)
for i in range(1, len(pl)):
    o.append(tag(1330, tpl(i), f"+{pl[i]['t'] - pl[i - 1]['t']:.1f}초", REF, 1, 25))
o.append(tag(96, 210 + tph + 50, "화면을 열어 둔 동안 쉬지 않고 찍혀요", REF, 2, 28, lead=False))
o.append(tag(96, 210 + tph + 100, "줄 끝의 시간은 Next 서버가 답하는 데 걸린 시간이에요", SUB, 2, 24, lead=False))
o.append(card(96, 820, 1728, 120, p(f"font-size:25px;line-height:1.5;color:{INK};word-break:keep-all", f'다른 탭을 보고 있으면 멈췄다가 돌아오면 다시 받아요. 뒤에 있는 탭에서도 받으려면 <span style="font-family:{MONO};color:{REF}">refetchIntervalInBackground: true</span>를 더해요.'), 3))
W("devlog", o, "주문 현황을 열어 둔 채 npm run dev 터미널을 보면 GET /api/orders 줄이 5초에 하나씩 늘어요. 오른쪽 숫자는 앞 줄과의 간격이에요. useQuery가 브라우저에서 5초마다 같은 주소를 다시 부르는 거예요. 줄 끝의 몇 ms는 Next 서버가 data/orders.json을 읽어 답하는 데 걸린 시간이에요. 다른 탭을 보고 있으면 TanStack Query가 받기를 멈췄다가 탭으로 돌아오면 다시 받아요. 이건 refetchIntervalInBackground 옵션이 기본으로 false라서예요. 이 줄을 보면 화면을 몇 개 열어 두었을 때 서버가 얼마나 바쁜지도 짐작할 수 있어요(32쪽)." + TERM + " 줄 사이 간격은 실험 스크립트가 줄마다 잰 시각으로 계산했어요.")

# same key, one request
o = [sec("onekey")] + head(P4, "같은 queryKey를 쓰는 컴포넌트가 둘이어도 요청은 하나예요")
tb_ = B(96, 236, 560, "twice-query", 420)
o.append(head_label(96, 190, "OrderCount와 OrderBoard", QRY, None, 24))
o.append(tb_.html())
o.append(box(1, *tb_.rect(domp("twice-query", "주문 2건"), 6), QRY, 5, 10))
def gap_rows(lines):
    g = [x for x in logl(lines, "GET /api/orders")]
    out, prev = [], None
    for x in g[-6:]:
        out.append(("out", f"{x['t'] - g[0]['t']:5.1f}초  " + short(x["l"])[:31]))
    return out
te, teh, _ = term(720, 236, 1104, gap_rows(RES["twice-effect"]), 21, "useEffect 두 개 · 같은 5초에 두 줄", rise(2))
o.append(te)
tq2, tq2h, _ = term(720, 236 + teh + 30, 1104, gap_rows(RES["twice-query"]), 21, "useQuery 두 개 · 같은 5초에 한 줄", rise(3))
o.append(tq2)
nE = len(logl(RES["twice-effect"], "GET /api/orders"))
nQ = len(logl(RES["twice-query"], "GET /api/orders"))
o.append(tag(720, 236 + teh + 30 + tq2h + 44, f"화면을 16초 열어 둔 동안: useEffect {nE}번, useQuery {nQ}번", REF, 4, 26, lead=False))
W("onekey", o, "머리말에 주문 건수를 보여 주는 OrderCount를 하나 더 만들었어요. OrderBoard와 같은 queryKey [\"orders\"]로 useQuery를 불러요. 두 컴포넌트를 같은 화면에 둬도 dev 터미널에는 5초에 GET /api/orders가 한 줄만 찍혀요. 같은 칸을 보니 요청도 하나를 같이 써요. 같은 두 컴포넌트를 5쪽처럼 useEffect로 만들면 5초마다 두 줄이 찍혀요. 화면을 16초 열어 둔 동안 " + f"useEffect는 {nE}번, useQuery는 {nQ}번 받았어요." + " useEffect 쪽 첫 줄들이 더 많은 건 개발 중에 React가 effect를 한 번 더 실행해 보기 때문이에요(React 9강의 StrictMode). OrderCount는 이 비교를 위해 만든 실험용 컴포넌트예요." + SHOT + TERM + " 줄 앞의 초는 첫 줄부터 센 시간이고 실험 스크립트가 붙인 표시예요. useEffect 쪽은 10줄 가운데 마지막 6줄만 옮겼어요.")

# retries
o = [sec("retry")] + head(P4, "실패하면 바로 포기하지 않고 세 번 더 해 봐요")
TL = logl(RES["typoLog"], "GET /api/order ")
t0r = TL[0]["t"]
rrows = [("cmd", "(lib/order-api.ts의 주소를 /api/order로 잘못 적었어요)")] + [("err", f"{x['t'] - t0r:5.1f}초  " + short(x["l"])) for x in TL]
tr_, trh, trl = term(96, 200, 1100, rrows, 23, "~/next-cafe · npm run dev")
o.append(tr_)
for i in range(2, len(rrows)):
    o.append(tag(1220, trl(i), f"{i - 1}번 더 · {round(TL[i - 1]['t'] - t0r, 1) - round(TL[i - 2]['t'] - t0r, 1):.1f}초 쉬고", ERRC, i - 1, 22))
w1 = B(96, 200 + trh + 60, 520, "typo_wait", 230, attrs=rise(1))
o.append(head_label(96, 200 + trh + 20, "그동안은 isPending", QRY, 1, 24))
o.append(w1.html())
w2 = B(700, 200 + trh + 60, 520, "typo_err", 230, attrs=rise(4))
o.append(head_label(700, 200 + trh + 20, f"약 {RES['typoErrAt'] - t0r:.0f}초 뒤 isError", ERRC, 4, 24))
o.append(w2.html())
o.append(arrow(624, 200 + trh + 200, 690, 200 + trh + 200, ERRC, 4, 4, 14))
o.append(card(1290, 200 + trh + 60, 534, 230, p(f"font-size:24px;line-height:1.55;color:{INK};word-break:keep-all", f'잠깐 끊긴 와이파이는 다시 해 보면 대개 돼요. 횟수는 <span style="font-family:{MONO};color:{ERRC}">retry</span> 옵션으로 바꿔요.'), 5))
W("retry", o, "queryFn이 throw하면 TanStack Query는 바로 실패로 보지 않아요. 기본으로 세 번 더 해 봐요. 사이에는 1초, 2초, 4초쯤 쉬어요. 주소를 /api/order로 잘못 적고 열어 보면 dev 터미널에 404 줄이 네 번 찍혀요. 그동안 화면은 받는 중이고, " + f"약 {RES['typoErrAt'] - t0r:.0f}초 뒤에" + " 마지막 시도까지 실패하면 isError가 돼서 불러오지 못했다는 줄로 바뀌어요. 잠깐 끊긴 와이파이처럼 다시 하면 되는 실패가 많아서 그래요. 그래서 문제 해결 표에서 불러오지 못했다는 줄이 늦게 뜬다고 했어요. 횟수는 retry 옵션으로 바꿀 수 있어요." + SHOT + TERM + " 줄 앞의 초는 첫 시도부터 센 시간이고 실험 스크립트가 붙인 표시예요.")
