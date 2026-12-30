"""Generates every slide of the encapsulation deck (27) and slides/deck.json.

Story: the Member class from chapters 24 to 26 lets anyone write kim.points = 100. Part 2 puts one underscore on the
attribute (_points): a convention that Python does not enforce. Part 3 uses two underscores on a Secret's password: Python
renames it to _Secret__password, so mypass.__password fails but mypass._Secret__password still reads it. Part 4 adds a
getter and a setter that checks the value, then writes the same with @property and @password.setter. Part 5 collects the
usual traps, part 6 is a Member whose points stop at 10 and an admin password that changes only with the old one.
Every cell and output comes from tools/demo.sh (tools/run_nb.py runs the cells with the project kernel).

Layout rules (Stageshow skill and tools/DESIGN.md): one focal object per slide (the code cell at 30px, pictures smaller),
terms beside the code line as leader tags, said once, no empty bands, fixes drawn in place, values that change move.
Highlights (tools/HIGHLIGHT.md): SLAM and shine on the cover, value change, WIPE arrows with DELAY labels, line spotlight,
DIM steps, pen ring, one shake, code-output links, code morph (name mangling, getter to property, fix), fly, cursor on the
lab, run band, spotlight rows, MARK color pairs, pen box, pulse, COUNT, STAGGER lists. No typing effect.
Usage: python3 tools/gen.py slides
"""

import html, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import (spot, spot_off, cursor, cursor_off, ring, box, underline, lspot, lspot_off, run, run_off, text,  # noqa: E402
                       link, _svg, pulse, shake, shine, grow, COUNT, SLAM, STAGGER, DIM, DELAY, WIPE, MARK, MORPH, MORPH_FROM, tok)

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
JP = "#B8560F"          # Jupyter, same as chapters 09 and 10
SEL = "#2F7DE1"         # selected cell bar, like VS Code's focus color
NB = "basics.ipynb"
K1, K1BG = "#1E5FA8", "#E5EEF8"
K2, K2BG = "#A0620A", "#F7EEDD"
K3, K3BG = TEAL, "#E2F2F3"
K4, K4BG = "#A23B72", "#F6E7EF"
K5, K5BG = RED, "#F8E6E6"
K6, K6BG = PUR, "#ECE7F8"
BR, BRBG = "#9A5B13", "#FBF0E0"      # an object
MD, MDBG = "#5B4636", "#EFE8DF"      # the class
CR, CRBG = "#2F7D6B", "#E3F2EE"      # child class
W_ = "#E6E9EF"


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


# geometricPrecision: exact glyph widths (0.6em), so tints, frames and underlines stay on their letters on every screen
def sec(sid, transition="fade", bg="#F6F5F1"):
    return f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};text-rendering:geometricPrecision;font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">'


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


def at(order, anim="rise"):
    return f' data-build-in="{anim} order {order}"' if order else ""


def caption(text, top=944, order=None):
    a = at(order) if order else ' data-build-in="rise"'
    return p(f"position:absolute;left:96px;top:{top}px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{INK}", text, ' id="caption"' + a)


def num(i, color, size=56, extra=""):
    return p(f"width:{size + 16}px;height:{size + 16}px;flex:none;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.6:.0f}px;font-weight:900;line-height:{size + 16}px;text-align:center;{extra}", str(i))


def kbd(text, size=30, color=INK):
    caps = [p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.2;white-space:nowrap;color:{color};background:#FFFFFF;border:2px solid #C9CED8;border-bottom-width:5px;border-radius:10px;padding:6px 14px", e(k)) for k in text.split("+")]
    plus = p(f"font-size:{size * 0.8:.0f}px;font-weight:700;color:{GRAY}", "+")
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px">' + plus.join(caps) + '</div>'


# ---------- notebook cell, drawn at CFS[0] px ----------
CFS = [30]
HL = {"run": "rgba(31,138,76,0.16)", "skip": "rgba(106,113,128,0.18)", "err": "rgba(163,49,49,0.14)", "mark": "rgba(36,89,201,0.14)"}
HLT = {"run": GR, "skip": GRAY, "err": RED, "mark": BL}


def LHf():
    return CFS[0] * 1.45


def cell(c, left, top, w, attrs="", gut=True):
    """A Jupyter cell: [n] gutter, the code in a white box, then the output lines. Text starts at left+105."""
    fs, lines, n = CFS[0], c.get("lines", [""]), c.get("n")
    o = [f'<div id="{c["id"]}"{attrs or c.get("attrs", "")} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:column;gap:10px">']
    bar = f'<div style="width:7px;flex:none;border-radius:4px;background:{SEL}"></div>'
    gutter = p(f"width:58px;flex:none;font-family:{MONO};font-size:22px;color:{GRAY};text-align:right;padding-top:12px", (f"[{n}]" if n else "") if gut else "")
    txt = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{INK}", e(l) if l else "&#160;") for l in lines)
    box_ = f'<div style="flex:1;position:relative;background:#FFFFFF;border:2px solid {LINE};border-radius:10px;padding:8px 18px 8px;display:flex;flex-direction:column">{txt}</div>'
    o.append(f'<div style="display:flex;flex-direction:row;gap:10px;align-items:stretch">{bar}{gutter}{box_}</div>')
    if c.get("out"):
        col = lambda l: RED if c.get("err") and re.match(r"[A-Za-z]+(Error|Interrupt)", l) else INK
        oid = lambda j: f' id="{c["oid"]}"' if c.get("oid") and j == 0 else ""
        o.append(''.join(p(f"margin-left:85px;padding:0 20px;font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{col(l)}", e(l) if l else "&#160;", oid(j)) for j, l in enumerate(c["out"])))
    o.append('</div>')
    return o


def cell_h(c):
    return 20 + len(c.get("lines", [""])) * LHf() + len(c.get("out", [])) * (LHf() + 10)


def hl(left, top, w, i, n=1, kind="run", order=1, anim="fade"):
    """Tints code lines i..i+n-1 of a cell drawn at (left, top) with width w."""
    y = top + 10 + i * LHf()
    return f'<div{at(order, anim)} style="position:absolute;left:{left + 87}px;top:{y:.2f}px;width:{w - 89}px;height:{n * LHf():.2f}px;background:{HL[kind]};border-radius:6px"></div>'


def ly(top, i):
    """Center y of code line i in a cell drawn at top."""
    return top + 10 + i * LHf() + LHf() / 2


def oy(top, n, j):
    """Center y of output line j of a cell with n code lines."""
    return top + 20 + n * LHf() + 10 + j * (LHf() + 10) + LHf() / 2


def tw(s, fs=None):
    """Rendered width of a code string: Hangul is about one em, the rest 0.6 em."""
    f = fs or CFS[0]
    return sum(f * (1.0 if '가' <= ch <= '힣' else 0.6) for ch in s)


def tx(left, lines, gap=36):
    """x just right of the longest of the given lines (code or output) of a cell at left."""
    return int(left + 105 + max(tw(l) for l in lines) + gap)


def tag(x, y, text, color, order=None, size=28, lead=True, anim="fade", w=None, ex=""):
    """A leader label '← text' centred on y. No box."""
    ws = f"width:{w}px;white-space:pre-line;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x}px;top:{y - size * 0.725:.0f}px;{ws}font-size:{size}px;font-weight:700;line-height:1.45;color:{color}", ("← " if lead else "") + e(text), at(order, anim) + ex)


def bracket(x, y1, y2, color, order=None):
    """A thin ] bracket from y1 to y2, for a tag that covers several lines."""
    return f'<div{at(order, "fade")} style="position:absolute;left:{x}px;top:{y1:.0f}px;width:14px;height:{y2 - y1:.0f}px;border:4px solid {color};border-left:none;border-radius:0 8px 8px 0"></div>'


def src(sid, x, y, w, h):
    """An invisible box that a fly build starts from (usually a spot on a code line)."""
    return f'<div id="{sid}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px"></div>'


def arrow(w=60, color="#C9CED8"):
    return f'<x-shape kind="arrow-right" style="width:{w}px;height:30px;flex:none;background:{color}"></x-shape>'


def harrow(left, top, w, color="#C9CED8", attrs="", rot=0):
    r = f"transform:rotate({rot}deg);" if rot else ""
    return f'<x-shape{attrs} kind="arrow-right" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:30px;{r}background:{color}"></x-shape>'


def fix(left, top, bad, good, order, size=30, w=1728, mark=None):
    """The wrong line struck through, an arrow, the right line, on one row.
    mark=(start, end, order): those characters of the right line get a tint that fades in (MARK) on that step."""
    gd = e(good)
    if mark:
        a0, a1, mo = mark
        gd = e(good[:a0]) + f'<span{MARK(mo)} style="background:#FFE08A;border-radius:6px">{e(good[a0:a1])}</span>' + e(good[a1:])
    return (f'<div{at(order)} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
            + p(f"font-size:{size}px;font-weight:900;color:{RED}", "✕")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + arrow(70)
            + p(f"font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:#E6F4EC;border:3px solid {GR};border-radius:14px;padding:6px 20px;white-space:pre", gd) + '</div>')


def fixv(left, top, w, bad, good, order, size=26, label=None):
    """The same fix stacked: the wrong line struck through, the right line under it."""
    lab = p(f"font-size:26px;font-weight:700;color:{GR}", e(label)) if label else ""
    badrow = (f'<div style="display:flex;flex-direction:row;align-items:center;gap:16px">' + p(f"width:30px;flex:none;font-size:{size}px;font-weight:900;color:{RED}", "✕")
              + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad)) + '</div>') if bad else ""
    return (f'<div{at(order)} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:column;gap:14px">' + lab + badrow
            + '<div style="display:flex;flex-direction:row;align-items:center;gap:16px">' + p(f"width:30px;flex:none;font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:#E6F4EC;border:3px solid {GR};border-radius:14px;padding:6px 18px;white-space:pre", e(good)) + '</div></div>')


# ---------- class pictures (shared look with chapters 24 and 25) ----------
def over(left, top, i, pre, txt, color, order, fs=None):
    """Code text drawn exactly over line i of a cell at (left, top), starting after the characters pre.
    With MARK the color fades in on its step; before that it reads as the plain line under it."""
    f = fs or CFS[0]
    return p(f"position:absolute;left:{left + 105 + tw(pre, f):.1f}px;top:{top + 10 + i * LHf():.1f}px;font-family:{MONO};font-size:{f}px;line-height:1.45;white-space:pre;color:{color}",
             e(txt), MARK(order))


def clink(order, left, top, n, i, j, code, out, X, color=BL):
    """A pen curve from the end of code line i to the end of output line j of a cell with n code lines.
    It bows out to x = X, right of every line it passes, so it never crosses text."""
    x1, y1 = left + 105 + tw(code) + 14, ly(top, i)
    x2, y2 = left + 105 + tw(out) + 14, oy(top, n, j)
    return _svg(order, f'<path d="M{x1:.0f},{y1:.0f} C{X:.0f},{y1:.0f} {X:.0f},{y2:.0f} {x2:.0f},{y2:.0f}"/>', color, 4)


def mfix(left, top, sid, bad, good, order, size=30, label=None):
    """A fix drawn as a code morph: the wrong line (pieces from tok()) changes into the right one in place.
    bad and good are lists of (key or None, text). The PDF shows only the right line."""
    def body(parts, col):
        return "".join(tok(k, e(t)) if k else f'<span style="display:inline-block">{e(t)}</span>' for k, t in parts)
    st = f"position:absolute;left:{left + 60}px;top:{top}px;font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.5;white-space:pre;padding:6px 20px;border-radius:14px;border:3px solid"
    o = [p(f"position:absolute;left:{left}px;top:{top + 10}px;font-size:{size}px;font-weight:900;color:{RED}", "✕", at(order - 1, "fade")),
         p(f"{st} transparent;color:{RED}", body(bad, RED), f' id="{sid}"' + at(order - 1, "fade") + MORPH_FROM()),
         p(f"position:absolute;left:{left}px;top:{top + 10}px;font-size:{size}px;font-weight:900;color:{GR};background:#F6F5F1", "✓", at(order, "fade")),
         p(f"{st} {GR};color:{INK};background:#E6F4EC", body(good, INK), MORPH(order, sid))]
    if label:
        o.insert(0, p(f"position:absolute;left:{left}px;top:{top - 46}px;font-size:26px;font-weight:700;color:{GR}", e(label), at(order, "fade")))
    return "".join(o)


