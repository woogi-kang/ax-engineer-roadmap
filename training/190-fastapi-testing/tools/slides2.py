# Slides of FastAPI 12강, part 5 to the end, then the order, the toc and deck.json. Run through gen.py.

# =====================================================================================================================
# Part 5: fixtures
# =====================================================================================================================
P5 = "5. fixture로 준비와 정리 묶기"
r1 = next(k for k, l in enumerate(ROLLS) if l.startswith("def test_read_products")) + 1
o = [sec("repeat")] + head(P5, "테스트마다 같은 준비와 정리를 다시 적고 있어요")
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
o.append(tag(96, e1.top + e1.h + 50, "준비 6줄이 똑같아요", TDB, 1, 32, lead=False))
o.append(tag(620, e1.top + e1.h + 50, "정리 2줄도 똑같아요", OR, 2, 32, lead=False))
yy = e1.top + e1.h + 110
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {RED};display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 40px">'
         + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{RED};white-space:nowrap", "assert가 틀리면")
         + p(f"font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", "함수가 그 줄에서 끝나요. 아래의 rollback()과 clear()는 실행되지 않고, 바꿔 끼운 것이 다음 테스트까지 남아요") + '</div>')
o.append(caption(yy + 190, "준비와 정리를 테스트 밖 한 곳에 두고, 실패해도 정리는 꼭 돌게 해야 해요", 4, size=33))
W("repeat", o, "되돌리기는 됐는데 코드가 불편해요. 확인하고 싶은 건 가운데 두세 줄인데, 준비 여섯 줄과 정리 두 줄을 테스트마다 다시 적었어요. 14개면 14번이에요. 더 큰 문제는 실패했을 때예요. assert가 틀리면 함수는 그 줄에서 끝나요. with 블록은 오류로 끝나면서 연결을 닫고 되돌리지만, 블록 밖의 clear는 실행되지 않아요. 바꿔 끼운 것이 그대로 남아서 다음 테스트가 닫힌 연결을 받을 수 있어요. 7파트에서 그 오류를 직접 봐요. pytest에는 준비와 정리를 맡기는 자리가 따로 있어요.")

o = [sec("fx_first")] + head(P5, "@pytest.fixture를 붙이면, 이름만 적어도 준비한 값을 받아요")
ed = SRC(96, 196, 1240, X.FIXTURE, "test_first.py", 8, None, fs=27)
o.append(ed.html())
o.append(ed.boxw(1, 0, "@pytest.fixture", lt(OR)))
o.append(ed.boxw(2, ed.find("def conn():"), "conn", lt(TDB)))
o.append(ed.boxw(2, ed.find("def test_four_products"), "conn", lt(TDB)))
i1, i2 = ed.find("def conn():"), ed.find("def test_four_products")
o.append(tag(1366, ed.cy(0), "준비 함수라는 표시", OR, 1, 28))
o.append(tag(1366, ed.cy(i2), "이름이 같은 fixture를 찾아 넣어요", TDB, 2, 28, w=458))
t = T(96, ed.top + ed.h + 24, 1240, last("fixture", 0), 27, "터미널 · shop-api", fade(4))
o.append(t.html())
o.append(tag(1366, ed.cy(ed.find("conn.rollback()")), "yield 아래가 정리예요", SRV, 3, 28))
o.append(why("테스트는 필요한 것의 이름만 적고, 여는 법과 치우는 법은 fixture 한 곳에서 고쳐요.", 5))
W("fx_first", o, "@pytest.fixture를 붙인 함수를 fixture라고 불러요. 테스트에 필요한 것을 준비해 주는 함수예요. 테스트의 매개변수에 conn이라고 적으면, pytest가 같은 이름의 fixture를 찾아 먼저 실행하고 그 값을 넣어 줘요. 우리가 conn()을 부르는 곳은 없어요. 19강의 parametrize에서도 매개변수 이름으로 값을 받았어요. 그때는 표에서, 이번에는 fixture에서 와요. test_four_products는 받은 연결로 상품을 세기만 하고, 여는 줄도 닫는 줄도 없어요. 파일 맨 위의 import 다섯 줄은 화면에서 뺐어요. 점 줄도 뺐어요." + REALT)

o = [sec("twin")] + head(P5, "fixture의 yield는 8강 get_conn의 yield와 같은 모양이에요")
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
TW = [("부르는 쪽", "FastAPI가 요청마다", "pytest가 테스트마다"), ("yield까지", "진짜 DB에 연결 열기", "연습용 DB에 연결 열기"),
      ("빌려 쓰는 쪽", "경로 함수", "테스트 함수"), ("yield 다음", "블록이 끝나며 COMMIT · 닫기", "ROLLBACK 하고, 블록이 끝나며 닫기")]
o.append(table(96, e1.top + e1.h + 30, 1728, cols, [[e(c) for c in r] for r in TW], 30, 84, attrs=STAGGER(2, 130),
               colors={(0, 1): SRV, (0, 2): CLI, (1, 1): DB, (1, 2): TDB, (3, 1): RED, (3, 2): SRV}))
