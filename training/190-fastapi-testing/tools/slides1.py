# Slides of FastAPI 12강, cover to part 4. Run through gen.py, which defines the helpers.
UT = "uv run pytest -q"

# =====================================================================================================================
# cover
# =====================================================================================================================
o = [f'<section id="cover" data-transition="fade" style="background:{INK};color:#F6F5F1;font-family:{SANS};font-variant-ligatures:none;padding:128px;display:flex;flex-direction:column;justify-content:center;gap:40px">',
     '<p style="font-size:28px;font-weight:700;color:#9FB6D0;letter-spacing:2px">풀스택 AI/AX 엔지니어 · FastAPI 12강</p>',
     f'<h1 id="cov-h1"{SLAM(1)} style="font-size:104px;font-weight:900;line-height:1.14;color:#F6F5F1">API 테스트</h1>',
     '<p style="font-size:38px;line-height:1.45;color:#BFC6D4">매번 다시 보내던 curl을<br>명령 한 줄로 바꿔요</p>']
o.append(nbox(1240, 170, 480, 130, "uv run pytest", "#8FB3FF", "테스트 14개", 2, fill="#252C3A", subc="#C9D2E3"))
o.append(nbox(1240, 450, 480, 130, "쇼핑몰 API", "#5BC48A", "app", 2, fill="#252C3A", subc="#C9D2E3"))
o.append(cyl(1240, 730, 210, 190, "shop_test", "#C4B2FF", "테스트용", rise(3), fill="#252C3A", subc="#C9D2E3"))
o.append(cyl(1510, 730, 210, 190, "shop_demo", "#E0A872", "그대로", rise(3), fill="#252C3A", subc="#C9D2E3"))
o.append(arrow(1480, 310, 1480, 440, "#E79A2C", 3, 5, 20))
o.append(arrow(1345, 590, 1345, 720, "#C4B2FF", 4, 5, 20))
W("cover", o, "코드를 고칠 때마다 curl로 확인하던 일을 uv run pytest 한 번으로 바꿔요. 11강에서 파일을 나눈 shop-api에 테스트 파일만 추가하고 API 코드는 고치지 않아요. pytest의 assert와 실패 화면 읽는 법은 파이썬 프로그래밍 19강에서 배웠어요. 오늘은 pytest로 API에 요청을 보내고, 테스트가 shop_demo의 상품과 주문을 바꾸지 않게 만들어요. 마지막에 완성하는 테스트 14개는 1초 안에 끝나요.")
ORDER.append("toc")

# =====================================================================================================================
# Part 1: the test that fails the second time
# =====================================================================================================================
P1 = "1. 두 번째 실행부터 실패하는 테스트"

o = [sec("curls")] + head(P1, "코드를 고칠 때마다 같은 curl을 보내고 눈으로 확인했어요")
rows, marks = [], []
for k, (needle, c, say) in enumerate([("soldOut", SRV, "4개인가요?"), ("404", RESP, "404인가요?"), ("201", RESP, "201인가요?"), ("400", RESP, "400인가요? 문장은 맞나요?")]):
    r = SC["curls"][k]
    body = no_headers(kinds(clean(r["out"]).rstrip("\n")))
    body = [b for b in body if b[1].strip()]
    rows.append(("cmd", r["cmd"]))
    marks.append((len(rows), say, c))
    rows += body
