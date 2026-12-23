# Slides of the deck "왜 React인가", part 4 to the end, the table of contents and deck.json.
P7 = "7. 정리"
FEAT = [("머리말", "#3F5873"), ("메뉴 카드", "#A23B72"), ("장바구니", "#8A5A2B")]


def node(x, y, w, h, title, color, sub=None, attrs="", fs=30, tid=None):
    return nbox(x, y, w, h, title, color, sub, None, tid, fs, attrs, mono=True)


# =====================================================================================================================
# Part 4: the three ideas
# =====================================================================================================================
o = [sec("comp")] + head(P4, "생각 1 · 컴포넌트: 화면을 조각 함수로 나눠요")
T = {"App": (560, 210), "Header": (96, 470), "MenuList": (446, 470), "Cart": (796, 470), "Footer": (1146, 470)}
o.append(node(560, 210, 300, 100, "App", DEC, attrs=rise(1)))
for k, nm in enumerate(["Header", "MenuList", "Cart", "Footer"]):
    x, y = T[nm]
    o.append(node(x, y, 300, 100, nm, DEC, attrs=rise(2) + DELAY(k * 80)))
    o.append(svgp(f"M710,318 C710,400 {x + 150},390 {x + 150},462", DEC, 3, 2))
for k in range(3):
    x = 330 + k * 250
    o.append(node(x, 720, 220, 90, "MenuCard", UIC, attrs=rise(3) + DELAY(k * 80), fs=26))
    o.append(svgp(f"M596,578 C596,650 {x + 110},640 {x + 110},712", UIC, 3, 3))
o.append(p(f"position:absolute;left:96px;top:860px;width:1300px;font-size:28px;color:{SUB}", "React 6강에서 나눈 조각들이에요. 같은 MenuCard를 메뉴마다 다시 써요 (8강)", rise(3)))
cc, ch = codecard(1450, 210, 374, 'function MenuCard(\n  { name, price }\n) {\n  return (\n    <div>\n      {name} {price}원\n    </div>\n  );\n}', 22, "조각 하나 = 함수 하나", UIC)
o.append(cc.replace("<div", f"<div{rise(4)}", 1))
o.append(tag(1450, 210 + ch + 50, "props를 받아 화면 조각을 돌려줘요", UIC, 4, 24, lead=False, w=374))
W("comp", o, "React를 이루는 첫째 생각은 컴포넌트예요. 화면 전체를 함수 하나로 설명하면 너무 길어지니까, 화면을 조각으로 나눠 조각마다 함수를 만들어요. React 6강에서 나눈 App, Header, MenuList, Cart, Footer가 그 조각이고, MenuList 안에서는 같은 MenuCard를 메뉴마다 다시 써요. 오른쪽처럼 컴포넌트는 props를 받아서 화면 조각을 돌려주는 함수예요. 화면 = f(state)의 f가 작은 f 여러 개로 나뉜 셈이에요. 조각마다 따로 만들고 따로 고칠 수 있어서 큰 화면도 다룰 수 있어요.")

