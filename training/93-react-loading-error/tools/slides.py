# Slides of deck 93, cover to part 3. Run through gen.py, which defines the helpers.
BX, BW = 1250, 574     # where the browser satellite sits on most slides
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. loading state", "3. try / catch / finally", "4. 수업에서 막혔던 곳", "5. 오류와 함정", "6. 실제 상황"


def pr(shot, word):
    """The rect of the first <p> whose text starts with word, in css px of that screenshot."""
    return next(x["rect"] for x in dom(shot)["p"] if x["text"].startswith(word))


def tr(shot, word, wcss):
    """A tight rect around a centered line of text of about wcss css px."""
    r = pr(shot, word)
    return (r[0] + r[2] / 2 - wcss / 2, r[1] - 2, wcss, r[3] + 4)


def rowy(top, k, h=52):
    """Center y of Console row k (single line rows) of console(x, top, ...)."""
    return top + 48 + k * h + h / 2


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 14강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">로딩과 오류<br>상태 처리</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">loading과 error state,<br>try / catch / finally로 이어 붙여요</p>']
CX = 1180
for k, (t, c, sub) in enumerate([("불러오는 중…", "#E79A2C", "loading"), ("메뉴 카드 4장", "#5BC48A", "menus"), ("불러오지 못했어요", "#F08A8A", "error")]):
    y = 190 + k * 210
    cov.append(nbox(CX, y, 560, 150, t, c, sub, 2 + k, fs=36, fill="#252C3A", subc="#C9D2E3"))
