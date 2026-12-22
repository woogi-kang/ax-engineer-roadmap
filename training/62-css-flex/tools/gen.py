"""Generates every slide of the CSS flex deck (9강) and slides/deck.json.

Story: chapter 61 ended with a centered profile column, but the menu still stands as a bulleted list and the blog cards
stack one under another. Narrowing a card to 200px does not move it next to the first (a block keeps its line). Part 1:
the stuck scene, the parent/child picture with the main and cross axis, the smallest example (one display: flex). Part 2:
what the parent decides (defaults, gap, justify-content, align-items, flex-direction, flex-wrap). Part 3: flex: 1 on the
child, and which property goes on which box. Part 4: the profile, stage by stage (menu row, list-style, photo and text,
cards with flex: 1, F12's flex badge). Part 5: 61's block stacking against flex. Part 6: five quiet mistakes. Part 7:
카페 하루's header, a wrapping menu board of column cards, the whole page. Then trouble, recap (next: 63 grid), cheat sheet.

Every browser picture is a real Chromium screenshot (tools/shots.js, served at 127.0.0.1:3000 like Live Preview). Each CSS
stage of the profile (tools/stages/s0.css to s5.css, s5 is examples/profile/style.css) is loaded for its own screenshot,
and the small practice pages are tools/samples/*.html (tools/make_samples.py). Computed values the notes quote are in
tools/out/shots.log. F12's Elements panel is drawn, and the notes say so.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, SKILL.md and references/craft, framing, motion, teaching,
choreography, annotations, verify, review read for this deck):
1. one focal object per slide: the browser window or the axis picture; the rest small (framing.md 1)
2. one color per role on every slide: parent (flex container) blue, child (flex item) orange, main axis green, cross axis
   magenta, gap teal (craft.md, Color and looks)
3. a comparison changes one thing (teaching.md, Making a comparison): the same page before and after one rule
4. say it once: the notes carry the explanation, the slide keeps one caption at most (craft.md, Restraint)
5. no empty bands: browser windows are sized to the content they show (craft.md, Restraint; framing.md 4)
6. labels sit on the picture with leader tags, not in cards (annotations.md)
7. things that arrive keep their place: items rise into the row in reading order, 60-80ms apart (motion.md, Pace)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from highlight import _svg
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "out")
BOXES = json.load(open(os.path.join(SHOTS, "boxes.json")))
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
        self.gut = gutter or int(fs * 0.6 * len(str(start + len(lines) - 1)) + 44)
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
               + p(f"font-family:{SANS};font-size:22px;font-weight:700;color:#E8590C", "&lt;/&gt;")
               + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(self.fname)) + '</div>'
               + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(self.folder)) + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:{ED_BG};border-radius:16px;overflow:hidden;display:flex;flex-direction:column">'
                + tab + f'<div style="padding:{ED_PAD}px 0;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


# ---------- browser window with a real Chromium screenshot ----------
BR_BAR = 62
SHOT_W = 900      # css width the screenshots were taken at (deviceScaleFactor 2)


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

# ---------- the four layers: one color each, every slide ----------
LC = {"content": (BL, "#DCE6FA", "#8FAEEA"), "padding": (GR, "#D8EFE3", "#8CCBA9"), "border": (PUR, "#E4DCF6", PUR), "margin": (OR, "#F7E9CF", "#E0B268")}
LK = {"content": "content", "padding": "padding", "border": "border", "margin": "margin"}
KO = {"content": "내용", "padding": "안쪽 여백", "border": "테두리", "margin": "바깥 여백"}


def _rect(x, y, w, h, color, bg, attrs="", dash=False, bw=0, r=10, extra=""):
    b = f"border:{bw}px {'dashed' if dash else 'solid'} {color};" if bw else ""
    return f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;background:{bg};{b}border-radius:{r}px;{extra}"></div>'


def boxes4(x, y, w, h, m=76, b=40, pd=76, attrs=None, labels=True, fs=26, content=None, nums=None, numfs=26):
    """Four nested rectangles drawn as siblings (margin, border, padding, content from the back to the front) so each one can
    enter on its own step. attrs(name) gives the data-build-in for a layer; nums gives (name, text) per side."""
    at = attrs or (lambda k: "")
    out = []
    ix = {"margin": 0, "border": m, "padding": m + b, "content": m + b + pd}
    for k in ("margin", "border", "padding", "content"):
        c, bg, edge = LC[k]
        o = ix[k]
        out.append(_rect(x + o, y + o, w - 2 * o, h - 2 * o, c, bg if k != "border" else "#B9A6EA", at(k), dash=(k == "margin"), bw=3 if k == "margin" else 0, r=14 if k == "margin" else 6))
        if labels:
            t = {"margin": o + 10, "border": o + (b - fs) / 2 - 2, "padding": o + 8, "content": None}[k]
            if t is not None:
                out.append(p(f"position:absolute;left:{x + o + 18:.0f}px;top:{y + t:.0f}px;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.2;color:{c if k != 'border' else '#FFFFFF'}", e(LK[k]), at(k)))
    if content is not None:
        cx, cy, cw, ch = x + ix["content"], y + ix["content"], w - 2 * ix["content"], h - 2 * ix["content"]
        out.append(f'<div{at("content")} style="position:absolute;left:{cx:.0f}px;top:{cy:.0f}px;width:{cw:.0f}px;height:{ch:.0f}px;display:flex;align-items:center;justify-content:center">' + content + '</div>')
    if nums:
        for k, side, txt in nums:
            o = ix[k]
            band = {"margin": m, "border": b, "padding": pd}[k]
            c = LC[k][0] if k != "border" else "#FFFFFF"
            wd, ht = w - 2 * o, h - 2 * o
            if side == "t":
                px_, py_ = x + o + wd / 2, y + o + band / 2
            elif side == "b":
                px_, py_ = x + o + wd / 2, y + o + ht - band / 2
            elif side == "l":
                px_, py_ = x + o + band / 2, y + o + ht / 2
            else:
                px_, py_ = x + o + wd - band / 2, y + o + ht / 2
            out.append(p(f"position:absolute;left:{px_ - 40:.0f}px;top:{py_ - numfs * 0.62:.0f}px;width:80px;text-align:center;font-family:{MONO};font-size:{numfs}px;font-weight:700;line-height:1.2;color:{c}", e(txt), at(k)))
    return "".join(out)


# ---------- CSS in the editor (54's Dark Modern colors) ----------
CS = {"sel": "#D7BA7D", "prop": "#9CDCFE", "num": "#B5CEA8", "kw": "#CE9178", "col": "#CE9178", "punct": "#CCCCCC", "com": "#6A9955"}


def cval(v):
    out = []
    for t in re.split(r"(\s+|,)", v):
        if not t:
            continue
        if t.isspace() or t == ",":
            out.append(e(t).replace(" ", "&#160;"))
        elif re.match(r"^-?[\d.]+(px|%|em|rem)?$", t):
            out.append(f'<span style="color:{CS["num"]}">{e(t)}</span>')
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
        return sp + f'<span style="color:{CS["sel"]}">{e(s[:-1].rstrip() if s.endswith("{") else s)}</span>' + (f'<span style="color:{CS["punct"]}">&#160;{{</span>' if s.endswith("{") else "")
    m = re.match(r"^([a-z-]+):\s*(.*?);?$", s)
    if m:
        semi = f'<span style="color:{CS["punct"]}">;</span>' if s.endswith(";") else ""
        return sp + f'<span style="color:{CS["prop"]}">{m.group(1)}</span><span style="color:{CS["punct"]}">:&#160;</span>{cval(m.group(2))}{semi}'
    return sp + f'<span style="color:{CS["punct"]}">{e(s)}</span>'


SYNFN = csyn
SHOTS_LOG = open(os.path.join(SHOTS, "shots.log")).read()


def cssfile(name, start=1, end=None):
    ln = open(os.path.join(HERE, "stages", name + ".css")).read().rstrip("\n").split("\n")
    return ln


def csel(lines, pat):
    """The lines of the first rule whose selector line contains pat (up to the closing brace)."""
    for i, l in enumerate(lines):
        if l.strip().endswith("{") and pat in l:
            j = i
            while lines[j].strip() != "}":
                j += 1
            return lines[i:j + 1]
    raise KeyError(pat)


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



FONTN = " 리눅스에서 찍어서 맑은 고딕 대신 리눅스의 한글 글꼴로 보여요. 글자 모양만 다르고 배치는 같아요."
SAMPLEN = " 연습 페이지는 상자가 보이도록 부모에 파란 점선, 자식에 주황 배경을 준 거예요."
B = BOXES
PROF = "127.0.0.1:3000/index.html"
CAFE = "127.0.0.1:3000/index.html"
LOGJ = lambda k: json.loads(re.search(r"### " + re.escape(k) + r"\n(.*)", SHOTS_LOG).group(1))
S1NAV, NOWRAP, TYPO, CARDW = LOGJ("s1 nav"), LOGJ("nowrap widths"), LOGJ("typo"), LOGJ("card widths")
CHROMIUM = re.search(r"### chromium\n(.*)", SHOTS_LOG).group(1).strip()

CON, ITEM, MAX, CRX, GAPC = BL, OR, GR, MAG, TEAL          # parent, child, main axis, cross axis, gap
CONBG, ITEMBG, MAXBG, CRXBG, GAPBG = "#E5ECFA", "#F7E9CF", "#E6F4EC", "#F6E7EF", "#E2F2F3"


def why(text, order=None):
    """'왜 이렇게 쓰나요?' box, bottom left on every slide (the bottom-right corner is the copyright line)."""
    at = rise(order) if order else ' data-build-in="rise"'
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:970px;height:66px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:20px;padding:0 28px 0 12px;background:#FFFFFF;border:2px solid #C9D6F2;border-radius:33px">'
            + p(f"flex:none;height:44px;padding:0 18px;border-radius:22px;background:{CSSC};color:#FFFFFF;font-size:23px;font-weight:700;line-height:44px;white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(text)) + '</div>')


def brs(name, left, top, w, y0, y1, tid, url="127.0.0.1:3000/flex.html", title=""):
    """A browser window sized to the css rows y0..y1 of a screenshot (no empty band under the content)."""
    s = w / SHOT_W
    return Br(left, top, w, round(BR_BAR + (y1 - y0) * s), name, url, y0, tid=tid, title=title)


def cssed(left, top, w, lines, fs=30, tid=None, h=None, lh=1.5, start=1, fname="style.css", folder="profile", la=None):
    return Ed(left, top, w, lines, fname=fname, fs=fs, nums=list(range(start, start + len(lines))), tid=tid, lh=lh, h=h, folder=folder, line_attrs=la)


def capl(y, text, color=GRAY, order=None, x=None, size=24):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", e(text), fade(order) if order else "")


def mini(x, y, w, h, n=3, labels=("커피", "차", "디저트"), mode="row", order=None, fs=26, itemw=None, gap=16, align="flex-start", justify="flex-start", tall=None, attrs=""):
    """A flex container drawn with the same CSS it teaches (the drawing is real flex in the slide)."""
    at = attrs or (rise(order) if order else "")
    items = []
    for i in range(n):
        hh = f"height:{tall[i]}px;" if tall else ""
        ww = f"width:{itemw}px;" if itemw else ""
        items.append(f'<div style="{ww}{hh}box-sizing:border-box;background:{ITEMBG};border:3px solid {ITEM};border-radius:10px;padding:8px 18px;font-size:{fs}px;font-weight:700;color:{INK};white-space:nowrap">{e(labels[i])}</div>')
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:4px dashed {CON};border-radius:14px;padding:14px;'
            f'display:flex;flex-direction:{mode};gap:{gap}px;align-items:{align};justify-content:{justify}">' + "".join(items) + '</div>')


def axis(x1, y1, x2, y2, color, order=None, width=6, label_=None, lx=0, ly=0, fs=28):
    """A straight arrow (drawn with the pen on its step) and its name."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 22 * math.cos(a - 0.45), y2 - 22 * math.sin(a - 0.45)
    hx2, hy2 = x2 - 22 * math.cos(a + 0.45), y2 - 22 * math.sin(a + 0.45)
    out = _svg(order or 1, f'<path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f} M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/>', color, width)
    if label_:
        out += label(lx, ly, label_, color, fs, fade(order) if order else "")
    return out


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · HTML과 CSS 9강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">flex로<br>가로 배치하기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">부모에 display: flex 한 줄이면<br>자식들이 한 줄로 서요</p>']
cov.append(f'<div style="position:absolute;left:1140px;top:250px;width:660px;height:580px;background:#FFFFFF;border-radius:24px"></div>')
cov.append(f'<div style="position:absolute;left:1190px;top:300px;width:560px;height:300px;box-sizing:border-box;border:5px dashed {CON};border-radius:16px;padding:22px;display:flex;flex-direction:row;gap:20px;align-items:center">'
           + "".join(f'<div{rise(2)}{DELAY(i * 80)} style="flex:1;height:200px;box-sizing:border-box;background:{ITEMBG};border:4px solid {ITEM};border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:700;color:{INK}">{t}</div>' for i, t in enumerate(["홈", "소개", "연락처"])) + '</div>')
