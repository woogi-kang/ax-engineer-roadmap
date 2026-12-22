# Slides of the Tailwind CSS deck (84). Run through gen.py, which defines the helpers.


def docref(x, y, word, order=None, attrs=""):
    """The instructor's habit on every class slide: the search word to type in the docs."""
    at = (fade(order) if order else "") + attrs
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;height:52px;display:flex;flex-direction:row;align-items:center;gap:12px;padding:0 22px;border-radius:26px;background:#E6F3F4;border:2px solid #9CCFD3">'
            f'<x-icon name="Search" style="width:26px;height:26px;color:{TW}"></x-icon>'
            + p(f"font-size:24px;font-weight:700;color:{TW};white-space:nowrap", "문서에서 찾기")
            + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{INK};white-space:nowrap", e(word)) + '</div>')


def twc(text, fs=30, color=TW, bg="#E6F3F4", attrs="", x=None, y=None, tid=None, pad="6px 16px"):
    """A Tailwind class name as a teal pill."""
    pos = f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;" if x is not None else ""
    idt = f' id="{tid}"' if tid else ""
    return p(f"{pos}display:inline-block;padding:{pad};border-radius:10px;background:{bg};font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", e(text), idt + attrs)


def cls_span(ed_, i, cls):
    """Geometry of one class name inside a className string on editor line i: (x, y, w, h)."""
    l = ed_.lines[i]
    k = l.index(cls)
    x1 = ed_.cx(i, l[:k])
    return x1, ed_.ly(i), tw(cls, ed_.fs), ed_.fs * ed_.lh


def ctint(order, ed_, i, cls, color=TW, alpha=0.28):
    x, y, w, h = cls_span(ed_, i, cls)
    return tint(order, x - 3, y + 3, w + 6, h - 6, color, alpha, 5)


def rect_of(name, pred_el, b, pad=6):
    return b.rect(pred_el["rect"], pad)


def lbl(x, y, text, color=INK, size=26, order=None, w=None, weight=700, attrs=""):
    at = (fade(order) if order else "") + attrs
    ws = f"width:{w}px;word-break:keep-all;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}font-size:{size}px;font-weight:{weight};line-height:1.4;color:{color}", text, at)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#5EC4CC;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 5강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">Tailwind CSS로<br>스타일링</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">CSS 파일을 따로 쓰지 않고<br>클래스 이름만 붙여서 모양을 내요</p>']
cb = BR(1130, 300, 620, "card4", h_css=222, attrs=' id="cov-card"' + rise(2))
cov.append(cb.html())
for k, (t, dy) in enumerate([("rounded-2xl", 0), ("p-6", 76), ("shadow-md", 152)]):
    cov.append(twc(t, 28, "#5EC4CC", "#24323F", rise(3) + DELAY(k * 90), x=1130 + 40 + k * 40, y=cb.top + cb.h + 40 + dy))
W("cover", cov, "오늘은 Tailwind CSS로 우리 카페 메뉴판을 꾸며요. HTML과 CSS 7강과 8강에서는 style.css에 규칙을 따로 적고 HTML에 class 이름을 붙였어요. Tailwind는 rounded-2xl, p-6처럼 이미 만들어 둔 클래스 이름을 붙이기만 하면 모양이 나와요. 2강에서 만든 my-cafe 프로젝트의 App.tsx 안에서 메뉴 카드를 꾸미는 데까지 가요. 이 덱은 수업 내용을 복습하도록 정리했어요." + SHOT)
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why, and setting it up
# =====================================================================================================================
P1 = "1. 왜 쓰고 어떻게 넣나"

# why: plain CSS in the React project
o = [sec("why")] + head(P1, "카드 한 장에 이름 다섯 개를 짓고 두 파일을 오가요", EYE)
ea = ed("plaincss", "src/App.tsx", 96, 200, 880, fs=24)
o.append(ea.html())
CSS_A = find_line("plaincss", "src/App.css", ".card {")
ec = ed("plaincss", "src/App.css", 1060, 200, 520, fs=20, a=CSS_A)
o.append(ec.html())
o.append(sat_label(ec.left, ec.top + ec.h + 14, f"App.css {CSS_A + 1}~{CSS_A + len(ec.lines)}줄 (위에 .menu, .menu-title이 더 있어요)", CSSC, rise(1)))
names = ["menu", "menu-title", "card", "card-name", "card-price"]
cols = [GRAY, GRAY, BL, GR, OR]
for k, (nm, c) in enumerate(zip(names, cols)):
    i = find_line("plaincss", "src/App.tsx", f'"{nm}"')
    x, y, w_, h_ = cls_span(ea, i, f'"{nm}"')
    o.append(tint(1 if k < 2 else k, x - 3, y + 3, w_ + 6, h_ - 6, c, 0.34, 5))
    if k >= 2:
        j = [n for n, l in enumerate(ec.lines) if l.startswith(f".{nm} ")][0]
        o.append(tint(k, ec.left + ec.gut - 4, ec.ly(j) + 3, tw(f".{nm}", ec.fs) + 8, ec.fs * ec.lh - 6, c, 0.34, 5))
        o.append(link(k, ea.end(i) + 12, ea.ly(i) + ea.fs * ea.lh / 2, ec.left + 14, ec.ly(j) + ec.fs * ec.lh / 2, c, 3))
o.append(lbl(1640, 230, "지은 이름", SUB, 26, 5))
o.append(p(f"position:absolute;left:1640px;top:270px;font-size:120px;font-weight:900;line-height:1.4;color:{INK}", "5", fade(5)))
o.append(lbl(1640, 460, "열어 둔 파일", SUB, 26, 5))
o.append(p(f"position:absolute;left:1640px;top:500px;font-size:120px;font-weight:900;line-height:1.4;color:{INK}", "2", fade(5)))
o.append(lbl(96, ea.top + ea.h + 40, "가격 색 하나를 바꿔도 두 파일을 오가요", INK, 30, 6))
W("why", o, "카드 한 장을 HTML과 CSS 7강, 8강에서 배운 방법으로 꾸미면 이렇게 돼요. App.tsx에 menu, menu-title, card, card-name, card-price 다섯 개의 class 이름을 지었어요. React 파일에서는 class 대신 className이라고 적어요. 까닭은 첫 화면 장에서 봐요. 그 이름마다 App.css에 규칙을 하나씩 적었어요. 가격 색을 바꾸고 싶으면 App.tsx에서 이름을 확인하고 App.css로 넘어가 그 이름을 찾아 고쳐요. 카드가 늘면 이름도, 오가는 일도 늘어요. 이름을 잘못 적으면 오류 없이 모양만 안 나와요." + PRET, ("p1", "왜 쓰고 어떻게 넣나"))

# why2: same card, Tailwind
o = [sec("why2")] + head(P1, "Tailwind는 이미 만든 클래스 이름을 붙이기만 해요", EYE)
ew = ed("why2", "src/App.tsx", 96, 200, 1728, fs=22)
o.append(ew.html())
for i, l in enumerate(ew.lines):
    if 'className="' in l:
        a_ = l.index('className="') + len('className="')
        b_ = l.index('"', a_)
        x1 = ew.cx(i, l[:a_])
        o.append(tint(1, x1 - 3, ew.ly(i) + 3, tw(l[a_:b_], ew.fs) + 6, ew.fs * ew.lh - 6, TW, 0.30, 5))
bw = BR(1264, 560, 560, "why2", h_css=262, attrs=rise(2))
o.append(sat_label(1264, 522, "App.css 없이 나온 화면", GR, rise(2)))
o.append(bw.html())
o.append(lbl(96, ew.top + ew.h + 36, "지은 이름 0개, 열어 둔 파일 1개", INK, 32, 2))
o.append(lbl(96, ew.top + ew.h + 92, "p-6은 Tailwind가 미리 정해 둔 padding: 24px이에요", SUB, 26, 3))
o.append(why("CSS 파일과 이름 맞추기 없이 화면 코드 옆에서 바로 모양을 고쳐요", 3))
W("why2", o, "같은 카드를 Tailwind로 꾸민 App.tsx예요. 청록으로 칠한 글자가 모두 Tailwind가 미리 만들어 둔 클래스 이름이에요. p-6은 padding 24px, rounded-2xl은 둥근 모서리, text-amber-900은 진한 갈색 글자예요. main에 붙인 min-h-screen은 높이를 적어도 화면만큼으로 잡아서, 카드가 한 장이어도 바탕색이 화면 아래까지 차요. 이름을 새로 짓지 않았고 App.css도 없어요. 모양을 바꾸고 싶으면 그 태그의 className에서 이름 하나만 바꾸면 돼요. 이름이 다 무슨 뜻인지는 2파트에서 하나씩 읽어요." + PRET + SHOT)

# big picture
o = [sec("big")] + head(P1, "Tailwind는 파일에서 클래스 이름을 찾아 CSS를 만들어 줘요", EYE)
BY = 300
boxes = [(96, "App.tsx", TSX, ['className=', '"p-6 bg-white"']), (560, "Tailwind", TW, ["Vite 플러그인", "이름을 찾아 규칙 만들기"]),
         (1024, "CSS", CSSC, [".p-6 {", "  padding: 24px; }"]), (1488, "브라우저", GR, ["규칙대로", "화면을 그려요"])]
for k, (x, t, c, ls) in enumerate(boxes):
    mono = k in (0, 2)
    body = "".join(p(f"font-family:{MONO if mono else SANS};font-size:{24 if mono else 26}px;line-height:1.5;color:{INK};white-space:pre", e(l)) for l in ls)
    o.append(f'<div id="bg{k}"{rise(1 + k)} style="position:absolute;left:{x}px;top:{BY}px;width:336px;height:250px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:3px solid {c};padding:26px 28px">'
             + p(f"font-size:34px;font-weight:900;color:{c};margin-bottom:18px", t) + body + '</div>')
    if k:
        o.append(arrow(x - 118, BY + 125, x - 14, BY + 125, c, 1 + k, 5, 18, wipe=True))
