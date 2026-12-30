# Helpers and slides of 1강, cover to part 3. Run through gen.py, which defines the rest.

def note_box(x, y, w, text, color, order=None, size=28):
    """A plain line of text with a colored bar on its left."""
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y:.0f}px;width:{w}px;box-sizing:border-box;padding-left:24px;border-left:6px solid {color}">'
            + p(f"font-size:{size}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')


def b(t, c=INK):
    return f'<b style="color:{c}">{e(t)}</b>'


def m(t, c=INK):
    return f'<span style="font-family:{MONO};font-weight:700;color:{c}">{e(t)}</span>'


def rng(code, start, end=None):
    """(first, last) line numbers from the line that starts with start to the one that starts with end (or the last line)."""
    a = next(k for k, l in enumerate(code) if l.startswith(start))
    z = len(code) - 1 if end is None else next(k for k, l in enumerate(code) if k >= a and l.startswith(end))
    return a + 1, z + 1


def card(x, y, w, h, color, title, text, order=None, fs=28, tfs=34):
    at = rise(order) if order else ""
    return (f'<div{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-top:8px solid {color};background:#FFFFFF;border-radius:0 0 16px 16px;padding:26px 32px;display:flex;flex-direction:column;gap:14px">'
            + p(f"font-size:{tfs}px;font-weight:900;color:{color};word-break:keep-all;line-height:1.3", title) + p(f"font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", text) + '</div>')





def out_rows(scene, i=0, tail=None):
    """The command of a scene and the lines it printed, a traceback colored like the terminal of the other decks."""
    r = SC[scene][i]
    ls = [l for l in clean(r["out"]).split("\n")]
    rows = [("cmd", r["cmd"])]
    if tail and len(ls) > tail:
        rows.append(("dim", f"(위쪽 {len(ls) - tail}줄은 줄였어요)"))
        ls = ls[-tail:]
    for l in ls:
        k = "ok" if re.match(r"\d+ passed|주문을 받|\d+번 주문을 받", l) else "err" if re.match(r"\d+ failed|주문을 못|FAILED|E  |order_rules\.OrderError", l) else logkind(l)
        rows.append((k, l))
    return rows


def passed(scene):
    return clean(SC[scene][0]["out"]).split("\n")[-1]


def zone(x, y, w, h, title, color, sub="", order=None, tid=None, fill="#FFFFFF", tfs=38, attrs=""):
    """One of the places code lives in: a colored box with its name and one line under it."""
    at = (rise(order) if order else "") + attrs
    idt = f' id="{tid}"' if tid else ""
    return (f'<div{idt}{at} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:18px;background:{fill};border:5px solid {color};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:0 16px">'
            + p(f"font-size:{tfs}px;font-weight:900;color:{color};white-space:nowrap", title)
            + (p(f"font-size:26px;line-height:1.4;color:{INK};text-align:center;word-break:keep-all", sub) if sub else "") + '</div>')


def legend(x, y, items, gap=40, size=27):
    """Color names in a row: a small square and a word."""
    cells = "".join(f'<div style="display:flex;flex-direction:row;align-items:center;gap:12px"><div style="width:26px;height:26px;border-radius:6px;background:{c}"></div>' + p(f"font-size:{size}px;font-weight:700;color:{c};white-space:nowrap", t) + '</div>' for t, c in items)
    return f'<div style="position:absolute;left:{x}px;top:{y}px;display:flex;flex-direction:row;gap:{gap}px">{cells}</div>'


S0, R1, R2 = F["start/orders.py"], F["steps/1-rules/orders.py"], F["steps/2-store/orders.py"]
RULE1, RULES = F["steps/1-rules/order_rules.py"], F["end/order_rules.py"]
ST, SV1, SV, ORD, PH = F["end/order_store.py"], F["steps/3-service/order_service.py"], F["end/order_service.py"], F["end/orders.py"], F["end/phone_order.py"]
TRY = F["first_try.py"]
LN = FACTS["lines"]

# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · 풀스택 코드 구조 1강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:100px;font-weight:900;line-height:1.16;color:#F6F5F1">규칙을 웹에서<br>떼어 내기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">전화 주문도 웹 주문도<br>같은 규칙을 지나가게 해요</p>']
def cbox(x, y, w, h, t, c, od):
    return (f'<div{rise(od)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:20px;border:5px solid {c};background:rgba(255,255,255,.05);display:flex;align-items:center;justify-content:center">'
            + p(f"font-size:40px;font-weight:900;color:{c};white-space:nowrap", t) + '</div>')
cov += [cbox(1060, 250, 250, 130, "웹 주문", lt(DOOR), 2), cbox(1060, 660, 250, 130, "전화 주문", lt(DOOR), 2), cbox(1500, 420, 280, 200, "주문 규칙", lt(RULE), 3),
        arrow(1326, 330, 1484, 470, lt(DOOR), 4, 7, 26), arrow(1326, 710, 1484, 570, lt(DOOR), 4, 7, 26)]
W("cover", cov, "입구가 둘이어도 주문 규칙은 한 곳에 두는 법을 배워요. 이 강의는 풀스택 코드 구조 과목의 첫 강의예요. FastAPI 19강에서 끝낸 카페 API를 그대로 받아서, 기능은 그대로 두고 코드의 자리만 옮겨요. 이런 생각을 클린 아키텍처라고 불러요. 이름은 거창하지만 오늘 지킬 규칙은 하나예요. 주문 규칙이 FastAPI도 데이터베이스도 모르게 두는 거예요. 2강에서는 Next.js 앱에서 같은 일을 하고, 3강과 4강에서는 에이전트와 함께 고칠 때 이 구조가 어떻게 쓰이는지 봐요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the phone order
# =====================================================================================================================
P1 = "1. 전화 주문을 받아 보니"
o = [sec("ask")] + head(P1, "전화로 받은 주문을 터미널에서 넣고 싶어요")
o.append(note_box(96, 200, 640, b("사장님의 부탁", DOOR) + "<br>단골은 전화로 주문해요. 받아 적은 주문을 터미널에서 바로 넣고 싶어요. 품절이면 막아 주고, 영수증도 똑같이 가야 해요.", DOOR, None, 31))
o.append(note_box(96, 480, 640, b("떠오르는 방법", RULE) + "<br>주문 받는 함수는 이미 있어요. " + m("orders.py", RULE) + "의 " + m("create_order", RULE) + "를 불러 쓰면 될 것 같아요.", RULE, 1, 31))
ed = PYED(790, 200, 1034, TRY, 1, len(TRY), 30, fname="first_try.py")
o.append(ed.html())
o.append(ed.boxw(2, ed.find("from orders"), "from orders import create_order", RULE))
o.append(ed.under(3, ed.find("print("), 'BackgroundTasks()', OR))
o.append(ed.under(3, ed.find("print("), '{"id": 1}', OR))
o.append(note_box(96, 760, 640, b("웹이 넣어 주던 것", OR) + "<br>FastAPI가 " + m("Depends", OR) + "로 채우던 값을 손으로 넣어요. 회원 1번은 시작 파일에 든 ‘전화 주문’이에요.", OR, 3, 31))
o.append(caption(ed.top + ed.h + 50, "품절인 라떼와 파는 모카를 하나씩 넣어 봐요", 4, size=36, x=790, w=1034))
W("ask", o, "있는 함수를 터미널에서 불러 보는 데서 시작해요. 사장님이 전화 주문을 넣고 싶어 해요. 웹 주문을 받는 create_order가 이미 있으니 새로 짜지 말고 불러 써 봐요. 웹에서는 FastAPI가 로그인한 회원, 데이터베이스 연결, 뒤에 할 일 목록을 넣어 줬어요. 터미널에는 FastAPI가 없으니 우리가 직접 만들어 넣어요. with pool은 19강에서 만든 연결 풀을 열고, connect로 연결 하나를 빌려요. 회원 1번은 시작 파일의 cafe.sql이 넣어 주는 '전화 주문' 회원이에요. 로그인은 하지 않아요.")

o = [sec("traceback")] + head(P1, "품절이라고 알려 주면 되는데, 오류 화면이 나와요")
t1 = T(96, 200, 1728, out_rows("first", 0), 27, "터미널 · cafe-layers")
o.append(t1.html())
i_ = t1.find("fastapi.exceptions")
o.append(t1.box(1, i_, "fastapi.exceptions.HTTPException: 400", RED))
o.append(t1.under(2, i_, "라떼는 품절이에요", RULE))
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, m("HTTPException(400)", RED) + "<br>웹 손님에게 하는 말이에요. 400은 브라우저와 주고받는 번호라 터미널에서는 쓸 데가 없어요.", RED, 1, 31))
o.append(note_box(974, yy, 850, b("정말 하고 싶은 말", RULE) + "<br>“라떼는 품절이에요” 한 줄이에요. 이 말이 웹의 말 속에 갇혀 있어요.", RULE, 2, 31))
o.append(caption(yy + 200, "try로 잡아도, 전화 프로그램이 FastAPI를 알아야 해요", 3, size=36))
W("traceback", o, "품절을 알리는 말이 웹의 오류로만 나와요. create_order는 품절이면 HTTPException을 던져요. 웹에서는 FastAPI가 이 오류를 받아 400 응답으로 바꿔 줘요. 터미널에는 받아 줄 FastAPI가 없으니 프로그램이 그대로 멈춰요. try로 HTTPException을 받아서 detail만 찍을 수도 있어요. 그러면 전화 주문 프로그램까지 FastAPI와 상태 코드를 알아야 해요. 전화를 받는 일과 웹은 상관이 없는데 말이에요." + REALN)

