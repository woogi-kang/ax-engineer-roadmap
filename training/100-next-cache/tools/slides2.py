# Slides of deck 100, part 4 to the end. Run through gen.py after slides.py.

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "6강의 그냥 fetch, \"use cache\", 태그까지 단 모양을 비교해요")
T1 = [(" ", "6강 (그냥 fetch)", "\"use cache\"만", "+ cacheTag, revalidateTag"),
      ("파이썬에 묻는 때", "손님마다", "처음 한 번, 기간이 지나면", "처음 한 번, 기간이 지나거나 주소를 열면"),
      ("손님 2가 기다린 시간", sec_s(SH["s99_v2"]["firstCard"]), sec_s(SH["min_v2"]["firstCard"]), sec_s(SH["min_v2"]["firstCard"])),
      ("사장님이 가격을 고치면", "다음 새로고침에 새 값", "기간이 지날 때까지 옛 값", "주소를 열면 새 값"),
      ("고치는 곳", "그대로", "getMenus에 한 줄", "+ 태그 한 줄, route.ts 하나")]
COLS = [(400, SUB), (380, GRAY), (420, CACHEC), (528, REVC)]
rows_ = []
for k, row in enumerate(T1):
    hd = k == 0
    cells = ""
    for j, (txt, (w_, c)) in enumerate(zip(row, COLS)):
        fw = 900 if (hd or j == 0) else 700
        col = (c if hd else (INK if j == 0 else c))
        cells += p(f"width:{w_}px;flex:none;box-sizing:border-box;padding:0 18px;font-size:{28 if not hd else 27}px;font-weight:{fw};line-height:1.35;color:{col};word-break:keep-all", e(txt) if txt.strip() else "&#160;")
    rows_.append(f'<div style="height:{80 if hd else 130}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:#EFEDE7;" if hd else ""}">' + cells + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:210px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(caption(860, "빠르기는 \"use cache\"가, 새 값을 바로 보여 주는 일은 태그가 맡아요", 2, INK, 32))
W("cmp1", o, "세 모양을 한 표로 비교해요. 6강의 그냥 fetch는 손님마다 파이썬 서버에 물어요. 늘 새 값이지만 3초 서버라면 모든 손님이 3초를 기다려요. use cache만 붙이면 처음 한 번만 물어서 손님 2부터 0.2초예요. 대신 가격을 고쳐도 기간이 지날 때까지 옛 값이에요. 태그까지 달면 빠르기는 그대로이고, 사장님이 주소를 열면 바로 새 값이 나와요. 기다린 시간은 2파트에서 실제로 잰 값이에요.")

o = [sec("cmp2")] + head(P4, "localStorage도 적어 두기예요. 다른 점은 어디에 두고 누가 보느냐예요")
for k, (ttl, col, items, od) in enumerate([("React 12강 localStorage", BRW, [("어디에", "손님 브라우저의 서랍"), ("누가 보나요", "그 손님만"), ("무엇을", "장바구니"), ("언제 없어지나요", "removeItem, 비우기 버튼"), ("F5를 누르면", "남아요")], None),
                                          ("7강 Next 캐시", CACHEC, [("어디에", "Next 서버"), ("누가 보나요", "모든 손님이 같이"), ("무엇을", "메뉴, 공지"), ("언제 없어지나요", "cacheLife 기간, revalidateTag"), ("F5를 누르면", "남아요 (2파트 끝 장면)")], 1)]):
    x = 96 + k * 884
    a_ = rise(od) if od else ""
    inner = p(f"font-size:34px;font-weight:900;color:{col}", e(ttl))
    for a2, b2 in items:
        inner += (f'<div style="margin-top:18px;padding-top:16px;border-top:2px solid {LINE};display:flex;flex-direction:row">'
                  + p(f"width:250px;flex:none;font-size:26px;color:{SUB}", e(a2)) + p(f"flex:1;font-size:28px;font-weight:700;color:{INK}", e(b2)) + '</div>')
    o.append(f'<div{a_} style="position:absolute;left:{x}px;top:210px;width:844px;height:600px;box-sizing:border-box;padding:32px 40px;border-radius:18px;background:#FFFFFF;border:4px solid {col}">{inner}</div>')
o.append(caption(860, "손님마다 다른 값은 브라우저에, 모두 같은 값은 Next 서버에 적어 둬요", 2, INK, 32))
W("cmp2", o, "React 12강에서 장바구니를 localStorage에 넣은 것도 적어 두기예요. 차이는 어디에 두고 누가 보느냐예요. localStorage는 손님 브라우저 안의 서랍이라 그 손님만 봐요. 그래서 장바구니처럼 손님마다 다른 값을 둬요. Next 캐시는 Next 서버에 있어서 모든 손님이 같은 메모를 봐요. 그래서 메뉴와 공지처럼 모두에게 같은 값을 둬요. 둘 다 F5를 눌러도 남아요. 2파트 끝에서 새로고침해도 옛 가격이 남은 까닭이 이거예요.")

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
o = [sec("er1")] + head(P5, "\"use cache\" 없이 cacheLife만 적으면 Runtime Error가 나요")
e1 = ed("e_life", "data/menus.ts", left=96, top=196, w=860, fs=21, a=9, b=13)
o.append(e1.html())
o.append(e1.boxw(1, e1.find("cacheLife"), 'cacheLife("hours")', ERRC))
oh, ohh, osc = ovl(1000, 196, 824, "e_life-overlay", rise(2))
o.append(oh)
o.append(underline(2, 1000 + 46 * osc, 1000 + 1040 * osc, 196 + (MSG_Y - 193 + 70) * osc, ERRC, 5))
o.append(card(96, 196 + e1.h + 40, 860, 160, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK}", "cacheLife와 cacheTag는<br>\"use cache\" 함수 안에서만 쓸 수 있어요"), 3, ERRC))
ef = ed("final", "data/menus.ts", left=96, top=196 + e1.h + 240, w=860, fs=21, a=9, b=13)
o.append(at(ef.html(), rise(4)))
o.append(ef.tint(4, ef.find('"use cache"'), 1, CACHEC, 0.35))
o.append(tag(96, ef.top + ef.h + 36, "고치기: 맨 첫 줄에 \"use cache\";", CACHEC, 4, 26, lead=False))
W("er1", o, "use cache를 빠뜨리고 cacheLife와 cacheTag만 적으면 메뉴 페이지에 Runtime Error 창이 떠요. cacheLife는 use cache 함수 안에서만 부를 수 있다는 메시지예요. cacheLife와 cacheTag는 적어 두는 메모에 붙이는 설정이라, 적어 두지 않는 함수에서는 붙일 곳이 없어요. 함수 맨 첫 줄에 use cache를 넣으면 고쳐져요. 오류 창 뒤의 손님 화면에는 4강의 error.tsx가 떠 있어요." + PRET + OVL)

