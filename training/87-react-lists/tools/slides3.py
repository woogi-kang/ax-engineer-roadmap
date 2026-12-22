# Slides of the list deck (87), part 5 to the end, then the toc and deck.json. Run through gen.py.

P5 = "5. 오류와 함정"
DUPWARN = ("Encountered two children with the same key, `2`. Keys should be unique so that components maintain their identity "
           "across updates. Non-unique keys may cause children to be duplicated and/or omitted — the behavior is unsupported "
           "and could change in a future version.")

o = [sec("enoreturn")] + head(P5, "화살표 뒤를 중괄호로 열면 return을 적어야 해요")
en_ = ed("e_noreturn", "components/MenuList.tsx", top=196, w=1060, fs=24, a=4, b=17, squig={2: "menus.map"})
o.append(en_.html())
i_br = en_.find("(m) => {")
o.append(en_.boxw(1, i_br, "=> {", RED))
o.append(tag(en_.end(i_br) + 30, en_.cy(i_br), "중괄호 = 함수 몸통", RED, 1, 24))
msg, code, *_ = tsc_msg("e_noreturn")
o.append(hover(en_.left + 200, en_.top + en_.h - 6, 860, msg.split("\n")[0], code, 3, 20))
bn = Browser(1220, 196, 604, "e_noreturn", h_css=260)
o.append(bn.html())
o.append(tag(1220, 196 + bn.h + 40, "오류 화면 없이 카드만 사라져요", RED, 2, 28, lead=False))
o.append(fixline(1220, 196 + bn.h + 110, 604, "{menus.map((m) => (\n  <MenuCard … />\n))}", 4, label="괄호로 바꾸거나", fs=22))
o.append(fixline(1220, 196 + bn.h + 330, 604, "(m) => {\n  return <MenuCard … />;\n}", 4, label="return을 적어요", fs=22))
W("enoreturn", o, "map의 화살표 뒤를 소괄호 대신 중괄호로 열었어요. 저장하면 빨간 화면도 Console 오류도 없는데 카드만 모두 사라져요. 자바스크립트 4강에서 배웠듯이 화살표 뒤의 중괄호는 함수 몸통이라서 return을 적어야 값을 돌려줘요. return이 없으니 map은 undefined 네 개가 든 배열을 돌려주고, React는 undefined를 그리지 않아요. 자바스크립트 5강의 map 함정과 같아요. VS Code는 map 아래에 빨간 밑줄을 긋고 void 배열은 화면에 놓을 수 있는 값이 아니라고 알려 줘요. 화살표 뒤를 소괄호로 바꾸거나, 중괄호 안에 return을 적어요." + SHOT + TSC)

o = [sec("enobraces")] + head(P5, "JSX 안에서 map을 { } 없이 적으면 Vite가 빨간 화면을 띄워요")
eb_ = ed("e_nobraces", "components/MenuList.tsx", top=196, w=900, fs=24, a=4, b=13, clip=True, min_fs=21)
o.append(eb_.html())
i_m = eb_.find("menus.map")
o.append(eb_.boxw(1, i_m, "menus.map", RED))
o.append(tag(eb_.left + 40, eb_.top + eb_.h + 40, "<section> 안은 JSX 글자 자리라서 JS로 읽지 않아요", RED, 1, 26, lead=False))
vh, vimg = vite_overlay(1040, 196, 784, "e_nobraces", rise(2), frac=0.46, xfrac=0.74)
o.append(vimg)
o.append(sat_label(1040, 196 + vh + 14, "브라우저 화면 맨 위 (localhost:5173)", GRAY, rise(2)))
o.append(fixline(96, eb_.top + eb_.h + 110, 900, "{menus.map((m) => (\n  <MenuCard key={m.id} … />\n))}", 3, fs=24))
o.append(note(1040, 196 + vh + 70, 784, "저장할 때 Prettier도 같은 자리에서 SyntaxError를 내고 정리를 못 해요.", SUB, 24, rise(3)))
W("enobraces", o, "section 태그 안에 menus.map을 중괄호 없이 바로 적었어요. 태그 사이는 JSX의 글자 자리라서 React는 이것을 JS 코드가 아니라 화면에 보일 글자로 읽으려 해요. 그러다 화살표의 > 기호를 만나 문법 오류가 나요. Vite가 빨간 화면을 띄우고 7번째 줄 22번째 칸을 가리켜요. Did you mean은 글자로 > 를 쓰려던 거냐고 묻는 말이라서 엉뚱하게 들려요. 태그 사이에 JS를 쓸 때는 늘 중괄호로 감싸요." + VITE)