t = T(96, 196, 1728, rows, 26, min_fs=24)
o.append(t.html())
o.append(tag(t.xs(t.find("HTTP/1.1 404"), "HTTP/1.1 404 Not Found") + 30, t.y(t.find("HTTP/1.1 404")), "404인가요? 안내 문장도 맞나요?", lt(OR), 2, 26))
o.append(tag(t.xs(t.find("HTTP/1.1 201"), "HTTP/1.1 201 Created") + 30, t.y(t.find("HTTP/1.1 201")), "201인가요? 번호도 왔나요?", lt(OR), 3, 26))
o.append(tag(t.xs(t.find("HTTP/1.1 400"), "HTTP/1.1 400 Bad Request") + 30, t.y(t.find("HTTP/1.1 400")), "400인가요? 품절이라고 나오나요?", lt(OR), 4, 26))
i0 = max(k for k, (_, x) in enumerate(t.lines) if k < t.find("curl -i localhost:8000/products/999"))
o.append(tag(t.xs(i0, t.lines[i0][1]) + 30, t.y(i0), "상품 네 개가 다 있나요?", lt(OR), 1, 26))
o.append(caption(t.top + t.h + 40, "한 줄만 고쳐도 네 번 보내고 네 번 읽어야 해요. 빠뜨린 요청이 고장 나면 알 수 없어요", 5, size=34))
W("curls", o, "11강에서 파일을 나눌 때도 응답이 그대로인지 보려고 같은 curl을 반복해서 보냈어요. 상품 목록에 네 개가 모두 있는지, 없는 상품은 404인지, 등록하면 201인지, 품절인 볼펜을 주문하면 400인지 하나씩 확인했어요. 코드를 한 줄만 고쳐도 네 가지를 모두 다시 봐야 해요. 급할 때 한두 개를 건너뛰었는데 바로 그 요청이 고장 나 있으면 배포한 뒤에야 알게 돼요. 파이썬 프로그래밍 19강에서 함수의 결과를 assert로 확인했던 것처럼, 이제 API의 응답도 assert로 확인해요." + REALC)

o = [sec("first")] + head(P1, "TestClient로 요청을 보내는 테스트 두 개")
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
o.append(caption(ed.top + ed.h + 34, "서버를 켜지 않고도 요청을 보내 응답을 받았어요. 테스트 두 개가 모두 통과해요", 5, size=34))
W("first", o, "먼저 uv add --dev pytest로 pytest를 설치해요. 파이썬 프로그래밍 19강에서 쓴 명령과 같아요. test_first.py에서 처음 보는 이름은 TestClient예요. main.py의 app을 넘기면 요청을 보내는 client가 만들어지고, client.get은 GET을, client.post는 POST를 보내요. 첫 번째 테스트는 상품이 네 개인지, 두 번째는 지우개를 등록했을 때 201이 오는지 확인해요. uv run pytest -q를 실행하면 둘 다 통과해요. 서버 없이 응답을 받는 과정은 2파트에서 설명해요. 통과를 나타내는 점 줄은 이 덱의 화면에서 모두 뺐어요." + REALT)

o = [sec("second")] + head(P1, "코드를 그대로 두고 다시 실행했더니 실패해요")
t = T(96, 196, 1728, py("first", 2, ["def test_read_products", "res = client", ">  ", "E       Assertion", "FAILED", "1 failed"]), 30, "터미널 · shop-api")
o.append(t.html())
i = t.find("E       Assertion")
o.append(t.box(1, i, "5 == 4", RED, pad=6))
o.append(tag(t.xs(i, t.lines[i][1]) + 40, t.y(i), "상품이 다섯 개예요", lt(RED), 1, 30))
o.append(t.box(2, t.find("1 failed"), "1 failed", RED))
o.append(caption(t.top + t.h + 40, "코드도 테스트도 고치지 않았는데, 첫 번째 실행 뒤에 상품이 하나 늘었어요", 3, size=36))
W("second", o, "같은 명령을 한 번 더 실행하면 1 failed가 나와요. 실패 화면에서는 E로 시작하는 줄을 먼저 봐요. API가 보낸 상품은 5개인데 테스트에는 4개라고 적었다는 뜻이에요. API 코드도 테스트도 고치지 않았으니 원인은 다른 곳에 있어요. 다음 장으로 넘어가기 전에 무엇이 달라졌을지 수강생에게 물어봐요. 실패 화면 가운데의 긴 줄은 뺐어요.")

