# Slides of deck 96, part 4 to the end, the table of contents and deck.json. Run through gen.py.


def tscm(state):
    m = re.match(r"(\S+)\((\d+),(\d+)\): error (TS\d+): (.*)", ST[state]["tsc"].strip(), re.S)
    return m.group(5).strip(), f"ts({m.group(4)[2:]})"


# =====================================================================================================================
# Part 4: [id]
# =====================================================================================================================
P4 = "4. [id]로 메뉴 상세 페이지"

o = [sec("dynwhy")] + head(P4, "메뉴마다 폴더를 만들면, 메뉴 수만큼 거의 같은 파일이 생겨요")
items = [(0, "menu", "open"), (1, "1", "open", RED), (2, "page.tsx", "tsx"), (1, "2", "open", RED), (2, "page.tsx", "tsx"), (1, "3", "dir", RED), (1, "4", "dir", RED), (1, "…", "file"), (1, "100", "dir", RED), (1, "page.tsx", "tsx")]
tr, ys, th = tree(96, 196, 380, items, fs=26)
o.append(tr)
C1 = ['export default function Menu1() {', '  return (', '    <main className="p-10">', '      <h1>아메리카노</h1>', '      <p>4500원</p>', '    </main>', '  );', '}']
C2 = [l.replace("Menu1", "Menu2").replace("아메리카노", "라떼").replace("4500", "5000") for l in C1]
e1 = Ed(520, 196, 640, C1, fname="page.tsx", fs=22, path="app › menu › 1")
e2 = Ed(1184, 196, 640, C2, fname="page.tsx", fs=22, path="app › menu › 2", attrs=rise(1))
o.append(e1.html())
o.append(e2.html())
for ed_, d_ in ((e2, 1),):
    for i in (0, 3, 4):
        o.append(ed_.tint(2, i, 1, RED, 0.30))
o.append(tag(1184, e2.top + e2.h + 44, "다른 곳은 이름, 가격, 함수 이름뿐이에요", RED, 2, 28, lead=False))
o.append(caption(760, "메뉴가 100개면 폴더도 100개예요. 화면 모양을 바꾸려면 100개를 다 고쳐야 해요", 3, x=520, w=1300))
W("dynwhy", o, "메뉴마다 폴더를 만들면, 메뉴 수만큼 거의 같은 파일이 생겨요. 2파트에서 배운 대로라면 /menu/1은 menu/1/page.tsx, /menu/2는 menu/2/page.tsx예요. 두 파일을 나란히 보면 다른 곳은 메뉴 이름과 가격, 함수 이름뿐이에요. 메뉴가 100개면 폴더도 100개가 되고, 가격 글자 색 하나 바꾸려 해도 100개를 다 열어야 해요. React 8강에서 카드를 20줄 복사하던 것과 같은 불편이에요." + " 이 장의 두 파일은 문제를 보여 주려고 적은 예시이고, 이 덱의 실습 프로젝트에는 만들지 않아요.")

o = [sec("dynmin")] + head(P4, "폴더 이름을 [id]로 지으면 /menu/ 뒤의 어떤 값이든 받아요")
tr, ys, th = tree(96, 196, 380, [(0, "menu", "open"), (1, "[id]", "open", IDC), (2, "page.tsx", "tsx", PAGEC), (1, "page.tsx", "tsx")], fs=26)
o.append(tr)
ew = ed("n_dyn_min", "app/menu/[id]/page.tsx", left=96, top=196 + th + 24, w=880, fs=22)
o.append(ew.html())
o.append(ew.boxw(2, 8, "{id}", IDC))
for k, shot in enumerate(("dm_2", "dm_7", "dm_abc")):
    y = 196 + k * 232
    b = brow(shot, 1040, y, 520, h_css=150, attrs=rise(k + 1))
    o.append(b.html())
    v = SH[shot]["url"].split("/")[-1]
    o.append(tag(1590, y + 120, f'id = "{v}"', IDC, k + 1, 28, mono=True))
o.append(caption(900, "대괄호는 \"여기는 정해지지 않은 자리\"라는 표시예요. 들어온 값은 id라는 이름으로 받아요", 4, x=1040, w=780, size=26))
o.append(why("[id] 폴더 하나로 메뉴가 늘어도 폴더와 파일을 더 만들지 않아요", 2))
W("dynmin", o, "폴더 이름을 [id]로 지으면 /menu/ 뒤의 어떤 값이든 받아요. menu 폴더 안에 대괄호를 친 [id] 폴더를 만들고 page.tsx를 뒀어요. /menu/2를 열면 2번 메뉴, /menu/7을 열면 7번 메뉴가 나와요. abc처럼 숫자가 아닌 값도 그대로 들어와요. 대괄호는 여기는 정해지지 않은 자리라는 표시이고, 안에 적은 이름 id로 값을 꺼내요. 이런 페이지를 동적 라우트라고 불러요." + SHOT + PRET)

