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
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + text, rise(order))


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
P4 = "4. 화면이 열려 있는 동안 생기는 일"
o = [sec("held")] + head(P4, "화면 20개를 열어 두니 데이터베이스 연결 20개가 묶여요")
t1 = psql_t(96, 190, 1728, "held", 0, 26, "다른 터미널 · 화면 20개를 열어 둔 동안")
o.append(t1.html())
i_ = t1.find("idle in transaction")
o.append(t1.box(1, i_, "idle in transaction", RED))
o.append(tag(t1.xs(i_, t1.lines[i_][1]) + 50, t1.y(i_), "열어 두고 아무 일도 안 하는 연결", lt(RED), 1, 27))
yy = t1.top + t1.h + 44
L = Line(96, yy, 1690, 10, 3, labw=400, rowh=88)
o.append(L.name(0, "토큰 확인", PUR, fade(2), sub="get_admin"))
o.append(L.bar(0, 0, 0.35, PUR, "", 2))
o.append(L.end(0, 0.35, "처음 한 번", PUR, 2, 26))
o.append(L.name(1, "빌린 연결", RED, fade(2), sub="Depends(get_conn)"))
o.append(L.bar(1, 0, 10, RED, "화면을 닫을 때까지 돌려주지 않아요", 2, delay=300))
o.append(L.name(2, "답 보내기", SSE, fade(2), sub="GET /packing/orders"))
o.append(L.bar(2, 0.1, 10, SSE, "새 주문을 기다리는 중", 2))
dead = "{}~{}".format(min(FACTS["held100_dead"]), max(FACTS["held100_dead"]))
o.append(note_box(96, yy + 290, 830, b("왜 안 돌려주나요?") + "<br>yield로 만든 의존성은 답을 다 보낸 뒤에 정리해요. 이번 답은 끝나지 않아요", RED, 3, 29))
o.append(note_box(990, yy + 290, 834, b("화면 100개를 세 번 열어 봤더니") + f"<br>연결은 100개까지라, 화면 {dead}개가 " + m("too many clients", RED) + " 오류로 끊겼어요", RED, 3, 29))
o.append(caption(yy + 452, "출고 코드는 연결을 바로 닫았는데, " + b("로그인 확인", PUR) + "이 쓴 연결이 남았어요", 4, size=33))
W("held", o, "출고 화면을 20개 열어 두면 데이터베이스 연결 20개가 아무 일도 안 하면서 묶여 있어요. pg_stat_activity는 PostgreSQL이 지금의 연결을 보여 주는 표예요. idle in transaction은 연결을 열고 일을 시작해 놓은 채 쉬고 있다는 뜻이에요. 우리 packing.py는 connect로 찾고 바로 닫았어요. 묶인 연결은 관리자인지 확인하려고 get_user가 빌린 것이에요. 8강에서 배운 yield 의존성은 답을 다 보낸 다음에 뒷정리를 해요. 보통 요청은 답이 금방 끝나서 티가 안 났어요. PostgreSQL은 기본으로 연결을 100개까지 받아요. 그래서 화면이 늘면 출고 화면끼리 자리를 다퉈요. 이 표를 치는 순간 새 주문을 찾던 연결이 있으면 한두 줄이 더 보여요. 가로 막대는 설명용이고 길이는 잰 값이 아니에요." + REALN)

o = [sec("scope")] + head(P4, "scope=\"function\"이면 답을 보내기 전에 연결을 돌려줘요")
def tokline(tid, words, attrs=""):
    return (f'<div id="{tid}"{attrs} style="position:absolute;left:96px;top:196px;width:1728px;height:120px;border-radius:16px;background:{ED_BG};display:flex;align-items:center;padding-left:44px;box-sizing:border-box">'
            + p(f"font-family:{MONO};font-size:42px;font-weight:700;white-space:pre", "".join(tok(k, e(t).replace(" ", "&#160;"), f"color:{c}") for k, t, c in words)) + '</div>')
WD = [("a", "conn=", SY["var"]), ("d", "Depends", SY["cls"]), ("p", "(", SY["punc"]), ("g", "get_conn", SY["var"]), ("s", ', scope="function"', LT[GR]), ("z", ")", SY["punc"])]
o.append(tokline("mo1", WD[:4] + WD[5:], MORPH_FROM()))
o.append(tokline("mo2", WD, MORPH(1, "mo1")))
for k, (t_, sb, c, wd, od) in enumerate((("적지 않으면", "답을 다 보낸 뒤에 돌려줘요", RED, 10, 2), ('scope="function"', "함수가 끝나면, 답을 보내기 전에 돌려줘요", SRV, 0.5, 2))):
    yy = 352 + k * 128
    L = Line(96, yy, 1690, 10, 1, labw=400, rowh=100)
    o.append(L.name(0, t_ if k == 0 else m(t_, c), c, fade(od), sub="빌린 연결"))
    o.append(L.bar(0, 0, wd, c, sb if k == 0 else "", od))
    if k:
        o.append(L.end(0, wd, sb, c, od, 28))
assert FACTS["freed100_dead"] == [0, 0, 0]
fr = clean(SC["freed"][0]["out"])
n20 = sum(int(x) for x in re.findall(r"^\s*idle in transaction\s*\|\s*(\d+)", fr, re.M))
t1 = psql_t(96, 626, 1000, "freed", 0, 24, "다른 터미널 · 다시 화면 20개", fade(3))
o.append(t1.html())
o.append(big(1160, 640, 300, "20", "개", "묶인 연결, 바꾸기 전", RED, 3))
o.append(big(1500, 640, 324, str(n20), "개", "바꾼 뒤", SRV, 3))
o.append(note_box(1160, 830, 664, "auth.py, products.py, orders.py에 있는 " + m("Depends(get_conn)", PUR) + "을 모두 바꿔요. 편집기의 모두 바꾸기를 써요", PUR, 4, 27))
o.append(why("화면이 몇 시간 열려 있어도, 로그인 확인에 쓴 연결은 답을 보내기 전에 돌아가요.", 5))
W("scope", o, "Depends에 scope를 적으면 뒷정리를 언제 할지 고를 수 있어요. 적지 않으면 답을 다 보낸 뒤이고, function이면 주소의 함수가 끝난 뒤 답을 보내기 전이에요. 출고처럼 yield로 보내는 함수는 첫 값을 보내기 전에 연결이 돌아가요. 그래서 묶인 연결이 사라졌어요. 확인하려고 화면 100개도 세 번 열어 봤고 끊긴 화면은 없었어요. 주문을 읽는 get_conn, 상품을 읽는 get_conn, 토큰을 확인하는 get_conn에 모두 붙여요. 한 요청 안에서 두 가지가 섞이면 연결을 두 개 빌리게 되니 모두 같게 적는 편이 좋아요. scope는 FastAPI 0.121부터 있어요. 근거는 FastAPI 공식 문서의 Dependencies with yield이고 2026년 12월 28일에 확인했어요." + REALN)

cb, ca = SC["commit_before"], SC["commit_after"]
o = [sec("commit")] + head(P4, "저장에 실패했는데 201을 보내던 일도 함께 고쳐져요")
def commit_rows(r):
    ls = [x for x in no_headers(kinds(clean(r["out"]))) if x[1].strip()]
    return [("cmd", r["cmd"])] + ls