o = [sec("noreceipt")] + head(P1, "모카는 저장됐는데, 영수증을 보낼 작업이 없어요")
t1 = T(96, 196, 1180, out_rows("first", 1) + out_rows("first", 2), 25, "터미널 · cafe-layers")
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 24, 1180, out_rows("first", 3), 25, "영수증 작업이 몇 개 줄 서 있나요", fade(1))
o.append(t2.html())
i_ = len(t2.lines) - 1
o.append(t2.box(2, i_, "0", RED))
o.append(note_box(1320, 206, 504, b("주문은 저장됐어요", RULE) + "<br>모카 두 잔이 표에 있어요", RULE, None, 30))
o.append(note_box(1320, t2.top + 4, 504, b("작업은 0개", RED) + "<br>웹으로 주문하면 1개가 생겨요", RED, 2, 30))
yy = t2.top + t2.h + 44
o.append(note_box(96, yy, 1728, m("tasks.add_task(add_job, …)", OR) + "은 “답을 보낸 뒤에 해 줘”라고 " + b("FastAPI에게 맡기는", OR) + " 말이에요. 터미널에는 맡아 줄 FastAPI가 없어서, 적어만 두고 아무도 하지 않아요.", OR, 3, 31))
o.append(caption(yy + 150, "오류도 없이 조용히 빠져서, 손님이 영수증을 찾을 때까지 몰라요", 4, RED, 36))
W("noreceipt", o, "정상 주문은 더 곤란해요. 겉으로는 성공인데 할 일 하나가 빠졌어요. 18강에서 주문이 들어오면 영수증 작업을 Redis에 줄 세우게 만들었어요. 그 일을 BackgroundTasks에 적어 두면, 답을 보낸 뒤에 FastAPI가 꺼내서 실행해 줘요. 터미널에서는 목록에 적기만 하고 끝나요. LLEN은 줄의 길이를 세는 Redis 명령이고, -n 2는 이 강의가 쓰는 2번 칸이에요. 앞의 품절은 화면이 멈추니 바로 알지만, 이쪽은 아무 말이 없어요." + REALN)

