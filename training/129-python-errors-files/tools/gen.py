"""Generates every slide of deck 104 (파이썬 보충: 예외 처리, 파일, 타입 힌트) and slides/deck.json.

Story: a small order program in ~/shop-orders hits three walls. Orders kept in a list vanish when the program
ends, one bad quantity stops every order after it, and a function cannot say it wants numbers. Part 2 fixes the
stop with try/except/finally/raise, parts 3 and 4 keep the orders in a text file and then a JSON file, and part 5
labels the functions with type hints. Part 6 shows the real error messages and ends with store.py + main.py
(add orders that survive) and summary.py (count by product, a broken file caught). The FastAPI chapters reuse all three.
Every file and output comes from tools/scenes.py run by tools/demo.sh (uv 0.14.0, Python 3.15.3, tools/out.json).

Layout rules (Stageshow skill and tools/DESIGN.md): one focal object per slide (the file at 26-30px, the terminal
beside it), labels beside the code line, said once, no empty bands, values that move. Highlights
(tools/HIGHLIGHT.md): SLAM and shine on the cover, nested box reveal (try/except blocks), run band, line spotlight,
pen box, ring and underline, terminal row tints, fly, code morph, STAGGER, DIM steps, WIPE arrows with DELAY labels,
COUNT, one zoom, one shake, pulse. No typing effect.
Usage: python3 tools/gen.py slides
"""
import json, os, sys

sys.argv += [] if len(sys.argv) > 1 else ["slides"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_base import *  # noqa: F401,F403,E402
import gen_base as GB  # noqa: E402
from scenes import (W_LOST, W_CRASH, W_TYPE, T_MIN, T_FLOW, T_KIND, T_MANY, T_FINALLY, T_RAISE, F_WRITE, F_APPEND,  # noqa: E402
                    F_W2, F_READ, F_LINES_RAW, F_LINES, F_NOTFOUND, J_WHY, J_DUMP, J_LOAD, J_DUMPS, J_CYCLE, H_MIN, H_TYPES,
                    H_NONE, H_CLASS, E_OVER, E_NOTW, E_CLOSED, E_INT, E_JSON_LOAD, E_BROAD, E_NARROW, STORE, X_MAIN, X_SUM, ORD_TXT)

HERE = os.path.dirname(os.path.abspath(__file__))
OUTS = json.load(open(os.path.join(HERE, "out.json"), encoding="utf-8"))
REAL = " 출력은 tools/demo.sh로 uv 0.14.0과 Python 3.15.3에서 실제로 실행한 결과예요."

TRY, EXC, FIN, RAI = "#2459C9", "#B26A00", "#5A3BB8", "#A33131"
FILE_C, FILE_BG = "#0F7C86", "#E2F2F3"
JS_C, JS_BG = "#A0620A", "#F7EEDD"
HINT, HINT_BG = "#A23B72", "#F6E7EF"
P1C = "#1E5FA8"
EB1, EB2, EB3, EB4, EB5, EB6 = "1. 왜 필요한가", "2. try와 except", "3. 파일 읽고 쓰기", "4. JSON 파일", "5. 타입 힌트", "6. 오류와 실제 상황"


def runs(scene):
    return OUTS[scene]["runs"]


def fil(scene, name):
    return OUTS[scene]["files"][name]


def short_tb(lines):
    """Folds the frames inside Python's own json module into one gray line (they are not the student's code)."""
    o, skip = [], False
    for l in lines:
        if l.startswith('  File "/root/') or l.startswith('  File "<frozen'):
            if not skip:
                o.append("  ⋮ (json 모듈 안쪽 줄은 줄였어요)")
            skip = True
            continue
        if skip and l.startswith("    "):
            continue
        skip = False
        o.append(l)
    return o


def TM(tid, scene, x, y, w, fs=24, which=None, h=None, attrs="", extra=None):
    """A terminal with the scene's runs. Returns html, geometry and idx(k, j): the row of output line j of run k."""
    rs = [runs(scene)[k] for k in (which or range(len(runs(scene))))] + (extra or [])
    items = [(r["cmd"], short_tb(r["out"])) for r in rs]
    starts, n = [], 0
    for c, o in items:
        starts.append(n)
        n += 1 + len(o)
    fs = fit(tid, [("$ " + c) for c, _ in items] + [l for _, o in items for l in o], w - 56, fs)
    t, g = term(tid, items, x, y, w, fs=fs, h=h, attrs=attrs)
    return t, g, (lambda k, j: starts[k] + 1 + j)


def fit(tid, lines, room, fs):
    """Largest font size up to fs that keeps every line inside room px. Warns when that gets small."""
    u = max([etw(l, 1) for l in lines] + [1])
    f = min(fs, int(room / u))
    if f < 21:
        print(f"SMALL {tid}: {f}px (wanted {fs})", file=sys.stderr)
    return f


def ED(eid, name, text, x, y, w, fs=28, attrs="", color=TRY, **kw):
    ls = L(text) if isinstance(text, str) else text
    fs = fit(eid, ls, w - (60 if kw.get("nums") is False else 130), fs)
    return editor(eid, name, ls, x, y, w, fs=fs, attrs=attrs, color=color, **kw)


def trow(order, g, i, n=1, color=GR, anim="fade"):
    return tint(order, g, i, n, color, dark=True, anim=anim)


def why(text, order=None):
    a = at(order) if order else ""
    return (f'<div{a} style="position:absolute;left:96px;bottom:52px;max-width:1420px;box-sizing:border-box;display:flex;align-items:baseline;gap:22px;background:#FFFFFF;border-radius:14px;border-left:8px solid {OR};padding:18px 30px;box-shadow:0 10px 24px rgba(29,35,48,0.08)">'
            + p(f"font-size:24px;font-weight:700;color:{OR};white-space:nowrap;flex:none;margin:0", "왜 이렇게 쓰나요?")
            + p(f"font-size:26px;line-height:1.4;color:{INK};word-break:keep-all;margin:0", e(text)) + "</div>")


WHY_TOP = 940   # keep everything above this line on slides with a why box


def label(x, y, text, color, order=None, size=28, anim="fade", w=None, extra=""):
    ws = f"width:{w}px;white-space:pre-line;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}font-size:{size}px;font-weight:700;line-height:1.35;color:{color}", e(text), at(order, anim) + extra)


def card(x, y, w, h, color, bg, inner, attrs="", r=22, bw=3, pad="20px 26px", extra=""):
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;background:{bg};border:{bw}px solid {color};border-radius:{r}px;padding:{pad};display:flex;flex-direction:column;gap:10px;{extra}">'
            + inner + '</div>')


def mono(s, size=28, color=INK, weight=700, extra=""):
    return p(f"font-family:{MONO};font-size:{size}px;font-weight:{weight};line-height:1.4;white-space:pre;color:{color};{extra}", e(s))


def txt(s, size=28, color=INK, weight=500, extra=""):
    return p(f"font-size:{size}px;font-weight:{weight};line-height:1.4;color:{color};{extra}", e(s))


def chunk(g, i, pre, s, color, order, bg=None, anim="mark"):
    """Paints the text s at line i of an editor or terminal, starting after the characters pre (MARK)."""
    b = f"background:{bg};border-radius:6px;" if bg else ""
    return p(f"position:absolute;left:{g['tx'] + etw(pre, g['fs']):.1f}px;top:{gtop(g, i):.1f}px;height:{g['lh']:.1f}px;font-family:{MONO};font-size:{g['fs']}px;line-height:{g['lh']:.1f}px;white-space:pre;color:{color};{b}",
             e(s), MARK(order) if anim == "mark" else at(order, anim))


def ubox(order, g, i, pre, s, color, n=1):
    """A pen box around the text s at line i of an editor or terminal."""
    x = g["tx"] + etw(pre, g["fs"]) - 8
    return box(order, int(x), int(gtop(g, i) - 2), int(etw(s, g["fs"]) + 16), int(n * g["lh"] + 4), color)


def compare_table(x, y, w, head_, rows, widths, colors, order0=1, rh=84, fs=27):
    """Rows: first column plain text, the rest in code font unless Korean."""
    o = [f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:56px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:3px solid {INK}">'
         + "".join(p(f"width:{cw}px;flex:none;font-size:26px;font-weight:700;color:{c};white-space:nowrap", e(h_)) for h_, cw, c in zip(head_, widths, colors)) + '</div>']
    for i, r in enumerate(rows):
        cs = ""
        for k, (c, cw) in enumerate(zip(r, widths)):
            code = k > 0 and not KO(c)
            cs += p(f"width:{cw}px;flex:none;font-family:{MONO if code else SANS};font-size:{fs if code else fs}px;font-weight:{700 if (k == 0 or code) else 500};color:{SUB if k == 0 else INK};white-space:pre", e(c))
        o.append(f'<div{at(order0 + i if order0 else None)} style="position:absolute;left:{x}px;top:{y + 56 + i * rh}px;width:{w}px;height:{rh}px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">{cs}</div>')
    return "".join(o)


# =====================================================================================
# cover
cover([("try:", "#8FB4F2"), ("    orders = load_orders()", W_), ("except FileNotFoundError:", "#F2C48D"), ("    orders = []", W_), ("", W_),
       ('with open("orders.json", "w") as f:', "#8FD8DE"), ("    json.dump(orders, f)", W_), ("", W_),
       ("def add_order(product: str, qty: int) -> int:", "#E6A6C8")],
      "파이썬 보충<br>예외, 파일,<br>타입 힌트", "FastAPI 앞에 채워 두는<br>세 가지",
      "FastAPI 챕터로 가기 전에 파이썬에서 아직 안 배운 세 가지를 채워요. 오류가 나도 프로그램을 멈추지 않는 try와 except, 프로그램을 꺼도 주문이 남도록 파일과 JSON 파일에 쓰고 읽기, 그리고 함수가 무엇을 받고 돌려주는지 적어 두는 타입 힌트예요. 오른쪽 코드의 세 색이 오늘 배울 세 가지예요. FastAPI는 이 세 가지를 그대로 써서 요청을 받고, 잘못된 값을 막고, 데이터를 저장해요.", h1size=86)

# ---------- ready ----------
o = [sec("ready")] + head("들어가기", "파이썬 프로그래밍 17강의 uv 프로젝트처럼 shop-orders 폴더에서 해요", TRY)
o.append(f'<div{STAGGER(1)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for i, (a_, b_) in enumerate([("uv init, uv run 파일", "Git 10강"), ("딕셔너리, get()", "파이썬 4강"), ("if, for", "파이썬 6·2강"), ("def, return, 기본값", "파이썬 8·9강"),
                              ("class, __init__, self", "파이썬 13강"), ("import, 모듈 나누기", "파이썬 17강"), ("with로 열고 닫기 (psycopg)", "SQL 9강")]):
    o.append(f'<div style="position:absolute;left:96px;top:{220 + i * 96}px;width:760px;height:84px;display:flex;flex-direction:row;gap:24px;align-items:center;border-bottom:2px solid {LINE}">'
             + f'<x-icon name="CheckCircle" style="width:40px;height:40px;color:{GR}"></x-icon>'
             + p(f"flex:1;font-size:30px;font-weight:700;color:{INK}", e(a_))
             + p(f"font-size:26px;font-weight:700;color:{GRAY};white-space:nowrap", e(b_)) + '</div>')
o.append('</div>')
t_, g_ = term("rd-term", [("cd ~", []), ("uv init --no-package shop-orders", ["Initialized project `shop-orders` at `/Users/haneul/shop-orders`"]), ("cd shop-orders", []), ("uv run main.py", ["Using CPython 3.15.3", "Creating virtual environment at: .venv", "Hello from shop-orders!"])],
              900, 220, 924, fs=21, attrs=at(2))
