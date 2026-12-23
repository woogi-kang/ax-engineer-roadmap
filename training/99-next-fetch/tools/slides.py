# Slides of deck 99, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. React 13강, 14강과 비교", "5. 오류와 함정", "6. 실제 상황"
OV = {"min_issue-overlay": (16, 193, 1104, 990), "e_rel": (16, 193, 1104, 920), "e_noawait": (16, 193, 1104, 1160),
      "e_async_client-overlay": (16, 193, 1104, 760), "noerr404-overlay": (16, 193, 1104, 735)}
MSG_Y = 414   # y (screenshot px) of the red message line in every overlay


def ovl(x, y, w, shot, attrs=""):
    """The dev overlay card of a shot. Returns (html, height, scale)."""
    c = OV[shot]
    h_, hh = shot_img(x, y, w, shot, c, attrs)
    return h_, hh, w / (c[2] - c[0])


def srcview(x, y, w, lines, url, attrs="", fs=22, hl=None, order=None):
    """The browser's view-source page, light. hl: (line index, word, color) marked on its step."""
    lh = fs * 1.6
    rows = []
    for k, l in enumerate(lines):
        t = e(l).replace(" ", "&#160;")
        t = re.sub(r"(&lt;/?)([a-z0-9]+)", lambda m: m.group(1) + f'<span style="color:#881280">{m.group(2)}</span>', t)
        t = re.sub(r'(class)=(&quot;|")(…)(&quot;|")', r'<span style="color:#994500">\1</span>=<span style="color:#1A1AA6">"…"</span>', t)
        if hl and hl[0] == k:
            col = hl[2].lstrip("#")
            rgba = f"rgba({int(col[0:2], 16)},{int(col[2:4], 16)},{int(col[4:6], 16)},0.30)"
            t = t.replace(hl[1], f'<span{MARK(order)} style="background:{rgba};border-radius:4px;box-shadow:0 0 0 3px {hl[2]}">{hl[1]}</span>', 1)
        rows.append(p(f"height:{lh:.0f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:#1F1F1F", t))
    h = int(BAR + 24 + len(lines) * lh + 20)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap", e(url))
            + f'</div><div style="padding:24px 26px 0 26px">' + "".join(rows) + '</div></div>'), h


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 6강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">서버에서<br>데이터 가져오기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">메뉴는 Next 서버가 받아 오고<br>브라우저는 다 그린 화면을 받아요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("파이썬 서버", "#B9A6F2", ":8000 · menus.json"), ("Next 서버", "#7FA6F2", "page.tsx · await fetch"), ("브라우저", "#5BC48A", "메뉴 4장이 든 화면")]):
    cov.append(nbox(CX, 170 + k * 260, 520, 140, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
for k in range(2):
    cov.append(arrow(CX + 260, 170 + k * 260 + 150, CX + 260, 170 + (k + 1) * 260 - 10, "#E79A2C", 3 + k, 5, 20))
W("cover", cov, "오늘은 Next.js에서 서버 데이터를 받아 화면에 그려요. React 13강에서는 브라우저가 파이썬 서버에 메뉴를 달라고 했고, React 14강에서 기다리는 화면과 실패한 화면을 직접 만들었어요. Next에서는 page.tsx가 서버에서 돌아서, 메뉴를 받아 오는 일을 Next 서버가 맡아요. 브라우저는 메뉴가 다 들어간 화면을 받아요. 4강에서 본 loading.tsx와 error.tsx가 기다림과 실패를 맡는 것도 실제 서버로 확인해요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "React 14강의 MenuList를 그대로 옮겼더니 메뉴를 못 받아요")
ew = ed("old", "components/MenuList.tsx", a=12, b=30, left=96, top=196, w=1020, fs=23)
o.append(ew.html())
i_f = ew.find("await fetch")
o.append(ew.lsp(1, i_f, bar=FETC))
o.append(tag(ew.left + 40, ew.top + ew.h + 40, "React 14강과 같은 코드: 'use client', useEffect, fetch, try / catch", SUB, 1, 26, lead=False))
bo = Browser(1224, 196, 600, "old", url="localhost:3000/menu", h_css=222)
o.append(bo.html())
o.append(box(2, *bo.rect(pr("old", "메뉴를"), 12), ERRC, 5, 12))
rows = [("error", next(c["text"] for c in SH["old"]["console"] if c["text"].startswith("Access to fetch")), ""), ("error", "TypeError: Failed to fetch", "MenuList.tsx:22")]
o.append(nconsole(1224, 196 + bo.h + 30, 600, rows, 17, rise(3)))
o.append(card(1224, 850, 600, 130, p(f"font-size:28px;font-weight:700;line-height:1.45;color:{INK}", "React 14강은 Vite proxy가 넘겨 줬어요.<br>Next 개발 서버에는 그 설정이 없어요"), 4, ERRC))
W("why", o, "React 14강에서 완성한 MenuList를 Next 프로젝트에 그대로 옮겼어요. 'use client'를 붙이고, useEffect 안에서 파이썬 서버 주소로 fetch해요. 화면에는 메뉴를 불러오지 못했어요만 떠요. Console을 열면 CORS 오류가 보여요. 페이지는 localhost:3000이고 파이썬 서버는 localhost:8000이라서 브라우저가 다른 출처로 보고 막은 거예요. React 14강에서는 Vite의 proxy가 /api 요청을 파이썬 서버로 넘겨 줘서 이 문제가 없었어요. Next 개발 서버에는 그 설정이 없어요. 설정을 찾아 넣기 전에, Next에서는 받아 오는 자리 자체를 바꿀 수 있다는 것부터 봐요." + PRET + SHOT + CONS)

o = [sec("why2")] + head(P1, "막히지 않더라도, 처음 받은 HTML에는 메뉴가 없어요")
OLD_SRC = ['<main class="p-10">', '  <h1 class="…">메뉴</h1>', '  <div class="mt-6 space-y-3">', '    <p class="…">메뉴를 불러오는 중이에요…</p>', '  </div>', '</main>']
NEW_SRC = ['<main class="p-10">', '  <h1 class="…">메뉴</h1>', '  <div class="mt-6 space-y-3">', '    <div class="…">', '      <h2 class="…"><a …>아메리카노</a></h2>', '      <p class="…">4500<!-- -->원</p>', '      …', '    </div>', '    <div class="…">', '      …']
s1, h1_ = srcview(96, 250, 840, OLD_SRC, "view-source:localhost:3000/menu", fs=25, hl=(3, "메뉴를&#160;불러오는&#160;중이에요…", LOADC), order=1)
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "React 14강 방식 ('use client' + useEffect)"))
o.append(s1)
o.append(p(f"position:absolute;left:96px;top:{250 + h1_ + 26}px;width:840px;font-size:28px;font-weight:700;line-height:1.45;color:{INK}", f'Ctrl+F 아메리카노: <span style="color:{ERRC}">{SH["old"]["sourceHits"]}개</span>', fade(1)))
o.append(p(f"position:absolute;left:96px;top:{250 + h1_ + 76}px;width:840px;font-size:26px;line-height:1.5;color:{SUB}", "메뉴는 브라우저가 JS를 받아 다시 서버에 물은 뒤에야 생겨요", fade(2)))
s2, h2_ = srcview(984, 250, 840, NEW_SRC, "view-source:localhost:3000/menu", fs=25, hl=(4, "아메리카노", BRW), order=3, attrs=rise(3))
o.append(p(f"position:absolute;left:984px;top:196px;font-size:30px;font-weight:900;color:{NXS}", "오늘 만들 방식 (서버에서 받기)", rise(3)))
o.append(s2)
o.append(p(f"position:absolute;left:984px;top:{250 + h2_ + 26}px;width:840px;font-size:28px;font-weight:700;color:{INK}", f'Ctrl+F 아메리카노: <span style="color:{BRW}">{SH["min"]["sourceHits"]}개</span>', fade(4)))
W("why2", o, "CORS를 풀어도 남는 문제가 있어요. 왼쪽은 React 14강 방식 페이지에서 Ctrl+U로 연 소스예요. 서버가 보낸 HTML에는 메뉴를 불러오는 중이에요 한 줄뿐이고, 아메리카노를 찾으면 0개예요. 메뉴는 브라우저가 JS를 받아 실행하고, 다시 서버에 물어서 답을 받은 뒤에야 생겨요. 오른쪽은 오늘 만들 방식이에요. 처음 받은 HTML에 메뉴 카드가 이미 들어 있어요. 검색 엔진이나 느린 휴대폰도 받자마자 메뉴를 봐요. 소스는 실제 소스에서 class 값만 …로 줄였어요. 오른쪽에 2개인 것은 HTML 한 번, React가 쓰는 데이터 한 번이에요.")

# big picture: the request travels; the 93 way drawn as a dashed ghost
o = [sec("big")] + head(P1, "브라우저는 Next에 한 번 묻고, 메뉴는 Next 서버가 받아 와요")
NY, NH, NW = 400, 180, 420
nodes = [(96, "브라우저", "localhost:3000/menu", BRW), (750, "Next 서버", "app/menu/page.tsx", NXS), (1404, "파이썬 서버", "localhost:8000", PYC)]
for x, t_, s_, c in nodes:
    o.append(nbox(x, NY, NW, NH, t_, c, s_, None, fs=36))
# 93 ghost: browser straight to Python over the top
o.append(f'<svg{fade(1)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M{96 + NW // 2},{NY - 8} C{96 + NW // 2},230 {1404 + NW // 2},230 {1404 + NW // 2},{NY - 8}" fill="none" stroke="{GRAY}" stroke-width="4" stroke-dasharray="12 10"/></svg>')
o.append(label(960, 272, "React 14강 방식: 브라우저가 직접 물어요 · CORS에 막혀요", GRAY, 1, 24, mono=False))
A1, A2 = NY + 60, NY + 120
o.append(arrow(96 + NW + 8, A1, 750 - 8, A1, BRW, 2, 5, 20))
o.append(arrow(750 + NW + 8, A1, 1404 - 8, A1, FETC, 3, 5, 20))
o.append(arrow(1404 - 8, A2, 750 + NW + 8, A2, PYC, 4, 5, 20, dash=True))
o.append(arrow(750 - 8, A2, 96 + NW + 8, A2, NXS, 5, 5, 20, dash=True))
for k, (x, y, t, c, od) in enumerate([(96 + NW + 117, A1 - 34, "① GET /menu", BRW, 2), (750 + NW + 117, A1 - 34, "② fetch", FETC, 3), (750 + NW + 117, A2 + 36, "③ 메뉴 4개 JSON", PYC, 4), (96 + NW + 117, A2 + 36, "④ 다 그린 HTML", NXS, 5)]):
    o.append(label(x, y, t, c, od, 22))
o.append(svgpath("big-p1", f"M{96 + NW + 60},{A1} L{750 - 70},{A1}"))
o.append(svgpath("big-p2", f"M{750 + NW + 60},{A1} L{1404 - 80},{A1}"))
o.append(svgpath("big-p3", f"M{1404 - 60},{A2} L{750 + NW + 80},{A2}"))
o.append(svgpath("big-p4", f"M{750 - 60},{A2} L{96 + NW + 80},{A2}"))
o.append(dot(750 - 70, A1, "요청", BRW, PATH(2, "big-p1", 1100), 18))
o.append(dot(1404 - 80, A1, "fetch", FETC, PATH(3, "big-p2", 1100), 18))
o.append(dot(750 + NW + 80, A2, "JSON", PYC, PATH(4, "big-p3", 1100), 18))
o.append(dot(96 + NW + 80, A2, "HTML", NXS, PATH(5, "big-p4", 1100), 18))
o.append(p(f"position:absolute;left:96px;top:{NY + NH + 40}px;width:{NW}px;text-align:center;font-size:26px;font-weight:700;line-height:1.45;color:{BRW}", "받자마자 메뉴가 보여요<br>요청은 하나, 출처도 하나", fade(5)))
o.append(p(f"position:absolute;left:750px;top:{NY + NH + 40}px;width:{NW}px;text-align:center;font-size:26px;font-weight:700;line-height:1.45;color:{NXS}", "서버끼리 묻는 거라<br>CORS가 없어요", fade(3)))
o.append(p(f"position:absolute;left:1404px;top:{NY + NH + 40}px;width:{NW}px;text-align:center;font-size:26px;font-weight:700;line-height:1.45;color:{PYC}", "React 13강의 서버 그대로<br><span style=\"font-family:'JetBrains Mono',monospace;font-size:21px;white-space:nowrap\">uv run python -m http.server 8000</span>", fade(4)))
o.append(caption(800, "Next에서 기본으로 만드는 컴포넌트는 서버 컴포넌트예요(5강). 그래서 fetch도 서버에서 해요", 6, SUB, 28))
W("big", o, "오늘의 큰 그림이에요. 점선은 React 14강 방식이에요. 브라우저가 파이썬 서버에 직접 물어서 CORS에 막혔어요. 오늘은 이렇게 해요. 첫째, 브라우저가 Next 서버에 /menu 페이지를 달라고 해요. 둘째, Next 서버가 page.tsx를 실행하다가 fetch로 파이썬 서버에 메뉴를 물어요. 셋째, 파이썬 서버가 menus.json을 돌려줘요. 넷째, Next 서버가 메뉴를 넣어 다 그린 HTML을 브라우저에 보내요. 브라우저는 3000번 하나에만 물으니 CORS가 없고, 서버끼리 묻는 요청에는 CORS 검사가 없어요. 5강에서 본 것처럼 'use client'가 없는 컴포넌트는 서버 컴포넌트라서 이렇게 할 수 있어요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "4강의 getMenus() 한 줄을 fetch 두 줄로 바꿔요")
A97 = [tok("i1", S("ctl", "import") + " " + S("fn", "MenuCard") + " " + S("ctl", "from") + " " + S("str", '"@/components/MenuCard"')) + ";",
       tok("i3", S("ctl", "import") + " " + S("fn", "Notice") + " " + S("ctl", "from") + " " + S("str", '"@/components/Notice"')) + ";",
       tok("i2", S("ctl", "import") + " { " + S("fn", "getMenus") + " } " + S("ctl", "from") + " " + S("str", '"@/data/menus"')) + ";",
       "",
       tok("fn", S("ctl", "export") + " " + S("ctl", "default") + " " + S("kw", "async") + " " + S("kw", "function") + " " + S("fn", "MenuPage") + "() {"),
       "  " + tok("c1", S("kw", "const") + " " + S("var", "list") + " = " + S("ctl", "await") + " " + S("fn", "getMenus") + "();"),
       "", "  " + tok("ret", S("ctl", "return") + " (") + "…"]
A99 = [tok("i1", S("ctl", "import") + " " + S("fn", "MenuCard") + " " + S("ctl", "from") + " " + S("str", '"@/components/MenuCard"')) + ";",
       tok("i3", S("ctl", "import") + " " + S("fn", "Notice") + " " + S("ctl", "from") + " " + S("str", '"@/components/Notice"')) + ";",
       tok("i2b", S("ctl", "import") + " " + S("ctl", "type") + " { " + S("cls", "Menu") + " } " + S("ctl", "from") + " " + S("str", '"@/data/menus"')) + ";",
       "",
       tok("fn", S("ctl", "export") + " " + S("ctl", "default") + " " + S("kw", "async") + " " + S("kw", "function") + " " + S("fn", "MenuPage") + "() {"),
       "  " + tok("c2", f'<span{MARK(2)} style="background:rgba(178,106,0,.35);border-radius:6px">' + S("kw", "const") + " " + S("var", "res") + " = " + S("ctl", "await") + " " + S("fn", "fetch") + "(" + S("str", '"http://localhost:8000/api/menus.json"') + ")</span>;"),
       "  " + tok("c3", f'<span{MARK(3)} style="background:rgba(31,138,76,.35);border-radius:6px">' + S("kw", "const") + " " + S("var", "menus") + ": " + S("cls", "Menu") + "[] = " + S("ctl", "await") + " " + S("var", "res") + "." + S("fn", "json") + "()</span>;"),
       "", "  " + tok("ret", S("ctl", "return") + " (") + "…"]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "5강까지의 모양: 4강의 연습용 getMenus()", ' data-pdf="hide"'))
