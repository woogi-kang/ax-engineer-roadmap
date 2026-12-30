"""Generates every slide of 178 "재시도와 중복 방지" and slides/deck.json.

Story: an order is saved but its answer never comes back, so the customer sends it again and the table holds two. A unique key with
ON CONFLICT keeps one row, the sender carries the same key on every retry, waits a growing and shaken time between tries, and stops
after four. What still fails is written to dead_letter and sent again after a look. Code comes from start/, src/ and tools/stages/,
terminal text from tools/out/ written by tools/demo.py, the crowding picture from tools/jitter.py.

Layout rules (tools/DESIGN.md): one focal object per slide, labels on the picture, hairline rows instead of cards,
terminals sized to their lines. Highlights come from tools/highlight.py.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403,E402

STAGES = {}
for d in ("start", "src", "tools/stages"):
    for f in os.listdir(os.path.join(HERE, "..", d)):
        if f.endswith(".py"):
            with open(os.path.join(HERE, "..", d, f), encoding="utf-8") as fh:
                STAGES[f"{d.split('/')[-1]}/{f}"] = fh.read().rstrip("\n")
OUTJ = {}
for f in ("wait", "check", "jitter"):
    with open(os.path.join(HERE, "out", f + ".json"), encoding="utf-8") as fh:
        OUTJ[f] = json.load(fh)
pen_box = box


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


def sec(sid, transition="fade"):
    return (f'<section id="{sid}" data-transition="{transition}" style="background:{BG};color:{INK};font-family:{SANS};'
            f'font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">')


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:{L}px;top:44px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("응답 없음", BL), ("ON CONFLICT", GR), ("멱등 키", PUR), ("다시 보내기", OR), ("모아 두기", TEAL), ("실제 서비스", SUB)]


def progress(n):
    """Part progress for a part's first slide: the parts in a row, only the current one in color."""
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
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{e(l[1])}</span>{e(l[2])}')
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
    rect(tid, left, top, w, hh, 64 + max(tw(html.unescape(t), size) + (tw(l[1], size) if l[0] == "$" else 0) for t, l in zip(plain, lines)))
    sh = f"box-shadow:{shadow};" if shadow else ""
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px 32px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + (p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM}", e(title)) if title else "") + '</div>']
    o += [tline(l, size) for l in lines]
    o.append('</div>')
    return "".join(o)


# ---------- text width, real output, file panel, window, "why" box ----------
def tw(text, size):
    """Width of monospaced text; Hangul falls back to Noto Sans KR (0.92em)."""
    return sum(size * (0.92 if ord(c) > 0x1100 else CW) for c in text)


def full(l):
    return l[1] + l[2] if l[0] == "$" else l[1]


def under(order, lines, i, text, left, top, size, color):
    """A pen underline below `text` on line i of a terminal drawn with the same lines."""
    a = full(lines[i]).index(text)
    x = left + 32 + tw(full(lines[i])[:a], size)
    return underline(order, int(x), int(x + tw(text, size)), ty(top, i, size) + lh(size) - 5, color)


def frame(order, lines, i, text, left, top, size, color):
    """A pen box around `text` on line i of a terminal."""
    a = full(lines[i]).index(text)
    return pen_box(order, int(left + 32 + tw(full(lines[i])[:a], size)) - 10, ty(top, i, size) + 2, int(tw(text, size)) + 20, lh(size) - 4, color)


def out(name):
    with open(os.path.join(HERE, "out", name + ".txt"), encoding="utf-8") as f:
        return f.read().rstrip("\n").split("\n")


PSQL = re.compile(r"(shop_demo[=(-][*!]?# )(.*)")


def ses(lines, a=0, b=None, err=("ERROR", "curl:", "DETAIL"), ok=()):
    """Lines a..b of a saved run (a name in tools/out, or the lines). Prompts and commands get their colors, lines starting with a word in err turn red."""
    o = []
    for t in (out(lines) if isinstance(lines, str) else lines)[a:b]:
        k = PSQL.fullmatch(t)
        if t.startswith("$ "):
            o.append(("$", "$ ", t[2:]))
        elif k:
            o.append(("$", k[1], k[2]))
        else:
            o.append(("e" if t.strip().startswith(tuple(err)) else "g" if ok and t.strip().startswith(tuple(ok)) else "o", t))
    return o


KW = r"\b(?:def|return|for|in|if|elif|else|import|from|with|as|and|not|or|is|True|False|None|try|except|raise)\b"
PYTOK = re.compile(r'(?P<s>"""[^"]*"""|"""|f?"[^"]*"|f?\'[^\']*\')|(?P<k>' + KW + r')|(?P<n>\b\d+\b)')
SQTOK = re.compile(r"(?P<s>'[^']*')|(?P<k>\b(?:CREATE|TABLE|INTEGER|GENERATED|ALWAYS|AS|IDENTITY|PRIMARY|KEY|NOT|NULL|UNIQUE|TEXT|TIMESTAMPTZ|CHECK|INSERT|INTO|VALUES|ON|CONFLICT|DO|NOTHING|UPDATE|SET|WHERE|SELECT|FROM|ORDER|BY|RETURNING|ALTER|ADD|COLUMN|IS|excluded)\b)|(?P<n>\b\d+\b)")
TOKCOL = {"s": GR, "k": PUR, "n": OR}


def paint(t, sql):
    """One line of Python or SQL with quiet colors: strings, keywords, numbers."""
    o, i = [], 0
    for k in (SQTOK if sql else PYTOK).finditer(t):
        o.append(e(t[i:k.start()]))
        o.append(f'<span style="color:{TOKCOL[k.lastgroup]}">{e(k[0])}</span>')
        i = k.end()
    return "".join(o) + e(t[i:])


def stage(name, a, b):
    """Lines a..b (1-based, both ends included) of a file, with their numbers."""
    ls = STAGES[name].split("\n")
    return [(n, ls[n - 1]) for n in range(a, b + 1)]


def find(name, text, after=0):
    """The number of the first line of a file that has this text."""
    return next(n for n, t in enumerate(STAGES[name].split("\n"), 1) if n > after and text in t)


def codebox(name, lines, left, top, w, size=28, fid="file", attrs="", h=None, hot=None, sql=None):
    """A light editor panel. lines: (number, text) pairs or plain text. hot: {number: color or (color, order)} tints a line."""
    lines = [(i, t) if isinstance(t, str) else t for i, t in enumerate(lines, 1)]
    hot = hot or {}
    sqls = [t.strip().startswith(("INSERT", "VALUES", "ON CONFLICT", "RETURNING", "SET ", "CREATE", "(")) if sql is None else sql for _, t in lines]
    hh = h or cheight(len(lines), size)
    rect(fid, left, top, w, hh, 76 + 20 + max(tw(t, size) for _, t in lines))
    o = [f'<div id="{fid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{CARD};border-radius:18px;box-shadow:{SH_HERO};overflow:hidden">',
         '<div style="height:60px;background:#ECEAE3;display:flex;align-items:center;padding:0 28px">' + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{INK};white-space:nowrap", e(name)) + '</div>',
         f'<div style="padding:16px 0 0 0;font-family:{MONO}">']
    for (n, t), is_sql in zip(lines, sqls):
        st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;color:{INK}"
        c = hot.get(n)
        band = ""
        if c:
            c, order = c if isinstance(c, tuple) else (c, None)
            band = f'<span{MARK(order) if order else ""} style="position:absolute;left:0;top:0;width:100%;height:100%;background:{tint(c, .13)}"></span>'
        o.append(p("position:relative;" + st, band + f'<span style="position:relative;display:inline-block;width:76px;padding-right:24px;text-align:right;color:#B4B0A6;font-size:{size - 6}px">{n or ""}</span><span style="position:relative">{paint(t, is_sql) or "&#160;"}</span>'))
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


def num_(n, color, size=52):
    return (f'<span style="display:block;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * .54:.0f}px;font-weight:900;line-height:{size}px;text-align:center">{n}</span>')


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


RUN = "앞으로 나오는 출력은 모두 tools/demo.py로 실제로 실행한 결과예요."


def slab(x, y, w, h, title, sub, color, sid, order=None, fill=False):
    """A plain block of a flow picture."""
    rect(sid, x, y, w, h)
    bg = color if fill else tint(color, .10)
    return (f'<div id="{sid}"{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{bg};border-radius:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">'
            + p(f"font-size:38px;font-weight:900;line-height:1.3;color:{'#FFFFFF' if fill else color};white-space:nowrap", title)
            + (p(f"font-size:28px;line-height:1.4;color:{'#FFFFFF' if fill else INK};text-align:center;white-space:nowrap", sub) if sub else "") + '</div>')


def arr(x1, y1, x2, y2, color, order=None, width=6):
    return path_svg(f"M{x1},{y1} L{x2},{y2}", color, order, width)


def cross(x, y, color=RED, order=None, r=20):
    """The place where the line is cut."""
    return (f'<svg{bi("fade", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<circle cx="{x}" cy="{y}" r="{r + 12}" fill="{BG}"/><path d="M{x - r},{y - r} L{x + r},{y + r} M{x + r},{y - r} L{x - r},{y + r}" fill="none" stroke="{color}" stroke-width="9" stroke-linecap="round"/></svg>')


def table(left, top, w, head_, data, xs, size=30, row_h=60, tid="tbl", hot=None, attrs=""):
    """A result table on a white panel. xs: x offset of each column. hot: {row: color}."""
    h = 60 + len(data) * row_h + 16
    rect(tid, left, top, w, h)
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{CARD};border-radius:18px;box-shadow:{SH_HERO};overflow:hidden">',
         '<div style="height:60px;background:#ECEAE3"></div>']
    cell = lambda x, y, t, c, hh, wt: p(f"position:absolute;left:{x}px;top:{y}px;height:{hh}px;line-height:{hh}px;font-family:{MONO};font-size:{size}px;font-weight:{wt};color:{c};white-space:nowrap", e(t))
    o += [cell(x, 0, t, SUB, 60, 700) for x, t in zip(xs, head_)]
    for i, r in enumerate(data):
        c = (hot or {}).get(i)
        if c:
            o.append(f'<div style="position:absolute;left:0;top:{60 + i * row_h + 8}px;width:100%;height:{row_h - 4}px;background:{tint(c, .12)}"></div>')
        o += [cell(x, 60 + i * row_h + 8, t, c or INK, row_h - 4, 700) for x, t in zip(xs, r)]
    return "".join(o) + "</div>"


def dbrows(name, k=0):
    """Header and rows of the k-th result table in a saved psql run."""
    ls, found = out(name), []
    for i, t in enumerate(ls):
        if re.fullmatch(r"-+(\+-+)*", t.strip()):
            body = []
            for r in ls[i + 1:]:
                if r.startswith("("):
                    break
                body.append([c.strip() for c in r.split("|")])
            found.append(([c.strip() for c in ls[i - 1].split("|")], body))
    return found[k]


def phone(x, y, w, h, title, inner, pid, order=None):
    rect(pid, x, y, w, h)
    return (f'<div id="{pid}"{bi("rise", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{CARD};border-radius:36px;border:6px solid {INK};box-shadow:{SH_HERO};display:flex;flex-direction:column;align-items:center;gap:22px;padding:30px 28px;overflow:hidden">'
            + p(f"font-size:26px;font-weight:700;color:{GRAY}", title) + inner + '</div>')


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">FastAPI 10강</p>',
       f'<h1{SLAM(1)} style="font-size:120px;font-weight:900;line-height:1.15;color:#F6F5F1">재시도와<br>중복 방지</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">응답이 없어 다시 보낸 주문을<br>한 번만 저장해요</p>']
c1, c2 = ses("lost-db"), ses("three-db")
cov.append(term(c1[1:5], 960, 236, 780, size=30, tid="cov-1", title="응답이 없어서 한 번 더 보낸 뒤", extra="background:#262D3A"))
cov.append(term(c2[1:4], 960, 580, 780, size=30, tid="cov-2", title="키를 붙여 세 번 보낸 뒤", extra="background:#262D3A"))
cov.append(shine(2, "cov-2"))
RECTS.clear()
W("cover", cov, "응답이 오지 않아도 주문은 이미 저장됐을 수 있어요. 위쪽은 응답이 없어서 같은 주문을 한 번 더 보낸 결과예요. 고객은 한 번 주문했는데 테이블에는 두 건이 있어요. 아래쪽은 주문에 키를 붙여 세 번 보낸 결과예요. 서버는 세 번 모두 저장을 시도했지만 테이블에는 한 건만 있어요. 위쪽 결과를 직접 만들어 본 다음, 아래쪽처럼 한 건만 남도록 서버와 보내는 프로그램을 고쳐요.", ("intro", "들어가기"))
ORDER.append("toc")