o = [sec("left")] + head(P1, "테스트가 등록한 지우개가 shop_demo에 남았어요")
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
o.append(cyl(bx, 560, 574, 190, "shop_demo", DB, "서버가 쓰는 상품과 주문", fade(2)))
o.append(arrow(bx + 287, 300, bx + 287, 364, REQ, 2, 5, 18))
o.append(arrow(bx + 287, 476, bx + 287, 552, DB, 3, 5, 18))
o.append(tag(bx + 310, 514, "INSERT 뒤 COMMIT", DB, 3, 26, lead=False))
o.append(caption(860, "실행할 때마다 지우개가 하나씩 늘어요. 운영 중인 쇼핑몰이었다면 고객의 상품 목록에도 나와요", 4, size=32))
W("left", o, "psql로 products를 조회하면 지우개가 두 행 있어요. 5번은 첫 번째 실행에서, 6번은 두 번째 실행에서 저장됐어요. 8강에서 만든 get_conn은 요청이 끝나면 COMMIT해요. 테스트가 보낸 요청도 똑같이 처리되기 때문에 서버가 쓰는 shop_demo에 지우개가 저장됐어요. 첫 번째 실행에서는 목록 테스트가 먼저 끝난 뒤 지우개가 등록돼서 4개로 통과했고, 두 번째 실행은 5개에서 시작해 실패했어요. 테스트가 shop_demo를 바꾸지 않고, 몇 번을 실행해도 같은 결과가 나오게 고쳐야 해요." + PSQLN)

# =====================================================================================================================
# Part 2: TestClient
# =====================================================================================================================
P2 = "2. TestClient로 요청 보내기"
o = [sec("tc_big")] + head(P2, "TestClient는 서버를 거치지 않고 app에 바로 요청을 보내요")
ax, aw = 900, 300
o.append(nbox(96, 250, 260, 150, "curl", CLI, "터미널", None, fs=36))
o.append(nbox(480, 250, 300, 150, "localhost:8000", GRAY, "실행 중인 서버", None, fs=28))
o.append(nbox(96, 560, 260, 150, "TestClient", CLI, "pytest 안", 2, fs=34))
o.append(nbox(ax, 230, aw, 500, "app", SRV, "main.py", None, fs=44))
o.append(nbox(1310, 405, 200, 150, "get_conn", CONN, "연결", None, fs=28))
o.append(cyl(1620, 385, 204, 190, "shop_demo", DB, "상품과 주문"))
o.append(arrow(366, 325, 470, 325, REQ, 1, 6, 20))
o.append(arrow(790, 325, 890, 325, REQ, 1, 6, 20))
o.append(arrow(366, 635, 890, 635, REQ, 2, 6, 20))
o.append(label(628, 590, 'get("/products")', REQ, 2, 28))
o.append(arrow(1210, 480, 1300, 480, CONN, 3, 6, 18))
o.append(arrow(1520, 480, 1610, 480, DB, 3, 6, 18))
o.append(caption(800, "서버만 건너뛰어요. 경로 함수, 422 검사, get_conn, SQL은 curl로 보냈을 때와 똑같이 실행돼요", 4, size=34))
o.append(why("서버를 켜고 끌 필요가 없고, 응답을 파이썬 값으로 받아 assert로 바로 확인해요.", 5))
W("tc_big", o, "curl은 8000번 포트에서 기다리는 서버에 요청을 보내고, 서버가 그 요청을 app에 전달해요. TestClient는 서버 없이 app에 바로 요청을 보내는 클라이언트예요. 그래서 uv run fastapi dev를 실행하지 않아도 되고, 다른 프로그램이 8000번을 쓰고 있어도 상관없어요. app 안에서 하는 일은 같아요. 주소에 맞는 경로 함수를 찾고, 값이 잘못됐으면 422를 보내고, get_conn으로 연결을 열어 SQL을 실행해요. 1파트에서 지우개가 shop_demo에 저장된 것도 이 때문이에요. TestClient에 필요한 패키지는 fastapi[standard]에 들어 있어서 따로 설치하지 않아요. 이 장은 설명용 그림이에요.")

