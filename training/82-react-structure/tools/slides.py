# Slides of deck 82, part 1 and 2. Run through gen.py, which defines the helpers.

SC = R["scen"]
NEXT_TS, NEXT_TW, NEXT_COMP = "4강", "5강", "6강"

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2C94C;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 3강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">프로젝트 구조<br>이해하기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">index.html은 거의 비어 있는데<br>화면은 어디서 올까요</p>']
CX = 1240
for k, (nm, c, sub) in enumerate([("index.html", "#F08A4B", "빈 자리 #root"), ("main.tsx", "#7FA6F0", "App을 #root에 그려요"), ("App.tsx", "#5BC0DE", "화면에 나올 내용")]):
    y = 230 + k * 210
    cov.append(f'<div{rise(2)}{DELAY(k * 120)} style="position:absolute;left:{CX}px;top:{y}px;width:470px;height:140px;box-sizing:border-box;border-radius:16px;background:#2B3242;border:3px solid {c};display:flex;flex-direction:column;justify-content:center;padding:0 30px">'
               + p(f"font-family:{MONO};font-size:36px;font-weight:700;color:{c}", nm) + p("margin-top:6px;font-size:24px;color:#BFC6D4", sub) + '</div>')
    if k < 2:
        cov.append(f'<svg{WIPE(2)}{DELAY(k * 120 + 200)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><g fill="none" stroke="#8B93A5" stroke-width="4" stroke-linecap="round"><path d="M{CX + 235},{y + 148} L{CX + 235},{y + 202}"/><path d="M{CX + 223},{y + 190} L{CX + 235},{y + 202} L{CX + 247},{y + 190}"/></g></svg>')
