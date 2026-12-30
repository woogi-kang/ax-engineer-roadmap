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
                o.append("  ⋮ (json 모듈 안쪽 줄은 생략했어요)")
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
            + p(f"font-size:24px;font-weight:700;color:{OR};white-space:nowrap;flex:none;margin:0", "이렇게 쓰는 이유")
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
      "파이썬 보충<br>예외, 파일,<br>타입 힌트", "FastAPI를 시작하기 전에<br>익혀 둘 문법",
      "주문을 받아 파일에 저장하는 프로그램을 만들면서 FastAPI에 필요한 파이썬 문법을 배워요. 오류가 나도 프로그램이 멈추지 않게 하는 try와 except, 프로그램이 끝난 뒤에도 주문을 남기는 파일과 JSON, 함수가 받을 값과 반환할 값을 적는 타입 힌트예요. 파일 읽기와 raise는 파이썬 18강과 19강에서 잠깐 썼는데, 이번에 자세히 다뤄요. 오른쪽 코드에는 세 문법을 색으로 나눠 표시했어요. FastAPI에서는 요청으로 들어온 값을 검사하고 데이터를 저장할 때 이 문법을 써요.", h1size=86)

# ---------- ready ----------
o = [sec("ready")] + head("들어가기", "uv로 shop-orders 프로젝트를 만들어요", TRY)
o.append(f'<div{STAGGER(1)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for i, (a_, b_) in enumerate([("uv init, uv run 파일", "Git 10강"), ("딕셔너리, get()", "파이썬 4강"), ("if, for", "파이썬 6·2강"), ("def, return, 기본값", "파이썬 8·9강"),
                              ("class, __init__, self", "파이썬 13강"), ("import, 모듈 나누기", "파이썬 17강"), ("with로 열고 닫기", "SQL 9강, 파이썬 18강")]):
    o.append(f'<div style="position:absolute;left:96px;top:{220 + i * 96}px;width:760px;height:84px;display:flex;flex-direction:row;gap:24px;align-items:center;border-bottom:2px solid {LINE}">'
             + f'<x-icon name="CheckCircle" style="width:40px;height:40px;color:{GR}"></x-icon>'
             + p(f"flex:1;font-size:30px;font-weight:700;color:{INK}", e(a_))
             + p(f"font-size:26px;font-weight:700;color:{GRAY};white-space:nowrap", e(b_)) + '</div>')
o.append('</div>')
t_, g_ = term("rd-term", [("cd ~", []), ("uv init --no-package shop-orders", ["Initialized project `shop-orders` at `/Users/haneul/shop-orders`"]), ("cd shop-orders", []), ("uv run main.py", ["Using CPython 3.15.3", "Creating virtual environment at: .venv", "Hello from shop-orders!"])],
              900, 220, 924, fs=21, attrs=at(2))
o.append(t_)
o.append(label(900, 220 + g_["h"] + 26, ".venv를 만드는 두 줄은 처음 실행할 때만 나와요. main.py를 고칠 때마다 마지막 명령으로 실행해요.", SUB, 2, size=26, w=924))
o.append(why("uv 0.12부터 uv init은 src 폴더를 만들어요. --no-package를 붙이면 main.py 하나로 시작해요.", 3))
W("ready", o, "터미널과 Git 10강에서 배운 uv로 연습 프로젝트를 만들어요. 홈 폴더에서 uv init --no-package shop-orders를 실행하고, 생긴 shop-orders 폴더를 VS Code로 열어요. 2026년 7월에 나온 uv 0.12부터는 uv init이 main.py 대신 src 폴더에 패키지 구조를 만들어요. 파이썬 17강에서처럼 --no-package를 붙이면 main.py 하나로 시작해요. 이제부터는 장마다 main.py의 내용을 바꾸고 uv run main.py로 실행해요. 왼쪽 목록은 오늘 다시 쓰는 내용과 그 내용을 배운 강의예요. 이 덱의 터미널 출력은 모두 uv 0.14.0과 Python 3.15.3으로 실제로 실행한 결과예요.", ("intro", "들어가기"))

# =====================================================================================
# part 1: why
o = [sec("w-lost")] + head(EB1, "프로그램이 끝나면 리스트에 담은 주문도 사라져요", P1C)
ed, g = ED("wl-ed", "main.py", W_LOST, 96, T, 900, fs=34)
o.append(ed)
t_, tg, ix = TM("wl-t", "w-lost", 1050, T, 774, fs=32)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 2, BL))
o.append(trow(2, tg, ix(1, 0), 2, RED))
o.append(label(1050, tg["top"] + tg["h"] + 24, "다시 실행해도 1건이에요. 앞 주문은 없어졌어요.", RED, 2, size=28, w=774))
# memory picture
MY = int(g["top"] + g["h"] + 60)
o.append(card(96, MY, 900, 250, LINE, CARD, txt("orders 리스트는 프로그램을 실행하는 동안에만 있어요", 28, INK, 700)
              + '<div style="display:flex;flex-direction:row;gap:18px;align-items:center;margin-top:8px">'
              + chip("['스프링노트 2']", BL, "#E5EEF8") + arrow(70) + p(f"font-size:30px;font-weight:700;color:{GRAY}", "실행 끝") + arrow(70)
              + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{GRAY};border:3px dashed {GRAY};border-radius:14px;padding:8px 20px", "(없음)") + '</div>',
              attrs=at(3), pad="26px 30px"))
o.append(caption("프로그램이 끝난 뒤에도 쓸 값은 파일에 저장해요. 3파트에서 다뤄요.", 944, 4))
W("w-lost", o, "주문을 orders 리스트에 추가하고 몇 건인지 출력하는 프로그램이에요. 처음 실행하면 1건이 나와요. 한 번 더 실행하면 2건이 될 것 같지만 이번에도 1건이에요. 변수와 리스트는 프로그램이 끝나면 메모리에서 사라지고, 다시 실행하면 빈 리스트로 시작하기 때문이에요. 어제 받은 주문을 오늘 보려면 파일에 저장해 둬야 해요. 3파트에서 텍스트 파일로, 4파트에서 JSON 파일로 저장해요.", ("p1", "왜 필요한가"))

o = [sec("w-crash")] + head(EB1, "수량 하나가 잘못되면 뒤의 주문도 받지 못해요", P1C)
ed, g = ED("wc-ed", "main.py", W_CRASH, 96, T, 760, fs=32)
o.append(ed)
t_, tg, ix = TM("wc-t", "w-crash", 880, T, 944, fs=24)
o.append(t_)
o.append(lband(1, g, 2, 1, "err"))
o.append(trow(1, tg, len(runs("w-crash")[0]["out"]), 1, RED))
CY = int(max(g["top"] + g["h"], tg["top"] + tg["h"]) + 50)
o.append(label(96, CY, "수량별 실행 결과", SUB, 2, size=28))
STEPS = [("\"2\"", "2 개 접수", GR, "#E6F4EC", "solid"), ("\"두 개\"", "ValueError", RED, K5BG, "solid"), ("\"1\"", "실행 안 됨", GRAY, CARD, "dashed"), ("마지막 줄", "출력 안 됨", GRAY, CARD, "dashed")]
o.append(f'<div{STAGGER(2, 160)} style="position:absolute;left:96px;top:{CY + 56}px;width:1728px;display:flex;flex-direction:row;gap:24px">')
for a_, b_, c_, bg_, ds in STEPS:
    o.append(f'<div style="width:300px;height:150px;box-sizing:border-box;border:3px {ds} {c_};background:{bg_};border-radius:20px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:8px">'
             + p(f"font-family:{MONO if a_.isascii() else SANS};font-size:30px;font-weight:700;color:{INK}", e(a_)) + p(f"font-size:28px;font-weight:700;color:{c_}", e(b_)) + '</div>')
o.append('</div>')
o.append(shake(3, "wc-t"))
o.append(caption("처리하지 않은 오류가 나면 프로그램이 끝나요. 2파트의 try로 고쳐요.", 944, 3))
W("w-crash", o, "고객이 수량을 숫자가 아니라 '두 개'라고 적은 주문이 섞였어요. int()는 '두 개'를 숫자로 바꾸지 못해서 ValueError를 내요. 이 오류를 처리하는 코드가 없으니 프로그램은 그 줄에서 끝나요. 뒤에 있던 수량 1은 정상이지만 받지 못했고, 마지막 줄의 '오늘 주문 끝'도 출력되지 않았어요. 수량이 잘못된 주문만 건너뛰고 나머지를 계속 받으려면 2파트의 try와 except를 써요.")

o = [sec("w-type")] + head(EB1, "함수만 보고는 숫자를 넣어야 하는지 알 수 없어요", P1C)
ed, g = ED("wt-ed", "main.py", W_TYPE, 96, T, 900, fs=30)
o.append(ed)
t_, tg, ix = TM("wt-t", "w-type", 1050, T, 774, fs=30)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 1, GR))
o.append(lband(1, g, 4, 1, "run"))
o.append(trow(2, tg, ix(0, 1), 1, RED))
o.append(lband(2, g, 5, 1, "err"))
o.append(label(1050, tg["top"] + tg["h"] + 24, "문자열 \"4500\"을 두 번 이어 붙였어요", RED, 2, size=28))
o.append(ubox(3, g, 0, "def total(", "price, qty", OR))
o.append(label(96, g["top"] + g["h"] + 40, "price에 숫자를 넣으라는 표시가 없어요", OR, 3, size=30))
o.append(caption("받을 값의 타입은 타입 힌트로 적어요. 5파트에서 다뤄요.", 944, 4))
W("w-type", o, "total은 가격과 수량을 곱하는 함수예요. 숫자 4500을 넣으면 9000이 나와요. 그런데 파일에서 읽은 값은 문자열이라, 가격으로 \"4500\"이 들어오면 45004500이 나와요. 파이썬에서 문자열에 2를 곱하면 같은 문자열을 두 번 이어 붙이기 때문이에요. 오류가 나지 않으니 9,000원짜리 주문이 45,004,500원으로 계산된 채 넘어가요. 함수의 첫 줄에는 price에 숫자를 넣으라는 표시가 없어요. 5파트에서 타입 힌트를 배우면 price: int처럼 적어 둘 수 있어요.")

