"""Generates every slide of the __str__ and __repr__ deck (25) and slides/deck.json.

Story: picks up the Product class from chapter 24. A product printed whole shows <__main__.Product object at 0x...>, so the
deck draws the special methods Python looks up at set moments (__init__ when made, __str__ for print/str/f-string,
__repr__ for the last line of a cell and values inside a list). Part 2 builds __str__ and compares it with 24's intro().
Part 3 finds the places __str__ does not cover, links them to '연필' versus 연필, builds __repr__ in code form and shows
print borrowing __repr__ (len and + are shown read-only). Part 4 sorts a list of objects with key=lambda and changes
state with methods guarded by if. Part 5 collects the usual errors, and part 6 is a stock tracker and a notebook price list.
Every cell and output comes from tools/demo.sh (tools/run_nb.py runs the cells with the project kernel).

Layout rules (2026-11-08 remake, from the Stageshow skill and tools/DESIGN.md):
- one hero per slide: the notebook cell, drawn as large as the slide allows (26 to 40px code)
- terms sit beside the code line they explain as "← label" leader tags, not in separate cards
- say it once: what the speaker notes already say stays out of the slide; one caption at most
- a fix is the wrong line struck through next to the right line
- highlights vary by job (tools/HIGHLIGHT.md, 2026-11-09 set): slam and shine on the cover, stagger and delay on lists,
  dimming past items, line spotlight, run band, paired colors (mark), changed letters (mark), code morph on two fixes,
  zoom, blur, value change (text), count up, shake once, fly, line draw, spotlight, pen ring/underline/box; no typing
Usage: python3 tools/gen.py slides
"""

import html, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from highlight import text as set_text
from highlight import (spot, spot_off, ring, box, underline, lspot, lspot_off, run, run_off, zoom, zoom_off, blur, blur_off,
                       shine, shake, SLAM, STAGGER, COUNT, MARK, DIM, DELAY, MORPH, MORPH_FROM, tok)

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
INK, SUB, LINE, CARD, HAIR = "#1D2330", "#4A5262", "#E1DED6", "#FFFFFF", "#D9D5CB"
BL, GR, OR, PUR, RED, TEAL, GRAY = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#0F7C86", "#6A7180"
JP = "#B8560F"          # Jupyter, same as chapters 09 and 10
SEL = "#2F7DE1"         # selected cell bar, like VS Code's focus color
K1, K2, K3, K4, K5, K6 = "#1E5FA8", "#A0620A", TEAL, "#A23B72", RED, PUR
BR, MD, MDBG = "#9A5B13", "#5B4636", "#EFE8DF"      # object and class, as in 24
W_ = "#E6E9EF"
CS, CA, CM, CK = "#F2C48D", "#8FD8DE", "#B8E8BE", "#C7B8F2"   # self / argument / method name / keyword on dark code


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


def sec(sid, bg="#F6F5F1"):
    return f'<section id="{sid}" data-transition="fade" style="background:{bg};color:{INK};font-family:{SANS};font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">'


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:96px;top:48px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:96px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


def caption(text, top=944, order=None):
    at = f' data-build-in="rise order {order}"' if order else ""
    return p(f"position:absolute;left:96px;top:{top}px;width:1728px;font-size:34px;font-weight:700;line-height:1.4;color:{INK}", text, ' id="caption"' + at)


def kbd(text, size=30):
    caps = [p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.2;white-space:nowrap;color:{INK};background:#FFFFFF;border:2px solid #C9CED8;border-bottom-width:5px;border-radius:10px;padding:6px 14px", e(k)) for k in text.split("+")]
    plus = p(f"font-size:{size * 0.8:.0f}px;font-weight:700;color:{GRAY}", "+")
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px">' + plus.join(caps) + '</div>'


# ---------- notebook cell, drawn at a size chosen per slide ----------
def LH(fs):
    return fs * 1.45


def box_h(n, fs):
    """Height of the code box of a cell with n lines."""
    return 20 + n * LH(fs)


def cell(c, left, top, w, fs=30, sel=True, attrs="", out_attrs="", gut=True, box_w=None):
    """c: dict(id, lines, n, out, err, oids). The code text starts at x = left + 105, y = top + 10.
    Output lines sit right under the box with no gap between them. oids: ids for output lines (fly sources)."""
    lines, n, lh = c.get("lines", [""]), c.get("n"), LH(fs)
    o = [f'<div id="{c["id"]}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;display:flex;flex-direction:column;gap:10px">']
    bar = f'<div style="width:7px;flex:none;border-radius:4px;background:{SEL if sel else "transparent"}"></div>'
    gutter = p(f"width:58px;flex:none;font-family:{MONO};font-size:22px;color:{GRAY};text-align:right;padding-top:{8 + (lh - 30) / 2:.0f}px", (f"[{n}]" if n else "[ ]") if gut else "")
    esc = (lambda s: s) if c.get("raw") else e
    txt = "".join(p(f"font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{INK}", esc(l) if l else "&#160;") for l in lines)
    tag = p(f"position:absolute;right:14px;bottom:8px;font-size:18px;color:{GRAY}", "Python")
    bw = f"width:{box_w + 85}px;" if box_w else ""
    o.append(f'<div style="{bw}display:flex;flex-direction:row;gap:10px;align-items:stretch">{bar}{gutter}'
             f'<div style="flex:1;position:relative;background:#FFFFFF;border:2px solid {LINE};border-radius:10px;padding:8px 18px;display:flex;flex-direction:column">{txt}{tag}</div></div>')
    if c.get("out"):
        oids, oat = c.get("oids", []), c.get("oattrs", [])
        col = lambda l: RED if c.get("err") and re.match(r"[A-Za-z]+(Error|Interrupt)", l) else INK
        o.append(f'<div{out_attrs} style="display:flex;flex-direction:column">' + "".join(
            p(f"margin-left:85px;padding:0 20px;font-family:{MONO};font-size:{fs}px;line-height:1.45;white-space:pre;color:{col(l)}", esc(l) if l else "&#160;", (f' id="{oids[j]}"' if j < len(oids) and oids[j] else "") + (oat[j] if j < len(oat) else ""))
            for j, l in enumerate(c["out"])) + '</div>')
    o.append('</div>')
    return o


def ly(top, i, fs=30):
    """Centre y of code line i of a cell drawn at top."""
    return top + 10 + i * LH(fs) + LH(fs) / 2


def oy(top, n, j, fs=30):
    """Centre y of output line j of a cell with n code lines."""
    return top + box_h(n, fs) + 10 + j * LH(fs) + LH(fs) / 2


def tw(s, fs=30):
    """Drawn width of a code string: Hangul is one em wide, everything else 0.6 em (JetBrains Mono)."""
    return sum(fs * (1.0 if '가' <= ch <= '힣' else 0.6) for ch in s)


def cx(left, s, fs=30):
    """x where the code string s starts... or ends: left + 105 + width of s."""
    return left + 105 + tw(s, fs)


def cbox(left, top, w, n, fs=30):
    """(x, y, w, h) of the code box of a cell, for line spotlights and run bands."""
    return (left + 85, top, w - 85, box_h(n, fs))


def hl(left, top, w, i, n=1, kind="run", order=1, fs=30):
    """Tints code lines i..i+n-1. Colors: green run, gray skip, red error, blue mark."""
    tint = {"run": "rgba(31,138,76,0.16)", "skip": "rgba(106,113,128,0.18)", "err": "rgba(163,49,49,0.14)", "mark": "rgba(36,89,201,0.13)"}[kind]
    at = f' data-build-in="fade order {order}"' if order else ""
    return f'<div{at} style="position:absolute;left:{left + 87}px;top:{top + 10 + i * LH(fs):.0f}px;width:{w - 89}px;height:{n * LH(fs):.0f}px;background:{tint};border-radius:6px"></div>'


def tag(x, y, text, color, order=None, size=28, anim="fade", lead=True):
    """A leader label: '← text', centred on y, no box."""
    at = f' data-build-in="{anim} order {order}"' if order else ""
    return p(f"position:absolute;left:{x:.0f}px;top:{y - size * 0.725:.0f}px;font-size:{size}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap",
             ("← " if lead else "") + e(text), at)


def anchor(sid, x, y, w, h):
    """An invisible box that a flying element starts from."""
    return f'<div id="{sid}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px"></div>'


def arrow(w=70, color="#C9CED8"):
    return f'<x-shape kind="arrow-right" style="width:{w}px;height:30px;flex:none;background:{color}"></x-shape>'


def fix(left, top, bad, good, order, size=30, raw=False):
    """The wrong line struck through, an arrow, the right line."""
    return (f'<div data-build-in="rise order {order}" style="position:absolute;left:{left}px;top:{top}px;width:1728px;display:flex;flex-direction:row;align-items:center;gap:22px">'
            + p(f"font-size:{size}px;font-weight:900;color:{RED}", "✕")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{RED};text-decoration:line-through;text-decoration-thickness:3px;white-space:pre", e(bad))
            + arrow()
            + p(f"font-size:{size}px;font-weight:900;color:{GR}", "✓")
            + p(f"font-family:{MONO};font-size:{size}px;font-weight:700;color:{INK};background:#E6F4EC;border:3px solid {GR};border-radius:14px;padding:6px 20px;white-space:pre", good if raw else e(good)) + '</div>')


def morph_fix(fid, left, top, bad, good, o1, o2, size=30):
    """A fix drawn as a code morph: the wrong line (red, struck) comes in on o1, then on o2 its pieces move into the right
    line (green box) at the same place. bad and good are lists of (key, text); a key in both is the same piece.
    The PDF shows only the right line."""
    code = lambda parts, extra: "".join(tok(k, e(s), extra) for k, s in parts)
    st = f"position:absolute;top:{top}px;font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.45;white-space:pre;padding:6px 20px;border-radius:14px"
    x_ = tok("x", "✕", f"width:40px;padding-right:20px;font-family:{SANS};font-weight:900;text-decoration:none")
    return [p(st + f";left:{left - 20}px;color:{RED};border:3px solid transparent", x_ + code(bad, "text-decoration:line-through;text-decoration-thickness:3px"),
              f' id="{fid}" data-build-in="fade order {o1}"' + MORPH_FROM()),
            p(f"position:absolute;left:{left}px;top:{top + 9}px;font-size:{size}px;font-weight:900;line-height:1.45;color:{GR}", "✓", f' data-build-in="fade order {o2}"'),
            p(st + f";left:{left + 60}px;color:{INK};background:#E6F4EC;border:3px solid {GR}", code(good, ""), MORPH(o2, fid))]


def group(parts, attrs=""):
    """Wraps absolutely placed parts in one element (for STAGGER, or a part blur() keeps sharp). The wrapper sits at
    (40, 30) with no height so check.js sees it inside the slide; each part's first left/top is moved by the same amount."""
    sh = lambda s: re.sub(r"left:(-?[\d.]+)(px)?;top:(-?[\d.]+)(px)?", lambda m: f"left:{float(m.group(1)) - 40:g}px;top:{float(m.group(3)) - 30:g}px", s, count=1)
    return [f'<div{attrs} style="position:absolute;left:40px;top:30px;width:1840px">'] + [sh(x) for x in parts] + ['</div>']


def is_code(c):
    return c.isascii() or re.search(r'[A-Za-z_]\.|[\[\]"=(]', c) is not None


def plain_rows(left, top, w, rows, widths, order0=None, rh=78, head_=None, fs=28, row_attrs=None):
    """A light table: gray header over a dark rule, rows split by hairlines, no boxes.
    Returns the parts and the y of each row (for spotlights)."""
    o, ys, y = [], [], top
    if head_:
        o.append(f'<div style="position:absolute;left:{left}px;top:{y}px;width:{w}px;height:48px;display:flex;flex-direction:row;align-items:center;gap:20px;border-bottom:3px solid {INK}">'
                 + "".join(p(f"width:{cw}px;flex:none;font-size:24px;font-weight:700;color:{GRAY}", e(c)) for c, cw in zip(head_, widths)) + '</div>')
        y += 48
    for i, r in enumerate(rows):
        at = f' data-build-in="rise order {order0 + i}"' if order0 else ""
        at += (row_attrs[i] if row_attrs else "")
        inner = "".join(p(f"width:{cw}px;flex:none;font-family:{MONO if is_code(c) else SANS};font-size:{fs}px;font-weight:700;line-height:1.3;color:{INK};white-space:pre", e(c)) for c, cw in zip(r, widths))
        o.append(f'<div{at} style="position:absolute;left:{left}px;top:{y}px;width:{w}px;height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:20px;border-bottom:2px solid {HAIR}">{inner}</div>')
        ys.append(y)
        y += rh
    return o, ys


def seg(parts, size=40):
    return p(f"font-family:{MONO};font-size:{size}px;font-weight:700;line-height:1.5;color:{W_};white-space:pre",
             "".join(f'<span style="color:{c}">{e(t)}</span>' for t, c in parts))


EB1, EB2, EB3, EB4, EB5, EB6 = "1. 왜 필요한가", "2. __str__", "3. __repr__", "4. 상품 여러 개 다루기", "5. 오류와 함정", "6. 실습"
B_INIT = ["class Product:", "    def __init__(self, name, price):", "        self.name = name", "        self.price = price"]
B_STR = ["    def __str__(self):", '        return f"{self.name} {self.price:,}원"']
B_REPR = ["    def __repr__(self):", "        return f\"Product('{self.name}', {self.price})\""]
AB = ['a = Product("연필", 1000)', 'b = Product("지우개", 1200)']
ADDR = "0x7f6735bb38c0"


def widest(lines, fs):
    return max(tw(l, fs) for l in lines)


# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       f'<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 파이썬 프로그래밍 14강</p>',
       f'<h1{SLAM(1)} style="font-size:76px;font-weight:900;line-height:1.1;color:#F6F5F1">객체를 글자로<br>보여 주기<br>__str__, __repr__</h1>',
       f'<p style="font-size:40px;line-height:1.4;color:#BFC6D4">print하면<br>상품 이름과 가격이 보이게 만들기</p>',
       '<div id="cov-code" style="position:absolute;left:900px;top:300px;width:900px;height:480px;background:#252B36;border-radius:24px;padding:44px 48px;display:flex;flex-direction:column;justify-content:center;gap:16px">']
