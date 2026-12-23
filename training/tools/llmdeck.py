"""Slide helpers for the LLM courses (138~174). Same look as the backend decks (130-http-rest): one focal object a slide,
real terminal output, leader tags instead of cards, the "왜 이렇게 쓰나요?" line bottom left.

A chapter's tools/gen.py does:

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
    from llmdeck import *
    d = Deck(sys.argv[1], "LLM은 어떻게 답을 만드나요", subject="LLM API와 프롬프팅", n=1)

    o = d.page("why", "들어가기", "같은 질문에 답이 매번 달라요")
    t = Term(96, 200, 1728, rows)
    o += [t.html(), tag(...)]
    d.save("why", o, "발표자 노트 …", part=("p1", "들어가기"))
    ...
    d.finish(order=[...], parts=[...])

Nothing here needs a browser. Widths are estimated (tw for mono, sw for sans) and d.lint() prints every slide whose
text probably leaves its box, so fix those before the browser checks (check.js, boxcheck.js) on a machine that has one.
"""

import html, json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from highlight import *  # noqa: F401,F403  (ring, underline, box, WIPE, STAGGER, lspot, zoom, pulse, ...)

SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD, GROUND = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF", "#F6F5F1"
BL, GR, OR, PUR, RED, TEAL, GRAY, MAG, SLATE = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180", "#A23B72", "#3F5873"
RC = TEAL  # eyebrow color of the LLM courses
LT = {BL: "#8FB3FF", OR: "#F2B66D", RED: "#FF8A80", SUB: "#E6E6E6", PUR: "#C4B2FF", TEAL: "#5FD3D9", GR: "#7EE787", MAG: "#F29AC6",
      GRAY: "#B8BEC9", INK: "#FFFFFF", SLATE: "#A9C1DA"}

LEFT, RIGHT, TOP, BOTTOM = 96, 1824, 196, 948   # content box under the title, above the "왜" line
FULLW = RIGHT - LEFT                             # 1728
WARN = []


def e(s):
    return html.escape(str(s), quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def lt(c):
    """The same role color, lightened for a label on a dark terminal or editor."""
    return LT.get(c, c)


# ---------- text width estimates (no browser here) ----------

def _wide(ch):
    o = ord(ch)
    return 0x1100 <= o <= 0x11FF or 0x3000 <= o <= 0x9FFF or 0xAC00 <= o <= 0xD7A3 or 0xFF00 <= o <= 0xFFEF


def _em(ch):
    """Advance of a wide character in Noto Sans KR, measured in Chromium: Hangul syllables 0.92 em, CJK and full-width 1 em."""
    return 0.92 if 0xAC00 <= ord(ch) <= 0xD7A3 else 1.0


# Symbols JetBrains Mono (the Google Fonts subset) does not have: they fall back to Noto Sans KR at 1 em, not 0.6 em.
MONO_WIDE = set("→←↑↓■▶│├└─≈≤≥≠√①②③④⑤⑥⑦⑧⑨✅✨☕")


def tw(s, fs):
    """Width of a JetBrains Mono string: ASCII 0.6 em, Hangul (falls back to Noto Sans KR) 0.92 em."""
    return sum(fs * (_em(ch) if _wide(ch) else 1.0 if ch in MONO_WIDE or ord(ch) >= 0x1F300 else 0.6) for ch in str(s))


def sw(s, fs, bold=False):
    """Width of a Noto Sans KR string: Hangul 0.92 em, Latin about 0.56 em (0.6 bold), space 0.26 em."""
    w = 0
    for ch in str(s):
        if _wide(ch):
            w += fs * _em(ch)
        elif ch == " ":
            w += fs * 0.26
        elif ch in "il.,:;'|!":
            w += fs * 0.28
        elif ch.isupper() or ch in "mwMW@%":
            w += fs * (0.72 if bold else 0.68)
        else:
            w += fs * (0.6 if bold else 0.56)
    return w


def wrap_mono(s, fs, width):
    """Breaks one terminal line the way a terminal does: at the right edge, by characters."""
    out, cur = [], ""
    for ch in s:
        if tw(cur + ch, fs) > width and cur:
            out.append(cur)
            cur = ch
        else:
            cur += ch
    out.append(cur)
    return out


def warn(sid, msg):
    WARN.append(f"{sid}: {msg}")


# ---------- build-ins ----------

def fade(order):
    return f' data-build-in="fade order {order}"' if order else ""


def rise(order):
    return f' data-build-in="rise order {order}"' if order else ""


def fly(order, src):
    return f' data-build-in="fly order {order}" data-from="{src}"'


# ---------- small parts ----------

def tag(x, y, text, color, order=None, size=28, lead=True, w=None, mono=False, attrs=""):
    """A leader label '← text' whose middle sits on y. No box (annotations.md)."""
    at = (fade(order) if order else "") + attrs
    ws = f"width:{w}px;white-space:normal;word-break:keep-all;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y - size * 0.72:.0f}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;"
             f"font-weight:700;line-height:1.45;color:{color}", ("← " if lead else "") + text, at)


