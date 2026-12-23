# Slides of deck 97, part 4 to the end, the table of contents and deck.json. Run through gen.py after slides.py.


def ovcut(x, y, w, shot, url, y0=None, h_css=None, attrs=""):
    """A browser showing the Next.js dev overlay card; y0/h_css default to the detected card."""
    a, h = crop_overlay(shot)
    return bshot(x, y, w, shot, url, h_css=h_css or h, y0=a if y0 is None else y0, attrs=attrs)


# =====================================================================================================================
# Part 4: error
# =====================================================================================================================
o = [sec("er1")] + head(P4, "서버가 꺼지면 손님은 메뉴 줄도 없는 영어 안내만 봐요")
o.append(chip(96, 196, "data/menus.ts · const serverOn = false;", ER, fs=26))
bg_ = bshot(96, 270, 760, "err_none_page", "localhost:3000/menu", h_css=300, y0=310, attrs=rise(1))
o.append(bg_.html())
o.append(p(f"position:absolute;left:96px;top:{270 + bg_.h + 24}px;width:760px;font-size:28px;font-weight:700;line-height:1.45;color:{ER}", "손님 화면: 위의 메뉴 줄까지 없어요", fade(1)))
bd = ovcut(940, 196, 884, "err_none_dev", "localhost:3000/menu", h_css=318, attrs=rise(2))
o.append(bd.html())
o.append(p(f"position:absolute;left:940px;top:{196 + bd.h + 24}px;width:884px;font-size:26px;line-height:1.45;color:{INK}", "개발 중에는 이 창이 먼저 떠요. 던진 오류 글자 그대로예요", fade(2)))
W("er1", o, "이번에는 data/menus.ts의 serverOn을 false로 바꿔서 서버가 꺼진 상황을 만들어요. getMenus가 메뉴 서버가 꺼져 있어요라는 오류를 던져요. 개발 중에는 오른쪽 같은 Runtime Error 창이 떠서 어디서 던졌는지 보여 줘요. 창을 닫고 손님 눈으로 보면 왼쪽처럼 This page couldn't load만 남아요. 메뉴 줄도, 다른 페이지로 갈 링크도 없어요. 손님은 무엇이 잘못됐는지, 어디로 가야 할지 몰라요." + SHOT + OVL)

o = [sec("er2")] + head(P4, "error.tsx를 만들었더니 'use client'를 붙이라고 해요")
en = ed("err_nouse", "app/menu/error.tsx", left=96, top=196, w=860, fs=20)
o.append(en.html())
o.append(en.boxw(1, 0, "retry", ER))
o.append(tag(en.left + 40, en.top + en.h + 40, "↑ Next.js가 다시 시도할 함수 retry를 넘겨 줘요", ER, 1, 26, lead=False))
bu = ovcut(1020, 196, 804, "err_nouse", "localhost:3000/menu", h_css=118, attrs=rise(2))
o.append(bu.html())
o.append(note(1020, 196 + bu.h + 30, 804, f'<b style="color:{ER}">must be a Client Component</b>: 이 파일은 브라우저에서도 돌아야 한다는 뜻이에요. 맨 위에 "use client" 한 줄을 붙여요', INK, 28, fade(3)))
W("er2", o, "app/menu 폴더에 error.tsx를 만들어요. 안내 글과 다시 시도 버튼을 그리는 컴포넌트예요. Next.js가 매개변수로 retry라는 함수를 넘겨 줘서, 버튼을 누르면 그 함수를 불러요. 그런데 저장하자마자 Build Error가 떠요. error.tsx는 Client Component여야 하니 맨 위에 use client를 붙이라고 해요. 오류를 받아 대신 그리는 일은 브라우저에서도 해야 해요. 그래서 버튼이 없는 error.tsx에도 늘 붙여요. 서버 컴포넌트와 클라이언트 컴포넌트는 5강에서 자세히 배워요. 매개변수 모양은 Next.js 16.5.1 공식 문서 error.md를 따랐어요." + PRET + OVL)