o.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path id="bpath" d="M264,{BY + 250} L264,{BY + 330} L1656,{BY + 330} L1656,{BY + 250}" fill="none" stroke="none"/></svg>')
o.append(f'<div{fade(5)}{PATH(5, "bpath", 2200)} style="position:absolute;left:1644px;top:{BY + 238}px;width:24px;height:24px;border-radius:50%;background:{TW}"></div>')
has = RES["css"]["has"]
o.append(lbl(96, 690, "완성한 메뉴판을 빌드해서 만든 CSS 파일을 열어 보면", SUB, 28, 6))
rows = [(".p-6", "App.tsx에 있어요"), (".p-7", "아무 데도 안 썼어요"), (".hover:bg-amber-100", "App.tsx에 있어요")]
for k, (c, why_) in enumerate(rows):
    ok = has[c]
    y = 750 + k * 60
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", e(c), rise(6) + DELAY(k * 80)))
    o.append(p(f"position:absolute;left:520px;top:{y}px;font-size:28px;font-weight:900;color:{GR if ok else RED}", "있음" if ok else "없음", rise(6) + DELAY(k * 80)))
    o.append(p(f"position:absolute;left:640px;top:{y}px;font-size:26px;color:{SUB}", e(why_), rise(6) + DELAY(k * 80)))
o.append(lbl(1150, 770, f"CSS 파일 크기 {RES['css']['bytes'] / 1000:.1f} kB", INK, 30, 7))
o.append(lbl(1150, 826, "쓴 이름의 규칙만 들어가요", SUB, 26, 7))
W("big", o, "Tailwind가 일하는 자리를 그림으로 봐요. 우리는 App.tsx의 className에 이름만 적어요. 저장하면 Vite 안에 넣어 둔 Tailwind 플러그인이 파일을 훑어서 클래스 이름을 찾아요. 찾은 이름마다 p-6이면 padding 24px처럼 CSS 규칙을 만들어요. 브라우저는 그 CSS대로 화면을 그려요. 아래 표는 완성한 메뉴판을 npm run build로 빌드한 뒤 CSS 파일을 실제로 열어 본 결과예요. 쓴 p-6은 있고 아무 데도 안 쓴 p-7은 없어요. 그래서 이름이 수천 개여도 파일이 작아요. npm run build는 배포용 파일을 만드는 명령이에요. 오늘은 결과만 봐요.")

# install
o = [sec("install")] + head(P1, "설치는 패키지 두 개예요", EYE)
tl = RES["term"]["twinstall"]["out"].strip("\n").split("\n")
th, thtml = term(96, 240, 940, tl, fs=24, cmd="npm install tailwindcss @tailwindcss/vite", prompt="my-cafe %")
o.append(thtml)
o.append(tag(96, 240 + th + 44, "2강에서 만든 my-cafe 폴더에서 쳐요. 개발 서버가 켜져 있으면 Ctrl+C로 끄고 쳐요", SUB, 1, 26, lead=False))
pk = RES["files"]["package"].rstrip("\n").split("\n")
a_ = pk.index('  "dependencies": {')
ep = Ed(1100, 240, 724, pk[a_:a_ + 6], fname="package.json", fs=26, start=a_ + 1)
o.append(ep.html())
for k, l in enumerate(ep.lines):
    if "tailwind" in l:
        o.append(tint(2, ep.left + ep.gut - 8, ep.ly(k), ep.w - ep.gut, ep.fs * ep.lh, GR, 0.22))
o.append(tag(ep.left, ep.top + ep.h + 40, "tailwindcss: 클래스 이름과 규칙", TW, 3, 28, lead=False))
o.append(tag(ep.left, ep.top + ep.h + 90, "@tailwindcss/vite: Vite에 끼우는 플러그인", TW, 3, 28, lead=False))
o.append(why("플러그인을 Vite에 끼워 두면 저장할 때마다 CSS를 새로 만들어 줘요", 4))
W("install", o, "Tailwind는 npm 패키지 두 개로 넣어요. tailwindcss는 클래스 이름과 그 규칙을 가진 본체이고, @tailwindcss/vite는 Vite에 끼우는 플러그인이에요. 2강에서 만든 my-cafe 폴더의 터미널에서 쳐요. 개발 서버가 켜져 있으면 Ctrl+C로 먼저 끄고 쳐요. 설치가 끝나면 1강에서 본 package.json의 dependencies에 두 줄이 생겨요. 설치 순서는 Tailwind 공식 문서의 Vite 설치 안내를 그대로 따랐어요." + TERM)

# vite.config.ts
o = [sec("config")] + head(P1, "vite.config.ts에 두 줄을 더해요", EYE)
ev = ed("first", "vite.config.ts", 96, 210, 1100, fs=34) if False else Ed(96, 210, 1000, RES["files"]["setup"]["vite.config.ts"].rstrip("\n").split("\n"), fname="vite.config.ts", fs=32)
o.append(ev.html())
for k, l in enumerate(ev.lines):
    if "tailwindcss" in l:
        if l.startswith("import"):
            o.append(tint(1, ev.left + ev.gut - 8, ev.ly(k), ev.w - ev.gut, ev.fs * ev.lh, GR, 0.22))
            o.append(tag(ev.left + ev.w + 30, ev.cy(k), "1. 플러그인 불러오기", GR, 1, 30))
        else:
            x1 = ev.cx(k, l[:l.index("tailwindcss()")])
            o.append(tint(2, x1 - 4, ev.ly(k) + 3, tw("tailwindcss()", ev.fs) + 8, ev.fs * ev.lh - 6, GR, 0.30, 5))
            o.append(tag(ev.left + ev.w + 30, ev.cy(k), "2. plugins 목록에 넣기", GR, 2, 30))
o.append(lbl(1130, 640, "react()는 원래 있던 플러그인이에요", SUB, 26, 3, w=690))
o.append(lbl(1130, 686, "쉼표로 이어서 하나 더 넣어요", SUB, 26, 3, w=690))
o.append(lbl(96, ev.top + ev.h + 50, "저장하면 Prettier가 작은따옴표를 큰따옴표로 바꾸고 줄 끝에 ;를 붙여요. 뜻은 같아요", SUB, 26, 4, w=1500))
W("config", o, "다음은 Vite에게 플러그인을 쓰라고 알려 주는 일이에요. 3강에서 본 vite.config.ts를 열어요. 첫째, 맨 위에 import tailwindcss from \"@tailwindcss/vite\" 한 줄을 더해 플러그인을 불러와요. 둘째, plugins 목록의 react() 뒤에 쉼표를 찍고 tailwindcss()를 넣어요. 템플릿 파일은 작은따옴표로 적혀 있지만 저장하면 Prettier가 큰따옴표와 세미콜론으로 바꿔요. 뜻은 같아요." + PRET)

# index.css
o = [sec("css")] + head(P1, "index.css는 지우고 한 줄만 남겨요", EYE)
tcss = RES["files"]["template"]["src/index.css"].rstrip("\n").split("\n")
eo = Ed(96, 210, 860, [l[:62] for l in tcss[:16]], fname="index.css", fs=19, attrs=' id="css-old"')
o.append(eo.html())
o.append(f'<div style="position:absolute;left:96px;top:{eo.top + eo.h - 120}px;width:860px;height:120px;border-radius:0 0 16px 16px;background:linear-gradient(rgba(31,31,31,0),#1F1F1F 80%)"></div>')
o.append(lbl(96, eo.top + eo.h + 20, f"템플릿의 index.css: {len(tcss)}줄", CSSC, 26))
o.append(box(1, 96, 210, 860, eo.h, RED, 5, 16))
o.append(p(f"position:absolute;left:350px;top:{210 + eo.h // 2 - 46}px;padding:10px 36px;border-radius:14px;background:{RED};font-size:48px;font-weight:900;color:#FFFFFF", "전부 지워요", fade(1)))
en = Ed(1100, 330, 724, RES["files"]["setup"]["src/index.css"].rstrip("\n").split("\n"), fname="index.css", fs=40, attrs=fade(2))
o.append(en.html())
o.append(arrow(980, 420, 1080, 420, GR, 2, 6, 22, wipe=True))
o.append(lbl(1100, en.top + en.h + 30, "Tailwind의 규칙을 모두 불러오는 한 줄이에요", TW, 28, 3, w=724))
o.append(lbl(1100, en.top + en.h + 90, "App.tsx 맨 위의 import \"./App.css\"도 지워요", SUB, 26, 4, w=724))
o.append(why("템플릿 CSS가 남아 있으면 Tailwind 모양과 섞여서 어디서 온 모양인지 헷갈려요", 4))
W("css", o, "마지막 준비는 CSS 파일이에요. 3강에서 본 대로 main.tsx가 src/index.css를 불러와요. 템플릿의 index.css에는 Vite 첫 화면을 꾸민 규칙이 111줄 있어요. 이 줄을 모두 지우고 @import \"tailwindcss\"; 한 줄만 남겨요. 이 한 줄이 Tailwind의 기본 규칙과 클래스 규칙을 불러와요. App.tsx 맨 위의 import \"./App.css\"도 지우고, App.tsx는 다음 장의 코드로 바꿔요. 템플릿 CSS가 남아 있으면 Tailwind 모양과 섞여서 어느 쪽 규칙이 이긴 건지 헷갈려요.")

# smallest
o = [sec("smallest")] + head(P1, "className에 이름 세 개를 붙이면 바로 바뀌어요", EYE)
e1 = ed("first", "src/App.tsx", 96, 200, 1130, fs=24)
o.append(e1.html())
l1 = e1.lines[1]
for k, (c, cc) in enumerate([("text-3xl", BL), ("font-bold", GR), ("text-amber-900", OR)]):
    o.append(ctint(1 + k, e1, 1, c, cc, 0.34))
