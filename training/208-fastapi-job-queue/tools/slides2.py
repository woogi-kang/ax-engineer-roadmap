# Slides of FastAPI 18강, part 5 to the end. Run through gen.py after slides1.py.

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


# =====================================================================================================================
# Part 5: 202, then ask
# =====================================================================================================================
P5 = "5. 202로 접수하고 상태 알려 주기"
RP = SC["report"]
JN = oid("report", 0)
old_, new_ = secs("old_sales", 0)[0], secs("post_report", 0)[0]
o = [sec("accept")] + head(P5, '202로 접수했다고 응답하고, 상태를 확인할 주소를 보내요')
X1, X2 = 330, 1590
for x_, nm, c_ in ((X1, "관리자", CLI), (X2, "쇼핑몰 서버", SRV)):
    o.append(nbox(x_ - 150, 186, 300, 84, nm, c_, None, None, fs=32))
    o.append(f'<div style="position:absolute;left:{x_ - 2}px;top:270px;width:4px;height:520px;background:{LINE}"></div>')
SEQ = [("POST /reports", X1, CLI, "매출 보고서 요청", 1), ("202 · Location: /jobs/" + str(JN), X2, TEAL, "접수 완료, 확인할 주소", 1), (f"GET /jobs/{JN}", X1, CLI, "상태 조회", 2),
       ("하는 중", X2, OR, "아직 계산 중", 2), (f"GET /jobs/{JN}", X1, CLI, "몇 초 뒤 다시 조회", 3), ("끝 + 결과", X2, SRV, "매출 합계 네 개", 3)]
for k, (t_, fr, c_, d_, od) in enumerate(SEQ):
    y_ = 336 + k * 82
    a_, z_ = (X1 + 10, X2 - 10) if fr == X1 else (X2 - 10, X1 + 10)
    o.append(arrow(a_, y_, z_, y_, c_, od, 5, 18, wipe=False))
    o.append(label(820, y_, e(t_), c_, od, 27))
    o.append(p(f"position:absolute;left:1060px;top:{y_ - 40}px;width:480px;text-align:right;font-size:24px;color:{SUB}", d_, fade(od)))
o.append(note_box(96, 830, 1728, m("202 Accepted", TEAL) + "는 " + b("접수했지만 처리가 끝나지 않았다", TEAL) + "는 뜻이에요. " + m("Location", TEAL) + " 헤더에는 상태를 확인할 주소를 넣어요.", TEAL, 4, 32))
o.append(why("몇 초 걸리는 계산도, 몇 분 걸리는 계산도 요청하고 조회하는 방법이 같아요.", 5))
W("accept", o, "오래 걸리는 요청은 접수했다고 먼저 응답하고, 결과는 나중에 조회하게 해요. 15강에서 만든 GET /reports/sales에서는 계산이 끝날 때까지 관리자가 기다렸어요. 이제 POST /reports로 보고서를 요청하면 서버가 작업을 큐에 넣고 202로 응답해요. 201은 새 데이터가 만들어졌다는 뜻이고, 202는 요청을 접수했지만 처리가 끝나지 않았다는 뜻이에요. Location은 이어서 요청할 주소를 알려 주는 표준 헤더예요. 두 가지 모두 HTTP 표준 문서인 RFC 9110에 있어요. 끝났는지 확인하려면 화면에서 몇 초마다 조회하거나, 16강처럼 서버가 먼저 알려 주게 만들어요.")

o = [sec("report")] + head(P5, 'report.py: 작업을 큐에 넣고 번호로 상태 조회하기')
ed = part(REP, 1, len(REP), y=190, w=1130, fs=24, fname="report.py")
o.append(ed.html())
q = [ed.find("router = "), ed.find("status_code=202"), ed.find("add_job("), ed.find('"Location"'), ed.find("def read_job"), ed.find("404")]
o.append(ed.lsp(1, q[0], 1, PUR)); o.append(ed.lsp(2, q[1], 3, SRV)); o.append(ed.lsp(3, q[3], 1, TEAL)); o.append(ed.lsp(4, q[4], 5, CLI)); o.append(lspot_off(5))
NB = [(1, b("관리자만 요청할 수 있어요", PUR) + "<br>라우터에 " + m("get_admin", PUR) + "을 지정해서 두 주소에 모두 적용해요", PUR), (2, b("작업만 저장해요", SRV) + "<br>계산하던 " + m("ProcessPoolExecutor", SRV) + "는 지웠어요. 계산은 작업자가 해요", SRV),
      (3, m("Location", TEAL) + "<br>" + m("response", TEAL) + " 매개변수를 받아서 응답 헤더를 추가해요", TEAL), (4, b("저장된 상태를 조회해요", CLI) + "<br>없는 번호면 404예요. " + m("Job", CLI) + "은 " + m("models.py", CLI) + "에 추가한 응답 모델이에요", CLI)]
yy = 200
for od, t_, c_ in NB:
    o.append(note_box(1280, yy, 544, t_, c_, od, 27)); yy += 176
W("report", o, "한 함수는 작업을 큐에 넣고, 다른 함수는 저장된 상태를 조회해요. 15강의 report.py에서 매출을 계산하던 코드는 모두 지웠어요. sales.py의 계산 함수는 그대로 두고 worker.py에서 호출해요. 작업 결과에는 매출이나 고객의 주문 내용이 들어 있어서 아무나 볼 수 있으면 안 돼요. 그래서 라우터 전체에 13강의 get_admin을 지정했어요. Response는 응답에 헤더를 추가할 때 받는 매개변수예요. 작업 번호는 1씩 올라가서 짐작하기 쉬워요. 고객에게도 작업 상태를 보여 주려면 본인의 작업인지 확인하는 코드가 더 필요해요. Job 모델의 result는 처리가 끝나기 전에는 값이 없어서 기본값을 None으로 정했어요.")

