# Slides of FastAPI 8강, cover to part 4. Run through gen.py, which defines the helpers.
ERASER_POST = row_of("why", "curl -i -X POST localhost:8000/products")["cmd"]


def why_rows():
    """The why scene: client rows (headers of the first answer cut) and the server's lines per step."""
    return SC["why"]


# =====================================================================================================================
# cover
# =====================================================================================================================
cov = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
       '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 8강</p>',
       f'<h1 id="cov-h1"{SLAM(1)} style="font-size:88px;font-weight:900;line-height:1.14;color:#F6F5F1">PostgreSQL에<br>저장하기</h1>',
       '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">서버를 껐다 켜도<br>상품과 주문이 남아요</p>']
cov.append(nbox(1300, 180, 400, 140, "FastAPI", "#5BC48A", "main.py · :8000", 2, fill="#252C3A", subc="#C9D2E3"))
cov.append(cyl(1300, 640, 400, 240, "PostgreSQL", "#E0A872", "my-pg · shop_demo", rise(2), fill="#252C3A", subc="#C9D2E3"))
cov.append(arrow(1440, 330, 1440, 630, "#E79A2C", 3, 5, 20))
cov.append(arrow(1560, 630, 1560, 330, "#4FC1C8", 4, 5, 20, dash=True))
cov.append(svgpath("cov-down", "M1440,340 L1440,520"))
cov.append(svgpath("cov-up", "M1560,620 L1560,440"))
cov.append(dot(1440, 520, "INSERT 지우개", "#E79A2C", PATH(3, "cov-down", 1300), 24))
cov.append(dot(1560, 440, "RETURNING 5번", "#3FA7AE", PATH(4, "cov-up", 1300), 24))
W("cover", cov, "7강에서 만든 쇼핑몰 API는 상품과 주문을 파이썬 리스트에 보관해서, 서버를 다시 시작하면 처음 값으로 돌아가요. 오늘은 이 데이터를 PostgreSQL에 저장해요. Docker와 데이터베이스 7강에서 만든 my-pg 컨테이너의 shop_demo에 테이블 두 개를 만들고, SQL 9강에서 배운 psycopg로 FastAPI에서 두 테이블을 읽고 써요. 수업이 끝나면 서버를 껐다 켜도 등록한 상품과 주문이 남아 있어요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. 데이터베이스에 저장하는 이유"

o = [sec("why")] + head(P1, "7강 서버에 지우개를 등록하고 한 개를 주문했어요")
W_ = SC["why"]
c1, o1, s1 = cmdout("why", "curl -i -X POST localhost:8000/products")
c2, o2, s2 = cmdout("why", "curl -X POST localhost:8000/orders")
c3, o3, s3 = cmdout("why", "curl localhost:8000/products")
r1 = kinds(o1)
rows = [("cmd", c1), r1[0], ("dim", "(헤더 4줄은 생략했어요)"), r1[-1], ("cmd", c2), ("out", o2), ("cmd", c3), ("out", o3)]
tc = T(96, 196, 1728, rows, 20, "요청을 보내는 터미널", min_fs=20)
o.append(tc.html())
o.append(tc.box(1, 1, "201 Created", RESP))
o.append(tc.mark(1, 3, '"name":"지우개"', SRV))
i_o = tc.find('"productId":5')
o.append(tc.mark(2, i_o, '"productId":5', REQ))
o.append(tag(tc.xs(i_o, tc.lines[i_o][1]) + 30, tc.y(i_o), "지우개 한 개 주문", lt(REQ), 2, 26))
i_m = tc.find('"name":"지우개"', 1)
o.append(tc.box(3, i_m, '{"id":5,"name":"지우개","price":5200,"soldOut":false}', SRV))
log = s1 + s2 + s3
ts = S_(96, tc.top + tc.h + 28, 1728, log, 28, "서버 터미널 · uv run fastapi dev", fade(4))
o.append(ts.html())
o.append(caption(ts.top + ts.h + 34, "지금 상품은 5개, 주문은 1건이에요. 여기까지는 7강에서 본 결과와 같아요", 5, SUB, 32))
W("why", o, "7강 완성 코드로 서버를 켜고 시작해요. POST로 지우개를 등록하면 201과 함께 5번이 붙어요. 이어서 지우개 한 개를 주문하고 상품 목록을 받으면 지우개까지 다섯 개가 나와요. 서버 터미널에는 요청마다 기록이 한 줄씩 남아요. 다음 장에서는 이 상태로 main.py를 고쳐 저장해 봐요. 응답 헤더 네 줄은 뒤에 나오는 장에서도 생략했어요." + REALN)

# lost: the reload
o = [sec("lost")] + head(P1, "main.py를 저장했더니 지우개와 주문이 사라졌어요")
rl = row_of("why", "(main.py")["server"]
ts = S_(96, 196, 1080, rl, 22, "서버 터미널 · uv run fastapi dev")
o.append(ts.html())
pid_old = re.search(r"\[(\d+)\]", next(l for l in rl if "Finished server process" in l)).group(1)
pid_new = re.search(r"\[(\d+)\]", next(l for l in rl if "Started server process" in l)).group(1)
o.append(ts.under(1, 0, "WatchFiles detected changes in 'main.py'. Reloading...", OR))
i_f = ts.find("Finished server process")
i_s = ts.find("Started server process")
o.append(ts.box(2, i_f, f"[{pid_old}]", RED))
o.append(ts.box(2, i_s, f"[{pid_new}]", SRV))
c4, o4, _ = cmdout("why", "curl localhost:8000/products", 1)
c5, o5, _ = cmdout("why", "curl localhost:8000/orders")
tc = T(96, ts.top + ts.h + 30, 1080, [("cmd", c4), ("out", o4), ("cmd", c5), ("out", o5)], 22, "요청을 보내는 터미널", fade(3), min_fs=20)
o.append(tc.html())
o.append(tc.box(4, len(tc.lines) - 1, "[]", RED, pad=4))
o.append(tag(tc.xs(len(tc.lines) - 1, "[]") + 30, tc.y(len(tc.lines) - 1), "주문도 사라졌어요", lt(RED), 4, 22))
o.append(tag(96, tc.top + tc.h + 40, "상품은 다시 4개로 줄었고 지우개가 없어요", RED, 3, 26, lead=False))
# the two processes
px, pw = 1240, 584


def proc(y, pid, rows_, color, attrs, crossed=False):
    inner = "".join(f'<div style="height:68px;display:flex;flex-direction:row;align-items:center;gap:16px;border-top:2px solid {LINE}">'
                    + p(f"width:130px;font-family:{MONO};font-size:24px;font-weight:700;color:{color}", e(a)) + p(f"font-size:24px;color:{INK};{'text-decoration:line-through;color:' + GRAY if crossed else ''}", e(b)) + '</div>' for a, b in rows_)
    return (f'<div{attrs} style="position:absolute;left:{px}px;top:{y}px;width:{pw}px;box-sizing:border-box;padding:18px 26px 12px;border-radius:16px;background:#FFFFFF;border:4px solid {color}">'
            + p(f"font-size:26px;font-weight:900;color:{color};margin-bottom:8px", e(f"서버 프로세스 {pid}")) + inner + '</div>')


o.append(proc(196, pid_old, [("products", "5개 (지우개까지)"), ("orders", "1개")], GRAY, fade(2), crossed=True))
o.append(arrow(px + 160, 426, px + 160, 514, SRV, 2, 5, 18))
o.append(p(f"position:absolute;left:{px + 190}px;top:450px;font-size:26px;font-weight:700;color:{SUB}", "main.py 저장 → 새로 시작", fade(2)))
o.append(proc(526, pid_new, [("products", "4개 (코드에 적힌 처음 값)"), ("orders", "[]")], SRV, fade(3)))
o.append(caption(776, "리스트는 서버 프로세스의 메모리에만 있어요. 새 프로세스는 코드에 적힌 처음 값으로 시작해요", 5, x=1240, w=584, size=26))
W("lost", o, "main.py를 저장하면 fastapi dev가 변경을 감지하고 서버를 다시 시작해요. 서버 터미널을 보면 " + pid_old + "번 프로세스가 끝나고 " + pid_new + "번 프로세스가 시작했어요. 상품 목록을 다시 받으면 지우개가 없고, 주문 목록은 빈 배열이에요. 7강의 products와 orders는 파이썬 리스트라서 서버 프로세스의 메모리에만 있어요. 새 프로세스는 main.py를 처음부터 다시 실행하기 때문에 코드에 적힌 상품 네 개와 빈 주문 리스트로 시작해요. 서버를 직접 껐다 켜거나 컴퓨터를 다시 시작했을 때도 데이터가 사라져요. 프로세스 번호는 실행할 때마다 달라요.")

# file vs database
o = [sec("file_db")] + head(P1, "파일에 저장하면 동시에 들어온 주문 하나가 사라져요")
cols = [("", 330), ("서버를 다시 켜면", 380), ("두 요청이 동시에 저장하면", 520), ("주문 만 개 중 하나를 고치면", 498)]
FR = [("파이썬 리스트 (7강)", "처음 값으로 돌아가요", "프로세스가 여러 개면 따로 저장돼요", "for로 처음부터 찾아요"),
      ("파일 orders.json (1강)", "남아요", "나중에 쓴 내용만 남아요", "파일 전체를 읽고 다시 써요"),
      ("데이터베이스", "남아요", "두 주문이 모두 남아요", "WHERE로 그 행만 바꿔요")]
colors = {(0, 1): RED, (1, 2): RED, (1, 3): RED, (2, 1): SRV, (2, 2): SRV, (2, 3): SRV}
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in FR], 27, 92, attrs=STAGGER(1, 120), colors=colors))
# two writers on one file
y0 = 590
o.append(p(f"position:absolute;left:96px;top:{y0}px;font-size:28px;font-weight:900;color:{INK}", "두 요청이 파일에 동시에 쓰면", fade(2)))
fy = y0 + 70
o.append(nbox(96, fy + 60, 300, 120, "orders.json", DB, "주문 3개", 2, fs=26))
o.append(nbox(560, fy, 360, 100, "요청 A", REQ, "3개 읽기 → 1개 더해 쓰기", 3, fs=26))
o.append(nbox(560, fy + 140, 360, 100, "요청 B", REQ, "3개 읽기 → 1개 더해 쓰기", 3, fs=26))
o.append(arrow(406, fy + 100, 550, fy + 50, REQ, 3, 4, 14))
o.append(arrow(406, fy + 140, 550, fy + 190, REQ, 3, 4, 14))
o.append(arrow(930, fy + 50, 1080, fy + 100, REQ, 4, 4, 14))
o.append(arrow(930, fy + 190, 1080, fy + 140, REQ, 4, 4, 14))
o.append(nbox(1090, fy + 60, 300, 120, "orders.json", RED, "주문 4개", 4, fs=26))
o.append(tag(1420, fy + 120, "5개여야 하는데 먼저 쓴 주문이 없어졌어요", RED, 4, 26, w=404))
o.append(caption(940, "주문처럼 여러 요청이 함께 쓰는 데이터는 데이터베이스에 저장해요", 5, SUB, 28))
W("file_db", o, "1강에서는 주문을 orders.json 파일에 저장했어요. 파일은 서버를 다시 켜도 남지만, 요청이 동시에 들어올 때 문제가 생겨요. 두 요청이 같은 순간에 파일을 읽으면 둘 다 주문 3개를 읽고, 각자 하나씩 더해 4개를 저장해요. 나중에 저장한 내용이 앞의 내용을 덮어써서 주문 하나가 사라져요. 주문이 만 개로 늘면 하나를 고칠 때도 파일 전체를 읽고 다시 써야 해요. 데이터베이스는 동시에 들어온 주문을 모두 저장하고, WHERE로 고칠 행만 찾아요. Docker와 데이터베이스 4강에서 데이터베이스를 쓰는 이유로 배운 내용이에요. 아래 그림은 설명용이고 실행 결과는 아니에요.")

