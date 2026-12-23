# Slides of the component deck (85), cover to part 3. Run through gen.py, which defines the helpers.

COMP_COL = {"Header": HDR, "MenuList": MNU, "OrderButton": BTN, "Footer": FTR, "App": APP, "TodayBanner": BAN, "DessertList": DES}


def proj_items(comps, colored=(), extra_attrs=None, show_rest=True):
    """The my-cafe tree in the VS Code explorer. comps: file names under src/components."""
    ea = extra_attrs or {}
    it = [(0, "node_modules", "dir", None), (0, "public", "dir", None), (0, "src", "open", None), (1, "assets", "dir", None)]
    if comps:
        it.append((1, "components", "open", None, ea.get("components", "")))
        for c in comps:
            base = c.replace(".tsx", "")
            it.append((2, c, "tsx", COMP_COL.get(base) if base in colored else None, ea.get(c, "")))
    it += [(1, "App.tsx", "tsx", APP if "App" in colored else None, ea.get("App.tsx", "")), (1, "index.css", "file", None), (1, "main.tsx", "tsx", None)]
    if show_rest:
        it += [(0, "index.html", "file", None), (0, "package.json", "file", None), (0, "vite.config.ts", "file", None)]
    return it


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 6강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">컴포넌트<br>만들기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">화면을 이름 붙은 조각으로 나눠 파일에 담고<br>import로 다시 모아 한 화면을 만들어요</p>']
AX, AY = 1190, 230
cov.append(f'<div{rise(2)} style="position:absolute;left:{AX}px;top:{AY}px;width:560px;height:620px;box-sizing:border-box;border-radius:20px;border:3px solid #5C6B85;background:#252C3A"></div>')
cov.append(p(f"position:absolute;left:{AX + 30}px;top:{AY + 22}px;font-family:{MONO};font-size:30px;font-weight:700;color:#C9D3E3", "&lt;App /&gt;", rise(2)))
for k, (nm, c) in enumerate([("Header", "#7FA6F2"), ("MenuList", "#5BC48A"), ("Footer", "#B29CF0")]):
    y = AY + 100 + k * (170 if k < 2 else 160) + (90 if k == 2 else 0)
    hh = 250 if nm == "MenuList" else 90
    if nm == "Footer":
        y = AY + 500
    if nm == "MenuList":
        y = AY + 215
    cov.append(f'<div id="cov-{nm}"{fly(3, "cov-src-" + nm) if True else ""} style="position:absolute;left:{AX + 30}px;top:{y}px;width:500px;height:{hh}px;box-sizing:border-box;border-radius:14px;border:3px solid {c};background:#1D2330">'
               + p(f"position:absolute;left:22px;top:18px;font-family:{MONO};font-size:28px;font-weight:700;color:{c}", f"&lt;{nm} /&gt;") + '</div>')
    cov.append(p(f"position:absolute;left:{AX + 10 + k * 190}px;top:{AY + 650}px;font-family:{MONO};font-size:24px;color:#8D97AA;white-space:nowrap", f"{nm}.tsx", f' id="cov-src-{nm}"' + rise(2)))
for k in range(3):
    cov.append(p(f"position:absolute;left:{AX + 70 + k * 150}px;top:{AY + 300}px;padding:10px 20px;border-radius:999px;background:#E79A2C;font-size:24px;font-weight:700;color:#1D2330", "담기", fade(4) + DELAY(k * 90)))
