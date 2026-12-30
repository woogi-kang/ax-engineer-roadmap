"""Generates every slide of the list comprehension deck (23) and slides/deck.json.

Story: keeps writing in basics.ipynb from chapters 12-22. Starts from the long for-and-append block and the nested
map/lambda of chapter 21, moves the value, the for and the if into the brackets, then the three ways side by side,
reading order, an if at the end (keep), an if-else in front (change), strings, range, tuples, dictionary and set
comprehensions, sum, max and sorted with comprehensions, and when a plain for reads better (a nested comprehension is
shown for reading only). Part 5 collects the usual errors, and part 6 makes an order summary, a new price list and a score sheet
for the stationery shop used across the Python course.
Every cell and output comes from tools/demo.sh (tools/run_nb.py runs the cells with the project kernel).

Layout rules (2026-11-08 remake, from the Stageshow skill: github.com/benjitaylor/skills):
1. one focal object per slide (a notebook cell at 30px or one dark code strip); the rest small and quiet
2. terms are labelled on the code line or the picture with leader tags, not in separate cards
3. say it once: what the speaker notes say does not repeat in cards
4. no empty bands: the focal object grows, or the payoff gets the room
5. values move instead of swapping (fly), and a fix is the wrong line struck through beside the right one
Highlights come from tools/HIGHLIGHT.md, as many kinds as fit: slam and shine on the cover, staggered rows (delay), line tint,
line spotlight, fly, spotlight, pen ring/underline/box, shake on a failure, code morph, zoom, paired colors (mark),
count-up, run band. No typing effect.
Usage: python3 tools/gen.py slides
"""

import html, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import (spot, spot_off, cursor, cursor_off, ring, box, underline, lspot, lspot_off, run, run_off, zoom, zoom_off,
                       shine, shake, SLAM, COUNT, MARK, DELAY, MORPH, MORPH_FROM, tok)

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
JP = "#B8560F"          # Jupyter, same as chapters 09 and 10
SEL = "#2F7DE1"         # selected cell bar, like VS Code's focus color
NB = "basics.ipynb"
K1, K1BG = "#1E5FA8", "#E5EEF8"
K2, K2BG = "#A0620A", "#F7EEDD"
K3, K3BG = TEAL, "#E2F2F3"
K4, K4BG = "#A23B72", "#F6E7EF"
K5, K5BG = RED, "#F8E6E6"
K6, K6BG = PUR, "#ECE7F8"
GRBG = "#E6F4EC"
CV, CF, CI, CK = "#B8E8BE", "#8FD8DE", "#F2A0A0", "#E3B877"   # value, for, if, key colors on dark strips
LV, LF, LI = GR, TEAL, RED                                     # same parts on light ground
W_ = "#E6E9EF"
DARK = "#252B36"


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


ORDER, SECTIONS = [], {}


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    ORDER.append(sid)
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade", bg="#F6F5F1"):
    return f'<section id="{sid}" data-transition="{transition}" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">'


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


def caption(text, top=950, order=None):
    at = f' data-build-in="rise order {order}"' if order else ' data-build-in="rise"'
    return p(f"position:absolute;left:96px;top:{top}px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{INK}", text, ' id="caption"' + at)


def num(i, color, size=40):
    return p(f"width:{size + 16}px;height:{size + 16}px;flex:none;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * 0.6:.0f}px;font-weight:900;line-height:{size + 16}px;text-align:center", str(i))


def kbd(text, size=30):
    caps = [p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.2;white-space:nowrap;color:{INK};background:#FFFFFF;border:2px solid #C9CED8;border-bottom-width:5px;border-radius:10px;padding:6px 14px", e(k)) for k in text.split("+")]
    plus = p(f"font-size:{size * 0.8:.0f}px;font-weight:700;color:{GRAY}", "+")
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px">' + plus.join(caps) + '</div>'


def arrow(w=60, color="#C9CED8", attrs="", style=""):
    return f'<x-shape{attrs} kind="arrow-right" style="width:{w}px;height:30px;flex:none;background:{color};{style}"></x-shape>'


def tf(v, size=28):
    c, bg = (GR, GRBG) if v == "True" else (RED, K5BG)
    return p(f"display:inline-block;font-family:{MONO};font-size:{size}px;font-weight:700;color:{c};background:{bg};border-radius:10px;padding:2px 14px;white-space:nowrap", v)


# ---------- notebook cell, drawn at CFS[0] px ----------
CFS = [30]
HL = {"run": "rgba(31,138,76,0.16)", "skip": "rgba(106,113,128,0.20)", "err": "rgba(163,49,49,0.14)", "mark": "rgba(36,89,201,0.14)"}
HLT = {"run": GR, "skip": GRAY, "err": RED, "mark": BL}


def LH():
    return CFS[0] * 1.45


def cell(c, left, top, w, sel=None, attrs=""):
    """c: dict(id, lines, n, out, err). Same look as chapters 12-22, code at CFS[0] px."""
    fs, lines, n = CFS[0], c.get("lines", [""]), c.get("n")
    chosen = sel == c["id"]
    o = [f'<div id="{c["id"]}"{attrs or c.get("attrs", "")} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:column;gap:10px">']
    bar = f'<div style="width:7px;flex:none;border-radius:4px;background:{SEL if chosen else "transparent"}"></div>'
    gutter = p(f"width:58px;flex:none;font-family:{MONO};font-size:22px;color:{GRAY};text-align:right;padding-top:12px", f"[{n}]" if n else "[ ]")
    txt = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{INK}", e(l) if l else "&#160;") for l in lines)
    tg = p(f"position:absolute;right:14px;bottom:8px;font-size:18px;color:{GRAY}", "Python")
    bx = f'<div style="flex:1;position:relative;background:#FFFFFF;border:2px solid {LINE};border-radius:10px;padding:8px 18px 8px;display:flex;flex-direction:column">{txt}{tg}</div>'
    o.append(f'<div style="display:flex;flex-direction:row;gap:10px;align-items:stretch">{bar}{gutter}{bx}</div>')
    if c.get("out"):
        col = lambda l: RED if c.get("err") and re.match(r"[A-Za-z]+(Error|Interrupt)", l) else INK
        o.append("".join(p(f"margin-left:85px;padding:0 20px;font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{col(l)}", e(l) if l else "&#160;") for l in c["out"]))
    o.append('</div>')
    return o


def hl(left, top, w, i, n=1, kind="run", order=1, tag=None):
    """Tints code lines i..i+n-1 of a cell drawn by cell(c, left, top, w). tag: a word at the right end of the tint."""
    y = top + 10 + i * LH()
    at = f' data-build-in="fade order {order}"' if order else ""
    t = p(f"position:absolute;right:110px;top:0;font-size:22px;font-weight:700;line-height:{LH():.0f}px;color:{HLT[kind]}", e(tag)) if tag else ""
    return f'<div{at} style="position:absolute;left:{left + 87}px;top:{y:.0f}px;width:{w - 89}px;height:{n * LH():.0f}px;background:{HL[kind]};border-radius:6px">{t}</div>'


def ly(top, i):
    """Centre y of code line i in a cell drawn at top."""
    return top + 10 + i * LH() + LH() / 2


def oy(top, n, j):
    """Centre y of output line j in a cell with n code lines."""
    return top + 20 + n * LH() + 10 + j * (LH() + 10) + LH() / 2


def tw(s, fs=None):
    """Rendered width of a code string: Hangul is about one em, the rest 0.6 em."""
    fs = fs or CFS[0]
    return sum(fs * (1.0 if '가' <= ch <= '힣' else 0.6) for ch in s)


def cx(left, s, out=False):
    """x where character s starts in a cell at left (code or output line)."""
    return left + (87 + 18 if not out else 85 + 20) + tw(s)


def tx(left, lines, gap=36, out=False):
    """x just right of the longest of the given lines inside a cell at left."""
    return int(max(cx(left, l, out) for l in lines) + gap)


def tag(x, y, text, color, order=None, size=30, lead=True, anim="fade", w=None):
    """A leader label: '← text' centred on y. No box."""
    at = f' data-build-in="{anim} order {order}"' if order else ""
    ws = f"width:{w}px;white-space:normal;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y - size * 0.725:.0f}px;{ws}font-size:{size}px;font-weight:700;line-height:1.45;color:{color}", ("← " if lead else "") + e(text), at)


def fix(left, top, bad, good, order, size=32, w=1728):
    """The wrong line struck through, an arrow, the right line."""
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:row;align-items:center;gap:22px">'
            + p(f"font-size:{size}px;font-weight:900;color:{RED}", "✕")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + arrow(70)
            + p(f"font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:{GRBG};border:3px solid {GR};border-radius:14px;padding:6px 20px;white-space:pre", e(good)) + '</div>')


def plain_rows(left, top, w, rows, widths, order0=1, rh=76, head_=None, fs=30, mono_cols=(), hi=None, ids=None):
    """A light table: gray header over a dark rule, rows split by thin rules, no boxes.
    hi: (row, color) to give one row a tinted fill. ids: element id per row."""
    o = []
    y = top
    if head_:
        o.append(f'<div data-build-in="fade order {order0}" style="position:absolute;left:{left}px;top:{y}px;width:{w}px;height:50px;display:flex;flex-direction:row;gap:20px;border-bottom:3px solid {INK}">'
                 + "".join(p(f"width:{cw}px;flex:none;font-family:{MONO if (k in mono_cols and c.isascii()) else SANS};font-size:24px;font-weight:700;color:{GRAY};white-space:nowrap", e(c)) for k, (c, cw) in enumerate(zip(head_, widths))) + '</div>')
        y += 58
    for i, r in enumerate(rows):
        cells_ = ""
        for k, (c, cw) in enumerate(zip(r, widths)):
            if c in ("True", "False"):
                cells_ += f'<div style="width:{cw}px;flex:none">{tf(c, fs - 2)}</div>'
            else:
                cells_ += p(f"width:{cw}px;flex:none;font-family:{MONO if k in mono_cols else SANS};font-size:{fs}px;font-weight:700;color:{INK};white-space:pre", e(c))
        idt = f' id="{ids[i]}"' if ids else ""
        o.append(f'<div{idt} data-build-in="rise order {order0 + i}" style="position:absolute;left:{left}px;top:{y + i * rh}px;width:{w}px;height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:20px;border-bottom:2px solid {LINE}">{cells_}</div>')
    return o