def note(x, y, w, text, color=None, size=26, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.5;color:{color or SUB};word-break:keep-all", text, attrs)


def caption(y, text, order=None, color=None, size=30, x=LEFT, w=FULLW):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all",
             text, rise(order) if order else "")


def tint(order, x, y, w, h, color, alpha=0.22, r=6, dark=False):
    """A highlighter band. dark=True (on a terminal or editor) blends with screen, so the letters under it stay bright."""
    blend = ";mix-blend-mode:screen" if dark else ""
    c = color.lstrip("#")
    rr, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return f'<div{fade(order)} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;border-radius:{r}px;background:rgba({rr},{g},{b},{alpha}){blend}"></div>'


def outline(order, x, y, w, h, color, width=4, r=10, attrs="", dash=False):
    st = "dashed" if dash else "solid"
    return f'<div{fade(order)}{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border:{width}px {st} {color};border-radius:{r}px"></div>'


def why(text, order=None):
    """The one-line "왜 이렇게 쓰나요?" box, bottom left on every deck (CLAUDE.md 2-3). One sentence."""
    return (f'<div id="why"{rise(order)} style="position:absolute;left:96px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;'
            f'align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF6FA;border:2px solid #A9D7E6">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{RC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def arrow(x1, y1, x2, y2, color, order=None, width=5, head=18, dash=False, wipe=False):
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45)
    hx2, hy2 = x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45)
    at = (WIPE(order) if wipe else fade(order)) if order else ""
    da = ' stroke-dasharray="12 10"' if dash else ""
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/><path d="M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/></g></svg>')


def chip(x, y, text, color, attrs="", fs=26, mono=True, tid=None, bg="#FFFFFF", fill=False):
    """A small token on the ground (a model name, a number). fill=True paints it in the color with white text."""
    idt = f' id="{tid}"' if tid else ""
    fg, bgc = ("#FFFFFF", color) if fill else (color, bg)
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;padding:6px 16px;border-radius:10px;background:{bgc};border:3px solid {color};"
             f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap", e(text), idt + attrs)


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg=GROUND):
    """A short badge centred on (x, y), sitting on a line."""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};"
             f"font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", e(text), fade(order) + attrs)


def badge(x, y, n, color, order=None, size=52):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;"
             f"font-size:{size * 0.54:.0f}px;font-weight:900;line-height:{size}px;text-align:center", str(n), fade(order))


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, mono=True):
    """A node of a diagram: a title and one small line under it."""
    idt = f' id="{tid}"' if tid else ""
    at = rise(order) + attrs
    if sw(title, fs, True) > w - 24:
        warn("nbox", f"'{title}' may not fit {w}px")
    s = (f'<div{idt}{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};'
         f'border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px;padding:0 12px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", e(title)))
    if sub:
        s += p(f"font-family:{SANS};font-size:22px;line-height:1.35;color:{subc or SUB};text-align:center;word-break:keep-all", e(sub))
    return s + '</div>'


def svgpath(pid, d):
    return (f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none">'
            f'<path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>')


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};"
             f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", e(text), attrs)


def bar(x, y, w, h, color, order=None, tid=None, label_=None, value=None, fs=26):
    """A horizontal bar of a chart, with a label on its left and the value at its end. WIPE draws it."""
    idt = f' id="{tid}"' if tid else ""
    out = f'<div{idt}{WIPE(order) if order else ""} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{max(w, 4):.0f}px;height:{h}px;border-radius:8px;background:{color}"></div>'
    if label_:
        out += p(f"position:absolute;left:{x - 24 - sw(label_, fs, True):.0f}px;top:{y + h / 2 - fs * 0.72:.0f}px;font-size:{fs}px;font-weight:700;line-height:1.45;color:{INK};white-space:nowrap", e(label_))
    if value is not None:
        out += p(f"position:absolute;left:{x + w + 18:.0f}px;top:{y + h / 2 - fs * 0.72:.0f}px;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap", e(value), fade(order))
    return out


