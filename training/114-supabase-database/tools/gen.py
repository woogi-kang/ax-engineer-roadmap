"""Generates every slide of the deck "데이터베이스 사용하기" (Supabase 2강) and slides/deck.json.

Story (starts where 112 ended): the /admin page of 112 writes new menus into data/menus.json on one computer, so a
deployed copy never shares them. This chapter puts the menus in a Supabase Postgres table (db/menus.sql in the SQL
Editor; RLS on and no policy, so the Data API with the publishable key reads [] while server pg reads 4 rows), installs
pg, server-only and @types/pg, puts DATABASE_URL in .env.local, reads the table from a plain node script first
(try.mjs), writes lib/db.ts (server-only, one Pool kept on globalThis) and changes only the inside of data/menus.ts
(toMenu, $1 parameters). Function names stay, so no page changes. Part 5 reproduces the traps: no DATABASE_URL, a wrong
password, a client component importing lib/db, NEXT_PUBLIC_DATABASE_URL ending up in .next/static, string
concatenation instead of $1, node without --env-file. Part 6 is the cloud: the Transaction pooler string from the
Connect window, .env.example, DATABASE_URL on Vercel (the build reads the table), prepared statements.

Every output comes from tools/capture.sh against a local Supabase stack (Supabase CLI 3.6.0) and the next-cafe project
at tags s112 and s114 (Next.js 16.5.1, Node.js 26.14.0, npm 11.21.3, pg 8.23.1), saved in tools/out/ with passwords
masked. The capture stack ran on ports 563xx and the dev server on 3114; the slides show the default local ports
(54321, 54322) and 3000. Browser pictures are real Chromium captures (tools/shot.js, tools/studio.js). The one Vercel
screen (vercel-env.png) is a redrawn picture with example values, rendered from tools/mock/vercel-env.html by
../tools/mockshot.js, not a capture.

Layout (Stageshow, tools/DESIGN.md): one focal object per slide, labels on the subject, said once, one color per role
(browser green, Next server blue, Supabase purple, data orange, error red). Highlights from tools/HIGHLIGHT.md.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(HERE, "out")
SHOTS = os.path.join(O, "shots")
RES = {"states": {}}
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
RC = "#5A3BB8"     # Supabase chapters' eyebrow color
BRW, NXS, SBC, DATC, ERRC = GR, BL, PUR, OR, RED   # one color per role on every slide

TERM = " 터미널 줄은 실제로 실행한 출력을 옮겼고, 터미널 창은 그림이에요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요."
STUDIO = " SQL Editor와 Table Editor 화면은 로컬 Supabase(CLI)의 Studio를 실제 Chromium으로 찍은 캡처예요. 클라우드 대시보드도 같은 Studio라 모양이 같아요."
CODE = " 코드는 next-cafe 저장소의 s114 태그에 있는 파일 그대로예요."
DRAWN = " 결과 칸은 같은 SQL을 psql로 실제로 실행한 출력이고, 칸 모양은 따라 그린 그림이에요."
PEND = " 점선 칸은 클라우드 대시보드 화면이 들어갈 자리예요. 강의 준비 때 각자 계정에서 캡처해 넣어요."

exec(open(os.path.join(HERE, "base.py")).read())

SQLKW = {"create", "table", "primary", "key", "not", "null", "default", "insert", "into", "values", "select", "from", "where", "order",
         "by", "limit", "desc", "update", "set", "delete", "alter", "enable", "row", "level", "security", "policy", "on", "for", "to",
         "using", "generated", "always", "as", "identity", "and", "true", "false", "check", "returning", "count"}
SQLTY = {"bigint", "text", "integer", "boolean", "timestamptz", "now"}

def sql_line(s):
    out = []
    for t in re.findall(r"'[^']*'|\"[^\"]*\"|--.*$|\w+|\s+|.", s):
        if t.startswith("'") or t.startswith('"'):
            c = SY["str"]
        elif t.startswith("--"):
            c = SY["com"]
        elif t.lower() in SQLKW:
            c = SY["kw"]
        elif t.lower() in SQLTY:
            c = SY["cls"]
        elif t.isdigit():
            c = SY["num"]
        else:
            c = SY["punc"]
        out.append(f'<span style="color:{c}">{e(t).replace(" ", "&#160;")}</span>')
    return "".join(out)


def sqled(x, y, w, sql, fs=26, attrs="", tid=None, title="SQL Editor"):
    """A dark SQL editor box (Studio's SQL Editor, drawn). Returns (html, height, line-center function)."""
    lines = sql.split("\n")
    lh = fs * 1.5
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    idt = f' id="{tid}"' if tid else ""
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:30px;font-family:{MONO};font-size:{fs}px;white-space:pre">{sql_line(l) or "&#160;"}</div>' for l in lines)
    tab = (f'<div style="height:{ED_TABH}px;background:#171717;display:flex;flex-direction:row;align-items:center;gap:14px;padding:0 22px">'
           + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3ECF8E", "SQL") + p(f"font-family:{SANS};font-size:22px;color:#EDEDED", e(title))
           + p(f"margin-left:auto;padding:4px 16px;border-radius:6px;background:#3ECF8E;font-family:{SANS};font-size:19px;font-weight:700;color:#0B1F14", "Run") + '</div>')
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#1C1C1C;border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def psql_grid(out):
    """(header, rows, tag) parsed from psql's aligned output; tag is the command tag such as UPDATE 4 or (4 rows)."""
    ls = [l for l in out.rstrip("\n").split("\n") if l.strip()]
    if len(ls) >= 2 and set(ls[1].replace("+", "").strip()) == {"-"}:
        hd = [c.strip() for c in ls[0].split("|")]
        rows = [[c.strip() for c in l.split("|")] for l in ls[2:-1]]
        return hd, rows, ls[-1].strip()
    return None, [], " / ".join(l.strip() for l in ls)


def results(x, y, w, out, fs=24, attrs="", tid=None, hl=None, hlc=None, order=None, rowh=None, title="Results"):
    """Studio's Results pane, drawn, holding a real psql output. hl: row indexes to tint on `order`."""
    hd, rows, tagline = psql_grid(out)
    rh = rowh or int(fs * 1.9)
    idt = f' id="{tid}"' if tid else ""
    if not hd:
        body = p(f"padding:22px 26px;font-family:{MONO};font-size:{fs}px;color:#1F8A4C;font-weight:700", e(tagline))
        h = 52 + int(fs * 1.5) + 44
    else:
        cw = [max(tw(c, fs) for c in [hd[i]] + [r[i] for r in rows]) + 48 for i in range(len(hd))]
        tot = sum(cw)
        cw = [c * (w - 4) / tot for c in cw] if tot > w - 4 else cw
        def row(cells, head=False, k=None):
            bg = "#F3F4F6" if head else "#FFFFFF"
            tint_ = ""
            if hl and k in hl:
                c = (hlc or DATC).lstrip("#")
                tint_ = f'<div{MARK(order) if order else ""} style="position:absolute;inset:0;background:rgba({int(c[0:2],16)},{int(c[2:4],16)},{int(c[4:6],16)},0.22)"></div>'
            return (f'<div style="position:relative;height:{rh}px;display:flex;flex-direction:row;align-items:center;background:{bg};border-bottom:1px solid #E5E7EB">{tint_}'
                    + "".join(p(f"position:relative;width:{cw[i]:.0f}px;flex:none;padding-left:24px;box-sizing:border-box;font-family:{MONO};font-size:{fs - (2 if head else 0)}px;font-weight:{700 if head else 400};color:{SUB if head else INK};white-space:nowrap", e(c)) for i, c in enumerate(cells)) + '</div>')
        body = row(hd, True) + "".join(row(r, k=k) for k, r in enumerate(rows)) + p(f"padding:10px 24px;font-family:{MONO};font-size:{fs - 4}px;color:{GRAY}", e(tagline))
        h = 52 + rh * (len(rows) + 1) + int((fs - 4) * 1.5) + 22
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            + f'<div style="height:52px;background:#F8F9FA;border-bottom:1px solid #E5E7EB;display:flex;align-items:center;padding:0 24px">'
            + p(f"font-family:{MONO if title != 'Results' else SANS};font-size:20px;font-weight:700;color:{INK};white-space:nowrap", e(title)) + '</div>' + body + '</div>'), h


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


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'