o = [sec("er3")] + head(P4, "'use client'를 붙이면 메뉴 줄은 남고, 아래만 안내로 바뀌어요")
eu = ed("err_use", "app/menu/error.tsx", left=96, top=196, w=860, fs=20)
o.append(eu.html())
o.append(eu.boxw(1, 0, '"use client"', ER))
o.append(tag(eu.left + 40, eu.top + eu.h + 40, '↑ 파일 맨 첫 줄. 까닭은 5강에서 배워요', ER, 1, 26, lead=False))
be = bshot(1020, 196, 804, "err_use", "localhost:3000/menu", h_css=290, attrs=rise(2))
o.append(be.html())
o.append(spot(3, *be.rect(pr("err_use", "", "main"), 0)))
o.append(spot_off(4))
o.append(note(1020, 196 + be.h + 30, 804, "위의 메뉴 줄은 그대로예요. 왼쪽 아래 1 Issue는 개발 중에만 보이는 오류 기록이에요", INK, 26, fade(4)))
o.append(why("실패 화면을 폴더에 파일로 두면 page는 데이터만 받고, try와 catch를 페이지마다 적지 않아요", 4))
W("er3", o, "맨 첫 줄에 use client를 붙이고 저장해요. 메뉴를 다시 열면 2초 뒤 메뉴를 불러오지 못했어요와 다시 시도 버튼이 떠요. 메뉴 줄과 메뉴 링크는 그대로예요. 1파트에서 본 상자 그림처럼 layout은 error보다 바깥이라 실패해도 남아요. 손님은 다른 페이지로 갈 수 있어요. 왼쪽 아래 1 Issue는 개발 서버가 오류를 적어 둔 표시라 손님 화면에는 없어요. page.tsx에는 try도 catch도 넣지 않았어요." + PRET + SHOT)

o = [sec("er4")] + head(P4, "다시 시도를 누르면 Next.js가 page를 다시 그려요")
X3 = [96, 690, 1284]
bb = [bshot(X3[0], 260, 540, "err_use", "localhost:3000/menu", h_css=280),
      bshot(X3[1], 260, 540, "err_retry", "localhost:3000/menu", h_css=280, attrs=rise(3)),
      bshot(X3[2], 260, 540, "err_retry_done", "localhost:3000/menu", h_css=280, attrs=rise(4))]
for b_ in bb:
    o.append(b_.html())
o.append(chip(96, 190, "① serverOn = true로 바꾸고 저장해요", INK, fs=24, mono=False, attrs=fade(1)))
br_ = pr("err_use", "다시", "button")
o.append(cursor(2, *bb[0].pt(br_[0] + br_[2] / 2, br_[1] + br_[3] / 2)))
o.append(cursor_off(3))
for k, (txt, c, od) in enumerate([("② 다시 시도를 눌러요", ER, 2), ("③ loading.tsx가 먼저 보여요", LD, 3), ("④ 2초 뒤 목록이 나와요", PG, 4)]):
    o.append(p(f"position:absolute;left:{X3[k]}px;top:{260 + bb[0].h + 26}px;width:540px;font-size:28px;font-weight:700;color:{c}", txt, fade(od)))
for k in range(2):
    o.append(arrow(X3[k] + 556, 260 + bb[0].h / 2, X3[k + 1] - 16, 260 + bb[0].h / 2, GRAY, 3 + k))
o.append(note(96, 800, 1728, "저장만 해서는 안내가 그대로예요. retry()가 page를 다시 불러 getMenus를 한 번 더 기다리게 해요", INK, 28, fade(4)))
W("er4", o, "서버가 다시 켜졌다고 치고 serverOn을 true로 바꿔 저장해요. 저장만 해서는 화면이 그대로예요. 다시 시도를 눌러야 해요. 누르면 retry가 불리고, Next.js가 page를 다시 그리기 시작해요. page가 getMenus를 다시 기다리는 동안 loading.tsx가 보이고, 2초 뒤 목록이 나와요. React 14강에서는 tryCount 숫자를 늘려 effect를 다시 돌렸어요. 여기서는 retry 한 번이면 돼요. 공식 문서는 reset도 있지만 데이터를 다시 받아 오는 retry를 먼저 쓰라고 적어요." + SHOT)

