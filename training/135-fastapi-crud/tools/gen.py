"""Generates every slide of the deck "상품 CRUD와 REST" (FastAPI 7강) and slides/deck.json.

Story: 6강 ended with a product API that can only be read (GET /products, GET /products/{product_id}) and orders that check the
product. The admin wants to add 지우개, take 볼펜 off sold out and drop 가위: today that means editing the products list in
main.py and saving (fastapi dev reloads). The admin cannot touch code, so the admin screen needs addresses to call.
Part 1: why, the picture, CRUD = method = SQL on /products and /products/{product_id} (2강's table again).
Part 2: ProductIn and Product, POST /products 201, model_dump() (what print shows, and the 500 without it), an id sent by the
client is dropped. Part 3: PUT replaces all fields (dict update), 422 missing, PATCH not built (405). Part 4: DELETE 204,
404 the second time, the number clash of len(products) + 1, next_product_id. Part 5: the same three lines in read, replace and
delete, and /docs (a redrawing from the real openapi.json). Part 6: errors. Part 7: the admin's day, an order for the
dropped product (400 from 6강's code), and the restart that brings the old list back (8강 PostgreSQL next). Wrap-up.

Every terminal line is real: tools/demo.py ran FastAPI 0.168.3 (fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2,
Uvicorn 0.58.0) with `uv run fastapi dev` on uv 0.14.0 and Python 3.15.3, and curl 8.5.0, and saved tools/out/res.json.
The Date header is the time of that run. Paths show /Users/haneul. Long JSON lines are broken after each product (notes say so).

Layout rules (Stageshow skill, github.com/benjitaylor/skills, fetched 2026-12-21: SKILL.md, references/craft.md and
annotations.md read in full, framing.md and teaching.md skimmed; motion, verify and review were not read for this deck):
1. one focal object per slide: the code, the terminal or the diagram; everything else is a satellite
2. terms are labelled with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide (same as 2강): client blue, server green, request orange, response teal,
   headers purple, body magenta, errors red. In code: ProductIn (what the client sends) magenta, Product (what goes back) teal,
   the id the server picks green
5. a comparison changes one thing (len(products) + 1 and next_product_id, PUT and PATCH, a 204 with and without a body)
6. direction shows transfer: requests go right as solid lines, responses come back as dashed lines
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SC = RES["scenes"]
CODE = RES["code"]
V = RES["versions"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = SLATE         # backend chapters' eyebrow color
CLI, SRV, REQ, RESP, HDR, BODY = BL, GR, OR, TEAL, PUR, MAG   # one color per role on every slide
MIN, MOUT, MID = BODY, RESP, SRV                              # ProductIn, Product, the id the server picks
CW = "#F6F5F1"
VER = (f"FastAPI {V['fastapi']}, Pydantic {V['pydantic']}, Uvicorn {V['uvicorn']}, {V['python']}, "
       f"{V['uv'].split(' (')[0]}, {V['curl'].split(' (')[0]}")
REALN = f" 강의에 나오는 출력은 {VER}에서 실제로 실행한 결과예요. 서버는 uv run fastapi dev로 실행했고, 경로는 /Users/haneul로 맞췄어요."
SPLITN = " 상품 목록의 JSON은 읽기 쉽게 상품마다 줄을 나눴어요. 실제 터미널에는 한 줄로 길게 나와요. 10쪽부터는 응답 헤더를 빼고 상태 줄과 본문만 옮긴 장이 있어요."

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string, measured in Chromium: ASCII 0.6 em, Hangul (Noto Sans KR) 0.92 em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


def twr(s, fs):
    """Width when the browser rounds each letter to whole pixels (Linux, Windows): the wider of that and tw()."""
    return sum(max(fs * k, round(fs * k)) for k in (0.92 if '가' <= ch <= '힣' else 0.6 for ch in s))


def sw(s, fs):
    """Rough width of Noto Sans KR text: Hangul 1 em, digits and letters 0.56 em, a space 0.26 em."""
    return sum(fs * (1.0 if '가' <= ch <= '힣' else (0.26 if ch == " " else 0.56)) for ch in s)


ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\")
WARN = []


def room(sid, bottom, limit=956):
    """Layout check: content must end above the "why" line (976) or the slide edge."""
    if bottom > limit:
        WARN.append(f"{sid}: bottom {bottom:.0f} > {limit}")


def clean(t):
    return "\n".join(l.rstrip("\r").split("\r")[-1] for l in ANSI.sub("", t).split("\n"))


def rows_of(scene):
    return [r for r in SC[scene] if "cmd" in r]


def R(scene, i):
    """(cmd, out, server lines) of the i-th request of a scene. A 204 keeps the empty line under its headers."""
    r = rows_of(scene)[i]
    out = clean(r["out"]).rstrip("\n")
    if re.match(r"HTTP/1\.1 204", out):
        out += "\n"
    return r["cmd"], out, [clean(l) for l in r.get("server", [])]


def saves(scene):
    return [r for r in SC[scene] if "save" in r]


def jsplit(line):
    """A long JSON line broken after each object (`},{` ), the commas kept."""
    if "},{" not in line:
        return [line]
    parts = line.split("},{")
    return [parts[0] + "},"] + ["{" + x + "}," for x in parts[1:-1]] + ["{" + parts[-1]]


def kinds(out, split=True):
    """(kind, text) rows for a curl output: status lines ok/err, header lines hdr, JSON lines split per object."""
    rows, in_head = [], False
    for l in out.split("\n"):
        if re.match(r"HTTP/1\.[01] [23]", l):
            rows.append(("ok", l)); in_head = True
        elif re.match(r"HTTP/1\.[01] [45]", l):
            rows.append(("err", l)); in_head = True
        elif in_head and re.match(r"[A-Za-z-]+: ", l):
            rows.append(("hdr", l))
        elif l.startswith("curl: "):
            rows.append(("err", l))
        else:
            if l.strip() == "":
                in_head = False
            for s in (jsplit(l) if split else [l]):
                rows.append(("out", s))
    return rows


def headless(rows):
    """Keeps the command, the status line and the body (the notes say the headers were cut)."""
    return [r for r in rows if r[0] != "hdr"]


TC = {"cmd": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341", "hdr": "#C9D1D9", "req": "#F2B66D", "info": "#C9D1D9", "lwarn": "#C9D1D9", "lerr": "#C9D1D9"}
# fastapi dev draws a colored bar in front of each server log line (the level), the text itself keeps the terminal's color
BAR = {"info": "#39C5CF", "lwarn": "#E3B341", "lerr": "#FF7B72"}


def barkind(l):
    """The level of a log line, as the bar's color was in the real terminal (4xx and 5xx request lines are info too)."""
    return "lerr" if "Exception in ASGI application" in l else "lwarn" if "WatchFiles detected changes" in l else "info"


