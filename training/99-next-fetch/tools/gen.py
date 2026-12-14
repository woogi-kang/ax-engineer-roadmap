"""Generates every slide of the deck "Next.js 6: 서버에서 데이터 받기" (99) and slides/deck.json.

Story: 97 ended with app/menu/page.tsx awaiting getMenus(), a stand-in that waits two seconds and hands back four menus
from an array (data/menus.ts), plus loading.tsx and error.tsx next to the page. 98 split the card into MenuCard (server)
and QtyButton ('use client'). The menus really live on the Python server of 92 (~/cafe-server, http.server on 8000).
Part 1 tries the 93 way first: MenuList copied into Next with 'use client', useEffect and fetch to localhost:8000 is
blocked by CORS (Next's dev server has no proxy like Vite's), and even when it works the HTML that arrives holds no menu
(view-source: 0 hits for 아메리카노). The big picture puts the fetch on the Next server: the browser asks Next once,
Next asks Python, and finished HTML comes back. Part 2 swaps getMenus() for two lines (await fetch, await res.json())
right in the async page, runs it (menus on screen, one request from the browser, Python saw Next), opens the page source
(the names are there), and meets Cache Components' "uncached data" issue, which 97's loading.tsx answers. Part 3 goes
through the pieces: async/await in a server component, console.log in the terminal (and the Server badge), fresh data on
every load (fetch is not cached by default in Next 16), loading.tsx vs <Suspense>, the server off (error.tsx, retry),
res.ok and throw. Part 4 compares 93's 45-line MenuList with today's page. Part 5: a relative URL on the server, a
missing await, 'use client' on an async page. Part 6: getMenus becomes the real fetch shared by /menu and /menu/[id]
(notFound), a server page passing menus to a client search box, and a Route Handler (app/api/menus/route.ts) that the
kiosk page fetches from the same origin with no proxy and no CORS.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write). Every browser
picture is a real Chromium screenshot of the project made by `npx create-next-app@latest next-cafe` (recommended
defaults: TypeScript, Tailwind, App Router, Turbopack, Cache Components) and served by `npm run dev` (Next.js 16.5.1,
React 19.3.1, Tailwind 4.3.3, Node.js 26.14.0) at localhost:3000, with the Python server of 92 (python3 -m http.server
8000, Python 3.13) switched on, off or slowed by demo.js. Terminal lines, Console lines, the dev overlay and tsc
messages are what they reported (tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide (the code, the diagram or the screen); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: browser green, Next server blue, Python server purple, fetch and data orange,
   loading teal, error red
5. a comparison changes one thing (client fetch vs server fetch, loading.tsx vs Suspense, with vs without res.ok)
6. motion has a cause: requests travel along their path, waits are time on an axis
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
BRW, NXS, PYC, FETC, LOADC, ERRC = GR, BL, PUR, OR, TEAL, RED   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 줄은 그때 npm run dev와 파이썬 서버가 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
OVL = " 빨간 오류 창은 Next.js 개발 서버가 브라우저에 띄운 실제 화면을 잘라 넣었어요."
CLIP = " 긴 className 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="app/menu/page.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="app/menu/page.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "next-cafe › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def dom(shot):
    return SH[shot]["dom"]


def pr(shot, word, key="p"):
    return next(x["rect"] for x in dom(shot)[key] if x["text"].startswith(word))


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
        bg, col, bd = ("#FCEBEB", "#C5221F", "#F5C6C6") if kind == "error" else ("#FFFFFF", "#1F1F1F", "#E8EAED")
        ic = '<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:16px;font-weight:900;line-height:22px;text-align:center;margin-right:12px;flex:none">✕</span>' if kind == "error" else ""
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
