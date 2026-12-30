"""Generates every slide of the deck "첫 FastAPI 서버" (FastAPI 3강) and slides/deck.json.

Story: React 13강 served products.json with `uv run python -m http.server 8000`; an order sent there by POST gets
501 Unsupported method. 2강's practice server (shop_server.py) takes the order, but it is 191 lines of standard library
code nobody read. Today the students write the same kind of server themselves with FastAPI in 20 lines (~/shop-api,
tag s131 of the answer repository). Part 1: why and the big picture (client, uvicorn, FastAPI, function, JSON) and
what an API server is. Part 2: uv init --no-package, uv add "fastapi[standard]" (zsh and the brackets), pyproject.toml.
Part 3: the smallest server (import, app, @app.get("/"), uv run fastapi dev, curl, Ctrl+C). Part 4: the products list and
GET /products, return value to JSON. Part 5: reading the answers with curl (-i, the server log, 404, 405, saving restarts
the server). Part 6: /docs and /openapi.json (redrawn from the real openapi.json; there is no browser here).
Part 7: comparison with the earlier servers (http.server, shop_server.py, nginx; web server and app server).
Part 8: errors. Part 9: real situations. Then trouble, recap, cheatsheet.

Every terminal line is real: tools/demo.py ran uv 0.14.0, Python 3.15.3, FastAPI 0.168.3 (fastapi-cli 0.0.34,
Uvicorn 0.58.0, Starlette 1.11.2, Pydantic 2.14.4), curl 8.5.0 and zsh 5.9 and saved tools/out/res.json. The home
folder is shown as /Users/haneul. Date headers and process numbers are those of that run.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, the same as 130's deck):
1. one focal object per slide: the terminal, the editor or the diagram; everything else is a satellite
2. terms are labelled on the terminal and the code with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide: client blue, server green, request orange, response teal, headers purple,
   body magenta, errors red, and for this deck the Python function (code that makes the answer) slate
5. a comparison changes one thing (with and without quotes, http.server and FastAPI, before and after saving)
6. direction shows transfer: requests go right as solid lines, responses come back as dashed lines
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax and tools get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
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
DEV = SC["dev"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = SLATE         # backend chapters' eyebrow color
CLI, SRV, REQ, RESP, HDR, BODY = BL, GR, OR, TEAL, PUR, MAG   # one color per role on every slide (as in 2강)
FN = SLATE         # the Python function that makes the answer (new role in this deck)
CW = "#F6F5F1"
VER = "FastAPI 0.168.3(fastapi-cli 0.0.34, Uvicorn 0.58.0)"
CURLN = f" 출력은 {VER}을 uv 0.14.0과 Python 3.15.3으로 켜고 curl 8.5.0으로 실제로 보낸 결과예요. 경로는 /Users/haneul로 맞췄고, date 헤더는 그때 시각이에요."
DEVN = f" 서버 화면은 {VER}의 uv run fastapi dev를 100칸 터미널에서 실제로 실행한 결과예요. 경로는 /Users/haneul로 맞췄고, 괄호 안의 프로세스 번호는 켤 때마다 달라요."
UVN = " 출력은 uv 0.14.0과 Python 3.15.3으로 실제로 실행한 결과이고, 경로는 /Users/haneul로 맞췄어요."

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string, measured in Chromium: ASCII 0.6 em, Hangul (Noto Sans KR) 0.92 em,
    emoji 1.2 em (two terminal cells; Term.html draws them in a box that wide)."""
    w = 0
    for ch in s:
        if '가' <= ch <= '힣':
            w += 0.92
        elif ord(ch) >= 0x1F000 or ch in "⚡":
            w += 1.2
        elif ch == "\ufe0f":
            w += 0
        else:
            w += 0.6
    return w * fs


ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b[=>]")


def clean(t):
    """The text a terminal shows: colors, links and color queries removed, progress lines collapsed to their last state."""
    return "\n".join(l.rstrip("\r").split("\r")[-1].rstrip() for l in ANSI.sub("", t).split("\n"))


def cells(s):
    """Width in terminal cells: Hangul and emoji take two."""
    return sum(2 if ('가' <= ch <= '힣' or ord(ch) >= 0x1F000 or ch == "⚡") else (0 if ch == "\ufe0f" else 1) for ch in s)


def wrap(line, cols=100):
    """Splits a line where a cols-wide terminal wraps it (the slides show the same 100-column terminal)."""
    out, cur, n = [], "", 0
    for ch in line:
        w = cells(ch)
        if n + w > cols:
            out.append(cur); cur, n = "", 0
        cur += ch; n += w
    out.append(cur)
    return out


