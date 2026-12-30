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
P5 = "5. 접수하고 나중에 알려 주기"
RP = SC["report"]
JN = oid("report", 0)
old_, new_ = secs("old_sales", 0)[0], secs("post_report", 0)[0]
o = [sec("accept")] + head(P5, "결과 대신 접수 번호를 주고, 물어볼 주소를 알려 줘요")
X1, X2 = 330, 1590
for x_, nm, c_ in ((X1, "관리자", CLI), (X2, "쇼핑몰 서버", SRV)):
    o.append(nbox(x_ - 150, 186, 300, 84, nm, c_, None, None, fs=32))
    o.append(f'<div style="position:absolute;left:{x_ - 2}px;top:270px;width:4px;height:520px;background:{LINE}"></div>')
SEQ = [("POST /reports", X1, CLI, "매출 보고서를 만들어 주세요", 1), ("202 · Location: /jobs/" + str(JN), X2, TEAL, "접수했어요. 여기서 확인하세요", 1), (f"GET /jobs/{JN}", X1, CLI, "다 됐나요?", 2),
       ("하는 중", X2, OR, "아직이에요", 2), (f"GET /jobs/{JN}", X1, CLI, "이제 됐나요?", 3), ("끝 + 결과", X2, SRV, "지점 네 곳의 매출이에요", 3)]
for k, (t_, fr, c_, d_, od) in enumerate(SEQ):
    y_ = 336 + k * 82
    a_, z_ = (X1 + 10, X2 - 10) if fr == X1 else (X2 - 10, X1 + 10)
    o.append(arrow(a_, y_, z_, y_, c_, od, 5, 18, wipe=False))
    o.append(label(820, y_, e(t_), c_, od, 27))
    o.append(p(f"position:absolute;left:1060px;top:{y_ - 40}px;width:480px;text-align:right;font-size:24px;color:{SUB}", d_, fade(od)))
o.append(note_box(96, 830, 1728, m("202 Accepted", TEAL) + "는 " + b("받아 뒀지만 아직 안 끝났다", TEAL) + "는 상태 코드예요. " + m("Location", TEAL) + " 헤더에는 다음에 볼 주소를 적어요.", TEAL, 4, 32))
o.append(why("매출 계산은 몇 초지만 몇 분짜리 일이어도 주고받는 모양이 같아요.", 5))
W("accept", o, "세탁소에 옷을 맡기고 받는 접수증과 같아요. 맡기는 순간 끝나지는 않지만 번호를 받고, 나중에 번호로 물어봐요. 15강에서 만든 GET /reports/sales는 계산이 끝날 때까지 관리자가 기다렸어요. 이제 POST /reports로 부탁만 하고 202를 받아요. 201은 새로 만들어졌다는 뜻이고, 202는 받아 뒀는데 아직 끝나지 않았다는 뜻이에요. Location은 서버가 다음에 볼 주소를 알려 주는 표준 헤더예요. 이 뜻은 HTTP 표준 문서인 RFC 9110에 있어요. 다 됐는지는 화면이 몇 초마다 물어보게 하거나, 16강처럼 서버가 먼저 알려 주게 만들 수 있어요.")

o = [sec("report")] + head(P5, "report.py는 계산하지 않고 작업 번호만 돌려줘요")
ed = part(REP, 1, len(REP), y=190, w=1130, fs=24, fname="report.py")
o.append(ed.html())
q = [ed.find("router = "), ed.find("status_code=202"), ed.find("add_job("), ed.find('"Location"'), ed.find("def read_job"), ed.find("404")]
o.append(ed.lsp(1, q[0], 1, PUR)); o.append(ed.lsp(2, q[1], 3, SRV)); o.append(ed.lsp(3, q[3], 1, TEAL)); o.append(ed.lsp(4, q[4], 5, CLI)); o.append(lspot_off(5))
NB = [(1, b("관리자만 볼 수 있어요", PUR) + "<br>라우터에 " + m("get_admin", PUR) + "을 걸어 두 주소를 함께 막아요", PUR), (2, b("적기만 해요", SRV) + "<br>계산하던 " + m("ProcessPoolExecutor", SRV) + "는 없어졌어요. 계산은 작업자가 해요", SRV),
      (3, m("Location", TEAL) + "<br>" + m("response", TEAL) + "를 받아 두면 헤더를 더할 수 있어요", TEAL), (4, b("적어 둔 상태를 읽어 줘요", CLI) + "<br>없는 번호면 404예요. " + m("Job", CLI) + "은 " + m("models.py", CLI) + "에 더한 응답 모델이에요", CLI)]
yy = 200
for od, t_, c_ in NB:
    o.append(note_box(1280, yy, 544, t_, c_, od, 27)); yy += 176
W("report", o, "두 주소 모두 짧아요. 하나는 줄에 적고, 하나는 적힌 것을 읽어요. 15강의 report.py에서 계산을 하던 코드는 모두 빠졌어요. sales.py의 계산 함수는 그대로 남아 worker.py가 불러 써요. 작업 결과에는 매출이나 고객의 주문이 들어 있으니 아무나 보면 안 돼요. 그래서 라우터 전체에 13강의 get_admin을 걸었어요. Response는 돌려줄 답에 헤더를 더할 때 받는 값이에요. 번호는 1씩 올라가서 짐작하기 쉬워요. 고객에게도 작업 상태를 보여 주려면 자기 것만 보이게 확인하는 코드가 더 필요해요. Job 모델의 result는 끝나기 전에는 없으니 None을 기본값으로 뒀어요.")

