# Slides of deck 89, cover to part 3. Run through gen.py, which defines the helpers.

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 10강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">함수를 props로<br>전달하기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">장바구니 숫자는 App이 갖고<br>카드는 담기를 눌렀다고 알리기만 해요</p>']
AX, AY = 1180, 210
cov.append(nbox(AX + 60, AY, 460, 130, "&lt;App /&gt;", "#7FA6F2", "cart · handleAdd", 2, fill="#252C3A", subc="#C9D2E3"))
for k in range(3):
    x = AX + k * 200
    cov.append(nbox(x, AY + 420, 180, 110, "카드", "#5BC48A", None, 2, fill="#252C3A", fs=30, tid=f"cov-c{k}"))
    cov.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible">'
               f'<path d="M{AX + 290},{AY + 130} L{x + 90},{AY + 420}" fill="none" stroke="#E79A2C" stroke-width="4"/></svg>')
cov.append(label(AX + 407, AY + 300, "onAdd", "#E79A2C", 3, 28, bg=INK))
cov.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible"><path id="cov-up" d="M{AX + 290},{AY + 420} L{AX + 290},{AY + 150}" fill="none" stroke="none"/></svg>')
cov.append(p(f"position:absolute;left:{AX + 290 - 70}px;top:{AY + 150}px;width:140px;padding:6px 0;border-radius:999px;background:#E79A2C;text-align:center;font-size:24px;font-weight:700;color:{INK}", "담기!", PATH(4, "cov-up", 1300)))
cov.append(p(f"position:absolute;left:{AX}px;top:{AY + 600}px;width:580px;text-align:center;font-family:{MONO};font-size:26px;color:#8D97AA", "onAdd={handleAdd}", fade(3)))
W("cover", cov, "오늘은 자식 컴포넌트의 버튼으로 부모의 값을 바꾸는 방법을 배워요. 9강에서는 카드마다 잔 수를 따로 셌어요. 이번에는 장바구니 숫자를 App 한 곳에 두고, App이 카드에 함수를 넘겨요. 카드는 담기를 누르면 그 함수를 불러서 알리기만 해요. 7강의 props, 8강의 map, 9강의 useState를 모두 이어서 마지막에 작은 카페 앱 하나를 완성해요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why the parent keeps it
# =====================================================================================================================
P1 = "1. 왜 부모가 갖나요"
BX, BW = 1340, 480     # where the browser satellite sits on most slides
o = [sec("why")] + head(P1, "카드마다 잔 수를 세요. 그런데 모두 몇 잔이죠?")
ew = ed("base88", "components/MenuCard.tsx", a=8, b=30, top=196, w=1150, fs=20)
o.append(ew.html())
o.append(ew.tint(1, 1, 1, CARDC, 0.30))
o.append(tag(ew.end(1) + 30, ew.cy(1), "카드 안에서 세요", CARDC, 1, 24))
b88 = Browser(BX, 196, BW, "base88_c", h_css=770)
o.append(b88.html())
cards = dom("base88_c")["card"]
for k in (0, 2):
    o.append(box(2, *b88.rect(cards[k]["rect"], 6), CARDC, 4, 18))
o.append(tag(BX, 196 + b88.h + 30, "2잔 + 1잔 = 3잔인데, 아무도 몰라요", INK, 3, 30, lead=False))
W("why", o, "9강에서 만든 우리 카페예요. App은 Header, MenuList, Footer를 놓고, MenuList가 검색칸과 카드 목록을 그려요. MenuCard 안에는 useState로 qty를 두고, 더하기와 빼기 버튼으로 잔 수를 세요. 빼기는 0에서 멈춰요. 아메리카노는 2잔, 모카는 1잔을 골랐어요. 이제 머리말에 장바구니 3잔이라고 모두 합친 숫자를 띄우고 싶어요. 그런데 qty는 카드 네 장이 저마다 따로 갖고 있어서, 모두 몇 잔인지 아는 컴포넌트가 하나도 없어요." + SHOT + PRET + CLIP, ("p1", "왜 부모가 갖나요"))

o = [sec("why2")] + head(P1, "Header에서 qty를 쓰니 화면이 하얗게 비었어요")
msg, code, _, ln, col = tsc_msg("why")
ewa = ed("why", "components/Header.tsx", a=0, b=15, top=196, w=1150, fs=26, min_fs=22, squig={10: "qty"})
o.append(ewa.html())
o.append(hover(max(ewa.cx(10, ewa.lines[10][:ewa.lines[10].index("qty")]) - 40, max(ewa.cx(k, ewa.lines[k]) for k in range(11, 15)) + 30), ewa.ly(11) + 6, 560, msg, code, 1))
bw2 = Browser(BX, 196, BW, "why", h_css=300)
o.append(bw2.html())
o.append(sat_label(BX + 170, 196 + 56 + 110, "빈 화면", GRAY, fade(2)))
rows = con_rows("why", "why", "components/Header.tsx")
o.append(console(BX, 196 + bw2.h + 28, BW, rows, 20, rise(2)))
o.append(tag(96, ewa.top + ewa.h + 50, "qty는 카드 안에서 만든 값이라 Header에서는 보이지 않아요", INK, 3, 30, lead=False))
W("why2", o, "Header.tsx에 장바구니 문장을 넣고 qty를 적어 봤어요. VS Code가 qty에 빨간 밑줄을 긋고 Cannot find name 'qty', 그런 이름을 찾을 수 없다고 해요. 저장하면 브라우저는 하얗게 비고, Console에는 qty is not defined 오류가 떠요. 자바스크립트 4강에서 함수 안에서 만든 변수는 밖에서 못 쓴다고 했어요. 컴포넌트도 함수라서 MenuCard 안의 qty는 Header에서 보이지 않아요. Header와 카드가 같이 보는 숫자는 둘을 모두 그리는 App이 가져야 해요." + TSC + CONS + SHOT + CLIP)

# big picture: App -> Header (count), App -> MenuList -> MenuCard (onAdd), the call goes back up
o = [sec("big")] + head(P1, "숫자는 App이 갖고, 카드는 눌렸다고 알리기만 해요")
o.append(nbox(300, 190, 1320, 140, "App", APPC, "count · handleAdd", 1, fs=40, tid="big-app"))
ROW2, ROW3 = 450, 730
o.append(nbox(160, ROW2, 360, 120, "Header", APPC, "장바구니 {count}잔", 2, fs=30))
o.append(nbox(760, ROW2, 400, 120, "MenuList", SLATE, "받은 onAdd를 넘겨요", 3, fs=30))
o.append(nbox(1460, ROW2, 300, 120, "Footer", GRAY, None, 2, fs=30))
SVG = '<svg{a} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible">{d}</svg>'
o.append(SVG.format(a=fade(2), d=f'<path d="M340,330 L340,{ROW2}" stroke="{GRAY}" stroke-width="4"/><path d="M1610,330 L1610,{ROW2}" stroke="{GRAY}" stroke-width="4"/>'))
o.append(label(340, 390, "count", VAL, 2, 24))
o.append(SVG.format(a=fade(3), d=f'<path d="M960,330 L960,{ROW2}" stroke="{GRAY}" stroke-width="4"/>'))
o.append(label(960, 390, "onAdd = handleAdd", FN, 3, 24))
CXS = [640, 960, 1280]
for k, cx in enumerate(CXS):
    o.append(nbox(cx - 130, ROW3, 260, 110, "MenuCard", CARDC, ["아메리카노", "모카", "녹차"][k], 4, fs=28))
    o.append(SVG.format(a=fade(4), d=f'<path d="M960,{ROW2 + 120} L{cx},{ROW3}" stroke="{GRAY}" stroke-width="4"/>'))
o.append(label(960, 650, "onAdd = onAdd", FN, 4, 24))
UX = 1380
o.append(arrow(UX, ROW3 - 4, UX, 336, FN, 5, 5, 20, dash=True))
o.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible"><path id="big-up" d="M{UX},{ROW3 - 10} L{UX},350" fill="none" stroke="none"/></svg>')
o.append(p(f"position:absolute;left:{UX - 70}px;top:350px;width:140px;padding:6px 0;border-radius:999px;background:{FN};text-align:center;font-size:24px;font-weight:700;color:#FFFFFF", "onAdd()", PATH(5, "big-up", 1300)))
o.append(tag(1150, ROW3 + 140, "담기를 누르면 App의 handleAdd가 실행돼요", FN, 5, 26, lead=False))
o.append(tag(96, 950, "값은 아래로 넘기고, 바꿔 달라는 부탁은 함수를 불러서 위로 올려요", INK, 6, 30, lead=False))
W("big", o, "오늘의 큰 그림이에요. 장바구니 숫자 count와 그 숫자를 바꾸는 handleAdd 함수는 모두 App이 가져요. App은 Header에 count를 props로 넘겨서 몇 잔인지 보여 주게 해요. MenuList에는 handleAdd 함수를 onAdd라는 이름으로 넘겨요. 카드는 MenuList 안에서 그려지니까, MenuList는 받은 onAdd를 카드마다 그대로 다시 넘겨요. 카드는 담기를 누르면 받은 onAdd를 불러요. 그러면 App의 handleAdd가 실행되고, App이 숫자를 바꿔요. 값은 아래로, 부탁은 위로 가요. Footer는 오늘 바뀌지 않아요.")

# smallest: App side
o = [sec("smallest")] + head(P1, "App이 숫자와 바꾸는 함수를 만들고, 아래로 넘겨요")
es = ed("min", a=5, b=20, top=196, w=1150, fs=26)
o.append(es.html())
o.append(es.tint(1, 1, 1, APPC, 0.30))
o.append(tag(es.end(1) + 30, es.cy(1), "숫자는 App에", APPC, 1, 24))
o.append(es.tint(2, 3, 3, FN, 0.26))
o.append(tag(es.end(4) + 30, es.cy(4), "바꾸는 함수도 App에", FN, 2, 24))
i_h = es.find("count={count}")
o.append(es.boxw(3, i_h, "count={count}", VAL))
o.append(tag(es.end(i_h) + 30, es.cy(i_h), "Header에는 숫자", VAL, 3, 24))
i_on = es.find("onAdd={handleAdd}")
o.append(es.boxw(4, i_on, "onAdd={handleAdd}", FN))
o.append(tag(es.end(i_on) + 30, es.cy(i_on), "MenuList에는 함수", FN, 4, 24))
bm0 = Browser(BX, 196, BW, "min0", h_css=478)
o.append(bm0.html())
o.append(box(5, *bm0.rect(bar("min0"), 6), APPC, 4, 14))
o.append(tag(BX, 196 + bm0.h + 36, "장바구니 0잔", APPC, 5, 28, lead=False))
o.append(why("숫자를 바꾸는 코드를 App 한 곳에 두면 카드가 몇 장이든 고칠 곳은 하나예요.", 6))
W("smallest", o, "가장 작은 예제부터 만들어요. App에 useState로 count를 만들어요. 9강에서 배운 그대로예요. 그 아래에 handleAdd 함수를 만들어요. handleAdd는 count를 1 늘려요. Header에는 count={count}로 숫자를 넘겨요. 7강에서 배운 props예요. MenuList에는 onAdd={handleAdd}로 함수를 넘겨요. 함수도 값이라서 숫자처럼 props로 넘길 수 있어요. Header는 count를 받도록 타입에 count: number를 적고 장바구니 문장에 써요. 화면 위쪽에 장바구니 0잔이 보여요." + SHOT + PRET + CLIP)

# MenuList passes it on
o = [sec("relay")] + head(P1, "MenuList는 받은 onAdd를 카드에 그대로 넘겨요")
er1 = ed("min", "components/MenuList.tsx", a=4, b=9, top=196, w=1060, fs=26)
o.append(er1.html())
o.append(er1.tint(1, 1, 1, FN, 0.30))
o.append(tag(er1.end(1) + 30, er1.cy(1), "함수를 받는다고 적어요", FN, 1, 24))
i_sg = er1.find("{ onAdd }")
o.append(er1.boxw(2, i_sg, "{ onAdd }", FN))
er2 = ed("min", "components/MenuList.tsx", a=27, b=36, top=er1.top + er1.h + 24, w=1060, fs=26)
o.append(er2.html())
i_pass = er2.find("onAdd={onAdd}")
o.append(er2.boxw(3, i_pass, "onAdd={onAdd}", FN))
o.append(tag(er2.end(i_pass) + 30, er2.cy(i_pass), "받은 그대로 넘겨요", FN, 3, 24))
# the path on the right: App -> MenuList -> MenuCard
RX = 1300
for k, (t, c, y) in enumerate([("App", APPC, 220), ("MenuList", SLATE, 470), ("MenuCard", CARDC, 720)]):
    o.append(nbox(RX, y, 520, 110, t, c, None, 4, fs=32))
o.append(arrow(RX + 260, 330, RX + 260, 466, FN, 4, 5, 18))
o.append(label(RX + 260, 398, "onAdd={handleAdd}", FN, 4, 22))
o.append(arrow(RX + 260, 580, RX + 260, 716, FN, 5, 5, 18))
o.append(label(RX + 260, 648, "onAdd={onAdd}", FN, 5, 22))
o.append(why("카드는 MenuList 안에서 그려져서, App이 준 함수를 MenuList가 한 번 더 넘겨야 카드까지 가요.", 6))
W("relay", o, "App이 넘긴 onAdd는 MenuList가 받아요. MenuList 타입에 onAdd: () => void를 적고, 함수 괄호 안에서 { onAdd }로 꺼내요. 7강에서 props를 꺼내던 모양과 같아요. MenuList는 이 함수를 쓰지 않고, 카드를 그리는 map에서 onAdd={onAdd}로 카드마다 그대로 넘겨요. 왼쪽 onAdd는 카드가 받을 이름이고, 오른쪽 onAdd는 MenuList가 받은 값이에요. 검색어 keyword는 9강처럼 MenuList 안에 그대로 둬요. 검색어는 검색칸과 카드 목록만 보니 MenuList면 충분해요." + PRET)

# smallest: card side
o = [sec("smallest2")] + head(P1, "카드는 받은 onAdd를 버튼에 그대로 붙여요")
ec1 = ed("min", "components/MenuCard.tsx", a=0, b=8, top=196, w=1150, fs=24)
o.append(ec1.html())
i_t = ec1.find("onAdd: () => void")
o.append(ec1.tint(1, i_t, 1, FN, 0.30))
o.append(tag(ec1.end(i_t) + 30, ec1.cy(i_t), "함수를 받는다고 적어요", FN, 1, 24))
ec2 = ed("min", "components/MenuCard.tsx", a=19, b=29, top=ec1.top + ec1.h + 24, w=1150, fs=24)
o.append(ec2.html())
i_b = ec2.find("onClick={onAdd}")
o.append(ec2.boxw(2, i_b, "onClick={onAdd}", FN))
o.append(tag(ec2.end(i_b) + 30, ec2.cy(i_b), "누르면 onAdd를 불러요", FN, 2, 24))
bm = Browser(BX, 196, BW, "min", h_css=740, y0=120, tid="sm-br")
o.append(bm.html())
btns = dom("min")["button"]
def mid(b):
    x, y, w_, h_ = bm.rect(b["rect"], 0)
    return x + w_ / 2, y + h_ / 2
o.append(cursor(3, *mid(btns[0])))
o.append(cursor(4, *mid(btns[1])))
o.append(cursor_off(5))
o.append(box(5, *bm.rect(bar("min"), 6), APPC, 4, 14))
o.append(tag(BX, 196 + bm.h + 30, "아메리카노 두 번, 모카 한 번: 3잔", APPC, 5, 28, lead=False))
W("smallest2", o, "이번에는 MenuCard 쪽이에요. 7강에서 props 타입에 name: string처럼 받을 값을 적었어요. 여기에 onAdd: () => void를 더해요. 함수 하나를 받는다는 뜻이에요. 읽는 법은 다음 장에서 봐요. 9강에서 빼기와 더하기가 있던 자리에는 담기 버튼을 두고 onClick={onAdd}를 붙여요. 버튼을 누르면 받은 onAdd를 부르고, onAdd는 MenuList를 거쳐 온 App의 handleAdd라서 App의 count가 1 늘어요. 아메리카노 담기를 두 번, 모카 담기를 한 번 누르니 위쪽 숫자가 3잔이 됐어요. 카드 코드에는 count도 setCount도 없어요." + SHOT + PRET + CLIP)

# =====================================================================================================================
# Part 2: passing a function as a prop
# =====================================================================================================================
P2 = "2. 함수를 props로 넘기기"
o = [sec("ptype")] + head(P2, "onAdd: () => void는 받는 값도 돌려주는 값도 없는 함수예요")
TY = [("name", ": ", "string", VAL, "글자"), ("price", ": ", "number", VAL, "숫자"), ("onAdd", ": ", "() => void", FN, "함수")]
for k, (nm, colon, ty, c, kind) in enumerate(TY):
    y = 260 + k * 130
    o.append(p(f"position:absolute;left:220px;top:{y}px;font-family:{MONO};font-size:60px;font-weight:700;color:{INK};white-space:pre", f'<span style="color:{c}">{nm}</span>{colon}<span style="color:{c}">{e(ty)}</span>;', rise(1) if k < 2 else rise(2)))
    o.append(p(f"position:absolute;left:1240px;top:{y + 14}px;font-size:36px;font-weight:700;color:{c}", kind, fade(1) if k < 2 else fade(2)))
# reading the function type
FX = 220 + tw("onAdd: ", 60)
o.append(underline(3, FX, FX + tw("()", 60), 260 + 2 * 130 + 86, FN, 6))
o.append(tag(FX - 40, 720, "( ) 안이 비었어요: 부를 때 넘기는 값이 없어요", FN, 3, 30, lead=False))
o.append(underline(4, FX + tw("() => ", 60), FX + tw("() => void", 60), 260 + 2 * 130 + 86, FN, 6))
o.append(tag(FX - 40, 790, "void: 돌려주는 값이 없어요", FN, 4, 30, lead=False))
o.append(note(220, 860, 1500, "4강에서 배운 타입 적기와 같은 자리예요. 값 대신 함수 모양을 적어요.", SUB, 28, rise(4)))
o.append(why("함수 모양을 적어 두면 잘못 넘기거나 잘못 부를 때 VS Code가 빨간 밑줄로 알려 줘요.", 5))
W("ptype", o, "props 타입에 적은 onAdd: () => void를 읽어 봐요. name 옆에 string을 적으면 글자를 받는다는 뜻이었어요. onAdd 옆에는 함수의 모양을 적어요. 앞의 빈 괄호는 이 함수를 부를 때 아무 값도 넘기지 않는다는 뜻이에요. 화살표 뒤의 void는 이 함수가 돌려주는 값이 없다는 뜻이에요. 자바스크립트 4강의 화살표 함수와 모양이 닮았지만, 여기서는 함수를 만드는 게 아니라 함수의 모양을 적은 타입이에요. 이렇게 적어 두면 5파트에서 볼 실수를 VS Code가 미리 잡아 줘요.")

# pass by name, like 69 and 75
o = [sec("pass")] + head(P2, "함수는 괄호 없이 이름만 넘겨요. 자바스크립트 4강, 9강에서 본 모양이에요")
PS = [("자바스크립트 4강", "setTimeout(sayDone, 2000);", "sayDone", "2초 뒤에 불러 줘"),
      ("자바스크립트 9강", 'button.addEventListener("click", addOne);', "addOne", "누르면 불러 줘"),
      ("React 10강", "<MenuList onAdd={handleAdd} />", "handleAdd", "필요할 때 불러 줘")]
for k, (ch, code_, fn, mean) in enumerate(PS):
    y = 240 + k * 200
    c = FN if ch == "React 10강" else GRAY
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:160px;border-bottom:2px solid {LINE}">'
             + p(f"position:absolute;left:0;top:52px;font-size:28px;font-weight:900;color:{c}", ch)
             + p(f"position:absolute;left:270px;top:46px;font-family:{MONO};font-size:34px;color:{INK};white-space:pre", light(code_).replace(e(fn), f'<span style="background:rgba(178,106,0,0.18);border-radius:6px;padding:0 4px">{e(fn)}</span>', 1))
             + p(f"position:absolute;left:1350px;top:48px;font-size:32px;font-weight:700;color:{c}", e(mean)) + '</div>')