def obj(name, rows, left, top, w=440, color=BR, bg=BRBG, cls="Product", attrs="", sid=None, rh=60, empty=None, fs=28, vid=None, kw="44%"):
    """An object as a card: its name on a band, one line per attribute.
    rows: (attribute, value) or (attribute, value, row background). value None draws an empty dashed slot."""
    idp = f' id="{sid}"' if sid else ""
    vid = vid or {}
    o = [f'<div{idp}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;background:{CARD};border:3px solid {color};border-radius:26px;display:flex;flex-direction:column;overflow:hidden">'
         + f'<div style="height:66px;flex:none;background:{color};display:flex;flex-direction:row;align-items:center;padding:0 24px;gap:14px">'
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:#FFFFFF", e(name))
         + '<div style="flex:1"></div>' + p(f"font-size:22px;font-weight:700;color:#FFFFFF;opacity:.9;white-space:nowrap", e(cls)) + '</div>'
         + '<div style="padding:14px 20px;display:flex;flex-direction:column;gap:8px">']
    if not rows:
        o.append(p(f"height:{rh}px;font-size:26px;color:{GRAY};line-height:{rh}px;text-align:center", e(empty or "아직 아무것도 없어요")))
    for r in rows:
        k, v = r[0], r[1]
        rb = r[2] if len(r) > 2 else bg
        miss = v is None
        o.append(f'<div style="height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:14px;border-radius:12px;background:{"#FFFFFF" if miss else rb};border:2px {"dashed" if miss else "solid"} {RED if miss else LINE};padding:0 18px">'
                 + p(f"width:{kw};flex:none;font-family:{MONO};font-size:{fs - 4}px;font-weight:700;color:{RED if miss else SUB};white-space:nowrap", e(k))
                 + p(f"flex:1;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{RED if miss else INK};white-space:nowrap", e("없음" if miss else v), vid.get(k, "")) + '</div>')
    o.append('</div></div>')
    return "".join(o)


def obj_h(n, rh=60):
    return 66 + 28 + max(n, 1) * rh + (max(n, 1) - 1) * 8 + 6


def mold(left, top, w, title, lines, attrs="", color=MD, bg=MDBG, fs=30, tfs=34, sid=None, h=None):
    """A class: a thick dashed frame, the class line on top, what it holds inside."""
    idp = f' id="{sid}"' if sid else ""
    hh = f"height:{h}px;" if h else ""
    body = "".join(p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.5;color:{INK};white-space:pre", e(l) if l else "&#160;") for l in lines)
    return (f'<div{idp}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;{hh}background:{bg};border:6px dashed {color};border-radius:30px;padding:24px 34px;display:flex;flex-direction:column;gap:10px">'
            + '<div style="display:flex;flex-direction:row;align-items:center;gap:14px">' + p(f"font-size:22px;font-weight:700;color:#FFFFFF;background:{color};border-radius:10px;padding:4px 14px", "클래스")
            + p(f"font-family:{MONO};font-size:{tfs}px;font-weight:700;color:{color};white-space:pre", e(title)) + '</div>'
            + f'<div style="display:flex;flex-direction:column">{body}</div></div>')


def mold_h(n, fs=30, tfs=34):
    """Height of mold() with n body lines (6px border twice, 24px padding twice, title row, gap)."""
    return 12 + 48 + max(tfs * 1.4, 40) + 10 + n * fs * 1.5


def seg(parts, size=40):
    return p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.5;color:#E6E9EF;white-space:pre",
             "".join(f'<span style="color:{c}">{e(t)}</span>' for t, c in parts))


def rows_list(left, top, w, rows, widths, order0=1, rh=78, head_=None, fs=28, colors=None, anim="rise"):
    """A light table: gray header over a dark rule, rows split by thin rules, no boxes.
    Cells that look like code use the mono font. colors: optional color per column."""
    o = []
    y = top
    if head_:
        o.append(f'<div style="position:absolute;left:{left}px;top:{y}px;width:{w}px;height:52px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:3px solid {INK}">'
                 + "".join(p(f"width:{cw}px;flex:none;font-size:26px;font-weight:700;color:{(colors[k] if colors and colors[k] else GRAY)};white-space:nowrap", e(c)) for k, (c, cw) in enumerate(zip(head_, widths))) + '</div>')
        y += 52
    for i, r in enumerate(rows):
        cells_ = ""
        for k, (c, cw) in enumerate(zip(r, widths)):
            code = k > 0 and (re.fullmatch(r"[ -~]+", c) is not None or re.search(r'[A-Za-z_]\.|[\[\]"=(]', c) is not None)
            cells_ += p(f"width:{cw}px;flex:none;font-family:{MONO if code else SANS};font-size:{fs}px;font-weight:{700 if (k == 0 or code) else 500};color:{SUB if k == 0 else INK};white-space:pre", e(c))
        o.append(f'<div id="row-{top}-{i}"{at(order0 + i if order0 else None, anim)} style="position:absolute;left:{left}px;top:{y + i * rh}px;width:{w}px;height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">{cells_}</div>')
    return o


def finish(parts, toc_note, title):
    page = {sid: i + 1 for i, sid in enumerate(ORDER)}
    t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};text-rendering:geometricPrecision;font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
         f'<h2 style="position:absolute;left:96px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
    t.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
    for i, (c, h, s, a, b) in enumerate(parts):
        y = 212 + i * 118
        t.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:118px;display:flex;flex-direction:row;align-items:center;gap:36px;border-bottom:2px solid {LINE}">'
                 + p(f"width:60px;flex:none;font-size:56px;font-weight:900;color:{c}", str(i + 1))
                 + p(f"width:400px;flex:none;font-size:38px;font-weight:700;color:{INK}", e(h))
                 + p(f"flex:1;font-size:28px;color:{SUB}", e(s))
                 + p(f"width:130px;flex:none;text-align:right;font-size:28px;font-weight:700;color:{GRAY}", f"{page[a]}–{page[b]}쪽") + '</div>')
    t.append('</div>')
    t.append(p(f"position:absolute;left:96px;top:944px;width:1728px;font-size:28px;color:{SUB}", f"{page['ready']}쪽은 노트북 준비, {page['trouble']}–{page['cheatsheet']}쪽은 막힐 때와 한 장 요약이에요."))
    with open(os.path.join(OUT, "toc.html"), "w") as f:
        f.write("\n".join(t) + f"\n<aside>{e(toc_note)}</aside>\n</section>\n")
    deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-11-09T06:00:00Z"}, "lists": "css", "title": title, "order": ORDER,
            "sections": SECTIONS,
            "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                      "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
            "designSystems": []}
    with open(os.path.join(OUT, "deck.json"), "w") as f:
        json.dump(deck, f, ensure_ascii=False, indent=2)
    print(len(ORDER), "slides")


def cover(lines, h1, sub, note, accent="#F2B27A", h1size=92):
    cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};text-rendering:geometricPrecision;font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
           f'<p style="font-size:28px;font-weight:700;color:{accent};letter-spacing:2px">풀스택 AI/AX 엔지니어 · 파이썬 프로그래밍 16강</p>',
           f'<h1{SLAM(1)} style="font-size:{h1size}px;font-weight:900;line-height:1.1;color:#F6F5F1">{h1}</h1>',
           f'<p style="font-size:40px;line-height:1.4;color:#BFC6D4">{sub}</p>']
    cov.append('<div id="cov-code" style="position:absolute;left:880px;top:290px;width:920px;height:500px;background:#252B36;border-radius:24px;padding:44px 52px;display:flex;flex-direction:column;justify-content:center;gap:16px">')
    for line, c in lines:
        cov.append(p(f"font-family:{MONO};font-size:32px;font-weight:700;line-height:1.45;color:{c};white-space:pre", e(line) if line else "&#160;"))
    cov.append('</div>')
    cov.append(shine(1, "cov-code"))
    W("cover", cov, note, ("intro", "들어가기"))
    ORDER.append("toc")
T = 210          # top of the content under the title


def lines_y(top, n):
    """Top and bottom y of n code lines starting at line i, for brackets: returns function i -> (y1, y2)."""
    return lambda i, k=1: (top + 10 + i * LHf() + 4, top + 10 + (i + k) * LHf() - 4)


def out_span(top, n, j, k=1):
    return (oy(top, n, j) - LHf() / 2 + 2, oy(top, n, j + k - 1) + LHf() / 2 - 2)


def chip(text, color, bg, fs=28, dashed=False, extra=""):
    bd = f"3px {'dashed' if dashed else 'solid'} {color}"
    return p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.3;color:{INK};background:{bg};border:{bd};border-radius:14px;padding:8px 20px;white-space:pre;{extra}", e(text))


def slot_row(left, top, label, items, order, lw=360, w=200, h=72, fs=26):
    """A row of parameter slots: items are (text, kind) with kind slot|auto|extra|value|missing."""
    sty = {"slot": (MD, MDBG, "solid", INK), "auto": (GR, "#E6F4EC", "solid", INK), "extra": (RED, K5BG, "solid", RED),
           "value": (BR, BRBG, "solid", INK), "missing": (RED, CARD, "dashed", RED)}
    o = [f'<div{at(order)} style="position:absolute;left:{left}px;top:{top}px;display:flex;flex-direction:row;align-items:center;gap:16px">'
         + p(f"width:{lw}px;flex:none;font-size:28px;font-weight:700;color:{SUB};white-space:nowrap", e(label))]
    for text, kind in items:
        c, b, ds, tc = sty[kind]
        o.append(p(f"width:{w}px;height:{h}px;flex:none;border:3px {ds} {c};background:{b};border-radius:14px;font-family:{MONO if text.isascii() else SANS};font-size:{fs}px;font-weight:700;line-height:{h - 6}px;text-align:center;color:{tc};white-space:nowrap", e(text)))
    o.append('</div>')
    return "".join(o)



CD, CDBG = "#1E5FA8", "#E5EEF8"      # 회원 (Member)
SC, SCBG = "#3F4A63", "#E7EAF0"      # 비밀번호 (Secret)
EB1 = "1. 왜 필요한가"
EB2 = "2. 밑줄 하나 _"
EB3 = "3. 밑줄 두 개 __"
EB4 = "4. getter와 setter"
EB5 = "5. 오류와 함정"
EB6 = "6. 실습"


def table(left, top, w, rows, widths, mono=(0,), order0=None, rh=90, head_=None, fs=30, colors=None, anim="rise"):
    """A light table like rows_list, but the columns in mono are drawn in the code font."""
    o, y = [], top
    if head_:
        o.append(f'<div style="position:absolute;left:{left}px;top:{y}px;width:{w}px;height:52px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:3px solid {INK}">'
                 + "".join(p(f"width:{cw}px;flex:none;font-size:26px;font-weight:700;color:{GRAY};white-space:nowrap", e(c)) for c, cw in zip(head_, widths)) + '</div>')
        y += 52
    for i, r in enumerate(rows):
        cs = ""
        for k, (c, cw) in enumerate(zip(r, widths)):
            col = colors[k] if colors and colors[k] else (SUB if k == 0 and k not in mono else INK)
            cs += p(f"width:{cw}px;flex:none;font-family:{MONO if k in mono else SANS};font-size:{fs}px;font-weight:{700 if (k == 0 or k in mono) else 500};color:{col};white-space:pre", e(c))
        o.append(f'<div{at(order0 + i if order0 else None, anim)} style="position:absolute;left:{left}px;top:{y + i * rh}px;width:{w}px;height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">{cs}</div>')
    return o


def code_big(left, top, s, size=40, color=INK, attrs=""):
    return p(f"position:absolute;left:{left}px;top:{top}px;font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.3;white-space:pre;color:{color}", e(s), attrs)


def cell_bottom(top, c):
    return int(top + cell_h(c))


def spot_block(order, left, top, i, n, w=1728):
    return spot(order, left + 87, top + 10 + i * LHf() - 4, w - 89, n * LHf() + 8, pad=6, r=12, dim=0.55)


