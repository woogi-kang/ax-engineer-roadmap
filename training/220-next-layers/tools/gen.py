"""Generates every slide of the deck "화면, 규칙, 저장 나누기" (풀스택 코드 구조 2강) and slides/deck.json.

Story: the 10-cup limit goes into the cart's Server Action only, and POST /api/orders still takes 99 cups. Part 1: two copies of the
check, and why the sold-out rule never split. Part 2: what a door is in Next.js, the three boxes (doors, rules, storage) and
rules/order.ts. Part 3: rules run without Next.js (node --test), two settings, the ESLint fence. Part 4: only data/menus.ts moves to
the cafe API of lesson 1, types from /openapi.json, the half-moved storage, two apps with different words. Part 5: which app owns the
rule, what it costs, what to leave alone, what others call it.

Every terminal line and number is real: tools/demo.py ran it and saved tools/out/res.json. Nothing was clicked in a browser: the
cart's result is what its Server Action answered to the request the page sends (tools/action.sh).

Colors, the same in all four lessons of this course: doors blue, rules green, storage brown, cost orange, error red.
Usage: python3 tools/gen.py slides
"""
import json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SC, CODE, FACTS, V = RES["scenes"], RES["code"], RES["facts"], RES["versions"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
RC = "#3F5873"
ENT, RUL, STO, ERR, COST = BL, GR, "#8C5A2B", RED, OR
REAL = f" 출력은 Next.js {V['next']}, Node.js {V['node'][1:]}, zod {V['zod']}으로 Linux에서 실제로 돌린 결과예요."
CART = " 장바구니 쪽 결과는 브라우저가 Server Action에 보내는 것과 같은 요청을 보내 받은 값이에요."
FOLD = " 코드의 ⋯ 줄은 접어 둔 자리이고, 줄 번호는 실제 파일의 번호예요."

exec(open(os.path.join(HERE, "base.py")).read())


def tw(s, fs):
    """Rendered width of a JetBrains Mono string: ASCII 0.6 em, Hangul (Noto Sans KR) 0.92 em."""
    return sum(fs * (0.92 if '가' <= ch <= '힣' else 0.6) for ch in s)


def b(t, c=INK):
    return f'<b style="color:{c}">{e(t)}</b>'


def m(t, c=INK):
    return f'<span style="font-family:{MONO};font-weight:700;color:{c}">{e(t)}</span>'


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def bar(x, y, w, text, color, order=None, size=28, attrs=""):
    """A plain sentence with a colored bar on its left."""
    at = (rise(order) if order else "") + attrs
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding-left:24px;border-left:6px solid {color}">'
            + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, dash=False, sfs=22, mono=False, tc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px {"dashed" if dash else "solid"} {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO if mono else SANS};font-size:{fs}px;font-weight:{700 if mono else 900};color:{tc or color};white-space:nowrap;text-align:center", title))
    if sub:
        s += p(f"font-family:{SANS};font-size:{sfs}px;line-height:1.4;color:{subc or SUB};white-space:nowrap;text-align:center", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=False, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def table(x, y, w, cols, rows, fs=26, rowh=72, attrs="", colors=None, mono_cols=(), rattrs=None):
    """A plain table: cols = [(title, width)], rows = cell lists. colors[(r, c)] colors one cell, rattrs[r] adds a build to a row."""
    colors, rattrs = colors or {}, rattrs or {}
    hd = "".join(p(f"width:{cw}px;flex:none;font-size:{fs - 2}px;font-weight:700;color:{SUB}", e(t)) for t, cw in cols)
    out = [f'<div style="height:{rowh - 12}px;display:flex;flex-direction:row;align-items:center">{hd}</div>']
    for r, row in enumerate(rows):
        cells = ""
        for c, (cell, (t, cw)) in enumerate(zip(row, cols)):
            col = colors.get((r, c), INK)
            cells += p(f"width:{cw}px;flex:none;padding-right:20px;box-sizing:border-box;font-family:{MONO if c in mono_cols else SANS};font-size:{fs}px;line-height:1.4;color:{col};font-weight:{700 if (r, c) in colors else 400};word-break:keep-all", cell)
        out.append(f'<div{rattrs.get(r, "")} style="min-height:{rowh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">{cells}</div>')
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


class T:
    """A terminal. rows: (kind, text), kinds of TERM_COL. Long lines wrap at the right edge the way a terminal does."""
    def __init__(self, x, y, w, rows, fs=24, title="터미널", attrs="", tid=None, min_fs=18, nowrap=False):
        while fs > min_fs and max(tw(("$ " if k == "cmd" else "") + t, fs) for k, t in rows) > w - 52:
            fs -= 1
        out = []
        for k, t in rows:
            pre, cur, first = (tw("$ ", fs) if k == "cmd" else 0), "", True
            for ch in t:
                if tw(cur + ch, fs) + (pre if first else 0) > w - 52:
                    if nowrap:
                        cur = cur[:-1] + "…"; break
                    out.append((k if first else ("wcmd" if k in ("cmd", "wcmd") else k), cur)); cur, first = "", False
                cur += ch
            out.append((k if first else ("wcmd" if k == "cmd" else k), cur))
        self.x, self.y, self.w, self.fs, self.rows = x, y, w, fs, out
        TERM_COL["wcmd"] = "#FFFFFF"
        self.body, self.h, self.cy = term(x, y, w, out, fs, title, attrs, tid)

    def html(self):
        return self.body

    def find(self, s, nth=0):
        return [i for i, (k, t) in enumerate(self.rows) if s in t][nth]

    def word(self, i, w):
        k, t = self.rows[i]
        return self.x + 24 + (tw("$ ", self.fs) if k == "cmd" else 0) + tw(t[:t.index(w)], self.fs), self.cy(i), tw(w, self.fs)

    def box(self, order, i, w, color=RED, pad=6):
        x, cy, ww = self.word(i, w)
        h = self.fs * 1.5
        return box(order, x - pad, cy - h / 2 + 2, ww + 2 * pad, h - 4, color, 4, 8)

    def under(self, order, i, w, color=OR):
        x, cy, ww = self.word(i, w)
        return underline(order, x, x + ww, cy + self.fs * 0.72, color, 5)

    def lsp(self, order, i, n=1, barc=None):
        lh = self.fs * 1.5
        return lspot(order, self.x, self.y + 52, self.w, self.h - 52, self.cy(i) - lh / 2, n * lh, TERM_BG, barc or RC)


def F(f, which="end"):
    return CODE[f"{which}/{f}"].rstrip("\n").split("\n")


def ed(f, spec, left, top, w, fs=24, which="end", src=None, **kw):
    """An editor showing ranges (a, b) of file f, None for a fold row."""
    src = src or F(f, which)
    lines, nums = [], []
    for r in spec:
        if r is None:
            lines.append(""); nums.append(None)
        else:
            for n in range(r[0], r[1] + 1):
                lines.append(src[n - 1]); nums.append(n)
    kw.setdefault("min_fs", 16)
    d = Ed(left, top, w, lines, fname=f.split("/")[-1], fs=fs, nums=nums, path="next-layers › " + " › ".join(f.split("/")), **kw)
    d.row = lambda n: d.nums.index(n)
    return d


def at(src, needle, nth=0):
    """1-based number of the line holding needle."""
    return [k + 1 for k, l in enumerate(src) if needle in l][nth]


def out_of(scene, i=0):
    return SC[scene][i]["out"].split("\n")


def rows(scene, i=0, kinds=None, cmd=True, pick=None):
    r = SC[scene][i]
    ls = [l for l in r["out"].split("\n")]
    if pick:
        ls = pick(ls)
    k = kinds or (lambda l: "err" if re.search(r"error|Error|✖|^HTTP [45]|\"error\"", l) else "ok" if re.match(r"✔|HTTP 2|✓", l) else "out")
    return ([("cmd", r["cmd"])] if cmd else []) + [(k(l), l) for l in ls]


def action(scene, i=0):
    """What the cart's Server Action answered, as text (the RSC line 1:)."""
    return next(l[2:] for l in out_of(scene, i) if l.startswith("1:{"))


def cart_card(x, y, w, scene, title, order=None, fs=26, color=ENT):
    """The cart's answer as a light card: the sentence the guest reads, large, and the value under it."""
    v = json.loads(action(scene))
    msg = (v.get("errors") or {}).get("items", [None])[0] or v["message"]
    at_ = rise(order) if order else ""
    return (f'<div{at_} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {color};padding:26px 32px;display:flex;flex-direction:column;gap:14px">'
            + p(f"font-size:{fs - 2}px;font-weight:700;color:{color}", title)
            + p(f"font-size:{fs + 10}px;font-weight:900;line-height:1.35;color:{ERR};word-break:keep-all", e(msg))
            + p(f"font-family:{MONO};font-size:{fs - 6}px;line-height:1.5;color:{SUB};word-break:break-all", e(action(scene))) + '</div>')


PN = ["규칙이 두 벌일 때", "세 칸으로 나누기", "규칙만 따로 시험하기", "저장만 바꾸기", "언제 나누나요"]
P1, P2, P3, P4, P5 = (f"{k + 1} · {n}" for k, n in enumerate(PN))
PW = "정리"

exec(open(os.path.join(HERE, "slides1.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
