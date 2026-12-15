# Slides of deck 101, part 4 to the end. Run through gen.py after slides.py.

# =====================================================================================================================
# Part 4: compare with 94 (Vite)
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "94의 Vite 앱은 어느 주소든 같은 head를 보내요")
VH = [l.strip() for l in VITE.split("\n") if re.search(r"<meta charset|<link rel=\"icon\"|<title>|<div id=\"root\"|</head>|<body>", l)]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "94 my-cafe (Vite) · 어느 주소든"))
hv1, hvh1, hcy1 = headview(96, 250, 800, VH, "view-source:localhost:5173/menu/3", 24, {VH.index(next(l for l in VH if "<title>" in l)): (TTL, 1)})
o.append(hv1)
o.append(tag(96, 250 + hvh1 + 40, "index.html 하나라 /menu/3도 우리 카페, 설명과 카드 줄은 없어요", GRAY, 1, 24, lead=False))
NL = hd("final", "/menu/3", keep=lambda t: re.search(r"<title>|description|og:title|og:image\"", t))
o.append(p(f"position:absolute;left:960px;top:196px;font-size:30px;font-weight:900;color:{TTL}", "101 next-cafe (Next.js) · /menu/3", rise(2)))
hv2, hvh2, hcy2 = headview(960, 250, 864, NL, "view-source:localhost:3000/menu/3", 22, {0: (TTL, 3), 1: (DSC, 3), 2: (OGC, 3), 3: (OGC, 3), 4: (OGC, 3)}, rise(2))
o.append(hv2)
o.append(tag(960, 250 + hvh2 + 40, "주소마다 서버가 그 페이지의 head를 만들어 보내요", TTL, 3, 24, lead=False))
o.append(card(96, 780, 1728, 150, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK}", "94에서 본 빈 HTML 문제와 같은 이야기예요")
         + p(f"margin-top:8px;font-size:25px;color:{SUB}", "Vite는 JS가 돌아야 내용이 생겨요. JS를 돌리지 않는 메신저 로봇은 모든 링크에서 같은 카드를 봐요"), 4, LAY))
W("cmp1", o, "94에서 Vite로 만든 my-cafe와 비교해요. Vite 앱은 주소가 /menu/3이어도 서버가 같은 index.html 하나를 보내요. head에는 index.html에 적은 title 우리 카페뿐이고, 설명과 카드 줄은 없어요. 메뉴 이름은 JS가 돌아야 생기는데, 메신저 로봇은 JS를 돌리지 않으니 모든 링크에서 같은 카드를 봐요. 94에서 본 빈 HTML 문제와 같아요. Next.js는 주소마다 서버가 그 페이지의 head를 만들어 보내서 모카 주소에는 모카 제목과 가격이 든 설명, 카드 그림 줄이 들어가요. 왼쪽은 94의 실제 개발 서버 HTML에서 Vite가 넣은 개발용 script 줄을 빼고 옮겼어요." + SRC)