# ---------- part 1 ----------
EB1 = "1. 응답이 오지 않은 주문"
o = [sec("story")] + head(EB1, "주문 버튼을 눌렀는데 응답이 오지 않아요", BL)
btn = lambda t, c: p(f"width:100%;height:84px;border-radius:18px;background:{c};color:#FFFFFF;font-size:32px;font-weight:900;line-height:84px;text-align:center", t)
big = lambda t, c=INK: p(f"font-size:34px;font-weight:700;line-height:1.5;color:{c};text-align:center", t)
o.append(phone(L, 210, 400, 520, "1. 주문하기", '<div style="flex:1"></div>' + big("스프링노트 2개<br>9,000원") + '<div style="flex:1"></div>' + btn("주문하기", BL), "ph-1"))
o.append(phone(560, 210, 400, 520, "2. 응답을 기다린 뒤", '<div style="flex:1"></div>' + big("응답이 오지 않았어요.<br>다시 시도해 주세요.", RED) + '<div style="flex:1"></div>' + btn("다시 주문하기", RED), "ph-2", 1))
o.append(arr(508, 470, 546, 470, GRAY, 1))
o.append(lab(1050, 236, "첫 번째 주문은<br>저장됐을까요?", INK, 60, order=1, lid="q"))
o.append(lab(1050, 440, "저장되지 않았다면 다시 눌러야 해요.", SUB, 36, order=2))
o.append(lab(1050, 500, "저장됐다면 다시 누르는 순간 두 건이 돼요.", SUB, 36, order=2))
o.append(lab(1050, 610, "이 화면만 보고는 알 수 없어요.", RED, 44, order=3))
o.append(progress(1))
o.append(lab(L, 810, "FastAPI 2강에서는 요청이 끝날 때까지 주문 버튼을 막아 두라고 했어요.", INK, 38))
o.append(lab(L, 872, "응답이 끝내 오지 않으면 버튼을 다시 열어야 하고, 고객은 또 눌러요.", INK, 38))
W("story", o, "첫 번째 주문이 저장됐는지는 이 화면만 보고는 알 수 없어요. 저장되지 않았다면 다시 눌러야 스프링노트를 받을 수 있어요. 저장됐다면 다시 누르는 순간 스프링노트 네 개를 주문한 셈이 돼요. FastAPI 2강에서 배운 대로 버튼을 막아 두면 빠르게 두 번 누르는 일은 막을 수 있어요. 하지만 응답이 오지 않으면 버튼을 다시 열어 줄 수밖에 없고, 고객은 또 눌러요. 고객 대신 프로그램이 다시 보낼 때도 두 건이 저장될 수 있어요. " + RUN, ("lost", "응답이 오지 않은 주문"))

o = [sec("cut")] + head(EB1, "어디에서 끊겨도 고객 화면은 똑같아요", BL)
X = (330, 760, 1130)  # customer, server, table
for x, t, c in zip(X, ("고객 앱", "서버", "테이블"), (BL, GR, PUR)):
    o.append(lab(x - 100, 200, t, c, 38, w=200, align="center"))
o += [lab(1265, 200, "테이블에 있나요?", INK, 32, w=290, align="center"), lab(1570, 200, "고객 화면", INK, 32, w=254, align="center")]
CUTS = [("요청이 가다가 끊김", 0, "없어요"), ("저장하다가 멈춤", 1, "없어요"), ("응답이 오다가 끊김", 2, "있어요")]
for i, (t, cut, saved) in enumerate(CUTS):
    y = 262 + i * 214
    o.append(hair(L, y, 1728))
    o.append(lab(L, y + 16, t, INK, 30, over=True))
    a, b, c = X
    ya, yb = y + 92, y + 152
    seg = [(a + 20, ya, b - 40, ya), (b + 20, ya, c - 40, ya), (c - 20, yb, a + 40, yb)]
    for k, (x1, y1, x2, y2) in enumerate(seg):
        if k < cut:
            o.append(arr(x1, y1, x2, y2, (BL, GR, TEAL)[k], width=5))
        elif k == cut:
            xm = (x1 + x2) / 2 if k < 2 else (a + b) / 2
            o.append(arr(x1, y1, xm - (30 if k < 2 else -30), y2, (BL, GR, TEAL)[k], width=5).replace("marker-end", "data-x"))
            o.append(cross(int(xm), y1, order=1))
    o.append(p(f"position:absolute;left:1290px;top:{y + 86}px;width:240px;font-size:44px;font-weight:900;text-align:center;color:{RED if saved == '있어요' else SUB}", saved, bi("fade", 2)))
    o.append(p(f"position:absolute;left:1570px;top:{y + 94}px;width:254px;font-size:34px;font-weight:700;text-align:center;color:{INK}", "응답 없음", bi("fade", 1)))
o.append(hair(L, 262 + 3 * 214, 1728))
o.append(lab(L, 930, "세 번째 경우를 다뤄요. 주문은 저장됐는데 고객은 응답을 받지 못했어요.", INK, 38, order=3))
W("cut", o, "고객 앱이 알 수 있는 것은 응답이 없다는 사실뿐이에요. 첫 번째는 요청이 서버에 도착하지 못한 경우예요. 두 번째는 서버가 저장하다가 멈춘 경우예요. SQL 8강에서 본 것처럼 COMMIT까지 가지 못한 변경은 취소되니 테이블에 남지 않아요. 세 번째는 저장을 마쳤는데 응답이 돌아오다가 끊긴 경우예요. 앞의 두 경우는 다시 보내야 하고, 세 번째는 다시 보내면 두 건이 돼요. 고객 화면으로는 셋을 구별할 수 없으니, 다시 보내도 괜찮도록 서버가 이미 받은 주문을 알아보게 만들어요.")

o = [sec("flow")] + head(EB1, "고치고 실행할 파일 네 개와 테이블 두 개", BL)
o.append(slab(L, 270, 480, 200, m("send_order.py", OR, 36), "키를 붙이고<br>기다렸다 다시 보내요", OR, "f-send"))
o.append(slab(720, 270, 480, 200, m("save.py", PUR, 36), "같은 키는<br>한 번만 저장해요", PUR, "f-save"))
o.append(slab(1344, 270, 480, 200, m("shop_order", GR, 36), "주문 하나에 한 행<br>키 열에 UNIQUE", GR, "f-tab"))
o.append(arr(590, 370, 704, 370, OR))
o.append(arr(1214, 370, 1328, 370, PUR))
o.append(lab(596, 302, "주문과 키", OR, 26))
o.append(slab(L, 600, 480, 200, m("send_all.py", TEAL, 36), "주문을 차례로 보내고<br>실패하면 저장해 둬요", TEAL, "f-all", 1))
o.append(slab(720, 600, 480, 200, m("dead_letter", TEAL, 36), "201을 받지 못한<br>주문", TEAL, "f-dead", 1))
o.append(slab(1344, 600, 480, 200, m("resend.py", TEAL, 36), "원인을 고친 뒤<br>다시 보내요", TEAL, "f-re", 1))
o.append(arr(590, 700, 704, 700, TEAL, 1))
o.append(arr(1214, 700, 1328, 700, TEAL, 1))
o.append(lab(L, 212, "2, 3, 4파트", GRAY, 30))
o.append(lab(L, 542, "5파트", GRAY, 30, order=1))
o.append(lab(L, 868, "네 파일은 모두 시작 파일에 있어요. 고칠 파일은 save.py, send_order.py, send_all.py예요.", INK, 36))
W("flow", o, "윗줄을 먼저 만들어요. 보내는 프로그램은 주문마다 키를 붙이고, 응답이 없으면 기다렸다가 같은 키로 다시 보내요. 서버는 같은 키로 온 주문을 한 번만 저장해요. 보내는 쪽이 같은 키를 붙이고 서버가 그 키를 확인해야 중복이 없어져요. 아랫줄은 그래도 실패한 주문을 처리하는 부분이에요. 201을 받지 못한 주문을 테이블에 저장해 두고, 원인을 고친 다음 다시 보내요. save.py는 내용을 바꾸고, send_order.py와 send_all.py에는 빠진 함수를 적어 넣어요. 주문을 받는 서버 order_server.py와 다시 보내는 resend.py는 고치지 않아요.")

o = [sec("ready")] + head(EB1, "실습에 쓰는 터미널 세 개", BL)
o.append(term(ses("setup")[:4], L, 200, 1160, size=30, tid="t-set", title="터미널"))
o.append(lab(1310, 220, "시작 파일은<br>실습 1번에서 받아요", INK, 36))
o.append(lab(1310, 340, "SQL 9강의 sports-app은<br>건드리지 않아요", SUB, 32))
data = [[num_("1", GR), "서버", m("uv run order_server.py", GR, 30), "주문을 받아요. 파일을 고치면 Ctrl+C로 끄고 다시 켜요"],
        [num_("2", OR), "명령", m("curl ...  uv run ...", OR, 30), "주문을 보내요"],
        [num_("3", PUR), "psql", m("docker exec -it my-pg psql ...", PUR, 30), "테이블을 조회해요. 실습이 끝날 때까지 켜 둬요"]]
o += rows(L, 520, 1728, data, [(0, 80, ""), (90, 130, f"font-size:36px;font-weight:900;color:{INK}"), (230, 600, ""), (850, 878, f"font-size:30px;color:{SUB}")], 116)
o.append(lab(L, 892, f'psql은 SQL 9강까지 쓴 {m("my-pg", PUR, 34)} 컨테이너의 {m("shop_demo", PUR, 34)}에 접속해요.<br>주문을 저장할 {m("shop_order", PUR, 34)} 테이블은 실습 1번에서 만들어요.', INK, 36))
W("ready", o, "새 폴더 retry-lab을 만들고 psycopg를 설치해요. SQL 9강에서 만든 sports-app은 그대로 둬요. 첫 번째 터미널에서는 서버를 실행해요. 서버는 시작할 때 save.py를 읽기 때문에, save.py를 고치면 Ctrl+C로 끄고 다시 켜야 해요. 두 번째 터미널에서는 주문을 보내고, 세 번째 터미널에서는 psql로 테이블을 조회해요. psql은 docker exec -it my-pg psql -U postgres -d shop_demo로 접속하고 실습이 끝날 때까지 켜 둬요. 접속하면 실습 1번의 CREATE TABLE로 shop_order 테이블부터 만들어요. 열은 id, product_id, qty 세 개예요.")

o = [sec("lost")] + head(EB1, "첫 요청은 실패로 끝났는데 테이블에는 두 건이 있어요", BL)
ls = ses("lost")
o.append(term(ls, L, 190, 1728, size=30, tid="t-lost", title="명령 터미널"))
o.append(under(1, ls, 0, "--max-time 1", L, 190, 30, OR))
sv = ses("lost-srv", 2, 5)
o.append(term(sv, L, 500, 1000, size=28, tid="t-srv", title="서버 터미널 (slow 1로 실행)", attrs=bi("rise", 2)))
o.append(under(3, sv, 0, sv[0][1], L, 500, 28, T_CMD))
hd, bd = dbrows("lost-db")
o.append(table(1140, 500, 684, hd, bd, (40, 200, 460), hot={0: RED, 1: RED}, tid="tb", attrs=bi("rise", 3)))
o.append(lab(L, 800, "서버는 첫 주문을 저장하고 201을 기록했어요. 응답만 3초 늦었어요.", INK, 38, order=2))
o.append(lab(L, 866, "curl이 1초 만에 연결을 끊어서, 같은 주문을 한 번 더 보냈어요.", INK, 38, order=3))
W("lost", o, "첫 번째 curl은 오류로 끝났지만 주문은 저장됐어요. 서버를 slow 1로 실행하면 처음 한 번은 저장한 뒤 3초 늦게 응답해요. curl의 --max-time 1은 1초까지만 기다리는 옵션이라, Operation timed out이라는 오류를 내고 연결을 끊어요. 서버 터미널의 첫 줄에 201과 1번 주문이 있으니 저장은 끝난 상태예요. 보낸 쪽은 서버 기록을 볼 수 없어서 한 번 더 보내고, 테이블에는 똑같은 주문이 두 건 생겨요.")