o.append(tag(96, 900, "넘길 때는 이름만, 부르는 건 받은 쪽이 나중에 해요", INK, 4, 30, lead=False))
W("pass", o, "함수를 넘기는 모양은 이미 두 번 봤어요. 자바스크립트 4강에서 setTimeout에 sayDone을 괄호 없이 넘기면 2초 뒤에 불러 줬어요. 자바스크립트 9강에서 addEventListener에 addOne을 넘기면 버튼을 누를 때 불러 줬어요. 오늘도 같아요. MenuList에 handleAdd를 괄호 없이 넘기면 MenuList가 카드에 건네고, 카드가 담기를 누를 때 불러 줘요. 이름만 넘기는 건 함수 자체를 건네는 것이고, 괄호를 붙이면 그 자리에서 바로 실행해요. 다음 장에서 괄호를 붙이면 어떻게 되는지 봐요. 코드 칸은 자바스크립트 4강, 9강 덱의 코드를 그대로 옮겼어요.")

# handleAdd vs handleAdd()
o = [sec("callvs")] + head(P2, "handleAdd()처럼 괄호를 붙이면 그리는 동안 바로 실행돼요")
ok_ = ed("min", a=12, b=19, top=196, w=820, fs=24)
o.append(ok_.html())
i1 = ok_.find("onAdd={handleAdd}")
o.append(ok_.boxw(1, i1, "handleAdd", GR))
o.append(sat_label(96, ok_.top + ok_.h + 14, "괄호 없이: 누를 때 불러요", GR, fade(1), 26))
bad = ed("call_parent", a=12, b=19, left=1004, top=196, w=820, fs=24, squig={3: "onAdd"})
o.append(bad.html())
i2 = bad.find("onAdd={handleAdd()}")
o.append(bad.boxw(2, i2, "handleAdd()", RED))
o.append(sat_label(1004, bad.top + bad.h + 14, "괄호를 붙이면: 그리면서 바로 불러요", RED, fade(2), 26))
msg, code, _, _, _ = tsc_msg("call_parent")
o.append(hover(1004, bad.top + bad.h + 64, 820, msg, code, 3))
rows = con_rows("call_parent", "call_parent")
o.append(console(1004, bad.top + bad.h + 190, 820, rows, 20, rise(4)))
# the loop: three chips with arrows between them and one long arrow back to the start
LY = bad.top + bad.h + 110
cx_, ends = 96, []
for k, (t, c) in enumerate([("App 그리기", APPC), ("handleAdd() 실행", FN), ("setCount", APPC)]):
    w_ = tw(t, 24) + 38
    o.append(chip(cx_, LY, t, c, rise(4) + DELAY(k * 150), 24, mono=False))
    ends.append((cx_, cx_ + w_))
    cx_ += w_ + 70
