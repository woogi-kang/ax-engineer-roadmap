# Slides of FastAPI 16강, part 4 to the end. Run through gen.py after slides1.py.

def tlines(scene):
    """pytest's screen without colors, one line each."""
    return [l.rstrip() for l in clean(SC[scene][0]["out"]).split("\n")]


def trows(ls):
    """Colors for pytest lines."""
    out = []
    for l in ls:
        k = "dim" if l.startswith("(") else "err" if l.startswith(("E ", "FAILED")) or "failed" in l else "ok" if "passed" in l or "PASSED" in l else "out"
        out.append((k, l))
    return out


def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "해결: " + text, rise(order))


def psql_t(x, y, w, scene, i, fs, title, attrs=""):
    r = SC[scene][i]
    out = [l for l in clean(r["out"]).split("\n") if l.strip()]
    return T(x, y, w, [("cmd", r["cmd"])] + [("out", l) for l in out], fs, title, attrs, min_fs=20)


def runs(name):
    return FACTS["runs"][name]


def med(name):
    return sorted(runs(name), key=lambda v: 99 if v is None else v)[1]


# =====================================================================================================================
# Part 4: what an open screen holds on to
# =====================================================================================================================
P4 = "4. 오래 열린 연결 관리하기"
o = [sec("held")] + head(P4, "화면 20개를 열면 데이터베이스 연결 20개가 묶여요")
t1 = psql_t(96, 190, 1728, "held", 0, 20, "다른 터미널 · 화면 20개를 열어 둔 동안")
o.append(t1.html())
i_ = t1.find("idle in transaction")
o.append(t1.box(1, i_, "idle in transaction", RED))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 50, t1.y(i_), "SQL을 실행하지 않는데 닫히지 않은 연결", lt(RED), 1, 27))
yy = t1.top + t1.h + 44
L = Line(96, yy, 1690, 10, 3, labw=400, rowh=88)
o.append(L.name(0, "토큰 확인", PUR, fade(2), sub="get_admin"))
o.append(L.bar(0, 0, 0.35, PUR, "", 2))
o.append(L.end(0, 0.35, "처음 한 번", PUR, 2, 26))
o.append(L.name(1, "DB 연결", RED, fade(2), sub="Depends(get_conn)"))
o.append(L.bar(1, 0, 10, RED, "화면을 닫을 때까지 열려 있어요", 2, delay=300))
o.append(L.name(2, "응답 보내기", SSE, fade(2), sub="GET /packing/orders"))
o.append(L.bar(2, 0.1, 10, SSE, "새 주문을 기다리는 중", 2))
dead = "{}~{}".format(min(FACTS["held100_dead"]), max(FACTS["held100_dead"]))
o.append(note_box(96, yy + 290, 830, b("연결이 닫히지 않는 이유") + "<br>yield로 만든 의존성은 응답을 다 보낸 뒤에 정리돼요. 이 응답은 끝나지 않아요", RED, 3, 29))
o.append(note_box(990, yy + 290, 834, b("화면 100개를 세 번 열어 본 결과") + f"<br>연결은 100개까지라서 화면 {dead}개가 " + m("too many clients", RED) + " 오류로 끊겼어요", RED, 3, 29))
o.append(caption(yy + 452, "packing.py는 연결을 바로 닫았지만, " + b("로그인 확인", PUR) + "에 쓴 연결이 남았어요", 4, size=33))
W("held", o, "출고 화면을 20개 열었더니 데이터베이스 연결 20개가 쉬는 채로 남았어요. pg_stat_activity는 PostgreSQL이 지금 열린 연결을 보여 주는 뷰예요. idle in transaction은 트랜잭션을 시작한 뒤 SQL을 실행하지 않고 쉬는 상태예요. packing.py는 connect로 주문을 찾고 바로 연결을 닫았어요. 남은 것은 관리자인지 확인하려고 get_user가 받은 연결이에요. 8강에서 배운 yield 의존성은 응답을 다 보낸 뒤에 연결을 닫아요. 보통 요청은 응답이 금방 끝나서 문제가 없었어요. PostgreSQL은 기본으로 연결을 100개까지 받으니, 화면이 늘면 연결하지 못하는 화면이 생겨요. 조회하는 순간에 새 주문을 찾던 연결이 있으면 한두 개가 더 보일 수 있어요. 가로 막대는 설명용이고, 길이는 잰 값이 아니에요.")

o = [sec("scope")] + head(P4, "scope=\"function\"이면 응답을 보내기 전에 연결을 닫아요")
def tokline(tid, words, attrs=""):
    return (f'<div id="{tid}"{attrs} style="position:absolute;left:96px;top:196px;width:1728px;height:120px;border-radius:16px;background:{ED_BG};display:flex;align-items:center;padding-left:44px;box-sizing:border-box">'
            + p(f"font-family:{MONO};font-size:42px;font-weight:700;white-space:pre", "".join(tok(k, e(t).replace(" ", "&#160;"), f"color:{c}") for k, t, c in words)) + '</div>')
WD = [("a", "conn=", SY["var"]), ("d", "Depends", SY["cls"]), ("p", "(", SY["punc"]), ("g", "get_conn", SY["var"]), ("s", ', scope="function"', LT[GR]), ("z", ")", SY["punc"])]
o.append(tokline("mo1", WD[:4] + WD[5:], MORPH_FROM()))
o.append(tokline("mo2", WD, MORPH(1, "mo1")))
for k, (t_, sb, c, wd, od) in enumerate((("적지 않으면", "응답을 다 보낸 뒤에 닫아요", RED, 10, 2), ('scope="function"', "경로 함수가 끝나면, 응답을 보내기 전에 닫아요", SRV, 0.5, 2))):
    yy = 352 + k * 128
    L = Line(96, yy, 1690, 10, 1, labw=400, rowh=100)
    o.append(L.name(0, t_ if k == 0 else m(t_, c), c, fade(od), sub="DB 연결"))
    o.append(L.bar(0, 0, wd, c, sb if k == 0 else "", od))
    if k:
        o.append(L.end(0, wd, sb, c, od, 28))
assert FACTS["freed100_dead"] == [0, 0, 0]
fr = clean(SC["freed"][0]["out"])
n20 = sum(int(x) for x in re.findall(r"^\s*idle in transaction\s*\|\s*(\d+)", fr, re.M))
t1 = psql_t(96, 626, 1000, "freed", 0, 24, "다른 터미널 · 다시 화면 20개", fade(3))
o.append(t1.html())
o.append(big(1160, 640, 300, "20", "개", "바꾸기 전에 묶인 연결", RED, 3))
o.append(big(1500, 640, 324, str(n20), "개", "바꾼 뒤", SRV, 3))
o.append(note_box(1160, 830, 664, "auth.py, products.py, orders.py의 " + m("Depends(get_conn)", PUR) + "을 모두 바꿔요. 편집기의 모두 바꾸기를 쓰면 빨라요", PUR, 4, 27))
o.append(why("화면이 몇 시간 열려 있어도, 로그인 확인에 쓴 연결은 응답을 보내기 전에 닫혀요.", 5))
W("scope", o, "Depends의 scope로 의존성을 언제 정리할지 정해요. 적지 않으면 응답을 다 보낸 뒤이고, function이면 경로 함수가 끝난 뒤 응답을 보내기 전이에요. 출고 화면처럼 yield로 보내는 함수에서는 첫 값을 보내기 전에 연결이 닫혀요. 바꾼 뒤에는 묶인 연결이 없었고, 화면 100개를 세 번 열었을 때도 끊긴 화면이 없었어요. 주문, 상품, 토큰을 처리하는 함수의 get_conn에 모두 적어요. 한 요청 안에서 두 설정이 섞이면 연결을 두 개 열게 돼요. scope는 FastAPI 0.121부터 있어요. 근거는 FastAPI 공식 문서의 Dependencies with yield이고 2026년 12월 28일에 확인했어요.")

