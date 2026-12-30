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
W("cover", cov, "오늘은 7강에서 만든 쇼핑몰 API의 상품과 주문을 PostgreSQL에 저장해요. 지금은 파이썬 리스트에 들어 있어서 서버가 다시 켜지면 처음 값으로 돌아가요. Docker와 데이터베이스 과목에서 켠 my-pg 컨테이너의 shop_demo에 표 두 개를 만들고, SQL 9강에서 배운 psycopg로 FastAPI가 그 표를 읽고 쓰게 바꿔요. 끝나면 서버를 껐다 켜도 등록한 상품과 주문이 그대로 남아요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: why
# =====================================================================================================================
P1 = "1. 왜 데이터베이스에 저장하나요"

o = [sec("why")] + head(P1, "7강 서버에 지우개를 등록하고 주문도 넣었어요")
W_ = SC["why"]
c1, o1, s1 = cmdout("why", "curl -i -X POST localhost:8000/products")
c2, o2, s2 = cmdout("why", "curl -X POST localhost:8000/orders")
c3, o3, s3 = cmdout("why", "curl localhost:8000/products")
r1 = kinds(o1)
rows = [("cmd", c1), r1[0], ("dim", "(헤더 4줄은 줄였어요)"), r1[-1], ("cmd", c2), ("out", o2), ("cmd", c3), ("out", o3)]
tc = T(96, 196, 1728, rows, 24, "터미널 · 고객", min_fs=21)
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
o.append(caption(ts.top + ts.h + 34, "상품은 5개, 주문은 1개예요. 여기까지는 7강에서 본 그대로예요", 5, SUB, 32))
W("why", o, "7강 끝의 코드로 서버를 켜고 시작해요. 상품 등록 POST로 지우개를 넣으면 201과 함께 5번이 붙어요. 그 지우개를 한 개 주문하고, 상품 목록을 다시 받으면 지우개까지 다섯 개예요. 서버 터미널에도 요청마다 한 줄씩 찍혀요. 여기까지는 7강에서 본 그대로예요. 이제 main.py를 고치다가 저장하는 순간을 봐요. 첫 요청의 헤더 네 줄은 줄였어요." + REAL7)

# lost: the reload
o = [sec("lost")] + head(P1, "main.py를 저장하자 서버가 다시 켜지고, 지우개와 주문이 사라졌어요")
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
tc = T(96, ts.top + ts.h + 30, 1080, [("cmd", c4), ("out", o4), ("cmd", c5), ("out", o5)], 22, "터미널 · 고객", fade(3), min_fs=20)
o.append(tc.html())
o.append(tc.box(4, len(tc.lines) - 1, "[]", RED, pad=4))
o.append(tag(tc.xs(len(tc.lines) - 1, "[]") + 30, tc.y(len(tc.lines) - 1), "주문도 없어요", lt(RED), 4, 22))
o.append(tag(96, tc.top + tc.h + 40, "상품은 다시 4개, 지우개가 없어요", RED, 3, 26, lead=False))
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
o.append(caption(776, "리스트는 서버 프로세스의 메모리에만 있어요. 프로세스가 바뀌면 코드에 적힌 처음 값으로 돌아가요", 5, x=1240, w=584, size=26))
W("lost", o, "main.py를 저장하면 fastapi dev가 파일이 바뀐 걸 알아채고 서버를 다시 켜요. 서버 터미널을 보면 " + pid_old + "번 프로세스가 끝나고 " + pid_new + "번 프로세스가 새로 시작해요. 이제 상품 목록을 다시 받으면 지우개가 없고, 주문 목록은 빈 배열이에요. 7강의 products와 orders는 파이썬 리스트라서 서버 프로세스의 메모리에만 있어요. 새 프로세스는 main.py를 처음부터 다시 읽어서 코드에 적힌 상품 네 개와 빈 주문 리스트로 시작해요. 코드를 고칠 때만이 아니라 서버를 껐다 켜거나 컴퓨터를 다시 켜도 똑같아요. 프로세스 번호는 실행할 때마다 달라요." + REAL7)

# file vs database
o = [sec("file_db")] + head(P1, "1강처럼 orders.json에 저장하면 될까요?")
cols = [("", 330), ("서버를 다시 켜면", 380), ("요청 둘이 동시에 쓰면", 520), ("주문 만 개 중 하나 고치기", 498)]
FR = [("파이썬 리스트 (7강)", "처음 값으로 돌아가요", "한 프로세스 안에서만 있어요", "for로 처음부터 찾아요"),
      ("파일 orders.json (1강)", "남아요", "둘 다 읽고 써서 하나가 덮여요", "파일 전체를 읽고 다시 써요"),
      ("데이터베이스", "남아요", "차례대로 받아서 둘 다 남아요", "WHERE로 그 줄만 바꿔요")]
colors = {(0, 1): RED, (1, 2): RED, (1, 3): RED, (2, 1): SRV, (2, 2): SRV, (2, 3): SRV}
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in FR], 27, 92, attrs=STAGGER(1, 120), colors=colors))
# two writers on one file
y0 = 590
o.append(p(f"position:absolute;left:96px;top:{y0}px;font-size:28px;font-weight:900;color:{INK}", "파일에 둘이 동시에 쓰면", fade(2)))
fy = y0 + 70
o.append(nbox(96, fy + 60, 300, 120, "orders.json", DB, "주문 3개", 2, fs=26))
o.append(nbox(560, fy, 360, 100, "요청 A", REQ, "읽기 3개 → 1개 더해 쓰기", 3, fs=26))
o.append(nbox(560, fy + 140, 360, 100, "요청 B", REQ, "읽기 3개 → 1개 더해 쓰기", 3, fs=26))
o.append(arrow(406, fy + 100, 550, fy + 50, REQ, 3, 4, 14))
o.append(arrow(406, fy + 140, 550, fy + 190, REQ, 3, 4, 14))
o.append(arrow(930, fy + 50, 1080, fy + 100, REQ, 4, 4, 14))
o.append(arrow(930, fy + 190, 1080, fy + 140, REQ, 4, 4, 14))
o.append(nbox(1090, fy + 60, 300, 120, "orders.json", RED, "주문 4개", 4, fs=26))
o.append(tag(1420, fy + 120, "5개여야 하는데 하나가 덮여 사라졌어요", RED, 4, 26, w=404))
o.append(caption(940, "Docker와 데이터베이스 4강에서 본 이유 그대로예요. 오늘은 DB에 저장해요", 5, SUB, 28))
W("file_db", o, "1강에서는 주문을 orders.json 파일에 저장했어요. 파일은 서버를 다시 켜도 남아요. 그런데 서버는 고객 여럿의 요청을 동시에 받아요. 두 요청이 같은 순간에 파일을 읽으면 둘 다 주문 3개를 읽고, 각자 하나를 더해 4개로 써요. 나중에 쓴 쪽이 앞의 것을 덮어서 주문 하나가 사라져요. 주문이 만 개가 되면 하나를 고칠 때도 파일 전체를 읽고 다시 써야 해요. Docker와 데이터베이스 4강에서 데이터베이스를 쓰는 이유로 본 세 가지예요. 데이터베이스 서버는 요청을 차례대로 받아 지켜 주고, WHERE로 그 줄만 찾아 바꿔요. 아래 그림은 설명용 그림이고 실행 결과는 아니에요.")

