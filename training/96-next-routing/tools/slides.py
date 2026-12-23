# Slides of deck 96, cover to part 3. Run through gen.py, which defines the helpers.

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#C9CED8;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 3강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">파일 기반<br>라우팅</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">Next.js는 app 폴더 구조가<br>그대로 주소가 돼요</p>']
# the address bar, cut into pieces, each pointing down to its folder
cov.append(f'<div style="position:absolute;left:1090px;top:250px;width:700px;height:84px;border-radius:42px;background:#2A3242;border:3px solid #4A5468"></div>')
cov.append(p(f"position:absolute;left:1130px;top:270px;font-family:{MONO};font-size:34px;color:#8D97AA;white-space:nowrap",
             'localhost:3000<span style="color:#7FA6F2;font-weight:700">/menu</span><span style="color:#4FC2C9;font-weight:700">/2</span>'))
cx_menu, cx_id = 1130 + 14 * 20.4 + 5 * 10.2, 1130 + 19 * 20.4 + 1 * 10.2  # centers of /menu and /2
rows = [("app", "#E2A04A", 0), ("menu", "#E2A04A", 1), ("[id]", "#4FC2C9", 2), ("page.tsx", "#5BC48A", 3)]
for name, col, d in rows:
    yy = 470 + d * 92
    cov.append(p(f"position:absolute;left:{1260 + d * 90}px;top:{yy}px;padding:10px 24px;border-radius:12px;background:#252C3A;border:3px solid {col};font-family:{MONO};font-size:32px;font-weight:700;color:{col};white-space:nowrap", e(name), rise(2) + DELAY(d * 120)))