cov.append(p(f"position:absolute;left:1190px;top:640px;font-family:{MONO};font-size:34px;font-weight:700;color:{CON}", "display: flex;", rise(3)))
cov.append(f'<div{rise(3)} style="position:absolute;left:1190px;top:720px;width:560px;height:6px;background:{MAX};border-radius:3px"></div>')
cov.append(p(f"position:absolute;left:1190px;top:744px;font-size:28px;font-weight:700;color:{MAX}", "자식들이 이 방향으로 줄을 서요 →", rise(3)))
cov.append(shine(4, "cov-h1"))
W("cover", cov, "부모 상자에 display: flex 한 줄을 쓰면 그 안의 자식 상자들이 가로 한 줄로 서요. 8강에서 페이지를 가운데 칼럼으로 다듬었지만 메뉴는 아직 세로 목록이고, 공부 일기 카드도 아래로만 쌓여요. 오늘은 flex로 메뉴, 사진과 글, 카드를 가로로 놓아요. 고치는 파일은 style.css가 거의 전부이고, index.html에는 묶는 div 두 개만 더해요.")
ORDER.append("toc")

# ---------- setup ----------
o = [sec("setup")] + head("들어가기", "8강의 profile 폴더를 이어 쓰고 묶음 div 두 개를 더해요", WEB)
TREE = [("profile/", INK, 0, True, None), ("images/", GRAY, 1, True, None), ("me.png", GRAY, 2, False, "3강 사진"),
        ("index.html", WEB, 1, False, "div 두 개 더하기"), ("style.css", WEB, 1, False, "오늘 고칠 파일")]
for i, (n_, c_, d, folder, t_) in enumerate(TREE):
    y = 230 + i * 80
    s_ = ("▸ " if folder else "") + n_
    o.append(p(f"position:absolute;left:{96 + d * 56}px;top:{y}px;font-family:{MONO};font-size:32px;font-weight:700;line-height:64px;color:{c_};white-space:nowrap", e(s_), (rise(1) + DELAY(i * 60)) if i else ""))
    if t_:
        o.append(tag(96 + d * 56 + tw(s_, 32) + 30, y + 32, t_, WEB if c_ == WEB else GRAY, 1, 26))
HT = ['<section>', '  <h2>소개</h2>', '  <div class="intro">', '    <img src="images/me.png" … />', '    <p>터미널부터 시작해서 …</p>', '  </div>', '</section>',
      '<section>', '  <h2>공부 일기</h2>', '  <div class="cards">', '    <article>…</article>', '    <article>…</article>', '    <article>…</article>', '  </div>', '</section>']
ed = Ed(880, 190, 944, HT, fname="index.html", fs=26, nums=list(range(22, 29)) + [75, 76, 77, 78, 82, 86, 90, 91], tid="ed-setup", lh=1.45, folder="profile")
SYNFN = syn
o.append(ed.html())
SYNFN = csyn
for (a_, n_), c_, k in (((2, 4), BL, 2), ((9, 5), OR, 3)):
    o.append(tint(k, *ed.band(a_, n_), c_, 0.28))
o.append(tag(ed.left + ed.gut + tw('  <div class="intro">', 26) + 24, ed.cy(2), "사진과 글을 한 묶음으로", BL, 2, 26))
o.append(tag(ed.left + ed.gut + tw('  <div class="cards">', 26) + 24, ed.cy(9), "카드 세 장을 한 묶음으로", OR, 3, 26))
o.append(note(96, 680, 720, "공부 일기에 글 두 개를 더 써서 카드가 세 장이에요. div는 6강에서 본 뜻 없는 상자예요. 가로로 놓을 자식들을 한 부모로 묶으려고 써요.", SUB, 28, rise(4)))
W("setup", o, "8강에서 만든 profile 폴더를 그대로 써요. index.html에는 div 두 개만 더해요. 소개의 사진과 글을 class가 intro인 div로 감싸고, 공부 일기 글 세 개를 class가 cards인 div로 감싸요. 공부 일기 글은 두 개를 더 써서 세 개가 됐어요. flex는 부모 하나 안의 자식들을 줄 세우는 규칙이라, 줄 세울 것들을 먼저 한 부모로 묶어 두는 거예요. 두 묶음 사이에는 할 줄 아는 것과 시간표가 있어서 줄 번호가 28에서 75로 건너뛰어요. 나머지는 모두 style.css에 써요.")

# ---------- why ----------
o = [sec("why")] + head("왜 필요한가", "카드를 200px로 줄였는데도 옆으로 안 가요", CSSC)
bw1 = Br(96, 196, 760, round(BR_BAR + 136 * 760 / 520), "profile-sw", PROF, 0, tid="br-why1", cw=520)
o.append(bw1.html())
art = B["profile-sw"]["article"]
bw2 = Br(96, 196 + bw1.h + 30, 760, round(BR_BAR + 388 * 760 / 640), "profile-sw", PROF, art[0][1] - 12, tid="br-why2", cw=640)
o.append(bw2.html())
lis = B["profile-sw"]["li"]
x_, y_, w_, h_ = bw1.box([lis[0][0] - 24, lis[0][1], 120, lis[2][1] + lis[2][3] - lis[0][1]], 6)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
for k, a in enumerate(art[:2]):
    x_, y_, w_, h_ = bw2.box(a, 6)
    o.append(box(2, round(x_), round(y_), round(w_), round(h_), RED, 5, 12))
x_, y_, w_, h_ = bw2.box([art[0][0] + 216, art[0][1], 640 - art[0][0] - 216 - 14, art[0][3]], 0)
o.append(f'<div{fade(3)} style="position:absolute;left:{x_:.0f}px;top:{y_:.0f}px;width:{w_:.0f}px;height:{h_:.0f}px;border:4px dashed {RED};border-radius:12px;background:rgba(163,49,49,0.06)"></div>')
o.append(p(f"position:absolute;left:{x_:.0f}px;top:{y_ + h_ / 2 - 44:.0f}px;width:{w_:.0f}px;text-align:center;font-size:30px;font-weight:700;line-height:1.4;color:{RED}", "자리가 남는데<br>비어 있어요", fade(3)))
PAINS = [("메뉴가 점 찍힌 세로 목록이에요", RED), ("article에 width: 200px을 줬는데 카드가 아래로 쌓여요", RED), ("블록 상자는 폭이 좁아도 한 줄을 혼자 차지해요", INK)]
for i, (t_, c_) in enumerate(PAINS):
    y = 260 + i * 210
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:940px;top:{y}px;width:884px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + num(i + 1, c_ if c_ != INK else CON, 44) + p(f"font-size:36px;font-weight:700;line-height:1.35;color:{INK};word-break:keep-all", e(t_)) + '</div>')
o.append(f'<div{rise(4)} style="position:absolute;left:940px;top:860px;width:884px">' + p(f"font-size:30px;line-height:1.5;color:{SUB};word-break:keep-all", "8강에서 배운 width와 margin만으로는 옆자리에 못 놓아요. 옆으로 줄 세우는 규칙이 따로 필요해요.") + '</div>')
W("why", o, "8강 끝 화면에서 두 가지가 걸려요. 메뉴가 점 찍힌 세로 목록이고, 공부 일기 카드가 아래로만 쌓여요. 카드를 옆에 놓으려고 article에 width 200px을 줘 봤어요. 카드는 좁아졌지만 여전히 아래로 쌓이고 오른쪽 자리는 비어 있어요. 6강과 8강에서 본 블록 상자는 폭이 좁아도 한 줄을 혼자 차지하기 때문이에요. 그래서 옆으로 놓는 규칙이 따로 필요해요." + REAL + FONTN)