W("cover", cov, "오늘은 2강에서 만든 my-cafe 프로젝트의 파일을 하나씩 열어 읽어요. 수업에서 Vite로 React 프로젝트를 만들고 나면 파일이 열 개 넘게 생겨요. 무엇을 고쳐야 화면이 바뀌는지, 나머지 파일은 무슨 일을 하는지 오늘 지도로 정리해요. 오른쪽 세 파일이 오늘의 주인공이에요. index.html에서 시작해 main.tsx를 거쳐 App.tsx까지, 화면이 만들어지는 길을 따라가요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: where does the screen come from
# =====================================================================================================================
P1 = "1. 화면은 어디서 오나요"
idx = src("index.html")
o = [sec("why")] + head(P1, "화면에 보이는 글자가 index.html에는 없어요")
ew = ed("index.html", idx, 96, 196, 860, fs=27)
o.append(ew.html())
BX, BW = 1010, 814
h1r = rect_of("base", "h1", "Get started")
y0 = max(0, h1r[1] - 260)
b = Browser(BX, 196, BW, SC["base"]["shot"], "localhost:5173", h_css=470, y0=y0, tid="why-b")
o.append(b.html())
o.append(box(1, *b.rect(h1r, 10), APPC, 5, 10))
o.append(tag(BX, b.top + b.h + 44, "2강에서 처음 본 화면에는 Get started가 있어요", APPC, 1, 28, lead=False))
li = 9
o.append(ew.ringw(2, li, "    ", '<div id="root"></div>', RED, 6))
o.append(tag(ew.left, ew.top + ew.h + 44, "파일의 body에는 빈 div 하나뿐이에요", RED, 2, 28, lead=False))
o.append(caption("App.tsx에 적은 글자가 어떤 길을 지나 이 화면에 나올까요?", 960, 3))
W("why", o, "지난 강의에서 App.tsx의 Get started를 우리 카페로 바꾸니 화면의 큰 글씨가 바뀌었어요. 오른쪽 그림은 바꾸기 전, 2강에서 처음 띄운 화면이에요. HTML과 CSS 1강부터 6강까지 배운 대로라면 화면의 글자는 index.html에 있어야 해요. 그런데 열어 보면 body 안에는 id가 root인 빈 div 하나와 script 한 줄뿐이에요. 제목도, 버튼도, 그림도 없어요. App.tsx에 적은 글자가 어떤 길을 지나 화면에 나왔을까요? 오늘은 이 질문에 답하면서 프로젝트의 파일을 하나씩 읽어요." + TPL + SHOT, ("p1", "화면은 어디서 오나요"))

# source vs Elements
o = [sec("source")] + head(P1, "소스 보기는 비어 있고, Elements에는 화면 내용이 다 있어요")
raw = R["raw"].rstrip("\n").split("\n")
# a light 'view-source' pane
SX, SY, SW = 96, 200, 860
lh_ = 30
rows = []
inj = [i for i, l in enumerate(raw) if "react-refresh" in l or "RefreshReg" in l or "RefreshSig" in l or "injectIntoGlobalHook(window)" in l or "@vite/client" in l or l.strip() == "<script type=\"module\">import { injectIntoGlobalHook } from \"/@react-refresh\";"]
inj_a, inj_b = min(inj), max(inj)
for i, l in enumerate(raw):
    col = "#80868B" if inj_a <= i <= inj_b else C_INK
    mc_ = int((SW - 66 - 20) / tw("m", 19))
    l = l if len(l) <= mc_ else l[:mc_ - 1] + "…"
    rows.append(p(f"position:absolute;left:66px;top:{64 + i * lh_}px;font-family:{MONO};font-size:19px;line-height:{lh_}px;white-space:pre;color:{col}", e(l) if l else "&#160;"))
    rows.append(p(f"position:absolute;left:0;top:{64 + i * lh_}px;width:48px;text-align:right;font-family:{MONO};font-size:16px;line-height:{lh_}px;color:#9AA0A6", str(i + 1)))
SH = 64 + len(raw) * lh_ + 16
o.append(f'<div id="vsrc" style="position:absolute;left:{SX}px;top:{SY}px;width:{SW}px;height:{SH}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
         + f'<div style="height:50px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;align-items:center;padding:0 22px">' + p(f"font-family:{SANS};font-size:20px;color:#3C4043", "view-source:localhost:5173") + '</div>'
         + "".join(rows) + '</div>')
ri = next(i for i, l in enumerate(raw) if 'id="root"' in l)
o.append(tint(1, SX + 60, SY + 64 + ri * lh_, SW - 80, lh_, RED, 0.16))
o.append(tag(SX + 420, SY + 64 + ri * lh_ + lh_ / 2, "여전히 비어 있어요", RED, 1, 24))
o.append(tag(SX + 440, SY + 64 + (inj_a + 1) * lh_ + lh_ / 2, "회색 줄은 개발 서버가 끼워 넣은 줄", GRAY, 1, 22))
o.append(sat_label(SX, SY - 38, "소스 보기 Ctrl+U (Mac Cmd+Option+U)", SUB))
dom_ = parse_dom(SC["base"]["root"])
sect = dom_["kids"][0]
els_l = el_lines(dom_, maxdepth=3)
# keep it short: show root > section#center (open) and the rest collapsed
els_l = [l for l in els_l if l[0] <= 3]
els_l = els_l[:int((900 - SY - DT_TAB - 30) / (21 * 1.55))]
els = Els(1010, SY, 814, els_l, fs=21, attrs=rise(2), tid="els")
hi = next(i for i, (_, h_, n) in enumerate(els_l) if n is not None and n.get("tag") == "h1")
els.marks, els.mark_order = {hi: APPC}, 3
o.append(sat_label(1010, SY - 38, "개발자 도구 F12 > Elements", SUB, rise(2)))
o.append(els.html())
o.append(caption("소스는 서버가 보낸 파일 그대로, Elements는 JS가 채운 지금의 DOM이에요. 자바스크립트 8강에서 본 차이와 같아요.", 960, 4))
W("source", o, "브라우저에서 이 페이지의 소스 보기를 열어 봐요. 서버가 보낸 HTML이 그대로 나와요. 회색 줄은 개발 서버가 자동으로 끼워 넣은 줄이에요. 여기서도 div id=\"root\"는 비어 있어요. 이번에는 F12로 개발자 도구를 열고 Elements 탭을 봐요. 같은 div 안에 section, h1, 버튼이 가득 들어 있어요. Get started도 여기 있어요. 자바스크립트 8강에서 배운 그대로예요. 소스 보기는 파일, Elements는 JS가 바꾼 지금의 DOM이에요. 그러니 누군가 JS로 #root를 채웠다는 뜻이에요. 그 JS가 어디 있는지 따라가 봐요." + " 소스 보기 칸은 개발 서버가 보낸 HTML을 그대로 옮겼고, Elements 칸은 페이지가 열린 뒤 Chromium에 있던 DOM을 그대로 그린 그림이에요(깊은 칸은 접어서 보여 줘요).")

# big picture
o = [sec("big")] + head(P1, "index.html이 main.tsx를 부르고, main.tsx가 App을 #root에 그려요")
FY, FW, FH = 220, 470, 170
xs = [96, 726, 1356]
info = [("index.html", WEB, "빈 자리 #root를 두고<br>main.tsx를 불러요"), ("src/main.tsx", MAINC, "#root를 찾아<br>App을 그려 넣어요"), ("src/App.tsx", APPC, "화면에 나올 내용을<br>적어 둬요")]
for k, (nm, c, sub) in enumerate(info):
    o.append(filebox(xs[k], FY, FW, FH, nm, c, sub, attrs=rise(1 + k), tid=f"bf{k}"))
o.append(arrow(xs[0] + FW + 14, FY + FH / 2, xs[1] - 14, FY + FH / 2, WEB, 2, 5, wipe=True))
o.append(tag(xs[0] + FW + 20, FY + FH / 2 - 34, "script", WEB, 2, 22, lead=False, mono=True))
o.append(arrow(xs[1] + FW + 14, FY + FH / 2, xs[2] - 14, FY + FH / 2, MAINC, 3, 5, wipe=True))
o.append(tag(xs[1] + FW + 20, FY + FH / 2 - 34, "import", MAINC, 3, 22, lead=False, mono=True))
# Vite strip
VY = FY + FH + 54
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{VY}px;width:1730px;height:76px;box-sizing:border-box;border-radius:14px;background:#FFF3DF;border:3px dashed {VITE};display:flex;align-items:center;gap:22px;padding:0 30px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{VITE};white-space:nowrap", "npm run dev (Vite)")
         + p(f"font-size:26px;color:{INK};white-space:nowrap", "브라우저가 못 읽는 .tsx를 JS로 바꿔서 건네요") + '</div>')
# browser DOM and screen
DY = VY + 120
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:{DY}px;width:820px;height:{960 - DY - 30}px;box-sizing:border-box;border-radius:16px;background:#F1EEFA;border:3px solid {DOMC};padding:22px 30px">'
         + p(f"font-size:26px;font-weight:900;color:{DOMC}", "브라우저의 DOM") + '</div>')
