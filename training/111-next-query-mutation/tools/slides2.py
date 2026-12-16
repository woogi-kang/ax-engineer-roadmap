# Slides of deck 111, part 5 to the end, the table of contents and deck.json. Run through gen.py after slides.py.
P5, P6, P7 = "5. 비교하기", "6. 오류와 함정", "7. 실제 상황"

# =====================================================================================================================
# Part 5: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P5, "106의 useOptimistic은 React가 되돌리고, onMutate는 내가 되돌려요")
OPT = open(os.path.join(HERE, "..", "..", "106-next-optimistic", "tools", "start", "components", "SoldOutToggle.tsx")).read().split("\n")[11:25]
OMU = ["useMutation({", '  mutationFn: (id: number) => patchOrderStatus(id, "완료"),', "  onMutate: async (id) => {", '    await queryClient.cancelQueries({ queryKey: ["orders"] });',
       '    const before = queryClient.getQueryData<Order[]>(["orders"]);', '    queryClient.setQueryData<Order[]>(["orders"], (old = []) =>',
       '      old.map((o) => (o.id === id ? { ...o, status: "완료" } : o)),', "    );", "    return { before };", "  },", "  onError: (_error, _id, context) => {",
       '    queryClient.setQueryData(["orders"], context?.before);', "  },", '  onSettled: () => queryClient.invalidateQueries({ queryKey: ["orders"] }),', "});"]
o.append(p(f"position:absolute;left:96px;top:192px;font-size:28px;font-weight:900;color:{SLATE}", "106 · Server Action과 useOptimistic"))
e1 = Ed(96, 240, 720, OPT, fname="SoldOutToggle.tsx", fs=21, start=12, path="106 · components", clip=True, min_fs=17)
o.append(e1.html())
o.append(tag(96, 240 + e1.h + 40, "임시 값은 Transition이 끝나면 사라져요", SLATE, 1, 24, lead=False))
o.append(tag(96, 240 + e1.h + 84, "실패하면 원래 props로 저절로 돌아가요", SLATE, 1, 24, lead=False))
o.append(p(f"position:absolute;left:860px;top:192px;font-size:28px;font-weight:900;color:{WRITE}", "TanStack Query · onMutate", fade(2)))
e2 = Ed(860, 240, 964, OMU, fname="참고 · 읽기만", fs=19, path="이 덱의 앱에는 넣지 않았어요", clip=True, attrs=rise(2))
o.append(e2.html())
for k, (needle, n, c) in enumerate([("setQueryData<Order[]>", 3, WRITE), ("onError", 3, ERRC), ("onSettled", 1, INV)]):
    o.append(e2.lsp(3 + k, e2.find(needle), n, c))
o.append(lspot_off(6))
o.append(tag(860, 240 + e2.h + 40, "캐시 칸을 먼저 고치고, 실패하면 before로 직접 되돌려요", WRITE, 6, 24, lead=False))
W("cmp1", o, "106의 SoldOutToggle은 useOptimistic으로 서버 대답 전에 품절 표시를 먼저 바꿨어요. 임시 값은 Transition이 끝나면 사라지고, 실패하면 React가 원래 props로 돌려놔요. TanStack Query에서 같은 일을 하려면 onMutate에서 캐시 칸을 직접 고쳐요. 먼저 오는 중인 받기를 cancelQueries로 멈추고, 지금 값을 before로 챙긴 뒤 setQueryData로 1번을 완료로 바꿔요. 실패하면 onError에서 before로 직접 되돌리고, 성공이든 실패든 onSettled에서 다시 받아요. 이 장은 공식 문서의 모양을 옮긴 코드라 실행하지 않았어요. 오늘 앱은 다시 받기가 수십 밀리초라 낙관적 업데이트 없이 onSuccess만 써요.")

