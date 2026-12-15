"""Generates every slide of the deck "Next.js 18: TanStack Query 2, 쓰기와 서버에서 미리 받기" (111) and slides/deck.json.

Story: 110 left a read-only board (/orders) that refetches every 5 s. Part 1: to mark an order done the shop types
curl; a button that only calls the API changes the file but not the screen (the ["orders"] cache never hears of it);
the big picture of reading (useQuery), writing (useMutation + invalidateQueries) and prefetching on the server.
Part 2 puts PATCH into useMutation and mutate(o.id) (the button waits, then the list is still 준비 중), adds one
onSuccess line, and reads the dev terminal (PATCH, then GET). Part 3: mutationFn and patchOrderStatus, isPending with
variables (only the pressed row), the order of one click as the browser logged it, /orders sharing the key, and the
shape of onSuccess (returning the promise keeps the button waiting; a block body lets it flip back for a moment).
Part 4 prefetches on the server: the empty <ul> without it, prefetchQuery + dehydrate + HydrationBoundary, curl
counting the rows, staleTime keeping the browser from fetching again, getOrders on the server, connection() and the ◐
route, loading.tsx's text arriving first. Part 5 compares useOptimistic with onMutate, three ways to write, and the
first screen with and without prefetch. Part 6: fetchOrders in the server prefetch, mismatched keys, a key typo in
invalidateQueries, connection() without loading.tsx. Part 7: isError after a 404, the kitchen tablet and the counter,
npm start serving new orders. Then the trouble table, when to use what, and a one-page summary.

Every browser picture is a real Chromium screenshot of next-cafe under `next dev` (tools/demo.js writes
tools/out/res.json and tools/out/shots). Timelines are what an init script in that page logged with performance.now().
Terminal lines are the dev server's own lines or real curl and build output (tools/out/caps keeps the build and start
outputs of the earlier run). Versions: Next.js 16.5.1, React 19.3.1, @tanstack/react-query 5.108.7, Node.js 26.14.0.

Layout rules (Stageshow skill: one focal object per slide, labels on the subject, say it once, one color per role):
reading and the ["orders"] cache blue, writing (useMutation, PATCH) orange, invalidate and the GET it starts teal,
the server (prefetch, dehydrate, the first HTML) purple, a finished order green, errors red.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left. No typing effect.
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
CAPS = os.path.join(HERE, "out", "caps")
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
READ, WRITE, INV, SRV, OKC, ERRC = BL, OR, TEAL, PUR, GR, RED   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 코드를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요). 주소 칸은 README와 같게 3000번으로 적었어요."
TERM = " 터미널 줄은 그 명령이 Node.js 26.14.0에서 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요."
DEVL = " dev 터미널 줄은 그때 next dev가 실제로 찍은 줄이에요. 글꼴 파일 경고 줄은 줄였어요."
TLOG = " 시간 기록은 실제 Chromium에서 버튼을 누르고, 페이지에 넣은 기록 코드가 performance.now()로 fetch와 화면 글자가 바뀐 때를 적은 값이에요. 누른 순간이 0ms예요. 밀리초는 그 실행의 값이라 돌릴 때마다 조금 달라요."
HOLD = " 짧은 순간을 사진으로 남기려고 Playwright로 {what} 요청을 {ms}초 늦춰 보냈어요. 늦춘 것 말고는 같은 코드예요."


def caps(name):
    return open(os.path.join(CAPS, name), encoding="utf8").read()


exec(open(os.path.join(HERE, "base.py")).read())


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


def F(f):
    return RES["files"][f].rstrip("\n").split("\n")


def ed(f, left=96, top=196, w=1100, fs=22, a=None, b=None, lines=None, **kw):
    ls = lines if lines is not None else F(f)[a:b]
    fname = f.split(":")[-1]
    name = fname.split("/")[-1]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, ls, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", "next-cafe › " + " › ".join(fname.split("/"))), **kw)


def rows_of(lines, cmd=None):
    r = [("cmd", cmd)] if cmd else []
    for l in lines:
        k = "ok" if l.startswith("✓") else ("err" if (l.startswith("⨯") or l.startswith("Error") or "TypeError" in l or l.startswith("Failed")) else ("dim" if l.startswith(">") else "out"))
        r.append((k, l.replace("\t", "   ")))
    return r


def trunc(rows, w, fs):
    """Terminal rows cut with … where a line is wider than the window (the terminal would wrap it)."""
    room = w - 84
    out = []
    for k, l in rows:
        pre = tw("$ ", fs) if k == "cmd" else 0
        if tw(l, fs) + pre > room:
            while l and tw(l + "…", fs) + pre > room:
                l = l[:-1]
            l = l + "…"
        out.append((k, l))
    return out


def devlines(text, keep=r"^ (GET|PATCH|POST|DELETE) "):
    """The request lines of a slice of the dev log (the font warnings around them are left out)."""
    return [l for l in text.split("\n") if re.match(keep, l)]


def rect(shot, kind, needle, nth=0):
    hits = [x["rect"] for x in RES["rects"][shot][kind] if needle in x["text"] and x["rect"][2] > 0]
    return hits[nth]


def span(shot, a, b, kind="li"):
    """(x, y, w, h) css box from the first row holding a to the first row holding b."""
    r1, r2 = rect(shot, kind, a), rect(shot, kind, b)
    return [r1[0], r1[1], r1[2], r2[1] + r2[3] - r1[1]]


def ms(t):
    return f"{t:5.0f}ms"


def row1(v, n="1번"):
    return next((x for x in v if x.get("id") == n), None)


def tl(log, rows=("1번",), gap_note=False):
    """A timeline from the page's own log: (ms text, line, kind). kind: click | send | recv | dom."""
    out, last = [], {}
    for t, kind, v in log:
        if kind == "click":
            out.append((ms(t), '1번 줄 "완료로 바꾸기" 누름', "click"))
        elif kind == "send":
            out.append((ms(t), f"fetch {v} 보냄", "send"))
        elif kind == "recv":
            m, u, st = v.split(" ")
            out.append((ms(t), f"{m} {u} 응답 {st}", "recv"))
        elif kind == "dom":
            for n in rows:
                r_ = row1(v, n)
                if r_ is None:
                    continue
                txt = r_["text"]
                if last.get(n) == txt:
                    continue
                if True:
                    out.append((ms(t), f'화면: {n} {"버튼 " if r_["button"] else ""}"{txt}"' if r_["button"] else f"화면: {n} 줄 {txt}", "dom"))
                last[n] = txt
    return out


