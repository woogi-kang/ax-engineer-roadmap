"""Generates every slide of the deck "전역 상태 관리 (Context, Zustand)" (Next.js 16강) and slides/deck.json.

Story: at the end of 108 each menu card counts its own cups with useState, so the menu bar in app/layout.tsx cannot
show the cart. 89 lifted state to the nearest parent; in Next that parent is the layout, a server component (useState
stops the build, LayoutProps only has children). Part 1 solves it with a Context and shows its limit in the Console (one
cup re-renders every QtyButton), then the big picture: one store outside the components, each one picking its value.
Part 2 installs zustand and writes create(); part 3 reads set, the selector and two Console runs (picked values vs the
whole store). Part 4 wraps the store in persist (the "cart" key, F5 keeps 3 cups). Part 5 moves the store into Next:
one server answers everyone, a module store keeps 하늘's mocha for 바다 (next start log), createStore in a function, the
CartStoreProvider, one store per request, the server HTML always 0 cups, the hydration error of 91's way (reading
localStorage while drawing), and skipHydration with rehydrate() in useEffect (0, 0, 3, 3). Part 6 compares props,
Context and Zustand, and 91's code with persist. Part 7: useCartStore outside the Provider, a selector that returns a new
object, a forgotten rehydrate(). Part 8: the /cart page and moving to it without a reload.

Browser pictures and Console lines are real: tools/demo.js runs each state of tools/pages/ under `next dev` and drives
Chromium (tools/out/res.json, tools/out/shots/). Terminal lines (npm install, next build, next start, tsc, the server
errors) are the lines the README session printed (copied into res.json under caps). Zustand 5.1.0 did not give a
hydration error when skipHydration was left out, so the deck shows the hydration error with 91's approach, as the
README does, and has no "remove skipHydration" scene.

Layout rules (same frame as 103):
1. one focal object per slide (the code, the screen, the Console or the diagram); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: server and layout slate, the browser green, the Zustand store teal,
   Context purple, 89's props magenta, localStorage blue, errors red, "drawn again" orange
5. a comparison changes one thing (Context vs selector, selector vs the whole store, with and without rehydrate)
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left.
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
SP = RES["steps"]
CAP = RES["caps"]
CSSW = 640
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
SRV, BRW, STO, CTX, PROPS, LSC, ERRC, HOT = SLATE, GR, TEAL, PUR, MAG, BL, RED, OR   # one color per role
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴이 수강생 화면과 조금 다를 수 있어요)."
CUT = " 카드 사진은 가운데를 잘라 메뉴 줄과 잔 수만 보이게 했어요."
TERM = " 터미널 줄은 그 명령이 Node.js 26.14.0에서 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요."
CONS = " Console 줄은 그때 Chromium이 찍은 실제 메시지를 옮겨 그린 그림이에요(개발 서버라 줄마다 두 번씩 찍혀요)."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
OVL = " 오류 창은 Next.js 개발 서버가 브라우저에 띄운 실제 화면을 잘라 넣었어요."

exec(open(os.path.join(HERE, "base.py")).read())
KW.update({"type", "typeof", "new", "throw", "undefined"})


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def S(c, t):
    return f'<span style="color:{SY[c]}">{e(t)}</span>'


def code_card(x, y, w, lines, fs=30, attrs="", title="page.tsx", lang="TSX", path=None):
    """A dark editor box whose lines are given as HTML (for code morphs). Returns (html, height, line center)."""
    lh = fs * 1.55
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:36px;font-family:{MONO};font-size:{fs}px;white-space:pre;color:{SY["punc"]}"><span style="white-space:pre">{l or "&#160;"}</span></div>' for l in lines)
    tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
           f'<div style="height:{ED_TABH - 8}px;min-width:280px;box-sizing:border-box;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
           + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3E9FD6", lang) + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(title)) + '</div>'
           + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(path or "")) + '</div>')
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def shot_img(x, y, w, shot, crop, attrs="", shadow=True):
    """A cut of a screenshot (crop in screenshot px, the shots are 2x). Returns (html, height)."""
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    sh = "box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12);" if shadow else ""
    return f'<img{attrs} src="{img_uri(os.path.join(SHOTS, shot + ".png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;{sh}">', h


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, mono_title=False):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO if mono_title else SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


def F(state, f):
    return RES["files"][state][f].rstrip("\n").split("\n")


def ed(state, f, left=96, top=196, w=1100, fs=22, a=None, b=None, lines=None, **kw):
    ls = lines if lines is not None else F(state, f)[a:b]
    name = f.split("/")[-1]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, ls, fname=name, fs=fs, start=kw.pop("start", (a or 0) + 1), path=kw.pop("path", "next-cafe › " + " › ".join(f.split("/"))), **kw)


def tlines(text, keep_from=None, keep_to=None, drop=()):
    """Lines of a real output, from the first line holding keep_from to the line holding keep_to (inclusive)."""
    ls = text.split("\n")
    a = next(i for i, l in enumerate(ls) if keep_from in l) if keep_from else 0
    b = next(i for i, l in enumerate(ls) if keep_to in l) + 1 if keep_to else len(ls)
    return [l for l in ls[a:b] if not any(d in l for d in drop)]


def rows_of(lines, cmd=None):
    r = [("cmd", cmd)] if cmd else []
    for l in lines:
        k = "ok" if l.startswith("✓") else ("err" if (l.startswith("⨯") or l.startswith("Error") or "error TS" in l or l.startswith("TypeError")) else ("dim" if l.startswith(("  ", ">", "(")) else "out"))
        r.append((k, l.replace("\t", "   ")))
    return r


def trunc(rows, w, fs):
    """Terminal rows cut with … where a line is wider than the window (the terminal would wrap it)."""
    room = w - 48
    out = []
    for k, l in rows:
        pre = tw("$ ", fs) if k == "cmd" else 0
        if tw(l, fs) + pre > room:
            while l and tw(l + "…", fs) + pre > room:
                l = l[:-1]
            l = l + "…"
        out.append((k, l))
    return out


def cons(x, y, w, rows, fs=22, attrs="", tid=None, tab="Console"):
    """Chrome's Console tab, light. rows: (kind, text) with kind info | error | hot (an orange band: drawn again) |
    ghost (a gray line that is not there). Returns (html, height, row center function)."""
    lh = fs * 1.45 + 16
    out = []
    for kind, text in rows:
        bg, col, bd = {"error": ("#FCEBEB", "#C5221F", "#F5C6C6"), "hot": ("#FFF1DC", "#7A4A00", "#F2D9B0"), "ghost": ("#FFFFFF", "#B8BCC4", "#E8EAED")}.get(kind, ("#FFFFFF", "#1F1F1F", "#E8EAED"))
        ic = '<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:16px;font-weight:900;line-height:22px;text-align:center;margin-right:12px;flex:none">✕</span>' if kind == "error" else ""
        deco = "text-decoration:line-through;" if kind == "ghost" else ""
        out.append(f'<div style="height:{lh:.0f}px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;padding:0 18px;background:{bg};border-bottom:1px solid {bd}">{ic}'
                   + p(f"flex:1;font-family:{MONO};font-size:{fs}px;line-height:1.45;color:{col};white-space:nowrap;overflow:hidden;{deco}", e(text)) + '</div>')
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == tab else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == tab else '3px solid transparent'}", t) for t in ("Elements", "Console", "Application"))
    h = int(48 + len(rows) * round(lh))
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;box-sizing:border-box;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>' + "".join(out) + '</div>'), h, (lambda i: y + 48 + i * round(lh) + lh / 2)


class Cut:
    """A browser window showing bands of one real screenshot (css px ranges), with a torn gap between them, so the
    menu bar and a card's cup count fit on a slide. pt(x, y) maps a page point onto the slide."""
    def __init__(self, left, top, w, shot, segs, url="localhost:3000/menu", gap=30, attrs="", tid=None):
        self.left, self.top, self.w, self.shot, self.segs, self.url, self.gap = left, top, w, shot, segs, url, gap
        self.s = w / CSSW
        y, self.map = top + BAR, []
        for a, b in segs:
            self.map.append((a, b, y))
            y += (b - a) * self.s + gap
        self.h = int(y - gap - top)
        self.attrs, self.tid = attrs, tid

    def pt(self, x, y):
        for a, b, yy in self.map:
            if a <= y <= b:
                return self.left + x * self.s, yy + (y - a) * self.s
        raise ValueError(y)

    def rect(self, r, pad=6):
        x, y = self.pt(r[0], r[1])
        return x - pad, y - pad, r[2] * self.s + 2 * pad, r[3] * self.s + 2 * pad

    def html(self, extra=""):
        idt = f' id="{self.tid}"' if self.tid else ""
        parts = []
        for k, (a, b, yy) in enumerate(self.map):
            uri = img_uri(os.path.join(SHOTS, self.shot + ".png"), (0, int(a * 2), CSSW * 2, int(b * 2)))
            parts.append(f'<img src="{uri}" style="position:absolute;left:0;top:{yy - self.top:.0f}px;width:{self.w}px;height:{(b - a) * self.s:.0f}px">')
            if k + 1 < len(self.map):
                gy = yy - self.top + (b - a) * self.s
                parts.append(f'<div style="position:absolute;left:0;top:{gy:.0f}px;width:{self.w}px;height:{self.gap}px;background:repeating-linear-gradient(135deg,#ECE9E1 0 10px,#F6F5F1 10px 20px)"></div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                + '</div>' + "".join(parts) + extra + '</div>')


def dom(st):
    return SP[st]["dom"]


def cartlink(st):
    return next(a["rect"] for a in dom(st)["a"] if a["text"].startswith("장바구니"))


def qtyspan(st, k=0):
    return [s_["rect"] for s_ in dom(st)["span"] if s_["text"].endswith("잔") and s_["rect"][2] > 0][k]


def clog(st):
    """The Console lines of a step: logs and errors, in order."""
    return [m["text"] for m in SP[st].get("console", []) if m["type"] in ("log", "error", "pageerror")]


def tree(x, y, rows, fs=26, lh=54, attrs=""):
    """A component tree drawn as text rows: (depth, name, color, note, note color, id)."""
    out = []
    for k, r in enumerate(rows):
        d, name, col, nt, ncol, tid = (list(r) + [None, None, None])[:6]
        idt = f' id="{tid}"' if tid else ""
        pre = ("└─ " if d else "")
        out.append(f'<div{idt} style="position:absolute;left:{x + max(0, d - 1) * 44}px;top:{y + k * lh}px;height:{lh}px;display:flex;flex-direction:row;align-items:center;gap:18px;white-space:nowrap">'
                   + p(f"font-family:{MONO};font-size:{fs}px;color:{GRAY}", pre) + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{col}", e(name))
                   + (p(f"font-size:{fs - 3}px;font-weight:700;color:{ncol or SUB}", e(nt)) if nt else "") + '</div>')
    return f'<div{attrs}>' + "".join(out) + '</div>'


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