dl = [l for k_, l in enumerate(RES["term"]["dev"]["out"].strip("\n").split("\n")) if l.strip() or (k_ and RES["term"]["dev"]["out"].strip("\n").split("\n")[k_ - 1].strip())]
th2, t2 = term(96, e1.top + e1.h + 40, 1100, dl, fs=22, cmd="npm run dev", prompt="my-cafe %", attrs=rise(1))
o.append(t2)
b1 = BR(1264, 230, 560, "first", h_css=120)
o.append(b1.html())
h1r = SC["first"]["info"]["els"][0]["rect"]
o.append(lbl(1264, b1.top + b1.h + 34, "text-3xl 글자 크기 30px", BL, 28, 1))
o.append(lbl(1264, b1.top + b1.h + 84, "font-bold 굵게", GR, 28, 2))
o.append(lbl(1264, b1.top + b1.h + 134, "text-amber-900 진한 갈색", OR, 28, 3))
o.append(why("JSX는 JS 안에 적는 HTML이라, JS가 이미 쓰는 class 대신 className이라고 적어요", 4))
W("smallest", o, "가장 짧은 예제예요. App.tsx를 h1 한 줄을 돌려주는 모양으로 바꿨어요. className 안에 text-3xl, font-bold, text-amber-900 세 이름을 띄어 써서 붙였어요. text-3xl은 글자 크기 30px, font-bold는 굵게, text-amber-900은 진한 갈색이에요. 터미널에서 npm run dev를 치고 Local 주소를 열면 오른쪽처럼 보여요. 서버를 켜 둔 채 이름을 바꾸고 저장하면 새로고침하지 않아도 화면이 바로 바뀌어요. HTML에서는 class라고 적었는데 React의 JSX에서는 className이라고 적어요. class는 JS가 이미 다른 뜻으로 쓰는 낱말이라서 그래요." + PRET + TERM + SHOT)

# reset
o = [sec("reset")] + head(P1, "Tailwind를 넣으면 태그의 기본 모양이 사라져요", EYE)
er = ed("reset", "src/App.tsx", 96, 200, 760, fs=26)
o.append(er.html())
bp = BR(1000, 230, 824, "resetplain", h_css=170)
ba = BR(1000, bp.top + bp.h + 80, 824, "reset", h_css=120, attrs=rise(1))
o.append(sat_label(1000, 192, "Tailwind를 넣기 전", GRAY))
o.append(sat_label(1000, ba.top - 38, "Tailwind를 넣은 뒤", TW, rise(1)))
o.append(bp.html())
o.append(ba.html())
o.append(lbl(96, er.top + er.h + 40, "h1의 큰 글자, 문단 사이 여백, 목록의 점이 모두 없어졌어요", INK, 30, 1, w=860))
o.append(lbl(96, er.top + er.h + 150, "모양은 클래스로 하나씩 붙여요", SUB, 28, 2, w=860))
W("reset", o, "Tailwind를 넣으면 놀라는 장면이 하나 있어요. 클래스를 하나도 안 붙인 h1, p, ul이 모두 같은 크기의 글자가 되고 목록의 점도 사라져요. Tailwind가 브라우저마다 조금씩 다른 기본 모양을 먼저 지우기 때문이에요. 이 일을 Preflight라고 불러요. 그래서 제목을 크게 하려면 text-3xl처럼 클래스를 직접 붙여요. HTML과 CSS 2강에서 h1은 크기가 아니라 뜻으로 고른다고 했죠. Tailwind에서는 뜻은 태그로, 크기는 클래스로 정해요." + PRET + SHOT)


# =====================================================================================================================
# Part 2: reading class names
# =====================================================================================================================
P2 = "2. 클래스 이름 읽기"

# anatomy
o = [sec("anatomy")] + head(P2, "이름은 무엇과 얼마를 줄로 이어 적은 거예요", EYE)
rows = [
    ([("text", BL, "글자 색"), ("amber", OR, "색 이름"), ("900", PUR, "진하기")], "color: 진한 호박색"),
    ([("p", BL, "padding"), ("6", PUR, "6칸 = 24px")], "padding: 24px"),
    ([("mt", BL, "margin-top"), ("2", PUR, "2칸 = 8px")], "margin-top: 8px"),
    ([("rounded", BL, "모서리"), ("2xl", PUR, "크기 단계")], "border-radius: 16px"),
]
for r, (parts, css) in enumerate(rows):
    y = 230 + r * 180
    x = 96
    grp = f"an{r}"
    for k, (t, c, mean) in enumerate(parts):
        if k:
            o.append(p(f"position:absolute;left:{x}px;top:{y}px;font-family:{MONO};font-size:64px;font-weight:700;color:{GRAY}", "-", rise(1 + r) + DELAY(k * 120)))
            x += tw("-", 64)
        o.append(p(f"position:absolute;left:{x:.0f}px;top:{y}px;font-family:{MONO};font-size:64px;font-weight:700;color:{c}", e(t), rise(1 + r) + DELAY(k * 120)))
        x += tw(t, 64)
    mean_html = "&#160;&#160;·&#160;&#160;".join(f'<span style="color:{c}"><b style="font-family:{MONO}">{e(t)}</b> {e(mean)}</span>' for t, c, mean in parts)
    o.append(p(f"position:absolute;left:96px;top:{y + 94}px;font-size:24px;font-weight:700;white-space:nowrap", mean_html, rise(1 + r) + DELAY(300)))
    o.append(arrow(820, y + 46, 960, y + 46, GRAY, 1 + r, 4, 16))
    o.append(p(f"position:absolute;left:1000px;top:{y + 12}px;font-family:{MONO};font-size:40px;font-weight:700;color:{CSSC};white-space:nowrap", e(css), rise(1 + r) + DELAY(300)))
o.append(lbl(1000, 900, "한 칸은 4px이에요. 숫자에 4를 곱해요", PUR, 30, 5))
W("anatomy", o, "Tailwind 이름은 무엇을 바꾸는지와 얼마나 바꾸는지를 줄표로 이어 적은 모양이에요. text-amber-900은 글자 색을 호박색 900단계로, p-6은 padding을 6칸으로, mt-2는 위쪽 margin을 2칸으로 해요. 여백 숫자의 한 칸은 4px라서 p-6은 24px, mt-2는 8px이에요. rounded-2xl처럼 숫자 대신 sm, lg, 2xl 같은 크기 단계를 쓰는 이름도 있어요. 오른쪽은 그 이름이 만드는 CSS예요. HTML과 CSS 7강, 8강에서 배운 속성 이름이 그대로 보이죠. Tailwind 이름은 CSS 규칙 하나하나를 가리켜서, CSS를 알수록 이름이 빨리 읽혀요.", ("p2", "클래스 이름 읽기"))

# spacing
o = [sec("spacing")] + head(P2, "p는 안쪽, m은 바깥 여백이고 숫자 한 칸은 4px이에요", EYE)
es = ed("spacing", "src/App.tsx", 96, 200, 1110, fs=25)
o.append(es.html())
bs = BR(1240, 230, 584, "spacing", h_css=232)
o.append(bs.html())
for k, (cls_, pd) in enumerate([("p-2", "padding 8px"), ("p-6", "padding 24px"), ("px-10 py-2", "왼쪽·오른쪽 40px, 위·아래 8px")]):
    el_ = el("spacing", lambda x: x["text"] == cls_)
    x, y, w_, h_ = bs.rect(el_["rect"], 0)
    o.append(box(1 + k, x, y, w_, h_, PUR, 4, 4))
    o.append(lbl(1240, bs.top + bs.h + 30 + k * 50, f'{e(cls_)} → {pd}', PUR, 26, 1 + k, w=584))
tbl = [("p-1", "4px"), ("p-2", "8px"), ("p-4", "16px"), ("p-6", "24px"), ("p-10", "40px")]
o.append(lbl(96, es.top + es.h + 30, "pt 위, pb 아래, px 왼쪽·오른쪽, py 위·아래. m도 같아요(mt, mx)", SUB, 26, 4, w=900))
o.append(docref(96, es.top + es.h + 90, "padding", 4))
o.append(docref(460, es.top + es.h + 90, "margin", 4))
W("spacing", o, "여백부터 읽어요. p는 padding, 안쪽 여백이고 m은 margin, 바깥 여백이에요. HTML과 CSS 8강의 박스 모델 그대로예요. 뒤의 숫자는 칸 수이고 한 칸은 4px이에요. p-2는 8px, p-6은 24px이에요. 방향은 글자 하나를 더 붙여요. t는 위, b는 아래, x는 왼쪽과 오른쪽, y는 위와 아래예요. 그래서 px-10 py-2는 왼쪽과 오른쪽 40px, 위와 아래 8px이에요. HTML과 CSS 8강에서 padding: 8px 40px라고 적었던 것과 같아요. 오른쪽 숫자는 브라우저에서 getComputedStyle로 실제로 읽은 값이에요. 기억이 안 나면 아래 칸처럼 공식 문서에서 padding이나 margin을 검색해요." + PRET + SHOT)

# center: max-w-sm + mx-auto
o = [sec("center")] + head(P2, "max-w-sm과 mx-auto로 카드를 가운데 놓아요", EYE)
b3 = BR(96, 250, 820, "card3", h_css=250)
b4 = BR(1004, 250, 820, "card4", h_css=250, attrs=rise(2))
o.append(sat_label(96, 212, "rounded-2xl border ... p-6 shadow-md", GRAY))
o.append(p(f"position:absolute;left:1004px;top:208px;font-family:{MONO};font-size:24px;font-weight:700;color:{GR};white-space:nowrap", "+ mx-auto max-w-sm", rise(2)))
o.append(b3.html())
o.append(b4.html())
c3 = by_cls("card3", "rounded-2xl")
c4 = by_cls("card4", "rounded-2xl")
x, y, w_, h_ = b3.rect(c3["rect"], 0)
o.append(f'<svg{fade(1)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><g stroke="{OR}" stroke-width="3" fill="none"><path d="M{x:.0f},{y + h_ + 24:.0f} L{x + w_:.0f},{y + h_ + 24:.0f}"/><path d="M{x:.0f},{y + h_ + 12:.0f} L{x:.0f},{y + h_ + 36:.0f} M{x + w_:.0f},{y + h_ + 12:.0f} L{x + w_:.0f},{y + h_ + 36:.0f}"/></g></svg>')
o.append(lbl(x + w_ / 2 - 120, y + h_ + 40, f"창 너비만큼 {c3['rect'][2]:.0f}px", OR, 26, 1))
x, y, w_, h_ = b4.rect(c4["rect"], 0)
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"><g stroke="{GR}" stroke-width="3" fill="none"><path d="M{x:.0f},{y + h_ + 24:.0f} L{x + w_:.0f},{y + h_ + 24:.0f}"/><path d="M{x:.0f},{y + h_ + 12:.0f} L{x:.0f},{y + h_ + 36:.0f} M{x + w_:.0f},{y + h_ + 12:.0f} L{x + w_:.0f},{y + h_ + 36:.0f}"/></g></svg>')
o.append(lbl(x + w_ / 2 - 150, y + h_ + 40, f"max-w-sm: 최대 {c4['rect'][2]:.0f}px", GR, 26, 3))
o.append(lbl(1004, 790, "mx-auto: 왼쪽과 오른쪽 margin을 똑같이 나눠요", GR, 28, 4, w=820))
o.append(lbl(1004, 846, "HTML과 CSS 8강의 max-width와 margin: 0 auto와 같아요", SUB, 26, 4, w=820))
o.append(docref(96, 790, "max-width", 4))
W("center", o, "카드를 가운데 놓는 법이에요. 왼쪽 카드는 창 너비를 다 차지해요. 오른쪽은 mx-auto와 max-w-sm을 더했어요. max-w-sm은 최대 너비를 384px로 막고, mx-auto는 왼쪽과 오른쪽 margin을 자동으로 똑같이 나눠서 카드를 가운데로 보내요. HTML과 CSS 8강에서 max-width를 주고 margin: 0 auto로 가운데 놓은 것과 같은 일이에요. HTML과 CSS 8강처럼 너비가 정해져 있어야 가운데로 가요. 너비 숫자는 브라우저에서 실제로 잰 값이에요." + SHOT)