# =====================================================================================================================
# Part 2: big picture
# =====================================================================================================================
P2 = "2. 요청이 처리되는 과정"
o = [sec("big")] + head(P2, "상품 목록을 요청했을 때 데이터가 오가는 순서")
yb, hb = 230, 260
ya, yr = yb + 80, yb + 180   # the request arrows and the answer arrows, one height each
o.append(nbox(96, yb, 220, hb, "curl", CLI, "클라이언트", None, fs=36))
o.append(nbox(556, yb, 280, hb, "FastAPI", SRV, "main.py · :8000", None, fs=36))
o.append(nbox(1076, yb, 200, hb, "psycopg", CONN, "연결", None, fs=32))
o.append(cyl(1496, yb - 25, 328, hb + 50, "my-pg", DB, "postgres:18 · 5432<br>데이터베이스 shop_demo"))
LINKS = [(326, 546, "GET /products", REQ, 1, "JSON 배열", RESP, 5), (846, 1066, "conn.execute", CONN, 2, "딕셔너리 4개", CONN, 4),
         (1286, 1486, "SELECT …", DB, 2, "행 4개", DB, 3)]
for x1, x2, go, gc, g_o, back, bc, b_o in LINKS:
    o.append(arrow(x1, ya, x2, ya, gc, g_o, 5, 18))
    o.append(arrow(x2, yr, x1, yr, bc, b_o, 5, 18, dash=True))
    o.append(label((x1 + x2) / 2, ya - 36, go, gc, g_o, 26))
    o.append(label((x1 + x2) / 2, yr + 38, back, bc, b_o, 26))
