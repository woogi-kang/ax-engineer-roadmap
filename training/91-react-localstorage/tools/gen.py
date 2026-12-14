"""Generates every slide of the deck "React 12: 새로고침해도 남기기 (useEffect와 localStorage)" (91) and slides/deck.json.

Story: 89 ended with a mini cafe whose cart lives in App (useState). Press F5 and the cart is empty. The deck opens there
(part 1), then learns the five lines of the browser's drawer, localStorage, in the Console (part 2: setItem, getItem,
removeItem, only strings, JSON.stringify and JSON.parse from 72, the Application tab), reviews the three shapes of
useEffect from 88 with real Console lines (part 3), and puts the drawer behind the cart (part 4): save with
useEffect(..., [cart]); then load. The class way (a second useEffect with [] that reads) is shown first, and with the
dev server's StrictMode it really erases the saved cart (the first pass of the save effect writes "[]" before the
second pass reads); the fix is the initial value function useState(() => ...). Part 5: [object Object], null from a key
that does not exist, a broken value (try/catch from 76), a typo in the key. Part 6: clearing, the search word kept too,
and what localStorage is not (not a server; fetch is the next chapter).

Every code box is the file after Prettier 3.8.1. Every browser picture is a real Chromium screenshot of that project served
by `npm run dev` (Vite, React 19.3.1, Tailwind 4.3.5) at localhost:5173; Console lines, localStorage values and the red-underline
messages (TypeScript 7.0.2 tsc) are what they reported (tools/out/res.json). Usage: python3 tools/gen.py slides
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
ST = RES["states"]
SH = {shot: v for s in ST.values() for shot, v in s["shots"].items()}
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
MAG, SLATE = "#A23B72", "#3F5873"
RC = "#087EA4"
MEM, DRAWER, EFF = BL, OR, GR      # memory (state) blue, drawer (localStorage) orange, effect green; error red
PRET = " 코드는 저장할 때 Prettier가 정리한 모양 그대로예요."
SHOT = " 브라우저 화면은 이 프로젝트를 npm run dev로 띄우고 실제 Chromium에서 버튼을 눌러 찍은 캡처예요(글꼴은 리눅스의 나눔고딕이라 수강생 화면과 조금 달라요)."
TSC = " 빨간 밑줄 메시지는 같은 파일을 TypeScript(tsc)로 검사한 실제 메시지이고, 말풍선 모양은 VS Code를 따라 그린 그림이에요."
CONS = " Console 줄은 그때 Chromium이 보낸 실제 메시지를 옮겨 그린 그림이에요."
APPT = " Application 탭 표는 그 화면에서 읽은 localStorage의 실제 값을 F12 모양으로 그린 그림이에요."
CLIP = " 긴 줄은 끝을 …로 줄여 보여 줘요."

exec(open(os.path.join(HERE, "base.py")).read())


def L(state, f="App.tsx", a=None, b=None):
    return ST[state]["files"][f].rstrip("\n").split("\n")[a:b]


def ed(state, f="App.tsx", left=96, top=196, w=1100, fs=22, a=None, b=None, **kw):
    lines = L(state, f, a, b)
    name = f.split("/")[-1]
    path = "my-cafe › src › " + " › ".join(f.split("/"))
    kw.setdefault("clip", True)
    kw.setdefault("min_fs", 17)
    return Ed(left, top, w, lines, fname=name, fs=fs, start=(a or 0) + 1, path=kw.pop("path", path), **kw)


def rng(state, f, start, end, extra=0):
    """Line range [a, b) from the first line containing `start` to the first line after it containing `end` (inclusive)."""
    src = ST[state]["files"][f].rstrip("\n").split("\n")
    a = next(i for i, l in enumerate(src) if start in l)
    b = next(i for i in range(a, len(src)) if end in src[i]) + 1 + extra
    return a, b


def edr(state, f, start, end, **kw):
    a, b = rng(state, f, start, end)
    return ed(state, f, a=a, b=b, **kw)


def dom(shot):
    return SH[shot]["dom"]


def bar(shot, word="장바구니"):
    return next(x["rect"] for x in dom(shot)["p"] if x["text"].startswith(word))


def fmt(text):
    n = text.count("%s")
    if not n:
        return text
    parts = text.split(" ")
    args, tpl = parts[-n:], " ".join(parts[:-n])
    for a in args:
        tpl = tpl.replace("%s", a, 1)
    return tpl


def con_rows(shot, state, f="App.tsx", limit=None):
    rows = []
    for c in SH[shot]["console"]:
        t = c["text"]
        if c["type"] in ("debug", "info", "reload") or t.startswith("%s\n\n%s"):
            continue
        if c["type"] == "pageerror":
            rows.append(("error", f"Uncaught {'SyntaxError' if 'valid JSON' in t else 'TypeError'}: {t}", ""))
        elif c["type"] == "warning":
            continue
        elif c["type"] == "error":
            rows.append(("error", fmt(t), ""))
        else:
            rows.append(("info", t, "App.tsx"))
    return rows[:limit] if limit else rows


def nbox(x, y, w, h, title, color, sub=None, order=None, tid=None, fs=30, attrs="", fill="#FFFFFF", subc=None):
    idt = f' id="{tid}"' if tid else ""
    at = (rise(order) if order else "") + attrs
    s = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;background:{fill};border:4px solid {color};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px">'
         + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{color};white-space:nowrap", title))
    if sub:
        s += p(f"font-family:{MONO};font-size:22px;color:{subc or SUB};white-space:nowrap", sub)
    return s + '</div>'


LIGHT = {"#2459C9": "#7FA6F2", "#1F8A4C": "#5BC48A", "#B26A00": "#E79A2C", "#A33131": "#F08A8A", "#A23B72": "#E27AB5", "#5A3BB8": "#B7A3F0", "#0F7C86": "#5CC8D2"}


def dtag(ed, i, text, color, order=None, size=24):
    """A leader label placed after line i of a dark editor, in a lighter color so it reads on the dark box."""
    x = ed.end(i) + 24
    room = ed.left + ed.w - 16 - x
    while size > 20 and tw(text, size) > room:
        size -= 1
    if tw(text, size) > room:
        print("WARN dtag overflow:", text)
    return tag(x, ed.cy(i), text, LIGHT.get(color, color), order, size, lead=False)


def squigly(ed, i, needle, nth=0, order=None):
    """VS Code's red wavy underline under `needle` (the nth time it appears) on line i, drawn on top of the code."""
    line = ed.lines[i]
    k = -1
    for _ in range(nth + 1):
        k = line.index(needle, k + 1)
    x = ed.cx(i, line[:k]) 
    w = tw(needle, ed.fs)
    y = ed.ly(i) + ed.fs * ed.lh - 6
    n = max(2, int(w / 8))
    d = "M%.0f,%.0f " % (x, y) + " ".join("q%.1f,%.1f %.1f,0" % (2, -4 if j % 2 == 0 else 4, 4) for j in range(n))
    return (f'<svg viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'<path d="{d}" fill="none" stroke="#F14C4C" stroke-width="2.5"/></svg>')


def label(x, y, text, color, order=None, size=26, mono=True, attrs="", bg="#F6F5F1"):
    at = (fade(order) if order else "") + attrs
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:4px 14px;border-radius:10px;background:{bg};font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, at)