# ---------- helpers of this deck ----------
def rd(name):
    return open(os.path.join(O, name), encoding="utf8").read().replace("●", "•")


def loc(s):
    """The capture stack ran on ports 563xx and the dev server on 3114; the slides show the defaults."""
    return s.replace("56322", "54322").replace("56321", "54321").replace("56323", "54323").replace("3114", "3000")


def code(name, a=None, b=None):
    return rd("code/" + name).rstrip("\n").split("\n")[a:b]


def ed(lines, left, top, w, fs=24, fname="menus.ts", path=None, start=1, **kw):
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=fname, fs=fs, start=start, path=path or ("next-cafe › " + fname), **kw)


def rows_of(text, kind="out", rules=()):
    """Text to term() rows. rules: (substring, kind) pairs checked in order."""
    out = []
    for l in loc(text).rstrip("\n").split("\n"):
        k = kind
        for sub, kk in rules:
            if sub in l:
                k = kk
                break
        out.append((k, l))
    return out


def crop_uri(fname, box):
    im = Image.open(os.path.join(SHOTS, fname)).convert("RGB").crop(box)
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def bshot(x, y, w, fname, css, url=None, tid=None, attrs="", img_attrs="", radius=14):
    """A crop of a real screenshot (2x pictures). css = (x, y, w, h) in css px. With url, a browser address bar on top.
    Returns (html, height, pt) where pt maps a page point (css px) onto the slide."""
    cx, cy, cw, ch = css
    s = w / cw
    bar = BAR if url else 0
    h = int(bar + ch * s)
    uri = crop_uri(fname, (int(cx * 2), int(cy * 2), int((cx + cw) * 2), int((cy + ch) * 2)))
    idt = f' id="{tid}"' if tid else ""
    top_bar = ""
    if url:
        top_bar = (f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
                   + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
                   + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
                   + '</div>')
    html_ = (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{radius}px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
             + top_bar + f'<img{img_attrs} src="{uri}" style="position:absolute;left:0;top:{bar}px;width:{w}px;height:{h - bar}px"></div>')
    pt = lambda px, py: (x + (px - cx) * s, y + bar + (py - cy) * s)
    return html_, h, pt


