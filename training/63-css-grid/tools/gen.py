"""Generates every slide of the CSS grid deck (10강) and slides/deck.json.

Story: chapter 62 put the menu and the three diary cards in a row with flex. Part 1: with five cards flex-wrap splits each
line on its own (the last two cards grow wider), and the aside still sits under main because a row of main and aside
needs one more wrapper. The big picture names the parts of a grid (container, line, track, cell, area, gap). Part 2:
display: grid alone, grid-template-columns in px, fr, repeat(), gap, % against fr, rows that appear by themselves and
grid-template-rows. Part 3: F12's grid badge, grid-column: span 2, line numbers (1 / -1), grid-template-areas, grid-area
and the "." cell. Part 4: flex against grid, and 57, 61, 62 side by side. Part 5: grid on the child, aside left inside
main, areas that are ignored as a whole, a typo in an area name, a stretched aside (align-self: start), a fixed width that
spills out of the grid. Part 6: the diary cards, the profile page frame (slider), 카페 하루's menu with .pick span 2.
Then trouble, recap, cheat sheet.

Every browser picture is a real Chromium screenshot (tools/shots.js, served at 127.0.0.1:3000 like Live Preview). The
purple dashed lines and line numbers are Chromium's own DevTools grid overlay (CDP Overlay.setShowGridOverlays) on a
headed browser under xvfb. Each CSS stage of the profile page (tools/stages/s0.css to s4.css, s4 is
examples/profile/style.css) and the small samples (tools/samples/*.html from make_samples.py) get their own screenshot;
element boxes and computed grid values are in tools/out/boxes.json and shots.log.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide: the browser window with the grid, the editor or the drawn grid; the rest small (framing.md)
2. terms are labelled on the picture with leader tags in their own color, not in cards (annotations.md)
3. say it once: notes carry the explanation, the slide keeps one caption or one why-line (craft.md, Restraint)
4. no empty bands: the browser window is cropped to the part that matters (craft.md; framing.md 4)
5. a comparison changes one thing: same five boxes, one value different (teaching.md, Making a comparison)
6. one color per idea on every slide: grid container and lines purple, gap teal, tracks blue, items orange, flex green
   (craft.md, Color and looks)
7. real chrome only where it helps: VS Code dark editor and a browser bar with the Live Preview address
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
    def __init__(self, left, top, w, lines, fname="index.html", fs=26, start=1, tid=None, attrs="", lh=1.5, h=None, gutter=None, line_attrs=None, folder="profile", nums=None, toks=None, syn=None):
        self.nums, self.toks, self.synf = nums, toks, syn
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
        c = ((self.synf or SYNFN)(l) if l != "⋯" else f'<span style="color:{ED_LN}">⋯</span>') if l else "&#160;"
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
SHOT_W = 900      # css width of the sample pages (screenshots are deviceScaleFactor 2)


def crop_b64(name, y0, y1, cw=SHOT_W, x0=0):
    im = Image.open(os.path.join(SHOTS, name + ".png")).convert("RGB")
    im = im.crop((int(x0 * 2), int(y0 * 2), int((x0 + cw) * 2), min(im.height, int(y1 * 2))))
    if y1 * 2 > im.height + int(y0 * 2):
        pass
    im = im.quantize(256, dither=Image.Dither.NONE)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


class Br:
    """A browser window showing css px y0.. of a screenshot, scaled to width w."""
    def __init__(self, left, top, w, h, shot, url="127.0.0.1:3000/index.html", y0=0, tid=None, attrs="", title="김하늘의 프로필", cw=SHOT_W, x0=0):
        self.left, self.top, self.w, self.h, self.shot, self.url, self.y0 = left, top, w, h, shot, url, y0
        self.x0 = x0
        self.cw = cw
        self.s = w / cw
        self.tid, self.attrs, self.title = tid, attrs, title

    def X(self, x):
        return self.left + (x - self.x0) * self.s

    def Y(self, y):
        return self.top + BR_BAR + (y - self.y0) * self.s

    def box(self, b, pad=0, clip=True):
        x, y, w, h = b
        w = min(w, self.x0 + self.cw - x - 6)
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
        b64 = crop_b64(self.shot, self.y0, self.y0 + ch / self.s, self.cw, self.x0)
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


B = BOXES
PROF_LABEL = "127.0.0.1:3000/index.html"

# ---------- 63 ----------
GC, GAPC, TRK, ITM, FLX = PUR, TEAL, BL, OR, GR
ITBG, ITED = "#FDE2BF", "#E0A35C"
PW = 1200          # css width of the profile and cafe screenshots
PRAC = "127.0.0.1:3000/practice.html"
OVN = " 보라 점선과 선 번호는 개발자 도구의 grid 표시를 켜고 찍은 실제 화면이에요."
SAMP = " 연습용 페이지(tools/samples)를 실제 Chromium으로 연 캡처예요."
JSC = CSSC


def why(text, order=None):
    at = rise(order) if order else ""
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:976px;max-width:1400px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#FFF8E6;border:2px solid #E9D18C">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{JSC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", e(text)) + '</div>')


def ed(left, top, w, lines, fs=28, tid=None, lh=1.5, h=None, fname="style.css", folder="profile", start=1, syn=None):
    return Ed(left, top, w, lines, fname=fname, fs=fs, nums=list(range(start, start + len(lines))), tid=tid, lh=lh, h=h, folder=folder, syn=syn)


def code(x, y, text, color=INK, fs=30, attrs="", bg=None):
    b = f"background:{bg};border-radius:10px;padding:4px 16px;" if bg else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.35;color:{color};white-space:pre;{b}", text, attrs)


def sb(left, top, w, shot, y1, y0=0, cw=SHOT_W, url=PRAC, tid=None, attrs=""):
    """A browser window sized to show css y0..y1 of a screenshot."""
    s = w / cw
    return Br(left, top, w, round(BR_BAR + (y1 - y0) * s), shot, url, y0, tid=tid, attrs=attrs, cw=cw)


def item_rect(x, y, w, h, t, attrs="", fs=30, bg=ITBG, bd=ITED, color="#8A4F00"):
    return (f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;background:{bg};border:3px solid {bd};border-radius:10px;'
            f'display:flex;align-items:center;justify-content:center"><p style="font-family:{SANS};font-size:{fs}px;font-weight:700;color:{color}">{t}</p></div>')


def fixrow(top, bad, good, order, size=30, left=96, w=1728):
    return fix(left, top, bad, good, order, size, w)


def fix(left, top, bad, good, order, size=30, w=1728):
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
            + p(f"font-size:{size}px;font-weight:900;color:{RED}", "✕")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + arrow(70)
            + p(f"font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:{GRBG};border:3px solid {GR};border-radius:14px;padding:6px 20px;white-space:pre", e(good)) + '</div>')


def crop_img(name, y0, y1, w, cw=SHOT_W, left=0, x0=0):
    return f'<img src="data:image/png;base64,{crop_b64(name, y0, y1, cw, x0)}" style="position:absolute;left:{left}px;top:0;width:{w}px;display:block">'


def cols(name):
    return [float(v[:-2]) for v in B[name]["computed"]["cols"].split()]



def dcell(x, y, w, h, r=6, op=1):
    # dashed grid cell as SVG so boxcheck does not treat it as a text box
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;opacity:{op}" viewBox="0 0 {w} {h}">'
            f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="{r}" fill="none" stroke="{GC}" stroke-width="3" stroke-dasharray="10 6"/></svg>')

# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · HTML과 CSS 10강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">grid로<br>칸 나누기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">부모에 가로줄과 세로줄을 긋고<br>자식을 칸에 채워 넣어요</p>']
cov.append(f'<div style="position:absolute;left:1160px;top:180px;width:640px;height:720px;background:#FFFFFF;border-radius:24px"></div>')
gx0, gy0, cw_, ch_, g_ = 1200, 220, 180, 196, 20
for r in range(3):
    for c in range(3):
        cov.append(dcell(gx0 + c * (cw_ + g_), gy0 + r * (ch_ + g_), cw_, ch_, 8, 0.55))
cov.append(item_rect(gx0, gy0, cw_ * 3 + g_ * 2, ch_, "header", rise(2), 32))
cov.append(item_rect(gx0, gy0 + ch_ + g_, cw_ * 2 + g_, ch_ * 2 + g_, "main", rise(3), 32))
cov.append(item_rect(gx0 + 2 * (cw_ + g_), gy0 + ch_ + g_, cw_, ch_, "aside", rise(4), 30))
cov.append(item_rect(gx0 + 2 * (cw_ + g_), gy0 + 2 * (ch_ + g_), cw_, ch_, "footer", rise(5), 30))
cov.append(shine(6, "cov-h1"))
W("cover", cov, "grid는 부모에 가로줄과 세로줄을 그어 칸을 만들고, 자식을 그 칸에 채워 넣는 배치 방법이에요. 9강의 flex는 한 줄씩 나란히 놓았어요. 오늘은 카드를 줄과 칸에 맞춰 세우고, 프로필 페이지 전체 틀을 머리, 본문, 옆 칸, 바닥으로 나눠요. 고치는 파일은 style.css가 거의 다예요.")
ORDER.append("toc")

# ---------- setup ----------
o = [sec("setup")] + head("들어가기", "9강에서 만든 profile 폴더를 이어서 고쳐요", WEB)
TREE = [("profile/", INK, 0, True, None), (".vscode/", GRAY, 1, True, "1강 실행 설정"), ("about.html", GRAY, 1, False, "56"), ("blog/", GRAY, 1, True, None),
        ("images/", GRAY, 1, True, None), ("me.png", GRAY, 2, False, "56 사진"), ("index.html", WEB, 1, False, "카드 두 장 더하기, aside 옮기기"), ("style.css", WEB, 1, False, "오늘 고칠 파일")]
for i, (n_, c_, d, folder, t_) in enumerate(TREE):
    y = 220 + i * 74
    s_ = ("▸ " if folder else "") + n_
    o.append(p(f"position:absolute;left:{96 + d * 56}px;top:{y}px;font-family:{MONO};font-size:32px;font-weight:700;line-height:64px;color:{c_};white-space:nowrap", e(s_), (rise(1) + DELAY(i * 60)) if i else ""))
    if t_:
        o.append(tag(96 + d * 56 + tw(s_, 32) + 30, y + 32, t_, WEB if c_ == WEB else GRAY, 1, 26))
STEPS = [("VS Code에서 profile 폴더 열기", "54"), ("index.html을 Live Preview로 띄우기", "127.0.0.1:3000"), ("style.css를 고치고 저장하기", "9강 끝 파일에서 시작"), ("6파트에서 cafe-site 폴더도 열어요", "카페 하루 메뉴판")]
for i, (t_, s2) in enumerate(STEPS):
    y = 250 + i * 150
    o.append(f'<div{rise(2 + i)} style="position:absolute;left:1060px;top:{y}px;width:760px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + num(i + 1, WEB, 40) + '<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-size:32px;font-weight:700;color:{INK}", e(t_)) + p(f"font-size:24px;color:{GRAY}", e(s2)) + '</div></div>')
o.append(caption("HTML은 두 번만 고쳐요. 공부 일기 카드를 다섯 장으로 늘릴 때, aside를 main 밖으로 꺼낼 때예요.", 900, 6))
W("setup", o, "9강에서 만든 profile 폴더를 그대로 써요. VS Code에서 폴더를 열고 index.html을 Live Preview로 띄워 둬요. 주소는 127.0.0.1:3000/index.html이에요. 9강에서 메뉴 줄과 소개, 공부 일기 카드 세 장을 flex로 가로로 놓았어요. 오늘은 그 style.css에 grid 규칙을 더해요. HTML은 두 번만 고쳐요. 공부 일기 카드를 다섯 장으로 늘릴 때와 aside를 main 밖으로 꺼낼 때예요. 6파트에서는 카페 하루(cafe-site) 메뉴판도 같은 방법으로 바꿔요.")

# ---------- why: cards ----------
o = [sec("why")] + head("왜 필요한가", "카드가 다섯 장이 되니 아래 줄만 넓어졌어요", CSSC)
br = Br(96, 190, 1060, 780, "p-s1", PROF_LABEL, 1100, tid="br-why", cw=760, x0=220)
o.append(br.html())
arts = B["p-s1"]["article"]
for k in range(3):
    x_, y_, w_, h_ = br.box(arts[k], 0)
    o.append(obox(x_, y_, w_, h_, BL, fade(1), 4, r=10))
    if k == 0:
        o.append(code(x_ + w_ / 2 - 62, y_ - 24, "213px", BL, 28, fade(1), "#E8EEFB;border:3px solid " + BL))
for k in (3, 4):
    x_, y_, w_, h_ = br.box(arts[k], 0)
    o.append(box(2, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
    o.append(code(x_ + w_ / 2 - 62, y_ + h_ - 24, "328px", RED, 28, fade(2), "#FBE9E9;border:3px solid " + RED))
PAINS = [("위 줄은 세 장, 아래 줄은 두 장", BL), ("아래 두 장이 남는 자리를 나눠 가져서 넓어요", RED), ("flex는 줄마다 따로 나눠요", OR)]
for i, (t_, c_) in enumerate(PAINS):
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:1210px;top:{200 + i * 120}px;width:614px;display:flex;flex-direction:row;align-items:center;gap:22px">'
             + num(i + 1, c_, 40) + p(f"font-size:32px;font-weight:700;line-height:1.35;color:{INK};word-break:keep-all", e(t_)) + '</div>')
WHYC = cssfile("s1")[-7:]
ew = ed(1210, 590, 614, WHYC, fs=24, tid="ed-why")
o.append(ew.html())
o.append(note(1210, 942, 614, "min-width는 이보다 좁아지지 않게 막아요.", SUB, 26, rise(3)))
o.append(caption("칸을 가로와 세로로 같이 맞추려면 줄 하나씩 보는 flex로는 모자라요.", 990, 4))
W("why", o, "9강에서 공부 일기 카드 세 장을 flex로 한 줄에 놓았어요. 카드를 다섯 장으로 늘리고 flex-wrap으로 줄을 넘기면 이렇게 돼요. min-width는 카드가 200px보다 좁아지지 않게 막는 속성이에요. 이게 없으면 다섯 장이 한 줄에 좁게 서요. 위 줄은 세 장이 213px씩, 아래 줄은 두 장이 328px씩이에요. flex는 줄마다 따로 자리를 나눠서 아래 줄 두 장이 남는 자리를 나눠 가졌어요. 카드를 표처럼 같은 칸에 맞추려면 가로와 세로를 같이 보는 도구가 필요해요." + REAL + FONTN)

# ---------- why: page frame ----------
o = [sec("why-frame")] + head("왜 필요한가", "aside를 본문 옆으로 옮기고 싶어요", CSSC)
br = Br(96, 190, 820, 700, "p-s0", PROF_LABEL, 1293, tid="br-why2", cw=760, x0=220)
o.append(br.html())
x_, y_, w_, h_ = br.box(B["p-s0"]["aside"][0], 6)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
o.append(p(f"position:absolute;left:96px;top:910px;font-size:30px;font-weight:800;color:{RED}", "↑ aside가 본문 맨 아래에 깔려요", fade(1)))
FX0, FY0 = 1000, 230
o.append(f'<div{rise(2)} style="position:absolute;left:{FX0}px;top:{FY0}px;width:824px;height:560px;background:#FFFFFF;border-radius:16px"></div>')
o.append(item_rect(FX0 + 30, FY0 + 30, 764, 110, "header", rise(2), 30, TBG["header"], TC["header"], TC["header"]))
o.append(item_rect(FX0 + 30, FY0 + 160, 520, 260, "main", rise(2), 30, TBG["main"], TC["main"], TC["main"]))
o.append(item_rect(FX0 + 570, FY0 + 160, 224, 140, "aside", rise(3), 30, TBG["aside"], TC["aside"], TC["aside"]))
o.append(item_rect(FX0 + 30, FY0 + 440, 764, 90, "footer", rise(2), 30, TBG["footer"], TC["footer"], TC["footer"]))
o.append(label(FX0, FY0 - 46, "만들고 싶은 틀", GR, 28, rise(2)))
o.append(note(FX0, 830, 824, "flex로는 main과 aside를 감싸는 div가 하나 더 필요해요. grid는 판 하나에 행과 열을 같이 그어서 이 틀을 한 번에 만들어요.", SUB, 28, rise(4)))
W("why-frame", o, "두 번째 불편함이에요. 9강까지 aside는 main 안 맨 아래에 있었어요. 넓은 화면에서는 본문 옆에 세로 칸으로 두고 싶어요. 오른쪽 그림처럼 머리, 본문과 옆 칸, 바닥 세 줄이에요. flex는 한 방향만 보니까 main과 aside를 감싸는 div를 하나 더 만들고 따로 맞춰야 해요. grid는 행과 열을 한 판에 같이 그어서 이 틀을 한 번에 만들어요." + REAL + FONTN)

# ---------- big picture ----------
o = [sec("bigpic")] + head("큰 그림", "grid는 부모가 판에 줄을 그어 칸을 만들어요", CSSC)
X0, Y0, CW, RH, G = 130, 260, 250, 300, 40
GW, GH = CW * 3 + G * 2, RH * 2 + G
o.append(f'<div id="bp-box" style="position:absolute;left:{X0 - 30}px;top:{Y0 - 30}px;width:{GW + 60}px;height:{GH + 60}px;background:#FFFFFF;border-radius:16px"></div>')
for c in range(2):
    o.append(f'<div{fade(5)} style="position:absolute;left:{X0 + (c + 1) * CW + c * G}px;top:{Y0}px;width:{G}px;height:{GH}px;background:rgba(15,124,134,0.22)"></div>')
o.append(f'<div{fade(5)} style="position:absolute;left:{X0}px;top:{Y0 + RH}px;width:{GW}px;height:{G}px;background:rgba(15,124,134,0.22)"></div>')
o.append(f'<div{fade(3)} style="position:absolute;left:{X0 + CW + G}px;top:{Y0}px;width:{CW}px;height:{GH}px;background:rgba(36,89,201,0.16);border-left:3px solid {TRK};border-right:3px solid {TRK};box-sizing:border-box"></div>')
for r in range(2):
    for c in range(3):
        o.append(dcell(X0 + c * (CW + G), Y0 + r * (RH + G), CW, RH, 6))
o.append(item_rect(X0, Y0 + RH + G, CW, RH, "칸", rise(4), 30))
o.append(f'<div{rise(4)} style="position:absolute;left:{X0 + CW + G}px;top:{Y0 + RH + G}px;width:{CW * 2 + G}px;height:{RH}px;box-sizing:border-box;background:#F6E7EF;border:3px solid {MAG};border-radius:10px;display:flex;align-items:center;justify-content:center"><p style="font-size:30px;font-weight:700;color:{MAG}">영역 (칸 두 개)</p></div>')
o.append(f'<div{fade(1)} style="position:absolute;left:{X0 - 8}px;top:{Y0 - 8}px;width:{GW + 16}px;height:{GH + 16}px;box-sizing:border-box;border:5px solid {GC};border-radius:12px"></div>')
lxs = [X0, X0 + CW + G / 2, X0 + 2 * CW + G * 1.5, X0 + GW]
for i, lx in enumerate(lxs):
    o.append(p(f"position:absolute;left:{lx - 22:.0f}px;top:{Y0 - 76}px;width:44px;height:44px;border-radius:8px;background:{GC};color:#FFFFFF;font-family:{MONO};font-size:26px;font-weight:700;line-height:44px;text-align:center", str(i + 1), fade(2)))
LEG = [("컨테이너 (판)", GC, "display: grid를 준 부모. 바로 아래 자식만 칸에 들어가요."),
       ("선 (line)", GC, "칸을 가르는 줄. 왼쪽부터 1, 2, 3, 4로 세요."),
       ("트랙 (track)", TRK, "선 두 개 사이 한 줄. 세로로 서면 열, 가로로 누우면 행."),
       ("칸과 영역 (cell, area)", ITM, "칸 하나, 또는 칸 여러 개를 묶은 자리."),
       ("간격 (gap)", GAPC, "트랙 사이 빈 자리. 바깥 끝에는 안 생겨요.")]
for i, (k, c, d) in enumerate(LEG):
    y = 200 + i * 150
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:1110px;top:{y}px;width:714px;display:flex;flex-direction:column;gap:8px;border-left:10px solid {c};padding-left:24px">'
             + p(f"font-size:32px;font-weight:700;color:{c}", e(k)) + p(f"font-size:26px;line-height:1.4;color:{SUB};word-break:keep-all", e(d)) + '</div>')
W("bigpic", o, "grid의 부품 이름을 먼저 봐요. display: grid를 준 부모가 판, 곧 컨테이너예요. 판에는 세로선과 가로선이 그어지고, 선에는 왼쪽부터 1, 2, 3, 4 번호가 붙어요. 선 두 개 사이의 한 줄이 트랙이고, 세로 트랙이 열, 가로 트랙이 행이에요. 행과 열이 만나는 네모가 칸이고, 칸 여러 개를 묶으면 영역이에요. 트랙 사이 빈 자리가 간격이에요. 오늘 배우는 속성은 모두 이 부품 중 하나를 정해요. 이 장의 그림은 같은 규칙을 슬라이드에 직접 그린 거예요.")

# ---------- smallest ----------
o = [sec("smallest")] + head("가장 작은 예제", "display: grid만 쓰면 화면은 그대로예요", CSSC)
e1 = ed(96, 196, 700, [".wrap {", "  display: grid;", "}"], fs=40, tid="ed-small", lh=1.55, h=330)
o.append(e1.html())
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(1), 40 * 1.55, ED_BG, CSSC))
b1 = sb(964, 196, 860, "g-block", 310, tid="br-small1")
b2 = sb(964, 196 + b1.h + 26, 860, "g-grid-ov", 310, tid="br-small2", attrs=fade(2))
o.append(b1.html())
o.append(b2.html())
o.append(label(96, 580, "위: 규칙 넣기 전", GRAY, 30, rise(1)))
o.append(label(96, 640, "아래: display: grid를 넣은 뒤", GC, 30, rise(2)))
o.append(note(96, 720, 700, "보라 점선이 판이에요. 열을 안 나눴으니 열 하나에 자식 다섯이 한 줄씩 들어갔어요.", SUB, 28, rise(3)))
gx, gy, gw, gh = b2.box(B["g-grid-ov"]["wrap"][0], 4)
o.append(spot(3, round(gx), round(gy), round(gw), round(gh), pad=10, r=10))
o.append(spot_off(4))
o.append(lspot_off(4))
o.append(why("부모에 한 번 적으면 자식 배치를 부모가 정해요. 자식마다 따로 고치지 않아요.", 4))
W("smallest", o, "판을 까는 한 줄은 display: grid예요. .wrap에만 넣었는데 화면은 그대로예요. 열을 나누지 않았으니 열 하나에 자식 다섯이 한 줄씩 들어가서 원래 블록과 똑같아 보여요. 아래 그림은 F12에서 grid 표시를 켠 화면이에요. 보라 점선이 판이고, 칸이 자식마다 하나씩 생겼어요. 칸을 옆으로 나누는 건 다음 장에서 해요." + SAMP + OVN)

# ---------- px columns ----------
o = [sec("cols-px")] + head("열 나누기", "grid-template-columns에 열마다 너비를 적어요", CSSC)
PXC = [".wrap {", "  display: grid;", "  grid-template-columns: 200px 200px 200px;", "}"]
e1 = ed(96, 196, 1040, PXC, fs=32, tid="ed-px")
o.append(e1.html())
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(2), 32 * 1.5, ED_BG, TRK))
b = sb(96, 540, 1728, "g-px", 190, tid="br-px")
o.append(b.html())
its = B["g-px"]["item"]
for k in range(3):
    x_, y_, w_, h_ = its[k]
    o.append(dim_h(b.X(x_), b.X(x_ + w_), b.Y(y_ + 2 * h_) + 46, "200px", TRK, fade(2), 28))
wx = B["g-px"]["wrap"][0]
rx0 = b.X(its[2][0] + its[2][2])
o.append(box(3, round(rx0 + 6), round(b.Y(wx[1])), round(b.X(wx[0] + wx[2]) - rx0 - 6), round(wx[3] * b.s), GAPC, 5, 10))
o.append(tag(1180, 300, "줄에 적은 값 수 = 열 수", TRK, 1, 30, lead=False))
o.append(tag(1180, 380, "자식 다섯은 왼쪽 위부터 차례로", ITM, 2, 30, lead=False))
o.append(p(f"position:absolute;left:{rx0 + 40:.0f}px;top:{b.Y(wx[1]) + wx[3] * b.s / 2 - 22:.0f}px;font-size:32px;font-weight:800;color:{GAPC}", "남는 자리 252px", fade(3)))
o.append(lspot_off(4))
o.append(why("자식마다 width를 주지 않고 열 너비를 부모에 한 번 적어요.", 4))
W("cols-px", o, "열을 나누는 속성은 grid-template-columns예요. 값을 띄어서 세 개 적으면 열이 세 개고, 하나하나가 그 열의 너비예요. 200px 셋이니 200px짜리 열이 셋 생겼어요. 자식 다섯은 왼쪽 위 칸부터 차례로 채워지고, 넷째부터는 다음 행으로 내려가요. px로 정하면 판이 넓어도 오른쪽에 252px이 비어요. 다음 장의 fr이 이 남는 자리를 나눠 가져요." + SAMP)

# ---------- fr ----------
o = [sec("cols-fr")] + head("열 나누기", "fr은 남는 자리를 몫으로 나눠 가져요", CSSC)
FRS = [("g-fr", "1fr 1fr 1fr", "똑같이 셋으로"), ("g-2fr", "2fr 1fr 1fr", "첫 열이 두 몫"), ("g-mix", "200px 1fr 1fr", "200px을 먼저 빼고 남은 걸 둘로")]
for i, (nm, v, t_) in enumerate(FRS):
    y = 220 + i * 250
    o.append(code(96, y, f'<span style="color:{SUB}">grid-template-columns:</span><br>{e(v)};', TRK, 32, rise(i + 1)))
    o.append(label(96, y + 110, t_, SUB, 26, rise(i + 1)))
    iw = 1100
    s = iw / SHOT_W
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:720px;top:{y}px;width:{iw}px;height:{round(56 * s) + 8}px;overflow:hidden;background:#FFFFFF;border-radius:12px">'
             + f'<img src="data:image/png;base64,{crop_b64(nm, 22, 78)}" style="position:absolute;left:0;top:4px;width:{iw}px"></div>')
    for (x_, y_, w_, h_) in B[nm]["item"][:3]:
        o.append(dim_h(720 + x_ * s, 720 + (x_ + w_) * s, y + round(56 * s) + 56, f"{w_:.0f}", TRK, rise(i + 1), 26))
o.append(why("창 폭이 바뀌어도 비율대로 따라가요. px 값을 다시 계산하지 않아요.", 4))
W("cols-fr", o, "fr은 fraction, 몫이라는 뜻이에요. 남는 자리를 적은 몫만큼 나눠 가져요. 1fr 셋이면 852px을 셋으로 나눠 284px씩이에요. 2fr 1fr 1fr이면 네 몫으로 나눠서 첫 열이 두 몫인 426px, 나머지가 213px씩이에요. px과 섞으면 px을 먼저 빼요. 200px을 빼고 남은 652px을 둘로 나눠 326px씩이에요. 숫자는 F12에서 읽은 실제 너비예요." + SAMP)

# ---------- gap ----------
o = [sec("gap")] + head("열 나누기", "gap은 칸과 칸 사이만 벌려요", CSSC)
GC1 = [".wrap {", "  display: grid;", "  grid-template-columns: 1fr 1fr 1fr;", "  gap: 16px;", "}"]
e1 = ed(96, 196, 800, GC1, fs=28, tid="ed-gap")
o.append(e1.html())
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(3), 28 * 1.5, ED_BG, GAPC))
b1 = sb(950, 196, 874, "g-frgap-ov", 170, tid="br-gap1")
o.append(b1.html())
it = B["g-frgap-ov"]["item"]
o.append(tag(950, b1.top + b1.h + 40, "칸 사이 청록 띠가 16px. 판 바깥 끝에는 없어요", GAPC, 1, 28, lead=False))
GC2 = [".wrap {", "  row-gap: 40px;", "  column-gap: 8px;", "}"]
e2 = ed(96, 560, 800, GC2, fs=28, tid="ed-gap2")
o.append(e2.html().replace('<div id="ed-gap2"', f'<div id="ed-gap2"{rise(2)}', 1))
b2 = sb(950, 560, 874, "g-gap2", 190, tid="br-gap2", attrs=rise(2))
o.append(b2.html())
g2 = B["g-gap2"]["item"]
o.append(dim_v(b2.X(g2[0][0] + g2[0][2] / 2), b2.Y(g2[0][1] + g2[0][3]), b2.Y(g2[3][1]), "40px", GAPC, fade(3), 24))
o.append(tag(950, b2.top + b2.h + 40, "행 사이와 열 사이를 따로 정할 수도 있어요", GAPC, 3, 28, lead=False))
o.append(why("9강 flex의 gap과 같은 이름이에요. 자식마다 margin을 주고 끝에서 빼지 않아요.", 4))
W("gap", o, "gap은 칸과 칸 사이를 벌리는 속성이에요. 9강의 flex에서 쓴 gap과 이름도 뜻도 같아요. 16px을 주면 열 사이와 행 사이가 16px씩 벌어지고, 판의 바깥 끝에는 생기지 않아요. 행 사이와 열 사이를 다르게 하고 싶으면 row-gap과 column-gap으로 따로 적어요. 아래는 행 사이 40px, 열 사이 8px이에요. 자식마다 margin을 주면 마지막 칸에도 여백이 남는데, gap은 사이에만 생겨서 편해요." + SAMP + OVN)

# ---------- repeat ----------
o = [sec("repeat")] + head("열 나누기", "같은 값을 되풀이하면 repeat()로 줄여요", CSSC)
o.append(code(96, 210, f'grid-template-columns: <span style="color:{TRK}">1fr 1fr 1fr 1fr</span>;', INK, 40, rise(1)))
o.append(p(f"position:absolute;left:96px;top:290px;font-size:44px;font-weight:900;color:{GRAY}", "=", rise(2)))
o.append(code(96, 360, f'grid-template-columns: <span id="rp"{MARK(3)} style="color:{TRK};background:#E5ECFA;border-radius:8px;padding:0 8px">repeat(4, 1fr)</span>;', INK, 40, rise(2)))
o.append(tag(96 + tw("grid-template-columns: ", 40), 470, "repeat(몇 번, 무엇을)", TRK, 3, 30, lead=False))
b = sb(96, 560, 1728, "g-repeat", 170, tid="br-rp", attrs=rise(4))
o.append(b.html())
o.append(why("열이 열 개라도 1fr을 열 번 적지 않아요. 숫자 하나만 바꿔요.", 5))
W("repeat", o, "1fr을 네 번 적는 대신 repeat(4, 1fr)로 줄일 수 있어요. 괄호 안 앞의 숫자가 되풀이할 횟수, 뒤가 되풀이할 값이에요. 두 줄은 똑같은 판을 만들어요. 열을 다섯으로 바꾸고 싶으면 숫자 4만 5로 고치면 돼요. 오늘 카드 격자는 모두 repeat(3, 1fr)로 써요. 아래는 gap 16px을 같이 준 화면이에요." + SAMP)

# ---------- % vs fr ----------
o = [sec("pct")] + head("열 나누기", "gap과 같이 쓰면 %는 넘치고 fr은 맞아요", CSSC)
pb = sb(96, 300, 852, "g-pct", 170, tid="br-pct")
fb = sb(972, 300, 852, "g-frgap", 170, tid="br-pctfr")
o.append(code(96, 210, "33.3% 33.3% 33.3%;  gap: 16px;", RED, 28, "", "#F8E1E1"))
o.append(code(972, 210, "1fr 1fr 1fr;  gap: 16px;", GR, 28, "", GRBG))
o.append(pb.html())
o.append(fb.html())
it3 = B["g-pct"]["item"][2]
ex, ey, ew_, eh = pb.box(it3, 0)
o.append(ring(1, round(ex + ew_ - 80), round(ey), 80, round(eh), RED, 6))
o.append(note(96, 560, 852, f"33.3% 세 칸이 99.9%를 먼저 차지하고 간격 32px이 더해져요. 페이지 폭이 {B['g-pct']['scrollWidth']}px로 늘어 가로 스크롤이 생겨요.", INK, 30, rise(1)))
o.append(note(972, 560, 852, f"fr은 간격 32px을 먼저 빼고 남은 자리를 나눠요. 칸마다 {cols('g-frgap')[0]:.1f}px, 판 안에 딱 맞아요.", INK, 30, rise(2)))
o.append(code(96, 730, "283.7 × 3 + 16 × 2 = 883 > 852", RED, 34, rise(3), "#F8E1E1"))
o.append(code(972, 730, "(852 − 16 × 2) ÷ 3 = 273.3", GR, 34, rise(3), GRBG))
o.append(caption("gap과 같이 쓸 때는 %보다 fr이 편해요. 계산은 브라우저가 해요.", 880, 4))
W("pct", o, "%로 나누면 어떨까요? 33.3% 셋에 gap 16px을 주면 칸 셋이 판 폭의 99.9%를 먼저 차지하고 간격 32px이 그 위에 더해져서 판 밖으로 나가요. 실제로 페이지 폭이 907px이 되어 가로 스크롤이 생겼어요. fr은 간격을 먼저 빼고 남은 자리를 나눠서 판 안에 딱 맞아요. 그래서 grid에서는 fr을 먼저 써요." + SAMP)

# ---------- rows ----------
o = [sec("rows")] + head("열 나누기", "행은 자식 수에 맞춰 저절로 생겨요", CSSC)
RC1 = [".wrap {", "  display: grid;", "  grid-template-columns: repeat(3, 1fr);", "  gap: 16px;", "}"]
RC2 = [".wrap {", "  display: grid;", "  grid-template-columns: repeat(3, 1fr);", "  grid-template-rows: 140px 60px;", "  gap: 16px;", "}"]
el = ed(96, 196, 852, RC1, fs=24, tid="ed-rows1")
er = ed(972, 196, 852, RC2, fs=24, tid="ed-rows2")
o.append(el.html())
o.append(er.html().replace('<div id="ed-rows2"', f'<div id="ed-rows2"{rise(3)}', 1))
o.append(lspot(3, er.left, er.top, er.w, er.h, er.ly(3), 24 * 1.5, ED_BG, TRK))
BT = 196 + er.h + 28
lb = sb(96, BT, 852, "g-flow-ov", 240, tid="br-flow")
rb = sb(972, BT, 852, "g-rows", 260, tid="br-rows", attrs=rise(3))
o.append(lb.html())
o.append(rb.html())
o.append(note(96, lb.top + lb.h + 24, 852, "열만 정했는데 자식이 일곱이라 행 세 개가 저절로 생겼어요. 높이는 내용만큼이에요.", INK, 28, rise(1)))
x_, y_, w_, h_ = lb.box([24, 164, 852, 54], 6)
o.append(box(2, round(x_), round(y_), round(w_), round(h_), GC, 5, 10))
o.append(note(972, rb.top + rb.h + 24, 852, "행 높이를 정해야 할 때만 grid-template-rows를 적어요. 첫 행 140px, 둘째 행 60px이에요.", INK, 28, rise(4)))
o.append(lspot_off(5))
o.append(why("행은 보통 적지 않아요. 카드가 늘어도 행을 고칠 일이 없어요.", 5))
W("rows", o, "열은 grid-template-columns로 정했지만 행은 적지 않았어요. 그래도 자식이 일곱이면 세 칸씩 채우고 남은 자식을 위해 행이 저절로 생겨요. 높이는 안의 내용만큼이에요. 카드가 몇 장이 되든 행을 고칠 필요가 없다는 뜻이에요. 행 높이를 꼭 맞춰야 할 때는 grid-template-rows에 적어요. 오른쪽은 첫 행 140px, 둘째 행 60px이에요." + SAMP + OVN)

# ---------- F12 grid badge ----------
o = [sec("f12")] + head("칸 여러 개와 영역", "F12의 grid 배지를 누르면 선 번호가 보여요", CSSC)
EL = [("<main>", 0), ("<section>…</section>", 1), ("<section>…</section>", 1), ("<section>…</section>", 1), ("<section>", 1), ("<h2>공부 일기</h2>", 2), ('<div class="cards">', 2), ("<article>…</article>", 3), ("<article>…</article>", 3), ("</div>", 2), ("</section>", 1)]
PX, PY, PWD = 96, 196, 720
rows_ = []
for i, (t_, d) in enumerate(EL):
    extra = ""
    if t_.startswith('<div class="cards">'):
        extra = f'<span id="badge" style="margin-left:14px;font-family:{SANS};font-size:20px;font-weight:700;color:#E3E3E3;background:#5F6368;border-radius:10px;padding:1px 10px">grid</span>'
    rows_.append(f'<div style="height:44px;display:flex;flex-direction:row;align-items:center;padding-left:{24 + d * 30}px{";background:#263D5E" if extra else ""}">' + p(f"font-family:{MONO};font-size:22px;white-space:pre", syn(t_)) + extra + '</div>')
o.append(f'<div id="elpanel" style="position:absolute;left:{PX}px;top:{PY}px;width:{PWD}px;height:600px;background:#282828;border-radius:14px;overflow:hidden">'
         + f'<div style="height:50px;background:#3C3C3C;display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 22px">' + p(f"font-size:22px;color:#FFFFFF;border-bottom:3px solid #8AB4F8", "Elements") + p("font-size:22px;color:#9AA0A6", "Console") + p("font-size:22px;color:#9AA0A6", "Sources") + '</div>'
         + '<div style="padding:12px 0">' + "".join(rows_) + '</div></div>')
o.append(cursor(1, target="badge"))
b = Br(870, 196, 954, 600, "p-s2-ov", PROF_LABEL, 1110, tid="br-f12", cw=PW, attrs=fade(2))
o.append(b.html())
o.append(f'<div style="position:absolute;left:96px;top:840px;width:1728px;display:flex;flex-direction:row;gap:60px">'
         + "".join(f'<div{rise(i + 1)} style="display:flex;flex-direction:row;align-items:center;gap:18px">' + num(i + 1, GC, 36) + p(f"font-size:30px;font-weight:700;color:{INK}", e(t_)) + '</div>'
                   for i, t_ in enumerate(["F12, Elements 탭", "grid 배지 누르기", "판에 점선과 선 번호"])) + '</div>')
o.append(caption("배지는 display: grid인 태그 옆에만 붙어요. 칸이 안 맞을 때 먼저 켜 봐요.", 960, 3))
W("f12", o, "크롬에서 F12를 누르고 Elements 탭을 보면 display: grid인 태그 옆에 grid라는 작은 배지가 붙어요. 배지를 누르면 화면의 그 판에 보라 점선과 선 번호가 그려져요. 오른쪽은 공부 일기 카드 판에 grid 표시를 켠 실제 화면이에요. 열 셋, 행 둘이고 선 번호가 1부터 4까지 붙었어요. 다음 장부터 이 선 번호를 써요. 왼쪽 Elements 칸은 실제 태그 구조를 슬라이드에 그린 그림이에요." + REAL + OVN)

# ---------- span ----------
o = [sec("span")] + head("칸 여러 개와 영역", "grid-column: span 2는 칸 두 개를 차지해요", CSSC)
SPC = [".wrap {", "  display: grid;", "  grid-template-columns: repeat(3, 1fr);", "  gap: 16px;", "}", ".big {", "  grid-column: span 2;", "}"]
e1 = ed(96, 196, 860, SPC, fs=24, tid="ed-span")
o.append(e1.html())
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(6), 24 * 1.5, ED_BG, ITM))
b = sb(96, e1.top + e1.h + 26, 1728, "g-span-ov", 150, y0=14, tid="br-span", attrs=rise(1))
o.append(b.html())
x_, y_, w_, h_ = b.box(B["g-span-ov"]["item"][0], 4)
o.append(box(2, round(x_), round(y_), round(w_), round(h_), ITM, 5, 10))
o.append(lspot_off(2))
o.append(code(1010, 230, '&lt;div class="big"&gt;1&lt;/div&gt;', SUB, 30, rise(2)))
o.append(note(1010, 310, 814, "1번 자식이 칸 두 개를 차지하니 나머지가 한 칸씩 뒤로 밀려요.", INK, 32, rise(2)))
o.append(note(1010, 440, 814, "행으로 합치려면 grid-row: span 2예요.", SUB, 28, rise(3)))
o.append(why("4강 표의 colspan처럼 칸을 합쳐요. HTML 구조는 그대로 두고 CSS에서만 정해요.", 4))
W("span", o, "자식 하나가 칸 여러 개를 차지하게 할 수 있어요. 자식에 grid-column: span 2를 주면 그 자식이 지금 자리에서 열 두 개에 걸쳐요. span은 걸친다는 뜻이에요. 1번이 두 칸을 쓰니 2번은 같은 행 남은 한 칸, 3번부터는 다음 행으로 밀려요. 4강의 표에서 colspan으로 칸을 합친 것과 비슷하지만, grid는 HTML을 건드리지 않고 CSS에서만 정해요. 아래로 합칠 때는 grid-row를 써요." + SAMP + OVN)

# ---------- lines ----------
o = [sec("lines")] + head("칸 여러 개와 영역", "선 번호로 시작과 끝을 적을 수도 있어요", CSSC)
LNC = [".top {", "  grid-column: 1 / -1;", "}", ".mid {", "  grid-column: 2 / 4;", "}"]
e1 = ed(96, 196, 700, LNC, fs=30, tid="ed-line")
o.append(e1.html())
b = sb(96, 580, 1300, "g-line-ov", 226, y0=12, tid="br-line")
o.append(b.html())
li = B["g-line-ov"]["item"]
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(1), 30 * 1.5, ED_BG, GC))
x_, y_, w_, h_ = b.box(li[0], 4)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), GC, 5, 10))
o.append(lspot(2, e1.left, e1.top, e1.w, e1.h, e1.ly(4), 30 * 1.5, ED_BG, ITM))
x_, y_, w_, h_ = b.box(li[2], 4)
o.append(box(2, round(x_), round(y_), round(w_), round(h_), ITM, 5, 10))
o.append(lspot_off(3))
o.append(tag(860, 240, "1 / -1: 첫 선부터 마지막 선까지", GC, 1, 32, lead=False))
o.append(tag(860, 330, "2 / 4: 2번 선부터 4번 선까지", ITM, 2, 32, lead=False))
o.append(note(860, 430, 964, "빗금 앞이 시작 선, 뒤가 끝 선이에요. -1은 오른쪽 끝에서 첫 선이라 열이 몇 개든 마지막 선을 가리켜요.", SUB, 28, rise(3)))
o.append(note(1430, 640, 394, "위쪽 번호는 1, 2, 3, 4, 아래쪽 번호는 끝에서 센 -4, -3, -2, -1이에요.", SUB, 28, rise(3)))
o.append(why("-1은 열 수가 바뀌어도 그대로라 숫자를 고칠 일이 없어요.", 4))
W("lines", o, "span 대신 선 번호로 시작과 끝을 적을 수도 있어요. 빗금 앞이 시작 선, 뒤가 끝 선이에요. 1 / -1은 첫 선부터 마지막 선까지라서 한 행을 통째로 써요. -1은 오른쪽 끝에서 센 첫 선이에요. 2 / 4는 2번 선에서 4번 선까지, 곧 칸 두 개예요. F12의 grid 표시에서 위쪽 번호와 아래쪽 음수 번호를 같이 볼 수 있어요. 머리 띠처럼 한 줄을 다 쓰는 칸은 1 / -1로 적어 두면 열 수를 바꿔도 그대로예요." + SAMP + OVN)

# ---------- areas ----------
o = [sec("areas")] + head("칸 여러 개와 영역", "grid-template-areas로 페이지 그림을 글자로 그려요", CSSC)
ARC = [".wrap {", "  display: grid;", "  grid-template-columns: 1fr 200px;", "  grid-template-areas:", '    "header header"', '    "main aside"', '    "footer footer";', "  gap: 16px;", "}"]
e1 = ed(96, 196, 860, ARC, fs=31, tid="ed-areas")
o.append(e1.html())
b = sb(1000, 196, 824, "g-areas-ov", 310, tid="br-areas")
o.append(b.html())
ai = B["g-areas-ov"]["item"]
for k, (ln, idx, c) in enumerate([(4, [0], BL), (5, [1, 2], GR), (6, [3], SLATE)]):
    o.append(lspot(k + 1, e1.left, e1.top, e1.w, e1.h, e1.ly(ln), 31 * 1.5, ED_BG, c))
    for j in idx:
        x_, y_, w_, h_ = b.box(ai[j], 4)
        o.append(box(k + 1, round(x_), round(y_), round(w_), round(h_), c, 5, 10))
o.append(lspot_off(4))
o.append(note(1000, b.top + b.h + 36, 824, "따옴표 한 줄이 행 하나, 낱말 하나가 칸 하나예요. 같은 이름을 이어 쓰면 칸이 합쳐져요.", INK, 32, rise(4)))
o.append(note(96, e1.top + e1.h + 30, 860, "열 너비는 그대로 grid-template-columns로 정해요. areas는 이름만 붙여요.", SUB, 28, rise(4)))
o.append(why("코드만 봐도 페이지 모양이 보여요. 틀을 바꿀 때 따옴표 안 글자만 옮겨요.", 5))
W("areas", o, "grid-template-areas는 칸마다 이름을 붙여 페이지 그림을 글자로 그려요. 따옴표 한 줄이 행 하나, 그 안의 낱말 하나가 칸 하나예요. 첫 행은 header header라서 두 칸이 header 하나로 합쳐져요. 둘째 행은 main과 aside, 셋째 행은 footer 두 칸이에요. 열 너비는 grid-template-columns로 따로 정해요. 1fr 200px이라 aside 칸이 200px이에요. 자식이 어느 이름으로 들어가는지는 다음 장에서 적어요." + SAMP + OVN)

# ---------- grid-area and "." ----------
o = [sec("area-dot")] + head("칸 여러 개와 영역", "자식은 grid-area로 이름 붙인 영역에 들어가요", CSSC)
ADC = [".wrap {", "  grid-template-areas:", '    "header header"', '    "main aside"', '    "footer .";', "}", ".f {", "  grid-area: footer;", "}"]
e1 = ed(96, 196, 820, ADC, fs=31, tid="ed-dot")
o.append(e1.html())
b = sb(980, 196, 844, "g-dot-ov", 310, tid="br-dot")
o.append(b.html())
fi = B["g-dot-ov"]["item"][3]
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(7), 31 * 1.5, ED_BG, SLATE))
x_, y_, w_, h_ = b.box(fi, 4)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), SLATE, 5, 10))
o.append(lspot(2, e1.left, e1.top, e1.w, e1.h, e1.ly(4), 31 * 1.5, ED_BG, GC))
a2 = B["g-dot-ov"]["item"][2]
ex_ = b.X(a2[0])
o.append(box(2, round(ex_), round(b.Y(fi[1])), round(a2[2] * b.s), round(fi[3] * b.s), GC, 5, 10))
o.append(lspot_off(3))
o.append(tag(980, b.top + b.h + 40, "grid-area: footer → 이름이 footer인 영역", SLATE, 1, 32, lead=False))
o.append(tag(980, b.top + b.h + 100, '"." 는 아무도 안 들어가는 빈칸', GC, 2, 32, lead=False))
o.append(note(96, e1.top + e1.h + 30, 820, "이름에는 따옴표를 붙이지 않아요. areas에 적은 낱말을 그대로 써요.", SUB, 28, rise(3)))
o.append(why("HTML 순서를 바꾸지 않고 CSS 이름만으로 자리를 옮겨요.", 3))
W("area-dot", o, "자식에 grid-area: footer를 주면 areas에서 footer라고 적은 자리로 들어가요. 이름은 areas의 낱말과 똑같이, 따옴표 없이 적어요. 이번에는 마지막 행을 footer 점으로 바꿨어요. 점은 아무도 들어가지 않는 빈칸이에요. 그래서 footer가 왼쪽 칸만 쓰고 오른쪽은 비었어요. 자리는 CSS 이름으로 정하니 HTML 순서를 바꾸지 않아도 돼요." + SAMP + OVN)

# ---------- flex vs grid ----------
o = [sec("vs-flex")] + head("앞에서 배운 것과 비교", "flex는 한 줄씩, grid는 행과 열을 같이 봐요", CSSC)
fxb = sb(96, 270, 852, "fx-wrap", 170, tid="br-fx")
gdb = sb(972, 270, 852, "fx-grid", 170, tid="br-gd")
o.append(code(96, 196, "display: flex;  flex-wrap: wrap;", FLX, 26, "", GRBG))
o.append(code(972, 196, "display: grid;  repeat(3, 1fr);", GC, 26, "", "#ECE7F8"))
o.append(fxb.html())
o.append(gdb.html())
x_, y_, w_, h_ = fxb.box(B["fx-wrap"]["item"][4], 4)
o.append(ring(1, round(x_), round(y_), round(w_), round(h_), RED, 6))
VSR = [("", "flex (9강)", "grid (10강)"), ("보는 방향", "한 줄씩. 가로나 세로 하나", "행과 열을 같이"), ("크기를 정하는 쪽", "자식 내용과 flex 값", "부모가 그은 선"),
       ("줄이 넘치면", "줄마다 따로 나눠요", "같은 칸에 맞춰 서요"), ("잘 맞는 곳", "메뉴 줄, 버튼 줄, 머리 띠 안", "카드 격자, 페이지 틀")]
for i, (a, b_, c) in enumerate(VSR):
    y = 540 + i * 78
    hd = i == 0
    o.append(f'<div{rise(2) if i else ""} style="position:absolute;left:96px;top:{y}px;width:1728px;height:72px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
             + p(f"width:400px;font-size:28px;font-weight:700;color:{GRAY}", e(a))
             + p(f"width:664px;font-size:{28}px;font-weight:700;color:{FLX if hd else INK}", e(b_))
             + p(f"flex:1;font-size:28px;font-weight:700;color:{GC if hd else INK}", e(c)) + '</div>')
o.append(caption("둘은 같이 써요. 페이지 틀은 grid, 그 안의 메뉴 줄은 9강의 flex 그대로예요.", 960, 3))
W("vs-flex", o, "같은 상자 다섯 개를 flex와 grid로 놓았어요. flex는 줄마다 따로 나눠서 마지막 상자가 한 줄을 통째로 써요. grid는 부모가 그은 칸에 맞춰 서서 마지막 줄도 칸 너비가 같아요. MDN도 flex는 한 방향, grid는 두 방향 배치라고 나눠요. 둘 중 하나만 고르는 게 아니라 같이 써요. 오늘 페이지 틀은 grid로 짜고, 그 안의 메뉴 줄과 소개는 9강의 flex를 그대로 둬요." + SAMP)

# ---------- earlier chapters ----------
o = [sec("vs-before")] + head("앞에서 배운 것과 비교", "4강, 8강, 9강에서 한 일을 grid로 하면 이래요", CSSC)
VB = [("4강 표", "colspan=\"2\"", "grid-column: span 2", "표는 데이터를 담고, grid는 화면 배치만 정해요"),
      ("8강 박스 모델", "max-width: 720px; margin: 0 auto;", "body에 그대로 써요", "판도 상자라서 가운데 놓기는 같아요"),
      ("9강 flex", "gap: 16px;", "gap: 16px;", "이름과 뜻이 같아요. 사이에만 생겨요"),
      ("9강 flex", "flex: 1;", "1fr", "폭을 몫으로 나누는 생각이 같아요")]
for j, h_ in enumerate(["어디서", "앞에서 쓴 코드", "grid에서는", "같은 점과 다른 점"]):
    o.append(p(f"position:absolute;left:{[96, 380, 1000, 1360][j]}px;top:210px;font-size:26px;font-weight:700;color:{GRAY}", h_))
for i, (a, b_, c, d) in enumerate(VB):
    y = 270 + i * 160
    o.append(f'<div{rise(i + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:140px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 40}px;width:260px;font-size:30px;font-weight:700;color:{INK}", e(a), rise(i + 1)))
    o.append(p(f"position:absolute;left:380px;top:{y + 36}px;width:590px;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.4;color:{SUB};word-break:keep-all", e(b_), rise(i + 1)))
    o.append(p(f"position:absolute;left:1000px;top:{y + 36}px;width:340px;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.4;color:{GC};word-break:keep-all", e(c), rise(i + 1)))
    o.append(p(f"position:absolute;left:1360px;top:{y + 36}px;width:464px;font-size:26px;line-height:1.4;color:{INK};word-break:keep-all", e(d), rise(i + 1)))
W("vs-before", o, "앞에서 배운 것과 이어서 봐요. 4강의 표에서 colspan으로 칸을 합쳤던 일을 grid에서는 grid-column: span 2로 해요. 표는 데이터를 담는 태그라서 화면 배치에 쓰지 않아요. 8강의 max-width와 margin 0 auto는 grid 판에도 그대로 써서 페이지를 가운데에 놓아요. 9강 flex의 gap은 grid에서도 같은 이름이고, flex: 1처럼 폭을 몫으로 나누는 값이 fr이에요.")

# ---------- errors ----------
def errpair(sid, title, codel, shot, y1, notes="", edw=760, fs=28, y0=0, cw=SHOT_W, url=PRAC, syn_=None, fname="style.css"):
    o = [sec(sid)] + head("자주 나는 오류와 함정", title, RED)
    e1 = ed(96, 196, edw, codel, fs=fs, tid="ed-" + sid, syn=syn_, fname=fname)
    o.append(e1.html())
    b = sb(96 + edw + 50, 196, 1920 - 96 - (96 + edw + 50), shot, y1, y0, cw, url, tid="br-" + sid)
    o.append(b.html())
    return o, e1, b


o, e1, b = errpair("e-child", "display: grid를 자식에 주면 자식 안쪽이 나뉘어요", [".wrap div {", "  display: grid;", "  grid-template-columns: repeat(3, 1fr);", "}"], "e-child", 320)
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(0), 28 * 1.5, ED_BG, RED))
x_, y_, w_, h_ = b.box(B["e-child"]["wrap"][0], 6)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
o.append(note(96, e1.top + e1.h + 30, 760, "칸을 나눈 건 자식 하나하나의 안쪽이에요. 그 안에 글자뿐이면 화면이 그대로예요.", INK, 28, rise(2)))
o.append(lspot_off(2))
o.append(fixrow(700, ".wrap div { … }", ".wrap { … }", 3, 28, w=760))
gb = sb(b.left, b.top + b.h + 30, b.w, "g-fr", 150, tid="br-child-ok", attrs=rise(3))
o.append(gb.html())
o.append(label(96, 790, "부모에 주면 다섯 자식이 열 셋에 들어가요.", GR, 28, rise(3)))
o.append('<div data-build-in="rise order 4" style="position:absolute;left:96px;top:872px;width:780px;display:flex;flex-direction:column;gap:10px"><p style="font-size:28px;font-weight:700;line-height:1.4;color:#A33131;word-break:keep-all">자식 안에 태그가 있으면 그 태그들이 칸으로 갈라져요</p><p style="font-family:' + MONO + ';font-size:24px;color:#4A5262">.cards article { display: grid; … }</p></div>')
o.append('<div id="split" data-build-in="rise order 4" style="position:absolute;left:906px;top:860px;width:918px;box-sizing:border-box;background:#FFFFFF;border:3px solid #C9CED8;border-radius:16px;padding:14px 20px;display:grid;grid-template-columns:repeat(3, 1fr)"><p style="font-size:27px;font-weight:700;line-height:1.4;color:#1D2330;padding:10px;border:2px dashed #5A3BB8">처음 만든 웹 페이지</p><p style="font-size:24px;line-height:1.4;color:#1D2330;padding:10px;border:2px dashed #5A3BB8;word-break:keep-all">오늘 HTML로 내 프로필 페이지를 만들었어요.</p><div style="border:2px dashed #5A3BB8"></div></div>')
W("e-child", o, "가장 흔한 실수는 display: grid를 칸에 들어갈 자식에 주는 거예요. 오류 메시지는 없어요. grid는 준 태그의 바로 아래 자식을 칸에 넣어요. 자식에 주면 자식 하나하나가 판이 돼요. 그 안에 글자만 있으면 화면이 그대로이고, 프로필 카드처럼 제목과 글 태그가 들어 있으면 아래 그림처럼 제목과 글이 칸으로 갈라져요. 나란히 놓을 상자들을 감싼 부모, 여기서는 .wrap에 줘요." + SAMP)

PROF5 = ["<body>", "  <header>…</header>", "  <main>", "    ⋯", "    <aside>", "      ⋯", "    </aside>", "  </main>", "  <footer>…</footer>", "</body>"]
o, e1, b = errpair("e-nested", "main 안에 둔 aside는 옆 칸으로 안 가요", PROF5, "p-s3in-ov", 2123, "", edw=640, fs=28, y0=1400, cw=1188, url=PROF_LABEL, syn_=syn, fname="index.html")
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(4), 28 * 1.5 * 3, ED_BG, RED))
ab = B["p-s3in-ov"]["aside"][0]
x_, y_, w_, h_ = b.box(ab, 4)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
o.append(box(2, round(b.X(880)), round(b.top + BR_BAR + 6), round(260 * b.s), round(b.h - BR_BAR - 12), GC, 5, 10))
o.append(p(f"position:absolute;left:{b.X(880) + 18:.0f}px;top:{b.top + BR_BAR + 30}px;width:{260 * b.s - 36:.0f}px;font-size:26px;font-weight:800;line-height:1.3;color:{GC};word-break:keep-all", "빈 aside 칸", fade(2)))
o.append(note(96, e1.top + e1.h + 30, 640, "aside는 body의 손자라서 칸에 안 들어가요. grid-area: aside도 듣지 않아요.", INK, 28, rise(2)))
o.append(lspot_off(3))
o.append(fixrow(910, "<main> … <aside>", "</main> 다음에 <aside>", 3, 28))
W("e-nested", o, "body에 페이지 틀을 짰는데 aside가 오른쪽 칸으로 안 가고 본문 맨 아래에 남았어요. 9강까지 aside는 main 안에 있었기 때문이에요. body의 바로 아래 자식은 header, main, footer뿐이고, aside는 main의 자식, 곧 body의 손자예요. 칸에는 바로 아래 자식만 들어가서 grid-area: aside를 줘도 듣지 않아요. 오른쪽 aside 칸은 비어 있어요. index.html에서 aside를 main 밖으로 꺼내 main 다음에 둬요. 오늘 HTML을 고치는 두 번째 자리예요." + REAL + OVN)

o, e1, b = errpair("e-areas", "areas 모양이 틀리면 줄 전체가 무시돼요", ["/* 낱말 수가 달라요 */", "grid-template-areas:", '  "header header"', '  "main"', '  "footer footer";', "", "/* main이 ㄱ자 모양 */", "grid-template-areas:", '  "header header"', '  "main aside"', '  "main main";'], "e-count-ov", 200, "", edw=800, fs=26)
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(3), 26 * 1.5, ED_BG, RED))
o.append(lspot(2, e1.left, e1.top, e1.w, e1.h, e1.ly(9), 26 * 1.5 * 2, ED_BG, RED))
o.append(lspot_off(3))
o.append(note(b.left, b.top + b.h + 30, b.w, "두 경우 모두 같은 화면이에요. 자식 넷이 한 칸에 겹쳐서 맨 위의 footer만 보여요.", INK, 28, rise(1)))
o.append(code(b.left, b.top + b.h + 170, f"grid-template-areas: {B['e-count-ov']['computed']['areas']}", GC, 26, rise(2), "#ECE7F8"))
o.append(label(b.left, b.top + b.h + 230, "F12 Computed 탭에서 읽은 값이에요. 적은 줄이 통째로 버려졌어요.", SUB, 24, rise(2)))
o.append(fixrow(e1.top + e1.h + 50, '"main"', '"main aside"', 3, 28))
o.append(label(96, e1.top + e1.h + 130, "행마다 낱말 수를 같게, 같은 이름은 네모 모양으로 붙여요.", INK, 28, rise(3)))
W("e-areas", o, "areas는 모양이 틀리면 오류 메시지 없이 그 줄 전체가 버려져요. 첫째는 행마다 낱말 수가 다른 경우예요. 둘째는 같은 이름이 네모가 아닌 경우예요. main이 ㄱ자로 붙어 있어서 안 돼요. 둘 다 F12의 Computed 탭에서 grid-template-areas가 none이에요. 그러면 grid-area로 적은 이름을 찾을 곳이 없어서 자식들이 한 칸에 겹쳐요. 행마다 낱말 수를 맞추고, 같은 이름은 네모 모양이 되게 붙여요." + SAMP + OVN)

o, e1, b = errpair("e-typo", "grid-area 이름에 오타가 있으면 맨 끝에 새 칸이 생겨요", [".a {", "  grid-area: aisde;", "}"], "e-typo-ov", 420, "", edw=700, fs=32)
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(1), 32 * 1.5, ED_BG, RED))
x_, y_, w_, h_ = b.box(B["e-typo-ov"]["item"][2], 4)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
x2 = b.X(B["e-typo-ov"]["item"][1][0] + B["e-typo-ov"]["item"][1][2]) + 10
o.append(box(2, round(x2), round(b.Y(120)), round(b.X(676 + 200) - x2 - 40), round(80 * b.s), GC, 5, 10))
o.append(note(96, e1.top + e1.h + 30, 700, "areas에 없는 이름이라 브라우저가 새 행과 열을 만들어 맨 아래 오른쪽에 놓았어요. 원래 aside 칸은 비었어요.", INK, 28, rise(2)))
o.append(lspot_off(3))
o.append(fixrow(800, "grid-area: aisde;", "grid-area: aside;", 3, 30))
W("e-typo", o, "aside를 aisde로 잘못 적었어요. 오류 메시지는 없어요. areas에 없는 이름이라 브라우저가 그 이름의 자리를 새로 만들고, 행과 열이 새로 생겨서 aside가 맨 아래 오른쪽에 놓였어요. 원래 aside 칸은 비었고 다른 칸 너비도 바뀌었어요. 이상한 곳에 새 칸이 생기면 grid-area 이름부터 areas와 한 글자씩 맞춰 봐요." + SAMP + OVN)

# stretched aside
o = [sec("e-stretch")] + head("자주 나는 오류와 함정", "aside가 본문 높이만큼 길게 늘어나요", RED)
lb = Br(96, 196, 852, 600, "p-s3", PROF_LABEL, 264, tid="br-st1", cw=1188)
rb = Br(972, 196, 852, 600, "p-s4", PROF_LABEL, 264, tid="br-st2", cw=1188, attrs=fade(3))
o.append(lb.html())
o.append(rb.html())
x_, y_, w_, h_ = lb.box(B["p-s3"]["aside"][0], 4)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
o.append(label(96, 826, "칸 안의 자식은 기본으로 칸 높이만큼 늘어나요", RED, 28, rise(1)))
o.append(code(972, 820, "aside {\n  align-self: start;\n}", GC, 26, rise(2), "#ECE7F8"))
o.append(why("내용만큼만 쓰게 해서 옆 칸 띠가 본문 끝까지 늘어나지 않아요.", 3))
W("e-stretch", o, "aside를 main 밖으로 꺼냈더니 오른쪽 칸에 잘 들어갔어요. 그런데 분홍 배경이 본문 높이만큼 길게 늘어났어요. 오류가 아니라 grid의 기본 동작이에요. 칸 안의 자식은 기본으로 그 행 높이를 꽉 채우게 늘어나요. 본문이 길어서 행이 길어진 거예요. aside에 align-self: start를 주면 칸 위쪽에 붙고 내용만큼만 높아져요. 오른쪽이 고친 화면이에요." + REAL + FONTN)

# fixed width keeps card narrow
o = [sec("e-width")] + head("자주 나는 오류와 함정", "span 2를 줬는데 카드가 넓어지지 않아요", RED)
CW1 = [".menu-list article {", "  width: 200px;", "}", ".pick {", "  grid-column: span 2;", "}"]
e1 = ed(96, 196, 760, CW1, fs=28, tid="ed-ew", folder="cafe-site")
o.append(e1.html())
b = Br(906, 196, 918, 700, "c-s2-ov", "127.0.0.1:3000/index.html", 180, tid="br-ew", cw=720, x0=236)
o.append(b.html())
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(1), 28 * 1.5, ED_BG, RED))
L = B["c-s2"]["list"][0]
A0 = B["c-s2"]["article"][0]
cellw = (L[2] - 32) / 3 * 2 + 16
x_, y_, w_, h_ = b.box([L[0], A0[1], cellw, A0[3]], 2)
o.append(obox(round(x_), round(y_), round(w_), round(h_), GC, fade(1), 4, True))
o.append(tag(round(x_ + w_) - 170, round(y_) + 130, f"두 칸\n{cellw:.0f}px", GC, 1, 26, lead=False, w=150))
x_, y_, w_, h_ = b.box(A0, 4)
o.append(box(2, round(x_), round(y_), round(w_), round(h_), RED, 5, 10))
o.append(note(96, e1.top + e1.h + 30, 760, f"카페라테 칸은 두 칸({cellw:.0f}px)으로 넓어졌는데, 카드는 9강에서 준 width 200px 그대로예요. 오른쪽이 비어요.", INK, 28, rise(2)))
o.append(fixrow(720, "width: 200px;", "지우기", 3, 28, 96, 760))
o.append(note(96, 800, 760, "width를 지우면 카드가 칸 너비를 따라가요.", GR, 28, rise(3)))
o.append(lspot_off(4))
W("e-width", o, "카페 하루 메뉴판을 grid로 바꾸고 카페라테에 span 2를 줬는데 카드가 그대로 좁아요. 9강에서 flex로 카드를 놓을 때 준 width 200px이 남아 있어서예요. 칸은 두 칸 너비로 넓어졌지만 카드는 200px을 지켜서 칸 왼쪽에만 붙어요. 나머지 카드도 칸보다 13px쯤 좁아서 간격이 고르지 않아요. grid에서는 너비를 칸이 정하니 자식의 width는 지워요." + REAL + FONTN + OVN)

# ---------- real situations ----------
CMP_W = 1728
o = [sec("x-cards")] + head("실제 상황", "공부 일기 카드 다섯 장을 같은 칸에 맞춰요", CSSC)
IW = 1040
s_ = IW / 760
CH = 620
yc = 1135
def cimg(nm, bg):
    return f'<div style="position:absolute;left:0;top:0;width:{CMP_W}px;height:{CH}px;background:{bg}">' + crop_img(nm, yc, yc + CH / s_, IW, 760, (CMP_W - IW) // 2, 220) + '</div>'
o.append(compare("cmp1", 96, 196, CMP_W, CH, cimg("p-s1", "#F6F5F1"), cimg("p-s2", "#F6F5F1"), 50))
o.append(f'<div style="position:absolute;left:96px;top:830px">' + chip("9강 flex-wrap", RED, "#FFFFFF", 26) + '</div>')
o.append(f'<div style="position:absolute;left:{96 + CMP_W}px;top:830px;transform:translateX(-100%)">' + chip("63 grid", GC, "#FFFFFF", 26) + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:900px;display:flex;flex-direction:row;align-items:center;gap:14px">'
         + chip(".cards {", SUB, "#FFFFFF", 26) + chip("display: grid;", GC, "#ECE7F8", 26) + chip("grid-template-columns: repeat(3, 1fr);", TRK, "#E5ECFA", 26) + chip("gap: 16px;", GAPC, "#E2F2F3", 26) + chip("}", SUB, "#FFFFFF", 26) + '</div>')
o.append(label(96, 966, "9강의 .cards 규칙에서 flex를 grid로 바꾸고 article의 flex: 1을 지웠어요.", SUB, 26))
W("x-cards", o, "첫 번째 실제 상황이에요. 공부 일기 카드 다섯 장을 같은 칸에 맞춰요. 9강의 .cards 규칙에서 display: flex를 display: grid로 바꾸고 열 셋을 그었어요. article에 줬던 flex: 1은 지워요. 칸 너비는 이제 판이 정해요. 가운데 막대를 끌어 9강 방식과 비교해 봐요. 아래 줄 두 장도 위 줄과 너비가 같아요. 눌러 보는 장이라 PDF에는 처음 화면만 들어가요." + REAL + FONTN)

o = [sec("x-frame")] + head("실제 상황", "프로필 페이지 전체를 머리, 본문, 옆 칸, 바닥으로 나눠요", CSSC)
FR = ["body {", "  display: grid;", "  grid-template-columns: 1fr 260px;", "  grid-template-areas:", '    "header header"', '    "main aside"', '    "footer footer";', "  gap: 24px;", "  max-width: 1080px;", "  margin: 0 auto;", "}", "header {", "  grid-area: header;", "}", "⋯", "aside {", "  grid-area: aside;", "  align-self: start;", "}"]
e1 = ed(96, 196, 640, FR, fs=22, tid="ed-frame", lh=1.38)
o.append(e1.html())
CW2, CH2 = 1040, 760
s2 = CW2 / 1188
def fimg(nm, bg):
    return f'<div style="position:absolute;left:0;top:0;width:{CW2}px;height:{CH2}px;background:{bg}">' + crop_img(nm, 0, CH2 / s2, CW2, 1188) + '</div>'
o.append(compare("cmp2", 784, 196, CW2, CH2, fimg("p-s0", "#F6F5F1"), fimg("p-s4", "#F6F5F1"), 50))
o.append(f'<div style="position:absolute;left:784px;top:975px">' + chip("9강 끝 화면", RED, "#FFFFFF", 26) + '</div>')
o.append(f'<div style="position:absolute;left:{784 + CW2}px;top:975px;transform:translateX(-100%)">' + chip("10강 끝 화면", GC, "#FFFFFF", 26) + '</div>')
o.append(label(96, e1.top + e1.h + 20, "8강의 header, main, footer 가운데 놓기는 지우고 body에 한 번 줬어요.", SUB, 22))
W("x-frame", o, "두 번째는 페이지 전체 틀이에요. body를 판으로 삼아 열 두 개(1fr과 260px)와 영역 세 줄을 그었어요. 판 전체에 max-width 1080px과 margin 0 auto를 줘서 8강처럼 가운데에 놓았어요. 그래서 8강에서 header, main, footer에 하나하나 준 가운데 놓기 규칙은 지웠어요. 자식 넷은 grid-area로 자기 영역에 들어가고, aside는 align-self: start로 내용만큼만 높아요. 가운데 막대를 끌어 9강 끝 화면과 비교해 봐요. 전체 규칙은 examples/profile/style.css에 있어요." + REAL + FONTN)

o = [sec("x-cafe")] + head("실제 상황", "카페 하루 메뉴판에서 오늘의 추천만 두 칸을 써요", CSSC)
b = Br(96, 190, 900, 790, "c-final-ov", "127.0.0.1:3000/index.html", 140, tid="br-cafe", cw=PW)
o.append(b.html())
CF = [".menu-list {", "  display: grid;", "  grid-template-columns: repeat(3, 1fr);", "  gap: 16px;", "}", ".pick {", "  grid-column: span 2;", "}"]
e1 = ed(1040, 196, 784, CF, fs=26, tid="ed-cafe", folder="cafe-site")
o.append(e1.html())
o.append(lspot(1, e1.left, e1.top, e1.w, e1.h, e1.ly(5), 26 * 1.5 * 3, ED_BG, ITM))
x_, y_, w_, h_ = b.box(B["c-final-ov"]["article"][0], 4)
o.append(box(1, round(x_), round(y_), round(w_), round(h_), ITM, 5, 10))
o.append(code(1040, e1.top + e1.h + 40, '&lt;article class="pick"&gt;', SUB, 26, rise(2)))
o.append(note(1040, e1.top + e1.h + 110, 784, "HTML은 카페라테 article에 class를 붙이고, 프로필처럼 aside를 main 밖으로 꺼냈어요.", INK, 28, rise(2)))
x_, y_, w_, h_ = b.box(B["c-final-ov"]["aside"][0], 4)
o.append(box(3, round(x_), round(y_), round(w_), round(h_), MAG, 5, 10))
o.append(note(1040, 850, 784, "오른쪽 위의 이번 주 행사도 프로필의 aside와 같은 자리예요.", MAG, 28, rise(3)))
o.append(lspot_off(4))
W("x-cafe", o, "마지막은 카페 하루 첫 페이지예요. 9강에서 flex-wrap으로 세 장씩 놓았던 메뉴 네 개를 열 셋인 grid로 바꾸고, 카드에 남은 width 200px은 지웠어요. 오늘의 추천인 카페라테 article에 class pick을 붙이고 grid-column: span 2를 줘서 두 칸을 쓰게 했어요. 나머지 메뉴는 남은 칸을 차례로 채워요. 페이지 틀은 프로필과 똑같은 body 규칙이라 이번 주 행사 aside가 오른쪽 위에 놓였어요. 전체 규칙은 examples/cafe-site/style.css에 있어요." + REAL + FONTN + OVN)

# ---------- closing ----------
o = [sec("trouble")] + head("정리", "막히면 이 표를 봐요", CSSC)
TR = [("칸이 안 나뉘거나 카드 안이 갈라져요", "열을 안 나눴거나 자식에 줬어요", "부모에 grid-template-columns"),
      ("aside가 옆 칸으로 안 가요", "main 안에 있는 손자예요", "body 바로 아래로 꺼내기"),
      ("areas가 통째로 안 먹어요", "낱말 수나 모양이 틀렸어요", "행마다 같은 수, 네모 모양"),
      ("맨 아래에 새 칸이 생겨요", "grid-area 이름 오타", "areas의 낱말과 맞추기"),
      ("aside가 길게 늘어나요", "칸 높이만큼 늘어나는 기본값", "align-self: start;"),
      ("span 2를 줘도 카드가 좁아요", "자식에 남은 width", "width 지우기"),
      ("가로 스크롤이 생겨요", "%와 gap을 같이 썼어요", "% 대신 fr")]
for j, h_ in enumerate(["이렇게 보이면", "이래서예요", "이렇게 고쳐요"]):
    o.append(p(f"position:absolute;left:{[96, 720, 1290][j]}px;top:200px;font-size:28px;font-weight:700;color:{GRAY}", h_))
for i, (a, b_, c) in enumerate(TR):
    y = 256 + i * 100
    o.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:96px;border-top:2px solid {LINE}"></div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 26}px;width:600px;font-size:29px;font-weight:700;color:{RED};word-break:keep-all", e(a), rise(1) + DELAY(i * 70)))
    o.append(p(f"position:absolute;left:720px;top:{y + 26}px;width:550px;font-size:28px;color:{INK};word-break:keep-all", e(b_), rise(1) + DELAY(i * 70)))
    o.append(p(f"position:absolute;left:1290px;top:{y + 26}px;width:534px;font-size:28px;font-weight:700;color:{GR};word-break:keep-all", e(c), rise(1) + DELAY(i * 70)))
W("trouble", o, "막히면 이 표를 봐요. grid 오류는 대부분 메시지가 없고 화면에서만 보여요. 먼저 F12에서 grid 배지를 눌러 판과 선 번호를 켜고, 자식이 판의 바로 아래에 있는지, areas 이름이 맞는지 확인해요. 늘어나는 aside는 align-self: start, span 2를 줘도 좁은 카드는 width를 지워요.")

o = [sec("recap")] + head("정리", "어떤 속성을 언제 쓰는지 한 장에 모았어요", CSSC)
RC = [("display: grid", GC, "부모를 판으로. 바로 아래 자식이 칸에 들어가요", "#ECE7F8"),
      ("grid-template-columns", TRK, "열 너비. fr과 repeat()로 나눠요", "#E5ECFA"),
      ("gap", GAPC, "칸 사이만 벌려요", "#E2F2F3"),
      ("grid-column", ITM, "칸 여러 개 차지하기. span 2, 1 / -1", "#F7EEDD"),
      ("grid-template-areas", GC, "칸에 이름 붙여 페이지 그림 그리기", "#ECE7F8"),
      ("grid-area, align-self", MAG, "자식을 영역에 넣기, 늘어나지 않게 하기", "#F6E7EF")]
for i, (k, c, d, bg) in enumerate(RC):
    y = 200 + i * 118
    o.append(f'<div{rise(1)}{DELAY(i * 70)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:100px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             + p(f"width:640px;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", f'<span style="background:{bg};border-radius:10px;padding:4px 14px">{e(k)}</span>')
             + p(f"flex:1;font-size:30px;color:{INK};word-break:keep-all", e(d)) + '</div>')
o.append(caption("다음 11강에서는 창이 좁아지면 이 틀을 한 줄로 바꿔요. 휴대폰 화면 맞추기예요.", 940, 2))
W("recap", o, "오늘 쓴 속성을 정리해요. 부모에 display: grid로 판을 깔고, grid-template-columns로 열 너비를 정해요. fr과 repeat가 편해요. 칸 사이는 gap, 칸 여러 개는 grid-column, 페이지 틀은 grid-template-areas와 grid-area로 그려요. 늘어나는 자식은 align-self: start로 막아요. 11강에서는 이 틀이 휴대폰처럼 좁은 화면에서도 보기 좋게 바뀌도록 만들어요.")

o = [sec("cheatsheet")] + head("한 장 요약", "grid 한눈에 보기", CSSC)
SH1 = ["/* 카드 격자 */", ".cards {", "  display: grid;", "  grid-template-columns: repeat(3, 1fr);", "  gap: 16px;", "}", "", "/* 두 칸 차지 */", ".pick {", "  grid-column: span 2;", "}", "", "/* 한 줄 통째로 */", ".banner {", "  grid-column: 1 / -1;", "}"]
SH2 = ["/* 페이지 틀 */", "body {", "  display: grid;", "  grid-template-columns: 1fr 260px;", "  grid-template-areas:", '    "header header"', '    "main aside"', '    "footer footer";', "  gap: 24px;", "  max-width: 1080px;", "  margin: 0 auto;", "}", "header { grid-area: header; }", "main { grid-area: main; }", "aside { grid-area: aside; align-self: start; }", "footer { grid-area: footer; }"]
e1 = ed(96, 190, 820, SH1, fs=28, tid="ed-sh1", lh=1.4, h=780, folder="요약")
e2 = ed(956, 190, 868, SH2, fs=26, tid="ed-sh2", lh=1.4, h=780, folder="요약")
o.append(e1.html())
o.append(e2.html())
W("cheatsheet", o, "오늘 쓴 규칙을 복사해서 쓸 수 있게 모았어요. 왼쪽은 카드 격자와 칸 합치기, 오른쪽은 페이지 틀이에요. 페이지 틀의 한 줄 규칙들은 Prettier가 저장할 때 여러 줄로 펼쳐요. 열 수, 간격, 너비 숫자만 바꿔서 쓰면 돼요. 다음 11강에서 화면 크기에 맞추는 법을 배워요.")

# ---------- order and toc ----------
want = ["cover", "toc", "setup", "why", "why-frame", "bigpic",
        "smallest", "cols-px", "cols-fr", "gap", "repeat", "pct", "rows",
        "f12", "span", "lines", "areas", "area-dot",
        "vs-flex", "vs-before",
        "e-child", "e-nested", "e-areas", "e-typo", "e-stretch", "e-width",
        "x-cards", "x-frame", "x-cafe", "trouble", "recap", "cheatsheet"]
assert sorted(want) == sorted(ORDER), (set(want) ^ set(ORDER))
ORDER[:] = want
SECTIONS.update({"intro": {"description": "들어가기", "start": "cover"}, "p1": {"description": "왜 필요한가와 큰 그림", "start": "why"}, "p2": {"description": "열 나누기", "start": "smallest"},
                 "p3": {"description": "칸 여러 개와 영역", "start": "f12"}, "p4": {"description": "앞에서 배운 것과 비교", "start": "vs-flex"}, "p5": {"description": "오류와 함정", "start": "e-child"},
                 "p6": {"description": "실제 상황", "start": "x-cards"}, "end": {"description": "정리", "start": "trouble"}})
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts_ = [("Lightbulb", BL, "왜 필요한가와 큰 그림", "why", "bigpic"), ("Archive", OR, "열 나누기", "smallest", "rows"), ("Code", PUR, "칸 여러 개와 영역", "f12", "area-dot"),
          ("Book", TEAL, "앞에서 배운 것과 비교", "vs-flex", "vs-before"), ("Warning", RED, "오류와 함정", "e-child", "e-width"), ("Star", GR, "실제 상황", "x-cards", "x-cafe")]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b_) in enumerate(parts_):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    t.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:40px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{page[a]}–{page[b_]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page["setup"]}쪽은 준비, {page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때와 정리, 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서 flex로는 불편한 두 장면과 grid의 부품 이름을 보고, 2파트에서 열 나누기(px, fr, repeat, gap)를 해요. 3파트는 칸 여러 개 차지하기와 영역 이름으로 페이지 틀 그리기, 4파트는 flex와 앞 챕터 비교예요. 5파트는 화면만 이상한 오류 여섯 가지, 6파트는 프로필과 카페 하루 완성이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-19T09:00:00Z"}, "lists": "css", "title": "grid로 칸 나누기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
