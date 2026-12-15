"""Generates every slide of the deck "Next.js 9: 이미지, 폰트, 환경 변수" (102) and slides/deck.json.

Story: 100 ended with ~/next-cafe fetching menus and the notice from the Python server of 92 through "use cache"
functions (data/menus.ts, components/Notice.tsx), both with http://localhost:8000 written in the code. Part 1 shows
three things that go wrong with what the class knows so far: a plain <img> of a 2 MB photo arrives late and pushes the
text down, a Google Fonts <link> makes the browser fetch from Google and the title changes width when the font lands,
and the server address sits in two files (and would sit in GitHub). The big picture: next/image and next/font let the
Next server prepare images and fonts, .env.local keeps settings outside the code. Part 2 goes through next/image
(width/height keep the space, the server sends a small WebP and a srcset, loading="lazy", remote images need
images.remotePatterns). Part 3 through next/font (Jua on the title, files served from our own server, weight, a font
for the whole site in layout.tsx). Part 4 through environment variables (.env.local, process.env, changing the port
without touching code, server-only values, NEXT_PUBLIC_ inlined into the JS, .gitignore). Part 5 compares with 56, 60,
92 and 99. Part 6: a missing width, a localhost image (private IP), a missing weight, no .env.local, a server-only value
rendered in a client component (hydration). Part 7: menu photos with preload on the detail page, and .env.example
for a teammate (and 103's deploy).

Every code box is the file after Prettier 3.8.1. Every browser picture is a real Chromium screenshot of the project made
by `npx create-next-app@latest next-cafe` (recommended defaults, Next.js 16.5.1, React 19.3.1, Tailwind 4.3.3,
Node.js 26.14.0) served by `npm run dev` at localhost:3000, with the Python server of 92 on port 8000 (or 8001).
"Slow" pictures were taken with image or font responses held back 2.5 seconds by Playwright. Terminal lines, Console
lines, request sizes, the dev overlay and tsc messages are what they reported (tools/out/res.json). The four menu
pictures are drawings made by tools/make_images.py (4032 x 3024 JPEG, about 2 MB each), not photos.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide (the code, the screen or the diagram); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: image teal, font purple, environment variable orange, browser green,
   Next server blue, error red, Google gray
5. a comparison changes one thing (img vs Image, Google link vs next/font, SHOP_PHONE vs NEXT_PUBLIC_SHOP_PHONE)
6. motion has a cause: text that jumps moves, bytes shrink, requests travel along their path
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SHOTS = os.path.join(HERE, "out", "shots")
ST = RES["states"]
SH = {shot: v for s in ST.values() for shot, v in s["shots"].items()}
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
IMGC, FONTC, ENVC, BRW, NXS, ERRC, GOOG, PYC = TEAL, PUR, OR, GR, BL, RED, GRAY, SLATE   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 줄은 그때 npm run dev와 파이썬 서버가 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요."
SLOW = " 늦게 오는 장면은 Playwright로 그림이나 글꼴 응답만 2.5초 늦춰서 찍었어요."
PIC = " 메뉴 사진은 tools/make_images.py로 그린 4032×3024 JPEG(약 2MB) 그림이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
OVL = " 빨간 오류 창은 Next.js 개발 서버가 브라우저에 띄운 실제 화면을 잘라 넣었어요."
CLIP = " 긴 className 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="app/page.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="app/page.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "next-cafe › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    n_all = len(L(state, f))
    st = (a or 0) + 1 if (a or 0) >= 0 else n_all + a + 1
    return Ed(left, top, w, lines, fname=name, fs=fs, start=st, path=kw.pop("path", path), **kw)


def dom(shot):
    return SH[shot]["dom"]


def tdom(shot, ms):
    return SH[shot]["times"][str(ms)]


def ovc(shot):
    """(crop box, screenshot px) of the dev overlay card: from the 1/2 header row to the card's bottom."""
    im = Image.open(os.path.join(SHOTS, shot + ".png")).convert("RGB")
    px = im.load()
    ys = [y for y in range(150, im.height) if px[40, y] == (255, 255, 255)]
    bot = ys[0]
    for y in ys:
        if y - bot > 6:
            break
        bot = y
    return (16, 200, 1104, bot + 14)


def ovl(x, y, w, shot, attrs="", maxh=None):
    c = list(ovc(shot))
    if maxh:
        c[3] = min(c[3], c[1] + int(maxh * (c[2] - c[0]) / w))
    h_, hh = shot_img(x, y, w, shot, tuple(c), attrs)
    return h_, hh, w / (c[2] - c[0])


def pr(shot, word, key="p"):
    return next(x["rect"] for x in dom(shot)[key] if x["text"].startswith(word))