c97, h97, cy97 = code_card(96, 250, 1160, A97, 26, ' id="m97"' + MORPH_FROM(), title="page.tsx", path="next-cafe › app › menu › page.tsx")
o.append(c97)
c99, h99, cy99 = code_card(96, 250, 1160, A99, 26, MORPH(1, "m97"), title="page.tsx", path="next-cafe › app › menu › page.tsx")
o.append(c99)
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{FETC};background:#F6F5F1;padding-right:500px", "오늘: 파이썬 서버에서 진짜로 받기", fade(1)))
o.append(tag(1300, cy99(5), "응답이 올 때까지 기다려요", FETC, 2, 26))
o.append(tag(1300, cy99(6), "JSON을 꺼내요 (React 13강과 같아요)", GR, 3, 26))
o.append(tag(1300, cy99(4), "async 함수라서 await를 써요", NXS, 4, 26))
o.append(caption(250 + h99 + 40, "useEffect도, useState도, proxy도 없어요. 받은 menus로 바로 그려요", 4))
o.append(note(96, 250 + h99 + 100, 1728, "가장 작게 보려고 4강의 loading.tsx와 error.tsx는 잠깐 치워 두고 page.tsx 하나로 돌려요. 다시 넣는 장면은 곧 나와요.", SUB, 26, fade(4)))
o.append(why("page는 서버에서 돌아서 브라우저 대신 Next가 받아 와요. 화면이 그려질 때 이미 메뉴가 있어요", 5))
W("min1", o, "5강까지 만든 page.tsx는 4강의 getMenus를 기다렸어요. getMenus는 2초 뒤에 배열을 돌려주는 연습용 함수였어요. 이제 진짜 서버에서 받아요. 넘기면 getMenus 한 줄이 두 줄로 바뀌어요. 첫 줄은 React 13강에서 쓴 주소 그대로 fetch하고 답이 올 때까지 기다려요. 둘째 줄은 응답에서 JSON을 꺼내요. res.json()도 기다려야 해서 await를 붙여요. 함수에 이미 async가 있어서 await를 바로 쓸 수 있어요. React 13강과 14강에 있던 useEffect, useState, Vite proxy가 하나도 없어요. 가장 작은 모양을 보려고 loading.tsx와 error.tsx는 잠깐 지워 두고 실행해요." + PRET)