o = [sec("coloc")] + head(P4, "생각 2 · 나누는 기준이 기술에서 기능으로 바뀌었어요")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:700;color:{IMP}", "자바스크립트 8·9강 · 기술마다 파일 하나"))
for k, (fn, rows) in enumerate([("index.html", "모양"), ("style.css", "꾸미기"), ("main.js", "동작")]):
    x = 96 + k * 268
    o.append(f'<div style="position:absolute;left:{x}px;top:260px;width:244px;height:470px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {LINE};padding:20px 18px">'
             + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{INK}", fn) + p(f"font-size:20px;color:{GRAY};margin-bottom:14px", rows)
             + "".join(f'<div style="height:44px;margin-top:12px;border-radius:8px;background:{FEAT[(k + j) % 3][1]};opacity:.85"></div>' for j in range(6)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:760px;width:780px;font-size:26px;line-height:1.5;color:{INK}", "메뉴 카드 하나를 고치려면 세 파일을 모두 열어요", rise(1)))
o.append(arrow(910, 495, 990, 495, GRAY, 2, 5))
o.append(p(f"position:absolute;left:1020px;top:200px;font-size:30px;font-weight:700;color:{DEC}", "React · 기능마다 파일 하나"))
for k, (fn, (feat, c)) in enumerate(zip(["Header.tsx", "MenuCard.tsx", "Cart.tsx"], FEAT)):
    x = 1020 + k * 268
    o.append(f'<div{rise(2)}{DELAY(k * 100)} style="position:absolute;left:{x}px;top:260px;width:244px;height:470px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c};padding:20px 18px">'
             + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{c}", fn) + p(f"font-size:20px;color:{GRAY};margin-bottom:14px", feat)
             + "".join(f'<div style="height:96px;margin-top:12px;border-radius:8px;background:{c};opacity:.85;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-size:22px;font-weight:700;line-height:1.3;color:#FFFFFF">{t}</div>' for t in ["모양<br>JSX", "꾸미기<br>className", "동작<br>함수"]) + '</div>')
o.append(p(f"position:absolute;left:1020px;top:760px;width:804px;font-size:26px;line-height:1.5;color:{INK}", "메뉴 카드를 고칠 때는 MenuCard.tsx 하나만 열어요", rise(3)))
o.append(f'<div style="position:absolute;left:96px;top:850px;display:flex;flex-direction:row;gap:28px">'
         + "".join(f'<div style="display:flex;align-items:center;gap:10px"><div style="width:28px;height:28px;border-radius:6px;background:{c};opacity:.85"></div>' + p(f"font-size:24px;color:{SUB}", e(t)) + '</div>' for t, c in FEAT) + '</div>')
W("coloc", o, "둘째 생각은 무엇을 기준으로 나누느냐예요. 자바스크립트 8강과 9강에서는 index.html에 모양, style.css에 꾸미기, main.js에 동작을 두었어요. 기술마다 파일을 나눈 거예요. 그러면 색으로 칠한 것처럼 머리말, 메뉴 카드, 장바구니가 세 파일에 흩어져요. 메뉴 카드 하나를 고치려면 세 파일을 모두 열어야 해요. React는 기능마다 파일을 나눠요. MenuCard.tsx 안에 모양인 JSX, React 5강의 Tailwind className, 동작인 함수가 같이 있어요. 모양과 동작을 나누라는 원칙을 버린 게 아니라, 나누는 칼의 방향을 기술에서 기능으로 바꾼 거예요.")

o = [sec("oneway")] + head(P4, "생각 3 · 단방향 흐름: 값은 아래로, 부탁은 위로")
o.append(node(620, 210, 380, 110, "App", DEC, attrs=f' id="ow-app"'))
o.append(hb(1020, 240, "state: cart", STC, fs=24))
KID = [("Header", 96), ("MenuList", 620), ("Cart", 1144)]
for nm, x in KID:
    o.append(node(x, 470, 380, 100, nm, DEC))
o.append(node(620, 720, 380, 100, "MenuCard", UIC, tid="ow-card"))
o.append(arrow(700, 330, 300, 460, STC, 1, 5))
o.append(label(470, 380, "count", STC, 1, 24, mono=True))
o.append(arrow(810, 330, 810, 460, STC, 1, 5))
o.append(label(810, 400, "onAdd", STC, 1, 24, mono=True))
o.append(arrow(920, 330, 1320, 460, STC, 1, 5))
o.append(label(1150, 380, "items", STC, 1, 24, mono=True))
o.append(arrow(810, 580, 810, 710, STC, 1, 5))
o.append(label(810, 645, "onAdd", STC, 1, 24, mono=True))
o.append(cursor(2, 930, 790))
o.append(svgp("M612,770 C548,770 548,265 606,265", COST, 5, 3, dash=True, wipe=True))
o.append(arrow(580, 266, 608, 265, COST, 3, 5))
o.append(label(420, 690, "onAdd(1) 불러 부탁하기", COST, 3, 24))
o.append(pulse(4, "ow-app"))
o.append(p(f"position:absolute;left:96px;top:860px;width:1728px;font-size:30px;line-height:1.5;color:{INK}",
           f'카드는 cart를 직접 고치지 않아요. App이 넘긴 함수를 불러 부탁하고, <b style="color:{DEC}">cart를 바꾸는 곳은 App 한 곳</b>이에요', rise(4)))
W("oneway", o, "셋째 생각은 데이터가 한 방향으로만 흐른다는 거예요. cart는 App의 state예요. App은 Header에 잔 수인 count를, Cart에 items를, MenuList에 onAdd 함수를 props로 내려보내요. 값은 위에서 아래로만 흘러요. 카드에서 담기를 누르면 카드는 cart를 직접 고치지 않아요. React 10강에서 배운 것처럼 App이 넘겨준 onAdd를 불러서 부탁해요. 그러면 App이 setCart로 cart를 바꾸고, 바뀐 값이 다시 아래로 흘러요. cart를 바꾸는 곳이 App 한 곳뿐이라, 값이 이상하면 setCart를 부르는 곳만 찾으면 돼요. Facebook 채팅의 숫자 버그를 막으려던 구조가 이거예요.")

o = [sec("loop")] + head(P4, "양방향 연결과 나란히 보면")
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:700;color:{SLATE}", "양방향 연결"))
PTS = [(260, 360), (620, 330), (260, 600), (620, 640), (440, 480)]
for k, (x, y) in enumerate(PTS):
    o.append(f'<div style="position:absolute;left:{x - 50}px;top:{y - 30}px;width:100px;height:60px;border-radius:12px;background:#FFFFFF;border:3px solid {STC if k % 2 == 0 else UIC}"></div>')
for a_, b_ in [(0, 1), (0, 2), (1, 3), (2, 3), (0, 4), (1, 4), (2, 4), (3, 4), (0, 3)]:
    (x1, y1), (x2, y2) = PTS[a_], PTS[b_]
    o.append(svgp(f"M{x1},{y1} L{x2},{y2}", SLATE, 2).replace("<svg", '<svg style-z=""', 1))
o.append(p(f"position:absolute;left:96px;top:740px;width:760px;font-size:28px;line-height:1.5;color:{INK}", "어디서든 바꿀 수 있고, 바뀐 것이 또 다른 것을 바꿔요"))
o.append(p(f"position:absolute;left:1000px;top:200px;font-size:30px;font-weight:700;color:{DEC}", "단방향 흐름"))
CX_, CY_, R_ = 1410, 480, 200
LOOP = [("state", STC, -90), ("화면", UIC, 0), ("이벤트", IMP, 90), ("set 함수", COST, 180)]
import math
for k, (t, c, ang) in enumerate(LOOP):
    x = CX_ + R_ * math.cos(math.radians(ang))
    y = CY_ + R_ * math.sin(math.radians(ang))
    o.append(nbox(int(x - 100), int(y - 42), 200, 84, t, c, None, None, fs=28, attrs=f' id="lp{k}"'))
for k in range(4):
    a1, a2 = math.radians(LOOP[k][2] + 22), math.radians(LOOP[k][2] + 68)
    x1, y1 = CX_ + R_ * math.cos(a1), CY_ + R_ * math.sin(a1)
    x2, y2 = CX_ + R_ * math.cos(a2), CY_ + R_ * math.sin(a2)
    o.append(svgp(f"M{x1:.0f},{y1:.0f} A{R_},{R_} 0 0 1 {x2:.0f},{y2:.0f}", DEC, 5, k + 1, wipe=True))
    tx, ty = x2 - 14 * math.cos(math.radians(LOOP[k][2] + 68 + 90)), y2 - 14 * math.sin(math.radians(LOOP[k][2] + 68 + 90))
    o.append(arrow(tx, ty, x2, y2, DEC, k + 1, 5))
o.append(p(f"position:absolute;left:1000px;top:740px;width:824px;font-size:28px;line-height:1.5;color:{INK}", "한 바퀴로만 돌아요. 화면은 state를 보여 주기만 해요", rise(5)))
o.append(p(f"position:absolute;left:96px;top:880px;width:1728px;font-size:26px;color:{SUB}", "React에서는 입력칸도 value와 onChange로 이 바퀴를 돌아요 (React 9강, 11강)", rise(5)))
W("loop", o, "두 방법을 그림으로 나란히 놓아 봐요. 왼쪽 양방향 연결은 데이터와 화면이 서로 이어져 있어서 어디서든 바꿀 수 있고, 바뀐 것이 또 다른 것을 바꿔요. 오른쪽 단방향 흐름은 한 바퀴로만 돌아요. state가 화면을 만들고, 사람이 화면에서 이벤트를 일으키면, 이벤트가 set 함수를 부르고, set 함수가 state를 바꿔요. 화면은 state를 보여 주기만 하고 스스로 데이터를 바꾸지 않아요. React 9강과 11강에서 입력칸에 value와 onChange를 같이 적은 것도 입력칸이 이 바퀴를 돌게 하려는 거예요.")

# =====================================================================================================================
# Part 5: compare
# =====================================================================================================================
o = [sec("table", bg="#FFFFFF")] + head(P5, "화면을 바꾸는 네 가지 방법을 한 표로")
COLS = ["", "내가 적는 것", "고칠 곳은 누가 찾나요", "한 곳 빠뜨리기", "입력칸과 커서", "따로 필요한 것"]
WID = [330, 300, 300, 260, 260, 278]
ROWS = [("직접 고치기 (3쪽 방식)", IMP, [("고치는 순서", None), ("내가 기억", BAD), ("생겨요", BAD), ("그대로", GR), ("없어요", GR)]),
        ("jQuery", IMP, [("고치는 순서 (짧게)", None), ("내가 기억", BAD), ("생겨요", BAD), ("그대로", GR), ("jQuery 파일", None)]),
        ("통째로 다시 그리기", SLATE, [("화면 전체 설명", None), ("찾을 필요 없어요", GR), ("없어요", GR), ("사라져요", BAD), ("없어요", GR)]),
        ("React", DEC, [("화면 전체 설명", None), ("React가 비교", GR), ("없어요", GR), ("그대로", GR), ("빌드 도구, React", COST)])]
y = 210
xx = 96
o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:80px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
         + "".join(p(f"width:{w}px;flex:none;font-size:24px;font-weight:700;color:{SUB};padding-left:16px;box-sizing:border-box", e(c)) for c, w in zip(COLS, WID)) + '</div>')
for k, (nm, c, cells) in enumerate(ROWS):
    yy = y + 80 + k * 140
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:140px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}{";background:rgba(36,89,201,0.06)" if nm == "React" else ""}">'
             + p(f"width:{WID[0]}px;flex:none;font-size:30px;font-weight:700;color:{c};padding-left:16px;box-sizing:border-box;line-height:1.3", e(nm))
             + "".join(p(f"width:{w}px;flex:none;font-size:27px;font-weight:{700 if cc else 400};color:{cc or INK};padding-left:16px;box-sizing:border-box;line-height:1.35", e(t)) for (t, cc), w in zip(cells, WID[1:])) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{y + 80 + 4 * 140 + 34}px;width:1728px;font-size:26px;color:{SUB}", "빨강은 1·3파트에서 실제로 본 문제, 초록은 그 문제가 없는 칸이에요"))
