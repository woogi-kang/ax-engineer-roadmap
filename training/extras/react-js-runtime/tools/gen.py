"""Generates every slide of the extra deck "JavaScript 런타임과 비동기의 원리" and slides/deck.json.

A concept deck in the manner of a good technical article: pictures, timelines and comparison tables first, code only
as long as it shows the idea. It explains where the order of 78 and the try/catch trouble of 93 come from.
Part 1 opens with three puzzles (A D C B, a button that answers two seconds late, a catch that is never called) and
one picture of the runtime. Part 2 is the call stack (frames, the at lines of an error, throw walking down to a catch,
a busy stack that holds everything else). Part 3 hands waiting to the host and brings callbacks back through the task
queue and the event loop, including painting. Part 4 is the microtask queue and what a Promise holds. Part 5 shows what
async and await do: the function is cut at await, leaves the stack and comes back alone; an error inside it goes into
the Promise it returned, so a try that calls it without await cannot catch; and why useEffect does not take an async
function. Part 6 is traps, one practice puzzle and the journey
of one click in the cafe app of 93.

Terminal output is what Node.js v26.15.0 printed for tools/samples/*.js run as ~/js-basics/main.js (tools/run_node.js,
out/node.json; the class uses 26.14.0). throw-first and await-caller were added later and run with v26.14.0. Browser numbers and the Uncaught line are what Playwright Chromium reported
through the DevTools protocol for tools/pages (tools/demo.js, out/browser.json); the screenshots are from that run.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations,
motion, teaching read for this deck):
1. one hero per slide (the timeline, the runtime picture, the stack); output and code are satellites at its edge
2. one color per part of the runtime on every slide: call stack blue, host gray-blue, task queue orange,
   microtask queue purple, event loop teal, painting green, error red
3. say it once: the notes carry the explanation, the slide keeps one line under its picture
4. a timeline is read column by column; the code line that runs is lit at the same step
5. a comparison changes one thing (try outside vs inside, then vs await)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New ideas get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
NODE = json.load(open(os.path.join(HERE, "out", "node.json")))
BRW = json.load(open(os.path.join(HERE, "out", "browser.json")))
SHOTS = os.path.join(HERE, "out", "shots")
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#087EA4"     # React chapters' eyebrow color
# one color per part of the runtime on every slide
STK, HOST, TQ, MQ, LOOP, PAINT, ERR = BL, SLATE, OR, PUR, TEAL, GR, RED
NV = NODE["node"]
RUN = f" 터미널 출력은 이 코드를 ~/js-basics/main.js에 두고 Node.js {NV}로 node main.js를 실제로 실행한 결과예요(수업은 26.14.0)."
BROWSER = " 브라우저 숫자와 오류 줄은 Playwright Chromium이 개발자 도구 프로토콜로 알려 준 실제 값이에요."
FLOW = " 시간표 그림은 위 출력 순서와 HTML 표준, Node.js 문서가 설명하는 처리 순서대로 그렸어요."

exec(open(os.path.join(HERE, "base.py")).read())
KW |= {"async", "new", "of"}
CTL |= {"await", "try", "catch", "throw", "while", "finally", "for"}


def code(name):
    return NODE["runs"][name]["code"].rstrip("\n").split("\n")


def jsed(name, left=96, top=196, w=760, fs=24, lines=None, **kw):
    kw.setdefault("min_fs", 16)
    return Ed(left, top, w, lines or code(name), fname="main.js", fs=fs, path="js-basics › main.js", **kw)


# ---------- terminal (VS Code's, dark) ----------
ANSI = {"33": "#E5C07B", "32": "#89D185", "90": "#8B949E", "31": "#F14C4C", "36": "#56B6C2"}
T_BG, T_TX = "#1E1E1E", "#D4D4D4"


def out_lines(name, fold=True):
    """Lines of a run's output, ANSI kept. fold: Node's own `at` lines after the first are dropped (said in the notes)."""
    ls = NODE["runs"][name]["out"].rstrip("\n").split("\n")
    if fold:
        k = [i for i, l in enumerate(ls) if "node:internal" in l]
        if len(k) > 1:
            ls = ls[:k[0] + 1] + ls[k[-1] + 1:]
    return ls


def ansi_html(s, base=T_TX):
    out, col = [], base
    for part in re.split(r"(\x1b\[\d+m)", s):
        m = re.match(r"\x1b\[(\d+)m", part)
        if m:
            col = ANSI.get(m.group(1), base) if m.group(1) not in ("39", "0") else base
            continue
        if part:
            out.append(f'<span style="color:{col}">{e(part).replace(" ", "&#160;")}</span>')
    return "".join(out) or "&#160;"


def plain(s):
    return re.sub(r"\x1b\[\d+m", "", s)


class Term:
    """VS Code's terminal pane with `$ node main.js` and the output lines. ly(i) is line i's top (i=0 the command)."""
    def __init__(self, x, y, w, lines, fs=24, cmd="node main.js", h=None, tid=None, attrs="", lh=1.5, extra_cmd=False):
        self.x, self.y, self.w, self.fs, self.lh = x, y, w, fs, lh
        self.lines = [("$ " + cmd, True)] + [(l, False) for l in lines] + ([("$ ", True)] if extra_cmd else [])
        self.h = h or int(46 + 20 + len(self.lines) * fs * lh + 14)
        self.tid, self.attrs = tid, attrs

    def ly(self, i):
        return self.y + 46 + 16 + i * self.fs * self.lh

    def cy(self, i):
        return self.ly(i) + self.fs * self.lh / 2

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        rows = ""
        for k, (l, is_cmd) in enumerate(self.lines):
            body = (f'<span style="color:#89D185">$</span>&#160;' + ansi_html(l[2:])) if is_cmd else ansi_html(l)
            rows += p(f"font-family:{MONO};font-size:{self.fs}px;line-height:{self.fs * self.lh:.1f}px;white-space:pre;color:{T_TX}", body)
        tabs = "".join(p(f"font-family:{SANS};font-size:17px;letter-spacing:1px;line-height:44px;white-space:nowrap;color:{'#E7E7E7' if t == 'TERMINAL' else '#8B949E'};border-bottom:2px solid {'#E7E7E7' if t == 'TERMINAL' else 'transparent'}", t)
                       for t in ("PROBLEMS", "OUTPUT", "TERMINAL"))
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.y}px;width:{self.w}px;height:{self.h}px;background:{T_BG};border-radius:14px;overflow:hidden">'
                f'<div style="height:46px;display:flex;flex-direction:row;gap:26px;padding:0 22px;border-bottom:1px solid #2B2B2B">{tabs}</div>'
                f'<div style="padding:16px 22px 0 22px">{rows}</div></div>')


# ---------- the runtime picture ----------
def chipbox(x, y, w, h, text, color, fill="#FFFFFF", fs=20, attrs="", tid=None, bold=True, mono=True, tcolor=None):
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border-radius:10px;background:{fill};border:3px solid {color};display:flex;align-items:center;justify-content:center">'
            + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:{700 if bold else 400};color:{tcolor or color};white-space:nowrap", text) + '</div>')


def soft(color, a=0.10):
    c = color.lstrip("#")
    return f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{a})"


def panel(x, y, w, h, title, color, sub=None, attrs="", tid=None, fs=28):
    """A labelled region of the runtime picture: tinted fill, colored rim, title at its top left."""
    idt = f' id="{tid}"' if tid else ""
    s = (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:18px;background:{soft(color, 0.07)};border:3px solid {color}">'
         + p(f"position:absolute;left:24px;top:14px;font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"position:absolute;left:24px;top:{18 + fs * 1.3:.0f}px;font-family:{SANS};font-size:21px;color:{SUB};white-space:nowrap", sub)
    return s + '</div>'


def loop_icon(cx, cy, r, color=LOOP, attrs="", width=8):
    """A circular arrow: the event loop."""
    import math
    a0, a1 = math.radians(-60), math.radians(240)
    cy = cy + r * math.sqrt(3)  # the large arc's circle sits sqrt(3)*r above the chord's own centre
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    hx, hy = x0, y0
    return (f'<svg{attrs} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 1 1 {x0:.1f},{y0:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="M{hx - 22:.1f},{hy - 4:.1f} L{hx + 2:.1f},{hy + 2:.1f} L{hx - 2:.1f},{hy - 24:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/></svg>')


class TL:
    """A timeline read column by column. lanes: (key, label, color, height, kind) with kind 'stack' (frames
    bottom-up), 'queue' (items top-down) or 'out' (output lines). Column c's contents enter on step order0 + c."""
    def __init__(self, x, y, colw, ncol, lanes, labw=170, heads=None, gap=10, fs=19, order0=1, headh=44):
        self.x, self.y, self.colw, self.ncol, self.lanes, self.labw, self.gap, self.fs, self.order0 = x, y, colw, ncol, lanes, labw, gap, fs, order0
        self.heads = heads or [str(k + 1) for k in range(ncol)]
        self.headh = headh
        self.ly, yy = {}, y + headh + 8
        for key, label, color, h, kind in lanes:
            self.ly[key] = (yy, h, color, kind, label)
            yy += h + gap
        self.h = yy - y - gap
        self.items = []

    def cx(self, c):
        return self.x + self.labw + c * self.colw

    def frame(self):
        s = []
        for key, (yy, h, color, kind, label) in self.ly.items():
            s.append(f'<div style="position:absolute;left:{self.x + self.labw - 6}px;top:{yy}px;width:{self.ncol * self.colw + 6}px;height:{h}px;border-radius:12px;background:{soft(color, 0.07)}"></div>')
            lines = label.split("\n")
            s.append(p(f"position:absolute;left:{self.x}px;top:{yy + h / 2 - len(lines) * 16:.0f}px;width:{self.labw - 20}px;font-family:{SANS};font-size:24px;font-weight:900;line-height:32px;color:{color};white-space:nowrap", "<br>".join(e(l) for l in lines)))
        for c, hd in enumerate(self.heads):
            s.append(p(f"position:absolute;left:{self.cx(c)}px;top:{self.y}px;width:{self.colw - 6}px;text-align:center;font-family:{SANS};font-size:22px;font-weight:700;color:{GRAY};white-space:nowrap", hd))
            if c:
                s.append(f'<div style="position:absolute;left:{self.cx(c) - 3}px;top:{self.y + self.headh}px;width:0;height:{self.h - self.headh}px;border-left:2px dashed #D6D2C8"></div>')
        return "".join(s)

    def put(self, c, key, texts, color=None, fill=None, tcolor=None, order=None):
        """texts: list; for a stack lane bottom item first."""
        yy, h, lc, kind, _ = self.ly[key]
        col = color or lc
        od = self.order0 + c if order is None else order
        at = fade(od)
        x = self.cx(c) + 4
        w = self.colw - 14
        ch = self.fs * 1.75
        s = []
        if kind == "out":
            for k, t in enumerate(texts):
                s.append(p(f"position:absolute;left:{x}px;top:{yy + 10 + k * self.fs * 1.5:.0f}px;width:{w}px;font-family:{MONO};font-size:{self.fs + 1}px;font-weight:700;color:{tcolor or INK};white-space:nowrap;text-align:center", e(t), at))
        else:
            for k, t in enumerate(texts):
                ty = yy + h - 8 - (k + 1) * (ch + 6) if kind == "stack" else yy + 8 + k * (ch + 6)
                f_ = fill or (soft(col, 0.16) if kind == "stack" else "#FFFFFF")
                s.append(chipbox(x, ty, w, ch, e(t), col, f_, self.fs, at, tcolor=tcolor))
        return "".join(s)

    def band(self, c, order, color=TEAL):
        """A tint over column c on its step (the column being read)."""
        return tint(order, self.cx(c) - 6, self.y + self.headh - 4, self.colw, self.h - self.headh + 8, color, 0.10, 10)


