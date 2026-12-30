# Slides of FastAPI 8강, part 5 to the end, then the order, the toc and deck.json. Run through gen.py.
FSTR = CODE["fstring"].rstrip("\n").split("\n")
TXC = CODE["tx"].rstrip("\n").split("\n")
NOFK = CODE["nofk"].rstrip("\n").split("\n")
P2SC = json.load(open(os.path.join(HERE, "..", "..", "130-http-rest", "tools", "out", "res.json")))["scenes"]   # 2강's real outputs


def ln(code, start):
    """Line number (from 1) of the first line that starts with start."""
    return next(k for k, l in enumerate(code) if l.startswith(start)) + 1


# =====================================================================================================================
# Part 5: every route function in SQL
# =====================================================================================================================
P5 = "5. 함수마다 SQL로 바꾸기"
o = [sec("read")] + head(P5, "read_products: 리스트 대신 SELECT 결과를 반환해요")
a1, b1 = fn_range(S135, "def read_products")
e1 = PYED(96, 196, 1728, S135, a1, b1, 23)
e1.fname = "main.py (7강)"
o.append(e1.html().replace('<div style="position:absolute', f'<div style="opacity:.8;position:absolute', 1))
a2, b2 = fn_range(S136, "def read_products")
e2 = PYED(96, e1.top + e1.h + 22, 1728, S136, a2, b2, 23, attrs=rise(1))
o.append(e2.html())
o.append(e1.boxw(1, 3, "return products", lt(GRAY)))
o.append(e2.under(2, 3, 'conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id")', DB))
o.append(e2.under(3, 3, ".fetchall()", CONN))
o.append(tag(e2.end(3) + 24, e2.cy(3), "모든 행을 리스트로", lt(CONN), 3, 22))
cc, co, _ = cmdout("final", "curl localhost:8000/products", 0)
tc = T(96, e2.top + e2.h + 22, 1728, [("cmd", cc), ("out", co)], 21, "요청을 보내는 터미널", fade(4))
o.append(tc.html())
o.append(caption(tc.top + tc.h + 18, "응답은 7강과 글자 하나까지 같아요", 5, SUB, 26))
W("read", o, "위는 7강의 read_products, 아래는 오늘 바꾼 코드예요. 리스트 products를 반환하는 대신 conn.execute로 SELECT를 실행하고 fetchall()로 결과를 받아요. fetchall()은 결과의 모든 행을 리스트로 반환하고, dict_row를 지정했으니 각 행은 딕셔너리예요. FastAPI에 넘기는 값의 모양이 7강과 같아서 응답도 글자 하나까지 같아요. 테이블은 행의 순서를 보장하지 않기 때문에 ORDER BY id를 붙였어요. PRODUCT_COLS는 다음 장에서 설명해요.")

# PRODUCT_COLS and the double quotes
o = [sec("cols")] + head(P5, 'AS "soldOut"으로 열 이름을 JSON 이름에 맞추기')
ec = PYED(96, 196, 1728, S136, 8, 9, 32)
o.append(ec.html())
o.append(ec.under(1, 0, 'sold_out AS "soldOut"', OR))
o.append(ec.under(1, 1, 'product_id AS "productId"', OR))
Lq = SC["load"]
nq, wq = Lq[6], Lq[7]
t1 = T(96, ec.top + ec.h + 40, 840, [("cmd", nq["cmd"])] + kinds(clean(nq["out"])), 22, "따옴표 없이", fade(2))
t2 = T(984, ec.top + ec.h + 40, 840, [("cmd", wq["cmd"])] + kinds(clean(wq["out"])), 22, "큰따옴표로 감싸면", fade(3))
o.append(t1.html())
o.append(t2.html())
i1 = t1.find("soldout")
i2 = t2.find("soldOut", 1)
o.append(t1.box(2, i1, "soldout", RED))
o.append(t2.box(3, i2, "soldOut", SRV))
em = PYED(96, max(t1.top + t1.h, t2.top + t2.h) + 26, 840, S136, 25, 29, 22, attrs=fade(4))
o.append(em.html())
o.append(em.boxw(4, 4, "soldOut", SRV))
o.append(tag(984, em.top + 70, "응답 모델 Product의 필드와 대소문자까지 같아야 해요", SRV, 4, 28, lead=False, w=840))
o.append(why("열 이름은 우리가 코드에 적은 글자예요. 요청으로 바꿀 수 없어서 f-string에 넣어도 안전해요.", 5))
W("cols", o, "PRODUCT_COLS는 SELECT할 열 목록을 적어 둔 상수예요. sold_out AS \"soldOut\"은 sold_out 열을 soldOut이라는 이름으로 가져오라는 뜻이에요. 그러면 dict_row가 만드는 딕셔너리의 키도 soldOut이 되어 응답 모델 Product의 필드와 맞아요. 큰따옴표를 빼면 PostgreSQL이 이름을 소문자로 바꿔요. 화면 왼쪽에서도 AS soldOut의 결과가 soldout으로 나왔어요. 이 상태로 API를 실행하면 응답 검사에서 500이 나는데, 7파트에서 확인해요. 바깥 작은따옴표는 파이썬 문자열의 따옴표이고, 안쪽 큰따옴표는 SQL의 따옴표예요. ORDER_COLS는 product_id를 productId로 바꿔요. PRODUCT_COLS는 우리가 코드에 적은 열 이름이고 고객이 보낸 값이 섞이지 않으니 f-string으로 SQL에 넣어도 돼요.")