W("table", o, "지금까지 본 네 가지 방법을 한 표로 모았어요. 직접 고치기와 jQuery는 고치는 순서를 적고, 고칠 곳을 내가 기억해야 해서 한 곳을 빠뜨리는 일이 생겨요. 1파트의 합계 버그예요. 자바스크립트 9강 27쪽의 장바구니는 고치는 줄을 render 함수 하나에 모았으니 첫 줄보다 셋째 줄에 가까워요. 통째로 다시 그리기는 화면 전체를 설명해서 빠뜨릴 일은 없지만, 3파트에서 본 것처럼 입력칸과 커서가 사라져요. React는 화면 전체를 설명하고 고칠 곳은 React가 비교로 찾아서, 두 문제가 모두 없어요. 대신 맨 오른쪽 칸처럼 빌드 도구와 React 파일이 따로 필요해요. 이 값은 6파트에서 봐요.")

o = [sec("map", bg="#FFFFFF")] + head(P5, "JS 8·9강 코드가 React 6~10강에서는 이렇게 바뀌었어요")
MAP = [("데이터", "const cart = [];", "const [cart, setCart] = useState<Menu[]>([]);", "9강"),
       ("요소 찾기", 'const total = document.querySelector("#total");', "찾지 않아요. JSX 안에 {total}을 적어요", "3강"),
       ("글자 고치기", "total.textContent = `합계 ${sum()}원`;", "setCart(...)만 부르면 다시 그려져요", "9강"),
       ("목록 만들기", 'const li = document.createElement("li");\nlist.append(li);', "{cart.map((m, i) => <li key={i}>…</li>)}", "8강"),
       ("이벤트", 'btn.addEventListener("click", ...);', "<button onClick={...}>", "10강")]
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;height:64px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
         + p(f"width:220px;flex:none;font-size:24px;font-weight:700;color:{SUB}", "하는 일") + p(f"width:760px;flex:none;font-size:24px;font-weight:700;color:{IMP}", "자바스크립트 8·9강 직접 고치기")
         + p(f"width:748px;flex:none;font-size:24px;font-weight:700;color:{DEC}", "React") + '</div>')