o = [sec("edupkey")] + head(P5, "key가 겹치면 Console에 경고가 떠요")
ed_ = ed("e_dupkey", "data/menu.ts", top=196, w=1180, fs=24)
o.append(ed_.html())
i2 = [k for k, l in enumerate(ed_.lines) if "id: 2," in l]
for k in i2:
    o.append(ed_.boxw(1, k, "id: 2", RED))
o.append(tag(ed_.end(i2[1]) + 30, ed_.cy(i2[1]), "모카도 2", RED, 1, 24))
o.append(console(96, ed_.top + ed_.h + 40, 1180, [("error", DUPWARN, "")], 20, rise(2)))
bd = Browser(1330, 196, 494, "e_dupkey", h_css=560)
o.append(bd.html())
o.append(tag(1330, 196 + bd.h + 36, "지금은 네 장이 다 나오지만", INK, 3, 26, lead=False))
o.append(tag(1330, 196 + bd.h + 80, "목록이 바뀌면 카드가 겹치거나 빠질 수 있어요", RED, 3, 24, lead=False))
W("edupkey", o, "menu.ts에서 모카의 id를 3 대신 2로 잘못 적었어요. 라떼와 모카의 key가 둘 다 2예요. 화면에는 네 장이 다 나와서 문제가 없어 보여요. 하지만 Console에는 같은 key를 가진 자식이 둘이라는 경고가 떠요. key가 겹치면 React가 둘을 같은 카드로 헷갈려서, 목록이 바뀔 때 카드가 겹쳐 보이거나 빠질 수 있다고 알려 줘요. 데이터의 번호를 겹치지 않게 고쳐요." + SHOT + CONS + PRET)

o = [sec("ekeyplace")] + head(P5, "key는 MenuCard 안이 아니라 map이 돌려주는 태그에 적어요")
el1 = ed("e_keyplace", "components/MenuList.tsx", top=196, w=900, fs=22, a=5, b=10)
o.append(el1.html())
o.append(el1.boxw(1, 2, "<MenuCard", RED))
el2 = ed("e_keyplace", "components/MenuCard.tsx", top=el1.top + el1.h + 30, w=900, fs=22, a=9, b=15, clip=True)
o.append(el2.html())
o.append(el2.boxw(2, 3, "key={id}", RED))
o.append(tag(el2.left + 40, el2.top + el2.h + 34, "map이 돌려주는 MenuCard에는 key가 없고, 안의 div는 카드 하나예요", RED, 2, 24, lead=False))
o.append(console(1050, 196, 774, [("error", KEYWARN, "")], 19, rise(3)))
o.append(sat_label(1050, 470, "key를 붙였는데도 경고가 그대로예요", RED, rise(3)))
o.append(fixline(1050, 560, 774, "<MenuCard\n  key={m.id}\n  name={m.name}\n  …\n/>", 4, fs=24))
W("ekeyplace", o, "key를 MenuCard 안쪽의 div에 붙였어요. id를 props로 받아 div에 key={id}로 적었어요. 그런데 Console 경고가 그대로예요. 목록은 MenuList의 map이 돌려주는 MenuCard들이에요. MenuCard 안의 div는 카드 하나 속의 태그일 뿐 목록의 칸이 아니에요. key는 map 안에서 바로 돌려주는 태그, 여기서는 MenuCard에 적어요. 그리고 key는 props로 전달되지 않아서 MenuCard 안에서 꺼내 쓸 수도 없어요. 카드 안에서 번호가 필요하면 id처럼 다른 이름으로 따로 넘겨요." + CONS + PRET)