for k in range(2):
    o.append(arrow(ends[k][1] + 10, LY + 26, ends[k + 1][0] - 10, LY + 26, GRAY, 4, 4, 14))
mx0, mx1 = (ends[0][0] + ends[0][1]) / 2, (ends[2][0] + ends[2][1]) / 2
o.append(f'<svg{fade(4)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible">'
         f'<path d="M{mx1},{LY + 58} L{mx1},{LY + 110} L{mx0},{LY + 110} L{mx0},{LY + 70}" fill="none" stroke="{RED}" stroke-width="4"/>'
         f'<path d="M{mx0 - 10},{LY + 80} L{mx0},{LY + 64} L{mx0 + 10},{LY + 80}" fill="none" stroke="{RED}" stroke-width="4"/></svg>')
o.append(label((mx0 + mx1) / 2, LY + 110, "다시 그리기", RED, 4, 22, mono=False))
o.append(p(f"position:absolute;left:96px;top:{LY + 160}px;width:820px;font-size:26px;color:{RED};font-weight:700", "숫자가 바뀌면 다시 그리고, 그리면서 또 실행해요. 끝이 없어요", fade(4)))
W("callvs", o, "두 줄은 괄호 두 개만 달라요. 왼쪽처럼 handleAdd를 이름만 넘기면 MenuList를 거쳐 카드가 담기를 누를 때 불러요. 오른쪽처럼 handleAdd()라고 적으면 App이 화면을 그리는 그 순간에 handleAdd가 실행돼요. handleAdd는 setCount로 숫자를 바꾸고, 숫자가 바뀌면 React가 App을 다시 그려요. 다시 그리면서 또 handleAdd()를 실행해요. 끝없이 돌다가 React가 Too many re-renders, 다시 그리기가 너무 많다며 멈춰요. 화면은 하얗게 비어요. VS Code도 미리 알려 줘요. handleAdd()는 실행한 결과, 즉 void라서 함수 자리에 맞지 않는다는 메시지예요." + TSC + CONS + PRET)

