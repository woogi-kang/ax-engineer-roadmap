# Slides of the props deck (86), part 4 to the end, then the toc and deck.json.

P4 = "4. 오류와 함정"


def fixline(x, y, w, code, order, fs=24, label="고친 줄"):
    return codebox(x, y + 38, w, code, GR, order, fs, label=label)


o = [sec("estring")] + head(P4, "숫자 자리에 글자를 넘기면 화면은 멀쩡해 보여요")
msg, code, *_ = tsc_msg("e_string")
e1 = ed("e_string", ML, a=5, b=8, top=196, w=1100, fs=25, squig={0: 'price="4500"'})
o.append(e1.html())
o.append(hover(96 + 300, e1.top + e1.h - 8, 800, msg, code, 1, 21))
b1 = Browser(1330, 196, 494, "e_string", h_css=250)
o.append(b1.html())
o.append(tag(1330, 196 + b1.h + 34, "4500원, 겉보기엔 문제없어요", GRAY, 1, 26, lead=False))
Y2 = 600
e2 = eds("e_string_add", MC, a=11, b=12, top=Y2, w=1100, fs=25)
e2.attrs = rise(2)
o.append(sat_label(96, Y2 - 36, "MenuCard에서 가격에 500을 더했더니", INK, rise(2)))
o.append(e2.html())
o.append(e2.under(2, 0, "{price + 500}", RED, 5))
b2 = Browser(1330, Y2, 494, "e_string_add", h_css=250)
b2.attrs = rise(2)
o.append(b2.html())
for x in dom("e_string_add")["p"]:
    if x["text"] == "4500500원":
        o.append(box(3, *b2.rect([x["rect"][0], x["rect"][1], 100, x["rect"][3]], 6), RED, 4, 8))
o.append(tag(1330, Y2 + b2.h + 34, "4500 + 500이 4500500이 됐어요", RED, 3, 26, lead=False))
o.append(fixline(96, Y2 + e2.h + 40, 1100, '<MenuCard name="아메리카노" price={4500} />', 4))
W("estring", o, "아메리카노의 가격을 price=\"4500\"처럼 큰따옴표로 넘겼어요. 화면에는 4500원이 그대로 나와서 문제가 없어 보여요. 하지만 큰따옴표로 감싸면 숫자가 아니라 글자 4500이 넘어가요. VS Code는 Type 'string' is not assignable to type 'number', 곧 숫자 자리에 글자를 넣을 수 없다고 빨간 밑줄을 그어요. 그대로 두고 MenuCard에서 가격에 500을 더하면 아메리카노만 4500500원이 돼요. 자바스크립트 2강에서 글자와 숫자를 더하면 이어 붙인다고 배웠어요. 숫자는 중괄호로 감싸 price={4500}이라고 넘겨요." + SHOT + TSC + PRET + SHORT, ("p4", "오류와 함정"))

o = [sec("ebare")] + head(P4, "숫자를 따옴표도 중괄호도 없이 적으면 Vite가 빨간 화면을 띄워요")
eb = ed("e_bare", ML, a=5, b=8, top=196, w=1000, fs=26, squig={0: "4500"})
o.append(eb.html())
o.append(eb.boxw(1, 0, "price=4500", RED))
vh, vimg = vite_overlay(1150, 196, 674, "e_bare", rise(2))
o.append(vimg)
o.append(sat_label(1150, 196 + vh + 14, "브라우저 화면 (localhost:5173)", GRAY, rise(2)))
o.append(tag(96, eb.top + eb.h + 50, "JSX 속성 값은 \"글자\" 아니면 {값}만 돼요", RED, 3, 28, lead=False))
o.append(fixline(96, eb.top + eb.h + 110, 1000, '<MenuCard name="아메리카노" price={4500} />', 4))
W("ebare", o, "이번에는 price=4500처럼 따옴표도 중괄호도 없이 적었어요. HTML에서는 width=200처럼 따옴표를 빼도 되지만 JSX에서는 안 돼요. 저장하면 Prettier가 정리하지 못하고, 브라우저에는 Vite가 빨간 화면을 띄워요. PARSE_ERROR Unexpected token은 코드를 읽다가 생각지 못한 글자를 만났다는 뜻이에요. 화살표가 4500을 가리켜요. 속성 값은 큰따옴표로 감싼 글자이거나 중괄호로 감싼 JS 값, 둘 중 하나예요. 숫자는 중괄호로 감싸요." + VITE + TSC)

