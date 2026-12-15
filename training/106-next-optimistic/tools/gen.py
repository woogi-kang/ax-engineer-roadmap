"""Generates every slide of the deck "Next.js 13: useOptimistic와 useTransition" (106) and slides/deck.json.

Story: 105 left the admin list with a 품절 word nobody can press. Part 1 makes it a button that calls a Server Action in
onClick; the action is slowed to 2 s on purpose, so the button sits still for 2.4 s, and a second click (because nothing
moved) ends with the same 품절 the manager wanted to change. The big picture: show first, settle later. Part 2 builds the
smallest version (toggleMenuSoldOut, toggleSoldOut, a button that draws its props) and reads the server log and the one
response that carries the new list. Part 3 wraps the call in startTransition (isPending, 저장하는 중, one action at a time).
Part 4 adds useOptimistic (the two values, set inside the transition, the timeline, why the second click flips the value on
screen, the final SoldOutToggle). Part 5 throws on purpose: 500, menus.json untouched, the button goes back by itself.
Part 6 compares the 105 form and the 106 button. Part 7: "use client" missing, the data file imported into the button,
e.message gone after next build. Part 8: a menu removed meanwhile, the customer's /menu, why it is worth it at 61 ms.

Every browser picture is a real Chromium (Playwright) screenshot of next-cafe under `next dev` (or `next start` for the
production scene) taken by tools/demo.js at a fixed time after a real click; every time on a slide is measured from that
click (tools/out/res.json). Every terminal line is what the dev server printed in the same run. The 2 s wait is the line the
lecture types into the Server Action. The Network panel and the editor are drawn after the real values.

Layout rules (tools/DESIGN.md, as deck 103 applies them):
1. one focal object per slide (the screen, the timeline, the code or the log); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: server and Server Action blue, props (what the server gave) slate, useTransition
   and isPending purple, useOptimistic teal, menus.json orange, failure red, 105's form magenta
5. a comparison changes one thing (props only, + useTransition, + useOptimistic; the right flip and the wrong flip)
6. motion has a cause: a request travels, a label changes when the answer comes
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
SC = RES["scenes"]
VW = 760
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
SRV, PROPS, PEND, OPT, FILEC, ERRC, FORMC = BL, SLATE, PUR, TEAL, OR, RED, MAG   # one color per role on every slide
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 버튼을 눌러 찍은 캡처예요. 시간은 누른 순간부터 잰 값이고 컴퓨터마다 조금 달라요."
TERM = " 터미널 줄은 같은 실행에서 개발 서버가 실제로 찍은 줄이에요(Next.js 16.5.1, React 19.3.1, Node.js 26.14.0). 터미널 창은 그림이에요."
DLY = " 2초는 실습에서 Server Action에 넣는 지연 줄(setTimeout 2000) 그대로예요."
NET = " Network 칸은 Chromium이 그때 보내고 받은 실제 값을 옮겨 그린 그림이에요."
OVL = " 오류 창은 개발 서버가 브라우저에 띄운 실제 화면을 잘라 넣었어요."
EDIT = " 편집기 모양은 VS Code를 따라 그린 그림이고, 코드는 실제로 돌린 파일 그대로예요."

exec(open(os.path.join(HERE, "base.py")).read())
CTL.update({"await", "try", "catch", "throw"})
KW.update({"async", "type", "new"})


def sec_(t):
    return f"{t / 1000:.2f}초"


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


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


def F(key):
    return RES["files"][key].rstrip("\n").split("\n")


def idx(lines, needle, nth=0):
    return [k for k, l in enumerate(lines) if needle in l][nth]


def ed(path_, lines, start=1, left=96, top=196, w=1100, fs=24, **kw):
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 16)
    name = path_.split("/")[-1]
    return Ed(left, top, w, lines, fname=name, fs=fs, start=start, path=kw.pop("path", "next-cafe › " + " › ".join(path_.split("/"))), **kw)


def rows_of(lines, cmd=None):
    r = [("cmd", cmd)] if cmd else []
    for l in lines:
        k = "err" if (l.startswith("⨯") or l.startswith("Error")) else ("ok" if l.startswith("✓") else ("dim" if l.lstrip().startswith(("Cache", "└─")) and False else "out"))
        r.append((k, l))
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


def homepath(s):
    return s.replace("/home/user/w/shared/d106", "~/next-cafe").replace("/home/claude/w/d106", "~/next-cafe")


def dev(scene, a=None, b="└─", drop=("GET /admin", "GET /api", "[browser]", "Read more")):
    """Lines of a scene's dev log from the first line holding a (or the first action line) to the last line holding b."""
    ls = [homepath(l) for l in SC[scene]["dev"].rstrip("\n").split("\n")]
    if a is None:
        a = next(x for x in ("품절 바꾸기 시작", "⨯ Error") if any(x in l for l in ls))
    i = next(k for k, l in enumerate(ls) if a in l)
    j = max(k for k, l in enumerate(ls) if b in l) + 1
    return [l for l in ls[i:j] if not any(d in l for d in drop)]