o = [sec("params")] + head(P4, "params를 await로 기다리면 주소의 값이 글자로 나와요")
ew = ed("n_dyn_min", "app/menu/[id]/page.tsx", left=96, top=196, w=980, fs=30, a=0, b=6)
TX = 1110
o.append(ew.html())
o.append(ew.under(1, 1, "params", IDC))
o.append(tag(TX, ew.cy(1), "Next.js가 주소에서 꺼내 넘겨줘요", IDC, 1, 26))
o.append(ew.under(2, 3, "Promise", OR))
o.append(tag(TX, ew.cy(3), "바로 오지 않고 나중에 와요(자바스크립트 12강)", OR, 2, 26))
o.append(ew.lsp(3, 5, 1, IDC))
o.append(tag(TX, ew.cy(5), "기다렸다가 id를 꺼내요(자바스크립트 6강 구조 분해)", IDC, 3, 26))
o.append(ew.under(3, 0, "async", OR))
fy = ew.top + ew.h + 70
o.append(pill(96, fy, "/menu/2", URLC, rise(4), 32))
o.append(arrow(320, fy + 30, 420, fy + 30, GRAY, 4, 4, 16))
o.append(pill(440, fy, '{ id: "2" }', IDC, rise(4) + DELAY(200), 32))
o.append(arrow(760, fy + 30, 860, fy + 30, GRAY, 4, 4, 16))
o.append(pill(880, fy, 'id = "2"', IDC, rise(4) + DELAY(400), 32, solid=True))
o.append(tag(1170, fy + 30, "주소에서 꺼낸 값이라 숫자가 아니라 늘 글자예요", RED, 5, 28, lead=False))
o.append(why("params가 Promise라서, await로 기다리지 않으면 id를 꺼낼 수 없어요", 3))
W("params", o, "params를 await로 기다리면 주소의 값이 글자로 나와요. 컴포넌트가 받는 params는 Next.js가 주소에서 꺼내 넘겨주는 값이에요. 타입을 보면 Promise예요. 자바스크립트 12강에서 배운 진동벨처럼 바로 오지 않고 나중에 오는 값이라서 await로 기다려요. await를 쓰려면 함수 앞에 async를 붙여요. 기다린 결과는 { id: \"2\" } 모양의 객체이고, 자바스크립트 6강의 구조 분해로 id만 꺼냈어요. 주소는 글자로 오니까 id도 숫자 2가 아니라 글자 \"2\"예요. 공식 문서 Dynamic Routes의 params 타입과 같은 모양이에요." + PRET)

o = [sec("find")] + head(P4, "Number(id)로 숫자로 바꿔서 메뉴 목록에서 찾아요")
ew = ed("n_dyn", "app/menu/[id]/page.tsx", left=96, top=196, w=1000, fs=21, a=8, b=25)
o.append(ew.html())
o.append(ew.lsp(1, 1, 1, IDC))
o.append(ew.boxw(1, 1, "Number(id)", IDC))
o.append(ew.lsp(2, 8, 7, PAGEC))
for k, shot in enumerate(("d_1", "d_click")):
    y = 196 + k * 330
    b = brow(shot, 1150, y, 600, h_css=240, attrs=rise(k + 2))
    o.append(b.html())
fy = ew.top + ew.h + 40
o.append(f'<div{STAGGER(1, 200)} style="position:absolute;left:96px;top:{fy}px;display:flex;flex-direction:row;align-items:center;gap:18px">'
         + "".join(p(f"padding:8px 18px;border-radius:12px;border:3px solid {c_};background:#FFFFFF;font-family:{MONO};font-size:26px;font-weight:700;color:{c_};white-space:nowrap", e(t_)) if c_ else p(f"font-size:30px;color:{GRAY}", "→")
                   for t_, c_ in (('"2"', IDC), ("", None), ("Number", OR), ("", None), ("2", IDC), ("", None), ("find", OR), ("", None), ("라떼", PAGEC)))
         + '</div>')
o.append(caption(fy + 90, "data/menus.ts의 id는 숫자라서, 글자 \"2\"를 숫자로 바꾼 뒤 비교해요", 3, size=26, w=1000))
W("find", o, "Number(id)로 숫자로 바꿔서 메뉴 목록에서 찾아요. data/menus.ts의 메뉴 id는 1, 2, 3, 4 숫자예요. 주소에서 온 id는 글자 \"2\"라서 자바스크립트 2강의 Number로 숫자 2로 바꾼 뒤 자바스크립트 6강의 find로 같은 id를 가진 메뉴를 찾아요. 찾은 메뉴의 이름과 가격을 그리고, 품절이면 React 8강처럼 && 로 품절 안내를 더해요. /menu/1은 아메리카노, /menu/2는 품절인 라떼가 나와요." + SHOT + PRET)

