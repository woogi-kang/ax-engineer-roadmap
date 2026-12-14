"""Generates every slide of the props deck (86) and slides/deck.json.

Story: 85 ended with MenuList holding three copies of one card div; only the name and the price differ. Part 1 makes
MenuCard a component the 85 way (used three times) and all three cards say 아메리카노 4500원: a component that shows
the same thing everywhere is stuck. The parent writes values like HTML attributes (<MenuCard name="라떼" price={5000} />)
and the child gets them in one object, props. Part 2 takes each piece: sending (quotes for text, braces for numbers),
receiving (props.name), console.log(props) in DevTools, the props type (83), destructuring { name, price } (71).
Part 3: a default value (size = "M", 69), children (MenuSection wraps cards), props are read-only (React freezes them
in development) and data goes one way, then the comparison with 54, 69, 71 and 83. Part 4: text for a number,
a number without braces, a missing prop, a misspelled prop, parameters without braces, a forgotten {children}.
Part 5: a dessert section with the same MenuSection and MenuCard, a coffee discount with discount = 0, and a button
text passed through MenuCard down to OrderButton. useState, map and events are 87 to 89.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write, the way VS Code
saves). Every browser picture is a real Chromium screenshot of that project served by `npm run dev` (Vite 8.4.1,
React 19.3.1, Tailwind 4.3.5) at localhost:5173; the red Vite screen, Console lines and red-underline messages are what
Vite, Chromium and tsc (TypeScript 7.0.2) reported for that state (tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references read for this deck):
1. one focal object per slide: the editor and the page it makes; Console, hover and Vite screen are satellites
2. terms are labelled on the code with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per thing on every slide: parent MenuList green, child MenuCard orange, passed values blue,
   MenuSection purple, children magenta, OrderButton teal, errors red
5. a comparison changes one thing: props.name and name side by side; 4500원 and 4000원 in one frame with a slider
6. real chrome only where it helps: VS Code editor, a browser with its address bar, DevTools Console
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
PAR, CHI, VAL, SEC_, KID, BTN = GR, OR, BL, PUR, MAG, TEAL   # parent MenuList, child MenuCard, passed values, MenuSection, children, OrderButton
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium으로 연 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
VITE = " 빨간 화면은 Vite가 브라우저에 띄운 실제 화면을 캡처한 것이에요. 화면의 /tmp/work 경로는 만들 때 쓴 임시 폴더라 수강생 화면에서는 내 my-cafe 폴더 경로가 나와요."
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
        t = ("Uncaught TypeError: " if t.startswith("Cannot") else "Uncaught Error: ") + t
    return t


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
