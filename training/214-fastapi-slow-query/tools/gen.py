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
REALN = (f" 이 강의의 출력은 uv 0.14.0, Python 3.15.3, FastAPI {V['packages']['fastapi']}, PostgreSQL {V['server'].split()[0]}로 Linux에서 실제로 실행한 결과예요. 경로는 /Users/haneul로 바꿔 적었어요."
         " 시간은 여러 번 재서 중간값을 적었고, 컴퓨터마다 달라요.")   # once, on page 3
NEW, OLD = CODE["s214/orders.py"], CODE["s209/orders.py"]
T1, T2, T3 = "주문 100만 건에서 3초 걸린 목록", "EXPLAIN ANALYZE로 원인 찾기", "인덱스 만들기"
T4, T5, T6 = "인덱스를 쓰지 않는 조회", "목록을 스무 건씩 나눠 보내기", "SQL 101번을 1번으로 줄이기"
P1, P2, P3, P4, P5, P6 = (f"{k + 1}. {t}" for k, t in enumerate((T1, T2, T3, T4, T5, T6)))
own_s, own_b = nums("many", 0)[0], int(re.search(r"(\d+)바이트", out("many", 0))[1])
few_s = nums("few")[0]
gst_s = nums("many", 1)[0]
fin_s = nums("final_time", 0)[0]
SEQ, IDX = ms("scan"), ms("index")
mid_b, mid_a, mid_p = (re.search(r"가운데 고객\s+(\d+)ms", out(k))[1] for k in ("load_before", "load_after", "load_page"))


def short(scene, i=0):
    """A timed curl, its long options cut (the notes give the whole command)."""
    return [("cmd", 'curl … ' + SC[scene][i]["cmd"].split('\\n" ')[1]), ("out", out(scene, i))]


# ---------------------------------------------------------------- cover
art = []
for k, (n, w_, c_) in enumerate((("고치기 전", 720, "#C9605B"), ("인덱스", 330, "#D08A2E"), ("스무 건씩", 40, "#2F9E5B"))):
    y = 350 + k * 140
    art.append(p(f"position:absolute;left:1010px;top:{y}px;font-size:30px;font-weight:700;color:#C9D2E3", n, rise(k + 2)))
    art.append(f'<div{WIPE(k + 2)} style="position:absolute;left:1010px;top:{y + 52}px;width:{w_}px;height:44px;border-radius:10px;background:{c_}"></div>')
d.cover(["느린 조회", "찾아 고치기"], ["PostgreSQL의 실행 계획에서 원인을 찾고", "읽는 행과 보내는 행을 줄여요"], art,
        f"주문이 100만 건 쌓인 쇼핑몰의 주문 목록을 고쳐요. 고치기 전에는 요청 한 번에 {own_s:.0f}초가 걸려요. PostgreSQL이 보여 주는 실행 계획에서 어디가 느린지 확인하고, 읽는 행과 보내는 행을 줄여요. 오른쪽 막대는 설명하려고 그린 그림이고, 실제로 잰 시간은 뒤의 슬라이드에 있어요. 19강까지 만든 ~/shop-api에서 이어서 해요.")

# ================================================================ part 1
o = d.page("grown", P1, f"주문이 100만 건 쌓이자 목록 하나에 {own_s:.0f}초가 걸려요")
t1 = T(96, 196, 1728, short("few"), 30, "2번 터미널 · 주문이 네 건일 때")
t2 = T(96, t1.top + t1.h + 28, 1728, short("many", 0), 30, "주문이 1,000,004건일 때", fade(1))
o += [t1.html(), t2.html(), t2.box(1, 1, out("many", 0).split("초")[0] + "초", RED), t2.under(1, 1, out("many", 0).split("  ")[1], OR)]
yy = t2.top + t2.h + 56
o += [big(96, yy, 520, f"{few_s * 1000:.0f}", "ms", "주문 네 건", SRV, 2), big(700, yy, 520, f"{own_s:.1f}", "초", "주문 100만 건", RED, 2), big(1260, yy, 560, f"{own_b / 1e6:.0f}", "MB", "관리자가 받은 응답의 크기", OR, 2)]
o.append(caption(yy + 226, "코드는 그대로 두고 주문만 네 건에서 100만 건으로 늘렸어요", 3, size=36))
d.save("grown", o, f"관리자가 주문 목록을 볼 때 보내는 GET /orders 요청이에요. 주문이 네 건일 때는 {few_s * 1000:.0f}ms였는데, 연습용 주문 100만 건을 넣고 같은 요청을 보내니 {own_s:.1f}초가 걸렸어요. 응답 크기도 {own_b / 1e6:.0f}MB예요. 주문은 나눠 드리는 many_orders.sql로 넣고, 10초쯤 걸려요. 화면에서는 명령을 줄여 점 세 개로 적었어요. 줄인 부분은 시간과 크기만 출력하는 -s -o /dev/null -w 옵션이고, 전체 명령은 교안의 실습 1에 있어요. 개발할 때는 테이블에 몇 행만 넣고 확인하니까 이런 문제를 모르고 배포하기 쉬워요." + REALN, part=("p1", T1))

o = d.page("where", P1, f"{own_s:.0f}초 가운데 PostgreSQL이 조회한 시간은 {FACTS['admin_parts']['sql_ms'] / 1000:.2f}초예요")
op = FACTS["admin_parts"]
sql_s, py_s, js_s = op["sql_ms"] / 1000, op["fetch"] - op["sql_ms"] / 1000, op["json"]
tot = sql_s + py_s + js_s
xs, x = [], 96
for (n, v_, c_, s_) in (("조회", sql_s, DB, "PostgreSQL"), ("파이썬으로 옮기기", py_s, SRV, "딕셔너리 100만 개"), ("JSON으로 바꾸기", js_s, OR, f"{op['bytes'] / 1e6:.0f}MB")):
    w_ = 1728 * v_ / tot
    o.append(f'<div{WIPE(1)} style="position:absolute;left:{x:.0f}px;top:266px;width:{w_ - 6:.0f}px;height:170px;border-radius:12px;background:{c_}"></div>')
    if w_ < 200:
        o.append(say(x, 212, b(n, c_) + f"  {v_:.2f}초", INK, 30, order=1))
    else:
        o.append(say(x + 28, 290, f"{n}<br>{v_:.2f}초", "#FFFFFF", 38, order=1))
        o.append(say(x, 452, s_, SUB, 30, order=1, weight=400))
    x += w_
o.append(note_box(96, 580, 830, b("응답이 커서 느린 요청", OR) + "<br>관리자의 목록은 주문 100만 건을 모두 보내요. 5파트에서 스무 건씩 보내게 고쳐요.", OR, 2, 37))
o.append(note_box(990, 580, 834, b("찾는 데 오래 걸리는 요청", DB) + "<br>고객의 목록은 그 고객의 주문을 찾느라 100만 행을 읽어요. 2~4파트에서 고쳐요.", DB, 2, 37))
o.append(caption(880, "느린 부분이 다르면 고치는 방법도 달라서, 시간부터 나눠 재요", 3, size=40))
d.save("where", o, f"관리자의 요청을 세 단계로 나눠 쟀어요. PostgreSQL이 100만 행을 읽는 데 {sql_s:.2f}초, 그 행을 받아 파이썬 딕셔너리로 옮기는 데 {py_s:.1f}초, 모델로 검사하고 JSON으로 바꾸는 데 {js_s:.1f}초예요. 보통 데이터베이스부터 의심하지만 여기서는 조회가 가장 짧아요. 관리자의 요청은 큰 응답을 만드느라 느려요. 반대로 고객 한 명의 주문 목록은 응답이 작고, 그 고객의 주문을 찾는 데 시간을 써요. 이 요청은 다음 슬라이드에서 재요. 나눠 잰 코드는 tools/demo.py에 있고, 수업에서 따라 할 필요는 없어요.")

o = d.page("crowd", P1, f"혼자 열면 {gst_s * 1000:.0f}ms, 50명이 함께 열면 {mid_b}ms예요")
t1 = T(96, 196, 1000, short("many", 1), 26, "고객 haneul의 주문 목록")
o.append(t1.html())
o.append(t1.box(1, t1.find("초  "), out("many", 1).split("  ")[0], SRV))
t2 = T(96, t1.top + t1.h + 40, 1000, rows("load_before"), 32, "고객 50명이 요청 500번을 나눠 보내요", fade(2))
o.append(t2.html())
o.append(t2.box(3, t2.find("가운데"), re.search(r"\d+ms", out("load_before"))[0], RED))
o.append(note_box(1150, t1.top + 30, 674, f"혼자 열면 {gst_s * 1000:.0f}ms라서 느린 줄 몰라요.", SRV, 1, 33))
o.append(note_box(1150, t2.top + 20, 674, f"50명이 함께 열면 응답 시간의 중간값이 {mid_b}ms예요.<br><br>요청마다 100만 행을 읽느라 코어가 모자라고, 다른 요청도 함께 늦어져요.", RED, 3, 33))
o.append(caption(t2.top + t2.h + 54, "load.py는 토큰을 보낼 수 있게 고친 새 파일을 받아서 써요", 4, SUB, 31))
d.save("crowd", o, f"고객 haneul의 주문 목록이에요. 주문이 천 건쯤이라 응답은 50KB예요. 혼자 열면 {gst_s * 1000:.0f}ms라서 빠르게 느껴져요. 그런데 고객 50명이 함께 열면 응답 시간의 중간값이 {mid_b}ms로 늘어요. load.py가 출력하는 가운데 고객이 이 중간값이에요. 요청마다 100만 행을 읽으니, 고객이 50명이면 서버가 읽을 양도 50배가 돼요. 혼자 쟀을 때 빨라도 여러 명일 때를 다시 재 봐야 해요. load.py는 19강의 파일에 토큰을 보내는 코드를 추가한 것이라 새로 받아야 해요. 로그인이 필요한 주소에 보낼 때는 명령 앞에 TOKEN을 적어요. 부하 테스트는 내 컴퓨터에서 실행한 서버에만 하세요.")