# ---------- part 2 ----------
EB2 = "2. ON CONFLICT"
o = [sec("dup")] + head(EB2, "UNIQUE를 건 idem_key에 같은 키를 두 번 넣은 결과", GR)
al = ses("alter")
o.append(term(al, L, 190, 1728, size=28, tid="t-al", title="psql"))
o.append(under(1, al, 2, "idem_key TEXT NOT NULL UNIQUE", L, 190, 28, OR))
dp = ses("dup")
o.append(term(dp, L, 480, 1420, size=28, tid="t-dup", title="psql"))
o.append(lab(1556, 580, "첫 번째는<br>저장되고", GR, 34))
o.append(lab(1556, 700, "두 번째는<br>오류예요", RED, 34))
o.append(lab(L, 900, "테이블에는 한 건만 남지만, 다시 보낸 고객은 오류를 받아요.", INK, 38, order=1))
o.append(progress(2))
W("dup", o, "같은 주문을 두 번 저장하지 못하게 하려면 SQL 2강에서 배운 UNIQUE를 걸어요. 앞에서 저장한 두 건을 지우고 idem_key 열을 추가해요. 주문마다 다른 값을 적는 열이에요. NOT NULL도 걸어서 키가 없는 주문은 저장되지 않게 해요. k-1을 두 번 넣으면 두 번째 INSERT는 duplicate key 오류로 끝나요. 두 건이 되는 문제는 해결됐지만, 응답을 못 받아서 다시 보낸 고객이 이번에는 오류를 받아요. 다음 장에서는 이미 저장한 주문이면 오류 없이 넘어가게 바꿔요.", ("conflict", "ON CONFLICT"))

o = [sec("nothing")] + head(EB2, "DO NOTHING을 붙이면 키가 겹쳐도 오류가 나지 않아요", GR)
nt = ses("nothing")
o.append(term(nt, L, 200, 1256, size=32, tid="t-no", title="psql"))
o.append(under(1, nt, 2, "ON CONFLICT (idem_key) DO NOTHING", L, 200, 32, T_OK))
o.append(lab(1390, ty(200, 2, 32) - 24, f'{m("(idem_key)", GR, 34)}가<br>겹치면', INK, 36, order=1))
o.append(lab(1390, ty(200, 3, 32) + 44, f'{m("INSERT 0 0", OR, 34)}<br>저장한 행이 0개예요', INK, 32, order=2))
o.append(lab(1390, ty(200, 7, 32) - 40, f'{m("INSERT 0 1", GR, 34)}<br>새 키라 1개 저장했어요', INK, 32, order=2))
o.append(lab(L, 730, "마지막 숫자는 실제로 저장한 행의 수예요.", INK, 38, order=2))
o.append(lab(L, 796, f'{m("k-1", INK, 34)}은 앞 장에서 저장한 키, {m("k-2", INK, 34)}는 처음 넣는 키예요.', SUB, 34, order=2))
o.append(why("다시 보낸 주문은 잘못된 요청이 아니라서 오류로 처리하지 않아요.", GR))
W("nothing", o, "INSERT 문 끝에 ON CONFLICT를 추가하면 키가 겹쳐도 오류가 나지 않아요. ON CONFLICT 뒤의 괄호에는 UNIQUE를 건 열을 적고, DO NOTHING은 겹치면 아무것도 저장하지 말라는 뜻이에요. 결과에 나온 INSERT 0 뒤의 숫자가 실제로 저장한 행의 수예요. k-1은 앞 장에서 저장했으니 0이고, k-2는 처음 넣으니 1이에요. 앞의 0은 예전 기능에서 쓰던 자리라 항상 0이에요.")

o = [sec("returning")] + head(EB2, "RETURNING은 새로 저장한 행만 반환해요", GR)
rt = ses("returning")
cut = next(i for i, l in enumerate(rt) if full(l).startswith("shop_demo=#") and i)
r1, r2 = [("d", "INSERT INTO ... 줄은 앞 장과 같아요")] + rt[1:cut], [("d", "INSERT INTO ... 줄은 앞 장과 같아요")] + rt[cut + 1:]
o.append(term(r1, L, 196, 848, size=26, tid="t-r1", title="이미 있는 k-2", h=theight(len(r2), 26)))
o.append(term(r2, 976, 196, 848, size=26, tid="t-r2", title="처음 넣는 k-3"))
o.append(frame(1, r1, 6, "(0 rows)", L, 196, 26, T_ERR))
o.append(frame(1, r2, 6, "6", 976, 196, 26, T_OK))
o.append(lab(L, 700, f'파이썬에서는 {m("fetchone()", INK, 34)}이 {m("None", RED, 34)}이면 이미 저장한 주문이에요.', INK, 40, order=1))
o.append(lab(L, 772, "이때는 같은 키로 SELECT를 실행해 처음 저장한 번호를 찾아요.", INK, 40, order=2))
o.append(why("반환된 행이 있는지만 확인하면 새 주문인지 구별돼요.", GR))
W("returning", o, "RETURNING은 SQL 1강에서 방금 바뀐 행을 바로 확인할 때 썼어요. 실제로 저장한 행만 반환하기 때문에, 키가 겹쳐서 건너뛴 INSERT에서는 0행이 나와요. 파이썬에서는 fetchone이 None을 반환하는 것으로 확인해요. 다시 보낸 고객에게도 주문 번호를 알려 줘야 하니, None이면 같은 키로 SELECT를 실행해서 처음 저장한 번호를 찾아요.")

o = [sec("gap")] + head(EB2, "중간 번호가 비어도 주문이 사라진 것은 아니에요", GR)
hd, bd = dbrows("gap")
o.append(table(L, 210, 900, hd, bd, (50, 210, 450, 640), size=34, row_h=84, tid="tb-gap"))
o.append(lab(1080, 224, "2번, 3번, 5번이<br>비어 있어요", OR, 48))
o.append(lab(1080, 380, "k-1을 두 번 더 넣을 때 2번과 3번,<br>k-2를 한 번 더 넣을 때 5번을 썼어요.", INK, 32, order=1))
o.append(lab(L, 620, "PostgreSQL은 키가 겹치는지 확인하기 전에 번호부터 정해요.", INK, 40, order=1))
o.append(lab(L, 690, "저장하지 못해도 그 번호는 다시 쓰지 않아요.", INK, 40, order=1))
o.append(lab(L, 800, "주문이 몇 건인지는 번호로 짐작하지 말고 count(*)로 확인해요.", SUB, 36, order=2))
W("gap", o, "번호가 비어 있어도 정상이에요. SQL 2강에서 실패한 INSERT도 번호를 하나 쓴다고 했고, ON CONFLICT도 마찬가지예요. PostgreSQL 문서에도 겹치는지 확인하기 전에 번호를 먼저 정하기 때문에 빈 번호가 생길 수 있다고 적혀 있어요. k-1은 오류가 날 때 한 번, DO NOTHING을 붙여 또 한 번 넣어 봤으니 2번과 3번을 썼어요. k-2는 RETURNING을 볼 때 한 번 더 넣어서 5번을 썼어요. 주문 수를 알고 싶으면 번호를 보지 말고 count로 세요.")

o = [sec("wait")] + head(EB2, "같은 키를 동시에 넣으면 뒤에 온 쪽이 기다려요", GR)
wa, wb = OUTJ["wait"][0], OUTJ["wait"][1]
la, lb = ses(wa["a"]), ses(wa["b"])
o.append(term(la, L, 190, 820, size=26, tid="t-a", title="창 1 (먼저 온 요청)"))
o.append(term(lb[:5] + [("o", "")], 1004, 190 + 2 * 39, 820, size=26, tid="t-b", title="창 2 (같은 키로 뒤에 온 요청)", attrs=bi("fade", 1)))
o.append(frame(2, la, 8, "COMMIT;", L, 190, 26, T_OK))
o.append(lab(1036, ty(190 + 78, 5, 26) + 2, full(lb[5]), T_OUT, 26, order=2, mono=True, weight=400, over=True))
o.append(frame(2, lb, 5, "INSERT 0 0", 1004, 190 + 78, 26, T_CMD))
o.append(lab(1004, 616, "COMMIT을 실행하면 바로 결과가 나와요", OR, 32, order=2))
o.append(lab(L, 710, f'창 1이 {m("COMMIT", GR, 34)}이면 {m("INSERT 0 0", OR, 34)}. 이미 저장된 주문이에요.', INK, 38, order=2))
o.append(lab(L, 780, f'창 1이 {m("ROLLBACK", RED, 34)}이면 {m(wb["b"][-1], GR, 34)}. 앞 주문이 취소돼서 뒤 주문이 저장돼요.', INK, 38, order=3))
o.append(lab(L, 880, "동시에 와도 PostgreSQL이 하나씩 처리해서 한 건만 남아요.", INK, 38, order=3))
W("wait", o, "SQL 8강처럼 psql 창을 두 개 열어요. 창 1에서 BEGIN을 실행하고 주문을 넣은 뒤 COMMIT하지 않고 멈춰요. 창 2에서 같은 키를 넣으면 결과가 나오지 않아요. 창 1의 주문이 저장될지 취소될지 아직 정해지지 않았기 때문이에요. 창 1에서 COMMIT을 실행하면 창 2에 바로 INSERT 0 0이 나와요. COMMIT 대신 ROLLBACK을 실행하면 앞 주문이 취소되니, 창 2의 주문이 저장되고 INSERT 0 1이 나와요. 어느 쪽이든 테이블에는 한 건만 남아요.")

o = [sec("target")] + head(EB2, "UNIQUE가 없는 열을 적었을 때 나는 오류", GR)
tg = ses("target")
o.append(term(tg, L, 200, 1728, size=30, tid="t-tg", title="psql"))
o.append(under(1, tg, 2, "(product_id)", L, 200, 30, T_ERR))
o.append(lab(L, 550, "product_id는 여러 주문이 같은 값을 가질 수 있는 열이에요.", INK, 40, order=1))
o.append(lab(L, 620, "겹쳤다고 판단할 기준이 없어서 PostgreSQL이 오류를 내요.", INK, 40, order=1))
data = [[m("ON CONFLICT (idem_key)", GR, 32), "PRIMARY KEY나 UNIQUE를 건 열"], [m("ON CONFLICT (a, b)", GR, 32), "UNIQUE (a, b)처럼 두 열에 함께 건 경우"]]
o += rows(L, 730, 1728, data, [(0, 640, ""), (660, 1000, f"font-size:34px;color:{INK}")], 96, order_of=lambda i: 2)
W("target", o, "이 오류가 나오면 괄호 안의 열에 UNIQUE가 걸려 있는지부터 확인해요. ON CONFLICT에 적은 열과 맞는 UNIQUE 제약이 없다는 메시지예요. product_id는 여러 주문이 같은 값을 가질 수 있어서 겹쳤다고 판단할 기준이 없어요. 괄호에는 PRIMARY KEY나 UNIQUE를 건 열만 적어요. 두 열을 묶어 UNIQUE를 걸었다면 괄호에도 두 열을 함께 적어요.")

