# Slides of FastAPI 12강, part 5 to the end, then the order, the toc and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 5: fixtures
# =====================================================================================================================
P5 = "5. fixture로 준비와 정리 묶기"
r1 = next(k for k, l in enumerate(ROLLS) if l.startswith("def test_read_products")) + 1
o = [sec("repeat")] + head(P5, "테스트마다 준비와 정리 코드를 다시 적고 있어요")
e1 = SRC(96, 196, 850, X.ROLL, "test_first.py", r1, r0 - 3, fs=22)
e2 = SRC(974, 196, 850, X.ROLL, "test_first.py", r0, None, fs=22)
e1.fs = e2.fs = min(e1.fs, e2.fs)
e1.h = e2.h = max(e1.h, e2.h)
o += [e1.html(), e2.html()]
for ed in (e1, e2):
    a, b = ed.find("with psycopg"), ed.find("app.dependency_overrides[get_conn]")
    o.append(ed.tint(1, a, b - a + 1, TDB, .30))
    a = ed.find("conn.rollback()")
    o.append(ed.tint(2, a, 2, OR, .34))
o.append(tag(96, e1.top + e1.h + 50, "준비 코드가 똑같아요", TDB, 1, 32, lead=False))
o.append(tag(620, e1.top + e1.h + 50, "정리 코드도 똑같아요", OR, 2, 32, lead=False))
yy = e1.top + e1.h + 110
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {RED};display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 40px">'
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{RED};white-space:nowrap", "assert가 실패하면")
         + p(f"font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", "함수가 그 줄에서 끝나요. 아래의 rollback()과 clear()는 실행되지 않고, 교체한 함수가 다음 테스트까지 남아요") + '</div>')
o.append(caption(yy + 190, "준비와 정리 코드를 테스트 밖 한 곳에 모으고, 테스트가 실패해도 정리 코드는 실행되게 해야 해요", 4, size=33))
W("repeat", o, "두 번째 실행까지 통과하지만 코드가 길어졌어요. 확인하는 코드는 두세 줄인데, 연결을 열고 함수를 교체하는 준비 코드와 되돌리는 정리 코드를 테스트마다 다시 적었어요. 테스트가 14개로 늘면 14번 적어야 해요. 실패했을 때는 더 큰 문제가 생겨요. assert가 실패하면 함수가 그 줄에서 끝나요. with 블록은 오류로 끝나면서 연결을 되돌리고 닫지만, 블록 밖의 clear는 실행되지 않아요. 교체한 함수가 남아 있으면 다음 테스트가 닫힌 연결을 받을 수 있어요. 이 오류는 7파트에서 직접 확인해요. pytest의 fixture를 쓰면 준비와 정리 코드를 한 곳에 모을 수 있어요.")

o = [sec("fx_first")] + head(P5, "fixture가 준비한 값을 매개변수 이름으로 받기")
ed = SRC(96, 196, 1240, X.FIXTURE, "test_first.py", 8, None, fs=27)
o.append(ed.html())
o.append(ed.boxw(1, 0, "@pytest.fixture", lt(OR)))
o.append(ed.boxw(2, ed.find("def conn():"), "conn", lt(TDB)))
o.append(ed.boxw(2, ed.find("def test_four_products"), "conn", lt(TDB)))
i1, i2 = ed.find("def conn():"), ed.find("def test_four_products")
o.append(tag(1366, ed.cy(0), "fixture로 등록해요", OR, 1, 28))
o.append(tag(1366, ed.cy(i2), "이름이 같은 fixture의 값을 받아요", TDB, 2, 28, w=458))
t = T(96, ed.top + ed.h + 24, 1240, last("fixture", 0), 27, "터미널 · shop-api", fade(4))
o.append(t.html())
o.append(tag(1366, ed.cy(ed.find("conn.rollback()")), "yield 아래는 정리 코드예요", SRV, 3, 28))
o.append(why("테스트에는 필요한 fixture의 이름만 적고, 연결을 열고 닫는 코드는 fixture 한 곳에서 고쳐요.", 5))
W("fx_first", o, "테스트에 필요한 값을 준비하는 함수를 fixture라고 하고, 함수 위에 @pytest.fixture를 적어 만들어요. 테스트의 매개변수에 conn이라고 적으면 pytest가 이름이 같은 fixture를 먼저 실행하고, yield로 넘긴 값을 매개변수에 넣어요. 우리가 conn()을 호출하지는 않아요. 파이썬 프로그래밍 19강의 parametrize에서도 매개변수 이름으로 값을 받았어요. test_four_products는 받은 연결로 상품을 세기만 하고, 연결을 열거나 닫는 코드가 없어요. 파일 맨 위의 import 네 줄은 화면에서 뺐어요.")

o = [sec("twin")] + head(P5, "8강의 get_conn과 fixture 비교하기")
dbl = X.DB.rstrip("\n").split("\n")
g0 = next(k for k, l in enumerate(dbl) if l.startswith("def get_conn")) + 1
cfl = X.CONFTEST.rstrip("\n").split("\n")
c0 = next(k for k, l in enumerate(cfl) if l.startswith("def conn")) + 1
e1 = SRC(96, 196, 850, X.DB, "db.py", g0, None, fs=24)
e2 = Ed(974, 196, 850, [cfl[c0 - 2]] + cfl[c0 - 1:c0 + 4], "conftest.py", 24, c0 - 1, None, "", folder="shop-api", lang="PY", min_fs=17)
e1.h = e2.h = max(e1.h, e2.h)
o += [e1.html(), e2.html()]
o.append(e1.boxw(1, e1.find("yield conn"), "yield conn", lt(OR)))
o.append(e2.boxw(1, e2.find("yield conn"), "yield conn", lt(OR)))
o.append(e2.boxw(4, e2.find("conn.rollback()"), "conn.rollback()", lt(SRV)))
cols = [("", 330), ("get_conn (8강)", 699), ("conn fixture (오늘)", 699)]
TW = [("호출하는 쪽", "FastAPI가 요청마다", "pytest가 테스트마다"), ("yield까지", "shop_demo에 연결 열기", "shop_test에 연결 열기"),
      ("연결을 받는 쪽", "경로 함수", "테스트 함수"), ("yield 다음", "블록이 끝나며 COMMIT하고 닫기", "ROLLBACK한 뒤 블록이 끝나며 닫기")]