o = d.page("slowlog", P1, "오래 걸린 SQL을 PostgreSQL 로그에 남기기")
SETQ = "ALTER SYSTEM SET log_min_duration_statement = '100'"
t1 = T(96, 196, 1728, [("cmd2", PSQL + SETQ + ";"), ("out", "ALTER SYSTEM"), ("cmd2", PSQL + "SELECT pg_reload_conf();")], 30, "psql · shop_demo")
o.append(t1.html())
o.append(t1.under(1, 0, "'100'", OR))
o.append(t1.tag(1, 0, "100ms를 넘긴 SQL만 남겨요", OR, size=28))
t2 = T(96, t1.top + t1.h + 44, 1728, [("cmd", "docker logs --since 1m my-pg")] + [("out", l) for l in out("slow_log").split("\n") if "duration" in l][:1], 25, "2번 터미널 · 주문 목록을 한 번 연 뒤", fade(2), min_fs=25)
o.append(t2.html())
dur = re.search(r"duration: ([\d.]+) ms", out("slow_log"))[0]
o.append(t2.box(3, None, dur, RED))
yy = t2.top + t2.h + 60
o.append(note_box(96, yy, 830, b("걸린 시간과 SQL이 한 줄로 남아요") + "<br>코드에서 이 SQL을 보내는 곳을 찾아요.", DB, 3, 34))
o.append(note_box(990, yy, 834, b("확인한 뒤에는 설정을 되돌려요", OR) + "<br>" + m("ALTER SYSTEM RESET log_min_duration_statement", OR) + "<br>되돌린 다음 pg_reload_conf()를 다시 실행해요.", OR, 4, 30))
o.append(why("문의에는 느린 화면만 나와 있어서, 그 화면이 보낸 SQL은 로그에서 찾아야 해요.", 5))
d.save("slowlog", o, f"느린 SQL은 PostgreSQL 로그에서 찾을 수 있어요. log_min_duration_statement는 여기에 적은 시간보다 오래 걸린 SQL만 로그에 남기는 설정이고, 단위는 ms예요. ALTER SYSTEM으로 값을 바꾸고 pg_reload_conf()로 설정을 다시 읽게 하면 PostgreSQL을 다시 시작하지 않아도 돼요. 두 줄은 psql에서 하나씩 실행해요. 주문 목록을 한 번 연 뒤 docker logs를 보면 걸린 시간과 SQL이 한 줄로 남아 있어요. 여기 나온 시간은 결과를 모두 보낼 때까지 걸린 시간이라, 4쪽에서 조회만 잰 {sql_s:.2f}초보다 길어요. 실제 서비스에서는 보통 몇백 ms로 정해 두고 계속 켜 둬요. SQL에 고객 정보가 섞여 남을 수 있으니 로그를 볼 수 있는 사람도 정해 두세요. 연습에서는 확인한 뒤 설정을 되돌려요.")

# ================================================================ part 2
MINE = "EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1"
o = d.page("explain", P2, "실행 계획에서 확인할 세 가지")
rr = plan("scan", cost=True)
t1 = T(96, 190, 1728, rr, 24, "psql · shop_demo", min_fs=20)
o.append(t1.html())
i1, i2, i3 = t1.find("Parallel Seq Scan"), t1.find("Rows Removed"), t1.find("Execution Time")
o += [t1.box(1, i1, "Parallel Seq Scan", RED), t1.box(2, i2, t1.rows[i2][1].strip(), OR), t1.box(3, i3, t1.rows[i3][1].strip(), SRV)]
yy = t1.top + t1.h + 26
W3 = 556
o += [note_box(96, yy, W3, b("행을 찾은 방법", RED) + "<br>Seq Scan은 테이블을 처음부터 끝까지 읽었다는 뜻이에요", RED, 1, 29),
      note_box(96 + W3 + 30, yy, W3, b("읽고 버린 행", OR) + "<br>프로세스 세 개가 나눠 읽고, 저마다 33만 행을 버렸어요", OR, 2, 29),
      note_box(96 + 2 * (W3 + 30), yy, W3, b("걸린 시간", SRV) + f"<br>{SEQ:.0f}ms예요. 인덱스를 만든 뒤에 다시 재서 비교해요", SRV, 3, 29)]
d.save("explain", o, f"SQL 앞에 EXPLAIN ANALYZE를 붙이면 조회 결과 대신 실행 계획이 나와요. 실행 계획은 PostgreSQL이 행을 어떤 방법과 순서로 찾았는지 적은 거예요. SQL 6강에서 읽어 본 화면이고, 여기서는 세 가지만 확인해요. 먼저 Scan이 들어간 줄에서 찾은 방법을 봐요. Seq Scan은 테이블을 처음부터 끝까지 읽었다는 뜻이고, 앞의 Parallel은 여러 프로세스가 나눠 읽었다는 뜻이에요. Rows Removed by Filter는 읽었지만 조건에 맞지 않아 버린 행의 수예요. loops=3이라서 프로세스 세 개가 저마다 이만큼 버렸고, 모두 더하면 100만 행에 가까워요. 맨 아래 Execution Time은 실제로 걸린 시간이에요. cost는 PostgreSQL이 예상한 값이고 시간 단위가 아니에요. Workers 줄은 컴퓨터의 코어 수에 따라 다르게 나와요.", part=("p2", T2))

o = d.page("fullscan", P2, "주문 986건을 찾으려고 100만 행을 모두 읽었어요")
import random
R_ = random.Random(20)
cols, rws, sz, gp = 54, 13, 26, 6
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1728px;height:{rws * (sz + gp)}px">' + "".join(
    f'<div style="position:absolute;left:{c * (sz + gp)}px;top:{r * (sz + gp)}px;width:{sz}px;height:{sz}px;border-radius:5px;background:{CLI if (r * cols + c) in hit else "#DAD6CB"}"></div>'
    for hit in [set(R_.sample(range(cols * rws), 9))] for r in range(rws) for c in range(cols)) + '</div>')
yy = 200 + rws * (sz + gp) + 24
o.append(say(96, yy, "파란 네모가 haneul의 주문이에요. 어디에 있는지 알 수 없어서 끝까지 읽어요", SUB, 28, weight=400))
o += [big(96, yy + 76, 520, "986", "건", "찾은 주문", CLI, 1), big(700, yy + 76, 520, "999,018", "건", "읽고 버린 주문", RED, 1), big(1330, yy + 76, 490, f"{SEQ:.0f}", "ms", "조회 한 번에 걸린 시간", OR, 1)]
o.append(caption(yy + 270, "찾는 주문이 하나뿐이어도 테이블을 끝까지 읽어서, 주문이 쌓일수록 느려져요", 2, size=34))
d.save("fullscan", o, "앞 슬라이드의 실행 계획을 그림으로 나타냈어요. 네모 수는 설명하려고 정한 것이고, 아래 숫자는 실제로 잰 값이에요. 고객 번호가 1인 주문이 어디에 있는지 알 방법이 없어서 PostgreSQL은 테이블을 처음부터 끝까지 읽어요. 986건을 찾으려고 99만 9천 건을 읽고 버렸어요. 주문이 200만 건으로 늘면 시간도 두 배쯤 걸리고, 고객의 주문이 하나뿐이어도 읽는 양은 같아요.")

o = d.page("really", P2, "EXPLAIN ANALYZE를 붙이면 SQL이 실제로 실행돼요")
t1 = T(96, 196, 1100, cmd_row("really", 0) + [("ok", "접수")] + plan("really", 1)[:3] + [("dim", "(아래는 줄였어요)")] + cmd_row("really", 2) + [("err", "완료")], 25, "psql · shop_demo")
o.append(t1.html())
o.append(t1.under(1, t1.find("UPDATE"), "UPDATE", RED))
o.append(t1.box(2, t1.find("완료", 1), "완료", RED))
o.append(note_box(1250, t1.y(0) - 20, 574, "1번 주문은 접수 상태였어요", INK, None, 31))
o.append(note_box(1250, t1.y(t1.find("완료", 1)) - 60, 574, b("실행 계획만 보려 했는데 완료로 바뀌었어요", RED), RED, 2, 31))
yy = t1.top + t1.h + 56
o.append(table(96, yy, 1728, [("입력한 SQL", 820), ("실제로 실행하나요", 440), ("시간이 나오나요", 468)],
               [[m("EXPLAIN SELECT …"), "아니요. 계획만 세워요", "안 나와요"], [m("EXPLAIN ANALYZE SELECT …"), "네", "나와요"], [m("BEGIN; EXPLAIN ANALYZE UPDATE …; ROLLBACK;"), "네. 실행한 뒤 되돌려요", "나와요"]], 30, 108, attrs=STAGGER(3, 90), colors={(1, 1): SRV, (2, 1): SRV}))
d.save("really", o, "ANALYZE를 붙이면 걸린 시간을 재려고 SQL을 실제로 실행해요. SELECT에 붙이면 문제가 없지만 UPDATE나 DELETE에 붙이면 데이터가 바뀌어요. 화면에서는 접수였던 1번 주문이 완료로 바뀌었어요. 데이터를 바꾸는 SQL의 계획을 보고 싶으면 ANALYZE를 빼고 EXPLAIN만 붙이거나, SQL 8강에서 배운 트랜잭션을 써서 BEGIN과 ROLLBACK 사이에서 실행해요. ROLLBACK으로 되돌려도 실행하는 동안에는 행이 잠기고, INSERT라면 주문 번호도 하나 쓰여요. 고객이 쓰는 데이터베이스에서는 SELECT에만 붙이세요.")

o = d.page("pkey", P2, f"기본 키로 찾으면 {ms('pkey'):.2f}ms예요")
t1 = T(96, 196, 1728, plan("pkey"), 31, "psql · shop_demo")
o.append(t1.html())
o += [t1.box(1, t1.find("Index Scan"), "Index Scan using orders_pkey", SRV), t1.under(2, t1.find("Index Cond"), "Index Cond: (id = 500000)", OR)]
yy = t1.top + t1.h + 90
t2 = T(96, yy, 1000, [("cmd2", PSQL + "\\d orders")] + [("out", l) for l in out("describe").split("\n") if "Indexes" in l or "orders_pkey" in l], 30, "psql · shop_demo", fade(3))
o.append(t2.html())
o.append(t2.box(3, 2, '"orders_pkey" PRIMARY KEY, btree (id)', SRV))
o.append(note_box(1160, yy + 14, 664, b("기본 키에는 인덱스가 자동으로 생겨요", SRV) + "<br>테이블을 만들 때 PRIMARY KEY를 적으면 PostgreSQL이 " + m("orders_pkey", SRV) + "를 만들어요.", SRV, 3, 34))
o.append(caption(yy + t2.h + 100, "user_id로 찾을 때도 인덱스가 있으면 테이블을 모두 읽지 않아도 돼요", 4, size=38))
d.save("pkey", o, f"같은 테이블인데 주문 번호로 찾으면 {ms('pkey'):.2f}ms예요. Seq Scan이 있던 자리에 Index Scan이 나왔고, orders_pkey라는 인덱스를 썼다고 적혀 있어요. 우리가 만든 인덱스는 아니에요. 테이블을 만들 때 기본 키를 적으면 PostgreSQL이 자동으로 만들어요. psql에서 역슬래시 d와 테이블 이름을 입력하면 Indexes 아래에서 확인할 수 있어요. 여기서부터는 실행 계획에서 cost와 Buffers 같은 부분을 줄였어요. 내 화면에는 rows=986.00처럼 소수점이 붙어 나오는데, PostgreSQL 18부터 그렇게 표시해요.")

