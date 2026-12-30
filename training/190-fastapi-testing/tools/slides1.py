# Slides of FastAPI 12강, cover to part 4. Run through gen.py, which defines the helpers.
UT = "uv run pytest -q"

# =====================================================================================================================
# cover
# =====================================================================================================================
o = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
     '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 12강</p>',
     f'<h1 id="cov-h1"{SLAM(1)} style="font-size:104px;font-weight:900;line-height:1.14;color:#F6F5F1">API 테스트</h1>',
     '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">다시 치던 curl을<br>명령 한 줄로 바꿔요</p>']
o.append(nbox(1240, 170, 480, 130, "uv run pytest", "#8FB3FF", "테스트 14개", 2, fill="#252C3A", subc="#C9D2E3"))
o.append(nbox(1240, 450, 480, 130, "쇼핑몰 API", "#5BC48A", "app", 2, fill="#252C3A", subc="#C9D2E3"))
o.append(cyl(1240, 730, 210, 190, "shop_test", "#C4B2FF", "연습용", rise(3), fill="#252C3A", subc="#C9D2E3"))
o.append(cyl(1510, 730, 210, 190, "shop_demo", "#E0A872", "그대로", rise(3), fill="#252C3A", subc="#C9D2E3"))
o.append(arrow(1480, 310, 1480, 440, "#E79A2C", 3, 5, 20))
o.append(arrow(1345, 590, 1345, 720, "#C4B2FF", 4, 5, 20))
W("cover", o, "코드를 고칠 때마다 curl을 다시 치던 일을 오늘은 uv run pytest 한 줄로 바꿔요. 11강에서 파일을 나눈 shop-api를 그대로 이어 쓰고, API 코드는 고치지 않아요. pytest의 assert와 실패 화면 읽기는 파이썬 프로그래밍 19강에서 배웠어요. 오늘은 그 pytest로 API에 요청을 보내고, 테스트가 수업용 상품과 주문을 건드리지 않게 만들어요. 끝나면 테스트 14개가 1초도 안 걸려 돌아요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the test that fails the second time
# =====================================================================================================================
P1 = "1. 두 번 돌리면 깨지는 테스트"

o = [sec("curls")] + head(P1, "코드를 고칠 때마다 같은 curl을 다시 치고, 눈으로 읽어요")
rows, marks = [], []
for k, (needle, c, say) in enumerate([("soldOut", SRV, "4개인가요?"), ("404", RESP, "404인가요?"), ("201", RESP, "201인가요?"), ("400", RESP, "400인가요? 문장은 맞나요?")]):
    r = SC["curls"][k]
    body = no_headers(kinds(clean(r["out"]).rstrip("\n")))
    body = [b for b in body if b[1].strip()]
    rows.append(("cmd", r["cmd"]))
    marks.append((len(rows), say, c))
    rows += body
t = T(96, 196, 1728, rows, 26, "터미널 · 고객", min_fs=24)
o.append(t.html())
o.append(tag(t.xs(t.find("HTTP/1.1 404"), "HTTP/1.1 404 Not Found") + 30, t.y(t.find("HTTP/1.1 404")), "404인가요? 문장은요?", lt(OR), 2, 26))
o.append(tag(t.xs(t.find("HTTP/1.1 201"), "HTTP/1.1 201 Created") + 30, t.y(t.find("HTTP/1.1 201")), "201인가요? 번호도 왔나요?", lt(OR), 3, 26))
o.append(tag(t.xs(t.find("HTTP/1.1 400"), "HTTP/1.1 400 Bad Request") + 30, t.y(t.find("HTTP/1.1 400")), "400인가요? 품절이라고 하나요?", lt(OR), 4, 26))
i0 = max(k for k, (_, x) in enumerate(t.lines) if k < t.find("curl -i localhost:8000/products/999"))
o.append(tag(t.xs(i0, t.lines[i0][1]) + 30, t.y(i0), "상품 네 개가 다 있나요?", lt(OR), 1, 26))
o.append(caption(t.top + t.h + 40, "한 줄 고칠 때마다 네 번 치고 네 번 읽어요. 한 번이라도 건너뛰면 고장을 몰라요", 5, size=34))
W("curls", o, "11강에서 파일을 나눈 뒤에도, 응답이 그대로인지 보려고 같은 curl을 다시 쳤어요. 상품 목록에 네 개가 다 있는지, 없는 상품은 404인지, 등록하면 201인지, 품절인 볼펜은 400인지 하나씩 봐요. 코드를 한 줄 고칠 때마다 이걸 다시 해야 해요. 급하면 한두 개를 건너뛰고, 하필 그 자리가 고장 나 있기도 해요. 파이썬 프로그래밍 19강에서 눈 대신 assert로 확인하게 했던 일을 이번에는 API에 해요." + REALC)

o = [sec("first")] + head(P1, "TestClient로 요청을 보내는 테스트 두 개를 적었어요")
ed = SRC(96, 196, 1130, X.FIRST, "test_first.py", fs=27)
o.append(ed.html())
cmd, out = run_of("first", 0)
adds = [l for l in out if l.startswith(" + ")]
tu = T(1256, 196, 568, [("cmd", cmd)] + [("ok", l) for l in adds], 24, "터미널 · shop-api")
o.append(tu.html())
tr = T(1256, tu.top + tu.h + 30, 568, last("first", 1), 30, "터미널 · shop-api", fade(4))
o.append(tr.html())
o.append(ed.under(1, 4, "client = TestClient(app)", CLI))
o.append(ed.under(2, 8, 'client.get("/products")', REQ))
o.append(ed.tint(3, 9, 1, SRV))
o.append(ed.tint(3, 14, 1, SRV))
o.append(tr.box(4, 1, "2 passed", SRV))
o.append(caption(ed.top + ed.h + 34, "서버를 켜지 않았는데 요청이 가고 답이 왔어요. 둘 다 통과예요", 5, size=34))
W("first", o, "먼저 uv add --dev pytest로 pytest를 넣어요. 19강과 같은 명령이에요. test_first.py에서 처음 보는 이름은 TestClient 하나예요. main.py의 app을 넘기면 curl처럼 요청을 보내는 client를 만들어 줘요. client.get은 GET을, client.post는 POST를 보내요. 첫 테스트는 상품이 네 개인지, 둘째는 지우개를 등록하면 201인지 확인해요. uv run pytest를 치면 둘 다 통과예요. TestClient가 어떻게 서버 없이 답을 받는지는 2파트에서 봐요. 통과를 나타내는 점 줄은 뺐어요." + REALT)

o = [sec("second")] + head(P1, "아무것도 안 고치고 다시 돌렸더니 실패해요")
t = T(96, 196, 1728, py("first", 2, ["def test_read_products", "res = client", ">  ", "E       Assertion", "FAILED", "1 failed"]), 30, "터미널 · shop-api")
o.append(t.html())
i = t.find("E       Assertion")
o.append(t.box(1, i, "5 == 4", RED, pad=6))
o.append(tag(t.xs(i, t.lines[i][1]) + 40, t.y(i), "상품이 다섯 개예요", lt(RED), 1, 30))
o.append(t.box(2, t.find("1 failed"), "1 failed", RED))
o.append(caption(t.top + t.h + 40, "코드도 테스트도 한 글자 안 바꿨어요. 그사이 무엇이 바뀌었을까요?", 3, size=36))
W("second", o, "똑같은 명령을 한 번 더 치면 이번에는 1 failed예요. 19강에서 배운 대로 E로 시작하는 줄을 봐요. 나온 값은 5, 적은 값은 4예요. 상품이 다섯 개라는 말이에요. API 코드도 테스트도 고친 적이 없어요. 바뀐 건 다른 곳이에요. 답을 보기 전에 어디가 바뀌었을지 물어봐요. 실패 화면 가운데의 긴 줄은 줄였어요." + REALT)

o = [sec("left")] + head(P1, "테스트가 등록한 지우개가 진짜 상품 표에 남았어요")
cmd, out = run_of("first", 3)
t = T(96, 196, 1100, [("cmd", cmd)] + [("out", l) for l in out], 26, "터미널 · shop-api", soft=True)
o.append(t.html())
for n in (0, 1):
    i = t.find("지우개", n)
    o.append(t.mark(1, i, t.lines[i][1].strip(), RED, 0, 0.34))
    o.append(tag(t.xs(i, t.lines[i][1]) + 90, t.y(i), f"{'첫' if n == 0 else '두'} 번째 실행", lt(RED), 1, 26))
bx = 1250
o.append(nbox(bx, 196, 574, 96, "test_create_product", CLI, None, 2, fs=28))
o.append(nbox(bx, 372, 574, 96, "get_conn", SRV, None, 2, fs=28))
o.append(cyl(bx, 560, 574, 190, "shop_demo", DB, "수업용 상품과 주문", fade(2)))
o.append(arrow(bx + 287, 300, bx + 287, 364, REQ, 2, 5, 18))
o.append(arrow(bx + 287, 476, bx + 287, 552, DB, 3, 5, 18))
o.append(tag(bx + 310, 514, "INSERT 뒤 COMMIT", DB, 3, 26, lead=False))
o.append(caption(860, "돌릴 때마다 한 줄씩 늘어요. 고객이 쓰는 데이터베이스였다면 상품 목록에 지우개가 두 줄이에요", 4, size=32))
W("left", o, "psql로 상품 표를 보면 지우개가 두 줄 있어요. 5번은 첫 번째 실행, 6번은 두 번째 실행이 넣었어요. 8강에서 만든 get_conn은 요청이 끝나면 COMMIT해요. 테스트가 보낸 요청도 요청이라서, 진짜 shop_demo에 그대로 저장됐어요. 첫 실행에서는 목록을 먼저 세어서 네 개였고, 그다음에 지우개가 들어갔어요. 그래서 두 번째 실행부터 다섯 개로 시작해요. 오늘 할 일이 정해졌어요. 테스트가 진짜 상품을 바꾸지 않아야 하고, 몇 번을 돌려도 같은 결과가 나와야 해요." + PSQLN)

# =====================================================================================================================
# Part 2: TestClient
# =====================================================================================================================
P2 = "2. TestClient로 요청 보내기"
o = [sec("tc_big")] + head(P2, "TestClient는 서버를 거치지 않고 app에 바로 요청을 넘겨요")
ax, aw = 900, 300
o.append(nbox(96, 250, 260, 150, "curl", CLI, "터미널", None, fs=36))
o.append(nbox(480, 250, 300, 150, "localhost:8000", GRAY, "켜 둔 서버", None, fs=28))
o.append(nbox(96, 560, 260, 150, "TestClient", CLI, "pytest 안", 2, fs=34))
o.append(nbox(ax, 230, aw, 500, "app", SRV, "main.py", None, fs=44))
o.append(nbox(1310, 405, 200, 150, "get_conn", CONN, "연결", None, fs=28))
o.append(cyl(1620, 385, 204, 190, "shop_demo", DB, "진짜 표"))
o.append(arrow(366, 325, 470, 325, REQ, 1, 6, 20))
o.append(arrow(790, 325, 890, 325, REQ, 1, 6, 20))
o.append(arrow(366, 635, 890, 635, REQ, 2, 6, 20))
o.append(label(628, 590, 'get("/products")', REQ, 2, 28))
o.append(arrow(1210, 480, 1300, 480, CONN, 3, 6, 18))
o.append(arrow(1520, 480, 1610, 480, DB, 3, 6, 18))
o.append(caption(800, "들어가는 길만 달라요. 경로 함수, 422 검사, get_conn, SQL은 curl을 보냈을 때와 똑같이 돌아요", 4, size=34))
o.append(why("서버를 켜고 끌 필요가 없고, 답을 파이썬 값으로 받아 assert로 바로 견줘요.", 5))
W("tc_big", o, "TestClient는 app을 직접 부르는 고객이에요. curl은 8000번에서 기다리는 서버로 요청을 보내고, 서버가 그 요청을 app에 넘겨요. TestClient는 가운데 서버를 건너뛰고 app에 바로 넘겨요. 그래서 uv run fastapi dev를 켜지 않아도 되고, 8000번을 다른 프로그램이 쓰고 있어도 상관없어요. app 안에서 일어나는 일은 같아요. 주소에 맞는 경로 함수를 찾고, 값을 검사해서 422를 보내고, get_conn으로 연결을 받아 SQL을 보내요. 그래서 지우개도 진짜로 저장됐어요. 이 장은 설명용 그림이에요. TestClient에 필요한 패키지는 fastapi[standard]에 들어 있어서 따로 넣지 않아요.")

o = [sec("tc_map")] + head(P2, "curl에서 읽던 자리를 파이썬 값으로 꺼내요")
r = SC["curls"][2]
t = T(96, 196, 1728, [("cmd", r["cmd"])] + [x for x in no_headers(kinds(clean(r["out"]).rstrip("\n"))) if x[1].strip()], 27, "터미널 · 고객")
o.append(t.html())
code = ['res = client.post("/products", json={"name": "지우개", "price": 5200})', "assert res.status_code == 201", 'assert res.json()["name"] == "지우개"']
ed = Ed(96, t.top + t.h + 30, 1728, code, "이렇게 적어요", 32, 1, None, "", folder="shop-api", lang="PY")
o.append(ed.html())
o.append(t.mark(1, 0, "-X POST localhost:8000/products", REQ, 0, .40)); o.append(ed.under(1, 0, 'client.post("/products"', lt(REQ)))
o.append(t.mark(2, 0, '\'{"name": "지우개", "price": 5200}\'', BODY, 0, .45)); o.append(ed.under(2, 0, 'json={"name": "지우개", "price": 5200}', lt(BODY)))
o.append(t.mark(3, 1, "201", RESP, 0, .60)); o.append(ed.under(3, 1, "res.status_code", lt(RESP)))
i = t.find('{"id"')
o.append(t.mark(4, i, t.lines[i][1], SRV, 0, .40)); o.append(ed.under(4, 2, "res.json()", lt(SRV)))
cols = [("curl", 560), ("TestClient", 560), ("받는 값", 608)]
TR = [("-X POST … -d '…'", "client.post(주소, json=…)", "딕셔너리를 넣으면 JSON 본문으로 보내요"),
      ("HTTP/1.1 201 Created", "res.status_code", "숫자 201"), ("{\"id\":5, …}", "res.json()", "딕셔너리나 리스트")]
o.append(table(96, ed.top + ed.h + 30, 1728, cols, [[e(c) for c in r_] for r_ in TR], 27, 74, attrs=fade(5), mono_cols=(0, 1),
               colors={(0, 0): REQ, (0, 1): REQ, (1, 0): RESP, (1, 1): RESP, (2, 0): SRV, (2, 1): SRV}))
W("tc_map", o, "curl -i로 읽던 자리마다 짝이 있어요. 주소와 메서드는 client.post의 이름과 첫 번째 값이에요. -d로 보내던 본문은 json=에 딕셔너리로 넣어요. Content-Type 헤더도 TestClient가 붙여 줘서 -H를 안 적어요. 답의 첫 줄에 있던 201은 res.status_code에 숫자로, 본문은 res.json()에 파이썬 딕셔너리로 들어와요. 목록이면 리스트예요. 이제 눈으로 읽던 곳을 assert로 적으면 돼요. 지우는 요청은 client.delete, 바꾸는 요청은 client.put이에요." + REALC)

o = [sec("tc_404")] + head(P2, "오류가 와야 맞는 요청도 테스트로 적어요")
ed = Ed(96, 196, 1728, X.MISSING.strip("\n").split("\n"), "test_first.py", 34, 18, None, "", folder="shop-api", lang="PY")
o.append(ed.html())
o.append(ed.boxw(1, 2, "404", lt(RESP)))
o.append(ed.under(2, 3, '"999번 상품은 없어요"', lt(SRV)))
c, _ = run_of("missing", 0)
t = T(96, ed.top + ed.h + 30, 1728, last("missing", 0) + last("missing", 1), 28, "터미널 · shop-api", fade(3))
o.append(t.html())
o.append(tag(t.xs(3, t.lines[3][1]) + 40, t.y(3), "두 번째도 통과", lt(SRV), 3, 28))
o.append(caption(t.top + t.h + 40, "읽기만 하는 요청은 몇 번을 돌려도 같아요. 1파트에서 깨진 까닭은 표에 쓰는 요청이에요", 4, size=32))
W("tc_404", o, "없는 상품을 달라고 하면 404가 와야 맞아요. 그래서 404가 오면 통과하는 테스트를 적어요. 상태 코드만 보지 않고 detail 문장까지 적으면, 다른 까닭으로 온 404와도 구별돼요. 이 테스트는 두 번 돌려도 두 번 다 통과해요. 조회만 하고 표에 아무것도 쓰지 않으니까요. 문제는 POST처럼 표를 바꾸는 요청이에요. 3파트부터 그 문제를 풀어요. 파일 이름 뒤에 콜론 두 개와 함수 이름을 붙여 하나만 돌리는 방법은 19강에서 봤어요. 점 줄은 뺐어요." + REALT)

# =====================================================================================================================
# Part 3: a practice database, swapped in
# =====================================================================================================================
P3 = "3. 연습용 데이터베이스로 바꿔 끼우기"
o = [sec("mkdb")] + head(P3, "같은 컨테이너에 연습용 데이터베이스 shop_test를 만들어요")
rows = []
for k in range(3):
    cmd, out = run_of("mkdb", k)
    rows += [("cmd", cmd)] + [x for x in kinds("\n".join(out)) if x[1].strip()]
t = T(96, 196, 1200, rows, 25, "터미널 · shop-api", min_fs=22)
o.append(t.html())
o.append(t.under(1, 0, "CREATE DATABASE shop_test", lt(TDB)))
i = t.find("< shop.sql")
o.append(t.mark(2, i, "shop_test < shop.sql", TDB, 0, .55))
o.append(outline(None, 1350, 196, 474, 640, CONN, 4, 20))
o.append(p(f"position:absolute;left:1350px;top:222px;width:474px;text-align:center;font-family:{MONO};font-size:30px;font-weight:700;color:{CONN}", "my-pg"))
o.append(cyl(1420, 290, 334, 210, "shop_demo", DB, "수업용. 건드리지 않아요"))
o.append(cyl(1420, 560, 334, 210, "shop_test", TDB, "연습용. 표 모양이 같아요", rise(2)))
o.append(caption(t.top + t.h + 34, "같은 shop.sql을 넣어서 표 두 개와 상품 네 줄이 똑같아요", 3, size=32, w=1200))
W("mkdb", o, "진짜 상품을 지키려면 테스트가 쓸 데이터베이스를 따로 둬요. 컨테이너를 하나 더 띄우지 않고, my-pg 안에 shop_test라는 데이터베이스를 하나 더 만들어요. 8강에서 shop_demo를 만든 명령과 이름만 달라요. 여기에 같은 shop.sql을 넣으면 products와 orders 표, 상품 네 줄이 똑같이 생겨요. 이름 자리에 shop_demo를 적으면 수업용 상품과 주문이 처음 상태로 돌아가니, -d 뒤의 이름을 꼭 확인해요. NOTICE와 DROP TABLE 줄은 순서가 섞여 나오기도 해요. 데이터베이스는 한 번만 만들면 돼요." + PSQLN)

o = [sec("swap_pic")] + head(P3, "API가 부르는 get_conn을 테스트할 때만 바꿔 끼워요")
o.append(nbox(96, 300, 420, 150, "read_products", SRV, "conn=Depends(get_conn)", None, fs=34))
bx, bw = 700, 520
o.append(f'<div id="book" style="position:absolute;left:{bx}px;top:236px;width:{bw}px;height:278px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {OR};overflow:hidden">'
         + p(f"height:70px;line-height:70px;text-align:center;font-family:{MONO};font-size:27px;font-weight:700;color:#FFFFFF;background:{OR}", "app.dependency_overrides")
         + f'<div style="height:200px;display:flex;flex-direction:row;align-items:center">'
         + p(f"flex:1;text-align:center;font-family:{MONO};font-size:27px;font-weight:700;color:{DB}", "get_conn")
         + p(f"font-size:34px;font-weight:900;color:{OR}", "→")
         + p(f"flex:1.3;text-align:center;font-family:{MONO};font-size:27px;font-weight:700;color:{TDB}", "get_test_conn", rise(2)) + '</div></div>')
o.append(arrow(526, 375, 690, 375, CONN, 1, 6, 20))
o.append(nbox(1400, 236, 424, 100, "get_test_conn", TDB, None, 2, fs=30))
o.append(cyl(1470, 410, 284, 180, "shop_test", TDB, None, fade(3)))
o.append(arrow(1230, 375, 1392, 300, TDB, 2, 6, 20))
o.append(arrow(1612, 344, 1612, 402, TDB, 3, 6, 18))
o.append(f'<div{fade(4)} style="opacity:.55">' + nbox(700, 660, 520, 100, "get_conn", DB, None, None, fs=30) + cyl(1470, 630, 284, 160, "shop_demo", DB) + arrow(1230, 710, 1460, 710, DB, None, 5, 18, dash=True)
         + arrow(960, 524, 960, 650, DB, None, 5, 18, dash=True) + '</div>')
o.append(tag(990, 588, "딕셔너리가 비어 있을 때 가는 길", GRAY, 4, 26, lead=False))
o.append(caption(850, "FastAPI는 Depends에 적힌 함수를 부르기 전에 이 딕셔너리부터 봐요. 짝이 있으면 그 함수를 대신 불러요", 5, size=31))
o.append(why("DSN을 고치면 서버까지 연습용을 봐요. 딕셔너리에 한 줄 적으면 테스트만 바뀌어요.", 6))
W("swap_pic", o, "shop_test를 만들었으니 API가 그쪽에 연결하게 해야 해요. 그런데 API는 get_conn을 Depends로 부르고, get_conn에는 .env의 shop_demo가 들어 있어요. .env를 고치면 테스트할 때마다 고쳤다 되돌려야 하고, 잊으면 진짜 서버가 연습용을 봐요. FastAPI에는 이럴 때 쓰는 딕셔너리가 있어요. app.dependency_overrides예요. 키에는 원래 함수, 값에는 대신 부를 함수를 넣어요. FastAPI는 Depends에 적힌 함수를 부르기 전에 이 딕셔너리를 먼저 보고, 짝이 있으면 그 함수를 대신 불러요. 딕셔너리가 비어 있으면 평소처럼 get_conn을 불러요. 우리 API 파일은 한 글자도 안 고쳐요. 이 장은 설명용 그림이에요.")

o = [sec("swap_code")] + head(P3, "get_test_conn을 만들고, get_conn 자리에 넣어요")
ed = SRC(96, 196, 1728, X.SWAP, "test_first.py", 1, 19, fs=23)
o.append(ed.html())
o.append(ed.tint(1, 8, 1, TDB, .35))
o.append(tag(ed.end(8) + 30, ed.cy(8), "이름만 shop_test로", lt(TDB), 1, 26))
o.append(ed.tint(2, 12, 3, TDB, .35))
o.append(tag(ed.end(13) + 30, ed.cy(13), "8강 get_conn과 같은 모양", lt(TDB), 2, 26))
o.append(ed.boxw(3, 17, "app.dependency_overrides[get_conn] = get_test_conn", lt(OR)))
o.append(tag(ed.end(17) + 34, ed.cy(17), "괄호 없이 함수 이름만", lt(OR), 3, 26))
o.append(why("괄호를 붙이면 그 자리에서 함수가 불려요. 부르는 일은 요청이 올 때 FastAPI가 해요.", 4))
W("swap_code", o, "test_first.py 앞부분을 이렇게 바꿔요. 9번 줄은 .env에서 읽은 DSN에서 데이터베이스 이름만 shop_test로 바꾼 글자예요. 비밀번호를 테스트 파일에 다시 적지 않아도 돼요. .env의 dbname이 shop_demo가 아니면 바뀌는 글자가 없어서 그대로 진짜 데이터베이스를 봐요. 11강에서 적은 .env를 한 번 확인해요. get_test_conn은 8강의 get_conn과 같은 모양이고 DSN만 달라요. 마지막 줄이 바꿔 끼우는 줄이에요. 키도 값도 괄호 없이 이름만 적어요. 아래 테스트 두 개는 1파트 그대로예요.")

o = [sec("still")] + head(P3, "진짜 상품은 지켰는데, 두 번째는 여전히 실패해요")
t1 = T(96, 196, 1728, last("swap", 0) + py("swap", 1, ["E       Assertion", "FAILED", "1 failed"], gap=None), 27, "터미널 · shop-api")
o.append(t1.html())
o.append(tag(t1.xs(1, t1.lines[1][1]) + 40, t1.y(1), "첫 번째", lt(SRV), None, 27))
o.append(t1.box(1, t1.find("E       Assertion"), "5 == 4", RED, pad=6))
c1, o1 = run_of("swap", 2)
c2, o2 = run_of("swap", 3)
yy = t1.top + t1.h + 28
ta = T(96, yy, 850, [("cmd", c1)] + [("out", l) for l in o1], 24, "shop_demo", fade(2), min_fs=20)
tb_ = T(974, yy, 850, [("cmd", c2)] + [("out", l) for l in o2], 24, "shop_test", fade(3), min_fs=20)
o += [ta.html(), tb_.html()]
ia = max(k for k, (_, l) in enumerate(ta.lines) if l.strip() == "4")
ib = max(k for k, (_, l) in enumerate(tb_.lines) if l.strip() == "6")
o.append(ta.box(2, ia, "4", SRV, pad=8)); o.append(tag(ta.xs(ia, ta.lines[ia][1]) + 34, ta.y(ia), "그대로예요", lt(SRV), 2, 26))
o.append(tb_.box(3, ib, "6", RED, pad=8)); o.append(tag(tb_.xs(ib, tb_.lines[ib][1]) + 34, tb_.y(ib), "지우개 두 줄이 쌓였어요", lt(RED), 3, 26))
o.append(caption(ta.top + ta.h + 34, "장소만 옮겼어요. 테스트가 넣은 줄을 치우는 일이 남았어요", 4, size=34))
W("still", o, "두 번 돌려 봐요. 첫 번째는 통과, 두 번째는 아까와 똑같이 5 == 4로 실패해요. 그래도 나아진 점이 있어요. shop_demo는 네 줄 그대로예요. 대신 shop_test에 지우개 두 줄이 쌓여 여섯 줄이 됐어요. 데이터베이스를 따로 두는 것만으로는 부족하고, 테스트가 끝나면 넣은 줄을 치워야 해요. DELETE로 지우는 방법도 있지만, 테스트마다 무엇을 넣었는지 기억해서 지워야 해요. SQL 8강에서 배운 더 쉬운 방법이 있어요. 점 줄과 실패 화면 일부는 뺐어요." + REALT + PSQLN)

# =====================================================================================================================
# Part 4: ROLLBACK
# =====================================================================================================================
P4 = "4. 끝나면 ROLLBACK"


def lane(x, w, text, c, solid=True, attrs="", h=112, mono=False):
    look = f"background:{c};color:#FFFFFF" if solid else f"background:#FFFFFF;border:4px solid {c};color:{c}"
    return p(f"position:absolute;left:{x}px;top:0;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;{look};text-align:center;"
             f"font-family:{MONO if mono else SANS};font-size:28px;line-height:{h if solid else h - 8}px;font-weight:700;white-space:nowrap", e(text), attrs)


o = [sec("commit_when")] + head(P4, "요청이 끝날 때 COMMIT하면, 테스트가 되돌릴 틈이 없어요")
o.append(p(f"position:absolute;left:96px;top:206px;font-size:30px;font-weight:900;color:{RED}", "지금: 요청이 연결을 열고 닫아요"))
o.append(f'<div style="position:absolute;left:96px;top:262px;width:1728px;height:112px">'
         + lane(0, 250, "POST 보내기", REQ, True, rise(1)) + lane(280, 250, "연결 열기", CONN, False, rise(1)) + lane(560, 300, "INSERT", TDB, True, rise(1), mono=True)
         + lane(890, 380, "COMMIT · 닫기", RED, True, rise(2)) + lane(1300, 428, "assert", CLI, True, rise(3), mono=True) + '</div>')
o.append(tag(990, 416, "여기서 표에 남아요. 테스트는 이 연결을 만진 적이 없어요", RED, 2, 28, lead=False))
o.append(p(f"position:absolute;left:96px;top:530px;font-size:30px;font-weight:900;color:{SRV}", "바라는 모습: 테스트가 연결을 열고, 끝까지 들고 있어요", rise(4)))
o.append(f'<div style="position:absolute;left:96px;top:586px;width:1728px;height:112px">'
         + lane(0, 250, "연결 열기", CONN, False, rise(4)) + lane(280, 250, "POST 보내기", REQ, True, rise(4)) + lane(560, 300, "INSERT", TDB, True, rise(4), mono=True)
         + lane(890, 380, "assert", CLI, True, rise(4), mono=True) + lane(1300, 428, "ROLLBACK · 닫기", SRV, True, rise(5)) + '</div>')
o.append(tag(1396, 740, "넣은 줄이 모두 없던 일이 돼요", SRV, 5, 28, lead=False))
o.append(caption(850, "SQL 8강의 ROLLBACK 그대로예요. COMMIT하기 전이면 그동안 보낸 SQL을 한꺼번에 되돌려요", 6, size=32))
W("commit_when", o, "ROLLBACK은 COMMIT하기 전에만 쓸 수 있어요. 그런데 지금은 요청이 끝나는 순간 COMMIT하고 연결을 닫아요. 3파트의 get_test_conn도 with 블록이 끝나며 COMMIT했어요. assert를 할 때는 이미 표에 남은 뒤예요. 순서를 바꾸려면 연결을 여는 쪽이 달라져야 해요. 요청이 아니라 테스트가 연결을 열고, 요청에는 그 연결을 빌려주기만 해요. 요청이 끝나도 아무도 COMMIT하지 않으니, 확인을 다 한 다음 테스트가 ROLLBACK하면 돼요. SQL 8강에서 BEGIN 다음에 ROLLBACK을 쳐 본 것과 같은 일이에요. 이 장은 설명용 그림이에요.")

ROLLS = X.ROLL.rstrip("\n").split("\n")
r0 = next(k for k, l in enumerate(ROLLS) if l.startswith("def test_create_product")) + 1
o = [sec("rb_code")] + head(P4, "테스트가 연 연결을 빌려주고, 확인이 끝나면 되돌려요")
ed = SRC(96, 196, 1240, X.ROLL, "test_first.py", r0, None, fs=25)
o.append(ed.html())
ln_ = lambda needle: ed.find(needle)
o.append(ed.tint(1, ln_("with psycopg"), 1, TDB, .38))
o.append(ed.boxw(2, ln_("return conn"), "return conn", lt(TDB)))
o.append(ed.tint(3, ln_("res = client.post"), 3, CLI, .28))
o.append(ed.boxw(4, ln_("conn.rollback()"), "conn.rollback()", lt(SRV)))
o.append(ed.boxw(5, ln_("dependency_overrides.clear"), "app.dependency_overrides.clear()", lt(OR)))
for n, (k, txt, c) in enumerate([("with psycopg", "테스트가 연결을 열어요", TDB), ("return conn", "연 채로 있는 연결을 건네요", TDB), ("res = client.post", "보내고 확인해요", CLI), ("conn.rollback()", "없던 일로 되돌려요", SRV), ("dependency_overrides.clear", "바꿔 끼운 것도 빼요", OR)]):
    o.append(tag(1366, ed.cy(ln_(k)), txt, c, n + 1, 28))
rows = last("roll", 0) + last("roll", 1) + last("roll", 2)
t = T(96, ed.top + ed.h + 24, 1240, rows, 21, "터미널 · shop-api · 세 번 이어서", fade(6))
o.append(t.html())
o.append(tag(1366, t.y(5), "세 번째도 통과해요", SRV, 6, 28))
W("rb_code", o, "test_create_product를 이렇게 다시 써요. 먼저 테스트가 with psycopg.connect로 shop_test에 연결해요. get_test_conn은 새로 열지 않고 테스트가 연 그 연결을 return해요. 8강에서는 return을 쓰면 닫힌 연결이 넘어갔는데, 여기서는 with 블록이 함수 밖 테스트에 있어서 연결이 열린 채예요. POST를 보낸 다음, 같은 연결로 목록을 받아 다섯 개인지도 확인해요. 확인이 끝나면 conn.rollback()으로 되돌리고, clear로 바꿔 끼운 것도 빼요. test_read_products도 같은 모양으로 바꾸고 세 번 이어 돌리면 세 번 다 통과예요. 점 줄은 뺐어요." + REALT)

o = [sec("rb_see")] + head(P4, "되돌리기 전까지, 넣은 줄은 이 연결에서만 보여요")
o.append(nbox(96, 236, 470, 130, "테스트의 연결", TDB, "INSERT 했고, COMMIT은 안 했어요", None, fs=32))
o.append(nbox(96, 640, 470, 130, "다른 연결", DB, "psql, 켜 둔 서버", None, fs=32))


def cups(x, y, n, extra, color, attrs=""):
    names = ["스프링노트", "볼펜", "필통", "가위"] + (["지우개"] if extra else [])
    cells = "".join(p(f"width:178px;height:84px;box-sizing:border-box;border-radius:12px;border:3px {'dashed' if nm == '지우개' else 'solid'} {TDB if nm == '지우개' else LINE};background:#FFFFFF;text-align:center;line-height:78px;font-size:27px;font-weight:700;color:{TDB if nm == '지우개' else INK}", nm, ' id="eraser"' if nm == "지우개" else "") for nm in names)
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;display:flex;flex-direction:row;gap:16px">{cells}</div>'


o.append(cups(840, 258, 5, True, TDB, fade(1)))
o.append(cups(840, 662, 4, False, DB, fade(2)))
o.append(arrow(576, 300, 830, 300, TDB, 1, 6, 20)); o.append(label(700, 262, "GET /products", TDB, 1, 26))
o.append(arrow(576, 704, 830, 704, DB, 2, 6, 20)); o.append(label(700, 666, "SELECT", DB, 2, 26))
o.append(tag(840, 392, "5개. 아직 확정 전인 지우개도 보여요", TDB, 1, 30, lead=False))
o.append(tag(840, 796, "4개. 확정되지 않은 줄은 안 보여요", DB, 2, 30, lead=False))
o.append(p(f"position:absolute;left:840px;top:480px;width:984px;height:76px;box-sizing:border-box;border-radius:14px;background:{SRV};color:#FFFFFF;font-family:{MONO};font-size:30px;font-weight:700;line-height:76px;text-align:center", "conn.rollback() → 지우개가 사라져요", rise(3)))
c_, o_ = run_of("roll", 3)
o.append(caption(880, "그래서 넣고, 받아 보고, 되돌리는 일을 한 테스트에 다 적을 수 있어요", 4, size=34))
W("rb_see", o, "COMMIT하지 않은 줄은 그 줄을 넣은 연결에서만 보여요. SQL 8강에서 터미널 두 개로 확인했던 일이에요. 테스트는 POST와 GET을 같은 연결로 보내니, 방금 넣은 지우개까지 다섯 개를 받아요. 앞 장의 assert에서 5와 견준 까닭이에요. 같은 순간에 psql로 shop_test를 보면 네 개예요. 테스트가 끝나며 rollback하면 지우개는 사라지고, 다음 테스트는 다시 상품 네 개에서 시작해요. 세 번 돌린 뒤 psql로 세어 봐도 네 줄이에요. 이 장은 설명용 그림이에요.")
