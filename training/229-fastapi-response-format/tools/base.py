"""Pieces FastAPI 28~31강 use on top of ../../tools/llmdeck.py (the helpers of ../../227-fastapi-status-codes/tools/base.py):
JavaScript colors for the code card, a side note with a colored bar, rows picked from tools/out, code read from start/ and project/."""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import llmdeck  # noqa: E402
from llmdeck import *  # noqa: E402,F403
from llmdeck import _sp  # noqa: E402

TS_CTL = {"import", "from", "export", "default", "return", "if", "else", "for", "of", "in", "try", "catch", "finally", "throw", "await", "async", "break"}
TS_KW = {"const", "let", "function", "new", "type", "true", "false", "null", "undefined", "typeof", "as"}
TSRE = re.compile(r'//.*$|/\*.*?\*/|`(?:[^`\\]|\\.)*`|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|(?<=\()/(?:[^/\\]|\\.)+/|</?[A-Za-z][\w.]*|=>|\d[\d_]*(?:\.\d+)?|[A-Za-z_$][\w$]*|\S| +')


def ts_line(line):
    """One JavaScript line to colored HTML."""
    out, last = [], None
    toks = TSRE.findall(line)
    for i, t in enumerate(toks):
        nxt = next((u for u in toks[i + 1:] if u.strip()), "")
        if t.startswith("//") or t.startswith("/*"):
            out.append(_sp("com", t))
        elif t[0] in "\"'`":
            out.append(_sp("str", t))
        elif len(t) > 2 and t[0] == "/" and t[-1] == "/":
            out.append(_sp("#D16969", t))
        elif re.match(r"</?[A-Za-z]", t):
            k = 2 if t.startswith("</") else 1
            out.append(_sp("#808080", t[:k]) + _sp("cls" if t[k].isupper() else "kw", t[k:]))
        elif t == "=>":
            out.append(_sp("kw", t))
        elif t[0].isdigit():
            out.append(_sp("num", t))
        elif re.match(r"[A-Za-z_$]", t):
            if last != "." and t in TS_CTL:
                out.append(_sp("ctl", t))
            elif last != "." and t in TS_KW:
                out.append(_sp("kw", t))
            elif nxt == "(" or last == "function":
                out.append(_sp("fn", t))
            elif t[:1].isupper():
                out.append(_sp("cls", t))
            else:
                out.append(_sp("var", t))
        else:
            out.append(_sp("punc", t))
        if t.strip():
            last = t
    return "".join(out) or "&#160;"


LANG["js"] = ("HTML", "#E37933", ts_line)


_Code = llmdeck.Code


def Code(x, y, w, code, title="", lang="py", fs=26, *a, **k):  # noqa: F811
    """llmdeck.Code at the largest font size (<= fs) that fits the card, never under 21px."""
    widest = max(tw(l, 100) for l in code.rstrip("\n").split("\n")) / 100
    while fs > 21 and widest * fs > w - 60:
        fs -= 0.5
    return _Code(x, y, w, code, title, lang, fs, *a, **k)


def T(x, y, text, size=30, color=INK, w=None, align="left", weight=700, mono=False, attrs="", lh=1.4):
    """One text whose top is y. w=None keeps it on one line. text may hold HTML."""
    ws = f"width:{w}px;word-break:keep-all;text-align:{align};" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:{weight};"
             f"line-height:{lh};color:{color}", text, attrs)


def side(x, y, w, head, body, color, order=None, size=28, lines=None):
    """A note beside the focal object: a thin colored bar, a colored head and a sentence. Returns (html, height)."""
    n = lines or (max(1, math.ceil(sw(re.sub(r"<[^>]+>", "", body), size - 2) / (w - 40))) if body else 0)
    h = round((size * 1.45 if head else 0) + n * (size - 2) * 1.45 + 6)
    inner = (p(f"font-size:{size}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap", head) if head else "") + \
            (p(f"font-size:{size - 2}px;line-height:1.45;color:{INK};word-break:keep-all", body) if body else "")
    return (f'<div{rise(order)} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;min-height:{h}px;box-sizing:border-box;padding-left:26px;'
            f'border-left:6px solid {color}">{inner}</div>'), h