o.append(p(f"position:absolute;left:96px;top:184px;font-size:30px;font-weight:700;color:{RED}", "scope를 적기 전"))
t1 = T(96, 230, 844, commit_rows(cb[0]), 23, "다른 터미널 · 저장을 막아 둔 데이터베이스", min_fs=23)
o.append(t1.html())
o.append(t1.box(1, t1.find("HTTP/1.1"), "201 Created", RED))
ct = [l for l in clean(cb[1]["out"]).split("\n") if l.strip()]
t2 = T(96, t1.top + t1.h + 20, 844, [("cmd", cb[1]["cmd"])] + [("out", l) for l in ct], 23, "주문 표의 줄 수", fade(1), min_fs=21)
o.append(t2.html())
o.append(p(f"position:absolute;left:980px;top:184px;font-size:30px;font-weight:700;color:{SRV}", 'scope="function"을 적은 뒤', fade(2)))
t3 = T(980, 230, 844, commit_rows(ca[0]), 23, "다른 터미널 · 같은 데이터베이스", fade(2), min_fs=23)
o.append(t3.html())
o.append(t3.box(2, t3.find("HTTP/1.1"), "500 Internal Server Error", SRV))
o.append(note_box(980, t3.top + t3.h + 40, 844, "고객이 받은 번호로 주문을 찾아도 없어요. " + b("201은 저장됐다는 약속", RED) + "인데, 저장은 답을 보낸 뒤에 실패했어요", RED, 2, 29))
yy = max(t2.top + t2.h, t3.top + t3.h + 180) + 36
o.append(caption(yy, "연결을 닫을 때 저장이 끝나요. " + b("답보다 먼저 닫아야", SRV) + " 실패를 고객에게 알릴 수 있어요", 3, size=34))
W("commit", o, "덤으로 고쳐지는 일이 하나 더 있어요. 저장에 실패했는데 고객이 201을 받던 일이에요. psycopg의 with는 연결을 닫을 때 저장을 확정해요. 이것을 커밋이라고 해요. 전에는 답을 보낸 다음에 닫아서, 확정에 실패해도 고객은 이미 201을 받은 뒤였어요. 이제는 닫고 나서 답을 보내니 실패가 500으로 보여요. 확정이 실패하는 일은 드물어요. 여기서는 확정할 때 일부러 오류를 내는 장치를 데이터베이스에 걸어 두고 같은 요청을 보냈어요. 보통의 규칙 위반은 INSERT 때 바로 오류가 나서 전에도 알 수 있었어요. 실습에서는 하지 않아도 돼요." + REALN)

rf = SC["reload_forever"][0]["server"]
o = [sec("reload")] + head(P4, "화면이 열려 있으면 저장해도 서버가 다시 켜지지 않아요")
t1 = S_(96, 196, 1728, rf, 28)
o.append(t1.html())
i_ = t1.find("Waiting for connections")
o.append(t1.box(1, i_, "Waiting for connections to close.", RED))
yy = t1.top + t1.h + 44
o.append(big(96, yy, 560, "12", "초", "기다려도 새 서버가 안 켜졌어요", RED, 1))
o.append(note_box(700, yy + 10, 1124, b("무슨 뜻인가요?") + "<br>답을 보내는 중인 연결이 끝나야 서버를 끌 수 있다는 말이에요. 출고 화면은 끝나지 않으니 계속 기다려요", RED, 1, 30))
RW = [["개발할 때", "코드를 고쳐도 옛 서버가 그대로 있어요. 새 요청은 아무도 받지 않아요"], ["배포할 때", "새 버전을 올리려고 서버를 끌 때마다 열린 화면을 기다려요"], ["토큰", "13강의 토큰은 30분짜리인데, 한 번 이은 화면은 몇 시간 뒤에도 주문을 받아요"]]
o.append(table(96, yy + 180, 1728, [("끝나지 않는 답이 만드는 일", 460), ("", 1268)], RW, 29, 76, attrs=STAGGER(2, 130), colors={(r, 0): INK for r in range(3)}))
o.append(caption(960, "급하면 서버 터미널에서 " + m("Ctrl+C", CLI) + "로 끄고 다시 켜요", 3, SUB, 30))
W("reload", o, "출고 화면을 하나 열어 둔 채 products.py를 저장했더니 서버가 다시 켜지지 않았어요. 바뀐 것을 알아채고 끄려고 하는데, 열린 연결이 끝나기를 기다려요. 12초를 지켜봤고 그때까지 그대로였어요. 이 동안에는 새 요청도 받지 않아서 고친 코드가 왜 안 먹는지 헷갈리기 쉬워요. 배포할 때도 같은 일이 생겨요. 토큰 문제도 있어요. 13강의 토큰은 30분이 지나면 못 쓰는데, 확인은 이을 때 한 번뿐이라 이어진 채로 두면 계속 받아요. 그만둔 직원의 화면이 그대로 남는 셈이에요." + REALN)

a_ = line_no(KIT, "@router.get(") + 1
rt_ = runs("restart ten")
o = [sec("ten")] + head(P4, "10초마다 답을 끝내고, 화면이 다시 이어요")
c0 = PYED(96, 190, 1020, None, 1, 1, 27, lines=[l for l in KF[line_no(KF, "    while True:") - 1:line_no(KF, "    while True:") + 2]])
c0.start = line_no(KF, "    while True:")
k_ = next(k for k, l in enumerate(KIT) if "range(SECONDS)" in l)
c1 = PYED(96, c0.top + c0.h + 22, 1020, KIT, k_, k_ + 2, 27, attrs=fade(1))
o.append(c0.html()); o.append(c1.html())
o.append(c0.boxw(1, 1, "while True:", RED))
o.append(c1.boxw(1, 1, "for _ in range(SECONDS):", SRV))
o.append(note_box(1160, 200, 664, m("SECONDS = 10", SRV) + "<br>파일 위쪽에 적어요. 1초씩 열 번 쉬면 답이 끝나요", SRV, 1, 28))
o.append(note_box(1160, 370, 664, m("_", OR) + "<br>세기만 하고 값은 안 쓴다는 표시예요", OR, 1, 28))
yy = c1.top + c1.h + 44
L = Line(96, yy, 1690, 32, 2, labw=300, rowh=92)
o.append(L.name(0, "화면", CLI, fade(2), sub="packing.html"))
o.append(L.name(1, "서버", SSE, fade(2), sub="/packing/orders"))
for k in range(3):
    a = k * 11
    o.append(L.bar(0, a, a + 10, CLI, "듣는 중", 2, delay=k * 350))
    o.append(L.bar(1, a, a + 10, SSE, "10초", 2, delay=k * 350))
o.append(p(f"position:absolute;left:{L.x(9.6):.0f}px;top:{yy + 186}px;font-size:26px;font-weight:700;color:{PUR}", "↑ 1초 쉬고 " + m("Last-Event-ID", PUR) + "와 함께 다시 물어요", fade(2)))
o.append(big(96, yy + 256, 420, f"{sorted(rt_)[1]:.0f}", "초", "저장하고 서버가 다시 켜질 때까지", SRV, 3, size=74))
o.append(note_box(560, yy + 262, 1264, b("이을 때마다 토큰도 다시 봐요") + "<br>30분이 지난 토큰은 다음에 이을 때 401이에요. 번호를 기억하니 그 사이의 주문도 이어 받아요", PUR, 3, 29))
W("ten", o, f"답을 10초마다 끝내면 앞의 세 가지가 한꺼번에 풀려요. while True를 for _ in range(SECONDS)로 바꾸고, 파일 위쪽에 SECONDS = 10을 적어요. 화면을 연 채 저장해 보니 {', '.join(str(x) for x in rt_)}초 뒤에 새 서버가 켜졌어요. 이어진 연결이 끝날 때까지 기다린 시간이에요. 길어도 10초쯤이에요. 화면은 답이 끝나면 1초 쉬고 마지막 번호와 함께 다시 물어요. 그래서 사람 눈에는 계속 이어진 것처럼 보여요. 이을 때마다 get_admin이 다시 돌아서 지난 토큰은 거절돼요. 1초마다 묻던 처음과 견주면 요청이 11분의 1이에요. 초를 길게 하면 요청이 더 줄고, 대신 서버를 끌 때 더 기다려요. 막대의 간격은 코드에 적은 시간으로 그렸어요." + REALN)

