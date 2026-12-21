"""Generates every slide of the extra deck "웹은 어떻게 동작하는가" and slides/deck.json.

A concept deck, written like a good technical article: what happens between typing an address and seeing a screen.
Part 1 opens on that 0.06 second (the real timings of a tiny page) and the questions it hides, with one map.
Part 2 is HTTP: the parts of a URL, DNS, client and server, the request and the response as text (curl -v), status
codes, methods and statelessness, HTTPS. Part 3 is how the browser draws: HTML to DOM, CSS to CSSOM, the render tree,
layout, paint, and the order resources arrive. Part 4 is how JS changes the screen and why keeping many places in step
by hand gets hard (the way into the bonus deck 「왜 React인가」). Part 5 is the history: static files, server rendering, Ajax and the SPA, and
today's mixes, each step with the wall it hit. The recap and a glossary close it.

Every terminal line is real output (tools/demo.py: uv's Python http.server, curl 8.5.0 in a terminal, Node.js v26.14.0,
the my-cafe Vite dev server); every browser picture is a real Chromium screenshot (tools/shoot.js) and the DOM rows,
boxes and timings are what that Chromium reported (tools/out/shots/web.json). Diagrams are drawings.

Stageshow (github.com/benjitaylor/skills, SKILL.md and references read for this deck): one focal object per slide,
words only on what the story is about, one color per role, a comparison changes one thing, motion has a cause, the
poster frame tells the story. Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
Usage (the extra's folder): python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SHOTS = os.path.join(HERE, "out", "shots")
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#087EA4"
# one color per role on every slide
CLIENT, SERVER, REQ, RESP, ERR = TEAL, SLATE, BL, GR, RED
HTMLC, CSSC, TREE, LAYOUT, PAINT, JSC = BL, MAG, TEAL, OR, GR, PUR
REAL = " 터미널 줄은 실제로 친 명령의 출력 그대로예요(curl 8.5.0, uv로 켠 Python 3.13 http.server, Node.js v26.14.0). 터미널 창은 그 출력으로 그린 그림이에요."
SHOT = " 브라우저 화면은 실제 Chromium으로 열어 찍은 캡처예요(리눅스 글꼴이라 수강생 화면과 조금 달라요)."
DRAW = " 이 장의 그림은 개념을 설명하려고 그린 그림이에요."

exec(open(os.path.join(HERE, "base.py")).read())
# ---------- terminal (VS Code panel) holding real recorded lines, from 81's draw.py ----------
T_BG, T_BAR, T_INK, T_DIM = "#181818", "#1F1F1F", "#CCCCCC", "#8B8B8B"
FG = {"default": T_INK, "green": "#0DBC79", "cyan": "#11A8CD", "red": "#F14C4C", "brightred": "#F14C4C", "brightblack": "#8B8B8B",
      "brightblue": "#3B8EEA", "blue": "#2472C8", "brown": "#E5E510", "yellow": "#E5E510", "magenta": "#BC3FBC", "white": "#E5E5E5",
      "brightgreen": "#23D18B", "brightyellow": "#F5F543", "brightcyan": "#29B8DB", "brightmagenta": "#D670D6"}
T_TAB = 46


def color(fg):
    if re.fullmatch(r"[0-9a-fA-F]{6}", fg or ""):
        return "#" + fg
    return FG.get(fg, T_INK)


def ltext(l):
    return "".join(r[0] for r in l)


def run_html(r):
    t, fg, bold, dim = r
    c = color(fg)
    st = f"color:{T_DIM if (dim and fg == 'default') else c};" + ("font-weight:700;" if bold else "") + ("opacity:0.75;" if dim and fg != "default" else "")
    return f'<span style="{st}">{cells(t)}</span>'


def cells(t):
    out = []
    for ch in t:
        if 0x2190 <= ord(ch) <= 0x2BFF or ch in "│✓":
            out.append(f'<span style="display:inline-block;width:0.6em;text-align:center;overflow:visible">{e(ch)}</span>')
        elif ch == " ":
            out.append(" ")
        else:
            out.append(e(ch))
    return "".join(out)


def join100(L):
    out = []
    for l in L:
        if out and out[-1] and len(ltext(out[-1])) == 100 and l:
            out[-1] = out[-1] + l
        else:
            out.append(list(l))
    return out

def wrap_runs(l, cols):
    if len(ltext(l)) <= cols:
        return [l]
    t = ltext(l)
    cut = t.rfind(" ", 0, cols)
    if cut < cols * 0.5:
        cut = cols
    head_, tail, n = [], [], 0
    for r in l:
        a, b = n, n + len(r[0])
        if b <= cut:
            head_.append(r)
        elif a >= cut:
            tail.append(r)
        else:
            head_.append([r[0][:cut - a]] + r[1:])
            tail.append([r[0][cut - a:]] + r[1:])
        n = b
    if tail:
        tail[0] = [tail[0][0].lstrip(" ")] + tail[0][1:]
    return [head_] + wrap_runs(tail, cols)


def ttw(s, fs):
    """Width of terminal text: Hangul falls back to Noto Sans KR, a little under one em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