cov.append(arrow(cx_menu, 340, 1418, 552, "#7FA6F2", 3, 4, 18, dash=True))
cov.append(arrow(cx_id, 340, 1510, 644, "#4FC2C9", 3, 4, 18, dash=True))
W("cover", cov, "오늘은 Next.js에서 페이지 주소를 만드는 방법을 배워요. React만 쓸 때는 화면이 바뀌어도 주소가 그대로였어요. Next.js의 App Router는 app 폴더 안의 폴더 이름을 주소로 쓰고, 그 폴더의 page.tsx를 화면으로 보여 줘요. 주소 /menu/2는 app, menu, [id] 폴더를 지나 page.tsx로 이어져요. 페이지를 옮기는 Link와 메뉴마다 다른 상세 페이지를 만드는 [id] 폴더까지 오늘 만들어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: one address for every screen
# =====================================================================================================================
P1 = "1. 주소가 하나뿐인 앱"

o = [sec("why")] + head(P1, "React만으로 만든 앱은 화면이 바뀌어도 주소가 그대로예요")
labels = ["처음 열면", "메뉴를 누르면", "소개를 누르면"]
for k, shot in enumerate(("v_home", "v_menu", "v_about")):
    x = 96 + k * 604
    b = brow(shot, x, 260, 520, h_css=300, vite=True, tid=f"vb{k}")
    o.append(sat_label(x, 210, labels[k], GRAY, rise(k) if k else "", 28))
    o.append(b.html() if k == 0 else b.html().replace(f'id="vb{k}"', f'id="vb{k}"' + rise(k), 1))
    o.append(box(3, x + 92, 266, 412, 44, RED, 5, 22))
    if k:
        btn = dom(shot)["button"][k]["rect"]
        o.append(cursor(k, *[v + d / 2 for v, d in zip(b.pt(btn[0], btn[1]), (btn[2] * b.s, btn[3] * b.s))]))
o.append(caption(700, "세 화면 모두 주소가 localhost:5173/ 하나예요", 3, RED))
o.append(note(96, 770, 1500, "메뉴 화면만 따로 열 주소가 없어서, 친구에게 \"메뉴 화면\"을 보낼 수도 없어요", None, 30, rise(4)))
W("why", o, "React만으로 만든 앱은 화면이 바뀌어도 주소가 그대로예요. React 9강에서 배운 useState로 홈, 메뉴, 소개 화면을 바꾸는 카페 앱을 만들어 봤어요. 버튼을 누르면 화면은 바뀌지만 주소창은 계속 localhost:5173/예요. 그래서 메뉴 화면만 바로 여는 주소가 없고, 친구에게 메뉴 화면을 보내 줄 수도 없어요." + " 브라우저 화면은 Vite 8.4.2로 만든 react-ts 앱을 npm run dev로 띄우고 실제 Chromium에서 버튼을 눌러 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이에요)." + PRET)

o = [sec("why2")] + head(P1, "새로고침하면 보던 화면을 잃고 홈으로 돌아가요")
ew = ed("v_switch", "src/App.tsx", top=196, w=1060, fs=21, a=2, b=22, path="my-cafe › src › App.tsx")
o.append(ew.html())
o.append(ew.lsp(1, 1))
o.append(tag(ew.end(1) + 20, ew.cy(1), "보이는 화면은 state 하나가 정해요", OR, 1, 26))
b = brow("v_reload", 1210, 300, 560, h_css=300, vite=True)
o.append(sat_label(1210, 196, "메뉴를 보다가", GRAY, "", 28))
o.append(keys(2, 1430, 186, "F5", 28))
o.append(b.html())
o.append(box(3, *b.rect(dom("v_reload")["h1"][0]["rect"], 8), RED, 5, 10))
o.append(tag(1210, 300 + b.h + 50, "처음 값 \"home\"으로 다시 시작해요", RED, 3, 28, lead=False))
o.append(caption(890, "주소에 화면이 적혀 있으면 새로고침해도, 주소를 보내도 같은 화면이 열려요", 4))
W("why2", o, "새로고침하면 보던 화면을 잃고 홈으로 돌아가요. 이 앱에서 지금 보이는 화면은 state 하나가 정해요. 메뉴를 보다가 F5를 누르면 앱이 처음부터 다시 실행되고, state는 처음 값 home으로 돌아가요. React 12강에서 F5를 누르면 장바구니가 비던 것과 같은 일이에요. 주소에 화면이 적혀 있으면 새로고침해도, 주소를 친구에게 보내도 같은 화면이 열려요. React Router 같은 라이브러리를 더해서 풀 수도 있지만, Next.js는 폴더만 만들면 이 일을 해 줘요." + " 브라우저 화면은 Vite 앱에서 메뉴를 누르고 F5를 누른 뒤 실제 Chromium으로 찍은 캡처예요." + PRET)

# big picture: URL pieces and folders
o = [sec("big")] + head(P1, "Next.js는 주소의 조각 하나를 폴더 하나로 찾아가요")
o.append(f'<div style="position:absolute;left:300px;top:230px;width:1320px;height:110px;border-radius:55px;background:#FFFFFF;border:3px solid {LINE}"></div>')
U = [("localhost:3000", GRAY, 360), ("/menu", URLC, 360 + 14 * 33.6), ("/2", IDC, 360 + 19 * 33.6)]
for t_, c_, xx in U:
    o.append(p(f"position:absolute;left:{xx:.0f}px;top:252px;font-family:{MONO};font-size:56px;font-weight:700;color:{c_};white-space:nowrap", e(t_)))
o.append(sat_label(300, 360, "주소", URLC, "", 26))
FX = [("app", DIRC, 300, "폴더"), ("menu", DIRC, 640, "폴더"), ("[id]", IDC, 980, "폴더"), ("page.tsx", PAGEC, 1320, "이 파일이 화면이 돼요")]
for k, (t_, c_, xx, lab) in enumerate(FX):
    o.append(nb := p(f"position:absolute;left:{xx}px;top:600px;width:300px;height:110px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c_};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:44px;font-weight:700;color:{c_}", e(t_), rise(k + 1)))
    o.append(sat_label(xx, 730, lab, c_, fade(k + 1), 24))
    if k < 3:
        o.append(p(f"position:absolute;left:{xx + 304}px;top:624px;width:32px;text-align:center;font-size:44px;color:{GRAY}", "›", fade(k + 1)))
o.append(arrow(360 + 14 * 33.6 + 80, 345, 790, 594, URLC, 2, 5, 20, dash=True))
o.append(arrow(360 + 19 * 33.6 + 34, 345, 1130, 594, IDC, 3, 5, 20, dash=True))
o.append(caption(830, "app 폴더에서 출발해서, 주소의 /로 나뉜 조각마다 폴더를 하나씩 내려가요", 4))
o.append(note(96, 890, 1600, "[id]처럼 대괄호를 친 폴더는 2, 3, 99 같은 아무 값이나 받아요. 4파트에서 만들어요", None, 28, rise(5)))
W("big", o, "Next.js는 주소의 조각 하나를 폴더 하나로 찾아가요. 주소 localhost:3000/menu/2를 받으면 app 폴더에서 출발해요. /menu는 app 안의 menu 폴더, /2는 그 안의 [id] 폴더로 이어지고, 마지막 폴더의 page.tsx가 화면이 돼요. 대괄호를 친 [id] 폴더는 2, 3, 99처럼 아무 값이나 받는 자리예요. 이렇게 폴더 구조로 주소를 정하는 방식을 파일 기반 라우팅이라고 불러요. 공식 문서의 Layouts and Pages, Dynamic Routes를 따라 정리했어요.")

# goal: what we build today
o = [sec("goal")] + head(P1, "오늘은 우리 카페에 주소 네 종류를 만들어요")
G = [("r_home", "app/page.tsx", PAGEC), ("nav_about", "app/about/page.tsx", PAGEC), ("d_list", "app/menu/page.tsx", PAGEC), ("d_1", "app/menu/[id]/page.tsx", IDC)]
row = []
for k, (shot, f_, c_) in enumerate(G):
    x = 96 + k * 438
    b = brow(shot, x, 230, 400, h_css=330)
    row.append(f'<div>{b.html()}' + p(f"position:absolute;left:{x}px;top:{230 + b.h + 24}px;width:400px;font-family:{MONO};font-size:24px;font-weight:700;color:{c_};white-space:nowrap", e(f_)) + '</div>')
o.append(f'<div{STAGGER(1, 160)}>' + "".join(row) + '</div>')
o.append(caption(680, "/menu/1부터 /menu/4까지 상세 페이지는 [id] 폴더 하나로 만들어요", 2))
o.append(note(96, 750, 1600, "메뉴가 늘어도 폴더는 늘지 않아요. 메뉴 목록에서 누르면 그 메뉴의 주소로 옮겨 가요", None, 28, rise(3)))
W("goal", o, "오늘은 우리 카페에 주소 네 종류를 만들어요. 홈은 /, 가게 소개는 /about, 메뉴 목록은 /menu예요. 메뉴마다 상세 페이지 /menu/1부터 /menu/4까지는 [id] 폴더 하나로 만들어요. 메뉴가 백 개로 늘어도 폴더는 늘지 않아요. 아래 초록 글자는 그 화면을 만든 파일이에요." + SHOT)

# =====================================================================================================================
# Part 2: the folder is the address
# =====================================================================================================================
P2 = "2. 폴더가 곧 주소"

o = [sec("start")] + head(P2, "app/page.tsx가 주소 / 의 화면이에요")
tr, ys, th = tree(96, 196, 330, [(0, "app", "open"), (1, "favicon.ico", "file"), (1, "globals.css", "file"), (1, "layout.tsx", "tsx"), (1, "page.tsx", "tsx", PAGEC), (0, "components", "dir"), (0, "public", "dir"), (0, "next.config.ts", "file"), (0, "package.json", "file")], fs=22)
o.append(tr)
ew = ed("n_home", "app/page.tsx", left=456, top=196, w=780, fs=22)
o.append(ew.html())
o.append(ew.tint(1, 3, 2, PAGEC, 0.26))
bh = brow("n_home", 1268, 196, 556, h_css=300)
o.append(bh.html())
o.append(tag(456, ew.top + ew.h + 50, "2강에서 만든 첫 화면을 제목과 한 줄만 남기고 줄였어요", PAGEC, 2, 28, lead=False))
o.append(caption(800, "주소 /를 열면 Next.js는 app 폴더 바로 아래의 page.tsx를 보여 줘요", 3))
o.append(note(96, 866, 1600, "page.tsx는 화면을 돌려주는 컴포넌트를 export default로 내보내요. React 6강에서 만든 컴포넌트와 같아요", None, 28, rise(4)))
W("start", o, "app/page.tsx가 주소 /의 화면이에요. 2강에서 만든 next-cafe의 app 폴더에는 layout.tsx와 page.tsx가 있어요. 2강에서 만든 첫 화면을 우리 카페 제목과 영업시간 한 줄만 남기고 줄였어요. 2강에서 붙인 Header, MenuList, Footer 컴포넌트는 이 챕터에서는 쓰지 않아요. 저장하면 localhost:3000이 바로 바뀌어요. page.tsx 안은 React 6강에서 만든 컴포넌트와 같아요. 화면을 돌려주는 함수를 export default로 내보내요." + SHOT + PRET)

# about: 404, then a folder and a page.tsx
o = [sec("about")] + head(P2, "about 폴더와 page.tsx를 만들면 /about이 열려요")
tr, ys, th = tree(96, 196, 420, [(0, "app", "open"), (1, "about", "open", DIRC, fade(1)), (2, "page.tsx", "tsx", PAGEC, fade(2)), (1, "layout.tsx", "tsx"), (1, "page.tsx", "tsx")], fs=26)
o.append(tr)
ew = ed("n_about", "app/about/page.tsx", left=96, top=196 + th + 30, w=800, fs=22, attrs=rise(2))
o.append(ew.html())
b0 = brow("n_home_about404", 960, 196, 420, h_css=200, y0=350)
b1 = brow("n_about", 1404, 196, 420, h_css=200, tid="ab1", attrs=rise(3))
o.append(sat_label(960, 150 + 0, "", GRAY))
o.append(b0.html())
o.append(b1.html())
o.append(tag(960, 196 + b0.h + 34, "폴더를 만들기 전", RED, None, 26, lead=False))
o.append(tag(1404, 196 + b1.h + 34, "about/page.tsx를 만든 뒤", PAGEC, 3, 26, lead=False))
L_ = dev("n_home_about404") + dev("n_about")
tl, tH, tcy = term(960, 520, 864, [(kind_of(l), l) for l in L_], fs=19, title="터미널 · npm run dev")
o.append(tl)
o.append(tint(3, 984, tcy(1) - 16, 816, 32, PAGEC, 0.22))
o.append(caption(700, "app 안에 about 폴더를 만들고 그 안에 page.tsx를 두면 주소 /about이 생겨요", 4, x=960, w=864))
W("about", o, "about 폴더와 page.tsx를 만들면 /about이 열려요. 처음에는 localhost:3000/about을 열면 404 This page could not be found가 나와요. app 안에 about 폴더를 만들고 그 안에 page.tsx를 두면 같은 주소가 가게 소개 화면이 돼요. 서버를 다시 켜지 않아도 저장하면 바로 열려요. 터미널에도 처음에는 GET /about 404, 만든 뒤에는 GET /about 200이 찍혀요." + SHOT + TERMN + PRET)

# rule: tree to URL
o = [sec("rule")] + head(P2, "page.tsx가 있는 폴더까지의 길이 곧 주소예요")
items = [(0, "app", "open"), (1, "layout.tsx", "tsx"), (1, "page.tsx", "tsx", PAGEC), (1, "about", "open"), (2, "page.tsx", "tsx", PAGEC),
         (2, "map", "open"), (3, "page.tsx", "tsx", PAGEC), (1, "menu", "open"), (2, "page.tsx", "tsx", PAGEC)]
tr, ys, th = tree(96, 196, 560, items, fs=30, rowh=70)
o.append(tr)
MAP = [(2, "/", "app/page.tsx"), (4, "/about", "app/about/page.tsx"), (6, "/about/map", "app/about/map/page.tsx"), (8, "/menu", "app/menu/page.tsx")]
for k, (ri, url, fp) in enumerate(MAP):
    yy = ys[ri]
    o.append(link(k + 1, 660, yy, 960, yy, URLC, 4))
    o.append(pill(980, yy - 30, url, URLC, rise(k + 1) + DELAY(250), 30))
    o.append(p(f"position:absolute;left:1300px;top:{yy - 18:.0f}px;font-family:{MONO};font-size:24px;color:{GRAY};white-space:nowrap", e(fp), fade(k + 1) + DELAY(350)))
o.append(tag(980, ys[1], "layout.tsx는 주소를 만들지 않아요(4강에서)", GRAY, 5, 24, lead=False))
o.append(why("폴더 이름이 주소라서, 주소만 보고도 고칠 page.tsx를 바로 찾아요", 6))
W("rule", o, "page.tsx가 있는 폴더까지의 길이 곧 주소예요. app 바로 아래 page.tsx는 /, about 폴더의 page.tsx는 /about이에요. 폴더 안에 폴더를 또 만들면 주소도 이어져서 about/map/page.tsx는 /about/map이 돼요. menu 폴더의 page.tsx는 /menu예요. layout.tsx는 주소를 만들지 않고 여러 페이지가 같이 쓰는 틀이에요. 4강에서 자세히 봐요. 주소만 보고도 고칠 파일을 바로 찾을 수 있는 게 이 방식의 좋은 점이에요.")

# pageonly: a folder without page.tsx
o = [sec("pageonly")] + head(P2, "page.tsx가 없는 폴더는 주소가 생기지 않아요")
tr, ys, th = tree(96, 196, 420, [(0, "app", "open"), (1, "about", "dir"), (1, "menu", "open", DIRC), (2, "MenuList.tsx", "tsx", RED), (1, "layout.tsx", "tsx"), (1, "page.tsx", "tsx")], fs=26)
o.append(tr)
ew = ed("n_menu_nopage", "app/menu/MenuList.tsx", left=96, top=196 + th + 30, w=800, fs=22)
o.append(ew.html())
for k, shot in enumerate(("n_menu404", "n_menulist404")):
    b = brow(shot, 960, 196 + k * 212, 864, h_css=100, y0=400, attrs=rise(k + 1))
    o.append(b.html())
L_ = dev("n_menu404") + dev("n_menulist404")
tl, tH, tcy = term(960, 630, 864, [(kind_of(l), l) for l in L_], fs=19, title="터미널 · npm run dev", attrs=rise(2))
o.append(tl)
o.append(caption(820, "폴더만 있거나 다른 파일만 있으면 /menu도, /menu/MenuList도 404예요", 3, RED, x=960, w=864))
o.append(note(96, 820, 800, "그래서 화면에 쓰는 다른 파일은 같은 폴더에 함께 둬도 돼요. 주소는 page.tsx만 열어요", None, 26, rise(4)))
W("pageonly", o, "page.tsx가 없는 폴더는 주소가 생기지 않아요. menu 폴더를 만들고 그 안에 MenuList.tsx만 넣어 봤어요. /menu를 열면 404예요. 파일 이름을 주소에 붙인 /menu/MenuList도 404예요. 주소를 여는 파일은 page.tsx 하나뿐이에요. 거꾸로 말하면 화면에 쓰는 다른 파일은 같은 폴더에 함께 둬도 밖에서 열리지 않아요. 공식 문서는 이걸 colocation이라고 불러요." + SHOT + TERMN + PRET)

# nested
o = [sec("nested")] + head(P2, "폴더 안에 폴더를 만들면 주소도 한 칸 더 길어져요")
tr, ys, th = tree(96, 196, 420, [(0, "app", "open"), (1, "about", "open", DIRC), (2, "map", "open", DIRC), (3, "page.tsx", "tsx", PAGEC), (2, "page.tsx", "tsx"), (1, "page.tsx", "tsx")], fs=26)
o.append(tr)
ew = ed("n_nested", "app/about/map/page.tsx", left=96, top=196 + th + 30, w=860, fs=22)
o.append(ew.html())
b = brow("n_map", 1040, 196, 640, h_css=260)
o.append(b.html())
o.append(box(1, 1040 + 92, 202, 420, 44, URLC, 5, 22))
o.append(tag(1040, 196 + b.h + 40, "app / about / map / page.tsx", DIRC, 2, 28, lead=False, mono=True))
o.append(tag(1040, 196 + b.h + 90, "    /about/map", URLC, 2, 28, lead=False, mono=True))
o.append(caption(820, "가게 소개 아래 \"오시는 길\"처럼 묶이는 페이지는 폴더도 묶어 둬요", 3, x=1040, w=780))
W("nested", o, "폴더 안에 폴더를 만들면 주소도 한 칸 더 길어져요. about 폴더 안에 map 폴더를 만들고 page.tsx를 두면 주소는 /about/map이에요. 가게 소개 아래 오시는 길처럼 묶이는 페이지는 폴더도 같이 묶어 두면 찾기 쉬워요. 이때 about 폴더의 page.tsx와 map 폴더의 page.tsx는 서로 다른 화면이에요." + SHOT + PRET)

# compare with 56
o = [sec("c56")] + head(P2, "HTML과 CSS 3강의 HTML은 파일이 주소였고, Next.js는 폴더가 주소예요")
CX = [(96, "HTML과 CSS 3강 HTML 페이지", GRAY, [("about.html", "/about.html"), ("blog/first.html", "/blog/first.html"), ("images/me.png", "/images/me.png")], "폴더 안 파일은 모두 주소가 돼요"),
      (984, "Next.js App Router", RC, [("app/about/page.tsx", "/about"), ("app/about/map/page.tsx", "/about/map"), ("app/menu/MenuList.tsx", "주소 없음")], "page.tsx만 주소가 돼요")]
for k, (x, title, col, rws, foot) in enumerate(CX):
    o.append(p(f"position:absolute;left:{x}px;top:200px;font-size:34px;font-weight:900;color:{col}", e(title), rise(k + 1) if k else ""))
    for j, (fa, ua) in enumerate(rws):
        yy = 280 + j * 104
        none = ua == "주소 없음"
        o.append(f'<div{rise(k + 1) if k else ""} style="position:absolute;left:{x}px;top:{yy}px;width:840px;height:88px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:470px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{DIRC if k else INK};white-space:nowrap", e(fa))
                 + p(f"font-size:30px;color:{GRAY};width:60px", "→")
                 + p(f"font-family:{MONO if not none else SANS};font-size:26px;font-weight:700;color:{RED if none else URLC};white-space:nowrap", e(ua)) + '</div>')
    o.append(p(f"position:absolute;left:{x}px;top:600px;font-size:28px;font-weight:700;color:{SUB}", e(foot), rise(k + 1) if k else ""))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:690px;width:1728px;height:220px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:2px solid {LINE};padding:28px 36px">'
         + p(f"font-size:28px;font-weight:900;color:{INK}", "폴더 안의 약속된 파일 이름")
         + '<div style="display:flex;flex-direction:row;gap:22px;margin-top:22px">'
         + "".join(p(f"padding:10px 20px;border-radius:12px;border:3px solid {c_};font-family:{MONO};font-size:26px;font-weight:700;color:{c_};white-space:nowrap", e(n_))
                   for n_, c_ in (("page.tsx", PAGEC), ("layout.tsx", SLATE), ("loading.tsx", SLATE), ("error.tsx", SLATE), ("not-found.tsx", SLATE)))
         + '</div>' + p(f"margin-top:20px;font-size:24px;color:{SUB}", "오늘은 page.tsx만 써요. 나머지 넷은 4강에서 하나씩 왜 필요한지 봐요") + '</div>')