for line, c in [("class Product:", CK), ("    def __str__(self):", W_), ('        return "연필 1,000원"', CS), ("", W_),
                ("print(a)", CA), ("# 연필 1,000원", "#9AA1AE"), ("# (전에는 <__main__.Product object at ...>)", "#9AA1AE")]:
    cov.append(p(f"font-family:{MONO};font-size:30px;font-weight:700;line-height:1.45;color:{c};white-space:pre", e(line) if line else "&#160;"))
cov.append('</div>')
cov.append(shine(2, "cov-code"))
W("cover", cov, "13강에서 상품 클래스를 만들었어요. 그런데 상품 객체를 print하면 이름과 가격 대신 클래스 이름과 메모리 주소만 나왔어요. 이번 강의에서는 객체를 출력할 때 무엇을 보여 줄지 직접 정해요. 이때 쓰는 메서드가 __str__과 __repr__이에요. 두 메서드가 언제 호출되고 무엇이 다른지 확인한 다음, 상품 여러 개를 정렬하고 판매할 때마다 재고가 줄어드는 클래스를 만들어요.", ("intro", "들어가기"))
ORDER.append("toc")

# ---------- ready: a plain checklist and the four steps, no cards ----------
o = [sec("ready")] + head("들어가기", "13강의 노트북을 이어서 써요", JP)
rows_, _ = plain_rows(96, 196, 780, [("class, __init__, self", "13강"), ("메서드와 a.intro()", "13강"), ("f-string과 칸 맞추기", "2강"), ("return과 print의 차이", "8강"), ("sorted와 key=lambda", "11강")],
                      [620, 100], head_=["알고 있어야 하는 것", "배운 곳"], rh=96, fs=30,
                      row_attrs=[f' data-build-in="rise order 1"{DELAY(i * 90)}' for i in range(5)])
o += rows_
o.append(p(f"position:absolute;left:1000px;top:196px;font-size:24px;font-weight:700;color:{GRAY}", "노트북 다시 열기"))
for i, part in enumerate([p(f"font-size:32px;color:{INK}", "VS Code로 hello-uv 폴더 열기"),
                          p(f"font-size:32px;color:{INK}", "탐색기에서") + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{JP}", "basics.ipynb") + p(f"font-size:32px;color:{INK}", "열기"),
                          p(f"font-size:32px;color:{INK}", "오른쪽 위 커널이 .venv인지 확인"),
                          p(f"font-size:32px;color:{INK}", "셀에 적고") + kbd("Shift+Enter", 28) + p(f"font-size:32px;color:{INK}", "로 실행")]):
    o.append(f'<div data-build-in="rise order {i + 2}" style="position:absolute;left:1000px;top:{262 + i * 112}px;width:824px;height:80px;display:flex;flex-direction:row;align-items:center;gap:20px">'
             + p(f"width:56px;height:56px;flex:none;border-radius:50%;background:{JP};color:#FFFFFF;font-size:30px;font-weight:900;line-height:56px;text-align:center", str(i + 1)) + part + '</div>')
W("ready", o, "터미널과 Git 10강에서 만든 hello-uv 폴더를 VS Code로 열고, basics.ipynb를 다시 열어요. 13강에서 만든 Product 클래스를 이어서 써요. 왼쪽 목록에는 이번에 다시 쓰는 내용과 배운 강의를 적었어요. 기억나지 않는 내용이 있으면 그 강의를 먼저 다시 보세요. 이번에 배울 두 메서드는 문자열을 return해야 해서, 8강에서 배운 return과 print의 차이를 꼭 알고 있어야 해요. 11강의 sorted와 key=lambda는 4파트에서 써요. 슬라이드의 출력은 모두 tools/demo.sh로 hello-uv 커널에서 같은 셀을 실제로 실행한 결과예요. 0x로 시작하는 주소는 실행할 때마다 달라져요.")

# ---------- part 1 ----------
o = [sec("w-why")] + head(EB1, "값이 보이는 숫자와 리스트, 주소만 나오는 상품 객체", K1)
c1 = {"id": "c-w1", "lines": ["print(3)", 'print("연필")', "print([1, 2])"], "n": 1, "out": ["3", "연필", "[1, 2]"]}
o += cell(c1, 96, 196, 760, 30, sel=False)
o.append(tag(500, oy(196, 3, 1), "넣은 값이 그대로 나와요", GR))
c2 = {"id": "c-w2", "lines": B_INIT + [""] + AB + ["print(a)", "print([a, b])"], "n": 2, "err": False,
      "out": [f"<__main__.Product object at {ADDR}>", "[<__main__.Product object at 0x7f6735bb38c0>, <__main__.Product object at 0x7f6735dc4a50>]"]}
o += cell(c2, 96, 500, 1728, 28, attrs=' data-build-in="rise order 1"', box_w=900)
y0 = oy(500, 9, 0, 28)
o.append(underline(2, 201, int(cx(96, c2["out"][0], 28)), int(y0 + 17), RED))
o.append(tag(cx(96, c2["out"][0], 28) + 40, y0, "클래스 이름과 주소만 나와요", RED, 2))
W("w-why", o, "숫자, 문자열, 리스트를 print하면 넣은 값이 그대로 나와요. 그런데 13강에서 본 것처럼 직접 만든 상품 객체를 print하면 꺾쇠괄호 안에 클래스 이름과 주소만 나오고, 리스트에 담아 출력해도 마찬가지예요. 이 출력을 앞으로 기본 모양이라고 부를게요. int, str, list는 파이썬에 들어 있는 클래스라서 어떻게 보여 줄지 이미 정해져 있어요. Product는 우리가 만든 클래스라서 보여 줄 방법을 클래스 안에 직접 적어야 해요. 주소는 실행할 때마다 달라요. 이 파트는 새 커널에서 시작해서 셀 번호가 [1]부터예요.", ("p1", "왜 필요한가"))