o = [sec("four")] + head(P1, "주문 함수 하나가 네 가지 일을 하고 있어요")
a_, z_ = rng(S0, '@router.post(""', "    return saved")
ed = PYED(96, 190, 1160, S0, a_, z_, 25)
o.append(ed.html())
def lines(ed, needle, n, c, od):
    return ed.tint(od, ed.find(needle), n, c, 0.34)
i_sel, i_none, i_ins, i_task = ed.find("sql = f\"SELECT"), ed.find("if menu is None"), ed.find('sql = f"""'), ed.find("tasks.add_task")
o += [ed.tint(1, 0, 7, DOOR, 0.30), ed.tint(2, i_none, 4, RULE, 0.34), ed.tint(3, i_sel, 2, STORE, 0.42), ed.tint(3, i_ins, 5, STORE, 0.42), ed.tint(4, i_task, 1, FLOW, 0.5)]
for od, (yk, t_, d_, c_) in enumerate(((ed.ly(0), "입구", "주소, 상태 코드, 로그인. 웹의 말로 묻고 답해요", DOOR), (ed.ly(i_none) - 10, "규칙", "없는 메뉴와 품절은 못 팔아요", RULE),
                                  (ed.ly(i_ins) + 4, "저장", "메뉴를 읽고 주문을 적는 SQL이에요", STORE), (ed.ly(i_task) - 56, "순서", "저장이 끝나면 영수증을 맡겨요", FLOW)), 1):
    o.append(note_box(1310, yk, 514, b(t_, c_) + "<br>" + d_, c_, od, 29))
o.append(caption(ed.top + ed.h + 34, "전화 주문에는 초록, 갈색, 보라만 필요한데 파란 줄과 붙어 있어요", 5, size=35))
W("four", o, "색을 칠해 보면 왜 못 불러 쓰는지 보여요. 파랑은 웹 손님을 맞는 일이에요. 주소와 상태 코드와 로그인이 여기 있어요. 초록은 가게의 규칙이에요. 없는 메뉴는 못 팔고 품절도 못 팔아요. 갈색은 데이터베이스에 묻고 적는 일이에요. 보라는 일의 순서예요. 저장이 끝나면 영수증을 맡겨요. 초록 안에도 HTTPException이라는 파란 말이 섞여 있어요. 짧은 앱에서는 이렇게 한곳에 모인 코드가 읽기 편해요. 입구가 하나 더 생기면서 불편해진 거예요.")