o = [sec("er5")] + head(P4, "React 14강에서 손으로 적던 try와 catch를 Next.js가 맡아요")
CMP5 = [("잡기", "try { … } catch (err) { … }", "page 안에서 난 오류를 error.tsx가 받아요"), ("기억", "useState<string | null>(null)", "Next.js가 error.tsx로 바꿔 그려요"),
        ("다시", "setTryCount(tryCount + 1)", "버튼에서 retry()를 불러요")]
o.append(p(f"position:absolute;left:96px;top:200px;width:140px;font-size:24px;color:{GRAY}", ""))
o.append(p(f"position:absolute;left:236px;top:200px;font-size:26px;font-weight:700;color:{GRAY}", "React 14강 · 손으로"))
o.append(p(f"position:absolute;left:1040px;top:200px;font-size:26px;font-weight:700;color:{ER}", "4강 · error.tsx"))
for k, (a_, b_, c_) in enumerate(CMP5):
    y = 250 + k * 100
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:88px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:140px;font-size:28px;font-weight:700;color:{SUB}", a_)
             + p(f"width:804px;font-family:{MONO};font-size:24px;color:{INK}", e(b_))
             + p(f"flex:1;font-size:28px;font-weight:700;color:{ER}", e(c_)) + '</div>')
th5, ys5, _ = tree(96, 600, 640, [(0, "app", "open"), (1, "about", "dir", None, ""), (1, "menu", "open", ER), (2, "[id]", "dir", ER), (2, "error.tsx", "tsx", ER), (2, "page.tsx", "tsx", ER), (1, "layout.tsx", "tsx")], fs=24, attrs=rise(4))
o.append(th5)
o.append(tag(760, ys5[2], "menu 폴더와 그 아래 [id]의 오류를 받아요", ER, 5, 28))
o.append(tag(760, ys5[1], "about은 menu 밖이라 받지 않아요", GRAY, 5, 26))
o.append(tag(760, ys5[6], "layout은 error보다 바깥이라 실패해도 남아요", LY, 5, 26))
W("er5", o, "React 14강과 나란히 봐요. React 14강에서는 async 함수 안에 try와 catch를 적고, error state에 안내 글을 담고, 다시 시도는 tryCount를 늘려서 만들었어요. Next.js에서는 page에서 오류가 나면 가장 가까운 error.tsx가 받아서 그 자리에 그려요. 다시 시도는 넘겨받은 retry를 부르면 돼요. error.tsx는 자기 폴더와 그 아래 폴더를 맡아요. app/menu/error.tsx는 /menu와 /menu/3의 오류를 받고, menu 밖인 소개 페이지의 오류는 받지 않아요. 같은 폴더의 layout은 error보다 바깥이라 메뉴 줄은 늘 남아요.")

# =====================================================================================================================
# Part 5: not-found
# =====================================================================================================================
o = [sec("nf1")] + head(P5, "없는 메뉴는 3강에서 if로 막았고, 빠뜨리면 '불러오지 못했어요'가 떠요")
ef = ed("nf_if", "app/menu/[id]/page.tsx", left=96, top=196, w=1000, fs=20, a=0, b=17)
o.append(ef.html())
o.append(ef.tint(1, ef.find("menus.find"), 1, NF, 0.30))
o.append(ef.lsp(2, ef.find("if (!menu)"), 3, NF))
o.append(lspot_off(3))
o.append(tag(ef.left + 40, ef.top + ef.h + 40, "↑ 99번은 없어서 find가 undefined, 3강은 if로 한 줄 안내를 그렸어요", NF, 1, 26, lead=False))
bf0 = bshot(1160, 196, 664, "nf_if", "localhost:3000/menu/99", h_css=150, attrs=rise(2))
o.append(bf0.html())
o.append(p(f"position:absolute;left:1160px;top:{196 + bf0.h + 14}px;width:664px;font-size:24px;font-weight:700;color:{NF}", "if가 있을 때: 안내 한 줄, 돌아갈 링크 없음", fade(2)))
bf = bshot(1160, 196 + bf0.h + 70, 664, "nf_forgot", "localhost:3000/menu/99", h_css=190, attrs=rise(3))
o.append(bf.html())
_p, _b = pr("nf_forgot", "메뉴를"), pr("nf_forgot", "다시", "button")
o.append(box(4, *bf.rect((_p[0], _p[1], _p[2], _b[1] + _b[3] - _p[1]), 10), ER, 5, 10))
o.append(p(f"position:absolute;left:1160px;top:{bf.top + bf.h + 14}px;width:664px;font-size:24px;font-weight:700;line-height:1.4;color:{ER}", "if를 빠뜨렸을 때: TypeError를 error.tsx가 받아 서버 실패처럼 보여요", fade(4)))
W("nf1", o, "상세 페이지에서 메뉴 번호 99번을 열어요. menus.find는 99번을 못 찾아서 undefined를 돌려줘요. 3강에서는 if로 없는 메뉴예요 한 줄을 그렸어요. 이 안내는 이 page 안에만 있어서 모양도 링크도 페이지마다 따로 적어야 해요. 그리고 이 if를 빠뜨리면 menu.id에서 TypeError가 나고, 4파트에서 만든 error.tsx가 받아서 메뉴를 불러오지 못했어요를 보여 줘요. 서버는 멀쩡한데 손님은 실패로 읽어요. VS Code도 menu에 'menu' is possibly 'undefined'라고 빨간 밑줄을 그어 줘요. 없는 것은 실패가 아니라 없다고 알려야 해요." + PRET + SHOT)