# WHERE price <= %s
o = [sec("where")] + head(P5, "maxPrice 값은 %s 자리에 튜플로 넘겨요")
ew = PYED(96, 196, 1728, S136, a2, b2, 30, lh=2.1)   # tall lines: the link needs room between %s and the tuple
o.append(ew.html())
o.append(ew.lsp(1, 4, 2, DB))
wx, _, ww_, _ = ew.word(4, "%s")
tx, _, tw_, _ = ew.word(5, "(maxPrice,)")
bh = 42
o.append(box(2, round(wx - 5), round(ew.cy(4) - bh / 2), round(ww_ + 10), bh, OR, 4, 8))
o.append(box(2, round(tx), round(ew.cy(5) - bh / 2), round(tw_), bh, OR, 4, 8))
ya, yb = ew.cy(4) + bh / 2, ew.cy(5) - bh / 2
o.append(sys.modules["highlight"]._svg(2, f'<path d="M{wx + ww_ / 2:.0f},{ya:.0f} V{(ya + yb) / 2:.0f} H{tx + tw_ / 2:.0f} V{yb:.0f}"/>', OR, 4))
o.append(lspot_off(3))
o.append(tag(ew.end(5) + 30, ew.cy(5), "값이 하나여도 쉼표가 있어야 튜플이에요", lt(OR), 3, 24))
cc, co, _ = cmdout("final", 'curl "localhost:8000/products?maxPrice=5000"')
tc = T(96, ew.top + ew.h + 30, 1728, [("cmd", cc), ("out", co)], 24, "요청을 보내는 터미널", fade(4), min_fs=21)
o.append(tc.html())
o.append(tc.mark(4, 1, '"price":5000', OR))
o.append(caption(tc.top + tc.h + 24, "5,500원인 필통만 빠졌어요. 7강의 컴프리헨션 대신 WHERE로 골라요", 5, SUB, 28))
W("where", o, "maxPrice가 있으면 WHERE price <= %s를 붙여요. %s는 값이 들어갈 자리이고, 값은 execute의 두 번째 인자에 튜플로 넘겨요. 값이 하나여도 (maxPrice,)처럼 쉼표를 붙여야 튜플이 돼요. SQL 9강에서 배운 규칙이에요. 7강에서는 상품을 모두 읽은 뒤 리스트 컴프리헨션으로 골랐지만, 이제는 데이터베이스가 조건에 맞는 행만 보내요. 5,000원 이하인 상품 세 개가 나오고 필통만 빠졌어요. maxPrice의 타입이 int라서 숫자가 아닌 값은 FastAPI가 422로 거절해요.")

# one product: fetchone and None
o = [sec("one")] + head(P5, "fetchone()은 한 행을 반환하고, 없으면 None이에요")
a3, b3 = fn_range(S136, "def read_product(")
eo = PYED(96, 196, 1728, S136, a3, b3, 28)
o.append(eo.html())
o.append(eo.under(1, 3, ".fetchone()", CONN))
o.append(tag(eo.end(3) + 30, eo.cy(3), "행 하나 (딕셔너리)", lt(CONN), 1, 24))
o.append(eo.boxw(2, 4, "if product is None:", RED, 4))
o.append(tag(eo.end(4) + 30, eo.cy(4), "없는 번호면 None", lt(RED), 2, 24))
rows = crows("final", "curl localhost:8000/products/2") + crows("final", "curl -i localhost:8000/products/9")
tc = T(96, eo.top + eo.h + 30, 1728, rows, 26, "요청을 보내는 터미널", fade(3))
o.append(tc.html())
o.append(tc.box(4, tc.find("404"), "404 Not Found", RED))
o.append(caption(tc.top + tc.h + 24, "404 응답은 6강 코드 그대로예요. 상품을 찾는 방법만 SELECT로 바꿨어요", 5, SUB, 28))
W("one", o, "상품 하나는 WHERE id = %s로 찾고 fetchone()으로 받아요. fetchone()은 결과의 첫 행을 딕셔너리로 반환하고, 결과가 없으면 None을 반환해요. 7강의 find_product도 상품을 찾지 못하면 None을 반환했어요. 그래서 if product is None 아래의 404 코드는 고치지 않아도 되고, find_product는 쓰는 곳이 없어져서 지웠어요. 9번 상품을 요청하면 404와 detail이 와요. 응답 헤더 네 줄은 줄였어요.")

# INSERT ... RETURNING
o = [sec("insert")] + head(P5, "INSERT … RETURNING으로 저장한 행을 바로 받아요")
a4, b4 = fn_range(S136, "def create_product")
ei = PYED(96, 196, 1728, S136, a4, b4, 28)
o.append(ei.html())
o.append(ei.lsp(1, 2, 3, DB))
o.append(ei.boxw(2, 4, "RETURNING", DB, 4) if False else ei.under(2, 4, "RETURNING {PRODUCT_COLS}", DB))
o.append(tag(ei.end(4) + 30, ei.cy(4), "방금 저장한 행을 받아요", lt(DB), 2, 24))
o.append(lspot_off(3))
o.append(ei.boxw(3, 6, "(body.name, body.price, body.soldOut)", OR, 4))
o.append(tag(ei.end(6) + 30, ei.cy(6), "%s 세 개에 순서대로", lt(OR), 3, 24))
rows = [r for r in crows("final", "curl -i -X POST localhost:8000/products")]
tc = T(96, ei.top + ei.h + 30, 1728, rows, 24, "요청을 보내는 터미널", fade(4))
o.append(tc.html())
o.append(tc.box(5, len(tc.lines) - 1, '"id":5', SRV, pad=4))
o.append(tag(tc.xs(len(tc.lines) - 1, tc.lines[-1][1]) + 30, tc.y(len(tc.lines) - 1), "번호는 IDENTITY가 붙였어요", lt(SRV), 5, 24))
W("insert", o, "새 상품은 INSERT로 저장해요. SQL이 여러 줄이라 따옴표 세 개로 감싼 f-string에 적었고, 값은 body.name, body.price, body.soldOut 순서로 %s 세 개에 들어가요. RETURNING은 SQL 8강에서 DELETE 뒤에 붙여 썼어요. INSERT에 붙이면 방금 저장한 행을 SELECT처럼 반환해서, fetchone()으로 데이터베이스가 붙인 id까지 받아요. 번호는 IDENTITY가 매기므로 7강의 next_product_id도 지웠어요. 지우개는 5번으로 저장됐어요. 응답 헤더 네 줄은 줄였어요.")