o.append(table(96, e1.top + e1.h + 30, 1728, cols, [[e(c) for c in r] for r in TW], 30, 84, attrs=STAGGER(2, 130),
               colors={(0, 1): SRV, (0, 2): CLI, (1, 1): DB, (1, 2): TDB, (3, 1): RED, (3, 2): SRV}))
o.append(caption(e1.top + e1.h + 30 + 72 + 4 * 84 + 26, "fixture에서는 COMMIT하기 전에 ROLLBACK하므로 테스트가 저장한 데이터가 남지 않아요", 4, size=31))
W("twin", o, "왼쪽은 8강에서 만든 get_conn, 오른쪽은 conn fixture예요. 둘 다 연결을 열어 yield로 넘기고, 받은 쪽의 실행이 끝나면 yield 아래를 이어서 실행해요. get_conn은 FastAPI가 요청마다 호출해서 경로 함수에 넘기고, conn은 pytest가 테스트마다 호출해서 테스트 함수에 넘겨요. 결과가 달라지는 곳은 yield 다음이에요. get_conn은 with 블록이 끝나면서 COMMIT하고, fixture는 그 전에 conn.rollback()을 실행해요. 저장할 내용이 취소됐으니 테이블은 처음 상태 그대로예요. 테스트가 실패해도 pytest는 yield 아래의 코드를 실행해요.")

o = [sec("fx_client")] + head(P5, "client fixture가 conn을 받아 get_conn을 교체해요")
ed = SRC(96, 196, 1100, X.CONFTEST, "conftest.py", 11, None, fs=25)
o.append(ed.html())
ic = ed.find("def client(conn)")
o.append(ed.boxw(1, ic, "conn", lt(TDB)))
o.append(ed.boxw(2, ed.find("app.dependency_overrides[get_conn]"), "app.dependency_overrides[get_conn] = get_test_conn", lt(OR)))
o.append(ed.boxw(3, ed.find("yield TestClient(app)"), "yield TestClient(app)", lt(CLI)))
o.append(ed.boxw(4, ed.find(".clear()"), "app.dependency_overrides.clear()", lt(OR)))
X0, CW_ = 1300, 524
for k, (tt, sub, c) in enumerate([("conn", "shop_test에 연결해요", TDB), ("client", "get_conn 대신 이 연결을 써요", CLI), ("test_create_product", "client로 요청을 보내요", SRV)]):
    o.append(nbox(X0, 210 + k * 230, CW_, 130, tt, c, sub, k + 1 if k else 1, fs=32))
    if k:
        o.append(arrow(X0 + CW_ / 2, 210 + (k - 1) * 230 + 140, X0 + CW_ / 2, 210 + k * 230 - 10, c, k + 1, 6, 20))
o.append(why("fixture도 매개변수로 다른 fixture를 받아요. 연결을 열고 닫는 코드는 conn에만 있어요.", 5))
W("fx_client", o, "fixture도 매개변수로 다른 fixture를 받을 수 있어요. client는 conn을 받아서, 그 연결을 return하는 get_test_conn을 만들고 get_conn을 교체해요. 그다음 TestClient를 yield로 테스트에 넘겨요. 테스트가 끝나면 clear로 교체한 함수를 지워요. 4파트에서 테스트마다 적었던 준비와 정리 코드가 모두 이 두 함수로 옮겨 왔어요. 테스트의 매개변수에는 client만 적어요. client에 conn이 필요하다는 것은 pytest가 확인하고 conn부터 준비해요.")

o = [sec("setup_show")] + head(P5, "정리는 준비의 반대 순서로, 테스트가 실패해도 실행돼요")
keep = ["SETUP", "TEARDOWN", "(fixtures used: client, conn)", "passed", "failed", "assert 201 == 200"]
t1 = T(96, 196, 1728, [r_ for r_ in py("setup_show", 0, keep, gap=None)], 27, "터미널 · shop-api")
o.append(t1.html())
i = t1.find("SETUP    F conn")
o.append(tag(t1.xs(i, t1.lines[i][1]) + 40, t1.y(i), "1. 연결 열기", lt(TDB), 1, 26))
i = t1.find("SETUP    F client")
o.append(tag(t1.xs(i, t1.lines[i][1]) + 40, t1.y(i), "2. get_conn 교체하기", lt(CLI), 1, 26))
i = t1.find("TEARDOWN F client")
o.append(tag(t1.xs(i, t1.lines[i][1]) + 40, t1.y(i), "3. 교체한 함수 지우기", lt(CLI), 2, 26))
i = t1.find("TEARDOWN F conn")
o.append(tag(t1.xs(i, t1.lines[i][1]) + 40, t1.y(i), "4. ROLLBACK하고 연결 닫기", lt(TDB), 2, 26))
t2 = T(96, t1.top + t1.h + 26, 1728, [("dim" if r_[1].strip().startswith(("SETUP",)) else r_[0], r_[1]) for r_ in py("setup_show", 1, keep, gap=None) if not r_[1].startswith("FAILED")], 25, "기대값을 일부러 200으로 잘못 적은 테스트", fade(3))
o.append(t2.html())
i = t2.find("(fixtures used: client, conn)")
o.append(t2.box(3, i, "F", RED, pad=6, nth=t2.lines[i][1].count("F") - 1))
o.append(t2.mark(4, t2.find("TEARDOWN F client"), "TEARDOWN F client", SRV, 0, .5))
o.append(t2.mark(4, t2.find("TEARDOWN F conn"), "TEARDOWN F conn", SRV, 0, .5))
o.append(tag(t2.xs(t2.find("TEARDOWN F conn"), "        TEARDOWN F client") + 40, t2.y(t2.find("TEARDOWN F conn")), "실패해도 정리돼요", lt(SRV), 4, 26))
W("setup_show", o, "--setup-show를 붙이면 fixture가 준비되고 정리되는 순서가 나와요. SETUP은 준비, TEARDOWN은 정리예요. conn, client 순서로 준비한 다음 테스트를 실행하고, 정리할 때는 client가 먼저, conn이 나중이에요. client가 conn의 연결을 쓰고 있으니 연결을 마지막에 닫아요. 아래는 기대값 201을 일부러 200으로 바꿔 실패시킨 화면이에요. 테스트 줄 끝이 점에서 F로 바뀌었는데도 TEARDOWN 두 줄은 그대로 있어요. 테스트가 실패해도 ROLLBACK과 clear가 실행됐다는 뜻이에요. SETUP과 TEARDOWN 옆의 F는 실패 표시가 아니라, fixture를 테스트 함수마다 한 번씩 준비한다는 function의 첫 글자예요. 실패 화면의 가운데 줄은 뺐어요.")

