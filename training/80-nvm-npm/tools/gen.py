"""Generates every slide of the nvm and npm deck (80) and slides/deck.json.

Story: today's Vite (create-vite 9.4.0 asks for Node ^20.19.0 || >=22.12.0) won't even start on a computer with
Node 18, and with one Node from brew or winget the only fix is to uninstall and reinstall. nvm keeps several Node
versions side by side and switches between them (install, ls, use, alias default, .nvmrc). npm comes with each Node:
npm init writes package.json, npm install puts a package's code in node_modules and its name in package.json,
scripts give a command a short name (npm start, npm run name), and node_modules is rebuilt by npm install so it
stays out of git. Then 09's uv side by side, five errors, a friend's project and the Vite command again on 26 (the class baseline).

Every terminal line is what the command printed: tools/demo.py ran each one in a real terminal (bash, nvm v0.41.0, `nvm -v` rerun on v0.42.0
in /Users/haneul/.nvm, Node v18.20.8, v22.23.5 and v26.14.0 from nodejs.org, npm 10.8.2, 10.9.9 and 11.21.3) and tools/clean.py kept
what the screen showed after spinners and progress bars redrew. The run was on Linux, so download file names say
linux-x64 where a Mac says darwin-arm64.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: the terminal (or package.json) is the hero, one satellite at most: the drawers
   picture, a file tree or a requirement card (framing.md 1, 17)
2. terms are leader tags beside the line they name, not cards (annotations.md)
3. say it once: notes carry the explanation; a slide keeps one caption or one "왜 이렇게 쓰나요?" line (craft.md)
4. the same thing keeps its look: v18 slate, v22 green, v26 blue, nvm teal, package.json orange,
   node_modules purple (craft.md, Color and looks)
5. a terminal is a character grid with real lines only; long Node internals fold into one gray line (craft.md)
6. a comparison changes one thing: two `nvm use` runs side by side, uv and npm in one table (teaching.md)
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
sys.path.insert(0, HERE)
from clean import screen, plain as _plain
RAW = json.load(open(os.path.join(HERE, "out", "all.json")))
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
PYC = "#3F5873"    # Python satellite
IDX, KEY, VAL = BL, PUR, TEAL   # index numbers, object keys, values
OBJ, TXT = BL, OR   # an object in memory (blue), JSON text (orange): the same two colors on every slide

RC = "#087EA4"    # React track eyebrow color (80 on)
JSC = RC
WEB = RC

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
KW = {"const", "let", "var", "true", "false", "null", "undefined", "new", "typeof", "delete", "in", "of", "function", "this", "NaN", "async"}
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
    def __init__(self, left, top, w, lines, fname="main.js", fs=30, start=1, tid=None, attrs="", lh=1.5, h=None, folder="npm-practice", unsaved=False, raw_html=None, nums=None):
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
            body = self.raw_html.get(k) or (((jsonsyn(l) if self.fname.endswith(".json") else jsyn(l)) if self.fname.endswith((".js", ".json")) else f'<span style="color:#D4D4D4">{e(l)}</span>') if l else "&#160;")
            rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">'
                        + p(f"width:{self.gut}px;flex:none;padding-right:16px;box-sizing:border-box;text-align:right;font-family:{MONO};font-size:{self.fs * 0.8:.0f}px;color:{ED_LN}", str(self.nums[k]))
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{JS['punc']}", body) + '</div>')
        icon = "JS" if self.fname.endswith(".js") else ("{ }" if self.fname.endswith(".json") else "≡")
        icol = "#CBCB41" if self.fname.endswith((".js", ".json")) else "#9DA5B4"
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




def whybox(text, order=None):
    """The "왜 이렇게 쓰나요?" line: bottom left on every deck, one sentence on what goes wrong without it."""
    at = rise(order) if order else ' data-build-in="rise"'
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:978px;max-width:1440px;height:60px;box-sizing:border-box;border-radius:12px;background:#FFFFFF;border:2px solid {JSC};display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 24px">'
            + p(f"font-size:24px;font-weight:900;color:{JSC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def pill(x, y, text, color, fs=24, attrs="", mono=True, tid=None):
    idt = f' id="{tid}"' if tid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;height:{fs * 1.7:.0f}px;padding:0 16px;border-radius:{fs:.0f}px;border:3px solid {color};background:#FFFFFF;font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;line-height:{fs * 1.7 - 6:.0f}px;color:{color};white-space:nowrap", text, idt + attrs)


TIMED = " 오른쪽 초록 칸의 초는 node main.js를 친 뒤 그 줄이 나온 때를 잰 값이에요. 터미널에는 나오지 않아요."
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
    out, col, bold = [], None, False
    hw = 1.2 if any(c in line for c in "│┌└├─") else 1.0
    for m in re.finditer(r"\x1b\[([0-9;]*)m|([^\x1b]+)", line):
        if m.group(2) is not None:
            st = (f"color:{col};" if col else "") + ("font-weight:700;" if bold else "")
            out.append(f'<span style="{st}">{hang(m.group(2), hw)}</span>' if st else hang(m.group(2), hw))
            continue
        for c in (m.group(1) or "0").split(";"):
            if c in ("0", "39"):
                col = None
            elif c == "1":
                bold = True
            elif c == "22":
                bold = False
                if col == T_DIM:
                    col = None
            elif c == "2":
                col = T_DIM
            elif c in ANSI:
                col = ANSI[c]
    return "".join(out)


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



# ---------- terminal (VS Code panel, zsh on a Mac) ----------
T_BG, T_BAR, T_INK, T_DIM = "#181818", "#1F1F1F", "#CCCCCC", "#8B8B8B"
ANSI = {"32": "#0DBC79", "33": "#E5E510", "90": T_DIM, "31": "#F14C4C", "36": "#11A8CD", "34": "#3B8EEA", "94": "#3B8EEA", "37": "#CCCCCC", "35": "#D670D6"}
T_TAB = 46
V18, V22, V26 = SLATE, GR, BL          # the three Node versions, same colors on every slide
NVM, PKG, NM, NPM = TEAL, OR, PUR, MAG  # nvm, package.json, node_modules, npm commands


def out(name):
    """The lines a terminal shows after running step `name` (tools/demo.py)."""
    return screen(RAW[name]["out"])


def fold_at(lines, keep=0):
    """Node's gray `at` lines (its own internals) are folded into one quiet line."""
    res, n = [], 0
    for l in lines:
        if _plain(l).startswith("    at "):
            n += 1
            if n <= keep:
                res.append(l)
            continue
        if n > keep:
            res.append(f"\x1b[90m    … Node 안쪽 기록 {n - keep}줄\x1b[39m")
        n = 0
        res.append(l)
    if n > keep:
        res.append(f"\x1b[90m    … Node 안쪽 기록 {n - keep}줄\x1b[39m")
    return res


def drop_log(lines):
    """npm's last error line points to a debug log file with a time stamp; it is kept but shortened."""
    return [re.sub(r"(_logs/)\S+(-debug-0\.log)", r"\1…\2", l) for l in lines]


class Sh:
    """A drawn VS Code terminal. blocks = [(folder, command or None, [lines]), ...]. Each block is a prompt line
    `folder % command` and its output. ly(b, j) is the top of output line j of block b (j=-1: the prompt line)."""
    def __init__(self, left, top, w, blocks, fs=24, tid=None, attrs="", block_attrs=None, prompt=None, gap=8, h=None, lh=1.5, tabs=True):
        self.left, self.top, self.w, self.fs, self.lh = left, top, w, fs, fs * lh
        self.tid, self.attrs, self.battrs, self.prompt = tid, attrs, block_attrs or {}, prompt
        avail = w - 48
        self.blocks = [(d, c, [wl for l in ls for wl in wrap_ansi(l, avail, fs)]) for d, c, ls in blocks]
        self.bar = T_TAB if tabs else 0
        y = top + self.bar + 14
        self.ys = []
        for d, c, ls in self.blocks:
            y0 = y
            if c is not None:
                y += self.lh
            self.ys.append((y0, y, len(ls)))
            y += len(ls) * self.lh + gap
        self.end_y = y
        self.h = h or int(y - top + (self.lh + 10 if prompt else 6))

    def ly(self, b, j=0):
        y0, y1, n = self.ys[b]
        return y0 if j == -1 else y1 + j * self.lh

    def cy(self, b, j=0):
        return self.ly(b, j) + self.lh / 2

    def x(self, prefix=""):
        return self.left + 24 + ttw(prefix, self.fs)

    def mark(self, order, b, j, prefix, word, color=RED, pad=4):
        """A pen box hugging `word`, which starts after `prefix` on line j of block b (j=-1: the command)."""
        x1 = self.x(prefix)
        return box(order, x1 - pad, self.ly(b, j) + 2, ttw(word, self.fs) + 2 * pad, self.lh - 4, color, 4, 8)

    def under(self, order, b, j, prefix, word, color=OR, width=5):
        x1 = self.x(prefix)
        return underline(order, x1, x1 + ttw(word, self.fs), self.ly(b, j) + self.lh - 3, color, width)

    def find(self, b, text):
        return next(j for j, l in enumerate(self.blocks[b][2]) if text in _plain(l))

    def band(self, b, j=0, n=1):
        return (self.left + 10, self.ly(b, j), self.w - 20, n * self.lh)

    def line(self, txt):
        return p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{self.lh:.1f}px;white-space:pre;color:{T_INK}", txt)

    def pr(self, folder, cmd):
        c = f'&#160;<span style="color:#FFFFFF;font-weight:700">{e(cmd)}</span>' if cmd else '&#160;<span style="display:inline-block;width:0.6em;height:1.1em;vertical-align:-0.2em;background:#CCCCCC"></span>'
        return self.line(f'<span style="color:#7FB2F0">{e(folder)}</span> <span style="color:{T_INK}">%</span>' + c)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        body = []
        if self.bar:
            tabs = "".join(p(f"font-family:{SANS};font-size:16px;letter-spacing:0.5px;line-height:{T_TAB - 2}px;color:{'#E7E7E7' if t == 'TERMINAL' else '#9D9D9D'};border-bottom:{'2px solid #E7E7E7' if t == 'TERMINAL' else '2px solid transparent'};white-space:nowrap", t)
                           for t in (("PROBLEMS", "OUTPUT", "DEBUG CONSOLE", "TERMINAL", "PORTS") if self.w >= 760 else ("OUTPUT", "TERMINAL")))
            body.append(f'<div style="height:{T_TAB}px;background:{T_BAR};border-bottom:1px solid #2B2B2B;display:flex;flex-direction:row;align-items:flex-end;gap:24px;padding:0 22px">{tabs}'
                        + p(f"margin-left:auto;align-self:center;font-family:{SANS};font-size:16px;color:#9D9D9D", "zsh") + '</div>')
        for b, (d, c, ls) in enumerate(self.blocks):
            y0, y1, n = self.ys[b]
            inner = (self.pr(d, c) if c is not None else "") + "".join(self.line(ansi_html(l) if _plain(l) else "&#160;") for l in ls)
            body.append(f'<div{self.battrs.get(b, "")} style="position:absolute;left:24px;top:{y0 - self.top:.0f}px">{inner}</div>')
        if self.prompt:
            body.append(f'<div style="position:absolute;left:24px;top:{self.end_y - self.top:.0f}px">' + self.pr(self.prompt, None) + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{T_BG};border-radius:14px;overflow:hidden;box-shadow:0 18px 40px rgba(29,35,48,0.12)">'
                + "".join(body) + '</div>')