# ---------- big picture ----------
o = [sec("big")] + head("큰 그림", "부모가 flex가 되면 자식들이 한 줄로 서요", CSSC)
o.append(f'<div style="position:absolute;left:96px;top:250px;width:1000px;height:420px;box-sizing:border-box;border:6px dashed {CON};border-radius:22px;background:#FFFFFF;padding:60px 50px;display:flex;flex-direction:row;gap:40px;align-items:stretch">'
         + "".join(f'<div{rise(2)}{DELAY(i * 80)} style="width:220px;box-sizing:border-box;background:{ITEMBG};border:5px solid {ITEM};border-radius:16px;display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:700;color:{INK}">{t}</div>' for i, t in enumerate(["커피", "차", "디저트"])) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:196px;display:flex;flex-direction:row;align-items:center;gap:16px">' + chip("부모 · flex container", "#FFFFFF", CON, 28, mono=False) + chip("display: flex;", CON, CONBG, 28) + '</div>')
o.append(tag(1110, 460, "자식 · flex item", ITEM, 2, 30))
o.append(axis(146, 740, 1040, 740, MAX, 3, 7, "주축(main axis): 자식들이 줄 서는 방향", 146, 760, 30))
o.append(axis(1500, 270, 1500, 650, CRX, 4, 7))
o.append(label(1530, 430, "교차축(cross axis)", CRX, 30, fade(4)))
o.append(label(1530, 474, "주축과 직각인 방향", CRX, 26, fade(4)))
RULES = [("display: flex는 부모에 써요", CON), ("부모 바로 안의 자식만 줄을 서요", ITEM), ("줄 서는 방향(주축)은 기본이 가로예요", MAX)]
o.append(f'<div{rise(5)} style="position:absolute;left:96px;top:850px;width:1728px;display:flex;flex-direction:row;gap:28px">'
         + "".join(f'<div style="flex:1;display:flex;flex-direction:row;align-items:center;gap:18px;border-left:8px solid {c_};padding-left:22px">' + p(f"font-size:30px;font-weight:700;line-height:1.35;color:{INK};word-break:keep-all", e(t_)) + '</div>' for t_, c_ in RULES) + '</div>')
W("big", o, "flex는 부모와 자식 두 층으로 생각해요. display flex를 쓴 상자가 부모, 영어로 flex container예요. 그 바로 안에 있는 상자들이 자식, flex item이에요. 자식들은 한 방향으로 줄을 서는데, 그 방향을 주축이라고 불러요. 기본은 가로예요. 주축과 직각인 세로 방향은 교차축이에요. 이 두 축이 뒤에 나오는 justify-content와 align-items를 나누는 기준이 돼요. 그림은 같은 flex 규칙으로 슬라이드에 직접 그렸어요.")

# ---------- smallest example ----------
o = [sec("smallest")] + head("가장 작은 예제", "부모에 한 줄을 쓰면 자식 셋이 옆으로 서요", CSSC)
ed = cssed(96, 196, 700, [".wrap {", "  display: flex;", "}"], 42, "ed-small", 330, 1.55, folder="practice")
o.append(ed.html())
o.append(lspot(1, 96, 196, 700, 330, ed.ly(1), 42 * 1.55, ED_BG, CSSC))
HT2 = ['<div class="wrap">', '  <div class="box">커피</div>', '  <div class="box">차</div>', '  <div class="box">디저트</div>', '</div>']
SYNFN = syn
ed2 = Ed(96, 570, 700, HT2, fname="flex.html", fs=24, nums=list(range(1, 6)), tid="ed-small2", lh=1.5, folder="practice")
o.append(ed2.html())
SYNFN = csyn
bb = brs("row-before", 860, 196, 964, 0, 190, "br-sb", title="flex 전")
o.append(bb.html())
ba = brs("row-after", 860, 560, 964, 0, 100, "br-sa", title="flex 후")
o.append(ba.html())
o.append(p(f"position:absolute;left:860px;top:{196 + bb.h + 14}px;font-size:28px;font-weight:700;color:{RED}", "flex 전: 블록 셋이 아래로 쌓여요"))
o.append(p(f"position:absolute;left:860px;top:{560 + ba.h + 14}px;font-size:28px;font-weight:700;color:{GR}", "flex 후: 한 줄로 서고 글자만큼만 넓어요", fade(2)))
bx = B["row-after"]["box"]
x_, y_, w_, h_ = ba.box([bx[0][0], bx[0][1], bx[2][0] + bx[2][2] - bx[0][0], bx[0][3]], 8)
o.append(ring(2, round(x_), round(y_), round(w_), round(h_), GR, 5))
o.append(lspot_off(3))
o.append(why("자식마다 규칙을 쓰지 않고 부모 한 곳에서 줄 세우기를 정해요", 3))
W("smallest", o, "부모 div에 display flex 한 줄만 쓰면 블록이던 자식 셋이 가로 한 줄로 서요. 폭도 한 줄을 다 쓰지 않고 글자만큼만 차지해요. 자식에는 아무 규칙도 쓰지 않았어요. 줄 세우기는 부모가 정해요." + SAMPLEN + REAL + FONTN)

# ---------- defaults ----------
o = [sec("defaults")] + head("부모가 정하는 것", "flex만 쓰면 기본값 세 가지가 함께 정해져요", CSSC)
bs = brs("stretch", 96, 196, 1100, 0, 150, "br-def", title="기본값")
o.append(bs.html())
bx = B["stretch"]["box"]
wr = B["stretch"]["wrap"][0]
x0, y0, w0, h0 = bs.box(bx[0], 0)
x2_, y2_, w2_, h2_ = bs.box(bx[2], 0)
AY = 196 + bs.h + 36
o.append(axis(x0, AY, x2_ + w2_ + 120, AY, MAX, 1, 6))
o.append(label(x2_ + w2_ + 140, AY - 20, "① 주축 앞(왼쪽)부터", MAX, 28, fade(1)))
xw, yw, ww, hw = bs.box(wr, 0)
o.append(label(x2_ + w2_ + 140, y0 + 10, "② 줄은 하나", ITEM, 28, fade(2)))
o.append(box(3, round(x0 - 6), round(y0 - 6), round(w0 + 12), round(h0 + 12), CRX, 5, 10))
o.append(label(x0 - 10, AY + 40, "③ 키가 큰 차에 맞춰 커피와 디저트도 늘어나요", CRX, 28, fade(3)))
DEFS = [("justify-content", "flex-start", "주축 앞에서부터 놓아요", MAX), ("flex-wrap", "nowrap", "자리가 모자라도 한 줄을 지켜요", ITEM), ("align-items", "stretch", "교차축으로 부모 높이만큼 늘려요", CRX)]
for i, (k, v, d, c_) in enumerate(DEFS):
    y = 640 + i * 100
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:84px;display:flex;flex-direction:row;align-items:center;gap:26px;border-bottom:2px solid {LINE}">'
             + p(f"width:600px;font-family:{MONO};font-size:30px;font-weight:700;color:{c_};white-space:nowrap", e(f"{k}: {v};")) + p(f"font-size:30px;color:{INK}", e(d)) + '</div>')
o.append(note(1260, 220, 560, "세 값은 쓰지 않아도 처음부터 이렇게 들어 있어요. 오늘은 이 기본값을 하나씩 바꿔 봐요.", SUB, 28, rise(4)))
W("defaults", o, "display flex만 쓰면 기본값 세 가지가 함께 정해져요. 첫째, 주축 앞, 가로라면 왼쪽부터 놓아요. justify-content의 기본값 flex-start예요. 둘째, 자리가 모자라도 한 줄을 지켜요. flex-wrap의 기본값 nowrap이에요. 셋째, 교차축 방향으로 부모 높이만큼 늘어나요. align-items의 기본값 stretch예요. 그래서 세 줄짜리 차에 맞춰 커피와 디저트도 키가 같아졌어요. 이 값들은 MDN의 flexbox 기본 개념 문서에 적힌 기본값과 같아요." + SAMPLEN + REAL + FONTN)

# ---------- gap ----------
o = [sec("gap")] + head("부모가 정하는 것", "gap은 자식 사이에만 간격을 줘요", CSSC)
bg = brs("gap", 96, 196, 1180, 0, 230, "br-gap", title="gap")
o.append(bg.html())
bx = B["gap"]["box"]
wr = B["gap"]["wrap"]
for k in range(2):
    a, c = bx[k * 3], bx[k * 3 + 1]
    xa, ya, wa, ha = bg.box(a, 0)
    xc, yc, wc, hc = bg.box(c, 0)
    o.append(f'<div{fade(k + 1)} style="position:absolute;left:{xa + wa:.0f}px;top:{ya:.0f}px;width:{xc - xa - wa:.0f}px;height:{ha:.0f}px;background:rgba(15,124,134,0.35)"></div>')
    d = bx[k * 3 + 2]
    xd, yd, wd, hd = bg.box(d, 0)
    xc2 = xc + wc
    o.append(f'<div{fade(k + 1)} style="position:absolute;left:{xc2:.0f}px;top:{ya:.0f}px;width:{xd - xc2:.0f}px;height:{ha:.0f}px;background:rgba(15,124,134,0.35)"></div>')
    if k == 0:
        o.append(f'<div{fade(1)} style="position:absolute;left:{xd + wd:.0f}px;top:{yd:.0f}px;width:{24 * bg.s:.0f}px;height:{hd:.0f}px;background:rgba(163,49,49,0.35)"></div>')
        o.append(tag(xd + wd + 24 * bg.s + 16, yd + hd / 2, "마지막 뒤에도 24px이 붙어요", RED, 1, 28))
    else:
        o.append(tag(xd + wd + 30, yd + hd / 2, "사이에만 24px", GAPC, 2, 28))
o.append(f'<div{rise(3)} style="position:absolute;left:1330px;top:220px;width:494px;display:flex;flex-direction:column;gap:22px">'
         + p(f"font-size:30px;font-weight:700;color:{INK};line-height:1.4;word-break:keep-all", "자식마다 margin을 주면 마지막 자식 뒤에도 여백이 남아요.")
         + p(f"font-size:30px;font-weight:700;color:{INK};line-height:1.4;word-break:keep-all", "gap은 부모에 한 번 써서 사이에만 넣어요.") + '</div>')
o.append(why("간격을 부모 한 곳에서 정하니 자식 수가 바뀌어도 고칠 곳이 그대로예요", 4))
W("gap", o, "자식 사이를 띄우는 방법은 두 가지예요. 위는 8강에서 배운 margin을 자식마다 준 화면이에요. 마지막 디저트 뒤에도 24px이 붙어요. 아래는 부모에 gap 24px을 준 화면이에요. 자식과 자식 사이에만 간격이 생겨요. 청록으로 칠한 곳이 간격이에요. flex에서는 gap을 써요." + SAMPLEN + REAL + FONTN)

# ---------- justify ----------
o = [sec("justify")] + head("부모가 정하는 것", "justify-content는 주축(가로)에서 어디에 모을지 정해요", CSSC)
bj = brs("justify", 96, 196, 1220, 0, 430, "br-just", title="justify-content")
o.append(bj.html())
wr = B["justify"]["wrap"]
JD = [("앞에 모으기 (기본값)", MAX), ("가운데 모으기", MAX), ("양 끝에 붙이고 사이를 나누기", MAX), ("뒤에 모으기", MAX)]
for i, (t_, c_) in enumerate(JD):
    x_, y_, w_, h_ = bj.box(wr[i], 0)
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:1360px;top:{y_ + h_ / 2 - 26:.0f}px;display:flex;flex-direction:row;align-items:center;gap:14px">' + num(i + 1, MAX, 28) + p(f"font-size:28px;font-weight:700;color:{INK};white-space:nowrap", e(t_)) + '</div>')
x_, y_, w_, h_ = bj.box(wr[2], 6)
o.append(spot(3, round(x_), round(y_ - 40), round(w_), round(h_ + 46), pad=10, r=12))
o.append(spot_off(4))
o.append(axis(96, 952, 1316, 952, MAX, 1, 6, "주축 →", 1330, 930, 28))
W("justify", o, "justify-content는 자식들을 주축 위 어디에 모을지 정해요. 주축이 가로일 때는 왼쪽, 가운데, 오른쪽이에요. flex-start는 앞에 모으는 기본값이에요. center는 가운데에 모아요. space-between은 첫 자식과 마지막 자식을 양 끝에 붙이고 남는 자리를 사이에 똑같이 나눠요. 메뉴처럼 양쪽 끝에 나눠 놓을 때 자주 써요. flex-end는 뒤에 모아요. MDN 문서에는 start, end, space-around, space-evenly 같은 값도 있는데 오늘은 이 넷이면 충분해요." + SAMPLEN + REAL + FONTN)

# ---------- align ----------
o = [sec("align")] + head("부모가 정하는 것", "align-items는 교차축(세로)에서 어디에 맞출지 정해요", CSSC)
ba_ = brs("align", 96, 196, 1100, 0, 620, "br-align", title="align-items")
o.append(ba_.html())
wr = B["align"]["wrap"]
AD = [("stretch", "부모 높이만큼 늘리기 (기본값)"), ("flex-start", "위에 맞추기"), ("center", "세로 가운데 맞추기")]
for i, (k, t_) in enumerate(AD):
    x_, y_, w_, h_ = ba_.box(wr[i], 0)
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:1240px;top:{y_ + h_ / 2 - 40:.0f}px;width:584px;display:flex;flex-direction:column;gap:6px">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{CRX}", e(k)) + p(f"font-size:28px;color:{INK}", e(t_)) + '</div>')
x_, y_, w_, h_ = ba_.box(wr[2], 0)
o.append(axis(x_ + w_ - 30, y_ + 14, x_ + w_ - 30, y_ + h_ - 14, CRX, 4, 6))
o.append(underline(4, 1240, 1240 + 0.6 * 30 * 6, ba_.box(wr[2], 0)[1] + ba_.box(wr[2], 0)[3] / 2 + 2, CRX, 5))
W("align", o, "align-items는 교차축, 주축이 가로일 때 세로 방향에서 자식을 어디에 맞출지 정해요. 세 부모 모두 height 150px로 키를 키워 뒀어요. stretch는 기본값이라 자식을 부모 높이만큼 늘려요. flex-start는 위에 맞추고 각자 키를 지켜요. center는 세로 가운데에 맞춰요. 사진 옆 글을 가운데에 놓을 때 이 값을 써요." + SAMPLEN + REAL + FONTN)

