# Slides of deck 98, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 서버 컴포넌트", "3. 'use client'", "4. 경계를 어디에 긋나요", "5. 오류와 함정", "6. 실제 상황"
BX, BW = 1290, 534     # where the browser satellite sits on most slides


def el(shot, kind, word, nth=0):
    """The rect (css px) of the nth element of kind whose text starts with word."""
    return [x["rect"] for x in dom(shot)[kind] if x["text"].startswith(word)][nth]


def ovh(shot, w):
    b = ov_box(shot)
    return int(w * (b[3] - b[1]) / (b[2] - b[0]))


def ovpt(shot, x, y, w, px_, py_):
    """Where a point of the overlay screenshot (image px, 2x) lands when the dialog is drawn at (x, y) with width w."""
    b = ov_box(shot)
    s = w / (b[2] - b[0])
    return x + px_ * s, y + py_ * s


def ovbox(order, shot, x, y, w, a, color, width=4):
    """A pen box around (x0, y0, x1, y1) given in px of the cropped dialog."""
    xa, ya = ovpt(shot, x, y, w, a[0], a[1])
    xb, yb = ovpt(shot, x, y, w, a[2], a[3])
    return box(order, xa - 6, ya - 4, xb - xa + 12, yb - ya + 8, color, width, 8)


def hl(text, color, weight=700):
    return f'<span style="color:{color};font-weight:{weight}">{text}</span>'


def tline(x, y, text, color, order=None, size=26, w=None, attrs=""):
    at = (fade(order) if order else "") + attrs
    ws = f"width:{w}px;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}font-size:{size}px;font-weight:700;line-height:1.45;color:{color};word-break:keep-all", text, at)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 5강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:84px;font-weight:900;line-height:1.16;color:#F6F5F1">서버 컴포넌트와<br>클라이언트 컴포넌트</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">서버 컴포넌트와 \'use client\'로<br>버튼만 브라우저에 보내요</p>']
