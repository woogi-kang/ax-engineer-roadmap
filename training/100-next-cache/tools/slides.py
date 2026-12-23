# Slides of deck 100, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 6강, React 12강과 비교", "5. 오류와 함정", "6. 실제 상황"
OV = {"e_life-overlay": (16, 193, 1104, 1060), "e_first-overlay": (16, 193, 1104, 1280), "e_render-overlay": (16, 193, 1104, 1060)}
MSG_Y = 414   # y (screenshot px) of the red message line in every overlay
CARD_AM = (80, 464, 1040, 780)   # the 아메리카노 card of /menu (2x px)


def ovl(x, y, w, shot, attrs=""):
    c = OV[shot]
    h_, hh = shot_img(x, y, w, shot, c, attrs)
    return h_, hh, w / (c[2] - c[0])


def sec_s(ms):
    return f"{ms / 1000:.1f}초"


def dterm(x, y, w, lines, fs=22, title="next-cafe · npm run dev", attrs=""):
    """The npm run dev terminal; a line that starts with ' Cache ' gets Next's gray badge."""
    lh = fs * 1.5
    h = int(52 + 16 + len(lines) * lh + 18)
    rows = []
    for kind, text in lines:
        pre = p(f"font-family:{MONO};font-size:{fs}px;color:#8B949E;white-space:pre", "$&#160;") if kind == "cmd" else ""
        bdg = ""
        if text.startswith(" Cache "):
            bdg = f'<span style="flex:none;margin-right:12px;padding:0 8px;border-radius:3px;background:#D0D0D0;color:#1E1E1E;font-family:{MONO};font-size:{fs - 3}px;line-height:{fs * 1.2:.0f}px">Cache</span>'
            text = text[len(" Cache "):].lstrip()
        rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre + bdg
                    + p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TERM_COL[kind]}", e(text).replace(" ", "&#160;")) + "</div>")
    html_ = (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
             f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
             + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
             + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB", e(title)) + '</div>'
             + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')
    return html_, h, (lambda i: y + 52 + 16 + i * lh + lh / 2)


def dlines(shot, n=None):
    rows = []
    for l in SH[shot]["dev"].rstrip("\n").split("\n"):
        kind = "dim" if l.startswith(" GET") else ("warn" if l.startswith("Route ") else "out")
        rows.append((kind, l))
    return rows[:n] if n else rows


def at(html_, attrs):
    return html_.replace("<div style=\"position:absolute", "<div" + attrs + " style=\"position:absolute", 1)


def price_card(x, y, w, shot, attrs=""):
    h_, hh = shot_img(x, y, w, shot, CARD_AM, attrs)
    return h_, hh


def pyterm(x, y, w, shots, fs=21, title="cafe-server · 파이썬 서버", attrs=""):
    rows = []
    for s_ in shots:
        rows += py_lines(s_)
    return term(x, y, w, rows, fs, title, attrs)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 7강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">캐싱과<br>재검증</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">자주 안 바뀌는 메뉴는 적어 두고<br>바뀌었을 때만 새로 받아요</p>']
CX = 1240
cov.append(nbox(CX, 170, 520, 140, "파이썬 서버", "#B9A6F2", ":8000 · menus.json", 2, fs=36, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(CX, 430, 520, 180, "Next 서버", "#7FA6F2", "\"use cache\" · 메뉴 메모", 3, fs=36, fill="#252C3A", subc="#7FD6DD"))
cov.append(nbox(CX, 730, 520, 140, "손님들", "#5BC48A", "0.2초 만에 메뉴", 4, fs=36, fill="#252C3A", subc="#C9D2E3"))
cov.append(arrow(CX + 260, 430 - 12, CX + 260, 170 + 152, "#E79A2C", 3, 5, 20, dash=True))
cov.append(p(f"position:absolute;left:{CX + 290}px;top:340px;font-size:24px;font-weight:700;color:#E79A2C", "가끔만 물어요", fade(3)))
cov.append(arrow(CX + 260, 730 - 12, CX + 260, 430 + 192, "#5BC48A", 4, 5, 20))
W("cover", cov, "오늘은 Next.js의 캐싱을 배워요. 6강에서는 메뉴 페이지를 열 때마다 Next 서버가 파이썬 서버에 메뉴를 물었어요. 메뉴는 하루에 몇 번 안 바뀌는데도 손님마다 같은 질문을 되풀이했어요. 오늘은 받은 메뉴를 Next 서버에 적어 두고, 손님들에게 적어 둔 메뉴를 바로 보여 줘요. 메뉴가 바뀌었을 때만 새로 받는 방법도 같이 봐요. 이 덱은 Next.js 16.5.1 공식 문서를 기준으로 수업 내용을 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
COLX = [96, 690, 1284]


def three_visits(state, color_last):
    out = []
    for k in range(3):
        sh = f"{state}_v{k + 1}"
        x = COLX[k]
        od = None if k == 0 else k
        out.append(p(f"position:absolute;left:{x}px;top:196px;font-size:30px;font-weight:900;color:{BRW}", f"손님 {k + 1}", fade(od) if od else ""))
        b = Browser(x, 244, 540, sh + "_600", h_css=260)
        out.append(at(b.html(), rise(od)) if od else b.html())
        ms = SH[sh]["firstCard"]
        slow = ms > 1000
        out.append(p(f"position:absolute;left:{x}px;top:{244 + b.h + 18}px;font-size:40px;font-weight:900;color:{ERRC if slow else color_last}", f"메뉴까지 {sec_s(ms)}", fade(od) if od else ""))
    return out


o = [sec("why")] + head(P1, "손님이 올 때마다 3초씩 기다리고, 파이썬 서버에 또 물어요")
o += three_visits("s99", ERRC)
pt, pth, ptl = pyterm(96, 660, 1728, ["s99_v1", "s99_v2", "s99_v3"], 23, "cafe-server · 파이썬 서버 (연습용으로 3초 늦게 답해요)", fade(3))
o.append(pt)
o.append(box(3, 112, ptl(0) - 20, 1080, 3 * 23 * 1.5 + 6, PYC, 4, 8))
o.append(tag(1220, ptl(1), "손님 셋, 같은 질문 셋", PYC, 3, 28))
o.append(caption(660 + pth + 40, "메뉴는 하루에 몇 번 안 바뀌는데, 손님마다 처음부터 다시 받아요", 4, INK, 32))
W("why", o, "6강에서 만든 메뉴 페이지예요. 무엇이 문제인지 잘 보이게 파이썬 서버가 3초 늦게 답하도록 해 두고, 손님 세 명이 차례로 메뉴 페이지를 열었어요. 화면은 모두 0.6초에 찍었고, 세 명 다 메뉴를 불러오는 중이에요만 보고 있어요. 메뉴가 나오기까지 세 명 모두 3초 넘게 기다렸어요. 파이썬 서버 터미널에는 같은 요청이 세 줄 찍혀요. Next 16의 fetch는 결과를 저장하지 않아서 페이지를 열 때마다 처음부터 다시 물어요. 메뉴는 하루에 몇 번 안 바뀌는데 손님이 백 명이면 같은 질문을 백 번 해요. 느린 서버는 이 덱을 만들 때 쓴 연습용 서버로, 요청마다 3초씩 늦게 답해요." + SHOT + TERM)

# big picture
o = [sec("big")] + head(P1, "처음 받은 메뉴를 Next 서버에 적어 두면, 다음 손님은 바로 받아요")
GX, GW, GH = 96, 340, 110
GY = [250, 420, 590]
for k, y in enumerate(GY):
    o.append(nbox(GX, y, GW, GH, f"손님 {k + 1}", BRW, None, None if k == 0 else 3, fs=32))
NX, NY, NW, NH = 700, 250, 520, 450
o.append(nbox(NX, NY, NW, NH, "", NXS, None, None, fs=32))
o.append(p(f"position:absolute;left:{NX}px;top:{NY + 28}px;width:{NW}px;text-align:center;font-size:34px;font-weight:900;color:{NXS}", "Next 서버"))
o.append(p(f"position:absolute;left:{NX}px;top:{NY + 80}px;width:{NW}px;text-align:center;font-family:{MONO};font-size:22px;color:{SUB}", "getMenus()"))
MX, MY, MW, MH = NX + 50, NY + 150, NW - 100, 230
o.append(f'<div id="memo"{rise(2)} style="position:absolute;left:{MX}px;top:{MY}px;width:{MW}px;height:{MH}px;box-sizing:border-box;border-radius:14px;background:#E7F4F5;border:3px dashed {CACHEC};padding:20px 26px">'
         + p(f"font-size:28px;font-weight:900;color:{CACHEC}", "캐시 (적어 둔 메모)")
         + p(f"margin-top:12px;font-family:{MONO};font-size:22px;line-height:1.6;color:{INK}", "아메리카노 4500<br>라떼 5000 (품절)<br>모카 5500 · 녹차 4800") + '</div>')
PX_, PY_, PW_, PH_ = 1484, 360, 340, 200
o.append(nbox(PX_, PY_, PW_, PH_, "파이썬 서버", PYC, "menus.json", None, fs=32))
o.append(arrow(GX + GW + 8, GY[0] + 55, NX - 8, GY[0] + 55, BRW, 1, 5, 20))
o.append(arrow(NX + NW + 8, PY_ + 60, PX_ - 8, PY_ + 60, FETC, 1, 5, 20))
o.append(arrow(PX_ - 8, PY_ + 140, NX + NW + 8, PY_ + 140, PYC, 2, 5, 20, dash=True))
o.append(label((NX + NW + PX_) / 2, PY_ + 22, "fetch · 3초", FETC, 1, 22))
o.append(label((NX + NW + PX_) / 2, PY_ + 180, "메뉴 4개", PYC, 2, 22))
o.append(svgpath("big-p1", f"M{GX + GW + 30},{GY[0] + 55} L{NX - 40},{GY[0] + 55} L{NX + NW / 2},{GY[0] + 55} L{NX + NW / 2},{PY_ + 60} L{PX_ - 60},{PY_ + 60}"))
o.append(dot(PX_ - 60, PY_ + 60, "손님 1", BRW, PATH(1, "big-p1", 1600), 18))
for k in (1, 2):
    y = GY[k] + 55
    o.append(arrow(GX + GW + 8, y, MX - 8, y, BRW, 3, 5, 20))
o.append(label(GX + GW + 150, GY[1] + 22, "0.2초", BRW, 3, 22))
o.append(label(GX + GW + 150, GY[2] + 22, "0.1초", BRW, 3, 22))
o.append(chip(96, 800, "빨라요: 3.2초 → 0.2초", BRW, fade(4), 30, False))
o.append(chip(560, 800, "파이썬 서버는 한 번만 물어요", PYC, fade(4), 30, False))
o.append(caption(890, "대신 메모가 옛 값일 수 있어요. 언제 버리고 새로 받을지도 정해야 해요(3파트)", 5, OLDC, 30))
W("big", o, "오늘의 큰 그림이에요. 손님 1이 메뉴 페이지를 열면 Next 서버가 파이썬 서버에 메뉴를 물어요. 여기까지는 6강과 같아요. 다른 점은 받은 메뉴를 Next 서버에 적어 둔다는 거예요. 이렇게 적어 둔 결과를 캐시라고 불러요. 손님 2와 손님 3이 오면 Next 서버는 파이썬 서버에 묻지 않고 적어 둔 메뉴로 바로 화면을 만들어요. 그래서 빨라지고, 파이썬 서버는 한 번만 일해요. 그 대신 메뉴가 바뀌어도 메모는 옛 값 그대로일 수 있어요. 그래서 언제 메모를 버리고 새로 받을지 정하는 법을 3파트에서 같이 봐요. 0.2초와 0.1초는 2파트에서 실제로 잰 값이에요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "getMenus 맨 첫 줄에 \"use cache\"; 한 줄을 더해요")
L99 = L("s99", "data/menus.ts", 7, 15)
H99 = tsx_lines(L99)


def ind(s):
    return len(s) - len(s.lstrip(" "))


A = [" " * ind(l) + tok(f"l{k}", h.lstrip()) if False else tok(f"l{k}", h) for k, (l, h) in enumerate(zip(L99, H99))]
B = A[:1] + ["  " + tok("new", f'<span{MARK(2)} style="background:rgba(15,124,134,.40);border-radius:6px">' + S("str", '"use cache"') + "</span>;")] + A[1:]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "6강 끝 모양: data/menus.ts의 getMenus", ' data-pdf="hide"'))
ca, ha, cya = code_card(96, 250, 1180, A, 25, ' id="m99"' + MORPH_FROM(), title="menus.ts", lang="TS", path="next-cafe › data › menus.ts")
o.append(ca)
cb, hb, cyb = code_card(96, 250, 1180, B, 25, MORPH(1, "m99"), title="menus.ts", lang="TS", path="next-cafe › data › menus.ts")
o.append(cb)
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{CACHEC};background:#F6F5F1;padding-right:600px", "오늘: 함수 몸통 맨 첫 줄에 한 줄", fade(1)))
o.append(tag(1310, cyb(1), "이 함수가 돌려준 값을 적어 둬요", CACHEC, 2, 28))
o.append(tag(1310, cyb(0), "async 함수에만 붙여요", NXS, 3, 26))
o.append(caption(250 + hb + 40, "page.tsx도 MenuCard도 그대로예요. getMenus 한 곳만 고쳐요", 3, INK, 30))
o.append(note(96, 250 + hb + 96, 1728, "따옴표 안의 글자는 Next에게 주는 지시예요(5강의 \"use client\"와 같은 모양). 함수 이름이나 변수가 아니에요.", SUB, 26, fade(4)))
o.append(why("안 쓰면 손님마다 파이썬 서버에 다시 묻고, 모두 3초씩 기다려요", 4))
W("min1", o, "6강에서 만든 data/menus.ts의 getMenus예요. 함수 몸통 맨 첫 줄에 따옴표로 감싼 use cache 한 줄을 더하고 세미콜론을 붙여요. 5강에서 본 use client처럼 Next에게 주는 지시예요. 이 함수가 돌려준 값을 적어 두었다가, 다음에 불리면 함수를 다시 실행하지 않고 적어 둔 값을 돌려줘요. use cache는 async 함수에만 붙일 수 있어요. getMenus는 6강에서 이미 async 함수였어요. page.tsx와 MenuCard는 한 줄도 바꾸지 않아요. create-next-app의 권장 설정에 Cache Components가 켜져 있어서 next.config.ts는 고칠 것이 없어요." + PRET)

o = [sec("min2")] + head(P2, "첫 손님만 기다리고, 다음 손님은 0.2초 만에 메뉴를 받아요")
o += three_visits("min", BRW)
pt2, pth2, ptl2 = pyterm(96, 660, 1728, ["min_v1", "min_v2", "min_v3"], 23, "cafe-server · 파이썬 서버 (연습용으로 3초 늦게 답해요)", fade(3))
o.append(pt2)
o.append(tag(1220, ptl2(0), "손님 1 때 한 번뿐이에요", PYC, 3, 28))
for _k in (1, 2):
    o.append(ring(4, COLX[_k] - 16, 244 + 56 + int(260 * 540 / 560) + 10, 400, 72, BRW))
o.append(caption(660 + pth2 + 40, "손님 2, 3은 Next 서버가 적어 둔 메뉴를 받았어요", 5, CACHEC, 32))
W("min2", o, "use cache를 더하고 개발 서버를 새로 켠 뒤 같은 실험을 했어요. 파이썬 서버는 여전히 3초 늦게 답해요. 손님 1은 6강처럼 3초 넘게 기다렸어요. 손님 2와 3은 0.6초에 찍은 화면에 이미 메뉴가 다 나와 있어요. 메뉴가 나오기까지 0.2초와 0.1초 걸렸어요. 파이썬 서버 터미널에는 손님 1 때 찍힌 한 줄만 있어요. 손님 2와 3 때는 Next 서버가 파이썬 서버에 묻지 않고 적어 둔 메뉴로 화면을 만들었다는 뜻이에요. 시간은 페이지를 연 때부터 첫 메뉴 카드가 보일 때까지를 Chromium에서 잰 값이에요." + SHOT + TERM)

o = [sec("min3")] + head(P2, "터미널의 Cache 표시는 적어 둔 값을 썼다는 뜻이에요")
v1 = dlines("min_v1")
rows = [("cmd", "npm run dev"), ("dim", "…")] + v1[:3] + [("dim", "…")] + dlines("min_v2") + dlines("min_v3")
dt, dth, dtl = dterm(96, 196, 1230, rows, 23)
o.append(dt)
o.append(box(1, 110, dtl(2) - 19, 330, 38, NXS, 4, 8))
o.append(tag(1360, dtl(2), "손님 1: 함수가 진짜로 돌았어요", NXS, 1, 26))
o.append(box(2, 110, dtl(6) - 19, 96, 38, CACHEC, 4, 8))
o.append(box(2, 110, dtl(8) - 19, 96, 38, CACHEC, 4, 8))
o.append(tag(1360, dtl(6), "손님 2: 적어 둔 값 · 40ms", CACHEC, 2, 26))
o.append(tag(1360, dtl(8), "손님 3: 적어 둔 값 · 54ms", CACHEC, 2, 26))
pt3, pth3, ptl3 = pyterm(96, 196 + dth + 30, 1230, ["min_v1", "min_v2", "min_v3"], 22, "cafe-server · 파이썬 서버", rise(3))
o.append(pt3)
o.append(tag(1360, ptl3(0), "진짜로 물었는지는 여기서 봐요", PYC, 3, 26))
o.append(note(96, 196 + dth + 30 + pth3 + 30, 1728, "Cache 표시가 붙은 줄은 함수가 다시 돈 게 아니라, 적어 둘 때 찍힌 로그를 개발 서버가 다시 보여 준 줄이에요.", SUB, 26, fade(4)))
W("min3", o, "npm run dev 터미널을 보면 차이를 알 수 있어요. 손님 1 때는 getMenus 안의 console.log가 그대로 찍혀요. 함수가 진짜로 돌아서 파이썬 서버에 물었다는 뜻이에요. 손님 2와 3 때는 같은 줄 앞에 회색 Cache 표시가 붙어 있어요. 함수는 돌지 않았고, 적어 둘 때 찍힌 로그를 개발 서버가 다시 보여 준 거예요. 손님 1 때도 Cache 줄이 몇 번 더 찍히는데, 개발 서버가 적어 둔 값을 화면에 쓰면서 로그를 다시 보여 준 줄이에요. 진짜로 물었는지 헷갈리면 파이썬 서버 터미널을 보면 돼요. 같은 줄이 몇 번 더 찍힌 곳은 …로 줄였어요." + TERM)

o = [sec("min4")] + head(P2, "그런데 사장님이 가격을 바꿔도 화면에는 옛 가격이 남아요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{PYC}", "① 파이썬 서버의 menus.json을 고쳐요"))
jc, jh, jl = code_card(96, 250, 820, [S("punc", "["), "  { " + S("str", '"id"') + ": " + S("num", "1") + ", " + S("str", '"name"') + ": " + S("str", '"아메리카노"') + ",",
                                      "    " + S("str", '"price"') + ": " + f'<span{MARK(1)} style="background:rgba(178,106,0,.35);border-radius:6px">' + S("num", "4300") + "</span>, " + S("str", '"soldOut"') + ": " + S("kw", "false") + " },", "  …", S("punc", "]")], 24, title="menus.json", lang="{ }", path="cafe-server › api")