o = [sec("listlink")] + head(P4, "목록의 Link는 템플릿 문자열로 메뉴마다 다른 주소를 만들어요")
ew = ed("n_dyn", "app/menu/page.tsx", left=96, top=196, w=880, fs=22, a=8, b=19)
o.append(ew.html())
o.append(ew.tint(1, 3, 2, LINKC, 0.26))
o.append(ew.boxw(1, 3, "`/menu/${m.id}`", URLC))
fy = ew.top + ew.h + 40
o.append(f'<div{STAGGER(2, 160)} style="position:absolute;left:96px;top:{fy}px;display:flex;flex-direction:row;gap:16px">'
         + "".join(p(f"padding:8px 16px;border-radius:12px;border:3px solid {URLC};background:#FFFFFF;font-family:{MONO};font-size:26px;font-weight:700;color:{URLC};white-space:nowrap", f"/menu/{i}") for i in range(1, 5)) + '</div>')
o.append(tag(96, fy + 100, "map이 메뉴마다 한 번씩 돌면서 주소를 하나씩 만들어요(React 8강)", SUB, 2, 26, lead=False))
b0 = brow("d_list", 1010, 196, 380, h_css=330)
b1 = brow("d_click", 1444, 196, 380, h_css=330, attrs=rise(4))
o.append(b0.html())
o.append(b1.html())
li = dom("d_list")["li"][1]["rect"]
x_, y_ = b0.pt(li[0] + 30, li[1] + li[3] / 2)
o.append(cursor(3, x_, y_))
o.append(arrow(1398, 380, 1436, 380, GRAY, 4, 4, 14))
o.append(caption(700, "라떼를 누르면 /menu/2로 옮겨 가고, 앞에서 만든 [id] 페이지가 라떼를 그려요", 4, x=1010, w=814, size=28))
W("listlink", o, "목록의 Link는 템플릿 문자열로 메뉴마다 다른 주소를 만들어요. React 8강에서 배운 map으로 메뉴마다 li를 만들고, 그 안의 Link href에 자바스크립트 1강의 템플릿 문자열로 /menu/ 뒤에 m.id를 붙였어요. 메뉴가 네 개니까 /menu/1부터 /menu/4까지 주소가 네 개 생겨요. 라떼를 누르면 주소가 /menu/2로 바뀌고 [id] 페이지가 라떼를 그려요. Link라서 이때도 페이지 전체를 다시 받지 않아요." + SHOT + PRET)

o = [sec("nf99")] + head(P4, "없는 번호를 열면 find가 undefined를 돌려줘요")
ew = ed("n_dyn", "app/menu/[id]/page.tsx", left=96, top=196, w=1000, fs=26, a=8, b=14)
o.append(ew.html())
o.append(ew.lsp(1, 3, 3, RED))
b = brow("d_99", 1150, 196, 640, h_css=200)
o.append(b.html())
o.append(box(2, *b.rect([36, 96, 150, 36], 6), RED, 5, 10))
fy = ew.top + ew.h + 50
o.append(f'<div{STAGGER(1, 200)} style="position:absolute;left:96px;top:{fy}px;display:flex;flex-direction:row;align-items:center;gap:18px">'
         + "".join(p(f"padding:8px 18px;border-radius:12px;border:3px solid {c_};background:#FFFFFF;font-family:{MONO if t_[0] != '없' else SANS};font-size:26px;font-weight:700;color:{c_};white-space:nowrap", e(t_)) if c_ else p(f"font-size:30px;color:{GRAY}", "→")
                   for t_, c_ in (("/menu/99", URLC), ("", None), ("find", OR), ("", None), ("undefined", RED), ("", None), ("없는 메뉴예요", RED)))
         + '</div>')
o.append(tag(96, fy + 110, "if가 없으면 다음 줄 menu.name에서 오류가 나요(자바스크립트 11강)", SUB, 2, 26, lead=False))
o.append(caption(530, "지금은 글자 한 줄만 보여 줘요. Next.js의 404 화면으로 보내는 notFound()는 4강에서 배워요", 3, x=1150, w=674, size=26))
W("nf99", o, "없는 번호를 열면 find가 undefined를 돌려줘요. /menu/99를 열면 id가 99인 메뉴가 없어서 find의 결과가 undefined예요. if (!menu)로 먼저 막고 없는 메뉴예요 한 줄을 돌려줘요. 이 if가 없으면 다음 줄의 menu.name에서 자바스크립트 11강에서 본 Cannot read properties of undefined 오류가 나요. 지금은 글자 한 줄이지만, 4강에서는 notFound()로 Next.js의 404 화면을 보여 주는 방법을 배워요." + SHOT + PRET)