for k, (t, d) in enumerate([('div id="root"', 0), ("section id=\"center\"", 1), ("h1  Get started", 2), ("button  Count is 0", 2)]):
    o.append(chip(136 + d * 56, DY + 76 + k * 58, e(t), DOMC if k == 0 else APPC, fly(6, "bf2") if k == 1 else (rise(6) + DELAY(k * 60) if k else rise(5)), 22, tid="dom-sec" if k == 1 else None))
sb = Browser(1000, DY, 826, SC["base"]["shot"], "localhost:5173", h_css=(960 - DY - 30 - BAR) / (826 / VW), y0=y0 + 140, attrs=rise(7))
o.append(sb.html())
o.append(arrow(930, DY + 120, 990, DY + 120, DOMC, 7, 5))
o.append(caption("오늘은 이 길을 파일 순서대로 따라가요.", 960, 7))
W("big", o, "답부터 그림 한 장으로 봐요. 브라우저는 index.html을 받아요. index.html에는 빈 자리 #root와, main.tsx를 부르는 script 한 줄이 있어요. main.tsx는 #root를 찾아서 그 안에 App을 그려 넣어요. App은 App.tsx에 적혀 있고, 화면에 나올 내용이 모두 여기 있어요. 그래서 Get started는 App.tsx에 있어요. 가운데 점선 띠는 npm run dev로 켠 Vite 개발 서버예요. 브라우저는 .tsx 파일을 바로 읽지 못해서, Vite가 중간에서 브라우저가 읽는 JS로 바꿔 건네요. 자바스크립트 8강에서는 우리가 main.js에 createElement와 append를 적어 DOM을 채웠어요. 오늘은 React가 그 일을 대신해요." + SHOT)

# folder map
o = [sec("map")] + head(P1, "폴더 지도: 고치는 곳은 거의 src예요")
TREE = [("node_modules", 0, "dir", "nm"), ("public", 0, "dir", "pub"), ("favicon.svg", 1, "f", "pub"), ("icons.svg", 1, "f", "pub"),
        ("src", 0, "dir", "src"), ("assets", 1, "dir", "src"), ("hero.png", 2, "f", "src"), ("react.svg", 2, "f", "src"), ("vite.svg", 2, "f", "src"),
        ("App.css", 1, "f", "src"), ("App.tsx", 1, "f", "src"), ("index.css", 1, "f", "src"), ("main.tsx", 1, "f", "src"),
        (".gitignore", 0, "f", "cfg"), (".oxlintrc.json", 0, "f", "cfg"), ("index.html", 0, "f", "idx"), ("package-lock.json", 0, "f", "cfg"), ("package.json", 0, "f", "cfg"),
        ("README.md", 0, "f", "cfg"), ("tsconfig.app.json", 0, "f", "cfg"), ("tsconfig.json", 0, "f", "cfg"), ("tsconfig.node.json", 0, "f", "cfg"), ("vite.config.ts", 0, "f", "cfg")]
TX0, TY0, TLH, TFS = 140, 240, 31, 22
TW_ = 540
o.append(f'<div style="position:absolute;left:96px;top:{TY0 - 50}px;width:{TW_}px;height:{len(TREE) * TLH + 76}px;background:#181818;border-radius:14px"></div>')
o.append(p(f"position:absolute;left:{TX0 - 20}px;top:{TY0 - 40}px;font-family:{SANS};font-size:18px;font-weight:700;color:#BBBBBB;letter-spacing:1px", "MY-CAFE"))
GC = {"nm": "#8B8B8B", "pub": PUB, "src": APPC, "cfg": CFG, "idx": WEB}
for i, (nm, d, kind, g) in enumerate(TREE):
    y = TY0 + i * TLH
    col = "#8B8B8B" if g == "nm" else "#CCCCCC"
    mark = "›&#160;" if kind == "dir" and g == "nm" else ("⌄&#160;" if kind == "dir" else "&#160;&#160;")
    o.append(p(f"position:absolute;left:{TX0 + d * 26}px;top:{y}px;font-family:{MONO};font-size:{TFS}px;line-height:{TLH}px;white-space:pre;color:{col}", mark + e(nm)))
groups = [("idx", "index.html", "첫 페이지, 빈 자리 #root", 1), ("src", "src", "우리가 고치는 코드와 그림", 2), ("pub", "public", "이름 그대로 쓰는 파일", 3), ("cfg", "설정 파일 9개", "처음엔 그대로 둬요", 4), ("nm", "node_modules", "npm install이 받은 패키지, 열지 않아요", 5)]
LX = 96 + TW_ + 60
for g, title, sub, od in groups:
    ids = [i for i, t in enumerate(TREE) if t[3] == g]
    a_, b_ = min(ids), max(ids)
    c = GC[g] if g != "nm" else GRAY
    if g == "cfg":
        segs = [(13, 14), (16, 22)]
    else:
        segs = [(a_, b_)]
    for s0, s1 in segs:
        o.append(tint(od, 104, TY0 + s0 * TLH, TW_ - 16, (s1 - s0 + 1) * TLH, c, 0.30))
    cy = TY0 + (segs[0][0] + (segs[-1][1] - segs[0][0] + 1) / 2) * TLH
    o.append(f'<svg{fade(od)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{96 + TW_ + 8},{cy} L{LX - 10},{cy}" stroke="{c}" stroke-width="3" fill="none"/><circle cx="{LX - 10}" cy="{cy}" r="5" fill="{c}"/></svg>')
    o.append(p(f"position:absolute;left:{LX + 6}px;top:{cy - 24}px;font-size:30px;font-weight:900;color:{c};white-space:nowrap", e(title) + f'<span style="margin-left:22px;font-size:26px;font-weight:400;color:{SUB}">{e(sub)}</span>', fade(od)))
