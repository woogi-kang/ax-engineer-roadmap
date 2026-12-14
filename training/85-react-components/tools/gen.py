"""Generates every slide of the component deck (85) and slides/deck.json.

Story: 84 ended with App.tsx holding three copies of one menu card styled with Tailwind. The deck opens there:
a 담기 button pasted into every card means the same four lines three times, and when the button has to turn green
and round, one copy is missed (part 1). A function that returns that piece of screen, written once and used like a
tag (<OrderButton />), fixes it in one place; that is a component. Part 2 moves it to src/components/OrderButton.tsx,
sends it out with export default and brings it back with import, then splits Header, MenuList and Footer the same way,
shows `export default function` beside the line at the bottom, and a component that imports another one (the path
starts where the importing file is). Part 3: named export and braces, the two ways side by side, and what this is
like in chapters 28 (Python modules), 59 (HTML tags), 69 (functions) and 74 (createElement). Part 4 answers "how
much to split": nothing split (one long App.tsx), split too finely (a file for the word 담기), and the rule
"두 번 이상 쓰거나, 이름 붙일 만한 덩어리면 나눈다", all three with the same screen. Part 5: a misspelled path,
a path written from the wrong folder, a missing export default, braces that don't match the export, a lowercase
name, two tags side by side in return, a missing return. Part 6: a banner put between Header and MenuList, a dessert
list that uses the same button, and a restyle of the button that changes five buttons from one file.
props, state and events are not taught yet, so every component here shows the same thing wherever it is used.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write, the way VS Code
saves). Every browser picture is a real Chromium screenshot of that project served by `npm run dev` (Vite 8.4.1,
React 19.3.1, Tailwind 4.3.5) at localhost:5173; the red Vite screens, Console lines and red-underline messages are what
Vite, Chromium and tsc (TypeScript 7.0.2) reported for that state (tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: the editor and the page it makes; the file tree, the Console and the red Vite screen are
   satellites at an edge (framing.md 1, 7, 17)
2. terms are labelled on the code with leader tags and pen marks, not in cards (annotations.md)
3. say it once: notes carry the explanation, the slide keeps one line (craft.md, Restraint)
4. one color per component on every slide: Header blue, MenuList green, OrderButton orange, Footer purple, App slate
   (craft.md, Color and looks)
5. a comparison changes one thing (teaching.md, Making a comparison): under, over and just right make the same screen;
   the button before and after its restyle share one frame with a slider
6. real chrome only where it helps: VS Code editor and explorer, a browser with its address bar (craft.md, Chrome)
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
HDR, MNU, BTN, FTR, APP = BL, GR, OR, PUR, SLATE   # one color per component on every slide
BAN, DES = TEAL, MAG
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