# ---------- part 3 ----------
EB3 = "3. 멱등 키"
o = [sec("key")] + head(EB3, "주문마다 키를 하나 만들고, 다시 보낼 때도 그대로 써요", PUR)
o.append(codebox("요청", [(None, "POST /orders HTTP/1.1"), (None, 'Idempotency-Key: "lab-1"'), (None, "Content-Type: application/json"), (None, ""), (None, '{"productId": 1, "qty": 2}')], L, 200, 900, 36, fid="c-req", hot={}, sql=False))
o.append(pen_box(1, L + 60, 200 + 76 + lh(36) + 2, 560, lh(36) - 6, PUR))
o.append(lab(1060, 226, "멱등", PUR, 60))
o.append(lab(1060, 320, "여러 번 실행해도<br>한 번 실행한 것과 결과가 같다", INK, 40))
o.append(lab(1060, 450, "HTTP 표준에서 PUT과 DELETE는 멱등이에요.<br>POST는 아니라서 키를 붙여 멱등하게 만들어요.", SUB, 32))
for k, (x, t, d) in enumerate(((L, "처음 보낼 때", "키를 하나 만들어요"), (L + 600, "응답이 없어 다시 보낼 때", "같은 키를 그대로 써요"), (L + 1200, "새로 주문할 때", "새 키를 만들어요"))):
    o.append(lab(x, 690, t, PUR if k == 1 else INK, 38, order=2))
    o.append(lab(x, 750, d, SUB, 34, order=2))
    if k:
        o.append(hair(x - 40, 690, 2, order=2, h=110))
o.append(why("상품과 수량이 같아도 다른 고객의 주문일 수 있어서, 키로 같은 주문인지 구별해요.", PUR))
o.append(progress(3))
W("key", o, "주문마다 하나씩 붙이는 이 값을 멱등 키라고 해요. 멱등은 여러 번 실행해도 한 번 실행한 것과 결과가 같다는 뜻이에요. FastAPI 2강에서 PUT과 DELETE는 두 번 보내도 결과가 같다고 했어요. POST는 그렇지 않아서, 키를 붙여 서버가 같은 주문을 알아보게 해요. 상품과 수량만 보고 같은 주문이라고 판단하면 안 돼요. 고객 두 명이 똑같이 스프링노트 두 개를 주문할 수도 있어요. 키는 요청 헤더 Idempotency-Key에 적어요. 이 헤더는 2026년 12월 23일에 아직 표준이 아니고, 인터넷 표준을 정하는 IETF에서 초안 9판까지 나와 있어요. 초안이 값을 큰따옴표로 감싸라고 해서 실습에서도 그렇게 적어요. 지금은 읽기 쉽게 lab-1처럼 짧은 키를 쓰고, 4파트부터는 uuid로 만들어요.", ("key", "멱등 키"))

SV = "src/save.py"
o = [sec("save")] + head(EB3, "먼저 INSERT하고, 0행이면 처음 저장한 주문을 찾아요", PUR)
n1, n2, n3, n4 = find(SV, "if not key"), find(SV, "ON CONFLICT"), find(SV, "if row is None"), find(SV, "!= (product_id, qty)")
sl = [(n, t if n != 2 else t.split(" 같은 키는")[0] + '"""') for n, t in stage(SV, 1, len(STAGES[SV].split("\n")))]
o.append(codebox("save.py", sl, L, 190, 1310, 24, fid="c-save", hot={n1: (RED, 1), n1 + 1: (RED, 1), n2: (GR, 2), n2 + 1: (GR, 2), n3: (BL, 3), n4: (OR, 4), n4 + 1: (OR, 4)}))
at = lambda n: 190 + 76 + (n - 1) * lh(24)
o.append(lab(1430, at(n1) - 4, "키가 없으면 400", RED, 32, order=1))
o.append(lab(1430, at(n2) - 6, "같은 키가 있으면<br>저장하지 않고 0행", GR, 32, order=2))
o.append(lab(1430, at(n3) - 4, "0행이면 처음 저장한<br>주문을 찾아요", BL, 32, order=3))
o.append(lab(1430, at(n4) - 4, "내용이 다르면 422", OR, 32, order=4))
o.append(lab(1430, at(n4) + 60, "다시 온 주문에도<br>처음과 같은 응답", INK, 32, order=4))
W("save", o, "키가 없으면 같은 주문이 다시 와도 알아볼 수 없으니 400을 반환해요. 가운데 SQL은 2파트에서 연습한 INSERT예요. 새 주문이면 row에 번호가 들어 있고, 이미 있는 키면 row가 None이에요. None일 때만 그 키로 처음 저장한 행을 조회해요. 조회한 상품이나 수량이 이번 요청과 다르면 422를 반환해요. 마지막 return은 새 주문에도, 다시 온 주문에도 똑같이 실행돼요. 다시 보낸 고객은 처음 응답을 받지 못했으니 그때 보내려던 주문 번호를 다시 알려 줘요. 데이터베이스 연결은 order_server.py가 열고, SQL 9강처럼 with 블록이 끝날 때 COMMIT해요.")

o = [sec("three")] + head(EB3, "같은 키로 세 번 보내도 한 건만 저장돼요", PUR)
th = ses("three")
o.append(term(th, L, 190, 1728, size=25, tid="t-th", title="명령 터미널 (테이블을 비우고 서버를 slow 2로 실행)"))
o.append(under(1, th, 0, 'Idempotency-Key: "lab-1"', L, 190, 25, OR))
hd, bd = dbrows("three-db")
o.append(table(L, 560, 900, hd, bd, (50, 210, 450, 620), size=34, row_h=84, hot={0: GR}, tid="tb3", attrs=bi("rise", 2)))
o.append(lab(1080, 572, "테이블에는 한 건", GR, 56, order=2))
o.append(lab(1080, 664, "서버는 세 번 모두 INSERT를 실행했어요.", INK, 34, order=2))
o.append(lab(L, 800, "두 번은 응답을 못 받았고, 세 번째 응답에 처음 저장한 번호 1이 왔어요.", INK, 38, order=2))
o.append(lab(L, 866, "보내는 쪽은 응답이 없으면 같은 키로 다시 보내요.", INK, 38, order=2))
o.append(lab(L, 944, f'보내기 전에 psql에서 {m("TRUNCATE shop_order RESTART IDENTITY;", PUR, 30)}로 연습한 행을 지워요.', SUB, 32))
W("three", o, "먼저 psql에서 TRUNCATE shop_order RESTART IDENTITY;로 ON CONFLICT를 연습한 행을 지워요. 지우지 않으면 번호와 행 수가 화면과 달라요. 서버를 slow 2로 실행해서 처음 두 번은 응답이 늦어지게 했어요. 세 번 모두 같은 키 lab-1을 붙였어요. 앞의 두 번은 시간 초과로 끝났지만 테이블을 조회하면 주문은 한 건이에요. 세 번째 요청도 새로 저장되지 않고, 처음 저장한 1번 주문을 응답으로 받아요. 보내는 쪽은 응답이 올 때까지 같은 키로 다시 보내도 돼요.")

o = [sec("differ")] + head(EB3, "같은 키로 다른 주문을 보내면 422로 응답해요", PUR)
df = ses("differ")
i2 = next(i for i, l in enumerate(df) if i and l[0] == "$")
show = [df[0], ("e", df[1][1]), ("e", df[i2 - 1][1]), df[i2], ("e", df[i2 + 1][1]), ("e", df[-1][1])]
o.append(term(show, L, 190, 1728, size=26, tid="t-df", title="명령 터미널 (헤더 일부 생략)"))
o.append(under(1, show, 0, '"qty": 5', L, 190, 26, T_ERR))
data = [["처음 온 키", m("201", GR, 34), "저장하고 주문 번호를 알려 줘요"],
        ["이미 저장한 키, 같은 내용", m("201", GR, 34), "처음과 같은 주문 번호를 알려 줘요"],
        ["이미 저장한 키, 다른 내용", m("422", RED, 34), "저장하지 않고 내용이 다르다고 알려 줘요"],
        ["키가 없음", m("400", RED, 34), "다시 와도 알아볼 수 없으니 저장하지 않아요"]]
o += rows(L, 570, 1728, data, [(0, 640, f"font-size:34px;font-weight:700;color:{INK}"), (660, 140, ""), (830, 898, f"font-size:32px;color:{SUB}")], 84, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 90), kind="rise")
o.append(lab(L, 932, "422와 400은 Idempotency-Key 헤더의 초안이 권하는 상태 코드예요.", SUB, 32))
W("differ", o, "앞에서 두 개를 저장한 lab-1로 다섯 개를 주문해 봤어요. 키는 같은데 내용이 다르면 새 주문인지 다시 보낸 주문인지 알 수 없어요. 처음 주문의 201을 그대로 보내면 고객은 다섯 개가 저장된 줄 알아요. 새로 저장하면 키를 쓰는 의미가 없어져요. 그래서 저장하지 않고 422로 응답해요. 422는 요청의 형식은 읽었지만 이 내용으로는 처리할 수 없다는 뜻이에요. 멱등 키 헤더의 초안도 이럴 때는 422를, 키가 없을 때는 400을 보내라고 권해요. 아직 표준으로 정해지지 않았으니, 우리 서버에서 쓰는 규칙은 API 문서에 적어 둬요.")

o = [sec("burst")] + head(EB3, "열 번을 동시에 보내도 한 건만 저장돼요", PUR)
bs = ses("burst")
o.append(term(bs, L, 200, 1100, size=34, tid="t-bs", title="명령 터미널"))
hd, bd = dbrows("burst-db")
o.append(table(1260, 200, 564, hd, bd, (50,), size=44, row_h=96, hot={0: GR}, tid="tb-b", attrs=bi("rise", 1)))
o.append(lab(1260, 404, "키가 burst-1인 행만 셌어요", SUB, 30, order=1))
for k in range(10):
    y = 484 + k * 32
    o.append(arr(L + 90, y, 800, y, OR if k == 0 else GRAY, width=4))
o.append(lab(L, 616, "10번", OR, 34))
o.append(slab(830, 470, 380, 320, "PostgreSQL", "먼저 온 하나만 저장하고<br>아홉은 기다렸다가 0행", GR, "s-pg"))
o.append(arr(1230, 630, 1350, 630, GR))
o.append(slab(1370, 560, 454, 140, "주문 한 건", "", PUR, "s-one", fill=True))
o.append(lab(L, 860, "요청 열 개가 모두 201과 같은 주문 번호를 받아요.", INK, 38))
BN = re.search(r"\[(\d+)\]", open(os.path.join(HERE, "out", "burst.txt"), encoding="utf-8").read())[1]
W("burst", o, "시작 파일의 burst.py는 같은 키를 붙인 같은 주문 열 개를 동시에 보내요. 열 개 모두 201과 같은 주문 번호를 받아요. 테이블에서 키가 burst-1인 행을 세면 한 건이에요. 2파트에서 창 두 개로 확인한 것처럼, PostgreSQL이 먼저 온 하나를 저장하고 나머지는 기다렸다가 0행으로 끝내요. 주문 번호가 " + BN + "번인 이유는 저장하지 못한 요청도 번호를 하나씩 쓰기 때문이에요. 여러분 화면에서는 다른 번호일 수 있어요.")

CK = "stages/check_save.py"
o = [sec("check")] + head(EB3, "SELECT를 먼저 하는 코드에 주문이 동시에 올 때", PUR)
c1_, c2_ = find(CK, "SELECT id"), find(CK, "INSERT INTO")
o.append(codebox("SELECT를 먼저 하는 save.py", stage(CK, 2, 11), L, 180, 1130, 24, fid="c-ck", hot={c1_: (BL, 1), c2_: (RED, 1)}))
o.append(lab(1270, 300, "여러 요청이<br>동시에 SELECT하면", INK, 34, order=1))
o.append(lab(1270, 410, "모두 0행을 받아요", BL, 34, order=1))
o.append(lab(1270, 480, "그래서 모두 INSERT해요", RED, 34, order=1))
ck = OUTJ["check"]
fails = lambda r: next((int(re.search(r"답 (\d+)번", t)[1]) for t in r["burst"] if t.startswith("500")), 0)
line = lambda k, f_: "  ".join(str(f_(r)) for r in ck[k])
data = [["SELECT 먼저, UNIQUE 없음", m(line("nounique", lambda r: r["rows"]), RED, 34), m(line("nounique", fails), GRAY, 34)],
        ["SELECT 먼저, UNIQUE 있음", m(line("unique", lambda r: r["rows"]), GR, 34), m(line("unique", fails), RED, 34)],
        ["ON CONFLICT", m(line("conflict", lambda r: r["rows"]), GR, 34), m(line("conflict", fails), GR, 34)]]