o.append(caption(e1.top + e1.h + 30 + 72 + 4 * 84 + 26, "결과를 가르는 것은 마지막 줄이에요. 되돌리니까 표에 아무것도 안 남아요", 4, size=31))
W("twin", o, "yield는 8강에서 이미 써 본 모양이에요. 왼쪽 get_conn은 연결을 열고 yield로 빌려준 채 기다렸다가, 경로 함수가 끝나면 나머지를 돌아 COMMIT하고 닫았어요. 오른쪽 fixture도 똑같이 연결을 열고 yield로 빌려줘요. 빌려 가는 쪽이 경로 함수에서 테스트 함수로, 부르는 쪽이 FastAPI에서 pytest로 바뀌었을 뿐이에요. 정말 다른 곳은 yield 다음이에요. get_conn은 그대로 끝나서 COMMIT되고, fixture는 conn.rollback()을 먼저 불러요. 되돌린 뒤에는 COMMIT할 것이 없으니 표가 그대로예요. 테스트가 실패해도 pytest는 yield 다음 줄을 꼭 실행해요.")

o = [sec("fx_client")] + head(P5, "client fixture는 conn을 받아서, API에 끼워 넣어요")
ed = SRC(96, 196, 1100, X.CONFTEST, "conftest.py", 11, None, fs=25)
o.append(ed.html())
ic = ed.find("def client(conn)")
o.append(ed.boxw(1, ic, "conn", lt(TDB)))
o.append(ed.boxw(2, ed.find("app.dependency_overrides[get_conn]"), "app.dependency_overrides[get_conn] = get_test_conn", lt(OR)))
o.append(ed.boxw(3, ed.find("yield TestClient(app)"), "yield TestClient(app)", lt(CLI)))
o.append(ed.boxw(4, ed.find(".clear()"), "app.dependency_overrides.clear()", lt(OR)))
X0, CW_ = 1300, 524
for k, (tt, sub, c) in enumerate([("conn", "연결을 열어 빌려줘요", TDB), ("client", "그 연결을 get_conn 자리에 끼워요", CLI), ("test_create_product", "client로 요청을 보내요", SRV)]):
    o.append(nbox(X0, 210 + k * 230, CW_, 130, tt, c, sub, k + 1 if k else 1, fs=32))
    if k:
        o.append(arrow(X0 + CW_ / 2, 210 + (k - 1) * 230 + 140, X0 + CW_ / 2, 210 + k * 230 - 10, c, k + 1, 6, 20))
o.append(why("fixture도 다른 fixture를 이름으로 받아요. 연결은 conn 한 곳에서만 열고 닫아요.", 5))
W("fx_client", o, "fixture도 매개변수로 다른 fixture를 받을 수 있어요. client는 conn을 받아요. 그 연결을 return하는 get_test_conn을 만들어 get_conn 자리에 끼우고, TestClient를 yield로 빌려줘요. 테스트가 끝나면 clear로 바꿔 끼운 것을 빼요. 4파트의 준비 여섯 줄과 정리 두 줄이 이 두 함수로 옮겨 왔어요. 테스트는 client 하나만 매개변수에 적으면 돼요. 그러면 pytest가 client에 필요한 conn까지 알아서 먼저 준비해요.")

o = [sec("setup_show")] + head(P5, "정리는 준비의 반대 순서로, 실패해도 꼭 돌아요")
keep = ["SETUP", "TEARDOWN", "(fixtures used: client, conn)", "passed", "failed", "assert 201 == 200"]
t1 = T(96, 196, 1728, [r_ for r_ in py("setup_show", 0, keep, gap=None)], 27, "터미널 · shop-api")
o.append(t1.html())
i = t1.find("SETUP    F conn")
o.append(tag(t1.xs(i, t1.lines[i][1]) + 40, t1.y(i), "1. 연결 열기", lt(TDB), 1, 26))
i = t1.find("SETUP    F client")
o.append(tag(t1.xs(i, t1.lines[i][1]) + 40, t1.y(i), "2. 바꿔 끼우기", lt(CLI), 1, 26))
i = t1.find("TEARDOWN F client")
o.append(tag(t1.xs(i, t1.lines[i][1]) + 40, t1.y(i), "3. 바꿔 끼운 것 빼기", lt(CLI), 2, 26))
i = t1.find("TEARDOWN F conn")
o.append(tag(t1.xs(i, t1.lines[i][1]) + 40, t1.y(i), "4. ROLLBACK 하고 닫기", lt(TDB), 2, 26))
t2 = T(96, t1.top + t1.h + 26, 1728, [("dim" if r_[1].strip().startswith(("SETUP",)) else r_[0], r_[1]) for r_ in py("setup_show", 1, keep, gap=None) if not r_[1].startswith("FAILED")], 25, "기대값을 일부러 200으로 틀리게 적으면", fade(3))
o.append(t2.html())
i = t2.find("(fixtures used: client, conn)")
o.append(t2.box(3, i, "F", RED, pad=6, nth=t2.lines[i][1].count("F") - 1))
o.append(t2.mark(4, t2.find("TEARDOWN F client"), "TEARDOWN F client", SRV, 0, .5))
o.append(t2.mark(4, t2.find("TEARDOWN F conn"), "TEARDOWN F conn", SRV, 0, .5))
o.append(tag(t2.xs(t2.find("TEARDOWN F conn"), "        TEARDOWN F client") + 40, t2.y(t2.find("TEARDOWN F conn")), "실패해도 정리했어요", lt(SRV), 4, 26))
W("setup_show", o, "--setup-show를 붙이면 fixture가 언제 준비되고 정리되는지 보여 줘요. SETUP은 준비, TEARDOWN은 정리예요. conn을 먼저 준비하고 client를 준비한 다음 테스트를 돌려요. 정리는 반대로 client가 먼저, conn이 나중이에요. 연결을 먼저 닫아 버리면 그 연결을 쓰던 쪽이 곤란하니까요. 아래는 기대값 201을 일부러 200으로 바꿔 실패시킨 화면이에요. 테스트 줄 끝이 점 대신 F인데, 그 아래 TEARDOWN 두 줄은 그대로 있어요. 앞에서 걱정한 일, 실패하면 정리를 건너뛰는 일이 없어졌어요. TEARDOWN 앞뒤의 F 한 글자는 실패가 아니라 테스트 함수마다 한 번이라는 표시예요. 실패 화면의 가운데 줄은 줄였어요." + REALT)