KB = F["k/blocking"]
a_ = line_no(KB, "@router.get(") + 4
o = [sec("defstream")] + head(P4, "보내는 함수를 def로 만들면 화면 40개에서 모두 멈춰요")
ed = PYED(96, 190, 1010, KB, a_, len(KB), 26)
o.append(ed.html())
o.append(ed.boxw(1, 0, "def", RED))
o.append(ed.boxw(1, ed.find("time.sleep"), "time.sleep(1)", RED))
o.append(p(f"position:absolute;left:1160px;top:196px;font-size:28px;font-weight:700;color:{INK}", "출고 화면 40개를 열었을 때의 일꾼", fade(2)))
o.append(f'<div{STAGGER(2, 18)} style="position:absolute;left:1160px;top:246px;width:664px;display:flex;flex-direction:row;flex-wrap:wrap;gap:10px">'
         + "".join(f'<div style="width:73px;height:44px;border-radius:8px;background:{RED};display:flex;align-items:center;justify-content:center">' + p("font-size:19px;font-weight:700;color:#FFFFFF", "출고") + '</div>' for k in range(40)) + '</div>')
yy = max(ed.top + ed.h, 520) + 30
assert runs("def 40") == [None] * 3, runs("def 40")
o.append(big(96, yy, 480, "6", "초 넘게", "def일 때 상품 목록을 연 고객. 답이 안 왔어요", RED, 3))
o.append(big(640, yy, 480, f"{med('async 40'):.2f}", "초", "async def일 때 상품 목록을 연 고객", SRV, 3))
o.append(note_box(1160, yy + 10, 664, "15강의 스레드 40개예요. 화면마다 한 명씩 붙들려서 상품 목록을 맡을 일꾼이 없어요. " + b("화면을 닫아도 안 풀렸어요", RED), RED, 3, 29))
RW = [[m("async def", SRV) + " + " + m("await asyncio.sleep", SRV), "쉬는 동안 비켜 주니 화면이 늘어도 일꾼을 안 써요"], [m("await asyncio.to_thread(찾기)", SRV), "데이터베이스를 찾는 몇 밀리초만 일꾼을 빌려요"]]
o.append(table(96, yy + 200, 1728, [("우리 코드", 640), ("일꾼은", 1088)], RW, 28, 74, attrs=STAGGER(4, 120)))
W("defstream", o, "15강에서 모르겠으면 def라고 했는데, 오래 이어 두는 답은 예외예요. def로 만들면 화면 하나가 스레드 한 명을 닫을 때까지 붙들어요. 스레드는 40개라 출고 화면 40개를 열면 상품 목록을 보려는 고객까지 멈춰요. 여섯 초를 기다렸는데 답이 없었고, 세 번 모두 같았어요. 같은 화면 40개를 async def로 받으면 상품 목록이 바로 열려요. 우리 packing.py는 쉬는 시간에는 await로 비켜 주고, 데이터베이스를 찾는 짧은 순간만 to_thread로 일꾼을 빌려요. 끝나지 않는 def로 두면 화면을 다 닫아도 스레드가 계속 돌아서 서버를 끄기도 어려워요. 한 쇼핑몰에 화면 40개는 드물지만, 고객마다 열어 두는 화면이라면 금방 넘어요." + REALN + TIMEN)

# =====================================================================================================================
# Part 5: customer and shop talk
# =====================================================================================================================
P5 = "5. 고객과 매장이 대화하기"
o = [sec("ws_why")] + head(P5, "대화는 양쪽이 먼저 말을 걸 수 있어야 해요")
MSG = [("d", "몇 시까지 해요?"), ("u", "9시까지요"), ("u", "오늘은 볼펜이 다 떨어졌어요"), ("d", "스프링노트로 할게요")]
for k, (nm, x_, c) in enumerate((("고객 화면", 96, CLI), ("서버", 830, SRV), ("매장 화면", 1564, OR))):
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
RW = [[m("ws://localhost:8000/chat/1", WS), "http 대신 ws로 시작해요. https 사이트에서는 wss예요"], ["한 번 잇고 계속", "처음에 HTTP로 인사한 뒤, 같은 연결에서 양쪽이 글을 보내요"]]
o.append(table(96, 700, 1728, [("WebSocket", 620), ("", 1108)], RW, 29, 84, attrs=STAGGER(5, 120)))
W("ws_why", o, "대화방에서는 고객도 매장도 아무 때나 먼저 말해요. 세 번째 말은 고객이 묻지 않았는데 매장이 먼저 보냈어요. SSE는 서버가 화면으로 보내는 한 방향이라, 화면이 보낼 말은 따로 POST를 해야 해요. WebSocket은 한 번 이은 연결에서 양쪽이 보내요. 주소는 ws로 시작하고, https로 여는 사이트에서는 wss를 써요. 브라우저가 처음에 보통 HTTP로 인사하고, 서버가 좋다고 하면 그때부터 같은 연결로 글이 오가요. SSE와 POST를 짝지어 대화방을 만들 수도 있어요. 말이 자주 오가면 WebSocket이 더 단순해요. 설명용 그림이에요.")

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
o = [sec("echo")] + head(P5, "가장 작은 WebSocket은 받아 주고, 듣고, 보내요")
ed = PYED(96, 190, 960, EC, 1, len(EC), 26, fname="echo.py")
o.append(ed.html())
o.append(ed.lsp(1, ed.find("socket.accept"), 1, SRV))
o.append(ed.lsp(2, ed.find("receive_text"), 1, CLI))
o.append(ed.lsp(3, ed.find("send_text"), 1, OR))
o.append(ed.lsp(4, ed.find("except WebSocketDisconnect"), 2, RED))
o.append(lspot_off(5))
t1 = T(1100, 190, 724, [("cmd", ec["cmd"])] + talk_rows(ec["out"]), 24, "다른 터미널 · shop-api", fade(5), min_fs=20)
for k, (t_, d, c) in enumerate(((m("accept()", SRV), "연결을 받아 줘요. 이 줄 전에는 말이 오가지 않아요", SRV), (m("receive_text()", CLI), "상대가 말할 때까지 비켜 주고 기다려요", CLI), (m("send_text()", OR), "아무 때나 보낼 수 있어요", OR), (m("WebSocketDisconnect", RED), "상대가 창을 닫으면 나는 오류예요. 잡아서 조용히 끝내요", RED))):
    o.append(note_box(1100, t1.top + t1.h + 20 + k * 103, 724, t_ + "<br>" + d, c, k + 1, 27))