o = [sec("badge")] + head(P4, "왼쪽 아래 1 Issue는 화면이 잘 나와도 뜨는 알림이에요")
bb = brow("d_1", 96, 196, 420, h_css=900)
o.append(bb.html())
o.append(box(1, *bb.rect([14, 838, 152, 50], 6), RED, 5, 22))
h_, im_ = crop_img("d_badge-overlay.png", (140, 165, 2060, 950), 640, 196, 1184, rise(2))
o.append(im_)
o.append(tag(640, 196 + h_ + 50, "1 Issue를 누르면 나오는 창이에요. await params 줄을 가리켜요", GRAY, 2, 26, lead=False))
o.append(caption(196 + h_ + 110, "await params로 주소 값을 기다리는 동안 보여 줄 화면이 없다는 뜻이에요", 3, x=640, w=1184, size=28))
o.append(note(640, 196 + h_ + 170, 1184, "개발 서버에서는 화면이 나와도 npm run build는 멈춰요. 4강의 loading.tsx로 풀어요", PAGEC, 28, rise(4)))
W("badge", o, "왼쪽 아래 1 Issue는 화면이 잘 나와도 뜨는 알림이에요. 2강에서 만든 프로젝트는 Cache Components라는 설정이 켜져 있어요. 이 설정에서는 await params처럼 주소의 값을 기다리는 줄이 있으면, 기다리는 동안 보여 줄 화면이 없다고 알려 줘요. 화면은 아메리카노가 맞게 나오고, 터미널에도 같은 문장이 찍혀요. 개발 서버라서 화면이 나오는 거예요. 이대로 npm run build를 치면 이 페이지에서 멈춰요. 같은 폴더에 4강에서 배울 loading.tsx를 하나 두면 알림도 사라지고 build도 끝까지 가요. 4강이 이 알림에서 시작하니 오늘은 그대로 두고 넘어가도 돼요. 지금 열어 보면 오류 창의 버전 옆에 (stale)이 붙어 있을 수 있어요. 더 새 버전의 Next.js가 나왔다는 표시라서 수업은 그대로 해도 돼요." + SHOT + " 오른쪽 창은 1 Issue를 눌러 연 Next.js 개발 도구 창을 실제로 찍은 그림에서 아래쪽 해결 방법 칸을 잘라 냈어요.")

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
P5 = "5. 오류와 함정"

o = [sec("e_404")] + head(P5, "404가 나오면 주소와 page.tsx까지의 길을 한 글자씩 맞춰 봐요")
CW3 = 544
COLS = [("page.tsx가 없어요", "n_menu404", [(0, "menu", "open"), (1, "MenuList.tsx", "tsx", RED)], None, "page.tsx를 만들어요"),
        ("Page.tsx 대문자예요", "n_notice404", [(0, "notice", "open"), (1, "Page.tsx", "tsx", RED)], None, "이름은 소문자 page.tsx예요"),
        ("Link 주소 오타예요", "eh_click", None, F("n_err_href", "app/menu/page.tsx")[11:12], "폴더 이름과 같게 /menu로 적어요")]
for k, (title, shot, items, code, fix) in enumerate(COLS):
    x = 96 + k * (CW3 + 48)
    at = rise(k + 1) if k else ""
    grp = [p(f"position:absolute;left:{x}px;top:200px;font-size:32px;font-weight:900;color:{RED}", e(title))]
    if items:
        tr, ys, th = tree(x, 260, CW3, items, fs=24)
        grp.append(tr)
    else:
        ce = Ed(x, 260, CW3, [l.strip() for l in code], fname="page.tsx", fs=22, path="app › menu")
        grp.append(ce.html())
        grp.append(ce.boxw(None, 0, "/menus/", RED).replace(' data-build-in="box order None"', ""))
        th = ce.h
    b = brow(shot, x, 260 + 190, CW3, h_css=170, y0=420 if shot == "eh_click" else 365)
    grp.append(b.html())
    grp.append(p(f"position:absolute;left:{x}px;top:{450 + b.h + 30}px;width:{CW3}px;font-size:28px;font-weight:700;color:{GR}", "→ " + e(fix)))
    o.append(f'<div{at}>' + "".join(grp) + '</div>')
