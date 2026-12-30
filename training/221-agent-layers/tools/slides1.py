# Slides of 풀스택 코드 구조 3강, cover to part 3. Run through gen.py, which defines the helpers.

def note_box(x, y, w, text, color, order=None, size=28):
    """A plain line of text with a colored bar on its left."""
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding-left:24px;border-left:6px solid {color}">'
            + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def b(t, c=INK):
    return f'<b style="color:{c}">{e(t)}</b>'


def m(t, c=INK):
    return f'<span style="font-family:{MONO};font-weight:700;color:{c}">{e(t)}</span>'


def out_rows(scene, i=0, kind=None):
    """[cmd] and its output lines; kind(line) picks the color."""
    r = SC[scene][i]
    return [("cmd", r["cmd"])] + [((kind(l) if kind else "out"), l) for l in clean(r["out"]).split("\n")]


def ED(x, y, w, name, a, z, fs=28, src=None, **k):
    """Lines a..z (counted from 1) of a file kept in res.json."""
    code = F[src or name]
    return Ed(x, y, w, code[a - 1:z], name, fs, a, k.pop("tid", None), k.pop("attrs", ""), folder=k.pop("folder", "cafe-layers"), lang=k.pop("lang", "PY"), min_fs=k.pop("min_fs", 18), **k)


def PICK(x, y, w, src, nums, fs=25, name=None, **k):
    """Lines of a file that are not next to each other, each with its own line number."""
    code = F[src]
    return Ed(x, y, w, [code[n - 1] for n in nums], name or src.split("/")[-1], fs, nums[0], k.pop("tid", None), k.pop("attrs", ""), folder=k.pop("folder", src.rsplit("/", 1)[0]), lang="PY", min_fs=18, nums=nums, **k)


def at(src, needle, nth=0):
    """The line number (from 1) of the nth line that holds needle."""
    return [i for i, l in enumerate(F[src], 1) if needle in l][nth]


def pane(x, y, w, h, color, order=None, fill="#FFFFFF", attrs=""):
    a = (rise(order) if order else "") + attrs
    return f'<div{a} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:18px;background:{fill};border:3px solid {color}"></div>'


def txt(x, y, text, size=28, color=INK, w=None, weight=400, order=None, align="left", lh=1.45, attrs=""):
    ws = f"width:{w}px;word-break:keep-all;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;{ws}font-size:{size}px;font-weight:{weight};line-height:{lh};text-align:{align};color:{color}", text, (fade(order) if order else "") + attrs)


def toks(scene, i):
    """{file: tokens} that lab/count.py printed."""
    return {n: int(t) for t, n in re.findall(r"(\d+)토큰  (\S+)", SC[scene][i]["out"])}


ASK = {(a["shape"], a["task"]): a for a in RES["ask"]}
SHAPES = [("mixed", "나누지 않은 코드", RED), ("narrow", "잔 수를 안 넘기는 규칙", COST), ("wide", "다 넘겨받는 규칙", RULE)]
TASKS = [("mocha", "모카는 3잔까지"), ("tea", "녹차는 2잔부터"), ("total", "합계 5만 원까지")]


def marks(shape, task):
    return [w == "맞음" for w in re.findall(r"번째 (맞음|틀림)", ASK[(shape, task)]["out"])]


def right(shape):
    return sum(sum(marks(shape, t)) for t, _ in TASKS)


def given(shape):
    """The mean number of tokens handed over in the nine tries."""
    n = [int(x) for t, _ in TASKS for x in re.findall(r"건넨 양 (\d+)토큰", ASK[(shape, t)]["out"])]
    return round(sum(n) / len(n))


def one(shape, task):
    return int(re.search(r"건넨 양 (\d+)토큰", ASK[(shape, task)]["out"]).group(1))


def ask_term(x, y, w, shape, task, fs=27, attrs="", title="터미널 · cafe-layers"):
    a = ASK[(shape, task)]
    rows = [("cmd", a["cmd"])] + [("ok" if "맞음" in l else "err" if "틀림" in l else "out", l) for l in a["out"].split("\n")]
    return T(x, y, w, rows, fs, title, attrs)


def answer_file(shape, task, n, name="order_rules.py"):
    """The lines of one file in the model's saved answer."""
    a = ASK[(shape, task)]["answers"][n]
    for f, c in re.findall(r"###\s*`?(\w+\.py)`?.*?```python\n(.*?)```", a, re.S):
        if f == name:
            return c.rstrip("\n").split("\n")
    raise KeyError((shape, task, n, name))


def cells(x, y, w, h, hot=None, order=None, sub=True):
    """The course's picture: doors on the left, the order of work in the middle, rules and store on the right. Arrows are imports."""
    def bx(k, xx, yy, ww, hh, t, files, c):
        dim = hot and k not in hot
        col = "#B9BFCA" if dim else c
        return (f'<div id="cell-{k}" style="position:absolute;left:{xx}px;top:{yy}px;width:{ww}px;height:{hh}px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:5px solid {col};display:flex;flex-direction:column;justify-content:center;align-items:center;gap:8px">'
                + p(f"font-size:36px;font-weight:900;color:{col}", t) + (p(f"font-family:{MONO};font-size:24px;line-height:1.5;text-align:center;color:{'#9AA1AF' if dim else INK}", files) if sub else "") + '</div>')
    cw = int(w * 0.29); gap = int((w - 3 * cw) / 2); hh = int((h - 60) / 2)
    x2, x3, my = x + cw + gap, x + 2 * (cw + gap), y + int((h - hh) / 2)
    o = bx("door", x, my, cw, hh, "입구", "orders.py<br>phone_order.py", DOOR) + bx("flow", x2, my, cw, hh, "순서", "order_service.py", FLOW)
    o += bx("rule", x3, y, cw, hh, "규칙", "order_rules.py", RULE) + bx("store", x3, y + h - hh, cw, hh, "저장", "order_store.py", STORE)
    cy = my + hh / 2
    o += arrow(x + cw + 10, cy, x2 - 12, cy, GRAY, None, 6, 22) + arrow(x2 + cw + 10, cy - 26, x3 - 12, y + hh / 2 + 10, GRAY, None, 6, 22) + arrow(x2 + cw + 10, cy + 26, x3 - 12, y + h - hh / 2 - 10, GRAY, None, 6, 22)
    return o