o = [sec("big", "magic")] + head(P1, "규칙은 가운데 두고, 아무것도 모르게 해요")
o.append(zone(96, 330, 380, 330, "입구", DOOR, "웹 주문, 전화 주문<br>묻고 답하는 말이<br>저마다 달라요", None, "z-door"))
o.append(zone(770, 200, 380, 200, "규칙", RULE, "무엇을 못 파나요?", 1, "z-rule", "#EAF5EE"))
o.append(zone(770, 590, 380, 200, "순서", FLOW, "규칙 보고, 저장하고,<br>영수증 맡기기", 2, "z-flow"))
o.append(zone(1444, 330, 380, 330, "저장", STORE, "SQL로 메뉴를 읽고<br>주문을 적어요", 2, "z-store"))
o += [arrow(490, 560, 752, 670, DOOR, 2, 6, 24), arrow(960, 576, 960, 416, FLOW, 2, 6, 24), arrow(1164, 670, 1428, 560, FLOW, 2, 6, 24)]
o.append(p(f"position:absolute;left:1184px;top:206px;width:560px;font-size:30px;line-height:1.45;font-weight:700;color:{RULE};word-break:keep-all", "나가는 화살표가 없어요.<br>누가 부르는지 몰라요", rise(3)))
o.append(note_box(96, 836, 1728, "화살표는 " + b("누가 누구를 부르는지", INK) + "예요. " + b("안쪽은 바깥쪽을 몰라요.", RULE) + " 이 방향이 클린 아키텍처의 의존성 규칙이에요.", RULE, 4, 32))
o.append(p(f"position:absolute;left:126px;top:910px;width:1698px;font-size:28px;line-height:1.45;color:{SUB};word-break:keep-all", "순서가 저장을 바로 부르는 것은 원래 글보다 느슨한 모양이에요. 왜 여기까지만 하는지는 32쪽에서 봐요", rise(4)))
W("big", o, "오늘 만들 모양이에요. 색은 앞 장과 같아요. 가운데 초록이 규칙이고, 규칙에서 나가는 화살표가 없어요. 규칙은 자기를 웹이 부르는지 전화가 부르는지, 메뉴가 PostgreSQL에서 왔는지 몰라요. 그래서 바깥이 무엇으로 바뀌어도 그대로예요. 원래 글에는 원이 네 겹으로 그려져 있어요. 글쓴이도 겹의 수는 예시라고 적었고, 지켜야 할 것은 방향이에요. 다만 원래 글대로라면 순서도 저장을 몰라야 해요. 우리는 순서가 저장을 바로 부르게 두고, 규칙에서 나가는 화살표만 막아요. 그 까닭은 32쪽에서 얘기해요. 이 과목에서는 입구, 규칙, 저장 세 칸을 두고, 셋을 차례로 부르는 순서를 작은 파일 하나로 적어요. 폴더 이름이나 겹의 수는 외우지 않아도 돼요.")

# =====================================================================================================================
# Part 2: the rules
# =====================================================================================================================
P2 = "2. 규칙부터 떼어 내기"
o = [sec("rulefile")] + head(P2, "규칙만 담은 파일은 import가 한 줄도 없어요")
ed = PYED(96, 196, 960, RULE1, 1, len(RULE1), 30, fname="order_rules.py")
o.append(ed.html())
o.append(ed.boxw(1, 4 + 0, "check_order(menu, menu_id)", RULE))
o.append(ed.under(2, ed.find("raise OrderError"), "OrderError", OR))
o.append(ed.under(2, ed.find("raise OrderError", 1), "OrderError", OR))
o.append(note_box(1110, 206, 714, b("받은 값만 봐요", RULE) + "<br>메뉴를 어디서 읽었는지 묻지 않아요. 딕셔너리 하나면 돼요", RULE, 1, 30))
o.append(note_box(1110, 376, 714, m("OrderError", OR) + "<br>우리가 이름 붙인 오류예요. 상태 코드가 없어요", OR, 2, 30))
t1 = T(96, ed.top + ed.h + 28, 1728, [(k, l) for k, l in out_rows("rule_alone", 0)[:1]] + [out_rows("rule_alone", 1)[0], ("dim", "(위쪽은 줄였어요)"), out_rows("rule_alone", 1)[-1]], 24, "터미널 · 서버도 데이터베이스도 없이", fade(3))
o.append(t1.html())
o.append(why("규칙이 바뀌면 이 파일만 열어요. 웹과 SQL 사이에서 규칙을 찾아다니지 않아요.", 4))
W("rulefile", o, "규칙을 떼면 파이썬 문법만 남아요. order_rules.py에는 import가 없어요. check_order는 메뉴 하나를 받아서 팔 수 없으면 OrderError를 던지고, 팔 수 있으면 아무것도 안 해요. 이 함수는 서버를 켜지 않고도 불러 볼 수 있어요. 모카를 넣으면 아무 말이 없고, 라떼를 품절로 넣으면 OrderError가 나와요. class OrderError(Exception)은 파이썬 클래스에서 배운 상속이에요. 안은 비워 두고 이름만 새로 붙였어요." + REALN)