o = [sec("post")] + head(P5, '보고서를 요청하면 202와 확인할 주소가 바로 와요')
t1 = T(96, 196, 1728, [r for r in cmdrows("report", 0) if r[1].strip()], 29, ASKT)
o.append(t1.html())
o.append(t1.box(1, t1.find("202"), "202 Accepted", TEAL))
k_ = next(k for k, r in enumerate(t1.lines) if r[1].lower().startswith("location"))
o.append(t1.under(2, k_, f"/jobs/{JN}", TEAL))
o.append(tag(t1.xs(k_, t1.lines[k_][1]) + 60, t1.y(k_), "상태를 확인할 주소", lt(TEAL), 2, 27))
t2 = T(96, t1.top + t1.h + 26, 1728, cmdrows("report", 1), 29, ASKT, fade(3))
o.append(t2.html())
o.append(t2.box(3, 1, "기다리는 중", OR))
o.append(tag(t2.xs(1, t2.lines[1][1]) + 40, t2.y(1), "작업자를 실행하기 전이에요", lt(OR), 3, 27))
yy = t2.top + t2.h + 36
o.append(big(96, yy, 640, f"{old_:.1f}", "초", "GET /reports/sales가 계산을 마치고 응답한 시간 (15강)", RED, 4, size=80))
o.append(big(800, yy, 640, f"{new_:.2f}", "초", "POST /reports가 접수하고 응답한 시간", SRV, 4, size=80))
W("post", o, f"202와 함께 상태를 확인할 주소 /jobs/{JN}이 왔어요. 작업 번호는 영수증 작업의 번호에 이어서 매겨져요. 작업자를 종료해 둔 상태에서 조회하면 기다리는 중으로 나와요. 접수는 됐지만 아직 꺼내서 처리하는 작업자가 없다는 뜻이에요. curl의 -X POST는 본문 없이 POST를 보낼 때 써요. 아래의 두 시간은 잰 구간이 달라요. 왼쪽은 계산이 끝날 때까지, 오른쪽은 접수할 때까지예요. 계산 자체가 빨라진 것은 아니에요." + CURLN)

o = [sec("poll")] + head(P5, '계산하는 동안에도 상품 목록은 바로 응답해요')
r2, r3_, r4 = RP[2], RP[3], RP[4]
t1 = T(96, 192, 1728, cmdrows("report", 2) + [("cmd", r3_["cmd"]), ("dim", "(상품 목록은 줄였어요)"), ("ok", clean(r3_["out"]).split("\n")[-1])] + cmdrows("report", 4), 27, ASKT)
o.append(t1.html())
o.append(t1.box(1, 1, "하는 중", OR)); o.append(t1.box(2, 4, t1.lines[4][1], SRV)); o.append(t1.box(3, 6, "끝", SRV))
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", "uv run worker.py")] + logs("report", "work", 7), 27, WORKT, fade(3))
o.append(t2.html())
yy = t2.top + t2.h + 34
for k, (t_, d_, c_) in enumerate((("기다리는 중", "대기 큐에 있어요", OR), ("하는 중", "작업자가 처리하고 있어요", WK), ("끝", "result에 결과가 있어요", SRV), ("실패", "result에 이유가 있어요", RED))):
    x_ = 96 + k * 440
    o.append(f'<div{rise(4)} style="position:absolute;left:{x_}px;top:{yy}px;width:408px;height:124px;box-sizing:border-box;border-top:6px solid {c_};background:#FFFFFF;border-radius:0 0 14px 14px"></div>')
    o.append(p(f"position:absolute;left:{x_ + 24}px;top:{yy + 18}px;font-size:31px;font-weight:900;color:{c_}", t_, fade(4)))
    o.append(p(f"position:absolute;left:{x_ + 24}px;top:{yy + 70}px;font-size:25px;color:{INK}", d_, fade(4)))
o.append(why("작업자는 서버와 다른 프로세스라서, 계산이 오래 걸려도 서버의 스레드를 쓰지 않아요.", 5))
W("poll", o, "작업자를 실행하고 바로 조회하면 하는 중이고, 몇 초 뒤에 조회하면 끝과 결과가 나와요. 그 사이에 요청한 상품 목록은 0.02초 만에 왔어요. 15강에서는 계산하는 동안 서버가 멈추지 않도록 def와 프로세스를 썼어요. 이번에는 서버와 별개인 작업자 프로그램이 계산해요. 필요하면 작업자를 다른 컴퓨터에서 실행해도 돼요. 다만 컴퓨터 한 대에서 함께 실행하면 CPU는 나눠 써요. 작업자는 네 묶음의 매출을 차례로 계산해서, 프로세스 네 개로 나눈 15강보다 계산은 더 오래 걸려요. 관리자가 응답을 기다리지 않으니 이 정도 차이는 괜찮아요. result는 문자열로 저장해서 큰따옴표 안에 리스트가 들어 있어요. 작업의 상태는 아래 네 가지예요.")