# naming
o = [sec("naming")] + head(P2, "받는 쪽 이름은 on~, 넘기는 함수 이름은 handle~로 지어요")
NM = ed("min", a=12, b=19, top=200, w=900, fs=28)
o.append(NM.html())
i_on2 = NM.find("onAdd={handleAdd}")
x0 = NM.cx(i_on2, NM.lines[i_on2][:NM.lines[i_on2].index("onAdd")])
o.append(underline(1, x0, x0 + tw("onAdd", NM.fs), NM.ly(i_on2) + NM.fs * NM.lh - 4, CARDC, 5))
x1 = NM.cx(i_on2, NM.lines[i_on2][:NM.lines[i_on2].index("handleAdd")])
o.append(underline(2, x1, x1 + tw("handleAdd", NM.fs), NM.ly(i_on2) + NM.fs * NM.lh - 4, APPC, 5))
NT = [("onAdd", "MenuList와 카드가 받는 이름", "담기를 할 때 (on)", CARDC, 1), ("handleAdd", "App이 만든 함수", "담기를 맡아 처리해요 (handle)", APPC, 2),
      ("onClick", "button이 받는 이름", "React가 정해 둔 이름", GRAY, 3)]
for k, (nm, who, mean, c, od) in enumerate(NT):
    y = 220 + k * 190
    o.append(f'<div{rise(od)} style="position:absolute;left:1080px;top:{y}px;width:744px;height:160px;border-left:6px solid {c};padding-left:28px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center;gap:8px">'
             + p(f"font-family:{MONO};font-size:38px;font-weight:700;color:{c}", nm) + p(f"font-size:26px;color:{SUB}", e(who + " · " + mean)) + '</div>')