o.append(jc)
o.append(tag(96, 250 + jh + 40, "4500 → 4300으로 고치고 저장", FETC, 1, 26, lead=False))
pt4, pth4, ptl4 = pyterm(96, 250 + jh + 90, 820, ["min_v1"], 18, "cafe-server · 파이썬 서버", fade(3))
o.append(pt4)
o.append(tag(96, 250 + jh + 90 + pth4 + 40, "손님 1 때의 줄 하나뿐, 새로 물은 줄이 없어요", PYC, 3, 26, lead=False))
o.append(p(f"position:absolute;left:1000px;top:196px;font-size:30px;font-weight:900;color:{BRW}", "② 메뉴 페이지를 새로고침", rise(2)))
bo = Browser(1000, 250, 824, "min_old", h_css=330)
o.append(at(bo.html(), rise(2)))
_r = bo.rect(pr("min_old", "4500원"), 0)
o.append(ring(2, _r[0] - 14, _r[1] - 8, 150, _r[3] + 16, OLDC))
o.append(caption(820, "적어 둔 메모를 계속 보여 줘요. 언제 버리고 새로 받을지 정해야 해요", 4, OLDC, 32))
o.append(note(96, 890, 1728, "이 메모는 손님이 아니라 Next 서버가 들고 있어서, 손님이 F5를 눌러도 그대로예요. 3파트에서 버리는 방법을 봐요.", SUB, 26, fade(5)))
W("min4", o, "빨라졌지만 새 문제가 생겨요. 사장님이 파이썬 서버의 menus.json에서 아메리카노를 4300원으로 바꿨어요. 6강에서는 새로고침만 하면 4300원이 나왔어요. 이번에는 새로고침해도 4500원 그대로예요. 파이썬 서버 터미널에도 새 줄이 없어요. Next 서버가 적어 둔 메모를 계속 보여 주고 있어서예요. 메모는 Next 서버가 들고 있으니 손님이 F5를 눌러도 소용없어요. 그래서 메모를 언제 버리고 새로 받을지 정해야 해요. 3파트에서 기간으로 정하는 방법과, 바뀌었을 때 바로 알리는 방법을 차례로 봐요." + SHOT + TERM)

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("p3where")] + head(P3, "\"use cache\"는 함수에도, 컴포넌트에도 붙여요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{FETC}", "데이터를 받는 함수"))
ew1 = ed("min", "data/menus.ts", left=96, top=250, w=860, fs=24, a=7, b=11, min_fs=24)
o.append(ew1.html())
o.append(ew1.boxw(1, ew1.find('"use cache"'), '"use cache"', CACHEC))
o.append(tag(96, ew1.top + ew1.h + 40, "돌려준 메뉴 배열을 적어 둬요", CACHEC, 1, 26, lead=False))
o.append(p(f"position:absolute;left:1020px;top:196px;font-size:30px;font-weight:900;color:{NXS}", "async 서버 컴포넌트", rise(2)))
ew2 = ed("notice", "components/Notice.tsx", left=1020, top=250, w=804, fs=23, a=2, b=9, min_fs=23)
o.append(at(ew2.html(), rise(2)))
o.append(ew2.boxw(2, ew2.find('"use cache"'), '"use cache"', CACHEC))
o.append(ew2.tint(3, ew2.find("cacheLife"), 2, GRAY, 0.30))
o.append(tag(1020, ew2.top + ew2.h + 40, "그린 화면(JSX)을 적어 둬요 · 회색 두 줄은 다음 장부터", NXS, 2, 24, lead=False))
RY = 700
RULES = [("맨 첫 줄", "함수 몸통 맨 위에 적어요"), ("async", "async 함수와 컴포넌트에만 붙여요"), ("파일 맨 위", "그 파일이 내보내는 함수 모두에 붙은 것과 같아요")]
for k, (a_, b_) in enumerate(RULES):
    x = 96 + k * 584
    o.append(card(x, RY, 560, 150, p(f"font-size:28px;font-weight:900;color:{CACHEC}", e(a_)) + p(f"margin-top:8px;font-size:24px;line-height:1.45;color:{INK}", e(b_)), 4 if k < 2 else 5))
