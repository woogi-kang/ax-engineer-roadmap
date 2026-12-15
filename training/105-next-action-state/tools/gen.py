"""Generates every slide of the deck "Next.js 12: useActionState로 결과와 오류 보여 주기" (105) and slides/deck.json.

Story: 104's /admin form adds a menu, then says nothing: the button gives no answer and the only sign is a new row at
the bottom of the list. Worse, curl posts an empty name, -500 and abc past the browser's required, and they are saved.
Part 2 changes the action to (prevState, formData) and returns { message }, moves the form into a 'use client' MenuForm
with useActionState and shows the message under the button. Part 3 reads the three values, initialState and its type,
prevState in the log and the hidden fields that carry the state when no JS runs. Part 4 puts Zod in: the schema, trim
and min, coerce, int and positive, safeParse and z.flattenError(...).fieldErrors drawn under each input. Part 5 blocks
the button while the action runs (useFormStatus in SubmitButton, a child of the form). Part 6 compares 104 and 105.
Part 7: the old action shape (TS2769, formData.get is not a function), a missing 'use client', z.number() and Zod 3
examples, inputs emptied by React 19, useFormStatus in the same component. Part 8: four bad values, part 1's curl
blocked now, a name with spaces saved trimmed.

Every terminal line is what the command printed (tools/out/res.json from tools/demo.js on a create-next-app 16.5.1
project: Next.js 16.5.1, React 19.3.1, Zod 4.6.7, TypeScript 5.9.3, Node.js 26.14.0). npm install zod, the Zod 3 tsc
message and the tsc run on useFormStatus from "react" come from the README's earlier run (captures in the notes).
Browser pictures are real Chromium screenshots of that project under `npm run dev` (port 3105, shown as 3000).

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references craft, framing, annotations,
motion, teaching, verify, review, as summed up in tools/DESIGN.md):
1. one focal object per slide (the code, the screen, the terminal or the diagram); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: the browser and MenuForm blue, the server action orange, the state purple,
   Zod teal, errors red, a saved menu green, curl slate
5. a comparison changes one thing (104 and 105, with and without defaultValue, the button inside and outside)
6. motion has a cause: a POST travels to the server and the state comes back, a state box changes its value
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax and new tools get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import *
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = json.load(open(os.path.join(HERE, "out", "res.json")))
SHOTS = os.path.join(HERE, "out", "shots")
SP = RES["steps"]
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
FC, AC, STC, ZC, ERRC, OKC, CC = BL, OR, PUR, TEAL, RED, GR, SLATE   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 줄은 그 명령이 Node.js 26.14.0에서 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요."
PORTN = " 실제로는 포트 3105에서 실행했고, 주소는 수강생 기본값인 3000으로 적었어요."
TSC = " 빨간 물결선 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 편집기 모양은 VS Code를 따라 그린 그림이에요."
CLIP = " 긴 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def S(c, t):
    return f'<span style="color:{SY[c]}">{e(t)}</span>'


def code_card(x, y, w, lines, fs=30, attrs="", title="page.tsx", lang="TSX", path=None):
    """A dark editor box whose lines are given as HTML (for code morphs). Returns (html, height, line center)."""
    lh = fs * 1.55
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:36px;font-family:{MONO};font-size:{fs}px;white-space:pre;color:{SY["punc"]}"><span style="white-space:pre">{l or "&#160;"}</span></div>' for l in lines)
    tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
           f'<div style="height:{ED_TABH - 8}px;min-width:280px;box-sizing:border-box;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
           + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:#3E9FD6", lang) + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(title)) + '</div>'
           + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(path or "")) + '</div>')
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def shot_img(x, y, w, shot, crop, attrs="", shadow=True):
    """A cut of a screenshot (crop in screenshot px, the shots are 2x). Returns (html, height)."""
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    sh = "box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12);" if shadow else ""
    return f'<img{attrs} src="{img_uri(os.path.join(SHOTS, shot + ".png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;{sh}">', h


def nconsole(x, y, w, rows, fs=21, attrs=""):
    """Chrome's Console with Next's gray 'Server' badge for lines that came from the server. rows: (kind, text, src),
    kind 'error' | 'info' | 'server'."""
    out = []
    for kind, text, src in rows:
        bg, col, bd = ("#FCEBEB", "#C5221F", "#F5C6C6") if kind == "error" else ("#FFFFFF", "#1F1F1F", "#E8EAED")
        ic = '<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#D93025;color:#FFFFFF;font-size:16px;font-weight:900;line-height:22px;text-align:center;margin-right:12px;flex:none">✕</span>' if kind == "error" else ""
        bdg = (f'<span style="display:inline-block;padding:0 8px;margin-right:12px;border-radius:3px;background:#E6E6E6;font-family:{SANS};font-size:{fs - 4}px;line-height:{fs * 1.3:.0f}px;color:#000000;flex:none">Server</span>') if kind == "server" else ""
        out.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start;padding:10px 18px;background:{bg};border-bottom:1px solid {bd}">{ic}{bdg}'
                   + p(f"flex:1;font-family:{MONO};font-size:{fs}px;line-height:1.45;color:{col};word-break:break-word", e(text))
                   + (p(f"flex:none;margin-left:16px;font-family:{SANS};font-size:{fs - 3}px;color:#5F6368;text-decoration:underline", e(src)) if src else "") + '</div>')
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Console' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Console' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Network"))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>' + "".join(out) + '</div>')


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs=""):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:24px 30px;border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'



def out_rows(text, cmd=None, drop=(), squeeze=True, kind=None):
    """Terminal rows of a command's real output. drop: substrings of lines to leave out. Blank runs become one."""
    rows = [("cmd", cmd)] if cmd else []
    prev_blank = True
    for l in text.rstrip("\n").split("\n"):
        if any(d in l for d in drop):
            continue
        if not l.strip():
            if squeeze and prev_blank:
                continue
            prev_blank = True
            rows.append(("out", ""))
            continue
        prev_blank = False
        k = kind or ("err" if (l.startswith("⨯") or "error" in l.lower() and "Error" in l or l.startswith("Failed")) else ("ok" if l.startswith("✓") else ("dim" if l.startswith(">") else "out")))
        rows.append((k, l))
    while rows and rows[-1][1] == "":
        rows.pop()
    return rows




def F(state, f):
    return RES["files"][state][f].rstrip("\n").split("\n")


def ed(state, f, left=96, top=196, w=1100, fs=22, a=None, b=None, lines=None, **kw):
    ls = lines if lines is not None else F(state, f)[a:b]
    name = f.split("/")[-1]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, ls, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", "next-cafe › " + " › ".join(f.split("/"))), **kw)


def hcss(st, pad=28):
    """Height (css px) of a screenshot down to its last list row or paragraph."""
    d = SP[st]["dom"]
    return max(r["rect"][1] + r["rect"][3] for k in ("li", "p", "form") for r in d[k]) + pad


def el(st, kind, text=None, nth=0):
    """rect (css px) of the nth element of a kind whose text starts with text."""
    xs = [r for r in SP[st]["dom"][kind] if text is None or r["text"].startswith(text)]
    return xs[nth]["rect"]


def capture(name):
    return open(os.path.join(HERE, "out", "captures", name), encoding="utf8").read()


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