o = [sec("nf2")] + head(P5, "if 안에서 notFound()를 부르면 '없는 페이지' 화면으로 바뀌어요")
ec2 = ed("nf_call", "app/menu/[id]/page.tsx", left=96, top=196, w=1000, fs=20, a=0, b=19)
o.append(ec2.html())
o.append(ec2.lsp(1, 0, 1, NF))
o.append(ec2.lsp(2, ec2.find("if (!menu)"), 3, NF))
o.append(lspot_off(3))
o.append(tag(ec2.left + 40, ec2.top + ec2.h + 40, "↑ 자바스크립트 10강의 throw처럼 부르는 순간 아래 줄은 실행되지 않아요", NF, 2, 26, lead=False))
bc = bshot(1160, 196, 664, "nf_call_sq", "localhost:3000/menu/99", h_css=280, attrs=rise(3))
o.append(bc.html())
r4 = pr("nf_call_sq", "404", "h1")
o.append(box(4, *bc.rect((r4[0], r4[1], 300, r4[3]), 10), NF, 5, 12))
o.append(note(1160, 196 + bc.h + 30, 664, "메뉴 줄은 그대로 두고, 아래만 Next.js의 기본 404 안내로 바뀌어요", INK, 26, fade(4)))
W("nf2", o, "3강의 return 한 줄 자리에 notFound()를 적어요. next/navigation에서 가져온 함수예요. 자바스크립트 10강에서 throw를 만나면 함수가 바로 끝났던 것처럼, notFound를 부르면 아래 줄은 실행되지 않아요. 그래서 그 아래에서는 menu가 꼭 있다고 TypeScript도 알아서 빨간 밑줄이 사라져요. 화면은 메뉴 줄은 그대로 두고 404 This page could not be found로 바뀌어요. 이제 손님은 실패가 아니라 없는 메뉴라는 것을 알아요. 404 글자는 화면 가운데 아래쪽에 나와서, 캡처는 가운데 빈 곳을 잘라 붙였어요." + PRET + SHOT)

