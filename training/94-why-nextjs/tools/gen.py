"""Generates every slide of the deck "Next.js 1: 왜 Next.js인가" (94) and slides/deck.json.

Story: 80-93 built the cafe menu app with Vite + React (~/my-cafe). Part 1 opens that app the way 54 and 82 taught:
Ctrl+U shows an empty <div id="root"></div>; with JavaScript off the page is white; on a slow phone the menu waits for the
HTML, then the JS, then /api/menus.json (measured); and routing, the server and the first HTML all need pieces chosen and
glued by hand. Part 2 draws where the HTML is made (browser vs server, hydration named once), what Next.js adds on top of
React, library vs framework (main.tsx calls React, Next.js calls page.tsx), and why react.dev starts new apps with a
framework (timeline, sourced from react.dev and its 2025-02-14 post). Part 3 is the same menu as app/page.tsx in
~/next-cafe: the React code is the same, but Ctrl+U shows the menu and the page reads with JavaScript off. Part 4 races the
two production builds on the same slow phone and lays the two side by side in a table, then when to pick which. Part 5:
Node 18, useState in a page (98), localStorage in a page (91, 98), no dist folder after npm run build. Part 6: a shared link
preview of /about, three projects to pick for, and where each piece of my-cafe goes in Next.js (95-99).

Everything shown was run for real (tools/setup.sh, tools/demo.js): Node 26.14.0, Next.js 16.5.1 (create-next-app 16.5.1
--yes, the way 95 makes ~/next-cafe), React 19.3.1, Vite 8.4.2, Tailwind 4.3. Code boxes are the files as run; HTML panels
are what the dev servers sent; browser pictures are Chromium screenshots; terminal lines and the red Next.js screens are
what the tools printed. The race uses `vite preview` and `next start` with Chrome DevTools throttling (300 ms latency,
700 kbit/s, CPU 4x slower); times are measured inside the page, median of three runs.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references/craft, framing, annotations, motion,
teaching, verify, review read for this deck):
1. one focal object per slide (the HTML panel, the diagram, the filmstrip); browser and terminal are satellites
2. terms are labelled on the object with leader tags, not in cards
3. say it once: notes carry the explanation, the slide keeps one line
4. one color per role on every slide: Vite/browser-made HTML orange, Next.js/server-made HTML blue, React teal-blue,
   servers green, errors red
5. a comparison changes one thing (same menu, same network; only where the HTML is made differs)
6. direction shows transfer: requests go as solid lines, answers come back as dashed lines
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit. No typing effect.
New syntax and new file layouts get the "왜 이렇게 쓰나요?" line at the bottom left (CLAUDE.md 2-3).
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
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#087EA4"       # React
VC, NC, SV = OR, BL, GR   # Vite app / browser-made HTML, Next.js / server-made HTML, servers
CW = "#F6F5F1"

exec(open(os.path.join(HERE, "base.py")).read())

NODEV = RES["node"]
NEXTV = RES["next"]
SHOT = " 브라우저 화면은 실제 Chromium으로 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
RUN = f" 출력은 Node.js {NODEV[1:]}, Next.js {NEXTV}, Vite {RES['vite']}로 실제로 실행한 결과예요."


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def pill(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def hexa(c, a):
    c = c.lstrip("#")
    return f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{a})"


# ---------- view-source panel (Chrome's Ctrl+U, light) ----------
VS = {"tag": "#881280", "attr": "#994500", "val": "#1A1AA6", "text": "#1F1F1F", "com": "#236E25"}


def vs_color(s):
    out, i = [], 0
    for m in re.finditer(r"<!--.*?-->|<[^>]*>|[^<]+", s):
        t = m.group(0)
        if t.startswith("<!--"):
            out.append(f'<span style="color:{VS["com"]}">{e(t)}</span>')
        elif t.startswith("<"):
            inner = e(t)
            inner = re.sub(r'(\s)([\w:-]+)(=)(&quot;|")(.*?)(\4)', lambda mm: f'{mm.group(1)}<span style="color:{VS["attr"]}">{mm.group(2)}</span>={mm.group(4)}<span style="color:{VS["val"]}">{mm.group(5)}</span>{mm.group(6)}', inner)
            out.append(f'<span style="color:{VS["tag"]}">{inner}</span>')
        else:
            out.append(f'<span style="color:{VS["text"]};font-weight:700">{e(t)}</span>')
    return "".join(out)


def srcview(x, y, w, lines, fs=22, url="view-source:localhost:5173", attrs="", tid=None, wrap=False, start=1):
    """A view-source tab: a URL bar, line numbers, colored HTML. lines are strings (raw HTML). Returns (html, height, row_y)."""
    lh = fs * 1.55
    rows, ys, cur = [], [], 0
    for k, l in enumerate(lines):
        n = 1
        if wrap:
            chars = max(1, int((w - 110) / (fs * 0.6)))
            n = max(1, -(-len(l) // chars))
        ys.append(64 + 14 + cur * lh)
        rows.append(f'<div style="display:flex;flex-direction:row;align-items:flex-start">'
                    + p(f"width:64px;flex:none;padding-right:16px;box-sizing:border-box;text-align:right;font-family:{MONO};font-size:{fs * 0.8:.0f}px;line-height:{lh:.1f}px;color:#9AA0A6", str(start + k) if l is not None else "")
                    + p(f"flex:1;font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:{'pre-wrap' if wrap else 'pre'};word-break:break-all;color:{VS['text']}", vs_color(l) if l else "&#160;") + '</div>')
        cur += n
    h = int(64 + 28 + cur * lh)
    idt = f' id="{tid}"' if tid else ""
    bar = (f'<div style="height:64px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
           + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
           + p(f"margin-left:14px;flex:1;height:38px;border-radius:19px;background:#FFFFFF;font-family:{SANS};font-size:21px;line-height:38px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url)) + '</div>')
    html_ = (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
             + bar + f'<div style="padding:14px 18px 0 0">' + "".join(rows) + '</div></div>')
    return html_, h, (lambda i: y + ys[i])


def shot_img(name, x, y, w, crop=None, attrs="", radius=12, shadow=True):
    path = os.path.join(SHOTS, name)
    im = Image.open(path)
    c = crop or (0, 0, im.size[0], im.size[1])
    h = int(w * (c[3] - c[1]) / (c[2] - c[0]))
    sh = "box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12);" if shadow else ""
    return h, f'<img{attrs} src="{img_uri(path, c)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{radius}px;{sh}">'


def win(x, y, w, h, url, inner, attrs="", tid=None):
    """A browser window with any content (used for screenshot crops)."""
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap;overflow:hidden", e(url))
            + '</div>' + inner + '</div>')


def page_img(name, w, h, y0=0):
    """A 2x 560-css-wide screenshot scaled to w, cropped to height h (slide px) under the address bar."""
    s = w / 560
    css_h = (h - BAR) / s
    return f'<img src="{img_uri(os.path.join(SHOTS, name), (0, int(y0 * 2), 1120, int((y0 + css_h) * 2)))}" style="position:absolute;left:0;top:{BAR}px;width:{w}px;height:{h - BAR}px">'


def film_frame(run, kind, ms_wanted):
    """The last screencast frame at or before ms_wanted (1x, 560 css wide)."""
    fr = RES["prod"]["runs"][run][kind]["frames"]
    best = max((f for f in fr if f["ms"] <= ms_wanted), key=lambda f: f["ms"])
    return os.path.join(f"film_{kind}_{run}", best["fn"])


def overlay_card(name):
    """The card of Next.js's red error screen, cut out of the 1100 x 760 (2x) screenshot."""
    path = os.path.join(SHOTS, name)
    im = Image.open(path).convert("RGB")
    px = im.load()
    W_, H_ = im.size
    bg = px[20, 20]
    rows = [yy for yy in range(0, 1240) if any(sum(abs(a - b) for a, b in zip(px[xx, yy], bg)) > 12 for xx in range(400, 2000, 7))]
    return path, (130, rows[0] - 4, 2072, rows[-1] + 6)