o = [sec("emissing")] + head(P4, "값을 빠뜨리면 그 자리가 빈 채로 그려져요")
msg, code, *_ = tsc_msg("e_missing")
em = ed("e_missing", ML, a=5, b=8, top=196, w=1100, fs=26, squig={1: "MenuCard"})
o.append(em.html())
o.append(hover(96 + 120, em.top + em.h - 8, 980, msg, code, 1, 21))
bm = Browser(1330, 196, 494, "e_missing")
o.append(bm.html())
for x in dom("e_missing")["p"]:
    if x["text"] == "원":
        o.append(box(2, *bm.rect([x["rect"][0], x["rect"][1], 40, x["rect"][3]], 6), RED, 4, 8))
o.append(tag(1330, 196 + bm.h + 34, "라떼 카드에 가격 없이 원만", RED, 2, 26, lead=False))
o.append(fixline(96, 700, 1100, '<MenuCard name="라떼" price={5000} />', 3))
W("emissing", o, "라떼 줄에서 price를 빠뜨렸어요. 오류 화면은 안 나와요. 대신 라떼 카드에 가격 없이 원만 나와요. 넘기지 않은 props는 undefined이고, React는 undefined를 화면에 아무것도 안 그려요. VS Code는 이런 실수를 미리 잡아 줘요. <MenuCard에 빨간 밑줄이 생기고 Property 'price' is missing, 곧 price가 빠졌다고 알려 줘요. 4강에서 본 is missing 메시지와 같아요. type에 물음표 없이 적은 값은 꼭 넘겨야 해요." + SHOT + TSC)

o = [sec("etypo")] + head(P4, "props 이름을 틀리면 그 값은 아무 데도 안 들어가요")
msg, code, *_ = tsc_msg("e_typo")
eT2 = ed("e_typo", ML, a=5, b=8, top=196, w=1100, fs=26, squig={2: "nmae"})
o.append(eT2.html())
o.append(eT2.boxw(1, 2, "nmae", RED))
o.append(hover(96 + 200, eT2.top + eT2.h - 8, 900, msg, code, 2, 20))
bt = Browser(1330, 196, 494, "e_typo")
o.append(bt.html())
mo = dom("e_typo")["card"][2]["rect"]
o.append(box(3, *bt.rect(mo, 4), RED, 4, 12))
o.append(tag(1330, 196 + bt.h + 34, "모카 카드에 이름이 없어요", RED, 3, 26, lead=False))
o.append(fixline(96, 740, 1100, '<MenuCard name="모카" price={5500} />', 4))
W("etypo", o, "모카 줄에서 name을 nmae로 잘못 적었어요. 오류 화면은 없고 모카 카드에 이름만 비어요. MenuCard는 name이라는 이름으로 꺼내는데 nmae라는 값만 왔으니 name은 undefined예요. VS Code는 nmae에 밑줄을 긋고 Property 'nmae' does not exist, 곧 MenuCardProps에 nmae라는 칸이 없다고 알려 줘요. 넘기는 이름과 받는 이름은 글자 하나까지 같아야 해요." + SHOT + TSC)

o = [sec("enobrace")] + head(P4, "받는 쪽에 중괄호를 빼면 화면이 통째로 사라져요")
eN = eds("e_nobrace", MC, a=2, b=8, top=196, w=1000, fs=24, squig={0: "name: string, price: number"})
o.append(eN.html())
o.append(eN.tint(1, 0, 1, RED, 0.22))
o.append(tag(96, eN.top + eN.h + 40, "매개변수 두 개로 받았어요", RED, 1, 28, lead=False))
bN = Browser(1150, 196, 674, "e_nobrace", h_css=160, tid="nb-br")
o.append(bN.html())
errs = [("error", con_text(c), "") for c in ST["e_nobrace"]["console"] if c["type"] == "pageerror"]
o.append(console(1150, 196 + bN.h + 30, 674, errs, 20, rise(2)))
msg, code, *_ = tsc_msg("e_nobrace")
o.append(note(96, eN.top + eN.h + 100, 1000, "MenuList.tsx의 &lt;MenuCard에 빨간 밑줄:", SUB, 24, rise(3)))
o.append(hover(96, eN.top + eN.h + 146, 1000, msg, code, 3, 20))
o.append(fixline(1150, 196 + bN.h + 330, 674, "function MenuCard({ name, price }: MenuCardProps)", 4, fs=20))
W("enobrace", o, "자바스크립트 4강의 함수처럼 MenuCard(name: string, price: number)로 매개변수 두 개를 적었어요. 화면이 통째로 하얘져요. React는 부모가 넘긴 값을 모두 객체 하나에 담아 첫 번째 매개변수로만 넘겨요. 그래서 name에 { name, price } 객체가 통째로 들어가고, 객체를 화면에 그리려다 Objects are not valid as a React child 오류로 멈춰요. VS Code도 MenuList의 <MenuCard에 밑줄을 긋고, 객체를 string 자리에 넣을 수 없다고 알려 줘요. 받을 때는 props 하나로 받거나 중괄호로 꺼내 받아요." + SHOT + CONS + TSC + PRET + SHORT)

