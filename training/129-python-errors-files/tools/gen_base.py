import html, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import (spot, spot_off, cursor, cursor_off, ring, box, underline, lspot, lspot_off, run, run_off, text,  # noqa: E402
                       link, _svg, pulse, shake, shine, grow, zoom, zoom_off, pan, keys, COUNT, SLAM, STAGGER, DIM, DELAY, WIPE, MARK, MORPH, MORPH_FROM, tok)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
JP = "#B8560F"          # Jupyter, same as chapters 09 and 10
SEL = "#2F7DE1"         # selected cell bar, like VS Code's focus color
K1, K1BG = "#1E5FA8", "#E5EEF8"
K2, K2BG = "#A0620A", "#F7EEDD"
K3, K3BG = TEAL, "#E2F2F3"
K4, K4BG = "#A23B72", "#F6E7EF"
K5, K5BG = RED, "#F8E6E6"
K6, K6BG = PUR, "#ECE7F8"
BR, BRBG = "#9A5B13", "#FBF0E0"      # 붕어빵 (an object)
MD, MDBG = "#5B4636", "#EFE8DF"      # 틀 (the class)
CR, CRBG = "#2F7D6B", "#E3F2EE"      # 슈크림 붕어빵 (child class)
W_ = "#E6E9EF"
KO = lambda s: any('가' <= ch <= '힣' for ch in s)
REAL = " 출력은 실제로 실행한 결과예요."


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


def sec(sid, transition="fade", bg="#F6F5F1"):
    return f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">'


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


def obj(name, rows, left, top, w=440, color=BR, bg=BRBG, cls="Bread", attrs="", sid=None, rh=60, empty=None, fs=28, vid=None, kw="44%"):
    """A 붕어빵 (object) as a card: its name on a band, one line per attribute.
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
    """A 붕어빵 틀 (class): a thick dashed frame, the class line on top, what it holds inside."""
    idp = f' id="{sid}"' if sid else ""
    hh = f"height:{h}px;" if h else ""
    body = "".join(p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.5;color:{INK};white-space:pre", e(l) if l else "&#160;") for l in lines)
    return (f'<div{idp}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;{hh}background:{bg};border:6px dashed {color};border-radius:30px;padding:24px 34px;display:flex;flex-direction:column;gap:10px">'
            + '<div style="display:flex;flex-direction:row;align-items:center;gap:14px">' + p(f"font-size:22px;font-weight:700;color:#FFFFFF;background:{color};border-radius:10px;padding:4px 14px", "틀")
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
    t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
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
    t.append(p(f"position:absolute;left:96px;top:944px;width:1728px;font-size:28px;color:{SUB}", f"{page['ready']}쪽은 프로젝트 준비, {page['trouble']}–{page['cheatsheet']}쪽은 막힐 때와 한 장 요약이에요."))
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
    cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
           f'<p style="font-size:28px;font-weight:700;color:{accent};letter-spacing:2px">풀스택 AI/AX 엔지니어 · 파이썬 백엔드 1강</p>',
           f'<h1{SLAM(1)} style="font-size:{h1size}px;font-weight:900;line-height:1.1;color:#F6F5F1">{h1}</h1>',
           f'<p style="font-size:40px;line-height:1.4;color:#BFC6D4">{sub}</p>']
    cov.append('<div id="cov-code" style="position:absolute;left:880px;top:250px;width:920px;height:580px;background:#252B36;border-radius:24px;padding:44px 52px;display:flex;flex-direction:column;justify-content:center;gap:4px">')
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
            cs += p(f"width:{cw}px;flex:none;font-family:{MONO if (k in mono and not KO(c)) else SANS};font-size:{fs}px;font-weight:{700 if (k == 0 or k in mono) else 500};color:{col};white-space:pre", e(c))
        o.append(f'<div{at(order0 + i if order0 else None, anim)} style="position:absolute;left:{left}px;top:{y + i * rh}px;width:{w}px;height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">{cs}</div>')
    return o


def code_big(left, top, s, size=40, color=INK, attrs=""):
    return p(f"position:absolute;left:{left}px;top:{top}px;font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.3;white-space:pre;color:{color}", e(s), attrs)


def cell_bottom(top, c):
    return int(top + cell_h(c))


def spot_block(order, left, top, i, n, w=1728):
    return spot(order, left + 87, top + 10 + i * LHf() - 4, w - 89, n * LHf() + 8, pad=6, r=12, dim=0.55)




def L(text):
    return text.rstrip("\n").split("\n")




def rng(lines, a, b):
    """Lines a..b of a file, counted from 1 like the editor's line numbers."""
    return lines[a - 1:b]


def ded(lines, n):
    """The same lines with n leading spaces taken off (to show a method's inside at a readable size)."""
    return [l[n:] if l.startswith(" " * n) else l for l in lines]


def etw(s, fs):
    return sum(fs * (1.0 if '가' <= ch <= '힣' else 0.6) for ch in s)


TABH = 56
KO = lambda s: any('가' <= ch <= '힣' for ch in s)