# what each link speaks
LK = [("curl ↔ FastAPI", "HTTP와 JSON", "2강", REQ), ("FastAPI ↔ psycopg", "파이썬 함수 호출 (conn.execute)", "오늘", CONN), ("psycopg ↔ PostgreSQL", "SQL과 테이블의 행", "SQL 과목", DB)]
o.append(f'<div{STAGGER(6, 100)} style="position:absolute;left:96px;top:600px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:112px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:540px;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", e(a)) + p(f"width:900px;font-size:34px;color:{INK}", e(b))
                   + p(f"flex:1;text-align:right;font-size:28px;color:{GRAY}", e(n)) + '</div>' for a, b, n, c in LK) + '</div>')
W("big", o, "오늘 만들 서버의 전체 구조예요. curl로 GET /products를 보내면 FastAPI가 받아요. 여기까지는 7강과 같아요. FastAPI의 경로 함수는 psycopg로 my-pg 컨테이너의 shop_demo에 SELECT를 보내고, PostgreSQL은 상품 네 행으로 응답해요. psycopg가 각 행을 파이썬 딕셔너리로 바꾸면 FastAPI가 7강처럼 JSON 배열로 응답해요. 아래 표는 구간마다 쓰는 형식이에요. curl과 FastAPI는 2강의 HTTP로, psycopg와 PostgreSQL은 SQL로 주고받아요. 슬라이드에서 psycopg 연결은 회청색, 데이터베이스와 SQL은 갈색으로 표시했어요.")