W("p3where", o, "use cache를 붙이는 자리는 두 가지예요. 하나는 오늘처럼 데이터를 받는 함수예요. getMenus가 돌려준 메뉴 배열을 적어 둬요. 다른 하나는 async 서버 컴포넌트예요. 6파트에서 만들 공지 컴포넌트처럼 컴포넌트 안에서 fetch하면, 그린 화면 조각을 통째로 적어 둬요. 회색 두 줄 cacheLife와 cacheTag는 다음 장부터 봐요. 규칙은 세 가지예요. 함수 몸통 맨 첫 줄에 적고, async 함수와 컴포넌트에만 붙여요. 파일 맨 위에 적으면 그 파일이 내보내는 함수 모두에 붙인 것과 같아요. 오늘은 한 함수씩 붙여요." + PRET)

o = [sec("p3life")] + head(P3, "cacheLife로 메모를 얼마 동안 쓸지 정해요")
ei = ed("life", "data/menus.ts", left=96, top=196, w=820, fs=21, a=0, b=1)
o.append(ei.html())
el = ed("life", "data/menus.ts", left=96, top=196 + ei.h + 20, w=820, fs=21, a=9, b=13)
o.append(el.html())
o.append(el.boxw(1, el.find("cacheLife"), 'cacheLife("minutes")', CACHEC))
o.append(ei.under(1, 0, "cacheLife", CACHEC))
TL = [("이름", "새로 받기 시작", "다 버리기"), ("seconds", "1초", "1분"), ("minutes", "1분", "1시간"), ("hours", "1시간", "1일"), ("days", "1일", "1주"),
      ("weeks", "1주", "30일"), ("max", "30일", "1년"), ("안 적으면", "15분", "버리지 않아요")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TL):
    hd = k == 0
    hlc = {2: CACHEC, 3: CACHEC, 4: CACHEC}.get(k)
    bg = "background:#EFEDE7;" if hd else ""
    mk = MARK(2) if k == 2 else (MARK(4) if k in (3, 4) else "")
    rows_.append(f'<div style="height:{64 if hd else 72}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{bg}">'
                 + f'<p{mk} style="width:250px;padding-left:20px;font-family:{SANS if k in (0, 7) else MONO};font-size:26px;font-weight:{900 if hd or hlc else 400};color:{(hlc if hlc else INK)}">{e(a_)}</p>'
                 + p(f"width:290px;font-size:26px;font-weight:{900 if hd else 400};color:{SUB if hd else INK}", e(b_))
                 + p(f"flex:1;font-size:26px;font-weight:{900 if hd else 400};color:{SUB if hd else INK}", e(c_)) + '</div>')