# ---------- dark code strips ----------
def seg(parts, size=40):
    """Spans in one line: parts = [(text, color), ...] or (text, color, attrs) for a piece that animates on its own."""
    sp = []
    for pt in parts:
        t, c = pt[0], pt[1]
        a = pt[2] if len(pt) > 2 else ""
        sp.append(f'<span{a} style="display:inline-block;color:{c}">{e(t).replace(" ", "&#160;")}</span>')
    return p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.5;color:{W_};white-space:pre", "".join(sp))


def strip(left, top, w, h, lines, attrs="", pad=48, center=False):
    jc = "center" if center else "flex-start"
    return (f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{DARK};border-radius:22px;padding:0 {pad}px;display:flex;flex-direction:column;justify-content:center;align-items:{jc}">'
            + "".join(lines) + '</div>')


def boxes(items, left, top, w=170, h=90, color=GRAY, bg="#F1F0EC", on=True, fs=32, gap=12, ids=None, attrs=None, struck=()):
    """Values in a row of boxes. ids and attrs: one per box (for fly)."""
    o = []
    for i, it in enumerate(items):
        idt = f' id="{ids[i]}"' if ids else ""
        at = attrs[i] if attrs else ""
        st = i in struck
        o.append(p(f"position:absolute;left:{left + i * (w + gap)}px;top:{top}px;width:{w}px;height:{h}px;border-radius:14px;border:3px {'dashed' if st else 'solid'} {('#C9CED8' if st else color) if on else LINE};"
                   f"background:{CARD if st else (bg if on else CARD)};font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:{h - 6}px;text-align:center;color:{'#B4B9C3' if st else INK};white-space:pre{';text-decoration:line-through' if st else ''}", e(it), idt + at))
    return o


def chip(text, color, bg, fs=32, attrs=""):
    return p(f"display:inline-block;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.2;color:{INK};background:{bg};border:3px solid {color};border-radius:999px;padding:6px 22px;white-space:pre", e(text), attrs)


def lockers(pairs, left, top, w=260, h=170, color=K1, bg=K1BG, attrs="", fs=36, kfs=26, gap=14):
    """A dictionary as lockers: key on the door band, value inside (same picture as chapter 15)."""
    o = [f'<div{attrs} style="position:absolute;left:{left}px;top:{top}px;display:flex;flex-direction:row;gap:{gap}px">']
    for k, v in pairs:
        o.append(f'<div style="width:{w}px;height:{h}px;flex:none;border-radius:14px;border:3px solid {color};background:{bg};display:flex;flex-direction:column;overflow:hidden">'
                 + p(f"height:{kfs + 26}px;flex:none;background:{color};color:#FFFFFF;font-family:{MONO};font-size:{kfs}px;font-weight:700;line-height:{kfs + 26}px;text-align:center;white-space:pre", e(k))
                 + '<div style="flex:1;display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:{fs}px;font-weight:700;color:{INK};white-space:pre", e(v)) + '</div></div>')
    o.append('</div>')
    return "".join(o)


EB1 = "1. 왜 필요한가"
EB2 = "2. 만들기와 고르기"
EB3 = "3. 여러 데이터에 쓰기"
EB4 = "4. 함수와 함께 쓰기"
EB5 = "5. 오류와 함정"
EB6 = "6. 실습"
PR4 = "prices = [4500, 5000, 6500, 3000]"
NEWK = " 이 파트는 새 커널에서 실행해서 셀 번호가 [1]부터예요."


def fly(order, src, extra=""):
    return f' data-build-in="fly order {order}" data-from="{src}"{extra}'


def fade(order):
    return f' data-build-in="fade order {order}"'


def rise(order):
    return f' data-build-in="rise order {order}"'


def label(x, y, text, color, size=28, attrs="", mono=False):
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.3;color:{color};white-space:nowrap", e(text), attrs)


def reading(x, y, text, color, order, size=32):
    """One plain line that says how to read an error. No box."""
    return p(f"position:absolute;left:{x}px;top:{y}px;width:1728px;font-size:{size}px;font-weight:700;line-height:1.4;color:{color}", e(text), rise(order))


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 보충 학습 자료</p>',
       f'<h1{SLAM(1)} style="font-size:92px;font-weight:900;line-height:1.1;color:#F6F5F1">리스트<br>컴프리헨션</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">값을 바꾸고 고르는 for 문을<br>대괄호 한 줄로 쓰기</p>',
       f'<div id="cov-code" style="position:absolute;left:900px;top:300px;width:900px;height:480px;background:{DARK};border-radius:24px;padding:44px 48px;display:flex;flex-direction:column;justify-content:center;gap:16px">']
for line, c in [(PR4, W_), ("", W_), ("[p + 500 for p in prices]", CF), ("# [5000, 5500, 7000, 3500]", "#9AA1AE"), ("", W_), ("[p for p in prices if p >= 5000]", CK), ("# [5000, 6500]", "#9AA1AE")]:
    cov.append(p(f"font-family:{MONO};font-size:30px;font-weight:700;line-height:1.45;color:{c};white-space:pre", e(line) if line else "&#160;"))
cov.append('</div>')
cov.append(shine(2, "cov-code"))
W("cover", cov, "10강에서 map과 filter로 하던 일을 대괄호 안에 한 줄로 적는 문법을 배워요. 이름은 리스트 컴프리헨션이에요. lambda를 쓰지 않아서 for 문처럼 읽을 수 있고, 다른 사람이 쓴 파이썬 코드에도 자주 나와요. 딕셔너리와 집합도 같은 방법으로 만들고, 만든 리스트는 11강의 sorted, max에 넘겨요. 예제에는 온라인 문구 쇼핑몰의 가격, 주문, 재고 데이터를 써요.", ("intro", "들어가기"))
ORDER.append("toc")

# ---------- ready ----------
o = [sec("ready")] + head("들어가기", "11강에서 이어서 해요", JP)
for i, (a_, b_) in enumerate([("리스트, 튜플, for, append, join", "2강"), ("딕셔너리 items(), 집합", "4, 5강"), ("if, 한 줄 if else", "6강"), ("range()", "7강"), ("lambda, map, filter, key=", "10, 11강")]):
    o.append(f'<div data-build-in="rise order 1"{DELAY(i * 90)} style="position:absolute;left:96px;top:{220 + i * 120}px;width:800px;height:104px;display:flex;flex-direction:row;gap:24px;align-items:center;border-bottom:2px solid {LINE}">'
             + f'<x-icon name="CheckCircle" style="width:48px;height:48px;color:{GR}"></x-icon>'
             + p(f"flex:1;font-size:34px;font-weight:700;color:{INK}", e(a_))
             + p(f"font-size:30px;font-weight:700;color:{GRAY}", e(b_)) + '</div>')
o.append(p(f"position:absolute;left:1000px;top:246px;font-size:36px;font-weight:700;color:{JP}", "노트북 다시 열기", rise(2)))
steps_ = [p(f"font-size:32px;color:{INK}", "VS Code로 hello-uv 폴더 열기"),
          p(f"font-size:32px;color:{INK}", "탐색기에서") + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{JP}", NB) + p(f"font-size:32px;color:{INK}", "열기"),
          p(f"font-size:32px;color:{INK}", "오른쪽 위 커널이 .venv인지 확인"),
          p(f"font-size:32px;color:{INK}", "셀에 적고") + kbd("Shift+Enter", 26) + p(f"font-size:32px;color:{INK}", "로 실행")]
for i, inner in enumerate(steps_):
    o.append(f'<div data-build-in="rise order 2"{DELAY(90 + i * 90)} style="position:absolute;left:1000px;top:{342 + i * 120}px;width:824px;height:104px;display:flex;flex-direction:row;align-items:center;gap:18px">' + num(i + 1, JP) + inner + '</div>')
o.append(caption("기억나지 않는 내용이 있으면 왼쪽에 적힌 강의를 먼저 다시 보세요.", 880, 3))
W("ready", o, "1강부터 쓰던 basics.ipynb에 이어서 적어요. 터미널과 Git 10강에서 만든 hello-uv 폴더를 VS Code로 열고 노트북을 열어요. 2강의 for와 append, 6강의 if와 한 줄 if else, 7강의 range를 이번에는 대괄호 안에 적어요. 10강의 map, filter와 비교하고, 만든 리스트는 11강의 sorted, max에 넘겨요. 슬라이드의 출력은 tools/demo.sh가 hello-uv 커널에서 같은 셀을 실제로 실행한 결과예요. 셀 번호는 파트마다 [1]부터 다시 시작해요.")

# ---------- part 1 ----------
o = [sec("c-why")] + head(EB1, "for는 길고, map은 lambda까지 읽어야 해요", K1)
T, FW = 210, 1180
WHY = ["prices = [4500, 5000, 6500]", "up = []", "for p in prices:", "    up.append(p + 500)", "print(up)", "print(list(map(lambda p: p + 500, prices)))"]
o += cell({"id": "c-why1", "lines": WHY, "n": 1, "out": ["[5000, 5500, 7000]", "[5000, 5500, 7000]"]}, 96, T, FW, sel="c-why1")
TX = 96 + FW + 30
o.append(hl(96, T, FW, 1, 3, "mark", 1)); o.append(tag(TX, ly(T, 2), "세 줄을 매번 적어요", BL, 1))
o.append(hl(96, T, FW, 5, 1, "skip", 2)); o.append(tag(TX, ly(T, 5), "괄호 안쪽부터 읽어야 해요", GRAY, 2))
o.append(strip(96, 720, 1728, 170, [seg([("[", W_), ("p + 500", CV), (" ", W_), ("for p in prices", CF), ("]", W_)], 56)], rise(3), 60))
o.append(p(f"position:absolute;left:1066px;top:776px;font-size:32px;font-weight:700;line-height:1.8;color:{W_};white-space:nowrap", "← 한 줄이고 for처럼 읽어요", rise(3)))
W("c-why", o, "10강에서처럼 모든 가격에 500원을 더하는 코드예요. for로 쓰면 읽기는 쉽지만 빈 리스트, for, append 세 줄을 매번 적어야 해요. map으로 쓰면 한 줄이지만 list 안에 map이 있고 그 안에 lambda가 있어서, 안쪽부터 차례로 읽어야 해요. 맨 아래처럼 대괄호 안에 for를 넣으면 한 줄로 쓰면서도 for 문처럼 읽을 수 있어요. 이 문법이 리스트 컴프리헨션이에요." + NEWK, ("p1", "왜 필요한가"))