# one connection per request
o = [sec("borrow")] + head(P2, "요청마다 연결을 새로 열고, 응답한 뒤 닫아요")
RQ = [("GET /products", "SELECT … FROM products"), ("POST /orders", "SELECT 상품 · INSERT 주문"), ("GET /orders", "SELECT … FROM orders")]
def lane(x, w, text, c, solid, h=112, mono=False):
    look = f"background:{c};color:#FFFFFF" if solid else f"background:#FFFFFF;border:4px solid {c};color:{c}"
    return p(f"position:absolute;left:{x}px;top:{(112 - h) // 2}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;{look};text-align:center;"
             f"font-family:{MONO if mono else SANS};font-size:28px;line-height:{h if solid else h - 8}px;font-weight:700;white-space:nowrap", e(text))


# FastAPI sends the answer first and runs the rest of get_conn after it (checked with FastAPI 0.168.3)
for k, (rq, sq) in enumerate(RQ):
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:96px;top:{206 + k * 190}px;width:1728px;height:112px">'
             + lane(0, 260, rq, REQ, True, 72, True) + lane(290, 250, "연결 열기", CONN, False) + lane(560, 640, sq, DB, True, mono=True)
             + lane(1230, 188, "응답", RESP, True, 72) + lane(1448, 280, "commit · 닫기", CONN, False) + '</div>')
o.append(arrow(96, 790, 1740, 790, GRAY, 4, 4, 16, wipe=True))
o.append(p(f"position:absolute;left:1760px;top:770px;font-size:28px;font-weight:700;color:{GRAY}", "시간", fade(4)))
o.append(caption(860, "연결은 요청을 처리하는 동안만 열려 있어요. 다음 요청은 새 연결을 써요", 5, size=32))
o.append(why("요청마다 따로 열면 한 요청에서 난 오류가 다른 요청의 연결에 남지 않아요.", 6))
W("borrow", o, "서버는 연결 하나를 계속 열어 두지 않아요. 요청이 들어올 때마다 데이터베이스 연결을 열어 SQL을 보내고, 응답을 보낸 뒤 commit하고 닫아요. 다음 요청은 새 연결을 써요. 요청마다 연결을 따로 쓰면 한 요청에서 난 오류가 다음 요청의 연결에 남지 않지만, 연결을 새로 여는 시간이 매번 들어요. 요청이 많은 서비스에서는 연결 몇 개를 미리 열어 두고 번갈아 쓰는 연결 풀을 쓰는데, 오늘은 다루지 않아요. 이 장은 설명용 그림이에요.")

# =====================================================================================================================
# Part 3: preparing the database
# =====================================================================================================================
P3 = "3. 데이터베이스 준비하기"
o = [sec("prep")] + head(P3, "my-pg를 켜고 shop.sql로 테이블 만들기")
DRUN = "docker run -d --name my-pg -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 postgres:18"
MKDB = 'docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_demo"'
t1 = T(96, 196, 1728, [("cmd", DRUN), ("cmd", MKDB), ("cmd", "docker start my-pg")], 24, "터미널 · Docker와 데이터베이스 7강의 컨테이너")
o.append(t1.html())
o.append(tag(t1.xs(0, DRUN) + 30, t1.y(0), "my-pg가 없으면 만들어요", lt(SUB), 1, 24))
o.append(tag(t1.xs(1, MKDB) + 30, t1.y(1), "몇 초 뒤에 데이터베이스를 만들어요", lt(SUB), 1, 24))
o.append(tag(t1.xs(2, "docker start my-pg") + 30, t1.y(2), "my-pg가 이미 있으면 이 명령만 실행해요", lt(SUB), 1, 24))
L_ = SC["load"]
d_cmd, d_out = L_[0]["cmd"], clean(L_[0]["out"])
ls_out = clean(L_[1]["out"]).replace("\t", "  ")
x_cmd, x_out = L_[2]["cmd"], clean(L_[2]["out"])
rows = [("cmd", "cd ~/shop-api"), ("cmd", d_cmd)] + [("dim", l) for l in d_out.split("\n")] + [("cmd", "ls"), ("out", ls_out), ("cmd", x_cmd)] + kinds(x_out)
t2 = T(96, t1.top + t1.h + 24, 1728, rows, 22, "터미널 · shop-api", fade(2))
o.append(t2.html())
i_d = 1
o.append(t2.under(2, i_d, "-O", REQ))
o.append(t2.mark(3, t2.find("shop.sql", 1), "shop.sql", DB))
i_x = t2.find("docker exec -i")
o.append(t2.under(4, i_x, "< shop.sql", DB))
o.append(tag(t2.xs(i_x, x_cmd) + 24, t2.y(i_x), "파일의 SQL을 psql로 실행해요", lt(DB), 4, 22))
i_n = t2.find("NOTICE")
o.append(tag(t2.xs(i_n, t2.lines[i_n][1]) + 30, t2.y(i_n), "첫 실행에만 나와요. 지울 테이블이 없다는 알림", lt(GRAY), 5, 22))
i_i = t2.find("INSERT 0 4")
o.append(t2.box(5, i_i, "INSERT 0 4", SRV))
o.append(tag(t2.xs(i_i, "INSERT 0 4") + 30, t2.y(i_i), "상품 4개 저장", lt(SRV), 5, 22))
W("prep", o, "데이터베이스부터 준비해요. Docker와 데이터베이스 7강에서 만든 my-pg 컨테이너가 있으면 docker start my-pg로 켜요. 없으면 그때와 같은 docker run으로 만들고, 새 컨테이너에는 shop_demo가 없으니 CREATE DATABASE도 한 번 실행해요. 데이터베이스가 준비되기 전에는 psql이 접속하지 못했다는 오류가 나요. docker logs my-pg에 ready to accept connections가 두 번 나온 뒤에 실행하면 돼요. 비밀번호 cafe1234와 포트 5432는 DSN을 적을 때 다시 써요. 다음으로 테이블을 만드는 shop.sql을 curl -O로 받아 psql로 실행해요. docker exec -i와 꺾쇠로 파일을 넘기는 방법은 Docker와 데이터베이스 7강에서 배웠어요. 처음 실행하면 지울 테이블이 없다는 NOTICE가 두 번 나오고, 테이블 두 개와 상품 네 개가 만들어져요. NOTICE와 DROP TABLE은 순서가 섞여 나오기도 해요. 같은 명령을 다시 실행하면 NOTICE 없이 테이블을 지우고 새로 만드니, 데이터를 처음 상태로 되돌릴 때만 실행하세요. 맨 위 창에는 실행할 명령만 적고 출력은 뺐어요. 내려받는 화면은 같은 파일을 연습용 서버에 올려 받은 결과예요.")

