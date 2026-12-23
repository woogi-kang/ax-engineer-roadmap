# Slides of deck 120. Run through gen.py, which defines the helpers and loads tools/out/res.json as RES.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 비교", "5. 오류와 함정", "6. 실제 상황"
R = RES
W119, POLL, F120, MINI = R["why119"], R["poll119"], R["f120"], R["mini"]
CNT, LEAK = R["count-count"], R["count-leak"]
ADM = "localhost:3000/admin/orders"
MY = "localhost:3000/my-orders"


def tlines(text):
    """Terminal rows from a saved transcript: '$ ' lines are commands, '#' lines are notes."""
    out = []
    for l in text.split("\n"):
        if l.startswith("$ "):
            out.append(("cmd", l[2:]))
        elif l.startswith("#"):
            out.append(("dim", l))
        elif "permission-denied" in l or "Property userId" in l or l.startswith("4"):
            out.append(("err", l))
        else:
            out.append(("out", l))
    return out


def cells(t, n):
    """t를 화면 폭 n칸마다 꺾어요. 한글은 두 칸이에요."""
    import unicodedata
    out, cur, w = [], "", 0
    for ch in t:
        c = 2 if unicodedata.east_asian_width(ch) in "WF" else 1
        if w + c > n:
            out.append(cur)
            cur, w = "", 0
        cur, w = cur + ch, w + c
    return out + [cur]


def sec_s(s):
    return f"{s / 1000:.1f}초"


def rows_shot(left, top, w, shot, url, h=340, tid=None, attrs=""):
    """The orders list of /admin/orders or /my-orders: nav, title and up to two rows (css y 0..h)."""
    return Shot(left, top, w, shot, url, (0, 0, 1000, h), tid=tid, attrs=attrs)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#C9B8F5;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Firebase 4강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">실시간 주문 현황<br>만들기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">주문이 바뀌면 열려 있는 화면이<br>새로 고치지 않아도 바뀌어요</p>']