cov.append(f'<svg{fade(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible"><path d="M{CX - 50},190 L{CX - 50},820" stroke="#8D97AA" stroke-width="4" fill="none" stroke-dasharray="10 10"/></svg>')
cov.append(p(f"position:absolute;left:{CX - 40}px;top:870px;font-family:{MONO};font-size:26px;color:#8D97AA", "서버 요청 하나, 화면 세 갈래", fade(2)))
W("cover", cov, "오늘은 서버에서 데이터를 받아 올 때 기다리는 동안과 실패했을 때의 화면을 만들어요. 13강에서 파이썬 서버의 menus.json을 fetch로 받아 왔어요. 서버가 빠르게 답할 때는 잘 돌아가요. 서버가 느리거나 꺼져 있으면 손님은 빈 화면만 봐요. 그래서 loading과 error state를 하나씩 더하고, 자바스크립트 10강에서 배운 try, catch, finally를 fetch에 붙여요. 수업에서 try와 catch를 async 함수 밖에 두었더니 오류가 잡히지 않았던 일도 시간 순서로 풀어 봐요. 이 덱은 수업 내용을 복습하도록 정리했어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "서버가 3초 늦으면, 그 3초 동안 '찾는 메뉴가 없어요'가 떠요")
# hero: the real browser, its picture swapping when the answer arrives; under it the 3 seconds as a time bar
bw = Browser(96, 196, 780, "base92_slow", h_css=392, tid="why-b")
o.append(bw.html(extra=bw.img(state="base92_ok", attrs=fade(3))))
o.append(spot(1, *bw.rect(tr("base92_slow", "찾는", 150), 14), pad=10))
o.append(spot_off(3))
TY_ = 196 + bw.h + 84
TX0, TX1 = 96, 876
o.append(f'<div{fade(1)} style="position:absolute;left:{TX0}px;top:{TY_}px;width:{TX1 - TX0}px;height:20px;border-radius:10px;background:#E7E3DA"></div>')
o.append(f'<div{WIPE(2)} style="position:absolute;left:{TX0}px;top:{TY_}px;width:{TX1 - TX0}px;height:20px;border-radius:10px;background:{WAIT}"></div>')
for k in range(4):
    x = TX0 + k * (TX1 - TX0) / 3
    al = "left" if k == 0 else ("right" if k == 3 else "center")
    lx = x if k == 0 else (x - 80 if k == 3 else x - 40)
    o.append(p(f"position:absolute;left:{lx:.0f}px;top:{TY_ + 34}px;width:80px;text-align:{al};font-family:{MONO};font-size:24px;color:{SUB}", f"{k}초", fade(1)))
o.append(p(f"position:absolute;left:{TX0}px;top:{TY_ - 42}px;font-size:26px;font-weight:700;color:{WAIT}", "서버를 기다리는 중", fade(2)))
o.append(p(f"position:absolute;left:{TX1 - 260}px;top:{TY_ - 42}px;width:260px;text-align:right;font-size:26px;font-weight:700;color:{OKC}", "3초: 답이 왔어요", fade(3)))
# satellite: the code that does it, read line by line with the time bar
ew = ed("base92", a=13, b=19, left=960, top=196, w=864, fs=27)
o.append(ew.html())
i_f = ew.find("await fetch")
o.append(ew.lsp(2, i_f))
o.append(tag(ew.left + 40, ew.top + ew.h + 34, "① 여기서 3초를 기다려요", WAIT, 2, 28, lead=False))
i_m = ew.find("setMenus")
o.append(ew.lsp(3, i_m))
o.append(tag(ew.left + 40, ew.top + ew.h + 86, "② 답이 와야 메뉴가 채워져요", OKC, 3, 28, lead=False))
o.append(lspot_off(4))
o.append(f'<div{rise(4)} style="position:absolute;left:960px;top:{ew.top + ew.h + 170}px;width:864px;box-sizing:border-box;padding:26px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:30px;font-weight:700;line-height:1.45;color:{INK}", "그 3초 동안 menus는 빈 배열이에요.<br>'메뉴가 없다'와 '아직 안 왔다'가 똑같이 보여요") + '</div>')
W("why", o, "13강에서 만든 MenuList예요. 서버가 일부러 3초 늦게 답하게 해 놓고 페이지를 열었어요. 먼저 화면을 봐요. 찾는 메뉴가 없어요라는 글이 떠요. 아래 시간 막대처럼 서버를 기다리는 3초 내내 이 글이 떠 있어요. 오른쪽 코드에서 await fetch 줄이 그 3초를 기다리는 줄이에요. 3초가 지나 답이 오면 setMenus가 메뉴를 채우고, 그때서야 카드가 나와요. 기다리는 동안 menus는 빈 배열이라서 9강에서 검색 결과가 0개일 때 쓰려고 만든 안내가 뜬 거예요. 손님은 메뉴가 정말 없는 건지, 아직 오는 중인 건지 알 수 없어요." + SHOT + PRET)

o = [sec("why2")] + head(P1, "서버가 꺼져 있으면 같은 글이 끝까지 남아요")
bd = Browser(96, 196, 760, "base92_down", h_css=372)
o.append(bd.html())
o.append(box(1, *bd.rect(tr("base92_down", "찾는", 150), 10), RED, 5, 12))
o.append(p(f"position:absolute;left:96px;top:{196 + bd.h + 24}px;width:760px;font-size:30px;font-weight:700;line-height:1.4;color:{INK}", "손님이 보는 화면: 3초가 지나도, 1분이 지나도 이대로예요", fade(1)))
rows = con_rows("base92_down", "base92")
o.append(console(940, 196, 884, rows, 24, rise(2)))
o.append(p(f"position:absolute;left:940px;top:{196 + 48 + 260}px;width:884px;font-size:30px;font-weight:700;line-height:1.4;color:{INK}", "개발자가 F12를 열어야 보이는 Console: 빨간 줄 두 개", fade(2)))
o.append(f'<div{rise(4)} style="position:absolute;left:940px;top:{196 + 48 + 360}px;width:884px;box-sizing:border-box;padding:24px 30px;border-left:8px solid {BADC};background:#FFFFFF;border-radius:0 16px 16px 0">'
         + p(f"font-size:28px;line-height:1.5;color:{INK}", "서버가 안 받아서 Vite가 502를 돌려줘요.<br>res.json()이 빈 답에서 멈추고, 아래 줄은 실행되지 않아요") + '</div>')
W("why2", o, "이번에는 파이썬 서버를 꺼 두고 앱을 열었어요. 화면은 서버가 느릴 때와 똑같이 찾는 메뉴가 없어요예요. 다른 점은 이 글이 끝까지 남는다는 거예요. F12를 열어 Console을 보면 빨간 줄이 두 개 있어요. 서버가 안 받으니 Vite가 502 Bad Gateway를 돌려줬고, res.json()이 빈 답을 JSON으로 읽으려다 Unexpected end of JSON input 오류를 냈어요. 개발자는 Console을 보면 알지만, 손님은 알 길이 없어요. 오늘은 기다리는 중과 실패를 화면에 나눠 보여 줘요." + SHOT + CONS)

# big picture: one request, three real screens
o = [sec("big")] + head(P1, "요청 하나에 화면이 셋 필요해요: 기다리는 중, 성공, 실패")
bwt = Browser(96, 250, 620, "full_slow", h_css=400)
o.append(bwt.html().replace("<div style=\"position:absolute;left:96px", "<div" + rise(1) + " style=\"position:absolute;left:96px", 1))
o.append(chip(96, 196, "loading: true", WAIT, rise(1), 26))
o.append(p(f"position:absolute;left:370px;top:200px;font-size:28px;font-weight:700;color:{WAIT}", "기다리는 중", rise(1)))
RX, RW, RH_ = 1300, 524, 250
bok = Browser(RX, 246, RW, "full_ok", h_css=RH_, y0=196)
bbad = Browser(RX, 246 + bok.h + 100, RW, "full_down", h_css=RH_, y0=196)
for b_, od in ((bok, 2), (bbad, 3)):
    o.append(b_.html().replace(f"<div style=\"position:absolute;left:{RX}px", "<div" + rise(od) + f" style=\"position:absolute;left:{RX}px", 1))
o.append(chip(RX, 190, "menus: 4개", OKC, rise(2), 24))
o.append(p(f"position:absolute;left:{RX + 210}px;top:193px;font-size:28px;font-weight:700;color:{OKC}", "성공", rise(2)))
o.append(chip(RX, bbad.top - 56, "error: \"메뉴를 불러오지…\"", BADC, rise(3), 24))
o.append(p(f"position:absolute;left:{RX + 400}px;top:{bbad.top - 53}px;font-size:28px;font-weight:700;color:{BADC}", "실패", rise(3)))
mx, my = bwt.left + bwt.w + 20, bwt.top + bwt.h / 2
o.append(arrow(mx, my, RX - 24, bok.top + bok.h / 2, OKC, 2, 6, 20, wipe=True))
o.append(arrow(mx, my, RX - 24, bbad.top + bbad.h / 2, BADC, 3, 6, 20, wipe=True))
o.append(label((mx + RX) / 2, (my + bok.top + bok.h / 2) / 2 - 30, "답이 왔어요", OKC, 2, 26, mono=False))
o.append(label((mx + RX) / 2, (my + bbad.top + bbad.h / 2) / 2 + 30, "서버 꺼짐 · 404", BADC, 3, 26, mono=False))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:{bwt.top + bwt.h + 40}px;width:620px;box-sizing:border-box;padding:22px 28px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:28px;font-weight:700;line-height:1.45;color:{INK}", "어느 쪽으로 끝나든 기다림은 끝났어요.<br>그래서 끝나면 <span style=\"color:" + FINC + "\">loading을 꼭 꺼요</span>") + '</div>')
W("big", o, "요청 하나는 이렇게 흘러가요. 서버에 물어본 순간부터 기다리는 중이에요. 이때는 왼쪽처럼 불러오는 중이에요를 보여 줘야 해요. 서버가 답하면 성공이고, 메뉴 카드가 나와요. 서버가 꺼졌거나 404가 오면 실패이고, 불러오지 못했어요라는 안내가 나와요. 세 화면은 오늘 완성할 앱을 실제로 찍은 거예요. 지금 코드에는 menus 하나뿐이라서 세 경우가 모두 같은 화면이었어요. 그래서 loading과 error라는 state를 하나씩 더해요. 칩에 적은 값이 각 화면을 정하는 state예요. 그리고 성공이든 실패든 끝나면 loading을 꺼야 해요. 이 규칙이 3파트의 finally로 이어져요." + SHOT)

