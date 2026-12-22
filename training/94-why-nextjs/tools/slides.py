# Slides of deck 94, cover to part 3. Run through gen.py, which defines the helpers.
VHTML = RES["dev"]["viteHtml"].rstrip("\n").split("\n")
NHTML = RES["dev"]["nextHtml"]

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#8FB3FF;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 1강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:96px;font-weight:900;line-height:1.14;color:#F6F5F1">Next.js 소개</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">같은 React 코드를<br>서버에서 HTML로 만들어 보내요</p>']
cov.append(p(f"position:absolute;left:1150px;top:250px;font-size:24px;font-weight:700;color:#E8A54B", "Vite 앱이 보내는 HTML", fade(2)))
cov.append(p(f"position:absolute;left:1150px;top:296px;width:640px;box-sizing:border-box;padding:22px 28px;border-radius:14px;background:#252C3A;border:3px solid #E8A54B;font-family:{MONO};font-size:26px;line-height:1.6;color:#D7DCE6;white-space:pre",
             e('<body>\n  <div id="root"></div>\n</body>'), fade(2)))
cov.append(p(f"position:absolute;left:1150px;top:560px;font-size:24px;font-weight:700;color:#8FB3FF", "Next.js 앱이 보내는 HTML", fade(3)))
cov.append(p(f"position:absolute;left:1150px;top:606px;width:640px;box-sizing:border-box;padding:22px 28px;border-radius:14px;background:#252C3A;border:3px solid #8FB3FF;font-family:{MONO};font-size:26px;line-height:1.6;color:#D7DCE6;white-space:pre",
             e('<main>\n  <h2>아메리카노</h2>\n  <p>4500원</p>\n</main>'), fade(3)))
W("cover", cov, "오늘부터 Next.js를 배워요. 첫 시간은 설치보다 먼저, Next.js가 왜 필요한지를 봐요. React 1강부터 14강까지 Vite로 만든 카페 앱은 브라우저가 화면을 다 그렸어요. 그래서 서버가 보내는 HTML은 오른쪽 위처럼 빈 상자 하나예요. Next.js는 같은 React 코드를 서버에서 먼저 실행해서, 오른쪽 아래처럼 메뉴가 들어 있는 HTML을 보내요. 이 차이가 무엇을 바꾸는지 실제로 재 보면서 봐요. 설치와 폴더 구조는 2강에서 해요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: what the Vite app cannot do
# =====================================================================================================================
P1 = "1. Vite 앱에서 막히는 곳"

# why_blank: Ctrl+U on my-cafe
o = [sec("why_blank")] + head(P1, "my-cafe를 소스 보기로 열면, 메뉴가 한 줄도 없어요", BL)
bv = Browser(96, 250, 600, "vite_dev", url="localhost:5173", h_css=470)
o.append(bv.html())
o.append(sat_label(96, 200, "화면", VC, "", 26))
src_lines = VHTML
sv, svh, svy = srcview(760, 250, 1064, src_lines, fs=19, url="view-source:localhost:5173", tid="vsrc")
o.append(sat_label(760, 200, "Ctrl+U로 본 HTML", VC, fade(1), 26))
o.append(f'<div{fade(1)}>' + sv + '</div>')
ri = next(k for k, l in enumerate(src_lines) if 'id="root"' in l)
o.append(box(2, 760 + 82, svy(ri) - 2, 410, 19 * 1.55 + 4, RED, 5, 8))
o.append(tag(1280, svy(ri - 1) + 15, "메뉴가 들어갈 자리, 비어 있어요", RED, 2, 26, lead=False))
o.append(p(f"position:absolute;left:1232px;top:{svy(ri - 1) + 2:.0f}px;font-size:26px;font-weight:700;color:{RED}", "↙", fade(2)))
si = next(k for k, l in enumerate(src_lines) if "main.tsx" in l)
o.append(underline(3, 760 + 82 + 19 * 0.6 * 4, 760 + 82 + 19 * 0.6 * len(src_lines[si].strip()) + 19 * 0.6 * 4, svy(si) + 30, VC, 5))
o.append(tag(760 + 82 + 19 * 0.6 * (len(src_lines[si].strip()) + 4) + 24, svy(si) + 15, "이 JS가 메뉴를 그려요", VC, 3, 26))
o.append(caption(svy(len(src_lines) - 1) + 80, "보이는 메뉴는 HTML에 없고, JS가 브라우저에서 만든 거예요", 4, x=760, w=1064, size=30))
W("why_blank", o, "Vite로 만든 앱이 서버에서 받는 HTML에는 메뉴가 없어요. React 14강까지 만든 my-cafe를 npm run dev로 켜고 화면을 보면 메뉴 네 개가 잘 보여요. 그런데 React 3강에서 배운 소스 보기, Ctrl+U로 열면 body 안에 빈 div id root 하나뿐이에요. 메뉴 글자는 한 줄도 없어요. 아래 줄의 main.tsx가 브라우저에 도착해서 실행되고, 서버에서 menus.json을 받은 다음에야 React가 이 빈 상자 안에 메뉴를 그려요. 맨 위 두 개의 script는 개발 서버가 넣은 줄이에요." + SHOT + " HTML은 Vite 개발 서버가 실제로 보낸 그대로예요.")

# why_nojs: readers that only read HTML
o = [sec("why_nojs")] + head(P1, "HTML만 읽는 쪽에는 빈 페이지예요", BL)
o.append(sat_label(96, 200, "JavaScript를 끄고 연 my-cafe", VC, "", 26))
bn = Browser(96, 250, 640, "vite_nojs", url="localhost:5173", h_css=540)
o.append(bn.html())
o.append(p(f"position:absolute;left:{96 + 320}px;top:{250 + 56 + 270}px;transform:translate(-50%,-50%);font-size:30px;font-weight:700;color:#B8BCC6;white-space:nowrap", "아무것도 안 보여요", fade(1)))
READERS = [("Link", "링크 미리보기", "메신저와 SNS는 링크를 받으면 HTML의 제목과 설명만 읽어요"),
           ("Search", "검색 로봇", "JS를 실행해 보는 곳도 있지만, 늦거나 못 하는 곳도 있어요"),
           ("Clock", "느린 휴대폰", "JS가 다 올 때까지 손님은 빈 화면을 봐요")]
rows = []
for k, (ic, t1, t2) in enumerate(READERS):
    rows.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start;gap:28px;padding:30px 0;border-top:2px solid {LINE}">'
                f'<x-icon name="{ic}" style="width:52px;height:52px;flex:none;color:{VC}"></x-icon>'
                f'<div style="display:flex;flex-direction:column;gap:8px">' + p(f"font-size:34px;font-weight:700;color:{INK}", e(t1))
                + p(f"font-size:27px;line-height:1.45;color:{SUB};word-break:keep-all", e(t2)) + '</div></div>')
