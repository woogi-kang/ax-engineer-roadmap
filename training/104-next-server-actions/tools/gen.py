"""Generates every slide of the deck "Next.js 11: 폼과 Server Action" (104) and slides/deck.json.

Story: up to 103 next-cafe only read its menus, from the python server's api/menus.json. Part 1 shows the shop owner
editing that file by hand, then the python http.server answering a POST with 501 (it only hands out files), then the
big picture (a form on /admin, a "use server" function on the Next server, data/menus.json; the notice stays on python).
Part 2 moves the menu file, adds readFile/writeFile/addMenu, writes actions.ts and the form, and presses the button.
Part 3 looks at the form the browser got (method POST, the hidden $ACTION_ID field), the two places for "use server",
formData.get (always a string or null), Object.fromEntries (the $ACTION_ field comes along) and the two data sources.
Part 4: without updateTag the file has the menu and the list does not; updateTag and the line that reads the file again;
100's revalidateTag beside updateTag; refresh() and revalidatePath measured with build and start; redirect and 303.
Part 5: JavaScript off still posts the form; curl with the hidden field; what JS on and off send and get back.
Part 6: Next refuses another site's Origin, but curl can write any Origin: -4500원 and an empty name go in.
Part 7 compares 58's form, 99's Route Handler and the Server Action, and the four functions to call after saving.
Part 8: five mistakes. Part 9: the admin page with /menu, /menu/5 and /kiosk, the Route table, why Vercel cannot write.

Sources (no made-up output):
- tools/out/res.json and tools/out/shots/ from tools/demo.js: real Chromium (640 css px wide) on next-cafe under
  `next dev`, Next.js 16.5.1, React 19.3.1, Node.js 26.14.0. Forms are filled and sent by the browser, JavaScript on
  (and once off), with the dev server's lines for each step.
- tools/out/captured/: the real outputs the README was written from (curl, the python server's 501, the build's Route
  table, the build-and-start comparison by tools/compare.sh, Origin tests), paths changed to ~/next-cafe and the port
  3104 to 3000 the way the README writes them.
Drawn, and said so in the notes: terminal and editor windows, view-source, DevTools' command menu, the Vercel picture.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references craft, framing, annotations,
motion, teaching, verify, review, summarised in tools/DESIGN.md):
1. one focal object per slide (the code, the screen, the terminal or the diagram); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: browser and form green, Next server and the Server Action blue, data/menus.json
   teal, python server slate, cache memo orange, error and attack red
5. a comparison changes one thing (updateTag in or out, JavaScript on or off, the Origin header)
6. motion has a cause: the POST travels along its path, a value lands in its field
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
CAPD = os.path.join(HERE, "out", "captured")
SP = RES["steps"]
CSSW = 640
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
BRW, SRV, FILEC, PYC, CACHE, ERRC = GR, BL, TEAL, SLATE, OR, RED   # one color per role on every slide
SHOT = " 브라우저 화면은 이 챕터의 next-cafe를 npm run dev로 띄우고 실제 Chromium에서 누르고 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TERM = " 터미널 줄은 Node.js 26.14.0, Next.js 16.5.1에서 실제로 찍힌 줄을 옮겼고(경로는 ~/next-cafe, 포트는 3000으로 바꿔 적었어요), 터미널 창은 그림이에요."
EDIT = " 편집기 창은 그림이고, 코드는 실제로 돌린 파일 그대로예요."
CLIP = " 긴 className 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def CAP(name):
    return open(os.path.join(CAPD, name), encoding="utf8").read()


def loc(s):
    """Output of the run on port 3104 written the way the student sees it (port 3000, ~/next-cafe)."""
    return s.replace("3104", "3000").replace("/home/claude/w/d104", "~/next-cafe")


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def shot_img(x, y, w, shot, crop, attrs="", shadow=True):
    """A cut of a screenshot (crop in screenshot px, the shots are 2x). Returns (html, height)."""
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    sh = "box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12);" if shadow else ""
    return f'<img{attrs} src="{img_uri(os.path.join(SHOTS, shot + ".png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;{sh}">', h


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, subfs=22):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        for sl in sub.split("\n"):
            s += p(f"font-family:{MONO};font-size:{subfs}px;color:{subc or SUB};white-space:nowrap", sl)
    return s + '</div>'


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


def card(x, y, w, h, inner, order=None, border=LINE, attrs="", pad="24px 30px"):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:{pad};border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


def F(f, state=None):
    if state:
        return open(os.path.join(HERE, "pages", state, f), encoding="utf8").read().rstrip("\n").split("\n")
    return RES["files"][f].rstrip("\n").split("\n")


def ed(f, left=96, top=196, w=1100, fs=22, a=None, b=None, lines=None, state=None, **kw):
    ls = lines if lines is not None else F(f, state)[a:b]
    name = f.split("/")[-1]
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, ls, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", "next-cafe › " + " › ".join(f.split("/"))), **kw)


def rows_of(lines, cmd=None):
    r = [("cmd", cmd)] if cmd else []
    for l in lines:
        t = l.lstrip()
        k = ("ok" if t.startswith("✓") else "err" if (t.startswith("⨯") or t.startswith("Error") or t.startswith("[browser] Uncaught")) else
             "warn" if t.startswith("⚠") else "out")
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


def log_lines(text, drop=("[browser] Image", "Read more:", "Network:")):
    return [loc(l) for l in text.rstrip("\n").split("\n") if l.strip() and not any(d in l for d in drop)]


def term2(x, y, w, rows, fs=22, title="터미널", attrs="", tid=None, cache_tag=True):
    """term() whose ' Cache ' prefix is drawn the way Next prints it: a gray box in front of the line."""
    lh = fs * 1.5
    h = int(52 + 16 + len(rows) * lh + 18)
    idt = f' id="{tid}"' if tid else ""
    out = []
    for kind, text in rows:
        pre = p(f"font-family:{MONO};font-size:{fs}px;color:#8B949E;white-space:pre", "$&#160;") if kind == "cmd" else ""
        body = e(text) or "&#160;"
        if cache_tag and text.startswith(" Cache "):
            body = (f' <span style="background:#C9D1D9;color:#1E1E1E">Cache</span>' + e(text[6:]))
        out.append(f'<div style="display:flex;flex-direction:row;height:{lh:.1f}px;align-items:center">' + pre
                   + p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:pre;color:{TERM_COL[kind]}", body) + "</div>")
    html_ = (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{TERM_BG};border-radius:16px;overflow:hidden">'
             f'<div style="height:52px;background:#2D2D2D;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
             + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
             + p(f"margin-left:14px;font-family:{SANS};font-size:20px;color:#BBBBBB", e(title)) + '</div>'
             + f'<div style="padding:16px 24px 0 24px;display:flex;flex-direction:column">' + "".join(out) + '</div></div>')
    return html_, h, (lambda i: y + 52 + 16 + i * lh + lh / 2)


def dom(st):
    return SP[st]["dom"]


def domx(st, kind, text, nth=0):
    hits = [x["rect"] for x in dom(st).get(kind, []) if x["text"] == text]
    return hits[nth]


def srcview(x, y, w, lines, url, attrs="", fs=22, marks=(), lh=1.6):
    """The browser's view-source page, light. marks: (line index, text, color, order)."""
    lhp = fs * lh
    rows = []
    for k, l in enumerate(lines):
        t = e(l).replace(" ", "&#160;")
        t = re.sub(r"(&lt;/?)([a-z0-9]+)", lambda m: m.group(1) + f'<span style="color:#881280">{m.group(2)}</span>', t)
        for (li, word, col, order) in marks:
            if li == k:
                c = col.lstrip("#")
                rgba = f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},0.22)"
                t = t.replace(e(word).replace(" ", "&#160;"), f'<span{MARK(order)} style="background:{rgba};border-radius:4px;box-shadow:0 0 0 3px {col}">{e(word).replace(" ", "&#160;")}</span>', 1)
        rows.append(p(f"height:{lhp:.0f}px;font-family:{MONO};font-size:{fs}px;line-height:{lhp:.0f}px;white-space:pre;color:#1F1F1F", t))
    h = int(BAR + 24 + len(lines) * lhp + 20)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.10)">'
            f'<div style="height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px">'
            + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:14px;flex:1;height:36px;border-radius:18px;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:36px;padding-left:20px;color:#3C4043;white-space:nowrap", e(url))
            + f'</div><div style="padding:24px 26px 0 26px">' + "".join(rows) + '</div></div>'), h