o = [sec("w-big")] + head(EB1, "문제마다 쓰는 문법과 배우는 파트", P1C)
PB = [("주문이 사라져요", "파일과 JSON", "open, json.dump, json.load", "3·4파트", FILE_C, FILE_BG),
      ("오류 하나에 멈춰요", "try와 except", "try, except, finally, raise", "2파트", TRY, "#E5EEF8"),
      ("넣을 값의 타입을 몰라요", "타입 힌트", "price: int, -> int", "5파트", HINT, HINT_BG)]
for i, (prob, tool, kw, part, c_, bg_) in enumerate(PB):
    y = T + 10 + i * 140
    o.append(f'<div{at(1 + i)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:120px;display:flex;flex-direction:row;align-items:center;gap:28px">'
             + p(f"width:470px;flex:none;font-size:34px;font-weight:700;color:{SUB}", e(prob)) + arrow(80, c_)
             + f'<div style="width:880px;height:110px;box-sizing:border-box;background:{bg_};border:3px solid {c_};border-radius:20px;display:flex;flex-direction:row;align-items:center;gap:26px;padding:0 30px">'
             + p(f"width:270px;flex:none;font-size:36px;font-weight:900;color:{c_}", e(tool)) + p(f"flex:1;font-family:{MONO};font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(kw)) + '</div>'
             + p(f"font-size:28px;font-weight:700;color:{GRAY};white-space:nowrap", e(part)) + '</div>')
FY = 716
o.append(label(96, FY - 56, "FastAPI 서버가 주문 하나를 받는 순서", INK, 4, size=30))
FL = [("요청", '{"product": "볼펜",\n "qty": 2}', FILE_C), ("함수", "def add_order(\n  order: Order)", HINT), ("잘못된 값", "오류 응답\n(예외)", TRY), ("저장", "orders.json", FILE_C)]
for i, (a_, b_, c_) in enumerate(FL):
    x = 96 + i * 444
    o.append(f'<div{at(4)}{DELAY(i * 150)} style="position:absolute;left:{x}px;top:{FY}px;width:380px;height:200px;box-sizing:border-box;background:{CARD};border:3px solid {c_};border-radius:20px;display:flex;flex-direction:column;justify-content:center;gap:10px;padding:0 26px">'
             + p(f"font-size:26px;font-weight:700;color:{c_}", e(a_)) + p(f"font-family:{MONO if b_.isascii() else SANS};font-size:24px;font-weight:700;line-height:1.35;color:{INK};white-space:pre", e(b_)) + '</div>')
    if i < 3:
        o.append(harrow(x + 388, FY + 85, 48, "#C9CED8", WIPE(4) + DELAY(i * 150 + 100)))
W("w-big", o, "앞에서 본 문제 세 가지와, 각각을 고칠 때 쓰는 문법이에요. 사라지는 주문은 파일과 JSON으로, 오류 하나에 멈추는 문제는 try와 except로, 넣을 값의 타입을 알 수 없는 문제는 타입 힌트로 풀어요. 파일을 읽을 때 파일이 없어서 나는 오류도 처리해야 하니 try와 except를 먼저 배워요. 아래는 FastAPI 서버가 주문 하나를 받는 순서예요. JSON 요청이 들어오면 함수가 주문을 order로 받아요. 콜론 뒤의 Order는 product와 qty의 타입을 적어 둔 클래스이고, 클래스에 타입을 적는 방법은 5파트에서 봐요. 값이 잘못됐으면 오류로 응답하고, 정상이면 주문을 저장해요.")

# =====================================================================================
# part 2: try / except
o = [sec("t-min")] + head(EB2, "try에서 오류가 나면 except를 실행하고 계속 진행해요", TRY)
ed, g = ED("tm-ed", "main.py", T_MIN, 96, T, 980, fs=30)
o.append(ed)
t_, tg, ix = TM("tm-t", "t-min", 1130, T, 694, fs=28)
o.append(t_)
o.append(ibox(1, g, 4, 2, 3, TRY))
o.append(label(g["left"] + g["w"] - 260, gtop(g, 2) + 6, "try 블록", TRY, 1, size=26))
o.append(ibox(2, g, 4, 4, 5, EXC))
o.append(label(g["left"] + g["w"] - 260, gtop(g, 4) + 6, "except 블록", EXC, 2, size=26))
o.append(trow(2, tg, ix(0, 1), 1, EXC))
o.append(trow(3, tg, ix(0, 2), 2, GR))
o.append(label(1130, tg["top"] + tg["h"] + 24, "멈추지 않고 다음 주문을 받았어요", GR, 3, size=28))
o.append(why("수량 하나가 잘못돼도 나머지 주문은 그대로 받을 수 있어요.", 4))
W("t-min", o, "1파트에서 멈췄던 코드를 고쳤어요. 오류가 날 수 있는 줄을 try: 아래에 4칸 들여 쓰고, 오류가 났을 때 실행할 줄을 except ValueError: 아래에 적어요. 파이썬 6강의 if처럼 콜론과 들여쓰기로 블록을 만들어요. ValueError는 int()에 숫자로 바꿀 수 없는 문자열을 넣었을 때 나는 오류예요. '두 개'에서 이 오류가 나면 except 블록이 실행되어 안내가 나오고, 반복은 다음 수량으로 넘어가요. 그래서 1개 주문도 받고 마지막 줄도 출력했어요.", ("p2", "try와 except"))

o = [sec("t-flow")] + head(EB2, "오류가 났을 때와 나지 않았을 때 실행되는 줄", TRY)
CWD = 846
for k, (sc, v, ttl, col) in enumerate([("t-flow-bad", "두 개", "int(\"두 개\")에서 오류가 날 때", RED), ("t-flow-ok", "2", "int(\"2\")라서 오류가 없을 때", GR)]):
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
W("t-flow", o, "같은 코드에 다른 값을 넣고 실행되는 줄을 비교해요. 왼쪽은 int('두 개')에서 오류가 난 경우예요. 1번을 출력한 다음 줄에서 오류가 나서, 그 아래의 2번은 건너뛰고 except 블록의 3번을 출력해요. 오른쪽은 int('2')라서 오류가 없으니 try 블록을 끝까지 실행해 1번과 2번을 출력하고 except 블록은 건너뛰어요. 4번은 두 경우에 모두 출력돼요. 초록은 실행한 줄, 빨강은 오류가 난 줄, 회색은 건너뛴 줄이에요.")

o = [sec("t-kind")] + head(EB2, "except ValueError는 ValueError만 처리해요", TRY)
ed, g = ED("tk-ed", "main.py", T_KIND, 96, T, 900, fs=30)
o.append(ed)
t_, tg, ix = TM("tk-t", "t-kind", 96, int(g["top"] + g["h"] + 26), 1728, fs=26, attrs=at(2))
o.append(t_)
o.append(lband(1, g, 3, 1, "err"))
o.append(ubox(1, g, 4, "except ", "ValueError", EXC))
o.append(trow(2, tg, ix(0, 4), 1, RED))
o.append(label(96 + 520, gtop(tg, ix(0, 4)) + 2, "← KeyError라서 처리하지 못하고 멈췄어요", "#FF8A80", 2, size=26))
KX = 1060
o.append(label(KX, T - 6, "자주 나오는 오류 이름", SUB, 3, size=28))
KINDS = [("ValueError", "숫자로 못 바꿔요", "int(\"두 개\")"), ("KeyError", "딕셔너리에 없는 키", "prices[\"필통\"]"), ("ZeroDivisionError", "0으로 나눴어요", "9000 / 0"), ("FileNotFoundError", "파일이 없어요", "3파트")]
o.append(f'<div{STAGGER(3, 100)} style="position:absolute;left:{KX}px;top:{T + 44}px;width:764px;display:flex;flex-direction:column">')
for a_, b_, c_ in KINDS:
    o.append(f'<div style="height:76px;box-sizing:border-box;border-bottom:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:20px">'
             + p(f"width:300px;flex:none;font-family:{MONO};font-size:26px;font-weight:700;color:{RED}", e(a_)) + p(f"flex:1;font-size:25px;color:{INK}", e(b_)) + p(f"font-family:{MONO if c_.isascii() else SANS};font-size:23px;color:{SUB};white-space:nowrap", e(c_)) + '</div>')
o.append('</div>')
W("t-kind", o, "except 뒤에는 처리할 오류의 종류를 적어요. 이 코드에서 int('2')는 숫자로 바뀌었지만, 가격표에 없는 필통의 가격을 꺼내다가 KeyError가 났어요. except ValueError는 KeyError를 처리하지 않으니 프로그램이 멈췄어요. 오류의 종류는 마지막 줄의 콜론 앞에 나와요. 오른쪽에는 자주 나오는 오류 네 가지를 모았어요. 처리할 종류를 정확히 적어 두면, 예상하지 못한 오류가 났을 때 프로그램이 멈추고 메시지가 나와서 원인을 찾을 수 있어요.")

o = [sec("t-many")] + head(EB2, "오류 종류마다 except를 두고, as e로 설명을 꺼내요", TRY)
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
o.append(label(RX, T + 64, "오류가 e에 담겨요. print(e)로 오류 설명을 출력해요", INK, 4, size=28, w=600))
o.append(card(RX, T + 190, 604, 250, EXC, "#F7EEDD", mono("ValueError", 26, RED) + txt("invalid literal for int()\nwith base 10: '두 개'", 24, INK, 500, "white-space:pre") + txt("KeyError → '필통'", 24, INK, 700, "font-family:" + MONO), attrs=at(4)))
o.append(chunk(g, 5, "    except ValueError ", "as e", EXC, 4, "#F7EEDD"))
o.append(chunk(g, 7, "    except KeyError ", "as e", EXC, 4, "#F7EEDD"))
W("t-many", o, "try 하나에 except를 여러 개 둘 수 있어요. 오류가 나면 파이썬은 위에서부터 종류가 맞는 except를 찾아 하나만 실행해요. 볼펜 2개는 오류가 없어서 금액이 나와요. 수량이 '두 개'이면 ValueError라서 첫 번째 except를, 가격표에 없는 필통은 KeyError라서 두 번째 except를 실행해요. except ValueError 뒤에 as e를 적으면 그 오류가 e에 담겨요. print(e)로 출력하면 오류 메시지에서 콜론 뒤에 있던 설명이 나와요. 안내에 이 설명을 함께 출력하면 어떤 값 때문에 오류가 났는지 알 수 있어요.")

o = [sec("t-finally")] + head(EB2, "finally 블록은 오류가 나도, 나지 않아도 실행돼요", TRY)
ed, g = ED("tn-ed", "main.py", T_FINALLY, 96, T, 900, fs=26)
o.append(ed)
o.append(ibox(1, g, 4, 9, 9, FIN))
o.append(label(g["left"] + g["w"] - 220, gtop(g, 9) + 3, "finally 블록", FIN, 1, size=24))


def short_file(out):
    """Folds the File lines of a traceback into one gray line (the slide is about the lines around it)."""
    k = out.index("Traceback (most recent call last):")
    return out[:k + 1] + ["  ⋮ (File 줄은 생략했어요)", out[-1]]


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
o.append(label(1040, QY, "finally를 빼면 필통을 받을 때도 기록이 남을까요?", INK, 5, size=26))
OFF = runs("t-finally-off")[0]
t2, tg2 = term("tn-t2", [(OFF["cmd"], ["⋮ (앞의 네 줄은 같아요)"] + short_file(OFF["out"])[4:])], 1040, QY + 50, 784, fs=24, attrs=at(6))
o.append(t2)
o.append(label(1040 + 540, gtop(tg2, 2) + 1, "← 기록 없이 멈춰요", "#F2A9A9", 6, size=22))
o.append(label(96, int(g["top"] + g["h"] + 20), "finally를 뺄 때는 9, 10줄을 try와 같은 들여쓰기의 print 한 줄로 바꿔요", SUB, 5, size=24))
o.append(caption("처리하지 않은 오류로 멈출 때도 실행돼요. 파일 닫기처럼 꼭 해야 하는 일을 적어요.", 944, 7))
W("t-finally", o, "finally: 블록은 try가 끝까지 실행됐을 때도, except로 넘어갔을 때도 실행돼요. 볼펜 2개는 try를 끝낸 뒤에, '두 개'는 except를 실행한 뒤에 finally를 실행해요. 필통은 가격표에 없어서 KeyError가 나는데, 이 오류를 처리하는 except가 없어요. 이때도 finally가 먼저 실행되고, 그다음에 프로그램이 멈춰요. 아래 터미널을 보여 주기 전에, finally를 빼면 필통에서도 기록이 남을지 물어보세요. 아래 결과처럼 기록 없이 바로 멈춰요. 자바스크립트 10강의 finally와 하는 일이 같아요. 3파트에서 배울 with를 쓰면 파일을 닫는 코드는 finally에 적지 않아도 돼요.")

o = [sec("t-raise")] + head(EB2, "규칙에 어긋난 값이 오면 raise로 오류를 내요", TRY)
ed, g = ED("tr-ed", "main.py", T_RAISE, 96, T, 860, fs=27)
o.append(ed)
t_, tg, ix = TM("tr-t", "t-raise", 990, T, 834, fs=26)
o.append(t_)
o.append(lband(1, g, 2, 1, "err"))
o.append(chunk(g, 2, "        ", "raise", RAI, 1, K5BG))
o.append(trow(2, tg, ix(0, 1), 2, EXC))
o.append(label(990, tg["top"] + tg["h"] + 18, "0과 -3은 except에서 처리했어요", EXC, 2, size=26))
t2, tg2, ix2 = TM("tr-t2", "t-raise-bare", 990, int(tg["top"] + tg["h"] + 130), 834, fs=22, attrs=at(3))
o.append(label(990, tg2["top"] - 46, "try 없이 print(check_qty(0))만 실행하면", SUB, 3, size=26))
o.append(t2)
o.append(trow(3, tg2, len(runs("t-raise-bare")[0]["out"]), 1, RED))
W("t-raise", o, "수량 0이나 -3은 숫자라서 int()에서 오류가 나지 않아요. 하지만 주문 수량으로는 쓸 수 없는 값이니 raise로 직접 오류를 내요. 파이썬 19강에서 잠깐 본 문법이에요. raise ValueError('설명')을 실행하면 함수는 그 줄에서 끝나고, 오류는 함수를 호출한 곳으로 전달돼요. 호출한 곳에 try와 except가 있으면 거기에서 처리해서 '접수 안 함' 뒤에 설명을 출력해요. 아래 터미널처럼 try 없이 호출하면 raise에 적은 설명이 오류 마지막 줄에 나오고 프로그램이 멈춰요. 자바스크립트에서는 throw new Error로 같은 일을 했어요.")

o = [sec("t-compare")] + head(EB2, "자바스크립트의 try...catch와 비교", TRY)
o.append(compare_table(96, T + 10, 1728, ["하는 일", "자바스크립트 (10강)", "파이썬"],
                       [("시도할 코드", "try { ... }", "try:"), ("오류 처리", "catch (error) { ... }", "except ValueError as e:"), ("처리하는 종류", "모든 오류", "except 뒤에 적은 종류만"),
                        ("오류 설명", "error.message", "print(e)"), ("항상 실행", "finally { ... }", "finally:"), ("오류 내기", "throw new Error(\"...\")", "raise ValueError(\"...\")")],
                       [300, 640, 740], [GRAY, JS_C, TRY], order0=1, rh=96, fs=29))
o.append(caption("미리 확인할 수 있으면 if, 실행해 봐야 알 수 있으면 try를 써요.", 944, 7))
W("t-compare", o, "자바스크립트 10강에서 배운 문법과 나란히 놓았어요. 파이썬은 중괄호 대신 콜론과 들여쓰기로 블록을 만들고, catch 대신 except, throw 대신 raise를 써요. 처리하는 범위도 달라요. 자바스크립트의 catch는 모든 오류를 처리하지만, 파이썬의 except는 뒤에 적은 종류만 처리해요. if와 try를 고르는 기준은 두 언어가 같아요. 수량이 1보다 작은지처럼 미리 확인할 수 있는 조건은 if로, 문자열을 숫자로 바꿀 수 있는지처럼 실행해 봐야 아는 일은 try로 처리해요.")

# =====================================================================================
# part 3: files
o = [sec("f-write")] + head(EB3, "open으로 파일을 열고 write로 내용을 적어요", FILE_C)
ed, g = ED("fw-ed", "main.py", F_WRITE, 96, T, 1100, fs=30, color=FILE_C)
o.append(ed)
t_, tg, ix = TM("fw-t", "f-write", 96, int(g["top"] + g["h"] + 26), 1100, fs=28)
o.append(t_)
FV = L(fil("f-write", "orders.txt"))
ed2, g2 = ED("fw-file", "orders.txt", FV, 1250, T + 70, 574, fs=32, color=FILE_C, attrs=at(3))
o.append(label(1250, T + 10, "새로 생긴 파일", FILE_C, 3, size=28))
o.append(ed2)
o.append(lband(1, g, 1, 2, "mark"))
o.append(label(1250, T + 70 + g2["h"] + 30, "\\n을 적은 자리에서 줄이 바뀌어요.", SUB, 2, size=26, w=574))
o.append(trow(3, tg, ix(1, 0), 2, FILE_C))
o.append(why("파일에 저장하면 프로그램이 끝난 뒤에도 내용이 남아요.", 4))
W("f-write", o, "with open('orders.txt', 'w', encoding='utf-8') as f:는 orders.txt를 쓰기용으로 열어 f라는 변수에 담아요. 그 아래에 들여 쓴 줄에서 f.write로 내용을 적어요. print와 달리 write는 줄을 바꾸지 않아서 줄 끝에 \\n을 직접 적어야 해요. 실행하면 폴더에 orders.txt가 생기고 안에 두 줄이 들어 있어요. 터미널과 Git 1강에서 배운 cat으로 내용을 확인했고, VS Code 탐색기에서 파일을 열어도 같은 내용이 보여요.", ("p3", "파일 읽고 쓰기"))

o = [sec("f-open")] + head(EB3, "open에 넣는 파일 이름, 여는 방법, 인코딩", FILE_C)
CODE = 'open("orders.txt", "w", encoding="utf-8")'
o.append(p(f"position:absolute;left:96px;top:{T + 30}px;font-family:{MONO};font-size:50px;font-weight:700;white-space:pre;color:{INK}", e(CODE)))
cw = 50 * 0.6
parts_ = [("orders.txt", 'open("', FILE_C, "파일 이름", "실행한 폴더에서 찾아요"), ("\"w\"", 'open("orders.txt", ', EXC, "여는 방법", "아래 세 가지"), ('encoding="utf-8"', 'open("orders.txt", "w", ', HINT, "인코딩", "한글이 깨지지 않게")]
for k, (s, pre, c_, nm, d_) in enumerate(parts_):
    x0 = 96 + len(pre) * cw
    o.append(underline(k + 1, int(x0), int(x0 + len(s) * cw), T + 30 + 72, c_, 6))
    o.append(f'<div{at(k + 1, "fade")} style="position:absolute;left:{x0:.0f}px;top:{T + 130}px;display:flex;flex-direction:column;gap:4px">'
             + p(f"font-size:30px;font-weight:700;color:{c_};white-space:nowrap", e(nm)) + p(f"font-size:24px;color:{SUB};white-space:nowrap", e(d_)) + '</div>')
MY_ = T + 290
o.append(label(96, MY_, "여는 방법 세 가지", SUB, 4, size=28))
MODES = [('"w"', "쓰기", "파일을 비우고 새로 적어요", RED), ('"a"', "이어 쓰기", "있던 내용 끝에 이어서 적어요", GR), ('"r"', "읽기", "읽기만 해요. 여는 방법을 적지 않으면 \"r\"로 열려요", BL)]
o.append(f'<div{STAGGER(4, 120)} style="position:absolute;left:96px;top:{MY_ + 50}px;width:1728px;display:flex;flex-direction:column">')
for a_, b_, c_, col in MODES:
    o.append(f'<div style="height:104px;display:flex;flex-direction:row;align-items:center;gap:36px;border-bottom:2px solid {LINE}">'
             + p(f"width:120px;flex:none;font-family:{MONO};font-size:42px;font-weight:700;color:{col}", e(a_)) + p(f"width:160px;flex:none;font-size:34px;font-weight:700;color:{INK}", e(b_)) + p(f"font-size:30px;color:{SUB}", e(c_)) + '</div>')
o.append('</div>')
o.append(why("encoding을 생략하면 한국어 Windows의 Python 3.14 이하에서 한글이 깨질 수 있어요.", 5))
W("f-open", o, "open에는 세 가지를 넣어요. 첫 번째는 파일 이름이에요. 이름만 적으면 uv run을 실행한 폴더에서 찾아요. 두 번째는 여는 방법이에요. 'w'는 파일을 비우고 새로 쓰고, 'a'는 있던 내용 끝에 이어 쓰고, 'r'은 읽기만 해요. 적지 않으면 'r'이에요. 세 번째 encoding은 문자를 컴퓨터에 저장할 때 어떤 숫자로 바꿀지 정한 규칙이에요. HTML과 CSS 1강에서 본 UTF-8을 여기서도 써요. Python 3.15부터는 encoding을 적지 않아도 UTF-8이지만, 3.14 이하의 한국어 Windows는 cp949로 읽고 써서 한글이 깨질 수 있어요. 공식 문서에서도 인코딩을 항상 적으라고 권해요.")

o = [sec("f-with")] + head(EB3, "with 블록이 끝나면 파일이 자동으로 닫혀요", FILE_C)
ed, g = ED("fh-ed", "main.py", F_WRITE, 96, T, 1100, fs=32, color=FILE_C)
o.append(ed)
o.append(ibox(1, g, 4, 1, 2, FILE_C))
o.append(label(96 + 1100 + 30, gtop(g, 1) + 10, "← 이 블록에서만 열려 있어요", FILE_C, 1, size=28))
o.append(lband(2, g, 3, 1, "mark"))
o.append(label(96 + 1100 + 30, gtop(g, 3) + 4, "← 이 줄에서는 이미 닫혔어요", BL, 2, size=28))
SY = int(g["top"] + g["h"] + 60)
STP = [("열기", "open(...)이 파일을 열어요", FILE_C), ("쓰기", "들여 쓴 줄을 실행해요", GR), ("닫기", "블록이 끝나면 저절로 닫혀요", FIN)]
for i, (a_, b_, c_) in enumerate(STP):
    x = 96 + i * 590
    o.append(f'<div{at(3)}{DELAY(i * 150)} style="position:absolute;left:{x}px;top:{SY}px;width:540px;height:150px;box-sizing:border-box;border-top:5px solid {c_};padding-top:18px;display:flex;flex-direction:column;gap:8px">'
             + p(f"font-size:34px;font-weight:900;color:{c_}", f"{i + 1}. {e(a_)}") + p(f"font-size:27px;color:{INK}", e(b_)) + '</div>')
o.append(caption("SQL 9강의 with psycopg.connect(...) as conn:도 블록이 끝날 때 연결을 닫았어요.", 944, 4))
W("f-with", o, "파일은 다 쓴 뒤에 닫아야 해요. 닫지 않으면 write로 적은 내용 일부가 파일에 저장되지 않을 수 있어요. with로 열면 블록이 끝날 때 파이썬이 파일을 닫아 줘요. 블록 안에서 오류가 나도 닫아요. 화면에서는 두 write 줄까지 파일이 열려 있고, 들여쓰기가 끝난 print 줄에서는 이미 닫혀 있어요. SQL 9강에서 psycopg로 데이터베이스에 연결할 때도 with로 연결을 닫았어요. 닫힌 파일에 f.write를 호출하면 나는 오류는 6파트에서 봐요.")

o = [sec("f-modes")] + head(EB3, "\"a\"로 열면 실행할 때마다 한 줄씩 추가돼요", FILE_C)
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
    o.append(label(96, g["top"] + g["h"] + 20, "열 때마다 비워서 한 줄만 남아요" if k == 0 else "끝에 이어 적어서 두 줄이 됐어요", col, k + 1, size=30))
o.append(label(96, 940, "\"a\"는 orders.txt를 지우고 실행한 결과예요. 파일이 남아 있으면 그 내용 뒤에 이어 적혀요.", GRAY, 2, size=28))
W("f-modes", o, "여는 방법만 바꾼 두 코드를 두 번씩 실행했어요. 위의 'w'는 열 때마다 파일을 비우니 두 번 실행해도 한 줄만 남아요. 아래의 'a'는 있던 내용 끝에 이어 적어서 두 줄이 됐어요. 주문을 계속 모으려면 'a'로 열어야 해요. 1파트와 달리 프로그램을 다시 실행해도 앞 주문이 남아 있어요. 다만 'a'로 연 파일은 읽을 수 없어서, 주문이 몇 건인지 세려면 파일을 읽기용으로 다시 열어야 해요.")

o = [sec("f-read")] + head(EB3, "for로 한 줄씩 읽고 strip과 split으로 나눠요", FILE_C)
ed0, g0 = ED("fr-file", "orders.txt", L(ORD_TXT), 96, T, 400, fs=28, color=FILE_C)
o.append(ed0)
ed, g = ED("fr-ed", "main.py", F_LINES_RAW, 526, T, 900, fs=26, color=FILE_C)
o.append(ed)
t_, tg, ix = TM("fr-t", "f-lines-raw", 1456, T, 368, fs=26)
o.append(t_)
o.append(label(1456, tg["top"] + tg["h"] + 14, "빈 줄이 함께 나와요", RED, 1, size=26))
for j in (1, 3):
    o.append(trow(1, tg, ix(0, j), 1, RED))
ed2, g2 = ED("fr-ed2", "main.py", F_LINES, 526, int(max(g["top"] + g["h"], tg["top"] + tg["h"]) + 80), 900, fs=26, color=FILE_C, attrs=at(2))
o.append(ed2)
t2, tg2, ix2 = TM("fr-t2", "f-lines", 1456, int(g2["top"]), 368, fs=26, attrs=at(2))
o.append(t2)
o.append(chunk(g2, 2, "        product, qty = line", ".strip()", FILE_C, 3, FILE_BG))
o.append(chunk(g2, 2, "        product, qty = line.strip()", ".split()", BL, 4, "#E5EEF8"))
o.append(label(96, g0["top"] + g0["h"] + 30, "줄마다 끝에 \\n이 있어요", SUB, 1, size=26, w=400))
o.append(label(96, g2["top"] + 10, ".strip()\n앞뒤 빈칸과 \\n 없애기", FILE_C, 3, size=28, w=400, extra=' data-wrap="1"').replace("white-space:nowrap;", "white-space:pre-line;"))
o.append(label(96, g2["top"] + 110, ".split()\n빈칸에서 나누기 (파이썬 2강)", BL, 4, size=28, w=400).replace("white-space:nowrap;", "white-space:pre-line;"))
W("f-read", o, "읽을 때는 여는 방법을 생략해요. f.read()는 파일 전체를 문자열 하나로 읽고, for line in f:는 한 줄씩 읽어요. 위 코드처럼 line을 그대로 출력하면 사이에 빈 줄이 함께 나와요. 줄 끝에 \\n이 있는데 print도 줄을 바꾸기 때문이에요. 아래 코드에서는 파이썬 18강에서 쓴 strip()으로 앞뒤의 빈칸과 \\n을 없애고, 2강에서 배운 split()으로 빈칸에서 나눠요. 나눈 값은 product와 qty에 하나씩 담겨요. qty는 아직 문자열이라서 계산에 쓰려면 int()로 바꿔요.")

o = [sec("f-notfound")] + head(EB3, "파일이 없어서 나는 FileNotFoundError 처리하기", FILE_C)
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
o.append(label(1200, tg["top"] + tg["h"] + 20, "빈 문자열로 시작해요", EXC, 3, size=26))
o.append(label(96, 940, "앞에서 만든 orders.txt를 먼저 지워요. 파일이 남아 있으면 이 오류가 나지 않아요.", GRAY, 3, size=28))
W("f-notfound", o, "주문을 한 번도 받지 않았다면 orders.txt가 아직 없어요. 없는 파일을 읽으려고 열면 FileNotFoundError가 나고 프로그램이 멈춰요. 프로그램을 처음 실행할 때는 파일이 없는 것이 정상이에요. 그래서 except FileNotFoundError로 처리하고 빈 문자열로 시작하게 했어요. 4파트에서는 같은 방법으로 JSON 파일이 없을 때 빈 리스트로 시작해요.")

# =====================================================================================
# part 4: JSON
o = [sec("j-why")] + head(EB4, "str()로 저장한 딕셔너리는 다시 읽으면 문자열이에요", JS_C)
ed, g = ED("jw-ed", "main.py", J_WHY, 96, T, 1060, fs=26, color=JS_C)
o.append(ed)
t_, tg, ix = TM("jw-t", "j-why", 96, int(g["top"] + g["h"] + 24), 1728, fs=24, attrs=at(2))
o.append(t_)
o.append(chunk(g, 2, "    f.write(", "str(order)", JS_C, 1, JS_BG))
o.append(trow(2, tg, ix(0, 0), 1, BL))
o.append(label(96 + 560, gtop(tg, ix(0, 0)) + 2, "← 딕셔너리처럼 보이지만 문자열이에요", "#8FB4F2", 2, size=26))
o.append(lband(3, g, 7, 1, "err"))
o.append(trow(3, tg, len(runs("j-why")[0]["out"]), 1, RED))
o.append(label(1200, T + 20, "리스트와 딕셔너리로 다시 읽으려면 JSON 형식으로 저장해요.", INK, 4, size=34, w=624))
o.append(label(1200, T + 180, "자바스크립트 7강에서 쓴 형식이에요. 파이썬에서는 json 모듈로 다뤄요.", SUB, 4, size=28, w=624))
W("j-why", o, "주문 하나를 딕셔너리로 만들고 str()로 바꿔 파일에 저장했어요. 다시 읽어서 출력하면 딕셔너리처럼 보이지만, read()는 항상 문자열을 반환해요. 문자열에서는 키로 값을 꺼낼 수 없어서 back['product']에서 TypeError가 나요. 파일에 저장한 뒤에도 리스트와 딕셔너리로 다시 읽으려면 정해진 형식으로 저장해야 해요. 자바스크립트 7강에서 배운 JSON이 그런 형식이고, 파이썬에서는 json 모듈로 다뤄요.", ("p4", "JSON 파일"))

o = [sec("j-dump")] + head(EB4, "json.dump로 리스트와 딕셔너리를 JSON 파일에 저장해요", JS_C)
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
ARGS = [("orders, f", "저장할 값과 저장할 파일", JS_C, 2), ("ensure_ascii=False", "한글을 그대로 적어요", HINT, 3), ("indent=2", "줄을 나누고 두 칸씩 들여 써요", BL, 4)]
for i, (a_, b_, c_, od) in enumerate(ARGS):
    o.append(f'<div{at(od, "fade")} style="position:absolute;left:96px;top:{AY_ + i * 74}px;width:1100px;height:64px;display:flex;flex-direction:row;align-items:center;gap:26px">'
             + p(f"width:400px;flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{c_}", e(a_)) + p(f"font-size:28px;color:{INK}", e(b_)) + '</div>')
plain = fil("j-dump-plain", "orders.json")
o.append(label(1250, g2["top"] + g2["h"] + 30, "두 옵션을 빼면 한 줄로 저장되고, 한글은 \\u로 시작하는 코드로 바뀌어요", SUB, 3, size=24, w=574))
o.append(p(f"position:absolute;left:1250px;top:{g2['top'] + g2['h'] + 110:.0f}px;width:574px;font-family:{MONO};font-size:19px;line-height:1.4;color:{SUB};word-break:break-all", e(plain), at(3, "fade")))
W("j-dump", o, "파이썬 17강에서 배운 import로 json 모듈을 가져와요. 쓰기용으로 연 파일에 json.dump(orders, f, ...)를 실행하면 리스트와 딕셔너리가 JSON 형식으로 저장돼요. 첫 번째 인자는 저장할 값, 두 번째 인자는 저장할 파일이에요. ensure_ascii=False를 넣으면 한글이 그대로 저장돼요. 빼면 한글이 \\uc2a4처럼 \\u로 시작하는 코드로 바뀌는데, 다시 읽으면 같은 값이지만 파일을 열어 봐서는 내용을 알 수 없어요. indent=2는 줄을 나누고 두 칸씩 들여 써요. 오른쪽 아래는 두 옵션을 모두 뺐을 때 저장된 파일이에요.")

o = [sec("j-load")] + head(EB4, "json.load로 읽으면 다시 리스트와 딕셔너리예요", JS_C)
ed0, g0 = ED("jl-file", "orders.json", L(fil("j-dump", "orders.json")), 96, T, 520, fs=26, color=JS_C)
o.append(ed0)
ed, g = ED("jl-ed", "main.py", J_LOAD, 660, T, 1164, fs=26, color=JS_C)
o.append(ed)
t_, tg, ix = TM("jl-t", "j-load", 660, int(g["top"] + g["h"] + 26), 1164, fs=28)
o.append(t_)
o.append(ubox(1, g, 3, "    orders = ", "json.load(f)", JS_C))
o.append(trow(1, tg, ix(0, 0), 1, BL))
o.append(label(660 + 520, gtop(tg, ix(0, 0)) + 2, "← 저장할 때와 같은 리스트예요", "#8FB4F2", 1, size=26))
o.append(trow(2, tg, ix(0, 1), 1, GR))
o.append(lband(2, g, 5, 1, "run"))
o.append(trow(3, tg, ix(0, 2), 1, GR))
o.append(lband(3, g, 6, 1, "run"))
W("j-load", o, "읽기용으로 연 파일을 json.load(f)에 넣으면 JSON을 파이썬 값으로 바꿔서 반환해요. type을 출력하면 list가 나와요. 그래서 orders[1]['product']처럼 번호와 키로 값을 꺼낼 수 있어요. 마지막 줄에서는 파이썬 12강에서 배운 컴프리헨션으로 수량만 모아 sum에 넣었어요. JSON의 큰따옴표 문자열은 파이썬의 str, 정수는 int, 대괄호는 list, 중괄호는 dict가 돼요.")

o = [sec("j-compare")] + head(EB4, "파일 없이 문자열로 바꿀 때는 dumps와 loads", JS_C)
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
                       [("값을 JSON 문자열로", "JSON.stringify(값)", "json.dumps(값)"), ("JSON 문자열을 값으로", "JSON.parse(문자열)", "json.loads(문자열)"), ("파일에 쓰기", "fs.writeFileSync(이름, 문자열)", "json.dump(값, f)"), ("파일에서 읽기", "fs.readFileSync(이름, \"utf8\")", "json.load(f)")],
                       [380, 640, 640], [GRAY, JS_C, BL], order0=3, rh=76, fs=27))