# ================================================================ part 3
o = d.page("what", P3, "인덱스는 열의 값을 순서대로 저장해요")
bx, by = 96, 210
o.append(p(f"position:absolute;left:{bx}px;top:{by}px;font-size:32px;font-weight:900;color:{DB}", "인덱스: user_id 순서로 정렬했어요"))
IDXR = [("1", "24, 1810, 2977 …"), ("2", "933, 1204, 5120 …"), ("3", "77, 402, 9001 …"), ("…", ""), ("1002", "18, 650, 7730 …")]
for k, (u, pl) in enumerate(IDXR):
    y = by + 70 + k * 78
    hot = k == 0
    o.append(f'<div style="position:absolute;left:{bx}px;top:{y}px;width:760px;height:66px;box-sizing:border-box;border-radius:10px;border:3px solid {CLI if hot else LINE};background:#FFFFFF;display:flex;align-items:center;padding:0 28px;gap:36px">'
             + p(f"width:180px;font-family:{MONO};font-size:27px;font-weight:700;color:{CLI if hot else INK};white-space:nowrap", ("고객 " + u) if u != "…" else "…") + p(f"font-family:{MONO};font-size:26px;color:{SUB};white-space:nowrap", pl) + '</div>')
o.append(p(f"position:absolute;left:1180px;top:{by}px;font-size:32px;font-weight:900;color:{DB}", "orders 테이블: 저장한 순서예요"))
for k, (n, u) in enumerate((("24", "고객 1"), ("25", "고객 640"), ("…", ""), ("1810", "고객 1"), ("…", ""), ("2977", "고객 1"))):
    y = by + 70 + k * 65
    hot = u == "고객 1"
    o.append(f'<div style="position:absolute;left:1180px;top:{y}px;width:644px;height:54px;box-sizing:border-box;border-radius:10px;border:3px solid {CLI if hot else LINE};background:#FFFFFF;display:flex;align-items:center;padding:0 28px;gap:36px">'
             + p(f"width:150px;font-family:{MONO};font-size:25px;font-weight:700;color:{INK}", n) + p(f"font-size:25px;color:{CLI if hot else SUB}", u) + '</div>')
for k in (0, 3, 5):
    o.append(arrow(bx + 770, by + 103, 1168, by + 97 + k * 65, CLI, 1, 4, 16))
o.append(note_box(96, 720, 830, b("값이 정렬돼 있어서", DB) + " 찾을 범위를 절반씩 줄일 수 있어요. 100만 행이어도 스무 번이면 찾아요.", DB, 2, 30))
o.append(note_box(990, 720, 834, b("인덱스에 적힌 위치의 행만", CLI) + " 테이블에서 읽어요. 나머지 99만 9천 행은 읽지 않아요.", CLI, 2, 30))
o.append(caption(880, "이 구조를 B-tree라고 해요. " + m("CREATE INDEX") + "에 종류를 적지 않으면 B-tree로 만들어요", 3, size=32))
d.save("what", o, "인덱스는 열의 값을 순서대로 정렬하고, 그 값이 든 행이 테이블의 어디에 있는지 함께 저장해요. 값이 정렬돼 있으면 중간을 확인해 앞쪽인지 뒤쪽인지 정하는 방법으로 찾을 범위를 빠르게 줄일 수 있어요. 찾은 다음에는 적힌 위치의 행만 테이블에서 읽어요. 그림의 번호는 설명하려고 정한 값이에요. 실제 B-tree는 한 번에 수백 갈래로 나누기 때문에 100만 행이어도 서너 단계면 찾아요. RAG 4강에서 본 HNSW도 인덱스예요. HNSW는 비슷한 벡터를 찾는 데 쓰고 구조가 달라요.", part=("p3", T3))

o = d.page("create", P3, f"인덱스를 만들자 {SEQ:.0f}ms가 {IDX:.1f}ms로 줄었어요")
t0 = T(96, 190, 1728, rows("create"), 30, "psql · shop_demo")
o.append(t0.html())
o += [t0.under(1, 0, "orders_user_idx", OR), t0.under(1, 0, "orders (user_id)", DB)]
t1 = T(96, t0.top + t0.h + 24, 1728, plan("index"), 27, "같은 조회를 다시", fade(2))
o.append(t1.html())
o += [t1.box(3, t1.find("Bitmap Index Scan"), "Bitmap Index Scan on orders_user_idx", SRV), t1.box(3, t1.find("Execution"), t1.rows[t1.find("Execution")][1], SRV)]
yy = t1.top + t1.h + 36
o.append(note_box(96, yy, 830, "이름은 " + m("테이블_열_idx", OR) + "로 지어요<br>이름만 보고 어느 열의 인덱스인지 알 수 있어요.", OR, 4, 31))
o.append(note_box(990, yy, 834, m("Rows Removed", RED) + "가 없어졌어요<br>조건에 맞는 986행만 읽었어요.", SRV, 4, 31))
o.append(caption(yy + 140, "SQL과 파이썬 코드는 고치지 않았어요. 인덱스를 쓸지는 PostgreSQL이 정해요", 5, size=33))
d.save("create", o, f"CREATE INDEX 뒤에 인덱스 이름을 적고, ON 뒤에 테이블과 열을 적어요. 인덱스를 만들고 같은 조회를 다시 실행하니 {SEQ:.0f}ms가 {IDX:.1f}ms로 줄었어요. 이번 실행 계획에는 Bitmap Index Scan이 나와요. 인덱스에서 행의 위치를 모두 모은 다음, 테이블에서 그 위치만 차례로 읽는 방법이에요. 찾을 행이 천 개쯤일 때 자주 나와요. Index Scan이나 Bitmap Index Scan이 보이고 Rows Removed가 없으면 인덱스를 잘 쓴 거예요. SQL과 파이썬 코드는 그대로 뒀어요. 어떤 방법으로 찾을지는 PostgreSQL이 통계를 보고 정해요. 100만 행에 인덱스를 만드는 데 1초도 걸리지 않았어요.")

o = d.page("after", P3, f"50명이 함께 열 때는 {mid_b}ms가 {mid_a}ms로 줄었어요")
t1 = T(96, 196, 850, rows("load_before"), 28, "인덱스가 없을 때")
t2 = T(974, 196, 850, rows("load_after"), 28, "인덱스를 만든 뒤", fade(1))
o += [t1.html(), t2.html(), t1.box(1, 3, mid_b + "ms", RED), t2.box(1, 3, mid_a + "ms", SRV)]
yy = t1.top + t1.h + 60
o.append(p(f"position:absolute;left:96px;top:{yy}px;font-size:30px;font-weight:700;color:{INK}", "응답 시간의 중간값"))
mx = max(int(mid_b), int(mid_a))
for k, (n, v_, c_) in enumerate((("없을 때", int(mid_b), RED), ("만든 뒤", int(mid_a), SRV))):
    o.append(bar(330, yy + 70 + k * 96, 1200 * v_ / mx, 72, c_, 2, label_=n, value=f"{v_}ms", fs=28))
o.append(note_box(96, yy + 300, 1728, f"조회 시간은 {SEQ / IDX:.0f}분의 1로 줄었지만 응답 시간은 40%쯤 줄었어요. 남은 시간에는 " + b("주문 986건을 파이썬으로 옮기고 JSON으로 바꿔요", OR) + ". 보내는 주문을 줄여야 더 빨라져요.", OR, 3, 34))
d.save("after", o, f"같은 부하 테스트를 다시 했더니 응답 시간의 중간값이 {mid_b}ms에서 {mid_a}ms로 줄었어요. 조회 시간은 {SEQ / IDX:.0f}분의 1이 됐는데 응답 시간은 그만큼 줄지 않았어요. 조회한 다음에도 주문 986건을 파이썬으로 옮기고 JSON으로 바꾸는 일이 남아 있기 때문이에요. 이 시간은 인덱스로 줄일 수 없고, 5파트에서 스무 건씩만 보내면 줄어요. 한 곳을 고친 뒤에는 같은 테스트를 다시 해서 다음으로 느린 곳을 찾아요.")

# ================================================================ part 4
KQ = "SELECT id, product_id, qty, status FROM orders WHERE id > 0 AND status = '접수' ORDER BY id"
o = d.page("kitchen", P4, "출고 화면을 처음 열 때도 100만 행을 읽어요")
c1 = C(96, 190, 1728, "\n".join(l.strip() if l.strip().startswith("sql") else l for l in ['sql = f"SELECT {ORDER_COLS} FROM orders WHERE id > %s AND status = \'접수\' ORDER BY id"']), "packing.py", 30)
o.append(c1.html())
o.append(c1.box(1, 0, "status = '접수'", OR))
t1 = T(96, c1.top + c1.h + 22, 1728, [("cmd2", PSQL + "CREATE INDEX orders_status_id_idx ON orders (status, id);"), ("out", "CREATE INDEX")], 30, "psql · shop_demo", fade(2))
o.append(t1.html())
o.append(t1.under(2, 0, "(status, id)", OR))
kb, ka = ms("packing_before"), ms("packing_after")
yy = t1.top + t1.h + 60
o += [big(96, yy, 540, f"{kb:.0f}", "ms", "인덱스가 없을 때. 100만 행을 읽어요", RED, 3, 104), big(700, yy, 500, f"{ka:.2f}", "ms", "인덱스를 만든 뒤. 34행만 읽어요", SRV, 3, 104)]
o.append(note_box(1260, yy + 10, 564, "주문 100만 건 가운데 " + b("접수", OR) + "는 34건이에요. 찾을 행이 적을수록 인덱스의 효과가 커요.", OR, 4, 33))
o.append(caption(yy + 260, "인덱스가 없고 접수된 주문도 없으면, 1초마다 100만 행을 다시 읽어요", 5, size=34))
d.save("kitchen", o, f"16강에서 만든 출고 화면은 새 주문이 있는지 1초마다 조회해요. packing.py의 find_new_orders 함수가 이 SQL을 보내요. 화면을 처음 열면 마지막으로 받은 주문 번호가 0이라서 접수 상태인 주문을 모두 찾아요. 인덱스가 없을 때는 {kb:.0f}ms였고, status와 id를 묶은 인덱스를 만드니 {ka:.2f}ms가 됐어요. 완료된 주문은 100만 건에 가깝고 접수는 34건뿐이라 찾을 행이 아주 적어요. 열 두 개를 묶는 이유는 5파트에서 다시 설명해요. 주문을 한 번 받은 다음에는 마지막 번호보다 큰 주문만 찾으면 되니까, 기본 키 인덱스만으로도 {ms('packing_next'):.2f}ms예요. 그런데 접수된 주문이 하나도 없으면 마지막 번호가 계속 0이에요. 인덱스가 없다면 주문이 없는 날에 1초마다 테이블을 모두 읽게 돼요.", part=("p4", T4))

