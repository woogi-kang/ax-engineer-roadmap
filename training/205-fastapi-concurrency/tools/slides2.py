# Slides of FastAPI 15강, part 5 to the end. Run through gen.py after slides1.py.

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


# =====================================================================================================================
# Part 5: computing
# =====================================================================================================================
P5 = "5. 계산은 프로세스로 나누기"
rb, rt, rp = secs("r_block", 0), secs("r_thread", 0), secs("r_process", 0)
ASKS = SC["r_block"][0]["cmd"]
RB = F["r/block"]
o = [sec("block")] + head(P5, "매출을 더하는 3초 동안 고객이 모두 멈춰요")
ed = PYED(96, 190, 880, SALES, 1, len(SALES), 26, fname="sales.py")
o.append(ed.html())
a_, z_ = rng(RB, "@router.get")
e2 = PYED(1000, 190, 824, RB, a_, z_, 25, fname="report.py")
o.append(e2.html())
o.append(e2.boxw(2, 1, "async def", RED))
o.append(ed.tint(1, ed.find("for number"), 2, CALC, 0.28))
o.append(tag(ed.end(ed.find("total +=")) + 24, ed.cy(ed.find("total +=")), "2천만 번", lt(MAG), 1, 26))
o.append(note_box(1000, e2.top + e2.h + 30, 824, "관리자가 지점 네 곳의 매출을 처음부터 다시 더해요. 쉬는 틈 없이 " + b("계산만", CALC) + " 해요", CALC, 1, 28))
t1 = T(96, max(ed.top + ed.h, e2.top + e2.h + 130) + 28, 1100, ask_rows("r_block", 0), 30, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(t1.box(3, 2, SC["r_block"][0]["out"].split()[-1], RED))
o.append(big(1260, t1.top, 564, f"{rb[1]:.1f}", "초", "상품 목록을 연 고객이 기다린 시간", RED, 3))
o.append(caption(t1.top + t1.h + 46, "비켜 줄 곳이 없어요. 기다리는 일이 아니라서 " + m("await", CLI) + "를 붙일 자리도 없어요", 4, size=34))
W("block", o, "이번에는 기다리는 일이 아니라 계산하는 일이에요. 관리자가 지점 네 곳의 매출을 처음부터 다시 더하면 3초 넘게 걸리고, 그동안 상품 목록도 멈춰요. sales.py의 total_sales는 주문 번호를 하나씩 돌며 값을 더해요. 지점마다 2천만 번이에요. 수업에서 재려고 일부러 크게 잡은 연습용 숫자예요. 실제 매출 합계라면 SQL의 SUM이 훨씬 빠르고 맞는 방법이에요. 여기서는 사진 줄이기나 압축처럼 파이썬이 직접 오래 일해야 하는 계산을 대신해요. 관리자만 보는 주소라 토큰이 필요하고, ask.py는 TOKEN에 든 값을 헤더에 붙여 줘요. BOSS는 13강처럼 로그인해서 받은 토큰이에요." + REALN + TIMEN)

o = [sec("thread")] + head(P5, "def로 바꾸면 상품 목록은 열리지만, 계산은 그대로 3초예요")
t1 = T(96, 200, 830, ask_rows("r_block", 0), 24, "async def일 때")
t2 = T(994, 200, 830, ask_rows("r_thread", 0), 24, "def일 때", fade(1))
o.append(t1.html()); o.append(t2.html())
i_ = [k for k, (_, l) in enumerate(t2.lines) if l.startswith("/products")][-1]
o.append(t2.box(1, i_, SC["r_thread"][0]["out"].split()[-1], SRV))
o.append(t2.box(2, i_ - 1, f"{rt[0]:.1f}초", RED))
L = Line(96, 500, 1660, 4, 4, labw=430, rowh=84)
o.append(L.grid())
for k, (nm, sb, v, c, ghost, od) in enumerate((("매출", "async def", rb[0], CALC, False, None), ("상품 목록", "async def", rb[1], None, True, None), ("매출", "def", rt[0], CALC, False, 2), ("상품 목록", "def", rt[1], SRV, False, 1))):
    o.append(L.name(k, f'{nm} <span style="font-family:{MONO};font-size:25px;color:{RED if sb.startswith("async") else SRV}">{sb}</span>', INK))
    a = 0 if nm == "매출" else 0.1
    o.append(L.bar(k, a, a + v, c or CALC, "계산" if nm == "매출" else ("줄 서기" if ghost else ""), od, ghost=ghost))
    o.append(L.end(k, a + v, (f"{v:.1f}초" if v >= 1 else f"{v}초"), INK if nm == "매출" else (RED if ghost else SRV), od))
o.append(caption(930, "일꾼 한 명이 계산을 맡아서 다른 고객은 받아요. 관리자는 여전히 3초를 기다려요", 3, size=33))
W("thread", o, "async를 지워 def로 두면 상품 목록은 바로 열려요. 1파트와 같은 방법이에요. 계산은 스레드 하나가 맡고, 파이썬이 짧은 틈마다 스레드를 바꿔 가며 돌려서 상품 목록 요청도 끼어들어요. 다만 평소의 0.02초보다는 느려요. 계산과 번갈아 돌기 때문이에요. 그리고 매출 계산 자체는 하나도 빨라지지 않았어요. 일꾼이 40명이나 있으니 네 지점을 네 명에게 나눠 주면 빨라질까요? 다음 장에서 재 봐요." + REALN + TIMEN)

cp1 = secs("compare", 0)
CPY = F["compare.py"]
o = [sec("compare")] + head(P5, "스레드 네 개는 그대로이고, 프로세스 네 개는 짧아져요")
a1, z1 = rng(CPY, "def with_threads", "        return")
a2, z2 = rng(CPY, "def with_processes")
z2 = a2 + 2
e1 = PYED(96, 190, 1000, CPY, a1, z1, 28, fname="compare.py")
e2 = PYED(96, e1.top + e1.h + 16, 1000, CPY, a2, z2, 28, fname="compare.py")
o.append(e1.html()); o.append(e2.html())
o.append(e1.under(1, 1, "ThreadPoolExecutor", OR))
o.append(e2.under(1, 1, "ProcessPoolExecutor", MAG))
o.append(note_box(1140, 200, 684, b("네 지점을 네 곳에 나눠 줘요") + "<br>" + m("pool.map(함수, 목록)", INK) + "은 앞에서 배운 " + m("map", INK) + "과 같은데, 하나씩이 아니라 나눠서 돌려요", RC, 1, 28))
o.append(note_box(1140, 390, 684, b("두 함수는 한 단어만 달라요") + "<br>스레드는 한 프로그램 안의 일꾼, 프로세스는 따로 켠 파이썬이에요", MAG, 1, 28))
t1 = T(1140, 540, 684, [("cmd", "uv run compare.py")] + [("out", l) for l in clean(SC["compare"][0]["out"]).split("\n")], 25, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(p(f"position:absolute;left:96px;top:716px;font-size:30px;font-weight:700;color:{INK}", "네 지점을 모두 더하는 데 걸린 시간", fade(2)))
L = Line(96, 806, 1700, 4.5, 3, labw=280, rowh=70)
for k, (nm, v, c) in enumerate((("차례로", cp1[0], "#8A92A3"), ("스레드 4개", cp1[1], OR), ("프로세스 4개", cp1[2], MAG))):
    o.append(L.name(k, nm, INK))
    o.append(L.bar(k, 0, v, c, "", 2, delay=k * 250))
    o.append(L.end(k, v, f"{v:.1f}초", c if k else INK, 2))
W("compare", o, "네 지점을 나눠서 계산해 보면 스레드는 도움이 안 되고 프로세스만 짧아져요. compare.py는 나눠 드리는 파일이에요. 같은 계산을 차례로, 스레드 네 개로, 프로세스 네 개로 해 보고 시간을 재요. Executor는 일을 맡아 줄 일꾼 묶음이에요. with를 벗어나면 정리돼요. pool.map은 목록의 값마다 함수를 돌려 주고, 결과는 넣은 순서대로 나와요. 이 컴퓨터는 코어가 네 개예요. 코어는 동시에 계산하는 손의 수라고 보면 돼요. 네 배로 나눠도 딱 4분의 1이 되지는 않아요. 켜고 나눠 주는 시간이 들고, 코어를 다른 프로그램도 쓰거든요. 여러분 컴퓨터의 숫자는 달라요." + REALN + TIMEN)

o = [sec("gil")] + head(P5, "파이썬 하나에서는 한 번에 한 스레드만 계산해요")
for k, (x, w, t_, c) in enumerate(((96, 720, "스레드 4개 · 파이썬 하나", OR), (880, 944, "프로세스 4개 · 파이썬 넷", MAG))):
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:196px;width:{w}px;height:560px;box-sizing:border-box;border-top:8px solid {c};background:#FFFFFF;border-radius:0 0 16px 16px"></div>')
    o.append(p(f"position:absolute;left:{x + 32}px;top:220px;font-size:32px;font-weight:700;color:{c}", t_, fade(k + 1)))
o.append(p(f"position:absolute;left:128px;top:280px;width:660px;font-size:27px;color:{SUB}", "계산할 차례를 하나씩 돌려 써요", fade(1)))
for r in range(4):
    yy = 340 + r * 84
    o.append(p(f"position:absolute;left:128px;top:{yy + 8}px;font-size:27px;font-weight:700;color:{INK}", f"스레드 {r + 1}", fade(1)))
    for s_ in range(12):
        on = s_ % 4 == r
        o.append(f'<div{fade(1)} style="position:absolute;left:{270 + s_ * 43}px;top:{yy}px;width:39px;height:56px;border-radius:6px;background:{OR if on else "#EFEDE7"}"></div>')
o.append(p(f"position:absolute;left:128px;top:688px;width:660px;font-size:28px;font-weight:700;color:{OR}", "넷이 나눠 가져도 칸 수는 그대로예요", fade(1)))
for r in range(4):
    x_ = 912 + r * 226
    o.append(f'<div{fade(2)} style="position:absolute;left:{x_}px;top:290px;width:206px;height:380px;box-sizing:border-box;border:4px solid {MAG};border-radius:14px;background:#FBF1F6"></div>')
    o.append(p(f"position:absolute;left:{x_}px;top:306px;width:206px;text-align:center;font-size:26px;font-weight:700;color:{MAG}", f"파이썬 {r + 1}", fade(2)))
    for s_ in range(3):
        o.append(f'<div{fade(2)} style="position:absolute;left:{x_ + 28}px;top:{358 + s_ * 66}px;width:150px;height:56px;border-radius:6px;background:{MAG}"></div>')
    o.append(p(f"position:absolute;left:{x_}px;top:570px;width:206px;text-align:center;font-size:25px;line-height:1.5;color:{INK}", f"{r + 1}번 지점만<br>따로 계산", fade(2)))
o.append(p(f"position:absolute;left:912px;top:688px;width:890px;font-size:28px;font-weight:700;color:{MAG}", "같은 순간에 네 칸씩 끝나요", fade(2)))
o.append(note_box(96, 792, 1728, "이 규칙을 " + b("GIL", OR) + "이라고 불러요. 답을 기다리는 스레드는 차례를 내놓기 때문에, " + b("기다리는 일", WAITC) + "에서는 스레드 40개가 도움이 됐어요.", OR, 3, 31))
o.append(caption(910, "기다리기는 스레드나 await, 계산은 프로세스예요", 4, size=38))
W("gil", o, "파이썬 프로그램 하나 안에서는 한 번에 한 스레드만 계산해요. GIL이라는 규칙이에요. 왼쪽처럼 네 스레드가 짧게 번갈아 돌 뿐이라 계산할 칸 수는 그대로예요. 프로세스는 파이썬을 네 개 켜는 거라 각자 자기 차례만 있어요. 그래서 코어 네 개가 같은 순간에 일해요. 1파트에서 def가 도움이 된 이유도 여기 있어요. 쉬거나 답을 기다리는 스레드는 차례를 내놓아요. 파이썬 3.15에는 GIL을 뺀 빌드도 따로 있지만, uv나 공식 설치 파일로 받는 보통 파이썬에는 GIL이 있어요. 이 교안을 돌린 파이썬에서도 켜져 있는 것을 확인했어요. 근거는 파이썬 3.15 공식 문서의 threading과 concurrent.futures이고 2026년 12월 28일에 봤어요. 칸의 수는 설명용이에요.")

EP = REP
a_, z_ = rng(EP, "@router.get")
o = [sec("process")] + head(P5, "report.py에서 네 프로세스에 나누면 절반으로 줄어요")
ed = PYED(96, 190, 1728, EP, 1, len(EP), 22, fname="report.py")
o.append(ed.html())
i_ = ed.find("with ProcessPoolExecutor")
o.append(ed.lsp(1, i_, 2, MAG))
o.append(ed.lsp(2, ed.find("def read_sales"), 1, SRV))
o.append(tag(ed.end(ed.find("def read_sales")) + 40, ed.cy(ed.find("def read_sales")), "기다리는 동안 줄을 막지 않게 def로 둬요", lt(SRV), 2, 26))
o.append(ed.lsp(3, ed.find("from sales"), 1, CALC))
o.append(tag(ed.end(ed.find("from sales")) + 40, ed.cy(ed.find("from sales")), "계산은 따로 둔 파일에서 가져와요", lt(MAG), 3, 26))
o.append(lspot_off(4))
t1 = T(96, ed.top + ed.h + 24, 1060, ask_rows("r_process", 0), 24, "다른 터미널 · shop-api", fade(4))
o.append(t1.html())
o.append(big(1220, t1.top - 6, 300, f"{rp[0]:.1f}", "초", f"매출, 전에는 {rt[0]:.1f}초", MAG, 4, size=74))
o.append(big(1540, t1.top - 6, 290, clean(SC["r_process"][0]["out"]).split()[-1].rstrip("초"), "초", "상품 목록", SRV, 4, size=74))
o.append(why("새 프로세스는 fastapi 명령과 sales.py를 읽어요. main.py는 읽지 않아서 서버가 또 켜지지 않아요.", 5))
W("process", o, f"주소의 함수에서 네 프로세스에 나눠 주니 {rt[0]:.1f}초가 {rp[0]:.1f}초로 줄었어요. compare.py의 {cp1[2]:.1f}초보다 긴 까닭은 새 프로세스가 처음 실행한 프로그램도 다시 읽기 때문이에요. compare.py는 짧은 파일이지만, 서버에서는 fastapi 명령을 통째로 다시 불러와서 0.6초쯤 더 들어요. 함수는 async def가 아니라 def예요. pool.map의 결과를 기다리는 동안 일꾼 스레드 한 명이 기다려요. 계산 함수는 sales.py에 따로 둬요. 프로세스에 넘기는 함수는 파일 맨 바깥에 적은 이름 있는 함수여야 해요. 새 파이썬이 그 파일을 읽어서 같은 이름을 찾거든요. 함수 안에 만든 함수나 lambda는 넘기지 못해요. Windows와 Mac은 새 파이썬을 처음부터 켜는 spawn 방식이에요. Linux에서 spawn으로 바꿔 fastapi dev로 돌려 봤고 똑같이 답했어요. Windows와 Mac에서 직접 돌려 보지는 못했어요." + REALN + TIMEN)

cp2 = secs("compare", 1)
o = [sec("small")] + head(P5, "금방 끝날 계산은 나누면 오히려 느려져요")
t1 = T(96, 200, 900, [("cmd", "uv run compare.py 1000")] + [("out", l) for l in clean(SC["compare"][1]["out"]).split("\n")], 30, "다른 터미널 · 지점마다 주문 1,000개")
o.append(t1.html())
o.append(t1.box(1, 1, f"{cp2[0]:.3f}초", SRV))
o.append(t1.box(2, 3, f"{cp2[2]:.3f}초", RED))
o.append(note_box(1060, 214, 764, b("프로세스를 켜는 값이 있어요", RED) + "<br>새 파이썬을 켜고, 파일을 읽고, 숫자를 주고받는 데 0.1초쯤 들어요. 서버 안에서는 0.6초쯤이에요", RED, 2, 30))
RW = [["SQL로 할 수 있는 합계나 개수", "SUM, COUNT. 표를 다 꺼내 오지 않아요"], ["1초 안에 끝나는 계산", "그냥 def 함수 안에서"],
      ["고객이 자주 부르는 주소의 긴 계산", "미리 계산해 저장하거나 18강의 작업 큐"], ["관리자가 가끔 누르는 몇 초짜리 계산", "오늘처럼 프로세스에 나누기"]]
o.append(table(96, 500, 1728, [("이런 계산이라면", 800), ("이렇게 해요", 928)], RW, 30, 84, attrs=STAGGER(3, 120), colors={(3, 1): MAG}))
o.append(caption(930, "프로세스는 코어 수보다 많이 켜도 더 빨라지지 않아요", 4, size=33))
W("small", o, "계산이 작으면 프로세스에 나누지 않아요. 지점마다 1,000개만 더하니 차례로 하면 1000분의 1초도 안 걸리고, 프로세스로 나누면 0.1초 가까이 걸려요. 새 파이썬을 켜고 값을 주고받는 시간이 있어서예요. 서버 안에서는 새 프로세스가 fastapi 명령까지 다시 읽어서 0.6초쯤 들어요. 그래서 1초 안에 끝나는 계산은 나누지 않아요. 나누기 전에 먼저 물어요. SQL로 되는 계산인가요? 합계와 개수는 데이터베이스가 훨씬 잘해요. 고객이 자주 부르는 주소라면 요청마다 프로세스를 네 개씩 켜는 일이 서버를 힘들게 해요. 고객 열 명이면 마흔 개예요. 이런 일은 18강의 작업 큐로 넘겨요. 오늘 방법은 가끔 부르는 몇 초짜리 계산에 맞아요. 그리고 코어가 네 개인데 여덟 개를 켜도 손은 네 개라 더 빨라지지 않아요." + REALN + TIMEN)

# =====================================================================================================================
# Part 6: errors
# =====================================================================================================================
P6 = "6. 자주 나는 오류"
def first(r): return clean(r["out"]).split("\n")[0]
def last(r): return clean(r["out"]).split("\n")[-1]

ea = SC["e_await"][0]
NA = F["d/no_await"]
o = [sec("e_await")] + head(P6, "await를 빼먹으면 답 대신 coroutine이 들어와요")
i_ = next(k for k, l in enumerate(NA) if "client.get" in l)
ed = PYED(96, 196, 1728, NA, i_, i_ + 2, 30)
o.append(ed.html())
o.append(ed.boxw(1, 1, "client.get(path)", RED))
o.append(tag(ed.end(1) + 40, ed.cy(1), "앞에 await가 없어요", lt(RED), 1, 28))
sv = ea["server"]
k_ = next(k for k, l in enumerate(sv) if l.startswith("AttributeError"))
warn = next(l for l in sv if "was never awaited" in l)
warn = warn[warn.index("RuntimeWarning"):]
t1 = S_(96, ed.top + ed.h + 28, 1728, [sv[0], sv[1], f"(중간 {k_ - 5}줄은 줄였어요)"] + sv[k_ - 3:k_ + 1] + [warn], 26, attrs=fade(2))
o.append(t1.html())
o.append(t1.box(2, t1.find("AttributeError"), "'coroutine' object", RED))
o.append(t1.mark(3, t1.find("never awaited"), "was never awaited", OR))
o.append(note_box(96, t1.top + t1.h + 34, 1728, b("coroutine은 아직 시작하지 않은 일", OR) + "이에요. async def 함수를 부르면 일이 바로 돌지 않고, await를 만나야 시작해요.", OR, 3, 30))
o.append(fix(t1.top + t1.h + 110, m("res = await client.get(path)", SRV) + "처럼 앞에 await를 붙여요", 4))
W("e_await", o, "가장 자주 나는 오류예요. await를 빼먹으면 고객은 500을 받고, 서버 터미널에는 coroutine에는 json이 없다는 AttributeError가 찍혀요. async def로 만든 함수는 부르기만 해서는 시작하지 않아요. 할 일이 적힌 종이만 받는다고 생각하면 돼요. 그 종이가 코루틴이에요. 답이 아니라 종이에 json()을 물으니 없다고 해요. 아래의 never awaited 경고는 종이를 받아 놓고 시작하지 않았다는 말이에요. 이 두 문구 중 하나가 보이면 바로 위 줄에서 빠진 await를 찾아요. 오류 화면의 가운데와 경고 줄의 앞부분은 줄였어요." + REALN)

es = SC["e_def"][0]["server"]
o = [sec("e_def")] + head(P6, "async를 지우고 await를 남기면 서버가 켜지지 않아요")
AD = F["d/await_in_def"]
i_ = next(k for k, l in enumerate(AD) if l.startswith("def read_fees"))
ed = PYED(96, 196, 1728, AD, i_ + 1, i_ + 5, 30)
o.append(ed.html())
o.append(ed.boxw(1, 0, "def", RED))
o.append(tag(ed.end(0) + 40, ed.cy(0), "async가 없는데", lt(RED), 1, 28))
o.append(ed.under(1, 2, "async with", OR))
o.append(ed.under(1, 4, "await", OR))
k_ = next(k for k, l in enumerate(es) if l.startswith("SyntaxError"))
t1 = S_(96, ed.top + ed.h + 28, 1728, [es[0], f"(중간 {k_ - 4}줄은 줄였어요)"] + es[k_ - 3:k_ + 1], 27, attrs=fade(2))
o.append(t1.html())
o.append(t1.box(2, t1.find("SyntaxError"), "outside async function", RED))
o.append(note_box(96, t1.top + t1.h + 34, 1728, "저장하자마자 서버가 멈춰서 바로 알아챌 수 있어요. " + m("await", OR) + "와 " + m("async with", OR) + "는 " + m("async def", OR) + " 안에서만 써요.", OR, 3, 31))
o.append(fix(t1.top + t1.h + 120, "안에 await가 있으면 def 앞에 " + m("async", SRV) + "를 붙여요", 4))
W("e_def", o, "반대로 async를 지우고 await를 남기면 문법 오류라 서버가 켜지지 않아요. 1파트에서 async를 지워서 빨라졌으니 여기서도 지워 보고 싶을 수 있어요. 안에 await나 async with가 있으면 async def여야 해요. 오류는 맨 먼저 만난 async with 줄을 짚어요. 그 줄이 없는 함수라면 await가 async 함수 밖에 있다고 나와요. 이 오류는 시끄러워서 괜찮아요. 저장하는 순간 보이고, 고쳐서 저장하면 서버가 다시 켜져요. 더 까다로운 것은 다음 장의 조용한 쪽이에요." + REALN)

si = secs("sync_in_async", 1)
SI = F["d/sync_in_async"]
o = [sec("silent")] + head(P6, "async def 안의 httpx2.get은 오류 없이 모두를 세워요")
a_, z_ = rng(SI, "@router.get")
ed = PYED(96, 196, 960, SI, a_, z_, 27)
o.append(ed.html())
o.append(ed.boxw(1, ed.find("async def"), "async", RED))
o.append(ed.boxw(1, ed.find("httpx2.get"), "httpx2.get", RED))
t1 = T(1090, 196, 734, ask_rows("sync_in_async", 1), 25, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
o.append(t1.box(2, t1.find("3번째 답"), f"{si[2]:.1f}초", RED))
o.append(t1.box(2, [k for k, (_, l) in enumerate(t1.lines) if l.startswith("/products")][-1], SC["sync_in_async"][1]["out"].split()[-1], RED))
o.append(p(f"position:absolute;left:96px;top:{ed.top + ed.h + 26:.0f}px;width:1728px;font-size:32px;font-weight:700;color:{RED}", "답은 모두 200이에요. 혼자 써 보면 모르고, 고객이 늘어난 날에야 느려져요", fade(2)))
RWS = [[m("time.sleep(1)", RED), m("await asyncio.sleep(1)", SRV)], [m("httpx2.get(…)", RED) + ", requests", m("await client.get(…)", SRV)],
       ["psycopg로 " + m("conn.execute(…)", RED), "함수를 " + m("def", SRV) + "로 두기"], ["오래 걸리는 계산", "함수를 " + m("def", SRV) + "로 두고 프로세스에 나누기"]]
o.append(table(96, ed.top + ed.h + 92, 1728, [("async def 안에 있으면 모두를 세우는 것", 860), ("이렇게", 868)], RWS, 29, 74, attrs=STAGGER(3, 110)))
W("silent", o, "가장 까다로운 실수예요. async def 안에서 await 없는 httpx2.get을 쓰면 오류는 안 나는데 모두가 줄을 서요. 셋이 함께 물으니 셋째 고객은 9초, 상품 목록도 9초를 기다렸어요. 혼자 쓸 때는 3초로 def일 때와 같아서 눈치채기 어려워요. 표의 왼쪽이 자리를 비켜 주지 않는 것들이에요. 우리 문구 API의 데이터베이스 코드도 여기에 들어가요. psycopg의 conn.execute는 await 없이 기다리니, 그 함수에 async를 붙이면 안 돼요. psycopg에는 await로 쓰는 연결도 따로 있지만 이 과정에서는 다루지 않아요. 지금까지 만든 함수는 def 그대로 두면 돼요." + REALN + TIMEN)

eg = clean(SC["e_guard"][0]["out"]).split("\n")
CB = F["compare_bad.py"]
o = [sec("e_guard")] + head(P6, "직접 실행하는 파일에서는 프로세스를 if 안에서 켜요")
i_ = next(k for k, l in enumerate(CB) if l.startswith("with Process"))
ed = PYED(96, 196, 1728, CB, i_ + 1, i_ + 2, 28, fname="compare_bad.py")
o.append(ed.html())
o.append(tag(ed.end(0) + 40, ed.cy(0), "파일 맨 바깥에서 바로 켜요", lt(RED), 1, 27))
k1 = next(k for k, l in enumerate(eg) if "An attempt has been made to start a new process" in l)
r1, r1b = eg[k1].strip(), eg[k1 + 1].strip()
r2 = next(l for l in eg if l.startswith("concurrent.futures.process.BrokenProcessPool"))
n1, n2 = k1, eg.index(r2)
t1 = T(96, ed.top + ed.h + 26, 1728, [("cmd", "uv run compare_bad.py"), ("dim", f"(위의 {n1}줄은 줄였어요)"), ("err", r1), ("err", r1b), ("dim", f"(중간 {n2 - n1 - 2}줄은 줄였어요)"), ("err", r2), ("dim", f"(아래 {len(eg) - n2 - 1}줄은 줄였어요)")], 25, "다른 터미널 · shop-api", fade(1), min_fs=24)
o.append(t1.html())
o.append(t1.box(2, t1.find("BrokenProcessPool"), "BrokenProcessPool", RED))
g_ = next(k for k, l in enumerate(CPY) if l.startswith("if __name__"))
e2 = PYED(96, t1.top + t1.h + 26, 1728, CPY, g_ + 1, g_ + 2, 25, fname="compare.py", attrs=fade(3))
o.append(e2.html())
o.append(e2.boxw(3, 0, 'if __name__ == "__main__":', SRV))
o.append(why("새 파이썬이 이 파일을 다시 읽어요. if가 없으면 읽다가 또 프로세스를 켜려고 해요.", 4))
W("e_guard", o, "compare.py처럼 uv run으로 직접 실행하는 파일에서는 프로세스를 켜는 줄을 if __name__ == \"__main__\": 안에 둬요. 새로 켠 파이썬이 같은 파일을 읽는데, 맨 바깥에 켜는 줄이 있으면 읽다가 또 켜려고 해서 멈춰요. 화면의 아래쪽에 BrokenProcessPool이 있고, 중간에 새 프로세스를 켜려고 했다는 설명이 있어요. report.py에는 이 if가 없어도 돼요. 요청이 와야 도는 함수 안에서 켜기 때문에, 파일을 읽기만 할 때는 아무것도 켜지 않아요. Windows와 Mac의 spawn은 원래 파일을 다시 읽고, Linux도 파이썬 3.14부터 비슷한 방식으로 바뀌어서 지금은 세 곳 모두 필요해요. 화면은 Linux에서 돌린 결과예요." + REALN)

# =====================================================================================================================
# Part 7: real situations
# =====================================================================================================================
P7 = "7. 실제 상황"
o = [sec("choose")] + head(P7, "함수를 만들 때 이 순서로 물어요")
QS = [("1", "안에서 부르는 도구에 await를 붙일 수 있나요?", "네", "async def", "httpx2.AsyncClient로 배송비 묻기", CLI),
      ("2", "await 없이 기다리는 도구인가요?", "네", "def", "psycopg로 상품과 주문 읽기", SRV),
      ("3", "몇 초씩 걸리는 계산인가요?", "네", "def + 프로세스", "지점 네 곳의 매출 더하기", MAG),
      ("4", "모르겠어요", "", "def", "느려져도 다른 고객을 세우지 않아요", RC)]
for k, (n_, q, y_, a, ex, c) in enumerate(QS):
    yy = 200 + k * 170
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border-left:10px solid {c};display:flex;flex-direction:row;align-items:center;padding:0 36px;gap:28px">'
             + p(f"width:56px;flex:none;font-size:52px;font-weight:900;color:{c}", n_) + p(f"width:760px;flex:none;font-size:33px;font-weight:700;color:{INK};word-break:keep-all", q)
             + f'<div style="flex:1;display:flex;flex-direction:column;gap:6px">' + p(f"font-family:{MONO};font-size:36px;font-weight:700;color:{c}", a) + p(f"font-size:26px;color:{SUB}", ex) + '</div></div>')
o.append(caption(900, "한 앱 안에서 섞어 써도 돼요. 우리 문구 API에는 이제 세 가지가 다 있어요", 5, size=34))
W("choose", o, "위에서부터 차례로 묻고 처음 맞는 것을 고르면 돼요. 부르는 도구에 await를 붙일 수 있으면 async def예요. await 없이 기다리는 도구라면 def로 두고 FastAPI의 일꾼에게 맡겨요. 몇 초씩 걸리는 계산은 def에 두고 프로세스에 나눠요. 모르겠으면 def예요. FastAPI 공식 문서도 잘 모르겠으면 보통의 def를 쓰라고 해요. 한 앱 안에서 주소마다 다르게 골라도 돼요. 상품과 주문은 def, 배송비는 async def, 매출은 def와 프로세스예요. 한 함수에서 데이터베이스도 읽고 다른 회사에도 물어야 한다면, 데이터베이스를 읽는 일은 Depends로 받는 def 함수로 떼어 둬요. 근거는 FastAPI 공식 문서의 Concurrency and async / await이고 2026년 12월 28일에 봤어요.")

f1, f2 = secs("seq_def", 1), secs("done", 1)
o = [sec("fifty")] + head(P7, "고객 50명이 한꺼번에 물어도 6초가 1초대로 줄어요")
t1 = T(96, 196, 844, ask_rows("seq_def", 1), 26, "3파트의 def, 차례로 묻기")
t2 = T(980, 196, 844, ask_rows("done", 1), 26, "지금의 delivery.py", fade(1))
o.append(t1.html()); o.append(t2.html())
o.append(t1.box(1, 2, f"{f1[1]:.1f}초", RED))
o.append(t2.box(1, 2, f"{f2[1]:.1f}초", SRV))
L = Line(96, 450, 1660, 7, 2, labw=330, rowh=130)
o.append(L.grid())
o.append(L.name(0, "def, 차례로", RED, sub="일꾼 40명"))
o.append(L.bar(0, 0, 3, "#C06A6A", "앞의 40명", 2))
o.append(L.bar(0, 3.03, f1[1], RED, "남은 10명", 2, delay=500))
o.append(L.end(0, f1[1], f"{f1[1]:.1f}초", RED, 2, size=38))
o.append(L.name(1, "async, 한꺼번에", SRV, sub="한 줄에서 비켜 주기"))
o.append(L.bar(1, 0, f2[1], SRV, "50명", 2))
o.append(L.end(1, f2[1], f"{f2[1]:.1f}초", SRV, 2, size=38))
o.append(note_box(96, 810, 1728, "배송 회사에 간 요청은 둘 다 " + b("150번") + "이에요. 덜 물어서 빨라진 게 아니라 기다림을 겹쳤어요.", SRV, 3, 32))
o.append(caption(890, "1초에서 0.3초쯤 더 걸린 것은 고객마다 요청 도구를 새로 만들어서예요. 하나를 같이 쓰는 방법은 19강에서 배워요", 4, SUB, 29))
W("fifty", o, f"점심시간에 50명이 배송비를 물었다고 해 봐요. 3파트의 def 코드는 가장 늦은 고객이 {f1[1]:.1f}초, 지금 코드는 {f2[1]:.1f}초예요. def 쪽은 앞의 40명이 3초 동안 일꾼을 붙들고, 남은 10명이 그다음 3초를 써요. async 쪽은 일꾼을 붙들지 않고 한 줄에서 50명의 기다림을 겹쳐요. 한 회사에 50번, 세 회사면 150번을 한꺼번에 묻는 셈이라 상대 회사가 허락하는 횟수를 확인해야 해요. 딱 1초가 아닌 까닭은 고객마다 AsyncClient를 새로 만들기 때문이에요. 하나 만드는 데 1000분의 몇 초지만 50명이면 쌓여요. 이 계산은 한 줄에서 차례로 돌거든요. 서버가 켜질 때 하나만 만들어 같이 쓰는 방법은 19강에서 배워요." + REALN + TIMEN)

TD = F["s205/test_delivery.py"]
o = [sec("tests")] + head(P7, "가짜 배송 회사를 넣어 기다리지 않고 확인해요")
a1, z1 = rng(TD, "def dawn_is_late", "    return answer")
a2, z2 = rng(TD, "def test_only")
e1 = PYED(96, 180, 1130, TD, a1, z1, 23, fname="test_delivery.py")
e2 = PYED(96, e1.top + e1.h + 16, 1130, TD, a2, z2, 23, fname="test_delivery.py")
o.append(e1.html()); o.append(e2.html())
o.append(e1.under(1, 2, "httpx2.ReadTimeout", RED))
o.append(e2.boxw(2, e2.find("MockTransport"), "httpx2.MockTransport(company)", MAG))
o.append(e2.under(3, e2.find("dependency_overrides"), "app.dependency_overrides[get_client]", PUR))
o.append(note_box(1270, 190, 554, b("늦은 새벽배송", RED) + "<br>2초를 기다리지 않고 늦었다는 오류를 바로 내요", RED, 1, 28))
o.append(note_box(1270, 350, 554, m("MockTransport", MAG) + "<br>요청을 밖으로 보내지 않고 이 함수가 답해요", MAG, 2, 28))
o.append(note_box(1270, 510, 554, b("바꿔 끼우기", PUR) + "<br>12강에서 데이터베이스를 바꾼 것과 같은 방법이에요", PUR, 3, 28))
tn = [re.sub(r"^test_delivery.py::test_only_answered_fees", "", l) for l in tlines("t_new") if "test_only_answered_fees" in l]
t1 = T(96, e2.top + e2.h + 20, 1728, [("cmd", "uv run pytest")] + trows([tlines("t_all")[-1].strip("= ")]), 26, "다른 터미널 · shop-api", fade(4))
o.append(t1.html())
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "13강의 23개에 6개를 더했어요", lt(SRV), 4, 26))
W("tests", o, "테스트가 진짜 배송 회사에 물으면 느리고, 상대가 꺼진 날 우리 테스트까지 실패해요. 그래서 가짜 회사를 끼워요. MockTransport는 httpx2에 들어 있는 도구예요. 요청이 밖으로 나가는 자리를 우리 함수로 바꿔요. dawn_is_late는 새벽배송 주소로 온 요청에만 ReadTimeout을 내요. 2초짜리 오류를 0초에 만들어 볼 수 있어요. 끼우는 방법은 12강과 같아요. delivery.py에서 요청 도구를 get_client로 떼어 둔 덕분이에요. 세 곳이 모두 답할 때, 한 곳이 늦을 때, 한 곳이 고장 났을 때, 모두 꺼졌을 때 네 가지를 확인해요. 매출 쪽은 고객이 403을 받는지와 작은 숫자의 합이 맞는지 두 가지를 봐요. 제한 시간이 정말 2초인지는 이 테스트로 알 수 없어요. 손으로 재서 확인했어요." + TESTN)

