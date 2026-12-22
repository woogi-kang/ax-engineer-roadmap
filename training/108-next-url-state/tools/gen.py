"""Generates every slide of the deck "URL로 검색 상태 관리하기" (Next.js 15강) and slides/deck.json.

Story: 90's useState search forgets the word on reload, and the address 107 hands a friend (/menu?q=라) shows all four
menus because the page never reads it. The big picture: the address carries the state; the server page reads it with
searchParams and draws the filtered list; the browser's MenuFilter only changes the address (router.replace). Part 2 is
the smallest page that filters, part 3 reads it piece by piece (the three shapes of a value, the Promise, sort, q and
sort together, the HTML that already holds the result). Part 4 builds MenuFilter (three hooks, URLSearchParams,
router.replace and its dev log, push against replace on the back button, defaultValue and following the address, Link). Part 5 is the build table
(○ to ◐), loading.tsx first and the menus after it, getMenus still cached. Part 6 compares, part 7 shows the traps, part 8
copies an address into a new tab and sends Hangul with curl.

Every terminal line is what the command printed (tools/out/res.json from tools/demo.js: create-next-app 16.5.1 project,
Next.js 16.5.1, React 19.3.1, Node.js 26.14.0). The port (3108 on the build machine) is shown as 3000 and the project
path as ~/next-cafe. Browser pictures are real Chromium screenshots of that project under `next dev` or `next start`.

Layout rules (the Stageshow summary in tools/DESIGN.md, the same frame as deck 103):
1. one focal object per slide (the editor, the terminal, the screen or the diagram); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: the address (URL) purple, the server page blue, the browser component green,
   useState and memory orange, the cache teal, error red
5. a comparison changes one thing (107 against 108, push against replace, typing against waiting 300 ms)
6. motion has a cause: an address travels from the input to the server, a value is unwrapped from its Promise
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax gets the "왜 이렇게 쓰나요?" line at the bottom left.
Usage: python3 tools/gen.py slides
"""

import base64, io, json, os, re, sys, html
from urllib.parse import unquote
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
URLC, SRV, CLI, MEM, CCH, ERRC = PUR, BL, GR, OR, TEAL, RED   # one color per role on every slide
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev나 npm start로 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스에 있는 나눔고딕 같은 대체 글꼴이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 줄은 그 명령이 Node.js 26.14.0에서 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요. 포트는 3000으로 바꿔 적었어요."
TSC = " 빨간 물결선 자리는 build가 알려 준 줄과 칸이고, 편집기 모양은 VS Code를 따라 그린 그림이에요."
STRIP = " 오른쪽 띠는 같은 캡처에서 메뉴 이름과 가격 줄만 잘라 위에서부터 이어 붙였어요."
TYPED = " 입력은 Playwright가 입력칸에 글자를 채워 넣는 방식으로 했어요. 그때마다 onChange가 불려요."

exec(open(os.path.join(HERE, "base.py")).read())


def disp(s):
    """Show the build machine's output the way the student's computer prints it."""
    s = s.replace(":3108", ":3000").replace("-p 3108", "").replace(RES.get("proj", "/nowhere"), "~/next-cafe")
    return s


def U(u):
    return unquote(u)


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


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


def F(state_files, f):
    return state_files[f].rstrip("\n").split("\n")


def ed(lines, fname, left=96, top=196, w=1100, fs=24, start=1, **kw):
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=fname.split("/")[-1], fs=fs, start=start, path=kw.pop("path", "next-cafe › " + " › ".join(fname.split("/"))), **kw)


def rows_of(lines, cmd=None):
    r = [("cmd", disp(cmd))] if cmd else []
    for l in lines:
        l = disp(l)
        k = "ok" if l.startswith("✓") else ("err" if (l.startswith("⨯") or l.startswith("Error") or "error TS" in l or l.startswith("Failed") or "Bad Request" in l) else ("dim" if l.startswith(">") else "out"))
        r.append((k, l.replace("\t", "   ")))
    return r


def trunc(rows, w, fs):
    """Terminal rows cut with … where a line is wider than the window (the terminal would wrap it)."""
    room = w - 48
    out = []
    for k, l in rows:
        pre = tw("$ ", fs) if k == "cmd" else 0
        if tw(l, fs) + pre > room:
            while l and tw(l + "…", fs) + pre > room:
                l = l[:-1]
            l = l + "…"
        out.append((k, l))
    return out


def tlines(text, keep_from=None, keep_to=None, drop=()):
    ls = text.split("\n")
    a = next(i for i, l in enumerate(ls) if keep_from in l) if keep_from else 0
    b = next(i for i, l in enumerate(ls) if keep_to in l) + 1 if keep_to else len(ls)
    return [l for l in ls[a:b] if not any(d in l for d in drop)]


def outl(text):
    return [l for l in text.rstrip("\n").split("\n") if l.strip()]


def dom(st):
    return SP[st]["dom"]


def domr(st, kind, text):
    return next(x["rect"] for x in dom(st)[kind] if x["text"].startswith(text))


def strip_uri(shot, gap=10):
    """Stacks, top to bottom, the name and price rows of every menu card in a screenshot (crops of the real picture)."""
    im = Image.open(os.path.join(SHOTS, shot + ".png")).convert("RGB")
    d = dom(shot)
    prices = [x["rect"] for x in d["p"] if re.fullmatch(r"\d+원", x["text"])]
    parts = []
    for h2 in [x["rect"] for x in d["h2"]]:
        pr = next(r for r in prices if r[1] > h2[1])
        x0, y0 = int((h2[0] - 6) * 2), int((h2[1] - 4) * 2)
        y1 = int((pr[1] + pr[3] + 6) * 2)
        parts.append(im.crop((x0, y0, x0 + 600, y1)))
    W_ = 600
    H_ = sum(c.size[1] for c in parts) + gap * 2 * max(0, len(parts) - 1)
    out = Image.new("RGB", (W_, max(H_, 10)), (255, 255, 255))
    y = 0
    for c in parts:
        out.paste(c, (0, y))
        y += c.size[1] + gap * 2
    b = io.BytesIO()
    out.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), W_ / 2, H_ / 2, len(parts)


def strip(x, y, w, shot, attrs="", title=None, color=None):
    uri, cw, ch, n = strip_uri(shot)
    h = int(w * ch / cw)
    t = p(f"position:absolute;left:{x}px;top:{y - 44}px;font-size:24px;font-weight:900;color:{color or SUB};white-space:nowrap", title) if title else ""
    return t + (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:0;border-radius:12px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
                f'<img src="{uri}" style="display:block;width:{w}px;height:{h}px"></div>'), h


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
