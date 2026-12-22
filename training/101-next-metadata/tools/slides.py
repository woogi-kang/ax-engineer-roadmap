# Slides of deck 101, cover to part 3. Run through gen.py, which defines the helpers.
P1, P2, P3, P4, P5, P6 = "1. 왜 필요한가", "2. 가장 작은 예제", "3. 하나씩 보기", "4. 1강과 비교", "5. 오류와 함정", "6. 실제 상황"
TABK = [(82, 545), (555, 1020), (1035, 1492), (1508, 1965)]   # x of each tab in a tab-strip grab (3000 px wide, 2x)
OGIMG = os.path.join(HERE, "pages", "og", "app", "opengraph-image.png")
ICON = os.path.join(HERE, "pages", "icon", "app", "icon.png")
VITE = json.load(open(os.path.join(HERE, "..", "..", "94-why-nextjs", "tools", "out", "res.json")))["dev"]["viteHtml"]


def strip(x, y, w, state, hpx=420, attrs="", tid=None):
    """The real tab strip of a state (left 2000 px of the 3000 px grab). Returns (html, height, tab rect function)."""
    s = w / 2000
    h = int(hpx * s)
    idt = f' id="{tid}"' if tid else ""
    html_ = (f'<img{idt}{attrs} src="{img_uri(os.path.join(SHOTS, state + "_tabs.png"), (0, 0, 2000, hpx))}" style="position:absolute;left:{x}px;top:{y}px;'
             f'width:{w}px;height:{h}px;border-radius:14px;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">')
    return html_, h, (lambda k: (x + TABK[k][0] * s, y + 10 * s, (TABK[k][1] - TABK[k][0]) * s, 70 * s))


def onetab(x, y, w, state, k, attrs="", tid=None):
    """One tab cut out of the strip, scaled to w. Returns (html, height)."""
    a, b = TABK[k]
    h = int(w * 74 / (b - a))
    idt = f' id="{tid}"' if tid else ""
    return (f'<img{idt}{attrs} src="{img_uri(os.path.join(SHOTS, state + "_tabs.png"), (a, 6, b, 80))}" style="position:absolute;left:{x}px;top:{y}px;'
            f'width:{w}px;height:{h}px;border-radius:12px;box-shadow:0 2px 0 #D9D6CE, 0 10px 24px rgba(29,35,48,0.12)">'), h


def short(t):
    return re.sub(r"\?(opengraph-image|icon|favicon)\.[^\"]+", "?…", t)


def hd(state, url, ua="bot", keep=None):
    """<title>, <meta> and icon <link> tags the server sent in <head> (charset, viewport, size-adjust and the
    twitter image size lines left out)."""
    body = ST[state]["src"][url][ua]["body"]
    hb = body[:body.find("</head>")]
    tags = re.findall(r'<title>[^<]*</title>|<meta [^>]*/>|<link rel="icon"[^>]*/>', hb)
    out = []
    for t in tags:
        if re.search(r"charSet|viewport|next-size-adjust|twitter:image:", t):
            continue
        if keep and not keep(t):
            continue
        out.append(short(t))
    return out


def hlines(lines, fs):
    """view-source colors for HTML lines."""
    rows = []
    for l in lines:
        t = e(l)
        t = re.sub(r'([a-zA-Z:-]+)=("[^"]*"?)', lambda m: f'<span style="color:#994500">{m.group(1)}</span>=<span style="color:#1A1AA6">{m.group(2)}</span>', t)
        t = re.sub(r"(&lt;/?)([a-z0-9!]+)", lambda m: m.group(1) + f'<span style="color:#881280">{m.group(2)}</span>', t)
        rows.append(t)
    return rows


def headview(x, y, w, lines, url, fs=22, marks=None, attrs="", tid=None, title=None):
    """A light view-source window with HTML lines. marks: {line index: (color, order)} tints that line on its step.
    Long lines end in … . Returns (html, height, line center y)."""
    lh = fs * 1.6
    room = w - 52
    cut = []
    for l in lines:
        if tw(l, fs) > room:
            while l and tw(l + "…", fs) > room:
                l = l[:-1]
            l = l + "…"
        cut.append(l)
    body = hlines(cut, fs)
    top = BAR + 20
    rows = []
    for k, t in enumerate(body):
        rows.append(p(f"position:absolute;left:26px;top:{top + k * lh:.0f}px;height:{lh:.0f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:#1F1F1F", t))
    mk = []
    for k, (c, od) in (marks or {}).items():
        cc = c.lstrip("#")
        rgba = f"rgba({int(cc[0:2], 16)},{int(cc[2:4], 16)},{int(cc[4:6], 16)},0.16)"
        mk.append(f'<div{fade(od) if od else ""} style="position:absolute;left:12px;top:{top + k * lh - 2:.0f}px;width:{w - 24}px;height:{lh + 4:.0f}px;border-radius:6px;background:{rgba};border-left:6px solid {c}"></div>')
    h = int(top + len(lines) * lh + 20)
    idt = f' id="{tid}"' if tid else ""
    html_ = (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
             f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
             + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
             + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
             + '</div>' + "".join(mk) + "".join(rows) + '</div>')
    return html_, h, (lambda i: y + top + i * lh + lh / 2)


def og_of(state, url):
    """(title, description, has image) a link-preview bot reads from the og tags, falling back to title/description."""
    body = ST[state]["src"][url]["bot"]["body"]
    hb = body[:body.find("</head>")]
    g = lambda pat: (re.search(pat, hb) or [None, None])[1]
    t = g(r'property="og:title" content="([^"]*)"') or g(r"<title>([^<]*)</title>")
    d = g(r'property="og:description" content="([^"]*)"') or g(r'name="description" content="([^"]*)"')
    return html.unescape(t), html.unescape(d or ""), bool(g(r'property="og:image" content="([^"]*)"'))