CX = 1150
cov.append(nbox(CX, 200, 620, 560, "", "#5B8DEF", None, 2, fill="#1F2736"))
cov.append(p(f"position:absolute;left:{CX + 34}px;top:226px;font-family:{MONO};font-size:26px;font-weight:700;color:#8FB4FF", "서버 · MenuCard", fade(2)))
for k, (nm, pr_) in enumerate([("아메리카노", "4500원"), ("모카", "5500원")]):
    y = 290 + k * 220
    cov.append(f'<div{fade(2)} style="position:absolute;left:{CX + 34}px;top:{y}px;width:552px;height:190px;box-sizing:border-box;border-radius:14px;background:#2A3346;padding:22px 26px">'
               + p("font-size:34px;font-weight:900;color:#F6F5F1", nm) + p("margin-top:6px;font-size:26px;color:#C9D2E3", pr_) + '</div>')
    cov.append(f'<div{rise(3)}{DELAY(k * 120)} style="position:absolute;left:{CX + 60}px;top:{y + 112}px;width:500px;height:58px;box-sizing:border-box;border:4px solid #F0A43A;border-radius:12px;background:#3A2E1C;display:flex;align-items:center;gap:22px;padding:0 18px">'
               + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:#F0A43A", "'use client'") + p(f"font-family:{MONO};font-size:24px;color:#F6F5F1", "− 0잔 +") + '</div>')
cov.append(p(f"position:absolute;left:{CX}px;top:800px;font-family:{MONO};font-size:26px;color:#8D97AA", "카드는 서버에서, 버튼만 브라우저로", fade(3)))
W("cover", cov, "오늘은 Next.js에서 컴포넌트가 어디에서 실행되는지 배워요. 4강까지 만든 메뉴 페이지에 React 9강에서 만든 수량 버튼을 그대로 넣으면 오류가 나요. Next.js의 컴포넌트는 처음에 모두 서버에서 실행되는 서버 컴포넌트이기 때문이에요. 버튼처럼 브라우저에서 눌려야 하는 부분만 'use client' 한 줄을 붙여 브라우저로 보내요. 오른쪽 그림처럼 카드는 서버가 그리고, 수량 버튼만 브라우저에서 움직이게 나누는 것이 오늘 목표예요. 사용한 버전은 Next.js 16.5.1, React 19.3.1, Node.js 26.14.0이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "React 9강의 수량 버튼을 그대로 옮겼더니 빨간 창이 떠요")
e0 = ed("why", a=0, b=21, left=96, top=196, w=760, fs=21)
o.append(e0.html())
i_u = e0.find("useState")
o.append(e0.boxw(1, i_u, "useState", ERR))
i_s = e0.find("const [qty")
o.append(e0.tint(1, i_s, 1, ERR, 0.22))
o.append(tag(96, e0.top + e0.h + 40, "useState 줄은 React 9강 그대로, 바뀐 건 프로젝트(Vite → Next.js)예요", INK, 1, 26, lead=False))
OW = 920
h0, img0 = ov(904, 196, OW, "why", attrs=rise(2), tid="why-ov")
o.append(img0)
o.append(ovbox(3, "why", 904, 196, OW, (44, 188, 1890, 280), ERR, 5))
o.append(tline(904, 196 + h0 + 26, "useState는 Client Component에서만 쓸 수 있대요", ERR, 3, 28))
W("why", o, "4강에서 만든 next-cafe의 메뉴 페이지에 React 9강의 MenuCard를 그대로 가져왔어요. 카드마다 빼기와 더하기 버튼이 있고 useState로 잔 수를 세는 코드예요. 저장하고 localhost:3000/menu를 열면 Next.js가 빨간 Build Error 창을 띄워요. 상세 페이지로 가는 Link와 id만 더했고, useState 줄은 React 9강 그대로예요. 달라진 건 Vite 프로젝트에서 Next.js 프로젝트로 옮겼다는 거예요. 오류 문장은 useState를 React Server Component 모듈에 가져왔고, 이 기능은 Client Component에서만 쓸 수 있다고 말해요." + PRET + OVL + CLIP)

o = [sec("why2")] + head(P1, "오류 창의 세 군데만 읽으면 돼요")
OW2 = 1180
h1, img1 = ov(96, 196, OW2, "why", h_max=740)
o.append(img1)
for od, a, txt, c in [(1, (44, 192, 1890, 226), "① useState를 서버 컴포넌트 파일에 가져왔어요", ERR),
                      (2, (44, 246, 1450, 280), "② 고치려면 \"use client\"를 붙이래요", CLI),
                      (3, (60, 800, 560, 1000), "③ 어느 파일인지: Import trace", SRV)]:
    o.append(ovbox(od, "why", 96, 196, OW2, a, c, 5))
    o.append(tline(1330, 236 + (od - 1) * 150, txt, c, od, 28, w=494))
o.append(f'<div{rise(4)} style="position:absolute;left:1330px;top:700px;width:494px;box-sizing:border-box;padding:26px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}">'
         + p(f"font-size:28px;font-weight:700;line-height:1.5;color:{INK}", "처음 보는 말이 둘이에요.<br>" + hl("Server Component", SRV) + "와 " + hl("Client Component", CLI)) + '</div>')
W("why2", o, "오류 창에서 읽을 곳은 세 군데예요. 첫째, useState에 의존하는 모듈을 React Server Component 모듈에 가져왔다는 문장이에요. 둘째, 고치려면 파일이나 그 부모에 use client 지시어를 붙이라는 문장이에요. 셋째, 맨 아래 Import trace예요. page.tsx가 MenuCard.tsx를 불러왔고, 두 파일 모두 Server Component라고 적혀 있어요. 그렇다면 서버 컴포넌트와 클라이언트 컴포넌트가 무엇인지부터 알아야 해요. 지금 열어 보면 오류 창의 버전 옆에 (stale)이 붙어 있을 수 있어요. 더 새 버전의 Next.js가 나왔다는 표시라서 수업은 그대로 해도 돼요." + OVL)

# big picture
o = [sec("big")] + head(P1, "Next.js는 컴포넌트를 서버에서 먼저 실행해요")
# left: Vite (82-93), right: Next.js
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GRAY}", "Vite (React 3~14강)", fade(1)))
o.append(nbox(96, 250, 360, 130, "서버", GRAY, "파일만 건네요", 1, fs=30))
o.append(nbox(96, 520, 360, 200, "브라우저", CLI, "모든 컴포넌트를 실행", 1, fs=30))
o.append(arrow(276, 390, 276, 510, GRAY, 1, 5, 18))
o.append(label(276, 450, "App.tsx 코드 전부", GRAY, 1, 22, mono=False))
o.append(f'<div{fade(1)} style="position:absolute;left:560px;top:196px;width:4px;height:700px;background:{LINE}"></div>')
o.append(p(f"position:absolute;left:660px;top:196px;font-size:30px;font-weight:900;color:{INK}", "Next.js (오늘)", fade(2)))
o.append(nbox(660, 250, 1164, 220, "", SRV, None, 2, fill="#F3F7FE"))
o.append(p(f"position:absolute;left:690px;top:268px;font-family:{MONO};font-size:28px;font-weight:700;color:{SRV}", "서버 (npm run dev)", fade(2)))
o.append(nbox(700, 320, 300, 120, "page.tsx", SRV, "서버 컴포넌트", 2, fs=26))
o.append(nbox(1040, 320, 300, 120, "MenuCard", SRV, "서버 컴포넌트", 2, fs=26))
o.append(nbox(1380, 320, 410, 120, "QtyButton", CLI, "'use client'", 3, fs=26, dash=True))
o.append(nbox(660, 620, 1164, 240, "", CLI, None, 4, fill="#FFF8EE"))
o.append(p(f"position:absolute;left:690px;top:638px;font-family:{MONO};font-size:28px;font-weight:700;color:{CLI}", "브라우저", fade(4)))
o.append(chip(700, 700, "다 그린 HTML", SRV, rise(4), 26))
o.append(chip(1380, 700, "QtyButton 코드만", CLI, rise(4), 26))
o.append(arrow(850, 480, 850, 690, SRV, 4, 5, 18, wipe=True))
o.append(arrow(1585, 480, 1585, 690, CLI, 4, 5, 18, wipe=True))
o.append(tline(700, 780, "서버 코드는 브라우저로 안 와요. 결과(HTML)만 와요", INK, 5, 28))
W("big", o, "React 3강부터 14강까지 쓴 Vite에서는 서버가 파일만 건넸어요. App.tsx를 포함한 모든 컴포넌트 코드가 브라우저로 가고, 브라우저가 실행해서 화면을 그렸어요. Next.js는 달라요. 컴포넌트를 먼저 서버에서 실행해요. 이렇게 서버에서 실행되는 컴포넌트를 서버 컴포넌트라고 하고, App Router에서는 따로 적지 않으면 모든 컴포넌트가 서버 컴포넌트예요. 서버 컴포넌트는 다 그린 결과만 브라우저로 보내고 코드는 보내지 않아요. 버튼처럼 브라우저에서 눌려야 하는 컴포넌트에만 use client를 붙이면, 그 코드가 브라우저에도 가서 움직여요. 이 컴포넌트를 클라이언트 컴포넌트라고 해요.")

# =====================================================================================================================
# Part 2: server component
# =====================================================================================================================
o = [sec("s1")] + head(P2, "서버 컴포넌트의 console.log는 터미널에 찍혀요")
e1 = ed("srvlog", a=9, b=27, left=96, top=196, w=900, fs=22)
o.append(e1.html())
i_l = e1.find("console.log")
o.append(e1.lsp(1, i_l))
tl = term_lines("srvlog", n=5)
t1 = Term(1040, 196, 784, [(l, tk(l)) for l in tl], fs=22, attrs=rise(2))
o.append(t1.html())
o.append(tint(2, *t1.band(0, 4), SRV, 0.28))
o.append(sat_label(1040, 196 + t1.h + 14, "npm run dev를 켠 VS Code 터미널", GRAY, fade(2)))
cl = logs("srvlog", "MenuCard")
rows = [("log", b, t, "") for b, t in cl]
CY = 196 + t1.h + 70
o.append(con2(1040, CY, 784, rows, 20, rise(3)))
o.append(tag(1040, CY + 48 + 4 * 52 + 40, "브라우저 Console에는 Server 표시를 달고 다시 보여 줘요", GRAY, 3, 24, lead=False))
o.append(lspot_off(4))
W("s1", o, "MenuCard에 console.log 한 줄을 넣었어요. 수량 버튼 자리는 잠깐 글자로 비워 뒀어요. 메뉴 페이지를 열면 이 줄이 npm run dev를 켠 터미널에 네 번 찍혀요. 카드 네 장을 서버가 그렸다는 뜻이에요. React 3~14강의 Vite에서는 console.log가 늘 브라우저 Console에만 찍혔어요. 브라우저 Console에도 같은 줄이 보이지만 앞에 회색 Server 표시가 붙어 있어요. 개발 중에 보기 쉽도록 Next.js가 서버에서 찍힌 줄을 옮겨 보여 주는 거예요." + PRET + TERM + CONS)

# s2: view-source has the menu text
o = [sec("s2")] + head(P2, "브라우저가 받은 HTML에 메뉴가 이미 들어 있어요")
src = SH["srvlog"]["source"]
k0 = src.index('<div class="rounded-xl border border-amber-200 bg-white p-4"><h2 class="text-2xl font-bold text-amber-900"><a href="/menu/1">')
frag = src[k0:k0 + 420]
parts_ = re.findall(r"<[^>]+>|[^<]+", frag)
lines_, cur = [], ""
for t_ in parts_:
    if cur and len(cur) + len(t_) > 58:
        lines_.append(cur)
        cur = ""
    cur += t_
lines_.append(cur)
lines_ = ["…"] + lines_[:7] + ["…"]
sv = Src(96, 196, 1100, lines_, fs=21)
o.append(sv.html(marks={k: [(w, SRV) for w in ("아메리카노", "4500")] for k in range(len(lines_))}))
o.append(sat_label(96, 196 + sv.h + 14, "Ctrl+U(Mac Cmd+Option+U)로 연 소스 보기, 실제 HTML 일부", GRAY))
o.append(card(1250, 196, 574, None, p(f"font-size:26px;font-weight:900;color:{GRAY}", "React 3강의 Vite 소스 보기")
              + p(f"margin-top:14px;font-family:{MONO};font-size:24px;line-height:1.6;color:{INK}", e('<div id="root"></div>'))
              + p(f"margin-top:10px;font-size:24px;line-height:1.5;color:{SUB}", "빈 상자뿐이었어요. 메뉴는 JS가 나중에 채웠어요"), rise(1)))
o.append(card(1250, 520, 574, None, p(f"font-size:26px;font-weight:900;color:{SRV}", "Next.js 소스 보기")
              + p(f"margin-top:14px;font-size:26px;line-height:1.5;color:{INK}", "메뉴 이름과 가격이 글자로 들어 있어요. 서버가 다 그려서 보냈어요"), rise(2), border=SRV))
o.append(spot(3, 96, sv.ly(1) - 6, 1100, sv.ly(len(lines_) - 1) - sv.ly(1) + 12, pad=8))
o.append(spot_off(4))
W("s2", o, "메뉴 페이지에서 Ctrl+U, Mac에서는 Cmd+Option+U로 소스 보기를 열었어요. 브라우저가 서버에서 받은 HTML 그대로예요. React 3강에서 Vite 프로젝트의 소스 보기를 열었을 때는 root라는 빈 div뿐이었어요. 메뉴는 자바스크립트가 브라우저에서 실행되며 채웠기 때문이에요. Next.js의 HTML에는 아메리카노와 4500이 이미 글자로 들어 있어요. 서버 컴포넌트가 서버에서 실행돼 다 그린 결과를 보냈기 때문이에요. 왼쪽 칸은 긴 HTML 줄을 읽기 좋게 나눠 일부만 보여 줘요." + CLIP)

# s3: server component can read a file
o = [sec("s3")] + head(P2, "서버에서 실행되니까 자바스크립트 7강의 fs로 파일도 바로 읽어요")
e3 = ed("notice", "components/Notice.tsx", left=96, top=196, w=1060, fs=24)
o.append(e3.html())
i_i = e3.find("import")
o.append(e3.under(1, i_i, '"fs"', SRV))
i_r = e3.find("readFileSync(")
o.append(e3.lsp(2, i_r))
o.append(tag(96, e3.top + e3.h + 44, "자바스크립트 7강에서 node main.js로 쓰던 fs와 같아요. 이번에는 Next.js 서버가 실행해요", SRV, 2, 26, lead=False))
o.append(lspot_off(3))
txt = ST["notice"]["files"]["data/notice.txt"].strip()
o.append(card(96, e3.top + e3.h + 100, 1060, None, p(f"font-size:22px;font-weight:700;color:{GRAY}", "data/notice.txt")
              + p(f"margin-top:8px;font-family:{MONO};font-size:26px;color:{INK}", e(txt)), fade(1)))
bn = Browser(BX - 60, 196, BW + 60, "notice", h_css=360)
o.append(bn.html())
o.append(box(3, *bn.rect(el("notice", "p", "이번 주"), 6), SRV, 5, 12))
o.append(why("서버 컴포넌트는 서버에서 실행돼서, 파일이나 데이터베이스를 브라우저를 거치지 않고 바로 읽어요.", 4))
W("s3", o, "서버에서 실행된다는 걸 직접 써먹어 봐요. 공지 글을 data 폴더의 notice.txt에 적어 두고, Notice 컴포넌트가 자바스크립트 7강에서 배운 fs의 readFileSync로 읽어요. 자바스크립트 7강에서는 node main.js로 실행했고, 이번에는 Next.js 개발 서버가 이 함수를 실행해요. 결과는 오른쪽처럼 메뉴 위의 공지 칸이에요. 서버 컴포넌트는 파일이나 데이터베이스처럼 서버에만 있는 것을 바로 읽을 수 있어요. 6강에서는 이 자리에서 서버 데이터를 받아요." + PRET + SHOT)

# s4: what a server component can't do
o = [sec("s4")] + head(P2, "대신 서버에는 사람이 없어요. 누르기와 기억하기는 못 해요")
ROWS = [("useState", "React 9강", "누를 때마다 바뀌는 값을 기억해요", "화면을 다 그리면 서버 일은 끝나요"),
        ("useEffect", "React 9강", "화면을 그린 다음에 할 일", "서버에는 '그린 다음'이 없어요"),
        ("onClick", "자바스크립트 9강", "누를 때 실행할 함수", "누르는 손은 브라우저에 있어요"),
        ("window, localStorage", "React 12강", "브라우저의 창과 서랍", "서버에는 브라우저 창이 없어요")]
o.append(p(f"position:absolute;left:96px;top:200px;width:430px;font-size:24px;font-weight:700;color:{GRAY}", "쓰려는 것", fade(1)))
o.append(p(f"position:absolute;left:560px;top:200px;font-size:24px;font-weight:700;color:{GRAY}", "하는 일", fade(1)))
o.append(p(f"position:absolute;left:1180px;top:200px;font-size:24px;font-weight:700;color:{ERR}", "서버 컴포넌트에서 안 되는 이유", fade(1)))
for k, (a_, ch, b_, c_) in enumerate(ROWS):
    y = 250 + k * 140
    o.append(f'<div{WIPE(1 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:464px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{CLI}", e(a_) + f' <span style="font-family:{SANS};font-size:22px;color:{GRAY}">{ch}</span>')
             + p(f"width:620px;flex:none;font-size:28px;color:{INK}", e(b_))
             + p(f"flex:1;font-size:28px;font-weight:700;color:{ERR}", e(c_)) + '</div>')
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:830px;width:1728px;box-sizing:border-box;padding:24px 32px;border-radius:16px;background:#FFF8EE;border:2px solid {CLI}">'
         + p(f"font-size:30px;font-weight:700;color:{INK}", "이 넷이 필요한 컴포넌트가 " + hl("클라이언트 컴포넌트", CLI) + "예요") + '</div>')
