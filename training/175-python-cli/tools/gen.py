"""Generates every slide of 175 "파이썬 명령줄 도구" and slides/deck.json.

Story: report.py has the file name written in the code, so another day means editing the code. The learner opens one way in
or out of the program at a time: the words after the command (sys.argv, then argparse), the pipe (stdin), stdout and stderr,
the exit code, environment variables. Every step is a real run: code comes from tools/stages.py, terminal text from
tools/out/*.txt written by tools/demo.py.

Layout rules (tools/DESIGN.md): one focal object per slide, labels on the picture, hairline rows instead of cards,
terminals sized to their lines. Highlights come from tools/highlight.py.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403,E402
from stages import BARS, KEY_CHECK, ORDERS, STAGES, TRY_MIN  # noqa: E402
pen_box = box
PROMPT = "~/shop-report"


OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY, TEAL = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180", "#0B7285"
T_BG, T_PROMPT, T_CMD, T_OUT, T_ERR, T_OK, T_DIM = "#1B2029", "#8FB3FF", "#F2C46D", "#D8DEE9", "#FF9C94", "#7FD18B", "#8A93A3"
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
SH_SAT = "0 14px 36px rgba(29,35,48,.32)"
L = 96          # side gutter
CW = 0.6        # JetBrains Mono advance width per em


def e(s):
    return html.escape(s, quote=False)


def p(style, text, attrs=""):
    return f'<p{attrs} style="{style}">{text}</p>'


def bi(kind, order):
    return f' data-build-in="{kind} order {order}"' if order else ""


ORDER, SECTIONS = [], {}
RECTS = []  # boxes of the slide being drawn, so W() can warn about text that does not fit and boxes that touch


def rect(name, x, y, w, h, need=0):
    if need > w:
        print(f"  넘침 {name}: {need:.0f} > {w}")
    RECTS.append((name, x, y, w, h))


def W(sid, parts, notes, section=None):
    if section:
        SECTIONS[section[0]] = {"description": section[1], "start": sid}
    if sid not in ORDER:
        ORDER.append(sid)
    for i, (n, x, y, w, h) in enumerate(RECTS):
        if x + w > 1840 and sid != "cover" or y + h > 1040:
            print(f"  밖으로 나감 {sid}: {n}")
        for m_, x2, y2, w2, h2 in RECTS[i + 1:]:
            gap = 0 if n[0] == m_[0] == "글" else 10  # a label may sit close to its own second line
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 + gap and y2 < y + h + gap:
                print(f"  겹침 {sid}: {n} / {m_}")
    RECTS.clear()
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


# geometricPrecision: exact glyph widths (0.6em), so tints, frames and underlines stay on their letters on every screen
def sec(sid, transition="fade"):
    return (f'<section id="{sid}" data-transition="{transition}" style="background:{BG};color:{INK};font-family:{SANS};text-rendering:geometricPrecision;'
            f'font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">')


def head(eyebrow, title, color):
    return [p(f"position:absolute;left:{L}px;top:44px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = [("파일 이름", BL), ("옵션", GR), ("파이프", OR), ("종료 코드", PUR), ("환경 변수", TEAL)]


def progress(n):
    """Part progress for a part's first slide: the five parts in a row, only the current one in color."""
    items = []
    for i, (t, c) in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{c if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{c if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:28px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def caption(text, top=956, order=None, at_delay=0):
    return p(f"position:absolute;left:{L}px;top:{top}px;width:1728px;font-size:32px;font-weight:700;line-height:1.4;color:{INK}", text,
             ' id="caption"' + bi("rise", order) + (DELAY(at_delay) if at_delay else ""))


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at="", over=False):
    plain = [html.unescape(re.sub("<[^>]*>", "", t)) for t in text.split("<br>")]
    if not over:
        rect("글 " + plain[0][:12], x, y, w or max(tw(t, size) * (1 if mono else .96) for t in plain), len(plain) * size * 1.35)
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


def lead(x1, y1, x2, y2, color=SUB, order=None, dot=True, width=3):
    """A thin leader line from a label (x1, y1) to the thing it explains (x2, y2), ending in a dot."""
    sv = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'
    d = (f'<svg{bi("fade", order)} {sv}><circle cx="{x2}" cy="{y2}" r="7" fill="{color}"/></svg>') if dot else ""
    return (f'<svg{bi("draw", order)} {sv}>'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path d="M{x1},{y1} L{x2},{y2}"/></g></svg>{d}')


def path_svg(d, color, order=None, width=5, arrow=True, dashed=False, pid=None):
    mk = (f'<defs><marker id="ah{zlib.crc32(d.encode()) % 99999}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>') if arrow else ""
    me = f' marker-end="url(#ah{zlib.crc32(d.encode()) % 99999})"' if arrow else ""
    da = ' stroke-dasharray="14 12"' if dashed else ""
    da += f' id="{pid}"' if pid else ""
    # a dashed line cannot be drawn with the dash trick, so it fades in
    return (f'<svg{bi("fade" if dashed else "draw", order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible">'
            f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{me}/></svg>')


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def code(text, color=INK, size=28, bg="#ECEAE3"):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};background:{bg};border-radius:8px;padding:2px 12px;white-space:nowrap">{e(text)}</span>'


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


# ---------- terminal (sized to its lines) ----------
def lh(size):
    return round(size * 1.5)


TB, TP = 44, 24  # title bar height, top/bottom padding


def ty(top, i, size):
    """Top of line i inside a terminal placed at `top`."""
    return top + TP + TB + i * lh(size)


def tx(left, col, size, pad=32):
    return left + pad + col * size * CW


def theight(n, size):
    return TP + TB + n * lh(size) + TP


def tline(l, size):
    kind = l[0]
    st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;"
    if kind == "$":
        cmd = l[2] if len(l) > 3 and l[3] == "raw" else e(l[2])
        return p(st + f"color:{T_CMD}", f'<span style="color:{T_PROMPT}">{e(l[1])} $</span> {cmd}')
    if kind == "r":
        return p(st + f"color:{l[2] if len(l) > 2 else T_OUT}", l[1])
    if kind == "m":
        if len(l) > 2:  # the tint fades in on its step (MARK); the span keeps the line's color before that
            return p(st + f"color:{T_OUT};margin:0 -14px;padding:0 14px", f'<span{l[2]} style="display:block;color:{T_CMD};font-weight:700;background:rgba(242,196,109,.14);margin:0 -14px;padding:0 14px">'
                     + e(l[1].replace("\t", "    ")) + '</span>')
        return p(st + f"color:{T_CMD};font-weight:700;background:rgba(242,196,109,.14);margin:0 -14px;padding:0 14px", e(l[1].replace("\t", "    ")))
    col = {"o": T_OUT, "e": T_ERR, "g": T_OK, "d": T_DIM, "y": T_CMD}[kind]
    t = l[1].replace("\t", "    ")
    return p(st + f"color:{col}", e(t) if t else "&#160;")


def term(lines, left, top, w, size=28, tid="term", attrs="", title=None, h=None, shadow=None, extra=""):
    hh = h or theight(len(lines), size)
    plain = [re.sub("<[^>]*>", "", l[2] if l[0] == "$" else l[1]) for l in lines]
    rect(tid, left, top, w, hh, 64 + max(tw(html.unescape(t), size) + (tw(l[1], size) + 3 * size * CW if l[0] == "$" else 0) for t, l in zip(plain, lines)))
    sh = f"box-shadow:{shadow};" if shadow else ""
    o = [f'<div id="{tid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{T_BG};border-radius:18px;'
         f'padding:{TP}px 32px;display:flex;flex-direction:column;font-family:{MONO};overflow:hidden;{sh}{extra}">',
         f'<div style="height:{TB}px;flex:none;display:flex;flex-direction:row;gap:10px;align-items:flex-start">'
         '<div style="width:16px;height:16px;border-radius:8px;background:#F28B82"></div><div style="width:16px;height:16px;border-radius:8px;background:#F2C46D"></div><div style="width:16px;height:16px;border-radius:8px;background:#7FD18B"></div>'
         + (p(f"margin:-4px 0 0 14px;font-family:{SANS};font-size:20px;font-weight:700;line-height:1.2;color:{T_DIM}", e(title)) if title else "") + '</div>']
    o += [tline(l, size) for l in lines]
    o.append('</div>')
    return "".join(o)


def cmdcol(prompt):
    return len(prompt) + 3



# ---------- text width, real output, file panel, window, "why" box ----------
def tw(text, size):
    """Width of monospaced text; Hangul falls back to Noto Sans KR (0.92em)."""
    return sum(size * (0.92 if ord(c) > 0x1100 else CW) for c in text)


def under(order, lines, i, text, left, top, size, color):
    """A pen underline below `text` on line i of a terminal drawn with the same lines."""
    l = lines[i]
    full = f"{l[1]} $ {l[2]}" if l[0] == "$" else l[1]
    a = full.index(text)
    x = left + 32 + tw(full[:a], size)
    return underline(order, int(x), int(x + tw(text, size)), ty(top, i, size) + lh(size) - 5, color)


def frame(order, lines, i, text, left, top, size, color):
    """A pen box around `text` on line i of a terminal."""
    l = lines[i]
    full = f"{l[1]} $ {l[2]}" if l[0] == "$" else l[1]
    a = full.index(text)
    return pen_box(order, int(left + 32 + tw(full[:a], size)) - 10, ty(top, i, size) + 2, int(tw(text, size)) + 20, lh(size) - 4, color)


def out(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", name + ".txt")) as f:
        return f.read().rstrip("\n").split("\n")


def ses(name, a=0, b=None, err=()):
    """Lines a..b of a saved run (tools/out). `$ cmd` gets the deck's prompt; lines starting with a word in err turn red."""
    o = []
    for t in out(name)[a:b]:
        if t.startswith("$ "):
            o.append(("$", PROMPT, t[2:]))
        else:
            o.append(("e" if err and t.startswith(tuple(err)) else "o", t))
    return o


KW = r"\b(?:def|return|for|in|if|elif|else|import|from|with|as|and|not|or|True|False|None)\b"
PYTOK = re.compile(r'(?P<s>f?"[^"]*")|(?P<k>' + KW + r')|(?P<n>\b\d+\b)')
PYCOL = {"s": GR, "k": PUR, "n": OR}


def pyhtml(t):
    """One line of Python with quiet colors: strings, keywords, numbers."""
    o, i = [], 0
    for k in PYTOK.finditer(t):
        o.append(e(t[i:k.start()]))
        o.append(f'<span style="color:{PYCOL[k.lastgroup]}">{e(k[0])}</span>')
        i = k.end()
    return "".join(o) + e(t[i:])


def stage(name, a, b):
    """Lines a..b (1-based, both ends included) of report.py at a stage, with their numbers."""
    ls = STAGES[name].split("\n")
    return [(n, ls[n - 1]) for n in range(a, b + 1)]


def find(name, text):
    """The number of the first line of report.py at a stage that has this text."""
    return next(n for n, t in enumerate(STAGES[name].split("\n"), 1) if text in t)


def codebox(name, lines, left, top, w, size=28, fid="file", attrs="", h=None, hot=None):
    """A light editor panel. lines: (number, text) pairs or plain text. hot: {number: color or (color, order)} tints a line."""
    lines = [(i, t) if isinstance(t, str) else t for i, t in enumerate(lines, 1)]
    hot = hot or {}
    hh = h or cheight(len(lines), size)
    rect(fid, left, top, w, hh, 76 + 20 + max(tw(t, size) for _, t in lines))
    o = [f'<div id="{fid}"{attrs} style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{hh}px;background:{CARD};border-radius:18px;box-shadow:{SH_HERO};overflow:hidden">',
         '<div style="height:60px;background:#ECEAE3;display:flex;align-items:center;padding:0 28px">' + p(f"font-family:{MONO};font-size:24px;font-weight:700;color:{INK};white-space:nowrap", e(name)) + '</div>',
         f'<div style="padding:16px 0 0 0;font-family:{MONO}">']
    for n, t in lines:
        st = f"height:{lh(size)}px;font-size:{size}px;line-height:{lh(size)}px;white-space:pre;color:{INK}"
        c = hot.get(n)
        band = ""
        if c:
            c, order = c if isinstance(c, tuple) else (c, None)
            band = f'<span{MARK(order) if order else ""} style="position:absolute;left:0;top:0;width:100%;height:100%;background:{tint(c, .13)}"></span>'
        o.append(p("position:relative;" + st, band + f'<span style="position:relative;display:inline-block;width:76px;padding-right:24px;text-align:right;color:#B4B0A6;font-size:{size - 6}px">{n or ""}</span><span style="position:relative">{pyhtml(t) or "&#160;"}</span>'))
    o.append('</div></div>')
    return "".join(o)


def cheight(n, size):
    return 76 + n * lh(size) + 24


def cx(left, col_text, size):
    """x of the character after col_text inside a codebox placed at left."""
    return left + 76 + tw(col_text, size)


def fy(top, i, size):
    """Top of line i inside a filebox placed at `top`."""
    return top + 76 + i * lh(size)


def why(text, color=BL, top=944):
    """The course's one-line "why" box, always at the bottom left."""
    rect("왜 박스", L, top, 28 * 2 + 300 + tw(text, 28) * .94, 68)
    return (f'<div id="whybox" style="position:absolute;left:{L}px;top:{top}px;height:68px;background:{tint(color, .08)};border:2px solid {tint(color, .35)};border-radius:14px;padding:0 28px;'
            f'display:flex;flex-direction:row;align-items:center;gap:22px;white-space:nowrap">'
            + p(f"font-size:28px;font-weight:900;color:{color}", "왜 이렇게 쓰나요?") + p(f"font-size:28px;color:{INK}", text) + '</div>')


def num(n, x, y, color, order=None, size=56, at=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{size}px;height:{size}px;border-radius:50%;background:{color};color:#FFFFFF;font-size:{size * .54:.0f}px;font-weight:900;line-height:{size}px;text-align:center",
             str(n), bi("fade", order) + at)


def rows(x, y, w, data, cols, row_h, order_of=None, at_of=None, kind="fade"):
    """Hairline rows (no cards). cols: list of (x offset, width, style); data rows are lists of html strings."""
    o = []
    for i, r in enumerate(data):
        yy = y + i * row_h
        od = order_of(i) if order_of else None
        o.append(hair(x, yy, w))
        for (cx, cw, st), cell in zip(cols, r):
            o.append(p(f"position:absolute;left:{x + cx}px;top:{yy}px;width:{cw}px;height:{row_h}px;display:flex;align-items:center;{st}", f"<span>{cell}</span>", bi(kind, od) + (at_of(i) if at_of and od else "")))
    o.append(hair(x, y + len(data) * row_h, w))
    return o


def m(text, color=INK, size=30):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap">{e(text)}</span>'

# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};text-rendering:geometricPrecision;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">파이썬 프로그래밍 18강</p>',
       f'<h1{SLAM(1)} style="font-size:112px;font-weight:900;line-height:1.15;color:#F6F5F1">파이썬<br>명령줄 도구</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">코드를 고치지 않고<br>명령만 바꿔서 다시 쓰는 프로그램</p>']
cov.append(term(ses("ap-min", 0, 3) + ses("stderr-pipe", 0, 4, err=["건너뜀"]) + ses("exit-three", 4, 8, err=["파일이"]), 930, 268, 1140, size=26, tid="cov-term", extra="background:#262D3A"))
cov.append(shine(2, "cov-term"))
W("cover", cov, "주문 파일을 읽어 상품별 매출을 출력하는 프로그램 하나를 끝까지 만들어요. 처음에는 파일 이름이 코드에 적혀 있어서 다른 날 매출을 보려면 코드를 고쳐야 해요. 여기에 옵션, 도움말, 파이프, 오류 안내, 종료 코드, 환경 변수를 하나씩 추가하면서 추가하기 전과 후의 결과를 비교해요. 오른쪽은 완성한 뒤에 실행할 명령과 그 결과예요.", ("intro", "들어가기"))
ORDER.append("toc")

o = [sec("prep")] + head("들어가기", "연습에 쓸 주문 파일 세 개 만들기", BL)
o.append(term([("$", "~", "uv init --no-package shop-report"), ("$", "~", "cd shop-report")] + ses("orders", 0, 4), L, 200, 1728, size=32, tid="t-prep", title="터미널"))
fx, fw = [L, L + 592, L + 1184], 544
for k, (x, n) in enumerate(zip(fx, ("mon.txt", "tue.txt", "wed.txt"))):
    o.append(codebox(n, ORDERS[n], x, 610, fw, 32, fid=f"f{k}", h=cheight(4, 32)))
o.append(underline(1, int(cx(fx[2], "필통 5500 ", 32)), int(cx(fx[2], "필통 5500 두개", 32)), 610 + 76 + 2 * lh(32) - 4, RED))
o.append(lab(fx[2] + 236, 610 + 76 + 3 * lh(32) + 2, "일부러 틀리게 적었어요", RED, 26, order=1, at=DELAY(300), over=True))
o.append(lab(L, 950, "한 줄에 상품, 가격, 수량을 적어요. 나머지 두 파일도 echo로 만들어요.", INK, 32))
W("prep", o, "터미널과 Git 10강에서 한 것처럼 uv init --no-package로 새 폴더를 만들고 들어가요. 주문 파일은 터미널과 Git 1강에서 배운 echo와 꺾쇠로 만들어요. 꺾쇠 하나는 파일을 새로 쓰고, 두 개는 파일 끝에 이어 써요. 한 줄이 주문 하나이고, 상품과 가격과 수량을 빈칸으로 띄어 적어요. 수요일 파일의 둘째 줄은 수량을 숫자 대신 두개라고 적었어요. 3파트에서 이 줄 때문에 프로그램이 멈추는 것을 보고 고칠 거예요. VS Code로 만들어도 되지만 마지막 줄 끝에서도 Enter를 한 번 눌러야 해요. 누르지 않으면 파일 두 개를 합칠 때 두 주문이 한 줄로 붙어요. 이 강의에 나오는 터미널 출력은 모두 실제로 실행한 결과예요.")

# ---------- part 1: the file name is in the code ----------
EB1 = "1. 파일 이름이 코드 안에 있으면"
o = [sec("hard")] + head(EB1, "상품별 매출을 출력하는 첫 report.py", BL)
o.append(codebox("report.py", stage("hard", 1, 13), L, 210, 910, 22, fid="code-a"))
o.append(codebox("report.py", stage("hard", 16, 20), 1024, 210, 800, 22, fid="code-b", hot={find("hard", "with open"): (BL, 1)}))
o.append(term(ses("hard-mon"), 1024, 526, 800, size=34, tid="t-hard", title="터미널"))
o.append(lab(L, 860, "계산하는 함수 두 개", GR, 36))
o.append(lab(L, 916, "한 줄을 셋으로 나누고, 상품별로 더해요", SUB, 28))
o.append(lab(1024, 860, f"{m('with open(이름) as f:', BL, 28)}는 파일을 열어 f에 담고,<br>들여쓴 줄이 끝나면 닫아요.", INK, 30, order=1))
o.append(progress(1))
W("hard", o, "처음 만든 report.py예요. read_orders는 한 줄씩 받아 빈칸에서 나누고, 상품과 가격과 수량을 튜플로 모아요. 괄호 안을 비운 split은 줄 끝의 줄바꿈도 없애요. sales_by_product는 4강에서 배운 get을 써서 딕셔너리에 상품별 매출을 더해요. 새로 나온 문법은 with open 하나예요. 파일을 열어 f에 담고, 들여쓴 줄을 모두 실행하면 파일을 닫아요. f를 for로 반복하면 파일 내용이 한 줄씩 나와요. encoding은 한글이 깨지지 않게 적어요. 파일 읽기는 FastAPI 1강에서 예외 처리와 함께 자세히 배워요. 월요일 매출은 스프링노트 18000원, 볼펜 5000원, 필통 5500원이에요.", ("filename", "파일 이름이 코드 안에 있으면"))

o = [sec("forgot")] + head(EB1, "명령은 똑같은데 결과가 달라요", BL)
o.append(codebox("report.py", [(16, 'with open("mon.txt", encoding="utf-8") as f:')], L, 214, 840, 27, fid="c-mon"))
o.append(codebox("report.py", [(16, 'with open("tue.txt", encoding="utf-8") as f:')], 984, 214, 840, 27, fid="c-tue", hot={16: (OR, 1)}))
o.append(term(ses("hard-mon"), L, 400, 840, size=38, tid="t-mon", title="고치기 전"))
o.append(term(ses("hard-tue", 0, 4), 984, 400, 840, size=38, tid="t-tue", title="코드를 고친 뒤", attrs=bi("rise", 1)))
yb = ty(400, 0, 38)
o.append(pen_box(2, int(tx(L, 0, 38)) - 10, yb + 2, int(tw("~/shop-report $ uv run report.py", 38)) + 20, lh(38) - 4, OR))
o.append(pen_box(2, int(tx(984, 0, 38)) - 10, yb + 2, int(tw("~/shop-report $ uv run report.py", 38)) + 20, lh(38) - 4, OR))
o.append(lab(L, 760, "명령만 봐서는 어느 날 매출인지 몰라요.", INK, 42, order=2))
o.append(lab(L, 832, "mon으로 되돌리는 것을 잊으면 월요일 볼펜 매출을 15000원으로 보고하게 돼요.", SUB, 34, order=2))
W("forgot", o, "화요일 매출을 보려면 코드를 열어 mon을 tue로 고치고 저장해야 해요. 고친 뒤에도 명령은 uv run report.py로 똑같고 결과만 달라요. 그래서 다음 날 이 명령을 다시 실행하면, 어느 날 매출이 나올지 코드를 열어 봐야 알 수 있어요. 파일이 서른 개면 서른 번 고쳐야 해요. 원래대로 되돌리는 것을 잊으면 5000원이어야 할 월요일 볼펜 매출을 15000원으로 보고하게 돼요.")

DOORS_IN = [("인자와 옵션", "mon.txt --min 10000", BL, "1, 2파트"), ("표준 입력", "앞 명령의 출력", OR, "3파트"), ("환경 변수", "REPORT_MIN=10000", TEAL, "5파트")]
FINAL_IN = [("인자와 옵션", "-", BL, ""), ("표준 입력", "cat이 출력한 사흘 치 주문", OR, ""), ("환경 변수", "REPORT_MIN=20000", TEAL, "")]
FINAL_OUT = [("표준 출력", "스프링노트 36000 ...", OR, ""), ("표준 오류", "건너뜀: 필통 5500 두개", RED, ""), ("종료 코드", "0", PUR, "")]
DOORS_OUT = [("표준 출력", "스프링노트 18000", OR, "3파트"), ("표준 오류", "건너뜀: 필통 5500 두개", RED, "3파트"), ("종료 코드", "0", PUR, "4파트")]


def doors(top, gap, step=True, tags=True, ins=DOORS_IN, outs=DOORS_OUT):
    """report.py in the middle, three ways in on the left and three ways out on the right."""
    o, cxx, cw = [], 760, 400
    h = gap * 2 + 150
    o.append(f'<div id="prog" style="position:absolute;left:{cxx}px;top:{top}px;width:{cw}px;height:{h}px;border-radius:28px;background:{T_BG};box-shadow:{SH_SAT};display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:48px;font-weight:700;color:{T_CMD}", "report.py") + '</div>')
    for i, (t, v, c, n) in enumerate(ins):
        y, od = top + 20 + i * gap, (i + 1 if step else None)
        o.append(lab(L, y, t, c, 38, order=od))
        o.append(lab(L, y + 54, e(v), INK, 30, order=od, mono=True))
        o.append(path_svg(f"M{L + 450},{y + 52} L{cxx - 20},{y + 52}", c, order=od, width=6))
        if tags:
            o.append(lab(L + 230, y + 8, n, GRAY, 24, order=od))
    for i, (t, v, c, n) in enumerate(outs):
        y, od = top + 20 + i * gap, (i + 4 if step else None)
        o.append(path_svg(f"M{cxx + cw + 14},{y + 52} L{cxx + cw + 150},{y + 52}", c, order=od, width=6))
        o.append(lab(1340, y, t, c, 38, order=od))
        o.append(lab(1340, y + 54, e(v), INK, 30, order=od, mono=True))
        if tags:
            o.append(lab(1530, y + 8, n, GRAY, 24, order=od))
    return o


o = [sec("doors")] + head(EB1, "명령줄 도구의 입력 세 가지와 출력 세 가지", BL)
o.append(lab(L, 206, "입력", SUB, 30))
o.append(lab(1340, 206, "출력", SUB, 30))
o += doors(270, 200, step=False)
o.append(lab(L, 880, "지금 report.py는 표준 출력만 써요. 나머지 다섯 가지를 하나씩 배워요.", INK, 38))
o.append(spot(1, L - 20, 270, 640, 130, pad=4))
o.append(spot_off(2))
W("doors", o, "오늘 만들 프로그램이 받는 입력과 내보내는 출력을 모두 그렸어요. 왼쪽 세 가지는 입력이에요. 명령 뒤에 적는 인자와 옵션, 앞 명령의 출력을 받는 표준 입력, 터미널에 저장해 두는 환경 변수예요. 오른쪽 세 가지는 출력이에요. 결과는 표준 출력으로, 안내와 오류는 표준 오류로 내보내고, 끝날 때는 종료 코드라는 번호를 남겨요. 파트마다 하나씩 직접 써 보니까 이름은 지금 외우지 않아도 돼요. 왼쪽 맨 위의 인자부터 시작해요.")

o = [sec("argv")] + head(EB1, "명령 뒤에 적은 값은 sys.argv에 들어와요", BL)
o.append(codebox("show.py", ["import sys", "", "print(sys.argv)"], L, 210, 560, 36))
o.append(term(ses("show", 0, 2), 700, 210, 1124, size=36, tid="t-show", title="터미널", h=cheight(3, 36)))
cells = [("'show.py'", "[0]", "실행한 파일 이름", GRAY), ("'mon.txt'", "[1]", "첫 번째로 적은 값", BL), ("'10000'", "[2]", "두 번째로 적은 값", OR)]
for i, (v, ix, d, c) in enumerate(cells):
    x = L + i * 588
    o.append(f'<div{bi("rise", 1)}{DELAY(i * 150)} style="position:absolute;left:{x}px;top:540px;width:552px;height:150px;border-radius:20px;background:{CARD};border:4px solid {c};display:flex;align-items:center;justify-content:center">'
             + p(f"font-family:{MONO};font-size:56px;font-weight:700;color:{INK}", e(v)) + '</div>')
    o.append(lab(x, 710, f'{m("sys.argv" + ix, c, 34)}', INK, 34, order=1, at=DELAY(i * 150)))
    o.append(lab(x, 762, d, SUB, 32, order=1, at=DELAY(i * 150)))
o.append(lab(L + 1176, 818, "따옴표가 있으니 문자열이에요", OR, 30, order=2))
o.append(underline(2, L + 1176 + 100, L + 1176 + 450, 658, OR))
o.append(why("바뀌는 값을 명령에 적으면, 코드를 고치지 않고 다른 파일을 읽을 수 있어요."))
W("argv", o, "sys는 파이썬의 실행 환경을 다루는 모듈이에요. 파이썬에 들어 있어서 따로 설치하지 않아요. sys.argv는 명령에 적은 글을 빈칸에서 나눠 담은 리스트예요. uv run은 빠지고 파일 이름이 0번이라, 우리가 처음 적은 값은 1번이에요. 10000은 숫자처럼 보이지만 따옴표가 붙어 있어요. 명령으로 들어온 값은 언제나 문자열이라서, 계산하려면 int로 바꿔야 해요.")

o = [sec("argvuse")] + head(EB1, "파일 이름을 명령에서 받기", BL)
wa = find("argv", "with open")
o.append(codebox("report.py", [(1, "import sys"), (None, "..."), (wa, 'with open(sys.argv[1], encoding="utf-8") as f:'), (wa + 1, "    orders = read_orders(f)")], L, 210, 1000, 32, hot={1: (BL, 1), wa: (BL, 1)}))
o.append(lab(1140, 336, f'<span style="font-family:{MONO};color:{RED};text-decoration:line-through">"mon.txt"</span> 자리에', INK, 34, order=1))
o.append(lab(1140, 390, f'{m("sys.argv[1]", BL, 34)}', INK, 34, order=1))
argt = ses("argv")
o.append(term(argt[0:4], L, 550, 848, size=32, tid="t-a1", title="터미널"))
o.append(term(argt[4:8], 976, 550, 848, size=32, tid="t-a2", title="터미널"))
o.append(under(2, argt, 0, "mon.txt", L, 550, 32, T_OK))
o.append(under(2, argt[4:8], 0, "tue.txt", 976, 550, 32, T_OK))
o.append(lab(L, 860, "코드는 그대로 두고 명령만 바꿨어요. 명령을 보면 어느 날 매출인지 알 수 있어요.", INK, 38, order=2))
W("argvuse", o, "맨 위에 import sys를 추가하고, 따옴표로 적어 둔 mon.txt 자리에 sys.argv[1]을 넣었어요. 이제 명령 끝의 파일 이름만 바꾸면 다른 날 매출이 나와서, 파일이 서른 개여도 코드는 고치지 않아요. 나중에 터미널 기록을 봐도 어느 날 매출을 계산했는지 알 수 있어요.")

o = [sec("argvmiss")] + head(EB1, "파일 이름을 빠뜨리면 IndexError로 멈춰요", BL)
o.append(term(ses("argv-miss", err=["IndexError"]), L, 210, 1728, size=38, tid="t-am", title="터미널"))
o.append(shake(1, "t-am"))
o.append(under(1, ses("argv-miss"), 5, "IndexError: list index out of range", L, 210, 38, T_ERR))
o.append(lab(L, 680, "이때 sys.argv에 든 값", SUB, 32, order=2))
o.append(lab(L, 736, "['report.py']", INK, 56, order=2, mono=True))
o.append(lab(L + 560, 748, "0번뿐이라 1번을 꺼낼 수 없어요.", INK, 38, order=2))
o.append(lab(L, 860, "처음 쓰는 사람은 이 오류만 보고 무엇을 더 적어야 하는지 알 수 없어요.", INK, 36, order=3))
W("argvmiss", o, "파일 이름을 적지 않고 실행하면 멈춰요. sys.argv에 report.py 하나만 있는데 1번을 꺼내려 했기 때문이에요. 2강에서 본 IndexError와 같아요. 코드를 만든 사람은 맨 아래 줄을 보고 원인을 짐작하지만, 이 프로그램을 처음 받은 동료는 파일 이름을 적어야 한다는 것을 알 수 없어요. 그래서 다음 파트에서는 무엇이 빠졌는지 알려 주는 argparse를 써요.")

# ---------- part 2: argparse ----------
EB2 = "2. 옵션과 도움말 (argparse)"
o = [sec("apfile")] + head(EB2, "argparse를 쓰면 빠진 값의 이름이 나와요", GR)
fa = find("file", "parser = ")
o.append(codebox("report.py", stage("file", fa, fa + 2) + [(None, "...")] + stage("file", find("file", "with open"), find("file", "with open")), L, 206, 1728, 30, hot={fa + 1: (GR, 1), find("file", "with open"): (GR, 1)}))
o.append(term(ses("ap-miss", err=["report.py: error"]), L, 556, 1728, size=32, tid="t-ap", title="파일 이름을 빠뜨렸을 때"))
o.append(under(2, ses("ap-miss"), 2, "required: file", L, 556, 32, T_CMD))
o.append(lab(L, 812, f'{m("add_argument(" + chr(34) + "file" + chr(34) + ")", GR, 32)}로 등록하면 {m("args.file", GR, 32)}로 꺼내 써요.', INK, 34, order=1))
o.append(lab(L, 868, "맨 위에 import argparse를 추가해요. 파이썬에 들어 있어서 설치하지 않아요.", SUB, 30))
o.append(why("받을 값을 등록해 두면, 빠졌는지 확인하고 안내하는 코드를 쓰지 않아도 돼요.", GR))
o.append(progress(2))
W("apfile", o, "argparse는 명령 뒤에 적은 값을 나눠서 이름을 붙여 주는 모듈이에요. 추가하는 코드는 세 줄이에요. ArgumentParser로 준비하고, add_argument로 받을 값을 등록하고, parse_args로 명령에 적힌 값을 읽어요. file이라는 이름으로 등록했으니 args.file로 꺼내요. 파일 이름을 적고 실행하면 결과는 전과 같아요. 빠뜨리면 IndexError 대신 두 줄이 나와요. usage 줄은 사용법이고, 그다음 줄은 file이 빠졌다고 알려 줘요. 실제 터미널에서는 파이썬 3.14부터 이 글에 색이 들어가요.", ("argparse", "옵션과 도움말"))

o = [sec("aphelp")] + head(EB2, "설명만 적으면 만들어지는 --help 도움말", GR)
o.append(codebox("report.py", stage("file", fa, fa + 1), L, 200, 1728, 30))
o.append(term(ses("ap-help1"), L, 410, 1130, size=28, tid="t-help", title="터미널"))
hy = lambda i: ty(410, i, 28) + lh(28) // 2
o.append(link(1, L + 32 + tw("주문 파일을 읽어 상품별 매출을 출력해요", 28) + 16, hy(3), 1290, 560, GR))
o.append(lab(1310, 520, "description에 적은 글", GR, 36, order=1))
o.append(link(2, L + 32 + tw("  file        주문 파일 이름", 28) + 16, hy(6), 1290, 690, BL))
o.append(lab(1310, 650, "help에 적은 글", BL, 36, order=2))
o.append(lab(1310, 770, "-h와 --help는<br>argparse가 자동으로 추가해요", SUB, 32, order=2))
o.append(why("도움말을 다른 파일에 따로 쓰면, 코드만 고치고 도움말은 빠뜨리기 쉬워요.", GR, top=952))
W("aphelp", o, "--help를 붙여 실행하면 사용법이 나와요. 이 글을 출력하는 코드는 적지 않았는데, 위 코드의 description과 help에 적은 글이 그대로 나와요. positional arguments는 이름 없이 순서대로 적는 값이고, options는 앞에 줄표를 붙여 적는 값이에요. 다른 사람이 만든 도구를 쓸 때도 --help부터 확인해요. git commit --help나 uv run --help를 실행해도 사용법이 나와요.")

o = [sec("apmin")] + head(EB2, "출력할 상품을 금액으로 고르는 --min", GR)
mn = find("min", '"--min"')
o.append(codebox("report.py", stage("min", find("min", "def at_least"), find("min", "won >= minimum")) + [(None, "...")] + stage("min", mn, mn), L, 200, 1728, 29, hot={mn: (GR, 1)}))
o.append(term(ses("ap-min"), L, 494, 1000, size=30, tid="t-min", title="터미널"))
for i, (k, d) in enumerate([("type=int", "받은 문자열을 숫자로 바꿔요"), ("default=0", "안 적으면 0이에요"), ("--min", "줄표가 붙은 값은 빼도 돼요")]):
    o.append(lab(1150, 520 + i * 124, k, GR, 38, order=1, mono=True, at=DELAY(i * 150)))
    o.append(lab(1150, 574 + i * 124, d, INK, 32, order=1, at=DELAY(i * 150)))
o.append(why("옵션을 빼면 결과가 전과 같아서, 지금까지 쓰던 명령을 고치지 않아도 돼요.", GR))
W("apmin", o, "만 원 이상 팔린 상품만 보고 싶어요. 먼저 기준 금액 이상인 상품만 남기는 at_least 함수를 만들어요. 12강에서 배운 딕셔너리 컴프리헨션이에요. 기준 금액은 --min으로 받아요. 줄표 두 개가 붙은 이름은 옵션이라서 적어도 되고 빼도 돼요. type=int는 들어온 문자열을 숫자로 바꾸고, default=0은 옵션을 적지 않았을 때 쓸 값이에요. 10000을 적으면 스프링노트가 빠지고, 적지 않으면 전처럼 세 줄이 나와요. 매출을 출력하는 마지막 반복문에서는 sales_by_product의 결과를 at_least에 넣어요.")

o = [sec("apwrong")] + head(EB2, "잘못 입력하면 계산하기 전에 멈춰요", GR)
o.append(term(ses("ap-type", err=["report.py: error"]), L, 214, 1728, size=36, tid="t-w1", title="숫자 자리에 글자를 적었을 때"))
o.append(term(ses("ap-typo", err=["report.py: error"]), L, 520, 1728, size=36, tid="t-w2", title="옵션 이름을 틀렸을 때"))
o.append(under(1, ses("ap-type"), 2, "argument --min: invalid int value: '만원'", L, 214, 36, T_CMD))
o.append(under(2, ses("ap-typo"), 2, "unrecognized arguments: --totla", L, 520, 36, T_CMD))
o.append(lab(L, 830, "error: 뒤에 무엇이 틀렸는지 나와요.", INK, 40))
o.append(why("type=int가 없으면 '만원'이 비교하는 줄까지 들어가서 TypeError로 멈춰요.", GR))
W("apwrong", o, "명령을 잘못 입력한 예 두 가지예요. 위는 숫자 자리에 만원이라고 적었고, 아래는 --total을 --totla로 잘못 적었어요. --total은 다음 장에서 만들어요. 둘 다 파일을 열기 전에 멈추고, error 뒤에 무엇이 틀렸는지 나와요. type=int를 빼면 문자열이 그대로 at_least까지 들어가서 금액을 비교하는 줄에서 TypeError가 나요. 값을 받을 때 검사하면 프로그램을 쓰는 사람이 잘못 적은 곳을 바로 고칠 수 있어요.")

o = [sec("aptotal")] + head(EB2, "--total은 값을 적지 않는 옵션이에요", GR)
tt = find("total", '"--total"')
ti = find("total", "if args.total")
o.append(codebox("report.py", stage("total", tt, tt) + [(None, "...")] + stage("total", ti - 1, ti + 4), L, 200, 1220, 26, hot={tt: (GR, 1), ti: (GR, 1), ti + 1: (GR, 1)}))
o.append(lab(1370, 262, "적으면 True<br>안 적으면 False", GR, 38, order=1))
o.append(term(ses("ap-total"), L, 640, 1220, size=32, tid="t-tot", title="터미널"))
o.append(lab(1370, 720, "합계만 출력해요", INK, 36, order=2))
o.append(lab(1370, 806, "옵션은 같이 써도 돼요.<br>10000원 이상만 더해요", INK, 36, order=2))
W("aptotal", o, "상품별 매출 대신 합계만 볼 때 쓰는 옵션이에요. action을 store_true로 적으면 옵션 뒤에 값을 적지 않아요. 명령에 --total이 있으면 args.total이 True, 없으면 False예요. True면 합계만 출력하고, False면 상품별로 출력해요. 화요일 합계는 30500원이고, --min 10000을 함께 적으면 만 원 이상 팔린 상품만 더해서 26000원이에요. 옵션 두 개는 어떤 순서로 적어도 결과가 같아요.")

o = [sec("trybad")] + head(EB2, "함수만 불러왔는데 usage가 나오고 멈춰요", GR)
o.append(codebox("try_min.py", TRY_MIN.rstrip("\n").split("\n"), L, 210, 1100, 34))
o.append(term(ses("try-bad", err=["try_min.py: error"]), L, 500, 1728, size=36, tid="t-tb", title="터미널"))
o.append(under(1, ses("try-bad"), 1, "try_min.py", L, 500, 36, T_CMD))
o.append(lab(1240, 290, "at_least가 5500원을<br>남기는지만 보고 싶어요", INK, 34))
o.append(lab(L, 800, "import하면 report.py가 위에서부터 모두 실행돼요.", INK, 40, order=2))
o.append(lab(L, 866, "parse_args()까지 실행됐는데, 명령에 파일 이름이 없어서 멈췄어요.", SUB, 34, order=2))
W("trybad", o, "at_least가 기준과 똑같은 5500원을 남기는지 따로 확인하려고 작은 파일을 만들었어요. from report import at_least만 했는데 usage가 나오고 멈춰요. 17강에서 본 것처럼 import하면 그 파일이 위에서부터 모두 실행돼요. 그래서 parse_args까지 실행됐고, 명령에 파일 이름이 없어서 멈췄어요. 계산하는 함수만 불러오려면 명령줄을 다루는 코드와 나눠야 해요.")

o = [sec("main")] + head(EB2, "계산과 명령줄을 나누면 함수만 불러올 수 있어요", GR)
o.append(f'<div style="position:absolute;left:{L}px;top:206px;width:820px;height:400px;border-radius:24px;background:{tint(GR, .10)}"></div>')
o.append(f'<div style="position:absolute;left:1004px;top:206px;width:820px;height:400px;border-radius:24px;background:{tint(BL, .10)}"></div>')
o.append(lab(L + 40, 232, "계산", GR, 44))
o.append(lab(L + 170, 244, "값을 받아 값을 반환해요", SUB, 30))
for i, t in enumerate(["def read_orders(lines):", "def sales_by_product(orders):", "def at_least(sales, minimum):"]):
    o.append(p(f"position:absolute;left:{L + 40}px;top:{324 + i * 84}px;font-family:{MONO};font-size:36px;font-weight:700;white-space:nowrap", pyhtml(t)))
o.append(lab(1044, 232, "명령줄", BL, 44))
o.append(lab(1210, 244, "옵션 읽기, 파일 열기, 출력", SUB, 30))
for i, t in enumerate(["def main():", "    args = parser.parse_args()", "", 'if __name__ == "__main__":', "    main()"]):
    if t:
        o.append(p(f"position:absolute;left:1044px;top:{316 + i * 54}px;font-family:{MONO};font-size:34px;font-weight:700;white-space:pre", pyhtml(t)))
o.append(term(ses("try-good"), L, 636, 1100, size=32, tid="t-tg", title="터미널", attrs=bi("rise", 1)))
o.append(lab(1240, 690, "함수만 불러와도<br>usage가 안 나와요", GR, 36, order=1))
o.append(lab(1240, 810, "쓰던 명령은 그대로예요", INK, 34, order=1))
o.append(why("다음 강의에서 왼쪽 함수만 불러와 자동으로 검사해요.", GR))
W("main", o, "명령줄을 다루는 줄을 모두 main 함수 안에 넣고, 17강에서 배운 if __name__ 줄로 직접 실행할 때만 호출해요. main 안으로 옮긴 줄은 네 칸 들여쓰기만 했고 내용은 그대로예요. 왼쪽 함수 세 개는 파일을 열지도, 화면에 출력하지도 않아요. 그래서 try_min.py에서 함수만 불러올 수 있고, 기준과 똑같은 5500원이 남는 것도 확인했어요. 명령으로 실행한 결과는 전과 같아요. 이 구조는 강의 끝까지 유지해요.")

# ---------- part 3: pipes, stdin, stdout, stderr ----------
EB3 = "3. 파이프와 표준 오류"
o = [sec("pipe")] + head(EB3, "|는 앞 명령의 출력을 뒤 명령에 넘겨요", OR)
o.append(term([("$", PROMPT, f'cat mon.txt tue.txt <span style="color:#FFFFFF;font-weight:700">|</span> uv run report.py -', "raw")], L, 206, 1728, size=40, tid="t-pc"))
o.append(p(f"position:absolute;left:{L}px;top:440px;width:470px;height:250px;border-radius:24px;background:{T_BG};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:34px;font-weight:700;color:{T_CMD}", "cat mon.txt tue.txt"))
o.append(p(f"position:absolute;left:1000px;top:440px;width:420px;height:250px;border-radius:24px;background:{T_BG};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:34px;font-weight:700;color:{T_CMD}", "report.py -"))
o.append(f'<div style="position:absolute;left:566px;top:520px;width:434px;height:90px;background:{tint(OR, .20)};border-top:5px solid {OR};border-bottom:5px solid {OR}"></div>')
o.append(path_svg("M590,565 L980,565", OR, pid="p-pipe", arrow=False, width=1))
for i in range(3):
    o.append(f'<div{PATH(1, "p-pipe", 1100)}{DELAY(i * 260)} style="position:absolute;left:{864 - i * 130}px;top:549px;width:110px;height:32px;border-radius:16px;background:{OR}"></div>')
o.append(lab(690, 446, "파이프", OR, 38))
o.append(path_svg("M1434,565 L1540,565", OR, order=2, width=6))
o.append(lab(1570, 496, "스프링노트 22500<br>볼펜 20000<br>필통 16500", INK, 30, order=2, mono=True))
o.append(lab(L, 716, "표준 출력", OR, 36, order=1))
o.append(lab(L, 768, "print와 cat의 출력이 나가는 곳", INK, 30, order=1))
o.append(lab(1000, 716, "표준 입력", OR, 36, order=1))
o.append(lab(1000, 768, "프로그램이 입력을 받는 곳", INK, 30, order=1))
o.append(lab(L, 860, "이틀 치를 합친 파일을 새로 만들지 않아도 돼요.", INK, 38))
o.append(why("파일은 cat이 합쳐서, report.py에 합치는 코드를 추가하지 않아도 돼요.", OR))
o.append(progress(3))
W("pipe", o, "월요일과 화요일 주문을 합쳐서 보려고 해요. cat에 파일을 여러 개 적으면 차례로 이어서 출력해요. 그 뒤에 세로줄을 적으면 cat의 출력이 화면에 나오지 않고 report.py로 들어가요. 이 세로줄을 파이프라고 불러요. 프로그램이 결과를 내보내는 곳이 표준 출력, 입력을 받는 곳이 표준 입력이에요. 지금까지 print로 출력한 글도 표준 출력으로 나갔고, 표준 출력이 화면에 연결돼 있어서 화면에 보였어요. 명령 맨 끝의 줄표 하나는 표준 입력에서 읽으라는 뜻이고, 다음 장에서 코드를 만들어요.", ("pipes", "파이프와 표준 오류"))

o = [sec("stdin")] + head(EB3, "-를 적으면 파일 대신 표준 입력에서 읽어요", OR)
sd = find("stdin", 'args.file == "-"')
o.append(codebox("report.py", stage("stdin", 2, 2) + [(None, "...")] + stage("stdin", sd, sd + 4), L, 200, 1120, 30, hot={2: (OR, 1), sd: (OR, 1), sd + 1: (OR, 1)}))
o.append(lab(1260, 392, f'{m("sys.stdin", OR, 40)}', INK, 36, order=1))
o.append(lab(1260, 450, "파일처럼 for로 반복하면<br>한 줄씩 나와요", INK, 34, order=1))
o.append(term(ses("pipe-in"), L, 648, 1728, size=30, tid="t-pi", title="터미널", h=None))
W("stdin", o, "파일 이름 자리에 줄표 하나를 적으면 표준 입력에서 읽도록 고쳐요. 줄표를 표준 입력이라는 뜻으로 쓰는 도구가 많아요. sys.stdin을 for로 반복하면 파이프로 들어온 글이 파일을 읽을 때처럼 한 줄씩 나와요. read_orders는 줄을 하나씩 받기만 하면 돼서 고치지 않았어요. 이틀 합계는 59000원이에요. 파이프 없이 줄표만 적으면 프로그램이 키보드 입력을 기다려요. 멈춘 것처럼 보이면 Ctrl+C로 나와요.")

o = [sec("bars")] + head(EB3, "report.py의 출력을 막대 그리는 프로그램에 넘기기", OR)
o.append(codebox("bars.py", BARS.rstrip("\n").split("\n"), L, 206, 890, 30))
o.append(lab(1020, 300, "한 줄을 상품과 금액<br><b>둘로</b> 나눠요", INK, 36))
o.append(lead(1004, 326, 738, 206 + 76 + 3 * lh(30) + 22, OR))
o.append(lab(1020, 450, "1000원마다 # 하나", INK, 36))
o.append(term(ses("pipe-bars"), L, 600, 1728, size=38, tid="t-pb", title="터미널", attrs=bi("rise", 1)))
W("bars", o, "이번에는 report.py가 앞 명령이에요. bars.py는 표준 입력으로 상품과 금액을 받아서 천 원마다 샵을 하나씩 출력하는 작은 프로그램이에요. 2강에서 구분선을 만들 때처럼 문자열에 수를 곱해서 반복해요. 한 줄에 상품과 금액 두 값만 들어온다고 보고 product, won 두 변수에 나눠 담아요. report.py는 표준 출력으로 내보내기만 하고, bars.py에 맞춘 코드는 없어요. 줄을 둘로 나누는 이 코드가 세 장 뒤에 오류를 내요.")

o = [sec("crash")] + head(EB3, "틀린 줄 하나 때문에 나머지 매출도 못 봐요", OR)
o.append(term(ses("bad-crash", err=["ValueError"]), L, 206, 1290, size=30, tid="t-cr", title="터미널"))
o.append(codebox("wed.txt", ORDERS["wed.txt"], 1426, 206, 398, 26, fid="wed", hot={2: RED}))
o.append(under(1, ses("bad-crash"), 10, "ValueError: invalid literal for int() with base 10: '두개'", L, 206, 30, T_ERR))
o.append(lab(L, 860, "맞는 두 줄은 계산하고, 틀린 줄은 건너뛴 뒤 안내하도록 고쳐요.", INK, 40, order=2))
W("crash", o, "수요일 파일에는 수량을 두개라고 적은 줄이 있어요. int가 두개를 숫자로 바꾸지 못해서 ValueError로 멈췄어요. 틀린 줄은 하나인데 스프링노트와 볼펜 매출도 나오지 않아요. 틀린 줄이 있을 때 멈출지 건너뛸지는 프로그램마다 달라요. 돈이 나가는 계산이라면 멈춰야 해요. 여기서는 참고용 보고서라서 틀린 줄은 건너뛰고, 어느 줄인지 반드시 알려 주기로 해요. 알리지 않고 건너뛰면 합계가 왜 모자라는지 알 수 없어요.")

o = [sec("read2")] + head(EB3, "맞는 주문과 틀린 줄을 나눠서 반환하기", OR)
r2 = find("badout", "def read_orders")
o.append(codebox("report.py", stage("badout", r2, r2 + 9), L, 206, 1350, 27, hot={r2 + 2: (OR, 1), r2 + 5: (BL, 1), r2 + 8: (OR, 1), r2 + 9: (OR, 1)}))
o.append(lab(1480, 440, "값이 세 개이고,<br>가격과 수량이<br>모두 숫자일 때만", BL, 34, order=1))
o.append(lab(1480, 610, "아니면 bad에 담기", OR, 34, order=1))
o.append(lab(L, 790, f'{m("isdecimal()", BL, 32)}은 글자가 모두 숫자면 True예요. {m("strip()", OR, 32)}은 줄 끝의 줄바꿈을 없애요.', INK, 34))
o.append(why("int로 바꾸기 전에 숫자인지 확인하면, 틀린 줄이 있어도 멈추지 않아요.", OR))
W("read2", o, "read_orders를 고쳐요. 한 줄을 나눈 값이 세 개이고 가격과 수량이 모두 숫자일 때만 orders에 담고, 아니면 그 줄을 bad에 담아요. isdecimal은 글자가 모두 숫자면 True를 반환해요. 두개는 False예요. strip은 앞뒤 빈칸과 줄바꿈을 없애서, 나중에 출력할 때 빈 줄이 끼지 않게 해요. 마지막에 orders와 bad를 함께 반환하니까 받는 쪽도 orders, bad 두 변수로 받아요. 이 함수는 화면에 아무것도 출력하지 않고, 안내는 main에서 출력해요.")

o = [sec("badout")] + head(EB3, "안내를 print로 출력했더니 뒤 프로그램이 멈췄어요", OR)
bo = find("badout", "for line in bad")
o.append(codebox("report.py", stage("badout", bo, bo + 1), L, 206, 820, 32, hot={bo + 1: RED}))
o.append(term(ses("badout"), 984, 206, 840, size=30, tid="t-bo", title="화면에서는 문제가 없어 보여요"))
o.append(term(ses("badout-pipe", err=["ValueError"]), L, 510, 1728, size=34, tid="t-bp", title="파이프로 연결하면", attrs=bi("rise", 1)))
o.append(shake(2, "t-bp"))
o.append(under(2, ses("badout-pipe"), 5, "ValueError: too many values to unpack (expected 2, got 4)", L, 510, 34, T_ERR))
o.append(lab(L, 930, f'bars.py가 {m("건너뜀: 필통 5500 두개", RED, 32)}를 매출로 받았어요. 값이 두 개여야 하는데 네 개예요.', INK, 34, order=2))
W("badout", o, "main에서 틀린 줄을 print로 안내했어요. 화면에서 보면 문제가 없어 보이는데, 파이프로 연결하면 bars.py가 멈춰요. print로 출력한 글은 모두 표준 출력으로 나가고, 파이프는 표준 출력을 그대로 넘겨요. 그래서 건너뜀 줄도 매출과 함께 bars.py로 들어갔어요. bars.py는 상품과 금액 두 값을 받아야 하는데 네 개가 와서 too many values to unpack으로 멈췄어요. 오류가 난 곳은 bars.py지만 고칠 곳은 안내를 출력한 report.py예요.")

o = [sec("stderr")] + head(EB3, "안내는 표준 오류로 따로 내보내요", OR)
se = find("stderr", "for line in bad")
o.append(codebox("report.py", stage("stderr", se, se + 1), L, 206, 1728, 38, hot={se + 1: (GR, 1)}))
o.append(lab(int(cx(L, '        print("건너뜀:", line, ', 38)), 434, "표준 오류로 보내요", GR, 34, order=1))
o.append(term(ses("stderr-pipe", err=["건너뜀"]), L, 506, 1728, size=36, tid="t-sp", title="터미널", attrs=bi("rise", 2)))
o.append(lab(1130, 636, "표준 오류는 파이프로 가지 않고<br>화면에 바로 나와요", T_ERR, 30, order=2, over=True))
o.append(why("결과와 안내를 나눠 내보내면, 뒤 프로그램은 결과만 받고 안내는 화면에 남아요.", OR))
W("stderr", o, "print에 file=sys.stderr를 추가하면 글이 표준 오류로 나가요. 표준 오류도 화면에 보이지만, 파이프와 꺾쇠로는 넘어가지 않아요. 그래서 건너뜀 줄은 화면에 바로 나오고, bars.py는 매출 두 줄만 받아 막대를 그렸어요. 고친 곳은 print 줄의 끝부분뿐이에요. 파이썬이 멈출 때 나오는 Traceback과, 명령을 잘못 입력했을 때 argparse가 출력하는 usage도 표준 오류로 나가요.")

# the lab: where the notice goes x how the command ends (six real runs)
o = [sec("paths", "none")] + head(EB3, "눌러 보기: 안내를 보내는 곳과 명령 끝 바꾸기", OR)
SVGB = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'
o.append('<style>.pl button{font-family:' + MONO + ';font-size:28px;font-weight:700;height:64px;padding:0 26px;border-radius:14px;border:2px solid #CFCABF;background:#FFFFFF;color:#4A5262;cursor:pointer}'
         '.pl button.on{background:#B26A00;border-color:#B26A00;color:#FFFFFF}.pl button:focus-visible{outline:4px solid #2459C9;outline-offset:3px}</style>')
o.append(lab(L, 190, "‘건너뜀’ 안내를 보내는 곳", SUB, 28))
o.append(f'<div id="pl-way" class="pl" style="position:absolute;left:{L}px;top:234px;display:flex;flex-direction:row;gap:14px"><button data-v="out" class="on">print(...)</button><button data-v="err">print(..., file=sys.stderr)</button></div>')
o.append(lab(984, 190, "명령 끝에 적는 것", SUB, 28))
o.append('<div id="pl-end" class="pl" style="position:absolute;left:984px;top:234px;display:flex;flex-direction:row;gap:14px"><button data-v="" >없음</button><button data-v="file">&gt; wed-report.txt</button><button data-v="pipe" class="on">| uv run bars.py</button></div>')
o.append(p(f"position:absolute;left:{L}px;top:420px;width:320px;height:260px;border-radius:24px;background:{T_BG};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:40px;font-weight:700;color:{T_CMD}", "report.py"))
o.append(lab(440, 396, "표준 출력", OR, 28))
o.append(lab(440, 656, "표준 오류", RED, 28))
o.append(f'<svg {SVGB}><path id="pl-o" d="M430,470 L1040,470" stroke="{OR}" stroke-width="54" fill="none" stroke-opacity=".22"/><path id="pl-e" d="M430,620 L1040,620" stroke="{RED}" stroke-width="54" fill="none" stroke-opacity=".16"/></svg>')
o.append(f'<div id="pl-ro" style="position:absolute;left:560px;top:446px;height:48px;display:flex;flex-direction:row;gap:10px;align-items:center"></div>')
o.append(f'<div id="pl-re" style="position:absolute;left:560px;top:596px;height:48px;display:flex;flex-direction:row;gap:10px;align-items:center"></div>')
o.append(f'<div id="pl-to" style="position:absolute;left:1060px;top:420px;width:764px;height:100px;border-radius:18px;background:{CARD};border:3px solid {OR};display:flex;align-items:center;padding:0 28px">' + p(f"font-size:34px;font-weight:700;color:{INK}", "bars.py", ' id="pl-tot"') + '</div>')
o.append(f'<div style="position:absolute;left:1060px;top:570px;width:764px;height:100px;border-radius:18px;background:{CARD};border:3px solid {RED};display:flex;align-items:center;padding:0 28px">' + p(f"font-size:34px;font-weight:700;color:{INK}", "화면") + '</div>')
o.append(term([("d", "")], L, 716, 1728, size=26, tid="pl-term", title="실제로 실행한 화면", h=300))
LAB = {("out", ""): "badout", ("out", "file"): "badout-file", ("out", "pipe"): "badout-pipe", ("err", ""): "stderr", ("err", "file"): "stderr-file", ("err", "pipe"): "stderr-pipe"}
runs = {f"{a}|{b}": out(n) for (a, b), n in LAB.items()}
with open(os.path.join(HERE, "lab_paths.js"), encoding="utf-8") as f:
    o.append('<script type="text/slide-js">\nconst RUNS = ' + json.dumps(runs, ensure_ascii=False) + ';\n' + f.read() + '</script>')
W("paths", o, "앞의 두 장에서 본 것을 직접 바꿔 봐요. 왼쪽 버튼으로 건너뜀 안내를 보낼 곳을, 오른쪽 버튼으로 명령 끝에 적을 것을 골라요. 가운데 그림에서 안내와 매출이 어디로 가는지 보고, 아래 화면에서 실제로 실행한 결과를 비교해요. print로 보내고 파일로 저장하면 보고서 파일 안에 건너뜀 줄이 들어가요. 화면에는 아무것도 나오지 않아서 틀린 줄이 있었는지 모르고 지나가요. 표준 오류로 바꾸면 안내는 화면에 나오고, 파일에는 매출만 남아요.")

# ---------- part 4: exit code ----------
EB4 = "4. 종료 코드"
o = [sec("return")] + head(EB4, "실패했는데 보고서를 보냈다고 나와요", PUR)
rt = find("return", "elif os.path.exists")
o.append(codebox("report.py", stage("return", rt, rt + 5), L, 206, 1230, 30, hot={rt: PUR, rt + 3: PUR, rt + 4: PUR, rt + 5: PUR}))
o.append(lab(1380, 264, "파일이 있는지<br>먼저 확인해요", PUR, 34))
o.append(lab(1380, 420, "없으면 안내하고<br>main을 끝내요", PUR, 34))
o.append(lab(1380, 530, "맨 위에 import os도 추가해요", SUB, 28))
o.append(term(ses("return-and", 0, 3, err=["파일이"]), L, 610, 1728, size=32, tid="t-ra", title="터미널", attrs=bi("rise", 1)))
o.append(frame(2, ses("return-and"), 2, "보고서를 보냈어요", L, 610, 32, T_ERR))
o.append(lab(L, 860, f'{m("&&", PUR, 38)}는 앞 명령이 성공했을 때만 뒤 명령을 실행해요.', INK, 38, order=2))
o.append(lab(L, 926, "파일이 없다고 안내했는데도 뒤 명령이 실행됐어요.", SUB, 32, order=2))
o.append(progress(4))
W("return", o, "sun.txt는 없는 파일이에요. 그냥 열면 Traceback이 길게 나와서, os.path.exists로 파일이 있는지 먼저 확인하고 없으면 안내를 출력한 뒤 return으로 끝냈어요. os.path.exists를 쓰려면 맨 위에 import os도 추가해요. 앰퍼샌드 두 개는 앞 명령이 성공했을 때만 뒤 명령을 실행하라는 뜻이에요. 그런데 매출 보고서가 비어 있는데도 뒤 명령이 실행돼서 보냈다고 나왔어요. 터미널은 화면에 나온 안내를 읽고 성공과 실패를 판단하지 않아요. 무엇으로 판단하는지는 다음 장에 나와요.", ("exitcode", "종료 코드"))

o = [sec("exitcode")] + head(EB4, "프로그램이 끝날 때 남기는 종료 코드", PUR)
o.append(term(ses("return", err=["파일이"]), L, 210, 1040, size=38, tid="t-rc", title="터미널"))
o.append(frame(1, ses("return"), 3, "0", L, 210, 38, T_ERR))
o.append(lab(1200, 250, "종료 코드", PUR, 44))
o.append(lab(1200, 322, f"{m('echo $?', PUR, 36)}는 바로 앞 명령의<br>종료 코드를 출력해요", INK, 36))
o.append(hair(L, 620, 1728))
o.append(lab(L, 656, "0", GR, 120, weight=900, order=2, mono=True))
o.append(lab(L + 130, 700, "성공했어요", INK, 44, order=2))
o.append(lab(L + 800, 656, "1, 2", RED, 120, weight=900, order=2, mono=True))
o.append(lab(L + 1130, 700, "실패했어요", INK, 44, order=2))
o.append(lab(L, 868, "return으로 main이 끝나면 0이 남아요. &&는 이 번호로 판단해요.", INK, 38, order=2))
W("exitcode", o, "모든 프로그램은 끝날 때 번호를 하나 남기고, 이 번호를 종료 코드라고 불러요. 0이면 성공이고 0이 아니면 실패예요. echo $?를 실행하면 바로 앞 명령이 남긴 번호가 나와요. 파일이 없다고 안내했지만 return으로 정상 종료했기 때문에 0이 남았어요. 앰퍼샌드 두 개는 이 번호로 판단해서 뒤 명령을 실행했어요. echo도 번호를 남기는 명령이라서, echo $?를 두 번 실행하면 두 번째에는 echo가 남긴 0이 나와요.")

o = [sec("exit")] + head(EB4, "실패했으면 sys.exit(1)로 끝내요", PUR)
ex = find("exit", "sys.exit(1)")
o.append(codebox("report.py", stage("exit", ex - 2, ex), L, 200, 1300, 33, hot={ex: (PUR, 1)}))
o.append(lab(1430, 362, f'<span style="font-family:{MONO};color:{RED};text-decoration:line-through">return</span> 자리에', INK, 34, order=1))
o.append(term(ses("exit", err=["파일이"]), L, 462, 860, size=32, tid="t-ex", title="터미널", attrs=bi("rise", 1)))
o.append(lab(1000, 540, "1이 남아서<br>뒤 명령이 실행되지 않아요.", INK, 38, order=1))
o.append(term(ses("exit-and", err=["파일이"]), L, 770, 1728, size=28, tid="t-ea", attrs=bi("rise", 2)))
W("exit", o, "return 대신 sys.exit(1)을 써요. 프로그램을 그 자리에서 끝내고 종료 코드 1을 남겨요. 같은 명령을 다시 실행하면, 없는 파일일 때는 안내만 나오고 뒤 명령이 실행되지 않아요. 월요일 파일로 실행하면 정상으로 끝나서 보냈다고 나와요. 배포 서버나 자동 검사도 이 번호를 보고 멈출지 계속할지 정해요. 그래서 안내만 출력하고 종료 코드를 0으로 두면, 자동으로 실행되는 작업은 실패한 뒤에도 다음 단계로 넘어가요.")

o = [sec("three")] + head(EB4, "report.py가 남기는 종료 코드 0, 1, 2", PUR)
data = [[f'<span style="font-family:{MONO};color:{GR}">0</span>', m("uv run report.py mon.txt --total", INK, 32), m("28500", INK, 32), "성공했어요"],
        [f'<span style="font-family:{MONO};color:{RED}">1</span>', m("uv run report.py sun.txt --total", INK, 32), m("파일이 없어요: sun.txt", RED, 30), "우리가 sys.exit(1)로 정했어요"],
        [f'<span style="font-family:{MONO};color:{OR}">2</span>', m("uv run report.py --total", INK, 32), m("... arguments are required: file", RED, 26), "argparse가 정한 번호예요"]]
cols = [(0, 110, "font-size:96px;font-weight:900"), (120, 660, ""), (800, 540, ""), (1350, 378, f"font-size:30px;font-weight:700;color:{SUB}")]
o += [lab(L, 210, "번호", GRAY, 26), lab(L + 120, 210, "실행한 명령", GRAY, 26), lab(L + 800, 210, "화면", GRAY, 26), lab(L + 1350, 210, "설명", GRAY, 26)]
o += rows(L, 256, 1728, data, cols, 180, order_of=lambda i: i + 1, kind="wipe")
o.append(lab(L, 838, "파이썬이 오류로 멈출 때(Traceback)도 1이 남아요.", INK, 34, order=3))
o.append(why("번호가 다르면, 명령을 고쳐야 하는지 파일을 찾아야 하는지 번호만 보고 알아요.", PUR))
W("three", o, "report.py가 남기는 번호는 세 가지예요. 0은 성공했을 때, 1은 파일이 없을 때 우리가 정해서 남긴 번호, 2는 명령을 잘못 입력했을 때 argparse가 남기는 번호예요. 유닉스 도구는 대체로 명령을 잘못 썼을 때 2, 그 밖의 실패에 1을 쓰고, 파이썬 문서에도 그렇게 적혀 있어요. 틀린 줄을 건너뛴 경우는 매출을 출력했으니 0으로 뒀어요. 파이프로 연결하면 echo $?는 맨 뒤 프로그램의 번호를 보여 줘요. 그래서 앞 프로그램이 실패해도 0이 나올 수 있어요.")

# ---------- part 5: environment variables ----------
EB5 = "5. 환경 변수와 비밀 값"
o = [sec("envone")] + head(EB5, "매번 적던 --min 값을 환경 변수에서 받기", TEAL)
en = find("env", "REPORT_MIN")
o.append(codebox("report.py", stage("env", en, en + 1), L, 206, 1728, 31, hot={en: (TEAL, 1)}))
o.append(term(ses("env-one"), L, 420, 1130, size=30, tid="t-e1", title="터미널"))
o.append(under(2, ses("env-one"), 0, "REPORT_MIN=10000", L, 420, 30, T_OK))
o.append(lab(1280, 470, "이름=값을 앞에 붙이면<br>그 명령에만 적용돼요", TEAL, 36, order=2))
o.append(lab(1280, 620, "다음 명령에는<br>남아 있지 않아요", INK, 34, order=2))
o.append(lab(L, 840, f'{m("os.environ", TEAL, 34)}에는 환경 변수가 딕셔너리처럼 들어 있어서, 4강의 {m("get(이름, 없을 때 값)", TEAL, 34)}을 그대로 써요.', INK, 34))
o.append(why("환경 변수는 문자열이지만, argparse가 기본값도 type=int로 바꿔 줘요.", TEAL))
o.append(progress(5))
W("envone", o, "우리 문구는 늘 만 원 이상 팔린 상품만 봐요. 매번 --min 10000을 적는 대신 환경 변수로 정해 둘 수 있어요. 환경 변수는 터미널이 프로그램을 실행할 때 함께 넘겨주는 이름과 값이에요. default 자리에 os.environ.get을 넣어서, REPORT_MIN이 있으면 그 값을, 없으면 문자열 0을 쓰게 했어요. 명령 앞에 이름=값을 붙이면 그 명령 하나에만 적용돼요. 등호 양쪽에 빈칸을 두면 안 돼요. 환경 변수로 들어온 값은 문자열이지만, argparse는 기본값이 문자열이면 type으로 바꿔 줘요. 그래서 금액을 비교할 때는 숫자예요.", ("env", "환경 변수와 비밀 값"))

o = [sec("export")] + head(EB5, "옵션, 환경 변수, 기본값 순서로 값을 정해요", TEAL)
ee = ses("env-export")
o.append(term(ee, L, 206, 1060, size=30, tid="t-ee", title="터미널", h=theight(len(ee), 30)))
for i, (t, v, c, d) in enumerate([("옵션", "--min 5500", GR, "이번 한 번만"), ("환경 변수", "REPORT_MIN=10000", TEAL, "이 터미널에서 계속"), ("기본값", '"0"', GRAY, "아무것도 안 정했을 때")]):
    y = 230 + i * 208
    o.append(num(i + 1, 1230, y, c, order=i + 1))
    o.append(lab(1310, y - 2, t, c, 42, order=i + 1))
    o.append(lab(1310, y + 60, e(v), INK, 32, order=i + 1, mono=True))
    o.append(lab(1310, y + 108, d, SUB, 30, order=i + 1))
o.append(lab(1230, 868, "위에 있는 값을<br>먼저 써요", INK, 34, order=3))
W("export", o, "앞에 export를 붙이면 그 터미널에서 뒤에 실행하는 모든 명령에 적용돼요. 그래서 월요일도 화요일도 만 원 이상 팔린 상품만 나왔어요. 이번만 5500원 이상을 보고 싶으면 옵션을 적어요. 옵션이 있으면 환경 변수를 쓰지 않아요. unset으로 지우면 기본값 0으로 돌아가서 세 줄이 모두 나와요. 명령에 직접 적은 값, 터미널에 저장한 값, 코드에 적은 값 순서로 찾아서 먼저 있는 값을 써요. 다른 도구들도 거의 이 순서를 따라요. export한 값은 터미널을 닫으면 사라지고, 다른 터미널 창에는 적용되지 않아요.")

o = [sec("secret")] + head(EB5, "비밀 값은 코드와 명령에 적지 마세요", TEAL)
data = [["코드에 적으면", "커밋할 때 함께 들어가요"], ["옵션으로 넘기면", "터미널 기록에 남아 위 화살표로 다시 보여요"], [f'<span style="color:{TEAL}">환경 변수로 받으면</span>', "코드에는 이름만 있어요"]]
cols = [(0, 420, f"font-size:36px;font-weight:700;color:{INK}"), (440, 700, f"font-size:32px;color:{SUB}")]
o += rows(L, 206, 1060, data, cols, 92)
o.append(codebox("key_check.py", KEY_CHECK.rstrip("\n").split("\n"), L, 520, 1060, 30, hot={4: (TEAL, 1), 8: (TEAL, 2)}, h=cheight(8, 30)))
o.append(term(ses("key-miss", err=["SHOP_API"]), 1186, 206, 638, size=27, tid="t-km", title="터미널"))
o.append(lab(1200, 700, "없으면 바로 멈추고<br>1을 남겨요", INK, 34, order=1))
o.append(lab(1200, 830, "값은 출력하지 않고<br>있는지만 알려요", TEAL, 36, order=2))
W("secret", o, "비밀번호나 API 키 같은 비밀 값을 어디에 둘지 정해요. 코드에 적으면 커밋할 때 같이 올라가요. 옵션으로 넘기면 입력한 명령이 터미널 기록에 남아서, 위 화살표를 누르면 키가 그대로 다시 나와요. 환경 변수로 받으면 코드에는 이름만 있어요. key_check.py는 키가 있는지 확인하는 작은 프로그램이에요. 키가 없으면 표준 오류로 알리고 종료 코드 1로 끝나요. 키가 있을 때도 값은 출력하지 않아요. 화면을 녹화하거나 로그를 남기면 출력한 값이 함께 남기 때문이에요.")

o = [sec("dotenv")] + head(EB5, ".env에 적어 두고 실행할 때 읽기", TEAL)
for i, (t, c) in enumerate([("Git에서 .env를 제외해요", TEAL), (".env에 값을 적고 저장해요", TEAL), ("실행할 때 --env-file로 알려 줘요", TEAL)]):
    y = [200, 478, 706][i]
    o.append(num(i + 1, L, y, c, order=i or None))
    o.append(lab(L + 80, y + 6, t, INK, 36, order=i or None))
o.append(term(ses("key-ignore", 0, 2), L + 80, 272, 1000, size=30, tid="t-gi"))
o.append(codebox(".env", ["SHOP_API_KEY=demo-secret-123"], L + 80, 548, 700, 28, fid="envf", attrs=bi("rise", 1), h=cheight(1, 28)))
o.append(lab(920, 640, "연습용으로 지어낸 값이에요", SUB, 30, order=1))
o.append(term(ses("key-env", err=["SHOP_API_KEY가 없"])[0:2] + ses("key-env", 4, 6, err=["SHOP_API_KEY가 없"]), L + 80, 776, 1000, size=27, tid="t-ke", attrs=bi("rise", 2)))
o.append(lab(1240, 290, f"{m('.env*', TEAL, 32)} .env로 시작하는 파일을<br>모두 제외해요", INK, 30))
o.append(lab(1240, 384, f"{m('!.env.example', TEAL, 32)} 예시 파일은<br>다시 포함해요", INK, 30))
o.append(lab(1240, 800, "이 옵션이 없으면 못 읽어요", INK, 36, order=2))
o.append(lab(1240, 862, "파이썬은 .env를<br>자동으로 읽지 않아요", SUB, 30, order=2))
W("dotenv", o, "키처럼 계속 쓰는 값은 .env라는 텍스트 파일에 이름=값으로 적어 둬요. 파일을 만들기 전에 .gitignore부터 고쳐서 Git에서 제외해요. uv init이 만든 .gitignore에는 .env가 없어요. 느낌표가 붙은 줄은 이름만 적은 예시 파일은 올리겠다는 뜻이에요. .env는 VS Code로 만들어요. echo로 만들면 값이 터미널 기록에 남아요. 실행할 때 --env-file .env를 붙이면 uv가 파일을 읽어 환경 변수로 넣어 주고, 붙이지 않으면 키가 없다고 나와요. 화면의 값은 연습용으로 지어낸 거예요. 비밀 값이 커밋에 들어갔을 때 할 일은 터미널과 Git 17강에 있어요.")

o = [sec("final")] + head(EB5, "입력과 출력 여섯 가지를 모두 쓴 명령", TEAL)
o += doors(206, 170, step=False, tags=False, ins=FINAL_IN, outs=FINAL_OUT)
fl = ses("final", err=["건너뜀"])
o.append(term(fl, L, 746, 1728, size=28, tid="t-fi", title="터미널", attrs=bi("rise", 1)))
W("final", o, "처음에는 코드를 고쳐야 다른 날 매출을 볼 수 있었어요. 지금은 명령 한 줄로 사흘 치를 합치고, 2만 원 이상 팔린 상품만 골라 막대로 그려요. 2만 원이라는 기준은 이 명령에만 적용한 환경 변수로 넘겼어요. 틀린 줄은 화면에 안내되고 막대에는 섞이지 않아요. 스프링노트는 36000원이라 샵이 서른여섯 개예요. report.py는 주문을 끝까지 읽었으니 종료 코드 0을 남겨요. 다음 강의에서는 이 report.py의 계산 함수를 불러와 자동으로 검사해요.")

# ---------- summary ----------
EB6 = "정리"
o = [sec("trouble")] + head(EB6, "막히면 화면에 나온 글을 왼쪽에서 찾아요", RED)
tr = [("the following arguments are required: file", "파일 이름을 안 적었어요", "이름이나 -를 적어요"),
      ("unrecognized arguments: --totla", "옵션 이름이 틀렸어요", "--help로 이름을 봐요"),
      ("아무것도 안 나오고 멈춰 있어요", "-만 적고 파이프가 없어요", "Ctrl+C로 나와요"),
      ("too many values to unpack", "안내가 결과에 섞였어요", "file=sys.stderr를 추가해요"),
      ("한글이 깨져 나와요", "Windows의 파이썬 3.14 이하예요", "export PYTHONUTF8=1"),
      ("SHOP_API_KEY가 없어요", ".env를 안 읽었어요", "--env-file .env를 붙여요")]
o += [lab(L, 212, "보이는 것", GRAY, 26), lab(L + 800, 212, "원인", GRAY, 26), lab(L + 1290, 212, "할 일", GRAY, 26)]
cols = [(0, 790, ""), (800, 480, f"font-size:30px;color:{SUB}"), (1290, 438, f"font-size:30px;font-weight:700;color:{INK}")]
data = [[(m(q, RED, 28) if q.isascii() or "KEY" in q else f'<span style="font-size:32px;font-weight:700;color:{INK}">{e(q)}</span>'), e(a_), e(c_)] for q, a_, c_ in tr]
o += rows(L, 260, 1728, data, cols, 112, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 100), kind="rise")
W("trouble", o, "막혔을 때 화면에 나온 글을 왼쪽 열에서 찾아요. 셋째 줄은 오류가 아니라 프로그램이 키보드 입력을 기다리는 상태예요. Ctrl과 C를 같이 눌러 나와요. 다섯째 줄은 Windows에서 파이썬 3.14 이하를 쓸 때 볼 수 있어요. 파이프로 들어온 한글을 UTF-8이 아닌 방식으로 읽어서 상품 이름이 엉뚱한 글자로 나와요. export PYTHONUTF8=1을 한 번 실행하고 같은 명령을 다시 실행해요. 3.15부터는 UTF-8이 기본이에요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};text-rendering:geometricPrecision;font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:72px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
groups = [("받기", GR, [('add_argument("file")', "꼭 적는 값"), ('add_argument("--min", type=int)', "빼도 되는 옵션"), ("for line in sys.stdin:", "파이프로 들어온 줄"), ('os.environ.get("이름", "0")', "환경 변수")]),
          ("내보내기", OR, [("print(결과)", "표준 출력: 파이프와 >로 이어져요"), ("print(안내, file=sys.stderr)", "표준 오류: 화면에 바로 나와요"), ("sys.exit(1)", "실패로 끝내요. 정상이면 0"), ("if not key:", "비밀 값은 있는지만 확인해요")]),
          ("터미널", PUR, [("앞 | 뒤", "앞의 출력을 뒤에 넘겨요"), ("앞 && 뒤", "앞이 0으로 끝나면 뒤를 실행해요"), ("echo $?", "바로 앞 명령의 종료 코드"), ("uv run --env-file .env ...", ".env를 읽고 실행해요")])]
for i, (t, c, rr) in enumerate(groups):
    x = L + i * 600
    if i:
        o.append(hair(x - 32, 190, 2, h=590))
    o.append(lab(x, 186, e(t), c, 40))
    for j, (k, d) in enumerate(rr):
        o.append(lab(x, 268 + j * 130, e(k), INK, 28, mono=True))
        o.append(lab(x, 312 + j * 130, e(d), SUB, 28))
o.append(hair(L, 816, 1728))
o.append(lab(L, 846, "값은 옵션, 환경 변수, 기본값 순서로 찾아요.", INK, 38))
o.append(lab(L, 912, "계산하는 함수는 값을 반환하고, 출력은 main()에서 해요.", INK, 38))
W("cheatsheet", o, "왼쪽은 값을 받는 네 가지 방법, 가운데는 내보내는 방법, 오른쪽은 터미널에서 쓰는 명령이에요. 계산하는 함수가 값을 반환하기 때문에, 화면을 눈으로 확인하지 않고도 결과가 맞는지 코드로 검사할 수 있어요. 다음 강의에서 이 함수들을 검사하니 shop-report 폴더를 지우지 마세요.")

# ---------- toc (page numbers from ORDER) ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [(BL, "파일 이름이 코드 안에 있으면", "코드에 적힌 파일 이름, 입력과 출력 여섯 가지, sys.argv", "hard", "argvmiss"),
         (GR, "옵션과 도움말 (argparse)", "--help, --min, --total, 계산과 명령줄 나누기", "apfile", "main"),
         (OR, "파이프와 표준 오류", "|와 -, 틀린 줄 건너뛰기, file=sys.stderr", "pipe", "paths"),
         (PUR, "종료 코드", "echo $?, &&, sys.exit(1)", "return", "three"),
         (TEAL, "환경 변수와 비밀 값", "REPORT_MIN, 값을 정하는 순서, .env", "envone", "final")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};text-rendering:geometricPrecision;word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (c, h_, s_, a, b) in enumerate(parts, 1):
    y = 206 + (i - 1) * 140
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 24, str(i), c, 66, weight=900))
    t.append(lab(L + 130, y + 24, h_, INK, 38))
    t.append(lab(L + 130, y + 80, e(s_), SUB, 28))
    t.append(lab(L + 1428, y + 46, f"{page[a]}~{page[b]}쪽", GRAY, 32, w=300, align="right"))
t.append(hair(L, 206 + 5 * 140, 1728))
t.append(lab(L, 926, f"{page['prep']}쪽에서 폴더와 주문 파일부터 만들어요. {page['trouble']}쪽은 막힐 때 보는 표, {page['cheatsheet']}쪽은 한 장 요약이에요.", INK, 32))
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('report.py 하나에 다섯 파트에 걸쳐 기능을 추가해요. 파트마다 불편한 점을 먼저 확인하고, 코드를 조금 고친 뒤 같은 명령을 다시 실행해 달라진 결과를 봐요. 평소에는 1파트와 2파트의 내용을 가장 많이 써요. 시간이 모자라면 2파트까지 하고 쉬었다가 3파트부터 이어 가요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T09:00:00Z"}, "lists": "css", "title": "파이썬 명령줄 도구", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