# ---------- direction ----------
o = [sec("direction")] + head("부모가 정하는 것", "flex-direction: column이면 주축이 세로로 바뀌어요", CSSC)
bd = brs("direction", 96, 196, 1100, 0, 345, "br-dir", title="flex-direction")
o.append(bd.html())
wr = B["direction"]["wrap"]
x_, y_, w_, h_ = bd.box(wr[0], 0)
o.append(axis(x_ + 20, y_ + h_ + 22, x_ + 360, y_ + h_ + 22, MAX, 1, 6))
x_, y_, w_, h_ = bd.box(wr[1], 0)
o.append(axis(x_ + w_ + 40, y_ + 8, x_ + w_ + 40, y_ + h_ - 8, MAX, 2, 6))
o.append(f'<div{rise(1)} style="position:absolute;left:1290px;top:250px;width:534px">' + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{MAX}", "row") + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", "주축이 가로예요. 기본값이라 안 써도 돼요.") + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:1290px;top:470px;width:534px">' + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{MAX}", "column") + p(f"font-size:28px;line-height:1.45;color:{INK};word-break:keep-all", "주축이 세로로 돌아가요. 교차축은 가로가 돼요.") + '</div>')
TBL = [("", "row", "column"), ("justify-content", "가로", "세로"), ("align-items", "세로", "가로")]
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:740px;width:1200px;display:flex;flex-direction:column">'
         + "".join(f'<div style="display:flex;flex-direction:row;height:62px;align-items:center;border-bottom:2px solid {LINE}">'
                   + "".join(p(f"width:{[460, 370, 370][j]}px;font-family:{MONO if j == 0 or r == 0 else SANS};font-size:28px;font-weight:700;color:{[INK, MAX, MAX][j] if r == 0 else ([MAX, CRX][r - 1] if j == 0 else INK)}", e(c)) for j, c in enumerate(row)) + '</div>' for r, row in enumerate(TBL)) + '</div>')
o.append(note(1360, 760, 464, "column인 부모 안에서도 자식은 블록처럼 가로를 꽉 채워요. align-items가 stretch이기 때문이에요.", SUB, 26, rise(4)))
W("direction", o, "flex-direction은 주축 방향을 정해요. row가 기본값이라 지금까지는 가로였어요. column을 쓰면 주축이 세로로 돌아가고 교차축은 가로가 돼요. 그래서 justify-content와 align-items가 맡는 방향도 서로 바뀌어요. column일 때 justify-content는 세로, align-items는 가로를 맡아요. 아래쪽 자식들이 가로를 꽉 채운 건 align-items 기본값 stretch 때문이에요. 카페 메뉴 카드 안에서 이름, 사진, 가격을 세로로 놓을 때 써요." + SAMPLEN + REAL + FONTN)

# ---------- wrap ----------
o = [sec("wrap")] + head("부모가 정하는 것", "flex-wrap: wrap이면 넘치는 자식이 다음 줄로 가요", CSSC)
bw = brs("wrap", 96, 196, 1200, 0, 280, "br-wrap", title="flex-wrap")
o.append(bw.html())
bx = B["wrap"]["box"]
x_, y_, w_, h_ = bw.box(bx[0], 0)
o.append(box(1, round(x_ - 3), round(y_ - 3), round(w_ + 6), round(h_ + 6), RED, 5, 8))
o.append(label(96, 196 + bw.h + 20, f"nowrap: 카드마다 width 220px을 줬는데 {NOWRAP[0]:.0f}px로 줄었어요", RED, 30, fade(1)))
wr = B["wrap"]["wrap"][1]
x_, y_, w_, h_ = bw.box(wr, 0)
o.append(box(2, round(x_ - 4), round(y_ - 4), round(w_ + 8), round(h_ + 8), GR, 5, 12))
o.append(label(96, 196 + bw.h + 74, "wrap: 220px을 지키고 남는 카드는 다음 줄로 내려가요", GR, 30, fade(2)))
o.append(f'<div{rise(3)} style="position:absolute;left:1350px;top:220px;width:474px;display:flex;flex-direction:column;gap:20px">'
         + p(f"font-size:30px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", "자리가 모자라면 기본은 자식을 줄여서라도 한 줄에 넣어요.")
         + p(f"font-size:30px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", "카드처럼 크기를 지켜야 하면 wrap을 켜요.") + '</div>')
o.append(why("카드 수가 늘어도 줄 바꿈은 브라우저가 알아서 해요", 4))
W("wrap", o, f"flex-wrap은 자리가 모자랄 때 어떻게 할지 정해요. 위는 기본값 nowrap이에요. 카드 여섯 장에 width 220px을 줬지만 부모 폭에 다 들어가도록 {NOWRAP[0]:.0f}px로 줄었어요. 아래는 wrap을 준 화면이에요. 220px을 지키고, 한 줄에 못 들어간 카드는 다음 줄로 내려가요. 메뉴판처럼 카드 수가 바뀌는 목록에 써요. 줄인 폭 {NOWRAP[0]:.0f}px은 브라우저에서 실제로 읽은 값이에요." + SAMPLEN + REAL + FONTN)

# ---------- flex: 1 ----------
o = [sec("grow")] + head("자식에 거는 것", "자식마다 flex: 1을 쓰면 부모 폭을 똑같이 나눠 가져요", CSSC)
bgw = brs("grow", 96, 196, 1200, 0, 310, "br-grow", title="flex: 1")
o.append(bgw.html())
bx = B["grow"]["box"]
wr = B["grow"]["wrap"]
x_, y_, w_, h_ = bgw.box([bx[2][0] + bx[2][2], wr[0][1] + 3, wr[0][0] + wr[0][2] - 3 - bx[2][0] - bx[2][2], wr[0][3] - 6], 0)
o.append(f'<div{fade(1)} style="position:absolute;left:{x_:.0f}px;top:{y_:.0f}px;width:{w_:.0f}px;height:{h_:.0f}px;background:rgba(31,138,76,0.18);border-radius:6px"></div>')
o.append(p(f"position:absolute;left:{x_ + 40:.0f}px;top:{y_ + h_ / 2 - 22:.0f}px;font-size:28px;font-weight:700;color:{GR}", "남는 자리", fade(1)))
for k in range(3):
    x2_, y2_, w2_, h2_ = bgw.box(bx[3 + k], 0)
    o.append(p(f"position:absolute;left:{x2_:.0f}px;top:{y2_ + h2_ / 2 - 16:.0f}px;width:{w2_ - 18:.0f}px;text-align:right;font-family:{MONO};font-size:24px;font-weight:700;color:{ITEM}", f"{bx[3 + k][2]:.0f}px", fade(2)))
ip = B["grow"]["box"][6]
x_, y_, w_, h_ = bgw.box(ip, 4)
o.append(box(3, round(x_), round(y_), round(w_), round(h_), GR, 5, 8))
o.append(label(96, 196 + bgw.h + 26, "검색 칸 하나에만 flex: 1을 주면 그 칸이 남는 자리를 다 가져요", GR, 30, fade(3)))
o.append(f'<div{rise(2)} style="position:absolute;left:1350px;top:220px;width:474px;display:flex;flex-direction:column;gap:20px">'
         + p(f"font-size:30px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", "flex: 1은 부모가 아니라 자식에 써요.")
         + p(f"font-size:30px;line-height:1.4;color:{SUB};word-break:keep-all", "글자 폭은 잊고 0에서 시작해 부모 폭을 똑같이 나눠요. 그래서 글자 수가 달라도 셋의 폭이 같아요.") + '</div>')
o.append(why("카드 수만큼 폭을 계산해서 width로 적지 않아도 돼요", 4))
W("grow", o, "flex 1은 자식에 쓰는 규칙이에요. 내용 폭은 잊고 0에서 시작해서 부모 폭을 똑같이 나눠 가지라는 뜻이에요. 맨 위는 아무것도 안 쓴 부모예요. 자식들이 글자만큼만 차지하고 오른쪽에 초록으로 칠한 자리가 남아요. 가운데는 세 자식 모두에 flex 1을 준 화면이에요. 사이 간격을 뺀 부모 폭을 셋으로 나눠서 모두 274px이 됐어요. 맨 아래는 5강에서 본 입력 칸 하나에만 flex 1을 준 검색 줄이에요. 버튼은 제 크기를 지키고 입력 칸이 나머지를 다 가져요. flex 1은 flex-grow 1, flex-shrink 1, flex-basis 0을 한 번에 쓴 줄임 표기예요. flex-basis 0이 0에서 시작하라는 부분이에요. flex-grow 1만 쓰면 글자 폭에서 시작해 남는 자리만 나눠서 셋의 폭이 조금씩 달라요." + SAMPLEN + REAL + FONTN)

# ---------- parent vs child ----------
o = [sec("who")] + head("자식에 거는 것", "어느 속성을 부모에 쓰고 어느 속성을 자식에 쓸까요", CSSC)
PAR = [("display: flex", "부모를 flex로"), ("flex-direction", "줄 서는 방향"), ("flex-wrap", "넘치면 다음 줄로"), ("justify-content", "주축에서 어디에"), ("align-items", "교차축에서 어디에"), ("gap", "자식 사이 간격")]
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1060px;height:560px;box-sizing:border-box;border:6px dashed {CON};border-radius:22px;background:#FFFFFF;padding:30px 36px">'
         + chip("부모에 써요", "#FFFFFF", CON, 30, mono=False)
         + "".join(f'<div{rise(1)}{DELAY(i * 70)} style="display:flex;flex-direction:row;align-items:center;height:72px;border-bottom:2px solid {LINE};gap:24px">'
                   + p(f"width:360px;font-family:{MONO};font-size:30px;font-weight:700;color:{CON}", e(k)) + p(f"font-size:28px;color:{INK}", e(d)) + '</div>' for i, (k, d) in enumerate(PAR)) + '</div>')