tm = tlines("t_mut")
o = [sec("mutate")] + head(P7, "except를 지우면 세 가지 상황이 바로 빨간색이에요")
NT_ = F["d/no_try"]
i_ = next(k for k, l in enumerate(NT_) if l.startswith("async def ask"))
ed = PYED(96, 196, 1728, NT_, i_ + 1, i_ + 4, 25)
o.append(ed.html())
o.append(tag(ed.end(1) + 60, ed.cy(1), "try와 except httpx2.HTTPError를 지웠어요", lt(RED), 1, 27))
fl = [l for l in tm if l.startswith("FAILED")]
fl = [l if tw(l, 24) < 1650 else l[:110] + "…" for l in fl]
t1 = T(96, ed.top + ed.h + 28, 1728, [("cmd", "uv run pytest"), ("dim", "(위쪽 화면은 줄였어요)")] + trows(fl + [tm[-1].strip("= ")]), 25, "다른 터미널 · shop-api", fade(2))
o.append(t1.html())
for k in range(t1.find("FAILED"), t1.find("FAILED") + len(fl)):
    w_ = re.search(r"\[(\w+)-", t1.lines[k][1]).group(1)
    o.append(t1.mark(3, k, w_, RED))
yy = t1.top + t1.h + 20
o.append(table(96, yy, 1728, [("테스트", 520), ("배송 회사에 생긴 일", 560), ("지켜야 할 약속", 648)],
               [["dawn_is_late", "2초 안에 답이 없어요", "두 곳의 배송비"], ["dawn_is_broken", "500으로 답해요", "두 곳의 배송비"], ["everyone_is_off", "모두 꺼졌어요", "빈 목록"]], 27, 64, attrs=STAGGER(4, 110), mono_cols=(0,), colors={(r, 0): RED for r in range(3)}))
