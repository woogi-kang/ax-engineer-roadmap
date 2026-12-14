"""Generates every slide of the deck "React 10: 부모 함수를 자식에서 부르기" (89) and slides/deck.json.

Story: 88 ended with App = Header, MenuList, Footer; MenuList keeps the search keyword and draws MenuCards, and every
MenuCard counts its own cups with useState. The deck opens there: Header wants "장바구니 3잔" and writes {qty}, but qty
lives inside each card (Cannot find name 'qty', part 1). The count moves up to App, App hands MenuList a function
(onAdd={handleAdd}), MenuList passes the same function on to each card (onAdd={onAdd}), and the card calls it from its
button (onClick={onAdd}). Part 2 reads the type `onAdd: () => void`, passes the function by name without parentheses
(69 setTimeout, 75 addEventListener), shows onAdd={handleAdd()} running while drawing ("Too many re-renders"), and the
naming habit onAdd / handleAdd. Part 3: every card calls the same function, so the card sends its menu number with
() => onAdd(id); the order of what runs after one click, through MenuList; a cart of menus and its total (find,
spread, reduce). Part 4: who keeps the state (the closest parent of everyone who reads it; the keyword stays in
MenuList), 88 and 89 side by side, and 75 and 69 side by side. Part 5: onClick={onAdd(id)} in the card, MenuList not
passing onAdd, onClick on MenuCard instead of onAdd, a function type that takes no argument. Part 6: a Cart that
groups cups and removes them (onRemove, onClear), and the whole mini cafe (Header, MenuList with SearchBox and
MenuCard, Cart, Footer) tying 86 to 89 together.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write, the way VS Code
saves). Every browser picture is a real Chromium screenshot of that project served by `npm run dev` (Node 26.14.0,
Vite 8.4.1, React 19.3.1, Tailwind 4.3.5) at localhost:5173, after demo.js pressed the buttons with the mouse; Console
lines, the red-underline messages (TypeScript 7.0.2 tsc) and the error screens are what they reported
(tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: the code or the flow diagram; the browser and the Console are satellites at an edge
   (framing.md 1, 7, 17)
2. terms are labelled on the code with leader tags and pen marks, not in cards (annotations.md: a leader explains one
   visible object)
3. say it once: notes carry the explanation, the slide keeps one line (craft.md, Restraint)
4. one color per role on every slide: App and its state blue, MenuCard green, a function passed down orange, values
   passed down teal, Cart purple (craft.md, Color and looks)
5. a comparison changes one thing (teaching.md, Making a comparison): handleAdd and handleAdd() differ by two
   characters, the cart before and after 빼기 share one frame with a slider
6. direction shows transfer (annotations.md): values go down as solid lines, the call goes up as a dashed line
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
APPC, CARDC, FN, VAL, CARTC = BL, GR, OR, TEAL, PUR   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 버튼을 눌러 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."
CLIP = " 긴 className 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="App.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="App.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "my-cafe › src › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def dom(shot):
    return SH[shot]["dom"]


def bar(shot, word="장바구니"):
    """The rect of the first <p> whose text starts with word (the cart bar in the Header, or the total line)."""
    return next(x["rect"] for x in dom(shot)["p"] if x["text"].startswith(word))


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


def con_rows(shot, state, f="App.tsx", limit=None):
    """Console rows the student sees: logs with their file:line, uncaught errors. The DevTools banner is left out."""
    rows = []
    src = ST[state]["files"].get(f, "").split("\n")
    log_line = next((k + 1 for k, l in enumerate(src) if "console.log" in l), None)
    for c in SH[shot]["console"]:
        t = c["text"]
        if c["type"] in ("debug", "info") or t.startswith("%s\n\n%s"):
            continue
        if c["type"] == "pageerror":
            kind = "ReferenceError" if "is not defined" in t else "Error"
            rows.append(("error", f"Uncaught {kind}: {t}", ""))
        elif c["type"] == "error":
            rows.append(("error", fmt(t), ""))
        else:
            rows.append(("info", t, f"{f.split('/')[-1]}:{log_line}" if log_line else ""))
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