o.append(f'<div{STAGGER(2, 120)} style="position:absolute;left:820px;top:250px;width:1004px;display:flex;flex-direction:column">' + "".join(rows) + '</div>')
o.append(caption(740, "이들이 받는 건 빈 div 하나예요", 3, x=820, w=1004))
W("why_nojs", o, "HTML만 읽는 쪽에게 Vite 앱은 빈 페이지예요. 브라우저 설정에서 JavaScript를 끄고 my-cafe를 열면 하얀 화면만 나와요. 화면을 그리는 일을 모두 JS가 하기 때문이에요. 일부러 JS를 끄는 손님은 드물지만, HTML만 읽고 지나가는 쪽은 꽤 많아요. 메신저나 SNS에 링크를 붙이면 나오는 미리보기는 대개 HTML의 제목과 설명만 읽어요. 검색 엔진 중에는 JS를 실행해서 읽는 곳도 있지만, 시간이 더 걸리거나 아예 못 하는 곳도 있어요. 그리고 인터넷이 느린 휴대폰에서는 JS가 다 올 때까지 손님이 빈 화면을 봐요. 이건 다음 장에서 재 봐요." + SHOT)

# why_slow: waterfall on a slow phone (Vite build)
VR = sorted(range(3), key=lambda k: RES["prod"]["runs"][k]["vite"]["perf"]["seen"])[1]
vp = RES["prod"]["runs"][VR]["vite"]["perf"]
js_r = next(r for r in vp["res"] if r["name"].endswith(".js"))
api_r = next(r for r in vp["res"] if "menus.json" in r["name"])
o = [sec("why_slow")] + head(P1, "느린 휴대폰에서는 받을 것을 차례로 다 받아야 메뉴가 나와요", BL)
X0, X1, TMAX = 330, 1780, 2600
tx = lambda ms: X0 + (X1 - X0) * ms / TMAX
# thumbnails at their moments
THUMBS = [(800, "흰 화면"), (int(V_FCP) + 10, "불러오는 중"), (int(V_SEEN) + 30, "메뉴")]
for k, (ms, lab) in enumerate(THUMBS):
    fn = film_frame(VR, "vite", ms)
    w_ = 280
    x_ = tx(ms) - w_ / 2
    if k:
        x_ = max(x_, prev_x + w_ + 40)
    x_ = max(96, min(1824 - w_, x_))
    prev_x = x_
    im = Image.open(os.path.join(SHOTS, fn))
    h_ = int(w_ * 520 / 560)
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x_:.0f}px;top:196px;width:{w_}px;height:{h_}px;border-radius:12px;overflow:hidden;border:3px solid {VC if k else LINE};background:#FFFFFF"><img src="{img_uri(os.path.join(SHOTS, fn), (0, 0, 560, 520))}" style="display:block;width:100%;height:100%;object-fit:cover;object-position:top"></div>')
    o.append(p(f"position:absolute;left:{x_:.0f}px;top:{196 + h_ + 10}px;width:{w_}px;text-align:center;font-size:24px;font-weight:700;color:{VC if k else GRAY}", f"{ms / 1000:.1f}초 · {lab}", fade(k + 1)))
