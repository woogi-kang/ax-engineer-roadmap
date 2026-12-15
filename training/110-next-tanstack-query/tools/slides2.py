import math
# Slides of deck 110, part 5 to the end, the table of contents and deck.json. Run through gen.py after slides.py.
P5, P6, P7, P8 = "5. Devtools", "6. 비교하기", "7. 오류와 함정", "8. 실제 상황"


def dt_pt(x0, y0, w, crop, px, py):
    """A point of a Devtools screenshot (px) on a cut placed at (x0, y0) with width w."""
    s = w / (crop[2] - crop[0])
    return x0 + (px - crop[0]) * s, y0 + (py - crop[1]) * s


def dt_rect(x0, y0, w, crop, r, pad=6):
    s = w / (crop[2] - crop[0])
    x, y = dt_pt(x0, y0, w, crop, r[0], r[1])
    return x - pad, y - pad, r[2] * s + 2 * pad, r[3] * s + 2 * pad


# =====================================================================================================================
# Part 5: Devtools
# =====================================================================================================================
o = [sec("devtools")] + head(P5, "Devtools로 캐시 칸과 신선한지를 눈으로 봐요")
lc = (1640, 1180, 2000, 1440)
li, lih = shot_img(96, 236, 300, "dt_closed", lc)
o.append(head_label(96, 190, "오른쪽 아래 로고", QRY, None, 24))
o.append(li)
o.append(ring(1, *dt_rect(96, 236, 300, lc, (1880, 1320, 96, 96), 0), QRY, 6))
o.append(tag(96, 236 + lih + 40, "누르면 패널이 열려요", QRY, 1, 24, lead=False))
DC = (0, 440, 2000, 1440)
DX0, DY0, DW = 470, 196, 1354
di, dih = shot_img(DX0, DY0, DW, "dt_detail", DC, rise(1))
o.append(di)
o.append(box(2, *dt_rect(DX0, DY0, DW, DC, (0, 622, 1006, 48), 4), QRY, 5, 8))
o.append(box(3, *dt_rect(DX0, DY0, DW, DC, (1880, 510, 106, 96), 4), CACHE, 5, 10))
o.append(box(4, *dt_rect(DX0, DY0, DW, DC, (1028, 620, 960, 80), 4), SUB, 4, 8))
o.append(box(5, *dt_rect(DX0, DY0, DW, DC, (1034, 1080, 210, 38), 4), BRW, 5, 8))
for order, (t, c) in enumerate([("① 칸 이름 [\"orders\"]", QRY), ("② fresh: 아직 신선해요", CACHE), ("③ 보는 곳 1개, 받은 시각", SUB), ("④ 담긴 주문 2개", BRW)], 2):
    o.append(tag(96, 620 + (order - 2) * 70, t, c, order, 25, lead=False, w=360))
W("devtools", o, "providers.tsx에 넣은 ReactQueryDevtools는 개발 서버에서 화면 오른쪽 아래에 TanStack 로고를 띄워요. 누르면 아래쪽에 패널이 열려요. 왼쪽 목록에 [\"orders\"] 칸이 보이고, 누르면 오른쪽에 자세한 내용이 나와요. 초록색 fresh는 받은 지 staleTime 60초가 안 돼 신선하다는 뜻이에요. Observers 1은 이 칸을 보는 컴포넌트가 하나라는 뜻이고, Last Updated는 마지막으로 받은 시각이에요. Data를 펼치면 서버에서 받은 주문 두 개가 그대로 들어 있어요. Refetch 버튼으로 지금 다시 받게 할 수도 있어요. 화면이 이상할 때 캐시에 무엇이 들었는지부터 여기서 봐요." + DTL)

# build drops the Devtools
o = [sec("nodevtools")] + head(P5, "npm run build로 만든 앱에는 Devtools가 들어가지 않아요")
bd = B(96, 236, 420, "orders_two", 700, url="localhost:3000/orders")
o.append(head_label(96, 190, "npm run dev", BRW, None, 26))
o.append(bd.html())
o.append(ring(1, *bd.rect((500, 640, 48, 48), 2), QRY, 6))
bs = B(556, 236, 420, "start_orders", 700, url="localhost:3000/orders", attrs=rise(2))
o.append(head_label(556, 190, "build 뒤 npm start", SRV, 2, 26))
o.append(bs.html())
dev_chunk = RES["devHtmlScripts"][0] if RES["devHtmlScripts"] else ""
rows_ = [("dev의 /orders HTML", dev_chunk, QRY, 1), ("start의 /orders HTML", f"query-devtools {RES['startHtmlDevtools']}번", SRV, 3),
         ("build한 .next/static", f"Devtools 코드 {RES['staticTsqd']}개 파일", SRV, 3), ("start 화면의 로고 버튼", f"{RES['startDtButton']}개", SRV, 3)]