o = [sec("words")] + head(P2, "OrderError를 입구마다 자기 말로 바꿔 전해요")
o.append(zone(96, 400, 460, 220, "규칙", RULE, m("OrderError", RULE) + "<br>라떼는 품절이에요", None, "z-rule", "#EAF5EE"))
o.append(arrow(576, 470, 836, 330, SUB, 1, 5, 22, dash=True)); o.append(arrow(576, 550, 836, 690, SUB, 2, 5, 22, dash=True))
o.append(p(f"position:absolute;left:860px;top:206px;font-size:32px;font-weight:900;color:{DOOR}", "웹 입구", rise(1)))
t1 = T(860, 260, 964, [("err", clean(SC["web"][1]["out"]))], 28, "웹 손님이 받는 답 · 상태 코드 400", rise(1))
o.append(t1.html())
o.append(p(f"position:absolute;left:860px;top:566px;font-size:32px;font-weight:900;color:{DOOR}", "전화 입구", rise(2)))
t2 = T(860, 620, 964, [("err", clean(SC["phone"][0]["out"]))], 28, "사장님 터미널", rise(2))
o.append(t2.html())
o.append(caption(850, "점선은 던진 오류가 부른 쪽으로 돌아가는 길이에요. 번역은 입구가 해요", 3, size=36))
o.append(why("규칙이 400을 말하면 전화 입구가 400을 알아들어야 해요. 새 입구마다 그 짐이 늘어요.", 4))
W("words", o, "같은 규칙이 입구마다 다른 모양으로 전해져요. 점선은 앞 그림의 화살표와 달라요. 규칙이 누구를 부르는 게 아니라, 던진 오류가 자기를 부른 쪽으로 되돌아가는 길이에요. 웹 입구는 OrderError를 받아 400 응답으로 바꿔요. 전화 입구는 한 줄로 찍어요. 나중에 메신저 주문을 받으면 그 입구는 말풍선으로 바꾸면 돼요. 규칙은 그때도 그대로예요. 외국 손님이 여럿인 가게에서 주방은 한 가지 말만 하고, 통역은 손님을 맞는 사람이 하는 것과 비슷해요. 오른쪽 두 답은 4파트에서 전화 입구까지 붙인 코드로 받은 진짜 출력이에요." + REALN)

o = [sec("swap")] + head(P2, "규칙 네 줄이 check_order로 옮겨 가요")
a0 = next(k for k, l in enumerate(S0) if l.startswith("    if menu is None")) + 1
e1 = PYED(96, 200, 1728, S0, a0, a0 + 3, 28)
o.append(p(f"position:absolute;left:96px;top:{e1.top + e1.h + 26}px;font-size:30px;font-weight:700;color:{RULE}", "규칙을 부르고, 웹의 말로 바꾸는 일만 남아요", rise(1)))
a1 = next(k for k, l in enumerate(R1) if l.startswith("    try:")) + 1
e2 = PYED(96, e1.top + e1.h + 86, 1728, R1, a1, a1 + 3, 28, attrs=rise(1))
o.append(e1.html()); o.append(e2.html())
o.append(e1.tint(None, 0, 4, RED, 0.18))
o.append(e2.boxw(2, 1, "check_order(menu, order.menuId)", RULE))
o.append(e2.under(3, 3, "HTTPException(status_code=400, detail=str(error))", DOOR))
yy = e2.top + e2.h + 46
o.append(note_box(96, yy, 830, m("except OrderError", RULE) + "<br>규칙에 걸린 것만 받아요. 다른 오류는 그대로 500이 돼요", RULE, 2, 30))
o.append(note_box(974, yy, 850, m("str(error)", DOOR) + "<br>오류를 만들 때 적은 말, “라떼는 품절이에요”예요", DOOR, 3, 30))
W("swap", o, "orders.py에서 바뀐 곳은 이 네 줄이에요. 규칙을 부르고, 걸리면 웹의 말로 바꿔서 다시 던져요. except 뒤에 OrderError라고 이름을 적는 게 중요해요. Exception이라고 넓게 적으면 우리 코드의 실수까지 손님 잘못인 400으로 답하게 돼요. 줄 수는 줄지 않았어요. 규칙이 다른 파일로 옮겨 갔으니 오히려 늘었어요. 얻은 것은 규칙을 다른 입구도 부를 수 있다는 점이에요.")

o = [sec("steps48")] + head(P2, "하나 옮길 때마다 테스트 48개를 돌려요")
t1 = T(96, 196, 1200, out_rows("t_rules"), 28, "터미널 · cafe-layers")
o.append(t1.html())
o.append(t1.box(1, len(t1.lines) - 1, "48 passed", SRV))
o.append(note_box(1340, 206, 484, b("응답은 한 글자도 안 바뀌어요", SRV) + "<br>12강부터 쌓은 테스트가 웹 손님인 척 확인해 줘요", SRV, 1, 30))
STP = [("규칙", "order_rules.py", RULE, passed("t_rules")), ("저장", "order_store.py", STORE, passed("t_store")), ("순서", "order_service.py", FLOW, passed("t_service"))]
for k, (t_, f_, c_, ps) in enumerate(STP):
    x_ = 96 + k * 590
    o.append(f'<div{rise(2)}{DELAY(k * 120)} style="position:absolute;left:{x_}px;top:520px;width:548px;height:230px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {c_};padding:28px 32px;display:flex;flex-direction:column;gap:12px">'
             + p(f"font-size:34px;font-weight:900;color:{c_}", f"{k + 1}. {t_} 옮기기") + p(f"font-family:{MONO};font-size:27px;color:{INK}", f_) + p(f"font-family:{MONO};font-size:27px;font-weight:700;color:{SRV}", ps.split(" in ")[0]) + '</div>')
    if k < 2:
        o.append(arrow(x_ + 552, 635, x_ + 586, 635, SUB, 2, 5, 14))