o = d.page("done", P4, "대부분의 행을 찾을 때는 인덱스를 쓰지 않아요")
t1 = T(96, 190, 1160, plan("done"), 26, "psql · shop_demo")
o.append(t1.html())
o.append(t1.box(1, t1.find("Seq Scan"), "Seq Scan on orders", OR))
t2 = T(1290, 190, 534, [("cmd2", PSQL + "SELECT status, count(*) …")] + [("out", l) for l in out("status_count").split("\n")], 23, "psql · shop_demo", fade(2))
o.append(t2.html())
yy = max(t1.top + t1.h, t2.top + t2.h) + 50
for k, (n, a_, c_, tx) in enumerate((("접수 34건", 12, SRV, "인덱스에서 34행의 위치를 찾아 그 행만 읽어요"), ("완료 999,970건", 1300, OR, "인덱스와 테이블을 번갈아 읽는 것보다 테이블만 처음부터 읽는 편이 빨라요"))):
    y = yy + k * 134
    o.append(say(96, y, n, INK, 29, order=3))
    o.append(f'<div style="position:absolute;left:400px;top:{y}px;width:1424px;height:44px;border-radius:8px;background:#E4E0D6"></div>')
    o.append(f'<div{WIPE(3)} style="position:absolute;left:400px;top:{y}px;width:{1424 if k else 10}px;height:44px;border-radius:8px;background:{c_}"></div>')
    o.append(say(400, y + 50, tx, c_, 27, order=3))
o.append(caption(yy + 280, "Seq Scan이 나왔다고 모두 문제는 아니에요. PostgreSQL이 더 빠른 방법을 골랐어요", 4, size=33))
d.save("done", o, "앞에서 status 인덱스를 만들었는데도 완료된 주문을 찾을 때는 Seq Scan이 나왔어요. 100만 행 가운데 99만 9,970행이 완료 상태라서, 인덱스와 테이블을 번갈아 읽는 것보다 테이블을 처음부터 읽는 편이 빨라요. PostgreSQL은 값마다 행이 얼마나 있는지 통계로 저장해 두고, 그 통계를 보고 빠른 방법을 골라요. 성별이나 예, 아니요처럼 값이 두세 가지이고 고르게 나뉜 열에는 인덱스를 만들어도 거의 쓰이지 않아요. 접수처럼 드문 값을 자주 찾는다면 만들 만해요. 몇백 행뿐인 작은 테이블에서도 Seq Scan이 나오는데, 이때도 그대로 두면 돼요.")

o = d.page("plus", P4, "조건에서 열을 계산하면 인덱스를 쓰지 못해요")
t1 = T(96, 196, 1728, plan("plus"), 25, "psql · shop_demo · user_id 인덱스가 있어요")
o.append(t1.html())
o += [t1.box(1, 0, "user_id + 0 = 1", RED), t1.box(2, t1.find("Seq Scan"), "Parallel Seq Scan", RED)]
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 1728, "인덱스에는 " + m("user_id", DB) + "의 값만 있고 " + m("user_id + 0", RED) + "을 계산한 값은 없어요. 그래서 행마다 계산하면서 확인해요.", RED, 2, 32))
o.append(table(96, yy + 84, 1728, [("인덱스를 쓰지 못하는 조건", 680), ("인덱스를 쓸 수 있게 바꾼 조건", 1048)],
               [[m("WHERE user_id + 0 = 1", RED), m("WHERE user_id = 1", SRV)], [m("WHERE price * 2 > 9000", RED), m("WHERE price > 4500", SRV)], [m("WHERE date(ordered_at) = '2026-12-30'", RED), m("WHERE ordered_at >= '2026-12-30' AND ordered_at < '2026-12-31'", SRV)]], 27, 74, attrs=STAGGER(3, 90)))
o.append(caption(yy + 400, "열은 그대로 두고, 계산은 비교하는 값 쪽에서 해요", 4, size=36))
d.save("plus", o, "조건에서 열을 계산하거나 함수로 감싸도 인덱스를 쓰지 못해요. 인덱스에 저장된 값과 달라지기 때문이에요. 0을 더하는 조건은 설명하려고 만든 예제지만, 날짜 열을 date()로 감싸는 실수는 업무에서도 자주 나와요. 이때는 열을 그대로 두고 그날 0시부터 다음 날 0시 전까지로 범위를 적어요. 표의 아래 두 줄은 문법 예제예요. 우리 orders 테이블에는 날짜 열이 없어요. 꼭 계산한 값으로 찾아야 한다면 계산 결과에 인덱스를 만드는 방법도 있는데, 이 강의에서는 다루지 않아요.")

i0, i2_ = sorted(FACTS["insert_none"])[2], sorted(FACTS["insert_two"])[2]
o = d.page("cost", P4, "인덱스가 늘면 저장이 느려지고 디스크도 더 써요")
t1 = T(96, 190, 1728, rows("size"), 26, "psql · shop_demo")
o.append(t1.html())
o.append(t1.box(1, t1.find("50 MB"), out("size").split("\n")[2].split("|")[1].strip(), OR))
yy = t1.top + t1.h + 60
o.append(say(96, yy, "주문 10만 건을 한꺼번에 저장한 시간", INK, 30, order=2))
for k, (n, v_, c_) in enumerate((("기본 키만", i0, SRV), ("인덱스 두 개 추가", i2_, OR))):
    o.append(bar(400, yy + 80 + k * 116, 1150 * v_ / i2_, 88, c_, 2, label_=n, value=f"{v_ / 1000:.2f}초", fs=28))
o.append(note_box(96, yy + 360, 830, b("행을 저장하거나 고칠 때마다", OR) + " 인덱스도 함께 고쳐요. 인덱스 수만큼 할 일이 늘어요.", OR, 3, 35))
o.append(note_box(990, yy + 360, 834, b("느린 조회에 필요한 열에만", SRV) + " 만들어요. 쓰지 않는 인덱스는 " + m("DROP INDEX 이름") + "으로 지워요.", SRV, 3, 35))
d.save("cost", o, f"인덱스는 테이블과 따로 디스크에 저장돼요. 100만 행으로 만든 user_id 인덱스의 크기는 7MB쯤이에요. 주문을 저장할 때마다 테이블에 한 행을 쓰고 인덱스에도 값을 추가하기 때문에 저장 시간도 늘어요. 10만 건을 한꺼번에 저장하니 {i0 / 1000:.2f}초에서 {i2_ / 1000:.2f}초로 늘었어요. 주문을 한 건씩 받을 때는 느끼기 어려운 차이지만, 모든 열에 인덱스를 만들면 그만큼 더해져요. 느린 조회를 먼저 찾고, 그 조회의 WHERE와 ORDER BY에 맞춰 하나씩 만드세요.")

o = d.page("choose", P4, "인덱스를 만들 열 고르기")
CH = [("WHERE에 자주 나오는 열", "user_id = %s", "만들어요", SRV), ("다른 테이블을 가리키는 외래 키", "product_id, user_id", "자동으로 생기지 않으니, 조회에 쓰면 만들어요", SRV), ("UNIQUE를 적은 열", "users.name", "이미 있어서 만들지 않아요", OR),
      ("값이 두세 가지이고 고르게 섞인 열", "sold_out", "만들어도 거의 쓰이지 않아요", RED), ("몇백 행뿐인 작은 테이블", "products", "모두 읽는 편이 더 빨라요", RED)]
o.append(table(96, 196, 1728, [("열의 특징", 640), ("우리 문구의 예", 460), ("인덱스를 만들까요", 628)], [[e(a_), m(b_), e(c_)] for a_, b_, c_, _ in CH], 30, 100, attrs=STAGGER(1, 110), colors={(k, 2): q[3] for k, q in enumerate(CH)}))
o.append(caption(812, "만들기 전과 후에 " + m("EXPLAIN ANALYZE") + "를 실행해 시간을 비교해요", 2, size=36))
o.append(note_box(96, 892, 1728, "운영 중인 테이블에는 " + m("CREATE INDEX CONCURRENTLY", OR) + "로 만들어요. CONCURRENTLY를 빼면 인덱스를 만드는 동안 주문을 저장하지 못해요.", OR, 3, 29))
d.save("choose", o, "어떤 열에 인덱스를 만들지 정할 때 보는 표예요. WHERE에 자주 나오는 열부터 확인해요. 인덱스는 기본 키와 UNIQUE를 적은 열에만 자동으로 생기고, user_id처럼 다른 테이블을 가리키는 외래 키에는 생기지 않아요. users의 name은 UNIQUE라서 이미 인덱스가 있어요. 품절 여부처럼 참과 거짓뿐인 열이나 상품처럼 행이 적은 테이블에는 만들지 않아요. 인덱스를 만드는 동안에는 그 테이블에 행을 저장할 수 없어요. 연습에서는 1초도 걸리지 않지만 수억 행이면 몇 분이 걸려요. 운영 중인 서비스에서는 CONCURRENTLY를 붙여요. 시간은 더 걸리지만 그동안에도 고객이 주문할 수 있어요. 만들다가 실패하면 쓸 수 없는 인덱스가 남아요. 역슬래시 d의 결과에 INVALID가 보이면 지우고 다시 만드세요.")