# =====================================================================================================================
# Part 6: the worker dies
# =====================================================================================================================
P6 = "6. 작업자가 강제 종료됐을 때"
D_ = SC["die"]
DJ = int(re.search(r"jobs/(\d+)", D_[3]["cmd"]).group(1))
o = [sec("die")] + head(P6, '처리하던 작업자를 강제 종료하면 상태가 바뀌지 않아요')
t1 = T(96, 192, 1728, cmdrows("die", 0) + [("cmd", D_[1]["cmd"]), ("err", clean(D_[1]["out"]))] + cmdrows("die", 2) + cmdrows("die", 3), 26, ASKT)
o.append(t1.html())
o.append(t1.mark(1, t1.find("crash.py"), "crash.py worker.py", RED))
o.append(tag(t1.xs(t1.find("crash.py"), t1.lines[t1.find("crash.py")][1]) + 40, t1.y(t1.find("crash.py")), "메일을 만드는 2초 안에 종료해요", lt(RED), 1, 26))
k_ = t1.find("LRANGE") + 1
o.append(tag(t1.xs(k_, t1.lines[k_][1]) + 30, t1.y(k_), "처리 중 목록에 번호가 남았어요", lt(WK), 2, 26))
o.append(t1.box(3, len(t1.lines) - 1, "하는 중", RED))
t2 = T(96, t1.top + t1.h + 22, 844, [("cmd", "uv run worker.py")] + logs("die", "work", 4), 26, WORKT + " (다시 실행)", fade(4))
o.append(t2.html())
o.append(note_box(980, t2.top + 14, 844, b("다시 실행해도 처리하지 않아요", RED) + "<br>작업자는 " + b("대기 큐", DB) + "에서만 번호를 꺼내요. 처리 중 목록에 남은 번호는 그대로 있어요", RED, 4, 29))
o.append(note_box(96, t2.top + t2.h + 34, 1728, b("작업은 Redis에 남아 있어요. ", SRV) + "BLMOVE로 옮겨 둔 번호를 보면 어떤 작업을 처리하다 멈췄는지 알 수 있어요. 이 번호를 대기 큐로 되돌리면 돼요.", SRV, 5, 32))
W("die", o, "작업자가 처리 도중에 꺼지면 작업이 하는 중 상태로 계속 남아요. 주문을 넣고 바로 작업자를 강제 종료한 결과예요. 번호는 대기 큐에서 빠졌고 처리 중 목록에 있어요. 메일은 만들던 중에 연결이 끊겨서 나가지 않았어요. 작업자를 다시 실행해도 대기 큐가 비어 있으니 아무 작업도 하지 않고, 고객은 영수증을 받지 못해요. 하지만 2파트와는 달라요. 그때는 작업 자체가 사라졌지만 지금은 번호와 내용이 Redis에 남아 있어요. BLMOVE 대신 꺼내기만 하는 명령을 썼다면 이 번호도 사라졌을 거예요.")

o = [sec("back")] + head(P6, '작업자가 시작할 때 중단된 작업을 대기 큐로 되돌리기')
a_ = next(k for k, l in enumerate(WRK) if l.startswith("def bring_back"))
ed = part(WRK, a_ + 1, a_ + 8, w=1060, fs=26, fname="worker.py")
o.append(ed.html())
o.append(ed.lsp(1, 0, 3, WK)); o.append(ed.lsp(2, ed.find("    bring_back()"), 1, SRV)); o.append(lspot_off(3))
o.append(note_box(1210, 206, 614, m("lmove", WK) + "<br>BLMOVE와 같지만 기다리지 않아요. 처리 중 목록에서 꺼내 대기 큐에 다시 넣어요", WK, 1, 28))
o.append(note_box(1210, 390, 614, "양쪽 모두 " + m('"RIGHT"', WK) + "라서 " + b("다음에 꺼낼 자리", WK) + "로 돌아가요. 처리 중 목록이 빌 때까지 반복해요", WK, 1, 28))
bk = SC["back"]
t1 = T(96, ed.top + ed.h + 24, 1060, [("cmd", "uv run worker.py")] + logs("back", "work", 0), 26, WORKT, fade(3))
o.append(t1.html())
o.append(t1.under(3, 1, "대기 큐에 다시 넣었어요", OR))
t2 = T(1190, t1.top, 634, logs("back", "mail", 0), 22, MAILT, fade(4), min_fs=16)
o.append(t2.html())
t3 = T(96, t1.top + t1.h + 22, 1728, cmdrows("back", 1), 26, ASKT, fade(4))
o.append(t3.html())
o.append(t3.box(4, 1, "끝", SRV))
W("back", o, "작업자가 시작할 때 처리 중 목록에 남은 번호를 대기 큐로 되돌려요. 방금 시작한 작업자는 아직 처리하는 작업이 없으니, 목록에 남은 번호는 모두 지난번에 중단된 작업이에요. lmove는 옮길 값이 있으면 그 번호를, 없으면 None을 반환해요. while은 None이 나오면 끝나요. 작업자가 오른쪽부터 꺼내기 때문에 되돌릴 때도 오른쪽 끝에 넣어요. 그러면 먼저 들어온 작업을 먼저 처리해요. 작업자를 다시 실행하자 멈춰 있던 작업이 끝났고 메일도 나갔어요. 이 방법은 작업자가 하나일 때만 쓸 수 있어요. 두 개일 때 생기는 문제는 7파트에서 확인해요.")

B3 = SC["back3"]
o = [sec("count")] + head(P6, '작업자를 강제 종료해도 메일 세 통이 모두 나가요')
rows = [("cmd", B3[0]["cmd"])] + [("out", l) for l in clean(B3[0]["out"]).split("\n")] + [("cmd", B3[1]["cmd"]), ("err", clean(B3[1]["out"]))]
t1 = T(96, 192, 1728, rows, 24, ASKT)
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 22, 850, [("cmd", "uv run worker.py")] + logs("back3", "work", 2), 23, WORKT + " (다시 실행)", fade(1))
t3 = T(974, t2.top, 850, logs("back3", "mail", 1, 2), 23, MAILT, fade(1))
o.append(t2.html()); o.append(t3.html())
yy = max(t2.top + t2.h, t3.top + t3.h) + 28
o.append(table(96, yy, 1728, [("서버나 작업자를 강제 종료했을 때", 700), ("저장된 주문", 300), ("나간 메일", 300), ("작업을 저장한 곳", 428)],
               [["BackgroundTasks (2파트)", "3건", "0통", "서버의 메모리"], ["작업 큐와 작업자", "3건", "3통", "Redis"]], 30, 72, attrs=STAGGER(2, 160), colors={(0, 2): RED, (1, 2): SRV}))
