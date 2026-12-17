# Slides of deck 99, part 4 to the end. Run through gen.py after slides.py.

# =====================================================================================================================
# Part 4: compare with 92 and 93
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "React 14강의 MenuList가 하던 일을 Next가 나눠 맡아요")
eo = ed("old", "components/MenuList.tsx", a=7, b=31, left=96, top=196, w=1000, fs=17)
o.append(eo.html())
GRP = [(eo.find("useState<Menu"), 3, LOADC, "state 셋"), (eo.find("useEffect(() =>"), 1, GRAY, "useEffect"), (eo.find("await fetch"), 5, FETC, "fetch와 res.ok"),
       (eo.find("} catch"), 3, ERRC, "catch → error"), (eo.find("} finally"), 3, LOADC, "finally → loading 끄기")]
for k, (i, n, c, t) in enumerate(GRP):
    o.append(eo.tint(1 + (k > 1) + (k > 2), i, n, c, 0.28))
RX = 1180
items = [("app/menu/loading.tsx", "기다리는 동안 화면", LOADC, 1), ("app/menu/page.tsx", "await fetch, res.ok, throw", FETC, 2), ("app/menu/error.tsx", "실패했을 때 화면 + 다시 시도", ERRC, 3)]
for k, (f, t, c, od) in enumerate(items):
    y = 230 + k * 210
    o.append(nbox(RX, y, 644, 150, f, c, t, od, fs=28))
o.append(arrow(eo.left + eo.w + 10, eo.cy(eo.find("useState<Menu")) , RX - 10, 305, LOADC, 1, 4, 16))
o.append(arrow(eo.left + eo.w + 10, eo.cy(eo.find("await fetch") + 2), RX - 10, 515, FETC, 2, 4, 16))
o.append(arrow(eo.left + eo.w + 10, eo.cy(eo.find("} catch") + 1), RX - 10, 725, ERRC, 3, 4, 16))
o.append(caption(930, f"React 14강: MenuList 한 파일 {len(L('old', 'components/MenuList.tsx'))}줄 · 6강: page.tsx의 fetch 부분 몇 줄 + 파일 이름 약속", 4, INK, 28))
W("cmp1", o, "React 14강에서 직접 만든 MenuList와 비교해요. 왼쪽 코드는 MenuList의 state와 useEffect가 있는 곳이에요. loading과 error state, useEffect, fetch와 res.ok, catch에서 오류 담기, finally에서 loading 끄기가 한 파일에 다 있어요. Next에서는 같은 일을 셋으로 나눠 맡아요. 기다리는 화면은 loading.tsx, 받아 오기는 page.tsx의 await fetch, 실패 화면은 error.tsx예요. 파일 이름만 약속대로 두면 Next가 알아서 이어 줘요. 4강에서 왜 파일 이름이 정해져 있는지 본 것과 같은 이야기예요." + PRET)

