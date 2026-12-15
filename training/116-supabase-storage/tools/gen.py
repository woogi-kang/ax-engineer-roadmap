"""Generates every slide of the deck "Supabase 4: Storage" (116) and slides/deck.json.

Story: 115 left next-cafe with menus read from Supabase (data/menus.ts), sign-in by Server Actions (/login), a header
that shows the email (getClaims) and /orders that only a signed-in user sees. The cafe now wants a photo on every menu
and a receipt on every order. Part 1 tries the two easy ways first: a photo in public/ needs a new deploy each time,
and a photo kept inside a menus column grows the table (psql: 16 kB to 7896 kB for four photos). The big picture puts
the file in a Storage bucket and only its path in the table. Part 2 makes a public bucket menu-images, uploads with no
policy (RLS stops it), adds one insert policy (upload works), then getPublicUrl and curl 200. Part 3 goes through the
pieces: the file name the code chooses (a Korean name is an "Invalid key"), image_path and the update policy that 114
did not have (update without it returns [] and no error), getPublicUrl only builds a string, next/image needs
images.remotePatterns, the admin screen /admin/menus, the private bucket receipts (public URL 400, signed URL 200 then
InvalidJWT after 60 s), the folder policy with storage.foldername and the receipts list on /orders. Part 4 compares
public and private buckets, and upsert on one name with a new name each time. Part 5: no policy, next/image host,
Server Action body over 1 MB. Part 6: the shop owner's photo flow, the customer's receipt flow, and choosing public or
private for four kinds of files.

Real outputs only. Every error string, curl line and psql table is in tools/out/res.json, collected without a browser
(tools/capture/CAPTURE.md): supabase-js 2.120.0 against a local Supabase stack (CLI 3.6.0, standing in for the class's
cloud project, so hosts read 127.0.0.1:58321 where the class sees <project>.supabase.co), curl, psql in the db
container, and the app's own forms posted without JavaScript to `npm run dev` (Next.js 16.5.1, React 19.3.1,
Node.js 26.14.0). Browser screenshots and dashboard captures are not taken yet: each one is a dashed "촬영 전" frame that
names its file (tools/demo.js takes the local ones; the two dashboard pictures need the cloud project). Code boxes are
the files of tools/pages/<state> after Prettier 3.8.1.

Layout rules (Stageshow skill, github.com/benjitaylor/skills, as summarised in ../tools/DESIGN.md):
1. one focal object per slide (the code, the diagram, the terminal or the screen); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role: browser green, Next server blue, Supabase purple, data orange, user/Auth teal, error red
5. a comparison changes one thing (public vs private, upsert vs a new name)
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
LOCAL = " 출력은 수업의 클라우드 프로젝트 대신 로컬 Supabase 스택에서 실제로 받은 값이라 주소가 127.0.0.1:58321이에요. 수강생 화면에서는 프로젝트 주소(…supabase.co)로 나와요."
PEND = " 점선 칸은 아직 찍지 않은 화면 자리예요. 칸 안에 적힌 파일 이름으로 찍어서 바꿔 넣어요."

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
    """A browser frame whose screenshot is not taken yet. Never a drawing of the screen: only the file name and what it
    will show, so nobody mistakes it for a capture."""
    idt = f' id="{tid}"' if tid else ""
    who = "클라우드 대시보드에서 찍어요" if cloud else "tools/demo.js가 찍어요"
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
            + '</div>'
            f'<div style="position:absolute;left:24px;top:{BAR + 24}px;right:24px;bottom:24px;border:4px dashed #B8B2A6;border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:#FAF9F6">'
            + p(f"font-size:26px;font-weight:900;color:{GRAY}", "촬영 전")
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


def M(t):
    return f'<span style="font-family:{MONO}">{e(t)}</span>'


exec(open(os.path.join(HERE, "slides.py")).read())