SVG = '<svg{a} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible">{d}</svg>'


def repl(x, y, w, rows, fs=24, attrs="", title="Console"):
    """Chrome Console with typed lines: rows = (code, result). result None = null, '__undefined__' = undefined."""
    out = []
    for code, res in rows:
        out.append('<div style="padding:10px 18px;border-bottom:1px solid #E8EAED">'
                   + p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;color:#1F1F1F;word-break:break-all", '<span style="color:#1A73E8;font-weight:900">&gt;&#160;</span>' + e(code))
                   + _repl_res(res, fs) + '</div>')
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == title else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == title else '3px solid transparent'}", t) for t in ("Elements", "Console", "Application"))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>' + "".join(out) + '</div>')


def _repl_res(res, fs):
    if res == "__undefined__":
        t, c = "undefined", "#80868B"
    elif res is None:
        t, c = "null", "#80868B"
    elif isinstance(res, str):
        t, c = "'" + res + "'", "#C41A16"
    elif isinstance(res, (list, dict)):
        t, c = ("[{…}]" if isinstance(res, list) else "{…}"), "#1F1F1F"
    else:
        t, c = str(res), "#1C00CF"
    return p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;color:{c};word-break:break-all", '<span style="color:#80868B">&lt;&#160;</span>' + e(t))