o += [lab(L, 660, "burst.py를 다섯 번씩 실행했어요", GRAY, 28, order=2), lab(L + 760, 660, "저장된 주문 수", GRAY, 28, order=2), lab(L + 1260, 660, "500 응답 수", GRAY, 28, order=2)]
o += rows(L, 706, 1728, data, [(0, 740, f"font-size:34px;font-weight:700;color:{INK}"), (760, 480, ""), (1260, 460, "")], 78, order_of=lambda i: 2)
o.append(lab(L, 962, "첫 줄의 숫자는 실행할 때마다 달라요. 하나씩 보내면 늘 한 건이라 문제가 보이지 않아요.", INK, 32, order=2))
W("check", o, "SELECT로 먼저 찾아보고 없을 때만 INSERT하는 코드도 요청이 하나씩 오면 문제가 없어요. 하지만 여러 요청이 동시에 SELECT하면 모두 아직 주문이 없다는 결과를 받고 각자 INSERT해요. burst.py를 다섯 번씩 실행해 보니 UNIQUE가 없을 때는 세 건이나 네 건이 저장됐어요. UNIQUE를 걸면 한 건만 남지만, 늦은 요청 한두 개는 500 오류를 받아요. ON CONFLICT를 쓰면 다섯 번 모두 한 건이고 오류도 없어요. 확인과 저장이 한 문장이라 그 사이에 다른 요청이 끼어들지 못해요. 혼자 테스트할 때는 드러나지 않다가 주문이 몰릴 때 생기는 문제이니, 처음부터 UNIQUE와 ON CONFLICT를 써요.")

o = [sec("newkey")] + head(EB3, "다시 보낼 때마다 키를 새로 만드는 실수", PUR)
nk = "stages/newkey.py"
o.append(codebox("newkey.py", stage(nk, 5, 7), L, 200, 1290, 30, fid="c-nk", hot={6: RED}))
o.append(lab(1430, 220, "반복문 안에서<br>키를 만들어요", RED, 36))
o.append(lab(1430, 490, "여기서는 보기만 해요.<br>고치는 연습은 사이트의<br>바로 쳐 보기에 있어요.", SUB, 32))
o.append(term(ses("newkey"), L, 470, 1290, size=28, tid="t-nk", title="명령 터미널 (서버는 slow 1)"))
hd, bd = dbrows("newkey-db")
o.append(table(L, 710, 1728, hd, [[r[0], r[1], r[2], r[3][:8] + "…"] for r in bd], (50, 250, 500, 750), size=32, row_h=66, hot={0: RED, 1: RED}, tid="tb-nk", attrs=bi("rise", 1)))
o.append(lab(L, 940, f'키는 반복문 {m("앞에서", PUR, 34).replace(MONO, SANS)} 한 번만 만들고, 다시 보낼 때도 그대로 써요.', INK, 38, order=2))
W("newkey", o, "키를 만드는 코드가 반복문 안에 있어서 다시 보낼 때마다 새 키가 생겨요. 서버에는 처음 보는 주문이라 또 저장돼요. 키도 붙이고 ON CONFLICT도 썼는데 두 건이 저장됐다면 이 부분부터 확인해요. uuid4는 겹치지 않는 값을 만드는 파이썬 표준 라이브러리 함수예요. 키는 주문이 생긴 순간에 한 번 만들고 주문과 함께 보관해요. 프로그램을 껐다 켜도 같은 키를 써야 한다면 파일이나 테이블에 주문과 같이 저장해 둬요. 5파트의 orders.json이 그런 파일이에요. newkey.py는 시작 파일에 없으니 여기서는 보기만 하고, 사이트의 바로 쳐 보기에서 같은 실수를 고쳐 봐요.")

# ---------- part 4 ----------
EB4 = "4. 기다렸다 다시 보내기"
SO = "src/send_order.py"
p0, p1 = find(SO, "def post_order"), find(SO, "답을 못 받았어요")
o = [sec("post")] + head(EB4, "urlopen으로 주문 보내기", OR)
r0 = find(SO, "req = Request")
o.append(codebox("send_order.py", stage(SO, r0, r0 + 7), L, 200, 1420, 26, fid="c-post", hot={r0 + 2: (PUR, 1), r0 + 3: (BL, 2), r0 + 7: (OR, 3)}))
at = lambda n: 200 + 76 + (n - r0) * lh(26)
o.append(lab(1550, at(r0 + 2) - 40, "딕셔너리를<br>JSON 문자열로", PUR, 30, order=1))
o.append(lab(1550, at(r0 + 3) + 8, "헤더에 키", BL, 30, order=2))
o.append(lab(1550, at(r0 + 7) - 34, "1초까지만<br>기다려요", OR, 30, order=3))
data = [[m("curl", GRAY, 32), m('--json \'{...}\'', INK, 30), m('-H \'Idempotency-Key: "..."\'', INK, 30), m("--max-time 1", INK, 30)],
        [m("urlopen", OR, 32), m("data=...encode()", INK, 30), m("headers={...}", INK, 30), m("timeout=1", INK, 30)]]
o += rows(L, 660, 1728, data, [(0, 220, ""), (240, 420, ""), (680, 640, ""), (1340, 388, "")], 88, order_of=lambda i: 3)
o.append(why("timeout이 없으면 응답하지 않는 서버를 끝없이 기다릴 수 있어요.", OR))
o.append(progress(4))
W("post", o, "이제 고객이 버튼을 누르는 대신 프로그램이 주문을 보내요. urlopen은 파이썬에 기본으로 들어 있어서 패키지를 설치하지 않아도 돼요. Request에 주소, 본문, 헤더, 메서드를 적어 urlopen에 넘겨요. 본문은 바이트로 보내야 하므로 json.dumps로 만든 문자열에 encode를 써요. 아래 표는 앞에서 쓴 curl 옵션과 같은 일을 하는 코드를 나란히 놓은 거예요. timeout은 꼭 적어요. 적지 않으면 제한 시간이 없어서 응답하지 않는 서버를 계속 기다려요. 1초는 실습에서 결과를 빨리 보려고 짧게 정한 값이에요. 주소에 적은 127.0.0.1은 내 컴퓨터를 가리키는 주소로 localhost와 같아요.", ("again", "기다렸다 다시 보내기"))

t0 = find(SO, "    try:")
o = [sec("result")] + head(EB4, "성공, 실패 응답, 응답 없음을 구별하는 코드", OR)
o.append(codebox("send_order.py", stage(SO, t0, t0 + 6), L, 200, 1200, 28, fid="c-res", hot={t0 + 1: (GR, 1), t0 + 2: (GR, 1), t0 + 3: (OR, 2), t0 + 4: (OR, 2), t0 + 5: (RED, 3), t0 + 6: (RED, 3)}))
at = lambda n: 200 + 76 + (n - t0) * lh(28)
o.append(lab(1340, at(t0 + 1), "2xx  성공", GR, 34, order=1))
o.append(lab(1340, at(t0 + 3), "4xx, 5xx  실패 응답", OR, 34, order=2))
o.append(lab(1340, at(t0 + 5), "응답 없음", RED, 34, order=3))
pt, po = ses("post"), ses("post-off")
pr = [("d", "서버가 켜져 있을 때"), pt[2], pt[3], ("d", "서버를 껐을 때"), po[2]]
o.append(term(pr, L, 640, 1728, size=28, tid="t-res", title="post_order가 반환한 값"))
o.append(lab(L, 966, f'{m("HTTPError", OR, 30)}는 {m("OSError", RED, 30)}를 상속한 오류라서 먼저 적어요.', INK, 32, order=3))
W("result", o, "주문을 한 번 보낸 결과는 세 가지예요. 2xx가 오면 with 블록에서 상태 코드와 본문을 반환해요. 4xx나 5xx가 오면 urlopen이 HTTPError를 일으키고, 이 오류에 상태 코드와 본문이 들어 있어요. 응답이 아예 없을 때는 시간 초과든 연결 거부든 모두 OSError로 잡혀요. 둘 다 OSError를 상속한 오류이기 때문이에요. 상속은 파이썬 15강에서 배웠어요. HTTPError도 OSError를 상속해서, 순서를 바꿔 적으면 400과 503까지 응답 없음으로 처리해요. 응답이 없으면 상태 코드 자리에 None을 넣고, 다음 함수에서 이 값을 확인해요. Errno 뒤의 번호는 운영체제마다 달라요.")

w0 = find(SO, "def worth_retry")
o = [sec("which")] + head(EB4, "시간이 지나면 해결될 오류만 다시 보내요", OR)
o.append(codebox("send_order.py", stage(SO, w0, w0 + 2), L, 190, 1500, 30, fid="c-wr", hot={w0 + 2: OR}))
data = [["응답 없음", "연결이 끊겼거나 서버가 꺼졌어요", ("다시", GR)], [m("503", INK, 34) + "을 비롯한 " + m("5xx", INK, 34), "서버가 바쁘거나 서버 안에서 오류가 났어요", ("다시", GR)],
        [m("408", INK, 34) + "&nbsp; " + m("429", INK, 34), "요청이 늦게 도착했거나 너무 자주 보냈어요", ("다시", GR)],
        [m("400", INK, 34) + "&nbsp; " + m("422", INK, 34), "주문 내용이나 키가 잘못됐어요", ("그만", RED)],
        [m("404", INK, 34) + "&nbsp; " + m("405", INK, 34), "주소나 메서드가 잘못됐어요", ("그만", RED)]]
o += rows(L, 460, 1728, [[a, b, f'<span style="color:{c};font-size:38px;font-weight:900">{t}</span>'] for a, b, (t, c) in data],
          [(0, 460, f"font-size:36px;font-weight:700;color:{INK}"), (480, 960, f"font-size:34px;color:{SUB}"), (1500, 228, "")], 84, order_of=lambda i: 1 if i < 3 else 2)
o.append(why("잘못된 주문은 몇 번을 보내도 결과가 같고, 서버가 처리할 요청만 늘어나요.", OR))
W("which", o, "고치지 않아도 시간이 지나면 해결될 오류인지를 기준으로 나눠요. 응답이 없거나 서버가 바쁜 문제는 잠시 뒤에 해결될 수 있어요. 4xx는 FastAPI 2강에서 요청을 보낸 쪽이 고쳐야 하는 오류라고 했어요. 상품 번호가 잘못됐다면 몇 번을 보내도 400이에요. 422는 이미 다른 주문에 쓴 키라는 뜻이라 그대로 보내면 또 422예요. 4xx 가운데 408과 429는 예외예요. 408은 서버가 요청을 기다리다 시간이 초과된 것이고, 429는 짧은 시간에 요청을 너무 많이 보냈다는 뜻이에요. 503이나 429와 함께 Retry-After 헤더로 몇 초 뒤에 다시 보내라고 알려 주는 서버도 있어요. 이 헤더가 있으면 적힌 시간만큼은 기다려야 하지만, 우리 코드는 아직 읽지 않아요. 그리고 다시 보내기는 키가 있을 때만 안전해요. 키가 없는 POST를 다시 보내면 1파트처럼 두 건이 저장될 수 있어요.")

s0 = find(SO, "def send(")
o = [sec("loop")] + head(EB4, "성공할 때까지 다시 보내되 네 번에서 멈춰요", OR)
ll = [(n, t if "\"\"\"" not in t else '    """성공할 때까지 다시 보내요. tries번까지만 보내요."""') for n, t in stage(SO, s0, find(SO, "wait = wait * 2"))]
a1, a2, a3, a4 = find(SO, "status, text = post_order"), find(SO, "if n == tries"), find(SO, "pause = random"), find(SO, "wait = wait * 2")
o.append(codebox("send_order.py", ll, L, 200, 1180, 28, fid="c-loop", hot={a1: (BL, 1), a2: (GR, 2), a2 + 1: (GR, 2), a3: (OR, 3), a3 + 2: (OR, 3), a4: (PUR, 4)}))
at = lambda n: 200 + 76 + (n - s0) * lh(28)
o.append(lab(1310, at(a1), "주문을 한 번 보내요", BL, 32, order=1))
o.append(lab(1310, at(a2) - 2, "성공했거나, 다시 보낼 오류가<br>아니거나, 네 번째면 끝내요", GR, 32, order=2))
o.append(lab(1310, at(a3) + 18, "무작위로 정한 시간만큼 쉬어요", OR, 32, order=3))
o.append(lab(1310, at(a4), "한도를 두 배로 늘려요", PUR, 32, order=4))
o.append(lab(L, 850, "key는 인자로 받아요. 네 번을 보내도 모두 같은 키예요.", INK, 38, order=4))
W("loop", o, "send는 post_order를 네 번까지 되풀이해서 호출해요. 주문을 보낸 다음에는 끝낼지부터 확인해요. 201처럼 성공했거나, 400처럼 다시 보내도 소용없는 오류이거나, 네 번째 시도였다면 return으로 끝내요. 아니면 잠시 쉬고 다음 반복으로 넘어가요. 키는 함수 안에서 만들지 않고 인자로 받아서, 네 번 모두 같은 키로 보내요. 횟수를 정하지 않으면 서버가 꺼져 있는 동안 반복이 끝나지 않아요. 네 번은 실습에서 정한 값이에요. 고객이 화면에서 기다리는 요청이면 더 줄이고, 밤에 자동으로 실행하는 프로그램이면 늘려도 돼요.")