W("s4", o, "서버 컴포넌트는 서버에서 한 번 실행돼 HTML을 만들고 끝나요. 그 자리에는 화면을 보는 사람도, 마우스도 없어요. 그래서 React 9강의 useState처럼 누를 때마다 바뀌는 값을 기억하는 일, useEffect처럼 화면을 그린 다음에 할 일을 못 해요. 자바스크립트 9강의 onClick도 누르는 손이 브라우저에 있으니 서버에서는 의미가 없어요. React 12강의 window와 localStorage는 브라우저에만 있는 물건이에요. 이 넷 중 하나라도 필요하면 그 컴포넌트는 클라이언트 컴포넌트여야 해요. 표의 숫자는 처음 배운 챕터예요.")

# s5: onClick in a server component, the real error
o = [sec("s5")] + head(P2, "onClick만 붙여도 막혀요: Event handlers cannot be passed")
e5 = ed("onclick", a=20, b=31, left=96, top=196, w=860, fs=23)
o.append(e5.html())
i_o = e5.find("onClick")
o.append(e5.boxw(1, i_o, "onClick={() => console.log(\"눌렀어요\")}", ERR))
o.append(tag(96, e5.top + e5.h + 40, "서버 컴포넌트 MenuCard의 담기 버튼", GRAY, 1, 24, lead=False))
OW5 = 830
h5, img5 = ov(996, 196, OW5, "onclickov", attrs=rise(2), h_max=560)
o.append(img5)
o.append(ovbox(3, "onclickov", 996, 196, OW5, (44, 190, 935, 232), ERR))
o.append(ovbox(4, "onclickov", 996, 196, OW5, (44, 333, 1185, 377), CLI))
bo = Browser(96, e5.top + e5.h + 90, 860, "onclick", h_css=196, y0=0)
o.append(bo.html().replace('<div style="position:absolute;left:96px', '<div' + fade(5) + ' style="position:absolute;left:96px', 1))
o.append(tline(996, 196 + h5 + 24, "화면에는 4강의 error.tsx가 대신 떠요", GRAY, 5, 24))
W("s5", o, "수량 버튼 대신 간단한 담기 버튼을 서버 컴포넌트 MenuCard에 붙여 봤어요. useState는 없고 onClick만 있어요. 이번에도 막혀요. Runtime Error 창에 Event handlers cannot be passed to Client Component props라고 나와요. 이벤트를 처리하는 함수는 브라우저로 보낼 수 없다는 뜻이에요. 그 아래 문장이 상호작용이 필요하면 일부를 Client Component로 바꾸라고 알려 줘요. 페이지에서는 4강에서 만든 error.tsx가 오류를 받아 메뉴를 불러오지 못했어요를 보여 줘요. 빨간 창은 왼쪽 아래 Issue 표시를 눌러 연 거예요." + PRET + OVL + SHOT)