# =====================================================================================================================
# Part 2: loading
# =====================================================================================================================
o = [sec("lo1")] + head(P2, "loading을 true로 시작하고, 그 동안 안내 글을 그려요")
e1 = ed("lo", a=9, b=12, top=196, w=1110, fs=26)
o.append(e1.html())
i_l = e1.find("loading")
o.append(e1.tint(1, i_l, 1, WAIT, 0.30))
o.append(tag(e1.end(i_l) + 26, e1.cy(i_l), "처음엔 true", WAIT, 1, 24))
e2 = ed("lo", a=36, b=44, top=e1.top + e1.h + 24, w=1110, fs=24)
o.append(e2.html())
i_j = e2.find("{loading && (")
o.append(e2.tint(2, i_j, 3, WAIT, 0.26))
o.append(tag(e2.end(i_j + 1) + 26, e2.cy(i_j + 1), "true면 보여요", WAIT, 2, 24))
i_n = e2.find("!loading &&")
o.append(e2.boxw(3, i_n, "!loading", BADC))
o.append(tag(e2.end(i_n) + 26, e2.cy(i_n), "기다림이 끝난 뒤에만 '없어요'", BADC, 3, 24))
bl = Browser(BX, 196, BW, "lo_slow", h_css=326)
o.append(bl.html())
o.append(spot(4, *bl.rect(pr("lo_slow", "메뉴를"), 14), pad=8))
o.append(spot_off(5))
o.append(sat_label(BX, 196 + bl.h + 18, "서버가 늦게 답하는 동안", GRAY, fade(4), 22))
o.append(why("state가 menus 하나뿐이면 '아직 안 왔다'를 적을 자리가 없어서, true와 false를 가진 loading을 따로 둬요.", 6))
W("lo1", o, "loading이라는 state를 하나 더 만들어요. true와 false 중 하나를 담는 값이라서 useState에 true를 넣어요. 페이지가 열리면 곧바로 요청을 보내니까 처음부터 기다리는 중이에요. 화면에는 두 줄을 더해요. loading이 true일 때만 메뉴를 불러오는 중이에요를 보여 줘요. 그리고 9강에서 만든 찾는 메뉴가 없어요에는 loading이 아닐 때만이라는 조건을 붙여요. 그러지 않으면 기다리는 동안에도 메뉴가 없다고 말해요. 이제 서버가 늦게 답하는 3초 동안 불러오는 중이에요가 떠요." + SHOT + PRET + CLIP)