for k, (job_, a_, b_, ch_) in enumerate(MAP):
    yy = 264 + k * 132
    left_html = p(f"font-family:{MONO};font-size:22px;line-height:1.5;color:{INK};white-space:pre", light(a_))
    right_html = (p(f"font-family:{MONO};font-size:22px;line-height:1.5;color:{INK};white-space:pre", light(b_)) if not b_.startswith(("찾지", "setCart(...)만"))
                  else p(f"font-size:26px;line-height:1.4;color:{INK}", e(b_).replace("{total}", f'<code style="font-family:{MONO};color:{DEC}">{{total}}</code>').replace("setCart(...)", f'<code style="font-family:{MONO};color:{DEC}">setCart(...)</code>')))
    o.append(f'<div{rise(1 + k // 2)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:132px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
             + p(f"width:220px;flex:none;font-size:28px;font-weight:700;color:{INK}", e(job_))
             + f'<div style="width:760px;flex:none">{left_html}</div><div style="width:680px;flex:none">{right_html}</div>'
             + p(f"width:68px;flex:none;font-size:22px;font-weight:700;color:{GRAY};text-align:right", ch_) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{264 + 5 * 132 + 30}px;width:1728px;font-size:26px;color:{SUB}", "맨 오른쪽은 React 쪽을 배운 React 과목의 강의예요"))
W("map", o, "자바스크립트 8강과 9강에서 쓴 코드가 React에서는 어떻게 바뀌었는지 짝을 지어 봐요. 데이터는 그냥 변수였던 cart가 React 9강의 useState가 됐어요. 요소를 찾는 querySelector는 사라졌어요. JSX 안 그 자리에 값을 바로 적으니까요. textContent로 글자를 고치던 줄은 set 함수 한 번으로 바뀌었어요. createElement와 append로 만들던 목록은 8강의 map이 됐고, addEventListener는 10강에서 본 onClick이 됐어요. 오른쪽 칸 어디에도 화면을 고치는 줄은 없어요. 모두 무엇을 보여 줄지 적는 줄이에요." + PRET)

# =====================================================================================================================
# Part 6: the price
# =====================================================================================================================
SZ = RES["sizes"]
o = [sec("size")] + head(P6, "비용 1 · 내려받을 코드가 늘고, 빌드 도구가 필요해요")
BX, BW = 520, 1200
mx = SZ["rcart"]["bytes"]
for k, (nm, key, c, sub) in enumerate([("직접 고친 장바구니", "cart", IMP, "main.js 한 파일"), ("React 장바구니", "rcart", DEC, "빌드한 JS 한 파일 (React 포함)")]):
    y = 250 + k * 230
    o.append(p(f"position:absolute;left:96px;top:{y + 4}px;width:400px;font-size:30px;font-weight:700;color:{c}", e(nm)))
    o.append(p(f"position:absolute;left:96px;top:{y + 52}px;width:400px;font-size:22px;color:{SUB}", e(sub)))
    w = max(6, BW * SZ[key]["bytes"] / mx)
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{BX}px;top:{y}px;width:{w:.0f}px;height:64px;border-radius:0 10px 10px 0;background:{c}"></div>')
    o.append(p(f"position:absolute;left:{BX + w + 20 if w < 900 else BX + 24:.0f}px;top:{y + 10}px;font-size:30px;font-weight:700;color:{c if w < 900 else '#FFFFFF'};white-space:nowrap", f"{SZ[key]['bytes']:,} 바이트", rise(k + 1)))
    o.append(p(f"position:absolute;left:{BX}px;top:{y + 80}px;font-size:24px;color:{SUB};white-space:nowrap", f"압축해서 보내면 {SZ[key]['gzip']:,} 바이트", rise(k + 1)))
o.append(p(f"position:absolute;left:96px;top:740px;width:1728px;font-size:32px;font-weight:700;line-height:1.45;color:{INK}",
           f'같은 장바구니인데 React 쪽은 약 <span style="color:{COST}">{SZ["rcart"]["bytes"] // SZ["cart"]["bytes"]}배</span>예요. 버튼이 몇 개뿐이어도 React 자체가 같이 실려 가요', rise(3)))
o.append(p(f"position:absolute;left:96px;top:830px;width:1728px;font-size:26px;line-height:1.5;color:{SUB}", ".tsx와 JSX는 브라우저가 못 읽어서 Vite 같은 빌드 도구로 바꿔야 해요 (React 2강, 3강)", rise(4)))
W("size", o, "React가 공짜는 아니에요. 첫째 비용은 내려받을 코드예요. 1파트의 직접 고친 장바구니는 main.js 한 파일이 887바이트예요. 똑같이 동작하는 React 장바구니를 Vite로 빌드하면 JS 파일이 21만 바이트가 넘어요. React와 ReactDOM이 같이 실려 가기 때문이에요. 서버가 압축해서 보내면 6만 8천 바이트쯤이지만, 그래도 직접 고친 쪽의 백 배가 넘어요. 그리고 tsx와 JSX는 브라우저가 바로 못 읽어서 React 2강과 3강에서 본 Vite 같은 빌드 도구가 꼭 있어야 해요. 숫자는 이 덱을 만들 때 두 파일을 실제로 재서 옮겼어요(React 19.3.1, Vite 8.4, gzip 9단계).")

o = [sec("think")] + head(P6, "비용 2 · 생각하는 방법도 새로 익혀야 해요")
TH = [("함수가 여러 번 다시 불려요", "그릴 때마다 컴포넌트 함수 전체가 다시 돌아요. 개발 중에는 한 번 더 돌기도 해요", "React 9강"),
      ("set 다음 줄은 아직 옛값이에요", "바뀐 값은 다음에 그릴 때부터 보여요", "React 9강 · 11강"),
      ("바깥 일은 effect에 맡겨요", "서버 요청, localStorage, 탭 제목은 화면의 HTML을 고친 다음에 해요", "React 12강 · 13강"),
      ("JavaScript가 없으면 빈 화면이에요", "index.html에는 빈 #root만 있고, 화면은 JS가 만들어요", "React 3강")]
for k, (t, s, ch_) in enumerate(TH):
    x, y = 96 + (k % 2) * 880, 210 + (k // 2) * 330
    o.append(card(x, y, 848, 300, p(f"font-size:22px;font-weight:700;color:{COST}", "다시 볼 강의 " + ch_)
                  + p(f"margin-top:16px;font-size:34px;font-weight:700;line-height:1.35;color:{INK}", e(t))
                  + p(f"margin-top:16px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", e(s)), COST, rise(k + 1), left_bar=True))
o.append(p(f"position:absolute;left:96px;top:890px;width:1728px;font-size:28px;color:{INK}", "직접 고칠 때는 내가 적은 순서대로 돌았어요. React에서는 그리는 때를 React가 정해요", rise(5)))
W("think", o, "둘째 비용은 생각하는 방법이에요. 직접 고칠 때는 코드가 내가 적은 순서대로 돌았어요. React에서는 언제 그릴지를 React가 정해서, 처음에 헷갈리는 일이 생겨요. 컴포넌트 함수는 그릴 때마다 다시 불리고, 개발 중에는 실수를 찾으려고 한 번 더 불리기도 해요. set 함수를 부른 바로 다음 줄에서는 값이 아직 옛값이에요. 서버 요청이나 localStorage처럼 화면 밖의 일은 화면의 HTML을 고친 다음에 useEffect에서 해요. 그리고 index.html에는 빈 #root만 있어서 JavaScript가 돌지 않으면 아무것도 안 보여요. 모두 수업에서 한 번씩 부딪힌 일이에요. 왜 그런지는 번외 「React는 내부에서 무엇을 하는가」에서 풀어요.")

o = [sec("when", bg="#FFFFFF")] + head(P6, "그래서 언제 React를 고르나요")
WH = [("회사 소개, 블로그 글처럼 바뀌는 곳이 거의 없는 페이지", "HTML과 CSS", "JS 없이도 바로 보여요", GR),
      ("버튼 하나, 알림창 하나처럼 작은 동작", "자바스크립트 8·9강 방식", "고칠 곳이 한두 군데라 기억할 만해요", IMP),
      ("장바구니, 대시보드, 관리자 화면처럼 state가 많고 자주 바뀌는 화면", "React", "고칠 곳을 기억하지 않아도 돼요", DEC),
      ("글도 많고 검색에도 잘 나와야 하는 큰 서비스", "React + 서버에서 먼저 그리는 도구", "빈 화면 시간을 줄여요 (예: Next.js)", DEC)]
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;height:64px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
         + p(f"width:740px;flex:none;font-size:24px;font-weight:700;color:{SUB}", "어떤 화면인가요") + p(f"width:520px;flex:none;font-size:24px;font-weight:700;color:{SUB}", "알맞은 방법")
         + p(f"width:468px;flex:none;font-size:24px;font-weight:700;color:{SUB}", "이유") + '</div>')
for k, (s, m, r, c) in enumerate(WH):
    yy = 264 + k * 150
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:150px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
             + p(f"width:740px;flex:none;padding-right:30px;box-sizing:border-box;font-size:28px;line-height:1.4;color:{INK};word-break:keep-all", e(s))
             + p(f"width:520px;flex:none;padding-right:20px;box-sizing:border-box;font-size:28px;font-weight:700;line-height:1.35;color:{c}", e(m))
             + p(f"width:468px;flex:none;font-size:26px;line-height:1.4;color:{SUB}", e(r)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{264 + 4 * 150 + 34}px;width:1728px;font-size:26px;color:{SUB}", "기준은 하나예요. 화면에서 고칠 곳을 사람이 기억할 수 있는 크기인가요?"))
W("when", o, "그래서 React는 언제 고를까요. 회사 소개나 블로그 글처럼 한 번 그리면 거의 안 바뀌는 페이지는 HTML과 CSS면 충분하고 오히려 빨라요. 버튼 하나, 알림창 하나 같은 작은 동작은 자바스크립트 8강과 9강 방식으로 고칠 곳 한두 군데를 적으면 돼요. 장바구니, 대시보드, 관리자 화면처럼 state가 많고 자주 바뀌는 화면이 React가 빛나는 곳이에요. 글도 많고 검색에도 잘 나와야 하는 큰 서비스는 React에 서버에서 먼저 그려 보내는 도구를 더해요. Next.js가 그런 도구인데, 이름만 알아 두면 돼요. 기준은 하나예요. 고칠 곳을 사람이 기억할 수 있는 크기인지 물어보세요.")

# =====================================================================================================================
# Part 7: wrap-up
# =====================================================================================================================
o = [sec("others", bg="#FFFFFF")] + head(P7, "다른 도구도 같은 답을 골랐어요 (참고, 읽기만)")
OT = [("React", "2013", "JSX: 함수가 화면 설명을 돌려줘요", "다시 그린 설명을 지난번과 비교해요", DEC),
      ("Vue", "2014", "HTML 모양의 템플릿", "어떤 데이터를 썼는지 기억해 두고 고쳐요", GR),
      ("Svelte", "2016", "HTML 모양의 템플릿", "빌드할 때 고칠 코드를 미리 만들어 둬요", IMP),
      ("Angular", "2016", "HTML 모양의 템플릿", "바뀐 것을 확인하는 단계를 돌려요", BAD)]
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;height:64px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
         + p(f"width:300px;flex:none;font-size:24px;font-weight:700;color:{SUB}", "도구 (처음 공개)") + p(f"width:640px;flex:none;font-size:24px;font-weight:700;color:{SUB}", "화면을 적는 방법")
         + p(f"width:788px;flex:none;font-size:24px;font-weight:700;color:{SUB}", "바뀐 곳을 찾는 방법") + '</div>')
for k, (nm, yr, a_, b_, c) in enumerate(OT):
    yy = 264 + k * 130
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:130px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
             + p(f"width:300px;flex:none;font-size:32px;font-weight:700;color:{c}", f'{e(nm)} <span style="font-size:22px;color:{GRAY};font-weight:400">{yr}</span>')
             + p(f"width:640px;flex:none;font-size:28px;color:{INK}", e(a_)) + p(f"width:788px;flex:none;font-size:28px;color:{INK}", e(b_)) + '</div>')