def logbox(x, y, w, items, fs=22, title="브라우저 기록", attrs="", colors=None, tid=None):
    """A light log panel: time on the left, the event on the right. colors: kind -> color."""
    colors = colors or {"click": INK, "send": WRITE, "recv": WRITE, "dom": OKC}
    lh = fs * 1.7
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
                   + p(f"width:{tw('00000ms', fs):.0f}px;flex:none;text-align:right;font-family:{MONO};font-size:{fs}px;color:{GRAY};white-space:pre", e(t))
                   + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{colors.get(k, INK)};white-space:nowrap", e(s)) + '</div>' for t, s, k in items)
    h = int(58 + 16 + len(items) * lh + 18)
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};overflow:hidden">'
            + p(f"height:56px;padding-left:26px;border-bottom:2px solid {LINE};background:#F2F0EA;font-size:22px;font-weight:700;line-height:56px;color:{SUB}", e(title))
            + f'<div style="padding:16px 26px 0 26px">{rows}</div></div>'), h, (lambda i: y + 58 + 16 + i * lh + lh / 2), lh


_term = term


def term(x, y, w, lines, fs=22, title="터미널", attrs="", tid=None):
    """base.term with every row cut to the window (a real terminal would wrap a longer line)."""
    return _term(x, y, w, trunc(lines, w, fs), fs, title, attrs, tid)


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