# =====================================================================================================================
# Part 3: 'use client'
# =====================================================================================================================
o = [sec("c1")] + head(P3, "파일 맨 위에 \"use client\" 한 줄이면 버튼이 움직여요")
e6 = ed("useclient", a=0, b=14, left=96, top=196, w=900, fs=25)
o.append(e6.html())
o.append(e6.tint(1, 0, 1, CLI, 0.35))
o.append(tag(96, e6.top + e6.h + 44, "맨 첫 줄: 큰따옴표 문장 하나", CLI, 1, 26, lead=False))
o.append(tag(96, e6.top + e6.h + 100, "나머지 줄은 React 9강과 같아요", GRAY, 2, 26, lead=False))
bu = Browser(1184, 196, 640, "useclient0", h_css=610)
o.append(bu.html(extra=bu.img(state="useclient2", attrs=fade(4))))
bp = el("useclient2", "button", "+")
o.append(cursor(3, *bu.pt(bp[0] + bp[2] / 2, bp[1] + bp[3] / 2)))
o.append(cursor_off(5))
o.append(box(5, *bu.rect(el("useclient2", "span", "2잔"), 6), CLI, 5, 10))
o.append(why("\"use client\"는 이 파일부터 브라우저에도 보내라는 표시예요. 없으면 Next.js는 서버에서만 실행해요.", 6))
W("c1", o, "MenuCard.tsx 맨 첫 줄에 use client를 큰따옴표로 감싸 적고 세미콜론을 붙여요. 함수도 변수도 아닌 문장 하나예요. 이런 줄을 지시어라고 해요. 나머지 코드는 React 9강과 똑같아요. 저장하면 빨간 창이 사라지고, 더하기를 누르면 잔 수가 올라가요. 오른쪽은 아메리카노의 더하기를 두 번 누른 실제 화면이에요. use client는 이 파일은 브라우저에도 보내서 실행하라는 표시예요. 이 표시가 붙은 컴포넌트가 클라이언트 컴포넌트예요." + PRET + SHOT)

