"""Generates every slide of the CSS finishing deck (12강) and slides/deck.json.

Story: after 60 to 64 the profile page (김하늘) looks right, but style.css grew chapter by chapter to 179 lines. The same
selector sits in five places, and changing 60's h1 size does nothing because 64 wrote h1 again further down.
Part 1: the failed edit, a map of the scattered rules, the finished page with what each chapter gave, and the smallest
example (one variable value turns the page green). Part 2: six blocks in page order, five body rules merged into one,
proof that the page is pixel-identical (179 to 125 lines), comments. Part 3: CSS variables (:root, --name, var()),
naming by use, a theme slider, a variable changed in @media. Part 4: :hover on links and cards, transition with the
real colors sampled every frame, nesting (read only). Part 5: F12 Styles pane with crossed-out values and line numbers.
Part 6: six mistakes that give no error message. Part 7: table borders, choosing flex, grid or nothing, the finished
profile, 카페 하루 with the same rules, a template for a new page. Then trouble, recap of 60 to 65, cheat sheet.

Every browser picture is a real Chromium screenshot (tools/shots.js, served at 127.0.0.1:3000 like Live Preview). Each
CSS stage (tools/stages/s0.css to s4.css, s4 is examples/profile/style.css) and each mistake (tools/samples/*.css, the
finished file with one change) is loaded for its own screenshot. F12 values come from the DevTools protocol
(CSS.getMatchedStylesForNode) and the transition colors from getComputedStyle sampled every frame (tools/out/shots.json).
F12 panes and editors are drawn on the slide from those values, and the notes say so.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: the editor, the browser window or the map; the rest small (framing.md 1)
2. terms are labelled with leader tags in their own color, not in cards (annotations.md)
3. say it once: the speaker notes carry the explanation, the slide keeps one caption at most (craft.md, Restraint)
4. no empty bands: windows run to the bottom of their column (craft.md, Restraint; framing.md 4)
5. values move instead of swapping: merged lines fly from where they were, the line count counts (motion.md)
6. a comparison changes one thing (teaching.md): every mistake is the finished file with one change
7. one color per chapter on every slide: 60 blue, 61 green, 62 orange, 63 purple, 64 teal, 65 magenta (craft.md)
8. real chrome only where it helps: VS Code dark editor and a browser bar with the Live Preview address
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "out")
B = json.load(open(os.path.join(SHOTS, "boxes.json")))
LOG = json.load(open(os.path.join(SHOTS, "shots.json")))
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
GRBG = "#E6F4EC"
# one color per tag, every slide
TC = {"header": BL, "nav": TEAL, "main": GR, "section": OR, "article": PUR, "aside": MAG, "footer": SLATE, "div": GRAY, "span": GRAY}
TBG = {"header": "#E5ECFA", "nav": "#E2F2F3", "main": "#E6F4EC", "section": "#F7EEDD", "article": "#ECE7F8", "aside": "#F6E7EF", "footer": "#E6EAF0", "div": "#ECEDEF", "span": "#ECEDEF"}
K1, K2, K3, K4, K5, K6 = BL, OR, TEAL, MAG, RED, PUR
WEB = "#E8590C"   # web chapters' eyebrow color
CSSC = "#1F6FEB"   # CSS chapters' eyebrow color
REAL = " 브라우저 화면은 실제 Chromium으로 연 캡처예요."
FONTN = " 리눅스에서 찍어서 맑은 고딕 대신 나눔고딕으로 보여요."
VNU = " 검사 결과는 validator.w3.org/nu와 같은 검사 엔진(vnu)을 실제로 돌린 출력이에요."
ARIA = " 낭독기 쪽 글은 Chromium이 화면 낭독기에 넘기는 구조(접근성 트리)를 실제로 뽑은 거예요."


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


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:52px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


def caption(text, top=960, order=None, left=96, w=1728):
    at = f' data-build-in="rise order {order}"' if order else ' data-build-in="rise"'
    return p(f"position:absolute;left:{left}px;top:{top}px;width:{w}px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", text, ' id="caption"' + at)


def fade(order):
    return f' data-build-in="fade order {order}"'


def rise(order):
    return f' data-build-in="rise order {order}"'


def fly(order, src):
    return f' data-build-in="fly order {order}" data-from="{src}"'


def label(x, y, text, color, size=28, attrs="", mono=False, w=None):
    ws = f"width:{w}px;white-space:normal;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.35;color:{color}", e(text), attrs)


def tag(x, y, text, color, order=None, size=28, lead=True, w=None, mono=False):
    """A leader label '← text' centred on y. No box."""
    at = fade(order) if order else ""
    ws = f"width:{w}px;white-space:normal;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y - size * 0.72:.0f}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.45;color:{color}", ("← " if lead else "") + e(text), at)


def note(x, y, w, text, color=SUB, size=26, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.5;color:{color};word-break:keep-all", text, attrs)


def chip(text, color, bg, fs=28, attrs="", mono=True):
    return p(f"display:inline-block;font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;line-height:1.25;color:{color};background:{bg};border-radius:10px;padding:4px 16px;white-space:nowrap", e(text), attrs)


def num(i, color, size=40):
    return p(f"width:{size + 16}px;height:{size + 16}px;flex:none;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.6:.0f}px;font-weight:900;line-height:{size + 16}px;text-align:center", str(i))


def arrow(w=60, color="#C9CED8", attrs="", style=""):
    return f'<x-shape{attrs} kind="arrow-right" style="width:{w}px;height:30px;flex:none;background:{color};{style}"></x-shape>'


def tw(s, fs):
    """Rendered width of a code string: Hangul about one em, the rest 0.6 em (JetBrains Mono)."""
    return sum(fs * (1.0 if '가' <= ch <= '힣' or ch == '©' and False else 0.6) for ch in s)


def tint(order, x, y, w, h, color, alpha=0.20):
    c = color.lstrip("#")
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    at = fade(order) if order else ""
    return f'<div{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;border-radius:6px;background:rgba({r},{g},{b},{alpha})"></div>'


# ---------- VS Code editor (54's look: Dark Modern, line numbers, file tab) ----------
ED_BG, ED_TAB, ED_LN = "#1F1F1F", "#181818", "#6E7681"
SY = {"tag": "#569CD6", "attr": "#9CDCFE", "val": "#CE9178", "text": "#CCCCCC", "punct": "#808080", "com": "#6A9955", "ent": "#569CD6"}
ED_TABH, ED_PAD = 54, 18


def syn(line):
    """HTML line to colored spans (VS Code's default HTML colors)."""
    out = []
    for chunk in re.split(r"(<!--.*?-->|<[^>]*>)", line):
        if not chunk:
            continue
        if chunk.startswith("<!--"):
            out.append(f'<span style="color:{SY["com"]}">{e(chunk)}</span>')
        elif chunk.startswith("<"):
            m = re.match(r"<(/?)([!a-zA-Z0-9]+)(.*?)(/?)>$", chunk, re.S)
            if not m:
                out.append(f'<span style="color:{SY["text"]}">{e(chunk)}</span>')
                continue
            sl, name, rest, end = m.groups()
            out.append(f'<span style="color:{SY["punct"]}">&lt;{sl}</span><span style="color:{SY["tag"]}">{e(name)}</span>')
            for a in re.split(r'(\s+|[a-zA-Z-]+="[^"]*"|[a-zA-Z-]+)', rest):
                if not a:
                    continue
                am = re.match(r'([a-zA-Z-]+)="([^"]*)"$', a)
                if am:
                    out.append(f'<span style="color:{SY["attr"]}">{am.group(1)}</span><span style="color:{SY["text"]}">=</span><span style="color:{SY["val"]}">"{e(am.group(2))}"</span>')
                elif a.strip():
                    out.append(f'<span style="color:{SY["attr"]}">{e(a)}</span>')
                else:
                    out.append(a.replace(" ", "&#160;"))
            out.append(f'<span style="color:{SY["punct"]}">{end}&gt;</span>')
        else:
            out.append(f'<span style="color:{SY["text"]}">{e(chunk).replace("  ", "&#160;&#160;")}</span>')
    return "".join(out)


class Ed:
    """An editor box; remembers its geometry so overlays can be placed on line i, column c."""
    def __init__(self, left, top, w, lines, fname="index.html", fs=26, start=1, tid=None, attrs="", lh=1.5, h=None, gutter=None, line_attrs=None, folder="profile", nums=None, toks=None):
        self.nums, self.toks = nums, toks
        self.left, self.top, self.w, self.lines, self.fs, self.start, self.lh = left, top, w, lines, fs, start, lh
        self.gut = gutter or int(fs * 0.6 * max(len(str(start + len(lines) - 1)), max((len(str(n_)) for n_ in nums), default=0) if nums else 0) + 44)
        self.h = h or int(ED_TABH + 2 * ED_PAD + len(lines) * fs * lh)
        self.tid, self.attrs, self.fname, self.line_attrs, self.folder = tid, attrs, fname, line_attrs or {}, folder

    def ly(self, i):
        """Top y of line i."""
        return self.top + ED_TABH + ED_PAD + i * self.fs * self.lh

    def cy(self, i):
        return self.ly(i) + self.fs * self.lh / 2

    def cx(self, i, col_text):
        """x where the text col_text (a prefix of line i) ends."""
        return self.left + self.gut + tw(col_text, self.fs)

    def cell(self, k, l):
        c = (SYNFN(l) if l != "⋯" else f'<span style="color:{ED_LN}">⋯</span>') if l else "&#160;"
        if self.toks:
            c = tok(self.toks[k], c, "white-space:pre")
        return c

    def band(self, i, n=1):
        return (self.left + self.gut + 4, self.ly(i), self.w - self.gut - 12, n * self.fs * self.lh)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        lh = self.fs * self.lh
        rows = []
        for k, l in enumerate(self.lines):
            la = self.line_attrs.get(k, "")
            rows.append(f'<div{la} style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">'
                        + p(f"width:{self.gut}px;flex:none;padding-right:16px;text-align:right;font-family:{MONO};font-size:{self.fs * 0.8:.0f}px;color:{ED_LN}", str(self.nums[k] if self.nums else self.start + k))
                        + p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{lh:.1f}px;white-space:pre;color:{SY['text']}", self.cell(k, l)) + '</div>')
        tab = (f'<div style="height:{ED_TABH}px;flex:none;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end;border-radius:16px 16px 0 0">'
               f'<div style="height:{ED_TABH - 8}px;padding:0 26px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
               + (p(f"font-family:{SANS};font-size:22px;font-weight:900;color:#42A5F5", "#") if self.fname.endswith(".css") or "검색" in self.fname else p(f"font-family:{SANS};font-size:22px;font-weight:700;color:#E8590C", "&lt;/&gt;"))
               + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(self.fname)) + '</div>'
               + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(self.folder)) + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{ED_BG};border-radius:16px;overflow:hidden;display:flex;flex-direction:column">'
                + tab + f'<div style="padding:{ED_PAD}px 0;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


# ---------- browser window with a real Chromium screenshot ----------
BR_BAR = 62
SHOT_W = 1100     # css width the screenshots were taken at (deviceScaleFactor 2)


def crop_b64(name, y0, y1, cw=SHOT_W):
    im = Image.open(os.path.join(SHOTS, name + ".png")).convert("RGB")
    im = im.crop((0, int(y0 * 2), int(cw * 2), min(im.height, int(y1 * 2))))
    if y1 * 2 > im.height + int(y0 * 2):
        pass
    im = im.quantize(256, dither=Image.Dither.NONE)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


class Br:
    """A browser window showing css px y0.. of a screenshot, scaled to width w."""
    def __init__(self, left, top, w, h, shot, url="127.0.0.1:3000/index.html", y0=0, tid=None, attrs="", title="김하늘의 프로필", cw=SHOT_W):
        self.left, self.top, self.w, self.h, self.shot, self.url, self.y0 = left, top, w, h, shot, url, y0
        self.cw = cw
        self.s = w / cw
        self.tid, self.attrs, self.title = tid, attrs, title

    def X(self, x):
        return self.left + x * self.s

    def Y(self, y):
        return self.top + BR_BAR + (y - self.y0) * self.s

    def box(self, b, pad=0, clip=True):
        x, y, w, h = b
        w = min(w, self.cw - x - 6)
        bx, by, bw, bh = self.X(x) - pad, self.Y(y) - pad, w * self.s + 2 * pad, h * self.s + 2 * pad
        if clip:
            t, btm = self.top + BR_BAR + 4, self.top + self.h - 4
            if by < t:
                bh -= t - by
                by = t
            if by + bh > btm:
                bh = btm - by
        return (bx, by, bw, bh)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        ch = self.h - BR_BAR
        b64 = crop_b64(self.shot, self.y0, self.y0 + ch / self.s, self.cw)
        bar = (f'<div style="position:absolute;left:0;top:0;width:{self.w}px;height:{BR_BAR}px;background:#E9EBEF;border-bottom:2px solid #D3D7DE;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
               + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#EC6A5E", "#F4BF4F", "#61C554"))
               + f'<div style="margin-left:16px;flex:1;height:38px;border-radius:19px;background:#FFFFFF;display:flex;align-items:center;padding:0 20px">'
               + p(f"font-family:{SANS};font-size:21px;color:#4A5262;white-space:nowrap", e(self.url)) + '</div></div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                + bar + f'<img src="data:image/png;base64,{b64}" style="position:absolute;left:0;top:{BR_BAR}px;width:{self.w}px">' + '</div>')


def obox(x, y, w, h, color, attrs="", width=4, dash=False, r=8, fill=None):
    """An outline drawn over the page picture (the page itself has no CSS)."""
    bg = f"background:{fill};" if fill else ""
    return f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;border:{width}px {"dashed" if dash else "solid"} {color};border-radius:{r}px;{bg}"></div>'


def tagchip(x, y, name, attrs="", fs=24, close=False):
    """A tag name in its color, pinned to the top left corner of an outline."""
    c = TC.get(name, GRAY)
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.3;color:#FFFFFF;background:{c};border-radius:8px;padding:2px 12px;white-space:nowrap", e(f"<{'/' if close else ''}{name}>"), attrs)


def cval(v):
    out = []
    for t in re.split(r"(\s+|,)", v):
        if not t:
            continue
        if t.isspace() or t == ",":
            out.append(e(t).replace(" ", "&#160;"))
        elif re.match(r"^-?[\d.]+(px|%|em|rem)?$", t):
            out.append(f'<span style="color:{CS["num"]}">{e(t)}</span>')
        elif t.startswith("var(") or t.startswith("--"):
            out.append(f'<span style="color:{CS["var"]}">{e(t)}</span>')
        elif t.startswith("#"):
            out.append(f'<span style="color:{CS["col"]}">{e(t)}</span>')
        elif t.startswith('"') or t.startswith("'"):
            out.append(f'<span style="color:{CS["kw"]}">{e(t)}</span>')
        else:
            out.append(f'<span style="color:{CS["kw"]}">{e(t)}</span>')
    return "".join(out)


def csyn(line):
    ind = len(line) - len(line.lstrip())
    sp = "&#160;" * ind
    s = line.strip()
    if s.startswith("/*"):
        return sp + f'<span style="color:{CS["com"]}">{e(s)}</span>'
    if s in ("}", "},"):
        return sp + f'<span style="color:{CS["punct"]}">{e(s)}</span>'
    if s.endswith("{") or s.endswith(","):
        return sp + f'<span style="color:{CS["sel"]}">{e(s[:-1] if s.endswith("{") else s)}</span>' + (f'<span style="color:{CS["punct"]}">&#160;{{</span>' if s.endswith("{") else "")
    m = re.match(r"^([a-z-]+):\s*(.*?);?$", s)
    if m:
        semi = f'<span style="color:{CS["punct"]}">;</span>' if s.endswith(";") else ""
        return sp + f'<span style="color:{CS["prop"]}">{m.group(1)}</span><span style="color:{CS["punct"]}">:&#160;</span>{cval(m.group(2))}{semi}'
    return sp + f'<span style="color:{CS["punct"]}">{e(s)}</span>'


def shotimg(name, y0, y1, w, cw=SHOT_W):
    """A cropped screenshot as a bare <img> (no browser chrome) for slides that show a piece of the page."""
    return f'<img src="data:image/png;base64,{crop_b64(name, y0, y1, cw)}" style="width:{w}px;display:block">'


def chipc(text, color, bg, fs=26, attrs=""):
    return chip(text, color, bg, fs, attrs)


def dim_h(x1, x2, y, text, color, attrs="", fs=24, tcolor=None):
    """A horizontal dimension line with end ticks and its value above it."""
    tc = tcolor or color
    return (f'<div{attrs} style="position:absolute;left:{x1:.0f}px;top:{y - 2:.0f}px;width:{x2 - x1:.0f}px;height:4px;background:{color}"></div>'
            f'<div{attrs} style="position:absolute;left:{x1 - 2:.0f}px;top:{y - 14:.0f}px;width:4px;height:28px;background:{color}"></div>'
            f'<div{attrs} style="position:absolute;left:{x2 - 2:.0f}px;top:{y - 14:.0f}px;width:4px;height:28px;background:{color}"></div>'
            + p(f"position:absolute;left:{x1:.0f}px;top:{y - fs - 18:.0f}px;width:{x2 - x1:.0f}px;text-align:center;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{tc};white-space:nowrap", e(text), attrs))


def dim_v(x, y1, y2, text, color, attrs="", fs=24, side="r"):
    tx = x + 22 if side == "r" else x - 22 - tw(text, fs)
    return (f'<div{attrs} style="position:absolute;left:{x - 2:.0f}px;top:{y1:.0f}px;width:4px;height:{y2 - y1:.0f}px;background:{color}"></div>'
            f'<div{attrs} style="position:absolute;left:{x - 14:.0f}px;top:{y1 - 2:.0f}px;width:28px;height:4px;background:{color}"></div>'
            f'<div{attrs} style="position:absolute;left:{x - 14:.0f}px;top:{y2 - 2:.0f}px;width:28px;height:4px;background:{color}"></div>'
            + p(f"position:absolute;left:{tx:.0f}px;top:{(y1 + y2) / 2 - fs * 0.7:.0f}px;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", e(text), attrs))




# ---------- CSS in the editor (Dark Modern colors) ----------
CS = {"sel": "#D7BA7D", "prop": "#9CDCFE", "num": "#B5CEA8", "kw": "#CE9178", "col": "#CE9178", "punct": "#CCCCCC", "com": "#6A9955", "var": "#4FC1FF"}


def csyn(line):
    if line == "⋯":
        return f'<span style="color:{ED_LN}">⋯</span>'
    ind = len(line) - len(line.lstrip())
    sp = "&#160;" * ind
    s = line.strip()
    if s.startswith("/*"):
        return sp + f'<span style="color:{CS["com"]}">{e(s)}</span>'
    if s in ("}", "},"):
        return sp + f'<span style="color:{CS["punct"]}">{e(s)}</span>'
    if s.startswith("@media"):
        return sp + f'<span style="color:#C586C0">@media</span>' + f'<span style="color:{CS["punct"]}">{e(s[6:])}</span>'.replace(" ", "&#160;")
    if s.endswith("{") or s.endswith(","):
        return sp + f'<span style="color:{CS["sel"]}">{e(s[:-1] if s.endswith("{") else s)}</span>' + (f'<span style="color:{CS["punct"]}">&#160;{{</span>' if s.endswith("{") else "")
    m = re.match(r"^(--[a-zA-Z0-9-]+|[a-z-]+):\s*(.*?);?$", s)
    if m:
        semi = f'<span style="color:{CS["punct"]}">;</span>' if s.endswith(";") else ""
        pc = CS["var"] if m.group(1).startswith("--") else CS["prop"]
        return sp + f'<span style="color:{pc}">{e(m.group(1))}</span><span style="color:{CS["punct"]}">:&#160;</span>{cval(m.group(2))}{semi}'
    if s.startswith('"'):
        return sp + f'<span style="color:{CS["kw"]}">{e(s)}</span>'
    return sp + f'<span style="color:{CS["punct"]}">{e(s)}</span>'


SYNFN = csyn


def stage(name):
    return open(os.path.join(HERE, "stages", name + ".css")).read().rstrip("\n").split("\n")


def sample(name):
    return open(os.path.join(HERE, "samples", name + ".css")).read().rstrip("\n").split("\n")


def rule(lines, sel, start=0):
    """(first index, lines) of the first rule from start whose selector line is exactly sel + ' {'."""
    for i in range(start, len(lines)):
        if lines[i].strip() == sel + " {":
            j, depth = i, 0
            while True:
                depth += lines[j].count("{") - lines[j].count("}")
                if depth == 0:
                    break
                j += 1
            return i, lines[i:j + 1]
    raise KeyError(sel)


def why(text, order=None, w=None):
    at = rise(order) if order else ""
    mw = f"width:{w}px;" if w else "max-width:1400px;"
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:976px;{mw}height:60px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#FFF8E6;border:2px solid #E9D18C">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{OR};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


# one color per chapter, every slide
CH = {"60": BL, "61": GR, "62": OR, "63": PUR, "64": TEAL, "65": MAG}
CHBG = {"60": "#E5ECFA", "61": "#E6F4EC", "62": "#F7EEDD", "63": "#ECE7F8", "64": "#E2F2F3", "65": "#F6E7EF"}
PROF = "127.0.0.1:3000/index.html"


def fix(left, top, bad, good, order, size=30, w=1728):
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
            + p(f"font-size:{size}px;font-weight:900;color:{RED}", "✕")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + arrow(70)
            + p(f"font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:{GRBG};border:3px solid {GR};border-radius:14px;padding:6px 20px;white-space:pre", e(good)) + '</div>')


def swatches(x, y, samples, n=16, size=44, gap=6, attrs="", label_ms=True):
    """One square per animation frame, painted with the color the browser reported for that frame."""
    out = [f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;display:flex;flex-direction:row;gap:{gap}px">']
    for t, c in samples[:n]:
        out.append(f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px"><div style="width:{size}px;height:{size}px;border-radius:8px;background:{c};box-shadow:inset 0 0 0 2px #D3D7DE"></div>'
                   + (p(f"font-family:{MONO};font-size:16px;color:{GRAY}", str(t)) if label_ms else "") + '</div>')
    out.append('</div>')
    return "".join(out)

# bright colors for labels drawn on the dark editor
OR2, RED2, GR2, BL2, MAG2 = "#FFB454", "#FF7B72", "#7EE2A8", "#79B8FF", "#F7A1C8"
S0, S1, S2, S3, S4 = stage("s0"), stage("s1"), stage("s2"), stage("s3"), stage("s4")


def edtag(ed, i, text, color, order=None, size=24, after=None, gap=36):
    """A leader label on the dark editor, right after the code of line i."""
    x = ed.cx(i, after if after is not None else ed.lines[i]) + gap
    return tag(x, ed.cy(i), text, color, order, size)


def edbox(ed, i, n, color, order, pad=4):
    x, y, w, h = ed.band(i, n)
    return box(order, round(x - pad), round(y - pad + 2), round(w + 2 * pad), round(h + 2 * pad - 4), color, 4, 8)


def chapter_of(lines):
    """For every line, the chapter its comment block belongs to ('60', '61', ...)."""
    cur, out = "60", []
    for l in lines:
        m = re.match(r"/\* (\d\d)", l.strip())
        if m:
            cur = m.group(1)
        out.append(cur)
    return out


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · HTML과 CSS 12강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">CSS 정리와 마무리</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">흩어진 style.css를 한 번씩만 남기고<br>변수와 마우스 반응으로 페이지를 마무리해요</p>']
cov.append(f'<div id="cov-pic"{rise(2)} style="position:absolute;left:1150px;top:150px;width:660px;height:780px;border-radius:24px;overflow:hidden;background:#FFFFFF">'
           + shotimg("end", 0, 1182, 660) + '</div>')
cov.append(f'<div id="cov-phone"{rise(3)} style="position:absolute;left:1000px;top:560px;width:230px;height:420px;border-radius:26px;overflow:hidden;background:#FFFFFF;border:8px solid #2A303C">'
           + shotimg("end-390", 0, 712, 214, 390) + '</div>')
cov.append(shine(4, "cov-h1"))
W("cover", cov, "7강부터 11강까지 만든 프로필 페이지를 오늘 마무리해요. 화면은 거의 다 됐지만 style.css가 챕터마다 덧붙여져서 " + str(len(S0)) + "줄이 됐어요. 오늘은 그 파일을 한 번씩만 남기게 정리하고, 색과 크기를 변수로 모으고, 마우스를 올리면 반응하게 만들어요. 고치는 파일은 style.css 하나예요.")
ORDER.append("toc")

# ---------- setup ----------
o = [sec("setup")] + head("들어가기", "11강까지 만든 profile 폴더의 style.css를 정리해요", WEB)
TREE = [("profile/", INK, 0, True, None), (".vscode/", GRAY, 1, True, "54 실행 설정"), ("about.html", GRAY, 1, False, "56"), ("blog/", GRAY, 1, True, None),
        ("images/", GRAY, 1, True, None), ("me.png", GRAY, 2, False, "56 사진"), ("index.html", GRAY, 1, False, "64 그대로 둬요"), ("style.css", WEB, 1, False, "오늘 정리할 파일")]
for i, (n_, c_, d, folder, t_) in enumerate(TREE):
    y = 220 + i * 74
    s_ = ("▸ " if folder else "") + n_
    o.append(p(f"position:absolute;left:{96 + d * 56}px;top:{y}px;font-family:{MONO};font-size:32px;font-weight:700;line-height:64px;color:{c_};white-space:nowrap", e(s_), (rise(1) + DELAY(i * 60)) if i else ""))
    if t_:
        o.append(tag(96 + d * 56 + tw(s_, 32) + 30, y + 32, t_, WEB if c_ == WEB else GRAY, 1, 26))
STEPS = [("VS Code에서 profile 폴더 열기", "54"), ("index.html을 Live Preview로 띄우기", "127.0.0.1:3000"), ("style.css를 고치고 저장하기", "Prettier가 저장할 때 정리해요"), ("브라우저에서 F12를 열어 두기", "7강의 Styles 탭")]
for i, (t_, s2) in enumerate(STEPS):
    y = 250 + i * 150
    o.append(f'<div{rise(2 + i)} style="position:absolute;left:1010px;top:{y}px;width:810px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + num(i + 1, WEB, 40) + '<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-size:32px;font-weight:700;color:{INK}", e(t_)) + p(f"font-size:24px;color:{GRAY}", e(s2)) + '</div></div>')
o.append(caption("index.html은 고치지 않아요. 오늘 바꾸는 건 모두 style.css 안이에요.", 940, 6))
W("setup", o, "11강에서 끝난 profile 폴더를 그대로 써요. VS Code에서 폴더를 열고 index.html을 Live Preview로 띄워 둬요. 주소는 127.0.0.1:3000/index.html이에요. 오늘은 style.css만 고쳐요. 브라우저 쪽에서는 F12를 열어 두면 규칙이 어떻게 먹는지 바로 볼 수 있어요.")

# ---------- why ----------
o = [sec("why")] + head("왜 필요한가", "7강에서 쓴 제목 크기를 바꿨는데 화면이 그대로예요", CSSC)
G = sample("s0-h1")
K64 = next(i for i, l in enumerate(G) if l.startswith("/* 11강: 글자 크기"))
WL = G[11:15] + ["⋯"] + G[K64:K64 + 4]
WN = list(range(12, 16)) + [""] + list(range(K64 + 1, K64 + 5))
ed = Ed(96, 196, 800, WL, fname="style.css", fs=30, nums=WN, tid="ed-why", lh=1.6)
o.append(ed.html())
o.append(edbox(ed, 2, 1, OR2, 1))
o.append(edtag(ed, 2, "44px를 64px로", OR2, 1, 26))
br = Br(946, 196, 878, 560, "s0-h1", PROF, 0, tid="br-why")
o.append(br.html())
x_, y_, w_, h_ = br.box(B["s0-h1"]["h1"][0], 6)
w_ = 3 * 40 * br.s + 16  # only the three letters of the heading, not the whole block
o.append(obox(x_, y_, w_, h_, RED, fade(2), 4, r=8))
o.append(tag(x_ + w_ + 20, y_ + h_ / 2, "글자 크기는 그대로", RED, 2, 30))
o.append(edbox(ed, 6, 3, RED2, 3))
o.append(edtag(ed, 6, "11강에서 또 적은 h1", RED2, 3, 26))
o.append(edtag(ed, 7, "아래 줄이 이겨요", RED2, 3, 26))
o.append(caption("같은 선택자가 파일 여러 곳에 있으면 어느 줄이 먹는지 찾기 어려워요.", 960, 4))
W("why", o, f"7강에서 제목 크기를 44px로 줬어요. 더 키우려고 14번째 줄을 64px로 바꾸고 저장했는데 화면이 그대로예요. 오류 메시지도 없어요. 파일을 내려가 보면 {K64 + 2}번째 줄에 11강에서 h1을 한 번 더 적어 뒀어요. 같은 선택자는 아래에 적은 규칙이 이기니까 위의 64px은 먹지 않아요. 챕터마다 규칙을 아래에 덧붙이다 보니 생긴 일이에요." + REAL + FONTN)

# ---------- why-map ----------
o = [sec("why-map")] + head("왜 필요한가", f"{len(S0)}줄 안에 같은 선택자가 여러 번 나와요", CSSC)
CHL = chapter_of(S0)
N0 = len(S0)
AX0, AX1 = 360, 1824
def lx(i):
    return AX0 + (AX1 - AX0) * i / N0
# chapter band on top
seg, st = [], 0
for i in range(1, N0 + 1):
    if i == N0 or CHL[i] != CHL[st]:
        seg.append((CHL[st], st, i))
        st = i
o.append(p(f"position:absolute;left:96px;top:236px;font-size:26px;font-weight:700;color:{GRAY}", "챕터"))
for ch, a, b in seg:
    o.append(f'<div{fade(1)} style="position:absolute;left:{lx(a):.0f}px;top:222px;width:{lx(b) - lx(a) - 4:.0f}px;height:64px;border-radius:8px;background:{CHBG[ch]};border:2px solid {CH[ch]};display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{CH[ch]}", ch) + '</div>')
o.append(label(AX0, 296, "1줄", GRAY, 22, fade(1), True))
o.append(label(AX1 - 90, 296, f"{N0}줄", GRAY, 22, fade(1), True))
SELS = ["body", "header", "h1", "footer", ".intro"]
for r_, sname in enumerate(SELS):
    y = 380 + r_ * 112
    hits = [i for i, l in enumerate(S0) if (l.strip().endswith("{") or l.strip().endswith(",")) and sname in [t.strip() for t in l.strip().rstrip("{").rstrip(",").split(",")]]
    o.append(f'<div{rise(2 + r_)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:84px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 18}px;font-family:{MONO};font-size:32px;font-weight:700;color:{INK}", e(sname), rise(2 + r_)))
    o.append(p(f"position:absolute;left:256px;top:{y + 22}px;font-size:28px;font-weight:700;color:{RED if len(hits) > 2 else SUB}", f"{len(hits)}곳", rise(2 + r_)))
    for i in hits:
        ch = CHL[i]
        o.append(f'<div{rise(2 + r_)} style="position:absolute;left:{lx(i) - 9:.0f}px;top:{y + 14}px;width:18px;height:56px;border-radius:6px;background:{CH[ch]}"></div>')
CNT = {sn: sum(1 for l in S0 if (l.strip().endswith("{") or l.strip().endswith(",")) and sn in [t.strip() for t in l.strip().rstrip("{").rstrip(",").split(",")]) for sn in SELS}
KN = {4: "네", 5: "다섯", 6: "여섯"}
o.append(caption(f"챕터마다 아래에 덧붙이다 보니 body는 {KN[CNT['body']]} 번, header는 {KN[CNT['header']]} 번 나와요. 오늘은 이걸 한 번씩만 남겨요.", 960, 7))
W("why-map", o, "11강까지 끝난 style.css를 위에서 아래로 펼쳐 봤어요. 맨 위 띠는 어느 챕터에서 쓴 줄인지예요. 아래 막대 하나가 그 선택자를 적은 자리예요. body는 7강, 8강, 10강, 11강에서 따로 적었고, 8강에서는 두 번 적었어요. @media 안까지 세면 모두 다섯 번이에요. 고치려면 다섯 곳을 다 봐야 하고, 어느 줄이 이기는지도 따져야 해요. 막대 색은 그 줄을 쓴 챕터의 색이에요.")

# ---------- big picture ----------
o = [sec("big")] + head("큰 그림", "7강부터 12강까지 쌓은 것이 이 한 페이지예요", CSSC)
bbr = Br(96, 190, 560, 790, "end", PROF, 0, tid="br-big")
o.append(bbr.html())
pbr = Br(690, 190, 250, 790, "end-390", "폭 390px", 0, tid="br-phone", cw=390)
o.append(pbr.html())
EB = B["end"]
def marker(x, y, ch, order):
    return p(f"position:absolute;left:{x - 22:.0f}px;top:{y - 22:.0f}px;width:44px;height:44px;border-radius:50%;background:{CH[ch]};color:#FFFFFF;font-size:20px;font-weight:900;line-height:44px;text-align:center;box-shadow:0 0 0 3px #FFFFFF", ch, rise(order))
ROWS = [("7", "글자와 색", "파란 제목, 글꼴", (bbr.X(220), bbr.Y(134))),
        ("8", "상자", "카드 테두리와 여백", (bbr.X(EB["article"][0][0]), bbr.Y(EB["article"][0][1]))),
        ("9", "flex", "메뉴 한 줄, 사진 옆 소개", (bbr.X(290), bbr.Y(50))),
        ("10", "grid", "본문과 옆 칸, 카드 세 칸", (bbr.X(EB["aside"][0][0]), bbr.Y(EB["aside"][0][1]))),
        ("11", "화면 폭", "휴대폰에서는 한 줄로", (pbr.X(340), pbr.Y(42))),
        ("12", "오늘", "style.css 정리, 변수, 마우스 반응", None)]
for i, (ch, t1, t2, pos) in enumerate(ROWS):
    y = 205 + i * 126
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:990px;top:{y}px;width:834px;height:108px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             + p(f"width:64px;height:64px;flex:none;border-radius:50%;background:{CH[ch]};color:#FFFFFF;font-size:26px;font-weight:900;line-height:64px;text-align:center", ch)
             + '<div style="display:flex;flex-direction:column;gap:2px">' + p(f"font-size:32px;font-weight:700;color:{CH[ch]}", e(t1)) + p(f"font-size:26px;color:{SUB}", e(t2)) + '</div></div>')
    if pos:
        o.append(marker(pos[0], pos[1], ch, i + 1))
W("big", o, "11강까지 끝난 프로필 페이지에 챕터마다 더한 것을 번호로 붙였어요. 7강은 글자와 색, 8강은 상자와 여백, 9강은 flex로 한 줄 배치, 10강은 grid로 칸 나누기, 11강은 휴대폰 폭에 맞추기예요. 화면은 거의 완성이에요. 12강에서는 화면보다 파일을 다듬어요. 정리하고, 같은 값을 변수로 모으고, 마우스를 올리면 반응하게 해요." + REAL + FONTN)

# ---------- smallest ----------
o = [sec("smallest")] + head("가장 작은 예제", "값 하나를 바꾸면 제목과 메뉴 색이 같이 바뀌어요", CSSC)
SL = S2[1:5]
ed = Ed(96, 210, 760, SL, fname="style.css", fs=34, nums=[2, 3, 4, 5], tid="ed-small", lh=1.6)
eh = ed.html().replace('">#2459c9</span>', '" id="v-main" data-start="#2459c9">#1f8a4c</span>', 1)
o.append(eh)
o.append(edbox(ed, 1, 1, GR2, 1))
o.append(text(1, "v-main", "#1f8a4c"))
b1 = Br(930, 196, 894, 430, "s2", PROF, 0, tid="br-s-a")
b2 = Br(930, 196, 894, 430, "s2-green", PROF, 0, tid="br-s-b", attrs=fade(1))
o.append(b1.html())
o.append(b2.html())
h1b = B["s2"]["h1"][0]
o.append(tag(b1.X(h1b[0] + 330), b1.Y(h1b[1] + 38), "h1 { color: var(--main); }", GR, 2, 26, mono=True))
nb = B["s2"]["navA"][2]
o.append(tag(b1.X(nb[0] + nb[2] + 20), b1.Y(nb[1] + nb[3] / 2), "nav a { color: var(--main); }", GR, 2, 26, mono=True))
o.append(note(96, 520, 760, "맨 위에 이름을 붙여 둔 색이에요. 제목과 메뉴는 이 이름을 불러 써요.", SUB, 28, rise(2)))
o.append(caption("파란색이 적힌 곳은 한 줄뿐이에요. 그래서 한 줄만 고치면 돼요. 3파트에서 자세히 봐요.", 960, 3))
W("smallest", o, "오늘 만들 결과를 먼저 맛봐요. style.css 맨 위에 --main이라는 이름으로 파란색을 적어 두고, 제목과 메뉴는 var(--main)으로 그 색을 불러 쓰게 바꿨어요. 이 한 줄의 값을 초록으로 바꾸고 저장하면 제목과 메뉴가 같이 초록이 돼요. 이걸 CSS 변수라고 해요. 3파트에서 하나씩 풀어요." + REAL + FONTN)


def crop_xy(name, x0, y0, x1, y1, w, attrs="", style=""):
    """A piece of a screenshot (css px box) as an <img> of width w."""
    im = Image.open(os.path.join(SHOTS, name + ".png")).convert("RGB").crop((int(x0 * 2), int(y0 * 2), int(x1 * 2), int(y1 * 2)))
    im = im.quantize(256, dither=Image.Dither.NONE)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return f'<img{attrs} src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="width:{w}px;display:block;{style}">'


def blocks(lines):
    """[(title, first index, last index, [selectors])] for the numbered comment blocks of a cleaned file."""
    out = []
    for i, l in enumerate(lines):
        m = re.match(r"/\* (\d)\. (.*) \*/", l.strip())
        if m:
            out.append([m.group(2), i, i, []])
        elif out:
            out[-1][2] = i if l.strip() else out[-1][2]
            s = l.strip()
            if (s.endswith("{") or s.endswith(",")) and not l.startswith(" "):
                out[-1][3].append(s.rstrip("{").rstrip(",").strip())
    return out


# ---------- part 2: order ----------
o = [sec("order")] + head("style.css 정리하기", "규칙을 화면 위에서 아래 순서로 다섯 칸에 나눠요", CSSC)
BK = blocks(S1)
BKC = [SLATE, BL, GR, MAG, TEAL]
# a wireframe of the page with the block numbers
WX, WY, WW, WH = 96, 210, 620, 700
o.append(f'<div{fade(1)} style="position:absolute;left:{WX}px;top:{WY}px;width:{WW}px;height:{WH}px;border:4px dashed {BKC[0]};border-radius:18px"></div>')
o.append(p(f"position:absolute;left:{WX + 18}px;top:{WY + 10}px;font-size:24px;font-weight:700;color:{BKC[0]}", "1 페이지 전체", fade(1)))
def wf(order, x, y, w, h, c, t):
    return (f'<div{fade(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;background:{c}22;border:3px solid {c};display:flex;align-items:center;justify-content:center">'
            + p(f"font-size:30px;font-weight:700;color:{c}", t) + '</div>')
o.append(wf(2, WX + 30, WY + 60, WW - 60, 130, BKC[1], "2 머리와 메뉴"))
o.append(wf(3, WX + 30, WY + 214, 360, 330, BKC[2], "3 본문"))
o.append(wf(4, WX + 414, WY + 214, WW - 444, 160, BKC[3], "4 옆 칸"))
o.append(wf(4, WX + 30, WY + 568, WW - 60, 100, BKC[3], "4 바닥"))
o.append(f'<div{fade(5)} style="position:absolute;left:{WX + 414}px;top:{WY + 398}px;width:{WW - 444}px;height:146px;border-radius:14px;border:4px dashed {BKC[4]};display:flex;flex-direction:column;align-items:center;justify-content:center">' + p(f"font-size:28px;font-weight:700;color:{BKC[4]}", "5") + p(f"font-size:24px;font-weight:700;color:{BKC[4]}", "화면 폭") + '</div>')
for i, (t_, a, b, sels) in enumerate(BK):
    y = 200 + i * 148
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:800px;top:{y}px;width:1024px;height:130px;display:flex;flex-direction:row;align-items:center;gap:26px;border-bottom:2px solid {LINE}">'
             + num(i + 1, BKC[i], 40)
             + '<div style="flex:1;display:flex;flex-direction:column;gap:6px">'
             + p(f"font-size:32px;font-weight:700;color:{BKC[i]}", e(t_))
             + p(f"font-family:{MONO};font-size:22px;color:{SUB};white-space:nowrap", e(", ".join(sels[:7]))) + '</div>'
             + p(f"font-size:24px;color:{GRAY};white-space:nowrap", f"{a + 1}–{b + 1}줄") + '</div>')
o.append(why("화면 위에서 아래 순서로 두면, 고칠 규칙을 화면 자리를 보고 찾아가요.", 6))
W("order", o, "정리의 첫 단계는 자리를 정하는 거예요. 챕터 순서가 아니라 화면 위에서 아래 순서로 다섯 칸을 만들어요. 1은 모든 태그와 body처럼 페이지 전체에 거는 규칙이에요. 2는 머리와 메뉴, 3은 본문, 4는 옆 칸과 바닥이에요. 5는 화면 폭에 따라 바뀌는 @media이고 늘 맨 아래에 둬요. 아래에 적은 규칙이 이기니까 @media가 위에 있으면 덮여 버려요. 오른쪽 줄 번호는 정리한 파일 기준이에요.")

# ---------- part 2: merge ----------
o = [sec("merge")] + head("style.css 정리하기", "네 군데 흩어진 body 규칙을 하나로 합쳐요", CSSC)
bi, BODY1 = rule(S1, "body")
BODY1 = [l if len(l) < 40 else l[:34] + " …" for l in BODY1]
ed = Ed(990, 196, 834, BODY1, fname="style.css", fs=26, nums=list(range(bi + 1, bi + 1 + len(BODY1))), tid="ed-merge", lh=1.42)
OR_ORIGIN = {"margin": "63", "max-width": "63", "font-family": "60", "color": "60", "line-height": "60", "background-color": "61", "display": "63", "grid-template-columns": "63", "grid-template-areas": "63", "gap": "63"}
BLN = [i + 1 for i, l in enumerate(S0) if l == "body {"]  # top-level body rules only; the one in @media stays there
MERGE = [("7", f"{BLN[0]}줄", [("font-family", 1), ("color", 1), ("line-height", 1)]),
         ("8", f"{BLN[1]}줄", [("margin: 0", 0)]),
         ("8", f"{BLN[2]}줄", [("background-color", 1)]),
         ("10", f"{BLN[3]}줄", [("display: grid", 1), ("grid-template-columns", 1), ("grid-template-areas", 1), ("gap", 1), ("max-width", 1), ("margin: 0 auto", 1)])]
order_of = {}
y = 200
for i, (ch, ln, props) in enumerate(MERGE):
    chips_ = "".join(p(f"font-family:{MONO};font-size:25px;font-weight:700;line-height:1.3;padding:4px 14px;border-radius:8px;white-space:nowrap;"
                       + (f"color:{CH[ch]};background:{CHBG[ch]}" if ok else f"color:{GRAY};background:#ECEDEF;text-decoration:line-through;text-decoration-thickness:2px"), e(n_)) for n_, ok in props)
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:96px;top:{y}px;width:860px;display:flex;flex-direction:row;align-items:flex-start;gap:20px">'
             + p(f"width:56px;height:56px;flex:none;border-radius:50%;background:{CH[ch]};color:#FFFFFF;font-size:22px;font-weight:900;line-height:56px;text-align:center", ch)
             + '<div style="flex:1;display:flex;flex-direction:column;gap:8px">' + p(f"font-size:24px;color:{GRAY}", f"{ln}의 body") + f'<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">{chips_}</div></div></div>')
    wsum, nl = 0, 1
    for n_, ok in props:
        cw_ = tw(n_, 25) + 36
        if wsum + cw_ > 770:
            nl, wsum = nl + 1, 0
        wsum += cw_
    y += 43 + nl * 49 + 26
    for n_, ok in props:
        if ok:
            order_of.setdefault(ch, i + 1)
o.append(ed.html())
for k, l in enumerate(BODY1):
    s_ = l.strip()
    m = re.match(r"([a-z-]+):", s_)
    if m and m.group(1) in OR_ORIGIN:
        ch = OR_ORIGIN[m.group(1)]
        n = 5 if m.group(1) == "grid-template-areas" else 1
        x, yy, w, h = ed.band(k, n)
        o.append(f'<div{fade(order_of[ch])} style="position:absolute;left:{x - 18:.0f}px;top:{yy + 4:.0f}px;width:8px;height:{h - 8:.0f}px;border-radius:4px;background:{CH[ch]}"></div>')
o.append(p(f"position:absolute;left:96px;top:{y + 10}px;width:870px;font-size:24px;line-height:1.45;color:{SUB}", "회색 줄은 아래 규칙에 덮여서 원래도 안 쓰이던 값이에요. 합칠 때 빼요. @media 안의 body는 5번 칸에 그대로 둬요. 뺄 값은 F12 기기 툴바로 폭을 390에 맞추고 찾아요. 넓은 창에서 @media에 져서 줄이 그어진 값은 휴대폰용이라 남겨요.", rise(6)))
o.append(caption("합친 body 하나에 줄마다 어느 챕터에서 왔는지 색을 붙였어요.", 960, 6))
W("merge", o, "11강까지의 파일에는 body 규칙이 7강에 한 번, 8강에 두 번, 10강에 한 번 있고 11강의 @media 안에 하나 더 있어요. 하나로 합칠 때는 줄마다 정말 쓰이는 값인지 봐요. 8강의 margin: 0은 10강의 margin: 0 auto에 덮여 있었어요. 덮인 줄은 빼고 남은 줄만 모아요. 뺄 값은 F12 기기 툴바로 폭을 390에 맞추고 찾아요. 390에서는 @media가 모두 꺼져 있어서, 줄이 그어졌다면 기본 규칙끼리 겨뤄 진 값이에요. 넓은 창에서는 grid-template-columns: 1fr에도 줄이 그어지는데, @media에 진 휴대폰용 값이라 남겨요. 넓은 화면의 두 칸 설정은 @media 안에 있으니 5번 칸에 그대로 둬요. 오른쪽 줄 옆 색은 그 줄이 온 챕터예요.")

# ---------- part 2: same ----------
def px_diff(a, b):
    from PIL import ImageChops
    A = Image.open(os.path.join(SHOTS, a + ".png")).convert("RGB")
    Bm = Image.open(os.path.join(SHOTS, b + ".png")).convert("RGB")
    if A.size != Bm.size:
        return -1
    d = ImageChops.difference(A, Bm).convert("L").point(lambda v: 255 if v else 0)
    return sum(1 for v in d.getdata() if v)
DIFF01 = px_diff("s0", "s1")
o = [sec("same")] + head("style.css 정리하기", f"{len(S0)}줄이 {len(S1)}줄이 됐는데 화면은 그대로예요", CSSC)
sa = Br(96, 196, 754, 660, "s0", PROF, 0, tid="br-same-a")
sb = Br(1070, 196, 754, 660, "s1", PROF, 0, tid="br-same-b")
o.append(sa.html())
o.append(sb.html())
o.append(label(96, 880, f"정리 전 · {len(S0)}줄", RED, 30))
o.append(label(1070, 880, f"정리 후 · {len(S1)}줄", GR, 30, fade(1)))
o.append(f'<div id="same-badge"{rise(2)} style="position:absolute;left:{960 - 100}px;top:426px;width:200px;height:200px;border-radius:50%;background:{GR};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
         + p("font-size:24px;font-weight:700;color:#FFFFFF", "다른 점") + p("font-size:58px;font-weight:900;line-height:1;color:#FFFFFF", f"{DIFF01}개") + '</div>')
o.append(grow(3, "same-badge"))
o.append(caption("두 화면을 점 하나하나 비교했어요. 줄은 줄었고 보이는 건 똑같아요.", 975, 3))
W("same", o, f"정리하기 전 {len(S0)}줄과 정리한 뒤 {len(S1)}줄 파일로 같은 페이지를 열어 화면을 찍었어요. 두 그림을 점 하나하나 비교했더니 다른 점이 {DIFF01}개예요. 정리는 화면을 바꾸는 일이 아니라 고치기 쉬운 파일로 바꾸는 일이에요. 정리한 다음에는 창 폭 390, 700, 1280에서 화면이 그대로인지 꼭 확인해요. 넓은 창 하나만 보면 휴대폰 화면이 깨진 것을 놓쳐요. 이 비교는 실제 Chromium 화면을 픽셀 단위로 비교한 결과이고, 폭 390, 700, 1280에서도 다른 점이 0개예요." + REAL + FONTN)

# ---------- part 2: comments ----------
o = [sec("comments")] + head("style.css 정리하기", "칸마다 주석으로 번호와 이름을 붙여요", CSSC)
CM = ["/* 2. 머리와 메뉴 */", "header {", "  grid-area: header;", "  padding: 24px;", "  /* background-color: #e5ecfa; */", "  border-radius: 0 0 16px 16px;", "}"]
ed = Ed(96, 196, 980, CM, fname="style.css", fs=34, nums=list(range(30, 37)), tid="ed-cm", lh=1.5)
o.append(ed.html())
o.append(tag(1110, ed.cy(0), "/* 로 열고 */ 로 닫아요. 브라우저가 읽지 않아요", GR, 1, 28))
o.append(edbox(ed, 4, 1, GR2, 2))
o.append(tag(1110, ed.cy(4), "지우지 않고 잠깐 꺼 둘 때도 써요", GR, 2, 28))
o.append(p(f"position:absolute;left:96px;top:700px;font-size:30px;font-weight:700;color:{INK}", "줄을 고르고 누르면 주석이 되고, 한 번 더 누르면 풀려요", rise(3)))
o.append(p(f"position:absolute;left:96px;top:790px;font-size:28px;font-weight:700;color:{GRAY}", "Windows", rise(3)))
o.append(keys(3, 260, 770, "Ctrl+/", 30))
o.append(p(f"position:absolute;left:640px;top:790px;font-size:28px;font-weight:700;color:{GRAY}", "Mac", rise(3)))
o.append(keys(3, 740, 770, "Cmd+/", 30))
o.append(p(f"position:absolute;left:1110px;top:790px;font-size:26px;color:{SUB}", "1강의 HTML 주석과 같은 키예요", rise(3)))
o.append(why("번호 붙은 주석이 있으면 파일이 길어져도 칸 제목만 보고 찾아가요.", 4))
W("comments", o, "CSS 주석은 슬래시 별표로 열고 별표 슬래시로 닫아요. 브라우저는 그 안을 읽지 않아요. 칸마다 맨 위에 번호와 이름을 적어 두면 파일이 길어져도 제목만 보고 찾아갈 수 있어요. 규칙 한 줄을 지우지 않고 잠깐 꺼 볼 때도 주석으로 감싸요. VS Code에서 줄을 고르고 Windows는 Ctrl과 슬래시, Mac은 Cmd와 슬래시를 누르면 주석이 됐다가 풀려요. 1강에서 HTML 주석을 만든 키와 같아요.")

# ---------- part 3: why variables ----------
def owner(lines, i):
    for j in range(i, -1, -1):
        s_ = lines[j].strip()
        if s_.endswith("{"):
            return s_[:-1].strip()
    return ""
o = [sec("var-why")] + head("CSS 변수", "같은 값이 숫자 그대로 여러 줄에 적혀 있어요", CSSC)
G24 = [i for i, l in enumerate(S1) if "24px" in l and not l.strip().startswith("/*")]
GBL = [i for i, l in enumerate(S1) if "#2459c9" in l]
ed1 = Ed(96, 196, 860, [S1[i] for i in G24], fname="검색: 24px", fs=36, nums=[i + 1 for i in G24], tid="ed-g24", lh=1.5, folder=f"{len(G24)}곳")
ed2 = Ed(1010, 196, 814, [S1[i] for i in GBL], fname="검색: #2459c9", fs=36, nums=[i + 1 for i in GBL], tid="ed-gbl", lh=1.5, folder=f"{len(GBL)}곳")
o.append(ed1.html())
o.append(ed2.html())
for k, i in enumerate(G24):
    o.append(edtag(ed1, k, owner(S1, i), "#9AA4B2", 1, 28))
for k, i in enumerate(GBL):
    o.append(edtag(ed2, k, owner(S1, i), "#9AA4B2", 1, 28))
o.append(p(f"position:absolute;left:96px;top:{196 + ed1.h + 40}px;width:860px;font-size:34px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", f"간격을 32px로 키우려면 nav ul을 뺀 {len(G24) - 1}줄을 찾아 고쳐요", rise(2)))
o.append(p(f"position:absolute;left:1010px;top:{196 + ed2.h + 40}px;width:814px;font-size:34px;font-weight:700;line-height:1.45;color:{INK};word-break:keep-all", f"제목과 메뉴를 초록으로 바꾸려면 {len(GBL)}줄을 찾아 고쳐요", rise(3)))
o.append(p(f"position:absolute;left:1010px;top:{196 + ed2.h + 150}px;width:814px;font-size:28px;line-height:1.45;color:{SUB};word-break:keep-all", "4파트에서 마우스 반응을 더하면 같은 파란색이 두 줄 더 늘어요.", rise(3)))
o.append(caption("하나라도 빠뜨리면 색과 간격이 어긋나요. 오류 메시지도 없어요.", 960, 4))
W("var-why", o, f"정리한 파일에서 VS Code 검색(Ctrl+Shift+F, Mac은 Cmd+Shift+F)으로 24px을 찾으면 {len(G24)}줄이 나와요. body의 칸 사이, header와 main의 안쪽 여백 같은 간격이에요. 넓은 화면에서 간격을 32px로 키우려면 이 가운데 다섯 줄을 골라 고쳐야 해요. nav ul의 24px은 메뉴 글자 사이라서 같이 키우지 않아요. 값이 같아도 쓰임이 다르면 따로 봐야 해서 더 헷갈려요. 파란색도 제목과 메뉴 두 곳에 적혀 있어요. 하나라도 빠뜨리면 색이 어긋나는데 오류 메시지는 없어요. 값을 한곳에 모아 두는 방법이 변수예요.")

# ---------- part 3: variable basics ----------
o = [sec("var-basic")] + head("CSS 변수", ":root에 --이름으로 적고 var(--이름)으로 꺼내 써요", CSSC)
VB = [":root {", "  --main: #2459c9;", "}", "", "h1 {", "  color: var(--main);", "}"]
ed = Ed(96, 196, 860, VB, fname="style.css", fs=42, nums=list(range(1, 8)), tid="ed-vb", lh=1.5)
o.append(ed.html())
o.append(tag(1000, ed.cy(0) - 16, ":root는 맨 바깥 태그(html), 모든 태그가 봐요", PUR, 1, 28))
o.append(tag(1000, ed.cy(1) + 20, "--이름: 값;  이름은 빼기 두 개로 시작해요", BL, 2, 28))
o.append(tag(1000, ed.cy(5), "var(--이름)으로 적어 둔 값을 꺼내요", GR, 3, 28))
x1_ = ed.cx(1, "  --main")
x2_ = ed.cx(5, "  color: var(--main")
o.append(link(3, x1_ - 70, ed.cy(1) + 24, x2_ - 90, ed.cy(5) - 26, GR2, 4))
o.append(p(f"position:absolute;left:96px;top:760px;font-size:26px;font-weight:700;color:{GRAY}", "앞에서 배운 변수와 같은 생각이에요", rise(4)))
CMPV = [("파이썬 1강", 'main = "#2459c9"'), ("HTML과 CSS 12강", "--main: #2459c9;")]
for i, (t_, c_) in enumerate(CMPV):
    o.append(f'<div{rise(4)} style="position:absolute;left:{96 + i * 590}px;top:810px;display:flex;flex-direction:column;gap:8px">' + p(f"font-size:24px;color:{SUB}", e(t_)) + chip(c_, INK, "#ECEDEF", 26) + '</div>')
o.append(why("값을 한 줄에 적어 두면, 바꿀 때 그 한 줄만 고쳐요.", 5))
W("var-basic", o, "CSS 변수는 이름 붙인 값이에요. :root 규칙 안에 빼기 두 개로 시작하는 이름과 값을 적어요. :root는 페이지 맨 바깥 태그인 html을 가리켜서, 그 안의 모든 태그가 이 변수를 쓸 수 있어요. 쓰는 곳에서는 var 괄호 안에 이름을 적어요. 파이썬 프로그래밍 1강에서 main = 파란색이라고 적고 main으로 꺼내 쓴 것과 같은 생각이에요. 이름의 대소문자는 가려요. --main과 --Main은 다른 변수예요.")

# ---------- part 3: names ----------
o = [sec("var-names")] + head("CSS 변수", "이름은 색깔이 아니라 쓰임으로 지어요", CSSC)
NM = [("--blue", "초록으로 바꾸면 이름이 틀린 말이 돼요", "--main"), ("--size", "16px이 간격인지 모서리인지 몰라요", "--radius"), ("--color1", "무슨 색인지 이름만으로 몰라요", "--text"), ("--Main", "--main과 다른 변수예요(대소문자)", "--main")]
o.append(p(f"position:absolute;left:96px;top:200px;font-size:26px;font-weight:700;color:{GRAY}", "이런 이름은"))
o.append(p(f"position:absolute;left:820px;top:200px;font-size:26px;font-weight:700;color:{GRAY}", "이렇게"))
for i, (bad, why_, good) in enumerate(NM):
    y = 260 + i * 160
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:96px;top:{y}px;width:960px;height:140px;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:24px">'
             + '<div style="width:680px;display:flex;flex-direction:column;gap:6px">'
             + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px", e(bad))
             + p(f"font-size:26px;color:{SUB};word-break:keep-all", e(why_)) + '</div>'
             + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{GR};background:{GRBG};border-radius:12px;padding:6px 18px", e(good)) + '</div>')
ri, ROOT4 = rule(S4, ":root")
ed = Ed(1140, 196, 684, ROOT4, fname="style.css", fs=28, nums=list(range(ri + 1, ri + 1 + len(ROOT4))), tid="ed-root", lh=1.5)
o.append(ed.html())
o.append(p(f"position:absolute;left:1140px;top:{196 + ed.h + 24}px;font-size:26px;color:{SUB}", "12강에서 쓰는 이름 아홉 개", fade(5)))
o.append(p(f"position:absolute;left:1140px;top:{196 + ed.h + 74}px;width:684px;font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", "변수 칸이 맨 앞 1번이 돼요. 기본은 2번, 화면 폭은 6번으로 번호가 하나씩 밀려요.", fade(5)))
o.append(caption("이름만 보고 어디에 쓰는 값인지 알 수 있게 지어요.", 975, 5, w=1000))
W("var-names", o, "변수 이름은 값이 아니라 쓰임으로 지어요. --blue라고 지었다가 초록으로 바꾸면 이름과 값이 어긋나요. 16px도 간격과 모서리 둥글기에 같이 쓰이니까 --size 하나로 묶으면 안 돼요. 모서리는 --radius, 간격은 --gap으로 나눠요. 이름은 대소문자를 가려서 --Main과 --main은 다른 변수예요. 오른쪽이 오늘 완성할 파일의 :root예요. 색 일곱 개와 크기 두 개예요. 이 변수 칸이 파일 맨 앞에 1번으로 들어가요. 2파트에서 붙인 번호는 하나씩 밀려서 기본이 2번, 머리와 메뉴가 3번, 화면 폭이 6번이 돼요. 실습도 이 여섯 칸 번호로 해요.")

# ---------- part 3: theme slider ----------
o = [sec("var-theme")] + head("CSS 변수", "두 줄만 바꿔서 페이지 색을 통째로 바꿔요", CSSC)
TL = [":root {", "  --main: #1f8a4c;", "  --band: #e6f4ec;", "  ⋯", "}"]
ed = Ed(96, 196, 600, TL, fname="style.css", fs=32, nums=[2, 3, 4, "", 12], tid="ed-theme", lh=1.6)
eh = ed.html().replace('">#1f8a4c</span>', '" id="v-th1" data-start="#2459c9">#1f8a4c</span>', 1).replace('">#e6f4ec</span>', '" id="v-th2" data-start="#e5ecfa">#e6f4ec</span>', 1)
o.append(eh)
o.append(text(1, "v-th1", "#1f8a4c"))
o.append(text(1, "v-th2", "#e6f4ec"))
o.append(edbox(ed, 1, 2, GR2, 1))
o.append(note(96, 196 + ed.h + 30, 600, "가운데 막대를 끌어 보세요. 왼쪽이 원래 파란색, 오른쪽이 두 줄을 바꾼 초록이에요.", SUB, 26, rise(2)))
CW_, CH_ = 1080, 760
cs_ = CW_ / 1100
o.append(compare("cmp-theme", 744, 196, CW_, CH_, f'<img src="data:image/png;base64,{crop_b64("end", 0, CH_ / cs_)}" style="position:absolute;left:0;top:0;width:{CW_}px">',
                 f'<img src="data:image/png;base64,{crop_b64("green", 0, CH_ / cs_)}" style="position:absolute;left:0;top:0;width:{CW_}px">', 50))
o.append(p(f"position:absolute;left:96px;top:975px;font-size:28px;font-weight:700;color:{INK}", "눌러 보기: 막대를 끌면 같은 페이지의 두 색을 비교해요", rise(2)))
W("var-theme", o, "--main과 --band 두 줄만 초록 계열로 바꿨어요. 제목, 메뉴, 머리 띠, 마우스를 올린 카드 테두리가 모두 같이 바뀌어요. 변수를 쓰는 곳은 그대로 두고 :root의 값만 고쳤기 때문이에요. 가운데 막대를 끌면 같은 페이지의 파란색과 초록색을 비교할 수 있어요. PDF에는 반씩 나눈 화면이 들어가요." + REAL + FONTN)

# ---------- part 3: variable in @media ----------
o = [sec("var-media")] + head("CSS 변수", "@media 안에서 변수 값을 바꾸면 쓰는 곳이 모두 바뀌어요", CSSC)
M9 = next(i for i, l in enumerate(S4) if l.startswith("@media (width >= 900px)"))
ML = [S4[10], "⋯", S4[31], "⋯"] + S4[M9 - 1:M9 + 3] + ["  ⋯"]
ed = Ed(96, 196, 760, ML, fname="style.css", fs=28, nums=[11, "", 32, ""] + list(range(M9, M9 + 4)) + [""], tid="ed-media", lh=1.5)
o.append(ed.html())
o.append(edbox(ed, 5, 1, OR2, 1))
o.append(edtag(ed, 5, "900px 이상", OR2, 1, 24))
o.append(edtag(ed, 0, "기본", "#9AA4B2", 1, 24))
o.append(note(96, 196 + ed.h + 28, 760, f"--gap은 body의 칸 사이, header, main, footer의 안쪽 여백, .intro의 간격 {sum(1 for l in S4 if 'var(--gap)' in l)}곳에서 써요.", SUB, 26, rise(2)))
Q = Br(900, 196, 330, 740, "end-390", "폭 390px", 150, tid="br-m390", cw=390)
R_ = Br(1270, 196, 554, 740, "end", "폭 1100px", 150, tid="br-m1100")
o.append(Q.html())
o.append(R_.html())
for bb, key, lab, c in ((Q, "end-390", "24px", TEAL), (R_, "end", "32px", OR)):
    hb, mb = B[key]["header"][0], B[key]["main"][0]
    y1, y2 = bb.Y(hb[1] + hb[3]), bb.Y(mb[1])
    o.append(f'<div{rise(3)} style="position:absolute;left:{bb.left + 4}px;top:{y1:.0f}px;width:{bb.w - 8}px;height:{y2 - y1:.0f}px;background:rgba(224,178,104,0.6)"></div>')
    o.append(p(f"position:absolute;left:{bb.left + bb.w / 2 - 60:.0f}px;top:{y2 + 8:.0f}px;width:120px;text-align:center;font-family:{MONO};font-size:28px;font-weight:700;color:{c};background:#FFFFFF;border-radius:8px", lab, rise(3)))
o.append(caption("같은 파일인데 폭에 따라 칸 사이가 24px과 32px로 달라요.", 960, 3))
W("var-media", o, "--gap은 :root에 24px로 적어 두고, 폭이 900px 이상일 때는 @media 안의 :root에서 32px로 바꿨어요. body의 칸 사이와 여러 상자의 안쪽 여백이 이 변수를 쓰니까, 넓은 화면에서는 모두 한꺼번에 넓어져요. 왼쪽 휴대폰 폭에서는 머리 띠와 본문 사이가 24px, 오른쪽 넓은 화면에서는 32px이에요. 11강에서는 이렇게 하려면 규칙 여러 개를 @media에 다시 적어야 했어요." + REAL + FONTN)

# ---------- part 4: hover on links ----------
ni, NAVA = rule(S4, "nav a")
_, NAVH = rule(S4, "nav a:hover")
HV = NAVA + NAVH
o = [sec("hover")] + head("마우스에 반응하기", ":hover는 마우스가 올라가 있는 동안만 먹는 규칙이에요", CSSC)
ed = Ed(96, 196, 760, HV, fname="style.css", fs=30, nums=list(range(ni + 1, ni + 1 + len(HV))), tid="ed-hover", lh=1.45)
o.append(ed.html())
o.append(edbox(ed, 1, 2, BL2, 1))
o.append(edtag(ed, 2, "누르는 칸을 넓혀요", BL2, 1, 24))
o.append(edbox(ed, 8, 4, GR2, 2))
o.append(edtag(ed, 8, "마우스를 올린 동안만", GR2, 2, 24))
hb = Br(900, 196, 924, 400, "hover-nav", PROF, 0, tid="br-hover")
o.append(hb.html())
na = B["hover-nav"]["navA"][1]
o.append(cursor(3, round(hb.X(na[0] + na[2] / 2 + 8)), round(hb.Y(na[1] + na[3] / 2 + 6))))
for k, (nm, lab, c) in enumerate((("end", "보통", GRAY), ("hover-nav", "마우스를 올렸을 때", GR))):
    x = 900 + k * 482
    o.append(p(f"position:absolute;left:{x}px;top:640px;font-size:26px;font-weight:700;color:{c}", lab, rise(3 + k)))
    o.append(f'<div{rise(3 + k)} style="position:absolute;left:{x}px;top:690px;width:442px;border-radius:12px;overflow:hidden;border:2px solid {LINE}">' + crop_xy(nm, 30, 22, 260, 78, 442) + '</div>')
o.append(why("누를 수 있는 곳이라는 걸 마우스를 올리기만 해도 알려 줘요.", 5))
W("hover", o, "선택자 뒤에 쌍점과 hover를 붙이면 마우스가 그 태그 위에 있는 동안만 먹는 규칙이 돼요. 메뉴 링크에 마우스를 올리면 바탕이 파란색, 글자가 흰색이 돼요. 마우스를 떼면 원래 규칙으로 돌아가요. 링크는 원래 인라인이라 padding이 줄 간격에 안 맞게 걸려서, display: block으로 상자로 만든 뒤 padding으로 누르는 칸을 넓혔어요. 링크 양옆에 여백이 14px씩 생겨서 메뉴 사이가 벌어져 보여요. 그래서 nav ul의 gap은 24px에서 8px로 줄여요. 색은 3파트의 var(--main)을 그대로 써요." + REAL + FONTN)

# ---------- part 4: hover on cards ----------
o = [sec("hover-card")] + head("마우스에 반응하기", ":hover는 링크가 아닌 태그에도 붙어요", CSSC)
ca = B["end"]["cards"][0]
for k, (nm, lab, c) in enumerate((("end", "보통", GRAY), ("hover-card", "두 번째 카드에 마우스를 올렸을 때", GR))):
    x = 96 + k * 888
    o.append(p(f"position:absolute;left:{x}px;top:196px;font-size:28px;font-weight:700;color:{c}", lab, rise(k + 1) if k else ""))
    o.append(f'<div{rise(k + 1) if k else ""} style="position:absolute;left:{x}px;top:250px;width:840px;border-radius:14px;overflow:hidden;border:2px solid {LINE}">' + crop_xy(nm, ca[0] - 12, ca[1] - 12, ca[0] + ca[2] + 12, ca[1] + B["end"]["article"][0][3] + 12, 840) + '</div>')
sc_ = 840 / (ca[2] + 24)
a2 = B["hover-card"]["article"][1]
o.append(cursor(2, round(984 + (a2[0] - ca[0] + 12 + a2[2] / 2) * sc_), round(250 + (a2[1] - ca[1] + 12 + a2[3] / 2) * sc_)))
ai, ART = rule(S4, "article")
_, ARTH = rule(S4, "article:hover")
AH = ART + ARTH
ed = Ed(96, 540, 1000, AH, fname="style.css", fs=26, nums=list(range(ai + 1, ai + 1 + len(AH))), tid="ed-hcard", lh=1.4)
o.append(ed.html())
o.append(edbox(ed, len(ART), len(ARTH), GR2, 3))
o.append(tag(1140, ed.cy(len(ART) + 1), "테두리 색만 var(--main)으로 바꿔요", GR, 3, 28))
o.append(tag(1140, ed.cy(5), "다음 장의 transition", GRAY, 3, 26))
W("hover-card", o, ":hover는 링크에만 쓰는 게 아니에요. 공부 일기 카드에 article:hover를 걸면 마우스를 올린 카드만 테두리가 파란색이 돼요. 카드를 눌러 어디로 가지는 않지만, 지금 어느 카드를 보고 있는지 알려 줘요. 바꾸는 건 테두리 색 하나라서 카드 크기는 그대로예요. 위 그림은 실제로 두 번째 카드에 마우스를 올리고 찍은 화면이에요." + REAL + FONTN)

# ---------- part 4: transition ----------
o = [sec("transition")] + head("마우스에 반응하기", "transition을 주면 색이 0.2초에 걸쳐 바뀌어요", CSSC)
ed = Ed(96, 196, 820, NAVA, fname="style.css", fs=30, nums=list(range(ni + 1, ni + 1 + len(NAVA))), tid="ed-trans", lh=1.5)
o.append(ed.html())
tline = [k for k, l in enumerate(NAVA) if "transition" in l][0]
o.append(edbox(ed, tline, 1, OR2, 1))
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:{196 + ed.h + 36}px;display:flex;flex-direction:row;gap:40px">'
         + '<div style="display:flex;flex-direction:column;gap:8px">' + chip("background-color", BL, "#E5ECFA", 28) + p(f"font-size:26px;color:{SUB}", "천천히 바꿀 속성") + '</div>'
         + '<div style="display:flex;flex-direction:column;gap:8px">' + chip("0.2s", OR, "#F7EEDD", 28) + p(f"font-size:26px;color:{SUB}", "걸리는 시간 0.2초") + '</div></div>')
TR_ROWS = [("transition 있음 · 올릴 때", LOG["trans"]["in"], GR), ("transition 있음 · 뗄 때", LOG["trans"]["out"], GR), ("transition 없음 · 올릴 때", LOG["notrans"]["in"], RED)]
for k, (lab, smp, c) in enumerate(TR_ROWS):
    y = 210 + k * 230
    o.append(p(f"position:absolute;left:980px;top:{y}px;font-size:26px;font-weight:700;color:{c}", lab, rise(2 + k)))
    o.append(swatches(980, y + 48, smp, 16, 44, 6, rise(2 + k)))
o.append(p(f"position:absolute;left:980px;top:900px;width:844px;font-size:24px;line-height:1.4;color:{GRAY}", "칸 하나가 화면 한 장면(약 16ms)이에요. 아래 숫자는 마우스를 움직인 뒤 지난 ms예요.", rise(4)))
o.append(why("색이 툭 바뀌지 않고 0.2초에 걸쳐 바뀌어서 눈이 따라가요.", 5))
W("transition", o, "transition은 값이 바뀔 때 한 번에 바꾸지 말고 시간을 들여 바꾸라는 규칙이에요. 바뀔 속성 이름과 걸리는 시간을 적어요. 0.2s는 0.2초예요. 오른쪽 칸들은 브라우저가 실제로 그린 색을 한 장면마다 읽어 칠한 거예요. transition이 있으면 0.2초 동안 중간 색을 거쳐 파랗게 되고, 마우스를 뗄 때도 천천히 돌아가요. 없으면 한 장면 만에 바로 바뀌어요. transition은 :hover가 아니라 원래 규칙에 적어요. 그래야 올릴 때와 뗄 때 둘 다 천천히 바뀌어요.")

# ---------- part 4: nesting (read only) ----------
NS = sample("nest")
nsi = [i for i, l in enumerate(NS) if l == "nav {"][0]
_, NEST = rule(NS, "nav", nsi)
DIFFN = px_diff("end", "nest")
o = [sec("nest")] + head("마우스에 반응하기", "참고, 읽기만: 규칙 안에 규칙을 넣는 중첩", CSSC)
ed1 = Ed(96, 196, 820, HV, fname="style.css", fs=26, nums=list(range(ni + 1, ni + 1 + len(HV))), tid="ed-flat", lh=1.42)
ed2 = Ed(1004, 196, 820, NEST, fname="style.css", fs=26, nums=list(range(nsi + 1, nsi + 1 + len(NEST))), tid="ed-nest", lh=1.42, attrs=rise(1))
o.append(ed1.html())
o.append(ed2.html())
o.append(label(96, 196 + max(ed1.h, ed2.h) + 24, "오늘 쓰는 모양", GR, 28))
o.append(label(1004, 196 + max(ed1.h, ed2.h) + 24, "중첩한 모양 · 화면은 같아요", GRAY, 28, fade(1)))
amp = [k for k, l in enumerate(NEST) if "&:hover" in l][0]
o.append(edtag(ed2, amp, "&는 바깥 선택자 자리", BL2, 2, 24))
o.append(caption(f"2023년 12월부터 주요 브라우저가 모두 읽어요. 두 화면은 다른 점 {DIFFN}개예요. 수업에서는 왼쪽처럼 풀어 써요.", 960, 3))
W("nest", o, f"참고로 읽기만 하는 장이에요. 요즘 CSS는 규칙 안에 규칙을 넣을 수 있어요. 오른쪽처럼 nav 안에 a를, a 안에 &:hover를 넣으면 왼쪽과 같은 뜻이에요. &는 바깥 선택자를 그대로 가져다 쓴다는 표시예요. 2026년 6월에 주요 브라우저가 모두 지원한 지 오래된 기능으로 분류됐어요(MDN Baseline). 두 파일로 찍은 화면은 다른 점이 {DIFFN}개예요. 다른 사람의 CSS에서 이 모양을 보면 읽을 수 있으면 돼요. 오늘 파일은 왼쪽처럼 풀어 써요.")

# ---------- part 5: F12 crossed-out values ----------
def pane(x, y, w, rules, fs=22, lh=34, tid=None, attrs="", header="Styles"):
    """A drawing of F12's Styles pane from rules read with the DevTools protocol. Returns (html, rows) where rows maps
    (rule index, prop index or None) to the y of that line."""
    rows, out, yy = {}, [], 60
    out.append(f'<div style="position:absolute;left:0;top:0;width:{w}px;height:46px;background:#F1F3F4;border-bottom:1px solid #D0D4DA;display:flex;flex-direction:row;align-items:center;gap:30px;padding:0 20px">'
               + p(f"font-family:{SANS};font-size:22px;font-weight:700;color:#1A73E8;border-bottom:3px solid #1A73E8;line-height:43px", header)
               + p(f"font-family:{SANS};font-size:22px;color:#5F6368", "Computed") + p(f"font-family:{SANS};font-size:22px;color:#5F6368", "Layout") + '</div>')
    for ri_, r in enumerate(rules):
        for m in r["media"]:
            out.append(p(f"position:absolute;left:20px;top:{yy}px;font-family:{MONO};font-size:{fs - 2}px;color:#5F6368", e("@media " + m)))
            yy += lh
        rows[(ri_, None)] = yy
        out.append(p(f"position:absolute;left:20px;top:{yy}px;font-family:{MONO};font-size:{fs}px;color:#881280", e(r["selector"]) + '<span style="color:#1D2330"> {</span>'))
        out.append(p(f"position:absolute;right:20px;top:{yy}px;font-family:{MONO};font-size:{fs - 2}px;color:#5F6368;text-decoration:underline", f"style.css:{r['line'] + 1}"))
        yy += lh
        for pi_, pr in enumerate(r["props"]):
            rows[(ri_, pi_)] = yy
            bad = pr["state"] in ("overridden", "invalid")
            st = f"text-decoration:line-through;text-decoration-thickness:2px;color:#9AA0A6" if bad else "color:#1D2330"
            warn = '<span style="color:#E37400;font-weight:900;text-decoration:none;display:inline-block;margin-right:10px">⚠</span>' if pr["state"] == "invalid" else ""
            out.append(p(f"position:absolute;left:{48 if not warn else 14}px;top:{yy}px;font-family:{MONO};font-size:{fs}px;white-space:nowrap", warn + f'<span style="{st}"><span style="color:{"#9AA0A6" if bad else "#C80000"}">{e(pr["name"])}</span>: {e(pr["value"])};</span>'))
            yy += lh
        out.append(p(f"position:absolute;left:20px;top:{yy}px;font-family:{MONO};font-size:{fs}px;color:#1D2330", "}"))
        yy += lh + 10
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{yy + 10}px;background:#FFFFFF;border:2px solid #D0D4DA;border-radius:10px;overflow:hidden">' + "".join(out) + '</div>'), rows, yy + 10

o = [sec("f12-strike")] + head("F12로 규칙 찾기", "줄이 그어진 값은 다른 규칙에 진 값이에요", CSSC)
fb = Br(96, 196, 620, 520, "s0", PROF, 0, tid="br-f12")
o.append(fb.html())
cb = B["s0"]["h1"][0]
x_, y_, w_, h_ = fb.box(cb, 6)
o.append(obox(x_, y_, w_, h_, BL, "", 4, r=8))
o.append(p(f"position:absolute;left:96px;top:740px;width:620px;font-size:26px;line-height:1.45;color:{SUB}", f"11강이 끝난 {len(S0)}줄 파일에서 h1을 골랐어요. Elements에서 태그를 누르면 Styles에 이 태그에 걸린 규칙이 모두 나와요."))
RL = [r for r in LOG["s0h1"] if r["selector"] != "*"]
PX, PY, PW = 780, 196, 1044
ph, prow, phh = pane(PX, PY, PW, RL, 28, 40, "pane-f12")
o.append(ph)
# the rule from 60 lost its font-size to the rule 64 wrote further down
rl_ = [ri_ for ri_, r in enumerate(RL) if any(pr["state"] == "overridden" for pr in r["props"])][0]
pl_ = [pi_ for pi_, pr in enumerate(RL[rl_]["props"]) if pr["state"] == "overridden"][0]
rw_ = [ri_ for ri_ in range(len(RL)) if ri_ != rl_][0]
LL, LW = RL[rl_]["line"] + 1, RL[rw_]["line"] + 1
y0_ = PY + prow[(rl_, pl_)]
o.append(box(1, PX + 30, round(y0_ - 6), 330, 40 + 12, RED, 4, 8))
o.append(tag(PX + 400, y0_ + 20, "7강의 44px: 아래 규칙에 졌어요", RED, 1, 28))
o.append(box(2, PX + PW - 210, round(PY + prow[(rl_, None)] - 6), 196, 50, BL, 4, 8))
o.append(tag(PX + PW - 420, PY + prow[(rl_, None)] + 20, "몇째 줄인지 →", BL, 2, 28, lead=False))
o.append(box(3, PX + 30, round(PY + prow[(rw_, None)] - 6), 90, 50, GR, 4, 8))
o.append(tag(PX + 150, PY + prow[(rw_, None)] + 20, "11강에서 다시 적은 h1이 이겼어요", GR, 3, 28))
o.append(caption(f"위에 보이는 규칙일수록 이긴 규칙이에요. style.css 뒤 숫자는 줄 번호예요.", 960, 4))
W("f12-strike", o, f"1파트에서 막혔던 장면을 F12로 풀어요. Elements에서 h1을 고르면 Styles에 이 태그에 걸린 규칙이 모두 나와요. 위에 있을수록 이긴 규칙이에요. 줄이 그어진 값은 지금 창 폭에서 다른 규칙에 져서 안 쓰이는 값이에요. 지워도 되는 값인지는 F12 기기 툴바로 폭을 390에 맞추고 봐요. 넓은 창에서는 @media에 진 휴대폰용 값에도 줄이 그어져요. 아래 {LL}번째 줄 규칙의 font-size에 줄이 그어져 있어요. {LW}번째 줄 규칙이 같은 속성을 다시 적어서 이겼기 때문이에요. color는 다시 적은 곳이 없어서 그대로 먹어요. 오른쪽 style.css 뒤 숫자를 보고 VS Code에서 그 줄로 가면 돼요. Styles 칸은 개발자 도구 프로토콜로 실제로 읽은 규칙과 줄 번호로 그린 그림이에요." + REAL + FONTN)

# ---------- part 5: F12 steps ----------
o = [sec("f12-steps")] + head("F12로 규칙 찾기", "CSS가 안 먹으면 이 순서로 찾아요", CSSC)
FS = [("안 바뀐 곳을 오른쪽 클릭하고 검사를 눌러요", "Elements에서 그 태그가 골라져요"),
      ("Styles에서 바꾼 속성을 찾아요", "없으면 선택자가 이 태그를 못 고른 거예요"),
      ("줄이 그어졌는지, ⚠ 표시가 있는지 봐요", "줄은 다른 규칙에 진 것, ⚠는 값을 잘못 적은 것이에요"),
      ("style.css 뒤 줄 번호로 가서 고쳐요", "VS Code에서 Ctrl+G를 누르고 줄 번호를 쳐요")]
for i, (t_, s_) in enumerate(FS):
    y = 210 + i * 170
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:96px;top:{y}px;width:1100px;height:150px;display:flex;flex-direction:row;align-items:center;gap:30px;border-bottom:2px solid {LINE}">'
             + num(i + 1, BL, 44) + '<div style="display:flex;flex-direction:column;gap:8px">' + p(f"font-size:34px;font-weight:700;color:{INK}", e(t_)) + p(f"font-size:26px;color:{SUB}", e(s_)) + '</div></div>')