# =====================================================================================================================
# Part 2: big picture
# =====================================================================================================================
P2 = "2. 큰 그림"
o = [sec("big")] + head(P2, "FastAPI가 psycopg로 SQL을 보내고, 받은 줄을 JSON으로 돌려줘요")
yb, hb = 230, 260
ya, yr = yb + 80, yb + 180   # the request arrows and the answer arrows, one height each
o.append(nbox(96, yb, 220, hb, "curl", CLI, "고객", None, fs=36))
o.append(nbox(556, yb, 280, hb, "FastAPI", SRV, "main.py · :8000", None, fs=36))
o.append(nbox(1076, yb, 200, hb, "psycopg", CONN, "연결", None, fs=32))
o.append(cyl(1496, yb - 25, 328, hb + 50, "my-pg", DB, "postgres:18 · 5432<br>데이터베이스 shop_demo"))
LINKS = [(326, 546, "GET /products", REQ, 1, "JSON 배열", RESP, 5), (846, 1066, "conn.execute", CONN, 2, "딕셔너리 4개", CONN, 4),
         (1286, 1486, "SELECT …", DB, 2, "줄 4개", DB, 3)]
for x1, x2, go, gc, g_o, back, bc, b_o in LINKS:
    o.append(arrow(x1, ya, x2, ya, gc, g_o, 5, 18))
    o.append(arrow(x2, yr, x1, yr, bc, b_o, 5, 18, dash=True))
    o.append(label((x1 + x2) / 2, ya - 36, go, gc, g_o, 26))
    o.append(label((x1 + x2) / 2, yr + 38, back, bc, b_o, 26))
