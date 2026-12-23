# Slides of the list deck (87), parts 3 and 4. Run through gen.py, which defines the helpers.

P3 = "3. key 제대로 쓰기"


def fixline(x, y, w, code, order, color=GR, label="고친 줄", fs=26):
    return (p(f"position:absolute;left:{x}px;top:{y}px;font-size:24px;font-weight:700;color:{color}", e(label), rise(order))
            + p(f"position:absolute;left:{x}px;top:{y + 38}px;width:{w}px;box-sizing:border-box;padding:14px 22px;border-radius:12px;background:#FFFFFF;border:3px solid {color};font-family:{MONO};font-size:{fs}px;white-space:pre", light(code), rise(order)))

# what React does with key
o = [sec("keywhy")] + head(P3, "목록이 바뀌면 React는 key가 같은 카드끼리 짝을 지어요")
BEF = [(1, "아메리카노"), (2, "라떼"), (3, "모카")]
AFT = [(5, "콜드브루"), (1, "아메리카노"), (2, "라떼"), (3, "모카")]
LX, RX_, TY = 160, 860, 290
o.append(p(f"position:absolute;left:{LX}px;top:{TY - 70}px;font-size:28px;font-weight:700;color:{GRAY}", "저장하기 전"))
o.append(p(f"position:absolute;left:{RX_}px;top:{TY - 70}px;font-size:28px;font-weight:700;color:{INK}", "맨 앞에 콜드브루를 넣고 저장한 뒤", rise(1)))


def keyrow(x, y, k, n, attrs="", color=CARDC, new=False):
    bd = f"4px dashed {MAPC}" if new else f"3px solid {color}"
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:520px;height:84px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:{bd};display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 20px">'
            + p(f"padding:4px 14px;border-radius:8px;background:{KEYC};color:#FFFFFF;font-family:{MONO};font-size:22px;font-weight:700;white-space:nowrap", f"key {k}")
            + p(f"font-size:28px;font-weight:700;color:{INK};white-space:nowrap", e(n)) + '</div>')


for j, (k, n) in enumerate(BEF):
    o.append(keyrow(LX, TY + j * 120, k, n))
for j, (k, n) in enumerate(AFT):
    o.append(keyrow(RX_, TY + j * 120, k, n, rise(1), new=(k == 5)))
for j, (k, n) in enumerate(BEF):
    ai = [a[0] for a in AFT].index(k)
    o.append(arrow(LX + 530, TY + j * 120 + 42, RX_ - 12, TY + ai * 120 + 42, KEYC, 2, 4, 16, dash=True))
o.append(tag(RX_ + 540, TY + 42, "처음 보는 key → 새 카드", MAPC, 3, 24))
o.append(tag(LX, TY + 3 * 120 + 120, "같은 key면 같은 카드로 보고, 그 카드를 그대로 옮겨요", KEYC, 2, 30, lead=False))
o.append(note(LX, TY + 3 * 120 + 180, 1500, "카드 안에 사람이 적어 둔 글자 같은 화면 상태도 key를 따라 함께 옮겨 가요. Docker와 데이터베이스 4강의 기본 키처럼 줄을 알아보는 번호예요.", SUB, 26, rise(4)))
W("keywhy", o, "key가 하는 일을 그림으로 봐요. 목록이 바뀌면 React는 바뀌기 전 카드와 바뀐 뒤 카드를 맞춰 봐요. 이때 key를 봐요. 맨 앞에 콜드브루를 넣었어요. key 1, 2, 3은 전에도 있던 key라서 같은 카드로 보고 자리만 옮겨요. key 5는 처음 보니 새 카드를 만들어요. 카드 안의 입력칸에 적어 둔 글자 같은 화면 상태도 key를 따라 함께 옮겨 가요. Docker와 데이터베이스 4강에서 배운 기본 키처럼, key는 줄 하나를 알아보는 번호예요.", ("p3", "key 제대로 쓰기"))