o.append(p(f"position:absolute;left:1300px;top:230px;font-size:26px;font-weight:700;color:{GRAY}", "개발자 도구 열기"))
o.append(keys(1, 1300, 280, "F12", 30))
o.append(p(f"position:absolute;left:1300px;top:370px;font-size:24px;color:{GRAY}", "Mac"))
o.append(keys(1, 1300, 410, "Cmd+Option+I", 30))
o.append(p(f"position:absolute;left:1300px;top:740px;font-size:26px;font-weight:700;color:{GRAY}", "VS Code 줄 번호로 가기"))
o.append(keys(4, 1300, 790, "Ctrl+G", 30))
o.append(p(f"position:absolute;left:1300px;top:880px;font-size:24px;color:{GRAY}", "Mac도 control+G예요", rise(4)))
W("f12-steps", o, "CSS가 안 먹을 때 찾는 순서예요. 첫째, 안 바뀐 곳을 오른쪽 클릭하고 검사를 누르면 Elements에서 그 태그가 골라져요. 둘째, Styles에서 바꾼 속성을 찾아요. 아예 없으면 선택자가 이 태그를 고르지 못한 거예요. 셋째, 줄이 그어졌으면 다른 규칙에 진 거고, 노란 경고 표시가 있으면 값을 잘못 적은 거예요. 넷째, style.css 뒤 줄 번호를 보고 VS Code에서 Ctrl+G로 그 줄에 가서 고쳐요. Mac도 control+G예요.")