cb, ca = SC["commit_before"], SC["commit_after"]
o = [sec("commit")] + head(P4, "저장에 실패했는데 201을 보내던 문제도 해결돼요")
def commit_rows(r):
    ls = [x for x in no_headers(kinds(clean(r["out"]))) if x[1].strip()]
    return [("cmd", r["cmd"])] + ls
o.append(p(f"position:absolute;left:96px;top:184px;font-size:30px;font-weight:700;color:{RED}", "scope를 적기 전"))
t1 = T(96, 230, 844, commit_rows(cb[0]), 23, "다른 터미널 · 저장을 막아 둔 데이터베이스", min_fs=23)
o.append(t1.html())
o.append(t1.box(1, t1.find("HTTP/1.1"), "201 Created", RED))
ct = [l for l in clean(cb[1]["out"]).split("\n") if l.strip()]
t2 = T(96, t1.top + t1.h + 20, 844, [("cmd", cb[1]["cmd"])] + [("out", l) for l in ct], 23, "orders 테이블의 행 수", fade(1), min_fs=21)
o.append(t2.html())
o.append(p(f"position:absolute;left:980px;top:184px;font-size:30px;font-weight:700;color:{SRV}", 'scope="function"을 적은 뒤', fade(2)))
t3 = T(980, 230, 844, commit_rows(ca[0]), 23, "다른 터미널 · 같은 데이터베이스", fade(2), min_fs=23)
o.append(t3.html())
o.append(t3.box(2, t3.find("HTTP/1.1"), "500 Internal Server Error", SRV))
o.append(note_box(980, t3.top + t3.h + 40, 844, "고객은 주문 번호를 받았는데 테이블에는 그 주문이 없어요. " + b("201로 성공이라고 응답한 뒤", RED) + "에 저장이 실패했기 때문이에요", RED, 2, 29))
yy = max(t2.top + t2.h, t3.top + t3.h + 180) + 36
o.append(caption(yy, "연결을 닫을 때 커밋해요. " + b("응답보다 먼저 닫아야", SRV) + " 실패를 고객에게 알릴 수 있어요", 3, size=34))
W("commit", o, "scope를 바꾸면 해결되는 문제가 하나 더 있어요. psycopg의 with는 연결을 닫을 때 변경한 내용을 확정해요. 이것을 커밋이라고 해요. 전에는 응답을 보낸 뒤에 닫아서, 커밋에 실패해도 고객은 이미 201을 받은 뒤였어요. 이제는 연결을 닫은 다음 응답하니 실패를 500으로 알려요. 커밋이 실패하는 일은 드물어요. 여기서는 커밋할 때 일부러 오류를 내는 트리거를 데이터베이스에 만들고 같은 요청을 보냈어요. 외래 키 위반처럼 흔한 오류는 INSERT를 실행할 때 나서, 전에도 응답하기 전에 알 수 있었어요. 이 장은 실습에서 따라 하지 않아도 돼요.")

rf = SC["reload_forever"][0]["server"]
o = [sec("reload")] + head(P4, "화면이 열려 있으면 저장해도 서버가 다시 시작되지 않아요")
t1 = S_(96, 196, 1728, rf, 28)
o.append(t1.html())
i_ = t1.find("Waiting for connections")
o.append(t1.box(1, i_, "Waiting for connections to close.", RED))
yy = t1.top + t1.h + 44
o.append(big(96, yy, 560, "12", "초", "지켜보는 동안 새 서버가 시작되지 않았어요", RED, 1))
o.append(note_box(700, yy + 10, 1124, b("Waiting for connections to close") + "<br>응답을 보내는 중인 연결이 모두 끝나야 서버를 종료한다는 뜻이에요. 출고 화면의 응답은 끝나지 않아서 계속 기다려요", RED, 1, 30))
RW = [["개발할 때", "코드를 고쳐도 반영되지 않고, 그동안 새 요청도 처리하지 못해요"], ["배포할 때", "새 버전을 올리려고 서버를 종료할 때마다 열린 화면을 기다려요"], ["토큰", "13강의 토큰은 30분이면 만료되는데, 연결된 화면은 몇 시간 뒤에도 주문을 받아요"]]
o.append(table(96, yy + 180, 1728, [("끝나지 않는 응답의 문제", 460), ("", 1268)], RW, 29, 76, attrs=STAGGER(2, 130), colors={(r, 0): INK for r in range(3)}))
o.append(caption(960, "기다리지 않으려면 서버 터미널에서 " + m("Ctrl+C", CLI) + "로 종료하고 다시 실행해요", 3, SUB, 30))
W("reload", o, "출고 화면을 하나 열어 둔 채 products.py를 저장했더니 서버가 다시 시작되지 않았어요. 파일이 바뀐 것을 감지하고 종료하려는데, 열린 연결이 끝나기를 기다리는 상태예요. 12초 동안 지켜봐도 그대로였어요. 그동안은 새 요청도 받지 않아서, 고친 코드가 잘못됐다고 오해하기 쉬워요. 배포하면서 서버를 종료할 때도 같은 일이 생겨요. 토큰도 문제예요. 13강의 토큰은 30분 뒤에 만료되지만 연결할 때 한 번만 확인하니, 연결이 이어지는 동안은 만료된 토큰으로도 주문을 받아요.")

a_ = line_no(KIT, "@router.get(") + 1
rt_ = runs("restart ten")
o = [sec("ten")] + head(P4, "10초마다 응답을 끝내고 다시 연결하기")
c0 = PYED(96, 190, 1020, None, 1, 1, 20, lines=[l for l in KF[line_no(KF, "    while True:") - 1:line_no(KF, "    while True:") + 2]])
c0.start = line_no(KF, "    while True:")
k_ = next(k for k, l in enumerate(KIT) if "range(SECONDS)" in l)
c1 = PYED(96, c0.top + c0.h + 22, 1020, KIT, k_, k_ + 2, 20, attrs=fade(1))
o.append(c0.html()); o.append(c1.html())
o.append(c0.boxw(1, 1, "while True:", RED))
o.append(c1.boxw(1, 1, "for _ in range(SECONDS):", SRV))
o.append(note_box(1160, 200, 664, m("SECONDS = 10", SRV) + "<br>파일 위쪽에 적어요. 1초씩 열 번 쉬면 응답이 끝나요", SRV, 1, 28))
o.append(note_box(1160, 370, 664, m("_", OR) + "<br>반복 횟수만 필요하고 값은 쓰지 않는다는 표시예요", OR, 1, 28))
yy = c1.top + c1.h + 44
L = Line(96, yy, 1690, 32, 2, labw=300, rowh=92)
o.append(L.name(0, "화면", CLI, fade(2), sub="packing.html"))
o.append(L.name(1, "서버", SSE, fade(2), sub="/packing/orders"))
for k in range(3):
    a = k * 11
    o.append(L.bar(0, a, a + 10, CLI, "받는 중", 2, delay=k * 350))
    o.append(L.bar(1, a, a + 10, SSE, "10초", 2, delay=k * 350))
o.append(p(f"position:absolute;left:{L.x(9.6):.0f}px;top:{yy + 186}px;font-size:26px;font-weight:700;color:{PUR}", "↑ 1초 쉬고 " + m("Last-Event-ID", PUR) + "와 함께 다시 요청해요", fade(2)))
o.append(big(96, yy + 256, 420, f"{sorted(rt_)[1]:.0f}", "초", "저장한 뒤 서버가 다시 시작될 때까지", SRV, 3, size=74))
o.append(note_box(560, yy + 262, 1264, b("연결할 때마다 토큰도 다시 확인해요") + "<br>만료된 토큰은 다음에 연결할 때 401을 받아요. 끊긴 1초 동안의 주문은 이어서 받아요", PUR, 3, 29))
W("ten", o, f"응답을 10초마다 끝내면 앞 장의 문제가 함께 해결돼요. while True를 for _ in range(SECONDS)로 바꾸고, 파일 위쪽에 SECONDS = 10을 적어요. 화면을 연 채 저장했을 때 세 번 재 보니 {', '.join(str(x) for x in rt_)}초 뒤에 새 서버가 시작됐어요. 열린 연결이 끝나기를 기다린 시간이라 길어도 10초쯤이에요. 화면은 응답이 끝나면 1초 쉬고 마지막 번호와 함께 다시 요청하니, 출고 담당자는 끊긴 것을 거의 알아채지 못해요. 연결할 때마다 get_admin이 다시 실행돼서 만료된 토큰은 거절해요. 11초에 한 번 요청하니 1초마다 요청할 때의 11분의 1이에요. SECONDS를 늘리면 요청은 더 줄지만 서버를 종료할 때 더 오래 기다려요. 막대의 간격은 코드에 적은 시간으로 그렸어요.")