o = [sec("post")] + head(P5, "보고서를 부탁하면 202와 확인할 주소가 바로 와요")
t1 = T(96, 196, 1728, [r for r in cmdrows("report", 0) if r[1].strip()], 29, ASKT)
o.append(t1.html())
o.append(t1.box(1, t1.find("202"), "202 Accepted", TEAL))
k_ = next(k for k, r in enumerate(t1.lines) if r[1].lower().startswith("location"))
o.append(t1.under(2, k_, f"/jobs/{JN}", TEAL))
o.append(tag(t1.xs(k_, t1.lines[k_][1]) + 60, t1.y(k_), "여기로 물어보면 돼요", lt(TEAL), 2, 27))
t2 = T(96, t1.top + t1.h + 26, 1728, cmdrows("report", 1), 29, ASKT, fade(3))
o.append(t2.html())
o.append(t2.box(3, 1, "기다리는 중", OR))
o.append(tag(t2.xs(1, t2.lines[1][1]) + 40, t2.y(1), "작업자를 아직 안 켰어요", lt(OR), 3, 27))
yy = t2.top + t2.h + 36
o.append(big(96, yy, 640, f"{old_:.1f}", "초", "GET /reports/sales를 연 관리자가 기다린 시간 (15강)", RED, 4, size=80))
o.append(big(800, yy, 640, f"{new_:.2f}", "초", "POST /reports가 접수하고 답한 시간", SRV, 4, size=80))
W("post", o, f"202와 함께 /jobs/{JN}이라는 주소가 왔어요. 이 번호는 영수증 작업과 같은 줄에서 이어지는 번호예요. 작업자를 꺼 둔 채로 물어보면 기다리는 중이라고 나와요. 접수는 됐고 아직 아무도 꺼내지 않았다는 뜻이에요. curl의 -X POST는 보낼 내용 없이 POST를 보낼 때 써요. 아래의 두 시간은 서로 다른 일을 잰 거예요. 앞의 것은 계산이 끝날 때까지, 뒤의 것은 접수까지예요. 계산 자체가 빨라진 것은 아니에요." + CURLN + REALN + TIMEN)

o = [sec("poll")] + head(P5, "작업자가 계산하는 동안에도 상품 목록은 바로 열려요")
r2, r3_, r4 = RP[2], RP[3], RP[4]
t1 = T(96, 192, 1728, cmdrows("report", 2) + [("cmd", r3_["cmd"]), ("dim", "(상품 목록은 줄였어요)"), ("ok", clean(r3_["out"]).split("\n")[-1])] + cmdrows("report", 4), 27, ASKT)
o.append(t1.html())
o.append(t1.box(1, 1, "하는 중", OR)); o.append(t1.box(2, 4, t1.lines[4][1], SRV)); o.append(t1.box(3, 6, "끝", SRV))
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", "uv run worker.py")] + logs("report", "work", 7), 27, WORKT, fade(3))
o.append(t2.html())
yy = t2.top + t2.h + 34
for k, (t_, d_, c_) in enumerate((("기다리는 중", "줄에 서 있어요", OR), ("하는 중", "작업자가 꺼냈어요", WK), ("끝", "result에 결과가 있어요", SRV), ("실패", "result에 이유가 있어요", RED))):
    x_ = 96 + k * 440
    o.append(f'<div{rise(4)} style="position:absolute;left:{x_}px;top:{yy}px;width:408px;height:124px;box-sizing:border-box;border-top:6px solid {c_};background:#FFFFFF;border-radius:0 0 14px 14px"></div>')
    o.append(p(f"position:absolute;left:{x_ + 24}px;top:{yy + 18}px;font-size:31px;font-weight:900;color:{c_}", t_, fade(4)))
    o.append(p(f"position:absolute;left:{x_ + 24}px;top:{yy + 70}px;font-size:25px;color:{INK}", d_, fade(4)))
o.append(why("작업자는 서버와 다른 프로그램이라, 계산을 오래 해도 서버의 일꾼을 붙들지 않아요.", 5))
W("poll", o, "작업자를 켜고 바로 물어보면 하는 중이고, 몇 초 뒤에 물어보면 끝과 결과가 나와요. 그 사이에 상품 목록을 열어도 0.0몇 초예요. 15강에서는 계산이 서버를 막지 않게 def와 프로세스로 나눴어요. 이번에는 아예 다른 프로그램이 맡아요. 원하면 작업자를 다른 컴퓨터에서 켤 수도 있어요. 다만 컴퓨터 한 대에서 함께 돌면 CPU는 나눠 써요. 작업자는 지점 네 곳을 차례로 계산해서, 프로세스 네 개로 나눈 15강보다 계산은 더 오래 걸려요. 기다리는 사람이 없으니 괜찮아요. result는 글자로 저장돼서 큰따옴표 안에 목록이 들어 있어요. 상태는 이 네 가지뿐이에요." + REALN)