def three_shots(sid_after, key_code, title, good):
    """Same steps for index and id: the page with 얼음 적게 typed into the 라떼 card, then menu.ts saved with a new menu at the front."""
    o = [sec(sid_after.replace("_b", "key"))] + head(P3, title)
    ek_ = ed(sid_after, "components/MenuList.tsx", left=1200, top=230, w=624, fs=22, a=6, b=9, clip=True, min_fs=20, path="src › components")
    o.append(ek_.html())
    o.append(ek_.boxw(1, 1, key_code, KEYC if good else RED))
    st = ST[sid_after]
    BY, BW, BH, Y0 = 230, 470, 770, 116
    bb = Browser(96, BY, BW, sid_after + "-before", h_css=BH, y0=Y0, attrs=rise(2))
    o.append(bb.html())
    o.append(sat_label(96, BY - 44, "① 라떼 카드에 \"얼음 적게\"를 적어요", INK, rise(2), 24))
    k0 = st["valuesBefore"].index("얼음 적게")
    o.append(box(2, *bb.rect(st["domBefore"]["input"][k0]["rect"], 6), CARDC, 4, 10))
    ba_ = Browser(650, BY, BW, sid_after, h_css=BH, y0=Y0, attrs=rise(3))
    o.append(ba_.html())
    o.append(sat_label(650, BY - 44, "② menu.ts 맨 앞에 콜드브루를 넣고 저장", INK, rise(3), 24))
    o.append(arrow(574, BY + 330, 640, BY + 330, GRAY, 3, 4, 16))
    k_typed = st["values"].index("얼음 적게")
    inp = st["dom"]["input"][k_typed]
    card = [c for c in st["dom"]["card"] if c["rect"][1] <= inp["rect"][1] <= c["rect"][1] + c["rect"][3]][0]
    o.append(ring(4, *ba_.rect(card["rect"], 8), RED, 6) if not good else box(4, *ba_.rect(card["rect"], 6), CARDC, 5, 18))
    return o, ek_.top + ek_.h


o, TY = three_shots("idx_b", "key={index}", "index를 key로 쓰면 앞에 메뉴를 넣었을 때 글자가 엉뚱한 카드로 가요", False)
o.append(tag(1200, TY + 60, "얼음 적게가", RED, 4, 30, lead=False))
o.append(tag(1200, TY + 106, "아메리카노 카드에 붙었어요", RED, 4, 30, lead=False))
o.append(note(1200, TY + 170, 624, "index는 자리 번호예요. 라떼가 있던 두 번째 자리에 이제 아메리카노가 와서, React가 그 자리의 카드를 같은 카드로 봤어요.", SUB, 26, rise(5)))
W("idxkey", o, "index를 key로 쓰면 어떤 일이 생기는지 실제로 해 봐요. map의 화살표 함수는 두 번째 칸으로 순서 번호 index를 받을 수 있어요. 이 번호를 key로 쓰는 코드를 자주 봐요. 카드마다 요청 사항 입력칸을 붙였어요. 브라우저에서 라떼 카드에 얼음 적게를 적어요. 그다음 페이지를 열어 둔 채 menu.ts 맨 앞에 콜드브루를 넣고 저장해요. Vite가 새로 고침 없이 바뀐 곳만 바꿔 줘요. 결과를 보면 얼음 적게가 라떼가 아니라 아메리카노 카드에 붙어 있어요. index는 자리 번호라서, 라떼가 있던 두 번째 자리를 이제 아메리카노가 차지했기 때문이에요. React는 두 번째 자리의 카드를 같은 카드로 보고, 그 칸의 글자를 그대로 둬요." + SHOT + PRET)

o, TY = three_shots("id_b", "key={m.id}", "id를 key로 쓰면 글자가 라떼 카드를 따라가요", True)
o.append(tag(1200, TY + 60, "얼음 적게가", CARDC, 4, 30, lead=False))
o.append(tag(1200, TY + 106, "라떼 카드를 따라 내려갔어요", CARDC, 4, 30, lead=False))
o.append(note(1200, TY + 170, 624, "콜드브루는 처음 보는 key 5라서 빈 칸을 가진 새 카드로 생겼어요.", SUB, 26, rise(4)))
o.append(why("데이터에 붙은 번호를 key로 써야 순서가 바뀌어도 카드가 자기 데이터를 따라가요.", 5))
W("idkey", o, "같은 순서로 key만 m.id로 바꿔 다시 해 봐요. 라떼 카드에 얼음 적게를 적고, 맨 앞에 콜드브루를 넣고 저장해요. 이번에는 얼음 적게가 라떼 카드를 따라 세 번째 자리로 내려갔어요. 라떼의 key는 어디에 있든 2라서, React가 key 2 카드를 그대로 옮겼기 때문이에요. 콜드브루는 처음 보는 key 5라서 빈 입력칸을 가진 새 카드로 생겼어요. 지금은 입력칸으로 보여 줬지만, 다음 챕터에서 배울 state도 똑같이 key를 따라가요." + SHOT + PRET)