o.append(caption(800, "동작은 그대로 두고 자리만 옮기는 일을 리팩터링이라고 해요", 3, size=36))
o.append(why("한꺼번에 옮기고 빨간 불이 켜지면 셋 중 무엇이 틀렸는지 찾아야 해요.", 4))
W("steps48", o, "옮길 때마다 테스트를 돌려서 웹 손님이 받는 답이 그대로인지 확인해요. 테스트 48개는 19강 끝의 것이고 한 줄도 안 고쳤어요. 규칙, 저장, 순서 차례로 세 번 옮기고 세 번 돌려요. 커밋도 그때마다 하면 틀렸을 때 바로 앞으로 돌아갈 수 있어요. 테스트가 없었다면 옮긴 뒤에 화면을 하나하나 눌러 봐야 했을 거예요. 구조를 바꾸기 전에 테스트부터 있어야 하는 까닭이에요." + TESTN)

# =====================================================================================================================
# Part 3: the store and the order of work
# =====================================================================================================================
P3 = "3. SQL과 순서 옮기기"
o = [sec("store")] + head(P3, "주문의 SQL은 order_store.py 한곳에 모아요")
ed = PYED(96, 186, 1160, ST, 1, len(ST), 23, fname="order_store.py", lh=1.32, min_fs=18)
o.append(ed.html())
heads = [(l, k) for k, l in enumerate(ST) if l.startswith("def ")]
TX = [("find_menu", "메뉴 하나 읽기"), ("add_order", "주문 적기"), ("list_orders", "주문 목록. 회원 번호가 없으면 모두"), ("set_status", "접수를 완료로 바꾸기")]
for k, ((l, i_), (n_, d_)) in enumerate(zip(heads, TX)):
    o.append(ed.lsp(k + 1, i_, 1, STORE))
    o.append(note_box(1310, 210 + k * 150, 514, m(n_, STORE) + "<br>" + d_, STORE, k + 1, 29))
o.append(lspot_off(5))
o.append(note_box(1310, 830, 514, "넷 다 " + m("conn", OR) + "을 받아서 써요. 여기서 연결을 열지 않아요", OR, 5, 29))
o.append(why("14강처럼 SQL을 SQLAlchemy로 바꾸는 날, 고칠 곳이 이 파일에 모여 있어요.", 5))
W("store", o, "저장 파일에는 SQL만 있어요. 함수 이름은 무엇을 하는지로 붙이고, 어떻게 하는지는 안에 숨겨요. 부르는 쪽은 find_menu가 PostgreSQL에 묻는지 Redis에 묻는지 몰라도 돼요. conn을 받아서 쓰는 점을 눈여겨봐요. 연결을 언제 열고 언제 COMMIT할지는 바깥이 정해요. 그래야 메뉴 읽기와 주문 적기가 한 트랜잭션에 묶여요. 테스트도 자기 연결을 넣어 주고 끝나면 ROLLBACK할 수 있어요.")

o = [sec("storeuse")] + head(P3, "orders.py에서 SQL이 사라지고 이름만 남아요")
a_, z_ = rng(S0, "def read_orders", "    return conn.execute(sql")
e1 = PYED(96, 200, 1728, S0, a_, z_, 26)
a2, z2 = rng(ORD, "def read_orders", "    return order_store")
e2 = PYED(96, e1.top + e1.h + 80, 1728, ORD, a2, z2, 26, attrs=rise(1))
o.append(p(f"position:absolute;left:96px;top:{e1.top + e1.h + 24}px;font-size:29px;font-weight:700;color:{STORE}", "관리자면 모두, 손님이면 자기 것만", rise(1)))
o.append(e1.html()); o.append(e2.html())
o.append(e1.tint(None, 2, 1, STORE, 0.4)); o.append(e1.tint(None, 3, 2, STORE, 0.4))
o.append(e2.boxw(1, 1, "order_store.list_orders", STORE))
o.append(e2.under(2, 1, 'None if user["isAdmin"] else user["id"]', DOOR))
yy = e2.top + e2.h + 44
o.append(note_box(96, yy, 830, b("누가 무엇을 볼 수 있나", DOOR) + "<br>로그인한 회원을 보고 정해요. 웹 입구에 남겨요", DOOR, 2, 30))
o.append(note_box(974, yy, 850, b("어떻게 찾아오나", STORE) + "<br>" + m("SELECT", STORE) + "와 " + m("WHERE", STORE) + "는 저장 파일로 갔어요", STORE, 2, 30))
W("storeuse", o, "주문 목록도 같은 방법으로 옮겼어요. 원래 함수에는 두 가지가 섞여 있었어요. 누가 무엇을 볼 수 있는지와, 그것을 어떻게 찾아오는지예요. 관리자는 모두 보고 손님은 자기 것만 보는 결정은 로그인한 회원을 아는 웹 입구에 남겼어요. SELECT와 WHERE는 저장 파일로 갔어요. 회원 번호 자리에 None을 넣으면 모두라는 뜻으로 정했어요. 이런 약속이 많아지면 함수를 둘로 나누는 편이 읽기 쉬워요.")

