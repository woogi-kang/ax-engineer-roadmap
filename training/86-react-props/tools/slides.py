# Slides of the props deck (86), cover to part 3. Run through gen.py, which defines the helpers.

CARD_CLS = "mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100"
SHORT = " 카드 div의 긴 className은 …로 줄여 보여 줘요(5강에서 만든 그대로예요)."


def S(state, f, a=None, b=None):
    """Lines of a file with the card's long className cut to … (the same 84 classes on every slide)."""
    return [l.replace(CARD_CLS, "…") for l in L(state, f, a, b)]


def eds(state, f, left=96, top=196, w=1180, fs=22, a=None, b=None, **kw):
    lines = S(state, f, a, b)
    name = f.split("/")[-1]
    path = "my-cafe › src › " + " › ".join(f.split("/"))
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


MC, ML, MS, OB = "components/MenuCard.tsx", "components/MenuList.tsx", "components/MenuSection.tsx", "components/OrderButton.tsx"


def h2s(state):
    return [x for x in dom(state)["h2"]]


def rings_on(bw, state, needle, order, color, pad=4):
    out = []
    for x in dom(state)["p"] + dom(state)["h2"]:
        if needle in x["text"]:
            r = x["rect"]
            w = min(r[2], tw(x["text"], r[3] * 0.75) + 6)  # ring the words, not the whole block line
            out.append(box(order, *bw.rect([r[0], r[1], w, r[3]], pad + 2), color, 4, 8))
    return out


def codebox(x, y, w, code, color, order, fs=24, label=None, lc=None):
    s = ""
    if label:
        s += p(f"position:absolute;left:{x}px;top:{y - 38}px;font-size:22px;font-weight:700;color:{lc or color}", e(label), rise(order))
    s += p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:12px 20px;border-radius:12px;background:#FFFFFF;border:3px solid {color};font-family:{MONO};font-size:{fs}px;line-height:1.5;white-space:pre", light(code), rise(order))
    return s


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 7강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">props로<br>데이터 전달하기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">카드 컴포넌트 하나에 이름과 가격을 넘겨<br>메뉴마다 다른 카드를 그려요</p>']
AX, AY = 1150, 210
cov.append(f'<div{rise(2)} style="position:absolute;left:{AX + 150}px;top:{AY}px;width:340px;height:84px;box-sizing:border-box;border-radius:14px;border:3px solid #5BC48A;background:#1D2330;font-family:{MONO};font-size:30px;font-weight:700;color:#5BC48A;line-height:78px;text-align:center">&lt;MenuList /&gt;</div>')
COV = [("아메리카노", "4500"), ("라떼", "5000"), ("모카", "5500")]
for k, (nm, pr) in enumerate(COV):
    y = AY + 190 + k * 210
    cov.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><path d="M{AX + 190},{AY + 84} L{AX + 190},{y + 60} L{AX + 250},{y + 60}" fill="none" stroke="#5C6B85" stroke-width="3"/></svg>')
    cov.append(f'<div{rise(3)}{DELAY(k * 120)} style="position:absolute;left:{AX + 250}px;top:{y}px;width:420px;height:150px;box-sizing:border-box;border-radius:16px;border:3px solid #E79A2C;background:#F6F5F1;padding:20px 26px">'
               + p("font-size:34px;font-weight:700;color:#7A3E06", nm) + p("margin-top:6px;font-size:26px;color:#B26A00", f"{pr}원") + '</div>')
    cov.append(p(f"position:absolute;left:{AX + 250}px;top:{y - 44}px;font-family:{MONO};font-size:22px;font-weight:700;color:#7FA6F2;white-space:nowrap", f'name="{nm}" price={{{pr}}}', fade(4) + DELAY(k * 120)))