# ---------- part 6: mistakes ----------
def fitl(lines, edw, fs):
    n = int((edw - 90) / (fs * 0.6))
    return [l if len(l) <= n else l[:n - 2] + " …" for l in lines]


def errframe(sid, title, lines, nums, shot, y0, bh=640, edw=820, fs=26, url=PROF, cw=SHOT_W):
    o = [sec(sid)] + head("자주 나는 오류와 함정", title, RED)
    ed = Ed(96, 196, edw, fitl(lines, edw, fs), fname="style.css", fs=fs, nums=nums, tid="ed-" + sid, lh=1.5)
    o.append(ed.html())
    br = None
    if shot:
        br = Br(96 + edw + 50, 196, 1920 - 96 - (96 + edw + 50), bh, shot, url, y0, tid="br-" + sid, cw=cw)
        o.append(br.html())
    return o, ed, br


def lines_of(lines, sel, start=0):
    i, L = rule(lines, sel, start)
    return L, list(range(i + 1, i + 1 + len(L)))


# a variable name with a typo
T = sample("e-typo")
L, N = lines_of(T, "header")
o, ed, br = errframe("e-typo", "변수 이름을 틀리면 값이 빈 채로 이겨요", L, N, "e-typo", 0)
k = [i for i, l in enumerate(L) if "bnad" in l][0]
o.append(edbox(ed, k, 1, RED2, 1))
o.append(edtag(ed, k, "철자가 달라요", RED2, 1, 24))
hb_ = B["e-typo"]["header"][0]
x_, y_, w_, h_ = br.box(hb_, 0)
o.append(obox(x_, y_, w_, h_, RED, fade(2), 5, dash=True, r=10))
o.append(tag(br.X(600), br.Y(150), "머리 띠 색이 없어요", RED, 2, 30, lead=False))
o.append(fix(96, 196 + ed.h + 50, "var(--bnad)", "var(--band)", 3, 30, 820))
o.append(note(96, 660, 820, "위에 다른 배경색을 적어 뒀어도 돌아오지 않아요. 이 줄이 이겼는데 꺼낼 값이 없어서 투명해져요.", SUB, 28, rise(3)))
o.append(caption("오류 메시지도 ⚠도 없어요. 대신 F12에서 없는 변수는 이름이 회색, 있는 변수는 파란색이에요.", 960, 4))
W("e-typo", o, "var 괄호 안의 이름을 --bnad로 잘못 적었어요. 그런 변수는 없지만 이 줄은 버려지지 않아요. 다른 배경색을 이긴 채로 남는데 꺼낼 값이 없어서 머리 띠의 배경이 투명해져요. 위에 #e5ecfa를 적어 뒀어도 그 색으로 돌아가지 않아요. color처럼 안쪽 태그가 물려받는 속성이면 부모의 글자색이 돼요. 오류 메시지는 없고, F12 Styles에 ⚠와 줄도 없어요. 대신 이름 색이 달라요. 없는 변수는 회색이고, 있는 변수는 파란색이에요. 색이 안 나오면 var 안의 이름과 :root의 이름을 한 글자씩 맞춰 봐요." + REAL + FONTN)