o.append(f'<div{rise(1)} style="position:absolute;left:980px;top:196px;width:844px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(card(96, 196 + ei.h + 20 + el.h + 40, 820, 190, p(f"font-size:26px;line-height:1.55;color:{INK}", f'<b style="color:{CACHEC}">새로 받기 시작</b>이 지나면 옛 값을 주며 뒤에서 새로 받아요<br><b style="color:{OLDC}">다 버리기</b>까지 아무도 안 오면 버리고, 다음 손님은 기다려요'), 3))
o.append(note(980, 830, 844, "공지와 메뉴처럼 하루에 몇 번 바뀌는 데이터는 hours나 days가 맞아요.", SUB, 26, fade(4)))
o.append(why("안 적으면 15분짜리 기본값이 쓰여요. 바뀌는 빠르기에 맞춰 직접 골라요", 5))
W("p3life", o, "use cache 아래에 cacheLife를 적으면 메모를 얼마 동안 쓸지 정해요. cacheLife는 next/cache에서 import해요. 괄호 안에는 미리 정해진 이름을 넣어요. 표의 가운데 칸은 새로 받기 시작하는 시간이에요. 이 시간이 지나면 다음 손님에게는 옛 값을 바로 주고, 그사이 Next가 뒤에서 새로 받아 메모를 바꿔요. 오른쪽 칸은 다 버리는 시간이에요. 그동안 아무도 오지 않으면 메모를 버리고, 다음 손님은 새로 받을 때까지 기다려요. 다음 장에서 minutes로 실제로 1분을 기다려 봐요. cacheLife를 안 적으면 15분짜리 기본값이 쓰여요. 공식 문서는 use cache를 쓸 때마다 cacheLife를 직접 적으라고 권해요. 표에서 뺀 stale 값은 손님 브라우저가 받은 화면을 들고 있는 시간이에요. hours는 5분이고, 교안의 실습에서 확인해요. 값은 Next.js 16.5.1 공식 문서의 cacheLife 표예요." + PRET)

# timeline of the real minutes run
o = [sec("p3timeline")] + head(P3, "minutes로 1분을 기다려 봤어요: 1분 뒤 첫 손님이 새로 받기를 부탁해요")
AX_Y = 560


def tx(t):
    return 250 + t * 540 / 14 if t <= 14 else 960 + (t - 55) * 800 / 18


o.append(f'<div{WIPE(1)} style="position:absolute;left:180px;top:{AX_Y - 3}px;width:{tx(14) - 160:.0f}px;height:6px;border-radius:3px;background:#B9B4A8"></div>')
o.append(f'<div{WIPE(1)} style="position:absolute;left:{tx(55) - 40:.0f}px;top:{AX_Y - 3}px;width:{tx(73.5) - tx(55) + 40:.0f}px;height:6px;border-radius:3px;background:#B9B4A8"></div>')
o.append(p(f"position:absolute;left:{tx(14) + 30:.0f}px;top:{AX_Y - 22}px;font-size:30px;font-weight:900;color:#B9B4A8", "· · ·"))
for t in (0, 10, 60, 70):
    o.append(p(f"position:absolute;left:{tx(t) - 40:.0f}px;top:{AX_Y + 14}px;width:80px;text-align:center;font-family:{MONO};font-size:20px;color:{SUB}", f"{t}초"))
EV = [("life_v0", "손님 A", None), ("life_v1", "손님 B", 1), ("life_v2", "손님 C", 3), ("life_v3", "손님 D", 4)]
for sh, who, od in EV:
    t = SH[sh]["t"]
    x = tx(t)
    price = next(q["text"] for q in dom(sh)["p"] if q["text"].endswith("원"))
    new = price == "4300원"
    old = (not new) and t > 3.5
    col = BRW if new else (OLDC if old else BRW)
    at_ = fade(od) if od else ""
    o.append(f'<div{at_} style="position:absolute;left:{x - 2:.0f}px;top:{AX_Y - 120}px;width:4px;height:120px;background:{col}"></div>')
    o.append(f'<div{at_} style="position:absolute;left:{x - 95:.0f}px;top:{AX_Y - 330}px;width:190px;height:200px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {col};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
             + p(f"font-size:24px;font-weight:900;color:{BRW}", who) + p(f"font-family:{MONO};font-size:20px;color:{SUB}", f"{t:.1f}초")
             + p(f"font-size:34px;font-weight:900;color:{col}", price) + p(f"font-size:20px;color:{SUB}", "옛 값" if old else ("새 값" if new else "처음 받음")) + '</div>')
# owner's edit
te = 3.5
o.append(f'<div{fade(1)} style="position:absolute;left:{tx(te) - 2:.0f}px;top:{AX_Y}px;width:4px;height:70px;background:{FETC}"></div>')
o.append(p(f"position:absolute;left:{tx(te) - 20:.0f}px;top:{AX_Y + 76}px;font-size:24px;font-weight:700;color:{FETC};white-space:nowrap", "3.5초: 사장님이 4300으로 고침", fade(1)))
# one minute line
o.append(f'<div{fade(2)} style="position:absolute;left:{tx(60) - 2:.0f}px;top:{AX_Y - 340}px;width:0;height:420px;border-left:4px dashed {CACHEC}"></div>')
o.append(p(f"position:absolute;left:{tx(60) - 314:.0f}px;top:{AX_Y - 345}px;width:300px;text-align:right;font-size:24px;font-weight:700;color:{CACHEC};white-space:nowrap", "1분: 새로 받기 시작", fade(2)))
# python asks
for sh, od in (("life_v0", None), ("life_v2", 3)):
    x = tx(SH[sh]["t"])
    o.append(dot(x, AX_Y + 150, "파이썬에 물음", PYC, fade(od) if od else "", 20))
o.append(p(f"position:absolute;left:{tx(66.5) - 160:.0f}px;top:{AX_Y + 182}px;width:320px;text-align:center;font-size:22px;color:{PYC}", "손님 C에게 옛 값을 준 뒤 뒤에서", fade(3)))
o.append(caption(850, "기간이 지나도 손님을 세워 두지 않아요. 옛 값을 먼저 주고 뒤에서 새로 받아요", 5, INK, 30))
W("p3timeline", o, "cacheLife를 minutes로 두고 실제로 1분을 기다려 봤어요. 0초에 손님 A가 오면 Next가 파이썬 서버에 물어 4500원을 적어 둬요. 3.5초에 사장님이 4300원으로 고쳤어요. 11.5초에 온 손님 B는 적어 둔 4500원을 받아요. minutes는 1분이 지나면 새로 받기 시작해요. 1분이 지난 66.5초에 손님 C가 오면, Next는 손님 C에게 옛 값 4500원을 바로 주고 그 뒤에 파이썬 서버에 다시 물어요. 71초에 온 손님 D부터 4300원을 받아요. 이렇게 기간이 지나도 손님을 기다리게 하지 않고, 한 명에게는 옛 값을 주면서 뒤에서 새로 받아요. 시각은 실제로 돌린 기록이고, 15초부터 55초 사이는 아무 일이 없어서 줄였어요." + SHOT + TERM)

o = [sec("p3tag")] + head(P3, "cacheTag로 메모에 태그를 달고, 바뀌면 revalidateTag로 버려요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{CACHEC}", "① 메모에 태그 달기"))
et = ed("tagmax", "data/menus.ts", left=96, top=250, w=860, fs=21, a=9, b=14)
o.append(et.html())
o.append(et.boxw(1, et.find("cacheTag"), '"menus"', REVC))
o.append(tag(96, et.top + et.h + 36, 'import { cacheLife, cacheTag } from "next/cache";', SUB, None, 20, lead=False, mono=True))
o.append(p(f"position:absolute;left:1020px;top:196px;font-size:30px;font-weight:900;color:{REVC}", "② 바뀌면 태그로 버리는 주소 만들기", rise(2)))
er_ = ed("tagmax", "app/api/revalidate/menus/route.ts", left=1020, top=250, w=804, fs=21)
o.append(at(er_.html(), rise(2)))
o.append(er_.boxw(3, er_.find("revalidateTag("), '"menus"', REVC))
o.append(arrow(et.left + et.w + 6, et.cy(et.find("cacheTag")), 1012, er_.cy(er_.find("revalidateTag(")), REVC, 3, 4, 16, dash=True))
o.append(p(f"position:absolute;left:96px;top:{et.top + et.h + 90}px;font-size:30px;font-weight:900;color:{BRW}", "③ 사장님이 메뉴를 고친 뒤 이 주소를 열어요", rise(4)))
bh = Browser(96, et.top + et.h + 140, 860, "tagmax_hit", url="localhost:3000/api/revalidate/menus", h_css=60)
o.append(at(bh.html(), rise(4)))
o.append(note(1020, er_.top + er_.h + 40, 804, "app/api/revalidate/menus 폴더의 route.ts예요. 6강에서 맛본 Route Handler라서 브라우저로 열 수 있어요.", SUB, 25, fade(2)))
o.append(card(1020, 700, 804, 150, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK}", '"menus" 태그가 달린 메모를 모두 버려요')
         + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB}", "/menu, /menu/3, /kiosk가 같은 getMenus를 쓰니 한 번에 새로 받아요"), 5, REVC))