# UPDATE ... RETURNING
o = [sec("update")] + head(P5, "UPDATE … RETURNING의 결과가 None이면 404를 보내요")
a5, b5 = fn_range(S136, "def replace_product")
eu = PYED(96, 196, 1728, S136, a5, b5, 24)
o.append(eu.html())
o.append(eu.under(1, 3, "UPDATE products SET name = %s, price = %s, sold_out = %s WHERE id = %s", DB))
o.append(eu.boxw(2, 6, "values = (body.name, body.price, body.soldOut, product_id)", OR, 4))
o.append(eu.boxw(3, 8, "if product is None:", RED, 4))
o.append(tag(eu.end(8) + 30, eu.cy(8), "WHERE에 맞는 행이 없으면", lt(RED), 3, 24))
rows = crows("final", "curl -X PUT localhost:8000/products/5") + crows("final", "curl -i -X PUT localhost:8000/products/9")
tc = T(96, eu.top + eu.h + 26, 1728, rows, 24, "요청을 보내는 터미널", fade(4))
o.append(tc.html())
o.append(tc.mark(4, 1, '"price":5500', SRV))
o.append(tc.box(5, tc.find("404"), "404 Not Found", RED))
W("update", o, "PUT은 UPDATE로 바꿔요. %s가 네 개여서 값 네 개를 순서대로 담은 튜플을 values 변수에 저장했어요. 마지막 product_id는 WHERE id = %s에 들어가요. RETURNING을 붙이면 수정한 행을 바로 받아요. WHERE에 맞는 행이 없으면 수정되는 행도, 반환되는 행도 없어서 fetchone()은 None이에요. 7강에서는 상품을 먼저 찾아본 뒤에 고쳤지만, 여기서는 UPDATE 결과가 None인지만 확인하고 404를 보내요. 지우개 가격은 5,500원으로 바뀌었고, 없는 9번을 수정하는 요청은 404를 받았어요. 응답 헤더 네 줄은 줄였어요.")

# DELETE ... RETURNING id (before try/except)
o = [sec("delete")] + head(P5, "DELETE … RETURNING id로 지운 상품이 있는지 확인하기")
a6, b6 = fn_range(NOFK, "def delete_product")
ed_ = PYED(96, 196, 1728, NOFK, a6, b6, 28)
o.append(ed_.html())
o.append(ed_.under(1, 2, "RETURNING id", DB))
o.append(tag(ed_.end(2) + 30, ed_.cy(2), "지운 행의 id만 받아요", lt(DB), 1, 24))
o.append(ed_.boxw(2, 4, "if row is None:", RED, 4))
rows = crows("fk500", "curl -i -X DELETE localhost:8000/products/5", 0) + crows("fk500", "curl -i -X DELETE localhost:8000/products/5", 1)
tc = T(96, ed_.top + ed_.h + 30, 1728, rows, 26, "요청을 보내는 터미널", fade(3))
o.append(tc.html())
o.append(tc.box(3, 1, "204 No Content", RESP))
o.append(tc.box(4, tc.find("404"), "404 Not Found", RED))
o.append(caption(tc.top + tc.h + 24, "같은 DELETE를 두 번 보내면 처음은 204, 두 번째는 404예요. 2강의 결과와 같아요", 5, SUB, 28))
W("delete", o, "DELETE에 RETURNING id를 붙이면 지운 행의 id가 나오고, 지운 행이 없으면 fetchone()이 None이에요. 성공했을 때는 본문이 없는 204를 보내므로 함수 끝에 return이 없어요. 지우개 5번을 지우면 204가 오고, 같은 요청을 다시 보내면 이미 지운 상품이라 404가 와요. 화면의 코드는 try를 넣기 전이고, 출력도 이 코드로 받았어요. 주문이 있는 상품을 지우는 경우는 6파트에서 봐요. 응답 헤더 네 줄은 줄였어요.")

# orders
o = [sec("orders")] + head(P5, "주문 받기: 상품을 SELECT로 찾고 주문을 INSERT해요")
a7, _ = fn_range(S136, "def read_orders")
_, b7 = fn_range(S136, "def create_order")
eo2 = PYED(96, 196, 1100, S136, a7, b7, 21, lh=1.75)
o.append(eo2.html())
k_sel = next(k for k, l in enumerate(eo2.lines) if "SELECT {PRODUCT_COLS} FROM products WHERE id" in l)
o.append(eo2.lsp(1, k_sel, 2, DB))
k_so = next(k for k, l in enumerate(eo2.lines) if 'product["soldOut"]' in l)
o.append(lspot_off(2))
o.append(eo2.boxw(2, k_so, 'product["soldOut"]', SRV, 3))
o.append(eo2.lsp(3, k_so + 1 + 1, 4, DB))
o.append(lspot_off(4))
rows = crows("final", "curl -X POST localhost:8000/orders") + crows("final", "curl localhost:8000/orders")
tc = T(1236, 196, 588, rows, 20, "요청을 보내는 터미널", fade(4), min_fs=20)
o.append(tc.html())
o.append(tag(1236, eo2.cy(k_so) - 14, 'AS "soldOut"으로 꺼내서 7강의 product["soldOut"]을 그대로 써요', SRV, 2, 26, lead=False, w=588))
o.append(tag(1236, eo2.cy(k_so + 3), "status는 테이블의 DEFAULT 값 '접수'로 저장돼요", DB, 3, 26, lead=False, w=588))
W("orders", o, "주문 목록은 ORDER_COLS를 넣은 SELECT로 가져와요. 주문을 받을 때는 먼저 상품을 SELECT로 찾고, 상품이 없거나 품절이면 400을 보내요. PRODUCT_COLS에서 sold_out을 soldOut으로 바꿔 가져오기 때문에 product[\"soldOut\"]은 7강 코드 그대로 써요. 주문을 INSERT할 때는 product_id와 qty만 넣어요. id는 IDENTITY가 붙이고 status는 테이블의 DEFAULT 값인 '접수'로 저장돼요. RETURNING으로 받은 행을 그대로 응답해요.")