# c2: the boundary: the file and what it imports go to the browser
o = [sec("c2")] + head(P3, "\"use client\" 파일과 그 파일이 import한 것까지 브라우저로 가요")
GX = 96
o.append(nbox(GX, 230, 420, 130, "app/menu/page.tsx", SRV, "서버에만 있어요", 1, fs=26))
o.append(arrow(GX + 210, 370, GX + 210, 450, GRAY, 1, 5, 16))
o.append(label(GX + 330, 410, "import", GRAY, 1, 22))
o.append(f'<div{rise(2)} style="position:absolute;left:{GX - 30}px;top:440px;width:1110px;height:440px;box-sizing:border-box;border:4px dashed {CLI};border-radius:22px;background:#FFF8EE"></div>')
o.append(p(f"position:absolute;left:{GX}px;top:456px;font-family:{MONO};font-size:24px;font-weight:700;color:{CLI}", "\"use client\" 경계: 여기부터 브라우저에도 보내요", fade(2)))
o.append(nbox(GX, 510, 420, 130, "MenuCard.tsx", CLI, "\"use client\"", 2, fs=26))
o.append(arrow(GX + 430, 575, GX + 540, 575, GRAY, 3, 5, 16))
o.append(nbox(GX + 550, 510, 460, 130, "react (useState)", CLI, "같이 가요", 3, fs=24))
o.append(nbox(GX + 550, 700, 460, 130, "next/link (Link)", CLI, "같이 가요", 3, fs=24))
o.append(arrow(GX + 430, 600, GX + 540, 750, GRAY, 3, 5, 16))
mods = [m for m in re.findall(r'\[project\]/([^\\"]+) \[app-client\]', SH["useclient0"]["source"]) if not m.startswith("node_modules")]
o.append(card(1230, 230, 594, None, p(f"font-size:24px;font-weight:900;color:{GRAY}", "브라우저가 받은 내 파일 (소스 보기에서)")
              + "".join(p(f"margin-top:12px;font-family:{MONO};font-size:24px;color:{CLI if 'MenuCard' in m else INK}", e(m)) for m in mods), rise(4)))