W("map", o, "VS Code 왼쪽 탐색기에 보이는 my-cafe 폴더 전체예요. 파일이 많아 보여도 다섯 덩어리예요. index.html은 첫 페이지예요. src는 우리가 고치는 코드와 그림이 들어 있는 곳이고, 수업에서 고치는 파일은 거의 여기 있어요. public은 이름을 바꾸지 않고 그대로 내보내는 파일이에요. 회색은 설정 파일이에요. Vite, TypeScript, 코드 검사, Git이 읽는 파일이라 처음엔 그대로 둬요. node_modules는 npm install이 받은 패키지 폴더예요. 1강에서 본 것처럼 열어 볼 일도, GitHub에 올릴 일도 없어요. 순서는 VS Code 탐색기처럼 폴더 먼저, 그다음 파일을 이름순으로 두었어요." + " 파일 목록은 create-vite 9.4.0으로 만들고 npm install까지 한 실제 폴더예요.")

# smallest
o = [sec("smallest")] + head(P1, "App.tsx를 다섯 줄로 바꾸면 화면이 통째로 바뀌어요")
hello = R["hello"]
eh = ed("src/App.tsx", hello, 96, 200, 860, fs=34)
o.append(eh.html())
o.append(eh.lsp(1, 1, 1, APPC))
hm = term_lines(R["term"]["hmr"])
th, thtml = term(96, eh.top + eh.h + 40, 860, hm, 21, cmd=None, attrs=rise(2))
o.append(thtml)
o.append(tag(96, eh.top + eh.h + 40 + th + 34, "저장하자마자 Vite가 바뀐 파일만 보냈어요", VITE, 2, 24, lead=False))
hb = Browser(1010, 200, 814, SC["hello"]["shot"], "localhost:5173", h_css=330)
o.append(f'<div{rise(2)}>' + hb.html() + '</div>')
o.append(box(3, *hb.rect(SC["hello"]["rects"][0], 10), APPC, 5, 10))
o.append(tag(1010, hb.top + hb.h + 44, "새로고침 없이 바로 바뀌어요", APPC, 3, 28, lead=False))
o.append(why("화면 내용은 App.tsx 한 곳에 모여 있어서, 이 파일만 고치면 화면이 바뀌어요.", 4))
W("smallest", o, "가장 짧게 확인해 봐요. App.tsx를 열어 내용을 모두 지우고 이 다섯 줄만 남겨요. return 뒤에 h1 태그로 우리 카페라고 적었어요. 저장하면 터미널에 hmr update /src/App.tsx 한 줄이 찍혀요. Vite가 바뀐 파일만 브라우저에 다시 보냈다는 뜻이에요. 브라우저를 보면 그림과 버튼은 사라지고 우리 카페만 남았어요. 새로고침을 누르지 않았는데 바뀌었어요. 2강에서 글자 하나 바꿔 본 그 장면이에요. 화면에 나오는 내용은 모두 App.tsx에서 왔다는 게 확인됐어요. 글자가 위쪽 가운데에 놓인 건 index.css의 모양 때문이고, 뒤에서 봐요." + " 저장 전 템플릿 파일은 작은따옴표에 세미콜론이 없지만, 저장할 때 Prettier가 정리해서 큰따옴표와 세미콜론이 붙을 수 있어요. 뜻은 같아요." + TERMN + SHOT)

# =====================================================================================================================
# Part 2: index.html → main.tsx → App.tsx
# =====================================================================================================================
P2 = "2. index.html → main.tsx → App.tsx"
o = [sec("index")] + head(P2, "index.html은 빈 자리를 두고 main.tsx를 불러요", WEB)
ei = ed("index.html", idx, 96, 196, 1000, fs=29)
o.append(ei.html())
o.append(ei.lsp(1, 9, 1, WEB))
o.append(tag(ei.end(9) + 24, ei.cy(9), "React가 화면을 채울 빈 자리", WEB, 1, 26))
o.append(ei.lsp(2, 10, 1, MAINC))
o.append(ei.under(2, 10, '    <script type="module" src="', "/src/main.tsx", MAINC))
o.append(tag(ei.left, ei.top + ei.h + 40, "11줄: script가 /src/main.tsx를 불러요", MAINC, 2, 26, lead=False))
o.append(lspot_off(3))
o.append(ei.ringw(3, 6, "    <", "title", GR, 4))
o.append(tag(ei.end(6) + 24, ei.cy(6), "탭 이름은 여기서 바꿔요", GR, 3, 26))
# 74 comparison satellite
old = ["<ul id=\"menu\">", "  <li>아메리카노 4500원</li>", "  …", "</ul>", '<script src="main.js"></script>']
CX74 = 1150
o.append(sat_label(CX74, 560, "자바스크립트 8강 index.html의 body 끝", GRAY, rise(4)))
o.append(f'<div{rise(4)} style="position:absolute;left:{CX74}px;top:600px;width:674px;padding:22px 28px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE}">'
         + "".join(p(f"font-family:{MONO};font-size:24px;line-height:1.6;white-space:pre;color:{INK}", e(l)) for l in old) + '</div>')