class TT:
    """A drawn VS Code terminal panel. items: ("cmd", folder, command) | ("line", runs) | ("gap",)."""
    def __init__(self, left, top, w, items, fs=26, lh=1.45, tid=None, attrs="", h=None, prompt=True, folder="my-cafe", minfs=18, row_attrs=None):
        self.left, self.top, self.w = left, top, w
        cols = max([len(it[2]) + len(it[1]) + 3 if it[0] == "cmd" else (len(ltext(it[1])) if it[0] == "line" else 0) for it in items] + [10])
        self.fs = max(minfs, min(fs, (w - 52) / (0.6 * cols)))
        fit = int((w - 52) / (0.6 * self.fs))
        if cols > fit:
            items = [x for it in items for x in ([("line", w_) for w_ in wrap_runs(it[1], fit)] if it[0] == "line" else [it])]
        self.lh = self.fs * lh
        self.items, self.tid, self.attrs, self.prompt, self.folder = items, tid, attrs, prompt, folder
        self.row_attrs = row_attrs or {}
        y = top + T_TAB + 16
        self.ys = []
        for it in items:
            self.ys.append(y)
            y += self.lh * (0.5 if it[0] == "gap" else 1)
        self.end_y = y
        self.h = h or int(y - top + (self.lh + 20 if prompt else 18))

    def find(self, sub, nth=0):
        hits = [i for i, it in enumerate(self.items) if sub in (f"{it[1]} % {it[2]}" if it[0] == "cmd" else (ltext(it[1]) if it[0] == "line" else ""))]
        return hits[nth]

    def text(self, i):
        it = self.items[i]
        return f"{it[1]} % {it[2]}" if it[0] == "cmd" else ltext(it[1])

    def y(self, i):
        return self.ys[i]

    def cy(self, i):
        return self.ys[i] + self.lh / 2

    def x(self, col):
        return self.left + 24 + col * 0.6 * self.fs

    def col(self, i, sub):
        t = self.text(i)
        return self.left + 24 + ttw(t[:t.index(sub)], self.fs)

    def end(self, i):
        return self.left + 24 + ttw(self.text(i).rstrip(), self.fs)

    def under(self, order, i, sub, c=OR, width=5):
        x1 = self.col(i, sub)
        return underline(order, x1, x1 + len(sub) * 0.6 * self.fs, self.y(i) + self.lh - 2, c, width)

    def boxw(self, order, i, sub, c=OR, pad=6, n=1, chars=None):
        x1 = self.col(i, sub)
        return box(order, x1 - pad, self.y(i) - 2, (chars * 0.6 * self.fs if chars else ttw(sub, self.fs)) + 2 * pad, self.lh * n + 4, c, 4, 8)

    def band(self, i, n=1):
        return (self.left + 8, self.y(i) - 3, self.w - 16, self.lh * n + 6)

    def tint(self, order, i, n=1, c=OR, alpha=0.26):
        return tint(order, *self.band(i, n), c, alpha)

    def lsp(self, order, i, n=1, bar=None):
        return lspot(order, self.left, self.top + T_TAB, self.w, self.h - T_TAB, self.y(i) - 3, self.lh * n + 6, T_BG, bar or OR)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        fs, lh = self.fs, self.lh
        tabs = "".join(p(f"font-family:{SANS};font-size:16px;letter-spacing:0.5px;line-height:{T_TAB - 2}px;color:{'#E7E7E7' if t == 'TERMINAL' else '#9D9D9D'};border-bottom:{'2px solid #E7E7E7' if t == 'TERMINAL' else '2px solid transparent'};white-space:nowrap", t)
                       for t in (("PROBLEMS", "OUTPUT", "DEBUG CONSOLE", "TERMINAL", "PORTS") if self.w >= 760 else ("PROBLEMS", "OUTPUT", "TERMINAL")))
        bar = (f'<div style="height:{T_TAB}px;background:{T_BAR};border-bottom:1px solid #2B2B2B;display:flex;flex-direction:row;align-items:flex-end;gap:24px;padding:0 22px">{tabs}'
               + p(f"margin-left:auto;align-self:center;font-family:{SANS};font-size:16px;color:#9D9D9D", "zsh") + '</div>')
        body = []
        base_ = f"position:absolute;left:24px;font-family:{MONO};font-size:{fs:.1f}px;line-height:{lh:.1f}px;white-space:pre;color:{T_INK}"
        for i, it in enumerate(self.items):
            ra = self.row_attrs.get(i, "")
            top_ = self.ys[i] - self.top
            if it[0] == "cmd":
                txt = f'<span style="color:{T_DIM}">{e(it[1])} %</span> <span style="color:#FFFFFF;font-weight:700">{e(it[2])}</span>'
            elif it[0] == "line":
                txt = "".join(run_html(r) for r in it[1]) or "&#160;"
            else:
                continue
            body.append(p(base_ + f";top:{top_:.0f}px", txt, ra))
        if self.prompt:
            last = self.prompt if isinstance(self.prompt, str) else self.folder
            body.append(p(base_ + f";top:{self.end_y - self.top:.0f}px", f'<span style="color:{T_DIM}">{e(last)} %</span> <span style="display:inline-block;width:0.6em;height:1.1em;vertical-align:-0.2em;background:#CCCCCC"></span>'))
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{T_BG};border-radius:14px;overflow:hidden;box-shadow:0 18px 40px rgba(29,35,48,0.12)">'
                + bar + "".join(body) + '</div>')