o.append(note(1230, 230 + 60 + 44 * len(mods) + 40, 594, "app/menu/page.tsx는 목록에 없어요. 서버 컴포넌트라서 결과만 왔어요.", INK, 26, fade(4)))
o.append(why("경계에 한 번만 적으면, 그 파일이 부르는 컴포넌트는 따로 안 적어도 브라우저로 같이 가요.", 5))
W("c2", o, "use client가 붙은 파일은 경계가 돼요. 그 파일과 그 파일이 import한 모듈은 모두 브라우저로 가는 묶음에 들어가요. MenuCard가 불러온 react의 useState와 next/link의 Link도 같이 가요. 경계 위쪽인 page.tsx는 서버에만 남아요. 소스 보기에서 브라우저가 받은 내 파일을 찾아보면 components/MenuCard.tsx와 4강의 error.tsx만 있어요. error.tsx도 use client 파일이라서 그래요. page.tsx는 서버 컴포넌트라 코드는 오지 않고 결과만 왔어요. 그래서 경계 아래 파일마다 use client를 다시 적을 필요는 없어요." + PRET)

# c3: a client component is drawn on the server too, then wakes up
o = [sec("c3")] + head(P3, "클라이언트 컴포넌트도 처음 HTML은 서버가 그려요")
src = SH["useclient0"]["source"]
k0 = src.index('<div class="mt-4"><button')
frag = src[k0:k0 + 330]
parts_ = re.findall(r"<[^>]+>|[^<]+", frag)
lines_, cur = [], ""
for t_ in parts_:
    if cur and len(cur) + len(t_) > 52:
        lines_.append(cur)
        cur = ""
    cur += t_