# w-big: the class is the hero; each trigger on the left draws a line to the method Python looks for
o = [sec("w-big")] + head(EB1, "정해진 순간에 파이썬이 호출하는 메서드", K1)
MX, MW = 1250, 574
o.append(f'<div style="position:absolute;left:{MX}px;top:196px;width:{MW}px;height:720px;background:{MDBG};border:6px dashed {MD};border-radius:30px"></div>')
o.append(f'<div style="position:absolute;left:{MX + 36}px;top:222px;display:flex;flex-direction:row;align-items:center;gap:14px">'
         + p(f"font-size:22px;font-weight:700;color:#FFFFFF;background:{MD};border-radius:10px;padding:4px 14px", "클래스") + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{MD}", "class Product") + '</div>')
METH = [("__init__", 340, BR), ("__str__", 480, BR), ("__repr__", 655, BR), ("intro", 810, GRAY)]
for name, y, c in METH:
    o.append(p(f"position:absolute;left:{MX + 60}px;top:{y - 32}px;font-family:{MONO};font-size:44px;font-weight:700;line-height:64px;color:{c}", e(name)))
TRIG = [('Product("연필", 1000)', 340, 340, K3, 1), ("print(a)", 480, 480, K2, 2), ("셀 마지막 줄의 a", 600, 655, K3, 3), ("print([a, b])", 710, 655, K3, 4), ("a.intro()", 810, 810, GRAY, 5)]
svg = []
x0 = 600
for text, y, ty, c, k in TRIG:
    o.append(p(f"position:absolute;left:96px;top:{y - 30}px;font-family:{MONO if is_code(text) else SANS};font-size:36px;font-weight:700;line-height:60px;color:{INK};white-space:nowrap", e(text), f' data-build-in="fade order {k}"'))
    svg.append((k, f'<circle cx="{MX - 14}" cy="{ty}" r="7" fill="{c}" stroke="none"/>', c))
    svg.append((k, f'<path d="M{x0},{y} C{x0 + 220},{y} {MX - 260},{ty} {MX - 20},{ty}"/>', c))
for k, d, c in svg:
    o.append(f'<svg data-build-in="draw order {k}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
             f'<g fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round">{d}</g></svg>')
o.append(p(f"position:absolute;left:{MX + 60}px;top:{810 + 38}px;font-size:24px;font-weight:700;color:{GRAY}", "직접 지은 메서드는 직접 호출해요", ' data-build-in="fade order 5"'))
o.append(caption("이름 앞뒤에 밑줄이 두 개씩 붙은 메서드는 언제 호출될지 정해져 있어요.", 950, 6))
W("w-big", o, "이름 앞뒤에 밑줄이 두 개씩 붙은 메서드는 언제 호출할지 파이썬이 정해 둔 메서드예요. 13강의 __init__도 그중 하나라서, 객체를 만들 때 파이썬이 클래스에서 찾아 호출했어요. print할 때는 __str__을, 셀 마지막 줄이나 리스트 안에서 보여 줄 때는 __repr__을 찾아요. 클래스에 이름만 맞게 적어 두면 되고, 우리가 직접 호출하지 않아도 돼요. __str__도 __repr__도 클래스에 없으면 앞 장에서 본 기본 모양이 나와요. 반면 intro처럼 우리가 이름을 지은 메서드는 직접 호출해야 실행돼요.")

# w-min: the returned text flies from the return line to the output
o = [sec("w-min")] + head(EB1, "가장 짧은 __str__: 문자열 하나만 반환하기", K1)
FS = 36
cm = {"id": "c-w3", "lines": B_INIT + ["", "    def __str__(self):", '        return "상품이에요"', "", 'a = Product("연필", 1000)', "print(a)"], "n": 3, "out": ["상품이에요"]}
o += cell(cm, 96, 196, 1000, FS, out_attrs=' data-build-in="fly order 2" data-from="w-min-ret"')
o.append(hl(96, 196, 1000, 5, 2, "run", 1, FS))
rx = cx(96, '        return ', FS)
o.append(anchor("w-min-ret", rx, ly(196, 6, FS) - 24, tw('"상품이에요"', FS), 48))
o.append(tag(1130, ly(196, 6, FS), "print하지 않고 return해요", GR, 1))
o.append(tag(cx(96, "상품이에요", FS) + 40, oy(196, 10, 0, FS), "__str__이 반환한 문자열이 출력돼요", K1, 3))
W("w-min", o, "가장 짧은 __str__을 만들어요. 클래스 안에 def __str__(self):를 적고 문자열 하나를 return했어요. print(a)를 실행하면 주소 대신 상품이에요가 나와요. a의 클래스에 있는 __str__이 호출되고, 이 메서드가 반환한 문자열을 print가 출력한 거예요. __str__ 안에서는 print하지 않고, 8강에서 배운 return으로 문자열을 반환해야 해요. 지금은 어떤 상품을 출력해도 똑같이 상품이에요가 나와요. 다음 파트에서 이름과 가격이 들어가게 바꿔요.")

# ---------- part 2 ----------
o = [sec("s-basic")] + head(EB2, "self의 속성을 넣으면 상품마다 다르게 나와요", K2)
FS = 32
# paired colors: {self.name} and the name in each output share orange, {self.price:,} and the price share blue
mk = lambda s, c, k: f'<span{MARK(k)} style="color:{c};background:{c}1F;border-radius:6px">{e(s)}</span>'
SB = [e(l) for l in B_INIT] + [""] + [e(B_STR[0]), e('        return f"') + mk("{self.name}", OR, 2) + e(" ") + mk("{self.price:,}", BL, 3) + e('원"')] + [""] + [e(l) for l in AB] + ["print(a)", "print(b)"]
cs = {"id": "c-s1", "raw": True, "lines": SB, "n": 1,
      "out": [mk("연필", OR, 2) + " " + mk("1,000", BL, 3) + "원", mk("지우개", OR, 2) + " " + mk("1,200", BL, 3) + "원"]}
o += cell(cs, 96, 196, 1220, FS)
o.append(hl(96, 196, 1220, 5, 2, "run", 1, FS))
o.append(tag(1350, ly(196, 6, FS), "고객에게 보여 줄 문구", K2, 1))
o.append(tag(cx(96, "지우개 1,200원", FS) + 50, oy(196, 12, 0, FS), "print(a): self가 a", K2, 4))
o.append(tag(cx(96, "지우개 1,200원", FS) + 50, oy(196, 12, 1, FS), "print(b): self가 b", K2, 4))
W("s-basic", o, "__str__ 안에서 self를 쓰면 반환하는 문자열이 상품마다 달라져요. 2강의 f-string에 self.name과 self.price를 넣고, 가격에는 천 단위 콤마를 넣었어요. print(a)에서는 self가 a라서 연필 1,000원이, print(b)에서는 self가 b라서 지우개 1,200원이 나와요. __str__에는 상품 목록이나 주문 확인 메일처럼 고객이 읽을 문구를 적어요. 이 파트는 새 커널에서 시작해서 셀 번호가 [1]부터예요.", ("p2", "__str__"))

o = [sec("s-where")] + head(EB2, "__str__은 str()과 f-string에서도 호출돼요", K2)
FS = 34
c2a = {"id": "c-s2", "lines": ["print(str(a))", 'print(f"주문: {a}")', 'print("오늘의 상품:", b)'], "n": 2, "out": ["연필 1,000원", "주문: 연필 1,000원", "오늘의 상품: 지우개 1,200원"]}
o += cell(c2a, 96, 196, 1000, FS)
TX = 1160
for i, t in enumerate(["1강에서 쓴 str()에 넣었어요", "f-string 중괄호에 넣었어요", "print에 쉼표로 넘겼어요"]):
    o.append(lspot(i + 1, *cbox(96, 196, 1000, 3, FS), 196 + 10 + i * LH(FS), LH(FS), bar=K2))
    o.append(tag(TX, ly(196, i, FS), t, K2, i + 1))
o.append(lspot_off(4))
c3a = {"id": "c-s3", "lines": ['msg = "출고할 상품: " + str(a)', "print(msg)"], "n": 3, "out": ["출고할 상품: 연필 1,000원"]}
T3 = 600
o += cell(c3a, 96, T3, 1000, FS, attrs=' data-build-in="rise order 4"')
o.append(tag(TX, ly(T3, 0, FS), "문자열로 바꿔서 더했어요", K2, 4))
o.append(caption("객체를 문자열로 바꿔야 할 때마다 __str__이 호출돼요.", 920, 5))
W("s-where", o, "__str__은 print(a)뿐 아니라 다른 코드에서도 호출돼요. 1강에서 숫자를 문자열로 바꾸던 str()에 상품을 넣거나, f-string 중괄호에 넣거나, print에 쉼표로 여러 개를 넘길 때예요. 모두 객체를 문자열로 바꿔야 하는 코드예요. 아래 셀처럼 str(a)로 바꾼 문자열은 다른 문자열과 더할 수도 있어요.")

o = [sec("s-intro")] + head(EB2, "직접 호출하는 intro, 파이썬이 호출하는 __str__", K2)
FS = 26
for k, (lbl, col, lines) in enumerate([("13강의 intro", GRAY, ["    def intro(self):", '        print(self.name, self.price, "원")', "", "a.intro()", "print(a)   # 여전히 <... object>"]),
                                       ("__str__", K2, ["    def __str__(self):", '        return f"{self.name} {self.price:,}원"', "", "print(a)", 'f"주문: {a}"'])]):
    left = 96 + k * 882
    # one group per side, so blur() keeps the label, the cell and its pen mark sharp together
    g = [p(f"position:absolute;left:{left + 105}px;top:196px;font-family:{MONO};font-size:28px;font-weight:700;color:{col}", e(lbl))]
    g += cell({"id": f"c-si{k}", "lines": lines}, left, 246, 846, FS, sel=False, gut=False)
    if k == 0:
        y4 = ly(246, 4, FS)
        xu = 96 + 105 + int(tw("print(a)   ", FS))
        g.append(underline(1, xu, xu + int(tw("# 여전히 <... object>", FS)), int(y4 + 19), RED))
    o += group(g, f' id="si-{k}"')
o.append(blur(1, "si-0"))
o.append(blur(2, "si-1"))
o.append(blur_off(3))
rows_, _ = plain_rows(96, 560, 1728, [["호출하는 방법", "a.intro()라고 직접 적어요", "print, str, f-string에서 자동으로"],
                                      ["안에서 하는 일", "바로 print해요", "문자열을 return해요"],
                                      ["다른 문자열과 잇기", "반환한 값이 없어서 못 이어요", "f-string이나 +로 이어요"]],
                      [300, 680, 680], order0=3, rh=96, head_=["", "intro", "__str__"], fs=30)
o += rows_
W("s-intro", o, "13강에서 만든 intro로도 상품 정보를 볼 수 있었어요. 하지만 a.intro()라고 직접 호출해야 하고, 안에서 바로 print해요. 그래서 print(a)에서는 여전히 주소가 나오고, intro로 출력한 내용은 주문 확인 메일에 넣을 수도 없어요. __str__은 print, str, f-string에서 자동으로 호출되고 문자열을 반환해요. 반환한 문자열은 변수에 담거나 다른 문자열에 이어서 쓸 수 있어요.")

# ---------- part 3 ----------
o = [sec("r-cell")] + head(EB3, "__str__을 만들었는데도 주소가 나오는 곳", K3)
FS = 28
cr = {"id": "c-r1", "lines": B_INIT + [""] + B_STR + [""] + AB + ["a"], "n": 1, "out": ["<__main__.Product at 0x7febaa53c6e0>"]}
o += cell(cr, 96, 196, 1240, FS)
o.append(hl(96, 196, 1240, 10, 1, "mark", 1, FS))
o.append(tag(cx(96, "a", FS) + 40, ly(196, 10, FS), "print 없이 셀 마지막 줄에 a만", BL, 1))
yo = oy(196, 11, 0, FS)
o.append(box(2, 193, int(yo - 22), int(tw(cr["out"][0], FS)) + 16, 44, RED))
o.append(tag(cx(96, cr["out"][0], FS) + 60, yo, "__str__이 호출되지 않아요", RED, 2))
T2 = 800
cr2 = {"id": "c-r2", "lines": ["print([a, b])"], "n": 2, "out": ["[<__main__.Product object at 0x7febaa53c6e0>, <__main__.Product object at 0x7febaa7fb890>]"]}
o += cell(cr2, 96, T2, 1728, FS, attrs=' data-build-in="rise order 3"', box_w=1155)
o.append(tag(cx(96, "print([a, b])", FS) + 40, ly(T2, 0, FS), "리스트 안의 상품도 마찬가지예요", RED, 3))
o.append(underline(4, 201, int(cx(96, cr2["out"][0], FS)), int(oy(T2, 1, 0, FS) + 20), RED))
W("r-cell", o, "__str__을 만들었는데도 주소가 나오는 곳이 두 군데 있어요. 하나는 셀 마지막 줄에 print 없이 a만 적었을 때예요. 터미널과 Git 11강에서 배운 대로 셀 마지막 줄의 값은 print하지 않아도 보이는데, 이때는 __str__이 호출되지 않아요. 노트북에서는 object라는 말이 빠져서 모양이 조금 달라요. 다른 하나는 상품을 리스트에 담아 print했을 때예요. 두 곳에서는 모두 __repr__이라는 메서드가 호출되는데, 아직 만들지 않아서 기본 모양이 나왔어요. 이 파트는 새 커널에서 시작해서 셀 번호가 [1]부터예요.", ("p3", "__repr__"))

# r-known: the big 연필 and '연필' fly out of the outputs they came from
o = [sec("r-known")] + head(EB3, "연필과 '연필'로 보는 str과 repr의 차이", K3)
FS = 32
o += cell({"id": "c-r3", "lines": ['"연필"'], "n": 3, "out": ["'연필'"], "oids": ["rk-repr"]}, 96, 196, 820, FS)
o += cell({"id": "c-r4", "lines": ['print("연필")', 'print(["연필", "지우개"])', 'print(str("연필"))', 'print(repr("연필"))'], "n": 4,
           "out": ["연필", "['연필', '지우개']", "연필", "'연필'"], "oids": ["rk-str"]}, 96, 400, 820, FS)
o.append(f'<div style="position:absolute;left:1370px;top:220px;width:3px;height:600px;background:{HAIR}"></div>')
for k, (lbl, big, sub, col, src) in enumerate([("str  고객용", "연필", "print, str()", K2, "rk-str"), ("repr  개발자용", "'연필'", "셀 마지막 줄, 리스트 안, repr()", K3, "rk-repr")]):
    x = 1000 + k * 430
    o.append(p(f"position:absolute;left:{x}px;top:220px;width:400px;font-size:30px;font-weight:700;color:{col}", e(lbl), f' data-build-in="fade order {k + 1}"'))
    o.append(p(f"position:absolute;left:{x}px;top:300px;font-family:{MONO};font-size:110px;font-weight:700;line-height:180px;color:{INK};white-space:pre", e(big), f' data-build-in="fly order {k + 1}" data-from="{src}"'))
    o.append(p(f"position:absolute;left:{x}px;top:520px;width:{400 if k == 0 else 394}px;font-size:26px;line-height:1.45;color:{SUB}", e(sub), f' data-build-in="fade order {k + 1}"'))
o.append(ring(3, 1430, 332, int(tw("'연필'", 110)) - 8, 116, TEAL))
o.append(caption("repr에는 문자열이라는 것을 알 수 있게 따옴표가 붙어요.", 920, 3))
W("r-known", o, "str과 repr의 차이는 앞 강의에서 이미 본 적이 있어요. 셀 마지막 줄에 연필이라는 문자열을 적으면 따옴표가 붙어서 나오고, print하면 따옴표 없이 나와요. 2강에서 리스트를 출력했을 때 안의 문자열마다 따옴표가 붙어 있던 것도 같은 이유예요. 파이썬에서 값을 문자열로 바꾸는 방법은 두 가지예요. str로 바꾸면 읽기 좋게 따옴표 없이 나오고, repr로 바꾸면 문자열이라는 것을 알 수 있게 따옴표까지 나와요. str()과 repr() 함수로 직접 확인해 보세요. 상품 객체를 두 방법으로 바꿨을 때 무엇이 나올지는 클래스의 __str__과 __repr__에 적어요.")

o = [sec("r-basic")] + head(EB3, "__repr__까지 만들면 셀과 리스트에서도 값이 보여요", K3)
FS = 26
c5 = {"id": "c-r5", "lines": B_INIT + [""] + B_STR + [""] + B_REPR + [""] + AB + ["a"], "n": 5, "out": ["Product('연필', 1000)"]}
o += cell(c5, 96, 196, 1100, FS)
o.append(hl(96, 196, 1100, 8, 2, "run", 1, FS))
# the two new lines are small at 26px: the camera moves in on them once, then comes back for the tags
o.append(zoom(1, 96 + 85, 196 + 10 + 8 * LH(FS), 1015, 2 * LH(FS), 40, 2.2))
o.append(zoom_off(2))
o.append(tag(1240, ly(196, 8.5, FS), "개발자가 값을 확인할 때 볼 내용", K3, 2))
o.append(tag(1240, ly(196, 8.5, FS) + 44, "보통 객체를 다시 만드는 코드를 적어요", K3, 2, size=24, lead=False))
yo = oy(196, 14, 0, FS)
o.append(box(3, 186, int(yo - 22), int(tw(c5["out"][0], FS)) + 30, 44, TEAL))
o.append(tag(cx(96, c5["out"][0], FS) + 50, yo, "셀 마지막 줄에서도 값이 보여요", K3, 3))
T6 = 812
c6 = {"id": "c-r6", "lines": ["print(a)", "print([a, b])"], "n": 6, "out": ["연필 1,000원", "[Product('연필', 1000), Product('지우개', 1200)]"]}
o += cell(c6, 96, T6, 1728, FS, attrs=' data-build-in="rise order 4"', box_w=1015)
ox = cx(96, c6["out"][1], FS) + 50
o.append(tag(ox, oy(T6, 2, 0, FS), "print(a)는 여전히 __str__", K2, 4, size=26) .replace('data-build-in="fade order 4"', 'data-build-in="fade order 4" data-delay="300"'))
o.append(tag(ox, oy(T6, 2, 1, FS), "리스트 안은 __repr__", K3, 4, size=26).replace('data-build-in="fade order 4"', 'data-build-in="fade order 4" data-delay="450"'))
W("r-basic", o, "이번에는 __repr__까지 만들어요. __repr__에는 개발자가 값을 확인할 때 볼 내용을 적는데, 보통 그 객체를 다시 만드는 코드를 적어요. Product('연필', 1000)을 복사해서 셀에서 실행하면 이름과 가격이 같은 상품이 만들어져요. 이름 양쪽의 따옴표는 f-string 안에 직접 적은 거예요. 이제 셀 마지막 줄과 리스트 안에서도 주소 대신 Product('연필', 1000)이 나와요. print(a)에서는 여전히 __str__이 반환한 문자열이 나와요.")

# r-who: a plain table; the spotlight walks down the rows
o = [sec("r-who")] + head(EB3, "출력하는 방법에 따라 호출되는 메서드", K3)
CW = [440, 360, 460, 388]
rows_, ys = plain_rows(96, 196, 1728, [['Product("연필", 1000)', "__init__", "객체가 만들어져요", "TypeError"],
                                       ["print(a), str(a), f\"{a}\"", "__str__", "연필 1,000원", "<... object at 0x...>"],
                                       ["셀 마지막 줄의 a", "__repr__", "Product('연필', 1000)", "<... at 0x...>"],
                                       ["print([a, b])", "값마다 __repr__", "[Product('연필', 1000), ...]", "[<... object ...>, ...]"],
                                       ["a.intro()", "intro", "연필 1000 원", "AttributeError"]],
                       CW, rh=104, head_=["실행하는 코드", "호출되는 메서드", "메서드가 모두 있을 때", "메서드가 하나도 없을 때"], fs=27)
o += rows_
for i, y in enumerate(ys):
    o.append(spot(i + 1, 96, y, 1728, 104, pad=6, r=12))
o.append(spot_off(6))
o.append(caption("고객이 읽을 문구는 __str__에, 개발자가 확인할 내용은 __repr__에 적어요.", 840, 6))
W("r-who", o, "코드마다 어느 메서드가 호출되는지 표로 모았어요. 한 줄씩 짚어 가며 보세요. 객체를 만들 때는 __init__, print와 str과 f-string에서는 __str__, 셀 마지막 줄과 리스트 안에서는 __repr__이 호출돼요. 오른쪽 두 열에는 메서드가 모두 있을 때와 하나도 없을 때의 결과를 적었어요. __init__이 없는 클래스에 값을 넣으면 TypeError: Product() takes no arguments가 나요. intro는 우리가 이름을 지은 메서드라서 직접 호출할 때만 실행돼요. 고객이 읽을 문구는 __str__에, 개발하면서 값을 확인할 내용은 __repr__에 적어요.")

# ---------- 어느 메서드가 호출될까: a slide students press in the browser (tools/lab_who.js) ----------
LW_CSS = ("<style>"
          "#r-lab button{font-family:" + SANS.replace("'", '"') + ";font-size:26px;font-weight:700;border-radius:14px;padding:10px 20px;cursor:pointer;border:3px solid #C9CED8;background:#FFFFFF;color:#1D2330}"
          "#r-lab button:disabled{opacity:.5;cursor:default}"
          "#r-lab #lw-asks button{font-family:" + MONO.replace("'", '"') + ";font-size:26px;height:64px}"
          "#r-lab #lw-asks button.lw-on{border-color:#0F7C86;background:#E2F2F3}"
          "#r-lab .lw-tg{background:#1F8A4C;border-color:#1F8A4C;color:#FFFFFF}"
          "#r-lab .lw-tg.lw-off{background:#FFFFFF;border-color:#C9CED8;color:#6A7180}"
          "#r-lab [data-st]{transition:all .3s}"
          "#r-lab [data-st=look]{border-color:#B26A00!important;background:#FFF4E0!important;transform:scale(1.06)}"
          "#r-lab [data-st=yes]{border-color:#1F8A4C!important;background:#E3F3E8!important}"
          "#r-lab [data-st=no]{border-color:#A33131!important;background:#F8E6E6!important;opacity:.8}"
          "#r-lab [data-st=skip]{opacity:.35;border-style:dashed!important}"
          "#r-lab #lw-out{transition:opacity .25s}"
          "</style>")


def cl(txt, sid=None, fs=25):
    idp = f' id="{sid}"' if sid else ""
    return p(f"height:50px;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:50px;color:{W_};white-space:pre", txt, idp)


def sp(t, c):
    return f'<span style="color:{c}">{e(t)}</span>'


def lbl(x, y, t, c=GRAY):
    return p(f"position:absolute;left:{x}px;top:{y}px;font-size:24px;font-weight:700;color:{c}", e(t))


o = [sec("r-lab"), LW_CSS] + head(EB3, "눌러 보기: 어느 메서드가 호출될까요", K3)
o.append('<div style="position:absolute;left:96px;top:196px;width:900px;height:520px;background:#252B36;border-radius:22px;padding:30px 34px">'
         + cl(sp("class", CK) + " Product:")
         + cl("    " + sp("def", CK) + " " + sp("__init__", CM) + "(" + sp("self", CS) + ", name, price): ...")
         + '<div id="lw-str" style="border-radius:10px;transition:all .3s">'
         + cl("    " + sp("def", CK) + " " + sp("__str__", CM) + "(" + sp("self", CS) + "):")
         + cl("        " + sp("return", CK) + " " + sp('f"{self.name} {self.price:,}원"', CA)) + '</div>'
         + '<div id="lw-repr" style="border-radius:10px;transition:all .3s">'
         + cl("    " + sp("def", CK) + " " + sp("__repr__", CM) + "(" + sp("self", CS) + "):")
         + cl("        " + sp("return", CK) + " " + sp("f\"Product('{self.name}', {self.price})\"", CA)) + '</div>'
         + cl("&#160;") + cl(sp("a", CS) + ' = Product("연필", 1000)') + cl(sp("b", CS) + ' = Product("지우개", 1200)') + '</div>')
o.append('<div style="position:absolute;left:96px;top:744px;width:860px;display:flex;flex-direction:row;gap:16px;align-items:center">'
         + p(f"font-size:26px;font-weight:700;color:{SUB}", "클래스에")
         + '<button class="lw-tg">__str__ <span id="lw-t-str">있음</span></button><button class="lw-tg">__repr__ <span id="lw-t-repr">있음</span></button>'
         + p(f"font-size:24px;color:{GRAY}", "눌러서 빼거나 넣기") + '</div>')
RX = 1040
o.append(lbl(RX, 196, "① 출력하는 방법", K3))
o.append(f'<div id="lw-asks" style="position:absolute;left:{RX}px;top:240px;width:784px;display:grid;grid-template-columns:1fr 1fr;gap:14px">'
         + '<button data-k="print">print(a)</button><button data-k="fstr">f"주문: {a}"</button>'
         + '<button data-k="cell">셀 마지막 줄 a</button><button data-k="list">print([a, b])</button></div>')
o.append(lbl(RX, 430, "② 파이썬이 클래스에서 찾는 순서", K3))
lane_ = ""
for i, (k, t) in enumerate([("str", "__str__"), ("repr", "__repr__"), ("base", "기본 모양")]):
    if i:
        lane_ += '<x-shape kind="arrow-right" style="width:40px;height:26px;background:#C9CED8"></x-shape>'
    lane_ += (f'<div id="lw-l-{k}" data-st="idle" style="width:216px;height:116px;flex:none;background:{CARD};border:3px solid {LINE};border-radius:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
              + p(f"font-family:{MONO if k != 'base' else SANS};font-size:30px;font-weight:700;color:{INK}", e(t))
              + p(f"height:30px;font-size:22px;font-weight:700;color:{SUB}", "", f' id="lw-s-{k}"') + '</div>')
o.append(f'<div style="position:absolute;left:{RX}px;top:474px;width:784px;display:flex;flex-direction:row;align-items:center;gap:12px">{lane_}</div>')
o.append(lbl(RX, 640, "③ 출력", JP))
o.append(f'<div style="position:absolute;left:{RX}px;top:684px;width:784px;min-height:64px;border-bottom:3px solid {HAIR};display:flex;flex-direction:row;gap:16px;align-items:baseline">'
         + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{JP}", "", ' id="lw-n"')
         + p(f"flex:1;min-width:0;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.45;color:{INK};white-space:pre-wrap;overflow-wrap:anywhere", "", ' id="lw-out"') + '</div>')
o.append(f'<div style="position:absolute;left:96px;top:880px;width:1728px;border-left:8px solid {TEAL};padding:6px 0 6px 28px">'
         + p(f"font-size:32px;font-weight:700;line-height:1.4;color:{INK}", "①의 버튼을 하나 눌러 보세요. 브라우저로 연 슬라이드에서만 움직여요.", ' id="lw-msg"') + '</div>')
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab_who.js")) as f:
    o.append('<script type="text/slide-js">\n' + f.read() + '</script>')
W("r-lab", o, "앞 장의 표를 직접 눌러 보며 확인하는 장이에요. 브라우저로 연 슬라이드에서만 버튼을 누를 수 있어요. 오른쪽 위에서 출력하는 방법을 하나 고르면, 파이썬이 메서드를 찾는 순서대로 색이 바뀌고 출력이 나와요. print와 f-string에서는 __str__부터 찾고, 없으면 __repr__을, 그것도 없으면 기본 모양을 써요. 셀 마지막 줄과 리스트 안에서는 __str__을 건너뛰고 __repr__부터 찾아요. 왼쪽 아래 버튼으로 __str__이나 __repr__을 빼고 다시 눌러 보세요. 버튼을 누르기 전에 무엇이 나올지 수강생에게 먼저 물어보세요.")

o = [sec("r-only")] + head(EB3, "하나만 만든다면 __repr__을 만들어요", K3)
FS = 30
c7 = {"id": "c-r7", "lines": B_INIT + [""] + B_REPR + [""] + AB + ["print(a)", "print([a, b])"], "n": 7, "out": ["Product('연필', 1000)", "[Product('연필', 1000), Product('지우개', 1200)]"]}
o += cell(c7, 96, 196, 1180, FS)
o.append(hl(96, 196, 1180, 5, 2, "run", 1, FS))
o.append(tag(1310, ly(196, 5.5, FS), "__str__ 없이 __repr__만", K3, 1))
yo = oy(196, 12, 0, FS)
o.append(box(2, 193, int(yo - 21), int(tw(c7["out"][0], FS)) + 16, 42, TEAL))
o.append(tag(cx(96, c7["out"][1], FS) + 50, yo, "print도 __repr__을 대신 써요", K3, 2))
o.append(caption("주문 확인 메일처럼 고객이 읽을 문구가 따로 필요할 때 __str__을 추가해요.", 920, 3))
W("r-only", o, "이번에는 __str__ 없이 __repr__만 만들었어요. __str__이 없으면 print에서도 __repr__이 대신 호출돼서, print(a)에서도 Product('연필', 1000)이 나왔어요. 반대로 __str__만 있으면 셀 마지막 줄과 리스트 안에서는 __str__을 대신 쓰지 않아서 3파트 첫 장처럼 주소가 나와요. 그래서 하나만 만든다면 더 많은 곳에서 값이 보이는 __repr__을 만들어요. 주문 확인 메일처럼 고객이 읽을 문구가 따로 필요할 때 __str__을 추가해요.")

o = [sec("r-more")] + head("3. __repr__ · 참고, 읽기만", "len과 +에서 호출되는 메서드", GRAY)
FS = 36
c8 = {"id": "c-r8", "lines": ["print(len([1, 2, 3]))", "print([1, 2, 3].__len__())", "print(3 + 4)", "print((3).__add__(4))"], "n": 8, "out": ["3", "3", "7", "7"]}
o += cell(c8, 96, 230, 960, FS)
o.append(hl(96, 230, 960, 0, 2, "skip", 1, FS))
o.append(tag(1100, ly(230, 0.5, FS), "len에서는 리스트의 __len__", SUB, 1))
o.append(hl(96, 230, 960, 2, 2, "skip", 2, FS))
o.append(tag(1100, ly(230, 2.5, FS), "+에서는 숫자의 __add__", SUB, 2))
o.append(caption("따라 입력하지 않아도 돼요. 이 과정에서는 __init__, __str__, __repr__만 직접 만들어요.", 880, 3))
W("r-more", o, "참고로 읽기만 하는 장이에요. 이름 앞뒤에 밑줄이 두 개씩 붙은 메서드는 더 있어요. len에 리스트를 넣으면 리스트의 __len__이, 숫자끼리 더하면 숫자의 __add__가 호출돼요. 두 메서드를 직접 호출해도 결과가 같아요. 이 과정에서는 __init__, __str__, __repr__ 세 개만 직접 만들어요. 나머지는 이름 앞뒤의 밑줄을 보고 파이썬이 호출하는 메서드라는 것만 알아보면 돼요.")

# ---------- part 4 ----------
o = [sec("l-for")] + head(EB4, "리스트에 담은 상품을 for로 하나씩 출력해요", K4)
FS = 28
LB = B_INIT + [""] + B_STR + [""] + B_REPR + ["", 'products = [Product("연필", 1000), Product("지우개", 1200), Product("자", 1500)]', "for p in products:", "    print(p)"]
cl1 = {"id": "c-l1", "lines": LB, "n": 1, "out": ["연필 1,000원", "지우개 1,200원", "자 1,500원"]}
# the run band walks for, print(b), for, print(b): the loop is seen running, one output per turn
cl1["oattrs"] = [' data-build-in="fade order 2"', ' data-build-in="fade order 4"', ' data-build-in="fade order 4" data-delay="250"']
o += cell(cl1, 96, 196, 1500, FS)
for k, i in enumerate([12, 13, 12, 13]):
    o.append(run(k + 1, 96 + 87, 196 + 10 + i * LH(FS), 1500 - 89, LH(FS)))
o.append(run_off(5))
o.append(tag(cx(96, "for p in products:", FS) + 40, ly(196, 12, FS), "하나씩 꺼내서 print", GR, 1))
o.append(tag(cx(96, "지우개 1,200원", FS) + 50, oy(196, 14, 1, FS), "p는 상품 하나라서 __str__", K4, 5))
W("l-for", o, "__str__과 __repr__이 모두 있는 클래스로 상품 세 개를 만들어 리스트에 담았어요. for로 하나씩 꺼내 print하면, p는 상품 하나라서 __str__이 반환한 문자열이 나와요. 13강 실습에서는 p.intro()를 호출했지만 이제 print(p)만 적어도 돼요. 이 셀에서 만든 products는 다음 두 장에서도 계속 써요. 이 파트는 새 커널에서 시작해서 셀 번호가 [1]부터예요.", ("p4", "상품 여러 개 다루기"))

o = [sec("l-comp")] + head(EB4, "컴프리헨션으로 이름, 가격, 비싼 상품만 골라내기", K4)
FS = 40
cl2 = {"id": "c-l2", "lines": ["print([p.name for p in products])", "print(sum([p.price for p in products]))", "print([p for p in products if p.price >= 1200])"], "n": 2,
       "out": ["['연필', '지우개', '자']", "3700", "[Product('지우개', 1200), Product('자', 1500)]"]}
TC = 236
cl2["oattrs"] = ["", COUNT(2)]     # the sum counts up to 3700 when its tag comes in
o += cell(cl2, 96, TC, 1300, FS)
for i, t in enumerate(["이름만 모아요", "가격만 모아 더해요", "1,200원 이상인 상품"]):
    o.append(tag(1430, ly(TC, i, FS), t, K4, i + 1))
y2 = oy(TC, 3, 2, FS)
o.append(underline(4, 201, int(cx(96, cl2["out"][2], FS)), int(y2 + 26), TEAL))
o.append(tag(cx(96, cl2["out"][2], FS) + 50, y2, "리스트 안이라서 __repr__", K3, 4))
o.append(caption("__repr__이 없었다면 마지막 줄에 <... object at 0x...>만 나왔을 거예요.", 820, 5))
W("l-comp", o, "12강의 컴프리헨션을 상품 리스트에 써요. 첫 줄에서는 p.name으로 이름만 모았고, 둘째 줄에서는 p.price로 가격만 모아 sum으로 더했어요. 마지막 줄에서는 가격이 1,200원 이상인 상품 객체를 골라 새 리스트에 담았어요. 이 리스트를 print하면 안에 든 상품마다 __repr__이 호출돼요. __repr__을 만들지 않았다면 어떤 상품을 골랐는지 출력만 보고는 알 수 없어요.")

o = [sec("l-sort")] + head(EB4, "가격순으로 정렬하고 가장 비싼 상품 찾기", K4)
FS = 32
cl3 = {"id": "c-l3", "lines": ["print(sorted(products, key=lambda p: p.price, reverse=True))", "print(max(products, key=lambda p: p.price))"], "n": 3,
       "out": ["[Product('자', 1500), Product('지우개', 1200), Product('연필', 1000)]", "자 1,500원"]}
o += cell(cl3, 96, 196, 1728, FS, box_w=1215)
o.append(tag(cx(96, "자 1,500원", FS) + 50, oy(196, 2, 1, FS), "max의 결과는 상품 하나라서 __str__", K4, 1))
T4 = 500
cl4 = {"id": "c-l4", "lines": ["print(sorted(products))"], "n": 4, "out": ["TypeError: '<' not supported between instances of 'Product' and 'Product'"], "err": True}
o += cell(cl4, 96, T4, 1728, FS, attrs=' data-build-in="rise order 2"', box_w=1215)
ye = oy(T4, 1, 0, FS)
o.append(box(3, 193, int(ye - 23), int(tw(cl4["out"][0], FS)) + 16, 46, RED))
o.append(tag(cx(96, "print(sorted(products))", FS) + 40, ly(T4, 0, FS), "상품끼리 비교할 기준이 없어요", RED, 3))
o.append(fix(96, 760, "sorted(products)", "sorted(products, key=lambda p: p.price)", 4))
W("l-sort", o, "11강에서 배운 key=lambda를 상품에도 써요. 비교할 값을 가격으로 정하면 비싼 순서로 정렬하고, max로 가장 비싼 상품을 찾을 수 있어요. max가 반환한 값은 상품 하나라서 print에서 __str__이 호출됐어요. 반면 key 없이 sorted를 호출하면 TypeError가 나요. 숫자끼리는 크기를 비교할 수 있지만, 상품끼리 비교할 때는 이름을 볼지 가격을 볼지 정해져 있지 않기 때문이에요.")

o = [sec("st-sell")] + head(EB4, "판매할 때마다 재고를 줄이는 메서드", K4)
FS = 27
SS = ["class Inventory:", "    def __init__(self, name, stock):", "        self.name = name", "        self.stock = stock", "        self.sold = 0", "", "    def sell(self, qty):", "        self.stock = self.stock - qty", "        self.sold = self.sold + qty", "", "    def __str__(self):", '        return f"{self.name}: 남은 {self.stock}개, 판매 {self.sold}개"', "", 's = Inventory("연필", 10)', "print(s)", "s.sell(3)", "print(s)"]
o += cell({"id": "c-st1", "lines": SS, "n": 5, "out": ["연필: 남은 10개, 판매 0개", "연필: 남은 7개, 판매 3개"]}, 96, 176, 1200, FS)
o.append(hl(96, 176, 1200, 6, 3, "mark", 1, FS))
o.append(tag(cx(96, "        self.stock = self.stock - qty", FS) + 40, ly(176, 7.5, FS), "속성 바꾸기", BL, 1, size=26))
# the state of s: two value cells that change on the step sell(3) runs (text() flashes the new value)
SX = 1350
o.append(f'<div data-build-in="rise order 2" style="position:absolute;left:{SX}px;top:196px;width:474px;display:flex;flex-direction:column;gap:18px">'
         + p(f"font-size:26px;font-weight:700;color:{GRAY}", "sell(3) 뒤 s의 상태", ' id="ss-when" data-start="만든 뒤 s의 상태"')
         + '<div style="display:flex;flex-direction:row;gap:24px">'
         + "".join(f'<div style="width:225px;height:200px;background:#FFFFFF;border:3px solid {BL};border-radius:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">'
                   + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{BL}", n_)
                   + p(f"font-family:{MONO};font-size:72px;font-weight:700;line-height:1.3;color:{INK}", last, f' id="{sid}" data-start="{first}"') + '</div>'
                   for n_, first, last, sid in [("self.stock", "10", "7", "ss-stock"), ("self.sold", "0", "3", "ss-sold")])
         + '</div></div>')
o.append(set_text(3, "ss-when", "sell(3) 뒤 s의 상태"))
o.append(set_text(3, "ss-stock", "7"))
o.append(set_text(3, "ss-sold", "3"))
o.append(p(f"position:absolute;left:{SX}px;top:510px;width:474px;font-size:28px;font-weight:700;line-height:1.5;color:{INK}", "바뀐 값은 객체에 남아 있어요. 속성에 지금 들어 있는 값을 상태라고 해요.", ' data-build-in="rise order 4"'))
W("st-sell", o, "상품의 재고를 관리하는 클래스를 만들어요. 재고는 객체를 만들 때 인자로 받고, 판매 개수는 13강의 적립 점수처럼 0에서 시작해요. sell 메서드에서는 판매한 개수만큼 재고를 줄이고 판매 개수를 늘려요. 바뀐 값은 객체에 남아 있어서, 다음에 sell을 호출하면 남은 재고에서 이어서 계산해요. 이처럼 객체의 속성에 지금 들어 있는 값을 상태라고 해요. __str__에 재고와 판매 개수를 적어 둬서 print(s)만 적어도 지금 상태가 나와요.")

o = [sec("st-if")] + head(EB4, "재고가 모자라면 팔지 않게 if로 막아요", K4)
SI = ["class Inventory:", "    def __init__(self, name, stock):", "        self.name = name", "        self.stock = stock", "        self.sold = 0", "", "    def sell(self, qty):", "        if qty > self.stock:", '            return "재고가 모자라요"', "        self.stock = self.stock - qty", "        self.sold = self.sold + qty", '        return "판매 완료"', "", 's = Inventory("연필", 5)', "print(s.sell(3))", "print(s.sell(4))", "print(s.stock, s.sold)"]
o += cell({"id": "c-st2", "lines": SI, "n": 6, "out": ["판매 완료", "재고가 모자라요", "2 3"]}, 96, 176, 1200, FS)
o.append(hl(96, 176, 1200, 7, 2, "err", 1, FS))
o.append(tag(cx(96, '            return "재고가 모자라요"', FS) + 40, ly(176, 7.5, FS), "재고보다 많으면 끝내기", RED, 1, size=26))
OX = 520
for j, (t, c) in enumerate([("5개 중 3개를 팔았어요", GR), ("4개는 남은 2개보다 많아서 return에서 끝나요", RED), ("재고 2개, 판매 3개 그대로예요", GR)]):
    o.append(tag(OX, oy(176, 17, j, FS), t, c, j + 2, size=26).replace("<p ", "<p" + DIM("st-if") + " ", 1))
W("st-if", o, "앞 장의 sell에서는 재고보다 많이 팔면 재고가 마이너스가 돼요. 그래서 6강의 if를 넣어, 재고보다 많이 팔려고 하면 안내 문구를 return하고 끝나게 했어요. 8강에서 배운 대로 return을 만나면 아래 줄은 실행되지 않으니 재고와 판매 개수가 바뀌지 않아요. 5개 중 3개를 판 다음 4개를 더 팔려고 하면 재고는 2개 그대로예요. 재고를 바꿀 때 항상 sell을 호출하면, 확인하는 코드를 다른 곳에 또 적지 않아도 돼요.")

# ---------- part 5: the bad line, the error, one reading tag, the fix ----------
FS = 30
o = [sec("t-print")] + head(EB5, "return 대신 print를 쓴 __str__", K5)
ct = {"id": "c-t1", "lines": B_INIT + ["", "    def __str__(self):", '        print(self.name, self.price, "원")', ""] + AB + ["print(a)"], "n": 1, "out": ["연필 1000 원", "TypeError: __str__ returned non-string (type NoneType)"], "err": True, "oids": ["", "tp-err"]}
o += cell(ct, 96, 196, 1300, FS)
o.append(hl(96, 196, 1300, 6, 1, "err", 1, FS))
o.append(tag(cx(96, ct["lines"][6], FS) + 40, ly(196, 6, FS), "return이 없어요", RED, 1))
ye = oy(196, 11, 1, FS)
o.append(box(2, 193, int(ye - 20), int(tw(ct["out"][1], FS)) + 16, 40, RED))
o.append(tag(cx(96, ct["out"][1], FS) + 60, ye, "문자열 대신 None을 반환", RED, 2))
o.append(shake(2, "tp-err"))     # the one shake of the deck: the moment print(a) fails
o += morph_fix("tp-bad", 96, 860, [("p", "print("), ("f", "self.name"), ("c", ", "), ("g", "self.price"), ("d", ", "), ("q1", '"'), ("s", "원"), ("q2", '"'), ("e", ")")],
               [("r", "return "), ("o", 'f"{'), ("f", "self.name"), ("m", "} {"), ("g", "self.price"), ("n", "}"), ("s", "원"), ("q2", '"')], 3, 4)
W("t-print", o, "__str__을 만들 때 자주 하는 실수예요. return 대신 print를 썼어요. 출력을 보면 연필 1000 원이 먼저 나오고 바로 TypeError가 나요. __str__ 안의 print는 실행됐지만, 반환한 값이 문자열이 아니라 None이었기 때문이에요. 8강에서 배운 대로 return이 없는 함수는 None을 반환해요. __str__과 __repr__에서는 꼭 문자열을 return해야 해요. 파이썬 3.15부터는 같은 오류가 Product.__str__() must return a str, not NoneType으로 나와요. 이 파트는 새 커널에서 시작해서 셀 번호가 [1]부터예요.", ("p5", "오류와 함정"))

o = [sec("t-int")] + head(EB5, "숫자를 반환해도 같은 TypeError가 나요", K5)
ct = {"id": "c-t2", "lines": B_INIT + ["", "    def __str__(self):", "        return self.price", ""] + AB + ["print(a)"], "n": 2, "out": ["TypeError: __str__ returned non-string (type int)"], "err": True}
o += cell(ct, 96, 196, 1300, FS)
o.append(hl(96, 196, 1300, 6, 1, "err", 1, FS))
o.append(tag(cx(96, ct["lines"][6], FS) + 40, ly(196, 6, FS), "가격을 숫자 그대로 반환", RED, 1))
ye = oy(196, 11, 0, FS)
xa = cx(96, "TypeError: __str__ returned non-string ", FS)
o.append(underline(2, int(xa), int(xa + tw("(type int)", FS)), int(ye + 18), RED))
o.append(tag(cx(96, ct["out"][0], FS) + 50, ye, "정수(int)를 반환했어요", RED, 2))
o += morph_fix("ti-bad", 96, 830, [("r", "return "), ("v", "self.price")], [("r", "return "), ("o", 'f"{'), ("v", "self.price"), ("w", '}원"')], 3, 4)
W("t-int", o, "이번에는 return을 적었지만 가격을 숫자 그대로 반환했어요. 오류 끝에 나온 type int는 반환한 값이 정수라는 뜻이에요. __str__과 __repr__에서는 문자열을 반환해야 해요. 1강에서 배운 str()로 바꿔 return str(self.price)라고 적거나, 화면처럼 f-string에 넣어서 반환해요.")

o = [sec("t-under")] + head(EB5, "밑줄을 하나씩만 붙이면 호출되지 않아요", K5)
ct = {"id": "c-t3", "lines": B_INIT + ["", "    def _str_(self):", '        return f"{self.name} {self.price:,}원"', ""] + AB + ["print(a)"], "n": 3, "out": ["<__main__.Product object at 0x7fc8a2a6bcb0>"]}
o += cell(ct, 96, 196, 1300, FS)
y5 = ly(196, 5, FS)
xs = cx(96, "    def ", FS)
o.append(box(1, int(xs - 4), int(y5 - 21), int(tw("_str_", FS)) + 8, 42, RED))
o.append(tag(cx(96, ct["lines"][5], FS) + 40, y5, "밑줄이 하나씩이에요", RED, 1))
yo = oy(196, 11, 0, FS)
o.append(tag(cx(96, ct["out"][0], FS) + 50, yo, "오류 없이 주소가 나와요", RED, 2))
us = lambda: f'<span{MARK(4)} style="color:{GR};background:#BFE5CC;border-radius:4px">_</span>'
o.append(fix(96, 830, "def _str_(self):", "def _" + us() + "str_" + us() + "(self):", 3, raw=True))
W("t-under", o, "이름에 밑줄을 하나씩만 붙였어요. 13강에서 __init__의 밑줄을 하나씩만 붙였을 때는 TypeError가 났는데, 이번에는 오류가 나지 않아요. print할 때 파이썬이 __str__을 찾았지만 클래스에 없어서 기본 모양이 나왔어요. _str_은 이름이 비슷해도 intro처럼 우리가 지은 메서드라서, 직접 호출하지 않으면 실행되지 않아요. __str__을 만들었는데도 주소가 나오면 밑줄 개수부터 확인하세요.")

o = [sec("t-plus")] + head(EB5, "문자열에 객체를 바로 더했을 때", K5)
ct = {"id": "c-t4", "lines": B_INIT + [""] + B_STR + [""] + AB + ['print("주문: " + a)'], "n": 4, "out": ['TypeError: can only concatenate str (not "Product") to str'], "err": True}
o += cell(ct, 96, 196, 1300, FS)
o.append(hl(96, 196, 1300, 10, 1, "err", 1, FS))
o.append(tag(cx(96, ct["lines"][10], FS) + 40, ly(196, 10, FS), "더하기에서는 __str__이 호출되지 않아요", RED, 1))
ye = oy(196, 11, 0, FS)
o.append(underline(2, 201, int(cx(96, ct["out"][0], FS)), int(ye + 18), RED))
sa = lambda s: f'<span{MARK(4)} style="color:{GR};background:#BFE5CC;border-radius:4px">{s}</span>'
o.append(fix(96, 820, '"주문: " + a', e('"주문: " + ') + sa("str(") + "a" + sa(")"), 3, raw=True))
o.append(caption('f"주문: {a}"나 print("주문:", a)처럼 적으면 __str__이 호출돼요.', 920, 5))
W("t-plus", o, "__str__을 만들었으니 문자열에 바로 더해도 될 것 같지만 TypeError가 나요. 문자열에는 문자열만 더할 수 있고, 더하기에서는 객체가 저절로 문자열로 바뀌지 않아요. 2파트에서 본 것처럼 str(a)로 먼저 바꾸거나, f-string 중괄호에 넣거나, print에 쉼표로 넘기면 __str__이 호출돼요. 1강에서 문자열과 숫자를 더했을 때 오류가 난 것도 같은 이유예요.")

# ---------- part 6 ----------
XS = ["class Inventory:", "    def __init__(self, name, price, stock):", "        self.name = name", "        self.price = price", "        self.stock = stock", "        self.sold = 0", "", "    def sell(self, qty):", "        if qty > self.stock:", '            return f"{self.name} 재고가 모자라요"', "        self.stock = self.stock - qty", "        self.sold = self.sold + qty", '        return f"{self.name} {qty}개 판매"', "", "    def __str__(self):", '        return f"{self.name}: 판매 {self.sold}개, 매출 {self.sold * self.price:,}원"']
XS2 = ['pencil = Inventory("연필", 1000, 20)', 'eraser = Inventory("지우개", 1200, 10)', "print(pencil.sell(5))", "print(eraser.sell(12))", "print(eraser.sell(4))", "print(pencil)", "print(eraser)"]
FS = 28
o = [sec("x-stall")] + head(EB6, "상품 재고 관리 ①: 재고 클래스 만들기", K6)
o += cell({"id": "c-x1", "lines": XS, "n": 1}, 96, 176, 1728, FS)
for k, (i, n, t, c) in enumerate([(1, 5, "__init__: 판매 개수는 0부터", BL), (7, 6, "sell: 재고 확인하고 줄이기", RED), (14, 2, "__str__: 판매와 매출", GR)]):
    yt = 176 + 10 + i * LH(FS)
    o.append(spot(k + 1, 183, yt, 1638, n * LH(FS), pad=8, r=10))
    o.append(p(f"position:absolute;left:1430px;top:{yt + 4:.0f}px;width:370px;text-align:right;font-size:26px;font-weight:700;line-height:1.45;color:{c}", e(t), f' data-build-in="fade order {k + 1}"'))
o.append(spot_off(4))
o.append(caption("클래스를 정의하기만 해서 출력이 없어요.", 900, 4))
W("x-stall", o, "상품의 재고와 매출을 관리하는 코드를 두 장에 걸쳐 만들어요. 먼저 클래스를 메서드별로 짚어 봐요. __init__에서는 이름, 가격, 재고를 인자로 받고 판매 개수는 0으로 정해요. sell에서는 4파트처럼 재고를 먼저 확인하고, 팔 수 있으면 재고와 판매 개수를 바꾼 뒤 결과를 문자열로 return해요. __str__에서는 판매 개수와, 판매 개수에 가격을 곱한 매출을 보여 줘요. 매출에는 천 단위 콤마를 넣었어요. 이 셀은 클래스를 정의하기만 해서 출력이 없어요. 이 파트는 새 커널에서 시작해서 셀 번호가 [1]부터예요.", ("p6", "실습"))

o = [sec("x-stall2")] + head(EB6, "상품 재고 관리 ②: 판매하고 매출 출력하기", K6)
FS = 30
o += cell({"id": "c-x1b", "lines": XS2, "n": 2, "out": ["연필 5개 판매", "지우개 재고가 모자라요", "지우개 4개 판매", "연필: 판매 5개, 매출 5,000원", "지우개: 판매 4개, 매출 4,800원"]}, 96, 176, 880, FS)
rows_, ys = plain_rows(1060, 196, 764, [["만든 직후", "20", "10"], ["pencil.sell(5)", "15", "10"], ["eraser.sell(12)", "15", "10"], ["eraser.sell(4)", "15", "6"]],
                       [300, 180, 220], order0=1, rh=84, head_=["실행한 코드", "연필 재고", "지우개 재고"], fs=30)
o += rows_
o.append(box(5, 1050, ys[2] + 8, 774, 68, RED))
o.append(p(f"position:absolute;left:1060px;top:{ys[3] + 110}px;width:764px;font-size:28px;font-weight:700;line-height:1.5;color:{RED}", "12개는 재고 10개보다 많아서 팔지 않았어요. 재고는 그대로예요.", ' data-build-in="rise order 5"'))
o.append(caption("print(pencil)만 적어도 __str__에 적은 판매 개수와 매출이 나와요.", 900, 6))
W("x-stall2", o, "앞 셀에서 만든 클래스로 연필과 지우개의 재고 객체를 따로 만들었어요. 연필은 5개를 팔았어요. 지우개는 12개를 팔려고 했지만 재고 10개보다 많아서 막혔고, 다음에 4개를 팔았어요. 코드를 한 줄씩 실행할 때마다 재고가 어떻게 바뀌는지 오른쪽 표에서 확인하세요. 마지막 두 줄에서는 상품마다 판매 개수와 매출을 출력했어요. 막힌 12개는 판매 개수에 들어가지 않아서 지우개 매출은 4,800원이에요.")

o = [sec("x-menu")] + head(EB6, "노트 상품 목록: 고객용 출력과 개발자용 출력", K6)
FS = 27
XM = ["class Notebook:", "    def __init__(self, name, price):", "        self.name = name", "        self.price = price", "", "    def __str__(self):", '        return f"{self.name:<7}{self.price:>6,}원"', "", "    def __repr__(self):", "        return f\"Notebook('{self.name}', {self.price})\"", "", 'products = [Notebook("lined", 5000), Notebook("grid", 4000), Notebook("plain", 4500)]', "for n in sorted(products, key=lambda n: n.price):", "    print(n)", "print([n for n in products if n.price < 5000])"]
o += cell({"id": "c-x2", "lines": XM, "n": 3, "out": ["grid    4,000원", "plain   4,500원", "lined   5,000원", "[Notebook('grid', 4000), Notebook('plain', 4500)]"]}, 96, 176, 1560, FS)
o.append(hl(96, 176, 1560, 5, 2, "run", 1, FS))
o.append(tag(cx(96, XM[9], FS) + 40, ly(176, 5.5, FS), "고객용: 2강의 칸 맞추기", GR, 1, size=26))
o.append(hl(96, 176, 1560, 8, 2, "mark", 2, FS))
o.append(tag(cx(96, XM[9], FS) + 40, ly(176, 8.5, FS), "개발자용: 다시 만드는 코드", BL, 2, size=26))
mx = cx(96, "lined   5,000원", FS) + 60
o.append(f'<div data-build-in="fade order 3" style="position:absolute;left:{mx - 30:.0f}px;top:{oy(176, 15, 0, FS) - 18:.0f}px;width:6px;height:{LH(FS) * 2 + 36:.0f}px;border-radius:3px;background:{GR}"></div>')
o.append(tag(mx, oy(176, 15, 1, FS), "하나씩 출력하면 __str__", GR, 3, size=26, lead=False))
o.append(tag(cx(96, "[Notebook('grid', 4000), Notebook('plain', 4500)]", FS) + 50, oy(176, 15, 3, FS), "리스트로 출력하면 __repr__", BL, 4, size=26))
W("x-menu", o, "쇼핑몰에서 파는 노트를 가격순으로 출력해요. lined는 줄 노트, grid는 모눈 노트, plain은 무지 노트예요. __str__에서는 2강의 칸 맞추기로 이름은 왼쪽 7칸, 가격은 오른쪽 6칸에 맞춰 고객이 볼 줄을 만들어요. __repr__에는 개발자가 확인할 때 볼 코드를 적었어요. 11강의 sorted와 key로 가격순으로 정렬해 하나씩 print하면 줄을 맞춘 목록이 나와요. 12강의 컴프리헨션으로 5,000원보다 싼 노트만 담은 리스트를 print하면 노트를 다시 만드는 코드가 나와요.")

# ---------- wrap up: plain rows, no boxes ----------
o = [sec("trouble")] + head("정리", "자주 나는 오류와 고치는 법", RED)
TR = [("<__main__.Product object at 0x...>", "__str__과 __repr__이 없거나 밑줄을 하나씩만 붙였어요", "__repr__ 만들기"),
      ("리스트 안만 <... object ...>", "__str__만 만들었어요", "__repr__도 만들기"),
      ("TypeError: __str__ returned non-string (type NoneType)", "__str__ 안에서 return 대신 print를 썼어요", "문자열을 return"),
      ("TypeError: __str__ returned non-string (type int)", "숫자를 그대로 반환했어요", "str()이나 f-string"),
      ("TypeError: can only concatenate str (not \"Product\") to str", "문자열에 객체를 바로 더했어요", "str(a), f\"{a}\""),
      ("TypeError: '<' not supported between instances", "상품끼리 비교할 기준이 없어요", "key=lambda p: p.price"),
      ("재고가 마이너스가 돼요", "재고보다 많이 파는지 확인하지 않았어요", "if와 return으로 막기")]
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:48px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:3px solid {INK}">'
         + p(f"width:1300px;flex:none;font-size:24px;font-weight:700;color:{GRAY}", "메시지나 증상, 원인") + p(f"font-size:24px;font-weight:700;color:{GRAY}", "해결") + '</div>')