o.append(t1.html())
o.append(why("대화는 언제 끝날지 몰라서 while True로 듣고, 상대가 나가는 순간 except로 빠져나와요.", 5))
W("echo", o, "WebSocket도 가장 작은 것부터 봐요. 받아 주고, 듣고, 보내는 세 줄이에요. app.get 대신 app.websocket을 쓰고, 함수는 WebSocket 하나를 받아요. 말을 받을 때마다 뒤에 잘 들었어요를 붙여 돌려줘요. 오른쪽 터미널의 websockets는 말을 직접 쳐 볼 수 있는 명령이에요. fastapi[standard]와 함께 이미 들어와 있어요. 꺾쇠가 오른쪽을 보면 내가 친 말, 왼쪽을 보면 받은 말이에요. 끝낼 때는 Ctrl+C를 눌러요. 상대가 나가면 receive_text가 WebSocketDisconnect 오류를 내요. 잡지 않으면 나갈 때마다 서버 터미널에 긴 오류가 찍혀요. 15강에서 배운 await가 그대로 나와요. 한 사람을 기다리는 동안 다른 사람의 말을 받아요." + REALN)

a_ = line_no(CHAT, '@router.websocket("/{customer_id}")') + 1
o = [sec("talk1")] + head(P5, "첫 말로 토큰을 받고, 남의 방이면 1008로 닫아요")
ed = PYED(96, 184, 1728, CHAT, a_, len(CHAT), 22)
ed.fname = "chat.py"
o.append(ed.html())
i1, i2, i3, i4 = ed.find("find_user"), ed.find('if not user["isAdmin"]'), ed.find('close(1008, "내'), ed.find("except HTTPException")
o.append(ed.boxw(1, i1, "await socket.receive_text()", CLI))
o.append(tag(ed.end(i1) + 36, ed.cy(i1), "첫 말은 토큰이에요", lt(CLI), 1, 25))
o.append(ed.tint(2, i2, 3, OR, 0.24))
o.append(tag(ed.end(i2) + 36, ed.cy(i2), "관리자는 모든 방, 고객은 자기 방만", lt(OR), 2, 25))
o.append(ed.under(3, i4 + 1, "1008", RED))
o.append(tag(ed.end(i4 + 1) + 36, ed.cy(i4 + 1), "틀리거나 지난 토큰", lt(RED), 3, 25))
yy = ed.top + ed.h + 22
o.append(note_box(96, yy, 830, b("왜 헤더로 안 보내나요?") + "<br>브라우저의 WebSocket도 헤더를 적을 자리가 없어요", CLI, 1, 28))
o.append(note_box(990, yy, 834, m("1008", RED) + "<br>규칙을 어겨서 닫는다는 번호예요. 까닭도 함께 가요", RED, 3, 28))
W("talk1", o, "대화방의 주소는 /chat/고객번호예요. 이어 주고 나서 가장 먼저 온 말을 토큰으로 읽어요. 브라우저의 WebSocket은 EventSource처럼 헤더를 적을 수 없어서 흔히 이렇게 해요. 주소 뒤에 토큰을 붙이면 서버 기록에 남아서 쓰지 않아요. find_user는 db.py의 connect로 연결을 잠깐 열고, 13강의 get_user에 토큰과 연결을 직접 넣어 불러요. 의존성 함수도 그냥 함수라 이렇게 부를 수 있어요. 토큰이 틀리면 get_user가 HTTPException을 내는데, 여기서는 HTTP 답을 보낼 수 없으니 잡아서 1008로 닫아요. 닫을 때 쓰는 번호는 HTTP 상태 코드와 달라요. 1000은 정상으로 끝, 1008은 규칙을 어겨서 끝이에요. 근거는 MDN의 CloseEvent: code이고 2026년 12월 28일에 확인했어요.")

a1, z1 = fn_range(CHAT, "async def send_all")
o = [sec("talk2")] + head(P5, "방마다 들어온 사람을 모아 두고 모두에게 보내요")
e1 = PYED(96, 190, 1000, CHAT, a1, z1, 27, fname="chat.py")
o.append(e1.html())
pick_ = lambda s: next(k for k, l in enumerate(CHAT) if s in l) + 1
e2 = PYED(96, e1.top + e1.h + 20, 1000, None, 1, 4, 27, lines=[CHAT[pick_("rooms = {}") - 1], CHAT[pick_("rooms.setdefault") - 1].strip(), CHAT[pick_("people.add(") - 1].strip(), CHAT[pick_("    finally:") - 1].strip(), "    people.discard(socket)"], fname="chat.py", attrs=fade(1))
o.append(e2.html())
o.append(tag(e2.end(0) + 40, e2.cy(0), "떨어져 있는 줄을 모아 적었어요", lt(GRAY), 1, 24))
o.append(e2.boxw(1, 1, "setdefault(customer_id, set())", OR))
o.append(e1.boxw(3, e1.find("except"), "RuntimeError, WebSocketDisconnect", RED))
for r_, (rn, ps) in enumerate((("1번 방", (("하늘", CLI), ("관리자", OR))), ("2번 방", (("바다", CLI),)))):
    y_ = 196 + r_ * 250
    o.append(f'<div{fade(1)} style="position:absolute;left:1150px;top:{y_}px;width:674px;height:220px;box-sizing:border-box;border:4px solid {WS};border-radius:18px;background:#FFFFFF"></div>')
    o.append(p(f"position:absolute;left:1180px;top:{y_ + 18}px;font-family:{MONO};font-size:28px;font-weight:700;color:{WS}", f"rooms[{r_ + 1}] · {rn}", fade(1)))
    for k, (n_, c) in enumerate(ps):
        o.append(nbox(1180 + k * 300, y_ + 84, 270, 96, n_, c, None, 1, fs=30))
o.append(note_box(1150, 720, 674, "1번 방에서 한 말은 1번 방의 " + b("두 사람에게만", WS) + " 가요. 보낸 사람도 받아서 화면에 자기 말이 떠요", WS, 2, 28))
o.append(note_box(1150, 860, 674, "이미 나간 사람에게 보내면 오류예요. 그 사람만 빼고 이어서 보내요", RED, 3, 28))
W("talk2", o, "서버는 방 번호마다 지금 들어와 있는 사람의 연결을 모아 둬요. rooms는 딕셔너리이고, 고객 번호가 열쇠, 그 방의 연결을 모은 집합이 값이에요. setdefault는 그 번호가 없으면 빈 집합을 만들어 넣고 돌려줘요. 있으면 있던 것을 줘요. set은 같은 것을 두 번 담지 않는 모음이에요. 말이 오면 그 방의 모두에게 보내요. 창을 갑자기 닫은 사람에게 보내면 오류가 나는데, 잡지 않으면 남은 사람들도 말을 못 받아요. 그래서 그 사람만 빼고 이어 가요. list(people)로 베껴서 도는 까닭은 도는 중에 집합에서 빼기 때문이에요. 방은 토큰을 확인한 뒤에 만들어요. 먼저 만들면 로그인하지 않은 사람이 아무 번호로나 이어서 빈 방을 끝없이 늘릴 수 있어요. finally는 어떻게 끝나든 나를 방에서 빼 줘요. 아래 편집기에는 떨어져 있는 줄을 모아 적었어요. 이 rooms는 서버의 메모리에만 있어요. 그래서 생기는 일은 7파트에서 봐요.")

tg, ts = SC["talk"]
o = [sec("talk")] + head(P5, "고객과 매장이 같은 방에서 말을 주고받아요")
def cap_tok(rows):
    return [(k, l) for k, l in rows]