KB = F["k/blocking"]
a_ = line_no(KB, "@router.get(") + 4
o = [sec("defstream")] + head(P4, "def로 만들면 화면 40개에서 다른 요청까지 멈춰요")
ed = PYED(96, 190, 1034, KB, a_, len(KB), 25)
o.append(ed.html())
o.append(ed.boxw(1, 0, "def", RED))
o.append(ed.boxw(1, ed.find("time.sleep"), "time.sleep(1)", RED))
o.append(p(f"position:absolute;left:1160px;top:196px;font-size:28px;font-weight:700;color:{INK}", "출고 화면 40개가 차지한 스레드 40개", fade(2)))
o.append(f'<div{STAGGER(2, 18)} style="position:absolute;left:1160px;top:246px;width:664px;display:flex;flex-direction:row;flex-wrap:wrap;gap:10px">'
         + "".join(f'<div style="width:73px;height:44px;border-radius:8px;background:{RED};display:flex;align-items:center;justify-content:center">' + p("font-size:19px;font-weight:700;color:#FFFFFF", "출고") + '</div>' for k in range(40)) + '</div>')
yy = max(ed.top + ed.h, 520) + 30
assert runs("def 40") == [None] * 3, runs("def 40")
o.append(big(96, yy, 480, "6", "초 넘게", "def일 때 상품 목록 요청. 기다리는 동안 응답이 없었어요", RED, 3))
o.append(big(640, yy, 480, f"{med('async 40'):.3f}", "초", "async def일 때 상품 목록 요청", SRV, 3))
o.append(note_box(1160, yy + 10, 664, "15강에서 본 스레드 40개를 화면이 하나씩 차지해서, 상품 목록을 실행할 스레드가 없어요. " + b("화면을 닫아도 그대로였어요", RED), RED, 3, 29))
RW = [[m("async def", SRV) + " + " + m("await asyncio.sleep", SRV), "쉬는 동안 다른 요청을 처리하고, 화면이 늘어도 스레드를 쓰지 않아요"], [m("await asyncio.to_thread(…)", SRV), "새 주문을 찾는 몇 밀리초 동안만 스레드를 써요"]]
o.append(table(96, yy + 200, 1728, [("우리 코드", 640), ("스레드 사용", 1088)], RW, 28, 74, attrs=STAGGER(4, 120)))
W("defstream", o, "15강에서 어느 쪽인지 모르겠으면 def를 쓰라고 했는데, 오래 유지하는 응답은 예외예요. def로 만들면 화면 하나가 스레드 하나를 계속 차지해요. 스레드는 40개라서 출고 화면 40개를 열면 상품 목록을 요청한 고객도 기다려야 해요. 6초를 기다려도 응답이 없었고, 세 번 모두 같았어요. 같은 화면 40개를 async def로 받으면 상품 목록이 바로 와요. 우리 packing.py는 쉴 때는 await로 기다리고, 데이터베이스를 조회할 때만 to_thread로 스레드를 써요. 끝나지 않는 def 함수는 화면을 모두 닫아도 스레드에서 계속 실행돼서 서버를 종료하기도 어려워요. 출고 화면이 40개인 쇼핑몰은 드물지만, 고객마다 열어 두는 화면이라면 금방 40개를 넘어요. 시간은 세 번 재서 가운데 값을 적었어요.")

# =====================================================================================================================
# Part 5: a customer and a support agent talk
# =====================================================================================================================
P5 = "5. WebSocket으로 대화방 만들기"
o = [sec("ws_why")] + head(P5, "대화방에서는 양쪽이 먼저 보낼 수 있어야 해요")
MSG = [("d", "몇 시까지 해요?"), ("u", "9시까지요"), ("u", "주문하신 볼펜이 품절됐어요"), ("d", "스프링노트로 바꿀게요")]
for k, (nm, x_, c) in enumerate((("고객 화면", 96, CLI), ("서버", 830, SRV), ("상담원 화면", 1564, OR))):
    o.append(nbox(x_, 190, 260, 86, nm, c, None, None, fs=30))
    o.append(f'<div style="position:absolute;left:{x_ + 127}px;top:276px;width:6px;height:400px;background:{LINE}"></div>')
for k, (d, t_) in enumerate(MSG):
    y_ = 330 + k * 92
    c = CLI if d == "d" else OR
    if d == "d":
        o.append(arrow(236, y_, 946, y_, c, k + 1, 6, 20)); o.append(arrow(974, y_, 1684, y_, c, k + 1, 6, 20))
    else:
        o.append(arrow(1684, y_, 974, y_, c, k + 1, 6, 20)); o.append(arrow(946, y_, 236, y_, c, k + 1, 6, 20))
    o.append(label(590, y_ - 30, t_, c, k + 1, 25, False)); o.append(label(1330, y_ - 30, t_, c, k + 1, 25, False))
RW = [[m("ws://localhost:8000/chat/1", WS), "http 대신 ws로 시작해요. https 사이트에서는 wss를 써요"], ["연결 한 번으로 계속", "처음에 HTTP로 연결을 요청하고, 같은 연결에서 양쪽이 메시지를 보내요"]]
o.append(table(96, 700, 1728, [("WebSocket", 620), ("", 1108)], RW, 29, 84, attrs=STAGGER(5, 120)))
W("ws_why", o, "문의 대화방에서는 고객도 상담원도 먼저 메시지를 보내요. 볼펜이 품절됐다는 메시지는 고객이 묻기 전에 상담원이 보냈어요. SSE는 서버에서 화면으로만 보내니 화면이 보내려면 POST를 따로 요청해야 해요. WebSocket은 연결 하나에서 양쪽이 보내요. 주소는 ws로 시작하고, https로 여는 사이트에서는 wss를 써요. 브라우저가 처음에 HTTP로 연결을 요청하고 서버가 수락하면, 그 연결로 메시지를 주고받아요. SSE와 POST를 함께 써서 대화방을 만들어도 돼요. 메시지가 자주 오가면 WebSocket 쪽 코드가 더 단순해요. 이 장은 설명용 그림이에요.")

def talk_rows(raw):
    """The websockets command's screen as rows: what was typed (>), what came (<), notices. Its prompts and redraws are dropped."""
    n = 1
    while n:   # an answer is drawn above the "> " line: the screen shows it first and the prompt below it
        raw, n = re.subn(r"> \x1b7\n\x1b\[A\x1b\[L(< [^\n]*)\n\x1b8\x1b\[B", r"\1\n> ", raw)
    raw = raw.replace("> \r\x1b[K", "")
    out = []
    for l in clean(raw).split("\n"):
        l = l.strip()
        if not l or l == ">":
            continue
        if l.startswith("> "):
            out.append(("cmd2", l))
        elif l.startswith("< "):
            out.append(("ok", l))
        else:
            out.append(("dim", l))
    return out