o = [sec("tc_map")] + head(P2, "curl 화면에서 읽던 값을 파이썬 코드로 꺼내기")
r = SC["curls"][2]
t = T(96, 196, 1728, [("cmd", r["cmd"])] + [x for x in no_headers(kinds(clean(r["out"]).rstrip("\n"))) if x[1].strip()], 27)
o.append(t.html())
code = ['res = client.post("/products", json={"name": "지우개", "price": 5200})', "assert res.status_code == 201", 'assert res.json()["name"] == "지우개"']
ed = Ed(96, t.top + t.h + 30, 1728, code, "테스트 코드", 32, 1, None, "", folder="shop-api", lang="PY")
o.append(ed.html())
o.append(t.mark(1, 0, "-X POST localhost:8000/products", REQ, 0, .40)); o.append(ed.under(1, 0, 'client.post("/products"', lt(REQ)))
o.append(t.mark(2, 0, '\'{"name": "지우개", "price": 5200}\'', BODY, 0, .45)); o.append(ed.under(2, 0, 'json={"name": "지우개", "price": 5200}', lt(BODY)))
o.append(t.mark(3, 1, "201", RESP, 0, .60)); o.append(ed.under(3, 1, "res.status_code", lt(RESP)))
i = t.find('{"id"')
o.append(t.mark(4, i, t.lines[i][1], SRV, 0, .40)); o.append(ed.under(4, 2, "res.json()", lt(SRV)))
cols = [("curl", 560), ("TestClient", 560), ("주고받는 값", 608)]
TR = [("-X POST … -d '…'", "client.post(주소, json=…)", "딕셔너리를 넣으면 JSON 본문으로 보내요"),
      ("HTTP/1.1 201 Created", "res.status_code", "숫자 201"), ("{\"id\":5, …}", "res.json()", "딕셔너리나 리스트")]
o.append(table(96, ed.top + ed.h + 30, 1728, cols, [[e(c) for c in r_] for r_ in TR], 27, 74, attrs=fade(5), mono_cols=(0, 1),
               colors={(0, 0): REQ, (0, 1): REQ, (1, 0): RESP, (1, 1): RESP, (2, 0): SRV, (2, 1): SRV}))
W("tc_map", o, "curl 명령과 응답에서 보던 값을 테스트 코드에서는 어디에 적는지 짝지어 봐요. 메서드는 client.post의 이름에, 주소는 첫 번째 인자에 적어요. -d로 보내던 본문은 json=에 딕셔너리로 적어요. Content-Type 헤더는 TestClient가 추가하므로 -H에 해당하는 코드는 없어요. 응답 첫 줄의 201은 res.status_code에 숫자로 들어 있고, 본문은 res.json()으로 꺼내요. 상품 하나면 딕셔너리, 목록이면 리스트예요. 삭제 요청은 client.delete, 수정 요청은 client.put으로 보내요. 응답 헤더 다섯 줄은 줄였어요.")

o = [sec("tc_404")] + head(P2, "오류 응답이 와야 통과하는 테스트")
ed = Ed(96, 196, 1728, X.MISSING.strip("\n").split("\n"), "test_first.py", 34, 18, None, "", folder="shop-api", lang="PY")
o.append(ed.html())
o.append(ed.boxw(1, 2, "404", lt(RESP)))
o.append(ed.under(2, 3, '"999번 상품은 없어요"', lt(SRV)))
c, _ = run_of("missing", 0)
t = T(96, ed.top + ed.h + 30, 1728, last("missing", 0) + last("missing", 1), 28, "터미널 · shop-api", fade(3))
o.append(t.html())
o.append(tag(t.xs(3, t.lines[3][1]) + 40, t.y(3), "두 번째도 통과", lt(SRV), 3, 28))
o.append(caption(t.top + t.h + 40, "조회만 하는 테스트는 여러 번 실행해도 결과가 같아요. 1파트에서는 등록 요청 때문에 실패했어요", 4, size=32))
W("tc_404", o, "없는 상품을 조회하면 404가 와야 하니, 404가 왔을 때 통과하는 테스트를 적어요. detail 문장까지 확인하면 주소를 잘못 적어서 나온 404와 구별돼요. 이 테스트는 두 번 실행해도 모두 통과해요. 조회만 하고 데이터를 저장하지 않기 때문이에요. POST처럼 데이터를 바꾸는 요청이 문제이고, 3파트부터 이 문제를 고쳐요. 파일 이름 뒤에 콜론 두 개와 함수 이름을 붙이면 그 테스트만 실행해요. 파이썬 프로그래밍 19강에서 배운 방법이에요.")