# what each link speaks
LK = [("curl ↔ FastAPI", "HTTP와 JSON", "2강", REQ), ("FastAPI ↔ psycopg", "파이썬 함수 호출 (conn.execute)", "오늘", CONN), ("psycopg ↔ PostgreSQL", "SQL과 표의 줄", "SQL 과목", DB)]
o.append(f'<div{STAGGER(6, 100)} style="position:absolute;left:96px;top:600px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:112px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:540px;font-family:{MONO};font-size:32px;font-weight:700;color:{c}", e(a)) + p(f"width:900px;font-size:34px;color:{INK}", e(b))
                   + p(f"flex:1;text-align:right;font-size:28px;color:{GRAY}", e(n)) + '</div>' for a, b, n, c in LK) + '</div>')
W("big", o, "오늘의 큰 그림이에요. 고객 curl이 GET /products를 보내면 FastAPI가 받아요. 여기까지는 7강과 같아요. 바뀌는 건 오른쪽이에요. FastAPI 함수가 psycopg에게 SQL을 맡기면 psycopg가 my-pg 컨테이너의 shop_demo 데이터베이스에 SELECT를 보내고, PostgreSQL은 표의 줄 네 개를 돌려줘요. psycopg는 그 줄을 파이썬 딕셔너리로 바꿔 주고, FastAPI는 7강처럼 JSON 배열로 고객에게 보내요. 아래 표처럼 칸마다 쓰는 말이 달라요. 고객과는 2강의 HTTP, 데이터베이스와는 SQL 과목의 SQL이에요. 이 덱에서 psycopg 연결은 회청색, 데이터베이스와 SQL은 갈색으로 그려요.")

# one connection per request
o = [sec("borrow")] + head(P2, "요청 하나마다 연결을 빌려 쓰고, 끝나면 돌려줘요")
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
o.append(caption(860, "연결은 요청 안에서만 열려 있어요. 다음 요청은 새 연결을 받아요", 5, size=32))
o.append(why("요청마다 따로 열면 한 고객의 실수가 다른 고객의 연결에 남지 않아요.", 6))
W("borrow", o, "서버는 연결 하나를 계속 붙잡고 있지 않아요. 요청이 올 때마다 데이터베이스 연결을 열어 그 요청의 SQL을 보내고, 응답을 보낸 뒤 commit하고 닫아요. 다음 요청은 새 연결을 받아요. 은행 창구 번호표처럼 요청 하나가 연결 하나를 잠깐 빌려 쓰고 돌려준다고 생각하면 돼요. 이렇게 하면 한 요청에서 난 오류가 다음 고객의 연결에 남지 않아요. 요청마다 연결을 새로 여는 비용이 커지면 연결 몇 개를 열어 두고 돌려 쓰는 연결 풀을 쓰는데, 오늘은 다루지 않아요. 이 장은 설명용 그림이에요.")

