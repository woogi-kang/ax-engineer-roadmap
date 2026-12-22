# Slides of deck 111, cover to part 4. Run through gen.py, which defines the helpers.
P1, P2, P3, P4 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 서버에서 미리 받기"
ADMIN = "localhost:3000/admin/orders"
ORDERS = "localhost:3000/orders"
SC = RES["scenes"]
TLS = RES["timelines"]


def R(shot, kind, needle, nth=0):
    hits = [x["rect"] for x in RES["rects"][shot][kind] if needle in x["text"] and x["rect"][2] > 0]
    return hits[nth]


def adm(left, top, w, shot, h_css=None, y0=0, url=ADMIN, attrs=""):
    return Browser(left, top, w, shot, url=url, h_css=h_css or (440 - y0), y0=y0, attrs=attrs)


def term_rows(lines, cmd=None, kind="out"):
    return ([("cmd", cmd)] if cmd else []) + [(kind, l) for l in lines]


def curl_rows(state, idx):
    """Real curl runs from tools/demo.js: (cmd, out lines)."""
    c = RES["html"][state]["curl"][idx]
    return [("cmd", c["cmd"])] + [("out", l.strip() if re.fullmatch(r"\s*\d+\s*", l) else l) for l in c["out"].rstrip("\n").split("\n")]