def pcard(x, y, w, state, url, attrs="", tid=None, fs=26):
    """A link-preview card drawn from the og tags the server sent. Returns (html, height)."""
    t, d, img = og_of(state, url)
    room = w - 48
    if tw(d, fs * 0.85) > room:
        while d and tw(d + "…", fs * 0.85) > room:
            d = d[:-1]
        d = d.rstrip() + "…"
    ih = int(w * 630 / 1200) if img else 0
    pic = f'<img src="{img_uri(OGIMG)}" style="display:block;width:{w}px;height:{ih}px">' if img else ""
    h = ih + 30 + int(fs * 0.8 * 1.5) + int(fs * 1.45) + int(fs * 0.85 * 1.5) + 30
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:16px;overflow:hidden;background:#FFFFFF;border:2px solid #D6DAE0">'
            + pic + f'<div style="padding:16px 24px">'
            + p(f"font-size:{fs * 0.8:.0f}px;line-height:1.5;color:{GRAY};white-space:nowrap", "localhost:3000")
            + p(f"font-size:{fs}px;line-height:1.45;font-weight:700;color:{INK};white-space:nowrap;overflow:hidden;text-overflow:ellipsis", e(t))
            + p(f"font-size:{fs * 0.85:.0f}px;line-height:1.5;color:{SUB};white-space:nowrap;overflow:hidden;text-overflow:ellipsis", e(d)) + '</div></div>'), h


def chat(x, y, w, h, url, inner, attrs="", tid=None, who="친구에게 보낸 링크"):
    """A plain messenger window: the link bubble and, under it, whatever preview the app built."""
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:18px;overflow:hidden;background:#DCE3EA">'
            + p(f"position:absolute;left:0;top:0;width:{w}px;height:56px;background:#C9D3DE;font-size:22px;font-weight:700;line-height:56px;padding-left:24px;color:{SUB}", e(who))
            + p(f"position:absolute;right:28px;top:84px;padding:10px 20px;border-radius:16px;background:#FFE9A8;font-family:{MONO};font-size:22px;color:#1A4D9C;text-decoration:underline", e(url))
            + inner + '</div>')


def ovl(x, y, w, state, crop, attrs="", tid=None):
    """The dev overlay card of a state (screenshot 2200 x 1520, 2x). Returns (html, height, scale)."""
    h_ = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    idt = f' id="{tid}"' if tid else ""
    return (f'<img{idt}{attrs} src="{img_uri(os.path.join(SHOTS, state + "_overlay.png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h_}px;'
            f'border-radius:14px;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.14)">'), h_, w / (crop[2] - crop[0])


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#7DD3F0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · Next.js 8강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">메타데이터와<br>SEO</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">화면에는 안 보이는 head 몇 줄이<br>탭 이름, 검색 결과, 공유 카드를 정해요</p>']
CX = 1240
cov.append(nbox(CX, 150, 520, 150, "&lt;head&gt;", "#E6EDF7", "title · description · og:image", 2, fs=40, fill="#252C3A", subc="#C9D2E3"))
for k, (t, c) in enumerate([("탭 이름", "#7FA6F2"), ("검색 결과", "#B9A6F2"), ("공유 카드", "#E79A2C")]):
    cov.append(nbox(CX + k * 180, 560, 160, 110, t, c, None, 3 + k, fs=28, fill="#252C3A"))
    cov.append(arrow(CX + 260, 312, CX + k * 180 + 80, 548, c, 3 + k, 4, 18))
