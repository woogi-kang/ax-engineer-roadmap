"""Generates every slide of the deck "API 테스트" (FastAPI 12강) and slides/deck.json.

Story: after every change the same four curls are typed and read by eye. Two of them become tests with TestClient, they pass,
and the very same command fails the second time: the test wrote 지우개 into the real product table. The deck then adds one thing at
a time, each because the one before is not enough: a practice database (shop_test) swapped in with dependency_overrides, a
ROLLBACK the test can only do while it holds the connection itself, a fixture that keeps the set-up and the clean-up together
(its yield next to 8강's get_conn), conftest.py for both test files. Fourteen tests, four errors, and two real situations: a
colleague's tidy-up that the tests catch, and faults the tests cannot see (an untested PUT, get_conn without its COMMIT).

Every terminal line is real: tools/demo.py ran it and saved tools/out/res.json. Code comes from stages.py (its end is s190).
Ports, the container's name and paths are written as the student's (8000, 5432, my-pg, /Users/haneul).

Layout rules and colors follow 136's gen.py: one focal object per slide, terms labelled on the code, notes carry the explanation.
Client blue (curl and now the test too), server green, request orange, response teal, errors red, connection slate, the real
database brown; new here: the practice database and the test's own connection are purple.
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
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = SLATE         # backend chapters' eyebrow color
CLI, SRV, REQ, RESP, HDR, BODY = BL, GR, OR, TEAL, PUR, MAG   # one color per role on every slide (as in 2강)
CONN, DB = "#56657A", "#8C5A2B"                               # the psycopg connection, the real database and its SQL (as in 8강)
TDB = PUR                                                     # new in this deck: shop_test and the connection the test holds
CW = "#F6F5F1"
V = RES["versions"]
PK = V["packages"]
REALT = (f" 출력은 uv 0.14.0, Python 3.15.3, pytest {PK['pytest']}, FastAPI {PK['fastapi']}으로 실제로 실행한 결과이고, 걸린 시간은 실행할 때마다 달라요.")
REALC = f" 출력은 FastAPI {PK['fastapi']} 서버를 켜고 curl 8.7.1로 실제로 보낸 결과예요. 응답 헤더 다섯 줄은 줄였어요."
PSQLN = " psql 출력은 postgres:18 컨테이너(PostgreSQL 18.6)에서 실제로 실행한 결과예요."
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import stages as X

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string, measured in Chromium: ASCII 0.6 em, Hangul (Noto Sans KR) 0.92 em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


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
      "cmd0": "#FFFFFF", "req": "#F2B66D", "log": "#7EE787", "file": "#8B949E", "code": "#E6E6E6", "wrap": "#C9D1D9", "werr": "#FF7B72",
      "info": "#C9D1D9", "lwarn": "#C9D1D9", "lerr": "#C9D1D9"}
BAR = {"info": "#39C5CF", "lwarn": "#E3B341", "lerr": "#FF7B72"}   # fastapi dev's level bar: INFO cyan, WARNING yellow, ERROR red


def wrap(rows, w, fs):
    """Long lines wrap at the terminal's right edge the way a terminal soft-wraps them."""
    room = w - 48 - 4
    out = []
    for k, t in rows:
        pre = tw("$ ", fs) if k == "cmd" else 0
        if tw(t, fs) + pre <= room:
            out.append((k, t)); continue
        cur, first = "", True
        for ch in t:
            if tw(cur + ch, fs) + (pre if first else 0) > room:
                out.append((k if first else ("werr" if k == "err" else "wrap"), cur)); cur, first = "", False
            cur += ch
        out.append((k if first else ("werr" if k == "err" else "wrap"), cur))
    return out


PSQLROW = re.compile(r"\s*\d+ \|")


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
        return self.x0(i) + self.tw(i, prefix)

    def tw(self, i, s):
        """Width of s on line i. psql pads its rows for a terminal where Hangul takes two cells, so those rows use 1.2 em."""
        return tw(s, self.fs) + (0.28 * self.fs * len(re.findall("[가-힣]", s)) if PSQLROW.match(self.lines[i][1]) else 0)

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
        for kind, text in self.lines:
            pre = p(f"font-family:{MONO};font-size:{self.fs}px;color:#8B949E;white-space:pre", "$&#160;") if kind == "cmd" else ""
            body = e(text).replace(" ", "&#160;")
            if PSQLROW.match(text):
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
    while fs > min_fs and max(tw(("$ " if k == "cmd" else "") + t, fs) for k, t in rows) > w - 52:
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
    return lines[k:k + n] + ([f"(아래 {rest}줄은 줄였어요)"] if rest > 0 else [])


def tb(lines, tail):
    """A traceback cut to the request line, ERROR, Traceback and its last `tail` lines (the notes say how many were left out)."""
    if len(lines) <= tail + 3:
        return lines, 0
    cut = len(lines) - 3 - tail
    return lines[:3] + [f"(중간 {cut}줄은 줄였어요)"] + lines[-tail:], cut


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


def run_of(scene, n=0):
    """(command, output lines) of the n-th command of a scene."""
    r = SC[scene][n]
    return r["cmd"], clean(r["out"]).rstrip("\n").split("\n")


def pykind(l):
    if re.match(r"(E\s|FAILED|ERROR)", l) or re.match(r"=*\s*\d+ (failed|error)", l) or l.rstrip().endswith("FAILED"):
        return "err"
    if re.match(r"=*\s*\d+ passed", l) or " PASSED" in l:
        return "ok"
    if l.startswith((">", "+")) or l.startswith(" + "):
        return "ok" if "+" in l[:2] else "cmd0"
    if l.startswith(("=", "_", "(", "tests", "  ", "Resolved", "Installed", "Prepared")):
        return "dim" if not l.startswith("    ") else "out"
    return "out"


def py(scene, n, keep=None, gap="줄은 줄였어요"):
    """[cmd] + pytest's lines. keep: substrings; other lines go, a run of them becomes '(N줄은 줄였어요)' unless gap is None."""
    cmd, out = run_of(scene, n)
    rows, skipped = [("cmd", cmd)], 0
    for l in out:
        if keep is not None and not any(k in l for k in keep):
            skipped += 1 if l.strip() else 0
            continue
        if skipped and gap:
            rows.append(("dim", f"({skipped}{gap})"))
        skipped = 0
        rows.append((pykind(l), l))
    return rows


def last(scene, n):
    """[cmd, the summary line]: for the small terminals (the notes say the dots line is cut)."""
    cmd, out = run_of(scene, n)
    return [("cmd", cmd), (pykind(out[-1]), out[-1])]


def SRC(x, y, w, text, name, a=None, b=None, fs=26, attrs="", tid=None, min_fs=16):
    """Lines a..b of a file from stages.py, numbered as in the file."""
    code = text.rstrip("\n").split("\n")
    a, b = a or 1, b or len(code)
    return Ed(x, y, w, code[a - 1:b], name, fs, a, tid, attrs, folder="shop-api", lang="PY", min_fs=min_fs)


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