T0 = TLS["start"][0]
DEV0 = devlines(T0["dev"])

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 18강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:84px;font-weight:900;line-height:1.14;color:#F6F5F1">TanStack Query:<br>변경과 미리 불러오기</h1>',
       '<p style="font-size:36px;line-height:1.45;color:#BFC6D4">버튼으로 주문을 완료로 바꾸고<br>첫 HTML부터 목록을 채워요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("useMutation", "#F2B65E", "mutate(1) → PATCH"), ("invalidateQueries", "#6FD0D8", '["orders"] 다시 받기'), ("prefetchQuery", "#B9A6F2", "서버에서 미리 받기")]):
    cov.append(nbox(CX, 170 + k * 260, 560, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3", mono_title=True))
for k in range(2):
    cov.append(arrow(CX + 280, 170 + k * 260 + 150, CX + 280, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "오늘은 17강에서 읽기만 하던 주문 목록에 쓰기를 더해요. 가게 쪽 주문 관리 화면에서 버튼을 누르면 주문이 완료로 바뀌어요. 바꾸는 일은 useMutation이 맡고, 바꾼 뒤에는 invalidateQueries로 같은 키를 쓰는 화면을 다시 받게 해요. 끝으로 서버 컴포넌트에서 주문을 미리 받아 첫 HTML부터 목록이 차 있게 만들어요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, @tanstack/react-query 5.108.7, Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "주문 현황은 보기만 해요. 완료로 바꾸려면 curl을 쳐야 해요")
bw = Browser(96, 196, 640, "orders_before", url=ORDERS, h_css=440)
o.append(bw.html())
o.append(box(1, *bw.rect(R("orders_before", "status", "준비 중", 0), 6), READ, 5, 10))
o.append(tag(780, 300, "17강의 /orders: 5초마다 받아서 보여 줘요", READ, 1, 28, lead=False))
o.append(tag(780, 360, "버튼이 없어요", READ, 1, 28, lead=False))
o.append(card(780, 430, 1044, 190, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "주문을 다 만들면 직원이 터미널을 열고 14강의 PATCH를 쳐요")
              + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "주문 하나에 명령 한 줄이에요. 손님이 몰리면 못 해요"), 2, WRITE))
PC = caps("07-patch-curl.txt").split("\n")
rows = trunc([("cmd", PC[0][2:]), ("out", PC[1])], 1728, 20)
tp, tph, tpl = term(96, 196 + bw.h + 30, 1728, rows, 20, "터미널", rise(3))
o.append(tp)
o.append(underline(3, 96 + 24 + tw("$ ", 20) + tw("curl -X ", 20), 96 + 24 + tw("$ ", 20) + tw("curl -X PATCH", 20), tpl(0) + 16, WRITE, 4))
W("why", o, "17강에서 만든 주문 현황 화면이에요. 실습처럼 orders.json을 비우고 주문 세 개를 새로 넣어서 번호가 1, 2, 3이에요. useQuery가 5초마다 주문을 다시 받아서 보여 주지만, 보기만 해요. 주문을 다 만들었다고 표시하려면 14강에서 만든 PATCH /api/orders/1을 curl로 쳐야 해요. 주문 하나에 명령 한 줄이에요. 손님이 몰리는 시간에 터미널을 붙잡고 있을 수는 없어요. 그래서 가게 쪽 화면에 완료로 바꾸기 버튼을 만들어요." + SHOT + TERM)

o = [sec("why2")] + head(P1, "버튼에서 PATCH만 부르면, 서버는 완료인데 화면은 준비 중이에요")
PL = F("plain:components/OrderAdmin.tsx")
i0 = next(i for i, l in enumerate(PL) if "<button" in l)
ep = ed("plain:components/OrderAdmin.tsx", left=96, top=196, w=1000, fs=24, a=i0, b=i0 + 6)
o.append(ep.html())
o.append(ep.under(1, ep.find("onClick"), 'patchOrderStatus(o.id, "완료")', WRITE))
o.append(tag(96, 196 + ep.h + 36, "누르면 14강의 PATCH를 바로 불러요", WRITE, 1, 26, lead=False))
pd = devlines(SC["plain"]["dev"])
td, tdh, tdl = term(96, 196 + ep.h + 80, 1000, [("out", l) for l in pd] + [("dim", "(GET /api/orders 줄은 없어요)")], 22, "next-cafe · npm run dev", rise(2))
o.append(td)
o.append(tag(96, 196 + ep.h + 80 + tdh + 40, "서버 파일: " + " · ".join(SC["plain"]["server"]), OKC, 2, 26, lead=False))
bp = adm(1180, 196, 644, "plain_after")
o.append(bp.html())
o.append(box(3, *bp.rect(R("plain_after", "li", "1번"), 6), ERRC, 5, 12))
o.append(tag(1180, 196 + bp.h + 40, "누르고 2초 뒤에도 1번은 그대로예요", ERRC, 3, 26, lead=False))
o.append(why("화면은 [\"orders\"] 캐시 칸을 그려요. PATCH는 그 칸에 아무것도 알리지 않아요", 4))
W("why2", o, "알고 있는 방법부터 해 봐요. 버튼의 onClick에서 patchOrderStatus로 PATCH를 바로 불렀어요. 누르면 dev 터미널에 PATCH 줄이 찍히고, 서버 파일의 1번은 완료가 돼요. 그런데 화면의 1번은 2초가 지나도 완료로 바꾸기 버튼 그대로예요. 이 화면은 useQuery가 받아 둔 [\"orders\"] 캐시 칸을 그리는데, PATCH는 그 칸에 아무것도 알리지 않았어요. 17강에서 기본 staleTime을 60초로 정했으니 1분 동안은 다시 받지도 않아요. 바꾼 사실을 캐시에 알려 줄 방법이 필요해요." + PRET + SHOT + DEVL)

o = [sec("big")] + head(P1, "읽기는 useQuery, 쓰기는 useMutation, 둘은 같은 캐시 칸에서 만나요")
o.append(nbox(1430, 230, 394, 640, "캐시 칸", READ, None, None, tid="cache", fs=40, fill="#EEF3FC"))
o.append(p(f"position:absolute;left:1430px;top:590px;width:394px;text-align:center;font-family:{MONO};font-size:36px;font-weight:700;color:{READ}", '["orders"]'))
LANES = [(250, "읽기 · 17강", READ, [("주문 현황", "OrderBoard · useQuery", READ, 560), ("주문 관리", "OrderAdmin · useQuery", READ, 560)], "읽어요"),
         (480, "쓰기 · 2, 3파트", WRITE, [("mutate(1)", "버튼을 누를 때", WRITE, 340), ("PATCH", "/api/orders/1", WRITE, 340), ("invalidateQueries", '["orders"] 다시 받기', INV, 340)], "다시 받아요"),
         (710, "미리 받기 · 4파트", SRV, [("prefetchQuery", "getOrders", SRV, 340), ("dehydrate", "HTML에 실어요", SRV, 340), ("HydrationBoundary", "브라우저 칸에 넣어요", SRV, 340)], "채워요")]
for k, (y, lab, c, boxes, verb) in enumerate(LANES):
    od = 1 + k
    o.append(p(f"position:absolute;left:136px;top:{y - 50}px;font-size:26px;font-weight:900;color:{c}", lab, fade(od) if k else ""))
    x = 136
    for j, (t, s_, cc, w) in enumerate(boxes):
        o.append(nbox(x, y, w, 130, t, cc, s_, od if k else None, fs=30 if len(t) < 14 else 26, mono_title=t[0].isascii()))
        if j < len(boxes) - 1 and k:
            o.append(arrow(x + w + 6, y + 65, x + w + (84 if w == 340 else 58), y + 65, cc, od if k else None, 4, 16))
        x += w + (84 if w == 340 else 64)
    last = boxes[-1]
    o.append(arrow(x - (84 if last[3] == 340 else 64) + 8, y + 65, 1420, y + 65, last[2], od if k else None, 5, 18))
    o.append(label(1377, y + 30, verb, last[2], od if k else None, 18, mono=False))
o.append(caption(900, "바꾼 뒤 화면을 맞추는 일은 내가 해요. 같은 키를 다시 받게 하는 한 줄이에요", 4, SUB, 30))
W("big", o, "오늘의 큰 그림이에요. 오른쪽 칸이 17강에서 본 캐시 칸 [\"orders\"]예요. 주문 현황과 주문 관리 두 화면이 모두 이 칸을 읽어요. 쓰기는 useMutation이 맡아요. 버튼을 누르면 mutate(1)이 PATCH를 보내요. 서버가 바뀌어도 캐시 칸은 모르니까, 성공한 뒤 invalidateQueries로 이 칸을 다시 받게 해요. 4파트에서는 서버 컴포넌트가 주문을 미리 받아 HTML에 실어 보내고, HydrationBoundary가 브라우저의 같은 칸에 넣어서 첫 화면부터 목록이 차 있게 해요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "PATCH는 useMutation에 맡기고, 버튼은 mutate(o.id)만 불러요")
NI = F("noinv:components/OrderAdmin.tsx")
a1 = next(i for i, l in enumerate(NI) if "useMutation({" in l)
m1 = ed("noinv:components/OrderAdmin.tsx", left=96, top=196, w=1040, fs=24, a=a1, b=a1 + 3)
o.append(m1.html())
b1 = next(i for i, l in enumerate(NI) if "<button" in l)
m2 = ed("noinv:components/OrderAdmin.tsx", left=96, top=196 + m1.h + 24, w=1040, fs=21, a=b1, b=b1 + 9)
o.append(m2.html())
o.append(m1.under(1, 1, "mutationFn", WRITE))
o.append(m2.boxw(2, m2.find("mutate(o.id)"), "mutation.mutate(o.id)", WRITE))
o.append(tag(96, 196 + m1.h + 24 + m2.h + 40, "mutationFn은 누를 때 부를 함수예요. mutate(1)이 mutationFn(1)을 불러요", WRITE, 2, 26, lead=False))
o.append(tag(96, 196 + m1.h + 24 + m2.h + 96, "이 버튼은 아직 다시 받지 않아요", SUB, 3, 24, lead=False))
QY = 196
q1 = adm(1200, QY, 624, "noinv_pending", h_css=190, y0=150, attrs=rise(3))
o.append(p(f"position:absolute;left:1200px;top:{QY - 4}px;font-size:22px;font-weight:700;color:{WRITE}", "누르는 동안", fade(3)))
q1.top += 36
o.append(q1.html())
o.append(box(3, *q1.rect(R("noinv_pending", "button", "바꾸는 중"), 5), WRITE, 4, 8))
QY2 = q1.top + q1.h + 40
o.append(p(f"position:absolute;left:1200px;top:{QY2}px;font-size:22px;font-weight:700;color:{ERRC}", "끝난 뒤", fade(4)))
q2 = adm(1200, QY2 + 36, 624, "noinv_after", h_css=190, y0=150, attrs=rise(4))
o.append(q2.html())
o.append(box(4, *q2.rect(R("noinv_after", "button", "완료로 바꾸기", 0), 5), ERRC, 4, 8))
o.append(tag(1200, QY2 + 36 + q2.h + 40, "서버는 " + SC["noinv"]["server"][0] + ", 화면은 준비 중", ERRC, 4, 24, lead=False))
o.append(why("쓰기는 누를 때만 일어나요. 그래서 useQuery가 아니라 useMutation에 넣어요", 5))
W("min1", o, "PATCH를 useMutation에 맡겨요. mutationFn에는 누를 때 부를 함수를 적어요. 14강의 PATCH를 부르는 patchOrderStatus예요. 버튼은 mutation.mutate(o.id)만 불러요. mutate에 넘긴 1이 mutationFn의 id로 들어가요. 오른쪽 위는 누르는 동안의 화면이에요. 1번 버튼이 회색 바꾸는 중이 돼요. 아래는 끝난 뒤예요. 버튼이 다시 완료로 바꾸기로 돌아왔고 목록은 여전히 준비 중이에요. 서버 파일은 완료인데 말이에요. 바꾸는 일만 맡겼지, 캐시 칸을 맞추는 일은 아직 안 했어요." + PRET + SHOT + HOLD.format(what="PATCH", ms="1.5"))

o = [sec("min2")] + head(P2, "onSuccess에서 invalidateQueries 한 줄을 부르면 1번이 완료가 돼요")
ST = F("components/OrderAdmin.tsx")
a2 = next(i for i, l in enumerate(ST) if "useMutation({" in l)
L1 = NI[a1:a1 + 3]
L2 = ST[a2:a2 + 4]
A1 = [tok("u", tsx_lines([L1[0]])[0]), tok("f", tsx_lines([L1[1]])[0]), tok("c", tsx_lines([L1[2]])[0])]
A2 = [tok("u", tsx_lines([L2[0]])[0]), tok("f", tsx_lines([L2[1]])[0]),
      f'<span{MARK(2)} style="background:rgba(15,124,134,.40);border-radius:6px">' + tsx_lines([L2[2]])[0] + '</span>', tok("c", tsx_lines([L2[3]])[0])]
c1, h1_, cl1 = code_card(96, 196, 1240, A1, 24, ' id="mu1"' + MORPH_FROM(), title="OrderAdmin.tsx", path="next-cafe › components › OrderAdmin.tsx")
c2, h2_, cl2 = code_card(96, 196, 1240, A2, 24, MORPH(1, "mu1"), title="OrderAdmin.tsx", path="next-cafe › components › OrderAdmin.tsx")
o.append(c1)
o.append(c2)
o.append(tag(96, 196 + h2_ + 40, "성공하면 같은 키 [\"orders\"]를 낡았다고 표시해요. 그 키를 보는 화면이 다시 받아요", INV, 2, 26, lead=False))
o.append(tag(96, 196 + h2_ + 90, "맨 위에 const queryClient = useQueryClient(); 한 줄도 더해요", SUB, 2, 24, lead=False))
bf = adm(1380, 196, 444, "fixed_after", h_css=300, y0=140, attrs=rise(3))
o.append(bf.html())
o.append(box(4, *bf.rect(R("fixed_after", "li", "1번"), 5), OKC, 5, 12))
o.append(tag(1380, 196 + bf.h + 40, "1번 완료, 2번과 3번은 그대로", OKC, 4, 26, lead=False))
o.append(why("서버가 바뀐 뒤 캐시를 맞추는 일은 TanStack Query가 모르니 내가 알려 줘요", 5))
W("min2", o, "useMutation에 onSuccess를 한 줄 더해요. PATCH가 성공하면 queryClient.invalidateQueries로 [\"orders\"] 키를 낡았다고 표시해요. 그러면 지금 화면에 붙어 있는 useQuery가 그 칸을 다시 받아요. queryClient는 컴포넌트 맨 위에서 useQueryClient()로 꺼내요. 17강의 Providers가 만든 그 QueryClient예요. 이번에는 1번 버튼이 바꾸는 중을 지나 초록 완료로 바뀌어요. 2번과 3번은 그대로예요. 화살표 함수를 중괄호 없이 써서 invalidateQueries가 돌려주는 Promise를 그대로 돌려줘요. 이 모양이 왜 좋은지는 3파트 끝에서 봐요." + PRET + SHOT)

o = [sec("min3")] + head(P2, "dev 터미널에는 PATCH 다음에 GET이 한 번 더 찍혀요")
td, tdh, tdl = term(96, 196, 1728, [("dim", "(1번 줄의 완료로 바꾸기를 눌렀어요)")] + [("out", l) for l in DEV0], 26, "next-cafe · npm run dev")
o.append(td)
ip = next(i for i, l in enumerate(DEV0) if "PATCH" in l) + 1
ig = next(i for i, l in enumerate(DEV0) if " GET " in l) + 1
o.append(tint(1, 112, tdl(ip) - 20, 1696, 40, "#E3B341", 0.22))
o.append(tint(2, 112, tdl(ig) - 20, 1696, 40, "#6FD0D8", 0.22))
YY = 196 + tdh + 60
o.append(nbox(96, YY, 520, 150, "mutationFn", WRITE, "PATCH /api/orders/1", 1, fs=32, mono_title=True))
o.append(arrow(626, YY + 75, 690, YY + 75, GRAY, 2, 4, 16))
o.append(nbox(700, YY, 520, 150, "onSuccess", INV, "invalidateQueries", 2, fs=32, mono_title=True))
o.append(arrow(1230, YY + 75, 1294, YY + 75, GRAY, 2, 4, 16))
o.append(nbox(1304, YY, 520, 150, "useQuery", READ, "GET /api/orders", 2, fs=32, mono_title=True))
o.append(caption(YY + 200, "바꾸고(PATCH), 같은 키를 다시 받아요(GET). 화면은 GET의 대답으로 다시 그려요", 3, INK, 30))
W("min3", o, "버튼을 한 번 눌렀을 때 dev 터미널이에요. 먼저 PATCH /api/orders/1이 찍혀요. mutationFn이 보낸 요청이에요. 바로 다음에 GET /api/orders가 한 번 더 찍혀요. onSuccess의 invalidateQueries가 [\"orders\"]를 낡았다고 표시하자, 화면에 붙어 있던 useQuery가 그 칸을 다시 받은 거예요. 화면은 이 GET의 대답으로 다시 그려요. 앞 장의 버튼만 있던 코드에서는 PATCH 한 줄뿐이었어요." + DEVL)

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("fn")] + head(P3, "mutationFn에는 14강의 PATCH를 부르는 함수를 넣어요")
OA = F("lib/order-api.ts")
a3 = next(i for i, l in enumerate(OA) if "export async function patchOrderStatus" in l)
ef = ed("lib/order-api.ts", left=96, top=196, w=1100, fs=26, a=a3, b=a3 + 14)
o.append(ef.html())
for k, (needle, n, t, c) in enumerate([("export async function patchOrderStatus", 4, "id와 바꿀 상태를 받아요", WRITE), ("method:", 1, "14강의 PATCH /api/orders/[id]", WRITE),
                                        ("body:", 1, '{"status":"완료"}를 보내요', WRITE), ("if (!res.ok)", 3, "404, 400이면 throw → isError (7파트)", ERRC), ("return res.json()", 1, "바뀐 주문 하나가 돌아와요", OKC)]):
    i = ef.find(needle)
    o.append(ef.lsp(k + 1, i, n, c))
    o.append(tag(1230, ef.cy(i) + (ef.fs * ef.lh * (n - 1) / 2), t, c, k + 1, 26))
o.append(lspot_off(6))
o.append(chip(96, 196 + ef.h + 40, 'mutationFn: (id: number) => patchOrderStatus(id, "완료")', WRITE, rise(6), 26))
o.append(why("17강의 fetchOrders와 같은 모양이라, 받는 함수와 바꾸는 함수를 한 파일에 둬요", 6))
W("fn", o, "lib/order-api.ts에 17강의 fetchOrders와 나란히 patchOrderStatus를 더해요. 주문 번호와 바꿀 상태를 받아 14강의 PATCH를 불러요. body는 JSON.stringify로 status 하나만 보내요. 응답이 ok가 아니면 throw해요. fetch는 404에도 오류를 던지지 않으니 React 14강에서 배운 대로 직접 던져요. 그래야 useMutation이 실패로 알아보고 isError가 돼요. 성공하면 바뀐 주문 하나를 돌려줘요. useMutation의 mutationFn은 이 함수를 감싸 \"완료\"를 넣어요. 맨 위 import에 OrderStatus 타입도 더해요." + PRET)

o = [sec("pending")] + head(P3, "isPending과 variables를 같이 봐야 누른 줄만 \"바꾸는 중\"이 돼요")
bpd = adm(96, 196, 820, "fixed_pending", h_css=300, y0=140)
o.append(bpd.html())
o.append(box(3, *bpd.rect(R("fixed_pending", "button", "바꾸는 중"), 6), WRITE, 5, 10))
for k in (1, 2):
    o.append(box(4, *bpd.rect(R("fixed_pending", "button", "완료로 바꾸기", k - 1), 6), OKC, 4, 10))
o.append(tag(96, 196 + bpd.h + 40, "1번만 회색. 2번과 3번은 그대로 누를 수 있어요", OKC, 4, 26, lead=False))
STL = F("components/OrderAdmin.tsx")
b2 = next(i for i, l in enumerate(STL) if "<button" in l)
eb = ed("components/OrderAdmin.tsx", left=980, top=196, w=844, fs=21, a=b2, b=b2 + 9)
o.append(eb.html())
i_d = eb.find("disabled=")
o.append(eb.under(1, i_d, "mutation.isPending", WRITE))
o.append(eb.under(2, i_d, "mutation.variables === o.id", READ))
YT = 196 + eb.h + 40
o.append(p(f"position:absolute;left:980px;top:{YT}px;width:844px;font-size:26px;line-height:1.5;color:{INK}", f'<b style="color:{WRITE};font-family:{MONO}">isPending</b>  지금 무언가 바꾸는 중이에요', fade(1)))
o.append(p(f"position:absolute;left:980px;top:{YT + 50}px;width:844px;font-size:26px;line-height:1.5;color:{INK}", f'<b style="color:{READ};font-family:{MONO}">variables</b>  mutate에 넘긴 값, 지금은 1이에요', fade(2)))
o.append(p(f"position:absolute;left:980px;top:{YT + 110}px;width:844px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "isPending만 보면 세 버튼이 모두 회색이 돼요. 같은 조건을 disabled와 글자에 두 번 써요", fade(3)))
W("pending", o, "mutation 하나를 세 줄이 같이 써요. isPending은 지금 무언가 바꾸는 중이라는 뜻이라, 이것만 보면 1번을 눌렀는데 세 버튼이 다 회색이 돼요. variables는 mutate에 넘긴 값이에요. 1번을 눌렀으면 1이에요. 둘을 같이 봐서 isPending이고 variables가 이 줄의 o.id일 때만 disabled와 바꾸는 중을 보여 줘요. 그래서 1번만 회색이고, 2번과 3번은 그대로 누를 수 있어요. 한 번에 한 줄만 누를 때는 disabled 덕분에 1번을 또 눌러 PATCH를 두 번 보내는 일도 막아요. 1번이 끝나기 전에 2번을 누르면 variables가 2로 바뀌어서 1번 버튼이 다시 풀려요. 줄마다 따로 기다리게 하려면 주문 한 줄을 컴포넌트로 나눠 그 안에서 useMutation을 불러요." + PRET + SHOT + HOLD.format(what="PATCH", ms="1.5"))

o = [sec("order")] + head(P3, "한 번 누르면 PATCH, 다시 받기 GET, 새 목록 순서로 일어나요")
TL0 = tl(T0["log"])
lb, lbh, lbl, lblh = logbox(96, 196, 1060, TL0, 25, "브라우저 기록 · 1번을 누른 순간이 0ms")
o.append(lb)
STEPS = [("누름", 1, "mutate(1)", INK), ("fetch PATCH", 1, "mutationFn: patchOrderStatus(1, \"완료\")", WRITE), ('"바꾸는 중"', 1, "isPending true, variables 1", WRITE),
         ("PATCH /api/orders/1 응답", 2, "onSuccess → invalidateQueries → GET", INV), ("GET /api/orders 응답", 2, "새 목록이 오고, isPending도 이때 false", OKC)]
for k, (needle, n, t, c) in enumerate(STEPS):
    i = next(j for j, x in enumerate(TL0) if needle in x[1])
    o.append(lspot(k + 1, 96, 196 + 58, 1060, lbh - 58, lbl(i) - lblh / 2, n * lblh, "#FFFFFF", c))
    o.append(tag(1190, lbl(i) + (lblh / 2 if n == 2 else 0), t, c, k + 1, 25))
o.append(lspot_off(6))
gapv = [x for x in TL0 if "응답" in x[1]]
o.append(caption(196 + lbh + 40, f"누르고 {TL0[-1][0].strip()} 만에 완료로 바뀌었어요. 그사이 1번 버튼은 계속 \"바꾸는 중\"이에요", 6, INK, 28))
W("order", o, "버튼을 한 번 누르면 어떤 순서로 일어나는지 브라우저에서 시간을 재 봤어요. 누르면 mutate(1)이 mutationFn을 불러 fetch PATCH를 보내요. 곧바로 1번 버튼이 바꾸는 중이 돼요. PATCH 응답이 오면 onSuccess가 invalidateQueries를 부르고, useQuery가 GET /api/orders를 보내요. GET 응답이 오면 새 목록으로 1번이 완료가 되고, 같은 때 isPending도 false가 돼요. onSuccess가 돌려준 Promise를 useMutation이 기다리기 때문이에요. 그래서 그사이 1번 버튼은 내내 바꾸는 중이에요." + TLOG)

o = [sec("orders")] + head(P3, "주문 현황으로 옮겨도 1번은 완료예요. 같은 키 칸을 같이 써요")
bo = Browser(96, 196, 760, "orders_after", url=ORDERS, h_css=440)
o.append(bo.html())
o.append(box(2, *bo.rect(R("orders_after", "status", "완료", 0), 8), OKC, 5, 10))
o.append(tag(96, 196 + bo.h + 40, "위쪽 막대의 \"주문 현황\"을 눌러 옮겼어요", SUB, 1, 26, lead=False))
o.append(nbox(980, 230, 400, 130, "OrderAdmin", READ, "/admin/orders", 1, fs=32, mono_title=True))
o.append(nbox(1424, 230, 400, 130, "OrderBoard", READ, "/orders", 1, fs=32, mono_title=True))
o.append(nbox(1100, 520, 600, 150, '["orders"]', READ, "같은 탭의 QueryClient 하나", 2, fs=40, fill="#EEF3FC", mono_title=True))
o.append(arrow(1180, 370, 1300, 510, READ, 2, 5, 18))
o.append(arrow(1624, 370, 1500, 510, READ, 2, 5, 18))
nav = SC["navOrders"]["reqs"]
o.append(card(980, 720, 844, 190, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", f"옮기는 동안 /api 요청: {len(nav)}번")
              + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "방금 다시 받은 칸이 아직 새것(staleTime 60초)이라 그대로 그려요"), 3, OKC))
W("orders", o, "같은 탭에서 위쪽 막대의 주문 현황을 눌러 /orders로 옮겼어요. 1번이 바로 완료로 보여요. 17강의 OrderBoard와 오늘의 OrderAdmin은 둘 다 queryKey [\"orders\"]로 useQuery를 불러요. 같은 탭에는 Providers가 만든 QueryClient가 하나뿐이라, 두 화면이 캐시 칸 하나를 같이 써요. 주문 관리에서 invalidateQueries로 다시 받은 칸이 그대로 주문 현황에도 보이는 거예요. 옮기는 동안 /api 요청은 " + f"{len(nav)}번이었어요." + " 칸을 받은 지 60초가 안 돼서 새것으로 보기 때문이에요. 다른 탭이나 다른 기기는 QueryClient가 따로라서 7파트에서 따로 봐요." + SHOT)

# the shape of onSuccess, a real side-by-side run
o = [sec("ret")] + head(P3, "onSuccess가 Promise를 돌려줘야 버튼이 다시 받기까지 기다려요")
BL_ = F("block:components/OrderAdmin.tsx")
ab = next(i for i, l in enumerate(BL_) if "onSuccess" in l)
COLS = [(96, "중괄호로 감싸면", ERRC, "block", BL_[ab:ab + 3], ab), (984, "중괄호 없이 돌려주면 (지금 코드)", OKC, "start", ST[a2 + 2:a2 + 3], a2 + 2)]
for k, (x, ttl, c, st_, lines, start) in enumerate(COLS):
    at = rise(1) if k else ""
    o.append(p(f"position:absolute;left:{x}px;top:192px;font-size:28px;font-weight:900;color:{c}", e(ttl), fade(1) if k else ""))
    ek = ed(f"{st_ if st_ != 'start' else ''}{':' if st_ != 'start' else ''}components/OrderAdmin.tsx", left=x, top=240, w=840, fs=20, lines=lines, a=start, attrs=at)
    o.append(ek.html())
    sh = adm(x, 470, 840, f"gap_{st_}", h_css=96, y0=156, attrs=at)
    o.append(sh.html())
    o.append(box(2 + k, *sh.rect(R(f"gap_{st_}", "button", "바꾸는" if k else "완료로 바꾸기", 0), 5), c, 5, 8))
    LG = tl(TLS[st_][0]["log"])
    keep = [x_ for x_ in LG if "응답" in x_[1] or x_[2] == "dom"]
    lbx, lbxh, _, _ = logbox(x, 470 + sh.h + 20, 840, keep, 20, "브라우저 기록 (늦추지 않은 실행)", rise(2 + k))
    o.append(lbx)
o.append(tag(96, 452, "사진: 다시 받기 GET을 1.5초 늦추고, 누른 지 0.5초 뒤", SUB, None, 21, lead=False))
o.append(tag(984, 452, "사진: 같은 조건", SUB, 1, 21, lead=False))
o.append(why("{ }로 감싸면 돌려주는 값이 없어요. useMutation은 PATCH만 기다리고 끝내요", 4))
W("ret", o, "onSuccess를 쓰는 두 모양을 실제로 돌려 비교했어요. 왼쪽은 중괄호로 감싼 모양이에요. invalidateQueries를 부르기만 하고 돌려주지 않아요. 그러면 useMutation은 PATCH가 끝나자마자 isPending을 false로 바꿔요. 다시 받기 GET은 아직 오는 중이라 목록은 준비 중이고, 1번 버튼이 잠깐 완료로 바꾸기로 돌아와요. 그 순간 또 누를 수도 있어요. 오른쪽은 지금 코드예요. 중괄호 없이 쓰면 invalidateQueries의 Promise가 그대로 돌아가고, useMutation은 다시 받기가 끝날 때까지 바꾸는 중을 유지해요. 위 사진은 GET을 1.5초 늦춰 그 순간을 찍었고, 아래 기록은 늦추지 않은 실행이에요. 늦추지 않으면 그 틈은 수십 밀리초라 눈에 잘 안 띄지만, 서버가 느리면 길어져요." + PRET + SHOT + HOLD.format(what="GET /api/orders", ms="1.5") + TLOG)

# =====================================================================================================================
# Part 4: prefetch on the server
# =====================================================================================================================
o = [sec("empty")] + head(P4, "미리 받지 않으면 첫 HTML의 주문 목록이 비어 있어요")
rows = curl_rows("noprefetch", 0) + curl_rows("noprefetch", 3)
te, teh, tel = term(96, 196, 1100, rows, 22, "터미널 · page가 <OrderAdmin />만 그릴 때")
o.append(te)
o.append(tint(1, 112, tel(1) - 17, 1068, 34, "#FF7B72", 0.20))
o.append(tint(2, 112, tel(3) - 17, 1068, 34, "#FF7B72", 0.20))
o.append(tag(96, 196 + teh + 40, "HTML에는 주문이 한 줄도 없어요", ERRC, 2, 28, lead=False))
o.append(tag(96, 196 + teh + 90, "JS를 받은 뒤 브라우저가 /api/orders를 따로 받아요", READ, 3, 26, lead=False))
bn = adm(1240, 196, 584, "first_noprefetch", h_css=300, y0=60)
o.append(bn.html())
o.append(tag(1240, 196 + bn.h + 40, "그 GET을 기다리는 동안의 첫 화면", SUB, 3, 24, lead=False))
o.append(outline(3, *bn.rect([40, 160, 480, 196], 0), ERRC, 4, 12, dash=True))
o.append(label(1240 + 292, bn.pt(0, 258)[1], "빈 &lt;ul&gt;", ERRC, 3, 24))
W("empty", o, "지금까지 app/admin/orders/page.tsx는 <OrderAdmin />만 그렸어요. curl로 HTML을 받아 완료로 바꾸기를 세어 보면 0이에요. 목록 자리에는 빈 ul만 있어요. 주문은 브라우저가 JS를 받고 OrderAdmin이 그려진 뒤, useQuery가 /api/orders를 따로 받아서 채워요. 오른쪽은 그 GET을 기다리는 동안의 첫 화면이에요. 제목만 있고 목록 자리가 비어 있어요. 주문이 첫 HTML에 들어 있으면 이 빈 순간이 없어요." + TERM + SHOT + HOLD.format(what="GET /api/orders", ms="3"))

o = [sec("prefetch")] + head(P4, "서버 page에서 미리 받고, dehydrate해서 HydrationBoundary로 넘겨요")
PG = F("app/admin/orders/page.tsx")
a4 = next(i for i, l in enumerate(PG) if "export default async function" in l)
eg = ed("app/admin/orders/page.tsx", left=96, top=196, w=1100, fs=25, a=a4, b=a4 + 16)
o.append(eg.html())
for k, (needle, n, t, c) in enumerate([("new QueryClient()", 1, "이 요청만 쓰는 QueryClient", SRV), ("prefetchQuery", 4, "같은 키 [\"orders\"]로 getOrders를 미리 받아요", SRV),
                                        ("state={dehydrate", 1, "받은 칸을 JSON으로 바꿔 HTML에 실어요", SRV), ("<OrderAdmin />", 1, "안쪽 useQuery는 칸이 이미 차 있어요", READ)]):
    i = eg.find(needle)
    o.append(eg.lsp(k + 1, i, n, c))
    o.append(tag(1230, eg.cy(i) + eg.fs * eg.lh * (n - 1) / 2, t, c, k + 1, 25))
o.append(lspot_off(5))
o.append(tag(1230, eg.cy(eg.find("await connection()")), "19장에서 봐요", SUB, 5, 24))
o.append(why("서버에서 받은 칸을 브라우저의 같은 키 칸에 그대로 넣으려고 dehydrate와 HydrationBoundary를 짝으로 써요", 5))
W("prefetch", o, "page를 async 서버 컴포넌트로 바꿔요. 먼저 이 요청에서만 쓸 QueryClient를 new로 만들어요. 여러 손님이 한 서버를 쓰니 서버에서는 요청마다 새로 만들어요. prefetchQuery로 같은 키 [\"orders\"]에 getOrders 결과를 받아 둬요. 그다음 dehydrate가 그 칸을 JSON으로 바꾸고, HydrationBoundary의 state로 넘기면 HTML에 실려 브라우저로 가요. 브라우저에서는 HydrationBoundary가 그 JSON을 17강의 Providers가 만든 QueryClient의 [\"orders\"] 칸에 넣어 줘요. 그래서 안쪽 OrderAdmin의 useQuery는 처음부터 데이터를 갖고 시작해요. OrderAdmin 코드는 하나도 안 바꿨어요." + PRET)

o = [sec("curl")] + head(P4, "다시 curl로 받으면 주문 세 줄이 HTML에 들어 있어요")
rows = curl_rows("start", 0) + curl_rows("start", 1) + curl_rows("start", 2)
tc, tch, tcl = term(96, 196, 1100, rows, 21, "터미널 · prefetch한 page")
o.append(tc)
o.append(tint(1, 112, tcl(1) - 16, 1068, 32, "#7EE787", 0.18))
o.append(tint(2, 112, tcl(3) - 16, 1068, 32, "#B9A6F2", 0.22))
o.append(tint(3, 112, tcl(5) - 16, 1068, 3 * 31.5 + 1, "#7EE787", 0.18))
o.append(tag(96, 196 + tch + 40, "\"하늘\" 두 번: 화면의 줄 하나, dehydrate가 뒤쪽에 실은 데이터 하나", SRV, 2, 26, lead=False))
o.append(tag(96, 196 + tch + 90, "&lt;!-- --&gt;는 React가 글자 조각 사이에 넣는 표시예요", SUB, 3, 24, lead=False))
bs_ = adm(1240, 196, 584, "first_start", h_css=400, y0=60)
o.append(bs_.html())
o.append(box(4, *bs_.rect(span("first_start", "1번", "3번"), 6), OKC, 4, 12))
o.append(tag(1240, 196 + bs_.h + 40, "GET을 기다리는 동안에도 목록이 있어요", OKC, 4, 24, lead=False))
W("curl", o, "page를 바꾸고 같은 curl을 다시 쳐요. 완료로 바꾸기가 3번 나와요. 주문 세 줄이 HTML 안에 들어 있다는 뜻이에요. 하늘은 두 번 나와요. 하나는 화면의 줄이고, 하나는 dehydrate가 HTML 뒤쪽에 실어 보낸 주문 데이터예요. 그 안에 queryKey orders와 status success가 같이 들어 있어요. 오른쪽은 앞 장처럼 브라우저의 GET을 늦췄을 때의 첫 화면이에요. 이번에는 처음부터 목록이 있어요." + TERM + SHOT + HOLD.format(what="GET /api/orders", ms="3"))

o = [sec("stale")] + head(P4, "staleTime이 있으면 브라우저는 미리 받은 칸을 바로 다시 받지 않아요")
for k, (x, name, val, c) in enumerate([(96, "start", "staleTime: 60 * 1000,", OKC), (984, "stale0", "staleTime: 0,", ERRC)]):
    at = rise(2) if k else ""
    o.append(p(f"position:absolute;left:{x}px;top:196px;font-size:28px;font-weight:900;color:{c}", "17강의 Providers 그대로 (60초)" if k == 0 else "0으로 바꿔 보면", fade(2) if k else ""))
    cc, ch, _ = code_card(x, 250, 840, [S("var", "staleTime") + ": " + (S("num", "60") + " * " + S("num", "1000") if k == 0 else S("num", "0")) + ","], 26, at, title="providers.tsx", path="next-cafe › app › providers.tsx")
    o.append(cc)
    rq = SC[f"load_{name}"]["reqs"]
    lines = [("dim", "/admin/orders를 열고 3초 동안 브라우저가 보낸 /api 요청")] + ([("out", r_) for r_ in rq] if rq else [("ok", "(없어요)")])
    tq, tqh, _ = term(x, 250 + ch + 30, 840, lines, 23, "Chromium · 요청 기록", at)
    o.append(tq)
    o.append(p(f"position:absolute;left:{x}px;top:{250 + ch + 30 + tqh + 30}px;font-size:{80}px;font-weight:900;line-height:1;color:{c}", f'{len(rq)}<span style="font-size:34px">번</span>', fade(1 + 2 * k)))
o.append(caption(820, "서버가 방금 받은 칸이라 60초 동안은 새것으로 봐요. 0이면 붙자마자 다시 받아요", 3, INK, 28))
W("stale", o, "브라우저가 미리 받은 칸을 또 받을까요? 17강의 Providers는 기본 staleTime을 60초로 정했어요. /admin/orders를 열고 3초 동안 브라우저가 보낸 /api 요청을 세어 보면 0번이에요. 서버가 방금 받아 온 칸이라 60초 동안은 새것으로 보거든요. Providers의 staleTime을 0으로 바꿔 같은 일을 하면 GET /api/orders가 1번 나가요. 칸이 붙자마자 낡았다고 보고 다시 받기 때문이에요. 공식 문서도 서버에서 미리 받을 때는 staleTime을 0보다 크게 두라고 해요." + " 요청 기록은 실제 Chromium이 그동안 보낸 요청을 Playwright로 센 값이에요. 터미널 모양 창은 그림이에요.")

o = [sec("getorders")] + head(P4, "서버에서는 fetch(\"/api/orders\") 대신 getOrders()를 바로 불러요")
ga = ed("app/admin/orders/page.tsx", left=96, top=196, w=860, fs=26, a=a4 + 3, b=a4 + 7)
o.append(ga.html())
o.append(ga.boxw(1, ga.find("getOrders"), "getOrders", SRV))
o.append(tag(96, 196 + ga.h + 40, "data/orders.ts: readFile로 orders.json을 바로 읽어요 (14강)", SRV, 1, 24, lead=False))
o.append(tag(96, 196 + ga.h + 90, "Route Handler를 거치지 않아요", SRV, 1, 24, lead=False))
FQ = [l for l in caps("09-fetchquery-dev.log").split("\n") if l.strip()]
tf, tfh, tfl = term(1000, 196, 824, trunc(rows_of(FQ), 824, 19), 19, "next dev · 서버에서 fetchOrders를 fetchQuery로 불렀을 때", rise(2))
o.append(tf)
o.append(box(3, 1000 + 24 + tw("x TypeError: Failed to parse URL from ", 19) - 5, tfl(0) - 15, tw("/api/orders", 19) + 10, 30, ERRC, 4, 6))
o.append(card(1000, 196 + tfh + 30, 824, 230, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "서버에는 주소창이 없어요")
              + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "/api/orders처럼 짧은 주소는 브라우저만 알아들어요. 서버는 앞에 붙일 주소를 몰라요"), 3, ERRC))
o.append(why("서버 컴포넌트는 이미 서버 안이라, 데이터를 읽는 함수를 바로 불러요", 4))
W("getorders", o, "서버 prefetch의 queryFn에는 getOrders를 넣었어요. 14강에서 만든 data/orders.ts의 함수로, orders.json을 readFile로 바로 읽어요. 브라우저용 fetchOrders는 fetch(\"/api/orders\")를 부르는데, 짧은 주소는 지금 열린 페이지의 주소를 앞에 붙여야 완성돼요. 서버에는 주소창이 없어서 붙일 주소가 없어요. 그래서 서버에서 fetchQuery로 fetchOrders를 부르면 Failed to parse URL from /api/orders 오류가 나요. 서버 컴포넌트는 이미 서버 안에 있으니 자기 Route Handler에 다시 묻지 말고 데이터를 읽는 함수를 바로 불러요. prefetchQuery에 fetchOrders를 넣으면 어떻게 되는지는 6파트에서 봐요." + PRET + DEVL)

o = [sec("conn")] + head(P4, "await connection()은 이 화면을 요청이 올 때마다 만든다는 표시예요")
RT = caps("12-build-orig.log").split("\n")
ra = next(i for i, l in enumerate(RT) if l.startswith("Route (app)"))
rb = next(i for i, l in enumerate(RT) if "/api/orders/[id]" in l)
keep = [RT[ra]] + [l for l in RT[ra + 1:rb + 1] if "/admin" in l or "/api/orders" in l] + [""] + [l for l in RT if l.startswith(("○  ", "◐  ", "ƒ  "))]
rows = rows_of(keep, "npm run build")
tr, trh, trl = term(96, 196, 1100, rows, 22, "next-cafe · npm run build 끝부분")
o.append(tr)
ia = next(i for i, (k, l) in enumerate(rows) if "◐ /admin/orders" in l)
o.append(tint(2, 112, trl(ia) - 17, 1068, 34, "#E3B341", 0.26))
o.append(tint(2, 112, trl(next(i for i, (k, l) in enumerate(rows) if l.startswith("◐  "))) - 17, 1068, 34, "#E3B341", 0.26))
ec = ed("app/admin/orders/page.tsx", left=1240, top=196, w=584, fs=24, a=a4, b=a4 + 2)
o.append(ec.html().replace('<div style="position:absolute', '<div' + rise(1) + ' style="position:absolute', 1))
o.append(ec.boxw(1, 1, "await connection()", SRV))
o.append(card(1240, 196 + ec.h + 30, 584, 330, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "◐ 틀은 build 때, 주문은 요청 때")
              + p(f"margin-top:10px;font-size:23px;line-height:1.5;color:{SUB};word-break:keep-all", "주문은 계속 늘어나니 build 때 굳히면 안 돼요. connection()을 맨 위에 두면 읽는 사람도 바로 알아요"), 3, SRV))