# colors
o = [sec("colors")] + head(P2, "색은 이름과 50~950 진하기로 골라요", EYE)
bc = BR(96, 210, 640, "colors", h_css=488)
o.append(bc.html())
o.append(arrow(800, 290, 800, 760, OR, 1, 5, 18, wipe=True))
o.append(lbl(830, 270, "50 연하게", OR, 28, 1))
o.append(lbl(830, 730, "950 진하게", OR, 28, 1))
pre = [("bg-amber-50", "배경 색", "bg-"), ("text-amber-900", "글자 색", "text-"), ("border-amber-200", "테두리 색", "border-")]
for k, (c, m, pf) in enumerate(pre):
    y = 290 + k * 120
    o.append(twc(c, 34, x=1110, y=y, attrs=rise(2) + DELAY(k * 90)))
    o.append(lbl(1560, y + 8, m, INK, 30, 2, attrs=DELAY(k * 90 + 120)))
o.append(lbl(1110, 660, "앞의 bg-, text-, border-가 어디에 칠할지 정해요", SUB, 28, 3, w=720))
o.append(lbl(1110, 720, "색 이름: red, orange, amber, green, blue, gray …", SUB, 28, 3, w=720))
o.append(docref(1110, 800, "color", 4))
W("colors", o, "색은 색 이름과 진하기 숫자로 골라요. 왼쪽은 amber, 호박색을 50부터 950까지 실제로 칠해 본 화면이에요. 숫자가 작을수록 연하고 클수록 진해요. 앞에 붙는 말이 어디에 칠할지 정해요. bg-는 배경, text-는 글자, border-는 테두리예요. 그래서 우리 카드의 배경 bg-amber-50, 글자 text-amber-900, 테두리 border-amber-200이 모두 같은 호박색 집안이에요. red, green, blue, gray 같은 다른 색도 같은 단계로 있어요. 어떤 색이 있는지는 공식 문서에서 color를 검색해서 보는 게 빨라요." + PRET + SHOT)

