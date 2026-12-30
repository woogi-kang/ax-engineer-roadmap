"""Generates every slide of the deck "React와 Next.js에 붙이기" (FastAPI 9강) and slides/deck.json.

Story: the shop-api of 8강 (FastAPI + PostgreSQL, tag s136) is done, and React 13~14강's my-shop still reads
products.json from the Python file server through Vite's proxy. Pointing the React fetch straight at
http://localhost:8000/products fails in the browser with a CORS error while the server log shows 200: the server answered,
the browser held the answer back. Part 1: that scene. Part 2: the big picture (browser 5173, FastAPI 8000, Next server
3000; only the browser checks a cross-origin request), what an origin is, the allow header. Part 3: path one, Vite's
proxy with a rewrite (/api/products -> /products). Part 4: path two, CORSMiddleware (tag s137), the header for one origin
and not for others, the preflight OPTIONS. Part 5: the two paths side by side. Part 6: an order button in ProductCard
(fetch POST like 2강, 201, a 400 detail shown like React 14강's error). Part 7: Next.js 6강's server component asks
FastAPI with no CORS at all. Part 8: errors. Part 9: real situations. Then trouble, recap and the subject map.

Every terminal line is real: tools/demo.py ran FastAPI 0.168.3 (uv run fastapi dev, Uvicorn 0.58.0, Python 3.15.3,
uv 0.14.0) on a postgres:18 container (PostgreSQL 18.6), Vite 8.4.5 (Node v26.14.0) and Next.js 16.5.1, and sent curl
8.7.1 requests; it saved tools/out/res.json. The servers ran in pseudo terminals, so FastAPI's log has fastapi dev's level
bar (▕). The browser windows and Chrome's Console are drawn here from the real responses and the React code (they say
"재구성 그림" in the notes).

Layout rules (Stageshow skill, github.com/benjitaylor/skills, the same as 130):
1. one focal object per slide: the diagram, the terminal or the code; everything else is a satellite
2. terms are labelled with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide: browser (고객) blue, FastAPI (서버) green, the screen servers (Vite 5173 and
   the Next server 3000) brown, request orange, response teal, headers (Origin, access-control-allow-origin) purple,
   body magenta, errors red
5. a comparison changes one thing (with and without the header, proxy and CORS, server and client component)
6. direction shows transfer: requests go right as solid lines, responses come back as dashed lines
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith(".html"):
        os.remove(os.path.join(OUT, f))
HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.join(HERE, "front")
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SC = RES["scenes"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE, BRN = "#A23B72", "#3F5873", "#8B5E34"
RC = SLATE         # backend chapters' eyebrow color
CLI, SRV, MID, REQ, RESP, HDR, BODY = BL, GR, BRN, OR, TEAL, PUR, MAG   # one color per role on every slide
CW = "#F6F5F1"
V = RES["versions"]
CURLN = (" 출력은 tools/demo.py로 FastAPI 0.168.3(uv run fastapi dev, Uvicorn 0.58.0, Python 3.15.3, uv 0.14.0)를 켜고 curl 8.7.1로 실제로 보낸 결과예요."
         " 데이터베이스는 postgres:18 컨테이너(PostgreSQL 18.6)이고, 경로는 /Users/haneul로 맞췄어요.")
VITEN = " Vite 쪽은 Vite 8.4.5를 Node.js v26.14.0에서 실제로 켜고 5173번으로 보낸 결과예요."
NEXTN = " Next 쪽은 Next.js 16.5.1(Turbopack)을 Node.js v26.14.0에서 실제로 켜고 3000번에 보낸 결과예요."
DRAWN = " 브라우저 창과 Console은 실제 응답과 코드로 다시 그린 재구성 그림이에요. 고르기 버튼과 장바구니 목록은 빼고 그렸어요."

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string, measured in Chromium (130): ASCII 0.6 em, Hangul 0.92 em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


def sw(s, fs):
    """Rough width of a Noto Sans KR string: Hangul 1 em, ASCII 0.56 em (used to check that a line fits)."""
    return sum(fs * (1.0 if '가' <= ch <= '힣' else (0.3 if ch == " " else 0.56)) for ch in s)


# ---------------------------------------------------------------- data
def rows_of(scene):
    return [r for r in SC[scene] if "cmd" in r]


def cmdout(scene, i):
    r = rows_of(scene)[i]
    return r["cmd"], r["out"], r


def logs(scene, i, who="api"):
    return rows_of(scene)[i].get(who, [])


def do_logs(scene, who):
    return next(r for r in SC[scene] if "do" in r).get(who, [])


def kinds(out):
    """(kind, text) rows for an output: status lines ok/err, header lines hdr, the rest out."""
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
            rows.append(("out", l))
    return rows


TC = {"cmd": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341", "hdr": "#C9D1D9",
      "req": "#F2B66D", "info": "#C9D1D9", "lwarn": "#C9D1D9", "lerr": "#C9D1D9"}
LOGBAR = {"info": "#39C5CF", "lwarn": "#E3B341", "lerr": "#FF7B72"}   # fastapi dev's level bar: INFO cyan, WARNING yellow, ERROR red


def wrap(rows, w, fs):
    """Splits rows wider than the terminal (a long JSON line goes on below). The break goes after the last space or comma
    near the edge, so a word such as false or productId is not cut in half."""
    room = w - 48 - 4
    out = []
    for kind, t in rows:
        pre = "$ " if kind == "cmd" else ""
        if tw(pre + t, fs) <= room:
            out.append((kind, t)); continue
        cur, first = "", True
        for ch in t:
            if tw((pre if first else "") + cur + ch, fs) > room:
                k = max(cur.rfind(" "), cur.rfind(",")) + 1
                k = k if k > len(cur) * 0.6 else len(cur)
                out.append((kind if first else (kind + "+"), cur[:k])); cur, first = cur[k:], False
            cur += ch
        out.append((kind if first else (kind + "+"), cur))
    return out


class Term:
    """A terminal window. lines: (kind, text). kind cmd gets a gray '$ ' in front; hdr bolds the header name like curl does.
    A kind ending in + is the wrapped rest of the line above. y(i) is the center of line i, word() the box of a word."""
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
        return [k for k, l in enumerate(self.lines) if needle in l[1]][nth]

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

    def stretch(self, h):
        """Opens the line spacing until the window is h tall (a short slide, or a window next to a taller one)."""
        self.h = int(h)
        self.lh = (h - 86) / (len(self.lines) * self.fs)
        return self

    def lsp(self, order, i, n=1, bar=None):
        return lspot(order, self.x, self.top + 52, self.w, self.h - 52, self.ly(i), n * self.fs * self.lh, TERM_BG, bar or RC)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        lh = self.fs * self.lh
        rows = []
        for kind, text in self.lines:
            k = kind.rstrip("+")
            pre = p(f"font-family:{MONO};font-size:{self.fs}px;color:#8B949E;white-space:pre", "$&#160;") if kind == "cmd" else ""
            body = e(text).replace(" ", "&#160;")
            if k in LOGBAR and "▕" in text:
                a, b = text.split("▕", 1)
                body = e(a).replace(" ", "&#160;") + f'<span style="color:{LOGBAR[k]}">▕</span>' + e(b).replace(" ", "&#160;")
            if kind == "hdr":
                nm, rest = text.split(":", 1)
                body = f'<b style="color:#FFFFFF">{e(nm)}</b>:' + e(rest).replace(" ", "&#160;")
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TC[k]}", body) + "</div>")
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


def T(x, y, w, rows, fs=24, title="터미널 · 고객", attrs="", tid=None, min_fs=18):
    """A terminal: shrink the font down to min_fs, then wrap what still does not fit."""
    f = fit(rows, w, fs, min_fs)
    return Term(x, y, w, wrap(rows, w, f), f, title, attrs, tid)


def cterm(x, y, w, scene, i, fs=24, title="터미널 · 고객", attrs="", tid=None, keep=None, min_fs=18):
    cmd, out, _ = cmdout(scene, i)
    rows = [("cmd", cmd)] + (kinds(out) if out else [])
    if keep:
        rows = keep(rows)
    return T(x, y, w, rows, fs, title, attrs, tid, min_fs)


def no_date(rows):
    """Drops the date and server header lines (the notes say so)."""
    return [r for r in rows if not (r[0] == "hdr" and r[1].lower().split(":")[0] in ("date", "server", "connection", "keep-alive", "transfer-encoding"))]


def short(rows):
    """Keeps the command, the status line and the body."""
    out, body = [], False
    for kind, t in rows:
        if kind in ("cmd", "ok", "err") or body:
            out.append((kind, t))
        if kind == "out" and t == "":
            body = True
    return [r for r in out if r[1] != ""]


def logrow(l):
    """A line of the FastAPI terminal: the level shows only in the color of the bar."""
    return ("lwarn" if "WatchFiles detected changes" in l else "lerr" if "Exception in ASGI" in l else "info", l)


def sterm(x, y, w, lines, fs=22, title="서버 터미널 · uv run fastapi dev", attrs="", tid=None, min_fs=16):
    """The FastAPI terminal: each request shows up as one log line."""
    rows = [logrow(l) for l in lines]
    return T(x, y, w, rows, fs, title, attrs, tid, min_fs)


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, mono=True):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    """A short label sitting on a line (a badge on the stroke)."""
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


def badge(x, y, n, color, order=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def mono_chip(x, y, text, color, attrs="", fs=28, fill=None, tid=None):
    idt = f' id="{tid}"' if tid else ""
    bg = fill or "#FFFFFF"
    fg = "#FFFFFF" if fill and fill != "#FFFFFF" else color
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:6px 18px;border-radius:12px;background:{bg};border:3px solid {color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap", e(text), idt + attrs)


def table(x, y, w, cols, rows, fs=26, rowh=72, head_color=SUB, attrs="", colors=None, mono_cols=(), head=True):
    """A plain table: cols = [(title, width)], rows = list of cell lists (HTML). colors[(r, c)] colors one cell."""
    colors = colors or {}
    for row in rows:   # a cell that wraps past the row height would push the rows below down
        for cell, (t, cw) in zip(row, cols):
            plain = html.unescape(re.sub(r"<[^>]+>", "", cell))
            n = int(sw(plain, fs) // (cw - 20)) + 1
            if n * fs * 1.35 > rowh:
                print("table cell too tall:", plain, n, "lines")
    hd = "".join(p(f"width:{cw}px;flex:none;font-size:{fs - 2}px;font-weight:700;color:{head_color}", e(t)) for t, cw in cols)
    out = [f'<div style="height:{rowh - 12}px;display:flex;flex-direction:row;align-items:center">{hd}</div>'] if head else []
    for r, row in enumerate(rows):
        cells = ""
        for c, (cell, (t, cw)) in enumerate(zip(row, cols)):
            col = colors.get((r, c), INK)
            fam = MONO if c in mono_cols else SANS
            cells += p(f"width:{cw}px;flex:none;padding-right:16px;box-sizing:border-box;font-family:{fam};font-size:{fs}px;line-height:1.35;color:{col};font-weight:{700 if (r, c) in colors else 400};word-break:keep-all", cell)
        out.append(f'<div style="min-height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


def src_lines(rel, which="end"):
    base = os.path.join(HERE, "..", "start") if which == "start" else os.path.join(FRONT, which)
    return open(os.path.join(base, rel)).read().rstrip("\n").split("\n")


def res_file(key):
    return RES["files"][key].rstrip("\n").split("\n")


# ---------------------------------------------------------------- a reconstructed my-shop page (Tailwind sizes, css px)
AM50, AM100, AM200, AM300, AM700, AM900 = "#FFFBEB", "#FEF3C7", "#FDE68A", "#FCD34D", "#B45309", "#78350F"
G700, R50, R100, R700, GR400 = "#15803D", "#FEF2F2", "#FEE2E2", "#B91C1C", "#9CA3AF"
PSANS = "'Noto Sans KR', Arial, sans-serif"


class Page:
    """my-shop's screen drawn from React 14강's components with today's ProductCard, in css px (560 wide like 92 and 93).
    cards: (name, price, soldOut, message, error). top: 'list' (header, cart, search) or a scroll offset y0."""
    W = 560

    def __init__(self, cards=(), count=0, error=None, loading=False):
        self.items, self.boxes, self.rects = [], [], {}
        y = 40
        self.add("h1", 40, y, 480, 40, f'<p style="font-size:36px;line-height:40px;font-weight:700;color:{AM900};text-align:center">우리 문구 상품</p>')
        y += 48
        self.add("sub", 40, y, 480, 24, f'<p style="font-size:16px;line-height:24px;color:{AM700};text-align:center">매일 9시부터 21시까지 열어요</p>')
        y += 48
        self.add("cart", 88, y, 384, 60, f'<p style="height:60px;box-sizing:border-box;padding:16px;border-radius:12px;background:{AM900};color:#FFFFFF;font-size:18px;line-height:28px;font-weight:700;text-align:center">장바구니 {count}개</p>')
        y += 84
        self.add("search", 88, y, 384, 42, f'<p style="height:42px;box-sizing:border-box;padding:8px 16px;border-radius:8px;border:1px solid {AM300};background:#FFFFFF;color:#9CA3AF;font-size:16px;line-height:24px">상품 찾기</p>')
        y += 42
        if loading:
            y += 24
            self.add("loading", 40, y, 480, 28, f'<p style="font-size:18px;line-height:28px;color:{AM700};text-align:center">상품을 불러오는 중이에요…</p>')
            y += 28
        if error:
            y += 24
            self.add("error", 88, y, 384, 124, f'<div style="height:124px;box-sizing:border-box;padding:16px;border-radius:12px;background:{R50};text-align:center;font-weight:700;color:{R700}">'
                     f'<p style="font-size:16px;line-height:24px">{e(error)}</p><p style="display:block;width:fit-content;margin:12px auto 0 auto;padding:8px 20px;border-radius:999px;background:{R700};color:#FFFFFF;font-size:16px;line-height:24px">다시 시도</p></div>')
            y += 124
        for k, (name, price, sold, msg, err) in enumerate(cards):
            y += 24
            h = 48 + 32 + 8 + 28 + 16 + (24 if sold else 40) + 2
            extra = ""
            if msg:
                extra += f'<p style="margin-top:12px;font-size:16px;line-height:24px;font-weight:700;color:{G700}">{e(msg)}</p>'
                h += 36
            if err:
                extra += f'<p style="margin-top:12px;padding:12px;border-radius:12px;background:{R50};font-size:16px;line-height:24px;font-weight:700;color:{R700}">{e(err)}</p>'
                h += 12 + 48
            badge_ = (f'<span style="margin-left:8px;padding:4px 12px;border-radius:999px;background:{R100};color:{R700};font-size:14px;line-height:20px;font-weight:700;vertical-align:middle">품절</span>' if sold else "")
            act = (f'<p style="margin-top:16px;font-size:16px;line-height:24px;font-weight:700;color:{GR400}">오늘은 품절이에요</p>' if sold else
                   f'<p style="display:block;width:fit-content;margin-top:16px;padding:8px 20px;border-radius:999px;background:{G700};color:#FFFFFF;font-size:16px;line-height:24px;font-weight:700">주문</p>')
            self.add(f"card{k}", 88, y, 384, h,
                     f'<div style="height:{h}px;box-sizing:border-box;padding:24px;border-radius:16px;border:1px solid {AM200};background:#FFFFFF;box-shadow:0 4px 6px -1px rgba(0,0,0,.1),0 2px 4px -2px rgba(0,0,0,.1)">'
                     f'<p style="font-size:24px;line-height:32px;font-weight:700;color:{AM900};white-space:nowrap">{e(name)}{badge_}</p>'
                     f'<p style="margin-top:8px;font-size:18px;line-height:28px;color:{AM700}">{price}원</p>{act}{extra}</div>')
            if msg:
                self.rects[f"msg{k}"] = (88 + 24, y + h - 24 - 24, 336, 24)
            if err:
                self.rects[f"err{k}"] = (88 + 24, y + h - 24 - 48, 336, 48)
            if not sold:
                self.rects[f"btn{k}"] = (88 + 24, y + 24 + 32 + 8 + 28 + 16, 76, 40)
            y += h
        y += 40
        self.add("footer", 40, y, 480, 20, f'<p style="font-size:14px;line-height:20px;color:{AM700};text-align:center">우리구 문구로 1 · 전화 02-123-4567</p>')
        self.height = y + 20 + 40

    def add(self, key, x, y, w, h, inner):
        self.rects[key] = (x, y, w, h)
        self.boxes.append((x, y, w, h))
        self.items.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px">{inner}</div>')

    def html(self, y0=0, h=None):
        """Only what the window shows (y0 to y0 + h): the parts scrolled out of sight are left out."""
        h = h or self.height
        seen = [it for it, (_, y, _, hh) in zip(self.items, self.boxes) if y < y0 + h and y + hh > y0]
        return (f'<div style="position:absolute;left:0;top:{y0}px;width:{self.W}px;height:{h}px;background:{AM50}"></div>'
                f'<div style="position:absolute;left:0;top:0;width:{self.W}px;font-family:{PSANS}">' + "".join(seen) + '</div>')


class Browser:
    """A browser window (address bar + page). The page is drawn at css px and scaled to w; y0 scrolls it; h_css is the
    visible height. pt(x, y) maps a point of the page onto the slide."""
    def __init__(self, left, top, w, page, url="localhost:5173", h_css=520, y0=0, tid=None, attrs=""):
        self.left, self.top, self.w, self.page, self.url, self.y0, self.h_css = left, top, w, page, url, y0, h_css
        self.s = w / Page.W
        self.h = int(BAR + h_css * self.s)
        self.tid, self.attrs = tid, attrs

    def pt(self, x, y):
        return self.left + x * self.s, self.top + BAR + (y - self.y0) * self.s

    def rect(self, key, pad=6):
        r = self.page.rects[key]
        x, y = self.pt(r[0], r[1])
        return x - pad, y - pad, r[2] * self.s + 2 * pad, r[3] * self.s + 2 * pad

    def html(self, extra=""):
        idt = f' id="{self.tid}"' if self.tid else ""
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:{AM50};box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                + '</div>'
                + f'<div style="position:absolute;left:0;top:{BAR}px;width:{Page.W}px;height:{self.h_css}px;overflow:hidden;transform:scale({self.s:.4f});transform-origin:0 0">'
                + f'<div style="position:absolute;left:0;top:{-self.y0}px;width:{Page.W}px;height:{self.page.height}px">{self.page.html(self.y0, self.h_css)}</div></div>'
                + extra + '</div>')


def drawn(x, y, text="재구성 그림"):
    """A small gray note under a drawn browser or Console: it is not a screenshot."""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;font-size:20px;font-weight:700;color:{GRAY};white-space:nowrap", e(text))


PRODUCTS4 = [("스프링노트", 4500, False), ("볼펜", 5000, True), ("필통", 5500, False), ("가위", 4800, False)]


def cards(products, msgs=None, errs=None):
    msgs, errs = msgs or {}, errs or {}
    return [(n, pr, s, msgs.get(n), errs.get(n)) for n, pr, s in products]


def products_from(out):
    return [(m["name"], m["price"], m["soldOut"]) for m in json.loads(out)]


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