o.append(tag(CX74, 880, "자바스크립트 8강은 목록을 HTML에 적고 JS가 고쳤어요", GRAY, 4, 24, lead=False))
o.append(why('type="module"은 import를 쓰는 JS라는 표시예요. main.tsx가 다른 파일을 가져와야 해서 붙여요.', 5))
W("index", o, "길의 시작인 index.html이에요. HTML과 CSS 1강에서 본 뼈대와 같아요. 다른 점은 body예요. 첫째, id가 root인 빈 div가 있어요. React가 화면을 그려 넣을 자리예요. 둘째, script 태그가 /src/main.tsx를 불러요. 자바스크립트 8강에서 body 끝에 main.js를 불러온 것과 같은 자리예요. type=\"module\"은 이 파일이 import로 다른 파일을 가져오는 JS라는 표시예요. 자바스크립트 8강에서는 목록을 HTML에 적어 두고 JS가 고쳤지만, 이번에는 HTML에 아무것도 적지 않고 JS가 처음부터 채워요. index.html에서 고칠 일은 많지 않아요. 탭에 보이는 title과 lang 정도예요. 실제 상황에서 다시 고쳐 봐요." + TPL)

# main.tsx
mt = src("src/main.tsx")
o = [sec("main")] + head(P2, "main.tsx는 #root를 찾아 App을 그려 넣어요", MAINC)
em = ed("src/main.tsx", mt, 96, 200, 1060, fs=30)
o.append(em.html())
TXL = em.left + em.w + 40
labels = [(1, 0, 2, "React 도구 두 개를 가져와요", MAINC), (2, 2, 1, "페이지 전체 CSS를 붙여요", CSSC), (3, 3, 1, "App.tsx의 App을 가져와요", APPC),
          (4, 5, 1, "#root를 찾아서 그 자리에", DOMC), (5, 6, 3, "App을 그려 넣어요", APPC)]
for od, i, n, t, c in labels:
    o.append(em.lsp(od, i, n, c))
    o.append(tag(TXL, em.cy(i) + (n - 1) * em.fs * em.lh / 2, t, c, od, 27, lead=True, w=1824 - TXL))
o.append(lspot_off(6))
gi = mt.split("\n")[5]
o.append(em.under(6, 5, gi[:gi.index("document")], "document.getElementById('root')", DOMC))
o.append(em.ringw(6, 5, gi[:gi.index("!)")], "!", RED, 3))
o.append(note(96, em.top + em.h + 40, 1060, "<b>getElementById('root')</b>는 자바스크립트 8강의 querySelector('#root')와 같은 일을 해요. <b>!</b>는 \"꼭 있어요\"라고 TypeScript에 알리는 표시예요(4강).", SUB, 26, rise(6)))
o.append(note(96, em.top + em.h + 140, 1060, "<b>StrictMode</b>는 개발할 때만 실수를 더 꼼꼼히 알려 주는 상자예요. 화면에는 안 보여요.", SUB, 26, rise(7)))
W("main", o, "두 번째 파일 main.tsx예요. 열 줄이 전부예요. 1, 2줄은 react와 react-dom에서 도구를 가져와요. 1강에서 npm install로 받은 패키지예요. 3줄은 페이지 전체에 쓰는 index.css를 붙여요. 4줄은 옆 파일 App.tsx에서 App을 가져와요. 6줄이 중요해요. document.getElementById('root')로 index.html의 빈 div를 찾아요. 자바스크립트 8강의 querySelector('#root')와 같은 일이에요. 끝의 느낌표는 그 div가 꼭 있다고 TypeScript에 알려 주는 표시이고, 4강에서 다시 봐요. createRoot로 그 자리를 React에 맡기고, render로 App을 그려 넣어요. 7~9줄의 StrictMode는 개발하는 동안만 실수를 더 꼼꼼히 알려 주는 상자라 화면에는 보이지 않아요. main.tsx는 처음 만든 뒤로 거의 고치지 않아요." + TPL)

# render = 74 append
o = [sec("render")] + head(P2, "render는 자바스크립트 8강의 querySelector와 append를 한 번에 해요", MAINC)
L74 = ['const menuList = document.querySelector("#menu");', "menuList.append(li);"]
LRT = ["createRoot(document.getElementById('root')!)", "  .render(<App />)"]
def codecard(x, y, w, lines, title, color, attrs="", spans=None):
    body = []
    for k, l in enumerate(lines):
        h_ = light(l) if not spans or k not in spans else spans[k]
        body.append(p(f"font-family:{MONO};font-size:27px;line-height:1.7;white-space:pre;color:{INK}", h_))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:2px solid {LINE};padding:22px 30px">'
            + p(f"font-size:24px;font-weight:700;color:{color};margin-bottom:10px", title) + "".join(body) + '</div>')
def pair(t, c, od):
    cc = c.lstrip("#")
    return f'<span{MARK(od)} style="background:rgba({int(cc[0:2], 16)},{int(cc[2:4], 16)},{int(cc[4:6], 16)},0.18);border-radius:6px;padding:2px 0">{t}</span>'
