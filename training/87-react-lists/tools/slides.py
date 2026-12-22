# Slides of the list deck (87), cover to part 2. Run through gen.py, which defines the helpers.

KEYWARN = ("Each child in a list should have a unique \"key\" prop.\n\nCheck the render method of `MenuList`. "
           "See https://react.dev/link/warning-keys for more information.")
CARD_ROLE = {"menus": DATA, "map": MAPC, "MenuCard": CARDC, "key": KEYC}


def proj_items(comps, data=False, colored=(), extra_attrs=None):
    """The my-cafe tree in the VS Code explorer."""
    ea = extra_attrs or {}
    it = [(0, "node_modules", "dir", None), (0, "public", "dir", None), (0, "src", "open", None), (1, "assets", "dir", None)]
    it.append((1, "components", "open", None))
    for c in comps:
        it.append((2, c, "tsx", colored.get(c) if isinstance(colored, dict) else None, ea.get(c, "")))
    if data:
        it.append((1, "data", "open", DATA, ea.get("data", "")))
        it.append((2, "menu.ts", "file", DATA, ea.get("menu.ts", "")))
    it += [(1, "App.tsx", "tsx", None), (1, "index.css", "file", None), (1, "main.tsx", "tsx", None)]
    return it


def term(x, y, w, lines, fs=26, attrs="", title="TERMINAL"):
    """VS Code's terminal panel. lines: html strings."""
    rows = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.55;color:#CCCCCC;white-space:pre", l) for l in lines)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;border-radius:14px;background:#181818;padding:16px 26px 20px">'
            + p(f"font-family:{SANS};font-size:17px;font-weight:700;letter-spacing:1px;color:#BBBBBB;margin-bottom:10px", title) + rows + '</div>')


def card_chip(x, y, w, name, price, color=CARDC, attrs="", fs=24, h=64, badge=False):
    b = (f'<span style="margin-left:12px;padding:2px 10px;border-radius:999px;background:#FDE2E2;color:#B42318;font-size:{fs - 6}px;font-weight:700">품절</span>' if badge else "")
    return (f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {color};display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 20px">'
            + p(f"font-size:{fs}px;font-weight:700;color:{INK};white-space:nowrap", e(name) + b)
            + p(f"margin-left:auto;font-size:{fs - 2}px;color:{SUB};white-space:nowrap", f"{price}원") + '</div>')


def fade_foot(x, y, w, h=120, bg="#F6F5F1"):
    return f'<div style="position:absolute;left:{x}px;top:{y - h}px;width:{w}px;height:{h}px;background:linear-gradient(rgba(246,245,241,0),{bg})"></div>'


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 8강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.24;color:#F6F5F1">리스트 렌더링<br>(map)</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">메뉴 데이터를 배열로 떼어 두고<br>map으로 카드를 한 번에 그려요</p>']
AX, AY = 1200, 250
COV = [("아메리카노", 4500), ("라떼", 5000), ("모카", 5500), ("녹차", 4800)]
cov.append(p(f"position:absolute;left:{AX}px;top:{AY - 56}px;font-family:{MONO};font-size:26px;font-weight:700;color:#7FA6F2", "menus", rise(2)))
for k, (n, pr) in enumerate(COV):
    cov.append(p(f"position:absolute;left:{AX}px;top:{AY + k * 130}px;width:200px;height:96px;box-sizing:border-box;border-radius:12px;border:3px solid #7FA6F2;background:#252C3A;font-size:24px;font-weight:700;color:#DCE6FA;line-height:90px;text-align:center;white-space:nowrap", e(n), f' id="cov-row{k}"' + rise(2) + DELAY(k * 70)))
cov.append(arrow(AX + 214, AY + 238, AX + 306, AY + 238, "#E79A2C", 3, 6, 18))
cov.append(p(f"position:absolute;left:{AX + 210}px;top:{AY + 186}px;width:100px;text-align:center;font-family:{MONO};font-size:22px;font-weight:700;color:#E79A2C", ".map()", fade(3)))
for k, (n, pr) in enumerate(COV):
    cov.append(f'<div{fly(4, f"cov-row{k}")}{DELAY(k * 90)} style="position:absolute;left:{AX + 320}px;top:{AY + k * 130}px;width:300px;height:110px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid #5BC48A;padding:14px 20px">'
               + p(f"font-size:26px;font-weight:700;color:#7A3E12", e(n)) + p(f"margin-top:4px;font-size:20px;color:#B4651A", f"{pr}원") + '</div>')