def editor(eid, name, lines, left, top, w, fs=26, nums=None, attrs="", color=BL, h=None, start=1):
    """A VS Code-like file: a tab with the file name, gray line numbers, the code. Returns (html, geometry).
    nums: list of line labels, False for none, None for start, start+1, ... A line "⋮" draws a gray gap."""
    lh = fs * 1.45
    gw = 0 if nums is False else 70
    labels = [] if nums is False else (nums or [str(start + i) for i in range(len(lines))])
    hh = h or (TABH + 36 + len(lines) * lh)
    o = [f'<div id="{eid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh:.0f}px;background:{CARD};border:2px solid {LINE};border-radius:16px;overflow:hidden">',
         f'<div style="position:absolute;left:0;top:0;width:{w}px;height:{TABH}px;background:#EEF0F3;border-bottom:2px solid {LINE}"></div>',
         p(f"position:absolute;left:0;top:0;height:{TABH}px;padding:0 26px;background:{CARD};border-right:2px solid {LINE};border-top:4px solid {color};font-family:{MONO};font-size:24px;font-weight:700;line-height:{TABH - 6}px;color:{INK};white-space:nowrap", e(name))]
    if gw:
        o.append(f'<div style="position:absolute;left:0;top:{TABH + 16}px;width:{gw}px">' + "".join(
            p(f"height:{lh:.2f}px;font-family:{MONO};font-size:{fs * 0.8:.0f}px;line-height:{lh:.2f}px;text-align:right;padding-right:6px;color:#A3A9B4", "" if l == "⋮" else e(n))
            for n, l in zip(labels, lines)) + '</div>')
    body = "".join(p(f"height:{lh:.2f}px;font-family:{SANS if l == '⋮' else MONO};font-size:{fs}px;line-height:{lh:.2f}px;white-space:pre;color:{GRAY if l == '⋮' else INK}", e(l) if l else "&#160;") for l in lines)
    o.append(f'<div style="position:absolute;left:{gw}px;top:{TABH}px;right:0;padding:16px 24px;background:{CARD};display:flex;flex-direction:column">{body}</div>')
    o.append('</div>')
    g = {"left": left, "top": top, "w": w, "fs": fs, "lh": lh, "tx": left + 2 + gw + 24, "y0": top + 2 + TABH + 16, "h": hh, "n": len(lines)}
    return "".join(o), g


def gly(g, i):
    """Center y of line i (from 0) of an editor or terminal."""
    return g["y0"] + i * g["lh"] + g["lh"] / 2


def gtop(g, i):
    return g["y0"] + i * g["lh"]


def gx(g, s):
    """x right after the text s drawn from the start of a line."""
    return g["tx"] + etw(s, g["fs"])


def gend(g, lines, gap=30):
    return int(max(gx(g, l) for l in lines) + gap)


def ibox(order, g, col, i0, i1, color, right=None, anim="fade", extra=""):
    """A tinted box behind lines i0..i1 that starts at indent column col: one level of indentation."""
    x = g["tx"] + col * 0.6 * g["fs"] - 10
    y = gtop(g, i0) - 2
    r = right if right is not None else g["left"] + g["w"] - 14
    return f'<div{at(order, anim)}{extra} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{r - x:.0f}px;height:{(i1 - i0 + 1) * g["lh"] + 4:.0f}px;background:{color}1A;border-left:6px solid {color};border-radius:8px"></div>'


def lband(order, g, i, n=1, kind="err", anim="fade"):
    """Tints editor lines i..i+n-1 (run, skip, err, mark)."""
    x = g["left"] + 2 + (70 if g["tx"] - g["left"] > 30 else 0)
    return f'<div{at(order, anim)} style="position:absolute;left:{x}px;top:{gtop(g, i):.1f}px;width:{g["left"] + g["w"] - 2 - x}px;height:{n * g["lh"]:.1f}px;background:{HL[kind]}"></div>'


TERM_BG = "#1D2330"


def tint(order, g, i, n, color, dark=False, anim="fade"):
    """A colored band with a bar on the left behind lines i..i+n-1 of an editor (or a terminal with dark=True)."""
    if dark:
        x, w, a = g["left"] + 8, g["w"] - 16, "55"
    else:
        x = g["left"] + 2 + (70 if g["tx"] - g["left"] > 30 else 0)
        w, a = g["left"] + g["w"] - 2 - x, "1F"
    return f'<div{at(order, anim)} style="position:absolute;left:{x}px;top:{gtop(g, i):.1f}px;width:{w}px;height:{n * g["lh"]:.1f}px;background:{color}{a};border-left:6px solid {color};border-radius:4px"></div>'


def tcolor(l):
    if re.match(r"[A-Za-z]+(Error|Exception)\b", l):
        return "#FF8A80"
    if l.startswith("Traceback") or l.startswith("  File"):
        return "#9AA3B2"
    if l.strip() and set(l.strip()) <= set("^~"):
        return "#FF8A80"
    return "#E6E9EF"


def term(tid, runs, left, top, w, fs=22, h=None, attrs="", inner=None, prompt=True):
    """A dark terminal. runs: [(command, output lines)]. Returns (html, geometry). inner: id of a wrapper for pan()."""
    lh = fs * 1.45
    rows = []
    for c, outl in runs:
        if prompt:
            rows.append(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:#FFFFFF", f'<span style="color:#7DD3A0">$ </span>{e(c)}'))
        rows += [p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{tcolor(l)}", e(l) if l else "&#160;") for l in outl]
    n = len(rows)
    hh = h or (44 + 28 + n * lh)
    wrap = f'<div id="{inner}" style="display:flex;flex-direction:column">' + "".join(rows) + '</div>' if inner else "".join(rows)
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh:.0f}px;background:{TERM_BG};border-radius:16px;overflow:hidden">',
         p(f"position:absolute;left:22px;top:0;height:44px;font-size:20px;font-weight:700;line-height:44px;color:#9AA3B2", "터미널"),
         f'<div style="position:absolute;left:0;top:44px;right:0;bottom:0;padding:14px 22px;background:{TERM_BG};overflow:hidden;display:flex;flex-direction:column">{wrap}</div></div>']
    g = {"left": left, "top": top, "w": w, "fs": fs, "lh": lh, "tx": left + 22, "y0": top + 44 + 14, "h": hh, "n": n}
    return "".join(o), g


def qnum(i, color, size=44):
    return num(i, color, size)