o.append(card(96, 830, 1728, 120, p(f"font-size:30px;line-height:1.5;color:{INK}", f'모두 <b style="color:{DEC}">화면을 설명하고</b>, <b style="color:{DEC}">컴포넌트로 나눠요</b>. 다른 것은 바뀐 곳을 찾는 방법이에요'), DEC, rise(2), left_bar=True))
W("others", o, "React만 이 길을 간 것은 아니에요. Vue, Svelte, Angular도 화면을 설명하고 컴포넌트로 나누는 방법을 골랐어요. 다른 것은 바뀐 곳을 찾는 방법이에요. React는 다시 그린 설명을 지난번과 비교해요. Vue는 어떤 데이터를 썼는지 기억해 두었다가 그 데이터가 바뀌면 고쳐요. Svelte는 빌드할 때 고칠 코드를 미리 만들어 둬요. Angular는 바뀐 것을 확인하는 단계를 돌려요. 이 표는 읽기만 하면 돼요. React를 익혀 두면 다른 도구를 만나도 같은 생각으로 읽을 수 있어요. Angular의 연도는 지금 모양(Angular 2)이 나온 해예요.")

o = [sec("recap")] + head("정리", "화면을 고치는 사람에서 화면을 설명하는 사람으로")
RULES = [("1", "화면 = f(state)", "데이터만 바꾸면 화면은 다시 그려져요. 고치는 줄을 적지 않아요", DEC),
         ("2", "컴포넌트", "화면을 기능마다 함수 하나로 나눠요. 모양, 꾸미기, 동작이 같이 있어요", UIC),
         ("3", "단방향 흐름", "값은 props로 아래로, 부탁은 함수로 위로. state를 바꾸는 곳은 한 곳이에요", STC)]