# =====================================================================================================================
# Part 3: preparing the database
# =====================================================================================================================
P3 = "3. 데이터베이스 준비하기"
o = [sec("prep")] + head(P3, "my-pg를 켜고, shop.sql을 받아 shop_demo에 넣어요")
DRUN = "docker run -d --name my-pg -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 postgres:18"
MKDB = 'docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_demo"'
t1 = T(96, 196, 1728, [("cmd", DRUN), ("cmd", MKDB), ("cmd", "docker start my-pg")], 24, "터미널 · Docker와 데이터베이스 7강의 컨테이너")
o.append(t1.html())
o.append(tag(t1.xs(0, DRUN) + 30, t1.y(0), "처음이면 만들고", lt(SUB), 1, 24))
o.append(tag(t1.xs(1, MKDB) + 30, t1.y(1), "몇 초 뒤, 데이터베이스도 만들어요", lt(SUB), 1, 24))
o.append(tag(t1.xs(2, "docker start my-pg") + 30, t1.y(2), "이미 만들어 둔 my-pg가 있으면 이것만", lt(SUB), 1, 24))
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
o.append(tag(t2.xs(i_x, x_cmd) + 24, t2.y(i_x), "파일 내용을 psql에 흘려 넣어요", lt(DB), 4, 22))
i_n = t2.find("NOTICE")
o.append(tag(t2.xs(i_n, t2.lines[i_n][1]) + 30, t2.y(i_n), "처음 넣을 때만 나와요. 지울 표가 아직 없다는 알림", lt(GRAY), 5, 22))
i_i = t2.find("INSERT 0 4")
o.append(t2.box(5, i_i, "INSERT 0 4", SRV))
o.append(tag(t2.xs(i_i, "INSERT 0 4") + 30, t2.y(i_i), "상품 4줄", lt(SRV), 5, 22))
W("prep", o, "데이터베이스부터 준비해요. Docker와 데이터베이스 7강에서 만든 my-pg 컨테이너가 있으면 docker start my-pg로 켜고, 없으면 그때와 같은 docker run으로 만들어요. 새 컨테이너에는 shop_demo가 없으니, 데이터베이스가 다 켜진 뒤 CREATE DATABASE도 한 번 쳐요. docker logs my-pg에 ready to accept connections가 두 번 보이면 다 켜진 거예요. 너무 빨리 치면 psql이 접속하지 못했다는 오류가 나니 몇 초 뒤에 다시 쳐요. 비밀번호 cafe1234와 5432번 포트를 기억해 둬요. 다음은 오늘 쓸 표를 만드는 SQL 파일 shop.sql이에요. 2강에서 연습 서버를 받을 때처럼 curl -O로 받아요. docker exec -i로 psql을 켜고 꺾쇠로 파일 내용을 흘려 넣는 방법은 Docker와 데이터베이스 7강에서 본 그대로예요. 처음 넣으면 지울 표가 없다는 NOTICE가 두 번 나오고, 표 두 개를 만든 뒤 상품 네 줄을 넣어요. NOTICE와 DROP TABLE은 순서가 섞여 찍히기도 해요. 다시 넣으면 NOTICE 없이 표를 지우고 새로 만들어서, 언제든 처음 상태로 돌아갈 수 있어요. 맨 위 창은 칠 명령만 적었고 출력은 뺐어요. 받는 화면은 같은 파일을 연습용 서버에 올려 실제로 받은 결과예요." + PSQLN)

# the two tables
o = [sec("tables")] + head(P3, "상품 표와 주문 표, 주문은 상품 번호로 이어져요")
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
o.append(tag(1580, 702, "주문의 product_id는 products에 있는 id만", RED, 3, 24, lead=False, w=244))
o.append(tag(1580, 293, "id는 DB가 1, 2, 3… 붙여요", DB, 1, 24, lead=False, w=244))
o.append(why("SQL 이름은 sold_out처럼 밑줄로 써요. 따옴표 없는 이름은 PostgreSQL이 소문자로 바꿔요.", 4))
W("tables", o, "shop.sql이 만든 표 두 개예요. products의 id는 SQL 2강의 GENERATED ALWAYS AS IDENTITY라서 번호를 데이터베이스가 1, 2, 3 차례로 붙여요. 7강의 next_product_id 함수가 하던 일이에요. 상품 이름의 열은 soldOut이 아니라 sold_out이에요. PostgreSQL은 따옴표 없이 쓴 이름을 소문자로 바꿔서, soldOut이라고 써도 soldout이 돼요. 그래서 SQL에서는 밑줄 이름을 쓰고, JSON 이름과는 5파트에서 맞춰요. orders의 product_id는 REFERENCES products (id), SQL 2강의 외래 키예요. products에 없는 번호로는 주문을 넣을 수 없고, 주문이 있는 상품은 지울 수 없어요. 이 규칙을 6파트에서 다시 만나요. qty의 CHECK는 7강의 Field(ge=1, le=10)과 같은 범위예요.")