o = [sec("service")] + head(P3, "규칙 보고, 저장하고, 영수증 맡기는 순서를 적어요")
ed = PYED(96, 200, 1160, SV1, 1, len(SV1), 28, fname="order_service.py")
o.append(ed.html())
i0 = ed.find("menu = order_store")
for k, (d_, c_, t_) in enumerate((("메뉴를 읽어요", STORE, "저장"), ("못 팔면 여기서 끝나요", RULE, "규칙"), ("주문을 적어요", STORE, "저장"), ("영수증 작업을 나중 일로 맡겨요", FLOW, "순서"))):
    o.append(run(k + 1, ed.left + 6, ed.ly(i0 + k), ed.w - 12, ed.fs * ed.lh))
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:1310px;top:{ed.ly(1) + k * 118:.0f}px;width:514px;display:flex;flex-direction:row;align-items:center;gap:20px">'
             + p(f"width:58px;height:58px;flex:none;border-radius:50%;background:{c_};color:#FFFFFF;font-size:30px;font-weight:900;line-height:58px;text-align:center", str(k + 1))
             + p(f"font-size:29px;line-height:1.4;color:{INK};word-break:keep-all", b(t_, c_) + "<br>" + d_) + '</div>')
o.append(run_off(5))
yy = ed.top + ed.h + 50
o.append(note_box(96, yy, 1728, "이런 파일을 보통 " + b("서비스(service)", FLOW) + "라고 불러요. 주소도 상태 코드도 SQL도 없고, " + b("가게가 주문 하나를 처리하는 차례", FLOW) + "만 있어요.", FLOW, 5, 32))
o.append(caption(yy + 150, "④의 later가 조금 낯설어요. 다음 장에서 봐요", 5, SUB, 32))
W("service", o, "네 줄이 주문 한 건의 순서예요. 메뉴를 읽고, 규칙을 보고, 저장하고, 영수증을 맡겨요. 규칙에 걸리면 check_order가 OrderError를 던지니 아래 줄은 돌지 않아요. 이 파일은 웹이 아니어도 부를 수 있어요. 다른 프로젝트에서는 service나 use case라는 이름으로 만나요. 클린 아키텍처 글의 유스케이스가 이 자리예요. 이 함수는 저장 파일과 작업 줄을 직접 불러요. 더 엄격하게 나누는 방법도 있는데 6파트에서 얘기해요.")

o = [sec("later")] + head(P3, "“나중에 해 줘”를 부탁할 곳은 입구가 정해요")
e1 = PYED(96, 196, 1728, SV1, len(SV1) - 1, len(SV1) - 1, 32, fname="order_service.py")
o.append(e1.html())
o.append(e1.boxw(1, 0, "later", FLOW))
for k, (t_, c1, c2, d_) in enumerate((("웹 입구", ["place_order(conn, tasks.add_task, …)"], None, "FastAPI가 답을 보낸 뒤에 해 줘요"),
                                 ("전화 입구", ["place_order(conn, later, …)"], None, "목록에 모았다가 저장이 끝난 뒤에 직접 해요"))):
    x_ = 96 + k * 878
    o.append(f'<div{rise(k + 2)} style="position:absolute;left:{x_}px;top:390px;width:850px;height:260px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:4px solid {DOOR};padding:28px 34px;display:flex;flex-direction:column;gap:16px">'
             + p(f"font-size:34px;font-weight:900;color:{DOOR}", t_) + p(f"font-family:{MONO};font-size:27px;font-weight:700;color:{INK};white-space:nowrap", e(c1[0])) + p(f"font-size:29px;color:{INK};word-break:keep-all", d_) + '</div>')