PENDING = []


def pending(x, y, w, h, fname, what, lines=(), attrs=""):
    """A dashed frame for a screen that only exists in the cloud dashboard."""
    PENDING.append((fname, what))
    body = "".join(p(f"font-size:26px;line-height:1.5;color:{SUB};word-break:keep-all", t) for t in lines)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:4px dashed #B9B5AB;border-radius:16px;background:#EFEDE7;padding:30px 36px;display:flex;flex-direction:column;gap:14px">'
            + p(f"font-size:30px;font-weight:900;color:{GRAY}", "캡처 대기")
            + p(f"font-size:28px;font-weight:700;color:{INK};word-break:keep-all", e(what)) + body
            + p(f"margin-top:auto;font-family:{MONO};font-size:20px;color:{GRAY};white-space:nowrap", e("tools/out/shots/" + fname))
            + p(f"font-size:20px;color:{GRAY}", "각자 계정에서 직접 캡처해요") + '</div>')


def envbox(x, y, w, lines, fs=24, fname=".env.local", attrs="", tid=None, path=None):
    """A .env file in a dark editor: comments green, names light blue, values orange. Returns (html, h, line center)."""
    lh = fs * 1.5
    gut = 60
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    rows = []
    for k, l in enumerate(lines):
        if l.startswith("#"):
            body = _sp(SY["com"], l)
        elif "=" in l:
            a, b = l.split("=", 1)
            body = _sp(SY["var"], a) + _sp(SY["punc"], "=") + _sp(SY["str"], b)
        else:
            body = "&#160;"
        rows.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">'
                    + p(f"width:{gut}px;flex:none;padding-right:16px;box-sizing:border-box;text-align:right;font-family:{MONO};font-size:{fs * 0.8:.0f}px;color:{ED_LN}", str(k + 1))
                    + p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:pre;text-rendering:geometricPrecision", body.replace(" ", "&#160;").replace("<span&#160;style", "<span style")) + '</div>')
    idt = f' id="{tid}"' if tid else ""
    tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
           f'<div style="height:{ED_TABH - 8}px;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
           + p(f"font-family:{SANS};font-size:17px;font-weight:900;color:#E5C07B", "ENV") + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(fname)) + '</div>'
           + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E;white-space:nowrap", e(path or ("next-cafe › " + fname))) + '</div>')
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">' + "".join(rows) + '</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def table(x, y, cols, rows, fs=26, rh=84, attrs="", head_color=SUB, mono_cols=(), colors=None):
    """A ruled table. cols: [(title, width)], rows: [[cell html]]. colors: {col: color}."""
    w = sum(c for _, c in cols)
    hd = (f'<div style="height:60px;display:flex;flex-direction:row;align-items:center;border-bottom:3px solid {INK}">'
          + "".join(p(f"width:{cw}px;flex:none;padding-right:20px;box-sizing:border-box;font-size:{fs - 2}px;font-weight:700;color:{head_color}", t) for t, cw in cols) + '</div>')
    body = []
    for r in rows:
        body.append(f'<div style="min-height:{rh}px;display:flex;flex-direction:row;align-items:center;border-bottom:2px solid {LINE}">'
                    + "".join(p(f"width:{cw}px;flex:none;padding:10px 20px 10px 0;box-sizing:border-box;font-family:{MONO if i in mono_cols else SANS};font-size:{fs - (3 if i in mono_cols else 0)}px;line-height:1.4;font-weight:{700 if i == 0 else 400};color:{(colors or {}).get(i, INK)};word-break:keep-all", c)
                              for i, ((t, cw), c) in enumerate(zip(cols, r))) + '</div>')
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px">' + hd + f'<div{STAGGER(1, 90)}>' + "".join(body) + '</div></div>'


def badge(x, y, n, color, order=None, size=52):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.54:.0f}px;font-weight:900;line-height:{size}px;text-align:center", str(n), fade(order) if order else "")


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
