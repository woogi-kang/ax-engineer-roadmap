"""Generates every slide of the deck "파일 저장소 (Storage)" (Supabase 4강) and slides/deck.json.

Story: 115 left next-cafe (tag s115) with tables read and written on the server through pg (lib/db.ts), sign-in with
supabase-js (Auth), /my-orders for the signed-in user and /admin with 112's MenuForm. Part 1 starts from two problems
of 112's "add a menu": the photo is always /images/new.jpg, and a file copied into public/ after `npm run start` is a
404 until the server starts again (on hosting: a new deploy). The big picture splits the roles: the table row goes
through pg, the file goes to a Storage bucket through supabase-js. Part 2 makes the two buckets in local Studio (the
cloud dashboard screen waits for a capture), adds the photo field and createMenu's upload, sees the upload stopped
with no policy, runs the first policy of db/storage.sql and adds a menu with a photo. Part 3: logged-out upload,
the file name the code picks, getPublicUrl only builds a string, addMenu's third argument writes the URL with pg,
next/image remotePatterns, the new photo on /menu, the receipts policies (first folder = my id), uploadReceipt,
createSignedUrl(path, 60), the link open and then closed, and account b. Part 4 compares public and private buckets
and pg with supabase-js. Part 5: Korean file names (Invalid key), the same name twice (already exists), a name with
no extension, the 1 MB Server Action limit and bodySizeLimit. Part 6: the owner's and the customer's flows, and what
changes on the cloud project.

Real outputs only. Every string comes from tools/out/res.json and tools/out/shots, made by tools/collect.py from one
capture run (tools/capture/CAPTURE.md): next-cafe at tag s116 with `npm run dev` (Next.js 16.5.1, React 19.3.1,
Node.js 26.14.0, @supabase/supabase-js 2.120.0, pg 8.23.1) against a local Supabase stack (CLI 3.6.0), so hosts read
127.0.0.1:58321 where the class sees <project>.supabase.co. Screens are Chromium screenshots (1000 css px, 2x).
Two cloud dashboard screens (dash-new-bucket, dash-buckets) are 1x captures from the instructor account, masked. Signed-URL tokens and API
keys are cut to their first characters by collect.py.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, as summarised in ../tools/DESIGN.md):
1. one focal object per slide (the code, the diagram, the terminal or the screen); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role: browser green, Next server blue, Supabase purple, data orange, user/Auth teal, error red
5. a comparison changes one thing (public vs private, pg vs supabase-js)
6. motion has a cause: a file travels along its path, an expiry is time on an axis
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
BRW, NXS, SUPA, DATA, AUTH, ERRC = GR, BL, PUR, OR, TEAL, RED   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
LOCAL = " 출력은 클라우드 프로젝트 대신 로컬 Supabase 스택에서 실제로 받은 값이라 주소가 127.0.0.1:58321이에요. 수강생 화면에서는 프로젝트 주소(…supabase.co)로 나와요."
PEND = " 점선 칸은 클라우드 대시보드에서 아직 찍지 않은 화면 자리예요. 칸 안에 적힌 파일 이름으로 찍어서 바꿔 넣어요."

exec(open(os.path.join(HERE, "base.py")).read())

PAGES = os.path.join(HERE, "pages")


def F(state, f):
    """Lines of a file in tools/pages/<state>; small states (e_host, upsert) hold only the file that differs."""
    path = os.path.join(PAGES, state, f)
    return open(path).read().rstrip("\n").split("\n")


def ed(state, f, left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = F(state, f)[a:b]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    path = "next-cafe › " + " › ".join(f.split("/"))
    return Ed(left, top, w, lines, fname=f.split("/")[-1], fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def sql_box(x, y, w, lines, fs=24, title="SQL Editor", attrs="", tid=None):
    """A light SQL card like the dashboard's SQL Editor. Returns (html, height, line-center)."""
    lh = fs * 1.55
    h = int(56 + 20 + len(lines) * lh + 20)
    idt = f' id="{tid}"' if tid else ""
    kws = r"\b(create|policy|on|for|insert|update|select|to|with|check|using|and|alter|table|add|column|text|true|drop)\b"
    rows = []
    for l in lines:
        t = e(l).replace(" ", "&#160;")
        if l.lstrip().startswith("--"):
            t = f'<span style="color:#6A737D">{t}</span>'
        else:
            t = re.sub(r"(&quot;|\")([^\"&]*?)(&quot;|\")", lambda m: f'<span style="color:#A31515">"{m.group(2)}"</span>', t)
            t = re.sub(r"('[^']*')", r'<span style="color:#A31515">\1</span>', t)
            t = re.sub(kws, r'<span style="color:#0000FF">\1</span>', t)
        rows.append(p(f"height:{lh:.1f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:pre;color:{INK}", t or "&#160;"))
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:56px;background:#F3F0FA;border-bottom:2px solid #DCD3F2;display:flex;align-items:center;padding:0 24px;gap:14px">'
            + p(f"font-family:{SANS};font-size:20px;font-weight:900;color:{SUPA}", "Supabase") + p(f"font-family:{SANS};font-size:20px;color:{SUB}", e(title)) + '</div>'
            + '<div style="padding:20px 28px 0 28px">' + "".join(rows) + '</div></div>'), h, (lambda i: y + 56 + 20 + i * lh + lh / 2)


def pending(x, y, w, h, fname, url, what, attrs="", tid=None, cloud=False):
    """A browser frame whose cloud screenshot is not taken yet. Never a drawing of the screen: only the file name and what it
    will show, so nobody mistakes it for a capture."""
    idt = f' id="{tid}"' if tid else ""
    who = "클라우드 대시보드에서 찍어요"
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
            + '</div>'
            f'<div style="position:absolute;left:24px;top:{BAR + 24}px;right:24px;bottom:24px;border:4px dashed #B8B2A6;border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:#FAF9F6">'
            + p(f"font-size:26px;font-weight:900;color:{GRAY}", "캡처 대기")
            + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{INK}", e(fname))
            + p(f"max-width:{w - 120}px;font-size:23px;line-height:1.45;color:{SUB};text-align:center;word-break:keep-all", e(what))
            + p(f"font-size:20px;color:{GRAY}", who) + '</div></div>')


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


def psql(x, y, w, text, fs=22, title="psql", attrs="", tid=None):
    """A terminal window holding psql output lines as they came. psql pads a Hangul letter as two columns, so each
    Hangul letter gets 0.2 em of letter spacing (1.2 em = two 0.6 em columns) and the table lines stay straight."""
    h_, hh, tc = term(x, y, w, [("out", l) for l in text.split("\n")], fs, title, attrs, tid)
    cut = h_.index('<div style="padding:16px 24px 0 24px')
    body = re.sub(r"([가-힣]+)", r'<span style="letter-spacing:0.2em">\1</span>', h_[cut:])
    return h_[:cut] + body, hh, tc


def tw2(s, fs):
    """Width of a psql line: a Hangul letter takes two columns."""
    return sum(fs * (1.2 if '가' <= ch <= '힣' else 0.6) for ch in s)


def M(t):
    return f'<span style="font-family:{MONO}">{e(t)}</span>'


exec(open(os.path.join(HERE, "slides.py")).read())