# =====================================================================================================================
# Part 6: the worker dies
# =====================================================================================================================
P6 = "6. 작업자가 갑자기 꺼지면"
D_ = SC["die"]
DJ = int(re.search(r"jobs/(\d+)", D_[3]["cmd"]).group(1))
o = [sec("die")] + head(P6, "일하던 작업자를 끄면 작업이 하는 중에 멈춰 있어요")
t1 = T(96, 192, 1728, cmdrows("die", 0) + [("cmd", D_[1]["cmd"]), ("err", clean(D_[1]["out"]))] + cmdrows("die", 2) + cmdrows("die", 3), 26, ASKT)
o.append(t1.html())
o.append(t1.mark(1, t1.find("crash.py"), "crash.py worker.py", RED))
o.append(tag(t1.xs(t1.find("crash.py"), t1.lines[t1.find("crash.py")][1]) + 40, t1.y(t1.find("crash.py")), "메일을 만드는 2초 안에 꺼요", lt(RED), 1, 26))
k_ = t1.find("LRANGE") + 1
o.append(tag(t1.xs(k_, t1.lines[k_][1]) + 30, t1.y(k_), "하는 중인 줄에 번호가 남았어요", lt(WK), 2, 26))
o.append(t1.box(3, len(t1.lines) - 1, "하는 중", RED))
t2 = T(96, t1.top + t1.h + 22, 844, [("cmd", "uv run worker.py")] + logs("die", "work", 4), 26, WORKT + " (다시 켬)", fade(4))
o.append(t2.html())
o.append(note_box(980, t2.top + 14, 844, b("다시 켜도 조용해요", RED) + "<br>작업자는 " + b("기다리는 줄", DB) + "만 봐요. 하는 중인 줄에 남은 번호는 아무도 꺼내지 않아요", RED, 4, 29))
o.append(note_box(96, t2.top + t2.h + 34, 1728, b("사라지지는 않았어요. ", SRV) + "BLMOVE가 옮겨 둔 덕분에 무엇을 하다 멈췄는지 알 수 있어요. 이제 되돌려 놓기만 하면 돼요.", SRV, 5, 32))
W("die", o, "주문을 넣고 곧바로 작업자를 갑자기 껐어요. 번호가 기다리는 줄에서는 빠졌고 하는 중인 줄에 남았어요. 상태도 하는 중 그대로예요. 메일은 만들다가 끊겨서 나가지 않았어요. 작업자를 다시 켜도 기다리는 줄이 비어 있으니 아무 일도 하지 않아요. 고객은 영수증을 영영 못 받아요. 그래도 2파트와는 달라요. 그때는 할 일이 통째로 사라졌지만, 지금은 번호와 내용이 Redis에 남아 있어요. BLMOVE가 아니라 그냥 꺼내기만 하는 명령을 썼다면 이 번호도 사라졌을 거예요." + REALN)

o = [sec("back")] + head(P6, "켤 때마다 하다 만 작업을 기다리는 줄로 되돌려요")
a_ = next(k for k, l in enumerate(WRK) if l.startswith("def bring_back"))
ed = part(WRK, a_ + 1, a_ + 8, w=1060, fs=26, fname="worker.py")
o.append(ed.html())
o.append(ed.lsp(1, 0, 3, WK)); o.append(ed.lsp(2, ed.find("    bring_back()"), 1, SRV)); o.append(lspot_off(3))
o.append(note_box(1210, 206, 614, m("lmove", WK) + "<br>BLMOVE에서 기다리기를 뺀 명령이에요. 하는 중인 줄에서 꺼내 기다리는 줄에 다시 세워요", WK, 1, 28))
o.append(note_box(1210, 390, 614, "양쪽 모두 " + m('"RIGHT"', WK) + "라서 " + b("맨 앞자리", WK) + "로 돌아가요. 줄이 빌 때까지 되풀이해요", WK, 1, 28))
bk = SC["back"]
t1 = T(96, ed.top + ed.h + 24, 1060, [("cmd", "uv run worker.py")] + logs("back", "work", 0), 26, WORKT, fade(3))
o.append(t1.html())
o.append(t1.under(3, 1, "다시 줄에 세웠어요", OR))
t2 = T(1190, t1.top, 634, logs("back", "mail", 0), 22, MAILT, fade(4), min_fs=16)
o.append(t2.html())
t3 = T(96, t1.top + t1.h + 22, 1728, cmdrows("back", 1), 26, ASKT, fade(4))
o.append(t3.html())
o.append(t3.box(4, 1, "끝", SRV))
W("back", o, "작업자가 켜질 때 하는 중인 줄에 남은 번호를 기다리는 줄로 되돌려요. 방금 켜진 작업자가 일하던 중일 수는 없으니, 거기 남아 있는 것은 모두 지난번에 하다 만 일이에요. lmove는 옮길 것이 있으면 번호를, 없으면 None을 돌려줘요. while은 None이 나오면 멈춰요. 오른쪽 끝으로 넣는 까닭은 작업자가 오른쪽부터 꺼내기 때문이에요. 오래 기다린 일을 먼저 하게 돼요. 다시 켰더니 멈춰 있던 작업이 끝까지 갔고 메일도 나갔어요. 이 방법은 작업자가 하나라고 생각하고 만든 거예요. 둘이면 어떻게 되는지 7파트에서 봐요." + REALN)

B3 = SC["back3"]
o = [sec("count")] + head(P6, "세 건을 넣고 작업자를 꺼도 메일 세 통이 모두 가요")
rows = [("cmd", B3[0]["cmd"])] + [("out", l) for l in clean(B3[0]["out"]).split("\n")] + [("cmd", B3[1]["cmd"]), ("err", clean(B3[1]["out"]))]
t1 = T(96, 192, 1728, rows, 24, ASKT)
o.append(t1.html())
t2 = T(96, t1.top + t1.h + 22, 850, [("cmd", "uv run worker.py")] + logs("back3", "work", 2), 23, WORKT + " (다시 켬)", fade(1))
t3 = T(974, t2.top, 850, logs("back3", "mail", 1, 2), 23, MAILT, fade(1))
o.append(t2.html()); o.append(t3.html())
yy = max(t2.top + t2.h, t3.top + t3.h) + 28
o.append(table(96, yy, 1728, [("서버나 작업자를 갑자기 껐을 때", 700), ("저장된 주문", 300), ("나간 메일", 300), ("할 일을 적은 곳", 428)],
               [["BackgroundTasks (2파트)", "3건", "0통", "서버의 메모리"], ["작업 큐와 작업자", "3건", "3통", "Redis"]], 30, 72, attrs=STAGGER(2, 160), colors={(0, 2): RED, (1, 2): SRV}))