o = [sec("er2")] + head(P5, "\"use cache\"를 다른 줄 아래에 적으면 Prettier가 괄호로 감싸요")
src_lines = [l.replace('("use cache");', '"use cache";') for l in L("e_first", "data/menus.ts", 9, 13)]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{GRAY}", "친 그대로 (저장 전)"))
e2a = Ed(96, 244, 860, src_lines, fname="menus.ts", fs=21, start=10, path="next-cafe › data › menus.ts", unsaved=True)
o.append(e2a.html())
o.append(e2a.boxw(1, 2, '"use cache"', OLDC))
o.append(p(f"position:absolute;left:96px;top:{244 + e2a.h + 30}px;font-size:28px;font-weight:900;color:{ERRC}", "저장하면 (Prettier)", rise(2)))
e2b = ed("e_first", "data/menus.ts", left=96, top=244 + e2a.h + 78, w=860, fs=21, a=9, b=13)
o.append(at(e2b.html(), rise(2)))
o.append(e2b.boxw(2, 2, '("use cache")', ERRC))
oh2, ohh2, osc2 = ovl(1060, 196, 764, "e_first-overlay", rise(3))
o.append(oh2)
o.append(underline(3, 1060 + 46 * osc2, 1060 + 1000 * osc2, 196 + (MSG_Y - 193 + 84) * osc2, ERRC, 5))
o.append(card(96, 244 + e2a.h + 78 + e2b.h + 40, 860, 150, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK}", "아래에 있으면 지시가 아니라 그냥 글자예요<br>고치기: console.log 위, 맨 첫 줄로 올려요"), 4, ERRC))
W("er2", o, "use cache를 console.log 아래에 적었어요. 맨 첫 줄이 아니면 지시가 아니라 아무 일도 안 하는 글자 한 줄이 돼요. 저장하면 Prettier가 이런 줄을 괄호로 감싸요. 그러면 Next가 Build Error를 띄워요. use cache 지시는 함수 몸통 맨 위에 있어야 하고 괄호로 감쌀 수 없다는 메시지예요. 괄호를 지우고 맨 첫 줄로 올리면 고쳐져요. 5강에서 use client를 import 아래에 적었을 때와 같은 함정이에요. 저장 전 화면은 수강생이 친 모양을 그대로 그린 것이고, 저장 후는 Prettier가 실제로 바꾼 파일이에요." + PRET + OVL)

o = [sec("er3")] + head(P5, "revalidateTag의 함정 둘: 다른 태그 이름, 빠진 두 번째 칸")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{ERRC}", "태그 이름이 다르면 조용히 아무 일도 안 해요"))
e3 = ed("e_typo", "app/api/revalidate/menus/route.ts", left=96, top=250, w=860, fs=21)
o.append(e3.html())
o.append(e3.boxw(1, e3.find("revalidateTag("), '"menu"', ERRC))
bt = Browser(96, 250 + e3.h + 30, 860, "e_typo_hit", url="localhost:3000/api/revalidate/menus", h_css=48)
o.append(at(bt.html(), rise(2)))
pc, pch = price_card(96, 250 + e3.h + 30 + bt.h + 24, 400, "e_typo_v1", rise(2))
o.append(pc)
o.append(p(f"position:absolute;left:530px;top:{250 + e3.h + 30 + bt.h + 30}px;width:426px;font-size:24px;line-height:1.5;color:{INK}", "오류 없이 revalidated: true<br>그런데 가격은 4500원 그대로,<br>파이썬 서버에 새 줄도 없어요", rise(2)))
o.append(tag(96, 250 + e3.h + 30 + bt.h + 24 + pch + 40, "고치기: cacheTag(\"menus\")와 같은 글자로", CACHEC, 2, 24, lead=False))
o.append(p(f"position:absolute;left:1020px;top:196px;font-size:30px;font-weight:900;color:{ERRC}", "두 번째 칸을 빼면 TS2554", rise(3)))
e4 = ed("e_onearg", "app/api/revalidate/menus/route.ts", left=1020, top=250, w=804, fs=21, squig={3: "revalidateTag"})
o.append(at(e4.html(), rise(3)))
msg4 = re.match(r".*error TS\d+: (.*)", ST["e_onearg"]["tsc"].strip()).group(1)
x4, y4, w4, h4 = e4.word(3, "revalidateTag")
o.append(hover(x4 - 10, e4.top + e4.h + 14, 640, msg4, "ts(2554)", 3))
o.append(card(1020, 680, 804, 190, p(f"font-size:26px;font-weight:700;line-height:1.5;color:{INK}", "Next 15까지는 한 칸이었어요. 옛 글에 이 모양이 많아요")
         + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB}", 'Next 16은 두 번째 칸이 있어야 해요<br>고치기: revalidateTag("menus", "max")'), 4, ERRC))
W("er3", o, "revalidateTag의 함정 두 가지예요. 왼쪽은 태그 이름 오타예요. cacheTag에는 menus를 달았는데 revalidateTag에 menu를 적었어요. 주소를 열면 오류 없이 revalidated true가 나와요. menu라는 태그가 단 메모가 없으니 버릴 것도 없었던 거예요. 다음 손님은 여전히 4500원이고 파이썬 서버에도 새 줄이 없어요. 두 곳의 글자가 같은지 확인해요. 오른쪽은 두 번째 칸을 뺀 모양이에요. Next 15까지는 태그 이름 하나만 적었어요. Next 16에서는 두 번째 칸이 있어야 해서 VS Code가 인자 두 개가 필요하다는 TS2554를 보여 줘요. 인터넷의 옛 글을 따라 할 때 자주 만나요." + PRET + SHOT + TSC)

o = [sec("er4")] + head(P5, "page 안에서 revalidateTag를 부르면 오류가 나요")
e5 = ed("e_render", "app/menu/page.tsx", left=96, top=196, w=860, fs=21, a=0, b=9)
o.append(e5.html())
o.append(e5.boxw(1, e5.find("revalidateTag("), 'revalidateTag("menus", { expire: 0 })', ERRC))
oh3, ohh3, osc3 = ovl(1000, 196, 824, "e_render-overlay", rise(2))
o.append(oh3)
o.append(underline(2, 1000 + 46 * osc3, 1000 + 1000 * osc3, 196 + (MSG_Y - 193 + 70) * osc3, ERRC, 5))
o.append(card(96, 196 + e5.h + 40, 860, 230, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK}", "그리는 동안에는 메모를 버릴 수 없어요")
         + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB}", "손님이 올 때마다 버리면 적어 둔 의미가 없어요<br>고치기: 버리는 일은 route.ts(Route Handler)에서"), 3, ERRC))
W("er4", o, "메뉴를 늘 새로 보여 주고 싶어서 page 안에서 revalidateTag를 부르면 오류 창이 떠요. 그리는 동안에는 revalidateTag를 부를 수 없고, Server Action이나 Route Handler에서 부르라는 메시지예요. 손님이 올 때마다 메모를 버리면 적어 둔 의미가 없어요. 늘 새 값이 필요하면 그 데이터에는 use cache를 붙이지 않고, 가끔 버려야 하면 3파트처럼 route.ts에서 불러요. Server Action은 폼과 함께 다음에 배워요." + PRET + OVL)

o = [sec("er5")] + head(P5, "개발자 도구의 Disable cache를 켜 두면 캐시가 안 되는 것처럼 보여요")
dv = (f'<div style="position:absolute;left:96px;top:196px;width:860px;height:150px;border-radius:12px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
      f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">'
      + "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Network' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Network' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Network"))
      + '</div><div style="height:100px;display:flex;flex-direction:row;align-items:center;gap:14px;padding:0 26px">'
      + '<div id="dc" style="width:30px;height:30px;border-radius:5px;background:#1A73E8;color:#FFFFFF;font-size:24px;font-weight:900;line-height:30px;text-align:center">&#10003;</div>'
      + p(f"font-family:{SANS};font-size:26px;color:#1F1F1F", "Disable cache") + p(f"margin-left:70px;font-family:{SANS};font-size:22px;color:#5F6368", "(개발자 도구를 연 동안)") + '</div></div>')