def apptab(x, y, w, ls, fs=22, attrs="", hl=None, empty="저장된 값이 없어요"):
    """F12 Application tab > Local Storage as a key / value table (the real values of the shot)."""
    hdr = lambda t, ww: p(f"width:{ww}px;flex:none;font-family:{SANS};font-size:{fs - 3}px;font-weight:700;color:#5F6368;padding:8px 14px;box-sizing:border-box;border-right:1px solid #DADCE0", t)
    rows = []
    for k, v in ls.items():
        vv = v if len(v) < 60 else v[:57] + "…"
        bg = "background:#FFF4D6;" if hl == k else ""
        rows.append(f'<div style="display:flex;flex-direction:row;border-bottom:1px solid #E8EAED;{bg}">'
                    + p(f"width:200px;flex:none;font-family:{MONO};font-size:{fs}px;padding:10px 14px;box-sizing:border-box;color:#1F1F1F;border-right:1px solid #DADCE0", e(k))
                    + p(f"flex:1;font-family:{MONO};font-size:{fs}px;padding:10px 14px;color:#1F1F1F;word-break:break-all", e(vv)) + '</div>')
    if not rows:
        rows.append(p(f"font-family:{SANS};font-size:{fs}px;padding:18px 14px;color:#80868B", empty))
    tabs = "".join(p(f"font-family:{SANS};font-size:18px;line-height:46px;color:{'#1A73E8' if t == 'Application' else '#5F6368'};border-bottom:{'3px solid #1A73E8' if t == 'Application' else '3px solid transparent'}", t) for t in ("Elements", "Console", "Application"))
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;background:#FFFFFF;border-radius:12px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
            f'<div style="height:48px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:26px;padding:0 22px">{tabs}</div>'
            + p(f"font-family:{SANS};font-size:{fs - 3}px;color:#5F6368;padding:10px 14px;background:#F8F9FA;border-bottom:1px solid #DADCE0", "Storage › Local Storage › http://localhost:5173")
            + f'<div style="display:flex;flex-direction:row;background:#F1F3F4;border-bottom:1px solid #DADCE0">{hdr("Key", 200)}{hdr("Value", w - 200)}</div>'
            + "".join(rows) + '</div>')


def apph(ls, fs=22):
    return 48 + 42 + 40 + (sum(50 + (30 if len(v) > 32 else 0) for v in ls.values()) if ls else 62)




def drawer(x, y, w, rows, order=None, fs=26, title="localStorage", sub="localhost:5173", tid=None, ids=None, starts=None, attrs="", dark=False):
    """The browser's drawer: an orange object with a handle and key -> value rows. ids[k] names the value cell of row k so
    text() can change it; starts[k] is its first value (data-start)."""
    ids, starts = ids or {}, starts or {}
    bg, ink, sub_c, line = ("#2A2F3B", "#F6F5F1", "#BFC6D4", "#4A5262") if dark else ("#FFFFFF", INK, SUB, "#EFE6D6")
    at = (rise(order) if order else "") + attrs
    idt = f' id="{tid}"' if tid else ""
    out = (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;border-radius:18px;background:{bg};border:4px solid {DRAWER};overflow:hidden">'
           f'<div style="height:64px;background:{"#3A2F1E" if dark else "#FFF4E2"};display:flex;flex-direction:row;align-items:center;gap:16px;padding:0 24px;border-bottom:3px solid {DRAWER}">'
           f'<div style="width:56px;height:12px;border-radius:6px;background:{DRAWER};flex:none"></div>'
           + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{DRAWER};white-space:nowrap", e(title))
           + p(f"margin-left:auto;font-family:{SANS};font-size:{fs - 6}px;color:{sub_c};white-space:nowrap", e(sub)) + '</div>')
    for k, (key, val) in enumerate(rows):
        vid = f' id="{ids[k]}"' if k in ids else ""
        ds = f' data-start="{html.escape(starts[k])}"' if k in starts else ""
        out += (f'<div style="display:flex;flex-direction:row;align-items:center;gap:18px;padding:14px 24px;border-top:{"0" if k == 0 else "2px solid " + line}">'
                + p(f"flex:none;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{ink}", e(key))
                + p(f"flex:none;font-family:{SANS};font-size:{fs - 4}px;color:{sub_c}", "→")
                + p(f"flex:1;font-family:{MONO};font-size:{fs}px;font-weight:700;color:{DRAWER};word-break:break-all", e(val), vid + ds) + '</div>')
    return out + '</div>'


