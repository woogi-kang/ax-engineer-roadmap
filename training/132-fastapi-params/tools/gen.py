"""Generates every slide of the deck "경로와 쿼리 매개변수" (FastAPI 4강) and slides/deck.json.

Story: 3강 ended with ~/shop-api answering GET / and GET /products. A student who wants one product calls /products/1 and gets
404, then writes one function per product (/products/1, /products/2 ...), which works until there are 100 products or a price filter.
Part 1: that wall and the big picture (an address has a path part and a query part; FastAPI hands each to a function
parameter). Part 2: the path parameter {product_id}, its name pair with the function, the for loop, the 200 for a missing
product. Part 3: what the type hint does (without it product_id is the string "3"; with : int FastAPI converts and checks),
next to 1강's hints and React 4강's TypeScript. Part 4: reading a 422 (detail: type, loc, msg, input). Part 5: the query
parameter maxPrice (int | None = None, optional versus required, the comprehension, 422 in the query). Part 6: path or
query, and the /docs parameter boxes (reconstructed from the real openapi.json). Part 7: errors and traps. Part 8: real
situations with 2강's curl lines. Then trouble, recap, the end code.

Every terminal line is real: tools/demo.py ran uv 0.14.0, Python 3.15.3, FastAPI 0.168.3 (fastapi dev), curl 8.5.0 and
zsh 5.9 and saved tools/out/res.json. Paths read /Users/haneul/shop-api; the Date header is the time of that run.
2강's lines come from ../130-http-rest/tools/out/res.json (its own real run).

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md and references read for 2강, kept here):
1. one focal object per slide: the code, the terminal or the diagram; everything else is a satellite
2. terms are labelled where they are, with leader tags, pen marks and same-color pairs, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide (2강's colors): client blue, server green, request orange, response teal,
   headers purple, errors red. New for this deck: the path part and path parameter take request orange, the query part
   and query parameter take header purple (as on 2강's address slide), the type hint takes magenta (1강's hint color).
5. a comparison changes one thing (no hint and : int, default and no default, {product_id} and {id})
6. direction shows transfer: a value travels from the address into the function's parameter
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith(".html"):
        os.remove(os.path.join(OUT, f))
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
R2 = json.load(open(os.path.join(HERE, "..", "..", "130-http-rest", "tools", "out", "res.json")))   # 2강's real run
SC = RES["scenes"]
CODE = RES["code"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = SLATE         # backend chapters' eyebrow color
CLI, SRV, REQ, RESP, HDR = BL, GR, OR, TEAL, PUR
PATHC, QRYC, HINT = OR, PUR, MAG      # path part / path parameter, query part / query parameter, type hint
CW = "#F6F5F1"
V = {k: v for k, v in (l.split()[:2] for l in RES["versions"]["packages"])}
VERS = f"FastAPI {V['fastapi']}, Pydantic {V['pydantic']}, Uvicorn {V['uvicorn']}, uv 0.14.0, Python 3.15.3, curl 8.5.0"
CURLN = f" 터미널 출력은 uv run fastapi dev로 실행한 서버에 curl을 실제로 보내서 받은 결과예요({VERS}). 프로젝트 경로만 /Users/haneul/shop-api로 바꿨고, 뒤에 나오는 터미널도 같은 방법으로 실행했어요."
ONELINE = " 응답 본문은 원래 한 줄인데 화면 폭에 맞춰 쉼표 뒤에서 줄을 나눴어요. 뒤에 나오는 긴 응답도 같은 방법으로 나눴어요."

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string, measured in Chromium: ASCII 0.6 em, Hangul (Noto Sans KR) 0.92 em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


def sw(s, fs):
    """Rough width of a Noto Sans KR string (bold): Hangul 1.0 em, digits and letters 0.6 em, space 0.28 em."""
    return sum(fs * (1.0 if '가' <= ch <= '힣' else (0.28 if ch == " " else 0.6)) for ch in s)


FITS = []   # (slide, text, width, room) for every nowrap label measured; gen prints any that do not fit
TABLES = []
GEOM = []   # (slide, kind, x, y, w, h) of every terminal and editor box, checked at the end


def room_check(sid, text, w, room):
    if w > room:
        FITS.append((sid, text, round(w), round(room)))


ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\")


def clean(t):
    """The text a terminal shows: colors and links removed, progress lines collapsed to their last state."""
    return "\n".join(l.rstrip("\r").split("\r")[-1] for l in ANSI.sub("", t).split("\n"))


def step(scene, cmd, nth=0):
    """The row of a scene whose command is cmd (nth match)."""
    hits = [r for r in SC[scene] if r.get("cmd") == cmd]
    return hits[nth]


def cmdout(scene, cmd, nth=0):
    r = step(scene, cmd, nth)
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
        elif l.startswith("curl: ") or l.startswith("zsh: "):
            rows.append(("err", l))
        else:
            if not l.strip():
                in_head = False
            rows.append(("out", l))
    return rows


TC = {"cmd": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341", "info": "#C9D1D9", "lwarn": "#C9D1D9", "hdr": "#C9D1D9",
      "log": "#7EE787", "pr": "#F2C94C"}
BAR = {"info": "#39C5CF", "lwarn": "#E3B341"}      # the color of fastapi dev's level bar (INFO cyan, WARNING yellow)


def split_json(line, room, fs):
    """Breaks a long one-line JSON reply after a comma that starts a new key or item, packing as much as fits."""
    if tw(line, fs) <= room:
        return [line]
    cuts = [m.end() for m in re.finditer(r',(?=["{\[])', line)]
    out, start = [], 0
    while tw(line[start:], fs) > room:
        best = None
        for c in cuts:
            if c > start and tw(line[start:c], fs) <= room:
                best = c
        if best is None:
            break
        out.append(line[start:best])
        start = best
    out.append(line[start:])
    return out


class Term:
    """A terminal window. lines: (kind, text). kind cmd gets a gray '$ ' in front; hdr bolds the header name like curl does.
    y(i) is the center of line i, xs(i, prefix) the x where prefix ends on line i (for marks and leader tags)."""
    def __init__(self, x, y, w, lines, fs=24, title="터미널", attrs="", tid=None, lh=1.5):
        self.x, self.top, self.w, self.lines, self.fs, self.lh = x, y, w, lines, fs, lh
        self.title, self.attrs, self.tid = title, attrs, tid
        self.h = int(52 + 16 + len(lines) * fs * lh + 18)
        GEOM.append([CUR[0] if "CUR" in globals() else "", "term", self])
        for k, t in lines:
            room_check("term:" + title, t, tw(("$ " if k == "cmd" else "") + t, fs), w - 48)

    def y(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh + self.fs * self.lh / 2

    def ly(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh

    def x0(self, i):
        return self.x + 24 + (tw("$ ", self.fs) if self.lines[i][0] == "cmd" else 0)

    def xs(self, i, prefix):
        return self.x0(i) + tw(prefix, self.fs)

    def end(self, i):
        return self.xs(i, self.lines[i][1])

    def find(self, needle, nth=0):
        return [k for k, (_, t) in enumerate(self.lines) if needle in t][nth]

    def word(self, i, w, nth=0):
        l = self.lines[i][1]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        return self.xs(i, l[:k]), self.ly(i), tw(w, self.fs), self.fs * self.lh

    def box(self, order, i, w, color=RED, pad=1, nth=0, width=3):
        x, y, ww, h = self.word(i, w, nth)
        return box(order, x - pad, y + 2, ww + 2 * pad, h - 4, color, width, 8)

    def under(self, order, i, w, color=OR, nth=0, width=5):
        x, y, ww, h = self.word(i, w, nth)
        return underline(order, x, x + ww, y + h - 3, color, width)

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
            if kind in BAR:
                a, b = text.split("▕", 1)
                body = e(a).replace(" ", "&#160;") + f'<span style="color:{BAR[kind]}">▕</span>' + e(b).replace(" ", "&#160;")
            if kind == "hdr":
                nm, rest = text.split(":", 1)
                body = f'<b style="color:#FFFFFF">{e(nm)}</b>:' + e(rest).replace(" ", "&#160;")
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TC[kind]}", body) + "</div>")
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
                f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB;white-space:nowrap", e(self.title)) + '</div>'
                + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def fit(lines, w, fs, min_fs=16):
    """Largest font size (<= fs) at which every line fits a terminal w wide."""
    while fs > min_fs:
        if max(tw(("$ " if k == "cmd" else "") + t, fs) for k, t in lines) <= w - 52:
            break
        fs -= 1
    return fs


def out_rows(out, w, fs):
    """Rows of an output with long JSON lines broken after commas so they fit a terminal w wide."""
    rows = []
    for k, t in kinds(out):
        if k == "out" and t.startswith(("{", "[")):
            rows += [("out", s) for s in split_json(t, w - 52, fs)]
        else:
            rows.append((k, t))
    return rows


def cterm(x, y, w, scene, cmd, fs=24, title="요청을 보내는 터미널", attrs="", tid=None, keep=None, nth=0, min_fs=18):
    """A terminal with one real command and its output (long JSON broken after commas, say so in the notes)."""
    c, out, _ = cmdout(scene, cmd, nth)
    rows = None
    for f in range(fs, min_fs - 1, -1):
        rows = [("cmd", c)] + (out_rows(out, w, f) if out else [])
        if keep:
            rows = keep(rows)
        if fit(rows, w, f, f) == f or f == min_fs:
            fs = f
            break
    return Term(x, y, w, rows, fs, title, attrs, tid)


def server_rows(lines):
    rows = []
    for l in lines:
        if "▕" in l:
            rows.append(("lwarn" if "WatchFiles detected changes" in l else "info", l))
        elif l.startswith("product_id:"):
            rows.append(("pr", l))
        else:
            rows.append(("out", l))
    return rows


def sterm(x, y, w, lines, fs=22, title="서버 터미널 · uv run fastapi dev", attrs="", tid=None):
    """The server's terminal: each request shows up as one log line."""
    rows = server_rows(lines)
    fs = fit(rows, w, fs)
    return Term(x, y, w, rows, fs, title, attrs, tid)