# the two tables
o = [sec("tables")] + head(P3, "products와 orders 테이블의 열과 외래 키")
SQLF = CODE["shop_sql"].rstrip("\n").split("\n")
a_, b_ = 4, 16
ed = Ed(96, 196, 1060, SQLF[a_ - 1:b_], "shop.sql", 29, a_, None, "", folder="shop-api", lang="SQL")
o.append(ed.html())
i_id = 1
o.append(ed.under(1, i_id, "GENERATED ALWAYS AS IDENTITY", DB))
i_so = ed.find("sold_out")
o.append(ed.boxw(2, i_so, "sold_out", OR))
i_ref = ed.find("REFERENCES")
o.append(ed.under(3, i_ref, "REFERENCES products (id)", RED))
# the diagram on the right


def tbox(x, y, name, cols_, color, attrs="", hi=None):
    rows_ = "".join(f'<div id="{name}-{c}" style="height:58px;box-sizing:border-box;background:#FFFFFF;display:flex;align-items:center;padding:0 22px;border-top:2px solid {LINE};font-family:{MONO};font-size:26px;color:{INK};{"font-weight:700;color:" + hi[c] if hi and c in hi else ""}">{e(c)}</div>' for c in cols_)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:300px;box-sizing:border-box;border-radius:14px;background:{color};border:4px solid {color};overflow:hidden">'
            + p(f"height:64px;line-height:64px;padding:0 22px;font-family:{MONO};font-size:28px;font-weight:700;color:#FFFFFF;background:{color}", e(name)) + rows_ + '</div>')


o.append(tbox(1250, 196, "products", ["id", "name", "price", "sold_out"], DB, fade(1), {"id": DB, "sold_out": OR}))
o.append(tbox(1250, 547, "orders", ["id", "product_id", "qty", "status"], DB, fade(3), {"product_id": RED}))
# products.id row centre: 196 + 4 + 64 + 29 = 293 ; orders.product_id: 547 + 4 + 64 + 58 + 29 = 702
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
         f'<path d="M1250,702 L1205,702 L1205,293 L1244,293"/><path d="M1228,281 L1244,293 L1228,305"/></g></svg>')
o.append(tag(1580, 702, "products에 있는 id만 저장돼요", RED, 3, 24, lead=False, w=244))
o.append(tag(1580, 293, "id는 DB가 1부터 차례로 붙여요", DB, 1, 24, lead=False, w=244))
o.append(why("SQL 이름은 sold_out처럼 밑줄로 써요. 따옴표가 없으면 PostgreSQL이 이름을 소문자로 바꿔요.", 4))
W("tables", o, "shop.sql로 만드는 테이블 두 개예요. products의 id는 SQL 2강에서 배운 GENERATED ALWAYS AS IDENTITY라서 데이터베이스가 1부터 차례로 번호를 붙여요. 7강에서는 next_product_id 함수로 하던 일이에요. 품절 열의 이름은 soldOut이 아닌 sold_out이에요. PostgreSQL은 따옴표 없이 쓴 이름을 소문자로 바꾸기 때문에 soldOut이라고 적어도 soldout이 돼요. 그래서 SQL에서는 밑줄을 쓰고, JSON 이름으로 바꾸는 방법은 5파트에서 봐요. orders의 product_id에는 REFERENCES products (id)로 외래 키를 지정했어요. 그래서 products에 없는 번호로는 주문을 저장할 수 없고, 주문이 있는 상품은 지울 수 없어요. 상품을 지우려다 나는 오류는 6파트에서 처리해요. qty의 CHECK는 7강의 Field(ge=1, le=10)과 같은 범위예요.")