def unmoji(s):
    """Chromium handed the response body over as UTF-8 bytes read one by one; put the Korean back."""
    b = bytearray()
    for ch in s:
        try:
            b += ch.encode("cp1252")
        except UnicodeEncodeError:
            b.append(ord(ch) & 0xFF)
    return b.decode("utf8", errors="replace")


def ev_t(scene, k=0):
    return SC[scene]["events"][k]["t"]


def req(scene, k=0):
    return SC[scene]["requests"][k]


# ---------- the admin list in the screenshots (css px of the 760 wide page) ----------
ROW_TOP, ROW_H = 222, 53
RX0, RX1 = 28, 460
# where the parts of a row sit (css px: left, right, top, bottom from the row top), measured on the screenshots
PARTS = {"품절": (289, 339, 16, 44), "판매 중": (289, 356, 16, 44), "저장하는 중": (364, 432, 21, 39), "저장하는 중/품절": (347, 415, 21, 39)}


def rbox(order, x, y_img, w, part, color, x0=None, x1=None, pad=5):
    """A box round one part of a row cut drawn at (x, y_img), w wide."""
    x0 = RX0 if x0 is None else x0
    x1 = RX1 if x1 is None else x1
    s = w / (x1 - x0)
    a, b, c, d = PARTS[part]
    return box(order, x + (a - x0) * s - pad, y_img + c * s - pad, (b - a) * s + 2 * pad, (d - c) * s + 2 * pad, color, 4, 10)


def row_img(shot, i, x, y, w, x0=None, x1=None, attrs="", tid=None, extra=0):
    """One row of the admin list (row i) cut out of a screenshot, drawn w px wide. Returns (html, height)."""
    x0 = RX0 if x0 is None else x0
    x1 = RX1 if x1 is None else x1
    crop = (x0 * 2, (ROW_TOP + ROW_H * i) * 2, x1 * 2, (ROW_TOP + ROW_H * (i + 1) + extra) * 2 + 2)
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    idt = f' id="{tid}"' if tid else ""
    return (f'<img{idt}{attrs} src="{img_uri(os.path.join(SHOTS, shot + ".png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:10px;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 12px 30px rgba(29,35,48,0.10)">', h)


def rscale(w, x0=None, x1=None):
    """slide px per css px of a row cut drawn w wide"""
    return w / ((RX1 if x1 is None else x1) - (RX0 if x0 is None else x0))


def frame(x, y, w, shot, i, when, color=INK, order=None, tid=None, x0=None, x1=None, extra=0, fs=26, attrs=""):
    """A time label over one row cut: a frame of a timeline. Returns (html, height)."""
    at = (rise(order) if order else "") + attrs
    im, h = row_img(shot, i, 0, fs + 18, w, x0, x1, extra=extra)
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{fs + 18 + h}px">'
            + p(f"position:absolute;left:0;top:0;font-size:{fs}px;line-height:1.1;font-weight:900;color:{color};white-space:nowrap", when) + im + '</div>', fs + 18 + h)


def axis(x1, x2, y, ticks, order=None, color=GRAY, unit_ms=None):
    """A time line from x1 to x2 with ticks [(ms, text)]: unit_ms is the time at x2."""
    at = WIPE(order) if order else ""
    s = (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
         f'<path d="M{x1},{y} L{x2},{y}" stroke="{color}" stroke-width="4" fill="none"/><path d="M{x2 - 14},{y - 9} L{x2},{y} L{x2 - 14},{y + 9}" stroke="{color}" stroke-width="4" fill="none"/>')
    for ms, _t in ticks:
        xx = x1 + (x2 - x1 - 20) * ms / unit_ms
        s += f'<path d="M{xx:.0f},{y - 12} L{xx:.0f},{y + 12}" stroke="{color}" stroke-width="4"/>'
    s += '</svg>'
    for ms, t in ticks:
        xx = x1 + (x2 - x1 - 20) * ms / unit_ms
        s += p(f"position:absolute;left:{xx:.0f}px;top:{y + 18}px;transform:translateX(-50%);font-family:{MONO};font-size:21px;color:{SUB};white-space:nowrap", t, fade(order) if order else "")
    return s