o = [sec("min2")] + head(P2, "저장하고 새로고침하면 메뉴 4장이 나와요")
bm = Browser(96, 196, 560, "min", h_css=720)
o.append(bm.html())
o.append(box(1, *bm.rect([x["rect"] for x in dom("min")["a"] if x["text"] == "아메리카노"][0], 6), BRW, 4, 8))
RX = 800
o.append(sat_label(RX, 196, "브라우저가 보낸 요청 (Network 탭)", BRW, fade(2), 26))
req = "".join(f'<div style="display:flex;flex-direction:row;gap:30px;padding:12px 22px;border-bottom:1px solid #E8EAED">' + p(f"flex:1;font-family:{MONO};font-size:22px;color:#1F1F1F", e(r.replace("http://", ""))) + p(f"font-family:{MONO};font-size:22px;color:#5F6368", "200 · document") + '</div>' for r in SH["min"]["requests"])
o.append(f'<div{rise(2)} style="position:absolute;left:{RX}px;top:244px;width:1024px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE">{req}</div>')
o.append(tag(RX, 336, "localhost:8000에는 묻지 않았어요", BRW, 2, 24, lead=False))
t1, th1, tl1 = term(RX, 390, 1024, [("cmd", "npm run dev"), ("dim", "…"), ("out", SH["min_load"]["dev"].split("\n")[0])], 22, "next-cafe · npm run dev", fade(3))
o.append(t1)
t2, th2, tl2 = term(RX, 390 + th1 + 30, 1024, [("cmd", "uv run python -m http.server 8000")] + py_lines("min", 1), 22, "cafe-server · 파이썬 서버", fade(4))
o.append(t2)
o.append(box(4, RX + 20, tl2(1) - 18, 1000, 36, PYC, 4, 8))
o.append(caption(390 + th1 + 30 + th2 + 30, "파이썬 서버에 물은 쪽은 Next 서버예요", 5, PYC, 28, RX, 1024))
W("min2", o, "저장하고 localhost:3000/menu를 새로고침하면 메뉴 네 장이 나와요. 4500원도 파이썬 서버의 menus.json에서 온 값이에요. 개발자 도구 Network 탭에서 브라우저가 보낸 요청을 보면 /menu 하나뿐이에요. 8000번에는 묻지 않았어요. 그런데 파이썬 서버 터미널에는 GET /api/menus.json 줄이 찍혀요. 페이지를 만들던 Next 서버가 물어본 거예요. 그래서 CORS도 proxy도 필요 없어요. Network 탭에는 개발 서버가 쓰는 JS 파일도 보이는데 여기서는 페이지 요청만 남겼어요." + SHOT + TERM)