def srcview(x, y, w, lines, url, attrs="", fs=22, hl=None, order=None):
    """The browser's view-source page, light. hl: (line index, word, color) marked on its step."""
    lh = fs * 1.6
    rows = []
    for k, l in enumerate(lines):
        t = e(l).replace(" ", "&#160;")
        t = re.sub(r"(&lt;/?)([a-z0-9]+)", lambda m: m.group(1) + f'<span style="color:#881280">{m.group(2)}</span>', t)
        t = re.sub(r'(class)=(&quot;|")(…)(&quot;|")', r'<span style="color:#994500">\1</span>=<span style="color:#1A1AA6">"…"</span>', t)
        if hl and hl[0] == k:
            col = hl[2].lstrip("#")
            rgba = f"rgba({int(col[0:2], 16)},{int(col[2:4], 16)},{int(col[4:6], 16)},0.30)"
            t = t.replace(hl[1], f'<span{MARK(order)} style="background:{rgba};border-radius:4px;box-shadow:0 0 0 3px {hl[2]}">{hl[1]}</span>', 1)
        rows.append(p(f"height:{lh:.0f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:#1F1F1F", t))
    h = int(BAR + 24 + len(lines) * lh + 20)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap", e(url))
            + f'</div><div style="padding:24px 26px 0 26px">' + "".join(rows) + '</div></div>'), h


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def S(c, t):
    return f'<span style="color:{SY[c]}">{e(t)}</span>'


def code_card(x, y, w, lines, fs=30, attrs="", title="page.tsx", lang="TSX", path=None):
    """A dark editor box whose lines are given as HTML (for code morphs). Returns (html, height, line center)."""
    lh = fs * 1.55
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:36px;font-family:{MONO};font-size:{fs}px;white-space:pre;color:{SY["punc"]}"><span style="white-space:pre">{l or "&#160;"}</span></div>' for l in lines)
    tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
           f'<div style="height:{ED_TABH - 8}px;min-width:280px;box-sizing:border-box;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
           + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3E9FD6", lang) + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(title)) + '</div>'
           + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(path or "")) + '</div>')
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def shot_img(x, y, w, shot, crop, attrs="", shadow=True):
    """A cut of a screenshot (crop in screenshot px, the shots are 2x). Returns (html, height)."""
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    sh = "box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12);" if shadow else ""
    return f'<img{attrs} src="{img_uri(os.path.join(SHOTS, shot + ".png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;{sh}">', h


def nconsole(x, y, w, rows, fs=21, attrs=""):
    """Chrome's Console with Next's gray 'Server' badge for lines that came from the server. rows: (kind, text, src),
    kind 'error' | 'info' | 'server'."""
    out = []
    for kind, text, src in rows:
        bg, col, bd = {"error": ("#FCEBEB", "#C5221F", "#F5C6C6"), "warn": ("#FEF7E0", "#5C3C00", "#F5E3A8")}.get(kind, ("#FFFFFF", "#1F1F1F", "#E8EAED"))
        ic = ('<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:16px;font-weight:900;line-height:22px;text-align:center;margin-right:12px;flex:none">✕</span>' if kind == "error"
              else '<span style="display:inline-block;width:0;height:0;border-left:12px solid transparent;border-right:12px solid transparent;border-bottom:22px solid #F2A600;margin-right:12px;flex:none"></span>' if kind == "warn" else "")
        bdg = (f'<span style="display:inline-block;padding:0 8px;margin-right:12px;border-radius:3px;background:#E6E6E6;font-family:{SANS};font-size:{fs - 4}px;line-height:{fs * 1.3:.0f}px;color:#000000;flex:none">Server</span>') if kind == "server" else ""
        out.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start;padding:10px 18px;background:{bg};border-bottom:1px solid {bd}">{ic}{bdg}'
                   + p(f"flex:1;font-family:{MONO};font-size:{fs}px;line-height:1.45;color:{col};word-break:break-word", e(text))
                   + (p(f"flex:none;margin-left:16px;font-family:{SANS};font-size:{fs - 3}px;color:#5F6368;text-decoration:underline", e(src)) if src else "") + '</div>')
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Console' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Console' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Network"))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>' + "".join(out) + '</div>')


def dev_lines(shot, n=None, keep=None):
    """Lines of the `npm run dev` terminal for one shot, as term() rows."""
    rows = []
    for l in SH[shot]["dev"].rstrip("\n").split("\n"):
        if keep and not keep(l):
            continue
        kind = "err" if (l.startswith("⨯") or "Error" in l) else ("dim" if l.startswith(" GET") or l.startswith("[browser]") else "out")
        rows.append((kind, l))
    return rows[:n] if n else rows


def py_lines(shot, n=None):
    rows = []
    for l in SH[shot]["py"].rstrip("\n").split("\n"):
        if not l or l.startswith("Serving"):
            continue
        rows.append(("err" if " 404 " in l or "code 404" in l else "out", l.replace("127.0.0.1 - - ", "127.0.0.1 ")))
    return rows[:n] if n else rows


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