s74 = {0: "const menuList = " + pair(light('document.querySelector("#menu")'), DOMC, 1) + light(";"), 1: light("menuList.") + pair(light("append(li)"), GR, 2) + light(";")}
srt = {0: light("createRoot(") + pair(light("document.getElementById('root')!"), DOMC, 1) + light(")"), 1: light("  .") + pair(light("render(<App />)").replace("&lt;App", "&lt;App"), GR, 2)}
o.append(codecard(96, 200, 860, L74, "자바스크립트 8강 main.js: 찾고, 붙이고", GRAY, "", s74))
o.append(codecard(1000, 200, 824, LRT, "my-cafe main.tsx: 찾고, 그려 넣고", MAINC, "", srt))
o.append(tag(96, 470, "찾기", DOMC, 1, 30, lead=False))
o.append(tag(260, 470, "붙이기", GR, 2, 30, lead=False))
# Elements before / after
dom_full = parse_dom(SC["base"]["root"])
ea = Els(96, 560, 860, [(0, f'<span style="color:{D_TAG}">&lt;div</span> <span style="color:{D_ATTR}">id</span><span style="color:{D_TAG}">=</span><span style="color:{D_VAL}">"root"</span><span style="color:{D_TAG}">&gt;&lt;/div&gt;</span>', None)], fs=24, h=150)
o.append(sat_label(96, 524, "render 전 (JS를 끈 Chromium)", GRAY))
o.append(ea.html())
lines_after = [l for l in el_lines(dom_full, maxdepth=1)]
eb = Els(1000, 560, 824, lines_after, fs=22, attrs=rise(3))
o.append(sat_label(1000, 524, "render 뒤", GR, rise(3)))
o.append(eb.html())
o.append(f'<p id="app-chip"{rise(3)} style="position:absolute;left:600px;top:760px;padding:10px 24px;border-radius:12px;background:#E3F4FA;border:3px solid {APPC};font-family:{MONO};font-size:30px;font-weight:700;color:{APPC}">&lt;App /&gt;</p>')
o.append(arrow(820, 790, 990, 700, APPC, 3, 5, wipe=True))
o.append(caption("자바스크립트 8강에서는 한 줄씩 만들어 붙였고, React는 App에 적힌 내용을 통째로 그려 넣어요.", 960, 4))
W("render", o, "main.tsx 6줄을 자바스크립트 8강과 나란히 놓아 봐요. 자바스크립트 8강에서는 querySelector로 목록을 찾고, append로 새 li를 붙였어요. main.tsx도 똑같이 먼저 찾아요. getElementById('root')로 빈 div를 찾아요. 그다음 render로 App을 그 안에 그려 넣어요. append가 태그 하나를 붙였다면 render는 App에 적힌 화면 전체를 한 번에 그려 넣어요. 아래는 그 전과 후의 DOM이에요. JS를 끈 브라우저에서는 #root가 비어 있고, render가 끝난 뒤에는 section 세 개와 div 두 개가 들어 있어요. 소스 보기와 Elements가 달랐던 까닭이 이 한 줄이에요." + " Elements 칸은 JS를 끄고 연 Chromium과 켜고 연 Chromium에서 받은 실제 DOM이에요.")

# App.tsx
at = src("src/App.tsx")
al = fold(at, 11, 5, f"화면 내용 {len(flines(at)) - 16}줄 접음")
o = [sec("app")] + head(P2, "App.tsx의 App 함수가 돌려주는 것이 화면이에요", APPC)
ea_ = ed_lines("src/App.tsx", al, 96, 186, 1000, fs=27, total=len(flines(at)))
o.append(ea_.html())
TXL = ea_.left + ea_.w + 36
lab = [(1, 0, 5, "도구, 그림, CSS 가져오기", GRAY), (2, 6, 1, "App이라는 함수예요 (자바스크립트 4강의 function)", APPC), (3, 7, 1, "버튼 숫자를 기억하는 줄, 뒤에서 배워요", GRAY),
       (4, 9, 5, "return ( ) 안이 화면에 나올 내용", APPC), (5, 16, 1, "다른 파일이 가져가게 내보내요", MAINC)]
for od, i, n, t, c in lab:
    o.append(ea_.lsp(od, i, n, c))
    o.append(tag(TXL, ea_.cy(i) + (n - 1) * ea_.fs * ea_.lh / 2, t, c, od, 26, w=1824 - TXL))
o.append(lspot_off(6))
o.append(note(TXL, ea_.cy(11) + 40, 1824 - TXL, "HTML처럼 생긴 이 부분을 <b>JSX</b>라고 불러요.", APPC, 28, rise(6)))
W("app", o, "세 번째 파일 App.tsx예요. 122줄이라 가운데 화면 내용은 접어 두었어요. 1~5줄은 도구, 그림 세 개, App.css를 가져와요. 7줄 function App은 자바스크립트 4강에서 배운 함수와 같아요. 이름이 대문자로 시작하는 것만 달라요. 8줄 useState는 버튼을 누른 횟수를 기억하는 줄인데, 오늘은 건너뛰고 뒤 챕터에서 배워요. 10줄 return 뒤 괄호 안이 화면에 나올 내용이에요. section, h1, button 같은 태그가 HTML처럼 적혀 있어요. 이렇게 JS 안에 적는 HTML 모양을 JSX라고 불러요. 마지막 export default App은 이 함수를 다른 파일이 가져갈 수 있게 내보내는 줄이에요. main.tsx 4줄의 import App이 이걸 가져가요. import와 export는 " + NEXT_COMP + "에서 자세히 봐요." + TPL)