t1 = T(96, 196, 844, [("cmd", tg["cmd"])] + cap_tok(talk_rows(tg["out"])), 25, "고객 · 하늘", min_fs=22)
t2 = T(980, 196, 844, [("cmd", ts["cmd"])] + cap_tok(talk_rows(ts["out"])), 25, "매장 · 관리자", fade(1), min_fs=22)
o.append(t1.html()); o.append(t2.html())
o.append(t1.box(1, t1.find("고객_토큰"), "고객_토큰", CLI))
o.append(t2.box(1, t2.find("관리자_토큰"), "관리자_토큰", OR))
yy = max(t1.top + t1.h, t2.top + t2.h) + 40
o.append(note_box(96, yy, 844, "첫 줄에 친 것은 " + b("토큰", CLI) + "이에요. 13강처럼 로그인해서 받은 글자를 붙여 넣어요. 화면에는 짧게 바꿔 적었어요", CLI, 1, 28))
o.append(note_box(980, yy, 844, "받은 말은 JSON이에요. " + m("name", WS) + "은 서버가 토큰의 번호로 회원 표에서 찾아 적어요. 화면이 보낸 이름은 믿지 않아요", WS, 2, 28))
o.append(caption(yy + 190, "브라우저에서는 창 두 개로 " + m("localhost:8000/chat", CLI) + "을 열면 같은 대화를 할 수 있어요", 3, size=32))
W("talk", o, "터미널 두 개로 대화방을 시험해 봐요. 하나는 고객 하늘, 하나는 관리자예요. 둘 다 하늘의 방 번호로 이어서 첫 말로 토큰을 보내요. 그다음부터는 한쪽이 말하면 양쪽에 떠요. 내가 친 말도 다시 돌아와요. 이름은 화면이 보내지 않고, 서버가 토큰의 번호로 회원 표에서 찾아 적어요. 화면이 보낸 이름을 믿으면 남의 이름으로 말할 수 있어요. 그래도 가입할 때 이름은 마음대로 정하니, 이름만 보고 관리자라고 믿지는 않아요. 토큰 자리는 고객_토큰, 관리자_토큰으로 바꿔 적었어요. 실제로는 긴 글자예요." + REALN)

co, cw = SC["closed_other"][0], SC["closed_wrong"][0]
o = [sec("closed")] + head(P5, "남의 방과 틀린 토큰은 까닭을 적어 닫아요")
t1 = T(96, 196, 1728, [("cmd", co["cmd"])] + talk_rows(co["out"]), 27, "고객 하늘이 옆 방 번호로 이었을 때")
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", cw["cmd"])] + talk_rows(cw["out"]), 27, "토큰이 틀렸을 때", fade(1))
o.append(t1.html()); o.append(t2.html())
for t_, od in ((t1, 1), (t2, 1)):
    i_ = t_.find("1008")
    o.append(t_.box(od, i_, "1008", RED))
yy = t2.top + t2.h + 40
o.append(note_box(96, yy, 844, b("이은 다음에 닫아요") + "<br>토큰을 듣기 전에는 누구인지 몰라요. 그래서 받아 준 다음 확인하고, 아니면 닫아요", RED, 2, 29))
o.append(note_box(980, yy, 844, b("화면에서는") + "<br>" + m("socket.onclose", CLI) + "가 까닭을 받아요. chat.html은 “" + SC_["other"] + "”를 그대로 보여 줘요", CLI, 2, 29))
o.append(caption(yy + 200, "확인을 빼먹으면 번호만 바꿔서 남의 대화를 모두 볼 수 있어요", 3, RED, 34))
W("closed", o, "방 번호는 1씩 늘어나는 숫자라 누구나 옆 번호를 넣어 볼 수 있어요. 그래서 토큰의 주인과 방 번호가 같은지 꼭 확인해요. 다르면 1008로 닫고 까닭을 적어요. 틀린 토큰은 13강의 get_user가 내던 문구 그대로예요. HTTP였다면 403이나 401을 보냈을 자리예요. 여기서는 이미 이은 뒤라 상태 코드를 보낼 수 없어서 닫는 번호를 써요. 까닭은 영어 기준 123자, 한글은 40자쯤까지만 적을 수 있으니 짧게 써요." + REALN)

i_ = next(k for k, l in enumerate(CH_) if "socket.onmessage" in l)
OM = [l[4:] for l in CH_[i_:i_ + 6]]
o = [sec("chat_screen")] + head(P5, "받은 말은 textContent로 넣어 글자 그대로 보여 줘요")
ed = PYED(96, 190, 1000, None, i_ + 1, i_ + 6, 27, lines=OM, fname="chat.html", lang="JS")
o.append(ed.html())
o.append(ed.boxw(1, ed.find("textContent"), "textContent", SRV))
o.append(drawn(1140, 190, 684, 340, "localhost:8000/chat", "문의 대화방", "1번 방에 들어왔어요", SC_["customer"], 1, None, 27))
o.append(p(f"position:absolute;left:1140px;top:540px;width:684px;font-size:22px;line-height:1.4;color:{GRAY};word-break:keep-all", DRAWN))
yy = 640
o.append(table(96, yy, 1728, [("매장이 <b>9시</b>까지요 라고 보내면", 700), ("화면에 보이는 것", 560), ("나쁜 코드를 보내면", 468)],
               [[m("item.textContent = …", SRV), e(SC_["customer"][1].split(": ")[1]) + " (글자 그대로)", b("글자로만 보여요", SRV)], [m("item.innerHTML = …", RED), "<b>9시</b>까지요 (굵은 글씨로 바뀜)", b("다른 사람 화면에서 돌 수 있어요", RED)]], 28, 84, attrs=STAGGER(2, 130)))
o.append(caption(900, "다른 사람이 적은 글은 화면에 넣을 때마다 HTML이 아니라 글자로 넣어요", 3, size=35))
W("chat_screen", o, "대화방에서는 다른 사람이 친 글이 내 화면에 들어와요. 그래서 받은 말은 textContent로 넣어요. 그러면 꺾쇠가 든 글도 그냥 글자로 보여요. innerHTML은 넣은 글을 HTML로 읽는 방법이에요. 그렇게 넣으면 누군가 보낸 태그가 내 화면의 일부가 되고, 그 안의 코드가 토큰을 훔쳐 갈 수도 있어요. XSS라고 부르는 공격이에요. 오른쪽 화면은 받은 chat.html을 jsdom으로 서버에 붙여 돌리고 읽은 글자로 그렸어요. 꺾쇠가 그대로 남았고, 굵은 글씨 태그는 하나도 생기지 않았어요. 표의 아래 줄은 innerHTML의 뜻을 설명한 것이고 실행 결과가 아니에요.")

