"""Generates every slide of the deck "HTTP와 REST 기초" (2강) and slides/deck.json.

Story: 92 served products.json with `uv run python -m http.server 8000` and 99 fetched it from a Next server. That server
only hands out files: asking it to take an order (curl -X POST) gets 501 Unsupported method. Before FastAPI (106~) the
students need words for what travels between a client and a server. The deck uses a small practice server
(../shop_server.py, Python standard library, port 8000) that students download with curl -O and start with
`uv run shop_server.py` in ~/http-lab. Part 1: why and the big picture. Part 2: reading a request and a response with curl,
-i and -v, the parts of an address. Part 3: methods on /orders (POST 201 + Location, PATCH, PUT, DELETE 204, 404, 405).
Part 4: status codes in five groups and who fixes a 4xx or a 5xx. Part 5: headers, Content-Type and 415, the query
string, curl --json next to the long form. Part 6: REST, nouns for addresses and methods for the work. Part 7: the same
requests with fetch in Node (92, 99). Part 8: errors. Part 9: real situations. Then trouble, recap, cheatsheet.

Every terminal line is real: tools/demo.py ran curl 8.5.0, uv 0.14.0 with Python 3.15.3, zsh 5.9 and Node v26.15.1
against the practice server and saved tools/out/res.json. The Date header is the time of that run.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: the request, the response or the diagram; everything else is a satellite
2. terms are labelled on the terminal with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide: client blue, server green, request orange, response teal, headers purple,
   body magenta, errors red
5. a comparison changes one thing (with and without -H, PUT and PATCH, verbs and nouns)
6. direction shows transfer: requests go right as solid lines, responses come back as dashed lines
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
SC = RES["scenes"]
NR = RES["node"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = SLATE         # backend chapters' eyebrow color
CLI, SRV, REQ, RESP, HDR, BODY = BL, GR, OR, TEAL, PUR, MAG   # one color per role on every slide
CW = "#F6F5F1"
CURLN = " 출력은 연습 서버(shop_server.py)를 uv 0.14.0과 Python 3.15.3으로 켜고 curl 8.5.0으로 실제로 보낸 결과예요. Mac의 curl은 버전이 달라서 -v의 * 줄이 조금 다를 수 있어요."
NODEN = " 출력은 Node 26.15.1에서 node main.js를 실제로 실행한 결과이고, 코드는 저장할 때 Prettier가 정리한 모양이에요."

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string, measured in Chromium: ASCII 0.6 em, Hangul (Noto Sans KR) 0.92 em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\")


def clean(t):
    """The text a terminal shows: colors and links removed, progress lines collapsed to their last state."""
    return "\n".join(l.rstrip("\r").split("\r")[-1] for l in ANSI.sub("", t).split("\n"))


def cmdout(scene, i):
    r = SC[scene][i]
    return r["cmd"], clean(r["out"]).rstrip("\n"), r.get("server", [])


def kinds(out):
    """(kind, text) rows for an output: status lines ok/err, header lines hdr (bold name), -v lines, the rest out."""
    rows, in_head = [], False
    for l in out.split("\n"):
        s = l[2:] if l[:2] in ("> ", "< ") else l
        if re.match(r"HTTP/1\.[01] [23]", s):
            rows.append(("ok", l)); in_head = True
        elif re.match(r"HTTP/1\.[01] [45]", s):
            rows.append(("err", l)); in_head = True
        elif l.startswith("* ") or l.startswith("*   "):
            rows.append(("dim", l))
        elif in_head and re.match(r"[A-Za-z-]+: ", s):
            rows.append(("hdr", l))
        elif l.startswith("> ") and re.match(r"[A-Z]+ /", l[2:]):
            rows.append(("req", l)); in_head = True
        elif l.startswith("curl: ") or l.startswith("zsh: "):
            rows.append(("err", l))
        else:
            if l.strip() in ("", ">", "<"):
                in_head = False
            rows.append(("out", l))
    return rows


TC = {"cmd": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341", "hdr": "#C9D1D9", "req": "#F2B66D", "log": "#7EE787"}


class Term:
    """A terminal window. lines: (kind, text). kind cmd gets a gray '$ ' in front; hdr bolds the header name like curl does.
    y(i) is the center of line i, x(i, prefix) the x where prefix ends on line i (for marks and leader tags)."""
    def __init__(self, x, y, w, lines, fs=24, title="터미널", attrs="", tid=None, lh=1.5):
        self.x, self.top, self.w, self.lines, self.fs, self.lh = x, y, w, lines, fs, lh
        self.title, self.attrs, self.tid = title, attrs, tid
        self.h = int(52 + 16 + len(lines) * fs * lh + 18)

    def y(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh + self.fs * self.lh / 2

    def ly(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh

    def x0(self, i):
        return self.x + 24 + (tw("$ ", self.fs)  if self.lines[i][0] == "cmd" else 0)

    def xs(self, i, prefix):
        return self.x0(i) + tw(prefix, self.fs) 

    def word(self, i, w, nth=0):
        l = self.lines[i][1]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        return self.xs(i, l[:k]), self.ly(i), tw(w, self.fs) , self.fs * self.lh

    def box(self, order, i, w, color=RED, pad=1, nth=0, width=3):
        x, y, ww, h = self.word(i, w, nth)
        return box(order, x - pad, y + 2, ww + 2 * pad, h - 4, color, width, 8)

    def under(self, order, i, w, color=OR, nth=0, width=5):
        x, y, ww, h = self.word(i, w, nth)
        return underline(order, x, x + ww, y + h - 3, color, width)

    def mark(self, order, i, w, color, nth=0, alpha=0.38):
        x, y, ww, h = self.word(i, w, nth)
        return tint(order, x - 4, y + 3, ww + 8, h - 6, color, alpha)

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
                pfx = text[:2] if text[:2] in ("< ", "> ") else ""
                nm, rest = text[len(pfx):].split(":", 1)
                body = e(pfx).replace(" ", "&#160;") + f'<b style="color:#FFFFFF">{e(nm)}</b>:' + e(rest).replace(" ", "&#160;")
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TC[kind]}", body) + "</div>")
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
                f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB;white-space:nowrap", e(self.title)) + '</div>'
                + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def fit(lines, w, fs, min_fs=16, cmd_pad=True):
    """Largest font size (<= fs) at which every line fits a terminal w wide."""
    while fs > min_fs:
        room = w - 48 - 4
        if max(tw(("$ " if k == "cmd" else "") + t, fs)  for k, t in lines) <= room:
            break
        fs -= 1
    return fs


def cterm(x, y, w, scene, i, fs=24, title="터미널 · http-lab", attrs="", tid=None, keep=None, drop_date=False, min_fs=16):
    """A terminal with one real command and its output. keep(rows) may cut rows (say so in the notes)."""
    cmd, out, _ = cmdout(scene, i)
    rows = [("cmd", cmd)] + (kinds(out) if out else [])
    if keep:
        rows = keep(rows)
    fs = fit(rows, w, fs, min_fs)
    return Term(x, y, w, rows, fs, title, attrs, tid)


def sterm(x, y, w, lines, fs=22, title="서버 터미널 · uv run shop_server.py", attrs="", tid=None):
    """The server's terminal: each request shows up as one log line."""
    rows = [("log" if '" 2' in l else ("err" if re.search(r'" [45]\d\d ', l) else "out"), l) for l in lines]
    fs = fit(rows, w, fs)
    return Term(x, y, w, rows, fs, title, attrs, tid)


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


