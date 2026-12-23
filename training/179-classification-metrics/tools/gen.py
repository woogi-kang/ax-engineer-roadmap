"""Generates every slide of 179 "분류 모델 채점하기" and slides/deck.json.

Story: a no-show model for reservations scores 93.2% and finds none of the 32 no-shows, while a model that always says "comes" scores
93.6%. The answers are counted into four cells by hand, then with confusion_matrix; precision and recall come from those cells. The cut on
predict_proba is moved, first by eye (dots cut by a line, a lab slide), then in a table. Which number to watch follows from what a mistake
costs. The cut is picked on the validation rows, 200 reshuffles show how much a score measured where it was picked is inflated, and the test
rows are opened once at the end.

Every code cell and output is read from tools/out.json, written by tools/run_nb.py with a real Jupyter kernel. tools/inflate.log is the
same check on fresh data. Nothing is typed in by hand except the ten reservations of the counting picture, which are the cell "ten".

Layout rules (tools/DESIGN.md): one focal object per slide, labels on the picture, hairline rows instead of cards. The four cells keep one
place and one color on every slide: rows are the truth, columns the answer, as scikit-learn prints them. Highlights: tools/highlight.py.
Usage: python3 tools/gen.py slides
"""
import html, json, os, re, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from highlight import *  # noqa: F401,F403,E402

with open(os.path.join(HERE, "out.json"), encoding="utf-8") as fh:
    NB = json.load(fh)["cells"]
PROBA, DIFF, CURVE = (json.loads(t) for t in NB["dump"]["out"][:3])
pen_box = box

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SANS = "'Noto Sans KR', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Noto Sans KR', monospace"
BG, INK, SUB, LINE, CARD = "#F6F5F1", "#1D2330", "#4A5262", "#DCD8CE", "#FFFFFF"
BL, GR, OR, PUR, RED, GRAY, TEAL, PINK = "#2459C9", "#1F8A4C", "#B26A00", "#5A3BB8", "#A33131", "#6A7180", "#0F7C86", "#A23B72"
TP, FN, FP, TN = GR, RED, PUR, GRAY          # 찾음, 놓침, 헛알림, 넘김
FIT, VAL, TEST = TEAL, OR, PINK              # 학습용, 고르기용, 채점용 (52강과 같은 색)
PRE, REC = BL, "#B8560F"                     # 정밀도, 재현율
SH_HERO = "0 24px 60px rgba(29,35,48,.14)"
L = 96
CW = 0.6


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
            print(f"  밖으로 나감 {sid}: {n} {x + w:.0f} {y + h:.0f}")
        for m_, x2, y2, w2, h2 in RECTS[i + 1:]:
            gap = 0 if n[0] == m_[0] == "글" else 10
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 + gap and y2 < y + h + gap:
                print(f"  겹침 {sid}: {n} / {m_}")
    RECTS.clear()
    with open(os.path.join(OUT, sid + ".html"), "w") as f:
        f.write("\n".join(parts) + f"\n<aside>{e(notes)}</aside>\n</section>\n")


def sec(sid, transition="fade"):
    return (f'<section id="{sid}" data-transition="{transition}" style="background:{BG};color:{INK};font-family:{SANS};'
            f'font-variant-ligatures:none;word-break:keep-all;padding:96px;display:flex;flex-direction:column">')


def head(eyebrow, title, color=BL):
    return [p(f"position:absolute;left:{L}px;top:44px;width:1728px;font-size:26px;font-weight:700;color:{color}", e(eyebrow), ' id="eyebrow"'),
            f'<h2 id="title" style="position:absolute;left:{L}px;top:92px;width:1728px;font-size:56px;font-weight:700;line-height:1.2;color:{INK}">{title}</h2>']


PARTS = ["정확도의 함정", "네 칸", "정밀도와 재현율", "기준 옮기기", "무엇을 볼까", "고르고 채점하기"]


def progress(n):
    items = []
    for i, t in enumerate(PARTS, 1):
        on = i == n
        items.append(f'<span style="display:flex;align-items:center;gap:8px;color:{BL if on else "#B4B0A6"}">'
                     f'<span style="width:30px;height:30px;border-radius:50%;background:{BL if on else "#E4E0D6"};color:{"#FFFFFF" if on else "#8E8A80"};'
                     f'font-size:18px;font-weight:900;line-height:30px;text-align:center">{i}</span>{e(t)}</span>')
    return (f'<div id="progress" style="position:absolute;right:{L}px;top:42px;display:flex;flex-direction:row;gap:28px;font-size:22px;font-weight:700;'
            f'line-height:30px;white-space:nowrap">' + "".join(items) + '</div>')


def tw(text, size):
    return sum(size * (0.92 if ord(c) > 0x1100 else CW) for c in text)


def lab(x, y, text, color=INK, size=28, order=None, w=None, weight=700, align="left", mono=False, kind="fade", lid=None, extra="", at="", over=False):
    plain = [html.unescape(re.sub("<[^>]*>", "", t)) for t in text.split("<br>")]
    if not over:
        rect("글 " + plain[0][:12], x, y, w or max(tw(t, size) * (1 if mono else .96) for t in plain), len(plain) * size * 1.35)
    wd = f"width:{w}px;" if w else "white-space:nowrap;"
    fam = f"font-family:{MONO};" if mono else ""
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{wd}{fam}font-size:{size}px;font-weight:{weight};line-height:1.35;color:{color};text-align:{align};{extra}", text, i + bi(kind, order) + at)


SV = 'viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible"'


def svg(inner, order=None, kind="fade", sid=None):
    i = f' id="{sid}"' if sid else ""
    return f'<svg{i}{bi(kind, order)} {SV}>{inner}</svg>'