W("cover", cov, "오늘은 React 화면을 조각으로 나눠요. 5강에서 Tailwind로 꾸민 메뉴 카드가 App.tsx 한 파일에 다 들어 있어요. 이 화면을 머리말, 메뉴 목록, 꼬리말, 담기 버튼처럼 이름 붙은 조각으로 나누고, 조각마다 파일을 만들어 import로 다시 모아요. 이 조각을 컴포넌트라고 불러요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why split
# =====================================================================================================================
P1 = "1. 왜 나누나요"
o = [sec("why")] + head(P1, "카드마다 담기 버튼을 붙이니 같은 코드가 세 번 생겼어요")
ew = ed("add", a=6, b=27, top=196, w=1180, fs=19)
o.append(ew.html())
for k in range(3):
    i = ew.find("<button", k)
    o.append(ew.tint(1, i, 3, BTN, 0.24))
    o.append(tag(ew.left + ew.w - 300, ew.cy(i + 1), f"버튼 {k + 1}", BTN, 1, 26, lead=False))
bw = Browser(1330, 196, 494, "add")
o.append(bw.html())
for k, b in enumerate(dom("add")["button"]):
    o.append(box(2, *bw.rect(b["rect"], 6), BTN, 4, 10))
o.append(tag(96, 960, "같은 네 줄을 세 번 붙여 넣었어요. 메뉴가 열 개면 열 번이에요", INK, 2, 30, lead=False))
W("why", o, "5강에서 만든 메뉴판이에요. App.tsx 한 파일에 제목과 카드 세 장이 들어 있어요. 이제 카드마다 담기 버튼을 하나씩 붙여요. 아메리카노 카드에 버튼을 만들고, 그 네 줄을 복사해서 라떼와 모카 카드에도 붙여 넣었어요. 화면은 잘 나와요. 그런데 왼쪽 코드를 보면 똑같은 버튼 코드가 세 번 있어요. 버튼은 아직 눌러도 아무 일이 없어요. 누르면 일하게 만드는 건 뒤에서 배워요." + SHOT + PRET, ("p1", "왜 나누나요"))

o = [sec("miss")] + head(P1, "버튼 색을 바꾸다가 한 곳을 빠뜨렸어요")
em = ed("miss", a=6, b=27, top=196, w=1180, fs=19)
o.append(em.html())
for k in range(3):
    i = em.find("<button", k)
    if k < 2:
        o.append(em.boxw(1, i, "rounded-full bg-green-700", GR))
    else:
        o.append(em.boxw(2, i, "rounded-lg bg-amber-700", RED))
        o.append(tag(em.left + em.w - 330, em.cy(i + 1), "여기는 그대로", RED, 2, 26, lead=False))
bm = Browser(1330, 196, 494, "miss", tid="miss-br")
o.append(bm.html())
b3 = dom("miss")["button"][2]
o.append(ring(2, *bm.rect(b3["rect"], 4), RED, 5))
o.append(shake(3, "miss-br"))
o.append(tag(96, 960, "고칠 곳이 여러 군데면 하나쯤 빠뜨리기 쉬워요", INK, 3, 30, lead=False))
W("miss", o, "담기 버튼을 초록색 둥근 버튼으로 바꿔 달라는 요청이 왔어요. 첫 번째와 두 번째 버튼의 className을 고쳤어요. 세 번째는 깜빡했어요. 오류는 하나도 안 나요. 화면을 보면 모카 카드의 버튼만 예전 갈색 네모 모양이에요. 같은 코드가 여러 군데 있으면 고칠 때마다 모두 찾아 고쳐야 하고, 하나만 빠뜨려도 이렇게 어긋나요. 자바스크립트 8강에서 HTML 두 페이지에 같은 코드를 복사해 뒀다가 한쪽만 고친 장면과 같아요." + SHOT + PRET)

# big picture: the page as named pieces
o = [sec("big")] + head(P1, "화면을 이름 붙은 조각으로 나눠요. 이 조각이 컴포넌트예요")
bb = Browser(96, 196, 520, "split")
o.append(bb.html())
D = dom("split")
o.append(outline(1, *bb.rect(D["header"][0]["rect"], 8), HDR, 4))
o.append(outline(2, *bb.rect(D["section"][0]["rect"], 8), MNU, 4))
for b in D["button"]:
    o.append(outline(3, *bb.rect(b["rect"], 5), BTN, 4, 999))
o.append(outline(4, *bb.rect(D["footer"][0]["rect"], 8), FTR, 4))
# tree on the right
TX = 800


def node(x, y, w, h, name, color, order, sub=None, tid=None, fs=30):
    idt = f' id="{tid}"' if tid else ""
    s = (f'<div{idt}{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:4px solid {color};display:flex;flex-direction:column;justify-content:center;padding-left:24px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", f"&lt;{name} /&gt;"))
    if sub:
        s += p(f"font-size:22px;color:{SUB}", e(sub))
    return s + '</div>'


o.append(node(TX, 200, 380, 100, "App", APP, 1, "App.tsx, 전체를 모아요"))
kids = [("Header", HDR, 1, "머리말", 340), ("MenuList", MNU, 2, "메뉴 목록", 520), ("Footer", FTR, 4, "꼬리말", 820)]
for nm, c, od, sub, y in kids:
    o.append(f'<svg{fade(od)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{TX + 40},300 L{TX + 40},{y + 50} L{TX + 120},{y + 50}" fill="none" stroke="{GRAY}" stroke-width="3"/></svg>')
    o.append(node(TX + 120, y, 400, 100, nm, c, od, sub))
for k in range(3):
    x = TX + 120 + k * 290
    o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{TX + 160},620 L{TX + 160},{690} L{x + 20},{690} L{x + 20},{700}" fill="none" stroke="{GRAY}" stroke-width="3"/></svg>')
    o.append(node(x, 700, 270, 84, "OrderButton", BTN, 3, fs=24) if k == 0 else p(f"position:absolute;left:{x}px;top:700px;width:270px;height:84px;box-sizing:border-box;border-radius:14px;border:4px dashed {BTN};font-family:{MONO};font-size:24px;font-weight:700;color:{BTN};line-height:76px;padding-left:24px;white-space:nowrap", "&lt;OrderButton /&gt;", rise(3)))
o.append(tag(TX + 1000 - 560 + 180, 742 - 120, "한 번 만들고 세 번 써요", BTN, 3, 26, lead=False))
o.append(tag(TX, 960, "컴포넌트는 화면 조각 하나를 돌려주는 함수예요", INK, 5, 30, lead=False))
W("big", o, "왼쪽은 오늘 끝에 만들 화면이에요. 카드와 버튼은 지금과 같고, 영업시간과 꼬리말만 새로 생겨요. 이 화면을 이름 붙은 조각으로 나눠 봐요. 맨 위 머리말은 Header, 카드 세 장이 든 메뉴 목록은 MenuList, 아래 가게 정보는 Footer예요. 담기 버튼은 OrderButton이라는 조각 하나를 만들어 카드마다 써요. 맨 위의 App이 이 조각들을 모아 한 화면을 만들어요. React에서는 이렇게 화면 조각 하나를 맡는 것을 컴포넌트라고 불러요. 컴포넌트는 화면 조각을 돌려주는 함수예요. 버튼 모양을 고칠 때는 OrderButton 한 곳만 고치면 세 버튼이 같이 바뀌어요." + SHOT)

# smallest component, in App.tsx
o = [sec("smallest")] + head(P1, "화면 조각을 돌려주는 함수를 만들고, 태그처럼 불러요")
es = ed("inline", a=0, b=20, top=196, w=1180, fs=20)
o.append(es.html())
o.append(es.tint(1, 0, 7, BTN, 0.18))
o.append(tag(es.end(0) + 40, es.cy(0), "이름은 대문자로 시작해요", BTN, 1, 22))
o.append(tag(es.end(1) + 40, es.cy(1), "return으로 화면 조각(JSX)을 돌려줘요", BTN, 2, 22))
i_use = es.find("<OrderButton />")
o.append(es.boxw(3, i_use, "<OrderButton />", BTN))
o.append(tag(es.end(i_use) + 40, es.cy(i_use), "태그처럼 불러요", BTN, 3, 26))
bs = Browser(1330, 196, 494, "inline")
o.append(bs.html())
for b in dom("inline")["button"]:
    o.append(box(4, *bs.rect(b["rect"], 5), GR, 4, 999))
o.append(note(1330, bs.top + bs.h + 26, 494, "&lt;header&gt;처럼 소문자는 HTML 태그<br>&lt;OrderButton /&gt;처럼 대문자는<br>내가 만든 컴포넌트예요", SUB, 24, rise(4)))
o.append(why("버튼 코드를 함수 하나에 두면 고칠 곳이 세 군데에서 한 군데로 줄어요.", 5))
W("smallest", o, "가장 작은 컴포넌트를 만들어요. App 함수 위에 OrderButton이라는 함수를 하나 더 적어요. 자바스크립트 4강에서 배운 함수와 모양이 같아요. 다른 점은 return이 돌려주는 값이 화면 조각이라는 것이에요. 3강에서 본 HTML처럼 생긴 코드를 JSX라고 했어요. 이 함수를 부를 때는 OrderButton()이 아니라 태그처럼 <OrderButton />이라고 적어요. 닫는 태그 없이 끝에 슬래시를 붙인 모양이에요. 이름은 꼭 대문자로 시작해요. 소문자로 시작하면 React가 header, button 같은 HTML 태그로 알아들어요. 카드 세 장에 <OrderButton />을 한 줄씩 넣으니 버튼 세 개가 모두 같은 초록 버튼으로 나와요." + SHOT + PRET)

# one place
o = [sec("oneplace")] + head(P1, "버튼 모양은 이제 함수 한 곳에서 고쳐요")
eo = ed("inline", a=0, b=7, top=196, w=1180, fs=26)
o.append(eo.html())
i_cls = 2
for k, (old, new) in enumerate([("rounded-lg", "rounded-full"), ("bg-amber-700", "bg-green-700"), ("px-4", "px-5")]):
    o.append(eo.under(1, i_cls, new, GR, 5))
o.append(note(eo.left, eo.top + eo.h + 24, 1180, "고친 곳: rounded-lg → rounded-full, bg-amber-700 → bg-green-700, px-4 → px-5 (한 줄)", SUB, 26, rise(1)))
CW, CH = 494, 0
b_old = Browser(0, 0, CW, "inline_old")
b_new = Browser(0, 0, CW, "inline", h_css=b_old.h_css)
CH = b_old.h
o.append(compare("cmp-one", 1330, 196, CW, CH, b_old.html(), b_new.html(), 26))
o.append(sat_label(1330, 196 + CH + 16, "← 고치기 전 | 고친 뒤 →  (가운데 막대를 끌어 봐요)", GRAY, rise(2)))
o.append(tag(96, 960, "한 곳을 고쳤는데 버튼 세 개가 같이 바뀌었어요", GR, 3, 30, lead=False))
W("oneplace", o, "OrderButton 함수 안의 className 한 줄만 고쳤어요. 갈색 네모 버튼을 초록 둥근 버튼으로 바꿨어요. 오른쪽은 고치기 전과 고친 뒤 화면이에요. 가운데 막대를 끌어서 비교해 봐요. 버튼 세 개가 한꺼번에 바뀌었어요. 카드에 적은 건 <OrderButton /> 한 줄뿐이라 카드 쪽은 고칠 게 없어요. 4쪽에서 한 곳을 빠뜨렸던 일이 이제는 생기지 않아요." + SHOT + PRET)

# =====================================================================================================================
# Part 2: own files
# =====================================================================================================================
P2 = "2. 파일로 떼어 내기"
o = [sec("folder")] + head(P2, "src 안에 components 폴더를 만들고 OrderButton.tsx를 새로 만들어요")
xh, xys, xhh = explorer(96, 196, 560, proj_items(["OrderButton.tsx"], colored=("OrderButton",), extra_attrs={"components": rise(1), "OrderButton.tsx": rise(2)}), fs=26)
o.append(xh)
o.append(cursor(1, 96 + 200, xys[2]))
STEPS = [("src 폴더에서 오른쪽 클릭, New Folder…", "이름: components", 1),
         ("components 폴더에서 오른쪽 클릭, New File…", "이름: OrderButton.tsx", 2),
         ("파일 이름은 컴포넌트 이름과 같게", "대문자로 시작, 끝은 .tsx", 3)]
for k, (a_, b_, od) in enumerate(STEPS):
    y = 236 + k * 190
    o.append(f'<div{rise(od)} style="position:absolute;left:760px;top:{y}px;width:1064px;height:150px;display:flex;flex-direction:row;align-items:center;gap:30px;border-bottom:2px solid {LINE}">'
             + p(f"width:64px;height:64px;flex:none;border-radius:50%;background:{BTN};color:#FFFFFF;font-size:34px;font-weight:900;line-height:64px;text-align:center", str(k + 1))
             + '<div>' + p(f"font-size:32px;font-weight:700;color:{INK}", e(a_)) + p(f"margin-top:6px;font-family:{MONO};font-size:28px;color:{BTN}", e(b_)) + '</div></div>')
o.append(cursor(2, 96 + 260, xys[4]))
o.append(cursor_off(3))
o.append(note(760, 830, 1064, "Mac은 control을 누른 채 클릭해도 돼요. 탐색기 위의 새 폴더, 새 파일 아이콘을 눌러도 같아요.", SUB, 26, rise(3)))
o.append(why("화면 조각 파일을 components에 모아 두면 main.tsx, index.css 같은 파일과 섞이지 않아요.", 4))
W("folder", o, "OrderButton을 App.tsx에서 떼어 내 자기 파일로 옮겨요. 먼저 VS Code 탐색기에서 src 폴더를 오른쪽 클릭하고 New Folder를 골라 components 폴더를 만들어요. components 폴더를 다시 오른쪽 클릭해서 New File을 고르고 OrderButton.tsx라고 적어요. 파일 이름은 컴포넌트 이름과 똑같이 대문자로 시작하고, 끝은 .tsx예요. JSX가 들어간 TypeScript 파일이라는 뜻이에요. components라는 폴더 이름은 정해진 규칙은 아니지만 많은 프로젝트가 이렇게 써요. 탐색기 그림은 VS Code를 따라 그린 그림이에요.")

o = [sec("export")] + head(P2, "새 파일 맨 아래에 export default를 적어 내보내요")
ex = ed("file", "components/OrderButton.tsx", top=200, w=1180, fs=30)
o.append(ex.html())
o.append(ex.tint(1, 0, 7, BTN, 0.14))
o.append(tag(ex.left + 760, ex.cy(3) - 6, "App.tsx에서 잘라 와 붙인 함수", BTN, 1, 26, lead=False))
o.append(ex.under(2, 8, "export default", RC, 6))
o.append(tag(ex.end(8) + 40, ex.cy(8), "다른 파일이 쓸 수 있게 내보내요", RC, 2, 28))
o.append(note(96, ex.top + ex.h + 40, 1180, "default는 이 파일의 대표 하나라는 뜻이에요. 컴포넌트 파일 하나에 대표 컴포넌트 하나를 둬요.", SUB, 28, rise(3)))
o.append(why("export가 없으면 이 함수는 이 파일 안에서만 보여서 App.tsx가 가져올 수 없어요.", 4))
W("export", o, "App.tsx에 있던 OrderButton 함수를 잘라서 새 파일 OrderButton.tsx에 붙여 넣어요. 그리고 맨 아래에 export default OrderButton;을 적어요. export는 이 함수를 다른 파일에서 쓸 수 있게 내보낸다는 뜻이에요. 적지 않으면 함수는 이 파일 안에서만 쓸 수 있어요. default는 이 파일의 대표라는 뜻이에요. Vite가 만들어 준 App.tsx 맨 아래에도 export default App;이 있었어요. 같은 모양이에요." + PRET)

o = [sec("import")] + head(P2, "App.tsx 맨 위에서 import로 가져와 써요")
ei = ed("file", a=0, b=13, top=196, w=1180, fs=24)
o.append(ei.html())
L0 = ei.lines[0]
parts = [("import", RC), ("OrderButton", BTN), ('"./components/OrderButton"', GR)]
for k, (w_, c) in enumerate(parts):
    x, y, ww, hh = ei.word(0, w_)
    o.append(underline(k + 1, x, x + ww, y + hh - 2, c, 5))
i_use = ei.find("<OrderButton />")
o.append(ei.boxw(4, i_use, "<OrderButton />", BTN))
# path walk on the right
PX = 1330
o.append(sat_label(PX, 196, "./components/OrderButton 찾아가기", GR, rise(5)))
xh2, ys2, _ = explorer(PX, 236, 494, [(0, "src", "open", APP), (1, "components", "open", GR), (2, "OrderButton.tsx", "tsx", BTN), (1, "App.tsx", "tsx", APP)], fs=24)
o.append(f'<div{rise(5)}>' + xh2 + '</div>')
o.append(note(PX, 236 + 52 + 4 * 42 + 40, 494, "./ 는 App.tsx가 있는 src 폴더예요. HTML과 CSS 3강에서 본 상대 경로와 같아요.", SUB, 24, rise(5)))
o.append(p(f"position:absolute;left:96px;top:{ei.top + ei.h + 26}px;width:1180px;font-size:26px;line-height:1.6;color:{INK}",
           f'<span style="color:{RC};font-weight:700">import</span> 가져와요 · <span style="color:{BTN};font-weight:700">OrderButton</span> 이 파일에서 부를 이름 · <span style="color:{GR};font-weight:700">"./components/OrderButton"</span> 파일 경로(.tsx는 빼요)', rise(1)))
o.append(why("import 한 줄로 가져오면 버튼을 고칠 때 OrderButton.tsx 하나만 열면 돼요.", 6))
W("import", o, "이제 App.tsx 맨 위에 import 줄을 적어요. import는 가져온다는 뜻이에요. 그 뒤 OrderButton은 이 파일에서 부를 이름이고, from 뒤 따옴표 안은 가져올 파일의 경로예요. 점 슬래시는 지금 파일인 App.tsx가 있는 src 폴더라는 뜻이에요. 거기서 components 폴더로 들어가 OrderButton 파일을 찾아요. HTML과 CSS 3강에서 이미지 경로를 적던 방식과 같아요. 끝의 .tsx는 빼도 Vite가 찾아 줘요. main.tsx처럼 './App.tsx'라고 붙여 적어도 돼요. 카드 안의 <OrderButton />은 그대로 두면 돼요. 저장하면 화면은 전과 똑같아요. 코드가 파일 두 개로 나뉘었을 뿐이에요. 탐색기 그림은 VS Code를 따라 그린 그림이에요." + PRET)

# split into Header, MenuList, Footer
o = [sec("split")] + head(P2, "머리말, 메뉴 목록, 꼬리말도 같은 방법으로 떼어 내요")
ep = ed("split", top=196, w=820, fs=24)
o.append(ep.html())
for k, nm in enumerate(["Header", "MenuList", "Footer"]):
    c = COMP_COL[nm]
    o.append(ep.tint(k + 1, k, 1, c, 0.26))
    o.append(ep.tint(k + 1, ep.find(f"<{nm} />"), 1, c, 0.26))
xs, ysx, xsh = explorer(960, 196, 400, proj_items(["Footer.tsx", "Header.tsx", "MenuList.tsx", "OrderButton.tsx"], colored=("Header", "MenuList", "Footer", "OrderButton"),
                                                  extra_attrs={"Header.tsx": rise(1), "MenuList.tsx": rise(2), "Footer.tsx": rise(3)}, show_rest=False), fs=22, rowh=40)
o.append(xs)
bp = Browser(1420, 196, 404, "split")
o.append(bp.html())
D = dom("split")
o.append(outline(1, *bp.rect(D["header"][0]["rect"], 5), HDR, 3))
o.append(outline(2, *bp.rect(D["section"][0]["rect"], 5), MNU, 3))
o.append(outline(3, *bp.rect(D["footer"][0]["rect"], 5), FTR, 3))
o.append(tag(96, ep.top + ep.h + 50, f"App.tsx는 {len(ep.lines)}줄이 됐어요. 화면 순서가 한눈에 보여요", APP, 4, 28, lead=False))
W("split", o, "같은 방법으로 머리말은 Header.tsx, 카드 세 장이 든 메뉴 목록은 MenuList.tsx, 가게 정보는 Footer.tsx로 옮겨요. 파일마다 함수를 하나 만들고 export default로 내보내요. App.tsx는 맨 위에서 셋을 import하고, return 안에는 <Header />, <MenuList />, <Footer /> 세 줄만 남아요. 이제 App.tsx만 봐도 화면이 위에서부터 머리말, 메뉴 목록, 꼬리말 순서라는 걸 알 수 있어요. 오른쪽 화면에서 카드와 버튼은 그대로고, 영업시간과 꼬리말만 새로 생겼어요. 새 파일의 코드는 다음 장들에서 하나씩 봐요." + SHOT + PRET)

# export default function
o = [sec("exportfn")] + head(P2, "export default는 함수 앞에 붙여도 되고, 맨 아래에 따로 적어도 돼요")
eh = ed("split", "components/Header.tsx", left=96, top=236, w=860, fs=21)
ef = ed("split", "components/Footer.tsx", left=1000, top=236, w=824, fs=21)
o.append(sat_label(96, 196, "Header.tsx: 함수 앞에 붙이기", HDR))
o.append(sat_label(1000, 196, "Footer.tsx: 맨 아래에 따로 (Vite의 App.tsx 모양)", FTR))
o.append(eh.html())
o.append(ef.html())
o.append(eh.under(1, 0, "export default", RC, 5))
o.append(ef.under(2, len(ef.lines) - 1, "export default", RC, 5))
o.append(note(96, max(eh.top + eh.h, ef.top + ef.h) + 40, 1728, "둘 다 결과가 같아요. 한 프로젝트 안에서는 한 가지 모양으로 맞춰 쓰면 읽기 편해요.", INK, 30, rise(3)))
W("exportfn", o, "Header.tsx를 보면 export default가 function 앞에 붙어 있어요. 함수를 만들면서 바로 내보내는 짧은 모양이에요. Footer.tsx는 OrderButton.tsx처럼 함수를 먼저 만들고 맨 아래 줄에 export default Footer;라고 따로 적었어요. Vite가 만든 App.tsx도 이 모양이에요. 두 모양은 결과가 같아요. 다른 파일에서는 둘 다 import Header from처럼 똑같이 가져와요. 수업 코드에 두 모양이 섞여 나와도 놀라지 않도록 둘 다 보여 드렸어요." + PRET)

# a component that uses a component
o = [sec("nested")] + head(P2, "MenuList는 같은 폴더의 OrderButton을 가져와요")
en = ed("split", "components/MenuList.tsx", a=0, b=12, top=196, w=1180, fs=22)
o.append(en.html())
o.append(en.boxw(1, 0, '"./OrderButton"', GR))
o.append(en.boxw(2, en.find("<OrderButton />"), "<OrderButton />", BTN))
PX = 1330
xn, ysn, xnh = explorer(PX, 196, 494, [(0, "src", "open", None), (1, "components", "open", GR), (2, "MenuList.tsx", "tsx", MNU), (2, "OrderButton.tsx", "tsx", BTN), (1, "App.tsx", "tsx", APP)], fs=24)
o.append(f'<div{rise(1)}>' + xn + '</div>')
ROWS = [("MenuList.tsx에서", '"./OrderButton"', MNU), ("App.tsx에서", '"./components/OrderButton"', APP)]
for k, (a_, b_, c) in enumerate(ROWS):
    y = en.top + en.h + 40 + k * 70
    o.append(f'<div{rise(3)}{DELAY(k * 120)} style="position:absolute;left:96px;top:{y}px;width:1180px;height:60px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:300px;font-size:28px;font-weight:700;color:{c}", e(a_)) + p(f"font-family:{MONO};font-size:28px;color:{GR}", e(b_)) + '</div>')
o.append(note(PX, 196 + xnh + 30, 494, "./ 는 import를 적은 파일이 있는 폴더예요. MenuList.tsx는 이미 components 안에 있어요.", SUB, 24, rise(3)))
W("nested", o, "MenuList.tsx를 열어 봐요. 카드 세 장 안에 <OrderButton />이 있어요. 그래서 MenuList.tsx도 맨 위에서 OrderButton을 import해요. 컴포넌트 안에서 다른 컴포넌트를 부를 수 있어요. 경로를 잘 봐요. 여기서는 \"./OrderButton\"이에요. 점 슬래시는 import를 적은 파일, 곧 MenuList.tsx가 있는 폴더예요. MenuList.tsx와 OrderButton.tsx는 같은 components 폴더에 있으니 바로 파일 이름을 적어요. App.tsx에서 가져올 때는 src 폴더에서 출발하니 \"./components/OrderButton\"이었어요. 같은 파일이라도 어디서 부르느냐에 따라 경로가 달라져요." + PRET)

# =====================================================================================================================
# Part 3: two ways to export
# =====================================================================================================================
P3 = "3. 두 가지 내보내기"
o = [sec("named")] + head(P3, "이름을 붙여 내보내면 중괄호로 가져와요")
enf = ed("named", "components/Footer.tsx", top=236, w=1180, fs=26)
o.append(sat_label(96, 196, "Footer.tsx", FTR))
o.append(enf.html())
o.append(enf.under(1, 0, "export function Footer", FTR, 5))
o.append(tag(enf.end(0) + 40, enf.cy(0), "default 없이 export만 붙였어요", FTR, 1, 26))
ena = ed("named", a=2, b=3, top=enf.top + enf.h + 90, w=1180, fs=26)
o.append(sat_label(96, ena.top - 40, "App.tsx", APP, rise(2)))
ena.attrs = rise(2)
o.append(ena.html())
o.append(ena.boxw(3, 0, "{ Footer }", FTR))
o.append(tag(ena.end(0) + 30, ena.cy(0) + 60, "내보낸 이름 그대로, 중괄호 안에 적어요", FTR, 3, 26, lead=False))
o.append(why("이름 붙여 내보내면 파일 하나에서 여러 개를 내보내고 필요한 것만 골라 가져와요.", 4))
W("named", o, "내보내는 방법이 하나 더 있어요. Footer.tsx에서 export default 대신 function 앞에 export만 붙였어요. 이름을 붙여 내보내기, 영어로 named export라고 해요. 이렇게 내보내면 가져올 때 import { Footer } from처럼 중괄호 안에 내보낸 이름을 그대로 적어요. 이름이 하나라도 틀리면 못 찾아요. 이 방법은 파일 하나에서 여러 개를 내보낼 때 써요. 화면은 export default로 했을 때와 똑같아요." + PRET)

o = [sec("twoways")] + head(P3, "default는 파일의 대표 하나, 이름 붙이기는 여러 개예요")
TBL = [("", "export default", "이름 붙여 내보내기"),
       ("내보내기", "export default Footer;", "export function Footer() { … }"),
       ("가져오기", 'import Footer from "./components/Footer";', 'import { Footer } from "./components/Footer";'),
       ("파일 하나에", "하나만", "여러 개"),
       ("가져올 때 이름", "마음대로 정해요 (파일 이름과 같게 맞춰요)", "내보낸 이름 그대로"),
       ("이 수업에서는", "컴포넌트 하나에 파일 하나, 이 방법", "모양만 알아 두기")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TBL):
    hd = k == 0
    code = k in (1, 2)
    cell = lambda t, col: p(f"flex:1;padding-right:24px;font-family:{MONO if code else SANS};font-size:{24 if code else 28}px;font-weight:{700 if hd else 400};color:{col};white-space:{'pre' if code else 'normal'};word-break:keep-all", light(t) if code else e(t))
    rows_.append(f'<div style="height:{90 if not hd else 70}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:300px;flex:none;font-size:28px;font-weight:700;color:{SUB}", e(a_)) + cell(b_, RC if hd else INK) + cell(c_, FTR if hd else INK) + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:220px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(tag(96, 860, "Vite가 만든 App.tsx도, 이 덱의 컴포넌트 파일도 export default예요", RC, 2, 30, lead=False))
W("twoways", o, "두 방법을 나란히 놓았어요. export default는 파일의 대표 하나를 내보내요. 가져올 때 중괄호 없이 적고, 이름은 가져오는 쪽에서 마음대로 정할 수 있어요. 헷갈리지 않게 파일 이름과 같게 맞춰요. 이름 붙여 내보내기는 파일 하나에서 여러 개를 내보낼 수 있고, 가져올 때 중괄호 안에 내보낸 이름을 똑같이 적어요. 이 수업에서는 컴포넌트 하나에 파일 하나를 두고 export default로 내보내요. Vite가 만들어 준 App.tsx도 그 모양이에요. 이름 붙여 내보내기는 남의 코드나 라이브러리에서 자주 보이니 모양만 알아 둬요.")

o = [sec("vs")] + head(P3, "앞에서 배운 것과 나란히 놓고 봐요")
VS = [("파이썬 프로그래밍 17강 모듈", "from cart import Cart", 'import Footer from "./components/Footer";', "파일로 나누고 import로 가져와 써요"),
      ("자바스크립트 4강 함수", "function total() { return 9500; }", "function Footer() { return <footer>…</footer>; }", "컴포넌트도 함수예요. 돌려주는 값이 화면 조각이에요"),
      ("HTML과 CSS 6강 태그", "<footer>…</footer>", "<Footer />", "대문자로 시작하면 내가 만든 컴포넌트예요"),
      ("자바스크립트 8강 DOM", "menuList.append(li);", "<MenuList />", "화면에 붙이는 일은 React가 해요")]
rows_ = [f'<div style="height:66px;display:flex;flex-direction:row;align-items:center">' + p(f"width:240px;font-size:24px;font-weight:700;color:{GRAY}", "앞 챕터") + p(f"width:460px;font-size:24px;font-weight:700;color:{GRAY}", "그때 쓴 코드") + p(f"width:720px;font-size:24px;font-weight:700;color:{RC}", "오늘 코드") + p(f"flex:1;font-size:24px;font-weight:700;color:{GRAY}", "같은 점") + '</div>']
for k, (a_, b_, c_, d_) in enumerate(VS):
    py = k == 0
    lb = (f'<span style="color:#AF00DB">from</span> cart <span style="color:#AF00DB">import</span> <span style="color:#267F99">Cart</span>' if py else light(b_))
    rows_.append(f'<div style="height:118px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:240px;flex:none;font-size:26px;line-height:1.35;font-weight:700;color:{INK};word-break:keep-all", e(a_))
                 + p(f"width:460px;flex:none;padding-right:20px;box-sizing:border-box;font-family:{MONO};font-size:22px;white-space:pre", lb)
                 + p(f"width:720px;flex:none;padding-right:20px;box-sizing:border-box;font-family:{MONO};font-size:22px;white-space:pre", light(c_))
                 + p(f"flex:1;font-size:24px;line-height:1.4;color:{SUB};word-break:keep-all", e(d_)) + '</div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("vs", o, "오늘 배운 것을 앞 챕터와 나란히 놓았어요. 파이썬 프로그래밍 17강에서 파이썬 장바구니를 cart.py, product.py로 나누고 from cart import Cart로 가져왔어요. React 컴포넌트 파일도 같은 생각이에요. 자바스크립트 4강에서 배운 함수와 컴포넌트는 모양이 같아요. 돌려주는 값이 숫자 대신 화면 조각이라는 점만 달라요. HTML과 CSS 6강에서 쓴 footer 태그는 소문자라서 HTML 태그이고, 오늘 만든 Footer는 대문자라서 우리 컴포넌트예요. 자바스크립트 8강에서는 createElement와 append로 직접 화면에 붙였어요. React에서는 return에 적어 두면 화면에 붙이는 일을 React가 해요.")