# JSX vs HTML
o = [sec("jsx")] + head(P2, "JSX는 HTML과 닮았지만 다른 곳이 있어요", APPC)
ls_ = flines(at)
bi = next(i for i, l in enumerate(ls_) if "<button" in l)
seg = [l[8:] for l in ls_[bi:bi + 7]]
ej = ed_lines("src/App.tsx", seg, 96, 200, 1000, fs=30)
ej.start = bi + 1
o.append(ej.html())
ci = next(i for i, l in enumerate(seg) if "className" in l)
o.append(ej.ringw(1, ci, "  ", "className", MAG, 4))
ni = next(i for i, l in enumerate(seg) if "{count}" in l)
o.append(ej.ringw(2, ni, seg[ni][:seg[ni].index("{count}")], "{count}", GR, 4))
oi = next(i for i, l in enumerate(seg) if "onClick" in l)
btn = '<button type="button" class="counter">Count is 0</button>'
EY = ej.top + ej.h + 60
o.append(sat_label(96, EY - 36, "Elements에 그려진 모양", SUB, rise(1)))
eel = Els(96, EY, 1000, [(0, f'<span style="color:{D_TAG}">&lt;button</span> <span style="color:{D_ATTR}">type</span><span style="color:{D_TAG}">=</span><span style="color:{D_VAL}">"button"</span> '
                         + pair(f'<span style="color:{D_ATTR}">class</span>', MAG, 1) + f'<span style="color:{D_TAG}">=</span><span style="color:{D_VAL}">"counter"</span><span style="color:{D_TAG}">&gt;</span>Count is ' + pair("0", GR, 2) + f'<span style="color:{D_TAG}">&lt;/button&gt;</span>', None)], fs=25, attrs=rise(1))
o.append(eel.html())
RX = 1150
rows = [("className", "class", "class는 JS에서 이미 쓰는 낱말이라 이름이 달라요", MAG, 1), ("{count}", "0", "중괄호 안은 JS 값이에요. 자바스크립트 1강의 ${ }와 닮았어요", GR, 2), ("<> </>", "한 덩어리", "return 안은 바깥 태그 하나로 감싸요", APPC, 4)]
for k, (a_, b_, t, c, od) in enumerate(rows):
    y = 210 + k * 230
    o.append(f'<div{rise(od)} style="position:absolute;left:{RX}px;top:{y}px;width:674px;height:200px;box-sizing:border-box;border-left:6px solid {c};padding:6px 0 0 28px">'
             + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{c};white-space:nowrap", e(a_) + f'<span style="font-family:{SANS};font-size:26px;color:{SUB};font-weight:400"> → </span>' + e(b_))
             + p(f"margin-top:12px;font-size:26px;line-height:1.4;color:{INK};word-break:keep-all", t) + '</div>')
W("jsx", o, "JSX는 HTML과 거의 같아요. 다른 곳 세 군데만 기억해요. 첫째, class 대신 className이라고 적어요. class는 JS에서 이미 쓰는 낱말이라서예요. 브라우저에 그려진 Elements를 보면 다시 class로 바뀌어 있어요. 둘째, 중괄호 안에는 JS 값을 적어요. count에 0이 들어 있어서 화면에는 Count is 0이 나와요. 자바스크립트 1강의 템플릿 문자열에서 ${ } 안에 값을 넣은 것과 닮았어요. 셋째, return 안은 바깥 태그 하나로 감싸야 해요. 템플릿은 이름 없는 태그 <> </>로 감쌌어요. 이걸 빠뜨리면 나는 오류를 4파트에서 봐요. onClick 줄은 버튼을 누를 때 할 일이라 이벤트와 함께 뒤 챕터에서 배워요." + TPL + " Elements 줄은 Chromium에서 받은 실제 DOM이에요.")