o.append(t_)
o.append(label(900, 220 + g_["h"] + 26, "처음 실행할 때만 .venv를 만드는 두 줄이 더 나와요. 앞으로 main.py를 고쳐 가며 이 명령으로 실행해요.", SUB, 2, size=26, w=924))
o.append(why("uv 0.12부터 uv init이 src 폴더 구조를 만들어요. --no-package를 붙이면 main.py 하나로 시작해요.", 3))
W("ready", o, "터미널과 Git 10강에서 배운 uv로 연습 프로젝트를 만들어요. 홈 폴더에서 uv init --no-package shop-orders를 치고, shop-orders 폴더로 들어가 VS Code로 열어요. 2026년 7월에 나온 uv 0.12부터는 uv init이 main.py 대신 src 폴더 안에 패키지 구조를 만들어요. --no-package를 붙이면 수업 때처럼 main.py 하나로 시작해요. 앞으로 main.py를 장마다 바꿔 가며 uv run main.py로 실행해요. 왼쪽은 오늘 다시 쓰는 내용과 배운 강의 번호예요. 터미널 출력은 uv 0.14.0과 Python 3.15.3으로 실제로 실행한 결과예요.", ("intro", "들어가기"))

# =====================================================================================
# part 1: why
o = [sec("w-lost")] + head(EB1, "프로그램이 끝나면 리스트에 담은 주문도 사라져요", P1C)
ed, g = ED("wl-ed", "main.py", W_LOST, 96, T, 900, fs=34)
o.append(ed)
t_, tg, ix = TM("wl-t", "w-lost", 1050, T, 774, fs=32)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 2, BL))
o.append(trow(2, tg, ix(1, 0), 2, RED))
o.append(label(1050, tg["top"] + tg["h"] + 24, "두 번째 실행도 1건이에요. 앞 주문이 없어요.", RED, 2, size=28, w=774))
# memory picture
MY = int(g["top"] + g["h"] + 60)
o.append(card(96, MY, 900, 250, LINE, CARD, txt("orders 리스트는 실행하는 동안만 있는 칸이에요", 28, INK, 700)
              + '<div style="display:flex;flex-direction:row;gap:18px;align-items:center;margin-top:8px">'
              + chip("['스프링노트 2']", BL, "#E5EEF8") + arrow(70) + p(f"font-size:30px;font-weight:700;color:{GRAY}", "실행 끝") + arrow(70)
              + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{GRAY};border:3px dashed {GRAY};border-radius:14px;padding:8px 20px", "(없음)") + '</div>',
              attrs=at(3), pad="26px 30px"))
o.append(caption("끄고 켜도 남아야 하는 값은 파일에 적어야 해요. 3파트에서 해요.", 944, 4))
W("w-lost", o, "쇼핑몰 주문 프로그램을 만든다고 해 봐요. 주문을 orders 리스트에 담고 몇 건인지 찍었어요. 한 번 실행하면 1건이에요. 다시 실행해도 2건이 아니라 1건이에요. 변수와 리스트는 프로그램이 도는 동안에만 있고, 끝나면 사라지기 때문이에요. 어제 받은 주문을 오늘 보려면 파일에 적어 둬야 해요. 3파트와 4파트에서 파일과 JSON 파일로 풀어요." + REAL, ("p1", "왜 필요한가"))

o = [sec("w-crash")] + head(EB1, "잘못 적은 수량 하나에 뒤의 주문까지 멈춰요", P1C)
ed, g = ED("wc-ed", "main.py", W_CRASH, 96, T, 760, fs=32)
o.append(ed)
t_, tg, ix = TM("wc-t", "w-crash", 880, T, 944, fs=24)
o.append(t_)
o.append(lband(1, g, 2, 1, "err"))
o.append(trow(1, tg, len(runs("w-crash")[0]["out"]), 1, RED))
CY = int(max(g["top"] + g["h"], tg["top"] + tg["h"]) + 50)
o.append(label(96, CY, "qtys의 세 주문은 어떻게 됐을까요?", SUB, 2, size=28))
STEPS = [("\"2\"", "2 개 접수", GR, "#E6F4EC", "solid"), ("\"두 개\"", "ValueError", RED, K5BG, "solid"), ("\"1\"", "못 받았어요", GRAY, CARD, "dashed"), ("끝 줄", "안 찍혔어요", GRAY, CARD, "dashed")]
o.append(f'<div{STAGGER(2, 160)} style="position:absolute;left:96px;top:{CY + 56}px;width:1728px;display:flex;flex-direction:row;gap:24px">')
for a_, b_, c_, bg_, ds in STEPS:
    o.append(f'<div style="width:300px;height:150px;box-sizing:border-box;border:3px {ds} {c_};background:{bg_};border-radius:20px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:8px">'
             + p(f"font-family:{MONO if a_.isascii() else SANS};font-size:30px;font-weight:700;color:{INK}", e(a_)) + p(f"font-size:28px;font-weight:700;color:{c_}", e(b_)) + '</div>')
o.append('</div>')
o.append(shake(3, "wc-t"))
o.append(caption("오류 하나가 프로그램 전체를 멈춰요. 2파트의 try로 막아요.", 944, 3))
W("w-crash", o, "고객이 수량을 글자로 적은 주문이 섞였어요. qtys의 두 번째 값 '두 개'은 int()로 숫자로 바꿀 수 없어서 ValueError가 나요. 파이썬은 처리하지 않은 오류를 만나면 그 자리에서 프로그램을 끝내요. 그래서 세 번째 주문 1은 받지도 못했고 마지막 줄 '오늘 주문 끝'도 찍히지 않았어요. 잘못된 주문 하나만 빼고 나머지는 계속 받고 싶어요. 2파트의 try와 except가 그 일을 해요." + REAL)

o = [sec("w-type")] + head(EB1, "함수만 보고는 숫자를 넣어야 하는지 알 수 없어요", P1C)
ed, g = ED("wt-ed", "main.py", W_TYPE, 96, T, 900, fs=30)
o.append(ed)
t_, tg, ix = TM("wt-t", "w-type", 1050, T, 774, fs=30)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 1, GR))
o.append(lband(1, g, 4, 1, "run"))
o.append(trow(2, tg, ix(0, 1), 1, RED))
o.append(lband(2, g, 5, 1, "err"))
o.append(label(1050, tg["top"] + tg["h"] + 24, "글자 \"4500\"을 두 번 이어 붙였어요", RED, 2, size=28))
o.append(ubox(3, g, 0, "def total(", "price, qty", OR))
o.append(label(96, g["top"] + g["h"] + 40, "price에 숫자를 넣으라는 표시가 어디에도 없어요", OR, 3, size=30))
o.append(caption("받을 값의 종류를 적어 두는 표시가 타입 힌트예요. 5파트에서 해요.", 944, 4))
W("w-type", o, "total은 가격과 수량을 곱하는 함수예요. 숫자 4500을 넣으면 9000이 나와요. 그런데 파일에서 읽은 값은 글자라서 \"4500\"이 들어오면 오류 없이 45004500이 나와요. 글자에 2를 곱하면 두 번 이어 붙이기 때문이에요. 함수의 첫 줄만 봐서는 price에 숫자를 넣어야 하는지 알 수 없어요. 5파트의 타입 힌트로 price: int처럼 받을 값의 종류를 적어 둬요." + REAL)

o = [sec("w-big")] + head(EB1, "세 가지 문제와 세 가지 도구예요", P1C)
PB = [("주문이 사라져요", "파일과 JSON", "open, json.dump, json.load", "3·4파트", FILE_C, FILE_BG),
      ("오류 하나에 멈춰요", "try와 except", "try, except, finally, raise", "2파트", TRY, "#E5EEF8"),
      ("무엇을 넣을지 몰라요", "타입 힌트", "price: int, -> int", "5파트", HINT, HINT_BG)]