def table(x, y, w, cols, rows, widths, rh=84, hh=70, fs=27, hfs=26, colors=None, attrs="", first_bold=False):
    """A light table. rows: lists of HTML cells. colors: per column header color."""
    out = [f'<div style="height:{hh}px;display:flex;flex-direction:row;align-items:center;background:#EFECE4;border-radius:10px 10px 0 0">']
    for k, c in enumerate(cols):
        out.append(p(f"width:{widths[k]}px;flex:none;box-sizing:border-box;padding-left:22px;font-size:{hfs}px;font-weight:900;color:{(colors or [SUB] * len(cols))[k]}", c))
    out.append('</div>')
    for r in rows:
        out.append(f'<div style="min-height:{rh}px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">')
        for k, c in enumerate(r):
            out.append(p(f"width:{widths[k]}px;flex:none;box-sizing:border-box;padding:8px 14px 8px 22px;font-size:{fs}px;line-height:1.35;color:{SUB if k == 0 else INK};font-weight:{700 if (k == 0 and first_bold) else 400};word-break:keep-all", c))
        out.append('</div>')
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column">' + "".join(out) + '</div>'


def C(t, color=None):
    """Inline code in a light card."""
    return f'<span style="font-family:{MONO};font-size:0.9em;color:{color or INK};background:#F1EFE8;border-radius:6px;padding:1px 8px;white-space:nowrap">{e(t)}</span>'


class Browser2(Browser):
    """Browser with a tab strip that shows the page title."""
    def __init__(self, *a, tab=None, **kw):
        super().__init__(*a, **kw)
        self.tab = tab

    def html(self, extra=""):
        if not self.tab:
            return super().html(extra)
        u, self.url = self.url, ""
        h = super().html(extra)
        self.url = u
        t = (f'<div style="position:absolute;left:0;top:0;width:{self.w}px;height:{BAR}px;background:#DEE1E6;display:flex;flex-direction:row;align-items:center;gap:10px;padding:0 20px;box-sizing:border-box">'
             + "".join(f'<div style="width:16px;height:16px;flex:none;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
             + p(f"margin-left:14px;height:40px;align-self:flex-end;padding:0 22px;border-radius:12px 12px 0 0;background:#FFFFFF;font-family:{SANS};font-size:20px;line-height:40px;color:#1F1F1F;white-space:nowrap", e(self.tab))
             + (p(f"margin-left:10px;font-family:{SANS};font-size:18px;color:#5F6368;white-space:nowrap;overflow:hidden", e(self.url)) if self.w >= 560 else "") + '</div>')
        return h[:-6] + t + '</div>'


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