o = [sec("c-big")] + head(EB1, "for의 세 부분을 대괄호 안으로 옮겨 적어요", K1)
o.append(label(96, 206, "for로 쓰면", GRAY, 30))
o.append(label(916, 206, "컴프리헨션으로 쓰면", K1, 30))
FS = 44
o.append(strip(96, 260, 780, 560, [seg([("up = []", W_)], FS), seg([("for p in prices:", CF, ' id="cb-f"')], FS), seg([("    ", W_), ("if p >= 5000:", CI, ' id="cb-i"')], FS),
                                    seg([("        up.append(", W_), ("p + 500", CV, ' id="cb-v"'), (")", W_)], FS)], "", 48))
FS2 = 48
o.append(strip(916, 260, 908, 560, [seg([("up = [", W_), ("p + 500", CV, ' id="cc-v"' + fly(1, "cb-v"))], FS2),
                                     seg([("      ", W_), ("for p in prices", CF, ' id="cc-f"' + fly(2, "cb-f"))], FS2),
                                     seg([("      ", W_), ("if p >= 5000", CI, ' id="cc-i"' + fly(3, "cb-i")), ("]", W_, fade(3))], FS2)], "", 48))
TXB = 916 + 48 + 21 * FS2 * 0.6 + 40
YB = 260 + 280 - 1.5 * FS2 * 1.5   # centre of the first of three lines
for k, (t, c) in enumerate([("① 넣을 값", CV), ("② 꺼내기", CF), ("③ 고르기", CI)]):
    o.append(tag(TXB, YB + FS2 * 1.5 * (k + 0.5), t, c, k + 1, 28))
o.append(caption("대괄호를 쓰면 빈 리스트와 append가 필요 없어요. 콜론도 빼요.", 900, 4))
W("c-big", o, "for 문의 세 부분을 대괄호 안으로 옮기면 컴프리헨션이 돼요. 초록색은 append 괄호 안에 있던 넣을 값, 청록색은 값을 하나씩 꺼내는 for, 빨간색은 값을 고르는 if예요. 넣을 값을 맨 앞에 적고, 그 뒤에 for와 if를 콜론 없이 이어 적어요. 대괄호를 쓰면 새 리스트가 만들어지기 때문에 빈 리스트와 append는 적지 않아요. if는 값을 고를 때만 적어요. 보통은 한 줄로 적는데, 그림에서는 구분하기 쉽게 세 줄로 나눴어요.")

o = [sec("c-min")] + head(EB1, "가장 짧은 컴프리헨션: 값마다 10 더하기", K1)
T = 210
o += cell({"id": "c-min1", "lines": ["numbers = [1, 2, 3]", "print([x + 10 for x in numbers])"], "n": 2, "out": ["[11, 12, 13]"]}, 96, T, 1728, sel="c-min1")
o.append(tag(tx(96, ["[11, 12, 13]"], out=True), oy(T, 2, 0), "10강의 list(map(lambda x: x + 10, numbers))와 같아요", GRAY, 5, 28))
BY, BW, BH = 540, 210, 190
o.append(label(96, BY - 56, "numbers", GRAY, 30, "", True))
o += boxes(["1", "2", "3"], 96, BY, BW, BH, GRAY, "#F1F0EC", True, 72, 20, ids=["cm-a", "cm-b", "cm-c"])
o.append(p(f"position:absolute;left:836px;top:{BY + 50}px;width:248px;text-align:center;font-family:{MONO};font-size:36px;font-weight:700;color:{LV}", "x + 10", fade(1)))
o.append(arrow(200, LV, fade(1), f"position:absolute;left:860px;top:{BY + 110}px"))
o.append(label(1124, BY - 56, "새 리스트", K1, 30))
o += boxes(["11", "12", "13"], 1124, BY, BW, BH, K1, K1BG, True, 72, 20, ids=["cm-x", "cm-y", "cm-z"], attrs=[fly(2, "cm-a"), fly(3, "cm-b"), fly(4, "cm-c")])
o.append(caption("[넣을 값 for 이름 in 리스트]는 값마다 계산해서 새 리스트를 만들어요.", 860, 5))
W("c-min", o, "numbers에서 x를 하나씩 꺼내 x + 10을 계산하고, 그 값을 모아 새 리스트를 만들어요. 그림처럼 1은 11, 2는 12, 3은 13이 돼요. 10강에서는 list(map(lambda x: x + 10, numbers))라고 적어서 같은 결과를 얻었어요. 컴프리헨션에서는 list, map, lambda를 적지 않아서 읽을 부분이 줄었어요.")

# ---------- part 2 ----------
o = [sec("b-three")] + head(EB2, "for, map, 컴프리헨션 비교", K2)
T, FW = 206, 1100
CFS[0] = 32
B3 = [PR4, "up = []", "for p in prices:", "    up.append(p + 500)", "print(up)", "print(list(map(lambda p: p + 500, prices)))", "print([p + 500 for p in prices])"]
o += cell({"id": "c-b1", "lines": B3, "n": 1, "out": ["[5000, 5500, 7000, 3500]"] * 3}, 96, T, FW, sel="c-b1")
TX = 96 + FW + 30
CB = (96 + 87, T, FW - 87, 10 + 7 * LH() + 8)   # the code box of the cell
for k, (i, n, t, c) in enumerate([(1, 3, "2강의 for, 세 줄", BL), (5, 1, "10강의 map과 lambda", GRAY), (6, 1, "컴프리헨션, 한 줄", GR)]):
    o.append(lspot(k + 1, *CB, T + 10 + i * LH(), n * LH(), bar=c))
    o.append(tag(TX, ly(T, i + (n - 1) / 2), t, c, k + 1))
o.append(lspot_off(4))
OX, OW = 96 + 85 + 20, tw("[5000, 5500, 7000, 3500]")
o.append(box(4, OX - 16, oy(T, 7, 0) - LH() / 2 - 6, OW + 32, oy(T, 7, 2) - oy(T, 7, 0) + LH() + 12, OR, 5, 12))
o.append(tag(OX + OW + 50, oy(T, 7, 1), "세 방법의 결과가 같아요", OR, 4))
o.append(caption("새 리스트를 만들 때는 컴프리헨션을 자주 써요.", 950, 5))
CFS[0] = 30
W("b-three", o, "1파트의 가격 목록에 3000원을 하나 더 넣고, 500원씩 올린 리스트를 for, map, 컴프리헨션으로 만들었어요. for는 세 줄이에요. map은 한 줄이지만 lambda를 읽어야 하고, 컴프리헨션은 lambda 없이 한 줄이에요. 셋 다 새 리스트를 만들고 prices는 바꾸지 않아요. 다른 사람의 코드에서도 컴프리헨션을 자주 만나게 되니 읽는 방법도 익혀 두세요." + NEWK, ("p2", "만들기와 고르기"))

o = [sec("b-read")] + head(EB2, "읽는 순서: 뒤의 for 먼저, 앞의 값은 그다음", K2)
FS, X0 = 64, 96 + 64
o.append(strip(96, 206, 1728, 170, [seg([("[", W_), ("p + 500", CV), (" ", W_), ("for p in prices", CF), ("]", W_)], FS)], "", 64))
cw = FS * 0.6
o.append(underline(1, X0 + 9 * cw, X0 + 24 * cw, 336, CF, 6))
o.append(label(X0 + 9 * cw, 396, "① p를 하나 꺼내요", LF, 32, fade(1)))
o.append(underline(2, X0 + 1 * cw, X0 + 8 * cw, 336, CV, 6))
o.append(label(X0, 396, "② 계산해서 모아요", LV, 32, fade(2)))
o += plain_rows(96, 530, 1728, [("4500", "5000", "[5000]"), ("5000", "5500", "[5000, 5500]"), ("6500", "7000", "[5000, 5500, 7000]"), ("3000", "3500", "[5000, 5500, 7000, 3500]")],
                [300, 300, 1068], 3, 80, ("꺼낸 p", "p + 500", "모인 리스트"), 34, (0, 1, 2))
W("b-read", o, "컴프리헨션을 적을 때는 넣을 값이 맨 앞이지만, 실행할 때는 뒤의 for에서 p를 꺼내는 일이 먼저예요. 꺼낸 p로 앞의 p + 500을 계산해 리스트에 넣어요. 표를 보면 4500을 꺼냈을 때 5000이 들어가고, 5000을 꺼냈을 때 5500이 들어가요. 네 값을 다 꺼내면 리스트가 완성돼요. 처음에는 for 부분을 먼저 읽고, 앞으로 돌아와 무엇을 모으는지 확인하세요.")