for i, (prob, tool, kw, part, c_, bg_) in enumerate(PB):
    y = T + 10 + i * 140
    o.append(f'<div{at(1 + i)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;display:flex;flex-direction:row;align-items:center;gap:28px">'
             + p(f"width:470px;flex:none;font-size:34px;font-weight:700;color:{SUB}", e(prob)) + arrow(80, c_)
             + f'<div style="width:880px;height:110px;box-sizing:border-box;background:{bg_};border:3px solid {c_};border-radius:20px;display:flex;flex-direction:row;align-items:center;gap:26px;padding:0 30px">'
             + p(f"width:270px;flex:none;font-size:36px;font-weight:900;color:{c_}", e(tool)) + p(f"flex:1;font-family:{MONO};font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(kw)) + '</div>'
             + p(f"font-size:28px;font-weight:700;color:{GRAY};white-space:nowrap", e(part)) + '</div>')
FY = 680
o.append(label(96, FY - 56, "FastAPI 챕터에서 주문 하나를 받을 때 이렇게 다시 만나요", INK, 4, size=30))
FL = [("요청", '{"product": "볼펜",\n "qty": 2}', FILE_C), ("함수", "def add_order(\n  order: Order)", HINT), ("잘못된 값", "오류 응답\n(예외)", TRY), ("저장", "orders.json", FILE_C)]
for i, (a_, b_, c_) in enumerate(FL):
    x = 96 + i * 444
    o.append(f'<div{at(4)}{DELAY(i * 150)} style="position:absolute;left:{x}px;top:{FY}px;width:380px;height:200px;box-sizing:border-box;background:{CARD};border:3px solid {c_};border-radius:20px;display:flex;flex-direction:column;justify-content:center;gap:10px;padding:0 26px">'
             + p(f"font-size:26px;font-weight:700;color:{c_}", e(a_)) + p(f"font-family:{MONO if b_.isascii() else SANS};font-size:24px;font-weight:700;line-height:1.35;color:{INK};white-space:pre", e(b_)) + '</div>')
    if i < 3:
        o.append(harrow(x + 388, FY + 85, 48, "#C9CED8", WIPE(4) + DELAY(i * 150 + 100)))
W("w-big", o, "앞의 세 장면을 정리하면 세 가지 문제예요. 주문이 사라지는 건 파일과 JSON 파일로, 오류 하나에 멈추는 건 try와 except로, 함수가 무엇을 받을지 모르는 건 타입 힌트로 풀어요. 파트 순서는 try부터예요. 파일을 읽다 보면 파일이 없다는 오류를 만나서, 먼저 오류를 다루는 법을 알아야 해요. 아래 줄은 FastAPI 챕터의 모습이에요. 요청으로 JSON이 들어오면 함수가 주문 하나를 order로 받아요. 콜론 뒤의 Order는 product와 qty 칸의 타입을 적어 둔 클래스예요. 5파트에서 클래스에 타입을 적는 법을 봐요. 잘못된 값은 오류 응답으로 돌려주고, 주문은 파일에 저장해요. 오늘 배우는 세 가지가 모두 들어 있어요.")

# =====================================================================================
# part 2: try / except
o = [sec("t-min")] + head(EB2, "try 안에서 오류가 나면 except로 가고, 다음 줄로 이어 가요", TRY)
ed, g = ED("tm-ed", "main.py", T_MIN, 96, T, 980, fs=30)
o.append(ed)
t_, tg, ix = TM("tm-t", "t-min", 1130, T, 694, fs=28)
o.append(t_)
o.append(ibox(1, g, 4, 2, 3, TRY))
o.append(label(g["left"] + g["w"] - 260, gtop(g, 2) + 6, "try 상자", TRY, 1, size=26))
o.append(ibox(2, g, 4, 4, 5, EXC))
o.append(label(g["left"] + g["w"] - 260, gtop(g, 4) + 6, "except 상자", EXC, 2, size=26))
o.append(trow(2, tg, ix(0, 1), 1, EXC))
o.append(trow(3, tg, ix(0, 2), 2, GR))
o.append(label(1130, tg["top"] + tg["h"] + 24, "멈추지 않고 다음 주문을 받았어요", GR, 3, size=28))
o.append(why("try가 없으면 잘못 적은 주문 하나 때문에 뒤의 주문까지 못 받아요.", 4))
W("t-min", o, "1파트에서 멈췄던 코드를 고쳤어요. 오류가 날 수 있는 줄을 try: 아래에 4칸 들여 넣고, 그 오류가 났을 때 할 일을 except ValueError: 아래에 적어요. try와 except는 파이썬 프로그래밍 6강의 if처럼 콜론과 들여쓰기로 상자를 만들어요. '두 개'에서 ValueError가 나면 파이썬은 멈추지 않고 except 상자로 가서 안내를 찍어요. 그다음 반복이 이어져서 1개도 받고 마지막 줄도 찍혀요. ValueError는 int()가 숫자로 바꿀 수 없는 글자를 받았을 때 나는 오류 이름이에요." + REAL, ("p2", "try와 except"))

o = [sec("t-flow")] + head(EB2, "오류가 난 줄 아래는 건너뛰고, 오류가 없으면 except를 건너뛰어요", TRY)
CWD = 846
for k, (sc, v, ttl, col) in enumerate([("t-flow-bad", "두 개", "int(\"두 개\") 오류가 날 때", RED), ("t-flow-ok", "2", "int(\"2\") 오류가 없을 때", GR)]):
    x = 96 + k * (CWD + 36)
    o.append(label(x, T - 6, ttl, col, None, size=28))
    ed, g = ED(f"tf-ed{k}", "main.py", T_FLOW.replace("{v}", v), x, T + 46, CWD, fs=26)
    o.append(ed)
    t_, tg, ix = TM(f"tf-t{k}", sc, x, int(T + 46 + g["h"] + 22), CWD, fs=26)
    o.append(t_)
    seq = [1, 2, 4, 5, 6] if k == 0 else [1, 2, 3, 6]
    runline = {0: [(1, "run"), (2, "err"), (3, "skip"), (5, "run"), (6, "run")], 1: [(1, "run"), (2, "run"), (3, "run"), (4, "skip"), (5, "skip"), (6, "run")]}[k]
    for j, (li, kind) in enumerate(runline):
        o.append(lband(1 + k * 2 + (0 if j < 3 else 1), g, li, 1, kind))
W("t-flow", o, "try 상자 안의 줄은 위에서부터 차례로 실행돼요. 왼쪽은 int('두 개')에서 오류가 난 경우예요. 1번은 찍혔지만 오류가 난 줄 아래의 2번은 건너뛰고 바로 except 상자로 가서 3번을 찍어요. 오른쪽은 int('2')라서 오류가 없어요. try 상자를 끝까지 실행해 1번과 2번을 찍고, except 상자는 통째로 건너뛰어요. 두 경우 모두 try 밖의 4번 줄은 실행돼요. 초록은 실행한 줄, 빨강은 오류 난 줄, 회색은 건너뛴 줄이에요." + REAL)

o = [sec("t-kind")] + head(EB2, "except ValueError는 ValueError만 잡아요", TRY)
ed, g = ED("tk-ed", "main.py", T_KIND, 96, T, 900, fs=30)
o.append(ed)
t_, tg, ix = TM("tk-t", "t-kind", 96, int(g["top"] + g["h"] + 26), 1728, fs=26, attrs=at(2))
o.append(t_)
o.append(lband(1, g, 3, 1, "err"))
o.append(ubox(1, g, 4, "except ", "ValueError", EXC))
o.append(trow(2, tg, ix(0, 4), 1, RED))
o.append(label(96 + 520, gtop(tg, ix(0, 4)) + 2, "← KeyError라서 잡지 못하고 멈췄어요", "#FF8A80", 2, size=26))
KX = 1060
o.append(label(KX, T - 6, "자주 만나는 오류 이름", SUB, 3, size=28))
KINDS = [("ValueError", "값의 모양이 틀렸어요", "int(\"두 개\")"), ("KeyError", "딕셔너리에 없는 키", "product[\"필통\"]"), ("ZeroDivisionError", "0으로 나눴어요", "9000 / 0"), ("FileNotFoundError", "파일이 없어요", "3파트")]
o.append(f'<div{STAGGER(3, 100)} style="position:absolute;left:{KX}px;top:{T + 44}px;width:764px;display:flex;flex-direction:column">')
for a_, b_, c_ in KINDS:
    o.append(f'<div style="height:76px;box-sizing:border-box;border-bottom:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:20px">'
             + p(f"width:300px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{RED}", e(a_)) + p(f"flex:1;font-size:25px;color:{INK}", e(b_)) + p(f"font-family:{MONO if c_.isascii() else SANS};font-size:23px;color:{SUB};white-space:nowrap", e(c_)) + '</div>')
o.append('</div>')
W("t-kind", o, "except 뒤에 적은 이름은 잡을 오류의 종류예요. 이 코드는 int('2')는 잘 바꿨지만 상품에 없는 필통을 꺼내다 KeyError가 났어요. except ValueError는 ValueError만 잡으니, KeyError는 그대로 빠져나가서 프로그램이 멈췄어요. 오류 마지막 줄의 콜론 앞 이름이 종류예요. 아래는 이 챕터에서 만나는 오류 네 가지예요. 잡을 종류를 정확히 적어야, 예상하지 못한 다른 실수는 그대로 드러나요." + REAL)

o = [sec("t-many")] + head(EB2, "except를 여러 개 두고, as e로 오류 설명을 받아요", TRY)
ed, g = ED("ty-ed", "main.py", T_MANY, 96, T, 1060, fs=27)
o.append(ed)
t_, tg, ix = TM("ty-t", "t-many", 96, int(g["top"] + g["h"] + 26), 1060, fs=26)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 1, GR))
o.append(ibox(2, g, 4, 5, 6, EXC))
o.append(trow(2, tg, ix(0, 1), 1, EXC))
o.append(ibox(3, g, 4, 7, 8, EXC))
o.append(trow(3, tg, ix(0, 2), 1, EXC))
RX = 1220
o.append(label(RX, T, "as e", EXC, 4, size=40))
o.append(label(RX, T + 64, "e에 오류 객체가 담기고, print하면 설명이 나와요", INK, 4, size=28, w=600))
o.append(card(RX, T + 190, 604, 250, EXC, "#F7EEDD", mono("ValueError", 26, RED) + txt("invalid literal for int()\nwith base 10: '두 개'", 24, INK, 500, "white-space:pre") + txt("KeyError → '필통'", 24, INK, 700, "font-family:" + MONO), attrs=at(4)))
o.append(chunk(g, 5, "    except ValueError ", "as e", EXC, 4, "#F7EEDD"))
o.append(chunk(g, 7, "    except KeyError ", "as e", EXC, 4, "#F7EEDD"))
W("t-many", o, "한 try에 except를 여러 개 둘 수 있어요. 파이썬은 위에서부터 오류 종류가 맞는 except 하나만 골라 실행해요. 볼펜 2개는 오류가 없어서 금액이 찍혀요. '두 개'은 ValueError라서 첫 번째 except로, 없는 상품 필통은 KeyError라서 두 번째 except로 가요. except 뒤의 as e는 일어난 오류를 e라는 이름에 담아요. print(e)를 하면 오류 마지막 줄의 설명이 나와요. 안내에 설명을 같이 찍어 두면 무엇이 틀렸는지 바로 알 수 있어요." + REAL)

o = [sec("t-finally")] + head(EB2, "finally는 오류가 나도 안 나도 마지막에 꼭 실행돼요", TRY)
ed, g = ED("tn-ed", "main.py", T_FINALLY, 96, T, 900, fs=26)
o.append(ed)
o.append(ibox(1, g, 4, 9, 9, FIN))
o.append(label(g["left"] + g["w"] - 220, gtop(g, 9) + 3, "finally 상자", FIN, 1, size=24))


def short_file(out):
    """Folds the File lines of a traceback into one gray line (the slide is about the lines around it)."""
    k = out.index("Traceback (most recent call last):")
    return out[:k + 1] + ["  ⋮ (File 줄은 줄였어요)", out[-1]]


TB = short_file(runs("t-finally")[0]["out"])
t_, tg = term("tn-t", [(runs("t-finally")[0]["cmd"], TB)], 1040, T, 784, fs=24)
o.append(t_)
for k, (i0, c_, lab) in enumerate([(1, GR, "← take(\"볼펜\", \"2\")"), (3, EXC, "← take(\"볼펜\", \"두 개\")")]):
    o.append(trow(2 + k, tg, i0, 1, c_))
    o.append(trow(2 + k, tg, i0 + 1, 1, FIN))
    o.append(label(1040 + 420, gtop(tg, i0 + 1) + 1, lab, "#CDBFF5", 2 + k, size=22))
o.append(trow(4, tg, 5, 1, FIN))
o.append(trow(4, tg, 6, 3, RED))
o.append(label(1040 + 420, gtop(tg, 5) + 1, "← take(\"필통\", \"1\")", "#CDBFF5", 4, size=22))
QY = int(tg["top"] + tg["h"] + 20)
o.append(label(1040, QY, "finally 없이 print만 두면 필통 안내가 나올까요?", INK, 5, size=26))
OFF = runs("t-finally-off")[0]
t2, tg2 = term("tn-t2", [(OFF["cmd"], ["⋮ (앞의 네 줄은 같아요)"] + short_file(OFF["out"])[4:])], 1040, QY + 50, 784, fs=24, attrs=at(6))
o.append(t2)
o.append(label(1040 + 540, gtop(tg2, 2) + 1, "← 안내 없이 멈춰요", "#F2A9A9", 6, size=22))
o.append(label(96, int(g["top"] + g["h"] + 20), "finally 없이: 9, 10줄을 try와 같은 칸의 print 한 줄로 바꾼 모양", SUB, 5, size=24))
o.append(caption("받지 않은 오류로 멈출 때도 finally는 실행돼요. 파일 닫기처럼 빼먹으면 안 되는 일을 둬요.", 944, 7))
W("t-finally", o, "finally: 상자는 try가 성공해도, except로 갔어도 마지막에 꼭 실행돼요. take('볼펜', '2')는 try가 성공하고 finally로 가요. '두 개'은 except로 갔다가 finally로 가요. 필통은 상품에 없어서 KeyError가 나는데, 이 종류를 받는 except가 없어요. 그래서 프로그램이 멈추지만, 멈추기 전에 진동벨 안내는 찍혀요. finally 없이 print만 두면 필통의 안내가 나올지 먼저 물어봐요. 아래 화면처럼 안내 없이 바로 멈춰요. 자바스크립트 10강의 finally와 같은 일이에요. 3파트에서 배울 with는 파일 닫기를 이런 식으로 알아서 해 줘요." + REAL)

o = [sec("t-raise")] + head(EB2, "raise로 내가 정한 오류를 일으켜요", TRY)
ed, g = ED("tr-ed", "main.py", T_RAISE, 96, T, 860, fs=27)
o.append(ed)
t_, tg, ix = TM("tr-t", "t-raise", 990, T, 834, fs=26)
o.append(t_)
o.append(lband(1, g, 2, 1, "err"))
o.append(chunk(g, 2, "        ", "raise", RAI, 1, K5BG))
o.append(trow(2, tg, ix(0, 1), 2, EXC))
o.append(label(990, tg["top"] + tg["h"] + 18, "0과 -3은 except가 받았어요", EXC, 2, size=26))
t2, tg2, ix2 = TM("tr-t2", "t-raise-bare", 990, int(tg["top"] + tg["h"] + 130), 834, fs=22, attrs=at(3))
o.append(label(990, tg2["top"] - 46, "try 없이 print(check_qty(0))만 부르면", SUB, 3, size=26))
o.append(t2)
o.append(trow(3, tg2, len(runs("t-raise-bare")[0]["out"]), 1, RED))
W("t-raise", o, "수량 0이나 -3은 int()로 바꾸는 데는 문제가 없어요. 그래도 주문으로 받으면 안 되니, 직접 오류를 일으켜요. raise ValueError('설명')을 만나면 함수는 그 자리에서 끝나고 부른 곳으로 오류가 올라가요. 부른 곳의 try와 except가 그 오류를 받아서 접수 안 함과 함께 설명을 찍어요. 아래 작은 터미널처럼 try 없이 부르면 내가 쓴 설명이 오류 마지막 줄에 나오고 프로그램이 멈춰요. 자바스크립트 10강의 throw new Error와 같은 일이에요." + REAL)