for k, (n, t, s, c) in enumerate(RULES):
    y = 200 + k * 170
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:150px;display:flex;flex-direction:row;align-items:center;gap:36px;border-bottom:2px solid {LINE}">'
             + p(f"width:70px;flex:none;font-size:72px;font-weight:900;color:{c}", n)
             + '<div style="display:flex;flex-direction:column;gap:10px">' + p(f"font-size:40px;font-weight:700;color:{INK}", e(t)) + p(f"font-size:28px;color:{SUB}", e(s)) + '</div></div>')
o.append(p(f"position:absolute;left:96px;top:720px;width:1728px;font-size:28px;color:{COST}", "대가: 더 큰 파일, 빌드 도구, 다시 그려진다는 새 사고방식. 고칠 곳이 많은 화면일수록 남는 장사예요", rise(4)))
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:800px;width:1728px;display:flex;flex-direction:row;gap:36px">'
         + "".join(f'<div style="flex:1;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border-left:8px solid {RC}">'
                   + p(f"font-size:22px;font-weight:700;color:{RC}", e(h_)) + p(f"margin-top:8px;font-size:28px;font-weight:700;color:{INK}", e(t_)) + '</div>'
                   for h_, t_ in [("먼저 보면 좋아요", "웹은 어떻게 동작하는가"), ("다음 번외", "React는 내부에서 무엇을 하는가")]) + '</div>')