o = [sec("conftest")] + head(P5, "conftest.py의 fixture는 여러 테스트 파일에서 import 없이 써요")
o.append(f'<div style="position:absolute;left:96px;top:210px;width:640px;height:560px;box-sizing:border-box;border-radius:16px;background:#181818;padding:28px 0">'
         + p(f"padding:0 32px 14px;font-size:22px;font-weight:700;letter-spacing:1px;color:#BBBBBB", "SHOP-API")
         + "".join(f'<div style="height:62px;padding:0 32px;display:flex;align-items:center;background:{bg}">' + p(f"font-family:{MONO};font-size:29px;font-weight:{700 if c != '#8B949E' else 400};color:{c}", nm) + '</div>'
                   for nm, c, bg in [("main.py", "#8B949E", "none"), ("products.py  orders.py", "#8B949E", "none"), ("db.py  models.py", "#8B949E", "none"), ("settings.py  .env", "#8B949E", "none"),
                                     ("conftest.py", lt(OR), "rgba(178,106,0,.28)"), ("test_products.py", lt(CLI), "rgba(36,89,201,.25)"), ("test_orders.py", lt(CLI), "rgba(36,89,201,.25)")]) + '</div>')
o.append(nbox(880, 230, 944, 150, "conftest.py", OR, "fixture conn, client", 1, fs=38))
o.append(nbox(880, 560, 450, 150, "test_products.py", CLI, "def test_read_products(client):", 2, fs=34))
o.append(nbox(1374, 560, 450, 150, "test_orders.py", CLI, "def test_create_order(client):", 2, fs=34))
o.append(arrow(1105, 392, 1105, 548, OR, 2, 6, 20)); o.append(arrow(1599, 392, 1599, 548, OR, 2, 6, 20))
o.append(label(1352, 470, "pytest가 이름으로 찾아요", OR, 2, 28, mono=False))
o.append(caption(820, "파일 이름은 반드시 conftest.py로 적어요. 이름이 다르면 pytest가 fixture를 찾지 못해요", 3, size=32))
o.append(why("테스트 파일마다 fixture를 복사하면, 데이터베이스 이름 하나를 바꿀 때도 모든 파일을 고쳐야 해요.", 4))
W("conftest", o, "fixture 두 개를 conftest.py로 옮겨요. pytest는 이름이 conftest.py인 파일을 테스트보다 먼저 읽고, 같은 폴더의 모든 테스트 파일에서 그 안의 fixture를 쓰게 해요. from conftest import client는 적지 않아요. 연습할 때 쓴 test_first.py는 지워요. 남겨 두면 pytest가 그 파일까지 찾아서 실행해요. API 파일 여섯 개는 고치지 않았어요. 폴더에는 화면에 나온 파일 말고도 shop.sql, pyproject.toml, uv.lock이 있어요.")

# =====================================================================================================================
# Part 6: fourteen tests
# =====================================================================================================================
P6 = "6. 테스트 14개로 늘리기"


def one_col(text, name, start, fs, res_n):
    ed = SRC(96, 196, 1240, text, name, start, None, fs=fs)
    t = T(1366, 196, 458, last("final", res_n), 21, "터미널 · shop-api", fade(4))
    t.top = ed.top + ed.h - t.h
    return ed, t


tm = X.T_PRODUCTS.split("\n")
o = [sec("t_menus")] + head(P6, "상품 테스트: 받을 요청과 거절할 요청을 함께 적기")
a, t = one_col(X.T_PRODUCTS, "test_products.py", next(k for k, l in enumerate(tm) if l.startswith("def test_read_products_max_price")) + 1, 21, 1)
b = a
o += [a.html(), t.html()]
o.append(a.tint(1, a.find("maxPrice=4800"), 1, OR, .35))
o.append(b.tint(2, b.find("new_id = "), 2, TDB, .35))
o.append(b.tint(3, b.find("@pytest.mark.parametrize"), 1, RED, .35))
o.append(t.box(4, 1, "7 passed", SRV))
o.append(tag(1366, a.cy(a.find("maxPrice=4800")), "가위 가격과 같은 값이라 “이하”인지 확인돼요", OR, 1, 25, w=470))
o.append(tag(1366, a.cy(a.find("new_id = ")), "응답의 id로 다시 조회해요", TDB, 2, 27))
o.append(tag(1366, a.cy(a.find("@pytest.mark.parametrize")), "값마다 한 번씩 세 번 실행해요", RED, 3, 27) if a.cy(a.find("@pytest.mark.parametrize")) < t.top - 30 else "")
W("t_menus", o, "test_products.py의 테스트 네 개예요. 맨 위의 import pytest와 상품이 네 개인지 확인하는 test_read_products는 화면에서 뺐고, 전체 코드는 강의 글의 실습 5번에 있어요. 준비 코드가 fixture로 옮겨 가서 테스트마다 몇 줄이면 돼요. maxPrice에는 가위 가격과 똑같은 4800을 넣었어요. 파이썬 프로그래밍 19강에서 배운 경계 값이에요. 5000을 넣으면 이하를 미만으로 잘못 고쳐도 결과가 같아서 알 수 없어요. test_create_product는 등록한 뒤 응답으로 받은 id로 다시 조회해 정말 저장됐는지 확인해요. 가격이 0, 음수, 글자일 때는 모두 422가 와야 하고, parametrize로 세 번 실행해요. 테스트 함수는 다섯 개인데 하나가 세 번 실행돼서 7 passed가 나와요.")

