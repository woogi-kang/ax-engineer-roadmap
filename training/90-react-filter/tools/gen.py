"""Generates every slide of the deck "React 11: filter로 메뉴 걸러 보여 주기" (90) and slides/deck.json.

Story: 88/89 end with App = Header, MenuList, Footer; MenuList keeps the search keyword and maps the menus. 88 already
searched with filter and includes, so 90 widens it. Part 1: a category list copied by hand goes out of step with the
original (한쪽만 품절로 고치기); the big picture is one original menus array, conditions (keyword, category, hideSold) in
a filter, shown, map, cards; the smallest example filters by a category state. Part 2 reads filter one piece at a time
with real Node output (true/false per menu, a new array and the original untouched, includes("") is true, trim and
toLowerCase) and revisits the 88 search. Part 3 adds category buttons, a 품절 빼기 checkbox, three conditions in one
callback with && against filter chained, the result count and the empty message. Part 4: the filtered array is not
state (a shown state lags one letter behind), state versus computed values, and filter beside pandas and SQL. Part 5:
a filter callback with braces and no return, menus.map instead of shown, overwriting the original, a trailing space.
Part 6: a whole menu board with a price limit and a reset button. The menu data gets a category and grows to eight.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one the way VS Code saves). Every browser
picture is a real Chromium screenshot of that project served by `npm run dev` after demo.js typed and clicked; Node
output comes from tools/node_demo.js.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck): one focal object per slide (the code or the flow), the browser as
a satellite at an edge; terms labelled on the code with leader tags; one color per role on every slide (원본 데이터 파랑,
조건과 filter 주황, 걸러 낸 결과 청록, 카드 초록, 오류 빨강); a comparison changes one thing. Highlights come from
tools/HIGHLIGHT.md. No typing effect. New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left.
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
NODE = json.load(open(os.path.join(HERE, "out", "node.json")))
SHOTS = os.path.join(HERE, "out", "shots")
ST = RES["states"]
SH = {shot: v for s in ST.values() for shot, v in s["shots"].items()}
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#087EA4"     # React chapters' eyebrow color
DATA, CARDC, FN, SHOWN, ERRC = BL, GR, OR, TEAL, RED   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 버튼을 눌러 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."
CLIP = " 긴 className 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="App.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="App.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = [re.sub(r'className="[^"]{28,}"', 'className="…"', l) for l in L(state, f, a, b)]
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