o = [sec("cmp2")] + head(P4, "React 13강, 14강과 Next.js 6강을 한 표로 비교해요")
TB = [("", "React 13강, 14강 (Vite + React)", "6강 (Next.js)"),
      ("fetch 하는 곳", "브라우저 (useEffect 안)", "Next 서버 (page.tsx)"),
      ("파이썬 서버에 닿는 길", "Vite proxy가 /api를 넘겨요", "서버끼리 물어서 proxy가 필요 없어요"),
      ("주소", '"/api/menus.json"', '"http://localhost:8000/api/menus.json"'),
      ("기다리는 화면", "loading state + finally", "loading.tsx"),
      ("실패 화면", "error state + catch", "error.tsx (retry)"),
      ("처음 받은 HTML", "메뉴가 없어요", "메뉴가 들어 있어요"),
      ("console.log", "브라우저 Console", "npm run dev 터미널")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TB):
    hd = k == 0
    rows_.append(f'<div style="height:{70 if hd else 86}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:#EFEDE7;" if hd else ""}">'
                 + p(f"width:400px;padding-left:20px;font-size:28px;font-weight:700;color:{INK}", e(a_))
                 + p(f"width:620px;font-size:{26 if hd else 26}px;font-weight:{900 if hd else 400};color:{GRAY if hd else SUB};font-family:{MONO if b_.startswith(chr(34)) else SANS}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:{900 if hd else 700};color:{NXS};font-family:{MONO if c_.startswith(chr(34)) else SANS};white-space:nowrap", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("cmp2", o, "React 13강, 14강과 오늘을 한 표로 정리했어요. fetch를 하는 곳이 브라우저에서 Next 서버로 옮겨 간 것이 가장 큰 차이예요. 그래서 proxy가 필요 없고, 대신 주소를 http부터 끝까지 적어요. 기다리는 화면과 실패 화면은 state 대신 loading.tsx와 error.tsx가 맡아요. 처음 받은 HTML에 메뉴가 들어 있고, page 안의 console.log는 터미널에 찍혀요. 버튼처럼 브라우저에서 눌러야 하는 곳은 5강처럼 'use client' 컴포넌트로 나눠요.")

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
o = [sec("er1")] + head(P5, "React 13강처럼 주소를 짧게 쓰면 Failed to parse URL이 나요")
er = ed("e_rel", a=4, b=7, left=96, top=196, w=900, fs=24)
o.append(er.html())
o.append(er.boxw(1, 1, '"/api/menus.json"', ERRC))
rh, rhh, rsc = ovl(1060, 196, 764, "e_rel")
o.append(rh.replace("<img", "<img" + rise(2), 1))
o.append(underline(2, 1060 + 50 * rsc, 1060 + 620 * rsc, 196 + (MSG_Y - 193 + 18) * rsc, ERRC, 5))
o.append(card(96, 196 + er.h + 50, 900, 260, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK}", "브라우저는 지금 연 페이지 주소에 붙여 읽지만,<br>서버의 fetch에는 붙일 주소가 없어요")
         + p(f"margin-top:14px;font-size:26px;line-height:1.5;color:{SUB}", "고치기: http://localhost:8000부터 끝까지 적어요"), 3, ERRC))
eok = ed("min", a=5, b=6, left=96, top=196 + er.h + 340, w=900, fs=20)
o.append(eok.html().replace("<div style=\"position:absolute", "<div" + rise(4) + " style=\"position:absolute", 1))
W("er1", o, "React 13강의 MenuList에서는 fetch에 /api/menus.json처럼 짧은 주소를 썼어요. 브라우저가 지금 열려 있는 페이지 주소에 붙여서 읽어 주고, Vite proxy가 넘겨 줬기 때문이에요. 같은 주소를 page.tsx에 쓰면 Failed to parse URL from /api/menus.json 오류가 나요. 서버에서 도는 fetch에는 붙일 페이지 주소가 없어서, 짧은 주소를 주소로 읽지 못해요. http://localhost:8000부터 끝까지 적으면 고쳐져요. 이 화면은 error.tsx를 치운 상태에서 찍어서 개발 서버의 오류 창이 그대로 보여요." + PRET + OVL)

o = [sec("er2")] + head(P5, "res.json() 앞의 await를 빠뜨리면 menus.map is not a function")
msg = re.match(r".*error TS\d+: (.*)", ST["e_noawait"]["tsc"].strip()).group(1)
eno = ed("e_noawait", a=4, b=7, left=96, top=196, w=1000, fs=24, squig={2: "menus"})
o.append(eno.html())
x_, y_, w_, h_ = eno.word(2, "menus")
o.append(hover(x_ - 20, y_ + h_ + 14, 880, msg, "ts(2740)", 1))
nh2, nhh2, nsc2 = ovl(1160, 196, 664, "e_noawait")
o.append(nh2.replace("<img", "<img" + rise(2), 1))
o.append(underline(2, 1160 + 50 * nsc2, 1160 + 440 * nsc2, 196 + (MSG_Y - 193 + 18) * nsc2, ERRC, 5))
o.append(card(96, 640, 1000, 230, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK}", "await가 없으면 menus에는 배열이 아니라 '나중에 올 값'(Promise)이 담겨요")
         + p(f"margin-top:14px;font-size:26px;line-height:1.5;color:{SUB}", "고치기: const menus: Menu[] = await res.json(); (자바스크립트 12강, React 13강과 같아요)"), 3, ERRC))