# rows: the list became rows
o = [sec("rows")] + head(P3, "psql로 보면, 7강 리스트의 네 줄이 표의 네 줄이 됐어요")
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
o.append(caption(ed.top + ed.h + 30, "이름은 sold_out, 값은 t와 f로 보여요. psycopg는 True와 False로 바꿔 줘요", 4, size=28))
W("rows", o, "표에 들어간 줄을 psql로 확인해요. 위는 SELECT * FROM products 결과이고, 아래는 7강 main.py의 products 리스트예요. 같은 볼펜이 위에서는 2번 줄, 아래에서는 리스트의 두 번째 딕셔너리예요. 이름은 sold_out과 soldOut으로 달라요. 참과 거짓은 psql이 t와 f로 보여 주는데, 파이썬에서 받으면 psycopg가 True와 False로 바꿔 줘요. 이제 리스트 대신 이 표에서 읽고 쓰면 돼요." + PSQLN)

# uv add psycopg
o = [sec("uv_add")] + head(P3, "uv add로 psycopg를 shop-api에 넣어요")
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
o.append(tag(96, tu.top + tu.h + 60, "[binary]: PostgreSQL에 접속하는 부품까지 한 번에 받아요", DB, 1, 28, lead=False))
o.append(tag(96, tu.top + tu.h + 130, "큰따옴표: zsh가 대괄호를 파일 이름 패턴으로 읽지 않게 해요", SUB, 3, 28, lead=False))
o.append(caption(tpy.top + tpy.h + 40, "fastapi[standard] 아래에 한 줄이 늘었어요", 2, SUB, 30, x=1000, w=824))
W("uv_add", o, "psycopg는 SQL 9강에서 파이썬과 PostgreSQL을 잇는 데 쓴 패키지예요. shop-api 폴더에서 uv add \"psycopg[binary]\"를 쳐요. 대괄호 안 binary는 PostgreSQL에 접속하는 부품까지 한 번에 받는 묶음이에요. 대괄호가 있어서 SQL 9강처럼 큰따옴표로 감싸요. 감싸지 않으면 zsh가 대괄호를 파일 이름 패턴으로 읽어요. 끝나면 pyproject.toml의 dependencies에 3강에서 넣은 fastapi[standard] 아래로 psycopg 줄이 생겨요. 받는 데 걸린 시간은 컴퓨터마다 달라요." + UVN)