# key rules
o = [sec("keyrules")] + head(P3, "key로 쓸 값 고르기")
KR = [("key={m.id}", "좋아요", "데이터에 붙은 번호라 순서가 바뀌어도 그대로예요", CARDC),
      ("key={m.name}", "겹치지 않으면 괜찮아요", "같은 이름이 둘이면 겹쳐요", MAPC),
      ("key={index}", "순서가 바뀌지 않는 목록에서만", "앞에 넣거나 빼거나 정렬하면 엉뚱한 카드로 가요", MAPC),
      ("key={Math.random()}", "쓰지 않아요", "그릴 때마다 바뀌어서 매번 새 카드로 봐요", RED)]
for k, (code, verdict, why_, c) in enumerate(KR):
    y = 210 + k * 130
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:520px;font-family:{MONO};font-size:30px;white-space:pre", light(code))
             + p(f"width:470px;font-size:30px;font-weight:700;color:{c}", e(verdict))
             + p(f"flex:1;font-size:26px;color:{SUB}", e(why_)) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:770px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {KEYC};display:flex;flex-direction:column;justify-content:center;gap:10px;padding:0 36px">'
         + p(f"font-size:28px;color:{INK}", "<b style='color:#5A3BB8'>자리</b>: map이 돌려주는 맨 바깥 태그에 적어요")
         + p(f"font-size:28px;color:{INK}", "<b style='color:#5A3BB8'>범위</b>: 한 목록 안에서만 겹치지 않으면 돼요. 다른 목록과는 겹쳐도 괜찮아요") + '</div>')
W("keyrules", o, "key로 쓸 값을 정리해요. 가장 좋은 것은 데이터에 처음부터 붙은 번호, 곧 id예요. 데이터베이스에서 가져온 데이터라면 기본 키가 그 역할을 해요. 이름도 목록 안에서 겹치지 않으면 쓸 수 있어요. index는 순서가 절대 바뀌지 않고 늘거나 줄지도 않는 목록에서만 써요. Math.random()처럼 그릴 때마다 새로 만든 값은 쓰지 않아요. 매번 처음 보는 key라서 React가 카드를 모두 새로 만들어요. key는 map이 돌려주는 맨 바깥 태그에 적고, 한 목록 안에서만 겹치지 않으면 돼요.")

# =====================================================================================================================
# Part 4: choose what to draw
# =====================================================================================================================
P4 = "4. 골라서 그려요"
o = [sec("field")] + head(P4, "메뉴에 품절 칸 soldOut을 더해요. 빠뜨리면 TypeScript가 알려 줘요")
ef = ed("field_miss", "data/menu.ts", top=196, w=1300, fs=25)
o.append(ef.html())
o.append(ef.under(3, 11, '{ id: 4, name: "녹차", price: 4800 }', RED, 4))
o.append(ef.tint(1, 4, 1, COND, 0.28))
o.append(tag(ef.end(4) + 30, ef.cy(4), "새 칸: 품절이면 true", COND, 1, 24))
i_l = ef.find("라떼")
o.append(ef.under(2, i_l, "soldOut: true", COND))
msg, code, *_ = tsc_msg("field_miss")
o.append(hover(ef.left + 300, ef.top + ef.h - 6, 1000, msg, code, 3, 20))
o.append(tag(1440, 300, "녹차 줄에", RED, 3, 28, lead=False))
o.append(tag(1440, 344, "soldOut이 없어요", RED, 3, 28, lead=False))
o.append(fixline(96, 890, 1300, '  { id: 4, name: "녹차", price: 4800, soldOut: false },', 4, fs=24))
W("field", o, "가게에서 라떼 우유가 떨어졌대요. 메뉴마다 품절인지 적을 칸이 필요해요. type Menu에 soldOut: boolean을 더하고, 메뉴마다 soldOut을 적어요. 라떼만 true예요. 그런데 녹차 줄에 soldOut을 깜빡했어요. VS Code가 그 줄에 빨간 밑줄을 긋고, 마우스를 올리면 soldOut이 빠졌다고 알려 줘요. Menu[]라고 타입을 적어 둔 덕분이에요. 4강에서 본 것처럼 TypeScript가 약속한 칸을 하나씩 확인해 줘요. soldOut: false를 넣으면 밑줄이 사라져요." + TSC + PRET, ("p4", "골라서 그려요"))

