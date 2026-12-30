"""Generates every slide of the deck "응답 모델과 상태 코드" (FastAPI 6강) and slides/deck.json.

Story: 5강 ended with a server that takes orders in the body. Sent the wrong things, it still says 200 to all of them:
product 99 and the sold-out pen become orders, GET /products/9 answers 200 with a message, and a new order is 200 instead of
2강's 201. A client that checks res.ok (2강, React 14강) cannot tell. Part 1: why and the big picture (raise to fail,
return to succeed, the return type checks what goes out, status_code sets the success number). Part 2: find_product
returning dict | None, raise HTTPException(status_code=404, detail=...), the lines below a raise never run (1강), return
next to raise, 400 for a missing or sold-out product in the body, why 404 for the path and 400 for the body, 422 (FastAPI,
before the function) next to 400 (our function), status_code=201. Part 3: response models (class Product, class Order, the
-> spot of 1강's -> int), OrderIn in and Order out, the three jobs (docs, leaving out keys, the 500 check). Part 4: 2강's
status code table, error vs detail, throw / raise / HTTPException. Part 5: traps. Part 6: real situations. Then the
trouble table, recap and cheatsheet. try/except, exception handlers, custom exception classes and the response_model=
argument are left out (the notes name the argument once).

Every terminal line is real: tools/demo.py ran uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, Pydantic 2.14.4,
Uvicorn 0.58.0, fastapi-cli 0.0.34, curl 8.5.0 and Node v26.15.1 and saved tools/out/res.json. The date header is the
time of that run. Paths show /Users/haneul/shop-api. /docs is a reconstruction drawn from the real openapi.json.

Layout rules (Stageshow, github.com/benjitaylor/skills, the same as 130's gen.py):
1. one focal object per slide: the request, the code or the diagram; everything else is a satellite
2. terms are labelled on the terminal or the code with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide: client blue, server green, request orange, response teal, headers purple,
   body magenta, errors red, and the model (Product, Order, OrderIn, the return type) brown as in 5강
5. a comparison changes one thing (raise or return, with or without the return type, 404 or 400)
6. direction shows transfer: requests go right as solid lines, responses come back as dashed lines
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "slides"
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SC = RES["scenes"]
NR = RES["node"]
V = RES["versions"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE, BRN = "#A23B72", "#3F5873", "#8B5A2B"
RC = SLATE         # backend chapters' eyebrow color
CLI, SRV, REQ, RESP, HDR, BODY, MDL = BL, GR, OR, TEAL, PUR, MAG, BRN   # one color per role on every slide
SHOTS = None
CURLN = (f" 출력은 shop-api를 uv 0.14.0, Python {V['python']}, FastAPI {V['fastapi']}, Pydantic {V['pydantic']}, Uvicorn {V['uvicorn']}"
         f"(fastapi-cli {V['fastapi-cli']})의 uv run fastapi dev로 실행하고 curl 8.5.0으로 요청을 보낸 결과예요. 경로는 /Users/haneul/shop-api로 맞췄어요.")
NODEN = (f" 출력은 ~/http-lab 폴더에서 Node {V['node']}로 node main.js를 실행한 결과이고,"
         f" 코드는 저장할 때 Prettier {V['prettier']}로 정리했어요.")

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string, measured in Chromium: ASCII 0.6 em, Hangul (Noto Sans KR) 0.92 em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


def sw(s, fs):
    """Rough width of Noto Sans KR text: Hangul 1 em, digits and Latin about 0.56 em, space 0.26 em."""
    return sum(fs * (1.0 if '가' <= ch <= '힣' else (0.26 if ch == " " else 0.58)) for ch in s)


ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\")


def clean(t):
    """The text a terminal shows: colors and links removed, progress lines collapsed to their last state."""
    return "\n".join(l.rstrip("\r").split("\r")[-1] for l in ANSI.sub("", t).split("\n"))


def row(scene, i):
    return SC[scene][i + 1]  # row 0 is the server start


def cmdout(scene, i):
    r = row(scene, i)
    return r["cmd"], clean(r["out"]).rstrip("\n"), r.get("server", [])


def kinds(out):
    """(kind, text) rows for an output: status lines ok/err, header lines hdr (bold name), the rest out."""
    rows, in_head = [], False
    for l in out.split("\n"):
        if re.match(r"HTTP/1\.[01] [23]", l):
            rows.append(("ok", l)); in_head = True
        elif re.match(r"HTTP/1\.[01] [45]", l):
            rows.append(("err", l)); in_head = True
        elif in_head and re.match(r"[A-Za-z-]+: ", l):
            rows.append(("hdr", l))
        else:
            if l.strip() == "":
                in_head = False
            rows.append(("out", l))
    return rows


TC = {"cmd": "#FFFFFF", "cmdc": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341",
      "hdr": "#C9D1D9", "req": "#F2B66D", "elog": "#FF7B72", "info": "#C9D1D9", "lwarn": "#C9D1D9", "lerr": "#C9D1D9"}
# fastapi dev draws a colored bar in front of each server log line (the level), the text itself keeps the terminal's color
BAR = {"info": "#39C5CF", "lwarn": "#E3B341", "lerr": "#FF7B72"}


def barkind(l):
    """The level of a log line, as the bar's color was in the real terminal (4xx and 5xx request lines are info too)."""
    return "lerr" if "Exception in ASGI application" in l else "lwarn" if "WatchFiles detected changes" in l else "info"


