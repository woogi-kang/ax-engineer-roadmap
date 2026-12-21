"""Generates every slide of the 번외 deck "React는 내부에서 무엇을 하는가" and slides/deck.json.

A concept deck in the manner of a good technical blog post or the official docs: pictures, time lines and comparison
tables carry it, code is the smallest that shows the idea. No cafe-app walkthrough. Topics: render and commit, the
element tree ("virtual DOM") and reconciliation, why key matters, state as a snapshot and batching, why hooks rely on
call order, an effect as synchronising with the outside.

Every console line, error and screen in the deck is real: tools/demo/ holds eleven minimal components (React 19.3.1,
Vite 8.4.2, Node 22.23.5 in this container, the class uses 26) run in Playwright Chromium by tools/demo/cap.cjs, which
wrote tools/out/res.json (console messages with %s filled in, MutationObserver records, input values) and the
screenshots in tools/out/shots. StrictMode is off in those runs except the two marked strict, so each render prints one
line. The element object is what Node printed for tools/demo/price.jsx (production build of react/jsx-runtime,
tools/out/price.txt). Linter lines are oxlint 1.97.0 with --react-plugin (tools/out/oxlint.txt).

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md and references read again for this deck):
1. one focal object per slide (a picture, a time line or a table); code and console are satellites
2. terms are labelled on the object with leader tags
3. say it once: the notes explain, the slide keeps one line
4. one color per role on every slide: render blue, commit green, compare orange, state purple, effect teal,
   key magenta, error red
5. a comparison changes one thing
6. time is drawn on an axis; things that change move or are marked, never swapped silently
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SHOTS = os.path.join(HERE, "out", "shots")
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#087EA4"
RND, CMT, CMP, STC, FX, KEY, ERR = BL, GR, OR, PUR, TEAL, MAG, RED
REAL = " Console 줄과 오류는 tools/demo의 작은 컴포넌트를 React 19.3.1 개발 서버에 띄우고 실제 Chromium에서 눌러서 받은 그대로예요. StrictMode는 끄고 찍었어요."
ST = {}

exec(open(os.path.join(HERE, "base.py")).read())


def logs(key, k, keep=None):
    """Console rows of step k of a run: (kind, text, source, count). Vite's and React's banners are left out."""
    rows = []
    for c in RES[key]["steps"][k]["logs"]:
        t = c.get("fmt", c["text"])
        if c["type"] in ("debug", "info") or "DevTools" in t:
            continue
        if c["type"] == "warning":
            continue
        if c["type"] == "pageerror":
            row = ["error", "Uncaught Error: " + t.split("\n")[0], "", 1]
        elif c["type"] == "error":
            row = ["error", t.split("\n")[0], "", 1]
        else:
            row = ["info", t.rstrip(), "", 1]
        if rows and rows[-1][:3] == row[:3]:
            rows[-1][3] += 1
        else:
            rows.append(row)
    return rows


def raw(key, k, i):
    return [c for c in RES[key]["steps"][k]["logs"] if c["type"] not in ("debug", "info")][i].get("fmt")


def console2(x, y, w, rows, fs=21, rowh=None, attrs="", tid=None, title_tabs=True, hl=None, row_attrs=None):
    """Chrome's Console tab, light. rows: (kind, text, source, count). hl: {row index: color} draws a tinted band."""
    rh = rowh or int(fs * 1.45 + 20)
    out = []
    for k, (kind, text, src, n) in enumerate(rows):
        bg, col, bd = ("#FCEBEB", "#C5221F", "#F5C6C6") if kind == "error" else ("#FFFFFF", "#1F1F1F", "#E8EAED")
        if hl and k in hl:
            c_ = hl[k].lstrip("#")
            bg = f"rgba({int(c_[0:2], 16)},{int(c_[2:4], 16)},{int(c_[4:6], 16)},0.14)"
        ic = ('<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:16px;font-weight:900;line-height:22px;text-align:center;margin-right:12px;flex:none">✕</span>' if kind == "error" else "")
        badge = (f'<span style="flex:none;min-width:{fs + 6}px;height:{fs + 4}px;box-sizing:border-box;padding:0 8px;margin-right:12px;border-radius:{fs}px;background:#5F6368;color:#FFFFFF;font-family:{SANS};font-size:{fs - 5}px;font-weight:700;line-height:{fs + 4}px;text-align:center">{n}</span>' if n > 1 else "")
        ra = (row_attrs or {}).get(k, "")
        out.append(f'<div{ra} style="height:{rh}px;box-sizing:border-box;display:flex;flex-direction:row;align-items:center;padding:0 18px;background:{bg};border-bottom:1px solid {bd}">{ic}{badge}'
                   + p(f"flex:1;font-family:{MONO};font-size:{fs}px;color:{col};white-space:nowrap;overflow:hidden;text-overflow:ellipsis", e(text))
                   + (p(f"flex:none;margin-left:16px;font-family:{SANS};font-size:{fs - 4}px;color:#5F6368;text-decoration:underline", e(src)) if src else "") + '</div>')
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Console' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Console' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Sources"))
    idt = f' id="{tid}"' if tid else ""
    h = 48 + rh * len(rows)
    return h, (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
               f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>' + "".join(out) + '</div>')


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, mono=True, subfs=22):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:{subfs}px;color:{subc or SUB};white-space:nowrap;text-align:center;line-height:1.35", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, attrs="", border=LINE, bg="#FFFFFF", pad="22px 28px"):
    return (f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;box-sizing:border-box;padding:{pad};border-radius:16px;background:{bg};border:2px solid {border}">'
            + inner + '</div>')


def caption(y, text, order=None, color=None, x=96, w=1728, size=30):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;font-weight:700;line-height:1.45;color:{color or INK}", text, fade(order) if order else "")


def mono_block(x, y, w, lines, fs=24, attrs="", lh=1.55, bg="#FFFFFF", border=LINE, pad=22, color=None):
    """A light code card (TSX colors)."""
    body = light("\n".join(lines)) if not color else "<br>".join(e(l).replace(" ", "&#160;") for l in lines)
    h = int(2 * pad + len(lines) * fs * lh)
    return h, (f'<div{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h}px;box-sizing:border-box;padding:{pad}px {pad + 6}px;border-radius:14px;background:{bg};border:2px solid {border}">'
               + p(f"font-family:{MONO};font-size:{fs}px;line-height:{fs * lh:.0f}px;white-space:pre;color:{color or INK}", body) + '</div>')




exec(open(os.path.join(HERE, "slides.py")).read())