o.append(dv)
o.append(ring(1, 108, 262, 262, 78, ERRC))
o.append(keys(1, 96, 400, "Ctrl+Shift+R"))
o.append(p(f"position:absolute;left:96px;top:480px;font-size:26px;color:{SUB}", "강력 새로고침도 같아요 (Mac Cmd+Shift+R)", fade(1)))
bd, bdh = shot_img(96, 550, 420, "e_bypass_v1", (34, 1686, 440, 1762), rise(2))
o.append(bd)
o.append(tag(540, 550 + bdh / 2, "개발 서버가 붙인 표시", ERRC, 2, 24))
WL = SH["e_bypass_v1"]["dev"].split("\n")
rows = [("cmd", "npm run dev"), ("dim", "…"), ("warn", "Route /menu is rendering with server caches disabled."), ("warn", "… Learn more: https://nextjs.org/docs/messages/cache-bypass-in-dev"), ("out", WL[1])]
d5, d5h, d5l = dterm(1000, 196, 824, rows, 18)
o.append(at(d5, rise(3)))
p5, p5h, p5l = pyterm(1000, 196 + d5h + 24, 824, ["e_bypass_v1"], 17, "cafe-server · 파이썬 서버", rise(3))
o.append(p5)
o.append(tag(1000, 196 + d5h + 24 + p5h + 36, "적어 둔 메모를 건너뛰고 또 물었어요", PYC, 3, 24, lead=False))
o.append(card(96, 690, 860, 150, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK}", "캐시를 확인할 때는 Disable cache를 끄고 F5로 새로고침해요")
         + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB}", "개발 서버만 이렇게 해요. 손님 브라우저에는 영향이 없어요"), 4, ERRC))