TC["cmd2"] = "#FFFFFF"
EC = F["echo.py"]
ec = SC["echo"][0]
o = [sec("echo")] + head(P5, "연결을 수락하고, 메시지를 받아서 다시 보내는 예제")
ed = PYED(96, 190, 960, EC, 1, len(EC), 26, fname="echo.py")
o.append(ed.html())
o.append(ed.lsp(1, ed.find("socket.accept"), 1, SRV))
o.append(ed.lsp(2, ed.find("receive_text"), 1, CLI))
o.append(ed.lsp(3, ed.find("send_text"), 1, OR))
o.append(ed.lsp(4, ed.find("except WebSocketDisconnect"), 2, RED))
o.append(lspot_off(5))
t1 = T(1100, 190, 724, [("cmd", ec["cmd"])] + talk_rows(ec["out"]), 24, "다른 터미널 · shop-api", fade(5), min_fs=20)
for k, (t_, d, c) in enumerate(((m("accept()", SRV), "연결을 수락해요. 메시지는 그다음부터 오가요", SRV), (m("receive_text()", CLI), "메시지가 올 때까지 await로 기다려요", CLI), (m("send_text()", OR), "원할 때 메시지를 보내요", OR), (m("WebSocketDisconnect", RED), "상대가 연결을 끊으면 나는 오류예요", RED))):
    o.append(note_box(1100, t1.top + t1.h + 20 + k * 103, 724, t_ + "<br>" + d, c, k + 1, 27))
o.append(t1.html())
o.append(why("대화가 언제 끝날지 몰라서 while True로 계속 받고, 상대가 나가면 except로 끝내요.", 5))
W("echo", o, "연결을 수락하고, 메시지를 받고, 보내는 세 줄이 WebSocket의 기본이에요. app.get 대신 app.websocket을 쓰고 함수는 WebSocket 객체를 받아요. 이 예제는 받은 메시지 뒤에 ‘잘 들었어요’를 붙여서 다시 보내요. 오른쪽 터미널의 websockets는 메시지를 직접 입력해 보는 명령이고, fastapi[standard]를 설치할 때 함께 설치됐어요. 오른쪽을 향한 꺾쇠가 보낸 메시지, 왼쪽을 향한 꺾쇠가 받은 메시지예요. Ctrl+C를 누르면 끝나요. 상대가 나가면 receive_text가 WebSocketDisconnect 오류를 내요. 잡지 않으면 누가 나갈 때마다 서버 터미널에 긴 오류가 나와요. 한 연결의 메시지를 await로 기다리는 동안 서버는 다른 연결의 메시지를 처리해요.")

a_ = line_no(CHAT, '@router.websocket("/{customer_id}")') + 1
o = [sec("talk1")] + head(P5, "첫 메시지로 토큰을 받고, 다른 고객의 방이면 닫아요")
ed = PYED(96, 184, 1728, CHAT, a_, len(CHAT), 20, lh=1.65)
ed.fname = "chat.py"
o.append(ed.html())
i1, i2, i3, i4 = ed.find("find_user"), ed.find('if not user["isAdmin"]'), ed.find('close(1008, "내'), ed.find("except HTTPException")
o.append(ed.boxw(1, i1, "await socket.receive_text()", CLI))
o.append(tag(ed.end(i1) + 36, ed.cy(i1), "첫 메시지는 토큰이에요", lt(CLI), 1, 25))
o.append(ed.tint(2, i2, 3, OR, 0.24))
o.append(tag(ed.end(i2) + 36, ed.cy(i2), "관리자는 모든 방, 고객은 자기 방만", lt(OR), 2, 25))
o.append(ed.under(3, i4 + 1, "1008", RED))
o.append(tag(ed.end(i4 + 1) + 36, ed.cy(i4 + 1), "틀리거나 만료된 토큰", lt(RED), 3, 25))
yy = ed.top + ed.h + 22
o.append(note_box(96, yy, 830, b("토큰을 헤더로 보내지 않는 이유") + "<br>브라우저의 WebSocket에도 헤더를 적을 곳이 없어요", CLI, 1, 28))
o.append(note_box(990, yy, 834, m("1008", RED) + "<br>규칙을 어겨서 닫는다는 종료 코드예요. 이유도 함께 보내요", RED, 3, 28))
W("talk1", o, "대화방 주소는 /chat/고객번호예요. 연결을 수락한 뒤 처음 온 메시지를 토큰으로 읽어요. 브라우저의 WebSocket은 EventSource처럼 헤더를 적을 수 없어서 이 방법을 많이 써요. 토큰을 주소 뒤에 붙이면 서버 로그에 남으니 쓰지 않아요. find_user는 db.py의 connect로 잠깐 연결하고, 13강의 get_user에 토큰과 연결을 직접 넘겨요. 의존성으로 쓰던 함수도 보통 함수라서 직접 호출할 수 있어요. 토큰이 틀리면 get_user가 HTTPException을 내요. 이미 WebSocket으로 연결된 뒤라 HTTP 응답을 보낼 수 없어서, 오류를 잡아 1008로 닫아요. 종료 코드는 HTTP 상태 코드와 달라요. 1000은 정상 종료, 1008은 규칙 위반이에요. 근거는 MDN의 CloseEvent: code이고 2026년 12월 28일에 확인했어요.")