# =====================================================================================================================
# Part 6: errors
# =====================================================================================================================
P6 = "6. 자주 나는 오류"
def fix(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", "고치기: " + text, rise(order))


KI = F["k/inside"]
ei, eo = SC["e_inside"][0], SC["e_outside"][0]
a_ = line_no(KI, "async def watch_orders(")
o = [sec("e_200")] + head(P6, "yield가 있는 함수 안에서 낸 401은 200으로 가요")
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
o.append(note_box(1250, 200, 574, b("왜 200인가요?") + "<br>yield가 있는 함수는 답을 보내기 시작한 다음에 돌아요. 상태 코드는 이미 200으로 나갔어요", RED, 2, 28))
o.append(note_box(1250, 420, 574, b("왜 까다롭나요?") + "<br>화면은 성공으로 알고 기다려요. 오류는 서버 터미널에만 보여요", RED, 2, 28))
o.append(note_box(1250, 610, 574, b("의존성은 먼저 돌아요") + "<br>get_admin은 답을 시작하기 전에 확인해서 401과 403이 제대로 가요", SRV, 3, 28))
o.append(fix(max(t2.top + t2.h + 24, 880), "누구인지, 있는 번호인지 같은 확인은 " + m("Depends", SRV) + "에서 해요", 4))
W("e_200", o, "yield가 있는 함수 안에서 HTTPException을 내면 고객은 401이 아니라 200을 받아요. 이 함수는 답을 보내기 시작한 다음에 첫 줄부터 돌아요. 그때는 이미 200이라는 상태 코드가 나간 뒤라 바꿀 수 없어요. 본문은 비어 있고, 아래의 curl 문구는 답이 끝맺음 없이 끊겼다는 말이에요. 화면은 잘 이어진 줄 알고 다시 이으려고만 해요. 오류는 서버 터미널에만 길게 찍혀요. 그래서 토큰 확인, 권한 확인, 번호가 있는지 확인은 Depends로 받는 함수에 둬요. 의존성은 답을 시작하기 전에 도니까 401, 403, 404가 제대로 가요. 우리 코드의 dependencies=[Depends(get_admin)]이 그 자리예요." + REALN)

ep = SC["e_path"][0]
o = [sec("e_path")] + head(P6, "WebSocket 주소가 틀리면 404가 아니라 403이 보여요")
t1 = T(96, 200, 1728, [("cmd", ep["cmd"])] + talk_rows(ep["out"]), 28, "다른 터미널 · 주소의 chat 뒤에 s가 하나 더 붙었어요")
o.append(t1.html())
o.append(t1.under(1, 0, "chats", RED))
o.append(t1.box(1, t1.find("403"), "403", RED))
t2 = S_(96, t1.top + t1.h + 28, 1728, ep["server"], 27, attrs=fade(2))
o.append(t2.html())
yy = t2.top + t2.h + 44
o.append(note_box(96, yy, 844, b("403인데 권한 문제가 아니에요", RED) + "<br>맞는 주소가 없으면 서버가 인사를 거절해요. WebSocket은 이때 403을 받아요", RED, 3, 30))
o.append(note_box(980, yy, 844, b("토큰이 틀렸을 때와 달라요") + "<br>그때는 이어진 뒤에 1008과 까닭이 와요. 까닭이 없는 403이면 주소부터 봐요", OR, 3, 30))
o.append(fix(yy + 220, "주소를 " + m('@router.websocket("/{customer_id}")', SRV) + "와 앞의 " + m("/chat", SRV) + "에 견줘 봐요", 4))
W("e_path", o, "주소를 한 글자 틀리면 404가 나올 것 같은데 403이 보여요. 맞는 WebSocket 주소가 없으면 서버는 처음 인사를 받아 주지 않고 닫아요. 그 거절이 403으로 보여요. 그래서 토큰이나 권한을 한참 들여다보기 쉬워요. 우리 코드는 accept를 먼저 하고 토큰을 보기 때문에, 권한이 문제라면 1008과 까닭이 와요. 까닭 없는 403이라면 주소가 틀렸거나, 보통 GET으로만 만든 주소에 ws로 이은 거예요. 브라우저에서는 콘솔에 연결 실패라고만 나오고, 숫자는 개발자 도구의 Network 탭에서 볼 수 있어요." + REALN)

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
o.append(note_box(96, yy + 14, 1728, "오류도 없고 주문도 와요. 그런데 화면은 " + m("data:", SSE) + "로 시작하는 줄만 찾으니 " + b("아무것도 뜨지 않아요.", RED), RED, 3, 31))
o.append(fix(yy + 120, "데코레이터에 " + m("response_class=EventSourceResponse", SRV) + "를 적어요", 4))
W("e_plain", o, "response_class를 빠뜨려도 오류가 안 나요. FastAPI는 yield가 있는 함수를 보면 값마다 JSON 한 줄을 보내 줘요. content-type이 text/event-stream이 아니라 application/jsonl이에요. 이것도 쓸모가 있는 모양이지만 우리 화면은 data:로 시작하는 줄만 찾아요. 그래서 주문은 오는데 화면은 비어 있어요. 화면이 비어 있을 때는 curl -i -N으로 content-type부터 봐요. 한 줄을 보면 ServerSentEvent의 칸이 모두 JSON으로 적혀 있어요. 주문은 그 안의 data에 들어 있어요." + REALN)

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
P7 = "7. 실제 상황"
o = [sec("choose")] + head(P7, "가장 단순한 것부터 차례로 물어요")
QS = [("1", "몇 분 늦게 떠도 괜찮나요?", "보통 요청", "상품 목록, 어제 매출. 필요하면 1분마다 다시 묻기", RC),
      ("2", "서버만 말하면 되나요?", "SSE", "출고의 새 주문, 배송 위치, AI의 답을 조금씩 보여 주기", SSE),
      ("3", "양쪽이 자주 말하나요?", "WebSocket", "문의 대화방, 함께 고치는 문서, 게임", WS)]
for k, (n_, q, a, ex, c) in enumerate(QS):
    yy = 200 + k * 180
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:158px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c};display:flex;flex-direction:row;align-items:center;padding:0 36px;gap:28px">'
             + p(f"width:56px;flex:none;font-size:52px;font-weight:900;color:{c}", n_) + p(f"width:620px;flex:none;font-size:35px;font-weight:700;color:{INK};word-break:keep-all", q)
             + f'<div style="flex:1;display:flex;flex-direction:column;gap:6px">' + p(f"font-size:38px;font-weight:900;color:{c}", a) + p(f"font-size:27px;color:{SUB}", ex) + '</div></div>')
o.append(note_box(96, 770, 1728, "SSE는 보통 HTTP라 로그인 확인, 테스트, 기록 남기기를 그대로 써요. WebSocket은 확인과 다시 잇기를 직접 적어야 해요.", RC, 4, 31))
o.append(caption(880, "화면이 보낼 말이 가끔뿐이라면 SSE로 듣고 POST로 보내요. 출고의 완료 버튼이 그 모양이에요", 5, size=32))
W("choose", o, "실시간이라는 말을 들으면 WebSocket부터 떠올리기 쉬운데, 위에서부터 차례로 물으면 대부분 앞에서 끝나요. 늦어도 되는 화면이라면 보통 요청으로 충분해요. 서버만 말하면 되면 SSE예요. AI의 답이 조금씩 나타나는 화면도 이 모양이 많아요. 양쪽이 자주 말하면 WebSocket이에요. SSE는 보통 HTTP라서 지금까지 만든 의존성, 상태 코드, 테스트를 그대로 쓸 수 있어요. WebSocket은 토큰 확인, 끊겼을 때 다시 잇기, 놓친 말 다시 받기를 직접 만들어야 해요. chat.html도 끊기면 새로 고치라고만 알려 줘요.")

