"""Generates every slide of the TypeScript basics deck (83) and slides/deck.json.

Story: the same JS that 66-78 ran with `node main.js` prints 5000500 and NaN without a word. TypeScript adds a type
to each name and `tsc` reads the file before it runs, so the same three mistakes come back as red lines with a line
number. Part 2 sets up ~/ts-basics (npm init from 80, npm install -D typescript, npx tsc --noEmit, node main.ts,
tsc turning main.ts into main.js). Part 3: annotations, inference, arrays, objects. Part 4: type, optional `?`,
union, interface. Part 5: function parameter and return types, callbacks, then a JS vs TS table. Part 6: reading an
error, `any`, the runtime TypeError tsc can't see, Vite dev vs build, three real fixes, a trouble table, recap.

Every code box is the file after Prettier 3.8.1. Every tsc and node line is what `npx tsc --noEmit main.ts`
(TypeScript 7.0.2) and `node main.ts` (Node.js v26.14.0) printed in ~/ts-basics: tools/demo.js formats each snippet,
copies it in and runs it. VS Code red underlines, hover cards and the PROBLEMS panel are drawn at the positions and
with the messages tsc reported.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: main.ts with its terminal, or JS and TS side by side (framing.md)
2. terms are labelled on the code with leader tags and squiggles, not in cards (annotations.md)
3. say it once: notes carry the explanation, the slide keeps one caption or one "왜 이렇게 쓰나요?" line (craft.md)
4. the same thing keeps its look: TS blue, a type annotation teal, an error red, JS output that is wrong orange
5. things connect: the squiggle, the hover card and the tsc line for one mistake light up together (motion.md)
6. a comparison changes one thing: the same code as .js and .ts (teaching.md)
7. real chrome only where it helps: VS Code editor, hover, PROBLEMS panel and terminal (craft.md)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
TS = json.load(open(os.path.join(HERE, "out", "ts.json")))
SN = TS["snippets"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
JSC = "#087EA4"    # React track (80-85): eyebrow and "왜 이렇게 쓰나요?" color
WEB = "#E8590C"    # web chapters' eyebrow color
PYC = "#3F5873"    # Python satellite
IDX, KEY, VAL = BL, PUR, TEAL   # index numbers, object keys, values
OBJ, TXT = BL, OR   # an object in memory (blue), JSON text (orange): the same two colors on every slide
REAL = " 터미널 줄은 ~/js-basics에서 node main.js(Node.js v26.14.0)로 이 main.js를 실제로 실행한 출력 그대로이고, 터미널 창은 그 출력으로 그린 그림이에요."
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
FOLDED = " 앞 장에서 본 함수는 VS Code에서 접어 둔 모양으로 보여 줘요. 줄 번호 옆의 꺾쇠를 누르면 접히고 펴져요."
FOLD = " 오류 아래의 회색 at 줄(Node 안쪽 기록)은 한 줄로 줄였어요."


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


def code_lines(name):
    return SN[name]["code"].rstrip("\n").split("\n")

# ---------- JS syntax colors (VS Code Dark Modern) ----------
ED_BG, ED_TAB, ED_LN = "#1F1F1F", "#181818", "#6E7681"
JS = {"kw": "#569CD6", "ctl": "#C586C0", "str": "#CE9178", "num": "#B5CEA8", "var": "#9CDCFE", "fn": "#DCDCAA", "punc": "#D4D4D4",
      "com": "#6A9955", "cls": "#4EC9B0", "const": "#4FC1FF"}
KW = {"const", "let", "var", "true", "false", "null", "undefined", "new", "typeof", "delete", "in", "of", "function", "this", "NaN", "async", "type", "interface"}
TYPES = {"number", "string", "boolean", "any", "void", "Menu", "Order", "Size", "CartItem"}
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
        elif t[0].isdigit():
            c = JS["num"]
        elif t in TYPES and not (t == "type"):
            c = JS["cls"]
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
    def __init__(self, left, top, w, lines, fname="main.ts", fs=30, start=1, tid=None, attrs="", lh=1.5, h=None, folder="ts-basics", unsaved=False, raw_html=None, nums=None):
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
        icon = "JS" if self.fname.endswith(".js") else ("TS" if self.fname.endswith((".ts", ".tsx")) else ("{ }" if self.fname.endswith(".json") else "&lt;/&gt;"))
        icol = "#CBCB41" if self.fname.endswith((".js", ".json")) else ("#3178C6" if self.fname.endswith((".ts", ".tsx")) else "#E8590C")
        dot = '<div style="width:14px;height:14px;border-radius:50%;background:#FFFFFF;margin-left:6px"></div>' if self.unsaved else ""
        tab = (f'<div style="height:{ED_TABH}px;flex:none;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
               f'<div style="height:{ED_TABH - 8}px;padding:0 26px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
               + p(f"font-family:{SANS};font-size:20px;font-weight:900;color:{icol}", icon)
               + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(self.fname)) + dot + '</div>'
               + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(self.folder)) + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{ED_BG};border-radius:16px;overflow:hidden;display:flex;flex-direction:column">'
                + tab + f'<div style="padding:{ED_PAD}px 0;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')

# ---------- VS Code terminal (where the class runs `node main.js`) ----------
NS = SN
NODE_V = TS["nodeV"].strip()
T_BG, T_BAR, T_INK, T_DIM = "#181818", "#1F1F1F", "#CCCCCC", "#8B8B8B"
ANSI = {"32": "#0DBC79", "33": "#E5E510", "90": T_DIM, "31": "#F14C4C", "36": "#11A8CD", "91": "#F14C4C", "93": "#F5F543", "96": "#29B8DB"}
PROMPT = "ts-basics %"
T_TAB = 46


def ttw(s, fs):
    """Terminal width: a Hangul letter takes two cells (1.2 em), the rest one cell (0.6 em)."""
    hw = 1.2 if any(c in s for c in "│┌└├─") else 1.0
    return sum(fs * (hw if '가' <= ch <= '힣' else 0.6) for ch in s)


def hang(txt, hw=1.0):
    """Escape and give every Hangul letter a fixed width. In console.table lines it takes two cells (1.2 em),
    the way a terminal draws it, so the box lines up; elsewhere 1 em so words don't look spaced out."""
    out = re.sub(r"([가-힣])", rf'<span style="display:inline-block;width:{hw}em;text-align:center">\1</span>', e(txt))
    if hw > 1:  # box lines come from a fallback font that is wider than one cell: pin each to one cell
        out = re.sub(r"([─┌┐└┘├┤┬┴┼│])", r'<span style="display:inline-block;width:0.6em;overflow:visible;white-space:nowrap">\1</span>', out)
    return out


def ansi_html(line):
    """Terminal colors, bold, dim (2) and inverse (7, tsc's line-number gutter)."""
    out, col, bold, dim, inv = [], None, False, False, False
    hw = 1.2 if any(c in line for c in "│┌└├─") else 1.0
    for m in re.finditer(r"\x1b\[([0-9;]*)m|([^\x1b]+)", line):
        if m.group(2) is not None:
            st = (f"color:{col};" if col else "") + ("font-weight:700;" if bold else "") + ("opacity:0.65;" if dim else "")
            if inv:
                st = f"background:{T_INK};color:{T_BG};"
            out.append(f'<span style="{st}">{hang(m.group(2), hw)}</span>' if st else hang(m.group(2), hw))
            continue
        for c in (m.group(1) or "0").split(";"):
            if c == "0":
                col, bold, dim, inv = None, False, False, False
            elif c == "39":
                col = None
            elif c == "1":
                bold = True
            elif c == "2":
                dim = True
            elif c == "22":
                bold = dim = False
            elif c == "7":
                inv = True
            elif c == "27":
                inv = False
            elif c in ANSI:
                col = ANSI[c]
    return "".join(out)


def plain(line):
    return re.sub(r"\x1b\[[0-9;]*m", "", line)


def fold(lines):
    """Node's gray `at` lines (its own internals) are folded into one quiet line."""
    out, n, tail = [], 0, ""
    for l in lines:
        if plain(l).startswith("    at ") and ("node:" in plain(l) or "<anonymous>" in plain(l)):
            n += 1
            tail = " {" if plain(l).endswith(" {") else ""
            continue
        if n:
            out.append(f"\x1b[90m    … Node 안쪽 기록 {n}줄\x1b[39m{tail}")
            n = 0
        out.append(l)
    if n:
        out.append(f"\x1b[90m    … Node 안쪽 기록 {n}줄\x1b[39m{tail}")
    return out


def clean(txt):
    """Terminal text with blank lines at both ends dropped."""
    ls = txt.replace("\r", "").split("\n")
    while ls and not plain(ls[0]).strip():
        ls.pop(0)
    while ls and not plain(ls[-1]).strip():
        ls.pop()
    return ls


def node_rows(name, only=None):
    """`node main.*`: one row per printed line, then one row for an uncaught error (Node's own `at` lines folded)."""
    r = SN[name]
    rows = [("out", [l]) for k, l in enumerate(clean(r["node"])) if only is None or k in only]
    if r["nodeErr"]:
        rows.append(("err", fold(clean(r["nodeErr"]))))
    if r["file"].endswith(".js"):
        rows = [(k, [l.replace("/ts-basics/", "/js-basics/") for l in ls]) for k, ls in rows]
    return rows


def tsc_rows(name):
    """`npx tsc --noEmit main.ts`: the whole pretty output as one row (nothing when the file passes)."""
    ls = clean(SN[name]["tsc"])
    return [("out", ls)] if ls else []


def wrap_ansi(line, avail, fs, first=None):
    """Wrap one terminal line at the panel width, keeping its colors. Breaks at the last space when there is one,
    so a Hangul word is not cut in half."""
    toks = re.findall(r"\x1b\[[0-9;]*m|.", line)
    out, cur, color = [], [], ""

    def width(ts):
        return sum(fs * (1.05 if '가' <= t <= '힣' else 0.6) for t in ts if not t.startswith("\x1b"))

    for t in toks:
        if t.startswith("\x1b"):
            cur.append(t)
            color = "" if t in ("\x1b[39m", "\x1b[0m", "\x1b[22m") else t
            continue
        lim = first if (first and not out) else avail
        if width(cur + [t]) > lim and "".join(x for x in cur if not x.startswith("\x1b")).strip():
            sp = max((i for i, x in enumerate(cur) if x == " "), default=-1)
            if sp > 0 and width(cur[:sp]) > lim * 0.5:
                head, rest = cur[:sp], cur[sp + 1:]
            else:
                head, rest = cur, []
            out.append("".join(head) + ("\x1b[39m" if color else ""))
            cur = ([color] if color else []) + rest
            if t == " " and not rest:
                continue
        cur.append(t)
    out.append("".join(cur))
    return out