# a variable used without var()
T = sample("e-novar")
L, N = lines_of(T, "header")
o, ed, br = errframe("e-novar", "var( ) 없이 --band만 쓰면 잘못 적은 값이에요", L, N, None, 0)
k = [i for i, l in enumerate(L) if "background-color" in l][0]
o.append(edbox(ed, k, 1, RED2, 1))
NR = [r for r in LOG["eNovarRules"] if r["selector"] == "header"]
ph, prow, _ = pane(966, 196, 858, NR, 22, 34, "pane-novar", fade(2))
o.append(ph)
bad_i = [pi_ for pi_, pr in enumerate(NR[0]["props"]) if pr["state"] == "invalid"][0]
o.append(tag(966 + 520, 196 + prow[(0, bad_i)] + 17, "⚠ 값이 틀렸어요", RED, 2, 26))
o.append(fix(96, 196 + ed.h + 50, "background-color: --band;", "background-color: var(--band);", 3, 30))
o.append(note(96, 660, 1300, "이 줄은 통째로 버려져요. 위에 다른 배경색을 적어 뒀다면 그 색이 남아요. 값이 빈 채로 이기는 앞 장과 달라요.", SUB, 28, rise(3)))
o.append(caption("이번에는 F12 Styles에 ⚠와 줄이 그어져요. 변수는 꼭 var( )에 넣어 꺼내요.", 960, 4))
W("e-novar", o, "변수 이름만 적고 var로 감싸지 않으면 CSS는 --band를 색 이름으로 읽으려다 실패해요. 이번에는 F12 Styles에서 그 줄에 노란 경고 표시와 줄이 그어져요. 값을 잘못 적었다는 뜻이에요. 이 줄은 통째로 버려져서, 위에 적은 배경색이 있으면 그 색이 남아요. 이름을 틀린 앞 장은 줄이 이긴 채로 값만 비어서 위의 색도 안 나왔어요. 이 파일에는 다른 배경색이 없어서 두 장 모두 투명해 보여요. 변수를 꺼낼 때는 늘 var 괄호 안에 이름을 넣어요. 오른쪽 Styles 칸은 개발자 도구 프로토콜로 실제로 읽은 값으로 그린 그림이에요.")