W("count", o, "2파트처럼 주문 세 건을 넣고 바로 강제 종료했지만, 이번에는 메일 세 통이 모두 나갔어요. 첫 메일은 만들던 중에 끊겼고 나머지 둘은 대기 큐에 있었어요. 다시 실행한 작업자는 중단된 작업부터 되돌린 뒤 세 건을 차례로 처리했어요. 메일 서버의 첫 줄은 끊긴 메일이에요. 작업을 서버의 메모리에 두었을 때는 0통, Redis에 저장했을 때는 3통이 나갔어요. 작업자 대신 쇼핑몰 서버를 강제 종료해도 큐에 넣은 작업은 남아요.")

TW, KY = SC["twice"], SC["key"]
o = [sec("twice")] + head(P6, '되돌린 작업은 두 번 실행될 수 있어요')
t1 = T(96, 192, 1060, [("cmd", "uv run mail_server.py 8")] + [("out", clean(SC["mail_on"][0]["out"]))] + logs("twice", "mail", 1, 2), 26, MAILT)
o.append(t1.html())
o.append(tag(t1.xs(2, t1.lines[2][1]) + 24, t1.y(2), "처음", lt(OR), 1, 25)); o.append(tag(t1.xs(3, t1.lines[3][1]) + 24, t1.y(3), "되돌린 뒤", lt(RED), 3, 25))
o.append(note_box(1210, 206, 614, m("mail_server.py 8", OR) + "<br>메일을 보낸 뒤 6초가 더 지나야 응답해요. 그 사이에 작업자를 종료해요", OR, 1, 28))
L = Line(96, 480, 1660, 12, 2, labw=330, rowh=118, tick=2)
o.append(L.grid())
o.append(L.name(0, "메일 회사", OR)); o.append(L.name(1, "작업자", WK))
o.append(L.bar(0, 0, 2, "#D9A860", "만들기", 1)); o.append(L.bar(0, 2.05, 3.95, OR, "보냈어요", 1))
o.append(L.bar(1, 0, 3, WK, "응답 기다리기", 1))
o.append(L.bar(1, 3, 4, "#2B2F38", "종료", 2, size=23))
o.append(L.bar(1, 4, 12, WK, "되돌린 작업을 처음부터 다시 실행", 3))
o.append(L.bar(0, 4, 6, "#D9A860", "만들기", 3)); o.append(L.bar(0, 6.05, 12, RED, "또 보냈어요", 3))
o.append(note_box(96, 800, 1728, b("작업자는 메일이 나갔는지 확인할 수 없어요. ", RED) + "응답을 받기 전에 종료돼서 처음부터 다시 실행해요. 10강에서 응답을 받지 못한 고객이 주문을 다시 보낸 것과 같은 상황이에요.", RED, 4, 31))
o.append(why("작업이 사라지지 않게 만들면, 같은 작업이 두 번 실행되는 경우도 처리해야 해요.", 5))
W("twice", o, "메일이 나간 뒤 응답을 받기 전에 작업자를 강제 종료했더니, 같은 주문의 영수증이 한 통 더 나갔어요. 종료할 시간을 벌려고 메일 서버를 mail_server.py 8로 실행해서, 메일을 보낸 뒤 6초가 더 지나야 응답하게 했어요. 작업자는 응답을 받지 못했으니 메일이 나갔는지 알 수 없어요. 보내지 않은 것으로 처리하면 두 번 나갈 수 있고, 보낸 것으로 처리하면 한 통도 나가지 않을 수 있어요. 영수증은 받지 못하는 것보다 두 번 받는 편이 나아요. 그래서 다시 보내되, 두 번 요청해도 한 번만 나가게 만들어요. 막대는 순서를 설명하려고 그린 그림이에요. 3초에 종료하고 4초에 다시 실행했다고 가정했어요.")

o = [sec("key")] + head(P6, '10강의 멱등 키를 추가하면 메일이 한 번만 나가요')
a_ = next(k for k, l in enumerate(RCP) if l.startswith("    res = httpx2.post"))
ed = part(RCP, a_ + 1, a_ + 6, w=1060, fs=27, fname="receipt.py")
o.append(ed.html())
k_ = ed.find("Idempotency-Key")
o.append(ed.lsp(1, k_, 1, SRV))
o.append(lspot_off(2))
o.append(note_box(1210, 206, 614, m("receipt-85".replace("85", str(oid("key"))), SRV) + "<br>" + b("주문 번호", SRV) + "로 키를 만들어서, 같은 주문의 메일은 몇 번을 다시 보내도 키가 같아요", SRV, 1, 28))
o.append(note_box(1210, 396, 614, b("중복은 메일 회사가 확인해요", OR) + "<br>같은 키가 다시 오면 메일을 보내지 않아요", OR, 2, 28))
t1 = T(96, ed.top + ed.h + 26, 844, logs("key", "mail", 1, 2), 25, MAILT, fade(2))
o.append(t1.html())
o.append(t1.mark(2, 1, "이미 보낸 메일이에요", OR))
t2 = T(980, t1.top, 844, [("cmd", "uv run worker.py")] + logs("key", "work", 2), 25, WORKT, fade(2))
o.append(t2.html())
yy = t2.top + t2.h + 30
o.append(note_box(96, yy, 1728, b("메일 회사가 멱등 키를 지원해야 해요. ", RED) + "지원하지 않으면 메일을 보낸 주문 번호를 데이터베이스에 저장하고 먼저 확인해요. 그래도 저장하기 전에 꺼지면 두 번 나갈 수 있어요.", RED, 3, 30))
o.append(caption(yy + 130, "receipt.py를 고친 뒤에는 작업자를 종료하고 다시 실행하세요", 4, color=WK, size=31))
W("key", o, "headers 한 줄을 추가했더니 작업은 두 번 실행됐는데 메일은 한 번만 나갔어요. 메일 서버 화면에는 '이미 보낸 메일이에요'가 나왔고, 메일을 다시 보내지는 않았어요. Idempotency-Key는 10강에서 주문이 두 번 저장되지 않게 하려고 쓴 헤더예요. 그때는 우리 서버가 키를 받았고, 지금은 우리가 키를 보내요. 키를 uuid로 매번 새로 만들면 되돌린 작업이 다른 키를 보내서 중복을 막지 못해요. 주문 번호처럼 다시 실행해도 같은 값으로 만들어야 해요. 결제나 메일 회사의 API에는 이런 키를 받는 곳이 많지만, 헤더 이름과 키를 저장하는 기간은 회사마다 달라서 문서를 확인해야 해요. 매출 보고서처럼 여러 번 계산해도 결과가 같은 작업에는 키가 없어도 돼요.")