W("er5", o, "캐시를 붙였는데 매번 파이썬 서버에 묻는다면 개발자 도구를 확인해요. Network 탭의 Disable cache가 켜져 있으면, 개발자 도구를 연 동안 브라우저가 캐시를 쓰지 말라는 표시를 붙여 요청해요. 강력 새로고침도 같은 표시를 붙여요. 개발 서버는 이 표시를 보면 Next의 캐시까지 건너뛰어요. 터미널에 server caches disabled 안내가 찍히고, 화면 왼쪽 아래에 Cache disabled 표시가 붙고, 파이썬 서버에도 새 줄이 생겨요. 캐시를 확인할 때는 Disable cache를 끄고 그냥 F5로 새로고침해요. 이 동작은 개발 서버만의 일이에요. 터미널의 긴 안내는 앞뒤만 남기고 줄였어요. 개발자 도구 칸은 그림이에요." + SHOT + TERM)

# =====================================================================================================================
# Part 6: real cases
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "모카가 품절되면 주소 하나로 세 화면에 알려요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{PYC}", "① menus.json에서 모카를 품절로"))
jc2, jh2, _ = code_card(96, 244, 760, ["  { " + S("str", '"id"') + ": " + S("num", "3") + ", " + S("str", '"name"') + ": " + S("str", '"모카"') + ",",
                                         "    " + S("str", '"price"') + ": " + S("num", "5500") + ", " + S("str", '"soldOut"') + ": " + f'<span{MARK(1)} style="background:rgba(178,106,0,.35);border-radius:6px">' + S("kw", "true") + "</span> },"], 23, title="menus.json", lang="{ }", path="cafe-server › api")