lines_.append(cur)
lines_ = ["…"] + lines_[:6] + ["…"]
sv = Src(96, 196, 960, lines_, fs=21)
o.append(sv.html(marks={k: [("0<!-- -->잔", CLI), ("−", CLI)] for k in range(len(lines_))}))
o.append(sat_label(96, 196 + sv.h + 14, "\"use client\"를 붙인 뒤의 소스 보기, 실제 HTML 일부", GRAY))
o.append(tline(96, 196 + sv.h + 60, "버튼과 0잔이 HTML에 이미 있어요. onClick은 없어요", CLI, 1, 28))
# timeline
TX0, TX1, TY = 1110, 1824, 300
steps = [("① HTML 도착", "버튼이 보여요. 아직 안 눌려요", SRV), ("② JS 도착", "MenuCard.tsx 코드가 와요", CLI), ("③ 깨우기", "React가 onClick을 붙여요. 이제 눌려요", CLI)]
o.append(f'<div{fade(2)} style="position:absolute;left:{TX0 + 18}px;top:{TY}px;width:6px;height:520px;background:{LINE}"></div>')
for k, (h_, s_, c) in enumerate(steps):
    y = TY + k * 200
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{TX0}px;top:{y}px;width:42px;height:42px;border-radius:50%;background:{c}"></div>')
    o.append(p(f"position:absolute;left:{TX0 + 70}px;top:{y - 4}px;font-size:32px;font-weight:900;color:{c}", e(h_), rise(2 + k)))
    o.append(p(f"position:absolute;left:{TX0 + 70}px;top:{y + 48}px;width:640px;font-size:26px;line-height:1.45;color:{INK}", e(s_), rise(2 + k)))