o = [sec("t-compare")] + head(EB2, "자바스크립트 10강의 try와 모양만 달라요", TRY)
o.append(compare_table(96, T + 10, 1728, ["하는 일", "자바스크립트 (10강)", "파이썬"],
                       [("해 보기", "try { ... }", "try:"), ("받기", "catch (error) { ... }", "except ValueError as e:"), ("받을 종류", "모두 받아요", "except 뒤에 적은 종류만"),
                        ("설명 보기", "error.message", "print(e)"), ("마지막에 꼭", "finally { ... }", "finally:"), ("일으키기", "throw new Error(\"...\")", "raise ValueError(\"...\")")],
                       [300, 640, 740], [GRAY, JS_C, TRY], order0=1, rh=96, fs=29))
o.append(caption("미리 물을 수 있으면 if, 해 봐야 알면 try예요. 자바스크립트 10강과 같은 기준이에요.", 944, 7))
W("t-compare", o, "자바스크립트 10강에서 배운 try, catch, finally, throw와 나란히 놓았어요. 하는 일은 같고 모양이 달라요. 파이썬은 중괄호 대신 콜론과 들여쓰기를 쓰고, catch 대신 except, throw 대신 raise를 써요. 가장 큰 차이는 받을 종류예요. 자바스크립트의 catch는 모든 오류를 받지만, 파이썬은 except 뒤에 적은 종류만 받아요. 언제 쓰는지도 같아요. 수량이 0보다 큰지처럼 미리 물을 수 있으면 if로, 글자가 숫자로 바뀌는지처럼 해 봐야 아는 일은 try로 해요.")

# =====================================================================================
# part 3: files
o = [sec("f-write")] + head(EB3, "open으로 파일을 열고 write로 글자를 적어요", FILE_C)
ed, g = ED("fw-ed", "main.py", F_WRITE, 96, T, 1100, fs=30, color=FILE_C)
o.append(ed)
t_, tg, ix = TM("fw-t", "f-write", 96, int(g["top"] + g["h"] + 26), 1100, fs=28)
o.append(t_)
FV = L(fil("f-write", "orders.txt"))
ed2, g2 = ED("fw-file", "orders.txt", FV, 1250, T + 70, 574, fs=32, color=FILE_C, attrs=at(3))
o.append(label(1250, T + 10, "새로 생긴 파일", FILE_C, 3, size=28))
o.append(ed2)
o.append(lband(1, g, 1, 2, "mark"))
o.append(label(1250, T + 70 + g2["h"] + 30, "\\n은 줄바꿈이에요. 적은 곳에서 줄이 바뀌어요.", SUB, 2, size=26, w=574))
o.append(trow(3, tg, ix(1, 0), 2, FILE_C))
o.append(why("파일에 적어 두면 프로그램을 끄고 다시 켜도 내용이 남아요.", 4))
W("f-write", o, "with open('orders.txt', 'w', encoding='utf-8') as f:는 orders.txt를 쓰기용으로 열고, 연 파일을 f라는 이름으로 받아요. 들여 쓴 줄에서 f.write로 글자를 적어요. write는 줄을 바꿔 주지 않아서 줄 끝에 \\n을 직접 붙여요. 실행하면 폴더에 orders.txt가 새로 생기고 두 줄이 들어 있어요. 터미널과 Git 1강에서 배운 cat으로 내용을 확인했어요. VS Code 탐색기에서 파일을 눌러 봐도 같아요." + REAL, ("p3", "파일 읽고 쓰기"))

o = [sec("f-open")] + head(EB3, "open에는 파일 이름, 여는 방법, 글자 규칙을 넣어요", FILE_C)
CODE = 'open("orders.txt", "w", encoding="utf-8")'
o.append(p(f"position:absolute;left:96px;top:{T + 30}px;font-family:{MONO};font-size:50px;font-weight:700;white-space:pre;color:{INK}", e(CODE)))
cw = 50 * 0.6
parts_ = [("orders.txt", 'open("', FILE_C, "파일 이름", "폴더 안의 파일"), ("\"w\"", 'open("orders.txt", ', EXC, "여는 방법", "아래 세 가지"), ('encoding="utf-8"', 'open("orders.txt", "w", ', HINT, "글자 규칙", "한글이 깨지지 않게")]
for k, (s, pre, c_, nm, d_) in enumerate(parts_):
    x0 = 96 + len(pre) * cw
    o.append(underline(k + 1, int(x0), int(x0 + len(s) * cw), T + 30 + 72, c_, 6))
    o.append(f'<div{at(k + 1, "fade")} style="position:absolute;left:{x0:.0f}px;top:{T + 130}px;display:flex;flex-direction:column;gap:4px">'
             + p(f"font-size:30px;font-weight:700;color:{c_};white-space:nowrap", e(nm)) + p(f"font-size:24px;color:{SUB};white-space:nowrap", e(d_)) + '</div>')
MY_ = T + 290
o.append(label(96, MY_, "여는 방법 세 가지", SUB, 4, size=28))
MODES = [('"w"', "쓰기", "새로 적어요. 있던 내용은 지워져요", RED), ('"a"', "더하기", "있던 내용 끝에 이어서 적어요", GR), ('"r"', "읽기", "읽기만 해요. 빼면 이것이에요", BL)]
o.append(f'<div{STAGGER(4, 120)} style="position:absolute;left:96px;top:{MY_ + 50}px;width:1728px;display:flex;flex-direction:column">')
for a_, b_, c_, col in MODES:
    o.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;gap:36px;border-bottom:2px solid {LINE}">'
             + p(f"width:120px;flex:none;font-family:{MONO};font-size:42px;font-weight:700;color:{col}", e(a_)) + p(f"width:160px;flex:none;font-size:34px;font-weight:700;color:{INK}", e(b_)) + p(f"font-size:30px;color:{SUB}", e(c_)) + '</div>')
o.append('</div>')
o.append(why("Python 3.14까지 Windows는 글자 규칙을 안 적으면 cp949로 읽어서, 적어 두면 어디서나 같아요.", 5))
W("f-open", o, "open 괄호에는 세 가지를 넣어요. 첫째는 파일 이름이에요. 이름만 적으면 uv run을 친 폴더에서 찾아요. 둘째는 여는 방법이에요. 'w'는 새로 적기라서 있던 내용을 지우고, 'a'는 끝에 이어 적고, 'r'은 읽기예요. 여는 방법을 빼면 'r'로 열어요. 셋째 encoding='utf-8'은 글자를 숫자로 바꾸는 규칙이에요. HTML과 CSS 1강에서 본 UTF-8과 같아요. Python 3.15부터는 적지 않아도 UTF-8이 기본이지만, 3.14 이하의 Windows는 cp949로 읽고 써서 한글이 깨질 수 있어요. 공식 문서도 늘 적으라고 권해요.")

o = [sec("f-with")] + head(EB3, "with 상자가 끝나면 파일이 저절로 닫혀요", FILE_C)
ed, g = ED("fh-ed", "main.py", F_WRITE, 96, T, 1100, fs=32, color=FILE_C)
o.append(ed)
o.append(ibox(1, g, 4, 1, 2, FILE_C))
o.append(label(96 + 1100 + 30, gtop(g, 1) + 10, "← 이 안에서만 열려 있어요", FILE_C, 1, size=28))
o.append(lband(2, g, 3, 1, "mark"))
o.append(label(96 + 1100 + 30, gtop(g, 3) + 4, "← 여기서는 이미 닫혔어요", BL, 2, size=28))
SY = int(g["top"] + g["h"] + 60)
STP = [("열기", "open(...)이 파일을 열어요", FILE_C), ("쓰기", "들여 쓴 줄을 실행해요", GR), ("닫기", "상자가 끝나면 with가 닫아요", FIN)]
for i, (a_, b_, c_) in enumerate(STP):
    x = 96 + i * 590
    o.append(f'<div{at(3)}{DELAY(i * 150)} style="position:absolute;left:{x}px;top:{SY}px;width:540px;height:150px;box-sizing:border-box;border-top:5px solid {c_};padding-top:18px;display:flex;flex-direction:column;gap:8px">'
             + p(f"font-size:34px;font-weight:900;color:{c_}", f"{i + 1}. {e(a_)}") + p(f"font-size:27px;color:{INK}", e(b_)) + '</div>')
o.append(caption("SQL 9강에서 with psycopg.connect(...) as conn:으로 연결을 열고 닫던 것과 같은 모양이에요.", 944, 4))
W("f-with", o, "파일은 열었으면 닫아야 해요. 닫지 않으면 적은 내용이 파일에 다 들어가지 않을 수 있어요. with는 상자가 끝날 때 파일을 저절로 닫아 줘요. 그래서 f.write는 with 아래에 들여 써야 하고, 상자 밖의 print 줄에서는 파일이 이미 닫혀 있어요. 오류가 나서 상자를 빠져나가도 닫아 줘요. SQL 9강에서 psycopg로 데이터베이스에 연결할 때 쓴 with와 같은 모양이에요. 상자 밖에서 f.write를 부르면 어떤 오류가 나는지는 6파트에서 봐요.")

o = [sec("f-modes")] + head(EB3, "\"a\"로 열면 실행할 때마다 한 줄씩 쌓여요", FILE_C)
for k, (sc, code, ttl, col) in enumerate([("f-w2", F_W2, '"w"로 두 번 실행', RED), ("f-append", F_APPEND, '"a"로 두 번 실행', GR)]):
    y = T - 6 + k * 372
    a_ = at(2) if k else ""
    o.append(label(96, y, ttl, col, 2 if k else None, size=30))
    ed, g = ED(f"fm-ed{k}", "main.py", code, 96, y + 50, 1060, fs=26, color=FILE_C, attrs=a_)
    o.append(ed)
    o.append(chunk(g, 0, 'with open("orders.txt", ', '"w"' if k == 0 else '"a"', col, k + 1, "#F8E6E6" if k == 0 else "#E6F4EC"))
    t_, tg, ix = TM(f"fm-t{k}", sc, 1190, y, 634, fs=24, attrs=a_)
    o.append(t_)
    nl = len(runs(sc)[2]["out"])
    o.append(trow(k + 1, tg, ix(2, 0), nl, col))
    o.append(label(96, g["top"] + g["h"] + 20, "한 줄만 남아요. 열 때마다 비워요." if k == 0 else "두 줄이 쌓였어요. 끝에 이어 적어요.", col, k + 1, size=30))
o.append(label(96, 940, "'a' 쪽은 orders.txt를 지우고 처음부터 실행했어요. 남아 있으면 그 줄 뒤에 더 쌓여요.", GRAY, 2, size=28))
W("f-modes", o, "같은 코드를 여는 방법만 바꿔서 두 번씩 실행했어요. 왼쪽 'w'는 열 때마다 파일을 비우고 새로 적어서, 두 번 실행해도 한 줄만 남아요. 오른쪽 'a'는 있던 내용 끝에 이어 적어서 두 줄이 쌓였어요. 주문을 차곡차곡 모으려면 'a'예요. 1파트의 사라지는 주문 문제가 여기서 풀려요. 다만 'a'는 적기만 해서, 몇 건인지 세려면 4파트처럼 읽어 와야 해요." + REAL)