def rule(x, y, w, text, color, attrs="", fs=32, sub=None):
    s = (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:24px 32px;border-left:10px solid {color};background:#FFFFFF;border-radius:0 16px 16px 0">'
         + p(f"font-size:{fs}px;font-weight:700;line-height:1.45;color:{INK}", text))
    if sub:
        s += p(f"margin-top:8px;font-size:24px;line-height:1.5;color:{SUB}", sub)
    return s + '</div>'


def table(x, y, cols, rows, fs=24, head_bg="#EFEDE7", attrs="", rowh=None, tid=None, colors=None):
    """cols: (title, width). rows: list of cell html. colors: per-column header color."""
    idt = f' id="{tid}"' if tid else ""
    hd = "".join(p(f"width:{w}px;flex:none;box-sizing:border-box;padding:14px 20px;font-size:{fs}px;font-weight:900;color:{(colors or {}).get(k, INK)};white-space:nowrap", t) for k, (t, w) in enumerate(cols))
    body = ""
    for r in rows:
        body += (f'<div style="display:flex;flex-direction:row;border-top:2px solid {LINE};{f"height:{rowh}px;" if rowh else ""}align-items:center">'
                 + "".join(f'<div style="width:{w}px;flex:none;box-sizing:border-box;padding:12px 20px;font-size:{fs}px;line-height:1.45;color:{INK}">{cell}</div>' for (t, w), cell in zip(cols, r)) + '</div>')
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;background:#FFFFFF;border-radius:16px;overflow:hidden;border:2px solid {LINE}">'
            f'<div style="display:flex;flex-direction:row;background:{head_bg}">{hd}</div>{body}</div>')


def mc(t, color=INK, fs=None):
    """Inline code in a table cell or sentence."""
    fz = f"font-size:{fs}px;" if fs else ""
    return f'<span style="font-family:{MONO};{fz}font-weight:700;color:{color}">{e(t)}</span>'


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