# ================================================================ part 5
o = d.page("limit", P5, "화면에 보이는 스무 건만 보내기")
o.append(nbox(96, 230, 330, 156, "주문 100만 건", DB, "모두 읽어요", fs=30, mono=False))
o.append(arrow(446, 308, 700, 308, RED, 1, 26, 40))
o.append(label(570, 222, f"{own_b / 1e6:.0f}MB", RED, 1, 28))
o.append(nbox(720, 230, 330, 156, "쇼핑몰 API", SRV, "모두 JSON으로 바꿔요", fs=30, mono=False))
o.append(arrow(1070, 308, 1320, 308, RED, 1, 26, 40))
o.append(nbox(1340, 230, 484, 156, "관리자 화면", CLI, "위의 스무 건만 보여요", fs=30, mono=False))
o.append(nbox(96, 520, 330, 156, "주문 100만 건", DB, "ORDER BY id DESC", 2, fs=30, mono=False))
o.append(arrow(446, 598, 700, 598, SRV, 2, 5, 18)); o.append(label(570, 530, "20행", SRV, 2, 28, mono=False))
o.append(nbox(720, 520, 330, 156, "쇼핑몰 API", SRV, "스무 건만 바꿔요", 2, fs=30, mono=False))
o.append(arrow(1070, 598, 1320, 598, SRV, 2, 5, 18)); o.append(label(1195, 530, "1KB", SRV, 2, 28))
o.append(nbox(1340, 520, 484, 156, "관리자 화면", CLI, "더 보기를 누르면 다음 스무 건", 2, fs=30, mono=False))
o.append(note_box(96, 770, 1728, "SQL 1강의 " + m("LIMIT", OR) + "으로 행 수를 제한해요. 요청에 개수를 적지 않으면 " + b("최근 주문 스무 건", OR) + "을 보내요.", OR, 3, 34))
o.append(caption(920, "목록을 이렇게 나눠 보내는 방식을 " + b("페이지네이션(pagination)", RC) + "이라고 해요", 4, size=38))
d.save("limit", o, f"관리자의 요청이 {own_s:.0f}초 걸린 이유는 큰 응답을 만들었기 때문이에요. 화면에는 한 번에 스무 건쯤 보이는데 100만 건을 모두 보내고 있었어요. 데이터베이스에서 조회할 때부터 LIMIT으로 줄이면, 파이썬으로 옮기는 시간과 JSON으로 바꾸는 시간도 함께 줄어요. 모두 조회한 다음 파이썬에서 앞의 스무 개만 고르면 파이썬으로 옮기는 시간은 그대로예요. 순서도 바꿔요. 지금까지는 오래된 주문부터 보냈는데, 첫 페이지에 최근 주문이 나와야 관리자가 바로 확인할 수 있어요.", part=("p5", T5))

OF = FACTS["offset"]
o = d.page("offset", P5, "OFFSET은 뒤 페이지로 갈수록 느려져요")
t1 = T(96, 190, 1728, plan("offset900000"), 20, "psql · shop_demo")
o.append(t1.html())
o += [t1.under(1, 0, "OFFSET 900000", OR), t1.box(2, t1.find("Index Scan Backward"), "rows=900020", RED)]
yy = t1.top + t1.h + 40
o.append(say(96, yy, "건너뛴 행 수와 걸린 시간", INK, 30, order=3))
xs = [("0", "0행"), ("1000", "1,000행"), ("100000", "10만 행"), ("500000", "50만 행"), ("900000", "90만 행")]
for k, (q, n) in enumerate(xs):
    v_ = OF[q]
    o.append(bar(300, yy + 66 + k * 82, 1250 * v_ / OF["900000"], 58, RED if k == 4 else GRAY, 3, label_=n, value=f"{v_:.2f}ms" if v_ < 1 else f"{v_:.0f}ms", fs=26))
o.append(note_box(1000, yy + 74, 824, b("건너뛸 행도 하나씩 읽어요", RED) + "<br>20행을 보내려고 90만 20행을 읽었어요.", RED, 4, 32))
d.save("offset", o, f"SQL 1강에서 배운 OFFSET은 앞의 행을 건너뛰어요. 페이지 번호가 있는 화면은 보통 LIMIT 20 OFFSET 40처럼 조회해요. 앞 페이지는 빠르지만 90만 행을 건너뛰면 {OF['900000']:.0f}ms가 걸려요. 실행 계획의 rows를 보면 90만 20행을 읽었어요. PostgreSQL은 90만 번째 행이 어디에 있는지 알지 못해서, 건너뛸 행도 처음부터 하나씩 읽으며 세요. PostgreSQL 문서에도 OFFSET으로 건너뛴 행 역시 서버가 계산하므로 큰 OFFSET은 느릴 수 있다고 나와 있어요. 관리자가 오래된 주문을 찾거나 검색 로봇이 뒤 페이지를 열 때 문제가 돼요.")

o = d.page("shift", P5, "보는 사이에 주문이 들어오면 같은 주문이 또 나와요")
t1 = T(96, 190, 1010, rows("shift", 0) + rows("shift", 1) + rows("shift", 2), 20, "psql · shop_demo")
o.append(t1.html())
dup = out("shift", 0).split("\n")[4].split("|")[0].strip()
rowsd = [k for k, (_, q) in enumerate(t1.rows) if dup in q]
o += [t1.box(2, rowsd[0], dup, RED), t1.box(2, rowsd[-1], dup, RED), t1.under(1, t1.find("INSERT INTO"), "INSERT INTO orders", OR)]
o.append(note_box(1150, t1.y(0) - 20, 674, b("첫 페이지에서 세 건을 조회했어요", CLI), CLI, None, 31))
o.append(note_box(1150, t1.y(t1.find("INSERT INTO")) - 24, 674, b("그 사이에 새 주문이 저장됐어요", OR), OR, 1, 31))
o.append(note_box(1150, t1.y(t1.find("OFFSET 3")) - 10, 674, b(f"{dup}번이 둘째 페이지에 또 나와요", RED) + "<br>새 주문이 맨 앞에 들어와 순서가 하나씩 밀렸어요. 앞의 주문이 지워지면 반대로 한 건을 건너뛰어요.", RED, 2, 31))
o.append(caption(t1.top + t1.h + 40, "순서는 주문이 들어올 때마다 바뀌지만 주문 번호는 바뀌지 않아요", 3, size=35))
d.save("shift", o, f"OFFSET을 쓰면 같은 주문이 두 번 나올 수도 있어요. 첫 페이지의 세 건을 보는 사이에 새 주문이 하나 들어왔어요. 둘째 페이지를 열면 {dup}번이 다시 나와요. 맨 앞에 한 건이 추가돼서 세 번째였던 주문이 네 번째로 밀렸기 때문이에요. 관리자는 같은 주문이 두 번 들어온 줄 알 수 있어요. 반대로 앞의 주문이 지워지면 한 건을 못 보고 지나가요. 주문처럼 계속 쌓이는 목록에서 자주 생기는 문제예요.")

BM = FACTS["before_ms"]
o = d.page("before", P5, "마지막으로 본 번호부터 이어서 조회하기")
t1 = T(96, 190, 1728, plan("before"), 20, "psql · shop_demo")
o.append(t1.html())
o += [t1.box(1, 0, f"WHERE id < {FACTS['last']}", SRV), t1.under(2, t1.find("Index Cond"), t1.rows[t1.find("Index Cond")][1].strip(), OR)]
yy = t1.top + t1.h + 56
o += [big(96, yy, 480, f"{OF['900000']:.0f}", "ms", "OFFSET 900000", RED, 3, 108), big(640, yy, 480, f"{BM:.2f}", "ms", f"WHERE id < {FACTS['last']}", SRV, 3, 108)]
o.append(note_box(1170, yy + 10, 654, "결과는 같은 스무 건이에요. 기본 키 인덱스에서 " + b("그 번호의 위치를 바로 찾아", SRV) + " 20행만 읽어요.", SRV, 3, 34))
o.append(note_box(96, yy + 250, 1728, "새 주문이 들어와도 " + b("마지막으로 본 번호보다 작은 주문", OR) + "만 찾으니 겹치지 않아요. 키셋(keyset) 또는 커서(cursor) 페이지네이션이라고 해요.", OR, 4, 34))
d.save("before", o, f"건너뛸 개수 대신 마지막으로 본 주문 번호를 조건에 적어요. 앞 페이지의 마지막 주문이 {FACTS['last']}번이었다면, 다음 페이지는 {FACTS['last']}보다 작은 번호부터 스무 건이에요. id에는 기본 키 인덱스가 있어서 그 위치를 바로 찾아요. 90만 행을 건너뛰고 받은 것과 같은 스무 건인데 {OF['900000']:.0f}ms가 {BM:.2f}ms로 줄었어요. 뒤 페이지로 가도 시간이 거의 같아요. 새 주문에는 더 큰 번호가 붙기 때문에 보는 사이에 들어와도 다음 페이지와 겹치지 않아요. 대신 37페이지로 바로 가는 화면은 만들 수 없고, 다음이나 더 보기 버튼에만 쓸 수 있어요.")

o = d.page("code", P5, "limit과 before를 쿼리 매개변수로 받기")
PG = part_of(CODE["v/page"], '@router.get("")', "@router.post")
c1 = C(96, 184, 1240, PG, "orders.py", 24, lh=1.6)
o.append(c1.html())
sp, last_ = lspots(c1, [("limit: int", 1, OR), ("before: int", 1, CLI), ("WHERE id < %s", 2, SRV), ("WHERE user_id", 2, SRV)])
o += sp
NX = 1370
o.append(note_box(NX, 200, 454, m("ge=1, le=100", OR) + "<br>1건부터 100건까지 받아요. 적지 않으면 20건이에요", OR, 1, 28))
o.append(note_box(NX, 350, 454, m("LAST_ID", CLI) + "<br>before가 없을 때 쓰는 가장 큰 번호예요. 첫 페이지가 나와요", CLI, 2, 28))
o.append(note_box(NX, 500, 454, b("관리자", SRV) + "는 모든 주문을, " + b("고객", SRV) + "은 본인 주문만 조회해요. 13강의 권한 확인은 그대로예요", SRV, 3, 28))
c2 = C(96, c1.top + c1.h + 40, 1240, "LAST_ID = 2_147_483_647", "orders.py", 23, attrs=fade(last_))
o.append(c2.html())
o.append(note_box(NX, c2.top + 24, 454, "integer 열에 저장할 수 있는<br>가장 큰 수예요", CLI, last_, 28))
o.append(why("최대 개수를 서버가 정하지 않으면 요청 하나로 100만 건을 받아 갈 수 있어요.", last_ + 1))
d.save("code", o, "4강에서 배운 쿼리 매개변수 두 개를 추가해요. limit은 몇 건을 받을지 정하고, Query의 ge와 le로 1에서 100까지만 받아요. before에는 마지막으로 본 주문 번호를 적어요. 적지 않으면 LAST_ID를 쓰는데, integer 열에 저장할 수 있는 가장 큰 수라서 모든 주문이 그보다 작아요. 덕분에 첫 페이지와 다음 페이지를 같은 SQL로 조회해요. 관리자와 고객을 나누는 if는 13강에서 만든 그대로예요. 고객 쪽 SQL에서 user_id 조건을 빠뜨리면 다른 고객의 주문이 보여요. LAST_ID는 router 줄 아래에 적고, import 줄에도 Query를 추가하세요.")