o.append(why("기간만 정하면 바뀐 순간을 몰라요. 바꾼 쪽이 주소를 열어 바로 알려요", 5))
W("p3tag", o, "기간만으로는 메뉴가 바뀐 순간을 알 수 없어요. 그래서 메모에 태그를 달아 두고, 바뀌었을 때 그 태그의 메모를 버리게 해요. getMenus에 cacheTag를 적고 이름 menus를 붙여요. 이름은 내가 정하는 글자예요. 버리는 쪽은 6강에서 맛본 Route Handler로 만들어요. app/api/revalidate/menus 폴더에 route.ts를 두고, GET 함수에서 revalidateTag에 같은 이름 menus를 넣어요. 사장님이 menus.json을 고친 뒤 브라우저로 이 주소를 열면 revalidated true가 나오고, menus 태그를 단 메모가 버려져요. 메뉴 목록, 메뉴 상세, 키오스크가 모두 getMenus를 쓰니 한 번에 새로 받아요. revalidateTag는 Route Handler나 Server Action에서만 부를 수 있어요. 이 주소는 로그인도 비밀 값도 확인하지 않아서 누구나 부를 수 있어요. 연습할 때는 괜찮지만, 손님을 받는 사이트로 올리기 전에는 주소를 지우거나 비밀 값을 확인한 요청만 받게 고쳐야 해요." + PRET + SHOT)