o.append(p(f"position:absolute;left:{TX0}px;top:220px;font-size:26px;font-weight:700;color:{GRAY}", "페이지를 열면 생기는 순서", fade(2)))
o.append(tline(TX0, TY + 600, "③을 하이드레이션(hydration)이라고 불러요", GRAY, 4, 24))
W("c3", o, "use client를 붙인 MenuCard의 소스 보기예요. 버튼과 0잔이 HTML에 이미 들어 있어요. 클라이언트 컴포넌트도 첫 화면은 서버에서 한 번 그려서 보내기 때문이에요. 다만 HTML에는 onClick이 없어요. 페이지를 열면 이 순서로 일이 생겨요. 먼저 HTML이 와서 버튼이 보이지만 아직 눌리지 않아요. 이어서 MenuCard.tsx의 자바스크립트가 오고, React가 버튼에 onClick을 붙여 깨워요. 이 깨우는 단계를 하이드레이션이라고 불러요. 이름만 알아 두면 돼요. 그러니 클라이언트 컴포넌트는 서버와 브라우저 양쪽에서 실행돼요.")

# c4: client component's console.log shows in both places
o = [sec("c4")] + head(P3, "그래서 클라이언트 컴포넌트의 console.log는 양쪽에 찍혀요")
e7 = ed("clog", a=12, b=15, left=96, top=196, w=1000, fs=24)
o.append(e7.html())
o.append(e7.lsp(1, 2))
tl = term_lines("clog", n=4)
t7 = Term(96, e7.top + e7.h + 70, 1000, [(l, "log") for l in tl], fs=22, attrs=rise(1))
o.append(t7.html())
o.append(p(f"position:absolute;left:96px;top:{e7.top + e7.h + 26}px;font-size:26px;font-weight:700;color:{SRV}", "서버: 처음 HTML을 그릴 때", fade(1)))
cl = [c["text"] for c in SH["clog"]["console"] if c["type"] == "log" and "MenuCard" in c["text"]]
seen, rows = [], []
for t_ in cl:
    rows.append(("log", "", t_, "MenuCard.tsx"))
rows = [rows[0], rows[1], rows[2], rows[-2], rows[-1]]
o.append(p(f"position:absolute;left:1160px;top:196px;font-size:26px;font-weight:700;color:{CLI}", "브라우저: 깨울 때와 누를 때마다", fade(2)))
o.append(con2(1160, 244, 664, rows, 20, rise(2)))
o.append(box(3, 1160, 244 + 48 + 3 * 52 - 4, 664, 2 * 52 + 8, CLI, 5, 10))
o.append(tline(1160, 244 + 48 + 5 * 52 + 30, "+를 누른 뒤의 '아메리카노 1'은 브라우저에만 있어요", CLI, 3, 26, w=664))
o.append(tline(1160, 244 + 48 + 5 * 52 + 120, "같은 줄이 두 번씩인 건 React 7강의 StrictMode예요", GRAY, 4, 22, w=664))
o.append(lspot_off(5))
W("c4", o, "클라이언트 컴포넌트에 console.log를 넣어 확인해요. 페이지를 열면 터미널에 아메리카노 0부터 녹차 0까지 찍혀요. 서버가 첫 HTML을 그리며 한 번 실행했어요. 브라우저 Console에도 같은 줄이 나와요. 이번에는 Server 표시가 없어요. 브라우저가 깨우면서 직접 실행한 줄이에요. 더하기를 누르면 아메리카노 1이 찍히는데, 이 줄은 브라우저 Console에만 있고 터미널에는 없어요. 누른 뒤의 다시 그리기는 브라우저 혼자 해요. 같은 줄이 두 번씩 보이는 건 React 7강에서 본 StrictMode 때문이에요." + PRET + TERM + CONS)