o = d.page("use", P5, "다음 페이지는 마지막 주문 번호로 요청해요")
t1 = T(96, 190, 1728, rows("page_curl", 0) + rows("page_curl", 1), 25, "2번 터미널")
o.append(t1.html())
lastid = re.search(r"before=(\d+)", SC["page_curl"][1]["cmd"])[1]
o += [t1.box(1, None, f'"id":{lastid}', OR), t1.box(2, t1.find("before="), f"before={lastid}", OR)]
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd", SC["page_curl"][2]["cmd"]), ("err", out("page_curl", 2))], 20, "100만 건을 한 번에 요청하면", fade(3), min_fs=20)
o.append(t2.html())
o.append(t2.box(4, None, '"msg":"Input should be less than or equal to 100"', RED))
yy = t2.top + t2.h + 60
po = nums("page", 0)[0]
o += [big(96, yy, 560, f"{own_s:.1f}", "초", "관리자의 주문 목록, 고치기 전", RED, 5, 96), big(760, yy, 500, f"{po * 1000:.0f}", "ms", "스무 건씩 보낸 뒤", SRV, 5, 96)]
o.append(note_box(1290, yy + 6, 534, m("le=100", OR) + "이 없으면 " + m("limit=1000000") + "을 보낸 요청이 다시 3초 걸려요.", OR, 5, 30))
o.append(caption(yy + 236, f"고객 50명일 때 중간값: 고치기 전 {mid_b}ms, 인덱스를 만든 뒤 {mid_a}ms, 스무 건씩 보낸 뒤 {mid_p}ms", 6, size=34))
d.save("use", o, f"두 건씩 받아 볼게요. 첫 응답의 마지막 주문 번호가 {lastid}이면 다음 요청에 before={lastid}을 적어요. 화면에서는 목록의 마지막 항목에서 id를 꺼내 넣으면 되고, 받은 개수가 limit보다 적으면 마지막 페이지예요. limit에 100만을 적으면 422가 와요. 최대 개수를 정하지 않으면 요청 하나로도 서버가 다시 느려질 수 있어요. 관리자의 목록은 {own_s:.1f}초에서 {po * 1000:.0f}ms로 줄었어요. 고객 50명으로 부하 테스트를 다시 해 보니 중간값이 처음 {mid_b}ms, 인덱스를 만든 뒤 {mid_a}ms, 지금 {mid_p}ms예요. 응답의 주문 번호가 이어지지 않는 이유는 그 사이에 다른 고객의 주문이 있기 때문이에요.")

N1, N2, M1, M2 = ms("newbie_one"), ms("newbie_two"), ms("my20_one"), ms("my20_two")
o = d.page("newbie", P5, f"주문이 없는 새 고객의 조회가 {N1:.0f}ms나 걸려요")
rn = plan("newbie_one")
t1 = T(96, 190, 1728, rn, 25, "psql · shop_demo · 인덱스는 (user_id) 하나")
o.append(t1.html())
o += [t1.box(1, t1.find("orders_pkey"), "Index Scan Backward using orders_pkey", RED), t1.box(2, t1.find("Rows Removed"), t1.rows[t1.find("Rows Removed")][1].strip(), RED)]
yy = t1.top + t1.h + 44
o.append(note_box(96, yy, 1728, "user_id 인덱스 대신 " + b("기본 키 인덱스를 큰 번호부터", RED) + " 읽었어요. 스무 건을 금방 찾고 멈출 거라고 예상했기 때문이에요.", RED, 3, 31))
o.append(table(96, yy + 80, 1728, [("고객", 520), ("스무 건을 찾는 동안 읽고 버린 행", 640), ("걸린 시간", 568)],
               [["주문 987건인 haneul", f"{int(re.search(r'Rows Removed by Filter: (\d+)', out('my20_one'))[1]):,}행", f"{M1:.1f}ms"], ["주문이 없는 새 고객", "100만 행. 끝까지 읽어도 못 찾아요", f"{N1:.0f}ms"]], 31, 88, attrs=rise(4), colors={(1, 1): RED, (1, 2): RED, (0, 2): SRV}))
o.append(caption(yy + 360, "찾는 열(user_id)과 정렬하는 열(id)의 인덱스가 따로 있어서 생긴 문제예요", 5, size=34))
d.save("newbie", o, f"LIMIT을 추가하자 새로운 문제가 생겼어요. 방금 가입해서 주문이 하나도 없는 고객이 가장 오래 기다려요. 실행 계획을 보면 우리가 만든 orders_user_idx를 쓰지 않고 기본 키 인덱스를 큰 번호부터 거꾸로 읽었어요. 최근 주문부터 이 고객의 것인지 확인하면서 스무 건을 찾으면 멈추려는 계획이에요. 주문이 많은 고객은 스무 건을 금방 찾아서 {M1:.1f}ms예요. 새 고객은 주문이 없어서 100만 행을 끝까지 읽어요. 전체 요청의 평균 시간만 보면 이런 고객이 있는 줄 모르고 지나가기 쉬워요. 어떤 인덱스를 쓸지는 PostgreSQL의 예상에 달려 있어서, 행 수나 버전에 따라 내 화면의 계획은 다를 수 있어요.")

o = d.page("two", P5, "user_id와 id를 묶어 인덱스 하나로 만들기")
t1 = T(96, 184, 1728, rows("two_cols", 0) + rows("two_cols", 1), 25, "psql · shop_demo")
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
o.append(say(740, yy + 48 + 3 * 56 + 2, "여기부터 거꾸로 스무 건", SRV, 28, order=2))
o.append(table(1180, yy, 644, [("고객", 220), ("(user_id)", 200), ("(user_id, id)", 224)], [["haneul", f"{M1:.1f}ms", f"{M2:.2f}ms"], ["새 고객", f"{N1:.0f}ms", f"{N2:.2f}ms"]], 29, 84, attrs=rise(3), colors={(1, 1): RED, (0, 2): SRV, (1, 2): SRV}))
o.append(note_box(1180, yy + 270, 644, b("열을 적는 순서", OR) + "<br>=로 찾는 열을 앞에, 정렬하는 열을 뒤에 적어요. (id, user_id)로 만들면 고객을 바로 찾지 못해요.", OR, 4, 28))
o.append(why("user_id만으로 찾는 조회도 이 인덱스를 써서, 앞에서 만든 인덱스는 지워요.", 5))
d.save("two", o, f"인덱스에는 열을 여러 개 적을 수 있어요. (user_id, id)로 만들면 먼저 user_id로 정렬하고, 같은 고객 안에서는 id로 정렬해요. 고객 1의 위치를 찾으면 그 안이 이미 번호 순서라서 뒤에서부터 스무 건만 읽고 멈춰요. 새 고객은 저장된 값이 없으니 바로 끝나요. {N1:.0f}ms가 {N2:.2f}ms로 줄었어요. 이 인덱스는 앞의 열인 user_id만으로 찾는 조회에도 쓸 수 있어서, user_id만 넣은 인덱스는 지웠어요. 순서를 바꿔 (id, user_id)로 만들면 한 고객의 주문이 인덱스 곳곳에 흩어져서 이 조회에는 도움이 되지 않아요. 출고 화면에 쓴 (status, id)도 찾는 열을 앞에, 정렬하는 열을 뒤에 적은 거예요.")

o = d.page("which", P5, "OFFSET과 before 가운데 고르기")
o.append(table(96, 200, 1728, [("", 380), ("OFFSET", 660), ("before", 688)],
               [["37페이지로 바로 가기", "할 수 있어요", "못 해요. 다음, 더 보기 버튼만 만들 수 있어요"], ["뒤 페이지로 갈수록", "느려져요", "시간이 거의 같아요"], ["보는 사이에 행이 바뀌면", "겹치거나 빠져요", "겹치지 않아요"], ["알맞은 화면", "상품 관리처럼 행이 적은 목록", "주문, 채팅, 알림처럼 계속 쌓이는 목록"]], 32, 122, attrs=STAGGER(1, 110), colors={(0, 1): SRV, (1, 1): RED, (2, 1): RED, (1, 2): SRV, (2, 2): SRV, (0, 2): OR}))
o.append(note_box(96, 850, 1728, "전체 개수를 세는 " + m("SELECT count(*)", OR) + "도 100만 행을 모두 읽어서 " + f"{ms('count'):.0f}ms" + "가 걸렸어요. 개수가 꼭 필요한 화면에서만 세요.", OR, 2, 31))
d.save("which", o, f"before가 모든 화면에 맞는 것은 아니에요. 페이지 번호가 필요한 화면이 있고, 몇백 행뿐인 테이블이라면 OFFSET을 써도 느려지지 않아요. 주문이나 채팅처럼 계속 쌓이고 최근 것부터 보는 목록에는 before를 써요. 전체 개수를 함께 보여 달라는 요청도 자주 받는데, count(*)는 조건에 맞는 행을 모두 세기 때문에 테이블이 크면 느려요. 우리 테이블에서는 {ms('count'):.0f}ms였어요. 목록을 열 때마다 세지 말고, 개수가 꼭 필요한지 화면을 기획한 사람에게 먼저 확인하세요. 17강의 캐시에 1분쯤 저장해 두는 방법도 있어요.")