o = [sec("b-filter")] + head(EB2, "뒤에 if를 적으면 조건에 맞는 값만 모아요", K2)
T, FW = 200, 1180
BF = ["big = []", "for p in prices:", "    if p >= 5000:", "        big.append(p)", "print(big)", "print(list(filter(lambda p: p >= 5000, prices)))", "print([p for p in prices if p >= 5000])"]
o += cell({"id": "c-b2", "lines": BF, "n": 2, "out": ["[5000, 6500]"] * 3}, 96, T, FW, sel="c-b2")
TX = 96 + FW + 30
o.append(hl(96, T, FW, 0, 4, "mark", 1)); o.append(tag(TX, ly(T, 1.5), "6강의 for와 if", BL, 1))
o.append(hl(96, T, FW, 5, 1, "skip", 2)); o.append(tag(TX, ly(T, 5), "10강의 filter", GRAY, 2))
o.append(hl(96, T, FW, 6, 1, "run", 3)); o.append(tag(TX, ly(T, 6), "if를 뒤에 적어요", GR, 3))
FS, X0 = 46, 96 + 56
cw = FS * 0.6
o.append(strip(96, 770, 1728, 150, [seg([("[", W_), ("p", CV), (" ", W_), ("for p in prices", CF), (" ", W_), ("if p >= 5000", CI), ("]", W_)], FS)], rise(4), 56))
o.append(underline(5, X0 + cw, X0 + 2 * cw, 878, CV, 6))
o.append(underline(5, X0 + 19 * cw, X0 + 31 * cw, 878, CI, 6))
o.append(p(f"position:absolute;left:{X0 + 33 * cw + 30:.0f}px;top:810px;font-size:30px;font-weight:700;line-height:1.45;color:{W_};white-space:nowrap", "← 조건이 True인 p만 그대로 모아요", fade(5)))
W("b-filter", o, "for 뒤에 if를 적으면 조건이 True인 값만 모아요. 6강에서는 for 안에 if를 넣어서 값을 골랐고, 10강에서는 filter를 썼어요. 여기서는 값을 바꾸지 않고 고르기만 하니까 넣을 값 자리에 p를 그대로 적어요. p for p in에서 앞의 p는 리스트에 넣을 값이고, 뒤의 p는 prices에서 꺼낸 값에 붙인 이름이에요. 세 방법 모두 [5000, 6500]이 나와요.")

o = [sec("b-both")] + head(EB2, "고르기와 바꾸기를 한 번에 하기", K2)
T = 200
CFS[0] = 28
o += cell({"id": "c-b3", "lines": ["print([p * 9 // 10 for p in prices if p >= 5000])", "print(list(map(lambda p: p * 9 // 10, filter(lambda p: p >= 5000, prices))))"], "n": 3, "out": ["[4500, 5850]", "[4500, 5850]"]}, 96, T, 1728, sel="c-b3")
o.append(hl(96, T, 1728, 0, 1, "run", 1, "컴프리헨션"))
o.append(hl(96, T, 1728, 1, 1, "skip", 2, "10강의 map, filter"))
CFS[0] = 30
BX, BY, BW = 96, 470, 190
o += boxes(["4500", "5000", "6500", "3000"], BX, BY, BW, 100, GRAY, "#F1F0EC", True, 34, 14, ids=["bb-0", "bb-1", "bb-2", "bb-3"], attrs=[fade(3)] * 4)
o.append(p(f"position:absolute;left:{BX}px;top:{BY + 128}px;width:{4 * BW + 42}px;height:84px;border-radius:18px;background:{LI};color:#FFFFFF;font-family:{MONO};font-size:32px;font-weight:700;line-height:84px;text-align:center", "if p >= 5000", fade(3)))
o += boxes(["4500", "5000", "6500", "3000"], BX, BY + 240, BW, 100, LI, K5BG, True, 34, 14, ids=["bk-0", "bk-1", "bk-2", "bk-3"], attrs=[rise(4)] * 4, struck=(0, 3))
o.append(arrow(110, LV, fade(5), f"position:absolute;left:{BX + 4 * BW + 42 + 40}px;top:{BY + 275}px"))
o.append(label(BX + 4 * BW + 42 + 20, BY + 186, "p * 9 // 10", LV, 32, fade(5), True))
o += boxes(["4500", "5850"], BX + 4 * BW + 42 + 190, BY + 240, 220, 100, LV, GRBG, True, 34, 18, attrs=[fly(5, "bk-1"), fly(6, "bk-2")])
o.append(caption("if로 고른 값만 앞의 식으로 바꿔서 모아요.", 920, 6))
W("b-both", o, "앞에는 바꿀 식을, 뒤에는 고를 조건을 적으면 고르기와 바꾸기가 한 번에 끝나요. 10강에서 5000원 이상만 골라 10% 할인할 때는 filter를 map 안에 넣어서 괄호가 겹쳤어요. 그림을 보면 if에서 4500과 3000이 빠지고, 남은 5000과 6500에만 9를 곱한 뒤 10으로 나눈 몫을 구해요. 결과는 10강의 코드와 같지만, 겹친 괄호와 lambda 두 개를 읽지 않아도 돼요.")

o = [sec("b-ifelse")] + head(EB2, "앞에 if else를 적으면 모든 값을 바꿔요", K2)
T = 200
o += cell({"id": "c-b4", "lines": ['print(["비쌈" if p >= 5000 else "보통" for p in prices])'], "n": 4, "out": ["['보통', '비쌈', '비쌈', '보통']"]}, 96, T, 1728, sel="c-b4")
FS, X0 = 44, 96 + 56
VAL = '"비쌈" if p >= 5000 else "보통"'
o.append(strip(96, 350, 1728, 140, [seg([("[", W_), (VAL, CV), (" ", W_), ("for p in prices", CF), ("]", W_)], FS)], "", 56))
o.append(underline(1, X0 + tw("[", FS), X0 + tw("[" + VAL, FS), 460, CV, 6))
o.append(label(X0 + tw("[", FS), 512, "↑ 6강의 한 줄 if else는 결과가 값 하나라서 여기에 적을 수 있어요", LV, 28, fade(1)))
rows_ = [("4500", "False", '"보통"'), ("5000", "True", '"비쌈"'), ("6500", "True", '"비쌈"'), ("3000", "False", '"보통"')]
pr = plain_rows(96, 590, 1728, rows_, [360, 420, 900], 2, 80, ("p", "p >= 5000", "넣을 값"), 34, (0, 2), ids=["bi-0", "bi-1", "bi-2", "bi-3"])
o += [x.replace("rise order 3", "rise order 2").replace("rise order 4", "rise order 2").replace("rise order 5", "rise order 2") for x in pr]
o.append(spot(3, target="bi-0", pad=4, r="10"))
o.append(spot(4, target="bi-1", pad=4, r="10"))
o.append(spot_off(5))
W("b-ifelse", o, "넣을 값 자리에 한 줄 if else를 적으면 모든 값을 조건에 따라 바꿔요. 6강에서 배운 값1 if 조건 else 값2는 결과가 값 하나라서 이 자리에 적을 수 있어요. 4500은 조건이 False라서 보통, 5000은 True라서 비쌈이 돼요. 빼는 값이 없으니 개수는 네 개 그대로예요. 10강에서 lambda 안에 한 줄 if else를 쓸 수 있었던 것도 결과가 값 하나이기 때문이에요.")

o = [sec("b-pos")] + head(EB2, "if가 뒤에 있으면 고르기, 앞에 있으면 바꾸기", K2)
T = 206
CFS[0] = 35          # 21px a character, so the pen boxes land on the same letters in every browser
P1, P2 = "print([p for p in prices if p >= 5000])", "print([p if p >= 5000 else 0 for p in prices])"
o += cell({"id": "c-b5", "lines": [P1, P2], "n": 5, "out": ["[5000, 6500]", "[0, 5000, 6500, 0]"]}, 96, T, 1728, sel="c-b5")
o.append(box(1, cx(96, "print([p for p in prices ") - 8, ly(T, 0) - LH() / 2, tw("if p >= 5000") + 10, LH(), RED, 4, 10))
o.append(box(2, cx(96, "print([") - 3, ly(T, 1) - LH() / 2, tw("p if p >= 5000 else 0") + 10, LH(), GR, 4, 10))
TX = tx(96, [P2], 70)
o.append(tag(TX, ly(T, 0), "for 뒤", RED, 1)); o.append(tag(TX, ly(T, 1), "for 앞", GR, 2))
pr = plain_rows(96, 560, 1728, [("for 뒤의 if", "고르기", "쓸 수 없어요", "4개 → 2개"), ("for 앞의 if else", "바꾸기", "꼭 적어요", "4개 → 4개")], [520, 360, 360, 420], 3, 110, ("자리", "하는 일", "else", "개수"), 36)
o += pr
CFS[0] = 30
o.append(caption("if가 for의 앞에 있는지 뒤에 있는지 확인해요.", 930, 5))
W("b-pos", o, "if를 적는 자리가 두 곳이라 헷갈리기 쉬워요. for 뒤의 if는 고르기예요. 조건에 맞는 값만 남아서 여기서는 네 개가 두 개로 줄었고, else는 쓸 수 없어요. for 앞의 if else는 바꾸기예요. 모든 값을 조건에 따라 바꾸니까 개수가 그대로이고, else를 꼭 적어야 해요. 두 자리를 섞어 쓰면 나는 오류는 5파트에서 확인해요.")

# ---------- part 3 ----------
o = [sec("r-str")] + head(EB3, "len, 문자열, range도 넣을 수 있어요", K3)
T = 210
CFS[0] = 36
RS = ['names = ["pen", "scissors", "note"]', "print([len(name) for name in names])", "print([name[0] for name in names])", 'print([c for c in "pen"])', "print([n * n for n in range(1, 6)])"]
o += cell({"id": "c-r1", "lines": RS, "n": 1, "out": ["[3, 8, 4]", "['p', 's', 'n']", "['p', 'e', 'n']", "[1, 4, 9, 16, 25]"]}, 96, T, 1040, sel="c-r1")
TX = 96 + 1040 + 30
for k, (t, pre, part) in enumerate([("10강의 map(len, names)와 같아요", "print([", "len(name)"), ("2강의 글자 꺼내기", "print([", "name[0]"), ("문자열에서 글자 하나씩", "print([c for c in ", '"pen"'), ("7강의 range로 숫자 만들기", "print([n * n for n in ", "range(1, 6)")]):
    if k < 2:
        o.append(underline(k + 1, cx(96, pre), cx(96, pre + part), ly(T, k + 1) + LH() / 2 - 4, K3, 5))
    else:
        o.append(underline(k + 1, cx(96, pre), cx(96, pre + part), ly(T, k + 1) + LH() / 2 - 4, OR, 5))
    o.append(tag(TX, ly(T, k + 1), t, K3 if k < 2 else OR, k + 1, 30))