W("count", o, "2파트와 똑같이 주문 세 건을 넣고 갑자기 껐는데, 이번에는 메일 세 통이 모두 나갔어요. 첫 메일은 만들다가 끊겼고 나머지 둘은 줄에서 기다리는 중이었어요. 작업자를 다시 켜니 하다 만 것을 먼저 되돌리고 셋을 차례로 끝냈어요. 메일 서버의 첫 줄은 끊긴 메일이에요. 할 일을 어디에 적었는지만 달라졌는데 결과가 0통과 3통으로 갈렸어요. 쇼핑몰 서버를 꺼도 마찬가지로 줄은 남아요." + REALN)

TW, KY = SC["twice"], SC["key"]
o = [sec("twice")] + head(P6, "되살린 작업은 두 번 할 수 있어요. 메일이 두 통 갔어요")
t1 = T(96, 192, 1060, [("cmd", "uv run mail_server.py 8")] + [("out", clean(SC["mail_on"][0]["out"]))] + logs("twice", "mail", 1, 2), 26, MAILT)
o.append(t1.html())
o.append(tag(t1.xs(2, t1.lines[2][1]) + 24, t1.y(2), "처음", lt(OR), 1, 25)); o.append(tag(t1.xs(3, t1.lines[3][1]) + 24, t1.y(3), "되살린 뒤", lt(RED), 3, 25))
o.append(note_box(1210, 206, 614, m("mail_server.py 8", OR) + "<br>메일을 보낸 뒤에도 6초가 더 지나야 답해요. 그 사이에 작업자를 꺼요", OR, 1, 28))
L = Line(96, 480, 1660, 12, 2, labw=330, rowh=118, tick=2)
o.append(L.grid())
o.append(L.name(0, "메일 회사", OR)); o.append(L.name(1, "작업자", WK))
o.append(L.bar(0, 0, 2, "#D9A860", "만들기", 1)); o.append(L.bar(0, 2.05, 3.95, OR, "보냈어요", 1))
o.append(L.bar(1, 0, 3, WK, "답 기다리기", 1))
o.append(L.bar(1, 3, 4, "#2B2F38", "꺼짐", 2, size=23))
o.append(L.bar(1, 4, 12, WK, "되살린 작업을 처음부터 다시", 3))
o.append(L.bar(0, 4, 6, "#D9A860", "만들기", 3)); o.append(L.bar(0, 6.05, 12, RED, "또 보냈어요", 3))
o.append(note_box(96, 800, 1728, b("작업자는 메일이 나갔는지 몰라요. ", RED) + "답을 받기 전에 꺼졌으니 하다 만 일로 보고 처음부터 다시 해요. 10강에서 답을 못 받은 고객이 주문을 다시 보낸 것과 같아요.", RED, 4, 31))
o.append(why("작업 큐는 사라지지 않게 하는 대신, 같은 일이 두 번 될 수 있다고 보고 만들어요.", 5))
W("twice", o, "이번에는 메일이 나간 다음, 답을 받기 전에 작업자를 껐어요. 다시 켰더니 같은 주문의 영수증이 한 통 더 갔어요. 손으로 끄기 쉽게 메일 서버를 mail_server.py 8로 켜서, 보낸 뒤 6초가 더 지나야 답하게 했어요. 작업자가 아는 것은 답을 못 받았다는 사실뿐이에요. 메일이 나갔는지, 안 나갔는지는 알 수 없어요. 안 보낸 것으로 치면 두 번 갈 수 있고, 보낸 것으로 치면 아예 안 갈 수 있어요. 영수증이라면 두 번 가는 쪽이 낫고, 대신 두 번 가도 한 번만 처리되게 만들어요. 막대는 순서를 보여 주는 설명용 그림이에요. 3초에 끄고 4초에 다시 켰다고 보고 그렸어요." + REALN)

o = [sec("key")] + head(P6, "10강의 멱등 키를 붙이면 메일은 한 번만 나가요")
a_ = next(k for k, l in enumerate(RCP) if l.startswith("    res = httpx2.post"))
ed = part(RCP, a_ + 1, a_ + 6, w=1060, fs=27, fname="receipt.py")
o.append(ed.html())
k_ = ed.find("Idempotency-Key")
o.append(ed.lsp(1, k_, 1, SRV))
o.append(lspot_off(2))
o.append(note_box(1210, 206, 614, m("receipt-85".replace("85", str(oid("key"))), SRV) + "<br>같은 주문이면 몇 번을 다시 해도 키가 같아요. 새로 만드는 값이 아니라 " + b("주문 번호", SRV) + "로 정해요", SRV, 1, 28))
o.append(note_box(1210, 396, 614, b("판단은 메일 회사가 해요", OR) + "<br>키를 기억해 두고 같은 키가 또 오면 보내지 않아요", OR, 2, 28))
t1 = T(96, ed.top + ed.h + 26, 844, logs("key", "mail", 1, 2), 25, MAILT, fade(2))
o.append(t1.html())
o.append(t1.mark(2, 1, "이미 보낸 메일이에요", OR))
t2 = T(980, t1.top, 844, [("cmd", "uv run worker.py")] + logs("key", "work", 2), 25, WORKT, fade(2))
o.append(t2.html())
yy = t2.top + t2.h + 30
o.append(note_box(96, yy, 1728, b("메일 회사가 키를 받아 줄 때만 통해요. ", RED) + "없다면 보낸 주문 번호를 우리 데이터베이스에 적어 두고 먼저 확인해요. 그래도 적기 전에 꺼지는 틈은 남아요.", RED, 3, 30))
o.append(caption(yy + 130, "receipt.py를 고친 뒤에는 작업자를 껐다 켜요. 저장만으로는 바뀌지 않아요", 4, color=WK, size=31))
W("key", o, "headers 한 줄을 더했더니, 작업은 두 번 돌았는데 메일은 한 번만 나갔어요. 메일 서버가 이미 보낸 메일이에요라고 답하고 넘어갔어요. Idempotency-Key는 10강에서 주문이 두 번 저장되지 않게 쓴 헤더예요. 그때는 우리가 키를 받는 쪽이었고 지금은 보내는 쪽이에요. 키를 uuid처럼 매번 새로 만들면 되살린 작업이 다른 키를 보내서 소용이 없어요. 주문 번호처럼 다시 해도 같은 값으로 만들어요. 결제나 메일 회사들의 API에는 이런 키를 받는 곳이 많은데, 이름과 기억해 주는 기간은 회사마다 달라서 문서를 확인해야 해요. 매출 보고서처럼 여러 번 계산해도 결과가 같은 일은 키가 없어도 돼요." + REALN)