CX = 1180
cov.append(nbox(CX + 170, 150, 300, 140, "Firestore", "#B9A6F2", "orders", 2, fs=34, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(CX, 650, 300, 150, "관리자 화면", "#5BC48A", "모든 주문", 3, fs=32, fill="#252C3A", subc="#C9D2E3"))
cov.append(nbox(CX + 340, 650, 300, 150, "손님 화면", "#5BC48A", "내 주문", 3, fs=32, fill="#252C3A", subc="#C9D2E3"))
cov.append(arrow(CX + 290, 300, CX + 160, 640, "#B9A6F2", 3, 4, 18))
cov.append(arrow(CX + 350, 300, CX + 480, 640, "#B9A6F2", 3, 4, 18))
cov.append(label(CX + 320, 470, "onSnapshot", "#F6F5F1", 3, 26, bg="#3A3150"))
W("cover", cov, "오늘은 주문 현황을 실시간으로 바꿔요. 3강까지 만든 카페는 관리자가 주문을 완료로 바꿔도 손님 화면이 새로 고치기 전까지 그대로예요. Firestore의 onSnapshot으로 주문 문서를 지켜보면, 문서가 바뀔 때마다 Firestore가 열려 있는 화면에 바뀐 내용을 보내 줘요. 관리자 화면은 모든 주문을, 손님 화면은 내 주문을 지켜봐요. 모든 주문을 읽으려면 관리자 표시가 필요해서, 관리자 표시를 붙이는 방법도 같이 봐요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "관리자가 완료로 바꿔도 손님 화면은 그대로예요")
WC = (20, 90, 960, 160)
sa = Shot(96, 196, 1300, "f119-admin-after", ADM, WC, tid="w-a")
o.append(sa.html())
o.append(box(1, *sa.rect((909, 183, 35, 28), 8), BRW, 4, 8))
o.append(tag(1440, 196 + sa.h / 2, "관리자: 1번을 완료로 바꿨어요", BRW, 1, 30, lead=False, w=384))
sc = Shot(96, 500, 1300, "f119-my-after10s", MY, WC, tid="w-c")
o.append(sc.html())
o.append(box(2, *sc.rect((302, 182, 52, 26), 8), ERRC, 4, 8))
o.append(tag(1440, 500 + 100, "손님: 10초 뒤에도 준비 중", ERRC, 2, 30, lead=False, w=384))
o.append(shake(2, "w-c"))
sr = Shot(96, 500, 1300, "f119-my-reload", MY, WC, tid="w-r", attrs=fade(3))
o.append(sr.html())
o.append(box(3, *sr.rect((302, 182, 31, 26), 8), BRW, 4, 8))
o.append(tag(1440, 500 + 200, "새로 고쳐야 완료가 보여요", BRW, 3, 30, lead=False, w=384))
o.append(note(96, 830, 1728, "3강의 MyOrders는 화면을 열 때 getDocs로 한 번만 읽어요. 그 뒤에 바뀐 것은 몰라요.", INK, 30, fade(4)))
W("why", o, "3강까지 만든 카페에서 두 창을 나란히 열어 봤어요. 왼쪽은 관리자 owner@example.com의 /admin/orders, 오른쪽은 손님 a@example.com의 /my-orders예요. 관리자가 1번 주문을 완료로 바꿨는데, 10초를 기다려도 손님 화면은 준비 중이에요. 손님이 새로 고쳐야 완료가 보여요. 3강의 MyOrders는 화면을 열 때 getDocs로 주문을 한 번 읽고 끝이라서, 그 뒤에 바뀐 것은 몰라요. 반대로 손님이 새 주문을 넣어도 관리자 화면에 바로 뜨지 않아요. 카페에서는 음료가 나왔는지, 새 주문이 들어왔는지 바로 알아야 해요." + LOCAL, ("p1", "왜 필요한가"))

o = [sec("why2")] + head(P1, "Next.js 17강처럼 5초마다 다시 받으면 늦고, 바뀐 게 없어도 물어봐요")
ea = ed("poll", "components/OrderAdmin.tsx", left=96, top=196, w=900, fs=24, a=7, b=12)
o.append(ea.html())
o.append(ea.under(1, ea.find("refetchInterval"), "refetchInterval: 5000", ERRC, 5))
gets = R["poll119-gets"][:6]
th, hh, tc = term(96, 196 + ea.h + 40, 900, [("dim", "# npm run dev 터미널, 주문이 바뀌지 않았는데도")] + [("out", g.split(" (")[0]) for g in gets] + [("dim", "…")], 22, "터미널 · next dev", tid="w2-t")
o.append(th)
o.append(tint(2, 96 + 16, tc(1) - 17, 868, 6 * 33, ERRC, 0.16))
o.append(f'<p{fade(2)} style="position:absolute;left:1080px;top:196px;font-size:26px;font-weight:700;color:{SUB}">60초 동안 /api/orders 요청</p>')
o.append(f'<p{COUNT(2)} style="position:absolute;left:1080px;top:244px;font-size:120px;font-weight:900;line-height:1.45;color:{ERRC}">{POLL["inMinute"]}번</p>')
o.append(f'<p{fade(3)} style="position:absolute;left:1080px;top:440px;font-size:26px;font-weight:700;color:{SUB}">새 주문이 관리자 화면에 보이기까지</p>')
for k, d in enumerate(POLL["delays"]):
    y = 490 + k * 90
    o.append(f'<div{WIPE(3)}{DELAY(k * 120)} style="position:absolute;left:1080px;top:{y}px;width:{d["ms"] / 5000 * 640:.0f}px;height:56px;border-radius:8px;background:{DATA}"></div>')
    o.append(p(f"position:absolute;left:{1080 + d['ms'] / 5000 * 640 + 18:.0f}px;top:{y + 8}px;font-size:30px;font-weight:900;color:{INK}", f"{d['id']}번 {sec_s(d['ms'])}", fade(3)))
o.append(note(1080, 780, 744, "주문이 5초 사이 어디에 들어왔는지에 따라 1초에서 5초까지 늦어요.", SUB, 26, fade(4)))
o.append(why("refetchInterval: 정해진 간격마다 같은 요청을 다시 보내요(Next.js 17강)."))
W("why2", o, "Next.js 17강에서는 주문 현황을 refetchInterval 5000으로 5초마다 다시 받았어요. 3강의 OrderAdmin에 같은 줄을 넣고 관리자 화면을 열어 둔 채 60초를 쟀어요. 주문이 하나도 바뀌지 않았는데 /api/orders 요청이 11번 갔어요. 요청마다 서버는 Firestore에서 주문 문서를 전부 읽어요. 그 사이 손님 화면에서 주문을 세 번 넣었더니, 관리자 화면에 보이기까지 4.4초, 4.5초, 1.0초가 걸렸어요. 5초 사이 어디에서 주문이 들어왔는지에 따라 달라요. 간격을 줄이면 덜 늦지만 요청이 더 늘어요. 바뀐 게 있을 때만 알려 주면 두 문제가 같이 풀려요." + LOCAL)

o = [sec("big")] + head(P1, "Firestore가 바뀐 문서를 지켜보는 화면에 보내 줘요")
o.append(f'<div{fade(1)} style="position:absolute;left:760px;top:236px;width:420px;height:300px;border:3px dashed #CBBDF0;border-radius:22px"></div>')
o.append(sat_label(786, 250, "Firebase 프로젝트", FIRE, fade(1), 24))
o.append(nbox(800, 300, 340, 200, "Firestore", FIRE, "orders 컬렉션", 1, "b-fs", 40))
o.append(nbox(96, 300, 380, 200, "관리자 화면", BRW, "모든 주문 지켜보기", 2, "b-ad", 34))
o.append(nbox(1444, 300, 380, 200, "손님 화면", BRW, "내 주문 지켜보기", 2, "b-my", 34))
o.append(arrow(800, 360, 486, 360, FIRE, 2, 5, 18, wipe=True))
o.append(arrow(1140, 360, 1434, 360, FIRE, 2, 5, 18, wipe=True))
o.append(label(640, 320, "onSnapshot", FIRE, 2, 24))
o.append(label(1290, 320, "onSnapshot", FIRE, 2, 24))
o.append(nbox(800, 700, 340, 170, "Next 서버", NXS, "Admin SDK", 3, "b-nx", 36))
o.append(svgpath("pth1", "M286,500 L286,785 L800,785"))
o.append(f'<svg{WIPE(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M286,500 L286,785 L790,785" fill="none" stroke="{NXS}" stroke-width="5" stroke-linecap="round"/></svg>')
o.append(arrow(740, 785, 798, 785, NXS, 3, 5, 18))
o.append(label(540, 830, "완료로 바꾸기 · PATCH", NXS, 3, 24))
o.append(arrow(970, 700, 970, 510, DATA, 4, 5, 18, wipe=True))
o.append(label(1060, 600, "문서 고치기", DATA, 4, 24, False))
o.append(svgpath("pth2", "M1140,420 L1444,420"))
o.append(dot(1290, 420, "1번 · 완료", DATA, PATH(5, "pth2")))
o.append(svgpath("pth3", "M800,420 L476,420"))
o.append(dot(640, 420, "1번 · 완료", DATA, PATH(5, "pth3")))
o.append(caption(920, "읽기는 화면이 직접 지켜보고, 쓰기는 지금처럼 서버가 해요.", 6, INK, 32))
W("big", o, "오늘의 큰 그림이에요. 관리자 화면과 손님 화면이 Firestore의 orders 컬렉션을 onSnapshot으로 지켜봐요. 관리자는 모든 주문, 손님은 자기 주문만 지켜봐요. 관리자가 완료로 바꾸기를 누르면 지금처럼 PATCH 요청이 Next 서버로 가고, 서버의 Admin SDK가 문서를 고쳐요. 문서가 바뀌면 Firestore가 그 문서를 지켜보는 화면 모두에 바뀐 내용을 보내요. 화면은 받은 대로 다시 그려요. 누가 5초마다 물어보지 않아도 돼요. 쓰기를 서버가 맡는 것은 2강, 3강과 같아요. 색은 브라우저 초록, Next 서버 파랑, Firebase 보라, 문서 주황이에요.")

# =====================================================================================================================
# Part 2: the smallest example
# =====================================================================================================================
o = [sec("mini1")] + head(P2, "문서 하나를 onSnapshot으로 지켜봐요")
ea = ed("practice", "listen-menu.mjs", left=96, top=196, w=1260, fs=29, a=11, b=20, path="next-cafe › scripts › listen-menu.mjs")
o.append(ea.html())
o.append(ea.boxw(1, 1, "onSnapshot", FIRE))
o.append(ea.under(1, 1, 'doc(db, "menus", "1")', DATA, 5))
o.append(tag(1390, ea.cy(1), "지켜볼 문서", DATA, 1, 28))
o.append(ea.lsp(2, 2, 2, BRW))
o.append(tag(1390, ea.cy(3), "바뀔 때마다 불리는 함수", BRW, 2, 28))
o.append(ea.boxw(3, 1, "const stop", AUTH))
o.append(ea.lsp(3, 5, 1, AUTH))
o.append(tag(1390, ea.cy(5), "돌려받은 함수로 끊어요", AUTH, 3, 28))
o.append(lspot_off(4))
o.append(note(96, 196 + ea.h + 40, 1260, "첫 알림은 지금 내용이에요. 그다음부터는 문서가 바뀔 때마다 한 번씩 불려요.", INK, 30, fade(4)))
o.append(why("onSnapshot(대상, 함수): 지켜보기를 시작하고, 끊는 함수를 돌려줘요."))
W("mini1", o, "가장 작은 예제부터 봐요. scripts/listen-menu.mjs는 menus 컬렉션의 1번 문서를 지켜봐요. onSnapshot의 첫 칸은 지켜볼 대상, 둘째 칸은 바뀔 때마다 불릴 함수예요. Firestore 문서에 따르면 첫 호출은 지금 내용으로 바로 오고, 그다음부터는 내용이 바뀔 때마다 한 번씩 와요. onSnapshot은 구독을 끊는 함수를 돌려줘요. 여기서는 stop에 받아 두고, 세 번째 알림에서 stop()을 불러 끊어요. 파일 위쪽은 1강의 hello 스크립트처럼 에뮬레이터 8080에 붙는 세 줄이에요. 전체 코드는 README의 실습 2에 있어요.", ("p2", "가장 작은 예제"))

o = [sec("mini2")] + head(P2, "다른 터미널에서 값을 바꾸면 바로 알림이 와요")
lines = [("cmd", "node scripts/listen-menu.mjs")]
for l in MINI["lines"]:
    lines.append(("ok" if "알림" in l["l"] else "dim", l["l"]))
th, hh, tc = term(96, 196, 860, lines, 30, "터미널 1 · 지켜보기", tid="m-t1")
o.append(th)
rl = [("cmd", "node --env-file=.env.local scripts/change-price.mjs 1 4800"), ("out", MINI["changes"][0]["out"]),
      ("cmd", "node --env-file=.env.local scripts/change-price.mjs 1 5000"), ("out", MINI["changes"][1]["out"]),
      ("cmd", "node --env-file=.env.local scripts/change-price.mjs 1 5200"), ("out", MINI["changes"][2]["out"])]
th2, hh2, tc2 = term(1000, 196, 824, rl, 21, "터미널 2 · 값 바꾸기", tid="m-t2")
o.append(th2)
o.append(link(1, 1000, tc2(1), 880, tc(2), FIRE, 4))
o.append(link(2, 1000, tc2(3), 880, tc(3), FIRE, 4))
o.append(box(3, 1000 + 18, tc2(5) - 18, 560, 36, ERRC, 4, 8))
o.append(tag(96, 196 + hh + 50, "5200원으로 바꿨을 때는 알림이 없어요. 이미 stop()으로 끊었어요.", ERRC, 3, 28, lead=False, w=1728))
# timeline of the run
T0, TW = 96, 1728
TMAX = 8500
ty = 760
o.append(f'<div{fade(4)} style="position:absolute;left:{T0}px;top:{ty}px;width:{TW}px;height:4px;background:{LINE}"></div>')
for c in MINI["changes"]:
    x = T0 + c["start"] / TMAX * TW
    o.append(p(f"position:absolute;left:{x - 60:.0f}px;top:{ty + 18}px;width:120px;text-align:center;font-family:{MONO};font-size:24px;font-weight:700;color:{DATA}", f'{c["price"]}원', fade(4)))
    o.append(f'<div{fade(4)} style="position:absolute;left:{x - 6:.0f}px;top:{ty - 4}px;width:12px;height:12px;border-radius:50%;background:{DATA}"></div>')
for l in MINI["lines"]:
    if "알림" not in l["l"]:
        continue
    x = T0 + l["at"] / TMAX * TW
    o.append(f'<div{fade(4)} style="position:absolute;left:{x - 3:.0f}px;top:{ty - 56}px;width:6px;height:50px;background:{BRW}"></div>')
    o.append(p(f"position:absolute;left:{x - 60:.0f}px;top:{ty - 92}px;width:120px;text-align:center;font-family:{MONO};font-size:24px;font-weight:700;color:{BRW}", sec_s(l["at"]), fade(4)))
o.append(sat_label(T0, ty + 70, "초록: 알림을 받은 때 · 주황: 값을 바꾸기 시작한 때 (지켜보기를 켠 뒤 시간)", GRAY, fade(4), 24))
W("mini2", o, "터미널 두 개로 실행해 봤어요. 터미널 1에서 listen-menu.mjs를 켜면 0.3초쯤에 첫 알림이 와요. 지금 값인 아메리카노 4500원이에요. 터미널 2에서 change-price.mjs로 가격을 4800원으로 바꾸면, 바꾸는 명령이 끝나기도 전에 두 번째 알림이 와요. 5000원으로 바꾸면 세 번째 알림이 오고, 그 자리에서 stop()을 불러서 구독을 끊었어요. 그 뒤 5200원으로 바꿨는데 터미널 1에는 아무것도 찍히지 않아요. 아래 줄은 지켜보기를 켠 때부터 잰 시간이에요. 값을 바꾸고 알림이 오기까지 1초가 안 걸렸어요." + LOCAL)

o = [sec("myorders")] + head(P2, "MyOrders의 getDocs를 onSnapshot으로 바꿔요")
ea = ed("f120", "components/MyOrders.tsx", left=96, top=196, w=1290, fs=23, a=27, b=38)
o.append(ea.html())
k = ea.find("stopOrders = onSnapshot(")
o.append(ea.lsp(1, k, 8, FIRE))
o.append(tag(1420, ea.cy(k), "getDocs 자리에 onSnapshot", FIRE, 1, 26, w=404))
k2 = ea.find("setOrders(list")
o.append(tag(1420, ea.cy(k2), "바뀔 때마다 화면을 다시 그려요", BRW, 2, 26, w=404))
o.append(ea.tint(2, k2, 1, BRW))
k3 = ea.find("(e) => setError")
o.append(ea.tint(3, k3, 1, ERRC))
o.append(tag(1420, ea.cy(k3), "규칙에 막히면 여기로 와요", ERRC, 3, 26, w=404))
o.append(lspot_off(4))
o.append(note(96, 196 + ea.h + 36, 1728, "where userId는 3강과 같아요. 보안 규칙이 내 주문만 허락하니까 쿼리도 같은 조건이에요.", INK, 28, fade(4)))
o.append(why("onSnapshot(쿼리, 성공 함수, 오류 함수): 오류는 try 대신 셋째 칸으로 받아요."))
W("myorders", o, "components/MyOrders.tsx에서 getDocs를 onSnapshot으로 바꿨어요. 쿼리는 3강과 같은 where userId예요. 보안 규칙이 내 주문만 허락하니까 쿼리도 같은 조건이에요. 둘째 칸의 함수는 처음 한 번, 그리고 내 주문 문서가 바뀔 때마다 불려요. 받은 문서를 번호가 큰 순서로 정렬해서 setOrders에 넣으면 화면이 다시 그려져요. getDocs는 await로 기다렸다가 try로 오류를 잡았는데, onSnapshot은 기다리지 않고 바로 돌아와요. 그래서 오류는 셋째 칸의 함수로 받아요. 보안 규칙에 막히면 이 함수가 불려요. 5파트에서 실제로 막혀 봐요." + PRET)

o = [sec("cleanup")] + head(P2, "화면을 떠날 때 두 구독을 모두 끊어요")
ea = ed("f120", "components/MyOrders.tsx", left=96, top=196, w=1100, fs=21, a=19, b=30, tid="c-ed")
o.append(ea.html())
eb = ed("f120", "components/MyOrders.tsx", left=96, top=196 + ea.h + 20, w=1100, fs=21, a=38, b=44, tid="c-ed2")
o.append(eb.html())
ka = ea.find("const stopAuth")
kb = ea.find("stopOrders();")
ko = ea.find("stopOrders = onSnapshot")
kc = eb.find("return () => {")
o.append(ea.boxw(1, ka, "stopAuth", AUTH))
o.append(tag(1230, ea.cy(ka), "로그인 상태 구독", AUTH, 1, 26))
o.append(ea.boxw(2, ko, "stopOrders", FIRE))
o.append(tag(1230, ea.cy(ko), "주문 구독", FIRE, 2, 26))
o.append(ea.lsp(3, kb, 1, DATA))
o.append(tag(1230, ea.cy(kb) + 60, "22줄: 계정이 바뀌면 이전 주문 구독부터 끊어요", DATA, 3, 26, lead=False, w=594))
o.append(eb.lsp(4, kc, 4, BRW))
o.append(tag(1230, eb.cy(kc + 1), "화면을 떠나면 둘 다 끊어요", BRW, 4, 26))
o.append(lspot_off(5))
o.append(why("useEffect가 돌려준 함수는 화면에서 빠질 때 React가 불러요."))
W("cleanup", o, "MyOrders에는 구독이 두 개예요. onAuthStateChanged는 로그인 상태를 지켜보는 구독이고, 끊는 함수를 stopAuth에 받아요. 그 안의 onSnapshot은 주문을 지켜보는 구독이고, stopOrders에 받아요. 로그인 상태가 바뀌어 함수가 다시 불리면 먼저 stopOrders()로 이전 계정의 주문 구독을 끊고 새로 지켜봐요. useEffect가 돌려준 함수는 이 화면이 빠질 때 React가 불러요. 이 안에서 두 구독을 모두 끊어요. 이 정리 함수를 빠뜨리면 어떻게 되는지는 5파트에서 숫자로 봐요." + PRET)

# =====================================================================================================================
# Part 3: one by one
# =====================================================================================================================
o = [sec("admin1")] + head(P3, "OrderAdmin은 useQuery 대신 모든 주문을 지켜봐요")
eb = ed("f119", "components/OrderAdmin.tsx", left=96, top=196, w=860, fs=21, a=6, b=17, tid="a1-old")
o.append(eb.html())
o.append(sat_label(96, 196 + eb.h + 14, "3강 · 화면을 열 때 /api/orders를 받아요", GRAY, "", 22))
o.append(eb.tint(1, eb.find("useQuery({"), 4, ERRC, 0.25))
o.append(eb.tint(1, eb.find("onSuccess"), 1, ERRC, 0.25))
ea = ed("f120", "components/OrderAdmin.tsx", left=1000, top=196, w=824, fs=21, a=13, b=27, tid="a1-new")
o.append(ea.html())
o.append(sat_label(1000, 196 + ea.h + 14, "4강 · orders 컬렉션을 지켜봐요", FIRE, "", 22))
kq = ea.find("orderBy(")
o.append(ea.tint(2, kq, 1, FIRE, 0.3))
o.append(ea.under(2, kq, 'orderBy("id", "desc")', DATA, 4))
o.append(ea.tint(3, ea.find("mutationFn"), 1, NXS, 0.3))
o.append(note(96, 820, 1728, "완료로 바꾸기는 지금처럼 PATCH로 서버가 해요. invalidateQueries가 빠진 자리는 onSnapshot이 채워요.", INK, 28, fade(4)))
o.append(why('orderBy("id", "desc"): 번호가 큰 주문부터 받아요.'))
W("admin1", o, "components/OrderAdmin.tsx예요. 왼쪽 3강은 useQuery로 /api/orders를 받고, 완료로 바꾸면 invalidateQueries로 다시 받았어요. 오른쪽 4강은 useEffect 안에서 orders 컬렉션 전체를 orderBy id desc로 지켜봐요. 번호가 큰 주문, 즉 새 주문이 위에 와요. 여기서는 useEffect가 onSnapshot이 돌려준 끊는 함수를 그대로 돌려줘요. 그래서 화면을 떠나면 구독이 끊겨요. 완료로 바꾸기는 그대로 useMutation과 PATCH예요. 서버의 Admin SDK가 문서를 고치면 onSnapshot이 바뀐 문서를 받아서 화면을 다시 그려요. 그래서 invalidateQueries가 필요 없어졌어요. 3강에서는 누구나 여는 화면이라 주문한 사람을 뺐는데, 4강은 관리자만 읽으니 다시 보여 줘요. /admin/orders page의 prefetchQuery와 HydrationBoundary도 지웠어요." + PRET)

o = [sec("live")] + head(P3, "관리자가 누르면 두 화면이 새로 고치지 않고 바뀌어요")
sa0 = rows_shot(96, 196, 840, "f120-admin-before", ADM, 330, tid="l-a0")
o.append(sa0.html())
sa = rows_shot(96, 196, 840, "f120-admin-after", ADM, 330, tid="l-a", attrs=fade(2))
o.append(sa.html())
sc0 = rows_shot(984, 196, 840, "f120-my-before", MY, 330, tid="l-c0")
o.append(sc0.html())
sc = rows_shot(984, 196, 840, "f120-my-after", MY, 330, tid="l-c", attrs=fade(2))
o.append(sc.html())
o.append(cursor(1, *[v + 40 for v in sa0.pt(1740 / 2, 280)], click=True))
o.append(sat_label(96, 196 + sa.h + 16, "관리자 owner@example.com", BRW, "", 24))
o.append(sat_label(984, 196 + sc.h + 16, "손님 a@example.com", BRW, "", 24))
o.append(cursor_off(3))
x, y, w_, h_ = sa.rect((880, 255, 100, 64), 4)
o.append(box(3, x, y, w_, h_, BRW, 4, 8))
x, y, w_, h_ = sc.rect((290, 239, 60, 60), 4)
o.append(box(3, x, y, w_, h_, BRW, 4, 8))
D = F120["done"]
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:680px;width:1728px;display:flex;flex-direction:row;gap:60px;align-items:flex-end">'
         + p(f"font-size:28px;font-weight:700;color:{SUB}", "누르고 나서 완료가 보이기까지")
         + p(f"font-size:56px;font-weight:900;color:{INK}", f"관리자 {D['adminMs'] / 1000:.2f}초")
         + p(f"font-size:56px;font-weight:900;color:{INK}", f"손님 {D['customerMs'] / 1000:.2f}초") + '</div>')
o.append(note(96, 790, 1728, f"두 화면의 차이는 {D['customerMs'] - D['adminMs']}ms예요. 3강에서도 관리자 화면은 {W119['adminMs'] / 1000:.2f}초였어요. 달라진 것은 손님 화면이에요.", SUB, 28, fade(5)))
W("live", o, "4강에서 두 창을 다시 열었어요. 관리자가 1번의 완료로 바꾸기를 누르자 관리자 화면은 2.18초 뒤에, 손님 화면은 2.19초 뒤에 완료로 바뀌었어요. 손님은 새로 고치지 않았어요. 두 화면의 차이는 5ms예요. 같은 문서 변경을 두 화면이 같이 받았기 때문이에요. 3강에서 invalidate로 다시 받을 때도 관리자 화면은 2.14초 걸렸어요. 달라진 것은 손님 화면이에요. 3강에서는 10초 뒤에도 준비 중이었어요. 시간은 브라우저 자동화로 버튼을 누른 때부터 글자가 화면에 나타난 때까지 잰 값이에요." + LOCAL)

o = [sec("neworder")] + head(P3, "손님이 주문하면 관리자 화면에 바로 한 줄이 생겨요")
s0 = rows_shot(96, 196, 840, "f120-admin-empty", ADM, 330, tid="n-0")
o.append(s0.html())
o.append(sat_label(96, 196 + s0.h + 16, "주문 전", GRAY, "", 24))
s1 = rows_shot(984, 196, 840, "f120-admin-neworder", ADM, 330, tid="n-1", attrs=rise(1))
o.append(s1.html())
x, y, w_, h_ = s1.rect((40, 160, 920, 84), 4)
o.append(box(2, x, y, w_, h_, DATA, 4, 10))
o.append(sat_label(984, 196 + s1.h + 16, "손님 a가 1번 주문을 넣은 뒤", DATA, fade(1), 24))
O1, O2 = F120["o1"], F120["o2"]
o.append(f'<p{fade(3)} style="position:absolute;left:96px;top:690px;font-size:28px;font-weight:700;color:{SUB}">주문 요청이 끝나고 관리자 화면에 줄이 보이기까지</p>')
o.append(f'<p{COUNT(3, 600)} style="position:absolute;left:96px;top:744px;font-size:110px;font-weight:900;line-height:1.45;color:{BRW}">{O1["adminSeenMs"]}ms</p>')
o.append(p(f"position:absolute;left:520px;top:800px;font-size:30px;font-weight:700;color:{INK}", f'2번 주문은 {O2["adminSeenMs"]}ms', fade(3)))
o.append(note(984, 700, 840, f'5초마다 받을 때는 {sec_s(POLL["delays"][0]["ms"])}, {sec_s(POLL["delays"][1]["ms"])} 걸렸어요(1파트).', SUB, 28, fade(4)))
W("neworder", o, "새 주문도 봐요. 관리자 화면을 열어 둔 채 손님 a가 아메리카노 2잔을 주문했어요. 주문 요청이 끝나고 27ms 만에 관리자 화면에 1번 줄이 생겼어요. 두 번째 주문은 13ms였어요. 주문 문서가 orders 컬렉션에 들어오면, 모든 주문을 지켜보는 관리자 화면에 추가된 문서로 와요. 1파트에서 5초마다 받을 때는 4.4초, 4.5초가 걸렸어요. 숫자는 자동화한 브라우저 둘을 한 컴퓨터에서 돌려서 잰 값이라, 실제 매장에서는 네트워크만큼 더 걸려요." + LOCAL)

o = [sec("rules")] + head(P3, "모든 주문을 읽으려면 규칙이 관리자를 허락해야 해요")
RF = 31
rl = F("f120", "firestore.rules")[16:22]
rh, rhh, rc = rules_box(96, 196, 1320, rl, RF, "firestore.rules", start=17)
o.append(rh)
X0 = 96 + 20 + RF * 1.6


def cw(t):
    return len(t) * RF * 0.607


o.append(underline(1, X0 + cw("                  && (") - 4, X0 + cw("                  && (request.auth.uid == resource.data.userId") + 6, rc(2) + 23, AUTH, 5))
o.append(tag(1460, rc(2), "손님: 내 주문", AUTH, 1, 28))
o.append(box(2, X0 + cw("                      || ") - 10, rc(3) - 25, cw("request.auth.token.admin == true") + 24, 50, FIRE, 5, 8))
o.append(tag(1460, rc(3), "관리자: 모든 주문", FIRE, 2, 28))
o.append(tint(3, X0 - 10, rc(4) - 25, cw("      allow write: if false;") + 24, 50, NXS, 0.2))
o.append(tag(1460, rc(4), "쓰기는 서버만", NXS, 3, 28))
o.append(note(96, 196 + rhh + 50, 1728, "request.auth.token은 로그인한 사람의 ID 토큰이에요. admin은 Firebase가 정한 칸이 아니라 우리가 붙일 표시예요.", INK, 28, fade(4)))
o.append(why("request.auth.token.admin: 토큰에 붙인 표시를 규칙에서 읽어요."))
W("rules", o, "OrderAdmin은 브라우저에서 orders 컬렉션 전체를 지켜봐요. 그러려면 보안 규칙이 허락해야 해요. 3강의 규칙은 요청한 사람의 uid가 문서의 userId와 같을 때만 읽기를 허락했어요. 4강은 여기에 또는 request.auth.token.admin == true를 더했어요. request.auth.token은 로그인한 사람의 ID 토큰에 든 값이에요. admin은 Firebase가 미리 정한 칸이 아니라 우리가 계정에 붙일 표시예요. 이런 표시를 커스텀 클레임이라고 불러요. 쓰기는 그대로 false라서 브라우저는 못 쓰고, 서버의 Admin SDK가 써요. 규칙은 firestore.rules를 저장하면 에뮬레이터가 다시 읽어요.")

o = [sec("claim")] + head(P3, "make-admin.mjs로 사장님 계정에 admin 표시를 붙여요")
ea = ed("f120", "scripts/make-admin.mjs", left=96, top=196, w=1160, fs=28, a=13, b=18, path="next-cafe › scripts › make-admin.mjs")
o.append(ea.html())
kc = ea.find("setCustomUserClaims")
o.append(ea.boxw(1, kc, "setCustomUserClaims", FIRE))
o.append(ea.under(1, kc, "{ admin: true }", AUTH, 5))
o.append(tag(1290, ea.cy(kc), "계정에 표시를 붙여요", FIRE, 1, 28))
mk = F120["makeAdmin"]["out"].split("\n")
th, hh, tc = term(96, 196 + ea.h + 40, 1160, [("cmd", "node --env-file=.env.local scripts/make-admin.mjs owner@example.com")] + [("ok", mk[0]), ("warn", mk[1])], 25, "터미널", tid="c-t")
o.append(th)
o.append(tag(1290, tc(2), "이 줄이 다음 장의 이야기예요", DATA, 2, 26))
o.append(note(1290, 196, 534, "가입한 계정 하나를 관리자로 바꾸는 일은 화면에 버튼을 두지 않고, 서버 키를 가진 사람만 스크립트로 해요.", SUB, 26, fade(3)))
o.append(why("setCustomUserClaims(uid, 값): 이 계정의 다음 토큰에 값이 실려요."))
W("claim", o, "관리자 표시는 scripts/make-admin.mjs로 붙여요. 이메일로 계정을 찾고, Admin SDK의 setCustomUserClaims로 admin: true를 붙여요. 위쪽은 2강의 seed 스크립트처럼 .env.local의 서버 키로 Admin SDK를 켜는 줄이에요. 관리자로 바꾸는 버튼을 화면에 두면 누구나 누를 수 있으니, 서버 키를 가진 사람만 스크립트로 해요. owner@example.com으로 실행하니 계정을 관리자로 표시했다는 줄과, 다시 로그인해야 새 표시가 토큰에 들어간다는 줄이 나왔어요. Firebase 문서도 커스텀 클레임은 접근 권한을 정하는 데만 쓰고, 다른 정보를 담는 곳이 아니라고 해요. 크기는 1000바이트를 넘을 수 없어요." + LOCAL)

o = [sec("seq")] + head(P3, "표시를 붙여도 다시 로그인하기 전까지는 403이에요")
steps = [("f120-admin-403", "가입만 한 사장님", F120["before"]["status"], ERRC),
         ("f120-admin-403-again", "make-admin 실행 뒤", F120["again"]["status"], ERRC),
         ("f120-admin-200", "로그아웃하고 다시 로그인", F120["relogin"]["status"], BRW)]
for k, (shot, cap, st, c) in enumerate(steps):
    x = 96 + k * 588
    crop = (0, 0, 600, 260) if st == 200 else (0, 0, 300, 130)
    sh = Shot(x, 300, 552, shot, ADM, crop, tid=f"s-{k}", attrs=rise(k + 1))
    o.append(sh.html())
    o.append(p(f"position:absolute;left:{x}px;top:210px;width:552px;font-size:28px;font-weight:700;color:{INK}", cap, fade(k + 1)))
    o.append(p(f"position:absolute;left:{x}px;top:{300 + sh.h + 20}px;font-family:{MONO};font-size:64px;font-weight:900;color:{c}", str(st), fade(k + 1)))
    if k < 2:
        o.append(arrow(x + 556, 300 + sh.h / 2, x + 584, 300 + sh.h / 2, GRAY, k + 2, 4, 12))
o.append(shake(2, "s-1"))
o.append(caption(760, "두 번째 403은 코드 잘못이 아니에요. 로그인할 때 만든 쿠키에 그때의 표시가 들어 있어요.", 4, INK, 30))
W("seq", o, "/admin/orders를 세 번 열어 봤어요. 가입만 한 사장님 계정은 403, 관리자만 볼 수 있어요예요. make-admin을 실행한 뒤 같은 창에서 새로 고쳐도 또 403이에요. 로그아웃하고 다시 로그인하니 200이 되고 주문 관리 화면이 나왔어요. 두 번째 403은 코드 잘못이 아니에요. 3강에서 로그인할 때 ID 토큰으로 __session 쿠키를 만들었는데, 그 쿠키에는 로그인할 때의 표시가 들어 있어요. 다음 장에서 그림으로 봐요." + LOCAL)

o = [sec("why403")] + head(P3, "세션 쿠키는 로그인할 때의 토큰을 그대로 담아요")
cols = [(96, "로그인", "ID 토큰", "admin 없음", GRAY), (690, "make-admin", "계정 기록", "admin: true", AUTH), (1284, "다시 로그인", "새 ID 토큰", "admin: true", BRW)]
for k, (x, t, a_, b_, c) in enumerate(cols):
    o.append(p(f"position:absolute;left:{x}px;top:210px;font-size:32px;font-weight:900;color:{c}", t, fade(k + 1)))
    o.append(nbox(x, 270, 520, 150, a_, c, b_, k + 1, fs=32))
o.append(nbox(96, 520, 520, 150, "__session 쿠키", GRAY, "admin 없음", 1, fs=32))
o.append(arrow(356, 420, 356, 512, GRAY, 1, 4, 16))
o.append(nbox(690, 520, 520, 150, "__session 쿠키", ERRC, "그대로 admin 없음", 2, "q-old", fs=32))
o.append(arrow(616, 595, 682, 595, GRAY, 2, 4, 16))
o.append(nbox(1284, 520, 520, 150, "새 __session 쿠키", BRW, "admin: true", 3, fs=32))
o.append(arrow(1544, 420, 1544, 512, BRW, 3, 4, 16))
o.append(tag(96, 760, "Firebase 문서: 새 클레임은 다음에 새 ID 토큰이 나올 때 실려요.", FIRE, 4, 28, lead=False, w=1728))
o.append(tag(96, 820, "Firebase 문서: 세션 쿠키는 ID 토큰과 같은 클레임(커스텀 클레임 포함)을 가져요.", FIRE, 4, 28, lead=False, w=1728))
o.append(why("다시 로그인하면 새 ID 토큰으로 새 쿠키를 만들어요(3강의 /api/session)."))
W("why403", o, "왜 다시 로그인해야 하는지 그림으로 봐요. 처음 로그인할 때 브라우저가 받은 ID 토큰에는 admin이 없어요. 3강의 /api/session은 이 토큰으로 __session 쿠키를 만들어요. Firebase 문서에 따르면 세션 쿠키는 ID 토큰과 같은 클레임을 가져요. make-admin은 Firebase에 있는 계정 기록만 바꿔요. 이미 만든 쿠키는 그대로라서 proxy가 보기에는 여전히 admin이 없어요. 문서도 새 클레임은 다음에 새 ID 토큰이 나올 때 실린다고 해요. 로그아웃하고 다시 로그인하면 새 ID 토큰을 받고, 그 토큰으로 새 쿠키를 만들어요. 그래서 200이 돼요.")

o = [sec("proxy")] + head(P3, "proxy.ts가 쿠키를 확인하고 관리자가 아니면 403을 돌려줘요")
ea = ed("f120", "proxy.ts", left=96, top=196, w=1220, fs=24, a=4, b=21)
o.append(ea.html())
k1 = ea.find("verifySessionCookie")
o.append(ea.lsp(1, k1 - 1, 3, AUTH))
o.append(tag(1350, ea.cy(k1), "쿠키가 진짜인지 Firebase에 물어요", AUTH, 1, 26, w=474))
k2 = ea.find("if (!user)")
o.append(ea.lsp(2, k2, 3, GRAY))
o.append(tag(1350, ea.cy(k2 + 1), "없거나 가짜면 /login으로", GRAY, 2, 26))
k3 = ea.find('startsWith("/admin")')
o.append(ea.lsp(3, k3, 3, ERRC))
o.append(tag(1350, ea.cy(k3 + 1), "admin이 없으면 403", ERRC, 3, 26))
o.append(ea.lsp(4, ea.find("matcher"), 1, NXS))
o.append(tag(1350, ea.cy(ea.find("matcher")), "/admin 아래 모든 주소", NXS, 4, 26))
o.append(lspot_off(5))
o.append(why('"/admin/:path*": /admin과 그 아래 모든 주소에 proxy가 먼저 돌아요.'))
W("proxy", o, "proxy.ts예요. 3강의 proxy는 __session 쿠키가 있는지만 봤어요. 4강은 lib/auth.ts처럼 Admin SDK의 verifySessionCookie로 쿠키가 진짜인지, 취소된 것은 아닌지 확인해요. 쿠키가 없거나 가짜면 /login으로 보내요. 주소가 /admin으로 시작하는데 쿠키의 admin이 true가 아니면 관리자만 볼 수 있어요와 403을 돌려줘요. matcher에 /admin/:path*를 더해서 /admin과 /admin/orders 모두 이 검사를 거쳐요. 로그아웃한 채로 /admin을 열면 307로 /login에 가는 것도 확인했어요." + PRET)

o = [sec("api")] + head(P3, "서버의 쓰기도 관리자인지 한 번 더 확인해요")
ea = ed("f120", "lib/auth.ts", left=96, top=196, w=900, fs=23, a=27, b=35)
o.append(ea.html())
o.append(ea.boxw(1, ea.find("requireAdmin"), "requireAdmin", AUTH))
o.append(sat_label(96, 196 + ea.h + 14, "createMenu, toggleSoldOut, removeMenu 첫 줄: await requireAdmin();", NXS, fade(1), 22))
eb = ed("f120", "app/api/orders/[id]/route.ts", left=96, top=196 + ea.h + 70, w=900, fs=23, a=12, b=16, path="next-cafe › app › api › orders › [id] › route.ts")
o.append(eb.html())
o.append(eb.lsp(2, 1, 3, ERRC))
rows = [("cmd", "# 손님 a로 로그인한 브라우저에서 PATCH"), ("err", f'{F120["aPatch"]["status"]} {F120["aPatch"]["body"]}'),
        ("cmd", "# 로그인 없이 PATCH"), ("err", f'{F120["anonPatch"]["status"]} {F120["anonPatch"]["body"]}'),
        ("cmd", "# 로그인 없이 /admin"), ("out", f'{F120["anonAdmin"]["status"]} → {F120["anonAdmin"]["location"]}')]
th, hh, tc = term(1040, 196, 784, [(("dim" if k == "cmd" else k), t) for k, t in rows], 21, "결과", tid="api-t")
o.append(th)
o.append(tint(3, 1040 + 16, tc(1) - 16, 752, 32, ERRC, 0.2))
o.append(tint(3, 1040 + 16, tc(3) - 16, 752, 32, ERRC, 0.2))
o.append(note(1040, 196 + hh + 40, 784, "proxy는 화면 앞, requireAdmin과 403은 쓰기 앞이에요. 주소를 바꾸거나 fetch를 직접 보내도 막혀요.", INK, 26, fade(4)))
o.append(why("requireAdmin(): 관리자가 아니면 오류를 던져서 쓰기 전에 멈춰요."))
W("api", o, "proxy는 화면을 열 때 막아요. 하지만 Server Action과 API는 주소만 알면 화면 없이도 부를 수 있어요. 그래서 lib/auth.ts에 requireAdmin을 더했어요. getUser로 쿠키를 확인하고 admin이 아니면 오류를 던져요. 메뉴를 추가하고, 품절로 바꾸고, 지우는 Server Action 세 개의 첫 줄에서 불러요. 주문 상태를 바꾸는 PATCH와 DELETE /api/orders/[id]는 같은 확인을 하고 403 JSON을 돌려줘요. 손님 a로 로그인한 브라우저에서 fetch로 PATCH를 보내도, 로그인 없이 보내도 403 관리자만 할 수 있어요가 왔어요. 로그인 없이 /admin을 열면 307로 /login에 가요." + PRET + LOCAL)

o = [sec("get")] + head(P3, "누구나 모든 주문을 받던 GET /api/orders를 지웠어요")
g1 = tlines(R["curl119"])
g1 = [("ok", t) if k == "err" or t == "200" else (k, t) for k, t in g1]
g1 = [(k, l) for k, t in g1 for l in (cells(t, 106) if k == "out" else [t])]  # 한 줄짜리 JSON을 터미널 폭에서 꺾어요
th, hh, tc = term(96, 196, 1728, [("dim", "# 3강, 로그인 없이")] + g1, 26, "터미널 · 3강", tid="g-t")
o.append(th)
o.append(box(1, 96 + 18, tc(4) - 22, 1692, 3 * 39 + 4, ERRC, 4, 8))
o.append(tag(96, 196 + hh + 50, "로그인하지 않아도 모든 주문이 나왔어요. 이메일은 뺐지만 무엇이 몇 잔 팔렸는지 누구나 봐요.", ERRC, 1, 30, lead=False, w=1728))
g2 = [("ok", t) if k == "err" else (k, t) for k, t in tlines(R["curl120"])]
th2, hh2, tc2 = term(96, 196 + hh + 120, 1290, [("dim", "# 4강, 같은 명령")] + g2, 26, "터미널 · 4강", attrs=rise(2))
o.append(th2)
o.append(tag(1420, tc2(2), "405: 이 주소에 GET이 없어요", BRW, 2, 30, w=404))
o.append(note(96, 196 + hh + 150 + hh2, 1728, "관리자 화면은 이제 브라우저가 규칙을 거쳐 직접 읽어요. fetchOrders도 지웠어요.", SUB, 28, fade(3)))
W("get", o, "Next.js 17강부터 주문 목록은 GET /api/orders로 받았어요. 3강에서 이 주소를 로그인 없이 curl로 열어 봤어요. 상태 코드는 200이고 모든 손님의 주문이 나왔어요. 3강에서 손님 이메일과 uid는 빼 두었지만, 무엇이 몇 잔 팔렸고 어떤 주문이 밀려 있는지는 그대로 보여요. 화면은 proxy로 막아도 API 주소가 열려 있으면 누구나 볼 수 있었던 거예요. 4강에서는 관리자 화면이 브라우저에서 규칙을 거쳐 orders를 직접 읽으니 이 GET이 필요 없어요. GET 함수와 lib/order-api.ts의 fetchOrders를 지웠어요. 같은 명령에 405가 와요. 405는 그 주소에 그 메서드가 없다는 뜻이에요. 주문 넣기 POST는 남아 있어요." + LOCAL)

o = [sec("storage")] + head(P3, "메뉴 사진은 Storage 대신 public/images에 둬요")
o.append(steps_card(96, 196, 1000, 620, "콘솔에서 Storage를 열면 여기서 멈춰요", [
    (f"왼쪽 메뉴에서 {ui('Databases & Storage')} > {ui('Storage')}를 열어요", None),
    ("Spark 프로젝트에는 Blaze로 올리라는 안내가 나와요", None),
    ("올리려면 프로젝트에 Cloud Billing 계정을 연결해야 해요", None),
    ("이 과정은 올리지 않아요. 여기서 콘솔을 닫아요", None)],
    ("왼쪽 메뉴가 한국어로 보이면 공식 문서의 링크 주소로 바로 열어요", "console.firebase.google.com/project/_/storage"), FIRE, 30))
o.append(tag(1150, 240, "Cloud Storage for Firebase는 이제 Blaze 요금제가 필요해요(1강).", FIRE, 1, 30, lead=False, w=674))
o.append(note(1150, 400, 674, "Blaze는 쓴 만큼 내는 요금제라 결제 카드를 등록해야 해요. 이 과정은 무료 Spark로 끝까지 가요.", SUB, 28, fade(2)))
o.append(note(1150, 590, 674, "사진은 가게 주인이 미리 준비한 몇 장이에요. public/images에 두고, Firestore에는 경로만 적어요.", INK, 28, fade(3)))
o.append(why("Supabase 4강은 무료 플랜에서 Storage를 썼어요. Firebase는 요금제가 달라요."))
W("storage", o, "Next.js 19강부터 새 메뉴의 사진은 늘 new.jpg였어요. Supabase 4강에서는 Storage 버킷에 사진을 올렸는데, Firebase에서는 그렇게 하지 않아요. 1강에서 봤듯이 Cloud Storage for Firebase는 2024년 9월에 발표된 변경으로 이제 기본 버킷도 Blaze 요금제에서만 쓸 수 있어요. Blaze는 쓴 만큼 내는 요금제라 결제 카드를 등록해야 해요. 이 과정은 무료 Spark 요금제로 끝까지 가요. 그래서 사진은 public/images에 미리 둔 다섯 장 가운데 고르고, Firestore의 메뉴 문서에는 /images/latte.jpg 같은 경로만 적어요. Spark 프로젝트로 콘솔에서 Storage를 열면 요금제를 올리라는 안내가 나와요. 이 과정은 거기서 멈춰요. 왼쪽 메뉴가 한국어로 보이면 칸 아래의 주소로 바로 열어요. 문서가 쓰는 링크 주소예요. 한국어 문서(firebase.google.com/docs/firestore/pricing?hl=ko)에는 Databases & Storage가 데이터베이스 및 스토리지로 적혀 있어요. 순서는 firebase.google.com/docs/storage/web/start와 같은 사이트의 Storage 변경 FAQ를 2026-12-23에 보고 적었어요.")

o = [sec("images")] + head(P3, "고를 수 있는 사진을 MENU_IMAGES 한 곳에 적어요")
ea = ed("f120", "data/menus.ts", left=96, top=196, w=900, fs=24, a=12, b=20)
o.append(ea.html())
o.append(ea.lsp(1, 1, 7, DATA))
eb = ed("f120", "app/admin/actions.ts", left=1040, top=196, w=784, fs=22, a=8, b=15)
o.append(eb.html())
ki = eb.find("image: z.enum")
o.append(eb.boxw(2, ki, "z.enum(MENU_IMAGES", ERRC))
o.append(tag(1040, 196 + eb.h + 40, "목록에 없는 값은 사진을 골라 주세요", ERRC, 2, 26, lead=False, w=784))
ec = ed("f120", "components/MenuForm.tsx", left=96, top=196 + ea.h + 40, w=900, fs=22, a=45, b=56)
o.append(ec.html())
o.append(ec.tint(3, 1, 1, BRW))
o.append(tag(1040, 196 + ec.h + ea.h - 60, "폼의 select가 고른 경로를 image로 보내요", BRW, 3, 26, lead=False, w=784))
o.append(why("as const: 배열의 값을 그대로 타입으로 써서 z.enum에 넘겨요."))
W("images", o, "data/menus.ts에 고를 수 있는 사진 경로 다섯 개를 MENU_IMAGES로 적었어요. as const를 붙이면 이 다섯 글자가 그대로 타입이 돼요. app/admin/actions.ts의 MenuSchema는 image를 z.enum(MENU_IMAGES)로 확인해요. 목록에 없는 값이 오면 사진을 골라 주세요가 나와요. MenuForm에는 name이 image인 select를 더했어요. 기본값은 new.jpg예요. addMenu는 세 번째 인자로 image를 받아서 메뉴 문서에 적어요. Supabase 4강의 addMenu(name, price, image)와 같은 모양이에요." + PRET)

o = [sec("imgshot")] + head(P3, "라떼 사진을 골라 바닐라 라떼를 추가해요")
sf = Shot(96, 196, 1000, "f120-admin-image-filled", "localhost:3000/admin", (20, 170, 760, 90), tid="i-f")
o.append(sf.html())
x, y, w_, h_ = sf.rect((426, 196, 170, 42), 4)
o.append(box(1, x, y, w_, h_, BRW, 4, 8))
sm = Shot(1150, 196, 674, "f120-menu-card", "localhost:3000/menu", (0, 0, 1000, 520), tid="i-m", attrs=rise(2))
o.append(sm.html())
o.append(sat_label(1150, 196 + sm.h + 16, "/menu 맨 아래 카드", GRAY, fade(2), 22))
sb = Shot(96, 520, 1000, "f120-admin-image-bad", "localhost:3000/admin", (20, 170, 760, 130), tid="i-b", attrs=rise(3))
o.append(sb.html())
x, y, w_, h_ = sb.rect((426, 236, 120, 20), 4)
o.append(box(3, x, y, w_, h_, ERRC, 4, 8))
o.append(note(96, 520 + sb.h + 20, 1000, "개발자 도구로 select에 ghost.jpg를 끼워 넣고 보내 봤어요. 서버의 z.enum이 막았어요.", SUB, 26, fade(3)))
W("imgshot", o, "/admin에서 이름 바닐라 라떼, 가격 5500, 사진은 라떼 사진을 골라 메뉴 추가를 눌렀어요. 바닐라 라떼 메뉴를 추가했어요가 나오고, /menu 맨 아래에 라떼 그림이 붙은 카드가 생겼어요. Next.js 19강에서는 new.jpg밖에 없었어요. 아래는 브라우저 개발자 도구로 select에 /images/ghost.jpg 항목을 끼워 넣고 보낸 결과예요. 화면의 select는 바꿀 수 있어도 서버의 z.enum이 목록에 없는 값을 막아서 사진을 골라 주세요가 나왔어요." + LOCAL)

# =====================================================================================================================
# Part 4: compare
# =====================================================================================================================
o = [sec("cmp1")] + head(P4, "5초마다 받기와 지켜보기")
rows = [["누가 먼저 움직이나", "화면이 5초마다 물어요", "바뀌면 Firestore가 보내요"],
        ["새 주문이 보이기까지", f'{sec_s(POLL["delays"][2]["ms"])}~{sec_s(POLL["delays"][1]["ms"])}', f'{F120["o2"]["adminSeenMs"]}~{F120["o1"]["adminSeenMs"]}ms'],
        ["안 바뀌어도 오가는 요청", f'60초에 {POLL["inMinute"]}번', "없어요"],
        ["손님 화면", "따로 다시 받기를 넣어야 해요", "같은 변경을 같이 받아요"],
        ["화면을 떠날 때", "TanStack Query가 멈춰요", "끊는 함수를 꼭 불러요"]]
o.append(grid(96, 196, ["", "refetchInterval 5000 (Next.js 17강)", "onSnapshot (4강)"], rows, [480, 624, 624], 27, 104, attrs=STAGGER(1)))
o.append(box(2, 96 + 480 + 624 - 4, 196 + 64 + 104 * 4 + 6, 628, 100, ERRC, 4, 10))
o.append(caption(830, "대신 지켜보기는 직접 끊어야 해요. 끊지 않으면 어떻게 되는지 5파트에서 봐요.", 3, INK, 30))
W("cmp1", o, "두 방법을 표로 비교해요. Next.js 17강의 5초마다 받기는 화면이 먼저 물어봐요. 그래서 새 주문이 1초에서 4.5초 늦게 보였고, 바뀐 게 없어도 60초에 11번 요청했어요. onSnapshot은 바뀌었을 때 Firestore가 보내 줘서 13~27ms 만에 보였고, 안 바뀌면 오가는 요청이 없어요. 손님 화면도 같은 변경을 같이 받아요. 대신 하나를 챙겨야 해요. TanStack Query는 화면을 떠나면 알아서 멈추지만, onSnapshot은 우리가 끊는 함수를 불러야 해요. 숫자는 이 덱에서 잰 값이에요.", ("p4", "비교"))

o = [sec("cost")] + head(P4, "지켜보기는 바뀐 문서만 읽기로 세요")
o.append(tag(96, 230, "Firebase 요금 문서: 결과에 문서가 추가되거나 바뀔 때마다 읽기 1번", FIRE, None, 28, lead=False, w=1728))
o.append(tag(96, 290, "Spark 무료 한도: 하루 읽기 5만 번", FIRE, None, 28, lead=False, w=1728))
calc = [("5초마다 받기", "12번 × 60분 × 10시간 × 주문 30개", "216,000", ERRC),
        ("onSnapshot", "처음 30개 + 새 주문 30 + 완료 30", "90", BRW)]
for k, (t, f_, n, c) in enumerate(calc):
    y = 400 + k * 200
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:34px;font-weight:900;color:{c}", t, fade(k + 1)))
    o.append(p(f"position:absolute;left:96px;top:{y + 56}px;font-size:28px;color:{SUB}", f_, fade(k + 1)))
    o.append(p(f"position:absolute;left:1100px;top:{y + 6}px;width:560px;text-align:right;font-family:{MONO};font-size:80px;font-weight:900;color:{c}", n, COUNT(k + 1)))
    o.append(p(f"position:absolute;left:1680px;top:{y + 44}px;font-size:28px;font-weight:700;color:{SUB}", "번/일", fade(k + 1)))
o.append(f'<div{fade(2)} style="position:absolute;left:96px;top:580px;width:1728px;height:2px;background:{LINE}"></div>')
o.append(note(96, 840, 1728, "관리자 화면 하나를 10시간 열어 둔 하루를 어림한 계산이에요. 리스너가 30분 넘게 끊겼다 다시 붙으면 새 쿼리로 다시 세요.", SUB, 26, fade(3)))
o.append(why("읽기 횟수는 Firestore 사용량에서 봐요. 6파트에서 콘솔 자리를 봐요."))
W("cost", o, "요금도 봐요. Firebase 요금 문서에 따르면 리스너는 결과에 문서가 추가되거나 바뀔 때마다 읽기 1번으로 세요. 처음 붙을 때는 결과의 문서 수만큼 세요. Spark 요금제의 무료 한도는 하루 읽기 5만 번이에요. 관리자 화면 하나를 10시간 열어 두고 주문이 30개인 하루를 어림해 봤어요. 5초마다 받으면 요청마다 서버가 주문 30개를 모두 읽으니 1분에 12번, 10시간이면 21만 6천 번이에요. 무료 한도의 4배가 넘어요. onSnapshot은 처음 30개, 새 주문 30번, 완료로 바꾸기 30번을 합쳐 90번이에요. 이 숫자는 재 본 값이 아니라 요금 문서의 규칙으로 한 계산이에요. 오프라인 저장을 켠 리스너가 30분 넘게 끊겼다 다시 붙으면 새 쿼리로 처음부터 다시 센다는 것도 문서에 있어요.")

# =====================================================================================================================
# Part 5: errors and traps
# =====================================================================================================================
o = [sec("er1")] + head(P5, "정리 함수를 빠뜨리면 알림 하나가 12번 불려요")
ea = ed("leak", "components/MyOrders.tsx", left=96, top=196, w=1000, fs=21, a=29, b=41, tid="e1-ed")
o.append(ea.html())
o.append(ea.tint(1, ea.find("console.log"), 1, GRAY, 0.3))
o.append(ea.lsp(1, ea.find("정리 함수를"), 1, ERRC))
o.append(tag(96, 196 + ea.h + 36, "return () => { stopOrders(); stopAuth(); }가 없는 MyOrders", ERRC, 1, 24, lead=False, w=1000))
o.append(note(96, 196 + ea.h + 100, 1000, "메뉴와 내 주문을 5번 오간 뒤, 주문 하나의 상태를 서버에서 바꿨어요. console.log로 알림 함수가 불린 횟수를 셌어요.", SUB, 26, fade(2)))
for k, (name, v, c) in enumerate([("정리 함수 있음", CNT["after"], BRW), ("정리 함수 없음", LEAK["after"], ERRC)]):
    x = 1160 + k * 340
    o.append(p(f"position:absolute;left:{x}px;top:220px;width:300px;font-size:28px;font-weight:700;color:{c}", name, fade(3)))
    o.append(p(f"position:absolute;left:{x}px;top:258px;width:300px;font-family:{MONO};font-size:150px;font-weight:900;line-height:1.4;color:{c}", str(v), COUNT(3, 900)))
    o.append(p(f"position:absolute;left:{x}px;top:484px;width:300px;font-size:26px;color:{SUB}", "번 불렸어요", fade(3)))
o.append(note(1160, 560, 664, "화면은 떠났는데 구독은 남아 있어요. 개발 모드는 효과를 한 번 더 실행해서 들어올 때마다 2개씩 쌓였어요.", INK, 26, fade(4)))
o.append(note(1160, 760, 664, "아무도 안 보는 화면의 변경까지 계속 받아요. 클라우드에서는 그것도 읽기로 세요.", ERRC, 26, fade(5)))
W("er1", o, "첫 번째 함정은 정리 함수를 빠뜨리는 거예요. MyOrders에서 정리 함수를 돌려주는 return 줄을 지운 변형을 만들고, 알림 함수 안에 console.log를 넣어 불린 횟수를 셌어요. 손님 a로 메뉴와 내 주문을 다섯 번 오간 뒤 서버에서 주문 하나의 상태를 바꿨어요. 정리 함수가 있으면 알림이 1번 불려요. 정리 함수가 없으면 12번 불렸어요. 화면을 떠나도 구독은 남아 있어서, 들어올 때마다 쌓였어요. 개발 모드의 React는 효과를 한 번 실행하고 정리한 뒤 다시 실행해서, 정리 함수가 없으면 들어올 때마다 2개씩 남아요. 여섯 번 들어왔으니 12개예요. 같은 쿼리의 구독은 SDK가 서버와 연결 하나로 묶어 받아서 읽기까지 12배가 되지는 않아요. 대신 내 주문을 떠난 뒤에도 바뀐 문서를 계속 받고, 클라우드에서는 그것도 읽기로 세요." + LOCAL, ("p5", "오류와 함정"))

o = [sec("er2")] + head(P5, "표시를 붙여도 지금 토큰으로는 permission-denied예요")
ct = R["claim-token"].split("\n")
th, hh, tc = term(96, 196, 1728, tlines(R["claim-token"]), 22, "터미널 · 직원 계정을 웹 SDK로 확인", tid="e2-t")
o.append(th)
kd = [i for i, l in enumerate(ct) if "permission-denied" in l]
o.append(box(1, 96 + 18, tc(kd[1]) - 17, 1690, 2 * 33 + 2, ERRC, 4, 8))
ka = [i for i, l in enumerate(ct) if l.startswith("토큰의 admin")]
o.append(tint(1, 96 + 16, tc(ka[1]) - 16, 520, 32, ERRC, 0.25))
o.append(tint(2, 96 + 16, tc(ka[2]) - 16, 520, 32, BRW, 0.25))
o.append(tint(2, 96 + 16, tc(len(ct) - 1) - 16, 900, 32, BRW, 0.25))
o.append(caption(196 + hh + 40, "브라우저에서는 getIdToken(true)로 새 토큰을 받거나, 다시 로그인해요.", 3, INK, 30))
o.append(why("getIdToken(true): 아직 쓸 수 있는 토큰이 있어도 새로 받아요."))
W("er2", o, "두 번째 함정은 토큰이에요. staff@example.com 계정을 만들어 웹 SDK로 확인했어요. 가입한 직후 토큰의 admin은 undefined예요. 내 주문만 지켜보면 0개를 받지만, 모든 주문을 지켜보면 오류 함수로 permission-denied가 와요. make-admin을 실행한 뒤 같은 토큰으로 다시 지켜보면 여전히 admin이 undefined이고 permission-denied예요. getIdToken(true)로 토큰을 새로 받자 admin이 true가 되고 주문 2개를 받았어요. Firebase 문서도 getIdToken(true)로 토큰을 새로 받게 할 수 있다고 해요. 우리 앱은 서버가 세션 쿠키로도 확인하니 다시 로그인하는 게 가장 간단해요. 에뮬레이터는 규칙의 몇째 줄에서 막혔는지도 알려 줘요." + LOCAL)

o = [sec("er3")] + head(P5, "규칙은 거르개가 아니에요. where를 빼면 통째로 막혀요")
ea = ed("nofilter", "components/MyOrders.tsx", left=96, top=196, w=1000, fs=24, a=26, b=28, tid="e3-ed")
o.append(ea.html())
o.append(ea.lsp(1, 1, 1, ERRC))
sh = Shot(96, 196 + ea.h + 40, 1000, "nofilter", MY, (0, 0, 1000, 220), tid="e3-s", attrs=rise(2))
o.append(sh.html())
x, y, w_, h_ = sh.rect((38, 160, 360, 28), 6)
o.append(box(2, x, y, w_, h_, ERRC, 4, 8))
o.append(shake(2, "e3-s"))
o.append(tag(1150, 240, "Firebase 문서: 보안 규칙은 거르개가 아니라서 쿼리는 전부 되거나 전부 막혀요.", FIRE, 3, 28, lead=False, w=674))
o.append(note(1150, 420, 674, "손님 a의 주문만 있어도 결과에 남의 주문이 들어갈 수 있는 쿼리라서 통째로 막혔어요.", INK, 28, fade(4)))
o.append(note(1150, 620, 674, "쿼리에 규칙과 같은 조건(where userId)을 넣어요.", BRW, 30, fade(5)))
W("er3", o, "세 번째 함정이에요. MyOrders의 쿼리에서 where를 빼고 orders 전체를 지켜보게 바꿨어요. 손님 a로 열었더니 주문 대신 빨간 오류가 나왔어요. 에뮬레이터가 알려 준 문장은 userId가 없다는 것과 list 요청, 규칙 18번째 줄이에요. Firebase 문서에 따르면 보안 규칙은 거르개가 아니에요. 규칙이 읽을 수 있는 문서만 골라 주지 않고, 결과에 읽을 수 없는 문서가 들어갈 수 있는 쿼리라면 요청 전체를 막아요. 그래서 쿼리에 규칙과 같은 조건을 넣어요. 관리자 화면의 where 없는 쿼리가 통과하는 것은 admin 표시가 있어서 모든 문서를 읽을 수 있기 때문이에요." + LOCAL)

# =====================================================================================================================
# Part 6: real situations
# =====================================================================================================================
o = [sec("rt1")] + head(P6, "점심시간: 주문 관리 화면 하나를 켜 두고 일해요")
sh = rows_shot(96, 196, 1000, "f120-admin-after", ADM, 330, tid="r1-s")
o.append(sh.html())
flow = [("새 주문", "손님이 주문하면 맨 위에 한 줄이 생겨요", DATA), ("음료 완성", "완료로 바꾸기를 눌러요", NXS), ("손님 화면", "내 주문이 완료로 바뀌어요", BRW)]
for k, (t, d, c) in enumerate(flow):
    y = 220 + k * 190
    o.append(p(f"position:absolute;left:1150px;top:{y}px;font-size:34px;font-weight:900;color:{c}", t, fade(k + 1)))
    o.append(p(f"position:absolute;left:1150px;top:{y + 54}px;width:674px;font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", d, fade(k + 1)))
o.append(note(96, 196 + sh.h + 40, 1000, "새로 고침 버튼도, 5초 기다림도 없어요. 화면을 끄거나 다른 메뉴로 가면 구독이 끊기고 읽기도 멈춰요.", SUB, 28, fade(4)))
W("rt1", o, "실제로 가게에서 쓰는 모습을 그려 봐요. 점심시간에 사장님은 카운터 태블릿에 주문 관리 화면 하나를 켜 둬요. 손님이 주문하면 맨 위에 새 줄이 생기고, 음료가 나오면 완료로 바꾸기를 눌러요. 그러면 손님 휴대폰의 내 주문도 바로 완료로 바뀌어서 손님이 음료를 가지러 와요. 새로 고침도, 5초 기다림도 없어요. 화면을 끄거나 메뉴 관리로 가면 정리 함수가 구독을 끊어서 읽기도 멈춰요." + LOCAL, ("p6", "실제 상황"))

o = [sec("rt2")] + head(P6, "새 직원에게 관리자 화면을 열어 줘요")
sh = Shot(96, 196, 1100, "emu-auth", "127.0.0.1:4000/auth", (0, 0, 1280, 470), tid="r2-s")
o.append(sh.html())
x, y, w_, h_ = sh.rect((40, 288, 1220, 44), 4)
o.append(box(1, x, y, w_, h_, AUTH, 4, 8))
st = [("1", "직원이 /login에서 가입해요", INK), ("2", "make-admin.mjs staff@example.com", AUTH), ("3", "직원이 로그아웃했다가 다시 로그인해요", BRW)]
for k, (n, t, c) in enumerate(st):
    y = 230 + k * 150
    o.append(p(f"position:absolute;left:1250px;top:{y}px;font-family:{MONO};font-size:56px;font-weight:900;color:{c}", n, fade(k + 1)))
    o.append(p(f"position:absolute;left:1320px;top:{y + 10}px;width:504px;font-size:28px;line-height:1.4;color:{INK};word-break:keep-all", t, fade(k + 1)))
o.append(note(96, 196 + sh.h + 40, 1100, "Emulator UI의 Authentication 탭에서 가입한 계정을 볼 수 있어요. 직원이 그만두면 admin을 빼는 스크립트를 따로 만들거나 계정을 지워요.", SUB, 26, fade(4)))
W("rt2", o, "새 직원이 들어왔어요. 직원이 /login에서 staff@example.com으로 가입하면 Emulator UI의 Authentication 탭에 계정이 보여요. 사장님은 터미널에서 make-admin.mjs staff@example.com을 실행해요. 직원은 로그아웃했다가 다시 로그인해야 관리자 화면이 열려요. 5파트에서 본 것처럼 표시를 붙여도 지금 토큰에는 없기 때문이에요. 직원이 그만두면 admin을 빼야 해요. 이 덱의 스크립트는 붙이기만 하니, 빼는 스크립트를 따로 만들거나 계정을 지워요. 표시를 빼도 이미 만든 세션 쿠키는 만료될 때까지 남아 있으니 주의해요. 3강의 세션 쿠키는 5일짜리예요." + LOCAL)

o = [sec("rt3")] + head(P6, "클라우드 프로젝트에서는 규칙을 배포하고 읽기 사용량을 봐요")
o.append(steps_card(96, 196, 1000, 640, "콘솔에서 읽기 횟수를 보는 순서", [
    (f"왼쪽 메뉴에서 {ui('Databases & Storage')} > {ui('Firestore')}를 열어요", None),
    (f"{ui('Usage')}(사용량) 탭을 눌러요", None),
    ("기간을 바꿔 가며 읽기, 쓰기, 지우기 횟수를 봐요", None),
    ("하루 읽기가 Spark 무료 한도 5만 번에 가까운지 봐요", "한도는 태평양 시간 자정 무렵에 다시 채워져요")],
    ("왼쪽 메뉴가 한국어로 보이면 공식 문서의 링크 주소로 바로 열어요", "console.firebase.google.com/project/_/firestore/usage"), DATA, 30))
items = [("규칙", "firestore.rules를 바꾸면 npx firebase deploy --only firestore:rules로 올려요. 에뮬레이터는 저장하면 바로 다시 읽었어요.", FIRE),
         ("make-admin", ".env.local에 실제 서비스 계정 키를 넣고 실행해요. 에뮬레이터 주소 두 줄은 빼요.", AUTH),
         ("읽기", "Usage 화면의 숫자는 어림값이에요. 청구할 때 세는 횟수는 이보다 많을 수 있어요.", DATA)]
for k, (t, d, c) in enumerate(items):
    y = 210 + k * 220
    o.append(p(f"position:absolute;left:1150px;top:{y}px;font-size:32px;font-weight:900;color:{c}", t, fade(k + 1)))
    o.append(p(f"position:absolute;left:1150px;top:{y + 50}px;width:674px;font-size:26px;line-height:1.45;color:{INK};word-break:keep-all", d, fade(k + 1)))
W("rt3", o, "실제 Firebase 프로젝트에서 달라지는 점이에요. 에뮬레이터는 firestore.rules를 저장하면 바로 다시 읽었지만, 클라우드는 npx firebase deploy --only firestore:rules로 규칙을 올려야 바뀌어요. make-admin은 .env.local에 실제 서비스 계정 키를 넣고 실행해요. 이때 에뮬레이터 주소를 가리키는 FIRESTORE_EMULATOR_HOST와 FIREBASE_AUTH_EMULATOR_HOST 두 줄은 빼야 실제 프로젝트로 가요. 비공개 키는 슬라이드나 저장소에 올리지 않아요. 읽기 횟수는 콘솔 Firestore의 Usage 탭에서 봐요. 이 화면의 숫자는 어림값이고, 청구할 때 세는 횟수는 이보다 많을 수 있어요. 왼쪽 메뉴가 한국어로 보이면 칸 아래의 주소로 바로 열어요. 문서가 쓰는 링크 주소예요. 한국어 문서(firebase.google.com/docs/firestore/pricing?hl=ko)에는 Databases & Storage가 데이터베이스 및 스토리지로 적혀 있어요. 순서는 이 요금 문서의 영문판과 firebase.google.com/docs/firestore/monitor-usage를 2026-12-23에 보고 적었어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
o = [sec("trouble", bg="#FFFFFF")] + head("막힐 때", "이렇게 보이면 여기를 봐요")
rows = [["새로 고쳐야 바뀌어요", "getDocs가 남아 있는지, onSnapshot으로 바꿨는지"],
        ["알림이 여러 번 불려요", "useEffect가 끊는 함수를 돌려주는지"],
        ["관리자인데 403이에요", "make-admin 뒤에 로그아웃하고 다시 로그인했는지"],
        [M("permission-denied") + " (모든 주문)", "토큰에 admin이 있는지, 규칙에 token.admin 줄이 있는지"],
        [M("permission-denied") + " (내 주문)", "쿼리에 where userId가 있는지 (규칙은 거르개가 아니에요)"],
        ["사진을 골라 주세요", "MENU_IMAGES에 있는 경로인지, public/images에 파일이 있는지"]]
o.append(grid(96, 196, ["보이는 것", "볼 곳"], rows, [700, 1028], 26, 98, attrs=STAGGER(1)))
W("trouble", o, "실습하다 막히면 이 표를 봐요. 새로 고쳐야 바뀌면 getDocs가 남아 있는지 봐요. 알림이 여러 번 불리면 정리 함수를 확인해요. 관리자인데 403이면 make-admin 뒤에 다시 로그인했는지 봐요. 모든 주문에서 permission-denied가 나오면 토큰의 admin과 규칙을, 내 주문에서 나오면 쿼리의 where를 봐요. 사진을 골라 주세요가 나오면 MENU_IMAGES와 public/images의 파일을 확인해요.", ("wrap", "정리"))

o = [sec("recap", bg="#FFFFFF")] + head("정리", "1강~4강에서 카페에 붙인 것")
rows = [["1강 소개와 요금제", "Spark 요금제, 에뮬레이터, 손님 한마디(웹 SDK, 규칙)"],
        ["2강 Firestore 데이터베이스", "메뉴를 menus 컬렉션으로, 서버는 Admin SDK"],
        ["3강 로그인 (Auth)", "가입과 로그인, " + M("__session") + " 쿠키, 내 주문"],
        ["4강 실시간 주문 현황 만들기", M("onSnapshot") + "과 정리 함수, " + M("admin") + " 표시, 403, public/images 사진"]]
o.append(grid(96, 196, ["강의", "카페에 붙인 것"], rows, [600, 1128], 27, 110, attrs=STAGGER(1)))
o.append(caption(760, "읽기는 화면이 규칙을 거쳐 지켜보고, 쓰기는 서버가 Admin SDK로 해요.", 2, INK, 32))
W("recap", o, "Firebase 네 강의를 정리해요. 1강에서 Spark 요금제와 에뮬레이터를 보고 손님 한마디를 웹 SDK와 보안 규칙으로 만들었어요. 2강에서 메뉴를 Firestore로 옮기고 서버는 Admin SDK로 읽고 썼어요. 3강에서 가입과 로그인, __session 쿠키, 내 주문을 붙였어요. 오늘 4강에서는 onSnapshot으로 주문 현황을 실시간으로 바꾸고, admin 표시로 관리자만 모든 주문을 보게 했어요. 메뉴 사진은 public/images에서 골라요. 읽기는 화면이 규칙을 거쳐 지켜보고, 쓰기는 서버가 Admin SDK로 한다는 역할 나누기가 네 강의 내내 같았어요.")

o = [sec("vs", bg="#FFFFFF")] + head("정리", "같은 카페를 Supabase와 Firebase로 만들어 봤어요")
rows = [["데이터", "Postgres 표, 서버에서 pg로 SQL (Supabase 2강)", "Firestore 컬렉션, 서버에서 Admin SDK (2강)"],
        ["로그인", "supabase-js와 @supabase/ssr, getClaims (Supabase 3강)", "Firebase Auth와 세션 쿠키 (3강)"],
        ["권한", "서버 코드가 확인, RLS는 켜고 정책 없음", "보안 규칙, 서버 코드의 requireAdmin (4강)"],
        ["사진", "Storage 버킷, 무료 플랜에서 (Supabase 4강)", "Storage는 Blaze라서 public/images (4강)"],
        ["실시간", "이 과정에서 다루지 않았어요", "onSnapshot (4강)"],
        ["무료로 쓸 때", "1주일 쉬면 프로젝트가 멈춰요 (Supabase 1강)", "하루 읽기 5만 번 (1강)"]]
o.append(grid(96, 196, ["", "Supabase 1강~4강", "Firebase 1강~4강"], rows, [260, 734, 734], 25, 98, attrs=STAGGER(1)))
W("vs", o, "같은 카페를 두 서비스로 만들어 봤어요. 데이터는 Supabase에서 Postgres 표에 SQL로, Firebase에서 Firestore 컬렉션에 문서로 넣었어요. 둘 다 서버에서 읽고 썼어요. 로그인은 각자의 SDK로 붙였어요. 권한은 Supabase에서 서버 코드가 확인했고, Firebase에서는 브라우저가 직접 읽는 곳을 보안 규칙이 지키고 서버의 쓰기는 requireAdmin이 지켜요. 사진은 Supabase는 무료 플랜의 Storage에, Firebase는 Blaze가 필요해서 public/images에 뒀어요. 실시간은 Firebase에서만 다뤘어요. 무료로 쓸 때 Supabase는 1주일 쉬면 프로젝트가 멈추고, Firebase Spark는 하루 사용량 한도가 있어요. 어느 쪽이 낫다기보다 무엇이 필요한지에 따라 골라요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "실시간 주문 현황에 쓰는 줄")
CA = [("지켜보기", 'const stop = onSnapshot(q,\n  (snap) => setOrders(...),\n  (e) => setError(e.message));'),
      ("정리", "return () => { stopOrders(); stopAuth(); };"),
      ("모든 주문", 'query(collection(db, "orders"),\n  orderBy("id", "desc"))'),
      ("내 주문", 'where("userId", "==", user.uid)')]
CB = [("규칙", "|| request.auth.token.admin == true"),
      ("표시 붙이기", "setCustomUserClaims(uid, { admin: true })"),
      ("실행", "node --env-file=.env.local\n  scripts/make-admin.mjs owner@example.com"),
      ("새 토큰", "다시 로그인 · getIdToken(true)"),
      ("서버 확인", "await requireAdmin();")]


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    y = 250
    for a_, b_ in rows:
        hh = 44 + 30 * (b_.count("\n") + 1)
        body = light(b_) if a_ not in ("규칙", "새 토큰") else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:150px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a_))
                   + p(f"flex:1;font-family:{MONO};font-size:19px;line-height:30px;color:{INK};white-space:pre", body) + '</div>')
        y += hh
    return out


