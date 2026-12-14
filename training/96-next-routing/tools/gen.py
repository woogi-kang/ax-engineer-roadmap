"""Generates every slide of the deck "Next.js 3: 폴더로 만드는 페이지 주소" (96) and slides/deck.json.

Story: React alone (Vite, 81-93) shows three screens at one address: the menu screen has no address of its own, and F5 goes
back to the home screen (part 1). In Next.js App Router the folders under app/ are the address and page.tsx is the screen:
empty app/page.tsx, add about/page.tsx (404 before, 200 after), the tree-to-URL rule, a folder without page.tsx gives no
address (MenuList.tsx next to it stays private), nested /about/map, and how this differs from 56's about.html (part 2).
Link vs a: a memo typed in the nav survives a Link click (2 requests) and is cleared by an <a> click (20 requests); Link is
an <a href> in the DOM; the nav lives once in layout.tsx (layout itself is 97); the back button works (part 3). [id]: one
folder catches /menu/2, /menu/7, /menu/abc; params is a Promise, await it, id is a string, Number(id) and find, the list's
href template, /menu/99, and the Cache Components "1 Issue" badge, solved by 97's loading.tsx (part 4). Errors: three 404
causes, a missing export default, params.id without await, a string compared to a number (part 5). Real cases: the site
map, a "next menu" link, opening and reloading /menu/3 (part 6). Then the recap and what 97 adds.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write). Every browser picture is
a real Chromium screenshot of ~/next-cafe served by `npm run dev` (Next.js 16.5.1 with Turbopack, React 19.3.1, TypeScript
5.9.3, Tailwind 4.3.3, Node 26.14.0); the part 1 scene is a Vite 8.4.2 react-ts app. Terminal lines, request counts and
red-underline messages (tsc --noEmit after next typegen) are what they reported (tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references read for this deck):
1. one focal object per slide (the folder tree, the code or the browser); the others are satellites
2. terms are labelled on the object with leader tags, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: URL blue, folder orange, page.tsx green, Link purple, [id] teal, errors red
5. a comparison changes one thing (Link and a, with and without page.tsx, with and without await)
6. direction shows mapping: a URL piece points down to its folder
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
SLATE = "#3F5873"
RC = "#2B2F38"     # Next.js chapters' eyebrow color (near black, like the Next.js mark)
URLC, DIRC, PAGEC, LINKC, IDC = BL, OR, GR, PUR, TEAL
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 next-cafe를 npm run dev(Next.js 16.5.1)로 띄우고 실제 Chromium으로 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TERMN = " 터미널 줄은 그때 npm run dev가 찍은 실제 줄이고, 터미널 창은 그림이에요."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript 5.9.3(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
CW = "#F6F5F1"

exec(open(os.path.join(HERE, "base.py")).read())
KW.update({"async", "await", "type"})


def F(state, f):
    return ST[state]["files"][f].rstrip("\n").split("\n")


def ed(state, f, left=96, top=196, w=1000, fs=24, a=None, b=None, **kw):
    lines = F(state, f)[a:b]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    path = "next-cafe › " + " › ".join(f.split("/"))
    return Ed(left, top, w, lines, fname=f.split("/")[-1], fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def dom(shot):
    return SH[shot]["dom"]


def brow(shot, x, y, w, h_css=None, y0=0, tid=None, attrs="", vite=False):
    url = ("localhost:5173" if vite else "localhost:3000") + SH[shot]["url"]
    return Browser(x, y, w, shot, url=url, h_css=h_css, y0=y0, tid=tid, attrs=attrs)


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def dev(shot, keep=lambda l: l.startswith(" GET")):
    return [l.strip() for l in SH[shot]["dev"] if keep(l)]


def kind_of(l):
    return "err" if (" 404 " in l or " 500 " in l or l.startswith("⨯") or l.startswith("Error")) else "ok"


def tree(x, y, w, items, fs=26, tid=None, attrs="", rowh=None):
    return explorer(x, y, w, items, fs=fs, title="NEXT-CAFE", tid=tid, attrs=attrs, rowh=rowh)


def crop_img(name, crop, x, y, w, attrs="", shadow=True):
    path = os.path.join(SHOTS, name)
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    sh = "box-shadow:0 18px 40px rgba(29,35,48,0.16);" if shadow else ""
    return h, f'<img{attrs} src="{img_uri(path, crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;{sh}">'


def pill(x, y, text, color, attrs="", fs=28, tid=None, solid=False):
    idt = f' id="{tid}"' if tid else ""
    bg, fg = (color, "#FFFFFF") if solid else ("#FFFFFF", color)
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:8px 20px;border-radius:12px;background:{bg};border:3px solid {color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap", e(text), idt + attrs)


def S(c, t):
    return f'<span style="color:{c}">{e(t)}</span>'


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