TKT, TC_, CF = F["s206/test_packing.py"], F["s206/test_chat.py"], F["s206/conftest.py"]
o = [sec("tests")] + head(P7, "SSE는 보통 요청처럼, 화면을 1초만 열어 테스트해요")
a1 = next(k for k, l in enumerate(CF) if "monkeypatch.setattr" in l) + 1
e1 = PYED(96, 184, 1130, CF, a1, a1 + 4, 23, fname="conftest.py")
a2, z2 = fn_range(TKT, "def test_done_order")
e2 = PYED(96, e1.top + e1.h + 16, 1130, TKT, a2, z2, 23, fname="test_packing.py")
o.append(e1.html()); o.append(e2.html())
o.append(e1.under(1, 0, "nullcontext(conn)", CONN))
o.append(e1.boxw(2, 2, '"SECONDS", 1', SRV))
o.append(e2.under(3, e2.find('client.get("/packing/orders"'), "client.get", SSE))
o.append(note_box(1270, 194, 554, m("monkeypatch", PUR) + "<br>테스트 동안만 값을 바꿔 끼우고, 끝나면 되돌려요. pytest에 들어 있어요", PUR, 1, 27))
o.append(note_box(1270, 372, 554, m("nullcontext(conn)", CONN) + "<br>with를 벗어나도 닫지 않아요. 테스트용 연결 하나를 같이 써요", CONN, 1, 27))
o.append(note_box(1270, 550, 554, m("SECONDS", SRV) + "를 1로<br>10초를 기다리지 않고 1초 만에 답이 끝나요", SRV, 2, 27))
o.append(note_box(1270, 690, 554, "완료한 주문은 출고에 안 보이고, 남은 주문 하나만 와요", SSE, 3, 27))
o.append(caption(e2.top + e2.h + 30, "답이 끝나는 스트림이라 테스트도 쉬워졌어요. while True였다면 테스트가 끝나지 않아요", 4, size=30))
W("tests", o, "스트림을 10초에서 끝내기로 한 덕분에 테스트가 쉬워요. SSE는 보통 HTTP 답이라 TestClient의 get으로 받으면 돼요. 답이 끝난 뒤 본문에서 data: 줄만 골라 읽어요. 고르는 일은 파일 위쪽의 read_events가 해요. packing.py와 chat.py는 get_conn 대신 connect를 직접 불러서 12강의 dependency_overrides로는 바꿀 수 없어요. 그래서 monkeypatch로 connect를 바꿔 끼워요. 테스트가 끝나면 pytest가 원래대로 돌려놔요. nullcontext는 with에 넣을 수 있지만 아무 일도 하지 않는 도구예요. 받는 쪽은 원래 connect처럼 쓰면 돼요. TestClient는 with로 열어요. 다음 장에서 두 사람이 함께 이어야 하는데, with로 열어야 두 연결이 같은 이벤트 루프를 써요. 빼면 테스트가 가끔 멈춰요. 여기서는 완료한 주문이 출고에서 빠지는지, 번호 뒤부터 받는지, 고객이 막히는지, 모르는 상태를 거절하는지 네 가지를 봐요." + TESTN)

a1, z1 = fn_range(TC_, "def test_strangers")
o = [sec("tests2")] + head(P7, "대화방은 websocket_connect로 들어가 봐요")
a0, z0 = fn_range(TC_, "def test_customer_and_admin")
e1 = PYED(96, 184, 1220, TC_, a0, z0, 20, fname="test_chat.py")
e2 = PYED(96, e1.top + e1.h + 14, 1220, TC_, a1, z1, 20, fname="test_chat.py", min_fs=17)
o.append(e1.html()); o.append(e2.html())
o.append(e1.under(1, 2, "client.websocket_connect", WS))
o.append(e2.under(2, e2.find("pytest.raises"), "pytest.raises(WebSocketDisconnect)", RED))
o.append(note_box(1340, 194, 484, b("두 사람이 한 방에") + "<br>매장이 한 말과 고객이 한 말이 그 방에 도착하는지 봐요", WS, 1, 27))
o.append(note_box(1340, e2.top + 6, 484, b("닫힌 까닭까지") + "<br>번호 1008과 까닭이 맞는지 봐요", RED, 2, 27))
al = tlines("t_all")
t1 = T(96, e2.top + e2.h + 12, 1728, [("cmd", "uv run pytest")] + trows([al[-1].strip("= ")]), 26, "다른 터미널 · shop-api", fade(3))
o.append(t1.html())
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "15강의 29개에 7개를 더했어요", lt(SRV), 3, 26))
W("tests2", o, "TestClient는 WebSocket도 할 수 있어요. websocket_connect로 이으면 send_text로 말하고 receive_json으로 받아요. 첫 테스트는 고객과 관리자가 한 방에서 주고받는 말을 봐요. 관리자가 먼저 말하고 자기 말을 받은 다음에 고객이 말해요. 그래야 두 사람이 모두 방에 들어온 뒤예요. 둘째 테스트는 남의 방과 틀린 토큰이에요. 닫히면 receive_text가 WebSocketDisconnect를 내고, 그 안에 번호와 까닭이 들어 있어요. 13강과 15강의 테스트까지 모두 36개예요." + TESTN)

