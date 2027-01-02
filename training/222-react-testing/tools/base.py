"""Pieces the four testing lessons (222~225) share on top of ../../tools/llmdeck.py:
TypeScript/JSX colors for the code card, screenshots, a side note with a colored bar, and rows picked from tools/out."""

import base64
import io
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
    """One TypeScript or TSX line to colored HTML."""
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


LANG["tsx"] = ("TSX", "#3E9FD6", ts_line)
LANG["ts"] = ("TS", "#3E9FD6", ts_line)


_Code = llmdeck.Code


def Code(x, y, w, code, title="", lang="tsx", fs=26, *a, **k):  # noqa: F811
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
        warn("sides", f"notes end at {y - gap:.0f}px")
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


def shot(here, name, x, y, w, crop=None, attrs="", url=None, tid=None):
    """A real screenshot (tools/out/<name>.png) on the slide, as WebP. crop = (left, top, right, bottom) in the file's pixels.
    url draws a small browser bar on top. Returns (html, height)."""
    from PIL import Image
    im = Image.open(os.path.join(here, "out", name + ".png")).convert("RGB")
    if crop:
        im = im.crop(crop)
    h = round(w * im.height / im.width)
    if im.width > w * 1.6:
        im = im.resize((round(w * 1.6), round(h * 1.6)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=88, method=6)
    data = base64.b64encode(b.getvalue()).decode()
    bar_h = 48 if url else 0
    idt = f' id="{tid}"' if tid else ""
    top = (f'<div style="height:48px;background:#E3E5EA;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0 18px">'
           + "".join(f'<div style="width:13px;height:13px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
           + p(f"margin-left:12px;flex:1;height:30px;padding:0 16px;border-radius:15px;background:#FFFFFF;font-size:18px;line-height:30px;color:{SUB};white-space:nowrap", e(url)) + '</div>') if url else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h + bar_h}px;box-sizing:border-box;border-radius:14px;overflow:hidden;'
            f'box-shadow:0 0 0 2px {LINE},0 10px 30px rgba(29,35,48,.10)">{top}<img alt="" src="data:image/webp;base64,{data}" style="display:block;width:{w:.0f}px;height:{h}px"></div>'), h + bar_h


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