o = [sec("p3maxnow")] + head(P3, "두 번째 칸: \"max\"는 한 번 옛 값을 주고, { expire: 0 }은 바로 새로 받아요")


def flow_row(y, code_line, color, steps, od):
    out = [f'<div{rise(od)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:340px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}"></div>',
           p(f"position:absolute;left:126px;top:{y + 22}px;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:nowrap", light(code_line), rise(od))]
    x = 126
    for k, (title, shot, sub, col) in enumerate(steps):
        w_ = 470
        out.append(p(f"position:absolute;left:{x}px;top:{y + 86}px;font-size:24px;font-weight:900;color:{col}", e(title), rise(od)))
        if shot:
            h_, hh = price_card(x, y + 126, 400, shot, rise(od))
            out.append(h_)
        else:
            out.append(chip(x, y + 150, "/api/revalidate/menus", REVC, rise(od), 20))
        out.append(p(f"position:absolute;left:{x}px;top:{y + 270}px;width:{w_ - 50}px;font-size:22px;line-height:1.4;color:{SUB}", e(sub), rise(od)))
        if k < len(steps) - 1:
            out.append(arrow(x + w_ - 54, y + 190, x + w_ - 14, y + 190, GRAY, od, 4, 14))
        x += w_
    return out


o += flow_row(196, 'revalidateTag("menus", "max");', REVC,
              [("주소를 열어요", None, "메모에 '옛 값' 표시만 해요", REVC), ("다음 손님", "tagmax_v2", "옛 값 4500원을 바로 받고, 뒤에서 파이썬에 물어요", OLDC), ("그다음 손님", "tagmax_v3", "새 값 4300원", BRW)], 1)
