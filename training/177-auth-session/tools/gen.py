"""Generates every slide of 177 "로그인과 권한" and slides/deck.json.

Story: a tiny Node server believes the name in the address, then the name in a cookie, then a signed cookie. Each time the learner
changes one letter and becomes someone else, until the signature stops it. Then the signed-in customer a still opens customer b's
order, because nobody asked whose order it is. The server learns to ask. Code comes from start/ and tools/stages/, terminal text from
tools/out/*.txt written by tools/demo.mjs, browser results from tools/out/browser.json written by tools/browser.mjs.

Layout rules (tools/DESIGN.md): one focal object per slide, labels on the picture, hairline rows instead of cards,
terminals sized to their lines. Highlights come from tools/highlight.py.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, time, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403,E402

STAGES = {}
for d in sorted(os.listdir(os.path.join(HERE, "stages"))):
    if os.path.isdir(os.path.join(HERE, "stages", d)):
        for f in os.listdir(os.path.join(HERE, "stages", d)):
            with open(os.path.join(HERE, "stages", d, f), encoding="utf-8") as fh:
                STAGES[f"{d}/{f}"] = fh.read().rstrip("\n")
for f in os.listdir(os.path.join(HERE, "..", "start")):
    if f.endswith((".mjs", ".html")):
        with open(os.path.join(HERE, "..", "start", f), encoding="utf-8") as fh:
            STAGES[f"start/{f}"] = fh.read().rstrip("\n")
with open(os.path.join(HERE, "out", "browser.json"), encoding="utf-8") as fh:
    BROWSER = json.load(fh)
pen_box = box
PROMPT = "login-lab"
URL = "http://localhost:4100"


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


PARTS = [("주소", BL), ("쿠키", OR), ("서명", PUR), ("권한", TEAL), ("설정", GR), ("실제 앱", SUB)]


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


KW = r"\b(?:const|return|if|import|from|export|function|new|async|await|null|true|false|throw|for|of|typeof)\b"
JSTOK = re.compile(r'(?P<c>//.*$)|(?P<s>"[^"]*"|`[^`]*`)|(?P<k>' + KW + r')|(?P<n>\b\d+\b)')
JSCOL = {"c": GRAY, "s": GR, "k": PUR, "n": OR}


def jshtml(t):
    """One line of JavaScript with quiet colors: strings, keywords, numbers, comments."""
    o, i = [], 0
    for k in JSTOK.finditer(t):
        o.append(e(t[i:k.start()]))
        o.append(f'<span style="color:{JSCOL[k.lastgroup]}">{e(k[0])}</span>')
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
        o.append(p("position:relative;" + st, band + f'<span style="position:relative;display:inline-block;width:76px;padding-right:24px;text-align:right;color:#B4B0A6;font-size:{size - 6}px">{n or ""}</span><span style="position:relative">{jshtml(t) or "&#160;"}</span>'))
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


RUN = "출력은 tools/demo.mjs로 실제로 실행한 결과예요."
A_ORDERS, B_ORDERS = out("query")[1], out("query")[3]


def win(left, top, w, h, url, inner, wid="win", attrs="", hot=None):
    """A browser window: address bar on top, `inner` placed inside. hot: a word of the address drawn in red."""
    rect(wid, left, top, w, h)
    u = e(url).replace(e(hot), f'<span style="color:{RED}">{e(hot)}</span>') if hot else e(url)
    return (f'<div id="{wid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{CARD};border-radius:18px;box-shadow:{SH_HERO};overflow:hidden">'
            f'<div style="height:76px;background:#ECEAE3;display:flex;flex-direction:row;align-items:center;gap:12px;padding:0 24px">'
            + "".join(f'<div style="width:16px;height:16px;border-radius:8px;background:{c}"></div>' for c in ("#F28B82", "#F2C46D", "#7FD18B"))
            + p(f"margin:0 0 0 16px;flex:1;height:48px;border-radius:24px;background:{CARD};padding:0 24px;font-family:{MONO};font-size:26px;font-weight:700;line-height:48px;color:{INK};white-space:nowrap", u)
            + f'</div><div style="padding:28px 32px">{inner}</div></div>')


def page_json(line, color=INK, size=26):
    """The JSON as the browser shows it, one order per line."""
    return "".join(p(f"font-family:{MONO};font-size:{size}px;line-height:1.7;color:{color};white-space:pre", e(x)) for x in line.replace("},{", "},\n{").split("\n"))


def console(left, top, w, lines, cid, title, attrs="", size=30):
    """A light DevTools console: > input, < output."""
    h = 60 + 24 + len(lines) * lh(size) + 24
    rect(cid, left, top, w, h, 100 + max(tw(t, size) for _, t in lines))
    o = [f'<div id="{cid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{CARD};border-radius:18px;box-shadow:{SH_HERO};overflow:hidden">'
         f'<div style="height:60px;background:#ECEAE3;display:flex;align-items:center;padding:0 28px">{p(f"font-size:24px;font-weight:700;color:{INK};white-space:nowrap", e(title))}</div><div style="padding:24px 28px;font-family:{MONO}">']
    for k, t in lines:
        o.append(p(f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;font-weight:700;white-space:pre;color:{INK if k == '>' else GR}", f'<span style="color:#B4B0A6">{e(k)}</span> {e(t)}'))
    o.append("</div></div>")
    return "".join(o)


def slab(x, y, w, h, title, sub, color, sid, order=None, fill=False):
    """A plain block of a flow picture."""
    rect(sid, x, y, w, h)
    bg = color if fill else tint(color, .10)
    return (f'<div id="{sid}"{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{bg};border-radius:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">'
            + p(f"font-size:38px;font-weight:900;line-height:1.3;color:{'#FFFFFF' if fill else color};white-space:nowrap", title)
            + (p(f"font-size:28px;line-height:1.4;color:{'#FFFFFF' if fill else INK};text-align:center;white-space:nowrap", sub) if sub else "") + '</div>')


def arr(x1, y1, x2, y2, color, order=None, width=6):
    return path_svg(f"M{x1},{y1} L{x2},{y2}", color, order, width)


def short(token, n=8):
    """A token with its signature cut for the slide."""
    a = token.split(".")
    return ".".join(a[:2] + [a[2][:n] + "…"]) if len(a) == 3 else token


def cookie_of(name, i=0):
    return re.findall(r"session=([^\s;\"]+)", "\n".join(out(name)))[i]


def body(name, i):
    return json.loads([t for t in out(name) if t.startswith(("{", "["))][i])


def error(name, i):
    return body(name, i)["error"]


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">Next.js 20강</p>',
       f'<h1{SLAM(1)} style="font-size:120px;font-weight:900;line-height:1.15;color:#F6F5F1">로그인과<br>권한</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">누구인지 확인하고<br>남의 주문은 서버에서 막아요</p>']
op, ow = ses("open"), ses("owner")
cov.append(term([op[4], op[5]], 800, 300, 1024, size=28, tid="cov-1", title="a로 로그인하고 2번을 열면", extra="background:#262D3A"))
cov.append(term([op[4], ("e", ow[4][1])], 800, 540, 1024, size=28, tid="cov-2", title="서버에서 주인을 확인한 뒤", extra="background:#262D3A"))
cov.append(shine(2, "cov-2"))
RECTS.clear()
W("cover", cov, "로그인을 붙여도 남의 주문은 저절로 막히지 않아요. 손님 a로 로그인한 채 주소의 번호만 2로 바꾸면 손님 b의 주문이 나와요. 로그인은 누구인지만 알려 줄 뿐이고, 이 주문을 봐도 되는지는 따로 물어야 해요. 오늘은 Node만으로 작은 서버를 만들어서 뚫어 보고 막아 봐요. 위 화면이 막기 전, 아래 화면이 막은 뒤예요.", ("intro", "들어가기"))
ORDER.append("toc")

o = [sec("prep")] + head("들어가기", "새 폴더 login-lab에 시작 파일을 받아 넣어요", BL)
o.append(term([("$", "~", "mkdir -p ~/practice/login-lab"), ("$", "~", "cd ~/practice/login-lab"), ("$", PROMPT, "node -v"), ("o", "v26.14.0")], L, 206, 800, size=32, tid="t-prep", title="터미널"))
o.append(lab(960, 226, "Node.js 20.6부터 돼요", INK, 38))
o.append(lab(960, 288, "시작 파일은 해설 1단계에서 받아요.<br>npm으로 따로 까는 것은 없어요.", SUB, 32))
o.append(lab(960, 408, "19강의 next-cafe 폴더는 건드리지 않아요.", SUB, 32))
data = [[m("server.mjs", BL, 32), "요청을 받아 답을 보내요", "2, 4파트에서 고쳐요"],
        [m("auth.mjs", PUR, 32), "요청한 사람이 누구인지 알아내요", "2, 3, 5파트에서 고쳐요"],
        [m("index.html", OR, 32), "로그인 폼이에요", "받은 그대로 써요"],
        [m(".env", RED, 32), "비밀 키를 적어 둬요", "3파트에서 만들어요"],
        [m("password.mjs  add-user.mjs", GR, 32), "비밀번호를 바꿔 저장해요", "5파트에서 써요"]]
o += rows(L, 530, 1728, data, [(0, 560, ""), (580, 640, f"font-size:32px;font-weight:700;color:{INK}"), (1240, 488, f"font-size:28px;color:{SUB}")], 84)
W("prep", o, "새 폴더를 만들고 해설 1단계의 시작 파일을 받아 넣어요. .env만 우리가 만들어요. 19강에서 만든 next-cafe는 다음 강의에서 그대로 쓰니까 건드리지 않아요. 설치하는 것은 없어요. 확장자가 mjs인 까닭은 package.json이 없어도 import를 쓸 수 있어서예요. server.mjs는 요청을 받는 파일이고, auth.mjs는 요청한 사람이 누구인지 알아내는 파일이에요. 오늘은 거의 auth.mjs만 바꿔 가며 뚫고 막아요.")

# ---------- part 1 ----------
EB1 = "1. 주소에 적힌 이름"
o = [sec("two")] + head(EB1, "로그인은 누구인지, 권한은 해도 되는지를 물어요", BL)
o.append(slab(L, 330, 330, 220, "a의 요청", m("GET /orders/2", INK, 28), GRAY, "s-req"))
o.append(arr(440, 440, 540, 440, GRAY))
o.append(slab(560, 290, 400, 300, "로그인", "누구예요?", BL, "s-g1"))
o.append(arr(974, 440, 1074, 440, GRAY, 1))
o.append(slab(1094, 290, 400, 300, "권한", "2번 주문을 봐도 되나요?", TEAL, "s-g2", order=1))
o.append(arr(1508, 440, 1598, 440, GRAY, 2))
o.append(slab(1618, 330, 206, 220, "답", "200", GR, "s-ok", order=2))
o.append(arr(760, 604, 760, 690, RED))
o.append(lab(560, 706, "401", RED, 56, w=400, align="center", mono=True))
o.append(lab(560, 786, "누구인지 몰라요", INK, 32, w=400, align="center"))
o.append(arr(1294, 604, 1294, 690, RED, 1))
o.append(lab(1094, 706, "403 또는 404", RED, 56, w=400, align="center", order=1, over=True))
o.append(lab(1094, 786, "누구인지는 알지만 안 돼요", INK, 32, w=400, align="center", order=1))
o.append(caption("로그인만 확인하는 서버는 둘째 문이 없는 서버예요.", 916, order=2))
o.append(progress(1))
W("two", o, "요청 하나가 답을 받기까지 문이 두 개 있어요. 첫째 문은 로그인이에요. 누구인지 확인해요. 영어로는 authentication이라고 해요. 둘째 문은 권한이에요. 누구인지 안 다음에 이 일을 해도 되는 사람인지 확인해요. 영어로는 authorization이에요. 첫째 문에서 막히면 401, 둘째 문에서 막히면 403이나 404를 보내요. 14강에서 배운 상태 코드에 401과 403이 더해졌어요. 이번 강의는 첫째 문을 튼튼하게 만든 다음, 둘째 문이 없으면 무슨 일이 생기는지 봐요.", ("addr", "주소에 적힌 이름"))

o = [sec("server")] + head(EB1, "요청이 올 때마다 이 함수가 한 번 불려요", BL)
SV = "start/server.mjs"
a = find(SV, "const server")
u_ = find(SV, "getUser(req)")
b_ = len(STAGES[SV].split("\n"))
sl = stage(SV, a, a + 2) + [(None, ""), (None, "  // 첫 화면, 로그인, 로그아웃은 2파트에서 봐요"), (None, "")] + stage(SV, u_, b_)
row = {n: i for i, (n, _) in enumerate(sl) if n}
o.append(codebox("server.mjs", sl, L, 206, 1330, 26, fid="c-srv", hot={a + 1: (BL, 1), a + 2: (BL, 1), u_: (PUR, 2), find(SV, "filter("): (GR, 3)}))
at = lambda t: 206 + 76 + row[find(SV, t)] * lh(26)
o.append(lab(1470, at("const path") - 2, "GET /my-orders처럼<br>한 줄로 만들어요", BL, 30, order=1))
o.append(lab(1470, at("getUser(req)") - 4, "누구인지 물어요", PUR, 30, order=2))
o.append(lab(1470, at("filter(") - 24, "그 사람의 주문만<br>골라 보내요", GR, 30, order=3))
o.append(lab(1470, at("server.listen") - 24, "내 컴퓨터에서만<br>열려요", SUB, 30))
o.append(lab(L, 968, f'주문은 배열 세 개예요. 1번과 3번은 {m("a", BL, 34)}, 2번은 {m("b", OR, 34)}의 주문이에요.', INK, 36))
W("server", o, "Node에 들어 있는 node:http로 만든 서버예요. 요청이 올 때마다 createServer에 넘긴 함수가 한 번 불려요. 메서드와 주소를 이어 GET /my-orders 같은 글자를 만들고, if로 어디로 온 요청인지 골라요. 14강에서는 route.ts 파일 이름과 GET 함수 이름이 하던 일이에요. getUser는 누구인지 알려 주는 함수이고 auth.mjs에 있어요. 주문은 데이터베이스 없이 배열로 두었어요. 실행은 node --watch server.mjs로 해요. --watch를 붙이면 파일을 저장할 때마다 다시 켜져요. ")

qa = find("start/auth.mjs", "function getUser")
o = [sec("query")] + head(EB1, "주소의 이름만 바꿔도 b의 주문이 나와요", BL)
o.append(codebox("auth.mjs", stage("start/auth.mjs", qa, qa + 3), L, 196, 1230, 32, fid="c-q", hot={qa + 1: RED, qa + 2: RED}))
o.append(lab(1380, 300, "주소에 적힌 이름을<br>그대로 믿어요", RED, 38))
q = ses("query")
o.append(term(q, L, 540, 1728, size=26, tid="t-q", title="터미널"))
o.append(under(1, q, 2, "user=b", L, 540, 26, T_ERR))
o.append(under(1, q, 3, '"userId":"b"', L, 540, 26, T_ERR))
o.append(lab(L, 830, "로그인도 비밀번호도 없이 b의 주문을 봤어요.", INK, 40, order=1))
W("query", o, "가장 간단한 getUser예요. 주소의 물음표 뒤에서 user를 꺼내 그대로 돌려줘요. 이러면 user=a를 user=b로 고치는 것만으로 b가 돼요. 말도 안 되는 코드 같지만 폼의 숨은 칸이나 요청 본문에 userId를 넣어 보내고 서버가 그대로 쓰는 코드도 똑같은 실수예요. 누가 보냈는지를 보낸 사람에게 물어본 거예요. " + RUN)

o = [sec("trust")] + head(EB1, "브라우저가 보낸 글은 모두 손님이 고칠 수 있어요", BL)
o.append(lab(L, 204, "손님이 보내는 요청", RED, 36))
o.append(codebox("요청", [(None, "POST /login?user=a HTTP/1.1"), (None, "Host: localhost:4100"), (None, "Cookie: session=a"), (None, ""), (None, "user=a&password=pw-a")], L, 280, 836, 38, fid="c-req").replace(f"color:{OR}", f"color:{INK}"))
for i, t in ((0, "주소"), (2, "쿠키"), (4, "본문")):
    o.append(lab(830, 280 + 76 + i * lh(38) + 6, t, RED, 34, order=1, over=True))
o.append(lab(988, 204, "서버에만 있는 것", GR, 36))
data = [[m("orders", GR, 34), "주문이 누구 것인지"], [m("SESSION_SECRET", GR, 34), "비밀 키 (3파트)"], [m("users.json", GR, 34), "저장한 비밀번호 (5파트)"]]
o += rows(988, 280, 836, data, [(0, 400, ""), (420, 416, f"font-size:34px;color:{INK}")], 128)
o.append(lab(L, 760, "주소, 쿠키, 본문에는 curl 한 줄로 아무 글이나 적어 보낼 수 있어요.", INK, 40, order=1))
o.append(lab(L, 836, "그래서 누구인지 정하는 근거는 서버만 아는 것과 맞춰 봐야 해요.", INK, 40, order=2))
W("trust", o, "손님이 보낸 글은 그대로 믿을 수 없어요. 왼쪽은 서버에 도착한 요청을 글로 적은 거예요. 주소도, 쿠키도, 본문도 보낸 쪽에서 적은 글이에요. 화면에서 숨겨도, 자바스크립트로 검사해도, curl로 보내면 그만이에요. 오른쪽은 서버 안에만 있어서 손님이 고칠 수 없어요. 앞으로 만드는 확인은 모두 왼쪽에서 온 글을 오른쪽 것과 맞춰 보는 일이에요.")

# ---------- part 2 ----------
EB2 = "2. 로그인과 쿠키"
o = [sec("form")] + head(EB2, "비밀번호가 맞으면 서버가 쿠키를 건네요", OR)
fa = find("2/server.mjs", '"POST /login"')
o.append(codebox("server.mjs", stage("2/server.mjs", fa, fa + 7), L, 196, 1728, 26, fid="c-form", hot={fa + 3: (OR, 1), fa + 6: (GR, 2)}))
lg = ses("login")
lt = [lg[0], lg[1], lg[3], lg[4]]
o.append(term(lt, L, 640, 1300, size=28, tid="t-login", title="터미널", attrs=bi("rise", 2)))
o.append(under(3, lt, 2, "session=a", L, 640, 28, T_OK))
o.append(lab(1430, 712, f'{m("303", GR, 32)} 이 주소로 가 보세요', INK, 32, order=2))
o.append(lab(1430, 776, f'{m("Set-Cookie", OR, 32)} 이 글을', INK, 32, order=3))
o.append(lab(1430, 824, "갖고 있다가 보여 주세요", INK, 32, order=3))
o.append(progress(2))
W("form", o, "로그인 폼은 아이디와 비밀번호를 본문에 담아 POST로 보내요. HTML 5강에서 만든 폼과 같아요. 서버는 본문을 읽어 login 함수에 넘기고, 틀리면 401을 보내요. 아이디가 틀렸는지 비밀번호가 틀렸는지는 알려 주지 않아요. 알려 주면 어떤 아이디가 있는지 하나씩 넣어 보며 알아낼 수 있어요. 맞으면 303과 함께 Set-Cookie를 보내요. 303은 이 주소로 다시 가 보라는 뜻이고, Set-Cookie는 이 글을 갖고 있다가 다음에 보여 달라는 뜻이에요. 화면에서는 응답 헤더 가운데 세 줄만 남겼어요. " + RUN, ("cookie", "로그인과 쿠키"))

o = [sec("trip")] + head(EB2, "쿠키는 다음 요청부터 브라우저가 알아서 실어 보내요", OR)
X1, X2 = 420, 1500
o.append(lab(X1 - 200, 200, "브라우저", INK, 42, w=400, align="center"))
o.append(lab(X2 - 200, 200, "서버", INK, 42, w=400, align="center"))
o.append(hair(X1 - 2, 270, 4, "#C9C4B8", h=620))
o.append(hair(X2 - 2, 270, 4, "#C9C4B8", h=620))
for y, d, c, t, s_, od in ((376, 1, INK, "POST /login", "아이디와 비밀번호", None), (506, -1, OR, "Set-Cookie: session=a", "", 1), (706, 1, OR, "GET /my-orders   Cookie: session=a", "", 2), (836, -1, GR, "a의 주문 두 개", "", 3)):
    x1, x2 = (X1 + 14, X2 - 20) if d == 1 else (X2 - 14, X1 + 20)
    o.append(arr(x1, y, x2, y, c, od, 5))
    o.append(lab(X1 + 40, y - 58, t + (f"  {s_}" if s_ else ""), c, 34, w=X2 - X1 - 80, align="center", order=od, mono=c != GR))
o.append(lab(40, 540, "보관함에 넣어요", OR, 32, w=350, align="right", order=1, over=True))
o.append(lab(40, 584, m("session  a", INK, 32), INK, 32, w=350, align="right", order=1, over=True))
o.append(lab(1530, 676, "Cookie 줄을 읽어<br>a라는 걸 알아요", OR, 32, order=2))
o.append(lab(L, 936, "HTTP는 앞 요청을 기억하지 않아요. 쿠키가 요청마다 이름표를 다시 달아 줘요.", INK, 36, order=3))
W("trip", o, "HTTP 요청은 하나하나 따로예요. 서버는 방금 로그인한 사람과 지금 요청한 사람이 같은 사람인지 모르기 때문에, 요청마다 표시를 달아 줘야 해요. 그 표시가 쿠키예요. 서버가 Set-Cookie로 한 번 건네면 브라우저가 보관함에 넣어 두고, 같은 사이트로 가는 다음 요청부터 Cookie 줄에 실어 보내요. 우리가 자바스크립트를 쓸 일이 없어요. 터미널에서는 curl의 -c가 받은 쿠키를 파일에 적고 -b가 그 파일을 읽어 실어 보내요.")

o = [sec("read")] + head(EB2, "서버는 Cookie 줄에서 session 칸만 꺼내요", OR)
ra = find("2/auth.mjs", "function readSession")
rl = stage("2/auth.mjs", ra, ra + 8)
o.append(codebox("auth.mjs", rl, L, 206, 1190, 28, fid="c-read", hot={ra + 1: (OR, 1), ra + 2: (OR, 2), ra + 3: (OR, 3), ra + 7: RED}))
rt = lambda k: 206 + 76 + k * lh(28)
o.append(lab(1340, rt(1), "세미콜론에서 잘라요", OR, 30, order=1))
o.append(lab(1340, rt(2), "session= 칸을 찾아요", OR, 30, order=2))
o.append(lab(1340, rt(3), "이름만 떼어 내요", OR, 30, order=3))
o.append(lab(1340, rt(7), "그대로 믿어요", RED, 30))
o.append(lab(L, 780, f'{m("Cookie: theme=dark; session=a", INK, 40)}', INK, 40, lid="ck-line"))
o.append(lab(L, 860, f'쿠키가 여러 개면 한 줄에 {m("; ", OR, 34)}로 이어서 와요. 쿠키가 없으면 줄이 통째로 없어요.', INK, 34))
W("read", o, "쿠키는 여러 개일 수 있어요. 그래서 Cookie 줄에는 이름과 값이 세미콜론으로 이어져서 와요. 세미콜론에서 자르고, session으로 시작하는 칸을 찾고, 등호 뒤의 값만 떼어 내요. 쿠키가 하나도 없으면 headers.cookie가 undefined라서 물음표 두 개로 빈 글자를 넣어 줬어요. 못 찾았을 때를 위해 물음표 점도 썼어요. 자바스크립트 11강에서 배운 두 가지예요. 이제 getUser는 이 값을 그대로 돌려줘요. 여기가 다음 장에서 뚫리는 자리예요.")

o = [sec("nocookie")] + head(EB2, "쿠키가 없으면 401을 보내고 끝내요", OR)
na = find("2/server.mjs", "const user = getUser")
o.append(codebox("server.mjs", stage("2/server.mjs", na, na + 1), L, 206, 1400, 32, fid="c-no", hot={na + 1: OR}))
nc = ses("nocookie")
o.append(term([nc[0], ("e", nc[1][1]), ("d", "..."), nc[-1]], L, 440, 1120, size=34, tid="t-no", title="터미널"))
o.append(lab(1260, 520, "401", RED, 72, mono=True))
o.append(lab(1260, 624, "이름은 Unauthorized인데<br>뜻은 로그인이 필요하다는<br>거예요", INK, 32))
o.append(lab(L, 800, "이 두 줄 아래의 주소는 모두 로그인한 사람만 지나가요.", INK, 40, order=1))
o.append(lab(L, 868, "로그인, 로그아웃, 첫 화면은 이 두 줄보다 위에 둬요.", SUB, 34, order=1))
W("nocookie", o, "getUser가 아무것도 못 찾으면 401을 보내고 return으로 끝내요. 이 두 줄을 가운데에 두면 아래에 적는 주소는 모두 로그인한 사람만 지나가요. 로그인하러 오는 사람은 아직 쿠키가 없으니까 로그인 주소는 이 줄보다 위에 있어야 해요. 401의 이름인 Unauthorized는 권한이 없다는 말처럼 들리는데, 문서의 설명은 인증 정보가 없거나 맞지 않는다는 뜻이에요. 규격대로라면 어떤 방법으로 로그인하는지 적은 WWW-Authenticate 줄도 함께 보내요. 이 강의와 Supabase 3강의 코드는 쿠키로 로그인하는 앱이라 그 줄을 뺐어요. " + RUN)

o = [sec("forge")] + head(EB2, "쿠키의 a를 b로 고치면 b가 돼요", OR)
o.append(f'<div id="jar" style="position:absolute;left:{L}px;top:206px;width:1000px;height:250px;background:{CARD};border-radius:18px;box-shadow:{SH_HERO};overflow:hidden">'
         f'<div style="height:60px;background:#ECEAE3;display:flex;align-items:center;padding:0 28px">{p(f"font-size:24px;font-weight:700;color:{INK}", "DevTools › Application › Cookies › http://localhost:4100")}</div></div>')
rect("jar", L, 206, 1000, 250)
for x, t in ((L + 28, "Name"), (L + 360, "Value"), (L + 660, "HttpOnly")):
    o.append(lab(x, 284, t, GRAY, 28, over=True))
o.append(hair(L + 28, 334, 944))
o.append(lab(L + 28, 366, "session", INK, 38, mono=True, over=True))
o.append(lab(L + 360, 366, f'<span{MARK(1)} style="color:{GRAY};text-decoration:line-through">a</span>', INK, 38, mono=True, over=True))
o.append(lab(L + 420, 366, "b", RED, 38, mono=True, order=1, over=True))
o.append(lab(1150, 240, "값 칸을 두 번 누르면<br>고칠 수 있어요", INK, 36, order=1))
o.append(lab(1150, 360, "고치고 새로 고침하면 b예요", RED, 36, order=1))
fg = ses("forge")
o.append(term(fg, L, 510, 1728, size=26, tid="t-forge", title="터미널에서는 -b 한 줄이에요", attrs=bi("rise", 2)))
o.append(under(2, fg, 2, "session=b", L, 510, 26, T_ERR))
o.append(lab(L, 800, "비밀번호를 확인한 것은 한 번뿐이고, 그 뒤로는 고칠 수 있는 이름을 믿었어요.", INK, 38, order=2))
o.append(lab(L, 864, f'{m("session=boss", RED, 34)}라고 적으면 사장님도 돼요.', INK, 34, order=2))
W("forge", o, "쿠키에 적힌 이름은 손님이 고칠 수 있어요. DevTools를 열고 Application 탭의 Cookies를 보면 우리가 받은 쿠키가 있어요. Value 칸을 두 번 눌러 a를 b로 고치고 새로 고침하면 b의 주문이 나와요. b의 비밀번호는 몰라도 돼요. 터미널에서는 curl -b로 쿠키를 직접 적어 보내요. 주소에서 쿠키로 자리만 옮겼지 손님이 적은 글을 믿은 것은 그대로예요. 그렇다고 쿠키를 안 쓸 수는 없어요. 고쳤는지 서버가 알아챌 방법이 필요해요. " + RUN)

# ---------- part 3 ----------
EB3 = "3. 서명 붙이기"
o = [sec("hmac")] + head(EB3, "키가 같고 글이 같아야 같은 서명이 나와요", PUR)
ts = STAGES["start/try-sign.mjs"].split("\n")
o.append(codebox("try-sign.mjs", [(i, t) for i, t in enumerate(ts, 1)][2:], L, 196, 1330, 26, fid="c-ts", hot={4: PUR}))
o.append(lab(1470, 270, "createHmac(방법, 키)", PUR, 28, mono=True))
o.append(lab(1470, 318, "update(서명할 글)", PUR, 28, mono=True))
o.append(lab(1470, 366, "digest(적는 모양)", PUR, 28, mono=True))
sg = ses("sign")
o.append(term(sg, L, 668, 1150, size=28, tid="t-ts", title="터미널"))
for i, (t, c, od) in enumerate((("키도 글도 같으면 서명이 같아요", T_OK, 1), ("글이 b로 바뀌면 전혀 달라요", T_CMD, 2), ("키가 바뀌어도 전혀 달라요", T_CMD, 3))):
    yy = ty(668, (1, 3, 4)[i], 28)
    o.append(lab(1300, yy, t, (GR, RED, RED)[i], 30, order=od))
    for k in ((1, 2), (3,), (4,))[i]:
        l_ = sg[k][1].split(" ")
        o.append(under(od, sg, k, l_[-1], L, 668, 28, c))
o.append(progress(3))
W("hmac", o, "서명은 글과 비밀 키를 섞어 계산한 글자예요. 여기서는 HMAC이라는 방법을 쓰고, Node에서는 createHmac이에요. 첫째와 둘째 줄은 키도 글도 같아서 서명이 똑같아요. 셋째 줄은 a를 b로 한 글자 바꿨을 뿐인데 전혀 다른 서명이 나왔어요. 넷째 줄은 글은 같은데 키가 달라요. 그래서 키를 모르면 b라는 글에 맞는 서명을 만들 수 없어요. 서명만 보고 키를 거꾸로 알아낼 수도 없어요. 그러니 이 키는 서버만 알고 있어야 해요. cafe-key는 보여 주려고 적은 예시이고 진짜 키는 길고 무작위여야 해요. " + RUN, ("sign", "서명 붙이기"))

tk = cookie_of("signed")
nm, ex, si = tk.split(".")
o = [sec("token")] + head(EB3, "쿠키에 이름, 기한, 서명을 점으로 이어 적어요", PUR)
ts_, x = 46, L
pos = []
for t, c in ((nm, BL), (".", GRAY), (ex, OR), (".", GRAY), (si, PUR)):
    pos.append((x, tw(t, ts_), c))
    x += tw(t, ts_)
rect("토큰", L, 240, x - L, 70, 0)
o.append(p(f"position:absolute;left:{L}px;top:240px;font-family:{MONO};font-size:{ts_}px;font-weight:700;line-height:70px;white-space:nowrap", f'<span style="color:{BL}">{nm}</span><span style="color:{GRAY}">.</span><span style="color:{OR}">{ex}</span><span style="color:{GRAY}">.</span><span style="color:{PUR}">{e(si)}</span>', ' id="tok"'))
when = time.strftime("%m월 %d일 %H시 %M분", time.gmtime(int(ex) + 9 * 3600)).lstrip("0")
for (px, pw, c), t, d, dx in ((pos[0], "이름", "누구인지", 0), (pos[2], "기한", f"{when}까지", 0), (pos[4], "서명", "앞의 두 칸을 비밀 키로 계산한 값", 0)):
    o.append(hair(int(px), 322, int(pw), c, h=6))
o.append(lab(L, 346, "이름", BL, 34))
o.append(lab(int(pos[2][0]) + 40, 346, "기한", OR, 34))
o.append(lab(int(pos[2][0]) + 40, 394, when, INK, 28))
o.append(lab(int(pos[4][0]) + 40, 346, "서명", PUR, 34))
o.append(lab(int(pos[4][0]) + 40, 394, "앞의 두 칸을 비밀 키로 계산한 값", INK, 28))
ma = find("3/auth.mjs", "function sign")
o.append(codebox("auth.mjs", stage("3/auth.mjs", ma, ma + 8), L, 480, 1300, 28, fid="c-mk", hot={ma + 5: (OR, 1), ma + 6: (BL, 1), ma + 7: (PUR, 2)}))
o.append(lab(1430, 480 + 76 + 5 * lh(28) + 2, "지금부터 한 시간 뒤 (초)", OR, 30, order=1))
o.append(lab(1430, 480 + 76 + 7 * lh(28) + 2, "글 뒤에 서명을 붙여요", PUR, 30, order=2))
o.append(lab(1430, 570, "이름과 기한은<br>누구나 읽을 수 있어요", SUB, 30))
W("token", o, f"쿠키 값을 세 칸으로 나눴어요. 이름, 기한, 서명을 점으로 이어요. 기한은 1970년부터 센 초예요. {ex}은 한국 시각으로 {when}이에요. 서명은 이름과 기한을 이은 글을 비밀 키로 계산해서 붙여요. 이런 글을 토큰이라고 불러요. 이름을 가린 것은 아니에요. a라는 글자가 그대로 보여요. 서명은 감추는 도구가 아니라 고친 것을 알아채는 도구예요. 그래서 쿠키에 비밀번호나 전화번호를 넣으면 안 돼요. " + RUN)

o = [sec("verify")] + head(EB3, "서버는 서명을 다시 계산해서 맞춰 봐요", PUR)
va = find("3/auth.mjs", "function readToken")
o.append(codebox("auth.mjs", stage("3/auth.mjs", va, va + 8), L, 206, 1160, 31, fid="c-vf", hot={va + 3: (PUR, 1), va + 5: (RED, 2), va + 6: (OR, 3)}))
vy = lambda k: 206 + 76 + k * lh(31)
for i, (k, c, t, d) in enumerate(((3, PUR, "받은 이름과 기한으로", "서명을 새로 계산해요"), (5, RED, "받은 서명과 다르면", "누가 고친 쿠키예요"), (6, OR, "서명이 맞아도", "기한이 지났으면 끝이에요")), 1):
    y = (296, 456, 616)[i - 1]
    o.append(num(i, 1310, y + 8, c, order=i))
    o.append(lab(1390, y, t, c, 34, order=i))
    o.append(lab(1390, y + 46, d, INK, 32, order=i))
o.append(lab(L, 760, f'{m("===", INK, 32)} 대신 {m("timingSafeEqual", PUR, 32)}을 써요. 몇 글자까지 맞았는지가 걸린 시간에 드러나지 않아요.', INK, 32))
o.append(lab(L, 816, "길이가 다르면 오류를 내며 멈추는 함수라서 길이를 먼저 봐요.", SUB, 32))
o.append(why("서버는 준 쿠키를 적어 두지 않아요. 비밀 키 하나로 누가 만든 쿠키인지 알아내요.", PUR))
W("verify", o, "쿠키를 점에서 잘라 세 칸으로 나누고, 이름과 기한으로 서명을 새로 계산해요. 손님이 이름을 b로 고쳤으면 여기서 b의 서명이 나오는데, 받은 서명은 a로 만든 것이라 맞지 않아요. 두 서명은 timingSafeEqual로 견줘요. 그냥 견주면 앞에서 몇 글자가 맞았는지에 따라 걸리는 시간이 아주 조금씩 달라져서 서명을 한 글자씩 맞춰 가는 실마리가 될 수 있어요. 이 함수는 두 값의 길이가 다르면 오류를 내기 때문에 길이부터 확인했어요. 마지막으로 기한을 봐요. 셋 중 하나라도 어긋나면 null이고, 그러면 server.mjs가 401을 보내요.")

o = [sec("forged")] + head(EB3, "이제 고친 쿠키는 모두 401이에요", PUR)
c0, c1, c2, c3 = (cookie_of("forged", i) for i in range(4))
b0 = body("forged", 0)
cols = [(0, 620, ""), (640, 560, f"font-size:32px;color:{SUB}"), (1220, 508, f"font-size:32px;font-weight:700")]
def seg(t, bad=None):
    ps = t.split(".")
    return ".".join(f'<span style="color:{RED if i == bad else INK}">{e(x_)}</span>' for i, x_ in enumerate(ps))
mono = lambda h_: f'<span style="font-family:{MONO};font-size:34px;font-weight:700;white-space:nowrap">{h_}</span>'
data = [[mono(seg(short(c0))), "받은 그대로", f'<span style="color:{GR}">200 주문 {len(b0)}개</span>'],
        [mono(seg(short(c1), 0)), "이름만 b로 고쳤어요", f'<span style="color:{RED}">401 {e(error("forged", 1))}</span>'],
        [mono(seg(short(c2), 1)), "기한만 하루 늘렸어요", f'<span style="color:{RED}">401 {e(error("forged", 2))}</span>'],
        [mono(seg(c3, 0)), "2파트처럼 이름만 적었어요", f'<span style="color:{RED}">401 {e(error("forged", 3))}</span>']]
o += [lab(L, 212, "보낸 쿠키", GRAY, 28), lab(L + 640, 212, "무엇을 고쳤나", GRAY, 28), lab(L + 1220, 212, "서버의 답", GRAY, 28)]
o += rows(L, 262, 1728, data, cols, 120, order_of=lambda i: i or None, kind="rise")
o.append(lab(L, 800, "b에 맞는 서명을 만들려면 비밀 키가 있어야 해요.", INK, 42, order=3))
o.append(lab(L, 872, "누가 고쳤는지는 몰라도, 고쳤다는 것은 알아요.", SUB, 36, order=3))
W("forged", o, "이름이든 기한이든 한 글자만 고쳐도 막혀요. 앞 파트에서 통하던 방법을 다시 해 봐요. 이름을 b로 고치면 401이에요. 이름은 그대로 두고 기한만 하루 늘려도 401이에요. 서명이 이름과 기한을 함께 묶고 있기 때문이에요. 서명 없이 이름만 적은 쿠키도 막혀요. 화면에서는 서명을 여덟 글자만 남기고 잘랐어요. 실습에서는 DevTools에서 a만 b로 고쳐 봐요. 새로 고침하면 로그인해 주세요가 나와요. " + RUN)

# the lab: cookie x check, looked up in out/lab.json (made by running the real functions)
with open(os.path.join(HERE, "out", "lab.json"), encoding="utf-8") as fh:
    LAB = json.load(fh)
LC = [("same", "받은 그대로", ["a", "기한", "a의 서명"], -1), ("name", "이름을 b로", ["b", "기한", "a의 서명"], 0), ("late", "기한을 하루 뒤로", ["a", "늘린 기한", "a의 서명"], 1), ("cut", "서명을 지우고", ["a", "기한", ""], 2), ("old", "두 시간 전에 받은 것", ["a", "지난 기한", "a의 서명"], -1)]
LK = [("none", "이름만 읽기"), ("sign", "서명까지 확인"), ("both", "서명과 기한 확인")]
o = [sec("lab", "none")] + head(EB3, "눌러 보기: 이 쿠키는 통과할까요?", PUR)
o.append('<style>.pl button{font-family:' + SANS + ';font-size:28px;font-weight:700;height:64px;padding:0 24px;border-radius:14px;border:2px solid #CFCABF;background:#FFFFFF;color:#4A5262;cursor:pointer}'
         '.pl button.on{background:#5A3BB8;border-color:#5A3BB8;color:#FFFFFF}.pl button:focus-visible{outline:4px solid #2459C9;outline-offset:3px}</style>')
o.append(lab(L, 196, "보내는 쿠키", SUB, 28))
o.append(f'<div id="pl-c" class="pl" style="position:absolute;left:{L}px;top:240px;display:flex;flex-direction:row;gap:14px">' + "".join(f'<button data-v="{k}"{" class=on" if k == "name" else ""}>{e(t)}</button>' for k, t, _, _ in LC) + '</div>')
o.append(lab(L, 336, "서버가 확인하는 것", SUB, 28))
o.append(f'<div id="pl-k" class="pl" style="position:absolute;left:{L}px;top:380px;display:flex;flex-direction:row;gap:14px">' + "".join(f'<button data-v="{k}"{" class=on" if k == "none" else ""}>{e(t)}</button>' for k, t in LK) + '</div>')
with open(os.path.join(HERE, "lab_values.js"), encoding="utf-8") as f:
    LJS = f.read()
# The PDF never runs the script, so the first picture (name changed, name-only check) is also written into the page.
_, _, pr0, bad0 = next(x for x in LC if x[0] == "name")
tok0 = '<div style="font-size:72px;font-weight:900;color:#6A7180">.</div>'.join(
    f'<div style="height:150px;min-width:{(220, 440, 600)[i]}px;border-radius:16px;border:3px solid {(RED if i == bad0 else (BL, OR, PUR)[i])};display:flex;align-items:center;justify-content:center;font-size:52px;font-weight:700;color:{(RED if i == bad0 else (BL, OR, PUR)[i])};white-space:nowrap">{e(v)}</div>' for i, v in enumerate(pr0))
o.append(f'<div id="pl-tok" style="position:absolute;left:{L}px;top:510px;width:1728px;height:160px;display:flex;flex-direction:row;gap:12px;align-items:center">{tok0}</div>')
o.append(p(f"position:absolute;left:{L}px;top:716px;width:1728px;font-size:76px;font-weight:900;line-height:1.3;color:{RED}", f'{LAB["none"]["name"]}로 통과해요', ' id="pl-say"'))
o.append(p(f"position:absolute;left:{L}px;top:840px;width:1728px;font-size:40px;line-height:1.45;color:{SUB}", re.search(r"none: \{.*?name: '([^']+)'", LJS)[1], ' id="pl-why"'))
o.append('<script type="text/slide-js">\nconst COOKIES = ' + json.dumps({k: [pr, bad] for k, _, pr, bad in LC}, ensure_ascii=False) + ', GOT = ' + json.dumps(LAB) + ';\n' + LJS + '</script>')
W("lab", o, "윗줄에서 보낼 쿠키를, 아랫줄에서 서버가 확인하는 것을 골라요. 처음에는 이름을 b로 고친 쿠키에 이름만 읽는 서버를 골라 뒀어요. b로 통과해요. 아랫줄을 서명까지 확인으로 바꾸면 막혀요. 다음에는 두 시간 전에 받은 쿠키를 골라 봐요. 서명은 진짜라서 서명까지만 보면 통과하고, 기한까지 봐야 막혀요. 결과는 auth.mjs의 함수를 확인하는 줄만 빼고 실제로 돌려 얻었어요.")

o = [sec("secret")] + head(EB3, "비밀 키는 코드에 적지 않고 .env로 넘겨요", PUR)
mk = "node -p \"'SESSION_SECRET=' + require('node:crypto').randomBytes(32).toString('hex')\" > .env"
o.append(term([("$", PROMPT, mk), ("$", PROMPT, "echo ADMIN_USER_ID=boss >> .env"), ("$", PROMPT, "node --watch --env-file=.env server.mjs"), ("o", URL)], L, 196, 1728, size=26, tid="t-env", title="터미널"))
en = out("envfile")[1:]
o.append(codebox(".env", [(i, t) for i, t in enumerate(en, 1)], L, 520, 700, 34, fid="c-env"))
ns_ = out("nosecret")
o.append(term([("$", PROMPT, "node server.mjs"), ("d", "..."), ("e", next(t for t in ns_ if t.startswith("Error:")))], 860, 520, 964, size=28, tid="t-ns", title="키 없이 켜면 바로 멈춰요", attrs=bi("rise", 1)))
o.append(lab(L, 770, "키를 아는 사람은 누구의 쿠키든 만들 수 있어요.", RED, 40, order=2))
o.append(lab(L, 838, "코드에 적으면 git 기록에 남고, 저장소를 보는 사람 모두가 알게 돼요.", INK, 34, order=2))
o.append(why("키가 없는데도 켜지면 빈 키로 서명하게 돼요. 그래서 켤 때 확인하고 멈춰요.", PUR))
W("secret", o, "서명의 힘은 키를 서버만 안다는 데서 나와요. 첫 줄은 무작위 32바이트를 만들어 .env에 적어요. 화면에 키가 찍히지 않아요. 둘째 줄은 4파트에서 쓸 사장님 아이디예요. 서버는 --env-file로 이 파일을 읽어 켜요. Next.js 9강에서 .env.local에 둔 것과 같은 까닭이에요. 거기서는 Next가 알아서 읽어 줬고 여기서는 우리가 알려 줘요. 키 없이 켜면 auth.mjs의 첫 확인에서 멈춰요. .env는 .gitignore에 넣고, 첫 줄을 다시 치면 키가 바뀌어서 전에 준 쿠키가 모두 막혀요. " + RUN)

o = [sec("expire")] + head(EB3, "기한이 지나면 서명이 맞아도 받지 않아요", PUR)
o.append(codebox("auth.mjs", [(find("3/auth.mjs", "const LIFE"), "const LIFE = 5;")], L, 206, 640, 34, fid="c-life", hot={find("3/auth.mjs", "const LIFE"): OR}))
o.append(lab(790, 236, "한 시간을 기다릴 수 없으니<br>잠깐 5초로 줄여 봐요", INK, 36))
xp = ses("expired")
o.append(term(xp, L, 400, 1728, size=26, tid="t-xp", title="터미널"))
o.append(under(1, xp, 6, xp[6][1], L, 400, 26, T_ERR))
o.append(lab(L, 790, "같은 쿠키인데 6초 뒤에는 401이에요.", INK, 42, order=1))
o.append(lab(L, 860, "누가 쿠키를 베껴 가도 기한까지만 쓸 수 있어요. 확인했으면 60 * 60으로 되돌리고 다시 로그인해요.", SUB, 34, order=1))
W("expire", o, "기한은 쿠키가 새어 나갔을 때 피해를 줄이는 장치예요. auth.mjs의 LIFE를 잠깐 5로 바꾸고 로그인한 다음 6초를 기다렸다가 다시 보내요. 서명은 그대로인데 로그인해 주세요가 나와요. LIFE를 되돌려도 이미 받은 쿠키의 기한은 그대로라 다시 로그인해야 해요. 짧으면 안전하지만 자주 로그인해야 하고, 길면 편하지만 베껴 간 쿠키도 오래 통해요. 그래서 앱마다 기한이 달라요. 기한은 서버가 확인해요. 뒤에서 배울 Max-Age는 브라우저에게 하는 부탁이라 손님이 무시할 수 있어요. " + RUN)

o = [sec("jwt")] + head(EB3, "JWT도 서명된 토큰의 한 모양이에요", PUR)
jw = ses("jwt")
for x_, w_, t, d, c in ((L, 560, "머리", "어떤 방법으로 서명했는지", BL), (L + 584, 560, "내용", "누구인지, 언제까지인지", OR), (L + 1168, 560, "서명", "앞의 두 칸을 키로 계산한 값", PUR)):
    o.append(slab(x_, 210, w_, 170, t, d, c, "jw" + t))
o.append(lab(L + 564, 300, ".", GRAY, 60, over=True))
o.append(lab(L + 1148, 300, ".", GRAY, 60, over=True))
o.append(term([jw[1], jw[2]], L, 430, 900, size=36, tid="t-jwt", title="앞의 두 칸을 풀면", attrs=bi("rise", 1)))
o.append(lab(1060, 470, "푸는 데는 키가 필요 없어요", INK, 38, order=1))
o.append(lab(1060, 532, "고치려면 키가 필요해요", RED, 38, order=1))
data = [["우리 토큰", m("a.1797976776.서명".replace("1797976776", ex), INK, 32)], ["JWT", m("eyJhbGciOi….eyJzdWIiOi….서명", INK, 32)]]
o += rows(L, 680, 1728, data, [(0, 300, f"font-size:36px;font-weight:700;color:{INK}"), (320, 1400, "")], 92, order_of=lambda i: 2)
o.append(lab(L, 900, "Supabase 3강과 Firebase 3강의 쿠키에 든 토큰이 이 모양이에요. 서버가 하는 확인도 같아요.", INK, 34, order=2))
W("jwt", o, "JWT도 우리가 만든 것과 같은 서명된 토큰이에요. 점으로 이은 세 칸짜리 토큰이고, 둘째 칸에 누구인지와 언제까지인지가 들어 있어요. 앞의 두 칸은 알아보기 어렵게 생겼지만 암호가 아니에요. base64url이라는 적는 방법일 뿐이라 키 없이 누구나 풀어요. sub는 누구인지, exp는 언제까지인지예요. 화면은 우리와 같은 createHmac으로 JWT를 만들어 푼 결과예요. 서명하는 방법은 여러 가지이고, 직접 만들기보다 검증된 라이브러리를 써요. " + RUN)

# ---------- part 4 ----------
EB4 = "4. 권한 확인"
o = [sec("open")] + head(EB4, "로그인한 a가 b의 주문을 열었어요", TEAL)
oa = find("4/server.mjs", '"GET /orders/"')
o.append(codebox("server.mjs", stage("4/server.mjs", oa, oa + 5), L, 196, 1340, 30, fid="c-open"))
ot = op[2:]
o.append(term(ot, L, 590, 1150, size=32, tid="t-open", title="a의 쿠키로 보내면", attrs=bi("rise", 1)))
o.append(under(2, ot, 3, '"userId":"b"', L, 590, 32, T_ERR))
o.append(lab(1290, 660, "a의 주문이에요", GR, 34, order=1))
o.append(lab(1290, 756, "b의 주문인데 보여요", RED, 38, order=2))
o.append(lab(L, 900, "서명도 맞고 기한도 남았어요. 이 쿠키는 진짜 a예요. 그런데도 뚫렸어요.", INK, 38, order=2))
o.append(progress(4))
W("open", o, "주문 하나를 번호로 보여 주는 주소를 더했어요. 주소에서 번호를 떼어 내고 배열에서 찾아요. 없으면 404예요. 문제가 없어 보여요. 그런데 a의 쿠키로 2번을 열면 b의 주문이 나와요. 서명도 기한도 멀쩡해요. 진짜 a가 보낸 요청이에요. 서버가 누구인지는 물었지만 이 주문이 a의 것인지는 묻지 않았어요. 주소의 번호를 바꿔 남의 것을 여는 이 구멍을 OWASP에서는 IDOR라고 불러요. " + RUN, ("owner", "권한 확인"))

o = [sec("hide")] + head(EB4, "내 주문 목록에서 빼도 주소를 치면 열려요", TEAL)
o.append(lab(L, 204, "a의 내 주문", SUB, 34))
o.append(win(L, 262, 836, 240, "localhost:4100/my-orders", page_json(A_ORDERS), "w-my"))
o.append(lab(L, 540, "2번이 없으니 안전해 보여요", INK, 36))
o.append(lab(988, 204, "주소의 번호를 직접 고치면", SUB, 34, order=1))
o.append(win(988, 262, 836, 240, "localhost:4100/orders/2", page_json(op[5][1], RED), "w-two", attrs=bi("rise", 1), hot="2"))
o.append(lab(988, 540, "b의 주문이 그대로 나와요", RED, 36, order=1))
o.append(hair(L, 660, 1728))
o.append(lab(L, 700, "버튼을 감추거나 목록에서 빼는 것은 보기 좋게 하는 일이에요.", INK, 40, order=2))
o.append(lab(L, 778, "막는 일은 요청을 받는 서버에서 해요. 주소마다, 요청마다요.", TEAL, 40, order=2))
W("hide", o, "화면에 안 보이는 것과 막은 것은 달라요. 내 주문 목록에는 a의 주문만 나와요. 그래서 다 막은 것처럼 보여요. 하지만 화면에 없다고 주소까지 없는 것은 아니에요. 번호를 1, 2, 3으로 바꿔 보는 것은 누구나 할 수 있어요. 번호 대신 길고 무작위인 글자를 쓰면 맞히기는 어려워지지만, 주소가 새면 똑같이 열려요. 그래서 확인은 서버에서, 주소마다, 요청마다 해요. OWASP도 요청마다 확인하라고 적어 두었어요. 화면은 서버가 보낸 값을 보기 좋게 그린 거예요.")

o = [sec("owner")] + head(EB4, "주문의 주인과 로그인한 사람을 견줘요", TEAL)
wa = find("5/server.mjs", '"GET /orders/"')
o.append(codebox("server.mjs", stage("5/server.mjs", wa, wa + 5), L, 192, 1728, 29, fid="c-own", hot={wa + 3: (TEAL, 1)}))
own = "order.userId !== user"
o.append(underline(1, int(cx(L, "    if (!order || ", 29)), int(cx(L, "    if (!order || " + own, 29)), 192 + 76 + 4 * lh(29) - 4, TEAL))
o.append(term(ow, L, 574, 1260, size=25, tid="t-own", title="터미널", attrs=bi("rise", 2)))
o.append(lab(1410, ty(574, 1, 25) - 6, "내 주문은 보여요", GR, 34, order=2))
o.append(lab(1410, ty(574, 4, 25) - 6, "남의 주문도", RED, 34, order=2))
o.append(lab(1410, ty(574, 7, 25) - 6, "없는 번호도 같은 답이에요", RED, 34, order=2))
W("owner", o, "고칠 것은 한 줄이에요. 찾은 주문의 userId와 지금 로그인한 user가 다르면 돌려보내요. 이때 user는 쿠키의 서명을 확인하고 얻은 값이에요. 폼이나 주소에 적힌 이름을 쓰면 1파트로 되돌아가요. 이제 2번을 열면 404이고, 아예 없는 99번과 답이 똑같아요. -w는 curl이 상태 코드를 한 줄 덧붙이게 하는 옵션이에요. Supabase 3강에서는 이 확인을 SQL의 where user_id로 해요. 조회할 때부터 내 것만 찾는 거예요. " + RUN)

o = [sec("leak")] + head(EB4, "403을 보내면 그 번호가 있다는 것을 알려 줘요", TEAL)
for x_, t, c, nm_, rr in ((L, "남의 주문에 403을 보내면", RED, "leak", ((0, "2번"), (1, "99번"))), (988, "남의 주문에도 404를 보내면", GR, "owner", ((1, "2번"), (2, "99번")))):
    od = 1 if x_ != L else None
    o.append(lab(x_, 206, t, c, 38, order=od))
    codes = [t_ for t_ in out(nm_) if re.fullmatch(r"\d{3}", t_)]
    dd = [[f'<span style="font-size:36px;font-weight:700">{w_}</span>', m(codes[i], RED if codes[i] == "403" else INK, 48), f'<span style="font-size:32px;color:{SUB}">{e(error(nm_, i - (nm_ == "owner")) if nm_ == "leak" else out(nm_)[1 + 3 * i][10:-2])}</span>'] for i, w_ in rr]
    o += rows(x_, 280, 836, dd, [(0, 130, ""), (150, 150, ""), (320, 516, "")], 120, order_of=(lambda i: 1) if od else None)
o.append(lab(L, 560, "2번은 있고 99번은 없다는 것을<br>a가 알게 됐어요", INK, 38))
o.append(lab(988, 560, "둘이 똑같아서<br>아무것도 알 수 없어요", INK, 38, order=1))
o.append(hair(L, 716, 1728))
o.append(lab(L, 746, "있다는 것만 알려져도 곤란할 때가 있어요. 주문이 몇 개인지, 이 이메일로 가입한 사람이 있는지 같은 거예요.", INK, 34, order=2))
o.append(lab(L, 806, "있다는 것을 숨기고 싶으면 404를 보내도 된다고 HTTP 규격에 적혀 있어요.", INK, 34, order=2))
W("leak", o, "403은 그 번호가 있다는 것을 알려 주는 답이에요. 왼쪽은 남의 주문에 403을 보내게 잠깐 고쳐 돌린 결과예요. 2번은 403, 99번은 404가 나와요. a는 2번 주문이 있다는 것을 알게 돼요. 번호를 1부터 넣어 보면 주문이 몇 개인지도 알아요. 오른쪽처럼 둘 다 404를 보내면 있는지 없는지 알 수 없어요. HTTP 규격인 RFC 9110에도 막힌 것이 있다는 사실을 숨기고 싶으면 404로 답해도 된다고 적혀 있어요. 숨길 것이 없으면 403을 보내고 까닭을 알려 주는 편이 친절해요. 다음 장이 그 경우예요. " + RUN)

o = [sec("boss")] + head(EB4, "사장님만 보는 주소에는 403을 보내요", TEAL)
ba = find("5/server.mjs", '"GET /orders"')
o.append(codebox("server.mjs", stage("5/server.mjs", ba, ba + 3), L, 196, 1728, 27, fid="c-boss", hot={ba + 1: TEAL}))
codes = [t_ for t_ in out("boss") if re.fullmatch(r"\d{3}", t_)]
data = [["쿠키 없이", m(codes[0], RED, 44), e(error("boss", 0))], ["a의 쿠키로", m(codes[1], RED, 44), e(error("boss", 1))], ["boss의 쿠키로", m(codes[2], GR, 44), f'주문 {len(body("boss", 3))}개가 모두 나와요']]
o.append(lab(L, 500, m("GET /orders", TEAL, 36), TEAL, 36))
o += rows(L, 560, 1200, data, [(0, 380, f"font-size:36px;font-weight:700;color:{INK}"), (400, 200, ""), (620, 580, f"font-size:36px;color:{INK}")], 100, order_of=lambda i: i + 1, kind="rise")
o.append(lab(1370, 580, "이 주소가 있다는 건<br>숨길 일이 아니에요", INK, 34))
o.append(lab(1370, 690, "다시 로그인해도<br>안 된다고 알려 줘요", INK, 34))
o.append(why("사장님 아이디는 서버의 .env에만 있어요. 손님이 보낸 글에서 읽지 않아요.", TEAL))
W("boss", o, "모든 주문을 보는 주소는 사장님만 써요. .env의 ADMIN_USER_ID와 로그인한 사람을 견줘요. 쿠키가 없으면 401, 로그인했지만 사장님이 아니면 403이에요. 401은 로그인하면 될 수도 있다는 말이고 403은 다시 로그인해도 안 된다는 말이에요. 이 순서와 글은 Supabase 3강의 lib/auth.ts와 똑같이 맞췄어요. 쿠키에 관리자라고 적어 두는 방법도 있지만, 서버가 요청마다 확인하는 편이 권한을 거둘 때 바로 먹혀요. " + RUN)

o = [sec("order")] + head(EB4, "로그인부터 묻고, 그다음에 권한을 물어요", TEAL)
data = [[f'<span style="color:{BL};font-weight:900">1</span>', "로그인한 사람인가요?", m("getUser(req)", INK, 32), m("401", RED, 48), "로그인해 주세요"],
        [f'<span style="color:{TEAL};font-weight:900">2</span>', "사장님인가요? (사장님 주소)", m("user !== ADMIN_USER_ID", INK, 32), m("403", RED, 48), "사장님만 할 수 있어요"],
        [f'<span style="color:{TEAL};font-weight:900">3</span>', "내 주문인가요? (주문 하나)", m("order.userId !== user", INK, 32), m("404", RED, 48), "없는 주문이에요"],
        [f'<span style="color:{GR};font-weight:900">4</span>', "모두 지나면 답을 보내요", "", m("200", GR, 48), "주문 내용"]]
o += [lab(L + 100, 204, "묻는 것", GRAY, 28), lab(L + 660, 204, "코드", GRAY, 28), lab(L + 1160, 204, "아니면 보내는 것", GRAY, 28)]
o += rows(L, 254, 1728, data, [(0, 90, "font-size:52px"), (100, 540, f"font-size:36px;font-weight:700;color:{INK}"), (660, 480, ""), (1160, 140, ""), (1310, 418, f"font-size:32px;color:{SUB}")], 128, order_of=lambda i: i + 1, kind="rise")
o.append(lab(L, 820, "누구인지 모르면 주인인지 물을 수도 없어요. 그래서 401이 먼저예요.", INK, 38, order=4))
o.append(lab(L, 888, "하나라도 아니면 거기서 끝내고, 답을 보내는 줄은 맨 마지막에 둬요.", INK, 38, order=4))
W("order", o, "확인하는 순서를 한 표로 모았어요. 먼저 로그인한 사람인지 봐요. 누구인지 모르면 그다음 질문을 할 수가 없어요. 사장님만 쓰는 주소면 사장님인지, 주문 하나를 보는 주소면 내 것인지 물어요. 하나라도 아니면 거기서 return으로 끝내고, 답을 보내는 줄은 맨 끝에 하나만 둬요. 이렇게 두면 새 주소를 만들 때도 같은 자리에 같은 질문을 넣으면 돼요. 읽기뿐 아니라 고치기와 지우기에도 똑같이 물어야 해요.")

# ---------- part 5 ----------
EB5 = "5. 쿠키와 비밀번호 지키기"
o = [sec("attrs")] + head(EB5, "쿠키를 건넬 때 지킬 것을 함께 적어요", GR)
at_ = next(t for t in out("attrs") if t.startswith("Set-Cookie"))
aa = re.sub(r"\d{10}\.[\w-]{43}", "…", at_)
ps_ = [t.strip() for t in aa.split(";")]
fs = 38
col = {"Max-Age=3600": OR, "HttpOnly": PUR, "SameSite=Lax": BL}
rect("쿠키 줄", L, 226, 1728, 70, tw("; ".join(ps_), fs))
o.append(p(f"position:absolute;left:{L}px;top:226px;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:70px;white-space:nowrap;color:{GRAY}", "; ".join(f'<span style="color:{col.get(t, GRAY)}">{e(t)}</span>' for t in ps_), ' id="setline"'))
data = [[m("Max-Age=3600", OR, 36), "한 시간 뒤 브라우저가 쿠키를 지워요", "오래된 쿠키가 남아 있는 것"],
        [m("HttpOnly", PUR, 36), "페이지의 자바스크립트가 못 읽어요", "끼어든 스크립트가 훔쳐 가는 것"],
        [m("SameSite=Lax", BL, 36), "다른 사이트의 폼이 보낼 때는 안 실려요", "내 이름으로 몰래 보내는 요청"],
        [m("Secure", GR, 36), "https로 갈 때만 실어요", "중간에서 엿보는 것"]]
o += [lab(L + 400, 340, "하는 일", GRAY, 28), lab(L + 1090, 340, "막는 것", GRAY, 28)]
o += rows(L, 390, 1728, data, [(0, 380, ""), (400, 670, f"font-size:33px;font-weight:700;color:{INK}"), (1090, 638, f"font-size:32px;color:{SUB}")], 116, order_of=lambda i: i + 1, kind="rise")
o.append(caption("Max-Age는 브라우저에게 하는 부탁이라 기한은 서버도 확인해요. Secure는 https로 배포할 때 붙여요.", 900, order=4))
o.append(progress(5))
W("attrs", o, "서명이 고친 쿠키를 막았다면, 이 설정들은 쿠키가 새어 나가거나 엉뚱한 곳에서 쓰이는 것을 막아요. sessionCookie 함수의 마지막 줄에 이어 적으면 돼요. HttpOnly와 SameSite는 바로 다음 두 장에서 눈으로 봐요. Secure는 https로 갈 때만 쿠키를 싣게 해요. 크롬은 localhost를 예외로 봐주지만 사파리는 http localhost로 Secure 쿠키를 보내지 않는다고 MDN의 브라우저 표에 적혀 있어요. 그래서 연습에서는 뺐어요. 인터넷에 올릴 때는 https를 쓰고 Secure를 꼭 붙여요. Firebase 3강의 쿠키에는 네 가지가 다 있어요. Supabase 3강의 로그인 쿠키에는 HttpOnly가 없어요. 브라우저에서 도는 코드도 그 쿠키를 읽어야 해서예요. 그래서 끼어든 스크립트를 막는 일이 더 중요해요. " + RUN, ("keep", "쿠키와 비밀번호 지키기"))

o = [sec("httponly")] + head(EB5, "HttpOnly를 붙이면 스크립트가 쿠키를 못 읽어요", GR)
dc = BROWSER["plain"]["documentCookie"].replace("만료", "기한")
o.append(console(L, 230, 836, [(">", "document.cookie"), ("<", f"'{dc}'")], "k-1", "Console · 붙이기 전", size=34))
o.append(lab(L, 470, "페이지에 끼어든 스크립트가<br>이 글을 다른 곳으로 보낼 수 있어요", RED, 36))
o.append(console(988, 230, 836, [(">", "document.cookie"), ("<", f"'{BROWSER['lax']['documentCookie']}'")], "k-2", "Console · 붙인 뒤", attrs=bi("rise", 1), size=34))
o.append(lab(988, 470, "빈 글자예요. 쿠키는 있는데<br>스크립트에게만 안 보여요", GR, 36, order=1))
o.append(hair(L, 640, 1728))
o.append(lab(L, 672, "요청에는 그대로 실려 가요. 화면도 전과 똑같이 나와요.", INK, 38, order=2))
o.append(lab(L, 742, "DevTools의 Application 탭에는 보여요. 내 브라우저의 주인인 나를 막는 설정은 아니에요.", INK, 34, order=2))
o.append(why("누가 게시판 글에 스크립트를 심어도 로그인 쿠키는 가져가지 못해요.", GR))
W("httponly", o, f"HttpOnly를 붙인 쿠키는 페이지의 자바스크립트가 못 읽어요. 왼쪽은 붙이기 전이에요. 콘솔에 document.cookie를 치면 로그인 쿠키가 나와요. 우리가 칠 수 있으면 페이지에 끼어든 스크립트도 읽을 수 있어요. 오른쪽은 HttpOnly를 붙인 뒤예요. 빈 글자가 나와요. 쿠키가 사라진 것은 아니에요. 요청에는 실려 가서 내 주문이 그대로 보여요. 끼어든 스크립트가 있으면 HttpOnly가 있어도 그 자리에서 요청을 보내는 것까지는 못 막아요. 쿠키를 훔쳐 다른 컴퓨터에서 쓰는 일을 막아 줘요. 이 화면은 크로미엄 {BROWSER['chromium'].split('.')[0]}에서 실제로 실행한 값이고, 기한과 서명은 글자로 바꿔 적었어요.")

o = [sec("samesite")] + head(EB5, "SameSite를 붙이면 다른 사이트의 폼에는 안 실려요", GR)
o.append(win(L, 206, 640, 250, "127.0.0.1:4101", p(f"display:inline-block;margin-top:16px;height:72px;line-height:72px;padding:0 40px;border-radius:14px;background:{OR};color:#FFFFFF;font-size:34px;font-weight:700", "경품 받기"), "w-other"))
o.append(lab(780, 226, "다른 사이트가 만든 버튼이에요", INK, 36))
o.append(lab(780, 286, f'누르면 {m("POST localhost:4100/orders", RED, 32)}를 보내요', INK, 34))
o.append(lab(780, 350, "a가 로그인한 채로 눌렀어요", INK, 34))
pl, lx = BROWSER["plain"], BROWSER["lax"]
ordr = json.loads(pl["answer"])
data = [["붙이기 전", m("Cookie: " + pl["post"].split("cookie=")[1].replace("만료", "기한"), RED, 32), f'<span style="color:{RED}">201 {ordr["userId"]}의 {ordr["menu"]} 주문이 생겼어요</span>'],
        [m("SameSite=Lax", GR, 34), f'<span style="font-size:34px;font-weight:700">Cookie 줄이 없어요</span>', f'<span style="color:{GR}">401 {e(json.loads(lx["answer"])["error"])}</span>']]
o += [lab(L + 340, 512, "서버에 온 것", GRAY, 28), lab(L + 1060, 512, "서버의 답", GRAY, 28)]
o += rows(L, 560, 1728, data, [(0, 320, f"font-size:36px;font-weight:700;color:{INK}"), (340, 700, ""), (1060, 668, "font-size:34px;font-weight:700")], 112, order_of=lambda i: i + 1, kind="rise")
o.append(lab(L, 820, "링크를 눌러 우리 사이트로 올 때는 Lax여도 쿠키가 실려요. 그래서 로그인이 풀리지 않아요.", INK, 34, order=2))
o.append(lab(L, 878, "그러니 읽기 말고 바꾸는 일은 GET 주소로 만들지 않아요.", INK, 34, order=2))
W("samesite", o, "다른 사이트에서 누른 버튼에도 로그인 쿠키가 실려 올 수 있어요. 로그인한 a가 다른 사이트에 갔다가 경품 받기 버튼을 눌렀어요. 버튼 뒤에는 우리 서버로 주문을 보내는 폼이 숨어 있어요. 요청에 a의 쿠키가 실려 왔으니 서버는 a가 주문한 줄 알아요. 이런 공격을 CSRF라고 해요. SameSite=Lax를 붙이면 다른 사이트의 폼이 POST로 보낼 때 쿠키를 싣지 않아요. 크롬은 안 붙여도 Lax처럼 다루지만, 쿠키를 받고 2분 동안은 POST에도 실어 줘요. 그래서 막 로그인한 이 실험에서는 뚫렸어요. 직접 적어 두는 편이 확실해요. 실험하려고 주문 넣는 주소를 잠깐 더해 크로미엄에서 실제로 누른 결과예요. OWASP는 SameSite만 믿지 말고 CSRF 토큰도 함께 쓰라고 해요.")

o = [sec("hash")] + head(EB5, "비밀번호는 되돌릴 수 없게 바꿔 저장해요", GR)
ua = find("start/auth.mjs", "const users")
o.append(lab(L, 198, "지금까지", RED, 36))
o.append(codebox("auth.mjs", stage("start/auth.mjs", ua, ua + 4), L, 262, 836, 32, fid="c-pw", hot={ua + 1: RED, ua + 2: RED, ua + 3: RED}))
o.append(lab(L, 626, "파일을 본 사람은 모두의<br>비밀번호를 알게 돼요", RED, 36))
sm = re.findall(r"(salt|hash): '([0-9a-f]+)'", "\n".join(out("same")))
s_a, h_a, s_c, h_c = (v for _, v in sm)
o.append(lab(988, 198, "바꾼 뒤", GR, 36, order=1))
o.append(codebox("users.json", [(None, "{"), (None, '  "id": "a",'), (None, f'  "salt": "{s_a[:16]}…",'), (None, f'  "hash": "{h_a[:16]}…"'), (None, "}")], 988, 262, 836, 32, fid="c-js", attrs=bi("rise", 1)))
o.append(lab(988, 626, "해시에서 비밀번호를 거꾸로<br>계산할 수 없어요", GR, 36, order=1))
o.append(hair(L, 770, 1728))
o.append(lab(L, 800, "로그인할 때는 받은 비밀번호를 똑같이 바꿔서 저장한 글과 견줘요.", INK, 38, order=2))
o.append(lab(L, 868, "같은 비밀번호를 다른 사이트에서도 쓰는 사람이 많아서, 한 곳이 새면 다른 곳도 뚫려요.", SUB, 34, order=2))
W("hash", o, "비밀번호는 서버도 모르게 저장해요. 지금까지는 auth.mjs에 비밀번호를 그대로 적어 뒀어요. 코드를 본 사람은 모두의 비밀번호를 알아요. 비밀번호는 해시로 바꿔 저장해요. 해시는 한쪽으로만 가는 계산이에요. pw-a를 똑같이 계산하면 늘 같은 글이 나오지만 그 글에서 pw-a를 거꾸로 계산하는 방법은 없어요. 서버도 비밀번호를 몰라요. 그래서 비밀번호를 잊었을 때 알려 주는 사이트가 아니라 새로 정하게 하는 사이트가 맞게 만든 거예요. salt가 무엇인지는 다음 장에서 봐요. 화면에서는 글자를 열여섯 개만 남겼어요. " + RUN)

o = [sec("salt")] + head(EB5, "비밀번호가 같아도 소금이 다르면 해시가 달라요", GR)
data = [["a", m("pw-a", INK, 38), m(s_a[:12] + "…", OR, 34), m(h_a[:16] + "…", GR, 34)], ["c", m("pw-a", INK, 38), m(s_c[:12] + "…", OR, 34), m(h_c[:16] + "…", GR, 34)]]
for x_, t in ((0, "아이디"), (240, "비밀번호"), (560, "소금 (무작위)"), (1120, "해시")):
    o.append(lab(L + x_, 212, t, GRAY, 28))
o += rows(L, 262, 1728, data, [(0, 220, f"font-size:40px;font-weight:700;color:{INK}"), (240, 300, ""), (560, 540, ""), (1120, 608, "")], 140)
o.append(lab(L, 612, "소금이 없으면 두 줄이 똑같아져요.", RED, 40, order=1))
o.append(lab(L, 682, "a의 비밀번호를 맞히면 c의 비밀번호도 알게 되고, 흔한 비밀번호의 해시를 미리 적어 둔 표로도 찾아져요.", INK, 32, order=1))
o.append(lab(L, 790, "소금은 비밀이 아니에요. 해시 옆에 그대로 적어 둬요.", OR, 40, order=2))
o.append(lab(L, 860, "사람마다 달라서, 맞히려면 한 사람씩 처음부터 다시 계산해야 해요.", INK, 32, order=2))
W("salt", o, "비밀번호가 같아도 저장한 글은 사람마다 달라요. a와 똑같은 비밀번호로 사용자 c를 하나 더 만들어 봤어요. 해시가 전혀 달라요. 저장할 때마다 무작위 글자를 하나 만들어 비밀번호와 함께 계산하기 때문이에요. 이 글자를 소금, 영어로 salt라고 해요. 소금이 없으면 비밀번호가 같은 사람은 해시도 같아서, 한 명을 맞히면 여러 명이 뚫려요. 소금은 로그인할 때 다시 써야 하니까 해시 옆에 그대로 적어 둬요. 숨기는 값이 아니라 사람마다 다르게 만드는 값이에요. " + RUN)

o = [sec("scrypt")] + head(EB5, "scrypt는 일부러 느리게 계산해요", GR)
pw = STAGES["start/password.mjs"].split("\n")
o.append(codebox("password.mjs", [(i, t) for i, t in enumerate(pw, 1)], L, 196, 1270, 26, fid="c-sc", hot={3: OR, 6: (BL, 1), 7: (GR, 1), 12: (GR, 2), 13: (PUR, 2)}))
sy = lambda k: 196 + 76 + (k - 1) * lh(26)
o.append(lab(1420, sy(3) - 6, "계산을 무겁게 하는 정도", OR, 30))
o.append(lab(1420, sy(6) - 6, "소금을 새로 만들고", BL, 30, order=1))
o.append(lab(1420, sy(7) + 2, "비밀번호와 섞어요", GR, 30, order=1))
o.append(lab(1420, sy(12) - 6, "저장한 소금으로<br>다시 계산해서 견줘요", GR, 30, order=2))
o.append(lab(L, 864, "한 번 계산하는 데 sha256은 0.04밀리초, 이 설정의 scrypt는 161밀리초가 걸렸어요.", INK, 38, order=3))
o.append(lab(L, 930, "로그인 한 번은 괜찮지만, 수억 개를 넣어 보며 맞히려는 사람에게는 아주 오래 걸려요.", SUB, 34, order=3))
W("scrypt", o, "scrypt는 비밀번호를 저장하려고 만든 해시예요. 서명에 쓴 sha256은 빨라서 비밀번호에는 맞지 않아요. 빠르면 흔한 비밀번호를 아주 많이 넣어 볼 수 있어요. COST의 세 숫자가 메모리와 계산을 얼마나 쓸지 정해요. 이 값은 OWASP가 적어 둔 조합 가운데 하나예요. Node의 기본값은 p가 1이라 이보다 가벼워요. 시간은 이 강의를 만든 맥에서 열 번 돌려 평균을 낸 값이라 컴퓨터마다 달라요. OWASP는 새로 만들 때 Argon2id를 먼저 권하고, 쓸 수 없으면 scrypt를 쓰라고 해요. 실제 앱에서는 로그인 서비스가 이 일을 맡아요.")

o = [sec("logout")] + head(EB5, "로그아웃해도 베껴 둔 쿠키는 기한까지 통해요", GR)
lo = ses("logout")
o.append(term(lo, L, 196, 1728, size=26, tid="t-lo", title="터미널"))
o.append(under(1, lo, 4, lo[4][1], L, 196, 26, T_OK))
o.append(under(2, lo, 6, '"userId":"a"', L, 196, 26, T_ERR))
o.append(lab(L, 590, "로그아웃은 브라우저에게 쿠키를 지우라고 부탁해요.", INK, 40, order=1))
o.append(lab(L, 656, "서버는 누구에게 쿠키를 줬는지 적어 두지 않아서, 서명과 기한이 맞으면 또 받아요.", RED, 36, order=2))
o.append(hair(L, 750, 1728))
o.append(lab(L, 780, "바로 끊으려면 서버가 로그인 목록을 갖고 요청마다 찾아봐야 해요.", INK, 38, order=3))
o.append(lab(L, 846, f'Firebase 3강의 {m("verifySessionCookie(값, true)", GR, 32)}에서 {m("true", GR, 32)}가 끊긴 로그인인지 묻는 일이에요.', INK, 34, order=3))
W("logout", o, "로그아웃은 내 브라우저의 쿠키만 지워요. 로그아웃하면 서버가 Max-Age=0인 쿠키를 보내고 브라우저는 쿠키를 지워요. 그래서 a.txt로 다시 보내면 401이에요. 그런데 로그아웃하기 전에 베껴 둔 copy.txt로 보내면 여전히 a의 주문이 나와요. 서명도 맞고 기한도 남았으니까요. 우리 서버는 아무것도 적어 두지 않아서 이 쿠키가 로그아웃한 쿠키인지 몰라요. 서버에 로그인 목록을 두고 요청마다 찾아보면 바로 끊을 수 있어요. 대신 요청마다 한 번 더 찾아야 해요. OWASP는 로그아웃하면 서버에서도 끊으라고 해요. Firebase 3강에서 두 번째 인자로 true를 넘기는 까닭이 이거예요. " + RUN)

# ---------- part 6 ----------
EB6 = "6. 실제 앱에서는"
o = [sec("lacks")] + head(EB6, "이 서버는 연습용이에요. 그대로 올리지 않아요", SUB)
data = [["비밀번호를 만 번 넣어 봐도 안 막아요", "로그인 시도 횟수 제한"], ["비밀번호를 잊으면 방법이 없어요", "이메일 확인과 비밀번호 재설정"], ["비밀번호가 새면 그대로 뚫려요", "2단계 인증"], ["로그아웃한 쿠키를 바로 못 끊어요", "서버의 로그인 목록"], ["SameSite 하나로만 막아요", "CSRF 토큰"]]
o += [lab(L, 206, "login-lab에 없는 것", GRAY, 28), lab(L + 980, 206, "실제 앱에 필요한 것", GRAY, 28)]
o += rows(L, 254, 1728, data, [(0, 950, f"font-size:36px;font-weight:700;color:{INK}"), (980, 748, f"font-size:36px;color:{SUB}")], 104)
o.append(lab(L, 806, "하나하나 직접 만들면 빠뜨리기 쉬워요. 검증된 로그인 서비스에 맡겨요.", INK, 40, order=1))
o.append(lab(L, 876, "그래도 남의 주문을 막는 일은 서비스가 대신 못 해요. 어느 주문이 누구 것인지는 내 앱만 알아요.", RED, 34, order=1))
o.append(progress(6))
W("lacks", o, "오늘 만든 서버는 원리를 보려고 만든 거예요. 인터넷에 올리려면 더 필요한 것이 많아요. 비밀번호를 여러 번 틀리면 막기, 비밀번호 재설정, 2단계 인증, 로그인 목록, CSRF 토큰 같은 것들이에요. 이런 것은 직접 만들지 말고 Supabase Auth나 Firebase Auth처럼 여러 사람이 검증한 도구를 써요. 그런데 도구가 대신 못 하는 일이 하나 있어요. 2번 주문이 누구 것인지는 우리 앱만 알아요. 4파트에서 한 주인 확인은 어떤 도구를 쓰더라도 우리가 적어야 해요.", ("real", "실제 앱에서는"))

o = [sec("map")] + head(EB6, "이름은 달라도 하는 일은 같아요", SUB)
data = [["쿠키 만들기", m("sessionCookie(id)", INK, 28), "로그인하면 라이브러리가 넣어 줘요", m("createSessionCookie", BL, 28)],
        ["누구인지 알아내기", m("getUser(req)", INK, 28), m("getClaims()", BL, 28), m("verifySessionCookie", BL, 28)],
        ["주인 확인", m("order.userId !== user", INK, 28), m("where user_id = $1", TEAL, 28), m('"userId", "==", user.uid', TEAL, 28)],
        ["사장님 확인", m("ADMIN_USER_ID", INK, 28), m("ADMIN_USER_ID", TEAL, 28), "Firebase 4강에서 배워요"],
        ["비밀번호 저장", m("scryptSync", INK, 28), "Supabase가 맡아요", "Firebase가 맡아요"]]
for x_, t in ((0, ""), (360, "login-lab"), (840, "Supabase 3강"), (1310, "Firebase 3강")):
    if t:
        o.append(lab(L + x_, 206, t, GRAY, 30))
o += rows(L, 258, 1728, data, [(0, 350, f"font-size:33px;font-weight:700;color:{INK}"), (360, 460, ""), (840, 460, f"font-size:27px;color:{SUB}"), (1310, 418, f"font-size:28px;color:{SUB}")], 112)
o.append(lab(L, 850, "셋째 줄과 넷째 줄은 어느 쪽에서도 우리가 직접 적어요.", TEAL, 40, order=1))
W("map", o, "오늘 만든 함수가 뒤에서 어떤 이름으로 나오는지 짝을 지었어요. Supabase 3강의 getClaims는 쿠키 속 토큰의 서명을 확인한 뒤 사용자 번호를 돌려줘요. 우리의 readToken이 하던 일이에요. 서명을 확인하지 않고 쿠키에 적힌 값을 그대로 돌려주는 getSession을 서버에서 쓰지 말라고 하는 까닭도 2파트에서 봤어요. Firebase 3강에서는 verifySessionCookie가 같은 일을 해요. 비밀번호 저장은 두 서비스가 맡아요. 셋째와 넷째 줄은 우리가 적어야 하고, 빠뜨려도 오류가 나지 않아서 더 조심해야 해요.")

o = [sec("mine")] + head(EB6, "내 앱도 이 세 가지를 직접 쳐 봐요", SUB)
data = [[f'<span style="color:{BL};font-weight:900">1</span>', "쿠키 없이 보내요", m(f"curl -i {URL}/orders/1", INK, 30), m("401", RED, 44)],
        [f'<span style="color:{TEAL};font-weight:900">2</span>', "a로 로그인해 b의 번호를 넣어요", m(f"curl -i -b a.txt {URL}/orders/2", INK, 30), m("404", RED, 44)],
        [f'<span style="color:{TEAL};font-weight:900">3</span>', "손님으로 사장님 주소를 열어요", m(f"curl -i -b a.txt {URL}/orders", INK, 30), m("403", RED, 44)]]
o += rows(L, 220, 1728, data, [(0, 90, "font-size:52px"), (100, 560, f"font-size:36px;font-weight:700;color:{INK}"), (680, 880, ""), (1590, 138, "")], 130)
o.append(lab(L, 660, "계정을 두 개 만들어 두고 서로의 번호를 넣어 보는 것이 가장 빨라요.", INK, 40, order=1))
o.append(lab(L, 734, "보기만 하지 말고 고치기와 지우기 주소에도 같은 요청을 보내 봐요.", INK, 36, order=1))
o.append(lab(L, 800, "AI가 만든 코드에도 똑같이 해 봐요. 로그인은 되는데 주인 확인이 빠진 코드도 오류 없이 돌아가요.", INK, 34, order=1))
W("mine", o, "앞으로 만드는 앱마다 이 세 가지를 쳐 봐요. 계정이 하나뿐이면 남의 것이 보이는지 알 수 없으니까 꼭 두 개를 만들어요. 주소 이름은 앱마다 다르지만 순서는 같아요. PATCH와 DELETE에도 보내 봐요. 보기는 막았는데 고치기를 안 막은 경우가 많이 생겨요. AI에게 로그인 붙은 앱을 만들어 달라고 하면 화면은 잘 나와요. 주인 확인이 빠져도 오류가 나지 않으니 직접 남의 번호를 넣어 봐야 알아요. 다음 강의부터는 19강의 카페 앱에 Supabase를 붙여요.")

# ---------- summary ----------
EB7 = "정리"
o = [sec("trouble")] + head(EB7, "막히면 화면에 나온 글을 왼쪽에서 찾아요", RED)
tr = [("Error: SESSION_SECRET이 없어요", ".env를 안 읽고 켰어요", "--env-file=.env를 붙여요"),
      ("node: .env: not found", ".env를 아직 안 만들었어요", "키 만드는 명령부터 쳐요"),
      ("EADDRINUSE ... :4100", "서버가 이미 켜져 있어요", "먼저 켠 터미널에서 Ctrl+C"),
      ("curl: (7) Failed to connect", "서버가 꺼졌어요", "서버 터미널의 오류를 봐요"),
      ("ENOENT ... open 'users.json'", "사용자를 안 만들었어요", "node add-user.mjs a pw-a"),
      ("자꾸 로그인해 주세요가 나와요", "옛 쿠키이거나 기한이 지났어요", "다시 로그인해요")]
o += [lab(L, 212, "보이는 것", GRAY, 26), lab(L + 700, 212, "까닭", GRAY, 26), lab(L + 1230, 212, "할 일", GRAY, 26)]
data = [[(f'<span style="font-size:32px;font-weight:700;color:{INK}">{e(q_)}</span>' if q_.startswith("자꾸") else m(q_, RED, 28)), e(a_), e(c_)] for q_, a_, c_ in tr]
o += rows(L, 260, 1728, data, [(0, 690, ""), (700, 520, f"font-size:30px;color:{SUB}"), (1230, 498, f"font-size:30px;font-weight:700;color:{INK}")], 112, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 100), kind="rise")
W("trouble", o, "막혔을 때 화면에 나온 글을 왼쪽 칸에서 찾아요. 넷째 줄은 curl 쪽에서 보이는 글이고, 까닭은 서버를 켠 터미널에 있어요. 다섯째 줄이 나오면 서버가 멈춰요. --watch로 켰으면 Waiting for file changes가 보이니 사용자를 만든 다음 Ctrl+C로 끄고 다시 켜요. 마지막 줄은 쿠키 모양을 바꾼 뒤에 자주 나와요. 2파트에서 받은 쿠키에는 서명이 없어서 3파트의 서버가 받지 않아요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:72px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
groups = [("누구인지", BL, [("401", "로그인하지 않았어요"), ("이름.기한.서명", "고치면 서명이 안 맞아요"), ("SESSION_SECRET", ".env에 두고 서버만 읽어요"), ("scryptSync(pw, salt, ...)", "되돌릴 수 없게 저장해요")]),
          ("해도 되는지", TEAL, [("403", "누구인지 알지만 안 돼요"), ("404", "있다는 것도 숨기고 싶을 때"), ("order.userId !== user", "주문의 주인을 견줘요"), ("user !== ADMIN_USER_ID", "사장님만 지나가요")]),
          ("쿠키 설정", GR, [("Max-Age=3600", "한 시간 뒤 지워요"), ("HttpOnly", "스크립트가 못 읽어요"), ("SameSite=Lax", "다른 사이트의 폼에는 안 실어요"), ("Secure", "https로만 보내요")])]
for i, (t, c, rr) in enumerate(groups):
    x = L + i * 600
    if i:
        o.append(hair(x - 32, 190, 2, h=590))
    o.append(lab(x, 186, e(t), c, 40))
    for j, (k, d) in enumerate(rr):
        o.append(lab(x, 268 + j * 130, e(k), INK, 30, mono=True))
        o.append(lab(x, 314 + j * 130, e(d), SUB, 28))
o.append(hair(L, 816, 1728))
o.append(lab(L, 846, "손님이 보낸 글은 서버만 아는 것과 맞춰 본 다음에 믿어요.", INK, 38))
o.append(lab(L, 912, "로그인을 붙인 뒤에는 남의 번호를 꼭 한 번 넣어 봐요.", INK, 38))
W("cheatsheet", o, "왼쪽은 누구인지 묻는 일, 가운데는 해도 되는지 묻는 일, 오른쪽은 쿠키를 지키는 설정이에요. 왼쪽은 실제 앱에서 도구가 많이 맡아 줘요. 오른쪽은 도구마다 기본값이 달라서 DevTools에서 한 번 확인해요. 가운데는 우리 코드에 직접 적어야 해요. 아래 두 줄만 기억해도 남의 주문이 새는 일은 대부분 막아요.")

# ---------- toc (page numbers from ORDER) ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [(BL, "주소에 적힌 이름", "로그인과 권한이라는 두 문, ?user=a를 믿는 서버", "two", "trust"),
         (OR, "로그인과 쿠키", "Set-Cookie와 Cookie, 401, 쿠키의 이름을 고쳐 남이 되기", "form", "forge"),
         (PUR, "서명 붙이기", "HMAC, 기한, .env의 비밀 키, JWT", "hmac", "jwt"),
         (TEAL, "권한 확인", "남의 주문 열어 보기, 주인 확인, 403과 404, 사장님", "open", "order"),
         (GR, "쿠키와 비밀번호 지키기", "HttpOnly, SameSite, Secure, scrypt, 로그아웃의 한계", "attrs", "logout"),
         (SUB, "실제 앱에서는", "이 서버에 없는 것, Supabase와 Firebase의 같은 일", "lacks", "mine")]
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
t.append(lab(L, 944, f"{page['prep']}쪽에서 폴더를 준비해요. {page['trouble']}쪽은 막힐 때 보는 표, {page['cheatsheet']}쪽은 한 장 요약이에요.", INK, 32))
RECTS.clear()
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('1파트부터 3파트까지는 누구인지 알아내는 방법을 세 번 바꿔요. 바꿀 때마다 먼저 뚫어 보고 막아요. 4파트가 오늘 가장 중요한 부분이에요. 로그인이 멀쩡한데도 남의 주문이 보이는 장면을 보고 막아요. 5파트는 쿠키와 비밀번호를 지키는 설정이고, 6파트에서는 실제 앱의 도구와 짝을 지어요. 시간이 모자라면 5파트의 비밀번호 세 장은 집에서 봐도 돼요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T09:00:00Z"}, "lists": "css", "title": "로그인과 권한", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