o = [sec("nf3")] + head(P5, "not-found.tsx로 그 안내를 우리 말로 바꿔요")
ec3 = ed("nf_custom", "app/menu/[id]/not-found.tsx", left=96, top=196, w=1000, fs=21)
o.append(ec3.html())
o.append(tag(ec3.left + 40, ec3.top + ec3.h + 40, "↑ notFound()를 부른 page와 같은 [id] 폴더에 둬요", NF, 1, 26, lead=False))
o.append(ec3.boxw(2, ec3.find("← 메뉴 목록"), "← 메뉴 목록", NF))
bn1 = bshot(1160, 196, 664, "nf_custom", "localhost:3000/menu/99", h_css=240, attrs=rise(2))
bn2 = bshot(1160, 196 + bn1.h + 40, 664, "nf_abc", "localhost:3000/menu/abc", h_css=240, attrs=rise(3))
o.append(bn1.html())
o.append(bn2.html())
o.append(spot(4, *bn1.rect(pr("nf_custom", "", "main"), 0)))
o.append(spot_off(5))
o.append(why("없는 화면을 파일로 두면 page는 notFound() 한 줄만 부르고, 안내 모양은 한 곳에서 고쳐요", 5))
W("nf3", o, "기본 404 안내는 영어라 손님에게 낯설어요. [id] 폴더에 not-found.tsx를 만들고 찾는 메뉴가 없어요와 메뉴 목록으로 돌아가는 링크를 그려요. 이제 99번도, 숫자가 아닌 abc도 같은 안내가 떠요. page는 notFound를 부르기만 하고, 안내 모양은 이 파일에서만 고쳐요. not-found.tsx는 매개변수를 받지 않아요." + PRET + SHOT)

o = [sec("nf4")] + head(P5, "아예 없는 주소는 맨 위 app/not-found.tsx가 받아요")
bx1 = bshot(96, 236, 820, "nf_nothing_sq", "localhost:3000/nothing", h_css=230)
o.append(bx1.html())
o.append(p(f"position:absolute;left:96px;top:190px;font-size:28px;font-weight:700;color:{GRAY}", "app/not-found.tsx가 없을 때"))
bx2 = bshot(1004, 236, 820, "nfr_nothing", "localhost:3000/nothing", h_css=230, attrs=SLIDE(2, 60, 0))
o.append(bx2.html())
o.append(p(f"position:absolute;left:1004px;top:190px;font-size:28px;font-weight:700;color:{NF}", "app/not-found.tsx를 만든 뒤", fade(2)))
o.append(spot(3, *bx2.rect(pr("nfr_nothing", "", "main"), 0)))
o.append(spot_off(4))
th6, ys6, _ = tree(96, 236 + bx1.h + 50, 820, [(0, "app", "open"), (1, "menu", "open"), (2, "[id]", "open"), (3, "not-found.tsx", "tsx", NF), (1, "not-found.tsx", "tsx", NF)], fs=24, attrs=rise(4))
o.append(th6)
o.append(tag(940, ys6[3], "/menu/99처럼 notFound()를 부른 곳에서 가장 가까운 파일", NF, 4, 26))
o.append(tag(940, ys6[4], "어느 폴더에도 맞지 않는 주소 (/nothing)", NF, 5, 26))
W("nf4", o, "page.tsx가 어디에도 없는 주소, 예를 들어 /nothing을 열면 어떨까요. 맞는 폴더가 없으니 [id] 폴더의 not-found.tsx는 쓰이지 않고, 왼쪽처럼 기본 404가 떠요. 맨 위 app 폴더에 not-found.tsx를 하나 더 만들면 없는 주소예요와 홈으로 링크가 떠요. notFound를 부르면 가장 가까운 not-found.tsx가, 아무 데도 맞지 않는 주소는 app/not-found.tsx가 받아요. /menu/99는 그대로 찾는 메뉴가 없어요가 떠요." + PRET + SHOT)

# =====================================================================================================================
# Part 6: traps and real cases
# =====================================================================================================================
o = [sec("tr1")] + head(P6, "이름이 한 글자만 달라도 Next.js는 그 파일을 모른 척해요")
COLS = [(96, "menu/Loading.tsx", "대문자 L", LD), (990, "menu/loading.tsx", "export default를 뺐어요", LD)]
for k, (x, f, why_, c) in enumerate(COLS):
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x}px;top:196px;width:834px;display:flex;flex-direction:column;gap:6px">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{c}", e(f)) + p(f"font-size:24px;color:{SUB}", e(why_)) + '</div>')
t2 = bshot(96, 320, 834, "Loading_nav", "localhost:3000/menu", h_css=230, attrs=rise(1))
t3 = ovcut(990, 320, 834, "load_noexport", "localhost:3000/menu", h_css=118, attrs=rise(2))
for b_ in (t2, t3):
    o.append(b_.html())