CFS[0] = 30
o.append(caption("for 문의 in 뒤에 쓰던 값은 컴프리헨션의 in 뒤에도 쓸 수 있어요.", 900, 5))
W("r-str", o, "넣을 값 자리에는 함수 호출도 적을 수 있고, in 뒤에는 문자열과 range도 쓸 수 있어요. len(name)을 적으면 이름마다 길이를 구해 모으고, 결과는 10강의 map(len, names)와 같아요. name[0]은 2강에서 배운 글자 꺼내기라서 첫 글자만 모여요. in 뒤에 문자열을 넣으면 글자가 하나씩 나와서 pen이 글자 세 개짜리 리스트가 돼요. 7강의 range(1, 6)을 넣으면 1부터 5까지 제곱한 리스트가 돼요." + NEWK, ("p3", "여러 데이터에 쓰기"))

o = [sec("r-tuple")] + head(EB3, "튜플에 든 값은 이름을 붙여 꺼내요", K3)
T = 200
CFS[0] = 26
OR_ = ['orders = [("kim", "pen", 2), ("lee", "stamp", 1), ("park", "note", 3), ("kim", "scissors", 1)]', "print([o[0] for o in orders])", "print([product for buyer, product, qty in orders if qty >= 2])"]
o += cell({"id": "c-r2", "lines": OR_, "n": 2, "out": ["['kim', 'lee', 'park', 'kim']", "['pen', 'note']"]}, 96, T, 1728, sel="c-r2")
o.append(hl(96, T, 1728, 1, 1, "mark", 1, "번호로 꺼내기"))
o.append(hl(96, T, 1728, 2, 1, "run", 2, "이름 붙여 꺼내기"))
CFS[0] = 30
CY = 600
o.append(label(96, CY - 64, "튜플 하나", GRAY, 30))
TUP = [('"kim"', GRAY, "#F1F0EC"), ('"pen"', K3, K3BG), ("2", OR, K2BG)]
NAMES = [("buyer", GRAY, "#F1F0EC"), ("product", K3, K3BG), ("qty", OR, K2BG)]
o.append(f'<div style="position:absolute;left:96px;top:{CY}px;display:flex;flex-direction:row;gap:14px">' + "".join(chip(t, c, b, 48, f' id="rt-{i}"') for i, (t, c, b) in enumerate(TUP)) + '</div>')
o.append(arrow(100, K3, fade(3), f"position:absolute;left:{96 + 760}px;top:{CY + 28}px"))
o.append(f'<div style="position:absolute;left:1000px;top:{CY}px;display:flex;flex-direction:row;gap:14px">' + "".join(chip(t, c, b, 48, fly(3 + (i > 0) + (i > 1), f"rt-{i}")) for i, (t, c, b) in enumerate(NAMES)) + '</div>')
o.append(label(1000, CY + 110, "2강의 for product, price, qty in과 같은 방법이에요", K3, 30, fade(5)))
o.append(caption("조건도 o[2] >= 2 대신 qty >= 2로 적어요.", 900, 6))
W("r-tuple", o, "주문 한 건은 고객, 상품, 수량을 묶은 튜플이에요. for에 이름 세 개를 적으면 튜플에 든 값이 차례로 하나씩 들어가요. o[0]처럼 번호로 꺼내도 되지만, 2강에서 for product, price, qty in orders:로 꺼냈던 것처럼 컴프리헨션의 for에도 이름을 붙일 수 있어요. 그러면 조건도 qty >= 2로 적으니 수량을 비교한다는 걸 바로 알 수 있어요. 아래 줄에서는 2개 이상 주문한 건만 골라 상품 이름을 모았어요. 10강에서는 filter와 map을 둘 다 써야 했던 일이에요.")

o = [sec("r-dict")] + head(EB3, "딕셔너리 컴프리헨션: {키: 값 for ...}", K3)
T = 200
CFS[0] = 28
DC = ['prices = {"note": 4500, "pen": 5000, "stamp": 6500}', "print({name: p * 11 // 10 for name, p in prices.items()})", 'stock = {"note": 3, "pen": 0, "stamp": 2}', "print({name: n for name, n in stock.items() if n > 0})", "print([name for name in stock if stock[name] == 0])"]
o += cell({"id": "c-r3", "lines": DC, "n": 3, "out": ["{'note': 4950, 'pen': 5500, 'stamp': 7150}", "{'note': 3, 'stamp': 2}", "['pen']"]}, 96, T, 1240, sel="c-r3")
TX = 96 + 1240 + 30
o.append(hl(96, T, 1240, 1, 1, "mark", 1)); o.append(tag(TX, ly(T, 1), "가격을 10% 올린 딕셔너리", BL, 1, 26))
o.append(hl(96, T, 1240, 3, 1, "run", 2)); o.append(tag(TX, ly(T, 3), "재고 있는 상품만 남기기", GR, 2, 26))
o.append(hl(96, T, 1240, 4, 1, "skip", 3)); o.append(tag(TX, ly(T, 4), "키만 필요하면 리스트", GRAY, 3, 26))
CFS[0] = 30
FS, X0 = 40, 96 + 56
cw = FS * 0.6
o.append(strip(96, 660, 1728, 150, [seg([("{", W_), ("name", CK), (": ", W_), ("p * 11 // 10", CV), (" ", W_), ("for name, p in prices.items()", CF), ("}", W_)], FS)], rise(4), 56))
o.append(underline(5, X0 + cw, X0 + 19 * cw, 768, CK, 6))
o.append(p(f"position:absolute;left:{X0 + 50 * cw + 30:.0f}px;top:713px;font-size:30px;font-weight:700;line-height:1.45;color:{W_};white-space:nowrap", "← 키: 값을 앞에 적어요", fade(5)))
o.append(caption("{키: 값 for ...}는 딕셔너리, [값 for ...]는 리스트예요.", 880, 6))
W("r-dict", o, "중괄호 안에 넣을 값을 키: 값으로 적으면 딕셔너리가 만들어져요. 이 문법은 딕셔너리 컴프리헨션이라고 해요. 4강의 items()로 상품 이름 name과 가격 p를 꺼내고, 키에는 name을 그대로, 값에는 10% 올린 가격을 적었어요. 뒤에 if를 적으면 재고가 있는 상품만 남은 딕셔너리가 돼요. 10강에서 filter를 썼을 때는 키만 남았는데, 이번에는 재고 수량도 함께 남아요. 키만 필요하면 마지막 줄처럼 리스트로 만들어요.")

o = [sec("r-set")] + head(EB3, "중괄호에 값만 적으면 집합이 돼요", K3)
T = 200
CFS[0] = 32
o += cell({"id": "c-r4", "lines": ["buyers = {o[0] for o in orders}", "print(len(buyers))", "print(sorted(buyers))"], "n": 4, "out": ["3", "['kim', 'lee', 'park']"]}, 96, T, 1100, sel="c-r4")
o.append(tag(tx(96, ["['kim', 'lee', 'park']"], out=True), oy(T, 3, 1), "sorted로 정렬해서 출력했어요", GRAY, 4, 28))
CFS[0] = 30
BY, BW = 590, 190
o.append(label(96, BY - 56, "o[0]을 모으면", GRAY, 30))
o += boxes(['"kim"', '"lee"', '"park"', '"kim"'], 96, BY, BW, 110, GRAY, "#F1F0EC", True, 32, 14, ids=["rs-0", "rs-1", "rs-2", "rs-3"])
o.append(arrow(110, K3, fade(1), f"position:absolute;left:{96 + 4 * BW + 42 + 40}px;top:{BY + 40}px"))
o.append(label(1124, BY - 56, "buyers", K3, 30, fade(1), True))
o += boxes(['"kim"', '"lee"', '"park"'], 1124, BY, BW, 110, K3, K3BG, True, 32, 14, attrs=[fly(1, "rs-0"), fly(1, "rs-1"), fly(1, "rs-2")])
o.append(box(2, 96 + 3 * (BW + 14) - 10, BY - 10, BW + 20, 130, RED, 5, 18))
o.append(shake(2, "rs-3"))
o.append(label(96 + 3 * (BW + 14) - 10, BY + 140, "↑ kim은 이미 있어서 빠져요", RED, 28, fade(2)))
o.append(caption("집합을 출력하는 순서는 실행할 때마다 달라질 수 있어요.", 900, 3))
W("r-set", o, "중괄호 안에 키: 값 대신 값 하나만 적으면 집합이 만들어져요. 주문 기록에서 고객 이름만 모았는데, kim이 두 번 주문했어도 집합에는 같은 값이 하나만 남아서 3명이에요. 집합을 그대로 출력하면 순서가 실행할 때마다 다를 수 있어서, 11강의 sorted로 정렬해서 출력했어요. 무엇이 만들어지는지는 괄호를 보고 구분해요. 대괄호는 리스트, 값만 든 중괄호는 집합, 키: 값이 든 중괄호는 딕셔너리예요. orders는 앞의 [2]번 셀에서 만들었어요.")

# ---------- part 4 ----------
o = [sec("w-sum")] + head(EB4, "만든 리스트를 sum, max에 바로 넘기기", K4)
T = 200
WS = ['prices = {"note": 4500, "pen": 5000, "stamp": 6500, "scissors": 4000}', 'cart = ["note", "stamp", "pen", "pen"]', "print(sum([prices[name] for name in cart]))", "print(max([len(name) for name in prices]))"]
o += cell({"id": "c-w1", "lines": WS, "n": 1, "out": ["21000", "8"]}, 96, T, 1440, sel="c-w1")
TX = tx(96, [WS[2]], 40)
o.append(tag(TX, ly(T, 2), "장바구니 가격 합계 21000", K4, 1))
o.append(tag(TX, ly(T, 3), "가장 긴 상품 이름의 길이 8", K4, 2))
o.append(spot(1, 96 + 80, ly(T, 2) - LH() / 2 - 2, 1320, LH() + 4, pad=2, dim=0.5))
o.append(spot(2, 96 + 80, ly(T, 3) - LH() / 2 - 2, 1320, LH() + 4, pad=2, dim=0.5))
o.append(spot_off(3))
QY = 640
o.append(label(96, QY, "8강의 calc_total에서는 세 줄", GRAY, 28, fade(3)))
QS = f"position:absolute;left:96px;top:{QY + 52}px;font-family:{MONO};font-size:30px;font-weight:700;line-height:1.5;color:{GRAY};white-space:pre"
o.append(p(QS, e("total = 0\nfor name in cart:\n    total += prices[name]"), fade(3)))
# a copy of the three lines that only the player shows: its tokens travel into the strip on click 4
o.append(p(QS, "total = 0\n" + tok("f", "for name in cart") + ":\n    total += " + tok("v", "prices[name]"), ' id="ws-a"' + fade(3) + MORPH_FROM()))
o.append(arrow(90, K4, fade(4), f"position:absolute;left:700px;top:{QY + 112}px"))
o.append(strip(830, QY + 40, 994, 150, [p(f"font-family:{MONO};font-size:40px;font-weight:700;line-height:1.5;color:{W_};white-space:pre",
                                          "sum([" + tok("v", "prices[name]", f"color:{CV}") + " " + tok("f", "for name in cart", f"color:{CF}") + "])")], MORPH(4, "ws-a"), 48))