a1, z1 = fn_range(CHAT, "async def send_all")
o = [sec("talk2")] + head(P5, "방마다 연결을 모아 두고 모두에게 보내요")
e1 = PYED(96, 190, 1000, CHAT, a1, z1, 25, fname="chat.py")
o.append(e1.html())
pick_ = lambda s: next(k for k, l in enumerate(CHAT) if s in l) + 1
e2 = PYED(96, e1.top + e1.h + 20, 1000, None, 1, 4, 25, lines=[CHAT[pick_("rooms = {}") - 1], CHAT[pick_("rooms.setdefault") - 1].strip(), CHAT[pick_("people.add(") - 1].strip(), CHAT[pick_("    finally:") - 1].strip(), "    people.discard(socket)"], fname="chat.py", attrs=fade(1))
o.append(e2.html())
o.append(tag(e2.end(0) + 40, e2.cy(0), "여러 곳에 있는 줄을 모았어요", lt(GRAY), 1, 24))
o.append(e2.boxw(1, 1, "setdefault(customer_id, set())", OR))
o.append(e1.boxw(3, e1.find("except"), "RuntimeError, WebSocketDisconnect", RED))
for r_, (rn, ps) in enumerate((("1번 방", (("하늘", CLI), ("관리자", OR))), ("2번 방", (("바다", CLI),)))):
    y_ = 196 + r_ * 250
    o.append(f'<div{fade(1)} style="position:absolute;left:1150px;top:{y_}px;width:674px;height:220px;box-sizing:border-box;border:4px solid {WS};border-radius:18px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:1180px;top:{y_ + 18}px;font-family:{MONO};font-size:28px;font-weight:700;color:{WS}", f"rooms[{r_ + 1}] · {rn}", fade(1)))
    for k, (n_, c) in enumerate(ps):
        o.append(nbox(1180 + k * 300, y_ + 84, 270, 96, n_, c, None, 1, fs=30))
o.append(note_box(1150, 720, 674, "1번 방의 메시지는 1번 방에 있는 " + b("두 사람에게만", WS) + " 보내요. 보낸 사람도 받으니 자기 메시지가 화면에 떠요", WS, 2, 28))
o.append(note_box(1150, 860, 674, "나간 사람에게 보내면 오류가 나요. 그 연결만 빼고 나머지에게 계속 보내요", RED, 3, 28))
W("talk2", o, "서버는 방 번호마다 지금 들어와 있는 사람의 연결을 모아 둬요. rooms는 딕셔너리이고, 키는 고객 번호, 값은 그 방의 연결을 모은 집합이에요. setdefault는 그 번호가 없으면 빈 집합을 넣어 반환하고, 있으면 있던 집합을 반환해요. 메시지가 오면 그 방의 모두에게 보내요. 갑자기 창을 닫은 사람에게 보내면 오류가 나는데, 잡지 않으면 남은 사람도 메시지를 받지 못해요. 그래서 그 연결만 빼고 계속 보내요. 반복하는 중에 집합에서 원소를 빼면 오류가 나니 list(people)로 복사해서 반복해요. 방은 토큰을 확인한 뒤에 만들어요. 먼저 만들면 로그인하지 않은 사람이 아무 번호로나 연결해서 빈 방을 계속 늘릴 수 있어요. finally는 연결이 어떻게 끝나든 방에서 내 연결을 빼요. rooms가 서버 메모리에만 있어서 생기는 문제는 7파트에서 다뤄요.")

tg, ts = SC["talk"]
o = [sec("talk")] + head(P5, "고객과 상담원이 같은 방에서 메시지를 주고받아요")
def cap_tok(rows):
    return [(k, l) for k, l in rows]
t1 = T(96, 196, 844, [("cmd", tg["cmd"])] + cap_tok(talk_rows(tg["out"])), 25, "고객 하늘", min_fs=22)
t2 = T(980, 196, 844, [("cmd", ts["cmd"])] + cap_tok(talk_rows(ts["out"])), 25, "상담원 · 관리자 계정", fade(1), min_fs=22)
o.append(t1.html()); o.append(t2.html())
o.append(t1.box(1, t1.find("고객_토큰"), "고객_토큰", CLI))
o.append(t2.box(1, t2.find("관리자_토큰"), "관리자_토큰", OR))
yy = max(t1.top + t1.h, t2.top + t2.h) + 40
o.append(note_box(96, yy, 844, "첫 줄에 입력한 값은 " + b("토큰", CLI) + "이에요. 13강처럼 로그인해서 받은 값을 붙여 넣어요. 화면에는 짧은 이름으로 바꿔 적었어요", CLI, 1, 28))
o.append(note_box(980, yy, 844, "메시지는 JSON으로 와요. " + m("name", WS) + "은 서버가 토큰을 확인하고 users 테이블에서 찾은 값이에요. 화면이 보낸 이름은 쓰지 않아요", WS, 2, 28))
o.append(caption(yy + 190, "브라우저에서는 창 두 개로 " + m("localhost:8000/chat", CLI) + "을 열면 같은 대화를 해 볼 수 있어요", 3, size=32))
W("talk", o, "터미널 두 개로 대화방을 시험했어요. 하나는 고객 하늘이고, 하나는 관리자 계정으로 로그인한 상담원이에요. 둘 다 하늘의 방 번호로 연결하고 첫 메시지로 토큰을 보냈어요. 그다음부터는 한쪽이 보낸 메시지가 양쪽에 나오고, 내가 보낸 메시지도 나에게 다시 와요. 화면이 보낸 이름을 그대로 쓰면 다른 사람의 이름으로 메시지를 보낼 수 있어서, 이름은 서버가 토큰을 보고 찾아요. 다만 가입할 때 이름을 마음대로 정할 수 있으니, 이름만으로 관리자인지 판단하면 안 돼요. 실제 토큰은 긴 문자열이고 여기서는 고객_토큰, 관리자_토큰으로 바꿔 적었어요.")

co, cw = SC["closed_other"][0], SC["closed_wrong"][0]
o = [sec("closed")] + head(P5, "다른 고객의 방과 틀린 토큰은 이유를 보내고 닫아요")
t1 = T(96, 196, 1728, [("cmd", co["cmd"])] + talk_rows(co["out"]), 27, "고객 하늘이 옆 번호의 방에 연결했을 때")
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", cw["cmd"])] + talk_rows(cw["out"]), 27, "토큰이 틀렸을 때", fade(1))
o.append(t1.html()); o.append(t2.html())
for t_, od in ((t1, 1), (t2, 1)):
    i_ = t_.find("1008")
    o.append(t_.box(od, i_, "1008", RED))
yy = t2.top + t2.h + 40
o.append(note_box(96, yy, 844, b("수락한 뒤에 닫아요") + "<br>토큰을 받기 전에는 누구인지 알 수 없어요. 그래서 먼저 수락하고, 확인에 실패하면 닫아요", RED, 2, 29))
o.append(note_box(980, yy, 844, b("화면에서는") + "<br>" + m("socket.onclose", CLI) + "가 이유를 받아요. chat.html은 “" + SC_["other"] + "”를 그대로 보여 줘요", CLI, 2, 29))
o.append(caption(yy + 200, "확인을 빠뜨리면 주소의 번호만 바꿔서 다른 고객의 상담을 볼 수 있어요", 3, RED, 34))
W("closed", o, "방 번호는 1씩 늘어나는 숫자라서 누구나 옆 번호를 입력해 볼 수 있어요. 그래서 토큰의 주인과 방 번호가 같은지 확인하고, 다르면 1008과 이유를 보내고 닫아요. 틀린 토큰의 문구는 13강의 get_user가 보내던 것과 같아요. HTTP 요청이었다면 403이나 401로 응답했겠지만, 이미 연결된 뒤에는 상태 코드를 보낼 수 없어서 종료 코드를 써요. 이유는 123바이트까지만 적을 수 있어요. 한글로는 40자쯤이니 짧게 써요.")

i_ = next(k for k, l in enumerate(CH_) if "socket.onmessage" in l)
OM = [l[4:] for l in CH_[i_:i_ + 6]]
o = [sec("chat_screen")] + head(P5, "받은 메시지는 textContent로 넣어 글자로만 보여 줘요")
ed = PYED(96, 190, 1000, None, i_ + 1, i_ + 6, 27, lines=OM, fname="chat.html", lang="JS")
o.append(ed.html())
o.append(ed.boxw(1, ed.find("textContent"), "textContent", SRV))
o.append(drawn(1140, 190, 684, 340, "localhost:8000/chat", "문의 대화방", "1번 방에 들어왔어요", SC_["customer"], 1, None, 27))
o.append(p(f"position:absolute;left:1140px;top:540px;width:684px;font-size:22px;line-height:1.4;color:{GRAY};word-break:keep-all", DRAWN))
yy = 640
o.append(table(96, yy, 1728, [("상담원이 <b>9시</b>까지요 라고 보내면", 700), ("화면에 보이는 것", 560), ("스크립트가 든 글을 보내면", 468)],
               [[m("item.textContent = …", SRV), e(SC_["customer"][1].split(": ")[1]) + " (글자 그대로)", b("글자로만 보여요", SRV)], [m("item.innerHTML = …", RED), "<b>9시</b>까지요 (굵은 글씨로 바뀜)", b("코드가 실행될 수 있어요", RED)]], 28, 84, attrs=STAGGER(2, 130)))
o.append(caption(900, "다른 사람이 보낸 글은 HTML로 해석하지 않도록 글자로 넣어요", 3, size=35))
W("chat_screen", o, "대화방에는 다른 사람이 보낸 글이 표시돼요. textContent로 넣으면 꺾쇠가 든 글도 글자로만 보여요. innerHTML은 넣은 글을 HTML로 해석해요. 누군가 태그를 보내면 내 화면의 일부가 되고, 그 안의 코드가 실행돼 토큰을 빼내 갈 수도 있어요. 이런 공격을 XSS라고 해요. 오른쪽 화면은 chat.html을 jsdom으로 서버에 연결해 실행하고 읽은 글자로 그렸어요. 꺾쇠가 그대로 남았고 굵은 글씨 태그는 하나도 생기지 않았어요. 표의 아래 줄은 innerHTML이 하는 일을 설명한 것이고, 실행한 결과가 아니에요.")

# =====================================================================================================================
# Part 6: errors
# =====================================================================================================================
P6 = "6. 자주 나는 오류"
def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "해결: " + text, rise(order))


KI = F["k/inside"]
ei, eo = SC["e_inside"][0], SC["e_outside"][0]
a_ = line_no(KI, "async def watch_orders(")
o = [sec("e_200")] + head(P6, "yield가 있는 함수 안에서 낸 401은 200으로 응답돼요")
ed = PYED(96, 190, 1100, KI, a_, a_ + 6, 25)
o.append(ed.html())
i_ = ed.find("raise HTTPException")
o.append(ed.boxw(1, i_, "raise HTTPException", RED))
def hd(r):
    ls = [x for x in kinds(clean(r["out"])) if x[0] != "hdr" and x[1].strip()]
    return [("cmd", r["cmd"])] + ls