RES_ = [("메뉴를 눌러도 2초 동안 홈 그대로예요", t2), ("The default export is not a React Component", t3)]
for k, (txt, b_) in enumerate(RES_):
    o.append(p(f"position:absolute;left:{COLS[k][0]}px;top:{320 + b_.h + 26}px;width:834px;font-size:26px;font-weight:700;line-height:1.45;color:{ER}", e(txt), fade(1 + k)))
o.append(note(96, 860, 1728, "파일 이름은 모두 소문자 그대로, 확장자는 .tsx, 안에는 export default 함수 하나예요", INK, 28, fade(4)))
W("tr1", o, "특수 파일은 이름이 정확해야 해요. 3강에서 대문자 Page.tsx는 404가 된다고 봤어요. 다른 특수 파일도 같아요. menu 폴더의 loading을 Loading.tsx로 적으면 오류는 없지만 그냥 무시돼서 3파트의 2초 동안 그대로인 장면이 돌아와요. 이름이 맞아도 export default를 빼면 개발 서버가 The default export is not a React Component라고 알려 줘요. Mac은 대소문자를 가리지 않는 폴더라 다른 결과가 나올 수도 있어요. 캡처는 리눅스에서 했어요." + SHOT + OVL)

o = [sec("tr2")] + head(P6, "맨 위 app/layout.tsx는 지울 수 없고, html과 body를 꼭 그려요")
eh = ed("no_html", "app/layout.tsx", left=96, top=196, w=900, fs=19, a=[k for k, l in enumerate(L("no_html", "app/layout.tsx")) if "RootLayout" in l][0])
o.append(eh.html())
o.append(eh.tint(1, eh.find("<div className"), 1, ER, 0.35))
o.append(eh.tint(1, len(eh.lines) - 3, 1, ER, 0.35))
o.append(tag(eh.left + 40, eh.top + eh.h + 40, "↑ html과 body 대신 div로 감쌌어요", ER, 1, 26, lead=False))
h1_ = ovcut(1060, 196, 764, "no_html", "localhost:3000/", h_css=140, attrs=rise(2))
o.append(h1_.html())
h2_ = ovcut(1060, 196 + h1_.h + 60, 764, "no_layout", "localhost:3000/about", h_css=112, attrs=rise(3))
o.append(h2_.html())
o.append(p(f"position:absolute;left:1060px;top:{196 + h1_.h + 16}px;width:764px;font-size:24px;color:{SUB}", "html과 body가 없을 때", fade(2)))
o.append(p(f"position:absolute;left:1060px;top:{196 + h1_.h + 60 + h2_.h + 16}px;width:764px;font-size:24px;color:{SUB}", "app/layout.tsx를 지웠을 때", fade(3)))
W("tr2", o, "맨 위 app/layout.tsx는 특별한 규칙이 둘 있어요. 첫째, 페이지 전체를 그리는 파일이라 html과 body 태그를 꼭 그려야 해요. HTML과 CSS 1강에서 HTML 뼈대를 배운 그 태그예요. div로 바꾸면 Missing html and body tags in the root layout이 떠요. 둘째, 이 파일은 지울 수 없어요. 지우면 page.tsx doesn't have a root layout이라고 하며 멈춰요. Next.js 16.5.1은 지운 파일을 다시 만들어 주지 않으니 git으로 되돌리거나 다시 적어요. 폴더 안의 layout, 예를 들어 app/menu/layout.tsx는 html과 body 없이 {children}만 감싸면 돼요." + PRET + OVL)

o = [sec("ex1")] + head(P6, "실제 상황 1 · 메뉴 상세 폴더를 완성해요")
th7, ys7, th7h = tree(96, 196, 560, [(0, "app", "open"), (1, "layout.tsx", "tsx", LY), (1, "not-found.tsx", "tsx", NF), (1, "menu", "open"),
                                       (2, "error.tsx", "tsx", ER), (2, "loading.tsx", "tsx", LD), (2, "page.tsx", "tsx", PG), (2, "[id]", "open"),
                                       (3, "loading.tsx", "tsx", LD), (3, "not-found.tsx", "tsx", NF), (3, "page.tsx", "tsx", PG)], fs=24)