# =====================================================================================================================
# Part 7: in real life
# =====================================================================================================================
P7 = "7. 실제 상황"
T2 = SC["two"]
o = [sec("two")] + head(P7, "이 코드로 작업자를 두 개 켜면 같은 일을 또 해요")
t1 = T(96, 196, 844, [("cmd", "uv run worker.py"), ("dim", "(위쪽 화면은 줄였어요)")] + logs("two", "work", 1), 22, "4번 터미널 · 첫째 작업자", soft=False, min_fs=15)
t2 = T(980, 196, 844, [("cmd", "uv run worker.py")] + logs("two", "work2", 1), 22, "새 터미널 · 둘째 작업자", fade(1), soft=False, min_fs=15)
o.append(t1.html()); o.append(t2.html())
o.append(t2.mark(1, 1, "하다 만 작업을 다시 줄에 세웠어요", RED))
yy = max(t1.top + t1.h, t2.top + t2.h) + 34
o.append(note_box(96, yy, 844, b("첫째가 하는 중이었어요", WK) + "<br>보고서를 계산하던 번호가 하는 중인 줄에 있었어요", WK, 2, 29))
o.append(note_box(980, yy, 844, b("둘째는 하다 만 일로 착각했어요", RED) + "<br>켜지면서 그 번호를 되돌리고 처음부터 다시 계산했어요", RED, 2, 29))
o.append(p(f"position:absolute;left:96px;top:{yy + 150}px;font-size:30px;font-weight:700;color:{INK}", "작업자를 여러 개 켜려면", fade(3)))
o.append(table(96, yy + 196, 1728, [("필요한 것", 640), ("까닭", 1088)], [["작업자마다 하는 중인 줄을 따로", "남의 일과 내가 하다 만 일을 나눌 수 있어요"], ["살아 있다는 표시와 제한 시간", "꺼진 작업자의 일만 골라 되살려요"]], 29, 74, attrs=STAGGER(3, 130), colors={(0, 0): WK, (1, 0): WK}))
o.append(caption(910, "여기부터는 직접 만들기보다 이미 만들어진 도구를 쓰는 편이 나아요", 4, size=33))
W("two", o, "오늘 만든 bring_back은 작업자가 하나일 때만 맞아요. 첫째 작업자가 보고서를 계산하는 중에 둘째를 켰더니, 같은 번호가 두 작업자의 화면에 모두 끝으로 찍혔어요. 둘째는 켜지면서 하는 중인 줄에 있는 것을 모두 되돌리니까, 첫째가 멀쩡히 하고 있는 일까지 가져와요. 보고서는 두 번 계산해도 결과가 같아서 시간만 버렸어요. 영수증이라면 멱등 키가 막아 줘요. 여러 작업자가 필요해지면 작업자마다 줄을 나누고, 살아 있다는 표시를 남기고, 표시가 끊긴 작업자의 일만 되살려야 해요. 그쯤이면 뒤에 나올 RQ나 Celery를 쓰는 편이 나아요." + REALN)

NR = SC["no_redis"]
o = [sec("gap")] + head(P7, "주문은 저장됐는데 줄에 못 적는 틈이 남아요")
t1 = T(96, 192, 1728, [("cmd", NR[0]["cmd"]), ("out", clean(NR[0]["out"]))] + [r for r in cmdrows("no_redis", 1) if r[1].strip()], 26, ASKT)
o.append(t1.html())
o.append(t1.box(1, t1.find("201"), "201 Created", SRV))
t2 = S_(96, t1.top + t1.h + 20, 1728, [f"(위쪽 {len(NR[1]['api']) - 1}줄은 줄였어요)", NR[1]["api"][-1]], 25, SHOP, fade(2))
o.append(t2.html())
o.append(t2.under(2, 1, "ConnectionError", RED))
t3 = T(96, t2.top + t2.h + 20, 844, [("cmd", NR[2]["cmd"]), ("out", clean(NR[2]["out"])), ("cmd", NR[3]["cmd"]), ("dim", "(비어 있어요)")], 25, ASKT, fade(3))
o.append(t3.html())
o.append(note_box(980, t3.top + 4, 844, b("주문은 있고 할 일은 없어요", RED) + "<br>Redis가 꺼졌거나, 저장한 직후에 서버가 꺼지면 이렇게 돼요", RED, 3, 28))
o.append(note_box(980, t3.top + 124, 844, b("찾아서 메우기", SRV) + "<br>주문 표에 영수증을 보냈는지 적는 칸을 두고, 안 보낸 주문을 다시 줄에 세워요", SRV, 4, 28))
W("gap", o, "주문은 PostgreSQL에, 할 일은 Redis에 적으니 둘 가운데 하나만 적히는 순간이 생겨요. Redis를 끄고 주문하면 고객은 201을 받지만 서버 화면에는 ConnectionError가 찍히고, Redis를 다시 켜도 줄은 비어 있어요. Redis를 끄면 켜 둔 작업자도 함께 꺼져요. Redis를 켠 뒤 uv run worker.py로 다시 켜요. POST /reports는 줄에 적어야 답할 수 있어서 그동안 500이에요. 이 영수증은 아무도 보내지 않아요. 완전히 막으려면 할 일도 주문과 같은 트랜잭션으로 PostgreSQL에 적는 방법을 써요. 이름은 outbox예요. 오늘 코드에는 넣지 않았어요. 작은 서비스라면 주문 표에 보냈는지 적는 칸을 두고, 안 보낸 주문을 찾아 다시 세우는 것부터 해도 돼요. 멱등 키가 있으니 실수로 두 번 세워도 메일은 한 번만 가요." + CURLN + REALN)