W("cover", cov, "오늘은 Next.js의 메타데이터를 배워요. 메타데이터는 페이지 화면에는 안 보이지만 HTML의 head에 들어가는 정보예요. 브라우저 탭 이름, 검색 결과의 제목과 설명, 메신저에 링크를 보냈을 때 뜨는 미리보기 카드가 모두 여기서 나와요. 7강까지 만든 next-cafe를 이어서 고쳐요. 이 덱은 수업 내용을 복습하도록 정리했어요. Next.js 16.5.1과 공식 문서(nextjs.org/docs) 기준이에요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
o = [sec("why")] + head(P1, "탭 네 개를 열었는데, 이름이 모두 우리 카페예요")
sh, shh, tr = strip(96, 200, 1728, "s0", 300)
o.append(sh)
for k in range(4):
    o.append(box(1, *[tr(k)[0] + 44, tr(k)[1] + 4, tr(k)[2] - 92, tr(k)[3] - 8], TTL, 4, 10))
URLS = ["localhost:3000", "/menu", "/menu/3", "/about"]
for k, u in enumerate(URLS):
    cx = tr(k)[0] + tr(k)[2] / 2
    o.append(label(cx, 200 + shh + 50, u, SUB, 2, 26))
o.append(caption(200 + shh + 110, "주소는 넷인데 탭 이름은 하나라서, 탭만 보고는 어느 페이지인지 몰라요", 3))
o.append(note(96, 200 + shh + 170, 1728, "7강까지 만든 next-cafe 그대로예요. 탭 이름은 2강에서 layout.tsx에 적은 title 한 줄에서 나와요.", SUB, 26, fade(3)))
W("why", o, "7강까지 만든 next-cafe에서 홈, 메뉴, 모카 상세, 가게 소개를 탭 네 개로 열었어요. 주소는 모두 다른데 탭 이름은 모두 우리 카페예요. 탭을 여러 개 띄우면 어느 탭이 메뉴인지 하나씩 눌러 봐야 알아요. 탭 이름은 2강에서 layout.tsx의 metadata에 적은 title 한 줄에서 나와요. layout은 모든 페이지가 같이 쓰니 모든 탭이 같은 이름이 된 거예요." + TABS)

o = [sec("why2")] + head(P1, "모카 링크를 친구에게 보내면, 카드에 영어 안내문이 떠요")
S0 = hd("s0", "/menu/3")
cw = 600
pc, pch = pcard(96 + 70, 200 + 160, cw, "s0", "/menu/3", tid="w2card")
o.append(chat(96, 200, 740, 420, "localhost:3000/menu/3", pc.replace(f"left:{96 + 70}px;top:{200 + 160}px", f"left:70px;top:160px"), tid="w2chat"))
hv, hvh, hcy = headview(920, 330, 904, S0, "view-source:localhost:3000/menu/3", 22, {0: (TTL, 2), 1: (DSC, 3)})
o.append(sat_label(920, 296, "서버가 보낸 HTML의 head (일부)", GRAY, "", 22))
o.append(hv)
o.append(link(2, 96 + 70 + 300, 200 + 160 + 68, 920 + 12, hcy(0), TTL))
o.append(link(3, 96 + 70 + 480, 200 + 160 + 106, 920 + 12, hcy(1), DSC))
o.append(tag(920, 330 + hvh + 44, "create-next-app이 적어 둔 문장 그대로예요", DSC, 3, 26, lead=False))
o.append(caption(700, "그림도 없고, 메뉴 이름도 가격도 없어요. 받은 사람은 무슨 링크인지 몰라요", 4))
o.append(note(96, 770, 1728, "메신저와 검색 엔진은 화면을 보지 않고 head의 몇 줄만 읽어요.", SUB, 26, fade(4)))
W("why2", o, "모카 상세 페이지 주소를 메신저로 친구에게 보냈다고 해 봐요. 메신저는 주소의 HTML을 받아 head만 읽고 미리보기 카드를 만들어요. 카드 제목은 우리 카페, 설명은 Generated by create next app이에요. create-next-app이 layout.tsx에 적어 둔 영어 문장이 그대로 나온 거예요. 그림도 없고 모카라는 말도 가격도 없어요. 오른쪽은 서버가 실제로 보낸 head에서 title과 description 줄을 골라 옮긴 거예요. 검색 엔진도 같은 줄을 읽어서 검색 결과의 제목과 설명을 만들어요." + CARD + SRC)

# big picture
o = [sec("big")] + head(P1, "metadata를 적으면 Next.js가 head의 태그로 바꿔요")
o.append(nbox(96, 250, 440, 150, "layout.tsx", LAY, "metadata (모든 페이지)", None, "big-lay", fs=34))
o.append(nbox(96, 460, 440, 150, "page.tsx", PAG, "metadata (이 페이지만)", None, "big-pag", fs=34))
o.append(nbox(700, 330, 340, 200, "Next.js", INK, "합쳐서 태그로", 1, "big-next", fs=38))
HX, HY, HW = 1180, 230, 644
hb_ = [('&lt;title&gt;모카 | 우리 카페&lt;/title&gt;', TTL), ('&lt;meta name="description" …/&gt;', DSC), ('&lt;meta property="og:image" …/&gt;', OGC)]
o.append(f'<div{rise(2)} style="position:absolute;left:{HX}px;top:{HY}px;width:{HW}px;height:300px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {INK};padding:20px 28px">'
         + p(f"font-family:{MONO};font-size:24px;color:{GRAY}", "&lt;head&gt;")
         + "".join(p(f"margin:10px 0 0 28px;font-family:{MONO};font-size:24px;font-weight:700;color:{c};white-space:nowrap", t) for t, c in hb_)
         + p(f"margin-top:10px;font-family:{MONO};font-size:24px;color:{GRAY}", "&lt;/head&gt;") + '</div>')
o.append(svgpath("big-p1", "M540,325 C580,325 590,400 630,410"))
o.append(svgpath("big-p2", "M540,535 C580,535 590,460 630,450"))
o.append(svgpath("big-p3", f"M1044,430 L{HX - 70},388"))
o.append(arrow(540, 325, 690, 405, LAY, 1, 4, 16))
o.append(arrow(540, 535, 690, 455, PAG, 1, 4, 16))
o.append(arrow(1044, 430, HX - 8, 382, INK, 2, 4, 16))
o.append(dot(630, 410, "title", LAY, PATH(1, "big-p1", 1100), 20))
o.append(dot(630, 450, "title", PAG, PATH(1, "big-p2", 1100), 20))
o.append(dot(HX - 70, 388, "&lt;title&gt;", INK, PATH(2, "big-p3", 1100), 20))
RD = [("브라우저 탭", "탭 이름", TTL), ("검색 엔진", "결과 제목과 설명", BOT), ("메신저", "미리보기 카드", OGC)]
for k, (t, s_, c) in enumerate(RD):
    x = HX + k * 222
    o.append(nbox(x, 680, 200, 150, t, c, None, 3, fs=28))
    o.append(p(f"position:absolute;left:{x}px;top:846px;width:200px;text-align:center;font-size:22px;color:{SUB}", s_, fade(3)))
    o.append(arrow(HX + HW / 2, HY + 306, x + 100, 672, c, 3, 4, 16))
o.append(card(96, 680, 940, 200, p(f"font-size:30px;font-weight:700;line-height:1.5;color:{INK}", "metadata는 화면에 그리지 않아요")
         + p(f"margin-top:10px;font-size:26px;line-height:1.55;color:{SUB}", "head에 들어가서 탭, 검색 엔진, 메신저가 읽어요.<br>같은 칸이 겹치면 page에 적은 값이 이겨요"), 4, LAY))
W("big", o, "오늘의 큰 그림이에요. layout.tsx와 page.tsx에 metadata라는 이름으로 제목과 설명을 적어요. layout에 적은 값은 모든 페이지가 받고, page에 적은 값은 그 페이지만 받아요. Next.js가 둘을 합쳐서 HTML head의 title, meta 태그로 바꿔요. 이 태그를 읽는 쪽은 셋이에요. 브라우저는 탭 이름으로, 검색 엔진은 검색 결과의 제목과 설명으로, 메신저는 미리보기 카드로 써요. 화면에는 하나도 안 보이지만 사람들이 우리 가게를 처음 만나는 자리예요.")

# =====================================================================================================================
# Part 2: smallest example
# =====================================================================================================================
o = [sec("min1")] + head(P2, "가게 소개 page.tsx에 metadata 다섯 줄을 더해요")
em = ed("min", "app/about/page.tsx", left=96, top=196, w=1120, fs=26)
o.append(em.html())
o.append(em.lsp(1, 0, bar=PAG))
o.append(em.lsp(2, 2, 4, bar=PAG))
o.append(em.lsp(3, 3, bar=TTL))
o.append(em.lsp(4, 4, bar=DSC))
o.append(lspot_off(5))
TX = 1280
o.append(tag(TX, em.cy(0), "Metadata 타입만 가져와요 (React 7강)", PAG, 1, 26))
o.append(tag(TX, em.cy(2), "이름은 꼭 metadata", PAG, 2, 26))
o.append(tag(TX, em.cy(3), "탭 이름, 검색 결과 제목", TTL, 3, 26))
o.append(tag(TX, em.cy(4), "검색 결과 설명, 카드 설명", DSC, 4, 26))
o.append(tag(TX, em.cy(7), "화면은 그대로예요", SUB, 5, 26))
o.append(why("화면에 그리는 일과 따로라서, 함수 밖에 정해진 이름으로 내보내면 Next가 찾아 읽어요", 5))
W("min1", o, "가장 작은 예제는 가게 소개 페이지예요. app/about/page.tsx 맨 위에 다섯 줄을 더해요. 첫 줄은 next에서 Metadata 타입을 가져와요. React 7강에서 배운 import type이에요. 그다음 export const metadata로 객체를 내보내요. 이름은 꼭 metadata여야 Next가 찾아요. title은 탭 이름과 검색 결과 제목이 되고, description은 검색 결과와 공유 카드의 설명이 돼요. 화면을 그리는 About 함수는 하나도 안 바꿨어요. metadata는 화면에 그리지 않으니 컴포넌트 밖에 따로 적어요." + PRET)

o = [sec("min2")] + head(P2, "저장하면 탭 이름이 가게 소개로 바뀌고, head에도 두 줄이 들어가요")
sh, shh, tr = strip(96, 196, 1728, "min", 330)
o.append(sh)
r2 = tr(2)
o.append(ring(1, r2[0] + 36, r2[1] + 4, r2[2] - 100, r2[3] - 8, TTL))
o.append(tag(r2[0] + 36, 196 + shh + 46, "/about만 바뀌었어요", TTL, 1, 28, lead=False))
MH = hd("min", "/about")[:2]
hv, hvh, hcy = headview(96, 196 + shh + 110, 1300, MH, "view-source:localhost:3000/about", 26, {0: (TTL, 2), 1: (DSC, 3)})
o.append(hv)
o.append(tag(1430, hcy(0), "title", TTL, 2, 28, mono=True))
o.append(tag(1430, hcy(1), "description", DSC, 3, 28, mono=True))
o.append(caption(196 + shh + 110 + hvh + 40, "홈과 메뉴 탭은 여전히 우리 카페예요. metadata를 적은 page만 바뀌어요", 4, INK, 28))
W("min2", o, "저장하고 탭을 새로고침하면 가게 소개 탭만 이름이 바뀌어요. 홈과 메뉴 탭은 그대로 우리 카페예요. metadata를 적은 page만 바뀌었어요. 소스 보기로 head를 보면 title 줄이 가게 소개가 됐고, description 줄은 우리가 적은 문장이 됐어요. 이 두 줄이 검색 결과와 공유 카드에 쓰여요. 개발 서버는 저장하면 바로 반영해서 따로 다시 켤 필요가 없어요." + TABS + SRC)

o = [sec("min3")] + head(P2, "layout과 page에 같은 칸이 있으면 page가 이겨요")
TB = [("칸", "layout.tsx", "about/page.tsx", "/about의 head"),
      ("title", "우리 카페", "가게 소개", "가게 소개"),
      ("description", "Generated by create next app", "작은 동네 카페예요. 원두는 …", "작은 동네 카페예요. 원두는 …")]
CWS = [260, 480, 480, 508]
rows_ = []
for r, row in enumerate(TB):
    cells = ""
    for c, v in enumerate(row):
        if r == 0:
            col, st_ = [SUB, LAY, PAG, INK][c], "font-size:28px;font-weight:900"
        elif c == 0:
            col, st_ = [TTL, DSC][r - 1], f"font-family:{MONO};font-size:26px;font-weight:700"
        elif c == 1:
            col, st_ = GRAY, "font-size:26px;text-decoration:line-through"
        elif c == 3:
            col, st_ = INK, "font-size:26px;font-weight:700"
        else:
            col, st_ = INK, "font-size:26px"
        inner = e(v)
        if r and c == 3:
            inner = f'<span{MARK(2)} style="background:rgba(31,138,76,.22);border-radius:6px;padding:2px 6px">{inner}</span>'
        cells += p(f"width:{CWS[c]}px;flex:none;color:{col};{st_};white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding-right:20px;box-sizing:border-box", inner)
    rows_.append(f'<div style="height:110px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:210px;width:1728px;display:flex;flex-direction:column">' + "".join(rows_) + '</div>')
o.append(card(96, 600, 840, 250, p(f"font-size:30px;font-weight:700;color:{PAG}", "page에 적은 칸")
         + p(f"margin-top:12px;font-size:26px;line-height:1.55;color:{SUB}", "layout의 같은 칸을 덮어써요.<br>그래서 /about만 가게 소개가 됐어요"), 3, PAG))
o.append(card(984, 600, 840, 250, p(f"font-size:30px;font-weight:700;color:{LAY}", "page에 안 적은 칸")
         + p(f"margin-top:12px;font-size:26px;line-height:1.55;color:{SUB}", "layout 값을 그대로 받아요.<br>그래서 /menu는 아직 우리 카페예요"), 4, LAY))
o.append(why("공통 값은 layout에 한 번만 적고, 페이지마다 다른 칸만 page에 적으면 돼요", 4))
W("min3", o, "Next는 layout의 metadata와 page의 metadata를 합쳐요. 같은 칸이 있으면 page에 적은 값이 이겨요. 그래서 /about의 title은 가게 소개, description은 우리가 적은 문장이에요. page에 적지 않은 칸은 layout 값을 그대로 받아요. 메뉴 page에는 아직 metadata가 없어서 탭 이름이 우리 카페로 남아 있어요. 그러니 모든 페이지에 공통인 값은 layout에 한 번만 적고, 페이지마다 달라야 하는 칸만 page에 적어요. 이제 layout의 영어 설명도 우리 가게 설명으로 바꿀 차례예요.")

# =====================================================================================================================
# Part 3: piece by piece
# =====================================================================================================================
o = [sec("p3tpl")] + head(P3, "title.template으로 모든 탭 뒤에 가게 이름을 붙여요")
et = ed("tpl", "app/layout.tsx", a=15, b=23, left=96, top=196, w=1040, fs=26)
o.append(et.html())
i_t = et.find("template")
o.append(et.lsp(1, et.find("default"), bar=TTL))
o.append(et.lsp(2, i_t, bar=TTL))
o.append(et.boxw(2, i_t, "%s", OGC))
o.append(et.lsp(3, et.find("description"), 2, bar=DSC))
o.append(lspot_off(4))
o.append(tag(1180, et.cy(et.find("default")), "page에 title이 없을 때", TTL, 1, 26))
o.append(tag(1180, et.cy(i_t), "%s 자리에 page의 title", OGC, 2, 26))
o.append(tag(1180, et.cy(et.find("description")) + 20, "영어 안내문을 가게 설명으로", DSC, 3, 26))
sh, shh, tr = strip(96, 196 + et.h + 50, 1728, "tpl", 180, rise(4))
o.append(sh)
for k in (1, 3):
    r_ = tr(k)
    o.append(underline(4, r_[0] + 60, r_[0] + r_[2] - 60, r_[1] + r_[3] + 4, OGC, 5))
o.append(note(96, 196 + et.h + 50 + shh + 30, 1728, "메뉴 page에도 title: \"메뉴\"를 적었어요. 모카 상세(세 번째 탭)는 아직 metadata가 없어서 default예요.", SUB, 26, fade(4)))
o.append(why("가게 이름을 페이지마다 붙여 적으면 이름이 바뀔 때 모든 page를 고쳐야 해요", 5))
W("p3tpl", o, "탭마다 페이지 이름 뒤에 가게 이름을 붙이고 싶어요. layout의 title을 문자열 대신 객체로 바꿔요. default는 page에 title이 없을 때 쓰는 값이고, template은 page의 title을 끼울 틀이에요. %s 자리에 page의 title이 들어가요. 같은 김에 description도 create-next-app의 영어 문장에서 가게 설명으로 바꿨어요. 메뉴 page에도 title 메뉴를 적었더니 탭이 메뉴 | 우리 카페가 됐어요. 가게 소개는 page를 안 고쳤는데도 가게 소개 | 우리 카페가 됐어요. 모카 상세 탭은 아직 metadata가 없어서 default인 우리 카페예요. description이 한 줄에 안 들어가서 Prettier가 값을 다음 줄로 내렸어요." + PRET + TABS)

o = [sec("p3gen")] + head(P3, "상세 페이지는 generateMetadata로 메뉴 이름을 제목에 넣어요")
eg = ed("gen", "app/menu/[id]/page.tsx", a=5, b=23, left=96, top=196, w=1110, fs=23)
o.append(eg.html())
o.append(eg.lsp(1, eg.find("generateMetadata"), bar=TTL))
o.append(eg.lsp(2, eg.find("await params"), 3, bar=PAG))
o.append(eg.lsp(3, eg.find("없는 메뉴") - 1, 3, bar=GRAY))
o.append(eg.lsp(4, eg.find("title: menu.name"), 2, bar=TTL))
o.append(lspot_off(5))
GX = 1290
o.append(sat_label(GX, 196, "실제 탭 (주소마다 다른 이름)", GRAY, fade(4), 22))
for k, u in enumerate(["/menu/1", "/menu/2", "/menu/3", "/menu/9"]):
    yy = 240 + k * 160
    o.append(p(f"position:absolute;left:{GX}px;top:{yy}px;font-family:{MONO};font-size:22px;font-weight:700;color:{SUB}", u, rise(4)))
    t_, th_ = onetab(GX, yy + 38, 534, "gen", k, rise(4))
    o.append(t_)
o.append(note(GX, 880, 534, "params는 3강, getMenus는 6강 그대로예요.", SUB, 24, fade(2)))
o.append(why("메뉴 이름은 서버에서 받아야 알 수 있어서, 값 대신 값을 만드는 함수를 내보내요", 5))
W("p3gen", o, "모카 상세 같은 [id] 페이지는 주소마다 메뉴가 달라요. 메뉴 이름은 파이썬 서버에서 받아 봐야 알아서 metadata 객체에 미리 적을 수 없어요. 이럴 때는 generateMetadata라는 async 함수를 내보내요. 3강에서 본 params에서 id를 꺼내고, 6강의 getMenus로 메뉴를 받아 찾아요. 없는 번호면 제목을 없는 메뉴로 돌려주고, 있으면 메뉴 이름과 가격으로 title과 description을 돌려줘요. 돌려준 title에도 layout의 template이 붙어요. 오른쪽은 실제 탭이에요. 아메리카노, 라떼, 모카마다 이름이 다르고 9번은 없는 메뉴예요." + PRET + TABS)

o = [sec("p3memo")] + head(P3, "getMenus를 두 번 불러도 파이썬 서버에는 한 번만 물어요")
e1 = ed("log", "app/menu/[id]/page.tsx", a=10, b=13, left=96, top=196, w=860, fs=21, path="generateMetadata")
e2 = ed("log", "app/menu/[id]/page.tsx", a=26, b=29, left=964, top=196, w=860, fs=21, path="MenuDetail (page)")
o.append(e1.html())
o.append(e2.html())
LOGD = [l for l in ST["log"]["py"]["dev"].rstrip("\n").split("\n")]
t1, th1, tl1 = term(96, 196 + e1.h + 50, 860, [("cmd", "npm run dev"), ("dim", "…")] + [("ok" if "받았어요" in l else "dim", l.split(" (next.js")[0]) for l in LOGD], 22, "next-cafe · npm run dev", rise(1))
o.append(t1)
PYL = ST["log"]["py"]["log"].strip().replace("127.0.0.1 - - ", "127.0.0.1 ")
t2, th2, tl2 = term(964, 196 + e2.h + 50, 860, [("cmd", "uv run python -m http.server 8000"), ("out", PYL)], 19, "cafe-server · 파이썬 서버", rise(2))
o.append(t2)
NY = 196 + e1.h + 50 + th1 + 50
o.append(p(f"position:absolute;left:96px;top:{NY}px;font-size:30px;color:{SUB}", f'getMenus() 부른 횟수 <span{COUNT(3)} style="font-size:64px;font-weight:900;color:{PAG}">2</span>', fade(3)))
o.append(p(f"position:absolute;left:964px;top:{NY}px;font-size:30px;color:{SUB}", f'파이썬 서버가 받은 요청 <span{COUNT(3)} style="font-size:64px;font-weight:900;color:{BOT}">1</span>', fade(3)))
o.append(caption(NY + 110, "한 번 그리는 동안 같은 주소로 보낸 fetch는 Next가 한 번만 보내고 결과를 나눠 줘요", 4, INK, 28))
o.append(note(96, NY + 170, 1728, '7강의 "use cache"를 잠깐 지우고 잰 값이에요. 캐시가 있으면 새로고침해도 요청이 0번이에요.', SUB, 24, fade(4)))
W("p3memo", o, "generateMetadata와 page가 둘 다 getMenus를 불러요. 파이썬 서버에 두 번 묻는 걸까요? 두 함수에 console.log를 하나씩 넣고 모카 상세를 새로고침했어요. npm run dev 터미널에는 두 줄이 다 찍혀요. 그런데 파이썬 서버 터미널에는 GET /api/menus.json이 한 줄뿐이에요. 페이지 하나를 그리는 동안 같은 주소로 보낸 fetch는 Next가 한 번만 보내고 결과를 나눠 주기 때문이에요. 공식 문서는 이것을 요청 메모이제이션이라고 불러요. 그래서 metadata 때문에 데이터를 따로 받는 함수를 만들 필요가 없어요. 이 장은 7강에서 더한 use cache를 잠깐 지우고 잰 값이에요. use cache가 있으면 새로고침해도 파이썬 서버에 새 요청이 없어서 이 차이가 안 보여요. 둘은 나눠 쓰는 범위가 달라요. 7강의 캐시는 여러 손님이 같은 메모를 나눠 쓰고, 요청 메모이제이션은 페이지를 한 번 그리는 동안만 나눠 써요. 터미널 줄은 끝의 시간 설명만 줄였어요." + PRET + TERM)

o = [sec("p3og")] + head(P3, "app 폴더에 opengraph-image.png를 두면 카드 그림이 생겨요")
ex, eys, exh = explorer(96, 196, 470, [(0, "app", "open"), (1, "about", "dir"), (1, "menu", "dir"), (1, "favicon.ico", "file"), (1, "layout.tsx", "tsx"), (1, "opengraph-image.png", "file", OGC), (1, "page.tsx", "tsx")], 24)
o.append(ex)
o.append(f'<img{rise(1)} src="{img_uri(OGIMG)}" style="position:absolute;left:96px;top:{196 + exh + 40}px;width:470px;height:{int(470 * 630 / 1200)}px;border-radius:10px;box-shadow:0 2px 0 #D9D6CE">')
o.append(p(f"position:absolute;left:96px;top:{196 + exh + 60 + int(470 * 630 / 1200)}px;font-family:{MONO};font-size:22px;color:{SUB}", "1200 × 630 그림 파일", fade(1)))
OGL = hd("og", "/", keep=lambda t: "og:" in t or "twitter:card" in t)
hv, hvh, hcy = headview(640, 196, 1184, OGL, "view-source:localhost:3000", 21, {2: (OGC, 2), 3: (OGC, 3), 4: (OGC, 3), 5: (OGC, 3), 0: (TTL, 4), 1: (DSC, 4)})
o.append(hv)
o.append(tag(640, 196 + hvh + 40, "og:image 주소와 크기를 Next가 파일을 보고 적어요", OGC, 3, 26, lead=False))
o.append(tag(640, 196 + hvh + 90, "og:title, og:description은 title과 description을 따라가요", TTL, 4, 26, lead=False))
o.append(why("이름으로 찾는 파일이라 코드 한 줄 없이 모든 페이지 카드에 같은 그림이 붙어요", 5))
W("p3og", o, "메신저 카드의 그림은 Open Graph라는 약속을 따르는 og 태그에서 나와요. Next.js에서는 app 폴더에 opengraph-image.png라는 이름으로 그림을 두면 돼요. 이름이 정해진 특수 파일이라 코드는 한 줄도 안 써요. 그림은 1200 × 630이 흔히 쓰는 크기예요. 소스 보기를 하면 og:image 줄에 그림 주소가 들어가고, 크기와 형식 줄도 Next가 파일을 보고 적어 줘요. og:title과 og:description은 따로 적지 않아도 title과 description을 따라가요. twitter로 시작하는 줄도 같이 생기는데 여기서는 카드 모양 줄만 남겼어요. 그림 주소 뒤의 물음표 이하 긴 글자는 …로 줄였어요. 그림은 이 덱에서 만든 연습용 그림이에요." + SRC)

o = [sec("p3card")] + head(P3, "같은 링크, 다른 카드: 끌어서 비교해 봐요")
CWW, CHH = 1100, 700


def cardchat(state, url):
    pc_, pch_ = pcard(70, 160, 600, state, url)
    return chat(0, 0, CWW, CHH, "localhost:3000/menu/3", pc_)


o.append(compare("ogcmp", 410, 196, CWW, CHH, cardchat("s0", "/menu/3"), cardchat("og", "/menu/3")))
o.append(p(f"position:absolute;left:96px;top:{196 + CHH // 2 - 80}px;width:280px;font-size:30px;font-weight:900;line-height:1.4;color:{GRAY}", "전<br><span style=\"font-size:24px;font-weight:400\">7강 끝 모양</span>"))
o.append(p(f"position:absolute;left:1550px;top:{196 + CHH // 2 - 80}px;width:274px;font-size:30px;font-weight:900;line-height:1.4;color:{OGC}", "후<br><span style=\"font-size:24px;font-weight:400;color:#1D2330\">template<br>generateMetadata<br>opengraph-image</span>"))
o.append(caption(930, "가운데 막대를 끌면 카드가 바뀌어요", None, SUB, 26, 410, 1100))
W("p3card", o, "같은 모카 링크를 보냈을 때 카드가 어떻게 달라졌는지 비교해요. 가운데 파란 막대를 좌우로 끌어 봐요. 왼쪽은 7강 끝 모양이에요. 우리 카페와 영어 안내문뿐이에요. 오른쪽은 지금까지 더한 세 가지가 모인 카드예요. template과 generateMetadata로 모카 | 우리 카페가 제목이 되고, 설명에 가격이 들어가고, opengraph-image로 그림이 붙었어요. PDF에는 반반 나눈 모습만 들어가요." + CARD)

o = [sec("p3icon")] + head(P3, "favicon.ico를 지우고 icon.png를 두면 탭 그림이 바뀌어요")
ex, eys, exh = explorer(96, 196, 470, [(0, "app", "open"), (1, "favicon.ico", "file", RED), (1, "icon.png", "file", OGC), (1, "layout.tsx", "tsx"), (1, "opengraph-image.png", "file"), (1, "page.tsx", "tsx")], 24)
o.append(ex)
o.append(f'<img{rise(1)} src="{img_uri(ICON)}" style="position:absolute;left:96px;top:{196 + exh + 40}px;width:200px;height:200px;border-radius:24px">')
o.append(p(f"position:absolute;left:320px;top:{196 + exh + 100}px;width:246px;font-family:{MONO};font-size:22px;line-height:1.5;color:{SUB}", "icon.png<br>512 × 512", fade(1)))
o.append(p(f"position:absolute;left:{96 + 300}px;top:{eys[1] - 18}px;font-size:22px;font-weight:700;color:{RED}", "← 지워요", fade(1)))
TA, tah = onetab(700, 230, 800, "final", 0, "", "tabA")
TB_, tbh = onetab(700, 230, 800, "gen", 0, MORPH_FROM(), None)
o.append(p(f"position:absolute;left:700px;top:196px;font-size:24px;font-weight:700;color:{GRAY}", "탭 (확대)"))
o.append(TB_)
o.append(TA.replace("<img", "<img" + fade(2), 1))
o.append(grow(3, "tabA"))
IL = hd("icon", "/", keep=lambda t: 'rel="icon"' in t)
hv, hvh, hcy = headview(700, 230 + tah + 60, 1124, IL, "view-source:localhost:3000", 22, {0: (OGC, 3)})
o.append(hv)
o.append(tag(700, 230 + tah + 60 + hvh + 40, "link rel=\"icon\" 줄도 Next가 파일을 보고 바꿔요", OGC, 3, 26, lead=False))
o.append(note(700, 230 + tah + 60 + hvh + 100, 1124, "favicon.ico는 create-next-app이 넣어 둔 Next.js 그림이에요. 둘 다 두면 브라우저가 어느 쪽을 쓸지 헷갈려서 하나만 둬요.", SUB, 24, fade(4)))
W("p3icon", o, "탭 왼쪽의 작은 그림은 파비콘이에요. create-next-app이 app 폴더에 Next.js 로고가 든 favicon.ico를 넣어 뒀어요. 이 파일을 지우고 icon.png라는 이름으로 우리 카페 그림을 두면 탭 그림이 바뀌어요. 이것도 이름으로 찾는 특수 파일이라 코드는 안 써요. 소스 보기의 link rel=\"icon\" 줄도 icon.png로 바뀌었어요. 둘을 함께 두면 head에 icon 줄이 두 개 생겨서 브라우저가 고르게 되니 하나만 둬요." + TABS + SRC)

o = [sec("p3sitemap")] + head(P3, "sitemap.ts는 검색 엔진에 우리 페이지 목록을 알려 줘요")
es = ed("final", "app/sitemap.ts", left=96, top=196, w=1000, fs=24)
o.append(es.html())
o.append(es.lsp(1, es.find("export default"), bar=BOT))
o.append(es.lsp(2, es.find("menuPages ="), 3, bar=PAG))
o.append(es.lsp(3, es.find("return ["), 6, bar=BOT))
o.append(lspot_off(4))
XL = ST["final"]["text"]["/sitemap.xml"]["body"].strip().split("\n")
locs = [l for l in XL if l.startswith("<loc>")]
XS = [XL[0], XL[1]] + ["  <url>" + l + "</url>" for l in locs] + ["</urlset>"]
hv, hvh, hcy = headview(1150, 196, 674, XS, "localhost:3000/sitemap.xml", 18, {k + 2: (BOT, 4) for k in range(len(locs))}, WIPE(4))
o.append(hv)
o.append(link(4, es.end(es.find("menuPages =")) + 10, es.cy(es.find("menuPages =")), 1162, hcy(5), PAG))
o.append(tag(1150, 196 + hvh + 40, "메뉴가 늘면 목록도 저절로 늘어요", PAG, 4, 26, lead=False))
o.append(why("주소를 손으로 적어 두면 메뉴가 늘 때마다 고쳐야 해서, 데이터로 만들어요", 5))
W("p3sitemap", o, "검색 엔진은 링크를 따라가며 페이지를 찾는데, 사이트맵을 주면 페이지 목록을 한 번에 알려 줄 수 있어요. app 폴더에 sitemap.ts를 만들고 주소 목록을 돌려주는 함수를 export default로 내보내요. 메뉴 상세 주소는 6강의 getMenus로 받은 메뉴에 map을 써서 만들어요. 자바스크립트 5강에서 배운 map이에요. siteUrl은 data/site.ts에 따로 적어 둔 주소예요. 6파트에서 다시 봐요. 저장하고 localhost:3000/sitemap.xml을 열면 Next가 XML로 바꿔 준 목록이 나와요. 메뉴가 늘면 목록도 저절로 늘어요. 실제 출력은 url, loc, /url이 한 줄씩인데 여기서는 주소마다 한 줄로 모아 보여 줘요." + PRET)

o = [sec("p3robots")] + head(P3, "robots.ts는 검색 로봇에게 들어와도 되는 곳을 알려 줘요")
er = ed("final", "app/robots.ts", left=96, top=196, w=900, fs=25)
o.append(er.html())
RT = ST["final"]["text"]["/robots.txt"]["body"].rstrip("\n").split("\n")
hv, hvh, hcy = headview(1060, 196, 764, RT, "localhost:3000/robots.txt", 28, {0: (BOT, 1), 2: (BOT, 2), 4: (BOT, 3)})
o.append(hv)
o.append(er.tint(1, er.find("userAgent"), 1, BOT, 0.18))
o.append(er.tint(2, er.find("disallow"), 1, BOT, 0.18))
o.append(er.tint(3, er.find("sitemap:"), 1, BOT, 0.18))
NOTES_ = [("User-Agent: *", "모든 검색 로봇에게", 1), ("Disallow: /api/", "6강의 Route Handler 주소는 빼 주세요", 2), ("Sitemap", "목록은 여기 있어요", 3)]
for k, (a_, b_, od) in enumerate(NOTES_):
    o.append(p(f"position:absolute;left:1060px;top:{196 + hvh + 40 + k * 60}px;font-size:26px;color:{SUB}", f'<b style="font-family:{MONO};color:{BOT}">{e(a_)}</b>  {e(b_)}', fade(od)))
o.append(note(96, 196 + er.h + 40, 900, "robots.txt는 부탁이에요. 착한 로봇만 지키니 비밀 정보를 숨기는 데는 못 써요.", SUB, 26, fade(4)))
W("p3robots", o, "검색 로봇은 사이트에 들어오면 먼저 /robots.txt를 읽어요. 어디까지 들어와도 되는지 적은 안내문이에요. app 폴더에 robots.ts를 만들고 규칙 객체를 돌려주면 Next가 글자 파일로 바꿔 줘요. userAgent 별표는 모든 로봇이라는 뜻이에요. allow는 들어와도 되는 곳, disallow는 빼 달라는 곳이에요. 6강에서 만든 /api/menus 같은 데이터 주소는 검색 결과에 나올 필요가 없어서 뺐어요. sitemap 줄로 앞 장의 목록 위치도 알려 줘요. robots.txt는 부탁일 뿐이라 지키지 않는 로봇도 있어요. 숨겨야 할 정보는 로그인 같은 다른 방법으로 지켜야 해요." + PRET)