o = [sec("ezero")] + head(P5, "&& 앞이 숫자 0이면 화면에 0이 찍혀요")
ez = ed("e_zero0", "components/MenuList.tsx", top=196, w=1060, fs=23, a=4, b=13)
o.append(ez.html())
i_z = ez.find("soldOutCount &&")
o.append(ez.boxw(1, i_z, "soldOutCount &&", RED))
b1 = Browser(1220, 196, 604, "e_zero1", h_css=230)
o.append(sat_label(1220, 160, "라떼가 품절일 때 (1개)", INK, "", 22))
o.append(b1.html())
b0 = Browser(1220, 196 + b1.h + 70, 604, "e_zero0", h_css=230, attrs=rise(2))
o.append(sat_label(1220, 196 + b1.h + 30, "우유가 들어와 품절이 0개일 때", INK, rise(2), 22))
o.append(b0.html())
sx = dom("e_zero0")["section"][0]["rect"]
zp = {"rect": [sx[0], sx[1], 12, 26]}  # the bare 0 is a text node at the top-left of <section>
o.append(ring(3, *b0.rect(zp["rect"], 14), RED, 5))
o.append(tag(96, ez.top + ez.h + 46, "0은 false처럼 거짓이지만, React는 숫자 0을 글자로 그려요 (자바스크립트 2강의 falsy)", RED, 3, 26, lead=False))
o.append(fixline(96, ez.top + ez.h + 110, 1060, "{soldOutCount > 0 && (", 4, fs=26))
W("ezero", o, "품절 메뉴가 몇 개인지 맨 위에 알려 주려고 filter로 품절만 골라 length로 세었어요. 그리고 soldOutCount && 뒤에 안내 글을 적었어요. 라떼가 품절일 때는 품절 메뉴 1개가 잘 나와요. 그런데 우유가 들어와서 품절이 0개가 되니 화면 왼쪽 위에 0이 찍혔어요. 자바스크립트 2강에서 0은 falsy라서 &&가 뒤를 보지 않고 0을 그대로 돌려준다고 배웠어요. React는 false는 그리지 않지만 숫자 0은 글자로 그려요. && 앞에는 soldOutCount > 0처럼 true나 false가 나오는 비교를 적어요." + SHOT + PRET)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
P6 = "6. 실제 상황"
o = [sec("xdessert")] + head(P6, "디저트 목록도 같은 MenuCard와 map으로 그려요")
dm = ed("x_dessert", "data/menu.ts", top=196, w=1060, fs=21, a=14, b=18)
o.append(dm.html())
o.append(dm.tint(1, 0, 4, DATA, 0.18))
o.append(tag(dm.end(0) + 30, dm.cy(0), "디저트 배열을 하나 더", DATA, 1, 22))
dl = ed("x_dessert", "components/DessertList.tsx", top=dm.top + dm.h + 24, w=1060, fs=22, a=8, b=17, clip=True)
o.append(f'<div{rise(2)}>' + dl.html() + '</div>')
i_dm = dl.find("desserts.map")
o.append(dl.tint(2, i_dm, 8, MAPC, 0.18))
o.append(tag(dl.left + 600, dl.cy(i_dm + 4), "MenuList와 같은 모양", MAPC, 2, 24, lead=False))
D = dom("x_dessert")
hy = [h for h in D["h2"] if h["text"] == "디저트"][0]["rect"][1]
bx = Browser(1220, 196, 604, "x_dessert", h_css=480, y0=hy - 30, attrs=rise(3))
o.append(bx.html())
o.append(tag(1220, 196 + bx.h + 40, "화면 아래쪽, 메뉴 카드 다음", CARDC, 3, 26, lead=False))
o.append(note(1220, 196 + bx.h + 90, 604, "App.tsx에는 import 한 줄과 &lt;DessertList /&gt; 한 줄을 더했어요 (6강). DessertList.tsx 전체 코드는 README 실습 7번에 있어요.", SUB, 24, rise(3)))
W("xdessert", o, "메뉴판에 디저트도 올려 달래요. menu.ts에 desserts 배열을 하나 더 만들고 치즈케이크와 쿠키를 넣어요. 타입은 같은 Menu예요. 번호는 커피와 겹치지 않게 101, 102로 했어요. 한 목록 안에서만 안 겹치면 되지만 헷갈리지 않게 떨어뜨렸어요. DessertList.tsx는 MenuList.tsx와 모양이 같아요. 제목을 하나 달고, desserts.map으로 같은 MenuCard를 그려요. 카드 모양을 고치면 커피와 디저트가 함께 바뀌어요. 파일 맨 위에서 MenuCard와 desserts를 가져와요. App.tsx에는 6강에서처럼 import 한 줄과 태그 한 줄을 더했어요. 오른쪽은 화면을 아래로 내린 모습이에요. 긴 줄은 끝을 …로 줄여 보여 줘요." + SHOT + PRET)