to = X.T_ORDERS.split("\n")
o = [sec("t_orders")] + head(P6, "주문 테스트: 거절한 주문이 저장되지 않았는지도 확인하기")
a, t = one_col(X.T_ORDERS, "test_orders.py", next(k for k, l in enumerate(to) if l.startswith("def test_sold_out")) + 1, 24, 2)
b = a
o += [a.html(), t.html()]
o.append(a.tint(1, a.find('client.get("/orders").json() == []'), 1, OR, .35))
o.append(b.tint(2, b.find("@pytest.mark.parametrize"), 1, TDB, .35))
o.append(b.tint(3, b.find('client.post("/orders", json={"productId": 1})'), 2, RED, .30))
o.append(t.box(4, 1, "7 passed", SRV))
o.append(tag(1366, a.cy(a.find('client.get("/orders").json() == []')), "주문이 저장되지 않았어요", OR, 1, 27))
o.append(tag(1366, a.cy(a.find("@pytest.mark.parametrize")), "1과 10의 경계를 확인해요", TDB, 2, 27))
o.append(caption(a.top + a.h + 34, "삭제 테스트는 필요한 주문을 직접 저장해요. 다른 테스트가 만든 데이터를 쓰지 않아요", 3, size=30))
W("t_orders", o, "test_orders.py의 테스트 세 개예요. 주문 하나를 저장하는 test_create_order는 화면에서 뺐고, 전체 코드는 강의 글의 실습 5번에 있어요. 품절인 볼펜을 주문하면 400과 품절 안내가 오는지 확인하고, 주문 목록이 빈 리스트인지도 확인해요. 400을 보내고도 주문을 저장하는 고장을 찾기 위해서예요. 테스트마다 orders가 비어 있어서 빈 리스트와 비교해도 돼요. 수량은 parametrize로 0, 1, 10, 11을 넣어요. 5강에서 정한 1 이상 10 이하의 경계예요. 마지막 테스트는 8강에서 본 것처럼 주문이 있는 상품을 지우면 400이 오는지 확인해요. 주문을 먼저 저장해야 이 상황이 만들어져요. 테스트마다 필요한 데이터를 직접 만들면 하나만 따로 실행해도 결과가 같아요.")

o = [sec("all14")] + head(P6, "14개가 모두 통과하고 두 데이터베이스는 그대로예요")
rows = [("cmd", run_of("final", 3)[0])] + [("ok", re.sub(r"\s+\[\s*\d+%\]$", "", l)) for l in run_of("final", 3)[1] if " PASSED" in l] + [("ok", run_of("final", 3)[1][-1])]
t = T(96, 196, 1110, rows, 26, "터미널 · shop-api")
o.append(t.html())
i = t.find("ube44")
o.append(t.mark(1, i, "\\ube44\\uc2f8\\uc694", OR, 0, .5))
o.append(tag(t.xs(i, t.lines[i][1]) + 16, t.y(i), '"비싸요"', lt(OR), 1, 24))
tt = T(1240, 196, 584, last("final", 4) + last("final", 5), 28, "두 번 더 실행", fade(2))
o.append(tt.html())
yy = tt.top + tt.h + 50
o.append(cyl(1250, yy, 260, 200, "shop_demo", DB, "상품 4개", fade(3))); o.append(cyl(1554, yy, 260, 200, "shop_test", TDB, "상품 4개", fade(3)))
o.append(caption(yy + 240, "몇 번을 실행해도 두 곳 모두 상품이 네 개예요", 3, size=30, x=1240, w=584))
o.append(caption(t.top + t.h + 34, "코드를 고친 뒤에는 uv run pytest를 한 번 실행해요", 4, size=34))
W("all14", o, "-v를 붙이면 테스트 이름이 한 줄씩 나와요. 상품 7개와 주문 7개를 합쳐 14개예요. parametrize로 실행한 테스트는 이름 뒤 대괄호에 넣은 값이 나와요. 역슬래시 u로 시작하는 부분은 한글 비싸요예요. pytest가 테스트 이름의 한글을 이 형식으로 바꿔 출력하니 그대로 두면 돼요. 두 번 더 실행해도 14 passed이고, psql로 세어 보면 shop_demo와 shop_test 모두 상품이 네 개예요. curl을 네 번 보내고 눈으로 확인하던 일을 이제 명령 한 번으로 끝내요. 진행률 표시와 맨 위 안내 줄은 뺐어요.")

o = [sec("id_trap")] + head(P6, "id를 5로 적으면 다음 실행에서 실패해요")
IDT = X.ID_TRAP.rstrip("\n").split("\n")
k0 = next(k for k, l in enumerate(IDT) if l.startswith("def test_create_product")) + 1
ed = SRC(96, 196, 1728, X.ID_TRAP, "test_products.py", k0, k0 + 3, fs=28)
o.append(ed.html())
o.append(ed.boxw(1, 3, '== 5', RED))
t = T(96, ed.top + ed.h + 24, 1728, last("id_trap", 0) + [r_ for r_ in py("id_trap", 1, ["E       assert", "1 failed"], gap=None)], 27, "터미널 · shop-api", fade(2))
o.append(t.html())
o.append(t.box(2, t.find("assert 6 == 5"), "6 == 5", RED, pad=6))
o.append(tag(t.xs(t.find("assert 6 == 5"), "E       assert 6 == 5") + 40, t.y(t.find("assert 6 == 5")), "상품은 취소돼도 이미 쓴 번호 5는 다시 나오지 않아요", lt(RED), 2, 27))
ef = SRC(96, t.top + t.h + 24, 1728, X.T_PRODUCTS, "test_products.py", k0 + 3, k0 + 4, fs=28, attrs=fade(3))
o.append(ef.html())
o.append(ef.tint(3, 0, 2, SRV, .30))
o.append(caption(ef.top + ef.h + 30, "고치기: 응답의 id를 변수에 저장해 그 번호로 조회해요. id가 몇이든 통과해요", 4, SRV, 32))
W("id_trap", o, "상품이 네 개니까 새 상품의 id는 5일 거라고 적기 쉬워요. 첫 번째 실행은 정말 통과하지만 두 번째는 6 == 5로 실패해요. ROLLBACK하면 저장한 상품은 취소되지만, IDENTITY가 이미 쓴 번호는 되돌리지 않아요. 8강에서도 본 내용이에요. 그래서 다음 지우개는 6번이 돼요. id처럼 실행할 때마다 달라지는 값은 숫자로 적지 말고 응답에서 받은 new_id를 써요. 주문 시각 같은 값도 마찬가지예요. 실패 화면은 필요한 줄만 옮겼어요.")

# =====================================================================================================================
# Part 7: errors
# =====================================================================================================================
P7 = "7. 자주 나는 오류"


def fixline(y, text, order):
    return p(f"position:absolute;left:96px;top:{y:.0f}px;width:1728px;font-size:33px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", e("고치기: " + text), rise(order))