o.append(caption(860, "404는 \"이 주소에 맞는 page.tsx를 못 찾았어요\"라는 뜻이에요. 오류 메시지가 따로 없어요", 4))
W("e_404", o, "404가 나오면 주소와 page.tsx까지의 길을 한 글자씩 맞춰 봐요. 첫째는 폴더에 page.tsx가 없을 때예요. 둘째는 Page.tsx처럼 대문자로 적었을 때예요. Next.js는 소문자 page.tsx만 찾아요. 셋째는 Link의 주소를 /menus처럼 폴더 이름과 다르게 적었을 때예요. 셋 다 빨간 오류 창 없이 404 This page could not be found만 나와요. 터미널에는 GET 주소 404가 찍혀요." + SHOT)

o = [sec("e_export")] + head(P5, "page.tsx에 export default가 없으면 Runtime Error가 나요")
ew = ed("n_err_files", "app/event/page.tsx", left=96, top=196, w=760, fs=26)
o.append(ew.html())
o.append(ew.boxw(1, 0, "function", RED))
h_, im_ = crop_img("n_event500-overlay.png", (140, 165, 2060, 600), 920, 196, 904, rise(1))
o.append(im_)
L_ = [l for l in SH["n_event500"]["dev"] if l.startswith("⨯") or l.startswith(" GET")]
tl, tH, tcy = term(920, 196 + h_ + 40, 904, [(kind_of(l), l.strip()) for l in L_[:1] + L_[-1:]], fs=18, title="터미널 · npm run dev", attrs=rise(2))
o.append(tl)
fixl = ["export default function Event() {"]
fe = Ed(96, ew.top + ew.h + 60, 760, fixl, fname="page.tsx", fs=26, path="고친 첫 줄", attrs=rise(3))
o.append(fe.html())
o.append(fe.tint(3, 0, 1, GR, 0.30))
o.append(caption(730, "Next.js는 page.tsx가 export default로 내보낸 컴포넌트를 화면으로 써요", 4, x=96, w=1728))
W("e_export", o, "page.tsx에 export default가 없으면 Runtime Error가 나요. 화면에는 The default export is not a React Component in \"/event/page\"가 뜨고, 터미널에도 같은 문장과 GET /event 500이 찍혀요. Next.js는 page.tsx가 export default로 내보낸 컴포넌트를 화면으로 쓰기 때문이에요. React 6강에서 컴포넌트를 내보내던 것처럼 첫 줄에 export default를 붙이면 고쳐져요." + SHOT + " 오류 창은 실제로 찍은 그림에서 오류 카드만 잘라 냈어요." + TERMN + PRET)

o = [sec("e_await")] + head(P5, "await 없이 params.id를 쓰면 빨간 밑줄과 \"없는 메뉴예요\"가 나와요")
ew = ed("n_err_await", "app/menu/[id]/page.tsx", left=96, top=196, w=1060, fs=22, a=3, b=9, squig={5: "id"})
o.append(ew.html())
msg, code = tscm("n_err_await")
o.append(hover(118, ew.cy(5) + 26, 1022, msg, code, 1, 20))
b = brow("ea_2", 1210, 196, 614, h_css=170)
o.append(b.html())
L_ = SH["ea_2"]["dev"][0]
_k = L_.index(" `await`")
_e = L_.index(" Learn more")
tl, tH, tcy = term(96, ew.top + ew.h + 150, 1728, [("err", L_[:_k]), ("err", "  " + L_[_k + 1:_e]), ("err", "  " + L_[_e + 1:])], fs=19, title="터미널 · npm run dev", attrs=rise(2))
o.append(tl)
fe = Ed(1210, 196 + b.h + 40, 614, ["const { id } = await params;"], fname="page.tsx", fs=24, path="고치기", attrs=rise(3))
o.append(fe.html())
o.append(fe.tint(3, 0, 1, GR, 0.30))
o.append(caption(ew.top + ew.h + 150 + tH + 30, "params는 Promise라서 먼저 await로 기다려 꺼낸 다음에 써요", 4, size=28))
W("e_await", o, "await 없이 params.id를 쓰면 빨간 밑줄과 없는 메뉴예요가 나와요. params는 Promise라서 바로 .id를 꺼낼 수 없어요. VS Code는 Property 'id' does not exist on type Promise라고 밑줄을 긋고, 화면은 id를 못 찾아 없는 메뉴예요가 나와요. 터미널에는 params가 Promise이니 await로 풀어서 쓰라는 문장이 찍혀요. const { id } = await params;로 먼저 꺼내면 고쳐져요." + SHOT + TSC + TERMN + " 긴 터미널 줄은 세 줄로 나눠 보여 줘요." + PRET)