o.append(f'<div{rise(2)} style="position:absolute;left:1220px;top:200px;width:604px;height:200px;box-sizing:border-box;border:5px solid {ITEM};border-radius:18px;background:{ITEMBG};padding:30px 36px;display:flex;flex-direction:column;gap:20px">'
         + chip("자식에 써요", "#FFFFFF", ITEM, 30, mono=False)
         + '<div style="display:flex;flex-direction:row;align-items:center;gap:24px">' + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{ITEM}", "flex: 1") + p(f"font-size:28px;color:{INK}", "부모 폭 똑같이 나누기") + '</div></div>')
o.append(note(1220, 450, 604, "규칙을 썼는데 아무 일도 없으면 먼저 부모와 자식을 바꿔 쓰지 않았는지 봐요. 오류 파트에서 다시 봐요.", SUB, 28, rise(3)))
W("who", o, "오늘 배우는 속성을 부모용과 자식용으로 나눠 봐요. display flex, flex-direction, flex-wrap, justify-content, align-items, gap은 모두 부모에 써요. 부모가 자식들을 어떻게 줄 세울지 정하는 속성이에요. 자식에 쓰는 건 오늘은 flex 1 하나예요. 부모 폭에서 각 자식이 가져갈 몫을 정해요. 규칙을 썼는데 화면이 그대로라면 부모와 자식을 바꿔 쓰지 않았는지부터 봐요.")


# ---------- part 4: the profile ----------
def zbr(left, top, w, shot, y0, y1, cw, tid, url=PROF):
    s = w / cw
    return Br(left, top, w, round(BR_BAR + (y1 - y0) * s), shot, url, y0, tid=tid, cw=cw)


S2CSS = cssfile("s2")
NAVR = csel(S2CSS, "nav ul")
o = [sec("p-menu1")] + head("프로필에 적용하기", "메뉴의 ul에 flex를 걸면 줄은 서는데 점이 겹쳐요", CSSC)
ed = cssed(96, 196, 640, ["nav ul {", "  display: flex;", "}"], 36, "ed-m1", 300, 1.55)
o.append(ed.html())
zb = zbr(800, 196, 1024, "profile-s1", 0, 88, 520, "br-m1")
o.append(zb.html())
li = B["profile-s1"]["li"]
ul = B["profile-s1"]["navul"][0]
x_, y_, w_, h_ = zb.box([li[0][0] - 14, li[0][1], li[2][0] + li[2][2] - li[0][0] + 14, li[0][3]], 6)
o.append(ring(1, round(x_), round(y_), round(w_), round(h_), RED, 5))
o.append(tag(x_ + w_ + 40, y_ + h_ / 2, "점이 글자에 겹쳐요", RED, 1, 30))
ux, uy, uw, uh = zb.box([ul[0], ul[1], li[0][0] - ul[0], ul[3]], 0)
o.append(f'<div{fade(2)} style="position:absolute;left:{ux:.0f}px;top:{uy:.0f}px;width:{uw:.0f}px;height:{uh:.0f}px;background:rgba(31,138,76,0.35)"></div>')
o.append(tag(ux + 6, 196 + zb.h + 40, f"↑ ul의 왼쪽 padding {S1NAV['ulPaddingLeft']}이 그대로예요", GR, 2, 28, lead=False))
o.append(f'<div style="position:absolute;left:96px;top:560px;width:1728px;display:flex;flex-direction:column;gap:22px">'
         + f'<div{rise(3)} style="display:flex;flex-direction:row;align-items:center;gap:20px">' + num(1, CON, 36) + p(f"font-size:30px;font-weight:700;color:{INK}", "li 셋이 한 줄로 섰어요. 부모 ul에 걸었기 때문이에요.") + '</div>'
         + f'<div{rise(4)} style="display:flex;flex-direction:row;align-items:center;gap:20px">' + num(2, RED, 36) + p(f"font-size:30px;font-weight:700;color:{INK}", "li는 여전히 목록 항목이라 글머리 점이 남아요. 점 자리가 없어서 글자에 겹쳐요.") + '</div>'
         + f'<div{rise(5)} style="display:flex;flex-direction:row;align-items:center;gap:20px">' + num(3, GR, 36) + p(f"font-size:30px;font-weight:700;color:{INK}", "4강에서 본 목록의 기본 여백(ul의 위아래 margin, 왼쪽 padding)도 그대로예요.") + '</div></div>')
o.append(caption("flex는 줄만 세워요. 목록다운 모양을 지우는 건 다음 장의 세 줄이에요.", 960, 6))
W("p-menu1", o, f"이제 프로필에 적용해요. 메뉴의 ul에 display flex를 걸면 li 셋이 한 줄로 서요. 그런데 글머리 점이 글자에 겹쳐 보여요. li는 flex 자식이 돼도 목록 항목이라 점이 남는데, 점이 놓일 자리가 없어서 그래요. ul의 왼쪽 padding {S1NAV['ulPaddingLeft']}과 위아래 margin {S1NAV['ulMarginTop']}도 4강에서 본 목록 기본값 그대로예요. 오류는 아니고, 다음 장에서 이 목록 모양을 지워요. 숫자는 브라우저에서 실제로 읽은 값이에요." + REAL + FONTN)

o = [sec("p-menu2")] + head("프로필에 적용하기", "점과 기본 여백을 지우고 gap으로 띄우면 메뉴 줄이 돼요", CSSC)
ed = cssed(96, 196, 640, NAVR, 34, "ed-m2", None, 1.5)
o.append(ed.html())
for k, (ln, c_) in enumerate([(2, GAPC), (3, RED), (4, OR), (5, OR)]):
    o.append(tint(k + 1 if k < 2 else 3, *ed.band(ln), c_, 0.30))
o.append(tag(ed.left + ed.w + 20, ed.cy(2), "사이 간격", GAPC, 1, 26))
o.append(tag(ed.left + ed.w + 20, ed.cy(3), "점 지우기", RED, 2, 26))
o.append(tag(ed.left + ed.w + 20, ed.cy(4) + ed.fs * 0.75, "목록 기본 여백 0", OR, 3, 26))
zb = zbr(1000, 196, 824, "profile-s2", 0, 72, 520, "br-m2")
o.append(zb.html())
li = B["profile-s2"]["li"]
x_, y_, w_, h_ = zb.box([li[0][0], li[0][1], li[2][0] + li[2][2] - li[0][0], li[0][3]], 8)
o.append(box(4, round(x_), round(y_), round(w_), round(h_), GR, 5, 10))
o.append(note(1000, 196 + zb.h + 30, 824, "홈, 소개, 연락처가 24px씩 떨어진 한 줄이 됐어요. 머리 띠의 위쪽 여백도 줄었어요.", INK, 30, rise(4)))
o.append(why("list-style: none은 목록의 뜻(ul, li)은 남기고 점 모양만 지워요", 5))
W("p-menu2", o, "nav ul 규칙에 네 줄을 더해요. gap 24px로 메뉴 사이를 띄워요. list-style none으로 글머리 점을 지워요. margin 0과 padding 0으로 목록 기본 여백을 없애요. 그러면 홈, 소개, 연락처가 24px씩 떨어진 한 줄이 돼요. 4강에서 메뉴를 ul과 li로 바꿨던 건 이게 목록이라는 뜻을 남기려는 거였어요. 점 모양만 CSS로 지우고 뜻은 HTML에 그대로 둬요." + REAL + FONTN)

S3CSS = cssfile("s3")
o = [sec("p-intro")] + head("프로필에 적용하기", "사진 옆에 글을 놓고 세로 가운데에 맞춰요", CSSC)
ed = cssed(96, 196, 640, csel(S3CSS, ".intro"), 34, "ed-in", None, 1.5)
o.append(ed.html())
o.append(lspot(1, 96, 196, 640, ed.h, ed.ly(1), 34 * 1.5, ED_BG, CSSC))
o.append(lspot(2, 96, 196, 640, ed.h, ed.ly(2), 34 * 1.5, ED_BG, CRX))
o.append(lspot_off(3))
it = B["profile-s2"]["intro"][0]
b1 = zbr(800, 196, 880, "profile-s2", it[1] - 12, it[1] + it[3] + 12, 820, "br-in1")
o.append(b1.html())
o.append(label(800, 196 + b1.h + 10, "전: 글이 사진 아래로", RED, 28))
it3 = B["profile-s3"]["intro"][0]
T2 = 196 + b1.h + 64
b2 = zbr(800, T2, 880, "profile-s3", it3[1] - 12, it3[1] + it3[3] + 12, 820, "br-in2")
o.append(b2.html())
o.append(label(800, T2 + b2.h + 10, "후: 사진 옆, 세로 가운데", GR, 28, fade(1)))
ps = B["profile-s3"]["p"]
pi = [q for q in ps if abs(q[1] + q[3] / 2 - (it3[1] + 100)) < 30][0]
x_, y_, w_, h_ = b2.box(pi, 6)
o.append(box(2, round(x_), round(y_), round(w_), round(h_), CRX, 5, 8))
o.append(note(96, 196 + ed.h + 40, 640, "align-items: center를 빼면 글이 사진 위쪽에 붙어요. stretch로 늘어나도 글은 위에서 시작하기 때문이에요.", SUB, 28, rise(3)))
W("p-intro", o, "소개의 사진과 글은 div class intro로 묶어 뒀어요. 그 div에 display flex를 걸면 사진 옆에 글이 와요. align-items center를 더하면 글이 사진 높이의 세로 가운데에 맞춰져요. 빼면 글이 사진 위쪽에 붙어요. gap 24px로 사진과 글 사이를 띄워요. 오른쪽 두 화면은 규칙을 넣기 전과 넣은 뒤예요." + REAL + FONTN)

S4CSS, S5CSS = cssfile("s4"), cssfile("s5")
o = [sec("p-cards1")] + head("프로필에 적용하기", "카드 묶음에 flex를 걸면 옆으로 서지만 폭이 제각각이에요", CSSC)
ed = cssed(96, 196, 640, csel(S4CSS, ".cards"), 34, "ed-c1", None, 1.5)
o.append(ed.html())
cd = B["profile-s4"]["cards"][0]
art = B["profile-s4"]["article"]
CW_ = 1400 / 820
bc = zbr(96, 196 + ed.h + 28, 1400, "profile-s4", cd[1] - 20, cd[1] + cd[3] + 14, 820, "br-c1")
o.append(bc.html())
for k, a in enumerate(art[:3]):
    x_, y_, w_, h_ = bc.box(a, 0)
    o.append(p(f"position:absolute;left:{x_:.0f}px;top:{y_ + h_ - 54:.0f}px;width:{w_ - 22:.0f}px;text-align:right;font-family:{MONO};font-size:28px;font-weight:700;color:{RED}", f"{a[2]:.1f}px", fade(1)))
o.append(label(800, 230, "카드 셋이 한 줄에 섰어요", GR, 30, fade(1)))
o.append(label(800, 280, "그런데 글 길이에 따라 폭이 달라요", RED, 30, fade(2)))
W("p-cards1", o, "공부 일기 카드 셋은 div class cards로 묶어 뒀어요. 그 div에 display flex와 gap 16px을 걸면 카드가 한 줄로 서요. 그런데 폭이 제각각이에요. flex 자식은 기본으로 내용만큼 폭을 잡아서, 글이 긴 첫 카드가 가장 넓어요. 폭은 브라우저에서 실제로 읽은 값이에요. 다음 장에서 셋을 같게 맞춰요." + REAL + FONTN)

o = [sec("p-cards2")] + head("프로필에 적용하기", "카드마다 flex: 1을 주면 세 장이 같은 폭이 돼요", CSSC)
ed = cssed(96, 196, 640, csel(S5CSS, ".cards article"), 34, "ed-c2", None, 1.5)
o.append(ed.html())
o.append(tint(1, *ed.band(1), ITEM, 0.30))
o.append(tint(2, *ed.band(2), GRAY, 0.30))
o.append(tag(ed.left + ed.w + 20, ed.cy(1), "글 길이는 잊고 0에서 시작해 똑같이", ITEM, 1, 26))
o.append(tag(ed.left + ed.w + 20, ed.cy(2), "8강의 카드 아래 여백은 이제 필요 없어요", GRAY, 2, 26))
cd = B["profile-s5"]["cards"][0]
art = B["profile-s5"]["article"]
bc = zbr(96, 196 + ed.h + 28, 1400, "profile-s5", cd[1] - 20, cd[1] + cd[3] + 14, 820, "br-c2")
o.append(bc.html())
for k, a in enumerate(art[:3]):
    x_, y_, w_, h_ = bc.box(a, 0)
    o.append(p(f"position:absolute;left:{x_:.0f}px;top:{y_ + h_ - 54:.0f}px;width:{w_ - 22:.0f}px;text-align:right;font-family:{MONO};font-size:28px;font-weight:700;color:{GR}", f"{a[2]:.1f}px", fade(1)))
for top_, nm_, rw_, nt_, c_ in ((524, "flex-grow: 1", " / ".join(f"{a[2]:.1f}" for a in B["profile-s4"]["article"][:3]), "남는 자리가 0이라 폭이 그대로예요", RED), (736, "flex: 1", " / ".join(f"{a[2]:.1f}" for a in art[:3]), "0에서 시작해 간격을 뺀 640px을 셋으로 나눠요", GR)):
    o.append(f'<div{rise(3)} style="position:absolute;left:1524px;top:{top_}px;width:300px;display:flex;flex-direction:column;gap:6px">' + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{c_}", nm_) + p(f"font-family:{MONO};font-size:22px;line-height:1.5;color:{INK};white-space:nowrap", rw_) + p(f"font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", nt_) + '</div>')
W("p-cards2", o, f"카드인 article에 flex 1을 주면 세 장 모두 {CARDW[0]}px이 돼요. 18쪽 카드는 간격까지 더해 부모 폭 672px을 이미 꽉 채워서 남는 자리가 없었어요. 그런데도 같아지는 건 flex 1이 글 길이로 잡힌 폭을 잊고 0에서 시작해, 간격을 뺀 640px을 셋으로 나누기 때문이에요. 오른쪽 표처럼 flex-grow 1만 쓰면 나눌 자리가 0이라 폭이 그대로예요. 8강에서 카드 사이를 띄우려고 준 margin-bottom 16px은 이제 아래로 쌓지 않으니 0으로 지워요. 간격은 부모의 gap이 맡아요. article 규칙 전체를 고치지 않고 .cards article처럼 묶음 안의 article만 골라서 썼어요. 7강에서 배운 nav a처럼 띄어 쓴 선택자예요." + REAL + FONTN)

# compare slider: 61 end against 62 end
CMP_W, CMP_H, CMP_IW = 1728, 700, 1100


def crop_img(name, y0, y1, w, cw=SHOT_W):
    return f'<img src="data:image/png;base64,{crop_b64(name, y0, y1, cw)}" style="position:absolute;left:0;top:0;width:{w}px;display:block">'


def cmp_img(name, bg, y0=0):
    css = round(CMP_H / (CMP_IW / SHOT_W))
    im = crop_img(name, y0, y0 + css, CMP_IW).replace("left:0;", f"left:{(CMP_W - CMP_IW) // 2}px;", 1)
    return f'<div style="position:absolute;left:0;top:0;width:{CMP_W}px;height:{CMP_H}px;background:{bg}">{im}</div>'


o = [sec("x-profile")] + head("프로필에 적용하기", "8강 끝 화면과 9강 끝 화면을 끌어서 비교해요", CSSC)
o.append(compare("cmp1", 96, 196, CMP_W, CMP_H, cmp_img("profile-s0", "#f6f5f1"), cmp_img("profile-s5", "#f6f5f1"), 50))
o.append(f'<div style="position:absolute;left:96px;top:915px">' + chip("8강 끝 화면", RED, "#FFFFFF", 26) + '</div>')
o.append(f'<div style="position:absolute;left:{96 + CMP_W}px;top:915px;transform:translateX(-100%)">' + chip("9강 끝 화면", BL, "#FFFFFF", 26) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:985px;display:flex;flex-direction:row;align-items:center;gap:14px">'
         + chip("nav ul", CON, CONBG, 26) + chip(".intro", CON, CONBG, 26) + chip(".cards", CON, CONBG, 26) + chip(".cards article { flex: 1 }", ITEM, ITEMBG, 26) + '</div>')
W("x-profile", o, "가운데 막대를 끌어서 8강 끝 화면과 9강 끝 화면을 비교해 봐요. 메뉴가 한 줄이 되고, 사진 옆에 글이 왔어요. 아래로 내려가면 공부 일기 카드 세 장도 한 줄이에요. 규칙은 네 개를 더했어요. 전체 규칙은 examples/profile/style.css에 있어요. 눌러 보는 장이라 PDF에는 처음 화면만 들어가요." + REAL + FONTN)

# F12 flex badge (drawn)
o = [sec("f12")] + head("프로필에 적용하기", "F12 Elements에서 flex 배지를 누르면 줄이 보여요", CSSC)
DT_BG = "#FFFFFF"
rows = [("<header>", 0, False), ("<nav>", 1, False), ("<ul>", 2, True), ("<li>홈</li>", 3, False), ("<li>소개</li>", 3, False), ("<li>연락처</li>", 3, False), ("</ul>", 2, False), ("</nav>", 1, False), ("<h1>김하늘</h1>", 1, False)]
panel = [f'<div id="dt" style="position:absolute;left:96px;top:196px;width:760px;height:620px;background:{DT_BG};border-radius:14px;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10);overflow:hidden">',
         f'<div style="height:56px;background:#F1F3F4;border-bottom:2px solid #D3D7DE;display:flex;align-items:center;gap:30px;padding:0 24px">' + p(f"font-size:22px;font-weight:700;color:{BL};border-bottom:3px solid {BL};line-height:50px", "Elements") + p(f"font-size:22px;color:{GRAY}", "Console") + p(f"font-size:22px;color:{GRAY}", "Sources") + '</div>']
for i, (t_, d, badge) in enumerate(rows):
    bgc = "#CFE8FC" if badge else "transparent"
    panel.append(f'<div style="height:60px;display:flex;align-items:center;gap:14px;padding-left:{30 + d * 34}px;background:{bgc}">' + p(f"font-family:{MONO};font-size:25px;color:#881280;white-space:nowrap", e(t_))
                 + (f'<p id="badge" style="font-family:{SANS};font-size:19px;font-weight:700;color:#1D2330;background:#E8EAED;border:1px solid #BDC1C6;border-radius:9px;padding:0 10px;line-height:28px">flex</p>' if badge else "") + '</div>')
panel.append('</div>')
o.append("".join(panel))
bz = zbr(920, 196, 904, "profile-s2", 0, 72, 520, "br-f12")
o.append(bz.html())
li = B["profile-s2"]["li"]
ul = B["profile-s2"]["navul"][0]
x_, y_, w_, h_ = bz.box([ul[0], ul[1], 520 - ul[0] - 6, ul[3]], 4)
o.append(obox(x_, y_, w_, h_, PUR, fade(2), 3, dash=True, r=4))
for q in li:
    x_, y_, w_, h_ = bz.box(q, 0)
    o.append(obox(x_, y_, w_, h_, PUR, fade(2), 3, r=2))
for a, b_ in zip(li, li[1:]):
    x_, y_, w_, h_ = bz.box([a[0] + a[2], a[1], b_[0] - a[0] - a[2], a[3]], 0)
    o.append(f'<div{fade(2)} style="position:absolute;left:{x_:.0f}px;top:{y_:.0f}px;width:{w_:.0f}px;height:{h_:.0f}px;background:repeating-linear-gradient(45deg, rgba(90,59,184,0.45) 0 3px, transparent 3px 8px)"></div>')
x_, y_, w_, h_ = bz.box([li[-1][0] + li[-1][2], li[-1][1], 514 - li[-1][0] - li[-1][2], li[-1][3]], 0)
o.append(f'<div{fade(2)} style="position:absolute;left:{x_:.0f}px;top:{y_:.0f}px;width:{w_:.0f}px;height:{h_:.0f}px;background:repeating-linear-gradient(45deg, rgba(90,59,184,0.45) 0 3px, transparent 3px 8px)"></div>')
o.append(cursor(1, target="badge"))
o.append(cursor_off(3))
o.append(note(920, 196 + bz.h + 40, 904, "flex 배지는 display: flex가 걸린 부모에만 붙어요. 누르면 화면에 부모 테두리(점선), 자식 테두리, gap과 남는 자리(빗금)가 그려져요. 다시 누르면 꺼져요.", INK, 30, rise(2)))
o.append(note(920, 196 + bz.h + 200, 904, "배지가 안 보이면 flex가 다른 태그에 걸린 거예요.", RED, 28, rise(3)))
W("f12", o, "크롬에서 F12를 누르고 Elements를 보면 display flex가 걸린 태그 옆에 flex 배지가 붙어요. 우리 페이지에서는 nav 안의 ul이에요. 배지를 누르면 화면에 부모 테두리가 점선으로, 자식 테두리는 실선으로, gap과 남는 자리는 빗금으로 그려져요. 연락처 오른쪽 빗금은 gap이 아니라 남는 자리예요. flex가 생각대로 안 될 때 어느 태그가 부모인지 이 배지로 바로 확인해요. 개발자 도구 패널과 겹쳐 그린 선은 크롬 화면을 보고 슬라이드에 그린 그림이에요." + REAL + FONTN)

# ---------- part 5: compare ----------
o = [sec("compare61")] + head("8강과 비교하기", "블록 쌓기와 flex 줄 세우기는 이렇게 달라요", CSSC)
CT = [("", "61 블록", "62 flex"), ("놓이는 방향", "위에서 아래로 쌓여요", "부모 안에서 가로로 서요(column이면 세로)"), ("폭", "width가 없으면 한 줄 전체", "내용만큼, flex: 1이면 나눠 갖기"),
      ("가운데 놓기", "margin: 0 auto (상자 하나)", "justify-content: center (자식들 전체)"), ("사이 간격", "margin (겹치기도 해요)", "gap (사이에만, 겹치지 않아요)"), ("규칙을 쓰는 곳", "그 상자 자신", "주로 부모")]
for r, row in enumerate(CT):
    y = 200 + r * 118
    o.append(f'<div{rise(1 if r < 2 else r)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:{104 if r else 70}px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
             + "".join(p(f"width:{[360, 620, 748][j]}px;font-size:{28 if r else 30}px;font-weight:{700 if (r == 0 or j == 0) else 400};color:{([GRAY, OR, BL][j]) if r == 0 else (INK if j else SUB)};word-break:keep-all;line-height:1.35", e(c)) for j, c in enumerate(row)) + '</div>')
o.append(caption("블록은 각 상자가 자기 자리를 정하고, flex는 부모가 자식들의 자리를 정해요.", 960, 6))
W("compare61", o, "8강에서 배운 블록 쌓기와 오늘의 flex를 나란히 놓았어요. 블록은 위에서 아래로 쌓이고, width가 없으면 한 줄을 다 써요. flex 자식은 부모 안에서 가로로 서고 내용만큼 폭을 잡아요. 가운데 놓기도 달라요. margin 0 auto는 상자 하나를 가운데에 놓고, justify-content center는 자식들 전체를 가운데에 모아요. 간격은 margin 대신 gap을 쓰면 겹침 걱정이 없어요. 8강의 페이지 가운데 칼럼은 그대로 margin 0 auto로 두고, 그 안의 줄 세우기만 flex로 해요.")

# ---------- part 6: errors ----------
def fix(left, top, bad, good, order, size=30, w=1728):
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
            + p(f"font-size:{size}px;font-weight:900;color:{RED}", "✕")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + arrow(70)
            + p(f"font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:{GRBG};border:3px solid {GR};border-radius:14px;padding:6px 20px;white-space:pre", e(good)) + '</div>')


def errframe(sid, title, code, shot, y1, notes_order=None, edw=640, fs=30, bw=None, url="127.0.0.1:3000/flex.html"):
    o = [sec(sid)] + head("자주 하는 실수", title, RED)
    ed = cssed(96, 196, edw, code, fs, "ed-" + sid, None, 1.5, folder="practice")
    o.append(ed.html())
    left = 96 + edw + 50
    br = brs(shot, left, 196, 1824 - left, 0, y1, "br-" + sid, url)
    o.append(br.html())
    return o, ed, br


o, ed, br = errframe("e-child", "flex를 자식(li)에 걸면 줄은 그대로예요", ["li {", "  display: flex;", "}", "ul {", "  display: flex;", "}"], "err-child", 260)
bx = B["err-child"]["box"]
x_, y_, w_, h_ = br.box([bx[0][0], bx[0][1], 120, bx[2][1] + bx[2][3] - bx[0][1]], 6)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
o.append(tag(x_ + w_ + 30, y_ + h_ / 2, "li 안의 글자만 flex 자식이 돼요", RED, 1, 28))
x_, y_, w_, h_ = br.box([bx[3][0] - 20, bx[3][1], 140, bx[3][3]], 6)
o.append(box(2, round(x_), round(y_), round(w_), round(h_), GR, 5, 10))
o.append(tag(x_ + w_ + 30, y_ + h_ / 2, "부모 ul에 걸면 한 줄", GR, 2, 28))
o.append(tint(1, *ed.band(0, 3), RED, 0.25))
o.append(tint(2, *ed.band(3, 3), GR, 0.25))
o.append(caption("줄 세울 것들의 바로 위 부모에 써요. 오류 메시지는 없어요.", 960, 3))
W("e-child", o, "가장 흔한 실수는 display flex를 자식에 거는 거예요. 메뉴를 가로로 놓으려고 li에 걸면 li 안의 글자만 flex 자식이 되고, li 셋은 여전히 위에서 아래로 쌓여요. 줄 세우고 싶은 것들이 li 셋이니 그 부모인 ul에 걸어야 해요. 오류 메시지가 없어서 F12의 flex 배지가 어디 붙었는지 보면 빨리 찾아요." + SAMPLEN + REAL + FONTN)

o, ed, br = errframe("e-center", "align-items: center인데 세로 가운데로 안 가요", [".wrap {", "  display: flex;", "  align-items: center;", "}", ".tall {", "  height: 160px;", "}"], "err-center", 330)
wr = B["err-center"]["wrap"]
x_, y_, w_, h_ = br.box(wr[0], 4)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
o.append(tag(x_ + 340 * br.s, y_ + h_ / 2, "부모 키가 자식만큼이라 움직일 자리가 없어요", RED, 1, 26))
x_, y_, w_, h_ = br.box(wr[1], 4)
o.append(box(2, round(x_), round(y_), round(w_), round(h_), GR, 5, 10))
o.append(tag(x_ + 340 * br.s, y_ + h_ / 2, "부모에 높이가 있으면 가운데로", GR, 2, 26))
o.append(caption("부모 높이가 내용만큼이면 가운데와 위가 같아 보여요. 높이를 주거나 옆에 더 큰 자식(사진)이 있어야 해요.", 950, 3))
W("e-center", o, "align-items center를 썼는데 세로 가운데로 안 가는 것 같다면 부모 높이를 봐요. 부모에 height가 없으면 부모 키는 가장 큰 자식만큼이에요. 움직일 자리가 없어서 위에 붙은 것처럼 보여요. 아래 부모는 height 160px을 줘서 가운데로 내려왔어요. 프로필 소개에서 글이 가운데로 간 건 옆의 사진이 200px이라 부모 키가 200px이 됐기 때문이에요." + SAMPLEN + REAL + FONTN)

o, ed, br = errframe("e-typo", "속성 이름에 오타가 있으면 조용히 무시돼요", [".a {", "  display: flex;", "  justify-contents: center;", "}"], "err-typo", 230)
o.append(underline(1, round(ed.cx(2, "  ")), round(ed.cx(2, "  justify-contents")), round(ed.ly(2) + 30 * 1.5 - 4), RED, 5))
bx = B["err-typo"]["box"]
x_, y_, w_, h_ = br.box([bx[0][0], bx[0][1], bx[2][0] + bx[2][2] - bx[0][0], bx[0][3]], 6)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
o.append(tag(x_ + w_ + 30, y_ + h_ / 2, "왼쪽 그대로", RED, 1, 28))
# F12 Styles pane, drawn
sty = [f'<div{rise(2)} style="position:absolute;left:96px;top:560px;width:900px;height:330px;background:#FFFFFF;border-radius:14px;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10);overflow:hidden">',
       f'<div style="height:52px;background:#F1F3F4;border-bottom:2px solid #D3D7DE;display:flex;align-items:center;padding:0 24px">' + p(f"font-size:22px;font-weight:700;color:{BL}", "Styles") + '</div>',
       f'<div style="padding:22px 30px;display:flex;flex-direction:column;gap:12px;font-family:{MONO};font-size:25px">',
       p(f"color:#1D2330", ".a {"),
       p(f"padding-left:36px;color:#1D2330", '<span style="color:#C80000">display</span>: flex;'),
       f'<div style="padding-left:36px;display:flex;align-items:center;gap:12px"><span style="color:#E37400;font-family:{SANS};font-size:26px">⚠</span><span style="color:#5F6368;text-decoration:line-through">justify-contents: center;</span></div>',
       p("color:#1D2330", "}"), '</div></div>']
o.append("".join(sty))
o.append(tag(1010, 738, "F12 Styles: 줄이 그어지고 노란 경고 표시", RED, 2, 28, lead=True))
o.append(fix(96, 940, "justify-contents", "justify-content", 3, 30, 1300))
W("e-typo", o, f"CSS는 모르는 속성 이름을 만나면 오류를 내지 않고 그 줄만 건너뛰어요. justify-contents처럼 s 하나가 붙어도 화면은 그대로예요. 실제로 브라우저가 읽은 규칙에는 display flex만 남아요. F12의 Styles 칸에서는 그 줄에 취소선이 그어지고 노란 경고 표시가 붙어요. 마우스를 올리면 Unknown property name이라고 알려 줘요. 7강에서 본 철자 실수와 같은 원리예요. Styles 칸은 크롬 화면을 보고 슬라이드에 그린 그림이에요." + SAMPLEN + REAL + FONTN)

o, ed, br = errframe("e-column", "column에서 가로 가운데는 justify-content가 아니에요", [".wrap {", "  display: flex;", "  flex-direction: column;", "}", ".a {", "  justify-content: center;", "}", ".b {", "  align-items: center;", "}"], "err-column", 440, fs=28)
wr = B["err-column"]["wrap"]
x_, y_, w_, h_ = br.box(wr[0], 4)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
x_, y_, w_, h_ = br.box(wr[1], 4)
o.append(box(2, round(x_), round(y_), round(w_), round(h_), GR, 5, 10))
o.append(tint(1, *ed.band(5), RED, 0.28))
o.append(tint(2, *ed.band(8), GR, 0.28))
o.append(caption("column이면 주축이 세로라서 가로를 맡는 건 align-items예요.", 960, 3))
W("e-column", o, "flex-direction column으로 바꾼 뒤 가로 가운데에 놓으려고 justify-content center를 쓰면 아무 일도 없어요. column에서는 주축이 세로라서 justify-content는 세로를 맡아요. 부모 키가 내용만큼이라 세로로도 움직일 자리가 없어요. 가로를 맡는 건 교차축의 align-items예요. align-items center를 쓰면 자식들이 가로 가운데로 모여요." + SAMPLEN + REAL + FONTN)

# ---------- part 7: 카페 하루 ----------
CAFECSS = open(os.path.join(HERE, "..", "examples", "cafe-site", "style.css")).read().rstrip("\n").split("\n")
o = [sec("x-header")] + head("실제 상황", "카페 하루 머리말: 가게 이름은 왼쪽, 메뉴는 오른쪽", CSSC)
idx = [i for i, l in enumerate(CAFECSS) if l == "header {"][-1]
HR = CAFECSS[idx:idx + 5]
ed = cssed(96, 196, 700, HR, 26, "ed-xh", None, 1.5, folder="cafe-site")
o.append(ed.html())
o.append(tint(1, *ed.band(2), MAX, 0.30))
o.append(tint(2, *ed.band(3), CRX, 0.30))
hd0 = B["cafe-c0"]["header"][0]
b1 = Br(860, 196, 964, round(BR_BAR + (hd0[3] + 16) * 964 / 900), "cafe-c0", CAFE, 0, tid="br-xh1", title="카페 하루")
o.append(b1.html())
hd = B["cafe"]["header"][0]
b2 = Br(860, 196 + b1.h + 70, 964, round(BR_BAR + (hd[3] + 16) * 964 / 900), "cafe", CAFE, 0, tid="br-xh2", title="카페 하루")
o.append(b2.html())
o.append(label(860, 196 + b1.h + 14, "전: 이름 아래 세로 목록", RED, 26))
o.append(label(860, b2.top + b2.h + 14, "후: space-between으로 양 끝에, center로 세로 가운데", GR, 26, fade(1)))
h1 = B["cafe"]["h1"][0]
nu = B["cafe"]["navul"][0]
x1_, y1_, w1_, h1_ = b2.box(h1, 0)
x2_, y2_, w2_, h2_ = b2.box(nu, 0)
o.append(f'<div{fade(1)} style="position:absolute;left:{x1_ + w1_ + 12:.0f}px;top:{y2_ + h2_ / 2 - 3:.0f}px;width:{x2_ - x1_ - w1_ - 24:.0f}px;height:6px;background:repeating-linear-gradient(90deg, {MAX} 0 14px, transparent 14px 24px)"></div>')
o.append(note(96, 196 + ed.h + 40, 700, "header의 자식은 h1과 nav 둘이에요. 남는 자리를 둘 사이에 다 넣으니 양 끝에 붙어요. 메뉴 줄은 프로필과 같은 nav ul 규칙이에요.", SUB, 28, rise(3)))
W("x-header", o, "카페 하루 머리말은 가게 이름 h1과 메뉴 nav 두 자식으로 돼 있어요. header에 display flex를 걸고 justify-content space-between을 쓰면 첫 자식은 왼쪽 끝, 마지막 자식은 오른쪽 끝에 붙어요. align-items center로 큰 가게 이름과 작은 메뉴 글자의 세로 가운데를 맞춰요. 메뉴는 3강의 막대 구분 대신 프로필처럼 ul과 li로 바꾸고 같은 nav ul 규칙을 줬어요." + REAL + FONTN)

o = [sec("x-menu")] + head("실제 상황", "메뉴판: 카드는 wrap으로 줄 바꾸고, 카드 안은 column", CSSC)
i1 = [i for i, l in enumerate(CAFECSS) if l.startswith(".menu-list {")][0]
MR = CAFECSS[i1:i1 + 12]
ed = cssed(96, 196, 700, MR, 26, "ed-xm", None, 1.42, folder="cafe-site")
o.append(ed.html())
o.append(tint(1, *ed.band(2), ITEM, 0.30))
o.append(tint(2, *ed.band(6), ITEM, 0.30))
o.append(tint(3, *ed.band(8, 3), MAX, 0.30))
ml = B["cafe"]["menulist"][0]
bm = Br(920, 196, 880, round(BR_BAR + (ml[3] + 32) * 880 / 900), "cafe", CAFE, ml[1] - 16, tid="br-xm", title="카페 하루")
o.append(bm.html())
art = B["cafe"]["article"]
x_, y_, w_, h_ = bm.box(art[3], 6)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), ITEM, 5, 12))
o.append(tag(x_ + w_ + 24, y_ + 80, "자리가 모자라 다음 줄로", ITEM, 1, 26))
x_, y_, w_, h_ = bm.box(art[0], 6)
o.append(box(3, round(x_), round(y_), round(w_), round(h_), MAX, 5, 12))
o.append(note(96, 196 + ed.h + 30, 700, "카드 하나는 이름, 사진, 가격이 세로로 서고 가운데로 모여요. 메뉴가 늘어도 규칙은 그대로예요.", SUB, 26, rise(4)))
W("x-menu", o, "오늘의 메뉴 네 개를 div class menu-list로 묶고 flex-wrap wrap을 줬어요. 카드는 width 200px이라 한 줄에 셋이 들어가고 넷째는 다음 줄로 내려가요. 카드 안도 flex예요. article에 flex-direction column과 align-items center를 줘서 이름, 사진, 가격이 세로로 서고 가운데에 모여요. 부모이면서 동시에 다른 flex의 자식일 수도 있다는 걸 이 카드가 보여 줘요. 8강의 카드 아래 여백은 gap이 대신하니 0으로 지웠어요." + REAL + FONTN)