# ================================================================ part 6
LP = CODE["v/loop"]
o = d.page("loop", P6, "상품 이름을 주문마다 따로 조회하면 SQL이 101번 나가요")
c1 = C(96, 190, 1160, part_of(LP, "    for order in orders:", "@router"), "orders.py", 25)
o.append(c1.html())
o.append(c1.band(1, 1, 2, RED))
t1 = T(96, c1.top + c1.h + 24, 1728, [("cmd", 'docker logs --since 1m my-pg 2>&1 | grep -c "SELECT name FROM products"'), ("err", out("loop", 1))], 30, "주문 100건을 한 번 조회한 뒤 · 모든 SQL을 로그에 남겼어요", fade(2))
o.append(t1.html())
o.append(t1.box(3, 1, out("loop", 1), RED))
o.append(note_box(1310, c1.top + 40, 514, "주문 목록에 1번, 상품 이름에 100번이라 요청 하나에 " + b("SQL 101번", RED) + "이에요.", RED, 1, 31))
yy = t1.top + t1.h + 60
o.append(say(96, yy, "요청 하나", INK, 28, order=4))
o.append(f'<div{fade(4)} style="position:absolute;left:260px;top:{yy - 4}px;width:120px;height:50px;border-radius:8px;background:{DB}"></div>')
o.append(f'<div{STAGGER(4, 12)} style="position:absolute;left:392px;top:{yy - 4}px;width:1432px;height:50px;display:flex;flex-direction:row;gap:4px">' + "".join(f'<div style="width:10px;height:50px;border-radius:3px;background:{RED}"></div>' for _ in range(100)) + '</div>')
o.append(say(260, yy + 54, "주문", DB, 25, order=4)); o.append(say(392, yy + 54, "상품 이름 조회 100번", RED, 25, order=4))
o.append(caption(yy + 136, "목록 1번에 행마다 N번을 더한다고 해서 " + b("N+1 문제", RC) + "라고 해요. 응답은 맞게 나와서 놓치기 쉬워요", 5, size=35))
d.save("loop", o, "관리자가 주문 옆에 상품 이름도 보여 달라고 했어요. 주문을 조회한 다음 for 문에서 상품 이름을 하나씩 조회하면 응답은 맞게 나와요. 그런데 주문이 100건이면 SQL이 101번 나가요. 목록에 한 번, 행마다 한 번씩이라서 N+1 문제라고 해요. 몇 번 나갔는지는 로그에서 세요. ALTER SYSTEM SET log_statement를 all로 바꾸고 pg_reload_conf()를 실행하면 모든 SQL이 로그에 남아요. 요청을 한 번 보내고, docker logs에서 그 SQL이 몇 줄인지 grep -c로 세요. 센 다음에는 RESET으로 꼭 되돌리세요. 그대로 두면 고객 이름 같은 값까지 로그에 계속 쌓이고, 컨테이너를 다시 시작해도 설정이 남아요. 14강의 SQLAlchemy 같은 ORM을 쓰면 이 SQL이 코드에 보이지 않아서 찾기가 더 어려워요.", part=("p6", T6))

o = d.page("join", P6, "JOIN으로 상품 이름까지 한 번에 조회하기")
t1 = T(96, 190, 1728, rows("join"), 25, "psql · shop_demo")
o.append(t1.html())
o.append(t1.under(1, 0, "JOIN products ON products.id = orders.product_id", SRV))
t2 = T(96, t1.top + t1.h + 26, 1728, [("cmd2", PSQL + SC["ambiguous"][0]["cmd"] + ";")] + [(("err" if "ERROR" in l else "out"), l) for l in out("ambiguous").split("\n")], 20, "테이블 이름을 빼면 나는 오류", fade(2))
o.append(t2.html())
o.append(t2.box(3, None, 'column reference "id" is ambiguous', RED))
yy = t2.top + t2.h + 40
o.append(note_box(96, yy, 1728, "두 테이블에 모두 " + m("id", RED) + "가 있어서 " + m("orders.id", SRV) + "처럼 테이블 이름을 붙여야 해요. " + m("db.py", INK) + "의 " + m("ORDER_COLS", SRV) + "도 고쳐요.", SRV, 4, 31))
c1 = C(96, yy + 84, 1728, next(l for l in CODE["s214/db.py"].split("\n") if l.startswith("ORDER_COLS")), "db.py", 25, attrs=fade(4))
o.append(c1.html())
d.save("join", o, "SQL 5강에서 배운 JOIN을 써요. 상품 번호가 같은 행끼리 합치면 주문과 상품 이름을 한 번에 조회할 수 있어요. 그런데 orders와 products에 모두 id 열이 있어서, 어느 테이블의 id인지 적지 않으면 ambiguous 오류가 나요. 어느 쪽인지 정할 수 없다는 뜻이에요. 그래서 여러 파일에서 함께 쓰는 ORDER_COLS의 열 이름 앞에 모두 orders.을 붙여요. 이렇게 바꿔도 INSERT 뒤의 RETURNING과 출고 화면의 SELECT에서 그대로 쓸 수 있어요.")

o = d.page("final", P6, "read_orders에 JOIN을 넣고 응답 모델 바꾸기")
LN = NEW[NEW.index("LINES = f"):NEW.index("\n\n\n")]
c1 = C(96, 184, 980, LN, "orders.py", 25)
c2 = C(1100, 184, 724, part_of(CODE["s214/models.py"], "class OrderLine"), "models.py", 25)
RD = part_of(NEW, '@router.get("")', "@router.post")
c3 = C(96, c1.top + c1.h + 18, 1728, RD, "orders.py", 23, lh=1.45)
o += [c1.html(), c2.html(), c3.html()]
o += [c1.box(1, None, "JOIN products ON products.id = orders.product_id", SRV), c2.box(2, None, "productName: str", OR), c3.under(2, None, "list[OrderLine]", OR), c3.box(3, c3.find("{LINES}", 0), "{LINES}", SRV), c3.box(3, c3.find("{LINES}", 1), "{LINES}", SRV)]
d.save("final", o, "관리자와 고객의 SQL에서 같은 SELECT 부분을 LINES라는 변수로 뺐어요. OrderLine은 Order에 productName을 추가한 모델이고, 파이썬 15강에서 배운 상속을 써요. 주문을 받는 POST는 지금처럼 Order로 응답하고 목록만 OrderLine으로 응답해요. 두 SQL은 WHERE만 달라요. import 줄에 OrderLine도 추가하세요. LINES와 ORDER_COLS는 우리가 코드에 적은 문자열이라 f-string으로 넣어도 괜찮아요. 고객이 보낸 값은 지금처럼 %s로만 넣어야 해요.")

o = d.page("result", P6, "SQL 101번이 1번으로 줄고, 응답도 빨라졌어요")
t1 = T(96, 190, 1728, rows("final"), 20, "2번 터미널", min_fs=20)
o.append(t1.html())
o.append(t1.box(1, None, '"productName":"스프링노트"', SRV))
yy = t1.top + t1.h + 36
lt_, jt_ = nums("loop_time")[0], nums("joined_time")[0]
o.append(table(96, yy, 1728, [("주문 100건과 상품 이름", 560), ("주문마다 조회", 584), ("JOIN으로 한 번에 조회", 584)], [["실행한 SQL (로그인 확인 제외)", "101번", "1번"], ["걸린 시간", f"{lt_ * 1000:.0f}ms", f"{jt_ * 1000:.0f}ms"]], 38, 136, attrs=rise(2), colors={(0, 1): RED, (1, 1): RED, (0, 2): SRV, (1, 2): SRV}))
o.append(note_box(96, yy + 440, 1728, "지금은 서버와 데이터베이스가 한 컴퓨터에 있어요. 다른 컴퓨터에 있고 한 번 오가는 데 1ms가 걸린다면, " + b("SQL 101번에 0.1초가 더 걸려요", RED) + ".", RED, 3, 32))
o.append(caption(yy + 562, "for 문 안에서 SQL을 실행하는 코드가 있는지 확인해요", 4, size=40))
d.save("result", o, f"응답에 productName이 추가됐고 SQL은 한 번만 나가요. 주문 100건을 조회하는 시간은 {lt_ * 1000:.0f}ms에서 {jt_ * 1000:.0f}ms로 줄었어요. 서버와 데이터베이스가 같은 컴퓨터에 있어서 차이가 작은 편이에요. 배포하면 둘을 다른 컴퓨터에 두는 일이 많고, SQL을 보낼 때마다 네트워크를 오가는 시간이 더 걸려요. 1ms는 계산하려고 정한 값이에요. 주문이 늘면 SQL도 그 수만큼 늘어나서 시간 차이도 함께 커져요. 로그인을 확인하는 SQL은 두 방법에 똑같이 한 번 있어서 표에서 뺐어요.")

o = d.page("tests", P6, "이어 받기와 고객별 조회 테스트하기")
TX = CODE["s214/test_order_pages.py"]
c1 = C(96, 184, 1080, part_of(TX, "def test_read_the_rest") + "\n\n\n" + part_of(TX, "def test_pages_hold"), "test_order_pages.py", 24, lh=1.6)
o.append(c1.html())
o += [c1.under(1, None, "&before={ids[1]}", OR), c1.under(2, None, "== [mine]", SRV)]
t1 = T(1200, 184, 624, [("cmd", "uv run pytest -q"), ("dim", "(user_id 조건을 뺀 코드)")] + [("err", l) for l in out("tests_broken").split("\n") if l.startswith("FAILED")][:2] + [("err", [l for l in out("tests_broken").split("\n") if "failed" in l][-1].strip("= "))], 21, "조건을 일부러 뺐을 때", fade(3))
o.append(t1.html())
t2 = T(1200, t1.top + t1.h + 24, 624, [("cmd", "uv run pytest"), ("ok", out("tests_all").split("\n")[-1].strip("= "))], 24, "되돌린 뒤", fade(4))
o.append(t2.html())
o.append(note_box(1200, t2.top + t2.h + 40, 624, b("before로 이어 받는지", OR) + ", " + b("다른 고객의 주문이 섞이지 않는지", SRV) + " 확인해요. SQL을 고치다 WHERE 조건을 빠뜨리면 이 테스트가 실패해요.", SRV, 4, 30))
d.save("tests", o, "SQL을 고치다가 조건 하나를 빠뜨리면 다른 고객의 주문이 보일 수 있어서 테스트 파일을 추가해요. 위의 테스트는 세 건을 주문하고 두 건씩 받아서, 다음 페이지에 남은 한 건이 오는지 확인해요. 아래 테스트는 관리자의 주문 사이에 고객의 주문을 하나 넣고, 고객에게 본인 주문만 보이는지 확인해요. user_id 조건을 일부러 빼면 새 테스트와 13강의 테스트가 함께 실패하고, 되돌리면 55개가 모두 통과해요. 테스트 데이터베이스에는 몇 행뿐이라 속도는 확인할 수 없어요. 속도는 EXPLAIN ANALYZE와 부하 테스트로 확인해요.")

