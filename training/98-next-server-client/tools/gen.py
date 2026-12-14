"""Generates every slide of the deck "Next.js 5: 서버 컴포넌트와 'use client'" (98) and slides/deck.json.

Story: 97 ended with ~/next-cafe's menu page (an async server page that awaits getMenus() and lists the menus). 98 puts
88's menu card with its − / + buttons into that page and gets a Build Error that says useState only works in a Client
Component. Part 1 reads that message and draws the big picture: Next.js renders components on the server first; a
server component's code never goes to the browser, a client component's code goes too and wakes up there. Part 2 is
the server component: console.log lands in the terminal, the HTML already holds the menus, it can read a file with
fs (72), and it can't hold state, take onClick or touch window. Part 3 is "use client": one line on top, the HTML is
still drawn on the server (JS off: buttons are there but dead), so a client component's console.log shows in both
places. Part 4 is where to draw the line: the whole page as client breaks the async page, only QtyButton is client,
props cross as JSON-like values, functions can't, children lets a client Fold hold the server Notice, and importing
Notice inside Fold turns it client (fs breaks). Part 5 is traps (directive under imports, a typo, window while rendering,
the messages table). Part 6 is real situations: the finished menu, a search box fed by the server, 97's error.tsx.

Every code box is the file after Prettier 3.8.1 (tools/demo.js saves each one with prettier --write). Every browser
picture is a real Chromium screenshot of ~/next-cafe served by `npm run dev` (Next.js 16.5.1, Turbopack, React 19.3.1,
Tailwind 4, Node.js v26.14.0) at localhost:3000; terminal lines, Console lines and the Next.js error dialogs are what that
run printed and showed (tools/out/res.json, tools/out/shots).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching, review read for this deck):
1. one focal object per slide: the code, the error dialog or the diagram; terminal and browser are satellites at an edge
2. terms are labelled on the object with leader tags and pen marks, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide: server component blue, client component orange, props teal, error red
5. a comparison changes one thing (server card vs the same card with "use client", JS on vs off)
6. a cause shown as order on an axis (HTML first, JS later) instead of a list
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
SHOTS = os.path.join(HERE, "out", "shots")
ST = RES["states"]
SH = {shot: v for s in ST.values() for shot, v in s["shots"].items()}
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3B3F47"     # Next.js chapters' eyebrow color
SRV, CLI, PROP, ERR = BL, OR, TEAL, RED     # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 next-cafe를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 줄은 같은 실행에서 npm run dev가 찍은 실제 출력이고, 터미널 창 모양은 그림이에요."
CONS = " Console 줄은 그때 Chromium이 받은 실제 메시지를 옮겨 그린 그림이에요."
OVL = " 빨간 오류 창은 Next.js 16.5.1 개발 서버가 띄운 화면을 그대로 찍은 거예요."
CLIP = " 긴 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="components/MenuCard.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="components/MenuCard.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "next-cafe › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def dom(shot):
    return SH[shot]["dom"]


def term_lines(state, start=None, stop=None, n=None, skip=()):
    """The terminal text of a state as lines, from the first line containing start."""
    t = ST[state]["terminal"].split("\n")
    if start:
        t = t[next(k for k, l in enumerate(t) if start in l):]
    if stop:
        t = t[:next((k for k, l in enumerate(t) if stop in l), len(t))]
    t = [l for l in t if not any(s in l for s in skip)]
    return t[:n] if n else t


class Term:
    """A VS Code terminal panel. lines: (text, kind) with kind log | err | ok | dim | code | cmd."""
    COL = {"log": "#CCCCCC", "err": "#F14C4C", "ok": "#23D18B", "dim": "#8B949E", "code": "#D4D4D4", "cmd": "#FFFFFF", "hl": "#E5C07B"}

    def __init__(self, left, top, w, lines, fs=22, lh=1.5, tid=None, attrs="", title="TERMINAL"):
        self.left, self.top, self.w, self.lines, self.fs, self.lh, self.tid, self.attrs, self.title = left, top, w, lines, fs, lh, tid, attrs, title
        self.h = int(52 + 20 * 2 + len(lines) * fs * lh)

    def ly(self, i):
        return self.top + 52 + 20 + i * self.fs * self.lh

    def cy(self, i):
        return self.ly(i) + self.fs * self.lh / 2

    def band(self, i, n=1):
        return (self.left + 20, self.ly(i), self.w - 40, n * self.fs * self.lh)

    def lsp(self, order, i, n=1, bar=None):
        return lspot(order, self.left, self.top + 52, self.w, self.h - 52, self.ly(i), n * self.fs * self.lh, "#181818", bar or RC)

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        rows = []
        cap = int((self.w - 48) / (self.fs * 0.6)) - (len("haneul@mac next-cafe % ") if False else 0)
        for text, kind in self.lines:
            lim = cap - (23 if kind == "cmd" else 0)
            if text and len(text) > lim:
                text = text[:lim - 1] + "…"
            body = e(text).replace(" ", "&#160;") if text else "&#160;"
            if kind == "cmd":
                body = '<span style="color:#23D18B">haneul@mac next-cafe %</span>&#160;' + body
            rows.append(p(f"height:{self.fs * self.lh:.1f}px;font-family:{MONO};font-size:{self.fs}px;line-height:{self.fs * self.lh:.1f}px;white-space:pre;overflow:hidden;color:{self.COL[kind]}", body))
        tab = (f'<div style="height:52px;display:flex;flex-direction:row;align-items:flex-end;gap:30px;padding:0 24px;border-bottom:1px solid #2B2B2B">'
               + "".join(p(f"font-family:{SANS};font-size:18px;letter-spacing:1px;padding-bottom:12px;color:{'#FFFFFF' if t == self.title else '#8B949E'};border-bottom:{'2px solid #0078D4' if t == self.title else '2px solid transparent'}", t) for t in ("PROBLEMS", "OUTPUT", "TERMINAL"))
               + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;background:#181818;border-radius:14px;overflow:hidden">'
                + tab + f'<div style="padding:20px 20px;display:flex;flex-direction:column">' + "".join(rows) + '</div></div>')


def tk(line):
    """kind of a terminal line as Next.js colours it."""
    if line.startswith("⨯") or line.startswith("Error") or "Error:" in line[:30]:
        return "err"
    if line.startswith("✓") or line.startswith(" GET") or line.startswith("GET"):
        return "dim"
    if re.match(r"\s*>?\s*\d+ \|", line) or re.match(r"\s+\|", line):
        return "code"
    return "log"


def ov_box(shot):
    """(x0, y0, x1, y1) in image px of the Next.js error dialog in the 1100 x 760 (2x) screenshot."""
    im = Image.open(os.path.join(SHOTS, shot + "-overlay.png")).convert("RGB")
    W_, H_ = im.size
    px = im.load()
    # the dialog's outer frame is #F2F2F2-ish gray with a white card inside; the backdrop is a blurred page
    def gray(c):
        return c[0] == c[1] == c[2] and 236 <= c[0] <= 242
    y0 = next(y for y in range(120, H_) if gray(px[146, y]) and gray(px[146, y + 4]))
    y1 = next(y for y in range(y0, H_) if not gray(px[146, y])) - 1
    xs = [x for x in range(W_) if gray(px[x, y0 + 30])]
    x0, x1 = min(xs), max(xs)
    return x0, y0, x1 + 1, y1 + 1


def ov(x, y, w, shot, attrs="", h_max=None, tid=None):
    """The Next.js error dialog cut out of its screenshot, scaled to w. Returns (h, html)."""
    b = ov_box(shot)
    if h_max:
        hh = int(h_max * (b[2] - b[0]) / w)
        b = (b[0], b[1], b[2], min(b[3], b[1] + hh))
    cw, ch = b[2] - b[0], b[3] - b[1]
    h = int(w * ch / cw)
    idt = f' id="{tid}"' if tid else ""
    return h, f'<img{idt}{attrs} src="{img_uri(os.path.join(SHOTS, shot + "-overlay.png"), b)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:18px;box-shadow:0 18px 40px rgba(29,35,48,0.16)">'


def con2(x, y, w, rows, fs=21, attrs=""):
    """Chrome Console rows: (kind, badge, text, source). badge is the gray chip Next.js puts on lines replayed from the server."""
    out = []
    for kind, badge, text, src in rows:
        bg, col, bd = ("#FCEBEB", "#C5221F", "#F5C6C6") if kind == "error" else ("#FFFFFF", "#1F1F1F", "#E8EAED")
        ic = '<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:16px;font-weight:900;line-height:22px;text-align:center;margin-right:12px;flex:none">✕</span>' if kind == "error" else ""
        bdg = f'<span style="flex:none;margin-right:12px;padding:0 8px;border-radius:3px;background:#E6E6E6;font-family:{MONO};font-size:{fs - 3}px;line-height:{fs * 1.45:.0f}px;color:#000000">{e(badge)}</span>' if badge else ""
        out.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start;padding:10px 18px;background:{bg};border-bottom:1px solid {bd}">{ic}{bdg}'
                   + p(f"flex:1;font-family:{MONO};font-size:{fs}px;line-height:1.45;color:{col};word-break:break-word", e(text))
                   + (p(f"flex:none;margin-left:16px;font-family:{SANS};font-size:{fs - 3}px;color:#5F6368;text-decoration:underline", e(src)) if src else "") + '</div>')
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Console' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Console' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Sources"))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>' + "".join(out) + '</div>')


def logs(shot, needle):
    """Console log lines of a shot that contain needle, each once, as (badge, text)."""
    out, seen = [], set()
    for c in SH[shot]["console"]:
        if c["type"] != "log" or needle not in c["text"]:
            continue
        t = c["text"]
        badge = ""
        m = re.match(r"%c%s%c (.*?) background:.*?border-radius: 2px\s+(\S+)\s+(.*)$", t, re.S)
        if m:
            badge, t = m.group(2), (m.group(1) + " " + m.group(3)).strip()
        if t in seen:
            continue
        seen.add(t)
        out.append((badge, t))
    return out


class Src:
    """Chrome's view-source page: wrapped lines of the real HTML with line numbers."""
    def __init__(self, left, top, w, lines, fs=21, lh=1.55, tid=None, attrs="", url="view-source:localhost:3000/menu", nums=False):
        self.nums = nums
        self.left, self.top, self.w, self.lines, self.fs, self.lh, self.tid, self.attrs, self.url = left, top, w, lines, fs, lh, tid, attrs, url
        self.h = int(BAR + 24 * 2 + len(lines) * fs * lh)

    def ly(self, i):
        return self.top + BAR + 24 + i * self.fs * self.lh

    def html(self, marks=None):
        """marks: {line index: [(word, color)]} paints those words."""
        marks = marks or {}
        rows = []
        for k, l in enumerate(self.lines):
            body = e(l)
            hold = []
            for wd, c in marks.get(k, []):
                if e(wd) in body:
                    body = body.replace(e(wd), f"\x00{len(hold)}\x01", 1)
                    hold.append(f'<span style="background:{c}33;color:{INK};font-weight:700;border-radius:4px;padding:0 2px">{e(wd)}</span>')
            body = re.sub(r' ([a-zA-Z-]+)=(&quot;|")', r' <span style="color:#994500">\1</span>=\2', body)
            body = re.sub(r"(&lt;/?)([a-z0-9]+)", r'\1<span style="color:#881280">\2</span>', body)
            for j, hv in enumerate(hold):
                body = body.replace(f"\x00{j}\x01", hv)
            rows.append(f'<div style="display:flex;flex-direction:row;height:{self.fs * self.lh:.1f}px;align-items:center">'
                        + p(f"width:48px;flex:none;text-align:right;padding-right:16px;font-family:{MONO};font-size:{self.fs * 0.8:.0f}px;color:#9AA0A6", "" if (l.startswith("…") or not self.nums) else str(k + 1))
                        + p(f"font-family:{MONO};font-size:{self.fs}px;white-space:pre;color:#1F1F1F", body) + '</div>')
        idt = f' id="{self.tid}"' if self.tid else ""
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                + f'</div><div style="padding:24px 0">' + "".join(rows) + '</div></div>')


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, dash=False):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    st = "dashed" if dash else "solid"
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px {st} {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, attrs="", border=LINE, bg="#FFFFFF", pad="26px 30px"):
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;{f"height:{h}px;" if h else ""}box-sizing:border-box;padding:{pad};border-radius:16px;background:{bg};border:2px solid {border}">'
            + inner + '</div>')


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