# DSN
o = [sec("dsn")] + head(P3, "DSN 한 줄에 어느 데이터베이스에 붙을지 적어요")
DSN_LINE = S136[5]
segs = [("DSN = \"", None, None), ("host=localhost", CLI, "내 컴퓨터"), (" ", None, None), ("port=5432", SRV, "-p 5432:5432"), (" ", None, None),
        ("dbname=shop_demo", DB, "shop.sql을 넣은 곳"), (" ", None, None), ("user=postgres", HDR, "기본 관리자"), (" ", None, None),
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
tdr = T(96, 580, 1728, [("cmd", DRUN)], 34, "Docker와 데이터베이스 7강에서 켠 명령", fade(6))
o.append(tdr.html())
o.append(tdr.mark(6, 0, "-e POSTGRES_PASSWORD=cafe1234", RED, 0, 0.35))
o.append(tdr.mark(6, 0, "-p 5432:5432", SRV, 0, 0.35))
o.append(caption(tdr.top + tdr.h + 40, "SQL 9강의 DSN과 같은 줄이에요. 컨테이너를 켠 옵션과 짝이 맞아야 붙어요", 7, size=32))
W("dsn", o, "psycopg에게 어느 데이터베이스에 붙을지 알려 주는 한 줄이 DSN이에요. SQL 9강에서 쓴 줄과 같아요. host=localhost는 내 컴퓨터, port=5432는 docker run의 -p 5432:5432로 열어 둔 문이에요. dbname=shop_demo는 shop.sql을 넣은 데이터베이스, user=postgres는 이미지가 처음부터 만들어 둔 관리자예요. password는 docker run의 POSTGRES_PASSWORD와 같아야 해요. 컨테이너를 켠 옵션과 짝이 하나라도 어긋나면 7파트에서 볼 오류가 나요. 오늘은 수업용이라 비밀번호를 코드에 적었어요. 배포할 때는 비밀번호를 코드에 두지 않아요.")

# =====================================================================================================================
# Part 4: get_conn and Depends
# =====================================================================================================================
P4 = "4. 연결을 빌려주는 get_conn"
o = [sec("get_conn")] + head(P4, "get_conn은 연결을 열고, yield로 빌려준 채 기다려요")
ed = PYED(96, 196, 1728, S136, 1, 16, 26)
o.append(ed.html())
o.append(ed.lsp(1, 13, 3, CONN))
o.append(tag(ed.end(13) + 30, ed.cy(13), "def: 7강까지의 함수와 같은 모양", lt(SUB), 1, 24))
o.append(ed.under(2, 14, "psycopg.connect(DSN, row_factory=dict_row)", CONN))
o.append(tag(ed.end(14) + 30, ed.cy(14), "연결 열기. 줄은 딕셔너리로", lt(CONN), 2, 24))
o.append(ed.boxw(3, 15, "yield conn", OR, 4))
o.append(tag(ed.end(15) + 40, ed.cy(15), "연결을 빌려주고 여기서 기다려요", lt(OR), 3, 26))
o.append(lspot_off(4))
o.append(ed.tint(4, 0, 3, SRV, 0.22))
o.append(tag(ed.end(1) + 30, ed.cy(1), "import 세 줄: psycopg, Depends, dict_row", lt(SRV), 4, 24))
o.append(why("return이면 함수가 끝나며 with 블록도 끝나 연결이 바로 닫혀요. yield는 연결을 연 채로 넘겨요.", 5))
W("get_conn", o, "main.py 맨 위가 이렇게 바뀌어요. import 세 줄이 새로 생기고, DSN 아래에 get_conn 함수가 있어요. 안쪽은 SQL 9강에서 쓴 with psycopg.connect 블록이에요. row_factory=dict_row를 주면 줄 하나를 딕셔너리로 받아서, 7강의 리스트 안 딕셔너리와 같은 모양이 돼요. 처음 보는 건 yield예요. return은 값을 돌려주며 함수를 끝내요. 함수가 끝나면 with 블록도 끝나서 연결이 닫혀요. yield는 값을 건네주고 그 자리에서 멈춰 기다려요. 연결을 연 채로 빌려주는 거예요. 경로 함수가 일을 마치면 FastAPI가 get_conn을 다시 움직여서 yield 다음, 곧 with 블록의 끝으로 가요. 블록이 끝나면 commit하고 연결을 닫아요. yield가 들어간 함수의 원리는 오늘 다루지 않고, 연결을 빌려주는 모양으로만 기억해요. PRODUCT_COLS 두 줄은 5파트에서 봐요.")

# Depends
o = [sec("depends")] + head(P4, "conn=Depends(get_conn)을 적으면 FastAPI가 요청마다 연결을 넣어 줘요")
ra, rb = fn_range(S136, "def read_products")
er = PYED(96, 196, 1728, S136, ra, rb, 31)
o.append(er.html())
eg = PYED(96, er.top + er.h + 36, 900, S136, 14, 16, 27, attrs=fade(1))
o.append(eg.html())
o.append(er.under(2, 1, "conn=Depends(get_conn)", SRV))
STEPS = [("요청 GET /products가 와요", REQ), ("get_conn()을 불러 yield까지 돌려요", CONN), ("받은 연결을 conn 칸에 넣어 read_products를 불러요", SRV),
         ("read_products가 return하면 응답을 보내요", RESP), ("get_conn의 나머지가 돌아 commit하고 연결을 닫아요", CONN)]
sy = er.top + er.h + 40
for k, (t_, c) in enumerate(STEPS):
    yy = sy + k * 72
    o.append(badge(1040, yy, k + 1, c, None, 48).replace('<p style', f'<p{rise(1 + k)}{DIM("steps")} style', 1))
    o.append(p(f"position:absolute;left:1108px;top:{yy + 6}px;width:716px;font-size:25px;line-height:1.4;color:{INK};word-break:keep-all", e(t_), rise(1 + k) + DIM("steps")))
o.append(eg.lsp(2, 0, 3, CONN))
o.append(er.boxw(3, 1, "read_products", SRV, 4))
o.append(eg.lsp(5, 2, 1, CONN))
o.append(lspot_off(6))
o.append(why("Depends에 맡기면 경로 함수마다 연결을 열고 닫는 줄을 따로 쓰지 않아도 돼요.", 7))
W("depends", o, "경로 함수의 매개변수에 conn=Depends(get_conn)을 적으면, FastAPI가 요청이 올 때마다 get_conn을 대신 불러요. 순서는 오른쪽 다섯 단계예요. 요청이 오면 get_conn을 yield까지 돌려 연결을 열고, 그 연결을 conn 칸에 넣어 read_products를 불러요. read_products가 return하면 FastAPI가 응답을 고객에게 보내요. 그다음 get_conn의 yield 다음이 돌고, with 블록이 끝나서 commit하고 연결을 닫아요. 우리가 get_conn()을 직접 부르는 곳은 한 군데도 없어요. Depends는 의존성이라는 뜻이고, 이 함수가 돌려면 연결이 있어야 한다고 FastAPI에게 알려 주는 표시예요. FastAPI 문서에는 Annotated로 감싼 모양도 나오는데, 같은 뜻이고 오늘은 이 모양만 써요. 연결은 경로 함수마다 같은 방법으로 받아요.")

# return instead of yield
o = [sec("ret")] + head(P4, "yield를 return으로 바꾸면, 닫힌 연결이 넘어가요")
RET = [l.replace("yield conn", "return conn") for l in S136[13:16]]
e1 = PYED(96, 196, 840, S136, 14, 16, 27, lines=RET)
e2 = PYED(984, 196, 840, S136, 14, 16, 27)
o.append(e1.html())
o.append(e2.html())
o.append(e1.boxw(1, 2, "return", RED, 4))
o.append(e2.boxw(1, 2, "yield", SRV, 4))
cc, co, cs = cmdout("return", "curl -i localhost:8000/products")
tc = T(96, e1.top + e1.h + 30, 840, no_headers([("cmd", cc)] + kinds(co)), 24, "터미널 · 고객", fade(2))
o.append(tc.html())
o.append(tc.box(2, 1, "500 Internal Server Error", RED))
cut = len(cs) - 6
lines = cs[:1] + [f"(중간 {cut}줄은 줄였어요)"] + cs[-5:]
ts = S_(96, tc.top + tc.h + 24, 1728, lines, 20, attrs=fade(3))
o.append(ts.html())
i_e = len(ts.lines) - 1
o.append(ts.box(4, i_e, "psycopg.OperationalError: the connection is closed", RED))
o.append(tag(984, tc.top + 60, "return하는 순간 with 블록이 끝나 연결이 닫혀요.<br>read_products는 닫힌 연결로 SQL을 보내요", RED, 4, 26, lead=False, w=840))
W("ret", o, "yield 대신 return을 쓰면 어떻게 되는지 한 단어만 바꿔 봤어요. 서버는 켜지고, 요청을 보내면 500이에요. 서버 터미널 맨 아래가 psycopg.OperationalError, 연결이 닫혔다는 말이에요. return은 함수를 끝내니까 with 블록도 끝나고 연결이 닫혀요. FastAPI는 닫힌 연결을 conn에 넣어 주고, read_products가 거기에 SQL을 보내다가 막혀요. SQL 9강에서 with 밖에서 연결을 쓰면 나던 오류와 같은 문구예요. 서버 기록에서 중간 " + str(cut) + "줄은 FastAPI 안쪽 파일이라 줄였어요. 헤더 네 줄도 줄였어요." + REALN)