g = []
for i, (q, a_, cmd) in enumerate(TR):
    g.append(f'<div style="position:absolute;left:96px;top:{244 + i * 94}px;width:1728px;height:94px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {HAIR}">'
             + '<div style="width:1300px;flex:none;display:flex;flex-direction:column;gap:2px">'
             + p(f"{'font-family:' + MONO + ';' if q.isascii() else ''}font-size:25px;font-weight:700;color:{INK};white-space:nowrap", e(q))
             + p(f"font-size:23px;color:{SUB}", e(a_)) + '</div>'
             + p(f"{'font-family:' + MONO + ';font-size:25px;' if cmd.isascii() else 'font-size:26px;'}font-weight:700;color:{GR};white-space:pre", e(cmd)) + '</div>')
o += group(g, STAGGER(1, 90))
o.append(caption("주소가 나오면 어느 메서드가 호출되는 코드인지부터 확인하세요.", 944, 2))
W("trouble", o, "이번 강의에서 자주 만나는 문제를 모았어요. 1번과 2번처럼 주소가 나오면 어느 메서드가 호출되는 코드인지부터 확인해요. 상품 하나를 print하면 __str__, 리스트를 print하면 안의 상품마다 __repr__이에요. 1번에서 이름을 맞게 고쳤는데도 주소가 그대로 나오면, 클래스 셀을 실행한 뒤 객체를 다시 만들어요. 먼저 만들어 둔 a는 고치기 전 클래스로 만든 객체예요. 3번과 4번은 문자열을 반환하지 않아서, 5번은 문자열에 객체를 바로 더해서 나는 오류예요. 6번은 11강의 key로 비교할 값을 정하면 되고, 7번은 6강의 if로 재고를 먼저 확인하면 돼요.", ("trouble", "정리"))

