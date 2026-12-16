"""Generates every slide of the deck "Next.js 14: HTTP 요청 다시 보기와 쓰기 API" (107) and slides/deck.json.

Story: up to 106 next-cafe changed data only through Server Actions, which only our own forms and buttons call. Part 1
sends an order to the 106 app (405 at /api/menus, 404 and an HTML page at /api/orders), shows that a Server Action has
no address of its own (Next numbers it, and the number differs between dev and build), and draws one request and one
response. Part 2 runs the smallest pieces: curl -i GET (200, []), a POST from the Console (201) and the dev server's
line for it. Part 3 takes them apart: four methods, the status codes, Content-Type and the JSON body (curl -v), fetch's
method, headers and body, fetch not stopping on 400 and 404 (res.ok), and curl's -X -H -d -i. Part 4 builds the API:
route.ts exports named after methods, GET with connection(), POST with request.json() and zod, name and price filled
by the server (OrderError), 201, PATCH on [id] (status only, 404) and DELETE (204, 405 for a missing method). Part 5
shows that a Server Action is a POST too: the button's request in the browser and the dev log, the same request sent
by curl with Next-Action, and the form sent with JavaScript off. Part 6 compares Server Action with Route Handler and
fetch with axios. Part 7: a body without JSON.stringify, fetch without method, res.json() on 204, a POST missing its
return (500, saved anyway). Part 8: the admin button makes the API refuse at once, a hand-edited menus.json is still
sold out (getMenus is cached), a comma breaks orders.json (500).

Every terminal line, Console value, request header and screenshot comes from tools/out/res.json and tools/out/shots
(tools/demo.js: Next.js 16.5.1, React 19.3.1, zod 4.6.7, curl 8.5.0, axios 1.22.0 on Node.js 26.14.0, Chromium 160 by
Playwright). The server ran on port 3107; the slides show localhost:3000, the address students use. The Console and
the Network panel are drawn after the values Chromium reported through the DevTools protocol.

Layout rules (Stageshow skill, github.com/benjitaylor/skills: SKILL.md and references craft, framing, annotations,
teaching, review read for this deck):
1. one focal object per slide (the terminal, the Console, the code or the screen); satellites sit at an edge
2. terms are labelled on the subject with leader tags and pen marks, not in cards
3. say it once: the notes carry the explanation, the slide keeps one line
4. one color per role on every slide: the sender (Console, curl) green, the Next server and Route Handler blue, the
   data files orange, Server Action purple, headers magenta, 2xx teal, 4xx and 5xx red
5. a comparison changes one thing (with and without JSON.stringify, with and without return)
6. motion has a cause: a request travels to the server and back, a sold-out value changes when the button is pressed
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
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#3F5873"     # Next.js chapters' eyebrow color
SND, SRV, FIL, ACTC, HDR, OKC, ERRC = GR, BL, OR, PUR, MAG, TEAL, RED   # one color per role on every slide
TERM = " 터미널 줄은 그 명령이 Node.js 26.14.0과 curl 8.5.0에서 실제로 찍은 줄을 옮겼고, 터미널 창은 그림이에요. 서버는 3107번 포트로 띄웠고 주소는 수강생 화면처럼 localhost:3000으로 적었어요."
HCUT = " 응답 헤더는 상태 줄과 content-type만 남기고 나머지 줄(Vary, Date, Connection 등)은 줄였어요."
CONS = " Console 칸은 Chromium 160에서 이 코드를 DevTools Console과 같은 방식(replMode)으로 실행하고 받은 실제 값을 옮겨 그린 그림이에요."
NET = " Network 칸은 Chromium이 실제로 보낸 요청의 메서드, 주소, 헤더, 본문을 옮겨 그린 그림이에요. 화면에 없는 헤더 줄은 줄였어요."
SHOT = " 브라우저 화면은 이 프로젝트를 띄우고 실제 Chromium에서 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
DEVLOG = " 개발 서버 줄은 npm run dev 터미널에 실제로 찍힌 줄이에요. 걸린 시간은 컴퓨터마다 달라요."

exec(open(os.path.join(HERE, "base.py")).read())
TERM_COL.update({"cmdc": "#FFFFFF", "ok2": "#56D4DD", "hdr": "#E8A3C8"})


def caption(y, text, order=None, color=None, size=30, x=96, w=1728):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:700;color:{color or INK};word-break:keep-all", text, rise(order) if order else "")


def svgpath(pid, d):
    return f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none"><path id="{pid}" d="{d}" fill="none" stroke="none"/></svg>'


def dot(x, y, text, color, attrs="", fs=22):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:6px 16px;border-radius:999px;background:{color};font-family:{MONO};font-size:{fs}px;font-weight:700;color:#FFFFFF;white-space:nowrap;text-align:center;box-shadow:0 4px 12px rgba(29,35,48,.18)", text, attrs)


def badge(x, y, n, color, order=None):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:52px;height:52px;border-radius:50%;background:{color};color:#FFFFFF;font-size:28px;font-weight:900;line-height:52px;text-align:center", str(n), fade(order) if order else "")


def code_card(x, y, w, lines, fs=30, attrs="", title="page.tsx", lang="TSX", path=None):
    """A dark editor box whose lines are given as HTML (for code morphs). Returns (html, height, line center)."""
    lh = fs * 1.55
    h = int(ED_TABH + 2 * ED_PAD + len(lines) * lh)
    rows = "".join(f'<div style="height:{lh:.1f}px;display:flex;align-items:center;padding-left:36px;font-family:{MONO};font-size:{fs}px;white-space:pre;color:{SY["punc"]}"><span style="white-space:pre">{l or "&#160;"}</span></div>' for l in lines)
    tab = (f'<div style="height:{ED_TABH}px;background:{ED_TAB};display:flex;flex-direction:row;align-items:flex-end">'
           f'<div style="height:{ED_TABH - 8}px;min-width:280px;box-sizing:border-box;padding:0 24px;background:{ED_BG};border-top:2px solid #0078D4;display:flex;align-items:center;gap:12px">'
           + p(f"font-family:{SANS};font-size:19px;font-weight:900;color:{'#CBCB41' if lang == 'JS' else '#3E9FD6'}", lang) + p(f"font-family:{SANS};font-size:22px;color:#FFFFFF", e(title)) + '</div>'
           + p(f"margin-left:auto;margin-right:22px;align-self:center;font-family:{SANS};font-size:20px;color:#8B949E", e(path or "")) + '</div>')
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{ED_BG};border-radius:16px;overflow:hidden">'
            + tab + f'<div style="padding:{ED_PAD}px 0">{rows}</div></div>'), h, (lambda i: y + ED_TABH + ED_PAD + i * lh + lh / 2)


def S(c, t):
    return f'<span style="color:{SY[c]}">{e(t)}</span>'


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None, subfs=22):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{SANS};font-size:{fs}px;font-weight:900;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:{subfs}px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


def card(x, y, w, h, inner, order=None, border=LINE, attrs="", pad="24px 30px"):
    at = (rise(order) if order else "") + attrs
    return f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:{pad};border-radius:16px;background:#FFFFFF;border:2px solid {border}">{inner}</div>'


def F(f):
    return RES["files"][f].rstrip("\n").split("\n")


def ed(f, left=96, top=196, w=1100, fs=22, a=None, b=None, lines=None, **kw):
    ls = lines if lines is not None else F(f)[a:b]
    name = kw.pop("name", f.split("/")[-1])
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, ls, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", "next-cafe › " + " › ".join(f.split("/"))), **kw)


def C(name):
    return RES["curl"][name]


def status_kind(line):
    m = re.match(r"HTTP/1\.1 (\d+)", line)
    return "ok2" if m and 200 <= int(m.group(1)) < 300 else "err"


def http_rows(name, keep=("content-type",), body=True, cmd=True, blank=True):
    """Terminal rows of a real `curl -i`: the command, the status line, the kept headers, the body."""
    c = C(name)
    head, _, bod = c["out"].partition("\n\n")
    hl = head.split("\n")
    rows = [("cmd", c["cmd"])] if cmd else []
    rows.append((status_kind(hl[0]), hl[0]))
    for l in hl[1:]:
        if keep == "all" or l.split(":")[0].lower() in keep:
            rows.append(("out", l))
    if body and bod.strip():
        if blank:
            rows.append(("out", ""))
        rows.append(("out", bod.strip()))
    return rows


def wrap_rows(rows, w, fs):
    """Rows wrapped where the terminal would wrap them (at a space or a comma near the edge when there is one).
    Returns (rows, first wrapped index of each given row)."""
    room = w - 48
    out, idx = [], []
    for k, l in rows:
        idx.append(len(out))
        pre = tw("$ ", fs) if k == "cmd" else 0
        first = True
        while tw(l, fs) + pre > room:
            n = 1
            while n < len(l) and tw(l[:n + 1], fs) + pre <= room:
                n += 1
            cut = n
            for j in range(n, max(n - 14, 1), -1):
                if l[j - 1] in " ,":
                    cut = j
                    break
            out.append((k if first else ("cmdc" if k == "cmd" else k), l[:cut].rstrip() if l[:cut].strip() else l[:cut]))
            l = l[cut:]
            first, pre = False, 0
        out.append((k if first else ("cmdc" if k == "cmd" else k), l))
    return out, idx


def T(x, y, w, rows, fs=22, title="터미널", attrs="", tid=None):
    """term() with soft-wrapped rows. Returns (html, height, line center, wrapped index of each row, rows)."""
    wr, idx = wrap_rows(rows, w, fs)
    h_, hh, lc = term(x, y, w, wr, fs, title, attrs, tid)
    return h_, hh, lc, idx, wr


def light_lines(lines):
    out = []
    for s in tsx_lines(lines):
        for a, b in (("#D4D4D4", INK), ("#9CDCFE", "#001080"), ("#CE9178", "#A31515"), ("#B5CEA8", "#098658"), ("#DCDCAA", "#795E26"),
                     ("#569CD6", "#0000FF"), ("#C586C0", "#AF00DB"), ("#4EC9B0", "#267F99"), ("#808080", "#800000"), ("#6A9955", "#008000")):
            s = s.replace("color:" + a, "color:" + b)
        out.append(s)
    return out


def cons(x, y, w, items, fs=22, attrs="", tid=None, tab="Console", url=None):
    """Chrome's Console, light. items: (kind, text[, attrs]); kind 'in' (typed code, several lines), 'log', 'dim',
    'net' (a request that came back 4xx or 5xx), 'err' (console.error), 'unc' (an uncaught error).
    Returns (html, height, list of (top, height) per item)."""
    lh = fs * 1.45
    rows, geo, yy = [], [], 48
    for it in items:
        kind, txt = it[0], it[1]
        ra = it[2] if len(it) > 2 else ""
        red = kind in ("net", "err", "unc")
        bg, col, bd = ("#FDF2F2", "#C5221F", "#F5D6D6") if red else ("#FFFFFF", "#1F1F1F", "#ECEDEF")
        if kind == "in":
            ls = txt.split("\n")
            body = "".join(p(f"height:{lh:.1f}px;font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;white-space:pre;color:{INK}", s or "&#160;") for s in light_lines(ls))
            mark = p(f"width:26px;flex:none;font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;font-weight:700;color:#1A73E8", "&gt;")
            hh = int(len(ls) * lh + 20)
        else:
            ic = ('<span style="display:inline-block;width:22px;height:22px;margin-top:%dpx;border-radius:50%%;background:#D93025;color:#FFFFFF;font-size:15px;font-weight:900;line-height:22px;text-align:center;flex:none">✕</span>' % int((lh - 22) / 2)) if red else ""
            mark = f'<div style="width:26px;flex:none;display:flex">{ic}</div>'
            c2 = "#8B949E" if kind == "dim" else col
            body = p(f"font-family:{MONO};font-size:{fs}px;line-height:{lh:.1f}px;color:{c2};white-space:pre-wrap;word-break:break-word", e(txt))
            nl = max(1, int(tw(txt, fs) // (w - 90)) + 1)
            hh = int(nl * lh + 20)
        rows.append(f'<div{ra} style="position:absolute;left:0;top:{yy}px;width:{w}px;height:{hh}px;box-sizing:border-box;display:flex;flex-direction:row;align-items:flex-start;gap:8px;padding:10px 18px;background:{bg};border-bottom:1px solid {bd}">{mark}<div style="flex:1;min-width:0">{body}</div></div>')
        geo.append((y + yy, hh))
        yy += hh
    h = yy + 14
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == tab else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == tab else '3px solid transparent'}", t) for t in ("Elements", "Console", "Network"))
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="position:absolute;left:0;top:0;width:{w}px;height:48px;box-sizing:border-box;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}'
            + (p(f"margin-left:auto;font-family:{SANS};font-size:17px;line-height:46px;color:#5F6368", e(url)) if url else "") + '</div>'
            + "".join(rows) + '</div>'), h, geo


def netp(x, y, w, sections, fs=21, attrs="", tid=None, name="admin"):
    """Chrome's Network panel with one request open on its Headers tab, light. sections: (title, [(key, value, color)])."""
    lh = fs * 1.5
    body, yy, geo = [], 104, {}
    for title, kv in sections:
        body.append(p(f"position:absolute;left:24px;top:{yy}px;font-family:{SANS};font-size:{fs}px;font-weight:700;color:#1F1F1F", "▾ " + e(title)))
        yy += lh + 6
        for k, v, c in kv:
            if k == "":
                # a payload shown alone: full width, wrapped the way DevTools wraps a long value
                room, segs, cur = w - 72, [], ""
                for ch in v:
                    if tw(cur + ch, fs) > room:
                        segs.append(cur)
                        cur = ""
                    cur += ch
                segs.append(cur)
                geo[k] = (y + yy, lh * len(segs))
                for sg in segs:
                    body.append(p(f"position:absolute;left:48px;top:{yy}px;width:{w - 72}px;height:{lh:.0f}px;line-height:{lh:.0f}px;font-family:{MONO};font-size:{fs}px;color:{c or '#1F1F1F'};white-space:pre", e(sg)))
                    yy += lh
                continue
            geo[k] = (y + yy, lh)
            body.append(f'<div style="position:absolute;left:48px;top:{yy}px;width:{w - 72}px;height:{lh:.0f}px;display:flex;flex-direction:row;gap:18px;align-items:center">'
                        + p(f"width:{int(w * 0.34)}px;flex:none;font-family:{MONO};font-size:{fs}px;font-weight:700;color:#5F6368;white-space:nowrap", e(k))
                        + p(f"flex:1;min-width:0;font-family:{MONO};font-size:{fs}px;color:{c or '#1F1F1F'};white-space:nowrap;overflow:hidden;text-overflow:ellipsis", e(v)) + '</div>')
            yy += lh
        yy += 14
    h = int(yy + 10)
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Network' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Network' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Network"))
    sub = "".join(p(f"font-family:{SANS};font-size:17px;line-height:44px;color:{'#1F1F1F' if t == 'Headers' else '#5F6368'};border-bottom:{'2px solid #1A73E8' if t == 'Headers' else '2px solid transparent'}", t) for t in ("Headers", "Payload", "Response"))
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="position:absolute;left:0;top:0;width:{w}px;height:48px;box-sizing:border-box;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>'
            f'<div style="position:absolute;left:0;top:48px;width:{w}px;height:46px;box-sizing:border-box;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:24px;padding:0 22px">'
            + p(f"font-family:{MONO};font-size:17px;line-height:44px;color:#1F1F1F;padding-right:16px;border-right:1px solid #DADCE0", e(name)) + sub + '</div>'
            + "".join(body) + '</div>'), h, geo


def shot_img(x, y, w, shot, crop, attrs="", shadow=True):
    h = int(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    sh = "box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12);" if shadow else ""
    return f'<img{attrs} src="{img_uri(os.path.join(SHOTS, shot + ".png"), crop)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;{sh}">', h


def logl(name, *needles, drop=("Cache ",)):
    """Lines of a dev server log segment that contain any needle (all lines when none), keeping their order."""
    out = []
    for l in RES["log"][name].split("\n"):
        if not l.strip() or any(d in l for d in drop):
            continue
        if not needles or any(n in l for n in needles):
            out.append(l)
    return out


def srow(l):
    k = "err" if l.lstrip().startswith("⨯") else ("dim" if l.startswith("menus.json") or l.strip().startswith("at ") else "out")
    return (k, l)


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