o.append(caption("계산할 값만 리스트로 모아 sum, max, len에 넘겨요.", 920, 5))
W("w-sum", o, "컴프리헨션으로 만든 리스트를 sum, max에 바로 넘겨요. 장바구니 cart에 든 상품마다 prices[name]으로 가격을 꺼내 리스트를 만들고, 그 리스트를 sum에 넘겨 더해요. 8강의 calc_total 안에 세 줄로 적었던 계산이 한 줄로 줄었어요. 상품 이름의 길이를 모아 max에 넘기면 가장 긴 이름인 scissors의 길이 8이 나와요." + NEWK, ("p4", "함수와 함께 쓰기"))

o = [sec("w-sorted")] + head(EB4, "고른 상품을 11강의 sorted, min에 넘기기", K4)
T, FW = 200, 1180
WSO = ['stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 5}', "ok = [name for name in prices if stock[name] > 0]", "print(ok)", "print(sorted(ok, key=prices.get))", "print(min(ok, key=prices.get))"]
o += cell({"id": "c-w2", "lines": WSO, "n": 2, "out": ["['note', 'stamp', 'scissors']", "['scissors', 'note', 'stamp']", "scissors"]}, 96, T, FW, sel="c-w2")
TX = 96 + FW + 30
o.append(hl(96, T, FW, 1, 1, "mark", 1)); o.append(tag(TX, ly(T, 1), "재고 있는 상품만 골라요", BL, 1))
o.append(hl(96, T, FW, 3, 2, "run", 2)); o.append(tag(TX, ly(T, 3.5), "11강의 key로 가격순", GR, 2))
CY, CW = 760, 268
OKS = [("note", "4500"), ("stamp", "6500"), ("scissors", "4000")]
for i, (m, pr_) in enumerate(OKS):
    o.append(chip(m, K4, K4BG, 36, f' id="ws-{i}"').replace("display:inline-block;", f"position:absolute;left:{96 + i * CW}px;top:{CY}px;width:{CW - 30}px;text-align:center;"))
    o.append(p(f"position:absolute;left:{96 + i * CW}px;top:{CY + 84}px;width:{CW - 30}px;text-align:center;font-family:{MONO};font-size:28px;font-weight:700;color:{GRAY}", pr_))
o.append(label(96, CY - 50, "ok", K4, 28, "", True))
o.append(arrow(80, K2, fade(3), f"position:absolute;left:{96 + 3 * CW - 4}px;top:{CY + 20}px"))
SO = [("scissors", 2, "4000"), ("note", 0, "4500"), ("stamp", 1, "6500")]
SX = 96 + 3 * CW + 110
for j, (m, src, pr_) in enumerate(SO):
    o.append(chip(m, K2, K2BG, 36, fly(3, f"ws-{src}")).replace("display:inline-block;", f"position:absolute;left:{SX + j * CW}px;top:{CY}px;width:{CW - 30}px;text-align:center;"))
    o.append(p(f"position:absolute;left:{SX + j * CW}px;top:{CY + 84}px;width:{CW - 30}px;text-align:center;font-family:{MONO};font-size:28px;font-weight:700;color:{GRAY}", pr_, fade(3)))
o.append(label(SX, CY - 50, "sorted(ok, key=prices.get)", K2, 28, fade(3), True))
o.append(label(SX, CY + 136, "↑ min의 결과는 가장 싼 scissors", K2, 28, fade(4)))
W("w-sorted", o, "컴프리헨션으로 재고가 있는 상품만 고른 다음, sorted로 정렬하고 min으로 가장 싼 상품을 찾아요. ok에는 재고가 1개 이상인 상품 이름이 들어 있어요. 11강에서 배운 것처럼 sorted에 key=prices.get을 넘기면 가격이 낮은 순으로 정렬돼서, 4000원인 scissors가 맨 앞으로 와요. min에 같은 key를 넘기면 주문할 수 있는 상품 중 가장 싼 scissors가 나와요. 고르는 줄과 정렬하는 줄을 나눠 두면, 결과가 틀렸을 때 ok부터 출력해서 확인할 수 있어요. prices는 앞의 [1]번 셀에서 만들었어요.")

o = [sec("w-when")] + head(EB4, "for 문이 더 읽기 쉬운 경우", K4)
rows_ = [("새 리스트 하나를 만들 때", "컴프리헨션"), ("print로 출력만 할 때", "for"), ("한 번에 여러 줄을 실행할 때", "for"), ("break로 멈춰야 할 때", "for"), ("조건이 두 개를 넘을 때", "for나 def")]
o.append(f'<div style="position:absolute;left:96px;top:206px;width:1000px;height:50px;display:flex;flex-direction:row;gap:20px;border-bottom:3px solid {INK}">'
         + p(f"width:560px;flex:none;font-size:24px;font-weight:700;color:{GRAY}", "하려는 일") + p(f"font-size:24px;font-weight:700;color:{GRAY}", "쓸 것") + '</div>')
for i, (a_, b_) in enumerate(rows_):
    good = i == 0
    o.append(f'<div data-build-in="rise order {1 if good else 2}" style="position:absolute;left:96px;top:{264 + i * 120}px;width:1000px;height:120px;display:flex;flex-direction:row;align-items:center;gap:20px;border-bottom:2px solid {LINE}">'
             + p(f"width:560px;flex:none;font-size:36px;font-weight:700;color:{INK}", e(a_)) + p(f"font-size:36px;font-weight:900;color:{K4 if good else GRAY}", e(b_)) + '</div>')
o.append(label(1180, 330, "참고: 읽는 법만 봐요", GRAY, 28, fade(3)))
CFS[0] = 28
o += cell({"id": "c-w3", "lines": ["scores = [[90, 80], [70, 60]]", "print([x for row in scores", "       for x in row])"], "n": 3, "out": ["[90, 80, 70, 60]"]}, 1180, 384, 644, attrs=rise(3))
o.append(p(f"position:absolute;left:1180px;top:680px;width:644px;font-size:28px;font-weight:700;line-height:1.5;color:{GRAY}", "for를 두 번 적었어요. 앞의 for가 바깥 반복이에요.", fade(4)))
o.append(zoom(4, 1160, 320, 684, 440, 30))
o.append(zoom_off(5))
CFS[0] = 30
o.append(caption("한 줄이 길어지면 for 문으로 나눠 써요.", 950, 5))
W("w-when", o, "컴프리헨션은 새 리스트 하나를 만들 때 써요. print로 출력만 하거나, 합계를 구하면서 재고도 줄이는 것처럼 한 번에 여러 일을 할 때는 for 문을 써요. 7강의 break로 중간에 멈춰야 할 때도 마찬가지예요. 조건이 두 개를 넘으면 for 문 안에서 if, elif로 나눠 쓰는 편이 읽기 쉬워요. 오른쪽은 3강의 2차원 리스트를 한 줄로 펼친 코드예요. for가 두 번 나오는데, 앞에 적은 for가 바깥 반복이에요. 직접 쓰지는 않아도 되니, 다른 사람의 코드에 나오면 읽을 수 있을 정도로만 봐 두세요. 대괄호 안에서는 줄을 나눠 적어도 돼요.")

# ---------- part 5 ----------
o = [sec("t-else")] + head(EB5, "뒤의 if에 else를 적으면 SyntaxError가 나요", K5)
T = 206
CFS[0] = 32
o += cell({"id": "c-t1", "lines": [PR4, "print([p for p in prices if p >= 5000 else 0])"], "n": 1, "out": ["SyntaxError: invalid syntax"], "err": True}, 96, T, 1728, sel="c-t1")
o.append(hl(96, T, 1728, 1, 1, "err", 1, "뒤의 if에 else"))
o.append(shake(1, "c-t1"))
o.append(box(1, cx(96, "", True) - 10, oy(T, 2, 0) - LH() / 2 - 2, tw("SyntaxError: invalid syntax") + 20, LH() + 4, RED, 4, 10))
CFS[0] = 30
o.append(reading(96, 450, "읽는 법: for 뒤의 if는 고르기라서 else를 쓸 수 없어요.", RED, 2))
o.append(label(96, 548, "조건에 맞는 값만 남기려면 else를 빼요", GRAY, 28, rise(3)))
o.append(fix(96, 594, "[p for p in prices if p >= 5000 else 0]", "[p for p in prices if p >= 5000]", 3, 28))
o.append(label(96, 718, "모두 바꾸려면 if else를 for 앞으로 옮겨요", GRAY, 28, rise(4)))
o.append(fix(96, 764, "[p for p in prices if p >= 5000 else 0]", "[p if p >= 5000 else 0 for p in prices]", 4, 28))
o.append(caption("앞의 if에서 else를 빼도 오류가 나요: expected 'else' after 'if' expression", 920, 5))
W("t-else", o, "2파트에서 본 if 자리 두 곳을 섞어 썼을 때 나는 오류예요. for 뒤의 if는 고르기라서 else를 쓸 수 없어요. 조건에 맞는 값만 남기려면 else를 빼고, 모든 값을 바꾸려면 if else를 for 앞으로 옮겨요. 반대로 for 앞의 if에서 else를 빼면 expected 'else' after 'if' expression이라는 오류가 나요. 이때는 값을 고르려던 거라면 if를 for 뒤로 옮기고, 바꾸려던 거라면 else를 적어요. SyntaxError는 셀을 실행하기 전에 나기 때문에 같은 셀의 첫 줄에 있는 prices도 만들어지지 않아요. 오류 메시지 끝에 나오는 파일 이름과 줄 번호는 셀마다 달라서 슬라이드에는 적지 않았어요." + NEWK, ("p5", "오류와 함정"))