for k, (a_, b_, c, order) in enumerate(rows_):
    o.append(f'<div{fade(order)} style="position:absolute;left:1030px;top:{236 + k * 150}px;width:794px;height:150px;display:flex;flex-direction:column;justify-content:center;gap:8px;border-top:2px solid {LINE}">'
             + p(f"font-size:26px;color:{INK}", e(a_)) + p(f"font-family:{MONO};font-size:{17 if k == 0 else 24}px;font-weight:700;color:{c};white-space:nowrap", e(b_)) + '</div>')
o.append(why("개발할 때만 필요한 도구라, 손님이 받는 코드에는 빠져서 가벼워요", 4))
W("nodevtools", o, "Devtools는 개발할 때만 쓰는 도구예요. ReactQueryDevtools는 NODE_ENV가 production이면 아무것도 그리지 않도록 만들어져 있어요. 그래서 npm run build로 만든 앱을 npm start로 띄우면 오른쪽 아래 로고가 없어요. 103에서 본 N 표시가 start에서 사라진 것과 같은 모양이에요. 표의 값은 이 프로젝트에서 실제로 잰 값이에요. dev의 /orders HTML에는 query-devtools 조각 파일 이름이 들어 있고, start의 HTML과 build한 .next/static에는 Devtools 코드가 없었어요. 그래서 providers.tsx에 넣어 둔 채로 배포해도 괜찮아요." + SHOT + " 표의 값은 실험 스크립트(tools/demo.js)가 curl로 받은 HTML과 .next/static 파일을 검사해 센 값이에요.")

# =====================================================================================================================
# Part 6: compare
# =====================================================================================================================
o = [sec("cmpcode")] + head(P6, "같은 일을 하는 코드: useEffect로는 길고, useQuery로는 짧아요")
EV = V("effect", "components/OrderBoard.tsx")
e_end = next(i for i, l in enumerate(EV) if l.startswith("  }, []);")) + 1
ce = Ed(96, 236, 900, EV[6:e_end], fname="OrderBoard.tsx", fs=19, start=7, path="useEffect + fetch (92, 93)", min_fs=14, clip=True)
o.append(head_label(96, 190, f"useEffect · state와 effect {e_end - 6}줄", EFF, None, 26))
o.append(ce.html())
LQ = F("components/OrderBoard.tsx")
q_end = next(i for i, l in enumerate(LQ) if l.startswith("  });")) + 1
cq = Ed(1040, 236, 784, LQ[6:q_end], fname="OrderBoard.tsx", fs=20, start=7, path="useQuery (110)", min_fs=14, clip=True, attrs=rise(1))
o.append(head_label(1040, 190, f"useQuery · {q_end - 6}줄", QRY, 1, 26))
o.append(cq.html())
o.append(ce.tint(2, 0, 4, EFF, 0.25))
o.append(ce.tint(2, 8, 11, EFF, 0.18))
o.append(ce.tint(2, 22, 2, REF, 0.25))
o.append(cq.tint(2, 0, len(cq.lines), QRY, 0.25))
o.append(tag(1040, cq.top + cq.h + 50, "state 넷, try·catch·finally, setInterval이 useQuery 한 번으로", QRY, 3, 24, lead=False, w=784))
o.append(tag(1040, cq.top + cq.h + 140, "그 아래 그리는 부분(받는 중, 실패, 목록)은 두 코드가 거의 같아요", SUB, 3, 24, lead=False, w=784))
W("cmpcode", o, "1파트에서 본 useEffect 버전과 오늘의 useQuery 버전을 나란히 놓았어요. 둘 다 같은 주문 목록을 받고, 5초마다 다시 받고, 받는 중과 실패를 따로 그려요. 왼쪽은 state 네 개, try와 catch와 finally, setInterval과 clearInterval을 손으로 챙겨요. 오른쪽은 useQuery 한 번에 같은 일을 맡겨요. 왼쪽은 state와 useEffect 부분, 오른쪽은 useQuery 호출 부분만 옮겼어요. 그 아래 그리는 부분은 두 코드가 거의 같아요. 줄 수보다 중요한 건 4파트에서 본 것들이에요. 같은 칸을 나눠 쓰고, 실패하면 다시 해 보고, 화면을 오갈 때 캐시를 보여 주는 일은 왼쪽 코드에는 없어요." + PRET + "")