o = [sec("x-cafe")] + head("실제 상황", "카페 하루 첫 화면 전후를 끌어서 비교해요", CSSC)
o.append(compare("cmp2", 96, 196, CMP_W, CMP_H, cmp_img("cafe-c0", "#f6f1e8"), cmp_img("cafe", "#f6f1e8"), 50))
o.append(f'<div style="position:absolute;left:96px;top:915px">' + chip("8강 끝 화면", RED, "#FFFFFF", 26) + '</div>')
o.append(f'<div style="position:absolute;left:{96 + CMP_W}px;top:915px;transform:translateX(-100%)">' + chip("9강 끝 화면", BL, "#FFFFFF", 26) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:985px;display:flex;flex-direction:row;align-items:center;gap:14px">'
         + chip("header", CON, CONBG, 26) + chip("nav ul", CON, CONBG, 26) + chip(".menu-list", CON, CONBG, 26) + chip(".menu-list article", ITEM, ITEMBG, 26) + chip("footer", CON, CONBG, 26) + '</div>')
W("x-cafe", o, "카페 하루 첫 화면을 8강 끝과 비교해 봐요. 머리말은 이름과 메뉴가 한 줄에 양 끝으로, 메뉴판은 카드가 세 장씩 줄을 서요. 맨 아래 꼬리말도 header처럼 space-between을 줘서 주소는 왼쪽, 전화는 오른쪽에 놓았어요. 전체 규칙은 examples/cafe-site/style.css에 있어요. 눌러 보는 장이라 PDF에는 처음 화면만 들어가요." + REAL + FONTN)