o = [sec("t-print")] + head(EB5, "대괄호 안에서 print를 하면 None이 모여요", K5)
T = 206
CFS[0] = 32
o += cell({"id": "c-t2", "lines": ['[print(name) for name in ["pen", "note"]]'], "n": 2, "out": ["pen", "note", "", "[None, None]"]}, 96, T, 1100, sel="c-t2")
o.append(tag(tx(96, ["note"], 60, True), (oy(T, 1, 0) + oy(T, 1, 1)) / 2, "출력은 돼요", GRAY, 1))
o.append(ring(2, cx(96, "", True), oy(T, 1, 3) - LH() / 2 + 4, tw("[None, None]"), LH() - 8, RED, 5))
o.append(tag(tx(96, ["[None, None]"], 70, True), oy(T, 1, 3), "print가 반환한 None이 모였어요", RED, 2))
CFS[0] = 30
o.append(reading(96, 590, "읽는 법: 컴프리헨션은 print가 반환한 값도 모아요. 출력만 할 때는 for를 써요.", RED, 3))
o.append(fix(96, 690, '[print(name) for name in ["pen", "note"]]', 'for name in ["pen", "note"]:\n    print(name)', 4, 30))
o.append(caption("셀의 마지막 줄이라서 만들어진 리스트 [None, None]도 함께 나왔어요.", 920, 5))
W("t-print", o, "대괄호 안에 print를 넣으면 pen과 note가 출력된 뒤에 [None, None]도 나와요. print는 글자를 출력하고 None을 반환하는데, 컴프리헨션에서는 반환된 값을 모으니까 None 두 개가 든 리스트가 만들어졌어요. 8강에서 print와 return을 비교할 때 본 None이에요. 이 리스트가 화면에 보인 까닭은 셀의 마지막 줄이기 때문이에요. 출력만 할 때는 for 문을 써요.")

o = [sec("t-paren")] + head(EB5, "소괄호로 감싸면 리스트가 만들어지지 않아요", K5)
T = 206
CFS[0] = 32
GEN = "<generator object <genexpr> at 0x7f2ba871b440>"
o += cell({"id": "c-t3", "lines": [PR4, "print((p + 500 for p in prices))", "print(list(p + 500 for p in prices))"], "n": 3, "out": [GEN, "[5000, 5500, 7000, 3500]"]}, 96, T, 1728, sel="c-t3")
o.append(hl(96, T, 1728, 1, 1, "err", 1))
o.append(underline(1, cx(96, "", True), cx(96, GEN, True), oy(T, 3, 0) + LH() / 2 - 2, RED, 5))
o.append(tag(tx(96, [GEN], 40, True), oy(T, 3, 0), "튜플이 아니에요", RED, 1))
o.append(tag(tx(96, ["[5000, 5500, 7000, 3500]"], 40, True), oy(T, 3, 1), "list로 감싸면 값이 나와요", GRAY, 2))
CFS[0] = 30
o.append(reading(96, 580, "읽는 법: 10강의 map처럼 값을 미리 만들지 않고, 필요할 때 하나씩 계산하는 객체예요.", RED, 3, 30))
o.append(fix(96, 700, "(p + 500 for p in prices)", "[p + 500 for p in prices]", 4, 38))
o.append(caption("0x 뒤 숫자는 메모리 위치라서 실행할 때마다 달라요.", 920, 5))
W("t-paren", o, "컴프리헨션을 소괄호로 감싸면 리스트도 튜플도 아닌 generator object가 나와요. 10강의 map object처럼 값을 미리 만들어 두지 않고 필요할 때 하나씩 계산하는 객체예요. 값을 모두 보려면 list로 감싸야 해요. 이번 강의에서는 더 다루지 않으니, 리스트가 필요하면 대괄호를 쓴다는 것만 알아 두세요. 0x 뒤 숫자는 메모리 위치라서 실행할 때마다 달라요.")

o = [sec("t-name")] + head(EB5, "앞과 뒤의 이름이 다르면 NameError가 나요", K5)
T = 206
CFS[0] = 32
o += cell({"id": "c-t4", "lines": ["print([x + 10 for p in prices])"], "n": 4, "out": ["NameError: name 'x' is not defined"], "err": True}, 96, T, 1728, sel="c-t4")
o.append(tag(tx(96, ["NameError: name 'x' is not defined"], 40, True), oy(T, 1, 0), "x라는 변수가 없어요", RED, 1))
CFS[0] = 30
FS, X0 = 72, 96 + 64
cw = FS * 0.6
o.append(strip(96, 400, 1728, 180, [seg([("[", W_), ("x", CI, MARK(2)), (" + 10 for ", W_), ("p", CF, MARK(3)), (" in prices]", W_)], FS)], "", 64))
o.append(box(2, X0 + cw - 4, 436, cw + 8, 108, CI, 5, 10))
o.append(label(X0 + cw - 12, 608, "↑ 앞의 값은 x", RED, 30, fade(2)))
o.append(box(3, X0 + 12 * cw - 4, 436, cw + 8, 108, CF, 5, 10))
o.append(label(X0 + 12 * cw - 12, 608, "↑ 꺼낸 이름은 p", TEAL, 30, fade(3)))
o.append(fix(96, 720, "[x + 10 for p in prices]", "[p + 10 for p in prices]", 4, 38))
o.append(caption("앞에서 쓴 코드를 복사해서 뒤쪽만 고칠 때 자주 나요.", 860, 5))
W("t-name", o, "넣을 값에는 x를 썼는데 for에서는 p라는 이름으로 꺼냈어요. 꺼낸 이름은 p뿐이라서 x가 없다는 NameError가 나요. 1파트의 [x + 10 for x in numbers]를 복사한 뒤 뒤쪽만 for p in prices로 고칠 때 자주 생기는 실수예요. 전에 x를 만든 적이 있는 노트북이라면 오류 없이 그 값으로 계산해요. x가 5라면 [15, 15, 15, 15]가 나와요. 결과가 이상하면 커널을 다시 시작하고 위에서부터 실행해요. prices는 앞의 [3]번 셀에서 만들었어요.")

# ---------- part 6 ----------
o = [sec("x-receipt")] + head(EB6, "장바구니 주문 내역 출력하기", K6)
T, FW = 200, 1270
CFS[0] = 30
RC = ['prices = {"note": 4500, "pen": 5000, "stamp": 6500}', 'cart = ["pen", "stamp", "note"]', 'lines = [f"{name:<7}{prices[name]:>6,}원" for name in cart]', 'print("\\n".join(lines))', 'print(f"합계   {sum([prices[name] for name in cart]):>6,}원")']
o += cell({"id": "c-x1", "lines": RC, "n": 1, "out": ["pen     5,000원", "stamp   6,500원", "note    4,500원", "합계   16,000원"]}, 96, T, FW, sel="c-x1")
o = [re.sub(r'<p( style="[^"]*">합계   16,000원</p>)', lambda m: "<p" + COUNT(3) + m.group(1), x) for x in o]
TX = 96 + FW + 30
o.append(hl(96, T, FW, 2, 1, "mark", 1)); o.append(tag(TX, ly(T, 2), "상품마다 한 줄씩", BL, 1))
o.append(hl(96, T, FW, 4, 1, "run", 2)); o.append(tag(TX, ly(T, 4), "합계는 sum으로 계산", GR, 2))
RW = tw("note    4,500원")
o.append(box(3, cx(96, "", True) - 16, oy(T, 5, 0) - LH() / 2 - 6, RW + 32, oy(T, 5, 3) - oy(T, 5, 0) + LH() + 12, K6, 5, 12))
o.append(tag(cx(96, "", True) + RW + 60, oy(T, 5, 1.5), "2강에서 자리를 맞추던 f-string을 넣었어요", K6, 3))
CFS[0] = 30
o.append(caption("10강에서는 이 줄들을 def와 map으로 만들었어요.", 920, 4))
W("x-receipt", o, "상품마다 주문 내역 한 줄을 만들어 리스트로 모으고, join으로 이어서 출력해요. 넣을 값 자리에는 2강에서 자리를 맞출 때 쓴 f-string을 적었어요. f-string의 결과도 문자열 하나라서 이 자리에 쓸 수 있어요. 합계는 4파트처럼 가격 리스트를 sum에 넘겨 구했어요. 10강에서는 한 줄을 만드는 함수를 def로 정의해 map에 넘겼는데, 컴프리헨션을 쓰면 함수를 따로 만들지 않아도 돼요." + NEWK, ("p6", "실습"))

