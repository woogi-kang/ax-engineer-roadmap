# Slides of deck 102, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6, P7 = "1. 왜 필요한가", "2. 이미지", "3. 글꼴", "4. 환경 변수", "5. HTML과 CSS 3강, 7강, Next.js 6강과 비교", "6. 오류와 함정", "7. 실제 상황"
from urllib.parse import urlsplit
KB = lambda n: f"{n:,} B"


def bshot(x, y, w, shot, url="localhost:3000", h_css=600, attrs="", y0=0):
    b = Browser(x, y, w, shot, url=url, h_css=h_css, y0=y0)
    h_ = b.html()
    if attrs:
        h_ = h_.replace('<div style="position:absolute', "<div" + attrs + ' style="position:absolute', 1)
    return b, h_


def netrows(x, y, w, rows, fs=21, attrs="", title="Network"):
    """Chrome's Network tab: rows (name, type, size, color)."""
    out = []
    for name, typ, size, c in rows:
        out.append(f'<div style="display:flex;flex-direction:row;align-items:center;gap:18px;padding:10px 20px;border-bottom:1px solid #E8EAED">'
                   + p(f"flex:1;font-family:{MONO};font-size:{fs}px;color:{c or '#1F1F1F'};white-space:nowrap;overflow:hidden;text-overflow:ellipsis", e(name))
                   + p(f"width:{int(fs * 5.2)}px;flex:none;font-family:{MONO};font-size:{fs - 2}px;color:#5F6368", e(typ))
                   + p(f"width:{int(fs * 8.4)}px;flex:none;text-align:right;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{c or '#1F1F1F'}", e(size)) + '</div>')
    hd = (f'<div style="display:flex;flex-direction:row;gap:18px;padding:8px 20px;background:#F1F3F4;border-bottom:1px solid #DADCE0">'
          + p(f"flex:1;font-family:{SANS};font-size:{fs - 3}px;color:#5F6368", "이름") + p(f"width:{int(fs * 5.2)}px;font-family:{SANS};font-size:{fs - 3}px;color:#5F6368", "종류")
          + p(f"width:{int(fs * 8.4)}px;text-align:right;font-family:{SANS};font-size:{fs - 3}px;color:#5F6368", "크기") + '</div>')
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            + p(f"padding:10px 20px;font-family:{SANS};font-size:{fs - 2}px;font-weight:700;color:#1A73E8;border-bottom:1px solid #DADCE0", e(title)) + hd + "".join(out) + '</div>')


def crop_css(x, y, w, shot, top, bottom, attrs="", shadow=True):
    """Cut rows top..bottom (css px) of a 560 css px wide screenshot."""
    return shot_img(x, y, w, shot, (0, int(top * 2), 1120, int(bottom * 2)), attrs, shadow)


NET = lambda shot: SH[shot]["net"]
JPG = next(r for r in NET("w_img") if r["url"].endswith("/images/mocha.jpg"))
WEBP = next(r for r in NET("i_min") if "/_next/image" in r["url"])
G_CSS = [r for r in NET("w_font_slow") if urlsplit(r["url"]).hostname == "fonts.googleapis.com"]
G_FILES = [r for r in NET("w_font_slow") if urlsplit(r["url"]).hostname == "fonts.gstatic.com"]
OWN_FONTS = [r for r in NET("f_min") if r["url"].endswith(".woff2")]
assert JPG["size"] > 2_000_000 and WEBP["type"] == "image/webp" and len(G_CSS) == 1 and not [r for r in NET("f_min") if "google" in r["url"].split("/")[2]]

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 9강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">이미지, 폰트,<br>환경 변수</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">사진은 줄여서, 글꼴은 우리 서버에서,<br>서버 주소는 코드 밖에 둬요</p>']
CX = 1240
for k, (t, c, sub) in enumerate([("next/image", "#5BC4CC", "2.0MB 사진 → 6KB"), ("next/font", "#B9A6F2", "구글에 묻지 않는 글꼴"), (".env.local", "#E9B04A", "MENU_API_URL=…")]):
    cov.append(nbox(CX, 200 + k * 230, 520, 150, t, c, sub, 2 + k, fs=38, fill="#252C3A", subc="#C9D2E3"))
