"""Generates every slide of the state and effect deck (88) and slides/deck.json.

Story: 87 ended with the menu cards drawn from src/data/menu.ts with menus.map. 88 adds a + button that counts cups.
A plain variable counts in the Console but the card keeps showing 0잔 (part 1): React draws a component by calling its
function, and nothing tells it to call MenuCard again. useState keeps the value between calls and its setter asks React
to draw again; use... functions like it are hooks. Part 2 reads `const [qty, setQty] = useState(0)` piece by piece,
watches which card draws again, shows that every card keeps its own qty, that qty does not change until the next draw
(setQty twice adds 1; prev => prev + 1 adds 2), and that arrays and objects get a new value made with ... (77) instead
of push or changing a key; an empty array needs useState<string[]>. Part 3 is an input whose value lives in state
(value + onChange, chapter 75's "input" event) and the menu filtered by it. Part 4 is useEffect: work done after the
draw (the tab title, a timer), its three dependency forms side by side with real Console lines, StrictMode running it
twice in development, and the cleanup function that stops the timer. fetch is only named. Part 5: a negative cup count,
setQty in the function body (Too many re-renders), setQty in an effect without dependencies (Maximum update depth
exceeded), a value without onChange, a missing import. Part 6: the menu board with search, cup counts, sold-out cards
and the tab title; a 오늘의 추천 banner that changes every 3 seconds. The end hands over to 89: App can't add up the
cards' cups because every card keeps its own.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write, the way VS Code
saves). Every browser picture is a real Chromium screenshot of that project served by `npm run dev` (Node 26.14.0,
Vite 8.4.1, React 19.3.1, Tailwind 4.3.5) at localhost:5173 after Playwright pressed the buttons or typed; Console lines
are what Chromium reported at that moment, and red-underline messages are what tsc (TypeScript 7.0.2) reported
(tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: the editor, the page it makes, the Console as a satellite at the browser's edge
   (framing.md 1, 7, 18)
2. terms are labelled on the code with leader tags and pen marks, not in cards (annotations.md)
3. say it once: notes carry the explanation, the slide keeps one line (craft.md, Restraint)
4. one color per part on every slide: the value (qty) blue, the setter (setQty) orange, the first value teal; in
   useEffect the work green, the dependency array magenta, the cleanup purple (craft.md, Color and looks)
5. a comparison changes one thing (teaching.md, Making a comparison): variable and state, setQty twice and prev,
   push and ..., no cleanup and cleanup are the same page with one line changed
6. the result is the heaviest thing: the cup count, the Console line, the tab title (teaching.md, Result weight)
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
VAL, SET, INIT = BL, OR, TEAL          # useState: value, setter, first value
FX, DEP, CLEAN = GR, MAG, PUR          # useEffect: work, dependency array, cleanup
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 버튼을 누르고 글자를 친 뒤 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="components/MenuCard.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="components/MenuCard.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "my-cafe › src › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", fs - 1)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def step(state, shot):
    return next(s for s in ST[state]["steps"] if s["shot"] == shot)


def dom(state, shot=None):
    return step(state, shot or ST[state]["steps"][-1]["shot"])["dom"]


def logs(state, shot, keep=None):
    """Console rows of a step, without Vite's and React's own notices."""
    rows = []
    for c in step(state, shot)["console"]:
        t = c["text"]
        if "[vite]" in t or "React DevTools" in t or t.startswith("%s"):
            continue
        if keep and not keep(t):
            continue
        kind = "error" if c["type"] in ("error", "pageerror") else "info"
        if c["type"] == "pageerror":
            # Playwright의 pageerror 글에는 오류 종류가 빠져 있어요. 없는 이름을 부른 오류만 ReferenceError예요.
            t = ("Uncaught ReferenceError: " if t.endswith("is not defined") else "Uncaught Error: ") + t
        rows.append((kind, t, ""))
    return rows


def edf(state, f="components/MenuCard.tsx", a=None, b=None, folds="h2", left=96, top=196, w=1100, fs=22, **kw):
    """An editor with VS Code-style folded regions: a fold keeps its first line, ends it with ⋯ and the closing tag,
    and the line numbers jump. folds: "h2" folds MenuCard's name and 품절 badge block; or a list of (i, j) 0-based.
    a, b default to MenuCard's function (from `function` to its closing brace)."""
    full = ST[state]["files"][f].rstrip("\n").split("\n")
    if a is None:
        a = next(k for k, l in enumerate(full) if l.startswith("function "))
    if b is None:
        b = max(k for k, l in enumerate(full) if l == "}") + 1
    fl = []
    if folds == "h2":
        h = [k for k, l in enumerate(full) if l.strip().startswith("<h2")]
        if h:
            j = next(k for k in range(h[0], len(full)) if "</h2>" in full[k])
            if j > h[0]:
                fl = [(h[0], j + 1)]
    elif folds:
        fl = list(folds)
    lines, nums, k = [], [], a
    while k < b:
        fd = next((x for x in fl if x[0] == k), None)
        if fd:
            close = full[fd[1] - 1].strip()
            lines.append(full[k].rstrip() + "⋯" + (close if close.startswith("</") else ""))
            nums.append(k + 1)
            k = fd[1]
            continue
        lines.append(full[k]); nums.append(k + 1); k += 1
    name = f.split("/")[-1]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", fs - 1)   # keep the chosen size; the long className line ends in … instead
    return Ed(left, top, w, lines, fname=name, fs=fs, nums=nums, path=kw.pop("path", "my-cafe › src › " + " › ".join(f.split("/"))), **kw)


class Tab(Browser):
    """A browser with its tab strip, so document.title shows."""
    def __init__(self, *a, tab="my-cafe", **kw):
        super().__init__(*a, **kw)
        self.tab = tab
        self.h += 50

    def html(self, extra=""):
        inner = super().html(extra)
        strip = (f'<div style="height:50px;background:#DEE1E6;display:flex;flex-direction:row;align-items:flex-end;padding-left:20px">'
                 f'<div style="height:40px;padding:0 22px;border-radius:12px 12px 0 0;background:#FFFFFF;display:flex;align-items:center;gap:12px">'
                 f'<div style="width:18px;height:18px;border-radius:4px;background:#8A63D2"></div>'
                 + p(f"font-family:{SANS};font-size:21px;color:#1F1F1F;white-space:nowrap", e(self.tab), ' id="tabtitle-' + str(id(self)) + '"') + '</div></div>')
        # move everything under the strip
        i = inner.index(">") + 1
        return inner[:i] + strip + f'<div style="position:relative">' + inner[i:-6] + '</div></div>'

    def pt(self, x, y):
        X, Y = super().pt(x, y)
        return X, Y + 50


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