o.append(jc2)
o.append(p(f"position:absolute;left:96px;top:{244 + jh2 + 30}px;font-size:28px;font-weight:900;color:{REVC}", "② 주소를 열어요", rise(2)))
o.append(chip(96, 244 + jh2 + 80, "localhost:3000/api/revalidate/menus", REVC, rise(2), 24))
o.append(note(96, 244 + jh2 + 150, 760, "이 route.ts는 { expire: 0 }이라 다음에 여는 손님부터 품절이 보여요. 이미 열어 둔 화면은 새로고침해야 바뀌어요.", SUB, 24, fade(2)))
RX = 920
o.append(p(f"position:absolute;left:{RX}px;top:196px;font-size:28px;font-weight:900;color:{BRW}", "③ 다음 손님들이 보는 화면", rise(3)))
mc, mch = shot_img(RX, 244, 904, "final_v2", (80, 1112, 1040, 1396), rise(3))
o.append(mc)
o.append(tag(RX, 244 + mch + 30, "/menu", BRW, 3, 24, lead=False, mono=True))
bd2 = Browser(RX, 244 + mch + 60, 440, "final_d2", url="localhost:3000/menu/3", h_css=230)
bk2 = Browser(RX + 464, 244 + mch + 60, 440, "final_k2", url="localhost:3000/kiosk", h_css=230)
o.append(at(bd2.html(), rise(3)))
o.append(at(bk2.html(), rise(3)))
o.append(tag(RX + 464, 244 + mch + 60 + bk2.h + 30, "키오스크에서는 모카가 빠졌어요", BRW, 3, 22, lead=False))
pt6, pth6, ptl6 = pyterm(96, 760, 760, ["final_v2"], 16, "cafe-server · 파이썬 서버", fade(4))
o.append(pt6)
o.append(tag(96, 760 + pth6 + 36, "세 화면을 위해 한 번만 물었어요", PYC, 4, 24, lead=False))
W("rt1", o, "실제 상황 첫 번째, 품절 표시예요. 메뉴, 메뉴 상세, 키오스크가 모두 getMenus를 쓰고, getMenus의 메모에는 menus 태그가 달려 있어요. 사장님이 menus.json에서 모카를 품절로 바꾸고 revalidate 주소를 한 번 열어요. 품절은 다음 손님부터 바로 보여야 해서 이 route.ts는 expire 0으로 만들었어요. 그 뒤로 메뉴 목록의 모카 카드에 품절이 붙고, /menu/3에는 오늘은 품절이에요가 나오고, 키오스크 목록에서는 모카가 빠져요. 파이썬 서버에는 한 번만 물었어요. 세 화면이 같은 메모를 쓰기 때문이에요. 다만 버려지는 것은 Next 서버의 메모예요. npm run build와 npm start로 띄운 손님용 사이트에서는 이미 메뉴를 열어 둔 손님의 브라우저가 받은 화면을 따로 들고 있어서, 링크로 메뉴에 다시 들어가도 새로고침하거나 5분이 지나기 전까지 옛 화면이 보여요. 그래서 품절된 메뉴의 주문을 막는 일은 주문을 받는 서버에서 한 번 더 확인해야 해요. 개발 서버에서는 바로 바뀌어서 이 차이가 안 보여요. 화면은 실제로 고치고 주소를 연 뒤 차례로 찍었어요." + SHOT + TERM)

o = [sec("rt2")] + head(P6, "공지는 하루 동안 적어 두고, 고치면 \"max\"로 알려요")
en = ed("final", "components/Notice.tsx", left=96, top=196, w=860, fs=20, a=2, b=9)
o.append(en.html())
o.append(en.boxw(1, en.find("cacheLife"), 'cacheLife("days")', CACHEC))
o.append(en.boxw(1, en.find("cacheTag"), '"notice"', REVC))
eo2 = ed("final", "app/api/revalidate/notice/route.ts", left=1020, top=196, w=804, fs=20)
o.append(at(eo2.html(), rise(2)))
o.append(eo2.boxw(2, eo2.find("revalidateTag("), '"notice", "max"', REVC))
SEQ = [("공지를 고쳐요", "notice.json", None, FETC, None), ("손님", None, "final_n1", OLDC, "옛 공지 · 묻지 않아요"), ("주소를 열어요", "/api/revalidate/notice", None, REVC, None),
       ("다음 손님", None, "final_n3", OLDC, "옛 공지 · 뒤에서 물어요"), ("그다음 손님", None, "final_n4", BRW, "새 공지")]
