"""Generates every slide of the deck "React 14: 서버 데이터의 loading과 error 다루기" (93) and slides/deck.json.

Story: 92 ended with MenuList asking the Python server for /api/menus.json (fetch with await inside an async function in
useEffect, Vite proxy for /api). It works while the server is up and fast. The deck opens on what the student sees when
the server is slow (the text "찾는 메뉴가 없어요" for three seconds) or switched off (the same text forever, errors only in
the Console). Part 1 names three states of a request (waiting, got it, failed) and the three screens they need.
Part 2 adds loading (useState(true)) and shows that turning it off only after a good answer leaves a failed request
loading forever. Part 3 wraps the awaits in try / catch / finally (76), sets an error text in catch, turns loading off in
finally, throws on !res.ok (a 404 page is HTML, not JSON), and puts the failed state on screen. Part 4 is the class
issue: try / catch around the CALL `loadMenus()` in useEffect catches nothing (the Promise comes back, try ends, the
rejection arrives later; finally even runs too early), shown with Console order 1, 2, 3, 4 and a time-line animation;
await ties an error to the try, the try goes inside the async function, and useEffect(async () => ...) is not the way
out (tsc and React both refuse). Part 5: catch without setError (silent empty list), setError(null) missing on retry,
and a table of messages. Part 6: a retry button (tryCount in the deps), turning the server off and on, the whole
MenuList, and three ways to reproduce slow and failed requests.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write). Every browser
picture is a real Chromium screenshot of that project served by `npm run dev` (Node 26.14.0, Vite 8.4.2, React 19.3.1,
Tailwind 4.3.5) at localhost:5173 with `python3 -m http.server 8000` behind the Vite proxy, switched off, on or slowed
(three seconds) by demo.js; Console lines and the red-underline messages (TypeScript 7.0.2 tsc) are what they reported
(tools/out/res.json). In dev React runs effects twice (StrictMode, 88), so every Console line appears twice; the
slides show each line once.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, motion, teaching, verify
read for this deck):
1. one focal object per slide: the code or the diagram; the browser and the Console are satellites at an edge
2. terms are labelled on the code with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide: waiting orange, got it green, failed red, try blue, finally purple, App-level
   state blue
5. a comparison changes one thing (outside vs inside the async function, with vs without res.ok)
6. a loop or a wait is shown as time on an axis (motion.md, the story has a cause for every move)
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
RC = "#087EA4"     # React chapters' eyebrow color
WAIT, OKC, BADC, TRYC, FINC = OR, GR, RED, BL, PUR   # waiting, got it, failed, try, finally: one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 버튼을 눌러 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."
CLIP = " 긴 className 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="components/MenuList.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="components/MenuList.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "my-cafe › src › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def dom(shot):
    return SH[shot]["dom"]


def fmt(text):
    """Chrome fills each %s with the next argument; React passes the arguments after the template."""
    n = text.count("%s")
    if not n:
        return text
    parts = text.split(" ")
    args, tpl = parts[-n:], " ".join(parts[:-n])
    for a in args:
        tpl = tpl.replace("%s", a, 1)
    return tpl


def con_rows(shot, state, f="components/MenuList.tsx", limit=None, skip_net=False):
    """Console rows the student sees. The DevTools banner is left out and each line is shown once (StrictMode runs the
    effect twice in dev, 88). Uncaught promise errors get Chrome's 'Uncaught (in promise)' prefix."""
    rows, seen = [], set()
    src = ST[state]["files"].get(f, "").split("\n")
    for c in SH[shot]["console"]:
        t = c["text"]
        if c["type"] in ("debug", "info", "warning"):
            continue
        first = t.split("\n")[0]
        if c["type"] == "pageerror":
            kind = "SyntaxError: " if ("JSON" in first or "json" in first) else ("Error: " if not re.match(r"\w+Error", first) else "")
            row = ("error", "Uncaught (in promise) " + kind + first, "")
        elif c["type"] == "error":
            if first.startswith("Failed to load resource"):
                if skip_net:
                    continue
                row = ("error", first, "")
            else:
                ln = next((k + 1 for k, l in enumerate(src) if "console.error" in l), None)
                row = ("error", first, f"MenuList.tsx:{ln}" if ln else "")
        else:
            key = first.split(".")[0]
            ln = next((k + 1 for k, l in enumerate(src) if "console.log" in l and (key + ". ") in l), None)
            row = ("info", first, f"MenuList.tsx:{ln}" if ln else "")
        if (row[0], row[1]) in seen:
            continue
        seen.add((row[0], row[1]))
        rows.append(row)
    return rows[:limit] if limit else rows


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    """A short label sitting on a line (a badge on the stroke, annotations.md)."""
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