o = [sec("cmp2")] + head(P5, "서버 데이터를 바꾸는 세 가지 길이에요")
CM = [("", "104·105 Server Action", "106 useOptimistic", "111 useMutation"),
      ("서버에 보내는 길", "Server Action 함수", "Server Action 함수", "PATCH /api/orders/1"),
      ("화면을 맞추는 쪽", "Next가 페이지를 다시 그려요", "Next가 다시 그리고, 그 전까지 임시 값", "같은 키를 다시 받아요"),
      ("기다리는 표시", "useFormStatus의 pending", "useTransition의 isPending", "isPending과 variables"),
      ("실패하면", "오류 화면이나 반환값", "원래 값으로 저절로", "onError, isError"),
      ("잘 맞는 곳", "폼, 서버 컴포넌트 화면", "버튼 하나 바꾸기", "여러 화면이 같은 데이터를 볼 때")]
rows_ = []
for k, r_ in enumerate(CM):
    hd = k == 0
    cells = p(f"width:330px;padding-left:24px;font-size:26px;color:{SUB}", e(r_[0]))
    for j, (v, c) in enumerate(zip(r_[1:], (SLATE, SLATE, WRITE))):
        cells += p(f"width:{466}px;padding-right:20px;font-size:{26 if not hd else 28}px;font-weight:{900 if hd else 700};color:{c};{('font-family:' + MONO + ';font-size:23px;') if (k == 1 and j == 2) else ''}word-break:keep-all;line-height:1.35", e(v))
    rows_.append(f'<div style="height:{110 if not hd else 80}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:#EFECE4;" if hd else ""}">' + cells + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(outline(2, 96 + 330 + 2 * 466 - 14, 196, 480, 80 + 5 * 110 + 8, WRITE, 4, 12))
o.append(caption(880, "주문 관리와 주문 현황처럼 두 화면이 한 데이터를 보면 같은 키 하나로 맞추는 쪽이 편해요", 2, INK, 28))
W("cmp2", o, "서버 데이터를 바꾸는 길을 세 가지 배웠어요. 104와 105의 Server Action은 폼에서 함수를 바로 부르고, updateTag 같은 것으로 Next가 페이지를 다시 그려요. 106은 여기에 useOptimistic을 더해 대답 전에 임시 값을 보여 줬어요. 오늘의 useMutation은 Route Handler에 PATCH를 보내고, 같은 키를 다시 받아서 맞춰요. 기다리는 표시와 실패를 다루는 곳도 달라요. 어느 하나가 늘 낫지는 않아요. 폼과 서버 컴포넌트 화면이면 Server Action, 여러 화면이 한 데이터를 같이 보는 클라이언트 화면이면 useMutation이 편해요.")

o = [sec("cmp3")] + head(P5, "같은 순간, prefetch가 있을 때와 없을 때의 첫 화면이에요")
CW = 760
CH = Browser(0, 0, CW, "first_start", url=ADMIN, h_css=330, y0=60).h
before = Browser(0, 0, CW, "first_noprefetch", url=ADMIN, h_css=330, y0=60).html()
after = Browser(0, 0, CW, "first_start", url=ADMIN, h_css=330, y0=60).html()
o.append(compare("cmp-pre", 96, 196, CW, CH, before, after, 30))
o.append(p(f"position:absolute;left:96px;top:{196 + CH + 14}px;width:{CW}px;font-size:21px;color:{SUB};text-align:center", "막대를 끌어요. 왼쪽이 prefetch 없을 때, 오른쪽이 있을 때"))
RX = 960
ST3 = [("첫 HTML의 주문 줄", RES["html"]["noprefetch"]["done"], RES["html"]["start"]["done"], "개"),
       ("브라우저가 연 뒤 3초 동안 GET /api/orders", len(SC["load_noprefetch"]["reqs"]), len(SC["load_start"]["reqs"]), "번")]
o.append(p(f"position:absolute;left:{RX}px;top:196px;width:864px;display:flex;font-size:24px;font-weight:700;color:{SUB}", f'<span style="flex:1"></span><span style="width:170px;text-align:center;color:{ERRC}">없을 때</span><span style="width:170px;text-align:center;color:{SRV}">있을 때</span>'))
for k, (t, a_, b_, u) in enumerate(ST3):
    y = 250 + k * 170
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{RX}px;top:{y}px;width:864px;height:150px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"flex:1;font-size:26px;line-height:1.4;color:{INK};word-break:keep-all", e(t))
             + p(f"width:170px;text-align:center;font-size:64px;font-weight:900;color:{ERRC}", f'{a_}<span style="font-size:28px">{u}</span>')
             + p(f"width:170px;text-align:center;font-size:64px;font-weight:900;color:{SRV}", f'{b_}<span style="font-size:28px">{u}</span>') + '</div>')