# ---------- closing ----------
o = [sec("trouble")] + head("정리", "막히면 이 표를 봐요", CSSC)
TR = [("규칙을 썼는데 줄이 안 서요", "flex를 자식에 걸었어요", "줄 세울 것들의 부모에"), ("메뉴에 점이 겹쳐요", "목록 모양이 남았어요", "list-style: none; padding: 0;"),
      ("세로 가운데가 안 돼요", "부모 키가 내용만큼이에요", "부모 height, 또는 큰 자식"), ("justify-content가 안 먹어요", "철자, 또는 column이라 축이 바뀜", "F12 Styles, align-items"),
      ("카드가 찌그러져요", "nowrap이라 줄여서 넣어요", "flex-wrap: wrap;"), ("카드 폭이 제각각이에요", "내용만큼 폭을 잡아요", "자식에 flex: 1;")]
for j, h_ in enumerate(["이렇게 보이면", "이래서예요", "이렇게 고쳐요"]):
    o.append(p(f"position:absolute;left:{[96, 700, 1250][j]}px;top:200px;font-size:28px;font-weight:700;color:{GRAY}", h_))
for i, (a, b, c) in enumerate(TR):
    y = 270 + i * 120
    o.append(f'<div{rise(1)}{DELAY(i * 80)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:100px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 22}px;width:580px;font-size:30px;font-weight:700;color:{RED};word-break:keep-all", e(a), rise(1) + DELAY(i * 80)))
    o.append(p(f"position:absolute;left:700px;top:{y + 22}px;width:520px;font-size:28px;color:{INK};word-break:keep-all", e(b), rise(1) + DELAY(i * 80)))
    o.append(p(f"position:absolute;left:1250px;top:{y + 22}px;width:570px;font-family:{MONO};font-size:26px;font-weight:700;color:{GR};word-break:keep-all", e(c), rise(1) + DELAY(i * 80)))
W("trouble", o, "막히면 이 표를 봐요. 줄이 안 서면 flex를 부모에 걸었는지 봐요. 메뉴에 점이 겹치면 list-style none과 padding 0을 줘요. 세로 가운데가 안 되면 부모 키를 봐요. justify-content가 안 먹으면 철자와 flex-direction을 봐요. 카드가 찌그러지면 wrap, 폭이 제각각이면 flex 1이에요. 모두 오류 메시지 없이 화면만 다른 문제라서 F12의 flex 배지와 Styles 칸으로 확인해요.")

o = [sec("recap")] + head("정리", "어떤 속성을 언제 쓰는지 한 장에 모았어요", CSSC)
RC = [("display: flex", CON, "자식들을 한 줄로 세울 때 (부모)"), ("gap", GAPC, "자식 사이에만 간격 (부모)"), ("justify-content", MAX, "주축에서 앞, 가운데, 양 끝, 뒤 (부모)"),
      ("align-items", CRX, "교차축에서 늘리기, 위, 가운데 (부모)"), ("flex-direction", MAX, "세로로 세우려면 column (부모)"), ("flex-wrap", ITEM, "넘치면 다음 줄로 wrap (부모)"), ("flex: 1", ITEM, "부모 폭을 똑같이 나눠 갖기 (자식)")]
for i, (k, c, d) in enumerate(RC):
    y = 196 + i * 104
    o.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:90px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             + p(f"width:420px;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", e(k)) + p(f"flex:1;font-size:30px;color:{INK};word-break:keep-all", e(d)) + '</div>')