o.append(note(96, NM.top + NM.h + 40, 900, "이름은 약속이에요. 다르게 지어도 오류는 나지 않지만, on~과 handle~을 보면 누가 받고 누가 처리하는지 바로 보여요.", SUB, 28, rise(4)))
o.append(why("버튼의 onClick처럼 on~으로 지으면 카드도 버튼처럼 '~할 때 부를 함수'를 받는다는 게 이름에 보여요.", 5))
W("naming", o, "이름 짓는 약속이 있어요. 함수를 받는 props 이름은 on으로 시작해요. onAdd는 담기를 할 때라는 뜻이에요. MenuList도 카드에 넘길 때 같은 이름 onAdd를 써서, 어디서 와서 어디로 가는지 따라가기 쉬워요. button의 onClick이 누를 때라는 뜻인 것과 같아요. 그 자리에 넘기는 부모의 함수는 handle로 시작해요. handleAdd는 담기를 맡아 처리한다는 뜻이에요. 이 이름은 React가 정한 문법이 아니라 많은 사람이 쓰는 약속이라 다르게 지어도 오류는 나지 않아요. 다만 onClick은 React가 정해 둔 이름이라 button에는 꼭 onClick으로 적어요." + PRET)

# =====================================================================================================================
# Part 3: calling with a value
# =====================================================================================================================
P3 = "3. 값을 들고 부르기"
o = [sec("needid")] + head(P3, "세 카드가 같은 함수를 불러요. 어느 메뉴를 담았는지 모르죠")
el = ed("min_log", a=5, b=12, top=196, w=1150, fs=26)
o.append(el.html())
i_l = el.find("console.log")
o.append(el.tint(1, i_l, 1, FN, 0.30))
bl = Browser(BX + 30, 196, 450, "min_log", h_css=926, y0=126)
o.append(bl.html())
for k, b in enumerate([b for b in dom("min_log")["button"] if bl.vis(b["rect"])]):
    o.append(box(2, *bl.rect(b["rect"], 5), CARDC, 4, 24))