def sides(x, y, w, items, gap=34, size=28):
    """A column of side notes: (head, body, color, order)."""
    out = []
    for head, body, color, order in items:
        s, h = side(x, y, w, head, body, color, order, size)
        out.append(s)
        y += h + gap
    if y - gap > 1050:
        warn(items[0][0], f"notes end at {y - gap:.0f}px")
    return "".join(out)


def plate(x, y, w, h, bg, border=None, r=12, attrs="", inner="", bw=3, dash=False):
    """A filled box; inner is centered."""
    bd = f"border:{bw}px {'dashed' if dash else 'solid'} {border};" if border else ""
    return (f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border-radius:{r}px;'
            f'background:{bg};{bd}display:flex;flex-direction:column;align-items:center;justify-content:center">{inner}</div>')


def cell(text, size, color, mono=False):
    return p(f"font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.35;color:{color};white-space:nowrap;text-align:center", text)


def code_(text, color=INK):
    """Inline code inside a sentence."""
    return f'<span style="font-family:{MONO};font-weight:700;color:{color}">{e(text)}</span>'


def out_lines(here, name):
    return read_out(here, name).split("\n")


def pick(here, name, *spec):
    """Rows of a terminal taken from a saved output. Each spec is (kind, needle) for the first line that holds needle, "" for a
    blank line or ("dim", "…") for a cut. A line is never edited, only trimmed at the right."""
    ls = out_lines(here, name)
    rows, at = [], 0
    for s in spec:
        if s == "":
            rows.append(("out", ""))
        elif s[1] == "…":
            rows.append(("dim", "…"))
        else:
            i = next((i for i in range(at, len(ls)) if s[1] in ls[i]), None)
            if i is None:
                raise ValueError(f"'{s[1]}' not in {name}.txt after line {at}")
            rows.append((s[0], ls[i].rstrip()))
            at = i + 1
    return rows


HUE = {"2": GR, "3": PUR, "4": OR, "5": RED}


def num(x, y, n, size=42, attrs="", w=None):
    """A status code: a filled badge in its color (2xx green, 4xx orange, 5xx red)."""
    return plate(x, y, w or round(size * 2.6), round(size * 1.6), HUE[str(n)[0]], None, 12, attrs, cell(str(n), size, "#FFFFFF", True))


def src(here, path, start=None, n=None, dedent=0):
    """Real code from start/ or project/: the whole file, or n lines from the one that holds start."""
    with open(os.path.join(here, "..", path), encoding="utf-8") as f:
        ls = f.read().rstrip("\n").split("\n")
    if start is not None:
        i = next((k for k, l in enumerate(ls) if start in l), None)
        if i is None:
            raise ValueError(f"'{start}' not in {path}")
        ls = ls[i:i + n] if n else ls[i:]
    return "\n".join(l[dedent:] for l in ls)


def cells(x, y, items, w=300, h=96, gap=14, size=28, attrs=""):
    """The fields of one record side by side: (name, value, color, kind). kind "on" is filled, "off" is dashed (not there), None is plain."""
    o = []
    for k, (name, value, color, kind) in enumerate(items):
        xx = x + k * (w + gap)
        bg = color if kind == "on" else "#FFFFFF"
        o.append(plate(xx, y, w, h, bg, color if kind else "#C9CCD3", 12, attrs, cell(e(name), size - 6, "#FFFFFF" if kind == "on" else SUB, True)
                       + cell(e(value), size, "#FFFFFF" if kind == "on" else (color if kind == "off" else INK), True), 4 if kind else 3, kind == "off"))
    return "".join(o)


def line(x, y, w):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:2px;background:{LINE}"></div>'