# =====================================================================================================================
# Part 7: in real life
# =====================================================================================================================
P7 = "7. 실제 상황"
T2 = SC["two"]
o = [sec("two")] + head(P7, '작업자 두 개를 실행하면 같은 작업을 두 번 처리해요')
t1 = T(96, 196, 844, [("cmd", "uv run worker.py"), ("dim", "(위쪽 화면은 줄였어요)")] + logs("two", "work", 1), 22, "4번 터미널 · 첫째 작업자", soft=False, min_fs=15)
t2 = T(980, 196, 844, [("cmd", "uv run worker.py")] + logs("two", "work2", 1), 22, "새 터미널 · 둘째 작업자", fade(1), soft=False, min_fs=15)
o.append(t1.html()); o.append(t2.html())
o.append(t2.mark(1, 1, "하다 만 작업을 대기 큐에 다시 넣었어요", RED))
yy = max(t1.top + t1.h, t2.top + t2.h) + 34
o.append(note_box(96, yy, 844, b("첫째가 처리하고 있었어요", WK) + "<br>계산 중인 보고서의 번호가 처리 중 목록에 있었어요", WK, 2, 29))
o.append(note_box(980, yy, 844, b("둘째가 그 작업을 되돌렸어요", RED) + "<br>시작할 때 그 번호를 대기 큐로 옮기고 처음부터 다시 계산했어요", RED, 2, 29))
o.append(p(f"position:absolute;left:96px;top:{yy + 150}px;font-size:30px;font-weight:700;color:{INK}", "작업자를 여러 개 실행하려면", fade(3)))
o.append(table(96, yy + 196, 1728, [("필요한 것", 640), ("이유", 1088)], [["작업자마다 별도의 처리 중 목록", "어느 작업자가 처리하던 작업인지 구분해요"], ["실행 중이라는 표시와 만료 시간", "종료된 작업자의 작업만 골라 되돌려요"]], 29, 74, attrs=STAGGER(3, 130), colors={(0, 0): WK, (1, 0): WK}))
o.append(caption(910, "작업자가 여러 개 필요하면 직접 만들기보다 RQ나 Celery를 쓰는 편이 나아요", 4, size=33))
W("two", o, "오늘 만든 bring_back은 작업자가 하나일 때만 맞게 동작해요. 첫째 작업자가 보고서를 계산하는 중에 둘째를 실행했더니, 두 작업자의 화면에 같은 번호가 끝으로 나왔어요. 둘째 작업자가 시작하면서 처리 중 목록에 있는 번호를 모두 되돌렸기 때문이에요. 첫째가 정상적으로 처리하던 작업도 함께 되돌아갔어요. 보고서는 두 번 계산해도 결과가 같아서 시간만 더 들었고, 영수증이라면 멱등 키로 중복을 막아요. 작업자를 여러 개 실행하려면 작업자마다 처리 중 목록을 따로 두고, 실행 중이라는 표시를 남기고, 표시가 끊긴 작업자의 작업만 되돌려야 해요. 이런 기능이 필요하면 뒤에 나올 RQ나 Celery를 쓰는 편이 나아요.")

NR = SC["no_redis"]
o = [sec("gap")] + head(P7, '주문은 저장됐지만 큐에 넣지 못하는 경우')
t1 = T(96, 192, 1728, [("cmd", NR[0]["cmd"]), ("out", clean(NR[0]["out"]))] + [r for r in cmdrows("no_redis", 1) if r[1].strip()], 26, ASKT)
o.append(t1.html())
o.append(t1.box(1, t1.find("201"), "201 Created", SRV))
t2 = S_(96, t1.top + t1.h + 20, 1728, [f"(위쪽 {len(NR[1]['api']) - 1}줄은 줄였어요)", NR[1]["api"][-1]], 25, SHOP, fade(2))
o.append(t2.html())
o.append(t2.under(2, 1, "ConnectionError", RED))
t3 = T(96, t2.top + t2.h + 20, 844, [("cmd", NR[2]["cmd"]), ("out", clean(NR[2]["out"])), ("cmd", NR[3]["cmd"]), ("dim", "(비어 있어요)")], 25, ASKT, fade(3))
o.append(t3.html())
o.append(note_box(980, t3.top + 4, 844, b("주문은 있는데 작업이 없어요", RED) + "<br>Redis가 꺼져 있거나, 저장한 직후에 서버가 꺼지면 생겨요", RED, 3, 28))
o.append(note_box(980, t3.top + 124, 844, b("빠진 주문을 찾아 다시 넣기", SRV) + "<br>orders 테이블에 영수증 발송 여부 열을 추가하고, 보내지 않은 주문을 큐에 넣어요", SRV, 4, 28))
W("gap", o, "주문은 PostgreSQL에, 작업은 Redis에 저장하기 때문에 둘 중 하나만 저장되는 경우가 생겨요. Redis를 종료하고 주문하면 고객은 201을 받지만 서버 로그에는 ConnectionError가 나오고, Redis를 다시 실행해도 큐는 비어 있어요. 이 주문의 영수증은 나가지 않아요. Redis가 꺼지면 실행 중이던 작업자도 종료돼요. Redis를 켠 뒤 uv run worker.py로 다시 실행하세요. POST /reports는 큐에 넣어야 응답할 수 있어서 Redis가 꺼진 동안 500이 와요. 완전히 막으려면 작업도 주문과 같은 트랜잭션으로 PostgreSQL에 저장해요. 이 방법을 outbox라고 하고, 오늘 코드에는 넣지 않았어요. 작은 서비스라면 orders 테이블에 발송 여부를 기록하는 열을 추가하고, 보내지 않은 주문을 찾아 큐에 다시 넣는 것부터 해도 돼요. 멱등 키가 있으니 실수로 두 번 넣어도 메일은 한 번만 나가요." + CURLN)