# rows: the list became rows
o = [sec("rows")] + head(P3, "7강 리스트의 상품 네 개가 테이블에 들어갔어요")
r_ = L_[4]
tp = T(96, 196, 1728, [("cmd", r_["cmd"])] + kinds(clean(r_["out"])), 26, "터미널 · shop-api")
o.append(tp.html())
i0 = 1 + 2
a0 = next(k for k, l in enumerate(S135) if l.startswith("products = ["))
ed = PYED(96, tp.top + tp.h + 40, 1728, S135, a0 + 1, a0 + 6, 26)
o.append(ed.html())
i_l = tp.find("볼펜")
o.append(tp.mark(1, i_l, tp.lines[i_l][1].strip(), OR, 0, 0.30))
o.append(ed.tint(1, 2, 1, OR, 0.25))
o.append(tp.box(2, 1, "sold_out", OR))
o.append(ed.boxw(2, 2, '"soldOut"', OR))
o.append(tp.box(3, i_l, "t", OR, pad=6))
o.append(ed.boxw(3, 2, "True", OR))
o.append(caption(ed.top + ed.h + 30, "psql은 참과 거짓을 t와 f로 표시해요. psycopg로 받으면 True와 False예요", 4, size=28))
W("rows", o, "위는 psql로 SELECT * FROM products를 실행한 결과이고, 아래는 7강 main.py의 products 리스트예요. 위 테이블의 2번 행과 아래의 두 번째 딕셔너리가 같은 볼펜이에요. 품절 여부의 이름은 테이블에서 sold_out, 리스트에서 soldOut으로 달라요. 참과 거짓은 psql에서 t와 f로 나오지만, 파이썬에서 psycopg로 받으면 True와 False가 돼요.")

# uv add psycopg
o = [sec("uv_add")] + head(P3, "uv add로 shop-api에 psycopg 설치하기")
U_ = SC["uv_add"]
ua = clean(U_[0]["out"]).split("\n")
ua = [l for l in ua if l.strip()]
tu = T(96, 196, 860, [("cmd", U_[0]["cmd"])] + [("ok" if l.startswith(" +") else "dim", l) for l in ua], 32, "터미널 · shop-api")
o.append(tu.html())
o.append(tu.under(1, 0, '"psycopg[binary]"', DB))
tpy = T(1000, 196, 824, [("cmd", U_[1]["cmd"])] + [("out", l) for l in clean(U_[1]["out"]).split("\n")], 31, "터미널 · shop-api", fade(2))
o.append(tpy.html())
i_p = tpy.find("psycopg[binary]")
o.append(tpy.mark(2, i_p, '"psycopg[binary]>=3.3.10",', DB))
o.append(tag(96, tu.top + tu.h + 60, "[binary]: 접속에 필요한 라이브러리도 함께 설치해요", DB, 1, 28, lead=False))
o.append(tag(96, tu.top + tu.h + 130, "큰따옴표: 없으면 zsh가 대괄호를 파일 패턴으로 읽어요", SUB, 3, 28, lead=False))
o.append(caption(tpy.top + tpy.h + 40, "dependencies에 psycopg가 추가됐어요", 2, SUB, 30, x=1000, w=824))
W("uv_add", o, "psycopg는 SQL 9강에서 파이썬과 PostgreSQL을 연결할 때 쓴 패키지예요. shop-api 폴더에서 uv add \"psycopg[binary]\"를 실행해요. binary를 붙이면 PostgreSQL 접속에 필요한 라이브러리까지 함께 설치돼요. 큰따옴표로 감싸지 않으면 zsh가 대괄호를 파일 이름 패턴으로 읽어요. 설치가 끝나면 pyproject.toml의 dependencies에 psycopg가 추가돼요. 설치 시간은 컴퓨터마다 달라요.")

# DSN
o = [sec("dsn")] + head(P3, "DSN: 접속할 데이터베이스 정보를 적은 한 줄")
DSN_LINE = S136[5]
segs = [("DSN = \"", None, None), ("host=localhost", CLI, "내 컴퓨터"), (" ", None, None), ("port=5432", SRV, "-p 5432:5432"), (" ", None, None),
        ("dbname=shop_demo", DB, "shop.sql을 실행한 곳"), (" ", None, None), ("user=postgres", HDR, "기본 관리자"), (" ", None, None),
        ("password=cafe1234", RED, "POSTGRES_PASSWORD"), ("\"", None, None)]