o.append(card(RX, 620, 864, 210, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK};word-break:keep-all", "있을 때는 GET 한 번이 줄고, 빈 화면이 없어요")
              + p(f"margin-top:10px;font-size:23px;line-height:1.5;color:{SUB};word-break:keep-all", "대신 서버가 주문을 읽는 만큼 첫 응답이 늦어지고, 그동안 loading.tsx 글을 먼저 보내요"), 3, SRV))
W("cmp3", o, "prefetch가 있을 때와 없을 때를 같은 조건으로 나란히 놓았어요. 두 사진 모두 브라우저의 GET /api/orders를 3초 늦추고, 연 지 1초 뒤에 찍었어요. 없을 때는 제목만 있고 목록이 비어 있어요. 있을 때는 목록이 이미 있어요. 첫 HTML에 든 주문 줄은 " + f"{ST3[0][1]}개와 {ST3[0][2]}개, 연 뒤 3초 동안 브라우저가 보낸 GET은 {ST3[1][1]}번과 {ST3[1][2]}번이었어요." + " 대신 서버가 주문을 다 읽어야 목록을 보낼 수 있어서, 그동안은 loading.tsx 글을 먼저 보내요. 막대는 수업 화면에서 끌어 볼 수 있고 PDF에는 반반 모습이 들어가요." + SHOT + HOLD.format(what="GET /api/orders", ms="3"))

# =====================================================================================================================
# Part 6: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P6, "서버 prefetch에 fetchOrders를 넣으면 오류 없이 빈 목록이 와요")
FO = F("fetchorders:app/admin/orders/page.tsx")
a5 = next(i for i, l in enumerate(FO) if "prefetchQuery" in l)
e5 = ed("fetchorders:app/admin/orders/page.tsx", left=96, top=196, w=900, fs=26, a=a5, b=a5 + 4)
o.append(e5.html())
o.append(e5.boxw(1, e5.find("fetchOrders"), "fetchOrders", ERRC))
rows = curl_rows("fetchorders", 0) + curl_rows("fetchorders", 3) + [("dim", "(next dev 터미널)")] + [("out", l) for l in devlines(RES["html"]["fetchorders"]["dev"])]
t5, t5h, t5l = term(96, 196 + e5.h + 30, 1100, trunc(rows, 1100, 21), 21, "터미널", rise(2))
o.append(t5)
o.append(tag(96, 196 + e5.h + 30 + t5h + 40, "빨간 줄이 하나도 없어요. prefetchQuery는 실패해도 throw하지 않아요", ERRC, 3, 26, lead=False))
b5 = adm(1240, 196, 584, "first_fetchorders", h_css=300, y0=60, attrs=rise(3))
o.append(b5.html())
o.append(tag(1240, 196 + b5.h + 40, "그래서 브라우저가 다시 받을 때까지 비어요", SUB, 3, 24, lead=False))
o.append(why("서버에서는 getOrders를 넣어요. 실패를 알고 싶으면 fetchQuery로 바꿔 보면 오류가 보여요", 4))
W("er1", o, "4파트에서 본 짧은 주소 문제가 조용히 숨는 경우예요. 서버 page의 prefetchQuery에 브라우저용 fetchOrders를 넣었어요. curl로 받으면 주문 줄이 0개이고 빈 ul만 있어요. 그런데 dev 터미널에는 GET 200만 있고 오류가 없어요. prefetchQuery는 미리 받기가 실패해도 오류를 던지지 않고 그냥 넘어가요. 그러면 브라우저의 useQuery가 칸이 비었다고 보고 다시 받아서 결국 목록은 보여요. 그래서 고장 난 줄 모르고 지나치기 쉬워요. 서버에서는 getOrders를 넣고, 의심스러우면 fetchQuery로 바꿔 오류를 확인해요." + PRET + TERM + SHOT + HOLD.format(what="GET /api/orders", ms="3"))