W("c56", o, "HTML과 CSS 3강의 HTML은 파일이 주소였고, Next.js는 폴더가 주소예요. HTML과 CSS 3강에서는 about.html 파일이 그대로 /about.html 주소가 됐고, images 폴더의 그림도 주소로 열렸어요. Next.js는 폴더 이름이 주소이고, 그 폴더의 page.tsx만 화면으로 열려요. 그래서 MenuList.tsx 같은 파일은 주소가 없어요. 폴더를 쓰는 덕분에 한 주소에 필요한 파일을 한 폴더에 모을 수 있어요. 폴더 안에는 page.tsx 말고도 layout, loading, error, not-found처럼 이름이 정해진 파일이 더 있어요. 4강에서 하나씩 왜 필요한지 봐요.")

# =====================================================================================================================
# Part 3: Link
# =====================================================================================================================
P3 = "3. Link로 페이지 옮기기"

o = [sec("linkwhy")] + head(P3, "Link로 옮기면 메모가 남고, a로 옮기면 지워져요")
LW = [("lt_typed", "메모에 \"라떼 두 잔\"을 치고", INK, None), ("lt_link", "Link로 만든 \"메뉴\"를 누르면", LINKC, 2), ("lt_a", "a로 만든 \"소개\"를 누르면", RED, 20)]
for k, (shot, lab, col, n) in enumerate(LW):
    x = 96 + k * 604
    b = brow(shot, x, 250, 520, h_css=238, attrs=rise(k + 1) if k else "")
    o.append(sat_label(x, 200, lab, col, rise(k + 1) if k else "", 26))
    o.append(b.html())
    o.append(box(k + 1 if k else 1, *b.rect(dom(shot)["input"][0]["rect"], 5), [GR, GR, RED][k], 4, 8))
    if n:
        o.append(p(f"position:absolute;left:{x}px;top:{250 + b.h + 20}px;font-size:30px;font-weight:700;color:{col}",
                   f'요청 <span{COUNT(k + 1)}>{n}</span>개', ""))
