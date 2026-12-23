"""Generates every slide of the deck "실시간 주문 현황 만들기" (Firebase 4강) and slides/deck.json.

Story: 119 left next-cafe (tag f119) with Firebase Auth, the __session cookie, orders in Firestore and /my-orders read
once with getDocs. Part 1 starts from what that leaves: the owner presses 완료 and the customer's screen still says
준비 중 ten seconds later, and 110's answer (refetchInterval 5000) asks the server 11 times a minute and still shows a
new order 1~4.5 s late. The big picture: a Firestore listener pushes every change to each open screen, writes still go
through the Next server (Admin SDK). Part 2 is the smallest listener (one menu document, three notices, then stop()),
then MyOrders with onSnapshot and the cleanup that ends both subscriptions. Part 3: OrderAdmin on onSnapshot, two
browsers changing without a reload, the rule that lets an admin read every order, make-admin.mjs and the custom claim,
403 then 403 again then 200 after a new login, proxy.ts and requireAdmin, the GET /api/orders that is gone, and menu
photos kept in public/images (Storage needs Blaze). Part 4 compares polling with a listener and counts reads.
Part 5: a missing cleanup (1 notice vs 12), a token without the new claim, a query wider than the rule. Part 6: the
lunch rush, a new staff account, what changes on the cloud project. The wrap compares 117~120 with Supabase 113~116.

Real outputs only. Every string comes from tools/out/res.json and tools/out/shots, made by tools/collect.py from one
capture run (tools/capture/run.sh): next-cafe at tags f119 and f120 (and the overlays in tools/variants) with
`npm run dev` (Next.js 16.5.1, firebase 13.5.1, firebase-admin 14.7.0) against the Firebase Emulator Suite
(firebase-tools 16.0.0, project demo-next-cafe). The run used other ports; collect.py writes the class ports back.
Screens are Chromium screenshots (1000 css px, 2x). Console screens need a real Google account, so those
two slides list the steps as text read from the Firebase docs (2026-12-23), never a drawing of the screen.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, as summarised in ../tools/DESIGN.md):
1. one focal object per slide (the code, the diagram, the terminal or the screen); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role: browser green, Next server blue, Firebase purple, document orange, account/claim teal, error red
5. a comparison changes one thing (polling vs listener, cleanup vs none, old token vs new token)
6. motion has a cause: a change travels from Firestore to the screens, time runs on an axis
Highlights come from ../tools/HIGHLIGHT.md. No typing effect. New syntax gets the "왜 이렇게 쓰나요?" line.
Usage (chapter folder): python3 tools/gen.py slides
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
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
RC = "#3F5873"     # eyebrow color
BRW, NXS, FIRE, DATA, AUTH, ERRC = GR, BL, PUR, OR, TEAL, RED   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
LOCAL = " 출력은 클라우드 프로젝트 대신 Firebase 에뮬레이터에서 실제로 받은 값이에요. 포트는 수업 기본값(3000, 8080, 9099, 4000)으로 적었어요."

exec(open(os.path.join(HERE, "base.py")).read())

PAGES = os.path.join(HERE, "pages")


def F(state, f):
    """Lines of a file in tools/pages/<state>; small states (e_host, upsert) hold only the file that differs."""
    path = os.path.join(PAGES, state, f)
    return open(path).read().rstrip("\n").split("\n")


class EdJ(Ed):
    def html(self):
        h_ = super().html()
        if self.fname.endswith((".mjs", ".js")):
            h_ = h_.replace(">TSX</p>", ">JS</p>", 1)
        return h_


def ed(state, f, left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = F(state, f)[a:b]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    path = "next-cafe › " + " › ".join(f.split("/"))
    return EdJ(left, top, w, lines, fname=f.split("/")[-1], fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def rules_box(x, y, w, lines, fs=24, title="firestore.rules", attrs="", tid=None, start=1):
    """A light card for security rules, with line numbers. Returns (html, height, line-center)."""
    lh = fs * 1.55
    h = int(56 + 20 + len(lines) * lh + 20)
    idt = f' id="{tid}"' if tid else ""
    kws = r"\b(rules_version|service|match|allow|read|write|create|if|true|false|is|string)\b"
    rows = []
    for k, l in enumerate(lines):
        t = e(l).replace(" ", "&#160;")
        if l.lstrip().startswith("//"):
            t = f'<span style="color:#6A737D">{t}</span>'
        else:
            t = re.sub(r"('[^']*')", r'<span style="color:#A31515">\1</span>', t)
            t = re.sub(kws, r'<span style="color:#0000FF">\1</span>', t)
        rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">'
                    + p(f"width:{fs * 1.6:.0f}px;flex:none;font-family:{MONO};font-size:{fs * 0.8:.0f}px;color:#9AA0A6", str(start + k))
                    + p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:pre;color:{INK}", t or "&#160;") + '</div>')
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:56px;background:#F3F0FA;border-bottom:2px solid #DCD3F2;display:flex;align-items:center;padding:0 24px;gap:14px">'
            + p(f"font-family:{SANS};font-size:20px;font-weight:900;color:{FIRE}", "Firestore 규칙") + p(f"font-family:{SANS};font-size:20px;color:{SUB}", e(title)) + '</div>'
            + '<div style="padding:20px 28px 0 20px">' + "".join(rows) + '</div></div>'), h, (lambda i: y + 56 + 20 + i * lh + lh / 2)


def ui(text):
    """The name of a menu, tab or button, as the docs write it."""
    return f'<b style="font-weight:900;white-space:nowrap">{e(text)}</b>'


def steps_card(x, y, w, h, title, items, foot, color, fs=28):
    """What to press in a cloud console, in order, as text. Never a drawing of the screen: the steps and the names come from
    the official docs. items: (html, smaller html or None). foot: (html, address or None)."""
    rows = "".join('<div style="display:flex;flex-direction:row;align-items:flex-start;gap:20px">'
                   + p(f"flex:none;width:44px;height:44px;border-radius:50%;background:{color};color:#FFFFFF;font-size:24px;font-weight:900;line-height:44px;text-align:center", str(k + 1))
                   + '<div style="flex:1;min-width:0">' + p(f"font-size:{fs}px;line-height:44px;color:{INK};word-break:keep-all", t)
                   + (p(f"font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", s) if s else "") + '</div></div>'
                   for k, (t, s) in enumerate(items))
    last = p(f"font-size:24px;line-height:1.45;color:{SUB};word-break:keep-all", foot[0])
    if foot[1]:
        last += p(f"font-size:24px;line-height:1.45;font-weight:700;color:{color};white-space:nowrap", e(foot[1]))
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {color};padding:28px 34px;display:flex;flex-direction:column">'
            + p(f"font-size:26px;font-weight:900;color:{color}", title)
            + f'<div style="flex:1;display:flex;flex-direction:column;justify-content:space-evenly">{rows}</div>'
            + f'<div style="border-top:2px solid {LINE};padding-top:16px">{last}</div></div>')


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def grid(x, y, cols, rows, widths, fs=25, rowh=76, head_bg="#EFEDE7", attrs="", colors=None):
    """A plain table. rows: list of cell lists (HTML allowed). colors: optional per-row text color."""
    out = [f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{sum(widths)}px;border-radius:14px;overflow:hidden;background:#FFFFFF;border:2px solid {LINE}">']
    out.append('<div style="display:flex;flex-direction:row;background:' + head_bg + '">' + "".join(
        p(f"width:{w_}px;box-sizing:border-box;padding:16px 22px;font-size:{fs - 1}px;font-weight:900;color:{SUB}", c) for c, w_ in zip(cols, widths)) + '</div>')
    for k, r in enumerate(rows):
        col = (colors or {}).get(k, INK)
        out.append(f'<div style="display:flex;flex-direction:row;min-height:{rowh}px;align-items:center;border-top:2px solid {LINE}">' + "".join(
            p(f"width:{w_}px;box-sizing:border-box;padding:12px 22px;font-size:{fs}px;line-height:1.4;color:{col};word-break:keep-all", c) for c, w_ in zip(r, widths)) + '</div>')
    return "".join(out) + '</div>'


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


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


class Shot:
    """A browser window showing part of a real screenshot. crop = (x, y, w, h) in css px of the page; the png is dpr x (2 for
    our captures, 1 for the dashboard screenshots the instructor sent).
    pt(x, y) maps a page point (css px) onto the slide."""
    def __init__(self, left, top, w, shot, url, crop, tid=None, attrs="", img_attrs="", bar=True, dpr=2):
        self.left, self.top, self.w, self.shot, self.url, self.crop, self.dpr = left, top, w, shot, url, crop, dpr
        self.s = w / crop[2]
        self.bar = BAR if bar else 0
        self.h = int(self.bar + crop[3] * self.s)
        self.tid, self.attrs, self.img_attrs = tid, attrs, img_attrs

    def pt(self, x, y):
        return self.left + (x - self.crop[0]) * self.s, self.top + self.bar + (y - self.crop[1]) * self.s

    def rect(self, r, pad=6):
        x, y = self.pt(r[0], r[1])
        return x - pad, y - pad, r[2] * self.s + 2 * pad, r[3] * self.s + 2 * pad

    def html(self, extra=""):
        x, y, w, h = self.crop
        uri = img_uri(os.path.join(SHOTS, self.shot + ".png"), (int(x * self.dpr), int(y * self.dpr), int((x + w) * self.dpr), int((y + h) * self.dpr)))
        idt = f' id="{self.tid}"' if self.tid else ""
        bar = ""
        if self.bar:
            bar = (f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                   + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                   + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                   + '</div>')
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.left}px;top:{self.top}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                + bar + f'<img{self.img_attrs} src="{uri}" style="position:absolute;left:0;top:{self.bar}px;width:{self.w}px;height:{self.h - self.bar}px">' + extra + '</div>')


def M(t):
    return f'<span style="font-family:{MONO}">{e(t)}</span>'


exec(open(os.path.join(HERE, "slides.py")).read())