W("mutate", o, "테스트가 정말 지켜 주는지 보려고 try와 except를 지우고 돌렸어요. 세 상황이 모두 실패하고, 셋 다 답한 경우만 통과해요. 평소에는 셋 다 답하니까 손으로만 확인하면 이 실수를 놓쳐요. 다른 회사에 기대는 코드는 잘될 때보다 안될 때를 적어 두는 편이 도움이 돼요. 실패한 줄의 대괄호 안에 어떤 상황이었는지 이름이 보여요. 함수 이름이 그대로 나와서 읽기 쉬워요. 확인한 뒤에는 되돌려요." + TESTN)

o = [sec("left")] + head(P7, "오늘 코드에 아직 남아 있는 일이에요")
LF = [["매출 계산이 1분 걸린다면", "관리자가 화면 앞에서 1분을 기다려요", "18강 작업 큐. 접수만 하고 나중에 알려 줘요"],
      ["배송비를 1분에 백 번 묻는다면", "같은 답을 백 번 물어봐요", "17강 Redis. 잠시 저장해 두고 다시 써요"],
      ["배송비가 바뀔 때마다 보여 주려면", "고객이 계속 새로 고쳐요", "16강 실시간. 서버가 먼저 보내요"],
      ["고객마다 요청 도구를 새로 만들어요", "사람이 몰리면 조금씩 느려져요", "19강 배포 준비. 하나를 같이 써요"]]
