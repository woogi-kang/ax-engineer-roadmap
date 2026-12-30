"""Generates every slide of the Python basics 4 deck (15, dictionaries) and slides/deck.json.

Story: keeps writing in basics.ipynb from chapters 12-14. Finds values by key instead of by index (lockers),
changes and deletes them, walks a dictionary with for, mixes dictionaries with lists, compares them with
lists and tuples, then uses them in three shop examples (order details, cart, sales count).
Every cell and output comes from tools/demo.sh (tools/run_nb.py runs the cells with the project kernel).

Layout rules (Stageshow, 2026-11-08 redo): one focal object per slide, labels drawn on the code or the picture
instead of side cards, say it once, no empty bands, values move (fly) instead of being swapped.
Highlights come from tools/highlight.py (see tools/HIGHLIGHT.md), a different one where each slide needs it:
SLAM and shine on the cover, STAGGER for lists, DELAY labels, DIM for read-out tags, line spotlight, COUNT, MARK,
shake for the one failing line, one zoom on the order details. No typing animation.
Usage: python3 tools/gen.py slides
"""

import html, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import spot, spot_off, ring, box, underline, lspot, lspot_off, zoom, zoom_off, shake, shine, keys, WIPE, SLAM, STAGGER, COUNT, MARK, DIM, DELAY

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD, BG = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF", "#F6F5F1"
BL, GR, OR, RED, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#A33131", "#6A7180"
JP = "#B8560F"          # Jupyter, same as chapters 09 and 10
SEL = "#2F7DE1"         # selected cell bar, like VS Code's focus color
K1, K1BG = "#1E5FA8", "#E5EEF8"
K2, K2BG = "#A0620A", "#F7EEDD"
K3, K3BG = "#0F7C86", "#E2F2F3"
K4, K4BG = "#A23B72", "#F6E7EF"
K5, K5BG = "#3E4A61", "#E9EBF0"
GBG = "#EEEFF2"
EB1, EB2, EB3, EB4, EB5 = "1. 만들고 조회하기", "2. 바꾸고 지우기", "3. 모든 항목 다루기", "4. 리스트와 함께 쓰기", "5. 실제로 써 보기"


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade", bg=BG):
    return f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">'


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


def caption(text, top=960, order=None):
    return p(f"position:absolute;left:96px;top:{top}px;width:1728px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", text, ' id="caption"' + bi("rise", order))


def WIDE(t):
    """Draws each Hangul syllable two monospace columns wide, like a terminal."""
    return re.sub(r"([가-힣])", r'<span style="display:inline-block;width:1.2em;text-align:center">\1</span>', t)


# ---------- notebook cell, drawn at FS px; every position below is measured from it ----------
FS = 30


def LH(fs=None):
    return (fs or FS) * 1.45


def tw(s, fs=None, wide=False):
    """Rendered width of a code string: Hangul is one em (1.2 em in wide output), the rest 0.6 em."""
    fs = fs or FS
    return sum(fs * ((1.2 if wide else 1.0) if '가' <= ch <= '힣' else 0.6) for ch in s)


def cell_h(c, fs=None):
    n, m = len(c["lines"]), len(c.get("out", []))
    return n * LH(fs) + 20 + m * (LH(fs) + 10)


def ly(top, i, fs=None):
    """Centre y of code line i of a cell drawn at top."""
    return top + 10 + i * LH(fs) + LH(fs) / 2


def oy(c, top, j, fs=None):
    """Centre y of output line j."""
    return top + len(c["lines"]) * LH(fs) + 20 + 10 + j * (LH(fs) + 10) + LH(fs) / 2


def lx(left, s="", fs=None, wide=False):
    """x where code or output text s ends inside a cell at left (text starts at left + 105)."""
    return left + 105 + tw(s, fs, wide)


def mark(order, x, yc, w, color=RED, h=50):
    """A tight pen box around one output word; rows are only 53px apart, so a loop would touch its neighbours."""
    return box(order, round(x - 10), round(yc - h / 2), round(w + 20), h, color, 4, 10)


def cell(c, left, top, w, sel=False, fs=None, attrs=""):
    """c: dict(id, lines, n, out, err, wide, dim={line: color}, oattrs={j: attrs})."""
    fs = fs or FS
    lines, n = c["lines"], c.get("n")
    o = [f'<div id="{c["id"]}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:column;gap:10px">']
    bar = f'<div style="width:7px;flex:none;border-radius:4px;background:{SEL if sel else "transparent"}"></div>'
    gutter = p(f"width:58px;flex:none;font-family:{MONO};font-size:20px;color:{GRAY};text-align:right;padding-top:{fs * 0.4:.0f}px", f"[{n}]" if n else "[ ]")
    dim = c.get("dim", {})
    txt = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{dim.get(i, INK)}", e(l) if l else "&#160;") for i, l in enumerate(lines))
    tag_ = p(f"position:absolute;right:14px;bottom:6px;font-size:18px;color:{GRAY}", "Python")
    box_ = f'<div style="flex:1;position:relative;background:#FFFFFF;border:2px solid {LINE};border-radius:10px;padding:8px 18px;display:flex;flex-direction:column">{txt}{tag_}</div>'
    o.append(f'<div style="display:flex;flex-direction:row;gap:10px;align-items:stretch">{bar}{gutter}{box_}</div>')
    col = RED if c.get("err") else INK
    wide = WIDE if c.get("wide") else (lambda t: t)
    oa = c.get("oattrs", {})
    for j, l in enumerate(c.get("out", [])):
        o.append(p(f"margin-left:85px;padding:0 20px;font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{col};align-self:flex-start", wide(e(l)), oa.get(j, "")))
    o.append('</div>')
    return o


def tag(x, y, text, color, order=None, size=28, lead=True, anim="rise", mono=False, w=None, extra=""):
    """A label beside a code line or a picture: '← text', centred on y. No box."""
    ws = f"width:{w}px;white-space:normal;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y - size * 0.725:.0f}px;{ws}{fam}font-size:{size}px;font-weight:700;line-height:1.45;color:{color}",
             ("← " if lead else "") + text, bi(anim, order) + extra)


def tick(x1, y1, x2, y2, color, order=None, width=3, dot=True):
    """A thin leader line ending in a dot (Stageshow annotations: 1px-ish line, dot short of the object)."""
    d = f'<circle cx="{x2}" cy="{y2}" r="5" fill="{color}" stroke="none"/>' if dot else ""
    return (f'<svg{bi("fade", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>{d}</svg>')