el = ed("n_link_test", "app/layout.tsx", left=96, top=660, w=1100, fs=24, a=28, b=31)
o.append(el.html())
o.append(el.tint(2, 0, 2, LINKC, 0.28))
o.append(el.tint(3, 2, 1, RED, 0.30))
o.append(caption(890, "Link는 바뀐 부분만 받아 오고, a는 페이지를 통째로 새로 받아요", 4))
W("linkwhy", o, "Link로 옮기면 메모가 남고, a로 옮기면 지워져요. 맨 위 메뉴 줄에 메모 칸을 하나 두고 라떼 두 잔이라고 쳐 봤어요. Link로 만든 메뉴를 누르면 주소는 /menu로 바뀌는데 메모는 그대로 있고, 브라우저가 보낸 요청은 2개뿐이에요. HTML과 CSS 3강에서 배운 a 태그로 만든 소개를 누르면 메모가 지워지고 요청이 20개 나가요. 페이지 전체와 글꼴, CSS, 스크립트를 처음부터 다시 받기 때문이에요. Link는 바뀐 화면 조각만 받아 와서 빠르고, 입력한 글자도 남아요." + SHOT + " 요청 수는 누른 뒤 Chromium이 보낸 요청을 실제로 센 값이에요." + PRET)

o = [sec("linkcode")] + head(P3, "Link는 next/link에서 불러오고, 화면에는 a 태그로 그려져요")
e1 = ed("n_dyn", "app/layout.tsx", left=96, top=196, w=900, fs=26, a=2, b=3)
o.append(e1.html())
o.append(e1.under(1, 0, '"next/link"', LINKC))
e2 = ed("n_dyn", "app/layout.tsx", left=96, top=196 + e1.h + 30, w=900, fs=26, a=27, b=32)
o.append(e2.html())
o.append(e2.tint(2, 1, 3, LINKC, 0.26))
o.append(tag(96, e2.top + e2.h + 44, "href에 옮겨 갈 주소를 적어요", URLC, 2, 28, lead=False))
nav = dom("nav_home")["navHtml"]
el_lines = ['<nav class="flex gap-6 …">'] + [f'  <a href="{h}">{t}</a>' for h, t in re.findall(r'<a href="([^"]*)">([^<]*)</a>', nav)] + ['</nav>']
rows = "".join(p(f"font-family:{MONO};font-size:26px;line-height:44px;color:#881280;white-space:pre", e(l).replace('href="', 'href="<span style="color:#1A1AA6">').replace('"&gt;', '</span>"&gt;') if "href" in l else e(l)) for l in el_lines)
ET = e2.top
o.append(f'<div id="elem"{rise(3)} style="position:absolute;left:1060px;top:{ET}px;width:764px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
         + f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">'
         + "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Elements' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Elements' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Network"))
         + f'</div><div style="padding:20px 28px">{rows}</div></div>')
