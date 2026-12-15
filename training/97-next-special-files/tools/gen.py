"""Generates every slide of the deck "Next.js 4: App Router 특수 파일" (97) and slides/deck.json.

Story: 96 ended with ~/next-cafe: app/layout.tsx holds a header with three Links, app/menu/page.tsx lists four menus,
app/menu/[id]/page.tsx shows one menu by its id. 97 makes the menus come from a slow, sometimes failing "server"
(getMenus in data/menus.ts waits two seconds and throws when serverOn is false) and asks what the guest sees.
Part 1 shows three scenes the student can't fix with what they know (96's leftover 1 Issue badge, a click
that does nothing for two seconds, a whole page gone when the server is down), then 93's MenuList, where loading and
error took a third of the lines, and the big picture: one visit to an address has five moments and Next.js gives
each moment a file name, nested box in box. Part 2: page.tsx is one default export (96 showed a folder alone is a 404);
96's nav in layout.tsx is the frame with {children}, it stays when you move, and a folder can have its own layout.
Part 3: loading.tsx (the two silent seconds, the Cache Components issue badge from 96, Suspense around page, 93's
loading state). Part 4: error.tsx (the whole page gone, "use client" asked for, retry, 93's try/catch/error state,
which folders it covers). Part 5: not-found.tsx (a missing id reported as a server failure, notFound(), a custom
page, the nearest folder answers). Part 6: names Next.js does not recognise, the root layout's rules, two real cases.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write). Every browser
picture is a real Chromium screenshot of that project served by `npm run dev` (Node 26.14.0, Next.js 16.5.1 with
Turbopack, React 19.3.1, Tailwind 4.3.3) at localhost:3000; Next.js's dev overlay and its messages are what it showed
(tools/out/res.json). The official docs used are the ones Next.js 16.5.1 ships in node_modules/next/dist/docs/
(app/api-reference/file-conventions/{page,layout,loading,error,not-found}.md, getting-started/project-structure.md).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching read for this deck):
1. one hero per slide (the browser, the code or the diagram); the rest are satellites at its edge (framing 1, 7)
2. terms sit on the code or the picture with leader tags, not in cards (annotations: a leader explains one object)
3. say it once: notes carry the explanation, the slide keeps one line (craft: Say it once)
4. one color per file on every slide: page blue, layout purple, loading orange, error red, not-found teal
5. a comparison changes one thing (no file vs the file, 93's lines vs one file) (teaching: Making a comparison)
6. a wait is time on an axis; the result stays on screen as the poster (motion: Story, the poster)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax and files get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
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
PG, LY, LD, ER, NF = BL, PUR, OR, RED, TEAL   # one color per special file on every slide
FC = {"page": PG, "layout": LY, "loading": LD, "error": ER, "not-found": NF}
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium으로 연 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
OVL = " 검은 테두리 창은 Next.js 개발 서버가 띄운 실제 오류 창이에요."
VER = " Next.js 16.5.1, React 19.3.1, Node.js 26.14.0에서 확인했어요."
CLIP = " 긴 className 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f, a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f, left=96, top=196, w=1100, fs=22, a=None, b=None, lines=None, **kw):
    ls = lines if lines is not None else L(state, f, a, b)
    name = f.split("/")[-1]
    path = "next-cafe › " + " › ".join(f.split("/")[:-1]) if "/" in f else "next-cafe"
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, ls, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), folder="next-cafe", **kw)


def dom(shot):
    return SH[shot]["dom"]


def pr(shot, word, kind="p", nth=0):
    """The rect (css px) of the nth element of kind whose text starts with word."""
    hits = [x["rect"] for x in dom(shot)[kind] if x["text"].startswith(word)]
    return hits[nth]


def ovl(shot):
    o = SH[shot].get("overlay") or {}
    return (o.get("dialog") or "").strip()


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def fchip(x, y, name, kind=None, attrs="", fs=26, tid=None, solid=False):
    """A special-file chip in its own color."""
    c = FC[kind or name.split(".")[0]]
    bg = c if solid else "#FFFFFF"
    fg = "#FFFFFF" if solid else c
    idt = f' id="{tid}"' if tid else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:6px 16px;border-radius:10px;background:{bg};border:3px solid {c};font-family:{MONO};font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap", e(name), idt + attrs)


def crop_overlay(shot):
    """The y range (css px) of the Next.js dev overlay card in a 560 x 900 screenshot."""
    im = Image.open(os.path.join(SHOTS, shot + ".png")).convert("RGB")
    w, h = im.size
    px = im.load()
    xs = w // 2
    rows = [yy for yy in range(0, h - 200) if sum(px[xs, yy]) > 740 and sum(px[30, yy]) < 740]
    if not rows:
        return 90, 560
    return max(0, rows[0] / 2 - 14), (rows[-1] - rows[0]) / 2 + 28


def squash(shot, cut_from=80, cut_to=430):
    """A copy of a tall screenshot with css rows cut_from..cut_to removed (Next.js centres its 404 far below the header).
    Saved as <shot>_sq.png with the dom rects below the cut moved up."""
    im = Image.open(os.path.join(SHOTS, shot + ".png")).convert("RGB")
    w, h = im.size
    top, rest = im.crop((0, 0, w, cut_from * 2)), im.crop((0, cut_to * 2, w, h))
    out = Image.new("RGB", (w, top.size[1] + rest.size[1]), "white")
    out.paste(top, (0, 0))
    out.paste(rest, (0, top.size[1]))
    name = shot + "_sq"
    out.save(os.path.join(SHOTS, name + ".png"))
    d = cut_to - cut_from
    dom2 = {k: [dict(x, rect=[x["rect"][0], x["rect"][1] - d if x["rect"][1] >= cut_to else x["rect"][1], x["rect"][2], x["rect"][3]]) for x in v] if isinstance(v, list) else v
            for k, v in SH[shot]["dom"].items()}
    SH[name] = dict(SH[shot], dom=dom2)
    return name


for _s in ("nf_call", "nf_nothing"):
    squash(_s)


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