o.append(table(96, 200, 1728, [("이런 때", 600), ("지금은", 520), ("뒤에서 배울 것", 608)], [[e(c) for c in r] for r in LF], 30, 116, attrs=STAGGER(1, 130), colors={(r, 2): SRV for r in range(4)}))
o.append(note_box(96, 790, 1728, b("async, 스레드, 프로세스는 컴퓨터 한 대 안의 이야기예요. ") + "요청을 받은 자리에서 끝낼 수 있는 일까지만 맡기고, 더 긴 일은 밖으로 보내요.", RC, 2, 32))
W("left", o, "오늘 방법으로 풀리지 않는 일도 있어요. 계산이 1분씩 걸리면 프로세스로 나눠도 관리자는 화면 앞에서 기다려요. 이런 일은 접수만 받고 뒤에서 하는 작업 큐가 맞아요. 18강에서 배워요. 배송비는 몇 분 동안 안 바뀌니 매번 묻지 않고 잠시 저장해 두는 편이 나아요. 17강의 Redis예요. 서버가 고객에게 먼저 알려 주는 실시간은 16강이에요. 요청 도구 하나를 서버가 켜질 때 만들어 같이 쓰는 방법과 기록 남기기는 19강에서 해요. 오늘 만든 주소들이 뒤의 강의에서도 이어져요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW_ = "정리"
o = [sec("trouble")] + head(PW_, "막힐 때 보는 표")
TRB = [("한 명이면 빠른데 여럿이면 느려요", "async def 안에서 await 없이 기다려요", "def로 바꾸거나 await 붙이기"),
       ("'coroutine' object has no attribute", "await를 빼먹었어요", "res = await client.get(path)"),
       ("SyntaxError … outside async function", "def 안에 await나 async with가 있어요", "def 앞에 async 붙이기"),
       ("httpx2.ReadTimeout", "정한 시간 안에 답이 없어요", "timeout을 정하고 except로 받기"),
       ("httpx2.ConnectError", "9000번 서버가 꺼져 있어요", "uv run fee_server.py"),
       ("BrokenProcessPool", "직접 실행한 파일에 if가 없어요", 'if __name__ == "__main__":'),
       ("프로세스로 나눴는데 더 느려요", "계산이 작아요", "차례로 계산하기")]
o.append(table(96, 196, 1728, [("보이는 것", 640), ("원인", 560), ("해결", 528)], [[e(c) for c in r] for r in TRB], 26, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 만난 장면을 한 표에 모았어요. 첫 줄과 마지막 줄은 오류가 없는 문제라 시간을 재야 보여요. ask.py로 한 명일 때와 여러 명일 때를 견줘 보면 돼요. 가운데 다섯 줄은 서버 터미널의 맨 아래 줄로 찾아요. ConnectError는 배송비 서버를 안 켰을 때예요. 끝 코드에서는 except가 잡아서 빈 목록으로 보여요.")

o = [sec("recap")] + head(PW_, "쉬는 시간은 겹치고, 일하는 시간은 나눠요")
RCP = [("다른 회사에 묻기", "기다려요", "async def + await", f"세 곳에 {sa1[0]:.0f}초, gather로 {g1[0]:.0f}초"), ("데이터베이스 읽기", "기다려요", "def (스레드 40개)", "지금까지 만든 그대로"),
       ("오래 걸리는 계산", "일해요", "def + ProcessPoolExecutor", f"{rt[0]:.1f}초에서 {rp[0]:.1f}초"), ("느린 회사", "기다려요", "timeout=2 + except", "답한 곳만 2초 안에")]
o.append(table(96, 196, 1728, [("하는 일", 400), ("컴퓨터는", 260), ("쓰는 것", 560), ("오늘 잰 것", 508)], [[e(c) for c in r] for r in RCP], 29, 104, attrs=STAGGER(1, 100), colors={(0, 2): CLI, (1, 2): SRV, (2, 2): MAG, (3, 2): OR, (0, 1): WAITC, (1, 1): WAITC, (3, 1): WAITC, (2, 1): CALC}, mono_cols=(2,)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:740px;width:1728px;height:190px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "해 보기")
         + p(f"font-size:29px;line-height:1.5;color:{INK};word-break:keep-all", "가장 싼 한 곳만 알려 주는 GET /delivery-fees/cheapest를 더해 보세요. 한 곳이 늦어도 답해야 하고, 모두 꺼졌으면 503을 보내요. 테스트를 먼저 적고 시작해요.") + '</div>')
W("recap", o, "컴퓨터가 쉬는 시간은 겹치고 일하는 시간은 나눈다고 기억하면 돼요. 다른 회사에 물을 때는 async def와 await, 여러 곳이면 gather예요. 데이터베이스를 읽는 함수는 지금처럼 def예요. 오래 걸리는 계산은 프로세스에 나눠요. 다른 회사는 언제든 느려지니 제한 시간을 정하고, 답한 곳만 보여 줘요. 혼자 해 볼 거리는 가장 싼 곳을 찾는 주소예요. min과 key=lambda로 고를 수 있어요. 503은 서버가 지금은 답할 수 없다는 상태 코드예요. 16강에서는 서버가 고객에게 먼저 소식을 보내는 실시간을 배워요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "셋째 고객은 3초를 기다려요", "three", "remove"), ("Search", CLI, "기다리기와 계산하기", "two", "forty"),
         ("Link", OR, "다른 회사에 배송비 물어보기", "fee", "still"), ("Star", SRV, "세 회사에 한꺼번에 묻기", "gather", "nobody"),
         ("Settings", MAG, "계산은 프로세스로 나누기", "block", "small"), ("Code", RED, "자주 나는 오류", "e_await", "e_guard"),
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
    f.write("\n".join(t) + "\n<aside>" + e("셋째 고객이 3초를 기다리는 장면에서 시작해요. 1파트에서 한 단어로 고치고, 2파트에서 왜 달라졌는지 그림으로 봐요. 3파트와 4파트는 다른 회사에 묻는 일이에요. await로 비켜 주고, gather로 한꺼번에 묻고, 느린 회사는 2초에서 끊어요. 5파트는 계산이에요. 스레드로는 안 되고 프로세스로 나눠요. 6파트는 자주 나는 오류, 7파트는 무엇을 고를지와 테스트예요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-28T06:00:00Z"}, "lists": "js", "title": "동시 처리와 병렬 처리", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