o.append(note_box(96, 730, 1728, b("바로 하면 안 되나요?", RED) + "<br>" + m("place_order", FLOW) + " 안에서는 아직 COMMIT 전이에요. 작업이 먼저 줄에 서면 worker가 " + b("아직 저장 안 된 주문", RED) + "을 찾다가 실패할 수 있어요.", RED, 4, 31))
o.append(why("함수를 값처럼 넘기면, 순서 파일은 FastAPI를 몰라도 “나중에”를 말할 수 있어요.", 5))
W("later", o, "later에는 함수가 들어와요. 순서 파일은 영수증 작업을 언제 할지 스스로 정하지 않고, 받은 함수에 맡겨요. 웹 입구는 tasks.add_task를 넘겨요. 괄호를 붙이지 않은 함수 이름이라 지금 부르는 게 아니라 건네주는 거예요. 전화 입구는 목록에 모으는 작은 함수를 넘겨요. 두 입구 모두 주문이 COMMIT된 뒤에 작업을 줄 세워요. 순서가 바뀌면 worker가 주문보다 먼저 도착해서, 없는 주문의 영수증을 만들려다 실패해요. 원래 코드가 BackgroundTasks를 쓴 까닭도 이거였어요.")

o = [sec("thin")] + head(P3, "웹 입구에는 웹의 일만 남았어요")
a_, z_ = rng(ORD, '@router.post(""', "        raise HTTPException(status_code=400")
ed = PYED(96, 196, 1240, ORD, a_, z_, 27)
o.append(ed.html())
o.append(ed.tint(1, 0, 7, DOOR, 0.30))
i_ = ed.find("return place_order")
o.append(ed.boxw(2, i_, "place_order", FLOW))
o.append(ed.tint(3, i_ + 1, 2, DOOR, 0.30))
o.append(note_box(1390, ed.ly(0), 434, b("받기", DOOR) + "<br>주소, 201, 로그인, 연결", DOOR, 1, 30))
o.append(note_box(1390, ed.ly(i_) - 60, 434, b("맡기기", FLOW) + "<br>한 줄이에요", FLOW, 2, 30))
o.append(note_box(1390, ed.ly(i_) + 60, 434, b("답하기", DOOR) + "<br>오류를 400으로 바꿔요", DOOR, 3, 30))
t1 = T(96, ed.top + ed.h + 28, 1240, out_rows("t_service"), 26, "터미널 · cafe-layers", fade(4))
o.append(t1.html())
o.append(t1.box(4, len(t1.lines) - 1, "48 passed", SRV))
o.append(caption(t1.top + t1.h + 30, "초록, 갈색, 보라가 모두 제 파일로 갔어요", 4, size=36))
W("thin", o, "create_order는 받고, 맡기고, 답하는 일만 해요. 처음에 색칠한 함수에서 초록과 갈색과 보라가 모두 나가고 파랑만 남았어요. 입구가 얇아졌다고 말하기도 해요. 매개변수는 하나도 안 바뀌었어요. FastAPI가 채워 주는 값이라 여기가 제자리예요. 테스트 48개도 그대로 통과해요. 이제 이 함수를 터미널에서 부를 까닭이 없어요. 전화 입구는 place_order를 부르면 되니까요." + TESTN)

o = [sec("map", "magic")] + head(P3, "입구, 순서, 규칙, 저장이 부르는 방향이에요")
o.append(zone(96, 330, 380, 330, "입구", DOOR, m("orders.py", DOOR) + "<br>" + m("phone_order.py", DOOR) + "<br>(이제 만들어요)", None, "z-door"))
o.append(zone(770, 200, 380, 200, "규칙", RULE, m("order_rules.py", RULE), None, "z-rule", "#EAF5EE"))
o.append(zone(770, 590, 380, 200, "순서", FLOW, m("order_service.py", FLOW), None, "z-flow"))
o.append(zone(1444, 330, 380, 330, "저장", STORE, m("order_store.py", STORE) + "<br>" + m("db.py", STORE), None, "z-store"))
o += [arrow(490, 560, 752, 670, DOOR, None, 6, 24), arrow(960, 576, 960, 416, FLOW, None, 6, 24), arrow(1164, 670, 1428, 560, FLOW, None, 6, 24)]
o.append(arrow(490, 410, 752, 330, DOOR, 1, 5, 20, dash=True))
o.append(p(f"position:absolute;left:500px;top:250px;width:260px;font-size:26px;line-height:1.4;font-weight:700;color:{DOOR};word-break:keep-all", "OrderError라는<br>이름을 알아야 받아요", rise(1)))
o.append(note_box(96, 836, 1728, "입구가 규칙을 아는 것은 괜찮아요. 바깥에서 안쪽으로 가는 화살표니까요. " + b("규칙에서 나가는 화살표", RED) + "가 생기면 그때가 잘못된 거예요.", RULE, 2, 32))
W("map", o, "앞에서 본 그림에 진짜 파일 이름을 적었어요. 새로 보이는 점선은 orders.py가 order_rules.py의 OrderError를 불러오는 길이에요. 오류를 받으려면 이름을 알아야 하니까요. 바깥이 안쪽을 아는 것이라 방향이 맞아요. orders.py는 저장 파일의 list_orders도 직접 불러요. 목록 보기에는 규칙이 없어서 순서 파일을 거치지 않게 했어요. 거쳐 가기만 하는 함수를 만들지 않으려고요. 이 얘기는 6파트에서 더 해요.")