o = [sec("min3")] + head(P2, "화면은 나오는데, 왼쪽 아래에 1 Issue가 떠요")
oh, ohh, osc = ovl(96, 196, 1000, "min_issue-overlay")
o.append(oh)
o.append(spot(2, 96 + (62 - 16) * osc - 8, 196 + (MSG_Y - 193 - 26) * osc, 830 * osc + 16, 54 * osc + 30, pad=6))
o.append(spot_off(3))
bh, bhh = shot_img(1180, 196, 460, "min_issue", (30, 1686, 336, 1766))
o.append(bh.replace("<img", "<img" + rise(1), 1))
o.append(tag(1180, 196 + bhh + 40, "누르면 왼쪽 창이 열려요", SUB, 1, 26, lead=False))
o.append(card(1180, 420, 644, 290, p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK}", "fetch가 끝나야 페이지를<br>보낼 수 있다는 안내예요")
         + p(f"margin-top:14px;font-size:26px;line-height:1.6;color:{SUB}", "고치는 길 1: 기다리는 화면 주기<br>고치는 길 2: 결과 저장하기 (use cache)"), 3, LOADC))
o.append(caption(760, "1번이 4강에서 만든 loading.tsx예요", 4, LOADC, 30, 1180, 644))
W("min3", o, "메뉴는 잘 나오는데 개발 서버가 왼쪽 아래에 1 Issue를 띄워요. 눌러 보면 Next.js encountered uncached data during prerendering이라고 해요. create-next-app의 권장 설정에는 Cache Components가 켜져 있어요. 이 설정에서는 페이지를 미리 만들어 두려다가 fetch를 만나면, 답이 올 때까지 페이지 전체가 멈춘다고 알려 줘요. 개발 서버에서는 화면이 나오지만, 이대로 npm run build를 치면 이 페이지에서 멈춰요. 고치는 길은 두 가지예요. 하나는 기다리는 동안 보여 줄 화면을 주는 것이고, 다른 하나는 결과를 저장해 두는 'use cache'예요. 저장해 두기는 오늘 다루지 않아요. 첫 번째 길이 4강에서 만든 loading.tsx예요." + OVL + SHOT)