o.append(th7)
EXS = [("final_id", "localhost:3000/menu/3", "3번: 모카 5500원", PG), ("nf_custom", "localhost:3000/menu/99", "99번: 찾는 메뉴가 없어요", NF)]
for k, (sh_, url, txt, c) in enumerate(EXS):
    x = 720 + k * 564
    b_ = bshot(x, 196, 540, sh_, url, h_css=250, attrs=rise(1 + k))
    o.append(b_.html())
    o.append(p(f"position:absolute;left:{x}px;top:{196 + b_.h + 20}px;width:540px;font-size:26px;font-weight:700;color:{c}", e(txt), fade(1 + k)))
RULES = [("loading", "번호를 받는 동안 '메뉴를 찾는 중이에요…'"), ("error", "서버가 꺼지면 위 menu 폴더의 error.tsx가 받아요"), ("not-found", "없는 번호는 notFound()로 [id]의 not-found.tsx")]
for k, (kind, txt) in enumerate(RULES):
    o.append(p(f"position:absolute;left:720px;top:{640 + k * 76}px;width:1104px;font-size:28px;line-height:1.4;color:{INK}", f'<b style="color:{FC[kind]};font-family:{MONO}">{kind}</b>&nbsp; ' + e(txt), fade(3 + k)))
W("ex1", o, "배운 것을 모아 메뉴 상세 폴더를 완성해요. [id] 폴더에 page, loading, not-found 세 파일을 둬요. 번호를 받는 동안은 메뉴를 찾는 중이에요가 보이고, 3번은 모카 5500원이 보여요. 없는 99번은 notFound를 불러 찾는 메뉴가 없어요가 떠요. [id]에는 error.tsx가 없지만 바로 위 menu 폴더의 error.tsx가 받아 줘요. 맨 위 app에는 루트 layout과 아무 데도 맞지 않는 주소를 받는 not-found가 있어요. 이 모양 그대로 5강에서 이어 가요." + SHOT)

o = [sec("ex2")] + head(P6, "실제 상황 2 · 이럴 때는 어느 폴더에 어떤 파일을 만들까요")
QZ = [("모든 페이지 맨 아래에 가게 전화번호를 넣고 싶어요", "app/layout.tsx", "layout"), ("주소 /order에서 주문 안내를 보여 주고 싶어요", "app/order/page.tsx", "page"),
      ("메뉴 목록이 느려서 기다리는 동안 안내가 필요해요", "app/menu/loading.tsx", "loading"), ("메뉴 서버가 꺼졌을 때 다시 시도 버튼을 주고 싶어요", 'app/menu/error.tsx + "use client"', "error"),
      ("틀린 주소를 열면 홈으로 가는 링크를 주고 싶어요", "app/not-found.tsx", "not-found")]
for k, (q, a_, kind) in enumerate(QZ):
    y = 210 + k * 140
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:70px;font-size:40px;font-weight:900;color:{GRAY}", str(k + 1))
             + p(f"width:960px;font-size:30px;color:{INK}", e(q)) + '</div>')
    o.append(p(f"position:absolute;left:1130px;top:{y + 38}px;font-family:{MONO};font-size:28px;font-weight:700;color:{FC[kind]};white-space:nowrap", e(a_), rise(1 + k)))
W("ex2", o, "상황을 보고 어느 폴더에 어떤 파일을 만들지 먼저 답해 보고 넘겨요. 모든 페이지에 같이 보일 전화번호는 app/layout.tsx예요. 새 주소 /order는 order 폴더의 page.tsx예요. 메뉴 목록을 기다리는 안내는 menu 폴더의 loading.tsx예요. 메뉴 서버가 꺼졌을 때는 menu 폴더의 error.tsx이고 맨 위에 use client를 붙여요. 틀린 주소에는 app 바로 아래 not-found.tsx예요. 폴더가 그 파일이 맡는 범위를 정하고, 파일 이름이 맡는 순간을 정해요.")