t1 = T(96, ed.top + ed.h + 22, 1100, hd(ei), 27, "다른 터미널 · 토큰 없이", fade(1))
o.append(t1.html())
o.append(t1.box(1, 1, "200 OK", RED))
t2 = T(96, t1.top + t1.h + 22, 1100, hd(eo), 27, "Depends(get_admin)으로 되돌린 뒤", fade(3))
o.append(t2.html())
o.append(t2.box(3, 1, "401 Unauthorized", SRV))
sv = [l for l in ei["server"] if "HTTPException" in l or "401" in l]
o.append(note_box(1250, 200, 574, b("200으로 응답한 이유") + "<br>yield가 있는 함수는 응답을 시작한 뒤에 실행돼요. 상태 코드 200을 이미 보냈어요", RED, 2, 28))
o.append(note_box(1250, 420, 574, b("화면에 보이는 것") + "<br>화면은 성공으로 알고 기다려요. 오류는 서버 터미널에만 나와요", RED, 2, 28))
o.append(note_box(1250, 610, 574, b("의존성은 먼저 실행돼요") + "<br>get_admin은 응답을 시작하기 전에 확인해서 401과 403을 보내요", SRV, 3, 28))
o.append(fix(max(t2.top + t2.h + 24, 880), "로그인과 권한, 요청한 번호가 있는지는 " + m("Depends", SRV) + "에서 확인해요", 4))
W("e_200", o, "yield가 있는 함수 안에서 HTTPException을 내면 클라이언트는 401 대신 200을 받아요. 이 함수는 응답을 시작한 뒤에 첫 줄부터 실행되는데, 상태 코드 200은 이미 보냈으니 바꿀 수 없어요. 본문은 비어 있고, 아래의 curl 메시지는 응답이 정상으로 끝나지 않고 끊겼다는 뜻이에요. 화면은 연결에 성공한 줄 알고 계속 다시 연결하고, 오류는 서버 터미널에만 길게 나와요. 의존성은 응답을 시작하기 전에 실행되니 401, 403, 404를 제대로 보내요. 토큰과 권한, 요청한 번호가 있는지는 Depends로 연결한 함수에서 확인해요. 우리 코드에서는 dependencies=[Depends(get_admin)]이 그 역할을 해요.")

ep = SC["e_path"][0]
o = [sec("e_path")] + head(P6, "없는 WebSocket 주소에는 404 대신 403이 와요")
t1 = T(96, 200, 1728, [("cmd", ep["cmd"])] + talk_rows(ep["out"]), 25, "다른 터미널 · 주소의 chat 뒤에 s가 하나 더 있어요")
o.append(t1.html())
o.append(t1.under(1, 0, "chats", RED))
o.append(t1.box(1, t1.find("403"), "403", RED))
t2 = S_(96, t1.top + t1.h + 28, 1728, ep["server"], 25, attrs=fade(2))
o.append(t2.html())
yy = t2.top + t2.h + 44
o.append(note_box(96, yy, 844, b("권한 때문에 난 403이 아니에요", RED) + "<br>주소에 맞는 경로 함수가 없으면 서버가 연결 요청을 거절하고 403을 보내요", RED, 3, 30))
o.append(note_box(980, yy, 844, b("토큰이 틀렸을 때와 달라요") + "<br>토큰이 틀리면 연결된 뒤에 1008과 이유가 와요. 이유 없는 403이면 주소부터 봐요", OR, 3, 30))
o.append(fix(yy + 220, "주소가 " + m('@router.websocket("/{customer_id}")', SRV) + "와 앞의 " + m("/chat", SRV) + "에 맞는지 확인해요", 4))
W("e_path", o, "주소를 한 글자 틀리면 404가 나올 것 같지만 403이 와요. 맞는 WebSocket 주소가 없으면 서버가 연결을 수락하지 않고, 이 거절이 403으로 보여요. 그래서 토큰이나 권한부터 확인하느라 시간을 쓰기 쉬워요. 우리 코드는 연결을 수락한 다음 토큰을 확인하니, 권한 문제라면 1008과 이유가 와요. 이유 없이 403이 왔다면 주소가 틀렸거나 GET으로만 만든 주소에 ws로 연결한 거예요. 브라우저의 콘솔에는 연결 실패만 나오니, 상태 코드는 개발자 도구의 Network 탭에서 확인해요.")

KP = F["k/plain"]
pn = SC["e_plain"][0]
o = [sec("e_plain")] + head(P6, "response_class를 빼면 data: 없이 JSON만 와요")
k_ = line_no(KP, "@router.get(")
ed = PYED(96, 190, 1728, KP, k_ + 1, k_ + 4, 28)
o.append(ed.html())
o.append(tag(ed.end(1) + 40, ed.cy(1), "response_class가 없어요", lt(RED), 1, 27))
t1 = T(96, ed.top + ed.h + 24, 1728, [("cmd", pn["cmd"])] + [x for x in no_headers(kinds(clean(pn["out"])), ("content-type",)) if x[1].strip()], 27, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
i_ = t1.find("content-type")
o.append(t1.box(2, i_, t1.lines[i_][1].split(": ")[1], RED))
yy = t1.top + t1.h + 32
o.append(note_box(96, yy + 14, 1728, "오류가 나지 않고 주문도 와요. 그런데 화면은 " + m("data:", SSE) + "로 시작하는 줄만 읽어서 " + b("아무것도 표시하지 않아요.", RED), RED, 3, 31))
o.append(fix(yy + 120, "데코레이터에 " + m("response_class=EventSourceResponse", SRV) + "를 적어요", 4))
W("e_plain", o, "response_class를 빠뜨려도 오류는 나지 않아요. FastAPI는 경로 함수에 yield가 있으면 값마다 JSON 한 줄을 보내요. content-type은 text/event-stream 대신 application/jsonl이에요. 우리 화면은 data:로 시작하는 줄만 찾으니, 주문이 와도 화면은 비어 있어요. 이때는 curl -i -N으로 content-type부터 확인해요. 터미널에 나온 한 줄에는 ServerSentEvent의 속성이 모두 JSON으로 적혀 있고, 주문은 그중 data에 들어 있어요.")

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
P7 = "7. 실제 상황"
o = [sec("choose")] + head(P7, "보통 요청, SSE, WebSocket을 고르는 순서")
QS = [("1", "몇 분 늦게 떠도 괜찮나요?", "보통 요청", "상품 목록, 어제 매출. 필요하면 1분마다 다시 요청하기", RC),
      ("2", "서버만 보내면 되나요?", "SSE", "출고 화면의 새 주문, 배송 위치, 조금씩 나오는 AI 답변", SSE),
      ("3", "양쪽이 자주 보내나요?", "WebSocket", "문의 대화방, 여러 사람이 함께 고치는 문서, 게임", WS)]
for k, (n_, q, a, ex, c) in enumerate(QS):
    yy = 200 + k * 180
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:158px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c};display:flex;flex-direction:row;align-items:center;padding:0 36px;gap:28px">'
             + p(f"width:56px;flex:none;font-size:52px;font-weight:900;color:{c}", n_) + p(f"width:620px;flex:none;font-size:35px;font-weight:700;color:{INK};word-break:keep-all", q)
             + f'<div style="flex:1;display:flex;flex-direction:column;gap:6px">' + p(f"font-size:38px;font-weight:900;color:{c}", a) + p(f"font-size:27px;color:{SUB}", ex) + '</div></div>')
o.append(note_box(96, 770, 1728, "SSE는 HTTP 응답이라 로그인 확인, 테스트, 서버 로그를 그대로 써요. WebSocket은 토큰 확인과 재연결을 직접 만들어야 해요.", RC, 4, 31))
o.append(caption(880, "화면이 가끔만 보낸다면 받기는 SSE, 보내기는 보통 요청으로 해요. 출고 화면의 완료 버튼은 PATCH를 보내요", 5, size=32))
W("choose", o, "실시간 기능이라고 하면 WebSocket부터 찾기 쉬운데, 위에서부터 확인하면 앞의 두 방법으로 되는 경우가 많아요. 늦어도 되는 화면은 보통 요청이면 충분하고, 서버만 보내면 되는 화면은 SSE로 만들어요. AI 답변이 조금씩 나오는 화면도 이 방식을 많이 써요. SSE는 HTTP 응답이라서 지금까지 만든 의존성, 상태 코드, 테스트를 그대로 써요. WebSocket은 토큰 확인, 끊겼을 때의 재연결, 놓친 메시지 다시 받기를 직접 만들어야 해요. 나눠 드린 chat.html도 끊기면 새로고침하라고 안내할 뿐 다시 연결하지 않아요.")