# tsx translated
o = [sec("tsx")] + head(P2, "브라우저는 .tsx를 못 읽어서, Vite가 JS로 바꿔서 줘요", VITE)
ai = next(i for i, l in enumerate(ls_) if l.startswith("function App"))
seg = ls_[ai:ai + 8]
el_ = ed_lines("src/App.tsx", seg, 96, 230, 780, fs=26)
el_.start = ai + 1
o.append(sat_label(96, 192, "우리가 쓴 App.tsx", APPC))
o.append(el_.html())
aj = R["appjs"].split("\n")
fa = next(i for i, l in enumerate(aj) if l.startswith("function App"))
js_seg = [l.replace("\t", "  ") for l in aj[fa:fa + 8]]
er = Ed(1046, 230, 778, js_seg, fname="App.tsx", fs=22, start=fa + 1, folder="브라우저가 받은 것", attrs=rise(2), raw_html={k: jsyn(l) if l else "&#160;" for k, l in enumerate(js_seg)})
o.append(sat_label(1046, 192, "브라우저가 받은 /src/App.tsx", VITE, rise(2)))
o.append(er.html())
o.append(chip(880, 360, "Vite", VITE, rise(1), 28))
o.append(arrow(880, 420, 1036, 420, VITE, 1, 5, wipe=True))
ri_ = next(i for i, l in enumerate(js_seg) if "_jsxDEV(_Fragment" in l)
o.append(er.under(3, ri_, js_seg[ri_][:js_seg[ri_].index("_jsxDEV")], "_jsxDEV(_Fragment", VITE))
o.append(tag(1046, er.top + er.h + 40, "태그가 함수 부르기로 바뀌었어요. 읽을 필요는 없어요", VITE, 3, 24, lead=False))
o.append(note(96, el_.top + el_.h + 40, 780, "<b>.tsx</b> = TypeScript(.ts) + JSX(x)<br>React 프로젝트의 코드 파일 이름 끝이에요.", SUB, 28, rise(4)))
o.append(why("JSX와 타입 검사(4강)를 쓰려고 .tsx로 적어요. 브라우저용 JS로 바꾸는 일은 Vite가 맡아요.", 5))
W("tsx", o, "App.tsx와 main.tsx는 이름 끝이 .tsx예요. TypeScript를 뜻하는 ts에 JSX를 뜻하는 x가 붙었어요. 문제는 브라우저가 TypeScript도 JSX도 읽지 못한다는 거예요. 그래서 npm run dev로 켠 Vite가 중간에서 바꿔 줘요. 오른쪽은 브라우저가 /src/App.tsx를 요청했을 때 Vite가 실제로 보낸 내용이에요. 이름은 App.tsx지만 안은 브라우저가 읽는 JS예요. return 뒤의 태그가 _jsxDEV라는 함수 부르기로 바뀌었어요. 이 코드는 읽을 필요가 없어요. 우리는 왼쪽처럼 쓰고, 바꾸는 일은 Vite에 맡긴다는 것만 기억해요. 그래서 npm run dev를 끄면 화면도 안 떠요." + " 오른쪽 칸은 개발 서버에 /src/App.tsx를 요청해 받은 실제 응답의 일부예요(앞쪽 import 줄 생략)." + TPL)

# CSS by import
o = [sec("css")] + head(P2, "CSS도 import로 붙여요. 어디까지 꾸밀지는 선택자가 정해요", CSSC)
mi = ed_lines("src/main.tsx", ["import './index.css'"], 96, 220, 820, fs=30)
mi.start = 3
o.append(sat_label(96, 182, "main.tsx 3줄", MAINC))
o.append(mi.html())
ic = flines(src("src/index.css"))
ri0 = next(i for i, l in enumerate(ic) if l.startswith("#root"))
ein = ed("src/index.css", src("src/index.css"), 96, mi.top + mi.h + 70, 820, fs=24, a=ri0, b=ri0 + 10, attrs=rise(1))
o.append(ein.html())
o.append(arrow(400, mi.top + mi.h + 8, 400, mi.top + mi.h + 62, CSSC, 1, 4))
o.append(tag(96, ein.top + ein.h + 40, "#root 폭, 가운데 정렬, 글꼴처럼 페이지 전체에 쓸 모양", CSSC, 1, 24, lead=False))
ap = ed_lines("src/App.tsx", ["import './App.css'"], 1000, 220, 824, fs=30, attrs=rise(2))
ap.start = 5
o.append(sat_label(1000, 182, "App.tsx 5줄", APPC, rise(2)))
o.append(ap.html())
acs = flines(src("src/App.css"))
eac = ed("src/App.css", src("src/App.css"), 1000, ap.top + ap.h + 70, 824, fs=24, a=0, b=10, attrs=rise(2))
o.append(eac.html())
o.append(arrow(1300, ap.top + ap.h + 8, 1300, ap.top + ap.h + 62, CSSC, 2, 4))
o.append(tag(1000, eac.top + eac.h + 40, ".counter는 그 버튼에만, p라고 적으면 페이지의 모든 p에 맞아요", CSSC, 2, 24, lead=False))
o.append(why('HTML과 CSS 7강에서는 HTML에 &lt;link&gt;로 붙였어요. 여기서는 그 CSS를 쓰는 코드 파일이 직접 import해요.', 3))
W("css", o, "CSS 파일은 두 개예요. index.css는 main.tsx 3줄이 import해요. #root의 폭과 가운데 정렬, 글꼴처럼 페이지 전체에 쓰는 모양이 들어 있어요. 앞에서 우리 카페가 가운데 놓이고 큰 글씨로 나온 것도 이 파일 때문이에요. App.css는 App.tsx 5줄이 import해요. Count is 0 버튼의 보라색처럼 App에서 쓸 모양이 들어 있어요. 이렇게 나눠 두는 건 찾기 쉽게 하려는 약속이에요. 어디까지 꾸밀지는 파일이 아니라 선택자가 정해요. App.css에 p를 적으면 App 밖에 있는 p까지, 페이지의 모든 p가 바뀌어요. 그래서 .counter처럼 클래스 이름으로 좁혀 적어요. HTML과 CSS 7강에서는 HTML의 head에 link 태그로 style.css를 붙였어요. Vite 프로젝트에서는 그 CSS를 쓰는 코드 파일이 import로 붙여요. 안에 적는 CSS 문법은 HTML과 CSS 7강, 8강에서 배운 것과 같아요. 모양을 클래스 이름으로 바로 다는 방법은 " + NEXT_TW + "의 Tailwind에서 배워요." + TPL + " CSS 칸은 파일의 앞부분만 보여 줘요.")

exec(open(os.path.join(HERE, "slides2.py")).read())