cov.append(p(f"position:absolute;left:{AX + 320}px;top:{AY - 56}px;font-family:{MONO};font-size:26px;font-weight:700;color:#5BC48A", "&lt;MenuCard /&gt; × 4", fade(4)))
W("cover", cov, "오늘은 같은 모양의 카드를 여러 장 그리는 방법을 배워요. 7강에서 MenuCard에 이름과 가격을 넘겨 카드 세 장을 만들었어요. 그런데 카드 줄은 여전히 메뉴 수만큼 손으로 적었어요. 오늘은 메뉴 데이터를 배열로 떼어 두고, 자바스크립트 5강에서 배운 map으로 카드를 한 번에 그려요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. 왜 map인가요"
o = [sec("why")] + head(P1, "메뉴가 20개면 MenuCard 줄도 20줄이에요")
ew = ed("why20", "components/MenuList.tsx", top=196, w=1060, fs=16)
o.append(ew.html())
i0 = ew.find("<MenuCard")
o.append(ew.tint(1, i0, 20, CARDC, 0.18))
o.append(tag(ew.left + 640, ew.cy(i0 + 10), "같은 모양 20줄", CARDC, 1, 30, lead=False))
bw = Browser(1220, 196, 604, "why20", h_css=520)
o.append(bw.html())
o.append(fade_foot(1220, 196 + bw.h, 604, 160))
o.append(chip(1500, 196 + bw.h - 70, "카드 20장 ↓", CARDC, rise(2), 26, mono=False))
o.append(note(1220, 196 + bw.h + 40, 604, "메뉴를 하나 더하면 이 줄을 또 복사해요.<br>메뉴판이 길어질수록 파일도 길어져요.", INK, 30, rise(3)))
W("why", o, "7강에서 MenuCard에 name과 price를 넘겨 카드를 만들었어요. 메뉴가 셋일 때는 세 줄이면 됐어요. 그런데 우리 카페 메뉴가 20개로 늘었어요. MenuList.tsx에 MenuCard 줄을 20번 적었어요. 화면은 잘 나와요. 오른쪽 화면은 카드가 길게 이어져서 위쪽만 보여요. 메뉴가 하나 늘 때마다 줄을 복사해 붙이고, 이름과 가격을 고쳐야 해요. 메뉴 하나를 빼려면 20줄 중에서 그 줄을 찾아 지워야 해요." + SHOT + PRET, ("p1", "왜 map인가요"))

# same shape, different values
o = [sec("same")] + head(P1, "줄마다 같은 건 모양이고, 다른 건 이름과 가격뿐이에요")
SL = [("아메리카노", 4500), ("라떼", 5000), ("모카", 5500)]
FS = 34
for k, (n, pr) in enumerate(SL):
    y = 230 + k * 74
    o.append(p(f"position:absolute;left:150px;top:{y}px;font-family:{MONO};font-size:{FS}px;color:{GRAY};white-space:pre",
               f'&lt;MenuCard name="<span id="v-n{k}" style="color:{DATA};font-weight:700">{e(n)}</span>" price={{<span id="v-p{k}" style="color:{DATA};font-weight:700">{pr}</span>}} /&gt;'))
o.append(f'<div{fade(1)} style="position:absolute;left:120px;top:214px;width:1100px;height:236px;box-sizing:border-box;border:3px dashed {GRAY};border-radius:16px"></div>')
o.append(tag(1250, 330, "회색: 세 줄이 똑같아요", GRAY, 1, 28))
o.append(tag(1250, 380, "파랑: 줄마다 달라요", DATA, 1, 28))
# split: shape once, values as a table
o.append(p(f"position:absolute;left:150px;top:540px;font-size:30px;font-weight:700;color:{CARDC}", "모양은 한 번만", rise(2)))
o.append(p(f"position:absolute;left:150px;top:600px;padding:22px 30px;border-radius:14px;background:#FFFFFF;border:3px solid {CARDC};font-family:{MONO};font-size:32px;color:{INK};white-space:pre",
           f'&lt;MenuCard name={{<span style="color:{DATA}">?</span>}} price={{<span style="color:{DATA}">?</span>}} /&gt;', rise(2)))
o.append(p(f"position:absolute;left:1060px;top:540px;font-size:30px;font-weight:700;color:{DATA}", "값은 표 하나에", rise(3)))
TX = 1060
o.append(f'<div{rise(3)} style="position:absolute;left:{TX}px;top:600px;width:700px;height:300px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {DATA}"></div>')
o.append(p(f"position:absolute;left:{TX + 30}px;top:618px;font-size:22px;font-weight:700;color:{GRAY}", "name", rise(3)))
o.append(p(f"position:absolute;left:{TX + 420}px;top:618px;font-size:22px;font-weight:700;color:{GRAY}", "price", rise(3)))
for k, (n, pr) in enumerate(SL):
    y = 672 + k * 72
    o.append(p(f"position:absolute;left:{TX + 30}px;top:{y}px;font-size:32px;font-weight:700;color:{DATA};white-space:nowrap", e(n), fly(4, f"v-n{k}") + DELAY(k * 80)))
    o.append(p(f"position:absolute;left:{TX + 420}px;top:{y}px;font-family:{MONO};font-size:32px;font-weight:700;color:{DATA}", str(pr), fly(4, f"v-p{k}") + DELAY(k * 80)))
o.append(tag(96, 960, "모양과 값을 나누면, 값의 줄 수만큼 모양을 찍어 내면 돼요", INK, 5, 30, lead=False))
W("same", o, "카드 줄 세 개를 크게 놓고 비교해 봐요. 회색 부분, 곧 MenuCard 태그와 name, price라는 칸 이름은 세 줄이 똑같아요. 파란색 이름과 가격만 줄마다 달라요. 그러면 둘을 나눠 볼 수 있어요. 모양은 MenuCard 한 줄로 한 번만 적고, 값은 메뉴마다 한 줄씩 표에 모아요. 그다음 표의 줄마다 모양을 하나씩 찍어 내면 카드가 표의 줄 수만큼 나와요. 이 찍어 내는 일을 자바스크립트 5강에서 배운 map이 해 줘요.")

# big picture
o = [sec("big")] + head(P1, "데이터 배열을 map에 넣으면 카드 배열이 나와요")
DX, DY = 96, 260
o.append(p(f"position:absolute;left:{DX}px;top:{DY - 50}px;font-size:26px;font-weight:700;color:{DATA}", "menus (데이터)", rise(1)))
F4 = [(1, "아메리카노", 4500), (2, "라떼", 5000), (3, "모카", 5500), (4, "녹차", 4800)]
for k, (i, n, pr) in enumerate(F4):
    o.append(p(f"position:absolute;left:{DX}px;top:{DY + k * 96}px;width:550px;height:76px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {DATA};font-family:{MONO};font-size:20px;line-height:70px;padding-left:18px;color:{INK};white-space:nowrap",
               f'{{ id: {i}, name: "<b style="color:{DATA}">{e(n)}</b>", price: {pr} }}', rise(1) + DELAY(k * 60)))
MX = 650
o.append(arrow(DX + 560, DY + 186, MX + 40, DY + 186, MAPC, 2, 5, 18, wipe=True))
o.append(f'<div{rise(2)} style="position:absolute;left:{MX + 50}px;top:{DY + 110}px;width:370px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFF4E5;border:4px solid {MAPC};display:flex;flex-direction:column;justify-content:center;padding-left:26px">'
         + p(f"font-family:{MONO};font-size:31px;font-weight:700;color:{MAPC}", ".map((m) =&gt; …)") + p(f"margin-top:6px;font-size:22px;color:{SUB}", "칸마다 한 번씩 카드를 돌려줘요") + '</div>')
CX = 1160
o.append(arrow(MX + 430, DY + 186, CX - 14, DY + 186, MAPC, 3, 5, 18, wipe=True))
o.append(p(f"position:absolute;left:{CX}px;top:{DY - 50}px;font-size:26px;font-weight:700;color:{CARDC}", "카드 배열", rise(3)))
for k, (i, n, pr) in enumerate(F4):
    o.append(p(f"position:absolute;left:{CX}px;top:{DY + k * 96}px;width:620px;height:76px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {CARDC};font-family:{MONO};font-size:22px;line-height:70px;padding-left:20px;color:{INK};white-space:nowrap",
               f'&lt;<span style="color:{CARDC};font-weight:700">MenuCard</span> name="{e(n)}" price={{{pr}}} /&gt;', rise(3) + DELAY(k * 80)))
o.append(p(f"position:absolute;left:{CX}px;top:{DY + 4 * 96 + 20}px;font-size:26px;color:{SUB};white-space:nowrap", "React가 배열 속 카드를 차례로 화면에 그려요", rise(4)))
o.append(tag(96, 960, "메뉴를 더하거나 빼면 데이터만 고쳐요. 카드 줄은 map이 맞춰요", INK, 5, 30, lead=False))
W("big", o, "오늘 만들 흐름을 그림 한 장으로 봐요. 왼쪽은 메뉴 데이터예요. 메뉴 하나가 객체 하나이고, 객체들이 배열 menus에 들어 있어요. 가운데 map이 배열의 칸을 하나씩 꺼내서 MenuCard 하나로 바꿔 돌려줘요. 그러면 오른쪽처럼 카드가 든 새 배열이 나와요. JSX 안에 이 배열을 놓으면 React가 안에 든 카드를 차례로 화면에 그려요. 메뉴가 넷이면 카드도 넷, 스무 개면 스무 개예요. 메뉴를 바꿀 때는 왼쪽 데이터만 고치면 돼요.")

# =====================================================================================================================
# Part 2: map
# =====================================================================================================================
P2 = "2. 배열을 map으로 그려요"
o = [sec("mapnode")] + head(P2, "자바스크립트 5강의 map을 다시 봐요. 칸마다 함수를 불러 새 배열을 만들어요")
NODE = ["const prices = [4500, 5000, 5500];", "const up = prices.map((p) => p + 500);", "console.log(up);"]
en = Ed(96, 196, 980, NODE, fname="main.js", fs=28, path="js-basics › main.js")
o.append(en.html())
o.append(en.under(1, 1, "prices.map((p) => p + 500)", MAPC))
Y = '<span style="color:#E5C07B">'
o.append(term(1140, 196, 684, ["<span style='color:#89D185'>$</span> node main.js", f"[ {Y}5000</span>, {Y}5500</span>, {Y}6000</span> ]"], 28, rise(2)))
o.append(sat_label(1140, 400, "자바스크립트 5강에서 Node로 실행한 실제 출력", GRAY, rise(2)))
# per-item mapping
RX, RY = 96, 560
for k, (a_, b_) in enumerate([(4500, 5000), (5000, 5500), (5500, 6000)]):
    x = RX + k * 300
    o.append(chip(x, RY, str(a_), DATA, rise(3) + DELAY(k * 120), 34))
    o.append(arrow(x + 70, RY + 70, x + 70, RY + 140, MAPC, 3, 4, 14))
    o.append(p(f"position:absolute;left:{x + 90}px;top:{RY + 84}px;font-family:{MONO};font-size:22px;color:{MAPC}", "+ 500", fade(3) + DELAY(k * 120)))
    o.append(chip(x, RY + 150, str(b_), MAPC, rise(3) + DELAY(k * 120 + 60), 34))
o.append(note(1000, RY - 6, 824, "map은 배열의 칸을 하나씩 함수에 넣고<br>함수가 돌려준 값을 모아 <b>새 배열</b>을 만들어요.<br>원래 배열 prices는 그대로예요.", INK, 30, rise(4)))
o.append(note(1000, RY + 190, 824, "함수가 숫자 대신 <b style='color:#1F8A4C'>화면 조각</b>을 돌려주면?<br>화면 조각이 든 배열이 나와요.", INK, 30, rise(5)))
W("mapnode", o, "자바스크립트 5강에서 배운 map을 다시 봐요. VS Code 터미널에서 node main.js로 돌린 코드예요. prices.map에 화살표 함수를 넘기면, map이 4500, 5000, 5500을 하나씩 p에 넣어 함수를 불러요. 함수가 돌려준 5000, 5500, 6000을 모아 새 배열을 만들어요. 원래 prices 배열은 그대로예요. 이 함수가 숫자 대신 화면 조각, 곧 JSX를 돌려주면 어떻게 될까요? 화면 조각이 든 배열이 나와요. React는 이 배열을 받아 화면에 차례로 그려요. 출력은 Node.js로 실제로 실행한 결과예요.", ("p2", "배열을 map으로 그려요"))

# smallest: names -> <p>
o = [sec("smallest")] + head(P2, "JSX의 { } 안에서 map을 부르면 배열 칸 수만큼 태그가 나와요")
es = ed("names", "components/MenuList.tsx", top=196, w=1100, fs=26)
o.append(es.html())
i_names = es.find("const names")
i_map = es.find("names.map")
i_p = es.find("<p ")
o.append(es.tint(1, i_names, 1, DATA, 0.22))
o.append(tag(es.end(i_names) + 30, es.cy(i_names), "이름 세 개가 든 배열", DATA, 1, 24))
o.append(es.boxw(2, i_map, "{", COND))
o.append(tag(es.end(i_map) + 30, es.cy(i_map), "{ } 안은 JS 칸 (7강의 {price}처럼)", COND, 2, 24))
o.append(es.tint(3, i_p, 1, MAPC, 0.22))
o.append(tag(es.left, es.top + es.h + 40, "칸 하나가 name에 들어오고, <p> 하나를 돌려줘요", MAPC, 3, 28, lead=False))
bs = Browser(1250, 196, 574, "names", h_css=330)
o.append(bs.html())
for r in dom("names")["p"][1:4]:
    o.append(box(4, *bs.rect(r["rect"], 4), MAPC, 4, 8))
o.append(console(1250, 196 + bs.h + 30, 574, [("error", KEYWARN, "")], 18, rise(5)))
o.append(sat_label(1250, 196 + bs.h + 300, "Console에 빨간 경고가 하나 떠요. 다음 장에서 고쳐요", RED, rise(5)))
o.append(why("배열에 이름을 하나 더하면 태그 줄을 안 적어도 화면이 따라 늘어요.", 6))
W("smallest", o, "가장 짧은 예부터 해 봐요. MenuList 함수 안에 이름 세 개가 든 배열 names를 만들어요. return 안에서 중괄호를 열고 names.map을 불러요. 7강에서 {price}처럼 중괄호 안에 JS 값을 넣었죠. 여기서는 그 칸에 map을 넣었어요. map에 넘긴 화살표 함수는 이름 하나를 name으로 받아서 p 태그 하나를 돌려줘요. 화살표 뒤 괄호는 여러 줄 JSX를 돌려줄 때 감싸는 괄호예요. 화면에 이름 세 줄이 나왔어요. 그런데 F12를 눌러 Console을 보면 빨간 경고가 하나 있어요. key라는 것이 없다는 뜻이에요. 다음 장에서 고쳐요." + SHOT + PRET + CONS)

# key
o = [sec("keyfix")] + head(P2, "map이 돌려주는 태그에는 key를 붙여요")
ek = ed("names_key", "components/MenuList.tsx", top=196, w=1100, fs=24)
o.append(ek.html())
i_k = ek.find("key=")
o.append(ek.boxw(1, i_k, "key={name}", KEYC))
o.append(tag(ek.left, ek.top + ek.h + 40, "key: 칸마다 다른 값", KEYC, 1, 28, lead=False))
o.append(console(1250, 196, 574, [("info", "경고 없음", "")], 22, rise(2)))
o.append(sat_label(1250, 300, "저장하고 새로 고치니 경고가 사라졌어요", CARDC, rise(2)))
RULE = [("무엇을", "목록 안에서 서로 겹치지 않는 값"), ("어디에", "map이 돌려주는 맨 바깥 태그"), ("왜", "React가 어느 줄이 어느 데이터인지 알아보려고")]
for k, (a_, b_) in enumerate(RULE):
    y = 400 + k * 110
    o.append(f'<div{rise(3)}{DELAY(k * 80)} style="position:absolute;left:1250px;top:{y}px;width:574px;height:96px;display:flex;flex-direction:column;justify-content:center;border-top:2px solid {LINE}">'
             + p(f"font-size:22px;font-weight:700;color:{KEYC}", a_) + p(f"font-size:26px;color:{INK}", e(b_)) + '</div>')
o.append(note(96, ek.top + ek.h + 90, 1100, "key는 화면에 보이지 않아요. 3파트에서 key가 무슨 일을 하는지 자세히 봐요.", SUB, 26, rise(4)))
o.append(why("key가 있어야 목록이 바뀔 때 React가 카드를 헷갈리지 않아요.", 5))
W("keyfix", o, "Console 경고가 말한 key를 붙여요. map이 돌려주는 p 태그에 key={name}을 적었어요. key는 목록 안에서 줄마다 달라야 해요. 지금은 이름이 겹치지 않으니 이름을 썼어요. 저장하고 새로 고치니 경고가 사라졌어요. key는 화면에 보이지 않아요. React가 목록의 어느 줄이 어느 데이터인지 알아보는 데만 써요. 왜 필요한지는 3파트에서 실제로 틀린 장면을 보며 이야기해요." + PRET)

# objects -> MenuCard
o = [sec("objects")] + head(P2, "메뉴 하나를 객체 하나로 두고, m.name과 m.price를 카드에 넘겨요")
eo = ed("objects", "components/MenuList.tsx", top=196, w=1180, fs=22)
o.append(eo.html())
i_arr = eo.find("const menus")
o.append(eo.tint(1, i_arr, 5, DATA, 0.18))
o.append(tag(eo.end(i_arr + 1) + 30, eo.cy(i_arr + 1), "메뉴 하나 = 객체 하나 (자바스크립트 5강)", DATA, 1, 24))
i_mm = eo.find("menus.map")
o.append(eo.under(2, i_mm, "(m)", MAPC))
o.append(tag(eo.end(i_mm) + 30, eo.cy(i_mm), "m에 객체가 하나씩 들어와요", MAPC, 2, 24))
i_mc = eo.find("<MenuCard")
for w_, c_ in (("key={m.id}", KEYC), ("name={m.name}", CARDC), ("price={m.price}", CARDC)):
    o.append(eo.boxw(3, i_mc, w_, c_))
o.append(tag(eo.left, eo.top + eo.h + 40, "key에는 겹치지 않는 번호 id를, props에는 m의 칸을 넘겨요", CARDC, 3, 26, lead=False))
bo = Browser(1330, 196, 494, "objects", h_css=640)
o.append(bo.html())
o.append(fade_foot(1330, 196 + bo.h, 494, 120))
W("objects", o, "이번엔 이름과 가격을 같이 담아요. 메뉴 하나를 객체 하나로 만들어 배열 menus에 넣었어요. 자바스크립트 5강의 장바구니처럼 객체가 든 배열이에요. 객체마다 겹치지 않는 번호 id도 넣었어요. map의 m에는 객체가 하나씩 들어와요. 그래서 m.name으로 이름을, m.price로 가격을 꺼내 MenuCard의 props로 넘겨요. key에는 이름 대신 id를 넣었어요. 이름은 바뀔 수 있지만 번호는 그 메뉴에 붙어 다니기 때문이에요. 화면은 7강과 같은 카드 세 장이에요. 다른 점은 카드 줄을 한 번만 적었다는 것이에요." + SHOT + PRET)

# how map runs
o = [sec("howruns")] + head(P2, "map은 칸마다 함수를 한 번씩 불러 카드를 하나씩 만들어요")
o.append(p(f"position:absolute;left:96px;top:200px;padding:16px 26px;border-radius:12px;background:#1F1F1F;font-family:{MONO};font-size:28px;white-space:pre", "".join(tsx_lines(["menus.map((m) => <MenuCard key={m.id} name={m.name} price={m.price} />)"]))))
STEPS = [(1, "아메리카노", 4500), (2, "라떼", 5000), (3, "모카", 5500)]
for k, (i, n, pr) in enumerate(STEPS):
    y = 330 + k * 150
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:24px;font-weight:700;color:{GRAY}", f"{k + 1}번째", rise(k + 1)))
    o.append(p(f"position:absolute;left:96px;top:{y + 38}px;width:640px;height:72px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {DATA};font-family:{MONO};font-size:23px;line-height:66px;padding-left:18px;color:{INK};white-space:nowrap",
               f'<span style="color:{MAPC};font-weight:700">m</span> = {{ id: {i}, name: "{e(n)}", price: {pr} }}', rise(k + 1)))
    o.append(arrow(750, y + 74, 830, y + 74, MAPC, k + 1, 4, 14))
    o.append(p(f"position:absolute;left:850px;top:{y + 38}px;width:820px;height:72px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:3px solid {CARDC};font-family:{MONO};font-size:23px;line-height:66px;padding-left:18px;color:{INK};white-space:nowrap",
               f'&lt;<span style="color:{CARDC};font-weight:700">MenuCard</span> key={{{i}}} name="{e(n)}" price={{{pr}}} /&gt;', rise(k + 1)))
    o.append(run(k + 1, 86, y + 30, 1600, 90))
o.append(run_off(4))
o.append(f'<div{fade(4)} style="position:absolute;left:836px;top:356px;width:6px;height:412px;border-radius:3px;background:{CARDC}"></div>')
o.append(f'<div{fade(4)} style="position:absolute;left:1684px;top:356px;width:6px;height:412px;border-radius:3px;background:{CARDC}"></div>')
o.append(tag(850, 830, "[ ] 세 칸이 모여 새 배열 하나 → React가 차례로 그려요", CARDC, 4, 28, lead=False))
o.append(note(96, 900, 1700, "menus 배열은 바뀌지 않아요. map은 새 배열을 만들어 돌려줄 뿐이에요.", SUB, 26, rise(5)))
W("howruns", o, "map이 실제로 어떻게 도는지 한 칸씩 따라가 봐요. 첫 번째로 m에 아메리카노 객체가 들어가요. 화살표 함수가 MenuCard 하나를 돌려줘요. key는 1, name은 아메리카노, price는 4500이에요. 두 번째로 m에 라떼 객체가 들어가고 라떼 카드가 나와요. 세 번째는 모카예요. 칸이 셋이니 함수도 세 번 불려요. map은 돌려받은 카드 세 개를 새 배열에 모아요. JSX 안에 놓인 이 배열을 React가 차례로 화면에 그려요. 자바스크립트 3강의 for 반복처럼 칸마다 한 번씩 도는 것이에요.")

# data file
o = [sec("datafile")] + head(P2, "메뉴 데이터는 src/data/menu.ts로 따로 떼어 내요")
xh, xys, xhh = explorer(96, 196, 420, proj_items(["Footer.tsx", "Header.tsx", "MenuCard.tsx", "MenuList.tsx", "OrderButton.tsx"], data=True,
                                              extra_attrs={"data": rise(1), "menu.ts": rise(1)}), fs=22)
o.append(xh)
ed1 = ed("datafile", "data/menu.ts", left=560, top=196, w=1264, fs=24)
o.append(f'<div{rise(1)}>' + ed1.html() + '</div>')
o.append(ed1.tint(2, 0, 5, DATA, 0.16))
o.append(tag(ed1.end(1) + 60, ed1.cy(1), "칸 이름과 타입 약속 (4강)", DATA, 2, 24))
i_ex = ed1.find("export const")
o.append(ed1.under(3, i_ex, "Menu[]", DATA))
o.append(tag(ed1.end(i_ex) + 30, ed1.cy(i_ex), "Menu가 여러 개 든 배열", DATA, 3, 24))
ed2 = ed("datafile", "components/MenuList.tsx", left=560, top=ed1.top + ed1.h + 24, w=1264, fs=22, a=0, b=2)
o.append(f'<div{rise(4)}>' + ed2.html() + '</div>')
o.append(ed2.boxw(4, 1, "{ menus }", DATA))
o.append(tag(ed2.end(1) + 30, ed2.cy(1), "이름 붙여 내보낸 건 중괄호 (6강)", DATA, 4, 22))
o.append(note(560, ed2.top + ed2.h + 18, 1264, "../ 는 components 폴더에서 한 칸 올라가 src로 가요. 아래쪽 map 줄은 그대로예요.", SUB, 24, rise(4)))
o.append(why("메뉴를 바꿀 때 화면 코드는 열지 않고 menu.ts만 고쳐요.", 5))
W("datafile", o, "메뉴 데이터를 화면 코드에서 떼어 내요. src 안에 data 폴더를 만들고 menu.ts 파일을 만들어요. 화면 조각이 없는 순수한 데이터라서 끝은 .tsx가 아니라 .ts예요. 맨 위에 type Menu로 메뉴 하나가 가질 칸과 타입을 약속해요. 4강에서 배운 type이에요. 그 아래 export const menus: Menu[]는 Menu가 여러 개 든 배열이라는 뜻이에요. MenuList.tsx는 import { menus }로 가져와요. 이름을 붙여 내보냈으니 6강에서 배운 대로 중괄호를 써요. 경로의 점 두 개는 components 폴더에서 한 칸 위인 src로 올라간다는 뜻이에요. 이제 메뉴를 바꾸는 사람은 화면 코드를 몰라도 menu.ts만 고치면 돼요. 탐색기 그림은 VS Code를 따라 그린 그림이에요." + PRET)

# add one
o = [sec("addone")] + head(P2, "메뉴를 더할 때는 데이터에 한 줄만 더해요")
ea = ed("addone", "data/menu.ts", top=196, w=1180, fs=26)
o.append(ea.html())
i_g = ea.find("녹차")
o.append(ea.tint(1, i_g, 1, CARDC, 0.3))
o.append(tag(ea.end(i_g) + 30, ea.cy(i_g), "새로 쓴 줄", CARDC, 1, 26))
o.append(chip(96, ea.top + ea.h + 40, "MenuList.tsx, MenuCard.tsx는 그대로", GRAY, rise(2), 26, mono=False))
ba = Browser(1330, 196, 494, "addone", y0=150, h_css=800)
o.append(ba.html())
gc = [c for c in dom("addone")["card"] if c["text"].startswith("녹차")][0]
o.append(box(3, *ba.rect(gc["rect"], 6), CARDC, 5, 18))
o.append(tag(96, ea.top + ea.h + 130, "카드가 저절로 넷이 됐어요 →", CARDC, 3, 30, lead=False))
W("addone", o, "녹차를 메뉴에 더해 달래요. menu.ts의 배열 끝에 녹차 객체 한 줄을 더하고 저장해요. MenuList.tsx와 MenuCard.tsx는 한 글자도 안 고쳤어요. 화면을 보면 녹차 카드가 맨 아래에 생겼어요. map이 배열 칸 수만큼 카드를 만드니 칸이 넷이면 카드도 넷이에요. 메뉴를 빼고 싶으면 그 줄을 지우면 돼요. 1파트에서 본 20줄짜리 MenuList도 이렇게 바꾸면 map 줄 하나와 데이터 20줄이 돼요." + SHOT + PRET)

# compare with 74
o = [sec("vs74")] + head(P2, "자바스크립트 8강에서는 반복문으로 하나씩 만들어 붙였어요")
C74 = ["for (const m of menus) {", '  const li = document.createElement("li");', "  li.textContent = `${m.name} ${m.price}원`;", "  menuList.append(li);", "}"]
C87 = ["{menus.map((m) => (", "  <MenuCard key={m.id} name={m.name} price={m.price} />", "))}"]
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:700;color:{GRAY}", "자바스크립트 8강 DOM (main.js)"))
e74 = Ed(96, 250, 840, C74, fname="main.js", fs=24, path="js-web › main.js")
o.append(e74.html())
o.append(p(f"position:absolute;left:984px;top:200px;font-size:30px;font-weight:700;color:{RC}", "React 8강 (MenuList.tsx)", rise(1)))
e87 = Ed(984, 250, 840, C87, fname="MenuList.tsx", fs=24, path="my-cafe › src › components")
o.append(f'<div{rise(1)}>' + e87.html() + '</div>')
ROWS = [("메뉴를 돌며", "for...of", "menus.map"), ("화면 조각 만들기", "createElement로 만들고 글자 넣기", "<MenuCard … />를 돌려주기"),
        ("화면에 붙이기", "append를 직접 불러요", "React가 알아서 그려요"), ("메뉴가 바뀌면", "목록을 지우고 다시 붙이는 코드가 필요해요", "데이터만 고치면 React가 맞춰요")]
for k, (a_, b_, c_) in enumerate(ROWS):
    y = 560 + k * 92
    o.append(f'<div{rise(2)}{DELAY(k * 80)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:300px;font-size:26px;font-weight:700;color:{SUB}", e(a_))
             + p(f"width:588px;font-size:26px;color:{INK}", e(b_)) + p(f"flex:1;font-size:26px;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{fade(3)} style="position:absolute;left:984px;top:{560 + 2 * 92}px;width:840px;height:184px;border-radius:10px;background:rgba(8,126,164,0.12)"></div>')
W("vs74", o, "자바스크립트 8강에서도 메뉴 배열로 목록을 그렸어요. 그때는 for...of로 메뉴를 하나씩 돌면서 createElement로 li를 만들고, 글자를 넣고, append로 직접 붙였어요. 오늘은 map이 카드를 돌려주기만 하고, 화면에 붙이는 일은 React가 해요. 차이가 가장 큰 곳은 메뉴가 바뀔 때예요. 자바스크립트 8강 방식은 목록을 지우고 다시 붙이는 코드를 따로 적어야 해요. React는 데이터가 바뀐 뒤 다시 그릴 때 key를 보고 바뀐 카드만 고쳐요. 데이터가 바뀌면 다시 그리게 하는 방법은 다음 챕터의 useState에서 배워요.")