def table(x, y, w, cols, rows, fs=26, rowh=72, head_color=SUB, attrs="", colors=None, mono_cols=(), tid=None):
    """A plain table: cols = [(title, width)], rows = list of cell lists (HTML allowed). colors[(r, c)] colors and bolds one cell."""
    colors = colors or {}
    idt = f' id="{tid}"' if tid else ""
    if sum(cw for _, cw in cols) > w + 1:
        warn("table", f"columns {sum(cw for _, cw in cols)}px wider than {w}px")
    hd = "".join(p(f"width:{cw}px;flex:none;font-size:{fs - 2}px;font-weight:700;color:{head_color}", e(t)) for t, cw in cols)
    out = [f'<div style="height:{rowh - 12}px;display:flex;flex-direction:row;align-items:center">{hd}</div>']
    for r, row in enumerate(rows):
        cells = ""
        for c, cell in enumerate(row):
            cw = cols[c][1]
            col = colors.get((r, c), INK)
            fam = MONO if c in mono_cols else SANS
            cells += p(f"width:{cw}px;flex:none;padding-right:16px;box-sizing:border-box;font-family:{fam};font-size:{fs}px;line-height:1.35;color:{col};"
                       f"font-weight:{700 if (r, c) in colors else 400};word-break:keep-all", cell)
        out.append(f'<div style="min-height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
    return f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


def table_h(rows, rowh=72):
    """Height of table() without wrapped cells."""
    return rowh - 12 + len(rows) * rowh


# ---------- terminal ----------

TERM_BG = "#1E1E1E"
TC = {"cmd": "#FFFFFF", "out": "#C9D1D9", "ok": "#7EE787", "err": "#FF7B72", "dim": "#8B949E", "warn": "#E3B341", "hdr": "#C9D1D9",
      "you": "#F2B66D", "ai": "#C9D1D9", "json": "#A5D6FF", "py": "#FFFFFF"}


class Term:
    """A terminal window. rows: (kind, text). kind cmd gets a gray '$ ' in front, 'py' a gray '>>> '.
    y(i) is the middle of row i; word(i, w) is the box (x, y, w, h) of a word on row i, for ring/underline/tint/tag."""

    def __init__(self, x, y, w, rows, fs=24, title="터미널", attrs="", tid=None, lh=1.5, wrap=True, max_h=None, sid=""):
        self.x, self.top, self.w, self.fs, self.lh = x, y, w, fs, lh
        self.title, self.attrs, self.tid = title, attrs, tid
        if title.startswith("psql"):   # SQL is typed inside psql: a shell "$" would be wrong
            rows = [("cmd2" if k == "cmd" else k, t) for k, t in rows]
        room = w - 48 - 4
        if wrap:
            out = []
            for kind, text in rows:
                pre = "$ " if kind == "cmd" else (">>> " if kind == "py" else "")
                parts = wrap_mono(pre + text, fs, room)
                parts[0] = parts[0][len(pre):]
                out.append((kind, parts[0]))
                out += [({"cmd": "cmd2", "py": "py2"}.get(kind, kind), t) for t in parts[1:]]  # a wrapped line has no second prompt
            rows = out
        self.rows = rows
        # psql pads a Hangul letter as two cells (1.2em) but the glyph is 0.92em: widen it inside a table so the bars line up
        self.grid = set()
        for i, (_, t) in enumerate(rows):
            if re.match(r"-+(\+-+)+$", t):
                self.grid.add(i - 1)
                j = i + 1
                while j < len(rows) and "|" in rows[j][1]:
                    self.grid.add(j)
                    j += 1
        self.h = int(52 + 16 + len(rows) * fs * lh + 18)
        if max_h and self.h > max_h:
            warn(sid or title, f"terminal {self.h}px taller than {max_h}px")
        if y + self.h > 1060:
            warn(sid or title, f"terminal bottom at {y + self.h}px leaves the slide")

    def y(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh + self.fs * self.lh / 2

    def ly(self, i):
        return self.top + 52 + 16 + i * self.fs * self.lh

    def x0(self, i):
        k = self.rows[i][0]
        return self.x + 24 + (tw("$ ", self.fs) if k == "cmd" else tw(">>> ", self.fs) if k == "py" else 0)

    def rtw(self, i, s):
        """Width of s on row i."""
        return tw(s, self.fs) + (0.28 * self.fs * len(re.findall("[가-힣]", s)) if i in self.grid else 0)

    def xs(self, i, prefix):
        return self.x0(i) + self.rtw(i, prefix)

    def find(self, needle, nth=0):
        """Row index of the nth row that holds needle."""
        hits = [i for i, (_, t) in enumerate(self.rows) if needle in t]
        if len(hits) <= nth:
            raise ValueError(f"'{needle}' not on the terminal '{self.title}'")
        return hits[nth]

    def word(self, i, w, nth=0):
        """Box of word w on row i. i=None looks for the first row that holds w (rows may wrap)."""
        if i is None:
            i = self.find(w)
        l = self.rows[i][1]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        return self.xs(i, l[:k]), self.ly(i), self.rtw(i, w), self.fs * self.lh

    def end(self, i):
        """x just after the last character of row i."""
        return self.x0(i) + self.rtw(i, self.rows[i][1])

    def box(self, order, i, w, color=RED, pad=2, nth=0, width=3):
        x, y, ww, h = self.word(i, w, nth)
        return box(order, x - pad, y + 2, ww + 2 * pad, h - 4, lt(color), width, 8)

    def under(self, order, i, w, color=OR, nth=0, width=5):
        x, y, ww, h = self.word(i, w, nth)
        return underline(order, x, x + ww, y + h - 3, lt(color), width)

    def mark(self, order, i, w, color, nth=0, alpha=0.38):
        x, y, ww, h = self.word(i, w, nth)
        return tint(order, x - 4, y + 3, ww + 8, h - 6, color, alpha, dark=True)

    def ring(self, order, i, w, color=RED, nth=0):
        x, y, ww, h = self.word(i, w, nth)
        # rows are packed close together: a pen-drawn oval would cross the letters around the word (highlight.py box())
        return box(order, round(x - 3), round(y + 1), round(ww + 6), round(h - 2), lt(color), 4, 12)

    def rows_band(self, order, i0, i1, color, alpha=0.18):
        """A tint behind rows i0..i1 (whole width)."""
        return tint(order, self.x + 12, self.ly(i0) + 2, self.w - 24, (i1 - i0 + 1) * self.fs * self.lh - 4, color, alpha, dark=True)

    def lsp(self, order, i, n=1, bar_=None):
        return lspot(order, self.x, self.top + 52, self.w, self.h - 52, self.ly(i), n * self.fs * self.lh, TERM_BG, bar_ or RC)

    def tag(self, order, i, text, color, gap=36, size=26, w=None):
        """A leader tag on the dark terminal, right of row i's text."""
        x = self.end(i) + gap
        if w is None and x + sw("← " + text, size, True) > self.x + self.w - 16:
            warn(self.title, f"tag '{text}' runs past the terminal")
        return tag(x, self.y(i), e(text), lt(color), order, size, w=w)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        lh = self.fs * self.lh
        rows = []
        for i, (kind, text) in enumerate(self.rows):
            pre = ""
            if kind == "cmd":
                pre = p(f"font-family:{MONO};font-size:{self.fs}px;color:#8B949E;white-space:pre", "$&#160;")
            elif kind == "py":
                pre = p(f"font-family:{MONO};font-size:{self.fs}px;color:#8B949E;white-space:pre", "&gt;&gt;&gt;&#160;")
            col = TC.get({"cmd2": "cmd", "py2": "py"}.get(kind, kind), TC["out"])
            body = e(text).replace(" ", "&#160;") or "&#160;"
            if i in self.grid:
                body = re.sub("[가-힣]+", lambda m: f'<span style="letter-spacing:0.28em">{m[0]}</span>', body)
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{col}", body) + "</div>")
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
                f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB;white-space:nowrap", e(self.title)) + '</div>'
                + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def out_rows(text, kind="out", keep=None, err_words=("Error", "error", "Traceback", "실패", "Exception")):
    """Rows for a real output: one row a line. Lines with an error word are red. keep=(first, last) cuts the middle and
    writes the cut on one dim row (say so in the notes)."""
    lines = text.rstrip("\n").split("\n")
    if keep and len(lines) > keep[0] + keep[1]:
        cut = len(lines) - keep[0] - keep[1]
        lines = lines[:keep[0]] + [f"… ({cut}줄 줄였어요)"] + (lines[-keep[1]:] if keep[1] else [])
    rows = []
    for l in lines:
        if l.startswith("… (") and l.endswith("줄 줄였어요)"):
            rows.append(("dim", l))
        elif any(w in l for w in err_words):
            rows.append(("err", l))
        else:
            rows.append((kind, l))
    return rows


def fit_fs(rows, w, fs, min_fs=16):
    """Largest font size (<= fs) at which every row fits w without wrapping."""
    while fs > min_fs:
        room = w - 48 - 4
        if max(tw(("$ " if k == "cmd" else ">>> " if k == "py" else "") + t, fs) for k, t in rows) <= room:
            break
        fs -= 1
    return fs


# ---------- code editor (VS Code Dark Modern) ----------

ED_BG, ED_TAB, ED_TABH, ED_PAD = "#1F1F1F", "#181818", 56, 18
SY = {"kw": "#569CD6", "ctl": "#C586C0", "str": "#CE9178", "num": "#B5CEA8", "var": "#9CDCFE", "fn": "#DCDCAA", "punc": "#D4D4D4",
      "com": "#6A9955", "cls": "#4EC9B0", "dec": "#DCDCAA", "self": "#569CD6", "fstr": "#569CD6", "key": "#9CDCFE", "text": "#D4D4D4"}
PY_CTL = {"import", "from", "return", "if", "elif", "else", "for", "while", "in", "try", "except", "finally", "with", "as", "raise", "break",
          "continue", "pass", "yield", "await", "async", "not", "and", "or", "is"}
PY_KW = {"def", "class", "lambda", "True", "False", "None", "global", "nonlocal"}
PY_BUILTIN = {"print", "len", "range", "str", "int", "float", "list", "dict", "set", "tuple", "open", "sum", "max", "min", "sorted", "enumerate",
              "isinstance", "type", "round", "any", "all", "bool", "super", "next", "iter"}
PYRE = re.compile(r'#.*$|[rRfFbB]?"""[\s\S]*?"""|[rRfFbB]?\'\'\'[\s\S]*?\'\'\'|[rRfFbB]{0,2}"(?:[^"\\]|\\.)*"|[rRfFbB]{0,2}\'(?:[^\'\\]|\\.)*\''
                  r'|@[A-Za-z_][\w.]*|\d[\d_]*(?:\.\d+)?|[A-Za-z_][\w]*|\S| +')
SHRE = re.compile(r'#.*$|"(?:[^"\\]|\\.)*"|\'[^\']*\'|--?[\w-]+|\$\w+|\S+| +')
JSONRE = re.compile(r'"(?:[^"\\]|\\.)*"(?=\s*:)|"(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?|true|false|null|\S| +')


def _sp(c, t):
    return f'<span style="color:{SY.get(c, c)}">{e(t).replace(" ", "&#160;")}</span>'


def py_line(line, prev=None):
    """One Python line to colored HTML. prev is the token before (to color def/class names)."""
    out, last = [], None
    toks = PYRE.findall(line)
    for i, t in enumerate(toks):
        if t.startswith("#"):
            out.append(_sp("com", t))
        elif re.match(r'^[rRfFbB]{0,2}("|\')', t):
            out.append(_sp("str", t))
        elif t.startswith("@"):
            out.append(_sp("dec", t))
        elif re.match(r"^\d", t):
            out.append(_sp("num", t))
        elif re.match(r"^[A-Za-z_]", t):
            nxt = next((u for u in toks[i + 1:] if u.strip()), "")
            if t in PY_CTL:
                out.append(_sp("ctl", t))
            elif t in PY_KW:
                out.append(_sp("kw", t))
            elif last in ("def",):
                out.append(_sp("fn", t))
            elif last in ("class",):
                out.append(_sp("cls", t))
            elif t == "self":
                out.append(_sp("self", t))
            elif nxt == "(":
                out.append(_sp("cls" if t[:1].isupper() else "fn", t))
            elif t[:1].isupper() and not t.isupper():
                out.append(_sp("cls", t))
            else:
                out.append(_sp("var", t))
        else:
            out.append(_sp("punc", t))
        if t.strip():
            last = t
    return "".join(out) or "&#160;"


def py_lines(lines):
    """Python lines to colored HTML, keeping a triple-quoted string open across lines."""
    out, q = [], None
    for line in lines:
        head = ""
        if q:
            k = line.find(q)
            if k < 0:
                out.append(_sp("str", line) if line else "&#160;")
                continue
            head, line, q = _sp("str", line[:k + 3]), line[k + 3:], None
        for m in PYRE.finditer(line):
            o = re.match(r"[rRfFbB]{0,2}(\"\"\"|''')", line[m.start():])
            if o and line.find(o[1], m.start() + len(o[0])) < 0:
                q = o[1]
                head += (py_line(line[:m.start()]) if m.start() else "") + _sp("str", line[m.start():])
                break
        else:
            head += py_line(line) if line or not head else ""
        out.append(head)
    return out


def sh_line(line):
    out = []
    for t in SHRE.findall(line):
        if t.startswith("#"):
            out.append(_sp("com", t))
        elif t[:1] in "\"'":
            out.append(_sp("str", t))
        elif t.startswith("-"):
            out.append(_sp("kw", t))
        else:
            out.append(_sp("text", t))
    return "".join(out) or "&#160;"


SQL_KW = {"CREATE", "EXTENSION", "IF", "NOT", "EXISTS", "TABLE", "INSERT", "INTO", "VALUES", "SELECT", "FROM", "WHERE", "ORDER",
          "BY", "LIMIT", "AS", "DROP", "PRIMARY", "KEY", "NULL", "AND", "OR", "INDEX", "USING", "ON"}


def sql_line(line):
    out = []
    for t in re.findall(r"--.*|'[^']*'|\s+|[A-Za-z_]\w*|\d+(?:\.\d+)?|.", line):
        if t.startswith("--"):
            out.append(_sp("com", t))
        elif t[0] == "'" and len(t) > 1:
            out.append(_sp("str", t))
        elif t[0].isdigit():
            out.append(_sp("num", t))
        elif t.upper() in SQL_KW:
            out.append(_sp("kw", t))
        else:
            out.append(_sp("text", t))
    return "".join(out) or "&#160;"


def json_line(line):
    out = []
    for t in JSONRE.findall(line):
        if t.startswith('"') and re.match(r'"(?:[^"\\]|\\.)*"$', t) and line[line.find(t) + len(t):].lstrip().startswith(":"):
            out.append(_sp("key", t))
        elif t.startswith('"'):
            out.append(_sp("str", t))
        elif re.match(r"^-?\d", t):
            out.append(_sp("num", t))
        elif t in ("true", "false", "null"):
            out.append(_sp("kw", t))
        else:
            out.append(_sp("punc", t))
    return "".join(out) or "&#160;"


def plain_line(line):
    return _sp("text", line) if line else "&#160;"


LANG = {"py": ("PY", "#3E9FD6", py_line), "sh": ("SH", "#89D185", sh_line), "sql": ("SQL", "#E38C00", sql_line), "json": ("{ }", "#CBCB41", json_line),
        "md": ("MD", "#519ABA", plain_line), "txt": ("TXT", "#8B949E", plain_line), "yml": ("YML", "#CB171E", plain_line),
        "toml": ("TOML", "#9C4221", plain_line)}


class Code:
    """A code editor card. code is the real file text. y(i), word(i, w), lsp(order, i, n) like Term.
    hl maps a line number (0-based) to a role color: the line gets a tint (green run, red error, blue mark, orange note)."""

    def __init__(self, x, y, w, code, title="main.py", lang="py", fs=26, path=None, attrs="", tid=None, hl=None, sid="", lh=1.55):
        self.x, self.top, self.w, self.fs, self.lh = x, y, w, fs, lh
        self.lines = code.rstrip("\n").split("\n")
        self.title, self.lang, self.path, self.attrs, self.tid, self.hl = title, lang, path, attrs, tid, hl or {}
        self.h = int(ED_TABH + 2 * ED_PAD + len(self.lines) * fs * lh)
        widest = max(tw(l, fs) for l in self.lines)
        if widest > w - 36 - 24:
            warn(sid or title, f"code line {widest:.0f}px wider than the card ({w - 60}px)")
        if y + self.h > 1060:
            warn(sid or title, f"code card bottom at {y + self.h}px leaves the slide")

    def y(self, i):
        return self.top + ED_TABH + ED_PAD + i * self.fs * self.lh + self.fs * self.lh / 2

    def ly(self, i):
        return self.top + ED_TABH + ED_PAD + i * self.fs * self.lh

    def xs(self, i, prefix):
        return self.x + 36 + tw(prefix, self.fs)

    def find(self, needle, nth=0):
        hits = [i for i, l in enumerate(self.lines) if needle in l]
        if len(hits) <= nth:
            raise ValueError(f"'{needle}' not in {self.title}")
        return hits[nth]

    def word(self, i, w, nth=0):
        if i is None:
            i = self.find(w)
        l = self.lines[i]
        k = -1
        for _ in range(nth + 1):
            k = l.index(w, k + 1)
        return self.xs(i, l[:k]), self.ly(i), tw(w, self.fs), self.fs * self.lh

    def end(self, i):
        return self.xs(i, self.lines[i])

    def box(self, order, i, w, color=RED, pad=2, nth=0, width=3):
        x, y, ww, h = self.word(i, w, nth)
        return box(order, x - pad, y + 3, ww + 2 * pad, h - 6, lt(color), width, 8)

    def under(self, order, i, w, color=OR, nth=0, width=5):
        x, y, ww, h = self.word(i, w, nth)
        return underline(order, x, x + ww, y + h - 4, lt(color), width)

    def mark(self, order, i, w, color, nth=0, alpha=0.4):
        x, y, ww, h = self.word(i, w, nth)
        return tint(order, x - 4, y + 4, ww + 8, h - 8, color, alpha, dark=True)

    def ring(self, order, i, w, color=RED, nth=0):
        x, y, ww, h = self.word(i, w, nth)
        # rows are packed close together: a pen-drawn oval would cross the letters around the word (highlight.py box())
        return box(order, round(x - 3), round(y + 1), round(ww + 6), round(h - 2), lt(color), 4, 12)

    def band(self, order, i0, i1, color, alpha=0.22):
        return tint(order, self.x + 8, self.ly(i0) + 2, self.w - 16, (i1 - i0 + 1) * self.fs * self.lh - 4, color, alpha, dark=True)

    def lsp(self, order, i, n=1, bar_=None):
        return lspot(order, self.x, self.top + ED_TABH, self.w, self.h - ED_TABH, self.ly(i), n * self.fs * self.lh, ED_BG, bar_ or RC)

    def tag(self, order, i, text, color, gap=36, size=26, w=None):
        x = self.end(i) + gap
        if w is None and x + sw("← " + text, size, True) > self.x + self.w - 16:
            warn(self.title, f"tag '{text}' runs past the code card")
        return tag(x, self.y(i), e(text), lt(color), order, size, w=w)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        lab, labc, fn = LANG.get(self.lang, LANG["txt"])
        lh = self.fs * self.lh
        rows = []
        colored = py_lines(self.lines) if self.lang == "py" else [fn(l) for l in self.lines]
        for i, l in enumerate(colored):
            bg = ""
            if i in self.hl:
                c = self.hl[i].lstrip("#")
                bg = f"background:rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},0.28);"
            rows.append(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:36px;{bg}font-family:{MONO};font-size:{self.fs}px;'
                        f'white-space:pre;color:{SY["punc"]}"><span style="white-space:pre">{l}</span></div>')
        tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
               f'<div style="height:{ED_TABH - 8}px;min-width:240px;box-sizing:border-box;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
               + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:{labc}", e(lab)) + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF;white-space:nowrap", e(self.title)) + '</div>'
               + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E;white-space:nowrap", e(self.path or "")) + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
                + tab + f'<div style="padding:{ED_PAD}px 0">{"".join(rows)}</div></div>')