# a variable declared inside header
T = sample("e-scope")
L1, N1 = lines_of(T, "header")
L2, N2 = lines_of(T, "footer")
kf = [i for i, l in enumerate(L2) if "var(--dark)" in l][0]
SL1, SN1 = L1[:3] + ["  ⋯", "}"], N1[:3] + ["", N1[-1]]
SL2, SN2 = [L2[0], "  ⋯", L2[kf], "  ⋯", "}"], [N2[0], "", N2[kf], "", N2[-1]]
o, ed, br = errframe("e-scope", "header에 적은 변수는 footer가 못 봐요", SL1 + ["⋯"] + SL2, SN1 + [""] + SN2, "e-scope", 1500, fs=28)
o.append(edbox(ed, 1, 1, RED2, 1))
o.append(edtag(ed, 1, ":root가 아니라 header 안", RED2, 1, 22))
kd = len(SL1) + 1 + 2
o.append(edbox(ed, kd, 1, OR2, 2))
fb_ = B["e-scope"]["footer"][0]
x_, y_, w_, h_ = br.box(fb_, 0)
o.append(obox(x_, y_, w_, h_, RED, fade(2), 5, dash=True, r=10))
o.append(tag(br.X(300), br.Y(fb_[1]) - 30, "바닥 띠 색이 없어요", RED, 2, 30, lead=False))
o.append(fix(96, 196 + ed.h + 50, "header { --dark }", ":root { --dark }", 3, 26, 820))
o.append(caption("변수는 적은 태그와 그 안쪽 태그만 봐요. 모두가 쓰는 변수는 :root에 적어요.", 960, 4))
W("e-scope", o, "--dark를 :root가 아니라 header 규칙 안에 옮겨 적었어요. 변수는 적은 태그와 그 안쪽 태그에서만 보여요. footer는 header 안에 있지 않으니 --dark를 찾지 못하고 바닥 띠 배경이 투명해져요. 흰 글자만 남아서 거의 안 보여요. 페이지 전체가 쓰는 변수는 맨 바깥 태그인 :root에 적어요." + REAL + FONTN)