SY0 = 560
for k, (ttl, sub, shot, col, cap) in enumerate(SEQ):
    x = 96 + k * 350
    od = 3 if k < 2 else 4
    inner = p(f"font-size:24px;font-weight:900;color:{col}", e(ttl))
    if shot:
        txt = next(q["text"] for q in dom(shot)["p"] if q["text"].endswith("."))
        inner += p(f"margin-top:12px;padding:12px 14px;border-radius:10px;background:#FEF3C7;font-size:21px;line-height:1.4;color:#78350F;word-break:keep-all", e(txt))
        inner += p(f"margin-top:10px;font-size:20px;color:{SUB}", e(cap))
    else:
        inner += p(f"margin-top:12px;font-family:{MONO};font-size:19px;color:{SUB};word-break:break-all", e(sub))
    o.append(f'<div{rise(od)} style="position:absolute;left:{x}px;top:{SY0}px;width:320px;height:230px;box-sizing:border-box;padding:20px 22px;border-radius:16px;background:#FFFFFF;border:3px solid {col}">{inner}</div>')
    if k < 4:
        o.append(arrow(x + 324, SY0 + 115, x + 346, SY0 + 115, GRAY, od, 4, 10))
o.append(caption(830, "하루 동안은 파이썬 서버에 묻지 않아요. 고쳤을 때 한 명만 옛 공지를 봐요", 5, INK, 30))
o.append(note(96, 890, 1728, "공지는 조금 늦어도 괜찮아서 \"max\"예요. 안 열어도 하루(days)가 지나면 저절로 새로 받아요.", SUB, 26, fade(5)))
W("rt2", o, "실제 상황 두 번째, 공지예요. 5강에서 파일로 읽던 공지를 파이썬 서버의 notice.json에서 받도록 바꾸고, Notice 컴포넌트에 use cache를 붙였어요. 공지는 자주 안 바뀌니 cacheLife는 days, 태그는 notice예요. 사장님이 공지를 고쳐도 손님은 옛 공지를 봐요. 파이썬 서버에도 묻지 않아요. notice 주소를 열면 max라서 다음 손님은 옛 공지를 바로 받고, 그동안 Next가 뒤에서 새 공지를 받아요. 그다음 손님부터 새 공지가 나와요. 공지는 한 명쯤 늦게 봐도 괜찮아서 max를 썼어요. 주소를 안 열어도 하루가 지나면 저절로 새로 받아요. 공지 글은 실제 화면에서 읽은 값이에요." + PRET + SHOT)

o = [sec("rt3")] + head(P6, "우리 카페의 캐시 지도와 npm run build 결과")
TM = [("데이터", "붙인 것", "바뀌면"),
      ("메뉴 (getMenus)", "\"use cache\" · hours · \"menus\"", "/api/revalidate/menus\n{ expire: 0 }"),
      ("공지 (Notice)", "\"use cache\" · days · \"notice\"", "/api/revalidate/notice\n\"max\""),
      ("장바구니", "붙이지 않아요", "브라우저에 (React 12강)")]