o = [sec("e_cmp")] + head(P5, "주소에서 온 글자 id를 숫자와 바로 비교하면 하나도 안 맞아요")
ew = ed("n_err_cmp", "app/menu/[id]/page.tsx", left=96, top=196, w=1060, fs=24, a=8, b=10, squig={1: "m.id === id"})
o.append(ew.html())
msg, code = tscm("n_err_cmp")
o.append(hover(118, ew.cy(1) + 40, 1022, msg, code, 1, 20))
b = brow("ec_2", 1210, 196, 614, h_css=170)
o.append(b.html())
T = [("2 === \"2\"", "false", RED), ("2 === Number(\"2\")", "true", GR)]
for k, (a_, r_, c_) in enumerate(T):
    yy = 560 + k * 90
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:96px;top:{yy}px;width:1060px;height:74px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:600px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK}", e(a_)) + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{c_}", r_) + '</div>')
o.append(note(96, 760, 1060, "자바스크립트 2강에서 본 것처럼 ===는 타입까지 같아야 true예요", None, 28, rise(3)))
o.append(caption(196 + b.h + 30, "오류 창 없이 모든 메뉴가 \"없는 메뉴예요\"가 돼요", 1, RED, x=1210, w=614, size=28))
W("e_cmp", o, "주소에서 온 글자 id를 숫자와 바로 비교하면 하나도 안 맞아요. m.id는 숫자 2이고 id는 글자 \"2\"라서 ===는 늘 false예요. find가 아무것도 찾지 못해서 /menu/2도 없는 메뉴예요가 나와요. 화면에는 오류 창이 없고, VS Code만 두 타입이 겹치지 않는다는 밑줄을 그어 줘요. Number(id)로 바꿔서 비교하면 고쳐져요." + SHOT + TSC + PRET)

# =====================================================================================================================
# Part 6: real cases
# =====================================================================================================================
P6 = "6. 실제 상황"

o = [sec("x_map")] + head(P6, "우리 카페의 폴더와 주소를 한눈에 모아 봐요")
items = [(0, "app", "open"), (1, "about", "open", DIRC), (2, "map", "open", DIRC), (3, "page.tsx", "tsx", PAGEC), (2, "page.tsx", "tsx", PAGEC),
         (1, "menu", "open", DIRC), (2, "[id]", "open", IDC), (3, "page.tsx", "tsx", PAGEC), (2, "page.tsx", "tsx", PAGEC), (1, "layout.tsx", "tsx"), (1, "page.tsx", "tsx", PAGEC),
         (0, "data", "open"), (1, "menus.ts", "tsx")]