def light_code(code, fs=24, lang="py"):
    """Code drawn on a light card (tables, cheatsheet): the editor colors mapped to light ones."""
    fn = LANG.get(lang, LANG["txt"])[2]
    s = "<br>".join(fn(l) for l in code.split("\n"))
    for a, b in (("#D4D4D4", INK), ("#9CDCFE", "#001080"), ("#CE9178", "#A31515"), ("#B5CEA8", "#098658"), ("#DCDCAA", "#795E26"),
                 ("#569CD6", "#0000FF"), ("#C586C0", "#AF00DB"), ("#4EC9B0", "#267F99"), ("#6A9955", "#008000")):
        s = s.replace("color:" + a, "color:" + b)
    return f'<span style="font-family:{MONO};font-size:{fs}px">{s}</span>'


# ---------- a chat bubble (a model's answer on the ground) ----------

def bubble(x, y, w, text, who="모델", color=TEAL, order=None, fs=28, tid=None, attrs="", lines=None):
    """A speech bubble with who on top. Height comes from an estimate of the wrapped lines (lines= overrides it)."""
    idt = f' id="{tid}"' if tid else ""
    if lines is None:
        lines = sum(max(1, math.ceil(sw(par, fs) / (w - 64))) for par in str(text).split("\n"))
    h = int(30 + 18 + lines * fs * 1.5 + 32)
    body = "<br>".join(e(par) for par in str(text).split("\n"))
    return (f'<div{idt}{rise(order)}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:16px 32px 26px 32px;border-radius:20px;'
            f'background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-size:22px;font-weight:700;color:{color};line-height:1.4", e(who))
            + p(f"margin-top:8px;font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", body) + '</div>'), h