W("j-compare", o, "json.dumps는 값을 JSON 문자열로 바꿔 반환하고, json.loads는 JSON 문자열을 파이썬 값으로 바꿔요. 이름 끝의 s는 string의 s예요. 웹의 요청과 응답에는 이런 JSON 문자열이 들어 있어요. FastAPI를 쓰면 요청과 응답을 FastAPI가 바꿔 줘서 dumps와 loads를 직접 호출할 일은 많지 않아요. 표에서는 자바스크립트 7강에서 배운 함수와 비교해요. 자바스크립트는 문자열로 바꾼 뒤 파일에 쓰지만, 파이썬의 dump와 load는 파일에 바로 저장하고 읽어요.")

o = [sec("j-cycle")] + head(EB4, "읽고 추가한 뒤 다시 저장하면 앞 주문이 남아요", JS_C)
ed, g = ED("jy-ed", "main.py", J_CYCLE, 96, T, 1060, fs=24, color=JS_C)
o.append(ed)
t_, tg, ix = TM("jy-t", "j-cycle", 1420, T, 404, fs=28)
o.append(t_)
STG = [(2, 6, "1. 읽기\n(없으면 [])", EXC), (8, 8, "2. 추가하기", GR), (10, 11, "3. 다시 저장하기", JS_C)]
for k, (a_, b_, nm, c_) in enumerate(STG):
    o.append(tint(k + 1, g, a_, b_ - a_ + 1, c_))
    o.append(label(g["left"] + g["w"] + 16, gtop(g, a_) + 2, nm, c_, k + 1, size=24, w=230))