# %s vs f-string
o = [sec("inject")] + head(P5, "값을 f-string으로 넣으면 작은따옴표 하나에 SQL이 깨져요")
k0 = ln(FSTR, "def create_product") - 1
ef = PYED(96, 196, 1728, FSTR, k0, k0 + 6, 22)
o.append(ef.html())
o.append(ef.boxw(1, 3, "'{body.name}', {body.price}, {body.soldOut}", RED, 4))
o.append(tag(ef.end(3) + 26, ef.cy(3), "값이 SQL 문장에 섞여요", lt(RED), 1, 22))
cf, of_, sf = cmdout("fstring", "curl -i -X POST localhost:8000/products", 1)
tc = T(96, ef.top + ef.h + 24, 1728, no_headers([("cmd", cf)] + kinds(of_)), 22, "요청을 보내는 터미널 (JSON의 \\u0027은 작은따옴표 ')", fade(2))
o.append(tc.html())
o.append(tc.mark(2, 0, "\\u0027", OR))
lines, cut = tb(sf, 3)
ts = S_(96, tc.top + tc.h + 18, 1728, lines[-3:], 20, attrs=fade(3))
o.append(ts.html())
o.append(ts.box(3, ts.find("'만년'필'"), "'만년'필'", RED))
cp, op, _ = cmdout("percent", "curl -i -X POST localhost:8000/products")
body_ok = kinds(op)[-1][1]
o.append(p(f"position:absolute;left:96px;top:{ts.top + ts.h + 26}px;width:1728px;font-size:28px;font-weight:700;color:{INK}", "%s로 넘기면 같은 이름이 그대로 저장돼요 → " + f'<span style="font-family:{MONO};font-size:26px;color:{SRV}">{e(body_ok)}</span>', rise(4)))
W("inject", o, "이번에는 값을 %s로 넘기지 않고 '{body.name}'처럼 f-string으로 SQL에 넣어 봤어요. 지우개처럼 평범한 이름은 저장돼요. 하지만 작은따옴표가 든 만년'필을 보내면 SQL이 '만년'에서 문자열이 끝난 것으로 읽어서 문법 오류로 500이 나요. 셸에서는 작은따옴표 안에 작은따옴표를 적기 어려워서 JSON의 \\u0027로 보냈어요. 이 방법으로 SQL 문장을 끼워 넣어 데이터를 지우거나 훔치는 공격이 SQL 9강에서 본 SQL 인젝션이에요. %s로 넘기면 psycopg가 값을 SQL과 따로 보내서 만년'필도 이름 그대로 저장돼요. 고객이 보낸 값은 항상 %s로 넘기고, f-string에는 PRODUCT_COLS처럼 코드에 적어 둔 이름만 넣어요. 서버 기록은 마지막 세 줄만 옮겼어요.")

# =====================================================================================================================
# Part 6: transactions and the foreign key
# =====================================================================================================================
P6 = "6. 트랜잭션과 오류 잡기"
o = [sec("tx")] + head(P6, "요청 하나가 트랜잭션 하나예요")
TXL = [("BEGIN;", "첫 SQL을 보내면 시작", CONN), ("INSERT INTO orders …;", "conn.execute(sql, …)", DB), ("COMMIT;", "블록이 오류 없이 끝나면", SRV), ("ROLLBACK;", "블록 안에서 오류가 나면", RED)]
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:900;color:{GRAY}", "SQL 8강: psql에 직접 입력"))
o.append(p(f"position:absolute;left:984px;top:200px;font-size:30px;font-weight:900;color:{CONN}", "오늘: psycopg의 with 블록이 실행"))
for k, (s_, py_, c) in enumerate(TXL):
    y = 270 + k * 128
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:760px;height:96px;box-sizing:border-box;padding:0 30px;border-radius:14px;background:#FFFFFF;border:3px solid {LINE};font-family:{MONO};font-size:32px;line-height:90px;font-weight:700;color:{c}", e(s_), rise(1 + k)))
    o.append(arrow(870, y + 48, 970, y + 48, c, 1 + k, 4, 16))
    o.append(p(f"position:absolute;left:984px;top:{y}px;width:840px;height:96px;box-sizing:border-box;padding:0 30px;border-radius:14px;background:#FFFFFF;border:3px solid {c};font-size:30px;line-height:90px;font-weight:700;color:{c}", e(py_), rise(1 + k)))
eg2 = PYED(984, 790, 840, S136, 14, 16, 24, attrs=fade(5))
o.append(eg2.html())
o.append(p(f"position:absolute;left:96px;top:810px;width:820px;font-size:28px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", "경로 함수에서 오류가 나면<br>그 요청에서 실행한 SQL이 모두 취소돼요", rise(5)))
W("tx", o, "SQL 8강에서는 psql에 BEGIN, COMMIT, ROLLBACK을 직접 입력했어요. 오늘은 psycopg의 with 블록이 이 명령을 실행해요. 첫 SQL을 보낼 때 트랜잭션이 시작되고, 블록이 오류 없이 끝나면 COMMIT, 오류가 나면 ROLLBACK이에요. get_conn의 with 블록은 요청 하나를 처리하는 동안 열려 있으니 요청 하나가 트랜잭션 하나가 돼요. 경로 함수에서 오류가 나면 FastAPI가 그 오류를 get_conn의 yield 자리로 전달해서 with 블록이 오류로 끝나요. 한 요청에서 SQL을 여러 번 실행했다면 모두 저장되거나 모두 취소돼요. 다음 장에서 실제로 확인해요.")

# tx demo
o = [sec("tx_demo")] + head(P6, "INSERT 뒤에 오류가 나면 주문이 저장되지 않아요")
k1 = ln(TXC, "    sql = f\"\"\"") if False else ln(TXC, "    INSERT INTO orders") - 1
et = PYED(96, 196, 1728, TXC, k1, k1 + 6, 24)
o.append(et.html())
o.append(et.lsp(1, 4, 1, DB))
o.append(et.boxw(2, 5, 'new["product_id"]', RED, 4))
o.append(tag(et.end(5) + 30, et.cy(5), '키 이름은 "productId"예요', lt(RED), 2, 24))
o.append(lspot_off(3))
cc, co, cs = cmdout("tx", "curl -i -X POST localhost:8000/orders")
tc = T(96, et.top + et.h + 24, 840, no_headers([("cmd", cc)] + kinds(co)), 20, "요청을 보내는 터미널", fade(3))
lines, cut = tb(cs, 3)
ts = S_(984, et.top + et.h + 24, 840, lines[-3:], 20, attrs=fade(3))
tc.h = ts.h = max(tc.h, ts.h)   # drawn below: the pair shares one height
o.append(tc.html())
o.append(ts.html())
o.append(ts.box(3, len(ts.lines) - 1, "KeyError: 'product_id'", RED))
pq = row_of("tx", "docker exec")
tq = T(96, max(tc.top + tc.h, ts.top + ts.h) + 24, 1000, [("cmd", pq["cmd"])] + kinds(clean(pq["out"])), 22, "터미널 · shop-api", fade(4))
cf2, of2, _ = cmdout("tx_fixed", "curl -X POST localhost:8000/orders")
tf = T(1140, tq.top, 684, [("cmd", cf2), ("out", of2)], 20, "코드를 되돌리고 다시 보내면", fade(5))
tq.h = tf.h = max(tq.h, tf.h)
o.append(tq.html())
o.append(tq.box(4, len(tq.lines) - 1, "(0 rows)", SRV))
o.append(tf.html())
o.append(tf.box(5, len(tf.lines) - 1, '"id":2', OR, pad=4))
W("tx_demo", o, "INSERT 다음 줄에 일부러 틀린 코드를 넣었어요. RETURNING에서 이름을 productId로 바꿨는데 product_id로 꺼내서 KeyError가 나고, 응답은 500이에요. INSERT는 이미 실행됐지만 psql로 보면 orders 테이블은 0행이에요. 오류가 get_conn의 with 블록까지 전달돼 ROLLBACK됐기 때문이에요. 코드를 되돌리고 같은 주문을 보내면 저장되는데, id가 1이 아니라 2예요. SQL 2강에서 본 것처럼 실패한 INSERT도 IDENTITY 번호를 하나 써요. 번호가 비어 있어도 문제는 없어요. 서버 기록은 마지막 세 줄만 옮겼고 응답 헤더는 줄였어요.")

