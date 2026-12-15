"""Generates every slide of the deck "Next.js 19: 미니 프로젝트, 카페 주문 앱" (112) and slides/deck.json.

Story: 104 to 111 built the pieces one by one (menus added and sold out by the shop, an order API, a search kept in the
URL, a cart in Zustand, the order board polled by TanStack Query and marked done with useMutation). Part 1 puts them in a
row and finds the gap: the cart has coffee in it and no order button. The big picture is one customer's flow, with the
two new files. Part 2 writes app/cart/actions.ts (placeOrder) and components/OrderForm.tsx (useActionState) and places
the first order. Part 3 takes each step: the hidden field items (JSON.stringify), readItems and zod (empty cart, a value
that is not JSON, an empty name), addOrder of 107, why the server fills in names and prices, OrderError for a sold-out
menu, orderId and the useEffect that empties the cart. Part 4 follows the customer through the browser from /menu?q=카 to
/admin/orders. Part 5 sorts the five states. Part 6 compares placeOrder with POST /api/orders and useActionState with
useMutation. Part 7: no "use server", a sync export, an array in the hidden field. Part 8: mocha sold out while in the
cart, a price changed in the hidden field, why data/*.json cannot stay on Vercel (the next chapter).

Every terminal line, every value and every browser picture is what tools/demo.js got from a real next-cafe (Next.js
16.5.1, React 19.3.1, zod 4.6.7, zustand 5.1.0, @tanstack/react-query 5.108.7, Node.js 26.14.0) under next dev or
next build: tools/out/res.json and tools/out/shots/. tools/out/strip.json is zod run on a changed field
(tools/strip.cjs). DevTools panels and the terminal windows are drawn around those real values.

Layout rules (from 103, after the Stageshow skill):
1. one focal object per slide (the editor, the screen, the diagram or the table); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: server and data blue, URL teal, Zustand cart orange, Server Action purple,
   TanStack Query magenta, success green, error red
5. a comparison changes one thing (placeOrder vs POST /api/orders, useActionState vs useMutation)
6. motion has a cause: the order travels its path, the cart count drops to 0 after the order
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax and new files get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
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
STRIP = json.load(open(os.path.join(HERE, "out", "strip.json")))
SHOTS = os.path.join(HERE, "out", "shots")
SP = RES["steps"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
SRV, URLC, CART, ACT, QRY, OKC, ERRC = BL, TEAL, OR, PUR, MAG, GR, RED   # one color per role on every slide
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 줄은 그 명령이 Node.js 26.14.0에서 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요."
DEVT = " 개발자 도구 칸은 그 화면의 실제 값을 옮겨 그린 그림이에요."
FOLD = " 코드의 ⋯ 줄은 사이의 줄을 접어 둔 자리예요. 줄 번호는 실제 파일의 번호예요."
STATE = " 돌려받은 값은 브라우저 JS가 보내는 것과 같은 요청을 curl로 보내 받은 실제 응답이에요."

exec(open(os.path.join(HERE, "base.py")).read())


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None, size=48):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.55:.0f}px;font-weight:900;line-height:{size}px;text-align:center", str(n), fade(order) if order else "")


def shot_img(x, y, w, shot, crop, attrs="", shadow=True):
    """A cut of a screenshot (crop in screenshot px, the shots are 2x). Returns (html, height)."""
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    sh = "box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12);" if shadow else ""
    return f'<img{attrs} src="{img_uri(os.path.join(SHOTS, shot + ".png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;{sh}">', h


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, dash=False, sfs=22):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    bd = "dashed" if dash else "solid"
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px {bd} {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:{sfs}px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


def F(f):
    return RES["files"][f].rstrip("\n").split("\n")


def edn(f, spec, left=96, top=196, w=1100, fs=22, **kw):
    """An editor showing the ranges of file f in spec: (a, b) inclusive 1-based, None for a fold row."""
    src = F(f)
    lines, nums = [], []
    for r in spec:
        if r is None:
            lines.append(""); nums.append(None)
        else:
            for n in range(r[0], r[1] + 1):
                lines.append(src[n - 1]); nums.append(n)
    name = f.split("/")[-1]
    kw.setdefault("min_fs", 16)
    return Ed(left, top, w, lines, fname=name, fs=fs, nums=nums, path=kw.pop("path", "next-cafe › " + " › ".join(f.split("/"))), **kw)


def row_of(e_, n):
    """Index in an Ed of the line whose real number is n."""
    return e_.nums.index(n)


def wrap(text, w, fs, first=0):
    """A long line cut into pieces the way a terminal of width w wraps it."""
    out, cur = [], ""
    room = w - 48
    for ch in text:
        if tw(cur + ch, fs) + (first if not out else 0) > room:
            out.append(cur); cur = ""
        cur += ch
    if cur:
        out.append(cur)
    return out


def R(st, tag_, text, nth=0, exact=False):
    """Rect (css px) of the nth element whose text is (or starts with) text in step st's DOM."""
    hits = [x["rect"] for x in SP[st]["dom"][tag_] if (x["text"] == text if exact else x["text"].startswith(text)) and x["rect"][2] > 0]
    return hits[nth]