class Term:
    """A drawn VS Code terminal panel: the prompt and `node main.js`, then each output row, then the prompt again.
    Same handles as the old Console drawing: ys, cy(i), ry(i), h, html(); lx(i, j, prefix) for a spot inside line j of row i."""
    def __init__(self, left, top, w, rows, fs=26, h=None, tid=None, attrs="", row_attrs=None, prompt=True, row_h=None, first=None, cmd="node main.js", lh=1.5, cmd_h=None, times=None, time_attrs=None):
        self.left, self.top, self.w, self.rows, self.fs = left, top, w, rows, fs
        self.lh = fs * lh
        self.tid, self.attrs, self.row_attrs, self.prompt, self.force, self.cmd = tid, attrs, row_attrs or {}, prompt, row_h, cmd
        self.pad = 6
        self.times, self.time_attrs = times, time_attrs or {}
        avail = w - 48
        self.rows = rows = [(k_, [wl for j, l in enumerate(ls) for wl in wrap_ansi(l, avail, fs, avail - 110 if (times and j == 0) else None)]) for k_, ls in rows]
        y = top + T_TAB + (first if first is not None else 12)
        self.cmd_y = y
        self.cmd_h = cmd_h or (self.lh + 4)
        if cmd:
            y += self.cmd_h
        self.ys = []
        for r in rows:
            n = len(r[1])
            hh = self.force if (self.force and n == 1) else int(self.lh * n + 2 * self.pad)
            self.ys.append((y, hh))
            y += hh
        self.end_y = y
        self.h = h or int(y - top + (self.lh + 16 if prompt else 12))

    def cy(self, i):
        y, hh = self.ys[i]
        return y + hh / 2

    def ry(self, i):
        return self.ys[i][0]

    def x0(self):
        return self.left + 24

    def ly(self, i, j=0):
        y, hh = self.ys[i]
        top_ = (hh - self.lh) / 2 if (self.force and len(self.rows[i][1]) == 1) else self.pad
        return y + top_ + j * self.lh

    def lx(self, i, j, prefix):
        return self.x0() + ttw(prefix, self.fs)

    def line_html(self, txt, extra=""):
        return p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{self.lh:.1f}px;white-space:pre;color:{T_INK}{extra}", txt)

    def prompt_html(self, cmd):
        c = f'&#160;<span style="color:#FFFFFF;font-weight:700">{e(cmd)}</span>' if cmd else '&#160;<span style="display:inline-block;width:0.6em;height:1.1em;vertical-align:-0.2em;background:#CCCCCC"></span>'
        return self.line_html(f'<span style="color:{T_INK}">{e(PROMPT)}</span>' + c)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        tabs = "".join(p(f"font-family:{SANS};font-size:16px;letter-spacing:0.5px;line-height:{T_TAB - 2}px;color:{'#E7E7E7' if t == 'TERMINAL' else '#9D9D9D'};border-bottom:{'2px solid #E7E7E7' if t == 'TERMINAL' else '2px solid transparent'};white-space:nowrap", t)
                       for t in (("PROBLEMS", "OUTPUT", "DEBUG CONSOLE", "TERMINAL", "PORTS") if self.w >= 700 else ("PROBLEMS", "OUTPUT", "TERMINAL")))
        bar = (f'<div style="height:{T_TAB}px;background:{T_BAR};border-bottom:1px solid #2B2B2B;display:flex;flex-direction:row;align-items:flex-end;gap:24px;padding:0 22px">{tabs}'
               + p(f"margin-left:auto;align-self:center;font-family:{SANS};font-size:16px;color:#9D9D9D", "zsh") + '</div>')
        body = []
        if self.cmd:
            body.append(f'<div style="position:absolute;left:24px;top:{self.cmd_y - self.top + (self.cmd_h - self.lh) / 2:.0f}px">' + self.prompt_html(self.cmd) + '</div>')
        for i, (kind, lines) in enumerate(self.rows):
            y, hh = self.ys[i]
            ra = self.row_attrs.get(i, "")
            top_ = self.ly(i) - y
            txt = "".join(self.line_html(ansi_html(l) if l else "&#160;") for l in lines)
            body.append(f'<div{ra} style="position:absolute;left:0;top:{y - self.top:.0f}px;width:{self.w}px;height:{hh}px">'
                        f'<div style="position:absolute;left:24px;top:{top_:.0f}px">{txt}</div></div>')
        if self.times:
            for i, t in enumerate(self.times):
                ta = self.time_attrs.get(i, self.row_attrs.get(i, ""))
                body.append(p(f"position:absolute;right:18px;top:{self.ly(i) - self.top + (self.lh - 34) / 2:.0f}px;height:34px;padding:0 12px;border-radius:17px;background:#2E3A2E;font-family:{MONO};font-size:20px;font-weight:700;line-height:34px;color:#8FD18F;white-space:nowrap", f"{t:.1f}초", ta))
        if self.prompt:
            body.append(f'<div style="position:absolute;left:24px;top:{self.end_y - self.top + 4:.0f}px">' + self.prompt_html(None) + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{T_BG};border-radius:14px;overflow:hidden;box-shadow:0 18px 40px rgba(29,35,48,0.12)">'
                + bar + "".join(body) + '</div>')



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