o = [sec("conftest")] + head(P5, "conftest.py에 두면, 여러 테스트 파일이 import 없이 함께 써요")
o.append(f'<div style="position:absolute;left:96px;top:210px;width:640px;height:560px;box-sizing:border-box;border-radius:16px;background:#181818;padding:28px 0">'
         + p(f"padding:0 32px 14px;font-size:22px;font-weight:700;letter-spacing:1px;color:#BBBBBB", "SHOP-API")
         + "".join(f'<div style="height:62px;padding:0 32px;display:flex;align-items:center;background:{bg}">' + p(f"font-family:{MONO};font-size:29px;font-weight:{700 if c != '#8B949E' else 400};color:{c}", nm) + '</div>'
                   for nm, c, bg in [("main.py", "#8B949E", "none"), ("products.py  orders.py", "#8B949E", "none"), ("db.py  models.py", "#8B949E", "none"), ("settings.py  .env", "#8B949E", "none"),
                                     ("conftest.py", lt(OR), "rgba(178,106,0,.28)"), ("test_products.py", lt(CLI), "rgba(36,89,201,.25)"), ("test_orders.py", lt(CLI), "rgba(36,89,201,.25)")]) + '</div>')
o.append(nbox(880, 230, 944, 150, "conftest.py", OR, "fixture conn, client", 1, fs=38))
o.append(nbox(880, 560, 450, 150, "test_products.py", CLI, "def test_read_products(client):", 2, fs=34))
o.append(nbox(1374, 560, 450, 150, "test_orders.py", CLI, "def test_create_order(client):", 2, fs=34))
o.append(arrow(1105, 392, 1105, 548, OR, 2, 6, 20)); o.append(arrow(1599, 392, 1599, 548, OR, 2, 6, 20))
o.append(label(1352, 470, "pytest가 이름으로 찾아 넣어요", OR, 2, 28, mono=False))
o.append(caption(820, "파일 이름은 conftest.py 그대로여야 해요. 다른 이름이면 pytest가 fixture를 못 찾아요", 3, size=32))
o.append(why("테스트 파일마다 fixture를 복사하면, 데이터베이스 이름 하나를 바꿀 때 파일을 다 고쳐야 해요.", 4))
W("conftest", o, "fixture 두 개를 conftest.py라는 파일에 옮겨요. pytest는 이 이름의 파일을 테스트보다 먼저 읽고, 같은 폴더의 모든 테스트 파일에 그 안의 fixture를 빌려줘요. from conftest import client를 적지 않아요. 연습하던 test_first.py는 이제 지워요. 그대로 두면 pytest가 그 파일도 찾아서 돌려요. API 파일 여섯 개는 오늘 한 글자도 안 바뀌었어요. 폴더에는 이 밖에 shop.sql, pyproject.toml, uv.lock도 있어요.")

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
o = [sec("t_products")] + head(P6, "상품 테스트: 맞는 요청과 막아야 할 요청을 함께 적어요")
a, t = one_col(X.T_PRODUCTS, "test_products.py", next(k for k, l in enumerate(tm) if l.startswith("def test_read_products_max_price")) + 1, 21, 1)
b = a
o += [a.html(), t.html()]
o.append(a.tint(1, a.find("maxPrice=4800"), 1, OR, .35))
o.append(b.tint(2, b.find("new_id = "), 2, TDB, .35))
o.append(b.tint(3, b.find("@pytest.mark.parametrize"), 1, RED, .35))
o.append(t.box(4, 1, "7 passed", SRV))
o.append(tag(1366, a.cy(a.find("maxPrice=4800")), "딱 가위 값이에요. “이하”가 맞는지 봐요", OR, 1, 25, w=470))
o.append(tag(1366, a.cy(a.find("new_id = ")), "받은 번호로 다시 물어요", TDB, 2, 27))
o.append(tag(1366, a.cy(a.find("@pytest.mark.parametrize")), "값마다 한 번씩, 세 번 돌려요", RED, 3, 27) if a.cy(a.find("@pytest.mark.parametrize")) < t.top - 30 else "")
W("t_products", o, "test_products.py에서 네 테스트를 봐요. 맨 위의 import pytest와 상품이 네 개인지 보는 test_read_products는 화면에서 뺐고, 전체 코드는 해설에 있어요. 매개변수에 client만 적으니 테스트마다 몇 줄이면 돼요. maxPrice는 가위 값과 똑같은 4800으로 골랐어요. 19강에서 배운 경계 값이에요. 5000쯤으로 넣으면 이하를 미만으로 잘못 적어도 티가 안 나요. test_create_product는 등록하고 받은 번호로 다시 조회해서, 정말 들어갔는지까지 봐요. 가격이 0, 음수, 글자일 때는 parametrize로 세 번 돌려요. 셋 다 422여야 맞아요. 테스트 함수는 다섯 개인데 parametrize가 세 번이라 7 passed예요. 점 줄은 뺐어요." + REALT)

