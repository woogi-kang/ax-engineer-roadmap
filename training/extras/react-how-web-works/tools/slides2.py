# Slides of the extra deck, part 4 to the end, toc and deck.json. Run through gen.py after slides.py.

# =====================================================================================================================
# Part 4: JS changes the screen
# =====================================================================================================================
JS_L = open(os.path.join(HERE, "site", "main.js")).read().rstrip("\n").split("\n")
o = [sec("js")] + head(P4, "JS는 DOM의 가지를 바꾸고, 브라우저는 바뀐 만큼 다시 그려요")
ej = Ed(96, 200, 1000, JS_L, fname="main.js", fs=26, path="web-demo › main.js", lang="js", folder="web-demo")
o.append(ej.html())
b0 = web_b(1200, 200, 624, "web", h_css=232, tid="js-b0")
b3 = web_b(1200, 590, 624, "web_click", h_css=232, tid="js-b3", attrs=rise(3))
o.append(b0.html())
o.append(b3.html())
btn = next(r for r in ROWS if r["tag"] == "button")["rect"]
bx, by = b0.pt(btn[0] + btn[2] / 2, btn[1] + btn[3] / 2)
o.append(cursor(2, bx, by))
o.append(cursor_off(3))
o.append(p(f"position:absolute;left:1200px;top:{590 - 46}px;font-size:26px;font-weight:700;color:{JSC}", "세 번 누른 뒤", rise(3)))
x3, y3, w3, h3 = b3.rect(btn, 0)
o.append(ring(4, x3, y3, w3, h3, JSC, 5))
o.append(ej.lsp(1, 0, 2, JSC))
o.append(ej.lsp(2, 3, 1, JSC))
o.append(ej.lsp(4, 4, 1, JSC))
o.append(lspot_off(5))
JR = [("1–2줄", "DOM에서 button과 span 가지 찾기 (자바스크립트 8강)", 1), ("4줄", "누르면 할 일 맡기기 (자바스크립트 9강)", 2), ("5줄", "span의 글자를 1 늘리기", 4)]
for k, (ln, t, od) in enumerate(JR):
    y = ej.top + ej.h + 36 + k * 66
    o.append(f'<div{fade(od)} style="position:absolute;left:96px;top:{y:.0f}px;width:1000px;height:56px;display:flex;flex-direction:row;align-items:center;gap:22px;border-bottom:2px solid {LINE}">'
             + p(f"width:110px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{JSC}", ln) + p(f"font-size:28px;color:{INK};white-space:nowrap", t) + '</div>')