TJ = F["s208/test_jobs.py"]
o = [sec("tests")] + head(P7, "테스트에서는 작업자를 한 번만 돌려 봐요")
a_ = next(k for k, l in enumerate(TJ) if l.startswith("def test_report_runs_later"))
z_ = next(k for k, l in enumerate(TJ) if k > a_ and l.startswith("def test_half_done"))
e1 = part(TJ, a_ + 1, z_ - 2, y=190, w=1130, fs=23, fname="test_jobs.py")
o.append(e1.html())
o.append(e1.lsp(1, e1.find("ORDER_COUNTS"), 1, CALC)); o.append(e1.lsp(2, e1.find("work_once"), 1, WK)); o.append(e1.lsp(3, e1.find('("끝"'), 1, SRV)); o.append(lspot_off(4))
o.append(note_box(1280, 200, 544, b("작은 숫자로 바꿔요", CALC) + "<br>2천만 대신 4로 바꿔서 바로 끝나요", CALC, 1, 28))
o.append(note_box(1280, 350, 544, m("worker.work_once()", WK) + "<br>되풀이하지 않고 하나만 꺼내서 처리해요. 작업자를 따로 켤 필요가 없어요", WK, 2, 28))
tn = [re.sub(r"\s+\[.*", "", l) for l in tlines("t_new") if "PASSED" in l]
t1 = T(96, e1.top + e1.h + 22, 1130, [("cmd", "uv run pytest")] + trows([tlines("t_all")[-1].strip("= ")]), 26, ASKT, fade(4))
o.append(t1.html())
o.append(note_box(1280, 580, 544, b("Redis는 1번 칸을 써요", DB) + "<br>" + m("conftest.py", DB) + "가 줄을 비우고 시작해서, 쓰던 작업은 건드리지 않아요", DB, 4, 28))
KT = ["보고서는 나중에 끝나요", "하다 만 작업은 되돌아와요", "주문하면 영수증 작업이 생겨요", "실패하면 이유가 남아요", "없는 번호는 404예요"]
o.append(p(f"position:absolute;left:96px;top:{t1.top + t1.h + 24}px;width:1728px;font-size:28px;font-weight:700;color:{INK}", "test_jobs.py가 지키는 약속 다섯 가지", fade(5)))
o.append(f'<div{STAGGER(5, 80)} style="position:absolute;left:96px;top:{t1.top + t1.h + 76}px;width:1728px;display:flex;flex-direction:row;flex-wrap:wrap;gap:14px">' + "".join(p(f"padding:10px 20px;border-radius:10px;background:#FFFFFF;border:2px solid {LINE};font-size:26px;color:{INK};white-space:nowrap", t_) for t_ in KT) + '</div>')
W("tests", o, "작업자의 되풀이를 while이 아니라 work_once 함수로 떼어 둔 덕분에 테스트가 쉬워요. 보고서를 부탁하고, 상태가 기다리는 중인지 보고, work_once를 한 번 부르고, 다시 상태를 봐요. 진짜 작업자 프로그램은 켜지 않아요. ORDER_COUNTS는 작은 숫자로 바꿔서 계산이 바로 끝나요. 하다 만 작업을 확인할 때는 번호를 하는 중인 줄로 직접 옮겨 놓고 bring_back을 불러요. 영수증은 send_receipt를 가짜로 바꿔서 메일 서버 없이 확인해요. 테스트는 Redis의 1번 칸을 써요. 시작할 때 칸을 비우기 때문에 0번을 썼다면 쌓여 있던 작업이 지워져요. 이번 강의에서 46개가 됐어요." + TESTN)

m1, m2 = tlines("t_m_order"), tlines("t_m_try")
fl = lambda ls: [l if tw(l, 24) < 1620 else l[:108] + "…" for l in ls if l.startswith("FAILED")]
o = [sec("mutate")] + head(P7, "한 줄을 지우면 어느 약속이 깨졌는지 바로 보여요")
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
W("mutate", o, "주문에서 할 일을 적는 줄을 지우면 test_order_leaves_receipt_job 하나가 실패해요. 주문의 답은 201 그대로라서, 이 테스트가 없으면 영수증이 안 가는 것을 고객이 먼저 알게 돼요. 작업자의 try와 except를 지우면 test_failed_job_keeps_reason이 실패해요. 평소에는 멀쩡하다가 메일 회사가 멈춘 날 작업자까지 꺼지는 실수예요. 뒤에서 도는 일은 화면에 잘 안 보여서 테스트로 적어 두는 편이 도움이 돼요. 확인한 뒤에는 되돌려요." + TESTN)