o = [sec("lo2")] + head(P2, "답을 받은 다음 줄에서 loading을 꺼요")
e3 = ed("lo", a=14, b=23, top=196, w=1110, fs=28)
o.append(e3.html())
for od, needle, txt, c in [(1, "await fetch", "기다려요", WAIT), (2, "setMenus", "메뉴를 담아요", OKC), (3, "setLoading(false)", "이제 기다림이 끝났어요", WAIT)]:
    i_ = e3.find(needle)
    o.append(e3.lsp(od, i_))
    o.append(tag(e3.end(i_) + 26, e3.cy(i_), txt, c, od, 28))
o.append(lspot_off(4))
bo = Browser(BX, 196, BW, "lo_ok", h_css=520, y0=206)
o.append(bo.html())
o.append(tag(BX, 196 + bo.h + 40, "3초 뒤 메뉴가 나와요", OKC, 4, 28, lead=False))
o.append(tag(96, e3.top + e3.h + 50, "loading은 true로 시작해서 false로 끝나요", INK, 5, 30, lead=False))
W("lo2", o, "loadMenus 함수를 한 줄씩 읽어요. await fetch에서 서버의 답을 기다려요. 답이 오면 res.json으로 꺼낸 데이터를 setMenus로 담아요. 마지막 줄에서 setLoading(false)로 기다림이 끝났다고 알려요. 그러면 React가 화면을 다시 그리면서 불러오는 중이에요는 사라지고 메뉴 카드가 나와요. 서버가 3초 늦게 답해도 이제 3초 동안은 불러오는 중이에요가 보여요. 여기까지는 서버가 정상일 때만 잘 돌아가요." + SHOT + PRET)

o = [sec("lo3")] + head(P2, "서버가 꺼지면 계속 '불러오는 중'이에요")
e4 = ed("lo", a=14, b=23, top=196, w=1110, fs=30)
o.append(e4.html())
i_json = e4.find("res.json()")
o.append(e4.tint(1, i_json, 1, BADC, 0.34))
o.append(e4.boxw(1, i_json, "res.json()", BADC))
for k in (e4.find("setMenus"), e4.find("setLoading(false)")):
    o.append(tint(2, e4.band(k)[0], e4.band(k)[1], e4.band(k)[2], e4.band(k)[3], GRAY, 0.40))
