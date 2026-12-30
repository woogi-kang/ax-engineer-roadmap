"""Generates every slide of the class deck (24) and slides/deck.json.

Story: keeps writing in basics.ipynb from chapters 12-23. Starts from a shop product kept in a dictionary with a
separate function, draws the Product class as a box of names and each object as a card of values, and shows that int,
str and list were classes all along. Part 2 makes an empty class and adds attributes by hand. Part 3 builds __init__
step by step from a chapter 19 function (setup(product, ...) moved into the class, product renamed to self), follows
self while a and b are made, and reads self.name = name side by side. Part 4 adds methods and shows a.intro() is
Product.intro(a). Part 5 collects the usual errors, and part 6 is a product order, a notebook label and member points.
Every cell and output comes from tools/demo.sh (tools/run_nb.py runs the cells with the project kernel).
Highlights (tools/HIGHLIGHT.md): line spotlight, run band, text() value changes, DELAY on labels, fly,
magic move of self between s-self1 and s-self2, DIM on the steps, spotlight on table rows, a cursor on the lab button,
pen underlines and boxes, MARK on fixed letters, shake on a failure, COUNT on the total, SLAM and shine on the cover.
Usage: python3 tools/gen.py slides
"""

import html, json, os, re, sys




OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, NAVY, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#1E3F8F", "#0F7C86", "#6A7180"
JP = "#B8560F"          # Jupyter, same as chapters 09 and 10
SEL = "#2F7DE1"         # selected cell bar, like VS Code's focus color
WIN, MAC = BL, "#3D4250"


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
    return f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">'


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


def caption(text, top=944):
    return p(f"position:absolute;left:96px;top:{top}px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{INK}", text, ' id="caption" data-build-in="rise"')


def num(i, color, size=56, extra=""):
    return p(f"width:{size + 16}px;height:{size + 16}px;flex:none;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.6:.0f}px;font-weight:900;line-height:{size + 16}px;text-align:center;{extra}", str(i))


