"""Pieces of this lesson on top of ../../tools/clouddeck.py: one-line text, side notes, filled boxes, code read from start/ and project/,
rows picked from tools/out. Most of them are the helpers of ../../231-fastapi-request-rules/tools/base.py."""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import clouddeck  # noqa: E402
from clouddeck import *  # noqa: E402,F403
from llmdeck import _sp  # noqa: E402

_Code = clouddeck.Code


def nginx_line(l):
    out = []
    for t in re.findall(r"'[^']*'|\$\w+|[{};]|[^\s{};]+|\s+", l):
        out.append(_sp("str" if t[0] == "'" else "var" if t[0] == "$" else "num" if re.match(r"\d+%$", t) else "punc" if t in "{};" else "text", t))
    return "".join(out) or "&#160;"


LANG["nginx"] = ("NGINX", "#5FB760", nginx_line)
LANG["pgsql"] = ("SQL", "#E38C00", LANG["sql"][2])


def Code(x, y, w, code, title="", lang="py", fs=26, *a, **k):  # noqa: F811
    """clouddeck.Code at the nearest multiple of 5 that fits the card: at those sizes the marks stay on their letters."""
    widest = max(tw(l, 100) for l in code.rstrip("\n").split("\n")) / 100
    fs = 5 * round(fs / 5)
    while fs > 20 and widest * fs > w - 60:
        fs -= 5
    return _Code(x, y, w, code, title, lang, fs, *a, **k)


_Term = clouddeck.Term


def Term(x, y, w, rows, fs=30, *a, **k):  # noqa: F811
    """clouddeck.Term at the nearest multiple of 5 at which no row wraps."""
    fs = 5 * round(fs / 5)
    while fs > 20 and fit_fs(rows, w, fs, 20) < fs:
        fs -= 5
    return _Term(x, y, w, rows, fs, *a, **k)


def T(x, y, text, size=30, color=INK, w=None, align="left", weight=700, mono=False, attrs="", lh=1.4):
    """One text whose top is y. w=None keeps it on one line. text may hold HTML."""
    ws = f"width:{w}px;word-break:keep-all;text-align:{align};" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:{weight};"
             f"line-height:{lh};color:{color}", text, attrs)


def side(x, y, w, head, body, color, order=None, size=28):
    """A note beside the focal object: a thin colored bar, a colored head and a sentence. Returns (html, height)."""
    n = max(1, math.ceil(sw(re.sub(r"<[^>]+>", "", body), size - 2) / (w - 40))) if body else 0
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


def line(x, y, w):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:2px;background:{LINE}"></div>'


def under(y, rows, rowh, gap=34):
    """y of a caption under table(…) whose top is y."""
    return y + table_h(rows, rowh) + gap


def out_lines(name):
    return read_out(HERE, name).split("\n")


def pick(name, *spec):
    """Rows of a terminal taken from a saved output. Each spec is (kind, needle) for the next line that holds needle, or "…" for a cut.
    A line is never edited; the "$ " of a command is drawn by the terminal."""
    ls, rows, at = out_lines(name), [], 0
    for s in spec:
        if s == "…":
            rows.append(("dim", "…"))
            continue
        i = next((i for i in range(at, len(ls)) if s[1] in ls[i]), None)
        if i is None:
            raise ValueError(f"'{s[1]}' not in {name}.txt after line {at}")
        rows.append((s[0], ls[i].removeprefix("$ ").rstrip()))
        at = i + 1
    return rows


def rows_all(name):
    return [("cmd", l[2:]) if l.startswith("$ ") else ("out", l) for l in out_lines(name)]


def S(path, start=None, n=None):
    """Real code from start/ or project/: the whole file, or n lines from the one that holds start."""
    with open(os.path.join(HERE, "..", path), encoding="utf-8") as f:
        ls = f.read().rstrip("\n").split("\n")
    if start is not None:
        i = next(k for k, l in enumerate(ls) if start in l)
        ls = ls[i:i + n] if n else ls[i:]
    return "\n".join(ls)