o = [sec("x-stock")] + head(EB6, "품절 목록과 새 가격표 만들기", K6)
T, FW = 200, 1490
CFS[0] = 27
ST = ['prices = {"note": 4500, "pen": 5000, "stamp": 6500, "scissors": 4000}', 'stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 0}', "soldout = [name for name in stock if stock[name] == 0]", 'print("품절:", ", ".join(soldout))', "new_prices = {name: prices[name] * 11 // 10 for name in prices if stock[name] > 0}", "print(new_prices)"]
o += cell({"id": "c-x2", "lines": ST, "n": 2, "out": ["품절: pen, scissors", "{'note': 4950, 'stamp': 7150}"]}, 96, T, FW, sel="c-x2")
TX = 96 + FW + 30
o.append(hl(96, T, FW, 2, 1, "mark", 1)); o.append(tag(TX, ly(T, 2), "품절 리스트", BL, 1))
o.append(hl(96, T, FW, 4, 1, "run", 2)); o.append(tag(TX, ly(T, 4), "새 가격표", GR, 2))
CFS[0] = 30
LY_ = 670
o.append(label(96, LY_ - 50, "stock", GRAY, 28, fade(3), True))
o.append(lockers([("note", "3"), ("pen", "0"), ("stamp", "2"), ("scissors", "0")], 96, LY_, 200, 160, GRAY, "#F1F0EC", rise(3), 36, 24, 12))
o.append(arrow(100, K6, fade(4), f"position:absolute;left:{96 + 4 * 212 + 30}px;top:{LY_ + 65}px"))
o.append(label(1100, LY_ - 50, "new_prices", K6, 28, fade(4), True))
o.append(lockers([("note", "4950"), ("stamp", "7150")], 1100, LY_, 230, 160, K6, K6BG, rise(4), 36, 24, 12))
o.append(label(1100, LY_ + 180, "↑ 재고 있는 상품만, 10% 올린 가격", K6, 28, fade(4)))
W("x-stock", o, "품절 목록은 재고가 0인 상품 이름을 골라 리스트로 만들고, 2강의 join으로 사이에 쉼표를 넣어 출력했어요. 새 가격표는 재고가 있는 상품만 골라 10% 올린 가격을 담은 딕셔너리예요. 앞에는 키와 바꿀 식을 키: 값으로 적고, 뒤의 if에는 고를 조건을 적었어요. 2파트에서는 고르고 바꾼 결과를 리스트로 모았는데, 여기서는 상품 이름도 필요해서 딕셔너리로 만들었어요.")

o = [sec("x-grades")] + head(EB6, "성적표에서 80점 이상, 합격 여부, 평균, 1등 구하기", K6)
T = 200
GR_ = ['scores = [["kim", 92], ["lee", 78], ["park", 85], ["choi", 59]]', "print([name for name, score in scores if score >= 80])", 'print(["합격" if score >= 60 else "재시험" for name, score in scores])', "print(sum([score for name, score in scores]) / len(scores))", "print(max(scores, key=lambda s: s[1])[0])"]
CFS[0] = 28
FW = 1260
o += cell({"id": "c-x3", "lines": GR_, "n": 3, "out": ["['kim', 'park']", "['합격', '합격', '합격', '재시험']", "78.5", "kim"]}, 96, T, FW, sel="c-x3")
TX = 96 + FW + 30
for k, t in enumerate(["뒤의 if: 80점 이상 고르기", "앞의 if else: 합격 여부", "점수만 모아 평균", "11강의 key로 1등"]):
    o.append(run(k + 1, 96 + 89, T + 10 + (k + 1) * LH(), FW - 93, LH()))
    o.append(tag(TX, ly(T, k + 1), t, GR, k + 1, 28))
o.append(run_off(5))
CFS[0] = 30
o.append(caption("고르기, 바꾸기, 함수에 넘기기를 한 셀에 모두 썼어요.", 860, 5))
W("x-grades", o, "3강에서 쓴 성적 2차원 리스트예요. 안쪽 리스트에 든 두 값은 name과 score라는 이름으로 꺼내요. 80점 이상인 학생은 for 뒤에 if를 적어서 골랐어요. 합격 여부는 for 앞에 한 줄 if else를 적어서 네 명 모두에게 합격이나 재시험을 정했어요. 평균은 점수만 모은 리스트를 sum에 넘기고 사람 수로 나눠서 구했어요. 1등은 11강에서 배운 max와 key로 찾았어요.")

# ---------- wrap up ----------
o = [sec("trouble")] + head("정리", "막히면 오류의 마지막 줄을 봐요", RED)
TR = [("SyntaxError: invalid syntax", "뒤의 if에 else를 적었어요", "else는 for 앞으로"),
      ("SyntaxError: expected 'else' after 'if' expression", "for 앞의 if에 else가 없어요", "고르려면 if를 for 뒤로"),
      ("NameError: name 'x' is not defined", "앞과 뒤의 이름이 달라요", "같은 이름으로 맞추기"),
      ("[None, None]이 같이 나와요", "대괄호 안에서 print를 했어요", "출력만 할 때는 for"),
      ("<generator object ...>가 나와요", "소괄호로 감쌌어요", "대괄호로 바꾸기"),
      ("결과 개수가 줄었어요", "for 뒤에 if를 적어 골랐어요", "바꾸려면 if else를 앞에"),
      ("한 줄이 너무 길어요", "조건이나 계산을 많이 넣었어요", "for나 def로 나누기"),
      ("집합 순서가 슬라이드와 달라요", "집합은 순서가 없어요", "sorted()로 정렬해 출력")]
for i, (q, a_, cmd) in enumerate(TR):
    o.append(f'<div data-build-in="rise order {min(i + 1, 6)}" style="position:absolute;left:96px;top:{200 + i * 92}px;width:1728px;height:92px;display:flex;flex-direction:row;align-items:center;gap:26px;border-bottom:2px solid {LINE}">'
             + '<div style="flex:1;display:flex;flex-direction:column;gap:4px">' + p(f"{'font-family:' + MONO + ';' if q.isascii() else ''}font-size:26px;font-weight:700;color:{RED};white-space:nowrap", e(q)) + p(f"font-size:26px;color:{INK}", e(a_)) + '</div>'
             + p(f"width:520px;flex:none;font-size:28px;font-weight:700;color:{GR};white-space:pre", '✓ ' + e(cmd)) + '</div>')
o.append(caption("헷갈리면 for 문을 먼저 쓴 다음 넣을 값, for, if를 차례로 옮겨요.", 960))
W("trouble", o, "이번 강의에서 자주 나는 문제를 모았어요. 1번, 2번, 6번은 if를 적은 자리 때문에 생겨요. 뒤의 if는 고르기, 앞의 if else는 바꾸기예요. 3번은 앞과 뒤의 이름이 다를 때 나요. 4번은 출력만 하려고 컴프리헨션을 썼을 때, 5번은 대괄호 대신 소괄호를 썼을 때 생겨요. 7번처럼 한 줄이 길어지면 for 문이나 def로 나눠요. 8번은 집합에 순서가 없어서 생기니 sorted로 정렬한 뒤 출력해요. 어디가 틀렸는지 모르겠으면 for 문을 먼저 쓴 다음 넣을 값, for, if를 차례로 대괄호 안에 옮겨 적어요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
CH = [("[x + 10 for x in xs]", "값을 하나씩 바꾼 리스트", K2), ("[x for x in xs if x > 0]", "조건에 맞는 값만 고르기", K2), ("[a if c else b for x in xs]", "앞의 if else는 바꾸기", K2), ("[n for n, s in pairs]", "튜플 값에 이름을 붙여 꺼내기", K3),
      ("{k: v for k, v in d.items()}", "딕셔너리 만들기", K3), ("{x for x in xs}", "집합 만들기", K3), ("sum([...]), max([...])", "만든 리스트를 바로 넘기기", K4), ("for 문", "출력만 하거나, 여러 줄이거나, break를 쓸 때", GRAY)]
for i, (k, d, c) in enumerate(CH):
    x, y = 96 + (i // 4) * 884, 200 + (i % 4) * 150
    o.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:130px;display:flex;flex-direction:column;justify-content:center;gap:6px;border-bottom:2px solid {LINE}">'
             + p(f"font-family:{MONO if k.isascii() else SANS};font-size:36px;font-weight:700;color:{c};white-space:pre", e(k)) + p(f"font-size:30px;color:{SUB}", e(d)) + '</div>')
o.append(p(f"position:absolute;left:96px;top:840px;width:1728px;font-size:34px;font-weight:700;line-height:1.5;color:{INK}", "뒤의 if는 고르기, 앞의 if else는 바꾸기예요.<br>" + f'<span style="color:{GRAY}">다음: 13강에서 상품 정보를 클래스로 만들어요.</span>'))
W("cheatsheet", o, "대괄호 안에 넣을 값, for, if 순서로 적어요. 뒤의 if는 고르기, 앞의 if else는 바꾸기예요. 튜플에 든 값은 이름을 붙여 꺼내고, 중괄호를 쓰면 딕셔너리와 집합도 만들어요. 만든 리스트는 sum, max, sorted에 바로 넘겨요. 출력만 하거나 한 번에 여러 줄을 실행할 때는 for 문을 써요. 13강에서는 상품의 이름과 가격, 그 값을 쓰는 함수를 클래스 하나로 묶어요.")

# ---------- toc ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts_ = [("Lightbulb", K1, "왜 필요한가", "c-why", "c-min"), ("Code", K2, "만들기와 고르기", "b-three", "b-pos"), ("Archive", K3, "여러 데이터에 쓰기", "r-str", "r-set"),
          ("Settings", K4, "함수와 함께 쓰기", "w-sum", "w-when"), ("Warning", K5, "오류와 함정", "t-else", "t-name"), ("Star", K6, "실습", "x-receipt", "x-grades")]
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a, b) in enumerate(parts_):
    x, y = 96 + (i // 3) * 884, 230 + (i % 3) * 190
    t.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:160px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             f'<p style="width:70px;font-size:72px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:52px;height:52px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:44px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:28px;color:{GRAY}">{page[a]}–{page[b]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:880px;font-size:30px;color:{SUB}">{page["ready"]}쪽은 노트북 준비, {page["trouble"]}–{page["cheatsheet"]}쪽은 막힐 때와 한 장 요약이에요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 for와 map으로 쓸 때 번거로운 점을 보고, for의 세 부분을 대괄호 안으로 옮겨요. 가장 오래 다루는 2파트에서는 값을 바꾸고 고르면서 if를 적는 자리에 따라 결과가 어떻게 달라지는지 비교해요. 3파트에서는 튜플에 든 값을 꺼내고 딕셔너리와 집합을 만들어요. 4파트에서는 만든 리스트를 sum, sorted에 넘겨 보고, for 문을 쓰는 편이 나은 경우도 확인해요. 5파트는 자주 나는 오류, 6파트는 쇼핑몰과 성적 데이터로 하는 실습이에요. 파트마다 새 커널에서 위에서부터 차례로 실행해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-11-04T03:00:00Z"}, "lists": "css", "title": "리스트 컴프리헨션", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