to = X.T_ORDERS.split("\n")
o = [sec("t_orders")] + head(P6, "주문 테스트: 거절한 주문이 표에 안 남았는지도 봐요")
a, t = one_col(X.T_ORDERS, "test_orders.py", next(k for k, l in enumerate(to) if l.startswith("def test_sold_out")) + 1, 24, 2)
b = a
o += [a.html(), t.html()]
o.append(a.tint(1, a.find('client.get("/orders").json() == []'), 1, OR, .35))
o.append(b.tint(2, b.find("@pytest.mark.parametrize"), 1, TDB, .35))
o.append(b.tint(3, b.find('client.post("/orders", json={"productId": 1})'), 2, RED, .30))
o.append(t.box(4, 1, "7 passed", SRV))
o.append(tag(1366, a.cy(a.find('client.get("/orders").json() == []')), "거절한 주문이 안 남았어요", OR, 1, 27))
o.append(tag(1366, a.cy(a.find("@pytest.mark.parametrize")), "1과 10의 양쪽 경계예요", TDB, 2, 27))
o.append(caption(a.top + a.h + 34, "상품을 지우는 테스트는 주문부터 넣어요. 앞 테스트가 남긴 것에 기대지 않아요", 3, size=30))
W("t_orders", o, "test_orders.py에서 세 테스트를 봐요. 주문 하나를 넣는 test_create_order는 화면에서 뺐고, 전체 코드는 해설에 있어요. 품절인 볼펜은 400과 품절이에요라는 문장을 확인하고, 주문 목록이 빈 리스트인지도 봐요. 거절했다고 답해 놓고 표에는 넣어 버리는 고장을 잡으려고요. 연습용 주문 표가 테스트마다 비어 있어서 빈 리스트와 견줄 수 있어요. 수량은 parametrize로 0, 1, 10, 11을 넣어요. 5강에서 정한 1 이상 10 이하의 양쪽 경계예요. 맨 아래는 8강에서 본 일이에요. 주문이 있는 상품을 지우면 400이에요. 주문부터 하나 넣고 지워야 이 상황이 만들어져요. 테스트 하나가 준비, 요청, 확인을 다 하고, 앞 테스트가 남긴 것에 기대지 않아요. 점 줄은 뺐어요." + REALT)

o = [sec("all14")] + head(P6, "14개가 모두 통과하고, 두 데이터베이스는 그대로예요")
rows = [("cmd", run_of("final", 3)[0])] + [("ok", re.sub(r"\s+\[\s*\d+%\]$", "", l)) for l in run_of("final", 3)[1] if " PASSED" in l] + [("ok", run_of("final", 3)[1][-1])]
t = T(96, 196, 1110, rows, 26, "터미널 · shop-api")
o.append(t.html())
i = t.find("ube44")
o.append(t.mark(1, i, "\\ube44\\uc2f8\\uc694", OR, 0, .5))
o.append(tag(t.xs(i, t.lines[i][1]) + 16, t.y(i), '"비싸요"', lt(OR), 1, 24))
tt = T(1240, 196, 584, last("final", 4) + last("final", 5), 28, "다시, 또 다시", fade(2))
o.append(tt.html())
yy = tt.top + tt.h + 50
o.append(cyl(1250, yy, 260, 200, "shop_demo", DB, "상품 4줄", fade(3))); o.append(cyl(1554, yy, 260, 200, "shop_test", TDB, "상품 4줄", fade(3)))
o.append(caption(yy + 240, "몇 번을 돌려도 두 곳 모두 네 줄이에요", 3, size=30, x=1240, w=584))
o.append(caption(t.top + t.h + 34, "이제 코드를 고치면 uv run pytest 한 번만 쳐요", 4, size=34))
W("all14", o, "-v를 붙이면 테스트 이름이 한 줄씩 나와요. 상품 7개, 주문 7개, 합쳐서 14개예요. parametrize로 돌린 것은 대괄호 안에 넣은 값이 붙어요. 가운데 역슬래시 u로 시작하는 글자는 한글 비싸요예요. pytest가 테스트 이름의 한글을 이렇게 바꿔 적어요. 고장이 아니에요. 두 번 더 돌려도 14 passed이고, psql로 세어 보면 shop_demo도 shop_test도 상품이 네 줄이에요. curl 네 번을 눈으로 읽던 일이 명령 한 줄이 됐어요. 진행률 표시와 맨 위 안내 줄은 줄였어요." + REALT + PSQLN)