def drawer_h(rows, fs=26, w=600):
    h = 64 + 8
    for key, val in rows:
        room = w - 48 - tw(key, fs) - 60
        n = max(1, -(-int(tw(val, fs)) // max(1, int(room))))
        h += 28 + n * fs * 1.5 + 2
    return int(h)


def short(v, n=26):
    """A drawer value cut to n characters with … (the real value is longer)."""
    return v if len(v) <= n else v[:n - 1] + "…"


def devtools(x, y, w, h, ls, fs=24, hl=None, order=None, ids=None, attrs=""):
    """Chrome DevTools, Application panel: tabs, the Storage tree on the left with Local storage open, the key / value table.
    Returns (html, geometry dict with the centers of the Application tab, the tree item and each row)."""
    ids = ids or {}
    at = (rise(order) if order else "") + attrs
    side = 420
    g = {}
    tabs = ""
    tx = x + 22
    for t in ("Elements", "Console", "Sources", "Network", "Application"):
        on = t == "Application"
        tabs += p(f"font-family:{SANS};font-size:20px;line-height:50px;color:{'#1A73E8' if on else '#5F6368'};border-bottom:{'3px solid #1A73E8' if on else '3px solid transparent'};white-space:nowrap", t)
        g["tab_" + t] = (tx + tw(t, 20) * 0.92 / 2, y + 25)
        tx += tw(t, 20) * 0.92 + 30
    tree = [(0, "Application", False, True), (1, "Manifest", False, False), (0, "Storage", False, True), (1, "Local storage", False, True),
            (2, "http://localhost:5173", True, False), (1, "Session storage", False, False), (1, "IndexedDB", False, False), (1, "Cookies", False, False)]
    trows = ""
    for k, (d, t, sel, bold) in enumerate(tree):
        yy = 52 + 14 + k * 46
        trows += (f'<div style="position:absolute;left:0;top:{yy}px;width:{side}px;height:44px;{"background:#D3E3FD;" if sel else ""}display:flex;align-items:center;padding-left:{20 + d * 26}px;box-sizing:border-box">'
                  + p(f"font-family:{SANS};font-size:{fs - 4}px;font-weight:{700 if bold else 400};color:{'#1F1F1F' if sel or bold else '#5F6368'};white-space:nowrap", ("▾ " if bold and d < 2 else "") + e(t)) + '</div>')
        if t == "http://localhost:5173":
            g["tree_origin"] = (x + 20 + d * 26 + 120, y + yy + 22)
        if t == "Local storage":
            g["tree_ls"] = (x + 20 + d * 26 + 90, y + yy + 22)
    rows = ""
    ry = 52 + 52
    for k, (key, val) in enumerate(ls.items()):
        vid = f' id="{ids[key]}"' if key in ids else ""
        bg = "background:#FFF4D6;" if hl == key else ""
        rows += (f'<div{vid} style="display:flex;flex-direction:row;border-bottom:1px solid #E8EAED;{bg}">'
                 + p(f"width:200px;flex:none;font-family:{MONO};font-size:{fs}px;padding:12px 16px;box-sizing:border-box;color:#1F1F1F;border-right:1px solid #DADCE0", e(key))
                 + p(f"flex:1;font-family:{MONO};font-size:{fs}px;padding:12px 16px;color:#1F1F1F;word-break:break-all", e(val)) + '</div>')
        g["row_" + key] = (x + side + 100, y + ry + 26)
        ry += 54 + (int(tw(val, fs)) // max(1, (w - side - 232))) * int(fs * 1.4)
    hdr = lambda t, ww: p(f"width:{ww}px;flex:none;font-family:{SANS};font-size:{fs - 4}px;font-weight:700;color:#5F6368;padding:12px 16px;box-sizing:border-box;border-right:1px solid #DADCE0", t)
    out = (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 2px 0 #D9D6CE, 0 18px 40px rgba(29,35,48,0.12)">'
           f'<div style="position:absolute;left:0;top:0;width:{w}px;height:52px;background:#F1F3F4;border-bottom:1px solid #DADCE0;display:flex;flex-direction:row;gap:30px;padding:0 22px;box-sizing:border-box">{tabs}</div>'
           f'<div style="position:absolute;left:0;top:52px;width:{side}px;height:{h - 52}px;background:#F8F9FA;border-right:1px solid #DADCE0">{trows.replace("top:" , "top:")}</div>'
           f'<div style="position:absolute;left:{side}px;top:52px;width:{w - side}px">'
           f'<div style="display:flex;flex-direction:row;background:#F1F3F4;border-bottom:1px solid #DADCE0">{hdr("Key", 200)}{hdr("Value", w - side - 200)}</div>{rows}</div></div>')
    return out, g


def repl_h(rows, fs=24, w=1100):
    h = 48
    room = w - 36 - fs * 1.2
    for code, res in rows:
        n = max(1, -(-int(tw(code, fs)) // int(room)))
        h += 21 + (n + 1) * fs * 1.45
    return int(h)


def repl_row_y(rows, k, fs=24, w=1100):
    """y (from the panel top) of the result line of row k."""
    return repl_h(rows[:k + 1], fs, w) - 10 - fs * 1.45 / 2


def keycap(x, y, k, order=None, size=34, attrs=""):
    at = (fade(order) if order else "") + attrs
    return (f'<span{at} style="position:absolute;left:{x}px;top:{y}px;display:inline-block;font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.2;color:{INK};'
            f'background:#FFFFFF;border:2px solid #C9CED8;border-bottom-width:6px;border-radius:12px;padding:8px 20px;white-space:nowrap">{e(k)}</span>')


exec(open(os.path.join(HERE, "slides.py")).read())
exec(open(os.path.join(HERE, "slides2.py")).read())