# =====================================================================================================================
# recap
# =====================================================================================================================
o = [sec("recap")] + head("정리", "파일 다섯 개, 언제 보이고 없으면 어떻게 되나요")
RC5 = [("page.tsx", "page", "그 주소의 화면", "폴더가 있어도 404", "컴포넌트 하나"), ("layout.tsx", "layout", "늘 바깥의 틀, 이동해도 그대로", "페이지마다 메뉴 줄 복사", "App이 Header를 그림"),
       ("loading.tsx", "loading", "page를 기다리는 동안", "누르고 2초 동안 그대로", "loading state"), ("error.tsx", "error", "page에서 오류가 났을 때 · \"use client\"", "메뉴 줄까지 사라짐", "try / catch, error state"),
       ("not-found.tsx", "not-found", "notFound()나 없는 주소일 때", "Next.js 기본 404 (영어)", "직접 if로 그림")]
hdr = f'<div style="height:64px;display:flex;flex-direction:row;align-items:center">' + "".join(p(f"width:{w_}px;font-size:24px;font-weight:700;color:{GRAY}", t_) for t_, w_ in (("파일", 330), ("언제 보여요", 560), ("없으면", 460), ("React 14강에서는", 378))) + '</div>'
rows_ = []
for f, kind, when, without, r93 in RC5:
    rows_.append(f'<div style="height:118px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                 + p(f"width:330px;font-family:{MONO};font-size:30px;font-weight:700;color:{FC[kind]}", f)
                 + p(f"width:560px;font-size:28px;color:{INK}", e(when))
                 + p(f"width:460px;font-size:26px;color:{SUB}", e(without))
                 + p(f"width:378px;font-size:26px;color:{SUB}", e(r93)) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px">{hdr}</div>')
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:260px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(p(f"position:absolute;left:96px;top:880px;width:1728px;font-size:28px;color:{INK}", f'다음 5강에서는 error.tsx에 붙인 <b style="color:{ER}">"use client"</b>가 무엇인지, 서버 컴포넌트와 함께 배워요', fade(2)))
W("recap", o, "오늘 배운 파일 다섯 개를 정리해요. page는 그 주소의 화면이고, 없으면 폴더가 있어도 404예요. layout은 늘 바깥에 있는 틀이라 페이지를 옮겨도 그대로예요. loading은 page를 기다리는 동안 보이고, React 14강의 loading state를 대신해요. error는 page에서 오류가 났을 때 보이고, 맨 위에 use client가 필요해요. React 14강의 try와 catch, error state를 대신해요. not-found는 notFound를 부르거나 없는 주소일 때 보여요. 다음 5강에서는 use client가 무엇인지 서버 컴포넌트와 함께 배워요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", RC, "왜 필요한가", "why", "big2"), ("Home", PG, "page와 layout", "pg2", "ly4"), ("Clock", LD, "loading", "lo0", "lo4"),
         ("Warning", ER, "error", "er1", "er5"), ("Search", NF, "not-found", "nf1", "nf4"), ("Star", GR, "함정과 실제 상황", "tr1", "ex2")]
for i, (_, _, h, a_, _) in enumerate(PARTS[1:], 2):
    SECTIONS[f"p{i}"] = {"description": h, "start": a_}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["wrap"] = {"description": "정리", "start": "recap"}
want = ["cover", "toc", "why", "why2", "big", "big2", "pg2", "pg3", "ly2", "ly3", "ly4", "lo0", "lo1", "lo2", "lo3", "lo4",
        "er1", "er2", "er3", "er4", "er5", "nf1", "nf2", "nf3", "nf4", "tr1", "tr2", "ex1", "ex2", "recap"]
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
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page["recap"]}쪽은 다섯 파일 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 메뉴를 서버에서 받을 때 생기는 세 장면과 다섯 파일의 큰 그림을 봐요. 2파트는 주소의 화면인 page와 늘 있는 틀인 layout이에요. 3파트는 기다리는 동안의 loading, 4파트는 실패했을 때의 error, 5파트는 찾는 것이 없을 때의 not-found예요. 6파트는 이름을 틀렸을 때와 루트 레이아웃의 규칙, 실제 상황 두 가지예요. 마지막 장은 다섯 파일 정리예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-14T05:00:00Z"}, "lists": "js", "title": "App Router 특수 파일", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