tr, ys, th = tree(96, 196, 400, items, fs=24)
o.append(tr)
G = [("r_home", "app/page.tsx"), ("nav_about", "app/about/page.tsx"), ("r_map", "app/about/map/page.tsx"), ("d_list", "app/menu/page.tsx"), ("r_1", "app/menu/[id]/page.tsx"), ("r_4", "app/menu/[id]/page.tsx")]
cells = []
for k, (shot, f_) in enumerate(G):
    x, y = 540 + (k % 3) * 430, 196 + (k // 3) * 390
    b = brow(shot, x, y, 410, h_css=270)
    cells.append(f'<div>{b.html()}' + p(f"position:absolute;left:{x}px;top:{y + b.h + 14}px;width:410px;font-family:{MONO};font-size:20px;font-weight:700;color:{IDC if '[id]' in f_ else PAGEC};white-space:nowrap", e(f_)) + '</div>')
o.append(f'<div{STAGGER(1, 140)}>' + "".join(cells) + '</div>')
o.append(caption(960, "page.tsx 다섯 개로 주소 여덟 개(/menu/1~4 포함)가 생겼어요", 2, x=540, w=1280, size=28))
W("x_map", o, "우리 카페의 폴더와 주소를 한눈에 모아 봐요. page.tsx는 다섯 개예요. 홈, 가게 소개, 오시는 길, 메뉴 목록, 그리고 [id] 폴더의 메뉴 상세예요. [id] 폴더 하나가 /menu/1부터 /menu/4까지 맡으니 주소는 모두 여덟 개예요. data 폴더의 menus.ts는 page.tsx가 아니라서 주소가 없고, 메뉴 목록과 상세가 같이 불러 써요." + SHOT)

o = [sec("x_next")] + head(P6, "상세 페이지에 \"다음 메뉴\" 링크를 붙여요")
ew = ed("n_real", "app/menu/[id]/page.tsx", left=96, top=196, w=1060, fs=21, a=15, b=28)
o.append(ew.html())
o.append(ew.lsp(1, 0, 1, IDC))
o.append(ew.lsp(2, 11, 1, LINKC))
o.append(tag(96, ew.top + ew.h + 44, "id가 하나 큰 메뉴를 찾아서, 있으면 그 주소로 Link를 만들어요", SUB, 2, 26, lead=False))
for k, shot in enumerate(("r_1", "r_next", "r_4")):
    y = 196 + k * 250
    b = brow(shot, 1240, y, 440, h_css=206, y0=60, attrs=rise(k + 2) if k else "")
    o.append(b.html())
    if k == 0:
        a_ = next(x for x in dom("r_1")["a"] if x["text"].startswith("다음"))["rect"]
        cx_, cy_ = b.pt(a_[0] + a_[2] * 0.85, a_[1] + a_[3] * 0.9)
        o.append(cursor(3, cx_, cy_))
o.append(tag(1240, 196 + 2 * 250 + b.h + 30, "마지막 녹차에는 다음 링크가 없어요", GRAY, 4, 24, lead=False))
o.append(caption(850, "같은 [id] 페이지가 메뉴마다 다른 다음 주소를 만들어요", 4, size=28, w=1060))
W("x_next", o, "상세 페이지에 다음 메뉴 링크를 붙여요. 지금 메뉴보다 id가 하나 큰 메뉴를 find로 찾고, 있으면 React 8강에서 본 &&로 Link를 그려요. 주소는 템플릿 문자열로 /menu/ 뒤에 next.id를 붙여요. 아메리카노에서 다음: 라떼를 누르면 /menu/2로 옮겨 가요. 마지막 녹차는 다음 메뉴가 없어서 링크가 안 나와요." + SHOT + PRET)

o = [sec("x_share")] + head(P6, "주소가 화면을 기억해서, 새로고침해도 같은 메뉴가 열려요")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:32px;font-weight:900;color:{GRAY}", "1파트 React 앱"))
o.append(p(f"position:absolute;left:984px;top:200px;font-size:32px;font-weight:900;color:{RC}", "Next.js 앱"))
bv = brow("v_reload", 96, 260, 840, h_css=280, vite=True)
o.append(bv.html())
bn = brow("d_share", 984, 260, 840, h_css=280, attrs=rise(1))
o.append(bn.html())
o.append(keys(None, 600, 196, "F5", 26).replace(f' data-build-in="stagger order None" data-gap="160"', ""))
o.append(keys(1, 1500, 196, "F5", 26))
o.append(tag(96, 260 + bv.h + 50, "메뉴를 보다가 새로고침하면 홈으로 돌아가요", RED, None, 28, lead=False))
o.append(tag(984, 260 + bn.h + 50, "/menu/3을 새로고침해도 모카 그대로예요", GR, 1, 28, lead=False))
o.append(caption(820, "주소를 메모해 두거나 친구에게 보내도, 그 주소로 같은 메뉴가 바로 열려요", 2))
W("x_share", o, "주소가 화면을 기억해서, 새로고침해도 같은 메뉴가 열려요. 1파트의 React 앱은 메뉴를 보다가 새로고침하면 홈으로 돌아갔어요. Next.js 앱에서 /menu/3을 열고 새로고침하면 모카가 그대로 나와요. 화면이 주소에 적혀 있어서예요. 그래서 이 주소를 메모해 두거나 친구에게 보내도 같은 메뉴가 바로 열려요." + SHOT)

# =====================================================================================================================
# wrap
# =====================================================================================================================
o = [sec("recap")] + head("정리", "하고 싶은 일마다 만드는 것")
R = [("새 페이지 하나", "app/about/page.tsx", "/about", PAGEC), ("페이지 안의 페이지", "app/about/map/page.tsx", "/about/map", PAGEC),
     ("메뉴마다 상세 페이지", "app/menu/[id]/page.tsx  +  await params", "/menu/1 …", IDC), ("페이지 옮기기", '<Link href="/menu">메뉴</Link>', "", LINKC),
     ("모든 페이지에 메뉴 줄", "app/layout.tsx의 nav", "", SLATE), ("화면에 쓰는 다른 파일", "같은 폴더에 두기 (page.tsx만 열려요)", "주소 없음", GRAY)]
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:row;font-size:24px;font-weight:700;color:{GRAY}">'
         + p("width:440px", "하고 싶은 일") + p("width:880px", "만드는 것") + p("", "주소") + '</div>')