o = [sec("grow")] + head(EB4, "1초, 2초, 4초로 늘어나는 대기 한도", OR)
o.append(codebox("send_order.py", [(s0 + 2, "    wait = 1"), (None, "    ..."), (a4, "        wait = wait * 2")], L, 200, 620, 32, fid="c-w"))
o.append(lab(800, 214, "기다리지 않고 바로 다시 보내면", INK, 40))
o.append(lab(800, 286, "서버가 바빠서 503을 보냈다면<br>다시 보낸 요청이 서버를 더 바쁘게 해요.", SUB, 34))
sc, bx, by = 210, L + 30, 650
o.append(hair(bx, by, 7 * sc + 40, "#B4B0A6", h=4))
tnow = 0
for k, w_ in enumerate((0, 1, 2, 4)):
    if w_:
        o.append(f'<div{bi("wipe", k)} style="position:absolute;left:{bx + tnow * sc:.0f}px;top:{by - 74}px;width:{w_ * sc}px;height:60px;border-radius:12px;background:{tint(OR, .16)}"></div>')
        o.append(lab(int(bx + tnow * sc), by - 66, f"{w_}초까지", OR, 32, w=w_ * sc, align="center", order=k, over=True))
    tnow += w_
    o.append(num(k + 1, int(bx + tnow * sc - 28), by - 26, BL, k or None))
    o.append(lab(int(bx + tnow * sc - 60), by + 44, f"{tnow}초", SUB, 30, w=120, align="center", order=k or None, over=True))
o.append(lab(L, 770, "파란 번호는 보낸 순서예요. 매번 한도까지 기다리면 네 번째는 7초에 보내요.", INK, 34))
o.append(lab(L, 850, f'더 여러 번 보낼 때는 {m("min(wait * 2, 30)", PUR, 32)}처럼 최대 시간도 정해요.', INK, 34, order=3))
o.append(why("서버가 오래 바쁠수록 요청 간격을 늘려서 부담을 줄여요.", OR))
W("grow", o, "503은 서버가 바빠서 요청을 처리하지 못했다는 응답이에요. 바로 다시 보내면 바쁜 서버에 요청이 더 쌓여요. 그래서 기다리는 한도를 1초, 2초, 4초처럼 두 배씩 늘려요. 금방 해결되는 문제라면 첫 1초 안에 다시 보내서 성공하고, 오래 걸리는 문제라면 요청 간격이 점점 길어져요. 두 배씩 늘리면 열 번째로 기다릴 때 한도가 512초까지 커져요. 여러 번 보낼 때는 최대 시간도 정해 두세요. 이렇게 간격을 늘리며 기다리는 방법을 영어로 exponential backoff라고 해요.")

J = OUTJ["jitter"]
o = [sec("jitter")] + head(EB4, "모두 같은 시간을 기다리면 또 한꺼번에 몰려요", OR)
gx, gs = L + 380, 184
for k, (nm, t, d, y, c) in enumerate((("same", "한도만큼 기다리면", "sleep(wait)", 210, RED), ("shaken", "무작위로 기다리면", "uniform(0, wait)", 556, GR))):
    od = None if k == 0 else 1
    o.append(lab(L, y + 20, t, c, 36, order=od))
    o.append(lab(L, y + 78, m(d, INK, 28), INK, 28, order=od))
    o.append(lab(L, y + 140, f"가장 몰린<br>0.25초에 {J[nm]['busiest']}건", c, 34, order=od))
    dots = []
    for i, one in enumerate(J[nm]["times"]):
        for tm in [0] + one:
            dots.append(f'<circle cx="{gx + tm * gs:.0f}" cy="{y + 14 + i * 13}" r="6" fill="{c if tm else GRAY}" fill-opacity="{.85 if tm else .5}"/>')
    o.append(f'<svg{bi("fade", od)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">' + "".join(dots) + "</svg>")
    o.append(hair(gx, y + 282, 7 * gs + 20, "#B4B0A6", order=od, h=3))
    for s_ in range(8):
        o.append(lab(gx + s_ * gs - 40, y + 288, f"{s_}초", GRAY, 24, w=80, align="center", order=od, over=True))
o.append(why("0초부터 한도 사이에서 무작위로 고르면 요청이 서로 다른 때에 도착해요.", OR))
W("jitter", o, "고객 20명의 앱이 같은 순간에 503을 받은 상황이에요. 가로는 시간이고, 점 하나가 요청 하나예요. 회색은 처음 보낸 요청이에요. 위쪽처럼 모두 1초, 2초, 4초를 기다리면 1초, 3초, 7초에 요청 스무 개가 다시 한꺼번에 도착해서 서버가 또 503을 보낼 수 있어요. 아래쪽처럼 random.uniform으로 0초부터 한도 사이의 시간을 무작위로 고르면 요청이 흩어져요. 이렇게 대기 시간을 무작위로 바꾸는 방법을 jitter라고 하고, 여기서 쓴 방식은 AWS가 정리한 방법 가운데 Full Jitter예요. 그림은 tools/jitter.py로 계산했어요. 결과가 계산할 때마다 달라서, 2,000번 계산했을 때 가운데 값인 9건이 나온 그림을 골랐어요.")

o = [sec("busy")] + head(EB4, "503을 두 번 받고 세 번째에 저장된 주문", OR)
bu = ses("busy", err=())
o.append(term(bu, L, 196, 1240, size=32, tid="t-bu", title="명령 터미널"))
o.append(lab(1400, ty(196, 2, 32), "503이라 다시 보내요", OR, 34))
o.append(lab(1400, ty(196, 6, 32), "저장됐어요", GR, 34, order=1))
bv = ses("busy-srv", 2, 5)
o.append(term(bv, L, 690, 1240, size=28, tid="t-bv", title="서버 터미널 (busy 2로 실행)", attrs=bi("rise", 1)))
o.append(lab(1400, 760, "두 번은 저장하지<br>않고 503을 보냈어요", INK, 34, order=1))
W("busy", o, "서버를 busy 2로 실행하면 처음 두 번은 저장하지 않고 503을 보내요. 프로그램은 한 번만 실행했지만 주문을 세 번 보냈고, 세 번째에 저장됐어요. 키는 맨 위에 한 번만 나와요. 세 번 모두 이 키로 보냈어요. 기다린 시간은 실행할 때마다 다르지만 한도는 1초, 2초로 늘어나요. 여기서는 저장하지 않고 503을 보냈지만, 저장을 마친 뒤에 503이나 500을 보내는 서버도 있을 수 있어요. 어느 쪽이든 같은 키로 보냈으니 한 건만 저장돼요. 주문 번호도 여러분 화면에서는 다를 수 있어요.")

o = [sec("stop")] + head(EB4, "400은 한 번, 응답이 없으면 네 번에서 멈춰요", OR)
bd_, of_ = ses("bad", err=()), ses("off", err=())
o.append(term(bd_, L, 196, 1728, size=28, tid="t-bad", title="상품 번호를 9로 바꿨을 때"))
o.append(term(of_, L, 460, 1728, size=26, tid="t-off", title="서버를 껐을 때", attrs=bi("rise", 1)))
o.append(lab(1240, ty(196, 2, 28), "400이라 다시 보내지 않아요", RED, 32, over=True).replace(RED, T_ERR))
o.append(lab(L, 944, "네 번 모두 실패한 주문은 잃어버리지 않게 따로 저장해 둬야 해요.", INK, 38, order=2))
W("stop", o, "같은 코드라도 오류에 따라 멈추는 때가 달라요. 9번은 없는 상품이라 400을 받은 뒤 다시 보내지 않아요. 서버를 끄면 응답이 없어서 네 번까지 보내고 끝나요. Connection refused는 그 포트에서 요청을 받는 프로그램이 없다는 뜻이에요. Errno 번호는 맥에서 61, 리눅스에서는 111처럼 운영체제마다 달라요. 기다리는 시간은 0초부터 한도 사이에서 고르므로 0.0초가 나올 때도 있어요. 지금은 결과를 화면에 출력하기만 해서, 터미널을 닫으면 어떤 주문이 실패했는지 알 수 없어요. 다음 파트에서 실패한 주문을 테이블에 저장해요.")

# ---------- part 5 ----------
EB5 = "5. 실패한 주문 모아 두기"
o = [sec("dead")] + head(EB5, "실패한 주문은 dead_letter 테이블에 저장해요", TEAL)
dt = [re.sub(PSQL, r"\2", t) for t in out("dead-table")[:-1]]
o.append(codebox("psql", [(None, t) for t in dt], L, 200, 1060, 28, fid="c-dt", sql=True))
at = lambda k: 200 + 76 + k * lh(28)
for k, (t, od) in ((2, ("다시 보낼 때 쓸 키", 1)), (3, ("보내려던 주문 내용", 1)), (4, ("실패한 이유", 1)), (5, ("보낸 횟수", 1)), (6, ("다시 보내서 성공한 시각", 1))):
    o.append(lab(1210, at(k) + 2, t, TEAL if k != 6 else GR, 28, order=od))
o.append(lab(L, 690, "키와 주문을 함께 저장해 두면 내일 다시 보내도 두 건이 되지 않아요.", INK, 38, order=2))
o.append(lab(L, 756, f'{m("resent_at", GR, 34)}이 비어 있는 행은 아직 성공하지 못한 주문이에요.', INK, 38, order=2))
o.append(why("테이블에 남겨 두면 실패한 주문이 몇 건인지 세고, 원인을 고쳐 다시 보낼 수 있어요.", TEAL))
o.append(progress(5))
W("dead", o, "네 번 보내도 실패한 주문은 테이블에 저장해 둬요. dead letter는 원래 배달하지 못한 편지를 뜻하는 말이에요. 메시지를 주고받는 다른 도구에도 dead letter queue라는 이름으로 같은 기능이 있어요. 다시 보내려면 키와 주문 내용이 필요하고, 원인을 고치려면 실패한 이유도 필요해요. 다시 보내서 성공하면 행을 지우지 않고 resent_at에 시각을 적어요. 그러면 언제 어떤 주문이 실패했다가 처리됐는지 기록이 남아요. 이 테이블은 주문을 보내는 쪽에서 관리해요. 실습에서는 같은 데이터베이스에 만들지만, 서버와 다른 데이터베이스에 두어도 돼요.", ("dead", "실패한 주문 모아 두기"))