# server component vs useQuery
o = [sec("cmpserver")] + head(P6, "모든 서버 데이터에 useQuery가 필요하지는 않아요")
CT = [("", "서버 컴포넌트에서 받기 (99)", "useQuery (110)"),
      ("어디서 받나요", "Next 서버에서, HTML을 만들 때", "브라우저에서, JS가 돈 뒤"),
      ("처음 HTML에", "내용이 들어 있어요", "\"불러오는 중\"만 (15쪽)"),
      ("열어 둔 채 바뀌면", "새로 고침해야 보여요", "5초마다 따라와요"),
      ("어울리는 화면", "메뉴판, 소개", "주문 현황, 카운터 화면")]
for k, (a_, b_, c_) in enumerate(CT):
    head_ = k == 0
    o.append(f'<div{fade(k) if k > 1 else ""} style="position:absolute;left:96px;top:{210 + k * 118}px;width:1728px;height:118px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:400px;font-size:28px;font-weight:700;color:{SUB}", e(a_))
             + p(f"width:660px;font-size:{30 if head_ else 28}px;font-weight:{900 if head_ else 400};color:{SRV if head_ else INK}", e(b_))
             + p(f"flex:1;font-size:{30 if head_ else 28}px;font-weight:{900 if head_ else 400};color:{QRY if head_ else INK}", e(c_)) + '</div>')
o.append(caption(830, "검색에 나와야 하고 열 때 한 번 보면 되는 화면은 서버 컴포넌트, 열어 둔 채 바뀌는 화면은 useQuery", 5, INK, 28))
W("cmpserver", o, "99에서 메뉴판은 서버 컴포넌트에서 받았어요. 서버가 HTML을 만들 때 데이터를 넣으니 처음 받은 HTML에 메뉴가 있고 검색에도 나와요. 대신 화면을 열어 둔 채 서버가 바뀌면 새로 고침해야 보여요. useQuery는 반대예요. 브라우저에서 JS가 돈 뒤에 받으니 처음 HTML에는 불러오는 중만 있지만, 열어 둔 동안 계속 따라와요. 그래서 메뉴판과 소개 페이지는 서버 컴포넌트가, 주문 현황과 카운터 화면은 useQuery가 맞아요. 서버 컴포넌트에서 먼저 받아 useQuery에 넘기는 방법도 있는데 다음 강의에서 다뤄요.")