def err(sid, title, ed, mark, rows, ring_text, fix, notes, say=None, fs=27, min_fs=18):
    o = [sec(sid)] + head(P7, title)
    o.append(ed.html())
    if mark:
        o.append(ed.boxw(1, mark[0], mark[1], RED))
    t = T(96, ed.top + ed.h + 30, 1728, rows, fs, "터미널 · shop-api", fade(2), min_fs=min_fs)
    o.append(t.html())
    o.append(t.box(3, t.find(ring_text), ring_text, RED))
    if say:
        i = t.find(say[0])
        o.append(tag(t.xs(i, t.lines[i][1]) + 36, t.y(i), say[1], lt(say[2]), 3, 27))
    o.append(fixline(t.top + t.h + 40, fix, 4))
    W(sid, o, notes)


err("e_name", "매개변수에 client를 안 적었을 때의 NameError", SRC(96, 196, 1728, X.NO_ARG, "test_products.py", 4, 7, fs=34), (0, "()"),
    py("e_name", 0, [">  ", "^^^^", "E       NameError", "FAILED", "1 failed"], gap=None), "NameError: name 'client' is not defined", "def test_read_products(client):처럼 매개변수에 fixture 이름을 적어요",
    "conftest.py에 client가 있는데도 이름이 정의되지 않았다는 오류가 나요. fixture의 값은 매개변수에 이름을 적은 테스트에만 전달돼요. 1파트의 test_first.py에는 맨 위에 client = TestClient(app)이 있어서 매개변수 없이도 쓸 수 있었지만, 지금은 그 줄이 없어요. 괄호 안에 client를 적으면 고쳐져요.")
rows = py("e_typo", 0, ["ERROR at setup", "def test_read_products", "E       fixture", "available fixtures", "1 error"], gap=None)
rows = [(k, (l[:98] + " …") if "available fixtures" in l else l) for k, l in rows]
err("e_typo", "fixture 이름의 철자가 틀렸을 때", SRC(96, 196, 1728, X.TYPO, "test_products.py", 4, 7, fs=34), (0, "clinet"),
    rows, "fixture 'clinet' not found", "available fixtures 목록에서 client를 찾아 똑같이 적어요",
    "매개변수에 client를 clinet으로 잘못 적었어요. pytest는 매개변수 이름으로 fixture를 찾는데, 이름이 같은 fixture가 없어서 테스트를 시작하지 못했어요. 그래서 1 failed가 아니라 1 error가 나와요. failed는 확인한 값이 다르다는 뜻이고, error는 준비하는 단계에서 오류가 났다는 뜻이에요. 아래 available fixtures 줄에는 쓸 수 있는 이름이 모두 나오고, 뒤쪽에 client와 conn이 있어요. conftest.py의 파일 이름을 잘못 적었을 때도 같은 오류가 나요. 긴 이름 목록은 뒤쪽을 줄였어요.")
rows = [("cmd", UT)] + [("err", l.strip()) for l in run_of("e_nodb", 0)[1] if l.startswith("E           psycopg.OperationalError")][:1] + [("dim", "(다른 테스트 13개도 같은 오류예요)"), ("err", run_of("e_nodb", 0)[1][-1])]
o_db = Ed(96, 196, 1728, X.CONFTEST.split("\n")[c0 - 1:c0 + 2], "conftest.py", 32, c0, None, "", folder="shop-api", lang="PY")
err("e_nodb", "shop_test가 없으면 테스트 14개가 모두 error예요", o_db, (1, '"dbname=shop_test"'), rows, 'database "shop_test" does not exist',
    "CREATE DATABASE shop_test를 실행하고, 그 데이터베이스에 shop.sql도 실행해요",
    "14 errors가 나와도 원인은 하나예요. 모든 테스트가 conn을 쓰는데 conn에서 연결을 열지 못했어요. OperationalError 줄의 끝에 shop_test 데이터베이스가 없다고 나와요. 컨테이너를 새로 만든 뒤에 자주 나는 오류예요. 데이터베이스만 만들고 shop.sql을 실행하지 않으면 8강에서 본 UndefinedTable이 나요. Connection refused가 나오면 my-pg가 꺼져 있는 거예요. 모든 테스트가 한꺼번에 error로 끝나면 테스트보다 fixture를 먼저 확인해요. localhost의 주소마다 나온 아래 줄은 줄였어요.", fs=25, min_fs=25)