TKT, TC_, CF = F["s206/test_packing.py"], F["s206/test_chat.py"], F["s206/conftest.py"]
o = [sec("tests")] + head(P7, "SSE 테스트에서는 1초만 받고 본문을 확인해요")
a1 = next(k for k, l in enumerate(CF) if "monkeypatch.setattr" in l) + 1
e1 = PYED(96, 184, 1144, CF, a1, a1 + 4, 20, fname="conftest.py")
a2, z2 = fn_range(TKT, "def test_done_order")
e2 = PYED(96, e1.top + e1.h + 16, 1144, TKT, a2, z2, 20, fname="test_packing.py")
o.append(e1.html()); o.append(e2.html())
o.append(e1.under(1, 0, "nullcontext(conn)", CONN))
o.append(e1.boxw(2, 2, '"SECONDS", 1', SRV))
o.append(e2.under(3, e2.find('client.get("/packing/orders"'), "client.get", SSE))
o.append(note_box(1270, 194, 554, m("monkeypatch", PUR) + "<br>테스트하는 동안만 값을 바꾸고, 끝나면 되돌려요. pytest에 들어 있어요", PUR, 1, 27))
o.append(note_box(1270, 372, 554, m("nullcontext(conn)", CONN) + "<br>with가 끝나도 연결을 닫지 않아요. 테스트용 연결 하나를 함께 써요", CONN, 1, 27))
o.append(note_box(1270, 550, 554, m("SECONDS", SRV) + "를 1로<br>10초를 기다리지 않고 1초 만에 응답이 끝나요", SRV, 2, 27))
o.append(note_box(1270, 690, 554, "완료한 주문은 빠지고, 남은 주문 하나만 와요", SSE, 3, 27))
o.append(caption(e2.top + e2.h + 30, "10초마다 응답을 끝내게 바꿔서 테스트도 끝나요. while True였다면 client.get이 계속 기다려요", 4, size=30))
W("tests", o, "응답이 10초마다 끝나게 바꾼 덕분에 테스트가 쉬워졌어요. SSE는 HTTP 응답이라 TestClient의 get으로 받고, 응답이 끝난 뒤 본문에서 data: 줄만 읽어요. 줄을 골라내는 함수는 파일 위쪽의 read_events예요. packing.py와 chat.py는 get_conn 대신 connect를 직접 호출해서 12강의 dependency_overrides로는 바꿀 수 없어요. 그래서 monkeypatch로 connect를 다른 함수로 바꿔요. nullcontext는 with와 함께 쓰지만 끝날 때 아무 일도 하지 않아서, 테스트용 연결이 닫히지 않아요. TestClient는 with로 열어요. 다음 장의 대화방 테스트에서 두 연결이 같은 이벤트 루프를 써야 하기 때문이에요. with를 빼면 테스트가 가끔 멈춰요. 출고 화면 테스트는 네 개예요. 완료한 주문이 빠지는지, 마지막 번호 뒤부터 받는지, 고객의 요청을 막는지, 정하지 않은 상태를 거절하는지 확인해요.")

a1, z1 = fn_range(TC_, "def test_strangers")
o = [sec("tests2")] + head(P7, "대화방은 websocket_connect로 테스트해요")
a0, z0 = fn_range(TC_, "def test_customer_and_admin")
e1 = PYED(96, 184, 1220, TC_, a0, z0, 20, fname="test_chat.py")
e2 = PYED(96, e1.top + e1.h + 14, 1220, TC_, a1, z1, 20, fname="test_chat.py", min_fs=17)
o.append(e1.html()); o.append(e2.html())
o.append(e1.under(1, 2, "client.websocket_connect", WS))
o.append(e2.under(2, e2.find("pytest.raises"), "pytest.raises(WebSocketDisconnect)", RED))
o.append(note_box(1340, 194, 484, b("두 사람이 같은 방에") + "<br>상담원과 고객이 보낸 메시지가 그 방에 도착하는지 확인해요", WS, 1, 27))
o.append(note_box(1340, e2.top + 6, 484, b("닫은 이유까지") + "<br>1008과 이유가 맞는지 확인해요", RED, 2, 27))
al = tlines("t_all")
t1 = T(96, e2.top + e2.h + 12, 1728, [("cmd", "uv run pytest")] + trows([al[-1].strip("= ")]), 26, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "15강의 29개에 7개를 더했어요", lt(SRV), 3, 26))
W("tests2", o, "TestClient로 WebSocket도 테스트해요. websocket_connect로 연결하고, send_text로 보내고, receive_json으로 받아요. 첫 테스트는 고객과 상담원이 한 방에서 메시지를 주고받는지 확인해요. 상담원이 먼저 보내고 자기 메시지를 받은 다음에 고객이 보내요. 그래야 두 사람이 모두 방에 들어온 상태에서 고객의 메시지를 확인해요. 둘째 테스트는 다른 고객의 방과 틀린 토큰이에요. 연결이 닫히면 receive_text가 WebSocketDisconnect를 내고, 그 안에 종료 코드와 이유가 들어 있어요. 15강까지의 테스트 29개를 더하면 모두 36개예요.")

