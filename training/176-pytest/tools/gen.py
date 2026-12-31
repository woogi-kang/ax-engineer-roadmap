"""Generates every slide of 176 "pytest로 코드 확인하기" and slides/deck.json.

Story: two printed values look right, but the customer who pays exactly 10,000 won loses the discount. The learner turns the
rule into a test, reads the failure screen from the bottom up, picks values on both sides of each boundary, checks that a wrong
amount stops, and then lets the tests find what a teammate broke in last lesson's report.py. Code comes from tools/stages.py,
terminal text from tools/out/*.txt written by tools/demo.py.

Layout rules (tools/DESIGN.md): one focal object per slide, labels on the picture, hairline rows instead of cards,
terminals sized to their lines. Highlights come from tools/highlight.py.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403,E402
from stages import ASSERT, LOOK, PRICE, TEAM, TEST, TEST_REPORT  # noqa: E402

STAGES = {**{"p-" + k: v for k, v in PRICE.items()}, **{"t-" + k: v for k, v in TEST.items()}, **{"r-" + k: v for k, v in TEAM.items()}, "tr": TEST_REPORT}
pen_box = box
PROMPT = "~/shop-report"


OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY, TEAL = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180", "#0B7285"
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96          # side gutter
CW = 0.6        # JetBrains Mono advance width per em


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


ORDER, SECTIONS = [], {}
RECTS = []  # boxes of the slide being drawn, so W() can warn about text that does not fit and boxes that touch


def rect(name, x, y, w, h, need=0):
    if need > w:
        print(f"  넘침 {name}: {need:.0f} > {w}")
    RECTS.append((name, x, y, w, h))


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    if sid not in ORDER:
        ORDER.append(sid)
    for i, (n, x, y, w, h) in enumerate(RECTS):
        if x + w > 1840 and sid != "cover" or y + h > 1040:
            print(f"  밖으로 나감 {sid}: {n}")
        for m_, x2, y2, w2, h2 in RECTS[i + 1:]:
            gap = 0 if n[0] == m_[0] == "글" else 10  # a label may sit close to its own second line
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 + gap and y2 < y + h + gap:
                print(f"  겹침 {sid}: {n} / {m_}")
    RECTS.clear()
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


# geometricPrecision: exact glyph widths (0.6em), so tints, frames and underlines stay on their letters on every screen
def sec(sid, transition="fade"):
    return (f'<section id="{sid}" data-transition="{transition}" style="background:{BG};color:{INK};font-family:{SANS};text-rendering:geometricPrecision;'
            f'font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">')


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:{L}px;top:44px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("첫 테스트", BL), ("실패 읽기", OR), ("여러 값", PUR), ("오류 확인", TEAL), ("틀린 곳 찾기", GR)]


def progress(n):
    """Part progress for a part's first slide: the five parts in a row, only the current one in color."""
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:28px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def caption(text, top=956, order=None, at_delay=0):
    return p(f"position:absolute;left:{L}px;top:{top}px;width:1728px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", text,
             ' id="caption"' + bi("rise", order) + (DELAY(at_delay) if at_delay else ""))


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at="", over=False):
    plain = [html.unescape(re.sub("<[^>]*>", "", t)) for t in text.split("<br>")]
    if not over:
        rect("글 " + plain[0][:12], x, y, w or max(tw(t, size) * (1 if mono else .96) for t in plain), len(plain) * size * 1.35)
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3):
    """A thin leader line from a label (x1, y1) to the thing it explains (x2, y2), ending in a dot."""
    sv = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'
    d = (f'<svg{bi("fade", order)} {sv}><circle cx="{x2}" cy="{y2}" r="7" fill="{color}"/></svg>') if dot else ""
    return (f'<svg{bi("draw", order)} {sv}>'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path d="M{x1},{y1} L{x2},{y2}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None):
    mk = (f'<defs><marker id="ah{zlib.crc32(d.encode()) % 99999}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{zlib.crc32(d.encode()) % 99999})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    da += f' id="{pid}"' if pid else ""
    # a dashed line cannot be drawn with the dash trick, so it fades in
    return (f'<svg{bi("fade" if dashed else "draw", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def code(text, color=INK, size=28, bg="#ECEAE3"):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px;white-space:nowrap">{e(text)}</span>'


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP = 44, 24  # title bar height, top/bottom padding


def ty(top, i, size):
    """Top of line i inside a terminal placed at `top`."""
    return top + TP + TB + i * lh(size)


def tx(left, col, size, pad=32):
    return left + pad + col * size * CW


def theight(n, size):
    return TP + TB + n * lh(size) + TP


def tline(l, size):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        cmd = l[2] if len(l) > 3 and l[3] == "raw" else e(l[2])
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{e(l[1])} $</span> {cmd}')
    if kind == "r":
        return p(st + f"color:{l[2] if len(l) > 2 else T_OUT}", l[1])
    if kind == "m":
        if len(l) > 2:  # the tint fades in on its step (MARK); the span keeps the line's color before that
            return p(st + f"color:{T_OUT};margin:0 -14px;padding:0 14px", f'<span{l[2]} style="display:block;color:{T_CMD};font-weight:700;background:rgba(242,196,109,.14);margin:0 -14px;padding:0 14px">'
                     + e(l[1].replace("\t", "    ")) + '</span>')
        return p(st + f"color:{T_CMD};font-weight:700;background:rgba(242,196,109,.14);margin:0 -14px;padding:0 14px", e(l[1].replace("\t", "    ")))
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    t = l[1].replace("\t", "    ")
    return p(st + f"color:{col}", e(t) if t else "&#160;")


def term(lines, left, top, w, size=28, tid="term", attrs="", title=None, h=None, shadow=None, extra=""):
    hh = h or theight(len(lines), size)
    plain = [re.sub("<[^>]*>", "", l[2] if l[0] == "$" else l[1]) for l in lines]
    rect(tid, left, top, w, hh, 64 + max(tw(html.unescape(t), size) + (tw(l[1], size) + 3 * size * CW if l[0] == "$" else 0) for t, l in zip(plain, lines)))
    sh = f"box-shadow:{shadow};" if shadow else ""
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px 32px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + (p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM}", e(title)) if title else "") + '</div>']
    o += [tline(l, size) for l in lines]
    o.append('</div>')
    return "".join(o)


def cmdcol(prompt):
    return len(prompt) + 3



# ---------- text width, real output, file panel, window, "why" box ----------
def tw(text, size):
    """Width of monospaced text; Hangul falls back to Noto Sans KR (0.92em)."""
    return sum(size * (0.92 if ord(c) > 0x1100 else CW) for c in text)


def under(order, lines, i, text, left, top, size, color):
    """A pen underline below `text` on line i of a terminal drawn with the same lines."""
    l = lines[i]
    full = f"{l[1]} $ {l[2]}" if l[0] == "$" else l[1]
    a = full.index(text)
    x = left + 32 + tw(full[:a], size)
    return underline(order, int(x), int(x + tw(text, size)), ty(top, i, size) + lh(size) - 5, color)


def frame(order, lines, i, text, left, top, size, color):
    """A pen box around `text` on line i of a terminal."""
    l = lines[i]
    full = f"{l[1]} $ {l[2]}" if l[0] == "$" else l[1]
    a = full.index(text)
    return pen_box(order, int(left + 32 + tw(full[:a], size)) - 10, ty(top, i, size) + 2, int(tw(text, size)) + 20, lh(size) - 4, color)


def out(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", name + ".txt")) as f:
        return f.read().rstrip("\n").split("\n")


def ses(name, a=0, b=None, err=()):
    """Lines a..b of a saved run (tools/out). `$ cmd` gets the deck's prompt; lines starting with a word in err turn red."""
    o = []
    for t in out(name)[a:b]:
        if t.startswith("$ "):
            o.append(("$", PROMPT, t[2:]))
        else:
            o.append(("e" if err and t.startswith(tuple(err)) else "o", t))
    return o


KW = r"\b(?:def|return|for|in|if|elif|else|import|from|with|as|and|not|or|True|False|None|assert|raise)\b"
PYTOK = re.compile(r'(?P<s>f?"[^"]*")|(?P<k>' + KW + r')|(?P<n>\b\d+\b)')
PYCOL = {"s": GR, "k": PUR, "n": OR}


def pyhtml(t):
    """One line of Python with quiet colors: strings, keywords, numbers."""
    o, i = [], 0
    for k in PYTOK.finditer(t):
        o.append(e(t[i:k.start()]))
        o.append(f'<span style="color:{PYCOL[k.lastgroup]}">{e(k[0])}</span>')
        i = k.end()
    return "".join(o) + e(t[i:])


def stage(name, a, b):
    """Lines a..b (1-based, both ends included) of a file at a stage, with their numbers."""
    ls = STAGES[name].split("\n")
    return [(n, ls[n - 1]) for n in range(a, b + 1)]


def find(name, text):
    """The number of the first line of a stage that has this text."""
    return next(n for n, t in enumerate(STAGES[name].split("\n"), 1) if text in t)


def codebox(name, lines, left, top, w, size=28, fid="file", attrs="", h=None, hot=None):
    """A light editor panel. lines: (number, text) pairs or plain text. hot: {number: color or (color, order)} tints a line."""
    lines = [(i, t) if isinstance(t, str) else t for i, t in enumerate(lines, 1)]
    hot = hot or {}
    hh = h or cheight(len(lines), size)
    rect(fid, left, top, w, hh, 76 + 20 + max(tw(t, size) for _, t in lines))
    o = [f'<div id="{fid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{CARD};border-radius:18px;box-shadow:{SH_HERO};overflow:hidden">',
         '<div style="height:60px;background:#ECEAE3;display:flex;align-items:center;padding:0 28px">' + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{INK};white-space:nowrap", e(name)) + '</div>',
         f'<div style="padding:16px 0 0 0;font-family:{MONO}">']
    for n, t in lines:
        st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;color:{INK}"
        c = hot.get(n)
        band = ""
        if c:
            c, order = c if isinstance(c, tuple) else (c, None)
            band = f'<span{MARK(order) if order else ""} style="position:absolute;left:0;top:0;width:100%;height:100%;background:{tint(c, .13)}"></span>'
        o.append(p("position:relative;" + st, band + f'<span style="position:relative;display:inline-block;width:76px;padding-right:24px;text-align:right;color:#B4B0A6;font-size:{size - 6}px">{n or ""}</span><span style="position:relative">{pyhtml(t) or "&#160;"}</span>'))
    o.append('</div></div>')
    return "".join(o)


def cheight(n, size):
    return 76 + n * lh(size) + 24


def cx(left, col_text, size):
    """x of the character after col_text inside a codebox placed at left."""
    return left + 76 + tw(col_text, size)


def fy(top, i, size):
    """Top of line i inside a filebox placed at `top`."""
    return top + 76 + i * lh(size)


def why(text, color=BL, top=944):
    """The course's one-line "why" box, always at the bottom left."""
    rect("왜 박스", L, top, 28 * 2 + 300 + tw(text, 28) * .94, 68)
    return (f'<div id="whybox" style="position:absolute;left:{L}px;top:{top}px;height:68px;background:{tint(color, .08)};border:2px solid {tint(color, .35)};border-radius:14px;padding:0 28px;'
            f'display:flex;flex-direction:row;align-items:center;gap:22px;white-space:nowrap">'
            + p(f"font-size:28px;font-weight:900;color:{color}", "왜 이렇게 쓰나요?") + p(f"font-size:28px;color:{INK}", text) + '</div>')


def num(n, x, y, color, order=None, size=56, at=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * .54:.0f}px;font-weight:900;line-height:{size}px;text-align:center",
             str(n), bi("fade", order) + at)


def rows(x, y, w, data, cols, row_h, order_of=None, at_of=None, kind="fade"):
    """Hairline rows (no cards). cols: list of (x offset, width, style); data rows are lists of html strings."""
    o = []
    for i, r in enumerate(data):
        yy = y + i * row_h
        od = order_of(i) if order_of else None
        o.append(hair(x, yy, w))
        for (cx, cw, st), cell in zip(cols, r):
            o.append(p(f"position:absolute;left:{x + cx}px;top:{yy}px;width:{cw}px;height:{row_h}px;display:flex;align-items:center;{st}", f"<span>{cell}</span>", bi(kind, od) + (at_of(i) if at_of and od else "")))
    o.append(hair(x, y + len(data) * row_h, w))
    return o


def m(text, color=INK, size=30):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap">{e(text)}</span>'

RUN = "앞으로 나오는 터미널 출력은 모두 실제로 실행한 결과예요."



def pt(name, a=0, b=None, pct=False):
    """Lines a..b of a saved pytest run in pytest's own colors: green dots, red F, red E lines, a bright > line.
    The [100%] at the far right of the dots line is dropped unless pct, so a terminal can be narrower than 80 columns."""
    o = []
    for l in ses(name, a, b):
        t = l[1] if l[0] != "$" else ""
        if l[0] == "$":
            o.append(l)
        elif re.match(r"(test_\w+\.py )?[.F]+ +\[", t):
            k = re.match(r"(test_\w+\.py )?([.F]+)( +\[.*)", t)
            o.append(("r", e(k[1] or "") + "".join(f'<span style="color:{T_ERR if c == "F" else T_OK}">{c}</span>' for c in k[2]) + (f'<span style="color:{T_DIM}">{k[3]}</span>' if pct else "")))
        elif t.startswith(("E ", "FAILED", "ERROR")) or re.search(r"\d+ failed", t):
            o.append(("e", t))
        elif re.search(r"\d+ passed", t):
            o.append(("g", t))
        elif t.startswith("> "):
            o.append(("y", t))
        elif t.startswith(("===", "___", "platform", "rootdir", "configfile")):
            o.append(("d", t))
        else:
            o.append(l)
    return o


def li(lines, text):
    """Index of the first terminal line that has this text."""
    return next(i for i, l in enumerate(lines) if text in re.sub("<[^>]*>", "", l[2] if l[0] == "$" else l[1]))


def pay(name):
    ns = {}
    exec(PRICE[name], ns)
    return ns["pay"]


def dot(x, y, color, full=True, r=15, order=None):
    fill = color if full else BG
    return (f'<svg{bi("pop", order)} viewBox="0 0 {2 * r + 12} {2 * r + 12}" style="position:absolute;left:{x - r - 6}px;top:{y - r - 6}px;width:{2 * r + 12}px;height:{2 * r + 12}px;overflow:visible">'
            f'<circle cx="{r + 6}" cy="{r + 6}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="6"/></svg>')


def bar(x1, x2, y, color, order=None, arrow=True, h=18):
    tip = f'<path d="M{x2 - 2},{y - 26} L{x2 + 40},{y} L{x2 - 2},{y + 26} z" fill="{color}"/>' if arrow else ""
    return (f'<svg{bi("fade", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<rect x="{x1}" y="{y - h / 2}" width="{x2 - x1}" height="{h}" fill="{color}"/>{tip}</svg>')


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};text-rendering:geometricPrecision;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">파이썬 프로그래밍 19강</p>',
       f'<h1{SLAM(1)} style="font-size:112px;font-weight:900;line-height:1.15;color:#F6F5F1">pytest로<br>코드 확인하기</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">할인 규칙을 테스트로 적어 두고<br>코드를 고칠 때마다 확인해요</p>']
fq = pt("fail-q")
cov.append(term([fq[0], fq[1]] + fq[li(fq, "> "):li(fq, "where")] + [fq[-1], ("o", "")] + pt("fixed-q"), 1010, 268, 1120, size=26, tid="cov-term", extra="background:#262D3A"))
cov.append(shine(2, "cov-term"))
W("cover", cov, "할인 규칙을 테스트로 적어 두고 pytest로 확인하는 방법을 배워요. 처음에 쓸 코드는 결제 금액을 계산하는 짧은 함수예요. 금액 두 개를 넣어 봤을 때는 맞았는데, 딱 만 원을 주문한 고객은 할인을 못 받아요. 이 버그를 테스트로 찾고, 실패 화면을 읽고, 여러 금액을 한꺼번에 확인해요. 마지막에는 동료가 지난 강의의 report.py에서 잘못 고친 줄도 테스트로 찾아요. 오른쪽 화면은 위가 고치기 전, 아래가 등호 하나를 추가한 뒤의 결과예요.", ("intro", "들어가기"))
ORDER.append("toc")

o = [sec("prep")] + head("들어가기", "18강의 shop-report 폴더 준비하기", BL)
o.append(lab(L, 204, "18강을 했으면", BL, 34))
o.append(term([("$", "~", "cd ~/shop-report")] + ses("report-ok", 3), L, 260, 836, size=32, tid="t-old", title="터미널"))
o.append(lab(988, 204, "18강을 건너뛰었으면", OR, 34))
o.append(term([("$", "~", "uv init --no-package shop-report"), ("$", "~", "cd shop-report")], 988, 260, 836, size=32, tid="t-new", title="터미널"))
o.append(lab(988, 470, f'실습 1단계의 시작 파일 {m("report.py", OR, 30)} {m("mon.txt", OR, 30)}<br>{m("tue.txt", OR, 30)}를 이 폴더에 넣어요.', INK, 32))
data = [[m("price.py", BL, 34), "결제 금액을 반환하는 함수", "1파트에서 만들어요"], [m("test_price.py", BL, 34), "price.py를 확인하는 테스트", "1~4파트에서 추가해요"], [m("test_report.py", BL, 34), "18강의 report.py를 확인하는 테스트", "5파트에서 만들어요"]]
o += rows(L, 640, 1728, data, [(0, 420, ""), (440, 720, f"font-size:34px;font-weight:700;color:{INK}"), (1200, 520, f"font-size:32px;color:{SUB}")], 96)
W("prep", o, "지난 강의에서 만든 shop-report 폴더를 이어서 써요. 18강을 건너뛰었으면 새 폴더를 만들고, 실습 1단계에 있는 시작 파일 세 개를 받아 넣어요. uv run report.py tue.txt를 실행해서 볼펜 15000이 나오면 준비가 끝났어요. 4파트까지는 새로 만드는 price.py와 test_price.py만 쓰고, report.py는 5파트에서 써요. " + RUN)

# ---------- part 1 ----------
EB1 = "1. 첫 테스트 작성하기"
o = [sec("look")] + head(EB1, "두 값을 넣어 봤더니 둘 다 맞아요", BL)
o.append(p(f"position:absolute;left:{L}px;top:196px;width:1728px;font-size:38px;line-height:1.4;color:{INK}", f'할인 규칙: <b style="color:{BL}">10,000원 이상 주문하면 1,000원을 할인해요</b>'))
o.append(codebox("price.py", stage("p-bug", 1, 4), L, 284, 836, 34, fid="c-price"))
o.append(codebox("try_price.py", LOOK.rstrip("\n").split("\n"), 988, 284, 836, 34, fid="c-try", h=cheight(4, 34)))
o.append(term(ses("look"), L, 640, 836, size=36, tid="t-look", title="터미널", attrs=bi("rise", 1)))
o.append(lab(988, 700, "4,500원은 그대로 4,500원", GR, 36, order=2))
o.append(lab(988, 760, "15,000원은 할인해서 14,000원", GR, 36, order=2))
o.append(lab(988, 846, "그런데 이 코드에는 버그가 있어요.", INK, 40, order=3))
o.append(progress(1))
W("look", o, "넣어 본 두 값이 맞아도 코드에 버그가 남아 있을 수 있어요. price.py의 pay 함수는 주문 금액을 받아 결제 금액을 반환해요. 규칙은 만 원 이상 주문하면 천 원을 할인하는 것이에요. try_price.py에서 두 금액을 넣어 출력하니 4500원은 그대로, 15000원은 14000원이 나왔어요. 둘 다 맞지만 코드에는 틀린 곳이 하나 있어요. 다음 장으로 넘어가기 전에 price.py 둘째 줄을 할인 규칙과 비교해 봐요.", ("first", "첫 테스트 작성하기"))

o = [sec("edge")] + head(EB1, "딱 10,000원을 주문한 고객만 할인을 못 받았어요", BL)
ax = lambda v: 260 + (v - 4000) / 12000 * 1440
o.append(lab(L, 214, "규칙: 10,000원 이상", GR, 36))
o.append(bar(ax(10000), 1700, 330, GR))
o.append(dot(ax(10000), 330, GR))
o.append(lab(L, 424, f'코드: {m("total > 10000", RED, 36)}', INK, 36, order=1))
o.append(bar(ax(10000), 1700, 540, RED, order=1))
o.append(dot(ax(10000), 540, RED, full=False, order=1))
o.append(lab(int(ax(10000)) - 440, 512, "10,000원만 빠져요", RED, 36, order=1, w=400, align="right"))
o.append(hair(200, 640, 1540, "#8E8A80", h=4))
for v, t in ((4500, "4,500"), (10000, "10,000"), (15000, "15,000")):
    o.append(hair(int(ax(v)) - 2, 624, 4, "#8E8A80", h=34))
    o.append(lab(int(ax(v)) - 100, 668, t, INK, 32, w=200, align="center"))
o.append(term([("$", PROMPT, "uv run try_price.py"), ("d", "..."), ("o", out("look3")[3])], L, 760, 836, size=34, tid="t-edge", title="pay(10000)을 추가로 출력하면", attrs=bi("rise", 2)))
o.append(lab(988, 800, "9,000원이어야 하는데<br>10,000원이 나와요", RED, 40, order=2))
o.append(lab(988, 924, "앞에서 넣어 보지 않은 금액이에요", INK, 34, order=2))
W("edge", o, "만 원 이상이라는 말에는 만 원도 들어가는데, 코드에는 등호 없이 크다만 적혀 있어서 딱 만 원이 빠졌어요. 그림에서 위 막대는 채운 점으로, 아래 막대는 빈 점으로 시작해요. 차이는 이 점 하나, 만 원뿐이라서 4500원과 15000원을 넣었을 때는 몰랐어요. 게다가 누가 price.py를 고칠 때마다 이 금액들을 다시 출력해서 눈으로 비교해야 해요.")

o = [sec("assert")] + head(EB1, "assert는 맞으면 넘어가고 틀리면 멈춰요", BL)
o.append(codebox("try_price.py", [(3, "assert pay(15000) == 14000")], L, 206, 836, 34, fid="c-a1", hot={3: GR}))
o.append(term(ses("assert-ok"), L, 390, 836, size=32, tid="t-a1", title="맞을 때"))
o.append(lab(L, 640, "아무것도 출력하지 않아요.<br>종료 코드 0은 성공했다는 뜻이에요.", GR, 34))
o.append(codebox("try_price.py", [(4, "assert pay(10000) == 9000")], 988, 206, 836, 34, fid="c-a2", hot={4: RED}, attrs=bi("fade", 1)))
ab = ses("assert-bad", err=["AssertionError"])
o.append(term([ab[0], ab[1], ("d", "...")] + ab[3:], 988, 390, 836, size=26, tid="t-a2", title="틀릴 때", attrs=bi("rise", 1)))
o.append(lab(988, 744, "멈췄지만 실제로 얼마가 나왔는지는<br>알 수 없어요.", RED, 34, order=1))
o.append(why("맞는 값을 코드로 적어 두면, 고칠 때마다 눈으로 다시 비교하지 않아도 돼요."))
W("assert", o, "assert 뒤에는 맞아야 하는 조건을 적어요. 조건이 맞으면 아무것도 출력하지 않고 다음 줄로 넘어가고, 틀리면 AssertionError로 멈춰요. 종료 코드는 18강에서 본 번호이고 0이면 성공이에요. 숫자를 눈으로 비교하지 않아도 되지만, pay(10000)이 얼마를 반환했는지는 나오지 않아요. 처음 틀린 줄에서 멈추니 그 아래 줄도 확인하지 못해요. pytest로 실행하면 같은 assert를 쓰면서 실제로 나온 값을 보고, 나머지 테스트도 끝까지 확인해요.")

o = [sec("add")] + head(EB1, "pytest를 개발용 패키지로 추가하기", BL)
ad = ses("add")
o.append(term(ad, L, 206, 836, size=30, tid="t-add", title="터미널"))
o.append(under(1, ad, 0, "--dev", L, 206, 30, T_OK))
py = out("pyproject")[1:]
dg = py.index("[dependency-groups]")
o.append(codebox("pyproject.toml", [(dg - 1, py[dg - 2]), (dg, "")] + [(dg + 1 + i, t) for i, t in enumerate(py[dg:dg + 4])], 988, 206, 836, 32, fid="c-toml", hot={dg + 1: (BL, 1), dg + 3: (BL, 1)}))
data = [[m("uv add 패키지", INK, 34), "프로그램을 실행할 때 필요한 것", m("dependencies", GRAY, 30)], [m("uv add --dev 패키지", BL, 34), "개발할 때만 필요한 것", m("[dependency-groups] dev", BL, 30)]]
o += rows(L, 680, 1728, data, [(0, 560, ""), (580, 640, f"font-size:34px;font-weight:700;color:{INK}"), (1240, 488, "")], 100, order_of=lambda i: 2, at_of=lambda i: DELAY(i * 150))
W("add", o, "pytest는 테스트를 찾아 실행하는 도구예요. report.py로 매출만 보는 팀원에게는 필요 없고 개발하는 사람에게만 필요해서 --dev를 붙여요. pyproject.toml을 열면 dependency-groups의 dev에 따로 적혀 있어요. pytest 하나를 추가했는데 패키지 다섯 개가 나온 것은 pytest가 쓰는 패키지도 함께 설치됐기 때문이에요. uv run을 실행하면 dev에 적은 패키지도 준비되니 더 설정할 것은 없어요.")

o = [sec("first")] + head(EB1, "할인 규칙을 테스트 함수로 적기", BL)
o.append(codebox("test_price.py", TEST["one"].rstrip("\n").split("\n"), L, 206, 1000, 38, hot={1: (GR, 1), 4: (BL, 2), 5: (OR, 3)}, fid="c-one"))
for i, (y, c, t, d) in enumerate([(276, GR, "확인할 함수를 불러와요", "17강의 import예요"), (396, BL, "이름은 test_로 시작해요", "pytest가 이 이름을 보고 찾아요"), (516, OR, "맞아야 하는 조건을 적어요", "왼쪽은 실제 값, 오른쪽은 기대한 값")], 1):
    o.append(num(i, 1150, y, c, order=i))
    o.append(lab(1226, y - 6, t, c, 36, order=i))
    o.append(lab(1226, y + 44, d, SUB, 30, order=i))
one = pt("one", pct=True)
o.append(term([one[0]] + one[5:], L, 640, 1520, size=30, tid="t-one", title="터미널", attrs=bi("rise", 4)))
W("first", o, "테스트는 이름이 test_로 시작하는 함수예요. test_price.py를 만들고 price.py에서 pay를 불러온 다음, 함수 안에 앞 장에서 쓴 assert를 그대로 적어요. 왼쪽은 함수가 실제로 반환한 값, 오른쪽은 규칙대로라면 나와야 하는 기대한 값이에요. 테스트 함수는 pytest가 찾아서 호출하니, 호출하는 줄은 적지 않아도 돼요. collected 1 item은 테스트를 하나 찾았다는 뜻이고, 파일 이름 뒤의 점은 그 테스트가 통과했다는 표시예요. 화면에서는 맨 위의 버전과 폴더 정보를 뺐어요.")

o = [sec("names")] + head(EB1, "이름이 test로 시작하지 않으면 pytest가 못 찾아요", BL)
tree = [("price.py", GRAY, "읽지 않아요"), ("try_price.py", GRAY, "읽지 않아요"), ("test_price.py", BL, "읽어요")]
o.append(lab(L, 206, "1. 파일 이름", BL, 34))
for i, (f, c, d) in enumerate(tree):
    y = 266 + i * 84
    o.append(hair(L, y, 760))
    o.append(lab(L + 16, y + 18, f, INK if c == BL else "#8E8A80", 36, mono=True))
    o.append(lab(L + 480, y + 20, d, c, 32))
o.append(lab(L, 556, "2. 그 안의 함수 이름", BL, 34, order=1))
for i, (f, c, d) in enumerate([("def test_15000_gets_discount():", BL, ""), ("def check_15000_gets_discount():", RED, "지나쳐요")]):
    y = 616 + i * 84
    o.append(hair(L, y, 760, order=1))
    o.append(lab(L + 16, y + 20, f, INK if c == BL else RED, 32, mono=True, order=1))
nn = pt("noname")
n2 = [nn[0], ("o", nn[5][1].strip()), ("y", nn[7][1].strip("= ")), nn[-2], nn[-1]]
assert "no tests ran in 0.01s" in nn[7][1]
o.append(term(n2, 940, 206, 884, size=30, tid="t-nn", title="check_로 적었을 때", attrs=bi("rise", 2)))
o.append(frame(3, n2, 2, "no tests ran", 940, 206, 30, T_ERR))
o.append(lab(940, 580, "실패 표시가 없어서<br>통과한 줄 알기 쉬워요", RED, 38, order=3))
o.append(lab(940, 706, f'통과했으면 {m("1 passed", GR, 34)}가 나와요.<br>종료 코드도 0 대신 5가 나왔어요.', INK, 34, order=3))
o.append(lab(L, 860, "테스트를 새로 쓰면 pytest가 몇 개를 찾았는지부터 확인해요.", INK, 38, order=3))
W("names", o, "pytest는 이름을 보고 테스트를 찾아요. 파일 이름은 test_로 시작하거나 _test로 끝나야 하고, 함수 이름은 test로 시작해야 해요. 그래서 try_price.py에 적은 assert는 pytest로 실행되지 않아요. 오른쪽은 함수 이름을 check_로 시작하게 적었을 때예요. 실패했다는 표시 없이 no tests ran만 나와서 통과한 줄 알고 넘어가기 쉬워요. collected 뒤의 숫자가 내가 쓴 테스트 수와 같은지 먼저 확인해요. 테스트를 하나도 못 찾으면 종료 코드도 0이 아닌 5예요. 화면에서는 버전과 폴더 정보, 등호로 그은 줄을 뺐어요.")

# ---------- part 2 ----------
EB2 = "2. 실패 화면 읽기"
o = [sec("fail")] + head(EB2, "실패 화면을 아래에서 위로 읽는 순서", OR)
SZ = 26
ff = pt("fail-q", pct=True)
o.append(term(ff, L, 196, 1312, size=SZ, tid="t-fail", title="10,000원 테스트를 추가하고 실행했어요"))
for i, (t, y2, a_, b_) in enumerate([("1 failed", 878, "몇 개가 틀렸나", "한 개 실패, 한 개 통과"), ("FAILED", 742, "어느 테스트인가", "파일::함수 이름"), ("> ", 392, "어느 줄에서 멈췄나", "꺾쇠(>)가 붙은 줄"), ("E       assert", 540, "무엇이 달랐나", "E로 시작하는 줄")], 1):
    k = li(ff, t)
    y, ln = ty(196, k, SZ), ff[k][1]
    x2 = L + 32 + int(tw(ln, SZ)) + 12
    o.append(pen_box(i, L + 20, y - 1, x2 - L - 20, lh(SZ) + 1, T_CMD, width=4))
    o.append(lead(x2 + 6, y + 19, 1446, y2 + 26, OR, order=i, dot=False))
    o.append(num(i, 1450, y2, OR, order=i, size=52))
    o.append(lab(1518, y2 - 4, a_, INK, 32, order=i))
    o.append(lab(1518, y2 + 42, b_, SUB, 24, order=i))
o.append(progress(2))
W("fail", o, "실패하면 화면이 길게 나오지만 맨 아래부터 네 군데만 보면 돼요. 딱 만 원을 넣는 테스트를 하나 추가하고 실행한 화면이에요. 먼저 마지막 줄에서 몇 개가 틀렸는지 보고, 그 위의 FAILED 줄에서 어느 파일의 어느 테스트인지 확인해요. 더 위로 올라가면 꺾쇠가 붙은 줄이 있는데, 여기서 멈췄다는 표시예요. 바로 아래 E로 시작하는 줄에는 실패한 이유가 나와요. 맨 위의 점과 F는 테스트를 실행한 순서대로 나오고, 점은 통과, F는 실패예요. -q는 버전과 폴더 정보를 빼고 짧게 보여 주는 옵션이에요.", ("failread", "실패 화면 읽기"))

o = [sec("eline")] + head(EB2, "E 줄의 왼쪽은 실제 값, 오른쪽은 기대한 값", OR)
o.append(term([("e", "E       assert 10000 == 9000"), ("e", "E        +  where 10000 = pay(10000)")], L, 206, 1728, size=60, tid="t-e"))
yy = ty(206, 0, 60) + lh(60)
o.append(underline(1, int(tx(L, 15, 60)), int(tx(L, 20, 60)), yy - 8, T_CMD, 7))
o.append(underline(2, int(tx(L, 24, 60)), int(tx(L, 28, 60)), yy - 8, T_OK, 7))
o.append(lab(L, 560, "실제 값", OR, 44, order=1))
o.append(lab(L, 626, "함수가 반환한 값이에요.<br>어떤 호출에서 나왔는지는 둘째 줄에 있어요.", INK, 34, order=1))
o.append(lab(988, 560, "기대한 값", GR, 44, order=2))
o.append(lab(988, 626, "테스트에 적은 값이에요.<br>할인 규칙대로면 9,000원이 나와야 해요.", INK, 34, order=2))
o.append(lab(L, 800, f'{m("10000", OR, 38)}이 그대로 나왔으니 할인이 안 됐어요. {m("pay", INK, 38)}에서 할인을 정하는 줄을 확인해요.', INK, 38, order=3))
o.append(why("그냥 assert로는 AssertionError만 나와요. pytest로 실행하면 두 값을 보고 원인을 찾아요.", OR))
W("eline", o, "E 줄에는 실제로 나온 값과 테스트에 적은 값이 나란히 나와요. 테스트에는 assert pay(10000) == 9000이라고 적었는데, 화면에는 pay(10000) 자리에 함수가 반환한 10000이 나왔어요. where로 시작하는 둘째 줄은 이 10000이 pay(10000)에서 나왔다는 뜻이에요. 만 원을 넣었는데 만 원이 나왔으니 할인하는 줄이 실행되지 않았어요. assert의 양쪽을 바꿔 적으면 E 줄의 왼쪽과 오른쪽도 바뀌니, 이 강의에서는 함수를 항상 왼쪽에 적어요.")

o = [sec("fix")] + head(EB2, "등호 하나를 추가하면 두 테스트가 모두 통과해요", OR)
o.append(codebox("price.py", stage("p-bug", 1, 4), L, 206, 836, 38, fid="c-bug", hot={2: RED}))
o.append(codebox("price.py", stage("p-fixed", 1, 4), 988, 206, 836, 38, fid="c-fixed", hot={2: (GR, 1)}, attrs=bi("fade", 1)))
o.append(lab(L, 546, "딱 10,000원은 할인하지 않아요", RED, 34))
o.append(lab(988, 546, "10,000원 이상이니 등호를 추가해요", GR, 34, order=1))
o.append(term(pt("fixed-q"), L, 612, 1500, size=30, tid="t-fixq", title="터미널", attrs=bi("rise", 2)))
o.append(lab(L, 858, "방금 고친 10,000원과 전에 맞던 15,000원을 명령 한 번으로 확인했어요.", INK, 38, order=2))
o.append(why("전에 쓴 테스트를 남겨 두면, 한 곳을 고치다 다른 금액이 틀어졌을 때도 바로 알아요.", OR))
W("fix", o, "크다를 크거나 같다로 고치니 두 테스트가 모두 통과했어요. 같은 명령을 다시 실행하면 점 두 개와 2 passed가 나와요. 방금 고친 만 원뿐 아니라 전에 맞던 만 오천 원도 그대로 맞는다는 뜻이에요. 값을 출력해서 볼 때는 코드를 고칠 때마다 모든 금액을 다시 비교해야 했는데, 테스트로 적어 두면 명령 한 줄로 끝나요.")

o = [sec("whowrong")] + head(EB2, "함수와 테스트 중 무엇을 고칠지 정하기", OR)
o.append(term([("$", PROMPT, "uv run pytest -q"), ("e", "E       assert 10000 == 9000")], L, 206, 836, size=32, tid="t-w1"))
wr = pt("wrong")
o.append(term([wr[0], wr[li(wr, "E       assert")]], 988, 206, 836, size=32, tid="t-w2"))
o.append(lab(L, 420, "규칙: 10,000원 이상이면 할인해요", INK, 36, order=1))
o.append(lab(L, 480, "10,000원도 할인해야 하니 9,000원이 맞아요", SUB, 32, order=1))
o.append(lab(L, 560, "함수를 고쳐요", RED, 52, order=1, weight=900))
o.append(lab(988, 420, "규칙: 1,000원을 할인해요", INK, 36, order=2))
o.append(lab(988, 480, "15,000원에서 할인하면 14,000원이 맞아요", SUB, 32, order=2))
o.append(lab(988, 560, "테스트를 고쳐요", BL, 52, order=2, weight=900))
o.append(hair(L, 700, 1728))
o.append(lab(L, 730, "실패 화면에는 두 값이 다르다고만 나와요. 어느 쪽이 맞는지는 할인 규칙을 보고 정해요.", INK, 38, order=3))
o.append(lab(L, 806, "규칙을 보지 않고 통과하도록 테스트를 고치면, 틀린 금액이 맞는 값으로 남아요.", RED, 34, order=3))
W("whowrong", o, "실패 화면의 모양이 같아도 고칠 곳은 다를 수 있어서, 할인 규칙부터 확인해요. 왼쪽은 규칙대로면 9000원이 나와야 하니 함수가 틀렸어요. 오른쪽은 만 오천 원에서 천 원을 할인하면 만 사천 원인데, 테스트에 13500이라고 잘못 적었어요. 그래서 테스트를 고쳐요. 규칙을 보지 않고 기대한 값을 실제 값에 맞추면, 그 뒤로는 틀린 금액이 나와도 테스트가 통과해요. AI에게 테스트를 통과하게 고쳐 달라고 했을 때도 테스트 파일이 바뀌었는지 꼭 확인해요.")

# the lab: which values reveal which bug (looked up in a table made by running the three functions)
LABF = {"gt": ("total > 10000", PRICE["bug"]), "amt": ("return total - 100", PRICE["fixed"].replace("total - 1000", "total - 100")), "ok": ("틀린 곳 없음", PRICE["fixed"])}
LABV = [4500, 9999, 10000, 10001, 15000]
got = {}
for k, (_, src) in LABF.items():
    ns = {}
    exec(src, ns)
    got[k] = [ns["pay"](v) for v in LABV]
o = [sec("lab", "none")] + head(EB2, "눌러 보기: 어떤 금액을 넣어야 버그를 찾을까요?", OR)
o.append('<style>.pl button{font-family:' + MONO + ';font-size:28px;font-weight:700;height:64px;padding:0 26px;border-radius:14px;border:2px solid #CFCABF;background:#FFFFFF;color:#4A5262;cursor:pointer}'
         '.pl button.on{background:#B26A00;border-color:#B26A00;color:#FFFFFF}.pl button:focus-visible{outline:4px solid #2459C9;outline-offset:3px}</style>')
o.append(lab(L, 196, "price.py에 숨은 버그", SUB, 28))
o.append(f'<div id="pl-bug" class="pl" style="position:absolute;left:{L}px;top:240px;display:flex;flex-direction:row;gap:14px">' + "".join(f'<button data-v="{k}"{" class=on" if k == "gt" else ""}>{e(t)}</button>' for k, (t, _) in LABF.items()) + '</div>')
o.append(lab(L, 336, "테스트에 넣을 값 (여러 개 골라도 돼요)", SUB, 28))
o.append(f'<div id="pl-val" class="pl" style="position:absolute;left:{L}px;top:380px;display:flex;flex-direction:row;gap:14px">' + "".join(f'<button data-v="{i}"{" class=on" if v in (4500, 15000) else ""}>{v}</button>' for i, v in enumerate(LABV)) + '</div>')
o.append(f'<div id="pl-tab" style="position:absolute;left:{L}px;top:500px;width:900px;height:420px"></div>')
o.append(term([("d", "")], 1050, 500, 774, size=30, tid="pl-term", title="테스트 결과", h=230))
o.append(p(f"position:absolute;left:1050px;top:764px;width:774px;font-size:36px;font-weight:700;line-height:1.4;color:{INK}", "", ' id="pl-say"'))
with open(os.path.join(HERE, "lab_values.js"), encoding="utf-8") as f:
    o.append('<script type="text/slide-js">\nconst VALS = ' + json.dumps(LABV) + ', WANT = ' + json.dumps(got["ok"]) + ', GOT = ' + json.dumps(got) + ';\n' + f.read() + '</script>')
W("lab", o, "윗줄에서 버그를 하나 고르고, 아랫줄에서 테스트에 넣을 값을 켜고 꺼 봐요. 처음에는 크거나 같다를 크다로 잘못 적은 버그에 4500과 15000만 넣어 둬서, 버그가 있는데도 2 passed가 나와요. 9999와 10001을 추가해도 모두 통과하고, 10000을 켜야 실패가 나와요. 할인 금액을 100원으로 잘못 적은 버그로 바꾸면 할인을 받는 값은 모두 실패해요. 조건이 틀렸는지 보려면 조건이 바뀌는 금액을, 계산이 틀렸는지 보려면 그 계산을 거치는 금액을 넣어요.")

# ---------- part 3 ----------
EB3 = "3. 여러 값으로 실행하기 (parametrize)"
o = [sec("newrule")] + head(EB3, "할인을 추가했는데 테스트는 그대로 통과해요", PUR)
o.append(p(f"position:absolute;left:{L}px;top:196px;width:1728px;font-size:38px;line-height:1.4;color:{INK}", f'추가한 규칙: <b style="color:{PUR}">50,000원 이상 주문하면 5,000원을 할인해요</b>'))
o.append(codebox("price.py", stage("p-order", 1, 6), L, 284, 836, 34, hot={4: PUR, 5: PUR}, fid="c-order"))
o.append(term(pt("order-old"), 988, 284, 836, size=32, tid="t-old2", title="전에 쓴 테스트 두 개", attrs=bi("rise", 1)))
o.append(lab(988, 540, "두 테스트가 모두 통과했어요.", GR, 38, order=1))
o.append(lab(988, 604, "그런데 50,000원 이상을 넣은<br>테스트는 하나도 없어요.", INK, 34, order=2))
o.append(lab(L, 760, "통과했다는 것은 테스트에 적은 15,000원과 10,000원이 맞다는 뜻일 뿐이에요.", INK, 40, order=2))
o.append(lab(L, 836, "규칙을 추가하면 테스트도 추가해요.", SUB, 34, order=2))
o.append(progress(3))
W("newrule", o, "코드에 규칙을 추가했으면 테스트도 추가해야 해요. 오만 원 이상이면 오천 원을 할인하는 규칙이 생겨서, 전에 있던 if 아래에 새 if를 이어 적었어요. 두 테스트를 다시 실행하니 모두 통과했지만, 이 테스트는 만 오천 원과 만 원만 확인해요. 오만 원 이상을 넣은 테스트가 없어서 코드에 틀린 곳이 하나 있는데도 실패하지 않았어요. 어떤 금액을 넣어야 찾는지 다음 장에서 골라요.", ("params", "여러 값으로 실행하기"))

o = [sec("values")] + head(EB3, "테스트에 넣을 금액 다섯 개 고르기", PUR)
ax2 = lambda v: 220 + {0: 0, 9999: 330, 10000: 440, 49999: 920, 50000: 1030, 70000: 1360, 80000: 1500}[v]
for a_, b_, c_, t_ in ((0, 10000, GRAY, "그대로"), (10000, 50000, OR, "1,000원 할인"), (50000, 80000, PUR, "5,000원 할인")):
    o.append(f'<div style="position:absolute;left:{ax2(a_)}px;top:300px;width:{ax2(b_) - ax2(a_)}px;height:110px;background:{tint(c_, .13)};border-left:6px solid {c_};display:flex;align-items:center;justify-content:center">' + p(f"font-size:38px;font-weight:700;color:{c_}", t_) + '</div>')
for i, (v, w_, c_) in enumerate([(9999, 9999, GRAY), (10000, 9000, OR), (49999, 48999, OR), (50000, 45000, PUR), (70000, 65000, PUR)]):
    od = {9999: 1, 10000: 1, 49999: 2, 50000: 2, 70000: 3}[v]
    x = ax2(v) + (6 if v in (10000, 50000) else 0)
    o.append(dot(x, 460, c_, order=od, r=13))
    xx = x + {9999: -80, 10000: 80, 49999: -80, 50000: 80, 70000: 0}[v]
    if xx != x:
        o.append(lead(x, 460, xx, 502, c_, order=od, dot=False))
    o.append(lab(xx - 100, 508, f"{v:,}", INK, 34, w=200, align="center", order=od))
    o.append(lab(xx - 100, 556, f"결제 {w_:,}", SUB, 26, w=200, align="center", order=od))
o.append(lab(L, 660, "10,000원 경계", OR, 36, order=1))
o.append(lab(L + 330, 662, "1원 적은 9,999와 딱 10,000을 넣어 등호를 빠뜨렸는지 확인해요.", INK, 34, order=1))
o.append(lab(L, 734, "50,000원 경계", PUR, 36, order=2))
o.append(lab(L + 330, 736, "49,999와 50,000을 넣어 할인 금액이 50,000원부터 바뀌는지 확인해요.", INK, 34, order=2))
o.append(lab(L, 808, "경계에서 먼 금액", GRAY, 36, order=3))
o.append(lab(L + 330, 810, "70,000을 넣어 50,000원보다 큰 금액도 맞는지 확인해요.", INK, 34, order=3))
o.append(why("코드에서 나온 값을 그대로 적으면 틀린 값도 통과해요. 결제 금액은 직접 계산해요.", PUR))
W("values", o, "모든 금액을 넣어 볼 수는 없으니 틀리기 쉬운 금액만 골라요. 조건이 바뀌는 만 원과 오만 원을 경계라고 하고, 경계마다 1원 적은 금액과 딱 그 금액을 넣어요. 등호를 빠뜨리거나 기준 금액을 1원 잘못 적으면 두 금액 중 하나가 틀리게 나와요. 경계에서 먼 칠만 원도 하나 추가해요. 결제 금액은 할인 규칙을 보고 직접 계산해서 적어요. 코드를 실행해서 나온 값을 그대로 적으면, 코드가 틀렸을 때도 테스트가 통과해요.")

o = [sec("loop")] + head(EB3, "for로 반복하면 처음 틀린 값에서 멈춰요", PUR)
o.append(codebox("test_price.py", [(n, STAGES["t-loop"].split("\n")[n - 1]) for n in range(4, 13)], L, 200, 800, 31, fid="c-loop", hot={5: PUR}))
lp = pt("loop")
show = [lp[0], lp[1], ("d", "..."), lp[li(lp, ">      ")], lp[li(lp, "E           assert")], lp[li(lp, "where")], ("d", "..."), lp[-1]]
o.append(term(show, 930, 200, 894, size=31, tid="t-loop", title="터미널", attrs=bi("rise", 1), h=cheight(9, 31)))
o.append(lab(L, 730, "50,000원에서 멈췄어요.", RED, 40, order=2))
o.append(lab(L, 796, "70,000원은 확인하지 못했어요.", INK, 36, order=2))
for i, (v, c_, t_) in enumerate([("9999", GR, "."), ("10000", GR, "."), ("49999", GR, "."), ("50000", RED, "멈춤"), ("70000", GRAY, "?")]):
    x = 930 + i * 180
    o.append(f'<div{bi("fade", 2)} style="position:absolute;left:{x}px;top:730px;width:164px;height:124px;border-radius:14px;border:4px solid {c_};background:{CARD};display:flex;flex-direction:column;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{INK}", v) + p(f"font-size:30px;font-weight:700;color:{c_}", t_) + '</div>')
o.append(lab(L, 910, f"값은 다섯 개인데 결과는 {m('1 failed', RED, 34)} 하나예요. 이 값을 고친 다음에야 70,000원을 확인해요.", INK, 36, order=3))
W("loop", o, "테스트 함수 안에서 for로 반복하면 처음 틀린 assert에서 테스트가 끝나요. 금액 다섯 개를 넣었지만 오만 원에서 멈춰서 칠만 원은 확인하지 못했고, 결과도 1 failed 하나로 나와요. 오만 원만 틀렸는지 칠만 원도 틀렸는지에 따라 의심할 원인이 달라지니, 금액마다 결과를 따로 봐야 해요. 화면에서는 가운데의 긴 줄을 뺐어요.")

o = [sec("param")] + head(EB3, "parametrize는 값마다 테스트를 따로 실행해요", PUR)
pr = STAGES["t-param"].rstrip("\n").split("\n")
o.append(codebox("test_price.py", pr, L, 200, 1000, 33, fid="c-param", hot={1: (PUR, 1), 6: (PUR, 1), 7: (OR, 2), 8: (OR, 2), 9: (OR, 2), 10: (OR, 2), 11: (OR, 2), 13: (GR, 3), 14: (GR, 3)}))
for i, (y, c, t, d) in enumerate([(500, PUR, "매개변수 이름을 정해요", "문자열 하나에 쉼표로 이어 적어요"), (640, OR, "한 줄이 테스트 하나예요", "(주문 금액, 기대한 값) 다섯 줄"), (810, GR, "함수에서 같은 이름으로 받아요", "줄마다 total과 want에 들어가요")], 1):
    o.append(num(i, 1150, y - 6, c, order=i))
    o.append(lab(1226, y - 12, t, c, 36, order=i))
    o.append(lab(1226, y + 38, d, SUB, 30, order=i))
o.append(lab(1150, 230, f"{m('@', PUR, 34)}로 시작하는 줄은<br>바로 아래 함수에 적용돼요.<br>16강의 {m('@property', PUR, 30)}도 함수 위에 적어요.", INK, 32))
W("param", o, "parametrize를 쓰면 assert를 한 번만 적고도 금액마다 테스트를 따로 실행해요. 먼저 맨 위에 import pytest를 추가하고, 함수 바로 위에 골뱅이로 시작하는 줄을 적어요. 16강에서 @property를 적던 위치와 같아요. 괄호 안에는 매개변수 이름 두 개를 문자열 하나로 적고, 이어서 튜플을 모은 리스트를 적어요. 테스트 함수의 괄호에도 똑같은 이름을 적어요. pytest는 리스트에서 튜플을 하나씩 꺼내 total과 want에 넣고 함수를 다섯 번 호출해요.")

o = [sec("paramrun")] + head(EB3, "테스트 이름에 틀린 금액이 함께 나와요", PUR)
pm = pt("param")
top = [pm[0], pm[1], ("d", "... (실패 두 개의 자세한 내용)")] + pm[-3:]
o.append(term(top, L, 206, 1728, size=36, tid="t-pr", title="터미널"))
o.append(under(1, top, 3, "[50000-45000]", L, 206, 36, T_CMD))
o.append(under(1, top, 4, "[70000-65000]", L, 206, 36, T_CMD))
o.append(lab(L, 640, f'{m("...FF", INK, 40)} 세 개 통과, 두 개 실패', INK, 38))
o.append(lab(988, 640, "대괄호 안은 넣은 값이에요", PUR, 38, order=1))
o.append(lab(L, 730, "9,999, 10,000, 49,999는 맞고 50,000과 70,000만 틀렸어요.", INK, 40, order=2))
o.append(lab(L, 800, "두 금액 모두 5,000원 대신 1,000원만 할인됐어요.", PUR, 38, order=2))
o.append(why("틀린 금액이 모두 나와야 공통점을 찾아 원인을 좁혀요.", PUR))
W("paramrun", o, "같은 금액 다섯 개를 넣었는데 이번에는 2 failed, 3 passed가 나와요. 점 셋과 F 둘은 금액을 적은 순서와 같고, 실패한 테스트 이름 뒤의 대괄호 안에는 넣은 값이 나와요. 오만 원만 틀렸다면 등호를 의심했겠지만 칠만 원도 틀렸어요. 49000과 69000은 둘 다 천 원만 할인된 금액이니, 오천 원을 할인하는 줄이 한 번도 실행되지 않은 거예요.")

o = [sec("order")] + head(EB3, "50,000원도 첫 번째 if에서 return해요", PUR)
o.append(codebox("price.py", stage("p-order", 1, 6), L, 206, 836, 36, fid="c-o1", hot={2: RED, 3: RED}))
o.append(lab(L, 650, "50,000은 10,000 이상이기도 해요", RED, 36))
o.append(lab(L, 706, "첫 번째 if에서 return하면<br>두 번째 if는 실행되지 않아요.", INK, 34))
o.append(codebox("price.py", stage("p-two", 1, 6), 988, 206, 836, 36, fid="c-o2", hot={2: (GR, 1), 3: (GR, 1)}, attrs=bi("fade", 1)))
o.append(lab(988, 650, "50,000원 이상인지 먼저 검사해요", GR, 36, order=1))
po = pt("param-ok")
o.append(term(po[:3], 988, 710, 836, size=28, tid="t-pok", attrs=bi("rise", 2)))
o.append(why("return하면 함수가 끝나요. 큰 금액부터 검사해야 5,000원 할인도 적용돼요.", PUR))
W("order", o, "if 두 개를 적은 순서 때문에 틀렸어요. 오만 원은 만 원 이상이기도 해서 첫 번째 if에서 천 원만 할인하고 return해요. 8강에서 배운 것처럼 return하면 함수가 끝나니 두 번째 if는 실행되지 않아요. 두 if의 순서를 바꿔 오만 원 이상인지 먼저 검사하면 다섯 개가 모두 통과해요. 9999원과 만 원도 통과했으니, 순서를 바꾸면서 만 원 할인이 틀어지지도 않았어요.")

o = [sec("one")] + head(EB3, "실패한 테스트 하나만 다시 실행하기", PUR)
on = pt("param-one")
o.append(term([on[0], on[1], ("d", "..."), on[-1]], L, 206, 1728, size=36, tid="t-on", title="고치기 전에 하나만 실행했을 때"))
o.append(frame(1, [on[0]], 0, '"test_price.py::test_pay[50000-45000]"', L, 206, 36, T_ERR))
o.append(lab(L, 530, "FAILED 줄의 이름을 그대로 복사하고 큰따옴표로 감싸요.", INK, 38, order=1))
o.append(lab(L, 590, f"macOS 터미널에서 따옴표를 빼면 대괄호 때문에 {m('no matches found', RED, 30)}로 멈춰요.", SUB, 32, order=1))
vv = po[li(po, "PASSED"):li(po, "PASSED") + 5]
o.append(term([("$", PROMPT, "uv run pytest -v")] + [("r", e(l[1]).replace("PASSED", f'<span style="color:{T_OK}">PASSED</span>')) for l in vv], L, 670, 1230, size=24, tid="t-v", attrs=bi("rise", 2)))
o.append(lab(1360, 716, f"{m('-v', PUR, 36)}로 이름을 모두 봐요", INK, 36, order=2))
o.append(lab(1360, 780, f"{m('-q', PUR, 36)}로 결과만 짧게 봐요", INK, 36, order=2))
W("one", o, "테스트가 많아지면 고치는 동안에는 실패한 테스트 하나만 실행하는 편이 빨라요. FAILED 줄에 나온 이름을 복사해서 pytest 뒤에 적고 큰따옴표로 감싸요. macOS 터미널에서 쓰는 zsh에서는 대괄호가 파일 이름을 찾는 기호라서, 따옴표가 없으면 pytest를 실행하기도 전에 멈춰요. 다 고쳤으면 이름을 빼고 전부 다시 실행해요. 하나만 통과한 것을 보고 끝내면, 고치면서 다른 테스트가 실패하게 됐는지 알 수 없어요.")

# ---------- part 4 ----------
EB4 = "4. 오류가 나는지 확인하기 (pytest.raises)"
o = [sec("minus")] + head(EB4, "음수 금액이 들어오면 오류를 내고 멈추기", TEAL)
o.append(term(ses("minus"), L, 206, 836, size=34, tid="t-m1", title="pay(-500)을 출력하면"))
o.append(lab(L, 416, "결제 금액이 -500원으로 나와요.<br>오류가 나지 않아 계산이 이어져요.", RED, 36))
o.append(codebox("price.py", stage("p-raise", 1, 5), 988, 206, 836, 26, fid="c-raise", hot={2: (TEAL, 1), 3: (TEAL, 1)}))
mr = ses("minus-raise", err=["ValueError"])
o.append(term([mr[0], ("d", "..."), mr[-1]], 988, 560, 836, size=30, tid="t-m2", title="고친 뒤", attrs=bi("rise", 2)))
o.append(lab(L, 600, m("raise ValueError(글)", TEAL, 42), INK, 42, order=1))
o.append(lab(L, 670, "오류를 일부러 내는 문장이에요.<br>함수가 멈추고 괄호 안의 글이 나와요.", INK, 36, order=1))
o.append(why("음수를 그대로 반환하면 하루 매출 합계까지 틀려요. 멈추면 어느 주문인지 바로 찾아요.", TEAL))
o.append(progress(4))
W("minus", o, "음수 금액은 계산하지 말고 받자마자 멈추는 편이 나아요. 주문을 취소하다 실수로 마이너스 500이 들어오면 지금 pay는 마이너스 500을 그대로 반환해요. 오류가 없으니 다음 계산이 이어지고, 하루 매출을 합칠 때까지 모를 수 있어요. raise는 오류를 일부러 내는 문장이에요. int에 글자를 넣었을 때 보던 ValueError를 이번에는 우리 코드에서 내요. 오류가 났을 때 다르게 처리하는 방법은 FastAPI 1강에서 배우고, 여기서는 오류를 내는 것까지만 해요.", ("raises", "오류가 나는지 확인하기"))

o = [sec("plain")] + head(EB4, "함수는 맞게 멈췄는데 테스트가 실패해요", TEAL)
o.append(codebox("test_price.py", [(None, "def test_minus_is_an_error():"), (None, "    pay(-500)")], L, 206, 836, 34, fid="c-pl"))
pl = pt("plain")
i0 = li(pl, ">           raise")
o.append(term([pl[0], pl[1], ("d", "...")] + pl[i0:i0 + 2] + [("d", "..."), pl[-1]], L, 420, 1500, size=32, tid="t-pl", title="터미널", attrs=bi("rise", 1)))
o.append(lab(988, 236, "규칙대로 ValueError가 났는데<br>테스트는 실패로 처리됐어요.", INK, 38, order=1))
o.append(lab(L, 880, "값을 반환하기 전에 멈춰서 assert로 비교할 값이 없어요. 오류가 났는지를 확인해야 해요.", INK, 38, order=2))
W("plain", o, "마이너스 500을 넣는 테스트를 평소처럼 적었더니 실패했어요. 함수는 규칙대로 ValueError를 냈지만, pytest는 테스트 안에서 오류가 나면 실패로 처리해요. assert로 적으려 해도 pay가 값을 반환하기 전에 멈추니 비교할 값이 없어요. 그래서 오류가 나면 통과하고 나지 않으면 실패하도록 테스트를 바꿔야 해요.")

o = [sec("raises")] + head(EB4, "with pytest.raises 안에서 오류가 나면 통과해요", TEAL)
rl = STAGES["t-raises"].rstrip("\n").split("\n")
r0 = find("t-raises", "def test_minus")
o.append(codebox("test_price.py", [(n, rl[n - 1]) for n in range(r0, r0 + 3)], L, 206, 1000, 40, fid="c-ra", hot={r0 + 1: (TEAL, 1), r0 + 2: (OR, 2)}))
o.append(lab(1160, 236, "나야 하는 오류", TEAL, 36, order=1))
o.append(lab(1160, 290, "괄호 안에 오류 이름을 적어요", SUB, 30, order=1))
o.append(lab(1160, 380, "오류가 나야 하는 코드", OR, 36, order=2))
o.append(lab(1160, 434, "네 칸 들여 써요", SUB, 30, order=2))
o.append(term(pt("raises"), L, 540, 1400, size=30, tid="t-ra", title="터미널", attrs=bi("rise", 3)))
o.append(lab(L, 780, "with 안에는 오류가 나야 하는 한 줄만 적어요.", INK, 40, order=3))
o.append(lab(L, 846, "다른 줄도 넣으면 그 줄에서 ValueError가 났을 때도 통과해요.", SUB, 34, order=3))
W("raises", o, "pytest.raises 괄호에 나야 하는 오류의 이름을 적고, 그 안에 pay(-500)을 들여 써요. 안쪽에서 ValueError가 나면 테스트가 통과해요. with는 18강에서 파일을 열 때도 썼어요. 그때는 안쪽 코드가 끝나면 파일이 닫혔고, 이번에는 안쪽 코드가 끝나면 오류가 났는지 확인해요. 앞의 다섯 개와 합쳐 6 passed가 나와요. with 안에 여러 줄을 적으면 다른 줄에서 난 ValueError로도 통과하니, 오류가 나야 하는 한 줄만 적어요.")

o = [sec("didnot")] + head(EB4, "오류가 나지 않으면 DID NOT RAISE가 나와요", TEAL)
o.append(codebox("price.py", [(None, "def pay(total):"), (2, "    if total >= 50000:")], L, 206, 836, 34, fid="c-dn"))
o.append(lab(988, 240, "음수를 막는 두 줄을<br>지웠어요", RED, 40))
dn = pt("didnot")
i0 = li(dn, "Failed: DID NOT RAISE")
o.append(term([dn[0], dn[1], ("d", "..."), dn[i0 - 2], dn[i0], ("d", "..."), dn[-1]], L, 420, 1728, size=34, tid="t-dn", title="터미널", attrs=bi("rise", 1)))
ln = [dn[0], dn[1], ("d", "..."), dn[i0 - 2], dn[i0]]
o.append(under(2, ln, 4, "DID NOT RAISE ValueError", L, 420, 34, T_CMD))
o.append(lab(L, 890, "ValueError가 나지 않아서 실패했어요. pay는 -500을 반환했어요.", INK, 38, order=2))
W("didnot", o, "음수를 막는 코드가 없으면 이 테스트가 실패하는지도 확인해요. price.py에서 음수를 막는 두 줄을 잠깐 지우고 실행하면 DID NOT RAISE ValueError가 나와요. ValueError가 나야 하는데 나지 않았다는 뜻이에요. 테스트를 새로 쓰면 코드를 일부러 틀리게 고쳐서 한 번은 실패하는지 확인해요. assert를 빠뜨린 테스트처럼 코드가 틀려도 통과하는 테스트를 이때 찾아요. 확인했으면 지운 두 줄을 되돌려요.")

o = [sec("wide")] + head(EB4, "Exception으로 적으면 오타가 있어도 통과해요", TEAL)
wl, tl = STAGES["t-wide"].split("\n"), STAGES["t-typo"].split("\n")
o.append(codebox("test_price.py", [(n, wl[n - 1]) for n in range(r0 + 1, r0 + 3)], L, 206, 836, 34, fid="c-w1", hot={r0 + 2: RED}))
o.append(term(pt("wide", 0, 3), L, 420, 836, size=28, tid="t-w1", h=230, title="Exception으로 적으면"))
o.append(codebox("test_price.py", [(n, tl[n - 1]) for n in range(r0 + 1, r0 + 3)], 988, 206, 836, 34, fid="c-w2", hot={r0 + 1: (TEAL, 1)}, attrs=bi("fade", 1)))
ty_ = pt("typo")
o.append(term([ty_[0], ty_[li(ty_, "E           NameError")], ty_[-1]], 988, 420, 836, size=24, tid="t-w2", h=230, title="ValueError로 적으면", attrs=bi("rise", 1)))
o.append(lab(L, 690, f"{m('pya', RED, 38)}는 없는 이름이라 NameError가 났는데<br>Exception에 포함돼서 통과했어요.", INK, 36))
o.append(lab(988, 690, "NameError는 ValueError가 아니라서<br>실패했고, 오타를 찾았어요.", TEAL, 36, order=1))
o.append(why("Exception에는 거의 모든 오류가 들어가요. 나야 하는 오류의 이름을 정확히 적어요.", TEAL))
W("wide", o, "왼쪽은 pay를 pya로 잘못 적었는데도 통과했어요. Exception은 거의 모든 오류를 묶어 부르는 이름이라서, 없는 이름을 써서 난 NameError로도 통과해요. 정작 pay는 한 번도 호출되지 않았어요. 오른쪽처럼 ValueError라고 적으면 NameError가 났을 때는 실패하니 오타를 바로 찾아요.")

# ---------- part 5 ----------
EB5 = "5. 잘못 고친 코드 찾기"
o = [sec("three")] + head(EB5, "맞게 동작하는 report.py에 테스트 추가하기", GR)
tr_ = TEST_REPORT.rstrip("\n").split("\n")
o.append(codebox("test_report.py", tr_, L, 196, 1150, 25, fid="c-tr", hot={6: BL, 10: OR, 15: PUR, 16: PUR}))
for y, c, t, d in ((286, BL, "sales_by_product", "같은 상품은 더해요"), (448, OR, "at_least", "기준과 같은 금액은 남겨요"), (596, PUR, "read_orders", "틀린 줄은 bad에 모아요")):
    o.append(lab(1270, y, t, c, 36, mono=True))
    o.append(lab(1270, y + 52, d, INK, 32))
ro = pt("report-ok")
o.append(term(ro[:3], 1270, 720, 554, size=25, tid="t-ro", ))
o.append(why("세 함수는 값을 받아 값을 반환해요. 그래서 주문 파일을 만들지 않고도 테스트해요.", GR))
o.append(progress(5))
W("three", o, "18강에서 만든 report.py가 맞게 동작하는 지금 테스트를 추가해 두면, 나중에 누가 고쳤을 때 결과가 전과 같은지 바로 확인해요. 함수마다 규칙을 하나씩 테스트로 적었어요. 같은 상품이 두 번 팔리면 금액을 더하고, 기준과 똑같은 금액은 남기고, 수량이 숫자가 아닌 줄은 bad에 모아요. 마지막 테스트처럼 한 함수 안에 assert를 두 줄 적어도 돼요. 18강에서 계산하는 함수와 명령줄을 처리하는 main을 나눠 뒀기 때문에 주문 파일은 필요 없어요. 앞의 여섯 개와 합쳐 9 passed가 나와요.", ("find", "잘못 고친 코드 찾기"))

o = [sec("teammate")] + head(EB5, "동료가 고친 뒤에도 출력은 어제와 똑같아요", GR)
o.append(lab(L, 200, "고치기 전", SUB, 34))
o.append(term(ses("report-ok", 3), L, 262, 836, size=32, tid="t-t1", title="어제"))
o.append(lab(988, 200, "동료가 주석을 추가하고 코드를 정리한 뒤", SUB, 34))
o.append(term(ses("team-look"), 988, 262, 836, size=32, tid="t-t2", title="오늘", attrs=bi("rise", 1)))
o.append(lab(L, 590, "출력만 보면 바뀐 것이 없어 보여요.", INK, 42, order=1))
o.append(lab(L, 690, "하지만 잘못 고친 줄이 두 곳 있어요.", RED, 38, order=2))
o.append(lab(L, 756, "화요일 파일에는 같은 상품이 두 번 나오지 않고, 기준 금액도 정하지 않았어요.<br>그래서 두 줄이 틀렸는데도 결과가 같아요.", INK, 34, order=2))
W("teammate", o, "동료가 report.py를 고친 뒤에도 출력은 어제와 똑같지만, 코드에는 틀린 줄이 두 곳 있어요. 화요일 파일에는 볼펜, 스프링노트, 필통이 한 번씩만 있어서 같은 상품의 금액을 더하지 않아도 결과가 같아요. 기준 금액을 정하지 않으면 0이라서, 기준과 똑같은 금액이 빠지는 버그도 보이지 않아요. 1파트에서 4500원과 15000원만 넣어 봤을 때처럼, 버그가 나타나는 값을 넣지 않은 거예요. 실습 9단계에서 이 파일을 받아 직접 확인해요.")

o = [sec("caught")] + head(EB5, "실패한 테스트 두 개로 틀린 함수 찾기", GR)
tm = pt("team")
a1, a2 = li(tm, "assert sales_by_product"), li(tm, "assert at_least")
b1, b2 = li(tm, "{'볼펜': 10000} != "), li(tm, "Right contains")
t1 = [tm[a1], ("d", "..."), tm[b1 - 1], tm[b1]]
o.append(term([tm[0], tm[1], tm[li(tm, "2 failed")]], L, 200, 1500, size=28, tid="t-c0", h=theight(3, 28)))
o.append(term(t1, L, 448, 1300, size=29, tid="t-c1", attrs=bi("rise", 1), title="첫째 실패"))
o.append(under(1, t1, 3, "{'볼펜': 10000} != {'볼펜': 15000}", L, 448, 29, T_CMD))
o.append(lab(1430, 510, "값이 다른 키만 나와요", BL, 34, order=1))
o.append(lab(1430, 566, "볼펜 5,000과 10,000을<br>더하지 않고 나중<br>금액만 남겼어요", INK, 30, order=1))
t2 = [tm[a2], tm[b2 - 2], tm[b2], tm[b2 + 1]]
o.append(term(t2, L, 742, 1300, size=27, tid="t-c2", attrs=bi("rise", 2), title="둘째 실패"))
o.append(lab(1430, 790, "오른쪽에 하나 더 있어요", OR, 34, order=2))
o.append(lab(1430, 846, "결과에 필통이 빠졌어요", INK, 30, order=2))
W("caught", o, "출력만 봐서는 똑같던 report.py에 테스트를 실행하면 두 개가 실패해요. 딕셔너리를 비교하는 테스트가 실패하면 값이 다른 키가 따로 나와요. 첫째 실패는 볼펜이 만 오천 원이어야 하는데 만 원이에요. 오천 원과 만 원을 더하지 않고 나중 금액으로 덮어썼어요. 둘째 실패는 왼쪽이 빈 딕셔너리예요. Right contains 1 more item은 오른쪽의 기대한 값에만 있는 항목이 하나라는 뜻이에요. 기준과 같은 5500원이 빠졌으니 등호를 의심해요. 화면에서는 가운데 줄 몇 개를 뺐어요.")

o = [sec("repair")] + head(EB5, "주석에 적힌 규칙대로 한 줄씩 고쳐요", GR)
bs, bm = find("r-both", "# 상품마다"), find("r-both", "# 기준 금액")
o.append(codebox("report.py", stage("r-both", bs, bs + 5), L, 192, 1050, 30, fid="c-r1", hot={bs + 4: RED}))
o.append(lab(1210, 236, "주석에는 \"모두 더해요\"예요", INK, 34, order=1))
o.append(lab(1210, 300, m("sales.get(product, 0) + price * qty", GR, 28), GR, 28, order=1))
o.append(lab(1210, 352, "4강의 get으로 앞의 금액을 꺼내 더해요", SUB, 28, order=1))
o.append(codebox("report.py", stage("r-both", bm, bm + 2), L, 576, 1310, 26, fid="c-r2", hot={bm + 2: RED}))
o.append(lab(1460, 640, "주석에는 \"이상\"이에요", INK, 34, order=2))
o.append(lab(1460, 700, m("won >= minimum", GR, 30), GR, 30, order=2))
o.append(term([tk for tk in pt("team-ok")[:3]], L, 816, 1310, size=26, tid="t-rok", title="두 줄을 다 고친 뒤", attrs=bi("rise", 3)))
o.append(lab(1460, 870, "한 줄 고칠 때마다<br>다시 실행해요", GR, 34, order=3))
W("repair", o, "실패 화면에 함수 이름이 나왔으니 그 함수 두 개만 읽으면 돼요. 첫째 함수의 주석에는 모두 더한다고 적혀 있는데 코드는 앞의 금액을 덮어써요. 4강에서 배운 get으로 앞의 금액을 꺼내 더하도록 고쳐요. 둘째 함수의 주석에는 이상이라고 적혀 있는데 코드에는 등호가 없어요. 한꺼번에 고치면 어느 수정으로 어느 실패가 해결됐는지 알기 어려우니, 한 줄 고칠 때마다 테스트를 실행해요. 두 줄을 다 고치면 아홉 개가 모두 통과해요. 동료가 쓴 주석은 그대로 남겼어요.")

o = [sec("gate")] + head(EB5, "테스트가 통과했을 때만 커밋하기", GR)
tg, gk = pt("team-gate"), pt("gate-ok")
o.append(term([tg[1], tg[2], ("d", "...")] + tg[li(tg, "2 failed"):], L, 190, 1728, size=28, tid="t-g1", title="고치기 전"))
o.append(lab(L, 552, f"하나라도 실패하면 종료 코드가 {m('1', RED, 36)}이라서 {m('&&', GR, 36)} 뒤의 커밋은 실행되지 않아요.", INK, 36, order=1))
o.append(term(gk[1:], L, 616, 1728, size=28, tid="t-g2", title="고친 뒤", attrs=bi("rise", 2)))
o.append(lab(L, 988, f"모두 통과하면 {m('0', GR, 34)}이라서 커밋도 실행돼요. 고친 파일은 먼저 git add로 추가해요.", INK, 34, order=2))
W("gate", o, "pytest와 커밋을 앰퍼샌드 두 개로 이어 적으면 테스트가 실패했을 때 커밋되지 않아요. 18강에서 배운 것처럼 앰퍼샌드 두 개는 앞 명령이 0으로 끝났을 때만 뒤 명령을 실행하고, pytest는 모두 통과하면 0, 하나라도 실패하면 1로 끝나요. 위에서는 커밋 기록이 실습 8단계에서 만든 하나뿐인데, 고친 뒤에는 둘이 됐어요. 화면에서는 뺐지만 git add report.py를 먼저 실행했어요. 추가하지 않으면 테스트가 통과해도 커밋할 것이 없다고 나와요. 회사에서 쓰는 자동 검사도 종료 코드로 성공과 실패를 판단해요. AX 코드 랩에서도 같은 명령을 쓰고, 내가 채운 코드를 테스트하려면 앞에 AX_LAB_TARGET=starter를 붙여요.")

# ---------- summary ----------
EB6 = "정리"
o = [sec("trouble")] + head(EB6, "막히면 화면에 나온 글을 왼쪽에서 찾아요", RED)
tr = [("Failed to spawn: pytest", "pytest를 추가하지 않았어요", "uv add --dev pytest"),
      ("no tests ran", "이름이 test로 시작하지 않아요", "파일과 함수 이름을 고쳐요"),
      ("ModuleNotFoundError: ... 'price'", "테스트가 다른 폴더에 있어요", "price.py 옆에 둬요"),
      ("ERROR ... during collection", "테스트 파일을 불러오지 못했어요", "import 줄의 이름을 고쳐요"),
      ("zsh: no matches found", "대괄호를 따옴표 없이 적었어요", "이름을 큰따옴표로 감싸요"),
      ("고쳤는데 결과가 그대로예요", "파일을 저장하지 않았어요", "저장하고 다시 실행해요")]
o += [lab(L, 212, "증상", GRAY, 26), lab(L + 720, 212, "원인", GRAY, 26), lab(L + 1290, 212, "할 일", GRAY, 26)]
cols = [(0, 710, ""), (720, 560, f"font-size:30px;color:{SUB}"), (1290, 438, f"font-size:30px;font-weight:700;color:{INK}")]
data = [[(f'<span style="font-size:32px;font-weight:700;color:{INK}">{e(q)}</span>' if q.startswith("고쳤") else m(q, RED, 28)), e(a_), e(c_)] for q, a_, c_ in tr]
o += rows(L, 260, 1728, data, cols, 112, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 100), kind="rise")
W("trouble", o, "막혔을 때 화면에 나온 글을 왼쪽 열에서 찾아요. 셋째 줄은 테스트 파일을 tests 폴더로 옮겼을 때 많이 나와요. 이 강의에서는 price.py와 같은 폴더에 두면 되고, 폴더를 나누는 방법은 강의 글의 문제 해결에 있어요. 넷째 줄의 ERROR는 값이 틀려서 나오는 F와 달라요. 값을 비교하기 전에 테스트 파일을 불러오다가 멈췄다는 뜻이고, import 줄에 이름을 잘못 적은 경우가 많아요. 다섯째 줄은 macOS에서 따옴표를 빠뜨렸을 때 나와요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};text-rendering:geometricPrecision;font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:72px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
groups = [("쓰기", BL, [("def test_이름():", "test로 시작해야 pytest가 찾아요"), ("assert 함수(값) == 기대한 값", "왼쪽은 실제 값, 오른쪽은 기대한 값"), ("@pytest.mark.parametrize", "값마다 따로 실행해요"), ("with pytest.raises(오류):", "오류가 나야 통과해요")]),
          ("실행하기", GR, [("uv add --dev pytest", "프로젝트마다 한 번 실행해요"), ("uv run pytest", "폴더의 테스트를 모두 실행해요"), ("uv run pytest -q", "결과를 짧게 보여 줘요"), ('uv run pytest "파일::이름"', "테스트 하나만 실행해요")]),
          ("읽기", OR, [("1 failed, 1 passed", "실패와 통과 개수"), ("FAILED 파일::이름", "실패한 테스트 이름"), (">", "멈춘 줄"), ("E", "실제 값과 기대한 값")])]
for i, (t, c, rr) in enumerate(groups):
    x = L + i * 600
    if i:
        o.append(hair(x - 32, 190, 2, h=590))
    o.append(lab(x, 186, e(t), c, 40))
    for j, (k, d) in enumerate(rr):
        o.append(lab(x, 268 + j * 130, e(k), INK, 28, mono=True))
        o.append(lab(x, 312 + j * 130, e(d), SUB, 28))
o.append(hair(L, 816, 1728))
o.append(lab(L, 846, "조건이 바뀌는 금액, 그보다 1원 적은 금액, 경계에서 먼 금액을 넣어요.", INK, 38))
o.append(lab(L, 912, "실패하면 할인 규칙부터 확인하고, 함수와 테스트 중 무엇을 고칠지 정해요.", INK, 38))
W("cheatsheet", o, "왼쪽은 테스트를 쓰는 법, 가운데는 실행하는 명령, 오른쪽은 실패 화면을 읽는 순서예요. 아래 두 줄은 넣을 값을 고르는 기준과 실패했을 때 할 일이에요. 새 함수를 만들 때 경계 값 두 개를 넣는 테스트부터 적어 보세요. AX 과정의 코드 랩에는 테스트가 미리 준비되어 있어서, 실패하는 테스트가 통과하도록 코드를 채우면서 배워요.")

# ---------- toc (page numbers from ORDER) ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [(BL, "첫 테스트 작성하기", "두 값만 넣어 봐서 놓친 버그, assert, uv run pytest", "look", "names"),
         (OR, "실패 화면 읽기", "아래에서 위로 읽는 순서, E 줄의 두 값, 고칠 곳 정하기", "fail", "lab"),
         (PUR, "여러 값으로 실행하기 (parametrize)", "경계 값 고르기, 함수 하나로 다섯 번 실행하기, 하나만 다시 실행하기", "newrule", "one"),
         (TEAL, "오류가 나는지 확인하기 (pytest.raises)", "raise, DID NOT RAISE, Exception을 적으면 안 되는 이유", "minus", "wide"),
         (GR, "잘못 고친 코드 찾기", "report.py에 테스트 추가하기, 통과했을 때만 커밋하기", "three", "gate")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};text-rendering:geometricPrecision;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts, 1):
    y = 206 + (i - 1) * 140
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 24, str(i), c, 66, weight=900))
    t.append(lab(L + 130, y + 24, h_, INK, 38))
    t.append(lab(L + 130, y + 80, e(s_), SUB, 28))
    t.append(lab(L + 1428, y + 46, f"{page[a]}~{page[b]}쪽", GRAY, 32, w=300, align="right"))
t.append(hair(L, 206 + 5 * 140, 1728))
t.append(lab(L, 926, f"{page['prep']}쪽에서 폴더를 준비해요. {page['trouble']}쪽은 막힐 때 보는 표, {page['cheatsheet']}쪽은 한 장 요약이에요.", INK, 32))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('1파트와 2파트에서는 테스트를 하나 쓰고 실패 화면을 읽어요. 뒤 파트에서도 계속 쓰는 내용이에요. 3파트에서는 같은 테스트를 여러 금액으로 실행하고, 4파트에서는 음수 금액에서 오류가 나는지 확인해요. 5파트에서는 동료가 잘못 고친 줄을 테스트로 찾아 직접 고쳐요. 시간이 모자라면 2파트까지 하고 쉬었다가 이어서 해요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T09:00:00Z"}, "lists": "css", "title": "pytest로 코드 확인하기", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