W("recap", o, "세 가지만 기억해요. 첫째, 화면은 state를 넣으면 나오는 결과예요. 데이터만 바꾸면 화면은 다시 그려지고, 고치는 줄은 적지 않아요. 둘째, 화면을 기능마다 컴포넌트 함수로 나눠요. 한 파일에 모양, 꾸미기, 동작이 같이 있어요. 셋째, 값은 props로 아래로, 부탁은 함수로 위로 흘러서 state를 바꾸는 곳이 한 곳이에요. 대가는 더 큰 파일, 빌드 도구, 다시 그려진다는 새 사고방식이에요. 고칠 곳이 많은 화면일수록 남는 장사예요. 브라우저가 화면을 그리는 바탕은 번외 「웹은 어떻게 동작하는가」에서, React가 두 설명을 비교해 DOM을 고치는 모습은 번외 「React는 내부에서 무엇을 하는가」에서 이어서 봐요.")

o = [sec("check")] + head("스스로 확인", "세 질문에 답해 보고 넘겨요")
QS = [("1파트의 합계 버그를 React 장바구니에서는 왜 만들 수 없나요?", "합계를 고치는 줄이 없어요. 그릴 때마다 cart로 total을 다시 세요"),
      ("innerHTML로 통째로 다시 그리기와 React는 무엇이 다른가요?", "React는 실제 DOM의 바뀐 곳만 고쳐서, 입력칸과 커서가 그대로 남아요"),
      ("MenuCard가 장바구니를 바꾸고 싶으면 어떻게 하나요?", "직접 고치지 않고, App이 넘긴 onAdd 함수를 불러 부탁해요")]