class Term:
    """A terminal window. lines: (kind, text). kind cmd gets a gray '$ ' in front; hdr bolds the header name like curl does.
    y(i) is the center of line i, xs(i, prefix) the x where prefix ends on line i (for marks and leader tags)."""
    def __init__(self, x, y, w, lines, fs=24, title="터미널", attrs="", tid=None, lh=1.5):
        self.x, self.top, self.w, self.lines, self.fs, self.lh = x, y, w, lines, fs, lh
        self.title, self.attrs, self.tid = title, attrs, tid
        self.h = int(52 + 16 + len(lines) * fs * lh + 18)
        self.bottom = self.top + self.h
        over = [t for k, t in lines if tw(("$ " if k == "cmd" else "") + t, fs) > w - 48]
        if over:
            WARN.append(f"term '{title}' fs {fs}: too wide → {over[0][:50]}")

    def y(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh + self.fs * self.lh / 2

    def ly(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh

    def x0(self, i):
        return self.x + 24 + (tw("$ ", self.fs) if self.lines[i][0] == "cmd" else 0)

    def xs(self, i, prefix):
        return self.x0(i) + tw(prefix, self.fs)

    def find(self, needle, nth=0):
        return [k for k, (_, t) in enumerate(self.lines) if needle in t][nth]

    def word(self, i, w, nth=0):
        l = self.lines[i][1]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        return self.xs(i, l[:k]), self.ly(i), tw(w, self.fs), self.fs * self.lh

    def box(self, order, i, w, color=RED, nth=0, width=3):
        """A pen box around a word: roomy next to a space, tight next to another letter so the line does not cross it."""
        x, y, ww, h = self.word(i, w, nth)
        l, k = self.lines[i][1], -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        a = 5 if k == 0 or l[k - 1] == " " else 1
        b = 5 if k + len(w) == len(l) or l[k + len(w)] == " " else 1
        hh = min(h, self.fs * 1.5)
        return box(order, round(x - a, 1), round(y + (h - hh) / 2 + 2, 1), round(ww + a + b, 1), round(hh - 4, 1), lt(color), width, 8)

    def under(self, order, i, w, color=OR, nth=0, width=5):
        x, y, ww, h = self.word(i, w, nth)
        return underline(order, x, x + ww, y + h / 2 + min(h / 2, self.fs * 0.8) - 3, lt(color), width)

    def mark(self, order, i, w, color, nth=0, alpha=0.38):
        x, y, ww, h = self.word(i, w, nth)
        hh = min(h, self.fs * 1.5)
        return tint(order, x - 4, y + (h - hh) / 2 + 3, ww + 8, hh - 6, color, alpha, dark=True)

    def end(self, i):
        return self.xs(i, self.lines[i][1])

    def stretch(self, h):
        """Opens the line spacing until the window is h tall (two terminals side by side, or a short slide)."""
        self.h, self.bottom = int(h), self.top + int(h)
        self.lh = (h - 86) / (len(self.lines) * self.fs)
        return self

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
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TC[kind]}", body) + "</div>")
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
                f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB;white-space:nowrap", e(self.title)) + '</div>'
                + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def fit(lines, w, fs, min_fs=15):
    """Largest font size (<= fs) at which every line fits a terminal w wide."""
    while fs > min_fs:
        if max(twr(("$ " if k == "cmd" else "") + t, fs) for k, t in lines) <= w - 52:
            break
        fs -= 1
    return fs


CLIENT = "요청을 보내는 터미널"
SERVER = "서버 터미널 · uv run fastapi dev"


def cterm(x, y, w, scene, idx, fs=24, title=CLIENT, attrs="", tid=None, keep=None, min_fs=15):
    """A terminal with real commands and their outputs. idx: one request index or a list of them."""
    rows = []
    for i in ([idx] if isinstance(idx, int) else idx):
        cmd, out, _ = R(scene, i)
        rows += [("cmd", cmd)] + (kinds(out) if out else [])
    if keep:
        rows = keep(rows)
    return Term(x, y, w, rows, fit(rows, w, fs, min_fs), title, attrs, tid)


def skind(l):
    if "▕" in l:
        return barkind(l)
    return "err" if re.match(r"[A-Za-z]+Error: ", l) else "out"


def sterm(x, y, w, lines, fs=22, title=SERVER, attrs="", tid=None, min_fs=15):
    """The server's terminal: one log line per request, reload lines, prints and tracebacks."""
    rows = [(skind(l), l) if not l.startswith("(") else ("dim", l) for l in lines]
    return Term(x, y, w, rows, fit(rows, w, fs, min_fs), title, attrs, tid)


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


LT = {BL: "#8FB3FF", OR: "#F2B66D", RED: "#FF8A80", SUB: "#E6E6E6", PUR: "#C4B2FF", TEAL: "#5FD3D9", GR: "#7EE787", MAG: "#F29AC6", GRAY: "#B8BEC9"}


def lt(c):
    return LT.get(c, c)


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22, w=None):
    ws = f"width:{w}px;" if w else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def table(x, y, w, cols, rows, fs=26, rowh=72, head_color=SUB, attrs="", colors=None, mono_cols=(), dimrows=()):
    """A plain table: cols = [(title, width)], rows = list of cell lists. colors[(r, c)] colors one cell."""
    colors = colors or {}
    hd = "".join(p(f"width:{cw}px;flex:none;font-size:{fs - 2}px;font-weight:700;color:{head_color}", e(t)) for t, cw in cols)
    out = [f'<div style="height:{rowh - 12}px;display:flex;flex-direction:row;align-items:center">{hd}</div>']
    for r, row in enumerate(rows):
        cells = ""
        for c, (cell, (t, cw)) in enumerate(zip(row, cols)):
            col = GRAY if r in dimrows else colors.get((r, c), INK)
            fam = MONO if c in mono_cols else SANS
            cells += p(f"width:{cw}px;flex:none;padding-right:16px;box-sizing:border-box;font-family:{fam};font-size:{fs}px;line-height:1.35;color:{col};font-weight:{700 if (r, c) in colors else 400};word-break:keep-all", cell)
        out.append(f'<div style="min-height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


def code_of(key):
    return CODE[key].rstrip("\n").split("\n")


def block(key, first, last_marker=None, n=None):
    """(start line number, lines) of a block of a code version: from the line that starts with `first`,
    n lines or up to (not including) the next blank line."""
    ls = code_of(key)
    i = next(k for k, l in enumerate(ls) if l.startswith(first))
    j = i
    if n:
        j = i + n
    else:
        while j < len(ls) and ls[j].strip():
            j += 1
    return i + 1, ls[i:j]


def PyEd(left, top, w, key, first, n=None, fs=28, fname="main.py", **kw):
    start, ls = block(key, first, n=n)
    return Ed(left, top, w, ls, fname=fname, fs=fs, start=start, lang="PY", folder="shop-api", **kw)


def why(text, order=None):
    if sw("왜 이렇게 쓰나요?", 24) + sw(text, 24) + 18 + 52 > 1480:
        WARN.append("why too long: " + text[:30])
    at = rise(order) if order else ""
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF6FA;border:2px solid #A9D7E6">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{RC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def card_note(x, y, w, h, html_, color=LINE, attrs="", bg="#FFFFFF"):
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{bg};border:2px solid {color};display:flex;flex-direction:row;align-items:center;gap:24px;padding:0 32px">'
            + html_ + '</div>')


