"""Generates every slide of the deck "Next.js 17: TanStack Query 1, 읽기와 캐시" (110) and slides/deck.json.

Story: 109 put the cart in Zustand; the browser owns it. The order list lives on the server (data/orders.json) and
changes when other customers order, so the screen only holds a copy. Part 1 opens /orders written the 92 way (one
useEffect fetch): a new order stays hidden until F5, and the full useEffect version needs four states, try/catch/finally
and setInterval. Part 2 installs TanStack Query, wraps the app in Providers and reads GET /api/orders with useQuery
every 5 s. Part 3 takes the pieces one by one (QueryClient once, queryKey, queryFn, the three branches, dataUpdatedAt,
the first HTML). Part 4 is the cache: fresh and stale, staleTime 60 s, refetchInterval 5 s in the dev log, one request
for one key, three retries. Part 5 opens the Devtools and shows that build leaves them out. Part 6 compares useEffect,
server components and Zustand. Part 7 is the traps, part 8 a counter tablet and the interval to pick.

Every terminal line is what the command printed (tools/out/res.json from tools/demo.js: Next.js 16.5.1, React 19.3.1,
@tanstack/react-query 5.108.7, Node.js 26.14.0). The servers ran on port 3110 of a shared machine; the slides print
3000, the port the students use, and ~/next-cafe for the project folder. Browser pictures are real Chromium screenshots
of that project. The npm install output is the one the README session recorded.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, as summarised in tools/DESIGN.md):
1. one focal object per slide (the code, the screen, the diagram or the log); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: browser green, Next server blue, QueryClient cache teal, useQuery and queryKey
   orange, refetch magenta, stale gray, Zustand purple, useEffect slate, error red
5. a comparison changes one thing (useEffect vs useQuery, staleTime 60 s vs 0, dev vs build)
6. motion has a cause: a refetch travels along its path, a new order appears after the 5 s tick
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax and new tools get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))


def _fix(v):
    """The port and the folder the slides show (see the docstring)."""
    if isinstance(v, str):
        for a in ("/home/user/w/shared/d110", "/home/claude/w/d110"):
            v = v.replace(a, "~/next-cafe")
        return v.replace(":3110", ":3000").replace("-p 3110", "-p 3000")
    if isinstance(v, list):
        return [_fix(x) for x in v]
    if isinstance(v, dict):
        return {k: _fix(x) for k, x in v.items()}
    return v


RES = _fix(json.load(open(os.path.join(HERE, "out", "res.json"))))
NPMI = open(os.path.join(HERE, "out", "npm-install.txt")).read()
SHOTS = os.path.join(HERE, "out", "shots")
SP = RES["steps"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
# one color per role on every slide
BRW, SRV, CACHE, QRY, REF, OLD, ZUS, EFF, ERRC = GR, BL, TEAL, OR, MAG, GRAY, PUR, SLATE, RED
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev나 npm start로 띄우고 실제 Chromium에서 찍은 캡처예요(시각은 찍은 때의 서울 시각이라 수강생 화면과 달라요)."
TERM = " 터미널 줄은 Node.js 26.14.0에서 실제로 찍힌 줄을 옮겼고(포트는 3000으로 바꿔 적었어요), 터미널 창은 그림이에요."
TSC = " 오류 메시지는 같은 파일을 TypeScript 5.9.3(tsc)으로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
OVL = " 오류 창은 Next.js 개발 서버가 브라우저에 띄운 실제 화면을 잘라 넣었어요."
DTL = " Devtools 패널은 브라우저에서 실제로 연 화면을 잘라 넣었어요."

exec(open(os.path.join(HERE, "base.py")).read())


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None, size=52):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{int(size * 0.54)}px;font-weight:900;line-height:{size}px;text-align:center", str(n), fade(order) if order else "")


def shot_img(x, y, w, shot, crop, attrs="", shadow=True, scale=2):
    """A cut of a screenshot (crop in screenshot px). Returns (html, height)."""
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


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


def F(f):
    return RES["files"][f].rstrip("\n").split("\n")


def V(var, f):
    """A file of tools/variants/VAR (as demo.js applied it, or straight from the folder for one it did not run)."""
    t = RES["variants"].get(var + ":" + f) or open(os.path.join(HERE, "variants", var, f)).read()
    return t.rstrip("\n").split("\n")


def ed(f, left=96, top=196, w=1100, fs=22, a=None, b=None, lines=None, **kw):
    ls = lines if lines is not None else F(f)[a:b]
    name = f.split("/")[-1]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 16)
    return Ed(left, top, w, ls, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", "next-cafe › " + " › ".join(f.split("/"))), **kw)


def rows_of(lines, cmd=None):
    r = [("cmd", cmd)] if cmd else []
    for l in lines:
        k = "ok" if l.startswith("✓") else ("err" if (l.startswith("⨯") or l.startswith("Error") or "error TS" in l or l.startswith("Failed")) else ("dim" if l.startswith(">") else "out"))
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


def logl(lines, needle):
    return [x for x in lines if needle in x["l"]]


def short(l):
    """A dev log line without the timing breakdown in brackets."""
    return re.sub(r" \(next\.js:.*\)$", "", l.strip())


def dom(st):
    return SP[st]["dom"]


def domp(st, text, kinds=("p", "h1", "li", "a")):
    return next(x["rect"] for k in kinds for x in dom(st).get(k, []) if x["text"].startswith(text))


def timeof(st):
    m = re.search(r"(오[전후] \d+:\d\d:\d\d)에 받아 왔어요", SP[st]["text"])
    return m.group(1) if m else ""


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