# =====================================================================================================================
# Part 3: a practice database, swapped in
# =====================================================================================================================
P3 = "3. 테스트용 데이터베이스에 연결하기"
o = [sec("mkdb")] + head(P3, "같은 컨테이너에 테스트용 데이터베이스 shop_test 만들기")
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
o.append(cyl(1420, 290, 334, 210, "shop_demo", DB, "서버가 써요"))
o.append(cyl(1420, 560, 334, 210, "shop_test", TDB, "테스트할 때만 써요", rise(2)))
o.append(caption(t.top + t.h + 34, "같은 shop.sql을 실행해서 테이블 두 개와 상품 네 개가 똑같아요", 3, size=32, w=1200))
W("mkdb", o, "shop_demo를 지키려면 테스트가 쓸 데이터베이스를 따로 만들어야 해요. 컨테이너를 하나 더 만들 필요는 없어요. my-pg 안에 shop_test라는 데이터베이스를 추가하면 돼요. 8강에서 shop_demo를 만든 명령과 이름만 달라요. 여기에 같은 shop.sql을 실행하면 products와 orders 테이블, 상품 네 개가 똑같이 만들어져요. -d 뒤에 shop_demo를 적으면 지금까지 저장한 상품과 주문이 처음 상태로 돌아가니, 실행하기 전에 이름을 확인해요. NOTICE와 DROP TABLE 줄은 순서가 섞여 나오기도 해요. 데이터베이스는 한 번만 만들면 돼요.")

o = [sec("swap_pic")] + head(P3, "테스트할 때만 get_conn을 다른 함수로 교체해요")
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
o.append(tag(990, 588, "딕셔너리가 비어 있으면 원래 함수를 호출해요", GRAY, 4, 26, lead=False))
o.append(caption(850, "FastAPI는 Depends에 적힌 함수를 호출하기 전에 이 딕셔너리를 확인하고, 교체할 함수가 있으면 그것을 호출해요", 5, size=31))
o.append(why(".env의 DSN을 고치면 서버도 shop_test에 연결돼요. 딕셔너리에 적으면 테스트할 때만 바뀌어요.", 6))
W("swap_pic", o, "shop_test를 만들었어도 API는 아직 shop_demo에 연결해요. Depends가 호출하는 get_conn이 .env에 적힌 shop_demo를 쓰기 때문이에요. 테스트할 때마다 .env를 고치고 되돌리면, 한 번만 잊어도 서버가 shop_test에 연결돼요. FastAPI에는 이럴 때 쓰는 app.dependency_overrides 딕셔너리가 있어요. 키에는 원래 함수를, 값에는 대신 호출할 함수를 적어요. FastAPI는 Depends에 적힌 함수를 호출하기 전에 이 딕셔너리를 확인해요. 같은 함수가 키로 있으면 값에 적은 함수를 호출하고, 없으면 평소처럼 get_conn을 호출해요. API 파일은 고치지 않아요. 이 장은 설명용 그림이에요.")