o = [sec("er2")] + head(P6, "prefetch 키와 useQuery 키가 다르면 데이터는 실려 와도 못 찾아요")
KM = F("keymismatch:app/admin/orders/page.tsx")
a6 = next(i for i, l in enumerate(KM) if "prefetchQuery" in l)
e6 = ed("keymismatch:app/admin/orders/page.tsx", left=96, top=196, w=860, fs=26, a=a6, b=a6 + 4, path="app › admin › orders › page.tsx")
o.append(e6.html())
o.append(e6.boxw(1, e6.find("admin-orders"), '["admin-orders"]', ERRC))
e7 = ed("components/OrderAdmin.tsx", left=1000, top=196, w=824, fs=26, a=7, b=11, path="components › OrderAdmin.tsx")
o.append(e7.html())
o.append(e7.boxw(1, e7.find("queryKey"), '["orders"]', READ))
rows = curl_rows("keymismatch", 0) + curl_rows("keymismatch", 1) + curl_rows("keymismatch", 4)
t6, t6h, t6l = term(96, 196 + max(e6.h, e7.h) + 30, 1728, rows, 23, "터미널", rise(2))
o.append(t6)
o.append(tag(1300, t6l(1), "주문 줄 0개", ERRC, 2, 26))
o.append(tag(1300, t6l(3), "데이터는 실려 왔어요", SRV, 3, 26))
o.append(tag(1300, t6l(5), "다른 키 이름으로", SRV, 3, 26))
o.append(why("키는 칸의 이름이에요. 서버와 브라우저가 글자 하나까지 같은 이름을 써야 해요", 4))
W("er2", o, "서버 prefetch의 키를 admin-orders로, OrderAdmin의 useQuery 키는 orders로 두면 어떻게 될까요? curl로 받으면 주문 줄은 0개예요. 그런데 하늘은 한 번, admin-orders는 두 번 나와요. 데이터는 dehydrate로 HTML 뒤쪽에 실려 왔지만, admin-orders라는 다른 칸에 들어갔어요. useQuery는 orders 칸을 찾으니 비어 있다고 보고 브라우저에서 다시 받아요. 키는 칸의 이름이라 서버와 브라우저가 똑같이 써야 해요. 실제 앱에서는 키를 한 파일에 상수로 모아 두기도 해요." + PRET + TERM)

o = [sec("er3")] + head(P6, "invalidateQueries의 키에 오타가 있으면 다시 받지 않아요")
WK = F("wrongkey:components/OrderAdmin.tsx")
a7 = next(i for i, l in enumerate(WK) if "onSuccess" in l)
e8 = ed("wrongkey:components/OrderAdmin.tsx", left=96, top=196, w=1100, fs=22, a=a7 - 2, b=a7 + 2)
o.append(e8.html())
o.append(e8.boxw(1, e8.find("onSuccess"), '["order"]', ERRC))
WL = tl(TLS["wrongkey"][0]["log"])
l8, l8h, l8l, l8lh = logbox(96, 196 + e8.h + 30, 1100, WL, 23, "브라우저 기록", rise(2))
o.append(l8)
o.append(tag(96, 196 + e8.h + 30 + l8h + 40, "GET /api/orders가 없어요. dev 터미널도 PATCH 한 줄뿐이에요", ERRC, 3, 26, lead=False))
b8 = adm(1240, 196, 584, "wrongkey_after", h_css=300, y0=140, attrs=rise(3))
o.append(b8.html())
o.append(box(3, *b8.rect(R("wrongkey_after", "li", "1번"), 4), ERRC, 5, 10))
o.append(tag(1240, 196 + b8.h + 40, "서버는 " + TLS["wrongkey"][0]["server"][0] + ", 화면의 1번은 그대로", ERRC, 3, 24, lead=False))
o.append(why("[\"order\"]라는 칸을 보는 화면이 없으니 아무 일도 안 일어나요. 오류도 안 나요", 4))
W("er3", o, "onSuccess에서 invalidateQueries의 키를 [\"order\"]로 잘못 적었어요. s 하나가 빠졌어요. 누르면 PATCH는 성공하고 서버 파일의 1번은 완료가 돼요. 그런데 브라우저 기록에 GET /api/orders가 없어요. order라는 칸을 보는 화면이 없으니 다시 받을 것이 없거든요. 오류도 나지 않아서, 버튼은 완료로 바꾸기로 돌아오고 목록은 준비 중 그대로예요. 1파트의 버튼만 있던 코드와 같은 모습이에요. 키는 useQuery와 글자 하나까지 같아야 해요." + PRET + SHOT + TLOG)

