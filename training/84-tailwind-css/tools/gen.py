"""Generates every slide of the Tailwind CSS deck (84) and slides/deck.json.

Story: 60 and 61 styled the profile page with style.css: a class name in the HTML, its rule in another file. The deck
opens on that habit inside the React project (~/my-cafe from 81): one menu card needs five invented names in App.tsx
and five rules in App.css, and the student hops between the two files. The same card with Tailwind needs no names and
no second file. Part 1 sets Tailwind up the way the official guide says (npm install tailwindcss @tailwindcss/vite,
tailwindcss() in vite.config.ts, one @import line in index.css) and shows the smallest page and Tailwind's reset.
Part 2 reads class names: what-value pieces, spacing on a 4px step, the color palette, text sizes, border, rounded,
shadow and the hover: prefix. Part 3 is the instructor's tip from class: do not memorize, look names up in the docs,
a cheatsheet and Tailwind Play. Part 4 compares the same card in CSS and in Tailwind. Part 5: class instead of
className, a missing @import or plugin, a typo, two values for one property, a class name built from a variable.
Part 6: a menu card built class by class, a sold-out card, the finished menu board (the card copied three times,
which is where 85 starts).

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one the way VS Code does). Every browser
picture is a real Chromium screenshot of ~/my-cafe served by `npm run dev` (Vite 8.4.1) at http://localhost:5173,
and every terminal and editor error is copied from a real run (tools/out/res.json).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, verify, review, choreography read for this deck):
1. one focal object per slide: the editor beside the browser it produced; the terminal and CSS file are smaller
   satellites (framing.md 1, 7, 17)
2. terms are labelled on the code or the screenshot with leader tags, pen marks and dimension lines, not cards
   (annotations.md)
3. say it once: the notes carry the explanation, the slide keeps one caption at most (craft.md, Restraint)
4. no empty bands: code and screenshots grow to fill their column (craft.md, Restraint; framing.md 4)
5. one color per idea on every slide: App.tsx blue, CSS files slate, a Tailwind class teal, a change green
   (craft.md, Color and looks)
6. a change moves instead of swapping: classes fly from the code to what they change, code morphs, before and after
   share one frame with a slider (motion.md, Things that appear, travel and leave)
7. a comparison changes one thing (teaching.md, Making a comparison): same card, CSS file or class names
8. real chrome only where it helps: VS Code editor and terminal, a browser with its address bar (craft.md, Chrome)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SC = RES["scenes"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
EYE = "#087EA4"  # eyebrow colour shared by 80~85
TW = TEAL          # a Tailwind class, and the chapter's eyebrow
JSC = TEAL         # why() box label color (base.py name)
TSX = BL           # App.tsx
CSSC = SLATE       # a CSS file
CHG = GR           # what changed
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 ~/my-cafe를 npm run dev(Vite 8.4.1)로 띄우고 실제 Chromium으로 연 캡처예요(글꼴은 리눅스 글꼴이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 출력은 실제로 실행한 결과예요(create-vite 9.4.0, Tailwind CSS 4.3.5, Node.js v22.23.5)."

exec(open(os.path.join(HERE, "base.py")).read())
def csssyn(line):
    m = re.match(r"^(\s*)([a-z-]+)(:\s*)([^;]+)(;)$", line)
    if m:
        return (m.group(1).replace(" ", "&#160;") + f'<span style="color:#9CDCFE">{m.group(2)}</span><span style="color:#D4D4D4">{e(m.group(3))}</span>'
                + f'<span style="color:#CE9178">{e(m.group(4))}</span><span style="color:#D4D4D4">;</span>')
    m = re.match(r"^([^{]+)(\{)$", line)
    if m:
        return f'<span style="color:#D7BA7D">{e(m.group(1))}</span><span style="color:#D4D4D4">{{</span>'
    return f'<span style="color:#D4D4D4">{e(line)}</span>'


def content_h(shot):
    im = Image.open(os.path.join(SHOTS, shot)).convert("L")
    w, h = im.size
    px = im.load()
    for y in range(h - 1, 0, -1):
        if any(px[x, y] < 245 for x in range(0, w, 3)):
            return y / 2
    return 60


def shot_uri(shot, h_css, y0=0):
    im = Image.open(os.path.join(SHOTS, shot))
    im = im.crop((0, int(y0 * 2), im.size[0], int((y0 + h_css) * 2)))
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


class Browser:
    """A browser window: address bar, then the real Chromium screenshot (440 css px wide) scaled to w.
    pt(x, y) maps a point of the page (css px) onto the slide."""
    def __init__(self, left, top, w, shot, url="127.0.0.1:3000/index.html", h_css=None, tid=None, attrs="", after=None, after_attrs="", title=None, y0=0):
        self.left, self.top, self.w, self.shot, self.url, self.y0 = left, top, w, shot, url, y0
        self.h_css = h_css or (max(content_h(shot), content_h(after) if after else 0) + 24)
        self.s = w / VW
        self.h = int(BAR + self.h_css * self.s)
        self.tid, self.attrs, self.after, self.after_attrs, self.title = tid, attrs, after, after_attrs, title

    def pt(self, x, y):
        return self.left + x * self.s, self.top + BAR + (y - self.y0) * self.s

    def rect(self, r, pad=6):
        x, y = self.pt(r[0], r[1])
        return x - pad, y - pad, r[2] * self.s + 2 * pad, r[3] * self.s + 2 * pad

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        ih = self.h - BAR
        img = f'<img src="{shot_uri(self.shot, self.h_css, self.y0)}" style="position:absolute;left:0;top:{BAR}px;width:{self.w}px;height:{ih}px">'
        if self.after:
            img += f'<img{self.after_attrs} src="{shot_uri(self.after, self.h_css, self.y0)}" style="position:absolute;left:0;top:{BAR}px;width:{self.w}px;height:{ih}px">'
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                + '</div>' + img + '</div>')


C_STR, C_NUM, C_GRAY, C_INK = "#C41A16", "#1A1AA6", "#80868B", "#1F1F1F"
DT_TAB = 50


def el_html(s):
    """outerHTML in DevTools colors."""
    out = []
    for m in re.finditer(r'(</?)([a-z0-9]+)|(\s+)([a-z-]+)(=)("[^"]*")|(/?>)|([^<>]+)', s):
        if m.group(2):
            out.append(f'<span style="color:{D_TAG}">{e(m.group(1))}{m.group(2)}</span>')
        elif m.group(4):
            out.append(f' <span style="color:{D_ATTR}">{m.group(4)}</span><span style="color:{D_TAG}">=</span><span style="color:{D_VAL}">{e(m.group(6))}</span>')
        elif m.group(7):
            out.append(f'<span style="color:{D_TAG}">{e(m.group(7))}</span>')
        else:
            out.append(f'<span style="color:{C_INK}">{e(m.group(0))}</span>')
    return "".join(out)


def val_html(a, quote=True):
    t = a.get("type")
    if a.get("html"):
        return el_html(a["html"])
    if t == "string":
        return f'<span style="color:{C_STR}">\'{e(a["value"])}\'</span>' if quote else f'<span style="color:{C_INK}">{e(a["value"])}</span>'
    if t in ("number", "boolean"):
        return f'<span style="color:{C_NUM}">{e(str(a["value"]).lower())}</span>'
    if t == "object" and a.get("subtype") == "null":
        return f'<span style="color:{C_GRAY}">null</span>'
    if t == "undefined":
        return f'<span style="color:{C_GRAY}">undefined</span>'
    return e(a.get("description", t))


class Con:
    """A drawn DevTools Console. Rows: ('log'|'error'|'net'|'in'|'out', html, source[, second line])."""
    def __init__(self, left, top, w, rows, fs=24, h=None, tid=None, attrs="", row_attrs=None, prompt=True):
        self.left, self.top, self.w, self.rows, self.fs = left, top, w, rows, fs
        self.lh = fs * 1.5
        self.tid, self.attrs, self.row_attrs, self.prompt = tid, attrs, row_attrs or {}, prompt
        self.ys = []
        y = top + DT_TAB + 6
        for r in rows:
            n = 1
            if r[0] in ("error", "log"):
                sw_ = 160 if r[2] else 20
                n = max(1, int(-(-tw(html.unescape(re.sub(r"<[^>]+>", "", r[1])), fs) // (w - 52 - sw_ - 8))))
                if r[0] == "error" and len(r) > 3 and r[3]:
                    n += 1
            if r[0] == "net":
                n = max(1, int(-(-tw(html.unescape(re.sub(r"<[^>]+>", "", r[1])), fs) // (w - 230))))
            hh = int(self.lh * n + 16)
            self.ys.append((y, hh))
            y += hh
        self.end = y
        self.h = h or int(y - top + (self.lh + 18 if prompt else 8))

    def cy(self, i):
        y, hh = self.ys[i]
        return y + hh / 2

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        tabs = "".join(p(f"font-family:{SANS};font-size:20px;line-height:{DT_TAB - 4}px;padding:0 4px;color:{'#1F1F1F' if t == 'Console' else '#5F6368'};font-weight:{700 if t == 'Console' else 400};border-bottom:{'3px solid #1A73E8' if t == 'Console' else '3px solid transparent'}", t)
                       for t in ("Elements", "Console", "Sources", "Network"))
        bar = f'<div style="height:{DT_TAB}px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;align-items:flex-end;gap:28px;padding:0 22px">{tabs}</div>'
        body = []
        for i, r in enumerate(self.rows):
            y, hh = self.ys[i]
            kind = r[0]
            err = kind in ("error", "net")
            bg = "#FCEBEB" if err else "#FFFFFF"
            bd = "#F6C6C6" if err else "#E8EAED"
            ra = self.row_attrs.get(i, "")
            src = p(f"position:absolute;right:16px;top:8px;font-family:{MONO};font-size:{self.fs * 0.72:.0f}px;line-height:{self.lh:.0f}px;color:#5F6368;text-decoration:underline;white-space:nowrap", r[2]) if r[2] else ""
            mark = ""
            if err:
                mark = f'<div style="position:absolute;left:16px;top:{8 + (self.lh - 24) / 2:.0f}px;width:24px;height:24px;border-radius:50%;background:#D93025;color:#FFFFFF;font-family:{SANS};font-size:19px;font-weight:900;line-height:24px;text-align:center">×</div>'
            elif kind == "in":
                mark = p(f"position:absolute;left:18px;top:8px;font-family:{MONO};font-size:{self.fs}px;line-height:{self.lh:.0f}px;font-weight:700;color:#1A73E8", "&gt;")
            elif kind == "out":
                mark = p(f"position:absolute;left:18px;top:8px;font-family:{MONO};font-size:{self.fs}px;line-height:{self.lh:.0f}px;color:{C_GRAY}", "&lt;·")
            col = "#C5221F" if err else C_INK
            sw = 160 if r[2] else 20
            txt = p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{self.lh:.0f}px;color:{col};overflow-wrap:anywhere", r[1])
            if kind == "error" and len(r) > 3 and r[3]:
                txt += p(f"font-family:{MONO};font-size:{self.fs * 0.85:.0f}px;line-height:{self.lh:.0f}px;color:#C5221F;padding-left:28px", r[3])
            body.append(f'<div{ra} style="position:absolute;left:0;top:{y - self.top:.0f}px;width:{self.w}px;height:{hh}px;box-sizing:border-box;background:{bg};border-bottom:1px solid {bd}">'
                        + mark + f'<div style="position:absolute;left:52px;top:8px;width:{self.w - 52 - sw}px">{txt}</div>' + src + '</div>')
        if self.prompt:
            body.append(p(f"position:absolute;left:18px;top:{self.end - self.top + 8:.0f}px;font-family:{MONO};font-size:{self.fs}px;line-height:{self.lh:.0f}px;font-weight:700;color:#1A73E8", "&gt;"))
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                + bar + "".join(body) + '</div>')


T_BG, T_BAR, T_INK, T_DIM = "#181818", "#1F1F1F", "#CCCCCC", "#8B8B8B"
ANSI = {"32": "#0DBC79", "33": "#E5E510", "90": T_DIM, "31": "#F14C4C", "36": "#11A8CD"}


def ansi_html(line):
    out, col = [], None
    for m in re.finditer(r"\x1b\[([0-9;]*)m|([^\x1b]+)", line):
        if m.group(2) is not None:
            t = e(m.group(2)).replace(" ", "&#160;")
            out.append(f'<span style="color:{col}">{t}</span>' if col else t)
            continue
        for c in (m.group(1) or "0").split(";"):
            if c in ("0", "39"):
                col = None
            elif c in ANSI:
                col = ANSI[c]
    return "".join(out)


def term(left, top, w, lines, fs=24, cmd="node main.js", attrs="", prompt="js-web %"):
    lh = fs * 1.5
    tabs = "".join(p(f"font-family:{SANS};font-size:16px;line-height:44px;color:{'#E7E7E7' if t == 'TERMINAL' else '#9D9D9D'};border-bottom:{'2px solid #E7E7E7' if t == 'TERMINAL' else '2px solid transparent'}", t) for t in ("PROBLEMS", "OUTPUT", "TERMINAL"))
    rows = [p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:{T_INK}", f'{e(prompt)}&#160;<span style="color:#FFFFFF;font-weight:700">{e(cmd)}</span>')]
    rows += [p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:{T_INK}", ansi_html(l) if l else "&#160;") for l in lines]
    h = int(46 + 20 + lh * len(rows) + 16)
    return h, (f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{T_BG};border-radius:14px;overflow:hidden">'
               f'<div style="height:46px;background:{T_BAR};border-bottom:1px solid #2B2B2B;display:flex;flex-direction:row;align-items:flex-end;gap:24px;padding:0 22px">{tabs}</div>'
               f'<div style="padding:12px 24px">' + "".join(rows) + '</div></div>')


def why(text, order=None):
    at = rise(order) if order else ""
    return (f'<div id="why"{at} style="position:absolute;left:96px;top:976px;max-width:1400px;height:60px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 26px;border-radius:12px;background:#FFF8E6;border:2px solid #E9D18C">'
            + p(f"flex:none;font-size:24px;font-weight:900;color:{JSC};white-space:nowrap", "왜 이렇게 쓰나요?")
            + p(f"font-size:24px;line-height:1.3;color:{INK};white-space:nowrap", text) + '</div>')


def arrow(x1, y1, x2, y2, color, order=None, width=5, head=18, dash=False, wipe=False):
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45)
    hx2, hy2 = x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45)
    at = (WIPE(order) if wipe else fade(order)) if order else ""
    da = ' stroke-dasharray="12 10"' if dash else ""
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/><path d="M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/></g></svg>')


def chip(x, y, text, color, attrs="", fs=26, mono=True, tid=None):
    idt = f' id="{tid}"' if tid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;padding:6px 16px;border-radius:10px;background:#FFFFFF;border:3px solid {color};font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", text, idt + attrs)


def sat_label(x, y, text, color=GRAY, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-size:22px;font-weight:700;color:{color};white-space:nowrap", e(text), attrs)


def light(js):
    """JS colors for a light card (cheatsheet, small comparisons)."""
    return (jsyn(js).replace("color:#D4D4D4", f"color:{INK}").replace("color:#9CDCFE", "color:#001080").replace("color:#CE9178", "color:#A31515")
            .replace("color:#B5CEA8", "color:#098658").replace("color:#DCDCAA", "color:#795E26").replace("color:#569CD6", "color:#0000FF")
            .replace("color:#C586C0", "color:#AF00DB").replace("color:#4EC9B0", "color:#267F99").replace("color:#4FC1FF", "color:#0070C1"))




# ---------- TSX in the dark editor ----------
JSXRE = re.compile(r'(</?)([A-Za-z][\w.]*)|(\s+)([a-zA-Z-]+)(?==)|(=)|("[^"]*")|(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})|(/?>)|([^<>{}"=\s]+(?:\s+[^<>{}"=\s]+)*)|(\s+)')


def jsx_line(line):
    out, intag = [], False
    for m in JSXRE.finditer(line):
        if m.group(2):
            intag = True
            tc = JS["cls"] if m.group(2)[0].isupper() else JS["kw"]
            out.append(f'<span style="color:#808080">{e(m.group(1))}</span><span style="color:{tc}">{e(m.group(2))}</span>')
        elif m.group(4) is not None:
            out.append(m.group(3).replace(" ", "&#160;") + f'<span style="color:{JS["var"]}">{m.group(4)}</span>')
        elif m.group(5):
            out.append(f'<span style="color:#D4D4D4">=</span>')
        elif m.group(6):
            out.append(f'<span style="color:{JS["str"]}">{e(m.group(6))}</span>')
        elif m.group(7):
            out.append(f'<span style="color:{JS["kw"]}">{{</span>{jsyn(m.group(7)[1:-1])}<span style="color:{JS["kw"]}">}}</span>')
        elif m.group(8):
            intag = False
            out.append(f'<span style="color:#808080">{e(m.group(8))}</span>')
        elif m.group(9):
            out.append(f'<span style="color:#D4D4D4">{e(m.group(9)).replace(" ", "&#160;")}</span>')
        else:
            out.append(m.group(0).replace(" ", "&#160;"))
    return "".join(out)


def is_jsx(s):
    t = s.strip()
    if not t:
        return False
    if t.startswith("<") or t.startswith("</"):
        return True
    if re.match(r"^(function|return|export|import|const|let|\)|\}|//)", t) or t.endswith(";") or t.endswith("{") or t.endswith("("):
        return False
    return True


def tsxsyn(line):
    t = line.strip()
    ind = "&#160;" * (len(line) - len(line.lstrip(" ")))
    if is_jsx(line):
        return ind + jsx_line(t)
    m = re.match(r"^(\s*return\s+)(<.*>)(;?)$", line)
    if m:
        return jsyn(m.group(1).rstrip()) + "&#160;" + jsx_line(m.group(2)) + jsyn(m.group(3))
    return jsyn(line)


def csssyn2(line):
    m = re.match(r'^(@import)(\s+)("[^"]*")(;)$', line)
    if m:
        return f'<span style="color:#C586C0">@import</span>&#160;<span style="color:#CE9178">{e(m.group(3))}</span><span style="color:#D4D4D4">;</span>'
    m = re.match(r"^(\s*)([a-z-]+)(:\s*)([^;]+)(;)$", line)
    if m:
        return (m.group(1).replace(" ", "&#160;") + f'<span style="color:#9CDCFE">{m.group(2)}</span><span style="color:#D4D4D4">{e(m.group(3))}</span>'
                + f'<span style="color:#CE9178">{e(m.group(4))}</span><span style="color:#D4D4D4">;</span>')
    m = re.match(r"^([^{]+)(\{)$", line)
    if m:
        return f'<span style="color:#D7BA7D">{e(m.group(1))}</span><span style="color:#D4D4D4">{{</span>'
    return f'<span style="color:#D4D4D4">{e(line).replace(" ", "&#160;")}</span>'


def jsonsyn(line):
    ind = "&#160;" * (len(line) - len(line.lstrip(" ")))
    m = re.match(r'^\s*("[^"]*")(:\s*)(.*)$', line)
    if m:
        v = m.group(3)
        vc = JS["str"] if v.startswith('"') else "#D4D4D4"
        return ind + f'<span style="color:{JS["var"]}">{e(m.group(1))}</span><span style="color:#D4D4D4">{e(m.group(2))}</span><span style="color:{vc}">{e(v)}</span>'
    return ind + f'<span style="color:#D4D4D4">{e(line.strip())}</span>'


def syn(fname, line, k=0):
    if fname.endswith(".tsx"):
        return tsxsyn(line)
    if fname.endswith(".css"):
        return csssyn2(line)
    if fname.endswith(".json"):
        return jsonsyn(line)
    return jsyn(line)


def files(name):
    return SC[name]["files"]


def lines_of(name, f, a=None, b=None, dedent=0):
    ls = files(name)[f].rstrip("\n").split("\n")[a:b]
    return [l[dedent:] for l in ls]


def ed(name, f, left, top, w, fs=28, a=None, b=None, dedent=0, **kw):
    start = (a or 0) + 1
    return Ed(left, top, w, lines_of(name, f, a, b, dedent), fname=f.split("/")[-1], fs=fs, start=start, **kw)


def find_line(name, f, needle, nth=0):
    hits = [i for i, l in enumerate(files(name)[f].split("\n")) if needle in l]
    return hits[nth]


def el(name, pred, nth=0):
    hits = [x for x in SC[name]["info"]["els"] if pred(x)]
    return hits[nth]


def by_cls(name, part, nth=0):
    return el(name, lambda x: part in x["cls"].split() or part == x["cls"], nth)


def by_text(name, t, nth=0):
    return el(name, lambda x: x["text"].strip() == t, nth)


SHOTS = os.path.join(HERE, "out", "shots")
VW = 480
BAR = 56


def bshot(name, hover=False):
    return SC[name]["hoverShot" if hover else "shot"]


def page_h(name, extra=24):
    return content_h(SC[name]["shot"]) + extra


def BR(left, top, w, name, h_css=None, hover=False, **kw):
    b = Browser(left, top, w, bshot(name, hover), "localhost:5173", h_css=h_css or page_h(name), **kw)
    return b


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "tail.py")).read())