o += flow_row(566, 'revalidateTag("menus", { expire: 0 });', REVC,
              [("주소를 열어요", None, "메모를 바로 버려요", REVC), ("다음 손님", "tagnow_v1", "파이썬에 물어 새 값 4300원을 받아요", BRW)], 2)
o.append(card(1460, 580, 334, 330, p(f"font-size:24px;font-weight:900;color:{REVC}", "언제 무엇을")
         + p(f"margin-top:10px;font-size:23px;line-height:1.55;color:{INK}", '<b>"max"</b><br>공지, 소개처럼<br>조금 늦어도 될 때<br><b>{ expire: 0 }</b><br>품절, 가격처럼<br>바로 보여야 할 때'), 3, REVC))
o.append(caption(930, "\"max\"는 공식 문서가 권하는 기본이에요. 바로 보여야 할 때만 { expire: 0 }을 써요", 4, INK, 28))
W("p3maxnow", o, "revalidateTag의 두 번째 칸은 버리는 방법이에요. 위는 max예요. 주소를 열면 메모에 옛 값이라는 표시만 해요. 다음 손님은 옛 값 4500원을 바로 받고, 그 뒤에 Next가 파이썬 서버에 물어요. 그다음 손님부터 4300원이에요. 앞 장의 minutes에서 1분이 지났을 때와 같은 방식이에요. 아래는 expire 0이에요. 메모를 바로 버려서 다음 손님 때 파이썬 서버에 물어 4300원을 줘요. 그 손님은 파이썬 서버가 답할 때까지 기다려요. 공식 문서는 max를 권해요. 품절이나 가격처럼 다음 손님부터 바로 새 값이어야 할 때만 expire 0을 써요. 카드 그림은 실제 메뉴 페이지에서 아메리카노 카드만 잘라 낸 거예요." + SHOT)

