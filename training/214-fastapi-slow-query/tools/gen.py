"""Generates every slide of the deck "느린 조회 찾아 고치기" (FastAPI 20강) and slides/deck.json.

Story: the admin's order list was fine with four orders and takes three seconds with a million. Part 1: measure, and let PostgreSQL write
down the slow SQL. Part 2: EXPLAIN ANALYZE, three lines to read. Part 3: an index. Part 4: when an index is there but not used, and what
it costs. Part 5: twenty at a time, OFFSET against "after this number", and the index of two columns that a page needs. Part 6: one request
that sends 101 queries, and JOIN. Then trouble, recap, cheatsheet.

Every terminal line and number is real: tools/demo.py ran it and saved tools/out/res.json.
Usage: python3 tools/gen.py slides
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from apideck import *

use(__file__)
d = Deck(sys.argv[1], "느린 조회 찾아 고치기", subject="FastAPI", n=20, created="2026-12-30T06:00:00Z")
REALN = real_note()
NEW, OLD = CODE["s214/orders.py"], CODE["s209/orders.py"]
P1, P2, P3 = "1. 주문이 100만 건이 되자 3초예요", "2. 어떻게 찾았는지 묻기", "3. 인덱스로 바로 찾기"
P4, P5, P6 = "4. 인덱스가 있어도 안 쓰는 때", "5. 스무 개씩 나눠 받기", "6. 요청 한 번에 SQL이 101번"
own_s, own_b = nums("many", 0)[0], int(re.search(r"(\d+)바이트", out("many", 0))[1])
few_s = nums("few")[0]
gst_s = nums("many", 1)[0]
fin_s = nums("final_time", 0)[0]
SEQ, IDX = ms("scan"), ms("index")
CURL_O = 'curl … localhost:8000/orders -H "Authorization: Bearer $BOSS"'


def short(scene, i=0):
    """A timed curl, its long options cut (the notes give the whole command)."""
    return [("cmd", 'curl … ' + SC[scene][i]["cmd"].split('\\n" ')[1]), ("out", out(scene, i))]


# ---------------------------------------------------------------- cover
art = []
for k, (n, w_, c_) in enumerate((("처음", 720, "#C9605B"), ("인덱스", 330, "#D08A2E"), ("스무 개씩", 40, "#2F9E5B"))):
    y = 350 + k * 140
    art.append(p(f"position:absolute;left:1010px;top:{y}px;font-size:30px;font-weight:700;color:#C9D2E3", n, rise(k + 2)))
    art.append(f'<div{WIPE(k + 2)} style="position:absolute;left:1010px;top:{y + 52}px;width:{w_}px;height:44px;border-radius:10px;background:{c_}"></div>')
d.cover(["느린 조회", "찾아 고치기"], ["데이터베이스에게 어떻게 찾았는지 묻고", "덜 읽고 덜 보내게 고쳐요"], art,
        f"주문이 100만 건 쌓인 쇼핑몰의 주문 목록을 고쳐요. 처음에는 답 하나에 {own_s:.0f}초가 걸려요. 무엇이 느린지 짐작하지 않고 데이터베이스에게 물어본 다음, 읽는 줄과 보내는 줄을 줄여요. 오른쪽 막대는 설명용 그림이에요. 실제 시간은 장마다 적어 둬요. 19강 끝의 ~/shop-api에서 이어 해요.")

# ================================================================ part 1
o = d.page("grown", P1, f"주문 네 건일 때는 멀쩡했는데, 100만 건이 되자 {own_s:.0f}초예요")
t1 = T(96, 196, 1728, short("few"), 30, "다른 터미널 · 주문이 네 건일 때")
t2 = T(96, t1.top + t1.h + 28, 1728, short("many", 0), 30, "주문이 1,000,004건일 때", fade(1))
o += [t1.html(), t2.html(), t2.box(1, 1, out("many", 0).split("초")[0] + "초", RED), t2.under(1, 1, out("many", 0).split("  ")[1], OR)]
yy = t2.top + t2.h + 56
o += [big(96, yy, 520, f"{few_s * 1000:.0f}", "ms", "주문 네 건", SRV, 2), big(700, yy, 520, f"{own_s:.1f}", "초", "주문 100만 건", RED, 2), big(1260, yy, 560, f"{own_b / 1e6:.0f}", "MB", "관리자 화면이 받은 답", OR, 2)]
o.append(caption(yy + 226, "코드는 한 글자도 안 바뀌었어요. 쌓인 줄만 늘었어요", 3, size=36))
d.save("grown", o, f"관리자가 주문 목록을 여는 GET /orders예요. 주문이 네 건일 때 {few_s * 1000:.0f}ms였는데, 연습용 주문 100만 건을 넣고 같은 주소를 부르니 {own_s:.1f}초가 걸려요. 받은 크기도 {own_b / 1e6:.0f}MB예요. many_orders.sql은 나눠 드리는 파일이고 넣는 데 10초쯤 걸려요. 명령의 점 세 개 자리에는 -s -o /dev/null -w로 시간과 크기만 찍는 옵션이 있어요. 전체 명령은 교안 실습에 있어요. 개발할 때는 줄이 몇 개뿐이라 이런 문제가 안 보여요. 서비스를 열고 몇 달 뒤에 처음 만나요." + REALN + TIMEN, part=("p1", "주문이 100만 건이 되자 3초예요"))

o = d.page("where", P1, "3초 가운데 데이터베이스가 찾는 시간은 얼마 안 돼요")
op = FACTS["admin_parts"]
sql_s, py_s, js_s = op["sql_ms"] / 1000, op["fetch"] - op["sql_ms"] / 1000, op["json"]
tot = sql_s + py_s + js_s
xs, x = [], 96
for (n, v_, c_, s_) in (("찾기", sql_s, DB, "PostgreSQL"), ("보내고 파이썬으로 옮기기", py_s, SRV, "딕셔너리 100만 개"), ("JSON으로 바꾸기", js_s, OR, f"{op['bytes'] / 1e6:.0f}MB")):
    w_ = 1728 * v_ / tot
    o.append(f'<div{WIPE(1)} style="position:absolute;left:{x:.0f}px;top:266px;width:{w_ - 6:.0f}px;height:170px;border-radius:12px;background:{c_}"></div>')
    if w_ < 200:
        o.append(say(x, 212, b(n, c_) + f"  {v_:.2f}초", INK, 30, order=1))
    else:
        o.append(say(x + 28, 290, f"{n}<br>{v_:.2f}초", "#FFFFFF", 38, order=1))
        o.append(say(x, 452, s_, SUB, 30, order=1, weight=400))
    x += w_
o.append(note_box(96, 580, 830, b("찾기가 느린 요청", DB) + "이 있어요<br>고객 하나의 주문을 찾는데 100만 줄을 다 읽어요. 2파트부터 4파트까지 고쳐요.", DB, 2, 37))
o.append(note_box(990, 580, 834, b("답이 큰 요청", OR) + "이 있어요<br>관리자는 스무 줄만 볼 텐데 100만 줄을 보내요. 5파트에서 고쳐요.", OR, 2, 37))
o.append(caption(880, "느리다는 말은 같아도 고치는 곳이 달라요. 그래서 먼저 재요", 3, size=40))
d.save("where", o, f"관리자의 요청을 셋으로 나눠 쟀어요. 데이터베이스가 100만 줄을 읽는 데 {sql_s:.2f}초, 그 줄을 글자로 바꿔 보내고 파이썬 딕셔너리로 옮기는 데 {py_s:.1f}초, 모델로 확인하고 JSON으로 바꾸는 데 {js_s:.1f}초예요. 가장 의심받는 데이터베이스는 오히려 가장 짧아요. 이 요청은 찾는 일이 아니라 큰 답을 만드는 일이 느린 거예요. 반대로 고객 한 명의 주문 목록은 답이 작은데 찾는 일이 느려요. 두 문제는 고치는 곳이 달라요. 나눠 잰 코드는 tools/demo.py에 있고, 수업에서 따라 칠 필요는 없어요." + TIMEN)

o = d.page("crowd", P1, "고객 한 명에게는 빨라 보여도, 50명이 오면 줄을 서요")
t1 = T(96, 196, 1000, short("many", 1), 26, "고객 haneul의 주문 목록")
o.append(t1.html())
o.append(t1.box(1, t1.find("초  "), out("many", 1).split("  ")[0], SRV))
t2 = T(96, t1.top + t1.h + 40, 1000, rows("load_before"), 32, "고객 50명이 모두 500번", fade(2))
o.append(t2.html())
o.append(t2.box(3, t2.find("가운데"), re.search(r"\d+ms", out("load_before"))[0], RED))
o.append(note_box(1150, t1.top + 30, 674, f"혼자 열면 {gst_s * 1000:.0f}ms예요. 느리다고 느끼지 못해요.", SRV, 1, 33))
mid_b = re.search(r"가운데 고객\s+(\d+)ms", out("load_before"))[1]
o.append(note_box(1150, t2.top + 20, 674, f"50명이 한꺼번에 열면 가운데 고객이 {mid_b}ms예요.<br><br>고객마다 100만 줄을 다 읽느라 컴퓨터의 코어가 모자라요. 다른 요청도 같이 늦어져요.", RED, 3, 33))
o.append(caption(t2.top + t2.h + 54, "load.py는 19강 파일에 토큰을 보내는 두 줄을 더한 새 판이에요", 4, SUB, 31))
d.save("crowd", o, f"이번에는 고객 haneul의 주문 목록이에요. 주문이 천 건쯤이라 답은 50KB예요. 혼자 열면 {gst_s * 1000:.0f}ms라 빠르다고 느껴요. 그런데 고객 50명이 한꺼번에 열면 가운데 고객이 {mid_b}ms를 기다려요. 한 번에 드는 일이 크면, 고객이 늘 때 그 일이 곱해져요. 그래서 혼자 잰 시간이 짧아도 안심하지 않아요. load.py는 새로 받아요. 주소에 로그인이 필요하면 TOKEN을 앞에 적어요. 내 컴퓨터에서 켠 서버에만 써요." + REALN + TIMEN)

o = d.page("slowlog", P1, "어느 SQL이 느린지 PostgreSQL이 적어 두게 해요")
SETQ = "ALTER SYSTEM SET log_min_duration_statement = '100'"
t1 = T(96, 196, 1728, [("cmd2", PSQL + SETQ + ";"), ("out", "ALTER SYSTEM"), ("cmd2", PSQL + "SELECT pg_reload_conf();")], 32, "psql · shop_demo")
o.append(t1.html())
o.append(t1.under(1, 0, "'100'", OR))
o.append(t1.tag(1, 0, "100ms가 넘은 SQL만 적어요", OR, size=28))
t2 = T(96, t1.top + t1.h + 44, 1728, [("cmd", "docker logs --since 1m my-pg")] + [("out", l) for l in out("slow_log").split("\n") if "duration" in l][:1], 26, "다른 터미널 · 주문 목록을 한 번 연 뒤", fade(2))
o.append(t2.html())
dur = re.search(r"duration: ([\d.]+) ms", out("slow_log"))[0]
o.append(t2.box(3, None, dur, RED))
yy = t2.top + t2.h + 60
o.append(note_box(96, yy, 830, b("걸린 시간과 SQL이 그대로 남아요") + "<br>코드 어디에서 보냈는지 짐작하지 않고 찾아요.", DB, 3, 34))
o.append(note_box(990, yy, 834, b("보고 나면 꺼요", OR) + "<br>" + m("ALTER SYSTEM RESET log_min_duration_statement", OR) + "<br>그다음 pg_reload_conf()를 한 번 더 불러요.", OR, 4, 30))
o.append(why("느리다는 신고는 주소로 들어와요. 이 기록은 그 주소가 보낸 SQL을 알려 줘요.", 5))
d.save("slowlog", o, f"느린 SQL을 찾는 첫 번째 방법이에요. log_min_duration_statement는 이 시간보다 오래 걸린 SQL만 기록에 남기라는 PostgreSQL 설정이에요. 단위는 ms예요. ALTER SYSTEM으로 바꾸고 pg_reload_conf()로 다시 읽게 하면 껐다 켜지 않아도 돼요. 주문 목록을 한 번 열고 docker logs로 보면, 걸린 시간과 SQL이 한 줄로 남아요. 여기 적힌 시간은 답을 다 보낼 때까지예요. 4쪽의 {sql_s:.2f}초는 찾기만 잰 시간이라 이보다 짧아요. 실제 서비스에서는 보통 몇백 ms로 정해 두고 계속 켜 두는데, SQL에 고객 정보가 섞여 기록에 남을 수 있으니 누가 보는지 정해 둬요. 연습에서는 끄고 넘어가요. 두 줄을 psql에서 하나씩 쳐요." + REALN)

# ================================================================ part 2
MINE = "EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1"
o = d.page("explain", P2, "EXPLAIN ANALYZE를 앞에 붙이면 어떻게 찾았는지 알려 줘요")
rr = plan("scan", cost=True)
t1 = T(96, 190, 1728, rr, 24, "psql · shop_demo", min_fs=20)
o.append(t1.html())
i1, i2, i3 = t1.find("Parallel Seq Scan"), t1.find("Rows Removed"), t1.find("Execution Time")
o += [t1.box(1, i1, "Parallel Seq Scan", RED), t1.box(2, i2, t1.rows[i2][1].strip(), OR), t1.box(3, i3, t1.rows[i3][1].strip(), SRV)]
yy = t1.top + t1.h + 26
W3 = 556
o += [note_box(96, yy, W3, b("어떻게 찾았나", RED) + "<br>Seq Scan은 처음부터 끝까지 읽었다는 뜻이에요", RED, 1, 29),
      note_box(96 + W3 + 30, yy, W3, b("읽고 버린 줄", OR) + "<br>셋이 나눠 읽었어요. 한 명이 33만 줄씩 버렸어요", OR, 2, 29),
      note_box(96 + 2 * (W3 + 30), yy, W3, b("걸린 시간", SRV) + f"<br>{SEQ:.0f}ms예요. 고친 뒤에 이 숫자와 견줘요", SRV, 3, 29)]
d.save("explain", o, f"EXPLAIN ANALYZE를 SQL 앞에 붙이면 답 대신 찾은 방법이 나와요. SQL 6강에서 읽기만 했던 화면이에요. 줄이 많지만 세 군데만 봐요. 첫째는 Scan이 들어간 줄이에요. Seq Scan은 표를 처음부터 끝까지 읽었다는 뜻이고, 앞의 Parallel은 여러 프로세스가 나눠 읽었다는 뜻이에요. 둘째는 Rows Removed by Filter예요. 읽었는데 조건에 안 맞아 버린 줄이고, loops=3이라 세 프로세스가 저마다 이만큼 버렸어요. 모두 더하면 100만 줄에 가까워요. 셋째는 맨 아래 Execution Time이에요. 나머지 줄은 오늘 안 읽어도 돼요. cost는 PostgreSQL의 짐작이고 시간 단위가 아니에요. 컴퓨터의 코어 수에 따라 Workers 줄은 다를 수 있어요." + REALN, part=("p2", "어떻게 찾았는지 묻기"))

o = d.page("fullscan", P2, "주문 986건을 찾으려고 100만 건을 모두 넘겨 봤어요")
import random
R_ = random.Random(20)
cols, rws, sz, gp = 54, 13, 26, 6
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;height:{rws * (sz + gp)}px">' + "".join(
    f'<div style="position:absolute;left:{c * (sz + gp)}px;top:{r * (sz + gp)}px;width:{sz}px;height:{sz}px;border-radius:5px;background:{CLI if (r * cols + c) in hit else "#DAD6CB"}"></div>'
    for hit in [set(R_.sample(range(cols * rws), 9))] for r in range(rws) for c in range(cols)) + '</div>')
yy = 200 + rws * (sz + gp) + 24
o.append(say(96, yy, "파란 칸이 haneul의 주문이에요. 어디 있는지 모르니 끝까지 봐야 해요", SUB, 28, weight=400))
o += [big(96, yy + 76, 520, "986", "건", "찾은 주문", CLI, 1), big(700, yy + 76, 520, "999,018", "건", "읽고 버린 주문", RED, 1), big(1330, yy + 76, 490, f"{SEQ:.0f}", "ms", "한 번에 걸린 시간", OR, 1)]
o.append(caption(yy + 270, "표가 커질수록 이 시간도 같이 늘어요. 찾는 줄 수와는 상관없어요", 2, size=34))
d.save("fullscan", o, "앞 장의 화면을 그림으로 그렸어요. 칸 수는 설명용이고 숫자는 실제예요. 고객 번호가 1인 주문이 어디에 흩어져 있는지 모르니, 데이터베이스는 표를 처음부터 끝까지 읽어요. 986건을 찾으려고 99만 9천 건을 읽고 버렸어요. 주문이 200만 건이 되면 시간도 두 배쯤 돼요. 고객의 주문이 하나뿐이어도 똑같이 다 읽어요.")

o = d.page("really", P2, "EXPLAIN ANALYZE는 그 SQL을 진짜로 실행해요")
t1 = T(96, 196, 1100, cmd_row("really", 0) + [("ok", "접수")] + plan("really", 1)[:3] + [("dim", "(아래는 줄였어요)")] + cmd_row("really", 2) + [("err", "완료")], 25, "psql · shop_demo")
o.append(t1.html())
o.append(t1.under(1, t1.find("UPDATE"), "UPDATE", RED))
o.append(t1.box(2, t1.find("완료", 1), "완료", RED))
o.append(note_box(1250, t1.y(0) - 20, 574, "보기만 하려고 했는데", INK, None, 31))
o.append(note_box(1250, t1.y(t1.find("완료", 1)) - 60, 574, b("주문 상태가 정말 바뀌었어요", RED), RED, 2, 31))
yy = t1.top + t1.h + 56
o.append(table(96, yy, 1728, [("이렇게 치면", 820), ("SQL을 실행하나요", 440), ("시간이 나오나요", 468)],
               [[m("EXPLAIN SELECT …"), "아니요. 계획만 세워요", "안 나와요"], [m("EXPLAIN ANALYZE SELECT …"), "네", "나와요"], [m("BEGIN; EXPLAIN ANALYZE UPDATE …; ROLLBACK;"), "네. 그리고 되돌려요", "나와요"]], 30, 108, attrs=STAGGER(3, 90), colors={(1, 1): SRV, (2, 1): SRV}))
d.save("really", o, "ANALYZE를 붙이면 걸린 시간을 재려고 SQL을 정말 실행해요. SELECT는 괜찮지만 UPDATE나 DELETE에 붙이면 값이 바뀌어요. 화면에서는 접수였던 1번 주문이 완료가 됐어요. 고치는 SQL의 계획이 궁금하면 ANALYZE 없이 EXPLAIN만 쓰거나, BEGIN과 ROLLBACK 사이에서 해요. SQL 8강에서 본 트랜잭션이에요. 되돌려도 그 사이의 번호와 잠금은 진짜로 쓰이니, 고객이 쓰는 데이터베이스에서는 SELECT로만 해요." + REALN)

o = d.page("pkey", P2, f"번호로 찾을 때는 이미 {ms('pkey'):.2f}ms예요")
t1 = T(96, 196, 1728, plan("pkey"), 31, "psql · shop_demo")
o.append(t1.html())
o += [t1.box(1, t1.find("Index Scan"), "Index Scan using orders_pkey", SRV), t1.under(2, t1.find("Index Cond"), "Index Cond: (id = 500000)", OR)]
yy = t1.top + t1.h + 90
t2 = T(96, yy, 1000, [("cmd2", PSQL + "\\d orders")] + [("out", l) for l in out("describe").split("\n") if "Indexes" in l or "orders_pkey" in l], 29, "psql · shop_demo", fade(3))
o.append(t2.html())
o.append(t2.box(3, 2, '"orders_pkey" PRIMARY KEY, btree (id)', SRV))
o.append(note_box(1160, yy + 14, 664, b("기본 키에는 인덱스가 저절로 생겨요", SRV) + "<br>표를 만들 때 PRIMARY KEY를 적으면 PostgreSQL이 " + m("orders_pkey", SRV) + "를 만들어요.", SRV, 3, 34))
o.append(caption(yy + t2.h + 100, "그럼 user_id로도 이렇게 찾으면 되겠네요", 4, size=42))
d.save("pkey", o, f"같은 표인데 번호로 찾으면 {ms('pkey'):.2f}ms예요. 방법이 Seq Scan이 아니라 Index Scan이에요. orders_pkey라는 인덱스를 써서 바로 찾아갔다는 뜻이에요. 우리는 인덱스를 만든 적이 없지요. 기본 키를 적으면 PostgreSQL이 저절로 만들어요. psql에서 역슬래시 d와 표 이름을 치면 Indexes 자리에 보여요. 다른 칸으로 찾을 때도 이렇게 만들어 두면 돼요. 결과에서 cost와 Buffers 같은 줄은 줄였어요. 뒤의 화면도 같아요. 내 화면에는 rows=986.00처럼 소수점이 붙어 나와요. PostgreSQL 18부터 그래요." + REALN + TIMEN)

# ================================================================ part 3
o = d.page("what", P3, "인덱스는 책 뒤의 찾아보기예요")
bx, by = 96, 210
o.append(p(f"position:absolute;left:{bx}px;top:{by}px;font-size:32px;font-weight:900;color:{DB}", "찾아보기: user_id 순서로 늘어놓았어요"))
IDXR = [("1", "24, 1810, 2977 …"), ("2", "933, 1204, 5120 …"), ("3", "77, 402, 9001 …"), ("…", ""), ("1002", "18, 650, 7730 …")]
for k, (u, pl) in enumerate(IDXR):
    y = by + 70 + k * 78
    hot = k == 0
    o.append(f'<div style="position:absolute;left:{bx}px;top:{y}px;width:760px;height:66px;box-sizing:border-box;border-radius:10px;border:3px solid {CLI if hot else LINE};background:#FFFFFF;display:flex;align-items:center;padding:0 28px;gap:36px">'
             + p(f"width:180px;font-family:{MONO};font-size:27px;font-weight:700;color:{CLI if hot else INK};white-space:nowrap", ("고객 " + u) if u != "…" else "…") + p(f"font-family:{MONO};font-size:26px;color:{SUB};white-space:nowrap", pl) + '</div>')
o.append(p(f"position:absolute;left:1180px;top:{by}px;font-size:32px;font-weight:900;color:{DB}", "주문 표: 번호 순서로 쌓였어요"))
for k, (n, u) in enumerate((("24", "고객 1"), ("25", "고객 640"), ("…", ""), ("1810", "고객 1"), ("…", ""), ("2977", "고객 1"))):
    y = by + 70 + k * 65
    hot = u == "고객 1"
    o.append(f'<div style="position:absolute;left:1180px;top:{y}px;width:644px;height:54px;box-sizing:border-box;border-radius:10px;border:3px solid {CLI if hot else LINE};background:#FFFFFF;display:flex;align-items:center;padding:0 28px;gap:36px">'
             + p(f"width:150px;font-family:{MONO};font-size:25px;font-weight:700;color:{INK}", n) + p(f"font-size:25px;color:{CLI if hot else SUB}", u) + '</div>')
for k in (0, 3, 5):
    o.append(arrow(bx + 770, by + 103, 1168, by + 97 + k * 65, CLI, 1, 4, 16))
o.append(note_box(96, 720, 830, b("순서대로 놓여 있어서", DB) + " 앞쪽인지 뒤쪽인지 정하며 찾아요. 절반씩만 줄여도 100만 줄이 스무 번이면 끝나요.", DB, 2, 30))
o.append(note_box(990, 720, 834, b("그 자리에 적힌 곳만", CLI) + " 표에서 읽어요. 나머지 99만 9천 줄은 열어 보지 않아요.", CLI, 2, 30))
o.append(caption(880, "이 모양을 B-tree라고 불러요. " + m("CREATE INDEX") + "가 따로 안 적어도 만들어 주는 모양이에요", 3, size=32))
d.save("what", o, "인덱스는 책 뒤에 있는 찾아보기와 같아요. 낱말이 순서대로 놓여 있고 옆에 쪽 번호가 있지요. 데이터베이스의 인덱스에는 칸의 값이 순서대로 놓여 있고, 그 줄이 표의 어디에 있는지 적혀 있어요. 순서대로 있으니 가운데를 펴 보고 앞쪽인지 뒤쪽인지 정하는 식으로 빨리 찾아요. 찾은 다음에는 적힌 곳만 표에서 읽어요. 그림의 번호는 설명용이에요. 실제로는 한 번에 수백 갈래로 나누는 나무 모양이라 서너 번이면 닿아요. B-tree라고 불러요. RAG 4강의 HNSW도 인덱스인데, 거기서는 비슷한 것을 찾느라 다른 모양을 써요.", part=("p3", "인덱스로 바로 찾기"))

o = d.page("create", P3, f"한 줄로 {SEQ:.0f}ms가 {IDX:.1f}ms가 됐어요")
t0 = T(96, 190, 1728, rows("create"), 30, "psql · shop_demo")
o.append(t0.html())
o += [t0.under(1, 0, "orders_user_idx", OR), t0.under(1, 0, "orders (user_id)", DB)]
t1 = T(96, t0.top + t0.h + 24, 1728, plan("index"), 27, "같은 조회를 다시", fade(2))
o.append(t1.html())
o += [t1.box(3, t1.find("Bitmap Index Scan"), "Bitmap Index Scan on orders_user_idx", SRV), t1.box(3, t1.find("Execution"), t1.rows[t1.find("Execution")][1], SRV)]
yy = t1.top + t1.h + 36
o.append(note_box(96, yy, 830, m("인덱스 이름", OR) + "은 표_칸_idx로 지어요<br>나중에 이름만 봐도 무엇을 위한 것인지 알아요.", OR, 4, 31))
o.append(note_box(990, yy, 834, m("Rows Removed", RED) + "가 사라졌어요<br>읽고 버린 줄이 없어요. 읽는 방법이 바뀐 증거예요.", SRV, 4, 31))
o.append(caption(yy + 140, "파이썬 코드는 고치지 않았어요. 어떤 방법으로 찾을지는 데이터베이스가 골라요", 5, size=33))
d.save("create", o, f"CREATE INDEX 이름 ON 표 (칸)이에요. 만들고 같은 조회를 다시 하면 {SEQ:.0f}ms가 {IDX:.1f}ms로 줄어요. 이번에는 Bitmap Index Scan이 나와요. 인덱스에서 줄의 자리를 모두 모은 다음, 표에서 그 자리만 차례로 읽었다는 뜻이에요. 찾을 줄이 천 개쯤이면 이 방법을 자주 골라요. Index Scan이든 Bitmap Index Scan이든 Index라는 말이 보이고 Rows Removed가 없으면 인덱스를 잘 쓴 거예요. SQL도 파이썬 코드도 그대로예요. 어떻게 찾을지는 PostgreSQL이 통계를 보고 골라요. 100만 줄에 인덱스를 만드는 데 1초도 안 걸렸어요." + REALN + TIMEN)

o = d.page("after", P3, "고객 50명이 몰렸을 때도 절반으로 줄었어요")
t1 = T(96, 196, 850, rows("load_before"), 28, "인덱스가 없을 때")
t2 = T(974, 196, 850, rows("load_after"), 28, "인덱스를 만든 뒤", fade(1))
mid_a = re.search(r"가운데 고객\s+(\d+)ms", out("load_after"))[1]
o += [t1.html(), t2.html(), t1.box(1, 3, mid_b + "ms", RED), t2.box(1, 3, mid_a + "ms", SRV)]
yy = t1.top + t1.h + 60
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:30px;font-weight:700;color:{INK}", "가운데 고객이 기다린 시간"))
mx = max(int(mid_b), int(mid_a))
for k, (n, v_, c_) in enumerate((("없을 때", int(mid_b), RED), ("만든 뒤", int(mid_a), SRV))):
    o.append(bar(330, yy + 70 + k * 96, 1200 * v_ / mx, 72, c_, 2, label_=n, value=f"{v_}ms", fs=28))
o.append(note_box(96, yy + 300, 1728, f"찾는 시간은 {SEQ / IDX:.0f}분의 1이 됐는데 고객이 기다린 시간은 절반이에요. 남은 시간은 " + b("주문 986건을 옮기고 JSON으로 바꾸는 일", OR) + "이에요. 답을 줄여야 더 빨라져요.", OR, 3, 34))
d.save("after", o, f"같은 부하 시험을 다시 했어요. 가운데 고객이 {mid_b}ms에서 {mid_a}ms로 줄었어요. 그런데 찾는 시간이 줄어든 만큼 빨라지지는 않았어요. 앞에서 나눠 본 것처럼, 찾은 다음에도 할 일이 남아 있어서예요. 고객마다 주문 986건을 파이썬으로 옮기고 JSON으로 바꾸고 있어요. 이건 인덱스로 못 줄여요. 5파트에서 스무 건씩만 보내면 줄어요. 고친 다음에는 이렇게 같은 시험으로 다시 재서, 어디가 새로 느린 곳인지 봐요." + REALN + TIMEN)

# ================================================================ part 4
KQ = "SELECT id, product_id, qty, status FROM orders WHERE id > 0 AND status = '접수' ORDER BY id"
o = d.page("kitchen", P4, "출고 화면은 처음 열 때 100만 줄을 다 읽어요")
c1 = C(96, 190, 1728, "\n".join(l.strip() if l.strip().startswith("sql") else l for l in ['sql = f"SELECT {ORDER_COLS} FROM orders WHERE id > %s AND status = \'접수\' ORDER BY id"']), "packing.py", 29)
o.append(c1.html())
o.append(c1.box(1, 0, "status = '접수'", OR))
t1 = T(96, c1.top + c1.h + 22, 1728, [("cmd2", PSQL + "CREATE INDEX orders_status_id_idx ON orders (status, id);"), ("out", "CREATE INDEX")], 31, "psql · shop_demo", fade(2))
o.append(t1.html())
o.append(t1.under(2, 0, "(status, id)", OR))
kb, ka = ms("packing_before"), ms("packing_after")
yy = t1.top + t1.h + 60
o += [big(96, yy, 500, f"{kb:.0f}", "ms", "만들기 전. 100만 줄을 읽었어요", RED, 3, 104), big(700, yy, 500, f"{ka:.2f}", "ms", "만든 뒤. 34줄만 읽었어요", SRV, 3, 104)]
o.append(note_box(1260, yy + 10, 564, "주문 100만 건 가운데 " + b("접수", OR) + "는 34건뿐이에요. 찾을 줄이 적을수록 인덱스가 잘 들어요.", OR, 4, 33))
o.append(caption(yy + 260, "접수된 주문이 하나도 없는 날은 번호가 0에 머물러서, 1초마다 다시 다 읽어요", 5, size=34))
d.save("kitchen", o, f"16강의 출고 화면은 새 주문이 있는지 1초마다 물어봐요. 코드는 find_new_orders 함수의 한 줄이에요. 처음 열 때는 마지막 번호가 0이라 접수 상태인 주문을 모두 찾아요. 인덱스 없이는 {kb:.0f}ms, status와 id를 묶은 인덱스를 만들면 {ka:.2f}ms예요. 완료된 주문이 100만 건이고 접수는 34건뿐이라, 찾을 줄이 아주 적어요. 칸 두 개를 묶는 까닭은 5파트에서 다시 봐요. 한 번 받은 다음에는 마지막 번호가 커져서, 기본 키 인덱스로 그 뒤만 봐요. 그래서 {ms('packing_next'):.2f}ms예요. 그런데 접수된 주문이 하나도 없으면 번호가 계속 0이라, 조용한 날에 오히려 1초마다 표를 다 읽어요." + REALN + TIMEN, part=("p4", "인덱스가 있어도 안 쓰는 때"))

o = d.page("done", P4, "거의 모든 줄이 맞으면 인덱스를 안 써요")
t1 = T(96, 190, 1160, plan("done"), 26, "psql · shop_demo")
o.append(t1.html())
o.append(t1.box(1, t1.find("Seq Scan"), "Seq Scan on orders", OR))
t2 = T(1290, 190, 534, [("cmd2", PSQL + "SELECT status, count(*) …")] + [("out", l) for l in out("status_count").split("\n")], 23, "psql · shop_demo", fade(2))
o.append(t2.html())
yy = max(t1.top + t1.h, t2.top + t2.h) + 50
for k, (n, a_, c_, tx) in enumerate((("접수 34건", 12, SRV, "찾아보기에서 34곳만 펴면 돼요"), ("완료 999,970건", 1300, OR, "찾아보기를 100만 번 오가느니 처음부터 읽는 게 빨라요"))):
    y = yy + k * 134
    o.append(say(96, y, n, INK, 29, order=3))
    o.append(f'<div style="position:absolute;left:400px;top:{y}px;width:1424px;height:44px;border-radius:8px;background:#E4E0D6"></div>')
    o.append(f'<div{WIPE(3)} style="position:absolute;left:400px;top:{y}px;width:{1424 if k else 10}px;height:44px;border-radius:8px;background:{c_}"></div>')
    o.append(say(400, y + 50, tx, c_, 27, order=3))
o.append(caption(yy + 280, "같은 칸이라도 값에 따라 달라요. 고장이 아니라 PostgreSQL이 더 빠른 쪽을 고른 거예요", 4, size=33))
d.save("done", o, "방금 만든 status 인덱스가 있는데도 완료를 찾을 때는 Seq Scan이에요. 고장이 아니에요. 100만 줄 가운데 99만 9,970줄이 완료라서, 인덱스와 표를 번갈아 여는 것보다 표를 처음부터 읽는 편이 빨라요. PostgreSQL은 값마다 줄이 얼마나 있는지 통계로 알고 있어서 이렇게 골라요. 그래서 성별이나 예, 아니요처럼 값이 두세 가지이고 고르게 나뉜 칸에는 인덱스를 걸어도 잘 안 쓰여요. 반대로 접수처럼 드문 값을 찾는 일이 많다면 걸 만해요. 줄이 몇백 개뿐인 작은 표에서도 Seq Scan이 나와요. 그때도 정상이에요." + REALN)

o = d.page("plus", P4, "조건에서 칸을 계산하면 인덱스를 못 써요")
t1 = T(96, 196, 1728, plan("plus"), 25, "psql · shop_demo · user_id 인덱스가 있어요")
o.append(t1.html())
o += [t1.box(1, 0, "user_id + 0 = 1", RED), t1.box(2, t1.find("Seq Scan"), "Parallel Seq Scan", RED)]
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 1728, "찾아보기에는 " + m("user_id", DB) + "가 적혀 있어요. " + m("user_id + 0", RED) + "은 적혀 있지 않아서, 한 줄씩 계산해 봐야 해요.", RED, 2, 32))
o.append(table(96, yy + 84, 1728, [("이렇게 쓰면 못 써요", 680), ("이렇게 바꿔요", 1048)],
               [[m("WHERE user_id + 0 = 1", RED), m("WHERE user_id = 1", SRV)], [m("WHERE price * 2 > 9000", RED), m("WHERE price > 4500", SRV)], [m("WHERE date(ordered_at) = '2026-12-30'", RED), m("WHERE ordered_at >= '2026-12-30' AND ordered_at < '2026-12-31'", SRV)]], 27, 74, attrs=STAGGER(3, 90)))
o.append(caption(yy + 400, "칸은 그대로 두고 계산은 반대쪽으로 옮겨요", 4, size=36))
d.save("plus", o, "인덱스가 있는데 안 쓰이는 두 번째 까닭이에요. 조건에서 칸을 계산하거나 함수로 감싸면, 인덱스에 적힌 값과 달라져서 쓸 수 없어요. 더하기 0은 억지 예지만, 날짜 칸을 date()로 감싸는 실수는 정말 자주 봐요. 그럴 때는 칸은 그대로 두고 범위로 바꿔요. 그날 0시부터 다음 날 0시 전까지예요. 표의 아래 두 줄은 문법 예시예요. 우리 orders 표에는 날짜 칸이 없어요. 꼭 계산한 값으로 찾아야 하면 계산한 결과에 인덱스를 거는 방법도 있는데, 오늘은 다루지 않아요." + REALN)

i0, i2_ = sorted(FACTS["insert_none"])[2], sorted(FACTS["insert_two"])[2]
o = d.page("cost", P4, "인덱스는 공짜가 아니에요")
t1 = T(96, 190, 1728, rows("size"), 26, "psql · shop_demo")
o.append(t1.html())
o.append(t1.box(1, t1.find("50 MB"), out("size").split("\n")[2].split("|")[1].strip(), OR))
yy = t1.top + t1.h + 60
o.append(say(96, yy, "주문 10만 건을 한꺼번에 넣는 시간", INK, 30, order=2))
for k, (n, v_, c_) in enumerate((("기본 키만", i0, SRV), ("인덱스 두 개 더", i2_, OR))):
    o.append(bar(400, yy + 80 + k * 116, 1150 * v_ / i2_, 88, c_, 2, label_=n, value=f"{v_ / 1000:.2f}초", fs=28))
o.append(note_box(96, yy + 360, 830, b("넣고 고칠 때마다", OR) + " 찾아보기도 고쳐요. 인덱스가 늘수록 저장이 느려지고 디스크도 더 써요.", OR, 3, 35))
o.append(note_box(990, yy + 360, 834, b("그래서 자주 찾는 칸에만", SRV) + " 걸어요. 안 쓰는 인덱스는 " + m("DROP INDEX 이름") + "으로 지워요.", SRV, 3, 35))
d.save("cost", o, f"인덱스는 표와 따로 디스크에 저장돼요. 100만 줄에 만든 user_id 인덱스가 7MB쯤이에요. 주문을 넣을 때마다 표에 한 줄, 인덱스마다 한 자리씩 더 적어야 하니 저장도 느려져요. 10만 건을 한꺼번에 넣어 보니 {i0 / 1000:.2f}초에서 {i2_ / 1000:.2f}초로 늘었어요. 주문을 한 건씩 받을 때는 느끼기 어려운 차이예요. 그래도 걸 수 있는 칸마다 걸어 두면 쌓여요. 느린 조회를 찾은 다음, 그 조회의 WHERE와 ORDER BY에 맞춰 하나씩 만들어요." + REALN + TIMEN)

o = d.page("choose", P4, "이런 칸에 인덱스를 걸어요")
CH = [("WHERE에 자주 나오는 칸", "user_id = %s", "걸어요", SRV), ("다른 표를 가리키는 번호", "product_id, user_id", "저절로 안 생겨요. 찾는 데 쓰면 걸어요", SRV), ("UNIQUE를 적은 칸", "users.name", "이미 있어요. 또 걸지 않아요", OR),
      ("값이 두세 가지이고 고루 섞인 칸", "sold_out", "거의 안 쓰여요", RED), ("줄이 몇백 개인 작은 표", "products", "다 읽는 게 더 빨라요", RED)]
o.append(table(96, 196, 1728, [("이런 칸", 640), ("우리 문구에서는", 460), ("어떻게 하나요", 628)], [[e(a_), m(b_), e(c_)] for a_, b_, c_, _ in CH], 30, 100, attrs=STAGGER(1, 110), colors={(k, 2): q[3] for k, q in enumerate(CH)}))
o.append(caption(790, "짐작으로 걸지 않고 " + m("EXPLAIN ANALYZE") + "로 앞뒤를 재서 정해요", 2, size=36))
o.append(note_box(96, 870, 1728, "고객이 쓰고 있는 표라면 " + m("CREATE INDEX CONCURRENTLY", OR) + "로 만들어요. 그냥 만들면 다 만들 때까지 주문을 못 넣어요.", OR, 3, 29))
d.save("choose", o, "어디에 걸지 정하는 표예요. WHERE에 자주 나오는 칸이 첫째예요. user_id처럼 다른 표를 가리키는 외래 키에는 인덱스가 저절로 생기지 않아요. 기본 키와 UNIQUE를 적은 칸에만 저절로 생겨요. 그래서 users의 name에는 이미 있어요. 품절처럼 참과 거짓뿐인 칸이나 상품처럼 줄이 적은 표에는 걸지 않아요. 만드는 동안에는 그 표에 새 줄을 넣을 수 없어요. 연습에서는 1초도 안 걸리지만, 줄이 수억 개면 몇 분이 걸려요. 서비스 중이라면 CONCURRENTLY를 붙여요. 더 오래 걸리는 대신 고객이 계속 주문해요. 만들다 실패하면 쓸 수 없는 인덱스가 남으니, 역슬래시 d에서 INVALID가 보이면 지우고 다시 만들어요.")

# ================================================================ part 5
o = d.page("limit", P5, "관리자 화면에는 스무 줄이면 돼요")
o.append(nbox(96, 230, 330, 156, "주문 100만 건", DB, "표에 그대로 있어요", fs=30, mono=False))
o.append(arrow(446, 308, 700, 308, RED, 1, 26, 40))
o.append(label(570, 222, f"{own_b / 1e6:.0f}MB", RED, 1, 28))
o.append(nbox(720, 230, 330, 156, "쇼핑몰 API", SRV, "모두 옮기고 JSON으로", fs=30, mono=False))
o.append(arrow(1070, 308, 1320, 308, RED, 1, 26, 40))
o.append(nbox(1340, 230, 484, 156, "관리자 화면", CLI, "위의 스무 줄만 봐요", fs=30, mono=False))
o.append(nbox(96, 520, 330, 156, "주문 100만 건", DB, "ORDER BY id DESC", 2, fs=30, mono=False))
o.append(arrow(446, 598, 700, 598, SRV, 2, 5, 18)); o.append(label(570, 530, "스무 줄", SRV, 2, 28, mono=False))
o.append(nbox(720, 520, 330, 156, "쇼핑몰 API", SRV, "스무 줄만 옮겨요", 2, fs=30, mono=False))
o.append(arrow(1070, 598, 1320, 598, SRV, 2, 5, 18)); o.append(label(1195, 530, "1KB", SRV, 2, 28))
o.append(nbox(1340, 520, 484, 156, "관리자 화면", CLI, "더 보기를 누르면 다음 스무 줄", 2, fs=30, mono=False))
o.append(note_box(96, 770, 1728, "SQL 1강의 " + m("LIMIT", OR) + "이에요. 요청에 몇 줄까지 받을지 적고, 안 적으면 " + b("스무 줄", OR) + "만 줘요. 최근 주문이 먼저 오게 세워요.", OR, 3, 34))
o.append(caption(920, "이렇게 나눠 주는 것을 " + b("페이지네이션", RC) + "이라고 불러요", 4, size=38))
d.save("limit", o, f"관리자의 3초는 큰 답을 만드느라 쓴 시간이었어요. 화면에는 한 번에 스무 줄쯤만 보이는데 100만 줄을 보내고 있었어요. 그래서 스무 줄씩 나눠서 줘요. 데이터베이스에서 꺼낼 때부터 LIMIT으로 줄이면, 파이썬으로 옮기는 일도 JSON으로 바꾸는 일도 같이 줄어요. 다 꺼낸 다음 파이썬에서 앞의 스무 개만 자르면 소용없어요. 순서도 바꿔요. 지금까지는 오래된 주문부터 줬는데, 나눠 줄 때는 최근 주문이 먼저 와야 쓸모가 있어요.", part=("p5", "스무 개씩 나눠 받기"))

OF = FACTS["offset"]
o = d.page("offset", P5, "OFFSET으로 건너뛰면 뒤로 갈수록 느려져요")
t1 = T(96, 190, 1728, plan("offset900000"), 25, "psql · shop_demo")
o.append(t1.html())
o += [t1.under(1, 0, "OFFSET 900000", OR), t1.box(2, t1.find("Index Scan Backward"), "rows=900020", RED)]
yy = t1.top + t1.h + 40
o.append(say(96, yy, "건너뛴 줄 수와 걸린 시간", INK, 30, order=3))
xs = [("0", "0줄"), ("1000", "1,000줄"), ("100000", "10만 줄"), ("500000", "50만 줄"), ("900000", "90만 줄")]
for k, (q, n) in enumerate(xs):
    v_ = OF[q]
    o.append(bar(300, yy + 66 + k * 82, 1250 * v_ / OF["900000"], 58, RED if k == 4 else GRAY, 3, label_=n, value=f"{v_:.2f}ms" if v_ < 1 else f"{v_:.0f}ms", fs=26))
o.append(note_box(1000, yy + 74, 824, b("건너뛸 줄도 하나씩 세어 봐야 해요", RED) + "<br>스무 줄을 주려고 90만 20줄을 읽었어요.", RED, 4, 32))
d.save("offset", o, f"SQL 1강에서 OFFSET을 배웠어요. 쪽 번호로 나누는 화면은 보통 LIMIT 20 OFFSET 40처럼 만들어요. 앞쪽은 빨라요. 그런데 90만 줄을 건너뛰면 {OF['900000']:.0f}ms예요. 계획을 보면 rows가 90만 20이에요. 데이터베이스는 몇 번째 줄이 어디 있는지 모르니, 건너뛸 줄도 처음부터 하나씩 세면서 읽어요. PostgreSQL 문서도 건너뛴 줄 역시 서버 안에서 계산하니 큰 OFFSET은 느릴 수 있다고 적어 두었어요. 검색 로봇이나 오래된 주문을 찾는 관리자가 뒤쪽 쪽을 열면 만나요." + REALN + TIMEN)

o = d.page("shift", P5, "보는 사이에 주문이 들어오면 같은 줄이 또 보여요")
t1 = T(96, 190, 1010, rows("shift", 0) + rows("shift", 1) + rows("shift", 2), 27, "psql · shop_demo")
o.append(t1.html())
dup = out("shift", 0).split("\n")[4].split("|")[0].strip()
rowsd = [k for k, (_, q) in enumerate(t1.rows) if dup in q]
o += [t1.box(2, rowsd[0], dup, RED), t1.box(2, rowsd[-1], dup, RED), t1.under(1, t1.find("INSERT INTO"), "INSERT INTO orders", OR)]
o.append(note_box(1150, t1.y(0) - 20, 674, b("첫 쪽 세 줄을 봤어요", CLI), CLI, None, 31))
o.append(note_box(1150, t1.y(t1.find("INSERT INTO")) - 24, 674, b("그 사이 새 주문이 하나 들어왔어요", OR), OR, 1, 31))
o.append(note_box(1150, t1.y(t1.find("OFFSET 3")) - 10, 674, b(f"{dup}번이 둘째 쪽에 또 나와요", RED) + "<br>맨 앞에 한 줄이 끼어들어서 모두 한 칸씩 밀렸어요. 주문이 지워지면 거꾸로 한 줄을 건너뛰어요.", RED, 2, 31))
o.append(caption(t1.top + t1.h + 40, "몇 번째인지로 자르면 줄이 움직일 때마다 어긋나요. 번호로 잘라요", 3, size=35))
d.save("shift", o, f"OFFSET의 문제는 느린 것만이 아니에요. 첫 쪽 세 줄을 보는 사이에 새 주문이 하나 들어왔어요. 둘째 쪽을 열면 {dup}번이 다시 나와요. 맨 앞에 한 줄이 끼어들어서 세 번째였던 주문이 네 번째가 됐거든요. 고객은 같은 주문이 두 번 들어온 줄 알아요. 반대로 앞의 줄이 지워지면 못 보고 지나가는 주문이 생겨요. 주문처럼 계속 쌓이는 목록에서 자주 겪는 일이에요." + REALN)

BM = FACTS["before_ms"]
o = d.page("before", P5, "마지막으로 본 번호부터 이어서 찾아요")
t1 = T(96, 190, 1728, plan("before"), 27, "psql · shop_demo")
o.append(t1.html())
o += [t1.box(1, 0, f"WHERE id < {FACTS['last']}", SRV), t1.under(2, t1.find("Index Cond"), t1.rows[t1.find("Index Cond")][1].strip(), OR)]
yy = t1.top + t1.h + 56
o += [big(96, yy, 480, f"{OF['900000']:.0f}", "ms", "OFFSET 900000", RED, 3, 108), big(640, yy, 480, f"{BM:.2f}", "ms", f"WHERE id < {FACTS['last']}", SRV, 3, 108)]
o.append(note_box(1170, yy + 10, 654, "같은 스무 줄이에요. id에는 인덱스가 있으니 그 자리로 " + b("바로 가서", SRV) + " 스무 줄만 읽어요.", SRV, 3, 34))
o.append(note_box(96, yy + 250, 1728, "새 주문이 들어와도 " + b("내가 본 번호보다 작은 것", OR) + "만 찾으니 겹치지 않아요. 이 방식을 키셋(keyset)이나 커서 페이지네이션이라고 불러요.", OR, 4, 34))
d.save("before", o, f"몇 번째인지 대신 마지막으로 본 번호를 써요. 앞 쪽의 맨 아래가 {FACTS['last']}번이었다면, 다음 쪽은 {FACTS['last']}보다 작은 번호부터 스무 줄이에요. id에는 기본 키 인덱스가 있으니 그 자리로 바로 가요. 앞의 화면에서 90만 줄을 건너뛰고 받은 바로 그 스무 줄인데 {OF['900000']:.0f}ms가 {BM:.2f}ms예요. 뒤로 가도 시간이 그대로예요. 새 주문은 더 큰 번호를 받으니, 보는 사이에 들어와도 끼어들지 않아요. 대신 37쪽으로 바로 가기 같은 건 못 해요. 다음과 더 보기만 돼요." + REALN + TIMEN)

o = d.page("code", P5, "limit과 before를 쿼리 매개변수로 받아요")
PG = part_of(CODE["v/page"], '@router.get("")', "@router.post")
c1 = C(96, 184, 1240, PG, "orders.py", 24, lh=1.6)
o.append(c1.html())
sp, last_ = lspots(c1, [("limit: int", 1, OR), ("before: int", 1, CLI), ("WHERE id < %s", 2, SRV), ("WHERE user_id", 2, SRV)])
o += sp
NX = 1370
o.append(note_box(NX, 200, 454, m("ge=1, le=100", OR) + "<br>1줄에서 100줄까지만 받아요. 안 적으면 20줄이에요", OR, 1, 28))
o.append(note_box(NX, 350, 454, m("LAST_ID", CLI) + "<br>안 적으면 가장 큰 번호예요. 그래서 첫 쪽이 나와요", CLI, 2, 28))
o.append(note_box(NX, 500, 454, b("관리자", SRV) + "은 모든 주문에서, " + b("고객", SRV) + "은 내 주문에서 골라요. 권한 검사는 13강 그대로예요", SRV, 3, 28))
c2 = C(96, c1.top + c1.h + 40, 1240, "LAST_ID = 2_147_483_647", "orders.py", 23, attrs=fade(last_))
o.append(c2.html())
o.append(note_box(NX, c2.top + 24, 454, "integer 칸에 들어가는<br>가장 큰 수예요", CLI, last_, 28))
o.append(why("받을 줄 수를 고객이 고르게 하되, 위쪽 끝은 서버가 정해야 해요.", last_ + 1))
d.save("code", o, "4강에서 배운 쿼리 매개변수 두 개를 더해요. limit은 몇 줄을 받을지예요. Query의 ge와 le로 1에서 100까지만 받아요. before는 어느 번호보다 앞을 볼지예요. 안 적으면 LAST_ID인데, integer 칸에 들어가는 가장 큰 수라 모든 주문이 그보다 작아요. 그래서 첫 쪽과 다음 쪽을 같은 SQL로 처리해요. 관리자와 고객을 나누는 if는 13강 그대로예요. 고객 쪽의 user_id 조건을 빼먹으면 남의 주문이 보여요. LAST_ID는 router 줄 아래에 적어요. import 줄에 Query를 더하는 것도 잊지 마요.")

o = d.page("use", P5, "다음 쪽은 마지막 줄의 번호를 before에 적어요")
t1 = T(96, 190, 1728, rows("page_curl", 0) + rows("page_curl", 1), 24, "다른 터미널", min_fs=18)
o.append(t1.html())
lastid = re.search(r"before=(\d+)", SC["page_curl"][1]["cmd"])[1]
o += [t1.box(1, None, f'"id":{lastid}', OR), t1.box(2, t1.find("before="), f"before={lastid}", OR)]
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", SC["page_curl"][2]["cmd"]), ("err", out("page_curl", 2))], 24, "한꺼번에 다 달라고 하면", fade(3), min_fs=18)
o.append(t2.html())
o.append(t2.box(4, None, '"msg":"Input should be less than or equal to 100"', RED))
yy = t2.top + t2.h + 60
po = nums("page", 0)[0]
o += [big(96, yy, 560, f"{own_s:.1f}", "초", "관리자의 주문 목록, 고치기 전", RED, 5, 96), big(760, yy, 500, f"{po * 1000:.0f}", "ms", "스무 줄씩 받은 뒤", SRV, 5, 96)]
o.append(note_box(1290, yy + 6, 534, m("le=100", OR) + "이 없으면 누군가 " + m("limit=1000000") + "을 보내서 다시 3초로 돌아가요.", OR, 5, 30))
p50 = [re.search(r"가운데 고객\s+(\d+)ms", out(k))[1] for k in ("load_before", "load_after", "load_page")]
o.append(caption(yy + 236, f"고객 50명이 함께 열 때 가운데 고객은 {p50[0]}ms, 인덱스 뒤 {p50[1]}ms, 이제 {p50[2]}ms예요", 6, size=34))
d.save("use", o, f"두 줄씩 받아 봐요. 첫 답의 마지막 번호가 {lastid}이면, 다음 요청에 before={lastid}을 적어요. 화면을 만드는 쪽에서는 목록의 마지막 항목에서 id를 꺼내 붙이면 돼요. 받은 줄이 limit보다 적으면 끝까지 온 거예요. limit에 100만을 적으면 422예요. 이 제한이 없으면 나눠 받기를 만들어 놓고도 한 사람이 서버를 느리게 할 수 있어요. 관리자의 목록은 {own_s:.1f}초에서 {po * 1000:.0f}ms가 됐어요. 고객 50명의 부하 시험도 다시 해 봤어요. 가운데 고객이 처음 {p50[0]}ms, 인덱스 뒤 {p50[1]}ms, 이제 {p50[2]}ms예요. 번호 첫 줄이 이어지지 않는 것은 다른 고객의 주문이 사이에 있어서예요." + REALN + TIMEN)

N1, N2, M1, M2 = ms("newbie_one"), ms("newbie_two"), ms("my20_one"), ms("my20_two")
o = d.page("newbie", P5, f"그런데 주문이 하나도 없는 새 고객이 {N1:.0f}ms를 기다려요")
rn = plan("newbie_one")
t1 = T(96, 190, 1728, rn, 25, "psql · shop_demo · 인덱스는 (user_id) 하나")
o.append(t1.html())
o += [t1.box(1, t1.find("orders_pkey"), "Index Scan Backward using orders_pkey", RED), t1.box(2, t1.find("Rows Removed"), t1.rows[t1.find("Rows Removed")][1].strip(), RED)]
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 1728, "우리가 만든 인덱스를 두고, " + b("기본 키를 큰 번호부터", RED) + " 거꾸로 읽었어요. 스무 줄만 찾으면 멈출 수 있어서 이쪽이 빠르다고 짐작했거든요.", RED, 3, 31))
o.append(table(96, yy + 80, 1728, [("고객", 520), ("스무 줄을 찾을 때까지 읽은 줄", 640), ("걸린 시간", 568)],
               [["주문 987건인 haneul", f"{int(re.search(r'Rows Removed by Filter: (\d+)', out('my20_one'))[1]):,}줄", f"{M1:.1f}ms"], ["주문이 없는 새 고객", "100만 줄. 끝까지 가도 못 찾아요", f"{N1:.0f}ms"]], 31, 88, attrs=rise(4), colors={(1, 1): RED, (1, 2): RED, (0, 2): SRV}))
o.append(caption(yy + 360, "찾는 칸과 순서를 정하는 칸이 다른 인덱스에 있어서 생긴 일이에요", 5, size=34))
d.save("newbie", o, f"LIMIT을 붙이니 뜻밖의 일이 생겨요. 막 가입해서 주문이 하나도 없는 고객이 가장 느려요. 계획을 보면 우리가 만든 orders_user_idx가 아니라 기본 키 인덱스를 거꾸로 걸어요. 최근 주문부터 하나씩 보면서 이 고객 것인지 확인하고, 스무 개를 찾으면 멈추려는 거예요. 주문이 많은 고객은 금방 스무 개를 채워서 {M1:.1f}ms예요. 새 고객은 끝까지 가도 하나도 없어서 100만 줄을 다 봐요. 평균만 보면 안 보이는 문제예요. 신고는 보통 이런 고객에게서 와요. 어느 쪽을 고를지는 PostgreSQL의 짐작이라, 줄 수나 버전에 따라 여러분 화면과 다를 수 있어요." + REALN + TIMEN)

o = d.page("two", P5, "두 칸을 묶으면 고객을 찾고, 그 안이 번호 순서예요")
t1 = T(96, 184, 1728, rows("two_cols", 0) + rows("two_cols", 1), 26, "psql · shop_demo")
o.append(t1.html())
o.append(t1.under(1, t1.find("CREATE INDEX orders"), "(user_id, id)", OR))
yy = t1.top + t1.h + 26
o.append(say(96, yy, "(user_id, id) 인덱스", DB, 28))
for k, (u, i_) in enumerate((("1", "24"), ("1", "1810"), ("1", "…"), ("1", lastid), ("2", "933"), ("2", "1204"))):
    y = yy + 48 + k * 56
    hot = u == "1"
    o.append(f'<div style="position:absolute;left:96px;top:{y}px;width:560px;height:48px;box-sizing:border-box;border-radius:8px;border:3px solid {CLI if hot else LINE};background:#FFFFFF;display:flex;align-items:center;padding:0 24px;gap:40px">'
             + p(f"width:170px;font-size:25px;font-weight:700;color:{CLI if hot else SUB}", "고객 " + u) + p(f"font-family:{MONO};font-size:25px;color:{INK if hot else SUB}", i_) + '</div>')
o.append(arrow(720, yy + 48 + 3 * 56 + 24, 672, yy + 48 + 3 * 56 + 24, SRV, 2, 5, 16))
o.append(say(740, yy + 48 + 3 * 56 + 2, "여기서부터 거꾸로 스무 줄", SRV, 28, order=2))
o.append(table(1180, yy, 644, [("고객", 250), ("한 칸", 190), ("두 칸", 204)], [["haneul", f"{M1:.1f}ms", f"{M2:.2f}ms"], ["새 고객", f"{N1:.0f}ms", f"{N2:.2f}ms"]], 29, 84, attrs=rise(3), colors={(1, 1): RED, (0, 2): SRV, (1, 2): SRV}))
o.append(note_box(1180, yy + 270, 644, b("순서가 중요해요", OR) + "<br>= 로 찾는 칸을 앞에, 순서를 정하는 칸을 뒤에 적어요. (id, user_id)로 적으면 고객을 바로 못 찾아요.", OR, 4, 28))
o.append(why("인덱스를 하나 더 만드는 대신 바꿔요. user_id만으로 찾는 조회도 이 인덱스를 같이 써요.", 5))
d.save("two", o, f"인덱스에 칸을 둘 적을 수 있어요. user_id로 먼저 줄을 세우고, 같은 고객 안에서는 id로 세워요. 전화번호부가 성으로 먼저 세우고 같은 성 안에서 이름으로 세우는 것과 같아요. 고객 1의 자리로 가면 그 안이 이미 번호 순서라, 뒤에서부터 스무 줄만 읽고 멈춰요. 새 고객은 자리가 비어 있으니 바로 끝나요. {N1:.0f}ms가 {N2:.2f}ms예요. 앞의 칸만으로도 찾을 수 있어서 user_id 하나짜리 인덱스는 지워요. 순서를 바꿔 (id, user_id)로 만들면 고객이 번호마다 흩어져서 소용이 없어요. 앞에서 만든 (status, id)도 같은 규칙이에요." + REALN + TIMEN)

o = d.page("which", P5, "OFFSET을 써도 되는 화면이 있어요")
o.append(table(96, 200, 1728, [("", 380), ("OFFSET", 660), ("before", 688)],
               [["37쪽으로 바로 가기", "돼요", "못 해요. 다음과 더 보기만 돼요"], ["뒤로 갈수록", "느려져요", "그대로예요"], ["보는 사이 줄이 바뀌면", "겹치거나 빠져요", "안 겹쳐요"], ["어울리는 곳", "상품 관리처럼 줄이 적은 표", "주문, 채팅, 알림처럼 계속 쌓이는 목록"]], 32, 122, attrs=STAGGER(1, 110), colors={(0, 1): SRV, (1, 1): RED, (2, 1): RED, (1, 2): SRV, (2, 2): SRV, (0, 2): OR}))
o.append(note_box(96, 850, 1728, "모두 몇 건인지 보여 주는 " + m("SELECT count(*)", OR) + "도 100만 줄을 다 세요. 재 보니 " + f"{ms('count'):.0f}ms" + "예요. 꼭 필요한 화면에서만 세고, 나머지는 " + b("더 보기", SRV) + "로 충분해요.", OR, 2, 31))
d.save("which", o, f"무조건 before가 옳은 것은 아니에요. 쪽 번호가 필요한 화면이 있고, 줄이 몇백 개뿐인 표라면 OFFSET이 느려질 일도 없어요. 반대로 주문이나 채팅처럼 끝없이 쌓이고 최근 것부터 보는 목록에는 before가 맞아요. 전체 개수를 같이 보여 달라는 요청도 자주 받아요. count(*)는 조건에 맞는 줄을 모두 세는 일이라 표가 크면 느려요. 우리 표에서는 {ms('count'):.0f}ms예요. 목록을 열 때마다 세지 말고, 정말 필요한지 먼저 물어봐요. 17강의 캐시로 1분쯤 담아 두는 방법도 있어요.")

# ================================================================ part 6
LP = CODE["v/loop"]
o = d.page("loop", P6, "상품 이름을 붙이려고 주문마다 한 번씩 물었어요")
c1 = C(96, 190, 1160, part_of(LP, "    for order in orders:", "@router"), "orders.py", 25)
o.append(c1.html())
o.append(c1.band(1, 1, 2, RED))
t1 = T(96, c1.top + c1.h + 24, 1728, [("cmd", 'docker logs --since 1m my-pg 2>&1 | grep -c "SELECT name FROM products"'), ("err", out("loop", 1))], 30, "주문 100건을 한 번 연 뒤 · 모든 SQL을 적게 했어요", fade(2))
o.append(t1.html())
o.append(t1.box(3, 1, out("loop", 1), RED))
o.append(note_box(1310, c1.top + 40, 514, "주문 목록에 1번, 상품 이름에 100번.<br>요청 하나에 " + b("SQL 101번", RED) + "이에요.", RED, 1, 31))
yy = t1.top + t1.h + 60
o.append(say(96, yy, "요청 하나", INK, 28, order=4))
o.append(f'<div{fade(4)} style="position:absolute;left:260px;top:{yy - 4}px;width:120px;height:50px;border-radius:8px;background:{DB}"></div>')
o.append(f'<div{STAGGER(4, 12)} style="position:absolute;left:392px;top:{yy - 4}px;width:1432px;height:50px;display:flex;flex-direction:row;gap:4px">' + "".join(f'<div style="width:10px;height:50px;border-radius:3px;background:{RED}"></div>' for _ in range(100)) + '</div>')
o.append(say(260, yy + 54, "주문", DB, 25, order=4)); o.append(say(392, yy + 54, "상품 이름 하나, 상품 이름 하나, 상품 이름 하나 …", RED, 25, order=4))
o.append(caption(yy + 136, "목록 1번에 줄마다 N번을 더해서 " + b("N+1 문제", RC) + "라고 불러요. 코드만 보면 멀쩡해서 놓치기 쉬워요", 5, size=35))
d.save("loop", o, "관리자가 주문 옆에 상품 이름도 보여 달라고 했어요. 주문을 꺼낸 다음 for로 돌면서 상품 이름을 하나씩 물었어요. 답은 맞아요. 그런데 주문이 100건이면 SQL이 101번 나가요. 목록에 한 번, 줄마다 한 번씩이라 N+1이라고 불러요. 세는 방법은 이래요. ALTER SYSTEM SET log_statement를 all로 바꾸고 pg_reload_conf()를 부르면 모든 SQL이 기록에 남아요. 요청을 한 번 보내고 docker logs에서 그 SQL이 몇 줄인지 grep -c로 세요. 센 다음에는 RESET으로 꼭 꺼요. 켜 두면 고객 이름 같은 값까지 기록에 쌓이고, 컨테이너를 껐다 켜도 설정이 남아요. 14강의 SQLAlchemy 같은 ORM을 쓰면 이런 SQL이 코드에 안 보여서 더 놓치기 쉬워요." + REALN, part=("p6", "요청 한 번에 SQL이 101번"))

o = d.page("join", P6, "JOIN 한 번이면 이름까지 같이 와요")
t1 = T(96, 190, 1728, rows("join"), 25, "psql · shop_demo")
o.append(t1.html())
o.append(t1.under(1, 0, "JOIN products ON products.id = orders.product_id", SRV))
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd2", PSQL + SC["ambiguous"][0]["cmd"] + ";")] + [(("err" if "ERROR" in l else "out"), l) for l in out("ambiguous").split("\n")], 25, "표 이름을 빼고 쓰면", fade(2))
o.append(t2.html())
o.append(t2.box(3, None, 'column reference "id" is ambiguous', RED))
yy = t2.top + t2.h + 40
o.append(note_box(96, yy, 1728, m("id", RED) + "가 두 표에 다 있어서 어느 쪽인지 몰라요. " + m("orders.id", SRV) + "처럼 표 이름을 앞에 적어요. 그래서 " + m("db.py", INK) + "의 " + m("ORDER_COLS", SRV) + "도 고쳐요.", SRV, 4, 31))
c1 = C(96, yy + 84, 1728, next(l for l in CODE["s214/db.py"].split("\n") if l.startswith("ORDER_COLS")), "db.py", 25, attrs=fade(4))
o.append(c1.html())
d.save("join", o, "SQL 5강의 JOIN이에요. 번호가 같은 줄끼리 옆으로 붙이면 주문과 상품 이름이 한 번에 와요. 두 표를 붙이면 id가 둘이 돼요. 어느 표의 id인지 안 적으면 ambiguous라는 오류가 나요. 애매하다는 뜻이에요. 그래서 우리가 여러 곳에서 쓰는 ORDER_COLS의 칸 이름 앞에 모두 orders.을 붙여요. INSERT 뒤의 RETURNING과 출고 화면의 SELECT에서도 이 이름을 그대로 쓸 수 있어요." + REALN)

o = d.page("final", P6, "SQL 하나로 바꾸고, 답의 모양도 정해요")
LN = NEW[NEW.index("LINES = f"):NEW.index("\n\n\n")]
c1 = C(96, 184, 900, LN, "orders.py", 23)
c2 = C(1020, 184, 804, part_of(CODE["s214/models.py"], "class OrderLine"), "models.py", 23)
RD = part_of(NEW, '@router.get("")', "@router.post")
c3 = C(96, c1.top + c1.h + 18, 1728, RD, "orders.py", 23, lh=1.45)
o += [c1.html(), c2.html(), c3.html()]
o += [c1.box(1, None, "JOIN products ON products.id = orders.product_id", SRV), c2.box(2, None, "productName: str", OR), c3.under(2, None, "list[OrderLine]", OR), c3.box(3, c3.find("{LINES}", 0), "{LINES}", SRV), c3.box(3, c3.find("{LINES}", 1), "{LINES}", SRV)]
d.save("final", o, "같은 SELECT를 관리자와 고객이 함께 쓰니 LINES라는 이름으로 빼 둬요. OrderLine은 Order에 productName을 더한 모양이에요. 파이썬 프로그래밍에서 배운 상속이에요. 주문을 받는 POST는 지금처럼 Order로 답하고, 목록만 OrderLine으로 답해요. 두 SQL의 차이는 WHERE뿐이에요. import에서 OrderLine을 더하는 것을 잊지 마요. f-string으로 붙이는 LINES와 ORDER_COLS는 우리가 코드에 적은 글자라 괜찮아요. 고객이 보낸 값은 지금처럼 %s로만 넣어요.")

o = d.page("result", P6, "101번이 1번이 되고, 답은 그대로예요")
t1 = T(96, 190, 1728, rows("final"), 23, "다른 터미널", min_fs=18)
o.append(t1.html())
o.append(t1.box(1, None, '"productName":"스프링노트"', SRV))
yy = t1.top + t1.h + 60
lt_, jt_ = nums("loop_time")[0], nums("joined_time")[0]
o.append(table(96, yy, 1728, [("주문 100건과 상품 이름", 560), ("주문마다 물어보기", 584), ("JOIN 한 번", 584)], [["보낸 SQL (로그인 확인 빼고)", "101번", "1번"], ["걸린 시간", f"{lt_ * 1000:.0f}ms", f"{jt_ * 1000:.0f}ms"]], 38, 136, attrs=rise(2), colors={(0, 1): RED, (1, 1): RED, (0, 2): SRV, (1, 2): SRV}))
o.append(note_box(96, yy + 440, 1728, "지금은 서버와 데이터베이스가 한 컴퓨터에 있어요. 따로 두면 오갈 때마다 1ms쯤 더 걸려서 " + b("101번은 0.1초가 더 늘어요", RED) + ".", RED, 3, 32))
o.append(caption(yy + 570, "목록을 돌면서 SQL을 보내는 for가 보이면 먼저 의심해요", 4, size=40))
d.save("result", o, f"답에 productName이 붙었고 SQL은 한 번이에요. 주문 100건을 여는 시간은 {lt_ * 1000:.0f}ms에서 {jt_ * 1000:.0f}ms가 됐어요. 같은 컴퓨터라 차이가 작아 보여요. 배포하면 서버와 데이터베이스가 다른 컴퓨터에 있는 일이 많고, 한 번 오갈 때마다 1ms 안팎이 더 붙어요. 1ms는 어림이에요. 줄 수만큼 곱해지는 비용이라는 점이 중요해요. 로그인을 확인하는 SQL은 두 방식에 똑같이 한 번 있어서 표에서 뺐어요." + REALN + TIMEN)

o = d.page("tests", P6, "빨라졌는데 틀리면 소용없어요. 테스트로 지켜요")
TX = CODE["s214/test_order_pages.py"]
c1 = C(96, 184, 1080, part_of(TX, "def test_read_the_rest") + "\n\n\n" + part_of(TX, "def test_pages_hold"), "test_order_pages.py", 24, lh=1.6)
o.append(c1.html())
o += [c1.under(1, None, "&before={ids[1]}", OR), c1.under(2, None, "== [mine]", SRV)]
t1 = T(1200, 184, 624, [("cmd", "uv run pytest -q"), ("err", "(user_id 조건을 뺀 코드)")] + [("err", l) for l in out("tests_broken").split("\n") if l.startswith("FAILED")][:2] + [("err", [l for l in out("tests_broken").split("\n") if "failed" in l][-1].strip("= "))], 21, "일부러 고장 내면", fade(3))
o.append(t1.html())
t2 = T(1200, t1.top + t1.h + 24, 624, [("cmd", "uv run pytest"), ("ok", out("tests_all").split("\n")[-1].strip("= "))], 24, "되돌린 뒤", fade(4))
o.append(t2.html())
o.append(note_box(1200, t2.top + t2.h + 40, 624, b("before로 이어 받기", OR) + "와 " + b("남의 주문이 안 섞이는지", SRV) + "를 봐요. SQL을 고칠 때 WHERE 하나를 빼먹는 실수가 가장 무서워요.", SRV, 4, 30))
d.save("tests", o, "빠르게 고치다가 조건 하나를 빼먹으면 고객에게 남의 주문이 보여요. 그래서 새 테스트 파일을 더해요. 첫 테스트는 세 건을 주문하고 두 건씩 받아서, 다음 쪽에 남은 한 건이 오는지 봐요. 둘째 테스트는 관리자 주문 사이에 고객 주문을 하나 끼워 넣고, 고객에게 자기 것만 보이는지 봐요. user_id 조건을 일부러 빼 보면 새 테스트와 13강의 테스트가 함께 실패해요. 되돌리면 55개가 모두 통과해요. 테스트 데이터베이스에는 줄이 몇 개뿐이라 빠른지는 못 재요. 속도는 EXPLAIN ANALYZE와 부하 시험으로 봐요." + REALN)

o = d.page("steps", P6, "느리다는 신고가 오면 이 순서로 봐요")
ST = [("재요", "서버 기록에서 어느 주소가 몇 ms인지 봐요", "19강의 logs.py"), ("SQL을 찾아요", "오래 걸린 하나인지, 짧은 것이 여러 번인지 봐요", "느린 SQL 기록, 모든 SQL 기록"), ("까닭을 물어요", "Seq Scan인지, 버린 줄이 많은지 봐요", "EXPLAIN ANALYZE"),
      ("하나만 고쳐요", "인덱스, LIMIT, JOIN 가운데 까닭에 맞는 것", "CREATE INDEX …"), ("다시 재요", "같은 방법으로 앞뒤를 견줘요", "load.py")]
for k, (a_, b_, c_) in enumerate(ST):
    y = 200 + k * 128
    o.append(badge(96, y + 6, k + 1, SLATE, 1 + k // 2, 58))
    o.append(p(f"position:absolute;left:190px;top:{y}px;width:340px;font-size:36px;font-weight:900;color:{INK};white-space:nowrap", a_, rise(1 + k // 2)))
    o.append(p(f"position:absolute;left:540px;top:{y + 4}px;width:760px;font-size:30px;line-height:1.4;color:{INK};word-break:keep-all", b_, rise(1 + k // 2)))
    o.append(p(f"position:absolute;left:1300px;top:{y + 8}px;width:524px;font-family:{MONO};font-size:25px;font-weight:700;color:{SRV};white-space:nowrap", c_, rise(1 + k // 2)))
o.append(caption(870, "한꺼번에 셋을 고치면 무엇이 들었는지 몰라요. 하나 고치고 한 번 재요", 4, size=35))
d.save("steps", o, "오늘 한 일을 순서로 적었어요. 신고는 보통 화면이 느려요라는 한마디로 와요. 먼저 서버 기록에서 어느 주소가 느린지 찾아요. 19강에서 요청마다 ms를 남겨 두었지요. 다음은 그 주소가 보낸 SQL이에요. 오래 걸린 하나는 log_min_duration_statement가 잡고, 짧은 것이 여러 번이면 log_statement를 잠깐 all로 켜서 세요. 100ms로 정해 두면 짧은 SQL 101번은 느린 SQL 기록에 안 보여요. 그다음 EXPLAIN ANALYZE로 까닭을 물어요. 고치는 방법은 까닭마다 달라요. 다 읽고 버리면 인덱스, 답이 크면 LIMIT, 여러 번이면 JOIN이에요. 고친 뒤에는 같은 방법으로 다시 재요. 이 세 가지로도 모자랄 때 17강의 캐시를 생각해요.")

# ================================================================ wrap
d.trouble([[e("Seq Scan인데 인덱스가 있어요"), "거의 모든 줄이 맞거나, 칸을 계산했어요", "조건 바꾸기. 줄이 적으면 정상이에요"],
           [e('column reference "id" is ambiguous'), "JOIN한 두 표에 id가 다 있어요", m("orders.id")],
           [e('"orders_user_id_idx" already exists'), "이미 만든 인덱스예요", m("CREATE INDEX IF NOT EXISTS")],
           [e("Input should be less than or equal to 100"), "limit이 100을 넘었어요", "100 이하로 나눠 받기"],
           [e("name 'Query' is not defined"), "import를 빼먹었어요", m("from fastapi import …, Query")],
           [e("401 Unauthorized만 나와요"), "토큰이 비었거나 30분이 지났어요", "다시 로그인해 BOSS와 CUSTOMER 받기"],
           [e("새 주문이 맨 위에 와요"), "순서를 최근 주문부터로 바꿨어요", "정상이에요. 화면에서 뒤집지 않기"]],
          "오늘 자주 만나는 화면이에요. 첫 줄은 고장이 아닐 때가 많아요. 표가 작거나 맞는 줄이 많으면 PostgreSQL이 일부러 다 읽어요. already exists는 같은 이름의 인덱스가 있다는 뜻이에요. 모양을 바꾸고 싶으면 먼저 DROP INDEX로 지워요. IF NOT EXISTS는 이름만 보고 건너뛰니, 옛 모양이 남아 있어도 모르고 지나가요. 부하 시험이 401뿐이면 토큰부터 다시 받아요. 마지막 줄은 오류가 아니라 바뀐 약속이에요. 화면을 만드는 사람에게 미리 알려요.", fs=25, rowh=92)
d.recap([("한 고객의 주문을 찾을 때", "INDEX", "CREATE INDEX orders_user_id_idx ON orders (user_id, id)", DB),
         ("어떻게 찾았는지 볼 때", "EXPLAIN ANALYZE", "Seq Scan, Rows Removed, Execution Time", OR),
         ("목록이 계속 쌓일 때", "LIMIT + before", "WHERE id < %s ORDER BY id DESC LIMIT %s", CLI),
         ("두 표의 값을 같이 보일 때", "JOIN", "JOIN products ON products.id = orders.product_id", SRV),
         ("느린 SQL을 모를 때", "느린 SQL 기록", "log_min_duration_statement = '100'", RED)],
        "21강에서는 쇼핑몰 API가 상품 사진을 받아요. 로그인하지 않은 사람이 보낸 300MB를 서버가 끝까지 받는 장면에서 시작해요.",
        "언제 무엇을 쓰는지 한 표에 모았어요. 해 보기는 출고 화면이에요. 지금은 접수 상태인 주문만 찾는데, 완료된 주문 가운데 최근 스무 건을 보여 주는 주소를 만들어 봐요. 표를 다 읽는지, 어떤 인덱스를 쓰는지 EXPLAIN ANALYZE로 확인해요. 힌트는 WHERE status = '완료' ORDER BY id DESC LIMIT 20이에요. 완료는 거의 모든 줄이지만, 스무 줄만 찾으면 되니 이번에는 다 읽지 않아요. 우리 표에서는 기본 키 인덱스를 큰 번호부터 거꾸로 읽다가 스무 건이 차면 멈췄어요. 다 했으면 TRUNCATE orders로 비워요. 그동안 넣은 내 주문도 함께 지워지니, 남기고 싶으면 먼저 옮겨 둬요. 21강은 주문이 몇 건이든 상관없어요.")
d.cheatsheet("느린 조회 고치기", ("데이터베이스에서", DB, [("EXPLAIN SELECT …", "어떻게 찾을지 계획만 보기"), ("EXPLAIN ANALYZE SELECT …", "진짜로 실행하고 시간까지 보기"), ("CREATE INDEX 이름 ON 표 (칸)", "찾아보기 만들기"), ("DROP INDEX 이름", "안 쓰는 인덱스 지우기"), ("\\d orders", "표의 칸과 인덱스 보기"), ("VACUUM ANALYZE orders", "줄을 많이 넣은 뒤 통계 새로 만들기"), ("TRUNCATE orders", "주문을 모두 비우기")]),
             ("코드에서", SRV, [("Query(default=20, ge=1, le=100)", "받을 줄 수에 위아래 정하기"), ("WHERE id < %s", "마지막으로 본 번호부터 이어 받기"), ("ORDER BY id DESC LIMIT %s", "최근 것부터 정한 만큼만"), ("JOIN products ON …", "for 대신 한 번에 붙이기"), ("orders.id", "두 표에 있는 칸은 표 이름까지"), ("(user_id, id)", "찾는 칸 먼저, 세우는 칸 나중"), ("/orders?limit=2&before=77", "고객이 다음 쪽을 여는 주소")]),
             "오늘 쓴 것만 모았어요. 왼쪽은 psql에서, 오른쪽은 코드와 주소에서 써요. VACUUM ANALYZE는 many_orders.sql이 마지막에 해 줘요. 줄을 많이 넣은 직후에는 PostgreSQL의 통계가 옛것이라 엉뚱한 방법을 고를 수 있어요. 평소에는 저절로 돌아요. 끝낸 코드는 커밋해 둬요. indexes.sql도 같이 올려요. 그래야 다른 사람의 데이터베이스에도 같은 인덱스가 생겨요.", kw=(420, 440))

ORDER = ["cover", "toc", "grown", "where", "crowd", "slowlog", "explain", "fullscan", "really", "pkey", "what", "create", "after", "kitchen", "done", "plus", "cost", "choose",
         "limit", "offset", "shift", "before", "code", "use", "newbie", "two", "which", "loop", "join", "final", "result", "tests", "steps", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, "주문이 100만 건이 되자 3초예요", "grown", "slowlog"), ("Search", OR, "어떻게 찾았는지 묻기", "explain", "pkey"), ("Database", DB, "인덱스로 바로 찾기", "what", "after"),
                 ("Lightbulb", PUR, "인덱스가 있어도 안 쓰는 때", "kitchen", "choose"), ("Archive", CLI, "스무 개씩 나눠 받기", "limit", "which"), ("Link", SRV, "요청 한 번에 SQL이 101번", "loop", "steps")],
         "주문 100만 건에서 느려진 두 요청으로 시작해요. 1파트에서 재고, 2파트에서 데이터베이스에게 어떻게 찾았는지 물어요. 3파트에서 인덱스를 만들고, 4파트에서 인덱스가 안 듣는 때와 값을 봐요. 5파트는 답을 스무 개씩 나눠 주는 방법이고, 6파트는 SQL을 여러 번 보내는 코드를 찾아 고쳐요. 끝에는 막힐 때 보는 표와 한 장 요약이 있어요.")