o.append(trow(4, tg, ix(0, 0), 1, GR))
o.append(trow(4, tg, ix(1, 0), 1, GR))
o.append(trow(4, tg, ix(2, 0), 1, GR))
o.append(p(f"position:absolute;left:1420px;top:{tg['top'] + tg['h'] + 30:.0f}px;font-size:64px;font-weight:900;color:{GR}", "3", COUNT(4)))
o.append(label(1480, tg["top"] + tg["h"] + 52, "건이 저장됐어요", GR, 4, size=30))
o.append(label(96, 940, "앞에서 만든 orders.json을 먼저 지워요. 파일이 남아 있으면 저장된 건수에 이어서 늘어나요.", GRAY, 4, size=28))
W("j-cycle", o, "1파트에서 사라졌던 주문을 JSON 파일에 남겨요. 먼저 orders.json을 읽어요. 처음 실행하면 파일이 없으니 FileNotFoundError를 처리하고 빈 리스트로 시작해요. 다음으로 새 주문을 append로 추가하고, 마지막에 'w'로 열어 리스트 전체를 다시 저장해요. 'w'는 파일을 비우지만, 앞에서 읽은 주문이 orders에 모두 들어 있어서 사라지지 않아요. 세 번 실행하면 1건, 2건, 3건으로 늘어요. 6파트의 주문 접수 프로그램도 이 순서로 저장해요.")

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
o.append(label(420, LY + 4, "price에는 정수를 넣어요", INK, 1, size=30))
o.append(label(96, LY + 80, "-> int", BL, 2, size=36).replace("font-weight:700", "font-weight:700;font-family:" + MONO))
o.append(label(420, LY + 84, "이 함수는 정수를 반환해요", INK, 2, size=30))
t_, tg, ix = TM("hm-t", "h-min", 1250, T, 574, fs=34, attrs=at(3))
o.append(t_)
o.append(trow(4, tg, ix(0, 1), 1, RED))
o.append(label(1250, tg["top"] + tg["h"] + 24, "\"4500\"을 넣어도 그대로 실행돼요", RED, 4, size=27, w=574))
o.append(why("함수를 쓰는 사람이 첫 줄만 읽고도 넣을 값과 반환값을 알 수 있어요.", 5))
W("h-min", o, "1파트의 total 함수에 타입 힌트를 추가했어요. 매개변수 이름 뒤에는 콜론과 타입을, 괄호 뒤에는 화살표와 반환할 값의 타입을 적어요. int는 정수, str은 문자열이에요. 파이썬 1강에서 타입을 바꿀 때 쓴 int(), str()과 같은 이름이에요. 그런데 \"4500\"을 넣으면 여전히 45004500이 나와요. 파이썬은 실행할 때 타입 힌트와 실제 값을 비교하지 않기 때문이에요. 타입 힌트가 어디에 쓰이는지는 다음 장에서 봐요.", ("p5", "타입 힌트"))