mt = tlines("t_mut")
KN = F["k/no_status"]
o = [sec("mutate")] + head(P7, "‘접수’ 조건을 지우면 완료한 주문이 다시 떠요")
a_, z_ = fn_range(KN, "def find_new_orders")
ed = PYED(96, 190, 1728, KN, a_, a_ + 1, 28)
o.append(ed.html())
o.append(tag(ed.end(1) + 40, ed.cy(1), "AND status = '접수'를 지웠어요", lt(RED), 1, 27))
fl = [l for l in mt if l.startswith(("FAILED", "E  "))]
fl = [l if tw(l, 25) < 1650 else l[:104] + "…" for l in fl if "Use -v" not in l][:4]
t1 = T(96, ed.top + ed.h + 28, 1728, [("cmd", "uv run pytest"), ("dim", "(화면 일부는 줄였어요)")] + trows(fl + [mt[-1].strip("= ")]), 26, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(t1.mark(3, t1.find("FAILED"), "test_done_order_leaves_packing", RED))
yy = t1.top + t1.h + 32
o.append(note_box(96, yy, 844, b("출고에서는") + "<br>화면을 새로 열 때마다 끝낸 주문이 모두 돌아와요. 문구를 두 번 내리게 돼요", RED, 3, 30))
o.append(note_box(980, yy, 844, b("한 화면만 보면 몰라요") + "<br>이어 둔 화면에서는 버튼을 누르면 사라지니, 다시 이을 때까지 티가 안 나요", OR, 3, 30))
o.append(caption(yy + 172, "확인했으면 되돌리고 " + m("36 passed", SRV) + "를 다시 봐요", 4, size=32))
W("mutate", o, "테스트가 정말 지켜 주는지 조건 하나를 지워 봤어요. 접수인 주문만 찾는 조건이 없어지면 완료한 주문도 다시 보내요. 이름이 test_done_order_leaves_packing인 테스트가 바로 실패해요. 손으로만 확인하면 놓치기 쉬워요. 이미 열어 둔 화면에서는 완료를 누르면 줄이 사라져서 잘되는 것처럼 보이거든요. 새로 열거나 새로 고쳐야 드러나요. chat.py에서 남의 방을 막는 세 줄을 지우면 조금 다르게 나와요. 닫히기를 기다리는 테스트라 실패하지 않고 멈춘 채 기다려요. 20초를 기다려도 끝나지 않았어요. 테스트가 멈추면 Ctrl+C로 끄고, 닫아야 할 것을 안 닫았는지 봐요." + TESTN)
assert FACTS["no_check_hangs"]

o = [sec("left")] + head(P7, "대화방에는 아직 남아 있는 일이 있어요")
LF = [["서버를 다시 켜면", "대화방이 비고, 주고받은 말도 사라져요", "표를 하나 만들어 말을 저장해요"],
      ["서버를 두 대 켜면", "고객과 매장이 다른 서버에 붙으면 서로의 말이 안 가요", "17강 Redis. 서버끼리 소식을 전해요"],
      ["대화 중에 토큰이 지나면", "이어진 대화방에서는 계속 말할 수 있어요", "가끔 닫고 다시 들어오게 해요"],
      ["이어 놓고 토큰을 안 보내면", "그 연결이 계속 자리를 차지해요", "10초 안에 안 보내면 닫기 (해 보기)"],
      ["출고 탭을 여러 개 열면", "한 사이트에 6개쯤만 이어서 다른 요청이 기다려요", "안 보는 탭은 닫기, 배포할 때 HTTP/2 쓰기"]]
o.append(table(96, 200, 1728, [("이런 때", 420), ("지금은", 740), ("다음에 할 일", 568)], [[e(c) for c in r] for r in LF], 29, 100, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(5)}))
o.append(note_box(96, 830, 1728, m("rooms", WS) + "는 서버 한 대의 메모리에만 있어요. " + b("서버가 하나인 동안만 맞는 코드", RED) + "라서, 여러 대로 늘리기 전에 꼭 바꿔요.", RED, 2, 32))
W("left", o, "대화방은 서버 한 대가 켜져 있는 동안만 맞는 코드예요. rooms는 서버의 메모리에 있어서 다시 켜면 비어요. 화면은 끊겼다고 알려 주지만 지난 말은 못 봐요. 말을 남기려면 messages 같은 표를 만들어 저장해요. 서버를 두 대 켜면 고객은 첫째 서버, 매장은 둘째 서버에 붙을 수 있어요. 그러면 같은 방 번호인데 서로 안 보여요. 서버끼리 소식을 전하는 방법은 17강에서 배워요. 토큰은 들어올 때 한 번만 확인해요. 출고 화면은 10초마다 다시 이어서 지난 토큰을 걸러 내지만, 대화방은 이어진 동안 계속 말할 수 있어요. 이어만 놓고 토큰을 안 보내는 연결은 asyncio.timeout으로 끊을 수 있어요. 정리의 해 보기에 넣었어요. 출고 화면의 연결 수는 브라우저의 HTTP/1.1 제한이에요. SSE를 쓰는 탭 하나가 연결 하나를 계속 써요. MDN의 Using server-sent events 문서에 있고 2026년 12월 28일에 확인했어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("화면이 비어 있고 오류도 없어요", "response_class가 빠졌어요", "curl -i -N으로 content-type 보기"),
       ("저장해도 서버가 안 켜져요", "열린 화면을 기다려요", "10초 기다리거나 Ctrl+C로 다시 켜기"),
       ("too many clients already", "화면이 연결을 쥐고 있어요", 'Depends(get_conn, scope="function")'),
       ("토큰이 없는데 200이에요", "yield 함수 안에서 확인했어요", "Depends(get_admin)으로 옮기기"),
       ("화면을 많이 열면 모두 멈춰요", "보내는 함수가 def예요", "async def와 await asyncio.sleep"),
       ("ws 주소가 403이에요", "그런 주소가 없어요", "/chat/번호 다시 보기"),
       ("1008로 닫혀요", "토큰이 틀렸거나 남의 방이에요", "함께 온 까닭 읽기")]
o.append(table(96, 196, 1728, [("보이는 것", 560), ("원인", 520), ("해결", 648)], [[e(c) for c in r] for r in TRB], 27, 92, colors={(r, 0): RED for r in range(len(TRB))}))
W("trouble", o, "오늘 만난 장면을 한 표에 모았어요. 화면이 비는 것과 많이 열면 멈추는 것은 어디에도 오류 문구가 없어요. 화면이 비면 화면보다 curl로 먼저 봐요. curl에 data: 줄이 보이면 화면 쪽, 안 보이면 서버 쪽이에요. too many clients는 서버 터미널에 나오고, 어떤 주소가 연결을 오래 쥐는지 찾아요. 403과 1008은 비슷해 보이지만 달라요. 403은 잇기 전에 거절된 것이고, 1008은 이어진 뒤 서버가 까닭을 적어 닫은 거예요.")

o = [sec("recap")] + head(PW_, "듣기만 하면 SSE, 서로 말하면 WebSocket이에요")
RCP = [("새 주문 띄우기", "SSE", "EventSourceResponse + yield", "1초 안에 화면에 떠요"), ("끊긴 뒤 이어 받기", "SSE", "id, Last-Event-ID", "끊긴 뒤의 주문부터 와요"),
       ("완료 누르기", "보통 요청", "PATCH + Literal", "정해 둔 상태만 받아요"), ("문의 대화방", "WebSocket", "accept, 첫 말은 토큰, 1008", "자기 방에서만 말해요")]
o.append(table(96, 196, 1728, [("하는 일", 380), ("방법", 260), ("쓰는 것", 560), ("그래서", 528)], [[e(c) for c in r] for r in RCP], 29, 84, attrs=STAGGER(1, 100), colors={(0, 1): SSE, (1, 1): SSE, (2, 1): OR, (3, 1): WS}, mono_cols=(2,)))
o.append(note_box(96, 640, 1728, "오래 열어 두는 답은 " + b("연결은 빨리 돌려주고", RED) + ", " + b("async로 기다리고", OR) + ", " + b("가끔 끝내고 다시 이어요", SRV) + ".", RC, 2, 34))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:750px;width:1728px;height:190px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "대화방에 이어 놓고 10초 안에 토큰을 보내지 않으면 1008로 닫아 보세요. async with asyncio.timeout(10): 안에서 첫 말을 기다리고, TimeoutError를 except로 받아요.") + '</div>')
W("recap", o, "서버가 먼저 말하게 하는 방법 두 가지를 배웠어요. 출고처럼 듣기만 하면 SSE, 대화처럼 서로 말하면 WebSocket이에요. 화면이 오래 열려 있으면 평소에 티가 안 나던 일이 드러나요. 데이터베이스 연결은 빨리 돌려주고, 기다리는 일은 async로 하고, 가끔 끝내고 다시 이어요. 혼자 해 볼 거리는 토큰을 안 보내는 연결을 닫는 일이에요. asyncio.timeout은 정한 시간이 지나면 TimeoutError를 내요. 17강에서는 Redis로 자주 읽는 상품을 저장해 두고, 서버가 두 대여도 말이 전해지게 해요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "새 주문이 와도 화면은 그대로예요", "still", "flow"), ("PaperPlane", SSE, "서버가 계속 보내게 하기", "tiny", "connect"),
         ("Globe", CLI, "출고 화면 붙이기", "eventsource", "resume"), ("Clock", OR, "화면이 열려 있는 동안 생기는 일", "held", "defstream"),
         ("Chat", WS, "고객과 매장이 대화하기", "ws_why", "chat_screen"), ("Code", RED, "자주 나는 오류", "e_200", "e_plain"),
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 막힐 때 보는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("새 주문이 와도 그대로인 출고 화면에서 시작해요. 2파트와 3파트에서 서버가 새 주문을 보내고 화면이 받게 만들어요. 4파트는 화면을 오래 열어 두었을 때 생기는 일이에요. 데이터베이스 연결, 서버 다시 켜기, 스레드를 하나씩 재 보고 고쳐요. 5파트는 양쪽이 말하는 대화방이에요. 6파트는 자주 나는 오류, 7파트는 무엇을 고를지와 테스트예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T06:00:00Z"}, "lists": "js", "title": "실시간으로 주고받기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