def wrap_keep(text, needles, lo=84, hi=104):
    """The terminal column count (lo..hi, widest first) at which no needle is cut by the wrap. The output itself does not
    depend on the width; only where the terminal folds the long line does."""
    for cols in range(hi, lo - 1, -1):
        lines = [w_ for l in text.split("\n") for w_ in wrap(l, cols)]
        if all(any(n in l for l in lines) for n in needles):
            return cols
    raise SystemExit("no width keeps " + repr(needles))


def scene_out(scene):
    return clean(scene["out"]).rstrip("\n")


def kinds(out, cols=None):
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
            if cols:
                rows += [("out", w) for w in wrap(l, cols)]
            else:
                rows.append(("out", l))
    return rows


TC = {"cmd": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341", "hdr": "#C9D1D9",
      "req": "#F2B66D", "log": "#7EE787", "info": "#C9D1D9", "lwarn": "#C9D1D9", "lerr": "#C9D1D9", "fa": "#E6E6E6"}
BAR = {"info": "#39C5CF", "lwarn": "#E3B341", "lerr": "#FF7B72"}   # rich's cyan, yellow and red for the log level bar


class Term:
    """A terminal window. lines: (kind, text). kind cmd gets a gray '$ ' in front; hdr bolds the header name like curl does;
    info/lwarn/lerr are fastapi dev log lines whose '▕' bar takes the level color (INFO cyan, WARNING yellow, ERROR red).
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
        return self.x + 24 + (tw("$ ", self.fs) if self.lines[i][0] == "cmd" else 0)

    def xs(self, i, prefix):
        return self.x0(i) + tw(prefix, self.fs)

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
            if kind == "hdr":
                pfx = text[:2] if text[:2] in ("< ", "> ") else ""
                nm, rest = text[len(pfx):].split(":", 1)
                body = e(pfx).replace(" ", "&#160;") + f'<b style="color:#FFFFFF">{e(nm)}</b>:' + e(rest).replace(" ", "&#160;")
            if kind in BAR and "▕" in text:
                a, b = text.split("▕", 1)
                body = e(a).replace(" ", "&#160;") + f'<span style="color:{BAR[kind]}">▕</span>' + e(b).replace(" ", "&#160;")
            body = re.sub("([\U0001F000-\U0001FAFF⚡]\ufe0f?)", r'<span style="display:inline-block;width:1.2em;text-align:center">\1</span>', body)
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
        room = w - 48 - 4
        if max(tw(("$ " if k == "cmd" else "") + t, fs) for k, t in lines) <= room:
            break
        fs -= 1
    return fs


def check_fit(t, where):
    """Fails the build when a terminal line would leave its box (the layout check this machine can do without a browser)."""
    room = t.w - 48
    for k, s in t.lines:
        if tw(("$ " if k == "cmd" else "") + s, t.fs) > room + 1:
            raise SystemExit(f"{where}: line too wide at {t.fs}px: {s[:60]}")


def ROWS(cmd, out, cols=None):
    return [("cmd", cmd)] + (kinds(out, cols) if out else [])


LEVEL = [("WatchFiles detected changes", "lwarn"), ("Errno", "lerr")]


def log_rows(text, skip_blank=True):
    """fastapi dev's lines with the level of each log line (from rich's bar color in the raw output when present)."""
    rows = []
    for raw in text.split("\n"):
        m = re.search(r"\x1b\[([0-9;]*)m▕", raw)
        line = clean(raw).rstrip()
        if skip_blank and not line.strip():
            continue
        if "▕" in line:
            kind = "info"
            if m:
                code = m.group(1)
                kind = "lerr" if "31" in code.split(";") else ("lwarn" if "33" in code.split(";") else "info")
            else:
                kind = next((k for w_, k in LEVEL if w_ in line), "info")
            rows.append((kind, line))
        else:
            rows.append(("fa", line))
    return rows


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


LT = {BL: "#8FB3FF", OR: "#F2B66D", RED: "#FF8A80", SUB: "#E6E6E6", PUR: "#C4B2FF", TEAL: "#5FD3D9", GR: "#7EE787", MAG: "#F29AC6", GRAY: "#B8BEC9", SLATE: "#A9BCD4"}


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


def table(x, y, w, cols, rows, fs=26, rowh=72, head_color=SUB, attrs="", colors=None, mono_cols=(), dim_rows=()):
    """A plain table: cols = [(title, width)], rows = list of cell lists. colors[(r, c)] colors one cell; dim_rows go gray."""
    colors = colors or {}
    hd = "".join(p(f"width:{cw}px;flex:none;font-size:{fs - 2}px;font-weight:700;color:{head_color}", e(t)) for t, cw in cols)
    out = [f'<div style="height:{rowh - 12}px;display:flex;flex-direction:row;align-items:center">{hd}</div>']
    for r, row in enumerate(rows):
        cells_ = ""
        for c, (cell, (t, cw)) in enumerate(zip(row, cols)):
            col = GRAY if r in dim_rows else colors.get((r, c), INK)
            fam = MONO if c in mono_cols else SANS
            cells_ += p(f"width:{cw}px;flex:none;padding-right:16px;box-sizing:border-box;font-family:{fam};font-size:{fs}px;line-height:1.35;color:{col};font-weight:{700 if (r, c) in colors and r not in dim_rows else 400};word-break:keep-all", cell)
        out.append(f'<div style="min-height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells_}</div>')
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


def py_ed(x, y, w, lines, start=1, fs=30, **kw):
    """The VS Code editor with main.py (Python colors)."""
    kw.setdefault("fname", "main.py")
    kw.setdefault("path", "shop-api › main.py")
    return Ed(x, y, w, lines, fs=fs, start=start, lang="PY", syntax="py", **kw)


def plight(code):
    """Python colors for a light card (tables, cheatsheet)."""
    s = "<br>".join(py_line(l) for l in code.split("\n"))
    for a, b in (("#D4D4D4", INK), ("#9CDCFE", "#001080"), ("#CE9178", "#A31515"), ("#B5CEA8", "#098658"), ("#DCDCAA", "#795E26"),
                 ("#569CD6", "#0000FF"), ("#C586C0", "#AF00DB"), ("#4EC9B0", "#267F99"), ("#6A9955", "#008000")):
        s = s.replace("color:" + a, "color:" + b)
    return s


# ---------- layout check (no browser here: boxes are measured from the same numbers the HTML uses) ----------
BOXES, WARN = [], []


def sans_w(t, fs):
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return sum(fs * (1.0 if '가' <= ch <= '힣' else (0.3 if ch == " " else 0.58)) for ch in t)


def reg(kind, x, y, w, h, text=""):
    BOXES.append((kind, float(x), float(y), float(w), float(h), text))


_sec, _W, _tag, _note, _caption, _why, _table, _nbox = sec, W, tag, note, caption, why, table, nbox


def sec(sid, transition="fade", bg="#F6F5F1"):
    BOXES.clear()
    return _sec(sid, transition, bg)


def tag(x, y, text, color, order=None, size=28, lead=True, w=None, mono=False, attrs=""):
    full = ("← " if lead else "") + text
    tw_ = tw(full, size) if mono else sans_w(full, size)
    lines = max(1, math.ceil(tw_ / w)) if w else 1
    reg("tag", x, y - size * 0.72, w or tw_, size * 1.45 * lines, text)
    return _tag(x, y, text, color, order, size, lead, w, mono, attrs)


def note(x, y, w, text, color=None, size=26, attrs=""):
    lines = max(1, math.ceil(sans_w(text, size) / w))
    reg("note", x, y, w, size * 1.5 * lines, text)
    return _note(x, y, w, text, color, size, attrs)


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    lines = max(1, math.ceil(sans_w(text, size) / w))
    reg("caption", x, y, w, size * 1.45 * lines, text)
    return _caption(y, text, order, color, size, x, w)


def why(text, order=None):
    w = 26 * 2 + sans_w("왜 이렇게 쓰나요?", 24) + 18 + sans_w(text, 24)
    if w > 1480:
        WARN.append(f"why box too long ({w:.0f}px): {text}")
    reg("why", 96, 976, w, 60, text)
    return _why(text, order)


def table(x, y, w, cols, rows, fs=26, rowh=72, head_color=SUB, attrs="", colors=None, mono_cols=(), dim_rows=()):
    h = rowh - 12
    for row in rows:
        lines = 1
        for c, (cell, (t, cw)) in enumerate(zip(row, cols)):
            cw_ = tw(html.unescape(re.sub(r"<[^>]+>", "", cell)), fs) if c in mono_cols else sans_w(cell, fs)
            lines = max(lines, math.ceil(cw_ / max(1, cw - 16)))
        h += max(rowh, lines * fs * 1.35)
    reg("table", x, y, w, h)
    return _table(x, y, w, cols, rows, fs, rowh, head_color, attrs, colors, mono_cols, dim_rows)


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    if tw(title, fs) > w - 24 or (sub and sans_w(sub, 22) > w - 24):
        WARN.append(f"nbox text leaves its box: {title} / {sub}")
    reg("nbox", x, y, w, h, title)
    return _nbox(x, y, w, h, title, color, sub, order, tid, fs, attrs, fill, subc)


def overlap(a, b, pad=0):
    return a[1] < b[1] + b[3] - pad and b[1] < a[1] + a[3] - pad and a[2] < b[2] + b[4] - pad and b[2] < a[2] + a[4] - pad


def layout_check(sid):
    big = [b for b in BOXES if b[0] in ("term", "ed", "table", "caption", "note", "nbox", "why")]
    has_why = any(b[0] == "why" for b in BOXES)
    for b in BOXES:
        k, x, y, w, h, t = b
        if x < 40 or y < 40 or x + w > 1880 or y + h > 1040:
            WARN.append(f"{sid}: {k} near/over the edge ({x:.0f},{y:.0f},{x + w:.0f},{y + h:.0f}) {t[:40]}")
        if has_why and k != "why" and y + h > 966 and x < 1600:
            WARN.append(f"{sid}: {k} runs into the why line (bottom {y + h:.0f}) {t[:40]}")
    tags = [b for b in BOXES if b[0] == "tag"]
    for i, a in enumerate(tags):
        for b in tags[i + 1:] + [x for x in big if x[0] in ("caption", "note", "why", "table")]:
            if overlap(a, b, 3):
                WARN.append(f"{sid}: tag overlaps {b[0]}: {a[5][:30]!r} / {b[5][:30]!r}")
    for i, a in enumerate(big):
        for b in big[i + 1:]:
            if overlap(a, b, 2):
                WARN.append(f"{sid}: {a[0]} and {b[0]} overlap: {a[5][:30]!r} / {b[5][:30]!r}")
    # a tag drawn on a terminal or editor must sit right of the text on the lines it covers
    for tg in [b for b in BOXES if b[0] == "tag"]:
        for host in TERMS + EDS:
            hx, hy, hw, hh = host.frame()
            if not (hx <= tg[1] < hx + hw and hy <= tg[2] + tg[4] / 2 <= hy + hh):
                continue
            if tg[1] + tg[3] > hx + hw - 10:
                WARN.append(f"{sid}: tag leaves its window: {tg[5][:40]}")
            for i_, end in host.ends():
                ly = host.liney(i_)
                if ly + 6 < tg[2] + tg[4] and tg[2] < ly + host.lineh() - 6 and end + 16 > tg[1]:
                    WARN.append(f"{sid}: tag covers text on line {i_}: {tg[5][:40]}")
    TERMS.clear()
    EDS.clear()


TERMS, EDS = [], []
_Term_init, _Ed_init = Term.__init__, Ed.__init__


def _ti(self, *a, **k):
    _Term_init(self, *a, **k)
    reg("term", self.x, self.top, self.w, self.h, self.title)
    TERMS.append(self)


def _ei(self, *a, **k):
    _Ed_init(self, *a, **k)
    reg("ed", self.left, self.top, self.w, self.h, self.fname)
    EDS.append(self)
    room = self.w - self.gut - 20
    for l in self.lines:
        if tw(l, self.fs) > room:
            WARN.append(f"editor line too wide at {self.fs}px: {l}")


Term.__init__, Ed.__init__ = _ti, _ei
Term.frame = lambda s: (s.x, s.top + 52, s.w, s.h - 52)
Term.ends = lambda s: [(i, s.xs(i, t)) for i, (k, t) in enumerate(s.lines)]
Term.liney = lambda s, i: s.ly(i)
Term.lineh = lambda s: s.fs * s.lh
Ed.frame = lambda s: (s.left, s.top + ED_TABH, s.w, s.h - ED_TABH)
Ed.ends = lambda s: [(i, s.end(i)) for i in range(len(s.lines))]
Ed.liney = lambda s, i: s.ly(i)
Ed.lineh = lambda s: s.fs * s.lh


def W(sid, parts, notes, section=None):
    layout_check(sid)
    _W(sid, parts, notes, section)


import math

S131 = RES["files"]["s131"].rstrip("\n").split("\n")
HOME_ONLY = RES["files"]["home_only"].rstrip("\n").split("\n")

exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
for w_ in WARN:
    print("LAYOUT", w_)