W("cover", cov, "오늘은 컴포넌트에 값을 넘기는 방법을 배워요. 6강에서 메뉴판을 Header, MenuList, Footer로 나눴어요. 메뉴 카드 세 장은 모양이 같고 이름과 가격만 달라요. 카드를 MenuCard 컴포넌트 하나로 만들고, MenuList가 카드마다 다른 이름과 가격을 넘기게 해요. 이렇게 넘기는 값을 props라고 불러요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why props
# =====================================================================================================================
P1 = "1. 왜 props가 필요한가요"
o = [sec("why")] + head(P1, "메뉴 카드 세 장은 이름과 가격만 다르고 나머지는 똑같아요")
ew = eds("base85", ML, a=2, b=22, top=196, w=1180, fs=21)
o.append(ew.html())
for k, (nm, pr) in enumerate(COV):
    i = ew.find(nm)
    o.append(ew.boxw(1, i, nm, VAL))
    o.append(ew.boxw(1, i + 1, f"{pr}원", VAL))
for k in range(3):
    i = ew.find("<div", k)
    o.append(ew.tint(2, i, 5, GRAY, 0.16))
bw = Browser(1330, 196, 494, "base85")
o.append(bw.html())
o.append(tag(96, 950, "다섯 줄짜리 카드를 세 번 붙였어요. 메뉴가 열 개면 열 번이에요", INK, 2, 30, lead=False))
W("why", o, "6강에서 만든 MenuList.tsx예요. 카드 하나가 div부터 닫는 div까지 다섯 줄이에요. 이 다섯 줄을 세 번 붙여 넣고 이름과 가격만 바꿨어요. 파란 상자가 다른 곳이고, 회색으로 칠한 나머지는 세 장 모두 똑같아요. 6강에서 두 번 이상 쓰는 조각은 컴포넌트로 나누자고 했어요. 카드도 세 번 쓰니 컴포넌트로 만들어 봐요." + SHOT + PRET + SHORT, ("p1", "왜 props가 필요한가요"))

o = [sec("noprop")] + head(P1, "카드를 컴포넌트로 만들었더니 세 장 모두 아메리카노예요")
ec = eds("noprop", MC, a=2, b=11, top=236, w=1180, fs=22)
o.append(sat_label(96, 196, "MenuCard.tsx", CHI))
o.append(ec.html())
o.append(ec.boxw(1, ec.find("아메리카노"), "아메리카노", RED))
o.append(ec.boxw(1, ec.find("4500원"), "4500원", RED))
o.append(tag(ec.left + 700, ec.cy(ec.find("return")), "카드 안에 적어 둔 값", RED, 1, 26, lead=False))
el = ed("noprop", ML, a=4, b=9, top=ec.top + ec.h + 70, w=1180, fs=24)
el.attrs = rise(2)
o.append(sat_label(96, el.top - 36, "MenuList.tsx", PAR, rise(2)))
o.append(el.html())
o.append(el.tint(2, 1, 3, CHI, 0.24))
bn = Browser(1330, 196, 494, "noprop", tid="np-br")
o.append(bn.html())
o += rings_on(bn, "noprop", "아메리카노", 3, RED)
o += rings_on(bn, "noprop", "4500원", 3, RED)
o.append(shake(3, "np-br"))
W("noprop", o, "카드 다섯 줄을 MenuCard.tsx로 옮기고, MenuList에는 <MenuCard />를 세 줄 적었어요. 6강에서 배운 방법 그대로예요. 코드는 짧아졌는데 화면을 보면 세 장 모두 아메리카노 4500원이에요. MenuCard 안에 아메리카노와 4500원을 적어 뒀으니 몇 번을 불러도 같은 카드만 나와요. 6강의 담기 버튼은 어디서나 같아도 괜찮았지만, 메뉴 카드는 장마다 이름과 가격이 달라야 해요. 부를 때 이름과 가격을 같이 건네줄 방법이 필요해요." + SHOT + PRET + SHORT)

# big picture
o = [sec("big")] + head(P1, "부모가 값을 넘기고, 자식은 받아서 그려요. 넘기는 값이 props예요")
PX, PY = 760, 210
o.append(f'<div id="big-par"{rise(1)} style="position:absolute;left:{PX}px;top:{PY}px;width:400px;height:110px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {PAR};display:flex;flex-direction:column;justify-content:center;padding-left:28px">'
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{PAR}", "&lt;MenuList /&gt;") + p(f"font-size:22px;color:{SUB}", "부모: MenuCard를 부르는 쪽") + '</div>')
for k, (nm, pr) in enumerate(COV):
    cx = 160 + k * 560
    o.append(arrow(PX + 200, PY + 110, cx + 230, 600, GRAY, 2, 4, 16, wipe=True))
    o.append(chip(cx + 10, 470 - (0 if k != 1 else 0), f'name="{nm}" price={{{pr}}}', VAL, fly(3, "big-par") + DELAY(k * 120), fs=24))
    o.append(f'<div{rise(4)}{DELAY(k * 120)} style="position:absolute;left:{cx}px;top:610px;width:460px;height:200px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {CHI};padding:22px 28px">'
             + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{CHI}", "&lt;MenuCard /&gt;")
             + p(f"margin-top:14px;font-size:36px;font-weight:700;color:{INK}", nm) + p(f"margin-top:4px;font-size:28px;color:#B26A00", f"{pr}원") + '</div>')
o.append(p(f"position:absolute;left:{PX + 430}px;top:{PY + 20}px;font-size:24px;line-height:1.5;color:{SUB};width:560px", "props는 properties(속성)를 줄인 말이에요", fade(2)))
o.append(tag(96, 900, "같은 MenuCard에 다른 값을 넘기니 세 장이 달라졌어요", INK, 5, 30, lead=False))
W("big", o, "큰 그림이에요. MenuList가 MenuCard를 부르니 MenuList를 부모, MenuCard를 자식이라고 불러요. 부모는 자식을 부를 때 이름과 가격을 같이 건네요. HTML 태그에 속성을 적듯이 name과 price를 적어요. 자식은 받은 값으로 카드를 그려요. 이렇게 부모가 자식에게 넘기는 값을 props라고 해요. properties, 곧 속성을 줄인 말이에요. MenuCard는 하나인데 넘긴 값이 다르니 카드 세 장이 다르게 나와요.")

o = [sec("smallest")] + head(P1, "넘기는 곳 한 줄, 받는 곳 한 줄이면 카드가 달라져요")
s1 = ed("props", ML, a=4, b=9, top=230, w=1180, fs=26)
o.append(sat_label(96, 194, "MenuList.tsx (부모, 넘기는 곳)", PAR))
o.append(s1.html())
i_l = s1.find("라떼")
o.append(s1.boxw(1, i_l, 'name="라떼" price={5000}', VAL))
s2 = eds("props", MC, a=7, b=15, top=s1.top + s1.h + 70, w=1180, fs=24)
s2.attrs = rise(2)
o.append(sat_label(96, s2.top - 36, "MenuCard.tsx (자식, 받는 곳)", CHI, rise(2)))
o.append(s2.html())
o.append(s2.boxw(2, 0, "props", VAL))
o.append(s2.boxw(3, s2.find("props.name"), "{props.name}", VAL))
o.append(s2.boxw(3, s2.find("props.price"), "{props.price}", VAL))
bs = Browser(1330, 196, 494, "props")
o.append(bs.html())
x1, y1, w1, h1 = s1.word(i_l, 'name="라떼"')
o.append(link(2, x1 + w1 + 150, y1 + h1, s2.word(0, "props")[0] + 40, s2.ly(0), VAL))
lat = [x for x in h2s("props") if x["text"] == "라떼"][0]
o.append(box(4, *bs.rect(dom("props")["card"][1]["rect"], 6), VAL, 4, 14))
xn, yn, wn, hn = s2.word(s2.find("props.name"), "{props.name}")
bx, by = bs.pt(lat["rect"][0], lat["rect"][1] + lat["rect"][3] / 2)
o.append(link(4, xn + wn, yn + hn / 2, bx - 10, by, VAL))
W("smallest", o, "가장 짧은 모양이에요. 부모인 MenuList는 <MenuCard name=\"라떼\" price={5000} />처럼 태그 안에 이름과 값을 적어요. 자식인 MenuCard는 함수 괄호 안의 props로 받아요. 넘긴 값은 props 하나에 모두 들어 있어서, props.name이 라떼, props.price가 5000이에요. JSX 안에서 중괄호로 감싸 {props.name}이라고 적으면 그 자리에 라떼가 들어가요. 세 줄에 서로 다른 값을 넘기니 화면의 카드 세 장이 모두 달라졌어요. 다음 파트에서 한 조각씩 자세히 봐요." + SHOT + PRET + SHORT)

# =====================================================================================================================
# Part 2: send and receive
# =====================================================================================================================
P2 = "2. 넘기고 받기"
o = [sec("send")] + head(P2, "부모는 태그에 속성을 적듯이 값을 넘겨요")
es = ed("props", ML, top=196, w=1180, fs=28)
o.append(es.html())
i5 = es.find("아메리카노")
o.append(es.under(1, i5, 'name="아메리카노"', VAL, 6))
o.append(es.under(2, i5, "price={4500}", PUR, 6))
yb = es.top + es.h + 24
o.append(p(f"position:absolute;left:96px;top:{yb}px;width:1180px;font-size:28px;line-height:1.7;color:{INK}",
           f'<span style="font-family:{MONO};color:{VAL};font-weight:700">name="아메리카노"</span> 글자는 큰따옴표로', rise(1)))
o.append(p(f"position:absolute;left:96px;top:{yb + 56}px;width:1180px;font-size:28px;line-height:1.7;color:{INK}",
           f'<span style="font-family:{MONO};color:{PUR};font-weight:700">price={{4500}}</span> 숫자는 중괄호로 (중괄호 안은 JS 값)', rise(2)))
PXR = 1330
o.append(sat_label(PXR, 196, "HTML과 CSS 1강에서 배운 HTML 속성", GRAY, rise(3)))
o.append(codebox(PXR, 236, 494, '<img src="me.png" width="200" />', GRAY, 3, 22))
o.append(sat_label(PXR, 350, "오늘 적은 props", VAL, rise(3)))
o.append(codebox(PXR, 390, 494, '<MenuCard\n  name="라떼"\n  price={5000}\n/>', VAL, 3, 22))
o.append(note(PXR, 560, 494, "속성 이름(name, price)은 내가 정해요. 받는 쪽도 같은 이름으로 꺼내요.", SUB, 24, rise(3)))
o.append(why("속성으로 넘기면 MenuCard 하나로 메뉴마다 다른 카드를 그려요.", 4))
W("send", o, "넘기는 쪽부터 봐요. MenuList에서 MenuCard를 부를 때 태그 안에 name=\"아메리카노\"처럼 적어요. HTML과 CSS 3강에서 img 태그에 src와 width를 적던 모양과 같아요. 다른 점이 하나 있어요. 글자는 큰따옴표로 감싸고, 숫자는 중괄호로 감싸요. 3강에서 JSX 안의 중괄호는 JS 값을 넣는 자리라고 했어요. 그래서 price={4500}은 글자 4500이 아니라 숫자 4500을 넘겨요. 속성 이름 name과 price는 정해진 이름이 아니라 내가 지은 이름이에요. 받는 쪽에서도 같은 이름으로 꺼내요." + PRET)

o = [sec("receive")] + head(P2, "자식은 매개변수 props로 받고, 점으로 꺼내요")
er = eds("props", MC, top=196, w=1180, fs=25)
o.append(er.html())
i_f = er.find("function MenuCard")
o.append(er.lsp(1, i_f))
o.append(tag(er.end(i_f) + 40, er.cy(i_f), "넘어온 값이 모두 이 안에", VAL, 1, 26))
i_n = er.find("props.name")
o.append(er.lsp(2, i_n, 2))
o.append(er.under(2, i_n, "{props.name}", VAL, 5))
o.append(er.under(2, i_n + 1, "{props.price}", VAL, 5))
o.append(lspot_off(3))
o.append(tag(er.left + 700, er.cy(i_n - 2), "중괄호로 감싸 화면에 넣어요", VAL, 2, 26, lead=False))
PXR = 1330
for k, (nm, pr) in enumerate(COV):
    y = 220 + k * 190
    o.append(p(f"position:absolute;left:{PXR}px;top:{y}px;font-size:22px;font-weight:700;color:{GRAY}", f"{k + 1}번째 카드가 받은 props", rise(3) + DELAY(k * 100)))
    o.append(p(f"position:absolute;left:{PXR}px;top:{y + 36}px;width:494px;box-sizing:border-box;padding:14px 20px;border-radius:12px;background:#FFFFFF;border:3px solid {VAL};font-family:{MONO};font-size:24px;line-height:1.5;white-space:pre",
               light(f'{{ name: "{nm}", price: {pr} }}'), rise(3) + DELAY(k * 100)).replace('font-size:24px;line-height:1.5;white-space:pre', 'font-size:21px;line-height:1.5;white-space:pre'))
o.append(note(PXR, 800, 494, "함수는 하나인데 부를 때마다 props가 달라요", SUB, 26, rise(3)))
o.append(why("매개변수로 받아야 같은 함수가 부를 때마다 다른 값을 그려요(자바스크립트 4강의 매개변수).", 4))
W("receive", o, "받는 쪽이에요. MenuCard 함수의 괄호 안에 props라고 적어요. 부모가 태그에 적은 name과 price는 이 props 하나에 객체로 모여서 들어와요. 자바스크립트 5강에서 배운 객체예요. 그래서 props.name, props.price처럼 점으로 꺼내요. 꺼낸 값을 화면에 넣을 때는 JSX 안에서 중괄호로 감싸요. 뒤의 : MenuCardProps는 props의 모양을 적은 타입이에요. 조금 뒤에 봐요. 오른쪽은 카드 세 장이 각각 받은 props예요. MenuCard 함수는 하나지만, 자바스크립트 4강에서 함수에 다른 인자를 넣으면 다른 결과가 나왔듯이 카드도 다르게 그려져요." + PRET + SHORT)

o = [sec("log")] + head(P2, "console.log(props)로 찍어 보면 객체 하나가 보여요")
eg = eds("log", MC, a=7, b=11, top=196, w=1180, fs=28)
o.append(eg.html())
o.append(eg.tint(1, 1, 1, VAL, 0.26))
o.append(tag(eg.end(1) + 40, eg.cy(1), "잠깐 넣어 보는 줄", VAL, 1, 26))
rows = []
for c in ST["log"]["console"]:
    if c["type"] == "log":
        rows.append(c["text"])
import re as _re
def devtools(t):
    return _re.sub(r"name: ([^,]+),", lambda m: f"name: '{m.group(1)}',", t)
crow = [("info", devtools(t), "MenuCard.tsx:9") for t in rows]
o.append(console(96, eg.top + eg.h + 40, 1180, crow, 22, rise(2)))
o.append(spot(3, 96, eg.top + eg.h + 40 + 48, 1180, 2 * 52, pad=8))
o.append(spot_off(4))
o.append(note(1330, 196, 494, "F12를 누르고 Console 탭을 열어요.", INK, 28, rise(2)))
o.append(note(1330, 300, 494, "카드 한 장에 두 줄씩 찍혀요. 개발 중에만 React가 한 번 더 그려 보며 실수를 찾기 때문이에요. 브라우저에 React DevTools 확장을 깔았다면 두 번째 줄이 흐리게 보여요.", SUB, 26, rise(3)))
o.append(note(1330, 520, 494, "확인했으면 console.log 줄은 지워요.", SUB, 26, rise(4)))
W("log", o, "props에 무엇이 들어 있는지 직접 봐요. MenuCard 함수 안에 console.log(props); 한 줄을 넣고 저장해요. 브라우저에서 F12를 누르고 Console 탭을 열면 name과 price가 든 객체가 찍혀요. 카드마다 한 번씩, 모두 세 번 불렸어요. 그런데 줄이 여섯 개예요. main.tsx를 보면 App을 StrictMode로 감싸 두었어요. 개발 중에는 React가 컴포넌트를 한 번 더 불러 보며 실수를 찾기 때문에 두 번씩 찍혀요. 브라우저에 React DevTools라는 확장을 깔았다면 두 번째 줄이 흐리게 보이고, 안 깔았다면 똑같이 보여요. npm run build로 만든 결과에서는 한 번만 불려요. 확인했으면 console.log 줄은 지워요." + CONS + " DevTools는 객체 안의 글자를 작은따옴표로 보여 줘요." + PRET)

o = [sec("type")] + head(P2, "props의 모양은 type으로 적어요")
et = ed("props", MC, a=0, b=8, top=196, w=1180, fs=30)
o.append(et.html())
o.append(et.tint(1, 2, 4, VAL, 0.20))
o.append(tag(et.end(3) + 60, et.cy(3), "name은 글자", VAL, 1, 28))
o.append(tag(et.end(4) + 60, et.cy(4), "price는 숫자", VAL, 1, 28))
o.append(et.boxw(2, 7, "MenuCardProps", VAL))
o.append(tag(et.word(7, "MenuCardProps")[0], et.top + et.h + 34, "props가 이 모양이라고 알려 줘요", VAL, 2, 26, lead=False))
msg, code, *_ = tsc_msg("notype")
bad = Ed(96, et.top + et.h + 120, 900, [L("notype", MC)[2]], fname="MenuCard.tsx", fs=26, start=3, path="my-cafe › src › components › MenuCard.tsx", squig={0: "props"})
bad.attrs = rise(3)
o.append(sat_label(96, bad.top - 36, "타입을 빼면", RED, rise(3)))
o.append(bad.html())
o.append(hover(1036, bad.top, 788, msg, code, 3, 22))
o.append(why("type을 적어 두면 가격 자리에 글자를 넘기는 실수를 VS Code가 바로 짚어 줘요.", 4))
W("type", o, "MenuCard.tsx 위쪽의 type 줄이에요. 4강에서 type Menu = { name: string; price: number }처럼 객체 모양에 이름을 붙였어요. 같은 방법으로 MenuCardProps라는 이름을 붙이고, name은 string, price는 number라고 적어요. 함수 괄호 안의 props 뒤에 : MenuCardProps를 붙이면 props가 이 모양이라고 TypeScript에 알려 줘요. 타입을 빼고 props만 적으면 VS Code가 props에 빨간 밑줄을 긋고 implicitly has an 'any' type, 곧 타입을 몰라서 아무 값이나 받는다고 알려 줘요. 4강에서 본 메시지와 같아요. 이름은 컴포넌트 이름 뒤에 Props를 붙여 짓는 경우가 많아요." + TSC + PRET)

o = [sec("destr")] + head(P2, "{ name, price }로 꺼내 받으면 props.를 안 적어도 돼요")
la = S("props", MC, 7, 12)
lb = S("destr", MC, 7, 12)
dA = Ed(96, 236, 1180, la, fname="MenuCard.tsx", fs=24, start=8, path="props로 받기")
dB = Ed(96, 236 + dA.h + 80, 1180, lb, fname="MenuCard.tsx", fs=24, start=8, path="꺼내 받기")
dB.attrs = rise(1)
o.append(sat_label(96, 196, "지금까지", GRAY))
o.append(sat_label(96, dB.top - 40, "구조 분해로 꺼내 받기 (수업에서 쓰는 모양)", VAL, rise(1)))
o.append(dA.html())
o.append(dB.html())
o.append(dA.boxw(1, 0, "props", GRAY))
o.append(dB.boxw(1, 0, "{ name, price }", VAL))
o.append(dA.under(2, 3, "props.name", GRAY, 5))
o.append(dA.under(2, 4, "props.price", GRAY, 5))
o.append(dB.under(2, 3, "{name}", VAL, 5))
o.append(dB.under(2, 4, "{price}", VAL, 5))
o.append(codebox(1330, 280, 494, "const { name, price } = menu;", GRAY, 3, 26, label="자바스크립트 6강에서 배운 구조 분해와 같은 모양", lc=GRAY))
o.append(note(1330, 420, 494, "화면은 똑같아요. 받는 값이 많아질수록 꺼내 받는 쪽이 읽기 편해요.", SUB, 28, rise(3)))
o.append(why("꺼내 받으면 함수 첫 줄만 보고도 이 컴포넌트가 무엇을 받는지 알 수 있어요.", 4))
W("destr", o, "props를 받는 모양이 하나 더 있어요. 괄호 안에 props 대신 중괄호와 이름 { name, price }를 적어요. 자바스크립트 6강에서 const { name, price } = menu;처럼 객체에서 값을 꺼내 변수에 담았어요. 같은 일을 매개변수 자리에서 해요. 그러면 함수 안에서 props.name 대신 name, props.price 대신 price로 바로 써요. 화면은 똑같아요. React 코드에서는 이 모양을 훨씬 많이 써요. 함수 첫 줄만 봐도 이 컴포넌트가 name과 price를 받는다는 걸 알 수 있어서예요. 이 덱도 여기서부터 꺼내 받는 모양으로 써요." + PRET + SHORT)

# =====================================================================================================================
# Part 3: default, children, read-only
# =====================================================================================================================
P3 = "3. 기본값, children, 읽기 전용"
o = [sec("default")] + head(P3, "안 넘겨도 되는 값에는 기본값을 정해 둬요")
ef = eds("default", MC, a=2, b=15, top=196, w=1180, fs=20)
o.append(ef.html())
i_s = ef.find("size?")
o.append(ef.boxw(1, i_s, "size?", TEAL))
o.append(tag(ef.end(i_s) + 40, ef.cy(i_s), "? 는 안 넘겨도 된다는 뜻", TEAL, 1, 26))
i_fn = ef.find("function MenuCard")
o.append(ef.boxw(2, i_fn, 'size = "M"', TEAL))
o.append(tag(ef.end(i_fn) + 30, ef.cy(i_fn), "안 넘기면 M", TEAL, 2, 26))
eL = ed("default", ML, a=5, b=8, top=ef.top + ef.h + 56, w=1180, fs=21)
eL.attrs = rise(3)
o.append(sat_label(96, eL.top - 36, "MenuList.tsx", PAR, rise(3)))
o.append(eL.html())
o.append(eL.boxw(3, 1, 'size="L"', TEAL))
bd = Browser(1384, 196, 440, "default")
o.append(bd.html())
for x in dom("default")["p"]:
    if "사이즈" in x["text"]:
        r_ = x["rect"]
        o.append(box(3 if x["text"].startswith("L") else 2, *bd.rect([r_[0], r_[1], tw(x["text"], r_[3] * 0.75) + 6, r_[3]], 6), TEAL, 4, 8))
o.append(why('size = "M"처럼 적어 두면 대부분 같은 값일 때 매번 넘기지 않아도 돼요.', 4))
W("default", o, "사이즈를 카드에 보여 주고 싶어요. 대부분 M이고 라떼만 L이에요. 카드 세 장 모두에 size를 넘기는 대신 기본값을 정해요. type에는 size 뒤에 물음표를 붙여요. 4강에서 배운 없어도 되는 키예요. 그리고 꺼내 받는 자리에 size = \"M\"이라고 적어요. 자바스크립트 4강에서 매개변수에 qty = 1처럼 기본값을 정한 것과 같은 모양이에요. 이제 부모가 size를 넘기지 않으면 M, 라떼처럼 size=\"L\"을 넘기면 L이 들어가요. 오른쪽 화면에서 아메리카노와 모카는 M, 라떼는 L이에요." + SHOT + PRET + SHORT)

o = [sec("children")] + head(P3, "태그 사이에 넣은 내용은 children으로 받아요")
eC = ed("children", ML, a=4, b=11, top=236, w=1150, fs=22)
o.append(sat_label(96, 196, "MenuList.tsx (부모)", PAR))
o.append(eC.html())
o.append(eC.tint(1, 2, 3, KID, 0.26))
o.append(tag(eC.end(3) + 30, eC.cy(3), "태그 사이", KID, 1, 26))
o.append(eC.boxw(2, 1, 'title="커피"', VAL))
eS = ed("children", MS, a=7, b=16, top=eC.top + eC.h + 60, w=1150, fs=18)
eS.attrs = rise(2)
o.append(sat_label(96, eS.top - 36, "MenuSection.tsx (자식)", SEC_, rise(2)))
o.append(eS.html())
i_c = eS.find("{children}")
o.append(eS.boxw(3, i_c, "{children}", KID))
o.append(tag(eS.end(i_c) + 40, eS.cy(i_c), "카드 세 장이 이 자리에 들어가요", KID, 3, 24))
eT = ed("children", MS, a=0, b=6, left=1290, top=236, w=534, fs=19, path="components")
eT.attrs = rise(2)
o.append(eT.html())
o.append(eT.under(2, 4, "children: ReactNode", KID, 4))
o.append(sat_label(1290, 196, "MenuSection.tsx 위쪽", SEC_, rise(2)))
hdr = [x for x in h2s("children") if x["text"] == "커피"][0]
bc = Browser(1290, eT.top + eT.h + 40, 534, "children", y0=hdr["rect"][1] - 16, h_css=300)
bc.attrs = rise(3)
o.append(bc.html())
o.append(why("children으로 받으면 제목 칸 하나로 커피, 디저트처럼 안에 든 것이 다른 구역을 만들어요.", 4))
W("children", o, "메뉴 위에 커피라는 구역 제목을 달고 싶어요. 제목과 안에 든 카드를 묶는 MenuSection 컴포넌트를 만들어요. MenuList는 <MenuSection title=\"커피\">로 열고, 카드 세 장을 넣은 뒤 </MenuSection>으로 닫아요. title은 지금까지처럼 속성으로 넘긴 props예요. 여는 태그와 닫는 태그 사이에 넣은 카드 세 장은 children이라는 이름의 props로 자식에게 넘어가요. MenuSection은 { title, children }으로 꺼내 받고, 그리고 싶은 자리에 {children}을 적어요. children의 타입은 React가 그릴 수 있는 것이라는 뜻의 ReactNode예요. 라떼 줄은 짧게 보이려고 size를 뺐어요. 앞에서 넣은 size=\"L\"은 그대로 둬요. 맨 위에 import type { ReactNode } from \"react\";로 가져와요. type만 가져올 때는 import 뒤에 type을 붙여요." + SHOT + PRET)

o = [sec("readonly")] + head(P3, "받은 props를 고치면 화면이 하얗게 비어요")
eR = eds("readonly", MC, a=7, b=13, top=196, w=1100, fs=26)
o.append(eR.html())
o.append(eR.tint(1, 1, 1, RED, 0.26))
o.append(tag(eR.left, eR.top + eR.h + 40, "할인하려고 받은 가격에서 500을 뺐어요", RED, 1, 28, lead=False))
bR = Browser(1240, 196, 584, "readonly", h_css=180, tid="ro-br")
o.append(bR.html())
o.append(shake(2, "ro-br"))
errs = [("error", con_text(c), "MenuCard.tsx:9") for c in ST["readonly"]["console"] if c["type"] == "pageerror"]
o.append(console(1240, 196 + bR.h + 30, 584, errs, 21, rise(2)))
o.append(note(96, eR.top + eR.h + 110, 1100, "read only: 읽기만 할 수 있어요. 개발 중에는 React가 props를 얼려 두어서 고치려 하면 이 오류로 멈춰요.", INK, 28, rise(3)))
o.append(note(96, eR.top + eR.h + 220, 1100, "props는 부모의 값이에요. 자식은 받은 값을 읽기만 해요.", RED, 30, rise(3)))
o.append(note(96, eR.top + eR.h + 300, 1100, "{ price }로 꺼내 받아 price = price - 500;이라고 적으면 오류는 안 나요. 그래도 원래 가격이 사라지니 새 변수에 계산해요.", INK, 28, rise(4)))
W("readonly", o, "할인한 가격을 보여 주려고 MenuCard 안에서 props.price = props.price - 500;이라고 적었어요. 저장하면 화면이 하얗게 비어요. F12 Console을 열면 Cannot assign to read only property 'price', 곧 읽기 전용인 price에 값을 넣을 수 없다는 오류가 보여요. props는 부모가 넘긴 값이라서 자식은 읽기만 해요. 개발 중에는 React가 props 객체를 얼려 두어서, 고치려고 하면 이렇게 바로 알려 줘요. VS Code는 이 줄에 밑줄을 긋지 않아요. 브라우저에서 처음 알게 돼요. 11쪽처럼 중괄호로 꺼내 받은 price는 오류 없이 바뀌어요. 꺼낸 price는 이 함수 안의 변수라서 부모의 값은 그대로예요. 그래도 원래 가격이 필요할 때 찾을 수 없으니, 다음 장처럼 새 변수에 계산해요." + SHOT + CONS + PRET + SHORT)

o = [sec("oneway")] + head(P3, "바꾼 값이 필요하면 새 변수를 만들어 계산해요")
eO = eds("readonly_fix", MC, a=7, b=13, top=196, w=1100, fs=26)
o.append(eO.html())
o.append(eO.tint(1, 1, 1, GR, 0.24))
o.append(tag(eO.end(1) + 40, eO.cy(1), "props는 그대로, 새 변수에", GR, 1, 26))
o.append(eO.under(1, 5, "{salePrice}", GR, 5))
# one-way picture
FY = eO.top + eO.h + 70
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{FY}px;width:300px;height:96px;box-sizing:border-box;border-radius:14px;border:4px solid {PAR};background:#FFFFFF;font-family:{MONO};font-size:28px;font-weight:700;color:{PAR};line-height:88px;text-align:center">MenuList</div>')
o.append(arrow(410, FY + 48, 640, FY + 48, VAL, 2, 5, 18))
o.append(p(f"position:absolute;left:420px;top:{FY - 6}px;font-family:{MONO};font-size:22px;color:{VAL};white-space:nowrap", "price={4500}", rise(2)))
o.append(f'<div{rise(2)} style="position:absolute;left:660px;top:{FY}px;width:300px;height:96px;box-sizing:border-box;border-radius:14px;border:4px solid {CHI};background:#FFFFFF;font-family:{MONO};font-size:28px;font-weight:700;color:{CHI};line-height:88px;text-align:center">MenuCard</div>')
o.append(p(f"position:absolute;left:1000px;top:{FY + 8}px;width:290px;font-size:24px;line-height:1.45;color:{SUB}", "값은 부모에서 자식으로 한 방향으로만 흘러요", rise(2)))
CWB = 494
b_old = Browser(0, 0, CWB, "props")
b_new = Browser(0, 0, CWB, "readonly_fix", h_css=b_old.h_css)
o.append(compare("cmp-sale", 1330, 196, CWB, b_old.h, b_old.html(), b_new.html(), 12))
o.append(sat_label(1330, 196 + b_old.h + 14, "← 할인 전 | 할인 뒤 →  (막대를 끌어 봐요)", GRAY, rise(3)))
W("oneway", o, "고친 모양이에요. props는 건드리지 않고 const salePrice = price - 500;으로 새 변수를 만들어 계산해요. 화면에는 {salePrice}를 넣어요. 오른쪽 막대를 끌어 할인 전과 비교해 봐요. 모든 카드가 500원씩 내려갔어요. 값은 부모에서 자식으로 한 방향으로만 흘러요. 자식이 부모의 값을 바꾸지 않으니, 가격이 이상하면 넘긴 곳만 찾아보면 돼요. 할인 금액을 메뉴마다 다르게 하는 방법은 5파트에서 봐요. 버튼을 눌러 화면의 값이 바뀌게 하는 방법은 9강의 useState에서 배워요." + SHOT + PRET + SHORT)

o = [sec("vs")] + head(P3, "앞에서 배운 것과 나란히 놓고 봐요")
VS = [("HTML과 CSS 1강의 HTML 속성", '<img src="me.png" width="200" />', '<MenuCard name="라떼" price={5000} />', "이름=값으로 적어요. 숫자는 중괄호"),
      ("자바스크립트 4강의 매개변수와 기본값", "function total(price, qty = 1) { … }", 'function MenuCard({ name, size = "M" }) { … }', "부를 때 넘긴 값을 받아요"),
      ("자바스크립트 6강의 구조 분해", "const { name, price } = menu;", "({ name, price }: MenuCardProps)", "객체에서 꺼내 이름에 담아요"),
      ("4강의 객체 type", "type Menu = { name: string; price: number };", "type MenuCardProps = { name: string; price: number };", "받을 값의 모양을 적어요")]
rows_ = [f'<div style="height:66px;display:flex;flex-direction:row;align-items:center">' + p(f"width:300px;font-size:24px;font-weight:700;color:{GRAY}", "앞 챕터") + p(f"width:640px;font-size:24px;font-weight:700;color:{GRAY}", "그때 쓴 코드") + p(f"width:800px;font-size:24px;font-weight:700;color:{RC}", "오늘 코드") + '</div>']
for k, (a_, b_, c_, d_) in enumerate(VS):
    rows_.append(f'<div style="height:150px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:300px;flex:none;font-size:28px;font-weight:700;color:{INK}", e(a_))
                 + p(f"width:640px;flex:none;box-sizing:border-box;padding-right:30px;font-family:{MONO};font-size:22px;line-height:1.5;color:{INK};word-break:break-all", light(b_))
                 + '<div style="flex:1">' + p(f"font-family:{MONO};font-size:22px;line-height:1.5;color:{INK};word-break:break-all", light(c_)) + p(f"margin-top:8px;font-size:24px;color:{SUB}", e(d_)) + '</div></div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("vs", o, "오늘 쓴 코드는 모두 앞에서 배운 것을 이어 붙인 모양이에요. 넘기는 쪽은 HTML과 CSS 1강의 HTML 속성처럼 이름=값으로 적고, 숫자는 중괄호로 감싸요. 받는 쪽은 자바스크립트 4강의 함수 매개변수예요. 기본값을 정하는 방법도 같아요. 꺼내 받는 중괄호는 자바스크립트 6강의 구조 분해이고, props의 모양은 4강에서 객체에 type으로 이름을 붙인 것과 같아요. 새로 배운 것은 이것들이 JSX의 태그와 컴포넌트 함수 사이에서 이어진다는 것 하나예요.")