o = [sec("er4")] + head(P6, "loading.tsx 없이 connection()을 부르면 dev가 오류를 띄워요")
NL = RES["html"]["noloading"]["dev"].split("\n")
i9 = next(i for i, l in enumerate(NL) if l.startswith("Error: Route"))
NL = [l for l in NL[i9:] if l.strip() and not l.startswith(("Learn more", "Ways to fix", "  - [cache]", "  - [block]"))]
rows = trunc(rows_of(NL), 1728, 20)
t9, t9h, t9l = term(96, 196, 1728, rows, 20, "next-cafe · npm run dev (loading.tsx를 지웠을 때)")
o.append(t9)
o.append(tint(1, 112, t9l(0) - 15, 1696, 30, "#FF7B72", 0.20))
o.append(tint(2, 112, t9l(next(i for i, (k, l) in enumerate(rows) if "[stream]" in l)) - 15, 1696, 30, "#7EE787", 0.20))
o.append(tint(3, 112, t9l(next(i for i, (k, l) in enumerate(rows) if l.startswith(">"))) - 15, 1696, 30, "#E3B341", 0.24))
YB = 196 + t9h + 40
o.append(chip(96, YB, "app/admin/orders/loading.tsx", OKC, rise(4), 26))
o.append(p(f"position:absolute;left:600px;top:{YB + 6}px;font-size:27px;color:{INK}", "를 두면 Next가 이 page를 Suspense로 감싸요. 오류가 사라져요", fade(4)))
o.append(tag(96, YB + 100, f"이 상태로 build하면: {[l for l in caps('13-build-noloading.log').split(chr(10)) if l.startswith('Error occurred prerendering')][0].split(' Read more')[0]}", ERRC, 5, 22, lead=False, mono=True))
W("er4", o, "loading.tsx를 지우고 /admin/orders를 열면 화면은 나오지만 dev 터미널과 화면 구석에 오류가 떠요. Next.js encountered uncached data during prerendering이에요. 미리 만들 수 없는 것을 Suspense 밖에서 기다렸다는 뜻이에요. 고치는 법 첫째 줄이 Suspense로 감싸라는 [stream]이에요. 97에서 배운 loading.tsx를 두면 Next가 page를 Suspense로 감싸 줘요. 오류가 가리키는 줄은 page.tsx 19번째 줄의 await connection()이에요. 이 상태로 npm run build를 치면 Error occurred prerendering page로 build가 멈춰요." + TERM + " 고치는 법의 [cache], [block] 줄과 Learn more 줄은 줄였어요. 아래 빨간 줄은 같은 상태로 build했을 때 실제로 찍힌 줄이에요.")

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P7, "바꾸다 실패하면 mutation.isError로 안내 한 줄을 보여 줘요")
IE = F("iserror:components/OrderAdmin.tsx")
a8 = next(i for i, l in enumerate(IE) if "mutation.isError" in l)
e10 = ed("iserror:components/OrderAdmin.tsx", left=96, top=196, w=1100, fs=24, a=a8 - 1, b=a8 + 5)
o.append(e10.html())
o.append(e10.tint(1, 1, 4, GR, 0.25))
o.append(tag(96, 196 + e10.h + 36, "더한 다섯 줄 (이 장에서만 넣어 봤어요)", OKC, 1, 24, lead=False))
dv = devlines(SC["iserror"]["dev"])
rows = [("dim", f"(다른 화면에서 2번을 지웠어요: DELETE {SC['iserror']['del']})"), ("dim", "(지워진 2번의 완료로 바꾸기를 눌러요)")] + [("err" if " 404 " in l else "out", l) for l in dv]
t10, t10h, t10l = term(96, 196 + e10.h + 80, 1100, rows, 22, "next-cafe · npm run dev", rise(2))
o.append(t10)
o.append(tag(96, 196 + e10.h + 80 + t10h + 40, "patchOrderStatus가 404에서 throw → isError true, variables 2", ERRC, 3, 24, lead=False))
b10 = adm(1240, 196, 584, "iserror_after", h_css=330, y0=140, attrs=rise(3))
o.append(b10.html())
o.append(box(3, *b10.rect(R("iserror_after", "li", "바꾸지 못했어요"), 4), ERRC, 5, 8))
o.append(tag(1240, 196 + b10.h + 40, "화면의 2번은 아직 남아 있어요", SUB, 4, 24, lead=False))
o.append(why("실패는 나도 모르게 지나가기 쉬워요. 누른 사람에게 다음에 할 일을 알려 줘요", 4))
W("rt1", o, "가게에 화면이 여러 대면 이런 일이 생겨요. 다른 화면에서 2번 주문을 지웠는데, 이 화면에는 아직 2번이 있어요. 2번의 완료로 바꾸기를 누르면 PATCH /api/orders/2가 404로 돌아와요. patchOrderStatus는 ok가 아니면 throw하니 useMutation은 실패로 보고 isError를 true로 바꿔요. 그때 variables는 2예요. 목록 위에 2번 주문을 바꾸지 못했어요, 새로고침해 보세요 한 줄을 보여 줬어요. 이 다섯 줄은 이 장에서만 넣어 본 코드라 tools/start의 OrderAdmin에는 없어요. 실패한 뒤에도 다시 받고 싶으면 onSettled에 invalidateQueries를 두는 방법도 있어요." + PRET + SHOT + DEVL)