LT = {BL: "#8FB3FF", OR: "#F2B66D", RED: "#FF8A80", SUB: "#E6E6E6", PUR: "#C4B2FF", TEAL: "#5FD3D9", GR: "#7EE787", MAG: "#F29AC6", GRAY: "#B8BEC9"}


def lt(c):
    """The same role color, lightened for a label drawn on a dark terminal."""
    return LT.get(c, c)


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22, w=None):
    ws = f"width:{w}px;" if w else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def code_card(x, y, w, lines, fs=34, attrs="", tid=None, title="main.js", lang="JS", path=None):
    lh = fs * 1.55
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    idt = f' id="{tid}"' if tid else ""
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:36px;font-family:{MONO};font-size:{fs}px;white-space:pre;color:{SY["punc"]}"><span style="white-space:pre">{l or "&#160;"}</span></div>' for l in lines)
    tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
           f'<div style="height:{ED_TABH - 8}px;min-width:280px;box-sizing:border-box;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
           + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3E9FD6", lang) + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(title)) + '</div>'
           + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(path or "")) + '</div>')
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def S(c, t):
    return f'<span style="color:{SY[c]}">{e(t)}</span>'


def mono_chip(x, y, text, color, attrs="", fs=28, fill=None, tid=None):
    """A colored token (method name, status code) on the slide ground."""
    idt = f' id="{tid}"' if tid else ""
    bg = fill or "#FFFFFF"
    fg = "#FFFFFF" if fill and fill != "#FFFFFF" else color
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:6px 18px;border-radius:12px;background:{bg};border:3px solid {color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap", e(text), idt + attrs)


def table(x, y, w, cols, rows, fs=26, rowh=72, head_color=SUB, attrs="", colors=None, mono_cols=()):
    """A plain table: cols = [(title, width)], rows = list of cell lists. colors[(r, c)] colors one cell."""
    colors = colors or {}
    hd = "".join(p(f"width:{cw}px;flex:none;font-size:{fs - 2}px;font-weight:700;color:{head_color}", e(t)) for t, cw in cols)
    out = [f'<div style="height:{rowh - 12}px;display:flex;flex-direction:row;align-items:center">{hd}</div>']
    for r, row in enumerate(rows):
        cells = ""
        for c, (cell, (t, cw)) in enumerate(zip(row, cols)):
            col = colors.get((r, c), INK)
            fam = MONO if c in mono_cols else SANS
            cells += p(f"width:{cw}px;flex:none;padding-right:16px;box-sizing:border-box;font-family:{fam};font-size:{fs}px;line-height:1.35;color:{col};font-weight:{700 if (r, c) in colors else 400};word-break:keep-all", cell)
        out.append(f'<div style="min-height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