# FK -> 500
o = [sec("fk500")] + head(P6, "주문이 있는 상품을 지우면 500이 나요")
ek = PYED(96, 196, 1728, NOFK, a6, b6, 26)
o.append(ek.html())
o.append(ek.tint(1, 3, 1, RED, 0.22))
rows = crows("fk500", "curl -X POST localhost:8000/orders") + crows("fk500", "curl -i -X DELETE localhost:8000/products/1")
tc = T(96, ek.top + ek.h + 24, 1728, rows, 22, "요청을 보내는 터미널", fade(2))
o.append(tc.html())
o.append(tc.box(2, tc.find("500"), "500 Internal Server Error", RED))
_, _, sk = cmdout("fk500", "curl -i -X DELETE localhost:8000/products/1")
lines, cut = tb(sk, 2)
ts = S_(96, tc.top + tc.h + 20, 1728, lines[-2:], 21, attrs=fade(3))
o.append(ts.html())
o.append(ts.under(3, 0, "psycopg.errors.ForeignKeyViolation", RED))
o.append(ts.box(4, 1 if len(ts.lines) > 1 else 0, 'Key (id)=(1) is still referenced from table "orders".', RED) if any("Key (id)" in t for _, t in ts.lines) else "")
W("fk500", o, "스프링노트를 두 개 주문한 뒤 스프링노트 상품을 지웠더니 500이 왔어요. 서버 기록 맨 아래에는 psycopg.errors.ForeignKeyViolation이 있어요. orders 테이블에 1번 상품을 가리키는 주문이 있어서 지울 수 없다는 뜻이에요. 3파트에서 본 REFERENCES 때문에 데이터베이스가 삭제를 거절했어요. 500은 서버에 문제가 있다는 상태 코드라서 요청을 보낸 쪽은 무엇을 고쳐야 할지 몰라요. 이번에는 요청 내용이 원인이니 4xx로 응답해야 맞아요. 서버 기록은 마지막 두 줄만 옮겼어요.")

# FK -> 400 with try/except
o = [sec("fk400")] + head(P6, "외래 키 오류만 잡아서 400으로 응답하기")
a8, b8 = fn_range(S136, "def delete_product")
ex = PYED(96, 196, 1728, S136, a8, b8, 25)
o.append(ex.html())
o.append(ex.tint(1, 3, 6, SRV, 0.18))
o.append(ex.under(2, 5, "except psycopg.errors.ForeignKeyViolation:", RED))
o.append(tag(ex.end(5) + 30, ex.cy(5), "이 오류만 잡아요", lt(RED), 2, 24))
rows = crows("fk400", "curl -i -X DELETE localhost:8000/products/1") + crows("fk400", "curl -X PUT localhost:8000/products/1")
tc = T(96, ex.top + ex.h + 24, 1728, rows, 22, "요청을 보내는 터미널", fade(3))
o.append(tc.html())
o.append(tc.box(3, 1, "400 Bad Request", RED))
o.append(tc.mark(4, len(tc.lines) - 1, '"soldOut":true', SRV))
W("fk400", o, "1강에서 배운 try와 except를 써요. DELETE를 실행하는 줄을 try로 감싸고, except에는 처리할 오류인 psycopg.errors.ForeignKeyViolation을 적어요. 그 안에서 6강의 HTTPException으로 400과 해결 방법을 적은 detail을 보내요. 다른 오류는 잡지 않으니 그대로 500이 되고 서버 기록에 남아요. 같은 요청을 다시 보내면 400과 함께 품절로 바꿔 달라는 안내가 와요. 안내대로 PUT으로 soldOut을 true로 바꾸면 스프링노트가 품절이 되고, 지난 주문도 테이블에 남아 있어요. 응답 헤더 네 줄은 줄였어요.")

# =====================================================================================================================
# Part 7: errors
# =====================================================================================================================
P7 = "7. 자주 나는 오류"


def err_slide(sid, title, code_lines, start, mark, scene, tail, ring_text, fix, notes, extra=None):
    o = [sec(sid)] + head(P7, title)
    ee = PYED(96, 196, 1728, S136, start, start + len(code_lines) - 1, 32, lines=code_lines)
    o.append(ee.html())
    if mark:
        o.append(ee.boxw(1, mark[0], mark[1], RED, 4))
    cc, co, cs = cmdout(scene, "curl -i localhost:8000/products")
    tc = T(96, ee.top + ee.h + 28, 1728, no_headers([("cmd", cc)] + kinds(co)), 28, "요청을 보내는 터미널", fade(2))
    o.append(tc.html())
    ts = S_(96, tc.top + tc.h + 28, 1728, err_tail(cs, tail), 28, attrs=fade(3))
    o.append(ts.html())
    i_r = ts.find(ring_text)
    o.append(ts.box(4, i_r, ring_text, RED))
    if extra:
        o += extra(ts)
    o.append(p(f"position:absolute;left:96px;top:{ts.top + ts.h + 32:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", e("고치기: " + fix), rise(5)))
    W(sid, o, notes)


err_slide("e_conn", "Connection refused: DB가 꺼졌거나 포트가 달라요", [S136[5].replace("port=5432", "port=5433")], 6, (0, "port=5433"), "e_port", 2,
          "Connection refused", "docker start my-pg로 켜고, DSN의 port를 docker run의 -p와 맞춰요",
          "연결은 요청이 들어올 때 열기 때문에 my-pg가 꺼져 있어도 서버는 켜지고, 데이터베이스를 쓰는 요청마다 500이 나요. 서버 기록 끝에는 Connection refused와 함께 그 주소에서 서버가 실행 중인지 묻는 문장이 나와요. localhost는 ::1과 127.0.0.1 두 주소를 뜻해서, 아래에 주소마다 실패한 이유가 더 나오기도 해요. psycopg.로 시작하는 줄부터 찾아요. 이 장에서는 데이터베이스를 끄지 않고 DSN의 포트를 사용하지 않는 5433으로 바꿔서 같은 오류를 냈어요. docker ps로 my-pg가 실행 중인지, DSN의 port가 docker run의 -p와 같은지 확인해요.")