o = [sec("cmp2")] + head(P4, "모카 상세의 title은 받는 쪽에 따라 HTML의 다른 자리에 있어요")
BW = 1500
CH_ = ST["final"]["src"]["/menu/3"]["chrome"]["body"]
BT_ = ST["final"]["src"]["/menu/3"]["bot"]["body"]
MAXL = max(len(CH_), len(BT_))
for k, (who, body, c, od) in enumerate([("Chrome 브라우저", CH_, TTL, 1), ("메신저 로봇", BT_, OGC, 3)]):
    y = 300 + k * 270
    L_ = len(body)
    he, ti = body.find("</head>"), body.find("<title>")
    o.append(p(f"position:absolute;left:96px;top:{y - 70}px;font-size:30px;font-weight:900;color:{c}", who, fade(od)))
    o.append(p(f"position:absolute;left:{96 + 320}px;top:{y - 64}px;font-size:24px;color:{SUB}", f'HTML <span{COUNT(od) if k == 0 else ""}>{L_:,}</span>글자', fade(od)))
    o.append(f'<div{WIPE(od)} style="position:absolute;left:96px;top:{y}px;width:{BW * L_ / MAXL:.0f}px;height:60px;border-radius:10px;background:#E7E3DA"></div>')
    o.append(f'<div{WIPE(od)} style="position:absolute;left:96px;top:{y}px;width:{BW * he / MAXL:.0f}px;height:60px;border-radius:10px 0 0 10px;background:{LAY};opacity:.85"></div>')
    o.append(p(f"position:absolute;left:110px;top:{y + 12}px;font-size:24px;font-weight:700;color:#FFFFFF", "head", fade(od)))
    tx = 96 + BW * ti / MAXL
    o.append(f'<div{fade(od + 1)} style="position:absolute;left:{tx - 4:.0f}px;top:{y - 14}px;width:8px;height:88px;border-radius:4px;background:{c}"></div>')
    o.append(p(f"position:absolute;left:{tx - 200:.0f}px;top:{y + 86}px;width:400px;text-align:center;font-family:{MONO};font-size:22px;font-weight:700;color:{c}", f"&lt;title&gt; {ti:,}번째 글자", fade(od + 1)))
o.append(card(96, 830, 840, 130, p(f"font-size:25px;line-height:1.5;color:{INK}", "브라우저에는 화면부터 보내고 title은 뒤에 붙여요.<br>JS가 title을 head로 옮겨요"), 2, TTL))
o.append(card(984, 830, 840, 130, p(f"font-size:25px;line-height:1.5;color:{INK}", "JS를 안 돌리는 로봇에게는<br>기다렸다가 title을 head 안에 넣어 보내요"), 4, OGC))
W("cmp2", o, "generateMetadata는 메뉴를 받아야 끝나요. 그동안 화면을 붙잡아 두지 않으려고 Next 16은 받는 쪽에 따라 다르게 보내요. 같은 모카 주소를 두 가지 User-Agent로 받아서 title이 있는 자리를 셌어요. Chrome 브라우저에는 head를 먼저 보내고 title은 화면 내용 뒤쪽에 붙여요. 브라우저가 JS로 head에 옮겨서 탭 이름은 똑같이 보여요. 메신저 로봇처럼 JS를 돌리지 않는 쪽에는 메뉴를 받을 때까지 기다렸다가 title을 head 안에 넣어 보내요. Next가 User-Agent를 보고 정해요. 공식 문서는 이것을 streaming metadata라고 불러요. 그래서 소스 보기에서 title이 아래쪽에 보여도 오류가 아니에요. 글자 수는 개발 서버에서 실제로 받은 HTML을 센 값이에요. 로봇은 facebookexternalhit라는 이름으로 흉내 냈어요.")

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P5, "홈에 title: \"홈\"을 적었더니 탭에 가게 이름이 안 붙어요")
eh = ed("e_home", "app/page.tsx", a=0, b=6, left=96, top=196, w=900, fs=26)
o.append(eh.html())
o.append(eh.tint(1, eh.find("title"), 1, ERRC, 0.25))
for k, (st_, i_) in enumerate([("e_home", 0), ("e_home", 1)]):
    t_, th_ = onetab(1080, 240 + k * 190, 744, st_, i_, rise(2), f"erh{k}")
    o.append(p(f"position:absolute;left:1080px;top:{196 + k * 190}px;font-family:{MONO};font-size:22px;font-weight:700;color:{SUB}", ["app/page.tsx", "app/menu/page.tsx"][k], rise(2)))
    o.append(t_)
