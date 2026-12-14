"""Generates every slide of deck 95 (Next.js 2: 설치와 프로젝트 구조) and slides/deck.json.

Story: a student who built ~/my-cafe with Vite (81, 82) tries to stand up Next.js by hand: npm install next react
react-dom, npx next dev, and gets one real error after another (no app directory, no root layout, CommonJS). That
is the opening; create-next-app makes the files and settings in one go. Part 1 is that scene, the big picture and
the three commands. Part 2 reads the command and every question of create-next-app 16.5.1 (the recommended
defaults line, then "No, customize settings" one question at a time) and the install log. Part 3 reads the folder
it made: package.json, app/layout.tsx, app/page.tsx, globals.css, public, the settings files. Part 4 runs the dev
server, Fast Refresh, build and start. Part 5 sets the Vite project beside it. Then six real errors, three real
situations (the cafe first page, 85's components moved in with @/, which file to change) and a recap.

Every terminal box is a screen tools/demo.py recorded (out/term.json) from Node.js v26.14.0, npm 11.21.3,
create-next-app 16.5.1 and Next.js 16.5.1 in /Users/haneul. Every browser picture is a real Chromium screenshot
(tools/shots.js, out/shots/). Every code box is the real file create-next-app wrote, or the file a student edits
as Prettier 3.10.2 saves it.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, motion read
for this deck):
1. one hero per slide: the terminal, the editor or the browser; the rest are satellites (framing.md 1, 7, 17)
2. labels sit on the line they explain, with leader tags, not cards (annotations; craft.md, Restraint)
3. say it once: the notes carry the explanation, the slide keeps one caption at most (craft.md, Restraint)
4. no empty bands: code and screenshots grow to fill their column (craft.md, Space follows the story)
5. one color per file on every slide: layout.tsx purple, page.tsx teal, CSS slate, settings gray, public green,
   .next orange; the Vite files keep 82's colors (craft.md, Color and looks)
6. a change moves instead of swapping: Fast Refresh is one page before and after on a slider (motion.md)
7. a comparison changes one thing: by hand vs one command, Vite folder vs Next folder (teaching.md)
8. real chrome only where it helps: a terminal, a VS Code editor, a browser with its tab (craft.md, Chrome)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New tools, files and syntax get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "out", "term.json")))
V = R["versions"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
JSC = "#000000"    # Next.js chapters' eyebrow color and the "왜" box title
NXC = JSC
LAYC = PUR         # app/layout.tsx (the frame)
PAGEC = TEAL       # app/page.tsx (the screen)
CSSC = SLATE       # CSS files
CFG = GRAY         # settings files
PUB = GR           # public
GEN = OR           # .next, what Next makes
WEB, MAINC, APPC = "#E8590C", BL, "#087EA4"   # Vite's index.html, main.tsx, App.tsx (82's colors)
CMD_NPX, CMD_CNA, CMD_AT, CMD_DIR = BL, MAG, OR, GR
SHOT = " 브라우저 그림은 개발 서버를 띄우고 실제 Chromium으로 연 캡처예요(리눅스 글꼴이라 수강생 화면과 글꼴이 조금 달라요). 창 테두리와 탭은 그린 그림이에요."
REAL = " 터미널 줄은 /Users/haneul에서 실제로 친 명령의 출력 그대로예요(Node.js v26.14.0, npm 11.21.3, create-next-app 16.5.1, Next.js 16.5.1). 터미널 창은 그 출력으로 그린 그림이에요."
NET = " Network 줄의 주소는 녹화한 컴퓨터의 주소라 수강생 화면에서는 다르게 나와요."
TPL = " 코드는 create-next-app 16.5.1이 만든 파일 그대로예요. 칸을 넘는 긴 줄은 끝을 …로 줄여 보여 줘요."
PRET = " 고친 파일은 저장할 때 Prettier 3.10.2가 정리한 모양이에요."

exec(open(os.path.join(HERE, "base.py")).read())


# ---------- files ----------
def src(f):
    return R["files"][f]


def scen_rects(name):
    return json.load(open(os.path.join(HERE, "out", "shots", name + ".json")))["rects"]


def flines(text, a=None, b=None):
    return text.rstrip("\n").split("\n")[a:b]


# ---------- TSX colors (VS Code Dark Modern) ----------
TX = {"punc": "#808080", "tag": "#569CD6", "comp": "#4EC9B0", "attr": "#9CDCFE", "str": "#CE9178", "text": "#D4D4D4", "brace": "#569CD6"}


def sp(c, t):
    return f'<span style="color:{c}">{e(t).replace(" ", "&#160;")}</span>'


def tsx(lines):
    """Colored html for each line of a .tsx file (JS outside JSX, tags, attributes, {expressions}, text)."""
    out, mode, depth = [], "js", 0   # mode: js | jsx (children) | tag (inside < >)
    for line in lines:
        s, i, buf = line, 0, []
        ind = len(s) - len(s.lstrip(" "))
        buf.append("&#160;" * ind)
        i = ind
        st = s.strip()
        if mode == "js" and (st.startswith("<") or st.startswith("</")):
            mode = "jsx"
        if mode == "js":
            m = re.search(r"\breturn\s+<", s)
            if m:
                buf.append(jsyn(s[i:m.end() - 1]))
                i, mode = m.end() - 1, "jsx"
            else:
                buf.append(jsyn(s[i:]) if s[i:] else "")
                out.append("".join(buf) or "&#160;")
                if re.search(r"(return|render)\s*\(\s*$", s):
                    mode = "jsx"
                continue
        while i < len(s):
            c = s[i]
            if mode == "tag":
                if c == ">" or s.startswith("/>", i):
                    t = "/>" if s.startswith("/>", i) else ">"
                    buf.append(sp(TX["punc"], t))
                    i += len(t)
                    mode = "jsx"
                    continue
                if c == "{":
                    j, d = i, 0
                    while j < len(s):
                        d += s[j] == "{"
                        d -= s[j] == "}"
                        if d == 0:
                            break
                        j += 1
                    buf.append(sp(TX["brace"], "{") + jsyn(s[i + 1:j]) + sp(TX["brace"], "}"))
                    i = j + 1
                    continue
                m = re.match(r'"[^"]*"', s[i:])
                if m:
                    buf.append(sp(TX["str"], m.group(0)))
                    i += len(m.group(0))
                    continue
                m = re.match(r"[A-Za-z-]+", s[i:])
                if m:
                    buf.append(sp(TX["attr"], m.group(0)))
                    i += len(m.group(0))
                    continue
                buf.append(sp(TX["text"], c))
                i += 1
                continue
            # jsx children
            if c == "<":
                m = re.match(r"</?([A-Za-z][\w.]*)?", s[i:])
                t = m.group(0)
                name = m.group(1) or ""
                pre = t[: len(t) - len(name)]
                buf.append(sp(TX["punc"], pre) + (sp(TX["comp"] if name[:1].isupper() else TX["tag"], name) if name else ""))
                i += len(t)
                if s.startswith(">", i):
                    buf.append(sp(TX["punc"], ">"))
                    i += 1
                else:
                    mode = "tag"
                continue
            if c == "{":
                j, d = i, 0
                while j < len(s):
                    d += s[j] == "{"
                    d -= s[j] == "}"
                    if d == 0:
                        break
                    j += 1
                buf.append(sp(TX["brace"], "{") + jsyn(s[i + 1:j]) + sp(TX["brace"], "}"))
                i = j + 1
                continue
            if mode == "jsx" and st in (")", "),") and i == ind:
                buf.append(jsyn(s[i:]))
                mode = "js"
                break
            m = re.match(r"[^<{]+", s[i:])
            t = m.group(0)
            if mode == "jsx" and re.match(r"^\)\s*[,;]?\s*$", t.strip()) and not buf[1:]:
                buf.append(jsyn(t))
                mode = "js"
            else:
                buf.append(sp(TX["text"], t))
            i += len(t)
        out.append("".join(buf) or "&#160;")
    return out


def jsonsyn(line):
    m = re.match(r'^(\s*)("[^"]+")(:\s*)(.*)$', line)
    if m:
        rest = m.group(4)
        rest_h = re.sub(r'"[^"]*"', lambda x: f'<span style="color:#CE9178">{x.group(0)}</span>', e(rest).replace("&quot;", '"'))
        return m.group(1).replace(" ", "&#160;") + f'<span style="color:#9CDCFE">{e(m.group(2))}</span>' + sp("#D4D4D4", m.group(3)) + f'<span style="color:#D4D4D4">{rest_h}</span>'
    return sp("#D4D4D4", line)


# ---------- HTML colors (from 74) ----------
H = {"punc": "#808080", "tag": "#569CD6", "attr": "#9CDCFE", "val": "#CE9178", "text": "#D4D4D4", "doc": "#569CD6"}
HTMLRE = re.compile(r'(<!doctype html>)|(</?)([a-z0-9]+)|(\s+)([a-z-]+)(?:(=)("[^"]*"))?(?=[\s/>])|(/?>)|([^<>]+)')


def htmlsyn(line):
    out, intag = [], False
    for m in HTMLRE.finditer(line):
        if m.group(1):
            out.append(f'<span style="color:{H["punc"]}">&lt;!</span><span style="color:{H["doc"]}">doctype</span> <span style="color:{H["attr"]}">html</span><span style="color:{H["punc"]}">&gt;</span>')
        elif m.group(3):
            intag = True
            out.append(f'<span style="color:{H["punc"]}">{e(m.group(2))}</span><span style="color:{H["tag"]}">{m.group(3)}</span>')
        elif m.group(5) and intag:
            out.append(m.group(4).replace(" ", "&#160;") + f'<span style="color:{H["attr"]}">{m.group(5)}</span>'
                       + (f'<span style="color:{H["text"]}">=</span><span style="color:{H["val"]}">{e(m.group(7))}</span>' if m.group(6) else ""))
        elif m.group(8):
            intag = False
            out.append(f'<span style="color:{H["punc"]}">{e(m.group(8))}</span>')
        else:
            out.append(f'<span style="color:{H["text"]}">{e(m.group(0)).replace(" ", "&#160;")}</span>')
    return "".join(out)


def csssyn(line):
    m = re.match(r"^(\s*)([a-z-]+)(:\s*)([^;]+)(;)$", line)
    if m:
        return (m.group(1).replace(" ", "&#160;") + f'<span style="color:#9CDCFE">{m.group(2)}</span><span style="color:#D4D4D4">{e(m.group(3))}</span>'
                + f'<span style="color:#CE9178">{e(m.group(4))}</span><span style="color:#D4D4D4">;</span>')
    m = re.match(r"^(\s*)([^{]+)(\{)$", line)
    if m:
        return m.group(1).replace(" ", "&#160;") + f'<span style="color:#D7BA7D">{e(m.group(2))}</span><span style="color:#D4D4D4">{{</span>'
    return f'<span style="color:#D4D4D4">{e(line).replace(" ", "&#160;")}</span>'


def colored(fname, lines):
    if fname.endswith(".tsx"):
        return dict(enumerate(tsx(lines)))
    if fname.endswith(".html"):
        return {k: htmlsyn(l) if l else "&#160;" for k, l in enumerate(lines)}
    if fname.endswith(".json"):
        return {k: jsonsyn(l) if l else "&#160;" for k, l in enumerate(lines)}
    if fname.endswith(".css"):
        return {k: csssyn(l) if l else "&#160;" for k, l in enumerate(lines)}
    return {k: (jsyn(l) if l else "&#160;") for k, l in enumerate(lines)}


def ed(fname, text, left, top, w, fs=26, a=None, b=None, start=None, folder="next-cafe", **kw):
    ls = flines(text, a, b)
    raw = colored(fname, flines(text))
    off = a or 0
    rh = {k - off: v for k, v in raw.items() if off <= k < off + len(ls)}
    return Ed(left, top, w, ls, fname=fname.split("/")[-1], fs=fs, start=start or off + 1, folder=folder, raw_html=rh, **kw)


def fold(text, keep_head, keep_tail, label):
    """Lines of a long file with the middle folded into one gray line (VS Code style)."""
    ls = flines(text)
    return ls[:keep_head] + [f"__FOLD__{label}"] + ls[-keep_tail:]


def ed_lines(fname, lines, left, top, w, fs=26, starts=None, folder="next-cafe", total=None, **kw):
    raw = {}
    plain = [l for l in lines if not l.startswith("__FOLD__")]
    col = colored(fname, plain)
    j = 0
    for k, l in enumerate(lines):
        if l.startswith("__FOLD__"):
            raw[k] = f'<span style="color:#6E7681;background:#2A2D2E;padding:0 10px;border-radius:4px">⋯ {e(l[8:])}</span>'
        else:
            raw[k] = col[j]
            j += 1
    shown = [("" if l.startswith("__FOLD__") else l) for l in lines]
    E = Ed(left, top, w, shown, fname=fname.split("/")[-1], fs=fs, folder=folder, raw_html=raw, **kw)
    if total is not None:
        fi = next(k for k, l in enumerate(lines) if l.startswith("__FOLD__"))
        tail = len(lines) - fi - 1
        E.nums = list(range(1, fi + 1)) + [None] + list(range(total - tail + 1, total + 1))
        E.gut = int(fs * 0.6 * len(str(total)) + 44)
    return E


# ---------- browser window with a real screenshot (1200 css px wide) ----------
SHOTS = os.path.join(HERE, "out", "shots")
BAR = 56
VW = 1200


def shot_uri(shot, h_css, y0=0, x0=0, w_css=VW):
    im = Image.open(os.path.join(SHOTS, shot))
    im = im.crop((int(x0 * 2), int(y0 * 2), int((x0 + w_css) * 2), int((y0 + h_css) * 2)))
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


class Browser:
    """A browser window: address bar and the real Chromium screenshot, cropped to (x0, y0, w_css, h_css) and scaled to w."""
    def __init__(self, left, top, w, shot, url="localhost:5173", h_css=560, y0=0, x0=0, w_css=VW, tid=None, attrs="", tab=None):
        self.left, self.top, self.w, self.shot, self.url = left, top, w, shot, url
        self.h_css, self.y0, self.x0, self.w_css = h_css, y0, x0, w_css
        self.s = w / w_css
        self.tabh = 44 if tab else 0
        self.h = int(self.tabh + BAR + h_css * self.s)
        self.tid, self.attrs, self.tab = tid, attrs, tab

    def pt(self, x, y):
        return self.left + (x - self.x0) * self.s, self.top + self.tabh + BAR + (y - self.y0) * self.s

    def rect(self, r, pad=6):
        x, y = self.pt(r[0], r[1])
        return x - pad, y - pad, r[2] * self.s + 2 * pad, r[3] * self.s + 2 * pad

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        ih = self.h - BAR - self.tabh
        img = f'<img src="{shot_uri(self.shot, self.h_css, self.y0, self.x0, self.w_css)}" style="position:absolute;left:0;top:{BAR + self.tabh}px;width:{self.w}px;height:{ih}px">'
        tab = ""
        if self.tab:
            tab = (f'<div style="height:{self.tabh}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:flex-end;padding-left:110px">'
                   f'<div id="{self.tid or "b"}-tab" style="height:36px;width:300px;box-sizing:border-box;border-radius:10px 10px 0 0;background:#F1F3F4;display:flex;align-items:center;gap:10px;padding:0 16px">'
                   + p(f"font-family:{SANS};font-size:19px;color:#1F1F1F;white-space:nowrap;overflow:hidden", e(self.tab)) + '</div></div>')
        lights = "" if self.tab else "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
        bar_bg = "#F1F3F4" if self.tab else "#DEE1E6"
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                + tab + f'<div style="height:{BAR}px;background:{bar_bg};display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">' + lights
                + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                + '</div>' + img + '</div>')


def rect_of(scen, tag, text=None, nth=0):
    hits = [r["r"] for r in scen_rects(scen) if r["tag"] == tag and (text is None or r["text"].startswith(text))]
    return hits[nth]


# ---------- DOM from an outerHTML string, for the Elements drawing ----------
from html.parser import HTMLParser
VOID = {"img", "br", "hr", "meta", "link", "input"}


def parse_dom(s):
    root = {"tag": "#root", "attrs": [], "kids": []}
    stack = [root]

    class P(HTMLParser):
        def handle_starttag(self, t, a):
            n = {"tag": t, "attrs": [(k, v or "") for k, v in a], "kids": []}
            stack[-1]["kids"].append(n)
            if t not in VOID:
                stack.append(n)

        def handle_endtag(self, t):
            if len(stack) > 1 and stack[-1]["tag"] == t:
                stack.pop()

        def handle_data(self, d):
            if d.strip():
                stack[-1]["kids"].append({"text": d})
    P().feed(s)
    return root["kids"][0]


C_STR, C_NUM, C_GRAY, C_INK = "#C41A16", "#1A1AA6", "#80868B", "#1F1F1F"
D_TAG, D_ATTR, D_VAL = "#881280", "#994500", "#1A1AA6"
DT_TAB = 50


def el_lines(n, depth=0, out=None, maxdepth=9, collapse=()):
    out = [] if out is None else out
    if "text" in n:
        out.append((depth, f'<span style="color:{C_INK}">"{e(n["text"].strip())}"</span>', n))
        return out
    attrs = "".join(f' <span style="color:{D_ATTR}">{a}</span><span style="color:{D_TAG}">=</span><span style="color:{D_VAL}">"{e(v)}"</span>' for a, v in n["attrs"])
    open_ = f'<span style="color:{D_TAG}">&lt;{n["tag"]}</span>{attrs}<span style="color:{D_TAG}">&gt;</span>'
    close = f'<span style="color:{D_TAG}">&lt;/{n["tag"]}&gt;</span>'
    kids = n["kids"]
    if n["tag"] in VOID:
        out.append((depth, open_, n))
    elif not kids:
        out.append((depth, open_ + close, n))
    elif depth >= maxdepth or n in collapse or any(n is c for c in collapse):
        out.append((depth, f'<span style="color:{C_GRAY}">▸</span> ' + open_ + '<span style="color:#80868B">…</span>' + close, n))
    elif len(kids) == 1 and "text" in kids[0]:
        out.append((depth, open_ + f'<span style="color:{C_INK}">{e(kids[0]["text"].strip())}</span>' + close, n))
    else:
        out.append((depth, f'<span style="color:{C_GRAY}">▾</span> ' + open_, n))
        for k in kids:
            el_lines(k, depth + 1, out, maxdepth, collapse)
        out.append((depth, close, None))
    return out


def dev_tabs(active):
    tabs = "".join(p(f"font-family:{SANS};font-size:20px;line-height:{DT_TAB - 4}px;padding:0 4px;color:{'#1F1F1F' if t == active else '#5F6368'};font-weight:{700 if t == active else 400};border-bottom:{'3px solid #1A73E8' if t == active else '3px solid transparent'}", t)
                   for t in ("Elements", "Console", "Sources", "Network"))
    return f'<div style="height:{DT_TAB}px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;align-items:flex-end;gap:28px;padding:0 22px">{tabs}</div>'


class Els:
    def __init__(self, left, top, w, lines, fs=22, attrs="", tid=None, marks=None, mark_order=None, h=None):
        self.left, self.top, self.w, self.fs, self.lines = left, top, w, fs, lines
        self.lh = fs * 1.55
        self.attrs, self.tid, self.marks, self.mark_order = attrs, tid, marks or {}, mark_order
        self.h = h or int(DT_TAB + 16 + len(lines) * self.lh + 14)

    def ly(self, i):
        return self.top + DT_TAB + 12 + i * self.lh

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        rows = []
        for i, (d, hh, _) in enumerate(self.lines):
            y = self.ly(i) - self.top
            if i in self.marks:
                cc = self.marks[i].lstrip("#")
                at = MARK(self.mark_order) if self.mark_order else ""
                rows.append(f'<div{at} style="position:absolute;left:8px;top:{y:.0f}px;width:{self.w - 16}px;height:{self.lh:.0f}px;border-radius:6px;background:rgba({int(cc[0:2], 16)},{int(cc[2:4], 16)},{int(cc[4:6], 16)},0.16)"></div>')
            x = 20 + d * self.fs * 1.1
            maxc = int((self.w - x - 16) / tw("m", self.fs))
            vis = len(re.sub(r"&[^;]+;", "x", re.sub(r"<[^>]+>", "", hh)))
            if vis > maxc:
                hh = trunc_html(hh, maxc - 1)
            rows.append(p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;font-family:{MONO};font-size:{self.fs}px;line-height:{self.lh:.0f}px;white-space:pre;color:{C_INK}", hh))
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                + dev_tabs("Elements") + "".join(rows) + '</div>')


def console_box(left, top, w, rows, fs=22, attrs="", tid=None):
    """rows: (kind, text, source). kind: err | info | warn."""
    lh = fs * 1.5
    body, y = [], DT_TAB + 6
    for kind, text, srcs in rows:
        n = max(1, int(-(-tw(text, fs) // (w - 52 - 190))))
        hh = int(lh * n + 18)
        err = kind == "err"
        bg = "#FCEBEB" if err else "#FFFFFF"
        mark = (f'<div style="position:absolute;left:16px;top:{9 + (lh - 24) / 2:.0f}px;width:24px;height:24px;border-radius:50%;background:#D93025;color:#FFFFFF;font-family:{SANS};font-size:19px;font-weight:900;line-height:24px;text-align:center">×</div>' if err else "")
        body.append(f'<div style="position:absolute;left:0;top:{y}px;width:{w}px;height:{hh}px;box-sizing:border-box;background:{bg};border-bottom:1px solid {"#F6C6C6" if err else "#E8EAED"}">'
                    + mark + p(f"position:absolute;left:52px;top:9px;width:{w - 52 - 190}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;color:{'#C5221F' if err else C_INK};overflow-wrap:anywhere", e(text))
                    + (p(f"position:absolute;right:16px;top:9px;font-family:{MONO};font-size:{fs * 0.78:.0f}px;line-height:{lh:.0f}px;color:#5F6368;text-decoration:underline;white-space:nowrap", e(srcs)) if srcs else "") + '</div>')
        y += hh
    h = y + int(lh + 20)
    body.append(p(f"position:absolute;left:18px;top:{y + 8}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;font-weight:700;color:#1A73E8", "&gt;"))
    idt = f' id="{tid}"' if tid else ""
    return h, (f'<div{idt}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
               + dev_tabs("Console") + "".join(body) + '</div>')


# ---------- terminal ----------
T_BG, T_BAR, T_INK, T_DIM = "#181818", "#1F1F1F", "#CCCCCC", "#8B8B8B"
ANSI = {"32": "#0DBC79", "33": "#E5E510", "90": T_DIM, "31": "#F14C4C", "36": "#11A8CD", "35": "#BC3FBC", "2": T_DIM}


def ansi_html(line):
    out, col, bold = [], None, False
    for m in re.finditer(r"\x1b\[([0-9;]*)m|([^\x1b]+)", line):
        if m.group(2) is not None:
            t = e(m.group(2)).replace(" ", "&#160;")
            st = (f"color:{col};" if col else "") + ("font-weight:700;" if bold else "")
            out.append(f'<span style="{st}">{t}</span>' if st else t)
            continue
        for c in (m.group(1) or "0").split(";"):
            if c in ("0", "39"):
                col = None
                if c == "0":
                    bold = False
            elif c == "1":
                bold = True
            elif c in ("22",):
                bold = False
                if col == T_DIM:
                    col = None
            elif c in ANSI:
                col = ANSI[c]
    return "".join(out)


def term_lines(text):
    t = re.sub(r"\x1b\[1;1H\x1b\[0J", "", text)
    ls = t.split("\n")
    while ls and not ls[0].strip():
        ls.pop(0)
    while ls and not re.sub(r"\x1b\[[0-9;]*m", "", ls[-1]).strip():
        ls.pop()
    out = []
    for l in ls:
        if not re.sub(r"\x1b\[[0-9;]*m", "", l).strip() and out and not re.sub(r"\x1b\[[0-9;]*m", "", out[-1]).strip():
            continue
        out.append(l)
    return out


def term(left, top, w, lines, fs=24, cmd="npm run dev", attrs="", prompt="my-cafe %", tid=None, h=None):
    lh = fs * 1.5
    tabs = "".join(p(f"font-family:{SANS};font-size:16px;line-height:44px;color:{'#E7E7E7' if t == 'TERMINAL' else '#9D9D9D'};border-bottom:{'2px solid #E7E7E7' if t == 'TERMINAL' else '2px solid transparent'}", t) for t in ("PROBLEMS", "OUTPUT", "TERMINAL"))
    rows = []
    if cmd is not None:
        rows.append(p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:{T_INK}", f'{e(prompt)}&#160;<span style="color:#FFFFFF;font-weight:700">{e(cmd)}</span>'))
    rows += [p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:{T_INK}", ansi_html(l) if l else "&#160;") for l in lines]
    hh = h or int(46 + 24 + lh * len(rows) + 16)
    idt = f' id="{tid}"' if tid else ""
    return hh, (f'<div{idt}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{T_BG};border-radius:14px;overflow:hidden">'
                f'<div style="height:46px;background:{T_BAR};border-bottom:1px solid #2B2B2B;display:flex;flex-direction:row;align-items:flex-end;gap:24px;padding:0 22px">{tabs}</div>'
                f'<div style="padding:12px 24px">' + "".join(rows) + '</div></div>')


# ---------- small parts ----------
def why(text, order=None):
    at = rise(order) if order else ""
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:976px;max-width:1480px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#EAF5FA;border:2px solid #9CCFE3">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{JSC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def arrow(x1, y1, x2, y2, color, order=None, width=5, head=18, dash=False, wipe=False, tid=None):
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45)
    hx2, hy2 = x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45)
    at = (WIPE(order) if wipe else fade(order)) if order else ""
    da = ' stroke-dasharray="12 10"' if dash else ""
    idt = f' id="{tid}"' if tid else ""
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path{idt}{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/><path d="M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/></g></svg>')


def chip(x, y, text, color, attrs="", fs=26, mono=True, tid=None, bg="#FFFFFF"):
    idt = f' id="{tid}"' if tid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;padding:6px 16px;border-radius:10px;background:{bg};border:3px solid {color};font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", text, idt + attrs)


def sat_label(x, y, text, color=GRAY, attrs="", size=22):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", e(text), attrs)


def light(js):
    return (jsyn(js).replace("color:#D4D4D4", f"color:{INK}").replace("color:#9CDCFE", "color:#001080").replace("color:#CE9178", "color:#A31515")
            .replace("color:#B5CEA8", "color:#098658").replace("color:#DCDCAA", "color:#795E26").replace("color:#569CD6", "color:#0000FF")
            .replace("color:#C586C0", "color:#AF00DB").replace("color:#4EC9B0", "color:#267F99").replace("color:#4FC1FF", "color:#0070C1"))


def filebox(x, y, w, h, name, color, sub=None, attrs="", tid=None, fs=30):
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {color};display:flex;flex-direction:column;justify-content:center;padding:0 26px">'
            + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", e(name))
            + (p(f"margin-top:6px;font-size:24px;line-height:1.3;color:{SUB};word-break:keep-all", sub) if sub else "") + '</div>')


exec(open(os.path.join(HERE, "term.py")).read())
exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