# a space before :hover
T = sample("e-space")
L, N = lines_of(T, "nav a :hover")
o, ed, br = errframe("e-space", ":hover 앞을 띄우면 마우스를 올려도 그대로예요", L, N, "e-space", 0, fs=32)
o.append(edbox(ed, 0, 1, RED2, 1))
o.append(edtag(ed, 0, "a 뒤에 띄어쓰기", RED2, 1, 24))
na = B["e-space"]["navA"][1]
o.append(cursor(2, round(br.X(na[0] + na[2] / 2 + 8)), round(br.Y(na[1] + na[3] / 2 + 6))))
o.append(tag(br.X(na[0] + 120), br.Y(na[1] + 18), "올려도 그대로", RED, 2, 30))
o.append(fix(96, 196 + ed.h + 50, "nav a :hover {", "nav a:hover {", 3, 32, 820))
o.append(caption("띄어 쓰면 'a 안에 있는 태그에 마우스를 올렸을 때'라는 뜻이 돼요. a 안에는 태그가 없어요.", 960, 4))
W("e-space", o, "nav a와 :hover 사이를 한 칸 띄웠어요. 7강에서 배운 nav a처럼, 띄어쓰기는 안쪽 태그를 고르라는 뜻이에요. 그래서 a 안에 있는 태그 중 마우스가 올라간 것을 고르는데, 링크 안에는 글자만 있고 태그가 없어요. 고를 태그가 없으니 마우스를 올려도 아무 일도 없어요. 오류 메시지도 없어요. 쌍점은 앞 글자에 붙여 써요." + REAL + FONTN)

