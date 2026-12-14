"""Generates every slide of deck 81 (Vite로 React 프로젝트 만들기) and slides/deck.json.

Story: React code (TypeScript and JSX in App.tsx) put into an index.html the way 74 loaded main.js stops at its
first line, because the browser only reads JavaScript. One command (npm create vite) makes the whole project, three
questions are answered in the order create-vite 9.4.0 asks them, npm install brings the parts, npm run dev
translates and serves them at localhost:5173 and swaps in every saved change. Part 4 puts Oxlint and ESLint on the
same mistake. Part 5 is four real errors, part 6 three real situations.

Every terminal screen is what tools/demo.py recorded in a pseudo terminal (100 columns, colors kept) in
/Users/haneul with Node.js v26.14.0 and npm 11.21.3; every browser picture is a Playwright Chromium shot (tools/shots.js).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: the terminal screen of that step, or the browser; a second object only as a smaller
   satellite that carries the point (framing.md 1, 7)
2. terms are labelled on the screen with leader tags and pen marks, not in cards (annotations.md)
3. say it once: notes carry the explanation, the slide keeps one caption or one "왜 이렇게 쓰나요?" line (craft.md, Restraint)
4. the same thing keeps its look on every slide: npm blue, the create-vite package purple, the folder name green,
   the `--` border orange, the template teal; Oxlint teal, ESLint purple (craft.md, Color and looks)
5. a terminal is a character grid: real lines only, few of them, the rest of the panel quiet (craft.md, Restraint)
6. a comparison changes one thing: with and without `--`, Oxlint and ESLint on the same file (teaching.md)
7. real chrome only where it helps: VS Code editor and terminal, a quiet browser window (craft.md, Chrome and devices)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
JSC = "#087EA4"
def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade", bg="#F6F5F1"):
    return f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">'


def head(eyebrow, title, color=JSC):
    return [p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:52px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


def caption(text, top=960, order=None, left=96, w=1728):
    at = f' data-build-in="rise order {order}"' if order else ' data-build-in="rise"'
    return p(f"position:absolute;left:{left}px;top:{top}px;width:{w}px;font-size:32px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", text, ' id="caption"' + at)


def fade(order):
    return f' data-build-in="fade order {order}"'


def rise(order):
    return f' data-build-in="rise order {order}"'


def fly(order, src):
    return f' data-build-in="fly order {order}" data-from="{src}"'


def tag(x, y, text, color, order=None, size=28, lead=True, w=None, mono=False, attrs=""):
    """A leader label '← text' centred on y. No box."""
    at = (fade(order) if order else "") + attrs
    ws = f"width:{w}px;white-space:normal;word-break:keep-all;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y - size * 0.72:.0f}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.45;color:{color}", ("← " if lead else "") + text, at)


def note(x, y, w, text, color=SUB, size=26, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.5;color:{color};word-break:keep-all", text, attrs)


def num(i, color, size=40):
    return p(f"width:{size + 16}px;height:{size + 16}px;flex:none;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.6:.0f}px;font-weight:900;line-height:{size + 16}px;text-align:center", str(i))


def tw(s, fs):
    """Rendered width of a code string: Hangul about one em, the rest 0.6 em (JetBrains Mono)."""
    return sum(fs * (1.0 if '가' <= ch <= '힣' else 0.6) for ch in s)


def tint(order, x, y, w, h, color, alpha=0.20, r=6):
    c = color.lstrip("#")
    rr, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    at = fade(order) if order else ""
    return f'<div{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;border-radius:{r}px;background:rgba({rr},{g},{b},{alpha})"></div>'




# ---------- JS syntax colors (VS Code Dark Modern) ----------
ED_BG, ED_TAB, ED_LN = "#1F1F1F", "#181818", "#6E7681"
JS = {"kw": "#569CD6", "ctl": "#C586C0", "str": "#CE9178", "num": "#B5CEA8", "var": "#9CDCFE", "fn": "#DCDCAA", "punc": "#D4D4D4",
      "com": "#6A9955", "cls": "#4EC9B0", "const": "#4FC1FF"}
KW = {"import", "from", "export", "default", "const", "let", "var", "true", "false", "null", "undefined", "new", "typeof", "delete", "in", "of", "function", "this", "NaN", "async"}
CTL = {"for", "if", "else", "return", "while", "break", "continue", "await", "try", "catch", "finally", "throw"}
TOKRE = re.compile(r'(//.*$|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|`(?:[^`\\]|\\.)*`|\d+(?:\.\d+)?|[A-Za-z_$가-힣][\w$가-힣]*|=>|===|!==|[^\s\w])|(\s+)')


def jsyn(line):
    out = []
    toks = [m for m in TOKRE.finditer(line)]
    for k, m in enumerate(toks):
        t = m.group(0)
        if m.group(2):
            out.append(t.replace(" ", "&#160;"))
            continue
        nxt = next((x.group(0) for x in toks[k + 1:] if not x.group(2)), "")
        prv = next((x.group(0) for x in reversed(toks[:k]) if not x.group(2)), "")
        if t.startswith("//"):
            c = JS["com"]
        elif t[0] in "\"'":
            c = JS["str"]
        elif t.startswith("`"):
            # template literal: ${ } parts in blue, the expression inside in light blue
            parts = re.split(r"(\$\{[^}]*\})", t)
            for pp in parts:
                if pp.startswith("${"):
                    out.append(f'<span style="color:{JS["kw"]}">${{</span>{jsyn(pp[2:-1])}<span style="color:{JS["kw"]}">}}</span>')
                elif pp:
                    out.append(f'<span style="color:{JS["str"]}">{e(pp)}</span>')
            continue
        elif prv in ("<", "/") and re.match(r"[A-Za-z]", t) and (prv == "<" or (k >= 2 and toks[k - 2].group(0) == "<")):
            c = JS["kw"] if t[0].islower() else JS["cls"]
        elif t in ("string", "number", "boolean") and prv == ":":
            c = JS["cls"]
        elif t[0].isdigit():
            c = JS["num"]
        elif t in CTL:
            c = JS["ctl"]
        elif t in KW:
            c = JS["kw"]
        elif t in ("console", "Object", "JSON", "Date") and nxt == ".":
            c = JS["cls"] if t in ("Object", "JSON", "Date") else JS["var"]
        elif t in ("Promise", "Error"):
            c = JS["cls"]
        elif re.match(r"[A-Za-z_$가-힣]", t):
            c = JS["fn"] if nxt == "(" else JS["var"]
        else:
            c = JS["punc"]
        out.append(f'<span style="color:{c}">{e(t)}</span>')
    return "".join(out)


ED_TABH, ED_PAD = 54, 18


JSONRE = re.compile(r'("(?:[^"\\]|\\.)*")(\s*:)?|(-?\d+(?:\.\d+)?)|(true|false|null)|([^\s"])|(\s+)')


def jsonsyn(line):
    """VS Code's JSON colors: keys light blue, string values orange, numbers green, true/false/null blue."""
    out = []
    for m in JSONRE.finditer(line):
        if m.group(1):
            c = JS["var"] if m.group(2) else JS["str"]
            out.append(f'<span style="color:{c}">{e(m.group(1))}</span>' + (f'<span style="color:{JS["punc"]}">{e(m.group(2))}</span>' if m.group(2) else ""))
        elif m.group(3):
            out.append(f'<span style="color:{JS["num"]}">{m.group(3)}</span>')
        elif m.group(4):
            out.append(f'<span style="color:{JS["kw"]}">{m.group(4)}</span>')
        elif m.group(6):
            out.append(m.group(6).replace(" ", "&#160;"))
        else:
            out.append(f'<span style="color:{JS["punc"]}">{e(m.group(5))}</span>')
    return "".join(out)