TJ = F["s208/test_jobs.py"]
o = [sec("tests")] + head(P7, '테스트에서는 work_once()를 한 번만 호출해요')
a_ = next(k for k, l in enumerate(TJ) if l.startswith("def test_report_runs_later"))
z_ = next(k for k, l in enumerate(TJ) if k > a_ and l.startswith("def test_half_done"))
e1 = part(TJ, a_ + 1, z_ - 2, y=190, w=1130, fs=23, fname="test_jobs.py")
o.append(e1.html())
o.append(e1.lsp(1, e1.find("ORDER_COUNTS"), 1, CALC)); o.append(e1.lsp(2, e1.find("work_once"), 1, WK)); o.append(e1.lsp(3, e1.find('("끝"'), 1, SRV)); o.append(lspot_off(4))
o.append(note_box(1280, 200, 544, b("작은 숫자로 바꿔요", CALC) + "<br>2천만 대신 4를 넣어서 계산이 바로 끝나요", CALC, 1, 28))
o.append(note_box(1280, 350, 544, m("worker.work_once()", WK) + "<br>작업 하나만 꺼내서 처리해요. 작업자를 따로 실행하지 않아도 돼요", WK, 2, 28))
tn = [re.sub(r"\s+\[.*", "", l) for l in tlines("t_new") if "PASSED" in l]
t1 = T(96, e1.top + e1.h + 22, 1130, [("cmd", "uv run pytest")] + trows([tlines("t_all")[-1].strip("= ")]), 26, ASKT, fade(4))
o.append(t1.html())
o.append(note_box(1280, 580, 544, b("Redis의 1번 데이터베이스를 써요", DB) + "<br>" + m("conftest.py", DB) + "가 1번만 비워서 0번에 있는 실제 작업은 그대로 남아요", DB, 4, 28))
KT = ["보고서는 나중에 끝나요", "중단된 작업을 다시 처리해요", "주문하면 영수증 작업이 생겨요", "실패하면 이유가 남아요", "없는 번호는 404예요"]
o.append(p(f"position:absolute;left:96px;top:{t1.top + t1.h + 24}px;width:1728px;font-size:28px;font-weight:700;color:{INK}", "test_jobs.py에서 확인하는 동작", fade(5)))
o.append(f'<div{STAGGER(5, 80)} style="position:absolute;left:96px;top:{t1.top + t1.h + 76}px;width:1728px;display:flex;flex-direction:row;flex-wrap:wrap;gap:14px">' + "".join(p(f"padding:10px 20px;border-radius:10px;background:#FFFFFF;border:2px solid {LINE};font-size:26px;color:{INK};white-space:nowrap", t_) for t_ in KT) + '</div>')
W("tests", o, "작업 하나를 처리하는 코드를 work_once 함수로 나눠 둬서, 작업자를 실행하지 않고 테스트할 수 있어요. 보고서를 요청하고, 상태가 기다리는 중인지 확인하고, work_once를 한 번 호출한 뒤 상태를 다시 확인해요. ORDER_COUNTS는 작은 숫자로 바꿔서 계산이 바로 끝나게 했어요. 중단된 작업을 테스트할 때는 번호를 처리 중 목록으로 직접 옮긴 다음 bring_back을 호출해요. 영수증 테스트는 send_receipt를 가짜 함수로 바꿔서 메일 서버 없이 실행해요. 테스트는 Redis의 1번 데이터베이스를 써요. 테스트를 시작할 때 데이터를 모두 지우기 때문에, 0번을 쓰면 큐에 있던 실제 작업까지 지워져요. 이번 강의의 테스트까지 더하면 모두 46개예요." + TESTN)

m1, m2 = tlines("t_m_order"), tlines("t_m_try")
fl = lambda ls: [l if tw(l, 24) < 1620 else l[:108] + "…" for l in ls if l.startswith("FAILED")]
o = [sec("mutate")] + head(P7, '코드를 지웠을 때 실패하는 테스트 확인하기')
k_ = next(k for k, l in enumerate(ORD) if "tasks.add_task" in l)
e1 = part(ORD, k_ + 1, k_ + 1, w=1728, fs=27)
o.append(e1.html())
o.append(tag(e1.end(0) + 40, e1.cy(0), "이 줄을 지우고", lt(RED), None, 27))
t1 = T(96, e1.top + e1.h + 14, 1728, [("cmd", "uv run pytest"), ("dim", "(위쪽 화면은 줄였어요)")] + trows(fl(m1) + [m1[-1].strip("= ")]), 22, ASKT, fade(1))
o.append(t1.html())
o.append(t1.mark(1, t1.find("FAILED"), "test_order_leaves_receipt_job", RED))
k_ = next(k for k, l in enumerate(WRK) if l.startswith("    try:"))
e2 = part(WRK, k_ + 1, k_ + 4, y=t1.top + t1.h + 20, w=1728, fs=23, fname="worker.py")
o.append(e2.html())
o.append(tag(e2.end(0) + 330, e2.cy(0), "try와 except를 지우고", lt(RED), None, 27))
t2 = T(96, e2.top + e2.h + 14, 1728, [("cmd", "uv run pytest"), ("dim", "(위쪽 화면은 줄였어요)")] + trows(fl(m2) + [m2[-1].strip("= ")]), 22, ASKT, fade(2))
o.append(t2.html())
o.append(t2.mark(2, t2.find("FAILED"), "test_failed_job_keeps_reason", RED))
W("mutate", o, "코드를 일부러 지워서 테스트가 실수를 찾아내는지 확인해요. 주문 함수에서 작업을 등록하는 줄을 지우면 test_order_leaves_receipt_job 하나가 실패해요. 주문 응답은 201 그대로라서, 이 테스트가 없으면 영수증을 받지 못한 고객이 문의한 뒤에야 알게 돼요. 작업자의 try와 except를 지우면 test_failed_job_keeps_reason이 실패해요. 평소에는 문제가 없다가 메일 회사에 장애가 난 날 작업자까지 종료되는 실수예요. 백그라운드에서 실행되는 코드는 화면에서 오류를 확인하기 어려우니 테스트로 확인해요. 확인한 뒤에는 코드를 되돌려요.")

