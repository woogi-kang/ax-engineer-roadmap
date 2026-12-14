"""Generates every slide of the list deck (87) and slides/deck.json.

Story: 86 ended with MenuList.tsx holding three <MenuCard name=... price=... /> lines. The deck opens with twenty
menus written as twenty such lines, and points out that only the values differ (part 1). Part 2 recalls 70's map in
Node, maps an array of names to <p> tags inside { } in JSX, adds the key the Console asks for, maps objects to
<MenuCard />, walks through the callback once per item, moves the data to src/data/menu.ts (type Menu, export const
menus) and adds a menu with one line; then compares with 74's for...of + createElement. Part 3 explains key: React pairs
the cards of the old and new list by key; with the index as key a request typed into the 라떼 card stays at the second
place when a new menu is saved at the front (a real Vite hot update), with the id it stays with 라떼; then the rules.
Part 4 adds soldOut to the type (tsc flags the item that misses it), filters sold-out menus out, draws a 품절 badge
with && and swaps the button for a line with a ternary, and compares the three. Part 5: a callback in braces without
return, map written without { } in JSX, a duplicated id, the key put inside MenuCard, and 0 && drawing a stray 0.
Part 6: a dessert list with the same MenuCard, a notice list of strings, and a count line with a ternary.
state, events and fetch are not taught yet.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier, the way VS Code saves).
Every browser picture is a real Chromium screenshot of that project served by `npm run dev` (Vite 8.4.1, React 19.3.1,
Tailwind 4.3.5) at localhost:5173; the Console lines, the red Vite screen and red-underline messages are what Chromium,
Vite and tsc (TypeScript 7.0.2) reported for that state (tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
choreography, motion, teaching, verify, review read for this deck):
1. one focal object per slide: the editor and the page it makes; Console, explorer and the red Vite screen are
   satellites at an edge (framing.md 1, 7, 17)
2. terms are labelled on the code with leader tags and pen marks, not in cards (annotations.md)
3. say it once: notes carry the explanation, the slide keeps one line (craft.md, Restraint)
4. one color per role on every slide: data blue, map and its callback orange, MenuCard green, key purple, conditions
   teal, errors red (craft.md, Color and looks)
5. a comparison changes one thing (teaching.md, Making a comparison): index and id as key run the same steps
6. real chrome only where it helps: VS Code editor and explorer, a browser with its address bar (craft.md, Chrome)
7. data that moves keeps its identity: the values fly from the JSX lines into the data table (motion.md, Things that
   appear, travel and leave)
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
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#087EA4"     # React chapters' eyebrow color
DATA, MAPC, CARDC, KEYC, COND = BL, OR, GR, PUR, TEAL   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium으로 연 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
VITE = " 빨간 화면은 Vite가 브라우저에 띄운 실제 화면을 캡처한 것이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="App.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="App.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "my-cafe › src › " + " › ".join(f.split("/"))
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def dom(state):
    return ST[state]["dom"]


def con_text(c):
    """Chrome fills %s with the next argument; the line is shown the way DevTools shows it."""
    t = c["text"]
    if "%s" in t:
        parts = t.split(" ")
        arg = parts[-1]
        t = " ".join(parts[:-1]).replace("%s", arg, 1).replace("%s", arg)
    if c["type"] == "pageerror":
        t = "Uncaught SyntaxError: " + t
    return t


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
exec(open(os.path.join(HERE, "slides_arrow.py")).read())
exec(open(os.path.join(HERE, "slides3.py")).read())