for k in range(3):
    o.append(link(4, e2.end(1 + k) + 14, e2.cy(1 + k), 1080, ET + 48 + 20 + (1 + k) * 44 + 22, LINKC, 3))
o.append(tag(1060, ET + 48 + 40 + 5 * 44 + 40, "F12 Elements에 보이는 실제 태그예요", GRAY, 3, 24, lead=False))
o.append(caption(780, "a로 그려져서 주소가 보이고, 누를 때는 Next.js가 가로채서 바뀐 부분만 받아요", 5))
o.append(why("import Link로 쓰면 주소 이동은 a처럼 쓰고, 화면은 통째로 다시 받지 않아요", 5))
W("linkcode", o, "Link는 next/link에서 불러오고, 화면에는 a 태그로 그려져요. 쓰는 법은 a와 거의 같아요. href에 옮겨 갈 주소를 적고, 태그 사이에 보일 글자를 넣어요. F12의 Elements를 열어 보면 Link 세 개가 a href 태그 세 개로 그려져 있어요. 그래서 마우스를 올리면 주소가 보이고 새 탭으로 열기도 돼요. 누를 때만 Next.js가 가로채서 바뀐 부분만 받아 와요." + " Elements 칸은 실제 Chromium에서 꺼낸 nav 태그를 줄을 나눠 그린 그림이에요(긴 class는 …로 줄였어요)." + PRET)