rows = con_rows("min_log", "min_log")
o.append(console(96, el.top + el.h + 40, 1150, rows, 24, rise(3)))
o.append(tag(96, el.top + el.h + 40 + 48 + 3 * 54 + 50, "아메리카노, 모카, 녹차를 눌렀는데 세 줄이 똑같아요", RED, 4, 30, lead=False))
W("needid", o, "장바구니에 무엇을 담았는지 알고 싶어서 handleAdd에 console.log를 하나 넣었어요. 아메리카노, 모카, 녹차의 담기를 차례로 눌렀어요. Console에는 담기를 눌렀어요가 세 번 찍혀요. 세 줄이 모두 똑같아요. 세 카드가 모두 MenuList에게서 같은 handleAdd를 받았고, 부를 때 아무것도 넘기지 않았기 때문이에요. 어느 카드에서 눌렀는지 App에 알려 주려면 부를 때 메뉴 번호를 같이 넘겨야 해요." + CONS + SHOT + PRET)

o = [sec("arrow")] + head(P3, "() => onAdd(id)로 메뉴 번호를 들고 불러요")
ea = ed("id", "components/MenuCard.tsx", a=0, b=9, top=196, w=1060, fs=22)
o.append(ea.html())
i_ty = ea.find("onAdd: (id: number) => void")
o.append(ea.tint(1, i_ty, 1, FN, 0.30))
o.append(tag(ea.end(i_ty) + 24, ea.cy(i_ty), "숫자 하나를 받는 함수", FN, 1, 22))
o.append(ea.tint(1, ea.find("id: number;"), 1, VAL, 0.26))
ea2 = ed("id", "components/MenuCard.tsx", a=22, b=29, top=ea.top + ea.h + 20, w=1060, fs=22)
o.append(ea2.html())
i_ar = ea2.find("onClick={() => onAdd(id)}")
o.append(ea2.boxw(2, i_ar, "() => onAdd(id)", FN))
o.append(tag(ea2.end(i_ar) + 24, ea2.cy(i_ar), "누르면 번호를 넣어 불러요", FN, 2, 22))
eal = ed("id", "components/MenuList.tsx", a=28, b=36, left=1200, top=196, w=624, fs=20)
eal.attrs = rise(3)
o.append(eal.html())
o.append(eal.tint(3, eal.find("id={m.id}"), 1, VAL, 0.26))
eaa = ed("id", a=8, b=12, left=1200, top=eal.top + eal.h + 20, w=624, fs=20)
eaa.attrs = rise(3)
o.append(eaa.html())
o.append(eaa.tint(3, 0, 1, APPC, 0.26))
rows = con_rows("id", "id")
o.append(console(1200, eaa.top + eaa.h + 20, 624, rows, 20, rise(4)))
o.append(why("onClick={onAdd(id)}처럼 바로 쓰면 그리는 순간 실행돼서, 누를 때 부를 함수를 새로 만들어 감싸요.", 5))
W("arrow", o, "카드가 자기 메뉴 번호를 알아야 넘길 수 있어요. 그래서 MenuList의 map에서 id={m.id}를 하나 더 넘기고, 카드 타입에 id: number를 더해요. 8강에서 본 key는 React가 쓰는 값이라 카드 안에서는 꺼낼 수 없어서 따로 넘겨요. onAdd의 타입은 (id: number) => void로 바꿔요. 숫자 하나를 받는 함수라는 뜻이에요. MenuList 타입의 onAdd도 똑같이 바꿔요. 버튼에는 onClick={() => onAdd(id)}를 붙여요. 누르면 이 화살표 함수가 실행되고, 그 안에서 onAdd에 번호를 넣어 불러요. App의 handleAdd도 id를 받도록 고쳤어요. 이제 Console에 1, 3, 4가 찍혀요." + CONS + PRET + CLIP)