def kbd(text, size=30, color=INK):
    """Key caps. Keys joined with + are pressed together; keys split by spaces are separate keys."""
    if " " in text:
        return '<div style="display:flex;flex-direction:row;align-items:center;gap:14px">' + "".join(kbd(t, size, color) for t in text.split()) + '</div>'
    caps = []
    for k in text.split("+"):
        caps.append(p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.2;white-space:nowrap;color:{color};background:#FFFFFF;border:2px solid #C9CED8;border-bottom-width:5px;border-radius:10px;padding:6px 14px", e(k)))
    plus = p(f"font-size:{size * 0.8:.0f}px;font-weight:700;color:{GRAY}", "+")
    return f'<div style="display:flex;flex-direction:row;align-items:center;gap:8px">' + plus.join(caps) + '</div>'


def key_pair(win, mac, size=30):
    """Windows and Mac keys side by side, labelled."""
    lab = lambda t, c: p(f"width:110px;flex:none;font-size:22px;font-weight:700;color:{c}", t)
    return ('<div style="display:flex;flex-direction:column;gap:12px">'
            + '<div style="display:flex;flex-direction:row;align-items:center;gap:12px">' + lab("Windows", WIN) + kbd(win, size) + '</div>'
            + '<div style="display:flex;flex-direction:row;align-items:center;gap:12px">' + lab("Mac", MAC) + kbd(mac, size) + '</div></div>')


# ---------- notebook mock (each cell keeps its id across scenes) ----------
LH = 38          # code line height (26px * 1.45)


def cell_h(c):
    h = 22 + LH * len(c.get("lines", [""]))
    if c.get("kind") == "mdr":
        h = 20 + sum(56 if l.startswith("# ") else LH for l in c["lines"])
    if c.get("out"):
        h += 10 + LH * len(c["out"])
    return h


def WIDE(t):
    """Draws each Hangul syllable two monospace columns wide, like a terminal."""
    return re.sub(r"([\uac00-\ud7a3])", r'<span style="display:inline-block;width:1.2em;text-align:center">\1</span>', t)


def cell(c, left, top, w, sel=None, mode="cmd", pre="", attrs=""):
    """c: dict(id, kind code|md|mdr, lines, n, out, err). sel: id of the selected cell."""
    kind, lines, n = c.get("kind", "code"), c.get("lines", [""]), c.get("n")
    chosen = sel == c["id"]
    edit = chosen and mode == "edit"
    o = [f'<div id="{pre}{c["id"]}"{attrs or c.get("attrs", "")} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:column;gap:10px">']
    bar = f'<div style="width:7px;flex:none;border-radius:4px;background:{SEL if chosen else "transparent"}"></div>'
    gutter = p(f"width:58px;flex:none;font-family:{MONO};font-size:20px;color:{GRAY};text-align:right;padding-top:12px", "" if kind != "code" else (f"[{n}]" if n else "[ ]"))
    if kind == "mdr":
        body = "".join(p(f"font-size:{40 if l.startswith('# ') else 26}px;font-weight:{700 if l.startswith('# ') else 400};line-height:1.4;color:{INK}",
                         e(l[2:]) if l.startswith("# ") else ("• " + e(l[2:]) if l.startswith("- ") else e(l))) for l in lines)
        box = f'<div style="flex:1;padding:6px 18px;display:flex;flex-direction:column">{body}</div>'
    else:
        bd = f"3px solid {SEL}" if edit else f"2px solid {LINE}"
        bg = "#FFFFFF" if kind == "code" else "#FAF8F3"
        txt = "".join(p(f"font-family:{MONO};font-size:26px;line-height:1.45;white-space:pre;color:{INK}", (e(l) if l else "&#160;") + ('<span style="color:' + SEL + ';font-weight:700">|</span>' if edit and i == len(lines) - 1 else ""))
                      for i, l in enumerate(lines))
        tag = p(f"position:absolute;right:14px;bottom:8px;font-size:18px;color:{GRAY}", "Python" if kind == "code" else "Markdown")
        box = f'<div style="flex:1;position:relative;background:{bg};border:{bd};border-radius:10px;padding:8px 18px 8px;display:flex;flex-direction:column">{txt}{tag}</div>'
    o.append(f'<div style="display:flex;flex-direction:row;gap:10px;align-items:stretch">{bar}{gutter}{box}</div>')
    if c.get("out"):
        wide = WIDE if c.get("wide") else (lambda t: t)
        col = lambda l: RED if c.get("err") and re.match(r"[A-Za-z]+(Error|Interrupt)", l) else INK   # only the error line is red
        o.append(''.join(p(f"margin-left:85px;padding:0 20px;font-family:{MONO};font-size:26px;line-height:1.45;white-space:pre;color:{col(l)}", wide(e(l)) if l else "&#160;") for l in c["out"]))
    o.append('</div>')
    return o


def notebook(cells, left, top, w, sel=None, mode="cmd", pre="", bar=True, gap=22, file="notebook.ipynb", toolbar=True):
    o = []
    y = top
    if bar:
        tools = ["+ Code", "+ Markdown", "▷ Run All", "↻ Restart", "Clear All Outputs", "Variables"] if toolbar else []
        o.append(f'<div id="{pre}nb-bar" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:64px;background:#ECEAE3;border-radius:14px;display:flex;flex-direction:row;align-items:center;padding:0 20px;gap:18px">'
                 + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{INK};white-space:nowrap", e(file))
                 + "".join(p(f"font-size:19px;color:{SUB};white-space:nowrap", e(t)) for t in tools) + '<div style="flex:1"></div>'
                 + p(f"font-size:19px;font-weight:700;color:{GR};background:#E6F4EC;border-radius:8px;padding:4px 12px;white-space:nowrap", ".venv (Python 3.14.6)") + '</div>')
        y += 88
    for c in cells:
        o += cell(c, left, y, w, sel, mode, pre)
        y += cell_h(c) + gap
    return o




def C(base, **kw):
    d = dict(base)
    d.update(kw)
    return d


TRUE_C, FALSE_C = GR, RED


def tf(v, size=26):
    """True / False chip."""
    c = TRUE_C if v == "True" else FALSE_C
    bg = "#E6F4EC" if v == "True" else "#F8E6E6"
    return p(f"display:inline-block;font-family:{MONO};font-size:{size}px;font-weight:700;color:{c};background:{bg};border-radius:10px;padding:2px 14px;white-space:nowrap", v)


def mono(text, size=28, color=INK, bg="#F1F0EC", extra=""):
    return p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.4;color:{color};background:{bg};border-radius:10px;padding:4px 16px;white-space:pre;{extra}", e(text))


def card(left, top, w, h, inner, color=None, attrs="", extra="", bg=CARD):
    bt = f"border-top:10px solid {color};" if color else ""
    return (f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{bg};border:2px solid {LINE};{bt}border-radius:20px;'
            f'padding:24px 30px;display:flex;flex-direction:column;gap:14px;{extra}">' + inner + '</div>')


def var_box(sid, name, value, left, top, color=BL, w=420, attrs=""):
    """A variable drawn as a box with its name on top."""
    return (f'<div id="{sid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:230px;background:{CARD};border:3px solid {color};border-radius:22px;display:flex;flex-direction:column;overflow:hidden">'
            + p(f"height:70px;flex:none;background:{color};color:#FFFFFF;font-family:{MONO};font-size:34px;font-weight:700;line-height:70px;padding:0 26px", e(name))
            + f'<div style="flex:1;display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:72px;font-weight:700;color:{INK}", e(value)) + '</div></div>')


def chain(rows, left, top, w, start=1, color=PUR, gap=74):
    """Evaluation steps shown one per click: (expression, result chip or None, label)."""
    o = []
    for i, (expr, res, lbl) in enumerate(rows):
        y = top + i * gap
        o.append(f'<div data-build-in="rise order {start + i}" style="position:absolute;left:{left}px;top:{y}px;width:{w}px;height:{gap - 12}px;display:flex;flex-direction:row;align-items:center;gap:18px">'
                 + (p(f"width:110px;flex:none;font-size:22px;font-weight:700;color:{color}", e(lbl)) if lbl is not None else "")
                 + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:pre", expr)
                 + (f'<x-shape kind="arrow-right" style="width:44px;height:26px;flex:none;background:#C9CED8"></x-shape>' + tf(res) if res else "") + '</div>')
    return o


NB = "basics.ipynb"
K1, K1BG = "#1E5FA8", "#E5EEF8"
K2, K2BG = "#A0620A", "#F7EEDD"
K3, K3BG = TEAL, "#E2F2F3"
K4, K4BG = "#A23B72", "#F6E7EF"
T6, T6BG = K4, K4BG
def slots(items, left, top, w=170, h=96, hi=(), top_lbl=True, attrs="", fs=34, color=None, bg=None):
    """List items in a row of boxes with index numbers above."""
    c, b = color or T6, bg or T6BG
    o = [f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;display:flex;flex-direction:row;gap:8px">']
    for i, it in enumerate(items):
        on = i in hi
        o.append('<div style="display:flex;flex-direction:column;align-items:center;gap:8px">'
                 + (p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{c}", str(i)) if top_lbl else "")
                 + p(f"width:{w}px;height:{h}px;border-radius:14px;border:3px solid {c if on else LINE};background:{b if on else CARD};font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:{h - 6}px;text-align:center;color:{INK};white-space:pre", e(it)) + '</div>')
    o.append('</div>')
    return "".join(o)


def grid(rows, left=0, top=0, cw=150, ch=84, hi=(), attrs="", fs=32, lbl=24, cols=None, color=T6, inline=False, bg=None):
    """A list of lists drawn as a table: row numbers on the left, column numbers on top.
    hi: set of (row, col) cells to highlight. cols: optional names under the column numbers."""
    pos = "" if inline else f"position:absolute;left:{left}px;top:{top}px;"
    rw = lbl * 2 + 12
    o = [f'<div{attrs} style="{pos}display:flex;flex-direction:column;gap:6px">']
    head_ = f'<div style="width:{rw}px;flex:none"></div>' + "".join(
        p(f"width:{cw}px;flex:none;text-align:center;font-family:{MONO};font-size:{lbl}px;font-weight:700;color:{color};line-height:1.2", str(j) + (f'<br><span style="font-family:{SANS};font-size:{lbl - 4}px;color:{GRAY}">{e(cols[j])}</span>' if cols else ""))
        for j in range(len(rows[0])))
    o.append(f'<div style="display:flex;flex-direction:row;gap:6px">{head_}</div>')
    for i, r in enumerate(rows):
        cells = "".join(p(f"width:{cw}px;height:{ch}px;flex:none;border-radius:10px;border:3px solid {color if (i, j) in hi else LINE};background:{(bg or T6BG) if (i, j) in hi else CARD};"
                          f"font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:{ch - 6}px;text-align:center;color:{INK};white-space:pre", e(str(v))) for j, v in enumerate(r))
        o.append(f'<div style="display:flex;flex-direction:row;gap:6px;align-items:center">' + p(f"width:{rw}px;flex:none;text-align:right;padding-right:8px;font-family:{MONO};font-size:{lbl}px;font-weight:700;color:{color}", str(i)) + cells + '</div>')
    o.append('</div>')
    return "".join(o)


def row_card(left, top, w, h, code, res, desc, start, color, bg, code_w=380):
    """One line: code, its result, and what it means."""
    return (f'<div data-build-in="rise order {start}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{CARD};border:2px solid {LINE};border-radius:16px;padding:0 22px;display:flex;flex-direction:row;align-items:center;gap:18px">'
            + f'<div style="width:{code_w}px;flex:none">' + mono(code, 24, color, bg, "display:inline-block") + '</div>'
            + (tf(res, 24) if res in ("True", "False") else p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{INK};white-space:pre", e(res)))
            + p(f"flex:1;font-size:21px;color:{SUB}", e(desc)) + '</div>')




def lockers(pairs, left=0, top=0, w=200, h=170, color=K1, bg=K1BG, hi=(), attrs="", fs=34, kfs=24, gap=12, inline=False, mode=None):
    """A dictionary drawn as a row of lockers: the key is written on the door band, the value sits inside.
    mode "key" or "val" dims the other half (for keys() and values())."""
    pos = "" if inline else f"position:absolute;left:{left}px;top:{top}px;"
    o = [f'<div{attrs} style="{pos}display:flex;flex-direction:row;gap:{gap}px">']
    for i, (k, v) in enumerate(pairs):
        on = i in hi or mode is not None
        kc = color if (on and mode != "val") else "#ECEAE3"
        kt = "#FFFFFF" if (on and mode != "val") else (GRAY if mode == "val" else INK)
        vt = "#B4B9C3" if mode == "key" else INK
        o.append(f'<div style="width:{w}px;height:{h}px;flex:none;border-radius:14px;border:3px solid {color if on else "#C9CED8"};background:{bg if (on and mode != "key") else CARD};display:flex;flex-direction:column;overflow:hidden">'
                 + p(f"height:{kfs + 26}px;flex:none;background:{kc};color:{kt};font-family:{MONO};font-size:{kfs}px;font-weight:700;line-height:{kfs + 26}px;text-align:center;white-space:pre", e(k))
                 + '<div style="flex:1;display:flex;align-items:center;justify-content:center;position:relative">'
                 + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{vt};white-space:pre", e(v))
                 + f'<div style="position:absolute;right:10px;top:50%;width:7px;height:34px;margin-top:-17px;border-radius:4px;background:#D5D8DE"></div></div></div>')
    o.append('</div>')
    return "".join(o)


def label(text, left, top, color, attrs="", w=700, size=26):
    return p(f"position:absolute;left:{left}px;top:{top}px;width:{w}px;font-family:{MONO if text.isascii() else SANS};font-size:{size}px;font-weight:700;color:{color}", e(text), attrs)




def chip(text, color=K1, bg=K1BG, fs=30, extra=""):
    return p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.2;color:{INK};background:{bg};border:3px solid {color};border-radius:999px;padding:6px 22px;white-space:pre;{extra}", e(text))



def warn(left, top, w, h, title, body, attrs="", color=RED):
    return card(left, top, w, h, '<div style="display:flex;flex-direction:row;align-items:center;gap:14px">' + f'<x-icon name="Warning" style="width:40px;height:40px;color:{color}"></x-icon>'
                + p(f"font-size:28px;font-weight:700;color:{INK}", title) + '</div>' + p(f"font-size:24px;line-height:1.5;color:{INK}", body), color, attrs)


def note_card(left, top, w, h, title, body, color=None, attrs="", extra=""):
    return card(left, top, w, h, p(f"font-size:28px;font-weight:700;color:{INK}", title) + p(f"font-size:24px;line-height:1.5;color:{INK}", body), color, attrs, extra)




# ---------- control flow pictures ----------
HL = {"run": "rgba(31,138,76,0.16)", "skip": "rgba(106,113,128,0.20)", "err": "rgba(163,49,49,0.14)", "mark": "rgba(36,89,201,0.14)"}
HLT = {"run": GR, "skip": GRAY, "err": RED, "mark": BL}
LINE_H = 37.7


def hl(left, top, w, i, n=1, kind="run", order=1, tag=None):
    """Tints code lines i..i+n-1 of a cell drawn by cell(c, left, top, w). tag: small word at the right end."""
    y = top + 10 + i * LINE_H
    at = f' data-build-in="fade order {order}"' if order else ""
    t = p(f"position:absolute;right:120px;top:0;font-size:19px;font-weight:700;line-height:{LINE_H:.0f}px;color:{HLT[kind]}", e(tag)) if tag else ""
    return f'<div{at} style="position:absolute;left:{left + 87}px;top:{y:.0f}px;width:{w - 89}px;height:{n * LINE_H:.0f}px;background:{HL[kind]};border-radius:6px">{t}</div>'


_fl = [0]


def flow(left, top, w, h, nodes, edges, attrs=""):
    """A small flowchart. nodes: dict(x, y, w, h, kind box|diamond|pill, text, color, bg, order, fs, mono).
    edges: dict(pts [(x, y), ...], color, order, label, lx, ly). Coordinates are inside the w x h area."""
    o = [f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px">']
    for ed in edges:
        _fl[0] += 1
        mid = f"fa{_fl[0]}"
        col = ed.get("color", "#9AA1AE")
        at = f' data-build-in="fade order {ed["order"]}"' if ed.get("order") else ""
        pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in ed["pts"])
        dash = ' stroke-dasharray="12 10"' if ed.get("dash") else ""
        o.append(f'<svg{at} style="position:absolute;left:0;top:0;width:{w}px;height:{h}px" viewBox="0 0 {w} {h}">'
                 f'<defs><marker id="{mid}" markerUnits="userSpaceOnUse" markerWidth="24" markerHeight="24" refX="20" refY="12" orient="auto"><path d="M0,0 L24,12 L0,24 z" fill="{col}"/></marker></defs>'
                 f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round"{dash} marker-end="url(#{mid})"/></svg>')
        if ed.get("label"):
            o.append(p(f"position:absolute;left:{ed['lx']}px;top:{ed['ly']}px;font-size:24px;font-weight:700;color:{col};white-space:nowrap", e(ed["label"]), at))
    for nd in nodes:
        x, y, nw, nh = nd["x"], nd["y"], nd["w"], nd["h"]
        col, bg = nd.get("color", GRAY), nd.get("bg", CARD)
        at = f' data-build-in="{nd.get("anim", "rise")} order {nd["order"]}"' if nd.get("order") else ""
        fs = nd.get("fs", 26)
        font = MONO if nd.get("mono", True) else SANS
        txt = p(f"font-family:{font};font-size:{fs}px;font-weight:700;line-height:1.3;color:{nd.get('tc', INK)};text-align:center;white-space:pre", e(nd["text"]))
        if nd.get("kind") == "diamond":
            o.append(f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{nw}px;height:{nh}px">'
                     f'<svg style="position:absolute;left:0;top:0;width:{nw}px;height:{nh}px" viewBox="0 0 {nw} {nh}"><polygon points="{nw / 2:.0f},3 {nw - 3},{nh / 2:.0f} {nw / 2:.0f},{nh - 3} 3,{nh / 2:.0f}" fill="{bg}" stroke="{col}" stroke-width="4"/></svg>'
                     f'<div style="position:absolute;left:{nw * 0.18:.0f}px;top:0;width:{nw * 0.64:.0f}px;height:{nh}px;display:flex;align-items:center;justify-content:center">{txt}</div></div>')
        else:
            rad = "999px" if nd.get("kind") == "pill" else "16px"
            o.append(f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{nw}px;height:{nh}px;background:{bg};border:3px solid {col};border-radius:{rad};display:flex;align-items:center;justify-content:center;padding:0 14px">{txt}</div>')
    o.append('</div>')
    return "".join(o)


def side(left, top, w, h, title, lines, out, color, bg, attrs="", fs=24, tag=None, dashed=False):
    """A code panel with its real output, for long-versus-short comparisons."""
    code = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{INK}", e(l) if l else "&#160;") for l in lines)
    res = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{SUB}", e(l)) for l in out)
    bd = f"3px dashed {color}" if dashed else f"2px solid {LINE}"
    tg = p(f"font-size:20px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px", e(tag)) if tag else ""
    return (f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{CARD};border:{bd};border-top:10px solid {color};border-radius:20px;padding:20px 28px;display:flex;flex-direction:column;gap:12px">'
            + '<div style="display:flex;flex-direction:row;align-items:center;gap:14px">' + p(f"font-size:26px;font-weight:700;color:{INK}", e(title)) + tg + '</div>'
            + f'<div style="display:flex;flex-direction:column">{code}</div>'
            + (f'<div style="display:flex;flex-direction:column;border-top:2px solid {LINE};padding-top:8px">{res}</div>' if out else "") + '</div>')


def yes_no(left, top, kind, text, order=None, w=None):
    at = f' data-build-in="rise order {order}"' if order else ""
    c, b = (GR, "#E6F4EC") if kind else (RED, "#F8E6E6")
    ws = f"width:{w}px;" if w else ""
    return p(f"position:absolute;left:{left}px;top:{top}px;{ws}font-size:24px;font-weight:700;color:{c};background:{b};border-radius:10px;padding:6px 16px;white-space:nowrap", e(text), at)


def table(left, top, w, cols, rows, order0=1, color=K3, rh=60, attrs_each=True, hi=()):
    """A small trace table: header row, then one row per click."""
    o = [f'<div data-build-in="fade order {order0}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:44px;display:flex;flex-direction:row;gap:12px;padding:0 20px">'
         + "".join(p(f"width:{cw}px;flex:none;font-family:{MONO};font-size:21px;font-weight:700;color:{GRAY};white-space:nowrap", e(c)) for c, cw in cols) + '</div>']
    for i, r in enumerate(rows):
        on = i in hi
        at = f' data-build-in="rise order {order0 + i}"' if attrs_each else ""
        cells_ = ""
        for (c, cw), v in zip(cols, r):
            cells_ += f'<div style="width:{cw}px;flex:none">' + (tf(v, 20) if v in ("True", "False") else p(f"font-family:{MONO if v.isascii() else SANS};font-size:24px;font-weight:700;color:{INK};white-space:nowrap", e(v))) + '</div>'
        o.append(f'<div{at} style="position:absolute;left:{left}px;top:{top + 50 + i * (rh + 8)}px;width:{w}px;height:{rh}px;background:{(K3BG if color == K3 else K4BG) if on else CARD};border:2px solid {color if on else LINE};border-radius:14px;padding:0 20px;display:flex;flex-direction:row;align-items:center;gap:12px">{cells_}</div>')
    return o




K5, K5BG = RED, "#F8E6E6"
K6, K6BG = PUR, "#ECE7F8"
REAL = " 출력은 실제로 실행한 결과예요."

def arrow(w=60, color="#C9CED8"):
    return f'<x-shape kind="arrow-right" style="width:{w}px;height:30px;flex:none;background:{color}"></x-shape>'


def fn_box(left, top, inp, name, out, color, bg, order=None, w=1728, h=104, inw=420, outw=420, fs=28):
    """A function drawn as a machine: input chip, arrow, named box, arrow, output chip."""
    at = f' data-build-in="rise order {order}"' if order else ""
    return (f'<div{at} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;display:flex;flex-direction:row;align-items:center;gap:20px">'
            + f'<div style="width:{inw}px;flex:none;display:flex;justify-content:flex-end">' + chip(inp, GRAY, "#F1F0EC", fs) + '</div>' + arrow()
            + p(f"width:300px;height:{h}px;flex:none;border-radius:20px;background:{color};color:#FFFFFF;font-family:{MONO};font-size:{fs + 6}px;font-weight:700;line-height:{h}px;text-align:center;padding:0 30px", e(name))
            + arrow() + f'<div style="width:{outw}px;flex:none;display:flex">' + chip(out, color, bg, fs) + '</div></div>')


def callout(left, top, w, h, code, text, color, order, size=26):
    """A label card that explains one piece of a code line."""
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{CARD};border:2px solid {LINE};border-left:10px solid {color};border-radius:16px;padding:0 22px;display:flex;flex-direction:row;align-items:center;gap:18px">'
            + p(f"min-width:140px;flex:none;font-family:{MONO};font-size:{size + 2}px;font-weight:700;color:{color};white-space:pre", e(code))
            + p(f"flex:1;font-size:{size - 2}px;line-height:1.4;color:{INK}", e(text)) + '</div>')


def steps(rows, left, top, w, start=1, color=K2, gap=78, cw=(70, 560)):
    """Run order: one row per click. rows: (number, code, what happens)."""
    o = []
    for i, (n_, code, what) in enumerate(rows):
        y = top + i * gap
        o.append(f'<div data-build-in="rise order {start + i}" style="position:absolute;left:{left}px;top:{y}px;width:{w}px;height:{gap - 10}px;background:{CARD};border:2px solid {LINE};border-radius:14px;padding:0 18px;display:flex;flex-direction:row;align-items:center;gap:16px">'
                 + p(f"width:{cw[0]}px;flex:none;font-size:24px;font-weight:900;color:{color}", e(n_))
                 + p(f"width:{cw[1]}px;flex:none;font-family:{MONO};font-size:23px;font-weight:700;color:{INK};white-space:pre", e(code))
                 + p(f"flex:1;font-size:21px;color:{SUB};white-space:nowrap", e(what)) + '</div>')
    return o




def pipe(left, top, items, fn, outs, color, bg, order=1, w=170, keep=None, fs=30, fn_w=None):
    """map and filter drawn as a pipe: input boxes on top, a function band in the middle, results below.
    keep: list of True/False per item for filter (False items are crossed out and do not reach the bottom)."""
    n = len(items)
    width = n * (w + 8) - 8
    fw = fn_w or width
    o = [slots(items, left, top, w, 90, top_lbl=False, fs=fs, color=GRAY, bg="#F1F0EC", attrs=f' data-build-in="fade order {order}"')]
    o.append(f'<div data-build-in="fade order {order + 1}" style="position:absolute;left:{left}px;top:{top + 116}px;width:{fw}px;height:90px;border-radius:18px;background:{color};display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:#FFFFFF;white-space:pre", e(fn)) + '</div>')
    for i in range(n):
        x = left + i * (w + 8) + w // 2 - 13
        o.append(f'<x-shape data-build-in="fade order {order + 1}" kind="arrow-right" style="position:absolute;left:{x}px;top:{top + 92}px;width:26px;height:22px;transform:rotate(90deg);background:#C9CED8"></x-shape>')
    for i, v in enumerate(outs):
        x = left + i * (w + 8)
        ok = keep is None or keep[i]
        o.append(f'<x-shape data-build-in="fade order {order + 2}" kind="arrow-right" style="position:absolute;left:{x + w // 2 - 13}px;top:{top + 208}px;width:26px;height:22px;transform:rotate(90deg);background:{color if ok else "#E1DED6"}"></x-shape>')
        o.append(p(f"position:absolute;left:{x}px;top:{top + 232}px;width:{w}px;height:90px;border-radius:14px;border:3px {'solid' if ok else 'dashed'} {color if ok else '#C9CED8'};background:{bg if ok else CARD};"
                   f"font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:84px;text-align:center;color:{INK if ok else '#B4B9C3'};white-space:pre{';text-decoration:line-through' if not ok else ''}", e(v), f' data-build-in="rise order {order + 2}"'))
    return o


def compare3(left, top, w, rows, order=1, code_w=None, fs=24, h=None):
    """Rows of (label, code, color, bg) shown one per click: the same job written several ways."""
    o = []
    hh = h or 96
    for i, (lbl, code, c, b) in enumerate(rows):
        o.append(f'<div data-build-in="rise order {order + i}" style="position:absolute;left:{left}px;top:{top + i * (hh + 14)}px;width:{w}px;height:{hh}px;background:{CARD};border:2px solid {LINE};border-left:10px solid {c};border-radius:16px;padding:0 24px;display:flex;flex-direction:row;align-items:center;gap:22px">'
                 + p(f"width:{code_w or 200}px;flex:none;font-size:23px;font-weight:700;color:{c}", e(lbl))
                 + p(f"flex:1;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.4;color:{INK};white-space:pre", e(code)) + '</div>')
    return o


def finish(parts, toc_note, title):
    page = {sid: i + 1 for i, sid in enumerate(ORDER)}
    t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column;gap:32px">',
         f'<h2 style="font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>',
         f'<div style="display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(2,1fr);gap:18px;flex:1">']
    for i, (ic, c, h, s, a, b) in enumerate(parts, 1):
        t.append(f'<div style="display:flex;flex-direction:column;gap:10px;background:#FFFFFF;border:2px solid {LINE};border-top:10px solid {c};border-radius:20px;padding:20px 26px">'
                 f'<div style="display:flex;flex-direction:row;gap:16px;align-items:center"><p style="font-size:48px;font-weight:900;line-height:1.2;color:{c}">{i}</p>'
                 f'<x-icon name="{ic}" style="width:40px;height:40px;color:{c}"></x-icon><h3 style="font-size:28px;font-weight:700;color:{INK}">{e(h)}</h3></div>'
                 f'<p style="font-size:23px;line-height:1.45;color:{SUB}">{e(s)}</p><div style="flex:1"></div>'
                 f'<p style="font-size:24px;color:#6A7180">{page[a]}–{page[b]}쪽</p></div>')
    t += ['</div>', f'<p style="font-size:26px;color:{SUB}">{page["ready"]}쪽은 노트북 준비, {page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때와 한 장 요약이에요.</p>']
    with open(os.path.join(OUT, "toc.html"), "w") as f:
        f.write("\n".join(t) + f"\n<aside>{e(toc_note)}</aside>\n</section>\n")
    deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-11-05T06:00:00Z"}, "lists": "css", "title": title, "order": ORDER,
            "sections": SECTIONS,
            "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                      "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
            "designSystems": []}
    with open(os.path.join(OUT, "deck.json"), "w") as f:
        json.dump(deck, f, ensure_ascii=False, indent=2)
    print(len(ORDER), "slides")


def cover(lines, h1, sub, note, accent="#F2B27A", h1size=92):
    cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
           f'<p style="font-size:28px;font-weight:700;color:{accent};letter-spacing:2px">풀스택 AI/AX 엔지니어 · 보충 학습 자료</p>',
           f'<h1{SLAM(1)} style="font-size:{h1size}px;font-weight:900;line-height:1.1;color:#F6F5F1">{h1}</h1>',
           f'<p style="font-size:40px;line-height:1.4;color:#BFC6D4">{sub}</p>']
    cov.append(f'<div id="cov-code" style="position:absolute;left:900px;top:300px;width:900px;height:480px;background:#252B36;border-radius:24px;padding:44px 48px;display:flex;flex-direction:column;justify-content:center;gap:16px">')
    for line, c in lines:
        cov.append(p(f"font-family:{MONO};font-size:30px;font-weight:700;line-height:1.45;color:{c};white-space:pre", e(line)))
    cov.append('</div>')
    cov.append(shine(2, "cov-code"))
    W("cover", cov, note, ("intro", "들어가기"))
    ORDER.append("toc")


def ready(done, prev, note):
    o = [sec("ready")] + head("들어가기", f"{prev}에서 이어서 해요", JP)
    for i, (a_, b_) in enumerate(done):
        y = 196 + i * 112
        o.append(f'<div data-build-in="rise order {min(i + 1, 4)}" style="position:absolute;left:96px;top:{y}px;width:820px;height:96px;background:{CARD};border:2px solid {LINE};border-radius:18px;padding:0 28px;display:flex;flex-direction:row;gap:22px;align-items:center">'
                 + f'<x-icon name="CheckCircle" style="width:44px;height:44px;color:{GR}"></x-icon>'
                 + p(f"flex:1;font-size:28px;font-weight:700;color:{INK}", e(a_))
                 + p(f"font-size:24px;font-weight:700;color:{GRAY};white-space:nowrap", e(b_)) + '</div>')
    o.append(f'<div data-build-in="rise order 5" style="position:absolute;left:1000px;top:196px;width:824px;height:560px;background:{CARD};border:2px solid {LINE};border-top:10px solid {JP};border-radius:20px;padding:32px 40px;display:flex;flex-direction:column;gap:30px">'
             + p(f"font-size:32px;font-weight:700;color:{INK}", "노트북 다시 열기")
             + '<div style="display:flex;flex-direction:row;gap:18px;align-items:center">' + num(1, JP, 36) + p(f"font-size:28px;color:{INK}", "VS Code로 hello-uv 폴더 열기") + '</div>'
             + '<div style="display:flex;flex-direction:row;gap:18px;align-items:center">' + num(2, JP, 36) + p(f"font-size:28px;color:{INK}", "탐색기에서") + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{JP}", NB) + p(f"font-size:28px;color:{INK}", "열기") + '</div>'
             + '<div style="display:flex;flex-direction:row;gap:18px;align-items:center">' + num(3, JP, 36) + p(f"font-size:28px;color:{INK}", "오른쪽 위 커널이 .venv인지 보기") + '</div>'
             + '<div style="display:flex;flex-direction:row;gap:18px;align-items:center">' + num(4, JP, 36) + p(f"font-size:28px;color:{INK}", "셀에 적고") + kbd("Shift+Enter", 26) + p(f"font-size:28px;color:{INK}", "로 실행") + '</div></div>')
    o.append(caption("기억이 안 나면 오른쪽에 적힌 챕터를 먼저 다시 봐요.", 880))
    W("ready", o, note)


def trouble(tr, cap, note, cmd_w=380):
    o = [sec("trouble")] + head("정리", "막히면 오류의 마지막 줄을 봐요", RED)
    o.append('<div style="position:absolute;left:96px;top:196px;width:1728px;height:724px;display:flex;flex-direction:column;gap:8px">')
    for i, (q, a_, cmd) in enumerate(tr, 1):
        o.append(f'<div data-build-in="rise order {min(i, 6)}" style="flex:1;display:flex;flex-direction:row;gap:26px;align-items:center;background:{CARD};border:2px solid {LINE};border-radius:18px;padding:6px 30px">'
                 + num(i, RED, 30)
                 + '<div style="flex:1;display:flex;flex-direction:column;gap:2px">' + p(f"{'font-family:' + MONO + ';' if q.isascii() else ''}font-size:22px;font-weight:700;color:{INK};white-space:nowrap", e(q)) + p(f"font-size:21px;color:{SUB}", e(a_)) + '</div>'
                 + p(f"width:{cmd_w}px;flex:none;{'font-family:' + MONO + ';font-size:22px;' if cmd.isascii() else 'font-size:23px;'}font-weight:700;line-height:1.4;color:{INK};background:#EEEFF2;padding:6px 18px;border-radius:12px;white-space:pre", e(cmd)) + '</div>')
    o.append('</div>')
    o.append(caption(cap, 950))
    W("trouble", o, note, ("trouble", "정리"))


def cheatsheet(cheat, bottom, note):
    o = [f'<section id="cheatsheet" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
         f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
    for i, (k, d, c) in enumerate(cheat):
        x, y = 96 + (i % 4) * 438, 200 + (i // 4) * 290
        o.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:414px;height:264px;background:{CARD};border:2px solid {LINE};border-top:10px solid {c};border-radius:20px;padding:28px 28px;display:flex;flex-direction:column;gap:20px">'
                 + (mono(k, 26 if len(k) <= 22 else 21, c, "#F6F5F1", "align-self:flex-start") if k.isascii() else p(f"font-size:30px;font-weight:900;color:{c}", e(k))) + p(f"font-size:28px;font-weight:700;color:{INK}", d) + '</div>')
    o.append(f'<div style="position:absolute;left:96px;top:780px;width:1728px;height:210px;background:{CARD};border:2px solid {LINE};border-radius:20px;padding:24px 36px;display:flex;flex-direction:column;justify-content:center;gap:14px">'
             + "".join(p(f"font-size:30px;font-weight:700;color:{INK}", b) for b in bottom) + '</div>')
    W("cheatsheet", o, note)


def tup(vals, hi=(), color=K3, bg=K3BG, w=170, h=74, fs=26, dim=()):
    """A tuple drawn as joined slots inside round brackets."""
    o = ['<div style="display:flex;flex-direction:row;align-items:center;gap:4px">' + p(f"font-family:{MONO};font-size:{fs + 14}px;font-weight:700;color:{GRAY}", "(")]
    for i, v in enumerate(vals):
        on, off = i in hi, i in dim
        o.append(p(f"width:{w}px;height:{h}px;border-radius:12px;border:3px solid {color if on else LINE};background:{bg if on else CARD};font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:{h - 6}px;text-align:center;color:{'#B4B9C3' if off else INK};white-space:pre", e(v)))
    o.append(p(f"font-family:{MONO};font-size:{fs + 14}px;font-weight:700;color:{GRAY}", ")") + '</div>')
    return "".join(o)


def row(left, top, w, h, inner, order=None, extra=""):
    at = f' data-build-in="rise order {order}"' if order else ""
    return f'<div{at} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;display:flex;flex-direction:row;align-items:center;gap:18px;{extra}">' + inner + '</div>'


def small(t, color=SUB, size=24, w=None):
    ws = f"width:{w}px;flex:none;" if w else ""
    return p(f"{ws}font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", e(t))


CV, CF, CI = "#B8E8BE", "#8FD8DE", "#F2A0A0"      # value, for, if colors on dark boxes
LV, LF, LI = GR, TEAL, RED                        # same parts on light cards


def seg(parts, size=40):
    """A line on a dark box with colored pieces: parts = [(text, color), ...]."""
    return p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.5;color:#E6E9EF;white-space:pre",
             "".join(f'<span{(" id=" + chr(34) + x[2] + chr(34)) if len(x) > 2 else ""} style="color:{x[1]}">{e(x[0])}</span>' for x in parts))


def dark(left, top, w, h, lines, attrs=""):
    return (f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:#252B36;border-radius:22px;padding:28px 40px;display:flex;flex-direction:column;justify-content:center;gap:4px">'
            + "".join(lines) + '</div>')


W_ = "#E6E9EF"



# ---------- class pictures (shared by chapters 24-26) ----------
BR, BRBG = "#9A5B13", "#FBF0E0"      # an object
MD, MDBG = "#5B4636", "#EFE8DF"      # the class


def obj(name, rows, left, top, w=440, color=BR, bg=BRBG, cls="Product", attrs="", sid=None, rh=60, empty=None, fs=28, vids=None):
    """An object drawn as a card: its name on a band, then one line per attribute.
    rows: [(attribute, value)]; value None draws an empty dashed slot. empty: text shown when there are no rows."""
    idp = f' id="{sid}"' if sid else ""
    o = [f'<div{idp}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;background:{CARD};border:3px solid {color};border-radius:26px;display:flex;flex-direction:column;overflow:hidden">'
         + f'<div style="height:66px;flex:none;background:{color};display:flex;flex-direction:row;align-items:center;padding:0 24px;gap:14px">'
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:#FFFFFF", e(name))
         + '<div style="flex:1"></div>' + p(f"font-size:20px;font-weight:700;color:#FFFFFF;opacity:.85;white-space:nowrap", e(cls + " 객체" if cls == "Product" else cls)) + '</div>'
         + '<div style="padding:14px 20px;display:flex;flex-direction:column;gap:8px">']
    if not rows:
        o.append(p(f"height:{rh}px;font-size:24px;color:{GRAY};line-height:{rh}px;text-align:center", e(empty or "아직 속성이 없어요")))
    for k, v in rows:
        miss = v is None
        o.append(f'<div style="height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:14px;border-radius:12px;background:{"#FFFFFF" if miss else bg};border:2px {"dashed" if miss else "solid"} {RED if miss else LINE};padding:0 16px">'
                 + p(f"width:42%;flex:none;font-family:{MONO};font-size:{fs - 4}px;font-weight:700;color:{RED if miss else SUB};white-space:nowrap", e(k))
                 + p(f"flex:1;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{RED if miss else INK};white-space:nowrap", e("없음" if miss else v), (f' id="{vids[k][0]}" data-start="{vids[k][1]}"' if vids and k in vids else "")) + '</div>')
    o.append('</div></div>')
    return "".join(o)


def mold(left, top, w, h, title, lines, attrs="", sid=None, color=MD, bg=MDBG, fs=26):
    """A class drawn as a box: the class name on top and its __init__ line inside."""
    idp = f' id="{sid}"' if sid else ""
    body = "".join(p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.5;color:{INK};white-space:pre", e(l) if l else "&#160;") for l in lines)
    return (f'<div{idp}{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{bg};border:4px solid {color};border-radius:30px;padding:24px 32px;display:flex;flex-direction:column;gap:12px">'
            + '<div style="display:flex;flex-direction:row;align-items:center;gap:14px">' + p(f"font-size:22px;font-weight:700;color:#FFFFFF;background:{color};border-radius:10px;padding:4px 14px", "클래스") + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{color}", e(title)) + '</div>'
            + f'<div style="display:flex;flex-direction:column">{body}</div></div>')


def pill(text, left, top, color, bg, attrs="", sid=None, fs=30):
    idp = f' id="{sid}"' if sid else ""
    return p(f"position:absolute;left:{left}px;top:{top}px;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.2;color:{INK};background:{bg};border:3px solid {color};border-radius:999px;padding:8px 24px;white-space:pre", e(text), idp + attrs)


def harrow(left, top, w, color="#C9CED8", attrs="", rot=0):
    r = f"transform:rotate({rot}deg);" if rot else ""
    return f'<x-shape{attrs} kind="arrow-right" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:30px;{r}background:{color}"></x-shape>'


def code_box(left, top, w, lines, attrs="", fs=30, h=None, pad="24px 34px"):
    """A dark code box. lines: list of seg() part lists."""
    hh = f"height:{h}px;" if h else ""
    return (f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;{hh}background:#252B36;border-radius:22px;padding:{pad};display:flex;flex-direction:column;justify-content:center;gap:2px">'
            + "".join(seg(l, fs) for l in lines) + '</div>')


def trow(left, top, w, cells, widths, order=None, head=False, h=66, color=None, fs=24):
    """One table row. cells are plain strings; code-looking cells use the mono font."""
    at = f' data-build-in="rise order {order}"' if order else ""
    bg = "#ECEAE3" if head else CARD
    bl = f"border-left:10px solid {color};" if color else ""
    inner = ""
    for c, cw in zip(cells, widths):
        code = not head and (c.isascii() or re.search(r'[A-Za-z_]\.|[\[\]"=]', c) is not None)
        inner += p(f"width:{cw}px;flex:none;font-family:{MONO if code else SANS};font-size:{fs - 2 if head else fs}px;font-weight:700;color:{GRAY if head else INK};line-height:1.3;white-space:pre-wrap", e(c))
    return (f'<div{at} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{bg};border:2px solid {LINE};{bl}border-radius:14px;padding:0 22px;display:flex;flex-direction:row;align-items:center;gap:16px">' + inner + '</div>')


# seg colors on dark boxes
CS, CA, CM, CK = "#F2C48D", "#8FD8DE", "#B8E8BE", "#C7B8F2"   # self / argument / method name / keyword


EB1 = "1. 왜 필요한가"
EB2 = "2. 가장 작은 클래스"
EB3 = "3. self와 __init__"
EB4 = "4. 메서드"
EB5 = "5. 오류와 함정"
EB6 = "6. 실습"

B_INIT = ["class Product:", "    def __init__(self, name, price):", "        self.name = name", "        self.price = price"]
B_INTRO = ["    def intro(self):", '        print(self.name, self.price, "원")']

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: E402,F401,F403


# ---------- new helpers ----------
CFS = [30]   # code font size for the after deck (26 before)


def LHf():
    return CFS[0] * 1.45


def cell(c, left, top, w, sel=None, mode="cmd", pre="", attrs="", gut=True):
    """Same notebook cell as base.py, drawn at CFS[0] px. gut=False hides the [n] gutter."""
    fs, lines, n = CFS[0], c.get("lines", [""]), c.get("n")
    chosen = sel == c["id"]
    o = [f'<div id="{pre}{c["id"]}"{attrs or c.get("attrs", "")} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:column;gap:10px">']
    bar = f'<div style="width:7px;flex:none;border-radius:4px;background:{SEL if chosen else "transparent"}"></div>'
    gutter = p(f"width:58px;flex:none;font-family:{MONO};font-size:22px;color:{GRAY};text-align:right;padding-top:12px", (f"[{n}]" if n else "") if gut else "")
    txt = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{INK}", e(l) if l else "&#160;") for l in lines)
    tag_ = p(f"position:absolute;right:14px;bottom:8px;font-size:18px;color:{GRAY}", "Python")
    box = f'<div style="flex:1;position:relative;background:#FFFFFF;border:2px solid {LINE};border-radius:10px;padding:8px 18px 8px;display:flex;flex-direction:column">{txt}{tag_}</div>'
    o.append(f'<div style="display:flex;flex-direction:row;gap:10px;align-items:stretch">{bar}{gutter}{box}</div>')
    if c.get("out"):
        col = lambda l: RED if c.get("err") and re.match(r"[A-Za-z]+(Error|Interrupt)", l) else INK
        o.append(''.join(p(f"margin-left:85px;padding:0 20px;font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{col(l)}", e(l) if l else "&#160;") for l in c["out"]))
    o.append('</div>')
    return o


def hl(left, top, w, i, n=1, kind="run", order=1, tag=None):
    y = top + 10 + i * LHf()
    at = f' data-build-in="fade order {order}"' if order else ""
    return f'<div{at} style="position:absolute;left:{left + 87}px;top:{y:.0f}px;width:{w - 89}px;height:{n * LHf():.0f}px;background:{HL[kind]};border-radius:6px"></div>'


def ly(top, i):
    """Center y of code line i in a cell drawn at top."""
    return top + 10 + i * LHf() + LHf() / 2


def oy(top, n, j):
    """Center y of output line j of a cell with n code lines (output lines sit 10px apart)."""
    return top + 20 + n * LHf() + 10 + j * (LHf() + 10) + LHf() / 2


def tw(s):
    """Rendered width of a code string: Hangul is about one em, the rest 0.6 em."""
    return sum(CFS[0] * (1.0 if '가' <= ch <= '힣' else 0.6) for ch in s)


def tx(left, lines, gap=36, out=False):
    """x just right of the longest of the given lines inside a cell at left."""
    return int(left + 87 + 18 + max(tw(l) for l in lines) + gap) if not out else int(left + 85 + 20 + max(tw(l) for l in lines) + gap)


def tag(x, y, text, color, order=None, size=28, lead=True, w=None, anim="fade"):
    """A leader label: '← text' centred on y. No box."""
    at = f' data-build-in="{anim} order {order}"' if order else ""
    ws = f"width:{w}px;" if w else ""
    t = ("← " if lead else "") + e(text)
    return p(f"position:absolute;left:{x}px;top:{y - size * 0.72:.0f}px;{ws}font-size:{size}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap", t, at)


def mk(left, top, w, i, n=1, kind="mark", order=1):
    return hl(left, top, w, i, n, kind, order)


def lsp(order, left, top, w, nl, i, n=1, bar=BL):
    """Line spotlight on lines i..i+n-1 of a cell with nl code lines."""
    return lspot(order, left + 87, top, w - 87, round(18 + nl * LHf()), top + 10 + i * LHf(), n * LHf(), bar=bar)


def rb(order, left, top, w, i, n=1):
    """Green run band on lines i..i+n-1 of a cell."""
    return run(order, left + 89, round(top + 10 + i * LHf()), w - 93, round(n * LHf()))



def fix(left, top, bad, good, order, size=30, w=1728, good_html=None):
    """The wrong line struck through, an arrow, the right line."""
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
            + p(f"font-size:{size}px;font-weight:900;color:{RED}", "✕")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + arrow(70, "#C9CED8")
            + p(f"font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:#E6F4EC;border:3px solid {GR};border-radius:14px;padding:6px 20px;white-space:pre", good_html or e(good)) + '</div>')


def plain_rows(left, top, w, rows, widths, order0=1, rh=78, head_=None, fs=28, rid=None, same=False):
    """A light table: header in gray, rows split by thin rules, no boxes."""
    o = []
    y = top
    if head_:
        o.append(f'<div style="position:absolute;left:{left}px;top:{y}px;width:{w}px;height:48px;display:flex;flex-direction:row;gap:20px;border-bottom:3px solid {INK}">'
                 + "".join(p(f"width:{cw}px;flex:none;font-size:24px;font-weight:700;color:{GRAY}", e(c)) for c, cw in zip(head_, widths)) + '</div>')
        y += 56
    for i, r in enumerate(rows):
        cells_ = ""
        for k, (c, cw) in enumerate(zip(r, widths)):
            code = k > 0 and (c.isascii() or ('"' in c or "[" in c or "." in c))
            cells_ += p(f"width:{cw}px;flex:none;font-family:{MONO if code else SANS};font-size:{fs}px;font-weight:{700 if k == 0 or code else 500};color:{INK if k else SUB};white-space:pre", e(c))
        idp = f' id="{rid}{i}"' if rid else ""
        o.append(f'<div{idp} data-build-in="rise order {order0 if same else order0 + i}" style="position:absolute;left:{left}px;top:{y + i * rh}px;width:{w}px;height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:20px;border-bottom:2px solid {LINE}">{cells_}</div>')
    return o


def mold2(left, top, w, title, lines, attrs="", fs=32, tfs=38):
    body = "".join(p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.6;color:{INK};white-space:pre", (e(l) if l else "&#160;")) for l in lines)
    return (f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;background:{MDBG};border:4px solid {MD};border-radius:30px;padding:36px 44px;display:flex;flex-direction:column;gap:18px">'
            + p(f"font-family:{MONO};font-size:{tfs}px;font-weight:700;color:{MD}", e(title)) + f'<div style="display:flex;flex-direction:column">{body}</div></div>')


def mini(left, top, rows_ok, order):
    """A small object card for the '10개라면' picture: two slots, a missing one dashed red."""
    slots_ = "".join(f'<div style="height:22px;border-radius:6px;background:{BRBG if ok else CARD};border:2px {"solid" if ok else "dashed"} {LINE if ok else RED}"></div>' for ok in rows_ok)
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:132px;background:{CARD};border:3px solid {BR};border-radius:16px;overflow:hidden">'
            f'<div style="height:24px;background:{BR}"></div><div style="padding:8px;display:flex;flex-direction:column;gap:6px">{slots_}</div></div>')


def caption2(text, top=960, order=None):
    at = f' data-build-in="rise order {order}"' if order else ' data-build-in="rise"'
    return p(f"position:absolute;left:96px;top:{top}px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{INK}", text, ' id="caption"' + at)


def x_of(left, prefix):
    """x where text starts after prefix on a code or output line of a cell drawn at left."""
    return left + 105 + tw(prefix)


def out_ring(order, left, top, n, j, prefix, text, color=RED):
    """Pen ring around part of output line j (cell at left, top with n code lines)."""
    return ring(order, round(x_of(left, prefix)), round(oy(top, n, j) - LHf() / 2), round(tw(text)), round(LHf()), color)


def code_box_mark(order, left, top, i, prefix, text, color=RED):
    """Pen box around part of code line i. Code lines sit close together, so a box instead of a ring (HIGHLIGHT.md)."""
    return box(order, round(x_of(left, prefix)) - 10, round(ly(top, i) - LHf() / 2) - 2, round(tw(text)) + 12, round(LHf()) + 4, color)


def out_ul(order, left, top, n, j, prefix, text, color=RED):
    x1 = round(x_of(left, prefix))
    return underline(order, x1, round(x1 + tw(text)), round(oy(top, n, j) + LHf() * 0.4), color)


def code_ul(order, left, top, i, prefix, text, color=OR):
    x1 = round(x_of(left, prefix))
    return underline(order, x1, round(x1 + tw(text)), round(ly(top, i) + LHf() * 0.4), color)


B = lambda: None
FW = 1180   # code cell width when tags sit to its right
TX = 96 + FW + 30   # x of leader tags right of a cell


# ---------- cover ----------
cover([("class Product:", "#C7B8F2"), ("    def __init__(self, name, price):", W_), ("        self.name = name", "#F2C48D"), ("        self.price = price", "#F2C48D"), ("", W_),
       ('a = Product("연필", 1000)', "#8FD8DE"), ('b = Product("지우개", 1200)', "#8FD8DE")],
      "클래스와 객체", "클래스 하나로<br>상품 객체를 여러 개 만들기",
      "클래스에는 상품이 가질 값과 기능을 정해 두고, 그 클래스로 상품 객체를 여러 개 만들어요. 이번 챕터부터 네 챕터 동안 클래스를 배워요. 오늘은 Product 클래스를 만들면서 객체를 만들 때 값을 저장하는 __init__과 self를 8강의 함수에서 출발해 차례로 익혀요. 그다음 상품을 소개하거나 할인하는 기능을 메서드로 추가해요. 14강에서는 객체를 print로 보기 좋게 출력하는 방법, 15강에서는 상속을 배워요.", h1size=84)

# ---------- ready: plain checklist, one panel ----------
o = [sec("ready")] + head("들어가기", "12강에서 이어서 해요", JP)
for i, (a_, b_) in enumerate([("변수, 타입, 함수 type()", "1강"), ("리스트, f-string, for", "2강"), ("딕셔너리", "4강"), ("def, 매개변수, return", "8강"), ("기본값, 지역 변수", "9강")]):
    o.append(f'<div data-build-in="rise order 1"{DELAY(i * 90)} style="position:absolute;left:96px;top:{230 + i * 120}px;width:760px;height:104px;display:flex;flex-direction:row;gap:24px;align-items:center;border-bottom:2px solid {LINE}">'
             + f'<x-icon name="CheckCircle" style="width:48px;height:48px;color:{GR}"></x-icon>'
             + p(f"flex:1;font-size:34px;font-weight:700;color:{INK}", e(a_))
             + p(f"font-size:30px;font-weight:700;color:{GRAY}", e(b_)) + '</div>')
o.append(p(f"position:absolute;left:1000px;top:256px;font-size:36px;font-weight:700;color:{JP}", "노트북 다시 열기", ' data-build-in="rise order 2"'))
steps_ = [p(f"font-size:32px;color:{INK}", "VS Code로 hello-uv 폴더 열기"),
          p(f"font-size:32px;color:{INK}", "탐색기에서") + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{JP}", NB) + p(f"font-size:32px;color:{INK}", "열기"),
          p(f"font-size:32px;color:{INK}", "오른쪽 위 커널이 .venv인지 보기"),
          p(f"font-size:32px;color:{INK}", "셀에 적고") + kbd("Shift+Enter", 26) + p(f"font-size:32px;color:{INK}", "로 실행")]
for i, inner in enumerate(steps_):
    o.append(row(1000, 352 + i * 120, 824, 104, num(i + 1, JP, 40) + inner, 2).replace('data-build-in="rise order 2"', 'data-build-in="rise order 2"' + DELAY(90 + i * 90), 1))
o.append(caption2("기억이 안 나면 왼쪽에 적힌 챕터를 먼저 다시 봐요.", 900))
W("ready", o, "1강부터 쓰던 basics.ipynb에 이어서 적어요. 터미널과 Git 10강에서 만든 hello-uv 폴더를 VS Code로 열고 basics.ipynb를 다시 열어요. 이번 챕터는 8강과 9강에서 배운 함수를 많이 써요. 인자가 매개변수에 순서대로 들어간다는 것과, 함수 안에서 만든 변수는 함수가 끝나면 사라진다는 것이 기억나지 않으면 두 챕터를 먼저 봐요. 슬라이드의 출력은 tools/demo.sh가 hello-uv 커널에서 같은 셀을 실제로 실행한 결과예요. 셀 번호는 파트마다 [1]부터 다시 셌어요.")

# ---------- part 1 ----------
o = [sec("c-why")] + head(EB1, "상품을 딕셔너리로 저장하면 값과 기능이 따로 있어요", K1)
WHY = ['p1 = {"name": "연필", "price": 1000}', 'p2 = {"name": "지우개", "price": 1200}', "", "def intro(product):", '    print(product["name"], product["price"], "원")', "", "intro(p1)", "intro(p2)"]
T1, T2 = 210, 710
o += cell({"id": "c-why1", "lines": WHY, "n": 1, "out": ["연필 1000 원", "지우개 1200 원"]}, 96, T1, FW, sel="c-why1")
o += cell({"id": "c-why2", "lines": ['p3 = {"nmae": "자", "price": 1500}', "intro(p3)"], "n": 2, "out": ["KeyError: 'name'"], "err": True, "attrs": ' data-build-in="rise order 3"'}, 96, T2, FW, sel="c-why2")
o.append(lsp(1, 96, T1, FW, len(WHY), 0, 2, K1))
o.append(tag(TX, ly(T1, 0.5), "값은 딕셔너리에", K1, 1))
o.append(lsp(2, 96, T1, FW, len(WHY), 3, 2, K1))
o.append(lspot_off(3))
o.append(tag(TX, ly(T1, 3.5), "소개하는 기능은 함수에", K1, 2))
o.append(code_ul(4, 96, T2, 0, 'p3 = {', '"nmae"', RED))
o.append(tag(TX, ly(T2, 0), "키를 잘못 써도 저장돼요", RED, 4))
o.append(out_ring(5, 96, T2, 2, 0, "", "KeyError: 'name'"))
o.append(tag(TX, oy(T2, 2, 0), "값을 꺼낼 때 오류가 나요", RED, 5))
o.append(caption2("클래스를 쓰면 상품의 값과 기능을 한곳에 정의할 수 있어요.", 960, 6))
W("c-why", o, "딕셔너리는 키 이름을 잘못 써도 저장되고, 그 값을 꺼낼 때에야 오류가 나요. 상품 하나를 이름과 가격이 든 딕셔너리로 저장하고, 상품을 소개하는 기능은 함수로 따로 만들었어요. 첫 번째 셀은 잘 실행돼요. 두 번째 셀에서는 name을 nmae로 잘못 썼어요. 딕셔너리를 만드는 줄은 문제없이 지나가고, intro 함수가 name을 꺼낼 때 KeyError가 나요. 상품에 어떤 값이 있어야 하는지 파이썬이 알 수 없기 때문이에요. 클래스를 쓰면 상품에 필요한 값과 기능을 한곳에 적어 두고, 객체를 만들 때 값을 빠뜨리지 않았는지 확인할 수 있어요." + REAL, ("p1", "왜 필요한가"))

o = [sec("c-big")] + head(EB1, "클래스 하나로 객체를 여러 개 만들어요", K1)
# geometry: two objects 300-545 and 580-825; the class box spans the same height so the three read as one row
OA, OB, OH = 260, 540, 245
MROW = lambda lab, code, extra="": (f'<div style="display:flex;flex-direction:row;align-items:center;height:64px">'
        + p(f"width:110px;flex:none;font-size:32px;font-weight:700;color:{SUB}", e(lab))
        + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{INK};white-space:pre", e(code)) + extra + '</div>')
o.append(f'<div id="cls-box" data-build-in="rise order 1" style="position:absolute;left:96px;top:{OA}px;width:660px;height:{OB + OH - OA}px;background:{MDBG};border:4px solid {MD};border-radius:30px;padding:0 50px;display:flex;flex-direction:column;justify-content:center;gap:10px">'
         + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:{MD};margin-bottom:18px", "class Product")
         + MROW("이름", "name  = ?") + MROW("가격", "price = ?")
         + '<div style="height:24px"></div>'
         + MROW("소개", "intro()", p(f"margin-left:24px;font-size:30px;font-weight:700;color:{K4}", "← 메서드", ' data-build-in="fade order 5"'))
         + '</div>')
o.append(tag(96, OB + OH + 50, "클래스: 값과 기능을 정한 코드", MD, 1, 32, False))
for k, (top_, lab) in enumerate([(OA, "연필, 1000"), (OB, "지우개, 1200")]):
    cy = top_ + OH // 2
    o.append(harrow(800, cy - 15, 240, BR, f' data-build-in="fade order {2 + k}"'))
    o.append(p(f"position:absolute;left:800px;top:{cy - 68}px;width:240px;text-align:center;font-size:30px;font-weight:700;color:{BR}", lab, f' data-build-in="fade order {2 + k}"'))
o.append(obj("a", [("name", '"연필"'), ("price", "1000")], 1100, OA, 560, cls="", rh=68, fs=32, attrs=' data-build-in="fly order 2" data-from="cls-box"'))
o.append(obj("b", [("name", '"지우개"'), ("price", "1200")], 1100, OB, 560, cls="", rh=68, fs=32, attrs=' data-build-in="fly order 3" data-from="cls-box"'))
o.append(tag(1100, OB + OH + 50, "객체: 클래스로 만든 상품 하나", BR, 4, 32, False))
# 속성: a bracket beside a's two rows
o.append(f'<div data-build-in="fade order 5" style="position:absolute;left:1676px;top:{OA + 82}px;width:16px;height:150px;border:4px solid {K3};border-left:none;border-radius:0 10px 10px 0"></div>')
o.append(tag(1708, OA + 82 + 75, "속성", K3, 5, 32, False))
W("c-big", o, "클래스는 값과 기능을 정해 둔 코드이고, 그 클래스로 만든 상품 하나하나가 객체예요. 왼쪽 Product 클래스에는 상품마다 이름과 가격이 있다는 것, 그리고 상품을 소개하는 intro 기능이 있다는 것을 적었어요. 이 클래스에 연필과 1000원을 넣으면 객체 a가, 지우개와 1200원을 넣으면 객체 b가 만들어져요. 클래스는 한 번만 적고 객체는 필요한 만큼 만들 수 있어요. 객체에 저장된 값을 속성, 클래스 안에 정의한 함수를 메서드라고 해요. 객체는 인스턴스라고도 불러요. 클래스, 객체, 속성, 메서드 네 용어를 이번 챕터에서 계속 써요.")

o = [sec("c-type")] + head(EB1, "int, str, list도 클래스예요", K1)
T1, T2 = 220, 590
o += cell({"id": "c-t1", "lines": ["print(type(3))", 'print(type("연필"))', "print(type([1, 2]))"], "n": 3, "out": ["<class 'int'>", "<class 'str'>", "<class 'list'>"]}, 96, T1, 900, sel="c-t1")
o += cell({"id": "c-t2", "lines": ["xs = [1, 2]", "xs.append(3)", "print(xs)", 'print("Pat".lower())'], "n": 4, "out": ["[1, 2, 3]", "pat"], "attrs": ' data-build-in="rise order 3"'}, 96, T2, 900, sel="c-t2")
TC = tx(96, ['print("Pat".lower())'])
o.append(tag(TC, oy(T1, 3, 0), "int 클래스의 객체", K1, 1))
o.append(tag(TC, oy(T1, 3, 1), "str 클래스의 객체", K1, 2))
o.append(tag(TC, oy(T1, 3, 2), "list 클래스의 객체", K1, 2))
o.append(code_ul(4, 96, T2, 1, "xs.", "append", K4))
o.append(tag(TC, ly(T2, 1), "list의 메서드 (2강)", K4, 4))
o.append(code_ul(5, 96, T2, 3, 'print("Pat".', "lower", K4))
o.append(tag(TC, ly(T2, 3), "str의 메서드 (11강)", K4, 5))
o.append(caption2("이번에는 Product 클래스를 직접 만들어요.", 960, 6))
W("c-type", o, "지금까지 쓴 int, str, list도 파이썬에 미리 정의된 클래스예요. 1강에서 type()을 출력했을 때 class int, class str이라고 나왔어요. 숫자 3은 int 클래스의 객체, 문자열 연필은 str 클래스의 객체, 리스트는 list 클래스의 객체예요. 2강에서 쓴 append와 11강에서 쓴 lower처럼 점 뒤에 적어 호출하던 함수가 메서드예요. 오늘은 Product라는 이름으로 클래스를 직접 만들어요." + REAL)

# ---------- part 2 ----------
o = [sec("m-empty")] + head(EB2, "빈 클래스로 객체 두 개를 만들어요", K2)
T1 = 300
o += cell({"id": "c-m1", "lines": ["class Product:", "    pass", "", "a = Product()", "b = Product()", "print(type(a))"], "n": 1, "out": ["<class '__main__.Product'>"]}, 96, T1, 1000, sel="c-m1")
o.append(lsp(1, 96, T1, 1000, 6, 0, 1, MD)); o.append(tag(tx(96, ["print(type(a))"]), ly(T1, 0), "클래스 이름은 대문자로 시작", MD, 1))
o.append(lsp(2, 96, T1, 1000, 6, 1, 1, GRAY)); o.append(tag(tx(96, ["print(type(a))"]), ly(T1, 1), "아직 적을 내용이 없다는 표시", GRAY, 2))
o.append(lsp(3, 96, T1, 1000, 6, 3, 2, BR)); o.append(lspot_off(4)); o.append(tag(tx(96, ["print(type(a))"]), ly(T1, 3.5), "괄호를 적으면 객체가 만들어져요", BR, 3))
o.append(tag(tx(96, ["<class '__main__.Product'>"], out=True), oy(T1, 6, 0), "이 노트북(__main__)의 Product", K2, 4))
o.append(obj("a", [], 1180, 300, 300, cls="", empty="빈 객체", rh=300, attrs=' data-build-in="rise order 3"'))
o.append(obj("b", [], 1524, 300, 300, cls="", empty="빈 객체", rh=300, attrs=' data-build-in="rise order 3"'))
o.append(caption2("a와 b는 같은 클래스로 만든 서로 다른 객체예요.", 900, 5))
W("m-empty", o, "class 이름: 아래에 pass만 적어도 클래스가 되고, 클래스 이름 뒤에 괄호를 적으면 객체가 만들어져요. class 뒤에 클래스 이름을 적고 콜론을 붙여요. 클래스 이름은 첫 글자를 대문자로 적는 것이 관례예요. 클래스 안을 비워 두면 오류가 나니, 적을 내용이 없을 때는 pass를 적어요. Product()를 실행할 때마다 새 객체가 하나씩 만들어져서 a와 b는 서로 다른 객체예요. type(a)를 출력하면 지금 노트북에서 만든 Product 클래스의 객체라고 나와요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요." + REAL, ("p2", "가장 작은 클래스"))

o = [sec("m-attr")] + head(EB2, "점(.)으로 객체에 속성을 추가해요", K2)
T1 = 230
o += cell({"id": "c-m2", "lines": ['a.name = "연필"', "a.price = 1000", 'b.name = "지우개"', "b.price = 1200", "print(a.name, a.price)", "print(b.name, b.price)"], "n": 2, "out": ["연필 1000", "지우개 1200"]}, 96, T1, 900, sel="c-m2")
o.append(obj("a", [("name", '"연필"'), ("price", "1000")], 1060, 230, 360, cls="", rh=64, fs=30, attrs=' data-build-in="rise order 1"'))
o.append(obj("b", [("name", '"지우개"'), ("price", "1200")], 1464, 230, 360, cls="", rh=64, fs=30, attrs=' data-build-in="rise order 2"'))
o.append(tag(1060, 520, "속성: 객체에 저장된 값", K3, 2, 28, False))
o += plain_rows(96, 680, 1728, [["값 저장", 'p1["name"] = "연필"', 'a.name = "연필"'], ["값 꺼내기", 'p1["name"]', "a.name"]], [300, 680, 680], 3, 84, ["", "딕셔너리 (4강)", "객체"], 30, rid="ma-r", same=True)
o.append(spot(4, target="ma-r0", pad=8, r=12, dim=0.5))
o.append(spot(5, target="ma-r1", pad=8, r=12, dim=0.5))
o.append(spot_off(6))
o.append(caption2("a.name은 \"a의 name\"이라고 읽어요.", 960, 6))
W("m-attr", o, "객체 이름 뒤에 점과 속성 이름을 적으면 값을 저장하고 꺼낼 수 있어요. a.name에 연필을, a.price에 1000을 저장했어요. a.name은 a의 name이라고 읽어요. 객체에 저장된 값을 속성이라고 해요. b에는 지우개와 1200을 따로 저장했고, a의 속성에는 영향이 없어요. 4강의 딕셔너리에서는 대괄호와 따옴표를 썼는데, 객체에서는 점을 써요." + REAL)

o = [sec("m-tedious")] + head(EB2, "속성을 하나씩 추가하면 빠뜨리기 쉬워요", K2)
T1 = 230
o += cell({"id": "c-m3", "lines": ["c = Product()", 'c.name = "자"', "print(c.price)"], "n": 3, "out": ["AttributeError: 'Product' object has no attribute 'price'"], "err": True}, 96, T1, 1100, sel="c-m3")
o.append(mk(96, T1, 1100, 1, 1, "err", 1)); o.append(tag(tx(96, ['c.name = "자"']), ly(T1, 1), "price 줄을 빠뜨렸어요", RED, 1))
o.append(out_ul(2, 96, T1, 3, 0, "AttributeError: 'Product' object ", "has no attribute 'price'"))
o.append(obj("c", [("name", '"자"'), ("price", None)], 1300, 230, 524, cls="", rh=68, fs=30, attrs=' data-build-in="rise order 2"'))
o.append(p(f"position:absolute;left:96px;top:560px;font-size:32px;font-weight:700;color:{K2}", "상품이 10개라면 30줄을 적어야 해요", ' data-build-in="fade order 3"'))
for i in range(10):
    miss = i in (3, 7)
    o.append(mini(96 + i * 174, 630, [True, not miss], 3).replace('"rise order 3"', '"rise order 3"' + DELAY(120 + i * 60), 1))
o.append(p(f"position:absolute;left:96px;top:800px;font-size:28px;font-weight:700;color:{RED}", "한 줄만 빠뜨려도 그 객체에는 속성이 없어요", ' data-build-in="fade order 4"'))
o.append(caption2("객체를 만들 때 필요한 값을 모두 받으면 빠뜨린 값을 바로 알 수 있어요.", 960, 5))
W("m-tedious", o, "속성을 하나씩 추가하면 객체마다 줄이 늘고, 한 줄을 빠뜨려도 그 속성을 꺼낼 때까지 알 수 없어요. 객체 c에 이름만 저장하고 가격은 저장하지 않았어요. c.price를 꺼내면 Product 객체에 price라는 속성이 없다는 AttributeError가 나요. 상품이 열 개라면 객체를 만들고 이름과 가격을 저장하는 세 줄을 열 번 적어야 해요. 객체를 만들 때 이름과 가격을 한꺼번에 받으면 이 문제가 없어져요. 다음 파트에서 배울 __init__이 그 일을 해요." + REAL)

# ---------- part 3 ----------
o = [sec("s-func")] + head(EB3, "먼저 8강의 함수로 속성을 한 번에 추가해요", K3)
SF = ["class Product:", "    pass", "", "def setup(product, name, price):", "    product.name = name", "    product.price = price", "", "a = Product()", 'setup(a, "연필", 1000)', "print(a.name, a.price)"]
T1 = 220
o += cell({"id": "c-s1", "lines": SF, "n": 1, "out": ["연필 1000"]}, 96, T1, 900, sel="c-s1")
o.append(mk(96, T1, 900, 3, 3, "mark", 1))
o.append(code_box(1060, 220, 764, [[("setup(", W_), ("a", CS, "sf-a"), (", ", W_), ('"연필"', CA, "sf-f"), (", ", W_), ("1000", CA, "sf-p"), (")", W_)]], ' data-build-in="rise order 2"', 40, 130))
for i, (top_, bot, c, bg) in enumerate([("a", "product", BR, BRBG), ('"연필"', "name", TEAL, K3BG), ("1000", "price", TEAL, K3BG)]):
    x = 1060 + i * 262
    o.append(harrow(x + 86, 410, 70, c, f' data-build-in="fade order {3 + i}"', 90))
    o.append(p(f"position:absolute;left:{x}px;top:480px;width:240px;height:96px;border-radius:18px;background:{bg};border:3px solid {c};font-family:{MONO};font-size:34px;font-weight:700;line-height:90px;text-align:center;color:{INK}", e(bot), f' data-build-in="rise order {3 + i}"'))
o.append(tag(1060, 640, "첫 매개변수가 속성을 추가할 객체예요", BR, 6, 30, False))
o.append(tag(1060, 700, "다음 장에서 이름이 self로 바뀌어요", K3, 6, 30, False))
o.append(caption2("product.name = name은 a.name = \"연필\"과 같은 일을 해요.", 820, 7))
W("s-func", o, "함수에 객체를 넘기면 함수 안에서 그 객체에 속성을 추가할 수 있어요. __init__을 배우기 전에, 이미 아는 함수로 같은 일을 해 봐요. setup 함수는 객체 하나와 이름, 가격을 받아요. 8강에서 배운 대로 인자는 순서대로 들어가서 product에는 a가, name에는 연필이, price에는 1000이 들어가요. 그래서 함수 안의 product.name = name은 a.name에 연필을 저장해요. 첫 번째 매개변수가 어느 객체에 속성을 추가할지 정해요. 다음 장에서 이 매개변수의 이름이 self로 바뀌어요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요." + REAL, ("p3", "self와 __init__"))

o = [sec("s-move")] + head(EB3, "그 함수를 클래스 안에 넣으면 __init__이에요", K3)
L1 = ["class Product:", "    pass", "def setup(product, name, price):", "    product.name = name", "    product.price = price", "a = Product()", 'setup(a, "연필", 1000)', "print(a.name, a.price)"]
L2 = ["class Product:", "    def __init__(self, name, price):", "        self.name = name", "        self.price = price", "", "", 'a = Product("연필", 1000)', "print(a.name, a.price)"]
T1 = 230
o += cell({"id": "mv1", "lines": L1, "out": ["연필 1000"]}, 96, T1, 840)
o += cell({"id": "mv2", "lines": L2, "out": ["연필 1000"], "attrs": ' data-build-in="rise order 1"'}, 984, T1, 840)
o.append(p(f"position:absolute;left:183px;top:186px;font-size:26px;font-weight:700;color:{GRAY}", "클래스 밖의 함수"))
o.append(p(f"position:absolute;left:1071px;top:186px;font-size:26px;font-weight:700;color:{K3}", "클래스 안의 __init__", ' data-build-in="fade order 1"'))
o.append(lsp(2, 984, T1, 840, 8, 0, 1, MD))
o.append(lsp(3, 984, T1, 840, 8, 1, 1, K3))
o.append(lsp(4, 984, T1, 840, 8, 6, 1, BR))
o.append(lspot_off(5))
for i, (k, d, c, o_) in enumerate([("① 들여쓰기", "class 아래로 옮겨요", MD, 2), ("② setup → __init__", "객체를 만들 때 자동으로 호출되는 이름이에요", K3, 3), ("③ product → self", "이름만 바뀌고 하는 일은 같아요", BR, 3), ('④ Product("연필", 1000)', "a를 넘기지 않아요. 새 객체는 파이썬이 넘겨요", TEAL, 4)]):
    y = 690 + i * 70
    o.append(row(96, y, 1728, 64, p(f"width:520px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{c};white-space:pre", e(k)) + p(f"font-size:30px;color:{INK}", e(d)), o_))
W("s-move", o, "setup 함수를 클래스 안으로 옮기고 이름을 __init__으로 바꾸면, 객체를 만들 때 자동으로 호출돼요. 왼쪽은 앞 장의 setup 함수이고 오른쪽은 같은 일을 하는 __init__이에요. 다른 점은 네 가지예요. 첫째, 함수를 class 아래로 들여 써서 클래스 안에 넣었어요. 둘째, 이름을 __init__으로 바꿨어요. 파이썬은 객체를 만들 때 이 이름의 함수를 찾아 호출해요. 셋째, 첫 번째 매개변수의 이름이 product에서 self로 바뀌었어요. 속성을 추가할 객체를 받는다는 점은 같아요. 넷째, 호출할 때 a를 넘기지 않아요. 새로 만든 객체는 파이썬이 첫 번째 매개변수에 넣어요. 두 셀의 결과는 같아요." + REAL)

o = [sec("s-init")] + head(EB3, "괄호 안의 인자가 __init__의 매개변수로 들어가요", K3)
o.append(code_box(96, 220, 1728, [[("a = ", W_), ("Product", W_, "si-new"), ("(", W_), ('"연필"', CA, "si-a1"), (", ", W_), ("1000", CA, "si-a2"), (")", W_)]], "", 44, 130))
for i, (top_, bot, c, bg, o_) in enumerate([("새 객체", "self", BR, BRBG, 1), ('"연필"', "name", TEAL, K3BG, 2), ("1000", "price", TEAL, K3BG, 3)]):
    x = 96 + i * 590
    o.append(p(f"position:absolute;left:{x}px;top:450px;width:548px;height:110px;border-radius:18px;border:3px {'dashed' if i == 0 else 'solid'} {c};background:{CARD};font-family:{MONO if i else SANS};font-size:40px;font-weight:700;line-height:104px;text-align:center;color:{INK}", e(top_), f' data-build-in="fly order {o_}" data-from="{["si-new", "si-a1", "si-a2"][i]}"'))
    o.append(harrow(x + 239, 600, 70, c, f' data-build-in="fade order {o_}"', 90))
o.append(code_box(96, 680, 1728, [[("def __init__(", W_), ("self", CS), (", ", W_), ("name", CA), (", ", W_), ("price", CA), ("):", W_)]], "", 44, 130))
# put the three parameter words right under their chips by drawing chips over the def line? Keep labels below instead.
o.append(tag(96, 404, "파이썬이 넣어요", BR, 1, 28, False))
o.append(tag(686, 404, "괄호 안의 인자가 순서대로 들어가요 (8강)", TEAL, 2, 28, False))
o.append(underline(4, 473, 579, 778, CS))
o.append(tag(96, 870, "매개변수는 셋, 적는 인자는 둘이에요. self 자리에는 아무것도 적지 않아요", BR, 4, 30, False))
o.append(tag(96, 930, "__init__: 앞뒤에 밑줄 두 개씩. initialize(초기화)를 줄인 말", K3, 5, 30, False))
W("s-init", o, "괄호 안의 인자는 self 다음 매개변수부터 순서대로 들어가고, self에는 파이썬이 새 객체를 넣어요. 객체를 만드는 줄과 __init__의 첫 줄을 위아래로 놓았어요. Product 괄호 안의 인자는 두 개인데 __init__의 매개변수는 세 개예요. 첫 번째 매개변수 self에는 파이썬이 방금 만든 빈 객체를 넣기 때문에 인자로 적지 않아요. 연필과 1000은 8강에서 배운 것처럼 name과 price에 순서대로 들어가요. __init__은 앞뒤에 밑줄을 두 개씩 적어요. init은 초기화한다는 뜻의 initialize를 줄인 말이에요.")

o = [sec("s-print")] + head(EB3, "__init__은 객체를 만들 때 자동으로 호출돼요", K3)
SP = ["class Product:", "    def __init__(self, name, price):", '        print("상품 만드는 중:", name)', "        self.name = name", "        self.price = price", "", 'a = Product("연필", 1000)', 'b = Product("지우개", 1200)', "print(a.name, b.name)"]
T1 = 220
o += cell({"id": "c-s3", "lines": SP, "n": 3, "out": ["상품 만드는 중: 연필", "상품 만드는 중: 지우개", "연필 지우개"]}, 96, T1, FW, sel="c-s3")
o.append(mk(96, T1, FW, 2, 1, "mark", 1)); o.append(tag(TX, ly(T1, 2), "확인용 print", BL, 1))
o.append(mk(96, T1, FW, 6, 2, "run", 2)); o.append(tag(TX, ly(T1, 6.5), "__init__을 적은 줄은 없어요", GR, 2))
o.append(tag(tx(96, ["상품 만드는 중: 지우개"], out=True), oy(T1, 9, 0), "a를 만들 때 한 번", GR, 3))
o.append(tag(tx(96, ["상품 만드는 중: 지우개"], out=True), oy(T1, 9, 1), "b를 만들 때 한 번", GR, 3).replace('order 3"', 'order 3"' + DELAY(250), 1))
o.append(caption2("모든 객체에 꼭 있어야 하는 값을 __init__에서 저장해요.", 880, 4))
W("s-print", o, "__init__은 객체를 만들 때마다 한 번씩 자동으로 호출돼요. 정말 자동으로 호출되는지 보려고 __init__ 첫 줄에 print를 넣었어요. __init__을 호출하는 줄은 적지 않았는데, Product로 객체를 만드는 두 줄마다 상품 만드는 중이라는 글이 한 번씩 출력됐어요. 객체마다 꼭 있어야 하는 값은 __init__에서 저장해 두면 돼요. 확인이 끝나면 print 줄은 지워도 돼요." + REAL)

SELF_CODE = [[("def __init__(", W_), ("self", CS), (", name, price):", W_)], [("    ", W_), ("self", CS), (".name = name", W_)], [("    ", W_), ("self", CS), (".price = price", W_)]]
for k, (sid, cur_line) in enumerate([("s-self1", 0), ("s-self2", 1)]):
    o = [sec(sid, "magic" if k else "fade")] + head(EB3, "self는 지금 만들고 있는 객체예요", K3)
    for i, t in enumerate(['a = Product("연필", 1000)', 'b = Product("지우개", 1200)']):
        on = i == cur_line
        o.append(p(f"position:absolute;left:96px;top:{240 + i * 110}px;width:820px;height:92px;border-radius:14px;padding:0 28px;line-height:92px;font-family:{MONO};font-size:36px;font-weight:700;color:{INK if on else '#B4B9C3'};background:{K3BG if on else CARD};border:3px solid {K3 if on else LINE};white-space:pre", e(t), f' id="line{i}"'))
    o.append(code_box(96, 500, 820, SELF_CODE, ' id="initbox"', 34, 260))
    o.append(obj("a" if k else "self", [("name", '"연필"'), ("price", "1000")], 1100, 240, 480, cls="", rh=68, fs=32, sid="obj-a"))
    if k:
        o.append(obj("self", [("name", '"지우개"'), ("price", "1200")], 1100, 560, 480, cls="", rh=68, fs=32, sid="obj-b", attrs=' data-build-in="rise order 1"'))
    o.append(pill("← 생성 중", 1610, 300 + k * 320, BR, "#FFE7C2", ' id="self-pill"', 36))
    if not k:
        o.append(pulse(1, "self-pill"))
    o.append(p(f"position:absolute;left:96px;top:880px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{INK}",
               ("첫째 줄에서는 a에 저장될 객체가, 둘째 줄에서는 b에 저장될 객체가 self예요. 같은 코드로 객체마다 다른 값을 저장해요." if k else "첫째 줄을 실행하는 동안에는 새로 만든 객체가 self예요. 이 객체는 __init__이 끝난 뒤 a에 저장돼요."), ' id="selfnote"'))
    W(sid, o, ("self는 지금 만들고 있는 객체를 가리켜요. 첫째 줄을 실행하는 도중을 그린 그림이에요. 파이썬은 빈 객체를 하나 만들고, 그 객체를 self에 넣어 __init__을 호출해요. self.name = name을 실행하면 그 객체에 name 속성이 추가돼요. 객체는 __init__이 끝난 뒤에 a에 저장되기 때문에 그림의 이름이 아직 self예요. 다음 장에서 b를 만들 때를 봐요."
                if not k else "둘째 줄을 실행할 때는 self가 새 객체를 가리켜요. 첫 번째 객체는 완성돼서 a에 저장됐어요. 둘째 줄에서는 새로운 빈 객체가 self에 들어가고, 같은 __init__ 코드가 이번에는 그 객체에 지우개와 1200을 저장해요. __init__이 끝나면 이 객체는 b에 저장돼요. 객체를 만들 때마다 self가 가리키는 객체가 달라지기 때문에, __init__을 한 번만 적어도 객체를 필요한 만큼 만들 수 있어요."))

o = [sec("s-steps")] + head(EB3, "a = Product(\"연필\", 1000) 한 줄의 실행 순서", K3)
ST5 = [("①", 'Product("연필", 1000)', "빈 객체를 하나 만들어요"),
       ("②", "__init__(빈 객체, ...)", "빈 객체가 self로 들어가요"),
       ("③", 'self.name = "연필"', "name 속성을 추가해요"),
       ("④", "self.price = 1000", "price 속성을 추가해요"),
       ("⑤", "a = 완성된 객체", "객체를 변수 a에 저장해요")]
o.append(f'<div style="position:absolute;left:122px;top:250px;width:4px;height:600px;background:{K3BG}"></div>')
for i, (n_, code, what) in enumerate(ST5):
    o.append(f'<div id="stp-{i + 1}" data-build-in="rise order {i + 1}"{DIM("st")} style="position:absolute;left:96px;top:{220 + i * 146}px;width:1100px;height:130px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + p(f"width:56px;height:56px;flex:none;border-radius:50%;background:{K3};color:#FFFFFF;font-size:30px;font-weight:900;line-height:56px;text-align:center", str(i + 1))
             + '<div style="display:flex;flex-direction:column;gap:4px">' + p(f"font-family:{MONO};font-size:36px;font-weight:700;color:{INK};white-space:pre", e(code))
             + p(f"font-size:28px;color:{SUB}", e(what)) + '</div></div>')
o.append(obj("빈 객체", [], 1260, 230, 564, cls="", empty="아직 속성이 없어요", rh=68, attrs=' data-build-in="rise order 1"'))
o.append(obj("self", [("name", '"연필"')], 1260, 230, 564, cls="", rh=68, fs=32, attrs=' data-build-in="fly order 3" data-from="stp-3"'))
o.append(obj("self", [("name", '"연필"'), ("price", "1000")], 1260, 230, 564, cls="", rh=68, fs=32, attrs=' data-build-in="fly order 4" data-from="stp-4"'))
o.append(obj("a", [("name", '"연필"'), ("price", "1000")], 1260, 230, 564, cls="", rh=68, fs=32, attrs=' data-build-in="fly order 5" data-from="stp-5"'))
o.append(p(f"position:absolute;left:1260px;top:540px;width:564px;font-size:30px;font-weight:700;line-height:1.5;word-break:keep-all;color:{K3}", "②~④에서는 이 객체가 self예요. ⑤에서 변수 a에 저장돼요.", ' data-build-in="fade order 6"'))
W("s-steps", o, "객체를 만드는 한 줄은 빈 객체 만들기, 속성 추가, 변수에 저장하기 순서로 실행돼요. a = Product(연필, 1000) 한 줄을 다섯 단계로 나눴어요. 먼저 빈 객체가 하나 만들어져요. 파이썬은 그 빈 객체를 self에, 연필과 1000을 name과 price에 넣어 __init__을 호출해요. __init__ 안에서 name 속성과 price 속성이 차례로 추가돼요. 오른쪽 그림에서 속성이 하나씩 늘어나는 것을 확인해요. __init__이 끝나면 완성된 객체가 등호 왼쪽의 a에 저장돼요. 1강에서 배운 것처럼 등호 오른쪽을 먼저 실행하고 결과를 왼쪽 변수에 저장하는 순서예요.")

# ---------- step-by-step object lab (positions are fixed by lab_stamp.js; only the help line loses its card) ----------
LAB_CSS = ("<style>"
           "#s-lab button{font-family:" + SANS.replace("'", '"') + ";font-size:26px;font-weight:700;border-radius:14px;padding:10px 22px;cursor:pointer;border:3px solid #C9CED8;background:#FFFFFF;color:#1D2330}"
           "#s-lab .lb-pick button.lb-on{background:#9A5B13;border-color:#9A5B13;color:#FFFFFF}"
           "#s-lab button:disabled{opacity:.45;cursor:default}"
           "#s-lab .lb-go{background:#0F7C86;border-color:#0F7C86;color:#FFFFFF}"
           "#s-lab code{font-family:" + MONO.replace("'", '"') + ";font-size:25px;color:#1D2330;background:#F1F0EC;border-radius:8px;padding:2px 8px}"
           "@keyframes lbPop{from{opacity:0;transform:scale(.8)}to{opacity:1;transform:none}}"
           "</style>")


def lab_btns(rid, label, vals, on):
    bs = "".join(f'<button data-v="{e(v)}" class="{"lb-on" if v == on else ""}">{e(v)}</button>' for v in vals)
    return (f'<div id="{rid}" class="lb-pick" style="display:flex;flex-direction:row;align-items:center;gap:14px">'
            + p(f"width:90px;font-size:26px;font-weight:700;color:{SUB}", e(label)) + bs + '</div>')


def code_line(txt, c=W_, sid=None):
    idp = f' id="{sid}"' if sid else ""
    return p(f"height:58px;font-family:{MONO};font-size:30px;font-weight:700;line-height:58px;color:{c};white-space:pre", txt, idp)


o = [sec("s-lab"), LAB_CSS] + head(EB3, "눌러 보기: 객체가 만들어지는 순서", K3)
o.append('<div style="position:absolute;left:96px;top:186px;width:820px;height:130px;display:flex;flex-direction:column;gap:14px">'
         + lab_btns("lb-names", "이름", ["연필", "지우개", "자", "풀"], "연필") + lab_btns("lb-prices", "가격", ["1000", "1200", "1500"], "1000") + '</div>')
o.append('<div style="position:absolute;left:96px;top:440px;width:820px;height:396px;background:#252B36;border-radius:22px;padding:24px 34px;overflow:hidden">'
         + f'<div id="lb-hl" style="position:absolute;left:0;top:24px;width:820px;height:58px;background:rgba(242,196,141,.20);border-left:8px solid {CS};opacity:0;transition:top .45s ease,opacity .3s"></div>'
         + code_line(f'<span style="color:{CK}">class</span> Product:')
         + code_line(f'    <span style="color:{CK}">def</span> <span style="color:{CM}">__init__</span>(<span style="color:{CS}">self</span>, <span style="color:{CA}">name</span>, <span style="color:{CA}">price</span>):')
         + code_line(f'        <span style="color:{CS}">self</span>.name = <span style="color:{CA}">name</span>')
         + code_line(f'        <span style="color:{CS}">self</span>.price = <span style="color:{CA}">price</span>')
         + code_line("&#160;")
         + code_line(f'<span style="color:{CS}">a</span> = Product(<span style="color:{CA}">"연필"</span>, <span style="color:{CA}">1000</span>)', sid="lb-call")
         + '</div>')
o.append('<div style="position:absolute;left:96px;top:852px;width:820px;display:flex;flex-direction:row;gap:16px">'
         '<button id="lb-next" class="lb-go">한 단계씩 ▶</button><button id="lb-auto">한 번에 만들기</button><button id="lb-reset">처음부터</button></div>')
o.append(mold(960, 196, 400, 190, "Product", ["__init__(self, name,", "         price)"], fs=22))
o.append(f'<div id="lb-locals" style="position:absolute;left:1400px;top:196px;width:424px;height:190px;background:{K3BG};border:3px dashed {TEAL};border-radius:22px;padding:18px 26px;display:flex;flex-direction:column;gap:8px;opacity:0;transition:opacity .5s">'
         + p(f"font-size:22px;font-weight:700;color:{TEAL}", "__init__의 매개변수 (지역 변수)")
         + f'<div style="display:flex;flex-direction:row;gap:12px">{p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SUB}", "name =")}{p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", "&quot;연필&quot;", " id=\"lb-ln\"")}</div>'
         + f'<div style="display:flex;flex-direction:row;gap:12px">{p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{SUB}", "price =")}{p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", "1000", " id=\"lb-lp\"")}</div></div>')
o.append(f'<div id="lb-self" style="position:absolute;left:980px;top:440px;width:310px;height:80px;display:flex;flex-direction:row;align-items:center;gap:14px;opacity:0;transition:opacity .4s">'
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{INK};background:{CS};border-radius:999px;padding:8px 26px", "self")
         + f'<x-shape kind="arrow-right" style="width:130px;height:30px;background:{BR}"></x-shape></div>')
o.append(p(f"position:absolute;left:1300px;top:470px;width:480px;font-size:24px;color:{GRAY};text-align:center", "버튼을 누르면 여기에 객체가 나타나요"))
o.append(f'<div style="position:absolute;left:960px;top:680px;width:864px;height:222px;border-top:3px solid {LINE};padding:18px 0;display:flex;flex-direction:column;gap:14px">'
         + '<div style="display:flex;flex-direction:row;gap:14px;align-items:center">' + p(f"font-size:24px;font-weight:700;color:{BR}", "만든 상품") + p(f"font-size:24px;font-weight:700;color:{GRAY}", "", ' id="lb-count"') + '</div>'
         + f'<div id="lb-tray" style="display:flex;flex-direction:row;gap:16px;align-items:center;height:124px">{p(f"font-size:24px;color:{GRAY}", "아직 없어요. 완성된 객체가 여기에 모여요.")}</div></div>')
o.append(f'<div style="position:absolute;left:96px;top:326px;width:820px;height:104px;display:flex;align-items:center">'
         + p(f"font-size:28px;font-weight:500;line-height:1.4;color:{INK}", "이름과 가격을 고르고 <b>한 단계씩</b>이나 <b>한 번에 만들기</b>를 눌러요. 브라우저로 연 슬라이드에서 눌러져요.", ' id="lb-msg"') + '</div>')
o.append(cursor(1, target="lb-next"))
o.append(cursor_off(2))
with open(os.path.join(HERE, "lab_stamp.js")) as f:
    o.append('<script type="text/slide-js">\n' + f.read() + '</script>')
W("s-lab", o, "앞 장의 다섯 단계를 버튼으로 하나씩 실행해 봐요. 브라우저로 슬라이드를 열면 버튼을 누를 수 있어요. 이름과 가격을 고르고 한 단계씩을 누르면 왼쪽 코드에서 지금 실행하는 줄이 표시돼요. 오른쪽에서는 빈 객체가 만들어지고, self가 그 객체를 가리키고, name 속성과 price 속성이 차례로 추가돼요. __init__이 끝나면 매개변수는 사라지고 객체가 a에 저장돼요. 한 번 더 만들면 이번에는 b가 만들어지고 self는 새 객체를 가리켜요. 수강생에게 다음 단계에서 무엇이 바뀔지 먼저 물어보고 눌러 보세요.")

o = [sec("s-lr")] + head(EB3, "self.name = name의 왼쪽과 오른쪽은 달라요", K3)
o.append(code_box(96, 230, 1728, [[("self.name", CS), (" = ", W_), ("name", CA)]], ' data-build-in="rise order 1"', 72, 190, "24px 80px"))
o.append(harrow(330, 470, 80, BR, ' data-build-in="fade order 2"', 90))
o.append(harrow(800, 470, 80, TEAL, ' data-build-in="fade order 3"', 90))
o.append(obj("self", [("name", '"연필"')], 96, 560, 620, cls="", rh=72, fs=34, attrs=' data-build-in="rise order 2"'))
o.append(tag(96, 790, "객체에 저장되는 속성. a.name으로 꺼내요", BR, 2, 30, False))
o.append(p(f"position:absolute;left:820px;top:580px;height:90px;border-radius:18px;border:3px dashed {TEAL};background:{K3BG};padding:0 30px;font-family:{MONO};font-size:36px;font-weight:700;line-height:84px;color:{INK}", 'name = "연필"', ' data-build-in="rise order 3"'))
o.append(tag(820, 790, "인자를 받은 매개변수. __init__이 끝나면 사라져요 (9강)", TEAL, 3, 30, False))
o.append(caption2("헷갈리면 이름 앞에 self.이 있는지 확인하세요.", 960, 4))
W("s-lr", o, "왼쪽 self.name은 객체에 저장되는 속성이고, 오른쪽 name은 인자를 받은 매개변수예요. self.name에 저장한 값은 __init__이 끝난 뒤에도 남아서 a.name으로 꺼낼 수 있어요. 객체는 __init__이 끝난 뒤에 a에 저장되기 때문에 그림에는 self라고 적었어요. 오른쪽 name은 9강에서 배운 지역 변수라서 __init__이 끝나면 사라져요. 그래서 사라지기 전에 값을 속성으로 옮겨 저장해야 하고, 그 일을 하는 줄이 self.name = name이에요. 매개변수와 속성의 이름이 꼭 같을 필요는 없지만, 어떤 값인지 알아보기 쉽게 보통 같은 이름을 써요.")

o = [sec("s-noself")] + head(EB3, "self.를 빼면 객체에 저장되지 않아요", K3)
NS = ["class Product:", "    def __init__(self, name, price):", "        name = name", "        price = price", "", 'a = Product("연필", 1000)', "print(a.name)"]
T1 = 220
o += cell({"id": "c-s4", "lines": NS, "n": 4, "out": ["AttributeError: 'Product' object has no attribute 'name'"], "err": True}, 96, T1, 1100, sel="c-s4")
o.append(mk(96, T1, 1100, 2, 2, "err", 1)); o.append(tag(tx(96, ["        price = price"]), ly(T1, 2.5), "매개변수에 자기 값을 다시 넣었어요", RED, 1))
o.append(obj("a", [], 1300, 220, 524, cls="", empty="저장된 속성이 없어요", rh=90, attrs=' data-build-in="rise order 2"'))
o.append(out_ul(2, 96, T1, 7, 0, "AttributeError: 'Product' object ", "has no attribute 'name'"))
o.append(fix(96, 680, "name = name", "self.name = name", 3, 34, good_html=f'<span{MARK(4)} style="background:#FFE58A;border-radius:6px">self.</span>name = name'))
o.append(caption2("객체에 저장할 값은 self.이름 = 값으로 적어요.", 820, 4))
W("s-noself", o, "self.를 빼면 값이 객체에 저장되지 않아서 AttributeError가 나요. name = name은 매개변수 name에 자기 값을 다시 넣는 줄이에요. 객체에는 속성이 하나도 추가되지 않아요. 그래서 a.name을 꺼내면 name이라는 속성이 없다는 AttributeError가 나요. 9강에서 배운 것처럼 함수 안의 변수는 함수가 끝나면 사라지고, __init__도 함수라서 똑같이 동작해요. 객체에 저장하려면 self.name = name처럼 self.를 적어야 해요." + REAL)

o = [sec("s-start")] + head(EB3, "인자로 받지 않는 속성도 만들 수 있어요", K3)
SS = B_INIT + ["        self.sold_out = False", "", 'a = Product("연필", 1000)', "print(a.name, a.price, a.sold_out)"]
T1 = 250
o += cell({"id": "c-s5", "lines": SS, "n": 5, "out": ["연필 1000 False"]}, 96, T1, 1100, sel="c-s5")
o.append(code_ul(1, 96, T1, 4, "        ", "self.sold_out = False", GR)); o.append(tag(tx(96, ["        self.sold_out = False"]), ly(T1, 4), "항상 False로 시작해요", GR, 1))
o.append(obj("a", [("name", '"연필"'), ("price", "1000"), ("sold_out", "False")], 1300, 250, 524, cls="", rh=68, fs=32, attrs=' data-build-in="rise order 2"'))
o.append(caption2("적립 0점, 판매 0개처럼 모든 객체가 같은 값으로 시작하는 속성에 써요.", 800, 3))
W("s-start", o, "모든 객체가 같은 값으로 시작하는 속성은 인자로 받지 않고 __init__ 안에서 정해요. sold_out은 품절인지 나타내는 속성이에요. 새로 등록하는 상품은 모두 판매 중이라서 처음 값을 False로 정했어요. 회원의 적립 점수나 상품의 판매 개수처럼 0에서 시작하는 값도 같은 방법으로 만들어요. 6파트의 회원 적립 실습에서 다시 써요." + REAL)

# ---------- part 4 ----------
o = [sec("f-method")] + head(EB4, "클래스 안의 함수가 메서드예요", K4)
FM = B_INIT + [""] + B_INTRO + ["", 'a = Product("연필", 1000)', 'b = Product("지우개", 1200)', "a.intro()", "b.intro()"]
T1 = 210
o += cell({"id": "c-f1", "lines": FM, "n": 1, "out": ["연필 1000 원", "지우개 1200 원"]}, 96, T1, FW, sel="c-f1")
o.append(mk(96, T1, FW, 5, 2, "mark", 1)); o.append(tag(TX, ly(T1, 5), "메서드. 첫 매개변수는 self", K4, 1))
o.append(tag(TX, ly(T1, 6), "호출한 객체의 이름과 가격", BR, 2))
o.append(rb(3, 96, T1, FW, 10, 2)); o.append(tag(TX, ly(T1, 10.5), "객체.메서드()로 호출", GR, 3))
o.append(run_off(4))
o.append(caption2("intro(p1)처럼 인자로 넘기지 않고 a.intro()로 호출해요.", 960, 4))
W("f-method", o, "클래스 안에 정의한 함수를 메서드라고 하고, a.intro()처럼 객체 뒤에 점을 찍어 호출해요. __init__ 아래에 def intro를 같은 깊이로 들여 썼어요. 메서드의 첫 번째 매개변수도 self예요. 그래서 메서드 안에서 self.name과 self.price로 객체의 값을 꺼낼 수 있어요. 1파트에서는 intro(p1)처럼 딕셔너리를 함수에 넘겼는데, 이제는 객체 이름 뒤에 점과 메서드 이름을 적어요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요." + REAL, ("p4", "메서드"))

o = [sec("f-same")] + head(EB4, "a.intro()는 Product.intro(a)와 같아요", K4)
o.append(code_box(96, 270, 700, [[("a", CS), (".intro()", W_)]], ' id="fs-short" data-build-in="rise order 1"', 64, 170))
o.append(harrow(830, 340, 150, K4, ' data-build-in="fade order 2"'))
o.append(code_box(1014, 270, 810, [[("Product.intro(", W_), ("a", CS), (")", W_)]], ' data-build-in="fly order 2" data-from="fs-short"', 64, 170))
o.append(tag(1014, 490, "점 앞의 a가 self로 들어가요", BR, 3, 30, False))
T1 = 620
o += cell({"id": "c-f2", "lines": ["Product.intro(a)", "Product.intro(b)"], "n": 2, "out": ["연필 1000 원", "지우개 1200 원"], "attrs": ' data-build-in="rise order 4"'}, 96, T1, 900, sel="c-f2")
o.append(tag(tx(96, ["지우개 1200 원"], out=True), oy(T1, 2, 0.5), "a.intro(), b.intro()와 결과가 같아요", GRAY, 4))
W("f-same", o, "a.intro()를 호출하면 점 앞의 a가 self로 들어가요. def intro(self)에는 매개변수가 하나 있는데 a.intro()의 괄호는 비어 있어요. 파이썬이 점 앞의 객체 a를 첫 번째 인자로 넣기 때문이에요. Product.intro(a)라고 적어도 결과가 같은 것을 셀에서 확인할 수 있어요. 평소에는 더 짧은 a.intro()를 써요. 정리하면 메서드의 self는 메서드를 호출한 객체이고, __init__의 self는 새로 만들고 있는 객체예요." + REAL)

o = [sec("f-change")] + head(EB4, "메서드로 속성을 바꾸고, 계산한 값을 반환해요", K4)
FC = B_INIT + ["", "    def discount(self, won):", "        self.price = self.price - won", "", "    def total(self, qty):", "        return self.price * qty", "", 'a = Product("연필", 1000)', 'b = Product("지우개", 1200)', "a.discount(200)", "print(a.price, b.price)", "print(a.total(3))"]
T1 = 200
o += cell({"id": "c-f3", "lines": FC, "n": 3, "out": ["800 1200", "2400"]}, 96, T1, 1100, sel="c-f3")
o.append(lsp(1, 96, T1, 1100, len(FC), 5, 2, BL)); o.append(tag(tx(96, ["        self.price = self.price - won"]), ly(T1, 5.5), "속성 바꾸기", BL, 1))
o.append(lsp(2, 96, T1, 1100, len(FC), 8, 2, GR)); o.append(tag(tx(96, ["        self.price = self.price - won"]), ly(T1, 8.5), "값 반환하기", GR, 2))
o.append(lspot_off(3))
o.append(obj("a", [("name", '"연필"'), ("price", "800")], 1300, 200, 524, cls="", rh=68, fs=32, attrs=' data-build-in="rise order 3"', vids={"price": ("fc-ap", "1000")}))
o.append(obj("b", [("name", '"지우개"'), ("price", "1200")], 1300, 480, 524, cls="", rh=68, fs=32, attrs=' data-build-in="rise order 3"'))
o.append(mk(96, T1, 1100, 13, 1, "mark", 4))
o.append(text(4, "fc-ap", "800"))
o.append(tag(1300, 770, "self는 a라서 b의 가격은 그대로예요", K4, 5, 28, False))
W("f-change", o, "메서드에서 self.price처럼 속성을 바꾸거나, 계산한 값을 return으로 반환할 수 있어요. self 뒤에는 매개변수를 더 적을 수 있어요. discount는 할인할 금액 won을 받아서 가격에서 빼요. a.discount(200)을 호출하면 self가 a라서 a의 가격만 800원이 되고, b의 가격은 1200원 그대로예요. 속성은 객체마다 따로 저장되기 때문이에요. total은 수량을 받아 가격에 곱한 값을 반환해요. 8강에서 배운 것처럼 반환한 값은 print로 출력하거나 변수에 담아 쓸 수 있어요." + REAL)

o = [sec("f-compare")] + head(EB4, "값을 빠뜨리면 객체를 만들 때 바로 오류가 나요", K4)
CW = [330, 660, 660]
o += plain_rows(96, 220, 1728, [["만들기", 'p1 = {"name": "연필", ...}', 'a = Product("연필", 1000)'],
                                ["소개하기", "intro(p1)", "a.intro()"],
                                ["기능의 위치", "딕셔너리와 따로", "클래스 안에 함께"],
                                ["값 꺼내기", 'p1["name"]', "a.name"],
                                ["값을 빠뜨리면", "꺼낼 때 KeyError", "만들 때 TypeError"],
                                ["알맞은 경우", "잠깐 저장하는 값", "같은 형식의 객체가 여러 개일 때"]], CW, 1, 104, ["", "딕셔너리와 함수 (1파트)", "클래스"], 30, rid="fc-r", same=True)
o.append(spot(2, target="fc-r2", pad=6, r=12, dim=0.5))
o.append(spot(3, target="fc-r4", pad=6, r=12, dim=0.5))
o.append(spot_off(4))
W("f-compare", o, "클래스는 값과 기능을 함께 정의하고, 필요한 값이 모자라면 객체를 만들 때 오류를 내요. 1파트의 딕셔너리 방식과 비교한 표예요. 딕셔너리에는 값만 저장하고 기능은 함수로 따로 만들었어요. 클래스에는 값과 기능을 함께 적어요. 값을 빠뜨렸을 때의 차이가 가장 커요. 딕셔너리는 나중에 값을 꺼낼 때 KeyError가 나지만, 클래스는 객체를 만들 때 TypeError가 나요. 객체를 만든 뒤에 생긴 오타는 클래스도 알려 주지 않아요. a.prcie = 800이라고 적으면 오류 없이 prcie 속성이 새로 생기고 a.price는 1000 그대로예요. 잠깐 저장할 값에는 딕셔너리가 간단하고, 같은 형식의 객체를 여러 개 만들어 쓸 때는 클래스가 알맞아요.")

# ---------- part 5: the error line, one reading tag, the fix ----------
o = [sec("t-missing")] + head(EB5, "인자가 모자라면 missing argument", K5)
TM = B_INIT + ["", "    def intro():", '        print("상품")', "", 'a = Product("연필")']
T1 = 210
o += cell({"id": "c-t1", "lines": TM, "n": 1, "out": ["TypeError: Product.__init__() missing 1 required positional argument: 'price'"], "err": True}, 96, T1, 1728, sel="c-t1")
o.append(mk(96, T1, 1728, 8, 1, "err", 1)); o.append(shake(1, "c-t1")); o.append(tag(tx(96, ['a = Product("연필")']), ly(T1, 8), "인자가 하나뿐이에요", RED, 1))
o.append(out_ul(2, 96, T1, 9, 0, "TypeError: Product.__init__() ", "missing 1 required positional argument: 'price'"))
o.append(tag(96, 740, "뜻: __init__에 꼭 필요한 인자 1개, price가 없어요", RED, 2, 32, False))
o.append(fix(96, 820, 'a = Product("연필")', 'a = Product("연필", 1000)', 3, 34))
o.append(caption2("self를 뺀 매개변수 수만큼 인자를 적어요.", 960, 4))
W("t-missing", o, "missing argument는 객체를 만들 때 인자가 모자라다는 뜻이에요. 이름만 넣고 가격을 빠뜨려서, __init__에 꼭 필요한 인자 price가 없다는 TypeError가 났어요. self에는 파이썬이 객체를 넣으니까 self를 뺀 매개변수 수만큼 인자를 적으면 돼요. 1파트의 딕셔너리에서는 값을 꺼낼 때 오류가 났지만 클래스에서는 객체를 만드는 줄에서 바로 나요. 클래스 안의 intro에는 다음 장에서 볼 실수를 미리 넣어 뒀어요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요." + REAL, ("p5", "오류와 함정"))

o = [sec("t-noself")] + head(EB5, "메서드에 self를 빼면 takes 0 positional arguments", K5)
o.append(side(96, 210, 900, 190, "앞 셀의 클래스 일부", ["    def intro():", '        print("상품")'], [], RED, "#F8E6E6", fs=28, dashed=True))
T1 = 440
o += cell({"id": "c-t2", "lines": ['a = Product("연필", 1000)', "a.intro()"], "n": 2, "out": ["TypeError: Product.intro() takes 0 positional arguments but 1 was given"], "err": True}, 96, T1, 1728, sel="c-t2")
o.append(out_ul(1, 96, T1, 2, 0, "TypeError: Product.intro() ", "takes 0 positional arguments but 1 was given"))
o.append(tag(96, 650, "뜻: 매개변수는 0개인데 점 앞의 a가 인자로 1개 들어왔어요", RED, 1, 32, False))
o.append(underline(2, 196, 398, 325, RED))
o.append(fix(96, 740, "def intro():", "def intro(self):", 3, 34, good_html=f'def intro(<span{MARK(4)} style="background:#FFE58A;border-radius:6px">self</span>):'))
o.append(caption2("a.intro()는 Product.intro(a)와 같아서 a가 인자로 들어가요.", 960, 4))
W("t-noself", o, "메서드를 정의할 때 self를 빼면 a.intro()를 호출할 때 TypeError가 나요. 오류 메시지는 받을 매개변수가 0개인데 인자가 1개 들어왔다는 뜻이에요. 괄호를 비워 두고 호출했는데도 1개라고 나오는 것은, 4파트에서 본 것처럼 a.intro()가 Product.intro(a)와 같기 때문이에요. 메서드 안에서 self를 쓰지 않더라도 첫 번째 매개변수로 self를 적어야 해요." + REAL)

o = [sec("t-init")] + head(EB5, "밑줄을 하나만 적으면 takes no arguments", K5)
TI = ["class Product:", "    def _init_(self, name, price):", "        self.name = name", "        self.price = price", "", 'a = Product("연필", 1000)']
T1 = 210
o += cell({"id": "c-t4", "lines": TI, "n": 3, "out": ["TypeError: Product() takes no arguments"], "err": True}, 96, T1, 1728, sel="c-t4")
o.append(code_box_mark(1, 96, T1, 1, "    def ", "_init_")); o.append(tag(tx(96, ["    def _init_(self, name, price):"]), ly(T1, 1), "밑줄이 하나씩이에요", RED, 1))
o.append(tag(96, 630, "뜻: __init__이 없어서 Product()에 인자를 넣을 수 없어요", RED, 2, 32, False))
o.append(fix(96, 710, "def _init_(self, ...)", "def __init__(self, ...)", 3, 34, good_html=f'def _<span{MARK(4)} style="background:#FFE58A;border-radius:4px">_</span>init_<span{MARK(4)} style="background:#FFE58A;border-radius:4px">_</span>(self, ...)'))
o.append(caption2("__int__처럼 글자가 빠져도 같은 오류가 나요.", 880, 4))
W("t-init", o, "takes no arguments가 나오면 __init__의 이름을 먼저 확인해요. 밑줄을 앞뒤에 하나씩만 적었어요. 파이썬은 객체를 만들 때 밑줄이 앞뒤에 두 개씩 있는 __init__만 찾아 호출해요. _init_은 평범한 메서드로 취급해서 호출하지 않아요. 그래서 Product에는 인자를 넣을 수 없다는 TypeError가 나요. 밑줄이 두 개인지, init의 철자가 맞는지 확인해요. VS Code에서는 밑줄 두 개가 이어져 보여서 개수를 놓치기 쉬워요." + REAL)

o = [sec("t-print")] + head(EB5, "객체를 print하면 클래스 이름과 주소가 나와요", K5)
TP = B_INIT + ["", 'a = Product("연필", 1000)', "print(a)"]
T1 = 210
ADDR = "0x7f75fffd4830"
o += cell({"id": "c-t5", "lines": TP, "n": 4, "out": [f"<__main__.Product object at {ADDR}>"]}, 96, T1, 1100, sel="c-t5")
o.append(tag(tx(96, [f"<__main__.Product object at {ADDR}>"], out=True), oy(T1, 7, 0), "오류는 아니에요", K5, 1))
segs = [("<", W_, None), ("__main__.Product", "#D9C2A8", "이 노트북의 Product 클래스"), (" ", W_, None), ("object", CS, "객체"), (" ", W_, None), (f"at {ADDR}", "#9AA1AE", "메모리 주소. 실행할 때마다 달라요"), (">", W_, None)]
o.append(code_box(96, 640, 1728, [[(t, c) for t, c, _ in segs]], "", 40, 120))
for i, (x, txt, c) in enumerate([(154, "이 노트북의 Product 클래스", MD), (562, "객체", BR), (804, "메모리 주소. 실행할 때마다 달라요", GRAY)]):
    o.append(f'<div data-build-in="fade order {2 + i}" style="position:absolute;left:{x}px;top:774px;width:6px;height:44px;background:{c};border-radius:3px"></div>')
    o.append(p(f"position:absolute;left:{x}px;top:826px;font-size:30px;font-weight:700;color:{c};white-space:nowrap", e(txt), f' data-build-in="fade order {2 + i}"'))
o.append(caption2("지금은 a.name처럼 속성을 출력하고, 14강에서 __str__로 바꿔요.", 940, 5))
W("t-print", o, "객체를 그대로 print하면 오류는 아니지만 이름이나 가격이 나오지 않아요. 지금 노트북에서 만든 Product 클래스의 객체이고 메모리의 어느 주소에 있는지만 알려 줘요. 0x로 시작하는 주소는 실행할 때마다 달라서 내 화면과 슬라이드가 달라도 괜찮아요. 어떤 속성을 어떻게 보여 줄지 클래스에 정해 두지 않았기 때문이에요. 지금은 a.name처럼 속성을 꺼내 출력하고, 다음 챕터에서 __str__로 출력 모양을 정해요." + REAL)

# ---------- part 6 ----------
o = [sec("x-order")] + head(EB6, "상품 주문: 주문한 상품을 출력하고 합계 구하기", K6)
XO = B_INIT + [""] + B_INTRO + ["", 'order = [Product("연필", 1000), Product("지우개", 1200), Product("연필", 1000)]', "for p in order:", "    p.intro()", "total = sum([p.price for p in order])", 'print("합계", total, "원")']
T1 = 200
CFS[0] = 26   # the order line is long; 26px keeps it on one line inside the 1340px cell
o += [re.sub(r'<p( style="[^"]*">합계 3200 원</p>)', lambda m: "<p" + COUNT(4) + m.group(1), x) for x in cell({"id": "c-x1", "lines": XO, "n": 1, "out": ["연필 1000 원", "지우개 1200 원", "연필 1000 원", "합계 3200 원"]}, 96, T1, 1340, sel="c-x1")]
o.append(rb(1, 96, T1, 1340, 8)); o.append(tag(1460, ly(T1, 8), "객체를 리스트에 저장", BL, 1))
o.append(rb(2, 96, T1, 1340, 9, 2)); o.append(tag(1460, ly(T1, 9.5), "상품마다 intro 호출", GR, 2))
o.append(rb(3, 96, T1, 1340, 11)); o.append(run_off(4)); o.append(tag(1460, ly(T1, 11), "12강의 컴프리헨션", BL, 3))
o.append(tag(tx(96, ["지우개 1200 원"], out=True), oy(T1, 13, 3), "p.price만 모아서 더했어요", K6, 4))
CFS[0] = 30
W("x-order", o, "객체도 리스트에 저장하고 for로 하나씩 꺼내 쓸 수 있어요. 고객 한 명이 주문한 상품 세 개를 객체로 만들어 리스트에 저장했어요. 숫자나 문자열을 리스트에 담을 때와 방법이 같아요. for로 상품을 하나씩 꺼내 p.intro()를 호출하면 각 상품의 이름과 가격이 출력돼요. 합계는 12강의 컴프리헨션으로 p.price만 모은 다음 sum으로 구했어요. 이 파트는 새 커널이라 셀 번호가 [1]부터예요." + REAL, ("p6", "실습"))

o = [sec("x-drink")] + head(EB6, "노트 상품: 크기 기본값과 상품 이름표 만들기", K6)
XD = ["class Notebook:", '    def __init__(self, name, price, size="A5"):', "        self.name = name", "        self.price = price", "        self.size = size", "", "    def label(self):", '        return f"{self.name}({self.size}) {self.price:,}원"', "", 'n1 = Notebook("lined", 5000)', 'n2 = Notebook("grid", 4000, "A4")', "print(n1.label())", "print(n2.label())"]
T1 = 200
o += cell({"id": "c-x2", "lines": XD, "n": 2, "out": ["lined(A5) 5,000원", "grid(A4) 4,000원"]}, 96, T1, 1300, sel="c-x2")
o.append(lsp(1, 96, T1, 1300, len(XD), 1, 1, BL)); o.append(tag(tx(96, ['    def __init__(self, name, price, size="A5"):']), ly(T1, 1), "9강의 기본값", BL, 1))
o.append(lsp(2, 96, T1, 1300, len(XD), 6, 2, GR)); o.append(lspot_off(3)); o.append(tag(tx(96, ["    def label(self):"]), ly(T1, 6), "문자열을 반환해요", GR, 2))
o.append(obj("n1", [("name", '"lined"'), ("price", "5000"), ("size", '"A5"')], 1440, 200, 384, cls="", fs=26, rh=54, attrs=' data-build-in="rise order 3"'))
o.append(obj("n2", [("name", '"grid"'), ("price", "4000"), ("size", '"A4"')], 1440, 500, 384, cls="", fs=26, rh=54, attrs=' data-build-in="rise order 4"'))
o.append(tag(1440, 820, "size를 생략하면 \"A5\"", BL, 4, 26, False))
W("x-drink", o, "__init__에도 기본값을 쓸 수 있고, 메서드에서 문자열을 만들어 반환할 수 있어요. 노트 상품을 나타내는 Notebook 클래스예요. 9강에서 배운 기본값을 size에 적어서, 크기를 넣지 않으면 A5가 저장돼요. label 메서드는 2강의 f-string과 천 단위 콤마로 상품 이름표에 쓸 문자열을 만들어 반환해요. 메서드 안에서 바로 출력하지 않고 문자열을 반환하면 화면에 출력할 수도 있고 주문 내역이나 상품 목록에 넣을 수도 있어요. 8강에서 배운 print와 return의 차이와 같아요." + REAL)

o = [sec("x-card")] + head(EB6, "회원 적립: 0점에서 시작해 회원마다 따로 쌓기", K6)
XC = ["class Member:", "    def __init__(self, name):", "        self.name = name", "        self.points = 0", "", "    def add(self):", "        self.points = self.points + 1", "", 'kim = Member("kim")', 'lee = Member("lee")', "kim.add()", "kim.add()", "kim.add()", "lee.add()", "print(kim.name, kim.points)", "print(lee.name, lee.points)"]
T1 = 200
CFS[0] = 28
o += cell({"id": "c-x3", "lines": XC, "n": 3, "out": ["kim 3", "lee 1"]}, 96, T1, 1100, sel="c-x3")
o.append(mk(96, T1, 1100, 3, 1, "mark", 1)); o.append(tag(tx(96, ["        self.points = self.points + 1"]), ly(T1, 3), "처음 값은 0", BL, 1))
o.append(mk(96, T1, 1100, 6, 1, "run", 2)); o.append(tag(tx(96, ["        self.points = self.points + 1"]), ly(T1, 6), "호출한 회원만 +1", GR, 2))
o.append(obj("kim", [("name", '"kim"'), ("points", "3")], 1300, 200, 524, cls="", color=BL, bg=K1BG, rh=68, fs=32, attrs=' data-build-in="rise order 2"' + DELAY(150), vids={"points": ("xc-k", "0")}))
o.append(obj("lee", [("name", '"lee"'), ("points", "1")], 1300, 480, 524, cls="", color=GR, bg="#E6F4EC", rh=68, fs=32, attrs=' data-build-in="rise order 2"' + DELAY(300), vids={"points": ("xc-l", "0")}))
o.append(rb(3, 96, T1, 1100, 10, 3)); o.append(text(3, "xc-k", "3"))
o.append(rb(4, 96, T1, 1100, 13)); o.append(text(4, "xc-l", "1"))
o.append(run_off(5))
o.append(tag(1300, 770, "points는 회원마다 따로 저장돼요", K6, 5, 28, False))
CFS[0] = 30
W("x-card", o, "속성은 객체마다 따로 저장돼서 회원끼리 점수가 섞이지 않아요. 구매할 때마다 1점씩 적립하는 회원 클래스예요. 3파트에서 배운 것처럼 points는 인자로 받지 않고 0에서 시작해요. add 메서드는 호출한 회원의 points에 1을 더해요. kim.add()를 세 번 호출하면 self가 매번 kim이라서 kim의 점수만 3점이 되고, lee는 1점이에요. 15강에서는 이 클래스에 쇼핑몰 이름처럼 모든 회원이 함께 쓰는 값을 추가해요." + REAL)

# ---------- wrap up ----------
o = [sec("trouble")] + head("정리", "막히면 오류의 마지막 줄을 봐요", RED)
TR = [("TypeError: ... missing 1 required positional argument", "객체를 만들 때 인자가 모자라요", "self 뒤 매개변수 수만큼"),
      ("TypeError: ... takes 0 positional arguments but 1 was given", "메서드를 정의할 때 self를 빠뜨렸어요", "def intro(self):"),
      ("TypeError: Product() takes no arguments", "__init__의 이름을 잘못 적었어요", "밑줄 두 개씩"),
      ("AttributeError: 'Product' object has no attribute ...", "속성 이름을 잘못 적었거나 self.를 뺐어요", "self.이름 = 값"),
      ("NameError: name 'price' is not defined", "메서드 안에서 price라고만 적었어요", "self.price"),
      ("<__main__.Product object at 0x...>", "객체를 그대로 print했어요", "a.name, 14강의 __str__"),
      ("TypeError: ... missing 1 required positional argument: 'self'", "a = Product처럼 괄호를 빠뜨렸어요", 'Product("연필", 1000)')]
for i, (q, a_, cmd) in enumerate(TR):
    o.append(f'<div data-build-in="rise order {min(i + 1, 6)}" style="position:absolute;left:96px;top:{206 + i * 104}px;width:1728px;height:104px;display:flex;flex-direction:row;align-items:center;gap:26px;border-bottom:2px solid {LINE}">'
             + '<div style="flex:1;display:flex;flex-direction:column;gap:4px">' + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{RED};white-space:nowrap", e(q)) + p(f"font-size:26px;color:{INK}", e(a_)) + '</div>'
             + p(f"width:460px;flex:none;{'font-family:' + MONO + ';' if cmd.isascii() or '(' in cmd else ''}font-size:28px;font-weight:700;color:{GR};white-space:pre", f'<span style="font-family:{SANS}">✓</span> ' + e(cmd)) + '</div>')
o.append(caption2("헷갈리면 self 자리에 객체 이름 a를 넣어 읽어 보세요.", 960))
W("trouble", o, "막히면 오류의 마지막 줄을 읽고 이 표에서 찾아요. 1번부터 3번은 인자 수나 메서드 이름이 맞지 않을 때 나는 TypeError예요. 인자를 하나 더 넣으면 takes 3 positional arguments but 4 were given이 나와요. 3과 4는 self까지 센 수예요. 4번은 속성 이름을 잘못 적었거나 __init__에서 self.를 뺐을 때 나요. 클래스에 메서드를 추가한 뒤 그 전에 만든 객체를 써도 같은 오류가 나요. 클래스를 고쳤으면 객체도 다시 만들어요. 5번은 메서드 안에서 self.를 빼고 price라고만 적었을 때 나요. __init__의 매개변수 price는 __init__이 끝나면 사라져서 다른 메서드에서는 쓸 수 없어요. 6번은 오류가 아니고 14강에서 출력 모양을 바꿔요. 7번처럼 괄호 없이 a = Product라고 적으면 객체가 아닌 클래스가 a에 저장돼요. 그래서 a.intro()를 호출하면 self에 넣을 객체가 없다는 오류가 나요. self가 헷갈리면 self 자리에 a를 넣어 a.name = 연필처럼 읽어 보세요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
CH = [("class Product:", "클래스 정의하기", MD), ('Product("연필", 1000)', "객체 만들기", BR), ("def __init__(self, ...):", "객체를 만들 때 자동으로 호출", K3), ("self.name = name", "객체에 속성 저장하기", K3),
      ("self", "만들고 있는 객체, 메서드를 호출한 객체", BR), ("def intro(self):", "메서드 정의하기", K4), ("a.intro()", "Product.intro(a)와 같아요", K4), ("a.name", "속성 꺼내기", K2)]
for i, (k, d, c) in enumerate(CH):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    o.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:130px;display:flex;flex-direction:column;justify-content:center;gap:6px;border-bottom:2px solid {LINE}">'
             + p(f"font-family:{MONO};font-size:38px;font-weight:700;color:{c};white-space:pre", e(k)) + p(f"font-size:30px;color:{SUB}", e(d)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:850px;width:1728px;font-size:34px;font-weight:700;line-height:1.5;color:{INK}", "객체에 저장할 값은 self.이름 = 값으로 적고, 메서드의 첫 매개변수로 self를 적어요.<br>" + f'<span style="color:{GRAY}">다음: 14강에서 __str__, __repr__로 객체의 출력 모양을 정해요.</span>'))
W("cheatsheet", o, "클래스로 필요한 값과 기능을 정하고, 클래스 이름 뒤에 괄호와 인자를 적어 객체를 만들어요. 객체를 만들면 __init__이 자동으로 호출되고, self.이름 = 값으로 객체에 속성을 저장해요. self는 __init__에서는 새로 만들고 있는 객체이고, 메서드에서는 그 메서드를 호출한 객체예요. 14강에서는 객체를 print했을 때 이름과 가격이 보이도록 출력 모양을 정해요.")

# ---------- toc: number, icon and title only ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts_ = [("Lightbulb", K1, "왜 필요한가", "c-why", "c-type"), ("Archive", K2, "가장 작은 클래스", "m-empty", "m-tedious"), ("Code", K3, "self와 __init__", "s-func", "s-start"),
          ("Settings", K4, "메서드", "f-method", "f-compare"), ("Warning", K5, "오류와 함정", "t-missing", "t-print"), ("Star", K6, "실습", "x-order", "x-card")]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b) in enumerate(parts_):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    t.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:44px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{page[a]}–{page[b]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page["ready"]}쪽은 노트북 준비, {page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때와 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("__init__과 self를 배우는 3파트의 비중이 가장 커요. 1파트에서는 상품을 딕셔너리로 저장했을 때의 문제를 보고 클래스와 객체의 관계를 그림으로 확인해요. 2파트에서는 빈 클래스를 만들고 속성을 하나씩 추가해요. 3파트에서는 8강의 함수를 조금씩 바꿔 __init__으로 만들어요. 4파트는 메서드, 5파트는 자주 나는 오류, 6파트는 상품 주문과 회원 적립 실습이에요. 파트마다 새 커널에서 위에서부터 차례로 실행해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "lists": "css", "title": "클래스와 객체", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}}, "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