o = [sec("h-who")] + head(EB5, "타입 힌트를 사용하는 곳", HINT)
# drawn VS Code hover
ed, g = ED("hw-ed", "main.py", L(H_MIN)[:2] + ["", "", "", "total("], 96, T, 1000, fs=30, color=HINT)
o.append(ed)
hx, hy = g["tx"] + 20, int(gtop(g, 5) - 130)
o.append(f'<div{at(1)} style="position:absolute;left:{hx}px;top:{hy}px;width:760px;box-sizing:border-box;background:#FFFFFF;border:2px solid #C9CED8;border-radius:10px;box-shadow:0 12px 28px rgba(29,35,48,0.18);padding:16px 22px;display:flex;flex-direction:column;gap:6px">'
         + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{INK};white-space:pre", '(<span style="color:' + HINT + '">price: int</span>, qty: int) -&gt; int') + p(f"font-size:22px;color:{SUB}", "VS Code에 나오는 말풍선을 그린 그림") + '</div>')
o.append(cursor(1, g["tx"] + etw("total(", 30) - 4, gly(g, 5)))
WHO = [("사람", "함수 첫 줄에서 넣을 값의 타입을 확인해요", INK), ("VS Code", "괄호를 열면 타입을 보여 주고, 점을 입력하면 쓸 수 있는 메서드를 보여 줘요", BL), ("FastAPI", "요청으로 받은 값을 힌트와 비교해요. 맞지 않으면 오류로 응답해요", HINT), ("파이썬", "실행할 때 검사하지 않아요. 맞지 않는 값도 그대로 받아요", RED)]
o.append(f'<div{STAGGER(2, 120)} style="position:absolute;left:1150px;top:{T}px;width:674px;display:flex;flex-direction:column">')
for a_, b_, c_ in WHO:
    o.append(f'<div style="min-height:150px;box-sizing:border-box;padding:18px 0;display:flex;flex-direction:column;justify-content:center;gap:6px;border-bottom:2px solid {LINE}">'
             + p(f"font-size:32px;font-weight:900;color:{c_}", e(a_)) + p(f"font-size:26px;line-height:1.4;color:{INK}", e(b_)) + '</div>')
o.append('</div>')
o.append(compare_table(96, int(g["top"] + g["h"] + 40), 1000, ["", "TypeScript (React 4강)", "파이썬"],
                       [("매개변수", "price: number", "price: int"), ("반환값", "): number {", ") -> int:"), ("틀린 값", "tsc가 알려 줘요", "그대로 실행돼요")],
                       [200, 360, 360], [GRAY, BL, HINT], order0=3, rh=72, fs=26))
W("h-who", o, "타입 힌트가 있으면 함수를 쓰는 사람이 첫 줄에서 넣을 값의 타입을 확인해요. VS Code에서 함수 이름 뒤에 괄호를 열면 왼쪽 그림처럼 타입이 적힌 말풍선이 나와요. 이 말풍선은 실제 화면을 보고 그린 그림이에요. FastAPI는 요청으로 받은 값을 힌트와 비교해서, 숫자가 필요한 자리에 '두 개'가 오면 오류로 응답해요. 파이썬 자체는 실행할 때 힌트를 검사하지 않아요. 적는 방법은 React 4강의 TypeScript와 비슷해요. 다만 TypeScript는 실행하기 전에 tsc로 타입을 검사했는데, 파이썬에는 그런 검사기가 기본으로 들어 있지 않아요.")

o = [sec("h-types")] + head(EB5, "변수, 리스트, 딕셔너리에 적는 타입", HINT)
ed, g = ED("ht-ed", "main.py", H_TYPES, 96, T, 1300, fs=30, color=HINT)
o.append(ed)
HT = [(0, "name: ", "str", "문자열"), (1, "price: ", "int", "정수"), (2, "in_stock: ", "bool", "True, False"), (3, "products: ", "list[str]", "문자열이 든 리스트"), (4, "stock: ", "dict[str, int]", "키는 문자열, 값은 정수")]
for k, (i, pre, s, d_) in enumerate(HT):
    od = 1 if k < 3 else k - 1
    o.append(chunk(g, i, pre, s, HINT, od, HINT_BG))
    o.append(label(1430, gtop(g, i) + 4, d_, HINT, od, size=28))
t_, tg, ix = TM("ht-t", "h-types", 96, int(g["top"] + g["h"] + 30), 1300, fs=28, attrs=at(4))
o.append(t_)
o.append(caption("대괄호 안에는 담긴 값의 타입을 적어요. 딕셔너리는 키, 값 순서예요.", 944, 4))
W("h-types", o, "변수에도 이름 뒤에 콜론과 타입을 적어요. str은 문자열, int는 정수, bool은 True나 False예요. list[str]은 문자열이 든 리스트이고, 딕셔너리는 dict[키 타입, 값 타입]으로 적어요. 타입을 적어도 실행 결과는 달라지지 않아요. price = 5000처럼 값에서 타입을 알 수 있는 변수에는 보통 적지 않아요. 함수의 매개변수와 반환값, 그리고 처음에 비어 있어서 무엇이 들어갈지 알 수 없는 리스트와 딕셔너리에 주로 적어요.")

o = [sec("h-none")] + head(EB5, "없을 수 있는 값은 | None, 생략해도 되면 = None", HINT)
ed, g = ED("hn-ed", "main.py", H_NONE, 96, T, 1180, fs=25, color=HINT)
o.append(ed)
t_, tg, ix = TM("hn-t", "h-none", 1320, T, 504, fs=27)
o.append(t_)
o.append(chunk(g, 3, "def find_price(name: str) -> ", "int | None", HINT, 1, HINT_BG))
o.append(trow(1, tg, ix(0, 0), 1, HINT))
o.append(label(1320, tg["top"] + tg["h"] + 20, "필통은 없으니 None", HINT, 1, size=26))
o.append(chunk(g, 7, "def order_line(product: str, qty: int = 1, memo: ", "str | None = None", BL, 2, "#E5EEF8"))
o.append(trow(2, tg, ix(0, 1), 2, BL))
o.append(label(1320, tg["top"] + tg["h"] + 64, "memo를 생략하면 None", BL, 2, size=26))
o.append(card(1320, int(tg["top"] + tg["h"] + 140), 504, 268, LINE, CARD,
              p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{HINT}", "A | B") + txt("A이거나 B예요", 26) + p(f"font-family:{MONO};font-size:28px;font-weight:700;color:{BL}", "= 값") + txt("생략했을 때 쓰는 값이에요 (파이썬 9강)", 26), attrs=at(3)))
W("h-none", o, "세로 막대 |는 '또는'이라는 뜻이에요. find_price는 상품이 있으면 가격을, 없으면 파이썬 4강에서 배운 get()처럼 None을 반환해요. 그래서 반환 타입이 int | None이에요. order_line의 memo는 생략해도 되는 매개변수예요. 파이썬 9강에서 배운 기본값으로 None을 주고, 타입은 str | None으로 적어요. qty: int = 1처럼 타입과 기본값을 함께 적으면 돼요. FastAPI에서도 요청에서 생략할 수 있는 값을 이 방법으로 적어요.")

o = [sec("h-class")] + head(EB5, "클래스의 메서드에도 같은 자리에 적어요", HINT)
ed, g = ED("hc-ed", "main.py", H_CLASS, 96, T, 1100, fs=28, color=HINT)
o.append(ed)
t_, tg, ix = TM("hc-t", "h-class", 96, int(g["top"] + g["h"] + 26), 1100, fs=28)
o.append(t_)
o.append(chunk(g, 1, "    def __init__(self, product", ": str", HINT, 1, HINT_BG))
o.append(chunk(g, 1, "    def __init__(self, product: str, qty", ": int", HINT, 1, HINT_BG))
o.append(chunk(g, 1, "    def __init__(self, product: str, qty: int = 1) ", "-> None", BL, 2, "#E5EEF8"))
o.append(label(1240, T, "self에는 적지 않아요", HINT, 1, size=28))
o.append(label(1240, T + 50, "__init__은 반환하는 값이 없어서 -> None", BL, 2, size=26, w=584))
PY_ = T + 200
o.append(label(1240, PY_, "미리 보기: FastAPI에서 쓸 클래스", SUB, 3, size=26))
pv = ["class Order(BaseModel):", "    product: str", "    qty: int = 1"]
ed2, g2 = ED("hc-pv", "참고, 읽기만", pv, 1240, PY_ + 50, 584, fs=26, color=GRAY, attrs=at(3), nums=False)
o.append(ed2)
o.append(label(1240, PY_ + 50 + g2["h"] + 20, "적어 둔 속성 이름과 타입에 맞지 않는 요청에는 FastAPI가 오류로 응답해요", SUB, 3, size=24, w=584))
W("h-class", o, "파이썬 13강에서 배운 클래스의 메서드에도 힌트를 적어요. 자리는 함수와 같고, self에는 적지 않아요. __init__은 반환하는 값이 없어서 -> None이에요. 오른쪽 아래는 FastAPI에서 쓸 클래스를 미리 보여 주는 코드예요. 지금은 따라 치지 않아도 돼요. product: str처럼 속성 이름과 타입을 적어 두면, FastAPI가 요청으로 들어온 JSON에 그 이름과 타입의 값이 있는지 검사해요.")

# =====================================================================================
# part 6: errors and real situations
o = [sec("e-over")] + head(EB6, "추가하려다 \"w\"로 열면 있던 주문이 지워져요", RED)
ed, g = ED("eo-ed", "main.py", E_OVER, 96, T, 1060, fs=30, color=FILE_C)
o.append(ed)
o.append(chunk(g, 0, 'with open("orders.txt", ', '"w"', RED, 1, "#F8E6E6"))
t_, tg, ix = TM("eo-t", "e-over", 96, int(g["top"] + g["h"] + 26), 1060, fs=30)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 2, BL))
o.append(trow(2, tg, ix(2, 0), 1, RED))
o.append(label(1220, gtop(tg, ix(0, 0)), "실행 전에는 두 줄", BL, 1, size=30))
o.append(label(1220, gtop(tg, ix(2, 0)), "실행한 뒤에는 한 줄", RED, 2, size=30))
o.append(fix(96, 830, 'open("orders.txt", "w", ...)', 'open("orders.txt", "a", ...)', 3, size=30))
o.append(label(96, 940, "실행하기 전에 orders.txt를 만들어 스프링노트 2, 볼펜 1 두 줄을 저장해 두세요.", GRAY, 3, size=28))
W("e-over", o, "주문 한 줄을 추가하려고 'w'로 열었더니 스프링노트와 볼펜 주문이 지워지고 필통만 남았어요. 'w'는 여는 순간 파일을 비우고, 이때 오류 메시지는 나오지 않아요. 끝에 이어 적으려면 'a'로 열어야 해요. JSON 파일은 4파트처럼 먼저 읽고 주문을 추가한 뒤 'w'로 전체를 다시 저장해요. 지워지면 안 되는 파일로 연습할 때는 미리 복사해 두세요.", ("p6", "오류와 실제 상황"))

o = [sec("e-file")] + head(EB6, "파일에 쓸 때 자주 나는 오류 세 가지", RED)
ERRS = [("e-notw", E_NOTW, "읽기용으로 연 파일에 썼어요", '"w"나 "a"를 넣어요'), ("e-closed", E_CLOSED, "with 블록 밖에서 썼어요", "f.write를 with 안으로 들여 써요"), ("e-int", E_INT, "write에 숫자를 그대로 넣었어요", 'f.write(f"{qty}\\n")처럼 문자열로')]
for k, (sc, code, why_, fx) in enumerate(ERRS):
    y = T + k * 236
    last = runs(sc)[0]["out"][-1]
    o.append(f'<div{at(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:216px;display:flex;flex-direction:row;gap:30px">'
             + f'<div style="width:760px;flex:none;box-sizing:border-box;background:{CARD};border:2px solid {LINE};border-radius:16px;padding:16px 22px;display:flex;flex-direction:column;justify-content:center">'
             + "".join(p(f"font-family:{MONO};font-size:22px;line-height:1.45;white-space:pre;color:{INK}", e(l) if l else "&#160;") for l in L(code)) + '</div>'
             + '<div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px">'
             + p(f"font-family:{MONO};font-size:27px;font-weight:700;color:{RED};white-space:pre", e(last))
             + p(f"font-size:27px;color:{SUB}", e(why_))
             + p(f"font-size:27px;font-weight:700;color:{GR}", "✓ " + e(fx)) + '</div></div>')
W("e-file", o, "파일에 쓸 때 자주 나는 오류 세 가지예요. 여는 방법을 적지 않은 파일은 읽기용이라서 write를 호출하면 io.UnsupportedOperation: not writable이 나요. with 블록 밖에서 f.write를 호출하면 파일이 이미 닫혀 있어서 ValueError: I/O operation on closed file.이 나요. write에는 문자열만 넣을 수 있어서 숫자를 넣으면 TypeError가 나요. 숫자는 파이썬 2강의 f-string으로 문자열로 바꿔 넣어요. 메시지의 not writable, closed file, must be str을 보면 셋 중 어느 경우인지 구분할 수 있어요.")

o = [sec("e-json")] + head(EB6, "JSON 파일에서 자주 틀리는 끝 쉼표와 작은따옴표", RED)
for k, (sc, bad, why_) in enumerate([("e-comma", '[{"product": "볼펜", "qty": 2},]', "마지막 값 뒤에 쉼표가 남았어요"), ("e-quote", "[{'product': '볼펜', 'qty': 2}]", "JSON에는 큰따옴표만 써요")]):
    y = T + k * 396
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:{INK};background:{CARD};border:2px solid {LINE};border-radius:12px;padding:10px 20px;white-space:pre", "orders.json  " + e(bad), at(k + 1)))
    o.append(label(1000, y + 14, why_, RED, k + 1, size=30))
    t_, tg, ix = TM(f"ej-t{k}", sc, 96, y + 86, 1728, fs=21, attrs=at(k + 1))
    o.append(t_)
    o.append(trow(k + 1, tg, len(short_tb(runs(sc)[0]["out"])), 1, RED))
W("e-json", o, "json.load로 읽다가 JSON 형식에 맞지 않는 곳이 나오면 json.decoder.JSONDecodeError가 나요. 위 파일은 마지막 값 뒤에 쉼표가 남았어요. 파이썬 리스트에서는 괜찮지만 JSON에서는 오류예요. 아래 파일은 작은따옴표를 썼어요. 자바스크립트 7강에서 본 것처럼 JSON의 키와 문자열은 큰따옴표로 감싸야 해요. 메시지 끝의 line과 column은 형식이 틀린 위치예요. json 모듈 안쪽의 오류 줄은 우리가 쓴 코드가 아니라서 화면에서 생략했어요. 이런 실수는 파일을 손으로 고칠 때 생기니 JSON 파일은 json.dump로 저장해요.")

o = [sec("e-broad")] + head(EB6, "except Exception은 오타로 난 오류까지 처리해요", RED)
ed, g = ED("eb-ed0", "main.py", E_BROAD, 96, T, 1060, fs=25)
o.append(ed)
o.append(chunk(g, 4, "        orders = json.", "laod", RED, 1, "#F8E6E6"))
o.append(ubox(1, g, 5, "", "except Exception:", RED))
t_, tg, ix = TM("eb-t0", "e-broad", 1190, T, 634, fs=26)
o.append(t_)
o.append(trow(1, tg, ix(0, 0), 1, RED))
o.append(label(1190, tg["top"] + tg["h"] + 18, "파일은 정상이고, load를 laod로 잘못 썼어요.", RED, 1, size=28, w=634))
FXY = int(g["top"] + g["h"] + 28)
o.append(fix(96, FXY, "except Exception:", "except json.JSONDecodeError as e:", 2, size=28))
t2, tg2, ix2 = TM("eb-t1", "e-narrow", 96, FXY + 80, 1728, fs=22, attrs=at(2))
o.append(t2)
o.append(trow(3, tg2, len(short_tb(runs("e-narrow")[0]["out"])), 1, GR))
o.append(label(96 + 1000, gtop(tg2, len(short_tb(runs("e-narrow")[0]["out"]))) + 2, "← 종류를 좁히니 오타가 나와요", "#7DD3A0", 3, size=26))
W("e-broad", o, "load를 laod로 잘못 쓴 코드예요. 위 코드는 except Exception으로 거의 모든 오류를 처리해요. 그래서 오타 때문에 난 AttributeError까지 처리하고 orders.json이 깨졌다고 안내해요. 파일은 정상이라 파일만 봐서는 원인을 찾을 수 없어요. 자바스크립트 10강에서 catch 안에 안내만 출력했을 때도 같은 문제가 있었어요. 아래처럼 except json.JSONDecodeError로 좁히면 AttributeError는 처리하지 않고 멈춰서, 오타가 난 줄과 이름이 메시지에 나와요.")

o = [sec("x-store")] + head(EB6, "실제 상황 1: 파일을 읽고 쓰는 코드를 store.py에 모아요", GR)
ed, g = ED("xo-store", "store.py", STORE, 96, T, 1100, fs=26, color=FILE_C)
o.append(ed)
o.append(tint(1, g, 5, 6, EXC))
o.append(tint(2, g, 13, 3, JS_C))
o.append(chunk(g, 5, "def load_orders() ", "-> list[dict]", HINT, 3, HINT_BG))
o.append(chunk(g, 13, "def save_orders(orders: ", "list[dict]", HINT, 3, HINT_BG))
o.append(chunk(g, 13, "def save_orders(orders: list[dict]) ", "-> None", HINT, 3, HINT_BG))
SX = 1240
o.append(label(SX, gtop(g, 5), "load_orders", EXC, 1, size=32).replace("font-weight:700", "font-weight:700;font-family:" + MONO))
o.append(label(SX, gtop(g, 5) + 52, "파일을 읽어 리스트로 반환해요. 파일이 없으면 빈 리스트예요.", INK, 1, size=27, w=584))
o.append(label(SX, gtop(g, 13) - 20, "save_orders", JS_C, 2, size=32).replace("font-weight:700", "font-weight:700;font-family:" + MONO))
o.append(label(SX, gtop(g, 13) + 32, "리스트 전체를 JSON 파일에 다시 써요.", INK, 2, size=27, w=584))
o.append(why("파일 이름이나 저장 방법이 바뀌어도 store.py만 고치면 돼요.", 4))
W("x-store", o, "지금까지 배운 내용으로 주문 접수 프로그램을 만들어요. 파일을 읽고 쓰는 두 함수는 store.py에 따로 둬요. 파이썬 17강에서 장바구니를 여러 파일로 나눈 것과 같은 방법이에요. load_orders는 파일을 읽어 주문 리스트를 반환하고, 파일이 없으면 FileNotFoundError를 처리해 빈 리스트를 반환해요. save_orders는 리스트 전체를 파일에 다시 써요. 반환하는 값이 없어서 타입 힌트는 -> None이에요. 다음 장의 main.py에서 이 두 함수를 가져와 써요.")

o = [sec("x-orders")] + head(EB6, "실제 상황 1: 다시 실행해도 주문이 남는 접수 프로그램", GR)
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
o.append(label(1190, tg["top"] + tg["h"] + 24, "수량이 0인 볼펜만 건너뛰어요. 두 번째 실행은 3건부터 이어져요.", GR, 4, size=28, w=634))
o.append(label(96, 940, "25쪽에서 만든 orders.json을 먼저 지워요. 파일이 남아 있으면 저장된 건수에 이어서 늘어나요.", GRAY, 4, size=28))
W("x-orders", o, "main.py는 store.py의 두 함수를 import해서 써요. add_order는 수량이 1보다 작으면 raise로 오류를 내고, 아니면 파일을 읽고 주문을 추가한 뒤 다시 저장해요. 아래 for 반복에서는 이 오류를 except로 처리해요. 그래서 수량이 0인 볼펜은 접수하지 않은 이유만 출력하고, 다음 주문인 필통을 받아요. 한 번 더 실행하면 파일에 남은 2건에 이어서 3건, 4건이 돼요. 1파트의 프로그램은 다시 실행할 때마다 1건부터 시작했어요.")

o = [sec("x-sum")] + head(EB6, "실제 상황 2: 상품별 수량 합계와 깨진 파일", GR)
ed, g = ED("xs-ed", "summary.py", X_SUM, 96, T, 1100, fs=24, color=GR)
o.append(ed)
o.append(chunk(g, 5, "def count_by_product(orders: ", "list[dict]", HINT, 1, HINT_BG))
o.append(chunk(g, 5, "def count_by_product(orders: list[dict]) -> ", "dict[str, int]", HINT, 1, HINT_BG))
o.append(tint(2, g, 8, 1, BL))
t_, tg, ix = TM("xs-t", "x-sum", 1240, T, 584, fs=24)
o.append(t_)
o.append(trow(2, tg, ix(0, 0), 1, GR))
o.append(label(1240, tg["top"] + tg["h"] + 40, "orders.json 끝에 쉼표가 남으면\n몇째 줄이 깨졌는지 출력해요", SUB, 3, size=26, w=584))
t2, tg2, ix2 = TM("xs-t2", "x-sum-bad", 96, int(g["top"] + g["h"] + 24), 1728, fs=22, attrs=at(3))
o.append(t2)
o.append(trow(3, tg2, ix2(0, 0), 1, EXC))
o.append(tint(3, g, 12, 4, TRY))
W("x-sum", o, "저장한 주문 파일을 읽어 상품마다 모두 몇 개 주문됐는지 계산해요. 파일은 앞에서 만든 load_orders로 읽어요. count_by_product는 파이썬 4강에서 배운 get(키, 0)으로 지금까지 더한 수량을 꺼내고 이번 주문의 수량을 더해요. counts는 처음에 빈 딕셔너리라서 dict[str, int]라고 타입을 적었어요. 누군가 파일을 손으로 고치다 끝에 쉼표를 남기면 JSONDecodeError가 나요. 이 종류만 처리해서 몇째 줄이 깨졌는지 출력하고 끝나게 했어요.")

# =====================================================================================
# wrap up
o = [sec("trouble")] + head("정리", "오류 메시지별 원인과 고치는 방법", RED)
TR = [("ValueError: invalid literal for int() ...", "숫자로 바꿀 수 없는 문자열을 int()에 넣었어요", "try / except ValueError"),
      ("FileNotFoundError: [Errno 2] No such file ...", "파일이 없거나 이름이 틀렸어요", "except에서 빈 값으로 시작"),
      ("io.UnsupportedOperation: not writable", "읽기용으로 연 파일에 썼어요", 'open(..., "a", ...)'),
      ("ValueError: I/O operation on closed file.", "with 블록 밖에서 썼어요", "with 안으로 들여 쓰기"),
      ("json.decoder.JSONDecodeError: ...", "끝에 쉼표가 남았거나 작은따옴표를 썼어요", "json.dump로만 저장하기"),
      ("파일 내용이 사라졌어요 (오류 없음)", '"w"로 열었어요', '"a"로 열거나 읽고 다시 쓰기')]
o.append(f'<div{STAGGER(1, 90)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for i, (q, a_, c_) in enumerate(TR):
    o.append(f'<div style="position:absolute;left:96px;top:{T + i * 112}px;width:1728px;height:112px;display:flex;flex-direction:row;align-items:center;gap:28px;border-bottom:2px solid {LINE}">'
             + p(f"width:40px;flex:none;font-size:30px;font-weight:900;color:{RED}", str(i + 1))
             + '<div style="flex:1;display:flex;flex-direction:column;gap:2px">' + p(f"{'font-family:' + MONO + ';' if q.isascii() else ''}font-size:26px;font-weight:700;color:{INK};white-space:nowrap", e(q)) + p(f"font-size:24px;color:{SUB}", e(a_)) + '</div>'
             + p(f"{'font-family:' + MONO + ';font-size:24px;' if c_.isascii() else 'font-size:25px;'}font-weight:700;line-height:1.4;color:{INK};background:#E6F4EC;padding:6px 18px;border-radius:12px;white-space:pre", e(c_)) + '</div>')
o.append('</div>')
o.append(caption("오류는 맨 아래 줄부터 읽어요. 고칠 줄의 번호는 그 위 File ... line 뒤에 있어요.", 920, 2))
W("trouble", o, "이 강의에서 자주 만나는 문제를 모았어요. 1번은 숫자로 바꿀 수 없는 문자열이 들어온 경우라 except ValueError로 처리해요. 2번은 파일이 없는 경우예요. 처음 실행하는 것이라면 except FileNotFoundError에서 빈 값으로 시작하고, 아니라면 파일 이름을 확인해요. 3번과 4번은 파일에 쓸 때, 5번은 JSON 파일을 손으로 고쳤을 때 자주 나와요. 6번은 오류 메시지가 없으니 파일을 열어 내용이 남아 있는지 확인해야 해요. 오류 메시지가 있으면 맨 아래 줄에서 종류와 설명을 읽고, 바로 위에 나온 줄 번호로 가서 고쳐요.", ("trouble", "정리"))

o = [f'<section id="cheatsheet" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:80px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">한 장 요약</h2>']
CH = [[("try: / except ValueError:", "오류가 나면 except를 실행하고 계속해요", TRY), ("except KeyError as e:", "처리할 종류를 적고, e로 설명을 봐요", TRY), ("finally:", "오류가 나도, 나지 않아도 실행해요", FIN), ('raise ValueError("...")', "잘못된 값이 오면 오류를 내요", RAI)],
      [('with open(이름, "w", encoding="utf-8") as f:', '"w" 새로 쓰기, "a" 이어 쓰기, 생략하면 읽기', FILE_C), ("json.dump(값, f, ensure_ascii=False, indent=2)", "리스트와 딕셔너리를 JSON 파일에 저장해요", JS_C), ("json.load(f)", "JSON 파일을 리스트와 딕셔너리로 읽어요", JS_C), ("def f(a: int, b: str | None = None) -> int:", "받을 값과 반환할 값의 타입을 적어요", HINT)]]
o.append(f'<div{STAGGER(1, 80)} style="position:absolute;left:0;top:0;width:1920px;height:1080px">')
for col, items in enumerate(CH):
    for i, (k, d, c) in enumerate(items):
        x, w = (96, 680) if col == 0 else (816, 1008)
        o.append(f'<div style="position:absolute;left:{x}px;top:{212 + i * 128}px;width:{w}px;height:128px;display:flex;flex-direction:column;justify-content:center;gap:8px;border-bottom:2px solid {LINE}">'
                 + p(f"font-family:{MONO};font-size:{27 if col else 30}px;font-weight:700;color:{c};white-space:pre", e(k))
                 + p(f"font-size:27px;color:{INK}", e(d)) + '</div>')
o.append('</div>')
o.append(p(f"position:absolute;left:96px;top:780px;width:1728px;font-size:36px;font-weight:700;line-height:1.4;color:{INK}", "오류는 try로 처리하고, 주문은 JSON 파일에 저장하고, 함수에는 타입을 적어요.", at(2)))
o.append(p(f"position:absolute;left:96px;top:860px;width:1728px;font-size:30px;line-height:1.4;color:{SUB}", "FastAPI에서 주문을 받는 함수를 만들 때 모두 다시 써요.", at(2)))
W("cheatsheet", o, "왼쪽은 오류를 처리하는 문법이에요. 오류가 날 수 있는 줄은 try에, 오류가 났을 때 실행할 줄은 except에 적어요. as e로 설명을 꺼내고, 항상 실행할 줄은 finally에 적고, 규칙에 어긋난 값은 raise로 막아요. 오른쪽은 파일과 타입 힌트예요. with open으로 파일을 열고, json.dump로 저장한 값을 json.load로 다시 읽어요. 함수에는 받을 값과 반환할 값의 타입을 적어요. FastAPI에서 주문을 받는 함수를 만들 때 이 문법을 모두 다시 써요.")

finish([(P1C, "왜 필요한가", "사라지는 주문, 멈추는 프로그램, 타입을 알 수 없는 함수", "w-lost", "w-big"),
        (TRY, "try와 except", "실행 순서, 오류 종류, as e, finally, raise, 자바스크립트와 비교", "t-min", "t-compare"),
        (FILE_C, "파일 읽고 쓰기", "open, with, w와 a, 한 줄씩 읽기, 없는 파일", "f-write", "f-notfound"),
        (JS_C, "JSON 파일", "dump, load, dumps, loads, 읽고 추가해서 다시 저장하기", "j-why", "j-cycle"),
        (HINT, "타입 힌트", ": int와 -> int, 사용하는 곳, list[str], | None", "h-min", "h-class"),
        (RED, "오류와 실제 상황", "파일과 JSON 오류, store.py, 주문 접수, 상품별 수량", "e-over", "x-sum")],
       "모두 여섯 파트예요. 1파트에서는 지금까지 배운 문법만으로 만든 주문 프로그램에서 문제 세 가지를 확인해요. 2파트에서 try와 except, 3파트에서 파일 읽고 쓰기, 4파트에서 JSON 파일, 5파트에서 타입 힌트를 배워요. 6파트에서는 자주 나는 오류를 고쳐 보고, 배운 문법을 모아 주문 접수 프로그램과 상품별 수량을 세는 프로그램을 만들어요.",
       "파이썬 보충 (예외 처리, 파일, 타입 힌트)")