W("conn", o, "page 맨 위의 await connection()은 next/server에서 가져와요. 이 아래는 요청이 올 때 실행하라는 표시예요. 7강부터 켠 Cache Components에서는 build 때 미리 만들 수 있는 것은 미리 만들어요. 주문은 계속 늘어나니 build 때 받은 목록으로 굳으면 안 돼요. build의 Route 표를 보면 /admin/orders 앞이 반쯤 찬 동그라미예요. 10강에서 본 대로 틀만 build 때 만들고 주문 목록은 요청이 올 때 만든다는 뜻이에요. 이 코드는 readFile이 비동기라 connection()을 빼도 같은 표가 나왔어요. 그래도 동기로 끝나는 저장소로 바꾸면 build 때 굳을 수 있다고 공식 문서가 설명해요. 그래서 맨 위에 분명히 적어 둬요." + TERM + " Route 표의 다른 주소 줄은 줄였어요.")

o = [sec("stream")] + head(P4, "loading.tsx의 글이 먼저 오고, 주문 줄은 같은 HTML 뒤쪽에 와요")
rows = curl_rows("start", 5)
ts, tsh, tsl = term(96, 196, 1728, rows, 22, "터미널")
o.append(ts)
for i, (k, l) in enumerate(rows):
    if k != "cmd" and "불러오는" in l:
        o.append(tint(1, 112, tsl(i) - 17, 1696, 33, "#E3B341", 0.22))
    elif k != "cmd" and "완료로" in l:
        o.append(tint(2, 112, tsl(i) - 17, 1696, 33, "#7EE787", 0.18))