o = [sec("min4")] + head(P2, "4강의 loading.tsx를 다시 넣으면 기다리는 동안 안내가 떠요")
ex, eys, exh = explorer(96, 196, 420, [(0, "app", "open"), (1, "menu", "open"), (2, "error.tsx", "tsx"), (2, "loading.tsx", "tsx", LOADC), (2, "page.tsx", "tsx"), (1, "layout.tsx", "tsx"), (1, "page.tsx", "tsx")], 24)
o.append(ex)
el = ed("min_load", "app/menu/loading.tsx", left=96, top=196 + exh + 30, w=420, fs=17, path="")
o.append(el.html())
TX = 600
b1 = Browser(TX, 196, 560, "min_load_slow_1000", h_css=430)
b2 = Browser(TX + 640, 196, 560, "min_load_slow_4200", h_css=430)
o.append(b1.html())
o.append(b2.html().replace("<div style=\"position:absolute", "<div" + rise(3) + " style=\"position:absolute", 1))
TY = 196 + b1.h + 70
o.append(f'<div style="position:absolute;left:{TX}px;top:{TY}px;width:1200px;height:20px;border-radius:10px;background:#E7E3DA"></div>')
o.append(f'<div{WIPE(2)} style="position:absolute;left:{TX}px;top:{TY}px;width:{1200 * 3 / 4.2:.0f}px;height:20px;border-radius:10px;background:{LOADC}"></div>')
for sec_ in range(5):
    x = TX + sec_ * 1200 / 4.2
    o.append(p(f"position:absolute;left:{x - 40:.0f}px;top:{TY + 32}px;width:80px;text-align:center;font-family:{MONO};font-size:22px;color:{SUB}", f"{sec_}초"))