o = [sec("cheatsheet")] + [f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
CH = [("def __str__(self):", "print, str(), f-string에서 보일 문자열", K2), ("def __repr__(self):", "셀 마지막 줄, 리스트 안에서 보일 문자열", K3),
      ('return f"..."', "두 메서드 모두 꼭 문자열을 반환해요", K2), ("Product('연필', 1000)", "__repr__에 적는, 객체를 다시 만드는 코드", K3),
      ("str(a)", "문자열로 바꿔 다른 문자열과 잇기", K2), ("__repr__만", "하나만 만들 때. print에서도 호출돼요", K3),
      ("key=lambda p: p.price", "상품을 가격순으로 정렬하기", K4), ("self.stock - qty", "재고 줄이기. 모자라면 if로 막기", K4)]
g = []
for i, (k, d, c) in enumerate(CH):
    x, y = 96 + (i % 2) * 884, 196 + (i // 2) * 150
    g.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:844px;height:150px;display:flex;flex-direction:column;justify-content:center;gap:10px;border-bottom:2px solid {HAIR}">'
             + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{c};white-space:pre", e(k)) + p(f"font-size:28px;font-weight:500;color:{INK}", e(d)) + '</div>')
o += group(g, STAGGER(1, 90))
o.append(p(f"position:absolute;left:96px;top:830px;width:1728px;font-size:34px;font-weight:700;line-height:1.5;color:{INK}", "고객이 읽을 문구는 __str__에, 개발자가 확인할 내용은 __repr__에 적어요.", ' data-build-in="rise order 2"'))
o.append(p(f"position:absolute;left:96px;top:900px;width:1728px;font-size:30px;font-weight:500;line-height:1.5;color:{SUB}", "다음 15강에서는 클래스를 상속해 강아지와 고양이 클래스를 만들어요."))
W("cheatsheet", o, "이번 강의에서 배운 내용을 한 장에 모았어요. print와 str과 f-string에서는 __str__이, 셀 마지막 줄과 리스트 안에서는 __repr__이 호출돼요. 두 메서드에서 모두 꼭 문자열을 return해야 하고, 하나만 만든다면 __repr__을 만들어요. 상품 여러 개는 11강의 key로 정렬하고, 재고 같은 상태는 메서드 안에서 바꿔요. 15강에서는 이미 만든 클래스를 바탕으로 새 클래스를 만드는 상속을 배워요.")

# ---------- toc: number, title, what is inside, pages; split by hairlines ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
PARTS = [(K1, "왜 필요한가", "주소만 나오는 상품 객체, 파이썬이 호출하는 메서드, 가장 짧은 __str__", "w-why", "w-min"),
         (K2, "__str__", "상품마다 다른 문자열, str()과 f-string, intro와 비교", "s-basic", "s-intro"),
         (K3, "__repr__", "__str__을 쓰지 않는 곳, 연필과 '연필', __repr__ 만들기, 눌러 보기, 하나만 만든다면", "r-cell", "r-more"),
         (K4, "상품 여러 개 다루기", "for, 컴프리헨션, 가격순 정렬, 재고 줄이기, if로 막기", "l-for", "st-if"),
         (K5, "오류와 함정", "print를 쓴 __str__, 숫자 반환하기, 하나씩만 붙인 밑줄, 문자열에 객체 더하기", "t-print", "t-plus"),
         (K6, "실습", "상품 재고 관리 두 장, 노트 상품 목록", "x-stall", "x-menu")]
t = [sec("toc"), f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
g = []
for i, (c, h, s, a, b) in enumerate(PARTS):
    y = 196 + i * 118
    g.append(f'<div style="position:absolute;left:96px;top:{y}px;width:1728px;height:118px;display:flex;flex-direction:row;align-items:center;gap:32px;border-bottom:2px solid {HAIR}">'
             + p(f"width:60px;flex:none;font-size:52px;font-weight:900;color:{c}", str(i + 1))
             + p(f"width:520px;flex:none;font-family:{MONO if h.isascii() else SANS};font-size:36px;font-weight:700;color:{INK}", e(h))
             + p(f"flex:1;font-size:26px;line-height:1.4;color:{SUB}", e(s))
             + p(f"width:130px;flex:none;text-align:right;font-size:26px;font-weight:700;color:{GRAY}", f"{page[a]}–{page[b]}쪽") + '</div>')
t += group(g, STAGGER(1, 90))
t.append(p(f"position:absolute;left:96px;top:930px;font-size:26px;color:{SUB}", f"{page['ready']}쪽은 노트북 준비, {page['trouble']}–{page['cheatsheet']}쪽은 자주 나는 오류와 한 장 요약이에요."))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("여섯 파트로 나눴어요. 1파트에서는 상품 객체를 print하면 왜 주소가 나오는지, 파이썬이 자동으로 호출하는 메서드에는 무엇이 있는지 봐요. 2파트와 3파트에서 __str__과 __repr__을 하나씩 만들고, 언제 어느 쪽이 호출되는지 표로 확인해요. 4파트에서는 상품 여러 개를 정렬하고 재고를 줄이는 메서드를 만들어요. 5파트에서는 자주 나는 오류를 고치고, 6파트에서는 재고 관리와 노트 상품 목록을 만들어요. 파트가 바뀔 때마다 커널을 다시 시작하고 위에서부터 차례로 실행하세요.") + "</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-11-05T06:00:00Z"}, "lists": "css", "title": "객체를 글자로 보여 주기 (__str__, __repr__)", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