o = [sec("id_trap")] + head(P6, "번호를 5라고 적으면, 다음에 돌릴 때 깨져요")
IDT = X.ID_TRAP.rstrip("\n").split("\n")
k0 = next(k for k, l in enumerate(IDT) if l.startswith("def test_create_product")) + 1
ed = SRC(96, 196, 1728, X.ID_TRAP, "test_products.py", k0, k0 + 3, fs=28)
o.append(ed.html())
o.append(ed.boxw(1, 3, '== 5', RED))
t = T(96, ed.top + ed.h + 24, 1728, last("id_trap", 0) + [r_ for r_ in py("id_trap", 1, ["E       assert", "1 failed"], gap=None)], 27, "터미널 · shop-api", fade(2))
o.append(t.html())
o.append(t.box(2, t.find("assert 6 == 5"), "6 == 5", RED, pad=6))
o.append(tag(t.xs(t.find("assert 6 == 5"), "E       assert 6 == 5") + 40, t.y(t.find("assert 6 == 5")), "줄은 되돌아가도, 써 버린 번호 5는 돌아오지 않아요", lt(RED), 2, 27))
ef = SRC(96, t.top + t.h + 24, 1728, X.T_PRODUCTS, "test_products.py", k0 + 3, k0 + 4, fs=28, attrs=fade(3))
o.append(ef.html())
o.append(ef.tint(3, 0, 2, SRV, .30))
o.append(caption(ef.top + ef.h + 30, "고치기: 받은 번호를 변수에 담아 그 번호로 물어봐요. 몇 번이든 상관없어요", 4, SRV, 32))
W("id_trap", o, "상품이 네 개니까 새 상품은 5번일 거라고 적고 싶어요. 첫 번째는 정말 통과해요. 그런데 두 번째는 6 == 5로 실패해요. 8강에서 본 일이에요. ROLLBACK하면 넣은 줄은 사라지지만, IDENTITY가 써 버린 번호는 돌아오지 않아요. 그래서 다음 지우개는 6번이에요. 번호처럼 돌릴 때마다 달라지는 값은 숫자로 적지 말고, 답에서 받은 new_id를 써요. 시각도 같은 까닭으로 딱 맞는 값을 적지 않아요. 점 줄과 실패 화면 일부는 뺐어요." + REALT)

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


err("e_name", "매개변수에 client를 안 적으면 NameError", SRC(96, 196, 1728, X.NO_ARG, "test_products.py", 4, 7, fs=34), (0, "()"),
    py("e_name", 0, [">  ", "^^^^", "E       NameError", "FAILED", "1 failed"], gap=None), "NameError: name 'client' is not defined", "def test_read_products(client):처럼 받을 fixture의 이름을 적어요",
    "conftest.py에 client가 있는데도 이름을 모른다고 해요. fixture는 매개변수에 적은 테스트에만 들어가요. 1파트에서는 파일 맨 위에 client = TestClient(app)이 있어서 그냥 쓸 수 있었는데, 지금은 그 줄이 없어요. 괄호 안에 client를 적으면 돼요." + REALT)
rows = py("e_typo", 0, ["ERROR at setup", "def test_read_products", "E       fixture", "available fixtures", "1 error"], gap=None)
rows = [(k, (l[:98] + " …") if "available fixtures" in l else l) for k, l in rows]
err("e_typo", "이름이 틀리면 fixture 'clinet' not found", SRC(96, 196, 1728, X.TYPO, "test_products.py", 4, 7, fs=34), (0, "clinet"),
    rows, "fixture 'clinet' not found", "available fixtures에서 맞는 이름 client를 찾아 고쳐 적어요",
    "이번에는 이름을 적었는데 철자가 틀렸어요. client를 clinet으로 적었어요. pytest는 매개변수 이름으로 fixture를 찾으니, 같은 이름이 없으면 테스트를 시작하지도 못해요. 그래서 1 failed가 아니라 1 error예요. F는 확인해 보니 틀렸다는 말이고, E는 준비하다가 막혔다는 말이에요. 그 아래 available fixtures 줄에 쓸 수 있는 이름이 다 나와요. 뒤쪽에 client와 conn이 있어요. conftest.py의 파일 이름을 틀렸을 때도 같은 문구가 나와요. 긴 이름 목록은 뒤를 줄였어요." + REALT)
rows = [("cmd", UT)] + [("err", l.strip()) for l in run_of("e_nodb", 0)[1] if l.startswith("E           psycopg.OperationalError")][:1] + [("dim", "(다른 테스트 13개도 같은 줄이에요)"), ("err", run_of("e_nodb", 0)[1][-1])]
o_db = Ed(96, 196, 1728, X.CONFTEST.split("\n")[c0 - 1:c0 + 2], "conftest.py", 32, c0, None, "", folder="shop-api", lang="PY")
err("e_nodb", "shop_test를 만들지 않으면 14개가 모두 준비에서 막혀요", o_db, (1, '"dbname=shop_test"'), rows, 'database "shop_test" does not exist',
    "CREATE DATABASE shop_test를 치고, 그 데이터베이스에 shop.sql도 넣어요",
    "14 errors가 나오면 놀라기 쉬운데 원인은 하나예요. 모든 테스트가 conn을 받고, conn이 연결을 못 열었어요. OperationalError 줄 끝에서 까닭을 읽어요. 데이터베이스 shop_test가 없다는 말이에요. 컨테이너를 새로 만들었을 때 자주 나요. 만들기만 하고 shop.sql을 안 넣으면 8강에서 본 UndefinedTable로 바뀌어요. Connection refused라면 my-pg가 꺼진 거예요. 모두 한꺼번에 막히면 테스트를 하나씩 보지 말고 fixture부터 봐요. localhost의 주소마다 적힌 아래 줄은 줄였어요." + REALT, fs=25, min_fs=25)