o = [sec("xnotice")] + head(P6, "공지처럼 글자만 있는 목록도 map으로 그려요")
xn = ed("x_notice", "components/Notice.tsx", top=196, w=1180, fs=22)
o.append(xn.html())
o.append(xn.tint(1, 0, 5, DATA, 0.18))
o.append(tag(xn.end(2) + 30, xn.cy(2), "글자 배열", DATA, 1, 24))
i_li = xn.find("<li")
o.append(xn.boxw(2, i_li, "key={text}", KEYC))
o.append(tag(xn.end(i_li) + 30, xn.cy(i_li), "글자가 겹치지 않으니 글자를 key로", KEYC, 2, 22))
bnt = Browser(1330, 196, 494, "x_notice", h_css=380)
o.append(bnt.html())
ul = dom("x_notice")["li"]
x0, y0_, w0, h0 = bnt.rect(ul[0]["rect"], 6)
x1, y1, w1, h1 = bnt.rect(ul[-1]["rect"], 6)
o.append(box(3, bnt.left + 88 * bnt.s - 8, y0_ - 6, 384 * bnt.s + 16, y1 + h1 - y0_ + 12, DATA, 4, 14))
o.append(note(96, xn.top + xn.h + 40, 1180, "HTML과 CSS 4강의 ul, li를 그대로 써요. 공지를 하나 더하려면 notices에 글 한 줄만 더해요.", SUB, 26, rise(3)))
W("xnotice", o, "가게 공지를 메뉴판 위에 띄워요. 객체가 아니라 글자만 든 배열 notices를 만들고, map으로 li를 하나씩 돌려줘요. HTML과 CSS 4강에서 배운 ul과 li를 그대로 써요. 공지 글은 서로 겹치지 않으니 글자 자체를 key로 썼어요. 데이터가 이 파일에서만 쓰이고 짧아서 Notice.tsx 맨 위에 두었어요. 여러 화면이 같이 쓰거나 길어지면 menu.ts처럼 data 폴더로 옮겨요. App.tsx에는 Header 아래에 <Notice />를 더했어요." + SHOT + PRET)