# ---------- cover ----------
cover([("class Secret:", "#C7B8F2"), ("    def __init__(self):", W_), ("        self.__password = 1234", "#F2C48D"), ("", W_),
       ("mypass = Secret()", W_), ("print(mypass._Secret__password)", "#8FD8DE"), ("# 1234", "#B8E8BE")],
      "캡슐화와<br>property", "값을 검사한 뒤에만<br>속성 바꾸기",
      "클래스를 다루는 네 번째 강의예요. 13강부터 15강까지 만든 상품과 회원 클래스는 밖에서 어떤 속성이든 바로 바꿀 수 있었어요. 이번에는 속성을 메서드로만 읽고 바꾸게 만들어요. 이 방법을 캡슐화라고 해요. 밑줄 하나, 밑줄 두 개, getter와 setter, property 순서로 배워요. 오른쪽 코드는 밑줄 두 개를 붙인 비밀번호를 밖에서 읽은 예예요. 왜 1234가 나오는지는 3파트에서 확인해요.", h1size=96)

# ---------- ready ----------
o = [sec("ready")] + head("들어가기", "앞 강의에서 배운 내용과 노트북 준비", JP)
o.append(f'<div{STAGGER(1)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for i, (a_, b_) in enumerate([("class, __init__, self, 메서드", "13강"), ("if로 검사한 뒤 상태를 바꾸는 메서드", "14강"), ("상속, 클래스 변수", "15강"), ("if, else", "6강"), ("딕셔너리 {키: 값}", "4강")]):
    o.append(f'<div style="position:absolute;left:96px;top:{230 + i * 120}px;width:760px;height:104px;display:flex;flex-direction:row;gap:24px;align-items:center;border-bottom:2px solid {LINE}">'
             + f'<x-icon name="CheckCircle" style="width:48px;height:48px;color:{GR}"></x-icon>'
             + p(f"flex:1;font-size:34px;font-weight:700;color:{INK}", e(a_))
             + p(f"font-size:30px;font-weight:700;color:{GRAY};white-space:nowrap", e(b_)) + '</div>')
o.append('</div>')
o.append(f'<div{STAGGER(2, 110)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
o.append(p(f"position:absolute;left:1000px;top:256px;font-size:36px;font-weight:700;color:{JP}", "노트북 다시 열기"))
steps_ = [p(f"font-size:32px;color:{INK}", "VS Code로 hello-uv 폴더 열기"),
          p(f"font-size:32px;color:{INK}", "탐색기에서") + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{JP}", NB) + p(f"font-size:32px;color:{INK}", "열기"),
          p(f"font-size:32px;color:{INK}", "오른쪽 위 커널이 .venv인지 확인하기"),
          p(f"font-size:32px;color:{INK}", "셀에 적고") + kbd("Shift+Enter", 26) + p(f"font-size:32px;color:{INK}", "로 실행")]
for i, inner in enumerate(steps_):
    o.append(f'<div style="position:absolute;left:1000px;top:{352 + i * 120}px;width:824px;height:104px;display:flex;flex-direction:row;align-items:center;gap:18px">' + num(i + 1, JP, 40) + inner + '</div>')
o.append('</div>')
o.append(caption("기억이 안 나면 왼쪽에 적힌 강의를 먼저 다시 보세요.", 900, 3))
W("ready", o, "터미널과 Git 10강에서 만든 hello-uv 폴더를 VS Code로 열고 basics.ipynb를 다시 열어요. 13강에서 만든 회원 클래스 Member를 이어서 써요. 메서드 안에서 if로 값을 검사하는 방법은 14강에서, 상속과 클래스 변수는 15강에서 배웠어요. 3파트에서는 객체의 속성을 딕셔너리 모양으로 출력하니, 딕셔너리가 기억나지 않으면 4강을 먼저 다시 보세요. 슬라이드의 출력은 tools/demo.sh를 돌려 hello-uv 커널에서 같은 셀을 실제로 실행한 결과예요.")

# ---------- part 1 ----------
o = [sec("w-why")] + head(EB1, "클래스 밖에서 포인트를 직접 바꾸면 음수도 저장돼요", K1)
WY = ["class Member:", "    def __init__(self, name):", "        self.name = name", "        self.points = 0", "", "    def add(self):", "        self.points = self.points + 1", "",
      'kim = Member("kim")', "kim.add()", "kim.points = 100", "print(kim.name, kim.points)"]
FW = 1170
o += cell({"id": "c-w1", "lines": WY, "n": 1, "out": ["kim 100"]}, 96, T, FW)
T2 = cell_bottom(T, {"lines": WY, "out": [1]}) + 30
o += cell({"id": "c-w2", "lines": ["kim.points = -5", "print(kim.name, kim.points)"], "n": 2, "out": ["kim -5"], "attrs": at(3)}, 96, T2, FW)
o.append(hl(96, T, FW, 5, 2, "run", 1))
o.append(tag(tx(96, [WY[6]], 30), ly(T, 5.5), "포인트는 add()로 1점씩", GR, 1))
o.append(hl(96, T, FW, 10, 1, "err", 2))
o.append(tag(tx(96, [WY[10]], 30), ly(T, 10), "100을 직접 저장했어요", RED, 2))
o.append(hl(96, T2, FW, 0, 1, "err", 3))
o.append(tag(tx(96, ["kim.points = -5"], 30), ly(T2, 0), "음수도 저장돼요", RED, 3))
RX, RW = 1290, 534
o.append(obj("kim", [("name", '"kim"'), ("points", "-5")], RX, T, RW, cls="Member", color=CD, bg=CDBG, vid={"points": ' id="w-st" data-start="1"'}))
o.append(text(2, "w-st", "100"))
o.append(text(3, "w-st", "-5"))
o.append(tag(RX, T + obj_h(2) + 80, "오류도 경고도 나오지 않아요", RED, 4, lead=False, w=RW, size=32))
o.append(tag(RX, T + obj_h(2) + 170, "한 번만 적립했는데\n포인트가 100점, -5점이 돼요", INK, 4, lead=False, w=RW, size=32, ex=DELAY(200)))
W("w-why", o, "13강에서 만든 회원 클래스예요. 포인트는 add()로 1점씩 적립하기로 했는데, 밖에서 kim.points = 100을 실행해도 오류가 나지 않고 100이 저장돼요. 음수도 마찬가지예요. 오른쪽에서 kim의 points가 1에서 100, -5로 바뀌는 걸 보세요. 실무에서는 환불 코드처럼 다른 파일에 있는 코드가 포인트를 직접 고쳐서 이런 일이 생겨요. 클래스를 만든 사람이 add()로만 바꾸기로 정했더라도, points라는 이름만 봐서는 다른 개발자가 그 약속을 알 수 없어요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요.", ("p1", "왜 필요한가"))

o = [sec("w-big")] + head(EB1, "속성은 클래스 안에 두고, 밖에서는 메서드로 바꿔요", K1)
BX, BY, BW, BH = 1000, 230, 824, 560
o.append(f'<div id="wb-obj" style="position:absolute;left:{BX}px;top:{BY}px;width:{BW}px;height:{BH}px;background:{CDBG};border:6px dashed {CD};border-radius:36px"></div>')
o.append(p(f"position:absolute;left:{BX + 40}px;top:{BY + 30}px;font-family:{MONO};font-size:34px;font-weight:700;color:{CD}", "kim (Member)"))
o.append(p(f"position:absolute;left:{BX + 250}px;top:{BY + 220}px;width:480px;height:120px;background:{CARD};border:3px solid {LINE};border-radius:18px;font-family:{MONO};font-size:44px;font-weight:700;line-height:114px;text-align:center;color:{INK}", "__points  2", ' id="wb-slot"'))
o.append(p(f"position:absolute;left:{BX + 250}px;top:{BY + 360}px;width:480px;text-align:center;font-size:26px;font-weight:700;color:{SUB}", "클래스 안에서만 쓰는 속성", at(1, "fade")))
# the add() method, a green bar on the left edge
DY = BY + 230
o.append(f'<div{at(2)} style="position:absolute;left:{BX - 26}px;top:{DY}px;width:52px;height:140px;background:{GR};border-radius:14px"></div>')
o.append(p(f"position:absolute;left:{BX + 40}px;top:{DY + 40}px;font-size:28px;font-weight:700;color:{GR};white-space:nowrap", "add()", at(2, "fade") + DELAY(150)))
# outside code
o.append(p(f"position:absolute;left:96px;top:{BY + 20}px;font-size:30px;font-weight:700;color:{SUB}", "클래스 밖의 코드"))
o.append(code_big(96, DY - 110, "kim.points = 100", 36, RED, at(3)))
o.append(harrow(560, DY - 100, 400, RED, WIPE(3)))
o.append(p(f"position:absolute;left:{BX - 60}px;top:{DY - 128}px;font-size:56px;font-weight:900;color:{RED}", "✕", at(3, "fade") + DELAY(400)))
o.append(tag(96, DY - 28, "__points는 안 바뀌어요", RED, 3, lead=False, ex=DELAY(400)))
o.append(code_big(96, DY + 50, "kim.add()", 36, GR, at(4)))
o.append(harrow(340, DY + 60, 600, GR, WIPE(4)))
o.append(pulse(4, "wb-slot"))
o.append(tag(96, DY + 170, "메서드가 검사한 뒤에 값을 바꿔요", GR, 4, lead=False, ex=DELAY(400)))
# three tools, one line each
LG = [("_points", "2파트: 밑줄 하나, 안에서만 쓴다는 표시"), ("__points", "3파트: 밑줄 두 개, 다른 이름으로 저장돼요"), ("get_, set_, property", "4파트: 값을 읽고 바꾸는 메서드 만들기")]
for i, (k, d) in enumerate(LG):
    o.append(f'<div{at(5 + i)}{DIM("lg")} style="position:absolute;left:96px;top:{830 + i * 70}px;width:1728px;height:70px;display:flex;flex-direction:row;align-items:center;gap:30px;border-bottom:2px solid {LINE}">'
             + p(f"width:400px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{CD}", e(k)) + p(f"font-size:30px;font-weight:700;color:{INK}", e(d)) + '</div>')
W("w-big", o, "이번 강의에서 만들 구조예요. 포인트는 클래스 안에서만 쓰는 속성 __points에 저장하고, 밖에서는 add() 메서드를 호출해서 바꿔요. 이때 밖에서 kim.points = 100을 실행하면 오류 없이 points라는 새 속성이 생기고, __points는 2 그대로예요. 오류가 나면서 막히는 경우는 5파트에서 봐요. 메서드 안에서는 값이 맞는지 검사한 뒤에 바꿀 수 있어요. 속성과 그 속성을 다루는 메서드를 클래스 하나에 묶고, 밖에서는 메서드로만 다루게 하는 방법을 캡슐화라고 해요. 아래에 적은 세 가지를 2파트부터 차례로 배워요.")

# ---------- part 2 ----------
o = [sec("u-basic")] + head(EB2, "밑줄 하나로 시작하는 속성은 클래스 안에서만 써요", K2)
UB = ["class Member:", "    def __init__(self, name):", "        self.name = name", "        self._points = 0", "", "    def add(self):", "        self._points = self._points + 1", "",
      "    def count(self):", "        return self._points", "", 'kim = Member("kim")', "kim.add()", "kim.add()", "print(kim.count())"]
FW = 1100
CB = cell_h({"lines": UB})
o += cell({"id": "c-u1", "lines": UB, "n": 1, "out": ["2"]}, 96, T, FW)
for k, (i, n, t_, col) in enumerate([(3, 1, "속성 이름 앞에 _ 하나", K2), (5, 2, "적립하는 메서드", GR), (8, 2, "포인트를 반환하는 메서드", GR), (12, 3, "밖에서는 메서드만 호출해요", BL)]):
    o.append(lspot(k + 1, 96 + 87, T, FW - 87, CB, T + 10 + i * LHf(), n * LHf(), bar=col))
    o.append(tag(tx(96, [UB[j] for j in range(i, i + n)], 30), ly(T, i + (n - 1) / 2), t_, col, k + 1))
o.append(lspot_off(5))
for i in (3, 6, 9):
    pre = UB[i][:UB[i].index("_points")]
    o.append(over(96, T, i, pre, "_points", K2, 5))
    if i == 6:
        pre2 = UB[i][:UB[i].index("_points", len(pre) + 3)]
        o.append(over(96, T, i, pre2, "_points", K2, 5))
o.append(obj("kim", [("name", '"kim"'), ("_points", "2")], 1260, T, 564, cls="Member", color=CD, bg=CDBG, attrs=at(4), vid={"_points": ' id="ub-st" data-start="0"'}))
o.append(text(5, "ub-st", "2"))
o.append(tag(1260, T + obj_h(2) + 60, "클래스 밖의 코드에는 _points가 없어요", K2, 5, lead=False, w=564))
W("u-basic", o, "속성 이름 앞에 밑줄을 하나 붙였어요. 파이썬에서 밑줄 하나로 시작하는 이름은 클래스 안에서만 쓰겠다는 표시예요. 클래스 안의 메서드에서는 self._points를 평소처럼 읽고 바꿔요. 밖에서 쓸 메서드로는 add와 count를 만들었어요. 그래서 밖의 코드에는 _points가 없어요. kim.add()를 두 번 호출한 다음 kim.count()로 포인트 2를 확인했어요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요.", ("p2", "밑줄 하나 _"))

o = [sec("u-sign")] + head(EB2, "밖에서 쓰는 이름과 안에서만 쓰는 이름", K2)
OX0, OY0, OW, OH = 96, 230, 1060, 640
o.append(f'<div style="position:absolute;left:{OX0}px;top:{OY0}px;width:{OW}px;height:{OH}px;background:{CARD};border:3px solid {CD};border-radius:30px;overflow:hidden">'
         + f'<div style="height:72px;background:{CD};display:flex;align-items:center;padding:0 30px">' + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:#FFFFFF", "kim") + '<div style="flex:1"></div>' + p("font-size:24px;font-weight:700;color:#FFFFFF", "Member") + '</div></div>')
# outside zone (public) on the left, staff zone on the right
ZX = OX0 + 40
o.append(p(f"position:absolute;left:{ZX}px;top:{OY0 + 110}px;font-size:28px;font-weight:700;color:{GR}", "밖에서 써도 되는 이름", at(1, "fade")))
for i, s_ in enumerate(["name", "add()", "count()"]):
    o.append(p(f"position:absolute;left:{ZX}px;top:{OY0 + 170 + i * 110}px;width:400px;height:88px;background:#E6F4EC;border:3px solid {GR};border-radius:16px;font-family:{MONO};font-size:34px;font-weight:700;line-height:82px;padding-left:28px;color:{INK}", e(s_), at(1)))
SX = OX0 + 540
o.append(f'<div{at(2)} style="position:absolute;left:{SX}px;top:{OY0 + 110}px;width:480px;height:490px;background:{K2BG};border:4px dashed {K2};border-radius:22px"></div>')
o.append(p(f"position:absolute;left:{SX + 30}px;top:{OY0 + 140}px;font-size:28px;font-weight:700;color:#FFFFFF;background:{K2};border-radius:10px;padding:6px 18px", "클래스 안에서만 쓰는 이름", at(2)))
o.append(p(f"position:absolute;left:{SX + 40}px;top:{OY0 + 280}px;width:400px;height:88px;background:{CARD};border:3px solid {K2};border-radius:16px;font-family:{MONO};font-size:34px;font-weight:700;line-height:82px;text-align:center;color:{INK}", "_points", at(2)))
o.append(p(f"position:absolute;left:{SX + 40}px;top:{OY0 + 400}px;width:400px;font-size:26px;line-height:1.45;color:{SUB};text-align:center", "add와 count에서\n읽고 바꿔요".replace("\n", "<br>"), at(2, "fade") + DELAY(200)))
RX = 1220
for i, (t_, d_, col) in enumerate([("밑줄은 표시예요", "_로 시작하면 안에서만 쓰는 속성이에요", K2), ("파이썬이 막지는 않아요", "밖에서 kim._points로 읽고 바꿀 수 있어요", RED), ("밖에서는 쓰지 마세요", "메서드 add()와 count()를 호출해요", GR)]):
    o.append(f'<div{at(3 + i)}{DIM("sg")} style="position:absolute;left:{RX}px;top:{OY0 + i * 210}px;width:604px;height:190px;display:flex;flex-direction:column;justify-content:center;gap:10px;border-bottom:2px solid {LINE}">'
             + p(f"font-size:34px;font-weight:700;color:{col}", e(t_)) + p(f"font-size:28px;line-height:1.4;color:{INK}", e(d_)) + '</div>')
o.append(caption("파이썬 개발자들이 함께 지키는 규칙이에요. 어겨도 오류는 나지 않아요.", 920, 6))
W("u-sign", o, "Member의 name, add, count는 밖에서 써도 되는 이름이고, _points는 Member 안의 메서드에서만 쓰는 속성이에요. 이름 앞의 밑줄 하나로 둘을 구분해요. 파이썬이 접근을 막지는 않아서, 밖에서 kim._points라고 적으면 값을 읽을 수도 있고 바꿀 수도 있어요. 그래도 파이썬 개발자들은 밑줄로 시작하는 속성을 밖에서 쓰지 않기로 하고, 이 규칙을 함께 지켜요.")

o = [sec("u-outside")] + head(EB2, "밖에서 _points를 바꿔도 오류가 나지 않아요", K2)
UO = ["kim._points = 100", "print(kim.count())"]
FW = 1100
o += cell({"id": "c-u2", "lines": UO, "n": 2, "out": ["100"]}, 96, T, FW)
o.append(hl(96, T, FW, 0, 1, "err", 1))
o.append(tag(tx(96, UO, 40), ly(T, 0), "밑줄이 있어도 값이 저장돼요", RED, 1))
o.append(ring(2, 201, int(oy(T, 2, 0) - 24), int(tw("100")), 48, RED))
o.append(tag(tx(96, ["100"], 70), oy(T, 2, 0), "add()를 거치지 않고 100이 됐어요", RED, 2))
RX, RW = 1240, 584
o.append(obj("kim", [("name", '"kim"'), ("_points", "100", K5BG)], RX, T, RW, cls="Member", color=CD, bg=CDBG, vid={"_points": ' id="u-st" data-start="2"'}))
o.append(text(1, "u-st", "100"))
CY = T + 330
o += table(96, CY, 1728, [["kim.points = 100", "1파트: 밖에서 바꿔도 되는 속성이라고 생각해요"], ["kim._points = 100", "밖에서 쓰면 안 되는 속성인 걸 알고 코드를 고쳐요"]], [520, 1160], order0=3, rh=120, head_=["밖의 코드", "코드를 읽는 사람은"], fs=32)
o.append(caption("밑줄을 보면 실수는 줄지만, 일부러 바꾸는 코드는 막지 못해요.", 900, 5))
W("u-outside", o, "앞에서 만든 kim의 _points에 밖에서 100을 저장했어요. 밑줄 하나는 표시일 뿐이고 파이썬이 접근을 막지 않기 때문에, 오류 없이 저장되고 count()도 100을 반환해요. 그래도 밑줄이 있으면 코드를 읽는 사람이 밖에서 쓰면 안 되는 속성이라는 걸 알고 고칠 수 있어요. 1파트의 points는 이름만 봐서는 밖에서 바꿔도 되는지 알 수 없었어요.")

# ---------- part 3 ----------
o = [sec("d-basic")] + head(EB3, "밖에서 mypass.__password를 읽으면 AttributeError가 나요", K3)
DB = ["class Secret:", "    def __init__(self):", "        self.__password = 1234", "", "mypass = Secret()", "print(mypass.__password)"]
ERR = "AttributeError: 'Secret' object has no attribute '__password'"
o += cell({"id": "c-d1", "lines": DB, "n": 1, "out": [ERR], "err": True, "oid": "d1-err"}, 96, T, 1728)
o.append(hl(96, T, 1728, 2, 1, "mark", 1))
o.append(tag(tx(96, [DB[2]], 40), ly(T, 2), "속성 이름 앞에 _ 두 개", K3, 1))
o.append(hl(96, T, 1728, 5, 1, "err", 2))
o.append(box(2, 186, int(oy(T, 6, 0) - 28), int(tw(ERR)) + 30, 56, RED))
o.append(shake(2, "d1-err"))
k = ERR.index("'__password'")
SY = cell_bottom(T, {"lines": DB, "out": [1]}) + 70
RX = 96
o.append(obj("mypass", [("??", "1234")], RX, SY, 640, cls="Secret", color=SC, bg=SCBG, attrs=at(3), rh=80, fs=34))
o.append(tag(RX + 690, SY + 66 + 14 + 40, "1234는 저장돼 있지만\n속성 이름이 __password가 아니에요", SC, 3, lead=False, w=1000, size=32))
o.append(caption("실제로 저장된 이름은 두 장 뒤에서 확인해요.", 920, 4))
W("d-basic", o, "이번에는 비밀번호를 저장하는 클래스 Secret을 만들어요. 비밀번호 속성은 이름 앞에 밑줄을 두 개 붙였어요. 밖에서 mypass.__password를 읽으려고 하면 Secret 객체에 __password라는 속성이 없다는 AttributeError가 나요. __init__에서 1234를 저장하기는 했지만, 저장할 때 속성 이름이 바뀌었기 때문이에요. 어떤 이름으로 바뀌었는지는 두 장 뒤에서 확인해요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요.", ("p3", "밑줄 두 개 __"))

o = [sec("d-inside")] + head(EB3, "클래스 안의 메서드에서는 self.__password를 그대로 읽어요", K3)
DI = ["class Secret:", "    def __init__(self):", "        self.__password = 1234", "", "    def check(self, pw):", "        return self.__password == pw", "", "mypass = Secret()", "print(mypass.check(1234))", "print(mypass.check(1111))"]
DO = ["True", "False"]
FW = 1728
o += cell({"id": "c-d2", "lines": DI, "n": 2, "out": DO}, 96, T, FW)
o.append(hl(96, T, FW, 4, 2, "run", 1))
o.append(tag(tx(96, [DI[5]], 40), ly(T, 4.5), "안에서는 적은 이름 그대로 읽어요", GR, 1))
LX = tx(96, [DI[9]], 60)
o.append(clink(2, 96, T, 10, 8, 0, DI[8], DO[0], LX, GR))
o.append(tag(LX + 90, oy(T, 10, 0), "1234가 맞아요", GR, 2, ex=DELAY(300)))
o.append(clink(3, 96, T, 10, 9, 1, DI[9], DO[1], LX + 40, RED))
o.append(tag(LX + 90, oy(T, 10, 1), "1111은 틀려요", RED, 3, ex=DELAY(300)))
o.append(caption("밖의 코드에서는 번호가 맞는지만 확인하고, 비밀번호를 직접 읽지 않아요.", 944, 4))
W("d-inside", o, "같은 클래스 안의 메서드에서는 self.__password를 그대로 읽을 수 있어요. check는 받은 번호가 비밀번호와 같으면 True, 다르면 False를 반환해요. 밖의 코드에서는 비밀번호를 직접 읽지 않고, 꼭 필요한 메서드인 check만 호출해서 번호가 맞는지 확인해요.")

o = [sec("d-mangle")] + head(EB3, "저장된 속성 이름은 _Secret__password", K3)
o += cell({"id": "c-d3", "lines": ["print(mypass.__dict__)"], "n": 3, "out": ["{'_Secret__password': 1234}"]}, 96, T, 1100)
o.append(tag(tx(96, ["print(mypass.__dict__)"], 40), ly(T, 0), "객체의 속성을 딕셔너리로 출력해요", SUB, 1, size=26))
o.append(underline(2, 201 + int(tw("{")), 201 + int(tw("{'_Secret__password'")), int(oy(T, 1, 0) + 24), K3))
NY = 520
o.append(p(f"position:absolute;left:96px;top:{NY - 70}px;font-size:28px;font-weight:700;color:{SUB}", "클래스 안에 적은 이름"))
o.append(p(f"position:absolute;left:96px;top:{NY}px;font-family:{MONO};font-size:72px;font-weight:700;line-height:1.3;white-space:pre;color:{INK}",
           tok("s", "self.") + tok("pw", "__password", f"color:{K3}"), ' id="mg-a"' + MORPH_FROM()))
o.append(p(f"position:absolute;left:96px;top:{NY}px;font-family:{MONO};font-size:72px;font-weight:700;line-height:1.3;white-space:pre;color:{INK}",
           tok("s", "self.") + tok("cls", "_Secret", f"color:{SC};background:#FFE08A;border-radius:10px") + tok("pw", "__password", f"color:{K3}"), MORPH(3, "mg-a")))
o.append(p(f"position:absolute;left:96px;top:{NY + 130}px;font-size:30px;font-weight:700;color:{SC}", "앞에 _클래스이름을 붙여서 저장해요", at(3, "fade") + DELAY(500)))
RY = 790
o += table(96, RY, 1728, [["mypass.__password", "저장된 이름과 달라요", "AttributeError"], ["mypass._Secret__password", "저장된 이름과 같아요", "1234"]], [620, 640, 420], mono=(0, 2), order0=4, rh=90, fs=30, colors=[None, None, None])
W("d-mangle", o, "객체의 __dict__를 출력하면 속성을 딕셔너리 모양으로 볼 수 있어요. 키가 _Secret__password예요. 클래스 안에 밑줄 두 개로 시작하는 이름을 적으면, 파이썬이 앞에 밑줄과 클래스 이름을 붙여서 저장해요. 이 동작을 이름 바꾸기, 영어로 name mangling이라고 해요. 밖에서 __password로 찾으면 그런 이름이 없어서 오류가 나요. 안의 메서드에서는 파이썬이 같은 규칙으로 이름을 바꿔서 찾기 때문에 값이 나와요. __dict__는 저장된 이름을 확인할 때만 쓰고 실습 코드에는 쓰지 않아요.")

o = [sec("d-bypass")] + head(EB3, "저장된 이름을 알면 밖에서도 읽고 바꿀 수 있어요", K3)
B1 = ["print(mypass._Secret__password)"]
o += cell({"id": "c-d4", "lines": B1, "n": 4, "out": ["1234"]}, 96, T, 1100)
o.append(hl(96, T, 1100, 0, 1, "err", 1))
o.append(tag(tx(96, B1, 40), ly(T, 0), "저장된 이름으로 읽기", RED, 1))
T2 = cell_bottom(T, {"lines": B1, "out": [1]}) + 40
B2 = ["mypass._Secret__password = 5678", "print(mypass.check(5678))"]
o += cell({"id": "c-d5", "lines": B2, "n": 5, "out": ["True"], "attrs": at(2)}, 96, T2, 1100)
o.append(hl(96, T2, 1100, 0, 1, "err", 2))
o.append(tag(tx(96, B2, 40), ly(T2, 0), "값도 바뀌어요", RED, 2))
RX, RW = 1290, 534
o.append(obj("mypass", [("_Secret__password", "5678", K5BG)], RX, T, RW, cls="Secret", color=SC, bg=SCBG, fs=28, kw="62%", vid={"_Secret__password": ' id="byp-v" data-start="1234"'}))
o.append(text(2, "byp-v", "5678"))
SY = 640
for i, (t_, d_, col) in enumerate([("완전히 막지는 못해요", "밑줄 두 개는 저장하는 이름만 바꿔요", RED), ("쓰는 경우", "자식 클래스와 속성 이름이 겹치지 않게 할 때 (5파트)", SC), ("밖에서 쓰지 마세요", "_Secret__password는 이번에 확인할 때만 써요", GR)]):
    o.append(f'<div{at(3 + i)}{DIM("bp")} style="position:absolute;left:96px;top:{SY + i * 96}px;width:1728px;height:96px;display:flex;flex-direction:row;align-items:center;gap:30px;border-bottom:2px solid {LINE}">'
             + p(f"width:360px;flex:none;font-size:32px;font-weight:700;color:{col}", e(t_)) + p(f"font-size:30px;color:{INK}", e(d_)) + '</div>')
W("d-bypass", o, "앞 장에서 확인한 이름 _Secret__password를 밖에서 그대로 적으면 1234가 나와요. 여기에 5678을 저장하면 비밀번호가 바뀌어서 check(5678)이 True예요. 밑줄 두 개를 붙이면 저장하는 이름만 바뀌고, 파이썬에는 밖에서 속성을 읽지 못하게 완전히 막는 방법이 없어요. 밑줄 두 개는 주로 자식 클래스에서 실수로 같은 이름의 속성을 덮어쓰지 않게 할 때 쓰고, 5파트에서 다시 봐요. 클래스 이름을 바꾸면 저장된 이름도 달라지니, 실제 코드에서는 밖에서 이 이름을 쓰지 마세요.")

# ---------- 이름 바꾸기: a slide students press in the browser (tools/lab_name.js) ----------
LN_CSS = ("<style>"
          "#d-lab button{font-family:" + MONO.replace("'", '"') + ";font-size:26px;font-weight:700;border-radius:14px;padding:10px 20px;cursor:pointer;border:3px solid #C9CED8;background:#FFFFFF;color:#1D2330;text-align:left}"
          "#d-lab button:disabled{opacity:.5;cursor:default}"
          "#d-lab button.ln-on{border-color:#0F7C86;background:#E2F2F3}"
          "#d-lab #ln-go{font-family:" + SANS.replace("'", '"') + ";background:#0F7C86;border-color:#0F7C86;color:#FFFFFF;text-align:center}"
          "#d-lab .ln-box{transition:box-shadow .35s,background .35s}"
          "#d-lab .ln-box.ln-show{box-shadow:0 0 0 8px rgba(15,124,134,.25)}"
          "#d-lab .ln-box.ln-ok{background:#E6F4EC}"
          "#d-lab .ln-box.ln-bad{background:#F8E6E6}"
          "#d-lab .ln-box.ln-bad p{color:#A33131!important}"
          "</style>")
o = [sec("d-lab"), LN_CSS] + head(EB3, "눌러 보기: 저장된 이름과 밖에서 읽을 이름 비교하기", K3)
o.append(p(f"position:absolute;left:96px;top:206px;font-size:28px;font-weight:700;color:{SUB}", "① 클래스 안에 적을 이름"))
o.append('<div id="ln-in" style="position:absolute;left:96px;top:256px;width:820px;display:flex;flex-direction:row;gap:14px">'
         + "".join(f'<button data-n="{n}"{" id=\"ln-b-in\"" if n == "__password" else ""}>self.{n}</button>' for n in ["password", "_password", "__password"]) + '</div>')
o.append(p(f"position:absolute;left:96px;top:356px;font-size:28px;font-weight:700;color:{SUB}", "② 밖에서 읽을 이름"))
o.append('<div id="ln-out" style="position:absolute;left:96px;top:406px;width:820px;display:flex;flex-direction:row;flex-wrap:wrap;gap:14px">'
         + "".join(f'<button data-n="{n}"{" id=\"ln-b-out\"" if n == "_Secret__password" else ""}>mypass.{n}</button>' for n in ["password", "_password", "__password", "_Secret__password"]) + '</div>')
o.append(f'<button id="ln-go" style="position:absolute;left:96px;top:600px;width:300px">③ 실행 ▶</button>')
o.append(f'<div style="position:absolute;left:980px;top:206px;width:844px;background:{CARD};border:2px solid {LINE};border-radius:20px;padding:22px 30px;display:flex;flex-direction:column">'
         + "".join(p(f"font-family:{MONO};font-size:28px;font-weight:700;line-height:1.5;white-space:pre;color:{INK}", e(l) if l else "&#160;", (' id="ln-code-in"' if "1234" in l else ' id="ln-code-out"' if l.startswith("print") else "")) for l in ["class Secret:", "    def __init__(self):", "        self.__password = 1234", "", "mypass = Secret()", "print(mypass.__password)"]) + '</div>')
o.append(f'<div id="ln-dict-box" class="ln-box" style="position:absolute;left:980px;top:540px;width:844px;height:120px;background:{CARD};border:2px solid {LINE};border-left:10px solid {K3};border-radius:20px;padding:14px 28px;display:flex;flex-direction:column;gap:6px">'
         + p(f"font-size:24px;font-weight:700;color:{K3}", "저장된 이름 (mypass.__dict__)") + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{INK};white-space:pre", "실행을 누르면 나와요", ' id="ln-dict"') + '</div>')
o.append(f'<div id="ln-res-box" class="ln-box" style="position:absolute;left:980px;top:684px;width:844px;height:150px;background:{CARD};border:2px solid {LINE};border-left:10px solid {JP};border-radius:20px;padding:14px 28px;display:flex;flex-direction:column;gap:6px">'
         + p(f"font-size:24px;font-weight:700;color:{JP}", "출력") + p(f"font-family:{MONO};font-size:24px;font-weight:700;line-height:1.4;color:{INK};white-space:pre-wrap", "실행을 누르면 나와요", ' id="ln-res"') + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:870px;width:1728px;height:120px;background:{CARD};border:2px solid {LINE};border-left:10px solid {K3};border-radius:18px;padding:0 30px;display:flex;align-items:center">'
         + p(f"font-size:30px;font-weight:500;line-height:1.4;color:{INK}", "클래스 안에 적을 이름과 밖에서 읽을 이름을 고르고 실행을 누르세요. 버튼은 브라우저로 연 슬라이드에서만 눌려요.", ' id="ln-msg"') + '</div>')
o += [cursor(1, target="ln-b-in"), cursor(2, target="ln-b-out"), cursor(3, target="ln-go"), cursor_off(4)]
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab_name.js")) as f:
    o.append('<script type="text/slide-js">\n' + f.read() + '</script>')
W("d-lab", o, "속성이 어떤 이름으로 저장되는지 직접 눌러 보는 장이에요. 버튼은 브라우저로 연 슬라이드에서 누를 수 있어요. ①에서 클래스 안에 적을 이름을, ②에서 밖에서 읽을 이름을 고르고 실행을 눌러요. 밑줄이 없거나 하나면 적은 이름 그대로 저장되고, 밑줄이 두 개면 앞에 _Secret이 붙어요. 밖에서 읽을 이름이 저장된 이름과 똑같아야 1234가 나와요. 처음 세 번은 넘길 때마다 커서가 누를 곳을 가리켜요. 실행을 누르기 전에 어떤 결과가 나올지 수강생에게 먼저 물어보세요.")

# ---------- part 4 ----------
o = [sec("g-get")] + head(EB4, "값을 읽는 getter와 검사하고 바꾸는 setter", K4)
GS = ["class Secret:", "    def __init__(self):", "        self.__password = 1234", "", "    def get_password(self):", "        return self.__password", "",
      "    def set_password(self, new):", "        if 1000 <= new <= 9999:", "            self.__password = new", "        else:", '            print("비밀번호는 네 자리 숫자예요")', "",
      "mypass = Secret()", "print(mypass.get_password())"]
CFS[0] = 28
FW = 1180
CB = cell_h({"lines": GS})
o += cell({"id": "c-g1", "lines": GS, "n": 1, "out": ["1234"]}, 96, T - 10, FW)
for k, (i, n, t_, col) in enumerate([(4, 2, "getter: 값을 반환해요", GR), (7, 5, "setter: 검사하고 저장해요", BL), (13, 2, "밖에서는 메서드로 읽어요", K4)]):
    o.append(lspot(k + 1, 96 + 87, T - 10, FW - 87, CB, T + i * LHf(), n * LHf(), bar=col))
    o.append(bracket(96 + FW + 14, T + i * LHf() + 4, T + (i + n) * LHf() - 4, col, k + 1))
    o.append(tag(96 + FW + 42, T + (i + n / 2) * LHf(), t_, col, k + 1, lead=False, w=540))
o.append(lspot_off(4))
CFS[0] = 30
W("g-get", o, "__password를 밖에서 직접 쓰지 않기로 했으니, 값을 읽고 바꾸는 메서드가 필요해요. 값을 반환하는 메서드를 getter, 값을 바꾸는 메서드를 setter라고 불러요. 이름은 보통 속성 이름 앞에 get_ 또는 set_을 붙여서 지어요. get_password는 비밀번호를 반환해요. set_password는 새 번호가 네 자리 숫자인지 if로 검사하고, 맞을 때만 저장해요. 밖에서는 mypass.get_password()를 호출해서 1234를 읽었어요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요.", ("p4", "getter와 setter"))

o = [sec("g-set")] + head(EB4, "setter는 검사를 통과한 값만 저장해요", K4)
GSet = ["mypass.set_password(12)", "print(mypass.get_password())", "mypass.set_password(5678)", "print(mypass.get_password())"]
GO = ["비밀번호는 네 자리 숫자예요", "1234", "5678"]
FW = 1060
o += cell({"id": "c-g2", "lines": GSet, "n": 2, "out": GO}, 96, T, FW)
RX, RW = 1240, 584
o.append(obj("mypass", [("_Secret__password", "5678")], RX, T, RW, cls="Secret", color=SC, bg=SCBG, fs=28, kw="62%", vid={"_Secret__password": ' id="gs-v" data-start="1234"'}))
for k in range(4):
    o.append(run(k + 1, 96 + 87, T + 10 + k * LHf(), FW - 89, LHf()))
o.append(tag(tx(96, GSet, 30), ly(T, 0), "12는 네 자리가 아니에요", RED, 1, ex=DELAY(200)))
o.append(tag(tx(96, GSet, 30), ly(T, 1), "1234 그대로예요", GRAY, 2, ex=DELAY(200)))
o.append(tag(tx(96, GSet, 30), ly(T, 2), "검사를 통과해요", GR, 3, ex=DELAY(200)))
o.append(text(3, "gs-v", "5678"))
o.append(tag(tx(96, GSet, 30), ly(T, 3), "5678로 바뀌었어요", GR, 4, ex=DELAY(200)))
o.append(run_off(5))
OY = cell_bottom(T, {"lines": GSet, "out": GO}) + 60
o.append(p(f"position:absolute;left:96px;top:{OY}px;font-size:28px;font-weight:700;color:{SUB}", "참고: 밑줄 없는 self.password로 만들었을 때", at(5)))
PB = ["class Secret:", "    def __init__(self):", "        self.password = 1234", "", "mypass = Secret()", "mypass.password = 12", "print(mypass.password)"]
CFS[0] = 26
o += cell({"id": "c-g3", "lines": PB[4:], "out": ["12"], "attrs": at(5)}, 96, OY + 50, FW, gut=False)
o.append(tag(tx(96, PB[4:], 30), ly(OY + 50, 1), "12가 그대로 저장돼요", RED, 5))
CFS[0] = 30
W("g-set", o, "실행 막대를 따라 한 줄씩 봐요. 12는 네 자리가 아니라서 set_password(12)는 안내 문구만 출력하고 값을 바꾸지 않아요. 그래서 get_password()는 아직 1234를 반환해요. 5678은 검사를 통과해서 비밀번호가 5678로 바뀌어요. 아래는 밑줄 없이 self.password로 만든 클래스예요. 이 클래스에는 검사하는 코드가 없어서 12도 그대로 저장돼요. 메서드로만 바꾸면 비밀번호 규칙이 달라졌을 때 setter 한 곳만 고치면 돼요.")

o = [sec("p-basic")] + head(EB4, "@property를 붙이면 괄호 없이 읽어요", K4)
PP = ["class Secret:", "    def __init__(self):", "        self.__password = 1234", "", "    @property", "    def password(self):", "        return self.__password", "", "mypass = Secret()", "print(mypass.password)"]
FW = 1240
o += cell({"id": "c-p1", "lines": PP, "n": 3, "out": ["1234"]}, 96, T, FW)
o.append(hl(96, T, FW, 4, 1, "mark", 1))
o.append(tag(tx(96, [PP[6]], 30), ly(T, 4), "def 바로 위에 붙여요", BL, 1))
o.append(hl(96, T, FW, 5, 2, "run", 1))
o.append(tag(tx(96, [PP[6]], 30), ly(T, 5.5), "getter와 같은 일을 해요", GR, 1, ex=DELAY(200)))
o.append(hl(96, T, FW, 9, 1, "run", 2))
o.append(tag(tx(96, [PP[9]], 30), ly(T, 9), "괄호 없이 속성처럼 읽어요", GR, 2))
MY = 860
o.append(p(f"position:absolute;left:96px;top:{MY - 60}px;font-size:28px;font-weight:700;color:{SUB}", "값을 읽는 코드", at(3)))
o.append(p(f"position:absolute;left:96px;top:{MY}px;font-family:{MONO};font-size:60px;font-weight:700;line-height:1.3;white-space:pre;color:{INK}",
           tok("m", "mypass.") + tok("g", "get_", f"color:{RED}") + tok("pw", "password") + tok("pa", "()", f"color:{RED}"), ' id="pm-a"' + at(3) + MORPH_FROM()))
o.append(p(f"position:absolute;left:96px;top:{MY}px;font-family:{MONO};font-size:60px;font-weight:700;line-height:1.3;white-space:pre;color:{INK}",
           tok("m", "mypass.") + tok("pw", "password", f"color:{GR}"), MORPH(4, "pm-a")))
W("p-basic", o, "getter를 속성처럼 읽게 만드는 방법이에요. 메서드 이름을 password로 짓고 def 바로 위에 @property를 붙이면, 밖에서 mypass.password처럼 괄호 없이 읽을 수 있어요. 메서드 본문은 getter와 똑같이 __password를 반환해요. 아래 줄에서 get_ 부분과 괄호가 빠지는 걸 보세요. @로 시작하는 표시를 데코레이터라고 해요. 동작하는 원리는 이 과정에서 다루지 않으니 쓰는 모양만 기억해요.")

o = [sec("p-setter")] + head(EB4, "@password.setter를 붙이면 =로 저장할 때도 검사해요", K4)
PS = ["class Secret:", "    def __init__(self):", "        self.__password = 1234", "", "    @property", "    def password(self):", "        return self.__password", "",
      "    @password.setter", "    def password(self, new):", "        if 1000 <= new <= 9999:", "            self.__password = new", "        else:", '            print("비밀번호는 네 자리 숫자예요")', "",
      "mypass = Secret()", "mypass.password = 12", "print(mypass.password)", "mypass.password = 5678", "print(mypass.password)"]
PO = ["비밀번호는 네 자리 숫자예요", "1234", "5678"]
CFS[0] = 22
FW = 1100
o += cell({"id": "c-p2", "lines": PS, "n": 4, "out": PO}, 96, 196, FW)
o.append(hl(96, 196, FW, 8, 6, "mark", 1))
o.append(tag(tx(96, [PS[13]], 24), ly(196, 10.5), "set_password와 같은 검사", BL, 1, size=26))
o.append(hl(96, 196, FW, 16, 1, "err", 2))
o.append(tag(tx(96, [PS[16]], 24), ly(196, 16), "=로 저장해도 setter가 실행돼요", RED, 2, size=26))
o.append(hl(96, 196, FW, 18, 1, "run", 3))
o.append(tag(tx(96, [PS[18]], 24), ly(196, 18), "검사 통과", GR, 3, size=26))
CFS[0] = 30
RX = 1270
o.append(p(f"position:absolute;left:{RX}px;top:220px;font-size:28px;font-weight:700;color:{SUB}", "메서드와 property 비교", at(4)))
o += table(RX, 270, 554, [["읽기", "get_password()"], ["", "password"], ["바꾸기", "set_password(5678)"], ["", "password = 5678"]], [110, 440], mono=(1,), order0=4, rh=80, fs=28)
o.append(tag(RX, 650, "검사 결과는 같아요\n속성처럼 쓰고 싶으면 property를 골라요", K4, 5, lead=False, w=554, size=28))
W("p-setter", o, "값을 바꾸는 메서드도 속성처럼 쓸 수 있어요. 같은 이름 password로 메서드를 하나 더 만들고 위에 @password.setter를 붙여요. 본문에서 하는 검사는 set_password와 똑같아요. 이제 밖에서 mypass.password = 12처럼 속성에 저장하듯 적어도 setter가 실행돼서 값을 검사해요. 12는 저장되지 않고 5678은 저장돼요. 오른쪽 표에 적은 것처럼 메서드를 호출해도, property를 써도 하는 일은 같아요. 밖에서 속성처럼 쓰고 싶으면 property를 골라요.")

o = [sec("cmp-table")] + head(EB4, "속성을 만드는 다섯 가지 방법 비교", K4)
CWS = [380, 300, 330, 674]
TRo = [["self.points", "읽기, 바꾸기", "제한 없음", "밖에서 바꿔도 되는 값 (대부분 이 방법)"],
       ["self._points", "오류가 안 나요", "안에서만 쓴다는 표시", "안에서 쓰고, 자식 클래스도 쓰는 값"],
       ["self.__points", "이름으로 못 읽어요", "저장하는 이름이 바뀜", "자식 클래스와 이름이 겹치면 안 될 때"],
       ["get_, set_", "메서드 호출", "검사할 수 있음", "읽거나 바꿀 때 검사해야 하는 값"],
       ["@property", "속성처럼 쓰기", "검사할 수 있음", "검사하면서 속성처럼 쓰고 싶을 때"]]
o += table(96, T, 1728, TRo, CWS, order0=None, rh=104, head_=["클래스 안의 코드", "밖에서 쓸 때", "특징", "쓰는 경우"], fs=30, colors=[CD, None, None, None])
for i in range(len(TRo)):
    o.append(spot(i + 1, 96, T + 52 + i * 104, 1728, 104, pad=6, r=12))
o.append(spot_off(len(TRo) + 1))
o.append(caption("어느 방법도 밖에서 쓰는 걸 완전히 막지는 못해요.", 870, len(TRo) + 1))
W("cmp-table", o, "지금까지 본 방법을 한 줄씩 비교해요. 밑줄 없는 이름은 누구나 읽고 바꿔도 되는 속성이고, 대부분의 속성은 이렇게 만들어요. 밑줄 하나는 클래스 안에서만 쓴다는 표시예요. 자식 클래스에서도 써야 하는 속성은 밑줄 하나로 적어요. 밑줄 두 개를 붙이면 저장하는 이름이 바뀌어서, 밖에서도 자식 클래스에서도 적은 이름으로는 찾지 못해요. getter와 setter는 값을 읽고 바꾸는 메서드이고, property를 붙이면 그 메서드를 속성처럼 써요. 다섯 가지 모두 밖에서 쓰는 걸 완전히 막지는 못해요. 대신 어떤 메서드로 값을 다뤄야 하는지 코드를 읽는 사람에게 알려 줘요.")

# ---------- part 5 ----------
o = [sec("t-outset")] + head(EB5, "밖에서 mypass.__password = 0을 실행하면 새 속성이 생겨요", K5)
TO = ["class Secret:", "    def __init__(self):", "        self.__password = 1234", "", "    def check(self, pw):", "        return self.__password == pw", "",
      "mypass = Secret()", "mypass.__password = 0", "print(mypass.check(1234))", "print(mypass.__dict__)"]
TOO = ["True", "{'_Secret__password': 1234, '__password': 0}"]
FW = 1728
o += cell({"id": "c-t1", "lines": TO, "n": 1, "out": TOO}, 96, T, FW)
o.append(hl(96, T, FW, 8, 1, "err", 1))
o.append(tag(tx(96, [TO[8]], 40), ly(T, 8), "비밀번호를 0으로 바꾸려고 했어요", RED, 1))
o.append(tag(tx(96, ["True"], 40), oy(T, 11, 0), "비밀번호는 아직 1234예요", GR, 2))
OO = TOO[1]
a0 = OO.index("'_Secret__password'"); a1 = OO.index("1234") + 4
b0 = OO.index("'__password'"); b1 = len(OO) - 1
yy = oy(T, 11, 1) - LHf() / 2
o.append(p(f"position:absolute;left:{201 + tw(OO[:a0]):.1f}px;top:{yy:.1f}px;font-family:{MONO};font-size:30px;line-height:1.45;white-space:pre;color:{SC};background:{SCBG};border-radius:6px", e(OO[a0:a1]), MARK(3)))
o.append(p(f"position:absolute;left:{201 + tw(OO[:b0]):.1f}px;top:{yy:.1f}px;font-family:{MONO};font-size:30px;line-height:1.45;white-space:pre;color:{RED};background:{K5BG};border-radius:6px", e(OO[b0:b1]), MARK(4)))
o.append(tag(201 + int(tw(OO[:a0])), yy + 90, "원래 비밀번호 속성", SC, 3, lead=False, size=26))
o.append(tag(201 + int(tw(OO[:b0])), yy + 90, "밖에서 새로 생긴 속성", RED, 4, lead=False, size=26))
o.append(caption("파이썬은 클래스 안에 적은 이름만 바꿔요. 밖에서 적은 __password는 새 속성이 돼요.", 944, 5))
W("t-outset", o, "밖에서 mypass.__password = 0을 실행했어요. 오류가 나지 않아서 비밀번호가 바뀐 것 같지만, check(1234)는 여전히 True예요. __dict__를 출력하면 속성이 두 개예요. 파이썬은 클래스 안에 적은 이름만 바꿔요. 밖에서 적은 __password는 그 이름 그대로 저장되니, 13강에서 점으로 속성을 추가했을 때처럼 새 속성이 하나 생겨요. 15강에서 a.shop에 값을 저장하면 클래스 변수는 그대로이고 a에만 새 속성이 생겼던 것과 비슷해요. 비밀번호를 바꾸려면 setter를 써요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요.", ("p5", "오류와 함정"))

o = [sec("t-child")] + head(EB5, "자식 클래스에서는 부모의 __points를 찾지 못해요", K5)
TC = ["class Member:", "    def __init__(self, name):", "        self.name = name", "        self.__points = 0", "", "    def add(self):", "        self.__points = self.__points + 1", "",
      "class VipMember(Member):", "    def add(self):", "        self.__points = self.__points + 2", "", 'lee = VipMember("lee")', "lee.add()"]
ERR = "AttributeError: 'VipMember' object has no attribute '_VipMember__points'"
CFS[0] = 28
FW = 1728
o += cell({"id": "c-t2", "lines": TC, "n": 2, "out": [ERR], "err": True}, 96, 196, FW)
o.append(hl(96, 196, FW, 3, 1, "mark", 1))
o.append(tag(tx(96, [TC[6]], 30), ly(196, 3), "Member 안: _Member__points로 저장", SC, 1, size=26))
o.append(hl(96, 196, FW, 10, 1, "err", 2))
o.append(tag(tx(96, [TC[10]], 30), ly(196, 10), "VipMember 안: _VipMember__points를 찾아요", RED, 2, size=26))
k = ERR.index("'_VipMember__points'")
o.append(underline(3, int(201 + tw(ERR[:k])), int(201 + tw(ERR[:k + 20])), int(oy(196, 14, 0) + 22), RED))
CFS[0] = 30
FY = 950
o.append(mfix(96, FY, "tc-bad", [(None, "self."), (None, "__"), ("st", "points")], [(None, "self."), ("u", "_"), ("st", "points")], 5, size=30, label="부모와 자식이 함께 쓰는 속성에는 밑줄 하나"))
o.append(p(f"position:absolute;left:760px;top:{FY + 8}px;font-size:28px;color:{SUB}", "고친 뒤 lee.add()를 실행하면 lee._points는 2예요", at(5, "fade")))
W("t-child", o, "15강의 VipMember처럼 Member를 상속하고 add를 재정의했어요. 부모 Member 안에 적은 __points는 _Member__points로 저장돼요. 그런데 자식 VipMember 안에 적은 __points는 _VipMember__points로 바뀌고, 그런 속성은 없어서 AttributeError가 나요. 밑줄 두 개는 자식 클래스에서 같은 이름을 써도 부모의 속성과 겹치지 않게 하려고 만든 문법이에요. 부모와 자식이 함께 쓰는 속성은 밑줄 하나로 적어요. 고치고 다시 실행하면 lee._points가 2예요.")

o = [sec("t-paren")] + head(EB5, "property에 괄호를 붙였을 때의 TypeError", K5)
TP = ["class Member:", "    def __init__(self, name):", "        self.name = name", "        self.__points = 0", "", "    @property", "    def points(self):", "        return self.__points", "", 'kim = Member("kim")', "print(kim.points())"]
ERR = "TypeError: 'int' object is not callable"
FW = 1728
o += cell({"id": "c-t3", "lines": TP, "n": 3, "out": [ERR], "err": True}, 96, T, FW)
o.append(hl(96, T, FW, 10, 1, "err", 1))
o.append(tag(tx(96, [TP[10]], 40), ly(T, 10), "메서드처럼 괄호를 붙였어요", RED, 1))
o.append(box(2, 186, int(oy(T, 11, 0) - 28), int(tw(ERR)) + 30, 56, RED))
o.append(tag(tx(96, [ERR], 60), oy(T, 11, 0), "kim.points가 숫자 0이라 0()과 같아요", RED, 2))
FY = cell_bottom(T, {"lines": TP, "out": [1]}) + 60
o.append(fix(96, FY, "print(kim.points())", "print(kim.points)", 3, w=1728))
W("t-paren", o, "property로 만든 points에 메서드처럼 괄호를 붙였어요. kim.points까지만 적어도 메서드가 실행돼서 숫자 0이 나와요. 그 뒤에 괄호를 붙이면 0()처럼 숫자를 함수로 호출하는 코드가 돼서 TypeError가 나요. 오류 메시지의 callable은 괄호를 붙여 호출할 수 있다는 뜻이에요. 괄호를 빼고 kim.points로 적으면 돼요.")

o = [sec("t-noset")] + head(EB5, "setter가 없는 property에는 값을 저장하지 못해요", K5)
ERR = "AttributeError: property 'points' of 'Member' object has no setter"
o += cell({"id": "c-t4", "lines": ["kim.points = 100"], "n": 4, "out": [ERR], "err": True}, 96, T, 1728)
o.append(hl(96, T, 1728, 0, 1, "err", 1))
o.append(tag(tx(96, ["kim.points = 100"], 40), ly(T, 0), "앞 장의 points에는 setter가 없어요", RED, 1))
k = ERR.index("has no setter")
o.append(underline(2, int(201 + tw(ERR[:k])), int(201 + tw(ERR)), int(oy(T, 1, 0) + 24), RED))
DY = 470
o.append(f'<div id="ns-door" style="position:absolute;left:96px;top:{DY}px;width:820px;height:300px;background:{CDBG};border:4px solid {CD};border-radius:28px"></div>')
o.append(p(f"position:absolute;left:136px;top:{DY + 30}px;font-family:{MONO};font-size:32px;font-weight:700;color:{CD}", "kim.points"))
o.append(p(f"position:absolute;left:136px;top:{DY + 110}px;width:740px;height:66px;background:#E6F4EC;border:3px solid {GR};border-radius:14px;font-size:30px;font-weight:700;line-height:60px;padding-left:24px;color:{INK}", "✓ 읽기: @property가 있어요"))
o.append(p(f"position:absolute;left:136px;top:{DY + 196}px;width:740px;height:66px;background:{CARD};border:3px dashed {RED};border-radius:14px;font-size:30px;font-weight:700;line-height:60px;padding-left:24px;color:{RED}", "✕ 바꾸기: setter가 없어요", ' id="ns-set"'))
o.append(pulse(3, "ns-set"))
o.append(tag(980, DY + 60, "읽기 전용 속성이에요", CD, 3, lead=False))
o.append(tag(980, DY + 140, "포인트처럼 밖에서 바꾸면 안 되는 값에는 일부러 setter를 만들지 않아요", INK, 4, lead=False, w=844, size=28))
o.append(tag(980, DY + 250, "밖에서 바꿔야 하면 @points.setter나 add() 같은 메서드를 만들어요", GR, 5, lead=False, w=844, size=28))
o.append(caption("포인트를 직접 바꾸려는 코드는 실행하자마자 이 오류가 나요.", 900, 5))
W("t-noset", o, "앞 장의 Member에는 @property로 만든 읽기용 메서드만 있어요. 그래서 밖에서 kim.points = 100을 실행하면 setter가 없다는 AttributeError가 나요. 1파트에서는 같은 코드가 오류 없이 실행돼서 포인트가 100이 됐어요. 포인트는 add()로만 늘려야 하니 일부러 setter를 만들지 않았어요. 밖에서 바꿔야 하는 값이면 4파트처럼 @points.setter를 만들거나 add() 같은 메서드를 만들어요.")

# ---------- part 6 ----------
o = [sec("x-card")] + head(EB6, "회원 포인트 ①: 10점까지만 적립하고, 밖에서는 읽기만 하기", K6)
XC = ["class Member:", "    goal = 10", "", "    def __init__(self, name):", "        self.name = name", "        self.__points = 0", "", "    def add(self):", "        if self.__points < Member.goal:", "            self.__points = self.__points + 1", "",
      "    @property", "    def points(self):", "        return self.__points", "", "    def __str__(self):", '        return f"{self.name}: 적립 {self.__points}/{Member.goal}점"']
CFS[0] = 28
XT = 200
CB = cell_h({"lines": XC})
o += cell({"id": "c-x1", "lines": XC, "n": 1}, 96, XT, 1728)
for k, (i, n, kind, ti, t_, col) in enumerate([(5, 1, "mark", 5, "속성 이름에 밑줄 두 개를 붙여요", BL), (7, 3, "run", 8, "10점을 넘지 않게 검사해요", GR), (11, 3, "err", 11, "읽기 전용: setter는 만들지 않아요", RED)]):
    o.append(hl(96, XT, 1728, i, n, kind, k + 1))
    o.append(lspot(k + 1, 96 + 87, XT, 1728 - 87, CB, XT + 10 + i * LHf(), n * LHf(), bar=col))
    o.append(tag(tx(96, [XC[ti]], 30), ly(XT, ti), t_, col, k + 1))
o.append(lspot_off(4))
o.append(p(f"position:absolute;left:201px;top:{XT + CB + 14:.0f}px;font-size:24px;color:{GRAY}", "클래스만 만드는 셀이라 출력이 없어요"))
CFS[0] = 30
W("x-card", o, "지금까지 배운 방법으로 회원 클래스를 완성해요. 포인트 속성에는 밑줄 두 개를 붙였어요. add에서는 14강에서 배운 것처럼 if로 검사해서, 목표인 10점을 채우면 더 적립하지 않아요. 포인트를 읽는 property만 만들고 setter는 만들지 않아서 밖에서는 바꾸지 못해요. __str__은 14강에서처럼 회원 정보를 문자열로 반환해요. 이 셀은 클래스만 만들어서 출력이 없어요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요.", ("p6", "실습"))

o = [sec("x-card2")] + head(EB6, "회원 포인트 ②: 열두 번 적립해도 10점이에요", K6)
XC2 = ['kim = Member("kim")', "for i in range(12):", "    kim.add()", "print(kim)", "print(kim.points)"]
XO2 = ["kim: 적립 10/10점", "10"]
FW = 1000
CFS[0] = 36
o += cell({"id": "c-x2", "lines": XC2, "n": 2, "out": XO2}, 96, T, FW)
o.append(hl(96, T, FW, 1, 2, "run", 1))
o.append(tag(tx(96, XC2, 30), ly(T, 1.5), "add()를 열두 번 호출해요", GR, 1))
RX, RW = 1180, 644
o.append(f'<div style="position:absolute;left:{RX}px;top:{T}px;width:{RW}px;height:300px;background:{CARD};border:3px solid {CD};border-radius:26px;overflow:hidden">'
         + p(f"position:absolute;left:32px;top:22px;font-family:{MONO};font-size:30px;font-weight:700;color:{CD}", "kim.points")
         + p(f"position:absolute;left:0;top:80px;width:{RW - 6}px;height:180px;text-align:center;font-family:{MONO};font-size:150px;font-weight:700;line-height:180px;color:{INK}", "10", COUNT(2, 1800)) + '</div>')
o.append(tag(RX, T + 350, "11번째, 12번째 add()는 if에서 막혀요", RED, 3, lead=False, w=RW))
o.append(tag(tx(96, XO2, 40), oy(T, 5, 0), "__str__", SUB, 4, size=26))
o.append(tag(tx(96, XO2, 40), oy(T, 5, 1), "property로 읽은 값", SUB, 4, size=26))
CFS[0] = 30
o.append(caption("클래스 안의 속성 이름을 바꿔도, add()와 points가 그대로면 밖의 코드는 고치지 않아요.", 900, 5))
W("x-card2", o, "앞 셀의 클래스로 회원 kim을 만들고, 7강에서 배운 range로 add를 열두 번 호출했어요. 열한 번째부터는 if에서 막혀서 포인트가 10점에 머물러요. print(kim)은 __str__이 반환한 문장을, print(kim.points)는 property가 반환한 10을 출력해요. 밖의 코드에서는 add()와 points만 써요. 나중에 클래스 안에서 속성 이름이나 저장하는 방식을 바꿔도, 이 두 가지가 그대로면 밖의 코드는 고치지 않아도 돼요.")

o = [sec("x-lock")] + head(EB6, "관리자 비밀번호 ①: 지금 비밀번호를 알아야 바꿔요", K6)
XK = ["class Admin:", "    def __init__(self, password):", "        self.__password = password", "", "    def login(self, pw):", "        if pw == self.__password:", '            print("관리자 화면을 열어요")', "        else:", '            print("비밀번호가 틀렸어요")', "",
      "    def change(self, old, new):", "        if old == self.__password:", "            self.__password = new", '            print("비밀번호를 바꿨어요")', "        else:", '            print("지금 비밀번호가 틀려서 못 바꿔요")']
CFS[0] = 28
CB = cell_h({"lines": XK})
o += cell({"id": "c-x3", "lines": XK, "n": 3}, 96, XT, 1728)
for k, (i, n, col, t_) in enumerate([(2, 1, BL, "받은 번호를 __password에 저장해요"), (4, 5, GR, "맞는지만 확인해요"), (10, 6, OR, "지금 비밀번호가 맞을 때만 바꿔요")]):
    o.append(spot_block(k + 1, 96, XT, i, n))
    o.append(tag(tx(96, [XK[j] for j in range(i, i + n)], 30), ly(XT, i + (n - 1) / 2), t_, col, k + 1))
o.append(spot_off(4))
o.append(p(f"position:absolute;left:201px;top:{XT + CB + 14:.0f}px;font-size:24px;color:{GRAY}", "이 셀도 클래스만 만들어서 출력이 없어요"))
CFS[0] = 30
W("x-lock", o, "쇼핑몰 관리자 화면의 비밀번호를 Secret처럼 클래스로 만들어요. 객체를 만들 때 받은 비밀번호를 밑줄 두 개를 붙인 속성에 저장해요. 밖에서 비밀번호를 읽을 일은 없어서 getter는 만들지 않았어요. login에서는 비밀번호가 맞는지만 확인하고, change에서는 지금 비밀번호가 맞을 때만 새 비밀번호로 바꿔요. 바꾸기 전에 검사한다는 점은 setter와 같아요. 실제 서비스에서는 비밀번호를 코드에 그대로 적지 않지만, 여기서는 클래스를 연습하려고 숫자로 적었어요. 이 셀도 클래스만 만들어서 출력이 없어요.")

o = [sec("x-lock2")] + head(EB6, "관리자 비밀번호 ②: 틀린 번호로는 바꾸지 못해요", K6)
XK2 = ["admin = Admin(1234)", "admin.login(1111)", "admin.change(1111, 5678)", "admin.change(1234, 5678)", "admin.login(5678)"]
XKO = ["비밀번호가 틀렸어요", "지금 비밀번호가 틀려서 못 바꿔요", "비밀번호를 바꿨어요", "관리자 화면을 열어요"]
FW = 1040
CFS[0] = 34
o += cell({"id": "c-x4", "lines": XK2, "n": 4, "out": XKO}, 96, T, FW)
RX, RW = 1180, 644
o.append(obj("admin", [("_Admin__password", "5678")], RX, T, RW, cls="Admin", color=SC, bg=SCBG, fs=28, kw="62%", vid={"_Admin__password": ' id="kk-v" data-start="1234"'}))
for k in range(4):
    o.append(run(k + 1, 96 + 87, T + 10 + (k + 1) * LHf(), FW - 89, LHf()))
o.append(text(3, "kk-v", "5678"))
OXk = tx(96, XKO, 30)
for j, (t_, col) in enumerate([("✕ 로그인", RED), ("✕ 변경", RED), ("✓ 변경", GR), ("✓ 로그인", GR)]):
    o.append(tag(OXk, oy(T, 5, j), t_, col, j + 1, lead=False, size=30, ex=DELAY(250)))
o.append(run_off(5))
CFS[0] = 30
o.append(tag(RX, T + obj_h(1) + 60, "지금 비밀번호가 맞을 때만 값이 바뀌어요", SC, 5, lead=False, w=RW))
o.append(caption("밖의 코드에서는 비밀번호를 읽지 않고 login()과 change()만 호출했어요.", 900, 5))
W("x-lock2", o, "비밀번호 1234로 객체를 만들고 메서드를 차례로 호출해요. 1111을 넣으면 로그인할 수 없고 비밀번호도 바뀌지 않아요. 지금 비밀번호인 1234를 넣은 세 번째 호출에서만 5678로 바뀌고, 그다음부터는 5678로 로그인해요. 오른쪽 값도 이때 바뀌는 걸 보세요. 밖의 코드에서는 비밀번호를 한 번도 읽지 않고 login과 change만 호출했어요.")

# ---------- wrap up ----------
o = [sec("trouble")] + head("정리", "막히면 오류의 마지막 줄부터 봐요", RED)
TR = [("AttributeError: 'Secret' object has no attribute '__password'", "밑줄 두 개로 시작하는 속성을 클래스 밖에서 그 이름으로 읽었어요", "getter, property"),
      ("AttributeError: ... no attribute '_VipMember__points'", "자식 클래스에서 부모의 __points를 썼어요", "밑줄 하나 _points"),
      ("TypeError: 'int' object is not callable", "property에 괄호를 붙였어요", "kim.points"),
      ("AttributeError: property 'points' of 'Member' object has no setter", "setter가 없는 property에 저장했어요", "@points.setter, 메서드"),
      ("RecursionError: maximum recursion depth exceeded", "property 안에서 자기 이름인 self.password를 다시 읽었어요", "self.__password"),
      ("밖에서 __password = 0을 실행했는데 비밀번호가 그대로예요", "__password라는 새 속성이 따로 생겼어요", "setter로 바꾸기"),
      ("_points에 잘못된 값이 들어 있어요", "밖에서 값을 직접 바꿔서 검사를 거치지 않았어요", "add() 같은 메서드")]
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for i, (q, a_, cmd) in enumerate(TR):
    o.append(f'<div style="position:absolute;left:96px;top:{T + i * 98}px;width:1728px;height:98px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             + p(f"width:40px;flex:none;font-size:30px;font-weight:900;color:{RED}", str(i + 1))
             + '<div style="flex:1;display:flex;flex-direction:column;gap:2px">' + p(f"{'font-family:' + MONO + ';' if q.isascii() else ''}font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(q)) + p(f"font-size:24px;color:{SUB}", e(a_)) + '</div>'
             + p(f"{'font-family:' + MONO + ';font-size:24px;' if cmd.replace(',', '').replace(' ', '').isascii() else 'font-size:25px;'}font-weight:700;line-height:1.4;color:{INK};background:#E6F4EC;padding:6px 18px;border-radius:12px;white-space:pre", e(cmd)) + '</div>')
o.append('</div>')
o.append(caption("원인을 모르겠으면 __dict__를 출력해서 저장된 이름과 값을 확인하세요.", 920, 2))
W("trouble", o, "이번 강의에서 자주 나는 오류를 모았어요. 1번은 밑줄 두 개로 시작하는 속성을 밖에서 읽을 때 나요. getter나 property를 만들어서 읽어요. 2번은 자식 클래스에서 부모의 밑줄 두 개짜리 속성을 쓸 때 나요. 함께 쓰는 속성은 밑줄 하나로 적어요. 3번부터 5번은 property에서 나는 오류예요. 그중 5번은 property 안에서 __password 대신 password를 적어서 자기 자신을 끝없이 호출한 경우예요. 6번과 7번은 오류 메시지가 나오지 않아요. 값이 이상하면 __dict__를 출력해서 어떤 이름에 어떤 값이 저장됐는지 확인하세요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};text-rendering:geometricPrecision;font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
CH = [[("self._points", "클래스 안에서만 쓴다는 표시", K2), ("self.__password", "_Secret__password로 저장돼요", K3), ("mypass._Secret__password", "밖에서 읽을 수 있지만 쓰지 마세요", RED), ("__dict__", "저장된 속성 이름과 값 확인하기", SUB)],
      [("get_password(), set_password()", "값을 읽는 메서드, 검사하고 바꾸는 메서드", K4), ("@property", "메서드를 괄호 없이 속성처럼 읽기", K4), ("@password.setter", "=로 저장할 때 검사하기", K4), ("setter 없는 property", "읽기 전용 속성 만들기", K6)]]
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for col, items in enumerate(CH):
    for i, (k, d, c) in enumerate(items):
        o.append(f'<div style="position:absolute;left:{96 + col * 888}px;top:{212 + i * 128}px;width:840px;height:128px;display:flex;flex-direction:column;justify-content:center;gap:8px;border-bottom:2px solid {LINE}">'
                 + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{c};white-space:pre", e(k))
                 + p(f"font-size:28px;color:{INK}", e(d)) + '</div>')
o.append('</div>')
o.append(p(f"position:absolute;left:96px;top:780px;width:1728px;font-size:36px;font-weight:700;line-height:1.4;color:{INK}", "속성은 클래스 안에서만 쓰고, 밖에서는 값을 검사하는 메서드로 바꿔요.", at(2)))
o.append(p(f"position:absolute;left:96px;top:860px;width:1728px;font-size:30px;line-height:1.4;color:{SUB}", "13강부터 16강까지 상품과 회원 클래스로 메서드, 출력, 상속, 캡슐화를 배웠어요.", at(2)))
W("cheatsheet", o, "이번 강의의 코드를 한 장에 모았어요. 밑줄 하나는 클래스 안에서만 쓴다는 표시이고, 밑줄 두 개를 붙이면 앞에 클래스 이름이 붙은 다른 이름으로 저장돼요. 저장된 이름을 알면 밖에서도 읽을 수 있으니 완전히 막는 방법은 아니에요. 밖에서 값을 읽고 바꿔야 하면 getter와 setter를 만들고, setter에서 값을 검사해요. property를 쓰면 이 메서드들을 속성처럼 쓸 수 있고, setter를 만들지 않으면 읽기 전용이 돼요.")

finish([(K1, "왜 필요한가", "밖에서 바뀌는 회원 포인트, 속성과 메서드의 구조", "w-why", "w-big"),
        (K2, "밑줄 하나 _", "안에서만 쓴다는 표시, 밖에서 바꿔 보기", "u-basic", "u-outside"),
        (K3, "밑줄 두 개 __", "AttributeError, 저장된 이름, 밖에서 읽기, 눌러 보기", "d-basic", "d-lab"),
        (K4, "getter와 setter", "읽는 메서드와 검사하는 메서드, @property, 다섯 가지 비교", "g-get", "cmp-table"),
        (K5, "오류와 함정", "밖에서 생긴 새 속성, 자식 클래스, 괄호, setter 없는 property", "t-outset", "t-noset"),
        (K6, "실습", "10점까지만 적립하는 회원, 관리자 비밀번호", "x-card", "x-lock2")],
       "여섯 파트로 나눴어요. 1파트에서는 회원 포인트가 밖에서 음수로 바뀌는 문제를 보고, 이번에 만들 구조를 그림으로 확인해요. 2파트에서는 밑줄 하나, 3파트에서는 밑줄 두 개를 배워요. 4파트에서는 getter, setter와 property로 값을 검사해요. 5파트는 자주 나는 오류, 6파트는 회원 포인트와 관리자 비밀번호 실습이에요. 파트마다 커널을 새로 켜고 위에서부터 차례로 실행해요.",
       "캡슐화와 property")