nc = X.NO_CLEAR.rstrip("\n").split("\n")
o = [sec("e_clear")] + head(P7, "clear()를 빠뜨리면 다음 테스트가 닫힌 연결을 받아요")
q0 = next(k for k, l in enumerate(nc) if l.startswith("def client")) + 1
e1 = SRC(96, 196, 850, X.NO_CLEAR, "conftest.py", q0 - 1, None, fs=25)
e2 = SRC(974, 196, 850, X.REAL, "test_real.py", 6, None, fs=25)
e1.fs = e2.fs = min(e1.fs, e2.fs)
e1.h = e2.h = max(e1.h, e2.h)
o += [e1.html(), e2.html()]
o.append(tag(e1.end(len(e1.lines) - 1) + 30, e1.cy(len(e1.lines) - 1), "아래에 clear()가 없어요", lt(RED), 1, 25))
o.append(e2.under(2, 1, "TestClient(app)", lt(SRV)))
rows = last("e_clear", 1)
rows = [("cmd", UT)] + [("err", l.strip()) for l in run_of("e_clear", 1)[1] if l.startswith("E           psycopg.OperationalError")] + [("err", l) for l in run_of("e_clear", 1)[1] if l.startswith("FAILED")] + [("err", run_of("e_clear", 1)[1][-1])]
t = T(96, e1.top + e1.h + 28, 1728, rows, 28, "터미널 · shop-api", fade(3))
o.append(t.html())
o.append(t.box(4, t.find("connection is closed"), "the connection is closed", RED))
o.append(p(f"position:absolute;left:96px;top:{t.top + t.h + 30:.0f}px;width:1728px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "앞 테스트의 연결은 이미 닫혔는데, 그 연결을 반환하는 get_test_conn이 아직 get_conn을 대신하고 있어요", rise(4)))
o.append(fixline(t.top + t.h + 86, "yield 다음에 app.dependency_overrides.clear()를 적어요", 5))
W("e_clear", o, "test_real.py는 fixture 없이 TestClient를 직접 만들고, 원래 get_conn으로 상품을 조회하는 테스트예요. 이 파일만 실행하면 통과하는데 전체를 실행하면 실패해요. 오류는 8강에서 본 the connection is closed예요. client fixture에 clear가 없어서 앞 테스트가 등록한 get_test_conn이 딕셔너리에 남아 있었어요. 이 함수가 반환하는 연결은 conn fixture가 이미 닫았어요. 하나만 실행하면 통과하고 함께 실행하면 실패하는 테스트가 있으면, 앞 테스트가 되돌리지 않은 것이 있는지 확인해요. TestClient는 서버에서 난 오류를 500으로 바꾸지 않고 그대로 보여 줘서 원인을 바로 읽을 수 있어요. 실패 화면은 필요한 줄만 옮겼어요.")

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
P8 = "8. 실제 상황"
o = [sec("x_change")] + head(P8, "동료가 코드 두 곳을 정리했어요. curl 응답은 정상이에요")
bm, bo = X.BAD_PRODUCTS.split("\n"), X.BAD_ORDERS.split("\n")
m0 = next(k for k, l in enumerate(bm) if "WHERE price <" in l) + 1
w0 = next(k for k, l in enumerate(bo) if "product is None or" in l) + 1
e1 = SRC(96, 196, 1728, X.BAD_PRODUCTS, "products.py", m0, m0 + 1, fs=27)
e2 = SRC(96, e1.top + e1.h + 20, 1728, X.BAD_ORDERS, "orders.py", w0 - 1, w0 + 1, fs=27)
o += [e1.html(), e2.html()]
o.append(e1.tint(1, 0, 1, OR, .28)); o.append(e2.tint(2, 1, 2, OR, .28))
o.append(tag(e2.end(1) + 40, e2.cy(1), "if 두 개를 하나로 합쳤어요", lt(OR), 2, 27))
rows = []
for k in (0, 1):
    r = SC["x_change"][k]
    rows += [("cmd", r["cmd"])] + kinds(clean(r["out"]).rstrip("\n"))
t = T(96, e2.top + e2.h + 24, 1728, rows, 26, attrs=fade(3))
o.append(t.html())
o.append(caption(t.top + t.h + 34, "4,900원 이하 목록과 스프링노트 주문은 정상이지만, 두 파일에 고장이 하나씩 있어요", 4, size=34))
W("x_change", o, "동료나 AI가 코드를 정리한 뒤의 상황이에요. products.py에서는 가격으로 거르는 SQL을, orders.py에서는 비슷해 보이는 if 두 개를 고쳤어요. 서버를 켜고 curl을 두 번 보냈더니 4,900원 이하 상품으로 스프링노트와 가위가 나오고, 스프링노트 주문도 저장됐어요. 하지만 두 파일에는 고장이 하나씩 있어요. 수강생에게 코드에서 찾아볼 시간을 준 다음 테스트를 실행해요.")

o = [sec("x_red")] + head(P8, "테스트를 실행하자 0.30초 만에 두 곳이 실패했어요")
o_red = run_of("x_change", 3)[1]
E_ = lambda s: next(l for l in o_red if s in l)
rows = [("cmd", UT), ("dim", "__ test_read_products_max_price __"), ("cmd0", E_('>       assert names')), ("err", E_("E       AssertionError: assert ['스프링노트']")), ("err", E_("Right contains one more")),
        ("dim", "__ test_sold_out_is_400 __"), ("cmd0", E_('>       assert res.json()["detail"]')), ("err", E_("E         - 볼펜")), ("err", E_("E         + 2번")), ("err", o_red[-1])]
t = T(96, 196, 1728, rows, 28, "터미널 · shop-api")
o.append(t.html())
o.append(t.box(1, t.find("Right contains one more"), "'가위'", RED))
o.append(tag(t.xs(4, t.lines[4][1]) + 40, t.y(4), "4,800원인 가위가 빠졌어요: <=를 <로 바꿨어요", lt(OR), 1, 27))
o.append(t.box(2, 8, "2번 상품은 없어요", RED))
o.append(tag(t.xs(8, t.lines[8][1]) + 40, t.y(8), "품절인데 없는 상품이라고 나와요. 상태 코드는 그대로예요", lt(OR), 2, 27))
o.append(t.box(3, 9, "2 failed, 12 passed", RED))
o.append(caption(t.top + t.h + 40, "-로 시작하는 줄은 테스트에 적은 문장이고, +로 시작하는 줄은 API가 보낸 문장이에요", 4, size=33))
W("x_red", o, "14개 가운데 2개가 실패했어요. 첫 번째는 maxPrice 테스트예요. 오른쪽 목록에만 가위가 있다고 나오니, API가 가위를 빠뜨린 거예요. 가위는 4,800원이고 테스트도 4,800원 이하를 요청했어요. SQL의 이하가 미만으로 바뀌어서 가격이 같은 상품이 빠졌어요. curl로는 4900을 넣어서 알 수 없었어요. 두 번째는 품절 테스트예요. 상태 코드 400은 그대로인데 안내 문장이 달라져서, 고객은 품절된 볼펜을 없는 상품이라고 안내받아요. if 두 개를 합치면서 두 가지 이유를 같은 문장으로 보내게 됐어요. 테스트에서 detail까지 비교했기 때문에 찾을 수 있었어요. 화면에는 필요한 줄만 옮겼고, 테스트 이름 줄의 밑줄은 짧게 줄였어요.")

o = [sec("x_fix")] + head(P8, "한 곳씩 고치고 그때마다 테스트를 실행해요")
gm, go_ = X.PRODUCTS.split("\n"), X.ORDERS.split("\n")
v0 = next(k for k, l in enumerate(go_) if "if product is None" in l) + 1
e1 = SRC(96, 196, 1080, X.PRODUCTS, "products.py", m0, m0 + 1, fs=25)
e2 = SRC(96, 420, 1080, X.ORDERS, "orders.py", v0, v0 + 3, fs=25, attrs=fade(2))
t1 = T(1206, 196, 618, last("x_change", 4), 28, "products.py만 고치고", fade(1))
e1.h = t1.h = max(e1.h, t1.h)
e2.top = e1.top + e1.h + 40
t2 = T(1206, e2.top, 618, last("x_change", 5), 28, "orders.py까지 고치고", fade(2))
o += [e1.html(), t1.html(), e2.html(), t2.html()]
o.append(e1.boxw(1, 0, "<=", lt(SRV)))
o.append(e2.tint(2, 0, 4, SRV, .28))
o.append(t1.box(1, 1, "1 failed, 13 passed", OR))
o.append(t2.box(3, 1, "14 passed", SRV))
y_ = e2.top + e2.h + 50
o.append(caption(y_, "실패가 2개에서 1개, 0개로 줄어서 방금 고친 곳이 맞는지 바로 확인돼요", 3, size=33))
o.append(caption(y_ + 70, "고칠 것은 API예요. 테스트의 기대값을 바꿔서 통과시키면 고장 난 동작이 그대로 배포돼요", 4, SUB, 30))
W("x_fix", o, "두 곳을 한꺼번에 고치지 않고 하나씩 고치면서 테스트를 실행해요. <를 <=로 되돌리면 1 failed로 줄고, if를 다시 둘로 나누면 14 passed가 나와요. 테스트가 실패하면 API와 테스트 가운데 어느 쪽이 틀렸는지부터 정해요. 4,800원 이하에 4,800원이 들어가고 품절이면 품절이라고 안내하는 것이 쇼핑몰의 규칙이니 이번에는 API가 틀렸어요. 통과시키려고 테스트의 기대값을 바꾸면 안 돼요. AI에게 고쳐 달라고 했다면 테스트 파일이 바뀌지 않았는지도 확인해요.")

o = [sec("x_put")] + head(P8, "테스트가 없는 PUT은 고장 나도 14개가 통과해요")
bp = X.BAD_PUT.split("\n")
z0 = next(k for k, l in enumerate(bp) if "UPDATE products SET" in l) + 1
e1 = SRC(96, 196, 1120, X.BAD_PUT, "products.py", z0, z0, fs=25)
e1.h += 10
t0 = T(1246, 196, 578, last("x_put", 0), 25, "터미널 · shop-api")
e1.h = t0.h = max(e1.h, t0.h)
o += [e1.html(), t0.html()]
o.append(tag(e1.end(0) - 260, e1.cy(0) + 36, "WHERE가 없어요", lt(RED), 1, 25))
o.append(t0.box(1, 1, "14 passed", SRV))
e2 = SRC(96, e1.top + e1.h + 24, 1728, X.T_PUT, "test_put.py", fs=27, attrs=fade(2))
o.append(e2.html())
rows = [("cmd", run_of("x_put", 1)[0])] + [("err", l) for l in run_of("x_put", 1)[1] if "E       AssertionError" in l] + [("err", run_of("x_put", 1)[1][-1])]
t = T(96, e2.top + e2.h + 22, 1728, rows, 25, "WHERE를 고치기 전", fade(3))
o.append(t.html())
o.append(t.box(3, 1, "['필통', '필통', '필통', '필통']", RED))
t3 = T(96, t.top + t.h + 22, 1728, last("x_put", 2), 25, "WHERE id = %s를 되돌린 뒤", fade(4))
o.append(t3.html())
o.append(t3.box(4, 1, "15 passed", SRV))
W("x_put", o, "관리자가 필통 가격을 고쳤더니 모든 상품이 필통으로 바뀌었어요. 그런데 테스트는 14개 모두 통과해요. 상품을 수정하는 PUT 테스트가 없기 때문이에요. 이럴 때는 코드를 고치기 전에 고장을 재현하는 테스트부터 적어요. 필통을 수정한 다음 상품 이름 네 개가 그대로인지 확인하는 test_put.py를 만들어 실행하면, 필통 네 개가 나와 실패해요. 이제 WHERE를 되돌리고 테스트가 통과하는지 확인해요. shop_test에서 실행하고 ROLLBACK하니 상품이 모두 필통으로 바뀌어도 괜찮아요. 이 테스트를 남겨 두면 나중에 같은 고장이 생겨도 배포하기 전에 찾아요. UPDATE에서 WHERE를 빠뜨리면 모든 행이 바뀐다는 것은 SQL 과목에서 배웠어요.")

o = [sec("x_commit")] + head(P8, "get_conn이 고장 나도 14개는 모두 통과해요")
n0 = next(k for k, l in enumerate(X.NO_COMMIT.split("\n")) if l.startswith("def get_conn")) + 1
ed = SRC(96, 196, 1120, X.NO_COMMIT, "db.py", n0, None, fs=27)
o.append(ed.html())
o.append(tag(ed.end(3) + 30, ed.cy(3), "COMMIT 없이 닫아요", lt(RED), 1, 27))
t0 = T(1246, 196, 578, last("x_commit", 0), 28, "터미널 · shop-api", fade(2))
o.append(t0.html())
o.append(t0.box(2, 1, "14 passed", SRV))
rows = []
for k in (1, 2):
    r = SC["x_commit"][k]
    rows += [("cmd", r["cmd"])] + kinds(clean(r["out"]).rstrip("\n"))
t = T(96, ed.top + ed.h + 30, 1728, rows, 28, "서버를 켜고 요청을 보내는 터미널", fade(3))
o.append(t.html())
o.append(t.mark(3, 1, '"id":5', SRV, 0, .5) if '"id":5' in t.lines[1][1] else "")
i = t.find("5번 상품은")
o.append(t.box(4, i, "5번 상품은 없어요", RED))
o.append(tag(t.xs(i, t.lines[i][1]) + 40, t.y(i), "방금 등록한 상품이 없어요", lt(RED), 4, 28))
o.append(caption(t.top + t.h + 40, "테스트에서는 get_conn을 교체했기 때문에 이 함수를 한 번도 호출하지 않았어요", 5, size=34))
W("x_commit", o, "db.py의 get_conn에서 with를 빼고 연결을 열고 닫는 코드만 남겼어요. with 블록은 끝날 때 COMMIT하지만 close만 실행하면 COMMIT하지 않아요. 테스트 14개는 모두 통과해요. 그런데 서버를 켜고 지우개를 등록하면 201과 함께 5번이 오고, 바로 5번을 조회하면 없는 상품이라고 나와요. 등록한 상품이 저장되지 않은 거예요. 테스트에서는 dependency_overrides로 get_conn을 교체했기 때문에 원래 get_conn은 한 번도 호출되지 않아요. 교체한 함수의 고장은 이 테스트로 찾을 수 없어요.")

o = [sec("limits")] + head(P8, "테스트 14개로 확인할 수 없는 것")
cols = [("확인할 수 없는 것", 560), ("이유", 640), ("확인하는 방법", 528)]
LM = [("원래 get_conn의 연결과 COMMIT", "테스트용 함수로 교체했어요", "서버를 켜고, 등록한 뒤 다시 조회"),
      ("9강의 CORS", "브라우저가 검사하는 규칙이에요", "화면을 열고 Console 확인"),
      ("여러 고객이 동시에 보내는 요청", "요청을 하나씩, 한 연결로 보내요", "이 강의에서는 다루지 않아요"),
      ("데이터베이스 오류 뒤의 다음 요청", "같은 연결이라 실패한 트랜잭션이 남아요", "다음 요청은 새 테스트로 나누기")]
o.append(table(96, 210, 1728, cols, [[e(c) for c in r] for r in LM], 29, 128, attrs=STAGGER(1, 130), colors={(r, 0): RED for r in range(4)}))
o.append(caption(850, "배포하기 전에는 pytest를 실행한 뒤, 서버도 켜서 상품을 등록하고 조회해요", 2, size=34))
W("limits", o, "테스트 14개가 모두 통과해도 이 네 가지는 확인되지 않아요. 원래 get_conn은 앞 장처럼 서버를 켜고 상품을 등록한 뒤 다시 조회해서 확인해요. CORS는 브라우저가 검사하는 규칙이라 9강처럼 화면을 열어 봐야 해요. 여러 고객이 동시에 요청을 보내는 상황은 요청을 하나씩 보내는 이 테스트로 만들 수 없어요. 마지막은 테스트를 적을 때 조심할 점이에요. 서버는 요청마다 새 연결을 쓰지만 테스트는 같은 연결을 계속 써요. 주문이 있는 상품을 지우다가 데이터베이스 오류가 난 다음, 같은 테스트에서 또 요청을 보내면 InFailedSqlTransaction이 나요. 실패한 트랜잭션이 아직 끝나지 않았기 때문이에요. 그래서 test_ordered_product_cannot_be_deleted는 400을 확인하고 바로 끝나요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "오류 해결 표")
cols = [("메시지", 640), ("원인", 540), ("해결", 548)]
TRB = [("두 번째부터 assert 5 == 4", "등록한 상품이 남았어요", "conn fixture의 rollback() 확인"),
       ("assert 6 == 5 (id)", "이미 쓴 번호는 다시 안 나와요", "응답의 new_id 쓰기"),
       ("NameError: name 'client' …", "매개변수에 안 적었어요", "def test_…(client):"),
       ("fixture 'clinet' not found", "이름이나 conftest.py 철자가 틀려요", "available fixtures에서 찾기"),
       ('database "shop_test" does not exist', "테스트용 DB가 없어요", "CREATE DATABASE, shop.sql 실행"),
       ("the connection is closed", "교체한 함수가 남았어요", "yield 다음에 clear()"),
       ("InFailedSqlTransaction", "DB 오류 뒤에 또 요청했어요", "테스트를 둘로 나누기")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 25, 96, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "이 강의에서 본 오류를 표에 모았어요. 출력이 길면 맨 아래 요약 줄에서 failed인지 error인지부터 확인해요. failed는 확인한 값이 다르다는 뜻이고, error는 fixture를 준비하다가 오류가 났다는 뜻이에요. 그다음 E로 시작하는 줄의 메시지를 표에서 찾아요.")

o = [sec("recap")] + head(PW, "추가한 코드와 필요한 이유")
cols = [("추가한 것", 560), ("없을 때 생기는 문제", 640), ("적은 곳", 528)]
RC_ = [("TestClient(app)", "서버를 켜고 curl로 확인해야 해요", "conftest.py의 client"), ("shop_test", "테스트가 shop_demo를 바꿔요", "conftest.py의 dsn"),
       ("dependency_overrides", "API가 shop_demo에 연결해요", "conftest.py의 client"), ("conn.rollback()", "두 번째 실행부터 실패해요", "conftest.py의 conn"),
       ("@pytest.fixture와 yield", "테스트마다 준비 코드를 복사해요", "conftest.py")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in RC_], 30, 100, attrs=STAGGER(1, 90), colors={(r, 0): TDB for r in range(len(RC_))}, mono_cols=(0,)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:800px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:32px;padding:0 36px">'
         + p(f"font-size:30px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + p(f"font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", "13강에서는 로그인을 추가해서 관리자만 상품을 고치고 지우게 해요. 오늘 만든 테스트를 다시 실행해 고칠 곳을 찾아요.") + '</div>')
W("recap", o, "오늘 추가한 코드에는 하나씩 이유가 있어요. 테스트가 shop_demo의 상품을 바꿔서 shop_test를 만들었고, API가 shop_test에 연결하게 하려고 dependency_overrides를 썼어요. 그래도 두 번째 실행이 실패해서 ROLLBACK을 추가했고, 준비와 정리 코드를 테스트마다 적지 않으려고 fixture로 묶었어요. 나중에 conftest.py를 다시 볼 때 가운데 열을 읽으면 각 코드가 왜 필요한지 떠올릴 수 있어요. 13강에서는 로그인을 추가해요. 지금은 주소만 알면 누구나 상품을 지울 수 있는데, 관리자만 지우도록 바꾸고 오늘 만든 테스트로 고칠 곳을 찾아요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "두 번째 실행부터 실패하는 테스트", "curls", "left"), ("PaperPlane", CLI, "TestClient로 요청 보내기", "tc_big", "tc_404"),
         ("Link", OR, "테스트용 데이터베이스에 연결하기", "mkdb", "still"), ("Activity", SRV, "테스트가 끝나면 ROLLBACK하기", "commit_when", "rb_see"),
         ("Settings", TDB, "fixture로 준비와 정리 묶기", "repeat", "conftest"), ("Check", SRV, "테스트 14개로 늘리기", "t_menus", "id_trap"),
         ("Search", RED, "자주 나는 오류", "e_name", "e_clear"), ("Star", TEAL, "실제 상황", "x_change", "limits")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 220 + (i % 4) * 160
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:132px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{page[a_]}–{page[b_]}쪽</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:{220 + 4 * 160 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 오류 해결 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트에서는 같은 테스트가 두 번째 실행에서 실패하는 것을 확인하고, 2파트에서는 TestClient가 서버 없이 요청을 보내는 방법을 봐요. 3파트에서 테스트용 데이터베이스에 연결하고, 4파트에서 테스트가 끝나면 ROLLBACK하게 만들어요. 5파트에서는 준비와 정리 코드를 fixture로 묶고, 6파트에서는 테스트를 14개로 늘려요. 7파트는 자주 나는 오류예요. 8파트에서는 동료가 고친 코드의 고장을 테스트로 찾고, 이 테스트로 확인할 수 없는 것도 정리해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T06:00:00Z"}, "lists": "js", "title": "API 테스트", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