o = d.page("steps", P6, "느리다는 문의가 왔을 때 확인하는 순서")
ST = [("시간 재기", "서버 로그에서 어느 주소가 몇 ms 걸리는지 확인해요", "19강의 logs.py"), ("SQL 찾기", "오래 걸린 하나인지, 짧은 SQL 여러 번인지 구분해요", "느린 SQL 로그, 모든 SQL 로그"), ("원인 찾기", "Seq Scan이 있는지, 버린 행이 많은지 확인해요", "EXPLAIN ANALYZE"),
      ("하나만 고치기", "인덱스, LIMIT, JOIN 가운데 원인에 맞는 것을 골라요", "CREATE INDEX …"), ("다시 재기", "같은 방법으로 재서 고치기 전과 비교해요", "load.py")]
for k, (a_, b_, c_) in enumerate(ST):
    y = 200 + k * 128
    o.append(badge(96, y + 6, k + 1, SLATE, 1 + k // 2, 58))
    o.append(p(f"position:absolute;left:190px;top:{y}px;width:340px;font-size:36px;font-weight:900;color:{INK};white-space:nowrap", a_, rise(1 + k // 2)))
    o.append(p(f"position:absolute;left:480px;top:{y + 4}px;width:820px;font-size:30px;line-height:1.4;color:{INK};word-break:keep-all", b_, rise(1 + k // 2)))
    o.append(p(f"position:absolute;left:1330px;top:{y + 8}px;width:494px;font-family:{MONO};font-size:25px;font-weight:700;color:{SRV};white-space:nowrap", c_, rise(1 + k // 2)))
o.append(caption(870, "여러 곳을 한꺼번에 고치면 어느 것이 효과가 있었는지 알 수 없어요", 4, size=35))
d.save("steps", o, "지금까지 한 일을 순서대로 적었어요. 문의에는 보통 화면이 느리다는 말만 있어요. 먼저 서버 로그에서 어느 주소가 느린지 찾아요. 19강에서 요청마다 걸린 시간을 남겨 뒀어요. 그다음 그 주소가 실행한 SQL을 찾아요. 오래 걸린 SQL 하나라면 log_min_duration_statement로 찾고, 짧은 SQL이 여러 번이라면 log_statement를 잠깐 all로 바꿔서 세요. 기준을 100ms로 정하면 짧은 SQL 101번은 느린 SQL 로그에 나오지 않아요. SQL을 찾았으면 EXPLAIN ANALYZE로 원인을 확인해요. 읽고 버리는 행이 많으면 인덱스, 응답이 크면 LIMIT, SQL이 여러 번이면 JOIN으로 고쳐요. 고친 뒤에는 같은 방법으로 다시 재요. 세 가지를 모두 고쳐도 느리면 17강의 캐시를 검토해요.")

# ================================================================ wrap
d.trouble([[e("인덱스가 있는데 Seq Scan이 나와요"), "대부분의 행이 맞거나, 열을 계산했어요", "조건 고치기. 행이 적으면 그대로 두기"],
           [e('column reference "id" is ambiguous'), "JOIN한 두 테이블에 모두 id가 있어요", m("orders.id")],
           [e('"orders_user_id_idx" already exists'), "이미 만든 인덱스예요", m("CREATE INDEX IF NOT EXISTS")],
           [e("Input should be less than or equal to 100"), "limit이 100을 넘었어요", "100 이하로 나눠 받기"],
           [e("name 'Query' is not defined"), "import에 Query가 없어요", m("from fastapi import …, Query")],
           [e("부하 테스트의 응답이 모두 401이에요"), "토큰이 비었거나 30분이 지났어요", "다시 로그인해 BOSS와 CUSTOMER 받기"],
           [e("새 주문이 맨 위에 나와요"), "최근 주문부터 보내도록 바꿨어요", "화면에서 다시 뒤집지 않기"]],
          "실습에서 자주 만나는 화면을 모았어요. 첫 줄은 고치지 않아도 될 때가 많아요. 테이블이 작거나 조건에 맞는 행이 많으면 PostgreSQL이 일부러 모두 읽어요. already exists는 같은 이름의 인덱스가 있다는 뜻이에요. 열을 바꾸고 싶으면 DROP INDEX로 지우고 다시 만들어요. IF NOT EXISTS는 이름만 확인하기 때문에, 열이 다른 옛 인덱스가 남아 있어도 그냥 건너뛰어요. 부하 테스트의 응답이 모두 401이면 토큰부터 다시 받아요. 마지막 줄은 오류가 아니라 이번에 바꾼 순서예요. 화면을 만드는 개발자에게 미리 알려 주세요.", fs=25, rowh=92)
d.recap([("한 고객의 주문을 찾을 때", "INDEX", "CREATE INDEX orders_user_id_idx ON orders (user_id, id)", DB),
         ("행을 어떻게 찾았는지 볼 때", "EXPLAIN ANALYZE", "Seq Scan, Rows Removed, Execution Time", OR),
         ("목록이 계속 쌓일 때", "LIMIT + before", "WHERE id < %s ORDER BY id DESC LIMIT %s", CLI),
         ("두 테이블의 값이 필요할 때", "JOIN", "JOIN products ON products.id = orders.product_id", SRV),
         ("느린 SQL을 찾을 때", "느린 SQL 로그", "log_min_duration_statement = '100'", RED)],
        "21강에서는 상품 사진을 업로드해요. 로그인하지 않은 사람이 보낸 300MB 파일을 서버가 끝까지 받는 문제부터 고쳐요.",
        "어떤 상황에 무엇을 쓰는지 모았어요. 마지막으로 직접 해 볼 문제가 있어요. 출고 화면은 접수 상태인 주문만 찾는데, 완료된 주문 가운데 최근 스무 건을 찾는 조회를 적어 보세요. EXPLAIN ANALYZE로 테이블을 모두 읽는지, 어떤 인덱스를 쓰는지 확인해요. 힌트는 WHERE status = '완료' ORDER BY id DESC LIMIT 20이에요. 완료는 거의 모든 행이지만 스무 건만 찾으면 되니까 이번에는 테이블을 모두 읽지 않아요. 우리 테이블에서는 기본 키 인덱스를 큰 번호부터 거꾸로 읽다가 스무 건을 찾고 멈췄어요. 다 했으면 TRUNCATE orders로 비워요. 그동안 넣은 내 주문도 함께 지워지니, 남기고 싶으면 먼저 백업하세요. 21강은 주문이 몇 건이든 시작할 수 있어요.")
d.cheatsheet("느린 조회 찾아 고치기", ("psql에서 쓰는 명령", DB, [("EXPLAIN SELECT …", "실행하지 않고 계획만 보기"), ("EXPLAIN ANALYZE SELECT …", "실제로 실행하고 걸린 시간까지 보기"), ("CREATE INDEX 이름 ON 테이블 (열)", "인덱스 만들기"), ("DROP INDEX 이름", "쓰지 않는 인덱스 지우기"), ("\\d orders", "테이블의 열과 인덱스 보기"), ("VACUUM ANALYZE orders", "행을 많이 저장한 뒤 통계 새로 만들기"), ("TRUNCATE orders", "주문을 모두 지우기")]),
             ("코드와 주소에 쓰는 표현", SRV, [("Query(default=20, ge=1, le=100)", "받을 개수를 1~100으로 제한하기"), ("WHERE id < %s", "마지막으로 본 번호부터 이어 받기"), ("ORDER BY id DESC LIMIT %s", "최근 것부터 정한 개수만 조회하기"), ("JOIN products ON …", "for 문 대신 한 번에 조회하기"), ("orders.id", "두 테이블에 있는 열은 테이블 이름 붙이기"), ("(user_id, id)", "찾는 열을 앞에, 정렬하는 열을 뒤에"), ("/orders?limit=2&before=77", "77번보다 앞의 주문 두 건 받기")]),
             "이번에 쓴 명령과 코드예요. 왼쪽은 psql에서, 오른쪽은 코드와 주소에서 써요. VACUUM ANALYZE는 many_orders.sql의 끝부분에 들어 있어요. 행을 많이 저장한 직후에는 PostgreSQL의 통계가 예전 값이라 느린 방법을 고를 수 있어요. 평소에는 PostgreSQL이 자동으로 실행해요. 완성한 코드는 커밋해 두세요. indexes.sql도 함께 올려야 다른 팀원의 데이터베이스에 같은 인덱스를 만들 수 있어요.", kw=(440, 470))

ORDER = ["cover", "toc", "grown", "where", "crowd", "slowlog", "explain", "fullscan", "really", "pkey", "what", "create", "after", "kitchen", "done", "plus", "cost", "choose",
         "limit", "offset", "shift", "before", "code", "use", "newbie", "two", "which", "loop", "join", "final", "result", "tests", "steps", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, T1, "grown", "slowlog"), ("Search", OR, T2, "explain", "pkey"), ("Database", DB, T3, "what", "after"),
                 ("Lightbulb", PUR, T4, "kitchen", "choose"), ("Archive", CLI, T5, "limit", "which"), ("Link", SRV, T6, "loop", "steps")],
         "주문 100만 건에서 느려진 두 요청을 고쳐요. 하나는 관리자의 주문 목록이고, 다른 하나는 고객 한 명의 주문 목록이에요. 1파트에서 시간을 나눠 재고, 2파트에서 PostgreSQL의 실행 계획을 읽어요. 3파트에서 인덱스를 만들고, 4파트에서는 인덱스가 있어도 쓰이지 않는 조회와 인덱스를 만들 때 늘어나는 비용을 확인해요. 5파트에서는 목록을 스무 건씩 나눠 보내고, 6파트에서는 요청 하나에 SQL을 101번 보내는 코드를 한 번으로 줄여요. 끝에는 오류 해결 표와 한 장 요약이 있어요.")