W("er2", o, "res.json() 앞의 await를 빠뜨리면 VS Code가 menus에 빨간 밑줄을 그어요. Promise는 Menu 배열이 아니라는 메시지예요. 무시하고 실행하면 menus.map is not a function 오류가 나요. 자바스크립트 12강과 React 13강에서 본 것처럼 res.json()도 기다려야 하는 일이라서, await가 없으면 menus에 배열 대신 나중에 올 값인 Promise가 담겨요. menus 앞에 Menu[] 타입을 적어 두면 실행하기 전에 VS Code가 먼저 알려 줘요." + PRET + TSC + OVL)

o = [sec("er3")] + head(P5, "async page에 'use client'를 붙이면 끝없이 요청해요")
ea = ed("e_async_client", a=0, b=9, left=96, top=196, w=1000, fs=22)
o.append(ea.html())
o.append(ea.boxw(1, 0, '"use client"', ERRC))
ah, ahh, asc = ovl(1160, 196, 664, "e_async_client-overlay")
o.append(ah.replace("<img", "<img" + rise(2), 1))
NREQ = len([r for r in SH["e_async_client"]["requests"] if ":8000" in r])
o.append(p(f"position:absolute;left:1160px;top:{196 + ahh + 50}px;font-size:28px;font-weight:700;color:{ERRC}", "몇 초 만에 8000번으로 보낸 요청", rise(3)))
o.append(p(f"position:absolute;left:1160px;top:{196 + ahh + 100}px;font-size:80px;font-weight:900;color:{ERRC}", f"{NREQ:,}번", rise(3) + COUNT(3, 1400)))
o.append(card(96, 196 + ea.h + 50, 1000, 230, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK}", "async 컴포넌트는 서버 컴포넌트만 돼요.<br>클라이언트에서는 그릴 때마다 fetch를 다시 불러요")
         + p(f"margin-top:14px;font-size:26px;line-height:1.5;color:{SUB}", "고치기: page에서 'use client'를 지우고, 버튼만 나눠요(5강)"), 4, ERRC))
W("er3", o, "버튼을 넣으려다 page.tsx 맨 위에 'use client'를 붙이면 오류 창에 async Client Component라는 메시지가 떠요. async 컴포넌트는 지금은 서버 컴포넌트만 될 수 있어요. 이 상태로 두면 브라우저가 그릴 때마다 fetch를 다시 부르고, CORS에 막혀 또 그리기를 되풀이해요. 몇 초 만에 8000번으로 3천 번 넘게 요청했어요. page에서는 'use client'를 지우고, 5강처럼 누르는 버튼만 QtyButton 같은 클라이언트 컴포넌트로 나눠요. 요청 수는 demo가 찍는 몇 초 동안 Chromium이 보낸 요청을 센 값이에요." + PRET + OVL)

# =====================================================================================================================
# Part 6: real cases
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "getMenus를 진짜 fetch로 바꾸면 목록과 상세가 같이 써요")
eg2 = ed("real", "data/menus.ts", a=7, b=15, left=96, top=196, w=900, fs=22)
o.append(eg2.html())
o.append(eg2.lsp(1, 0, 8, bar=FETC))
o.append(lspot_off(2))
ed3 = ed("real", "app/menu/[id]/page.tsx", a=9, b=16, left=96, top=196 + eg2.h + 30, w=900, fs=20)
o.append(ed3.html().replace("<div style=\"position:absolute", "<div" + rise(2) + " style=\"position:absolute", 1))
o.append(ed3.tint(2, ed3.find("getMenus()"), 1, FETC, 0.25))
o.append(ed3.tint(3, ed3.find("notFound"), 1, ERRC, 0.25))
b3 = Browser(1060, 196, 640, "real_3", url=":3000/menu/3", h_css=190)
b9 = Browser(1060, 196 + b3.h + 72, 640, "real_9", url=":3000/menu/9", h_css=190)
o.append(b3.html().replace("<div style=\"position:absolute", "<div" + rise(2) + " style=\"position:absolute", 1))
o.append(b9.html().replace("<div style=\"position:absolute", "<div" + rise(3) + " style=\"position:absolute", 1))
o.append(tag(1060, 196 + b3.h + 30, "3번은 모카", BRW, 2, 24, lead=False))
o.append(tag(1060, b9.top + b9.h + 30, "9번은 없어서 not-found.tsx", ERRC, 3, 24, lead=False))
o.append(card(96, 874, 1728, 126, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK}", "4강의 연습용 getMenus 자리에 진짜 fetch를 넣었어요")
         + p(f"margin-top:6px;font-size:24px;line-height:1.5;color:{SUB}", "/menu와 /menu/[id]가 같은 함수를 불러요. 주소가 바뀌어도 한 곳만 고쳐요"), 4, FETC))