err_slide("e_pw", "password authentication failed: 비밀번호가 달라요", [S136[5].replace("password=cafe1234", "password=shop")], 6, (0, "password=shop"), "e_pw", 1,
          "password authentication failed", "DSN의 password를 docker run의 POSTGRES_PASSWORD와 같게 적어요",
          "DSN의 비밀번호가 컨테이너를 만들 때 적은 POSTGRES_PASSWORD와 다르면 데이터베이스가 연결을 거절해요. 오류는 password authentication failed for user postgres예요. 이번에도 서버는 켜지고 요청이 500을 받아요. docker run 명령의 -e POSTGRES_PASSWORD 값을 DSN에 똑같이 적으면 돼요. 볼륨에 데이터가 이미 있는 컨테이너는 처음 만들 때 정한 비밀번호를 계속 써요. 주소마다 실패한 이유를 적은 아래 줄은 줄였어요.")


def _dt(ts):
    pq = row_of("e_table", "docker exec")
    tq = T(1140, ts.top - 230, 684, [("cmd", pq["cmd"]), ("err", clean(pq["out"]))], 20, "터미널 · shop-api", fade(4))
    return [tq.html()]


err_slide("e_table", "relation \"products\" does not exist: 테이블이 없어요", [S136[51]], 52, None, "e_table", 3,
          'relation "products" does not exist', "docker exec -i … < shop.sql로 테이블을 만들어요. DSN의 dbname이 shop_demo인지도 확인해요",
          "서버도 켜지고 데이터베이스에도 접속했지만 SELECT에서 500이 났어요. UndefinedTable은 products라는 테이블이 없다는 뜻이에요. shop.sql을 실행하지 않았거나, DSN의 dbname이 shop.sql을 실행한 데이터베이스와 다를 때 나요. psql의 \\dt로 테이블 목록을 확인하고, 없으면 3파트의 docker exec -i 명령으로 shop.sql을 실행해요. 이 장면은 테이블 두 개를 지운 뒤 같은 요청을 보내서 만들었어요.", extra=None)
o = [sec("e_quote")] + head(P7, 'ResponseValidationError: AS soldOut에 큰따옴표가 없어요')
eq = PYED(96, 196, 1728, S136, 8, 8, 34, lines=[S136[7].replace('AS "soldOut"', "AS soldOut")])
o.append(eq.html())
o.append(eq.boxw(1, 0, "AS soldOut", RED, 4))
cc, co, cs = cmdout("noquote", "curl -i localhost:8000/products")
tc = T(96, eq.top + eq.h + 28, 1728, no_headers([("cmd", cc)] + kinds(co)), 28, "요청을 보내는 터미널", fade(2))
o.append(tc.html())
i_v = next(k for k, l in enumerate(cs) if l.startswith("fastapi.exceptions.ResponseValidationError"))
ts = S_(96, tc.top + tc.h + 28, 1728, cs[i_v:i_v + 3], 20, attrs=fade(3))
o.append(ts.html())
o.append(ts.box(4, 0, "ResponseValidationError", RED))
o.append(ts.mark(4, 1, "'soldOut'", OR))
o.append(ts.mark(4, 1, "'soldout': False", RED))
o.append(p(f"position:absolute;left:96px;top:{ts.top + ts.h + 32:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", e('고치기: AS "soldOut"처럼 큰따옴표로 감싸고, 파이썬 문자열은 작은따옴표로 적어요'), rise(5)))
W("e_quote", o, "PRODUCT_COLS에서 soldOut의 큰따옴표를 빼도 SQL은 오류 없이 실행되고, 열 이름만 soldout으로 바뀌어요. 응답 모델 Product에는 soldOut 필드가 필요한데 딕셔너리에는 soldout만 있어서, FastAPI가 응답을 검사하다가 ResponseValidationError를 내요. 서버가 응답을 잘못 만든 것이라서 500이에요. 오류의 loc에는 빠진 필드 soldOut이, input에는 soldout: False가 나와요. 상품 네 개가 모두 걸려서 4 validation errors이고, 화면에는 첫 번째 오류만 옮겼어요. 이 오류가 나면 PRODUCT_COLS와 응답 모델의 필드 이름을 나란히 놓고 비교해요.")

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
P8 = "8. 실제 상황"
o = [sec("x_restart")] + head(P8, "서버를 다시 켜도 지우개와 주문이 남아 있어요")
RS = SC["restart"]
cmds = [r for r in RS if "cmd" in r]
rows = [("cmd", cmds[0]["cmd"]), ("out", clean(cmds[0]["out"])), ("cmd", cmds[1]["cmd"]), ("out", clean(cmds[1]["out"]))]
t1 = T(96, 196, 1728, rows, 22, "요청을 보내는 터미널")
o.append(t1.html())
stop1 = RS[3]["stopped"]
start2 = RS[4]["start"]
sl = [("out", "^C"), ("info", stop1[0]), ("info", stop1[3])] + [("cmd", "uv run fastapi dev"), ("dim", "(시작 안내 줄은 줄였어요)")] + [("info", l) for l in start2 if "Started server process" in l or "startup complete" in l]
ts = T(96, t1.top + t1.h + 20, 1728, sl, 22, "서버 터미널", fade(2))
o.append(ts.html())
o.append(ts.box(2, 0, "^C", OR, pad=2))
o.append(tag(ts.xs(0, ts.lines[0][1]) + 30, ts.y(0), "Ctrl+C로 끄고", lt(OR), 2, 24))
o.append(tag(ts.xs(3, ts.lines[3][1]) + 30, ts.y(3), "다시 켜요", lt(SRV), 2, 24))
rows = [("cmd", cmds[2]["cmd"]), ("out", clean(cmds[2]["out"])), ("cmd", cmds[3]["cmd"]), ("out", clean(cmds[3]["out"]))]
t2 = T(96, ts.top + ts.h + 20, 1728, rows, 22, "요청을 보내는 터미널", fade(3))
o.append(t2.html())
o.append(t2.box(4, t2.find("지우개"), '{"id":5,"name":"지우개","price":5200,"soldOut":false}', SRV))
o.append(t2.box(4, len(t2.lines) - 1, '{"id":1,"productId":5,"qty":1,"status":"접수"}', SRV))
W("x_restart", o, "첫 장면을 새 코드로 다시 해 봤어요. 지우개를 등록하고 한 개를 주문한 뒤, 서버 터미널에서 Ctrl+C로 서버를 끄고 uv run fastapi dev로 다시 켰어요. 상품 목록에 지우개가 5번으로 남아 있고 주문도 한 건 있어요. 데이터가 서버 프로세스의 메모리에서 my-pg 컨테이너의 데이터베이스로 옮겨졌기 때문이에요. 컴퓨터를 다시 시작해도 my-pg 컨테이너만 켜면 데이터를 그대로 써요. 서버가 시작될 때 나오는 안내는 줄였어요.")