o = [sec("swap_code")] + head(P3, "get_test_conn을 만들어 get_conn 대신 쓰기")
ed = SRC(96, 196, 1728, X.SWAP, "test_first.py", 1, 19, fs=23)
o.append(ed.html())
o.append(ed.tint(1, 8, 1, TDB, .35))
o.append(tag(ed.end(8) + 30, ed.cy(8), "이름만 shop_test로", lt(TDB), 1, 26))
o.append(ed.tint(2, 12, 3, TDB, .35))
o.append(tag(ed.end(13) + 30, ed.cy(13), "8강 get_conn과 같은 구조", lt(TDB), 2, 26))
o.append(ed.boxw(3, 17, "app.dependency_overrides[get_conn] = get_test_conn", lt(OR)))
o.append(tag(ed.end(17) + 34, ed.cy(17), "괄호 없이 함수 이름만", lt(OR), 3, 26))
o.append(why("괄호를 붙이면 그 줄에서 함수가 호출돼요. 호출은 요청이 올 때 FastAPI가 해요.", 4))
W("swap_code", o, "test_first.py의 앞부분을 이렇게 바꿔요. 9번 줄은 .env에서 읽은 DSN에서 데이터베이스 이름만 shop_test로 바꾼 문자열이에요. 비밀번호를 테스트 파일에 다시 적지 않아도 돼요. .env에 dbname=shop_demo가 없으면 바뀌는 글자가 없어서 .env에 적힌 데이터베이스에 그대로 연결돼요. 11강에서 만든 .env를 먼저 확인해요. get_test_conn은 DSN만 다르고 8강의 get_conn과 구조가 같아요. 마지막 줄에서 get_conn을 get_test_conn으로 교체해요. 함수를 호출하는 것이 아니므로 키와 값 모두 괄호 없이 이름만 적어요. 아래의 테스트 두 개는 1파트에서 쓴 코드 그대로예요.")

o = [sec("still")] + head(P3, "shop_demo는 그대로인데 두 번째 실행은 또 실패해요")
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
o.append(ta.box(2, ia, "4", SRV, pad=8)); o.append(tag(ta.xs(ia, ta.lines[ia][1]) + 34, ta.y(ia), "바뀌지 않았어요", lt(SRV), 2, 26))
o.append(tb_.box(3, ib, "6", RED, pad=8)); o.append(tag(tb_.xs(ib, tb_.lines[ib][1]) + 34, tb_.y(ib), "지우개 두 개가 남았어요", lt(RED), 3, 26))
o.append(caption(ta.top + ta.h + 34, "지우개가 저장되는 곳만 shop_test로 바뀌었어요. 테스트가 끝난 뒤 되돌리는 코드가 필요해요", 4, size=34))
W("still", o, "두 번 실행하면 첫 번째는 통과하고, 두 번째는 1파트와 똑같이 5 == 4로 실패해요. 달라진 것은 지우개가 저장된 곳이에요. shop_demo의 상품은 네 개 그대로이고, shop_test에는 지우개 두 개가 남아 여섯 개가 됐어요. 데이터베이스를 따로 두는 것만으로는 부족하고, 테스트가 끝날 때 저장한 데이터를 없애야 해요. DELETE로 지우려면 테스트마다 무엇을 저장했는지 일일이 적어야 해요. 그래서 SQL 8강에서 배운 ROLLBACK을 써요. 실패 화면은 필요한 줄만 옮겼어요.")

# =====================================================================================================================
# Part 4: ROLLBACK
# =====================================================================================================================
P4 = "4. 테스트가 끝나면 ROLLBACK하기"


def lane(x, w, text, c, solid=True, attrs="", h=112, mono=False):
    look = f"background:{c};color:#FFFFFF" if solid else f"background:#FFFFFF;border:4px solid {c};color:{c}"
    return p(f"position:absolute;left:{x}px;top:0;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;{look};text-align:center;"
             f"font-family:{MONO if mono else SANS};font-size:28px;line-height:{h if solid else h - 8}px;font-weight:700;white-space:nowrap", e(text), attrs)