o = [sec("filter")] + head(P4, "filter로 품절 메뉴를 먼저 거르고 map으로 그려요")
efl = ed("filter", "components/MenuList.tsx", top=196, w=1180, fs=26)
o.append(efl.html())
i_f = efl.find(".filter")
o.append(efl.tint(1, i_f, 1, COND, 0.28))
o.append(tag(efl.end(i_f) + 30, efl.cy(i_f), "soldOut이 아닌 것만 남겨요 (자바스크립트 5강)", COND, 1, 24))
o.append(efl.tint(2, i_f + 1, 3, MAPC, 0.2))
o.append(tag(efl.end(i_f + 1) + 30, efl.cy(i_f + 1), "남은 것만 카드로", MAPC, 2, 24))
bfl = Browser(1330, 196, 494, "filter")
o.append(bfl.html())
o.append(tag(1330, 196 + bfl.h + 40, "라떼 카드가 빠졌어요", COND, 3, 28, lead=False))
o.append(note(96, efl.top + efl.h + 40, 1180, "!m.soldOut은 \"품절이 아니면\"이에요 (자바스크립트 2강의 !). menu.ts의 라떼 줄은 그대로 남아 있어요.", SUB, 26, rise(3)))
W("filter", o, "품절 메뉴는 아예 안 보이게 해 볼게요. 자바스크립트 5강에서 filter와 map을 이어 쓴 것처럼, menus.filter로 먼저 거르고 그 결과에 map을 불러요. 느낌표는 자바스크립트 2강에서 배운 not이에요. m.soldOut이 false인 메뉴만 남아요. 화면에 라떼 카드가 사라지고 세 장이 나와요. 데이터의 라떼 줄은 지우지 않았어요. 내일 우유가 들어오면 soldOut만 false로 바꾸면 다시 나타나요. 이렇게 점으로 이어 쓰면 Prettier가 줄을 나눠 정리해 줘요." + SHOT + PRET)

o = [sec("badge")] + head(P4, "&&로 품절일 때만 배지를 그려요")
eb = ed("badge", "components/MenuCard.tsx", top=196, w=1180, fs=22, a=2, b=19, clip=True, min_fs=21)
o.append(eb.html())
i_b = eb.find("soldOut &&")
o.append(eb.boxw(1, i_b, "soldOut &&", COND))
o.append(tag(eb.end(i_b) + 30, eb.cy(i_b), "앞이 true일 때만 뒤를 그려요", COND, 1, 24))
i_t = eb.find("soldOut: boolean")
o.append(eb.tint(2, i_t, 1, COND, 0.22))
o.append(tag(eb.end(i_t) + 30, eb.cy(i_t), "props에 soldOut을 더했어요", COND, 2, 22))
bb_ = Browser(1330, 196, 494, "badge", h_css=560)
o.append(bb_.html())
sp = dom("badge")["span"][0]
o.append(box(3, *bb_.rect(sp["rect"], 6), COND, 4, 10))
TT = [("soldOut이 true", "<span>품절</span>을 그려요"), ("soldOut이 false", "아무것도 안 그려요")]
for k, (a_, b_) in enumerate(TT):
    o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{eb.top + eb.h + 30 + k * 64}px;width:1180px;height:60px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:340px;font-family:{MONO};font-size:24px;color:{COND};font-weight:700", e(a_)) + p(f"font-size:26px;color:{INK}", e(b_)) + '</div>')
o.append(why("JSX 안에는 if를 못 써서, 있거나 없거나는 && 한 줄로 적어요.", 5))
W("badge", o, "이번엔 품절 메뉴도 보이게 두고, 이름 옆에 빨간 품절 배지를 붙여요. MenuList는 m.soldOut을 soldOut이라는 props로 넘기고, MenuCard는 받는 타입에 soldOut: boolean을 더해요. 배지는 h2 안에 soldOut && 다음에 span을 적었어요. 자바스크립트 2강에서 &&는 앞이 참이어야 뒤를 본다고 배웠어요. 그래서 soldOut이 true면 span을 그리고, false면 아무것도 안 그려요. React는 false를 화면에 그리지 않아요. 화면에서 라떼 카드에만 배지가 붙었어요. JSX의 중괄호 안에는 값을 돌려주는 식만 쓸 수 있어서 if 문은 못 넣어요. 그래서 이렇게 &&를 써요." + SHOT + PRET)