o = [sec("x_psql")] + head(P8, "API로 저장한 데이터를 psql로 확인하기")
pm, po = RS[-2], RS[-1]
t1 = T(96, 196, 1728, [("cmd", pm["cmd"])] + kinds(clean(pm["out"])), 24, "터미널 · shop-api")
o.append(t1.html())
i5 = t1.find("지우개")
o.append(t1.mark(1, i5, t1.lines[i5][1].strip(), SRV, 0, 0.30))
t2 = T(96, t1.top + t1.h + 24, 1728, [("cmd", po["cmd"])] + kinds(clean(po["out"])), 24, "터미널 · shop-api", fade(2))
o.append(t2.html())
o.append(t2.box(3, 1, "product_id", DB))
o.append(tag(t2.xs(1, t2.lines[1][1]) + 40, t2.y(1), 'API에서는 "productId"', lt(DB), 3, 24))
o.append(tag(t2.xs(len(t2.lines) - 2, t2.lines[-2][1]) + 40, t2.y(len(t2.lines) - 2), "5번 상품 = 지우개", lt(SRV), 4, 24))
o.append(caption(t2.top + t2.h + 30, "서버와 psql이 같은 테이블을 써요. psql에서 고친 값은 API 응답에도 나와요", 5, SUB, 28))
W("x_psql", o, "다른 터미널에서 psql로 테이블을 조회했어요. products에는 API로 등록한 지우개가 5번 행에 있고, orders에는 5번 상품을 한 개 주문한 행이 있어요. 열 이름은 SQL에서 정한 product_id와 sold_out이에요. 반대로 psql에서 UPDATE로 가격을 바꾸면 API 응답에도 바뀐 가격이 나와요. API 응답이 예상과 다르면 psql로 테이블을 조회해 저장된 값부터 확인해요.")

# 2강's curl, unchanged
o = [sec("x_lesson2")] + head(P8, "2강의 curl 명령을 우리 서버에 그대로 보내기")


def p2(scene, start):
    r = next(x for x in P2SC[scene] if "cmd" in x and x["cmd"].startswith(start))
    return clean(r["out"])


def first_status(out):
    l = out.split("\n")[0]
    return l.replace("HTTP/1.1 ", "") if l.startswith("HTTP/1.1") else l


def last_body(out):
    return [l for l in out.split("\n") if l.strip()][-1]


def us(start):
    r = next(x for x in SC["lesson2"] + SC["final"] if "cmd" in x and x["cmd"].startswith(start))
    return clean(r["out"])


cases = [("curl localhost:8000/products/2", p2("read", "curl localhost:8000/products/2"), us("curl localhost:8000/products/2"), False),
         ("curl -i …/products/9", p2("read", "curl -i localhost:8000/products/9"), us("curl -i localhost:8000/products/9"), True),
         ('curl -i "…?maxPrice=abc"', p2("read", 'curl -i "localhost:8000/products?maxPrice=abc"'), us('curl -i "localhost:8000/products?maxPrice=abc"'), True),
         ("POST /orders (상품 9)", p2("errors", "curl -i -X POST localhost:8000/orders -H \"Content-Type: application/json\" -d '{\"productId\": 9"), us("curl -i -X POST localhost:8000/orders -H \"Content-Type: application/json\" -d '{\"productId\": 9"), True),
         ("POST /orders (-H 없이)", p2("errors", "curl -i -X POST localhost:8000/orders -d"), us("curl -i -X POST localhost:8000/orders -d"), True)]
cols = [("보낸 요청", 406), ("2강 연습 서버", 698), ("8강 우리 서버", 624)]
trs = []
for name, a, b, st in cases:
    def cell(out, st, cw):
        bd = last_body(out)
        if tw(bd, 20) > cw - 16:
            while tw(bd + "…", 20) > cw - 16:
                bd = bd[:-1]
            bd += "…"
        return (e(first_status(out)) + "<br>" if st else "") + f'<span style="font-size:20px;color:{SUB}">{e(bd)}</span>'
    trs.append([e(name), cell(a, st, cols[1][1]), cell(b, st, cols[2][1])])