class Ed:
    """A VS Code editor box; remembers its geometry so overlays can be placed on line i."""
    def __init__(self, left, top, w, lines, fname="main.js", fs=30, start=1, tid=None, attrs="", lh=1.5, h=None, folder="js-basics", unsaved=False, raw_html=None, nums=None):
        self.left, self.top, self.w, self.lines, self.fs, self.start, self.lh = left, top, w, lines, fs, start, lh
        self.nums = nums or [start + k for k in range(len(lines))]
        self.off = 0
        self.gut = int(fs * 0.6 * len(str(max(self.nums))) + 44)
        self.h = h or int(ED_TABH + 2 * ED_PAD + len(lines) * fs * lh)
        self.tid, self.attrs, self.fname, self.folder, self.unsaved = tid, attrs, fname, folder, unsaved
        self.raw_html = raw_html or {}

    def r(self, i):
        """Display row of original line index i (after a folded function at the top)."""
        return i - self.off

    def ly(self, i):
        return self.top + ED_TABH + ED_PAD + i * self.fs * self.lh

    def cy(self, i):
        return self.ly(i) + self.fs * self.lh / 2

    def cx(self, i, prefix):
        return self.left + self.gut + tw(prefix, self.fs)

    def end(self, i):
        return self.cx(i, self.lines[i])

    def band(self, i, n=1):
        return (self.left + self.gut - 8, self.ly(i), self.w - self.gut, n * self.fs * self.lh)

    def lsp(self, order, i, n=1, bar=JSC):
        return lspot(order, self.left, self.top + ED_TABH, self.w, self.h - ED_TABH, self.ly(i), n * self.fs * self.lh, ED_BG, bar)

    def under(self, order, i, prefix, word, color=OR, width=5):
        x1 = self.cx(i, prefix)
        return underline(order, x1, x1 + tw(word, self.fs), self.ly(i) + self.fs * self.lh - 4, color, width)

    def ringw(self, order, i, prefix, word, color=RED, pad=3):
        """A pen-drawn box hugging one word (ring() is too loose for code, so a tight box is used)."""
        x1 = self.cx(i, prefix)
        return box(order, x1 - pad, self.ly(i) + 3, tw(word, self.fs) + 2 * pad, self.fs * self.lh - 6, color, 4, 8)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        lh = self.fs * self.lh
        rows = []
        for k, l in enumerate(self.lines):
            body = self.raw_html.get(k) or ((jsonsyn(l) if self.fname.endswith(".json") else jsyn(l)) if l else "&#160;")
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">'
                        + p(f"width:{self.gut}px;flex:none;padding-right:16px;box-sizing:border-box;text-align:right;font-family:{MONO};font-size:{self.fs * 0.8:.0f}px;color:{ED_LN}", str(self.nums[k]))
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{JS['punc']}", body) + '</div>')
        icon, icol = {".js": ("JS", "#CBCB41"), ".json": ("{ }", "#CBCB41"), ".tsx": ("TSX", "#3B8EEA"), ".ts": ("TS", "#3B8EEA")}.get(os.path.splitext(self.fname)[1], ("&lt;/&gt;", "#E8590C"))
        dot = '<div style="width:14px;height:14px;border-radius:50%;background:#FFFFFF;margin-left:6px"></div>' if self.unsaved else ""
        tab = (f'<div style="height:{ED_TABH}px;flex:none;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
               f'<div style="height:{ED_TABH - 8}px;padding:0 26px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
               + p(f"font-family:{SANS};font-size:20px;font-weight:900;color:{icol}", icon)
               + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(self.fname)) + dot + '</div>'
               + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(self.folder)) + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{ED_BG};border-radius:16px;overflow:hidden;display:flex;flex-direction:column">'
                + tab + f'<div style="padding:{ED_PAD}px 0;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def arrow(x1, y1, x2, y2, color, order=None, width=5, head=18, dash=False):
    """A straight arrow drawn as an SVG line with a head; WIPE-free (it fades in with its step)."""
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45)
    hx2, hy2 = x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45)
    at = fade(order) if order else ""
    da = ' stroke-dasharray="12 10"' if dash else ""
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/><path d="M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/></g></svg>')



def table(x, y, w, cols, rows, widths, fs=28, rowh=80, head_color=GRAY, attrs="", mono=None, colors=None):
    """A plain ruled table: header line, then rows; mono[i] puts column i in the code font."""
    mono = mono or []
    colors = colors or {}
    out = [f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{int(fs * 1.6)}px;display:flex;flex-direction:row;align-items:center">'
           + "".join(p(f"width:{widths[i]}px;flex:none;font-size:{fs - 4}px;font-weight:700;color:{colors.get(('h', i), head_color)}", e(c)) for i, c in enumerate(cols)) + '</div>']
    body = []
    for r in rows:
        body.append(f'<div style="height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                    + "".join(p(f"width:{widths[i]}px;flex:none;box-sizing:border-box;padding-right:20px;font-family:{MONO if i in mono else SANS};font-size:{fs}px;line-height:1.35;font-weight:{700 if i == 0 else 400};color:{colors.get(i, INK)};word-break:keep-all", c) for i, c in enumerate(r)) + '</div>')
    out.append(f'<div{attrs} style="position:absolute;left:{x}px;top:{y + int(fs * 1.6)}px;width:{w}px;display:flex;flex-direction:column">' + "".join(body) + '</div>')
    return "".join(out)