def devtools(x, y, w, tab, rows, fs=21, attrs="", tid=None, h=None):
    """A light DevTools panel (drawn). rows: HTML lines already colored."""
    idt = f' id="{tid}"' if tid else ""
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == tab else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == tab else '3px solid transparent'};white-space:nowrap", t) for t in ("Elements", "Console", "Application", "Network"))
    body = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.6;color:#1F1F1F;white-space:pre", r) for r in rows)
    hh = f"height:{h}px;" if h else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;{hh}background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>'
            f'<div style="padding:16px 22px">{body}</div></div>')


def ehtml(s):
    """Chrome's Elements coloring for one tag line."""
    t = e(s)
    # an attribute's value runs to the next ' name="' or to the end of the tag (Chrome shows the quotes inside it as they are)
    t = re.sub(r' ([a-z-]+)="(.*?)"(?= [a-z-]+="|&gt;| …)', lambda m: f' \x01{m.group(1)}\x02="{m.group(2)}"\x03', t)
    t = re.sub(r"(&lt;/?)([a-z]+)", lambda m: f'\x04{m.group(1)}{m.group(2)}\x05', t)
    t = t.replace("&gt;", '\x04&gt;\x05')
    for a_, b_ in (("\x01", '<span style="color:#994500">'), ("\x02=", '</span>=<span style="color:#1A1AA6">'), ("\x03", "</span>"),
                   ("\x04", '<span style="color:#881280">'), ("\x05", "</span>")):
        t = t.replace(a_, b_)
    return t


def jcard(x, y, w, title, value, color, attrs="", fs=22, tid=None, sub=None):
    """A light card that shows a real JSON value under a small title."""
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:18px 24px;border-radius:14px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-family:{SANS};font-size:22px;font-weight:700;color:{color};margin-bottom:8px", title)
            + p(f"font-family:{MONO};font-size:{fs}px;line-height:1.5;color:{INK};word-break:break-all", value)
            + (p(f"margin-top:8px;font-family:{SANS};font-size:20px;color:{SUB}", sub) if sub else "") + '</div>')


def act(name):
    """The value placeOrder returned for a call in tools/action.sh (the RSC line 1:)."""
    out = RES["actions"][name]["out"]
    return next(l[2:] for l in out.split("\n") if l.startswith("1:{"))


def cart_post(i):
    """The value the browser got back from its i-th placeOrder call."""
    # the page read the bytes as windows-1252; turn each character back into its byte
    raw = bytes(ord(c) if ord(c) < 256 else c.encode("cp1252")[0] for c in RES["cartPosts"][i]["body"])
    b = raw.decode("utf-8")
    return next(l[2:] for l in b.split("\n") if l.startswith("1:{"))


def dev_lines(text, keep):
    return [l.rstrip() for l in text.split("\n") if any(k in l for k in keep)]


def out_rows(lines, cmd=None):
    r = [("cmd", cmd)] if cmd else []
    for l in lines:
        k = "ok" if l.startswith("✓") else ("err" if (l.startswith("Error") or "error TS" in l or l.startswith("Failed") or l.startswith("> Build error")) else ("dim" if l.startswith(">") else "out"))
        r.append((k, l.replace("\t", "   ")))
    return r


def trunc(rows, w, fs):
    """Terminal rows cut with … where a line is wider than the window."""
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


PARTSTRIP = [("검색", URLC, "108"), ("담기", CART, "109"), ("주문", ACT, "112"), ("완료 화면", ACT, "112"), ("주문 현황", QRY, "110"), ("가게가 완료", QRY, "111")]


def strip_(now):
    """Part 4's step strip: the step being shown in its color, the others gray."""
    out = []
    for k, (t, c, ch) in enumerate(PARTSTRIP):
        on = k == now
        done = k < now
        col = c if on else ("#9AA0AA" if not done else SUB)
        out.append(f'<div id="st{k}" style="position:absolute;left:{96 + k * 292}px;top:196px;width:276px;height:58px;box-sizing:border-box;border-radius:12px;'
                   f'background:{c if on else "#FFFFFF"};border:3px solid {col};display:flex;flex-direction:row;align-items:center;justify-content:center;gap:10px">'
                   + p(f"font-size:24px;font-weight:900;color:{'#FFFFFF' if on else col};white-space:nowrap", f"{k + 1}. {t}")
                   + p(f"font-family:{MONO};font-size:19px;color:{'#FFFFFF' if on else col};opacity:.85", ch) + '</div>')
    return out


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