# transition only in :hover
T = sample("e-trans")
L1, N1 = lines_of(T, "nav a")
L2, N2 = lines_of(T, "nav a:hover")
o, ed, br = errframe("e-trans", "transition을 :hover에만 적으면 뗄 때는 툭 바뀌어요", L1 + L2, N1 + N2, None, 0, fs=26, edw=800)
kt = len(L1) + [i for i, l in enumerate(L2) if "transition" in l][0]
o.append(edbox(ed, kt, 1, RED2, 1))
o.append(edtag(ed, kt, "여기만", RED2, 1, 22))
for k, (lab, smp, c) in enumerate((("올릴 때 · :hover 규칙이 먹는 중", LOG["etrans"]["in"], GR), ("뗄 때 · :hover 규칙이 빠졌어요", LOG["etrans"]["out"], RED))):
    y = 220 + k * 250
    o.append(p(f"position:absolute;left:960px;top:{y}px;font-size:26px;font-weight:700;color:{c}", lab, rise(2 + k)))
    o.append(swatches(960, y + 48, smp, 16, 46, 6, rise(2 + k)))
o.append(fix(96, 196 + ed.h + 40, "nav a:hover { transition }", "nav a { transition }", 4, 26))
o.append(caption("뗄 때는 :hover 규칙이 빠지면서 그 안의 transition도 같이 빠져요. 원래 규칙에 적어요.", 960, 4))
W("e-trans", o, "transition을 nav a:hover 안에만 적었어요. 마우스를 올리면 :hover 규칙이 먹으니까 transition도 같이 먹어서 천천히 바뀌어요. 마우스를 떼면 :hover 규칙이 통째로 빠지면서 transition도 사라져서 한 장면 만에 툭 돌아가요. 오른쪽 칸은 실제 브라우저가 그린 색을 장면마다 읽은 거예요. transition은 원래 규칙인 nav a에 적어요.")

# @media at the top
T = sample("e-order")
EL = T[0:14]
o, ed, br = errframe("e-order", "@media를 맨 위에 두면 넓은 화면에서도 한 줄이에요", EL + ["⋯"], list(range(1, 15)) + [""], "e-order", 1240, 660, fs=24, edw=720)
o.append(edbox(ed, 0, 14, RED2, 1))
o.append(edtag(ed, 0, "파일 맨 위", RED2, 1, 22))
cb_ = B["e-order"]["cards"][0]
x_, y_, w_, h_ = br.box(cb_, 6)
o.append(obox(x_, y_, w_, h_, RED, fade(2), 5, dash=True, r=10))
o.append(tag(br.X(300), br.Y(cb_[1]) - 26, f"폭 1100px인데 카드가 한 줄에 하나", RED, 2, 28, lead=False))
o.append(fix(96, 196 + ed.h + 30, "@media를 맨 위에", "@media는 맨 아래에", 3, 26, 800))
o.append(caption("아래에 적은 기본 규칙이 @media를 덮어요. 그래서 6번 칸은 늘 맨 아래예요.", 975, 4))
W("e-order", o, "6번 칸 @media를 파일 맨 위로 옮겼어요. 폭이 1100px이라 @media (width >= 900px)의 조건은 맞아요. 그런데 아래에 적은 기본 규칙 .cards의 한 칸 설정이 같은 속성을 다시 적으니까 @media가 져요. 그래서 넓은 화면에서도 카드가 한 줄에 하나씩 서요. F12에서 보면 @media 안의 grid-template-columns에 줄이 그어져 있어요. @media는 늘 파일 맨 아래에 둬요." + REAL + FONTN)

# ---------- part 7: table borders ----------
o = [sec("x-table")] + head("실제 상황", "시간표에 선을 넣고 두 겹 선을 하나로 합쳐요", CSSC)
tb = B["end"]["table"][0]
tbd = B["table-double"]["table"][0]
X0, Y0, X1, Y1 = tb[0] - 14, tb[1] - 10, tb[0] + tbd[2] + 14, tb[1] + tbd[3] + 14
for k, (nm, lab, c) in enumerate((("table-double", "border-collapse가 없을 때 · 선이 두 겹", RED), ("end", "border-collapse: collapse", GR))):
    y = 196 + k * 370
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:26px;font-weight:700;color:{c}", lab, rise(k + 1) if k else ""))
    o.append(f'<div{rise(k + 1) if k else ""} style="position:absolute;left:96px;top:{y + 44}px;border-radius:12px;overflow:hidden;border:2px solid {LINE}">' + crop_xy(nm, X0, Y0, X1, Y1, 460) + '</div>')
ti, TBL = rule(S4, "table")
TL_ = S4[ti:ti + 8]
ed = Ed(640, 196, 1184, TL_, fname="style.css", fs=34, nums=list(range(ti + 1, ti + 9)), tid="ed-table", lh=1.5)
o.append(ed.html())
o.append(edbox(ed, 1, 1, GR2, 1))
o.append(edtag(ed, 1, "이웃 칸의 선을 하나로", GR2, 1, 26))
o.append(edtag(ed, 5, "칸마다 선과 안쪽 여백", "#9AA4B2", 1, 26))
o.append(why("border-collapse가 없으면 칸마다 테두리를 따로 그려서 선이 두 겹이 돼요.", 2))
W("x-table", o, "4강에서 만든 시간표에 선을 넣어요. th와 td에 테두리와 안쪽 여백을 주면 칸마다 상자가 생기는데, 이웃한 칸의 선이 따로 그려져서 두 겹으로 보여요. table에 border-collapse: collapse를 주면 맞닿은 선을 하나로 합쳐요. 선 색은 3파트에서 만든 --line 변수를 써요. 표를 꾸밀 때는 이 두 규칙을 같이 넣는다고 기억해 둬요." + REAL + FONTN)

# ---------- part 7: flex, grid or nothing ----------
o = [sec("x-layout")] + head("실제 상황", "flex, grid, 그냥 블록 중 무엇을 쓸지 다시 물어봐요", CSSC)
lb = Br(96, 190, 760, 790, "end", PROF, 0, tid="br-lay")
o.append(lb.html())
EBX = B["end"]
LAY = [("nav", "flex", OR, 1), ("sec1", "grid 칸 (main)", PUR, 2), ("aside", "grid 칸", PUR, 2), ("intro", "flex", OR, 1), ("sec2", "그냥 블록", GRAY, 3)]
for key, lab, c, od in LAY:
    bx = EBX[key][0]
    if key == "sec1":
        bx = EBX["main"][0]
    x_, y_, w_, h_ = lb.box(bx, 4)
    o.append(obox(x_, y_, w_, h_, c, fade(od), 4, dash=(c == PUR), r=8))
    o.append(p(f"position:absolute;left:{x_ + w_ - tw(lab, 20) * 0.9 - 30:.0f}px;top:{(y_ + h_ + 8) if key == "aside" else (y_ + 6):.0f}px;font-family:{SANS};font-size:20px;font-weight:700;color:#FFFFFF;background:{c};border-radius:6px;padding:1px 10px;white-space:nowrap", e(lab), fade(od)))
QS = [("한 줄로 나란히 놓나요?", "flex", "62", OR, "메뉴, 사진과 소개"), ("가로세로 칸으로 나누나요?", "grid", "63", PUR, "페이지 칸, 공부 일기 카드"), ("위에서 아래로 쌓기만 하나요?", "아무것도 안 써요", "6강 · 8강", GRAY, "글, 목록, 표")]
for i, (q, a, ch, c, ex) in enumerate(QS):
    y = 220 + i * 230
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:920px;top:{y}px;width:904px;height:200px;display:flex;flex-direction:column;justify-content:center;gap:10px;border-bottom:2px solid {LINE}">'
             + p(f"font-size:34px;font-weight:700;color:{INK}", e(q))
             + '<div style="display:flex;flex-direction:row;align-items:center;gap:18px">' + arrow(50) + chip(a, "#FFFFFF", c, 30) + p(f"font-size:24px;color:{GRAY}", e(ch)) + '</div>'
             + p(f"font-size:26px;color:{SUB}", "예: " + e(ex)) + '</div>')
o.append(caption("쓸 필요가 없는 곳에는 flex도 grid도 쓰지 않아요.", 975, 4, left=920, w=904))
W("x-layout", o, "10강에서 본 질문을 페이지 전체에 다시 걸어 봐요. 한 줄로 나란히 놓을 때는 flex예요. 메뉴와 사진 옆 소개가 그래요. 가로세로 칸으로 나눌 때는 grid예요. 본문과 옆 칸, 공부 일기 카드가 그래요. 위에서 아래로 쌓기만 할 때는 아무것도 쓰지 않아요. 블록 태그는 원래 그렇게 쌓이니까요. 할 줄 아는 것 칸이 그런 예예요. 쓸 필요가 없는 곳에 flex나 grid를 넣으면 규칙만 늘어요." + REAL + FONTN)

# ---------- part 7: the finished profile ----------
o = [sec("x-profile")] + head("실제 상황", f"프로필 완성: 여섯 칸, {len(S4)}줄", CSSC)
DW, DH = 1000, 790
dsc = DW / 1100
o.append(f'<div style="position:absolute;left:96px;top:190px;width:{DW}px;height:{DH}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
         + f'<div id="pan-d" style="position:absolute;left:0;top:0">{shotimg("end", 0, B["end"]["size"][1], DW)}</div></div>')
o.append(pan(1, "pan-d", -round(B["end"]["size"][1] * dsc - DH), 5000))
PW_, psc = 330, 330 / 390
o.append(f'<div style="position:absolute;left:1150px;top:190px;width:{PW_}px;height:{DH}px;border-radius:28px;overflow:hidden;background:#FFFFFF;border:8px solid #2A303C">'
         + f'<div id="pan-p" style="position:absolute;left:0;top:0">{shotimg("end-390", 0, B["end-390"]["size"][1], PW_ - 16, 390)}</div></div>')
o.append(pan(1, "pan-p", -round(B["end-390"]["size"][1] * (PW_ - 16) / 390 - DH + 16), 5000))
BK4 = blocks(S4)
for i, (t_, a, b, sels) in enumerate(BK4):
    y = 200 + i * 128
    o.append(f'<div{rise(2)}{DELAY(i * 80)} style="position:absolute;left:1530px;top:{y}px;width:294px;display:flex;flex-direction:column;gap:2px;border-bottom:2px solid {LINE};padding-bottom:10px">'
             + p(f"font-size:24px;font-weight:700;color:{INK};white-space:nowrap", f"{i + 1}. " + e(t_.split(":")[0].split(" (")[0]))
             + p(f"font-size:20px;color:{GRAY}", f"{a + 1}–{b + 1}줄") + '</div>')
o.append(caption(f"처음 {len(S0)}줄에서 화면은 그대로, 변수와 마우스 반응과 표 선까지 더했어요.", 1000, 3, w=1728))
W("x-profile", o, f"완성한 프로필이에요. 넓은 화면은 본문과 옆 칸 두 칸, 휴대폰 폭은 한 줄이에요. 메뉴와 카드는 마우스를 올리면 반응하고, 시간표에는 선이 생겼어요. style.css는 변수, 기본, 머리와 메뉴, 본문, 옆 칸과 바닥, 화면 폭 여섯 칸으로 {len(S4)}줄이에요. 처음 {len(S0)}줄보다 짧은데 할 수 있는 건 더 많아요. 두 화면은 천천히 아래로 내려가며 페이지 전체를 보여 줘요." + REAL + FONTN)