def lead(x1, y1, x2, y2, color=SUB, order=None, width=3):
    """A thin leader line from a label to the thing it explains, ending in a dot."""
    return (svg(f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>', order, "draw")
            + svg(f'<circle cx="{x2}" cy="{y2}" r="7" fill="{color}"/>', order))


def arr(x1, y1, x2, y2, color=GRAY, order=None, width=6, dashed=False):
    d = f"M{x1},{y1} L{x2},{y2}"
    k = zlib.crc32(d.encode()) % 99999
    mk = f'<defs><marker id="ah{k}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>'
    da = ' stroke-dasharray="14 12"' if dashed else ""
    return svg(f'{mk}<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da} marker-end="url(#ah{k})"/>', order, "fade" if dashed else "draw")


def tint(hexcolor, a):
    r, g, b = (int(hexcolor[k:k + 2], 16) for k in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


def hair(x, y, w, color=LINE, order=None, h=2):
    return f'<div{bi("fade", order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}"></div>'


def m(text, color=INK, size=30):
    return f'<span style="font-family:{MONO};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap">{e(text)}</span>'


def c_(text, color):
    return f'<span style="color:{color}">{text}</span>'


def rows(x, y, w, data, cols, row_h, order_of=None, at_of=None, kind="fade"):
    """Hairline rows (no cards). cols: list of (x offset, width, style); data rows are lists of html strings."""
    o = []
    for i, r in enumerate(data):
        yy = y + i * row_h
        od = order_of(i) if order_of else None
        o.append(hair(x, yy, w))
        for (cx, cw, st), cell_ in zip(cols, r):
            o.append(p(f"position:absolute;left:{x + cx}px;top:{yy}px;width:{cw}px;height:{row_h}px;display:flex;align-items:center;{st}", f"<span>{cell_}</span>", bi(kind, od) + (at_of(i) if at_of and od else "")))
    o.append(hair(x, y + len(data) * row_h, w))
    return o


# ---------- notebook cell (the look of 45-53): a white box with [n] in the gutter, the output under it ----------
KW = r"\b(?:def|return|for|in|if|elif|else|import|from|as|and|not|or|True|False|None)\b"
PYTOK = re.compile(r'(?P<c>#.*)|(?P<s>"""[^"]*"""|f?"[^"]*")|(?P<k>' + KW + r')|(?P<n>\b\d+(?:\.\d+)?\b)')
TOKCOL = {"s": GR, "k": PUR, "n": OR, "c": GRAY}
GUT = 64


def paint(t):
    o, i = [], 0
    for k in PYTOK.finditer(t):
        o.append(e(t[i:k.start()]))
        o.append(f'<span style="color:{TOKCOL[k.lastgroup]}">{e(k[0])}</span>')
        i = k.end()
    return "".join(o) + e(t[i:])


def lh(size):
    return round(size * 1.42)


def code_h(n, size):
    return n * lh(size) + 28


def cell_h(k, size, a=0, b=None, out=True, err=False):
    c = NB[k]
    n = len(c["code"].split("\n")[a:b])
    r = len(c["out"]) if out is True else len(out) if out else 0
    return code_h(n, size) + (14 + r * lh(size) if r else 0)


def cell(k, left, top, w, size=28, a=0, b=None, out=True, hot=None, outhot=None, n=None, oorder=None, cid=None):
    """Cell k of the real notebook. a, b: code lines to show. out: True, False or a list of lines. hot: {line: color or (color, order)}."""
    c = NB[k]
    ls = c["code"].split("\n")[a:b]
    res = c["out"] if out is True else out or []
    cid = cid or "c-" + k
    h = code_h(len(ls), size)
    rect(cid, left, top, w, cell_h(k, size, a, b, out), GUT + 48 + max(tw(t, size) for t in ls))
    o = [p(f"position:absolute;left:{left}px;top:{top + 14}px;width:{GUT - 12}px;text-align:right;font-family:{MONO};font-size:22px;line-height:{lh(size)}px;color:{GRAY}", f"[{n or c['n']}]"),
         f'<div id="{cid}" style="position:absolute;left:{left + GUT}px;top:{top}px;width:{w - GUT}px;height:{h}px;background:{CARD};border:2px solid {LINE};border-radius:12px;padding:12px 0;overflow:hidden">']
    for i, t in enumerate(ls):
        band = ""
        if hot and i in hot:
            col, od = hot[i] if isinstance(hot[i], tuple) else (hot[i], None)
            band = f'<span{MARK(od) if od else ""} style="position:absolute;left:0;top:0;width:100%;height:100%;background:{tint(col, .13)}"></span>'
        o.append(p(f"position:relative;height:{lh(size)}px;font-family:{MONO};font-size:{size}px;line-height:{lh(size)}px;white-space:pre;color:{INK}", band + f'<span style="position:relative;padding-left:22px">{paint(t) or "&#160;"}</span>'))
    o.append('</div>')
    if res:
        o.append(f'<div id="{cid}-out"{bi("wipe", oorder)} style="position:absolute;left:{left + GUT}px;top:{top + h + 14}px;width:{w - GUT}px;height:{len(res) * lh(size)}px">')
        for i, t in enumerate(res):
            col = (outhot or {}).get(i, INK)
            bgc = f"background:{tint(col, .12)};border-radius:8px;" if outhot and i in outhot else ""
            o.append(p(f"height:{lh(size)}px;font-family:{MONO};font-size:{size}px;font-weight:{700 if outhot and i in outhot else 400};line-height:{lh(size)}px;white-space:pre;color:{col}", f'<span style="{bgc}padding:0 24px">{e(t) or "&#160;"}</span>'))
        o.append('</div>')
    return "".join(o)


def big(x, y, text, color, size=150, w=None, align="left", order=None, count=False, lid=None):
    rect("글 " + re.sub("<[^>]*>", "", text)[:10], x, y, w or tw(re.sub("<[^>]*>", "", text), size), size * 1.1)
    at = COUNT(order) if count and order else bi("fade", order)
    i = f' id="{lid}"' if lid else ""
    return p(f"position:absolute;left:{x}px;top:{y}px;{f'width:{w}px;' if w else ''}white-space:nowrap;font-size:{size}px;font-weight:900;line-height:1.1;letter-spacing:-2px;text-align:{align};color:{color}", text, i + at)


# ---------- the four cells ----------
NAMES = {"tn": ("넘김", TN), "fp": ("헛알림", FP), "fn": ("놓침", FN), "tp": ("찾음", TP)}


def matrix(x, y, cw, ch, vals, size=64, names=True, dim=(), order=None, mid="mx", rowlab=("실제 옴", "실제 노쇼"), collab=("온다고 답", "노쇼라고 답"), lw=190, per=None):
    """Rows are the truth, columns the answer, like scikit-learn. vals: {tn, fp, fn, tp}. dim: cells drawn pale. per: {cell: order}."""
    rect(mid, x, y, lw + 2 * cw + 10, 56 + 2 * ch + 10)
    o = []
    for j, t in enumerate(collab):
        o.append(p(f"position:absolute;left:{x + lw + j * (cw + 10)}px;top:{y}px;width:{cw}px;font-size:28px;font-weight:700;line-height:44px;text-align:center;color:{SUB}", t, bi("fade", order)))
    for i, t in enumerate(rowlab):
        o.append(p(f"position:absolute;left:{x}px;top:{y + 56 + i * (ch + 10)}px;width:{lw - 20}px;height:{ch}px;display:flex;align-items:center;justify-content:flex-end;font-size:28px;font-weight:700;line-height:1.3;color:{SUB};text-align:right", t, bi("fade", order)))
    for k, (i, j) in {"tn": (0, 0), "fp": (0, 1), "fn": (1, 0), "tp": (1, 1)}.items():
        nm, col = NAMES[k]
        pale = k in dim
        o.append(f'<div id="{mid}-{k}"{bi("fade", (per or {}).get(k, order))} style="position:absolute;left:{x + lw + j * (cw + 10)}px;top:{y + 56 + i * (ch + 10)}px;width:{cw}px;height:{ch}px;border-radius:16px;background:{tint(col, .05 if pale else .13)};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;opacity:{.45 if pale else 1}">'
                 + p(f"font-size:{size}px;font-weight:900;line-height:1.15;color:{col}", str(vals[k])) + (p(f"font-size:28px;font-weight:700;line-height:1.3;color:{col}", nm) if names else "") + '</div>')
    return "".join(o)


def counts(t):
    v = {"tn": 0, "fp": 0, "fn": 0, "tp": 0}
    for q, a in PROBA:
        v[("fn", "tp")[q >= t] if a else ("tn", "fp")[q >= t]] += 1
    return v


# ---------- 500 validation rows as dots on their probability ----------
SX, SW, PMAX = 250, 1050, 0.56      # left end and width of the axis, largest probability on it
LANE1, LANE2 = 560, 760             # floor of the upper lane (came) and of the lower lane (no-show)


def px(q):
    return SX + q / PMAX * SW


def dots(t, r=3.1):
    """Dots stacked in 0.02 bins, sorted, so the cut line splits a bin at the right place. Returns svg and positions."""
    o = []
    step, per = SW / PMAX * .02, 6
    for a, floor, rr, per in ((0, LANE1, r, 6), (1, LANE2, 6.5, 3)):
        bins = {}
        for q, x in sorted(PROBA):
            if x == a:
                bins.setdefault(int(q / .02), []).append(q)
        for b, qs in bins.items():
            rows_ = -(-len(qs) // per)
            for i, q in enumerate(qs):
                col_, row = i // rows_, i % rows_
                cx = SX + (b + (col_ + .5) / per) * step
                cy = floor - 8 - rr - row * (rr * 2 + 1)
                k = ("fn", "tp")[q >= t] if a else ("tn", "fp")[q >= t]
                o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr}" fill="{NAMES[k][1]}" data-p="{q}" data-a="{a}"/>')
    return "".join(o)


def strips(t, order=None, line=True, ticks=(0, .1, .2, .3, .4, .5), lid="cut"):
    """The two lanes. The cut line makes the four cells."""
    rect("점 그림", 96, 236, SX + SW - 96, LANE2 + 50 - 236)
    o = [svg(dots(t), sid="dots")]
    ax = f'<path d="M{SX},{LANE1} H{SX + SW} M{SX},{LANE2} H{SX + SW}" stroke="{INK}" stroke-width="2.5" fill="none"/>'
    o.append(svg(ax))
    for t_ in ticks:
        o.append(lab(px(t_) - 40, LANE2 + 8, f"{t_:g}", GRAY, 24, w=80, align="center", over=True))
    o.append(lab(L, LANE1 - 96, "실제로<br>온 손님<br>468건", SUB, 26, over=True))
    o.append(lab(L, LANE2 - 96, "실제<br>노쇼<br>32건", SUB, 26, over=True))
    if line:
        o.append(f'<div id="{lid}"{bi("fade", order)} style="position:absolute;left:{px(t) - 2:.1f}px;top:250px;width:4px;height:{LANE2 - 250}px;background:{INK}"></div>')
    return "".join(o)


SRC = "셀과 출력은 tools/run_nb.py로 실제 커널에서 돌린 결과예요."

# ---------- cover ----------
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px;overflow:hidden">',
       '<p style="font-size:28px;font-weight:700;color:#F2B27A;letter-spacing:2px">머신러닝 기초 7강</p>',
       f'<h1{SLAM(1)} style="font-size:120px;font-weight:900;line-height:1.15;color:#F6F5F1">분류 모델<br>채점하기</h1>',
       '<p style="font-size:40px;line-height:1.4;color:#BFC6D4">정확도는 93%인데<br>한 명도 못 찾은 모델을 가려내요</p>']
for y, t, v, c, i in ((250, "정확도", "93.2%", "#F6F5F1", "cov-1"), (560, "찾아낸 노쇼", "32명 중 0명", "#FF9C94", "cov-2")):
    cov.append(f'<div id="{i}" style="position:absolute;left:1040px;top:{y}px;width:752px;height:270px;border-radius:22px;background:#262D3A;padding:36px 48px;display:flex;flex-direction:column;justify-content:center;gap:12px">'
               + p("font-size:34px;font-weight:700;color:#BFC6D4", t) + p(f"font-size:104px;font-weight:900;line-height:1.15;letter-spacing:-2px;color:{c};white-space:nowrap", v) + '</div>')
cov.append(shine(2, "cov-2"))
W("cover", cov, "정확도가 높다고 할 일을 하는 모델은 아니에요. 오른쪽 두 숫자는 같은 모델을 같은 예약 500건으로 채점한 값이에요. 정확도는 93.2%인데, 예약하고 안 온 손님 32명은 한 명도 못 찾았어요. 오늘은 이 모델이 왜 이런 점수를 받는지 알아내고, 답을 네 칸으로 나눠 세고, 판단 기준을 옮겨서 쓸모 있게 만들어요. 마지막에는 그 기준을 어떤 데이터로 골라야 점수를 믿을 수 있는지 봐요. " + SRC, ("intro", "들어가기"))
ORDER.append("toc")

# ---------- intro ----------
EB0 = "들어가기"
o = [sec("ready")] + head(EB0, "ml-basics에 예약 표를 넣고 metrics.ipynb를 열어요")
tree = [("ml-basics/", INK, ""), ("  .venv/", GRAY, ""), ("  datasets/", INK, ""), ("    reservations.csv", TEAL, "오늘 넣는 표"), ("  logistic.ipynb", GRAY, "6강 노트북"), ("  metrics.ipynb", REC, "오늘 노트북"), ("  pyproject.toml", GRAY, "")]
rect("tree", L, 220, 800, 7 * 74 + 20)
for i, (t, c, d) in enumerate(tree):
    o.append(lab(L, 230 + i * 74, t.replace(" ", "&#160;"), c, 36, mono=True, over=True))
    if d:
        o.append(lab(L + 500, 236 + i * 74, d, c, 28, order=1, over=True))
st = [("reservations.csv를 datasets에 넣기", "해설 실습 1번의 링크로 받아요"), ("metrics.ipynb 새로 만들기", "커널은 .venv를 골라요"), ("맨 위 셀에서 표 읽기", "(2000, 4)가 나오면 준비 끝이에요")]
for i, (a, b) in enumerate(st):
    y = 236 + i * 180
    o.append(lab(1010, y, str(i + 1), BL, 60, weight=900))
    o.append(lab(1080, y + 2, a, INK, 38))
    o.append(lab(1080, y + 62, b, SUB, 30))
o.append(hair(L, 800, 1728))
o.append(lab(L, 830, "새로 설치할 패키지는 없어요. 1강에서 넣은 scikit-learn 안에 다 들어 있어요.", INK, 36))
o.append(lab(L, 892, "ml-basics 폴더가 없으면 해설의 실습 1번에 처음부터 만드는 명령이 있어요.", SUB, 32))
W("ready", o, "6강까지 쓰던 ml-basics 폴더를 그대로 이어 써요. 오늘 새로 들어오는 것은 예약 표 하나와 노트북 하나예요. 표는 해설 실습 1번의 링크로 받아 datasets 폴더에 넣어요. 노트북 이름은 metrics.ipynb로 하고 커널은 늘 하던 대로 .venv를 골라요. 화면의 셀은 위에서부터 차례로 이어지니 노트북 하나에 순서대로 쳐요. 셀 번호는 해설에서 받는 끝난 노트북과 같아요. 번호가 건너뛰는 곳은 슬라이드에 없는 셀이고, 안 쳐도 뒤 셀이 돌아가요.")

o = [sec("data")] + head(EB0, "예약 2,000건 가운데 127건이 노쇼예요")
o.append(cell("data", L, 200, 900, 26, outhot={3: RED}))
col = [("lead_days", "며칠 전에 예약했나"), ("past_noshow", "전에 노쇼한 횟수"), ("deposit", "예약금을 냈나 (1이면 냄)"), ("noshow", "안 왔나 (True면 안 옴)")]
for i, (a, b) in enumerate(col):
    o.append(lab(1060, 206 + i * 58, a, RED if a == "noshow" else INK, 28, mono=True))
    o.append(lab(1300, 206 + i * 58, b, RED if a == "noshow" else SUB, 28))
o.append(lab(1060, 480, "예약 100건을 늘어놓으면", SUB, 28))
g = "".join(f'<circle cx="{1076 + (i % 20) * 38}" cy="{550 + (i // 20) * 38}" r="14" fill="{RED if i in (13, 27, 46, 58, 71, 94) else "#CFCBC0"}"/>' for i in range(100))
rect("백 점", 1060, 534, 760, 184)
o.append(svg(g))
o.append(lab(1060, 750, "노쇼는 6건쯤이에요 (6.35%)", RED, 40, order=1))
o.append(lab(1060, 830, "안 올 손님을 미리 알면<br>전화해 확인할 수 있어요.", INK, 34, order=2))
W("data", o, "노쇼는 예약하고 연락 없이 안 오는 일이에요. 표의 한 줄이 예약 한 건이고, 마지막 열 noshow가 정답이에요. True면 안 온 손님이에요. 2,000건 가운데 127건, 100건으로 치면 6건쯤이에요. 오늘은 이렇게 한쪽이 드문 데이터를 다뤄요. 이 표는 규칙을 정해 두고 NumPy 난수로 만든 연습용이고 실제 가게의 기록이 아니에요. 만든 규칙과 씨앗 값은 해설 맨 아래 강사용 칸에 있어요. " + SRC)

# ---------- part 1 ----------
EB1 = "1. 정확도의 함정"
o = [sec("split")] + head(EB1, "채점용 500건은 지금 떼어서 덮어 둬요")
o.append(progress(1))
u = 1728 / 2000
for x0, n, t, d, c in ((0, 1000, "학습용 1,000건", "모델이 배워요", FIT), (1000, 500, "고르기용 500건", "보면서 고쳐요", VAL), (1500, 500, "채점용 500건", "마지막에 한 번", TEST)):
    x = L + x0 * u
    rect(t, x, 196, n * u - 8, 116)
    o.append(f'<div style="position:absolute;left:{x:.0f}px;top:196px;width:{n * u - 8:.0f}px;height:116px;border-radius:14px;background:{c};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px">'
             + p("font-size:34px;font-weight:900;line-height:1.3;color:#FFFFFF", t) + p("font-size:26px;font-weight:700;line-height:1.3;color:#FFFFFF", d) + '</div>')
o.append(cell("split", L, 344, 1130, 23, hot={6: TEST, 7: TEST, 8: TEST, 10: VAL, 11: VAL, 12: VAL}))
o.append(lab(1280, 540, "2,000건에서<br>채점용 500건 떼기", TEST, 32, order=1))
o.append(lab(1280, 672, "남은 1,500건에서<br>고르기용 500건 떼기", VAL, 32, order=2))
o.append(lab(1280, 830, "stratify가 노쇼 비율을<br>셋 다 같게 맞춰요 (6강).", SUB, 28, order=3))
W("split", o, "5강에서 K를 정할 때처럼 학습용을 한 번 더 나눠요. 먼저 채점용 500건을 떼어서 덮어 두고, 남은 1,500건에서 고르기용 500건을 떼어요. test_size에 0.3 같은 비율 대신 500이라고 정수를 적으면 그 수만큼 떼어요. 오늘 하는 연습은 모두 고르기용으로 해요. 채점용은 6파트 끝에서 한 번만 열어요. 왜 이렇게까지 하는지는 그때 숫자로 확인해요. " + SRC, ("trap", "정확도의 함정"))

o = [sec("model")] + head(EB1, "6강처럼 학습하고 채점하니 정확도가 93.2%예요")
o.append(cell("model", L, 210, 1130, 28, outhot={0: BL}))
o.append(big(1310, 300, "93.2%", BL, 160, order=1, count=True))
o.append(lab(1318, 500, "500건 중 466건을 맞혔어요", INK, 34, order=1))
o.append(lab(L, 860, "이만하면 가게에서 써도 될까요?", INK, 44, order=2))
W("model", o, "코드는 6강과 같아요. 표준화 기준은 학습용에서만 재고, 고르기용에는 그 기준을 적용만 해요. score는 맞힌 비율, 그러니까 정확도예요. 500건 가운데 466건을 맞혀서 93.2%가 나왔어요. 여기서 잠깐 멈춰요. 이 모델을 가게에서 써도 될까요? 먼저 답을 정하고 다음 장으로 넘어가요. " + SRC)

o = [sec("zero")] + head(EB1, "그런데 노쇼 32명 중에 찾은 사람은 0명이에요")
o.append(cell("zero", L, 210, 1100, 28, outhot={2: RED}))
g = "".join(f'<circle cx="{1310 + (i % 8) * 64}" cy="{262 + (i // 8) * 64}" r="24" fill="none" stroke="{RED}" stroke-width="5"/>' for i in range(32))
rect("서른둘", 1280, 230, 520, 256)
o.append(svg(g))
o.append(lab(1284, 510, "안 온 손님 32명, 찾은 동그라미가 없어요", RED, 26))
o.append(lab(L, 640, "노쇼라고 답한 예약은 딱 2건이었고, 둘 다 온 손님이었어요.", INK, 40, order=1))
o.append(lab(L, 712, "맞힌 466건은 모두 원래 올 손님이에요.", INK, 40, order=1))
o.append(lab(L, 830, "노쇼를 찾으려고 만든 모델인데, 찾은 노쇼가 없어요.", RED, 44, order=2))
W("zero", o, "정확도만 봤다면 모르고 지나갔을 거예요. 앰퍼샌드는 데이터 분석 1강에서 쓴 '그리고'예요. 노쇼라고 답했고 그리고 정말 노쇼인 예약만 세면 0이에요. 모델은 500건 가운데 498건에 온다고 답했고, 노쇼라고 답한 2건은 둘 다 온 손님이었어요. 466건을 맞힌 것은 사실이지만 전부 어차피 올 손님이었어요. " + SRC)

o = [sec("always")] + head(EB1, "아무것도 안 배우고 '온다'고만 답해도 93.6%예요")
o.append(cell("always", L, 210, 1130, 28, outhot={1: RED}, hot={2: RED}))
o.append(lab(1290, 290, "most_frequent는 학습용에서<br>가장 많은 쪽을 외워 두고<br>늘 그것만 답해요.", SUB, 32))
for i, (t, v, c) in enumerate((("우리 모델", 93.2, BL), ("늘 '온다'", 93.6, RED))):
    y = 660 + i * 104
    o.append(lab(L, y + 14, t, c, 34))
    rect("막대" + str(i), 330, y, 1170, 76)
    o.append(f'<div{WIPE(1)} style="position:absolute;left:330px;top:{y}px;width:{1170 * v / 100:.0f}px;height:76px;border-radius:12px;background:{c}"></div>')
    o.append(lab(1530, y + 6, f"{v}%", c, 46, order=1, weight=900))
o.append(lab(L, 896, "우리 모델은 아무것도 안 배운 모델보다도 낮아요.", INK, 40, order=2))
W("always", o, "비교할 모델이 있어야 93.2%가 낮은 점수인 줄 알아요. DummyClassifier는 scikit-learn에 들어 있는 비교용 모델이에요. most_frequent를 주면 예약 정보를 보지 않고 학습용에서 많았던 쪽, 여기서는 False만 답해요. 고르기용 500건 가운데 468건이 온 손님이니 정확도는 93.6%예요. 우리 모델이 0.4%포인트 더 낮아요. 노쇼라고 두 번 답했다가 둘 다 틀린 만큼이에요. " + SRC)

o = [sec("rare")] + head(EB1, "찾는 것이 드물수록 정확도는 저절로 높아져요")
o.append(lab(L, 210, "예약 100건 중 노쇼", SUB, 28))
o.append(lab(560, 210, "늘 '온다'고만 답하는 모델의 정확도", SUB, 28))
for i, (n, v) in enumerate(((50, 50), (6, 94), (1, 99))):
    y = 262 + i * 150
    o.append(hair(L, y, 1728))
    o.append(lab(L, y + 40, f"{n}건", RED, 52, weight=900))
    rect("막대" + str(i), 560, y + 36, 1010, 78)
    o.append(f'<div{WIPE(1)}{DELAY(i * 200)} style="position:absolute;left:560px;top:{y + 36}px;width:{1010 * v / 100:.0f}px;height:78px;border-radius:12px;background:{GRAY}"></div>')
    o.append(lab(1600, y + 42, f"{v}%", INK, 50, weight=900, order=1))
o.append(hair(L, 712, 1728))
o.append(lab(L, 752, "그래서 정확도를 들으면 먼저 두 가지를 물어요.", INK, 38, order=2))
o.append(lab(L, 820, "찾는 것이 얼마나 드문가요? 늘 많은 쪽으로만 답하면 몇 %인가요?", BL, 40, order=2))
W("rare", o, "세 모델 모두 노쇼를 한 명도 못 찾아요. 그런데 노쇼가 드물어질수록 정확도가 올라가요. 노쇼가 100건에 1건이면 아무것도 안 하고 99%예요. 신용카드 도난 거래나 불량품처럼 찾고 싶은 것은 대개 드물어요. 그래서 정확도 하나만으로는 모델이 일을 하는지 알 수 없어요. 분류 모델을 만들면 먼저 늘 많은 쪽으로만 답하는 모델의 정확도부터 재고 견줘요.")

o = [sec("flow")] + head(EB1, "오늘은 이 순서로 채점해요")
fl = [("확률", "predict_proba", "예약마다 노쇼일 확률", BL), ("기준", "proba >= t", "넘으면 노쇼라고 알려요", INK), ("네 칸", "confusion_matrix", "찾음 놓침 헛알림 넘김", GR), ("두 비율", "정밀도, 재현율", "할 일에 맞는 값을 봐요", PUR)]
for i, (a, b, d, c) in enumerate(fl):
    x = L + i * 446
    rect(a, x, 250, 390, 250)
    o.append(f'<div id="fl-{i}"{bi("fade", i + 1 if i else None)} style="position:absolute;left:{x}px;top:250px;width:390px;height:250px;border-radius:18px;background:{tint(c, .09)};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">'
             + p(f"font-size:48px;font-weight:900;color:{c}", a) + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{INK}", e(b)) + p(f"font-size:28px;color:{SUB}", d) + '</div>')
    if i:
        o.append(arr(x - 48, 375, x - 14, 375, GRAY, i + 1))
bx_, fx_ = L + 446 + 195, L + 3 * 446 + 195
o.append(svg(f'<path d="M{fx_},520 V600 H{bx_} V528 M{bx_ - 14},542 L{bx_},522 L{bx_ + 14},542" fill="none" stroke="{VAL}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>', 5, "draw"))
o.append(lab(736, 620, "고르기용 500건을 보면서 기준을 옮겨요", VAL, 36, order=5, w=896, align="center"))
o.append(hair(L, 730, 1728))
o.append(lab(L, 770, "기준이 정해지면 덮어 둔 채점용 500건으로 한 번만 채점해요.", TEST, 40, order=6))
o.append(lab(L, 850, "모델은 다시 학습하지 않아요. 바꾸는 것은 확률을 자르는 자리뿐이에요.", SUB, 34, order=6))
W("flow", o, "모델이 주는 것은 확률이고, 노쇼라고 알릴지는 기준이 정해요. predict는 그 기준을 0.5로 정해 둔 지름길이에요. 오늘은 확률을 꺼내서 기준을 우리가 정하고, 답을 네 칸으로 나눠 세고, 거기서 정밀도와 재현율을 구해요. 마음에 안 들면 기준을 옮겨서 다시 세요. 여기까지는 고르기용으로 몇 번이고 해요. 기준을 정한 다음에야 채점용을 한 번 열어요. 모델은 처음에 한 번만 학습하고 끝까지 그대로 써요.")

# ---------- part 2 ----------
EB2 = "2. 네 칸으로 세기 (혼동 행렬)"
TR = [True, False, True, False, False, True, False, True, False, False]
GU = [True, True, True, False, False, False, False, True, True, False]
assert f"truth = {TR}\nguess = {GU}" in NB["ten"]["code"]
kind = lambda a, b: "tp" if a and b else "fn" if a else "fp" if b else "tn"
v10 = {k: sum(kind(a, b) == k for a, b in zip(TR, GU)) for k in NAMES}

o = [sec("ten")] + head(EB2, "예약 10건을 놓고 먼저 손으로 세어 봐요")
o.append(progress(2))
rh, y0 = 96, 210
rect("열 건", L, y0, 1728, 3 * rh + 40)
o += [p(f"position:absolute;left:{L}px;top:{y0 + 40 + i * rh}px;width:220px;height:{rh}px;display:flex;align-items:center;font-size:32px;font-weight:700;color:{INK}", t) for i, t in enumerate(("실제", "모델의 답", "어느 칸?"))]
STEP = {"tp": 1, "fn": 2, "fp": 3, "tn": 4}
for i, (a, b) in enumerate(zip(TR, GU)):
    x = 330 + i * 150
    o.append(p(f"position:absolute;left:{x}px;top:{y0}px;width:140px;font-size:24px;font-weight:700;color:{GRAY};text-align:center", f"예약 {i + 1}"))
    for j, v in enumerate((a, b)):
        o.append(p(f"position:absolute;left:{x}px;top:{y0 + 40 + j * rh + 10}px;width:140px;height:{rh - 20}px;border-radius:12px;background:{INK if v else '#E8E5DC'};color:{'#FFFFFF' if v else SUB};font-size:32px;font-weight:700;line-height:{rh - 20}px;text-align:center", "노쇼" if v else "옴"))
    nm, c = NAMES[kind(a, b)]
    o.append(p(f"position:absolute;left:{x}px;top:{y0 + 40 + 2 * rh + 10}px;width:140px;height:{rh - 20}px;border-radius:12px;background:{tint(c, .15)};color:{c};font-size:32px;font-weight:900;line-height:{rh - 20}px;text-align:center", nm, bi("fade", STEP[kind(a, b)])))
for i, (k, d) in enumerate((("tp", "노쇼라고 했고 정말 안 왔어요"), ("fn", "온다고 했는데 안 왔어요"), ("fp", "노쇼라고 했는데 왔어요"), ("tn", "온다고 했고 왔어요"))):
    nm, c = NAMES[k]
    x = L + i * 440
    o.append(lab(x, 600, nm, c, 40, order=i + 1, weight=900))
    o.append(big(x, 660, str(v10[k]), c, 120, order=i + 1))
    o.append(lab(x, 810, d, SUB, 28, order=i + 1))
o.append(lab(L, 910, "맞은 답도 틀린 답도 두 가지씩이에요. 정확도는 이 차이를 지워요.", INK, 38, order=4))
W("ten", o, "넘기기 전에 종이에 직접 세어 봐요. 위 줄이 실제로 일어난 일, 아래 줄이 모델의 답이에요. 두 줄이 모두 노쇼면 찾음이에요. 실제는 노쇼인데 온다고 답했으면 놓침, 온 손님을 노쇼라고 했으면 헛알림이에요. 둘 다 옴이면 넘김이에요. 세어 보면 3, 1, 2, 4예요. 정확도는 찾음과 넘김을 더한 7을 10으로 나눈 70%예요. 놓침과 헛알림은 전혀 다른 실수인데 정확도 안에서는 똑같이 틀린 것 하나예요.", ("cells", "네 칸으로 세기"))

o = [sec("names")] + head(EB2, "네 칸에는 영어 이름이 하나씩 더 있어요")
o.append(matrix(L, 210, 330, 250, {"tp": "TP", "fn": "FN", "fp": "FP", "tn": "TN"}, size=84))
x = 1090
o.append(lab(x, 230, "뒤 글자는 모델의 답", INK, 38, order=1))
o.append(lab(x, 290, "P는 노쇼라고 알림 (Positive)<br>N은 온다고 답함 (Negative)", SUB, 32, order=1))
o.append(lab(x, 430, "앞 글자는 그 답이 맞았나", INK, 38, order=2))
o.append(lab(x, 490, "T는 맞음 (True)<br>F는 틀림 (False)", SUB, 32, order=2))
o.append(lab(x, 640, "FN은 '온다'고 답했는데 틀렸다,<br>그러니까 놓침이에요.", FN, 36, order=3))
o.append(lab(L, 830, "Positive는 좋다는 뜻이 아니라 우리가 찾는 쪽이라는 뜻이에요.", INK, 40, order=4))
o.append(lab(L, 896, "오늘 찾는 쪽은 노쇼예요. 그래서 노쇼가 True인 열을 정답으로 뒀어요.", SUB, 34, order=4))
W("names", o, "문서와 다른 사람의 코드에는 TP, FN, FP, TN으로 나와요. 외우기보다 뒤 글자부터 읽어요. 뒤 글자는 모델이 뭐라고 답했는지, 앞 글자는 그 답이 맞았는지예요. FN은 N이라고 답했는데 F, 틀렸다는 뜻이에요. 온다고 했는데 안 왔으니 놓침이에요. Positive를 좋은 쪽으로 읽으면 헷갈려요. 병을 찾는 검사에서 양성이 나쁜 소식인 것과 같아요. 찾는 쪽을 무엇으로 두느냐에 따라 네 칸의 이름이 모두 바뀌어요.")

o = [sec("count")] + head(EB2, "손으로 센 것을 코드로 옮기면 네 갈래예요")
o.append(cell("ten", L, 200, 1240, 25, hot={5: TP, 6: TP, 7: FN, 8: FN, 9: FP, 10: FP, 11: TN, 12: TN}))
for i, (t, c) in enumerate((("실제도 답도 노쇼", TP), ("실제만 노쇼", FN), ("답만 노쇼", FP), ("둘 다 아님", TN))):
    o.append(lab(1350, 212 + (5 + i * 2) * lh(25) + 14, t, c, 32))
o.append(hair(L, 850, 1728))
o.append(lab(L, 880, "값을 바꿔 봤다면 되돌리고 다시 실행해요. 뒤 셀이 이 두 목록과 네 숫자를 이어서 써요.", INK, 34, order=1))
W("count", o, "앞 장에서 눈으로 한 일을 그대로 옮겼어요. truth가 실제, guess가 모델의 답이고 True가 노쇼예요. if에서 위에서부터 하나만 걸리니까, 둘째 갈래까지 왔다면 답은 이미 False예요. 그래서 실제만 확인해도 놓침인 줄 알아요. 이 셀은 강의 페이지의 실습 칸에서 브라우저로도 돌려 볼 수 있어요. guess의 값을 하나 바꾸면 네 숫자 가운데 두 개가 움직여요. 바꿔 봤다면 원래 값으로 되돌리고 다시 실행해요. 뒤의 셀이 이 truth와 guess, 네 숫자를 이어서 써요. " + SRC)

o = [sec("cm10")] + head(EB2, "confusion_matrix는 위아래가 실제, 왼쪽 오른쪽이 답이에요")
o.append(cell("cm10", L, 210, 880, 28, hot={4: FN}, outhot={2: FN}))
o.append(matrix(1050, 210, 270, 190, v10, size=72))
o.append(lab(L, 590, "cm[1, 0]은 1번 줄, 0번 칸이에요.", INK, 36, order=1))
o.append(lab(L, 646, "실제 노쇼인데 온다고 답한 예약,<br>놓침이에요.", FN, 36, order=1))
o.append(pen_box(1, 1050 + 184, 210 + 56 + 194, 282, 202, FN))
o.append(hair(L, 780, 1728))
o.append(lab(L, 810, "False가 먼저, True가 나중이에요. 6강의 classes_ 순서와 같아요.", INK, 36, order=2))
o.append(lab(L, 872, "표를 거꾸로 그리는 책과 도구도 있으니, 숫자보다 축 이름을 먼저 봐요.", RED, 36, order=2))
W("cm10", o, "scikit-learn의 표는 줄이 실제, 칸이 모델의 답이에요. 이렇게 네 칸을 놓은 표를 혼동 행렬이라고 불러요. 무엇과 무엇을 헷갈렸는지 보여 준다는 뜻이에요. 순서는 정렬된 순서라 False가 0번, True가 1번이에요. 그래서 왼쪽 위가 넘김 4, 오른쪽 아래가 찾음 3이에요. 놓침은 실제 노쇼 줄의 온다 칸, cm[1, 0]이에요. 6강에서 predict_proba의 [0, 1]을 꺼낸 것과 같은 방법이에요. 다른 책이나 도구에서는 줄과 칸을 바꿔 그리기도 하고 True를 먼저 놓기도 해요. 처음 보는 표라면 축 이름부터 확인해요. " + SRC)

o = [sec("cm500")] + head(EB2, "500건을 네 칸에 넣으니 찾음이 비어 있어요")
v = counts(.5)
o.append(cell("cm500", L, 196, 1728, 27, out=False))
o.append(matrix(L, 330, 390, 210, v, size=100, per={"tp": 1}))
o.append(lab(1180, 340, "앞에서 본 93.2%는<br>어디에서 왔을까요?", INK, 40))
o.append(lab(1180, 480, "넘김 466건뿐이에요.", TN, 40, order=1))
o.append(lab(1180, 546, "찾음은 0건이에요.", TP, 40, order=1))
o.append(lab(1180, 660, "틀린 34건 가운데<br>32건이 놓침이에요.", FN, 40, order=2))
o.append(lab(L, 860, "이 모델은 틀릴 때 거의 늘 노쇼를 놓쳐요.", INK, 40, order=2))
o.append(lab(L, 930, "pred는 '찾은 사람은 0명' 장의 답이에요. 기준을 바꾼 뒤에 돌아왔다면 predict가 있는 [4]번 셀을 먼저 실행해요.", SUB, 28, order=2))
W("cm500", o, "네 칸으로 나눠 보면 이 모델이 무엇을 하는지 한눈에 보여요. 맞힌 466건은 모두 넘김 칸에 있고 찾음 칸은 0이에요. 틀린 34건 가운데 32건은 놓침, 2건은 헛알림이에요. 정확도 93.2%와 '노쇼를 한 명도 못 찾아요'가 같은 표에서 나온 말이에요. pd.DataFrame에 index와 columns로 줄 이름과 칸 이름을 붙여 두면 다음에 볼 때 헷갈리지 않아요. 노트북에는 이름 붙은 작은 표가 나와요. 화면에는 같은 숫자를 크게 그렸어요. 뒤 파트에서 pred에 다른 답을 담으니, 나중에 이 장으로 돌아와 다시 실행할 때는 [4]번 셀을 먼저 돌려요. " + SRC)

# ---------- part 3 ----------
EB3 = "3. 정밀도와 재현율"
o = [sec("two")] + head(EB3, "칸 네 개를 놓고 두 가지를 물어요")
o.append(progress(3))
chip = lambda x, y, t, c, od=None, w=132: p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:84px;border-radius:12px;background:{tint(c, .15)};color:{c};font-size:32px;font-weight:900;line-height:84px;text-align:center", t, bi("fade", od))
o.append(lab(L, 214, "정밀도", PRE, 56, weight=900))
o.append(lab(320, 230, "노쇼라고 알린 예약 가운데 정말 노쇼는 몇 %일까요?", INK, 38))
rect("알림들", L, 320, 5 * 150, 84)
for i in range(5):
    o.append(chip(L + i * 150, 320, "찾음" if i < 3 else "헛알림", TP if i < 3 else FP))
o.append(lab(890, 336, "알린 5건 중 3건", SUB, 34))
o.append(lab(1240, 312, "3 / 5 = 60%", PRE, 60, order=1, weight=900))
o.append(lab(L, 436, "낮으면 헛알림이 많아서 알림을 안 믿게 돼요.", SUB, 32, order=1))
o.append(hair(L, 530, 1728))
o.append(lab(L, 570, "재현율", REC, 56, weight=900, order=2))
o.append(lab(320, 586, "정말 노쇼인 예약 가운데 찾아낸 것은 몇 %일까요?", INK, 38, order=2))
rect("노쇼들", L, 676, 4 * 150, 84)
for i in range(4):
    o.append(chip(L + i * 150, 676, "찾음" if i < 3 else "놓침", TP if i < 3 else FN, 2))
o.append(lab(890, 692, "노쇼 4건 중 3건", SUB, 34, order=2))
o.append(lab(1240, 668, "3 / 4 = 75%", REC, 60, order=3, weight=900))
o.append(lab(L, 792, "낮으면 놓친 것이 많아요.", SUB, 32, order=3))
o.append(hair(L, 880, 1728))
o.append(lab(L, 910, "분자는 둘 다 찾음이에요. 무엇으로 나누는지만 달라요.", INK, 40, order=3))
W("two", o, "앞에서 센 예약 10건으로 두 비율을 구해요. 정밀도는 모델이 노쇼라고 알린 것만 모아 놓고, 그중에 진짜가 몇인지 봐요. 알림 5건 가운데 3건이 진짜라 60%예요. 재현율은 진짜 노쇼만 모아 놓고, 그중에 몇을 찾았는지 봐요. 노쇼 4건 가운데 3건을 찾아서 75%예요. 이름이 어려우면 질문으로 기억해요. 정밀도는 '알림을 믿어도 되나', 재현율은 '빠뜨린 게 없나'예요. 재현율은 RAG에서 필요한 조각을 빠짐없이 찾았는지 잴 때도 같은 뜻으로 써요.", ("ratio", "정밀도와 재현율"))

o = [sec("hand")] + head(EB3, "정밀도는 오른쪽 열, 재현율은 아랫줄만 봐요")
o.append(matrix(L, 192, 230, 112, v10, size=48, mid="ma", dim=("tn", "fn"), lw=170))
o.append(matrix(L, 580, 230, 112, v10, size=48, mid="mb", dim=("tn", "fp"), lw=170))
o.append(lab(L + 170, 494, "정밀도 = 찾음 / (찾음 + 헛알림)", PRE, 30))
o.append(lab(L + 170, 882, "재현율 = 찾음 / (찾음 + 놓침)", REC, 30))
o.append(cell("hand", 860, 200, 964, 28, hot={0: PRE, 1: REC}))
o.append(cell("sk", 860, 570, 964, 24, outhot={0: PRE, 1: REC}))
o.append(lab(924, 900, "손으로 구한 값과 같아요.", GR, 40, order=1))
W("hand", o, "표에서 찾음을 어느 방향으로 나누는지만 기억하면 돼요. 정밀도는 노쇼라고 답한 오른쪽 열을 더해서 나누고, 재현율은 실제 노쇼인 아랫줄을 더해서 나눠요. 두 비율 모두 넘김은 쓰지 않아요. 그래서 온 손님이 아무리 많아도 점수가 저절로 올라가지 않아요. 정확도와 다른 점이 바로 이거예요. 손으로 구한 0.6과 0.75가 precision_score와 recall_score의 값과 똑같아요. tp 같은 네 숫자는 10건을 센 셀에서 온 값이에요. " + SRC)

o = [sec("swap")] + head(EB3, "정답을 먼저 넣어요. 뒤집어도 오류가 안 나요")
o.append(cell("sk", L, 220, 1050, 30, a=2, outhot={0: PRE, 1: REC}, cid="right"))
o.append(lab(1200, 246, "정답, 그다음 모델의 답", GR, 38))
o.append(cell("swap", L, 510, 1050, 30, hot={0: (RED, 1), 1: (RED, 1)}, outhot={0: REC, 1: PRE}, cid="wrong", oorder=1))
o.append(lab(1200, 530, "거꾸로 넣으면<br>두 값이 서로 바뀌어요", RED, 38, order=1))
o.append(hair(L, 800, 1728))
o.append(lab(L, 830, "헛알림과 놓침이 자리를 바꾸기 때문이에요.", INK, 38, order=2))
o.append(lab(L, 896, "숫자가 이상하면 confusion_matrix(정답, 답)의 놓침부터 세어 봐요.", SUB, 34, order=2))
W("swap", o, "오류가 안 나서 더 위험한 실수예요. scikit-learn의 채점 함수는 모두 정답을 먼저, 모델의 답을 나중에 받아요. 순서를 바꾸면 모델이 알린 것을 실제로 여기고 채점해요. 온 손님을 노쇼라고 한 헛알림이 거꾸로 놓침이 되고, 놓침은 헛알림이 돼요. 그래서 정밀도와 재현율이 통째로 바뀌어요. 정확도는 순서를 바꿔도 같아서 눈치채기 어려워요. 함수에 넣기 전에 괄호 안의 첫째가 정답인지 봐요. " + SRC)

o = [sec("positive")] + head(EB3, "무엇을 찾는 비율인지에 따라 0%도 99.6%도 돼요")
o.append(cell("pos", L, 210, 1560, 27))
o.append(big(L, 440, "0.0%", RED, 140, order=1))
o.append(lab(L, 610, "노쇼 32명 중<br>찾은 비율", SUB, 34, order=1))
o.append(big(660, 440, "99.6%", GRAY, 140, order=1))
o.append(lab(660, 610, "온 손님 468명 중<br>온다고 답한 비율", SUB, 34, order=1))
o.append(lab(1240, 470, "pos_label은<br>찾는 쪽을 정해요.", INK, 38, order=2))
o.append(lab(1240, 600, "안 적으면 True (또는 1)예요.", SUB, 32, order=2))
o.append(hair(L, 750, 1728))
o.append(lab(L, 780, "같은 모델, 같은 답이에요. 재현율 99.6%라는 말만 들으면 속아요.", INK, 38, order=3))
o.append(lab(L, 846, "점수를 말할 때는 '노쇼의 재현율'처럼 무엇을 찾은 비율인지 붙여요.", BL, 38, order=3))
o.append(lab(L, 924, "여기의 pred도 predict가 있는 [4]번 셀의 답이에요. 숫자가 다르면 그 셀부터 다시 실행해요.", SUB, 28, order=3))
W("positive", o, "0.5 기준으로 답한 우리 모델을 두 번 채점했어요. 노쇼를 찾는 쪽으로 두면 재현율이 0%예요. pos_label=False로 온 손님을 찾는 쪽에 두면 99.6%가 나와요. 많은 쪽을 찾는 건 쉬우니까요. pos_label을 안 적으면 True나 1을 찾는 쪽으로 봐요. 그래서 정답 열을 만들 때 찾고 싶은 쪽을 True로 두는 게 편해요. 정답이 '노쇼'와 '옴' 같은 글자면 pos_label=1이 없다는 오류가 나요. 그때는 pos_label에 찾는 쪽 글자를 적어요. 두 값이 화면과 다르면 pred가 바뀐 거예요. predict가 있는 [4]번 셀을 다시 실행하고 와요. " + SRC)

o = [sec("nothing")] + head(EB3, "노쇼라고 한 번도 안 알리면 정밀도를 구할 수 없어요")
o.append(cell("warn", L, 210, 1500, 28))
w1 = NB["warn"]["err"][0].split("UndefinedMetricWarning: ")[1]
a1, b1 = w1.split(". ", 1)
rect("경고", L + GUT, 350, 1664, 140)
o.append(f'<div id="warnbox" style="position:absolute;left:{L + GUT}px;top:350px;width:1664px;height:140px;border-radius:12px;background:{tint(RED, .08)};padding:16px 24px;display:flex;flex-direction:column;justify-content:center">'
         + p(f"font-family:{MONO};font-size:24px;line-height:1.5;color:{RED};white-space:pre", "UndefinedMetricWarning: " + e(a1) + ".") + p(f"font-family:{MONO};font-size:24px;line-height:1.5;color:{RED};white-space:pre", e(b1)) + '</div>')
o.append(lab(L, 560, "찾음 0 / (찾음 0 + 헛알림 0)", INK, 48, order=1))
o.append(lab(L, 640, "0으로 나누게 돼서, scikit-learn이 0.0으로 정하고 경고를 남겨요.", SUB, 36, order=1))
o.append(hair(L, 730, 1728))
o.append(lab(L, 764, "오류가 아니라 '알림이 하나도 없어요'라는 신호예요.", BL, 40, order=2))
o.append(lab(L, 832, "경고를 끄기 전에 pred.sum()으로 알림이 몇 건인지 봐요.", INK, 38, order=2))
W("nothing", o, "늘 '온다'고만 답하는 모델에는 정밀도가 없어요. 알린 예약이 하나도 없으니 알림 가운데 몇 %가 맞았는지 물을 수 없어요. scikit-learn은 0.0을 돌려주고 경고를 남겨요. 계산할 수 없어서 0.0으로 정했고, zero_division으로 바꿀 수 있다는 말이에요. 이 경고가 보이면 기준이 너무 높거나 모델이 한쪽으로만 답하는 거예요. 경고 글은 그대로 두고 알림이 몇 건인지부터 봐요. 경고의 파일 경로 줄은 화면에서 뺐어요. " + SRC)

# ---------- part 4 ----------
EB4 = "4. 기준 옮기기 (threshold)"
o = [sec("proba")] + head(EB4, "predict 대신 확률을 꺼내면 까닭이 보여요")
o.append(progress(4))
o.append(cell("proba", L, 220, 1100, 30, hot={0: BL}, outhot={0: RED, 1: RED}))
o.append(lab(1270, 236, "[:, 1]은 모든 예약의<br>노쇼 확률이에요 (6강).", SUB, 34))
o.append(lab(L, 580, "predict", INK, 44, mono=True, order=1))
o.append(lab(330, 580, "=", GRAY, 44, order=1))
o.append(lab(400, 580, "proba >= 0.5", RED, 44, mono=True, order=1))
o.append(lab(820, 584, "확률 0.5에서 자르기로 미리 정해 둔 지름길", SUB, 36, order=1))
o.append(hair(L, 690, 1728))
o.append(lab(L, 724, "가장 의심스러운 예약도 0.534예요. 0.5를 넘은 것이 두 건뿐이라<br>나머지는 모두 '온다'가 됐어요.", INK, 40, order=2))
o.append(lab(L, 870, "모델이 못 배운 걸까요, 자르는 자리가 안 맞은 걸까요?", BL, 44, order=3))
W("proba", o, "predict가 무엇을 하는지 알면 0명을 찾은 까닭이 보여요. predict는 노쇼 확률이 0.5보다 크면 True라고 답해요. 그런데 이 데이터에서는 노쇼가 100건에 6건뿐이라 확률이 웬만해서는 0.5까지 안 올라가요. 가장 높은 확률이 0.534이고, 0.5를 넘은 예약은 두 건이에요. scikit-learn 문서도 0.5는 정해 둔 값일 뿐이고 할 일에 따라 안 맞을 수 있다고 적어 뒀어요. 모델이 정말 아무것도 못 배웠는지는 다음 장에서 점으로 확인해요. " + SRC, ("move", "기준 옮기기"))

o = [sec("line")] + head(EB4, "선 하나가 두 줄을 네 칸으로 잘라요")
o.append(strips(.5, order=1))
o.append(lab(px(.5) - 150, 200, "기준 0.5", INK, 32, order=1, w=300, align="center"))
for t_, x_, y_, c_l in (("넘김", 640, 300, TN), ("헛알림", px(.5) + 10, 460, FP), ("놓침", 330, 610, FN), ("찾음", px(.5) + 10, 690, TP)):
    o.append(lab(x_, y_, t_, c_l, 32, order=1, over=True))
o.append(lab(1390, 300, "점 하나가<br>예약 한 건이에요.", INK, 34))
o.append(lab(1390, 420, "오른쪽일수록<br>노쇼 확률이 커요.", SUB, 32))
o.append(lab(1390, 580, "노쇼(아랫줄)는<br>오른쪽으로 퍼져 있고<br>온 손님은 0 근처에<br>쌓여 있어요.", FN, 32, order=2))
o.append(hair(L, 850, 1728))
o.append(lab(L, 876, "모델은 노쇼를 꽤 알아보고 있었어요. 0.5가 너무 오른쪽이라 놓친 거예요.", INK, 38, order=3))
o.append(lab(L, 938, "0.5는 정해 둔 값일 뿐이에요. 선을 왼쪽으로 옮겨 봐요.", BL, 38, order=3))
W("line", o, "모델은 노쇼를 알아보고 있었는데 자르는 자리가 안 맞았어요. 앞 장의 proba로 고르기용 500건을 늘어놓은 그림이에요. 윗줄은 실제로 온 손님, 아랫줄은 실제 노쇼예요. 줄과 칸의 자리는 앞에서 본 혼동 행렬과 같아요. 윗줄에서 선 왼쪽은 넘김, 오른쪽은 헛알림이고, 아랫줄에서 선 왼쪽은 놓침, 오른쪽은 찾음이에요. 아랫줄의 점은 오른쪽으로 퍼져 있고 윗줄은 0 근처에 쌓여 있으니 순서는 꽤 잘 맞힌 거예요. 선만 옮기면 찾음이 생겨요. 점의 자리는 모델이 준 실제 확률이에요.")

o = [sec("t01")] + head(EB4, "기준을 0.1로 내리니 노쇼 32명 중 25명을 찾아요")
o.append(cell("t01", L, 200, 900, 26, hot={0: (BL, 1)}, outhot={2: PRE, 3: REC, 4: GRAY}))
v = counts(.1)
o.append(matrix(1040, 200, 280, 190, v, size=76))
o.append(lab(L, 760, "정확도는 93.2%에서 81.4%로 내려갔어요.", GRAY, 40, order=1))
o.append(lab(L, 826, "그런데 이제야 노쇼를 찾기 시작했어요.", TP, 40, order=1))
o.append(lab(L, 900, "대신 온 손님 86명에게도 노쇼라고 알렸어요. 이 값을 치를 만한지는 할 일에 달렸어요.", FP, 34, order=2))
W("t01", o, "바꾼 것은 proba에 견주는 숫자 하나예요. 모델은 다시 학습하지 않았어요. predict 대신 확률을 꺼내 우리가 정한 기준과 견주면 True와 False가 나와요. 0.1로 내리니 찾음이 0에서 25로 늘고, 헛알림도 2에서 86으로 늘었어요. 정확도는 81.4%로 떨어졌어요. 정확도만 보는 사람은 모델이 나빠졌다고 할 거예요. 하지만 노쇼에게 확인 전화를 거는 가게라면 이쪽이 훨씬 쓸모 있어요. 111건에 전화하면 노쇼 32명 가운데 25명에게 닿아요. 이 셀부터 pred에는 새 기준의 답이 들어가요. " + SRC)

o = [sec("lab", "none")] + head(EB4, "눌러 보기: 선을 옮기면 네 칸이 어떻게 바뀔까요?")
o.append('<style>#lab input[type=range]{-webkit-appearance:none;appearance:none;background:transparent;margin:0;cursor:grab;touch-action:none}'
         '#lab input[type=range]::-webkit-slider-runnable-track{height:12px;border-radius:6px;background:#D9D4C7}#lab input[type=range]::-moz-range-track{height:12px;border-radius:6px;background:#D9D4C7}'
         f'#lab input[type=range]::-webkit-slider-thumb{{-webkit-appearance:none;box-sizing:border-box;width:44px;height:44px;margin-top:-16px;border-radius:50%;background:{BL};border:5px solid #FFFFFF;box-shadow:0 4px 14px rgba(29,35,48,.35)}}'
         f'#lab input[type=range]::-moz-range-thumb{{box-sizing:border-box;width:44px;height:44px;border-radius:50%;background:{BL};border:5px solid #FFFFFF;box-shadow:0 4px 14px rgba(29,35,48,.35)}}'
         f'#lab input[type=range]:focus-visible{{outline:4px solid {BL};outline-offset:6px;border-radius:10px}}'
         f'#lab .pl button{{font-family:{MONO};font-size:28px;font-weight:700;height:60px;padding:0 24px;border-radius:14px;border:2px solid #CFCABF;background:#FFFFFF;color:{SUB};cursor:pointer}}#lab .pl button.on{{background:{BL};border-color:{BL};color:#FFFFFF}}#lab .pl button:focus-visible{{outline:4px solid {BL};outline-offset:3px}}</style>')
o.append(strips(.5, lid="lcut"))
rect("밀대", SX - 22, 822, SW + 44, 44)
o.append(f'<input id="lrange" type="range" min="1" max="55" step="1" value="50" aria-label="판단 기준" style="position:absolute;left:{px(.01) - 22:.0f}px;top:822px;width:{px(.55) - px(.01) + 44:.0f}px;height:44px">')
o.append(f'<div id="lbtn" class="pl" style="position:absolute;left:{SX}px;top:900px;display:flex;flex-direction:row;gap:14px">' + "".join(f'<button data-v="{round(v * 100)}"{" class=on" if v == .5 else ""}>{v:g}</button>' for v in (.5, .35, .3, .25, .2, .1, .05, .02)) + '</div>')
o.append(lab(L, 826, "끌기", SUB, 28))
o.append(lab(L, 912, "누르기", SUB, 28))
o.append(p(f"position:absolute;left:{px(.5) - 100:.0f}px;top:200px;width:200px;text-align:center;font-size:32px;font-weight:700;color:{INK}", "기준 0.5", ' id="llab"'))
v = counts(.5)
o.append(matrix(1370, 200, 170, 130, v, size=54, mid="lm", lw=104, rowlab=("실제<br>옴", "실제<br>노쇼"), collab=("온다", "노쇼")))
for i, (t, c, d) in enumerate((("정밀도", PRE, "알림 2건 중 0건"), ("재현율", REC, "노쇼 32건 중 0건"))):
    y = 580 + i * 160
    o.append(lab(1370, y, t, c, 34, over=True))
    o.append(p(f"position:absolute;left:1500px;top:{y - 16}px;width:324px;text-align:right;font-size:72px;font-weight:900;line-height:1.1;color:{c};white-space:nowrap", "0.0%", f' id="l{"pr"[i]}"'))
    o.append(p(f"position:absolute;left:1370px;top:{y + 66}px;width:454px;text-align:right;font-size:28px;font-weight:700;color:{SUB};white-space:nowrap", d, f' id="l{"pr"[i]}n"'))
o.append(lab(1370, 906, "정확도", GRAY, 30, over=True))
o.append(p(f"position:absolute;left:1500px;top:900px;width:324px;text-align:right;font-size:40px;font-weight:900;color:{GRAY};white-space:nowrap", "93.2%", ' id="la"'))
with open(os.path.join(HERE, "lab_threshold.js"), encoding="utf-8") as f:
    o.append('<script type="text/slide-js">\n' + f"const SX = {SX}, SW = {SW}, PMAX = {PMAX}, COL = {json.dumps({k: v[1] for k, v in NAMES.items()})};\n" + f.read() + '</script>')
W("lab", o, "파란 손잡이를 왼쪽으로 끌거나 아래 숫자를 눌러 봐요. 선을 왼쪽으로 옮기면 아랫줄에서 찾음이 늘어 재현율이 올라가요. 동시에 윗줄에서 헛알림이 쏟아져 들어와요. 0.02까지 내리면 노쇼 32명 가운데 30명을 찾지만 온 손님 212명에게도 알려요. 재현율은 선을 왼쪽으로 옮길 때 절대 내려가지 않아요. 정밀도는 그렇지 않아요. 0.25와 0.3을 견줘 봐요. 다른 장으로 갔다가 돌아오면 0.5부터 다시 시작해요. 점의 자리는 우리 모델이 고르기용 500건에 준 실제 확률이고, 여기서 눌러 본 것은 노트북에 영향을 주지 않아요.")

o = [sec("table")] + head(EB4, "기준 여섯 개를 한 표에 놓고 견줘요")
o.append(cell("table", L, 200, 880, 26, out=False))
hd = ["기준", "알림", "찾음", "정밀도", "재현율"]
xs = [0, 130, 260, 400, 590]
X0 = 1050
rect("표", X0, 200, 774, 60 + 6 * 72)
o += [lab(X0 + x, 206, t, SUB if i < 3 else (PRE, REC)[i - 3], 28, over=True) for i, (x, t) in enumerate(zip(xs, hd))]
for i, t in enumerate(NB["table"]["out"][1:]):
    r = t.split()[1:]
    y = 258 + i * 72
    o.append(hair(X0, y, 774))
    for j, (x, v_) in enumerate(zip(xs, r)):
        o.append(lab(X0 + x, y + 14, v_, INK if j < 3 else (PRE, REC)[j - 3], 32, order=1, over=True, at=DELAY(i * 120)))
o.append(hair(X0, 258 + 6 * 72, 774))
o.append(lab(L, 780, "기준을 내리면 재현율이 올라가고, 정밀도는 대체로 내려가요.", INK, 40, order=2))
o.append(lab(L, 850, "둘 다 높은 줄은 없어요. 하나를 얻으면 다른 하나를 내줘요.", INK, 40, order=2))
W("table", o, "눈으로 본 것을 숫자로 남겨요. 반복문이 기준마다 답을 새로 만들고, 알림 수와 두 비율을 딕셔너리로 모아 표를 만들어요. 0.02로 내리면 재현율이 0.938인데 알림 242건 가운데 진짜는 30건뿐이라 정밀도가 0.124예요. 0.2에서는 정밀도가 0.321로 오르지만 노쇼를 절반 남짓만 찾아요. 둘을 함께 올리고 싶으면 기준을 옮기는 것으로는 안 돼요. 손님 정보를 더 모으거나 모델을 바꿔야 해요. " + SRC)

o = [sec("curve")] + head(EB4, "재현율은 한쪽으로만, 정밀도는 오르내리며 움직여요")
gx, gy, gw, gh = 190, 220, 1080, 560
qx = lambda t: gx + (t - .01) / .34 * gw
qy = lambda v_: gy + gh - v_ * gh
rect("그래프", 110, gy, gx + gw - 110, gh + 50)
o.append(svg("".join(f'<path d="M{gx},{qy(k / 4):.0f} H{gx + gw}" stroke="{LINE}" stroke-width="2"/>' for k in range(5))))
for k in range(5):
    o.append(lab(100, qy(k / 4) - 17, f"{k * 25}%", GRAY, 24, w=80, align="right", over=True))
for t_ in (.05, .1, .15, .2, .25, .3, .35):
    o.append(lab(qx(t_) - 40, gy + gh + 10, f"{t_:g}", GRAY, 24, w=80, align="center", over=True))
ln = lambda j, c: '<path d="M' + " L".join(f"{qx(r_[0]):.1f},{qy(r_[j]):.1f}" for r_ in CURVE) + f'" fill="none" stroke="{c}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
o.append(svg(ln(2, REC), 1, "draw"))
o.append(svg(ln(1, PRE), 1, "draw"))
o.append(lab(qx(.02) + 120, qy(.93) - 46, "재현율", REC, 34, order=1, over=True))
o.append(lab(qx(.02) + 30, qy(.1) + 4, "정밀도", PRE, 34, order=1, over=True))
P_ = {r_[0]: r_[1] for r_ in CURVE}
o.append(svg("".join(f'<circle cx="{qx(t_):.1f}" cy="{qy(P_[t_]):.1f}" r="13" fill="{BG}" stroke="{RED}" stroke-width="6"/>' for t_ in (.25, .3)), 2))
o.append(lab(1350, 240, "정밀도가 떨어진 자리", RED, 34, order=2))
for i, t in enumerate(NB["wobble"]["out"][1:3]):
    a_, _, n_, _, f_, _, q_ = t.split()
    o.append(lab(1350, 306 + i * 116, f"기준 {float(a_):g}", INK, 32, order=2))
    o.append(lab(1350, 350 + i * 116, f"알림 {n_}건 중 {f_}건, {q_}", SUB, 32, order=2))
o.append(lab(1350, 560, "빠진 알림 10건 가운데<br>5건이 진짜 노쇼였어요.", INK, 32, order=3))
o.append(lab(1350, 680, "알림이 적을수록<br>몇 건에 크게 흔들려요.", RED, 34, order=3))
o.append(lab(560, gy + gh + 46, "기준 (threshold)", GRAY, 26, w=400, align="center"))
o.append(lab(L, 886, "그래서 정밀도를 볼 때는 알림이 몇 건인지도 같이 봐요.", INK, 40, order=3))
o.append(lab(L, 954, "이 장은 보기만 해요. 그래프를 그리는 셀은 끝난 노트북의 [17]번이에요.", SUB, 28))
W("curve", o, "기준을 올리면 알림이 줄기만 해요. 찾음도 줄기만 하니 재현율은 오르는 법이 없어요. 정밀도는 줄어든 알림 속에 진짜가 얼마나 섞였는지에 따라 오르기도 내리기도 해요. 0.25에서 0.3으로 올리는 사이에 알림 10건이 빠졌는데 그중 5건이 진짜 노쇼였어요. 그래서 34.4%에서 27.3%로 내려갔어요. 오른쪽 끝으로 갈수록 알림이 열두어 건뿐이라 한두 건에 숫자가 출렁여요. 알림 12건으로 잰 41.7%는 믿을 만한 점수가 아니에요. 이 장은 보기만 해요. 같은 그래프를 그리는 셀은 해설에서 받는 끝난 노트북의 [17]번에 있어요. 그래프의 값은 노트북에서 계산한 그대로예요.")

o = [sec("f1")] + head(EB4, "F1은 두 값을 섞은 숫자 하나예요. 결정은 대신 못 해요")
o.append(lab(L, 220, "F1 = 2 × 정밀도 × 재현율 / (정밀도 + 재현율)", INK, 44))
o.append(lab(L, 300, "예약 10건: 2 × 0.6 × 0.75 / (0.6 + 0.75) = 0.667", SUB, 36, order=1))
o.append(lab(L, 356, "한쪽이라도 낮으면 F1도 낮아요. f1_score(정답, 답)로 구해요.", SUB, 36, order=1))
o.append(hair(L, 440, 1728))
o.append(lab(L, 470, "고르기용에서 F1이 가장 높은 기준은 0.2예요 (F1 0.409)", INK, 40, order=2))
vf = counts(.2)
for i, (a_, b_, c) in enumerate(((f"{vf['fn']}명 놓침", "확인 전화를 걸려는 가게에는<br>노쇼를 너무 많이 놓쳐요", FN), (f"{vf['fp']}건 헛알림", "자리를 취소하려는 가게에는<br>온 손님을 너무 많이 돌려보내요", FP))):
    x = L + i * 880
    o.append(lab(x, 556, a_, c, 64, order=2, weight=900))
    o.append(lab(x, 654, b_, INK, 34, order=2))
o.append(hair(L, 780, 1728))
o.append(lab(L, 810, "숫자 하나가 가장 높은 자리가, 내 일에 맞는 자리는 아니에요.", RED, 42, order=3))
o.append(lab(L, 880, "무엇을 볼지는 틀렸을 때 무엇이 더 비싼지로 정해요.", INK, 38, order=3))
o.append(lab(L, 954, "이 장은 보기만 해요. 계산하는 셀은 끝난 노트북의 [19]번이에요.", SUB, 28))
W("f1", o, "F1은 여러 모델을 빠르게 견줄 때 자주 보는 숫자예요. 정밀도와 재현율 가운데 낮은 쪽으로 끌려가서, 하나만 높은 모델이 좋은 점수를 받지 못해요. 하지만 두 값을 똑같이 중요하게 쳐요. 고르기용에서 F1이 가장 높은 기준은 0.2인데 그 자리에서 노쇼 14명을 놓치고 온 손님 38명에게 잘못 알려요. 전화를 걸려는 가게에도, 자리를 취소하려는 가게에도 어중간해요. 그래서 다음 파트에서는 할 일부터 정하고 볼 값을 골라요. 문서나 다른 사람 코드에서 F1을 만나면 정밀도와 재현율을 함께 찾아봐요. 이 장은 보기만 해요. 계산하는 셀은 끝난 노트북의 [19]번에 있어요. " + SRC)

# ---------- part 5 ----------
EB5 = "5. 무엇을 볼지 정하기"
o = [sec("jobs")] + head(EB5, "같은 노쇼 알림도 쓰는 곳에 따라 볼 값이 달라요")
o.append(progress(5))
o.append(lab(430, 214, "확인 전화 걸기", REC, 44, weight=900))
o.append(lab(1160, 214, "자리 취소하고 다른 손님 받기", PRE, 44, weight=900))
dt = [("노쇼를 놓치면", "빈자리로 저녁을 보내요", "빈자리로 저녁을 보내요"),
      ("잘못 알리면", "올 손님과 1분 통화해요", "온 손님이 앉을 자리가 없어요"),
      ("더 비싼 실수", c_("놓침", FN), c_("헛알림", FP)),
      ("그래서 볼 값", c_("재현율", REC), c_("정밀도", PRE))]
o += rows(L, 300, 1728, dt, [(0, 320, f"font-size:32px;font-weight:700;color:{SUB}"), (334, 700, "font-size:36px;font-weight:700"), (1064, 664, "font-size:36px;font-weight:700")], 116, order_of=lambda i: i + 1 if i else None)
o.append(lab(L, 812, "먼저 두 가지를 말로 적어요. 놓치면 무슨 일이 생기나요? 잘못 알리면요?", BL, 40, order=4))
o.append(lab(L, 884, "더 비싼 실수를 줄이는 값을 먼저 정하고, 다른 하나는 견딜 만한지 봐요.", INK, 38, order=4))
W("jobs", o, "모델은 그대로인데 쓰임이 바뀌면 좋은 기준도 바뀌어요. 확인 전화는 잘못 걸어도 1분 통화로 끝나요. 놓치면 그 자리는 비어요. 그러니 놓침을 줄이는 재현율을 봐요. 반대로 알림만 보고 예약을 취소한다면 헛알림 한 건이 곧 문 앞에서 돌아가는 손님이에요. 이때는 정밀도를 봐요. 어느 실수가 비싼지는 모델이 알려 주지 않아요. 가게 사정을 아는 사람이 정해요. 표의 손해는 이야기를 위해 정한 예이고 실제 가게의 조사 결과가 아니에요.", ("choose", "무엇을 볼지 정하기"))

o = [sec("call")] + head(EB5, "전화: 재현율 80%를 지키면서 가장 적게 걸어요")
o.append(cell("pick", L, 200, 1160, 23, hot={5: REC, 6: REC}, outhot={0: REC, 1: REC, 2: PRE}))
o.append(lab(1330, 210, "모두에게 전화", GRAY, 32))
o.append(big(1330, 252, "500통", GRAY, 92))
o.append(lab(1330, 390, "기준 0.09를 넘은 예약만", REC, 32, order=1))
o.append(big(1330, 432, "113통", REC, 120, order=1, count=True))
o.append(lab(1330, 590, "그 안에 노쇼 32명 중<br>26명이 있어요.", TP, 38, order=1))
o.append(hair(L, 830, 1728))
o.append(lab(L, 852, "기준을 올릴수록 전화가 줄어요. 80%를 지키는 기준 가운데 가장 높은 것을 골라요.", INK, 36, order=2))
o.append(lab(L, 914, "정밀도는 23.0%예요. 네 통에 세 통은 온 손님이지만, 전화라서 견딜 만해요.", INK, 36, order=2))
W("call", o, "재현율을 몇 %까지 지킬지는 사람이 정해요. 이 가게는 노쇼 열에 여덟은 미리 알고 싶다고 정했어요. pick 함수는 0.01부터 0.5까지 기준을 하나씩 올려 보면서 재현율이 0.8 이상이면 그 기준을 기억해요. 끝까지 돌면 조건을 지키는 가장 높은 기준이 남아요. 고르기용에서는 0.09예요. 500통 걸 일을 113통으로 줄였고 노쇼 32명 가운데 26명이 그 안에 있어요. 정밀도 23%는 낮아 보이지만 헛알림의 값이 전화 한 통이니 견딜 만해요. best와 pick은 6파트에서 다시 써요. " + SRC)

o = [sec("cancel")] + head(EB5, "자리 취소: 맡길 만한 기준이 없으면 맡기지 않아요")
o.append(cell("cancel", L, 220, 1240, 23, outhot={3: RED}))
o.append(lab(1400, 220, "바라는 것", SUB, 32))
o.append(big(1400, 262, "90%", PRE, 110))
o.append(lab(1400, 396, "열 번 취소하면<br>아홉은 맞아야 해요.", SUB, 30))
o.append(lab(1400, 520, "가장 높은 값", SUB, 32, order=1))
o.append(big(1400, 562, "50%", RED, 110, order=1))
o.append(lab(L, 700, "그것도 4건 중 2건이에요. 어떤 기준을 골라도 90%에 못 미쳐요.", INK, 38, order=1))
o.append(hair(L, 800, 1728))
o.append(lab(L, 836, "이 모델로는 자리를 취소하지 않아요. 전화로 확인한 뒤 사람이 정해요.", RED, 42, order=2))
o.append(lab(L, 908, "기준을 옮겨서 안 되면 정보를 더 모으거나 쓰임을 바꿔요.", INK, 36, order=2))
W("cancel", o, "'이 일에는 못 쓴다'도 채점의 결과예요. 손님의 자리를 취소하려면 적어도 열에 아홉은 맞아야 한다고 정했어요. 0.01부터 0.5까지 모든 기준을 봤는데 정밀도가 가장 높은 곳이 50%였고, 그것도 알림 4건 가운데 2건이에요. 화면에는 다섯 기준만 찍었어요. 이럴 때 기준을 이리저리 옮기며 90%가 나오는 자리를 찾으려고 하면 안 돼요. 알림이 한두 건인 자리에서 우연히 100%가 나올 수는 있지만 다음 달에도 그럴 거라는 뜻은 아니에요. 손님 정보를 더 모아 모델을 고치거나, 이 모델은 전화 걸 순서를 정하는 데만 써요. " + SRC)

o = [sec("others")] + head(EB5, "다른 일에서는 무엇을 볼까요? 실수의 값부터 적어요")
o += [lab(L, 210, "하려는 일", GRAY, 28), lab(630, 210, "놓치면", GRAY, 28), lab(1070, 210, "잘못 알리면", GRAY, 28), lab(1570, 210, "먼저 볼 값", GRAY, 28)]
dt = [("스팸 메일을 바로 지우기", "스팸이 한 통 보여요", "중요한 메일이 사라져요", ("정밀도", PRE)),
      ("병이 의심되면 다시 검사하기", "치료가 늦어져요", "검사를 한 번 더 받아요", ("재현율", REC)),
      ("불량품을 골라 사람이 확인하기", "불량이 손님에게 가요", "한 번 더 들여다봐요", ("재현율", REC)),
      ("RAG에서 매뉴얼 조각 찾기", "답할 근거가 빠져요", "읽을 글이 늘어나요", ("재현율", REC))]
o += rows(L, 260, 1728, [r_[:3] for r_ in dt], [(0, 520, "font-size:34px;font-weight:700"), (534, 430, f"font-size:32px;color:{SUB}"), (974, 480, f"font-size:32px;color:{SUB}")], 122)
for i, r_ in enumerate(dt):
    o.append(lab(1570, 260 + i * 122 + 34, r_[3][0], r_[3][1], 40, order=1, weight=900, over=True, at=DELAY(i * 150)))
o.append(lab(L, 800, "잘못 알려도 다시 확인하면 되는 일은 재현율, 되돌리기 어려운 일은 정밀도를 먼저 봐요.", INK, 36, order=2))
o.append(lab(L, 864, "한쪽만 끝까지 올리지는 않아요. 모두 알리면 재현율은 언제나 100%예요.", RED, 36, order=2))
W("others", o, "마지막 칸이 나오기 전에 먼저 답해 봐요. 같은 스팸 모델이라도 바로 지우는 데 쓰면 정밀도, 스팸 폴더로 옮겨만 두는 데 쓰면 이야기가 달라져요. 병 검사와 불량품은 놓친 값이 커서 재현율을 먼저 봐요. RAG에서 매뉴얼 조각을 찾을 때도 필요한 조각을 빠뜨리면 답할 수가 없어서 재현율부터 재요. RAG 7강과 AX의 벡터 RAG 강의에서 같은 낱말을 다시 만나요. 그렇다고 하나만 보면 안 돼요. 500건 모두에 노쇼라고 알리면 재현율은 100%지만 아무 일도 안 한 거예요.")

# ---------- part 6 ----------
EB6 = "6. 고르기용으로 고르고, 채점은 한 번만"
o = [sec("luck")] + head(EB6, "기준을 고른 자리에서 다시 재면 운까지 점수가 돼요")
o.append(progress(6))
o.append(lab(L, 216, "기준 후보 50개", INK, 38))
o.append(lab(L, 272, "0.01, 0.02, ... 0.5", SUB, 30))
rect("후보", L, 350, 490, 240)
o.append(svg("".join(f'<rect x="{L + (i % 10) * 50}" y="{350 + (i // 10) * 50}" width="40" height="40" rx="8" fill="{VAL if i == 8 else "#DDD8CC"}"/>' for i in range(50))))
o.append(arr(640, 470, 750, 470, VAL, 1))
rect("같은", 780, 330, 470, 260)
o.append(f'<div{bi("fade", 1)} style="position:absolute;left:780px;top:330px;width:470px;height:260px;border-radius:18px;background:{tint(VAL, .12)};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">'
         + p(f"font-size:40px;font-weight:900;color:{VAL}", "같은 500건에 대 보기") + p(f"font-size:30px;line-height:1.4;color:{INK};text-align:center", "그중 가장 잘 맞은<br>기준 하나가 뽑혀요") + '</div>')
o.append(arr(1270, 470, 1380, 470, VAL, 2))
o.append(lab(1410, 370, "뽑힌 점수에는", INK, 36, order=2))
o.append(lab(1410, 430, "실력", BL, 52, order=2, weight=900))
o.append(lab(1410, 508, "+ 이 500건에서의 운", RED, 38, order=2))
o.append(hair(L, 690, 1728))
o.append(lab(L, 726, "운은 다음 달 예약까지 따라가지 않아요. 그래서 점수가 조금 부풀려져요.", INK, 40, order=3))
o.append(lab(L, 800, "채점용을 보고 기준을 고르면, 채점용 점수에도 운이 섞여요.", TEST, 40, order=3))
o.append(lab(L, 874, "얼마나 부풀려질까요? 추측하지 않고 200번 돌려서 재 봐요.", INK, 38, order=3))
W("luck", o, "4강에서 채점용은 처음 보는 데이터여야 한다고 했어요. 학습에 안 썼으니 괜찮다고 생각하기 쉽지만, 보고 고르는 데 쓴 순간 처음 보는 데이터가 아니에요. 기준 50개를 같은 500건에 대 보고 가장 잘 맞은 것을 고르면, 정말 좋은 기준이라서 뽑혔는지 이 500건과 우연히 잘 맞아서 뽑혔는지 구별할 수 없어요. 둘이 섞인 점수가 나와요. scikit-learn 문서도 채점용을 보면서 설정을 고르면 채점용의 정보가 새어 들어간다고 적어 뒀어요. 얼마나 부풀려지는지 직접 재 봐요.", ("split3", "고르고 채점하기"))

o = [sec("repeat")] + head(EB6, "고른 500건과 처음 보는 500건에서 똑같이 재요")
for i, (t, c) in enumerate((("X_1로 학습하고", FIT), ("X_2에서 기준을 고르고", VAL), ("X_3은 처음 보는 예약", PINK))):
    x = L + i * 580
    rect(t, x, 200, 560, 84)
    o.append(p(f"position:absolute;left:{x}px;top:200px;width:560px;height:84px;border-radius:14px;background:{c};color:#FFFFFF;font-size:36px;font-weight:900;line-height:84px;text-align:center", t))
o.append(cell("repeat", L, 312, 1728, 22, hot={1: BL, 10: (VAL, 1), 11: (VAL, 2), 12: (PINK, 3)}))
yl = lambda i: 312 + 14 + i * lh(22) - 4
o.append(lab(1080, yl(10), "X_2에서 고르고", VAL, 26, order=1, over=True))
o.append(lab(1080, yl(11), "같은 X_2에서 다시 재고", VAL, 26, order=2, over=True))
o.append(lab(1080, yl(12), "처음 보는 X_3에서도 재요", PINK, 26, order=3, over=True))
o.append(lab(1000, 868, "덮어 둔 채점용은 여기서도 안 써요.<br>남은 1,500건만 나눠요.", INK, 32, order=4))
o.append(lab(1000, 964, "10초쯤 걸려요.", SUB, 28, order=4))
W("repeat", o, "고른 자리의 점수와 처음 보는 자리의 점수를 견주는 실험이에요. 덮어 둔 채점용은 이 실험에도 쓰지 않아요. 남은 1,500건을 500건씩 셋으로 나눠서 X_1로 학습하고, X_2에서 앞 파트의 pick으로 기준을 골라요. 그 기준으로 X_2의 재현율과 X_3의 재현율을 각각 재요. 둘이 비슷하면 고른 자리에서 재도 괜찮은 거고, X_2가 더 높으면 부풀려진 거예요. random_state를 0부터 199까지 바꾸면 나누는 방법이 200가지가 돼요. 한 번이면 우연일 수 있어서 200번 돌린 평균을 봐요. pick은 확인 전화 장에서 만든 함수예요. 컴퓨터에 따라 몇 초에서 수십 초 걸려요. " + SRC)

o = [sec("inflate")] + head(EB6, "고른 자리의 점수가 평균 2.9%p, 7.0%p 더 높았어요")
R1 = [float(t.split()[-1]) for t in NB["repeat"]["out"][:2]]
R2 = [float(t.split()[-1]) for t in NB["repeat-p"]["out"][:2]]
bx, bw = 560, 960
for i, (t, d, (a_, b_)) in enumerate((("재현율", "80% 이상 중<br>가장 높은 기준", R1), ("정밀도", "알림 10건 이상 중<br>정밀도가 가장 높은 기준", R2))):
    y = 214 + i * 290
    if i:
        o.append(hair(L, y - 12, 1728))
    o.append(lab(L, y + 30, t, (REC, PRE)[i], 48, weight=900))
    o.append(lab(L, y + 100, d, SUB, 28))
    for j, (n_, v_, c) in enumerate((("고른 자리", a_, VAL), ("처음 보는 예약", b_, PINK))):
        yy = y + 24 + j * 106
        rect(f"막{i}{j}", bx, yy, bw, 84)
        o.append(f'<div{WIPE(i + 1)}{DELAY(j * 250)} style="position:absolute;left:{bx}px;top:{yy}px;width:{bw * v_:.0f}px;height:84px;border-radius:12px;background:{c}"></div>')
        o.append(lab(bx + 24, yy + 22, n_, "#FFFFFF", 30, over=True, order=i + 1))
        o.append(lab(1550, yy + 12, f"{v_ * 100:.1f}%", c, 46, order=i + 1, weight=900))
o.append(hair(L, 780, 1728))
o.append(lab(L, 802, f"80%를 지킨 기준을 골랐는데, 처음 보는 예약에서는 평균 {R1[1] * 100:.1f}%예요.", INK, 36, order=3))
o.append(lab(L, 860, "정밀도 쪽이 더 부풀려졌어요. 알림 20여 건으로 잰 점수라 운이 크게 섞여요.", INK, 32, order=3))
o.append(lab(L, 912, "5,000건을 보고 고르면 재현율 차이는 0.2%p로 줄어요. 정밀도 차이는 6.2%p가 남아요.", SUB, 30, order=3))
o.append(lab(L, 964, "정밀도와 5,000건은 보기만 해요. 정밀도 셀은 끝난 노트북의 [25]번, [26]번이에요.", SUB, 28))
W("inflate", o, "200번 돌린 평균이에요. 재현율이 80% 이상인 기준을 골랐으니 고른 자리의 평균은 82.3%예요. 그 기준을 처음 보는 예약에 대면 79.4%로, 약속한 80%에 조금 못 미쳐요. 고르는 규칙을 '알림이 10건 이상인 기준 가운데 정밀도가 가장 높은 것'으로 바꾸면 차이가 41.8%와 34.8%로 벌어져요. 적은 알림으로 잰 점수일수록 운이 크게 섞이기 때문이에요. 새로 만든 예약으로도 확인했어요. 500건을 보고 고르면 재현율이 3.6%포인트, 5,000건을 보고 고르면 0.2%포인트 부풀려졌어요. 데이터가 많으면 재현율 차이는 거의 사라져요. 정밀도 쪽은 5,000건에서도 6.2%포인트가 남았어요. 알림이 수십 건뿐인 기준이 여전히 자주 뽑히거든요. 재 보기 전에는 얼마나 부풀려졌는지 모르니 나눠 두는 거예요. 앞 장의 셀이 찍는 것은 재현율 두 줄이에요. 정밀도로 바꾼 셀은 해설에서 받는 끝난 노트북의 맨 아래에 있고, 새로 만든 예약의 결과는 tools/inflate.py를 돌려 얻었어요.")

o = [sec("seeds")] + head(EB6, "한 번만 재면 거꾸로 나오기도 해요")
o.append(cell("seeds", L, 196, 1728, 24, out=False))
o += [lab(L + 170, 318, "고른 500건", VAL, 28), lab(L + 420, 318, "처음 보는 500건", PINK, 28)]
rect("다섯", L, 362, 700, 5 * 62)
for i, t in enumerate(NB["seeds"]["out"][1:6]):
    s_, a_, b_ = t.split()
    y = 362 + i * 62
    up = float(b_) > float(a_)
    o.append(hair(L, y, 720))
    o += [lab(L, y + 10, s_, GRAY, 30, over=True, mono=True), lab(L + 190, y + 9, a_, INK, 32, over=True), lab(L + 440, y + 9, b_, RED if up else INK, 32, over=True)]
    if up:
        o.append(lab(L + 580, y + 11, "더 높음", RED, 28, over=True, order=1))
o.append(hair(L, 362 + 5 * 62, 720))
n_up = int(NB["seeds"]["out"][-1].split()[-1])
o.append(lab(L, 690, NB["seeds"]["out"][-1], INK, 32))
hx, hw, base = 940, 860, 690
bins = {}
for d in DIFF:
    bins.setdefault(round(d / .03125), []).append(d)      # 노쇼가 32명쯤이라 한 명이 3%p쯤
lo, hi = min(bins), max(bins)
stp = hw / (hi - lo + 1)
g = ""
for b, ds in bins.items():
    for i in range(len(ds)):
        g += f'<circle cx="{hx + (b - lo + .5) * stp + ((i % 3) - 1) * 13:.1f}" cy="{base - 10 - (i // 3) * 13}" r="5.6" fill="{VAL if b > 0 else PINK if b < 0 else GRAY}"/>'
rect("분포", hx, 370, hw, base - 360)
o.append(svg(g, 2))
z_ = hx + (0 - lo + .5) * stp
o.append(svg(f'<path d="M{hx},{base} H{hx + hw}" stroke="{INK}" stroke-width="2.5"/>', 2))
o.append(lab(hx, 318, "200번의 차이 (점 하나가 한 번)", SUB, 28, order=2))
o.append(lab(hx, base + 54, "처음 보는 쪽이 높음", PINK, 28, order=2))
o.append(lab(hx + hw - 250, base + 54, "고른 쪽이 높음", VAL, 28, order=2, w=250, align="right"))
o.append(lab(z_ - 70, base + 14, "거의 같음", INK, 28, order=2, w=140, align="center"))
o.append(hair(L, 796, 1728))
o.append(lab(L, 816, "다섯 번 가운데 세 번은 처음 보는 쪽이 오히려 더 높았어요.", INK, 36, order=2))
o.append(lab(L, 874, "'나는 골라서 재 봤는데 괜찮던데요'는 증거가 안 돼요.", RED, 40, order=3))
o.append(lab(L, 938, "반대로 한 번 부풀려진 것을 보고 늘 그만큼이라고 말해도 안 돼요.", INK, 34, order=3))
W("seeds", o, "씨앗 값 하나로 결론을 내리면 무엇이든 말할 수 있어요. 처음 다섯 번을 보면 세 번은 처음 보는 쪽이 오히려 더 높아요. 200번 가운데 고른 쪽이 더 높았던 것도 110번뿐이에요. 노쇼가 32명쯤이라 한 명만 더 찾아도 3%포인트가 움직여요. 오른쪽 그림은 200번의 차이를 점으로 쌓은 거예요. 가운데 회색은 한 명 차이도 안 나는 것들이에요. 양쪽으로 넓게 퍼져 있지만 고른 쪽으로 조금 치우쳐 있어요. 그 치우친 만큼이 앞 장의 2.9%포인트예요. 여러 번 돌려야 우연과 진짜 차이를 나눌 수 있어요. 점 그림은 result의 두 열을 뺀 값으로 그렸고, 노트북에는 표와 횟수만 나와요. " + SRC)

o = [sec("three")] + head(EB6, "그래서 셋으로 나누고, 하는 일을 섞지 않아요")
dt = [(c_("학습용", FIT), "모델이 배워요", m("X_fit", INK, 32), "몇 번이든"),
      (c_("고르기용", VAL), "기준, K, 쓸 열을 골라요", m("X_val", INK, 32), "몇 번이든"),
      (c_("채점용", TEST), "남에게 말할 점수를 재요", m("X_test", INK, 32), c_("딱 한 번", TEST))]
o += [lab(490, 214, "하는 일", GRAY, 28), lab(1090, 214, "오늘의 이름", GRAY, 28), lab(1480, 214, "봐도 되는 횟수", GRAY, 28)]
o += rows(L, 262, 1728, dt, [(0, 380, "font-size:46px;font-weight:900"), (394, 580, "font-size:36px;font-weight:700"), (994, 370, ""), (1384, 344, "font-size:36px;font-weight:700")], 132, order_of=lambda i: i + 1)
o.append(lab(L, 710, "채점용을 보고 하나라도 고쳤다면, 그건 이제 고르기용이에요.", RED, 44, order=4))
o.append(lab(L, 790, "다시 채점하려면 아직 아무도 안 본 데이터를 새로 떼어야 해요.", INK, 38, order=4))
o.append(lab(L, 870, "데이터가 적어서 셋으로 나누기 아까우면 교차 검증을 써요. 오늘은 이름만 알아 둬요.", SUB, 32, order=4))
W("three", o, "이름보다 하는 일로 기억해요. 학습용은 fit에 넣고, 고르기용은 보면서 고치고, 채점용은 다 정한 다음에 한 번 봐요. 5강에서 K를 고를 때도, 중고차 프로젝트에서 열을 고를 때도 같은 규칙이었어요. 채점용 점수가 마음에 안 들어서 기준을 바꾸면 그 순간 채점용은 고르기용이 돼요. 그러면 새로 떼어 둔 데이터가 있어야 다시 채점할 수 있어요. 데이터가 적을 때는 나누는 자리를 바꿔 가며 여러 번 재는 교차 검증을 쓰는데, 이 강의에서는 다루지 않아요. 그때도 마지막 채점용은 따로 둬요.")

o = [sec("final")] + head(EB6, "이제 덮어 둔 채점용을 한 번만 열어요")
o.append(cell("final", L, 200, 1130, 27, outhot={3: TEST}))
o.append(lab(1300, 214, "고르기용에서 고를 때", VAL, 32))
o.append(big(1300, 256, "81.2%", VAL, 100))
o.append(lab(1300, 420, "채점용 재현율", TEST, 32, order=1))
o.append(big(1300, 462, "78.1%", TEST, 150, order=1, lid="fin"))
o.append(lab(1300, 640, "노쇼 32명 중 25명", SUB, 32, order=1))
o.append(lab(L, 780, "80%에 못 미쳤다고 기준을 0.08로 바꾸지 않아요.", RED, 42, order=2))
o.append(lab(L, 850, "가게에는 78.1%라고 말해요. 108통을 걸면 노쇼 열에 여덟쯤에게 닿아요.", INK, 38, order=2))
o.append(lab(L, 920, "꼭 80%를 넘어야 하면 처음부터 고르기용에서 85%처럼 여유를 두고 골라요.", SUB, 34, order=2))
W("final", o, "0.09는 고르기용에서 정했고, 채점용은 처음 열어요. X_test도 학습용으로 만든 scaler로 transform만 해요. 재현율이 78.1%로 고르기용의 81.2%보다 조금 낮아요. 앞에서 본 대로 흔한 일이에요. 여기서 기준을 0.08이나 0.07로 내려서 80%를 맞추고 싶어지는데, 그러면 채점용이 고르기용이 되고 남에게 말할 점수가 없어져요. 그대로 78.1%를 보고해요. 100번에 80번을 꼭 지켜야 하는 일이라면 고를 때부터 목표를 높게 잡아요. best가 0.09가 아니면 확인 전화 장의 셀을 다시 실행하고 와요. " + SRC)

# ---------- wrap up ----------
EB7 = "정리"
o = [sec("trouble")] + head(EB7, "막히면 보이는 것을 왼쪽에서 찾아요", RED)
tr = [("정확도는 높은데 쓸모가 없어요", "찾는 쪽이 드물어요", "늘 많은 쪽 모델과 견줘요"),
      ("UndefinedMetricWarning", "알린 예약이 0건이에요", "pred.sum()을 보고 기준을 내려요"),
      ("pos_label=1 is not a valid label", "정답이 글자예요", 'pos_label="노쇼"를 적어요'),
      ("정밀도와 재현율이 뒤바뀌었어요", "정답과 답의 순서가 반대예요", "정답을 먼저 넣어요"),
      ("모두 노쇼라고 나와요", "0번 칸은 온다의 확률이에요", "predict_proba(...)[:, 1]을 써요"),
      ("채점용 점수가 더 낮아요", "고른 자리에는 운이 섞여요", "그대로 적고 다시 안 골라요")]
o += [lab(L, 212, "보이는 것", GRAY, 26), lab(L + 690, 212, "까닭", GRAY, 26), lab(L + 1170, 212, "할 일", GRAY, 26)]
dt = [[(f'<span style="font-size:32px;font-weight:700;color:{INK}">{e(q_)}</span>' if ord(q_[0]) > 0x1100 else m(q_, RED, 28)), e(a_), e(c__)] for q_, a_, c__ in tr]
o += rows(L, 260, 1728, dt, [(0, 680, ""), (690, 470, f"font-size:30px;color:{SUB}"), (1170, 558, f"font-size:30px;font-weight:700;color:{INK}")], 112, order_of=lambda i: 1, at_of=lambda i: DELAY(i * 100), kind="rise")
W("trouble", o, "오류 글이 나오는 것은 셋째 줄 하나뿐이에요. 채점에서 생기는 실수는 대개 조용해요. 첫 줄은 오늘의 출발점이에요. 다섯째 줄은 0번 칸을 꺼냈을 때예요. classes_ 순서가 False, True라서 노쇼 확률은 1번 칸이에요. 0번 칸을 0.1과 견주면 500건이 모두 노쇼라고 나와요. 마지막 줄은 고장이 아니에요. 고른 자리의 점수가 조금 높은 것이 보통이에요.", ("trouble", "정리"))

o = [sec("cheatsheet")]
o.append(f'<h2 style="position:absolute;left:{L}px;top:72px;font-size:60px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>')
o.append(matrix(L, 180, 200, 120, {"tp": "TP", "fn": "FN", "fp": "FP", "tn": "TN"}, size=48, lw=160))
o.append(lab(L, 530, "정밀도 = 찾음 / (찾음 + 헛알림)", PRE, 32))
o.append(lab(L, 582, "재현율 = 찾음 / (찾음 + 놓침)", REC, 32))
code_ = [('DummyClassifier(strategy="most_frequent")', "견줄 바닥 재기"), ("confusion_matrix(y_val, pred)", "줄이 실제, 칸이 답"), ("precision_score(y_val, pred)", "정답을 먼저"), ("recall_score(y_val, pred)", "찾는 쪽은 True"), ("model.predict_proba(X_val_scaled)[:, 1] >= t", "기준은 내가 정하기")]
rect("코드", 800, 180, 1024, 5 * 92)
for i, (a_, b_) in enumerate(code_):
    o.append(hair(800, 180 + i * 92, 1024))
    o.append(lab(800, 180 + i * 92 + 26, e(a_), INK, 26, mono=True, over=True))
    o.append(lab(1544, 180 + i * 92 + 25, b_, SUB, 28, over=True))
o.append(hair(L, 690, 1728))
for i, (a_, b_, c) in enumerate((("놓치면 비싼 일", "재현율을 정해 두고 헛알림을 줄여요", REC), ("잘못 알리면 비싼 일", "정밀도를 정해 두고 놓침을 줄여요", PRE), ("고르기는 X_val", "기준도 K도 여기서 골라요", VAL), ("채점은 X_test 한 번", "보고 나면 아무것도 안 고쳐요", TEST))):
    y = 716 + (i % 2) * 124
    x = L + (i // 2) * 880
    o.append(lab(x, y, a_, c, 38))
    o.append(lab(x, y + 56, b_, INK, 30))
W("cheatsheet", o, "정확도 하나 대신 네 칸을 먼저 봐요. 새 분류 모델을 만들면 늘 많은 쪽 모델과 견주고, 네 칸을 세고, 할 일에 맞는 값을 정하고, 고르기용에서 기준을 고르고, 채점용을 한 번 열어요. 이 순서는 로지스틱 회귀가 아니어도 똑같아요. 확률이나 점수를 내놓는 모델이면 어디에나 쓸 수 있어요.")

# ---------- toc (page numbers from ORDER) ----------
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
parts = [("정확도의 함정", "93.2%인데 노쇼를 한 명도 못 찾은 모델, 늘 '온다'고만 답하는 모델", "split", "flow"),
         ("네 칸으로 세기 (혼동 행렬)", "예약 10건을 손으로 세고 confusion_matrix의 축 읽기", "ten", "cm500"),
         ("정밀도와 재현율", "손으로 계산하고 scikit-learn과 맞추기, 순서와 찾는 쪽", "two", "nothing"),
         ("기준 옮기기 (threshold)", "0.5 대신 내가 정한 자리에서 자르기, 직접 움직여 보기, F1", "proba", "f1"),
         ("무엇을 볼지 정하기", "놓치면 비싼 일과 잘못 알리면 비싼 일", "jobs", "others"),
         ("고르기용으로 고르고, 채점은 한 번만", "200번 돌려 부풀려진 만큼 재기, 마지막 채점", "luck", "final")]
t = [f'<section id="toc" data-transition="fade" style="background:{BG};color:{INK};font-family:{SANS};word-break:keep-all;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:{L}px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (h_, s_, a, b) in enumerate(parts, 1):
    y = 186 + (i - 1) * 122
    t.append(hair(L, y, 1728))
    t.append(lab(L, y + 16, str(i), BL, 62, weight=900))
    t.append(lab(L + 130, y + 16, h_, INK, 36))
    t.append(lab(L + 130, y + 68, e(s_), SUB, 28))
    t.append(lab(L + 1428, y + 38, f"{page[a]}~{page[b]}쪽", GRAY, 32, w=300, align="right"))
t.append(hair(L, 186 + 6 * 122, 1728))
t.append(lab(L, 944, f"{page['ready']}쪽에서 표와 노트북을 준비해요. {page['trouble']}쪽은 막힐 때 보는 표, {page['cheatsheet']}쪽은 한 장 요약이에요.", INK, 32))
RECTS.clear()
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + f"\n<aside>{e('점수가 높은데 쓸모없는 모델을 먼저 만들고, 하나씩 고쳐 가요. 1파트에서 정확도가 속이는 장면을 보고, 2파트와 3파트에서 네 칸과 두 비율을 손으로 구해요. 4파트에서 기준을 옮기면 두 비율이 엇갈리는 것을 보고, 5파트에서 할 일에 맞는 기준을 정해요. 6파트는 그 기준을 어떤 데이터로 골라야 점수를 믿을 수 있는지예요. 시간이 모자라면 F1과 다른 일의 예, 씨앗 값 장은 집에서 봐도 돼요.')}</aside>\n</section>\n")

deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T09:00:00Z"}, "lists": "css", "title": "분류 모델 채점하기", "order": ORDER,
        "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