o = [sec("rt2")] + head(P7, "주방 태블릿에서 누르면, 계산대 화면은 5초 안에 따라와요")
bk = adm(96, 236, 700, "kitchen_after", h_css=300, y0=140)
o.append(p(f"position:absolute;left:96px;top:192px;font-size:26px;font-weight:900;color:{WRITE}", "주방 태블릿 · /admin/orders"))
o.append(bk.html())
o.append(box(1, *bk.rect(R("kitchen_after", "li", "1번"), 4), OKC, 5, 10))
o.append(tag(96, 236 + bk.h + 40, "1번을 눌러 완료. 같은 탭은 invalidateQueries로 바로 바뀌어요", OKC, 1, 24, lead=False))
cb = Browser(960, 236, 864, "counter_before", url=ORDERS, h_css=280, y0=150, attrs=rise(2))
ca = Browser(960, 236, 864, "counter_after", url=ORDERS, h_css=280, y0=150, attrs=rise(3))
o.append(p(f"position:absolute;left:960px;top:192px;font-size:26px;font-weight:900;color:{READ}", "계산대 · 다른 기기의 /orders", fade(2)))
o.append(cb.html())
o.append(ca.html())
o.append(box(4, *ca.rect(R("counter_after", "status", "완료", 0), 6), OKC, 5, 10))
o.append(p(f"position:absolute;left:960px;top:{236 + ca.h + 30}px;font-size:64px;font-weight:900;color:{READ};line-height:1", f'<span{COUNT(3)}>{SC["tablets"]["counterMs"] / 1000:.1f}</span><span style="font-size:30px"> 초 뒤</span>', fade(3)))
o.append(p(f"position:absolute;left:960px;top:{236 + ca.h + 110}px;width:864px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "110의 refetchInterval 5000이 다음 차례에 받아 왔어요. 다른 기기는 캐시가 따로예요", fade(3)))
W("rt2", o, "실제 가게처럼 화면 두 대를 띄웠어요. 주방 태블릿은 주문 관리, 계산대는 110의 주문 현황이에요. 서로 다른 브라우저라 QueryClient와 캐시 칸도 따로예요. 주방에서 1번을 누르면 주방 화면은 invalidateQueries로 바로 완료가 돼요. 계산대는 그 사실을 몰라요. 110에서 넣은 refetchInterval 5000이 다음 차례에 다시 받으면서 따라와요. 이번 실행에서는 누르고 " + f"{SC['tablets']['counterMs'] / 1000:.1f}초 뒤에 계산대가 완료로 바뀌었어요." + " 5초보다 빨리 맞춰야 하면 112 이후에 실시간 알림 같은 방법을 써요." + SHOT + " 두 화면은 Playwright의 다른 브라우저 컨텍스트 두 개예요.")

o = [sec("rt3")] + head(P7, "npm start에서도 새 주문이 새로고침마다 들어 있어요")
SN = caps("16-start-new-order.txt").rstrip("\n").split("\n")
rows = []
for l in SN:
    rows.append(("cmd", l[2:]) if l.startswith("$ ") else ("out", l))
t11, t11h, t11l = term(96, 196, 1728, trunc(rows, 1728, 21), 21, "next-cafe · npm start 뒤")
o.append(t11)
i11 = max(i for i, (k, l) in enumerate(rows) if "별" in l)
o.append(tint(2, 112, t11l(i11) - 16, 1696, 32, "#7EE787", 0.20))
o.append(tint(1, 112, t11l(next(i for i, (k, l) in enumerate(rows) if l.startswith('{"id":4'))) - 16, 1696, 32, "#E3B341", 0.22))
o.append(tag(96, 196 + t11h + 50, "◐ /admin/orders: 주문은 build 때가 아니라 요청 때 읽어요", SRV, 3, 28, lead=False))
o.append(tag(96, 196 + t11h + 106, "그래서 build한 뒤에 들어온 4번 별 님도 첫 HTML에 있어요", OKC, 3, 26, lead=False))
W("rt3", o, "손님에게 내보낼 모양으로 확인해요. npm run build 뒤 npm start로 띄우고 curl로 받으면 주문 세 줄이 들어 있어요. 그다음 4번 별 님의 주문을 하나 더 넣고 다시 받으면 4번이 바로 들어 있어요. 19장에서 본 ◐ 표시 덕분이에요. 틀만 build 때 만들고 주문은 요청이 올 때마다 getOrders로 읽어요. connection()이 없어서 build 때 주문이 굳었다면 4번은 안 보였을 거예요." + TERM + " 이 출력은 같은 코드를 npm start로 띄워 받은 실제 값이에요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이런 모습이 보이면 여기를 봐요")
TR = [("서버는 완료인데 화면은 준비 중", "onSuccess에서 다시 받지 않았어요", "invalidateQueries([\"orders\"])"),
      ("버튼이 잠깐 \"완료로 바꾸기\"로 돌아와요", "onSuccess를 { }로 감쌌어요", "중괄호 없이 돌려줘요"),
      ("세 버튼이 모두 \"바꾸는 중\"", "isPending만 봤어요", "&& variables === o.id"),
      ("HTML에 빈 <ul>, 오류는 없음", "서버 prefetch에 fetchOrders", "queryFn: getOrders"),
      ("Failed to parse URL from /api/orders", "서버에서 짧은 주소로 fetch", "getOrders()를 바로"),
      ("\"admin-orders\"는 있는데 줄은 0개", "prefetch 키와 useQuery 키가 달라요", "둘 다 [\"orders\"]"),
      ("encountered uncached data during prerendering", "loading.tsx 없이 connection()", "loading.tsx 두기"),
      ("{\"error\":\"없는 주문이에요\"} (404)", "없는 번호로 PATCH했어요", "isError일 때 안내 한 줄")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;font-family:{MONO};font-size:22px;font-weight:700;color:{ERRC};word-break:keep-all;padding-right:20px", e(a_))
                 + p(f"width:520px;font-size:25px;color:{SUB};word-break:keep-all", e(b_))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "쓰기와 미리 받기에서 막히면 이 표를 봐요. 왼쪽이 보이는 모습이나 메시지, 가운데가 원인, 오른쪽이 고치는 법이에요. 위의 셋은 2, 3파트, 가운데 넷은 4파트와 6파트, 마지막은 7파트에서 본 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("버튼으로 서버 데이터를 바꿔요", "useMutation({ mutationFn })", "mutation.mutate(o.id)", WRITE),
       ("누른 줄만 기다리게 해요", "isPending && variables === o.id", "disabled와 글자 둘 다", WRITE),
       ("바꾼 뒤 같은 데이터를 보는 화면을 맞춰요", "onSuccess: () => invalidateQueries", "Promise를 돌려줘요", INV),
       ("첫 HTML부터 목록을 채워요", "prefetchQuery → dehydrate", "HydrationBoundary로 감싸기", SRV),
       ("서버에서 데이터를 읽어요", "queryFn: getOrders", "짧은 주소 fetch는 브라우저만", SRV),
       ("요청 때마다 새로 만들어요", "await connection()", "loading.tsx와 같이", SRV)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:112px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:640px;font-size:29px;color:{INK};word-break:keep-all", e(when))
                 + p(f"width:640px;font-family:{MONO};font-size:24px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-size:24px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 버튼으로 서버 데이터를 바꿀 때는 useMutation에 mutationFn을 넣고 mutate를 불러요. 누른 줄만 기다리게 하려면 isPending과 variables를 같이 봐요. 바꾼 뒤에는 onSuccess에서 invalidateQueries를 돌려줘서 같은 키를 보는 화면을 다시 받게 해요. 첫 HTML부터 목록을 채우려면 서버에서 prefetchQuery, dehydrate, HydrationBoundary를 짝으로 쓰고, 서버에서는 getOrders를 바로 불러요. 요청 때마다 새로 만들 화면은 connection()과 loading.tsx를 같이 둬요. 112에서는 이것들을 모아 카페 주문 화면을 끝까지 만들어요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "쓰기와 미리 받기에 쓰는 줄")
CA = [("쓰기", 'const queryClient = useQueryClient();\nconst mutation = useMutation({\n  mutationFn: (id: number) => patchOrderStatus(id, "완료"),\n  onSuccess: () =>\n    queryClient.invalidateQueries({ queryKey: ["orders"] }),\n});'),
      ("버튼", "disabled={mutation.isPending && mutation.variables === o.id}\nonClick={() => mutation.mutate(o.id)}")]
CB = [("서버 page", 'await connection();\nconst queryClient = new QueryClient();\nawait queryClient.prefetchQuery({\n  queryKey: ["orders"], queryFn: getOrders,\n});\n<HydrationBoundary state={dehydrate(queryClient)}>'),
      ("확인", 'curl -s …/admin/orders | grep -o "완료로 바꾸기" | wc -l'),
      ("하지 않기", "onSuccess: () => { invalidate… }\n서버에서 fetch(\"/api/orders\")")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 44 + 34 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:130px;flex:none;font-size:23px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:20px;line-height:34px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "브라우저 · OrderAdmin", WRITE, CA, 900)
o += sheet(1040, "서버 · page.tsx", SRV, CB, 784)
W("cheatsheet", o, "쓰기와 미리 받기에 쓰는 줄을 한 장에 모았어요. 왼쪽은 브라우저 쪽 OrderAdmin이에요. useMutation과 onSuccess의 invalidateQueries, 누른 줄만 기다리는 버튼이에요. 오른쪽은 서버 page예요. connection, prefetchQuery, HydrationBoundary로 첫 HTML을 채우고, curl로 확인해요. 아래 빨간 두 줄은 오늘 본 함정이에요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", WRITE, "가장 작은 예제", "min1", "min3"), ("Search", WRITE, "하나씩 보기", "fn", "ret"),
         ("Cloud", SRV, "서버에서 미리 받기", "empty", "stream"), ("Activity", OR, "비교하기", "cmp1", "cmp3"), ("Warning", RED, "오류와 함정", "er1", "er4"),
         ("Star", OKC, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "fn", "pending", "order", "orders", "ret", "empty", "prefetch", "curl", "stale", "getorders", "conn", "stream",
        "cmp1", "cmp2", "cmp3", "er1", "er2", "er3", "er4", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 curl로 주문을 바꾸던 가게와, 버튼에서 PATCH만 불렀을 때 화면이 안 바뀌는 장면이에요. 2파트는 useMutation과 onSuccess 한 줄, 3파트는 mutationFn, 누른 줄만 기다리기, 일어나는 순서, 같은 키, onSuccess의 모양이에요. 4파트는 서버에서 미리 받아 첫 HTML을 채워요. 5파트는 106과 비교하고, 6파트는 함정 넷, 7파트는 실패 안내, 화면 두 대, npm start 확인이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T09:00:00Z"}, "lists": "js", "title": "Next.js 18: TanStack Query 2, 쓰기와 서버에서 미리 받기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