mt = tlines("t_mut")
KN = F["k/no_status"]
o = [sec("mutate")] + head(P7, "‘접수’ 조건을 지우면 완료한 주문이 다시 나와요")
a_, z_ = fn_range(KN, "def find_new_orders")
ed = PYED(96, 190, 1728, KN, a_, a_ + 1, 28)
o.append(ed.html())
o.append(tag(ed.end(1) + 40, ed.cy(1), "AND status = '접수'를 지웠어요", lt(RED), 1, 27))
fl = [l for l in mt if l.startswith(("FAILED", "E  "))]
fl = [l if tw(l, 25) < 1650 else l[:104] + "…" for l in fl if "Use -v" not in l][:4]
t1 = T(96, ed.top + ed.h + 28, 1728, [("cmd", "uv run pytest"), ("dim", "(화면 일부는 줄였어요)")] + trows(fl + [mt[-1].strip("= ")]), 25, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(t1.mark(3, t1.find("FAILED"), "test_done_order_leaves_packing", RED))
yy = t1.top + t1.h + 32
o.append(note_box(96, yy, 844, b("출고 화면에서는") + "<br>새로 열 때마다 완료한 주문이 모두 나와요. 같은 상품을 두 번 보낼 수 있어요", RED, 3, 30))
o.append(note_box(980, yy, 844, b("직접 눌러 보면 놓치기 쉬워요") + "<br>열어 둔 화면에서는 완료를 누르면 줄이 사라져요. 새로고침해야 문제가 보여요", OR, 3, 30))
o.append(caption(yy + 172, "확인한 뒤 되돌리고 " + m("36 passed", SRV) + "가 나오는지 다시 확인해요", 4, size=32))
W("mutate", o, "테스트가 실수를 잡는지 보려고 조건 하나를 지웠어요. 접수된 주문만 찾는 조건이 없으면 완료한 주문도 보내서 test_done_order_leaves_packing이 실패해요. 이미 열어 둔 화면에서는 완료를 누르면 줄이 사라지고 다시 연결해도 마지막 번호 뒤만 받으니, 직접 눌러 보면 문제가 없어 보여요. 화면을 새로고침해야 완료한 주문이 다시 나와요. chat.py에서 다른 고객의 방을 막는 세 줄을 지우면 결과가 달라요. 연결이 닫히기를 기다리는 테스트라서 실패하지 않고 멈추는데, 20초를 기다려도 끝나지 않았어요. 테스트가 멈추면 Ctrl+C로 종료하고, 닫아야 할 연결을 닫지 않은 곳을 찾아요.")
assert FACTS["no_check_hangs"]

o = [sec("left")] + head(P7, "대화방에 아직 남은 문제")
LF = [["서버를 다시 시작하면", "대화방이 비고, 주고받은 메시지도 사라져요", "메시지를 저장할 테이블을 만들어요"],
      ["서버를 두 대 실행하면", "고객과 상담원이 다른 서버에 연결되면 메시지가 오가지 않아요", "17강의 Redis로 서버끼리 메시지를 전달해요"],
      ["대화 중에 토큰이 만료되면", "이미 연결된 대화방에서는 계속 보낼 수 있어요", "일정 시간마다 닫고 다시 들어오게 해요"],
      ["연결하고 토큰을 안 보내면", "그 연결이 계속 남아 있어요", "10초가 지나면 닫아요(해 보기)"],
      ["출고 탭을 여러 개 열면", "브라우저가 한 사이트에 6개쯤만 연결해서 다른 요청이 기다려요", "안 쓰는 탭을 닫고, 배포할 때 HTTP/2를 써요"]]
o.append(table(96, 200, 1728, [("상황", 420), ("지금 코드에서는", 740), ("해결 방법", 568)], [[e(c) for c in r] for r in LF], 29, 100, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(5)}))
o.append(note_box(96, 830, 1728, m("rooms", WS) + "는 서버 한 대의 메모리에만 있어요. " + b("서버를 여러 대로 늘리려면", RED) + " 서버끼리 메시지를 전달하는 방법부터 만들어야 해요.", RED, 2, 32))
W("left", o, "대화방은 서버를 한 대만 실행할 때 제대로 동작해요. rooms는 서버의 메모리에 있어서 서버를 다시 시작하면 비어요. 화면에는 연결이 끊겼다고 나오지만 지난 메시지는 다시 볼 수 없으니, 남기려면 messages 같은 테이블에 저장해요. 서버를 두 대 실행하면 고객은 첫째 서버에, 상담원은 둘째 서버에 연결될 수 있어요. 그러면 방 번호가 같아도 메시지가 전달되지 않아요. 서버끼리 메시지를 전달하는 방법은 17강에서 배워요. 토큰은 대화방에 들어올 때 한 번만 확인해요. 출고 화면은 10초마다 다시 연결하면서 만료된 토큰을 거절하지만, 대화방은 연결된 동안 계속 메시지를 보낼 수 있어요. 토큰을 보내지 않는 연결은 asyncio.timeout으로 닫을 수 있고, 정리의 해 보기에 넣었어요. 탭 수 제한은 브라우저의 HTTP/1.1 연결 수 때문이에요. SSE를 쓰는 탭 하나가 연결 하나를 계속 차지해요. MDN의 Using server-sent events 문서에 있고 2026년 12월 28일에 확인했어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "증상별 원인과 해결")
TRB = [("화면이 비어 있고 오류도 없어요", "response_class가 빠졌어요", "curl -i -N으로 content-type 확인"),
       ("저장해도 서버가 다시 시작되지 않아요", "열린 연결이 끝나기를 기다려요", "10초 기다리거나 Ctrl+C로 종료하고 다시 실행"),
       ("too many clients already", "화면이 연결을 계속 쓰고 있어요", 'Depends(get_conn, scope="function")'),
       ("토큰이 없는데 200이 와요", "yield 함수 안에서 확인했어요", "Depends(get_admin)으로 옮기기"),
       ("화면을 많이 열면 다른 요청도 멈춰요", "보내는 함수가 def예요", "async def와 await asyncio.sleep으로 변경"),
       ("ws 주소에서 403이 와요", "맞는 WebSocket 주소가 없어요", "/chat/번호인지 확인"),
       ("1008로 닫혀요", "토큰이 틀렸거나 다른 고객의 방이에요", "함께 온 이유 확인")]
o.append(table(96, 196, 1728, [("증상", 560), ("원인", 520), ("해결", 648)], [[e(c) for c in r] for r in TRB], 27, 92, colors={(r, 0): RED for r in range(len(TRB))}))
W("trouble", o, "오늘 나온 문제를 한 표에 모았어요. 화면이 비어 있을 때는 오류 메시지가 없으니 curl로 먼저 확인해요. curl에 data: 줄이 나오면 화면 코드를, 나오지 않으면 서버 코드를 봐요. 화면을 많이 열었을 때 멈추는 문제도 오류 메시지가 없어요. too many clients는 서버 터미널에 나오니, 연결을 오래 쓰는 주소가 어디인지 찾아요. 403과 1008은 거절한 시점이 달라요. 403은 연결하기 전에, 1008은 연결한 뒤 서버가 이유를 보내고 닫은 거예요.")

o = [sec("recap")] + head(PW_, "받기만 하면 SSE, 서로 보내면 WebSocket을 써요")
RCP = [("새 주문 표시하기", "SSE", "EventSourceResponse + yield", "1~2초 안에 화면에 떠요"), ("끊긴 뒤 이어서 받기", "SSE", "id, Last-Event-ID", "마지막 번호 뒤의 주문부터 와요"),
       ("주문 완료하기", "보통 요청", "PATCH + Literal", "정해 둔 상태만 받아요"), ("문의 대화방", "WebSocket", "accept, 토큰 확인, 1008", "자기 방에서만 대화해요")]
o.append(table(96, 196, 1728, [("하는 일", 380), ("방법", 260), ("사용하는 도구", 560), ("결과", 528)], [[e(c) for c in r] for r in RCP], 29, 84, attrs=STAGGER(1, 100), colors={(0, 1): SSE, (1, 1): SSE, (2, 1): OR, (3, 1): WS}, mono_cols=(2,)))
o.append(note_box(96, 640, 1728, "오래 유지하는 연결에서는 " + b("DB 연결을 빨리 닫고", RED) + ", " + b("await로 기다리고", OR) + ", " + b("10초마다 다시 연결해요", SRV) + ".", RC, 2, 34))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:750px;width:1728px;height:190px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "대화방에 연결하고 10초 안에 토큰을 보내지 않으면 1008로 닫아 보세요. async with asyncio.timeout(10): 안에서 첫 메시지를 기다리고, except로 TimeoutError를 잡아요.") + '</div>')
W("recap", o, "출고 화면처럼 받기만 하면 SSE, 대화방처럼 서로 보내면 WebSocket을 써요. 화면을 오래 열어 두니 짧은 요청에서는 드러나지 않던 문제가 생겼어요. 그래서 데이터베이스 연결은 응답을 보내기 전에 닫고, 쉬는 동안은 await로 기다리고, 10초마다 응답을 끝낸 뒤 다시 연결했어요. 해 보기에서는 토큰을 보내지 않는 연결을 닫아요. asyncio.timeout은 정한 시간이 지나면 TimeoutError를 내요. 17강에서는 자주 읽는 상품을 Redis에 저장하고, 서버가 두 대일 때도 대화방의 메시지가 전달되게 해요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "새로고침해야 보이는 주문", "still", "flow"), ("PaperPlane", SSE, "SSE로 새 주문 보내기", "tiny", "connect"),
         ("Globe", CLI, "출고 화면 연결하기", "eventsource", "resume"), ("Clock", OR, "오래 열린 연결 관리하기", "held", "defstream"),
         ("Chat", WS, "WebSocket으로 대화방 만들기", "ws_why", "chat_screen"), ("Code", RED, "자주 나는 오류", "e_200", "e_plain"),
         ("Lightbulb", TEAL, "실제 상황", "choose", "left")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    rng_ = f"{page[a_]}–{page[b_]}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:124px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng_}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽에는 증상별 해결 방법과 정리가 있어요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 새로고침해야 새 주문이 보이는 출고 화면을 확인해요. 2파트와 3파트에서 서버가 새 주문을 보내고 화면이 받게 만들어요. 4파트에서는 화면을 오래 열어 두었을 때 데이터베이스 연결, 서버 재시작, 스레드에 생기는 문제를 재고 고쳐요. 5파트에서는 고객과 상담원의 대화방을 만들고, 6파트에서는 자주 나는 오류를 봐요. 7파트에서는 어떤 방법을 쓸지 고르고 테스트해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T06:00:00Z"}, "lists": "js", "title": "실시간으로 주고받기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