o.append(p(f"position:absolute;left:{TX + 1200 / 4.2 - 60:.0f}px;top:{TY - 44}px;font-size:24px;font-weight:700;color:{LOADC}", "1초: loading.tsx", fade(1)))
o.append(p(f"position:absolute;left:{TX + 640}px;top:{TY - 44}px;font-size:24px;font-weight:700;color:{BRW}", "3초 뒤 답이 오면 page.tsx", fade(3)))
o.append(caption(TY + 100, "1 Issue도 사라져요. 파일만 두면 Next가 page를 Suspense로 감싸 줘요(4강)", 4, INK, 28, TX, 1224))
W("min4", o, "치워 두었던 4강의 loading.tsx를 다시 넣었어요. 무엇이 바뀌는지 잘 보이게 파이썬 서버가 3초 늦게 답하게 해 두고 새로고침했어요. 1초에는 메뉴를 불러오는 중이에요가 떠 있고, 답이 온 뒤에는 메뉴 카드가 나와요. 4강에서 본 것처럼 loading.tsx를 두면 Next가 page를 Suspense로 감싸서, 기다리는 동안 loading.tsx를 먼저 보내요. 1 Issue 안내도 사라져요. React 14강에서는 loading state와 finally로 직접 만들었던 일이에요. 느린 서버는 이 덱을 만들 때 연습용 서버로 요청마다 3초씩 늦게 답하게 해서 찍었어요." + SHOT)

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("p3log")] + head(P3, "page 안의 console.log는 브라우저가 아니라 터미널에 찍혀요")
eg = ed("log", a=4, b=9, left=96, top=196, w=1250, fs=26)
o.append(eg.html())
o.append(eg.lsp(1, eg.find("console.log"), bar=NXS))
tl, tlh, tlf = term(96, 196 + eg.h + 40, 1250, [("cmd", "npm run dev"), ("dim", "…")] + [("ok" if "받았어요" in l else "dim", l) for l in SH["log"]["dev"].rstrip("\n").split("\n")], 24, "next-cafe · npm run dev", rise(2))
o.append(tl)
o.append(box(2, 116, tlf(2) - 20, 520, 40, NXS, 4, 8))
o.append(tag(660, tlf(2), "page.tsx가 서버에서 돌았다는 표시", NXS, 2, 26))
o.append(sat_label(1420, 196, "브라우저 Console (개발 중에만)", GRAY, fade(3), 24))
o.append(nconsole(1420, 240, 404, [("server", "메뉴 4 개를 받았어요", "")], 21, rise(3)))
o.append(note(1420, 400, 404, "Next가 개발 중에만 옮겨 보여 줘요. 회색 Server 표시가 붙어요.", SUB, 24, fade(3)))
W("p3log", o, "page.tsx 안에 console.log를 하나 넣어 봐요. 받은 메뉴 수를 찍어요. 새로고침하면 npm run dev를 켠 터미널에 메뉴 4 개를 받았어요가 찍혀요. 브라우저가 아니라 서버에서 page를 실행했다는 표시예요. 개발 중에는 Next가 같은 줄을 브라우저 Console에도 옮겨 보여 주는데, 앞에 회색 Server 표시가 붙어요. 5강에서 서버 컴포넌트와 클라이언트 컴포넌트를 나눌 때와 같은 규칙이에요." + PRET + TERM + CONS)

o = [sec("p3fresh")] + head(P3, "menus.json을 고치고 새로고침하면 바로 새 값이 나와요")
jc, jh, jl = code_card(96, 250, 720, [S("punc", "["), "  { " + S("str", '"id"') + ": " + S("num", "1") + ", " + S("str", '"name"') + ": " + S("str", '"아메리카노"') + ",",
                                      "    " + S("str", '"price"') + ": " + f'<span{MARK(1)} style="background:rgba(178,106,0,.35);border-radius:6px">' + S("num", "4300") + "</span>, " + S("str", '"soldOut"') + ": " + S("kw", "false") + " },", "  …", S("punc", "]")], 24, title="menus.json", lang="{ }", path="cafe-server › api")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{PYC}", "① 파이썬 서버의 파일을 고쳐요"))
