"""Generates every slide of the deck "PostgreSQL에 저장하기" (FastAPI 8강) and slides/deck.json.

Story: 7강 ended with a full product CRUD kept in two Python lists. Saving main.py makes `fastapi dev` restart the server
process, and the 지우개 just registered and its order are gone. The lists live only in that process's memory; 1강's
orders.json file is not a fix once many requests write at once. Docker와 데이터베이스 4강 gave the reason for a database.
Part 1: the lost data. Part 2: the big picture (curl, FastAPI, psycopg, PostgreSQL) and one connection per request.
Part 3: my-pg, shop.sql (two tables, IDENTITY, REFERENCES), `uv add "psycopg[binary]"`, the DSN. Part 4: get_conn with
`yield` and `conn=Depends(get_conn)`. Part 5: every route function turned into SQL (PRODUCT_COLS with AS "soldOut", %s,
RETURNING, fetchone/fetchall) and %s against an f-string. Part 6: one request = one with block = one transaction, and the
foreign key error caught with 1강's try/except. Part 7: errors. Part 8: real situations. Then trouble and recap.

Every terminal line is real: tools/demo.py ran uv 0.14.0, Python 3.15.3, FastAPI 0.168.3 (fastapi dev), psycopg 3.3.10
and curl 8.7.1 against a postgres:18 container (PostgreSQL 18.6) and saved tools/out/res.json. The server ran in a pseudo
terminal, so its log has fastapi dev's level bar (▕). Ports, the container's name and paths are written as the student's
(8000, 5432, my-pg, /Users/haneul).

Layout rules (Stageshow, as in 130's gen.py):
1. one focal object per slide: the code, the terminal or the diagram; everything else is a satellite
2. terms are labelled on the code with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide: client blue, server green, request orange, response teal, headers purple,
   body magenta, errors red, and two new roles for this deck: the connection (psycopg) slate, the database and its SQL brown
5. a comparison changes one thing (yield and return, with and without the double quotes, f-string and %s)
6. direction shows transfer: requests go right as solid lines, answers come back as dashed lines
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
CODE = RES["code"]
S135 = CODE["s135"].rstrip("\n").split("\n")
S136 = CODE["s136"].rstrip("\n").split("\n")
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = SLATE         # backend chapters' eyebrow color
CLI, SRV, REQ, RESP, HDR, BODY = BL, GR, OR, TEAL, PUR, MAG   # one color per role on every slide (as in 2강)
CONN, DB = "#56657A", "#8C5A2B"                               # new in this deck: the psycopg connection, the database and SQL
CW = "#F6F5F1"
V = RES["versions"]
# said once, on slide 3
REALN = (" 강의에 나오는 터미널 출력은 uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, psycopg 3.3.10, curl 8.7.1과 postgres:18 컨테이너(PostgreSQL 18.6)로"
         " 실제로 실행한 결과예요. 경로는 /Users/haneul로 바꿔 적었어요.")

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string, measured in Chromium: ASCII 0.6 em, Hangul (Noto Sans KR) 0.92 em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


def twr(s, fs):
    """Width when the browser rounds each letter to whole pixels (Linux, Windows): the wider of that and tw()."""
    return sum(max(fs * k, round(fs * k)) for k in (0.92 if '가' <= ch <= '힣' else 0.6 for ch in s))


ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\")


def clean(t):
    """The text a terminal shows: colors and links removed, progress lines collapsed to their last state."""
    return "\n".join(l.rstrip("\r").split("\r")[-1].rstrip() for l in ANSI.sub("", t).replace("\r\n", "\n").split("\n"))


def row_of(scene, cmd_start, nth=0):
    hits = [r for r in SC[scene] if "cmd" in r and r["cmd"].startswith(cmd_start)]
    return hits[nth]


def cmdout(scene, cmd_start, nth=0):
    r = row_of(scene, cmd_start, nth)
    return r["cmd"], clean(r["out"]).rstrip("\n"), r.get("server", [])


def kinds(out):
    """(kind, text) rows for an output: status lines ok/err, header lines hdr, psql notices dim, the rest out."""
    rows, in_head = [], False
    for l in out.split("\n"):
        if re.match(r"HTTP/1\.[01] [23]", l):
            rows.append(("ok", l)); in_head = True
        elif re.match(r"HTTP/1\.[01] [45]", l):
            rows.append(("err", l)); in_head = True
        elif in_head and re.match(r"[A-Za-z-]+: ", l):
            rows.append(("hdr", l))
        elif l.startswith(("NOTICE:", "ERROR:")):
            rows.append(("dim" if l.startswith("NOTICE") else "err", l))
        else:
            if not l.strip():
                in_head = False
            rows.append(("out", l))
    return rows


def no_headers(rows, keep=()):
    """Drops the four uvicorn headers (date, server, content-length, content-type) except those named in keep."""
    return [r for r in rows if r[0] != "hdr" or r[1].split(":")[0] in keep]


TC = {"cmd": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341", "hdr": "#C9D1D9",
      "req": "#F2B66D", "log": "#7EE787", "file": "#8B949E", "code": "#E6E6E6", "wrap": "#C9D1D9", "werr": "#FF7B72",
      "info": "#C9D1D9", "lwarn": "#C9D1D9", "lerr": "#C9D1D9"}
BAR = {"info": "#39C5CF", "lwarn": "#E3B341", "lerr": "#FF7B72"}   # fastapi dev's level bar: INFO cyan, WARNING yellow, ERROR red


def wrap(rows, w, fs):
    """Long lines wrap at the terminal's right edge the way a terminal soft-wraps them."""
    room = w - 48 - 4
    out = []
    for k, t in rows:
        pre = twr("$ ", fs) if k == "cmd" else 0
        if twr(t, fs) + pre <= room:
            out.append((k, t)); continue
        cur, first = "", True
        for ch in t:
            if twr(cur + ch, fs) + (pre if first else 0) > room:
                out.append((k if first else ("werr" if k == "err" else "wrap"), cur)); cur, first = "", False
            cur += ch
        out.append((k if first else ("werr" if k == "err" else "wrap"), cur))
    return out