W("rt1", o, "page.tsx에 적은 fetch를 4강의 data/menus.ts에 있던 getMenus 자리로 옮겨요. 이제 getMenus는 2초 기다리는 연습용 함수가 아니라 파이썬 서버에 묻는 진짜 함수예요. 메뉴 목록 page는 5강 모양 그대로 await getMenus()만 불러서 고칠 곳이 없어요. 3강, 4강에서 만든 상세 page는 menus 배열을 바로 불러오던 줄을 const menus = await getMenus()로 바꿔요. 나머지는 그대로라서 params에서 번호를 꺼내 find로 메뉴를 찾고, 없으면 notFound()를 불러요. /menu/3은 모카, /menu/9는 메뉴가 없어서 4강의 not-found.tsx가 떠요. 서버 주소가 바뀌어도 getMenus 한 곳만 고치면 돼요." + PRET + SHOT)

o = [sec("rt2")] + head(P6, "서버가 받아 온 메뉴를 검색칸 컴포넌트에 props로 넘겨요")
ep = ed("search", a=3, b=11, left=96, top=196, w=860, fs=20)
o.append(ep.html())
o.append(ep.under(1, ep.find("getMenus()"), "await getMenus()", FETC))
o.append(ep.boxw(2, ep.find("MenuSearch menus"), "menus={list}", NXS))
es2 = ed("search", "components/MenuSearch.tsx", a=9, b=12, left=96, top=196 + ep.h + 30, w=860, fs=18)
o.append(es2.html().replace("<div style=\"position:absolute", "<div" + rise(3) + " style=\"position:absolute", 1))
o.append(es2.tint(3, 0, 1, BRW, 0.28))
o.append(es2.tint(4, es2.find("const shown"), 1, BRW, 0.28))
bsr = Browser(1040, 196, 560, "search", h_css=330)
o.append(bsr.html().replace("<div style=\"position:absolute", "<div" + rise(4) + " style=\"position:absolute", 1))
o.append(outline(4, *bsr.rect(dom("search")["input"][0]["rect"], 4), BRW))
o.append(tag(1040, 196 + bsr.h + 40, "'라'를 치면 라떼만 남아요 (React 11강의 filter)", BRW, 4, 26, lead=False))
o.append(card(1040, 680, 784, 200, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK}", "받기는 page(서버), 거르기는 MenuSearch(브라우저)")
         + p(f"margin-top:10px;font-size:25px;line-height:1.5;color:{SUB}", "5강에서 만든 MenuSearch를 한 줄도 안 고쳤어요. 들어오는 메뉴만 진짜가 됐어요"), 5, NXS))
W("rt2", o, "5강에서 만든 검색칸 MenuSearch를 다시 붙여 봐요. 칠 때마다 바뀌는 검색어는 브라우저에서 다뤄야 하니 'use client' 컴포넌트예요. 그렇다고 fetch까지 브라우저로 옮기지 않아요. page는 서버에서 getMenus로 메뉴를 받아 MenuSearch에 props로 넘기고, MenuSearch는 받은 menus를 React 11강에서 배운 filter와 includes로 걸러요. 5강과 코드는 같고, getMenus가 진짜 fetch가 돼서 파이썬 서버의 메뉴가 들어와요. 라를 치면 라떼만 남아요. 받아 오기는 서버, 치고 거르기는 브라우저로 나누는 5강의 규칙 그대로예요. MenuSearch에는 useEffect가 없고 검색어 useState 하나만 있어요." + PRET + SHOT)