# ---------- part 7: cafe ----------
CF = open(os.path.join(HERE, "..", "examples", "cafe-site", "style.css")).read().rstrip("\n").split("\n")
ci, CROOT = rule(CF, ":root")
PROOT = {l.split(":")[0].strip(): l.split(":")[1].strip() for l in ROOT4[1:-1]}
o = [sec("x-cafe")] + head("실제 상황", "카페 하루도 같은 여섯 칸에 변수 값만 달라요", CSSC)
cbw = Br(96, 190, 660, 790, "cafe", "127.0.0.1:3000/index.html", 0, tid="br-cafe", title="카페 하루")
o.append(cbw.html())
cpw = Br(790, 190, 270, 790, "cafe-390", "폭 390px", 0, tid="br-cafe-p", cw=390)
o.append(cpw.html())
ed = Ed(1100, 190, 724, CROOT, fname="style.css", fs=28, nums=list(range(ci + 1, ci + 1 + len(CROOT))), tid="ed-cafe", lh=1.5, folder="cafe-site")
o.append(ed.html())
for k, l in enumerate(CROOT[1:-1]):
    nm_, val = l.split(":")[0].strip(), l.split(":")[1].strip()
    if PROOT.get(nm_) != val:
        x, yy, w, h = ed.band(k + 1)
        o.append(f'<div{fade(1)} style="position:absolute;left:{x - 18:.0f}px;top:{yy + 4:.0f}px;width:8px;height:{h - 8:.0f}px;border-radius:4px;background:{OR2}"></div>')
o.append(label(1100, 190 + ed.h + 24, "주황 표시는 프로필과 값이 다른 줄이에요", OR, 26, fade(1)))
o.append(label(1100, 190 + ed.h + 70, "--point는 카페에만 있는 행사 칸 색이에요", SUB, 24, fade(1)))
o.append(caption("칸 순서와 규칙 모양을 한 번 정해 두면 다른 페이지도 같은 틀로 만들어요.", 1000, 2, w=1728))
W("x-cafe", o, "카페 하루 첫 페이지도 같은 여섯 칸으로 정리했어요. :root의 변수 이름은 프로필과 거의 같고 값만 갈색 계열로 바꿨어요. 행사 칸에 쓰는 --point 하나만 카페에 더했어요. 메뉴 카드는 10강의 grid 세 칸이고 대표 메뉴는 두 칸을 차지해요. 휴대폰 폭에서는 한 줄로 서요. 한 번 정한 틀을 다른 페이지에 그대로 쓰면 어디에 무엇이 있는지 바로 찾아가요." + REAL + FONTN)

# ---------- part 7: a template for a new page ----------
TPL = ["/* 1. 변수: 색과 크기를 한곳에 */", ":root {", "  --main: #2459c9;", "  --text: #1d2330;", "  --gap: 24px;", "}", "/* 2. 기본: 모든 태그와 body */", "* {", "  box-sizing: border-box;", "}",
       "/* 3. 머리와 메뉴 */", "/* 4. 본문 */", "/* 5. 옆 칸과 바닥 */", "/* 6. 화면 폭: 항상 맨 아래 */", "@media (width >= 600px) {", "}", "@media (width >= 900px) {", "}"]
o = [sec("x-new")] + head("실제 상황", "새 페이지는 빈 칸 여섯 개부터 만들어요", CSSC)
ed = Ed(96, 196, 900, TPL, fname="style.css", fs=26, nums=list(range(1, len(TPL) + 1)), tid="ed-new", lh=1.42, folder="new-page")
o.append(ed.html())
CK = [("변수부터 정해요", "색, 간격, 모서리"), ("화면 위에서 아래 순서로 적어요", "머리, 본문, 옆 칸, 바닥"), ("같은 선택자는 한 번만 적어요", "고칠 때는 있던 규칙을 찾아 고쳐요"), ("@media는 맨 아래에 둬요", "다 쓰면 폭 390에서 줄 그어진 값을 찾아 지워요")]
for i, (t_, s_) in enumerate(CK):
    y = 220 + i * 175
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:1060px;top:{y}px;width:764px;height:150px;display:flex;flex-direction:row;align-items:center;gap:26px;border-bottom:2px solid {LINE}">'
             + num(i + 1, MAG, 40) + '<div style="display:flex;flex-direction:column;gap:6px">' + p(f"font-size:32px;font-weight:700;color:{INK}", e(t_)) + p(f"font-size:24px;color:{SUB}", e(s_)) + '</div></div>')
o.append(caption("이 틀은 README 실습에 있어요. 복사해서 시작해요.", 975, 5, left=1060, w=764))
W("x-new", o, "새 페이지를 만들 때는 빈 칸 여섯 개를 먼저 적고 시작해요. 변수를 먼저 정하고, 화면 위에서 아래 순서로 규칙을 채워요. 이미 있는 선택자는 새로 적지 말고 있던 규칙을 찾아 고쳐요. 화면 폭 규칙은 늘 맨 아래예요. 다 쓰고 나면 F12 기기 툴바로 폭을 390에 맞추고 줄이 그어진 값이 있는지 봐요. 이때 그어진 값은 지워도 돼요. 넓은 창에서는 @media에 진 휴대폰용 값에도 줄이 그어지니 지우지 않아요. 이 틀은 README 실습에도 넣어 뒀어요.")

# ---------- closing ----------
o = [sec("trouble")] + head("정리", "막히면 이 표를 봐요", CSSC)
TR = [("고쳤는데 화면이 그대로예요", "아래에 같은 선택자가 또 있어요", "F12에서 줄 그어진 값 찾기"), ("변수 색이 안 나와요", "var( ) 안 이름이 틀렸거나 var( )가 없어요", "var(--band)"),
      ("한 곳에서만 변수가 안 먹어요", "변수를 :root가 아닌 태그에 적었어요", ":root { --dark: … }"), ("마우스를 올려도 그대로예요", ":hover 앞을 띄었어요", "nav a:hover"),
      ("뗄 때만 툭 바뀌어요", "transition이 :hover 안에만 있어요", "nav a { transition: … }"), ("넓은 화면인데 한 줄이에요", "@media가 기본 규칙보다 위에 있어요", "@media는 맨 아래")]
for j, h_ in enumerate(["이렇게 보이면", "이래서예요", "이렇게 고쳐요"]):
    o.append(p(f"position:absolute;left:{[96, 700, 1300][j]}px;top:200px;font-size:28px;font-weight:700;color:{GRAY}", h_))
for i, (a, b, c) in enumerate(TR):
    y = 270 + i * 120
    o.append(f'<div{rise(1)}{DELAY(i * 80)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:100px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 22}px;width:580px;font-size:30px;font-weight:700;color:{RED};word-break:keep-all", e(a), rise(1) + DELAY(i * 80)))
    o.append(p(f"position:absolute;left:700px;top:{y + 22}px;width:570px;font-size:28px;color:{INK};word-break:keep-all", e(b), rise(1) + DELAY(i * 80)))
    o.append(p(f"position:absolute;left:1300px;top:{y + 22}px;width:524px;font-family:{MONO};font-size:26px;font-weight:700;color:{GR};word-break:keep-all", e(c), rise(1) + DELAY(i * 80)))
W("trouble", o, "막히면 이 표를 봐요. 고쳤는데 그대로면 아래에 같은 선택자가 또 있는지 F12로 봐요. 변수 색이 안 나오면 var 안의 이름을 맞춰 보고, 한 곳에서만 안 되면 변수를 :root에 적었는지 봐요. 마우스 반응이 없으면 :hover 앞 띄어쓰기, 뗄 때만 툭 바뀌면 transition 자리를 봐요. 넓은 화면인데 한 줄이면 @media가 맨 아래에 있는지 봐요. 모두 오류 메시지 없이 화면으로만 알 수 있는 문제예요.")

o = [sec("recap")] + head("정리", "7강부터 12강까지 CSS 여섯 챕터를 한 장에 모았어요", CSSC)
RC = [("7", "글자와 색", "color, font-size, 선택자", "h1 { color: #2459c9; }"), ("8", "박스 모델", "padding, margin, border", "padding: 16px 20px;"),
      ("9", "flex", "한 줄로 나란히", "display: flex;"), ("10", "grid", "가로세로 칸", "grid-template-columns: repeat(3, 1fr);"),
      ("11", "화면 폭", "@media, rem, max-width: 100%", "@media (width >= 600px)"), ("12", "정리와 변수", ":root, var(), :hover, transition", "color: var(--main);")]
for i, (ch, t_, d, ex) in enumerate(RC):
    y = 200 + i * 118
    o.append(f'<div{rise(1)}{DELAY(i * 80)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:100px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             + p(f"width:60px;height:60px;flex:none;border-radius:50%;background:{CH[ch]};color:#FFFFFF;font-size:24px;font-weight:900;line-height:60px;text-align:center", ch)
             + p(f"width:250px;font-size:32px;font-weight:700;color:{CH[ch]}", e(t_))
             + p(f"flex:1;font-size:28px;color:{INK}", e(d))
             + p(f"width:680px;font-family:{MONO};font-size:26px;font-weight:700;color:{CH[ch]};background:{CHBG[ch]};border-radius:10px;padding:8px 18px;white-space:nowrap", e(ex)) + '</div>')
o.append(caption("CSS는 여기까지예요. 다음 자바스크립트 1강부터는 자바스크립트로 화면을 움직여요.", 960, 2))
W("recap", o, "CSS 여섯 챕터를 정리해요. 7강은 글자와 색, 8강은 상자, 9강은 한 줄 배치, 10강은 칸 나누기, 11강은 화면 폭에 맞추기, 12강은 파일 정리와 변수, 마우스 반응이에요. 같은 프로필 페이지를 여섯 챕터 동안 키웠어요. 다음 자바스크립트 1강부터는 자바스크립트를 배워요. 자바스크립트 8강에서 자바스크립트로 class를 붙이고 뗄 때, 오늘처럼 모양은 CSS에 두고 이름만 바꿔요.")

SHEET = ["/* 변수 */", ":root {", "  --main: #2459c9;", "  --gap: 24px;", "}", "h1 {", "  color: var(--main);", "}", "", "/* 마우스 반응 */", "nav a {", "  transition: background-color 0.2s;", "}", "nav a:hover {", "  background-color: var(--main);", "}", "", "/* 넓은 화면 */", "@media (width >= 900px) {", "  :root {", "    --gap: 32px;", "  }", "}"]
o = [sec("cheatsheet")] + head("한 장 요약", "12강에서 쓴 문법 한눈에 보기", CSSC)
ed = Ed(96, 190, 900, SHEET, fname="style.css", fs=23, nums=list(range(1, len(SHEET) + 1)), tid="ed-sheet", lh=1.36)
o.append(ed.html())
SH = [("--이름: 값;", ":root 안에 변수 만들기"), ("var(--이름)", "변수 꺼내 쓰기"), ("선택자:hover", "마우스를 올린 동안만"), ("transition: 속성 0.2s;", "원래 규칙에, 바뀔 때 천천히"), ("border-collapse: collapse;", "표 선을 한 겹으로"), ("/* 주석 */", "Ctrl+/ (Mac Cmd+/)")]
for i, (k_, d) in enumerate(SH):
    y = 200 + i * 128
    o.append(f'<div style="position:absolute;left:1050px;top:{y}px;width:774px;height:110px;display:flex;flex-direction:column;justify-content:center;gap:6px;border-bottom:2px solid {LINE}">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{MAG}", e(k_)) + p(f"font-size:26px;color:{SUB}", e(d)) + '</div>')
W("cheatsheet", o, "오늘 쓴 문법을 한 장에 모았어요. 변수는 :root에 빼기 두 개 이름으로 만들고 var로 꺼내요. 마우스 반응은 선택자 뒤에 :hover를 붙이고, 천천히 바뀌게 하려면 원래 규칙에 transition을 적어요. 표 선은 border-collapse로 한 겹으로 합쳐요. 변수 값은 @media 안에서 바꿀 수 있어요. 왼쪽 코드를 새 페이지에 복사해서 써도 돼요.")

# ---------- order and toc ----------
want = ["cover", "toc", "setup", "why", "why-map", "big", "smallest",
        "order", "merge", "same", "comments",
        "var-why", "var-basic", "var-names", "var-theme", "var-media",
        "hover", "hover-card", "transition", "nest",
        "f12-strike", "f12-steps",
        "e-typo", "e-novar", "e-scope", "e-space", "e-trans", "e-order",
        "x-table", "x-layout", "x-profile", "x-cafe", "x-new",
        "trouble", "recap", "cheatsheet"]
assert sorted(want) == sorted(ORDER), (set(want) ^ set(ORDER))
ORDER[:] = want
SECTIONS.update({"intro": {"description": "들어가기", "start": "cover"}, "p1": {"description": "왜 필요한가와 큰 그림", "start": "why"}, "p2": {"description": "style.css 정리하기", "start": "order"},
                 "p3": {"description": "CSS 변수", "start": "var-why"}, "p4": {"description": "마우스에 반응하기", "start": "hover"}, "p5": {"description": "F12로 규칙 찾기", "start": "f12-strike"},
                 "p6": {"description": "오류와 함정", "start": "e-typo"}, "p7": {"description": "실제 상황", "start": "x-table"}, "end": {"description": "정리", "start": "trouble"}})
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts_ = [("Lightbulb", BL, "왜 필요한가와 큰 그림", "why", "smallest"), ("Archive", OR, "style.css 정리하기", "order", "comments"), ("Code", PUR, "CSS 변수", "var-why", "var-media"),
          ("Star", GR, "마우스에 반응하기", "hover", "nest"), ("Search", TEAL, "F12로 규칙 찾기", "f12-strike", "f12-steps"), ("Warning", RED, "오류와 함정", "e-typo", "e-order"), ("Book", MAG, "실제 상황", "x-table", "x-new")]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b) in enumerate(parts_):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 160
    t.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:140px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:64px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:48px;height:48px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{page[a]}–{page[b]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:{96 + 884}px;top:{210 + 3 * 160 + 40}px;width:844px;font-size:28px;line-height:1.5;color:{SUB}">{page["setup"]}쪽은 준비, {page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때와 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 고쳐도 안 바뀌는 장면과 흩어진 규칙을 보고, 2파트에서 파일을 다섯 칸으로 정리해요. 3파트는 CSS 변수, 4파트는 마우스 반응이에요. 5파트는 F12로 진 규칙을 찾는 법, 6파트는 오류 메시지 없이 화면만 이상한 여섯 가지예요. 7파트에서 시간표 선을 넣고 프로필과 카페 하루를 완성해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-19T09:00:00Z"}, "lists": "css", "title": "CSS 정리와 마무리", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