def arrow(x1, y1, x2, y2, color="#9AA1AE", order=None, width=4, kind="draw", head=16):
    """A straight arrow; kind draw makes the player draw it like a pen."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45)
    hx2, hy2 = x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45)
    return (f'<svg{bi(kind, order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/><path d="M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/></g></svg>')


def strike(order, x1, x2, y, color=RED, width=5):
    """A pen line through a value that was overwritten or deleted."""
    return (f'<svg data-build-in="draw order {order}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<path d="M{x1},{y + 3} L{x2},{y - 3}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/></svg>')


def cross(order, x, y, w, h, color=RED, width=6):
    """A pen X over a locker that was removed."""
    return (f'<svg data-build-in="draw order {order}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"><path d="M{x + 30},{y + 30} L{x + w - 30},{y + h - 30}"/><path d="M{x + w - 30},{y + 30} L{x + 30},{y + h - 30}"/></g></svg>')


def anchor(aid, x, y, w=10, h=10):
    """An invisible box a flying value starts from (data-from needs an element)."""
    return f'<div id="{aid}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px"></div>'


def mono(text, size=30, color=INK, bg=None, extra="", attrs=""):
    b = f"background:{bg};border-radius:10px;padding:2px 14px;" if bg else ""
    return p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.4;color:{color};white-space:pre;{b}{extra}", e(text), attrs)


def at(x, y, inner, attrs="", extra=""):
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;{extra}">{inner}</div>'


# ---------- lockers: the dictionary picture used on every slide ----------
def locker(lid, key, val, x, y, w=260, h=200, color=K1, bg=K1BG, state="on", mode=None, fs=40, kfs=28, attrs="", vattrs="", kid=True):
    """One locker: the key is written on the door band, the value sits inside.
    state on / off (quiet gray) / ghost (dashed, removed). mode key dims the value, val dims the key."""
    on = state == "on"
    border = f"3px solid {color}" if on else ("3px dashed #C9CED8" if state == "ghost" else "3px solid #C9CED8")
    band_bg = (color if mode != "val" else "#ECEAE3") if on else "#ECEAE3"
    band_fg = ("#FFFFFF" if mode != "val" else GRAY) if on else GRAY
    body_bg = (bg if mode != "key" else CARD) if on else (CARD if state == "off" else "transparent")
    vcol = ("#B4B9C3" if mode == "key" else INK) if on else ("#B4B9C3" if state == "ghost" else SUB)
    kh = kfs + 30
    ids = f' id="{lid}-k"' if kid else ""
    return (f'<div id="{lid}"{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:16px;border:{border};background:{body_bg};display:flex;flex-direction:column;overflow:hidden">'
            + p(f"height:{kh}px;flex:none;background:{band_bg};color:{band_fg};font-family:{MONO};font-size:{kfs}px;font-weight:700;line-height:{kh}px;text-align:center;white-space:pre", e(key), ids)
            + '<div style="flex:1;display:flex;align-items:center;justify-content:center;position:relative">'
            + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{vcol};white-space:pre", e(val), f' id="{lid}-v"{vattrs}')
            + (f'<div style="position:absolute;right:12px;top:50%;width:8px;height:38px;margin-top:-19px;border-radius:4px;background:#D5D8DE"></div>' if state != "ghost" and w >= 170 else "")
            + '</div></div>')


def row_of(pre, pairs, x, y, w, h, gap, color, bg, **kw):
    """A row of lockers. kw passes per-locker options as lists or single values."""
    o = []
    for i, (k, v) in enumerate(pairs):
        opt = {a: (b[i] if isinstance(b, list) else b) for a, b in kw.items()}
        o.append(locker(f"{pre}{i}", k, v, x + i * (w + gap), y, w, h, color, bg, **opt))
    return o


def name_label(text, x, y, color, order=None, size=28):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", e(text), bi("fade", order))


def slots(pre, items, x, y, w=180, h=110, color=GRAY, bg=GBG, hi=(), fs=34, attrs=""):
    """List items as numbered boxes (chapter 13's picture)."""
    o = [f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;display:flex;flex-direction:row;gap:10px">']
    for i, it in enumerate(items):
        on = i in hi
        o.append('<div style="display:flex;flex-direction:column;align-items:center;gap:8px">'
                 + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{color}", str(i))
                 + p(f"width:{w}px;height:{h}px;border-radius:14px;border:3px solid {color if on else '#C9CED8'};background:{bg if on else CARD};font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:{h - 6}px;text-align:center;color:{INK};white-space:pre", e(it), f' id="{pre}{i}"') + '</div>')
    o.append('</div>')
    return "".join(o)


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def fix(x, y, bad, good, order, size=30, note=None, gap=26, good_html=None):
    """The wrong code struck through, an arrow, the right code (no card)."""
    return (f'<div{bi("rise", order)} style="position:absolute;left:{x}px;top:{y}px;display:flex;flex-direction:row;align-items:center;gap:{gap}px">'
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + f'<x-shape kind="arrow-right" style="width:52px;height:30px;flex:none;background:#B4B9C3"></x-shape>'
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:#E6F4EC;border:3px solid {GR};border-radius:14px;padding:4px 18px;white-space:pre", good_html or e(good))
            + (p(f"font-size:26px;font-weight:700;color:{SUB};white-space:nowrap", e(note)) if note else "") + '</div>')


PRICES = 'prices = {"note": 4500, "pen": 5000, "stamp": 6500}'
M0 = [('"note"', "4500"), ('"pen"', "5000"), ('"stamp"', "6500")]
NB = "basics.ipynb"

# =====================================================================
# cover
# =====================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 파이썬 프로그래밍 4강</p>',
       '<h1 style="font-size:92px;font-weight:900;line-height:1.1;color:#F6F5F1"><span' + SLAM(1) + ' style="display:inline-block">딕셔너리</span></h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">번호 대신 키로<br>값을 조회하고 바꾸기</p>']
cov.append(p(f"position:absolute;left:1010px;top:300px;font-family:{MONO};font-size:44px;font-weight:700;color:#9DBDEB;white-space:pre", e('prices["pen"]')))
cov.append(p(f"position:absolute;left:1500px;top:300px;font-family:{MONO};font-size:44px;font-weight:700;color:#E6E9EF;white-space:pre", "→ 5000"))
for i, (k, v) in enumerate(M0):
    on = i == 1
    cov.append(f'<div id="cv-l{i}" style="position:absolute;left:{1010 + i * 280}px;top:420px;width:260px;height:300px;border-radius:18px;border:3px solid {"#9DBDEB" if on else "#4A5262"};background:{"#26344D" if on else "#252B36"};display:flex;flex-direction:column;overflow:hidden">'
               + p(f"height:66px;flex:none;background:{'#9DBDEB' if on else '#3A4150'};color:{INK if on else '#BFC6D4'};font-family:{MONO};font-size:28px;font-weight:700;line-height:66px;text-align:center", e(k))
               + '<div style="flex:1;display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:52px;font-weight:700;color:{'#FFFFFF' if on else '#8A93A3'}", v) + '</div></div>')
cov.append(tick(1420, 372, 1420, 412, "#9DBDEB", dot=False))
cov.append(shine(2, "cv-l1"))
W("cover", cov, "이번 강의에서는 번호 대신 이름(키)으로 값을 찾는 딕셔너리를 배워요. 2강에서는 주문을 리스트와 튜플에 담았고, 3강에서는 in과 2차원 리스트를 배웠어요. 1파트에서 딕셔너리를 만들어 값을 조회하고, 2파트에서 항목을 바꾸고 지워요. 3파트에서는 for로 모든 항목을 꺼내고, 4파트에서는 리스트와 함께 써요. 5파트에서는 리스트, 튜플과 비교한 뒤 쇼핑몰 예제 세 개를 풀어요. 코드는 1~3강에서 쓰던 노트북에 이어서 적고 실행해요.", ("intro", "들어가기"))

ORDER.append("toc")   # written last, after page numbers are known

# =====================================================================
# ready: the notebook itself is the picture; the cursor shows what to open, in order
# =====================================================================
o = [sec("ready")] + head("들어가기", "3강에서 쓰던 노트북에 이어서 적어요", JP)
BX, BY, BW = 96, 230, 1728
o.append(f'<div style="position:absolute;left:{BX}px;top:{BY}px;width:{BW}px;height:300px;background:#FFFFFF;border:2px solid {LINE};border-radius:22px;overflow:hidden">'
         f'<div style="height:84px;background:#ECEAE3;display:flex;flex-direction:row;align-items:center;padding:0 30px;gap:18px">'
         + p(f"font-size:28px;font-weight:700;color:{SUB}", "hello-uv", ' id="rd-folder"') + p(f"font-size:28px;color:#9AA1AE", "/")
         + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", NB, ' id="rd-file"')
         + '<div style="flex:1"></div>'
         + p(f"font-size:24px;font-weight:700;color:{GR};background:#E6F4EC;border-radius:10px;padding:6px 16px;white-space:nowrap", ".venv (Python 3.14.6)", ' id="rd-kernel"') + '</div>'
         f'<div style="position:absolute;left:40px;top:140px;width:1648px;display:flex;flex-direction:row;gap:12px;align-items:stretch">'
         f'<div style="width:7px;flex:none;border-radius:4px;background:{SEL}"></div>'
         + p(f"width:58px;flex:none;font-family:{MONO};font-size:22px;color:{GRAY};text-align:right;padding-top:22px", "[ ]")
         + f'<div id="rd-cell" style="flex:1;height:96px;background:#FFFFFF;border:3px solid {SEL};border-radius:12px;padding:22px 26px">'
         + p(f"font-family:{MONO};font-size:32px;color:{INK}", f'<span style="color:{SEL};font-weight:700">|</span>') + '</div></div></div>')
steps = [("rd-folder", "VS Code로 hello-uv 폴더를 열어요"), ("rd-file", "탐색기에서 basics.ipynb를 열어요"), ("rd-kernel", "오른쪽 위 커널이 .venv인지 확인해요"), ("rd-cell", "셀에 적고 Shift+Enter로 실행해요")]
for i, (tid, text) in enumerate(steps, 1):
    x, y = 96 + ((i - 1) % 2) * 880, 600 + ((i - 1) // 2) * 100
    o.append(f'<div{bi("rise", i)} style="position:absolute;left:{x}px;top:{y}px;display:flex;flex-direction:row;align-items:center;gap:18px">'
             + p(f"width:56px;height:56px;flex:none;border-radius:50%;background:{JP};color:#FFFFFF;font-size:30px;font-weight:900;line-height:56px;text-align:center", str(i))
             + p(f"font-size:32px;font-weight:700;color:{INK};white-space:nowrap", e(text)) + '</div>')
    o.append(f'<div data-build-in="click order {i}" data-target="{tid}" style="position:absolute;left:0;top:0;width:2px;height:2px"></div>')
o.append(keys(4, 1380, 380, "Shift+Enter"))
o.append(f'<div data-build-in="cursor-off order 5" style="position:absolute;left:0;top:0;width:1px;height:1px"></div>')
o.append(hair(96, 840, 1728))
o.append(p(f"position:absolute;left:96px;top:868px;width:1728px;font-size:28px;line-height:1.6;color:{SUB}",
           "기억이 안 나면 먼저 다시 봐요. &#160;노트북과 커널 <b style='color:" + INK + "'>터미널과 Git 10강 · 25–27쪽</b> &#160;·&#160; f-string, 리스트, for <b style='color:" + INK + "'>2강</b> &#160;·&#160; in, 2차원 리스트 <b style='color:" + INK + "'>3강</b>"))
W("ready", o, "터미널과 Git 10강에서 만든 hello-uv 폴더를 열고 1~3강에서 쓰던 basics.ipynb에 이어서 적어요. 실행하기 전에 오른쪽 위 커널이 .venv인지 확인해요. 2강의 f-string, 리스트, 튜플, for와 3강의 in을 계속 써요. 슬라이드에 나오는 출력은 모두 hello-uv 커널에서 같은 셀을 실제로 실행한 결과예요. 1~4파트는 파트마다 커널을 새로 시작해서 셀 번호가 [1]부터이고, 5파트는 4파트에 이어서 [4]부터예요.")

# =====================================================================
# part 1: make and read
# =====================================================================
# --- d-why: list by number, dictionary by key (step 1: why) ---
o = [sec("d-why")] + head(EB1, "번호 대신 키로 찾아요", K1)
ca = {"id": "c-w1", "lines": ['student = ["kim", 90, 85, 77]', "print(student[2])"], "n": 1, "out": ["85"]}
cb = {"id": "c-w2", "lines": ['student = {"name": "kim", "kor": 90,', '           "eng": 85, "math": 77}', 'print(student["eng"])'], "n": 2, "out": ["85"]}
o += cell(ca, 96, 230, 790)
o += row_of("w-a", [("0", '"kim"'), ("1", "90"), ("2", "85"), ("3", "77")], 940, 210, 206, 190, 14, GRAY, GBG, state=["off", "off", "on", "off"])
o.append(tag(940 + 2 * 220, 440, "2번이 영어라는 걸 외워야 해요", GRAY, 1, 26, lead=False))
o.append(spot(1, 940 + 2 * 220, 210, 206, 190, dim=0.45))
o.append(spot_off(2))
o += cell(cb, 96, 560, 790, sel=True, attrs=bi("rise", 2))
o += row_of("w-b", [('"name"', '"kim"'), ('"kor"', "90"), ('"eng"', "85"), ('"math"', "77")], 940, 560, 206, 190, 14, K1, K1BG, attrs=bi("rise", 2), kfs=24)
o.append(ring(3, 940 + 2 * 220, 560, 206, 190, K1))
o.append(tag(940 + 2 * 220 - 40, 800, "키를 보면 영어 점수예요", K1, 3, 26, lead=False))
o.append(caption("파란 띠에 적힌 이름이 키(key), 그 아래가 값(value)이에요.", 930, 3))
W("d-why", o, "2강에서 학생 한 명의 점수를 리스트에 담고 student[2]처럼 번호로 꺼냈어요. 이 코드를 읽으려면 2번이 영어라는 것을 외우고 있어야 해요. 딕셔너리는 값마다 이름을 정해 두고 그 이름으로 값을 찾아요. 이 이름을 키라고 불러요. 그림에서는 파란 띠에 적힌 것이 키, 그 아래가 값이에요. 결과는 둘 다 85지만, student[\"eng\"]는 영어 점수를 찾는 코드라는 것을 키만 보고 알 수 있어요.", ("make", "만들고 조회하기"))

# --- d-big: where dictionaries live (step 2: big picture) ---
o = [sec("d-big")] + head(EB1, "가격표를 딕셔너리로 바꾸기", K1)
o.append(f'<div style="position:absolute;left:96px;top:230px;width:640px;height:560px;background:#2B3140;border-radius:24px;padding:44px 52px;display:flex;flex-direction:column;gap:26px">'
         + p("font-size:36px;font-weight:900;color:#F2B27A;text-align:center;letter-spacing:2px", "우리 문구 가격표")
         + "".join(f'<div id="bd-r{i}" style="display:flex;flex-direction:row;align-items:baseline;gap:16px;height:84px;align-items:center">'
                   + p(f"font-size:44px;font-weight:700;color:#F6F5F1", k) + '<div style="flex:1;border-bottom:3px dotted #5A6172;margin-top:20px"></div>'
                   + p(f"font-family:{MONO};font-size:44px;font-weight:700;color:#F6F5F1", v) + '</div>'
                   for i, (k, v) in enumerate([("note", "4,500"), ("pen", "5,000"), ("stamp", "6,500")])) + '</div>')
code_big = ['prices = {', '    "note": 4500,', '    "pen": 5000,', '    "stamp": 6500,', '}']
for i, l in enumerate(code_big):
    o.append(p(f"position:absolute;left:1010px;top:{300 + i * 96}px;font-family:{MONO};font-size:46px;font-weight:700;color:{INK};white-space:pre", e(l), f' id="bd-c{i}"'))
for i in range(3):
    y = 230 + 44 + 54 + 26 + i * 110 + 42
    o.append(arrow(760, y, 1080, 300 + (i + 1) * 96 + 34, "#9AA1AE", 1))
o.append(p(f"position:absolute;left:1107px;top:736px;width:220px;text-align:center;font-size:30px;font-weight:700;color:{K1}", "상품 이름이 키", bi("rise", 2) + DELAY(150)))
o.append(p(f"position:absolute;left:1344px;top:736px;width:160px;text-align:center;font-size:30px;font-weight:700;color:{K1}", "가격이 값", bi("rise", 2) + DELAY(300)))
o.append(underline(2, 1120, 1314, 662, K1, 4))
o.append(underline(2, 1369, 1479, 662, K1, 4))
o.append(tick(1217, 730, 1217, 676, K1, 2, dot=False))
o.append(tick(1424, 730, 1424, 676, K1, 2, dot=False))
o.append(p(f"position:absolute;left:96px;top:850px;width:1728px;font-size:30px;line-height:1.5;color:{SUB}",
           "이름으로 값을 찾는 다른 데이터도 딕셔너리로 저장해요. &#160;연락처는 <b style='color:" + INK + "'>이름 → 전화번호</b>, 설정은 <b style='color:" + INK + "'>이름 → 설정값</b>이에요.", bi("rise", 3)))
W("d-big", o, "쇼핑몰 가격표에서 볼펜 가격을 볼 때는 몇 번째 줄인지 세지 않고 상품 이름을 찾아요. 이 표를 코드로 옮기면 상품 이름이 키, 가격이 값인 딕셔너리가 돼요. 연락처의 이름과 전화번호, 프로그램 설정의 이름과 설정값도 같은 방법으로 저장해요. 오른쪽처럼 여러 줄로 나눠 적어도 한 줄로 적은 것과 같은 딕셔너리예요. 뒤에 나오는 예제에서도 이 가격표 prices를 계속 써요.")

# --- d-make: anatomy labelled on the code line itself (step 3: smallest example) ---
o = [sec("d-make")] + head(EB1, "중괄호 안에 키: 값을 적고 쉼표로 나눠요", K1)
cm = {"id": "c-m", "lines": [PRICES, "print(prices)", "print(type(prices))", "print(len(prices))", "cart = {}", "print(cart)", "print(len(cart))"], "n": 3,
      "out": ["{'note': 4500, 'pen': 5000, 'stamp': 6500}", "<class 'dict'>", "3", "{}", "0"]}
CL, CT = 96, 360
o += cell(cm, CL, CT, 1180, sel=True)
cx = lambda i: CL + 105 + i * 18
labels = [(9, 1, "중괄호", 240, K1), (10, 6, "키", 300, K1), (18, 4, "값", 300, K1), (16, 1, "콜론", 240, SUB), (22, 1, "쉼표", 240, SUB)]
for idx, ln, txt, y, col in labels:
    mid = cx(idx) + ln * 9
    order = 1 if col == K1 else 2
    o.append(p(f"position:absolute;left:{mid - 60}px;top:{y - 40}px;width:120px;text-align:center;font-size:28px;font-weight:700;color:{col}", txt, bi("rise", order)))
    o.append(tick(mid, y + 2, mid, CT + 6, col, order, 3, dot=False))
o.append(underline(1, cx(10), cx(16), CT + 50, K1, 4))
o.append(underline(1, cx(18), cx(22), CT + 50, K1, 4))
outs_tags = [(0, "넣은 순서대로 나와요"), (1, "dict는 dictionary(사전)의 줄임말"), (2, "항목(키와 값 한 쌍)이 3개"), (3, "빈 딕셔너리"), (4, "항목이 0개")]
for j, t in outs_tags:
    o.append(tag(lx(CL, cm["out"][j]) + 40, oy(cm, CT, j), t, K1, 3, 26))
for i, (k, v) in enumerate(M0):
    o.append(locker(f"mk{i}", k, v, 1380, 360 + i * 190, 444, 170, K1, K1BG, fs=44, kfs=28, attrs=bi("rise", 4)))
o.append(name_label("prices", 1380, 310, K1, 4))
W("d-make", o, "중괄호 안에 키, 콜론, 값을 차례로 적고, 다음 쌍과는 쉼표로 나눠요. 키와 값 한 쌍을 항목이라고 불러요. print로 출력하거나 for로 꺼내면 추가한 순서대로 나와요. 이 순서는 파이썬 3.7부터 보장되고, 값을 수정해도 자리는 바뀌지 않아요. type으로 확인하면 dict라고 나오는데 dictionary, 곧 사전의 줄임말이에요. 사전에서 단어로 뜻을 찾는 것처럼 키로 값을 찾아요. len은 항목의 개수를 세서 3이 나와요. 중괄호만 적으면 빈 딕셔너리가 만들어져요.")

# --- d-key: the value leaves its locker and lands in the output ---
o = [sec("d-key")] + head(EB1, "대괄호에 키를 적어 값을 조회해요", K1)
ck = {"id": "c-k1", "lines": ['print(prices["pen"])', 'price = prices["stamp"]', "print(price * 2)"], "n": 4, "out": ["5000", "13000"],
      "oattrs": {0: ' id="k-o0" data-build-in="fly order 2" data-from="ky1-v"', 1: bi("rise", 3)}}
ce = {"id": "c-k2", "lines": ['prices["scissors"]'], "n": 5, "out": ["KeyError: 'scissors'"], "err": True}
o += cell(ck, 96, 220, 880, sel=True)
o += cell(ce, 1040, 220, 784, attrs=bi("rise", 4))
o.append(underline(1, lx(96, 'print(prices['), lx(96, 'print(prices["pen"'), ly(220, 0) + 22, K1, 4))
o.append(tag(lx(96, "13000") + 40, oy(ck, 220, 1), "조회한 값으로 계산해요", K1, 3, 26))
o.append(underline(5, round(lx(1040, "KeyError: ")), round(lx(1040, "KeyError: 'scissors'")), round(oy(ce, 220, 0) + 24), RED, 5))
o.append(tag(lx(1040, "KeyError: 'scissors'") + 50, oy(ce, 220, 0), "없는 키예요", RED, 5, 26))
o += row_of("ky", M0, 96, 620, 552, 260, 36, K1, K1BG, state=["off", "on", "off"], fs=56, kfs=32)
o.append(name_label("prices", 96, 568, K1))
W("d-key", o, "리스트는 대괄호 안에 번호를 적었지만, 딕셔너리는 키를 적어요. prices[\"pen\"]의 결과는 pen 키의 값인 5000이에요. 이 값은 숫자라서 변수에 담아 바로 계산해도 돼요. 없는 키를 적으면 KeyError가 나요. 오류의 마지막 줄에 'scissors'가 함께 나오니, 이 글자를 보고 키를 잘못 적었는지 가격표에 없는 상품인지 확인해요.")

# --- d-get ---
o = [sec("d-get")] + head(EB1, "get은 키가 없어도 오류가 나지 않아요", K1)
cg = {"id": "c-g", "lines": ['print(prices.get("pen"))', 'print(prices.get("scissors"))', 'print(prices.get("scissors", 0))'], "n": 6, "out": ["5000", "None", "0"]}
GT = 220
o += cell(cg, 96, GT, 900, sel=True)
gtags = [("pen 키의 값", K1), ("scissors 키가 없어서 None. 값이 없다는 뜻이에요", K1), ("키가 없으면 두 번째에 적은 0이 나와요", K1)]
for j, (t, c) in enumerate(gtags):
    o.append(tag(lx(96, "None") + 50, oy(cg, GT, j), t, c, j + 1, 28, extra=DIM("g")))
o.append(hair(96, 640, 1728))
o.append(p(f"position:absolute;left:96px;top:676px;font-size:28px;font-weight:700;color:{SUB}", "없는 키를 조회할 때", bi("fade", 4)))
o.append(at(96, 740, mono('prices["scissors"]', 34, RED), bi("rise", 4)))
o.append(at(670, 740, mono("KeyError: 'scissors'", 34, RED), bi("rise", 4)))
o.append(at(1130, 746, p(f"font-size:30px;font-weight:700;color:{INK}", "셀이 이 줄에서 멈춰요"), bi("rise", 4)))
o.append(at(96, 830, mono('prices.get("scissors", 0)', 34, GR), bi("rise", 5)))
o.append(at(670, 830, mono("0", 34, GR), bi("rise", 5)))
o.append(at(1130, 836, p(f"font-size:30px;font-weight:700;color:{INK}", "0이 나오고 다음 줄을 실행해요"), bi("rise", 5)))
o.append(box(5, 80, 818, 1580, 84, GR, 4, 12))
W("d-get", o, "get은 키가 있으면 그 값이, 없으면 None이 결과로 나와요. None은 값이 없다는 뜻의 파이썬 값이에요. 괄호 안에 값을 하나 더 적으면 키가 없을 때 None 대신 그 값이 나와요. 이 값을 기본값이라고 해요. 대괄호로 없는 키를 조회하면 셀이 오류에서 멈추지만, get을 쓰면 다음 줄을 계속 실행해요. 그래서 상품 가격처럼 꼭 있어야 하는 값은 대괄호로, 개수처럼 없으면 0으로 봐도 되는 값은 get으로 조회해요.")

# --- d-short: get beside the long original (read only) ---
o = [sec("d-short")] + head(EB1, "긴 조건 코드를 get으로 줄이기", K1)
cs = {"id": "c-s1", "lines": ['print(prices["stampp"] if "stampp" in prices else 5000)', 'print(prices.get("stampp", 5000))', 'print(prices["stamp"] if "stamp" in prices else 5000)', 'print(prices.get("stamp", 5000))'], "n": 7,
      "out": ["5000", "5000", "6500", "6500"], "dim": {0: "#8A93A3", 2: "#8A93A3"}}
ST = 250
o.append(p(f"position:absolute;left:201px;top:200px;font-size:24px;font-weight:700;color:{GRAY}", "회색 줄은 참고만 해요. if는 6강에서 배워요."))
o += cell(cs, 96, ST, 1130, sel=True)
for i, t in [(0, "긴 방법"), (1, "줄인 방법")]:
    pass
bx = 1250
for a, txt in [(0, "stampp는 키가 없어서 둘 다 5000"), (2, "stamp는 키가 있어서 둘 다 6500")]:
    y1, y2 = ly(ST, a) - 16, ly(ST, a + 1) + 16
    o.append(f'<svg{bi("draw", 1 if a == 0 else 2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"><path d="M{bx},{y1:.0f} L{bx + 18},{y1:.0f} L{bx + 18},{y2:.0f} L{bx},{y2:.0f}" fill="none" stroke="{K1}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    o.append(tag(bx + 40, (y1 + y2) / 2, txt, K1, 1 if a == 0 else 2, 26, lead=False, w=530))
cs2 = {"id": "c-s2", "lines": ['sale = {"stamp": None}', 'print(sale.get("stamp", 5000))', 'print(sale.get("stampp", 5000))'], "n": 8, "out": ["None", "5000"]}
S2 = 690
o += cell(cs2, 96, S2, 760, attrs=bi("rise", 3))
o.append(tag(lx(96, "None") + 50, oy(cs2, S2, 0), "stamp 키가 있어서 저장된 값 None이 나와요", RED, 4, 28))
o.append(tag(lx(96, "None") + 50, oy(cs2, S2, 1), "기본값은 키가 없을 때만 나와요", K1, 4, 28))
W("d-short", o, "회색 줄은 get을 쓰지 않은 코드예요. 키가 prices에 있는지 in으로 확인해서, 있으면 대괄호로 조회하고 없으면 5000을 써요. if와 else는 6강에서 배우니 지금은 뜻만 읽어요. 바로 아래의 get은 같은 일을 더 짧게 적은 코드예요. 오타를 낸 stampp는 키가 없어서 두 줄 모두 5000이고, stamp는 키가 있어서 두 줄 모두 6500이에요. 아래 셀의 sale에는 stamp 키가 있고 값이 None이에요. 이때는 키가 있으니 기본값 5000이 아니라 저장된 None이 나와요.")

# =====================================================================
# part 2: change
# =====================================================================
o = [sec("d-add")] + head(EB2, "없는 키는 추가, 있는 키는 수정", K2)
ca2 = {"id": "c-a", "lines": [PRICES, 'prices["scissors"] = 4000', "print(prices)", 'prices["pen"] = 5500', "print(prices)", "print(len(prices))"], "n": 1,
       "out": ["{'note': 4500, 'pen': 5000, 'stamp': 6500, 'scissors': 4000}", "{'note': 4500, 'pen': 5500, 'stamp': 6500, 'scissors': 4000}", "4"]}
AT = 200
o += cell(ca2, 96, AT, 1330, sel=True)
o.append(tag(lx(96, 'prices["scissors"] = 4000') + 40, ly(AT, 1), "scissors 키가 없어서 새 항목을 추가해요", K2, 1, 26))
o.append(tag(lx(96, 'prices["pen"] = 5500') + 40, ly(AT, 3), "pen 키가 있어서 값만 바꿔요", K2, 2, 26))
o.append(mark(3, lx(96), oy(ca2, AT, 2), tw("4"), K2))
o.append(tag(lx(96, "4") + 50, oy(ca2, AT, 2), "수정할 때는 개수가 늘지 않아요", K2, 3, 26))
LY_ = 712
o += row_of("ad", [('"note"', "4500"), ('"pen"', "5000"), ('"stamp"', "6500")], 96, LY_, 330, 210, 24, K2, K2BG, state=["off", "on", "off"], fs=48, kfs=28)
o.append(name_label("prices", 96, 664, K2))
o.append(anchor("a-l1", 96 + 105, ly(AT, 1) - 20, tw('prices["scissors"] = 4000'), 40))
o.append(anchor("a-l3", 96 + 105, ly(AT, 3) - 20, tw('prices["pen"] = 5500'), 40))
o.append(locker("ad3", '"scissors"', "4000", 96 + 3 * 354, LY_, 330, 210, K2, K2BG, fs=48, kfs=28, attrs=' data-build-in="fly order 1" data-from="a-l1"'))
# pen: the old value is struck, the new one flies in from the code line
o.append(locker("ad1n", '"pen"', "5500", 96 + 354, LY_, 330, 210, K2, K2BG, fs=48, kfs=28, attrs=' data-build-in="fly order 2" data-from="a-l3"', kid=False))
o.append(p(f"position:absolute;left:{96 + 354 + 230}px;top:{LY_ + 64}px;font-family:{MONO};font-size:26px;font-weight:700;color:#9AA1AE;text-decoration:line-through", "5000", bi("fade", 2)))
W("d-add", o, "추가와 수정은 모두 prices[키] = 값으로 적어요. scissors는 없던 키라서 맨 뒤에 추가됐고, pen은 이미 있던 키라서 값만 5000에서 5500으로 바뀌었어요. pen을 수정해도 개수는 늘지 않아서 len은 4예요. 리스트에 값을 추가할 때는 append를 썼지만, 딕셔너리는 대괄호에 새 키를 적으면 돼요. 이 파트는 새 커널에서 시작하기 때문에 prices를 다시 만들었어요.", ("change", "바꾸고 지우기"))

o = [sec("d-dup")] + head(EB2, "키는 중복될 수 없고 값은 같아도 돼요", K2)
cd = {"id": "c-d", "lines": ['dup = {"pen": 5000, "pen": 5500}', "print(dup)", "print(len(dup))", 'score = {"kim": 90, "lee": 90, "park": 90}', "print(score)"], "n": 2,
      "out": ["{'pen': 5500}", "1", "{'kim': 90, 'lee': 90, 'park': 90}"]}
DT = 210
o += cell(cd, 96, DT, 1000, sel=True)
o.append(name_label("dup", 1200, 210, K2))
o.append(locker("dp", '"pen"', "5500", 1200, 260, 360, 230, K2, K2BG, fs=56, kfs=30, attrs=bi("rise", 1)))
o.append(p(f"position:absolute;left:1600px;top:330px;font-family:{MONO};font-size:40px;font-weight:700;color:#9AA1AE", "5000", bi("rise", 1)))
o.append(strike(2, 1590, 1712, 360))
o.append(tag(1600, 440, "먼저 적은 값은 없어져요", K2, 2, 26, lead=False))
o.append(name_label("score", 96, 660, K2, 3))
o += row_of("sc", [('"kim"', "90"), ('"lee"', "90"), ('"park"', "90")], 96, 710, 330, 200, 24, K2, K2BG, attrs=bi("rise", 3), fs=52, kfs=28)
for k in range(3):
    o.append(underline(4, 96 + k * 354 + 120, 96 + k * 354 + 210, 872, OR, 5))
o.append(tag(1200, 810, "키가 다르면 값이 같아도 다른 항목이에요", K2, 4, 28, lead=False))
W("d-dup", o, "같은 키를 두 번 적어도 오류는 나지 않아요. 마지막에 적은 5500만 남고 len은 1이 돼요. 앞 장에서 pen의 값을 5500으로 수정한 것과 같은 결과예요. 값은 같아도 돼요. kim, lee, park은 모두 90점이지만 키가 달라서 항목이 세 개예요.")

o = [sec("d-del")] + head(EB2, "del과 pop으로 항목 지우기", K2)
cx_ = {"id": "c-x", "lines": ['del prices["scissors"]', "print(prices)", 'price = prices.pop("stamp")', "print(price)", "print(prices)"], "n": 3,
       "out": ["{'note': 4500, 'pen': 5500, 'stamp': 6500}", "6500", "{'note': 4500, 'pen': 5500}"],
       "oattrs": {1: ' id="x-o1" data-build-in="fly order 2" data-from="dl2-v"'}}
XT = 200
o += cell(cx_, 96, XT, 1000, sel=True)
o.append(tag(lx(96, 'del prices["scissors"]') + 40, ly(XT, 0), "키와 값을 함께 지워요", K2, 1, 26))
o.append(tag(lx(96, 'price = prices.pop("stamp")') + 40, ly(XT, 2), "지운 값을 price에 담아요", K2, 2, 26))
cx2 = {"id": "c-x2", "lines": ['del prices["scissors"]'], "n": 4, "out": ["KeyError: 'scissors'"], "err": True}
o += cell(cx2, 1180, 200, 644, attrs=bi("rise", 3))
o.append(tag(1180 + 105, 372, "없는 키를 지워도 KeyError가 나요", RED, 3, 24, lead=False))
DLY = 680
o += row_of("dl", [('"note"', "4500"), ('"pen"', "5500"), ('"stamp"', "6500"), ('"scissors"', "4000")], 96, DLY, 400, 210, 42, K2, K2BG, fs=48, kfs=28)
o.append(name_label("prices", 96, 630, K2))
o.append(cross(1, 96 + 3 * 442, DLY, 400, 210))
o.append(cross(2, 96 + 2 * 442, DLY, 400, 210))
o.append(caption("pop의 괄호에는 리스트면 번호를, 딕셔너리면 키를 적어요.", 950, 4))
W("d-del", o, "del 뒤에 prices[키]를 적으면 키와 값이 함께 지워져요. pop도 항목을 지우는데, 지운 값이 결과로 나와서 변수에 담아 쓸 수 있어요. 여기서는 stamp의 값 6500이 price에 들어갔어요. 2강에서 배운 리스트의 pop에는 번호를 적었지만 딕셔너리의 pop에는 키를 적어요. 이미 지운 scissors를 한 번 더 지우면, 없는 키를 조회할 때처럼 KeyError가 나요.")

FS = 34
o = [sec("d-in")] + head(EB2, "in은 키만 확인해요", K2)
ci = {"id": "c-i", "lines": ['print("pen" in prices)', 'print("scissors" in prices)', 'print("scissors" not in prices)', "print(5500 in prices)", "print(len(prices))"], "n": 5,
      "out": ["True", "False", "True", "False", "2"]}
IT = 210
o += cell(ci, 96, IT, 860, sel=True)
itags = [("pen은 키예요", K2), ("scissors는 앞 장에서 지웠어요", K2), ("not in은 결과가 반대예요", K2), ("5500은 값이라 False예요", RED), ("남은 항목은 2개", K2)]
for j, (t, c) in enumerate(itags):
    o.append(tag(lx(96, "False") + 40, oy(ci, IT, j), t, c, 2 if j == 3 else 1, 28))
o.append(name_label("prices", 1040, 210, K2))
o += row_of("in", [('"note"', "4500"), ('"pen"', "5500")], 1040, 260, 380, 280, 24, K2, K2BG, mode="key", fs=56, kfs=32)
o.append(spot(1, 1040, 260, 784, 62, pad=10, r=14, dim=0.4))
o.append(spot_off(2))
o.append(mark(2, lx(96), oy(ci, IT, 3), tw("False"), RED))
o.append(hair(1040, 620, 784))
o.append(p(f"position:absolute;left:1040px;top:650px;font-size:28px;font-weight:700;color:{SUB}", "값에서 찾으려면", bi("rise", 3)))
o.append(at(1040, 700, mono("5500 in prices.values()", 38, K3), bi("rise", 3)))
o.append(at(1040, 770, p(f"font-size:26px;font-weight:700;color:{GRAY}", "values()는 3파트에서 배워요"), bi("rise", 3)))
W("d-in", o, "딕셔너리에 in을 쓰면 키에서만 찾아요. pen은 키라서 True이고, scissors는 앞 장에서 지웠기 때문에 False예요. not in도 3강에서 배운 대로 반대 결과가 나와요. 5500은 pen의 값이지 키가 아니라서 False예요. 값에서 찾으려면 3파트에서 배울 prices.values()에 in을 써요. 6강에서 if를 배우면 키가 있을 때만 값을 조회하는 코드를 만들 수 있어요.")
FS = 30

# =====================================================================
# part 3: browse
# =====================================================================
o = [sec("d-views")] + head(EB3, "keys, values, items로 나오는 값", K3)
cv = {"id": "c-v", "lines": [PRICES, "print(prices.keys())", "print(prices.values())", "print(prices.items())", "print(list(prices.keys()))"], "n": 1,
      "out": ["dict_keys(['note', 'pen', 'stamp'])", "dict_values([4500, 5000, 6500])", "dict_items([('note', 4500), ('pen', 5000), ('stamp', 6500)])", "['note', 'pen', 'stamp']"]}
VT = 200
o += cell(cv, 96, VT, 1728, sel=True)
vtags = [(0, "키만"), (1, "값만"), (2, "(키, 값) 튜플"), (3, "리스트로 바꾼 결과")]
for j, t in vtags:
    o.append(tag(lx(96, cv["out"][j]) + 36, oy(cv, VT, j), t, K3, j + 1, 28))
    o.append(lspot(j + 1, 96 + 87, VT, 1728 - 87, len(cv["lines"]) * LH() + 20, ly(VT, j + 1) - LH() / 2, LH()))
o.append(lspot_off(5))
GY = 760
for g, (lbl, md) in enumerate([("keys()", "key"), ("values()", "val"), ("items()", None)]):
    gx = 96 + g * 590
    o.append(name_label(lbl, gx, GY - 50, K3, g + 1))
    o += row_of(f"vw{g}-", M0, gx, GY, 168, 180, 12, K3, K3BG, mode=md, fs=38, kfs=22, attrs=bi("rise", g + 1))
W("d-views", o, "keys는 키만, values는 값만 모아요. items는 키와 값을 튜플 하나로 묶어서 모아요. 출력 앞에 나오는 dict_keys, dict_values, dict_items는 자료형의 이름이에요. 리스트와 다른 자료형이라서, 리스트가 필요하면 2강에서 배운 list()로 바꿔요. 이 파트도 새 커널에서 시작하기 때문에 prices를 다시 만들었어요.", ("browse", "모든 항목 다루기"))

o = [sec("d-list")] + head(EB3, "번호로 꺼내려면 list()로 바꿔요", K3)
cn = {"id": "c-n", "lines": ["keys = list(prices.keys())", "print(keys)", "print(keys[0])", "print(list(prices.values())[-1])", "pair = list(prices.items())[1]", "print(pair)", "print(pair[0], pair[1])"], "n": 2,
      "out": ["['note', 'pen', 'stamp']", "note", "6500", "('pen', 5000)", "pen 5000"]}
NT = 200
o += cell(cn, 96, NT, 960, sel=True)
ntags = [(1, "첫 번째 키", 2), (2, "마지막 값", 2), (3, "1번 항목은 튜플", 3), (4, "튜플의 0번과 1번", 3)]
for j, t, od in ntags:
    o.append(tag(lx(96, "('pen', 5000)") + 40, oy(cn, NT, j), t, K3, od, 26))
o.append(p(f"position:absolute;left:1170px;top:216px;font-size:26px;font-weight:700;color:{K3}", "list(prices.keys())", bi("fade", 1)))
o.append(slots("ls", ["note", "pen", "stamp"], 1170, 270, 196, 110, K3, K3BG, hi=(0,), fs=32, attrs=bi("rise", 1)))
o.append(p(f"position:absolute;left:1170px;top:470px;font-size:26px;font-weight:700;color:{K3}", "list(prices.items())", bi("fade", 3)))
o.append(slots("li", ["('note', 4500)", "('pen', 5000)", "('stamp', 6500)"], 1170, 524, 210, 96, K3, K3BG, hi=(1,), fs=21, attrs=bi("rise", 3)))
cn2 = {"id": "c-n2", "lines": ["prices.keys()[0]"], "n": 3, "out": ["TypeError: 'dict_keys' object is not subscriptable"], "err": True}
N2 = 820
o += cell(cn2, 96, N2, 1100, attrs=bi("rise", 4))
o.append(underline(4, lx(96, "TypeError: 'dict_keys' object is "), lx(96, "TypeError: 'dict_keys' object is not subscriptable"), oy(cn2, N2, 0) + 24, RED, 5))
o.append(tag(1250, oy(cn2, N2, 0), "list()로 바꾼 뒤에 번호를 적어요", RED, 4, 26, lead=False))
W("d-list", o, "keys, values, items의 결과에는 번호를 바로 쓸 수 없어요. list()로 바꾼 뒤에 [0], [-1]처럼 번호로 꺼내요. items()를 리스트로 바꾸면 값 하나하나가 (키, 값) 튜플이에요. 그래서 1번을 담은 pair에서 pair[0]은 키, pair[1]은 값이에요. prices.keys()[0]으로 적으면 TypeError가 나는데, subscriptable은 대괄호로 값을 꺼낼 수 있다는 뜻이에요. 첫 번째 상품처럼 순서가 필요할 때만 리스트로 바꾸고, 보통은 prices[\"pen\"]처럼 키로 조회해요.")

o = [sec("d-for")] + head(EB3, "for로 키와 값을 함께 꺼내요", K3)
cf1 = {"id": "c-f1", "lines": ["for name in prices:", "    print(name)"], "n": 4, "out": ["note", "pen", "stamp"]}
cf2 = {"id": "c-f2", "lines": ["for name, price in prices.items():", '    print(f"{name:<8}{price:>6,}원")'], "n": 5, "out": ["note     4,500원", "pen      5,000원", "stamp    6,500원"], "wide": True}
o += cell(cf1, 96, 200, 640)
o.append(tag(lx(96, "note") + 50, oy(cf1, 200, 1), "딕셔너리를 그대로 넣으면 키만 나와요", K3, None, 26))
F2 = 520
o += cell(cf2, 96, F2, 900, sel=True, attrs=bi("rise", 1))
for j, (k, v) in enumerate([("note", 4500), ("pen", 5000), ("stamp", 6500)]):
    o.append(tag(lx(96, "note     4,500", wide=True) + 90, oy(cf2, F2, j), f'name = "{k}", price = {v}', K3, j + 2, 26, mono=True))
# the first pair splits into name and price
o.append(at(1150, 250, mono('("note", 4500)', 40, K3, K3BG, attrs=' id="f-pair"'), bi("rise", 1)))
o.append(arrow(1270, 330, 1210, 410, K3, 2))
o.append(arrow(1440, 330, 1550, 410, K3, 2))
for k, (nm, v) in enumerate([("name", '"note"'), ("price", "4500")]):
    bx_ = 1120 + k * 370
    o.append(f'<div id="f-v{k}" data-build-in="fly order 2" data-from="f-pair" style="position:absolute;left:{bx_}px;top:420px;width:340px;height:180px;background:{CARD};border:3px solid {K3};border-radius:20px;overflow:hidden;display:flex;flex-direction:column">'
             + p(f"height:58px;flex:none;background:{K3};color:#FFFFFF;font-family:{MONO};font-size:28px;font-weight:700;line-height:58px;padding:0 22px", nm)
             + '<div style="flex:1;display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:44px;font-weight:700;color:{INK}", e(v)) + '</div></div>')
W("d-for", o, "for에 딕셔너리를 그대로 넣으면 키만 하나씩 나와요. 키와 값이 모두 필요하면 items()를 쓰고 변수를 두 개 적어요. items()에서 나오는 (키, 값) 튜플이 name과 price에 나눠 담겨요. 2강에서 for product, price, qty in orders:로 튜플을 나눠 담은 것과 같아요. items()를 빼고 for name, price in prices:로 적으면 \"note\"라는 키 하나를 변수 두 개에 나눠 담으려고 해서 ValueError가 나요. 출력의 칸 수와 콤마는 2강 1파트에서 배운 f-string으로 맞췄어요.")

o = [sec("d-calc")] + head(EB3, "values()에 sum, max, in 쓰기", K3)
cc = {"id": "c-c", "lines": ["print(sum(prices.values()))", "print(max(prices.values()))", "print(5000 in prices.values())", 'cart = {"stamp": 3, "note": 2}', "print(sorted(cart))"], "n": 6,
      "out": ["16000", "6500", "True", "['note', 'stamp']"], "oattrs": {0: COUNT(1)}}
CT2 = 210
o += cell(cc, 96, CT2, 720, sel=True)
ctags = [(0, "값의 합계"), (1, "가장 큰 값"), (2, "값 중에 5000이 있어요"), (3, "키만 abc 순으로 정렬해요")]
for j, t in ctags:
    o.append(tag(lx(96, "['note', 'stamp']") + 40 if j == 3 else lx(96, "16000") + 40, oy(cc, CT2, j), t, K3, j + 1, 26))
o.append(name_label("prices.values()", 1210, 210, K3))
o += row_of("cv", M0, 1210, 260, 196, 180, 14, K3, K3BG, mode="val", fs=40, kfs=24)
o.append(box(1, 1210, 260 + 54, 616, 126, K3, 4, 12))
o.append(hair(96, 720, 1728))
o.append(p(f"position:absolute;left:96px;top:752px;font-size:28px;font-weight:700;color:{SUB}", "리스트에 쓰던 sum을 그대로 써요", bi("fade", 5)))
o.append(at(96, 812, mono("sum([4500, 5000, 6500])", 34, GRAY), bi("rise", 5)))
o.append(at(800, 812, mono("sum(prices.values())", 34, K3), bi("rise", 5)))
o.append(at(1300, 818, p(f"font-size:30px;font-weight:700;color:{INK}", "둘 다 16000"), bi("rise", 5)))
W("d-calc", o, "values()의 결과에는 2강에서 리스트에 쓴 sum과 max를 그대로 써요. 상품 가격을 모두 더하면 16000, 가장 비싼 가격은 6500이에요. 2파트에서 본 것처럼 in은 키만 확인하니, 가격 중에 5000이 있는지 보려면 values()에 in을 써요. sorted에 딕셔너리를 그대로 넣으면 키를 abc 순으로 정렬한 리스트가 나와요. cart에는 stamp를 먼저 넣었지만 결과에서는 note가 앞에 있어요. cart의 순서는 바뀌지 않아요.")

o = [sec("d-getuse")] + head(EB3, "get은 없어도 되는 값에만 써요", K3)
cu1 = {"id": "c-u1", "lines": ['settings = {"name": "kim"}', 'print(settings.get("name", "guest"))', 'print(settings.get("lang", "ko"))', 'print(settings.get("theme", "light"))', "print(settings)"], "n": 7,
       "out": ["kim", "ko", "light", "{'name': 'kim'}"]}
cu2 = {"id": "c-u2", "lines": ['cart = {"note": 2, "scissors": 1}', "total = 0", "for name, qty in cart.items():", "    price = prices.get(name, 0)", "    print(name, name in prices, price * qty)", "    total += price * qty", 'print("합계:", total)'], "n": 8,
       "out": ["note True 9000", "scissors False 0", "합계: 9000"]}
o += cell(cu1, 96, 200, 800)
o.append(tag(lx(96, "light") + 40, oy(cu1, 200, 1), "lang이 없어서 기본값", K3, 1, 26))
o.append(tag(lx(96, "{'name': 'kim'}") + 40, oy(cu1, 200, 3), "settings는 바뀌지 않아요", K3, 1, 26))
o += cell(cu2, 940, 200, 884, sel=True, fs=28, attrs=bi("rise", 2))
o.append(tag(lx(940, "scissors False 0", 28) + 40, oy(cu2, 200, 1, 28), "가격표에 없는데 0원으로 계산돼요", RED, 2, 26))
o.append(hair(96, 760, 1728))
for k, (code, why, note_) in enumerate([('settings.get("lang", "ko")', "없어도 되는 값", "키가 없으면 기본값 ko를 써요"), ("prices[name]", "꼭 있어야 하는 값", "키가 없으면 KeyError에서 멈춰요")]):
    o.append(f'<div{bi("rise", k + 3)} style="position:absolute;left:96px;top:{800 + k * 84}px;width:1728px;height:64px;display:flex;flex-direction:row;align-items:center">'
             + p(f"width:300px;flex:none;font-size:30px;font-weight:700;color:{K3}", why) + f'<div style="width:560px;flex:none;display:flex">' + mono(code, 32, INK, K3BG) + '</div>'
             + p(f"font-size:28px;font-weight:700;color:{SUB}", note_) + '</div>')
W("d-getuse", o, "왼쪽은 사용자 설정이에요. 사용자가 언어와 테마를 정하지 않았으면 get의 두 번째에 적은 기본값을 써요. get은 값을 조회하기만 해서 settings에 기본값이 저장되지는 않아요. 오른쪽은 장바구니 합계예요. scissors는 가격표에 없어서 name in prices가 False인데, prices.get(name, 0)의 결과가 0이라서 0원으로 더해졌어요. 합계는 가위 값이 빠진 9000이에요. 가격은 꼭 있어야 하는 값이니 prices[name]으로 조회해요. 그러면 scissors에서 KeyError가 나서 가격표에 없는 상품을 찾을 수 있어요.")

o = [sec("d-count")] + head(EB3, "get으로 개수 세기", K3)
cq = {"id": "c-q1", "lines": ['words = "note pen note stamp note pen".split()', "count = {}", "for w in words:", "    count[w] = count.get(w, 0) + 1", "print(count)", 'print(count["note"])'], "n": 9,
      "out": ["{'note': 3, 'pen': 2, 'stamp': 1}", "3"]}
o += cell(cq, 96, 200, 1100, sel=True)
TX0 = 1250
hd = [("w", 0), ("count.get(w, 0)", 170), ("저장할 값", 420)]
for t, dx in hd:
    o.append(p(f"position:absolute;left:{TX0 + dx}px;top:206px;font-family:{MONO if t != '저장할 값' else SANS};font-size:22px;font-weight:700;color:{GRAY}", e(t)))
o.append(hair(TX0, 246, 574, INK))
steps_ = [("note", 0), ("pen", 0), ("note", 1), ("stamp", 0), ("note", 2), ("pen", 1)]
o.append(f'<div{STAGGER(1, 140)} style="position:absolute;left:{TX0}px;top:256px;width:574px;height:{58 * 6}px">')
for i, (w_, g) in enumerate(steps_):
    y = 256 + i * 58
    o.append(f'<div style="position:absolute;left:0;top:{y - 256}px;width:574px;height:58px;border-bottom:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:170px;flex:none;font-family:{MONO};font-size:24px;font-weight:700;color:{INK}", e(f'"{w_}"'))
             + p(f"width:250px;flex:none;font-family:{MONO};font-size:24px;font-weight:700;color:{GRAY if g == 0 else INK}", str(g))
             + p(f"flex:1;font-family:{MONO};font-size:24px;font-weight:700;color:{K3}", f"{g} + 1 = {g + 1}") + '</div>')
o.append('</div>')
o += row_of("cq", [('"note"', "3"), ('"pen"', "2"), ('"stamp"', "1")], TX0, 660, 182, 170, 14, K3, K3BG, attrs=bi("rise", 2), fs=48, kfs=24)
o.append(name_label("count", TX0, 612, K3, 2))
cq2 = {"id": "c-q2", "lines": ["votes = {}", 'votes["note"] = votes["note"] + 1'], "n": 10, "out": ["KeyError: 'note'"], "err": True}
Q2 = 640
o += cell(cq2, 96, Q2, 1100, attrs=bi("rise", 3))
o.append(tag(lx(96, "KeyError: 'note'") + 40, oy(cq2, Q2, 0), "아직 note 키가 없어요", RED, 3, 26))
o.append(p(f"position:absolute;left:96px;top:860px;font-size:22px;font-weight:700;color:{GRAY}", "참고 · get을 쓰지 않은 코드 (if는 6강에서 배워요)", bi("fade", 4)))
o.append(at(96, 898, mono("count[w] = (count[w] if w in count else 0) + 1", 26, "#8A93A3"), bi("rise", 4)))
W("d-count", o, "단어가 몇 번 나왔는지 세는 코드예요. 빈 딕셔너리 count에서 시작해 for로 단어를 하나씩 꺼내요. 처음 나온 단어는 count에 키가 없어서 get의 결과가 0이고, 1을 더한 값이 새 항목으로 저장돼요. 두 번째부터는 지금까지 센 값에 1을 더해 수정해요. get 대신 대괄호로 조회하면 처음 나온 단어에서 KeyError가 나요. 맨 아래 회색 줄은 get을 쓰지 않고 같은 일을 하는 코드예요. if는 6강에서 배우니 뜻만 읽어요. 키가 있으면 그 값에, 없으면 0에 1을 더해요.")

# =====================================================================
# part 4: mix with lists
# =====================================================================
o = [sec("x-listval")] + head(EB4, "값이 리스트인 딕셔너리", K4)
cl = {"id": "c-l", "lines": ['scores = {"kim": [90, 85, 77],', '          "lee": [70, 95, 88],', '          "park": [60, 75, 99]}', 'print(scores["lee"])', 'print(scores["lee"][1])', "for name, s in scores.items():", "    print(name, sum(s), max(s))"], "n": 1,
      "out": ["[70, 95, 88]", "95", "kim 252 90", "lee 253 95", "park 234 99"]}
LT = 200
o += cell(cl, 96, LT, 900, sel=True)
o.append(tag(lx(96, "[70, 95, 88]") + 40, oy(cl, LT, 0), "lee의 점수 리스트", K4, 1, 26))
o.append(tag(lx(96, "[70, 95, 88]") + 40, oy(cl, LT, 1), "그 리스트의 1번", K4, 2, 26))
o.append(tag(lx(96, "park 234 99") + 40, oy(cl, LT, 3), "s가 리스트라 sum, max를 써요", K4, 3, 26))
o.append(name_label("scores", 1060, 200, K4))
o += row_of("lv", [('"kim"', "[90, 85, 77]"), ('"lee"', "[70, 95, 88]"), ('"park"', "[60, 75, 99]")], 1060, 250, 246, 160, 13, K4, K4BG, state=["off", "on", "off"], fs=24, kfs=24)
o.append(slots("lvs", ["70", "95", "88"], 1150, 520, 160, 110, K4, K4BG, hi=(1,), fs=40, attrs=' data-build-in="fly order 1" data-from="lv1-v"'))
o.append(arrow(1060 + 259 + 123, 420, 1060 + 259 + 123, 500, K4, 1))
o.append(box(2, 1150 + 170 - 8, 520 + 42 - 8, 176, 126, K4, 4, 18))
o.append(hair(1060, 720, 764))
o.append(p(f"position:absolute;left:1060px;top:746px;font-size:26px;font-weight:700;color:{SUB}", "3강과 비교해요", bi("fade", 4)))
o.append(at(1060, 796, mono("scores[1][1]", 32, GRAY) + p(f"font-size:24px;font-weight:700;color:{GRAY};margin-top:6px", "3강 · 1번 학생이 lee라는 걸 외워야 해요"), bi("rise", 4)))
o.append(at(1060, 896, mono('scores["lee"][1]', 32, K4), bi("rise", 4)))
W("x-listval", o, "학생 이름을 키로, 세 과목 점수 리스트를 값으로 저장했어요. scores[\"lee\"]의 결과는 lee의 점수 리스트이고, 그 뒤에 [1]을 적으면 리스트의 1번인 영어 95점이 나와요. 3강에서는 같은 점수를 scores[1][1]로 꺼냈기 때문에 1번 학생이 lee라는 것을 외워야 했어요. for에 items()를 쓰면 s에 점수 리스트가 담겨서 sum과 max로 합계와 최고점을 구해요. 이 파트도 새 커널에서 시작해요.", ("mix", "리스트와 함께 쓰기"))


def order_rows(pre, x, y, rows, w=136, h=96, gap=8, hi_row=None, hi_key=None, order=None, rgap=118, keys=("product", "price", "qty")):
    """A list of order dictionaries: index on the left, one row of small lockers per order."""
    o = []
    for i, vals in enumerate(rows):
        yy = y + i * rgap
        on = hi_row is None or hi_row == i
        o.append(p(f"position:absolute;left:{x}px;top:{yy + h / 2 - 20:.0f}px;width:40px;text-align:right;font-family:{MONO};font-size:28px;font-weight:700;color:{K4 if on else GRAY}", str(i), bi("rise", order)))
        for k, (kk, vv) in enumerate(zip(keys, vals)):
            st = "on" if (on and (hi_key is None or hi_key == k)) else "off"
            o.append(locker(f"{pre}{i}-{k}", f'"{kk}"', vv, x + 60 + k * (w + gap), yy, w, h, K4, K4BG, state=st, fs=22, kfs=18, attrs=bi("rise", order), kid=False))
    return o


ORD3 = [('"note"', "4500", "2"), ('"pen"', "5000", "1"), ('"stamp"', "6500", "3")]
o = [sec("x-dictlist")] + head(EB4, "주문 여러 건은 딕셔너리를 리스트에 담아요", K4)
co = {"id": "c-o", "lines": ['orders = [{"product": "note", "price": 4500, "qty": 2},', '          {"product": "pen", "price": 5000, "qty": 1},', '          {"product": "stamp", "price": 6500, "qty": 3}]',
                             "print(len(orders))", "print(orders[1])", 'print(orders[1]["product"])', 'print(orders[2]["price"] * orders[2]["qty"])'], "n": 2,
      "out": ["3", "{'product': 'pen', 'price': 5000, 'qty': 1}", "pen", "19500"],
      "oattrs": {2: ' id="o-o2" data-build-in="fly order 2" data-from="od1-0"'}}
OT = 200
o += cell(co, 96, OT, 1150, sel=True)
o.append(tag(lx(96, "pen") + 40, oy(co, OT, 2), "바깥은 [번호], 안쪽은 [키]", K4, 2, 26))
o.append(name_label("orders", 1320, 200, K4))
o += order_rows("od", 1300, 250, ORD3, w=146, h=104, rgap=124)
o.append(spot(1, 1300, 250 + 124, 522, 104, pad=10, dim=0.45))
o.append(spot_off(2))
o.append(box(2, 1360 - 8, 250 + 124 - 8, 162, 120, K4, 4, 18))
o.append(hair(1300, 680, 524))
o.append(p(f"position:absolute;left:1300px;top:704px;font-size:26px;font-weight:700;color:{SUB}", "2강과 비교해요", bi("fade", 3)))
o.append(at(1300, 752, mono("orders[1][0]", 32, GRAY) + p(f"font-size:24px;font-weight:700;color:{GRAY};margin-top:4px", "2강 · 0번이 상품 이름이라는 걸 외워야 해요"), bi("rise", 3)))
o.append(at(1300, 862, mono('orders[1]["product"]', 32, K4) + p(f"font-size:24px;font-weight:700;color:{K4};margin-top:4px", "4강 · 키에 product라고 적혀 있어요"), bi("rise", 3)))
W("x-dictlist", o, "2강의 orders는 튜플을 담은 리스트라서 orders[1][0]처럼 번호 두 개로 꺼냈고, 0번이 상품 이름, 1번이 가격이라는 것을 외워야 했어요. 튜플 대신 딕셔너리를 담으면 orders[1][\"product\"]로 적어요. 바깥은 리스트라서 주문 번호를 먼저 적고, 안쪽은 딕셔너리라서 키를 적어요. 코드가 길면 대괄호를 닫기 전에 줄을 바꿔 적어도 돼요.")

o = [sec("x-for")] + head(EB4, "for로 주문을 한 건씩 꺼내요", K4)
cr = {"id": "c-r", "lines": ["for order in orders:", '    print(order["product"], order["price"] * order["qty"])'], "n": 3, "out": ["note 9000", "pen 5000", "stamp 19500"],
      "oattrs": {j: bi("rise", j + 1) for j in range(3)}}
RT = 200
o += cell(cr, 96, RT, 1180, sel=True, fs=27)
o.append(name_label("orders", 1320, 200, K4))
o += order_rows("fr", 1300, 250, ORD3, w=146, h=104, rgap=124)
for i, (m_, pr, q) in enumerate([("note", 4500, 2), ("pen", 5000, 1), ("stamp", 6500, 3)]):
    y = 560 + i * 116
    o.append(f'<div data-build-in="fly order {i + 1}" data-from="fr{i}-0" style="position:absolute;left:96px;top:{y}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
             + mono("order =", 30, K4) + mono(f'{{"product": "{m_}", "price": {pr}, "qty": {q}}}', 28, INK, K4BG) + '</div>')
o.append(caption("order에는 주문 한 건의 딕셔너리가 담겨요.", 950, 3))
W("x-for", o, "딕셔너리를 담은 리스트를 for에 넣으면 주문 한 건의 딕셔너리가 order에 담겨요. 3강에서 2차원 리스트를 for에 넣었을 때 row에 행 리스트가 담긴 것과 같아요. 그다음 order[\"price\"]와 order[\"qty\"]를 곱해 주문마다 금액을 구해요.")

# =====================================================================
# part 5: compare, errors, three shop examples
# =====================================================================
o = [sec("x-compare")] + head(EB5, "리스트, 튜플, 딕셔너리 비교", K5)
cols_x = [96, 420, 900, 1300]
cols_w = [300, 460, 380, 524]
hdr = ["", "리스트", "튜플", "딕셔너리"]
rows_ = [("만들기", '["pen", 5000]', '("pen", 5000)', '{"pen": 5000}'),
         ("조회하기", "xs[0]", "t[0]", 'prices["pen"]'),
         ("값 바꾸기", 'xs[0] = "scissors"', "안 돼요", 'prices["pen"] = 5500'),
         ("추가하기", 'xs.append("scissors")', "안 돼요", 'prices["scissors"] = 4000'),
         ("지우기", "xs.pop(0)", "안 돼요", 'del prices["scissors"]'),
         ("in이 찾는 곳", "값", "값", "키")]
TY0, RH = 220, 104
o.append(f'<div style="position:absolute;left:1280px;top:{TY0 - 8}px;width:544px;height:{64 + RH * len(rows_) + 8}px;background:{K1BG};border-radius:18px"></div>')
for k, h in enumerate(hdr):
    o.append(p(f"position:absolute;left:{cols_x[k]}px;top:{TY0}px;width:{cols_w[k]}px;font-size:30px;font-weight:700;color:{K1 if k == 3 else SUB}", h))
o.append(hair(96, TY0 + 56, 1728, INK, h=3))
for i, r in enumerate(rows_):
    y = TY0 + 64 + i * RH
    for k, v in enumerate(r):
        code = k > 0 and (v[:1] in '[("{xpd' or v.startswith("xs") or v.startswith("t[") or v.startswith("del"))
        col = INK if k != 3 else K1
        if v == "안 돼요":
            col = GRAY
        o.append(p(f"position:absolute;left:{cols_x[k]}px;top:{y + 26}px;width:{cols_w[k]}px;font-family:{MONO if code else SANS};font-size:{28 if code else 30}px;font-weight:700;color:{col if k else SUB};white-space:pre", e(v)))
    o.append(hair(96, y + RH, 1728))
o.append(spot(1, 1280, TY0 - 8, 544, 64 + RH * len(rows_) + 8, pad=6, dim=0.45))
o.append(spot(2, 96, TY0 + 64 + 5 * RH, 1728, RH, pad=6, dim=0.45))
o.append(spot_off(3))
o.append(caption("순서가 중요하면 리스트, 이름으로 찾을 값이면 딕셔너리에 담아요.", 950, 3))
W("x-compare", o, "리스트와 튜플은 번호로, 딕셔너리는 키로 값을 조회해요. 튜플은 만든 뒤에 값을 바꾸거나 추가하거나 지울 수 없어요. 값을 추가할 때 리스트는 append를 쓰고, 딕셔너리는 새 키에 값을 저장해요. in은 리스트와 튜플에서는 값을, 딕셔너리에서는 키를 확인해요. 최근 본 상품처럼 순서가 중요한 값은 리스트에, 가격표처럼 이름으로 찾을 값은 딕셔너리에 담아요.", ("use", "실제로 써 보기"))

o = [sec("x-err")] + head(EB5, "딕셔너리에서 자주 나는 오류 세 가지", K5)
errs = [({"id": "c-e0", "lines": ["scores[0]"], "n": 4, "out": ["KeyError: 0"], "err": True}, 'scores["kim"]', "번호 대신 키를 적어요"),
        ({"id": "c-e1", "lines": ['scores["Lee"]'], "n": 5, "out": ["KeyError: 'Lee'"], "err": True}, 'scores["lee"]', "키는 대문자와 소문자를 구분해요"),
        ({"id": "c-e2", "lines": ['orders["product"]'], "n": 6, "out": ["TypeError: list indices must be integers or slices, not str"], "err": True, "oattrs": {0: ' id="e2-o"'}}, 'orders[0]["product"]', "orders는 리스트예요. 번호부터 적어요")]
for i, (c, good, why) in enumerate(errs):
    y = 210 + i * 245
    o += cell(c, 96, y, 1190)
    o.append(p(f"position:absolute;left:1340px;top:{y + 4}px;font-size:28px;font-weight:900;color:{GR}", "고치기"))
    o.append(at(1340, y + 50, mono(good, 32, INK, "#E6F4EC", "border:3px solid " + GR + ";")))
    o.append(p(f"position:absolute;left:1340px;top:{y + 124}px;width:484px;font-size:24px;font-weight:700;line-height:1.4;color:{SUB}", e(why)))
    o.append(spot(i + 1, 96, y, 1728, 190, pad=10, dim=0.45))
o.append(shake(3, "e2-o"))
o.append(spot_off(4))
W("x-err", o, "scores[0]은 딕셔너리를 리스트처럼 번호로 조회한 코드예요. 파이썬은 0이라는 키를 찾고, 그런 키가 없어서 KeyError가 나요. KeyError 뒤에 나온 0이 찾던 키예요. scores[\"Lee\"]는 대문자 L로 적어서 lee와 다른 키예요. orders[\"product\"]는 리스트에 키를 적은 코드예요. orders는 바깥이 리스트라서 번호부터 적고 그다음에 키를 적어요. scores와 orders는 4파트에서 만든 것을 그대로 쓰기 때문에 셀 번호가 이어져요.")

RECEIPT = ['print("=" * 33)', "print(f\"{'우리 문구':^29}\")", "print(f\"{'2026-11-03  14:30':^33}\")", 'print("=" * 33)', "print(f\"{'상품명':<7}{'단가':>6}{'수량':>3}{'금액':>8}\")", 'print("-" * 33)',
           "total = 0", "count = 0", "for order in orders:", '    amount = order["price"] * order["qty"]', "    print(f\"{order['product']:<10}{order['price']:>8,}{order['qty']:>5}{amount:>10,}\")",
           "    total += amount", '    count += order["qty"]', 'print("-" * 33)', "print(f\"{'수량':<6}{count:>15}\")", "print(f\"{'합계':<6}{total:>25,}\")", 'print("=" * 33)', "print(f\"{'감사합니다':^28}\")"]
RC_OUT = ["=================================", "            우리 문구            ", "        2026-11-03  14:30        ", "=================================", "상품명        단가 수량      금액",
          "---------------------------------", "note         4,500    2     9,000", "pen          5,000    1     5,000", "stamp        6,500    3    19,500", "---------------------------------",
          "수량                  6", "합계                       33,500", "=================================", "           감사합니다            "]
o = [sec("x-receipt")] + head(EB5, "딕셔너리로 주문 내역 다시 출력하기", K5)
crc = {"id": "c-rc", "lines": RECEIPT, "n": 7}
RFS = 20
o += cell(crc, 96, 210, 1150, sel=True, fs=RFS)
o.append(lspot(1, 96 + 87, 210, 1150 - 87, len(RECEIPT) * LH(RFS) + 20, ly(210, 8, RFS) - LH(RFS) / 2, LH(RFS) * 5, bar=K4))
o.append(lspot_off(2))
o.append(tag(96 + 105, 210 + cell_h(crc, RFS) + 50, '2강은 for product, price, qty in orders:, 이번에는 order["price"]처럼 키로 찾아요', K4, 1, 26, lead=False))
o.append(f'<div data-build-in="rise order 2" style="position:absolute;left:1264px;top:250px;width:560px;padding:34px 30px;background:#FFFFFF;border-radius:10px;box-shadow:0 2px 0 rgba(0,0,0,0.04),0 18px 40px rgba(29,35,48,0.16);display:flex;flex-direction:column">'
         + "".join(p(f"font-family:{MONO};font-size:24px;line-height:1.5;white-space:pre;color:{INK}", WIDE(e(l))) for l in RC_OUT) + '</div>')
o.append(zoom(3, 1264, 250 + 34 + 6 * 36, 560, 6 * 36, pad=50, max_scale=2.2))
o.append(zoom_off(4))
W("x-receipt", o, "2강에서 만든 우리 문구 주문 내역을 딕셔너리 리스트로 다시 출력해요. 머리글과 구분선은 2강과 같고, 날짜, 수량 합계, 감사합니다 줄을 추가했어요. 2강에서는 for product, price, qty in orders:로 튜플을 변수 세 개에 나눠 담았어요. 이번에는 order에 주문 한 건의 딕셔너리가 담기니까 order[\"price\"]처럼 키로 조회해요. f-string의 중괄호 안에 키를 적을 때는 작은따옴표를 써서 바깥 큰따옴표와 겹치지 않게 해요. 화면에서는 한글 한 글자를 영어 두 칸 너비로 그렸어요.")

o = [sec("x-cart")] + head(EB5, "수량은 장바구니에서, 가격은 가격표에서 찾아요", K5)
ct = {"id": "c-t", "lines": [PRICES, 'cart = {"note": 2, "stamp": 3}', "total = 0", "for name, qty in cart.items():", "    price = prices[name]", '    print(f"{name} {qty}개 {price * qty:,}원")', "    total += price * qty", 'print(f"합계 {total:,}원")'], "n": 8,
      "out": ["note 2개 9,000원", "stamp 3개 19,500원", "합계 28,500원"], "wide": True}
TT = 200
o += cell(ct, 96, TT, 1100, sel=True)
o.append(name_label("prices", 1260, 200, K1))
o += row_of("tm", M0, 1260, 250, 180, 150, 12, K1, K1BG, state=["on", "off", "on"], fs=36, kfs=22)
o.append(name_label("cart", 1260, 440, K4))
o += row_of("tc", [('"note"', "2"), ('"stamp"', "3")], 1260, 490, 180, 150, 12, K4, K4BG, fs=36, kfs=22)
for i, (k, pr, q, src) in enumerate([("note", 4500, 2, "tm0-v"), ("stamp", 6500, 3, "tm2-v")]):
    y = 700 + i * 96
    o.append(at(1260, y, mono(f'prices["{k}"]', 24, K1), bi("rise", i + 1)))
    o.append(p(f"position:absolute;left:1510px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK};white-space:pre", f"{pr}", f' data-build-in="fly order {i + 1}" data-from="{src}"'))
    o.append(p(f"position:absolute;left:1600px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK};white-space:pre", f"× {q} = {pr * q:,}", bi("rise", i + 1)))
o.append(caption("상품 가격이 바뀌면 prices만 고쳐요.", 950, 3))
W("x-cart", o, "prices는 상품 이름으로 가격을 찾는 딕셔너리이고, cart는 상품 이름으로 수량을 찾는 딕셔너리예요. for로 cart의 상품 이름과 수량을 꺼내고, 그 이름으로 prices[name]을 조회하면 가격이 나와요. 가격과 수량을 곱해 한 줄씩 출력하고 total에 더해요. 가격표에 없는 상품이 장바구니에 있으면 KeyError에서 멈춰요. 가격을 장바구니에 함께 저장하지 않았기 때문에 상품 가격이 바뀌면 prices만 고쳐요.")

o = [sec("x-sold")] + head(EB5, "상품별 판매 수량 세기", K5)
csd = {"id": "c-sd", "lines": ['orders = [{"product": "note", "qty": 2},', '          {"product": "pen", "qty": 1},', '          {"product": "note", "qty": 1},', '          {"product": "stamp", "qty": 2},', '          {"product": "pen", "qty": 3}]',
                               "sold = {}", "for order in orders:", '    name = order["product"]', '    sold[name] = sold.get(name, 0) + order["qty"]', "print(sold)", 'print(sold["pen"])', "print(sum(sold.values()))"], "n": 9,
       "out": ["{'note': 3, 'pen': 4, 'stamp': 2}", "4", "9"], "oattrs": {2: COUNT(3, 900)}}
SDT = 196
o += cell(csd, 96, SDT, 1060, sel=True, fs=26)
o.append(f'<div{bi("fade", 1)} style="position:absolute;left:{96 + 87}px;top:{ly(SDT, 8, 26) - LH(26) / 2:.0f}px;width:{1060 - 89}px;height:{LH(26):.0f}px;background:rgba(15,124,134,0.12);border-left:6px solid {K3};border-radius:6px"></div>')
o.append(tag(lx(96, "{'note': 3, 'pen': 4, 'stamp': 2}", 26) + 36, oy(csd, SDT, 0, 26), "상품별 수량", K5, 3, 24))
o.append(tag(lx(96, "4", 26) + 36, oy(csd, SDT, 2, 26), "모두 9개", K5, 3, 24))
sold_rows = [("note", 2), ("pen", 1), ("note", 1), ("stamp", 2), ("pen", 3)]
o.append(name_label("orders", 1230, 200, K4))
for i, (m_, q) in enumerate(sold_rows):
    y = 250 + i * 70
    o.append(p(f"position:absolute;left:1230px;top:{y}px;height:56px;padding:0 20px;border-radius:12px;background:{K4BG};font-family:{MONO};font-size:26px;font-weight:700;line-height:56px;color:{INK};white-space:pre", f"{m_:<7} {q}", f' id="sd-o{i}"'))
o.append(name_label("sold", 1230, 640, K3, 2))
for k, (nm, v, src) in enumerate([('"note"', "3", "sd-o2"), ('"pen"', "4", "sd-o4"), ('"stamp"', "2", "sd-o3")]):
    o.append(locker(f"sdl{k}", nm, v, 1230 + k * 200, 690, 186, 180, K3, K3BG, fs=52, kfs=24, attrs=f' data-build-in="fly order 2" data-from="{src}"'))
for r_ in (0, 2):
    o.append(underline(1, 1236, 1400, 250 + r_ * 70 + 62, K3, 5))
o.append(tag(1450, 250 + 140 + 28, "note는 2 + 1", K3, 1, 26, lead=False))
W("x-sold", o, "3파트에서 단어를 센 코드와 방법이 같아요. 1을 더하던 자리에 주문의 qty를 더하면 상품별 판매 수량이 나와요. note는 2개와 1개를 더해 3, pen은 1개와 3개를 더해 4예요. sum(sold.values())로 구한 전체 판매 수량은 9예요. 이 셀에서 orders를 새로 만들었기 때문에 앞 장에서 쓰던 orders는 이 목록으로 바뀌었어요.")

# =====================================================================
# wrap up
# =====================================================================
o = [sec("trouble")] + head("정리", "오류가 나면 마지막 줄부터 봐요", RED)
tr = [("KeyError: 'scissors'", "없는 키를 조회했어요", "철자 확인, 없어도 되면 get"),
      ("KeyError: 0", "딕셔너리에 번호를 적었어요", 'prices["note"]'),
      ("KeyError: 'Pen'", "키의 대문자와 소문자가 달라요", 'prices["pen"]'),
      ("TypeError: list indices must be integers ...", "리스트에 키를 적었어요", 'orders[0]["product"]'),
      ("{'pen': 5500}", "같은 키를 두 번 적어 하나만 남았어요", "키를 다르게 적기"),
      ("5500 in prices  →  False", "in은 키만 확인해요", "5500 in prices.values()")]
o.append(p(f"position:absolute;left:96px;top:206px;font-size:24px;font-weight:700;color:{GRAY}", "보이는 것"))
o.append(p(f"position:absolute;left:880px;top:206px;font-size:24px;font-weight:700;color:{GRAY}", "원인"))
o.append(p(f"position:absolute;left:1380px;top:206px;font-size:24px;font-weight:700;color:{GRAY}", "고치기"))
o.append(hair(96, 248, 1728, INK, h=3))
o.append(f'<div{STAGGER(1, 120)} style="position:absolute;left:96px;top:252px;width:1728px;height:{108 * len(tr)}px">')
for i, (q, a_, cmd) in enumerate(tr):
    y = 252 + i * 108
    o.append(f'<div style="position:absolute;left:0;top:{y - 252}px;width:1728px;height:108px;border-bottom:2px solid {LINE};display:flex;flex-direction:row;align-items:center">'
             + p(f"width:784px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{RED if 'Error' in q else INK};white-space:pre", e(q))
             + p(f"width:500px;flex:none;font-size:26px;font-weight:700;color:{SUB}", e(a_))
             + p(f"flex:1;{'font-family:' + MONO + ';' if cmd.isascii() else ''}font-size:26px;font-weight:700;color:{GR};white-space:pre", e(cmd)) + '</div>')
o.append('</div>')
o.append(caption("오류 없이 결과만 다르면 같은 키를 두 번 적었는지 확인해요.", 950, 2))
W("trouble", o, "위의 세 줄은 모두 KeyError예요. 마지막 줄에서 KeyError 뒤에 나오는 키를 보고 철자부터 확인해요. 가격표에서 빠진 상품이면 키를 추가하고, 없어도 되는 값일 때만 get으로 바꿔요. 네 번째는 바깥이 리스트인데 키부터 적은 코드예요. 아래 두 줄은 오류 없이 결과만 다르게 나와요. 같은 키를 두 번 적으면 마지막 값만 남고, in은 값을 확인하지 않아요.", ("trouble", "정리"))

o = [sec("cheatsheet")] + head("정리", "하려는 일별 코드 정리", RED)
cheat = [("이름과 값을 짝지어 저장하기", '{"pen": 5000}'), ("꼭 있어야 하는 값 조회하기", 'prices["pen"]'), ("없어도 되는 값 조회하기", 'count.get("scissors", 0)'), ("추가하거나 수정하기", 'prices["scissors"] = 4000'),
         ("지우기", 'del prices["scissors"]   prices.pop("scissors")'), ("키가 있는지 확인하기", '"scissors" in prices'), ("키와 값을 한 쌍씩 꺼내기", "for k, v in prices.items():"), ("개수 세기", "count[w] = count.get(w, 0) + 1")]
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:96px;top:220px;width:1728px;height:{132 * 4}px">')
for i, (when, code) in enumerate(cheat):
    col, row = i % 2, i // 2
    x, y = 96 + col * 880, 220 + row * 132
    o.append(f'<div style="position:absolute;left:{x - 96}px;top:{y - 220}px;width:848px;height:114px;border-bottom:2px solid {LINE}">'
             + p(f"font-size:26px;font-weight:700;color:{SUB}", e(when))
             + p(f"margin-top:8px;font-family:{MONO};font-size:{30 if len(code) < 28 else 27}px;font-weight:700;color:{INK};white-space:pre", e(code)) + '</div>')
o.append('</div>')
o.append(f'<div style="position:absolute;left:96px;top:800px;width:1728px;height:130px;border-radius:20px;background:{INK};display:flex;flex-direction:row;align-items:center;padding:0 44px;gap:36px">'
         + p("font-size:28px;font-weight:700;color:#F2B27A;white-space:nowrap", "다음 · 5강 집합")
         + p("font-size:30px;font-weight:700;color:#F6F5F1", "같은 값을 하나만 저장하는 자료형이에요. 딕셔너리의 키처럼 중복되지 않아요.") + '</div>')
W("cheatsheet", o, "이 장의 코드를 노트북의 마크다운 셀에 옮겨 두면 복습할 때 찾아보기 편해요. 꼭 있어야 하는 값은 대괄호로, 없어도 되는 값은 get으로 조회해요. 같은 키에 다시 저장하면 이전 값이 없어진다는 점에 주의해요. 다음 5강에서는 같은 값을 하나만 저장하는 집합을 배워요.")

# ---------- toc ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [(K1, "만들고 조회하기", "번호와 키의 차이, 가격표 바꾸기, { 키: 값 }, [키]와 KeyError, get", "d-why", "d-short"),
         (K2, "바꾸고 지우기", "추가와 수정, 키의 중복, del과 pop, 키를 확인하는 in", "d-add", "d-in"),
         (K3, "모든 항목 다루기", "keys, values, items, list(), for, sum과 sorted, get으로 개수 세기", "d-views", "d-count"),
         (K4, "리스트와 함께 쓰기", "값이 리스트인 딕셔너리, 딕셔너리를 담은 리스트, for로 주문 꺼내기", "x-listval", "x-for"),
         (K5, "실제로 써 보기", "리스트·튜플과 비교, 오류 세 가지, 주문 내역, 장바구니, 판매 수량", "x-compare", "x-sold")]
TOC_NOTE = "1파트에서 딕셔너리를 만들어 키로 값을 조회하고, 2파트에서 항목을 추가, 수정, 삭제해요. 3파트에서는 for로 모든 항목을 꺼내고, 4파트에서는 딕셔너리와 리스트를 함께 써요. 5파트에서는 리스트, 튜플과 비교한 뒤 쇼핑몰 예제 세 개를 풀어요. 노트북은 1~4파트마다 커널을 새로 시작해 위에서부터 차례로 실행하고, 5파트는 4파트 커널에 이어서 실행해요."
t = [sec("toc"), f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>',
     f'<div{STAGGER(1, 90)} style="position:absolute;left:96px;top:210px;width:1728px;height:{136 * 5}px">']
for i, (c, h, s, a, b) in enumerate(parts):
    y = 210 + i * 136
    t.append(f'<div style="position:absolute;left:0;top:{y - 210}px;width:1728px;height:136px;border-bottom:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:36px">'
             + p(f"width:70px;flex:none;font-size:64px;font-weight:900;color:{c}", str(i + 1))
             + '<div style="flex:1;display:flex;flex-direction:column;gap:6px">' + p(f"font-size:36px;font-weight:700;color:{INK}", h) + p(f"font-size:24px;color:{SUB}", e(s)) + '</div>'
             + p(f"font-size:28px;font-weight:700;color:{GRAY};white-space:nowrap", f"{page[a]}–{page[b]}쪽") + '</div>')
t.append('</div>')
t.append(p(f"position:absolute;left:96px;top:910px;font-size:26px;color:{SUB}", f'{page["ready"]}쪽은 노트북 준비, {page["trouble"]}–{page["cheatsheet"]}쪽은 오류와 코드 정리예요.'))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e(TOC_NOTE)}</aside>\n</section>\n")

DECK_TITLE = "딕셔너리"
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-11-03T01:00:00Z"}, "lists": "css", "title": DECK_TITLE, "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