YS = 196 + tsh + 40
LDL = open(os.path.join(HERE, "start", "app", "admin", "orders", "loading.tsx")).read().rstrip("\n").split("\n")
eld = ed("", left=96, top=YS, w=860, fs=22, lines=LDL, path="next-cafe › app › admin › orders › loading.tsx")
eld.fname = "loading.tsx"
o.append(eld.html().replace('<div style="position:absolute', '<div' + rise(1) + ' style="position:absolute', 1))
o.append(nbox(1010, YS, 360, 130, "먼저: 틀", OR, "loading.tsx의 글", 1, fs=30))
o.append(arrow(1378, YS + 65, 1456, YS + 65, GRAY, 2, 4, 16))
o.append(nbox(1464, YS, 360, 130, "나중에: 주문 세 줄", OKC, "같은 응답의 뒤쪽", 2, fs=30))
o.append(caption(YS + eld.h + 50, "응답 하나를 끊지 않고 흘려보내요. 브라우저는 앞부분부터 그려요", 3, INK, 28))
W("stream", o, "같은 HTML에서 두 글자가 나오는 순서를 grep으로 봤어요. 주문을 불러오는 중이에요가 먼저 나오고 완료로 바꾸기 세 줄이 뒤에 나와요. 4강에서 만든 loading.tsx가 Suspense의 대체 화면이 돼서, 서버는 그 틀을 먼저 보내고 주문을 다 받은 뒤 같은 응답 뒤쪽에 목록을 보내요. 브라우저는 틀부터 그리고 있다가 목록이 오면 바꿔 끼워요. 이 틀이 build 때 만든 ◐의 반쪽이에요." + TERM)