o = [sec("navlayout")] + head(P3, "메뉴 줄은 layout.tsx에 한 번만 적어요")
el = ed("n_dyn", "app/layout.tsx", left=96, top=196, w=1000, fs=22, a=26, b=34)
o.append(el.html())
o.append(el.lsp(1, 1, 5, LINKC))
o.append(el.lsp(2, 6, 1, PAGEC))
o.append(tag(el.left + el.w + 30, el.cy(3), "모든 페이지 맨 위에 같이 나와요", LINKC, 1, 26))
o.append(tag(el.left + el.w + 30, el.cy(6), "이 자리에 주소마다 page.tsx가 들어가요", PAGEC, 2, 26))
o.append(note(el.left + el.w + 30, el.cy(6) + 60, 680, "layout.tsx가 하는 일은 4강에서 자세히 봐요", GRAY, 24, fade(2)))
row = []
for k, shot in enumerate(("nav_home", "nav_menu", "nav_about")):
    x = 96 + k * 594
    b = brow(shot, x, 600, 540, h_css=200)
    row.append(b.html())
o.append(f'<div{STAGGER(3, 160)}>' + "".join(row) + '</div>')
W("navlayout", o, "메뉴 줄은 layout.tsx에 한 번만 적어요. app/layout.tsx의 body 안에 nav를 두고 Link 세 개를 넣었어요. 그 아래 children 자리에 주소마다 다른 page.tsx가 들어가요. 그래서 홈, 메뉴, 소개 어느 페이지를 열어도 맨 위 메뉴 줄은 같고 아래만 바뀌어요. 페이지마다 메뉴 줄을 복사할 필요가 없어요. layout.tsx가 하는 일은 4강에서 자세히 봐요." + SHOT + PRET)