PSQLROW = re.compile(r"\s*\d+ \|")
CARET = re.compile(r"\s*[~^]+\s*$")


class Term:
    """A terminal window. lines: (kind, text). kind cmd gets a gray '$ ' in front; hdr bolds the header name like curl does.
    y(i) is the center of line i, xs(i, prefix) the x where prefix ends on line i (for marks and leader tags)."""
    def __init__(self, x, y, w, lines, fs=24, title="터미널", attrs="", tid=None, lh=1.5):
        self.x, self.top, self.w, self.lines, self.fs, self.lh = x, y, w, lines, fs, lh
        self.title, self.attrs, self.tid = title, attrs, tid
        self.h = int(52 + 16 + len(lines) * fs * lh + 18)

    def wide(self, i):
        """psql rows and lines with a ^ line below them were padded for a terminal where Hangul takes two cells."""
        return bool(PSQLROW.match(self.lines[i][1])) or (i + 1 < len(self.lines) and bool(CARET.match(self.lines[i + 1][1])))

    def y(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh + self.fs * self.lh / 2

    def ly(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh

    def x0(self, i):
        return self.x + 24 + (tw("$ ", self.fs) if self.lines[i][0] == "cmd" else 0)

    def xs(self, i, prefix):
        return self.x0(i) + self.tw(i, prefix)

    def tw(self, i, s):
        """Width of s on line i. Rows padded for two-cell Hangul (see wide) use 1.2 em."""
        return tw(s, self.fs) + (0.28 * self.fs * len(re.findall("[가-힣]", s)) if self.wide(i) else 0)

    def find(self, needle, nth=0):
        return [k for k, (_, t) in enumerate(self.lines) if needle in t][nth]

    def word(self, i, w, nth=0):
        l = self.lines[i][1]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        return self.xs(i, l[:k]), self.ly(i), self.tw(i, w), self.fs * self.lh

    def box(self, order, i, w, color=RED, pad=1, nth=0, width=3):
        x, y, ww, h = self.word(i, w, nth)
        l = self.lines[i][1]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        a, b = side_pads(l, k, len(w), max(pad, 4), 1)
        return box(order, x - a, y + 2, ww + a + b, h - 4, color, width, 8)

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
        for i, (kind, text) in enumerate(self.lines):
            pre = p(f"font-family:{MONO};font-size:{self.fs}px;color:#8B949E;white-space:pre", "$&#160;") if kind == "cmd" else ""
            body = e(text).replace(" ", "&#160;")
            if self.wide(i):
                body = re.sub("[가-힣]+", lambda m: f'<span style="letter-spacing:{0.28 * self.fs:.2f}px">{m.group(0)}</span>', body)
            if kind in BAR and "▕" in text:
                a, b = text.split("▕", 1)
                body = e(a).replace(" ", "&#160;") + f'<span style="color:{BAR[kind]}">▕</span>' + e(b).replace(" ", "&#160;")
            if kind == "hdr":
                nm, rest = text.split(":", 1)
                body = f'<b style="color:#FFFFFF">{e(nm)}</b>:' + e(rest).replace(" ", "&#160;")
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TC[kind]}", body or "&#160;") + "</div>")
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
                f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB;white-space:nowrap", e(self.title)) + '</div>'
                + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def T(x, y, w, rows, fs=24, title="요청을 보내는 터미널", attrs="", tid=None, min_fs=18, soft=True):
    """A terminal: the font shrinks to min_fs, then long lines soft-wrap."""
    while fs > min_fs and max(twr(("$ " if k == "cmd" else "") + t, fs) for k, t in rows) > w - 52:
        fs -= 1
    if soft:
        rows = wrap(rows, w, fs)
    return Term(x, y, w, rows, fs, title, attrs, tid)


def crows(scene, cmd_start, nth=0, heads=False, keep=()):
    """[cmd] + its output rows; the uvicorn headers are dropped unless heads (the notes say so)."""
    cmd, out, _ = cmdout(scene, cmd_start, nth)
    rows = [("cmd", cmd)] + (kinds(out) if out else [])
    return rows if heads else no_headers(rows, keep)


def logkind(l):
    if "▕" in l:
        return "lwarn" if "WatchFiles detected changes" in l else "lerr" if "Exception in ASGI" in l else "info"
    if l.startswith(("psycopg.", "fastapi.exceptions", "KeyError", "DETAIL", "LINE ")) or l.lstrip().startswith(("^", "{'type'")):
        return "err"
    if l.lstrip().startswith("File "):
        return "file"
    if l.startswith("    ") or l.startswith("\t"):
        return "code" if not l.strip().startswith(("~", "^")) else "err"
    return "out"


def err_tail(lines, n):
    """n lines from the last psycopg. line on. A failed connect adds a line per address of localhost below it: they become
    one gray line that says how many were left out."""
    k = max(i for i, l in enumerate(lines) if l.startswith("psycopg."))
    rest = len(lines) - k - n
    return lines[k:k + n] + ([f"(아래 {rest}줄은 생략했어요)"] if rest > 0 else [])


def tb(lines, tail):
    """A traceback cut to the request line, ERROR, Traceback and its last `tail` lines (the notes say how many were left out)."""
    if len(lines) <= tail + 3:
        return lines, 0
    cut = len(lines) - 3 - tail
    return lines[:3] + [f"(중간 {cut}줄은 생략했어요)"] + lines[-tail:], cut


def S_(x, y, w, lines, fs=22, title="서버 터미널 · uv run fastapi dev", attrs="", tid=None, min_fs=16):
    """The server's terminal; each request shows up as one log line, an error as a traceback."""
    rows = [("dim" if l.startswith(("(중간", "(아래")) else logkind(l), l) for l in lines]
    return T(x, y, w, rows, fs, title, attrs, tid, min_fs)


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def cyl(x, y, w, h, title, color, sub=None, attrs="", fill="#FFFFFF", subc=None):
    """A database drum: an SVG cylinder with a title inside."""
    ry = 22
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<svg viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;overflow:visible">'
            f'<path d="M4,{ry} L4,{h - ry} A{w / 2 - 4},{ry} 0 0 0 {w - 4},{h - ry} L{w - 4},{ry}" fill="{fill}" stroke="{color}" stroke-width="4"/>'
            f'<ellipse cx="{w / 2}" cy="{ry}" rx="{w / 2 - 4}" ry="{ry}" fill="{fill}" stroke="{color}" stroke-width="4"/></svg>'
            f'<div style="position:absolute;left:0;top:{ry * 2}px;width:{w}px;height:{h - ry * 3}px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
            + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{color};white-space:nowrap", title)
            + (p(f"font-family:{SANS};font-size:22px;color:{subc or SUB};white-space:nowrap;text-align:center;line-height:1.4", sub) if sub else "") + '</div></div>')


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    """A short label sitting on a line (a badge on the stroke, annotations.md)."""
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