o = [sec("upsert")] + head(EB5, "DO UPDATE는 키가 겹치면 기존 행을 고쳐요", TEAL)
up = ses("upsert")
cut = next(i for i, l in enumerate(up) if full(l).startswith("shop_demo=#") and i)
o.append(term(up[cut:cut + 8], L, 196, 1620, size=30, tid="t-up", title="psql (t-1을 두 번째로 넣기)"))
o.append(under(1, up[cut:], 3, "excluded.reason", L, 196, 30, OR))
o.append(under(2, up[cut:], 3, "dead_letter.tries + excluded.tries", L, 196, 30, T_OK))
data = [[m("excluded.reason", OR, 32), "이번에 넣으려던 값이에요. 키가 겹쳐서 저장하지 못한 행에서 가져와요"], [m("dead_letter.tries", GR, 32), "테이블에 있던 값이에요. 있던 4에 이번에 보낸 4번을 더해 8이 됐어요"]]
o += rows(L, 690, 1728, data, [(0, 470, ""), (490, 1238, f"font-size:32px;color:{INK}")], 92, order_of=lambda i: i + 1)
o.append(why("같은 주문이 또 실패해도 행은 하나만 두고, 이유와 횟수를 고쳐요.", TEAL))
W("upsert", o, "DO NOTHING은 겹치면 건너뛰지만, DO UPDATE는 기존 행을 고쳐요. 같은 주문이 어제도 실패하고 오늘도 실패했다면 행을 하나 더 만들 필요가 없어요. 이유를 새 값으로 바꾸고 보낸 횟수를 더하면 돼요. excluded는 이번에 넣으려다 키가 겹쳐서 저장하지 못한 행이에요. 기존 값은 dead_letter.tries처럼 테이블 이름을 붙여서 구별해요. DO UPDATE를 쓸 때는 괄호 안의 열을 꼭 적어야 해요. 저장하거나 고치는 일을 한 문장으로 한다고 해서 upsert라고도 해요. 화면은 이유를 503으로 한 번 넣은 다음, timed out으로 다시 넣은 결과예요. 같은 문장을 그대로 두 번 실행해도 tries는 8이 돼요. 연습한 t-1은 32쪽에서 지워요.")

SA = "src/send_all.py"
o = [sec("all")] + head(EB5, "실패한 주문은 저장해 두고 다음 주문을 보내요", TEAL)
k0, m0 = find(SA, "def keep"), find(SA, "with open")
ka = [(n, t if '"""201을' not in t else '    """201을 받지 못한 주문을 dead_letter 테이블에 남겨요."""') for n, t in stage(SA, k0, k0 + 12)]
o.append(codebox("send_all.py", stage(SA, m0, find(SA, "dead_letter에 남겼어요")), L, 196, 1240, 27, fid="c-all", hot={find(SA, "= send("): (OR, 1), find(SA, "if status != 201"): (TEAL, 2), find(SA, "keep(row"): (TEAL, 2)}))
at = lambda n: 196 + 76 + (n - m0) * lh(27)
o.append(lab(1370, at(find(SA, "json.load")), "주문과 키를 함께<br>적어 둔 파일", INK, 32))
o.append(lab(1370, at(find(SA, "= send(")) - 20, "네 번까지 보내기", OR, 32, order=1))
o.append(lab(1370, at(find(SA, "if status != 201")) + 4, "201이 아니면<br>이유와 함께 저장", TEAL, 32, order=2))
oj = open(os.path.join(HERE, "..", "start", "orders.json"), encoding="utf-8").read().strip().split("\n")
o.append(codebox("orders.json", [(None, t) for t in oj], L, 720, 1240, 27, fid="c-oj", hot={}, sql=False))
o.append(pen_box(3, int(cx(L, "  ", 27)) - 6, 720 + 76 + lh(27) + 2, int(tw('{"key": "k1-0001"', 27)) + 14, 3 * lh(27) - 4, PUR))
o.append(lab(1370, 836, "키는 주문을 받을 때<br>만들어 뒀어요", PUR, 32, order=3))
W("all", o, "파일에 모아 둔 주문 세 개를 차례로 보내는 프로그램이에요. 주문 하나가 실패해도 멈추지 않고, dead_letter에 저장한 뒤 다음 주문으로 넘어가요. keep 함수에는 앞 장에서 본 INSERT가 들어 있어요. orders.json에는 주문과 키가 함께 적혀 있어요. 주문을 받은 순간에 만들어 둔 키예요. 그래서 프로그램이 중간에 꺼져 처음부터 다시 실행해도 이미 저장된 주문은 늘지 않아요. 여기서 uuid를 새로 만들면 다시 실행할 때마다 주문이 늘어나요. 둘째 주문의 상품 번호는 일부러 없는 번호인 9로 적어 뒀어요.")

o = [sec("allrun")] + head(EB5, "실패한 두 건 가운데 하나는 이미 저장돼 있어요", TEAL)
ar = ses("all", err=())
o.append(term(ar, L, 190, 900, size=25, tid="t-ar", title="명령 터미널 (서버는 slow 4)"))
hd, bd = dbrows("all-db", 0)
o.append(lab(1040, 184, "dead_letter", TEAL, 34, order=1))
o.append(table(1040, 246, 784, ["idem_key", "reason", "tries"], [[r[1], r[3].replace("답을 못 받았어요: ", "").split(" {")[0], r[4]] for r in bd], (30, 280, 620), size=30, row_h=76, tid="tb-d", hot={0: OR, 1: RED}, attrs=bi("rise", 1)))
hd, bd = dbrows("all-db", 1)
o.append(lab(1040, 492, "shop_order", GR, 34, order=2))
o.append(table(1040, 554, 784, hd, bd, (30, 170, 380, 540), size=30, row_h=76, tid="tb-o", hot={0: OR}, attrs=bi("rise", 2)))
o.append(lab(1040, 812, "k1-0001은 네 번 모두 응답이 없었지만<br>첫 번째 요청에서 이미 저장됐어요.", INK, 32, order=2))
o.append(lab(L, 884, f'실행하기 전에 psql에서 연습한 행을 지워요.<br>{m("TRUNCATE shop_order, dead_letter RESTART IDENTITY;", PUR, 28)}', SUB, 32))
W("allrun", o, "실행하기 전에 psql에서 TRUNCATE shop_order, dead_letter RESTART IDENTITY;로 테이블 두 개를 비워요. 비우지 않으면 30쪽에서 넣은 t-1이 남아서 뒤의 번호가 화면과 달라요. 서버를 slow 4로 실행해서 처음 네 번은 응답이 늦어지게 했어요. 첫째 주문은 네 번 모두 시간 초과로 실패했고, 둘째 주문은 400을 받아 다시 보내지 않았고, 셋째 주문은 저장됐어요. dead_letter에는 이유가 다른 두 행이 있어요. 그런데 shop_order를 조회하면 k1-0001이 이미 있어요. 보내는 쪽에는 실패로 기록됐지만 서버는 첫 번째 요청에서 저장을 마쳤어요. 이 주문을 새 키로 다시 보내면 두 건이 돼요. 셋째 주문이 5번인 이유는 첫째 주문을 네 번 넣을 때 번호를 네 개 썼기 때문이에요. 오른쪽 표의 이유는 짧게 줄여 적었어요.")

o = [sec("sort")] + head(EB5, "같은 키로 보낼 주문과 새 키로 보낼 주문", TEAL)
for k, (x, c, t, why_, act, key_) in enumerate(((L, OR, "응답 없음, 503", "저장됐는지 알 수 없어요", "내용은 맞으니 그대로 보내요", "같은 키"), (L + 900, RED, "400, 422", "이 내용은 저장되지 않았어요", "400은 내용을 고치고, 422는 키만 바꿔요", "새 키"))):
    od = k + 1 if k else None
    o.append(lab(x, 214, t, c, 48, order=od))
    o.append(lab(x, 306, why_, INK, 38, order=od))
    o.append(lab(x, 366, act, INK, 38, order=od))
    o.append(p(f"position:absolute;left:{x}px;top:460px;width:828px;height:170px;border-radius:18px;background:{tint(c, .10)};font-size:84px;font-weight:900;line-height:170px;text-align:center;color:{c}", key_, bi("rise", od)))
    rect(f"key{k}", x, 460, 828, 170)
o.append(lab(L, 700, "내용을 고치면 처음 것과 다른 주문이니 키도 새로 만들어요.", INK, 38, order=2))
o.append(lab(L, 766, "응답이 없던 주문은 키를 바꾸지 않아요. 이미 저장됐다면 한 건이 더 생겨요.", INK, 38, order=2))
o.append(lab(L, 860, f'어느 쪽인지는 {m("reason", TEAL, 34)} 열에 저장한 이유를 보고 정해요.', SUB, 34, order=2))
W("sort", o, "응답이 없었던 주문은 내용에 문제가 없으니, 서버가 정상으로 돌아온 뒤 그대로 다시 보내면 돼요. 이미 저장됐을 수도 있으니 꼭 같은 키로 보내요. 400을 받은 주문은 서버가 내용을 확인하고 거절한 것이라 저장되지 않았어요. 그대로 보내면 또 400이니 내용을 고쳐야 해요. 고친 주문은 처음 것과 다른 주문이므로 새 키를 붙여요. 422는 이미 다른 주문에 쓴 키라는 뜻이라 상품과 수량은 그대로 두고 키만 새로 만들어요. 멱등 키 초안도 같은 키를 다른 내용에 다시 쓰지 말라고 해요. 반대로 응답이 없던 주문을 새 키로 보내면 두 건이 저장될 수 있어요.")

o = [sec("resend")] + head(EB5, "그대로 다시 보내니 하나는 201, 하나는 또 400이에요", TEAL)
RS = "src/resend.py"
q0 = find(RS, "for no, key, body")
o.append(codebox("resend.py", stage(RS, q0, find(RS, "SET resent_at")), L, 190, 1500, 26, fid="c-rs", hot={find(RS, "= send("): (OR, 1), find(RS, "SET resent_at"): (GR, 2)}))
r1_ = ses("resend1", err=())
o.append(lab(1620, 190 + 76 + 2 * lh(26) - 22, "저장한 키로<br>보내기", OR, 32, order=1))
o.append(lab(1620, 190 + 76 + 5 * lh(26) - 22, "성공하면<br>시각 저장", GR, 32, order=2))
o.append(term(r1_, L, 552, 1300, size=28, tid="t-rs", title="명령 터미널 (서버를 옵션 없이 실행)", attrs=bi("rise", 1)))
o.append(under(1, r1_, 2, '"id": 1', L, 552, 28, T_OK))
o.append(lab(1430, 672, "처음 저장한<br>1번 주문이에요", GR, 32, order=1))
o.append(lab(1430, 772, "내용을 안 고쳐서<br>또 400이에요", RED, 32, order=2))
o.append(lab(L, 890, "네 번 모두 응답이 없던 주문이 201을 받았고, 저장된 주문은 늘지 않았어요.", INK, 38, order=2))
W("resend", o, "resend.py는 resent_at이 비어 있는 행을 조회해서, 저장해 둔 키로 다시 보내요. 첫째 주문은 201과 1번을 받아요. 새로 저장한 주문이 아니라 첫 번째 요청에서 저장한 주문이에요. 201을 받았으니 resent_at에 시각을 적어요. 둘째 주문은 상품 번호가 여전히 9번이라 또 400이에요. 이때는 else 블록에서 이유와 횟수를 고쳐요. 화면에는 보이지 않는 else 블록까지 포함한 전체 코드는 시작 파일에 있어요.")

o = [sec("fix")] + head(EB5, "상품을 고치고 새 키로 보내니 세 건이 모두 저장됐어요", TEAL)
fx = ses("fix", 0, 3)
o.append(term(fx, L, 190, 1340, size=28, tid="t-fx", title="psql"))
o.append(under(1, fx, 1, "idem_key = 'k1-0002-2'", L, 190, 28, OR))
o.append(lab(1480, 250, "9번 상품을<br>4번 가위로", INK, 34))
o.append(lab(1480, 360, "키도 새로 적기", OR, 34, order=1))
r2_ = ses("resend2", err=())
o.append(term(r2_, L, 440, 900, size=26, tid="t-r2x", title="명령 터미널", attrs=bi("rise", 2)))
hd, bd = dbrows("final-db")
o.append(table(1040, 440, 784, hd, bd, (30, 170, 380, 520), size=30, row_h=76, tid="tb-fin", hot={0: GR, 1: GR, 2: GR}, attrs=bi("rise", 3)))
o.append(lab(L, 800, "주문 세 개가 빠지거나 겹치지 않고 한 행씩 저장됐어요.", INK, 40, order=3))
o.append(lab(L, 870, "한 번 더 실행하면 다시 보낼 주문이 없다고 나와요.", INK, 40, order=3))
W("fix", o, "psql에서 둘째 주문의 상품을 4번으로 고치고 키도 새로 적어요. 실제 업무에서는 고객에게 어떤 상품을 주문하려던 것인지 확인한 뒤에 고쳐야 해요. resend.py를 다시 실행하면 둘째 주문만 보내요. 첫째 주문은 resent_at에 시각이 있어서 조회되지 않아요. shop_order에는 주문 세 개가 한 행씩 있어요. 한 번 더 실행하면 보낼 주문이 없다고 나와요. 번호가 1, 5, 7로 건너뛴 이유는 11쪽에서 본 것처럼 저장하지 못한 INSERT도 번호를 쓰기 때문이에요.")