o = [sec("enochildren")] + head(P4, "{children}을 빠뜨리면 제목만 남고 카드가 사라져요")
msg, code, *_ = tsc_msg("nochildren")
eK = ed("nochildren", MS, a=7, b=15, top=196, w=1100, fs=24, squig={0: "children"})
eK.lines = [l.replace("mt-10 text-center text-2xl font-bold text-amber-900", "…") for l in eK.lines]
o.append(eK.html())
o.append(eK.boxw(1, 0, "children", RED))
hx = eK.end(3) + 24
o.append(hover(hx, eK.top + 130, 1196 - hx, msg, code, 2, 19))
bK = Browser(1330, 196, 494, "nochildren")
o.append(bK.html())
o.append(tag(1330, 196 + bK.h + 34, "커피 제목 아래 카드가 없어요", RED, 1, 26, lead=False))
o.append(fixline(96, eK.top + eK.h + 30, 1100, '      </h2>\n      {children}\n    </section>', 3))
W("enochildren", o, "MenuSection에서 children을 받기만 하고 {children}을 적지 않았어요. 화면에는 커피 제목만 남고 카드 세 장이 사라져요. 부모가 태그 사이에 카드를 넣어도, 자식이 그 자리를 정해 주지 않으면 그려지지 않아요. VS Code는 children에 흐린 밑줄을 긋고 'children' is declared but its value is never read, 곧 받아 놓고 한 번도 안 썼다고 알려 줘요. 개발 서버에서는 화면이 뜨지만, npm run build는 이 메시지로 멈춰요. 제목 아래에 {children}을 적어요." + SHOT + TSC + PRET + " 제목 h2의 긴 className은 …로 줄여 보여 줘요.")

# =====================================================================================================================
# Part 5: real situations
# =====================================================================================================================
P5 = "5. 실제 상황"
o = [sec("xdessert")] + head(P5, "디저트 구역은 MenuSection과 MenuCard를 다시 써요")
ex = ed("x_dessert", ML, a=3, b=17, top=196, w=1180, fs=23)
o.append(ex.html())
i_d = ex.find('title="디저트"')
o.append(ex.tint(1, i_d, 4, SEC_, 0.20))
o.append(tag(ex.end(i_d) + 40, ex.cy(i_d), "새로 만든 파일은 없어요", SEC_, 1, 26))
i_o = ex.find("<>")
o.append(ex.boxw(2, i_o, "<>", GRAY))
o.append(ex.boxw(2, ex.find("</>"), "</>", GRAY))
o.append(tag(ex.end(i_o) + 30, ex.cy(i_o), "구역 두 개를 빈 태그로 묶어요(6강)", GRAY, 2, 24))
hdr = [x for x in h2s("x_dessert") if x["text"] == "커피"][0]
c4 = dom("x_dessert")["card"][4]["rect"]
bx = Browser(1464, 196, 360, "x_dessert", y0=hdr["rect"][1] - 16, h_css=c4[1] + c4[3] + 24 - (hdr["rect"][1] - 16))
o.append(bx.html())
dh = [x for x in h2s("x_dessert") if x["text"] == "디저트"][0]
o.append(box(1, *bx.rect([40, dh["rect"][1], 480, dom("x_dessert")["card"][4]["rect"][1] + dom("x_dessert")["card"][4]["rect"][3] - dh["rect"][1]], 6), SEC_, 4, 12))
W("xdessert", o, "디저트 구역을 더해 달라는 요청이 왔어요. 치즈케이크 6000원, 쿠키 3000원이에요. 새 파일은 만들지 않아요. MenuSection에 title=\"디저트\"를 넘기고, 안에 MenuCard 두 장을 넣으면 끝이에요. return은 바깥 태그가 하나여야 해서 두 구역을 6강에서 배운 빈 태그 <> </>로 묶었어요. 오른쪽 화면에 커피와 디저트 두 구역이 같은 모양으로 나와요. 컴포넌트에 props를 넘길 수 있으니, 이미 만든 조각만으로 새 구역을 만들었어요." + SHOT + PRET)