def cmd(c, folder="my-cafe"):
    return ("cmd", folder, c)


def lines(L):
    return [("line", l) for l in join100(L)]


# ---------- small drawings ----------
def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, mono=True):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, inner, order=None, border=LINE, pad="24px 30px", attrs="", h=None, bg="#FFFFFF", left=None):
    at = (rise(order) if order else "") + attrs
    hh = f"height:{h}px;" if h else ""
    bd = f"border-left:8px solid {left};border-radius:0 16px 16px 0;" if left else f"border:2px solid {border};border-radius:16px;"
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;{hh}box-sizing:border-box;padding:{pad};background:{bg};{bd}word-break:keep-all">{inner}</div>'


def zone(x, y, w, h, title, color, order=None, tid=None, sub=None):
    """A labelled area of a map (my computer, the internet, the guest's browser): a tinted field, the title on top."""
    c = color.lstrip("#")
    rr, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    idt = f' id="{tid}"' if tid else ""
    at = rise(order) if order else ""
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:20px;background:rgba({rr},{g},{b},0.07);border:3px solid rgba({rr},{g},{b},0.45)">'
         + p(f"position:absolute;left:28px;top:20px;font-size:30px;font-weight:900;color:{color}", e(title)))
    if sub:
        s += p(f"position:absolute;left:28px;top:66px;font-size:22px;color:{SUB}", e(sub))
    return s + '</div>'


def shot_json(name):
    return json.load(open(os.path.join(SHOTS, name + ".json")))

def code_lines(text):
    return text.rstrip("\n").split("\n")



def tl(key, drop=(), skip_blank=True):
    """Lines of a recorded command as terminal runs (plain colour)."""
    out = []
    for l in RES["term"][key]["out"].split("\n"):
        if any(d in l for d in drop) or (skip_blank and not l.strip()):
            continue
        out.append([[l, "default", False, False]])
    return out


def tcmd(key, folder=None):
    t = RES["term"][key]
    return ("cmd", folder or t["folder"], t["cmd"])


def rows(L):
    return [("line", l) for l in L]


def plain(text, c="default", bold=False):
    return ("line", [[text, c, bold, False]])


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