def robot(x, y, color=INK, s=64):
    """A coding agent: a terminal prompt in a rounded square."""
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:{s * 0.24:.0f}px;background:{color};display:flex;align-items:center;justify-content:center">'
            + p(f"font-family:{MONO};font-size:{s * 0.42:.0f}px;font-weight:700;color:#FFFFFF;line-height:1", "&gt;_") + '</div>')


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 풀스택 코드 구조 3강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:100px;font-weight:900;line-height:1.16;color:#F6F5F1">에이전트와<br>함께 고치기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">같은 부탁을 해도 규칙이<br>늘 같은 파일에 들어가게 해요</p>']
for k, (f_, c_, w_) in enumerate((("ordering.py", "#E0645C", 1), ("place_order.py", "#E0645C", 1), ("ordering.py", "#E0645C", 1), ("order_rules.py", "#5FC98A", 2), ("order_rules.py", "#5FC98A", 2), ("order_rules.py", "#5FC98A", 2))):
    y_ = 236 + k * 96 + (56 if k > 2 else 0)
    cov.append(p(f"position:absolute;left:1080px;top:{y_ + 14}px;width:120px;font-size:28px;font-weight:700;color:#C9D2E3", f"{k % 3 + 1}번째", fade(w_ + 1)))
    cov.append(f'<div{fade(w_ + 1)} style="position:absolute;left:1210px;top:{y_}px;width:520px;height:74px;border-radius:14px;box-sizing:border-box;border:3px solid {c_};display:flex;align-items:center;padding:0 28px">' + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{c_}", f_) + '</div>')
cov.append(p("position:absolute;left:1080px;top:178px;font-size:28px;font-weight:700;color:#9FB6D0", "나누지 않은 코드에서", fade(2)))
cov.append(p("position:absolute;left:1080px;top:528px;font-size:28px;font-weight:700;color:#9FB6D0", "세 칸으로 나눈 코드에서", fade(3)))
W("cover", cov, "같은 부탁을 했는데 규칙이 든 파일의 이름이 달라졌어요. 오른쪽은 코딩 에이전트에게 같은 부탁을 여섯 번 한 결과예요. 나누지 않은 코드에서는 새 파일을 지어냈고, 1강처럼 나눈 코드에서는 세 번 모두 같은 파일에 넣었어요. 오늘은 구조가 에이전트에게 무엇을 도와주고 무엇은 못 도와주는지 직접 세어 봐요. 로컬 모델로 같은 부탁을 시켜 채점하고, 규칙의 자리를 파일로 적고, 마지막에는 훅으로 지키게 해요. API 키는 쓰지 않아요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the same request
# =====================================================================================================================
P1 = "1. 같은 부탁, 다른 자리"
R = "lab/records/"
o = [sec("three")] + head(P1, "세 번 모두 맞게 고쳤는데, 규칙이 든 파일이 달라요")
o.append(txt(96, 176, "부탁: 전화 주문을 받는 명령을 만들고, " + b("모카는 한 번에 3잔까지", OR) + "만 받게 해 줘요", 29, INK))
y = 240
SH = [("mixed-1/ordering.py", ("MAX_QTY = ", "if limit is not None", "잔까지예요")), ("mixed-2/place_order.py", ("MOCHA_MAX = 3", 'menu["name"] == "모카"', "잔까지예요")), ("mixed-3/ordering.py", ("ONCE_LIMITS = ", "if limit is not None", "잔까지예요"))]
for k, (f_, needles) in enumerate(SH):
    ed = PICK(256, y, 1568, R + f_, [at(R + f_, n) for n in needles], 26, attrs=fade(k + 1) if k else "")
    o.append(ed.html())
    o.append(txt(96, y + ed.h / 2 - 24, f"{k + 1}번째", 32, RED, weight=900, order=k + 1 if k else None))
    o.append(outline(k + 1 if k else None, 256 + 1, y + 4, 62 + 11.65 * len(f_.split("/")[1]), 50, RED, 4, 10))
    y += ed.h + 20
o.append(caption(min(y + 16, 930), "앞의 부탁에서 정한 이름을 다음 부탁은 몰라요", 3, size=35))
W("three", o, "규칙은 맞는데 자리가 달라요. 큰 모델을 쓰는 코딩 에이전트에게 같은 부탁을 세 번 했어요. FastAPI 19강 끝의 카페 API, 그러니까 규칙과 SQL이 orders.py에 섞여 있는 코드에서 시작했어요. 세 번 모두 테스트를 통과했어요. 그런데 규칙이 든 파일은 ordering.py, place_order.py, ordering.py예요. 상수 이름도 세 가지예요. 에이전트는 앞에서 한 일을 기억하지 못해요. 이 부탁에는 전화 주문 명령을 만드는 일도 들어 있어요. 웹과 전화가 함께 쓸 코드를 둘 곳이 필요하니 새 파일을 만들기 쉬운 부탁이에요. 부탁할 때마다 처음 보는 코드를 읽고 그 자리에서 정해요. 이 장면은 유료 모델로 받은 기록이라 lab/records 폴더에 코드만 담아 뒀어요. 2026년 12월 30일에 받은 결과예요.")

o = [sec("names")] + head(P1, "파일 이름만이 아니라 부르는 이름도 저마다예요")
NM = [["1번째", "ordering.py", 'MAX_QTY = {"모카": 3}', "save_order"], ["2번째", "place_order.py", "MOCHA_MAX = 3", "place_order"], ["3번째", "ordering.py", 'ONCE_LIMITS = {"모카": 3}', "place_order"]]
o.append(table(96, 196, 1728, [("", 200), ("규칙이 든 파일", 460), ("3잔을 적은 곳", 640), ("부르는 함수", 428)], [[e(c) for c in r] for r in NM], 32, 118, attrs=STAGGER(1, 120), colors={**{(r, 1): RED for r in range(3)}}, mono_cols=(1, 2, 3)))
o.append(note_box(96, 700, 1728, "한 번만 보면 문제가 없어요. " + b("세 번이 한 프로젝트에 쌓이면", RED) + " 같은 일을 하는 파일이 두세 개가 돼요.", RED, 2, 33))
o.append(note_box(96, 796, 1728, "다음에 “녹차는 2잔부터”를 부탁받은 사람은 규칙이 어디 있는지부터 찾아야 해요. 다음 에이전트도 마찬가지예요.", OR, 3, 33))
o.append(caption(912, "맞는지는 테스트가 알려 줘요. 어디에 넣을지는 테스트가 알려 주지 않아요", 4, size=36))
W("names", o, "이름이 갈리면 찾는 일이 어려워져요. 세 벌의 코드에서 규칙을 적은 곳과 부르는 함수 이름을 모았어요. 어느 하나도 틀린 이름은 아니에요. 다만 사람은 한 번 정한 이름을 기억하고 다음에도 쓰는데, 에이전트는 매번 새로 정해요. 동료가 여러 명인데 서로 말을 안 하고 일하는 것과 비슷해요. 시험은 결과만 봐요. 규칙이 ordering.py에 있어도, place_order.py에 있어도 모두 통과해요.")

rl = [l for l in clean(SC["records"][1]["out"]).split("\n")]
o = [sec("same")] + head(P1, "나눈 코드에서는 세 번 모두 order_rules.py에 넣었어요")
t1 = T(96, 190, 1240, [("cmd", SC["records"][1]["cmd"])] + [("err" if "mixed" in l else "ok", l) for l in rl], 29, "터미널 · cafe-layers")
o.append(t1.html())
o.append(note_box(1380, t1.ly(1) + 4, 444, b("나누지 않은 코드", RED) + "<br>이름이 두 가지예요", RED, 1, 30))
o.append(note_box(1380, t1.ly(4) + 14, 444, b("세 칸 코드", RULE) + "<br>세 번 모두 같은 파일이에요", RULE, 2, 30))
yy = t1.top + t1.h + 50
o.append(robot(96, yy + 90))
o.append(txt(180, yy + 96, "모카는 3잔까지", 32, INK, weight=700))
o.append(arrow(420, yy + 122, 560, yy + 122, GRAY, None, 6, 22))
for k, (t_, f_, c_) in enumerate((("입구", "orders.py", DOOR), ("규칙", "order_rules.py", RULE), ("저장", "order_store.py", STORE))):
    hot = t_ == "규칙"
    o.append(nbox(590 + k * 420, yy + 26, 394, 192, t_, c_ if hot else "#A9B0BC", f'<span style="font-family:{MONO};font-size:27px">{f_}</span>', None, "nb-" + str(k), 38, fill="#EAF5EE" if hot else "#FFFFFF", subc=INK if hot else "#8A92A0"))
o.append(pulse(3, "nb-1"))
o.append(caption(yy + 244, "이미 “규칙”이라고 적힌 파일이 있으니, 새로 지어낼 까닭이 없어요", 3, size=34))
W("same", o, "자리가 있으면 에이전트도 그 자리를 써요. grep으로 규칙이 든 파일을 찾았어요. -l은 파일 이름만 보여 달라는 옵션이에요. mixed는 나누지 않은 코드에서 시작한 세 번, split은 1강처럼 세 칸으로 나눈 코드에서 시작한 세 번이에요. split은 세 번 모두 order_rules.py에 넣었어요. 이때는 AGENTS.md 같은 안내도 없었어요. 파일 이름과 그 안의 check_order만 보고 골랐어요. 다만 상수 이름은 나눈 코드에서도 MENU_MAX_QTY와 MAX_MOCHA로 갈렸어요. 구조가 정해 주는 것은 자리까지예요." + REALN)

o = [sec("changed")] + head(P1, "구조가 바꾼 것은 고친 자리예요. 토큰은 비슷했어요")
CH = [["맞게 고친 횟수", "3번 중 3번", "3번 중 3번", "같아요"], ["쓴 토큰", "14만 9천~15만 1천", "15만~15만 3천", "비슷해요"],
      ["규칙을 넣은 파일", "새 파일, 이름 두 가지", "모두 order_rules.py", "달라요"], ["웹 입구 orders.py", "3번 모두 고침", "3번 모두 그대로", "달라요"]]
o.append(table(96, 196, 1728, [("에이전트에게 맡긴 여섯 번", 460), ("나누지 않은 코드", 490), ("세 칸 코드", 490), ("", 288)], [[e(c) for c in r] for r in CH], 32, 120, attrs=STAGGER(1, 120), colors={(0, 3): GRAY, (1, 3): GRAY, (2, 3): RULE, (3, 3): RULE, (2, 1): RED, (3, 1): RED, (2, 2): RULE, (3, 2): RULE}))
o.append(note_box(96, 810, 1728, "까닭은 짐작이에요. 에이전트가 늘 들고 시작하는 " + b("시스템 프롬프트와 도구 설명", COST) + "이 커서, 코드를 읽는 몫의 차이가 묻힌 것 같아요.", COST, 2, 31))
o.append(caption(912, "“나누면 토큰이 줄어든다”는 이 실험에서 맞지 않았어요. 달라진 것은 사람이 찾고 검토할 파일이에요", 3, size=33))
W("changed", o, "구조가 도와준 것과 못 도와준 것을 나눠 봐요. 큰 모델은 섞인 코드도 스스로 나눠서 맞혔어요. 맞힌 횟수는 같고 쓴 토큰도 비슷해요. 토큰은 모델이 글을 세는 단위이고, 하네스 2강에서 본 것처럼 에이전트는 시작할 때부터 만 토큰 안팎을 들고 있고, 주고받을 때마다 그것을 다시 보내요. 달라진 것은 고친 자리예요. 나눈 코드에서는 웹 입구인 orders.py를 세 번 다 건드리지 않았어요. 고친 파일 수는 비슷했어요. 달라진 것은 어느 파일을 고쳤는지예요. 여섯 번의 토큰은 lab/records의 README.md에 있어요. 구조마다 세 번씩이라 횟수가 적어요. 이 표는 경향으로만 봐 주세요.")

# =====================================================================================================================
# Part 2: how much to read
# =====================================================================================================================
P2 = "2. 규칙 하나를 고칠 때 읽을 양"
o = [sec("window")] + head(P2, "모델은 건네받은 글만 보고 고쳐요")
for k, (f_, hh, c_) in enumerate((("orders.py", 430, RED), ("order_rules.py", 150, RULE))):
    xx = 96 + k * 884
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{xx}px;top:200px;width:844px;height:540px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:2px solid {LINE}"></div>')
    n_ = 13 if k == 0 else 4
    hot = 7 if k == 0 else 2
    ln = "".join(f'<div style="width:{(78, 55, 90, 40, 66, 84, 72, 48, 88, 60, 80, 36, 70)[j]}%;height:14px;border-radius:7px;background:{c_ if j == hot else "#D8DCE4"}"></div>' for j in range(n_))
    o.append(f'<div{fade(k + 1)} style="position:absolute;left:{xx + 50}px;top:260px;width:330px;height:{hh}px;box-sizing:border-box;border-radius:12px;border:4px solid {c_};background:{CW};padding:26px 24px;display:flex;flex-direction:column;gap:15px">{ln}</div>')
    o.append(txt(xx + 50, 206 + 8, m(f_, c_), 28, c_, order=k + 1))
    o.append(arrow(xx + 400, 335, xx + 500, 335, c_, k + 1, 7, 24))
    o.append(f'<div{fade(k + 1)} style="position:absolute;left:{xx + 520}px;top:260px;width:274px;height:150px;border-radius:16px;box-sizing:border-box;background:{INK};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">' + p("font-size:32px;font-weight:900;color:#FFFFFF", "모델") + p("font-size:24px;color:#C9D2E3", "대화 창에 든 글만 봐요") + '</div>')
    o.append(txt(xx + 420, 460, ("규칙, SQL, 로그인, 영수증이<br>한 파일에 있어서 다 건네요", "규칙만 든 파일 하나면<br>되는 일이 있어요")[k], 30, INK, order=k + 1))
o.append(caption(800, "고칠 줄은 하나인데 건넬 글의 양이 달라요. 얼마나 다른지 세어 봐요", 3, size=36))
W("window", o, "모델은 우리 프로젝트를 몰라요. 대화 창에 넣어 준 글이 아는 것의 전부예요. 모델이 한 번에 볼 수 있는 이 글을 컨텍스트라고 해요. 하네스 2강에서 규칙과 도구 설명이 이 자리를 얼마나 차지하는지 세어 봤어요. 주문 규칙 하나를 바꾸려면 섞인 코드에서는 orders.py를 통째로 건네야 해요. 규칙이 어디에 있는지 모르니까요. 나눈 코드에서는 규칙만 든 파일 하나로 되는 일이 있어요. 큰 모델은 스스로 파일을 찾아 읽어서 이 차이가 안 보였어요. 작은 모델에게 직접 건네 보면 보여요.")

T1, T2, T4 = toks("count", 0), toks("count", 1), toks("count", 2)
n_rule, n_mixed, n_all = T1["order_rules.py"], T2["lab/mixed/orders.py"], T4["모두"]
o = [sec("count")] + head(P2, f"규칙 파일은 {n_rule}토큰, 섞인 파일은 {n_mixed}토큰이에요")
y = 190
for k in (0, 1):
    r = SC["count"][k]
    tt = T(96, y, 1100, [("cmd", r["cmd"])] + [("out", l) for l in clean(r["out"]).split("\n")], 28, "터미널 · cafe-layers", fade(1) if k else "")
    o.append(tt.html()); y += tt.h + 24
    if k == 0:
        o.append(note_box(1240, tt.top + 30, 584, m("lab/count.py", DOOR) + "<br>파일을 로컬 모델에게 건네고 몇 토큰이었는지 물어봐요", DOOR, None, 28))
for k, (t_, v_, c_) in enumerate((("order_rules.py", n_rule, RULE), ("섞인 orders.py", n_mixed, RED))):
    yy = y + 34 + k * 116
    o.append(txt(96, yy + 14, t_, 31, c_, weight=700))
    w_ = v_ * 1250 / n_mixed
    o.append(f'<div{WIPE(2)} style="position:absolute;left:400px;top:{yy}px;width:{w_:.0f}px;height:80px;border-radius:12px;background:{c_}"></div>')
    o.append(txt(400 + w_ + 16, yy + 14, f"{v_}", 38, c_, weight=900, order=2))
o.append(note_box(1240, y - 200, 584, "규칙 하나를 고치려고 건네는 글이 " + b(f"{n_mixed / n_rule:.1f}배", RED) + " 차이 나요", RED, 2, 30))
o.append(why("토큰은 모델이 글을 세는 단위예요. 많이 건네면 느려지고, 유료 모델은 그만큼 돈을 받아요."))
W("count", o, f"건넬 글을 토큰으로 세어 봐요. count.py는 파일 내용을 로컬 모델에게 보내고, 모델이 받은 글이 몇 토큰이었는지 받아 적어요. 규칙 파일은 {n_rule}토큰, 나누지 않은 orders.py는 {n_mixed}토큰이에요. 앞에 lab/mixed가 붙은 것은 1강을 시작할 때의 섞인 파일을 옮겨 둔 거예요. 같은 글도 모델마다 토큰 수가 달라요. 토큰은 하네스 2강과 LLM API 과목에서 배웠어요." + MODELN)

o = [sec("both")] + head(P2, "주문 전체를 읽어야 할 때는 나눈 쪽이 더 많아요")
r = SC["count"][2]
t1 = T(96, 190, 1728, [("cmd", r["cmd"])] + [("out", l) for l in clean(r["out"]).split("\n")], 28, "터미널 · cafe-layers")
o.append(t1.html())
yy = t1.top + t1.h + 60
CO = {"order_rules.py": RULE, "order_service.py": FLOW, "order_store.py": STORE, "orders.py": DOOR}
sc_ = 1200 / n_all
o.append(txt(96, yy + 16, "네 파일 모두", 31, INK, weight=700))
xx = 400
for f_, c_ in CO.items():
    w_ = T4[f_] * sc_
    o.append(f'<div{WIPE(1)} style="position:absolute;left:{xx:.0f}px;top:{yy}px;width:{w_ - 4:.0f}px;height:84px;border-radius:8px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:27px;font-weight:700;color:#FFFFFF", str(T4[f_])) + '</div>')
    xx += w_
o.append(txt(xx + 14, yy + 16, str(n_all), 38, INK, weight=900, order=1))
o.append(txt(96, yy + 136, "섞인 orders.py", 31, RED, weight=700))
o.append(f'<div{WIPE(1)} style="position:absolute;left:400px;top:{yy + 120}px;width:{n_mixed * sc_:.0f}px;height:84px;border-radius:8px;background:{RED}"></div>')
o.append(txt(400 + n_mixed * sc_ + 14, yy + 136, str(n_mixed), 38, RED, weight=900, order=1))
o.append(note_box(96, yy + 262, 1728, b("규칙만 바꿀 때는 ", RULE) + "나눈 쪽이 적게 읽어요. " + b("주문의 흐름을 바꿀 때는 ", COST) + "네 파일을 다 읽어야 해서 더 많아요.", COST, 2, 33))
W("both", o, f"나누면 늘 적게 읽는 것은 아니에요. 주문이 어떻게 흘러가는지 처음부터 끝까지 알아야 할 때는 네 파일을 모두 읽어요. 합치면 {n_all}토큰으로, 섞인 파일 하나보다 많아요. import 줄과 함수 이름이 파일마다 되풀이되기 때문이에요. 파일을 네 번 여는 일도 더 들어요. 그래서 자주 하는 일이 무엇인지가 중요해요. 카페에서 자주 바뀌는 것은 한 번에 몇 잔까지 같은 규칙이에요. 흐름이 바뀌는 일은 드물어요." + MODELN)

o = [sec("try")] + head(P2, "로컬 모델에게 규칙 하나를 부탁하고 테스트로 채점해요")
ST = [("규칙과 파일을 건네요", "고친 파일을 전체 내용으로 답하게 해요", COST), ("답을 저장해요", "lab 폴더에 answer 파일로 남겨요", FLOW), ("복사본에 넣어요", "임시 폴더라 내 코드는 그대로예요", DOOR), ("테스트가 채점해요", "새 규칙 네 가지와 원래 주문 시험이에요", RULE)]
for k, (t_, d_, c_) in enumerate(ST):
    xx = 96 + k * 446
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{xx}px;top:200px;width:390px;height:300px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border-top:10px solid {c_};padding:28px 30px;display:flex;flex-direction:column;gap:14px">' + p(f"font-size:44px;font-weight:900;color:{c_}", str(k + 1)) + p(f"font-size:32px;font-weight:700;color:{INK};word-break:keep-all", t_) + p(f"font-size:26px;line-height:1.45;color:{SUB};word-break:keep-all", d_) + '</div>')
    if k < 3:
        o.append(arrow(xx + 396, 350, xx + 440, 350, GRAY, k + 2, 5, 16))
TK = F["lab/tasks.py"]
i_ = at("lab/tasks.py", '"mocha"')
ed = Ed(96, 550, 1728, TK[i_ - 1:i_ + 4], "tasks.py", 27, i_, None, fade(5), folder="cafe-layers › lab", lang="PY", min_fs=20)
o.append(ed.html())
o.append(note_box(96, ed.top + ed.h + 34, 1728, "괄호 안은 메뉴 번호, 잔 수, 나와야 할 상태 코드예요. 모카는 " + b("3번", RULE) + "이에요. 모델에게는 이 줄을 보여 주지 않아요", RULE, 5, 29))
W("try", o, "사람이 읽고 맞다고 하는 대신 테스트로 채점해요. lab/ask.py가 네 가지를 차례로 해요. 규칙 문장과 고칠 파일을 모델에게 보내고, 답을 파일로 남기고, 프로젝트를 임시 폴더로 복사해 답에 든 코드를 넣고, 테스트를 돌려요. 시험은 모카 3잔은 받고 4잔은 거절하는지, 다른 메뉴 4잔은 그대로 받는지, 품절은 여전히 막는지 네 가지예요. 여기에 원래 있던 주문 시험도 함께 돌려요. 모델은 LLM 과목에서 받아 둔 qwen3 4B예요. 내 컴퓨터에서 돌아서 키도 요금도 없어요. 코드를 읽어 보고 싶으면 lab/ask.py를 열어 봐요. 여든 줄이에요.")

o = [sec("first")] + head(P2, f"섞인 orders.py를 건넸더니 세 번 중 {sum(marks('mixed', 'mocha'))}번 맞았어요")
t1 = ask_term(96, 200, 1728, "mixed", "mocha", 36)
o.append(t1.html())
yy = t1.top + t1.h + 56
o.append(note_box(96, yy, 1728, m("3 failed", RED) + "는 테스트 열한 개 가운데 세 개가 실패했다는 뜻이에요. 세 개가 함께 실패한 까닭이 있을 거예요", RED, 1, 33))
o.append(note_box(96, yy + 100, 1728, "내 화면은 이 결과와 다를 수 있어요. 같은 부탁에도 모델은 매번 조금씩 다르게 답해서, 한 번이 아니라 세 번 시켜요", SUB, 2, 33))
o.append(caption(yy + 230, "틀린 답은 lab/answer-mixed-mocha-1.md에 그대로 남아 있어요. 열어 봐요", 3, size=36))
W("first", o, "섞인 파일을 건네고 모카 규칙을 부탁했어요. mixed는 1강을 시작할 때의 orders.py를 건네라는 뜻이고, mocha는 규칙 이름, 3은 횟수예요. 건넨 양은 규칙 문장과 답하는 방법까지 합친 토큰이라 앞에서 센 것보다 조금 많아요. 그래픽 장치 없이 코어 네 개로 돌리니 섞인 파일은 한 번에 1분 반, 규칙 파일만 건네면 30초 안팎이 걸렸어요. 그래픽 메모리가 있는 컴퓨터는 더 빨라요. 맞고 틀리는 것은 돌릴 때마다 달라요. 한 번 맞았다고 믿지 말고 여러 번 시켜서 비율로 봐요." + MODELN)

bad = answer_file("mixed", "mocha", 0, "orders.py")
k_ = next(i for i, l in enumerate(bad) if "order.qty > 3" in l)
o = [sec("guess")] + head(P2, "모델은 모카가 몇 번 메뉴인지 몰라서 1번이라고 짐작했어요")
ed = Ed(96, 200, 1728, bad[k_ - 2:k_ + 2], "answer-mixed-mocha-1.md", 29, k_ + 1, None, "", folder="cafe-layers › lab", lang="PY", min_fs=20)
o.append(ed.html())
o.append(ed.boxw(1, 2, "order.menuId == 1", lt(RED)))
yy = ed.top + ed.h + 50
MN = [["1번", "아메리카노", "4,500원"], ["2번", "라떼", "5,000원"], ["3번", "모카", "5,500원"], ["4번", "녹차", "4,800원"]]
o.append(table(96, yy, 800, [("번호", 200), ("메뉴", 340), ("값", 260)], MN, 30, 76, colors={(0, 0): RED, (0, 1): RED, (2, 0): RULE, (2, 1): RULE}, attrs=fade(2)))
o.append(note_box(980, yy + 20, 844, b("아메리카노가 막혀요", RED) + "<br>1번은 아메리카노예요. 넉 잔을 시킨 손님이 “모카는 3잔까지예요”를 봐요. 진짜 모카는 4잔도 들어가요", RED, 2, 32))
o.append(note_box(980, yy + 240, 844, "몇 줄 위에 " + m('menu["name"]', RULE) + "이 있는데도 못 봤어요. 긴 파일에서 필요한 줄을 놓쳤어요", OR, 3, 32))
W("guess", o, "틀린 답을 열어 보면 까닭이 보여요. 모델이 주석에 모카는 menuId 1로 가정했다고 적었어요. 모르는 것을 묻지 않고 짐작한 거예요. 우리 카페에서 1번은 아메리카노이고 모카는 3번이에요. 그래서 아메리카노 넉 잔이 막히고 모카는 그대로 들어가요. 시험 세 개가 함께 실패한 까닭이에요. 코드만 읽으면 그럴듯해요. 메뉴 이름을 이미 꺼내 둔 줄이 바로 위에 있었는데 쓰지 않았어요. 파일이 길고 하는 일이 많을수록 필요한 줄을 놓치기 쉬워요." + MODELN)

o = [sec("wide")] + head(P2, "규칙 파일만 건네니 세 번 모두 맞았어요")
t1 = ask_term(96, 190, 1728, "wide", "mocha", 28)
o.append(t1.html())
wa = answer_file("wide", "mocha", 0)
k_ = next(i for i, l in enumerate(wa) if l.startswith("def check_order"))
ed = Ed(96, t1.top + t1.h + 24, 1200, wa[k_:], "answer-wide-mocha-1.md", 27, k_ + 3, None, fade(1), folder="lab", lang="PY", min_fs=16)
o.append(ed.html())
j_ = next(i for i, l in enumerate(ed.lines) if "모카" in l and "if" in l)
o.append(ed.lsp(2, j_, 2, RULE)); o.append(lspot_off(3))
o.append(note_box(1340, ed.top + 20, 484, b(f"{one('wide', 'mocha')}토큰", RULE) + f"<br>섞인 파일은 {one('mixed', 'mocha')}토큰", RULE, 1, 29))
o.append(note_box(1340, ed.top + 190, 484, "메뉴 이름과 잔 수가 바로 앞에 있어서 " + b("짐작할 것이 없어요", RULE), RULE, 2, 29))
W("wide", o, "이번에는 order_rules.py 하나만 건넸어요. wide는 규칙 함수가 메뉴, 번호, 잔 수를 모두 받는 1강 끝의 모양이에요. 모델은 원래 있던 검사 아래에 두 줄을 더했어요. 메뉴 이름은 menu에 있고 잔 수는 qty에 있어요. 앞에서처럼 메뉴 번호를 짐작할 까닭이 없어요. 로그인이나 SQL처럼 이 일과 상관없는 줄도 안 보여요. 답도 짧아서 섞인 파일보다 세 배쯤 빨리 끝났어요." + MODELN)

# =====================================================================================================================
# Part 3: the wrong cut
# =====================================================================================================================
P3 = "3. 잘못 나누면 더 자주 틀려요"
NR, NS = F["lab/narrow/order_rules.py"], F["lab/narrow/order_service.py"]
o = [sec("narrow")] + head(P3, "규칙 함수가 잔 수를 안 받게 나눈 적이 있어요")
a_, s_ = at("lab/narrow/order_rules.py", "def check_order"), at("lab/narrow/order_service.py", "def place_order")
e1 = Ed(96, 190, 1160, NR[a_ - 1:], "order_rules.py", 30, a_, None, "", folder="lab › narrow", lang="PY", min_fs=16)
e2 = Ed(96, e1.top + e1.h + 30, 1160, NS[s_ - 1:s_ + 2], "order_service.py", 30, s_, None, "", folder="lab › narrow", lang="PY", min_fs=16)
o.append(e1.html()); o.append(e2.html())
o.append(e1.boxw(1, 0, "(menu, menu_id)", lt(COST)))
o.append(e2.boxw(1, 2, "check_order(menu, menu_id)", lt(COST)))
yy = e2.top + e2.h
o.append(note_box(1300, e1.top + 20, 524, "품절과 없는 메뉴만 볼 때는 " + b("이걸로 충분했어요", INK), RULE, 1, 31))
o.append(note_box(1300, e2.top + 20, 524, "순서 파일은 잔 수를 아는데 규칙에게 " + b("넘기지 않아요", COST), COST, 1, 31))
o.append(caption(yy + 60, "“모카는 3잔까지”를 더하려면 두 파일을 함께 고쳐야 해요. 모델은 둘 다 고칠까요?", 2, size=36))
W("narrow", o, "이 모양은 제가 처음 나눴을 때의 코드예요. 그때 규칙은 품절인지, 없는 메뉴인지 두 가지뿐이라 잔 수를 받을 까닭이 없었어요. 파일도 나뉘었고 시험도 통과하니 잘 나눈 줄 알았어요. 그런데 잔 수를 보는 규칙이 생기면 이야기가 달라져요. 규칙 함수가 잔 수를 모르니, 받는 쪽과 넘기는 쪽을 함께 고쳐야 해요. 모델에게 두 파일을 모두 건네고 같은 부탁을 했어요. MAX_QTY는 models.py가 불러 써서 남겨 뒀어요.")

assert right("narrow") == 0 and right("wide") == 9 and right("mixed") == 5   # the words on forgot and score say so
o = [sec("forgot")] + head(P3, "세 번 모두 틀렸어요. 잔 수를 넘기는 일을 빼먹었어요")
t1 = ask_term(96, 190, 1728, "narrow", "mocha", 32)
o.append(t1.html())
fb = [next(i for i in range(3) if not marks("narrow", "mocha")[i])]
fr = answer_file("narrow", "mocha", fb[0])
i_ = next(i for i, l in enumerate(fr) if l.startswith("def check_order"))
j_ = next(i for i, l in enumerate(fr) if "모카" in l and "if" in l)
ed = Ed(96, t1.top + t1.h + 30, 1160, [fr[i_]] + fr[j_:j_ + 2], f"answer-narrow-mocha-{fb[0] + 1}.md", 30, 1, None, fade(1), folder="lab", lang="PY", min_fs=16, nums=[i_ + 3, j_ + 3, j_ + 4])
o.append(ed.html())
o.append(ed.boxw(2, 0, "(menu, menu_id)", lt(COST)))
o.append(ed.boxw(2, 1, "qty", lt(RED)))
o.append(note_box(1300, ed.top + 16, 524, "받지도 않은 " + m("qty", RED) + "를 써요<br>모카를 주문하면 " + m("NameError", RED) + "가 나요", RED, 2, 31))
o.append(caption(ed.top + ed.h + 50, "규칙 두 줄은 맞아요. 그 규칙이 볼 값을 아무도 안 넘겼어요", 3, size=36))
W("forgot", o, "작은 모델은 두 파일을 함께 고치는 일에 약해요. 규칙 두 줄은 잘 적었어요. 그런데 함수의 괄호에는 qty가 없어요. 받지 않은 이름을 쓰면 파이썬은 NameError를 내요. 모카는 한 잔도 주문할 수 없게 됐어요. order_service.py는 받은 그대로 돌려줬어요. 세 번 모두 같은 실수예요. 나누기 전에는 없던 실패예요. 섞인 파일에서는 잔 수가 같은 함수 안에 있었으니까요. 파일을 나누면 값을 넘기는 자리가 새로 생기고, 거기가 새로 틀리는 자리가 돼요." + MODELN)

WR_ = F["order_rules.py"]
o = [sec("widen")] + head(P3, "규칙이 볼 만한 값은 처음부터 다 넘겨요")
sig0 = [_sp(SY["kw"], "def")]
def sigline(second, new):
    """One code line on a dark card with morph tokens."""
    q = lambda k, t, c: tok(k, _sp(c, t))
    parts = q("d", second[0], SY["kw"]) + q("f", second[1], SY["fn"]) + q("a", "(menu, menu_id", SY["var"]) + (q("q", ", qty", "#7EE787") if new else "") + q("z", second[2], SY["punc"])
    return parts
for k, (fn_, l0, y_) in enumerate((("order_rules.py", ("def ", "check_order", "):"), 210), ("order_service.py", ("    ", "check_order", ")"), 400))):
    for new in (False, True):
        at_ = (MORPH(1, f"mz{k}a") + f' id="mz{k}b"') if new else (MORPH_FROM() + f' id="mz{k}a"')
        o.append(f'<div{at_} style="position:absolute;left:96px;top:{y_}px;width:1100px;height:150px;box-sizing:border-box;border-radius:16px;background:{ED_BG};padding:22px 34px">' + p("font-size:22px;color:#8B949E", fn_) + p(f"margin-top:14px;font-family:{MONO};font-size:36px;white-space:pre", sigline(l0, new)) + '</div>')
o.append(note_box(1240, 226, 584, "받는 쪽에 " + m("qty", RULE) + "를 더해요", RULE, 1, 31))
o.append(note_box(1240, 416, 584, "넘기는 쪽도 한 번만 고쳐 두면, 다음 규칙부터는 " + b("규칙 파일만", RULE) + " 바뀌어요", RULE, 1, 31))
o.append(txt(96, 610, "나누기 전에 물어봐요", 30, SUB, weight=700, order=2))
for k, (t_, d_, c_) in enumerate((("무엇이 자주 바뀌나요?", "한 번에 몇 잔까지, 어떤 메뉴는 몇 잔부터", RULE), ("그 일이 한 파일에서 끝나나요?", "두 파일을 고쳐야 하면 넘기는 값을 늘려요", COST))):
    o.append(f'<div{rise(2)}{DELAY(k * 120)} style="position:absolute;left:{96 + k * 884}px;top:664px;width:844px;height:180px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c_};padding:30px 36px;display:flex;flex-direction:column;gap:12px">' + p(f"font-size:36px;font-weight:900;color:{c_}", t_) + p(f"font-size:29px;color:{INK}", d_) + '</div>')
o.append(why("주문에 든 값은 몇 개 안 돼요. 다 넘겨 두면 규칙이 늘어도 부르는 쪽을 안 고쳐요."))
W("widen", o, "고치는 방법은 간단해요. 규칙 함수가 주문에 든 값을 다 받게 해요. 1강 끝의 코드가 이 모양이에요. 지금 쓰지 않는 값까지 넘기는 것이 어색해 보일 수 있어요. 하지만 주문에 든 값은 메뉴, 번호, 잔 수뿐이고, 규칙은 이 값들을 보고 생겨요. 다만 앱에 있는 모든 것을 넘기라는 뜻은 아니에요. 데이터베이스 연결이나 요청 객체를 넘기면 안쪽이 다시 바깥쪽을 알게 돼요. 나누는 자리를 정할 때는 앞으로 자주 바뀔 일을 하나 떠올리고, 그 일이 몇 파일에서 끝나는지 세어 봐요.")

o = [sec("score")] + head(P3, "규칙 세 가지를 세 번씩 부탁하고 세어 봤어요")
hx, hy, cwid, rh = 640, 200, 300, 186
for j, (_, t_) in enumerate(TASKS):
    o.append(txt(hx + j * cwid, hy, t_, 28, SUB, weight=700))
o.append(txt(hx + 3 * cwid, hy, "맞은 횟수", 28, SUB, weight=700))
for i, (s_, t_, c_) in enumerate(SHAPES):
    yy = hy + 62 + i * rh
    o.append(f'<div style="position:absolute;left:96px;top:{yy}px;width:1728px;height:2px;background:{LINE}"></div>')
    o.append(txt(96, yy + 42, t_, 33, c_, weight=900)); o.append(txt(96, yy + 94, f"평균 {given(s_)}토큰을 건넸어요", 26, SUB))
    for j, (k_, _) in enumerate(TASKS):
        o.append(f'<div{STAGGER(i + 1, 60)} style="position:absolute;left:{hx + j * cwid}px;top:{yy + 60}px;display:flex;flex-direction:row;gap:14px">'
                 + "".join(f'<div style="width:62px;min-width:62px;flex:none;height:62px;border-radius:50%;box-sizing:border-box;{"background:" + RULE if ok else "background:#FFFFFF;border:5px solid " + RED};display:flex;align-items:center;justify-content:center">' + p(f"font-size:30px;font-weight:900;color:{'#FFFFFF' if ok else RED}", "✓" if ok else "✕") + '</div>' for ok in marks(s_, k_)) + '</div>')
    o.append(txt(hx + 3 * cwid, yy + 38, f'{right(s_)}<span style="font-size:34px"> / 9</span>', 72, c_, weight=900, order=i + 1))
SCORE_CAPTION = "잘못 나눈 코드가 안 나눈 코드보다 더 틀렸어요. 차례로 5번, 0번, 9번 맞았어요"
o.append(caption(880, SCORE_CAPTION, 4, size=36))
W("score", o, "녹차와 합계 규칙도 같은 방법으로 세 번씩 시켰어요. 모두 스물일곱 번이에요. 나누지 않은 코드에서 틀린 네 번은 모두 메뉴 번호를 1번이라고 짐작한 답이에요. 합계 규칙은 메뉴 번호를 짐작할 일이 없었고 세 번 다 맞았어요. 잔 수를 안 넘기는 코드에서는 아홉 번 모두 받지 않은 qty를 썼어요. 다 넘겨받는 코드는 아홉 번 모두 맞았어요. 파일을 나눴다는 사실보다 어디를 나눴는지가 더 중요했어요. 건넨 글이 두 번째로 적었던 가운데 줄이 가장 많이 틀렸으니, 토큰이 적다고 꼭 잘하는 것도 아니에요." + MODELN)

o = [sec("fair")] + head(P3, "이 표는 나눈 쪽에 유리한 시험이에요")
for k, (t_, d_, c_) in enumerate((("파일을 제가 골라 줬어요", "진짜로 일할 때는 어느 파일을 볼지부터 모델이나 사람이 정해야 해요", COST), ("규칙을 바꾸는 일만 시켰어요", "흐름을 바꾸거나 화면을 더하는 일이면 결과가 달라질 수 있어요", COST), ("세 번째 모양은 두 번째의 실패를 보고 고쳤어요", "처음부터 잘 나눈 것이 아니라, 틀리는 것을 보고 다시 나눴어요", COST), ("모양마다 아홉 번뿐이에요", "작은 모델 하나로 받은 결과라 경향으로만 봐요", COST))):
    yy = 196 + k * 158
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:138px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c_};display:flex;flex-direction:column;justify-content:center;gap:8px;padding:0 40px">' + p(f"font-size:35px;font-weight:700;color:{INK}", t_) + p(f"font-size:28px;color:{SUB}", d_) + '</div>')
o.append(caption(860, "그래도 하나는 얻어 가요. 자주 바뀔 일이 한 파일에서 끝나는지 직접 재 볼 수 있어요", 5, size=35))
W("fair", o, "결과를 볼 때는 어떻게 잰 것인지도 함께 봐요. 어떤 파일을 건넬지 제가 골라 줬어요. 규칙을 바꾸는 일만 시켰으니 규칙 파일을 따로 둔 쪽에 유리해요. 세 번째 모양은 두 번째가 틀리는 것을 보고 고친 거예요. 이것은 흠이면서 오늘 배울 점이기도 해요. 처음부터 맞게 나누기는 어려워요. 시켜 보고, 어디서 틀리는지 읽고, 다시 나누면 돼요. 다른 사람이 낸 숫자를 볼 때도 같은 것을 물어봐요. 무엇을 시켰고, 몇 번 했고, 누구에게 유리한 시험인가요.")