o += sheet(96, "화면에서 지켜보기", FIRE, CA, 900)
o += sheet(1050, "관리자 표시", AUTH, CB, 774)
W("cheatsheet", o, "오늘 쓴 줄을 한 장에 모았어요. 왼쪽은 화면에서 지켜보는 줄이에요. onSnapshot의 세 칸, 정리 함수, 관리자 화면의 모든 주문 쿼리, 손님 화면의 내 주문 조건이에요. 오른쪽은 관리자 표시예요. 규칙에 더한 줄, 표시를 붙이는 Admin SDK 함수와 실행 명령, 새 토큰을 받는 두 방법, 서버의 쓰기 앞에서 부르는 requireAdmin이에요. 실습하다 모양이 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", ERRC, "왜 필요한가", "why", "big"), ("Play", DATA, "가장 작은 예제", "mini1", "cleanup"), ("Search", NXS, "하나씩 보기", "admin1", "imgshot"),
         ("Clock", AUTH, "비교", "cmp1", "cost"), ("Warning", RED, "오류와 함정", "er1", "er3"), ("Star", BRW, "실제 상황", "rt1", "rt3")]
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
SECTIONS["p3"] = {"description": "하나씩 보기", "start": "admin1"}
want = ["cover", "toc", "why", "why2", "big", "mini1", "mini2", "myorders", "cleanup",
        "admin1", "live", "neworder", "rules", "claim", "seq", "why403", "proxy", "api", "get", "storage", "images", "imgshot",
        "cmp1", "cost", "er1", "er2", "er3", "rt1", "rt2", "rt3", "trouble", "recap", "vs", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
SECTIONS = {k: SECTIONS[k] for k in ("intro", "p1", "p2", "p3", "p4", "p5", "p6", "wrap")}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a_, 0)}~{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}~{page.get("cheatsheet", 0)}쪽은 막힐 때, 정리, 두 서비스 비교, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 새로 고쳐야 바뀌는 3강의 주문 화면과 Next.js 17강의 5초마다 받기, Firestore가 바뀐 문서를 보내 주는 큰 그림이에요. 2파트는 문서 하나를 지켜보는 작은 예제와 MyOrders의 onSnapshot, 두 구독을 끊는 정리 함수예요. 3파트는 관리자 화면, 두 화면이 같이 바뀌는 모습, 관리자 규칙과 make-admin, 403이 두 번 나오는 까닭, proxy와 requireAdmin, 지운 GET, public/images 사진을 하나씩 봐요. 4파트는 5초마다 받기와 지켜보기를 숫자와 요금으로 비교하고, 5파트는 정리 함수 빠뜨리기, 새 표시가 없는 토큰, 규칙보다 넓은 쿼리예요. 6파트는 점심시간, 새 직원, 클라우드에서 달라지는 점이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-17T05:00:00Z"}, "lists": "js", "title": "실시간 주문 현황 만들기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