o = [sec("tools")] + head(P7, "작업자가 여럿이면 RQ나 Celery를 골라요")
CMP = [["줄을 두는 곳", "Redis", "Redis나 Valkey", "RabbitMQ나 Redis"], ["실패하면 다시 하기", "없어요", "Retry(max=3)", "retry와 쉬는 시간"], ["하다가 꺼진 작업", "켤 때 되돌려요", "실패 목록으로 옮겨요", "설정(acks_late)을 켜면 다시 해요"],
       ["작업자 여러 개", "두 번 할 수 있어요", "돼요", "돼요"], ["정한 시각에 하기", "없어요", "돼요", "돼요"], ["Windows에서", "따로 막는 것은 없어요", "SimpleWorker만", "지원하지 않아요"], ["배울 양", "파일 두 개, 60줄쯤", "적어요", "많아요"]]
o.append(table(96, 190, 1728, [("", 330), ("오늘 만든 것", 400), ("RQ 3.1.0", 440), ("Celery 5.7.0", 558)], [[e(c) for c in r] for r in CMP], 28, 80, attrs=STAGGER(1, 90), colors={(k, 0): SUB for k in range(7)} | {(1, 1): RED, (3, 1): RED, (4, 1): RED, (5, 3): RED, (5, 2): OR}))
o.append(note_box(96, 850, 1728, b("이름은 달라도 모양은 같아요. ", RC) + "줄에 적는 쪽과 꺼내서 하는 작업자가 있고, 두 번 할 수 있으니 멱등하게 만들어요.", RC, 2, 31))
o.append(why("직접 만들어 보면, 도구의 설정 이름이 무엇을 막으려는 것인지 읽혀요.", 3))
W("tools", o, "작업자를 여럿 켜거나 다시 하기가 필요해지면 만들어진 도구를 써요. RQ는 Redis만 쓰고 배울 것이 적어서 작은 팀이 시작하기 좋아요. Celery는 기능이 훨씬 많고 RabbitMQ도 쓸 수 있는데 설정도 많아요. 하다가 꺼진 작업을 다루는 방식이 서로 달라요. RQ 문서는 다른 작업자가 그 작업을 실패 목록으로 옮긴다고 적어요. Celery는 기본으로는 시작하기 직전에 받았다고 알려서, 하다가 꺼지면 다시 하지 않아요. acks_late를 켜면 끝난 뒤에 알리고, 작업만 맡은 프로세스가 죽는 경우까지 다시 하려면 설정이 하나 더 있어요. Celery 문서는 Windows를 지원하지 않는다고 적고, RQ는 Windows에서 SimpleWorker를 쓰라고 해요. 두 도구는 직접 돌려 보지 않았고, 2026년 12월 28일에 각 공식 문서와 PyPI에서 확인한 내용이에요.")

o = [sec("left")] + head(P7, "오늘 코드에 아직 남아 있는 일이에요")
LF = [["메일 회사가 5분쯤 멈춰요", "그동안의 작업이 모두 실패로 남아요", "몇 번, 얼마나 쉬었다 다시 할지 정하기 (10강)"],
      ["할 때마다 작업자를 꺼뜨리는 작업", "켜고, 되살리고, 또 꺼지기를 되풀이해요", "되살린 횟수를 세고 몇 번 넘으면 빼 두기"],
      ["작업자가 꺼진 것을 아무도 몰라요", "줄만 길어지고 주문은 멀쩡해 보여요", "LLEN jobs:waiting으로 줄 길이 보기"],
      ["Redis가 갑자기 꺼져요", "디스크에 적기 전의 작업이 사라져요", "redis-server --appendonly yes로 켜기"],
      ["서버를 새로 올릴 때마다 꺼야 해요", "요청을 처리하던 중일 수 있어요", "하던 일을 마치고 꺼지기 (19강)"]]
o.append(table(96, 196, 1728, [("이런 때", 560), ("지금은", 560), ("해야 할 일", 608)], [[e(c) for c in r] for r in LF], 29, 98, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(5)}))
o.append(note_box(96, 800, 1728, b("되살리기는 좋은 작업만 있다고 믿어요. ", RED) + "메모리를 다 써 버리는 보고서처럼 작업자를 통째로 꺼뜨리는 일은 except로 잡히지 않아서, 되살릴 때마다 또 꺼져요.", RED, 2, 31))
W("left", o, "오늘 코드는 쇼핑몰 하나와 작업자 하나에 맞춘 크기예요. 실패한 작업을 저절로 다시 하지 않고, 되살린 횟수도 세지 않아요. except는 파이썬의 오류를 잡지만, 메모리가 모자라 운영체제가 프로그램을 끄는 일은 잡지 못해요. 그런 작업은 켤 때마다 되살아나서 또 작업자를 꺼뜨려요. 횟수를 세다가 세 번쯤 넘으면 다른 줄에 빼 두는 방법을 많이 써요. 작업자가 꺼져 있어도 주문은 201로 잘 들어가서 늦게 알아채기 쉬워요. 줄의 길이는 redis-cli의 LLEN jobs:waiting으로 볼 수 있어요. Redis도 갑자기 꺼질 수 있어요. 처음 설정으로는 가끔만 디스크에 적어요. 줄에 작업을 넣고 곧바로 Redis를 갑자기 껐다 켜 보니 줄이 비었어요. appendonly를 켜고 같은 일을 하니 그대로 남았어요. 켜는 법은 docker run의 redis:8 뒤에 redis-server --appendonly yes를 붙이는 거예요. 하나도 잃으면 안 되면 할 일을 PostgreSQL에도 함께 적어요. 하던 일을 마치고 꺼지게 하는 것은 19강 배포 준비에서 배워요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("상태가 계속 '기다리는 중'이에요", "작업자가 꺼져 있어요", "uv run worker.py"),
       ("고쳤는데 결과가 그대로예요", "작업자는 저장해도 다시 안 켜져요", "Ctrl+C로 끄고 다시 켜기"),
       ("Timeout reading from localhost:6379", "기다릴 시간이 0이거나 5초 이상이에요", "blmove(WAITING, WORKING, 1, …)"),
       ("'NoneType' object is not subscriptable", "저장되기 전에 주문을 읽었어요", 'Depends(get_conn, scope="function")'),
       ("[Errno 111] Connection refused", "메일 서버가 꺼져 있어요", "uv run mail_server.py"),
       ("상태가 계속 '하는 중'이에요", "하다가 꺼진 작업이에요", "bring_back이 있는 worker.py 다시 켜기"),
       ("답이 3초 걸려요", "add_task에 괄호를 붙여 불렀어요", 'add_task(send_receipt, saved["id"])')]