def drawer(x, y, w, h, ver, npmv, color, attrs="", tid=None, active=False, fs=30):
    """One installed Node version as a drawer under ~/.nvm/versions/node/."""
    idt = f' id="{tid}"' if tid else ""
    bg = color if active else "#FFFFFF"
    fg = "#FFFFFF" if active else color
    sub = "#E8F0FF" if active else GRAY
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;border:4px solid {color};background:{bg};display:flex;flex-direction:column;justify-content:center;padding:0 20px;gap:6px">'
            + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap", ver)
            + p(f"font-family:{MONO};font-size:{fs * 0.72:.0f}px;color:{sub};white-space:nowrap", f"node · npm {npmv}") + '</div>')


def fileline(x, y, name, color, sub=None, attrs="", fs=30, icon=None, tid=None):
    idt = f' id="{tid}"' if tid else ""
    s = f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;display:flex;flex-direction:row;align-items:baseline;gap:20px;white-space:nowrap">' + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color}", e(name))
    if sub:
        s += p(f"font-size:{fs * 0.8:.0f}px;color:{GRAY}", e(sub))
    return s + '</div>'


H = "~"
PR = "npm-practice"
REAL = " 터미널 줄은 이 명령을 실제 터미널(nvm 0.41.0, Node.js v18.20.8, v22.23.5, v26.14.0)에서 친 출력 그대로이고, 터미널 창은 그 출력으로 그린 그림이에요."
LINUX = " 출력은 리눅스에서 만들어서 받는 파일 이름이 linux-x64예요. Mac에서는 darwin-arm64처럼 나와요."
FOLD = " 오류 아래의 회색 at 줄(Node 안쪽 기록)은 한 줄로 줄였어요."
LOG = " npm 오류 맨 아래의 로그 파일 이름은 실행한 시각이 들어가서 …로 줄였어요."

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2C94C;letter-spacing:2px">풀스택 AI/AX 엔지니어 · React 1강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">Node.js와<br>npm 설치</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">React 프로젝트를 만들기 전에<br>Node 버전과 패키지를 다루는 법을 배워요</p>']
CX = 1120
cov.append(p(f"position:absolute;left:{CX}px;top:236px;font-family:{MONO};font-size:26px;color:#8B93A5", "~/.nvm/versions/node/", rise(2)))
for k, (v, c) in enumerate([("v18.20.8", "#9FB0C8"), ("v22.23.5", "#6FD49A"), ("v26.14.0", "#8FB4F5")]):
    y = 296 + k * 120
    cov.append(f'<div{rise(2)}{DELAY(k * 110)} style="position:absolute;left:{CX}px;top:{y}px;width:420px;height:96px;box-sizing:border-box;border-radius:14px;background:#2B3242;border:3px solid {c};display:flex;align-items:center;padding:0 28px">'
               + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{c}", v) + '</div>')
cov.append(p(f"position:absolute;left:{CX + 470}px;top:{296 + 240 + 26}px;font-family:{MONO};font-size:34px;font-weight:700;color:#8FB4F5;white-space:nowrap", "← node", rise(3)))
cov.append(p(f"position:absolute;left:{CX}px;top:690px;font-family:{MONO};font-size:30px;font-weight:700;color:#7FD4C9", "nvm use 26", rise(3)))
cov.append(p(f"position:absolute;left:{CX}px;top:760px;font-family:{MONO};font-size:30px;font-weight:700;color:#E0A24A", "npm install dayjs", rise(4)))
cov.append(shine(5, "cov-h1"))
W("cover", cov, "Node 버전을 골라 쓰는 nvm과 패키지를 받는 npm을 배워요. 다음 시간부터 React 프로젝트를 만들어요. React 프로젝트는 정해진 Node 버전 이상에서만 만들어지고, 필요한 코드를 npm으로 받아 와요. 그 두 가지를 오늘 먼저 손에 익혀요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. 버전이 하나뿐이면"
o = [sec("why-vite")] + head(P1, "Node 18에서 React 프로젝트를 만들면 시작도 못 하고 멈춰요")
VL = out("vite18")[1:]
VL = VL[:4] + ["\x1b[90mimport e,{closeSync as t,openSync as n, … (한 줄로 압축된 코드, 줄임)\x1b[39m"] + VL[6:]
VL = drop_log(fold_at(VL))
sh = Sh(96, 196, 1260, [(H, "node -v", out("v18")), ("vite-test", "npm create vite@latest my-cafe -- --template react-ts", VL)], fs=22)
o.append(sh.html())
o.append(sh.mark(1, 0, 0, "", "v18.20.8", V18))
o.append(sh.mark(2, 1, sh.find(1, "SyntaxError"), "", "SyntaxError: The requested module 'node:util' does not provide an export named 'styleText'", RED))
CXR = 1400
o.append(p(f"position:absolute;left:{CXR}px;top:206px;font-size:26px;font-weight:700;color:{GRAY}", "create-vite 9.4.0이 바라는 Node", rise(3)))
o.append(f'<div{rise(3)} style="position:absolute;left:{CXR}px;top:256px;width:424px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {V22};padding:24px 24px">'
         + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{V22};white-space:nowrap", "^20.19.0 || >=22.12.0")
         + p(f"margin-top:10px;font-size:24px;line-height:1.45;color:{INK};word-break:keep-all", "20.19 이상(20번대) 또는 22.12 이상") + '</div>')
o.append(p(f"position:absolute;left:{CXR}px;top:480px;width:424px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", f'지금 컴퓨터는 <b style="color:{V18}">18.20.8</b>이라 모자라요. 새 Node에만 있는 기능을 찾다가 멈췄어요.', rise(4)))
o.append(caption("그런데 18에 맞춰 만든 옛 프로젝트도 같은 컴퓨터에서 계속 돌려야 한다면요?", 960, 5))
W("why-vite", o, "다음 시간에 칠 명령을 Node 18이 깔린 컴퓨터에서 먼저 쳐 봤어요. npm create vite는 React 프로젝트를 만들어 주는 명령이에요. 그런데 시작하자마자 SyntaxError가 나고 멈춰요. 오류 문장은 node:util이라는 Node 안의 도구에 styleText라는 기능이 없다는 뜻이에요. Vite를 만드는 프로그램 create-vite 9.4.0은 Node 20.19 이상이나 22.12 이상을 바라요. 18에는 그 기능이 아직 없어서 멈췄어요. 새 도구는 새 Node를 바라고, 옛 프로젝트는 옛 Node에 맞춰져 있어요. 한 컴퓨터에서 둘 다 해야 할 때 어떻게 하는지가 오늘 이야기예요." + REAL + " 한 줄로 압축된 create-vite 코드 줄은 너무 길어서 앞부분만 남겼어요." + FOLD + LOG + " 오른쪽 칸의 숫자는 npm 저장소에 올라 있는 create-vite 9.4.0의 package.json에 적힌 값이에요.", ("p1", "버전이 하나뿐이면"))

o = [sec("why-one")] + head(P1, "Node가 하나뿐이면 프로젝트를 바꿀 때마다 지우고 다시 깔아야 해요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:220px;width:560px;height:440px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:3px solid {LINE};padding:36px">'
         + p(f"font-size:30px;font-weight:700;color:{INK}", "내 컴퓨터")
         + p(f"margin-top:8px;font-size:24px;color:{GRAY}", "자바스크립트 1강에서 brew, winget으로 깐 Node") + '</div>')
o.append(f'<div id="slot"{rise(1)} style="position:absolute;left:150px;top:380px;width:452px;height:120px;box-sizing:border-box;border-radius:16px;border:4px dashed {GRAY};display:flex;align-items:center;justify-content:center">'
         + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:{V18}", "Node 18") + '</div>')
o.append(p(f"position:absolute;left:150px;top:540px;width:452px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "자리가 하나라 한 번에 한 버전만 있어요", rise(1)))
for k, (title, need, ok, col) in enumerate([("옛 카페 주문 프로젝트", "Node 18에 맞춰 만듦", True, V18), ("새 React 프로젝트 (2강)", "Node 20.19 이상이 필요", False, V26)]):
    y = 230 + k * 260
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:760px;top:{y}px;width:560px;height:200px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:3px solid {col};padding:30px 34px;display:flex;flex-direction:column;gap:12px">'
             + p(f"font-size:32px;font-weight:700;color:{INK}", title) + p(f"font-family:{SANS};font-size:26px;color:{col};font-weight:700", need)
             + p(f"font-size:26px;color:{GR if ok else RED};font-weight:700", "지금 Node로 돌아가요" if ok else "지금 Node로는 멈춰요") + '</div>')
    o.append(arrow(612, 440, 748, y + 100, GR if ok else RED, 2 + k, 4, 16))
LOOP = [("18 지우기", RED), ("26 깔기", V26), ("옛 프로젝트를 고치려면 26 지우고 18 다시 깔기", RED)]
for k, (t_, c_) in enumerate(LOOP):
    y = 250 + k * 150
    o.append(f'<div{rise(4)}{DELAY(k * 120)} style="position:absolute;left:1420px;top:{y}px;width:404px;display:flex;flex-direction:row;align-items:center;gap:20px">'
             + num(k + 1, c_, 36) + p(f"font-size:28px;font-weight:700;line-height:1.35;color:{INK};word-break:keep-all", t_) + '</div>')
o.append(p(f"position:absolute;left:1420px;top:700px;width:404px;font-size:26px;line-height:1.5;color:{RED};font-weight:700;word-break:keep-all", "프로젝트를 오갈 때마다 1~3을 되풀이해요", rise(5)))
o.append(caption("버전 여러 개를 나란히 깔아 두고, 프로젝트마다 골라 쓰는 도구가 nvm이에요.", 900, 6))
W("why-one", o, "자바스크립트 1강에서 brew나 winget으로 Node를 깔았어요. 이렇게 깔면 컴퓨터에 Node가 한 버전만 있어요. 옛 카페 주문 프로젝트가 Node 18에 맞춰 만들어졌다면 지금 컴퓨터로 잘 돌아가요. 그런데 다음 시간에 만들 React 프로젝트는 20.19 이상이 필요해요. 18을 지우고 26을 깔면 이번엔 옛 프로젝트가 걱정이에요. 프로젝트를 오갈 때마다 지우고 다시 깔 수는 없어요. 그래서 Node를 버전별로 여러 개 깔아 두고 골라 쓰는 도구를 써요. 그게 nvm, Node Version Manager예요.")

o = [sec("big")] + head(P1, "nvm은 Node 버전을 고르고, npm은 필요한 코드를 받아 와요")
o.append(p(f"position:absolute;left:96px;top:210px;font-size:34px;font-weight:900;color:{NVM}", "nvm", rise(1)))
o.append(p(f"position:absolute;left:200px;top:218px;font-size:26px;color:{SUB}", "Node 버전 고르기 · 컴퓨터에 하나", rise(1)))
o.append(p(f"position:absolute;left:96px;top:286px;font-family:{MONO};font-size:24px;color:{GRAY}", "~/.nvm/versions/node/", rise(1)))
for k, (v, n_, c) in enumerate([("v18.20.8", "10.8.2", V18), ("v22.23.5", "10.9.9", V22), ("v26.14.0", "11.21.3", V26)]):
    o.append(drawer(96 + k * 300, 336, 270, 120, v, n_, c, rise(1) + DELAY(k * 90), active=(k == 2), fs=28))
o.append(arrow(696 + 135, 560, 696 + 135, 470, V26, 2, 5, 18))
o.append(p(f"position:absolute;left:{696 + 135 - 200}px;top:572px;width:400px;text-align:center;font-family:{MONO};font-size:30px;font-weight:700;color:{V26}", "nvm use 26", rise(2)))
o.append(p(f"position:absolute;left:456px;top:626px;width:520px;text-align:right;font-size:24px;color:{SUB}", "터미널의 node가 26 서랍을 가리켜요", rise(2)))
o.append(f'<div{rise(3)} style="position:absolute;left:1000px;top:200px;width:4px;height:700px;background:{LINE}"></div>')
o.append(p(f"position:absolute;left:1060px;top:210px;font-size:34px;font-weight:900;color:{NPM}", "npm", rise(3)))
o.append(p(f"position:absolute;left:1160px;top:218px;font-size:26px;color:{SUB}", "패키지 받기 · 프로젝트마다", rise(3)))
o.append(f'<div{rise(3)} style="position:absolute;left:1060px;top:290px;width:764px;height:96px;box-sizing:border-box;border-radius:48px;background:#FFFFFF;border:3px solid {NPM};display:flex;align-items:center;justify-content:center;gap:16px">'
         + f'<x-icon name="Cloud" style="width:40px;height:40px;color:{NPM}"></x-icon>' + p(f"font-size:28px;font-weight:700;color:{NPM}", "npm 저장소 · registry.npmjs.org") + '</div>')
o.append(f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path id="dl" d="M1442,392 L1442,520" fill="none" stroke="{NPM}" stroke-width="5" stroke-dasharray="10 9"{fade(4)}/></svg>')
o.append(f'<div{PATH(4, "dl")} style="position:absolute;left:1430px;top:508px;width:24px;height:24px;border-radius:50%;background:{NPM}"></div>')
o.append(p(f"position:absolute;left:1470px;top:430px;font-family:{MONO};font-size:28px;font-weight:700;color:{NPM}", "npm install dayjs", rise(4)))
o.append(f'<div{rise(5)} style="position:absolute;left:1060px;top:540px;width:764px;height:340px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:3px solid {LINE};padding:28px 34px">'
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", "npm-practice/") + '</div>')
for k, (n_, c, sub) in enumerate([("package.json", PKG, "필요한 패키지 목록"), ("package-lock.json", PKG, "받은 정확한 버전"), ("node_modules/", NM, "받은 코드")]):
    o.append(fileline(1120, 612 + k * 80, n_, c, sub, rise(5) + DELAY(k * 90), 28))
o.append(caption("nvm은 컴퓨터에 한 번 깔고, npm은 프로젝트 폴더마다 써요.", 960, 6))
W("big", o, "오늘 배우는 두 도구를 그림 한 장으로 봐요. 왼쪽 nvm은 컴퓨터에 하나 깔아요. 홈 폴더 안의 .nvm 폴더에 Node를 버전별 서랍으로 나눠 넣어 두고, nvm use로 지금 쓸 서랍을 골라요. 그러면 터미널에서 node를 칠 때 그 서랍의 Node가 실행돼요. npm은 Node를 깔면 같이 와요. 그래서 서랍마다 npm 버전도 달라요. 오른쪽 npm은 프로젝트마다 써요. npm 저장소에 다른 사람들이 올려 둔 코드 묶음을 패키지라고 불러요. npm install로 받으면 프로젝트 폴더의 node_modules에 코드가 들어오고, package.json에 무엇을 받았는지 적혀요." + " 서랍 아래의 npm 버전은 nvm install 출력에 나온 값이에요.")

# =====================================================================================================================
# Part 2: nvm
# =====================================================================================================================
P2 = "2. nvm으로 Node 버전 고르기"
CURL = "curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash"
o = [sec("nvm-install")] + head(P2, "nvm을 설치하고 터미널을 새로 열면 nvm 명령이 생겨요")


def cmdcard(x, y, w, label, cmd, color, attrs="", fs=26):
    cmds = [cmd] if isinstance(cmd, str) else cmd
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {color};padding:18px 24px">'
            + p(f"font-size:22px;font-weight:700;color:{color}", label)
            + "".join(p(f"margin-top:8px;font-family:{MONO};font-size:{fs}px;line-height:1.45;color:{INK};word-break:break-all", e(c)) for c in cmds) + '</div>')


o.append(p(f"position:absolute;left:96px;top:206px;font-size:34px;font-weight:900;color:{INK}", "Mac", rise(1)))
o.append(cmdcard(96, 262, 860, "1. 터미널에 두 줄 치기 (둘째 줄이 nvm 공식 설치 명령)", ["touch ~/.zshrc", CURL], NVM, rise(1)))
o.append(p(f"position:absolute;left:96px;top:470px;width:860px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "2. 설치가 ~/.zshrc 맨 아래에 nvm을 불러오는 줄을 더해요. 터미널을 닫고 새로 열어요.", rise(2)))
ZR = ["export NVM_DIR=\"$HOME/.nvm\"", "[ -s \"$NVM_DIR/nvm.sh\" ] && \\. \"$NVM_DIR/nvm.sh\"  # This loads nvm", "[ -s \"$NVM_DIR/bash_completion\" ] && \\. \"$NVM_DIR/bash_completion\"  # This loads nvm bash_completion"]
sh = Sh(96, 590, 860, [(H, "nvm -v", out("nvmv"))], fs=26, attrs=rise(3), prompt=H)
o.append(sh.html())
o.append(tag(96, sh.top + sh.h + 36, "3. 버전 번호가 나오면 끝", NVM, 3, 26, lead=False))
o.append(f'<div{rise(4)} style="position:absolute;left:1060px;top:200px;width:4px;height:740px;background:{LINE}"></div>')
o.append(p(f"position:absolute;left:1120px;top:206px;font-size:34px;font-weight:900;color:{INK}", "Windows", rise(4)))
o.append(p(f"position:absolute;left:1120px;top:262px;width:704px;font-size:24px;line-height:1.5;color:{SUB};word-break:keep-all", "Windows는 이름이 같은 다른 프로그램 nvm-windows를 써요.", rise(4)))
o.append(cmdcard(1120, 330, 704, "1. 자바스크립트 1강에서 깐 Node 먼저 지우기", "winget uninstall OpenJS.NodeJS.LTS", RED, rise(4), 22))
o.append(cmdcard(1120, 480, 704, "2. nvm-windows 설치", "winget install nvm-windows", NVM, rise(5), 22))
o.append(p(f"position:absolute;left:1120px;top:640px;width:704px;font-size:26px;line-height:1.5;color:{INK};word-break:keep-all", "3. Git Bash를 닫고 새로 열어 nvm env를 쳐요. Version 줄에 2로 시작하는 번호가 보이면 끝이에요.", rise(6)))
o.append(whybox("Node를 지우고 다시 깔지 않고, 버전 여러 개를 나란히 둘 수 있어요."))
W("nvm-install", o, "nvm을 설치해요. Mac은 두 줄을 쳐요. 첫 줄 touch ~/.zshrc는 터미널이 켜질 때 읽는 설정 파일을 준비해요. 새 Mac에는 이 파일이 없어요. 없는 채로 설치하면 Profile not found가 나오고, 터미널을 새로 열어도 nvm을 못 찾아요. 이미 있으면 내용은 그대로예요. 둘째 줄이 nvm 공식 설치 명령이에요. curl이 설치 스크립트를 받아 bash로 실행해요. 설치는 홈 폴더에 .nvm 폴더를 만들고, ~/.zshrc 맨 아래에 nvm을 불러오는 세 줄을 더해요. 그래서 터미널을 닫고 새로 열어야 nvm 명령이 생겨요. nvm -v를 쳐서 버전 번호가 나오면 끝이에요. Windows는 이름은 같지만 다른 사람이 만든 nvm-windows를 써요. 자바스크립트 1강에서 깐 Node.js가 남아 있으면 그 Node가 먼저 쓰일 수 있어서, 먼저 지우고 winget으로 설치해요. 설치한 뒤 Git Bash를 새로 열고 nvm env로 버전을 봐요. 관리자 권한으로 열지 않아도 돼요. 명령 모양이 조금 다른 곳은 이 파트 마지막 장에 표로 모았어요." + " 설치 명령은 2026-12-19에 nvm 공식 README에서 확인한 최신 v0.42.0이에요. nvm -v 줄은 nvm 0.42.0으로 실제로 친 결과이고, ~/.zshrc의 세 줄은 그 버전 설치 스크립트가 더하는 줄 그대로예요. 다른 장의 nvm 출력은 0.41.0으로 찍었고, 0.42.0에서 같은 명령을 다시 쳐서 버전 숫자 말고는 같은 줄이 나오는 것을 확인했어요. Windows 칸은 nvm-windows 안내대로 적은 명령이고, 이 덱을 만들 때 실행해 보지는 않았어요. Mac은 brew로도 nvm을 깔 수 있지만 nvm은 brew 설치를 공식으로 지원하지 않아서 공식 명령을 써요.", ("p2", "nvm으로 Node 버전 고르기"))

o = [sec("nvm-install-node")] + head(P2, "nvm install 버전으로 Node를 받아요. --lts는 오래 고쳐 주는 최신 버전이에요")
BAR = lambda ls: [("#" * 73 + " 100.0%") if l.startswith("####") else l for l in ls]
sh = Sh(96, 196, 1240, [(H, "nvm install 22", BAR(out("install-22"))), (H, "nvm install --lts", BAR(out("install-lts")))], fs=22, prompt=H)
o.append(sh.html())
TX = 1376
for b, j, txt, col, od in [(0, 0, "22라고만 쓰면 22번대 최신", V22, 1), (0, sh.find(0, "Downloading https"), "nodejs.org에서 받아요", GRAY, 1),
                           (1, 0, "LTS = Long Term Support", NVM, 3), (1, 1, "지금 LTS는 26번대, 수업 기준이에요", V26, 3), (1, 6, "지금 쓰는 Node와 함께 온 npm", V26, 4)]:
    o.append(tag(TX, sh.cy(b, j), txt, col, od, 24))
o.append(sh.under(2, 0, 5, "Now using node ", "v22.23.5", V22))
o.append(sh.under(4, 1, 6, "Now using node ", "v26.14.0", V26))
o.append(caption("받을 때마다 '지금 쓰는 버전'이 방금 받은 버전으로 바뀌어요. 1파트의 18은 nvm install 18로 먼저 받아 뒀어요.", 960, 5))
W("nvm-install-node", o, "nvm install 뒤에 버전을 적으면 Node를 받아요. --lts는 LTS, Long Term Support의 줄임말이에요. 오래 고쳐 주는 버전 가운데 가장 새 버전을 받아요. 지금은 26번대가 LTS예요. 22처럼 큰 번호만 적으면 22번대 가운데 가장 새 버전을 받아요. 받고 나면 Now using 줄이 나오고, 지금 쓰는 Node가 방금 받은 버전으로 바뀌어요. 괄호 안의 npm은 그 Node와 함께 온 npm 버전이에요. 수업에서는 26을 기준으로 써요. 1파트의 Node 18도 nvm install 18로 먼저 받아 둔 상태예요." + REAL + LINUX + " 다운로드 막대는 마지막 모습만 남겼고, 터미널 폭 80칸일 때의 길이로 옮겼어요.")

o = [sec("nvm-ls")] + head(P2, "nvm ls로 깔아 둔 버전을 봐요. 화살표가 지금 쓰는 버전이에요")
LS = out("ls")
LSHOW = LS[:5] + [f"\x1b[90m… 버전 이름 목록 {len(LS) - 5}줄 (lts/argon, lts/jod 등)\x1b[39m"]
sh = Sh(96, 210, 1000, [(H, "nvm ls", LSHOW)], fs=30, prompt=H)
o.append(sh.html())
TX = 1150
for j, txt, col, od in [(2, "지금 쓰는 버전 (->)", V26, 1), (0, "깔아 둔 다른 버전", V18, 2), (3, "system: 자바스크립트 1강에서 brew, winget으로 깐 Node", GRAY, 3), (4, "default: 새 터미널을 열면 쓰는 버전", NVM, 4)]:
    o.append(tag(TX, sh.cy(0, j), txt, col, od, 26))
o.append(sh.mark(1, 0, 2, "", "->     v26.14.0", V26))
o.append(sh.mark(4, 0, 4, "", "default -> 18 (-> v18.20.8)", NVM))
o.append(caption("default가 처음 받은 18이에요. 새 터미널을 열면 18로 시작해요.", 960, 5))
W("nvm-ls", o, "nvm ls로 깔아 둔 버전을 한눈에 봐요. 맨 위 세 줄이 nvm으로 받은 Node예요. 화살표가 붙은 줄이 지금 이 터미널에서 쓰는 버전이에요. system은 nvm 말고 다른 방법으로 깐 Node예요. 자바스크립트 1강에서 brew나 winget으로 깐 Node가 있으면 여기에 보여요. default는 새 터미널을 열 때 쓰는 버전이에요. nvm으로 처음 받은 버전이 default가 돼요. 여기서는 1파트를 위해 18을 먼저 받아서 default가 18이에요. 그 아래 lts로 시작하는 줄들은 버전마다 붙은 이름 목록이라 오늘은 넘어가요." + REAL + f" 아래쪽 lts 이름 목록 {len(LS) - 5}줄은 한 줄로 줄였어요.")

o = [sec("nvm-use")] + head(P2, "nvm use로 버전을 바꾸면 node가 가리키는 서랍이 바뀌어요")
s1 = Sh(96, 196, 1060, [(H, "nvm use 22 && node -v && npm -v", out("use22")), (H, "which node", out("which22"))], fs=24, attrs=rise(1))
s2 = Sh(96, 196 + s1.h + 40, 1060, [(H, "nvm use 26 && node -v && npm -v", out("use26")), (H, "which node", out("which26"))], fs=24, attrs=rise(3))
o += [s1.html(), s2.html()]
o.append(s1.under(2, 1, 0, "/Users/haneul/.nvm/versions/node/", "v22.23.5", V22))
o.append(s2.under(4, 1, 0, "/Users/haneul/.nvm/versions/node/", "v26.14.0", V26))
DX = 1240
for k, (v, n_, c) in enumerate([("v18.20.8", "10.8.2", V18), ("v22.23.5", "10.9.9", V22), ("v26.14.0", "11.21.3", V26)]):
    o.append(drawer(DX, 210 + k * 170, 400, 130, v, n_, c, rise(1), fs=30))
o.append(p(f"position:absolute;left:{DX + 430}px;top:{210 + 170 + 44}px;font-family:{MONO};font-size:30px;font-weight:700;color:{V22};white-space:nowrap", "← node", rise(2)))
o.append(p(f"position:absolute;left:{DX + 430}px;top:{210 + 340 + 44}px;font-family:{MONO};font-size:30px;font-weight:700;color:{V26};white-space:nowrap", "← node", rise(4)))
o.append(caption("npm 버전도 같이 바뀌어요. npm은 Node 서랍 안에 같이 들어 있어요.", 960, 5))
W("nvm-use", o, "nvm use 뒤에 버전을 적으면 이 터미널에서 쓰는 Node가 바뀌어요. 22로 바꾸고 node -v를 치면 22.23.5, npm -v는 10.9.9예요. which node는 node 명령이 실제로 어느 파일인지 보여 줘요. 홈 폴더의 .nvm 안, v22.23.5 서랍의 node예요. 26으로 바꾸면 node -v도 npm -v도, which node가 가리키는 서랍도 바뀌어요. npm은 Node와 한 서랍에 들어 있어서 Node를 바꾸면 npm도 같이 바뀌어요. 두 명령 사이의 &&는 앞 명령이 성공하면 뒤 명령을 이어서 치라는 뜻이에요. 한 줄에 세 명령을 붙여 보여 주려고 썼어요." + REAL)

o = [sec("alias")] + head(P2, "새 터미널은 default 버전으로 시작해요. nvm alias default로 바꿔요")
W3 = 540
cols = [("새 터미널", [(H, "node -v", out("newtab0"))], V18, "default인 18로 시작"),
        ("기본 버전 바꾸기", [(H, "nvm alias default 26", out("alias"))], NVM, "default가 26으로"),
        ("다시 새 터미널", [(H, "node -v", out("newtab")), (H, "nvm current", out("current"))], V26, "이제 26으로 시작")]
for k, (t_, blocks, c, sub) in enumerate(cols):
    x = 96 + k * (W3 + 54)
    o.append(p(f"position:absolute;left:{x}px;top:230px;font-size:30px;font-weight:700;color:{INK}", f"{k + 1}. {t_}", rise(1 + k)))
    s_ = Sh(x, 290, W3, blocks, fs=24, attrs=rise(1 + k), prompt=H)
    o.append(s_.html())
    o.append(p(f"position:absolute;left:{x}px;top:{290 + s_.h + 24}px;width:{W3}px;font-size:28px;font-weight:700;color:{c}", sub, rise(1 + k)))
    if k < 2:
        o.append(arrow(x + W3 + 8, 390, x + W3 + 46, 390, GRAY, 2 + k, 4, 14))
o.append(note(96, 740, 1728, "nvm use는 지금 연 터미널에서만 바꿔요. 터미널을 새로 열 때마다 쓸 버전은 default로 정해요.", INK, 30, rise(4)))
W("alias", o, "nvm use로 바꾼 버전은 지금 연 터미널에만 적용돼요. 터미널을 닫고 새로 열면 default 버전으로 돌아가요. 처음 받은 18이 default라서 새 터미널에서 node -v를 치면 18이 나와요. nvm alias default 26으로 default를 26으로 바꿔요. 그다음 새 터미널을 열면 node -v가 26이에요. nvm current는 지금 쓰는 버전을 한 줄로 알려 줘요. VS Code의 터미널도 새로 열 때마다 default로 시작해요." + REAL)

o = [sec("nvmrc")] + head(P2, ".nvmrc에 버전을 적어 두면 그 폴더에서 nvm use만 쳐도 돼요")
ed = Ed(96, 200, 620, ["26"], fname=".nvmrc", fs=34, attrs=rise(1))
o.append(ed.html())
o.append(tag(96, ed.top + ed.h + 40, "프로젝트 폴더 맨 위에 두는 글자 파일", NVM, 1, 26, lead=False))
sh = Sh(780, 200, 1044, [(PR, "echo 26 > .nvmrc && cat .nvmrc && nvm use", out("nvmrc"))], fs=24, attrs=rise(2), prompt=PR)
o.append(sh.html())
o.append(sh.mark(3, 0, 1, "Found '/Users/haneul/npm-practice/", ".nvmrc", NVM))
o.append(sh.under(3, 0, 2, "Now using node ", "v26.14.0", V26))
o.append(note(780, sh.top + sh.h + 40, 1044, "echo 26 > .nvmrc는 .nvmrc 파일을 만들고 26을 적는 명령이에요. VS Code에서 새 파일로 만들어도 같아요.", SUB, 26, rise(3)))
o.append(note(96, 700, 1728, "Windows의 nvm-windows는 nvm use를 안 쳐도 이 폴더에서 .nvmrc의 버전을 써요. node -v로 확인해요.", INK, 28, rise(4)))
o.append(whybox("프로젝트마다 맞는 버전을 외우지 않고 폴더에 적어 둬요. 받은 사람도 같은 버전을 써요."))
W("nvmrc", o, "프로젝트 폴더 맨 위에 .nvmrc라는 파일을 만들고 버전 번호를 적어 둬요. 그 폴더에서 nvm use만 치면 nvm이 파일을 찾아 그 버전으로 바꿔 줘요. 터미널을 보면 Found 줄에서 .nvmrc를 찾았고, 그 안의 26으로 바꿨다고 나와요. 이 파일은 GitHub에도 같이 올려요. 프로젝트를 받은 친구도 같은 버전을 쓸 수 있어요. 파일 이름이 점으로 시작해서 Mac의 Finder에서는 숨겨져 보여요. VS Code 탐색기와 ls -a로는 보여요. Windows의 nvm-windows는 .nvmrc가 있는 폴더에서 적힌 버전을 저절로 써요. 그래서 nvm use 대신 node -v로 확인해요." + REAL + " 실행하기 전에는 22를 쓰고 있었어요.")

o = [sec("mac-win")] + head(P2, "Mac과 Windows는 하는 일이 같고 명령 몇 개만 달라요")
rows = [("설치", "공식 설치 명령 (curl … | bash)", "winget install nvm-windows"),
        ("받기", "nvm install 26", "nvm install 26"),
        ("LTS 받기", "nvm install --lts", "nvm install lts"),
        ("바꾸기", "nvm use 26", "nvm use 26"),
        ("목록", "nvm ls", "nvm ls"),
        ("지금 버전", "nvm current", "node -v"),
        ("기본 버전", "nvm alias default 26", "마지막에 nvm use 한 버전이 계속 남아요"),
        (".nvmrc", "nvm use", "그 폴더에서 저절로 맞춰져요")]
o.append(table(96, 200, 1728, ["할 일", "Mac (nvm)", "Windows (nvm-windows)"], [(e(a), e(b), e(c)) for a, b, c in rows], [280, 620, 828], fs=28, rowh=82, mono=[1, 2], attrs=STAGGER(1)))
W("mac-win", o, "Mac의 nvm과 Windows의 nvm-windows는 다른 프로그램이지만 하는 일은 같아요. 받기, 바꾸기, 목록 보기는 명령이 같아요. LTS는 Windows에서 빼기표 두 개 없이 lts라고 적어요. 지금 버전은 Windows에서 node -v로 봐요. Windows는 nvm use가 컴퓨터 전체의 Node를 바꿔서, 터미널을 새로 열어도 마지막에 고른 버전이 그대로 남아요. 그래서 default를 따로 정하지 않아요. .nvmrc가 있는 폴더에서는 Windows가 적힌 버전을 저절로 써요." + " Windows 칸은 2026-12-22에 본 nvm-windows 2.1.0 공식 문서에 적힌 명령이고, 직접 실행해 보지는 않았어요.")

# =====================================================================================================================
# Part 3: npm init
# =====================================================================================================================
P3 = "3. npm init과 package.json"
o = [sec("init")] + head(P3, "npm init은 질문에 답하면 package.json을 만들어 줘요")
IL = out("init")
k0 = next(i for i, l in enumerate(IL) if l.startswith("package name"))
k1 = next(i for i, l in enumerate(IL) if l.startswith("About to write"))
ILS = [f"\x1b[90m… 안내 글 {k0}줄\x1b[39m"] + IL[k0:k1] + ["\x1b[90m… 만들 package.json을 미리 보여 줘요\x1b[39m"] + [l for l in IL if l.startswith("Is this OK")]
sh = Sh(96, 196, 1000, [(PR, "npm init", ILS)], fs=26)
o.append(sh.html())
EXPL = {"package name": "프로젝트 이름 (괄호 안은 폴더 이름)", "version": "버전", "description": "설명, 직접 적었어요", "entry point": "처음 실행할 파일, main.js로", "test command": "테스트 명령, 비워 둬요",
        "git repository": "GitHub 주소, 비워 둬요", "keywords": "찾을 때 쓰는 낱말", "author": "만든 사람", "license": "쓰게 허락하는 조건", "type": "코드를 불러오는 방식, 기본값 그대로", "Is this OK": "Enter면 파일을 만들어요"}
for j, l in enumerate(sh.blocks[0][2]):
    key = next((k for k in EXPL if _plain(l).startswith(k)), None)
    if key:
        o.append(tag(1130, sh.cy(0, j), EXPL[key], PKG if key in ("description", "entry point", "author") else SUB, 1, 24, attrs=DELAY(j * 50)))
o.append(sh.mark(2, 0, 1, "package name: ", "(npm-practice)", NPM))
o.append(sh.mark(2, 0, 9, "license: ", "(ISC)", NPM))
o.append(caption("괄호 안은 기본값이에요. 아무것도 안 치고 Enter를 누르면 그 값이 들어가요.", 960, 3))
W("init", o, "프로젝트 폴더를 만들고 그 안에서 npm init을 쳐요. 질문이 하나씩 나와요. 괄호 안에 적힌 값은 기본값이에요. 아무것도 안 치고 Enter만 누르면 그 값이 들어가요. package name은 프로젝트 이름이고 기본값은 폴더 이름이에요. description에는 우리 카페 연습 프로젝트라고 적었어요. entry point는 처음 실행할 파일이에요. 자바스크립트 1강부터 main.js를 써 왔으니 main.js로 적었어요. test command, git repository, keywords는 비워 둬도 돼요. author에는 내 이름을, license는 기본값 ISC 그대로 둬요. npm 11부터는 type 질문이 하나 더 나와요. 코드를 불러오는 방식을 정하는 칸인데, 자바스크립트 7강에서 쓴 require 방식인 기본값 commonjs 그대로 Enter를 눌러요. 마지막에 만들 파일 내용을 보여 주고 Is this OK라고 물어요. Enter를 누르면 package.json이 생겨요." + REAL + f" 맨 위 안내 글 {k0}줄과 미리 보여 주는 package.json은 한 줄로 줄였어요. 그 내용은 다음 장에 있어요.", ("p3", "npm init과 package.json"))

o = [sec("pkg-json")] + head(P3, "package.json에는 프로젝트 이름, 실행할 파일, 실행 명령이 적혀요")
PJ = [_plain(l) for l in out("cat-pkg0")]
ed = Ed(96, 196, 1160, PJ, fname="package.json", fs=28)
o.append(ed.html())
TX = 1300
for i, txt, col, od in [(1, "이름: 소문자, 띄어쓰기 없이", PKG, 1), (2, "버전", SUB, 1), (4, "쓰게 허락하는 조건", SUB, 1), (5, "만든 사람", SUB, 1),
                        (6, "require 방식 (기본값)", SUB, 1), (7, "처음 실행할 파일", PKG, 2), (8, "scripts: 줄여 부를 명령 (4파트)", NPM, 3)]:
    o.append(tag(TX, ed.cy(i), txt, col, od, 26))
o.append(ed.ringw(3, 8, '  ', '"scripts"', NPM))
o.append(caption("자바스크립트 7강에서 배운 JSON 모양이에요. 키는 큰따옴표, 줄 끝에 쉼표예요.", 960, 4))
W("pkg-json", o, "npm init이 만든 package.json을 VS Code에서 열어요. 자바스크립트 7강에서 배운 JSON 모양이에요. name은 프로젝트 이름이에요. 소문자로, 띄어쓰기 없이 적어요. main은 처음 실행할 파일이고, scripts에는 줄여 부를 명령을 적어요. 지금 있는 test는 npm init이 넣어 둔 예시예요. 4파트에서 start를 직접 더해요. 이 파일은 프로젝트를 소개하는 정보 파일이에요. 다른 사람이 프로젝트를 받으면 이 파일부터 읽어요." + " 파일 내용은 npm init이 실제로 만든 package.json 그대로예요.")

o = [sec("init-y")] + head(P3, "npm init -y는 묻지 않고 기본값으로 바로 만들어요")
sh = Sh(96, 196, 1100, [("quick-init", "npm init -y", out("init-y"))], fs=26, prompt="quick-init")
o.append(sh.html())
o.append(sh.mark(1, 0, -1, "quick-init % npm init ", "-y", NPM))
j_main = sh.find(0, '"main"')
o.append(sh.under(2, 0, j_main, '  "main": ', '"index.js"', OR))
o.append(sh.under(2, 0, sh.find(0, '"description"'), '  "description": ', '""', OR))
o.append(tag(1230, sh.cy(0, -1), "-y = yes, 모든 질문에 Enter", NPM, 1, 26))
o.append(tag(1230, sh.cy(0, j_main), "기본값 그대로 index.js", OR, 2, 26))
o.append(note(1230, sh.ly(0, j_main) + 90, 594, "바꾸고 싶은 칸은 나중에 package.json을 열어 고쳐요.", INK, 28, rise(3)))
W("init-y", o, "질문에 하나씩 답하기 귀찮으면 npm init -y를 쳐요. y는 yes예요. 모든 질문에 Enter를 누른 것처럼 기본값으로 바로 만들어요. 그래서 description은 비어 있고, main은 기본값 index.js예요. 우리 파일은 main.js라서 바꾸고 싶으면 package.json을 열어 고치면 돼요. 연습할 때는 -y로 빨리 만들고, 나중에 필요한 칸만 고쳐도 괜찮아요." + REAL)

# =====================================================================================================================
# Part 4: install, require, scripts
# =====================================================================================================================
P4 = "4. 패키지 받고 실행하기"
o = [sec("install")] + head(P4, "npm install은 코드를 node_modules에 받고 package.json에 적어요")
sh = Sh(96, 196, 860, [(PR, "npm install dayjs", out("install")), (PR, "ls && ls node_modules", out("ls-after"))], fs=24, prompt=PR)
o.append(sh.html())
o.append(sh.under(1, 0, 1, "", "added 1 package", NPM))
PJ = [_plain(l) for l in out("cat-pkg1")]
ed = Ed(1000, 196, 824, PJ, fname="package.json", fs=20, attrs=rise(2))
o.append(ed.html())
o.append(tint(3, ed.left + ed.gut - 8, ed.ly(11), ed.w - ed.gut, 3 * ed.fs * ed.lh, PKG, 0.28))
o.append(tag(ed.left, ed.top + ed.h + 36, "dependencies: 이 프로젝트에 필요한 패키지 목록", PKG, 3, 26, lead=False))
o.append(tag(ed.left, ed.top + ed.h + 80, "^1.11.23: 1.11.23 이상, 1번대 안에서", SUB, 4, 24, lead=False, mono=False))
TY = sh.top + sh.h + 40
for k, (n_, c, sub) in enumerate([("node_modules/dayjs", NM, "받은 코드가 들어오는 폴더"), ("package-lock.json", PKG, "받은 정확한 버전 기록")]):
    o.append(fileline(96, TY + k * 60, n_, c, sub, rise(5) + DELAY(k * 90), 26))
o.append(whybox("날짜 계산처럼 남이 만들어 둔 코드를 직접 짜지 않고 받아 써요."))
W("install", o, "npm install 뒤에 패키지 이름을 적으면 npm 저장소에서 그 코드를 받아 와요. 오늘은 날짜 계산 패키지 dayjs를 받아요. added 1 package는 패키지 하나를 받았다는 뜻이에요. 폴더를 보면 node_modules와 package-lock.json이 새로 생겼어요. node_modules 안에 dayjs 폴더가 있어요. 받은 코드가 여기 들어와요. package.json에는 dependencies 칸이 생기고 dayjs와 버전이 적혀요. 이 프로젝트에 무엇이 필요한지 적어 두는 목록이에요. 버전 앞의 꺾쇠는 1번대 안에서 이 버전 이상이면 된다는 뜻이에요. package-lock.json에는 실제로 받은 정확한 버전이 적혀요. 개발할 때만 쓰는 도구는 npm install -D로 받아요. 그러면 devDependencies라는 칸에 따로 적혀요. 다음 시간 React 프로젝트에서 봐요. audited와 vulnerabilities 줄은 받은 패키지에 알려진 보안 문제가 있는지 검사한 결과예요. 0이면 문제가 없다는 뜻이에요." + REAL, ("p4", "패키지 받고 실행하기"))

o = [sec("require")] + head(P4, "받은 패키지는 자바스크립트 7강의 require로 불러 써요")
ML = open(os.path.join(HERE, "out", "main.js")).read().rstrip("\n").split("\n") if os.path.exists(os.path.join(HERE, "out", "main.js")) else []
ed = Ed(96, 196, 1280, ML, fname="main.js", fs=28)
o.append(ed.html())
o.append(ed.lsp(1, 0, bar=NM))
o.append(tag(ed.left + ed.w + 28, ed.cy(0), "node_modules/dayjs를 찾아 불러요", NM, 1, 26))
o.append(ed.lsp(2, 2, bar=PKG))
o.append(ed.lsp(3, 3, bar=PKG))
o.append(lspot_off(4))
o.append(tag(ed.left + ed.w + 28, ed.cy(3), "30일 뒤 날짜", PKG, 3, 26))
sh = Sh(96, ed.top + ed.h + 40, 1100, [(PR, "node main.js", out("run-main"))], fs=28, attrs=rise(4), prompt=PR)
o.append(sh.html())
o.append(note(1260, sh.top, 564, "31일까지 있는 12월을 넘겨 1월 6일이 나와요. 달력 계산을 직접 짜지 않았어요.", INK, 28, rise(5)))
W("require", o, "받은 dayjs를 main.js에서 써 봐요. 자바스크립트 7강에서 fs를 불러올 때 쓴 require를 그대로 써요. require에 패키지 이름을 적으면 Node가 node_modules 폴더에서 그 패키지를 찾아 불러와요. dayjs에 날짜를 넣고 add로 30일을 더하면, 12월은 31일까지라는 것까지 따져서 1월 6일을 줘요. format은 날짜를 원하는 모양의 글자로 바꿔요. 이런 달력 계산을 직접 짜려면 꽤 길어요. npm으로 받은 패키지 덕분에 세 줄이면 돼요." + REAL)

o = [sec("scripts")] + head(P4, "scripts에 명령을 적어 두면 npm start로 실행해요")
PJ = [_plain(l) for l in out("cat-pkg2")]
ed = Ed(96, 196, 940, PJ, fname="package.json", fs=23)
o.append(ed.html())
o.append(f'<span{MARK(1)} style="position:absolute;left:{ed.left + ed.gut - 8:.0f}px;top:{ed.ly(9):.0f}px;width:{ed.w - ed.gut:.0f}px;height:{ed.fs * ed.lh:.0f}px;border-radius:6px;background:rgba(162,59,114,0.28)"></span>')
o.append(tag(ed.left, ed.top + ed.h + 36, "직접 더한 줄: 이름 start, 명령 node main.js", NPM, 1, 26, lead=False))
sh = Sh(1080, 196, 744, [(PR, "npm start", out("npm-start"))], fs=24, attrs=rise(2), prompt=PR)
o.append(sh.html())
o.append(sh.mark(3, 0, 2, "> ", "node main.js", NPM))
o.append(tag(1080, sh.top + sh.h + 36, "npm이 scripts를 읽고 대신 친 명령", NPM, 3, 24, lead=False))
o.append(link(3, ed.left + ed.end(9) + 12, ed.cy(9), sh.x("> ") - 8, sh.cy(0, 2), NPM))
o.append(note(1080, sh.top + sh.h + 96, 744, "start 말고 다른 이름은 npm run 이름으로 쳐요. npm run start도 npm start와 같아요.", INK, 28, rise(4)))
o.append(whybox("긴 명령을 외우지 않고 이름으로 불러요. 이름은 프로젝트마다 달라서 npm run으로 먼저 봐요."))
W("scripts", o, "package.json의 scripts 칸에 명령을 이름 붙여 적어 둘 수 있어요. start라는 이름으로 node main.js를 적었어요. 쉼표를 빼먹지 않게 조심해요. 이제 터미널에서 npm start를 치면 npm이 scripts를 읽고 node main.js를 대신 쳐 줘요. 꺾쇠로 시작하는 두 줄이 npm이 보여 주는 안내예요. 첫 줄은 어느 프로젝트의 어떤 이름인지, 둘째 줄은 실제로 친 명령이에요. start는 자주 써서 npm start로 줄여 쳐요. 다른 이름은 npm run 뒤에 이름을 적어요. 다음 시간 React 프로젝트에서는 npm run dev를 쳐요. dev도 scripts에 적힌 이름이에요." + REAL)

o = [sec("npm-run")] + head(P4, "npm run만 치면 이 프로젝트의 scripts 목록이 나와요")
sh = Sh(96, 210, 1100, [(PR, "npm run", out("npm-run"))], fs=30, prompt=PR)
o.append(sh.html())
o.append(tag(1230, sh.cy(0, 1), "이름", NPM, 1, 28))
o.append(tag(1230, sh.cy(0, 2), "그 이름으로 칠 명령", SUB, 1, 28))
o.append(sh.mark(1, 0, 1, "  ", "start", NPM))
o.append(sh.mark(1, 0, 3, "  ", "test", NPM))
o.append(note(96, sh.top + sh.h + 50, 1728, "처음 받은 프로젝트는 npm run부터 쳐 보면 무엇을 실행할 수 있는지 알 수 있어요.", INK, 30, rise(2)))
W("npm-run", o, "npm run 뒤에 이름을 안 적으면 이 프로젝트에서 쓸 수 있는 scripts 목록을 보여 줘요. 이름이 한 줄, 그 아래에 그 이름으로 칠 명령이 한 줄이에요. 처음 받은 프로젝트에서 무엇을 칠지 모르겠으면 npm run부터 쳐 봐요. package.json을 열어 scripts 칸을 봐도 같아요." + REAL)

o = [sec("nm-restore")] + head(P4, "node_modules는 지워도 npm install 한 번이면 되살아나요")
NL = drop_log(fold_at(out("nomod")))
NL = [l for l in NL if _plain(l).strip() not in ("throw err;", "^")]
NL = [l for l in NL if not _plain(l).startswith("node:internal/modules/cjs/loader")]
NL = [l for l in NL if _plain(l) and not _plain(l).startswith(("  code:", "  requireStack:", "}", "Require stack:", "- /Users"))]
blocks = [(PR, "du -sh node_modules", out("du")), (PR, "rm -rf node_modules && ls", out("rm-nm")), (PR, "node main.js", NL),
          (PR, "npm install", [l for l in out("reinstall") if _plain(l)]), (PR, "npm start", out("start-again")[-2:])]
sh = Sh(96, 196, 1160, blocks, fs=22, block_attrs={1: rise(1), 2: rise(2), 3: rise(3), 4: rise(4)})
o.append(sh.html())
o.append(sh.mark(2, 2, sh.find(2, "Cannot find module"), "", "Error: Cannot find module 'dayjs'", RED))
TX = 1290
for b, txt, col, od in [(0, "패키지 하나에 2.1M", NM, None), (1, "node_modules를 지웠어요", RED, 1), (2, "받은 코드가 없어서 멈춰요", RED, 2), (3, "package.json을 읽고 다시 받아요", NPM, 3), (4, "다시 잘 돌아요", GR, 4)]:
    o.append(tag(TX, sh.cy(b, -1), txt, col, od, 26))
W("nm-restore", o, "node_modules 폴더를 일부러 지워 봐요. 패키지 하나만 받았는데도 2.1메가바이트예요. 지우고 node main.js를 치면 Cannot find module 'dayjs' 오류가 나요. 받은 코드가 없으니 require가 찾지 못한 거예요. 이제 패키지 이름 없이 npm install만 쳐요. npm이 package.json의 dependencies와 package-lock.json을 읽고 적힌 패키지를 다시 받아요. npm start가 다시 잘 돌아요. node_modules는 언제든 다시 만들 수 있는 폴더예요. 그래서 다음 장처럼 GitHub에 올리지 않아요." + REAL + " Cannot find module 오류는 첫 줄의 파일 위치, Require stack 줄, 맨 아래 code 칸을 빼고 오류 문장만 남겼고," + FOLD + " du는 폴더 크기를 보여 주는 명령이에요.")

o = [sec("gitignore")] + head(P4, "node_modules는 GitHub에 올리지 않아요. .gitignore에 적어 둬요")
ed = Ed(96, 200, 620, ["node_modules"], fname=".gitignore", fs=34, attrs=rise(1))
o.append(ed.html())
o.append(tag(96, ed.top + ed.h + 40, "git이 못 본 척할 파일과 폴더 이름", NVM, 1, 26, lead=False))
UP = [("main.js", "올려요", GR, "내가 쓴 코드"), ("package.json", "올려요", GR, "무엇이 필요한지"), ("package-lock.json", "올려요", GR, "정확히 어떤 버전인지"), (".nvmrc", "올려요", GR, "어떤 Node인지"),
      ("node_modules/", "안 올려요", RED, "npm install로 다시 생겨요")]
for k, (n_, a, c, sub) in enumerate(UP):
    y = 210 + k * 112
    o.append(f'<div{rise(2)}{DELAY(k * 80)} style="position:absolute;left:820px;top:{y}px;width:1004px;height:92px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             + p(f"width:360px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{NM if n_.startswith('node_') else (PKG if 'package' in n_ else INK)}", e(n_))
             + p(f"width:150px;flex:none;font-size:28px;font-weight:900;color:{c}", a) + p(f"font-size:26px;color:{SUB};word-break:keep-all", sub) + '</div>')
o.append(note(96, 820, 1728, "터미널과 Git 10강에서 uv의 .venv를 올리지 않은 것과 같아요. 받은 사람은 npm install로 만들어요.", INK, 30, rise(3)))
o.append(whybox("크고 언제든 다시 만들 수 있는 폴더라서, 올리면 저장소만 무거워져요."))
W("gitignore", o, "프로젝트를 GitHub에 올릴 때 node_modules는 올리지 않아요. 앞 장에서 본 것처럼 npm install로 언제든 다시 만들 수 있고, 패키지가 늘면 아주 커져요. 프로젝트 폴더 맨 위에 .gitignore 파일을 만들고 node_modules라고 한 줄 적어요. 그러면 git이 이 폴더를 못 본 척해서 git add에 들어가지 않아요. 내가 쓴 코드, package.json, package-lock.json, .nvmrc는 올려요. 받은 사람은 이 파일들로 같은 Node와 같은 패키지를 다시 만들어요. 터미널과 Git 10강에서 uv가 만든 .venv를 올리지 않은 것과 같은 이유예요. 다음 시간에 Vite로 만드는 React 프로젝트에는 .gitignore가 처음부터 들어 있어요.")

o = [sec("uv-compare")] + head(P4, "uv가 파이썬에서 한 일을 Node에서는 nvm과 npm이 나눠 해요")
rows = [("프로젝트 만들기", "uv init", "npm init"), ("목록 파일", "pyproject.toml", "package.json"), ("정확한 버전 기록", "uv.lock", "package-lock.json"),
        ("받은 코드가 사는 곳", ".venv", "node_modules"), ("패키지 넣기", "uv add 이름", "npm install 이름"), ("목록대로 다시 받기", "uv sync", "npm install"),
        ("실행", "uv run main.py", "npm start (scripts)"), ("언어 버전 적어 두기", ".python-version", ".nvmrc (nvm)"), ("GitHub에 안 올리는 것", ".venv", "node_modules")]
o.append(table(96, 196, 1728, ["할 일", "파이썬 uv (터미널과 Git 10강)", "Node npm (오늘)"], [(e(a), e(b), e(c)) for a, b, c in rows], [520, 560, 648], fs=28, rowh=76, mono=[1, 2], colors={2: NPM}, attrs=STAGGER(1)))
W("uv-compare", o, "터미널과 Git 10강에서 파이썬 프로젝트를 uv로 만들었어요. 오늘 배운 npm과 하는 일이 거의 같아요. uv init이 npm init, pyproject.toml이 package.json, uv.lock이 package-lock.json이에요. 받은 코드가 사는 곳은 .venv와 node_modules이고, 둘 다 GitHub에 올리지 않아요. uv add가 npm install 이름, 목록대로 다시 받는 uv sync가 이름 없는 npm install이에요. 언어 버전은 uv가 직접 고르지만, Node에서는 nvm이 맡고 .nvmrc에 적어요. 새 언어를 배울 때 이렇게 아는 도구와 짝을 맞춰 보면 빨리 익숙해져요.")

# =====================================================================================================================
# Part 5: errors
# =====================================================================================================================
P5 = "5. 자주 나는 오류"


def errslide(sid, title, blocks, mark, fixes, notes, section=None, fs=26, extra=None):
    o = [sec(sid)] + head(P5, title)
    sh = Sh(96, 196, 1728, blocks, fs=fs)
    o.append(sh.html())
    b, j, prefix, word = mark
    o.append(sh.mark(1, b, j, prefix, word, RED))
    y = sh.top + sh.h + 44
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:28px;font-weight:900;color:{GR}", "이렇게 고쳐요", rise(2)))
    for k, (cmd, txt) in enumerate(fixes):
        yy = y + 56 + k * 74
        o.append(f'<div{rise(2 + k)} style="position:absolute;left:96px;top:{yy}px;width:1728px;display:flex;flex-direction:row;align-items:center;gap:28px">'
                 + num(k + 1, GR, 34)
                 + (p(f"flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:nowrap", e(cmd)) if cmd else "")
                 + p(f"font-size:28px;line-height:1.4;color:{SUB};word-break:keep-all", e(txt)) + '</div>')
    if extra:
        o += extra
    W(sid, o, notes, section)


errslide("e-nonvm", "command not found: nvm은 터미널이 nvm을 아직 모른다는 뜻이에요",
         [(H, "nvm -v", ["zsh: command not found: nvm"])], (0, 0, "", "zsh: command not found: nvm"),
         [(None, "터미널을 닫고 새로 열어요. 설치 직후 열려 있던 터미널은 nvm을 몰라요."),
          ("tail -3 ~/.zshrc", "그래도 안 되면 설치가 더한 세 줄이 있는지 봐요."),
          ("touch ~/.zshrc", "세 줄이 없거나 설치할 때 Profile not found가 나왔으면 이걸 치고 다시 설치해요.")],
         "설치를 마쳤는데 nvm을 치면 command not found가 나와요. 터미널은 켜질 때 ~/.zshrc를 읽어서 nvm을 불러와요. 설치하기 전부터 열려 있던 터미널은 그 줄을 읽은 적이 없어서 nvm을 몰라요. 터미널을 닫고 새로 열면 대부분 해결돼요. VS Code 터미널도 휴지통 아이콘으로 닫고 새로 열어요. 그래도 안 되면 tail로 ~/.zshrc 마지막 세 줄을 봐서 설치가 더한 줄이 있는지 확인해요. 새 Mac에는 ~/.zshrc가 없어서, touch를 빼먹고 설치했다면 이 줄이 없고 tail은 No such file or directory라고 해요. 그때는 touch ~/.zshrc를 치고 설치 명령을 다시 쳐요. 그다음 터미널을 새로 열어요. Windows는 nvm-windows를 설치한 뒤 Git Bash를 새로 열어요." + " 이 줄은 nvm을 불러오지 않은 Mac의 zsh에서 실제로 친 결과예요. Git Bash에서는 같은 뜻으로 bash: nvm: command not found라고 나와요. 아래 세 줄은 nvm 0.42.0 설치 스크립트가 ~/.zshrc에 더하는 줄 그대로예요.", ("p5", "자주 나는 오류"),
         extra=[p("position:absolute;left:900px;top:396px;width:924px;text-align:right;font-size:24px;color:" + GRAY, "Git Bash에서는 bash: nvm: command not found로 나와요", rise(2)),
                p("position:absolute;left:96px;top:706px;font-size:26px;font-weight:700;color:" + GRAY, "tail -3 ~/.zshrc에 이 세 줄이 보이면 설치는 된 거예요", rise(4)),
                f'<div{rise(4)} style="position:absolute;left:96px;top:756px;width:1728px;box-sizing:border-box;border-radius:12px;background:{ED_BG};padding:20px 28px">'
                + "".join(p(f"font-family:{MONO};font-size:22px;line-height:1.6;color:#D4D4D4;white-space:pre", e(l)) for l in ZR) + '</div>'])

errslide("e-nopkg", "ENOENT는 package.json이 없는 폴더에서 쳤다는 뜻이에요",
         [(H, "npm start", drop_log(out("nopkg")))], (0, 4, "npm error enoent ", "Could not read package.json"),
         [("pwd", "지금 폴더를 봐요. 오류의 path 줄에도 찾던 위치가 나와요."), ("cd npm-practice", "package.json이 있는 프로젝트 폴더로 들어가서 다시 쳐요.")],
         "홈 폴더에서 npm start를 쳤어요. npm은 지금 폴더의 package.json에서 scripts를 읽는데, 홈 폴더에는 package.json이 없어요. ENOENT는 그런 파일이나 폴더가 없다는 뜻이에요. path 줄에 npm이 찾던 위치가 나와요. pwd로 지금 폴더를 보고 cd로 프로젝트 폴더에 들어가서 다시 쳐요. VS Code에서 프로젝트 폴더를 열고 터미널을 열면 처음부터 그 폴더에서 시작해요." + REAL + LOG, fs=24)

errslide("e-nodev", "Missing script는 scripts에 그 이름이 없다는 뜻이에요",
         [(PR, "npm run dev", drop_log(out("nodev")))], (0, 0, "npm error ", 'Missing script: "dev"'),
         [("npm run", "쓸 수 있는 이름을 봐요. 오류도 그렇게 하라고 알려 줘요."), (None, "필요하면 package.json의 scripts에 그 이름을 더해요.")],
         "npm run dev를 쳤는데 Missing script dev가 나왔어요. 이 프로젝트의 scripts에는 start와 test만 있고 dev가 없어요. 오류 아래 줄이 npm run으로 목록을 보라고 알려 줘요. 다음 시간 React 프로젝트에는 dev가 처음부터 들어 있어서 npm run dev가 돼요. 다른 프로젝트 폴더에서 친 것은 아닌지도 봐요." + REAL + LOG)

errslide("e-cap", "패키지 이름에 대문자나 띄어쓰기를 쓰면 다시 물어요",
         [("Cafe-Shop", "npm init", [l for l in out("init-cap") if l.startswith(("package name", "Sorry"))])], (0, 1, "", "Sorry, name can only contain URL-friendly characters and name can no longer contain capital letters."),
         [(None, "이름은 소문자로, 띄어쓰기 대신 빼기표(-)로 적어요. 예: cafe-shop"), (None, "괄호 안 기본값도 폴더 이름을 소문자로 바꾼 cafe-shop이에요. Enter만 쳐도 돼요.")],
         "package name에 Cafe Shop처럼 대문자와 띄어쓰기를 넣으면 Sorry로 시작하는 줄이 나오고 같은 질문을 다시 해요. 패키지 이름은 주소에 들어갈 수 있는 글자로, 소문자만 써요. 띄어쓰기 대신 빼기표를 써요. 폴더 이름이 Cafe-Shop이라도 npm이 괄호 안 기본값을 소문자 cafe-shop으로 바꿔서 보여 줘요. Enter만 눌러도 돼요." + REAL + " 안내 글은 빼고 질문 줄만 남겼어요. 다시 물을 때 Ctrl+C로 나왔어요.", fs=22)

errslide("e-404", "404 Not Found는 npm 저장소에 그 이름의 패키지가 없다는 뜻이에요",
         [(PR, "npm install dayjss", drop_log(out("typo")))], (0, 3, "npm error 404  The requested resource ", "'dayjss@*' could not be found"),
         [(None, "패키지 이름 철자를 봐요. dayjss가 아니라 dayjs예요."), (None, "npmjs.com에서 이름을 검색해 보고 그대로 복사해요.")],
         "패키지 이름을 dayjss로 잘못 쳤어요. npm 저장소에 그런 이름이 없어서 404 Not Found가 나요. 404는 Docker와 데이터베이스 3강에서 nginx가 없는 파일을 찾았을 때 본 번호와 같은 뜻이에요. 철자를 고쳐서 다시 쳐요. 이름이 헷갈리면 npmjs.com에서 검색해서 그대로 복사해요. 비슷한 이름의 엉뚱한 패키지를 받지 않게 철자를 꼭 확인해요." + REAL + LOG, fs=24)

# =====================================================================================================================
# Part 6: real cases
# =====================================================================================================================
P6 = "6. 실제 상황"
o = [sec("x-friend")] + head(P6, "친구 프로젝트를 받으면 nvm use, npm install, npm start 순서로 켜요")
blocks = [("friend-cafe", "ls -a", out("friend-ls")), ("friend-cafe", "nvm use", out("friend-use")), ("friend-cafe", "npm install", [l for l in out("friend-install") if _plain(l)]), ("friend-cafe", "npm start", out("friend-start"))]
sh = Sh(96, 196, 1160, blocks, fs=24, block_attrs={1: rise(1), 2: rise(2), 3: rise(3)}, prompt="friend-cafe")
o.append(sh.html())
o.append(sh.mark(4, 0, 0, ".  ..  .gitignore  ", ".nvmrc", NVM))
TX = 1290
for b, txt, col, od in [(0, "node_modules가 없어요", NM, None), (1, ".nvmrc대로 26으로", V26, 1), (2, "package.json대로 받기", NPM, 2), (3, "scripts의 start 실행", GR, 3)]:
    o.append(tag(TX, sh.cy(b, -1), txt, col, od, 26))
W("x-friend", o, "친구가 GitHub에 올린 카페 프로젝트를 받았다고 해 봐요. ls -a로 보면 node_modules는 없고 .nvmrc, .gitignore, package.json, package-lock.json, main.js가 있어요. 먼저 nvm use로 .nvmrc에 적힌 26으로 바꿔요. 그다음 npm install로 package.json에 적힌 패키지를 받아요. 마지막으로 npm start로 실행해요. nvm use와 npm install은 다른 Node 프로젝트를 받아도 똑같이 쳐요. 마지막 줄은 프로젝트마다 달라요. scripts에 start가 없는 프로젝트도 많아서, npm run으로 이름부터 보고 그 이름으로 켜요." + REAL + " 받은 프로젝트는 연습 폴더의 파일을 friend-cafe 폴더로 옮겨서 만들었어요.", ("p6", "실제 상황"))

o = [sec("x-vite")] + head(P6, "Node 26으로 바꾸면 1파트에서 멈춘 명령이 첫 질문까지 가요")
VT = [l for l in out("vite26")]
while VT and not _plain(VT[0]).strip():
    VT.pop(0)
VT2 = []
for l in VT:
    if not _plain(l).strip() and VT2 and not _plain(VT2[-1]).strip():
        continue
    VT2.append(l)
sh = Sh(96, 196, 1240, [("vite-test", "node -v", out("newtab")), ("vite-test", "npm create vite@latest my-cafe -- --template react-ts", VT2)], fs=24)
o.append(sh.html())
o.append(sh.mark(1, 0, 0, "", "v26.14.0", V26))
jq = sh.find(1, "Which linter")
o.append(sh.mark(2, 1, jq, "◆  ", "Which linter to use? ", RC))
o.append(tag(1370, sh.cy(0, 0), "default를 26으로 바꿔 둔 터미널", V26, 1, 26))
o.append(tag(1370, sh.cy(1, jq), "첫 질문. 2강에서 하나씩 풀어요", RC, 2, 26))
o.append(caption("같은 명령인데 Node 버전만 바꿨더니 멈추지 않아요. 2강은 여기서 시작해요.", 960, 3))
W("x-vite", o, "1파트에서 Node 18 때문에 멈춘 명령을 다시 쳐요. 앞에서 default를 26으로 바꿔 두었으니 새 터미널은 26으로 시작해요. 이번에는 create-vite 9.4.0이 실행되고, 어떤 검사 도구를 쓸지 묻는 첫 질문이 나와요. 명령은 그대로이고 Node 버전만 바꿨어요. 질문마다 무엇을 고르는지는 다음 시간에 하나씩 풀어요. 오늘은 여기서 Ctrl+C로 멈춰요." + REAL + " 질문이 나온 뒤 Ctrl+C로 멈췄어요. 빈 줄은 하나로 줄였어요.")

# =====================================================================================================================
# end
# =====================================================================================================================
o = [sec("trouble")] + head("정리", "막혔을 때 보는 표")
rows = [("npm create vite가 SyntaxError로 멈춰요", "node -v로 버전 보기, nvm use 26"), ("command not found: nvm", "터미널 닫고 새로 열기"), ("새 터미널마다 버전이 돌아가요", "nvm alias default 26"),
        ("Could not read package.json", "pwd로 폴더 보고 cd로 프로젝트 폴더에"), ('Missing script: "dev"', "npm run으로 이름 보기"), ("Cannot find module '이름'", "npm install"),
        ("404 Not Found", "패키지 이름 철자 보기")]
o.append(table(96, 196, 1728, ["이런 게 보이면", "이렇게 해요"], [(e(a), e(b)) for a, b in rows], [860, 868], fs=28, rowh=86, mono=[1], attrs=STAGGER(1)))
W("trouble", o, "막혔을 때 보는 표예요. 무언가 멈추면 먼저 node -v로 지금 Node 버전을 봐요. nvm이 없다고 하면 터미널을 새로 열어요. 새 터미널마다 버전이 돌아가면 default를 정해요. npm 오류는 지금 폴더가 프로젝트 폴더인지부터 봐요. 받은 코드가 없다고 하면 npm install을 쳐요.", ("end", "정리"))

o = [sec("recap")] + head("정리", "오늘 배운 명령을 언제 쓰는지")
rows = [("Node를 새로 받을 때", "nvm install 26", NVM), ("버전을 바꿀 때", "nvm use 26", NVM), ("새 터미널의 버전 정하기", "nvm alias default 26", NVM), ("프로젝트 버전 적어 두기", ".nvmrc", NVM),
        ("새 프로젝트 시작", "npm init (-y)", NPM), ("패키지 받기", "npm install 이름", NPM), ("받은 프로젝트 준비", "npm install", NPM), ("실행", "npm start · npm run 이름", NPM)]
for k, (a, b_, c) in enumerate(rows):
    y = 200 + k * 76
    o.append(f'<div{rise(1)}{DELAY(k * 50)} style="position:absolute;left:96px;top:{y}px;width:1100px;height:76px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:480px;flex:none;font-size:28px;font-weight:700;color:{INK}", e(a)) + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{c}", e(b_)) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:1280px;top:200px;width:544px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:3px solid {RC};padding:32px">'
         + p(f"font-size:28px;font-weight:700;color:{RC}", "다음 시간 2강")
         + p(f"margin-top:14px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "npm create vite로 React 프로젝트를 만들고 질문을 하나씩 골라요. npm install, npm run dev도 오늘 배운 그대로 써요.") + '</div>')
W("recap", o, "오늘 배운 명령을 언제 쓰는지로 정리해요. nvm은 컴퓨터에 하나 깔고 Node 버전을 받고 바꿔요. 새 터미널의 버전은 default로, 프로젝트의 버전은 .nvmrc로 정해요. npm은 프로젝트마다 써요. npm init으로 package.json을 만들고, npm install로 패키지를 받고, scripts에 적은 이름으로 실행해요. 다음 시간에는 npm create vite로 React 프로젝트를 만들어요. 오늘 본 package.json, node_modules, npm install, npm run이 그대로 나와요.")

o = [sec("cheatsheet", bg="#FFFFFF")] + head("한 장 요약", "nvm과 npm에서 자주 쓰는 줄")
CA = [("설치 확인", "nvm -v"), ("받기", "nvm install 26"), ("LTS 받기", "nvm install --lts"), ("바꾸기", "nvm use 26"), ("목록", "nvm ls"), ("지금 버전", "nvm current"), ("기본 버전", "nvm alias default 26"), ("폴더 버전", "nvm use (.nvmrc)")]
CB = [("만들기", "npm init"), ("묻지 않고", "npm init -y"), ("받기", "npm install dayjs"), ("다시 받기", "npm install"), ("실행", "npm start"), ("다른 이름", "npm run 이름"), ("scripts 목록", "npm run"), ("안 올리기", ".gitignore에 node_modules")]


def sheet(x, title, color, rows):
    out_ = [p(f"position:absolute;left:{x}px;top:192px;font-size:32px;font-weight:900;color:{color}", title)]
    for k, (a, b_) in enumerate(rows):
        y = 250 + k * 86
        out_.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:840px;height:86px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                    + p(f"width:220px;flex:none;font-size:24px;font-weight:700;color:{SUB}", e(a))
                    + p(f"flex:1;font-family:{MONO};font-size:26px;color:{INK};white-space:pre", e(b_)) + '</div>')
    return out_


o += sheet(96, "nvm: Node 버전", NVM, CA)
o += sheet(984, "npm: 패키지와 실행", NPM, CB)
W("cheatsheet", o, "nvm과 npm에서 자주 쓰는 줄을 한 장에 모았어요. 왼쪽은 Node 버전을 고르는 nvm, 오른쪽은 프로젝트에서 쓰는 npm이에요. Windows의 nvm-windows는 LTS가 nvm install lts이고, 지금 버전은 node -v로 봐요. 실습하다 기억나지 않으면 이 장을 열어 봐요.")

# ---------- order and toc ----------
PARTS = [("Warning", V18, "버전이 하나뿐이면", "why-vite", "big"), ("Settings", NVM, "nvm으로 Node 버전 고르기", "nvm-install", "mac-win"),
         ("Book", PKG, "npm init과 package.json", "init", "init-y"), ("Archive", NPM, "패키지 받고 실행하기", "install", "uv-compare"),
         ("Warning", RED, "자주 나는 오류", "e-nonvm", "e-404"), ("Star", GR, "실제 상황", "x-friend", "x-vite")]
want = ["cover", "toc", "why-vite", "why-one", "big",
        "nvm-install", "nvm-install-node", "nvm-ls", "nvm-use", "alias", "nvmrc", "mac-win",
        "init", "pkg-json", "init-y",
        "install", "require", "scripts", "npm-run", "nm-restore", "gitignore", "uv-compare",
        "e-nonvm", "e-nopkg", "e-nodev", "e-cap", "e-404",
        "x-friend", "x-vite",
        "trouble", "recap", "cheatsheet"]
FINAL = sorted(want) == sorted(ORDER)
if FINAL:
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b_) in enumerate(PARTS):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    rng = f"{page.get(a, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page.get("trouble", 0)}–{page.get("cheatsheet", 0)}쪽은 막힐 때 보는 표, 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 Node 버전이 하나뿐이면 생기는 문제를 봐요. 2파트는 nvm으로 Node 버전을 받고 바꾸고 기본값을 정하는 법이에요. 3파트는 npm init으로 package.json을 만들고 읽어요. 4파트는 패키지를 받아 쓰고, scripts로 실행하고, node_modules를 다루는 법이에요. 5파트는 자주 나는 오류 다섯 가지, 6파트는 친구 프로젝트를 받아 켜기와 1파트에서 멈춘 명령 다시 치기예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-07T15:00:00Z"}, "lists": "js", "title": "Node.js와 npm 설치", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