# waterfall rows
RW = [("HTML", 0, vp["ttfb"], SLATE, "빈 div"), ("JS", js_r["start"], js_r["end"], VC, f"{js_r['size'] // 1024}KB (압축)"), ("menus.json", api_r["start"], api_r["end"], SV, "JS가 실행된 뒤에야 요청")]
RY = 640
for k, (nm, a, b, c, note_) in enumerate(RW):
    y = RY + k * 74
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:220px;font-family:{MONO};font-size:26px;font-weight:700;color:{c};line-height:44px", e(nm)))
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:{tx(a):.0f}px;top:{y + 6}px;width:{max(8, tx(b) - tx(a)):.0f}px;height:32px;border-radius:8px;background:{c}"></div>')
    nx_ = tx(b) + 16 if k < 2 else max(tx(b), tx(V_SEEN)) + 18
    o.append(p(f"position:absolute;left:{nx_:.0f}px;top:{y}px;font-size:23px;line-height:44px;color:{SUB};white-space:nowrap", e(note_), fade(k + 1)))
# axis
AY = RY + 3 * 74 + 10
o.append(f'<div style="position:absolute;left:{X0}px;top:{AY}px;width:{X1 - X0}px;height:2px;background:{GRAY}"></div>')
for s_ in range(0, 3):
    o.append(p(f"position:absolute;left:{tx(s_ * 1000) - 30:.0f}px;top:{AY + 10}px;width:60px;text-align:center;font-family:{MONO};font-size:22px;color:{GRAY}", f"{s_}초"))
o.append(f'<div{fade(3)} style="position:absolute;left:{tx(V_SEEN) - 2:.0f}px;top:{RY - 14}px;width:4px;height:{AY - RY + 14}px;background:{RED}"></div>')
o.append(p(f"position:absolute;left:{tx(V_SEEN) + 14:.0f}px;top:{AY + 6}px;font-size:26px;font-weight:900;color:{RED};white-space:nowrap", f"메뉴까지 {sec_(V_SEEN)}", fade(3)))
o.append(caption(950, "HTML을 받고, JS를 받고, 실행하고, menus.json을 받고 나서야 그려요", 4, size=28))
W("why_slow", o, f"Vite 앱은 받을 것을 차례로 다 받은 뒤에야 메뉴를 보여 줘요. my-cafe를 빌드해서 느린 휴대폰처럼 꾸민 크롬으로 열고, 화면이 바뀌는 순간을 찍었어요. 맨 먼저 오는 HTML에는 빈 div뿐이라 처음에는 흰 화면이에요. 그다음 JS를 받는데, React와 우리 코드가 한 파일에 들어 있어서 가장 오래 걸려요. JS가 실행돼야 React 14강에서 만든 불러오는 중 글자가 나오고, 그제야 menus.json을 요청해요. 메뉴는 {sec_(V_SEEN)}에 나왔어요. 요청이 앞의 일이 끝나야 시작되는 이 모양을 폭포처럼 이어진다고 해서 워터폴이라고 불러요." + PERFN + " 막대는 가운데 값이 나온 회차의 크롬 기록이에요.")

# why_parts: pieces glued by hand
o = [sec("why_parts")] + head(P1, "주소, 서버, 첫 HTML은 하나씩 골라서 직접 붙여야 해요", BL)
o.append(nbox(96, 300, 520, 420, "my-cafe", VC, "Vite + React", None, fs=40))
PARTS_ = [("주소를 여러 개로", "/menu, /about을 나누려면 라우터 라이브러리를 골라 설치해요", "아직 안 함"),
          ("서버", "React 13강에서 파이썬 서버를 따로 켜고 Vite proxy로 이었어요", "React 13강"),
          ("첫 HTML 채우기", "서버에서 React를 실행해 HTML을 만드는 코드를 직접 짜요", "아직 안 함"),
          ("로딩과 오류 화면", "loading, error state를 화면마다 직접 만들어요", "React 14강")]
for k, (t1, t2, ch) in enumerate(PARTS_):
    y = 210 + k * 190
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:760px;top:{y}px;width:1064px;height:160px;box-sizing:border-box;border-radius:16px;border:3px dashed {VC};background:#FFFFFF;display:flex;flex-direction:row;align-items:center;gap:30px;padding:0 34px">'
             + p(f"width:300px;flex:none;font-size:32px;font-weight:700;color:{INK}", e(t1))
             + p(f"flex:1;font-size:26px;line-height:1.45;color:{SUB};word-break:keep-all", e(t2))
             + p(f"flex:none;padding:6px 14px;border-radius:10px;background:{hexa(VC, 0.12)};font-size:22px;font-weight:700;color:{VC};white-space:nowrap", e(ch)) + '</div>')
    o.append(arrow(752, y + 80, 624, 510 + (k - 1.5) * 40, VC, k + 1, 4, 16, dash=True))