def stack(x, y, w, items, gap=24, attrs=""):
    """A column the browser lays out: use it when item heights are not known (wrapped text). items are HTML strings
    written without position:absolute (bubble_flow, para)."""
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column;gap:{gap}px">' + "".join(items) + '</div>'


def bubble_flow(text, who="모델", color=TEAL, order=None, fs=28):
    """A speech bubble inside stack()."""
    body = "<br>".join(e(par) for par in str(text).split("\n"))
    return (f'<div{rise(order)} style="box-sizing:border-box;padding:16px 32px 26px 32px;border-radius:20px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-size:22px;font-weight:700;color:{color};line-height:1.4", e(who))
            + p(f"margin-top:8px;font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", body) + '</div>')


def para(text, order=None, color=None, size=30, weight=700):
    return p(f"font-size:{size}px;line-height:1.45;font-weight:{weight};color:{color or INK};word-break:keep-all", text, rise(order))


# ---------- the deck ----------

PALETTE = [BL, TEAL, OR, PUR, GR, MAG, SLATE, RED]
ICONS = ["Lightbulb", "Search", "Code", "Activity", "Settings", "Link", "Database", "Tool", "Chat", "Warning", "Star", "Key", "Lock", "Cloud"]


class Deck:
    def __init__(self, out, title, subject, n, course="풀스택 AI/AX 엔지니어", created="2026-12-21T06:00:00Z"):
        self.out, self.title, self.subject, self.n, self.course, self.created = out, title, subject, n, course, created
        os.makedirs(out, exist_ok=True)
        for f in os.listdir(out):
            if f.endswith(".html") or f == "deck.json":
                os.remove(os.path.join(out, f))
        self.order, self.sections, self.notes = [], {}, {}

    # one slide
    def page(self, sid, eyebrow, title, bg=GROUND, transition="fade"):
        if sw(title, 52, True) > FULLW:
            warn(sid, f"title about {sw(title, 52, True):.0f}px, wider than {FULLW}px (two lines push the content down)")
        return [f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
                p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{RC}", e(eyebrow), ' id="eyebrow"'),
                f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:52px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']

    def bare(self, sid, bg=GROUND, transition="fade"):
        return [f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">']

    def save(self, sid, parts, notes, part=None):
        if sid in self.notes:
            raise ValueError("two slides named " + sid)
        if part:
            self.sections[part[0]] = {"description": part[1], "start": sid}
        self.order.append(sid)
        self.notes[sid] = notes
        if len(notes) < 60:
            warn(sid, "speaker notes are very short")
        body = "\n".join(parts)
        for bad in ("핵심", "강력한", "효율적인", "다양한", "쉽고 빠르게", "알아보겠습니다", "살펴봐요", "정리하면", "이처럼", "결론적으로", "—", "–"):
            if bad in body or bad in notes:
                warn(sid, f"'{bad}' (tools/DESIGN.md 3절)")
        with open(os.path.join(self.out, sid + ".html"), "w") as f:
            f.write(body + f"\n<aside>{e(notes)}</aside>\n</section>\n")

    # cover: dark ground, subject line, title with one word slammed, a subtitle and one small drawing on the right
    def cover(self, lines, subtitle, art=(), notes=""):
        o = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
             f'<p style="font-size:28px;font-weight:700;color:#7FD3D9;letter-spacing:2px">{e(self.course)} · {e(self.subject)} {self.n}강</p>',
             f'<h1 id="cov-h1"{SLAM(1)} style="max-width:900px;font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1;word-break:keep-all">{"<br>".join(e(l) for l in lines)}</h1>',
             f'<p style="max-width:900px;font-size:38px;line-height:1.45;color:#BFC6D4;word-break:keep-all">{"<br>".join(e(l) for l in subtitle)}</p>']
        for l in lines:
            if sw(l, 88, True) > 900:
                warn("cover", f"cover line '{l}' wider than 900px")
        o += list(art)
        self.save("cover", o, notes)

    # parts for the toc: (icon, color, title, first sid, last sid)
    def finish(self, want, parts, toc_notes, wrap=("trouble", "cheatsheet"), wrap_label="막힐 때, 정리, 한 장 요약이에요."):
        if sorted(want) != sorted(self.order + ["toc"]):
            raise ValueError(f"missing {[w for w in want if w not in self.order + ['toc']]}, extra {[w for w in self.order if w not in want]}")
        order = list(want)
        page = {sid: i + 1 for i, sid in enumerate(order)}
        for k, (_, _, h_, a_, _) in enumerate(parts):
            self.sections[f"p{k + 1}"] = {"description": h_, "start": a_}
        self.sections["intro"] = {"description": "들어가기", "start": "cover"}
        if wrap:
            self.sections["wrap"] = {"description": "정리", "start": wrap[0]}
        per = 5 if len(parts) > 5 else len(parts)
        t = self.bare("toc") + [f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
        for i, (ic, c, h, a_, b_) in enumerate(parts):
            x, y = 96 + (i // per) * 884, 210 + (i % per) * 132
            if sw(h, 34, True) > 844 - 56 - 44 - 48 - 150:
                warn("toc", f"part title '{h}' is long for the toc row")
            rng = f"{page[a_]}~{page[b_]}쪽" if page[a_] != page[b_] else f"{page[a_]}쪽"
            t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:112px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
                     f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
                     f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY};white-space:nowrap">{rng}</p></div>')
        if wrap:
            col = 1 if len(parts) > 5 else 0
            ty = 210 + (len(parts) - per) * 132 + 30 if col else 210 + len(parts) * 132 + 30
            tx = 980 if col else 96
            t.append(f'<p style="position:absolute;left:{tx}px;top:{ty}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page[wrap[0]]}~{page[wrap[1]]}쪽은 {e(wrap_label)}</p>')
        with open(os.path.join(self.out, "toc.html"), "w") as f:
            f.write("\n".join(t) + "\n<aside>" + e(toc_notes) + "</aside>\n</section>\n")
        deck = {"v": 4, "createdOnFiles": {"v": 1, "at": self.created}, "lists": "js", "title": self.title, "order": order, "sections": self.sections,
                "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                          "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
                "designSystems": []}
        with open(os.path.join(self.out, "deck.json"), "w") as f:
            json.dump(deck, f, ensure_ascii=False, indent=2)
        self.page_of = page
        print(len(order), "slides")
        for w in WARN:
            print("WARN", w)
        return page

    # common closing slides
    def trouble(self, rows, notes, cols=(("메시지·증상", 640), ("원인", 520), ("해결", 568)), fs=24, rowh=88):
        o = self.page("trouble", "막힐 때", "오늘 만난 문제를 메시지나 증상으로 찾아요")
        o.append(table(LEFT, 200, FULLW, list(cols), rows, fs=fs, rowh=rowh, mono_cols=(0,), attrs=STAGGER(1, 60)))
        if 200 + table_h(rows, rowh) > 1000:
            warn("trouble", "table may run off the slide")
        self.save("trouble", o, notes)

    def recap(self, rows, nxt, notes, eyebrow="정리", head="다음 강의"):
        """rows: (when, what, code, color). nxt: one sentence about the next chapter. head: its label (the last lesson has no next one)."""
        o = self.page("recap", eyebrow, "오늘 배운 것을 언제 쓰나요")
        rr = []
        # the middle column grows with its longest name; the first column gives the room back
        mid = max(320, math.ceil(max(tw(r_[1], 26) for r_ in rows)) + 32)
        first = max(520 - (mid - 320), math.ceil(max(sw(r_[0], 28) for r_ in rows)) + 24)
        for when, what, code_, c in rows:
            if first + mid + tw(code_, 22) > 1728:
                warn("recap", f"row '{when}' may not fit")
            rr.append(f'<div style="height:84px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                      + p(f"width:{first}px;flex:none;font-size:28px;color:{INK}", e(when))
                      + p(f"width:{mid}px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{c};white-space:nowrap", e(what))
                      + p(f"flex:1;font-family:{MONO};font-size:22px;color:{SUB};white-space:pre", e(code_)) + '</div>')
        o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:200px;width:1728px;display:flex;flex-direction:column">' + "".join(rr) + '</div>')
        ny = 200 + len(rows) * 84 + 60
        o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{ny}px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
                 + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", head) + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", e(nxt)) + '</div>')
        if ny + 150 > 1040:
            warn("recap", "too many rows")
        self.save("recap", o, notes)

    def cheatsheet(self, title, left, right, notes, kw=(300, 330)):
        """left/right: (heading, color, [(key, meaning)])."""
        o = self.page("cheatsheet", "한 장 요약", title, bg="#FFFFFF")
        for x, (h, c, rows), k in ((96, left, kw[0]), (984, right, kw[1])):
            o.append(p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{c}", e(h)))
            y = 250
            for a_, b_ in rows:
                if tw(a_, 23) > k - 8:
                    warn("cheatsheet", f"key '{a_}' wider than {k}px")
                o.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:88px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                         + p(f"width:{k}px;flex:none;font-family:{MONO};font-size:23px;font-weight:700;color:{c};white-space:nowrap", e(a_))
                         + p(f"flex:1;font-size:24px;line-height:1.35;color:{INK};word-break:keep-all", e(b_)) + '</div>')
                y += 88
            if y > 1040:
                warn("cheatsheet", f"'{h}' has too many rows")
        self.save("cheatsheet", o, notes)


def read_out(here, case_id):
    """A real response saved by the chapter's tools/gen_responses.py (tools/out/<id>.txt)."""
    with open(os.path.join(here, "out", case_id + ".txt"), encoding="utf-8") as f:
        return f.read().rstrip("\n")