# when it runs: three ways
o = [sec("when")] + head(P3, "그릴 때 실행되나, 누를 때 실행되나")
o.append(p(f"position:absolute;left:1000px;top:210px;width:380px;text-align:center;font-size:30px;font-weight:700;color:{GRAY}", "그릴 때", fade(1)))
o.append(p(f"position:absolute;left:1420px;top:210px;width:380px;text-align:center;font-size:30px;font-weight:700;color:{GRAY}", "누를 때", fade(1)))
WH = [("onClick={onAdd}", "넘기기만", "onAdd()", GR, "값 없이 부를 때"), ("onClick={onAdd(id)}", "onAdd(id) 실행", "아무 일 없음", RED, "그리자마자 실행"),
      ("onClick={() => onAdd(id)}", "함수 만들기만", "onAdd(id)", GR, "번호를 들고 부를 때")]
for k, (code_, draw, click, c, mean) in enumerate(WH):
    y = 290 + k * 190
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:160px;border-bottom:2px solid {LINE}">'
             + p(f"position:absolute;left:0;top:34px;font-family:{MONO};font-size:34px;color:{INK};white-space:pre", light(code_))
             + p(f"position:absolute;left:0;top:96px;font-size:24px;font-weight:700;color:{c}", e(mean))
             + p(f"position:absolute;left:904px;top:48px;width:380px;text-align:center;font-family:{MONO if '(' in draw else SANS};font-size:28px;font-weight:700;color:{RED if c == RED else SUB}", e(draw))
             + p(f"position:absolute;left:1324px;top:48px;width:380px;text-align:center;font-family:{MONO if '(' in click else SANS};font-size:28px;font-weight:700;color:{c if c == GR else GRAY}", e(click)) + '</div>')
o.append(tag(96, 900, "괄호가 바로 보이면 그 자리에서 실행돼요. 화살표로 감싸면 누를 때까지 기다려요", INK, 4, 30, lead=False))
W("when", o, "버튼에 함수를 붙이는 세 가지 모양을 그릴 때와 누를 때로 나눠 봐요. 첫째 onClick={onAdd}는 그릴 때 함수를 넘기기만 하고, 누르면 onAdd를 값 없이 불러요. 둘째 onClick={onAdd(id)}는 괄호가 붙어 있어서 그리는 순간 onAdd(id)가 실행돼요. 버튼에는 그 결과인 void가 들어가서 눌러도 아무 일이 없어요. 앞 장의 handleAdd()와 같은 실수예요. 셋째 onClick={() => onAdd(id)}는 그릴 때 화살표 함수를 만들어 넘기기만 하고, 누를 때 그 안의 onAdd(id)가 실행돼요. 번호를 들고 불러야 하면 셋째 모양을 써요.")

# the order of one click
o = [sec("order")] + head(P3, "모카 담기를 한 번 누르면 이 순서로 움직여요")
o.append(nbox(120, 210, 640, 120, "App", APPC, "count 0 → 1", 1, fs=36, tid="ord-app"))
o.append(nbox(120, 440, 240, 120, "Header", MAG, "0잔 → 1잔", 1, fs=30))
o.append(nbox(400, 440, 360, 120, "MenuList", SLATE, "받은 onAdd를 넘겼을 뿐", 1, fs=30))
for k, nm in enumerate(["아메리카노", "라떼", "모카", "녹차"]):
    moca = nm == "모카"
    o.append(nbox(120 + k * 164, 690, 148, 120, nm, CARDC if moca else GRAY, f"id {k + 1}", 1, fs=25 if k == 0 else 28))
o.append(tag(120, 850, "MenuCard 네 장", GRAY, 1, 24, lead=False))
# the call goes up from the mocha card
o.append(arrow(500, 684, 500, 566, FN, 3, 5, 18, dash=True))
o.append(arrow(500, 434, 500, 336, FN, 3, 5, 18, dash=True))
o.append(label(500, 388, "onAdd(3)", FN, 3, 24))
# the functions are called again from App down
o.append(arrow(240, 334, 240, 434, APPC, 6, 5, 18))
o.append(arrow(690, 334, 690, 434, APPC, 6, 5, 18))
for x in (194, 358, 560, 686):
    o.append(arrow(x if x != 560 else 548, 564, x if x != 560 else 548, 684, APPC, 6, 5, 18) if x > 380 else arrow(430 if x == 358 else 415, 564, x, 684, APPC, 6, 5, 18))
o.append(label(690, 388, "새 props", APPC, 6, 24, mono=False))
STEPS = [("1", "담기 버튼을 눌러요", "MenuCard", CARDC), ("2", "() => onAdd(3)이 실행돼요", "MenuCard", CARDC), ("3", "MenuList를 거쳐 온 onAdd라서 handleAdd(3)이 실행돼요", "App", FN),
         ("4", "setCount(count + 1)로 숫자를 바꿔 달라고 해요", "App", APPC), ("5", "React가 App 함수를 다시 불러요", "App", APPC),
         ("6", "Header, MenuList, 카드 네 장의 함수도 새 props로 다시 불려요", "App", APPC), ("7", "화면에서 바뀌는 곳은 Header의 숫자예요", "Header", MAG)]