def bar(x1, x2, y, h, color, text, order=None, tc="#FFFFFF", fs=21, attrs=""):
    at = (WIPE(order) if order else "") + attrs
    return p(f"position:absolute;left:{x1:.0f}px;top:{y:.0f}px;width:{max(x2 - x1, 10):.0f}px;height:{h}px;box-sizing:border-box;padding-left:14px;border-radius:10px;background:{color};font-family:{SANS};font-size:{fs}px;font-weight:700;line-height:{h}px;color:{tc};white-space:nowrap;overflow:hidden", text, at)


def netpanel(x, y, w, title, sections, attrs="", fs=20, kw=250):
    """Chrome's Network tab for one request, light. sections: (heading, [(name, value html)] or [value html]).
    Returns (html, height, list of the y centres of every item, in order)."""
    rows, ys, yy = [], [], 48 + 56
    for head_, items in sections:
        rows.append(p(f"position:absolute;left:0;top:{yy + 8}px;width:{w}px;box-sizing:border-box;height:38px;padding-left:18px;background:#F1F3F4;font-family:{SANS};font-size:{fs}px;font-weight:700;line-height:38px;color:#1F1F1F", "▾ " + e(head_)))
        yy += 52
        for it in items:
            if isinstance(it, tuple):
                rows.append(p(f"position:absolute;left:30px;top:{yy}px;width:{kw}px;height:40px;font-family:{MONO};font-size:{fs}px;line-height:40px;color:#5F6368;white-space:nowrap", e(it[0]) + ":")
                            + p(f"position:absolute;left:{36 + kw}px;top:{yy}px;width:{w - kw - 60}px;height:40px;font-family:{MONO};font-size:{fs}px;line-height:40px;color:#1F1F1F;white-space:nowrap;overflow:hidden", it[1]))
            else:
                rows.append(p(f"position:absolute;left:30px;top:{yy}px;width:{w - 60}px;height:40px;font-family:{MONO};font-size:{fs}px;line-height:40px;color:#1F1F1F;white-space:nowrap;overflow:hidden", it))
            ys.append(y + yy + 20)
            yy += 40
    h = yy + 18
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Network' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Network' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Network"))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>'
            + p(f"position:absolute;left:18px;top:60px;font-family:{MONO};font-size:{fs + 1}px;font-weight:700;color:#1F1F1F;white-space:nowrap", title) + "".join(rows) + '</div>'), h, ys


def srcview(x, y, w, lines, url, attrs="", fs=22, marks=()):
    """The browser's view-source page, light. marks: (line index, text, color, order)."""
    lh = fs * 1.6
    rows = []
    for k, l in enumerate(lines):
        t = e(l).replace(" ", "&#160;")
        t = re.sub(r"(&lt;/?)([a-z0-9]+)", lambda m: m.group(1) + f'<span style="color:#881280">{m.group(2)}</span>', t)
        for (mk, word, col, order) in marks:
            if mk == k:
                c_ = col.lstrip("#")
                rgba = f"rgba({int(c_[0:2], 16)},{int(c_[2:4], 16)},{int(c_[4:6], 16)},0.22)"
                w_ = e(word).replace(" ", "&#160;")
                t = t.replace(w_, f'<span{MARK(order)} style="background:{rgba};border-radius:4px;box-shadow:0 0 0 3px {col}">{w_}</span>', 1)
        rows.append(p(f"height:{lh:.0f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.0f}px;white-space:pre;color:#1F1F1F", t))
    h = int(BAR + 24 + len(lines) * lh + 20)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap", e(url))
            + f'</div><div style="padding:24px 26px 0 26px">' + "".join(rows) + '</div></div>'), h


def table(x, y, w, cols, rows_, order=None, rh=84, hh=74, fs=27, colors=None, mono_first=False, stagger=80):
    """A plain table: cols [(title, width)], rows_ [[cell html]]. colors: per column text color."""
    out = []
    hd = "".join(p(f"width:{cw}px;flex:none;padding-left:{24 if k == 0 else 0}px;box-sizing:border-box;font-size:{fs}px;font-weight:700;color:{(colors or [SUB] * len(cols))[k] if k else SUB}", t) for k, (t, cw) in enumerate(cols))
    out.append(f'<div style="height:{hh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE};background:#EFECE4">{hd}</div>')
    for r_ in rows_:
        cells = "".join(p(f"width:{cw}px;flex:none;padding-left:{24 if k == 0 else 0}px;padding-right:16px;box-sizing:border-box;font-size:{fs}px;line-height:1.35;color:{SUB if k == 0 else INK};word-break:keep-all{';font-family:' + MONO if (k == 0 and mono_first) else ''}", r_[k]) for k, (t, cw) in enumerate(cols))
        out.append(f'<div style="height:{rh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
    at = STAGGER(order, stagger) if order else ""
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
