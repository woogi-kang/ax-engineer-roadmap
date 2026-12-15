"""Generates every slide of the deck "Next.js 10: 빌드와 배포" (103) and slides/deck.json.

Story: up to 99 (and 100 to 102) next-cafe only ran under `npm run dev` on the student's own computer. Part 1 sends the
address to a friend (localhost is the friend's own phone: nothing there), then shows why leaving the dev server on is
not a service either (the dev badge and the issue overlay, a 2.3 s first load and 914 KB against 0.26 s and 218 KB).
The big picture: build once (.next), run it with start; online, GitHub hands the code to Vercel, which installs, builds
and runs it at an https address. Part 2 runs `npm run build` and `npm start`. Part 3 reads the build: the route table
(○ ◐ ƒ), what ◐ keeps from build time (loading.tsx's shell), start does not see edits until the next build, dev and
start side by side. Part 4 deploys: push to GitHub (.env.local, .next, node_modules stay home), import on Vercel, the
build log (the same npm run build), the menu fails (MENU_API_URL missing; localhost:8000 would be Vercel's own
machine), the menu file on a public address, the variable registered and redeployed, the menu on the Vercel address.
Part 5: a push deploys again; a branch gets a preview. Part 6 compares Vite's dist with Next's .next and dev, start and
Vercel. Part 7: a type error stops the build, start without build, a changed variable needs a redeploy. Part 8: the
check before a push, changing a price two ways, the site address of 101.

Every terminal line is what the command printed (tools/out/res.json from tools/demo.js: create-next-app 16.5.1 project,
Next.js 16.5.1, React 19.3.1, Node.js 26.14.0, Python 3.13 http.server, Vercel CLI 69.1.0 `vercel build`). Browser
pictures are real Chromium screenshots of that project under `npm run dev` or `npm start`. Vercel's dashboard is drawn
after its official docs (vercel.com/docs, updated 2026-09 to 2026-11); no real Vercel account was used.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references craft, framing, annotations,
motion, teaching, verify, review read for this deck):
1. one focal object per slide (the terminal, the screen, the diagram or the dashboard); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: my computer orange, build and .next blue, Vercel and the internet purple,
   customer's browser green, GitHub gray-slate, error red
5. a comparison changes one thing (dev vs start, local vs Vercel, before vs after the variable)
6. motion has a cause: a push travels along its path, a deploy moves Building to Ready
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
MYC, BLD, VER, BRW, GHC, ERRC = OR, BL, PUR, GR, SLATE, RED   # one color per role on every slide
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
VDRAW = " Vercel 화면은 공식 문서(vercel.com/docs)의 단계와 메뉴 이름을 따라 그린 그림이에요. 실제 화면은 모양이 조금 다를 수 있어요."
VURL = " 주소 칸의 next-cafe-haneul.vercel.app은 예시 주소예요. 화면은 같은 코드를 npm start로 띄워 찍었어요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev나 npm start로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 줄은 그 명령이 Node.js 26.14.0에서 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
OVL = " 빨간 오류 창은 Next.js 개발 서버가 브라우저에 띄운 실제 화면을 잘라 넣었어요."
CLIP = " 긴 className 줄은 끝을 …로 줄여 보여 줘요."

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



def F(f):
    return RES["files"][f].rstrip("\n").split("\n")


def ed(f, left=96, top=196, w=1100, fs=22, a=None, b=None, lines=None, **kw):
    ls = lines if lines is not None else F(f)[a:b]
    name = f.split("/")[-1]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, ls, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", "next-cafe › " + " › ".join(f.split("/"))), **kw)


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


def vwin(x, y, w, h, url, inner, attrs="", tid=None):
    """A light browser window showing a drawn Vercel page."""
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
            + f'</div><div style="position:absolute;left:0;top:{BAR}px;width:{w}px;height:{h - BAR}px">{inner}</div></div>')


def kb(n):
    return f"{n / 1000:.0f}KB"


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