LT = {BL: "#8FB3FF", OR: "#F2B66D", RED: "#FF8A80", SUB: "#E6E6E6", PUR: "#C4B2FF", TEAL: "#5FD3D9", GR: "#7EE787", MAG: "#F29AC6",
      GRAY: "#B8BEC9", DB: "#E0A872", CONN: "#AFC0D6"}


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


def badge(x, y, n, color, order=None, size=52):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.54:.0f}px;font-weight:900;line-height:{size}px;text-align:center", str(n), fade(order) if order else "")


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


def lines_of(code, a, b):
    """Lines a..b (counted from 1, like the editor) of a file."""
    return code[a - 1:b]


def fn_range(code, head):
    """(first, last) line numbers of the function whose def line starts with head, decorator included."""
    i = next(k for k, l in enumerate(code) if l.startswith(head))
    a = i if not code[i - 1].startswith("@") else i - 1
    j = i + 1
    while j < len(code) and (code[j].startswith(" ") or not code[j].strip()):
        j += 1
    while not code[j - 1].strip():
        j -= 1
    return a + 1, j


def PYED(left, top, w, code, a, b, fs=28, tid=None, attrs="", lines=None, min_fs=18, fname="main.py", lh=1.5):
    ls = lines if lines is not None else lines_of(code, a, b)
    return Ed(left, top, w, ls, fname, fs, a, tid, attrs, folder="shop-api", lang="PY", min_fs=min_fs, lh=lh)