def ed_next(f, left, top, w, fs=24, a=None, b=None, **kw):
    lines = RES["files"]["next/" + f].rstrip("\n").split("\n")[a:b]
    kw.setdefault("clip", True)
    return Ed(left, top, w, lines, fname=f.split("/")[-1], fs=fs, start=(a or 0) + 1, path="next-cafe › " + " › ".join(f.split("/")), **kw)


def ed_vite(f, left, top, w, fs=24, a=None, b=None, **kw):
    lines = RES["files"]["vite/" + f].rstrip("\n").split("\n")[a:b]
    kw.setdefault("clip", True)
    return Ed(left, top, w, lines, fname=f.split("/")[-1], fs=fs, start=(a or 0) + 1, path="my-cafe › " + " › ".join(f.split("/")), **kw)


def med(kind, key):
    v = sorted(r[kind]["perf"][key] for r in RES["prod"]["runs"])
    return v[len(v) // 2]


V_FCP, V_SEEN, V_LOAD = med("vite", "fcp"), med("vite", "seen"), med("vite", "load")
N_SEEN, N_LOAD = med("next", "seen"), med("next", "load")
sec_ = lambda ms: f"{ms / 1000:.1f}초"
PERFN = (f" 시간은 npm run build로 만든 두 앱(vite preview, next start)을 Chrome 개발자 도구의 느린 망(지연 300ms, 700kbit/s)과 CPU 4배 느리게로 열고,"
         f" 페이지 안에서 '아메리카노'가 화면에 처음 나온 때를 잰 값이에요. 세 번 재서 가운데 값을 적었어요. 수강생 컴퓨터에서는 숫자가 달라요.")

def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    """A short label sitting on a line (a badge on the stroke, annotations.md)."""
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)



exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