o.append(jc)
o.append(tag(96, 250 + jh + 40, "4500 → 4300, 저장", FETC, 1, 26, lead=False))
CW_ = 440
cA, hA = shot_img(900, 250, CW_, "min", (60, 452, 1060, 786))
cB, hB = shot_img(900 + CW_ + 44, 250, CW_, "final_price", (60, 452, 1060, 786), rise(2))
o.append(p(f"position:absolute;left:900px;top:196px;font-size:28px;font-weight:900;color:{GRAY}", "고치기 전"))
o.append(cA)
o.append(p(f"position:absolute;left:{900 + CW_ + 44}px;top:196px;font-size:28px;font-weight:900;color:{BRW}", "② 새로고침", rise(2)))
o.append(cB)
o.append(ring(3, 900 + CW_ + 44 + 18, 250 + 54, 76, 28, BRW))
o.append(card(96, 640, 1728, 190, p(f"font-size:30px;font-weight:700;line-height:1.5;color:{INK}", "Next 16의 fetch는 결과를 저장해 두지 않아요. 페이지를 열 때마다 서버에 다시 물어요.")
         + p(f"margin-top:12px;font-size:26px;line-height:1.5;color:{SUB}", "Next 14까지는 기본으로 저장해 둬서 새 값이 안 나오는 일이 있었어요. 옛 글을 볼 때 버전을 확인해요.<br>자주 안 바뀌는 데이터를 저장해 두는 'use cache'는 다음에 배워요."), 4, NXS))
W("p3fresh", o, "파이썬 서버의 menus.json에서 아메리카노 값을 4300으로 바꾸고 저장해요. 브라우저에서 새로고침만 하면 4300원이 나와요. Next 16에서 fetch는 결과를 저장해 두지 않고, 페이지를 열 때마다 서버에 다시 물어요. Next 14까지는 기본으로 결과를 저장해 둬서 값을 바꿔도 옛 값이 나오는 일이 있었어요. 인터넷의 옛 글을 따라 할 때는 버전을 꼭 확인해요. 자주 바뀌지 않는 데이터를 저장해 두는 'use cache'는 이번 범위가 아니에요. 공식 문서 기준은 Next.js 16.5.1이에요." + SHOT)

o = [sec("p3susp")] + head(P3, "loading.tsx는 화면 전체를, Suspense는 감싼 곳만 바꿔요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{LOADC}", "loading.tsx (4강)"))
ba = Browser(96, 250, 560, "min_load_slow_1000", h_css=300)
o.append(ba.html())
o.append(tag(96, 250 + ba.h + 40, "제목과 공지까지 안 보여요", LOADC, 1, 26, lead=False))
o.append(p(f"position:absolute;left:740px;top:196px;font-size:30px;font-weight:900;color:{NXS}", "&lt;Suspense&gt; 직접 쓰기", rise(2)))
bs = Browser(740, 250, 560, "susp_slow_1000", h_css=300)
o.append(bs.html().replace("<div style=\"position:absolute", "<div" + rise(2) + " style=\"position:absolute", 1))
_h = SH["susp_slow"]["times"]["1000"]["h1"][0]["rect"]
o.append(ring(3, *bs.rect([_h[0], _h[1], 84, _h[3]], 8), NXS))
o.append(tag(740, 250 + bs.h + 40, "제목과 공지는 바로, 목록 자리만 기다려요", NXS, 3, 26, lead=False))
es = ed("susp", left=1380, top=196, w=444, fs=17, a=6, b=18, path="")
o.append(es.html().replace("<div style=\"position:absolute", "<div" + rise(2) + " style=\"position:absolute", 1))
o.append(tag(1380, es.top + es.h + 40, "fetch는 MenuList로 옮겨요", SUB, 2, 22, lead=False, w=444))
o.append(caption(760, "처음에는 loading.tsx면 충분해요. 일부만 기다리게 하고 싶을 때 Suspense를 써요", 4, INK, 28))
o.append(why("Suspense는 기다릴 컴포넌트만 감싸서 나머지 화면을 먼저 보내요", 4))
W("p3susp", o, "둘 다 3초 늦은 서버로 1초에 찍었어요. 왼쪽은 loading.tsx예요. page 전체가 loading.tsx로 바뀌어서 layout의 메뉴 막대만 남고 page의 제목과 공지도 안 보여요. 오른쪽은 page에서 fetch하는 코드를 MenuList 컴포넌트로 옮기고 Suspense로 감싼 모양이에요. fallback에 기다리는 동안 보여 줄 화면을 넣어요. 제목과 공지는 바로 보이고, 목록 자리만 기다려요. loading.tsx도 속에서는 Next가 Suspense로 감싸 주는 거예요. 처음에는 loading.tsx면 충분하고, 화면 일부만 기다리게 하고 싶을 때 Suspense를 직접 써요. 따라 해 봤으면 page를 되돌리고 MenuList.tsx는 지워요. 다음 강의는 이 파일 없이 이어져요." + PRET + SHOT)