o = [sec("p3path")] + head(P3, "revalidatePath는 그 주소의 메모를 모두, revalidateTag는 그 태그만 버려요")
for k, (st, f, shot, ttl, sub, od) in enumerate([("notice", "app/api/revalidate/path/route.ts", "path_v", "주소로 버리기", "/menu에서 쓴 메모를 모두: 메뉴와 공지", None),
                                                 ("notice", "app/api/revalidate/menus/route.ts", "tag_v", "태그로 버리기", "menus 태그만: 공지 메모는 그대로", 2)]):
    x = 96 + k * 884
    a_ = rise(od) if od else ""
    o.append(p(f"position:absolute;left:{x}px;top:196px;font-size:30px;font-weight:900;color:{REVC}", ttl, a_))
    ex_ = ed(st, f, left=x, top=250, w=844, fs=21)
    o.append(at(ex_.html(), a_) if od else ex_.html())
    w_ = "revalidatePath" if k == 0 else "revalidateTag"
    o.append(ex_.under(1 if k == 0 else 2, ex_.find(w_), w_, REVC))
    tt, tth, ttl_ = pyterm(x, 250 + ex_.h + 30, 844, [shot], 18, "cafe-server · 다음 손님이 왔을 때", fade(1 if k == 0 else 3))
    o.append(tt)
    o.append(tag(x, 250 + ex_.h + 30 + tth + 40, sub, PYC, 1 if k == 0 else 3, 26, lead=False))
o.append(caption(820, "여러 페이지가 같이 쓰는 데이터는 태그로 버리는 편이 정확해요", 4, INK, 30))
o.append(note(96, 880, 1728, "메뉴는 /menu, /menu/3, /kiosk가 같이 써요. 주소로 버리면 세 주소를 다 적어야 하고, 메뉴와 상관없는 공지까지 새로 받아요.", SUB, 26, fade(4)))
W("p3path", o, "태그 대신 주소로 버리는 revalidatePath도 있어요. 6파트에서 만들 공지까지 붙인 메뉴 페이지로 비교했어요. 왼쪽처럼 revalidatePath에 /menu를 넣으면, /menu를 그릴 때 쓴 메모를 모두 버려요. 다음 손님 때 파이썬 서버에 메뉴와 공지를 둘 다 물었어요. 오른쪽처럼 revalidateTag에 menus를 넣으면 menus 태그를 단 메뉴 메모만 버려요. 다음 손님 때 메뉴만 새로 묻고 공지는 적어 둔 것을 그대로 써요. 메뉴는 목록, 상세, 키오스크가 같이 쓰니 주소로 버리면 주소 셋을 다 적어야 해요. 그래서 여러 페이지가 같이 쓰는 데이터는 태그로 버리는 편이 정확해요." + PRET + TERM)

o = [sec("p3none")] + head(P3, "모든 데이터를 적어 두지는 않아요")
TN = [("데이터", "바뀌는 빠르기", "손님마다 다른가", "이렇게 해요"),
      ("메뉴, 공지", "하루에 몇 번", "모두 같아요", "\"use cache\" + 태그로 버리기"),
      ("주문 대기 번호", "몇 초마다", "모두 같아요", "적지 않고 6강처럼 매번 fetch"),
      ("장바구니", "누를 때마다", "손님마다 달라요", "브라우저에 (React 9강 state, React 12강 localStorage)")]
rows_ = []
for k, row in enumerate(TN):
    hd = k == 0
    col = [CACHEC, FETC, BRW][k - 1] if not hd else SUB
    rows_.append(f'<div style="height:{76 if hd else 130}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:#EFEDE7;" if hd else ""}">'
                 + p(f"width:340px;padding-left:24px;font-size:30px;font-weight:900;color:{INK if not hd else SUB}", e(row[0]))
                 + p(f"width:300px;font-size:28px;font-weight:{900 if hd else 400};color:{SUB if hd else INK}", e(row[1]))
                 + p(f"width:340px;font-size:28px;font-weight:{900 if hd else 400};color:{SUB if hd else INK}", e(row[2]))
                 + p(f"flex:1;font-size:28px;font-weight:{900 if hd else 700};color:{col}", e(row[3])) + '</div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:210px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(caption(720, "\"use cache\"는 모든 손님이 같은 값을 받아도 되는 데이터에 붙여요", 2, CACHEC, 32))
o.append(note(96, 790, 1728, "Next 서버의 메모는 모든 손님이 같이 봐요. 손님마다 다른 값을 적어 두면 다른 손님에게 보일 수 있어요.<br>안 붙인 fetch는 6강처럼 매번 새로 물어요. 그게 Next 16의 기본이에요.", SUB, 26, fade(3)))
W("p3none", o, "모든 데이터를 적어 두지는 않아요. 메뉴와 공지는 하루에 몇 번 바뀌고 모든 손님에게 같아서 use cache와 태그가 잘 맞아요. 주문 대기 번호처럼 몇 초마다 바뀌는 값은 적어 둘 이유가 없어요. 6강처럼 매번 받아요. 장바구니처럼 손님마다 다른 값은 Next 서버의 메모에 두면 안 돼요. 메모는 모든 손님이 같이 보기 때문이에요. React 9강의 state나 React 12강의 localStorage처럼 브라우저에 둬요. use cache를 안 붙인 fetch는 6강처럼 매번 새로 물어요. Next 16은 그게 기본이고, 적어 둘 곳만 골라서 붙여요.")