o = [sec("commit_when")] + head(P4, "요청이 끝나며 COMMIT하면 테스트에서 되돌릴 수 없어요")
o.append(p(f"position:absolute;left:96px;top:206px;font-size:30px;font-weight:900;color:{RED}", "지금: 요청이 연결을 열고 닫아요"))
o.append(f'<div style="position:absolute;left:96px;top:262px;width:1728px;height:112px">'
         + lane(0, 250, "POST 보내기", REQ, True, rise(1)) + lane(280, 250, "연결 열기", CONN, False, rise(1)) + lane(560, 300, "INSERT", TDB, True, rise(1), mono=True)
         + lane(890, 380, "COMMIT · 닫기", RED, True, rise(2)) + lane(1300, 428, "assert", CLI, True, rise(3), mono=True) + '</div>')
o.append(tag(990, 416, "여기서 저장돼요. 테스트에서는 이 연결을 쓸 수 없어요", RED, 2, 28, lead=False))
o.append(p(f"position:absolute;left:96px;top:530px;font-size:30px;font-weight:900;color:{SRV}", "바꿀 순서: 테스트가 연결을 열고 끝까지 열어 둬요", rise(4)))
o.append(f'<div style="position:absolute;left:96px;top:586px;width:1728px;height:112px">'
         + lane(0, 250, "연결 열기", CONN, False, rise(4)) + lane(280, 250, "POST 보내기", REQ, True, rise(4)) + lane(560, 300, "INSERT", TDB, True, rise(4), mono=True)
         + lane(890, 380, "assert", CLI, True, rise(4), mono=True) + lane(1300, 428, "ROLLBACK · 닫기", SRV, True, rise(5)) + '</div>')
o.append(tag(1396, 740, "등록한 상품이 취소돼요", SRV, 5, 28, lead=False))
o.append(caption(850, "COMMIT하기 전에 ROLLBACK을 실행하면 그동안 보낸 SQL이 모두 취소돼요. SQL 8강에서 배운 방법이에요", 6, size=32))
W("commit_when", o, "ROLLBACK은 COMMIT하기 전에만 효과가 있어요. 그런데 지금은 요청이 끝날 때 COMMIT하고 연결을 닫아요. 3파트의 get_test_conn도 with 블록이 끝나면서 COMMIT했어요. assert를 실행할 때는 이미 저장된 뒤라 되돌릴 수 없어요. 그래서 연결을 여는 코드를 테스트로 옮겨요. 테스트가 연결을 열고 요청에서는 그 연결을 쓰기만 하면, 요청이 끝나도 COMMIT하지 않아요. 응답을 모두 확인한 다음 테스트에서 ROLLBACK하면 돼요. SQL 8강에서 BEGIN 다음에 ROLLBACK을 실행한 것과 같아요. 이 장은 설명용 그림이에요.")

ROLLS = X.ROLL.rstrip("\n").split("\n")
r0 = next(k for k, l in enumerate(ROLLS) if l.startswith("def test_create_product")) + 1
o = [sec("rb_code")] + head(P4, "테스트가 연결을 열어 넘기고, 확인한 뒤 ROLLBACK해요")
ed = SRC(96, 196, 1240, X.ROLL, "test_first.py", r0, None, fs=25)
o.append(ed.html())
ln_ = lambda needle: ed.find(needle)
o.append(ed.tint(1, ln_("with psycopg"), 1, TDB, .38))
o.append(ed.boxw(2, ln_("return conn"), "return conn", lt(TDB)))
o.append(ed.tint(3, ln_("res = client.post"), 3, CLI, .28))
o.append(ed.boxw(4, ln_("conn.rollback()"), "conn.rollback()", lt(SRV)))
o.append(ed.boxw(5, ln_("dependency_overrides.clear"), "app.dependency_overrides.clear()", lt(OR)))
for n, (k, txt, c) in enumerate([("with psycopg", "테스트가 연결을 열어요", TDB), ("return conn", "열려 있는 연결을 넘겨요", TDB), ("res = client.post", "요청을 보내고 확인해요", CLI), ("conn.rollback()", "등록을 취소해요", SRV), ("dependency_overrides.clear", "교체한 함수를 지워요", OR)]):
    o.append(tag(1366, ed.cy(ln_(k)), txt, c, n + 1, 28))