W("cover", cov, "오늘은 Next.js가 사진, 글꼴, 설정 값을 다루는 방법을 배워요. 7강까지 만든 next-cafe에 메뉴 사진을 넣고, 제목에 손글씨 느낌 글꼴을 입히고, 코드에 박혀 있던 파이썬 서버 주소를 코드 밖으로 빼요. 셋 다 10강에서 배포하기 전에 정리해 둘 일이에요. 이 덱은 수업 내용을 복습하도록 정리했어요. 기준은 Next.js 16.5.1과 공식 문서예요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "img로 넣은 사진이 늦게 와서 글자를 밀어내요")
BW_ = 500
b1, h1 = bshot(96, 196, BW_, "w_img_slow_900", h_css=640)
b2, h2 = bshot(96 + BW_ + 44, 196, BW_, "w_img_slow_4000", h_css=640, attrs=rise(2))
o += [h1, h2]
o.append(sat_label(96, 196 + b1.h + 16, "0.9초: 사진이 아직 안 왔어요", IMGC, size=24))
o.append(sat_label(96 + BW_ + 44, 196 + b2.h + 16, "4초: 사진이 오자 글자가 내려가요", ERRC, rise(2), 24))
pA = tdom("w_img_slow", 900)["p"][1]["rect"]
pB = tdom("w_img_slow", 4000)["p"][1]["rect"]
o.append(box(1, *b1.rect(pA, 8), IMGC, 4, 10))
o.append(box(3, *b2.rect(pB, 8), ERRC, 4, 10))
ax, ay = b1.pt(pA[0] + pA[2], pA[1] + pA[3] / 2)
bx, by = b2.pt(pB[0], pB[1] + pB[3] / 2)
o.append(arrow(ax + 6, ay, bx - 14, by, ERRC, 3, 5, 20))
RX = 1240
o.append(netrows(RX, 196, 584, [("mocha.jpg", "jpeg", KB(JPG["size"]), ERRC)], 21, rise(4)))
o.append(tag(RX, 196 + 190, "원본 4032×3024를 받아서 480×360으로 그려요", ERRC, 4, 24, lead=False, w=584))
EL = SH["w_img"].get("eslint") if False else ST["w_img"]["eslint"].strip().split("\n")
wline = next(l for l in EL if "warning" in l)
tl, th_, tlf = term(RX, 470, 584, [("cmd", "npx eslint app/page.tsx"), ("warn", "8:7  warning  Using `<img>` could result in"), ("warn", "slower LCP and higher bandwidth. …"), ("dim", "@next/next/no-img-element")], 19, "next-cafe · ESLint", rise(5))
o.append(tl)
o.append(tag(RX, 470 + th_ + 36, "create-next-app의 ESLint도 img를 바꾸라고 해요", SUB, 5, 24, lead=False, w=584))
W("why", o, "HTML과 CSS 3강에서 배운 img 태그로 오늘의 추천 사진을 넣었어요. 사진은 휴대폰으로 찍은 것처럼 4032×3024에 2MB가 넘어요. 늦게 오는 모습이 보이게 사진 응답을 2.5초 늦춰서 찍었어요. 0.9초에는 사진 자리가 비어 있어서 오늘의 추천 글자가 바로 위에 붙어 있어요. 사진이 도착하면 그 자리를 차지하면서 글자가 360px 아래로 밀려 내려가요. 읽던 글자가 갑자기 움직이는 거예요. 게다가 화면에는 480px로 그리는데 원본 2MB를 그대로 받아요. create-next-app에 들어 있는 ESLint를 돌리면 img 대신 next/image의 Image를 쓰라는 경고가 나와요. 경고 줄은 길어서 앞부분만 두 줄로 나눠 옮겼어요." + SLOW + PIC + SHOT)

o = [sec("why2")] + head(P1, "구글 글꼴을 link로 붙이면, 늦게 바뀌고 브라우저가 구글에 물어요")
el1 = ed("w_font", "app/layout.tsx", left=96, top=196, w=760, fs=21, a=26, b=31)
o.append(el1.html())
o.append(el1.lsp(1, 1, 3, bar=GOOG))
el2 = ed("w_font", "app/globals.css", left=96, top=196 + el1.h + 30, w=760, fs=21, a=-3)
o.append(el2.html())
o.append(tag(96, 196 + el1.h + 30 + el2.h + 36, "HTML과 CSS 7강에서 배운 font-family로 제목에 Jua를 입혀요", SUB, 1, 24, lead=False))
FX = 920
c1, ch1 = crop_css(FX, 196, 440, "w_font_slow_900", 60, 150)
c2, ch2 = crop_css(FX + 464, 196, 440, "w_font_slow_4000", 60, 150, rise(2))
o += [c1, c2]
s_ = 440 / 560
w9, w4 = tdom("w_font_slow", 900)["h1TextW"], tdom("w_font_slow", 4000)["h1TextW"]
o.append(underline(2, FX + 40 * s_, FX + (40 + w9) * s_, 196 + 92 * s_ + 4, GOOG, 5))
o.append(underline(3, FX + 464 + 40 * s_, FX + 464 + (40 + w4) * s_, 196 + 92 * s_ + 4, FONTC, 5))
o.append(sat_label(FX, 196 + ch1 + 14, f"0.9초: 기본 글꼴 · 제목 폭 {w9:.0f}px", GOOG, size=22))
o.append(sat_label(FX + 464, 196 + ch2 + 14, f"4초: Jua · 제목 폭 {w4:.0f}px", FONTC, rise(2), 22))
rows = [(r["url"].split("/")[2] + "/" + r["url"].split("/")[-1][:22] + ("…" if len(r["url"].split("/")[-1]) > 22 else ""), r["type"].split(";")[0].split("/")[-1], KB(r["size"]), GOOG) for r in G_CSS + G_FILES]
o.append(netrows(FX, 470, 904, rows, 19, rise(4), "Network · 브라우저가 구글에 보낸 요청"))
o.append(tag(FX, 470 + 92 + 44 * len(rows) + 40, "손님 브라우저가 페이지를 열 때마다 구글에 물어요", GOOG, 4, 24, lead=False))
W("why2", o, "글꼴도 HTML과 CSS 7강에서 배운 방법대로 붙여 봤어요. layout.tsx의 head에 구글 글꼴 주소를 link로 넣고, globals.css에서 제목에 Jua를 입혀요. 글꼴 응답을 2.5초 늦춰 찍으면 0.9초에는 기본 글꼴로 보이다가, 글꼴이 오면 Jua로 바뀌면서 제목 폭이 154px에서 126px로 줄어요. 글자가 다른 글꼴로 갈아입는 순간이 보이는 거예요. Network 탭을 보면 손님의 브라우저가 fonts.googleapis.com에 CSS를, fonts.gstatic.com에 글꼴 파일을 물어요. 페이지를 여는 사람마다 구글에 요청이 가요." + PRET + SLOW + SHOT)

o = [sec("why3")] + head(P1, "파이썬 서버 주소가 코드 두 곳에 적혀 있어요")
e1 = ed("w_env", "data/menus.ts", left=96, top=196, w=1000, fs=22, a=9, b=19)
o.append(e1.html())
o.append(e1.boxw(1, e1.find("localhost:8000"), "http://localhost:8000", ENVC))
e2 = ed("w_env", "components/Notice.tsx", left=96, top=196 + e1.h + 30, w=1000, fs=22, a=2, b=9)
o.append(e2.html())
o.append(e2.boxw(2, e2.find("localhost:8000"), "http://localhost:8000", ENVC))
CY_ = [("친구 컴퓨터는 8001번이에요", "두 파일을 고쳐야 하고, 고친 채 올리면 내 컴퓨터가 깨져요"),
       ("배포한 서버에는 localhost:8000이 없어요", "10강에서 올릴 서버는 다른 주소로 물어야 해요"),
       ("비밀 키였다면", "코드에 적은 값은 git push와 함께 GitHub에 올라가요")]
for k, (a_, b_) in enumerate(CY_):
    o.append(card(1160, 196 + k * 250, 664, 220, p(f"font-size:30px;font-weight:900;line-height:1.35;color:{ENVC}", e(a_)) + p(f"margin-top:12px;font-size:25px;line-height:1.5;color:{SUB}", e(b_)), 3 + k, ENVC if k < 2 else ERRC))
W("why3", o, "7강까지 만든 next-cafe는 메뉴와 공지를 파이썬 서버에서 받아요. 그런데 주소 http://localhost:8000이 data/menus.ts와 components/Notice.tsx 두 곳에 그대로 적혀 있어요. 같이 작업하는 친구 컴퓨터에서는 파이썬 서버가 8001번에서 돈다면 두 파일을 고쳐야 하고, 고친 채로 올리면 이번엔 내 컴퓨터에서 안 돼요. 10강에서 배포하면 서버 컴퓨터에는 localhost:8000이 없어서 주소가 또 달라져요. 이 값이 비밀번호나 API 키였다면 git push 한 번에 GitHub에 그대로 올라가요. 주소처럼 컴퓨터마다 달라지는 값은 코드 밖에 두는 게 좋아요." + PRET)

# big picture
o = [sec("big")] + head(P1, "사진과 글꼴은 Next 서버가 준비하고, 주소는 코드 밖에서 읽어요")
BX, BY, BWW, BH = 96, 440, 420, 200
NX = 760
o.append(nbox(BX, BY, BWW, BH, "브라우저", BRW, "localhost:3000", None, fs=38))
o.append(nbox(NX, BY - 40, 420, BH + 80, "Next 서버", NXS, "npm run dev", None, fs=38))
SRC = [(1404, 196, "public/images/mocha.jpg", "4032×3024 · 2.0MB", IMGC, "next/image"), (1404, 452, "fonts.google.com", "Jua 글꼴 파일", GOOG, "next/font"), (1404, 708, ".env.local", "MENU_API_URL=…", ENVC, "process.env")]
for k, (x, y, t_, s2, c, lab) in enumerate(SRC):
    o.append(nbox(x, y, 420, 170, t_, c, s2, 1 + k, fs=28))
    o.append(arrow(x - 10, y + 85, NX + 430, BY + 100 + (k - 1) * 70, c, 1 + k, 5, 20))
    o.append(label((x + NX + 420) / 2, (y + 85 + BY + 100 + (k - 1) * 70) / 2 - 30, lab, c, 1 + k, 22))
o.append(arrow(NX - 10, BY + 60, BX + BWW + 12, BY + 60, IMGC, 4, 5, 20))
o.append(arrow(NX - 10, BY + 140, BX + BWW + 12, BY + 140, FONTC, 5, 5, 20))
o.append(svgpath("big-p1", f"M{NX - 30},{BY + 60} L{BX + BWW + 70},{BY + 60}"))
o.append(dot(BX + BWW + 70, BY + 60, "WebP 6KB", IMGC, PATH(4, "big-p1", 1100), 20))
o.append(label((NX + BX + BWW) / 2, BY + 180, "글꼴도 3000번에서", FONTC, 5, 22, mono=False))
o.append(note(BX, BY + BH + 50, 600, "브라우저는 우리 서버 하나에만 물어요. 큰 원본 사진도, 구글 주소도, .env.local 값도 직접 보지 않아요.", SUB, 26, fade(6)))
W("big", o, "오늘의 큰 그림이에요. 가운데 Next 서버가 세 가지를 맡아요. 첫째, public 폴더의 큰 사진은 next/image가 받아서 화면 크기에 맞게 줄이고 WebP로 바꿔 보내요. 둘째, 구글 글꼴은 next/font가 개발 서버나 빌드가 처음 돌 때 한 번 받아 두고, 브라우저에는 우리 서버 주소로 줘요. 셋째, 파이썬 서버 주소 같은 설정은 .env.local 파일에 두고 코드는 process.env로 읽어요. 그래서 브라우저는 localhost:3000 하나에만 묻고, 원본 사진, 구글, .env.local을 직접 보지 않아요. 하나씩 실제로 해 봐요.")

# =====================================================================================================================
# Part 2: images
# =====================================================================================================================
o = [sec("img1")] + head(P2, "img를 next/image의 Image로 바꾸고 height를 적어요")
O_ = [tok("a", S("br", "<") + S("tag", "img")), "  " + tok("s", S("attr", "src") + "=" + S("str", '"/images/mocha.jpg"')), "  " + tok("t", S("attr", "alt") + "=" + S("str", '"오늘의 추천 모카"')),
      "  " + tok("w", S("attr", "width") + "={" + S("num", "480") + "}"), "  " + tok("c", S("attr", "className") + "=" + S("str", '"mt-6 rounded-xl"')), tok("z", S("br", "/>")), "", "", ""]
N_ = [tok("i", S("ctl", "import") + " " + S("var", "Image") + " " + S("ctl", "from") + " " + S("str", '"next/image"') + ";"), "",
      tok("a", S("br", "<") + f'<span{MARK(1)} style="background:rgba(15,124,134,.35);border-radius:6px">' + S("comp", "Image") + "</span>"),
      "  " + tok("s", S("attr", "src") + "=" + S("str", '"/images/mocha.jpg"')), "  " + tok("t", S("attr", "alt") + "=" + S("str", '"오늘의 추천 모카"')),
      "  " + tok("w", S("attr", "width") + "={" + S("num", "480") + "}"), "  " + tok("h", f'<span{MARK(2)} style="background:rgba(15,124,134,.35);border-radius:6px">' + S("attr", "height") + "={" + S("num", "360") + "}</span>"),
      "  " + tok("c", S("attr", "className") + "=" + S("str", '"mt-6 rounded-xl"')), tok("z", S("br", "/>"))]
cA, hA, cyA = code_card(96, 250, 980, O_, 28, ' id="im0"' + MORPH_FROM(), title="page.tsx", path="next-cafe › app")
cB, hB, cyB = code_card(96, 250, 980, N_, 28, MORPH(1, "im0"), title="page.tsx", path="next-cafe › app")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{GRAY}", "HTML과 CSS 3강의 img", ' data-pdf="hide"'))
o += [cA, cB]
o.append(p(f"position:absolute;left:96px;top:196px;font-size:28px;font-weight:900;color:{IMGC};background:#F6F5F1;padding-right:300px", "next/image의 Image", fade(1)))
o.append(tag(740, cyB(0), "next에 들어 있는 부품", IMGC, 1, 24))
o.append(tag(740, cyB(2), "대문자 컴포넌트", IMGC, 1, 24))
o.append(tag(740, cyB(6), "세로 크기도 꼭 적어요", IMGC, 2, 24))
bi, hi = bshot(1264, 196, 560, "i_min", h_css=640, attrs=rise(3))
o.append(hi)
o.append(tag(1264, 196 + bi.h + 36, "화면은 img와 똑같아요", BRW, 3, 24, lead=False))
o.append(why("Image가 자리를 미리 잡고 사진을 줄여 보내요. img로는 둘 다 손으로 해야 해요", 4))
W("img1", o, "img 태그를 Image로 바꿔요. 맨 위에 import Image from next/image를 적고, 태그 이름을 대문자 Image로 바꿔요. src, alt, width, className은 그대로 두고 height를 더해요. 원본 사진이 4대 3이라 480에 맞춰 360이에요. 저장하면 화면은 img로 넣었을 때와 똑같이 보여요. 달라진 것은 사진이 오기 전과 브라우저가 받은 파일이에요. 다음 장부터 하나씩 봐요." + PRET + SHOT + PIC)

o = [sec("img2")] + head(P2, "width와 height로 사진 자리를 미리 잡아 둬서 글자가 안 움직여요")
BW2 = 520
ba_, ha_ = bshot(96, 196, BW2, "w_img_slow_900", h_css=640)
bb_, hb2 = bshot(96 + BW2 + 40, 196, BW2, "i_min_slow_900", h_css=640, attrs=rise(1))
o += [ha_, hb2]
o.append(sat_label(96, 196 + ba_.h + 16, "img (0.9초): 자리가 없어요", ERRC, size=24))
o.append(sat_label(96 + BW2 + 40, 196 + bb_.h + 16, "Image (0.9초): 480×360 자리가 비어 있어요", IMGC, rise(1), 24))
pI = tdom("i_min_slow", 900)["p"][1]["rect"]
o.append(box(1, *bb_.rect(pI, 8), IMGC, 4, 10))
o.append(outline(2, *bb_.rect((40, pI[1] - 384, 480, 360), 0), IMGC, 4, 12, dash=True))
RX = 1240
o.append(p(f"position:absolute;left:{RX}px;top:210px;font-size:28px;font-weight:900;color:{INK}", "글자가 움직인 정도 (CLS)"))
for k, (lab, v, c) in enumerate([("img", f"{SH['w_img_slow']['cls']:.3f}", ERRC), ("Image", f"{SH['i_min_slow']['cls']:.0f}", IMGC)]):
    o.append(p(f"position:absolute;left:{RX}px;top:{280 + k * 130}px;width:584px;font-family:{MONO};font-size:64px;font-weight:900;color:{c}", f'<span style="font-size:30px;color:{SUB};margin-right:24px">{lab}</span>{v}', rise(1 + k)))
o.append(note(RX, 560, 584, "CLS는 브라우저가 재는 '화면이 밀린 정도'예요. 0이면 한 번도 안 밀렸어요.", SUB, 25, fade(2)))
o.append(card(RX, 700, 584, 150, p(f"font-size:27px;font-weight:700;line-height:1.5;color:{INK}", "480 × 360 칸을 먼저 비워 두고,<br>사진이 오면 그 칸에 채워요"), 3, IMGC))
W("img2", o, "사진 응답을 똑같이 2.5초 늦추고 0.9초에 찍은 두 화면이에요. 가운데 막대를 끌어서 비교해 봐요. 왼쪽 img는 사진 자리가 0이라 오늘의 추천 글자가 바로 붙어 있다가, 사진이 오면 아래로 밀려나요. 오른쪽 Image는 width와 height로 480×360 칸을 먼저 비워 둬서, 사진이 와도 글자가 그 자리에 있어요. 브라우저가 재는 CLS 값도 img는 0.021, Image는 0이에요. CLS는 화면 일부가 밀린 정도를 숫자로 나타낸 거예요. 그래서 Image에는 width와 height를 꼭 적어요. 빼면 어떻게 되는지는 6파트에서 봐요." + SLOW + SHOT)

o = [sec("img3")] + head(P2, "Next 서버가 사진을 화면 크기로 줄이고 WebP로 바꿔 보내요")
o.append(netrows(96, 196, 1728, [("mocha.jpg  (img)", "jpeg", KB(JPG["size"]), ERRC), ("_next/image?url=%2Fimages%2Fmocha.jpg&w=1080&q=75  (Image)", "webp", KB(WEBP["size"]), IMGC)], 24, rise(1)))
BY_ = 470
full = 1728
o.append(p(f"position:absolute;left:96px;top:{BY_}px;font-size:26px;font-weight:700;color:{ERRC}", "img"))
o.append(f'<div{WIPE(2)} style="position:absolute;left:220px;top:{BY_ - 4}px;width:{full - 124}px;height:44px;border-radius:8px;background:{ERRC}"></div>')
o.append(p(f"position:absolute;left:96px;top:{BY_ + 80}px;font-size:26px;font-weight:700;color:{IMGC}", "Image"))
o.append(f'<div{WIPE(3)} style="position:absolute;left:220px;top:{BY_ + 76}px;width:{max(6, (full - 124) * WEBP["size"] / JPG["size"]):.0f}px;height:44px;border-radius:8px;background:{IMGC}"></div>')
o.append(tag(250, BY_ + 98, f"{JPG['size'] // WEBP['size']}분의 1", IMGC, 3, 30))
U = [("/_next/image", "Next 서버의 사진 창구", NXS), ("url=/images/mocha.jpg", "원본은 public 폴더 그대로", IMGC), ("w=1080", "그릴 폭 480 × 고해상도 화면 2배에 맞춘 크기", IMGC), ("q=75", "화질 75 (기본값)", IMGC)]
for k, (a_, b_, c) in enumerate(U):
    o.append(f'<div{rise(4)}{DELAY(k * 90)} style="position:absolute;left:{96 + k * 438}px;top:660px;width:410px;height:180px;box-sizing:border-box;padding:22px 24px;border-radius:16px;background:#FFFFFF;border:3px solid {c}">'
             + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{c};word-break:break-all", e(a_)) + p(f"margin-top:14px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", e(b_)) + '</div>')
W("img3", o, "두 화면의 Network 탭이에요. img는 public 폴더의 mocha.jpg를 그대로 받아서 2,095,056바이트, 약 2.0MB예요. Image는 브라우저가 /_next/image라는 Next 서버 창구에 사진을 달라고 해요. Next 서버가 원본을 열어 필요한 크기로 줄이고 WebP로 바꿔서 보내요. 그래서 6,252바이트예요. 주소의 w=1080은 그릴 폭 480에 고해상도 화면 2배를 맞춘 크기이고, q=75는 기본 화질이에요. 원본 파일은 public 폴더에 그대로 있어요. 이 사진은 단순한 그림이라 많이 줄었고, 실제 사진은 줄어드는 정도가 사진마다 달라요. 줄인 결과는 서버가 저장해 두고 다음 요청에 다시 써요." + SHOT + PIC)

o = [sec("img4")] + head(P2, "브라우저가 받은 img에는 lazy와 두 가지 크기가 들어 있어요")
IH = SH["i_min"]["imgs"][0]["html"]
attrs_ = re.findall(r'(\w[\w-]*)="([^"]*)"', IH)
LN = ["<img"] + [f'  {k}="{v}"' for k, v in attrs_] + [">"]
LN = [l.replace("&amp;", "&") for l in LN]
LN = [l if len(l) < 70 else l[:67] + "…" for l in LN]
sv, svh = srcview(96, 196, 1000, LN, "F12 Elements · localhost:3000", fs=22)
o.append(sv)
def lnum(key):
    return next(i for i, l in enumerate(LN) if l.strip().startswith(key + "="))
LH_ = 22 * 1.6
ytop = 196 + BAR + 24
for k, (key, text_, c) in enumerate([("loading", "화면 가까이 와야 받아요", IMGC), ("width", "칸 크기", IMGC), ("srcset", "보통 화면 640, 고해상도 화면 1080", IMGC), ("src", "Next 서버가 줄인 사진", NXS)]):
    i = lnum(key)
    o.append(tint(1 + k, 116, ytop + i * LH_, 960, LH_, c, 0.18))
    o.append(tag(1120, ytop + i * LH_ + LH_ / 2, text_, c, 1 + k, 26))
warn = next(c["text"] for c in SH["i_min"]["console"] if "Largest Contentful Paint" in c["text"]).split("\n")[0]
o.append(nconsole(96, 196 + svh + 30, 1728, [("warn", warn, "")], 20, rise(5)))
o.append(tag(96, 196 + svh + 30 + 170, "맨 위 큰 사진에는 preload를 붙이라는 안내예요 (7파트)", SUB, 5, 24, lead=False))
W("img4", o, "F12 Elements에서 Image가 만든 img 태그를 열어 봤어요. 우리가 적지 않은 속성이 붙어 있어요. loading=\"lazy\"는 사진이 화면 가까이 올 때 받으라는 뜻이에요. 긴 메뉴판 아래쪽 사진은 스크롤해야 받아요. width와 height는 우리가 적은 칸 크기예요. srcset에는 크기가 두 가지예요. 보통 화면이면 640짜리를, 고해상도 화면이면 1080짜리를 브라우저가 골라요. src는 Next 서버 창구 주소예요. 개발 중에는 Console에 노란 안내가 하나 떠요. 이 사진이 화면에서 가장 큰 요소인데 lazy라서 늦게 받을 수 있으니, 맨 위 사진이면 바로 받게 하라는 안내예요. 메뉴 상세 page에서 preload로 고쳐요. 긴 srcset 줄은 끝을 …로 줄였어요." + CONS)

o = [sec("img5")] + head(P2, "다른 사이트의 사진을 Image에 넣으면 막혀요")
ea = ed("i_remote_err", "app/about/page.tsx", left=96, top=196, w=880, fs=20, a=0, b=19)
o.append(ea.html())
o.append(ea.lsp(1, 2, 2, bar=ERRC))
oh, ohh, osc = ovl(1040, 196, 784, "i_remote_err-overlay-2", rise(2), maxh=700)
o.append(oh)
o.append(box(3, 1062, 432, 744, 76, ERRC, 4, 10))
o.append(tag(1040, 196 + ohh + 40, "이 호스트(raw.githubusercontent.com)는 next.config에 없어요", ERRC, 3, 24, lead=False))
o.append(note(96, 196 + ea.h + 30, 880, "HTML과 CSS 3강에서 만든 라떼 그림을 GitHub 주소로 불러왔어요.", SUB, 24))
W("img5", o, "가게 소개 page에 HTML과 CSS 3강 챕터에서 그린 라떼 그림을 GitHub 주소로 넣어 봤어요. 그대로 저장하면 페이지가 열리지 않고 Next.js 오류 창이 떠요. Invalid src prop, hostname raw.githubusercontent.com is not configured under images in your next.config.js라고 해요. Image는 사진을 Next 서버가 대신 받아서 줄여 주는 부품이라, 아무 주소나 받으면 남의 서버 사진을 줄여 주는 창구가 돼 버려요. 그래서 받을 곳을 next.config에 적은 주소만 허락해요." + PRET + OVL)

o = [sec("img6")] + head(P2, "next.config.ts의 images.remotePatterns에 받을 곳을 적어요")
ec = ed("i_remote", "next.config.ts", left=96, top=196, w=960, fs=24, a=14, b=23)
o.append(ec.html())
o.append(ec.tint(1, 0, 9, IMGC, 0.18))
for k, (key, txt) in enumerate([("protocol", "https만"), ("hostname", "이 사이트만"), ("pathname", "이 경로 아래 모두 (**)")]):
    i = ec.find(key)
    o.append(tag(ec.end(i) + 24, ec.cy(i), txt, IMGC, 2 + k, 23))
br_, hb_ = bshot(1120, 196, 704, "i_remote", url="localhost:3000/about", h_css=440, attrs=rise(5))
o.append(hb_)
o.append(netrows(1120, 196 + br_.h + 30, 704, [("_next/image?url=https%3A%2F%2Fraw…latte.png&w=1080", "webp", KB(next(r for r in NET("i_remote") if "/_next/image" in r["url"])["size"]), IMGC)], 18, rise(5)))
o.append(why("허락한 곳의 사진만 서버가 대신 받게 해서, 남의 사진을 줄여 주는 창구가 되지 않게 해요", 6))
W("img6", o, "next.config.ts에 images 칸을 더하고 remotePatterns에 받을 곳을 적어요. protocol은 https, hostname은 raw.githubusercontent.com, pathname은 /woogi-kang/** 이에요. 별 두 개는 그 아래 모든 경로라는 뜻이에요. next.config.ts를 저장하면 개발 서버가 Found a change in next.config.ts라고 찍고 스스로 다시 켜져요. 이제 가게 소개 page에 라떼 그림이 나오고, 이 사진도 Next 서버가 받아 WebP로 줄여서 보내요. 주소에 포트까지 맞춰야 하는 경우도 있고, 내 컴퓨터 주소 localhost는 따로 막혀 있어요. 6파트에서 봐요." + PRET + SHOT)

# =====================================================================================================================
# Part 3: fonts
# =====================================================================================================================
o = [sec("font1")] + head(P3, "next/font/google에서 Jua를 불러 className으로 입혀요")
ef = ed("f_min", "app/page.tsx", left=96, top=196, w=1000, fs=22, a=0, b=16)
o.append(ef.html())
o.append(ef.lsp(1, 1, 1, bar=FONTC))
o.append(lspot_off(2))
o.append(ef.tint(2, 3, 4, FONTC, 0.18))
o.append(ef.under(3, ef.find("jua.className"), "${jua.className}", FONTC))
o.append(tag(ef.end(1) + 30, ef.cy(1), "구글 글꼴 이름 그대로 (띄어쓰기는 _)", FONTC, 1, 24))
o.append(tag(ef.end(4) + 30, ef.cy(4), "Jua는 굵기 400 하나뿐이에요", FONTC, 2, 24))
cF, chF = crop_css(1160, 196, 664, "f_min", 40, 190, rise(4))
o.append(cF)
o.append(note(96, 196 + ef.h + 30, 1000, "layout.tsx의 link와 globals.css의 .title은 지웠어요.", SUB, 24, fade(4)))
o.append(why("글꼴 파일을 빌드할 때 받아 두고 우리 서버에서 줘요. 손님 브라우저가 구글에 묻지 않아요", 5))
W("font1", o, "link 대신 next/font를 써요. page.tsx 맨 위에서 next/font/google의 Jua를 불러와요. 구글 글꼴 이름 그대로이고, 이름에 띄어쓰기가 있으면 Noto_Sans_KR처럼 밑줄로 바꿔요. 함수처럼 불러서 굵기와 subsets를 넘기면, 글꼴 정보가 든 객체가 나와요. Jua는 굵기가 400 하나뿐이라 weight에 400을 적어요. 그리고 제목 className에 jua.className을 템플릿 문자열로 더해요. 앞에서 넣은 layout.tsx의 link와 globals.css의 .title은 지웠어요. 제목이 Jua로 나와요." + PRET + SHOT)

o = [sec("font2")] + head(P3, "글꼴 파일도 우리 서버에서 받아요. 구글에 가는 요청은 0개예요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:30px;font-weight:900;color:{GOOG}", "link로 붙였을 때"))
o.append(p(f"position:absolute;left:96px;top:250px;font-family:{MONO};font-size:120px;font-weight:900;color:{GOOG}", f"{len(G_CSS) + len(G_FILES)}", COUNT(1)))
o.append(note(96, 410, 780, "구글로 간 요청 (CSS 1 + 글꼴 파일 4)", GOOG, 26))
o.append(p(f"position:absolute;left:1000px;top:196px;font-size:30px;font-weight:900;color:{FONTC}", "next/font", rise(2)))
o.append(p(f"position:absolute;left:1000px;top:250px;font-family:{MONO};font-size:120px;font-weight:900;color:{FONTC}", "0", rise(2)))
o.append(note(1000, 410, 824, "구글로 간 요청. 글꼴 파일은 모두 localhost:3000에서 왔어요", FONTC, 26, fade(2)))
fr = [("localhost:3000/_next/static/media/" + r["url"].split("/")[-1][:18] + "…woff2", "font", KB(r["size"]), FONTC) for r in OWN_FONTS[:4]]
o.append(netrows(1000, 490, 824, fr + [("… 외 %d개" % (len(OWN_FONTS) - 4), "", "", SUB)], 18, rise(3), "Network · next/font"))
HL = next(h for h in SH["r_photo_3"]["head"] if 'as="font"' in h)
o.append(srcview(96, 520, 840, ['<head>', '  ' + HL[:46] + '…', '    as="font" type="font/woff2" />', '</head>'], "F12 Elements · head", fs=20)[0].replace('<div style="position:absolute', '<div' + rise(4) + ' style="position:absolute', 1))
o.append(tag(96, 790, "페이지와 함께 글꼴 파일을 미리 받으라고 적어 줘요 (preload)", FONTC, 4, 24, lead=False))
W("font2", o, "Network 탭으로 두 방법을 비교해요. link로 붙였을 때는 브라우저가 구글에 다섯 번 물었어요. CSS 한 번과 글꼴 파일 네 번이에요. next/font로 바꾸면 구글로 가는 요청이 0개예요. Next가 개발 서버나 빌드가 처음 돌 때 구글에서 글꼴 파일을 받아 두고, 브라우저에는 localhost:3000의 /_next/static/media 주소로 줘요. 그래서 손님 정보가 구글로 가지 않고, 다른 서버에 새로 연결하는 시간도 없어요. head에는 글꼴 파일을 미리 받으라는 preload 줄도 저절로 들어가요. 한글 글꼴은 글자가 많아서 파일이 여러 조각으로 나뉘어 있고, 화면에 쓰인 글자가 든 조각만 받아요." + SHOT)

o = [sec("font3")] + head(P3, "글꼴이 오기 전 대신 쓰는 글꼴의 폭도 맞춰 주는데, 한글은 아직 달라요")
FW = SH["f_min_fw"]["fontw"]
for k, (fam, lab, c) in enumerate([("sans-serif", "기본 글꼴 (sans-serif)", GOOG), ('"Jua Fallback"', "Jua Fallback (next/font가 만든 대신 글꼴)", GOOG), ("Jua", "Jua", FONTC)]):
    y = 210 + k * 200
    nm = "f_min_fw_fw_" + re.sub(r"[^A-Za-z]", "", fam)
    im_, ih_ = shot_img(96, y, 560, nm, (0, 0, 1120, 196), rise(1 + k) if k else "")
    o.append(im_)
    o.append(p(f"position:absolute;left:720px;top:{y + 20}px;font-size:28px;font-weight:700;color:{c}", e(lab), rise(1 + k) if k else ""))
    o.append(p(f"position:absolute;left:720px;top:{y + 66}px;font-family:{MONO};font-size:30px;color:{INK}", f"제목 폭 {FW[fam][0]:.0f}px", rise(1 + k) if k else ""))
    o.append(f'<div{WIPE(1 + k) if k else ""} style="position:absolute;left:1120px;top:{y + 74}px;width:{FW[fam][0] * 4:.0f}px;height:24px;border-radius:6px;background:{c}"></div>')
o.append(card(96, 820, 1728, 120, p(f"font-size:26px;line-height:1.5;color:{INK}", "Jua Fallback은 영어 글자 폭을 Jua에 맞춘 대신 글꼴이에요. 한글은 맞추지 못해서 글꼴이 오는 순간 폭이 바뀌어요.<br>그래도 글꼴을 우리 서버에서 미리 받으니 바뀌는 순간은 짧아져요."), 4, FONTC))
W("font3", o, "next/font는 글꼴이 오기 전에 쓸 대신 글꼴도 만들어요. 이름이 Jua Fallback이에요. 기본 글꼴의 크기를 조금 늘리거나 줄여서 Jua와 폭이 비슷해지게 맞춘 거예요. 실제로 제목 폭을 재 봤어요. 기본 글꼴은 154px, Jua Fallback은 153px, Jua는 126px이에요. 영어 글자 폭은 맞춰 주지만, 우리 제목은 한글이라 거의 차이가 없어요. 그래서 한글 제목은 글꼴이 오는 순간 폭이 바뀌어요. 그래도 글꼴 파일을 우리 서버에서 페이지와 함께 미리 받기 때문에, 바뀌는 순간이 짧아져요. 폭은 같은 page에서 제목의 font-family만 바꿔 가며 브라우저로 잰 값이에요." + SHOT)

o = [sec("font4")] + head(P3, "사이트 전체 글꼴은 layout.tsx의 body에 한 번 입혀요")
LM = open(os.path.join(HERE, "layout_with_101.tsx")).read().rstrip("\n").split("\n")
el = Ed(96, 196, 1060, LM[0:9], fname="layout.tsx", fs=21, start=1, path="next-cafe › app › layout.tsx", clip=True, min_fs=17)
o.append(el.html())
o.append(el.lsp(1, 1, 1, bar=FONTC))
o.append(lspot_off(2))
o.append(el.tint(2, 6, 3, FONTC, 0.18))
o.append(tag(el.end(7) + 30, el.cy(7), "weight가 없어도 돼요 (가변 글꼴)", FONTC, 2, 22))
o.append(note(96, 196 + el.h + 14, 1060, "11~19줄 metadata는 8강에서 만든 그대로예요.", SUB, 22))
eb2 = Ed(96, 196 + el.h + 66, 1060, LM[20:24], fname="layout.tsx", fs=21, start=21, path="next-cafe › app › layout.tsx", clip=True, min_fs=17)
o.append(eb2.html())
o.append(eb2.under(3, 3, "${notoSansKr.className}", FONTC))
el.h = el.h + 66 + eb2.h
bs_, hs_ = bshot(1220, 196, 604, "f_site_menu", url="localhost:3000/menu", h_css=620, attrs=rise(4))
o.append(hs_)
o.append(tag(1220, 196 + bs_.h + 36, "메뉴, 소개 page까지 모두 Noto Sans KR", FONTC, 4, 24, lead=False, w=604))
o.append(note(96, 196 + el.h + 26, 1060, "2강에서 본 Geist 줄도 같은 방법이에요. 한글이 없는 글꼴이라 Noto Sans KR로 바꿨어요.", SUB, 24, fade(4)))
W("font4", o, "page 하나가 아니라 사이트 전체에 글꼴을 입히려면 모든 page를 감싸는 layout.tsx에서 해요. Noto_Sans_KR을 불러서 body의 className에 notoSansKr.className을 더해요. Noto Sans KR은 굵기를 자유롭게 고를 수 있는 가변 글꼴이라 weight를 적지 않아도 돼요. 이제 메뉴, 가게 소개 page까지 모두 Noto Sans KR로 나와요. create-next-app이 처음 넣어 둔 Geist 줄도 같은 방법이었어요. Geist에는 한글이 없어서 우리 카페에는 Noto Sans KR로 바꿨어요. Jua처럼 제목에만 쓰는 글꼴은 page에서 그대로 써요. 11~19줄의 metadata는 8강에서 채운 값을 건드리지 않아요." + PRET + SHOT)
