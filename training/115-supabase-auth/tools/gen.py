"""Generates every slide of the deck "Supabase 3: 로그인과 내 주문" (115) and slides/deck.json.

Story: 112 ended with a cart (/cart) that asks only for a name and writes data/orders.json; 114 moved the menus to
Supabase Postgres through pg (lib/db.ts, DATABASE_URL). 115 adds the first supabase-js code: sign-up, sign-in and
sign-out with @supabase/ssr (lib/supabase/server.ts, lib/supabase/proxy.ts, proxy.ts), and moves the orders to an orders
table read and written by pg on the server. Who ordered comes from getClaims' sub, never from the form. The table keeps
RLS on with no policy, so the Data API with the publishable key answers []; the server code does the permission check.

Every code box is the file at tag s114 or s115 of the next-cafe repo (tools/out/res.json, gathered by tools/capture.sh
and tools/collect.py). Outputs (terminal lines, psql tables, curl answers, error strings) and the browser pictures
(tools/out/shots, Playwright and Chromium) are what a local Supabase stack and `next dev` really gave.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md, references craft, framing, annotations, motion,
teaching): one focal object per slide; labels sit on the subject; say it once (notes carry the explanation); one color
per role on every slide (browser green, Next server blue, Supabase purple, data orange, user and Auth teal, error red);
a comparison changes one thing. Highlights come from tools/HIGHLIGHT.md. No typing effect.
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
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
RC = "#3F5873"     # eyebrow color of the Next and Supabase chapters
BRW, NXS, SBC, DATA, AUTH, ERRC = GR, BL, PUR, OR, TEAL, RED   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
TERM = " 터미널 줄은 로컬 Supabase와 next dev를 켜고 실제로 찍힌 줄을 옮겼고, 터미널 창은 그림이에요."
SHOT = " 브라우저 화면은 로컬에서 실제로 띄운 앱을 Chromium으로 찍은 그림이에요."
CLOUD = " 클라우드 대시보드 화면은 강사가 따로 찍어 넣을 자리예요."
PENDING = []      # (shot, what) still to be taken

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f, a=None, b=None):
    src = RES["variants"][state][f] if state.startswith("e_") else RES["files"][state][f]
    return src.rstrip("\n").split("\n")[a:b]


def ed(state, f, left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "next-cafe › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 16)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def sx(state, f, at=None):
    """Ed html with a build attribute on its outer div."""
    return f.html() if at is None else f.html().replace('<div style="position:absolute', f"<div{at} style=\"position:absolute", 1)


# ---------- SQL in an editor box ----------
SQLKW = {"create", "table", "alter", "enable", "row", "level", "security", "policy", "on", "for", "to", "using", "with", "check",
         "select", "insert", "update", "delete", "from", "where", "not", "null", "references", "primary", "key", "default",
         "generated", "always", "as", "identity", "cascade", "values", "into", "and", "order", "by", "join"}
SQLTY = {"bigint", "uuid", "integer", "text", "boolean", "timestamptz"}


def sql_lines(lines):
    out = []
    for s in lines:
        parts, i = [], 0
        for m in re.finditer(r"--.*$|'(?:[^']|'')*'|\"[^\"]*\"|\d+|[A-Za-z_][\w.]*|\s+|\S", s):
            t = m.group(0)
            if t.startswith("--"):
                c = SY["com"]
            elif t[0] in "'\"":
                c = SY["str"]
            elif t[0].isdigit():
                c = SY["num"]
            elif t.lower() in SQLKW:
                c = SY["kw"]
            elif t.lower() in SQLTY:
                c = SY["cls"]
            elif re.match(r"[A-Za-z_]", t):
                c = SY["fn"] if s[m.end():].startswith("(") else SY["var"]
            else:
                c = SY["punc"]
            parts.append("&#160;" * len(t) if t.isspace() else _sp(c, t))
        out.append("".join(parts))
    return out


class SqlEd(Ed):
    def html(self):
        global tsx_lines
        old = tsx_lines
        tsx_lines = sql_lines
        try:
            return Ed.html(self).replace(">TSX<", ">SQL<", 1)
        finally:
            tsx_lines = old


def sqled(f, left=96, top=196, w=1100, fs=22, a=None, b=None, title=None, **kw):
    lines = RES["files"]["s115"][f].rstrip("\n").split("\n")[a:b]
    kw.setdefault("min_fs", 16)
    return SqlEd(left, top, w, lines, fname=title or f, fs=fs, start=(a or 0) + 1, path="Supabase › SQL Editor", **kw)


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


# ---------- small pieces ----------
def S(c, t):
    return f'<span style="color:{SY[c]}">{e(t)}</span>'


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, submono=True):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO if submono else SANS};font-size:{22 if submono else 24}px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


def badge(x, y, n, color, order=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def rows_table(x, y, w, cols, rows, fs=26, rh=86, head_fs=22, colors=None, attrs="", mono_cols=()):
    """A plain table on the slide. cols: (title, width). rows: tuples of html strings."""
    out = [f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">']
    if any(t for t, _ in cols):
        out.append(f'<div style="height:52px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
               + "".join(p(f"width:{cw}px;flex:none;font-size:{head_fs}px;font-weight:900;color:{SUB}", t) for t, cw in cols) + '</div>')
    for k, r in enumerate(rows):
        out.append(f'<div style="min-height:{rh}px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                   + "".join(p(f"width:{cw}px;flex:none;box-sizing:border-box;padding-right:18px;font-family:{MONO if j in mono_cols else SANS};font-size:{fs}px;line-height:1.4;color:{(colors or {}).get((k, j), INK)};word-break:keep-all", c) for j, (c, (_, cw)) in enumerate(zip(r, cols))) + '</div>')
    return "".join(out) + '</div>'


def psql_rows(txt):
    return [("out", l) for l in txt.rstrip("\n").split("\n") if l.strip() != ""]


def dev_rows(txt, keep=None, n=None):
    rows = []
    for l in txt.rstrip("\n").split("\n"):
        if keep and not keep(l):
            continue
        kind = "err" if ("Error" in l or l.startswith("⨯")) else ("dim" if l.startswith((" GET", " POST", "✓")) else "out")
        rows.append((kind, l))
    return rows[:n] if n else rows


CSSW = 960   # the screenshots are 960 css px wide at device scale 2


class Win:
    """A browser window showing rows y0..y1 (css px) of a real screenshot, scaled to width w.
    pt(x, y) maps a point of the page (css px) onto the slide."""
    def __init__(self, x, y, w, shot, url, y0=0, y1=None, attrs="", tid=None):
        self.x, self.y, self.w, self.shot, self.url, self.y0, self.attrs, self.tid = x, y, w, shot, url, y0, attrs, tid
        im = Image.open(os.path.join(SHOTS, shot + ".png"))
        self.y1 = y1 or im.size[1] / 2
        self.s = w / CSSW
        self.h = int(BAR + (self.y1 - self.y0) * self.s)

    def pt(self, x, y):
        return self.x + x * self.s, self.y + BAR + (y - self.y0) * self.s

    def rect(self, x, y, w, h, pad=6):
        a, b = self.pt(x, y)
        return a - pad, b - pad, w * self.s + 2 * pad, h * self.s + 2 * pad

    def html(self):
        idt = f' id="{self.tid}"' if self.tid else ""
        uri = img_uri(os.path.join(SHOTS, self.shot + ".png"), (0, int(self.y0 * 2), CSSW * 2, int(self.y1 * 2)))
        return (f'<div{idt}{self.attrs} style="position:absolute;left:{self.x}px;top:{self.y}px;width:{self.w}px;height:{self.h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(self.url))
                + f'</div><img src="{uri}" style="position:absolute;left:0;top:{BAR}px;width:{self.w}px;height:{self.h - BAR}px"></div>')


def win(x, y, w, shot, url, y0=0, y1=None, attrs="", tid=None):
    return Win(x, y, w, shot, url, y0, y1, attrs, tid)


def cloudframe(x, y, w, h, shot, what, path_text, attrs=""):
    """A dashboard picture: tools/out/shots/<shot>.png when present (here a redrawn mock from tools/mock/), else a dashed frame."""
    p_ = os.path.join(SHOTS, shot + ".png")
    if os.path.exists(p_):
        return f'<img{attrs} src="{img_uri(p_)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;border-radius:12px;box-shadow:0 18px 40px rgba(29,35,48,0.12)">'
    if shot not in [s for s, _ in PENDING]:
        PENDING.append((shot, what))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;border:3px dashed {SBC};background:#FFFFFF;padding:26px 30px;display:flex;flex-direction:column;gap:10px">'
            + p(f"font-family:{MONO};font-size:19px;font-weight:700;color:{GRAY}", e(f"캡처 대기 (클라우드) · shots/{shot}.png"))
            + p(f"font-size:26px;font-weight:700;color:{SBC};line-height:1.4;word-break:keep-all", e(path_text))
            + p(f"font-size:22px;color:{SUB};line-height:1.45;word-break:keep-all", e(what)) + '</div>')


def say(x, y, w, text, color=INK, size=28, order=None, weight=700, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;font-weight:{weight};line-height:1.45;color:{color};word-break:keep-all", text, (rise(order) if order else "") + attrs)


exec(open(os.path.join(HERE, "slides.py")).read())
with open(os.path.join(HERE, "out", "pending_shots.json"), "w") as f:
    json.dump([{"shot": s, "what": w} for s, w in PENDING], f, ensure_ascii=False, indent=1)
print("pending shots:", ", ".join(s for s, _ in PENDING) or "none")