o.append(cursor(3, target="erh0"))
o.append(cursor_off(4))
FT = [("app/layout.tsx", "template이 있는 곳", LAY, 0), ("app/page.tsx", "같은 폴더 · template 안 붙어요", ERRC, 0), ("app/menu/page.tsx", "아래 폴더 · template 붙어요", PAG, 1)]
for k, (a_, b_, c, d) in enumerate(FT):
    y = 196 + eh.h + 50 + k * 64
    o.append(p(f"position:absolute;left:{96 + d * 40}px;top:{y}px;font-size:26px;color:{SUB}", f'<b style="font-family:{MONO};color:{c}">{e(a_)}</b>  {e(b_)}', rise(4)))
o.append(card(1080, 640, 744, 190, p(f"font-size:28px;font-weight:700;color:{PAG}", "고치기")
         + p(f"margin-top:10px;font-size:25px;line-height:1.55;color:{SUB}", "홈 page에서는 title을 빼요.<br>default인 우리 카페가 나와요"), 5, PAG))
W("er1", o, "홈 탭도 홈 | 우리 카페로 만들려고 app/page.tsx에 title 홈을 적었어요. 그런데 탭에는 홈만 나와요. 오류는 없어요. template은 layout이 있는 폴더의 아래 폴더 page에만 붙어요. app/page.tsx는 layout.tsx와 같은 app 폴더에 있어서 template이 안 붙어요. 메뉴 page는 아래 폴더라서 붙고요. 홈은 가게 이름만 보여도 되니 page에서 title을 빼면 default인 우리 카페가 나와요." + PRET + TABS)