def whybox(text, order=None):
    """The "왜 이렇게 쓰나요?" line: bottom left on every deck, one sentence on what goes wrong without it."""
    at = rise(order) if order else ' data-build-in="rise"'
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:978px;max-width:1440px;height:60px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:2px solid {JSC};display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 24px">'
            + p(f"font-size:24px;font-weight:900;color:{JSC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def pill(x, y, text, color, fs=24, attrs="", mono=True, tid=None):
    idt = f' id="{tid}"' if tid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;height:{fs * 1.7:.0f}px;padding:0 16px;border-radius:{fs:.0f}px;border:3px solid {color};background:#FFFFFF;font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;line-height:{fs * 1.7 - 6:.0f}px;color:{color};white-space:nowrap", text, idt + attrs)




# =====================================================================================================================
# this deck's own drawings
# =====================================================================================================================
TSB = "#3178C6"        # TypeScript
JSY = "#A67C00"        # JavaScript (the eyebrow color of 66-78)
TYC = "#0F7C86"        # a type written in code (light slides); in the dark editor types are VS Code's #4EC9B0
SQ = "#F14C4C"         # VS Code's red squiggle
CHECK, RUN_ = TSB, GR  # checking (tsc, VS Code) blue, running (node) green on every slide
TSC_V = TS["tscV"].replace("Version ", "")
REALTS = (f" 빨간 물결선, 말풍선, PROBLEMS 칸의 글은 ~/ts-basics에서 npx tsc --noEmit main.ts(TypeScript {TSC_V})를 실제로 실행해서 나온 메시지 그대로이고,"
          " VS Code 창은 그 메시지로 그린 그림이에요.")
REALN = f" 터미널 줄은 ~/ts-basics에서 node main.ts(Node.js {NODE_V})로 실제로 실행한 출력이에요."
REALT = f" 터미널 줄은 ~/ts-basics에서 TypeScript {TSC_V}의 npx tsc를 실제로 실행한 출력이고, 터미널 창은 그 출력으로 그린 그림이에요."
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."


def diags(name):
    return SN[name].get("diags", [])


def squig(order, x1, x2, y, color=SQ, attrs=""):
    """VS Code's wavy underline from x1 to x2, its top at y."""
    n = max(2, int((x2 - x1) / 8))
    d = f"M0,4 " + " ".join(f"q2,{-4 if k % 2 == 0 else 4} 4,0" for k in range(n * 2))
    at = (fade(order) if order else "") + attrs
    return (f'<svg{at} viewBox="0 0 {x2 - x1:.0f} 8" style="position:absolute;left:{x1:.0f}px;top:{y:.0f}px;width:{x2 - x1:.0f}px;height:8px;overflow:hidden;pointer-events:none">'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.2"/></svg>')


def ed_sq(ed, d, order=None, row=None):
    """Squiggle for one tsc diagnostic d on the editor ed (row = display row, default the diagnostic's line)."""
    i = (d["line"] - 1 - ed.off) if row is None else row
    line = ed.lines[i]
    x1 = ed.cx(i, line[:d["col"] - 1])
    x2 = x1 + tw(line[d["col"] - 1:d["col"] - 1 + d.get("len", 1)], ed.fs)
    return squig(order, x1, max(x2, x1 + 14), ed.ly(i) + ed.fs * ed.lh - 9)


def hover(x, y, w, msg, code=None, order=None, fs=21, tid=None, attrs="", kind="err", pad="14px 18px"):
    """A VS Code hover card. kind="err" puts the message and ts(code); kind="info" a code line (what VS Code knows)."""
    at = (fade(order) if order else "") + attrs
    idt = f' id="{tid}"' if tid else ""
    if kind == "info":
        body = p(f"font-family:{MONO};font-size:{fs + 1}px;line-height:1.45;color:#D4D4D4;white-space:pre", jsyn(msg))

    else:
        body = (p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;color:#CCCCCC;word-break:break-word", e(msg) + (f' <span style="color:#8B8B8B">ts({code})</span>' if code else "")))
    return (f'<div{idt}{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding:{pad};border-radius:8px;background:#252526;border:1px solid #454545;box-shadow:0 10px 28px rgba(0,0,0,0.35)">'
            + body + '</div>')


class Problems:
    """VS Code's PROBLEMS panel: one row per tsc diagnostic, message then gray ts(code) [Ln, Col]."""
    def __init__(self, left, top, w, ds, fs=21, attrs="", row_attrs=None, fname="main.ts"):
        self.left, self.top, self.w, self.ds, self.fs, self.attrs = left, top, w, ds, fs, attrs
        self.row_attrs = row_attrs or {}
        self.fname = fname
        self.rows = []
        y = T_TAB + 52
        for k, d in enumerate(ds):
            txt = d["msg"] + f'  ts({d["code"][2:]}) [Ln {d["line"]}, Col {d["col"]}]'
            nl = max(1, len(wrap_ansi(txt, w - 96, fs)))
            hh = int(nl * fs * 1.45 + 16)
            self.rows.append((y, hh))
            y += hh
        self.h = y + 14

    def ry(self, k):
        return self.top + self.rows[k][0]

    def html(self):
        tabs = (p(f"font-family:{SANS};font-size:16px;line-height:{T_TAB - 2}px;color:#E7E7E7;border-bottom:2px solid #E7E7E7;white-space:nowrap",
                  f'PROBLEMS <span style="display:inline-block;min-width:22px;padding:0 6px;margin-left:4px;border-radius:11px;background:#616161;color:#FFFFFF;text-align:center;line-height:22px">{len(self.ds)}</span>')
                + "".join(p(f"font-family:{SANS};font-size:16px;line-height:{T_TAB - 2}px;color:#9D9D9D;border-bottom:2px solid transparent;white-space:nowrap", t) for t in ("OUTPUT", "TERMINAL")))
        bar = f'<div style="height:{T_TAB}px;background:{T_BAR};border-bottom:1px solid #2B2B2B;display:flex;flex-direction:row;align-items:flex-end;gap:24px;padding:0 22px">{tabs}</div>'
        out = [bar, p(f"position:absolute;left:22px;top:{T_TAB + 12}px;font-family:{SANS};font-size:{self.fs}px;color:#CCCCCC;white-space:nowrap",
                      f'<span style="color:#3178C6;font-weight:900">TS</span>&#160; {e(self.fname)} <span style="color:#8B8B8B">&#160;{len(self.ds)}</span>')]
        for k, d in enumerate(self.ds):
            y, hh = self.rows[k]
            ra = self.row_attrs.get(k, "")
            out.append(f'<div{ra} style="position:absolute;left:44px;top:{y}px;width:{self.w - 66}px;display:flex;flex-direction:row;gap:12px;align-items:flex-start">'
                       + f'<x-icon name="Warning" style="width:{self.fs + 2}px;height:{self.fs + 2}px;flex:none;margin-top:4px;color:{SQ}"></x-icon>'
                       + p(f"font-family:{SANS};font-size:{self.fs}px;line-height:1.45;color:#CCCCCC;word-break:break-word",
                           e(d["msg"]) + f' <span style="color:#8B8B8B;white-space:nowrap">ts({d["code"][2:]}) [Ln {d["line"]}, Col {d["col"]}]</span>') + '</div>')
        return (f'<div{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{T_BG};border-radius:14px;overflow:hidden;box-shadow:0 18px 40px rgba(29,35,48,0.12)">'
                + "".join(out) + '</div>')


def tsterm(name, left, top, w, fs=21, cmd="npx tsc --noEmit main.ts", **kw):
    return Term(left, top, w, tsc_rows(name), fs, cmd=cmd, lh=1.4, **kw)


def nterm(name, left, top, w, fs=24, cmd="node main.ts", only=None, **kw):
    return Term(left, top, w, node_rows(name, only), fs, cmd=cmd, **kw)


def eds(name, left, top, w, fs=30, **kw):
    kw.setdefault("fname", "main." + SN[name]["file"].split(".")[-1])
    return Ed(left, top, w, code_lines(name), fs=fs, **kw)


def chip(x, y, text, color, fs=24, attrs="", tid=None):
    return pill(x, y, text, color, fs, attrs=attrs, mono=False, tid=tid)


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2C94C;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 4강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">TypeScript 기초</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">JS 코드에 타입을 적으면<br>편집기가 틀린 곳에 빨간 줄을 그어 줘요</p>']
cl = ['function addShot(price: number, shot: number) {', '  return price + shot;', '}', '', 'addShot(4500, "500");']
ced = Ed(944, 300, 880, cl, fs=26, attrs=rise(2))
cov.append(ced.html())
d0 = diags("min")[0]
cov.append(squig(3, ced.cx(4, 'addShot(4500, '), ced.cx(4, 'addShot(4500, "500"'), ced.ly(4) + ced.fs * ced.lh - 9))
cov.append(hover(1000, ced.top + ced.h + 18, 700, d0["msg"], d0["code"][2:], 3, fs=22))
cov.append(shine(4, "cov-h1"))
W("cover", cov, "JavaScript에 타입을 붙인 TypeScript를 배워요. 지금까지 JS는 실행해 봐야 틀린 곳을 알았어요. 오류가 나면 다행이고, 오류 없이 틀린 값이 나오면 한참 뒤에야 알아요. TypeScript는 변수와 매개변수에 어떤 값이 들어가는지 적어 두는 JS예요. 적어 두면 실행하기 전에 VS Code가 틀린 곳에 빨간 물결선을 그어 줘요. 2강에서 만든 React 프로젝트의 파일 끝이 .tsx인 것도 TypeScript라서 그래요. 오늘은 React 없이 main.ts 파일 하나로 기본 문법을 익혀요." + " 표지의 말풍선 글은 이 코드를 npx tsc로 검사해서 나온 실제 메시지예요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. 왜 TypeScript인가"
o = [sec("why-js")] + head(P1, "오류가 하나도 안 났는데 세 줄 모두 틀린 값이에요")
ed = eds("why-js", 96, 210, 1000, 30, folder="js-basics")
con = nterm("why-js", 1136, 210, 688, 30, cmd="node main.js")
con.prompt_html = (lambda c, _f=con.prompt_html: _f(c).replace("ts-basics %", "js-basics %"))
o.append(ed.html())
o.append(con.html())
for k, (li, col) in enumerate([(6, OR), (7, OR), (8, OR)]):
    o.append(ed.lsp(k + 1, li, bar=OR))
    o.append(box(k + 1, con.left + 10, con.ry(k) + 2, con.w - 20, con.ys[k][1] - 4, RED, 4, 8))
o.append(lspot_off(4))
o.append(tag(ed.end(6) + 20, ed.cy(6), '글자', OR, 4, 24))
o.append(tag(ed.end(7) + 20, ed.cy(7), "오타", OR, 4, 24))
o.append(tag(ed.end(8) + 20, ed.cy(8), "빠짐", OR, 4, 24))
o.append(caption("세 곳 모두 오류가 나지 않아서, 화면에 이상한 값이 보일 때까지 아무도 몰라요.", 820, 5))
W("why-js", o, "자바스크립트는 틀린 값을 넣어도 웬만하면 오류 없이 끝까지 실행해요. 첫 줄은 샷 값을 글자 \"500\"으로 넘겼어요. 자바스크립트 9강에서 본 것처럼 입력 칸에서 읽은 값은 늘 글자라서 실제로 자주 생기는 일이에요. 자바스크립트 2강에서 배운 것처럼 숫자와 글자를 더하면 글자로 이어 붙여서 5000500이 나와요. 둘째 줄은 price를 prcie로 잘못 적었어요. 자바스크립트 5강에서 본 것처럼 없는 키는 undefined이고, undefined에 2를 곱하면 NaN이에요. 셋째 줄은 shot을 빼먹었어요. 자바스크립트 4강에서 본 것처럼 빠진 인자는 undefined가 되고 더하면 NaN이에요. 세 줄 모두 오류가 없어서 영수증에 이상한 금액이 찍힌 뒤에야 알게 돼요." + " 터미널 줄은 ~/js-basics에서 node main.js(Node.js " + NODE_V + ")로 이 main.js를 실제로 실행한 출력 그대로이고, 터미널 창은 그 출력으로 그린 그림이에요." + PRET, ("p1", "왜 TypeScript인가"))

o = [sec("why-late")] + head(P1, "if 안의 오타는 그 줄이 실행되는 밤 10시에야 터져요")
ed = eds("why-late", 96, 200, 1000, 28, folder="js-basics")
con = nterm("why-late", 1136, 200, 688, 21, cmd="node main.js")
con.prompt_html = (lambda c, _f=con.prompt_html: _f(c).replace("ts-basics %", "js-basics %"))
o.append(ed.html())
o.append(con.html())
o.append(ed.under(1, 5, '    console.log("마감 메뉴:", latte.', "nmae", RED))
for k in range(3):
    o.append(f'<div{rise(2)}{DELAY(k * 150)} style="position:absolute;left:{con.left + 8}px;top:{con.ry(k) + 2}px;width:{con.w - 16}px;height:{con.ys[k][1] - 4}px;border-radius:8px;background:rgba(31,138,76,0.22)"></div>')
o.append(box(3, con.left + 10, con.ry(3) + 2, con.w - 20, con.ys[3][1] - 4, RED, 4, 8))
TLY = 860
for k, (h_, ok) in enumerate([("14시", True), ("18시", True), ("22시", False)]):
    x = 140 + k * 330
    o.append(f'<div{rise(4)}{DELAY(k * 120)} style="position:absolute;left:{x}px;top:{TLY}px;width:280px;height:76px;box-sizing:border-box;border-radius:14px;border:3px solid {GR if ok else RED};background:#FFFFFF;display:flex;align-items:center;justify-content:center;gap:12px">'
             + p(f"font-size:30px;font-weight:900;color:{GR if ok else RED}", h_) + p(f"font-size:26px;font-weight:700;color:{INK}", "정산 잘 됨" if ok else "프로그램이 멈춤") + '</div>')
o.append(note(1136, TLY + 4, 688, "낮에 몇 번을 돌려 봐도 멀쩡해서 오타를 모르고 지나가요.", INK, 28, rise(5)))
W("why-late", o, "오류가 나도 그 줄이 실행돼야 나요. closing 함수는 22시가 넘으면 마감 메뉴 이름의 길이를 찍어요. 그런데 name을 nmae로 잘못 적었어요. 14시와 18시에는 if 안으로 들어가지 않아서 오타가 있는 줄이 실행되지 않아요. 그래서 잘 돌아가는 것처럼 보여요. 22시가 돼서야 그 줄이 실행되고 TypeError로 프로그램이 멈춰요. 낮에 테스트한 사람은 문제를 못 찾고, 손님이 가장 많은 마감 시간에 터지는 거예요. 실행해 봐야 아는 방식으로는 모든 길을 다 실행해 볼 수 없어요." + " 터미널 줄은 ~/js-basics에서 node main.js(Node.js " + NODE_V + ")로 실제로 실행한 출력이에요. 실행한 폴더 이름만 js-basics로 바꿔 적었고, 오류 아래 Node 안쪽 at 줄은 한 줄로 줄였어요." + PRET)

o = [sec("why-ts")] + head(P1, "같은 코드를 main.ts에 적으면 실행하기 전에 빨간 줄이 그어져요")
ed = eds("why-ts", 96, 196, 1100, 30)
o.append(ed.html())
src = code_lines("why-ts")
# the two ": number" are what was added to the JS file
x1 = ed.cx(2, "function addShot(price")
o.append(f'<div{rise(1)} style="position:absolute;left:{x1:.0f}px;top:{ed.ly(2) + 4:.0f}px;width:{tw(": number", 30):.0f}px;height:{ed.fs * ed.lh - 8:.0f}px;border-radius:6px;border:2px solid {TSB}"></div>')
x2 = ed.cx(2, "function addShot(price: number, shot")
o.append(f'<div{rise(1)} style="position:absolute;left:{x2:.0f}px;top:{ed.ly(2) + 4:.0f}px;width:{tw(": number", 30):.0f}px;height:{ed.fs * ed.lh - 8:.0f}px;border-radius:6px;border:2px solid {TSB}"></div>')
o.append(tag(ed.left + ed.w + 24, ed.cy(2), "더한 것은 이것뿐", TSB, 1, 26))
ds = diags("why-ts")
for k, d in enumerate(ds):
    o.append(ed_sq(ed, d, 2 + k))
pb = Problems(96, ed.top + ed.h + 28, 1728, ds, 22, attrs=rise(5))
o.append(pb.html())
o.append(whybox("실행해 보기 전에, 모든 줄을 한꺼번에 검사해서 틀린 곳을 알려 줘요.", 6))
W("why-ts", o, "같은 코드를 main.ts 파일에 적고 매개변수 두 개에 : number만 붙였어요. price와 shot에는 숫자가 들어간다고 적어 둔 거예요. 저장하자마자 VS Code가 세 곳에 빨간 물결선을 그어요. 글자 500을 넘긴 곳, prcie 오타, 인자를 하나만 넘긴 곳이에요. 아래 PROBLEMS 칸에는 틀린 곳이 줄 번호와 같이 모여요. 아직 한 번도 실행하지 않았어요. 앞 장의 if 안 오타처럼 실행되지 않는 줄도 똑같이 검사해요. 이렇게 값의 종류를 적어 두고 실행 전에 검사하는 JS가 TypeScript예요." + REALTS + PRET)

o = [sec("big")] + head(P1, "TypeScript는 타입을 적은 JS예요. 검사한 뒤 타입을 지워서 실행해요")
BX = [("main.ts", "JS 문법 + 타입", TSB, 120, 360), ("검사", "VS Code 빨간 줄 · npx tsc", CHECK, 640, 230), ("타입 지우기", "남은 JS를 실행", RUN_, 640, 500), ("node · 브라우저", "JS만 알아요", INK, 1220, 500)]
for k, (t_, s_, c_, x, y) in enumerate(BX):
    o.append(f'<div id="bx{k}"{rise(k + 1)} style="position:absolute;left:{x}px;top:{y}px;width:440px;height:170px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:4px solid {c_};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">'
             + p(f"font-family:{MONO if '.' in t_ else SANS};font-size:40px;font-weight:900;color:{c_}", e(t_)) + p(f"font-size:26px;color:{SUB}", e(s_)) + '</div>')
o.append(arrow(560, 420, 636, 330, CHECK, 2))
o.append(arrow(560, 470, 636, 570, RUN_, 3))
o.append(arrow(1080, 585, 1216, 585, RUN_, 4))
o.append(p(f"position:absolute;left:1120px;top:250px;width:700px;font-size:30px;font-weight:700;line-height:1.45;color:{RED}", "틀린 곳이 있으면 여기서 빨간 줄", fade(2)))
o.append(p(f"position:absolute;left:120px;top:760px;width:1700px;font-size:30px;line-height:1.5;color:{INK}", "2강의 React 프로젝트: <b style=\"color:#3178C6\">App.tsx</b>를 Vite가 똑같이 타입을 지운 JS로 바꿔 브라우저에 보내요", rise(5)))
o.append(whybox("타입은 검사에만 쓰고 실행할 때는 지워져서, 실행 결과는 JS와 같아요.", 6))
W("big", o, "TypeScript가 어디에 끼는지 그림으로 봐요. main.ts에는 JS 문법 그대로에 타입만 더 적어요. 이 파일은 두 길로 가요. 하나는 검사예요. VS Code가 적는 동안 계속 검사해서 빨간 줄을 긋고, 터미널에서 npx tsc로 파일 전체를 검사할 수도 있어요. 다른 하나는 실행이에요. node와 브라우저는 JS만 알아서, 타입을 지운 JS를 실행해요. 타입은 검사할 때만 쓰이고 실행할 때는 없어요. 2강의 React 프로젝트에서는 Vite가 App.tsx의 타입을 지우고 브라우저에 보내 줘요. tsx는 TypeScript에 HTML처럼 생긴 화면 코드를 섞은 파일이에요.")

# =====================================================================================================================
# Part 2: check and run
# =====================================================================================================================
P2 = "2. 검사하고 실행하기"
o = [sec("setup")] + head(P2, "~/ts-basics 폴더에 TypeScript를 설치해요")
ST = [("mkdir ~/ts-basics", "연습 폴더를 만들고"), ("cd ~/ts-basics", "그 폴더로 들어가요"), ("npm init -y", "package.json 만들기 (1강)"), ("npm install -D typescript", "이 폴더에 TypeScript 설치"), ("npx tsc -v", "설치된 버전 확인")]
for k, (c_, s_) in enumerate(ST):
    y = 210 + k * 112
    o.append(f'<div{rise(1)}{DELAY(k * 80)} style="position:absolute;left:96px;top:{y}px;width:820px;display:flex;flex-direction:row;align-items:center;gap:24px">'
             + num(k + 1, TSB, 36) + '<div style="display:flex;flex-direction:column;gap:2px">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(c_)) + p(f"font-size:22px;color:{GRAY}", e(s_)) + '</div></div>')
inst = clean(TS["setup"]["install"])
t1 = Term(980, 200, 844, [("out", inst)], 22, cmd="npm install -D typescript", attrs=rise(2))
o.append(t1.html())
t2 = Term(980, t1.top + t1.h + 20, 844, [("out", clean(TS["setup"]["version"]))], 22, cmd="npx tsc -v", attrs=rise(3))
o.append(t2.html())
pk = TS["setup"]["pkg"].rstrip("\n").split("\n")
pk = pk[:1] + pk[-5:]
ped = Ed(980, t2.top + t2.h + 20, 844, ["{", "  ...", '  "devDependencies": {', '    "typescript": "^7.0.2"', "  }", "}"], fname="package.json", fs=22)
o.append(f'<div{rise(4)}>' + ped.html() + '</div>')
o.append(tag(ped.left + ped.w - 330, ped.cy(3), "-D로 넣은 도구", TSB, 4, 22))
o.append(note(96, 790, 820, "<b>-D</b>는 개발할 때만 쓰는 도구라는 표시예요. <b>npx</b>는 이 폴더에 설치한 tsc를 찾아 실행해요.", INK, 26, rise(5)))
o.append(whybox("폴더마다 TypeScript를 설치해 두면, 다른 컴퓨터에서도 같은 버전으로 검사해요.", 6))
W("setup", o, "오늘 연습할 폴더를 만들어요. 홈에 ts-basics 폴더를 만들고 들어가서 1강에서 배운 npm init -y로 package.json을 만들어요. 그다음 npm install -D typescript로 TypeScript를 이 폴더에 설치해요. -D는 개발할 때만 쓰는 도구라는 뜻이고, package.json의 devDependencies 칸에 적혀요. 만든 앱을 실행할 때는 필요 없고 코드를 검사할 때만 써요. 설치한 검사 프로그램 이름이 tsc예요. npx tsc -v는 이 폴더의 node_modules에서 tsc를 찾아 실행하고 버전을 보여 줘요. 마지막으로 VS Code에서 File > Open Folder로 이 폴더를 열고 main.ts 파일을 만들어요." + REALT + f" package.json은 실제 파일의 앞부분을 ...으로 줄였어요. 실행한 TypeScript는 {TSC_V}예요.")

o = [sec("min")] + head(P2, "npx tsc --noEmit main.ts로 파일을 검사해요")
ed = eds("min", 96, 196, 900, 27)
o.append(ed.html())
d = diags("min")[0]
o.append(ed_sq(ed, d, 1))
tt = tsterm("min", 1036, 196, 788, 22)
o.append(f'<div{rise(1)}>' + tt.html() + '</div>')
# reading the error line
L0 = tt.ly(0, 0)
o.append(box(2, tt.x0() - 6, L0 + 2, ttw("main.ts:6:27", 22) + 12, tt.lh - 4, "#29B8DB", 3, 6))
o.append(tag(tt.x0(), tt.top + tt.h + 36, "파일:줄:칸", "#1B7FA0", 2, 24, lead=False))
o.append(box(3, tt.x0() + ttw("main.ts:6:27 - error ", 22) - 6, L0 + 2, ttw("TS2345:", 22) + 12, tt.lh - 4, GRAY, 3, 6))
o.append(tag(tt.x0() + 200, tt.top + tt.h + 36, "오류 번호", GRAY, 3, 24, lead=False))
o.append(tag(tt.x0() + 390, tt.top + tt.h + 36, "~~~ 가 틀린 자리", RED, 4, 24, lead=False))
t2 = tsterm("min-ok", 96, ed.top + ed.h + 40, 900, 22)
o.append(f'<div{rise(5)}>' + t2.html() + '</div>')
o.append(note(96, t2.top + t2.h + 20, 900, '"500"을 500으로 고치면 아무것도 안 나와요. 조용하면 통과예요.', INK, 26, rise(5)))
o.append(whybox("--noEmit은 검사만 하고 JS 파일은 만들지 말라는 뜻이에요.", 6))
W("min", o, "가장 짧은 예제로 검사해 봐요. addShot의 두 매개변수에 number를 적고, 아래에서 한 번은 500, 한 번은 글자 500을 넘겼어요. VS Code는 글자 500 아래에 빨간 줄을 그어요. 터미널에서 npx tsc --noEmit main.ts를 치면 같은 오류가 나와요. 맨 앞 main.ts:6:27은 파일 이름, 6번째 줄, 27번째 칸이에요. TS2345는 오류 번호예요. 그 뒤가 오류 설명이고, 아래 물결표 ~~~가 틀린 자리를 가리켜요. 글자를 숫자로 고치고 다시 검사하면 아무것도 나오지 않아요. 아무 말이 없으면 통과예요. --noEmit은 검사만 하고 JS 파일은 만들지 말라는 옵션이에요." + REALT + PRET)

o = [sec("node")] + head(P2, "node main.ts는 빨간 줄이 있어도 그냥 실행해요")
ed = eds("min", 96, 196, 900, 27)
o.append(ed.html())
o.append(ed_sq(ed, diags("min")[0]))
con = nterm("min", 1036, 196, 788, 30)
o.append(f'<div{rise(1)}>' + con.html() + '</div>')
o.append(box(2, con.left + 10, con.ry(1) + 2, con.w - 20, con.ys[1][1] - 4, RED, 4, 8))
o.append(tag(con.left, con.top + con.h + 40, "검사 없이 실행해서 4500500", RED, 2, 26, lead=False))
LY = 700
for k, (t_, c_, cmd, what) in enumerate([("검사", CHECK, "npx tsc --noEmit main.ts", "틀린 곳을 알려 주고 실행은 안 해요"), ("실행", RUN_, "node main.ts", "타입을 지우고 실행만 해요. 검사는 안 해요")]):
    y = LY + k * 120
    o.append(f'<div{rise(3 + k)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:96px;display:flex;flex-direction:row;align-items:center;gap:28px;border-top:2px solid {LINE}">'
             + p(f"width:96px;font-size:34px;font-weight:900;color:{c_}", t_) + p(f"width:620px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK}", e(cmd)) + p(f"font-size:28px;color:{SUB}", e(what)) + '</div>')
o.append(whybox("검사와 실행이 따로라서, 빨간 줄은 저장할 때마다 직접 봐야 해요.", 5))
W("node", o, "검사는 실행과 따로예요. 같은 main.ts를 node main.ts로 실행해 봐요. Node.js 22.18부터는 .ts 파일을 받으면 타입을 지우고 남은 JS를 실행해요. 검사는 하지 않아요. 그래서 빨간 줄이 있는 그대로 실행되고 4500500이 찍혀요. 검사는 VS Code의 빨간 줄과 npx tsc가 하고, 실행은 node가 해요. 빨간 줄이 있으면 실행하기 전에 먼저 고쳐요. node -v가 22.18보다 낮으면 node main.ts가 오류를 내요. 1강에서 배운 nvm으로 최신 LTS를 쓰면 돼요." + REALN + PRET)

o = [sec("emit")] + head(P2, "--noEmit을 빼면 타입을 지운 main.js가 생겨요")
ok = code_lines("min-ok")
e1 = Ed(96, 196, 860, ok, fs=28, tid="emit-ts")
o.append(e1.html())
for i, pre, w_ in [(0, "function addShot(price", ": number"), (0, "function addShot(price: number, shot", ": number")]:
    x = e1.cx(i, pre)
    o.append(f'<div{rise(1)} style="position:absolute;left:{x:.0f}px;top:{e1.ly(i) + 4:.0f}px;width:{tw(w_, 28):.0f}px;height:{e1.fs * e1.lh - 8:.0f}px;border-radius:6px;background:rgba(241,76,76,0.28)"></div>')
js = TS["emit"]["js"].rstrip("\n").split("\n")
e2 = Ed(1000, 196, 824, js, fname="main.js", fs=28, attrs=fly(2, "emit-ts"))
o.append(e2.html())
o.append(tag(e1.left, e1.top + e1.h + 34, "타입 : number 두 곳이 빠졌어요", RED, 2, 26, lead=False))
o.append(tag(e2.left, e2.top + e2.h + 34, '"use strict"와 4칸 들여쓰기는 tsc가 넣었어요', GRAY, 2, 24, lead=False))
tt = Term(96, 640, 1300, [("out", ["ts-basics % \x1b[1mls\x1b[22m"]), ("out", clean(TS["emit"]["ls"]))], 26, cmd="npx tsc main.ts", attrs=rise(3))
o.append(tt.html())
o.append(box(4, tt.left + 20, tt.ry(1) + 2, ttw("main.js", 26) + 16, tt.lh, TSB, 3, 6))
o.append(note(96, tt.top + tt.h + 30, 1728, "React 프로젝트에서는 이 일을 Vite가 저장할 때마다 대신해요. 오늘은 --noEmit으로 검사만 해요.", INK, 28, rise(5)))
o.append(note(96, tt.top + tt.h + 82, 1728, "비교가 끝나면 main.js를 지워요. 열어 두면 같은 이름이 두 파일에 있다고 main.ts에 빨간 줄이 생겨요.", RED, 28, rise(6)))
W("emit", o, "tsc가 타입을 지우는 모습을 한 번 봐요. --noEmit 없이 npx tsc main.ts를 치면 같은 폴더에 main.js가 생겨요. 왼쪽 main.ts와 비교하면 : number 두 곳이 사라졌어요. 맨 위 use strict 줄과 네 칸 들여쓰기는 tsc가 바꾼 모양이고 뜻은 같아요. 브라우저와 node가 실행하는 것은 이 JS예요. React 프로젝트에서는 Vite가 이 일을 저장할 때마다 해 줘서 main.js 같은 파일을 직접 볼 일이 없어요. 오늘은 node main.ts로 바로 실행하니까 JS 파일을 만들 필요가 없어서 --noEmit으로 검사만 해요. 비교가 끝나면 main.js를 지워요. VS Code에 main.js를 열어 두면 같은 이름이 두 파일에 있다고 봐서, 멀쩡한 main.ts의 addShot에 Duplicate function implementation이라는 빨간 줄이 생겨요. 코드가 틀린 게 아니니 main.ts는 고치지 않아요. main.js를 지우거나 탭을 닫으면 사라져요." + REALT + " 오른쪽 main.js는 tsc가 만든 파일을 그대로 옮겼어요.")

# =====================================================================================================================
# Part 3: values, arrays, objects
# =====================================================================================================================
P3 = "3. 값, 배열, 객체에 타입"
o = [sec("annot")] + head(P3, "변수 이름 뒤에 : 타입을 적어요")
ed = eds("annot", 96, 196, 1000, 32)
o.append(ed.html())
TY = [(0, "let menu", ": string", "글자", "#CE9178"), (1, "let price", ": number", "숫자", "#B5CEA8"), (2, "let soldOut", ": boolean", "true, false", "#569CD6")]
for k, (i, pre, w_, kr, c_) in enumerate(TY):
    x = ed.cx(i, pre)
    o.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:{x:.0f}px;top:{ed.ly(i) + 4:.0f}px;width:{tw(w_, 32):.0f}px;height:{ed.fs * ed.lh - 8:.0f}px;border-radius:6px;border:3px solid #4EC9B0"></div>')
    o.append(tag(ed.left + ed.w + 24, ed.cy(i), f"{w_[2:]} = {kr}", TYC, 1, 28, attrs=DELAY(k * 120 + 150)))
ds = diags("annot")
o.append(ed_sq(ed, ds[0], 2))
o.append(ed_sq(ed, ds[1], 3))
pb = Problems(96, 740, 1728, ds, 22, attrs=rise(3))
o.append(pb.html())
o.append(whybox("한 번 숫자라고 적은 칸에 글자가 들어오면 바로 빨간 줄이 생겨요.", 4))
W("annot", o, "변수 이름 뒤에 쌍점과 타입을 적어요. string은 글자, number는 숫자, boolean은 true와 false예요. 자바스크립트 1강에서 typeof로 본 이름과 같아요. 차이는 typeof는 실행할 때 물어보는 것이고, 이 타입은 실행하기 전에 적어 두는 약속이라는 점이에요. price를 number로 적었으니 아래에서 글자 오천 원을 넣으면 빨간 줄이 생겨요. 말풍선은 string 타입 값을 number 자리에 넣을 수 없다는 뜻이에요. soldOut에 글자 품절을 넣은 줄도 같은 오류예요." + REALTS + PRET)

o = [sec("infer")] + head(P3, "값을 바로 넣으면 타입을 안 적어도 TypeScript가 알아내요")
a = [f'{tok("k", "let")} {tok("n", "price")}{tok("t", ": number", "color:#4EC9B0")} {tok("eq", "=")} {tok("v", "5000", "color:#B5CEA8")};']
b = [f'{tok("k", "let")} {tok("n", "price")} {tok("eq", "=")} {tok("v", "5000", "color:#B5CEA8")};']
style = f"position:absolute;left:96px;top:220px;font-family:{MONO};font-size:44px;font-weight:700;color:{INK};white-space:pre"
o.append(f'<p id="inf-a"{MORPH_FROM()} style="{style}">' + a[0].replace('style="display:inline-block;"', 'style="display:inline-block;color:#1D2330"') + '</p>')
o.append(f'<p{MORPH(1, "inf-a")} style="{style}">' + b[0] + '</p>')
o.append(tag(760, 252, "같은 뜻이에요", TSB, 1, 28))
ed = eds("infer", 96, 360, 1000, 30)
o.append(f'<div{rise(2)}>' + ed.html() + '</div>')
d = diags("infer")[0]
o.append(ed_sq(ed, d, 3))
o.append(hover(ed.cx(0, 'let menu = "라떼";') + 60, ed.ly(0) + 2, 360, "let price: number", kind="info", order=2))
o.append(hover(ed.cx(4, "") + 40, ed.top + ed.h + 14, 760, d["msg"], d["code"][2:], 3))
o.append(note(1136, 400, 688, "마우스를 이름에 올리면 TypeScript가 알아낸 타입이 보여요.", INK, 28, rise(2)))
o.append(caption("값이 바로 들어가는 변수는 타입을 빼고, 값이 없는 매개변수에만 적어요.", 900, 4))
W("infer", o, "변수에 값을 바로 넣으면 타입을 안 적어도 돼요. let price = 5000이라고 쓰면 TypeScript가 5000을 보고 price는 number라고 알아내요. 이걸 타입 추론이라고 불러요. VS Code에서 price에 마우스를 올리면 알아낸 타입이 let price: number로 보여요. 그래서 타입을 안 적었어도 아래에서 글자를 넣으면 똑같이 빨간 줄이 생겨요. 실제 코드에서는 값이 바로 들어가는 변수에는 타입을 잘 안 적어요. 값이 나중에 들어오는 함수 매개변수에는 꼭 적어요. 5파트에서 봐요." + REALTS + " 이름에 올린 말풍선(let price: number)은 VS Code가 보여 주는 모양으로 그린 그림이에요." + PRET)

o = [sec("arrays")] + head(P3, "배열은 칸에 들어갈 타입 뒤에 []를 붙여요")
ed = eds("arrays", 96, 196, 1100, 30)
o.append(ed.html())
x = ed.cx(0, "const prices")
o.append(f'<div{rise(1)} style="position:absolute;left:{x:.0f}px;top:{ed.ly(0) + 4:.0f}px;width:{tw(": number[]", 30):.0f}px;height:{ed.fs * ed.lh - 8:.0f}px;border-radius:6px;border:3px solid #4EC9B0"></div>')
o.append(tag(ed.left + ed.w + 24, ed.cy(0), "숫자만 담는 배열", TYC, 1, 26))
o.append(hover(ed.cx(1, "const "), ed.ly(2) - 2, 420, "const names: string[]", kind="info", order=2, pad="6px 16px"))
ds = diags("arrays")
o.append(ed_sq(ed, ds[0], 3))
o.append(ed_sq(ed, ds[1], 3))
pb = Problems(96, 640, 1728, ds, 22, attrs=rise(3))
o.append(pb.html())
o.append(caption("push로 넣을 때도 칸의 타입을 검사해요. 자바스크립트 5강에서는 섞어 넣어도 아무 말이 없었어요.", 900, 4))
W("arrays", o, "배열은 칸에 들어갈 값의 타입 뒤에 대괄호를 붙여서 적어요. number[]는 숫자만 담는 배열, string[]은 글자만 담는 배열이에요. names처럼 값을 바로 넣으면 이번에도 TypeScript가 string[]이라고 알아내요. 자바스크립트 5강에서 배운 push로 넣을 때도 검사해요. 숫자 배열에 글자 4800을 넣거나 글자 배열에 숫자 3을 넣으면 빨간 줄이에요. JS에서는 섞어 넣어도 아무 말이 없어서, 나중에 합계를 내다가 글자가 이어 붙는 일이 생겨요." + REALTS + " names 위의 말풍선은 VS Code가 보여 주는 모양으로 그린 그림이에요." + PRET)

o = [sec("objects")] + head(P3, "객체는 { 키: 타입 } 모양을 적어요. 빠진 키와 오타를 잡아요")
ed = eds("objects", 96, 196, 1000, 28)
o.append(ed.html())
x = ed.cx(0, "const latte")
o.append(f'<div{rise(1)} style="position:absolute;left:{x:.0f}px;top:{ed.ly(0) + 4:.0f}px;width:{tw(": { name: string; price: number }", 28):.0f}px;height:{ed.fs * ed.lh - 8:.0f}px;border-radius:6px;border:3px solid #4EC9B0"></div>')
o.append(tag(ed.left, ed.top + ed.h + 34, "키마다 쌍점 뒤에 타입, 사이는 ;", TYC, 1, 26, lead=False))
ds = diags("objects")
o.append(ed_sq(ed, ds[0], 2))
o.append(ed_sq(ed, ds[1], 3))
pb = Problems(1136, 196, 688, ds, 21, attrs=rise(2), row_attrs={1: rise(3)})
o.append(pb.html())
o.append(note(1136, pb.top + pb.h + 30, 688, "Did you mean 'price'? 처럼 고칠 이름까지 알려 줘요.", INK, 28, rise(4)))
W("objects", o, "객체는 중괄호 안에 키와 타입을 적어요. 키 이름, 쌍점, 타입 순서이고, 키 사이는 세미콜론으로 나눠요. latte는 name이 글자, price가 숫자인 객체예요. 같은 모양을 적은 mocha에서 price를 빠뜨리면 빨간 줄이 생겨요. 메시지는 price가 빠졌는데 꼭 있어야 한다는 뜻이에요. 맨 아래 prcie 오타는 그 타입에 없는 이름이라고 알려 주고, price를 말한 거냐고 고칠 이름까지 물어봐요. 1파트 첫 장에서 NaN이 나온 오타가 이제 실행 전에 보여요. 같은 모양을 두 번 적은 것이 불편하죠. 다음 파트에서 이름을 붙여요." + REALTS + PRET)

# =====================================================================================================================
# Part 4: type and interface
# =====================================================================================================================
P4 = "4. type과 interface"
o = [sec("type")] + head(P4, "type으로 객체 모양에 이름을 붙이고 여러 곳에 써요")
ed = eds("type", 96, 192, 1100, 24)
o.append(ed.html())
o.append(tint(1, ed.left + ed.gut - 8, ed.ly(0), ed.w - ed.gut, 5 * ed.fs * ed.lh, TSB, 0.22))
o.append(tag(ed.left + ed.w + 24, ed.cy(0), "type 이름 = 모양", TSB, 1, 26))
for k, (i, pre) in enumerate([(6, "const latte: "), (7, "const menus: ")]):
    o.append(underline(2, ed.cx(i, pre), ed.cx(i, pre) + tw("Menu", ed.fs), ed.ly(i) + ed.fs * ed.lh - 4, "#4EC9B0", 5))
o.append(tag(ed.left + ed.w + 24, ed.cy(7), "Menu[]는 Menu를 담는 배열", TYC, 2, 26))
d = diags("type")[0]
o.append(ed_sq(ed, d, 3))
pb = Problems(96, ed.top + ed.h + 16, 1728, [d], 20, attrs=rise(3))
o.append(pb.html())
o.append(whybox("모양을 한 곳에만 적어 두면, 키를 하나 더해도 한 곳만 고치면 돼요.", 4))
W("type", o, "같은 객체 모양을 여러 번 적지 않게 이름을 붙여요. type Menu = 다음에 객체 모양을 적으면 Menu라는 타입이 생겨요. 타입 이름은 대문자로 시작하는 게 약속이에요. 이제 const latte: Menu처럼 이름만 적으면 돼요. Menu[]는 Menu 객체를 담는 배열이에요. 자바스크립트 5강의 메뉴 배열에 그대로 붙일 수 있어요. 셋째 메뉴에서 soldOut을 soldout으로 잘못 적었더니 빨간 줄이 생겼어요. Menu에 없는 키라서 soldOut을 쓰려던 거냐고 물어요. JS였다면 품절 표시가 안 되는 걸 화면에서 보고 나서야 알았을 거예요." + REALTS + PRET)

o = [sec("optional")] + head(P4, "?를 붙인 키는 없어도 돼요. 대신 꺼낼 때 없을 때를 챙기라고 해요")
ed = eds("optional", 96, 196, 960, 23)
o.append(ed.html())
o.append(ed.ringw(1, 3, "  memo", "?", OR, 2))
o.append(tag(ed.left + ed.w + 20, ed.cy(3), "없어도 되는 키", OR, 1, 24))
d = diags("optional")[0]
o.append(ed_sq(ed, d, 2))
o.append(hover(ed.left + 60, ed.top + ed.h + 10, 620, d["msg"], d["code"][2:], 2, pad="10px 18px"))
con = nterm("optional", 1136, 470, 688, 19)
o.append(f'<div{rise(3)}>' + con.html() + '</div>')
o.append(tag(1136, 440, "그냥 실행하면 그 줄에서 멈춰요", RED, 3, 24, lead=False))
c2 = nterm("optional-ok", 96, ed.top + ed.h + 124, 960, 19)
o.append(f'<div{rise(4)}>' + c2.html() + '</div>')
o.append(tag(96, c2.top - 30, "그 줄을 지우고 자바스크립트 11강의 ??로 채우면", GR, 4, 24, lead=False))
o.append(note(1136, con.top + con.h + 24, 688, "React 3강의 getElementById('root')! 끝에 붙은 !는 '없을 리 없어요'라고 검사기에 알려 주는 표시예요. 실행할 때 챙겨 주지는 않아요.", INK, 24, rise(5)))
W("optional", o, "주문 메모처럼 있을 때도 없을 때도 있는 키는 이름 뒤에 물음표를 붙여요. memo?: string은 memo가 없어도 되고, 있으면 글자라는 뜻이에요. 그래서 메모 없는 주문 a도 빨간 줄이 없어요. 대신 a.memo.length처럼 바로 꺼내면 빨간 줄이에요. a.memo가 undefined일 수 있다는 경고예요. 정말로 그냥 실행하면 오른쪽처럼 그 줄에서 TypeError로 멈춰요. TypeScript는 실행하기 전에 이 자리를 짚어 준 거예요. 자바스크립트 11강에서 배운 ?? 로 없을 때 쓸 값을 정하면 빨간 줄이 사라지고 요청 없음과 샷 추가가 찍혀요. 3강 main.tsx의 getElementById('root') 끝에 붙은 느낌표도 같은 이야기예요. getElementById는 못 찾으면 null을 줘서 그냥 쓰면 빨간 줄이 생겨요. 느낌표는 index.html에 #root가 꼭 있으니 없을 때를 묻지 말라는 표시예요. 검사만 넘어가고 정말로 없으면 실행하다 멈춰요. 그래서 우리 코드에서는 ??를 먼저 써요." + REALTS + REALN + " 오류 아래 Node 안쪽 at 줄은 한 줄로 줄였어요." + PRET)

o = [sec("union")] + head(P4, '"S" | "M" | "L"처럼 넣을 수 있는 값을 정해 둘 수 있어요')
ed = eds("union", 96, 196, 1000, 30)
o.append(ed.html())
x = ed.cx(0, "type Size = ")
o.append(underline(1, x, x + tw('"S" | "M" | "L"', 30), ed.ly(0) + ed.fs * ed.lh - 4, TSB, 5))
o.append(tag(ed.left + ed.w + 24, ed.cy(0), "| 는 또는", TSB, 1, 28))
d = diags("union")[0]
o.append(ed_sq(ed, d, 2))
o.append(hover(ed.left + 60, ed.top + ed.h + 14, 760, d["msg"], d["code"][2:], 2))
# autocomplete as VS Code draws it
acx, acy = ed.cx(9, 'console.log(sizePrice("'), ed.ly(9) - 160
o.append(f'<div{rise(3)} style="position:absolute;left:{ed.cx(9, 'console.log(sizePrice("L"));') + 40:.0f}px;top:{ed.ly(7) + 6:.0f}px;width:300px;box-sizing:border-box;border-radius:8px;background:#252526;border:1px solid #454545;padding:6px 0;box-shadow:0 10px 28px rgba(0,0,0,0.35)">'
         + "".join(p(f"height:46px;padding:0 18px;font-family:{MONO};font-size:24px;line-height:46px;color:{'#FFFFFF' if k == 0 else '#CCCCCC'};background:{'#04395E' if k == 0 else 'transparent'}", f'<span style="color:#75BEFF">abc</span>&#160; "{v}"') for k, v in enumerate("SML")) + '</div>')
o.append(tag(ed.left + ed.w + 24, ed.cy(8), '" 를 치면 고를 값이 떠요', TSB, 3, 24))
con = nterm("union", 1136, 680, 688, 24)
o.append(f'<div{rise(4)}>' + con.html() + '</div>')
o.append(tag(1136, con.top + con.h + 36, '실행하면 "XL"은 오류 없이 0원', RED, 4, 24, lead=False))
W("union", o, "어떤 값만 들어올 수 있는지 정해 둘 수도 있어요. 세로 막대는 또는이라는 뜻이에요. type Size는 S 또는 M 또는 L 중 하나라는 타입이에요. 매개변수 size를 Size로 적으면 XL을 넘긴 곳에 빨간 줄이 생겨요. 따옴표를 치면 VS Code가 넣을 수 있는 값 세 개를 목록으로 보여 줘서 오타도 줄어요. 그냥 실행하면 XL은 if에 걸리지 않아서 오류 없이 0원이 나와요. 사이즈를 잘못 적은 주문이 조용히 0원이 되는 걸 미리 막는 거예요." + REALTS + " 고를 값 목록은 VS Code가 보여 주는 모양으로 그린 그림이에요." + REALN + PRET)

o = [sec("interface")] + head(P4, "interface도 객체 모양에 이름을 붙여요. 한 프로젝트에서는 하나로 맞춰요")
L_ = ["type Menu = {", "  name: string;", "  price: number;", "  soldOut: boolean;", "};"]
R_ = code_lines("interface")[:5]
ea = Ed(96, 196, 820, L_, fs=30, tid="if-a")
eb = Ed(1004, 196, 820, R_, fs=30, attrs=rise(1))
o.append(ea.html())
o.append(eb.html())
o.append(ea.ringw(1, 0, "type Menu ", "=", OR, 3))
o.append(ea.ringw(1, 4, "}", ";", OR, 3))
o.append(tag(ea.left, ea.top + ea.h + 34, "= 와 끝의 ; 가 있어요", OR, 1, 24, lead=False))
o.append(tag(eb.left, eb.top + eb.h + 34, "interface 이름 { } , = 없음", TSB, 1, 24, lead=False))
o.append(table(96, 600, 1728, ["", "type", "interface"], [["객체 모양에 이름 붙이기", "돼요", "돼요"], ['"S" | "M" | "L" 같은 고르기', "돼요", "안 돼요"], ["쓰는 법", "const latte: Menu", "const latte: Menu"]],
               [700, 514, 514], fs=28, rowh=78, mono=[], attrs=rise(2)))
o.append(caption("React 코드에서는 둘 다 자주 보여요. 오늘은 type으로 적고 interface는 읽을 줄 알면 돼요.", 940, 3))
W("interface", o, "객체 모양에 이름을 붙이는 방법이 하나 더 있어요. interface Menu 다음에 중괄호로 모양을 적어요. type과 달리 등호가 없고 끝에 세미콜론도 없어요. 객체 모양을 적을 때는 둘 다 같은 일을 해요. 쓰는 쪽도 const latte: Menu로 똑같아요. 다른 점은 앞 장의 Size처럼 값을 고르는 타입은 type으로만 만들 수 있다는 거예요. 남이 쓴 React 코드에서는 둘 다 자주 보여요. 한 프로젝트 안에서는 하나로 맞추는 게 읽기 편해요. 이 덱은 type으로 적어요." + " 오른쪽 코드는 이 interface에 값을 넣어 npx tsc로 검사했을 때 오류가 없었어요." + PRET)

# =====================================================================================================================
# Part 5: functions
# =====================================================================================================================
P5 = "5. 함수에 타입"
o = [sec("fn-basic")] + head(P5, "매개변수 뒤에 타입, ) 뒤에 돌려줄 값의 타입을 적어요")
ed = eds("fn-basic", 96, 230, 1100, 32)
o.append(ed.html())
x = ed.cx(0, "function total(price")
o.append(underline(1, x, x + tw(": number", 32), ed.ly(0) + ed.fs * ed.lh - 4, "#4EC9B0", 5))
x = ed.cx(0, "function total(price: number, qty")
o.append(underline(1, x, x + tw(": number", 32), ed.ly(0) + ed.fs * ed.lh - 4, "#4EC9B0", 5))
o.append(tag(ed.cx(0, "function total("), ed.top - 30, "매개변수 타입", TYC, 1, 26, lead=False))
x = ed.cx(0, "function total(price: number, qty: number)")
o.append(ed.ringw(2, 0, "function total(price: number, qty: number)", ": number", OR, 3))
o.append(tag(ed.left + ed.w + 24, ed.cy(0), "돌려줄 값의 타입", OR, 2, 26))
d = diags("fn-basic")[0]
o.append(ed.ringw(3, 4, "function label(price: number)", ": string", OR, 3))
o.append(ed_sq(ed, d, 3))
o.append(hover(ed.cx(5, "  return "), ed.ly(5) + ed.fs * ed.lh + 6, 720, d["msg"], d["code"][2:], 3))
o.append(note(1240, 560, 584, "label은 글자를 돌려준다고 적어 놓고 숫자를 돌려줘서 빨간 줄이에요. 고치려면 return `${price}원`; 처럼 글자를 돌려줘요.", INK, 26, rise(4)))
o.append(caption("돌려줄 값의 타입은 빼도 TypeScript가 return을 보고 알아내요.", 900, 5))
W("fn-basic", o, "함수는 매개변수마다 쌍점과 타입을 적어요. 자바스크립트 4강에서 배운 매개변수 이름 뒤에 붙이면 돼요. 괄호 닫고 쌍점 뒤에 돌려줄 값의 타입도 적을 수 있어요. total은 숫자 두 개를 받아 숫자를 돌려줘요. label은 글자를 돌려준다고 적어 놓고 return에서 숫자를 돌려줘서 빨간 줄이 생겼어요. 돌려줄 값의 타입은 빼도 return을 보고 TypeScript가 알아내요. 그래도 적어 두면 함수 안에서 실수로 다른 값을 돌려주는 것을 막아요." + REALTS + PRET)

o = [sec("fn-args")] + head(P5, "인자를 빼먹으면 자바스크립트는 NaN, TypeScript는 빨간 줄이에요")
ed = eds("fn-args", 96, 196, 1000, 30)
o.append(ed.html())
ds = diags("fn-args")
o.append(ed_sq(ed, ds[0], 1))
o.append(ed_sq(ed, ds[1], 3))
pb = Problems(1136, 196, 688, ds, 21, attrs=rise(1), row_attrs={1: rise(3)})
o.append(pb.html())
o.append(ed.ringw(2, 5, "function total2(price: number, ", "qty = 1", GR, 3))
o.append(hover(ed.cx(5, "function total2(price: number, ") - 30, ed.ly(4), 400, "(parameter) qty: number", kind="info", order=2, pad="4px 16px"))
con = nterm("fn-args", 1136, 600, 688, 26)
o.append(f'<div{rise(4)}>' + con.html() + '</div>')
o.append(tag(1136, 570, "그냥 실행하면", GRAY, 4, 24, lead=False))
W("fn-args", o, "자바스크립트 4강에서 배운 것처럼 JS는 인자를 빼먹어도 오류가 안 나요. 빠진 qty가 undefined가 돼서 곱하면 NaN이에요. TypeScript는 인자 두 개가 필요한데 하나만 왔다고 빨간 줄을 그어요. 빼먹어도 되는 매개변수는 자바스크립트 4강의 기본값 qty = 1로 적어요. 기본값이 숫자라서 qty의 타입은 number라고 알아내요. 그래서 total2(4500)은 괜찮고, 글자 2를 넘긴 줄에는 빨간 줄이 생겨요. 오른쪽 아래는 이 파일을 그대로 실행한 결과예요. NaN, 4500, 9000이 오류 없이 나와요. 글자 2도 곱하기에서는 숫자로 바뀌어서 9000이 맞게 나왔지만, 우연히 맞은 거예요." + REALTS + REALN + " qty 위의 말풍선은 VS Code가 보여 주는 모양으로 그린 그림이에요." + PRET)

o = [sec("fn-callback")] + head(P5, "filter, map, reduce에 넘긴 함수의 매개변수는 배열을 보고 알아내요")
ed = eds("fn-callback", 96, 196, 980, 23)
o.append(ed.html())
o.append(ed.ringw(1, 8, "const openMenus = menus.filter((", "m", TSB, 3))
o.append(hover(ed.cx(8, "const openMenus = menus.filter(("), ed.ly(8) - 70, 380, "(parameter) m: Menu", kind="info", order=1))
o.append(tag(ed.left + ed.w + 20, ed.cy(8), "m은 Menu", TSB, 1, 24))
o.append(tag(ed.left + ed.w + 20, ed.cy(9), "menuNames는 string[]", TSB, 2, 24))
o.append(tag(ed.left + ed.w + 20, ed.cy(10), "sum은 number", TSB, 2, 24))
o.append(ed.ringw(3, 11, "const addTip = (", "price: number, tip: number", OR, 3))
o.append(tag(ed.left + ed.w + 20, ed.cy(11), "화살표 함수도 같아요", OR, 3, 24))
con = nterm("fn-callback", 1136, 700, 688, 24)
o.append(f'<div{rise(4)}>' + con.html() + '</div>')
o.append(caption("menus에만 Menu[]를 적었는데 아래 줄은 모두 알아서 타입이 붙었어요.", 900, 5))
W("fn-callback", o, "자바스크립트 5강과 6강에서 배운 filter, map, reduce에 함수를 넘길 때는 매개변수 m에 타입을 안 적어도 돼요. menus가 Menu[]라고 적혀 있으니 칸 하나인 m은 Menu라고 알아내요. 마우스를 올리면 (parameter) m: Menu가 보여요. 그래서 m.soldOut, m.name을 칠 때 VS Code가 키 목록을 띄워 주고, 오타를 내면 빨간 줄을 그어요. map이 돌려준 menuNames는 글자 배열, reduce가 돌려준 sum은 숫자라는 것도 알아내요. 혼자 쓰는 화살표 함수 addTip은 매개변수에 직접 타입을 적어요." + " 말풍선과 오른쪽 타입 설명은 VS Code가 보여 주는 모양으로 그린 그림이고, 이 파일을 npx tsc로 검사하면 오류가 없어요." + REALN + PRET)

o = [sec("compare")] + head(P5, "문법은 자바스크립트 1~12강의 JS 그대로예요. 달라지는 건 알려 주는 때예요")
rows = [["실수", "JS (node main.js)", "TypeScript (빨간 줄)"],
        ['addShot(5000, "500")', "5000500 (자바스크립트 2강)", "글자를 숫자 자리에 못 넣어요"],
        ["latte.prcie", "undefined, NaN (자바스크립트 5강)", "Did you mean 'price'?"],
        ["total(4500)", "NaN (자바스크립트 4강)", "Expected 2 arguments"],
        ["a.memo.length", "실행 중 TypeError (자바스크립트 11강)", "possibly 'undefined'"],
        ["if 안의 오타", "그 줄이 실행될 때", "저장할 때 바로"]]
o.append(table(96, 210, 1728, rows[0], rows[1:], [520, 560, 648], fs=28, rowh=96, mono=[0], colors={1: JSY, 2: TSB, ("h", 1): JSY, ("h", 2): TSB}, attrs=STAGGER(1)))
o.append(note(96, 820, 1728, "if, for, 함수, 배열 메서드, ?., ??는 모두 같은 모양으로 써요. TypeScript는 그 위에 : 타입만 더해요.", INK, 30, rise(2)))
W("compare", o, "TypeScript가 바꾸는 것은 언제 알게 되느냐예요. 1파트에서 본 실수들을 표로 모았어요. JS에서는 자바스크립트 2강의 글자 이어 붙이기, 자바스크립트 5강의 undefined, 자바스크립트 4강의 NaN, 자바스크립트 11강의 TypeError처럼 실행하고 나서 결과를 보고 알았어요. TypeScript에서는 같은 실수를 저장하자마자 빨간 줄로 알아요. if 안처럼 잘 실행되지 않는 줄도 마찬가지예요. 문법은 지금까지 배운 JS 그대로예요. if, for, 함수, 배열 메서드, ?.와 ?? 모두 같은 모양으로 쓰고, 그 위에 타입만 더해요.")

# =====================================================================================================================
# Part 6: errors and real situations
# =====================================================================================================================
P6 = "6. 오류와 실제 상황"
o = [sec("e-read")] + head(P6, "빨간 줄 메시지는 세 가지 모양만 읽으면 대부분 풀려요")
tt = tsterm("objects", 96, 180, 1728, 16)
o.append(tt.html())
MS = [("is not assignable to", "왼쪽 값을 오른쪽 타입 자리에 넣을 수 없어요", "넣는 값이나 적은 타입을 고쳐요"),
      ("does not exist on type", "그 타입에 없는 이름이에요", "오타인지, Did you mean을 봐요"),
      ("is missing", "꼭 있어야 하는 키가 빠졌어요", "키를 채우거나 ?를 붙여요")]
y0 = tt.top + tt.h + 20
o.append(table(96, y0, 1728, ["메시지에 이 말이 있으면", "뜻", "고치는 법"], [[f'<span style="font-family:{MONO}">{e(a)}</span>', b, c] for a, b, c in MS],
               [560, 640, 528], fs=24, rowh=62, attrs=STAGGER(1)))
W("e-read", o, "빨간 줄의 메시지는 영어라서 처음엔 겁이 나요. 그런데 자주 나오는 모양은 몇 가지뿐이에요. 위 터미널은 3파트 객체 장을 npx tsc로 검사한 결과예요. 첫 오류에는 is missing이 있어요. 꼭 있어야 하는 price가 빠졌다는 뜻이에요. 둘째 오류에는 does not exist on type이 있어요. 그 타입에 없는 이름이라는 뜻이고 Did you mean으로 고칠 이름을 알려 줘요. 1파트와 3파트에서 본 is not assignable to는 그 자리에 그 값을 넣을 수 없다는 뜻이에요. 메시지에서 이 말들을 먼저 찾고, 앞뒤의 작은따옴표 안 타입을 비교해요." + REALT)

o = [sec("e-any")] + head(P6, "매개변수에 타입을 안 적으면 any라서 빨간 줄이 생겨요")
ed = eds("e-any", 96, 196, 1000, 32)
o.append(ed.html())
ds = diags("e-any")
o.append(ed_sq(ed, ds[0], 1))
o.append(ed_sq(ed, ds[1], 1))
o.append(hover(ed.cx(1, "  return price + shot;") + 24, ed.ly(1) + 4, 500, ds[0]["msg"], ds[0]["code"][2:], 1))
fx = Ed(96, 600, 1000, ["function addShot(price: number, shot: number) {", "  return price + shot;", "}"], fs=32, attrs=rise(3))
o.append(fx.html())
o.append(f'<div{rise(3)} style="position:absolute;left:{fx.cx(0, "function addShot(price"):.0f}px;top:{fx.ly(0) + 4:.0f}px;width:{tw(": number", 32):.0f}px;height:{fx.fs * fx.lh - 8:.0f}px;border-radius:6px;background:rgba(15,124,134,0.45)"></div>')
o.append(f'<div{rise(3)} style="position:absolute;left:{fx.cx(0, "function addShot(price: number, shot"):.0f}px;top:{fx.ly(0) + 4:.0f}px;width:{tw(": number", 32):.0f}px;height:{fx.fs * fx.lh - 8:.0f}px;border-radius:6px;background:rgba(15,124,134,0.45)"></div>')
o.append(tag(fx.left + fx.w + 24, fx.cy(0), "타입을 적으면 사라져요", GR, 3, 26))
o.append(note(1136, 210, 688, "any는 아무 값이나 된다는 타입이에요. 아무거나 되면 검사할 게 없어서, TypeScript는 매개변수에 타입을 적으라고 해요.", INK, 28, rise(2)))
W("e-any", o, "JS 코드를 main.ts로 옮기면 가장 먼저 만나는 빨간 줄이에요. 매개변수 price와 shot에 타입을 안 적었더니 any라는 타입이 됐다고 알려 줘요. any는 아무 값이나 다 된다는 뜻이에요. 아무거나 되면 검사할 수 없어서 TypeScript가 막는 거예요. 변수와 달리 매개변수는 값이 나중에 들어와서 알아낼 수가 없어요. 그래서 함수 매개변수에는 타입을 꼭 적어요. : number를 붙이면 빨간 줄이 사라져요. 일부러 : any라고 적으면 빨간 줄은 사라지지만 검사도 같이 꺼지니 쓰지 않아요." + REALTS + PRET)

o = [sec("e-runtime")] + head(P6, "밖에서 들어온 값은 TypeScript도 실행 전에는 몰라요")
ed = eds("e-runtime", 96, 196, 1100, 28)
o.append(ed.html())
o.append(ed.ringw(1, 2, 'const text = \'{ "menu": "라떼", "qty": ', '"2"', RED, 3))
o.append(tag(ed.left + ed.w + 24, ed.cy(2), "qty가 글자로 왔어요", RED, 1, 24))
o.append(tag(ed.left + ed.w + 24, ed.cy(3), "Order라고 믿고 담아요", TSB, 1, 24))
tt = tsterm("e-runtime", 96, ed.top + ed.h + 30, 860, 24)
o.append(f'<div{rise(2)}>' + tt.html() + '</div>')
o.append(tag(96, tt.top + tt.h + 34, "검사는 통과", TSB, 2, 26, lead=False))
con = nterm("e-runtime", 1000, ed.top + ed.h + 30, 824, 30)
o.append(f'<div{rise(3)}>' + con.html() + '</div>')
o.append(box(3, con.left + 10, con.ry(0) + 2, con.w - 20, con.ys[0][1] - 4, RED, 4, 8))
o.append(tag(1000, con.top + con.h + 34, "실행하면 2 + 1이 21, Number()로 바꾸면 3", RED, 3, 26, lead=False))
W("e-runtime", o, "TypeScript가 못 잡는 경우도 있어요. 자바스크립트 7강에서 배운 JSON.parse는 실행해 봐야 무엇이 나올지 알아요. 그래서 TypeScript는 order가 Order라고 적은 대로 믿어요. 그런데 서버가 보낸 JSON에는 qty가 글자 2로 들어 있었어요. 검사는 통과했는데 실행하면 2에 1을 더한 값이 21이 돼요. 타입은 실행할 때 지워져서, 실행 중에 들어온 값은 확인하지 못해요. 입력 칸, 파일, 서버처럼 밖에서 들어온 값은 자바스크립트 2강의 Number()로 바꾸거나 직접 확인해요." + REALT + REALN + PRET)

o = [sec("e-dev")] + head(P6, "React 프로젝트의 npm run dev는 타입 검사를 안 해요")
app = TS["react"]["app"].split("\n")
ln = TS["react"]["errLine"]
h1 = next(k for k, l in enumerate(app) if "<h1>{shop}</h1>" in l)
seg = app[ln - 3:ln] + ["", app[h1]]
ed = Ed(96, 196, 900, seg, fname="App.tsx", fs=26, folder="my-cafe", nums=[ln - 2, ln - 1, ln, ln + 1, h1 + 1], raw_html={3: f'<span style="color:{ED_LN}">  …</span>'})
o.append(ed.html())
x = ed.cx(2, "  const ")
o.append(squig(1, x, x + tw("shop", 26), ed.ly(2) + ed.fs * ed.lh - 9))
o.append(tag(ed.end(4) + 20, ed.cy(4), "제목에서 shop을 써요", OR, 1, 22))
o.append(hover(ed.left + 60, ed.top + ed.h + 12, 780, "Type 'number' is not assignable to type 'string'.", "2322", 1))
dev = clean(TS["react"]["dev"])
td = Term(96, ed.top + ed.h + 110, 900, [("out", dev)], 19, cmd="npm run dev", prompt=False, lh=1.35, attrs=rise(2))
td.prompt_html = (lambda c, _f=td.prompt_html: _f(c).replace("ts-basics %", "my-cafe %"))
o.append(td.html())
o.append(tag(96, td.top + td.h + 30, "빨간 줄이 있어도 화면이 떠요", OR, 2, 24, lead=False))
bd = clean(TS["react"]["build"])
tb = Term(1036, 196, 788, [("out", bd)], 19, cmd="npm run build", lh=1.3, attrs=rise(3))
tb.prompt_html = (lambda c, _f=tb.prompt_html: _f(c).replace("ts-basics %", "my-cafe %"))
o.append(tb.html())
o.append(tag(1036, tb.top + tb.h + 30, "build는 검사하고 멈춰요", RED, 3, 24, lead=False))
o.append(note(1036, tb.top + tb.h + 100, 788, "저장할 때마다 빨간 줄을 보고, 올리기 전에는 npm run build로 한 번 더 검사해요.", INK, 30, rise(4)).replace("font-size:30px", "font-size:30px;font-weight:700"))
o.append(p(f"position:absolute;left:1036px;top:850px;width:788px;font-size:26px;line-height:1.5;color:{GRAY};word-break:keep-all", "3강에서 App.tsx를 우리 카페 화면으로 바꿨으면 줄 번호가 달라요. const shop 줄과 h1만 바꿔서 보고, 본 뒤에는 되돌려요."))
W("e-dev", o, "2강에서 만든 my-cafe 프로젝트에서도 같은 일이 있어요. App.tsx에 숫자 1004를 글자 타입 변수에 넣고 h1에서 그 변수를 썼더니 VS Code에 빨간 줄이 생겼어요. h1에서 쓰지 않으면 선언만 하고 안 썼다는 오류가 하나 더 나와요. 그런데 npm run dev로 켠 개발 서버는 아무 말 없이 화면을 띄워요. Vite는 빨리 보여 주려고 타입을 지우기만 하고 검사는 하지 않아요. 검사는 npm run build가 해요. package.json의 build 명령이 tsc -b로 먼저 검사하고 통과해야 vite build로 넘어가요. 그래서 오류가 있으면 Found 1 error를 찍고 멈춰요. 개발할 때는 빨간 줄을 보고, 올리기 전에는 npm run build로 한 번 더 확인해요." + f" 터미널 줄은 npm create vite@latest my-cafe -- --template react-ts로 만든 프로젝트(TypeScript {TS['react']['pkg']}, Vite 8)에서 실제로 실행한 출력이에요. App.tsx는 Vite 템플릿 모양 그대로라 Prettier를 거치지 않았고, 9번 줄에 shop 변수를 더하고 h1 글자를 {{shop}}으로 바꿨어요. npm run dev는 ready까지 기다렸다 멈췄어요.")

o = [sec("x-cart")] + head(P6, "실제 상황 1: 장바구니에 수량을 글자로 넣으면 바로 알아요")
ed = eds("x-cart", 96, 196, 1180, 24)
o.append(ed.html())
o.append(ed.lsp(1, 0))
o.append(ed.lsp(2, 7, 3))
o.append(lspot_off(3))
o.append(tag(ed.left + ed.w + 20, ed.cy(0), "한 칸의 모양", TSB, 1, 24))
o.append(tag(ed.left + ed.w + 20, ed.cy(7), "받아서 숫자를 돌려줘요", TSB, 2, 24))
d = diags("x-cart")[0]
o.append(ed_sq(ed, d, 3))
o.append(hover(ed.left + 60, ed.top + ed.h + 14, 700, d["msg"], d["code"][2:], 3))
con = nterm("x-cart-ok", 1316, 760, 508, 24)
o.append(f'<div{rise(4)}>' + con.html() + '</div>')
o.append(tag(1316, 730, '"1"을 1로 고친 결과', GR, 4, 24, lead=False))
W("x-cart", o, "자바스크립트 5강의 장바구니에 타입을 붙여요. type CartItem에 한 칸의 모양을 적고, cart는 CartItem[]로 적어요. cartTotal은 자바스크립트 6강의 reduce로 가격 곱하기 수량을 더해서 숫자를 돌려줘요. 모카를 넣으면서 수량을 글자 1로 적었더니 push 줄에 빨간 줄이 생겼어요. 이번에는 곱하기라서 실행해도 합계가 우연히 맞게 나와요. 그래서 JS였다면 더 늦게, 더하기를 하는 다른 곳에서 터졌을 거예요. 1로 고치면 합계 19500원이 나와요." + REALTS + REALN + PRET)

o = [sec("x-size")] + head(P6, '실제 상황 2: 사이즈를 "Large"로 잘못 적은 주문을 걸러요')
ed = eds("x-size", 96, 186, 1100, 20)
o.append(ed.html())
o.append(tint(1, ed.left + ed.gut - 8, ed.ly(0), ed.w - ed.gut, 2 * ed.fs * ed.lh, TSB, 0.22))
o.append(tag(ed.left + ed.w + 20, ed.cy(0), "고를 수 있는 사이즈 셋", TSB, 1, 24))
o.append(tag(ed.left + ed.w + 20, ed.cy(4), "자바스크립트 2강의 switch, case 세 개로 다 돌려줘요", TSB, 2, 24, w=560))
d = diags("x-size")[0]
o.append(ed_sq(ed, d, 3))
o.append(hover(ed.cx(17, '  { menu: "녹차", price: 4800, size: "Large" },') + 30, ed.ly(16), 440, d["msg"], d["code"][2:], 3))
c1 = nterm("x-size", 1236, 640, 588, 22)
o.append(f'<div{rise(4)}>' + c1.html() + '</div>')
o.append(box(4, c1.left + 10, c1.ry(2) + 2, c1.w - 20, c1.ys[2][1] - 4, RED, 4, 8))
o.append(tag(1236, 610, "그냥 실행하면", GRAY, 4, 22, lead=False))
o.append(tag(1236, c1.top + c1.h + 30, "M으로 고치면 녹차 M 4800원", GR, 5, 24, lead=False))
W("x-size", o, "4파트의 Size를 주문에 써요. Order의 size는 S, M, L 중 하나예요. finalPrice는 자바스크립트 2강의 switch로 사이즈마다 값을 돌려줘요. case 세 개가 Size의 값 셋을 모두 다뤄서, 다른 곳으로 빠질 일이 없다는 것도 TypeScript가 알아요. 녹차 주문에 사이즈를 Large로 잘못 적었더니 빨간 줄이에요. 그냥 실행하면 switch에 맞는 case가 없어서 undefined원이 찍혀요. 영수증에 undefined원이 찍히기 전에 막은 거예요. M으로 고치면 녹차 M 4800원이 나와요." + REALTS + REALN + " M으로 고친 실행 결과는 tools/out의 x-size-ok예요." + PRET)

o = [sec("x-card")] + head(P6, "실제 상황 3: 메뉴 카드에 넣을 데이터의 모양을 먼저 정해요")
ed = eds("x-card", 96, 196, 1100, 21)
o.append(ed.html())
d = diags("x-card")[0]
o.append(ed_sq(ed, d, 1))
o.append(hover(ed.left + 60, ed.top + ed.h + 14, 900, d["msg"], d["code"][2:], 1))
o.append(ed.ringw(2, 0, "type Menu = { name: string; price: number; soldOut: boolean; ", "tag?: string", OR, 3))
o.append(note(1230, 210, 594, "tag?: 는 없어도 되는 키예요. 꺼낼 때 ?? 로 채워요.", OR, 26, rise(2)))
con = nterm("x-card-ok", 1230, 560, 594, 22)
o.append(tag(1230, 530, "soldOut: false를 채우면", GR, 3, 24, lead=False))
o.append(f'<div{rise(3)}>' + con.html() + '</div>')
o.append(note(1230, 330, 594, "7강에서 이 데이터를 메뉴 카드 컴포넌트에 넘겨 화면에 그려요. 모양을 먼저 정해 두면 카드에 빠진 값이 없어요.", INK, 26, rise(4)))
W("x-card", o, "7강에서 메뉴 카드 컴포넌트를 만들 때 쓸 데이터의 모양을 미리 정해요. Menu에 이름, 가격, 품절 여부를 꼭 있는 키로 두고, 인기 같은 태그는 물음표를 붙여 없어도 되게 했어요. cardText는 자바스크립트 2강의 삼항 연산자와 자바스크립트 11강의 ??로 카드에 들어갈 글자를 만들어요. 모카에 soldOut을 빠뜨렸더니 빨간 줄이에요. JS였다면 soldOut이 undefined라서 품절이 아닌 것처럼 보여 아무도 모르고 지나갔을 거예요. soldOut: false를 채우면 오른쪽 아래처럼 카드 세 줄이 찍혀요." + REALTS + REALN + PRET)

# =====================================================================================================================
# end
# =====================================================================================================================
o = [sec("trouble")] + head("막힐 때", "이렇게 보이면 이것부터 봐요")
TR = [("node main.ts가 오류를 내요", "node -v가 22.18 이상인지 봐요. 낮으면 1강의 nvm으로 바꿔요"),
      ("This is not the tsc command you are looking for", "TypeScript가 없는 폴더예요. ts-basics에서 npm install -D typescript를 해요"),
      ("빨간 줄이 있는데 실행은 돼요", "node와 npm run dev는 검사를 안 해요. 빨간 줄부터 고쳐요"),
      ("Parameter ... implicitly has an 'any' type", "매개변수 뒤에 : number 같은 타입을 적어요"),
      ("... is not assignable to type ...", "넣는 값과 적은 타입 중 틀린 쪽을 고쳐요"),
      ("Property ... does not exist on type", "키 이름 오타예요. Did you mean을 봐요"),
      ("... is possibly 'undefined'", "?가 붙은 키예요. ?? 나 ?. 로 없을 때를 챙겨요"),
      ("Cannot redeclare block-scoped variable 'name'", "npx tsc로 만든 main.js가 열려 있으면 지워요. 아니면 name, open처럼 브라우저에 이미 있는 이름이니 바꿔요")]
o.append(table(96, 200, 1728, ["이렇게 보이면", "이렇게 해요"], [[e(a), e(b)] for a, b in TR], [800, 928], fs=24, rowh=88, mono=[], attrs=STAGGER(1)))
W("trouble", o, "막혔을 때 보는 표예요. node main.ts가 안 되면 Node 버전부터 봐요. 22.18부터 .ts 파일을 바로 실행해요. This is not the tsc command가 나오면 TypeScript를 설치하지 않은 폴더예요. npx가 이름만 같은 다른 패키지를 받아 실행한 거예요. 빨간 줄이 있어도 실행이 되는 것은 정상이에요. 실행은 검사를 안 하니까 빨간 줄은 직접 고쳐요. 영어 메시지는 6파트 첫 장의 세 가지 말부터 찾아요. 마지막 줄은 두 가지 까닭으로 나요. 하나는 npx tsc main.ts로 만든 main.js를 열어 둔 경우예요. 두 파일에 같은 이름이 있다고 보는 거라 main.js를 지우면 사라져요. 다른 하나는 이름이 겹친 경우예요. main.ts에 import도 export도 없으면 파일 전체가 한 공간이라서, 브라우저에 이미 있는 name, open 같은 이름과 겹칠 때 나요. 6강에서 import와 export를 쓰면 파일마다 따로가 돼서 사라져요." + " 마지막 줄의 메시지는 변수 이름을 open으로 지었을 때 npx tsc가 낸 실제 메시지(open 자리)를 name으로 바꿔 적었어요.", ("end", "정리"))

o = [sec("recap")] + head("정리", "이럴 때 이렇게 적어요")
RC = [("변수에 값을 바로 넣을 때", "let price = 5000;", "안 적어도 알아내요"),
      ("함수 매개변수", "function f(price: number)", "꼭 적어요"),
      ("배열", "const prices: number[] = [];", "빈 배열은 적어요"),
      ("여러 곳에 쓰는 객체 모양", "type Menu = { name: string };", "이름 붙여 두기"),
      ("없어도 되는 키", "memo?: string", "꺼낼 때 ?? 로"),
      ("고를 값이 정해진 것", 'type Size = "S" | "M" | "L";', "오타를 막아요")]
for k, (a, b_, c) in enumerate(RC):
    y = 200 + k * 100
    o.append(f'<div{rise(1)}{DELAY(k * 70)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:520px;font-size:30px;font-weight:700;color:{INK}", e(a)) + p(f"width:820px;font-family:{MONO};font-size:30px;color:{TSB};white-space:pre", e(b_)) + p(f"font-size:26px;color:{SUB}", e(c)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:840px;width:1728px;font-size:32px;font-weight:700;line-height:1.5;color:{INK}", "다음: 5강에서 Tailwind CSS로 my-cafe를 꾸미고, 6강에서 화면을 컴포넌트로 나눠요.", rise(2)))
W("recap", o, "오늘 배운 것을 언제 적는지로 정리해요. 값을 바로 넣는 변수는 TypeScript가 알아내니까 안 적어도 돼요. 함수 매개변수는 꼭 적어요. 빈 배열로 시작할 때는 무엇을 담을지 몰라서 적어 줘요. 여러 곳에 쓰는 객체 모양은 type으로 이름을 붙여요. 없어도 되는 키는 물음표를 붙이고 꺼낼 때 ??로 챙겨요. 고를 값이 정해진 것은 세로 막대로 이어서 오타를 막아요. 다음 5강에서는 Tailwind CSS로 my-cafe를 꾸미고, 6강에서 화면을 컴포넌트로 나눠요. .tsx 파일에서도 빨간 줄은 오늘처럼 읽으면 돼요.")

o = [sec("cheatsheet")] + head("한 장 요약", "TypeScript 기초 한눈에 보기")


def light(s):
    return (jsyn(s).replace("color:#D4D4D4", f"color:{INK}").replace("color:#9CDCFE", "color:#001080").replace("color:#CE9178", "color:#A31515").replace("color:#B5CEA8", "color:#098658")
            .replace("color:#DCDCAA", "color:#795E26").replace("color:#569CD6", "color:#0000FF").replace("color:#C586C0", "color:#AF00DB").replace("color:#4EC9B0", "color:#267F99").replace("color:#4FC1FF", "color:#0070C1"))


def sheet(x, title, color, rows, w=840):
    out = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    for k, (a, b_) in enumerate(rows):
        y = 250 + k * 92
        code = b_[0].isascii()
        body = light(b_) if code else e(b_)
        out.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:92px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:190px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a)) + p(f"flex:1;font-family:{MONO if code else SANS};font-size:24px;color:{INK};white-space:pre", body) + '</div>')
    return out


CA = [("설치", "npm install -D typescript"), ("검사", "npx tsc --noEmit main.ts"), ("실행", "node main.ts"), ("변수", 'let menu: string = "라떼";'), ("배열", "const prices: number[] = [];"), ("오류 번호", "TS2322 · TS2345 · TS2551"), ("React", "npm run build")]
CB = [("객체 모양", "type Menu = { name: string };"), ("없어도 됨", "memo?: string;"), ("고르기", 'type Size = "S" | "M" | "L";'), ("interface", "interface Menu { name: string }"), ("매개변수", "function f(qty: number) { }"), ("돌려줄 값", "function f(): string { }"), ("기본값", "function f(qty = 1) { }")]
o += sheet(96, "검사와 실행", TSB, CA)
o += sheet(984, "타입 적기", TYC, CB)
W("cheatsheet", o, "한 장 요약이에요. 왼쪽은 설치, 검사, 실행 명령과 값에 타입 적기예요. 검사는 npx tsc --noEmit main.ts, 실행은 node main.ts로 따로 해요. React 프로젝트에서는 npx tsc -b로 검사하고, npm run build도 검사부터 해요. 오른쪽은 객체 모양, 없어도 되는 키, 고를 값, interface, 함수 매개변수와 돌려줄 값이에요. 복습할 때 이 장만 띄워 놓고 main.ts에 하나씩 쳐 봐요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "왜 TypeScript인가", "why-js", "big"), ("Play", TSB, "검사하고 실행하기", "setup", "emit"),
         ("Code", TYC, "값, 배열, 객체에 타입", "annot", "objects"), ("Book", PUR, "type과 interface", "type", "interface"),
         ("Tool", OR, "함수에 타입", "fn-basic", "compare"), ("Star", GR, "오류와 실제 상황", "e-read", "x-card")]
want = ["cover", "toc", "why-js", "why-late", "why-ts", "big",
        "setup", "min", "node", "emit",
        "annot", "infer", "arrays", "objects",
        "type", "optional", "union", "interface",
        "fn-basic", "fn-args", "fn-callback", "compare",
        "e-read", "e-any", "e-runtime", "e-dev", "x-cart", "x-size", "x-card",
        "trouble", "recap", "cheatsheet"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
for sid, name in [("setup", "검사하고 실행하기"), ("annot", "값, 배열, 객체에 타입"), ("type", "type과 interface"), ("fn-basic", "함수에 타입"), ("e-read", "오류와 실제 상황")]:
    SECTIONS["p" + str(len(SECTIONS))] = {"description": name, "start": sid}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때와 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 JS가 오류 없이 틀린 값을 내는 장면과 TypeScript의 빨간 줄을 비교해요. 2파트는 TypeScript를 설치하고 npx tsc로 검사하고 node로 실행하는 법이에요. 3파트는 변수, 배열, 객체에 타입을 적는 법이고, 4파트는 type과 interface로 모양에 이름 붙이기예요. 5파트는 함수의 매개변수와 돌려줄 값에 타입을 적어요. 6파트는 빨간 줄 메시지 읽기와 TypeScript가 못 잡는 경우, 그리고 장바구니, 사이즈, 메뉴 카드 예제예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-07T15:00:00Z"}, "lists": "js", "title": "TypeScript 기초", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