def S(c, t):
    return f'<span style="color:{SY[c]}">{e(t)}</span>'


# ---------- layout self-check (no browser here): every box, code line and tag must stay on the 1920 x 1080 stage ----------
BOXES, CUR = [], [None]
_sec, _Ed_init, _T_init, _tag, _why = sec, Ed.__init__, Term.__init__, tag, why


def sec(sid, *a, **k):
    CUR[0] = sid
    return _sec(sid, *a, **k)


def _ed_init(self, *a, **k):
    _Ed_init(self, *a, **k)
    longest = max((tw(l, self.fs) for l in self.lines), default=0) + self.gut + 28
    BOXES.append((CUR[0], "editor " + self.fname, self.left, self.top, self.w, self.h, longest))


def _t_init(self, *a, **k):
    _T_init(self, *a, **k)
    longest = max((tw(("$ " if kk == "cmd" else "") + t, self.fs) for kk, t in self.lines), default=0) + 52
    BOXES.append((CUR[0], "terminal " + self.title, self.x, self.top, self.w, self.h, longest))


Ed.__init__, Term.__init__ = _ed_init, _t_init


def sans_w(text, size):
    t = re.sub(r"<[^>]+>", "", text)
    return sum(size * (1.0 if '가' <= ch <= '힣' else 0.6) for ch in t)


def tag(x, y, text, color, order=None, size=28, lead=True, w=None, mono=False, attrs=""):
    ww = w if w else sans_w(("← " if lead else "") + text, size)
    BOXES.append((CUR[0], "tag " + re.sub(r"<[^>]+>", " ", text)[:30], x, y - size * 0.72, ww, size * 1.45 * (1 if not w else max(1, round(sans_w(text, size) / w + 0.49))), ww))
    return _tag(x, y, text, color, order, size, lead, w, mono, attrs)


def why(text, order=None):
    BOXES.append((CUR[0], "why", 96, 976, 26 + sans_w("왜 이렇게 쓰나요?", 24) + 18 + sans_w(text, 24) + 26, 60, 0))
    return _why(text, order)


def check_layout():
    bad = 0
    for sid, what, x, y, w, h, longest in BOXES:
        if x < 40 or y < 40 or x + w > 1880 or y + h > 1045 or (longest and longest > w + 1):
            print(f"LAYOUT {sid}: {what} x={x:.0f} y={y:.0f} w={w:.0f} h={h:.0f} right={x + w:.0f} bottom={y + h:.0f} text={longest:.0f}")
            bad += 1
    whys = {sid for sid, what, *_ in BOXES if what == "why"}
    for sid, what, x, y, w, h, longest in BOXES:
        if sid in whys and what != "why" and y + h > 966 and not what.startswith("tag"):
            print(f"LAYOUT {sid}: {what} reaches {y + h:.0f}, under the why line at 976"); bad += 1
    print("layout check:", bad, "problems")


exec(open(os.path.join(HERE, "slides1.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
check_layout()
if os.environ.get("DUMP"):
    for b in BOXES: print("BOX", b[0], b[1][:40], "x=%d y=%d r=%d b=%d text=%d" % (b[2], b[3], b[2] + b[4], b[3] + b[5], b[6]))