nc = X.NO_CLEAR.rstrip("\n").split("\n")
o = [sec("e_clear")] + head(P7, "clear()를 빼먹으면, 다음 테스트가 닫힌 연결을 받아요")
q0 = next(k for k, l in enumerate(nc) if l.startswith("def client")) + 1
e1 = SRC(96, 196, 850, X.NO_CLEAR, "conftest.py", q0 - 1, None, fs=25)
e2 = SRC(974, 196, 850, X.REAL, "test_real.py", 6, None, fs=25)
e1.fs = e2.fs = min(e1.fs, e2.fs)
e1.h = e2.h = max(e1.h, e2.h)
o += [e1.html(), e2.html()]
o.append(tag(e1.end(len(e1.lines) - 1) + 30, e1.cy(len(e1.lines) - 1), "뒤에 clear()가 없어요", lt(RED), 1, 25))
o.append(e2.under(2, 1, "TestClient(app)", lt(SRV)))
rows = last("e_clear", 1)
rows = [("cmd", UT)] + [("err", l.strip()) for l in run_of("e_clear", 1)[1] if l.startswith("E           psycopg.OperationalError")] + [("err", l) for l in run_of("e_clear", 1)[1] if l.startswith("FAILED")] + [("err", run_of("e_clear", 1)[1][-1])]
t = T(96, e1.top + e1.h + 28, 1728, rows, 28, "터미널 · shop-api", fade(3))
o.append(t.html())
o.append(t.box(4, t.find("connection is closed"), "the connection is closed", RED))
o.append(p(f"position:absolute;left:96px;top:{t.top + t.h + 30:.0f}px;width:1728px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all", "앞 테스트의 연결은 이미 닫혔는데, get_conn 자리에는 그 연결을 건네는 함수가 남아 있어요", rise(4)))
o.append(fixline(t.top + t.h + 86, "yield 다음에 app.dependency_overrides.clear()를 적어요", 5))
W("e_clear", o, "test_real.py는 fixture 없이 TestClient를 직접 만들어 진짜 get_conn으로 상품을 읽는 테스트예요. 혼자 돌리면 통과하는데 전부 돌리면 실패해요. 문구는 8강에서 본 the connection is closed예요. client fixture에 clear가 없어서, 앞 테스트가 끼운 get_test_conn이 딕셔너리에 그대로 남았어요. 그 함수가 건네는 연결은 fixture가 이미 닫았고요. 혼자 돌리면 되고 함께 돌리면 안 되는 테스트가 있으면, 앞 테스트가 무엇을 남겼는지 찾아요. TestClient는 서버 안에서 난 오류를 500으로 바꾸지 않고 그대로 보여 줘서, 까닭을 바로 읽을 수 있어요. 실패 화면은 필요한 줄만 옮겼어요." + REALT)

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
P8 = "8. 실제 상황"
o = [sec("x_change")] + head(P8, "동료가 코드 두 곳을 정리했어요. curl로는 멀쩡해 보여요")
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
t = T(96, e2.top + e2.h + 24, 1728, rows, 26, "터미널 · 고객", fade(3))
o.append(t.html())
o.append(caption(t.top + t.h + 34, "4900원 이하 상품도, 스프링노트 주문도 잘 돼요. 이대로 합쳐도 될까요?", 4, size=34))
W("x_change", o, "동료가, 아니면 AI가 코드를 정리했다고 해 봐요. products.py에서는 가격으로 거르는 줄을, orders.py에서는 비슷해 보이는 if 두 개를 하나로 합쳤어요. 서버를 켜고 curl로 두 가지를 보내 보니 둘 다 잘 와요. 4900원 이하 상품은 스프링노트와 가위, 스프링노트 주문은 201이에요. 코드를 유심히 보면 이상한 곳이 두 군데 있어요. 찾을 시간을 잠깐 준 다음 테스트를 돌려요." + REALC)

o = [sec("x_red")] + head(P8, "테스트를 돌리면 1초도 안 걸려 두 곳을 짚어 줘요")
o_red = run_of("x_change", 3)[1]
E_ = lambda s: next(l for l in o_red if s in l)
rows = [("cmd", UT), ("dim", "__ test_read_products_max_price __"), ("cmd0", E_('>       assert names')), ("err", E_("E       AssertionError: assert ['스프링노트']")), ("err", E_("Right contains one more")),
        ("dim", "__ test_sold_out_is_400 __"), ("cmd0", E_('>       assert res.json()["detail"]')), ("err", E_("E         - 볼펜은")), ("err", E_("E         + 2번")), ("err", o_red[-1])]
t = T(96, 196, 1728, rows, 28, "터미널 · shop-api")
o.append(t.html())
o.append(t.box(1, t.find("Right contains one more"), "'가위'", RED))
o.append(tag(t.xs(4, t.lines[4][1]) + 40, t.y(4), "딱 4800원인 가위가 빠졌어요: <= 가 < 로", lt(OR), 1, 27))
o.append(t.box(2, 8, "2번 상품은 없어요", RED))
o.append(tag(t.xs(8, t.lines[8][1]) + 40, t.y(8), "품절인데 없다고 답해요: 400인 것만 봤다면 놓쳐요", lt(OR), 2, 27))
o.append(t.box(3, 9, "2 failed, 12 passed", RED))
o.append(caption(t.top + t.h + 40, "마이너스 줄이 테스트에 적은 문장, 플러스 줄이 API가 보낸 문장이에요", 4, size=33))
W("x_red", o, "2 failed, 12 passed예요. 첫 번째는 maxPrice 테스트예요. 오른쪽에 가위가 하나 더 있다는 말이니, API가 가위를 빠뜨렸어요. 가위는 딱 4800원이에요. 이하가 미만으로 바뀌었어요. curl로는 4900을 넣어서 몰랐어요. 두 번째는 품절 테스트예요. 상태 코드 400은 그대로인데 문장이 달라요. 고객은 있는 상품을 없다고 들어요. if 두 개를 합치면서 까닭 두 가지가 한 문장이 됐어요. 테스트에 detail까지 적어 둔 덕에 잡혔어요. 화면은 실패 두 개에서 볼 줄만 옮겼고, 테스트 이름 줄의 밑줄은 짧게 줄였어요." + REALT)