o = [sec("history")] + head(P3, "주소가 바뀌니까 브라우저의 뒤로 가기도 그대로 돼요")
H = [("/", URLC), ("/menu", URLC), ("/about", URLC)]
for k, (u_, c_) in enumerate(H):
    o.append(pill(96 + k * 280, 260, u_, c_, rise(1) + DELAY(k * 200), 32))
    if k:
        o.append(p(f"position:absolute;left:{96 + k * 280 - 60}px;top:262px;font-size:40px;color:{GRAY}", "→", fade(1) + DELAY(k * 200)))
o.append(sat_label(96, 210, "메뉴 줄의 Link를 눌러서", GRAY, "", 26))
o.append(arrow(840, 360, 540, 450, PUR, 2, 5, 20))
o.append(tag(860, 380, "뒤로 가기", PUR, 2, 28, lead=False))
o.append(pill(400, 460, "/menu", URLC, rise(2), 32))
b = brow("nav_back", 1150, 196, 640, h_css=330)
o.append(b.html())
o.append(box(2, 1150 + 92, 202, 420, 44, URLC, 5, 22))
tl, tH, tcy = term(96, 600, 960, [("ok", l) for l in dev("nav_back")], fs=20, title="터미널 · npm run dev", attrs=rise(3))
o.append(tl)
o.append(caption(860, "1파트의 앱은 주소가 하나라서 뒤로 갈 기록이 없었어요", 4))
W("history", o, "주소가 바뀌니까 브라우저의 뒤로 가기도 그대로 돼요. 홈에서 메뉴, 소개 순서로 Link를 눌렀다가 뒤로 가기를 누르면 /menu로 돌아와요. 브라우저는 지나온 주소를 차례로 기억하고 있어서예요. 1파트의 앱은 화면만 바뀌고 주소는 그대로라서 뒤로 갈 기록이 남지 않았어요." + SHOT + TERMN)