o = [sec("f-read")] + head(EB3, "read는 통째로, for는 한 줄씩 읽어요", FILE_C)
ed0, g0 = ED("fr-file", "orders.txt", L(ORD_TXT), 96, T, 400, fs=28, color=FILE_C)
o.append(ed0)
ed, g = ED("fr-ed", "main.py", F_LINES_RAW, 526, T, 900, fs=26, color=FILE_C)
o.append(ed)
t_, tg, ix = TM("fr-t", "f-lines-raw", 1456, T, 368, fs=26)
o.append(t_)
o.append(label(1456, tg["top"] + tg["h"] + 14, "줄 사이가 비어요", RED, 1, size=26))
for j in (1, 3):
    o.append(trow(1, tg, ix(0, j), 1, RED))
ed2, g2 = ED("fr-ed2", "main.py", F_LINES, 526, int(max(g["top"] + g["h"], tg["top"] + tg["h"]) + 80), 900, fs=26, color=FILE_C, attrs=at(2))
o.append(ed2)
t2, tg2, ix2 = TM("fr-t2", "f-lines", 1456, int(g2["top"]), 368, fs=26, attrs=at(2))
o.append(t2)
o.append(chunk(g2, 2, "        product, qty = line", ".strip()", FILE_C, 3, FILE_BG))
o.append(chunk(g2, 2, "        product, qty = line.strip()", ".split()", BL, 4, "#E5EEF8"))
o.append(label(96, g0["top"] + g0["h"] + 30, "줄 끝마다 \\n이 숨어 있어요", SUB, 1, size=26, w=400))
o.append(label(96, g2["top"] + 10, ".strip()\n앞뒤 빈칸과 \\n 떼기", FILE_C, 3, size=28, w=400, extra=' data-wrap="1"').replace("white-space:nowrap;", "white-space:pre-line;"))
o.append(label(96, g2["top"] + 110, ".split()\n빈칸으로 나누기 (파이썬 프로그래밍 2강)", BL, 4, size=28, w=400).replace("white-space:nowrap;", "white-space:pre-line;"))
W("f-read", o, "읽을 때는 여는 방법을 빼고 열어요. f.read()는 파일 전체를 글자 하나로 가져와요. 한 줄씩 다루려면 for line in f:로 돌아요. 그런데 그대로 찍으면 줄 사이가 비어요. 줄마다 끝에 \\n이 붙어 있고 print도 줄을 바꾸기 때문이에요. 그래서 line.strip()으로 앞뒤의 빈칸과 \\n을 떼어 내요. strip은 여기서 처음 나오는 문자열 메서드예요. 그다음 파이썬 프로그래밍 2강에서 배운 split()으로 빈칸에서 나눠 상품과 수량 두 칸에 담아요. 수량은 아직 글자라서 int()로 바꿔요." + REAL)

o = [sec("f-notfound")] + head(EB3, "없는 파일을 열면 FileNotFoundError, try로 받아요", FILE_C)
t0, tg0, ix0 = TM("fn-t0", "f-notfound-bare", 96, T, 1728, fs=24)
o.append(t0)
o.append(trow(1, tg0, len(runs("f-notfound-bare")[0]["out"]), 1, RED))
YY = int(tg0["top"] + tg0["h"] + 40)
ed, g = ED("fn-ed", "main.py", F_NOTFOUND, 96, YY, 1060, fs=26, color=FILE_C, attrs=at(2))
o.append(ed)
t_, tg, ix = TM("fn-t", "f-notfound", 1200, YY, 624, fs=26, attrs=at(2))
o.append(t_)
o.append(ibox(3, g, 4, 1, 2, TRY))
o.append(ibox(3, g, 4, 4, 5, EXC))
o.append(trow(3, tg, ix(0, 0), 2, EXC))
o.append(label(1200, tg["top"] + tg["h"] + 20, "빈 글자로 시작해요", EXC, 3, size=26))
o.append(label(96, 940, "앞에서 만든 orders.txt가 있으면 먼저 지우고 실행해요. 남아 있으면 이 오류가 나지 않아요.", GRAY, 3, size=28))
W("f-notfound", o, "주문을 아직 한 번도 안 받았다면 orders.txt가 없어요. 없는 파일을 읽으려고 열면 FileNotFoundError가 나고 프로그램이 멈춰요. 파일이 없는 건 처음 실행할 때마다 생기는 정상적인 상황이에요. 그래서 2파트의 try와 except로 받아서, 파일이 없으면 빈 글자로 시작하게 했어요. 3파트와 2파트가 만나는 자리예요. 4파트에서 이 모양을 그대로 JSON 파일에 써요." + REAL)

# =====================================================================================
# part 4: JSON
o = [sec("j-why")] + head(EB4, "딕셔너리를 글자로 적으면 다시 읽어도 글자예요", JS_C)
ed, g = ED("jw-ed", "main.py", J_WHY, 96, T, 1060, fs=26, color=JS_C)
o.append(ed)
t_, tg, ix = TM("jw-t", "j-why", 96, int(g["top"] + g["h"] + 24), 1728, fs=24, attrs=at(2))
o.append(t_)
o.append(chunk(g, 2, "    f.write(", "str(order)", JS_C, 1, JS_BG))
o.append(trow(2, tg, ix(0, 0), 1, BL))
o.append(label(96 + 560, gtop(tg, ix(0, 0)) + 2, "← 딕셔너리처럼 보이지만 글자예요", "#8FB4F2", 2, size=26))
o.append(lband(3, g, 7, 1, "err"))
o.append(trow(3, tg, len(runs("j-why")[0]["out"]), 1, RED))
o.append(label(1200, T + 20, "모양을 지킨 채 적고 읽는 약속이 JSON이에요.", INK, 4, size=34, w=624))
o.append(label(1200, T + 180, "자바스크립트 7강에서 본 그 JSON이에요. 파이썬은 json 모듈로 써요.", SUB, 4, size=28, w=624))
W("j-why", o, "주문 하나를 딕셔너리로 만들고 str()로 글자로 바꿔 파일에 적었어요. 다시 읽어서 찍으면 딕셔너리처럼 보이지만, read()가 돌려주는 건 언제나 글자예요. 그래서 back['product']로 꺼내려 하면 글자에는 키로 꺼낼 수 없다는 TypeError가 나요. 리스트와 딕셔너리의 모양을 지킨 채 적고 읽으려면 약속된 형식이 필요해요. 자바스크립트 7강에서 배운 JSON이 그 형식이에요. 파이썬은 json 모듈로 써요." + REAL, ("p4", "JSON 파일"))