o = [sec("x_fix")] + head(P8, "하나 고치고 돌리고, 또 하나 고치고 돌려요")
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
o.append(caption(y_, "숫자가 2에서 1로, 1에서 0으로 줄어요. 방금 고친 것이 맞았는지 바로 알아요", 3, size=33))
o.append(caption(y_ + 70, "이때 고치는 것은 API예요. 테스트의 기대값을 바꿔서 통과시키면 고장이 약속이 돼요", 4, SUB, 30))
W("x_fix", o, "한꺼번에 고치지 않고 하나씩 고치며 돌려요. <를 <=로 되돌리면 1 failed로 줄고, if를 다시 둘로 나누면 14 passed예요. 실패가 줄어드는 것을 보면 방금 고친 것이 맞았다는 걸 알 수 있어요. 19강에서 말한 것처럼 약속을 보고 누가 틀렸는지 정해요. 4800원 이하와 볼펜 상품은 품절이에요가 쇼핑몰의 약속이니, 이번에는 API가 틀렸어요. 통과시키려고 테스트를 고치면 안 돼요. AI에게 고쳐 달라고 했을 때도 테스트 파일이 바뀌었는지 먼저 봐요. 점 줄은 뺐어요." + REALT)

o = [sec("x_put")] + head(P8, "14개가 초록인데 고장 났어요. 적지 않은 것은 몰라요")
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
W("x_put", o, "관리자가 필통 값을 고쳤더니 상품이 전부 필통이 됐다고 해요. 그런데 테스트는 14개 모두 통과예요. 상품을 바꾸는 PUT 테스트를 적은 적이 없어서예요. 초록 화면은 적어 둔 것이 맞다는 뜻일 뿐이에요. 이럴 때는 고치기 전에 그 고장을 잡는 테스트부터 적어요. 필통을 바꾼 다음 상품 이름 네 개가 그대로인지 봐요. 실행하면 필통 네 개로 실패해요. 고장을 다시 만들어 냈으니 WHERE를 되돌리고, 통과하는지 봐요. 연습용 데이터베이스라 상품이 전부 필통이 돼도 괜찮아요. 이 테스트를 남겨 두면 같은 고장이 다시 와도 바로 알아요. UPDATE에서 WHERE가 빠지면 표의 모든 줄이 바뀌는 것은 SQL 과목에서 봤어요." + REALT)

o = [sec("x_commit")] + head(P8, "진짜 get_conn이 고장 나도 14개는 모두 통과해요")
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
t = T(96, ed.top + ed.h + 30, 1728, rows, 28, "서버를 켜고 · 터미널 · 고객", fade(3))
o.append(t.html())
o.append(t.mark(3, 1, '"id":5', SRV, 0, .5) if '"id":5' in t.lines[1][1] else "")
i = t.find("5번 상품은")
o.append(t.box(4, i, "5번 상품은 없어요", RED))
o.append(tag(t.xs(i, t.lines[i][1]) + 40, t.y(i), "방금 등록했는데 사라졌어요", lt(RED), 4, 28))
o.append(caption(t.top + t.h + 40, "테스트는 get_conn을 바꿔 끼웠으니 이 함수를 한 번도 부르지 않았어요", 5, size=34))
W("x_commit", o, "이번에는 테스트가 볼 수 없는 고장이에요. db.py의 get_conn에서 with를 빼고 열고 닫기만 적었어요. psycopg의 with 블록은 끝날 때 COMMIT해 줬는데, close만 하면 COMMIT하지 않아요. 테스트는 14개 모두 통과예요. 서버를 켜고 지우개를 등록하면 201과 5번이 오고, 바로 5번을 물으면 없대요. 등록이 저장되지 않았어요. 테스트가 잘못된 게 아니에요. dependency_overrides로 get_conn을 바꿔 끼웠으니, 진짜 get_conn은 테스트하는 동안 한 번도 불리지 않아요. 바꿔 끼운 것은 확인할 수 없어요. 점 줄은 뺐어요." + REALT)

o = [sec("limits")] + head(P8, "이 방식으로 확인하지 못하는 것은 따로 봐요")
cols = [("확인하지 못하는 것", 560), ("왜 못 보나요", 640), ("이렇게 봐요", 528)]
LM = [("진짜 get_conn의 연결과 COMMIT", "테스트용 연결로 바꿔 끼웠어요", "서버를 켜고, 등록한 뒤 다시 조회"),
      ("9강의 CORS", "브라우저가 막는 일이고, 적은 테스트도 없어요", "화면을 열고 Console 보기"),
      ("여러 고객이 동시에 보내는 요청", "요청을 하나씩, 한 연결로 보내요", "오늘은 못 봐요"),
      ("데이터베이스 오류 뒤의 다음 요청", "한 연결이라, 실패한 트랜잭션이 이어져요", "그 요청은 새 테스트로 나누기")]