o.append(card(96, 820, 1000, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK}", "JS는 DOM의 글자만 바꿨어요. 픽셀을 다시 칠하는 일은 브라우저가 3파트의 단계로 해요."), 5, left=JSC))
W("js", o, "이제 JS가 화면을 바꾸는 원리예요. main.js는 자바스크립트 8강과 9강에서 배운 세 가지로 되어 있어요. querySelector로 DOM에서 button과 span 가지를 찾고, addEventListener로 누르면 할 일을 맡기고, 누르면 span의 textContent를 1 늘려요. 세 번 누르면 화면의 0잔이 3잔이 돼요. 여기서 중요한 점은 JS가 화면에 직접 그림을 그리지 않는다는 거예요. JS는 DOM이라는 나무의 글자 하나를 바꿨을 뿐이고, 브라우저가 그것을 보고 3파트의 레이아웃과 페인트를 필요한 만큼 다시 해서 화면이 바뀌어요." + SHOT + " 오른쪽 아래는 실제로 버튼을 세 번 누른 뒤 찍은 화면이에요.")

# ---------- what gets redone ----------
o = [sec("redraw")] + head(P4, "무엇을 바꾸느냐에 따라 다시 하는 단계가 달라요")
STG = [("JS", JSC), ("스타일 계산", CSSC), ("레이아웃", LAYOUT), ("페인트", PAINT), ("합성", SLATE)]
GX, GW, GG = 560, 230, 20
for k, (nm, c) in enumerate(STG):
    o.append(p(f"position:absolute;left:{GX + k * (GW + GG)}px;top:220px;width:{GW}px;text-align:center;font-size:28px;font-weight:900;color:{c}", nm))
CASES = [("글자·너비 바꾸기", "textContent, width", 0), ("색만 바꾸기", "color, background", 2), ("움직이기·투명도", "transform, opacity", 3)]
for r, (nm, ex, skip) in enumerate(CASES):
    y = 300 + r * 170
    o.append(f'<div{rise(r + 1)} style="position:absolute;left:96px;top:{y}px;width:440px;height:130px;display:flex;flex-direction:column;justify-content:center">'
             + p(f"font-size:30px;font-weight:700;color:{INK}", nm) + p(f"font-family:{MONO};font-size:22px;color:{GRAY}", ex) + '</div>')
    for k, (st_, c) in enumerate(STG):
        on = not (1 <= skip and k in range(2, 2 + skip - 1)) if False else (k == 0 or k == 1 or k >= 2 + (skip if skip else 0) - (0 if skip == 0 else 0))
        if skip == 0:
            on = True
        elif skip == 2:
            on = k in (0, 1, 3, 4)
        else:
            on = k in (0, 1, 4)
        cc = c.lstrip("#")
        bg = f"rgba({int(cc[0:2], 16)},{int(cc[2:4], 16)},{int(cc[4:6], 16)},0.85)" if on else "#ECEAE3"
        o.append(f'<div{rise(r + 1)}{DELAY(k * 60)} style="position:absolute;left:{GX + k * (GW + GG)}px;top:{y + 25}px;width:{GW}px;height:80px;border-radius:12px;background:{bg};display:flex;align-items:center;justify-content:center">'
                 + p(f"font-size:26px;font-weight:700;color:{'#FFFFFF' if on else '#A0A4AD'}", "다시 해요" if on else "건너뛰어요") + '</div>')
o.append(card(96, 830, 1728, p(f"font-size:28px;line-height:1.5;color:{INK}", "레이아웃을 다시 하면 그 뒤 단계도 모두 다시 해요. 그래서 많이 바꿀수록, 자주 바꿀수록 느려져요."), 4, left=LAYOUT))
W("redraw", o, "JS가 DOM이나 스타일을 바꾸면 브라우저는 3파트의 단계를 다시 해요. 다만 무엇을 바꿨느냐에 따라 다시 하는 범위가 달라요. 글자나 너비를 바꾸면 상자 크기가 달라질 수 있어서 레이아웃부터 다시 하고, 그 뒤의 페인트와 합성도 다시 해요. 색만 바꾸면 자리와 크기는 그대로라서 레이아웃은 건너뛰고 페인트부터 해요. transform으로 움직이거나 opacity로 투명도를 바꾸면 스타일 계산은 다시 하지만 레이아웃과 페인트는 건너뛰어요. 이미 칠한 겹을 옮겨서 합성만 하면 돼요. 레이아웃을 다시 할수록 일이 많아요. 그래서 화면을 많이, 자주 바꿀수록 느려지고, 이 문제가 다음 장으로 이어져요." + DRAW + " 단계 이름은 Chromium의 렌더링 단계를 따랐어요.")

# ---------- keeping many places in step ----------
o = [sec("sync")] + head(P4, "값 하나가 화면 세 곳에 보이면, 세 곳을 모두 손으로 고쳐야 해요")
SYNC = ["count = count + 1;", "", "badge.textContent = `장바구니 ${count}잔`;", "button.textContent = `주문 ${count}잔`;", "// total.textContent = … 을 빠뜨렸어요"]
es = Ed(96, 214, 900, SYNC, fname="main.js", fs=26, path="web-demo › main.js", lang="js", folder="web-demo")
o.append(es.html())
o.append(es.tint(1, 0, 1, JSC, 0.30))
o.append(es.tint(2, 2, 2, JSC, 0.22))
o.append(es.tint(3, 4, 1, ERR, 0.30))
VX = 1110
o.append(nbox(VX, 460, 300, 130, "count = 3", JSC, "값", 1, "s-val", fs=34))
PL = [("장바구니 3잔", JSC, 2), ("주문 3잔", JSC, 2), ("합계 9000원", ERR, 3)]
for k, (t, c, od) in enumerate(PL):
    y = 250 + k * 200
    o.append(arrow(VX + 310, 525, VX + 446, y + 48, c if c != ERR else GRAY, od, 4, 14, dash=(c == ERR)))
    o.append(nbox(VX + 460, y, 254, 96, t, c, None, od, fs=30, mono=False))
o.append(p(f"position:absolute;left:{VX + 460}px;top:{250 + 2 * 200 + 110}px;width:254px;text-align:center;font-size:26px;font-weight:700;color:{ERR}", "옛 값 그대로", fade(3)))
o.append(card(96, 830, 1728, p(f"font-size:29px;font-weight:700;line-height:1.5;color:{INK}", "값만 바꾸면 화면이 알아서 따라오면 좋겠어요. 그 생각에서 React가 나왔어요(번외 「왜 React인가」)."), 4, left=TREE))
o.append(card(96, 520, 900, p(f"font-size:26px;line-height:1.5;color:{INK}", "화면이 커질수록 같은 값을 보여 주는 곳이 늘고, 한 곳만 빠뜨려도 화면이 서로 어긋나요. 오류도 나지 않아서 찾기 어려워요."), 3, left=ERR))
W("sync", o, "4파트의 방식, 즉 값을 바꾼 뒤 DOM을 직접 찾아 고치는 방식은 작은 화면에서는 쉬워요. 그런데 화면이 커지면 같은 값이 여러 곳에 보여요. 잔 수가 위쪽 장바구니 배지, 주문 버튼, 아래 합계 세 곳에 나온다면, count를 바꿀 때마다 세 곳을 모두 찾아서 고쳐야 해요. 한 곳만 빠뜨려도 장바구니는 3잔인데 합계는 옛 값인 화면이 되고, 오류도 나지 않아서 알아채기 어려워요. 그래서 값만 바꾸면 화면이 알아서 따라오게 하자는 생각이 나왔고, 그게 React예요. React 9강에서 setQty만 부르면 화면이 바뀌던 것이 바로 그 방식이에요. 자세한 것은 번외 「왜 React인가」에서 봐요." + DRAW + " 코드는 원리를 보여 주려고 줄인 예시이고, 실행 화면이 아니에요.")

# =====================================================================================================================
# Part 5: history
# =====================================================================================================================
o = [sec("timeline")] + head(P5, "웹은 '누가 HTML을 만드나'를 바꿔 가며 지금에 왔어요")
TLY = 650
o.append(f'<div{WIPE(1)} style="position:absolute;left:96px;top:{TLY}px;width:1728px;height:8px;border-radius:4px;background:#C9CED8"></div>')
EV = [(1991, "첫 웹사이트", "파일을 그대로 주는 정적 HTML (CERN)", BL, 1), (1995, "PHP", "요청마다 서버가 HTML을 만들어요", SLATE, 2),
      (2005, "Ajax라는 이름", "Gmail(2004), 지도(2005): 새로고침 없이 일부만 바꿔요", OR, 3), (2013, "React 공개", "JS가 브라우저에서 화면 전체를 그려요 (SPA)", RC, 4),
      (2016, "Next.js", "React 화면을 서버에서 먼저 그려 보내요", GR, 5)]
for k, (yr, t, d, c, od) in enumerate(EV):
    x = 96 + 60 + (yr - 1991) / (2016 - 1991) * (1728 - 360)
    up = k % 2 == 0
    o.append(f'<div{fade(od)} style="position:absolute;left:{x - 14:.0f}px;top:{TLY - 10}px;width:28px;height:28px;border-radius:50%;background:{c};border:4px solid #F6F5F1"></div>')
    o.append(p(f"position:absolute;left:{x - 80:.0f}px;top:{TLY + (40 if up else -70)}px;width:160px;text-align:center;font-family:{MONO};font-size:34px;font-weight:700;color:{c}", str(yr), fade(od)))
    ty = TLY - 300 if up else TLY + 110
    o.append(f'<div{rise(od)} style="position:absolute;left:{min(max(x - 170, 96), 1824 - 340):.0f}px;top:{ty}px;width:340px;height:200px;border-top:6px solid {c};padding-top:16px;box-sizing:border-box">'
             + p(f"font-size:32px;font-weight:900;color:{INK}", t) + p(f"margin-top:8px;font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", d) + '</div>')
W("timeline", o, "웹의 역사를 'HTML을 누가 만드나'로 보면 흐름이 보여요. 1991년 8월 CERN의 팀 버너스리가 첫 웹사이트를 열었어요. 서버에 있는 HTML 파일을 그대로 주는 정적 사이트였어요. 1995년에는 PHP 같은 도구가 나와서, 요청이 올 때마다 서버가 코드를 실행해 HTML을 만들어 보냈어요. 2004년 Gmail과 2005년 구글 지도는 새로고침 없이 필요한 데이터만 받아 화면 일부를 바꿨고, 2005년 2월 제시 제임스 개럿이 이 방식에 Ajax라는 이름을 붙였어요. 2013년 5월 공개된 React는 화면 전체를 브라우저의 JS가 그리는 SPA를 널리 퍼뜨렸어요. 2016년 10월 나온 Next.js는 React 화면을 서버에서 먼저 그려 보내는 방식을 쉽게 만들었어요. 다음 장부터 세 가지 방식을 하나씩 봐요." + DRAW + " 연도는 각 프로젝트의 공식 발표와 기록을 확인했어요.")

# ---------- static ----------
o = [sec("static")] + head(P5, "정적 사이트: 서버는 저장된 파일을 그대로 줘요. 누구에게나 같아요")
t_sta = TT(96, 214, 900, [tcmd("curl_css", "~")] + rows(tl("curl_css")), fs=28, prompt=False, folder="~")
o.append(t_sta.html())
o.append(tag(96, 214 + t_sta.h + 50, "VS Code로 연 style.css와 한 글자도 같아요", HTMLC, 1, 28, lead=False))
DX = 1180
o.append(nbox(DX, 250, 300, 110, "손님 A", CLIENT, None, 2, fs=30, mono=False))
o.append(nbox(DX, 420, 300, 110, "손님 B", CLIENT, None, 2, fs=30, mono=False))
o.append(nbox(DX + 380, 330, 264, 120, "파일", SERVER, "style.css", 2, fs=30, mono=False))
o.append(arrow(DX + 376, 370, DX + 306, 305, RESP, 2, 4, 14))
o.append(arrow(DX + 376, 410, DX + 306, 475, RESP, 2, 4, 14))
o.append(tbl(DX, 600, 644, ["좋은 점", "막히는 점"], [["빠르고 단순해요", "사람마다 다른 화면을 못 만들어요"], ["서버가 코드를 안 돌려요", "글이 바뀌면 파일을 손으로 고쳐요"]], [300, 344], 3, fs=24, rowh=80))
W("static", o, "가장 처음의 방식, 정적 사이트예요. 서버는 디스크에 저장된 파일을 요청받은 그대로 줘요. curl로 style.css를 받으면 VS Code로 연 파일 내용과 한 글자도 다르지 않아요. 이 페이지의 index.html도 마찬가지였어요. 그래서 손님 A와 손님 B가 같은 주소를 열면 똑같은 파일을 받아요. 서버는 코드를 실행할 필요가 없어서 빠르고 단순해요. HTML과 CSS 6강에서 만든 프로필 페이지가 이런 사이트예요. 그런데 로그인한 사람마다 이름을 보여 주거나, 게시판 글이 새로 올라올 때마다 화면을 바꾸려면 파일을 미리 다 만들어 둘 수 없어요. 그 벽에서 서버 렌더링이 나왔어요." + REAL)

# ---------- server rendering ----------
SSR_L = open(os.path.join(HERE, "ssr", "server.py")).read().rstrip("\n").split("\n")
o = [sec("ssr")] + head(P5, "서버 렌더링: 요청이 올 때마다 서버 코드가 HTML을 새로 만들어요")
esr = Ed(96, 200, 1060, SSR_L, fname="server.py", fs=20, path="ssr-demo › server.py", lang="py", folder="ssr-demo", min_fs=17)
o.append(esr.html())
o.append(esr.tint(1, esr.find("now ="), 2, SERVER, 0.35))
o.append(p(f"position:absolute;left:{96 + 1060 - 600}px;top:{esr.top + esr.h + 10}px;width:600px;text-align:right;font-size:22px;font-weight:700;color:{GRAY}", "참고, 읽기만 · 백엔드 수업에서 배워요"))
t_ssr = TT(96, 790, 1100, [tcmd("ssr1")] + rows(tl("ssr1")) + [tcmd("ssr2")] + rows(tl("ssr2")), fs=24, prompt=False, folder="ssr-demo", attrs=rise(2))
o.append(t_ssr.html())
for k, key in enumerate(("ssr1", "ssr2")):
    tm = re.search(r"\d\d:\d\d:\d\d", RES["term"][key]["out"]).group(0)
    i = t_ssr.find(tm)
    o.append(t_ssr.boxw(3, i, tm, SERVER, pad=0))
o.append(tag(1230, 790 + t_ssr.h / 2, "같은 주소, 두 번 물으니 다른 HTML", SERVER, 3, 28, lead=False))
o.append(tbl(1230, 214, 594, ["좋은 점", "막히는 점"], [["사람마다, 때마다 다른 화면", "버튼 하나에도 페이지 전체를 다시 받아요"], ["첫 화면이 HTML에 다 있어요", "그때마다 하얗게 깜빡여요"]], [270, 324], 4, fs=24, rowh=96))
W("ssr", o, "서버 렌더링은 요청이 올 때마다 서버가 코드를 실행해서 HTML을 만들어 보내는 방식이에요. 왼쪽은 그 원리만 보여 주는 아주 작은 파이썬 서버예요. 아직 배우지 않은 코드라서 참고로 읽기만 해요. 요청이 오면 지금 시각을 구해서 HTML 글자에 넣고 응답으로 보내요. curl로 2초 간격을 두고 두 번 요청하면 같은 주소인데 시각이 다른 HTML이 와요. 파일이 아니라 그때 만든 답이기 때문이에요. 이 방식이면 로그인한 사람의 이름이나 새 글을 넣은 화면을 만들 수 있어요. 대신 장바구니 버튼 하나를 눌러도 서버에 새 페이지를 통째로 다시 받아야 해서, 화면이 하얗게 깜빡이고 느려요. 그 벽에서 Ajax와 SPA가 나왔어요." + REAL + " 서버는 uv run python server.py로 켰어요.")

# ---------- SPA ----------
o = [sec("spa")] + head(P5, "SPA: 서버는 거의 빈 HTML을 주고, 화면은 브라우저의 JS가 그려요")
SPAL = [l for l in tl("spa_curl") if not l[0][0].startswith(("    <script type=\"module\">import", "injectIntoGlobalHook", "window.$Refresh"))]
SPAL = [l for l in SPAL if "window.$Refresh" not in l[0][0] and "injectIntoGlobalHook" not in l[0][0] and "@vite/client" not in l[0][0] and "favicon" not in l[0][0] and "viewport" not in l[0][0] and "charset" not in l[0][0]]
t_spa = TT(96, 200, 860, [tcmd("spa_curl", "~")] + rows(SPAL), fs=23, prompt=False, folder="~")
o.append(t_spa.html())
i_root = t_spa.find('<div id="root"></div>')
o.append(t_spa.boxw(1, i_root, '<div id="root"></div>', ERR))
o.append(tag(t_spa.end(i_root) + 26, t_spa.cy(i_root), "비어 있어요", ERR, 1, 26))
spa_e = shot_json("spa")["eval"]
bs = Browser(1010, 200, 400, "spa", "localhost:5173", h_css=740, attrs=rise(2))
bn = Browser(1424, 200, 400, "spa_nojs", "localhost:5173", h_css=740, attrs=rise(3))
o.append(bs.html())
o.append(bn.html())
o.append(p(f"position:absolute;left:1010px;top:{200 + bs.h + 14}px;width:400px;font-size:24px;line-height:1.4;color:{JSC};font-weight:700", f"JS 켬 · #root 안 {spa_e['rootHTML']:,}글자", rise(2)))
o.append(p(f"position:absolute;left:1424px;top:{200 + bn.h + 14}px;width:400px;font-size:24px;line-height:1.4;color:{ERR};font-weight:700", "JS 끔 · 아무것도 없어요", rise(3)))
o.append(tbl(96, 200 + t_spa.h + 40, 860, ["좋은 점", "막히는 점"], [["처음 한 번 뒤로는 데이터만 받아 빨라요", "JS를 다 받기 전엔 첫 화면이 비어요"], ["앱처럼 깜빡임 없이 바뀌어요", "검색 엔진이 빈 HTML을 볼 수 있어요"]], [400, 460], 4, fs=24, rowh=82))
W("spa", o, "SPA(Single Page Application)는 서버가 거의 빈 HTML 한 장만 주고, 화면은 브라우저에서 JS가 그리는 방식이에요. React 1강부터 14강까지 만든 카페 앱이 그래요. curl로 그 개발 서버의 HTML을 받아 보면 body에 빈 div id root와 script 한 줄뿐이에요. 브라우저가 그 script를 받아 실행하면 React가 #root 안을 메뉴 카드로 채워요. Chromium에서 재 보니 #root 안에 1,856글자가 들어 있었어요. 같은 주소를 JS를 끈 브라우저로 열면 화면이 텅 비어요. 처음 한 번 JS를 받은 뒤로는 페이지를 새로 받지 않고 React 13강의 fetch로 데이터만 받아 일부를 바꾸니 빠르고 깜빡이지 않아요. 대신 JS를 다 받고 실행할 때까지 첫 화면이 비어 있고, 빈 HTML만 읽는 검색 엔진에는 내용이 안 보일 수 있어요." + REAL + " 개발 서버가 넣는 React 새로고침용 script 몇 줄과 meta 줄은 빼고 옮겼어요." + SHOT + " 오른쪽 화면은 Playwright에서 JavaScript를 끄고 연 실제 화면이에요.")

# ---------- comparison ----------
o = [sec("compare")] + head(P5, "세 방식은 'HTML을 누가, 언제 만드나'만 달라요")
o.append(tbl(96, 214, 1728, ["", "정적 사이트", "서버 렌더링", "SPA"],
             [["HTML을 만드는 곳", "미리 만든 파일", "서버 · 요청마다", "브라우저의 JS"], ["처음 받는 HTML", "내용이 다 있어요", "내용이 다 있어요", "거의 빈 껍데기"],
              ["페이지 안에서 바꾸기", "작은 곳은 JS로, 새 내용은 다른 파일로", "페이지 전체를 다시", "데이터만 받아 일부만"], ["JS를 끄면", "그대로 보여요", "그대로 보여요", "아무것도 안 보여요"],
              ["이 과정에서 본 예", "HTML과 CSS 6강 프로필 페이지", "번외 안의 작은 파이썬 서버", "React 1~14강 카페 앱"]],
             [380, 449, 449, 450], 1, fs=27, rowh=96, colors={1: HTMLC, 2: SERVER, 3: JSC}, hl={0: OR}))
o.append(card(96, 840, 1728, p(f"font-size:28px;line-height:1.5;color:{INK}", "요즘은 하나만 고르지 않아요. Next.js처럼 첫 화면은 서버에서 그려 보내고, 그 뒤로는 브라우저의 React가 이어받아 SPA처럼 움직이게 섞어 써요."), 2, left=GR))
W("compare", o, "세 방식을 나란히 놓으면 바뀐 것은 하나예요. HTML을 누가, 언제 만드느냐예요. 정적 사이트는 미리 만든 파일, 서버 렌더링은 요청마다 서버가, SPA는 브라우저의 JS가 만들어요. 그래서 처음 받는 HTML에 내용이 있느냐, 페이지 안에서 무언가를 바꿀 때 무엇을 다시 받느냐, JS를 끄면 어떻게 보이느냐가 달라져요. 정적 사이트도 19쪽처럼 JS로 그 자리의 글자를 바꿀 수 있어요. 파일에 없던 내용을 보여 주려면 다른 파일로 옮겨 가요. 요즘 서비스는 하나만 고르지 않고 섞어요. Next.js 같은 도구는 첫 화면을 서버에서 HTML로 그려 보내서 바로 보이게 하고, 그 뒤로는 브라우저의 React가 이어받아 SPA처럼 움직여요." + DRAW)

# ---------- why it changed ----------
o = [sec("walls")] + head(P5, "한 방식이 벽에 부딪히면 다음 방식이 나왔어요")
WL = [("정적", "같은 파일을 줘요", "사람마다 다른 화면이 안 돼요", HTMLC), ("서버 렌더링", "요청마다 HTML", "누를 때마다 전체를 다시 받아요", SERVER),
      ("Ajax · SPA", "JS가 화면을 그려요", "첫 화면이 늦고 HTML이 비어요", JSC), ("섞어 쓰기", "첫 화면은 서버, 그 뒤는 브라우저", "", GR)]
for k, (nm, how, wall, c) in enumerate(WL):
    x = 96 + k * 446
    o.append(f'<div{rise(1 + k * 2)} style="position:absolute;left:{x}px;top:250px;width:390px;height:250px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {c};padding:30px;display:flex;flex-direction:column;gap:14px">'
             + p(f"font-size:36px;font-weight:900;color:{c}", nm) + p(f"font-size:27px;line-height:1.45;color:{INK};word-break:keep-all", how) + '</div>')
    if wall:
        o.append(f'<div{rise(2 + k * 2)} style="position:absolute;left:{x}px;top:560px;width:390px;height:170px;box-sizing:border-box;border-radius:14px;background:#FBEDED;border-left:8px solid {ERR};padding:22px 24px">'
                 + p(f"font-size:22px;font-weight:900;color:{ERR}", "벽") + p(f"margin-top:6px;font-size:26px;line-height:1.4;color:{INK};word-break:keep-all", wall) + '</div>')
        o.append(arrow(x + 396, 645, x + 470, 510, ERR, 2 + k * 2, 4, 16, dash=True))
o.append(card(96, 800, 1728, p(f"font-size:28px;line-height:1.5;color:{INK}", "React는 SPA의 벽 가운데 '화면 여러 곳을 손으로 맞추기'(4파트)를 풀려고 나왔고, 지금은 서버와 섞어 쓰는 쪽으로 자랐어요."), 8, left=RC))
W("walls", o, "방식이 바뀐 까닭은 늘 앞 방식의 벽이었어요. 정적 사이트는 모두에게 같은 파일을 줘서, 사람마다 다른 화면을 만들 수 없었어요. 그래서 요청마다 HTML을 만드는 서버 렌더링이 나왔어요. 서버 렌더링은 버튼 하나만 눌러도 페이지 전체를 다시 받아 깜빡였어요. 그래서 데이터만 받아 JS로 일부만 바꾸는 Ajax가 나왔고, 그다음에 화면 전체를 JS가 그리는 SPA가 나왔어요. SPA는 JS를 다 받을 때까지 첫 화면이 비고, HTML이 비어 검색에 불리했어요. 그래서 지금은 첫 화면을 서버에서 그리고 그 뒤를 브라우저가 이어받는 식으로 섞어 써요. React는 그중 4파트에서 본 '화면 여러 곳을 손으로 맞추는 일'을 풀려고 나왔어요." + DRAW)

# ---------- recap ----------
o = [sec("recap")] + head("정리", "주소에서 화면까지, 한 줄씩")
RC_ = [["URL", "어디의(호스트, 포트) 무엇을(경로) 달라는지", "HTML과 CSS 3강 링크, 5강 폼"], ["DNS", "이름을 숫자 주소(IP)로 바꿔요", "localhost = 이 컴퓨터"],
       ["요청 · 응답", "글자로 된 편지. 첫 줄, 헤더, 빈 줄, 본문", "React 13강 fetch, curl"], ["상태 코드", "2 성공, 3 다른 데, 4 요청 잘못, 5 서버 잘못", "React 13강의 200과 304"],
       ["DOM · CSSOM", "HTML과 CSS를 나무와 표로", "자바스크립트 8강 querySelector, HTML과 CSS 7강 Styles"], ["레이아웃 · 페인트", "자리와 크기를 계산하고 픽셀을 칠해요", "HTML과 CSS 8강 박스 모델"],
       ["JS", "DOM을 바꾸면 브라우저가 다시 그려요", "자바스크립트 8강, 9강"], ["정적 · 서버 · SPA", "HTML을 누가, 언제 만드나", "HTML과 CSS 6강, React 1~14강"]]
o.append(tbl(96, 200, 1728, ["개념", "한 줄로", "과정에서 본 곳"], RC_, [380, 860, 488], 1, fs=26, rowh=84))
W("recap", o, "오늘 본 내용을 한 줄씩 모았어요. URL은 어디의 무엇을 달라는지 적은 주소예요. DNS는 이름을 숫자 주소로 바꿔요. 요청과 응답은 첫 줄, 헤더, 빈 줄, 본문으로 된 글자예요. 상태 코드의 첫 숫자로 결과를 알 수 있어요. 브라우저는 HTML과 CSS를 DOM과 CSSOM으로 만들고, 렌더 트리, 레이아웃, 페인트를 거쳐 화면을 그려요. JS는 DOM을 바꾸고, 그리는 일은 브라우저가 해요. 정적, 서버 렌더링, SPA는 HTML을 누가 언제 만드느냐의 차이예요. 다음 번외 「왜 React인가」에서는 4파트의 벽, 화면 여러 곳을 손으로 맞추는 일을 React가 어떻게 푸는지 봐요.")

# ---------- glossary ----------
o = [sec("glossary")] + head("정리", "용어 한 장")
GL = [("클라이언트", "먼저 묻는 쪽 (브라우저)"), ("서버", "기다렸다가 답하는 쪽"), ("URL", "프로토콜 · 호스트 · 포트 · 경로"), ("DNS", "이름을 IP로 바꾸는 전화번호부"),
      ("IP 주소", "컴퓨터의 숫자 주소"), ("포트", "한 컴퓨터 안의 문 번호"), ("HTTP", "요청과 응답을 주고받는 규칙"), ("HTTPS", "그 글자를 잠가 보내는 HTTP"),
      ("메서드", "GET, POST처럼 할 일"), ("헤더", "이름: 값 모양의 덧붙임 정보"), ("상태 코드", "200, 304, 404, 500"), ("DOM", "HTML로 만든 나무"),
      ("CSSOM", "CSS 규칙을 정리한 표"), ("렌더 트리", "보일 것만 모은 나무"), ("레이아웃", "자리와 크기 계산"), ("페인트", "픽셀로 칠하기"),
      ("서버 렌더링", "요청마다 서버가 HTML을 만듦"), ("SPA", "브라우저의 JS가 화면을 그림")]
for k, (t, d) in enumerate(GL):
    col, row = k // 9, k % 9
    x, y = 96 + col * 884, 200 + row * 82
    o.append(f'<div{rise(1)}{DELAY(row * 40)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:70px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             + p(f"width:230px;flex:none;font-size:29px;font-weight:900;color:{INK}", t) + p(f"font-size:27px;color:{SUB};white-space:nowrap", d) + '</div>')
W("glossary", o, "오늘 나온 용어를 한 장에 모았어요. 막히면 이 장으로 돌아와서 뜻을 확인하세요. 왼쪽은 요청과 응답, 오른쪽은 브라우저가 그리는 과정과 웹의 방식이에요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", OR, "질문에서 시작", "why", "big"), ("Globe", REQ, "요청과 응답 (HTTP)", "url", "https"), ("Activity", PAINT, "브라우저가 화면을 그리는 과정", "crp", "order"),
         ("Code", JSC, "JS가 화면을 바꾸는 원리", "js", "sync"), ("Clock", SERVER, "정적 사이트에서 SPA까지", "timeline", "walls")]
SECTIONS.clear()
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "질문에서 시작", "start": "why"}
SECTIONS["p2"] = {"description": "요청과 응답", "start": "url"}
SECTIONS["p3"] = {"description": "브라우저가 그리는 과정", "start": "crp"}
SECTIONS["p4"] = {"description": "JS가 화면을 바꾸는 원리", "start": "js"}
SECTIONS["p5"] = {"description": "정적 사이트에서 SPA까지", "start": "timeline"}
SECTIONS["wrap"] = {"description": "정리", "start": "recap"}
want = ["cover", "toc", "why", "big", "url", "dns", "cs", "req", "res", "status", "method", "https", "crp", "dom", "cssom", "layout", "paint", "order",
        "js", "redraw", "sync", "timeline", "static", "ssr", "spa", "compare", "walls", "recap", "glossary"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    y = 220 + i * 136
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:116px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:930px;font-size:28px;color:{SUB}">{page.get("recap", 0)}–{page.get("glossary", 0)}쪽은 정리와 용어 한 장이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 Enter를 누른 뒤 0.06초 동안의 일을 질문으로 나누고 전체 지도를 봐요. 2파트는 주소, DNS, 요청과 응답 글자, 상태 코드, HTTPS예요. 3파트는 브라우저가 HTML과 CSS를 DOM, CSSOM, 렌더 트리, 레이아웃, 페인트로 바꾸는 과정이에요. 4파트는 JS가 DOM을 바꿔 화면을 바꾸는 원리와, 그 방식이 커지면 생기는 어려움이에요. 5파트는 정적 사이트, 서버 렌더링, SPA로 바뀐 역사와 까닭이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-09T12:00:00Z"}, "lists": "js", "title": "웹은 어떻게 동작하는가", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