o.append(table(96, 196, 1728, [("보이는 것", 620), ("원인", 530), ("해결", 578)], [[e(c) for c in r] for r in TRB], 25, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 만난 장면을 한 표에 모았어요. 위의 두 줄이 가장 흔해요. 작업자를 안 켰거나, 코드를 고치고 작업자를 다시 안 켠 경우예요. 주문의 답은 어느 쪽이든 잘 나가서, 3번 터미널만 보면 문제를 못 찾아요. 4번 터미널과 job:번호의 상태를 같이 봐요. Connection refused 앞의 숫자는 Mac에서 61, Windows에서 10061로 보여요. NoneType 오류는 쇼핑몰 서버의 터미널에, 작업자 안에서 났다면 작업의 result에 남아요.")

o = [sec("recap")] + head(PW_, "답은 바로, 일은 줄에 적고 작업자가 해요")
RCP_ = [("답에 꼭 필요한 일", "주문 저장", "함수 안에서 바로", "답이 곧 결과예요"), ("짧고 사라져도 되는 일", "방문 기록", "BackgroundTasks", f"{tw_:.1f}초에서 {tb_:.2f}초"),
        ("꼭 해야 하는 일", "영수증 메일", "작업 큐 + 작업자", "꺼도 3건 모두 갔어요"), ("오래 걸리는 일", "매출 보고서", "202 + /jobs/번호", f"{old_:.1f}초에서 {new_:.2f}초"), ("두 번 할 수 있는 일", "되살린 메일", "Idempotency-Key", "메일은 한 통")]
o.append(table(96, 196, 1728, [("이런 일은", 440), ("오늘의 예", 320), ("이렇게", 500), ("오늘 본 것", 468)], [[e(c) for c in r] for r in RCP_], 29, 94, attrs=STAGGER(1, 100), colors={(0, 2): SRV, (1, 2): PUR, (2, 2): WK, (3, 2): TEAL, (4, 2): OR}))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:770px;width:1728px;height:180px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "실패한 작업을 다시 줄에 세우는 POST /jobs/{번호}/retry를 만들어 보세요. 실패가 아닌 작업이면 409를 보내요. 테스트를 먼저 적고 시작해요.") + '</div>')
W("recap", o, "고객에게 지금 필요한 것만 하고 답한 다음, 나머지는 일의 성격에 따라 맡길 곳을 골라요. 사라져도 되면 BackgroundTasks, 꼭 해야 하면 줄에 적고 작업자에게 맡겨요. 오래 걸리면 202와 확인할 주소를 줘요. 작업 큐는 일이 사라지지 않게 해 주는 대신 두 번 할 수 있어서, 두 번 해도 괜찮게 만드는 것까지가 한 묶음이에요. 혼자 해 볼 거리는 실패한 작업을 다시 세우는 주소예요. jobs.py에 상태를 기다리는 중으로 바꾸고 lpush하는 함수를 하나 더하면 돼요. 409는 지금 상태와 맞지 않는 요청이라는 뜻이에요. 다음 19강에서는 이 서버를 세상에 내놓기 전에 손볼 것을 배워요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "고객이 영수증을 기다려요", "wait", "line"), ("Search", PUR, "답부터 하고 나중에 보내기", "bg", "enough"),
         ("Link", DB, "할 일을 Redis에 적어 두기", "idea", "peek"), ("Settings", MAG, "작업자가 하나씩 처리하기", "worker", "failed"),
         ("Star", TEAL, "접수하고 나중에 알려 주기", "accept", "poll"), ("Code", RED, "작업자가 갑자기 꺼지면", "die", "key"),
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 막힐 때 보는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("주문 하나에 3초가 걸리는 장면에서 시작해요. 2파트에서 답을 먼저 보내는 방법을 배우고, 서버를 갑자기 꺼서 메일이 사라지는 것을 봐요. 3파트와 4파트에서는 할 일을 Redis에 적고 작업자가 꺼내서 하게 만들어요. 5파트는 오래 걸리는 보고서예요. 접수 번호를 주고 상태를 물어보게 해요. 6파트에서는 작업자를 일부러 꺼 보고, 하다 만 일을 되살리고, 메일이 두 번 가는 것을 막아요. 7파트는 작업자가 여럿일 때와 Redis가 꺼졌을 때, 테스트, 이미 만들어진 도구예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T07:30:00Z"}, "lists": "js", "title": "오래 걸리는 일 맡기기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