o = [sec("xcount")] + head(P6, "주문할 수 있는 메뉴 수를 세고, 0개면 다른 안내를 보여 줘요")
xc = ed("x_count", "components/MenuList.tsx", top=196, w=1180, fs=22, a=4, b=13)
o.append(xc.html())
o.append(xc.tint(1, 0, 1, COND, 0.24))
o.append(tag(xc.end(0) + 30, xc.cy(0), "filter 결과를 이름에 담아요", COND, 1, 22))
i_len = xc.find("available.length === 0")
o.append(xc.lsp(2, i_len, 3, COND))
o.append(lspot_off(3))
o.append(tag(xc.left + 40, xc.top + xc.h + 40, "length로 세고, 삼항으로 둘 중 하나를 골라요", COND, 2, 26, lead=False))
c1 = Browser(1330, 196, 494, "x_count", h_css=300)
o.append(sat_label(1330, 160, "라떼만 품절일 때", INK, "", 22))
o.append(c1.html())
c0 = Browser(1330, 196 + c1.h + 70, 494, "x_count0", h_css=300, attrs=rise(3))
o.append(sat_label(1330, 196 + c1.h + 30, "모두 품절일 때", INK, rise(3), 22))
o.append(c0.html())
o.append(note(96, xc.top + xc.h + 100, 1180, "자바스크립트 5강의 filter와 length, 자바스크립트 2강의 삼항, 자바스크립트 1강의 템플릿 문자열을 한곳에 썼어요.", SUB, 26, rise(4)))
W("xcount", o, "메뉴판 맨 위에 지금 주문할 수 있는 메뉴가 몇 개인지 보여 줘요. return 위에서 menus.filter로 품절이 아닌 메뉴만 골라 available에 담아요. 그다음 available.length가 0이면 오늘은 모두 품절이에요를, 아니면 템플릿 문자열로 개수를 보여 줘요. 라떼만 품절이면 3개라고 나와요. 모든 메뉴의 soldOut을 true로 바꾸면 안내 글이 바뀌고, 카드는 모두 품절 배지와 안내 글을 달아요. 화면에 넣기 전에 계산할 것은 이렇게 return 위에서 이름을 붙여 두면 JSX가 짧아져요." + SHOT + PRET)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 메시지가 보이면")
TR = [('Each child in a list should have a unique "key" prop.', "key가 없거나 엉뚱한 곳에 있어요", "map이 돌려주는 태그에 key={m.id}"),
      ("Encountered two children with the same key", "key가 겹쳐요", "데이터의 id를 겹치지 않게"),
      ("Unexpected token. Did you mean `{'>'}`", "태그 사이에 map을 { } 없이 적었어요", "{menus.map(…)}처럼 감싸요"),
      ("Type 'void[]' is not assignable to type 'ReactNode'", "화살표 뒤 { } 안에 return이 없어요", "( )로 바꾸거나 return을 적어요"),
      ("Property 'soldOut' is missing", "데이터에 칸이 빠졌어요", "그 줄에 soldOut: false"),
      ("화면에 0이 찍혀요", "&& 앞이 숫자예요", "count > 0 &&")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    mono_a = a_[0].isascii()
    rows_.append(f'<div style="height:110px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:780px;box-sizing:border-box;padding-right:24px;font-family:{MONO if mono_a else SANS};font-size:{22 if mono_a else 27}px;font-weight:700;line-height:1.35;color:{RED}", e(a_))
                 + p(f"width:470px;box-sizing:border-box;padding-right:24px;font-size:26px;line-height:1.4;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:26px;line-height:1.4;font-weight:700;color:{GR}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "막혔을 때 보는 표예요. key 경고가 뜨면 map이 바로 돌려주는 태그에 key가 있는지 봐요. 겹친다는 경고면 데이터의 id를 확인해요. 빨간 화면에 Did you mean이 보이면 태그 사이에 map을 중괄호 없이 적었는지 봐요. 오류 없이 카드만 사라지면 화살표 뒤 중괄호에 return이 빠졌는지 봐요. VS Code의 void 배열 밑줄이 그 신호예요. 화면에 뜬금없는 0이 보이면 && 앞이 숫자인지 확인해요.", ("wrap", "정리"))

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("같은 모양을 여러 번 그려요", "map", "{menus.map((m) => <MenuCard … />)}", MAPC),
       ("메뉴 데이터를 따로 두고 싶어요", "data/menu.ts", "export const menus: Menu[] = [ … ];", DATA),
       ("목록의 줄을 알아보게 해요", "key", "key={m.id}", KEYC),
       ("몇 개만 그려요", "filter", "menus.filter((m) => !m.soldOut).map(…)", COND),
       ("있거나 없거나, 둘 중 하나", "&& / ? :", "{soldOut && <span>품절</span>}", COND)]
rows_ = []
for k, (when, what, code, c) in enumerate(RCP):
    rows_.append(f'<div style="height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:560px;font-size:28px;color:{INK}", e(when))
                 + p(f"width:300px;font-family:{MONO};font-size:28px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:24px;color:{SUB};white-space:pre", light(code)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:760px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음에 배울 것")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "useState: 지금은 menu.ts를 고치고 저장해야 화면이 바뀌어요. 버튼을 누르면 화면이 바로 바뀌게 만들어요.") + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 같은 모양을 여러 번 그릴 때는 데이터를 배열로 두고 map으로 그려요. 데이터는 data 폴더의 menu.ts처럼 따로 두면 화면 코드를 안 열고 고칠 수 있어요. map이 돌려주는 태그에는 데이터의 id를 key로 붙여요. 몇 개만 그리려면 filter로 거르고, 있거나 없거나는 &&, 둘 중 하나는 삼항 연산자를 써요. 아직 남은 불편이 있어요. 품절을 바꾸려면 코드를 고치고 저장해야 해요. 다음 챕터에서는 useState로 버튼을 누르면 화면이 바로 바뀌게 만들어요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "목록을 그릴 때 쓰는 줄")
CA = [("데이터 타입", "type Menu = {\n  id: number;\n  name: string;\n};"), ("데이터 배열", "export const menus: Menu[] = [ … ];"),
      ("가져오기", 'import { menus } from "../data/menu";'), ("그리기", "{menus.map((m) => (\n  <MenuCard key={m.id} name={m.name} />\n))}")]
CB = [("거르고 그리기", "menus.filter((m) => !m.soldOut).map(…)"), ("있을 때만", "{soldOut && <span>품절</span>}"), ("둘 중 하나", "{soldOut ? <p>품절</p> : <OrderButton />}"),
      ("0 조심", "{count > 0 && <p>…</p>}"), ("key", "id > 겹치지 않는 값 > index(순서 고정일 때만)"), ("{ } 몸통", "(m) => { return <MenuCard … />; }")]


def sheet(x, title, color, rows):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 84 + 32 * b_.count("\n")
        code = not b_.startswith("id >")
        body = light(b_) if code else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:200px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO if code else SANS};font-size:22px;line-height:32px;color:{INK};white-space:pre", body) + '</div>')
        y += hh
    return out


o += sheet(96, "데이터를 map으로", MAPC, CA)
o += sheet(984, "골라 그리기와 key", COND, CB)
W("cheatsheet", o, "목록을 그릴 때 쓰는 줄을 한 장에 모았어요. 왼쪽은 데이터 타입과 배열을 만들고, 가져와서 map으로 그리는 순서예요. 오른쪽은 filter, &&, 삼항으로 골라 그리기와 key 고르는 순서, 중괄호 몸통의 return이에요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", RC, "왜 map인가요", "why", "big"), ("Code", MAPC, "배열을 map으로 그려요", "mapnode", "vs74"),
         ("Key", KEYC, "key 제대로 쓰기", "keywhy", "keyrules"), ("Search", COND, "골라서 그려요", "field", "cond"),
         ("Warning", RED, "오류와 함정", "enoreturn", "ezero"), ("Star", CARDC, "실제 상황", "xdessert", "xcount")]
SECTIONS["p5"] = {"description": "오류와 함정", "start": "enoreturn"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "xdessert"}
want = ["cover", "toc", "why", "same", "big", "mapnode", "smallest", "keyfix", "objects", "howruns", "arrowbody", "arrowobj", "arrowwhen", "datafile", "addone", "vs74",
        "keywhy", "idxkey", "idkey", "keyrules", "field", "filter", "badge", "tern", "cond",
        "enoreturn", "enobraces", "edupkey", "ekeyplace", "ezero", "xdessert", "xnotice", "xcount", "trouble", "recap", "cheatsheet"]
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
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 메뉴 20개를 손으로 적은 장면에서 시작해서 모양과 값을 나눠요. 2파트는 map으로 태그와 카드를 그리고, 데이터를 menu.ts로 떼어 내요. 3파트는 key가 하는 일과 index를 key로 쓰면 생기는 문제예요. 4파트는 filter, &&, 삼항으로 골라 그리기, 5파트는 자주 나는 오류, 6파트는 디저트 목록, 공지, 메뉴 수 세기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-08T05:00:00Z"}, "lists": "js", "title": "리스트 렌더링 (map)", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