o.append(tag(e4.end(e4.find("setLoading(false)")) + 26, e4.cy(e4.find("setLoading(false)")), "실행되지 않아요", GRAY, 2, 24))
o.append(tag(e4.end(i_json) + 26, e4.cy(i_json), "여기서 오류가 나요", BADC, 1, 24))
bk = Browser(BX, 196, BW, "lo_down", h_css=330)
o.append(bk.html())
o.append(spot(3, *bk.rect(pr("lo_down", "메뉴를"), 14), pad=8))
o.append(spot_off(4))
rows = con_rows("lo_down", "lo")
o.append(console(BX, 196 + bk.h + 28, BW, rows, 20, rise(3)))
o.append(tag(96, e4.top + e4.h + 50, "오류가 난 줄 아래는 실행되지 않아서, loading을 끄는 줄까지 못 가요", INK, 4, 30, lead=False))
W("lo3", o, "이번에는 서버를 껐어요. 서버가 안 받으니 502가 오고, res.json()이 빈 답을 읽다가 오류를 내요. 오류가 난 줄 아래는 실행되지 않아요. setMenus도, 맨 아래 setLoading(false)도 못 가요. loading은 처음 값 true 그대로라서 화면에는 영원히 불러오는 중이에요가 떠요. 기다림이 끝나지 않은 것처럼 보이는 것은 앞 장의 빈 화면보다 더 나쁠 수도 있어요. 실패해도 loading을 끄고 실패를 알려 주려면 오류를 붙잡아야 해요. 자바스크립트 10강에서 배운 try, catch, finally가 그 일을 해요." + SHOT + CONS + PRET)

# =====================================================================================================================
# Part 3: try / catch / finally
# =====================================================================================================================
o = [sec("tc1")] + head(P3, "자바스크립트 10강에서 배운 try, catch, finally를 fetch에 붙여요")
TCL = ["try {", "  // 해 볼 일: 서버에 물어보기", "} catch (err) {", "  // 실패하면: 안내 글 남기기", "} finally {", "  // 마지막에: loading 끄기", "}"]
et = Ed(96, 200, 940, TCL, fname="모양만 보기", fs=40, lh=1.6, folder="try / catch / finally", path="loadMenus 안에 이 모양으로 넣어요")
o.append(et.html())
for k, (a, n, c, t, od) in enumerate([(0, 2, TRYC, "try", 1), (2, 2, BADC, "catch", 2), (4, 2, FINC, "finally", 3)]):
    o.append(et.tint(od, a, n, c, 0.22))
RLS = [("try", "해 볼 일", "오류가 나면 그 줄 아래는 건너뛰고 catch로 가요", TRYC, 1), ("catch", "실패했을 때", "오류가 나지 않으면 건너뛰어요", BADC, 2),
       ("finally", "마지막에 꼭", "성공해도 실패해도 한 번 실행돼요", FINC, 3)]