o = [sec("er2")] + head(P5, "layout에 openGraph를 적었더니 모든 카드 제목이 우리 카페예요")
eo = ed("e_ogobj", "app/layout.tsx", a=15, b=28, left=96, top=196, w=860, fs=22)
o.append(eo.html())
o.append(eo.tint(1, eo.find("openGraph"), 4, ERRC, 0.22))
OL = hd("e_ogobj", "/menu/3", keep=lambda t: re.search(r"<title>|og:title|og:description", t))
hv, hvh, hcy = headview(1020, 196, 804, OL, "view-source:localhost:3000/menu/3", 21, {0: (TTL, 2), 1: (ERRC, 3)})
o.append(hv)
o.append(tag(1020, 196 + hvh + 36, "title은 모카인데 og:title은 우리 카페", ERRC, 3, 26, lead=False))
pc, pch = pcard(1020, 196 + hvh + 90, 520, "e_ogobj", "/menu/3", rise(3), fs=22)
o.append(pc)
o.append(card(96, 196 + eo.h + 40, 860, 960 - (196 + eo.h + 40), p(f"font-size:28px;font-weight:700;color:{PAG}", "고치기")
         + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB}", "openGraph 칸을 지워요. og:title과 og:description이<br>다시 title과 description을 따라가요(3파트)"), 4, PAG))
W("er2", o, "카드 제목을 정하려고 layout의 metadata에 openGraph 객체를 직접 적었어요. 그러자 모카 링크의 카드도 제목이 우리 카페예요. head를 보면 title은 모카 | 우리 카페인데 og:title은 우리 카페, og:description은 가게 설명이에요. openGraph 객체를 직접 적으면 og 줄은 title을 따라가지 않고 그 값을 써요. generateMetadata가 돌려준 title은 og:title까지 바꾸지 않아요. 3파트처럼 openGraph 칸을 지우면 og 줄이 페이지의 title과 description을 따라가요. 오류 화면이 없어서 소스 보기로만 찾을 수 있는 함정이에요." + PRET + SRC + CARD)

o = [sec("er3")] + head(P5, "'use client' 페이지에서는 metadata를 내보낼 수 없어요")
OVC = (140, 170, 2060, 1250)
oc, och, osc = ovl(96, 196, 1100, "e_client", OVC, "", "erc")
o.append(oc)
o.append(underline(1, 96 + (172 - 140) * osc, 96 + (1800 - 140) * osc, 196 + (410 - 170) * osc, ERRC, 5))
o.append(shake(2, "erc"))
o.append(card(1260, 196, 564, 330, p(f"font-size:28px;font-weight:700;color:{ERRC}", "까닭")
         + p(f"margin-top:12px;font-size:25px;line-height:1.55;color:{SUB}", "metadata는 페이지를 그리기 전에 서버에서 읽어야 해요. 브라우저로 가는 파일에서는 못 읽어요(98)"), 2, ERRC))
o.append(card(1260, 560, 564, 330, p(f"font-size:28px;font-weight:700;color:{PAG}", "고치기")
         + p(f"margin-top:12px;font-size:25px;line-height:1.55;color:{SUB}", "page.tsx에서 'use client'를 지워요. 눌리는 부분은 이미 'use client'인 KioskBoard에 있어요"), 3, PAG))
W("er3", o, "키오스크 page.tsx 맨 위에 'use client'를 붙인 채로 metadata를 내보내면 Build Error가 떠요. use client로 표시한 컴포넌트에서는 metadata를 내보낼 수 없다는 뜻이에요. metadata는 페이지를 그리기 전에 서버에서 먼저 읽어야 하는데, use client 파일은 브라우저로 가는 쪽이라서 그래요. 98에서 본 서버와 클라이언트의 경계예요. 고치는 법도 98과 같아요. page는 서버 컴포넌트로 두고 눌리는 부분만 따로 떼어 둬요. 키오스크는 99에서 이미 KioskBoard로 나눠 뒀으니 page의 'use client'만 지우면 돼요." + OVL)

o = [sec("er4")] + head(P5, "둘 다 내보내거나, 이름을 틀리게 적었을 때")
OVB = (140, 170, 2060, 1090)
ob, obh, obs = ovl(96, 196, 960, "e_both", OVB)
o.append(ob)
o.append(underline(1, 96 + (172 - 140) * obs, 96 + (1630 - 140) * obs, 196 + (370 - 170) * obs, ERRC, 5))
o.append(note(96, 196 + obh + 30, 960, "같은 page에 metadata와 generateMetadata를 같이 두면 막혀요. 하나만 남겨요. 상세 페이지는 generateMetadata 쪽이에요.", SUB, 25, fade(1)))
ey = ed("e_typo", "app/layout.tsx", a=16, b=25, left=1120, top=196, w=704, fs=21, squig={6: "discription"})
o.append(ey.html().replace("<div style=\"position:absolute", "<div" + rise(2) + " style=\"position:absolute", 1))
TM = re.match(r"(\S+)\((\d+),(\d+)\): error (TS\d+): (.*)", ST["e_typo"]["tsc"].strip())
o.append(hover(1140, ey.top + ey.h + 20, 664, TM.group(5).replace("'Metadata'. ", "'Metadata'.\n"), "ts(" + TM.group(4)[2:] + ")", 2, 19))
o.append(note(1120, 720, 704, "화면에는 오류가 안 떠요. head에서 description 줄만 조용히 빠져요.", ERRC, 24, fade(3)))
W("er4", o, "두 가지를 더 봐요. 왼쪽은 상세 page에 metadata 객체와 generateMetadata 함수를 함께 내보냈을 때예요. 둘 중 하나만 남기라는 Build Error가 떠요. 값이 정해져 있으면 metadata, 받아 와야 알면 generateMetadata 하나만 써요. 오른쪽은 description을 discription으로 틀리게 적었을 때예요. 화면에는 아무 오류가 없고 head에서 설명 줄만 빠져요. VS Code는 Metadata 타입 덕분에 빨간 밑줄을 긋고 description을 쓰려던 것이냐고 물어요. metadata에 Metadata 타입을 붙이는 까닭이에요." + OVL + TSC + PRET)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "메뉴 링크를 보내면 메뉴마다 다른 카드가 떠요")
for k, (u, who) in enumerate([("/menu/2", "단골에게 보낸 라떼 링크"), ("/about", "새 손님에게 보낸 가게 소개")]):
    x = 96 + k * 884
    pc, pch = pcard(60, 160, 724, "og", u, fs=24)
    o.append(chat(x, 200, 844, 760, "localhost:3000" + u, pc, rise(1 + k), who=who))