assert "".join(s for s, _, _ in segs) == DSN_LINE
fsd = 35
x = 96
for k, (s, c, d) in enumerate(segs):
    w_ = tw(s, fsd)
    if c:
        o.append(p(f"position:absolute;left:{x:.0f}px;top:310px;width:{w_:.0f}px;height:70px;box-sizing:border-box;border-bottom:7px solid {c};font-family:{MONO};font-size:{fsd}px;line-height:62px;font-weight:700;color:{c};white-space:pre", e(s), rise(1 + k // 2)))
        o.append(p(f"position:absolute;left:{x + w_ / 2 - 170:.0f}px;top:404px;width:340px;text-align:center;font-size:28px;font-weight:700;color:{c}", e(d), fade(1 + k // 2)))
    else:
        o.append(p(f"position:absolute;left:{x:.0f}px;top:310px;height:70px;font-family:{MONO};font-size:{fsd}px;line-height:62px;color:{GRAY};white-space:pre", e(s)))
    x += w_
o.append(p(f"position:absolute;left:96px;top:240px;font-size:28px;font-weight:700;color:{GRAY}", "main.py 6번 줄"))
# the docker run line, same colors
dsegs = [("docker run -d --name my-pg ", None), ("-e POSTGRES_PASSWORD=cafe1234", RED), (" ", None), ("-p 5432:5432", SRV), (" postgres:18", None)]
tdr = T(96, 580, 1728, [("cmd", DRUN)], 34, "Docker와 데이터베이스 7강에서 컨테이너를 만든 명령", fade(6))
o.append(tdr.html())
o.append(tdr.mark(6, 0, "-e POSTGRES_PASSWORD=cafe1234", RED, 0, 0.35))
o.append(tdr.mark(6, 0, "-p 5432:5432", SRV, 0, 0.35))
o.append(caption(tdr.top + tdr.h + 40, "SQL 9강에서 쓴 DSN과 같아요. 포트와 비밀번호가 docker run 옵션과 같아야 접속돼요", 7, size=32))
W("dsn", o, "DSN은 psycopg가 접속할 데이터베이스의 정보를 적은 문자열이에요. SQL 9강에서 쓴 것과 같아요. host=localhost는 내 컴퓨터이고, port=5432는 docker run의 -p 5432:5432에서 왼쪽 번호예요. dbname=shop_demo는 shop.sql을 실행한 데이터베이스, user=postgres는 이미지에 처음부터 있는 관리자 계정이에요. password는 docker run의 POSTGRES_PASSWORD와 같아야 해요. 포트나 비밀번호가 컨테이너의 옵션과 다르면 7파트에서 볼 오류가 나요. 수업에서는 비밀번호를 코드에 적었지만, 배포할 때는 비밀번호를 코드에 두지 않아요.")

# =====================================================================================================================
# Part 4: get_conn and Depends
# =====================================================================================================================
P4 = "4. 요청마다 연결을 여는 get_conn"
o = [sec("get_conn")] + head(P4, "get_conn은 연결을 열고 yield에서 기다려요")
ed = PYED(96, 196, 1728, S136, 1, 16, 26)
o.append(ed.html())
o.append(ed.lsp(1, 13, 3, CONN))
o.append(tag(ed.end(13) + 30, ed.cy(13), "요청마다 FastAPI가 실행하는 함수", lt(SUB), 1, 24))
o.append(ed.under(2, 14, "psycopg.connect(DSN, row_factory=dict_row)", CONN))
o.append(tag(ed.end(14) + 30, ed.cy(14), "연결을 열고, 행은 딕셔너리로 받아요", lt(CONN), 2, 24))
o.append(ed.boxw(3, 15, "yield conn", OR, 4))
o.append(tag(ed.end(15) + 40, ed.cy(15), "경로 함수에 연결을 넘기고 기다려요", lt(OR), 3, 26))
o.append(lspot_off(4))
o.append(ed.tint(4, 0, 3, SRV, 0.22))
o.append(tag(ed.end(1) + 30, ed.cy(1), "import에 추가: psycopg, Depends, dict_row", lt(SRV), 4, 24))
o.append(why("return을 쓰면 함수와 함께 with 블록도 끝나 연결이 닫혀요. yield는 연결을 연 채로 넘겨요.", 5))
W("get_conn", o, "main.py 맨 위에 import와 DSN, get_conn 함수를 추가해요. 함수 안은 SQL 9강에서 쓴 with psycopg.connect 블록이에요. row_factory=dict_row를 지정하면 각 행을 딕셔너리로 받아서, 7강 리스트에 있던 딕셔너리와 모양이 같아요. yield는 오늘 처음 나와요. return을 쓰면 함수가 끝나면서 with 블록도 끝나 연결이 닫히지만, yield는 값을 넘긴 뒤 그 자리에서 멈춰 있어서 연결이 열린 채로 남아요. 경로 함수가 끝나면 FastAPI가 yield 다음부터 이어서 실행하고, with 블록이 끝나면서 commit하고 연결을 닫아요. yield가 든 함수의 동작 원리는 오늘 다루지 않아요. PRODUCT_COLS와 ORDER_COLS는 5파트에서 설명해요.")

# Depends
o = [sec("depends")] + head(P4, "conn=Depends(get_conn)이 실행되는 순서")
ra, rb = fn_range(S136, "def read_products")
er = PYED(96, 196, 1728, S136, ra, rb, 31)
o.append(er.html())
eg = PYED(96, er.top + er.h + 36, 900, S136, 14, 16, 27, attrs=fade(1))
o.append(eg.html())
o.append(er.under(2, 1, "conn=Depends(get_conn)", SRV))
STEPS = [("GET /products 요청이 들어와요", REQ), ("get_conn()을 yield까지 실행해 연결을 열어요", CONN), ("그 연결을 conn에 넣어 read_products를 호출해요", SRV),
         ("read_products가 반환한 값으로 응답을 보내요", RESP), ("get_conn의 나머지를 실행해 commit하고 닫아요", CONN)]
sy = er.top + er.h + 40
for k, (t_, c) in enumerate(STEPS):
    yy = sy + k * 72
    o.append(badge(1040, yy, k + 1, c, None, 48).replace('<p style', f'<p{rise(1 + k)}{DIM("steps")} style', 1))
    o.append(p(f"position:absolute;left:1108px;top:{yy + 6}px;width:716px;font-size:25px;line-height:1.4;color:{INK};word-break:keep-all", e(t_), rise(1 + k) + DIM("steps")))
o.append(eg.lsp(2, 0, 3, CONN))
o.append(er.boxw(3, 1, "read_products", SRV, 4))
o.append(eg.lsp(5, 2, 1, CONN))
o.append(lspot_off(6))
o.append(why("Depends를 쓰면 경로 함수마다 연결을 열고 닫는 코드를 적지 않아도 돼요.", 7))
W("depends", o, "경로 함수의 매개변수에 conn=Depends(get_conn)을 적으면, FastAPI가 요청마다 get_conn을 실행하고 그 연결을 conn에 넣어요. 요청이 들어오면 get_conn을 yield까지 실행해 연결을 열고, 그 연결로 read_products를 호출해요. read_products가 값을 반환하면 먼저 응답을 보내고, 그다음 get_conn의 나머지를 실행해 commit하고 연결을 닫아요. 우리 코드에서 get_conn()을 직접 호출하는 곳은 없어요. depend는 의존한다는 뜻이고, Depends는 이 함수를 실행하려면 연결이 필요하다고 FastAPI에 알리는 표시예요. FastAPI 문서에는 Annotated로 감싼 표기도 나와요. 뜻은 같고, 오늘은 화면에 있는 표기만 써요.")

# return instead of yield
o = [sec("ret")] + head(P4, "yield를 return으로 바꾸면 연결이 먼저 닫혀요")
RET = [l.replace("yield conn", "return conn") for l in S136[13:16]]
e1 = PYED(96, 196, 840, S136, 14, 16, 27, lines=RET)
e2 = PYED(984, 196, 840, S136, 14, 16, 27)
o.append(e1.html())
o.append(e2.html())
o.append(e1.boxw(1, 2, "return", RED, 4))
o.append(e2.boxw(1, 2, "yield", SRV, 4))
cc, co, cs = cmdout("return", "curl -i localhost:8000/products")
tc = T(96, e1.top + e1.h + 30, 840, no_headers([("cmd", cc)] + kinds(co)), 24, "요청을 보내는 터미널", fade(2))
o.append(tc.html())
o.append(tc.box(2, 1, "500 Internal Server Error", RED))
cut = len(cs) - 6
lines = cs[:1] + [f"(중간 {cut}줄은 생략했어요)"] + cs[-5:]
ts = S_(96, tc.top + tc.h + 24, 1728, lines, 20, attrs=fade(3))
o.append(ts.html())
i_e = len(ts.lines) - 1
o.append(ts.box(4, i_e, "psycopg.OperationalError: the connection is closed", RED))
o.append(tag(984, tc.top + 60, "return에서 with 블록이 끝나 연결이 닫혀요.<br>read_products가 닫힌 연결로 SQL을 보내서 오류가 나요", RED, 4, 26, lead=False, w=840))
W("ret", o, "yield를 return으로 바꾸고 같은 요청을 보냈어요. 서버는 켜지지만 응답은 500이고, 서버 터미널 맨 아래에 psycopg.OperationalError: the connection is closed가 나와요. return으로 함수가 끝날 때 with 블록도 끝나서 연결이 닫혀요. FastAPI가 닫힌 연결을 conn에 넣기 때문에 read_products에서 SQL을 보낼 때 오류가 나요. SQL 9강에서 with 블록 밖에서 연결을 썼을 때와 같은 오류예요. 서버 기록 가운데 " + str(cut) + "줄은 FastAPI 내부 코드라서 생략했어요.")