o = [sec("tools")] + head(P7, '작업자가 여러 개 필요할 때: RQ와 Celery 비교')
CMP = [["큐를 저장하는 곳", "Redis", "Redis나 Valkey", "RabbitMQ나 Redis"], ["실패한 작업 재시도", "없어요", "Retry(max=3)", "retry와 대기 시간"], ["처리 중에 중단된 작업", "시작할 때 되돌려요", "실패 목록으로 옮겨요", "acks_late를 켜면 다시 실행해요"],
       ["작업자 여러 개", "두 번 실행될 수 있어요", "지원해요", "지원해요"], ["정해진 시각에 실행", "없어요", "지원해요", "지원해요"], ["Windows", "별도 제한은 없어요", "SimpleWorker만 돼요", "지원하지 않아요"], ["익힐 내용", "파일 두 개, 60줄쯤", "적어요", "많아요"]]
o.append(table(96, 190, 1728, [("", 330), ("오늘 만든 것", 400), ("RQ 3.1.0", 440), ("Celery 5.7.0", 558)], [[e(c) for c in r] for r in CMP], 28, 80, attrs=STAGGER(1, 90), colors={(k, 0): SUB for k in range(7)} | {(1, 1): RED, (3, 1): RED, (4, 1): RED, (5, 3): RED, (5, 2): OR}))
o.append(note_box(96, 850, 1728, b("구조는 오늘 만든 코드와 같아요. ", RC) + "큐에 넣는 서버와 꺼내서 처리하는 작업자가 있고, 두 번 실행돼도 괜찮게 만들어야 해요.", RC, 2, 31))
o.append(why("직접 만들며 겪은 문제를 알면, 도구의 재시도와 중단 설정을 고르기 쉬워요.", 3))
W("tools", o, "작업자를 여러 개 실행하거나 실패한 작업을 재시도해야 하면 RQ나 Celery를 써요. RQ는 Redis만 있으면 되고 익힐 내용이 적어서 작은 팀이 시작하기 좋아요. Celery는 기능이 훨씬 많고 RabbitMQ도 쓸 수 있지만 설정도 많아요. 처리 중에 중단된 작업을 다루는 방식은 서로 달라요. RQ 문서에는 다른 작업자가 그 작업을 실패 목록으로 옮긴다고 나와요. Celery는 기본 설정에서 작업을 시작하기 직전에 받았다고 알리기 때문에, 도중에 꺼지면 다시 실행하지 않아요. acks_late를 켜면 끝난 뒤에 알려요. 작업을 맡은 프로세스만 강제 종료됐을 때도 다시 실행하려면 설정이 하나 더 필요해요. Windows에서 RQ는 SimpleWorker를 쓰라고 안내하고, Celery는 Windows를 지원하지 않는다고 나와요. 두 도구를 직접 실행하지는 않았고, 2026년 12월 28일에 공식 문서와 PyPI에서 확인했어요.")

o = [sec("left")] + head(P7, '실제 서비스에 쓰기 전에 더 고칠 것')
LF = [["메일 회사 장애가 5분쯤 이어져요", "그동안의 작업이 모두 실패로 남아요", "재시도 횟수와 간격 정하기 (10강)"],
      ["작업 하나가 작업자를 계속 종료시켜요", "다시 실행할 때마다 되돌리고 또 종료돼요", "되돌린 횟수를 세고, 많으면 따로 옮기기"],
      ["작업자가 종료된 것을 몰라요", "작업이 쌓여도 주문에는 201로 응답해요", "LLEN jobs:waiting으로 쌓인 작업 수 확인하기"],
      ["Redis가 강제 종료돼요", "디스크에 저장하기 전의 작업이 사라져요", "redis-server --appendonly yes로 실행하기"],
      ["배포할 때마다 서버를 다시 시작해요", "처리하던 요청이 끊길 수 있어요", "처리 중인 요청을 마치고 종료하기 (19강)"]]