W("rt1", o, "실제로 써 봐요. 단골에게 라떼 링크를, 새 손님에게 가게 소개 링크를 보냈어요. 라떼 카드는 generateMetadata가 만든 라떼 | 우리 카페와 라떼 5000원이에요가 나와요. 가게 소개 카드는 about page의 metadata가 나와요. 메뉴가 열 개로 늘어도 generateMetadata 하나가 메뉴마다 카드를 만들어요. 그림은 app 폴더의 opengraph-image.png 하나를 모든 페이지가 같이 써요. 메뉴마다 그림을 바꾸는 방법도 있지만 이번 범위가 아니에요." + CARD)

o = [sec("rt2")] + head(P6, "매장 키오스크 화면은 검색 결과에 안 나오게 해요")
ek = ed("final", "app/kiosk/page.tsx", a=0, b=9, left=96, top=196, w=860, fs=25)
o.append(ek.html())
o.append(ek.lsp(1, ek.find("robots"), 3, bar=BOT))
o.append(lspot_off(2))
KL = hd("final", "/kiosk", keep=lambda t: re.search(r"<title>|robots", t))
hv, hvh, hcy = headview(1020, 196, 804, KL, "view-source:localhost:3000/kiosk", 23, {1: (BOT, 1)})
o.append(hv)
o.append(tag(1020, 196 + hvh + 36, "검색 결과에 넣지 마세요", BOT, 1, 26, lead=False))
CMP = [("robots.txt의 Disallow", "들어오지 마세요", "들어오지 않아서 noindex도 못 봐요. 다른 사이트가 링크하면 주소만 검색에 나올 수 있어요"),
       ("page의 robots: { index: false }", "읽어도 되지만 검색에 넣지 마세요", "로봇이 읽고 검색 결과에서 빼요")]
for k, (a_, b_, c_) in enumerate(CMP):
    y = 680 + k * 150
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {BOT if k else LINE};padding:18px 28px">'
             + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{BOT}", e(a_) + f'<span style="font-family:{SANS};color:{INK}">  {e(b_)}</span>')
             + p(f"margin-top:8px;font-size:23px;color:{SUB}", e(c_)) + '</div>')
W("rt2", o, "매장 키오스크 화면은 가게 안에서만 쓰니 검색 결과에 나올 필요가 없어요. kiosk page의 metadata에 robots index false를 적으면 head에 noindex 줄이 들어가요. 검색 로봇에게 읽어도 되지만 검색 결과에는 넣지 말라는 뜻이에요. robots.txt의 Disallow로 막으면 될 것 같지만, 그러면 로봇이 페이지를 읽지 않아서 noindex 줄도 못 봐요. 다른 사이트가 키오스크 주소를 링크하면 주소만 검색에 나올 수도 있어요. 그래서 검색에서 빼고 싶은 페이지는 noindex로 해요. title 키오스크에도 template이 붙었어요." + PRET + SRC)

o = [sec("rt3")] + head(P6, "사이트 주소는 data/site.ts 한 곳에만 적어요")
es_ = ed("final", "data/site.ts", left=96, top=196, w=760, fs=28)
o.append(es_.html())
o.append(tag(880, es_.cy(0), "개발 중 주소, 103에서 진짜 주소로", OGC, 1, 26))
USE = [("app/layout.tsx", "metadataBase: new URL(siteUrl),", "og:image 주소 앞부분", 'content="http://localhost:3000/opengraph-image.png?…"'),
       ("app/sitemap.ts", "url: `${siteUrl}/menu/${m.id}`,", "sitemap.xml의 주소", "<loc>http://localhost:3000/menu/3</loc>"),
       ("app/robots.ts", "sitemap: `${siteUrl}/sitemap.xml`,", "robots.txt의 Sitemap 줄", "Sitemap: http://localhost:3000/sitemap.xml")]