o = [sec("xsale")] + head(P5, "커피만 500원 할인해요. 디저트는 넘기지 않으면 0원 할인")
eX = eds("x_sale", MC, a=2, b=14, top=196, w=1180, fs=22)
o.append(eX.html())
o.append(eX.boxw(1, eX.find("discount?"), "discount?: number", TEAL))
o.append(eX.boxw(1, eX.find("function MenuCard"), "discount = 0", TEAL))
o.append(eX.tint(2, eX.find("salePrice ="), 1, GR, 0.24))
eY = ed("x_sale", ML, a=7, b=10, top=eX.top + eX.h + 60, w=1180, fs=23)
eY.attrs = rise(3)
o.append(sat_label(96, eY.top - 36, "MenuList.tsx (커피 구역)", PAR, rise(3)))
o.append(eY.html())
for k in range(3):
    o.append(eY.under(3, k, "discount={500}", TEAL, 4))
hdr = [x for x in h2s("x_sale") if x["text"] == "커피"][0]
c4 = dom("x_sale")["card"][4]["rect"]
bS = Browser(1464, 196, 360, "x_sale", y0=hdr["rect"][1] - 16, h_css=c4[1] + c4[3] + 24 - (hdr["rect"][1] - 16))
o.append(bS.html())
for x in dom("x_sale")["p"]:
    if x["text"] in ("4000원", "4500원", "5000원"):
        o.append(box(4, *bS.rect([x["rect"][0], x["rect"][1], tw(x["text"], x["rect"][3] * 0.75) + 6, x["rect"][3]], 6), TEAL, 4, 8))
W("xsale", o, "이번 주 커피만 500원 할인해요. MenuCard에 discount라는 props를 더해요. 안 넘겨도 되게 물음표를 붙이고, 기본값은 0으로 정해요. 가격은 3파트에서처럼 새 변수 salePrice에 계산해요. MenuList의 커피 카드 세 장에만 discount={500}을 넘겨요. 디저트 카드에는 아무것도 안 넘겼으니 기본값 0이 들어가서 가격이 그대로예요. 오른쪽 화면에서 커피는 4000원, 4500원, 5000원으로 내려가고 디저트는 6000원, 3000원 그대로예요." + SHOT + PRET + SHORT)

o = [sec("xbutton")] + head(P5, "디저트는 담기 대신 예약 버튼. props를 한 번 더 넘겨요")
eB1 = ed("x_button", ML, a=12, b=14, top=236, w=1180, fs=22)
o.append(sat_label(96, 196, "MenuList.tsx", PAR))
o.append(eB1.html())
o.append(eB1.boxw(1, 0, 'buttonText="예약"', VAL))
_mc = S("x_button", MC)
eB2 = Ed(96, eB1.top + eB1.h + 70, 1180, [_mc[8], "  …", _mc[13]], fname="MenuCard.tsx", fs=24, start=9, path="my-cafe › src › components › MenuCard.tsx")
eB2.attrs = rise(2)
eB2b = eB2
o.append(sat_label(96, eB2.top - 36, "MenuCard.tsx", CHI, rise(2)))
o.append(eB2.html())
o.append(eB2.boxw(2, 0, 'buttonText = "담기"', VAL))
o.append(eB2.boxw(2, 2, "text={buttonText}", BTN))
eB3 = ed("x_button", OB, a=4, b=9, top=eB2.top + eB2.h + 70, w=1180, fs=24)
eB3.attrs = rise(3)
o.append(sat_label(96, eB3.top - 36, "OrderButton.tsx", BTN, rise(3)))
o.append(eB3.html())
o.append(eB3.boxw(3, 0, "{ text }", BTN))
o.append(eB3.boxw(3, eB3.find("{text}"), "{text}", BTN))
o.append(link(2, eB1.word(0, 'buttonText="예약"')[0] + 100, eB1.top + eB1.h, eB2.word(0, "buttonText")[0] + 60, eB2.top + 54, VAL))
o.append(link(3, eB2.word(2, "text={buttonText}")[0] + 60, eB2.top + eB2.h, eB3.word(0, "{ text }")[0] + 40, eB3.top + 54, BTN))
cards = dom("x_button")["card"]
bB = Browser(1404, 196, 420, "x_button", y0=cards[3]["rect"][1] - 60, h_css=cards[4]["rect"][1] + cards[4]["rect"][3] - cards[3]["rect"][1] + 90)
o.append(bB.html())
for b in dom("x_button")["button"][3:]:
    o.append(box(4, *bB.rect(b["rect"], 5), BTN, 4, 14))