o = [sec("p3off")] + head(P3, "파이썬 서버를 끄면 4강의 error.tsx가 떠요")
bf = Browser(96, 196, 560, "final_off", h_css=210)
o.append(bf.html())
o.append(box(1, *bf.rect((24, 84, 512, 116), 6), ERRC, 5, 12))
br_ = Browser(96, 196 + bf.h + 120, 560, "final_off_retry", h_css=250)
o.append(br_.html().replace("<div style=\"position:absolute", "<div" + rise(4) + " style=\"position:absolute", 1))
o.append(arrow(376, 196 + bf.h + 14, 376, 196 + bf.h + 106, BRW, 4, 5, 18))
o.append(label(560, 196 + bf.h + 60, "서버를 켜고 다시 시도", BRW, 4, 22, mono=False))
DL = [l for l in SH["final_off"]["dev"].split("\n")[:5]]
td, tdh, tdl = term(740, 196, 1084, [("err", DL[0]), ("dim", DL[1]), ("err", DL[2])] + [("dim", "      …")], 22, "next-cafe · npm run dev", rise(2))
o.append(td)
o.append(tag(740, 196 + tdh + 40, "ECONNREFUSED: 8000번에 연결하지 못했어요 (서버 꺼짐)", ERRC, 2, 26, lead=False))
ee = ed("final", "app/menu/error.tsx", left=740, top=196 + tdh + 100, w=1084, fs=20, a=0, b=14)
o.append(ee.html().replace("<div style=\"position:absolute", "<div" + rise(3) + " style=\"position:absolute", 1))
o.append(ee.under(3, ee.find("{ retry }"), "retry", ERRC))
W("p3off", o, "파이썬 서버를 Ctrl+C로 끄고 새로고침해요. page의 fetch가 실패해서 오류가 나고, 4강에서 만든 error.tsx가 메뉴를 불러오지 못했어요를 보여 줘요. npm run dev 터미널에는 fetch failed와 ECONNREFUSED가 찍혀요. 8000번에 연결하지 못했다는 뜻이에요. React 14강에서는 try, catch, error state로 직접 만들었던 화면이에요. 파이썬 서버를 다시 켜고 다시 시도를 누르면 retry가 page를 다시 실행해서 메뉴가 나와요. 개발 중에는 왼쪽 아래 Issue 표시도 함께 떠요." + SHOT + TERM + PRET)

o = [sec("p3ok")] + head(P3, "404도 실패로 보내려면 res.ok를 확인하고 throw해요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "res.ok 확인 없이 (주소를 menu.json으로 틀림)"))
nh, nhh, nsc = ovl(96, 250, 820, "noerr404-overlay")
o.append(nh)
o.append(underline(1, 96 + 60 * nsc, 96 + 760 * nsc, 250 + (MSG_Y - 193 + 18) * nsc, ERRC, 5))
o.append(tag(96, 250 + nhh + 40, "404 페이지(HTML)를 JSON으로 읽다 실패했어요", ERRC, 1, 26, lead=False))
o.append(note(96, 250 + nhh + 90, 820, "원인(404)이 메시지에 없어서 찾기 어려워요", SUB, 26, fade(1)))
o.append(p(f"position:absolute;left:1000px;top:196px;font-size:30px;font-weight:900;color:{ERRC}", "res.ok 확인 뒤 throw (자바스크립트 10강, React 14강)", rise(2)))
ek = ed("final404", a=5, b=10, left=1000, top=250, w=824, fs=21)
o.append(ek.html().replace("<div style=\"position:absolute", "<div" + rise(2) + " style=\"position:absolute", 1))
o.append(ek.tint(2, 1, 3, ERRC, 0.25))
ct, cth, ctl = term(1000, 250 + ek.h + 40, 824, [("err", SH["final404"]["dev"].split("\n")[0]), ("dim", SH["final404"]["dev"].split("\n")[1])], 21, "next-cafe · npm run dev", rise(3))
o.append(ct)
o.append(tag(1000, 250 + ek.h + 40 + cth + 40, "화면은 같은 error.tsx, 원인은 한눈에 보여요", ERRC, 3, 26, lead=False))
W("p3ok", o, "fetch는 서버가 404나 500으로 답해도 실패로 치지 않아요. React 14강에서 본 것과 같아요. 주소를 menu.json으로 틀리게 적으면 파이썬 서버는 404 안내 페이지를 HTML로 돌려줘요. res.ok를 확인하지 않으면 그 HTML을 JSON으로 읽다가 Unexpected token 오류가 나요. error.tsx는 뜨지만 메시지만 보고는 원인을 알기 어려워요. 오른쪽처럼 res.ok가 false면 자바스크립트 10강에서 배운 throw new Error로 내가 고른 문장을 던져요. 화면은 같은 error.tsx이지만 터미널에 메뉴 서버 응답 오류: 404가 찍혀서 원인이 바로 보여요." + OVL + PRET + TERM)