def step_html(t):
    """Code words in a step line in mono; each piece of the line is colored once."""
    parts = re.split(r"(\(\) => onAdd\(3\)|handleAdd\(3\)|setCount\(count \+ 1\)|\bonAdd(?=[가-힣]))", t)
    col = {"handleAdd(3)": FN, "setCount(count + 1)": APPC}
    return "".join(f'<span style="font-family:{MONO};color:{col.get(x, FN)}">{e(x)}</span>' if k % 2 else e(x) for k, x in enumerate(parts))


for k, (n, t, who, c) in enumerate(STEPS):
    y = 200 + k * 98
    od = [2, 2, 3, 4, 5, 6, 7][k]
    o.append(f'<div{rise(od)}{DIM("ord")} style="position:absolute;left:840px;top:{y}px;width:984px;height:90px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             + p(f"width:56px;height:56px;flex:none;border-radius:50%;background:{c};color:#FFFFFF;font-size:28px;font-weight:900;line-height:56px;text-align:center", n)
             + p(f"font-size:29px;line-height:1.35;color:{INK}", step_html(t)) + '</div>')
o.append(tag(96, 940, "함수는 여럿이 다시 불리지만 화면은 달라진 곳만 고쳐요", INK, 7, 30, lead=False))
W("order", o, "모카의 담기를 한 번 눌렀을 때 일어나는 일을 순서대로 따라가요. 1번, 버튼을 눌러요. 2번, 버튼에 붙인 화살표 함수가 실행되고 onAdd(3)을 불러요. 3번, 카드가 받은 onAdd는 MenuList가 그대로 넘겨준 App의 handleAdd라서 handleAdd(3)이 실행돼요. MenuList는 중간에서 아무것도 하지 않아요. 4번, handleAdd 안의 setCount로 count를 1로 바꿔 달라고 해요. 5번, state가 바뀌었으니 React가 App 함수를 다시 불러요. 이때 count는 1이에요. 6번, App이 그리는 Header와 MenuList도 새 props로 다시 불리고, MenuList가 그리는 카드 네 장도 다시 불려요. 누르지 않은 카드도, 그림에 없는 Footer도 마찬가지예요. 7번, React는 새로 그린 결과를 앞의 것과 견줘서 달라진 곳만 고쳐요. 여기서는 Header의 장바구니 0잔이 1잔으로 바뀐 것뿐이에요. 카드가 한 일은 1번과 2번뿐이에요. 9강의 직접 해 보기에서 함수마다 다시 불린 횟수를 봤어요. 이번 강의의 직접 해 보기에서도 같은 방법으로 볼 수 있어요.")

# cart of menus and the total
o = [sec("cart")] + head(P3, "번호로 메뉴를 찾아 장바구니 배열에 담고, 합계를 내요")
ect = ed("cart", a=6, b=25, top=196, w=1150, fs=22)
o.append(ect.html())
o.append(ect.tint(1, 1, 1, APPC, 0.28))
o.append(tag(ect.end(1) + 26, ect.cy(1), "9강에서 본 꺾쇠", APPC, 1, 22))
i_f = ect.find("menus.find")
o.append(ect.tint(2, i_f, 1, FN, 0.26))
o.append(tag(ect.end(i_f) + 26, ect.cy(i_f), "자바스크립트 6강의 find", FN, 2, 22))
i_s = ect.find("[...cart, menu]")
o.append(ect.tint(2, i_s, 1, FN, 0.26))
o.append(tag(ect.end(i_s) + 26, ect.cy(i_s), "자바스크립트 11강의 펼치기로 새 배열", FN, 2, 22))
i_r = ect.find("cart.reduce")
o.append(ect.tint(3, i_r, 1, APPC, 0.26))
o.append(tag(ect.end(i_r) + 26, ect.cy(i_r), "자바스크립트 6강의 reduce", APPC, 3, 20))
bc = Browser(BX, 196, BW, "cart", h_css=524)
o.append(bc.html())
o.append(box(4, *bc.rect(bar("cart"), 6), APPC, 4, 14))
o.append(box(4, *bc.rect(bar("cart", "합계"), 6), APPC, 4, 14))
o.append(tag(BX, 196 + bc.h + 36, "4500 + 5500 + 4800 = 14800원", APPC, 4, 28, lead=False))
W("cart", o, "번호를 받았으니 무엇을 담았는지 기억할 수 있어요. count 대신 cart라는 배열 state를 만들어요. 빈 배열로 시작하니 9강에서처럼 꺾쇠로 Menu 배열이라고 적어요. handleAdd는 자바스크립트 6강의 find로 번호가 같은 메뉴를 찾고, 찾았으면 자바스크립트 11강의 펼치기로 원래 담긴 것 뒤에 그 메뉴를 붙인 새 배열을 setCart에 넣어요. 9강에서 배운 대로 배열 state는 push로 고치지 않고 새로 만들어요. 합계는 자바스크립트 6강의 reduce로 가격을 더해요. 잔 수는 cart.length로 Header에 넘기고, 합계는 머리말 아래에 한 줄로 보여 줘요. 아메리카노, 모카, 녹차를 하나씩 담으니 3잔, 14800원이에요. MenuList와 카드 코드는 앞 장과 똑같아요. 화면은 7줄부터예요. 그 위 import에는 { menus, type Menu }를 ./data/menu에서 가져오는 줄을 더해요. 전체 코드는 README 실습 3번에 있어요." + SHOT + PRET + CLIP)