def code_lines(state):
    return CODE[state].rstrip("\n").split("\n")


def lno(state, needle, nth=0):
    """1-based line number of the first line of CODE[state] containing needle."""
    return [k + 1 for k, l in enumerate(code_lines(state)) if needle in l][nth]


def ed(x, y, w, state, a, b, fs=30, **kw):
    """VS Code editor showing lines a..b (1-based, inclusive) of the real main.py of a state."""
    ls = code_lines(state)[a - 1:b]
    kw.setdefault("folder", "shop-api")
    return Ed(x, y, w, ls, "main.py", fs, start=a, lang="PY", **kw)


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    """A short label sitting on a line (a badge on the stroke, annotations.md)."""
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


LT = {BL: "#8FB3FF", OR: "#F2B66D", RED: "#FF8A80", SUB: "#E6E6E6", PUR: "#C4B2FF", TEAL: "#5FD3D9", GR: "#7EE787", MAG: "#F29AC6", GRAY: "#B8BEC9"}


def lt(c):
    """The same role color, lightened for a label drawn on a dark terminal or editor."""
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


def table(x, y, w, cols, rows, fs=26, rowh=72, head_color=SUB, attrs="", colors=None, mono_cols=(), row_attrs=None):
    """A plain table: cols = [(title, width)], rows = list of cell lists (HTML). colors[(r, c)] colors one cell."""
    colors = colors or {}
    hd = "".join(p(f"width:{cw}px;flex:none;font-size:{fs - 2}px;font-weight:700;color:{head_color}", e(t)) for t, cw in cols)
    out = [f'<div style="height:{rowh - 12}px;display:flex;flex-direction:row;align-items:center">{hd}</div>']
    for r, row in enumerate(rows):
        cells = ""
        for c, (cell, (t, cw)) in enumerate(zip(row, cols)):
            col = colors.get((r, c), INK)
            fam = MONO if c in mono_cols else SANS
            cells += p(f"width:{cw}px;flex:none;padding-right:16px;box-sizing:border-box;font-family:{fam};font-size:{fs}px;line-height:1.35;color:{col};font-weight:{700 if (r, c) in colors else 400};word-break:keep-all", cell)
        ra = (row_attrs or {}).get(r, "")
        out.append(f'<div{ra} style="min-height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
    est = y + rowh - 12
    for row in rows:
        n = 1
        for c, (cell, (t, cw)) in enumerate(zip(row, cols)):
            plain = html.unescape(re.sub(r"<[^>]+>", "", cell))
            wdt = (tw if c in mono_cols else sw)(plain, fs)
            n = max(n, int(wdt // max(1, cw - 16)) + 1)
        est += max(rowh, n * fs * 1.35 + 8)
    TABLES.append((CUR[0], y, round(est)))
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


def C(text, color, attrs=""):
    """An inline colored code token inside sans text."""
    return f'<span{attrs} style="font-family:{MONO};font-weight:700;color:{color}">{e(text)}</span>'


_Ed = Ed


class Ed(_Ed):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        GEOM.append([CUR[0], "editor", self])


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
for sid, kind, b in GEOM:
    x, y, w, h = (b.x, b.top, b.w, b.h) if kind == "term" else (b.left, b.top, b.w, b.h)
    html_ = open(os.path.join(OUT, sid + ".html")).read() if os.path.exists(os.path.join(OUT, sid + ".html")) else ""
    floor = 960 if 'id="why"' in html_ else 1040
    if y + h > floor or x + w > 1824 or x < 96:
        print("box out of room:", sid, kind, (x, y, w, h), "bottom", y + h, "floor", floor)
for i, (s1, k1, b1) in enumerate(GEOM):
    for s2, k2, b2 in GEOM[i + 1:]:
        if s1 != s2:
            continue
        r1 = ((b1.x if k1 == "term" else b1.left), b1.top, b1.w, b1.h)
        r2 = ((b2.x if k2 == "term" else b2.left), b2.top, b2.w, b2.h)
        if r1[0] < r2[0] + r2[2] and r2[0] < r1[0] + r1[2] and r1[1] < r2[1] + r2[3] and r2[1] < r1[1] + r1[3]:
            print("boxes overlap:", s1, k1, r1, k2, r2)
if FITS:
    print("labels wider than their room:")
    for f in FITS:
        print("  ", f)
if os.environ.get("GEOM"):
    for t_ in TABLES:
        print("table", t_)
    for sid, kind, b in GEOM:
        x = b.x if kind == "term" else b.left
        print(f"{sid:12s} {kind:6s} x={x:5.0f} y={b.top:5.0f} w={b.w:5.0f} h={b.h:5.0f} bottom={b.top + b.h:5.0f} fs={b.fs}")