o = [sec("j-dump")] + head(EB4, "json.dump로 리스트와 딕셔너리를 JSON 파일에 적어요", JS_C)
ed, g = ED("jd-ed", "main.py", J_DUMP, 96, T, 1100, fs=26, color=JS_C)
o.append(ed)
FJ = L(fil("j-dump", "orders.json"))
ed2, g2 = ED("jd-file", "orders.json", FJ, 1250, T, 574, fs=26, color=JS_C, attrs=at(1))
o.append(ed2)
o.append(chunk(g, 0, "", "import json", JS_C, 1, JS_BG))
o.append(ubox(2, g, 4, "    json.dump(", "orders, f", JS_C))
o.append(ubox(3, g, 4, "    json.dump(orders, f, ", "ensure_ascii=False", HINT))
o.append(ubox(4, g, 4, "    json.dump(orders, f, ensure_ascii=False, ", "indent=2", BL))
AY_ = int(g["top"] + g["h"] + 40)
ARGS = [("orders, f", "무엇을, 어느 파일에", JS_C, 2), ("ensure_ascii=False", "한글을 그대로 적어요", HINT, 3), ("indent=2", "두 칸씩 들여 써서 읽기 좋게", BL, 4)]
for i, (a_, b_, c_, od) in enumerate(ARGS):
    o.append(f'<div{at(od, "fade")} style="position:absolute;left:96px;top:{AY_ + i * 74}px;width:1100px;height:64px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + p(f"width:400px;flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{c_}", e(a_)) + p(f"font-size:28px;color:{INK}", e(b_)) + '</div>')
plain = fil("j-dump-plain", "orders.json")
o.append(label(1250, g2["top"] + g2["h"] + 30, "두 칸을 빼면 한 줄로, 한글은 \\u 숫자로 적혀요", SUB, 3, size=24, w=574))
o.append(p(f"position:absolute;left:1250px;top:{g2['top'] + g2['h'] + 110:.0f}px;width:574px;font-family:{MONO};font-size:19px;line-height:1.4;color:{SUB};word-break:break-all", e(plain), at(3, "fade")))
W("j-dump", o, "import json으로 json 모듈을 불러요. 파이썬 프로그래밍 17강에서 배운 import와 같아요. 쓰기용으로 연 파일에 json.dump(orders, f, ...)를 하면 리스트와 딕셔너리가 JSON 글자로 바뀌어 파일에 적혀요. 앞의 두 칸은 무엇을 어느 파일에 적을지예요. ensure_ascii=False는 한글을 그대로 적게 해요. 빼면 한글이 \\uc544 같은 숫자 표기로 바뀌어요. 뜻은 같지만 사람이 읽을 수 없어요. indent=2는 두 칸씩 들여 써서 줄을 나눠 줘요. 오른쪽 아래가 두 칸을 뺐을 때의 실제 파일이에요." + REAL)

o = [sec("j-load")] + head(EB4, "json.load로 읽으면 다시 리스트와 딕셔너리예요", JS_C)
ed0, g0 = ED("jl-file", "orders.json", L(fil("j-dump", "orders.json")), 96, T, 520, fs=26, color=JS_C)
o.append(ed0)
ed, g = ED("jl-ed", "main.py", J_LOAD, 660, T, 1164, fs=26, color=JS_C)
o.append(ed)
t_, tg, ix = TM("jl-t", "j-load", 660, int(g["top"] + g["h"] + 26), 1164, fs=28)
o.append(t_)
o.append(ubox(1, g, 3, "    orders = ", "json.load(f)", JS_C))
o.append(trow(1, tg, ix(0, 0), 1, BL))
o.append(label(660 + 520, gtop(tg, ix(0, 0)) + 2, "← 리스트로 돌아왔어요", "#8FB4F2", 1, size=26))
o.append(trow(2, tg, ix(0, 1), 1, GR))
o.append(lband(2, g, 5, 1, "run"))
o.append(trow(3, tg, ix(0, 2), 1, GR))
o.append(lband(3, g, 6, 1, "run"))
W("j-load", o, "읽기용으로 연 파일을 json.load(f)에 넘기면 JSON 글자를 읽어서 파이썬 값으로 바꿔 줘요. type을 찍어 보면 list예요. 그래서 orders[1]['product']처럼 번호와 키로 바로 꺼낼 수 있어요. 앞 장의 str()로 적은 파일과 달리 모양이 그대로 돌아왔어요. 마지막 줄은 파이썬 프로그래밍 12강의 컴프리헨션으로 잔 수만 모아 sum에 넘겼어요. JSON의 큰따옴표 글자는 파이썬 str, 숫자는 int, 대괄호는 list, 중괄호는 dict가 돼요." + REAL)

o = [sec("j-compare")] + head(EB4, "dumps와 loads는 파일 대신 글자로 주고받아요", JS_C)
ed, g = ED("jc-ed", "main.py", J_DUMPS, 96, T, 1020, fs=26, color=JS_C)
o.append(ed)
t_, tg, ix = TM("jc-t", "j-dumps", 1160, T, 664, fs=24)
o.append(t_)
o.append(chunk(g, 3, "text = json.", "dumps", JS_C, 1, JS_BG))
o.append(trow(1, tg, ix(0, 0), 1, JS_C))
o.append(chunk(g, 5, "back = json.", "loads", BL, 2, "#E5EEF8"))
o.append(trow(2, tg, ix(0, 1), 1, BL))
TY = int(g["top"] + g["h"] + 40)
o.append(compare_table(96, TY, 1728, ["하는 일", "자바스크립트 (7강)", "파이썬"],
                       [("값을 JSON 글자로", "JSON.stringify(값)", "json.dumps(값)"), ("JSON 글자를 값으로", "JSON.parse(글자)", "json.loads(글자)"), ("파일에 쓰기", "fs.writeFileSync(이름, 글자)", "json.dump(값, f)"), ("파일에서 읽기", "fs.readFileSync(이름, \"utf8\")", "json.load(f)")],
                       [380, 640, 640], [GRAY, JS_C, BL], order0=3, rh=76, fs=27))
W("j-compare", o, "json.dumps는 값을 JSON 글자로 바꿔서 돌려주고, json.loads는 JSON 글자를 값으로 바꿔요. 끝의 s는 string, 글자라는 뜻이에요. 파일 없이 글자로 주고받을 때 써요. 웹에서는 요청과 응답이 이 글자로 오가요. FastAPI는 이 일을 대신 해 줘서 우리가 직접 부를 일은 적어요. 아래 표는 자바스크립트 7강에서 배운 JSON.stringify, JSON.parse와 나란히 놓은 거예요. 파일에 쓰고 읽는 쪽은 s가 없는 dump와 load예요." + REAL)

o = [sec("j-cycle")] + head(EB4, "읽고, 더하고, 다시 쓰면 실행할 때마다 주문이 쌓여요", JS_C)
ed, g = ED("jy-ed", "main.py", J_CYCLE, 96, T, 1060, fs=24, color=JS_C)
o.append(ed)
t_, tg, ix = TM("jy-t", "j-cycle", 1420, T, 404, fs=28)
o.append(t_)
STG = [(2, 6, "1. 읽기\n(없으면 [])", EXC), (8, 8, "2. 더하기", GR), (10, 11, "3. 다시 쓰기", JS_C)]
for k, (a_, b_, nm, c_) in enumerate(STG):
    o.append(tint(k + 1, g, a_, b_ - a_ + 1, c_))
    o.append(label(g["left"] + g["w"] + 16, gtop(g, a_) + 2, nm, c_, k + 1, size=24, w=230))
o.append(trow(4, tg, ix(0, 0), 1, GR))
o.append(trow(4, tg, ix(1, 0), 1, GR))
o.append(trow(4, tg, ix(2, 0), 1, GR))
o.append(p(f"position:absolute;left:1420px;top:{tg['top'] + tg['h'] + 30:.0f}px;font-size:64px;font-weight:900;color:{GR}", "3", COUNT(4)))
o.append(label(1480, tg["top"] + tg["h"] + 52, "건이 남아 있어요", GR, 4, size=30))
o.append(label(96, 940, "앞에서 만든 orders.json이 있으면 먼저 지우고 실행해요. 남아 있으면 1건보다 큰 수부터 세요.", GRAY, 4, size=28))
W("j-cycle", o, "1파트의 사라지는 주문을 JSON 파일로 풀었어요. 세 단계예요. 먼저 orders.json을 읽어요. 처음에는 파일이 없으니 FileNotFoundError를 받아 빈 리스트로 시작해요. 다음으로 새 주문을 append로 더해요. 마지막으로 'w'로 열어 리스트 전체를 다시 적어요. 'w'는 있던 내용을 지우지만, 방금 읽은 주문을 모두 담아 다시 적으니 사라지지 않아요. 세 번 실행하니 1건, 2건, 3건으로 늘었어요. FastAPI 챕터에서 데이터베이스 없이 주문을 저장할 때 이 모양을 써요." + REAL)

# =====================================================================================
# part 5: type hints
o = [sec("h-min")] + head(EB5, "매개변수 뒤에 : int, 괄호 뒤에 -> int를 적어요", HINT)
ed, g = ED("hm-ed", "main.py", H_MIN, 96, T, 1100, fs=34, color=HINT)
o.append(ed)
o.append(chunk(g, 0, "def total(price", ": int", HINT, 1, HINT_BG))
o.append(chunk(g, 0, "def total(price: int, qty", ": int", HINT, 1, HINT_BG))
o.append(chunk(g, 0, "def total(price: int, qty: int) ", "-> int", BL, 2, "#E5EEF8"))
LY = int(g["top"] + g["h"] + 50)
o.append(label(96, LY, "price: int", HINT, 1, size=36).replace("font-weight:700", "font-weight:700;font-family:" + MONO))
o.append(label(420, LY + 4, "price에는 정수를 넣어 주세요", INK, 1, size=30))
o.append(label(96, LY + 80, "-> int", BL, 2, size=36).replace("font-weight:700", "font-weight:700;font-family:" + MONO))
o.append(label(420, LY + 84, "이 함수는 정수를 돌려줘요", INK, 2, size=30))
t_, tg, ix = TM("hm-t", "h-min", 1250, T, 574, fs=34, attrs=at(3))
o.append(t_)
o.append(trow(4, tg, ix(0, 1), 1, RED))
o.append(label(1250, tg["top"] + tg["h"] + 24, "\"4500\"을 넣어도 그대로 실행돼요", RED, 4, size=27, w=574))
o.append(why("함수 첫 줄만 보고도 무엇을 넣고 무엇이 나오는지 알 수 있어요.", 5))
W("h-min", o, "1파트의 total 함수에 타입 힌트를 붙였어요. 매개변수 이름 뒤에 콜론과 타입을 적고, 괄호 뒤에 화살표와 돌려줄 값의 타입을 적어요. int는 정수, str은 글자예요. 파이썬 프로그래밍 1강에서 int()와 str()로 타입을 바꿨던 그 이름이에요. 그런데 실행해 보면 '4500'을 넣어도 여전히 45004500이 나와요. 파이썬은 실행할 때 타입 힌트를 검사하지 않아요. 힌트는 사람과 편집기, 그리고 FastAPI 같은 도구가 읽는 표시예요. 다음 장에서 누가 어떻게 읽는지 봐요." + REAL, ("p5", "타입 힌트"))

o = [sec("h-who")] + head(EB5, "힌트는 사람, VS Code, FastAPI가 읽어요", HINT)
# drawn VS Code hover
ed, g = ED("hw-ed", "main.py", L(H_MIN)[:2] + ["", "", "", "total("], 96, T, 1000, fs=30, color=HINT)
o.append(ed)
hx, hy = g["tx"] + 20, int(gtop(g, 5) - 130)
o.append(f'<div{at(1)} style="position:absolute;left:{hx}px;top:{hy}px;width:760px;box-sizing:border-box;background:#FFFFFF;border:2px solid #C9CED8;border-radius:10px;box-shadow:0 12px 28px rgba(29,35,48,0.18);padding:16px 22px;display:flex;flex-direction:column;gap:6px">'
         + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{INK};white-space:pre", '(<span style="color:' + HINT + '">price: int</span>, qty: int) -&gt; int') + p(f"font-size:22px;color:{SUB}", "VS Code가 띄우는 말풍선 (그림)") + '</div>')
o.append(cursor(1, g["tx"] + etw("total(", 30) - 4, gly(g, 5)))
WHO = [("사람", "함수 첫 줄만 보고 넣을 값을 알아요", INK), ("VS Code", "괄호를 열면 받을 타입을 보여 주고, 점을 찍으면 맞는 메서드를 골라 줘요", BL), ("FastAPI", "힌트를 읽고 들어온 값을 검사해요. 글자가 오면 오류로 돌려보내요", HINT), ("파이썬 실행", "읽지 않아요. 틀린 값이 와도 그대로 실행해요", RED)]
o.append(f'<div{STAGGER(2, 120)} style="position:absolute;left:1150px;top:{T}px;width:674px;display:flex;flex-direction:column">')
for a_, b_, c_ in WHO:
    o.append(f'<div style="min-height:150px;box-sizing:border-box;padding:18px 0;display:flex;flex-direction:column;justify-content:center;gap:6px;border-bottom:2px solid {LINE}">'
             + p(f"font-size:32px;font-weight:900;color:{c_}", e(a_)) + p(f"font-size:26px;line-height:1.4;color:{INK}", e(b_)) + '</div>')
o.append('</div>')
o.append(compare_table(96, int(g["top"] + g["h"] + 40), 1000, ["", "TypeScript (React 4강)", "파이썬"],
                       [("매개변수", "price: number", "price: int"), ("돌려줄 값", "): number {", ") -> int:"), ("틀린 값", "tsc가 막아요", "그대로 실행돼요")],
                       [200, 360, 360], [GRAY, BL, HINT], order0=3, rh=72, fs=26))
W("h-who", o, "타입 힌트는 세 곳에서 읽어요. 사람은 함수 첫 줄만 보고 넣을 값을 알아요. VS Code는 함수 이름 뒤에 괄호를 열면 왼쪽 그림처럼 받을 타입을 말풍선으로 보여 줘요. 이 말풍선은 VS Code 화면을 그린 그림이에요. FastAPI는 힌트를 읽고 요청으로 들어온 값이 맞는지 검사해서, 숫자 자리에 글자가 오면 오류로 돌려보내요. 파이썬 실행기는 힌트를 읽지 않아요. React 4강에서 배운 TypeScript와 모양이 거의 같지만, tsc처럼 실행 전에 막아 주는 단계는 기본으로 없어요.")

o = [sec("h-types")] + head(EB5, "변수, 리스트, 딕셔너리에도 타입을 적을 수 있어요", HINT)
ed, g = ED("ht-ed", "main.py", H_TYPES, 96, T, 1300, fs=30, color=HINT)
o.append(ed)
HT = [(0, "name: ", "str", "글자"), (1, "price: ", "int", "정수"), (2, "hot: ", "bool", "True, False"), (3, "products: ", "list[str]", "글자가 든 리스트"), (4, "stock: ", "dict[str, int]", "키는 글자, 값은 정수")]
for k, (i, pre, s, d_) in enumerate(HT):
    od = 1 if k < 3 else k - 1
    o.append(chunk(g, i, pre, s, HINT, od, HINT_BG))
    o.append(label(1430, gtop(g, i) + 4, d_, HINT, od, size=28))
t_, tg, ix = TM("ht-t", "h-types", 96, int(g["top"] + g["h"] + 30), 1300, fs=28, attrs=at(4))
o.append(t_)
o.append(caption("대괄호 안은 담긴 값의 타입이에요. 딕셔너리는 키, 값 순서로 적어요.", 944, 4))
W("h-types", o, "변수에도 이름 뒤에 콜론과 타입을 적을 수 있어요. str은 글자, int는 정수, bool은 True와 False예요. 리스트는 list 뒤 대괄호에 담긴 값의 타입을 적어서 list[str]은 글자가 든 리스트예요. 딕셔너리는 dict[키 타입, 값 타입]으로 적어요. 실행 결과는 힌트가 없을 때와 똑같아요. 변수에는 값을 보면 타입이 보여서 힌트를 잘 안 적어요. 주로 함수의 매개변수와 돌려주는 값에 적고, 빈 리스트나 빈 딕셔너리처럼 값만 봐서는 모를 때 적어요." + REAL)

o = [sec("h-none")] + head(EB5, "없을 수도 있는 값은 | None, 안 넣어도 되면 = None이에요", HINT)
ed, g = ED("hn-ed", "main.py", H_NONE, 96, T, 1180, fs=25, color=HINT)
o.append(ed)
t_, tg, ix = TM("hn-t", "h-none", 1320, T, 504, fs=27)
o.append(t_)
o.append(chunk(g, 3, "def find_price(name: str) -> ", "int | None", HINT, 1, HINT_BG))
o.append(trow(1, tg, ix(0, 0), 1, HINT))
o.append(label(1320, tg["top"] + tg["h"] + 20, "필통은 없어서 None", HINT, 1, size=26))
o.append(chunk(g, 7, "def order_line(product: str, qty: int = 1, memo: ", "str | None = None", BL, 2, "#E5EEF8"))
o.append(trow(2, tg, ix(0, 1), 2, BL))
o.append(label(1320, tg["top"] + tg["h"] + 64, "memo를 안 넣으면 None", BL, 2, size=26))
o.append(card(1320, int(tg["top"] + tg["h"] + 140), 504, 268, LINE, CARD,
              p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{HINT}", "A | B") + txt("A이거나 B예요", 26) + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{BL}", "= 값") + txt("안 넣으면 이 값이에요 (파이썬 프로그래밍 9강)", 26), attrs=at(3)))
W("h-none", o, "세로 막대 |는 '이거나'라는 뜻이에요. find_price는 상품이 있으면 가격인 정수를, 없으면 파이썬 프로그래밍 4강의 get()처럼 None을 돌려줘서 int | None이라고 적어요. order_line의 memo는 안 넣어도 되는 매개변수예요. 파이썬 프로그래밍 9강에서 배운 기본값 = None을 주고, 타입은 str | None으로 적어요. qty: int = 1처럼 타입과 기본값을 함께 적을 수 있어요. FastAPI에서는 '보내도 되고 안 보내도 되는 값'을 이 모양으로 적어요." + REAL)

o = [sec("h-class")] + head(EB5, "클래스의 메서드에도 같은 자리에 적어요", HINT)
ed, g = ED("hc-ed", "main.py", H_CLASS, 96, T, 1100, fs=28, color=HINT)
o.append(ed)
t_, tg, ix = TM("hc-t", "h-class", 96, int(g["top"] + g["h"] + 26), 1100, fs=28)
o.append(t_)
o.append(chunk(g, 1, "    def __init__(self, product", ": str", HINT, 1, HINT_BG))
o.append(chunk(g, 1, "    def __init__(self, product: str, qty", ": int", HINT, 1, HINT_BG))
o.append(chunk(g, 1, "    def __init__(self, product: str, qty: int = 1) ", "-> None", BL, 2, "#E5EEF8"))
o.append(label(1240, T, "self에는 안 적어요", HINT, 1, size=28))
o.append(label(1240, T + 50, "__init__은 돌려주는 값이 없어서 -> None", BL, 2, size=26, w=584))
PY_ = T + 200
o.append(label(1240, PY_, "미리 보기: FastAPI에서 만날 모양", SUB, 3, size=26))
pv = ["class Order(BaseModel):", "    product: str", "    qty: int = 1"]
ed2, g2 = ED("hc-pv", "참고, 읽기만", pv, 1240, PY_ + 50, 584, fs=26, color=GRAY, attrs=at(3), nums=False)
o.append(ed2)
o.append(label(1240, PY_ + 50 + g2["h"] + 20, "클래스 맨 위에 칸 이름과 타입만 적으면, 그 모양이 아닌 요청은 받지 않아요", SUB, 3, size=24, w=584))
W("h-class", o, "파이썬 프로그래밍 13강에서 만든 클래스에도 같은 자리에 힌트를 적어요. 매개변수 뒤에 타입을, 괄호 뒤에 돌려줄 값을 적어요. self에는 적지 않아요. __init__은 아무것도 돌려주지 않아서 -> None이에요. 오른쪽 아래는 FastAPI 챕터에서 만날 모양을 미리 보여 주는 칸이에요. 아직 따라 치지 않아요. 클래스 맨 위에 product: str처럼 칸 이름과 타입만 적으면, FastAPI가 요청으로 들어온 JSON이 그 모양인지 검사해요. 그래서 오늘 타입 힌트를 먼저 익혀요." + REAL)

# =====================================================================================
# part 6: errors and real situations
o = [sec("e-over")] + head(EB6, "더하려고 \"w\"로 열면 있던 주문이 지워져요", RED)
ed, g = ED("eo-ed", "main.py", E_OVER, 96, T, 1060, fs=30, color=FILE_C)
o.append(ed)
o.append(chunk(g, 0, 'with open("orders.txt", ', '"w"', RED, 1, "#F8E6E6"))
t_, tg, ix = TM("eo-t", "e-over", 96, int(g["top"] + g["h"] + 26), 1060, fs=30)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 2, BL))
o.append(trow(2, tg, ix(2, 0), 1, RED))
o.append(label(1220, gtop(tg, ix(0, 0)), "실행 전 두 줄", BL, 1, size=30))
o.append(label(1220, gtop(tg, ix(2, 0)), "실행 뒤 한 줄", RED, 2, size=30))
o.append(fix(96, 830, 'open("orders.txt", "w", ...)', 'open("orders.txt", "a", ...)', 3, size=30))
o.append(label(96, 940, "먼저 orders.txt에 스프링노트 2, 볼펜 1 두 줄을 적어 저장해요. 20쪽에서 지웠다면 새로 만들어요.", GRAY, 3, size=28))
W("e-over", o, "가장 흔한 사고예요. 주문 한 줄을 더하려고 'w'로 열었더니 있던 스프링노트와 볼펜이 사라지고 필통만 남았어요. 오류 메시지도 없어요. 'w'는 여는 순간 파일을 비워요. 끝에 이어 적으려면 'a'로 열어요. JSON 파일은 4파트처럼 먼저 읽고 더한 뒤 'w'로 전체를 다시 적어요. 연습할 때는 파일을 복사해 두고 시작하면 안전해요." + REAL, ("p6", "오류와 실제 상황"))