# text
o = [sec("text")] + head(P2, "글자 크기는 sm부터 9xl까지 단계로 골라요", EYE)
et = ed("text", "src/App.tsx", 96, 200, 1090, fs=20)
o.append(et.html())
btx = BR(1220, 230, 604, "text", h_css=228)
o.append(btx.html())
for k, cls_ in enumerate(["text-sm", "text-base", "text-xl", "text-3xl"]):
    el_ = el("text", lambda x, c=cls_: x["cls"] == c)
    o.append(lbl(1220 + (k % 2) * 300, btx.top + btx.h + 30 + (k // 2) * 50, f"{cls_} {el_['fs']}", BL, 28, 1))
o.append(lbl(1220, btx.top + btx.h + 150, "font-bold 굵게, text-center 가운데", GR, 28, 2))
o.append(lbl(1220, btx.top + btx.h + 200, "text-는 크기와 색에 같이 써요", SUB, 26, 3))
o.append(docref(96, et.top + et.h + 40, "font-size", 4))
o.append(docref(520, et.top + et.h + 40, "font-weight", 4))
W("text", o, "글자 크기는 숫자 대신 단계 이름으로 골라요. text-sm은 14px, text-base는 16px, text-xl은 20px, text-3xl은 30px이에요. 오른쪽 숫자는 브라우저에서 실제로 잰 글자 크기예요. 굵기는 font-bold, 가운데 맞춤은 text-center예요. text-로 시작하는 이름이 크기에도 색에도 쓰여서 처음엔 헷갈려요. 뒤가 sm, xl처럼 크기 단계면 크기, amber-700처럼 색 이름이면 색이에요. 한 태그에 text-3xl과 text-amber-700을 같이 붙여도 돼요." + PRET + SHOT)

# box
o = [sec("box")] + head(P2, "테두리, 둥근 모서리, 그림자도 이름 하나씩이에요", EYE)
bb = BR(96, 220, 860, "box", h_css=324)
o.append(bb.html())
bx = [("bg-white p-4", "흰 배경, 안쪽 여백 16px"), ("border", "1px 실선 테두리. 색은 border-amber-300"), ("rounded-2xl", "모서리를 16px 둥글게"), ("shadow-md", "아래로 그림자")]
for k, (cls_, m) in enumerate(bx):
    el_ = el("box", lambda x, c=cls_: x["text"].strip() == c)
    x, y, w_, h_ = bb.rect(el_["rect"], 0)
    o.append(tag(1000, y + h_ / 2, f'<span style="font-family:{MONO};color:{TW}">{e(cls_)}</span>&#160;&#160;{e(m)}', INK, 1 + k, 28))
o.append(lbl(1000, 840, "HTML과 CSS 8강에서 border: 1px solid, border-radius로 적던 것과 같아요", SUB, 26, 5, w=820))
o.append(docref(96, 860, "border-radius", 5))
o.append(docref(580, 860, "box-shadow", 5))
W("box", o, "카드 모양을 내는 이름 세 가지예요. border는 1px 실선 테두리를 그려요. 색은 border-amber-300처럼 따로 붙여요. rounded-2xl은 모서리를 16px 둥글게 하고, rounded-full은 동그랗게 해요. shadow-md는 카드 아래에 그림자를 깔아요. HTML과 CSS 8강에서 border: 1px solid, border-radius: 16px처럼 적던 것과 같은 규칙이에요. 그림자는 HTML과 CSS 8강에서 안 배웠지만 이름 하나로 붙일 수 있어요." + PRET + SHOT)

# hover
o = [sec("hover")] + head(P2, "hover:를 앞에 붙이면 마우스를 올렸을 때만 바뀌어요", EYE)
eh = ed("hover", "src/App.tsx", 96, 200, 1728, fs=22, a=2, b=8)
o.append(eh.html())
hl_ = find_line("hover", "src/App.tsx", "hover:") - 2
o.append(ctint(1, eh, hl_, "hover:bg-amber-100", GR, 0.34))
bh0 = BR(96, 580, 600, "hover", h_css=210)
bh1 = BR(760, 580, 600, "hover", h_css=210, hover=True, attrs=rise(2))
o.append(bh0.html())
o.append(bh1.html())
o.append(sat_label(96, 544, "마우스가 밖에 있을 때", GRAY))
o.append(sat_label(760, 544, "카드 위에 올렸을 때", GR, rise(2)))
ch = by_cls("hover", "rounded-2xl")
cx_, cy_, cw_, chh = bh1.rect(ch["rect"], 0)
o.append(cursor(2, cx_ + cw_ * 0.8, cy_ + chh * 0.6, click=False))
o.append(lbl(1420, 680, "hover:bg-amber-100", GR, 30, 3))
o.append(lbl(1420, 730, f"올렸을 때만 배경이 amber-100", INK, 28, 3, w=420))
o.append(lbl(1420, 780, "치우면 bg-white로 돌아가요", SUB, 26, 3, w=420))
o.append(docref(1420, 850, "hover", 4))
o.append(why("CSS 파일에 :hover 규칙을 따로 쓰지 않고 그 태그 옆에 바로 적어요", 4))
W("hover", o, "앞에 hover:를 붙인 이름은 마우스를 올렸을 때만 적용돼요. 카드의 className 끝에 hover:bg-amber-100을 더했어요. 마우스가 밖에 있으면 bg-white 그대로 흰 카드이고, 카드 위에 올리면 연한 호박색으로 바뀌어요. 치우면 다시 흰색이에요. CSS 파일이었다면 :hover 규칙을 따로 적어야 하는 일을 태그 옆에 한 단어로 적어요. 오른쪽 화면은 Chromium에서 실제로 마우스를 카드 위에 올리고 찍었어요." + PRET + SHOT)

# =====================================================================================================================
# Part 3: look it up instead of memorizing
# =====================================================================================================================
P3 = "3. 찾아 쓰는 습관"


def panel(x, y, w, h, url, inner, attrs=""):
    """A drawn browser window for a site we cannot screenshot here (docs, cheatsheet, Play)."""
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
            + f'</div><div style="position:absolute;left:0;top:{BAR}px;width:{w}px;height:{h - BAR}px">{inner}</div></div>')


def ab(x, y, w, h, style, text="", attrs=""):
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;{style}">{text}</div>'


# tools
o = [sec("tools")] + head(P3, "클래스 이름은 외우지 않고 찾아 써요", EYE)
PW, PH, PY = 540, 540, 200
docs_in = (ab(28, 26, 484, 56, f"border-radius:28px;border:2px solid {TW};display:flex;align-items:center;padding-left:22px;font-family:{MONO};font-size:24px;color:{INK}", "padding")
           + ab(28, 110, 484, 34, f"font-size:24px;font-weight:900;color:{INK}", "padding")
           + "".join(ab(28, 156 + k * 78, 484, 74, f"display:flex;flex-direction:column;justify-content:center;gap:4px;padding:0 16px;border-bottom:1px solid {LINE};font-family:{MONO};color:{INK}",
                        p(f"font-size:22px;color:{TW};font-weight:700;white-space:nowrap", e(c)) + p("font-size:18px;white-space:nowrap", e(v))) for k, (c, v) in enumerate([("p-<number>", "padding: calc(var(--spacing) * <number>);"), ("p-px", "padding: 1px;")]))
           + ab(28, 324, 484, 66, f"border-left:6px solid {OR};padding-left:16px;display:flex;align-items:center;font-size:21px;font-weight:700;color:{OR};white-space:nowrap", e("<number> 자리에 6을 넣으면 4px × 6 = 24px")))
cheat_in = "".join(ab(28 + (k % 3) * 164, 26 + (k // 3) * 120, 150, 106, f"border-radius:10px;background:#F1F5F9;padding:12px 14px;font-size:20px;font-weight:700;color:{INK}",
                      t + f'<div style="margin-top:8px;height:8px;width:90px;border-radius:4px;background:#CBD5E1"></div><div style="margin-top:8px;height:8px;width:70px;border-radius:4px;background:#CBD5E1"></div>')
                   for k, t in enumerate(["여백", "크기", "글자", "색", "테두리", "그림자", "배치", "효과", "상태"]))
PLAY_CODE = ('<span style="color:#569CD6">&lt;div</span>\n  <span style="color:#9CDCFE">class</span>=<span style="color:#CE9178">"rounded-2xl\n  bg-white p-6\n  shadow-md"</span><span style="color:#569CD6">&gt;</span>\n  아메리카노\n<span style="color:#569CD6">&lt;/div&gt;</span>')
play_in = (ab(0, 0, 270, PH - 90 - BAR, f"background:#1F1F1F;padding:22px;font-family:{MONO};font-size:19px;line-height:1.6;color:#D4D4D4;white-space:pre", PLAY_CODE)
           + ab(270, 0, 270, PH - 90 - BAR, "background:#F1F5F9")
           + ab(290, 40, 230, 80, f"border-radius:16px;background:#FFFFFF;box-shadow:0 4px 10px rgba(0,0,0,0.12);padding:24px;font-size:20px;color:{INK}", "아메리카노"))
tools_ = [("공식 문서", "tailwindcss.com/docs", docs_in, "검색창에 CSS 속성 이름을 쳐요"),
          ("치트시트", "creative-tim.com/…/cheatsheet", cheat_in, "한 화면에 이름을 모아 봐요"),
          ("Tailwind Play", "play.tailwindcss.com", play_in, "설치 없이 붙여 보고 바로 봐요")]
for k, (t, url, inner, m) in enumerate(tools_):
    x = 96 + k * 594
    o.append(f'<div{rise(1)}{DELAY(k * 120)}>' + p(f"position:absolute;left:{x}px;top:{PY}px;font-size:34px;font-weight:900;color:{TW}", f"{k + 1}. {t}")
             + panel(x, PY + 60, PW, PH - 90, url, inner) + p(f"position:absolute;left:{x}px;top:{PY + PH - 14}px;font-size:26px;font-weight:700;color:{SUB}", m) + '</div>')
o.append(f'<div id="tip"{fade(2)} style="position:absolute;left:96px;top:800px;width:1728px;height:170px;box-sizing:border-box;border-left:8px solid {TW};background:#FFFFFF;border-radius:0 16px 16px 0;padding:30px 40px">'
         + p(f"font-size:32px;font-weight:700;line-height:1.5;color:{INK}", "Tailwind는 내가 아는 클래스만큼 쓸 수 있어요.<br>외우지 말고 많이 찾아보고 직접 조합해 보면서 손에 익혀요.")
         + p(f"position:absolute;right:40px;bottom:24px;font-size:24px;color:{SUB}", "수업에서 강사님이 한 말") + '</div>')
o.append(shine(3, "tip"))
W("tools", o, "클래스 이름은 외우는 게 아니라 찾아 쓰는 거예요. 수업에서 강사님이 세 곳을 알려 줬어요. 첫째는 공식 문서 tailwindcss.com/docs예요. 검색창에 padding이나 font-weight처럼 CSS 속성 이름을 치면 그 속성의 클래스 이름과 값이 표로 나와요. 표 첫 줄에는 p-6이 아니라 p-<number>라고 적혀 있어요. <number> 자리에 우리가 숫자를 넣어요. --spacing은 한 칸, 4px이에요. 6을 넣으면 4px 곱하기 6이라 24px이에요. 둘째는 치트시트예요. 주소가 creative-tim.com/twcomponents/cheatsheet로 옮겨졌어요. 이름을 한 화면에 모아 둬서 어떤 게 있는지 훑어볼 때 좋아요. 유료 상품 안내가 먼저 보이고 v4에서 바뀐 옛 이름도 남아 있으니, 쓸 이름은 공식 문서에서 한 번 더 확인해요. 셋째는 Tailwind Play, play.tailwindcss.com이에요. 설치 없이 브라우저에서 클래스를 붙여 보고 결과를 바로 봐요. 이 덱의 클래스 장마다 '문서에서 찾기' 칸에 검색할 낱말을 적어 뒀어요. 세 화면은 사이트 모양을 간단히 그린 그림이라 실제 화면과 달라요. 공식 문서 표의 두 줄은 2026년 12월 22일에 본 글 그대로예요.", ("p3", "찾아 쓰는 습관"))

# lookup: four steps to make the price bold
o = [sec("lookup")] + head(P3, "가격을 굵게 하고 싶을 때 문서에서 찾는 네 단계", EYE)
steps = [("무엇을 바꿀지 CSS 말로 바꿔요", "굵게 → font-weight"), ("문서 검색창에 쳐요", "font-weight"), ("표에서 이름을 골라요", "font-bold = 700"), ("className에 붙이고 저장해요", "font-bold")]
for k, (t, sub) in enumerate(steps):
    y = 220 + k * 130
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:96px;top:{y}px;width:640px;height:110px">'
             + p(f"position:absolute;left:0;top:0;font-size:56px;font-weight:900;color:{TW}", str(k + 1))
             + p(f"position:absolute;left:70px;top:6px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", t)
             + p(f"position:absolute;left:70px;top:56px;font-family:{MONO};font-size:26px;color:{SUB};white-space:nowrap", e(sub)) + '</div>')
rows_ = [("font-normal", "400"), ("font-medium", "500"), ("font-semibold", "600"), ("font-bold", "700")]
ti = ab(28, 20, 444, 42, f"font-size:26px;font-weight:900;color:{INK}", "font-weight") + "".join(
    ab(28, 76 + k * 54, 504, 48, f"display:flex;justify-content:space-between;align-items:center;padding:0 16px;border-bottom:1px solid {LINE};font-family:{MONO};font-size:24px;color:{INK}",
       f'<span style="color:{TW};font-weight:700">{c}</span><span>font-weight: {v}</span>') for k, (c, v) in enumerate(rows_))
o.append(panel(620, 220, 560, 380, "tailwindcss.com/docs/font-weight", ti, rise(2)))
o.append(spot(3, 620 + 28, 220 + BAR + 76 + 3 * 54, 504, 48, pad=8))
o.append(spot_off(4))
bbd = BR(1240, 220, 584, "bold", h_css=230, attrs=rise(4))
o.append(bbd.html())
pr = by_text("bold", "4500원")
x, y, w_, h_ = bbd.rect(pr["rect"], 6)
o.append(ring(5, x, y, tw("4500원", 18) * bbd.s + 12, h_, GR))
eb = ed("bold", "src/App.tsx", 96, 740, 1728, fs=28, a=4, b=6)
o.append(eb.html())
o.append(ctint(4, eb, 1, "font-bold", GR, 0.40))
W("lookup", o, "가격 4500원을 굵게 하고 싶다고 해 봐요. 이름이 기억나지 않으면 이 네 단계로 찾아요. 첫째, 하고 싶은 일을 CSS 말로 바꿔요. 굵게는 HTML과 CSS 7강에서 배운 font-weight예요. 둘째, 공식 문서 검색창에 font-weight를 쳐요. 셋째, 나온 표에서 font-bold가 font-weight 700이라는 걸 보고 골라요. 넷째, 가격 p 태그의 className에 font-bold를 붙이고 저장해요. 오른쪽 화면처럼 가격이 굵어져요. HTML과 CSS 7강, 8강에서 CSS 속성 이름을 배워 둔 덕분에 검색할 낱말을 알 수 있어요. 문서 표는 간단히 그린 그림이에요." + PRET + SHOT)

# play: try in Play, then copy with className
o = [sec("play")] + head(P3, "Play에서 조합해 보고 옮길 때는 className으로 바꿔요", EYE)
PLAY_BIG = (ab(0, 0, 420, 324, f"background:#1F1F1F;padding:24px;font-family:{MONO};font-size:24px;line-height:1.6;color:#D4D4D4;white-space:pre", PLAY_CODE)
            + ab(420, 0, 440, 324, "background:#F1F5F9") + ab(452, 40, 376, 84, f"border-radius:16px;background:#FFFFFF;box-shadow:0 4px 10px rgba(0,0,0,0.12);padding:26px;font-size:22px;color:{INK}", "아메리카노"))
o.append(sat_label(96, 192, "Tailwind Play (HTML이라 class)", GRAY))
o.append(panel(96, 230, 860, 380, "play.tailwindcss.com", PLAY_BIG))
CL = 96 + 24 + tw('  ', 24)
o.append(underline(1, CL, CL + tw("class", 24), 230 + BAR + 24 + 24 * 1.6 * 2 - 4, RED, 4))
bpl = BR(1040, 230, 784, "play", h_css=110, attrs=rise(3))
o.append(sat_label(1040, 192, "옮겨서 실행한 my-cafe 화면", GR, rise(3)))
o.append(bpl.html())
o.append(lbl(1040, bpl.top + bpl.h + 26, "같은 모양이 나와요", GR, 28, 3))
epl = ed("play", "src/App.tsx", 96, 700, 1728, fs=24, a=2, b=5)
o.append(arrow(400, 620, 400, 690, GR, 2, 5, 18, wipe=True))
o.append(epl.html())
o.append(sat_label(1300, 662, "my-cafe의 App.tsx (JSX라 className)", TSX, rise(2)))
o.append(epl.ringw(2, 1, epl.lines[1][:epl.lines[1].index("className")], "className", GR))
o.append(lbl(1040, 556, "Play와 문서의 예제는 HTML이라 class라고 적혀 있어요", INK, 28, 4, w=784))
o.append(lbl(1040, 600, "따옴표 안의 이름만 복사해서 className에 넣어요", SUB, 26, 4, w=784))
o.append(why("화면이 바로 보이는 곳에서 조합을 정해 두면 프로젝트 파일을 여러 번 고치지 않아도 돼요", 5))
W("play", o, "Tailwind Play는 브라우저에서 바로 클래스를 붙여 보는 연습장이에요. 왼쪽에 HTML을 적으면 오른쪽에 화면이 바로 나와요. 카드 모양을 Play에서 이리저리 조합해 보고 마음에 들면 프로젝트로 옮겨요. 이때 하나만 조심해요. Play와 공식 문서의 예제는 HTML이라서 class라고 적혀 있어요. React의 App.tsx에서는 className이라고 적어야 해요. 그래서 따옴표 안의 이름만 복사해서 className 안에 넣어요. class를 그대로 붙였을 때 생기는 일은 5파트에서 봐요. Play 화면은 간단히 그린 그림이고, 오른쪽 아래는 옮긴 코드를 실제로 실행한 화면이에요." + PRET + SHOT)

# =====================================================================================================================
# Part 4: compare with the CSS file
# =====================================================================================================================
P4 = "4. CSS 파일과 비교"

o = [sec("compare")] + head(P4, "App.css의 .card 규칙이 클래스 이름 하나하나로 바뀌었어요", EYE)
CA = find_line("plaincss", "src/App.css", ".card {")
ecc = ed("plaincss", "src/App.css", 96, 220, 900, fs=36, a=CA, b=CA + 8)
o.append(ecc.html())
pairs = [(1, "max-w-sm", BL), (2, "mx-auto mt-6", OR), (3, "p-6", PUR), (4, "border border-amber-200", GR), (5, "rounded-2xl", MAG), (6, "bg-white", SLATE)]
for k, (i, c, col) in enumerate(pairs):
    y = 230 + k * 116
    o.append(tint(1 + k, ecc.left + ecc.gut - 6, ecc.ly(i) + 2, ecc.w - ecc.gut - 10, ecc.fs * ecc.lh - 4, col, 0.26, 6))
    o.append(twc(c, 34, col, "#FFFFFF", rise(1 + k), x=1180, y=y))
    o.append(link(1 + k, ecc.end(i) + 16, ecc.cy(i), 1168, y + 32, col, 3))
o.append(lbl(1180, 940, "shadow-md는 CSS 쪽에 없던 그림자예요", SUB, 26, 7, w=700))
W("compare", o, "HTML과 CSS 7강, 8강에서 배운 CSS와 나란히 놓아 봐요. 왼쪽은 처음 장에서 본 App.css의 .card 규칙이고, 오른쪽은 같은 카드에 붙인 Tailwind 이름이에요. max-width 384px은 max-w-sm, margin 24px auto 0은 위쪽 24px과 가운데 맞춤이라 mt-6과 mx-auto, padding 24px은 p-6, 1px 테두리와 색은 border와 border-amber-200, 16px 둥근 모서리는 rounded-2xl, 흰 배경은 bg-white예요. 줄마다 짝이 있어요. Tailwind는 CSS를 대신 써 주는 게 아니라 CSS 규칙에 이름을 붙여 둔 거라서 CSS를 알면 이름도 금방 읽혀요.", ("p4", "CSS 파일과 비교"))

# procon
o = [sec("procon")] + head(P4, "어느 쪽이 편한지는 상황마다 달라요", EYE)
cols_ = [(560, "CSS 파일 (HTML과 CSS 7강, 8강)", CSSC), (1200, "Tailwind", TW)]
rws = [("이름 짓기", "card, card-price처럼 직접 지어요", "지을 필요 없어요"),
       ("고치는 곳", "App.tsx와 App.css 두 파일", "App.tsx의 className 한 곳"),
       ("코드 모양", "태그는 짧고 규칙은 따로 길어요", "태그마다 className이 길어요"),
       ("같은 모양 여러 번", "이름 하나를 여러 태그에 붙여요", "긴 className을 여러 번 복사해요")]
for x, t, c in cols_:
    o.append(p(f"position:absolute;left:{x}px;top:220px;font-size:34px;font-weight:900;color:{c}", t, rise(1)))
for k, (r, a_, b_) in enumerate(rws):
    y = 300 + k * 150
    last = k == len(rws) - 1
    o.append(f'<div id="pc{k}"{rise(2 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;border-bottom:2px solid {LINE}">'
             + p(f"position:absolute;left:0;top:36px;font-size:30px;font-weight:900;color:{INK}", r)
             + p(f"position:absolute;left:464px;top:36px;width:600px;font-size:28px;color:{INK if not last else SUB}", a_)
             + p(f"position:absolute;left:1104px;top:36px;width:620px;font-size:28px;font-weight:{900 if last else 400};color:{RED if last else INK}", b_) + '</div>')
o.append(pulse(6, "pc3"))
o.append(lbl(96, 920, "카드가 세 장이면 같은 className을 세 번 적어요. 6강과 7강에서 컴포넌트로 풀어요", TW, 30, 6, w=1728))
W("procon", o, "두 방법을 표로 견줘 봐요. CSS 파일은 이름을 직접 짓고 두 파일을 오가지만, 같은 모양을 여러 태그에 붙일 때는 이름 하나만 붙이면 돼요. Tailwind는 이름을 짓지 않고 한 파일에서 고치지만, className이 길어지고 같은 모양을 여러 번 쓰면 긴 이름을 그대로 복사해야 해요. 마지막 줄이 Tailwind의 약점이에요. 6파트 끝에서 메뉴 카드 세 장을 만들면 이 복사가 실제로 생겨요. 다음 6강에서 컴포넌트로 이 문제를 풀어요.")

# =====================================================================================================================
# Part 5: errors and pitfalls
# =====================================================================================================================
P5 = "5. 자주 하는 실수"

# eclass
o = [sec("eclass")] + head(P5, "class라고 적어도 화면은 나오지만 빨간 경고가 떠요", EYE)
ecl = ed("classattr", "src/App.tsx", 96, 200, 1100, fs=24)
o.append(ecl.html())
o.append(ecl.ringw(1, 1, ecl.lines[1][:ecl.lines[1].index("class=")], "class", RED))
bcl = BR(1264, 200, 560, "classattr", h_css=100)
o.append(bcl.html())
o.append(lbl(1264, bcl.top + bcl.h + 20, "화면은 그대로 나와요", GR, 26))
con = Con(96, 520, 1100, [("error", "Invalid DOM property `class`. Did you mean `className`?", "")], fs=24, attrs=rise(2), prompt=False)
o.append(sat_label(96, 482, "브라우저 F12 Console", GRAY, rise(2)))
o.append(con.html())
tsc = RES["scenes"]["classattr"]["tsc"].strip("\n").split("\n")
tlines = ["src/App.tsx:2:14 - error TS2322: Type '{ class: string; … }' …", "  Property 'class' does not exist on type '…'. Did you mean 'className'?"]
th3, t3 = term(96, 700, 1100, tlines, fs=22, cmd="npx tsc -b", prompt="my-cafe %", attrs=rise(3))
o.append(sat_label(96, 662, "VS Code 터미널", GRAY, rise(3)))
o.append(t3)
o.append(lbl(1264, 520, "고치는 법", INK, 30, 4))
o.append(lbl(1264, 570, "class → className", GR, 32, 4))
o.append(lbl(1264, 640, "VS Code도 class에 빨간 물결 밑줄을 그어 줘요", SUB, 26, 4, w=560))
W("eclass", o, "HTML 습관대로 class라고 적으면 어떻게 될까요. 화면은 그대로 나와서 맞은 줄 알기 쉬워요. 하지만 F12 Console에는 Invalid DOM property class, className을 쓰려던 거냐는 빨간 경고가 떠요. 타입스크립트 검사도 class라는 속성은 없다며 오류를 내요. 터미널 두 줄은 실제 출력을 줄여 옮겼어요. 실제 문장 끝에도 Did you mean 'className'?이 있어요. Play나 문서에서 복사한 코드에서 자주 생기니 붙여 넣은 뒤 class를 className으로 바꿔요." + PRET + SHOT, ("p5", "자주 하는 실수"))

# eimport
o = [sec("eimport")] + head(P5, "@import나 플러그인이 빠지면 오류 없이 모양만 안 나와요", EYE)
cases = [("noimport", "src/index.css", "index.css가 비었어요", "@import \"tailwindcss\"; 빠짐"), ("noplugin", "vite.config.ts", "plugins에 tailwindcss()가 없어요", "plugins: [react()]")]
for k, (sc_, f_, t_, m_) in enumerate(cases):
    x = 96 + k * 884
    o.append(lbl(x, 210, t_, RED, 30, 1 + k))
    lines = files(sc_)[f_].rstrip("\n").split("\n") if files(sc_)[f_].strip() else [""]
    if f_ == "vite.config.ts":
        lines = lines[4:7]
    ek = Ed(x, 270, 844, lines, fname=f_.split("/")[-1], fs=26, start=5 if f_ == "vite.config.ts" else 1, attrs=rise(1 + k))
    o.append(ek.html())
    bk = BR(x, 270 + ek.h + 30, 844, sc_, h_css=110, attrs=rise(1 + k))
    o.append(bk.html())
    h1_ = SC[sc_]["info"]["els"][0]
    o.append(lbl(x, bk.top + bk.h + 24, f"글자 {h1_['fs']}, 검정, 색 없음", SUB, 26, 1 + k))
o.append(lbl(96, 860, "터미널과 Console 모두 조용해요. 클래스가 하나도 안 먹으면 이 두 곳부터 봐요", INK, 30, 3, w=1728))
W("eimport", o, "Tailwind 이름을 붙였는데 모양이 하나도 안 나올 때가 있어요. 왼쪽은 index.css에 @import 줄이 빠진 경우예요. Tailwind 규칙을 아무것도 안 불러와서 h1이 브라우저 기본 모양인 32px 검정 글자로 나와요. 오른쪽은 vite.config.ts의 plugins에 tailwindcss()가 빠진 경우예요. @import 줄은 있어서 기본 모양 지우기는 되지만 클래스 규칙이 만들어지지 않아 16px 검정 글자예요. 두 경우 모두 오류 메시지가 없어요. 클래스가 하나도 안 먹으면 이 두 파일을 먼저 확인해요. 글자 크기는 브라우저에서 실제로 잰 값이에요." + PRET + SHOT)

# etypo
o = [sec("etypo")] + head(P5, "이름을 틀리게 적으면 오류 없이 그냥 무시돼요", EYE)
ety = ed("typo", "src/App.tsx", 96, 200, 1300, fs=28)
o.append(ety.html())
o.append(ety.ringw(1, 1, ety.lines[1][:ety.lines[1].index("text-ambr")], "text-ambr-900", RED))
bty = BR(96, 580, 640, "typo", h_css=100, attrs=rise(1))
bfx = BR(800, 580, 640, "first", h_css=100, attrs=rise(3))
o.append(sat_label(96, 542, "text-ambr-900", RED, rise(1)))
o.append(sat_label(800, 542, "text-amber-900", GR, rise(3)))
o.append(bty.html())
o.append(bfx.html())
o.append(p(f"position:absolute;left:1460px;top:220px;font-family:{MONO};font-size:44px;font-weight:700;color:{INK}", 'text-amb<span style="color:#FFFFFF;background:' + GR + ';border-radius:6px;padding:0 4px">e</span>r-900', MARK(2)))
o.append(lbl(1460, 300, "e 하나가 빠졌어요", INK, 28, 2, w=364))
o.append(lbl(96, 830, "터미널도 Console도 조용해요. 모양 하나만 안 나오면 철자부터 문서와 맞춰 봐요", INK, 30, 4, w=1728))
o.append(docref(96, 900, "color", 4))
W("etypo", o, "이름을 하나 틀리게 적은 경우예요. text-amber-900을 text-ambr-900이라고 적었어요. Tailwind는 모르는 이름을 그냥 건너뛰어서 글자가 검정으로 나와요. HTML과 CSS 7강에서 CSS 속성 철자를 틀렸을 때 조용히 건너뛰던 것과 같아요. 오류 메시지가 없으니 모양 하나만 안 나오면 철자부터 문서와 맞춰 봐요. 크기 text-3xl과 굵기 font-bold는 제대로 나왔어요." + PRET + SHOT)

# etwice
o = [sec("etwice")] + head(P5, "같은 속성 이름을 둘 붙이면 적은 순서로 정해지지 않아요", EYE)
etw = ed("twice", "src/App.tsx", 96, 210, 1060, fs=26)
o.append(etw.html())
for i_ in (3, 4):
    l_ = etw.lines[i_]
    k1 = l_.index("p-10")
    o.append(tint(1, etw.cx(i_, l_[:k1]) - 3, etw.ly(i_) + 3, tw("p-10", etw.fs) + 6, etw.fs * etw.lh - 6, RED, 0.34, 5))
    k2 = l_.index("p-2")
    o.append(tint(1, etw.cx(i_, l_[:k2]) - 3, etw.ly(i_) + 3, tw("p-2", etw.fs) + 6, etw.fs * etw.lh - 6, RED, 0.34, 5))
btw = BR(1220, 230, 604, "twice", h_css=250, attrs=rise(2))
o.append(btw.html())
for k, t_ in enumerate(["p-10 p-2", "p-2 p-10"]):
    el_ = el("twice", lambda x, t=t_: x["text"] == t)
    x, y, w_, h_ = btw.rect(el_["rect"], 0)
    o.append(lbl(1220, btw.top + btw.h + 24 + k * 50, f"{t_} → padding {el_['pad']}", RED, 28, 3))
o.append(lbl(96, 780, "둘 다 40px이에요. 뒤에 적은 이름이 이기는 게 아니에요", INK, 30, 3, w=1000))
o.append(lbl(96, 840, "padding 이름은 하나만 남겨요", GR, 30, 4, w=1000))
W("etwice", o, "HTML과 CSS 7강에서는 나중에 적은 규칙이 이긴다고 배웠어요. 그래서 className에 p-10과 p-2를 같이 적고 뒤의 것이 이기길 기대하기 쉬워요. 실제로 두 순서로 적어 보니 둘 다 padding이 40px이에요. className 안의 순서가 아니라 Tailwind가 만든 CSS 파일 안의 순서로 정해지기 때문이에요. 이 순서는 우리가 정할 수 없어요. 같은 속성을 바꾸는 이름은 하나만 남겨요. 40px은 브라우저에서 실제로 잰 값이에요." + PRET + SHOT)

# edynamic
o = [sec("edynamic")] + head(P5, "이름을 변수로 조각내 만들면 CSS가 안 만들어져요", EYE)
edy = ed("dynamic", "src/App.tsx", 96, 230, 860, fs=19, a=0, b=7)
edf = ed("dynamicfix", "src/App.tsx", 964, 230, 860, fs=19, a=0, b=7, attrs=rise(3))
o.append(sat_label(96, 192, "조각낸 이름", RED))
o.append(sat_label(964, 192, "이름을 통째로 적기", GR, rise(3)))
o.append(edy.html())
o.append(edf.html())
li = find_line("dynamic", "src/App.tsx", "bg-$")
o.append(edy.ringw(1, li, edy.lines[li][:edy.lines[li].index("bg-${color}-500")], "bg-${color}-500", RED))
o.append(edf.ringw(4, 0, edf.lines[0][:edf.lines[0].index('"bg-red-500"')], '"bg-red-500"', GR))
bdy = BR(96, 560, 860, "dynamic", h_css=90, attrs=rise(2))
bdf = BR(964, 560, 860, "dynamicfix", h_css=90, attrs=rise(4))
o.append(bdy.html())
o.append(bdf.html())
o.append(lbl(96, bdy.top + bdy.h + 24, "화면의 class는 bg-red-500인데 빨간색이 없어요", RED, 26, 2, w=860))
o.append(lbl(964, bdf.top + bdf.h + 24, "파일 안에 bg-red-500이 통째로 있어서 만들어져요", GR, 26, 4, w=860))
o.append(lbl(96, 860, "Tailwind는 코드를 실행하지 않고 파일의 글자만 훑어요", INK, 30, 5, w=1728))
W("edynamic", o, "자바스크립트 1강의 템플릿 문자열로 이름을 조각내 만들면 안 돼요. 왼쪽은 color 변수에 red를 넣고 bg-${color}-500으로 이름을 만들었어요. 브라우저에서 열어 보면 태그의 class는 bg-red-500으로 잘 들어가 있는데 빨간색이 안 나와요. Tailwind는 코드를 실행하지 않고 파일 글자를 훑어서 이름을 찾는데, 파일 어디에도 bg-red-500이라는 글자가 통째로 없기 때문이에요. 오른쪽처럼 변수에 \"bg-red-500\"을 통째로 적어 두면 만들어져요. 이름은 늘 끝까지 다 적어요. className={`...`}은 따옴표 대신 중괄호 안에 자바스크립트 1강의 템플릿 문자열을 넣은 모양이에요." + PRET + SHOT)

# =====================================================================================================================
# Part 6: real examples
# =====================================================================================================================
P6 = "6. 메뉴 카드 완성하기"

# xcard: build step by step
o = [sec("xcard")] + head(P6, "카드 한 장을 클래스를 하나씩 더해 가며 만들어요", EYE)
stp = [("card1", "배경과 여백", "bg-amber-50 p-10\nbg-white p-6"), ("card2", "카드 모양", "rounded-2xl\nborder\nborder-amber-200\nshadow-md"),
       ("card3", "글자", "text-2xl font-bold\ntext-amber-900\ntext-lg text-amber-700\nmt-2"), ("card4", "가운데", "mx-auto mt-6\nmax-w-sm")]
o.append(lbl(96, 196, "<main><div><h2>아메리카노</h2><p>4500원</p></div></main>에서 시작해요. 1은 main과 div, 2와 4는 div, 3은 h2와 p에 붙여요", SUB, 26))
for k, (sc_, t_, add) in enumerate(stp):
    x = 96 + k * 440
    b_ = BR(x, 310, 408, sc_, h_css=240, attrs=rise(1 + k))
    o.append(f'<div{rise(1 + k)}>' + p(f"position:absolute;left:{x}px;top:250px;font-size:30px;font-weight:900;color:{TW}", f"{k + 1}. {t_}") + b_.html()
             + "".join(p(f"position:absolute;left:{x}px;top:{310 + b_.h + 24 + j * 40}px;font-family:{MONO};font-size:24px;font-weight:700;color:{GR};white-space:nowrap", "+ " + e(l)) for j, l in enumerate(add.split("\n")) if l)
             + '</div>')
o.append(lbl(96, 900, "한 번에 다 적지 않고, 하나 더하고 저장해서 화면을 보고 또 더해요", INK, 30, 6, w=1728))
W("xcard", o, "이제 앞에서 읽은 이름으로 메뉴 카드 한 장을 만들어 봐요. 출발점은 1파트처럼 태그만 있어서 글자만 보이는 화면이고, 바깥이 main, 카드가 div, 메뉴 이름이 h2, 가격이 p예요. 1단계에서 바깥에 bg-amber-50과 p-10, 카드에 bg-white와 p-6을 붙여 배경과 여백을 줬어요. 2단계에서 rounded-2xl, border, border-amber-200, shadow-md로 카드 모양을 냈어요. 3단계에서 메뉴 이름에 text-2xl, font-bold, text-amber-900을, 가격에 text-lg, text-amber-700, mt-2를 줬어요. 4단계에서 mx-auto, mt-6, max-w-sm으로 카드를 가운데로 모았어요. 이름 하나를 더하고 저장해서 화면을 보고 또 더하는 식으로 해요. 모르는 이름은 그때그때 문서에서 찾아요." + PRET + SHOT, ("p6", "메뉴 카드 완성하기"))

# xsoldout
o = [sec("xsoldout")] + head(P6, "품절 카드는 회색과 가운데 줄, 빨간 표시로 바꿔요", EYE)
a0 = find_line("soldout", "src/App.tsx", "border-gray-200")
eso = ed("soldout", "src/App.tsx", 96, 200, 1728, fs=22, a=a0, b=a0 + 9, dedent=6)
o.append(eso.html())
for i_, c_, col in [(0, "bg-gray-100", GRAY), (1, "rounded-full", RED), (1, "bg-red-600", RED), (4, "line-through", PUR), (4, "text-gray-400", GRAY)]:
    o.append(ctint({0: 1, 1: 2, 4: 3}[i_], eso, i_, c_, col, 0.34))
mc = el("soldout", lambda x_: "bg-gray-100" in x_["cls"])
bso = Browser(1100, 612, 724, bshot("soldout"), "localhost:5173", h_css=mc["rect"][3] + 40, y0=mc["rect"][1] - 20, attrs=rise(1))
o.append(bso.html())
badge = el("soldout", lambda x_: x_["text"].strip() == "품절")
bx_, by_, bw_, bh_ = bso.rect(badge["rect"], 8)
o.append(box(2, bx_, by_, bw_, bh_, RED, 4, 22))
o.append(lbl(96, 650, "rounded-full: 양 끝을 동그랗게 (알약 모양 표시)", RED, 28, 2, w=960))
o.append(lbl(96, 710, "line-through: 글자 가운데 줄 (HTML과 CSS 7강의 text-decoration)", PUR, 28, 3, w=960))
o.append(lbl(96, 770, "gray 집안 색으로 바꾸면 흐려 보여요", GRAY, 28, 1, w=960))
o.append(docref(96, 850, "text-decoration-line", 4))
W("xsoldout", o, "모카가 품절이라 카드 모양을 바꿔 봐요. 카드의 bg-white와 border-amber-200을 지우고 bg-gray-100과 border-gray-200을 적었어요. 그림자도 뺐어요. 지우지 않고 더하기만 하면 26쪽에서 본 것처럼 bg-white가 이겨서 흰 카드 그대로예요. 맨 위에 rounded-full, bg-red-600, text-white로 빨간 알약 모양 품절 표시를 붙였어요. rounded-full은 모서리를 끝까지 둥글게 해서 양 끝이 동그래져요. 메뉴 이름에는 line-through를 붙여 가운데 줄을 그었어요. HTML과 CSS 7강의 text-decoration과 같은 일이에요. 처음 보는 이름이 셋 나왔는데 모두 문서에서 찾은 거예요. 자바스크립트 8강에서 품절 메뉴에 .soldout class를 붙였던 것과 같은 화면을 이번엔 Tailwind 이름으로 만들었어요." + PRET + SHOT)

# xfinal
o = [sec("xfinal")] + head(P6, "메뉴판 완성. 같은 className이 세 번 나와요", EYE)
efn = ed("final", "src/App.tsx", 96, 200, 1380, fs=18, a=2, b=19, dedent=4)
o.append(efn.html())
reps = [i for i, l in enumerate(efn.lines) if "max-w-sm" in l]
for k, i_ in enumerate(reps):
    o.append(tint(1, efn.left + efn.gut - 6, efn.ly(i_), efn.w - efn.gut - 6, efn.fs * efn.lh * 4, OR, 0.18, 6))
bfn = BR(1510, 200, 314, "final", h_css=SC["final"]["info"]["els"][0]["rect"][3], attrs=rise(1))
o.append(bfn.html())
o.append(p(f"position:absolute;left:96px;top:{efn.top + efn.h + 30}px;font-size:96px;font-weight:900;line-height:1.4;color:{OR}", "3", COUNT(2) + fade(2)))
o.append(lbl(160, efn.top + efn.h + 40, "번 복사한 같은 카드 코드", INK, 32, 2))
o.append(lbl(160, efn.top + efn.h + 90, "카드 모양을 바꾸려면 세 곳을 다 고쳐야 해요", SUB, 28, 3, w=1100))
W("xfinal", o, "h1 제목 아래에 카드 세 장을 놓아 메뉴판을 완성했어요. 오른쪽은 실제 화면이에요. 카드마다 hover:bg-amber-100을 붙여서 마우스를 올리면 연한 호박색이 돼요. 그런데 왼쪽 코드를 보면 주황으로 칠한 네 줄짜리 카드 코드가 세 번 나와요. 메뉴 이름과 가격만 다르고 긴 className은 똑같아요. 카드 모서리를 조금 바꾸려 해도 세 곳을 다 고쳐야 하고 하나라도 빠뜨리면 카드 모양이 달라져요. 6강에서 버튼과 구역을 컴포넌트로 나누고, 7강에서 이 카드를 MenuCard 컴포넌트로 떼어 내서 한 곳만 고치게 만들어요." + PRET + SHOT)

# recap
o = [sec("recap")] + head("정리", "하고 싶은 일을 CSS 말로 바꾸고, 문서에서 이름을 찾아요", EYE)
rc = [("안쪽·바깥 여백", "p-6  px-10  mt-2  mx-auto", "padding  margin"), ("너비", "max-w-sm", "max-width"), ("글자", "text-3xl  font-bold  text-center", "font-size  font-weight  text-align"),
      ("색", "text-amber-900  bg-white  border-amber-200", "color  background-color"), ("상자", "border  rounded-2xl  shadow-md", "border  border-radius  box-shadow"),
      ("마우스 올렸을 때", "hover:bg-amber-100", ":hover"), ("품절 표시", "line-through  rounded-full", "text-decoration-line")]
o.append(p(f"position:absolute;left:96px;top:200px;font-size:26px;font-weight:900;color:{SUB}", "하고 싶은 일"))
o.append(p(f"position:absolute;left:520px;top:200px;font-size:26px;font-weight:900;color:{TW}", "오늘 쓴 이름"))
o.append(p(f"position:absolute;left:1280px;top:200px;font-size:26px;font-weight:900;color:{CSSC}", "문서에서 찾을 낱말"))
o.append(f'<div{STAGGER(1)}>' + "".join(
    f'<div style="position:absolute;left:96px;top:{250 + k * 86}px;width:1728px;height:76px;border-bottom:2px solid {LINE}">'
    + p(f"position:absolute;left:0;top:18px;font-size:30px;font-weight:700;color:{INK}", e(a_))
    + p(f"position:absolute;left:424px;top:20px;font-family:{MONO};font-size:27px;font-weight:700;color:{TW};white-space:pre", e(b_))
    + p(f"position:absolute;left:1184px;top:20px;font-family:{MONO};font-size:25px;color:{CSSC};white-space:pre", e(c_)) + '</div>' for k, (a_, b_, c_) in enumerate(rc)) + '</div>')
o.append(lbl(96, 880, "다음 6강: 버튼과 구역을 컴포넌트로 나눠요. 카드는 7강에서 나눠요", TW, 30, 2, w=1728))
W("recap", o, "오늘 쓴 이름을 하고 싶은 일별로 모았어요. 가운데는 이 덱에서 쓴 Tailwind 이름이고, 오른쪽은 그 이름을 공식 문서에서 찾을 때 칠 낱말이에요. 오른쪽 낱말이 모두 HTML과 CSS 7강, 8강에서 배운 CSS 속성 이름이라는 게 중요해요. 이름이 기억나지 않으면 오른쪽 낱말로 문서를 찾고, Play에서 조합해 보고, className에 붙여요. 다음 6강에서는 버튼과 구역을 컴포넌트로 나누고, 세 번 복사한 카드는 7강에서 나눠요.")

# cheatsheet
o = [sec("cheat")] + head("정리", "한 장 치트시트", EYE)
groups = [("설치", ["npm install tailwindcss @tailwindcss/vite", "vite.config.ts: tailwindcss()", 'index.css: @import "tailwindcss";']),
          ("여백 (한 칸 4px)", ["p-6 = padding 24px", "px-10 py-2 = 왼오 40 / 위아래 8", "mt-2 = margin-top 8px", "mx-auto = 가운데"]),
          ("글자", ["text-sm 14 · base 16 · xl 20 · 3xl 30", "font-bold · text-center", "line-through"]),
          ("색 (50 연하게 ~ 950 진하게)", ["text-amber-900 글자", "bg-amber-50 배경", "border-amber-200 테두리"]),
          ("상자", ["border · rounded-2xl · rounded-full", "shadow-md · max-w-sm", "min-h-screen = 화면 높이만큼"]),
          ("조심할 것", ["JSX는 className", "이름은 끝까지 다 적기", "같은 속성 이름은 하나만"])]
for k, (t_, ls) in enumerate(groups):
    x = 96 + (k % 3) * 584
    y = 200 + (k // 3) * 360
    o.append(f'<div{rise(1)}{DELAY(k * 70)} style="position:absolute;left:{x}px;top:{y}px;width:556px;height:330px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};padding:26px 28px">'
             + p(f"font-size:28px;font-weight:900;color:{TW};margin-bottom:14px", e(t_))
             + "".join(p(f"font-family:{MONO};font-size:{19 if k == 0 else 22}px;line-height:1.75;color:{INK};white-space:nowrap", e(l)) for l in ls) + '</div>')
o.append(p(f"position:absolute;left:96px;top:930px;font-size:24px;color:{SUB}", "찾아보기: tailwindcss.com/docs · creative-tim.com/twcomponents/cheatsheet · play.tailwindcss.com", fade(2)))
W("cheat", o, "오늘 내용을 한 장에 모았어요. 설치 세 줄, 여백, 글자, 색, 상자, 조심할 것이에요. 이 장은 외우라고 만든 게 아니라 막혔을 때 펼쳐 보는 용도예요. 여기 없는 이름은 아래 세 곳에서 찾아요.")

PARTS = [("Settings", TW, "왜 쓰고 어떻게 넣나", "why", "reset"), ("Book", BL, "클래스 이름 읽기", "anatomy", "hover"), ("Search", OR, "찾아 쓰는 습관", "tools", "play"),
         ("Code", CSSC, "CSS 파일과 비교", "compare", "procon"), ("Warning", RED, "자주 하는 실수", "eclass", "edynamic"), ("Star", GR, "메뉴 카드 완성하기", "xcard", "cheat")]
TOC_FOOT = lambda page: "2강에서 만든 ~/my-cafe의 App.tsx에서 이어서 해요"
TOC_NOTE = "오늘은 여섯 파트예요. 1파트에서 Tailwind를 my-cafe에 넣고, 2파트에서 클래스 이름 읽는 법을 봐요. 3파트는 강사님이 수업에서 강조한 찾아 쓰는 습관이고, 4파트에서 HTML과 CSS 7강, 8강의 CSS 파일과 견줘요. 5파트는 자주 하는 실수, 6파트는 메뉴 카드를 완성하는 실제 예제예요."