def wrap(rows, w, fs):
    """Soft-wraps rows that do not fit, the way a terminal does: the rest of the line goes on the next row."""
    room = w - 48 - 6
    out = []
    for kind, t in rows:
        pre = "$ " if kind == "cmd" else ""
        if tw(pre + t, fs) <= room:
            out.append((kind, t)); continue
        cur, first = "", True
        for ch in t:
            if tw(("$ " if first and kind == "cmd" else "") + cur + ch, fs) > room:
                out.append((kind if first else ("cmdc" if kind == "cmd" else kind), cur))
                cur, first = "", False
            cur += ch
        out.append((kind if first else ("cmdc" if kind == "cmd" else kind), cur))
    return out


class Term:
    """A terminal window. lines: (kind, text). kind cmd gets a gray '$ ' in front; hdr bolds the header name like curl does.
    y(i) is the center of line i, xs(i, prefix) the x where prefix ends on line i (for marks and leader tags)."""
    def __init__(self, x, y, w, lines, fs=24, title="터미널", attrs="", tid=None, lh=1.5):
        self.x, self.top, self.w, self.lines, self.fs, self.lh = x, y, w, lines, fs, lh
        self.title, self.attrs, self.tid = title, attrs, tid
        self.h = int(52 + 16 + len(lines) * fs * lh + 18)

    def y(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh + self.fs * self.lh / 2

    def ly(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh

    def x0(self, i):
        return self.x + 24 + (tw("$ ", self.fs) if self.lines[i][0] == "cmd" else 0)

    def xs(self, i, prefix):
        return self.x0(i) + tw(prefix, self.fs)

    def find(self, needle, nth=0):
        hits = [k for k, (_, t) in enumerate(self.lines) if needle in t]
        return hits[nth]

    def word(self, i, w, nth=0):
        l = self.lines[i][1]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        return self.xs(i, l[:k]), self.ly(i), tw(w, self.fs), self.fs * self.lh

    def box(self, order, i, w, color=RED, pad=2, nth=0, width=3):
        x, y, ww, h = self.word(i, w, nth)
        return box(order, x - pad, y + 2, ww + 2 * pad, h - 4, lt(color), width, 8)

    def under(self, order, i, w, color=OR, nth=0, width=5):
        x, y, ww, h = self.word(i, w, nth)
        return underline(order, x, x + ww, y + h - 3, lt(color), width)

    def mark(self, order, i, w, color, nth=0, alpha=0.38):
        x, y, ww, h = self.word(i, w, nth)
        return tint(order, x - 4, y + 3, ww + 8, h - 6, color, alpha, dark=True)

    def lsp(self, order, i, n=1, bar=None):
        return lspot(order, self.x, self.top + 52, self.w, self.h - 52, self.ly(i), n * self.fs * self.lh, TERM_BG, bar or RC)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        lh = self.fs * self.lh
        rows = []
        for kind, text in self.lines:
            pre = p(f"font-family:{MONO};font-size:{self.fs}px;color:#8B949E;white-space:pre", "$&#160;") if kind == "cmd" else ""
            body = e(text).replace(" ", "&#160;")
            if kind == "hdr":
                nm, rest = text.split(":", 1)
                body = f'<b style="color:#FFFFFF">{e(nm)}</b>:' + e(rest).replace(" ", "&#160;")
            if kind in BAR and "▕" in text:
                a, b = text.split("▕", 1)
                body = e(a).replace(" ", "&#160;") + f'<span style="color:{BAR[kind]}">▕</span>' + e(b).replace(" ", "&#160;")
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TC[kind]}", body or "&#160;") + "</div>")
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
                f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB;white-space:nowrap", e(self.title)) + '</div>'
                + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def drop_headers(rows):
    """Keeps the status line, the blank line and the body of an -i output (the notes say the headers were cut)."""
    return [r for r in rows if r[0] != "hdr"]


def cterm(x, y, w, scene, i, fs=24, title="터미널 · 요청 보내기", attrs="", tid=None, keep=None, cmd=None, lh=1.5):
    """A terminal with one real command and its output, soft-wrapped at the window's width."""
    c, out, _ = cmdout(scene, i)
    rows = [("cmd", cmd or c)] + (kinds(out) if out else [])
    if keep:
        rows = keep(rows)
    return Term(x, y, w, wrap(rows, w, fs), fs, title, attrs, tid, lh)


def multi(x, y, w, items, fs=22, title="터미널 · 요청 보내기", attrs="", tid=None, lh=1.5):
    """One terminal with several real commands one after another. items: (scene, i) or ('blank',)."""
    rows = []
    for it in items:
        c, out, _ = cmdout(*it)
        rows += [("cmd", c)] + (kinds(out) if out else [])
    return Term(x, y, w, wrap(rows, w, fs), fs, title, attrs, tid, lh)


def logkind(l):
    if "▕" in l:
        return barkind(l)
    return "elog" if l.startswith(("TypeError", "Traceback")) else "out"


def sterm(x, y, w, lines, fs=22, title="서버 터미널 · uv run fastapi dev", attrs="", tid=None, lh=1.5):
    """The server's terminal: each request shows up as one log line."""
    rows = [(logkind(l), l) for l in lines]
    return Term(x, y, w, wrap(rows, w, fs), fs, title, attrs, tid, lh)


def slog(scene, i):
    return row(scene, i).get("server", [])


class Card:
    """Light monospace card (pretty JSON, plain code) with the same geometry helpers as Term."""
    def __init__(self, x, y, w, lines, fs=26, title=None, color=LINE, attrs="", tid=None, lh=1.55, json_colors=True, bg="#FFFFFF"):
        self.x, self.top, self.w, self.lines, self.fs, self.lh = x, y, w, lines, fs, lh
        self.title, self.color, self.attrs, self.tid, self.jc, self.bg = title, color, attrs, tid, json_colors, bg
        self.th = 50 if title else 0
        self.h = int(self.th + 22 + len(lines) * fs * lh + 22) + 6   # the 3px border is inside the box

    def ly(self, i):
        return self.top + 3 + self.th + 22 + i * self.fs * self.lh

    def y(self, i):
        return self.ly(i) + self.fs * self.lh / 2

    def xs(self, i, prefix):
        return self.x + 33 + tw(prefix, self.fs)

    def find(self, needle, nth=0):
        return [k for k, t in enumerate(self.lines) if needle in t][nth]

    def word(self, i, w, nth=0):
        l = self.lines[i]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        return self.xs(i, l[:k]), self.ly(i), tw(w, self.fs), self.fs * self.lh

    def box(self, order, i, w, color=RED, pad=2, nth=0, width=4):
        x, y, ww, h = self.word(i, w, nth)
        return box(order, x - pad, y + 3, ww + 2 * pad, h - 6, color, width, 8)

    def mark(self, order, i, w, color, nth=0, alpha=0.22):
        x, y, ww, h = self.word(i, w, nth)
        return tint(order, x - 4, y + 4, ww + 8, h - 8, color, alpha)

    def jline(self, t):
        if not self.jc:
            return e(t).replace(" ", "&#160;")
        out = []
        for m in re.finditer(r'"(?:[^"\\]|\\.)*"(\s*:)?|-?\d+(?:\.\d+)?|true|false|null| +|.', t):
            s_ = m.group(0)
            if s_.startswith(" "):
                out.append("&#160;" * len(s_)); continue
            if s_.startswith('"'):
                c = "#0451A5" if m.group(1) else "#A31515"
            elif re.match(r"-?\d", s_):
                c = "#098658"
            elif s_ in ("true", "false", "null"):
                c = "#0000FF"
            else:
                c = INK
            out.append(f'<span style="color:{c}">{e(s_)}</span>')
        return "".join(out)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        lh = self.fs * self.lh
        rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:30px;font-family:{MONO};font-size:{self.fs}px;white-space:pre;color:{INK}">{self.jline(t) or "&#160;"}</div>' for t in self.lines)
        tt = (f'<div style="height:{self.th}px;display:flex;align-items:center;padding:0 24px;border-bottom:2px solid {LINE};font-family:{SANS};font-size:22px;font-weight:700;color:{SUB};white-space:nowrap">{e(self.title)}</div>' if self.title else "")
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;box-sizing:border-box;background:{self.bg};border:3px solid {self.color};border-radius:16px;overflow:hidden">'
                + tt + f'<div style="padding:22px 0">{rows}</div></div>')