rows_ = []
for k, row in enumerate(TM):
    hd = k == 0
    rows_.append(f'<div style="height:{64 if hd else 110}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};{"background:#EFEDE7;" if hd else ""}">'
                 + p(f"width:250px;flex:none;padding-left:18px;font-size:25px;font-weight:900;color:{SUB if hd else INK};word-break:keep-all", e(row[0]))
                 + p(f"width:290px;flex:none;font-family:{SANS if hd or k == 3 else MONO};font-size:{24 if hd else 22}px;font-weight:{900 if hd else 700};line-height:1.4;color:{SUB if hd else CACHEC};word-break:keep-all", e(row[1]))
                 + p(f"flex:1;font-family:{SANS if hd or k == 3 else MONO};font-size:{24 if hd else 22}px;font-weight:{900 if hd else 700};line-height:1.4;color:{SUB if hd else REVC};white-space:pre", e(row[2])) + '</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:210px;width:860px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
BL_ = open(os.path.join(HERE, "out", "build.txt")).read().split("\n")
i0 = next(i for i, l in enumerate(BL_) if l.startswith("Route (app)"))
brows = [("cmd", "npm run build"), ("dim", "…")] + [("out", l) for l in BL_[i0:i0 + 13]]
bt_, bth, btl = term(1000, 196, 824, brows, 21, "next-cafe · npm run build", rise(2))
o.append(bt_)
ix = next(i for i, (_, l) in enumerate(brows) if "/menu " in l and "1h" in l)
o.append(box(3, 1016, btl(ix) - 16, 792, 33, CACHEC, 4, 6))
iy = next(i for i, (_, l) in enumerate(brows) if "ƒ /api/revalidate/menus" in l)
o.append(box(3, 1016, btl(iy) - 16, 792, 64, REVC, 4, 6))
o.append(tag(1000, 196 + bth + 36, "/menu 1h 1d: hours의 1시간과 1일 · ƒ: 열 때마다 실행", INK, 3, 23, lead=False))
o.append(note(1000, 196 + bth + 80, 824, "이 표를 읽는 법과 배포는 10강에서 자세히 봐요.", SUB, 24, fade(3)))
o.append(caption(720, "모든 손님에게 같고 가끔 바뀌는 데이터만 적어 두고, 바뀌는 순간에 태그로 버려요", 4, INK, 28, 96, 860))
W("rt3", o, "지금까지 만든 우리 카페를 정리해요. 메뉴는 getMenus에 use cache, hours, menus 태그를 달고, 품절이나 가격을 바꾸면 expire 0 주소로 바로 버려요. 공지는 Notice에 use cache, days, notice 태그를 달고 max 주소로 알려요. 장바구니는 손님마다 달라서 적어 두지 않고 React 12강처럼 브라우저에 둬요. 오른쪽은 이 프로젝트에서 실제로 npm run build를 친 결과의 Route 표예요. /menu 줄의 1h와 1d는 hours의 새로 받기 1시간, 다 버리기 1일이에요. 버리는 주소 두 개는 열 때마다 실행되는 페이지라 ƒ 표시가 붙었어요. 이 표를 읽는 법과 배포는 10강에서 자세히 봐요." + TERM)

# =====================================================================================================================
# wrap up
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이 장면이 보이면 여기를 봐요")
TR = [("가격을 바꿨는데 옛 가격", "메모가 아직 남아 있어요", "revalidateTag로 버리기"),
      ("cacheLife() can only be called inside a \"use cache\"", "\"use cache\"가 빠졌어요", "함수 맨 첫 줄에 \"use cache\";"),
      ("\"use cache\" directive must be at the top", "다른 줄 아래에 적었어요", "맨 첫 줄로, 괄호 지우기"),
      ("revalidateTag(…) can't be called during render", "page 안에서 불렀어요", "route.ts에서 불러요"),
      ("Expected 2 arguments, but got 1.", "두 번째 칸이 없어요", "\"max\"나 { expire: 0 }"),
      ("revalidated: true인데 그대로", "태그 이름이 달라요", "cacheTag와 같은 글자로"),
      ("rendering with server caches disabled", "Disable cache, 강력 새로고침", "끄고 F5")]
rows_ = []
for k, (a_, b_, c_) in enumerate(TR):
    rows_.append(f'<div style="height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:760px;flex:none;padding-right:20px;font-family:{MONO if k else SANS};font-size:{21 if k else 24}px;font-weight:700;color:{ERRC if k else OLDC};word-break:keep-all", e(a_))
                 + p(f"width:470px;flex:none;font-size:25px;color:{SUB}", e(b_))
                 + p(f"flex:1;font-size:25px;font-weight:700;color:{INK}", e(c_)) + '</div>')
o.append(f'<div{STAGGER(1, 60)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("trouble", o, "실습하다 막히면 이 표를 봐요. 왼쪽 장면이나 메시지를 찾고, 가운데에서 원인을, 오른쪽에서 고치는 법을 봐요. 첫 줄은 2파트 끝 장면이고, 나머지는 5파트에서 본 오류예요.")

o = [sec("recap")] + head("정리", "이럴 때 이렇게 해요")
RCP = [("자주 안 바뀌는 데이터를 적어 둬요", "\"use cache\"", '"use cache";', CACHEC),
       ("얼마 동안 쓸지 정해요", "cacheLife", 'cacheLife("hours");', CACHEC),
       ("바뀌면 알릴 수 있게 태그를 달아요", "cacheTag", 'cacheTag("menus");', REVC),
       ("바뀌었을 때 버려요 (조금 늦어도 돼요)", "revalidateTag, \"max\"", 'revalidateTag("menus", "max");', REVC),
       ("다음 손님부터 새 값이어야 해요", "{ expire: 0 }", 'revalidateTag("menus", { expire: 0 });', REVC),
       ("주소 하나의 메모를 모두 버려요", "revalidatePath", 'revalidatePath("/menu");', REVC)]
rows_ = []
for k, (when, what, code_, c) in enumerate(RCP):
    rows_.append(f'<div style="height:112px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:640px;flex:none;font-size:29px;color:{INK}", e(when))
                 + p(f"width:400px;flex:none;font-size:27px;font-weight:700;color:{c}", e(what))
                 + p(f"flex:1;font-family:{MONO};font-size:23px;color:{SUB};white-space:pre", light(code_)) + '</div>')
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
W("recap", o, "오늘 배운 것을 언제 쓰는지로 정리해요. 자주 안 바뀌는 데이터는 use cache로 적어 두고, cacheLife로 얼마 동안 쓸지 정해요. 바뀌었을 때 바로 알리려면 cacheTag로 태그를 달고, route.ts에서 revalidateTag로 버려요. 조금 늦어도 되면 max, 다음 손님부터 바로 새 값이어야 하면 expire 0이에요. 주소 하나의 메모를 모두 버릴 때는 revalidatePath를 써요. 폼에서 바로 고치고 버리는 Server Action과, 만든 앱을 배포하는 일은 다음에 배워요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "적어 두고, 바뀌면 버리는 줄")
CA = [("menus.ts", 'import { cacheLife, cacheTag } from "next/cache";\n\nexport async function getMenus() {\n  "use cache";\n  cacheLife("hours");\n  cacheTag("menus");\n  const res = await fetch(url);\n  return res.json();\n}'),
      ("이름", "seconds minutes hours days weeks max\n안 적으면 15분마다 새로 받기")]
CB = [("route.ts", 'import { revalidateTag } from "next/cache";\n\nexport async function GET() {\n  revalidateTag("menus", "max");\n  return Response.json({ revalidated: true });\n}'),
      ("하지 않기", '"use cache" 없이 cacheLife\nconsole.log 아래의 "use cache"\npage 안에서 revalidateTag\nrevalidateTag("menus") 한 칸만')]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for k, (a_, b_) in enumerate(rows):
        hh = 50 + 37 * (b_.count("\n") + 1)
        plain = a_ in ("하지 않기", "이름")
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:23px;line-height:37px;color:{RED if a_ == '하지 않기' else INK};white-space:pre", e(b_) if plain else light(b_)) + '</div>')
        y += hh
    return out


o += sheet(96, "적어 두기", CACHEC, CA, 860)
o += sheet(1020, "바뀌면 버리기", REVC, CB, 804)
W("cheatsheet", o, "오늘 쓴 줄을 한 장에 모았어요. 왼쪽은 데이터를 받는 함수에 붙이는 세 줄과 cacheLife에 넣는 이름이에요. 오른쪽 위는 버리는 주소를 만드는 route.ts이고, 아래는 5파트에서 본 하지 말아야 할 네 가지예요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", CACHEC, "가장 작은 예제", "min1", "min4"), ("Search", NXS, "하나씩 보기", "p3where", "p3none"),
         ("Clock", FETC, "6강, React 12강과 비교", "cmp1", "cmp2"), ("Warning", RED, "오류와 함정", "er1", "er5"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p1"] = {"description": "왜 필요한가", "start": "why"}
SECTIONS["p2"] = {"description": "가장 작은 예제", "start": "min1"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "p3where"}
SECTIONS["p4"] = {"description": "6강, React 12강과 비교", "start": "cmp1"}
SECTIONS["p5"] = {"description": "오류와 함정", "start": "er1"}
SECTIONS["p6"] = {"description": "실제 상황", "start": "rt1"}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "big", "min1", "min2", "min3", "min4", "p3where", "p3life", "p3timeline", "p3tag", "p3maxnow", "p3path", "p3none",
        "cmp1", "cmp2", "er1", "er2", "er3", "er4", "er5", "rt1", "rt2", "rt3", "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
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
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 손님마다 3초씩 기다리는 장면과 큰 그림이에요. 2파트는 use cache 한 줄로 빨라지는 것과, 가격을 바꿔도 옛 가격이 남는 장면이에요. 3파트는 붙이는 자리, cacheLife, 실제 1분 기록, cacheTag와 revalidateTag, max와 expire 0, revalidatePath, 적어 두지 않을 데이터를 하나씩 봐요. 4파트는 6강과 React 12강에 비교하고, 5파트는 자주 나는 오류 다섯 가지예요. 6파트는 품절, 공지, 카페 캐시 지도예요. 끝에는 막힐 때 보는 표와 정리를 모았어요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T08:00:00Z"}, "lists": "js", "title": "캐싱과 재검증", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