o.append(table(96, 210, 1728, cols, [[e(c) for c in r] for r in LM], 29, 128, attrs=STAGGER(1, 130), colors={(r, 0): RED for r in range(4)}))
o.append(caption(850, "배포하기 전에는 pytest를 돌리고, 서버도 한 번 켜서 등록하고 조회해 봐요", 2, size=34))
W("limits", o, "14개가 통과해도 이 네 가지는 모르는 거예요. 첫째는 방금 본 진짜 get_conn이에요. 서버를 켜고 하나 등록한 다음 다시 조회하면 알 수 있어요. 둘째, CORS는 브라우저가 응답을 막는 일이라 9강처럼 화면을 열어 봐야 해요. 셋째, 여러 고객이 동시에 보내는 상황은 요청을 하나씩 보내는 이 테스트로는 만들 수 없어요. 넷째는 조심할 점이에요. 진짜 서버는 요청마다 새 연결을 쓰지만 테스트는 한 연결을 이어 써요. 주문이 있는 상품을 지워 데이터베이스 오류가 난 다음, 같은 테스트에서 또 요청을 보내면 InFailedSqlTransaction이 나요. 앞에서 실패한 트랜잭션이 아직 안 끝나서예요. 그래서 test_ordered_product_cannot_be_deleted는 400을 확인하고 바로 끝나요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "막힐 때 보는 표")
cols = [("화면에 나온 것", 640), ("원인", 540), ("해결", 548)]
TRB = [("두 번째부터 assert 5 == 4", "넣은 줄이 표에 남았어요", "conn fixture의 rollback() 확인"),
       ("assert 6 == 5 (id)", "써 버린 번호는 안 돌아와요", "답에서 받은 new_id 쓰기"),
       ("NameError: name 'client' …", "매개변수에 안 적었어요", "def test_…(client):"),
       ("fixture 'clinet' not found", "이름이나 conftest.py 철자가 틀려요", "available fixtures에서 찾기"),
       ('database "shop_test" does not exist', "연습용 DB가 없어요", "CREATE DATABASE, shop.sql 넣기"),
       ("the connection is closed", "바꿔 끼운 것이 남았어요", "yield 다음에 clear()"),
       ("InFailedSqlTransaction", "DB 오류 뒤에 또 요청했어요", "테스트를 둘로 나누기")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 25, 96, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0,)))
W("trouble", o, "오늘 만난 문구를 한 표에 모았어요. 화면이 길면 맨 아래 요약 줄의 failed와 error부터 구별해요. failed는 확인한 값이 틀린 것이고, error는 fixture가 준비하다가 막힌 거예요. 그다음 E로 시작하는 줄을 찾아 표와 견줘요.")

o = [sec("recap")] + head(PW, "하나씩 더한 까닭을 기억해요")
cols = [("더한 것", 560), ("이것이 없으면", 640), ("어디에 있나요", 528)]
RC_ = [("TestClient(app)", "서버를 켜고 curl을 눈으로 읽어요", "conftest.py의 client"), ("shop_test", "테스트가 진짜 상품을 바꿔요", "conftest.py의 dsn"),
       ("dependency_overrides", "API가 진짜 DB에 연결해요", "conftest.py의 client"), ("conn.rollback()", "두 번째부터 실패해요", "conftest.py의 conn"),
       ("@pytest.fixture와 yield", "준비를 복사하고 정리를 빠뜨려요", "conftest.py")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in RC_], 30, 100, attrs=STAGGER(1, 90), colors={(r, 0): TDB for r in range(len(RC_))}, mono_cols=(0,)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:800px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:32px;padding:0 36px">'
         + p(f"font-size:30px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + p(f"font-size:30px;line-height:1.45;color:{INK};word-break:keep-all", "13강에서는 상품을 고치고 지우는 일을 관리자만 하게 로그인을 붙여요. 오늘 만든 테스트를 그대로 돌리면 어디가 달라졌는지 바로 보여요.") + '</div>')
W("recap", o, "오늘은 한 번에 다 만들지 않고, 막힐 때마다 하나씩 더했어요. 진짜 상품이 바뀌어서 shop_test를 만들었고, API가 그쪽을 보게 하려고 dependency_overrides를 썼어요. 그래도 두 번째에 실패해서 ROLLBACK을 더했고, 준비와 정리를 반복하지 않으려고 fixture로 묶었어요. conftest.py가 낯설어지면 가운데 칸을 다시 읽어요. 다음 13강에서는 로그인을 붙여요. 지금은 누구나 상품을 지울 수 있는데, 관리자만 할 수 있게 막아요. 오늘 만든 테스트가 거기서 고칠 곳을 알려 줘요.")

# ---------- order and toc ----------
PARTS = [("Warning", RED, "두 번 돌리면 깨지는 테스트", "curls", "left"), ("PaperPlane", CLI, "TestClient로 요청 보내기", "tc_big", "tc_404"),
         ("Link", OR, "연습용 데이터베이스로 바꿔 끼우기", "mkdb", "still"), ("Activity", SRV, "끝나면 ROLLBACK", "commit_when", "rb_see"),
         ("Settings", TDB, "fixture로 준비와 정리 묶기", "repeat", "conftest"), ("Check", SRV, "테스트 14개로 늘리기", "t_products", "id_trap"),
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
t.append(f'<p style="position:absolute;left:96px;top:{220 + 4 * 160 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page["trouble"]}–{page["recap"]}쪽은 막힐 때 보는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("테스트가 막힐 때마다 필요한 것을 하나씩 더해요. 1파트는 같은 테스트를 두 번 돌리면 실패하는 장면이고, 2파트는 서버 없이 요청을 보내는 TestClient예요. 3파트에서 연습용 데이터베이스로 바꿔 끼우고, 4파트에서 끝나면 ROLLBACK하게 만들어요. 5파트는 그 준비와 정리를 fixture로 묶고, 6파트는 테스트를 14개로 늘려요. 7파트는 자주 나는 오류, 8파트는 동료가 고친 코드에서 고장을 찾는 장면과 이 테스트가 못 보는 것이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-23T06:00:00Z"}, "lists": "js", "title": "API 테스트", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