o.append(caption("다음 10강에서는 grid로 페이지 전체 틀과 카드 격자를 짜요. flex는 한 줄, grid는 가로세로 칸이에요.", 955, 2))
W("recap", o, "오늘 쓴 속성을 정리해요. 부모에 display flex를 걸면 자식들이 한 줄로 서요. gap으로 사이를 띄우고, justify-content로 주축 위치를, align-items로 교차축 위치를 정해요. 세로로 세우려면 flex-direction column, 넘치면 다음 줄로 보내려면 flex-wrap wrap이에요. 자식에는 flex 1을 줘서 부모 폭을 똑같이 나눠 가져요. 다음 10강에서는 grid로 페이지 전체 틀과 카드 격자를 짜요.")

o = [sec("cheatsheet")] + head("한 장 요약", "flex 한눈에 보기", CSSC)
o.append(mini(96, 200, 820, 120, order=None, gap=20, attrs=" "))
o.append(p(f"position:absolute;left:96px;top:334px;font-family:{MONO};font-size:24px;font-weight:700;color:{CON}", "display: flex; gap: 20px;"))
o.append(mini(96, 420, 820, 120, gap=16, justify="space-between", attrs=" "))
o.append(p(f"position:absolute;left:96px;top:554px;font-family:{MONO};font-size:24px;font-weight:700;color:{MAX}", "justify-content: space-between;"))
o.append(mini(96, 640, 820, 180, gap=16, align="center", tall=[60, 120, 60], attrs=" "))
o.append(p(f"position:absolute;left:96px;top:834px;font-family:{MONO};font-size:24px;font-weight:700;color:{CRX}", "align-items: center;"))
SHEET = ["/* 메뉴 줄 */", "nav ul {", "  display: flex;", "  gap: 24px;", "  list-style: none;", "  margin: 0;", "  padding: 0;", "}", "", "/* 같은 폭 카드 */", ".cards {", "  display: flex;", "  gap: 16px;", "}", ".cards article {", "  flex: 1;", "}",
         "", "/* 줄 바꾸는 메뉴판 */", ".menu-list {", "  display: flex;", "  flex-wrap: wrap;", "}"]
ed = Ed(980, 196, 844, SHEET, fname="style.css", fs=24, nums=list(range(1, len(SHEET) + 1)), tid="ed-sheet", lh=1.3, folder="정리", h=820)
o.append(ed.html())
W("cheatsheet", o, "오늘 쓴 규칙을 복사해서 쓸 수 있게 모았어요. 왼쪽 세 그림은 같은 flex 규칙으로 슬라이드에 직접 그린 거예요. 메뉴 줄, 같은 폭 카드, 줄 바꾸는 메뉴판 세 가지 모양으로 가로 배치는 거의 다 풀려요. 값은 숫자만 바꿔서 쓰면 돼요.")

# ---------- order and toc ----------
want = ["cover", "toc", "setup", "why", "big", "smallest",
        "defaults", "gap", "justify", "align", "direction", "wrap",
        "grow", "who",
        "p-menu1", "p-menu2", "p-intro", "p-cards1", "p-cards2", "x-profile", "f12",
        "compare61",
        "e-child", "e-center", "e-typo", "e-column",
        "x-header", "x-menu", "x-cafe", "trouble", "recap", "cheatsheet"]
assert sorted(want) == sorted(ORDER), (set(want) ^ set(ORDER))
ORDER[:] = want
SECTIONS.update({"intro": {"description": "들어가기", "start": "cover"}, "p1": {"description": "왜 필요한가와 큰 그림", "start": "why"},
                 "p2": {"description": "부모가 정하는 것", "start": "defaults"}, "p3": {"description": "자식에 거는 것", "start": "grow"},
                 "p4": {"description": "프로필에 적용하기", "start": "p-menu1"}, "p5": {"description": "8강과 비교와 자주 하는 실수", "start": "compare61"},
                 "p6": {"description": "실제 상황", "start": "x-header"}, "end": {"description": "정리", "start": "trouble"}})
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts_ = [("Lightbulb", BL, "왜 필요한가와 큰 그림", "why", "smallest"), ("Archive", OR, "부모가 정하는 것", "defaults", "wrap"), ("Code", PUR, "자식에 거는 것", "grow", "who"),
          ("Book", TEAL, "프로필에 적용하기", "p-menu1", "f12"), ("Warning", RED, "8강과 비교와 자주 하는 실수", "compare61", "e-column"), ("Star", GR, "실제 상황", "x-header", "x-cafe")]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b) in enumerate(parts_):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    t.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:38px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{page[a]}–{page[b]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page["setup"]}쪽은 준비, {page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때와 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 블록이 옆으로 안 가는 장면과 부모, 자식, 두 축의 큰 그림을 봐요. 2파트는 부모에 쓰는 속성, 3파트는 자식에 쓰는 flex 1이에요. 4파트에서 프로필에 하나씩 적용하고, 5파트에서 8강과 비교하고 자주 하는 실수 네 가지를 봐요. 6파트는 카페 하루 완성이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-19T09:00:00Z"}, "lists": "css", "title": "flex로 가로 배치하기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