for k, (nm, a_, b_, c, od) in enumerate(RLS):
    y = 220 + k * 250
    o.append(f'<div{rise(od)} style="position:absolute;left:1100px;top:{y}px;width:724px;height:220px;border-left:6px solid {c};padding-left:28px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center;gap:8px">'
             + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:{c}", nm) + p(f"font-size:30px;font-weight:700;color:{INK}", a_) + p(f"font-size:26px;color:{SUB}", b_) + '</div>')
o.append(tag(96, et.top + et.h + 50, "자바스크립트 10강에서는 JSON.parse를 감쌌고, 오늘은 서버 요청을 감싸요", INK, 4, 30, lead=False))
W("tc1", o, "자바스크립트 10강에서 배운 모양을 다시 봐요. try 안에는 실패할 수도 있는 일을 적어요. 오류가 나면 그 줄 아래는 건너뛰고 catch로 가요. catch는 실패했을 때만 실행돼요. finally는 성공해도 실패해도 마지막에 한 번 실행돼요. 자바스크립트 10강에서는 깨진 설정 파일을 JSON.parse로 읽을 때 이 모양을 썼어요. 오늘은 서버에 물어보는 fetch와 res.json을 try에 넣어요. 서버가 꺼지거나 답이 이상한 것이 바로 실패할 수도 있는 일이에요.")

o = [sec("tc2")] + head(P3, "loadMenus 안에 세 블록을 한 번에 넣어요")
e5 = ed("full", a=15, b=34, top=190, w=1250, fs=24)
o.append(e5.html())
blocks = [("try {", "} catch", 1, TRYC, "해 보기"), ("} catch", "} finally", 2, BADC, "실패하면"), ("} finally", "    }\n", 3, FINC, "마지막에")]
i_try, i_cat, i_fin = e5.find("try {"), e5.find("} catch"), e5.find("} finally")
i_end = e5.find("    loadMenus();") - 1
for (a_, b_, od, c, t) in [(i_try, i_cat, 1, TRYC, "try: 서버에 물어봐요"), (i_cat, i_fin, 2, BADC, "catch: 안내 글을 남겨요"), (i_fin, i_end, 3, FINC, "finally: loading을 꺼요")]:
    o.append(e5.tint(od, a_, b_ - a_, c, 0.20 if c != BADC else 0.22))
    o.append(tag(1400, e5.cy(a_) + 6, t, c, od, 26, lead=False))
o.append(note(1400, 412, 424, 'fetch의 { cache: "no-cache" }는<br>13강에서 붙인 그대로 둬요', size=24, attrs=fade(1)))
o.append(why("실패해도 loading을 꺼야 해서, 그 줄을 try와 catch에 따로 적지 않고 finally에 한 번만 적어요.", 4))
W("tc2", o, "loadMenus 함수 안에 세 블록을 넣었어요. 화면의 fetch에는 13강에서 붙인 no-cache 옵션이 안 보이지만 여러분 코드에서는 지우지 말고 그대로 둬요. try 안에는 서버에 물어보고 답을 꺼내 담는 줄을 그대로 옮겨요. catch에는 console.error로 오류를 개발자용으로 남기고, setError로 손님에게 보일 안내 글을 담아요. finally에는 setLoading(false)를 한 번만 적어요. 성공하면 try를 끝까지 달리고 finally로 가요. 실패하면 오류 난 줄에서 catch로 가고 finally로 가요. 어느 쪽이든 마지막에 loading이 꺼져요. error는 문자열이거나 없는 값이라서 꺾쇠로 string | null이라고 적었어요." + PRET)

# two paths
o = [sec("tc3")] + head(P3, "성공한 길과 실패한 길은 이렇게 갈라져요")
ES = dict(top=230, fs=21, a=16, b=30)
eL = ed("full", left=96, w=840, **ES)
eR = ed("full", left=984, w=840, **ES)
o.append(eL.html() + eR.html())
o.append(p(f"position:absolute;left:96px;top:176px;font-size:30px;font-weight:900;color:{OKC}", "성공했을 때 (서버가 켜져 있어요)", fade(1)))
o.append(p(f"position:absolute;left:984px;top:176px;font-size:30px;font-weight:900;color:{BADC}", "실패했을 때 (서버가 꺼져 있어요)", fade(1)))


def rl(ed_, needle, nth=0):
    return ed_.find(needle, nth)


def num(ed_, i, n, c, od):
    return p(f"position:absolute;left:{ed_.left + ed_.w - 58}px;top:{ed_.cy(i) - 17:.0f}px;width:34px;height:34px;border-radius:50%;background:{c};color:#FFFFFF;font-size:20px;font-weight:900;line-height:34px;text-align:center", str(n), rise(od))


gl = [("try {", OKC), ("await fetch", OKC), ("if (!res.ok)", OKC), ("await res.json", OKC), ("setMenus", OKC), ("} finally", FINC)]
for k, (nd, c) in enumerate(gl):
    i = rl(eL, nd)
    o.append(eL.tint(2 + k, i, 1, c, 0.26)) if k < 5 else o.append(eL.tint(2 + k, i, 2, c, 0.26))
    o.append(num(eL, i, k + 1, c, 2 + k))
for nd in ("} catch", "console.error", "setError"):
    i = rl(eL, nd)
    o.append(tint(1, *eL.band(i), GRAY, 0.34))
bl_ = [("try {", TRYC), ("await fetch", TRYC), ("if (!res.ok)", TRYC), ("throw new Error", BADC), ("} catch", BADC), ("} finally", FINC)]
for k, (nd, c) in enumerate(bl_):
    i = rl(eR, nd)
    o.append(eR.tint(2 + k, i, {"} catch": 3, "} finally": 2}.get(nd, 1), c, 0.26))
    o.append(num(eR, i, k + 1, c, 2 + k))
for nd in ("await res.json", "setMenus"):
    i = rl(eR, nd)
    o.append(tint(2, *eR.band(i), GRAY, 0.34))
o.append(tag(96, 230 + eL.h + 40, "catch는 건너뛰어요. finally까지 모두 실행돼요", OKC, 3, 28, lead=False))
o.append(tag(984, 230 + eR.h + 40, "throw에서 catch로 건너뛰어요. 회색 줄은 실행되지 않아요", BADC, 3, 28, lead=False))
W("tc3", o, "같은 코드를 두 번 따라가 봐요. 서버가 켜져 있으면 try를 위에서 아래로 끝까지 달려요. 응답이 정상이라 if 안의 throw는 건너뛰고, json을 꺼내 setMenus로 담아요. catch 블록은 통째로 건너뛰고 finally가 실행돼요. 서버가 꺼져 있으면 응답은 오지만 ok가 false예요. if 안의 throw가 오류를 던지고, 그 아래 json과 setMenus는 실행되지 않아요. 곧바로 catch로 가서 안내 글을 담고, 마지막에 finally가 실행돼요. 회색으로 칠한 줄이 건너뛴 줄이에요. 번호는 실행된 순서예요." + PRET)

# res.ok
o = [sec("tc4")] + head(P3, "404도 '답이 왔다'고 해서 res.ok로 직접 확인해요")
o.append(p(f"position:absolute;left:96px;top:176px;font-size:28px;color:{SUB}", "주소를 /api/menu.json으로 잘못 적었어요 (menus가 아니라 menu). 서버는 404를 돌려줘요", fade(1)))
eA = Ed(96, 236, 820, ['const res = await fetch("/api/menu.json");', "const data = await res.json();"], fname="MenuList.tsx", fs=28, folder="res.ok 없이", path="res.ok 없이")
eB = Ed(984, 236, 840, ['const res = await fetch("/api/menu.json");', "if (!res.ok) {", "  throw new Error(`서버 응답 오류: ${res.status}`);", "}", "const data = await res.json();"], fname="MenuList.tsx", fs=25, folder="res.ok 확인", path="res.ok 확인")
o.append(eA.html() + eB.html())
CY4 = max(eA.top + eA.h, eB.top + eB.h) + 90
o.append(p(f"position:absolute;left:96px;top:{CY4 - 56}px;font-size:30px;font-weight:900;color:{BADC}", "확인하지 않으면", fade(2)))
o.append(p(f"position:absolute;left:984px;top:{CY4 - 56}px;font-size:30px;font-weight:900;color:{OKC}", "확인하고 던지면", fade(3)))
ra = con_rows("nook", "e_nook", skip_net=True)
rb = con_rows("e404", "e_404", skip_net=True)
o.append(console(96, CY4, 820, ra[-1:], 23, rise(2)))
o.append(console(984, CY4, 840, rb[-1:], 23, rise(3)))
o.append(tag(96, CY4 + 190, "원인이 '404'가 아니라 'JSON이 이상해요'로 보여요", BADC, 2, 28, lead=False))
o.append(tag(984, CY4 + 190, "원인이 그대로 보여요: 404", OKC, 3, 28, lead=False))
i_ok = eB.find("if (!res.ok)")
o.append(eB.boxw(4, i_ok, "if (!res.ok) {", OKC))
o.append(eA.tint(1, 1, 1, BADC, 0.26))
o.append(why("fetch는 404와 500에도 '답이 왔다'며 끝나서, 직접 ok를 확인해 throw해야 catch가 받아요.", 5))
W("tc4", o, "주소를 일부러 틀렸어요. menus.json이 아니라 menu.json이에요. 파이썬 서버는 그런 파일이 없다는 404 페이지를 돌려줘요. 이 페이지는 JSON이 아니라 HTML이에요. fetch는 404나 500이어도 서버가 답은 했으니 성공으로 끝나요. fetch가 실패하는 때는 서버에 닿지 못한 경우뿐이에요. 그래서 res.ok를 확인하지 않으면 다음 줄 res.json이 HTML을 읽으려다 Unexpected token 오류를 내요. 사람은 404가 원인인데 JSON이 이상하다고만 보여요. res.ok가 false면 직접 throw new Error로 원인을 적어 던져요. 그러면 catch가 받고, Console에도 서버 응답 오류 404가 그대로 찍혀요." + CONS + PRET)

# error screen
o = [sec("tc5")] + head(P3, "실패하면 error 글이 화면에 나와요")
e6 = ed("full", a=51, b=60, top=196, w=1110, fs=24)
o.append(e6.html())
i_e = e6.find("{error && (")
o.append(e6.lsp(1, i_e, 5))
o.append(tag(e6.end(i_e + 2) + 26, e6.cy(i_e + 2), "error에 글이 있을 때만 보여요", BADC, 1, 24))
o.append(lspot_off(2))
bf = Browser(BX, 196, BW, "full_down", h_css=370)
o.append(bf.html())
o.append(spot(3, *bf.rect(pr("full_down", "메뉴를"), 14), pad=8))
o.append(spot_off(4))
rows = con_rows("full_down", "full")
o.append(console(96, e6.top + e6.h + 30, 1110, rows, 22, rise(4)))
o.append(tag(BX, 196 + bf.h + 40, "손님에게는 안내 글, 개발자에게는 Console", INK, 5, 28, lead=False))
W("tc5", o, "서버를 끈 채로 다시 열어 봐요. 이제 화면에 메뉴를 불러오지 못했어요가 나와요. 불러오는 중이에요는 finally 덕분에 사라졌어요. 아래 Console에는 console.error가 남긴 Error: 서버 응답 오류 502가 있어요. 두 곳에 다르게 보여 주는 이유가 있어요. 손님에게는 쉬운 안내 글을, 개발자에게는 정확한 원인을 남겨요. 그래서 setError에는 고정된 안내 글을 넣고, 오류 자체는 console.error로 찍어요. 첫 줄의 Failed to load resource는 브라우저가 502 응답을 보고 스스로 남긴 줄이에요." + SHOT + CONS + PRET + CLIP)

# where finally goes
o = [sec("tc6")] + head(P3, "loading을 끄는 줄은 finally 한 곳이 가장 안전해요")
VA = [("A. 성공한 줄 끝에만", ["try {", "  const data = await res.json();", "  setMenus(data);", "  setLoading(false);", "} catch (err) {", '  setError("…");', "}"], BADC, "실패하면 영원히 로딩이에요", [3]),
      ("B. try와 catch 끝에 둘 다", ["try {", "  setMenus(data);", "  setLoading(false);", "} catch (err) {", '  setError("…");', "  setLoading(false);", "}"], WAIT, "되지만 두 곳이에요. 하나 빼먹기 쉬워요", [2, 5]),
      ("C. finally에 한 번", ["try {", "  setMenus(data);", "} catch (err) {", '  setError("…");', "} finally {", "  setLoading(false);", "}"], OKC, "성공도 실패도 한 번에 끝나요", [5])]
for k, (t, lines, c, verdict, hl) in enumerate(VA):
    x = 96 + k * 584
    od = 1 + k
    eV = Ed(x, 260, 560, lines, fname="MenuList.tsx", fs=28, folder=t, path=t, attrs=rise(od), lh=1.6)
    o.append(eV.html())
    for h_ in hl:
        o.append(eV.tint(od, h_, 1, c, 0.30))
    o.append(p(f"position:absolute;left:{x}px;top:176px;width:560px;font-size:28px;font-weight:900;color:{c}", e(t), rise(od)))
    o.append(p(f"position:absolute;left:{x}px;top:{eV.top + eV.h + 24}px;width:560px;font-size:28px;font-weight:700;line-height:1.4;color:{c}", e(verdict), rise(od)))

o.append(tag(96, 800, "지금부터는 C 모양으로 써요. 성공해도 실패해도 loading이 한 번 꺼져요", INK, 4, 32, lead=False))
W("tc6", o, "loading을 끄는 줄을 어디에 둘지 세 가지로 비교해요. A는 성공한 줄 끝에만 적은 거예요. 지난 장 코드와 같아서, 실패하면 setLoading(false)에 닿지 못하고 영원히 로딩이에요. B는 try와 catch 끝에 둘 다 적은 거예요. 되기는 하지만 같은 줄을 두 번 적어서, 나중에 하나를 빼먹기 쉬워요. 코드를 고치다 try 안에 return을 넣으면 한쪽은 건너뛰기도 해요. C는 finally에 한 번만 적은 거예요. 성공해도 실패해도 반드시 실행돼서 가장 안전해요. 지금부터 C를 써요.")