o.append(table(96, 196, 1728, [("상황", 560), ("지금 코드의 결과", 560), ("추가할 것", 608)], [[e(c) for c in r] for r in LF], 29, 98, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(5)}))
o.append(note_box(96, 800, 1728, b("except로 잡지 못하는 종료도 있어요. ", RED) + "보고서가 메모리를 다 쓰면 운영체제가 작업자를 종료해요. 이런 작업을 되돌리면 작업자가 또 종료돼요.", RED, 2, 31))
W("left", o, "오늘 코드는 쇼핑몰 서버 하나와 작업자 하나를 기준으로 만들었어요. 실패한 작업을 자동으로 재시도하지 않고, 되돌린 횟수도 세지 않아요. except는 파이썬 오류를 잡지만, 메모리가 모자라 운영체제가 프로그램을 종료하는 것은 막지 못해요. 이런 작업은 되돌릴 때마다 작업자를 다시 종료시켜요. 그래서 횟수를 세다가 세 번쯤 넘으면 다른 리스트로 옮겨 두는 방법을 많이 써요. 작업자가 꺼져 있어도 주문에는 201로 응답하니 늦게 알아차리기 쉬워요. 큐에 쌓인 작업 수는 redis-cli의 LLEN jobs:waiting으로 확인해요. Redis도 강제 종료될 수 있어요. 기본 설정에서는 가끔만 디스크에 저장해요. 작업을 넣고 바로 Redis를 강제 종료했다가 다시 실행했더니 큐가 비어 있었고, appendonly를 켜고 똑같이 했을 때는 작업이 남아 있었어요. docker run의 redis:8 뒤에 redis-server --appendonly yes를 붙이면 켜져요. 작업을 하나도 잃으면 안 되면 PostgreSQL에도 함께 저장하세요. 처리 중인 요청을 마치고 종료하는 방법은 19강 배포 준비에서 배워요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, '증상으로 원인과 해결 방법 찾기')
TRB = [("상태가 계속 '기다리는 중'이에요", "작업자가 실행 중이 아니에요", "uv run worker.py"),
       ("고쳤는데 결과가 그대로예요", "작업자는 자동으로 다시 시작하지 않아요", "Ctrl+C로 종료하고 다시 실행하기"),
       ("Timeout reading from localhost:6379", "대기 시간이 0이거나 5초 이상이에요", "blmove(WAITING, WORKING, 1, …)"),
       ("'NoneType' object is not subscriptable", "저장되기 전에 주문을 조회했어요", 'Depends(get_conn, scope="function")'),
       ("[Errno 111] Connection refused", "메일 서버가 꺼져 있어요", "uv run mail_server.py"),
       ("상태가 계속 '하는 중'이에요", "처리하다가 중단된 작업이에요", "bring_back이 있는 worker.py 실행"),
       ("응답이 3초 걸려요", "add_task에 넣은 함수에 괄호를 붙였어요", 'add_task(send_receipt, saved["id"])')]
o.append(table(96, 196, 1728, [("증상", 620), ("원인", 530), ("해결", 578)], [[e(c) for c in r] for r in TRB], 25, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "표의 위쪽 두 줄이 가장 자주 만나는 문제예요. 작업자를 실행하지 않았거나, 코드를 고치고 작업자를 다시 실행하지 않은 경우예요. 두 경우 모두 주문 응답은 정상이라 3번 터미널만 봐서는 문제를 찾지 못해요. 4번 터미널과 job:번호의 상태를 함께 확인하세요. Connection refused 앞의 숫자는 Mac에서 61, Windows에서 10061로 나와요. NoneType 오류는 쇼핑몰 서버의 터미널에 나오고, 작업자에서 났다면 작업의 result에 남아요.")

o = [sec("recap")] + head(PW_, '일의 성격에 따라 처리 방법 고르기')
RCP_ = [("응답에 필요한 일", "주문 저장", "경로 함수 안에서", "주문 번호로 응답해요"), ("짧고 사라져도 되는 일", "방문 기록", "BackgroundTasks", f"{tw_:.1f}초에서 {tb_:.2f}초"),
        ("꼭 처리해야 하는 일", "영수증 메일", "작업 큐 + 작업자", "강제 종료해도 3통 발송"), ("오래 걸리는 일", "매출 보고서", "202 + /jobs/번호", f"{old_:.1f}초에서 {new_:.2f}초"), ("두 번 실행될 수 있는 일", "되돌린 메일 작업", "Idempotency-Key", "메일은 한 통")]
o.append(table(96, 196, 1728, [("일의 성격", 440), ("오늘의 예", 320), ("처리 방법", 500), ("오늘 확인한 결과", 468)], [[e(c) for c in r] for r in RCP_], 29, 94, attrs=STAGGER(1, 100), colors={(0, 2): SRV, (1, 2): PUR, (2, 2): WK, (3, 2): TEAL, (4, 2): OR}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:770px;width:1728px;height:180px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "실패한 작업을 대기 큐에 다시 넣는 POST /jobs/{번호}/retry를 만들어 보세요. 실패가 아닌 작업이면 409로 응답해요. 테스트를 먼저 작성하고 시작하세요.") + '</div>')
W("recap", o, "응답에 필요한 일만 요청 안에서 끝내고, 나머지는 일의 성격에 따라 처리 방법을 골라요. 사라져도 되는 짧은 일은 BackgroundTasks에 등록하고, 꼭 처리해야 하는 일은 작업 큐에 넣어요. 오래 걸리는 일에는 202와 확인할 주소로 응답해요. 작업 큐에 넣은 일은 두 번 실행될 수 있으니 멱등 키처럼 중복을 막는 방법까지 함께 준비해야 해요. 연습 문제는 실패한 작업을 다시 큐에 넣는 주소를 만드는 거예요. jobs.py에 상태를 기다리는 중으로 바꾸고 lpush하는 함수를 추가하면 돼요. 409는 요청이 지금 상태와 맞지 않는다는 뜻이에요. 다음 19강에서는 이 서버를 배포하기 전에 고칠 것을 배워요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "응답이 3초 걸리는 주문", "wait", "line"), ("Search", PUR, "응답한 뒤에 메일 보내기", "bg", "enough"),
         ("Link", DB, "Redis에 작업 저장하기", "idea", "peek"), ("Settings", MAG, "작업자로 하나씩 처리하기", "worker", "failed"),
         ("Star", TEAL, "202로 접수하고 상태 알려 주기", "accept", "poll"), ("Code", RED, "작업자가 강제 종료됐을 때", "die", "key"),
         ("Lightbulb", SRV, "실제 상황", "two", "left")]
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 오류 해결 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 주문 하나에 3초가 걸리는 원인을 확인해요. 2파트에서는 응답을 먼저 보내게 고치고, 서버를 강제 종료해서 메일이 사라지는 것을 확인해요. 3파트와 4파트에서는 작업을 Redis에 저장하고 작업자가 꺼내 처리하게 만들어요. 5파트에서는 오래 걸리는 보고서 요청을 접수하고 상태를 조회해요. 6파트에서는 작업자를 강제 종료한 뒤 중단된 작업을 다시 처리하고, 메일이 두 번 나가는 것을 막아요. 7파트에서는 작업자가 여러 개일 때와 Redis가 꺼졌을 때 생기는 문제, 테스트, RQ와 Celery를 다뤄요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T07:30:00Z"}, "lists": "js", "title": "오래 걸리는 일 맡기기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