def pretty(text):
    return json.dumps(json.loads(text), ensure_ascii=False, indent=2).split("\n")


def body_of(scene, i):
    return clean(row(scene, i)["out"]).rstrip("\n").split("\n")[-1]


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, mono=True):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    """A short label sitting on a line (a badge on the stroke, annotations.md)."""
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


LT = {BL: "#8FB3FF", OR: "#F2B66D", RED: "#FF8A80", SUB: "#E6E6E6", PUR: "#C4B2FF", TEAL: "#5FD3D9", GR: "#7EE787", MAG: "#F29AC6", GRAY: "#B8BEC9", BRN: "#E0B48A"}


def lt(c):
    """The same role color, lightened for a label drawn on a dark terminal."""
    return LT.get(c, c)


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22, w=None):
    ws = f"width:{w}px;" if w else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def mono_chip(x, y, text, color, attrs="", fs=28, fill=None, tid=None):
    idt = f' id="{tid}"' if tid else ""
    bg = fill or "#FFFFFF"
    fg = "#FFFFFF" if fill and fill != "#FFFFFF" else color
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:6px 18px;border-radius:12px;background:{bg};border:3px solid {color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap", e(text), idt + attrs)


def table(x, y, w, cols, rows, fs=26, rowh=72, head_color=SUB, attrs="", colors=None, mono_cols=()):
    """A plain table: cols = [(title, width)], rows = list of cell lists (HTML). colors[(r, c)] colors one cell."""
    colors = colors or {}
    hd = "".join(p(f"width:{cw}px;flex:none;font-size:{fs - 2}px;font-weight:700;color:{head_color}", e(t)) for t, cw in cols)
    out = [f'<div style="height:{rowh - 12}px;display:flex;flex-direction:row;align-items:center">{hd}</div>']
    for r, row_ in enumerate(rows):
        cells = ""
        for c, (cell, (t, cw)) in enumerate(zip(row_, cols)):
            col = colors.get((r, c), INK)
            fam = MONO if c in mono_cols else SANS
            cells += p(f"width:{cw}px;flex:none;padding-right:16px;box-sizing:border-box;font-family:{fam};font-size:{fs}px;line-height:1.35;color:{col};font-weight:{700 if (r, c) in colors else 400};word-break:keep-all", cell)
        out.append(f'<div style="min-height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


def code_of(key):
    return RES["code"][key].rstrip("\n").split("\n")


def ed(x, y, w, key_or_lines, a, b=None, fs=26, attrs="", tid=None, unsaved=False, squig=None, h=None, fname="main.py", lh=1.5):
    """VS Code with lines a..b (1-based, inclusive) of one main.py version. Line numbers are the file's own."""
    lines = code_of(key_or_lines) if isinstance(key_or_lines, str) else key_or_lines
    b = b or len(lines)
    return Ed(x, y, w, lines[a - 1:b], fname=fname, fs=fs, start=a, tid=tid, attrs=attrs, path="shop-api › " + fname, lang="PY",
              unsaved=unsaved, squig=squig, h=h, min_fs=18, lh=lh)


def line_no(key, needle, nth=0):
    return [k + 1 for k, l in enumerate(code_of(key)) if needle in l][nth]


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