for k, (q, a_) in enumerate(QS):
    y = 210 + k * 240
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{INK}", f'<span style="color:{RC};margin-right:18px">Q{k + 1}</span>{e(q)}'))
    o.append(p(f"position:absolute;left:96px;top:{y + 70}px;width:1728px;box-sizing:border-box;padding:18px 28px;border-radius:14px;background:#FFFFFF;border-left:8px solid {GR};font-size:28px;line-height:1.45;color:{INK}", e(a_), rise(k + 1)))
W("check", o, "세 질문에 먼저 답해 보고 넘겨서 답을 확인해요. 첫째, React 장바구니에는 합계를 고치는 줄이 아예 없어요. 그릴 때마다 cart에서 total을 다시 세니까 빠뜨릴 수가 없어요. 둘째, 통째로 다시 그리기는 입력칸까지 새로 만들지만, React는 설명만 통째로 새로 만들고 실제 DOM은 바뀐 곳만 고쳐요. 그래서 입력칸과 커서가 남아요. 셋째, MenuCard는 cart를 직접 고치지 않고 App이 넘긴 onAdd를 불러 부탁해요. state를 바꾸는 곳은 App 한 곳이에요. 셋 다 답했다면 이 번외의 목표를 이룬 거예요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", BAD, P1[3:], "why", "why3"), ("Code", DEC, P2[3:], "two", "same"), ("Clock", SLATE, P3[3:], "timeline", "answer"), ("Archive", UIC, P4[3:], "comp", "loop"),
         ("CheckCircle", STC, P5[3:], "table", "map"), ("Activity", COST, P6[3:], "size", "when"), ("Star", IMP, P7[3:], "others", "check")]
for key, part, start in [("p1", P1, "why"), ("p2", P2, "two"), ("p3", P3, "timeline"), ("p4", P4, "comp"), ("p5", P5, "table"), ("p6", P6, "size"), ("p7", P7, "others")]:
    SECTIONS[key] = {"description": part[3:], "start": start}
want = ["cover", "toc", "why", "why2", "why3", "two", "ufs", "job", "decl", "same", "timeline", "jquery", "bind", "redraw", "answer",
        "comp", "coloc", "oneway", "loop", "table", "map", "size", "think", "when", "others", "recap", "check"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 220 + (i % 4) * 160
    rg = f"{page.get(a_, 0)}쪽" if a_ == b_ else f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:136px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:60px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rg}</p></div>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 자바스크립트 8강과 9강 방식으로 만든 장바구니에서 생기는 문제를 봐요. 2파트는 명령형과 선언형을 비교하고, 같은 장바구니를 React로 바꿔 봐요. 3파트는 웹 화면을 바꾸는 방법이 30여 년 동안 어떻게 바뀌었는지 따라가요. 4파트는 React를 이루는 세 생각, 5파트는 네 가지 방법을 한 표로 비교해요. 6파트는 React를 쓰는 대신 치르는 비용과 언제 고를지예요. 7파트는 다른 도구, 정리, 확인 질문이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-09T12:00:00Z"}, "lists": "js", "title": "왜 React인가", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