for k, (a_, b_, c_, col) in enumerate(R):
    yy = 250 + k * 96
    o.append(f'<div{WIPE(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:440px;font-size:30px;font-weight:700;color:{INK}", e(a_))
             + p(f"width:880px;font-family:{MONO};font-size:26px;font-weight:700;color:{col};white-space:pre", e(b_))
             + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{URLC if c_ != '주소 없음' else GRAY};white-space:nowrap", e(c_)) + '</div>')
o.append(caption(860, "주소가 바뀌면 폴더 길을, 화면이 바뀌면 그 폴더의 page.tsx를 고쳐요", 2))
W("recap", o, "하고 싶은 일마다 만드는 것을 모았어요. 새 페이지는 폴더와 page.tsx, 페이지 안의 페이지는 폴더 안의 폴더예요. 메뉴마다 상세 페이지는 [id] 폴더 하나에 await params로 값을 꺼내요. 페이지를 옮길 땐 a 대신 Link를 쓰고, 모든 페이지에 나오는 메뉴 줄은 layout.tsx에 한 번 적어요. 화면에 쓰는 다른 파일은 같은 폴더에 둬도 주소가 생기지 않아요.")

o = [sec("next97")] + head("다음 챕터", "오늘 남은 숙제는 4강의 약속된 파일들이 풀어요")
N = [("layout.tsx", "메뉴 줄을 모든 페이지에 한 번만", "3파트의 nav", SLATE), ("loading.tsx", "기다리는 동안 보여 줄 화면", "4파트의 1 Issue 알림", SLATE),
     ("not-found.tsx", "없는 주소와 없는 메뉴의 화면", "4파트의 \"없는 메뉴예요\"", SLATE), ("error.tsx", "오류가 났을 때 보여 줄 화면", "5파트의 Runtime Error", SLATE)]
cards = []
for k, (f_, what, seen, col) in enumerate(N):
    x, y = 96 + (k % 2) * 884, 210 + (k // 2) * 300
    cards.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:260px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:2px solid {LINE};padding:32px 36px">'
                 + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:{PAGEC if False else col}", e(f_))
                 + p(f"margin-top:16px;font-size:30px;font-weight:700;color:{INK}", e(what))
                 + p(f"margin-top:14px;font-size:24px;color:{GRAY}", "오늘 본 곳: " + e(seen)) + '</div>')
o.append(f'<div{STAGGER(1, 140)}>' + "".join(cards) + '</div>')
o.append(caption(850, "page.tsx 옆에 이 파일들을 두기만 하면 Next.js가 알아서 써요", 2))
W("next97", o, "오늘 남은 숙제는 4강의 약속된 파일들이 풀어요. 메뉴 줄을 둔 layout.tsx가 정확히 무슨 일을 하는지, 1 Issue 알림을 없애는 loading.tsx, 없는 메뉴를 Next.js의 404 화면으로 보여 주는 not-found.tsx, 오류가 났을 때 보여 줄 error.tsx를 하나씩 봐요. 모두 page.tsx 옆에 정해진 이름으로 두기만 하면 Next.js가 알아서 써요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", BL, "주소가 하나뿐인 앱", "why", "goal"), ("Archive", OR, "폴더가 곧 주소", "start", "c56"),
         ("Link", PUR, "Link로 페이지 옮기기", "linkwhy", "history"), ("Key", TEAL, "[id]로 메뉴 상세 페이지", "dynwhy", "badge"),
         ("Warning", RED, "오류와 함정", "e_404", "e_cmp"), ("Star", GR, "실제 상황", "x_map", "x_share")]
SECTIONS["p1"] = {"description": "주소가 하나뿐인 앱", "start": "why"}
SECTIONS["p2"] = {"description": "폴더가 곧 주소", "start": "start"}
SECTIONS["p3"] = {"description": "Link로 페이지 옮기기", "start": "linkwhy"}
SECTIONS["p4"] = {"description": "[id]로 메뉴 상세 페이지", "start": "dynwhy"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "e_404"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "x_map"}
SECTIONS["wrap"] = {"description": "정리", "start": "recap"}
want = ["cover", "toc", "why", "why2", "big", "goal", "start", "about", "rule", "pageonly", "nested", "c56", "linkwhy", "linkcode", "navlayout", "history",
        "dynwhy", "dynmin", "params", "find", "listlink", "nf99", "badge", "e_404", "e_export", "e_await", "e_cmp", "x_map", "x_next", "x_share", "recap", "next97"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("recap", 0)}–{page.get("next97", 0)}쪽은 정리와 다음 챕터예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 React만으로 만든 앱이 화면이 바뀌어도 주소가 그대로인 장면에서 시작해요. 2파트는 app 폴더에 폴더와 page.tsx를 만들어 주소를 하나씩 늘려요. 3파트는 a 대신 Link로 페이지를 옮기고, 메뉴 줄을 layout.tsx에 한 번만 적어요. 4파트는 [id] 폴더 하나로 메뉴마다 상세 페이지를 만들어요. 5파트는 자주 나는 오류 네 가지, 6파트는 실제 상황 세 가지예요. 끝에서 4강으로 이어지는 내용을 봐요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T05:00:00Z"}, "lists": "js", "title": "파일 기반 라우팅", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