for k, (f_, code_, what, out_) in enumerate(USE):
    y = 420 + k * 170
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:150px;box-sizing:border-box;border-top:2px solid {LINE};padding-top:18px;display:flex;flex-direction:row;gap:40px">'
             + '<div style="width:820px;flex:none">' + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{SUB}", e(f_))
             + p(f"margin-top:10px;font-family:{MONO};font-size:24px;white-space:pre", light(code_)) + '</div>'
             + '<div style="flex:1">' + p(f"font-size:22px;font-weight:700;color:{SUB}", e(what))
             + p(f"margin-top:10px;font-family:{MONO};font-size:21px;color:#1A1AA6;white-space:nowrap", e(out_)) + '</div></div>')
o.append(why("주소를 세 파일에 따로 적으면 배포할 때 한 곳을 빠뜨려 카드 그림이 깨져요", 5))
W("rt3", o, "카드 그림 주소, 사이트맵, robots.txt에는 http로 시작하는 전체 주소가 들어가요. 개발 중에는 localhost:3000이지만, 103에서 배포하면 진짜 주소가 돼요. 그래서 주소는 data/site.ts의 siteUrl 한 곳에만 적고 세 파일이 불러 써요. layout의 metadataBase는 og:image 같은 주소의 앞부분을 정해요. 적지 않으면 개발 중에는 localhost:3000을 쓰지만, 배포한 곳에서는 진짜 주소를 알려 줘야 해요. 배포할 때는 siteUrl 한 줄만 바꾸면 돼요. 오른쪽은 지금 개발 서버가 실제로 내보낸 값이에요." + PRET)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이런 화면이 나오면 이렇게 고쳐요")
TR = [("탭 이름이 모든 페이지에서 같아요", "layout에만 title이 있어요", "page에 metadata, layout에 template"),
      ("카드 설명이 Generated by create next app", "layout의 처음 description 그대로", "layout description을 가게 설명으로"),
      ("홈 탭에 가게 이름이 안 붙어요", "template은 아래 폴더 page에만", "홈 page에서 title 빼기"),
      ("모든 카드 제목이 같아요", "layout에 openGraph를 직접 적었어요", "openGraph 칸 지우기"),
      ("export \"metadata\" from … \"use client\"", "'use client' page에서 내보냈어요", "page는 서버에 두고 버튼만 나누기"),
      ("\"metadata\" and \"generateMetadata\" …", "둘을 같이 내보냈어요", "하나만 남기기"),
      ("head에 description이 없어요", "칸 이름 오타 (discription)", "Metadata 타입의 빨간 밑줄 보기")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:680px;flex:none;font-size:25px;font-weight:700;color:{ERRC};padding-right:24px;box-sizing:border-box", e(a_))
                 + p(f"width:520px;flex:none;font-size:25px;color:{SUB};padding-right:24px;box-sizing:border-box", e(b_))
                 + p(f"flex:1;font-size:25px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽에서 보이는 증상이나 메시지를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 위의 둘은 1, 2파트, 가운데 다섯은 5파트에서 본 장면이에요. 메타데이터 문제는 오류 화면 없이 조용히 틀리는 일이 많아서, 소스 보기로 head를 직접 보는 습관이 가장 큰 도움이 돼요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("모든 페이지에 공통인 제목과 설명", "layout.tsx의 metadata", "title: { default, template }", LAY),
       ("이 페이지만의 제목과 설명", "page.tsx의 metadata", 'export const metadata: Metadata = { title: "메뉴" };', PAG),
       ("받아 와야 아는 제목 (상세 페이지)", "generateMetadata", "export async function generateMetadata({ params })", TTL),
       ("공유 카드 그림, 탭 그림", "opengraph-image.png, icon.png", "app 폴더에 파일만 두기", OGC),
       ("검색 엔진에 페이지 목록과 규칙", "sitemap.ts, robots.ts", "export default function sitemap()", BOT),
       ("검색 결과에서 빼기", "robots: { index: false }", "<meta name=\"robots\" content=\"noindex\"/>", BOT)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:116px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:560px;flex:none;font-size:28px;color:{INK};padding-right:20px;box-sizing:border-box", e(when))
                 + p(f"width:480px;flex:none;font-size:27px;font-weight:700;color:{c};padding-right:20px;box-sizing:border-box", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:20px;color:{SUB};white-space:pre", light(code_) if k != 5 else e(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 공통 제목과 설명은 layout에, 페이지마다 다른 값은 page에 적어요. 서버에서 받아 와야 아는 값은 generateMetadata로 만들어요. 카드 그림과 탭 그림은 이름이 정해진 파일을 app 폴더에 두면 돼요. 검색 엔진에는 sitemap.ts로 목록을, robots.ts로 규칙을 알려 주고, 검색에서 뺄 페이지는 robots index false로 표시해요. 다음 챕터에서는 이미지, 글꼴, 환경 변수를 다뤄요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "메타데이터를 적는 자리")
CA = [("layout.tsx", 'export const metadata: Metadata = {\n  metadataBase: new URL(siteUrl),\n  title: {\n    default: "우리 카페",\n    template: "%s | 우리 카페",\n  },\n  description: "매일 9시부터 …",\n};'),
      ("[id]/page.tsx", 'export async function generateMetadata({ params }: Props) {\n  const { id } = await params;\n  const menu = (await getMenus()).find(…);\n  return { title: menu.name };\n}')]
CB = [("app 폴더", "opengraph-image.png  카드 그림\nicon.png             탭 그림\nsitemap.ts           /sitemap.xml\nrobots.ts            /robots.txt"),
      ("하지 않기", "'use client' page에서 metadata\nmetadata + generateMetadata 같이\nlayout에 openGraph 직접 적기")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 50 + 31 * (b_.count("\n") + 1)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:170px;flex:none;font-size:23px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:19px;line-height:31px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", light(b_) if a_ not in ("하지 않기", "app 폴더") else e(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "코드로 적기", TTL, CA, 960)
o += sheet(1110, "파일로 두기와 함정", OGC, CB, 714)
W("cheatsheet", o, "메타데이터를 적는 자리를 한 장에 모았어요. 왼쪽은 코드로 적는 두 곳, layout의 metadata와 상세 page의 generateMetadata예요. 오른쪽 위는 app 폴더에 두기만 하면 되는 파일 넷이고, 아래는 하지 말아야 할 세 가지예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요. 왼쪽 아래 코드는 모양을 보이려고 줄인 것이라 그대로 치지 말고 3파트의 코드를 따라 쳐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", PAG, "가장 작은 예제", "min1", "min3"), ("Search", TTL, "하나씩 보기", "p3tpl", "p3robots"),
         ("Clock", LAY, "94와 비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er4"), ("Star", OGC, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3tpl"}
SECTIONS["p4"] = {"description": "94와 비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "why2", "big", "min1", "min2", "min3", "p3tpl", "p3gen", "p3memo", "p3og", "p3card", "p3icon", "p3sitemap", "p3robots",
        "cmp1", "cmp2", "er1", "er2", "er3", "er4", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 탭 이름과 공유 카드가 모두 같은 장면과 큰 그림이에요. 2파트는 가게 소개 page에 metadata를 적어 봐요. 3파트는 template, generateMetadata, 카드 그림, 탭 그림, sitemap, robots를 하나씩 봐요. 4파트는 94의 Vite 앱과 비교하고, 5파트는 자주 나는 오류와 함정 다섯 가지예요. 6파트는 공유 카드, 키오스크 숨기기, 사이트 주소 한 곳에 두기예요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T14:00:00Z"}, "lists": "js", "title": "Next.js 8: 메타데이터와 SEO", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