o.append(caption(960, "조각마다 고를 것이 많고, 서로 맞춰 붙이는 일도 내 몫이에요", 5, size=28))
W("why_parts", o, "Vite와 React만으로는 실제 서비스에 필요한 조각을 하나씩 골라 붙여야 해요. 지금 my-cafe는 주소가 하나예요. 메뉴 페이지와 가게 정보 페이지를 /menu, /about처럼 나누려면 라우터 라이브러리를 골라 설치하고 설정해야 해요. 서버는 React 13강에서 파이썬 서버를 따로 켜고 Vite proxy로 이었어요. 앞 장의 빈 HTML을 채우려면 서버에서 React를 실행하는 코드를 직접 짜야 하고요. React 14강의 로딩과 오류 화면도 화면마다 손으로 만들었어요. 조각마다 고를 것이 많고, 서로 맞춰 붙이는 일도 우리가 해야 해요. Next.js는 이 조각들을 한 상자에 넣고 붙이는 방법까지 정해 둔 도구예요.")

# =====================================================================================================================
# Part 2: big picture
# =====================================================================================================================
P2 = "2. 큰 그림"

o = [sec("big")] + head(P2, "HTML을 브라우저에서 만드느냐, 서버에서 만드느냐가 달라요", BL)
LANES = [(VC, "브라우저에서 그리기", "CSR · Vite 앱", '빈 HTML + JS', ["JS 받기", "데이터 받기", "그리기"], "다 끝나야 보여요"),
         (NC, "서버에서 그리기", "SSR · Next.js 앱", '내용이 찬 HTML', ["바로 보여요", "JS 받기", "버튼이 살아나요"], "먼저 보이고, 동작은 뒤에")]