# ---------- part 6 ----------
EB6 = "6. 실제 서비스에서 쓸 때"
o = [sec("real")] + head(EB6, "결제 서비스도 같은 헤더로 중복을 막아요", SUB)
o += [lab(L + 420, 200, "우리 서버", PUR, 32), lab(L + 1010, 200, "Stripe 결제 API (v1)", BL, 32)]
data = [["키를 만드는 쪽", "요청을 보내는 쪽", "요청을 보내는 쪽. UUID를 권해요"],
        ["같은 키, 다른 내용", "422", "오류로 응답해요"],
        ["다시 온 요청의 응답", "처음과 같은 주문 번호", "저장해 둔 처음 응답. 500이었으면 500"],
        ["키 보관 기간", "주문이 있는 동안 계속", "적어도 24시간이 지난 뒤에 지워요"],
        ["저장하는 곳", "주문 테이블의 키 열", "키와 처음 응답을 따로 저장해요"]]
o += rows(L, 250, 1728, data, [(0, 400, f"font-size:34px;font-weight:700;color:{INK}"), (420, 570, f"font-size:32px;color:{INK}"), (1010, 718, f"font-size:32px;color:{INK}")], 104, order_of=lambda i: None)
o.append(lab(L, 810, "키를 지운 뒤에 같은 키가 오면 새 요청으로 처리돼요.", INK, 38))
o.append(lab(L, 876, "키 보관 기간은 다시 보낼 수 있는 기간보다 길게 정하고, 문서에 적어 둬요.", INK, 38))
o.append(progress(6))
W("real", o, "결제 서비스 Stripe도 POST 요청에 Idempotency-Key 헤더를 받아요. 우리와 다른 점은 저장하는 방식이에요. 우리는 주문 테이블에 키 열을 하나 두었지만, Stripe는 처음 응답의 상태 코드와 본문을 저장해 뒀다가 그대로 다시 보내요. 처음 응답이 500이었으면 다시 보낸 요청에도 500이 와요. 키는 적어도 24시간이 지난 뒤에 지우고, 지운 키가 다시 오면 새 요청으로 처리해요. 그래서 dead_letter에 있는 주문을 일주일 뒤에 다시 보내려면, 상대 서비스가 키를 얼마나 보관하는지부터 확인해야 해요. 같은 키로 온 앞 요청을 아직 처리하는 중이라면 초안은 409를 보내라고 권해요. 우리 서버는 12쪽에서 본 것처럼 기다렸다가 같은 주문 번호로 응답해요. Stripe API 문서와 IETF 초안 9판은 2026년 12월 23일에 확인했어요.", ("real", "실제 서비스에서 쓸 때"))

o = [sec("limit")] + head(EB6, "ON CONFLICT로 막지 못하는 중복", SUB)
o.append(slab(L, 260, 460, 190, "주문 저장", "같은 키는 한 행", GR, "l-1"))
o.append(slab(730, 260, 460, 190, "결제 요청하기", "다시 오면 또 요청해요", RED, "l-2"))
o.append(slab(1364, 260, 460, 190, "문자 보내기", "다시 오면 또 보내요", RED, "l-3"))
o.append(arr(570, 355, 714, 355, GRAY))
o.append(arr(1204, 355, 1348, 355, GRAY))
o.append(lab(L, 520, "다시 온 주문이면 결제와 문자는 건너뛰어야 해요.", INK, 40, order=1))
o.append(lab(L, 590, "하지만 저장한 직후 서버가 꺼지면, 주문이 다시 와도 문자는 가지 않아요.", INK, 36, order=1))
data = [["상대도 키를 받을 때", "결제나 문자를 요청하면서 우리 키를 함께 보내요"], ["보낼 일을 저장해 두기", "주문과 함께 테이블에 저장하고, 다른 프로그램이 조회해서 보내요"]]
o += rows(L, 690, 1728, data, [(0, 500, f"font-size:36px;font-weight:700;color:{TEAL}"), (520, 1208, f"font-size:34px;color:{INK}")], 96, order_of=lambda i: 2)
W("limit", o, "ON CONFLICT는 테이블에 같은 주문이 두 번 저장되는 일을 막아요. 카드 결제를 요청하거나 문자를 보내는 일은 데이터베이스 밖에서 일어나므로 막지 못해요. 다시 온 주문이면 문자를 건너뛰게 만들 수도 있어요. 하지만 주문을 저장하고 문자를 보내기 직전에 서버가 꺼지면 고객은 문자를 받지 못해요. 결제나 문자가 겹치거나 빠지지 않게 하는 방법은 두 가지예요. 상대 서비스도 멱등 키를 받는다면 우리 키를 함께 보내요. 받지 않는다면 보낼 문자를 주문과 같은 트랜잭션으로 테이블에 저장하고, 다른 프로그램이 dead_letter처럼 조회해서 보내게 해요. 이 프로그램을 만드는 방법은 여기서 다루지 않아요.")

EB7 = "정리"
o = [sec("trouble")] + head(EB7, "메시지로 찾는 원인과 해결 방법", RED)
tr = [("null value in column \"idem_key\"", "save.py가 예전 코드예요", "고친 뒤 서버를 껐다 켜요"),
      ("no unique ... matching the ON CONFLICT", "괄호의 열에 UNIQUE가 없어요", "ADD COLUMN ... UNIQUE"),
      ("키를 붙였는데 두 건이에요", "보낼 때마다 키를 새로 만들어요", "반복문 앞에서 한 번만 만들어요"),
      ("Connection refused", "서버가 꺼졌어요", "서버를 다시 켜요"),
      ("Address already in use", "다른 서버가 8000번을 써요", "먼저 켠 터미널에서 Ctrl+C"),
      ("창 2의 INSERT가 멈춰 있어요", "창 1이 COMMIT하지 않았어요", "창 1에서 COMMIT 실행")]
o += [lab(L, 212, "증상", GRAY, 26), lab(L + 770, 212, "원인", GRAY, 26), lab(L + 1260, 212, "해결", GRAY, 26)]
data = [[(f'<span style="font-size:32px;font-weight:700;color:{INK}">{e(q_)}</span>' if ord(q_[0]) > 0x1100 else m(q_, RED, 28)), e(a_), e(c_)] for q_, a_, c_ in tr]
o += rows(L, 260, 1728, data, [(0, 760, ""), (770, 480, f"font-size:30px;color:{SUB}"), (1260, 468, f"font-size:30px;font-weight:700;color:{INK}")], 112, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 100), kind="rise")
W("trouble", o, "첫째 줄의 메시지는 서버 터미널에 나오고, curl에는 500과 함께 저장하다가 오류가 났다는 메시지만 보여요. 서버는 시작할 때 save.py를 읽으니 파일을 고친 뒤에는 껐다 켜야 해요. 셋째 줄은 오류 메시지가 없어요. 서버 터미널에 서로 다른 주문 번호가 두 번 나왔다면 키를 어디에서 만드는지 확인해요. 다섯째 줄의 메시지는 Windows에서는 나오지 않고 서버가 그대로 켜져요. 주문을 보내도 새 서버 터미널에 아무것도 나오지 않으면, 먼저 켠 서버를 찾아 종료해요. 마지막 줄은 오류가 아니라 창 1이 끝나기를 기다리는 상태예요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:72px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
groups = [("한 번만 저장", GR, [("ON CONFLICT (열)", "UNIQUE를 건 열이 겹치면"), ("DO NOTHING", "저장하지 않고 0행"), ("DO UPDATE SET ...", "기존 행을 고쳐요"), ("excluded.열", "넣으려던 값")]),
          ("키 붙이기", PUR, [("Idempotency-Key", "주문 하나에 키 하나"), ("uuid.uuid4()", "겹치지 않는 키 만들기"), ("422", "같은 키, 다른 내용"), ("같은 키로 다시", "응답이 없었을 때")]),
          ("다시 보내기", OR, [("timeout=1", "응답을 기다리는 한도"), ("5xx 408 429 응답 없음", "다시 보내 볼 오류"), ("random.uniform(0, wait)", "무작위로 기다리기"), ("dead_letter", "실패한 주문을 저장하는 테이블")])]
for i, (t, c, rr) in enumerate(groups):
    x = L + i * 600
    if i:
        o.append(hair(x - 32, 190, 2, h=590))
    o.append(lab(x, 186, e(t), c, 40))
    for j, (k, d) in enumerate(rr):
        o.append(lab(x, 268 + j * 130, e(k), INK, 30, mono=True))
        o.append(lab(x, 314 + j * 130, e(d), SUB, 28))
o.append(hair(L, 816, 1728))
o.append(lab(L, 846, "응답이 없어도 주문은 이미 저장됐을 수 있어요.", INK, 38))
o.append(lab(L, 912, "다시 보내는 코드를 쓰기 전에, 서버가 같은 요청을 한 번만 저장하는지 확인해요.", INK, 38))
W("cheatsheet", o, "왼쪽은 주문을 받는 서버, 오른쪽은 주문을 보내는 프로그램, 가운데는 둘이 함께 지키는 키 규칙이에요. 서버가 키를 확인하지 않으면 다시 보낸 주문이 두 건이 되고, 보내는 쪽이 키를 바꿔도 마찬가지예요. 결제나 예약처럼 데이터를 저장하는 POST를 만들 때도 같은 방법을 써요.")

# ---------- toc (page numbers from ORDER) ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [(BL, "응답이 오지 않은 주문", "저장됐는데 응답이 없어서 다시 보낸 주문이 두 건", "story", "lost"),
         (GR, "ON CONFLICT", "키가 겹치면 건너뛰는 INSERT, RETURNING, 창 두 개로 동시에 넣기", "dup", "target"),
         (PUR, "멱등 키", "세 번 보내도 한 건, 같은 키에 다른 내용, 열 번을 동시에 보내기", "key", "newkey"),
         (OR, "기다렸다 다시 보내기", "다시 보낼 오류 고르기, 두 배씩 늘리며 무작위로 기다리기, 네 번에서 멈추기", "post", "stop"),
         (TEAL, "실패한 주문 모아 두기", "dead_letter 테이블, 같은 키로 보낼 주문과 새 키로 보낼 주문", "dead", "fix"),
         (SUB, "실제 서비스에서 쓸 때", "결제 서비스의 멱등 키, 이 방법으로 막지 못하는 중복", "real", "limit")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts, 1):
    y = 186 + (i - 1) * 122
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 16, str(i), c, 62, weight=900))
    t.append(lab(L + 130, y + 16, h_, INK, 36))
    t.append(lab(L + 130, y + 68, e(s_), SUB, 28))
    t.append(lab(L + 1428, y + 38, f"{page[a]}~{page[b]}쪽", GRAY, 32, w=300, align="right"))
t.append(hair(L, 186 + 6 * 122, 1728))
t.append(lab(L, 944, f"{page['ready']}쪽에서 폴더와 터미널을 준비해요. {page['trouble']}쪽은 오류 해결 표, {page['cheatsheet']}쪽은 한 장 요약이에요.", INK, 32))
RECTS.clear()
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('1파트에서 주문이 두 건이 되는 상황을 먼저 만들어요. 2파트에서는 서버 없이 psql에서 SQL만 연습하고, 3파트에서 그 SQL을 서버에 넣어 키로 중복을 막아요. 4파트는 주문을 다시 보내는 프로그램이에요. 서버가 중복을 막지 못하면 다시 보낼 때마다 주문이 늘어날 수 있어서 3파트를 먼저 해요. 5파트에서는 그래도 실패한 주문을 모아 고쳐 보내고, 6파트에서는 실제 결제 서비스와 비교해요. 시간이 부족하면 2파트의 번호가 비는 장과 6파트는 따로 읽어도 돼요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T09:00:00Z"}, "lists": "css", "title": "재시도와 중복 방지", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