o = [sec("e-file")] + head(EB6, "파일 오류는 마지막 줄의 이름과 설명으로 찾아요", RED)
ERRS = [("e-notw", E_NOTW, "읽기용으로 연 파일에 썼어요", '"w"나 "a"를 넣어요'), ("e-closed", E_CLOSED, "with 상자 밖에서 썼어요", "f.write를 with 안으로 들여 써요"), ("e-int", E_INT, "숫자를 그대로 썼어요", 'f.write(f"{qty}\\n")처럼 글자로')]
for k, (sc, code, why_, fx) in enumerate(ERRS):
    y = T + k * 236
    last = runs(sc)[0]["out"][-1]
    o.append(f'<div{at(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:216px;display:flex;flex-direction:row;gap:30px">'
             + f'<div style="width:760px;flex:none;box-sizing:border-box;background:{CARD};border:2px solid {LINE};border-radius:16px;padding:16px 22px;display:flex;flex-direction:column;justify-content:center">'
             + "".join(p(f"font-family:{MONO};font-size:23px;line-height:1.45;white-space:pre;color:{INK}", e(l) if l else "&#160;") for l in L(code)) + '</div>'
             + '<div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px">'
             + p(f"font-family:{MONO};font-size:27px;font-weight:700;color:{RED};white-space:pre", e(last))
             + p(f"font-size:27px;color:{SUB}", e(why_))
             + p(f"font-size:27px;font-weight:700;color:{GR}", "✓ " + e(fx)) + '</div></div>')
W("e-file", o, "파일을 쓰다 자주 만나는 오류 세 가지예요. 첫째, 여는 방법을 빼고 연 파일은 읽기용이라 write를 하면 io.UnsupportedOperation: not writable이 나요. 둘째, with 상자 밖에서 f.write를 부르면 파일이 이미 닫혀서 ValueError: I/O operation on closed file이 나요. 셋째, write에는 글자만 넣을 수 있어서 숫자를 넣으면 TypeError가 나요. 파이썬 프로그래밍 2강의 f-string으로 글자로 바꿔 적어요. 세 오류 모두 마지막 줄의 이름과 설명을 보면 원인이 보여요." + REAL)

o = [sec("e-json")] + head(EB6, "JSON 파일은 끝 쉼표와 작은따옴표에서 깨져요", RED)
for k, (sc, bad, why_) in enumerate([("e-comma", '[{"product": "볼펜", "qty": 2},]', "맨 끝 칸 뒤에 쉼표가 남았어요"), ("e-quote", "[{'product': '볼펜', 'qty': 2}]", "JSON은 큰따옴표만 받아요")]):
    y = T + k * 396
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK};background:{CARD};border:2px solid {LINE};border-radius:12px;padding:10px 20px;white-space:pre", "orders.json  " + e(bad), at(k + 1)))
    o.append(label(1000, y + 14, why_, RED, k + 1, size=30))
    t_, tg, ix = TM(f"ej-t{k}", sc, 96, y + 86, 1728, fs=21, attrs=at(k + 1))
    o.append(t_)
    o.append(trow(k + 1, tg, len(short_tb(runs(sc)[0]["out"])), 1, RED))
W("e-json", o, "json.load가 읽다가 JSON 약속에 맞지 않는 곳을 만나면 json.decoder.JSONDecodeError가 나요. 위는 마지막 칸 뒤에 쉼표가 남은 파일이에요. 파이썬 리스트는 끝 쉼표를 받아 주지만 JSON은 안 받아요. 아래는 작은따옴표로 적은 파일이에요. 자바스크립트 7강에서 본 것처럼 JSON의 글자와 키는 큰따옴표만 돼요. 메시지 끝의 line과 column이 깨진 자리예요. 중간의 json 모듈 안쪽 줄은 우리 코드가 아니라서 한 줄로 줄였어요. 손으로 고치다 깨지는 일이 많아서, JSON 파일은 json.dump로만 쓰는 게 안전해요." + REAL)

o = [sec("e-broad")] + head(EB6, "except Exception은 오타까지 삼켜서 엉뚱한 안내를 찍어요", RED)
ed, g = ED("eb-ed0", "main.py", E_BROAD, 96, T, 1060, fs=25)
o.append(ed)
o.append(chunk(g, 4, "        orders = json.", "laod", RED, 1, "#F8E6E6"))
o.append(ubox(1, g, 5, "", "except Exception:", RED))
t_, tg, ix = TM("eb-t0", "e-broad", 1190, T, 634, fs=26)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 1, RED))
o.append(label(1190, tg["top"] + tg["h"] + 18, "파일은 멀쩡해요. 진짜 원인은 laod 오타예요.", RED, 1, size=28, w=634))
FXY = int(g["top"] + g["h"] + 28)
o.append(fix(96, FXY, "except Exception:", "except json.JSONDecodeError as e:", 2, size=28))
t2, tg2, ix2 = TM("eb-t1", "e-narrow", 96, FXY + 80, 1728, fs=22, attrs=at(2))
o.append(t2)
o.append(trow(3, tg2, len(short_tb(runs("e-narrow")[0]["out"])), 1, GR))
o.append(label(96 + 1000, gtop(tg2, len(short_tb(runs("e-narrow")[0]["out"]))) + 2, "← 좁혀 받으면 오타가 그대로 보여요", "#7DD3A0", 3, size=26))
W("e-broad", o, "load를 laod로 잘못 친 코드예요. 왼쪽은 except Exception으로 모든 오류를 받았어요. 오타 때문에 난 AttributeError까지 받아서 파일이 깨졌다는 엉뚱한 안내를 찍어요. 파일을 아무리 봐도 멀쩡해서 오래 헤매게 돼요. 자바스크립트 10강에서 본 '안내만 찍는 catch'와 같은 함정이에요. 오른쪽처럼 JSON이 깨졌을 때만 받도록 except json.JSONDecodeError로 좁히면, 오타는 받지 않아서 AttributeError가 그대로 보여요. Exception은 거의 모든 오류를 묶은 이름이라 꼭 필요할 때만 써요." + REAL)