o = [sec("rt3")] + head(P6, "맛보기: route.ts를 만들면 Next가 JSON 주소도 내줘요")
er_ = ed("route", "app/api/menus/route.ts", left=96, top=196, w=900, fs=24)
o.append(er_.html())
o.append(er_.boxw(1, er_.find("GET"), "GET", NXS))
o.append(er_.lsp(2, er_.find("Response.json"), bar=FETC))
o.append(lspot_off(3))
ba_, bah = shot_img(96, 196 + er_.h + 40, 900, "route_api", (0, 0, 1120, 220), rise(2))
o.append(p(f"position:absolute;left:96px;top:{196 + er_.h + 40 + bah + 20}px;font-family:{MONO};font-size:22px;color:{SUB}", "localhost:3000/api/menus · 품절인 라떼는 빠졌어요", rise(2)))
o.append(ba_)
ek2 = ed("route", "components/KioskBoard.tsx", a=7, b=13, left=1060, top=196, w=764, fs=18)
o.append(ek2.html().replace("<div style=\"position:absolute", "<div" + rise(3) + " style=\"position:absolute", 1))
o.append(ek2.under(3, ek2.find('fetch("/api/menus")'), '"/api/menus"', BRW))
bk = Browser(1060, 196 + ek2.h + 30, 764, "route_kiosk", url="localhost:3000/kiosk", h_css=240)
o.append(bk.html().replace("<div style=\"position:absolute", "<div" + rise(4) + " style=\"position:absolute", 1))
o.append(tag(1060, 196 + ek2.h + 30 + bk.h + 36, "같은 3000번이라 proxy도 CORS도 없어요", BRW, 4, 24, lead=False))
o.append(why("page 말고 데이터만 줄 때 route.ts를 써요. 브라우저 코드는 같은 출처의 짧은 주소로 물어요", 5))
W("rt3", o, "끝으로 맛보기 하나예요. app/api/menus 폴더에 route.ts를 만들고 GET 함수를 내보내면, Next가 localhost:3000/api/menus 주소로 JSON을 내줘요. 이런 파일을 Route Handler라고 불러요. 이 GET은 getMenus로 파이썬 서버에서 메뉴를 받아 품절인 라떼를 빼고 Response.json으로 돌려줘요. 매장 키오스크 화면처럼 브라우저 쪽 코드가 데이터를 직접 받아야 할 때 fetch(\"/api/menus\")로 짧게 물으면 돼요. 페이지와 같은 3000번이라 proxy도 CORS도 없어요. route.ts는 page.tsx와 같은 폴더에 둘 수 없어서 app/api 아래에 만들어요. 서버 쪽 API를 제대로 만드는 일은 백엔드 수업에서 배워요." + PRET + SHOT)

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면 여기를 봐요")
TR = [("CORS policy … blocked", "브라우저에서 8000번에 fetch했어요", "fetch를 page(서버)로 옮겨요"),
      ("1 Issue · uncached data during prerendering", "기다리는 동안 보여 줄 화면이 없어요", "app/menu/loading.tsx를 둬요"),
      ("Failed to parse URL from /api/…", "서버 fetch에 짧은 주소", "http://localhost:8000부터 끝까지"),
      ("menus.map is not a function", "res.json() 앞의 await가 빠졌어요", "await res.json()"),
      ("is an async Client Component", "async page에 'use client'", "'use client'를 지우고 버튼만 나눠요"),
      ("fetch failed · ECONNREFUSED", "파이썬 서버가 꺼져 있어요", "서버를 켜고 다시 시도"),
      ("Unexpected token '<' … not valid JSON", "주소가 틀려 404 HTML이 왔어요", "res.ok 확인 뒤 throw, 주소 확인")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:720px;font-family:{MONO};font-size:23px;font-weight:700;color:{ERRC}", e(a_))
                 + p(f"width:520px;font-size:26px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽 메시지를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 둘은 1, 2파트에서, 가운데 셋은 5파트 오류에서, 아래 둘은 3파트에서 본 장면이에요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("서버 데이터로 화면을 그려요", "async page + await fetch", "const res = await fetch(url);", FETC),
       ("JSON을 꺼내요", "await res.json()", "const menus: Menu[] = await res.json();", FETC),
       ("기다리는 동안 안내해요", "loading.tsx (일부만이면 Suspense)", "app/menu/loading.tsx", LOADC),
       ("실패하면 안내하고 다시 시도해요", "error.tsx + retry", "if (!res.ok) { throw new Error(…); }", ERRC),
       ("여러 page가 같은 데이터를 써요", "getMenus 함수로 모으기", "const menus = await getMenus();", NXS),
       ("브라우저 코드가 데이터를 받아요", "route.ts (Route Handler)", 'fetch("/api/menus")', BRW)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:560px;font-size:30px;color:{INK}", e(when))
                 + p(f"width:520px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", light(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 서버 데이터로 화면을 그리려면 async page에서 await fetch를 써요. JSON은 await res.json()으로 꺼내요. 기다리는 동안은 loading.tsx가, 실패하면 error.tsx가 맡아요. 404나 500도 실패로 보내려면 res.ok를 확인하고 throw해요. 여러 page가 같은 데이터를 쓰면 getMenus 같은 함수로 모아요. 브라우저 코드가 직접 데이터를 받아야 하면 route.ts로 같은 출처의 주소를 만들어요. 데이터를 저장해 두는 'use cache'와 폼으로 서버에 보내는 방법은 다음에 배워요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "서버에서 데이터를 받을 때 쓰는 줄")
CA = [("page.tsx", 'export default async function MenuPage() {\n  const res = await fetch("http://localhost:8000/api/menus.json");\n  if (!res.ok) {\n    throw new Error(`메뉴 서버 응답 오류: ${res.status}`);\n  }\n  const menus: Menu[] = await res.json();\n  return <main>…</main>;\n}'),
      ("같은 폴더", "loading.tsx  기다리는 동안\nerror.tsx    실패했을 때 ('use client', retry)")]
CB = [("route.ts", 'export async function GET() {\n  const menus = await getMenus();\n  return Response.json(menus);\n}'),
      ("하지 않기", 'fetch("/api/menus.json")   ← 서버에서 짧은 주소\nconst menus = res.json();   ← await 빠짐\n"use client" + async page')]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 60 + 31 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:18px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", light(b_) if a_ not in ("하지 않기", "같은 폴더") else e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "page에서 받기", FETC, CA, 1000)
o += sheet(1150, "Route Handler와 함정", NXS, CB, 674)
W("cheatsheet", o, "서버에서 데이터를 받을 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 page.tsx에서 받는 모양과 같은 폴더에 두는 loading.tsx, error.tsx예요. 오른쪽 위는 route.ts의 GET이고, 아래는 하지 말아야 할 세 가지예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", FETC, "가장 작은 예제", "min1", "min4"), ("Search", NXS, "하나씩 보기", "p3log", "p3ok"),
         ("Clock", LOADC, "React 13강, 14강과 비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er3"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3log"}
SECTIONS["p4"] = {"description": "React 13강, 14강과 비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "min4", "p3log", "p3fresh", "p3susp", "p3off", "p3ok", "cmp1", "cmp2",
        "er1", "er2", "er3", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 React 14강 방식을 Next에 옮겼을 때 막히는 장면과 큰 그림이에요. 2파트는 page.tsx에서 fetch 두 줄로 메뉴를 받고 loading.tsx를 다시 붙여요. 3파트는 console.log, 새 값, Suspense, 서버가 꺼졌을 때, res.ok를 하나씩 봐요. 4파트는 React 13강, 14강과 비교하고, 5파트는 자주 나는 오류 셋이에요. 6파트는 getMenus 함께 쓰기, 검색칸, route.ts 맛보기예요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T05:00:00Z"}, "lists": "js", "title": "서버에서 데이터 가져오기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