o.append(note(1404, 196 + bB.h + 40, 420, "할인을 넣기 전 코드(23쪽)에서 이어서 만들어요.", INK, 26, rise(2)))
o.append(note(1404, 196 + bB.h + 140, 420, "type에도 한 줄씩 더해요.", INK, 26, rise(3)))
o.append(p(f"position:absolute;left:1404px;top:{196 + bB.h + 190}px;width:420px;font-family:{MONO};font-size:22px;line-height:1.6;color:{INK};white-space:pre", light("buttonText?: string;\ntext: string;"), rise(3)))
o.append(note(1404, 196 + bB.h + 290, 420, "세 파일의 전체 코드는 README의 더 해 보기에 있어요.", SUB, 24, rise(3)))
W("xbutton", o, "디저트는 미리 예약을 받아서 버튼 글자를 예약으로 바꿔 달래요. 24쪽의 할인을 넣기 전 코드에서 이어서 만들어요. 6강에서 만든 OrderButton은 담기만 보여 줘요. OrderButton에 text라는 props를 더하고, MenuCard에는 buttonText라는 props를 더해 기본값을 담기로 정해요. type에도 두 이름을 한 줄씩 더해요. 빠뜨리면 VS Code가 빨간 밑줄로 알려 줘요. MenuCard는 받은 buttonText를 OrderButton의 text로 다시 넘겨요. MenuList의 디저트 카드에만 buttonText=\"예약\"을 넘기면, 값이 MenuList에서 MenuCard를 거쳐 OrderButton까지 내려가요. 커피 카드는 넘기지 않았으니 담기 그대로예요. props는 이렇게 여러 층을 거쳐 내려갈 수 있어요." + SHOT + PRET + SHORT)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면")
TR = [("Type 'string' is not assignable to type 'number'", "숫자 자리에 글자를 넘겼어요", "price={4500}처럼 중괄호로"),
      ("[PARSE_ERROR] Unexpected token", "속성 값에 따옴표도 중괄호도 없어요", '"글자" 아니면 {값}'),
      ("Property 'price' is missing", "꼭 넘길 값을 빠뜨렸어요", "빠진 props를 넘기거나 type에 ?"),
      ("Property 'nmae' does not exist", "props 이름 오타예요", "type에 적은 이름과 똑같이"),
      ("Objects are not valid as a React child", "매개변수를 여러 개로 받았어요", "({ name, price }: 타입)으로 받기"),
      ("Cannot assign to read only property", "받은 props를 고쳤어요", "새 변수에 계산해요"),
      ("'children' is declared but its value is never read", "{children}을 안 적었어요", "그릴 자리에 {children}")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:96px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:780px;box-sizing:border-box;padding-right:24px;font-family:{MONO};font-size:22px;font-weight:700;line-height:1.35;color:{RED}", e(a_))
                 + p(f"width:470px;box-sizing:border-box;padding-right:24px;font-size:26px;line-height:1.4;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;line-height:1.4;font-weight:700;color:{GR}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "막혔을 때 보는 표예요. 앞의 네 줄은 VS Code의 빨간 밑줄이나 Vite 빨간 화면에서 보여요. 화면이 하얗게 비면 F12 Console을 열어요. Objects are not valid는 매개변수를 여러 개로 받았을 때, read only는 받은 props를 고쳤을 때 나요. 마지막 줄은 children을 받아 놓고 안 그렸다는 뜻이에요. 개발 서버에서는 화면이 뜨지만 npm run build는 이 메시지로 멈춰요. 화면에서 카드가 사라졌다면 이 밑줄부터 찾아봐요.", ("wrap", "정리"))

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("컴포넌트마다 다른 값을 보여 주고 싶어요", "부모가 넘겨요", '<MenuCard name="라떼" price={5000} />', VAL),
       ("넘어온 값을 쓰고 싶어요", "꺼내 받아요", "function MenuCard({ name, price }: MenuCardProps)", CHI),
       ("받을 값의 모양을 정해요", "type", "type MenuCardProps = { name: string; price: number };", VAL),
       ("안 넘겨도 되는 값이 있어요", "? 와 기본값", 'size?: string   …   size = "M"', TEAL),
       ("태그 사이에 넣은 내용을 그리고 싶어요", "children", "{children}", KID),
       ("받은 값을 바꿔 보여 주고 싶어요", "새 변수", "const salePrice = price - 500;", GR)]
rows_ = []
for k, (when, what, code, c) in enumerate(RCP):
    rows_.append(f'<div style="height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:620px;font-size:28px;color:{INK}", e(when))
                 + p(f"width:260px;font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", light(code)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:196px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:790px;width:1728px;height:140px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음에 배울 것")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "8강 map: 카드 세 줄도 메뉴 데이터를 배열 하나로 빼고, map으로 MenuCard를 메뉴 수만큼 그려요.") + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 같은 컴포넌트에 다른 값을 보여 주려면 부모가 태그에 값을 넘기고, 자식은 꺼내 받아요. 받을 값의 모양은 type으로 적고, 안 넘겨도 되는 값은 물음표와 기본값으로 정해요. 태그 사이에 넣은 내용은 children으로 받아 그려요. 받은 props는 고치지 않고 새 변수에 계산해요. 아직 남은 불편이 있어요. 메뉴가 열 개면 <MenuCard ... /> 줄도 열 줄이에요. 다음 8강에서는 메뉴 정보를 배열 하나로 빼고 자바스크립트 5강에서 배운 map으로 카드를 그려요. 나중에 서버에서 메뉴를 받아 오는 방법(fetch)도 배우는데, 받아 온 값도 이렇게 props로 넘겨요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "props를 넘기고 받을 때 쓰는 줄")
CA = [("넘기기", '<MenuCard name="라떼" price={5000} />'), ("모양 적기", "type MenuCardProps = {\n  name: string;\n  price: number;\n};"),
      ("꺼내 받기", "function MenuCard({ name, price }: MenuCardProps)"), ("화면에 넣기", "<h2>{name}</h2>")]
CB = [("글자와 숫자", 'name="라떼"   price={5000}'), ("안 넘겨도 되는 값", 'size?: string'), ("기본값", 'size = "M"'),
      ("태그 사이 내용", "children: ReactNode"), ("타입 가져오기", 'import type { ReactNode } from "react";'), ("읽기 전용", "props는 고치지 않고 새 변수에")]


def sheet(x, title, color, rows):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 92 + 32 * b_.count("\n")
        code = not any("가" <= ch <= "힣" for ch in b_) or b_.startswith(("<", "name", "import"))
        body = light(b_) if code else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:220px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO if code else SANS};font-size:21px;line-height:32px;color:{INK};white-space:pre", body) + '</div>')
        y += hh
    return out


o += sheet(96, "넘기고 받기", RC, CA)
o += sheet(984, "알아 둘 것", CHI, CB)
W("cheatsheet", o, "props를 넘기고 받을 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 넘기기, 모양 적기, 꺼내 받기, 화면에 넣기 순서예요. 오른쪽은 글자와 숫자를 넘기는 법, 기본값, children, 읽기 전용이에요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", RC, "왜 props가 필요한가요", "why", "smallest"), ("PaperPlane", VAL, "넘기고 받기", "send", "destr"),
         ("Star", TEAL, "기본값, children, 읽기 전용", "default", "vs"), ("Warning", RED, "오류와 함정", "estring", "enochildren"),
         ("Tool", CHI, "실제 상황", "xdessert", "xbutton")]
SECTIONS["p2"] = {"description": "넘기고 받기", "start": "send"}
SECTIONS["p3"] = {"description": "기본값, children, 읽기 전용", "start": "default"}
SECTIONS["p5"] = {"description": "실제 상황", "start": "xdessert"}
want = ["cover", "toc", "why", "noprop", "big", "smallest", "send", "receive", "log", "type", "destr",
        "default", "children", "readonly", "oneway", "vs", "estring", "ebare", "emissing", "etypo", "enobrace", "enochildren",
        "xdessert", "xsale", "xbutton", "trouble", "recap", "cheatsheet"]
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
t.append(f'<p style="position:absolute;left:{96 + 884}px;top:{230 + 2 * 190 + 50}px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 카드를 컴포넌트로 만들었더니 세 장 모두 아메리카노가 되는 장면에서 시작해요. 2파트는 넘기는 쪽과 받는 쪽, Console로 props 들여다보기, type, 꺼내 받기예요. 3파트는 기본값, children, 고치면 안 되는 props와 앞 챕터 비교예요. 4파트는 자주 나는 오류, 5파트는 디저트 구역, 커피 할인, 예약 버튼이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-08T12:00:00Z"}, "lists": "js", "title": "props로 데이터 전달하기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