o = [sec("tern")] + head(P4, "삼항 연산자로 둘 중 하나를 그려요")
et = ed("tern", "components/MenuCard.tsx", top=196, w=1180, fs=22, a=8, b=27, clip=True, min_fs=21)
o.append(et.html())
i_q = et.find("soldOut ?")
o.append(et.lsp(1, i_q, 5, COND))
o.append(lspot_off(2))
qx = et.word(i_q, "soldOut ?")
o.append(tag(et.left, et.top + et.h + 40, "참이면 ? 뒤, 거짓이면 : 뒤 (자바스크립트 2강)", COND, 2, 26, lead=False))
bt = Browser(1330, 196, 494, "tern", h_css=560)
o.append(bt.html())
lat = [c for c in dom("tern")["card"] if c["text"].startswith("라떼")][0]
ame = [c for c in dom("tern")["card"] if c["text"].startswith("아메리카노")][0]
o.append(box(3, *bt.rect(lat["rect"], 6), COND, 5, 18))
o.append(box(3, *bt.rect(ame["rect"], 6), CARDC, 4, 18))
o.append(tag(1330, 196 + bt.h + 36, "라떼: 버튼 대신 안내 글", COND, 3, 26, lead=False))
o.append(tag(1330, 196 + bt.h + 80, "나머지: 담기 버튼", CARDC, 3, 26, lead=False))
W("tern", o, "품절인 메뉴에 담기 버튼이 있으면 이상해요. 품절이면 오늘은 품절이에요라는 글을, 아니면 담기 버튼을 그려요. 자바스크립트 2강에서 배운 삼항 연산자를 써요. 조건 soldOut 다음 물음표 뒤가 참일 때, 쌍점 뒤가 거짓일 때 그릴 것이에요. 둘 중 하나는 꼭 그려요. 화면에서 라떼 카드는 버튼 대신 회색 안내 글이 나오고, 나머지 카드는 그대로 담기 버튼이 있어요. 오늘 끝의 MenuCard가 이 모양이에요." + SHOT + PRET)

o = [sec("cond")] + head(P4, "세 가지 중에 골라 써요")
CC = [("filter", "아예 빼요", "menus.filter((m) => !m.soldOut)", "목록에서 보이면 안 될 때", "filter"),
      ("&&", "있거나 없거나", "{soldOut && <span>품절</span>}", "덧붙이는 표시 하나", "badge"),
      ("? :", "둘 중 하나", "{soldOut ? <p>품절</p> : <OrderButton />}", "자리는 같고 내용만 바뀔 때", "tern")]
for k, (h_, d_, code, when, st_) in enumerate(CC):
    x = 96 + k * 584
    o.append(f'<div{rise(1)}{DELAY(k * 100)} style="position:absolute;left:{x}px;top:210px;width:552px;height:700px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:3px solid {COND};padding:28px">'
             + p(f"font-family:{MONO};font-size:44px;font-weight:700;color:{COND}", e(h_))
             + p(f"margin-top:6px;font-size:30px;font-weight:700;color:{INK}", e(d_))
             + p(f"margin-top:20px;font-family:{MONO};font-size:19px;line-height:1.5;color:{INK};white-space:pre-wrap", light(code))
             + p(f"margin-top:18px;font-size:24px;color:{SUB}", "언제: " + e(when)) + '</div>')
    bc = Browser(x + 28, 560, 496, st_, h_css=300, y0=dom(st_)["card"][0 if st_ == "filter" else 1]["rect"][1] - 16)
    o.append(f'<div{rise(1)}{DELAY(k * 100)}>' + bc.html() + '</div>')
W("cond", o, "골라서 그리는 방법 세 가지를 나란히 놓았어요. filter는 목록에서 아예 빼요. 품절 메뉴를 메뉴판에서 숨기고 싶을 때예요. &&는 있거나 없거나예요. 품절 배지처럼 덧붙이는 표시 하나에 써요. 삼항 연산자는 둘 중 하나예요. 버튼 자리에 버튼이나 안내 글 중 하나가 꼭 들어갈 때 써요. 아래 화면은 앞 장들의 실제 캡처에서 라떼 카드 근처를 잘라 왔어요. 맨 왼쪽은 라떼가 빠져서 아메리카노 다음이 바로 모카예요." + SHOT)
