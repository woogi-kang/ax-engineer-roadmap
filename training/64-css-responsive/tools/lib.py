"""Drawing helpers for chapter 64 (editor, browser window, phone, CSS colors), taken from chapter 61's gen.py."""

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
    def __init__(self, left, top, w, lines, fname="style.css", fs=26, start=1, tid=None, attrs="", lh=1.5, h=None, gutter=None, line_attrs=None, folder="profile", nums=None, toks=None, lang=None):
        self.nums, self.toks = nums, toks
        self.lang = lang or ("html" if fname.endswith(".html") else "css")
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
        c = ((syn if self.lang == "html" else csyn)(l) if l != "⋯" else f'<span style="color:{ED_LN}">⋯</span>') if l else "&#160;"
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
CS = {"at": "#C586C0", "sel": "#D7BA7D", "prop": "#9CDCFE", "num": "#B5CEA8", "kw": "#CE9178", "col": "#CE9178", "punct": "#CCCCCC", "com": "#6A9955"}


def cval(v):
    out = []
    for t in re.split(r"(\s+|,)", v):
        if not t:
            continue
        if t.isspace() or t == ",":
            out.append(e(t).replace(" ", "&#160;"))
        elif re.match(r"^-?[\d.]+(px|%|em|rem|vw|vh|fr)?$", t):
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
    if s.startswith("@media"):
        m = re.match(r"@media\s*\((.*)\)\s*\{$", s)
        inner = m.group(1) if m else s[6:]
        parts = re.split(r"(\d+(?:px|em|rem)?)", inner)
        body = "".join(f'<span style="color:{CS["num"]}">{e(x)}</span>' if re.fullmatch(r"\d+(?:px|em|rem)?", x) else f'<span style="color:{CS["prop"]}">{e(x)}</span>' for x in parts if x)
        if not m:
            return sp + f'<span style="color:{CS["at"]}">{e(s)}</span>'
        return sp + f'<span style="color:{CS["at"]}">@media</span><span style="color:{CS["punct"]}">&#160;(</span>{body}<span style="color:{CS["punct"]}">)&#160;{{</span>'
    if s.startswith('"'):
        return sp + f'<span style="color:{CS["kw"]}">{e(s)}</span>'
    if s in ("}", "},"):
        return sp + f'<span style="color:{CS["punct"]}">{e(s)}</span>'
    if s.endswith("{") or s.endswith(","):
        return sp + f'<span style="color:{CS["sel"]}">{e(s[:-1] if s.endswith("{") else s)}</span>' + (f'<span style="color:{CS["punct"]}">&#160;{{</span>' if s.endswith("{") else "")
    m = re.match(r"^([a-z-]+):\s*(.*?);?$", s)
    if m and not m.group(2):
        return sp + f'<span style="color:{CS["prop"]}">{m.group(1)}</span><span style="color:{CS["punct"]}">:</span>'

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