# ---------- layout checks (no browser here: widths are computed with tw() and sw()) ----------
DARK = []          # dark boxes (terminals, editors) of the slide being built: (x, y, w, h)
_W, _tag, _label, _ed_init = W, tag, label, Ed.__init__


def W(sid, parts, notes, section=None):
    for w_ in [x for x in WARN if x.startswith("@")]:
        WARN.remove(w_)
        WARN.append(sid + w_[1:])
    DARK.clear()
    return _W(sid, parts, notes, section)


def _inside(x, y):
    return next(((bx, by, bw, bh) for bx, by, bw, bh in DARK if bx <= x <= bx + bw and by <= y <= by + bh), None)


def tag(x, y, text, color, order=None, size=28, lead=True, w=None, mono=False, attrs=""):
    width = w or (tw if mono else sw)(("← " if lead else "") + text, size)
    d = _inside(x, y)
    right = (d[0] + d[2] - 16) if d else 1840
    if x + width > right:
        WARN.append(f"@: tag '{text[:24]}' ends at {x + width:.0f} > {right:.0f}")
    return _tag(x, y, text, color, order, size, lead, w, mono, attrs)


def _ed_init2(self, *a, **k):
    _ed_init(self, *a, **k)
    DARK.append((self.left, self.top, self.w, self.h))
    room_w = self.w - self.gut - 28
    for l in self.lines:
        if tw(l, self.fs) > room_w:
            WARN.append(f"@: editor line too wide at fs {self.fs}: {l.strip()[:40]}")


Ed.__init__ = _ed_init2
_term_init = Term.__init__


def _term_init2(self, *a, **k):
    _term_init(self, *a, **k)
    DARK.append((self.x, self.top, self.w, self.h))


Term.__init__ = _term_init2

exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
for w_ in WARN:
    print("WARN", w_)