# zustand vs tanstack
o = [sec("cmpstate")] + head(P6, "Zustand는 내 브라우저의 값, TanStack Query는 서버 값의 사본")
for k, (x, title, c, rows) in enumerate([(96, "Zustand (109)", ZUS, [("담는 것", "장바구니, 열린 메뉴"), ("주인", "내 브라우저"), ("바뀌는 때", "내가 담을 때"), ("챙길 일", "저장 (persist)")]),
                                          (984, "TanStack Query (110)", QRY, [("담는 것", "주문 목록 사본"), ("주인", "서버 data/orders.json"), ("바뀌는 때", "다른 손님, 바리스타"), ("챙길 일", "받는 중, 실패, 낡음, 다시 받기")])]):
    at = rise(1) if k else ""
    o.append(p(f"position:absolute;left:{x}px;top:200px;font-size:36px;font-weight:900;color:{c}", e(title), at))
    for j, (a_, b_) in enumerate(rows):
        o.append(f'<div{at} style="position:absolute;left:{x}px;top:{270 + j * 110}px;width:840px;height:110px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:200px;font-size:26px;color:{SUB}", e(a_)) + p(f"flex:1;font-size:30px;font-weight:700;color:{INK}", e(b_)) + '</div>')
o.append(card(96, 770, 1728, 150, p(f"font-size:27px;line-height:1.55;color:{INK};word-break:keep-all", f'한 앱에서 둘을 같이 써요. providers.tsx 안에 <b style="color:{QRY}">QueryClientProvider</b>와 <b style="color:{ZUS}">CartStoreProvider</b>가 함께 있어요(7쪽). 서버 값을 Zustand에 옮겨 담으면 낡는 것을 직접 챙겨야 해요.'), 2))
W("cmpstate", o, "109의 Zustand와 오늘의 TanStack Query는 둘 다 여러 컴포넌트가 같은 값을 보게 해 줘서 헷갈리기 쉬워요. 차이는 주인이에요. 장바구니는 내 브라우저가 주인이고 내가 담을 때만 바뀌니 Zustand에 두고 persist로 저장하면 돼요. 주문 목록은 서버가 주인이라 언제든 낡을 수 있어요. 그래서 받는 중, 실패, 낡음, 다시 받기를 챙기는 TanStack Query에 맡겨요. 한 앱에서 둘을 같이 쓰고, 실제로 providers.tsx 안에 두 Provider가 함께 있어요. 받은 주문을 Zustand에 다시 옮겨 담으면 언제 낡았는지 직접 챙겨야 해서 같은 일을 두 번 하게 돼요.")

# =====================================================================================================================
# Part 7: traps
# =====================================================================================================================
def ovl_crop(shot):
    """The error dialog of the Next.js dev overlay, cut out of the 1100 x 700 screenshot (2x)."""
    im = Image.open(os.path.join(SHOTS, shot + ".png")).convert("RGB")
    px = im.load()
    W_, H_ = im.size
    bg = px[20, 20]
    col = 300
    top = next(y for y in range(H_) if sum(abs(a - b) for a, b in zip(px[col, y], bg)) > 6)
    bot = next(y for y in range(int(H_ * 0.84), 0, -1) if sum(abs(a - b) for a, b in zip(px[col, y], bg)) > 6)
    left = next(x for x in range(W_) if sum(abs(a - b) for a, b in zip(px[x, (top + bot) // 2], bg)) > 6)
    right = next(x for x in range(W_ - 1, 0, -1) if sum(abs(a - b) for a, b in zip(px[x, (top + bot) // 2], bg)) > 6)
    if bot >= int(H_ * 0.84) - 1:   # the card runs on below the cut: end it on an empty row between two lines of text
        def blank(y):
            c0 = px[left + 12, y]
            return all(sum(abs(a - b) for a, b in zip(px[x, y], c0)) <= 6 for x in range(left + 12, right - 12, 2))
        y = int(H_ * 0.84)
        while y > top and not all(blank(y - k) for k in range(8)):
            y -= 1
        bot = y - 4
    return (left, top, right + 1, bot + 1)


def trap(sid, title, shot, code_path, code_lines, a, mark_i, mark_w, fix, notes, logneedle, h_max=560):
    o = [sec(sid)] + head(P7, title)
    cr = ovl_crop(shot)
    w = 1060
    hh = int(w * (cr[3] - cr[1]) / (cr[2] - cr[0]))
    if hh > h_max:
        w = int(w * h_max / hh)
        hh = h_max
    im, _ = shot_img(96, 196, w, shot, cr, rise(1))
    o.append(im)
    LG = [x["l"] for x in RES["steps"][shot]["log"]]
    ln = next(l for l in LG if logneedle in l)
    tr_, trh, _ = term(96, 196 + hh + 30, 1060, trunc([("err", ln.strip()), ("out", short(next(l for l in LG if "GET /orders 500" in l)))], 1060, 20), 20, "npm run dev", rise(2))
    o.append(tr_)
    ec = ed(code_path, left=1200, top=196, w=624, fs=20, lines=code_lines, a=a, path="고칠 곳 · " + (code_path if len(code_path) < 22 else code_path.split("/")[-1]))
    o.append(ec.html())
    if mark_i is not None:
        o.append(ec.boxw(3, mark_i, mark_w, ERRC))
    else:  # the missing line: mark where it should stand
        o.append(ec.tint(3, 0, 1, ERRC, 0.30))
    fh = 48 + 38 + 12 + math.ceil(tw(fix, 25) * 0.92 / 560 + 0.3) * 39 + 16   # about how tall the wrapped fix text is
    o.append(card(1200, 196 + ec.h + 30, 624, fh, p(f"font-size:26px;font-weight:900;color:{BRW}", "이렇게 고쳐요")
                  + p(f"margin-top:12px;font-size:25px;line-height:1.55;color:{INK};word-break:keep-all", fix), 4, BRW))
    W(sid, o, notes + OVL + TERM + " 오른쪽 코드는 오류가 난 파일이에요.")


LYV = V("no-provider", "app/layout.tsx")
la2 = next(i for i, l in enumerate(LYV) if "<CartStoreProvider>" in l)
trap("trap1", "Provider로 감싸지 않으면: No QueryClient set", "no-provider", "app/layout.tsx",
     [l[4:] for l in LYV[la2 - 1:la2 + 4]], la2 - 1, 1, "<CartStoreProvider>",
     "layout.tsx에서 CartStoreProvider 자리를 Providers로 바꿔요. useQuery는 위쪽 어딘가에 QueryClientProvider가 있어야 해요.",
     "useQuery는 캐시 보관함을 위쪽의 QueryClientProvider에서 찾아요. 109 그대로 layout.tsx가 CartStoreProvider만 쓰고 Providers로 감싸지 않으면, 보관함을 찾지 못해 No QueryClient set 오류가 나요. Next.js 개발 서버가 브라우저에 오류 창을 띄우고, 어느 줄의 useQuery인지도 보여 줘요. 같은 메시지가 npm run dev 터미널에도 찍혀요. layout.tsx에서 CartStoreProvider 자리를 Providers로 바꾸면 돼요.",
     "No QueryClient set")

NUV = V("no-use-client", "components/OrderBoard.tsx")
trap("trap2", "'use client'를 빼면: useQuery는 브라우저에서만 돌아요", "no-use-client", "components/OrderBoard.tsx",
     NUV[0:6], 0, None, None,
     "1번 줄이 import로 시작해요. 그 위에 \"use client\";를 다시 적어요. useQuery는 hook이라 브라우저 컴포넌트에서만 불러요.",
     "OrderBoard.tsx 맨 위의 use client를 빼면 이 파일은 서버 컴포넌트가 돼요. 그런데 useQuery는 브라우저에서 도는 hook이라 서버에서는 부를 수 없어요. 그래서 Attempted to call useQuery() from the server 오류가 나요. 메시지가 길지만 앞부분만 보면 돼요. 서버에서 useQuery를 불렀는데 useQuery는 클라이언트 쪽이라는 뜻이에요. 맨 위에 use client를 다시 넣으면 돼요. 오른쪽 코드는 1번 줄부터인데 use client 줄이 없어서 import가 맨 위에 있어요.",
     "Attempted to call useQuery()")

SFV = V("server-fetch", "app/orders/page.tsx")
sfi = next(i for i, l in enumerate(SFV) if "await fetchOrders" in l)
trap("trap3", "서버 컴포넌트에서 fetchOrders를 부르면: Failed to parse URL", "server-fetch", "app/orders/page.tsx",
     SFV[sfi - 1:sfi + 2], sfi - 1, 1, "fetchOrders()",
     "주문을 따라 받을 화면이면 브라우저 컴포넌트의 useQuery에서 불러요. 서버에서 한 번 받을 거라면 주소 없이 서버 함수를 바로 불러요.",
     "fetchOrders는 fetch(\"/api/orders\")처럼 앞부분 없는 주소를 써요. 브라우저에서는 지금 보고 있는 주소를 기준으로 localhost:3000/api/orders로 채워 주지만, Next 서버에는 지금 주소라는 게 없어요. 그래서 async 서버 컴포넌트에서 await fetchOrders()를 부르면 Failed to parse URL from /api/orders 오류가 나요. 주문을 계속 따라 받을 화면이면 브라우저 컴포넌트의 useQuery에서 부르고, 서버에서 한 번 받을 거라면 99처럼 주소 없이 서버 쪽 함수를 바로 불러요.",
     "Failed to parse URL")

# tsc traps
o = [sec("trap4")] + head(P7, "queryKey를 글자로 쓰거나, isPending 확인 없이 data를 쓰면")
SK = V("string-key", "components/OrderBoard.tsx")
sk_i = next(i for i, l in enumerate(SK) if "queryKey" in l)
es = Ed(96, 196, 860, SK[sk_i - 1:sk_i + 3], fname="OrderBoard.tsx", fs=22, start=sk_i, path="next-cafe › components › OrderBoard.tsx", squig={1: '"orders"'})
o.append(es.html())
ts1 = RES["tsc_string-key"]["out"].split("\n")
o.append(hover(96, 196 + es.h + 16, 860, ts1[0].split(": error ")[1].split(": ", 1)[1] + "\n" + ts1[2].strip(), "ts(2769)", 1))
o.append(tag(96, 640, "고치기: queryKey: [\"orders\"]  (배열로)", BRW, 2, 24, lead=False, mono=True))
NP = V("no-pending", "components/OrderBoard.tsx")
np_a = next(i for i, l in enumerate(NP) if "useQuery({" in l)
np_lines = NP[np_a:np_a + 13]
en = Ed(1010, 196, 814, np_lines, fname="OrderBoard.tsx", fs=19, start=np_a + 1, path="next-cafe › components › OrderBoard.tsx", min_fs=15, clip=True,
        squig={i: "data" for i, l in enumerate(np_lines) if re.search(r"\{data\.|\bdata\.(length|map)", l)}, attrs=rise(3))
o.append(en.html())
ts2 = RES["tsc_no-pending"]["out"].split("\n")[0]
o.append(hover(1010, 196 + en.h + 16, 814, ts2.split(": error ")[1].split(": ", 1)[1], "ts(18048)", 4))
o.append(tag(1010, 196 + en.h + 160, "고치기: if (isPending), if (isError)를 먼저 (13쪽)", BRW, 5, 24, lead=False))
tsrows = [("cmd", "npx tsc --noEmit")] + [("err", l) for l in [ts1[0], ts2]]
tt, tth, _ = term(96, 980 - 30 - int(52 + 16 + 3 * 27 + 18), 1728, trunc(tsrows, 1728, 18), 18, "~/next-cafe", rise(6))
o.append(tt)
W("trap4", o, "두 가지 타입 오류예요. 왼쪽은 queryKey를 \"orders\"처럼 글자로 적은 경우예요. queryKey는 배열이어야 해서 TS2769 No overload matches this call이 나고, 아래에 Type 'string' is not assignable to type 'readonly unknown[]'가 붙어요. 대괄호로 감싸면 돼요. 오른쪽은 isPending과 isError 확인을 빼고 바로 data를 쓴 경우예요. 받기 전과 실패했을 때는 data가 없으니 TS18048 data is possibly undefined가 나요. 두 if를 먼저 적어 두면 그 아래에서는 data가 있다고 TypeScript가 알아요. 아래 터미널은 npx tsc --noEmit으로 같은 오류를 본 줄이에요. dev 화면은 타입 오류가 있어도 열릴 수 있어요. npm run build에는 Running TypeScript 단계가 있어서 이런 오류를 거기서 걸러요." + TSC + " 두 경우는 따로 바꿔서 npx tsc --noEmit을 한 번씩 돌렸고, 터미널에는 두 실행의 첫 오류 줄을 하나씩 모아 옮겼어요. 글자 queryKey 쪽 실행에서는 그 뒤에 TS18046과 TS7006 줄도 이어서 나왔어요." + PRET)

# =====================================================================================================================
# Part 8: real situation
# =====================================================================================================================
o = [sec("tablet")] + head(P8, "카운터 태블릿에 /orders를 띄워 두면 주문이 알아서 쌓여요")
TC = (0, 0, 1536, 900)
t1, t1h = shot_img(96, 236, 800, "tablet_before", TC)
o.append(head_label(96, 190, timeof("tablet_before"), SUB, None, 26))
o.append(t1)
t2, t2h = shot_img(1024, 236, 800, "tablet", TC, rise(2))
o.append(head_label(1024, 190, f"{timeof('tablet')} · 다음 5초 차례", BRW, 2, 26))
o.append(t2)
o.append(arrow(910, 236 + t1h / 2, 1010, 236 + t1h / 2, REF, 2, 5, 18))
tq3 = [("dim", "(다른 손님 셋이 주문하고, 바리스타가 2번을 완료로)"), ("cmd", 'curl -s -X PATCH localhost:3000/api/orders/2 … \'{"status":"완료"}\''),
       ("cmd", "curl -s -X POST localhost:3000/api/orders … '{\"customer\":\"구름\",…}'  (별, 나무도 같이)")]
tt3, tt3h, _ = term(96, 236 + t1h + 60, 1728, tq3, 22, "다른 터미널", rise(1))
o.append(tt3)
o.append(caption(236 + t1h + 60 + tt3h + 30, "npm run build, npm start로 띄운 화면이에요. 바리스타는 아무것도 누르지 않아요", 3, SUB, 26))
W("tablet", o, "실제 가게에서는 카운터 태블릿에 주문 현황을 띄워 두고 바리스타가 봐요. 이번에는 npm run build와 npm start로 띄운 손님용 앱이에요. 다른 터미널에서 구름, 별, 나무 님 주문 세 개를 넣고 2번 주문을 완료로 바꿨어요. 바리스타는 화면을 건드리지 않았는데 다음 5초 차례에 새 주문 세 줄과 2번의 완료가 함께 나타나요. 화면을 계속 열어 둘 거라면 화면 보호기나 절전으로 탭이 뒤로 가지 않게 해 두는 게 좋아요. 4파트에서 본 것처럼 뒤에 있는 탭은 받기를 멈춰요." + SHOT + TERM + " 터미널의 긴 명령은 …로 줄였어요. 태블릿 화면은 1024×640 크기 창으로 찍었어요.")

# interval
o = [sec("pick")] + head(P8, "몇 초마다 받을지는, 늦어도 되는 시간과 서버 부담 사이에서 골라요")
IT = [("", "한 화면이 1시간에 보내는 요청", "주문이 화면에 늦게 뜨는 시간", ""),
      ("1000 (1초)", "3,600번", "길어야 1초", "너무 잦아요"),
      ("5000 (5초)", "720번", "길어야 5초", "카운터 화면 (오늘)"),
      ("30000 (30초)", "120번", "길어야 30초", "관리자 통계"),
      ("없음", "0번 (다른 기회에만)", "화면에 다시 올 때까지", "메뉴판")]
for k, (a_, b_, c_, d_) in enumerate(IT):
    hd = k == 0
    hl = k == 2
    o.append(f'<div{fade(k) if k else ""} style="position:absolute;left:96px;top:{200 + k * 112}px;width:1728px;height:112px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:rgba(162,59,114,.08);" if hl else ""}">'
             + p(f"width:380px;padding-left:16px;font-family:{MONO};font-size:28px;font-weight:700;color:{REF}", e(a_))
             + p(f"width:500px;font-size:{24 if hd else 28}px;font-weight:{700 if hd else 400};color:{SUB if hd else INK}", e(b_))
             + p(f"width:480px;font-size:{24 if hd else 28}px;font-weight:{700 if hd else 400};color:{SUB if hd else INK}", e(c_))
             + p(f"flex:1;font-size:26px;font-weight:700;color:{SUB}", e(d_)) + '</div>')
o.append(caption(800, "화면 10개를 열어 두면 요청도 10배예요. 19쪽의 dev 터미널 줄 수로 확인할 수 있어요", 5, INK, 28))
W("pick", o, "refetchInterval 값은 어떻게 고를까요. 한 화면이 1시간에 보내는 요청은 3600초를 간격으로 나눈 값이에요. 5초면 720번이고, 그동안 새 주문은 길어야 5초 늦게 떠요. 1초로 줄이면 더 빨리 뜨지만 요청이 다섯 배가 돼요. 화면을 열어 둔 태블릿이 10대면 요청도 10배예요. 카운터 화면은 5초면 충분하고, 관리자 통계처럼 조금 늦어도 되는 화면은 30초, 메뉴판처럼 잘 안 바뀌는 화면은 넣지 않아요. 바로바로 알려야 하는 화면은 서버가 먼저 보내 주는 방법도 있는데 이 과정에서는 다루지 않아요. 표의 숫자는 간격에서 계산한 값이에요.")

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("No QueryClient set", "Providers로 감싸지 않았어요", "layout을 Providers로"),
      ("Attempted to call useQuery() from the server", "'use client'가 없어요", "맨 위에 \"use client\";"),
      ("Failed to parse URL from /api/orders", "서버 컴포넌트에서 fetchOrders", "useQuery에서 불러요"),
      ("TS2769 · 'string' is not assignable", "queryKey를 글자로 썼어요", "[\"orders\"]처럼 배열로"),
      ("TS18048 · 'data' is possibly 'undefined'", "isPending 확인이 없어요", "두 if를 먼저"),
      ("\"불러오지 못했어요\"가 늦게 떠요", "세 번 더 해 본 뒤에 실패", "기다리는 게 맞아요"),
      ("주문을 넣었는데 화면이 그대로", "refetchInterval이 없어요", "refetchInterval: 5000")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;font-family:{MONO};font-size:22px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:500px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "TanStack Query를 쓰다 막히면 이 표를 봐요. 왼쪽 메시지나 장면을 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 다섯은 7파트에서 본 오류이고, 아래 둘은 4파트에서 본 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("앱 전체가 같은 캐시를 쓰게 해요", "useState(() => new QueryClient())", "Providers로 layout을 감싸요", CACHE),
       ("서버 데이터를 받아 그려요", "useQuery({ queryKey, queryFn })", "isPending, isError, data", QRY),
       ("실패를 알려요", "if (!res.ok) throw", "세 번 더 해 본 뒤 isError", ERRC),
       ("열어 둔 화면을 따라오게 해요", "refetchInterval: 5000", "dev 터미널에 5초마다 한 줄", REF),
       ("필요 없이 다시 받지 않게 해요", "staleTime: 60 * 1000", "신선한 동안은 캐시만", CACHE),
       ("캐시를 들여다봐요", "<ReactQueryDevtools />", "build에서는 빠져요", QRY)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:600px;font-size:29px;color:{INK}", e(when))
                 + p(f"width:640px;font-family:{MONO};font-size:24px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-size:24px;color:{SUB}", e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. QueryClient는 useState로 처음 한 번만 만들고 Providers로 앱을 감싸요. 서버 데이터는 useQuery에 칸 이름과 받는 함수를 주고 받아요. 받는 함수는 res.ok가 아니면 throw해요. 열어 둔 화면은 refetchInterval로 따라오게 하고, staleTime으로 필요 없이 다시 받지 않게 해요. 캐시는 Devtools로 들여다봐요. 다음 강의에서는 주문을 넣고 완료로 바꾸는 쓰기와, 쓴 뒤에 캐시를 낡은 것으로 표시하는 법을 배워요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "TanStack Query로 읽을 때 쓰는 줄")
CA = [("설치", "npm install @tanstack/react-query\n            @tanstack/react-query-devtools"),
      ("보관함", "const [queryClient] = useState(\n  () => new QueryClient({ … staleTime: 60 * 1000 … }))\n<QueryClientProvider client={queryClient}>"),
      ("받기", "useQuery({\n  queryKey: [\"orders\"],\n  queryFn: fetchOrders,\n  refetchInterval: 5000 })")]
CB = [("그리기", "if (isPending) …\nif (isError) …\ndata.map(…)"),
      ("하지 않기", "queryKey: \"orders\"\n서버 컴포넌트에서 useQuery\n함수 안에 new QueryClient()")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 50 + 34 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:20px;line-height:34px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "준비와 받기", QRY, CA, 1020)
o += sheet(1170, "그리기와 함정", ERRC, CB, 654)
W("cheatsheet", o, "TanStack Query로 서버 데이터를 읽을 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 설치, 캐시 보관함, useQuery 호출이에요. 오른쪽은 세 갈래로 그리는 순서와 하지 말아야 할 세 가지예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "effect"), ("Play", QRY, "가장 작은 예제", "install", "screen"), ("Search", QRY, "하나씩 보기", "client", "firsthtml"),
         ("Cloud", CACHE, "캐시와 다시 받기", "fresh", "retry"), ("Activity", QRY, "Devtools", "devtools", "nodevtools"), ("PaperPlane", SLATE, "비교하기", "cmpcode", "cmpstate"),
         ("Warning", RED, "오류와 함정", "trap1", "trap4"), ("Star", BRW, "실제 상황", "tablet", "pick")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for k, (ic, c, h, a_, b_) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "owner", "effect", "install", "providers", "usequery", "screen", "client", "querykey", "queryfn", "branches", "updated", "firsthtml",
        "fresh", "staletime", "interval", "devlog", "onekey", "retry", "devtools", "nodevtools", "cmpcode", "cmpserver", "cmpstate", "trap1", "trap2", "trap3", "trap4",
        "tablet", "pick", "trouble", "recap", "cheatsheet"]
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 F5를 눌러야 새 주문이 보이는 장면과, 서버 데이터를 직접 챙기면 생기는 일이에요. 2파트는 설치하고 useQuery로 주문 현황을 만들어요. 3파트는 QueryClient, queryKey, queryFn, 세 갈래, 받은 시각, 처음 HTML을 하나씩 봐요. 4파트는 신선함과 낡음, staleTime, refetchInterval, 같은 칸의 요청 하나, 다시 시도예요. 5파트는 Devtools, 6파트는 useEffect, 서버 컴포넌트, Zustand와 비교, 7파트는 자주 나는 오류 넷, 8파트는 카운터 태블릿과 간격 고르기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-15T14:00:00Z"}, "lists": "js", "title": "Next.js 17: TanStack Query 1, 읽기와 캐시", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