colors = {(2, 1): RED, (2, 2): RED, (4, 1): RED, (4, 2): RED}
o.append(table(96, 196, 1728, cols, trs, 24, 118, attrs=STAGGER(1, 110), colors=colors, mono_cols=(0, 1, 2)))
o.append(caption(920, "주소와 메서드는 같아요. 오류 본문의 키는 error 대신 detail, 형식 오류는 400·415 대신 422예요", 2, SUB, 26))
W("x_lesson2", o, "2강에서 연습 서버에 보낸 curl 명령을 우리 서버에 그대로 보냈어요. 주소와 메서드, 성공했을 때의 본문은 같고 오류 응답이 달라요. 오류 본문의 키는 연습 서버가 error, FastAPI가 detail이에요. maxPrice에 글자를 보내거나 Content-Type 없이 본문을 보내면 연습 서버는 400과 415로, FastAPI는 422로 응답해요. 표에는 없지만, 연습 서버는 새 주문의 주소를 Location 헤더에 넣었고 우리 서버는 이 헤더를 보내지 않아요. JSON의 띄어쓰기도 조금 달라요. 가운데 열은 2강 자료를 만들 때 받은 응답이고, 긴 본문은 뒤를 줄였어요.")

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "오류 기록으로 원인과 해결 방법 찾기")
cols = [("서버 기록의 오류 줄", 700), ("원인", 520), ("해결", 508)]
TRB = [("OperationalError … Connection refused", "my-pg가 꺼졌거나 포트가 달라요", "docker start my-pg, DSN의 port"),
       ("password authentication failed", "DSN의 비밀번호가 달라요", "POSTGRES_PASSWORD와 같게"),
       ('UndefinedTable: relation "products" …', "shop.sql을 실행하지 않았어요", "docker exec -i … < shop.sql"),
       ("ResponseValidationError … 'soldout'", "AS soldOut에 큰따옴표가 없어요", 'AS "soldOut"'),
       ("OperationalError: the connection is closed", "get_conn에 yield 대신 return을 썼어요", "yield conn"),
       ("ForeignKeyViolation", "주문이 있는 상품을 지웠어요", "try/except로 400, 품절로 바꾸기"),
       ("SyntaxError at or near …", "값을 f-string으로 넣었어요", "%s와 튜플로 넘기기")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 본 오류를 표로 정리했어요. 요청을 보낸 터미널에는 500만 나오니, 서버 터미널에서 psycopg.나 fastapi.로 시작하는 줄을 찾아 표와 비교해요. 위 세 줄은 데이터베이스를 준비할 때, 가운데 두 줄은 열 이름과 yield를 잘못 적었을 때 나요. 아래 두 줄은 외래 키 규칙에 걸리거나 값을 f-string으로 넣었을 때 나요.")

o = [sec("recap")] + head(PW, "7강과 8강 코드에서 달라진 부분")
cols = [("할 일", 300), ("7강: 파이썬 리스트", 640), ("8강: PostgreSQL", 788)]
RCP = [("목록", "return products", "SELECT … fetchall()"), ("하나", "find_product() → None", "SELECT … WHERE id = %s → fetchone()"),
       ("만들기", "next_product_id(), append", "INSERT … RETURNING (IDENTITY)"), ("바꾸기", "product.update(…)", "UPDATE … RETURNING"),
       ("지우기", "products.remove(product)", "DELETE … RETURNING id"), ("연결", "없음", "conn=Depends(get_conn)")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in RCP], 25, 76, attrs=STAGGER(1, 80), colors={(r, 2): DB for r in range(len(RCP))}, mono_cols=(1, 2)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:790px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "9강에서는 이 API를 React와 Next.js 화면에 연결해요. React 13강에서 JSON 파일로 받던 목록을 우리 서버에서 받아요.") + '</div>')
W("recap", o, "7강 코드와 오늘 코드를 나란히 놓았어요. 함수 이름, 주소, 응답 모델은 그대로이고, 리스트를 다루던 부분이 SQL로 바뀌었어요. 목록은 fetchall, 상품 하나는 fetchone으로 받고, 저장과 수정, 삭제의 결과는 RETURNING으로 받아요. find_product와 next_product_id는 필요 없어져서 지웠어요. 연결은 get_conn과 Depends로 요청마다 새로 열어요. 9강에서는 React와 Next.js 화면에서 이 API에 요청을 보내요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", RED, "데이터베이스에 저장하는 이유", "why", "file_db"), ("Search", SRV, "큰 그림", "big", "borrow"),
         ("Settings", DB, "데이터베이스 준비하기", "prep", "dsn"), ("Link", CONN, "요청마다 연결을 여는 get_conn", "get_conn", "ret"),
         ("Code", DB, "함수마다 SQL로 바꾸기", "read", "inject"), ("Activity", OR, "트랜잭션과 오류 잡기", "tx", "fk400"),
         ("Warning", RED, "자주 나는 오류", "e_conn", "e_quote"), ("Star", TEAL, "실제 상황", "x_restart", "x_lesson2")]
for k, (_, _, h_, a_, _) in enumerate(PARTS):
    SECTIONS[f"p{k + 1}"] = {"description": h_, "start": a_}
SECTIONS["wrap"] = {"description": "정리", "start": "trouble"}
want = ["cover", "toc", "why", "lost", "file_db", "big", "borrow", "prep", "tables", "rows", "uv_add", "dsn", "get_conn", "depends", "ret",
        "read", "cols", "where", "one", "insert", "update", "delete", "orders", "inject", "tx", "tx_demo", "fk500", "fk400",
        "e_conn", "e_pw", "e_table", "e_quote", "x_restart", "x_psql", "x_lesson2", "trouble", "recap"]
if sorted(want) == sorted(ORDER):
    ORDER[:] = want
else:
    print("missing:", [w for w in want if w not in ORDER], "extra:", [w for w in ORDER if w not in want])
page = {sid: i + 1 for i, sid in enumerate(ORDER)}
SECTIONS["intro"] = {"description": "들어가기", "start": "cover"}
t = [f'<section id="toc" data-transition="fade" style="background:#F6F5F1;color:{INK};font-family:{SANS};font-variant-ligatures:none;padding:96px;display:flex;flex-direction:column">',
     f'<h2 style="position:absolute;left:96px;top:72px;font-size:64px;font-weight:700;line-height:1.15;color:{INK}">오늘의 순서</h2>']
for i, (ic, c, h, a_, b_) in enumerate(PARTS):
    x, y = 96 + (i // 4) * 884, 210 + (i % 4) * 150
    rng = f"{page.get(a_, 0)}–{page.get(b_, 0)}쪽"
    t.append(f'<div{rise(1)}{DELAY(i * 60)} style="position:absolute;left:{x}px;top:{y}px;width:844px;height:124px;display:flex;flex-direction:row;align-items:center;gap:24px;border-bottom:2px solid {LINE}">'
             f'<p style="width:56px;font-size:56px;font-weight:900;color:{c}">{i + 1}</p><x-icon name="{ic}" style="width:44px;height:44px;color:{c}"></x-icon>'
             f'<p style="flex:1;font-size:34px;font-weight:700;color:{INK}">{e(h)}</p><p style="font-size:26px;color:{GRAY}">{rng}</p></div>')
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("recap", 0)}쪽은 오류 해결 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 7강 서버가 다시 시작되면서 지우개와 주문이 사라지는 장면으로 시작하고, 파일에 저장할 때의 문제도 확인해요. 2파트에서 전체 구조를 본 뒤, 3파트에서 my-pg와 shop.sql, psycopg, DSN을 준비해요. 4파트에서는 get_conn과 Depends로 요청마다 연결을 열고, 5파트에서는 경로 함수를 하나씩 SQL로 바꿔요. 6파트는 트랜잭션과 외래 키 오류 처리, 7파트는 자주 나는 오류예요. 8파트에서는 서버를 다시 켜도 데이터가 남는지 확인해요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "PostgreSQL에 저장하기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