o = [sec("x-store")] + head(EB6, "실제 상황 1: 파일 일은 store.py 한 곳에 모아요", GR)
ed, g = ED("xo-store", "store.py", STORE, 96, T, 1100, fs=26, color=FILE_C)
o.append(ed)
o.append(tint(1, g, 5, 6, EXC))
o.append(tint(2, g, 13, 3, JS_C))
o.append(chunk(g, 5, "def load_orders() ", "-> list[dict]", HINT, 3, HINT_BG))
o.append(chunk(g, 13, "def save_orders(orders: ", "list[dict]", HINT, 3, HINT_BG))
o.append(chunk(g, 13, "def save_orders(orders: list[dict]) ", "-> None", HINT, 3, HINT_BG))
SX = 1240
o.append(label(SX, gtop(g, 5), "load_orders", EXC, 1, size=32).replace("font-weight:700", "font-weight:700;font-family:" + MONO))
o.append(label(SX, gtop(g, 5) + 52, "파일을 읽어 리스트로 돌려줘요. 파일이 없으면 빈 리스트예요.", INK, 1, size=27, w=584))
o.append(label(SX, gtop(g, 13) - 20, "save_orders", JS_C, 2, size=32).replace("font-weight:700", "font-weight:700;font-family:" + MONO))
o.append(label(SX, gtop(g, 13) + 32, "리스트 전체를 JSON으로 다시 적어요.", INK, 2, size=27, w=584))
o.append(why("파일을 여는 코드가 한곳에 있어서, 파일 이름이나 저장 방법을 바꿀 때 store.py만 고쳐요.", 4))
W("x-store", o, "지금까지 배운 것을 모아 주문 접수 프로그램을 만들어요. 먼저 파일을 읽고 쓰는 일을 store.py 한 파일로 나눠요. 파이썬 프로그래밍 17강에서 장바구니를 파일로 나눈 것과 같아요. load_orders는 4파트의 읽기 단계예요. 파일이 없으면 FileNotFoundError를 받아 빈 리스트를 돌려줘요. save_orders는 다시 쓰기 단계예요. 두 함수 모두 타입 힌트를 붙였어요. save_orders는 돌려주는 값이 없어서 -> None이에요. 다음 장의 main.py가 이 두 함수를 불러 써요.")

o = [sec("x-orders")] + head(EB6, "실제 상황 1: 껐다 켜도 남는 주문 접수", GR)
ed2, g2 = ED("xo-main", "main.py", X_MAIN, 96, T, 1060, fs=23, color=TRY)
o.append(ed2)
o.append(chunk(g2, 0, "from store import ", "load_orders, save_orders", FILE_C, 1, FILE_BG))
o.append(chunk(g2, 3, "def add_order(", "product: str, qty: int", HINT, 1, HINT_BG))
o.append(chunk(g2, 3, "def add_order(product: str, qty: int) ", "-> int", HINT, 1, HINT_BG))
o.append(tint(2, g2, 5, 1, RAI))
o.append(tint(2, g2, 13, 5, TRY))
t_, tg, ix = TM("xo-t", "x-orders", 1190, T, 634, fs=26, attrs=at(3))
o.append(t_)
o.append(trow(3, tg, ix(0, 1), 1, EXC))
o.append(trow(4, tg, ix(1, 0), 1, GR))
o.append(trow(4, tg, ix(1, 2), 1, GR))
o.append(label(1190, tg["top"] + tg["h"] + 24, "볼펜 0개만 빼고 받아요. 두 번째 실행은 3건부터 이어서 세요.", GR, 4, size=28, w=634))
o.append(label(96, 940, "25쪽에서 만든 orders.json을 지우고 시작해요. 남아 있으면 그 건수부터 이어서 세요.", GRAY, 4, size=28))
W("x-orders", o, "main.py는 store.py의 두 함수를 파이썬 프로그래밍 17강처럼 import해서 써요. add_order에는 타입 힌트를 붙였고, 수량이 1보다 작으면 raise로 막아요. 아래 for는 try로 받아서 볼펜 0개만 빼고 나머지를 계속 받아요. 주문을 받을 때마다 파일을 읽고, 더하고, 다시 적어요. 두 번 실행하면 두 번째는 3건, 4건으로 이어져요. 1파트의 세 문제, 사라지는 주문, 멈추는 프로그램, 모르는 타입이 모두 풀렸어요." + REAL)

o = [sec("x-sum")] + head(EB6, "실제 상황 2: 상품별 잔 수 세기와 깨진 파일", GR)
ed, g = ED("xs-ed", "summary.py", X_SUM, 96, T, 1100, fs=24, color=GR)
o.append(ed)
o.append(chunk(g, 5, "def count_by_product(orders: ", "list[dict]", HINT, 1, HINT_BG))
o.append(chunk(g, 5, "def count_by_product(orders: list[dict]) -> ", "dict[str, int]", HINT, 1, HINT_BG))
o.append(tint(2, g, 8, 1, BL))
t_, tg, ix = TM("xs-t", "x-sum", 1240, T, 584, fs=24)
o.append(t_)
o.append(trow(2, tg, ix(0, 0), 1, GR))
o.append(label(1240, tg["top"] + tg["h"] + 40, "orders.json 끝에 쉼표가 남으면\n아래처럼 몇째 줄인지 찍고 끝나요", SUB, 3, size=26, w=584))
t2, tg2, ix2 = TM("xs-t2", "x-sum-bad", 96, int(g["top"] + g["h"] + 24), 1728, fs=22, attrs=at(3))
o.append(t2)
o.append(trow(3, tg2, ix2(0, 0), 1, EXC))
o.append(tint(3, g, 12, 4, TRY))
W("x-sum", o, "주문 파일로 상품마다 몇 개가 나갔는지 세요. store.py의 load_orders를 다시 불러 써요. count_by_product는 파이썬 프로그래밍 4강에서 배운 get(키, 0)으로 딕셔너리에 잔 수를 더해요. 빈 딕셔너리라 값만 봐서는 타입을 모르니 counts: dict[str, int]라고 힌트를 적었어요. 손으로 고치다 끝에 쉼표가 남은 파일이면 JSONDecodeError가 나는데, 그 종류만 받아서 몇째 줄이 깨졌는지 찍고 끝나요. 앞 장의 e-broad처럼 Exception으로 넓게 받지 않았어요." + REAL)

# =====================================================================================
# wrap up
o = [sec("trouble")] + head("정리", "이렇게 나오면 여기를 봐요", RED)
TR = [("ValueError: invalid literal for int() ...", "숫자가 아닌 글자를 int()에 넣었어요", "try / except ValueError"),
      ("FileNotFoundError: [Errno 2] No such file ...", "파일이 없거나 이름이 틀렸어요", "except로 빈 값에서 시작"),
      ("io.UnsupportedOperation: not writable", "읽기용으로 연 파일에 썼어요", 'open(..., "a", ...)'),
      ("ValueError: I/O operation on closed file.", "with 상자 밖에서 썼어요", "with 안으로 들여 쓰기"),
      ("json.decoder.JSONDecodeError: ...", "끝 쉼표, 작은따옴표", "json.dump로만 쓰기"),
      ("파일 내용이 사라졌어요 (오류 없음)", '"w"로 열었어요', '"a" 또는 읽고 다시 쓰기')]
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for i, (q, a_, c_) in enumerate(TR):
    o.append(f'<div style="position:absolute;left:96px;top:{T + i * 112}px;width:1728px;height:112px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             + p(f"width:40px;flex:none;font-size:30px;font-weight:900;color:{RED}", str(i + 1))
             + '<div style="flex:1;display:flex;flex-direction:column;gap:2px">' + p(f"{'font-family:' + MONO + ';' if q.isascii() else ''}font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(q)) + p(f"font-size:24px;color:{SUB}", e(a_)) + '</div>'
             + p(f"{'font-family:' + MONO + ';font-size:24px;' if c_.isascii() else 'font-size:25px;'}font-weight:700;line-height:1.4;color:{INK};background:#E6F4EC;padding:6px 18px;border-radius:12px;white-space:pre", e(c_)) + '</div>')
o.append('</div>')
o.append(caption("오류는 맨 아래 줄의 이름부터 읽어요. 그 위의 File ... line 숫자가 내 코드의 줄이에요.", 920, 2))
W("trouble", o, "이 챕터에서 자주 만나는 일을 모았어요. 1번은 int()에 글자를 넣었을 때예요. try와 except ValueError로 받아요. 2번은 파일이 없을 때예요. 처음 실행이라면 except FileNotFoundError로 빈 값에서 시작해요. 3번과 4번은 파일을 쓸 때의 실수예요. 5번은 JSON 파일이 깨졌을 때예요. 6번은 오류 없이 내용이 사라지는 경우라 더 조심해요. 오류는 맨 아래 줄의 이름과 설명부터 읽고, 그 위의 줄 번호로 가서 고쳐요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
CH = [[("try: / except ValueError:", "오류가 나면 except로, 멈추지 않아요", TRY), ("except KeyError as e:", "종류를 골라 받고, e로 설명 보기", TRY), ("finally:", "성공해도 실패해도 마지막에", FIN), ('raise ValueError("...")', "내가 정한 오류 일으키기", RAI)],
      [('with open(이름, "w", encoding="utf-8") as f:', '"w" 새로, "a" 더하기, 빼면 읽기', FILE_C), ("json.dump(값, f, ensure_ascii=False, indent=2)", "리스트와 딕셔너리를 JSON 파일로", JS_C), ("json.load(f)", "JSON 파일을 리스트와 딕셔너리로", JS_C), ("def f(a: int, b: str | None = None) -> int:", "받을 값과 돌려줄 값의 타입", HINT)]]
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for col, items in enumerate(CH):
    for i, (k, d, c) in enumerate(items):
        x, w = (96, 680) if col == 0 else (816, 1008)
        o.append(f'<div style="position:absolute;left:{x}px;top:{212 + i * 128}px;width:{w}px;height:128px;display:flex;flex-direction:column;justify-content:center;gap:8px;border-bottom:2px solid {LINE}">'
                 + p(f"font-family:{MONO};font-size:{27 if col else 30}px;font-weight:700;color:{c};white-space:pre", e(k))
                 + p(f"font-size:27px;color:{INK}", e(d)) + '</div>')
o.append('</div>')
o.append(p(f"position:absolute;left:96px;top:780px;width:1728px;font-size:36px;font-weight:700;line-height:1.4;color:{INK}", "오류는 try로 받고, 남길 값은 JSON 파일에, 함수에는 타입을 적어요.", at(2)))
o.append(p(f"position:absolute;left:96px;top:860px;width:1728px;font-size:30px;line-height:1.4;color:{SUB}", "FastAPI 챕터에서 주문을 받는 함수에 이 세 가지를 그대로 써요.", at(2)))
W("cheatsheet", o, "이 챕터를 한 장에 모았어요. 왼쪽은 예외 처리예요. try와 except로 오류를 받아 멈추지 않게 하고, as e로 설명을 보고, finally로 마지막에 꼭 할 일을 두고, raise로 직접 오류를 일으켜요. 오른쪽은 파일과 타입 힌트예요. with open으로 열고 닫고, json.dump와 json.load로 리스트와 딕셔너리를 그대로 저장하고 불러와요. 함수에는 받을 값과 돌려줄 값의 타입을 적어요. FastAPI 챕터에서 주문을 받는 함수를 만들 때 이 세 가지를 모두 써요.")

finish([(P1C, "왜 필요한가", "사라지는 주문, 멈추는 프로그램, 모르는 타입", "w-lost", "w-big"),
        (TRY, "try와 except", "흐름, 종류, as e, finally, raise, 자바스크립트 10강과 비교", "t-min", "t-compare"),
        (FILE_C, "파일 읽고 쓰기", "open, with, w와 a, 한 줄씩 읽기, 없는 파일", "f-write", "f-notfound"),
        (JS_C, "JSON 파일", "dump, load, dumps, loads, 읽고 다시 쓰기", "j-why", "j-cycle"),
        (HINT, "타입 힌트", ": int와 -> int, 누가 읽나, list[str], | None", "h-min", "h-class"),
        (RED, "오류와 실제 상황", "파일과 JSON 오류, store.py, 주문 접수, 상품별 잔 수", "e-over", "x-sum")],
       "여섯 파트로 나눴어요. 1파트는 지금 아는 것만으로 막히는 세 장면이에요. 2파트는 try와 except, 3파트는 파일 읽고 쓰기, 4파트는 JSON 파일, 5파트는 타입 힌트예요. 6파트에서 자주 나는 오류를 보고, 배운 것을 모아 주문 접수 프로그램과 상품별 잔 수 세기를 만들어요.",
       "파이썬 보충 (예외 처리, 파일, 타입 힌트)")
