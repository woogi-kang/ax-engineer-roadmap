"""Generates every slide of "지표와 알람, 장애 대응" (AWS와 GCP 14강) and slides/deck.json.

Story: on a Saturday night the database stops, "/" keeps saying 200, and the shop hears about it on Monday from customers.
Part 1 separates symptoms from causes. Part 2 counts orders and times them. Part 3 finds a rule that does not wake people for
one failed order at dawn. Part 4 decides who gets an alarm and what happens when no alarm can arrive. Part 5 breaks the shop
twice with a written runbook and measures alarm and recovery. Part 6 maps the same parts to CloudWatch and Cloud Monitoring.

Real output: tools/demo.py (tools/out/*.txt and res.json, three runs each, the middle value on the slides), the Prometheus
screens: tools/shots.js.

Stageshow principles used (tools/DESIGN.md 1): one focal object a slide, labels on the thing, say it once, no empty bands,
a comparison changes one thing. Colors: 192~203 (AWS orange, GCP blue), correct green, failing red, my part teal, neutral slate.
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "지표와 알람, 장애 대응", 14)
O = lambda k: read_out(HERE, k)  # noqa: E731
F = lambda *p_: src(HERE, "project", *p_)  # noqa: E731
RES = json.loads(O("../out/res").strip()) if os.path.exists(os.path.join(HERE, "out", "res.txt")) else json.load(open(os.path.join(HERE, "out", "res.json"), encoding="utf-8"))
mid = lambda v: sorted(v)[len(v) // 2]  # noqa: E731
MEASURED = " 출력은 2026년 12월 31일에 리눅스 컴퓨터의 Docker에서 실행한 결과예요. 시각과 숫자는 실행할 때마다 조금씩 달라요."


def lines(name, *skip):
    """Lines of a saved output without the ones that start with a skip word."""
    return [l for l in O(name).split("\n") if l and not l.startswith(skip)] if skip else [l for l in O(name).split("\n") if l]


def term(rows, y=200, max_h=660, hi=40, keep=(), title="터미널", sid="", w=1728, x=96):
    """The biggest terminal that fits max_h. Font sizes are multiples of 5, so marks stay on their words."""
    for fs in range(hi // 5 * 5, 19, -5):
        out = flow(rows, w, fs, keep)
        if 86 + len(out) * fs * 1.5 <= max_h or fs == 20:
            return Term(x, y, w, out, fs=fs, title=title, sid=sid)


def code(text, title, lang="yml", y=200, max_h=680, hi=36, w=1728, x=96, sid="", lh=1.5, **kw):
    """The biggest code card that fits."""
    ls = text.rstrip("\n").split("\n")
    for fs in range(hi // 5 * 5, 19, -5):
        if max(tw(l, fs) for l in ls) <= w - 64 and 92 + len(ls) * fs * lh <= max_h:
            break
    return Code(x, y, w, text, title=title, lang=lang, fs=fs, sid=sid, lh=lh, **kw)


def big(x, y, text, col=INK, order=None, fs=44, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;white-space:nowrap;font-size:{fs}px;font-weight:900;line-height:1.35;color:{col}", text, (rise(order) if order else "") + attrs)


def small(x, y, text, order=None, fs=34, col=SUB, w=None, attrs=""):
    ws = f"width:{w}px;word-break:keep-all" if w else "white-space:nowrap"
    return p(f"position:absolute;left:{x}px;top:{y}px;{ws};font-size:{fs}px;line-height:1.45;color:{col}", text, (rise(order) if order else "") + attrs)


def rect(x, y, w, h, col, order=None, r=8, attrs=""):
    return f'<div{WIPE(order) if order else ""}{attrs} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;border-radius:{r}px;background:{col}"></div>'


def alarm_rows(ls):
    """Inbox lines as terminal rows: a ringing alarm red, a resolved one green, the rest plain."""
    return [("err" if "[울림]" in l else "ok" if "[해결]" in l else "warn" if "[신호]" in l else "cmd" if l.startswith("$ ") else "out", l[2:] if l.startswith("$ ") else l) for l in ls]


def ladder(o_, S, y0=220, step=150, x2=720, fs=42):
    """Numbered rows: a bold head and what it means."""
    for k, (a_, b_, c_) in enumerate(S):
        y = y0 + k * step
        o_.append(badge(96, y, k + 1, c_, k + 1, 72))
        o_.append(big(200, y + 4, a_, c_, k + 1, fs))
        o_.append(small(x2, y + 8, b_, k + 1, 36, INK, w=1824 - x2))


# cover ---------------------------------------------------------------------------------------------------------------
art = []
for k, (t_, n_, c_) in enumerate((("23:20", "주문이 실패하기 시작", "#FF8A80"), ("23:21", "당직자에게 알람", "#F2B66D"), ("23:30", "다시 주문할 수 있어요", "#7EE787"))):
    y = 300 + k * 160
    art.append(f'<div{rise(1)}{DELAY(k * 120)} style="position:absolute;left:1090px;top:{y}px;width:700px;height:120px;box-sizing:border-box;border-radius:16px;border:3px solid {c_};background:#252C3A;'
               f'display:flex;align-items:center;gap:30px;padding:0 34px"><p style="font-family:{MONO};font-size:40px;font-weight:700;color:{c_}">{t_}</p><p style="font-size:38px;font-weight:700;color:#F6F5F1;white-space:nowrap">{n_}</p></div>')
d.cover(["지표와 알람,", "장애 대응"], ["고객이 문의하기 전에 먼저 알고", "정해 둔 순서대로 고쳐요"], art,
        "고객보다 먼저 장애를 아는 방법을 배워요. 요청 수와 응답 시간을 숫자로 남기고, 기준을 넘으면 당직자에게 알람을 보내고, 미리 적어 둔 순서대로 복구해요. 실습은 모두 내 컴퓨터의 Docker에서 하고, 데이터베이스를 직접 멈춰 보면서 알람이 올 때까지 몇 초가 걸리는지 재요. 오른쪽 시각은 알람을 만들어 둔 쇼핑몰이라면 어떻게 달라지는지 적은 예시예요.")

# part 1 --------------------------------------------------------------------------------------------------------------
o = d.page("late", "1. 늦게 알게 된 장애", "토요일 밤에 멈춘 주문을 월요일 아침에 알았어요")
o.append(rect(96, 470, 1728, 14, LINE))
o.append(rect(240, 470, 1360, 14, ERR, 2))
for k, (x, a_, b_, c_, n_) in enumerate(((240, "토요일 23:20", "데이터베이스 연결이 막혔어요", ERR, 1), (1600, "월요일 09:10", "고객센터에 온 문의를 봤어요", DATA, 2))):
    o.append(f'<div{fade(n_)} style="position:absolute;left:{x - 20}px;top:457px;width:40px;height:40px;border-radius:50%;background:{c_}"></div>')
    o.append(p(f"position:absolute;left:{x - (144 if not k else 360)}px;top:300px;width:{560 if not k else 584}px;text-align:{'left' if not k else 'right'};font-size:52px;font-weight:900;color:{c_};white-space:nowrap", a_, fade(n_)))
    o.append(p(f"position:absolute;left:{x - (144 if not k else 360)}px;top:376px;width:{560 if not k else 584}px;text-align:{'left' if not k else 'right'};font-size:36px;color:{INK};white-space:nowrap", b_, fade(n_)))
o.append(p(f"position:absolute;left:240px;top:510px;width:1360px;text-align:center;font-size:44px;font-weight:900;color:{ERR}", "33시간 50분 동안 주문이 모두 실패", fade(2)))
o.append(big(96, 690, "그동안 서버는 켜져 있었고, 첫 화면 주소 <span style=\"font-family:'JetBrains Mono',monospace\">/</span>는 200으로 응답했어요.", INK, 3, 44))
o.append(small(96, 780, "이 장면은 이해를 돕는 예시이고, 다음 쪽의 상태 코드는 실습에서 실제로 받은 값이에요.", 3, 34))
d.save("late", o, "온라인 쇼핑몰 우리 문구에서 토요일 밤 11시 20분에 데이터베이스 연결이 막혔어요. 그때부터 주문이 모두 실패했는데 담당자는 월요일 아침에 고객센터 문의를 보고 알았어요. 33시간 50분이 지난 뒤예요. 서버가 꺼진 것이 아니라서 서버 상태 화면은 정상이었고, 첫 화면 주소도 200으로 응답했어요. 화면은 열리는데 주문만 안 되는 장애는 서버가 켜져 있는지만 보는 방법으로는 알 수 없어요.", part=("p1", "늦게 알게 된 장애"))

o = d.page("three", "1. 늦게 알게 된 장애", "어느 주소를 확인하느냐에 따라 다르게 보여요")
CK = {k: [l.split()[0] for l in lines("check_" + k, "$")] for k in ("ok", "db", "rename")}
NM = [("정상일 때", "ok"), ("데이터베이스가 멈췄을 때", "db"), ("orders의 컬럼 이름이 바뀌었을 때", "rename")]
ROWS = [[f"<b>{n_}</b>"] + [CK[k][j] for j in (0, 1, 3)] for n_, k in NM]
o.append(table(96, 200, 1728, [("", 720), ("GET /", 336), ("GET /health", 336), ("POST /orders", 336)], ROWS, fs=46, rowh=140, mono_cols=(1, 2, 3), attrs=STAGGER(1, 90),
               colors={(r, c_ + 1): (OK if ROWS[r][c_ + 1][0] == "2" else ERR) for r in range(3) for c_ in range(3)}))
o.append(outline(2, 1130, 618, 700, 120, OR, 5, 14))
o.append(caption(790, "/health는 데이터베이스에 연결만 해 봐서 주문 테이블이 잘못된 것을 찾지 못해요.", 2, color=OR, size=40))
o.append(caption(870, "고객의 주문이 성공하는지는 실제 주문 요청의 결과를 세어야 알 수 있어요.", 3, size=40))
d.save("three", o, "같은 장애라도 어느 주소를 확인하느냐에 따라 다르게 보여요. 가로는 주소, 세로는 상황이에요. 데이터베이스가 멈추면 /는 그대로 200이고, FastAPI 19강에서 만든 /health는 503, 주문은 500이에요. 셋째 줄은 배포하다가 주문 테이블의 qty 컬럼 이름을 quantity로 바꾼 경우예요. 데이터베이스에는 연결되니까 /health도 200인데 주문은 500이에요. 세 주소를 부르는 check.sh는 실습 파일에 있어요." + MEASURED)

o = d.page("symptom", "1. 늦게 알게 된 장애", "고객이 겪는 증상으로 알람을 만들고, 원인은 조사할 때 봐요")
for k, (h_, c_, items) in enumerate((("증상", ERR, (("주문이 실패해요", "5xx로 응답한 비율"), ("화면이 느려요", "느린 5%의 응답 시간"))), ("원인", DATA, (("CPU가 100%예요", "바쁠 때는 정상이기도 해요"), ("연결이 부족해요", "잠깐 기다렸다가 응답하기도 해요"), ("디스크가 가득 찼어요", "미리 막을 수 있어요"))))):
    x = 96 + k * 900
    o.append(p(f"position:absolute;left:{x}px;top:200px;font-size:52px;font-weight:900;color:{c_}", h_, fade(k + 1)))
    for j, (a_, b_) in enumerate(items):
        y = 300 + j * 170
        o.append(f'<div{rise(k + 1)}{DELAY(j * 90)} style="position:absolute;left:{x}px;top:{y}px;width:760px;height:140px;box-sizing:border-box;border-left:12px solid {c_};background:#FFFFFF;border-radius:0 14px 14px 0;padding:20px 30px">'
                 + p(f"font-size:42px;font-weight:700;color:{INK};white-space:nowrap", a_) + p(f"font-size:32px;color:{SUB};white-space:nowrap", b_) + "</div>")
o.append(caption(850, "알람은 왼쪽 두 가지로 시작해요. 누구에게 언제 보낼지는 4파트에서 정해요.", 3, color=ERR, size=42))
d.save("symptom", o, "알람은 고객이 겪는 증상으로 만들어요. 우리 쇼핑몰의 증상은 두 가지예요. 주문이 실패하거나, 화면이 늦게 열려요. 오른쪽은 원인이에요. CPU가 100퍼센트여도 응답이 빠르면 고객은 불편하지 않아요. 원인마다 알람을 만들면 고객에게 아무 일이 없는데도 울리고, 미리 떠올리지 못한 원인은 놓쳐요. 구글의 SRE 책은 무엇이 고장 났는지와 왜 고장 났는지를 나누는 것을 모니터링에서 아주 중요한 구분으로 꼽아요. 디스크처럼 며칠 뒤에 문제가 될 원인은 근무 시간에 보는 알람으로 만들어요.")

o = d.page("health", "1. 늦게 알게 된 장애", "같은 확인이라도 결과를 받는 쪽에 따라 하는 일이 달라요")
HL = [["로드 밸런서", "/", "실패한 서버로 요청을 보내지 않아요"], ["바깥의 모니터링 도구", "/health", "1분마다 불러 보고 당직자에게 알려요"], ["알람 규칙", "주문의 결과", "실패한 비율이 기준을 넘으면 알려요"]]
o.append(table(96, 200, 1728, [("결과를 받는 쪽", 520), ("확인하는 것", 400), ("하는 일", 808)], HL, fs=42, rowh=130, mono_cols=(), attrs=STAGGER(1, 90), colors={(0, 1): DATA, (1, 1): DATA, (2, 1): ERR}))
o.append(caption(745, "로드 밸런서에 /health를 적으면, 데이터베이스가 멈춘 동안 멀쩡한 서버까지", 2, color=OR, size=40))
o.append(caption(805, "모두 실패로 판정돼요. ECS는 실패한 서버를 계속 새것으로 바꿔요.", 2, color=OR, size=40))
o.append(small(96, 890, "ECS 문서는 중요한 의존성까지 확인하라고 권해요. 모든 서버가 함께 쓰는 것인지로 골라요.", 3, 36))
d.save("health", o, "확인한 결과를 누가 받아서 무엇을 하는지에 맞춰 주소를 골라요. 로드 밸런서는 확인에 실패한 서버로 요청을 보내지 않고, ECS는 그 서버를 새것으로 바꿔요. 그런데 데이터베이스는 모든 서버가 함께 써요. /health가 데이터베이스까지 확인하게 해 두고 그 주소를 로드 밸런서에 적으면, 데이터베이스가 멈췄을 때 모든 서버가 동시에 실패로 판정돼요. 서버를 새것으로 바꿔도 데이터베이스는 돌아오지 않아요. AWS의 엔지니어가 쓴 글은 로드 밸런서에는 서버 자신만 확인하는 주소를 주고, 의존성 확인은 바깥의 모니터링에 맡기라고 권해요. ECS Express Mode 문서는 중요한 의존성을 확인하는 주소를 만들라고 해서 의견이 갈려요. 이 강의에서는 모든 서버가 함께 쓰는 것이면 로드 밸런서의 확인에서 빼는 쪽을 골랐어요. 그래서 6강처럼 로드 밸런서에는 /를 적고, /health는 알람에 써요.")

# part 2 --------------------------------------------------------------------------------------------------------------
o = d.page("flow", "2. 지표 남기기", "앱이 숫자를 남기면 다른 서버가 모아서 판단하고 알려요")
FL = [("앱", ME, "요청을 세고<br>시간을 재요", "app:9100"), ("Prometheus", DATA, "5초마다 모으고<br>규칙을 확인해요", "alerts.yml"), ("Alertmanager", OR, "묶고 골라서<br>보내요", "alertmanager.yml"), ("담당자", ERR, "받아서<br>고쳐요", "inbox")]
for k, (n_, c_, s_, m_) in enumerate(FL):
    x = 96 + k * 454
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:290px;width:366px;height:330px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;border:5px solid {c_};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;text-align:center">'
             + p(f"font-size:46px;font-weight:900;color:{c_};white-space:nowrap", n_) + p(f"font-size:34px;line-height:1.4;color:{INK}", s_) + p(f"font-family:{MONO};font-size:26px;color:{SUB}", m_) + "</div>")
    if k:
        o.append(arrow(x - 80, 455, x - 10, 455, SUB, k + 1, 7, 22, wipe=True))
o.append(caption(700, "지표는 시간에 따라 바뀌는 숫자예요. 로그처럼 한 줄씩 남기지 않고 합계와 개수만 남겨요.", 5, size=40))
o.append(caption(790, "클라우드에서는 CloudWatch와 Cloud Monitoring이 가운데 두 서버의 일을 맡아요.", 5, color=NET, size=40))
d.save("flow", o, "숫자를 남기는 쪽과 판단하는 쪽을 나눠 둬요. 앱은 요청을 세고 시간을 재기만 해요. Prometheus가 5초마다 앱에 물어서 숫자를 모으고, 알람 규칙을 확인해요. 기준을 넘으면 Alertmanager에 넘기고, Alertmanager가 비슷한 알람을 묶어서 받을 사람에게 보내요. 판단하는 쪽이 따로 실행되기 때문에 앱이 멈춰도 알람을 보낼 수 있어요. 실습에서는 담당자의 휴대폰 대신 inbox라는 작은 서버가 알람을 받아 화면에 출력해요. 클라우드에 배포하면 가운데 두 가지를 CloudWatch나 Cloud Monitoring이 맡아요.", part=("p2", "지표 남기기"))

M = F("metrics.py").split("\n")
o = d.page("count", "2. 지표 남기기", "요청 수는 Counter, 걸린 시간은 Histogram으로 남겨요")
c = code("\n".join(M[2:10]), "metrics.py", "py", max_h=560, hi=32, sid="count", lh=1.7)
o.append(c.html())
o.append(c.mark(1, None, "Counter", ME, nth=1) if "Counter" in c.lines[2] and c.lines[2].count("Counter") > 1 else c.mark(1, c.find("REQUESTS"), "Counter", ME))
o.append(c.mark(2, c.find("SECONDS"), "Histogram", OR))
o.append(c.mark(3, c.find("DB_USED"), "Gauge", DATA))
y = 200 + c.h + 50
for k, (a_, b_, c_) in enumerate((("Counter", "늘어나기만 하는 개수예요. 주소와 결과(2xx, 4xx, 5xx)별로 세요.", ME), ("Histogram", "걸린 시간을 구간별로 세요. 0.5초 이하 몇 건, 1초 이하 몇 건처럼요.", OR), ("Gauge", "오르내리는 지금 값이에요. 사용 중인 데이터베이스 연결 수를 남겨요.", DATA))):
    o.append(p(f"position:absolute;left:96px;top:{y + k * 84}px;font-family:{MONO};font-size:38px;font-weight:700;color:{c_}", a_, rise(k + 1)))
    o.append(small(400, y + k * 84 + 2, b_, k + 1, 36, INK))
d.save("count", o, "지표의 종류는 값이 움직이는 모양에 맞춰 골라요. prometheus-client는 Prometheus 팀이 만든 파이썬 패키지예요. Counter는 늘어나기만 하는 개수예요. 요청이 하나 끝날 때마다 1을 더해요. Histogram은 걸린 시간을 하나씩 저장하지 않고, 미리 정한 경계마다 몇 건이 들어왔는지 세요. buckets에 적은 숫자가 그 경계예요. Gauge는 오르내리는 값이고, 원인을 찾을 때 볼 데이터베이스 연결 수를 남겨요. 주소와 결과처럼 지표를 구분하려고 붙이는 이름표를 레이블이라고 해요. 고객 번호나 주문 번호를 레이블로 쓰면 값마다 지표가 하나씩 생겨서 저장 공간이 끝없이 늘어요.")

o = d.page("wrap2", "2. 지표 남기기", "모든 요청이 지나가는 미들웨어 한 곳에서 재요")
a = next(i for i, l in enumerate(M) if "@app.middleware" in l)
c = code("\n".join(l[4:] for l in M[a:]), "metrics.py의 measure", "py", max_h=660, hi=34, sid="wrap2", lh=1.6)
o.append(c.html())
o.append(c.lsp(1, c.find("start, status")))
o.append(c.lsp(2, c.find("response = await"), 3))
o.append(c.lsp(3, c.find("finally"), 5))
o.append(lspot_off(4))
o.append(c.tag(4, c.find("start, status"), "코드에서 예외가 나면 500으로 세요", ERR, size=30))
o.append(c.tag(4, c.find("path = route.path"), "/orders/3도 /orders/{id}로 묶어요", OR, size=30))
o.append(caption(200 + c.h + 40, "finally에 적어서, 요청이 성공하든 실패하든 빠짐없이 세요.", 4, size=38))
d.save("wrap2", o, "모든 요청이 지나가는 미들웨어에서 재면 API 함수를 고치지 않아도 돼요. 먼저 시작 시각을 적고 상태는 500으로 놓아요. 응답이 나오면 실제 상태 코드로 바꿔요. 코드에서 예외가 나면 응답을 받지 못한 채로 finally로 가니까 500으로 세요. 마지막에 개수와 걸린 시간을 남겨요. 주소는 실제로 온 글자 대신 FastAPI에 적은 모양으로 남겨요. /orders/1, /orders/2를 따로 세면 지표가 주문 수만큼 늘어요. 등록하지 않은 주소는 etc 하나로 모아요.")

o = d.page("raw", "2. 지표 남기기", "지표는 이름, 레이블, 숫자 한 줄이에요")
R = [l for l in lines("raw", "$") if 'path="/products"' not in l or "requests" in l]
R = [l for l in R if '/orders' in l or "db" in l]
t = term([("cmd", lines("raw")[0][2:])] + [("out", l) for l in R], max_h=560, hi=36, sid="raw")
o.append(t.html())
o.append(t.mark(1, None, 'result="5xx"', ERR))
o.append(t.tag(1, t.find('result="5xx"'), "실패한 주문은 0건", ERR, size=30))
o.append(t.mark(2, None, 'le="0.01"', OR))
o.append(t.tag(2, t.find('le="0.01"'), "0.01초 안에 끝난 주문", OR, size=30))
o.append(caption(200 + t.h + 40, "9100번 포트는 compose 안에서만 열려요. 지표 주소를 인터넷에 열면 어떤 API가 있고", 3, size=38))
o.append(caption(200 + t.h + 96, "얼마나 쓰이는지 누구나 볼 수 있어요.", 3, size=38))
d.save("raw", o, "앱이 남긴 지표를 직접 열어 보면 이름, 레이블, 숫자가 한 줄씩 있어요. Prometheus가 5초마다 이 글을 읽어 가요. 5xx 줄이 0으로 미리 있는 이유는 watch 함수에서 레이블을 먼저 만들어 뒀기 때문이에요. 만들어 두지 않으면 첫 실패가 났을 때 줄이 1부터 생겨서, 늘어난 양을 계산하는 rate가 그 첫 실패를 놓칠 수 있어요. le는 '이하'라는 뜻이에요. 지표 주소는 고객이 쓰는 8000번과 나눠 9100번에 두고, compose.yaml의 ports에는 적지 않았어요. 화면에는 /orders의 줄만 옮겼어요." + MEASURED)

o = d.page("ratio", "2. 지표 남기기", "실패한 주문 수를 전체 주문 수로 나눠요")
c = code('sum(rate(shop_requests_total{path="/orders", result="5xx"}[1m]))\n  / sum(rate(shop_requests_total{path="/orders"}[1m]))', "Prometheus에서 조회하는 식(PromQL)", "txt", max_h=300, hi=36, sid="ratio", lh=1.8)
o.append(c.html())
o.append(c.mark(1, 0, "[1m]", OR))
o.append(c.mark(2, 0, 'result="5xx"', ERR))
y = 200 + c.h + 60
for k, (a_, b_, c_) in enumerate((("[1m]", "최근 1분의 값을 봐요", OR), ("rate", "1초에 몇 건씩 늘었는지 계산해요", ME), ("sum", "서버가 여러 대여도 모두 더해요", DATA))):
    yk = y + k * 130 + 30
    o.append(p(f"position:absolute;left:96px;top:{yk}px;font-family:{MONO};font-size:42px;font-weight:700;color:{c_}", a_, rise(k + 1)))
    o.append(small(250, yk + 2, b_, k + 1, 38, INK))
g_ = Pic(HERE, "graph", 1010, y - 36, 680, "데이터베이스를 두 번 멈췄을 때의 비율(%)", ERR)
o.append(g_.html(4))
d.save("ratio", o, "실패한 건수를 전체 건수로 나눈 비율을 봐요. 5건이 실패했을 때 전체가 10건이면 큰일이지만 만 건이면 급하지 않을 수 있어요. 이 식은 PromQL이라고 하고 Prometheus 화면에 그대로 붙여 넣어 볼 수 있어요. 대괄호의 1m은 최근 1분이라는 뜻이고, rate는 그동안 1초에 몇 건씩 늘었는지 계산해요. 서버를 여러 대로 늘려도 sum이 더해 주니 식을 고치지 않아요. 평소에는 0이고, 그래프는 5파트의 연습에서 데이터베이스를 멈췄을 때 비율이 올라갔다가 내려오는 모습이에요. 가로축은 세계 표준시라서 한국 시각보다 9시간 늦어요. 고객이 많은 낮과 적은 새벽에 같은 기준을 쓰려고 건수 대신 비율을 봐요." + MEASURED)

o = d.page("p95", "2. 지표 남기기", "응답 시간은 평균 대신 느린 5%의 경계를 봐요")
import math  # noqa: E402
vals = [0.2] * 18 + [6, 6]
for k, v in enumerate(vals):
    x = 110 + k * 84
    h = 70 * v
    o.append(f'<div{WIPE(1)} style="position:absolute;left:{x}px;top:{690 - h}px;width:60px;height:{h}px;border-radius:8px 8px 0 0;background:{OK if v < 1 else ERR}"></div>')
o.append(rect(96, 690, 1700, 4, INK))
o.append(small(110, 610, "18건은 0.2초", 1, 38, OK))
o.append(small(1330, 310, "2건은 6초", 1, 38, ERR))
o.append(big(96, 740, f"평균 {sum(vals) / len(vals):.2f}초", DATA, 2, 50))
o.append(small(480, 750, "모두 조금 느린 것처럼 보여요", 2, 38))
o.append(big(96, 830, "p95 6초", ERR, 3, 50))
o.append(small(480, 840, "20명 가운데 적어도 1명은 6초 이상 기다렸어요", 3, 38))
d.save("p95", o, f"응답 시간은 p95로 봐요. FastAPI 26강에서 부하 테스트를 할 때 본 느린 5퍼센트의 경계예요. 그림은 계산해서 만든 예시예요. 20건 가운데 18건이 0.2초, 2건이 6초면 평균은 {sum(vals) / len(vals):.2f}초예요. 실제로 0.78초를 기다린 고객은 한 명도 없는데, 평균만 보면 모두가 조금 느린 것처럼 보여요. p95는 6초예요. Prometheus에서는 histogram_quantile로 구하는데, 구간별 개수로 어림한 값이에요. 뒤에서 1.5초 걸리는 화면을 재면 1초와 2초 사이라는 것만 알아서 1.95초로 나와요. 그래서 buckets에는 기준으로 삼을 시간 가까이에 경계를 넣어요.")

# part 3 --------------------------------------------------------------------------------------------------------------
V1 = """- alert: OrdersFailing
  expr: |
    sum(rate(shop_requests_total{path="/orders", result="5xx"}[1m]))
      / sum(rate(shop_requests_total{path="/orders"}[1m])) > 0.05
  annotations:
    summary: 주문의 {{ $value | humanizePercentage }}가 실패하고 있어요"""
o = d.page("first", "3. 알람 기준 정하기", "주문의 5%가 넘게 실패하면 울리는 규칙이에요")
c = code(V1, "monitoring/alerts.yml", "yml", max_h=400, hi=34, sid="first", lh=1.55)
o.append(c.html())
o.append(c.mark(1, None, "> 0.05", ERR))
FI = [l for l in lines("first") if "할 일" not in l]
t = term(alarm_rows(FI), y=200 + c.h + 30, max_h=400, hi=30, sid="first")
o.append(t.html())
o.append(t.mark(2, None, "[울림]", ERR))
o.append(t.tag(3, t.find("[울림]"), f"{RES['first_alarm']:.0f}초쯤 뒤", ERR, size=28))
d.save("first", o, f"규칙은 식 하나와 알림 문구로 되어 있어요. 식의 결과가 있으면 알람이 울려요. 데이터베이스를 멈췄더니 {RES['first_alarm']:.0f}초쯤 뒤에 울렸어요. 두 번째 줄의 비율이 100퍼센트보다 낮은 이유는 최근 1분 안에 성공한 주문이 아직 섞여 있기 때문이에요. 다시 켜면 실패한 주문이 1분 창에서 빠져나간 뒤에 해결 알람이 와요. 그런데 급한 정도가 없음으로 나와요. 급한 정도는 4파트에서 정해요." + MEASURED, part=("p3", "알람 기준 정하기"))

DW = {k: RES["dawn_" + k] for k in ("v1", "v2", "v3")}
o = d.page("dawn", "3. 알람 기준 정하기", "새벽에는 주문 1건만 실패해도 담당자를 깨웠어요")
for k, v in enumerate(DW["v1"]["codes"]):
    x = 96 + k * 250
    col = OK if v == "201" else ERR
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:{x}px;top:210px;width:220px;height:200px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:6px solid {col};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">'
             + p(f"font-size:34px;color:{SUB}", f"주문 {k + 1}") + p(f"font-family:{MONO};font-size:60px;font-weight:700;color:{col}", v) + "</div>")
o.append(p(f"position:absolute;left:1160px;top:230px;font-size:84px;font-weight:900;color:{ERR};white-space:nowrap", f"1 / 4 = {DW['v1']['top'] * 100:.0f}%", fade(2)))
o.append(small(1160, 350, "기준은 5%", 2, 40))
t = term(alarm_rows([l for l in lines("dawn_v1")[2:] if "[" in l]), y=480, max_h=300, hi=36, sid="dawn", title="담당자 화면")
o.append(t.html())
o.append(caption(480 + t.h + 50, "데이터베이스가 점검으로 잠깐 다시 켜지는 사이에 온 주문이었어요.", 3, size=42))
o.append(caption(480 + t.h + 130, "담당자가 일어났을 때는 이미 정상이에요. 이런 알람이 잦으면 진짜 장애도 넘기게 돼요.", 3, color=ERR, size=42))
d.save("dawn", o, "같은 규칙이 새벽에는 다르게 움직여요. 고객을 멈추고 주문을 네 번만 보냈어요. 앞의 세 건은 성공했고, 네 번째는 데이터베이스를 껐다 켜는 사이에 보내서 실패했어요. 실패한 비율은 25퍼센트라서 기준 5퍼센트를 넘었고 바로 알람이 울렸어요. 담당자가 새벽 세 시에 일어나 확인하면 이미 정상이에요. 이런 알람이 자주 오면 진짜 장애가 났을 때도 또 그거겠지 하고 넘기게 돼요." + MEASURED)

o = d.page("window", "3. 알람 기준 정하기", "for: 30s를 더해도 실패 1건을 걸러 내지 못했어요")
X, W = 330, 1450
px = lambda s: X + W * s / 75  # noqa: E731
for s in range(0, 76, 15):
    o.append(p(f"position:absolute;left:{px(s) - 60:.0f}px;top:690px;width:120px;text-align:center;font-size:30px;color:{SUB}", f"{s}초"))
    o.append(rect(px(s) - 1, 240, 2, 440, LINE, r=0))
for k, (n_, s0, s1, c_, l_) in enumerate((("주문 1건 실패", 0, 1.2, ERR, ""), ("비율 5% 초과", 1, 61, OR, "실패한 주문이 최근 1분 안에 남아 있어요"), ("for: 30s", 1, 31, DATA, "기다리는 중"), ("알람", 31, 61, ERR, "울림"))):
    y = 255 + k * 108
    o.append(p(f"position:absolute;left:96px;top:{y + 12}px;font-size:34px;font-weight:700;color:{INK};white-space:nowrap", n_, fade(k + 1)))
    o.append(rect(px(s0), y, W * (s1 - s0) / 75, 76, c_, k + 1))
    if l_:
        o.append(p(f"position:absolute;left:{px(s0) + 22:.0f}px;top:{y + 14}px;font-size:34px;font-weight:700;color:#FFFFFF;white-space:nowrap", l_, fade(k + 1)))
o.append(caption(770, "for는 식이 참인 채로 30초가 지나야 울리게 해요. 1분을 보는 식에서는 한 번의 실패가 1분 동안 참이에요.", 5, size=36))
o.append(caption(845, "for를 늘리면 거짓 알람이 줄지만, 진짜 장애도 그만큼 늦게 알게 돼요.", 5, color=ERR, size=38))
d.save("window", o, "for는 식이 참인 상태가 정한 시간만큼 이어져야 알람을 울리게 하는 설정이에요. 30초를 적으면 잠깐의 실패가 걸러질 것 같지만, 같은 실험에서 알람이 또 울렸어요. 식이 최근 1분을 보기 때문이에요. 실패한 주문 하나가 1분 동안 창 안에 남아서 비율이 계속 25퍼센트 이상이었고, 30초를 기다린 뒤에 울렸어요. for를 2분으로 늘리면 이 알람은 막지만 데이터베이스가 완전히 멈춘 날에도 2분을 더 기다려요. 구글의 SRE 워크북도 for에만 기대는 방법을 권하지 않아요. 심한 장애와 가벼운 장애를 똑같이 기다리게 하니까요. 그림의 시각은 규칙에 적은 시간으로 그렸고, 확인하는 간격 때문에 실제로는 몇 초씩 차이가 나요.")

o = d.page("least", "3. 알람 기준 정하기", "최근 1분의 주문이 20건 이상일 때만 비율을 믿어요")
FIN = F("monitoring/alerts.yml")
c = code("\n".join(l[6:] for l in FIN.split("\n")[3:9]), "monitoring/alerts.yml", "yml", max_h=360, hi=34, sid="least", lh=1.55)
o.append(c.html())
o.append(c.band(1, c.find("increase"), c.find("increase"), OK))
o.append(c.mark(2, None, ">= 20", OK))
fired = lambda k: "울렸어요" if DW[k]["fired"] else "울리지 않았어요"  # noqa: E731
RW = [["비율 5%", fired("v1")], ["비율 5% + for 30초", fired("v2")], ["비율 5% + for 30초 + 최소 20건", fired("v3")]]
o.append(table(96, 200 + c.h + 30, 1728, [("새벽 주문 4건 가운데 1건 실패", 1100), ("알람", 628)], RW, fs=38, rowh=78, attrs=STAGGER(3, 90), colors={(0, 1): ERR, (1, 1): ERR, (2, 1): OK}))
o.append(caption(200 + c.h + 30 + 66 + 3 * 78 + 24, "대신 새벽에 주문이 모두 실패해도 울리지 않아요. 이런 장애는 바깥에서 1분마다 보내는 확인 요청으로 찾아요.", 4, color=OR, size=36))
d.save("least", o, "비율은 건수가 많을 때만 믿을 수 있어요. 그래서 최근 1분 동안 들어온 주문이 20건 이상이라는 조건을 and로 붙였어요. 같은 실험을 세 가지 규칙으로 한 번씩 했더니 마지막 규칙만 울리지 않았어요. 낮에 데이터베이스가 멈추면 주문이 많으니 그대로 울려요. 대신 새벽에 두 건이 들어와 두 건 모두 실패하면 이 알람은 울리지 않아요. SRE 워크북은 요청이 적은 서비스라면 시험용 요청을 일정하게 보내서 건수를 채우는 방법을 소개해요. 우리는 바깥에서 1분마다 /health를 부르는 방법으로 보완해요." + MEASURED)

o = d.page("numbers", "3. 알람 기준 정하기", "이 강의에서 고른 숫자이니 우리 서비스에 맞게 바꿔요")
NB = [["최근 몇 분을 볼지", "1분", "5분", "짧으면 빨리 알지만 흔들려요"], ["실패한 비율", "5%", "평소 비율의 몇 배", "낮추면 자주 울려요"], ["for", "30초", "2~5분", "늘리면 늦게 알아요"], ["최소 건수", "20건", "평소 5분 건수의 10%쯤", "높이면 한가할 때 놓쳐요"]]
o.append(table(96, 200, 1728, [("정하는 것", 420), ("이 실습", 240), ("처음 정할 때의 예", 520), ("바꾸면", 548)], NB, fs=38, rowh=122, attrs=STAGGER(1, 80), colors={(r, 1): ME for r in range(4)} | {(r, 2): NET for r in range(4)}))
o.append(caption(835, "두 숫자 열 모두 공식 문서의 권장값이 아니에요. 지난 2주의 지표에 규칙을 대 보고 몇 번 울렸을지 세어요.", 2, size=36))
o.append(caption(900, "실습에서는 기다리는 시간을 줄이려고 짧게 잡았어요.", 2, size=36))
d.save("numbers", o, "규칙에 적은 숫자는 이 강의에서 고른 값이에요. 공식 문서가 정해 준 값이 아니에요. 실습에서는 오래 기다리지 않으려고 1분과 30초로 짧게 잡았고, 처음 만들 때 출발점으로 삼을 만한 예를 옆에 적었어요. 이 예도 강사가 고른 값이에요. 13강에서 새 버전을 되돌린 기준은 1퍼센트였는데, 되돌리기는 스크립트가 하고 이 알람은 사람을 깨우기 때문에 더 높게 잡았어요. 정하는 방법은 같아요. 지난 2주 동안의 지표를 Prometheus에서 조회해서 이 규칙이 있었다면 몇 번 울렸을지 세어 봐요. 그 가운데 실제로 사람이 할 일이 있었던 것이 몇 번인지 보고 숫자를 고쳐요. 장애가 있었는데 울리지 않은 날도 함께 찾아요.")

o = d.page("slo", "3. 알람 기준 정하기", "한 달에 몇 건까지 실패해도 되는지 정하면 기준이 생겨요")
o.append(big(96, 220, "목표", ME, None, 44))
o.append(big(420, 210, "주문의 99.5%가 성공해요", INK, None, 56))
o.append(big(96, 350, "한 달 주문", SUB, 1, 44))
o.append(big(420, 340, "10,000건", INK, 1, 56))
o.append(big(96, 480, "오류 예산", ERR, 2, 44))
o.append(big(420, 470, "10,000 × 0.5% = 50건", ERR, 2, 56))
for k in range(50):
    o.append(f'<div{fade(2)} style="position:absolute;left:{1200 + (k % 10) * 62}px;top:{215 + (k // 10) * 66}px;width:44px;height:44px;border-radius:8px;background:{ERR if k < 32 else "#E8C9C4"}"></div>')
o.append(small(1200, 560, "이번 장애에서 32건을 썼다면 18건이 남아요", 3, 32, INK))
o.append(caption(690, "예산이 빠르게 줄면 바로 깨우고, 천천히 줄면 근무 시간에 봐요.", 3, size=42))
o.append(caption(780, "처음에는 실패한 비율과 p95 두 가지 알람으로 시작해도 돼요. 목표는 한 달치 지표가 쌓인 뒤에 정해요.", 4, color=ME, size=38))
d.save("slo", o, "서비스 목표는 SLO라고 하고, 어느 정도면 충분히 잘되고 있는지를 숫자로 적은 것이에요. 주문의 99.5퍼센트가 성공하는 것을 목표로 하고 한 달 주문이 만 건이면 50건까지는 실패해도 목표 안이에요. 이 50건을 오류 예산이라고 해요. 예산이 많이 남았으면 새 기능을 배포하고, 다 써 가면 안정화를 먼저 하기로 팀이 정해 둘 수 있어요. 예산이 줄어드는 속도로 알람을 만드는 방법은 burn rate alert라고 해요. 계산은 이 강의에서 하지 않고 SRE 워크북 링크를 README에 뒀어요. 주문이 하루 수십 건인 쇼핑몰이라면 예산이 몇 건뿐이라 숫자가 크게 흔들려요. 그래서 처음에는 두 가지 알람이면 충분해요. 그림의 만 건과 32건은 설명을 위한 예시예요.")

# part 4 --------------------------------------------------------------------------------------------------------------
o = d.page("levels", "4. 받는 사람과 알람 경로", "지금 깨울 알람과 근무 시간에 볼 알람을 나눠요")
LV = [("지금 확인", "page", ERR, "고객이 지금 겪고 있고, 받은 사람이 바로 할 일이 있어요", "주문의 5%가 실패 · 지표가 끊김"), ("근무 시간에 확인", "ticket", OR, "내일 아침에 봐도 고객 피해가 커지지 않아요", "화면이 느림 · 디스크 70% · 비용이 예산의 절반"), ("보내지 않기", "", GRAY, "받아도 할 일이 없어요. 화면에서만 봐요", "CPU 80% · 요청 수가 어제보다 10% 많음")]
for k, (h_, m_, c_, s_, x_) in enumerate(LV):
    y = 215 + k * 215
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:185px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:14px solid {c_};display:flex;align-items:center;padding:0 36px">'
             + f'<div style="width:420px;flex:none">' + p(f"font-size:44px;font-weight:900;color:{c_};white-space:nowrap", h_) + (p(f"font-family:{MONO};font-size:28px;color:{SUB}", "severity: " + m_) if m_ else "") + "</div>"
             + f'<div style="flex:1;display:flex;flex-direction:column;gap:8px">' + p(f"font-size:38px;font-weight:700;color:{INK};white-space:nowrap", s_) + p(f"font-size:32px;color:{SUB};white-space:nowrap", x_) + "</div></div>")
o.append(caption(890, "이 실습에서는 p95가 1초를 넘는 느림을 근무 시간으로 나눴어요. 결제 화면이라면 지금 확인이 맞을 수 있어요.", 4, size=34))
d.save("levels", o, "알람을 받은 사람이 바로 할 일이 있는지로 나눠요. 구글의 SRE 책은 사람을 부르는 알람은 모두 바로 할 수 있는 일이 있어야 한다고 적어요. 첫째는 고객이 지금 겪고 있는 일이에요. 새벽이라도 전화해요. 둘째는 내일 아침에 봐도 되는 일이에요. 업무 도구에 할 일로 남겨요. 셋째는 보내지 않는 알람이에요. 받아도 할 일이 없으면 지우고 화면에서만 봐요. 규칙에는 severity 레이블로 page나 ticket을 적고, Alertmanager가 이 레이블을 보고 보낼 곳을 골라요. 같은 느림이라도 상품 목록과 결제 화면은 급한 정도가 다를 수 있으니 팀에서 정해요.", part=("p4", "받는 사람과 알람 경로"))

o = d.page("message", "4. 받는 사람과 알람 경로", "알람에는 무엇이, 얼마나, 어디를 볼지 적어요")
IN = lines("inhibited")
for k, (h_, rows, c_) in enumerate((("받아도 무엇을 할지 모르는 알람", [("err", "[울림] ServerError"), ("out", "오류가 발생했습니다")], ERR), ("무엇부터 할지 알 수 있는 알람", alarm_rows([l for l in IN if "[울림]" in l or "할 일" in l][:2]), OK))):
    y = 200 + k * 330
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:40px;font-weight:900;color:{c_}", h_, rise(k + 1)))
    t = Term(96, y + 66, 1728, rows, fs=35, title="담당자 화면", attrs=rise(k + 1))
    o.append(t.html())
u = t
o.append(u.under(3, u.find("주문의"), "주문의", ERR))
o.append(u.under(3, u.find("할 일"), 'runbook.md의 "주문이 실패할 때"', OK))
o.append(caption(850, "요약에는 고객에게 생긴 일과 숫자를 적고, runbook에는 열어 볼 문서의 절 이름을 적어요.", 3, size=38))
d.save("message", o, "새벽에 알람을 받은 사람이 이 글만 보고도 무엇부터 할지 알 수 있어야 해요. 위 알람은 어느 서비스인지, 고객에게 무슨 일이 있는지, 무엇을 해야 하는지가 없어요. 위쪽 화면은 비교하려고 만든 예시예요. 아래는 실습에서 받은 알람이에요. 주문이 실패하고 있다는 것과 비율이 있고, 할 일에 문서의 절 이름이 있어요. 규칙에서는 annotations의 summary와 runbook에 적어요. 회사에서는 runbook에 문서 주소를, dashboard에 그래프 주소를 넣어요. 고객 이름이나 주문 내용은 넣지 마세요. 알람은 대화방과 메일에 오래 남아요." + MEASURED)

NO = lines("noisy")
o = d.page("noisy", "4. 받는 사람과 알람 경로", f"데이터베이스 하나가 멈췄는데 알람이 {RES['noisy']}개 왔어요")
t = term(alarm_rows([l for l in NO if "할 일" not in l]), max_h=340, hi=40, sid="noisy", title="inhibit_rules가 없을 때")
o.append(t.html())
y = 200 + t.h + 50
c = code("\n".join(F("monitoring/alertmanager.yml").split("\n")[-3:]), "monitoring/alertmanager.yml", "yml", y=y, max_h=240, hi=34, w=1000, sid="noisy", lh=1.55)
o.append(f'<div{rise(2)}>{c.html()}</div>')
o.append(small(1140, y + 24, "지금 확인할 알람이 울리는 동안", 2, 36, INK))
o.append(small(1140, y + 80, "근무 시간에 볼 알람은 보내지 않아요", 2, 36, INK))
o.append(p(f"position:absolute;left:1140px;top:{y + 150}px;font-size:56px;font-weight:900;color:{OK};white-space:nowrap", f"{RES['noisy']}개 → {RES['inhibited']}개", rise(3)))
o.append(caption(y + c.h + 40, "group_by에 적은 레이블이 모두 같은 알람은 한 번에 묶여서 와요.", 3, size=38))
d.save("noisy", o, f"장애 하나가 알람 여러 개로 와서 급한 알람을 가리는 일이 많아요. 데이터베이스를 멈추면 주문이 실패하고, 연결을 2초씩 기다리느라 두 화면이 모두 느려져서 알람이 {RES['noisy']}개 울렸어요. 느린 것은 실패의 결과라서 따로 받을 이유가 없어요. Alertmanager의 inhibit_rules에 page 알람이 울리는 동안 ticket 알람을 보내지 않는다고 적었더니 {RES['inhibited']}개로 줄었어요. 서비스가 여러 개라면 equal에 서비스 이름 레이블을 적어서 같은 서비스끼리만 막아요. 적지 않으면 다른 서비스의 알람까지 막혀요." + MEASURED)

FR = lines("fake_resolved")
A_ = FIN.split("\n")
i = next(k for k, l in enumerate(A_) if "MetricsMissing" in l)
o = d.page("gone", "4. 받는 사람과 알람 경로", "앱까지 멈췄더니 고치지도 않은 알람이 해결로 바뀌었어요")
t = term(alarm_rows([l for l in FR if "OrdersFailing" in l]), max_h=260, hi=36, sid="gone", title="데이터베이스와 앱이 모두 멈춘 상태")
o.append(t.html())
o.append(t.box(1, t.find("[해결]"), "[해결]", ERR))
o.append(t.tag(1, t.find("[해결]"), "주문은 여전히 안 돼요", ERR, size=32))
o.append(caption(200 + t.h + 26, "지표가 없으면 비율을 계산할 수 없고, Prometheus는 기준을 넘지 않은 것으로 봐요.", 2, size=38))
y = 200 + t.h + 110
c = code("\n".join(l[6:] for l in A_[i:i + 5]), "monitoring/alerts.yml", "yml", y=y, max_h=330, hi=34, sid="gone", lh=1.5)
o.append(f'<div{rise(3)}>{c.html()}</div>')
o.append(c.mark(4, None, 'up{job="shop"} == 1', ME))
o.append(c.tag(4, 1, "지표를 읽을 수 있는 앱", ME, size=30))
o.append(c.mark(5, None, "absent", ERR))
o.append(c.tag(5, 2, "하나도 없으면 울려요", ERR, size=30))
o.append(caption(y + c.h + 26, f"앱을 세 번 멈췄더니 {', '.join(f'{v:.0f}초' for v in sorted(RES['missing']))} 만에 울렸어요.", 5, size=38))
d.save("gone", o, "지표가 끊기면 알람도 함께 꺼져요. 데이터베이스를 멈춰서 알람이 울린 상태에서 앱까지 멈췄어요. 고친 것이 없는데 해결 알람이 왔어요. 앱이 없으니 새 지표가 없고, 나눌 숫자가 없으니 식의 결과가 비어요. 담당자는 해결됐다고 생각하고 다시 잠들 수 있어요. 그래서 지표가 들어오지 않는 것도 장애로 다루는 규칙을 만들어요. up은 Prometheus가 앱에서 지표를 읽었으면 1, 못 읽었으면 0으로 스스로 남기는 값이에요. absent는 괄호 안의 결과가 하나도 없을 때 참이 되는 함수예요. 배포하는 동안 잠깐 꺼졌을 때 울리지 않도록 for를 30초로 뒀어요. CloudWatch 알람에는 데이터가 없을 때를 정하는 treat-missing-data가 있고, Cloud Monitoring에는 데이터 없음 조건이 있어요." + MEASURED)

BE = RES["beat"]
o = d.page("beat", "4. 받는 사람과 알람 경로", "늘 울리는 신호를 보내 두면 경로가 끊긴 것을 알 수 있어요")
for k, (n_, c_) in enumerate((("앱", ME), ("Prometheus", DATA), ("Alertmanager", OR), ("담당자", ERR))):
    x = 96 + k * 330
    o.append(p(f"position:absolute;left:{x}px;top:215px;width:270px;height:90px;box-sizing:border-box;border-radius:14px;border:4px solid {c_};background:#FFFFFF;font-size:34px;font-weight:700;line-height:82px;text-align:center;color:{c_}", n_, ' id="b%d"' % k))
    if k:
        o.append(arrow(x - 54, 260, x - 8, 260, SUB, None, 6, 18))
o.append(f'<div{fade(1)} style="position:absolute;left:760px;top:226px;width:262px;height:68px;border-radius:10px;background:rgba(163,49,49,.16)"></div>')
o.append(small(1440, 236, "가운데가 멈추면<br>알람도 못 와요", 1, 34, ERR))
t = term(alarm_rows([l for l in lines("beat_alertmanager") if "date" not in l]), y=370, max_h=330, hi=35, sid="beat", title="Alertmanager를 멈춘 시각부터")
o.append(t.html())
y = 370 + t.h + 36
o.append(caption(y, "규칙 Heartbeat의 식은 항상 참인 vector(1)이에요. 받는 쪽은 60초 동안 신호가 없으면 알려요.", 3, size=36))
o.append(caption(y + 70, f"Alertmanager를 멈추면 {mid(BE['alertmanager']):.0f}초, Prometheus를 멈추면 {BE['prometheus'][0] / 60:.0f}분 {BE['prometheus'][0] % 60:.0f}초 뒤에 알았어요." if BE['prometheus'][0] % 60 < 59.5 else "", 3, size=36))
d.save("beat", o, "알람을 보내는 서버가 멈추면 어떤 알람도 오지 않아요. 알람이 없는 이유가 정상이어서인지 고장 나서인지 구분하려고 일부러 늘 울리는 신호를 보내요. 식이 항상 참인 규칙을 만들고, 받는 쪽에서 신호가 끊기면 알려 주게 해요. 이런 장치를 dead man's switch라고도 불러요. Alertmanager를 멈춘 시각부터는 60초보다 짧게 걸렸는데, 마지막 신호가 멈추기 조금 전에 왔기 때문이에요. " + f"Prometheus를 멈췄을 때 더 오래 걸린 이유는 Alertmanager가 마지막으로 받은 알람을 몇 분 동안 살아 있는 것으로 여기기 때문이에요. 이 값은 한 번 잰 결과예요. 실습에서는 inbox가 같은 컴퓨터에 있지만, 회사에서는 신호를 받는 쪽을 다른 회사의 모니터링 서비스처럼 바깥에 둬요. 같은 서버에 두면 서버가 꺼질 때 함께 꺼져요." + MEASURED)

o = d.page("tryit", "4. 받는 사람과 알람 경로", "시험 알람을 보내서 담당자가 받는지 확인해요")
TA = lines("test_alarm")
t = term([("cmd", TA[0][2:])] + alarm_rows(lines("test_alarm_in")), max_h=420, hi=36, sid="tryit", keep=("--annotation='summary=", '보이면 답해 주세요"\''))
o.append(t.html())
y = 200 + t.h + 50
for k, (a_, b_) in enumerate((("언제", "알람을 새로 만들었을 때, 당직자가 바뀌었을 때, 한 달에 한 번"), ("무엇을", "휴대폰이 무음이어도 울리는지, 문구만 보고 할 일을 아는지"), ("답이 없으면", "몇 분 뒤 누구에게 넘어가는지까지 확인해요"))):
    o.append(big(96, y + k * 96, a_, OR, k + 1, 40))
    o.append(small(420, y + k * 96 + 4, b_, k + 1, 38, INK))
d.save("tryit", o, "알람 규칙이 맞아도 담당자의 휴대폰까지 가지 못하면 장애를 알 수 없어요. amtool은 Alertmanager와 함께 들어 있는 명령이고, 시험 알람을 바로 넣을 수 있어요. 메일이 스팸함에 들어가거나 휴대폰이 무음이거나 퇴사한 사람에게 가는 일은 시험해 봐야 알아요. 당직자가 10분 안에 답하지 않으면 다음 사람에게 넘어가는 순서도 정하고 함께 시험해요. 이렇게 다음 사람에게 넘기는 것을 에스컬레이션이라고 해요. CloudWatch에서는 set-alarm-state 명령으로 같은 시험을 해요." + MEASURED)

# part 5 --------------------------------------------------------------------------------------------------------------
o = d.page("order", "5. 장애 연습과 기록", "장애가 났을 때 할 일을 평소에 순서대로 적어 둬요")
ladder(o, [("시각을 적고 알려요", "\"확인하고 있어요\" 한 줄이면 돼요. 여러 명이 따로 고치는 일을 막아요", ME), ("고객이 겪는 일을 확인해요", "bash check.sh로 어느 주소가 실패하는지 봐요", DATA), ("먼저 되돌려요", "방금 한 배포, 켠 기능, 멈춘 서버를 원래대로 돌려요", ERR), ("회복을 확인해요", "check.sh를 다시 실행하고 해결 알람을 기다려요", OK), ("그다음 원인을 찾아요", "로그와 지표는 남아 있으니 주문이 되는 상태에서 봐요", OR)], y0=210, step=140, x2=760)
o.append(why("급할 때는 단계를 빠뜨리기 쉬워서, 평소에 적고 동료와 한 번 따라 해 봐요", 6))
d.save("order", o, "장애 때 할 일을 순서대로 적어 둔 문서를 runbook이라고 해요. 먼저 시각을 적고 팀에 알린 다음, 고객에게 무슨 일이 생기는지 확인해요. 그리고 원인을 찾기 전에 방금 바꾼 것부터 되돌려요. 이전 버전으로 되돌리는 방법은 13강에서 배웠어요. 고객이 주문할 수 있는지 다시 확인하고, 원인은 마지막에 찾아요. AWS의 Well-Architected 문서는 알람마다 맡은 사람과 대응 순서를 정하고, 적은 runbook을 동료에게 따라 하게 해서 빠진 곳을 고치라고 해요.", part=("p5", "장애 연습과 기록"))

RB = F("runbook.md").split("\n")
o = d.page("runbook", "5. 장애 연습과 기록", "runbook에는 상황마다 칠 명령을 그대로 적어요")
i = RB.index("## 주문이 실패할 때")
j = RB.index("## 지표가 끊겼을 때")
txt = "\n".join(l for l in RB[i:j] if l)
o_rows = [l for l in txt.split("\n")]
wrapped = []
for l in o_rows:
    cur = ""
    for w_ in l.split(" "):
        if cur and tw(cur + " " + w_, 30) > 1640:
            wrapped.append(cur)
            cur = "   " + w_
        else:
            cur = (cur + " " + w_) if cur else w_
    wrapped.append(cur)
c = Code(96, 200, 1728, "\n".join(wrapped), title="runbook.md", lang="md", fs=30, sid="runbook", lh=1.65)
o.append(c.html())
o.append(c.mark(1, None, "docker compose start db", OK))
o.append(c.band(2, c.find("SHOW_SOLD=0"), c.find("SHOW_SOLD=0") + 1, OK))
o.append(caption(200 + c.h + 36, "\"상황을 보고 판단해요\" 대신, 무엇을 보고 어떤 명령을 칠지 적어요.", 3, size=38))
d.save("runbook", o, "실습에서 쓴 runbook의 두 절이에요. 알람의 할 일에 적힌 절 이름과 제목이 같아서 바로 찾을 수 있어요. 무엇을 보면 되는지, 그 결과가 이러면 어떤 명령을 치는지까지 적어요. 화면이 느릴 때는 최근에 켠 기능부터 꺼요. 원인을 몰라도 고객은 바로 빨라진 화면을 써요. 이 문서는 코드와 같은 Git 저장소에 두고, 배포 방법이 바뀌면 함께 고쳐요. 맡은 사람과 마지막으로 따라 해 본 날도 맨 위에 적어 둬요.")

DB = sorted(RES["db"], key=lambda r: r["alarm"])
db = DB[1]
sec_ = lambda c: sum(int(v) * m for v, m in zip(c.split(":"), (3600, 60, 1)))  # noqa: E731
again = sorted(sec_(r["clock"][3]) - sec_(r["clock"][2]) for r in RES["db"])  # from the start command to the first order
o = d.page("drill1", "5. 장애 연습과 기록", f"데이터베이스를 멈추고 {db['alarm']:.0f}초 뒤에 알람을 받았어요")
SPAN = 150
X, W = 110, 1690
px = lambda s: X + W * s / SPAN  # noqa: E731
o.append(rect(X, 420, W, 14, LINE))
o.append(rect(X, 414, W * db["back"] / SPAN, 26, ERR, 1))
MK = [(0, "멈춤", "0초", ERR, 1, 200), (db["alarm"], "알람", f"{db['alarm']:.0f}초", OR, 1, 200), (db["back"], "주문 성공", f"{db['back']:.0f}초", OK, 2, 500), (db["resolved"], "해결 알람", f"{db['resolved']:.0f}초", DATA, 3, 200)]
for s, a_, b_, c_, n_, y in MK:
    o.append(f'<div{fade(n_)} style="position:absolute;left:{px(s) - 17:.0f}px;top:410px;width:34px;height:34px;border-radius:50%;background:{c_}"></div>')
    left = max(96, min(px(s) - 130, 1564)) if s else 96
    al = "center" if s else "left"
    o.append(p(f"position:absolute;left:{left:.0f}px;top:{y + (0 if y == 200 else 0)}px;width:260px;text-align:{al};font-size:36px;font-weight:700;color:{c_};white-space:nowrap", a_, fade(n_)))
    o.append(p(f"position:absolute;left:{left:.0f}px;top:{y + 50}px;width:260px;text-align:{al};font-family:{MONO};font-size:60px;font-weight:700;color:{c_};white-space:nowrap", b_, fade(n_)))
rows = [[f"{k + 1}번째"] + [f"{r['alarm']:.0f}초", f"{r['back']:.0f}초", f"{r['resolved']:.0f}초", f"{r['failed']}건"] for k, r in enumerate(RES["db"])]
o.append(table(96, 660, 1728, [("연습", 328), ("알람까지", 350), ("주문 성공까지", 350), ("해결 알람까지", 350), ("그동안 실패한 주문", 350)], rows, fs=34, rowh=62, attrs=STAGGER(4, 60), mono_cols=(1, 2, 3, 4)))
o.append(caption(930, "알람을 받자마자 명령을 친 결과예요. 사람이 일어나 문서를 여는 시간은 빠져 있어요.", 4, size=34))
d.save("drill1", o, f"고객이 1초에 두 건씩 주문하는 동안 데이터베이스를 멈췄어요. 세 번 가운데 알람까지 걸린 시간이 중간인 연습을 그렸어요. {db['alarm']:.0f}초 뒤에 알람이 왔고, runbook대로 확인하고 데이터베이스를 다시 켜서 {db['back']:.0f}초에 주문이 다시 성공했어요. 켜는 명령을 친 뒤에도 {sec_(db['clock'][3]) - sec_(db['clock'][2])}초가 더 걸렸고, 다른 연습에서는 {again[2]}초까지 걸렸어요. 연결 풀이 실패할수록 다시 시도하는 간격을 늘리기 때문이에요. 급하면 앱을 다시 켜도 돼요. 해결 알람은 {db['resolved']:.0f}초에 왔어요. 실패한 비율이 최근 1분 창에서 5퍼센트 아래로 내려가야 하고, 알람을 묶어 보내는 간격도 있어서 늦어요. 그동안 실패한 주문은 {db['failed']}건이에요. 연습은 스크립트가 알람을 받자마자 명령을 쳤기 때문에 실제보다 짧아요. 실제로는 사람이 답하고 문서를 여는 시간이 가장 길어요. 실패한 주문에는 check.sh가 보낸 것도 들어 있어요." + MEASURED)

SL = sorted(RES["slow"], key=lambda r: r["alarm"])
sl = SL[1]
val = lambda k, key: float(re.search(key + r".*?=> ([\d.e-]+)", O(k))[1])  # noqa: E731
P95 = val("slow_p95", '/products"')
USED = val("slow_used", "shop")
CPU = val("slow_cpu", "shop")
o = d.page("drill2", "5. 장애 연습과 기록", "새 기능을 켰더니 상품 목록이 느려졌고, 꺼서 되돌렸어요")
t = term(alarm_rows([l for l in lines("drill_slow2") if "할 일" not in l]), max_h=300, hi=36, sid="drill2", title="판매량 표시 기능을 켠 뒤")
o.append(t.html())
y = 200 + t.h + 46
for k, (a_, b_, s_, c_) in enumerate((("/products의 p95", f"{P95:.2f}초", "평소 0.01초", ERR), ("사용 중인 데이터베이스 연결", f"{USED:.0f}개", "평소 0~2개, 최대 5개", OR), ("앱의 CPU", f"{CPU * 100:.0f}%", f"평소 {val('base', 'shop') * 100:.0f}%. 여유가 있어 보여요", OK))):
    x = 96 + k * 590
    o.append(small(x, y, a_, k + 1, 34, INK))
    o.append(p(f"position:absolute;left:{x}px;top:{y + 50}px;font-size:90px;font-weight:900;color:{c_};white-space:nowrap;line-height:1.3", b_, rise(k + 1)))
    o.append(small(x, y + 178, s_, k + 1, 32))
o.append(caption(y + 270, "CPU만 보고 있었다면 몰랐을 장애예요. 앱은 느린 쿼리가 끝나기를 기다리기만 해서 CPU를 거의 쓰지 않아요.", 4, size=36))
o.append(caption(y + 340, f"켠 뒤 {sl['alarm']:.0f}초에 알람이 왔고, SHOW_SOLD=0으로 다시 켠 뒤 해결 알람까지 {sl['resolved'] - sl['back']:.0f}초가 걸렸어요.", 4, size=36))
d.save("drill2", o, f"두 번째 연습은 느린 쿼리예요. 상품 옆에 판매량을 보여 주는 기능을 켰는데, 판매량을 세는 쿼리가 오래 걸리는 상황이에요. 컴퓨터마다 결과가 달라지지 않도록 진짜 집계 대신 1.5초 기다리는 쿼리를 넣었어요. p95는 {P95:.2f}초로 나왔어요. 1초와 2초 사이의 구간에서 어림한 값이라 1.5초보다 크게 나와요. 원인을 찾을 때는 오른쪽 두 숫자를 봐요. CPU는 {CPU * 100:.0f}퍼센트뿐인데 데이터베이스 연결을 {USED:.0f}개나 쓰고 있어요. 요청이 더 늘어 5개를 다 쓰면 주문까지 실패해요. runbook대로 최근에 켠 기능부터 껐어요. 이렇게 이미지를 다시 만들지 않고 설정값으로 켜고 끄는 것을 기능 스위치라고 해요. 느린 쿼리를 찾아 고치는 방법은 FastAPI 20강에 있어요." + MEASURED)

o = d.page("blame", "5. 장애 연습과 기록", "기록에는 누가 잘못했는지 대신 왜 막지 못했는지 적어요")
for k, (a_, b_) in enumerate((("kim이 실수로 운영 데이터베이스를 멈췄다.", "연습용과 운영용 명령이 같아서, 확인 없이 운영 데이터베이스가 멈췄다."), ("lee가 알람을 늦게 봤다.", "알람이 메일로만 와서 새벽에 울리지 않았다."), ("다음부터 조심한다.", "운영 데이터베이스를 멈추는 권한을 배포 계정에서 뺀다. 담당 park, 1월 8일까지."))):
    y = 215 + k * 225
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:1728px;font-size:38px;color:{ERR};white-space:nowrap", f'<span style="font-weight:900">고치기 전</span>&#160;&#160;{a_}', rise(k + 1)))
    o.append(p(f"position:absolute;left:96px;top:{y + 66}px;width:1728px;font-size:40px;font-weight:700;color:{INK};white-space:nowrap", f'<span style="font-weight:900;color:{OK}">고친 뒤</span>&#160;&#160;{b_}', rise(k + 1)))
    if k < 2:
        o.append(rect(96, y + 170, 1728, 2, LINE, r=0))
o.append(caption(910, "잘못한 사람을 찾는 기록이 되면, 다음에 실수한 사람이 바로 알리지 않아요.", 4, size=40))
d.save("blame", o, "장애가 끝나면 며칠 안에 기록을 남겨요. 영어로 postmortem이라고 해요. 시간순으로 있었던 일, 고객이 받은 영향, 원인, 다시 막을 일을 적어요. 위 문장처럼 사람을 원인으로 적으면 고칠 것이 없어요. 다음에 다른 사람이 같은 명령을 치면 또 멈춰요. 아래처럼 적으면 바꿀 것이 보여요. 마지막 줄의 다시 막을 일에는 담당과 날짜를 적어요. 조심하겠다는 다짐은 확인할 수가 없어요. SRE 책은 이런 기록을 쓰는 기준도 미리 정해 두라고 해요. 고객이 겪은 장애가 정한 시간을 넘었을 때, 데이터를 잃었을 때, 알람이 아니라 사람이 먼저 발견했을 때 같은 기준이에요. 문장은 예시예요.")

PM = F("postmortem.md")
sec = lambda h: [l for l in PM.split("## " + h)[1].split("\n## ")[0].split("\n") if l.startswith("|")][2:]  # noqa: E731
cells = lambda l: [x.strip().replace("`", "") for x in l.strip("|").split("|")]  # noqa: E731
o = d.page("record", "5. 장애 연습과 기록", "시간순 기록은 알람과 명령을 친 시각으로 채워요")
o.append(table(96, 200, 1040, [("시각", 220), ("있었던 일", 820)], [cells(l) for l in sec("시간순 기록")], fs=32, rowh=92, mono_cols=(0,), attrs=STAGGER(1, 70)))
o.append(p(f"position:absolute;left:1200px;top:206px;font-size:38px;font-weight:900;color:{OK}", "다시 막을 일", rise(2)))
for k, l in enumerate(sec("다시 막을 일")):
    a_, b_, c__ = cells(l)
    y = 280 + k * 196
    o.append(f'<div{rise(2)}{DELAY(k * 90)} style="position:absolute;left:1200px;top:{y}px;width:624px;height:172px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {LINE};padding:20px 26px;display:flex;flex-direction:column;justify-content:space-between">'
             + p(f"font-size:31px;line-height:1.35;font-weight:700;color:{INK};word-break:keep-all", a_) + p(f"font-size:30px;color:{OK};font-weight:700", f"{b_} · {c__}") + "</div>")
o.append(caption(890, "알아채기까지 걸린 시간과 고치기까지 걸린 시간을 나눠 보면 어디를 줄일지 정할 수 있어요.", 3, size=38))
d.save("record", o, "연습 가운데 하나를 실제 시각으로 적은 기록이에요. inbox 화면과 명령을 친 시각만 옮기면 돼서 기억에 기대지 않아요. 알아채기까지 걸린 시간이 길면 알람을 고치고, 고치기까지 걸린 시간이 길면 runbook이나 되돌리는 방법을 고쳐요. 다시 막을 일에는 담당과 기한이 있어요. 이 일들은 팀이 평소에 쓰는 할 일 목록에 옮겨 둬야 실제로 끝나요. 전체 글은 완성 파일의 postmortem.md에 있어요." + MEASURED)

# part 6 --------------------------------------------------------------------------------------------------------------
o = d.page("names", "6. 클라우드에서 쓸 때", "실습에서 나눈 일을 클라우드에서는 이런 이름으로 해요")
o.append(pairs(96, 200, 1728, [["지표를 모으기", "CloudWatch 지표", "Cloud Monitoring 지표"], ["실패한 요청", "HTTPCode_Target_5XX_Count", "run.googleapis.com/request_count"], ["알람 규칙", "CloudWatch 알람", "알림 정책"], ["받는 사람", "SNS 주제", "알림 채널"], ["지표가 끊겼을 때", "treat-missing-data", "데이터 없음 조건"], ["바깥에서 불러 보기", "CloudWatch Synthetics", "업타임 체크"]], first="하는 일", fs=33, rowh=102))
o.append(caption(935, "ECS와 Cloud Run은 요청 수와 응답 시간을 저절로 남겨요. 주소별로 나눈 지표는 앱이 직접 보내야 해요.", 2, size=36))
d.save("names", o, "실습에서 한 일은 클라우드에도 그대로 있어요. 컨테이너를 배포하면 앱에 코드를 넣지 않아도 요청 수와 응답 시간이 남아요. ECS Express Mode는 앞에 있는 로드 밸런서가 남기고, Cloud Run은 서비스가 남겨요. 다만 이 지표는 서비스 전체의 숫자예요. 주문만 따로 보려면 실습처럼 앱이 주소별 지표를 만들어 보내야 해요. 그래서 처음에는 서비스 전체의 실패 비율로 시작하고, 주문처럼 중요한 일부터 앱에서 지표를 더해요.", part=("p6", "클라우드에서 쓸 때"))

o = d.page("aws", "6. 클라우드에서 쓸 때", "AWS는 put-metric-alarm 하나로 규칙과 받는 곳을 정해요")
PUT = lines("aws_put")
cmd = PUT[0][2:]
opts = re.split(r" (?=--)", cmd)
rows = [("cmd", opts[0] + " \\")] + [("cmd2", "  " + x + (" \\" if k < len(opts) - 2 else "")) for k, x in enumerate(opts[1:])]
t = Term(96, 200, 1728, rows + [("cmd", l[2:]) if l.startswith("$ ") else ("out", l) for l in PUT[1:]], fs=25, title="흉내 AWS(Moto)에 실제로 친 명령", sid="aws")
o.append(t.html())
for n_, key, txt, c_ in ((1, "--threshold 5", "5%", ERR), (1, "--evaluation-periods 3", "5분씩 세 번 가운데", OR), (1, "--datapoints-to-alarm 2", "두 번 넘으면", OR), (2, "--treat-missing-data", "데이터가 없으면 정상으로 봐요", DATA), (3, "--alarm-actions", "SNS 주제에 연결된 사람에게", OK)):
    o.append(t.tag(n_, t.find(key), txt, c_, size=28))
o.append(caption(200 + t.h + 26, "실패 비율과 최소 100건은 shop-alarm.json에 있어요. 지표가 끊긴 것은 알람을 하나 더 만들어서 봐요.", 4, size=34))
d.save("aws", o, "CloudWatch 알람은 이 명령으로 만들어요. metrics에 준 파일에는 지표 세 개와 계산식이 있어요. 앱이 낸 5xx와 로드 밸런서가 낸 5xx를 더해서 전체 요청으로 나누고, 5분 동안 100건이 안 되면 0으로 봐요. 앱이 모두 멈추면 로드 밸런서가 대신 5xx를 내기 때문에 둘을 더해야 해요. evaluation-periods와 datapoints-to-alarm은 실습의 for와 비슷한 일을 해요. 세 번 가운데 두 번 넘으면 울려요. 이 명령은 흉내 AWS에서 받아들여진 것까지 확인했고, 계산식의 결과는 진짜 계정에서 확인하지 못했어요. 메일 주소를 SNS에 등록하면 확인 메일이 가고, 그 메일의 링크를 눌러야 알람이 와요.")

GY = F("cloud/shop-policy.yaml").split("\n")
o = d.page("gcp", "6. 클라우드에서 쓸 때", "GCP는 같은 PromQL을 알림 정책에 넣어요")
g = "\n".join(GY).replace('monitored_resource="cloud_run_revision", service_name="shop-api"', '…').replace('sum(rate(run_googleapis_com:request_count{…}[5m])) >', 'sum(rate(run_googleapis_com:request_count{…}[5m])) >')
c = code("\n".join(g.rstrip("\n").split("\n")[3:12]), "cloud/shop-policy.yaml", "yml", max_h=520, hi=32, sid="gcp", lh=1.5)
o.append(c.html())
o.append(c.mark(1, None, "run_googleapis_com:request_count", GCP))
o.append(c.mark(2, None, "duration: 300s", OR))
t = Term(96, 200 + c.h + 26, 1728, [("cmd", "gcloud monitoring policies create --policy-from-file=cloud/shop-policy.yaml \\"), ("cmd2", "  --notification-channels=채널_이름")], fs=30, title="읽기만 해요. 진짜 프로젝트에 정책이 만들어져요", sid="gcp")
o.append(t.html())
o.append(caption(200 + c.h + 26 + t.h + 26, "이름의 첫 /를 :로, 나머지 .과 /를 _로 바꾼 것이 PromQL에서 쓰는 이름이에요.", 3, size=36))
d.save("gcp", o, "Cloud Monitoring의 알림 정책에는 PromQL을 그대로 쓸 수 있어요. 실습에서 만든 식에서 지표 이름과 레이블만 바꿨어요. run.googleapis.com/request_count라는 이름은 PromQL에서 첫 슬래시를 콜론으로, 나머지 점과 슬래시를 밑줄로 바꿔 적어요. 중괄호 안의 서비스 이름은 길어서 화면에서 점 세 개로 줄였어요. duration이 for와 같은 일을 해요. 명령은 읽기만 해요. 파일의 문법은 promtool로 확인했지만 진짜 프로젝트에는 만들어 보지 않았어요. 알림 채널은 콘솔의 Monitoring에서 메일이나 대화방을 등록하면 만들어져요.")

o = d.page("cost", "6. 클라우드에서 쓸 때", "비용과 LLM 답의 품질도 기준을 정해 두고 봐요")
CO = [["이번 달 비용", "예산의 50%, 80%, 100%", "근무 시간", "예산 알림은 하루쯤 늦고, 지출을 막지는 않아요"], ["하루 토큰 비용", "평소 하루의 3배", "지금 확인", "반복 호출이나 키 유출일 수 있어요"], ["거절하거나 잘린 답", "평소 비율의 2배", "근무 시간", "모델이나 프롬프트를 바꾼 뒤에 봐요"], ["고객이 누른 \"도움 안 됨\"", "지난주보다 늘었는지", "근무 시간", "상태 코드는 200이라 오류율에 안 보여요"]]
o.append(table(96, 200, 1728, [("볼 것", 430), ("기준의 예", 420), ("급한 정도", 230), ("알아 둘 점", 648)], CO, fs=34, rowh=132, attrs=STAGGER(1, 80), colors={(0, 0): OR, (1, 0): AGENT, (2, 0): AGENT, (3, 0): AGENT, (1, 2): ERR}))
o.append(caption(890, "예산 알림을 거는 방법은 2강, LLM 요청을 기록하는 방법은 LLM 운영 2강에 있어요.", 2, size=36))
d.save("cost", o, "비용도 알람으로 봐요. 다만 클라우드의 비용 자료는 늦게 모여요. AWS 문서는 청구 자료를 하루에 한 번 이상 갱신한다고 적고, 예산 알림도 그 자료를 보고 와요. 그러니 갑자기 늘어난 비용은 요청 수나 토큰 수처럼 바로 모이는 지표로 먼저 알아채야 해요. LLM을 쓰는 서비스라면 세 가지를 더 봐요. 토큰 비용, 거절하거나 중간에 잘린 답의 비율, 고객의 평가예요. 이상한 답도 상태 코드는 200이라 오류율에는 나타나지 않아요. 기준의 예는 이 강의에서 고른 값이에요.")

o = d.page("field", "6. 클라우드에서 쓸 때", "실무에서는 이 실습에 네 가지를 더해요")
ladder(o, [("바깥에서도 확인해요", "모니터링 서버까지 함께 꺼질 때가 있어요. 다른 곳에서 1분마다 불러요", NET), ("규칙을 테스트해요", "alerts_test.yml처럼 울릴 때와 안 울릴 때를 적고 CI에서 돌려요", ME), ("당직 순서를 정해요", "10분 안에 답이 없으면 다음 사람에게 넘기고, 당직을 번갈아 맡아요", OR), ("울린 알람을 되돌아봐요", "한 달에 한 번, 할 일이 없었던 알람은 고치거나 지워요", OK)], y0=220, step=165, x2=720)
o.append(caption(890, "실습의 Prometheus는 내 컴퓨터 한 대에만 지표를 저장해요.", 5, size=36))
d.save("field", o, "회사에서는 실습에 네 가지를 더해요. 첫째, 모니터링 서버와 떨어진 곳에서 고객처럼 불러 보는 확인을 둬요. 클라우드의 업타임 체크가 이 일을 해요. 둘째, 알람 규칙도 코드라서 테스트를 만들어요. 실습 파일의 alerts_test.yml은 새벽 네 건의 상황에서 울리지 않는지, 절반이 실패하면 울리는지 확인해요. 최소 건수 조건을 지우면 테스트가 실패해요. 셋째, 당직 순서를 정해요. 한 사람만 받으면 그 사람이 쉬는 날에는 아무도 몰라요. 넷째, 한 달에 한 번 알람을 모아 보고 할 일이 없었던 알람을 고치거나 지워요. 알람이 늘기만 하면 급한 것을 놓쳐요.")

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["알람이 한 번도 안 와요", "규칙 파일을 고친 뒤 다시 읽지 않았어요", "문법을 확인하고 Prometheus를 다시 켜요"], ["식의 결과가 비어 있어요", "레이블 이름이 틀렸거나 나눌 요청이 없어요", "분모만 따로 조회해요"], ["첫 실패를 놓쳐요", "5xx 줄이 실패한 뒤에 생겼어요", "watch처럼 레이블을 먼저 만들어요"],
           ["고쳤는데 계속 울려요", "실패가 최근 1분 안에 남아 있어요", "check.sh로 먼저 확인하고 기다려요"], ["해결됐다는데 주문이 안 돼요", "지표가 끊겨서 알람이 꺼졌어요", "MetricsMissing 규칙을 만들어요"]],
          "실습하다 막히면 증상으로 찾아요. 알람이 안 오면 규칙을 다시 읽었는지부터 확인해요. promtool check rules로 문법을 보고 Prometheus를 다시 켜요. 식의 결과가 비면 나누는 쪽만 따로 조회해 봐요. 넷째 줄은 정상이에요. 1분 창에서 실패가 빠져나가야 해결 알람이 와요. 마지막 줄처럼 해결 알람이 왔는데 주문이 안 되면 지표가 끊긴 것이니 check.sh의 결과를 믿어요.",
          cols=(("메시지·증상", 560), ("원인", 600), ("해결", 568)), fs=30, rowh=124)
d.recap([("고객이 겪는 일을 알고 싶을 때", "실패한 비율과 p95", "result=\"5xx\" · histogram_quantile", ERR), ("거짓 알람이 잦을 때", "최소 건수", "and sum(increase(…[1m])) >= 20", OR), ("받는 사람을 고를 때", "severity", "page는 지금 · ticket은 근무 시간", ME), ("지표가 끊길 때", "absent", "absent(up{job=\"shop\"} == 1)", DATA),
         ("알람 경로가 의심될 때", "시험 알람", "amtool alert add", NET), ("장애가 났을 때", "runbook", "알리기 · 확인 · 되돌리기 · 기록", OK)],
        "내가 만든 서비스에서 고객이 겪는 증상 두 가지를 고르고, 알람 하나와 runbook 한 쪽을 만들어 봐요.",
        "오늘 배운 것을 언제 쓰는지로 모았어요. 고객이 겪는 일은 실패한 비율과 p95로 봐요. 거짓 알람이 잦으면 최소 건수를 붙이고, 지금 깨울 것과 내일 볼 것을 나눠요. 지표가 끊기는 것도 알람으로 만들고, 알람이 담당자에게 닿는지 시험해요. 장애가 나면 runbook의 순서대로 되돌리고, 끝난 뒤에 다시 막을 일을 담당과 함께 적어요. 다음에는 내가 만든 서비스에 같은 것을 붙여 봐요. 두 가지 증상과 알람 하나면 시작할 수 있어요.",
        head="해 볼 일")
d.cheatsheet("지표와 알람, 장애 대응 한 장", ("알람 만들기", OR, [("증상부터", "실패한 비율, p95"), ("for", "참인 상태가 이어져야 울려요"), ("최소 건수", "요청이 적은 시간의 거짓 알람을 줄여요"), ("severity", "지금 확인과 근무 시간을 나눠요"), ("runbook", "열어 볼 문서의 절 이름"), ("absent", "지표가 끊기면 울려요"), ("Heartbeat", "늘 울려서 경로를 확인해요")]),
             ("장애 대응", ERR, [("1 알리기", "시각을 적고 팀에 한 줄 남겨요"), ("2 확인", "bash check.sh로 고객이 겪는 일을 봐요"), ("3 되돌리기", "배포, 기능, 서버를 원래대로 돌려요"), ("4 회복 확인", "주문이 되는지 보고 해결 알람을 기다려요"), ("5 원인 찾기", "로그와 지표를 봐요"), ("6 기록", "시간순, 원인, 다시 막을 일과 담당")]),
             "왼쪽은 알람을 만들 때, 오른쪽은 알람을 받았을 때 봐요. 오른쪽은 인쇄해서 당직 자리에 붙여 둬도 돼요. 명령은 README의 명령어 요약에 있어요.", kw=(280, 280))

PARTS = [("Clock", ERR, "늦게 알게 된 장애", "late", "health"), ("Activity", ME, "지표 남기기", "flow", "p95"), ("Settings", OR, "알람 기준 정하기", "first", "slo"), ("PaperPlane", NET, "받는 사람과 알람 경로", "levels", "tryit"), ("Wrench", OK, "장애 연습과 기록", "order", "record"), ("Cloud", GCP, "클라우드에서 쓸 때", "names", "field")]
d.finish(["cover", "toc", "late", "three", "symptom", "health", "flow", "count", "wrap2", "raw", "ratio", "p95", "first", "dawn", "window", "least", "numbers", "slo", "levels", "message", "noisy", "gone", "beat", "tryit",
          "order", "runbook", "drill1", "drill2", "blame", "record", "names", "aws", "gcp", "cost", "field", "trouble", "recap", "cheatsheet"], PARTS,
         "여섯 부분으로 나눠서 봐요. 먼저 주문이 실패하는데 아무도 몰랐던 이유를 보고, 요청 수와 응답 시간을 지표로 남겨요. 그다음 거짓 알람이 나지 않는 기준을 정하고, 누가 언제 받을지와 알람이 오지 않는 경우를 다뤄요. 다섯째 부분에서는 데이터베이스를 멈추고 느린 기능을 켜서 알람부터 복구까지 재요. 마지막으로 같은 일을 AWS와 GCP에서 하는 이름과 명령을 봐요.")