for k, (c, t1, t2, payload, steps, end_) in enumerate(LANES):
    y = 220 + k * 370
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:34px;font-weight:900;color:{c}", e(t1), fade(1 + 2 * k)))
    o.append(p(f"position:absolute;left:96px;top:{y + 50}px;font-size:24px;color:{SUB}", e(t2), fade(1 + 2 * k)))
    srv_sub = "HTML 파일을 그대로" if k == 0 else "React를 실행해 HTML 완성"
    o.append(nbox(96, y + 100, 420, 180, "서버", SV, srv_sub, 1 + 2 * k, fs=34))
    o.append(f'<div{rise(1 + 2 * k)} style="position:absolute;left:1000px;top:{y + 40}px;width:824px;height:300px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {c}"></div>')
    o.append(p(f"position:absolute;left:1030px;top:{y + 58}px;font-family:{MONO};font-size:26px;font-weight:700;color:{c}", "브라우저", fade(1 + 2 * k)))
    o.append(arrow(524, y + 190, 990, y + 190, c, 1 + 2 * k, 5, 20))
    o.append(svgpath(f"lane{k}", f"M560,{y + 150} L900,{y + 150}"))
    o.append(pill(900, y + 150, e(payload), c, PATH(2 + 2 * k, f"lane{k}", 1300), 23))
    for j, st in enumerate(steps):
        bx = 1030 + j * 266
        col = c if (k == 1 and j == 0) or (k == 0 and j == 2) else GRAY
        o.append(f'<div{rise(2 + 2 * k)}{DELAY(300 + j * 260)} style="position:absolute;left:{bx}px;top:{y + 120}px;width:240px;height:110px;box-sizing:border-box;border-radius:14px;background:{hexa(col, 0.10)};border:3px solid {col};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
                 + p(f"font-size:22px;font-weight:900;color:{col}", f"{j + 1}") + p(f"font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(st)) + '</div>')
    o.append(p(f"position:absolute;left:1030px;top:{y + 254}px;width:770px;font-size:24px;font-weight:700;color:{c}", e(end_), fade(2 + 2 * k)))
o.append(p(f"position:absolute;left:1030px;top:{220 + 370 + 254}px;width:770px;text-align:right;font-size:24px;font-weight:700;color:{NC}", "3번 일을 하이드레이션이라고 불러요", fade(5)))
o.append(why("HTML에 내용이 먼저 들어 있으면, JS가 오기 전에도 손님과 로봇이 메뉴를 읽어요.", 6))
W("big", o, "두 방식은 HTML을 어디에서 만드느냐가 달라요. 위는 지금까지의 Vite 앱이에요. 서버는 빈 HTML과 JS 파일을 그대로 보내고, 브라우저가 JS를 받아 실행하고 데이터를 받아서 화면을 그려요. 브라우저에서 그린다고 해서 CSR이라고 불러요. 아래가 Next.js예요. 서버가 React 컴포넌트를 먼저 실행해서 메뉴가 들어 있는 HTML을 만들어 보내요. 서버에서 그린다고 해서 SSR이라고 불러요. 브라우저는 받자마자 메뉴를 보여 주고, 그 뒤에 JS가 도착하면 버튼에 동작을 붙여요. 이렇게 이미 그려진 HTML에 동작을 붙이는 일을 하이드레이션이라고 불러요. 오늘은 이름만 알아 두면 돼요.")

# what_next: React inside the Next.js frame
o = [sec("what_next")] + head(P2, "Next.js는 React 위에 서비스에 필요한 틀을 얹은 거예요", BL)
o.append(f'<div{fade(1)} style="position:absolute;left:96px;top:200px;width:1728px;height:720px;box-sizing:border-box;border-radius:28px;border:4px solid {NC};background:{hexa(NC, 0.04)}"></div>')
o.append(p(f"position:absolute;left:136px;top:226px;font-size:36px;font-weight:900;color:{NC}", "Next.js", fade(1)))
o.append(nbox(760, 480, 400, 220, "React", RC, "컴포넌트, props, state", None, fs=44))
o.append(p(f"position:absolute;left:760px;top:720px;width:400px;text-align:center;font-size:24px;color:{SUB}", "React 1~14강에서 배운 그대로", ""))
CHIPS = [("설치와 구조", "create-next-app, 폴더", "2강", 150, 360), ("폴더가 곧 주소", "app/menu/page.tsx는 /menu", "3강", 1250, 360),
         ("특수 파일", "page, layout, loading, error", "4강", 150, 590), ("서버 컴포넌트", "서버에서 도는 컴포넌트", "5강", 1250, 590),
         ("서버에서 데이터", "fetch를 서버에서, app/api", "6강", 150, 820), ("빌드와 실행", "next build, next start", "오늘", 1250, 820)]
for k, (t1, t2, ch, x, y) in enumerate(CHIPS):
    o.append(f'<div{rise(2)}{DELAY(k * 90)} style="position:absolute;left:{x}px;top:{y - 70}px;width:520px;height:120px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {NC};display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 24px">'
             + p(f"width:76px;flex:none;padding:6px 0;border-radius:10px;background:{NC};text-align:center;font-size:24px;font-weight:900;color:#FFFFFF", e(ch))
             + f'<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(t1))
             + p(f"font-family:{MONO};font-size:21px;color:{SUB};white-space:nowrap", e(t2)) + '</div></div>')
o.append(caption(950, "React는 화면 부품을 만드는 도구이고, Next.js는 그 부품으로 서비스를 짓는 틀이에요", 3, size=28))
W("what_next", o, "Next.js는 React를 대신하지 않고, React를 품고 있어요. 가운데 React 자리에는 React 1강부터 14강까지 배운 컴포넌트, props, state가 그대로 들어가요. Next.js는 그 둘레에 서비스에 필요한 것들을 정해 두었어요. 폴더를 만들면 그대로 주소가 되고, page, layout, loading, error 같은 이름의 파일이 정해진 일을 해요. 서버에서 도는 컴포넌트가 있고, 서버에서 데이터를 받아 HTML에 넣어요. 빌드하고 서버로 켜는 명령도 들어 있어요. 칸마다 적은 번호가 그 내용을 배우는 챕터예요. Next.js는 Vercel이라는 회사가 만들고 관리해요.")

# lib_fw: who calls whom
o = [sec("lib_fw")] + head(P2, "라이브러리는 내가 부르고, 프레임워크는 내 코드를 불러요", BL)
em = ed_vite("src/main.tsx", 96, 240, 840, fs=21)
o.append(sat_label(96, 196, "my-cafe · Vite + React", VC, "", 26))
o.append(em.html())
ri = em.find("render")
o.append(em.tint(1, ri - 1, 4, VC, 0.24))
o.append(sat_label(984, 196, "next-cafe · Next.js", NC, fade(2), 26))
ep = ed_next("app/page.tsx", 984, 240, 840, fs=21, a=0, b=6, attrs=fade(2))
o.append(ep.html())
hi = ep.find("export default")
o.append(ep.tint(3, hi, 1, NC, 0.26))
DY = 700
o.append(nbox(96, DY, 330, 150, "내 코드", VC, "main.tsx", 1, fs=32))
o.append(nbox(606, DY, 330, 150, "React", RC, "createRoot, render", 1, fs=32))
o.append(arrow(434, DY + 75, 596, DY + 75, VC, 1, 5, 20))
o.append(p(f"position:absolute;left:96px;top:{DY + 176}px;width:840px;font-size:28px;font-weight:700;color:{VC}", "내가 React를 불러서 화면을 그려요", fade(1)))
o.append(nbox(984, DY, 330, 150, "Next.js", NC, "주소 /", 3, fs=32))
o.append(nbox(1494, DY, 330, 150, "내 코드", NC, "Home()", 3, fs=32))
o.append(arrow(1322, DY + 75, 1484, DY + 75, NC, 3, 5, 20))
o.append(p(f"position:absolute;left:984px;top:{DY + 176}px;width:840px;font-size:28px;font-weight:700;color:{NC}", "Next.js가 정해진 때에 내 함수를 불러요", fade(3)))
o.append(caption(950, "부르는 방향이 거꾸로예요. 그래서 프레임워크는 파일 이름과 자리를 정해 둬요", 4, size=28))
W("lib_fw", o, "라이브러리와 프레임워크는 누가 누구를 부르느냐로 나눠요. 왼쪽은 React 3강에서 읽은 my-cafe의 main.tsx예요. 우리가 createRoot를 부르고 render에 App을 넣어서, 우리가 React를 불러 화면을 그렸어요. React처럼 내가 필요할 때 가져다 부르는 도구를 라이브러리라고 해요. 오른쪽은 Next.js 프로젝트의 app/page.tsx예요. Home 함수를 만들어 내보내기만 하고 부르는 줄은 없어요. 주소 /의 화면이 필요할 때 Next.js가 이 함수를 찾아서 불러요. 개발 서버는 페이지를 열 때마다 부르고, 완성본은 npm run build 때 미리 불러 HTML로 저장해 둬요. 이렇게 틀이 내 코드를 부르는 도구를 프레임워크라고 해요. 내 코드를 찾아서 부르려면 어디에 무엇이 있는지 정해져 있어야 하니까, 프레임워크는 파일 이름과 자리를 정해 둬요." + RUN)

# lib_fw2: the files each project starts from
o = [sec("lib_fw2")] + head(P2, "Next.js 프로젝트에는 index.html도 main.tsx도 없어요", BL)
VITEMS = [(0, "my-cafe", "open"), (1, "public", "dir"), (1, "src", "open"), (2, "components", "dir"), (2, "App.tsx", "tsx"), (2, "index.css", "file"),
          (2, "main.tsx", "tsx", VC), (1, "index.html", "file", VC), (1, "package.json", "file"), (1, "vite.config.ts", "file")]
NITEMS = [(0, "next-cafe", "open"), (1, "app", "open"), (2, "about", "dir"), (2, "favicon.ico", "file"), (2, "globals.css", "file"), (2, "layout.tsx", "tsx", NC),
          (2, "page.tsx", "tsx", NC), (1, "components", "dir"), (1, "data", "dir"), (1, "public", "dir"), (1, "next.config.ts", "file"), (1, "package.json", "file")]
hv, ysv, hhv = explorer(96, 210, 520, [(d, n, k, (c[0] if c else None), "") for d, n, k, *c in VITEMS], fs=26, title="MY-CAFE")
hn, ysn, hhn = explorer(1000, 210, 520, [(d, n, k, (c[0] if c else None), fade(2)) for d, n, k, *c in NITEMS], fs=26, title="NEXT-CAFE", attrs=fade(2))
o += [hv, hn]
o.append(tag(96 + 520 + 24, ysv[6], "내가 React를 부르는 곳", VC, 1, 25, w=340))
o.append(tag(96 + 520 + 24, ysv[7], "빈 div가 있는 곳", VC, 1, 25, w=340))
o.append(tag(1000 + 520 + 24, ysn[5], "모든 페이지의 틀", NC, 3, 25, w=280))
o.append(tag(1000 + 520 + 24, ysn[6], "주소 /의 화면", NC, 3, 25, w=280))
o.append(caption(max(210 + hhv, 210 + hhn) + 40, "이름이 정해져 있어서, 처음 보는 Next.js 프로젝트도 page.tsx부터 열면 돼요", 4, size=28))
o.append(why("파일 이름과 자리를 정해 두면, 프로젝트마다 시작 파일을 찾아 헤매지 않아요.", 5))
W("lib_fw2", o, "Next.js 프로젝트에는 Vite 앱의 시작점이던 두 파일이 없어요. 왼쪽 my-cafe에는 빈 div가 있는 index.html과, 그 div에 React를 붙이는 main.tsx가 있어요. 오른쪽 next-cafe에는 둘 다 없어요. 대신 app 폴더 안에 layout.tsx와 page.tsx가 있어요. layout.tsx는 모든 페이지를 감싸는 틀이고, html과 body 태그가 여기에 있어요. page.tsx는 주소 /에서 보이는 화면이에요. 이름이 정해져 있으니 처음 보는 Next.js 프로젝트를 열어도 app 폴더의 page.tsx부터 보면 돼요. 폴더 하나하나는 2강에서, layout과 page는 4강에서 자세히 봐요. 오른쪽 목록은 create-next-app으로 만든 프로젝트에 이 덱의 예제(about, components, data)를 더한 실제 폴더예요.")

# react_docs: timeline
o = [sec("react_docs")] + head(P2, "React 공식 문서도 새 앱은 프레임워크로 시작하라고 해요", BL)
TL = [("2013", "React 공개", "화면 부품을 만드는 라이브러리", RC),
      ("2016", "Next.js 첫 버전", "React를 서버에서 그리는 프레임워크", NC),
      ("2023", "react.dev 새 문서", "새 앱은 프레임워크로 시작하라고 권해요", RC),
      ("2023", "App Router", "app 폴더 방식, 이 수업의 방식", NC),
      ("2025", "Create React App 중단", "새 앱에는 쓰지 말라고 발표", GRAY),
      ("2026", f"Next.js {NEXTV}", "이 덱이 쓰는 버전 (12월)", NC)]
LY = 470
o.append(f'<div{WIPE(1)} style="position:absolute;left:150px;top:{LY}px;width:1620px;height:6px;border-radius:3px;background:{LINE}"></div>')
for k, (yr, t1, t2, c) in enumerate(TL):
    cx = 210 + k * 300
    up = k % 2 == 0
    o.append(f'<div{fade(2)}{DELAY(k * 120)} style="position:absolute;left:{cx - 16}px;top:{LY - 13}px;width:32px;height:32px;border-radius:50%;background:{c};border:5px solid #FFFFFF;box-sizing:border-box"></div>')
    o.append(f'<div{rise(2)}{DELAY(k * 120)} style="position:absolute;left:{cx - 140}px;top:{LY - 230 if up else LY + 48}px;width:280px;display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{c}", yr) + p(f"font-size:28px;font-weight:700;color:{INK};word-break:keep-all", e(t1))
             + p(f"font-size:22px;line-height:1.4;color:{SUB};word-break:keep-all", e(t2)) + '</div>')
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:760px;width:1728px;box-sizing:border-box;padding:30px 40px;border-radius:16px;background:#FFFFFF;border-left:8px solid {RC}">'
         + p(f"font-size:32px;font-weight:700;line-height:1.45;color:{INK}", "“앱에 라우팅이 필요하다면, 프레임워크를 쓰는 편이 나을 거예요.”")
         + p(f"margin-top:10px;font-size:22px;color:{GRAY}", "react.dev 블로그, Create React App 중단 발표 (2025년 2월 14일)에서 옮김") + '</div>')
W("react_docs", o, "React를 만든 팀도 새 앱은 프레임워크로 시작하라고 권해요. React는 2013년에 화면 부품을 만드는 라이브러리로 공개됐어요. Next.js는 2016년에 React를 서버에서 그리는 프레임워크로 나왔어요. 2023년에 새로 연 공식 문서 react.dev는 새 앱을 만들 때 프레임워크로 시작하라고 권하고, 첫 번째로 Next.js의 App Router를 소개해요. 같은 해에 Next.js는 app 폴더를 쓰는 App Router를 정식으로 내놨고, 이 수업도 이 방식이에요. 2025년 2월에는 예전에 많이 쓰던 Create React App을 새 앱에는 쓰지 말라고 발표했어요. 아래 문장은 그 발표 글에 있는 기준이에요. 주소가 여러 개 필요하면 프레임워크가 낫다는 뜻이에요. 다만 같은 글에서 Vite로 직접 만드는 길도 열어 두었어요. 오늘 쓰는 Next.js는 2026년 12월 7일에 나온 16.5.1이에요. 연도와 문장은 react.dev 문서와 블로그, Next.js 저장소의 릴리스에서 확인했어요.")

# =====================================================================================================================
# Part 3: the smallest Next.js page
# =====================================================================================================================
P3 = "3. 같은 메뉴판을 Next.js로"

o = [sec("min_code")] + head(P3, "Next.js의 메뉴판도 React 코드 그대로예요", BL)
mp = ed_next("app/page.tsx", 96, 200, 1040, fs=20)
o.append(mp.html())
TX = 96 + 1040 + 40
i_imp = 0
o.append(mp.tint(1, 0, 2, NC, 0.22))
o.append(tag(TX, mp.cy(0) + 4, "MenuCard와 메뉴 데이터 불러오기", NC, 1, 26, w=640))
o.append(p(f"position:absolute;left:{TX + 34}px;top:{mp.cy(1) - 2:.0f}px;font-size:22px;color:{GRAY};white-space:nowrap", "@/는 프로젝트 맨 위 폴더예요 (2강)", fade(1)))
i_ex = mp.find("export default")
o.append(mp.lsp(2, i_ex))
o.append(tag(TX, mp.cy(i_ex), "Next.js가 불러 주소 /의 화면을 만드는 함수", NC, 2, 26, w=640))
i_map = mp.find("menus.map")
o.append(mp.lsp(3, i_map, 8))
o.append(tag(TX, mp.cy(i_map + 3), "React 8강의 map, React 7강의 props 그대로", RC, 3, 26, w=640))
o.append(lspot_off(4))
o.append(p(f"position:absolute;left:{TX}px;top:{mp.top + mp.h - 110:.0f}px;width:640px;font-size:30px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", "파일 이름 page.tsx와 자리 app/만 정해진 대로 두면 돼요", fade(4)))
o.append(why("page.tsx라는 이름이 '이 폴더 주소의 화면'이라는 뜻이라, 주소를 따로 등록하지 않아요.", 5))
W("min_code", o, "Next.js로 만든 메뉴판 코드는 지금까지 쓴 React와 똑같아요. 이 파일은 next-cafe의 app/page.tsx예요. 맨 위 두 줄은 MenuCard와 메뉴 데이터를 불러와요. @/는 프로젝트 맨 위 폴더를 가리키는 줄임말이고 2강에서 봐요. export default로 내보낸 Home 함수가 주소 /의 화면이에요. Next.js가 이 함수를 불러서 화면을 만들어요. 안쪽의 menus.map과 MenuCard에 props를 넘기는 모양은 React 7강, 8강에서 배운 그대로예요. 다른 점은 파일 이름이 page.tsx이고 app 폴더 안에 있다는 것뿐이에요. 메뉴 데이터는 React 8강처럼 data/menu.ts에 적어 뒀어요. 서버에서 받아 오는 방법은 6강에서 해요." + RUN)

# min_src: view source compared
o = [sec("min_src")] + head(P3, "소스 보기를 하면 Next.js의 HTML에는 메뉴가 들어 있어요", BL)
body_i = next(k for k, l in enumerate(VHTML) if "<body>" in l)
vl = VHTML[body_i:body_i + 4]
s1, h1_, y1 = srcview(96, 230, 744, vl, fs=19, url="view-source:localhost:5173", start=body_i + 1)
o.append(sat_label(96, 186, "my-cafe (Vite)", VC, "", 26))
o.append(s1)
o.append(box(1, 96 + 82, y1(1) - 2, 19 * 0.6 * 23 + 12, 19 * 1.55 + 4, VC, 5, 8))
o.append(tag(96, 230 + h1_ + 40, "메뉴 0개", VC, 1, 32, lead=False))
i0 = NHTML.find('<main class="min-h-screen')
i1 = NHTML.find("</div>", NHTML.find("모카")) + 6
snip = NHTML[i0:i1]
parts_ = re.findall(r"<[^>]+>|[^<]+", snip)
nl, cur = [], ""
for t in parts_:
    if t.startswith("<div class=\"mx-auto") or t.startswith("<h1") or t.startswith("<h2") or t.startswith("<p"):
        if cur:
            nl.append(cur)
        cur = t
    else:
        cur += t
nl.append(cur)
nl = [l for l in nl]
s2, h2_, y2 = srcview(870, 230, 954, nl, fs=19, url="view-source:localhost:3000", wrap=True, attrs=fade(2), start=1)
o.append(sat_label(870, 186, "next-cafe (Next.js)", NC, fade(2), 26))
o.append(s2)
o.append(tag(870, 230 + h2_ + 40, "메뉴 4개가 HTML 안에", NC, 3, 32, lead=False))
o.append(caption(230 + max(h1_, h2_) + 130, "같은 메뉴판인데, 서버가 보낸 HTML부터 달라요", 4, size=28))
W("min_src", o, "같은 메뉴판을 소스 보기로 열면 두 앱의 HTML이 달라요. 왼쪽 my-cafe는 앞에서 본 그대로 body 안에 빈 div뿐이에요. 오른쪽 next-cafe를 Ctrl+U로 열면 main 태그 안에 h1 우리 카페 메뉴, 그리고 카드마다 h2 아메리카노, p 4500원이 들어 있어요. 서버가 page.tsx를 실행해서 HTML을 다 만들어 보냈다는 뜻이에요. 4500 뒤의 빈 주석은 React가 숫자와 글자 사이에 넣은 표시라서 신경 쓰지 않아도 돼요. 실제 Next.js의 HTML은 한 줄로 길게 이어져 있어서, 읽기 쉽게 태그마다 줄을 나눠 보여 줬어요. 글자는 그대로예요." + RUN)

# min_nojs: two windows side by side, JavaScript off
o = [sec("min_nojs")] + head(P3, "JavaScript를 꺼도 Next.js 메뉴판은 읽혀요", BL)
CWW, CHH = 640, 660
o.append(sat_label(96, 196, "my-cafe (Vite)", VC, "", 26))
o.append(win(96, 240, CWW, CHH, "localhost:5173 · JavaScript 끔", page_img("vite_nojs.png", CWW, CHH)))
o.append(p(f"position:absolute;left:{96 + CWW // 2}px;top:{240 + 56 + 300}px;transform:translate(-50%,-50%);font-size:30px;font-weight:700;color:#B8BCC6;white-space:nowrap", "하얀 화면"))
o.append(sat_label(860, 196, "next-cafe (Next.js)", NC, fade(1), 26))
o.append(win(860, 240, CWW, CHH, "localhost:3000 · JavaScript 끔", page_img("next_nojs.png", CWW, CHH), attrs=rise(1)))
o.append(p(f"position:absolute;left:1536px;top:420px;width:284px;font-size:30px;font-weight:700;line-height:1.45;color:{NC};word-break:keep-all", "메뉴 4개가 그대로 보여요", fade(2)))
o.append(p(f"position:absolute;left:1536px;top:520px;width:284px;font-size:25px;line-height:1.5;color:{SUB};word-break:keep-all", "HTML에 이미 들어 있어서 JS가 없어도 읽혀요", fade(2)))
o.append(caption(940, "그리는 일을 JS가 하느냐, 서버가 하느냐의 차이예요", 3, size=28))
W("min_nojs", o, "JavaScript를 꺼도 Next.js로 만든 메뉴판은 읽혀요. 두 앱을 크롬에서 JavaScript를 끄고 열어 나란히 놓았어요. 왼쪽 my-cafe는 하얀 화면이고, 오른쪽 next-cafe는 메뉴 네 개가 다 보여요. 앞 장에서 본 것처럼 HTML 안에 메뉴가 이미 들어 있기 때문이에요. 링크 미리보기나 검색 로봇처럼 HTML만 읽는 쪽에도 이 화면이 전해져요." + SHOT)