rows = last("roll", 0) + last("roll", 1) + last("roll", 2)
t = T(96, ed.top + ed.h + 24, 1240, rows, 21, "터미널 · shop-api · 세 번 실행", fade(6))
o.append(t.html())
o.append(tag(1366, t.y(5), "세 번째도 통과해요", SRV, 6, 28))
W("rb_code", o, "test_create_product를 이렇게 바꿔요. 먼저 테스트에서 psycopg.connect로 shop_test에 연결해요. get_test_conn은 연결을 새로 열지 않고 테스트가 연 연결을 return해요. 8강에서는 return을 쓰면 with 블록이 끝나 닫힌 연결이 전달됐어요. 여기서는 with 블록이 함수 바깥의 테스트에 있어서 연결이 열려 있어요. POST로 등록하고, 같은 연결로 목록을 조회해 다섯 개인지도 확인해요. 그다음 conn.rollback()으로 등록을 취소하고, clear()로 교체한 함수를 지워요. test_read_products도 같은 구조로 바꾸면 세 번 실행해도 모두 통과해요.")

o = [sec("rb_see")] + head(P4, "ROLLBACK하기 전까지 지우개는 이 연결에서만 보여요")
o.append(nbox(96, 236, 470, 130, "테스트의 연결", TDB, "INSERT는 했고 COMMIT은 안 했어요", None, fs=32))
o.append(nbox(96, 640, 470, 130, "다른 연결", DB, "psql, 실행 중인 서버", None, fs=32))


def cups(x, y, n, extra, color, attrs=""):
    names = ["스프링노트", "볼펜", "필통", "가위"] + (["지우개"] if extra else [])
    cells = "".join(p(f"width:178px;height:84px;box-sizing:border-box;border-radius:12px;border:3px {'dashed' if nm == '지우개' else 'solid'} {TDB if nm == '지우개' else LINE};background:#FFFFFF;text-align:center;line-height:78px;font-size:27px;font-weight:700;color:{TDB if nm == '지우개' else INK}", nm, ' id="eraser"' if nm == "지우개" else "") for nm in names)
    return f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;display:flex;flex-direction:row;gap:16px">{cells}</div>'


o.append(cups(840, 258, 5, True, TDB, fade(1)))
o.append(cups(840, 662, 4, False, DB, fade(2)))
o.append(arrow(576, 300, 830, 300, TDB, 1, 6, 20)); o.append(label(700, 262, "GET /products", TDB, 1, 26))
o.append(arrow(576, 704, 830, 704, DB, 2, 6, 20)); o.append(label(700, 666, "SELECT", DB, 2, 26))
o.append(tag(840, 392, "5개. COMMIT하지 않은 지우개도 보여요", TDB, 1, 30, lead=False))
o.append(tag(840, 796, "4개. COMMIT하지 않은 지우개는 안 보여요", DB, 2, 30, lead=False))
o.append(p(f"position:absolute;left:840px;top:480px;width:984px;height:76px;box-sizing:border-box;border-radius:14px;background:{SRV};color:#FFFFFF;font-family:{MONO};font-size:30px;font-weight:700;line-height:76px;text-align:center", "conn.rollback() → 지우개가 사라져요", rise(3)))
c_, o_ = run_of("roll", 3)
o.append(caption(880, "등록하고, 목록으로 확인하고, 되돌리는 과정을 테스트 하나에 적어요", 4, size=34))
W("rb_see", o, "COMMIT하지 않은 데이터는 저장한 연결에서만 보여요. SQL 8강에서 터미널 두 개로 확인한 내용이에요. 테스트는 POST와 GET을 같은 연결로 처리해서, 방금 등록한 지우개까지 다섯 개를 받아요. 앞 장의 assert에 5를 적은 이유예요. 같은 순간에 psql로 shop_test를 조회하면 네 개만 나와요. rollback을 실행하면 지우개가 사라지고, 다음 테스트는 다시 상품 네 개에서 시작해요. 앞 장에서 세 번 실행한 뒤 psql로 세어 봐도 네 개였어요. 이 장은 설명용 그림이에요.")
