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
o = [sec("read")] + head(P5, "read_products: 리스트를 돌려주던 자리에 SELECT 결과를 돌려줘요")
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
o.append(tag(e2.end(3) + 24, e2.cy(3), "모든 줄을 리스트로", lt(CONN), 3, 22))
cc, co, _ = cmdout("final", "curl localhost:8000/products", 0)
tc = T(96, e2.top + e2.h + 22, 1728, [("cmd", cc), ("out", co)], 21, "터미널 · 고객", fade(4))
o.append(tc.html())
o.append(caption(tc.top + tc.h + 18, "응답은 7강과 글자 하나까지 같아요", 5, SUB, 26))
W("read", o, "위는 7강의 read_products, 아래는 오늘 바꾼 모양이에요. 리스트 products를 그대로 돌려주던 자리에서 conn.execute로 SELECT를 보내고 fetchall()로 받아요. fetchall()은 결과의 모든 줄을 리스트로 돌려주고, dict_row 덕분에 줄 하나가 딕셔너리예요. 그래서 FastAPI가 받는 값의 모양은 7강과 같고, 응답도 글자 하나까지 같아요. ORDER BY id를 붙인 건 표의 줄 순서가 정해져 있지 않아서예요. 리스트는 넣은 순서가 그대로였지만 표는 순서를 약속하지 않아요. PRODUCT_COLS는 다음 장에서 봐요. 위 코드 칸은 7강 코드를 흐리게 놓은 거예요." + REALN)

# PRODUCT_COLS and the double quotes
o = [sec("cols")] + head(P5, 'AS "soldOut"으로 SQL 이름을 JSON 이름으로 바꿔요')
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
o.append(tag(984, em.top + 70, "응답 모델 Product의 칸 이름과 글자까지 같아야 해요", SRV, 4, 28, lead=False, w=840))
o.append(why("열 이름은 f-string으로 끼워도 돼요. 우리가 정한 글자라서 고객이 바꿀 수 없어요.", 5))
W("cols", o, "PRODUCT_COLS는 SELECT에 쓸 열 목록을 한 번만 적어 둔 상수예요. sold_out AS \"soldOut\"은 sold_out 열을 soldOut이라는 이름으로 꺼내라는 뜻이에요. 이렇게 하면 dict_row가 만드는 딕셔너리의 키가 soldOut이 돼서 응답 모델 Product의 칸과 맞아요. 큰따옴표가 꼭 있어야 해요. psql로 해 보면 따옴표 없이 쓴 AS soldOut은 soldout, 모두 소문자가 돼요. PostgreSQL은 따옴표 없는 이름을 소문자로 바꾸거든요. 그러면 응답 검사에서 500이 나는데, 7파트에서 실제로 봐요. 바깥 작은따옴표는 파이썬 문자열이고, 안쪽 큰따옴표는 SQL의 따옴표예요. ORDER_COLS도 product_id를 productId로 바꿔요. PRODUCT_COLS를 f-string으로 SQL에 끼우는 건 괜찮아요. 우리가 코드에 적은 열 이름이라 고객이 보낸 값이 섞이지 않아요." + PSQLN)

# WHERE price <= %s
o = [sec("where")] + head(P5, "maxPrice는 %s 자리에 넣고, 값은 튜플로 넘겨요")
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
o.append(tag(ew.end(5) + 30, ew.cy(5), "쉼표 하나가 있어야 튜플이에요 (SQL 9강)", lt(OR), 3, 24))
cc, co, _ = cmdout("final", 'curl "localhost:8000/products?maxPrice=5000"')
tc = T(96, ew.top + ew.h + 30, 1728, [("cmd", cc), ("out", co)], 24, "터미널 · 고객", fade(4), min_fs=21)
o.append(tc.html())
o.append(tc.mark(4, 1, '"price":5000', OR))
o.append(caption(tc.top + tc.h + 24, "필통(5500)만 빠졌어요. 7강의 컴프리헨션이 하던 거르기를 WHERE가 해요", 5, SUB, 28))
W("where", o, "maxPrice가 있으면 WHERE price <= %s를 붙여요. %s는 값이 들어갈 자리이고, 값은 execute의 두 번째 칸에 튜플로 넘겨요. 값이 하나라도 (maxPrice,)처럼 쉼표를 붙여야 튜플이에요. SQL 9강에서 본 규칙 그대로예요. 7강에서는 리스트 컴프리헨션으로 걸렀는데, 이제 거르는 일을 데이터베이스가 해요. 상품이 만 개여도 조건에 맞는 줄만 돌아와요. 결과는 5000원 이하 세 개, 필통만 빠져요. maxPrice는 int로 받으니 숫자가 아닌 값은 FastAPI가 422로 막아요." + REALN)

# one product: fetchone and None
o = [sec("one")] + head(P5, "fetchone()은 줄 하나를, 없으면 None을 돌려줘요")
a3, b3 = fn_range(S136, "def read_product(")
eo = PYED(96, 196, 1728, S136, a3, b3, 28)
o.append(eo.html())
o.append(eo.under(1, 3, ".fetchone()", CONN))
o.append(tag(eo.end(3) + 30, eo.cy(3), "줄 하나 (딕셔너리)", lt(CONN), 1, 24))
o.append(eo.boxw(2, 4, "if product is None:", RED, 4))
o.append(tag(eo.end(4) + 30, eo.cy(4), "없는 번호면 None", lt(RED), 2, 24))
rows = crows("final", "curl localhost:8000/products/2") + crows("final", "curl -i localhost:8000/products/9")
tc = T(96, eo.top + eo.h + 30, 1728, rows, 26, "터미널 · 고객", fade(3))
o.append(tc.html())
o.append(tc.box(4, tc.find("404"), "404 Not Found", RED))
o.append(caption(tc.top + tc.h + 24, "6강에서 만든 404 처리는 그대로 두고, 찾는 방법만 SELECT로 바꿨어요", 5, SUB, 28))
W("one", o, "상품 하나는 WHERE id = %s로 찾고 fetchone()으로 받아요. fetchone()은 결과의 첫 줄 하나를 딕셔너리로 돌려주고, 줄이 없으면 None을 돌려줘요. 7강의 find_product가 for로 찾다가 못 찾으면 None을 돌려준 것과 같은 약속이에요. 그래서 if product is None 아래 404 코드는 6강에서 만든 그대로 둬요. find_product 함수는 이제 필요 없어서 지웠어요. 9번은 없는 상품이라 404와 detail이 와요. 헤더 네 줄은 줄였어요." + REALN)

# INSERT ... RETURNING
o = [sec("insert")] + head(P5, "INSERT … RETURNING으로 새 줄을 넣고, 번호 붙은 줄을 바로 받아요")
a4, b4 = fn_range(S136, "def create_product")
ei = PYED(96, 196, 1728, S136, a4, b4, 28)
o.append(ei.html())
o.append(ei.lsp(1, 2, 3, DB))
o.append(ei.boxw(2, 4, "RETURNING", DB, 4) if False else ei.under(2, 4, "RETURNING {PRODUCT_COLS}", DB))
o.append(tag(ei.end(4) + 30, ei.cy(4), "방금 넣은 줄을 돌려받아요", lt(DB), 2, 24))
o.append(lspot_off(3))
o.append(ei.boxw(3, 6, "(body.name, body.price, body.soldOut)", OR, 4))
o.append(tag(ei.end(6) + 30, ei.cy(6), "%s 세 자리에 차례대로", lt(OR), 3, 24))
rows = [r for r in crows("final", "curl -i -X POST localhost:8000/products")]
tc = T(96, ei.top + ei.h + 30, 1728, rows, 24, "터미널 · 고객", fade(4))
o.append(tc.html())
o.append(tc.box(5, len(tc.lines) - 1, '"id":5', SRV, pad=4))
o.append(tag(tc.xs(len(tc.lines) - 1, tc.lines[-1][1]) + 30, tc.y(len(tc.lines) - 1), "번호는 IDENTITY가 붙였어요", lt(SRV), 5, 24))
W("insert", o, "새 상품은 INSERT로 넣어요. SQL이 여러 줄이라 따옴표 세 개로 감싼 f-string이고, 값 세 개는 %s 자리에 body.name, body.price, body.soldOut 순서로 넣어요. RETURNING은 SQL 8강에서 DELETE 뒤에 붙여 본 그 RETURNING이에요. 방금 넣은 줄을 SELECT처럼 돌려줘서 fetchone()으로 받으면 데이터베이스가 붙인 id까지 들어 있어요. 7강의 next_product_id가 하던 번호 매기기를 표의 IDENTITY가 해서, 그 함수도 지웠어요. 지우개가 5번으로 들어왔어요. 헤더 네 줄은 줄였어요." + REALN)

# UPDATE ... RETURNING
o = [sec("update")] + head(P5, "UPDATE … RETURNING이 아무 줄도 못 고치면 None이라 404예요")
a5, b5 = fn_range(S136, "def replace_product")
eu = PYED(96, 196, 1728, S136, a5, b5, 24)
o.append(eu.html())
o.append(eu.under(1, 3, "UPDATE products SET name = %s, price = %s, sold_out = %s WHERE id = %s", DB))
o.append(eu.boxw(2, 6, "values = (body.name, body.price, body.soldOut, product_id)", OR, 4))
o.append(eu.boxw(3, 8, "if product is None:", RED, 4))
o.append(tag(eu.end(8) + 30, eu.cy(8), "WHERE에 맞는 줄이 없으면", lt(RED), 3, 24))
rows = crows("final", "curl -X PUT localhost:8000/products/5") + crows("final", "curl -i -X PUT localhost:8000/products/9")
tc = T(96, eu.top + eu.h + 26, 1728, rows, 24, "터미널 · 고객", fade(4))
o.append(tc.html())
o.append(tc.mark(4, 1, '"price":5500', SRV))
o.append(tc.box(5, tc.find("404"), "404 Not Found", RED))
W("update", o, "PUT은 UPDATE로 바꿔요. %s가 네 개라 값도 네 개를 순서대로 담아야 해서 values라는 이름으로 따로 적었어요. 마지막 product_id는 WHERE id = %s 자리예요. RETURNING 덕분에 바뀐 줄을 바로 받아요. WHERE에 맞는 줄이 없으면 UPDATE는 아무것도 바꾸지 않고 RETURNING도 줄이 없어서 fetchone()이 None이에요. 그래서 7강처럼 먼저 찾아볼 필요 없이 None이면 404를 보내요. 지우개 값을 5500원으로 바꾸고, 없는 9번을 바꾸려 하면 404예요. 헤더 네 줄은 줄였어요." + REALN)

# DELETE ... RETURNING id (before try/except)
o = [sec("delete")] + head(P5, "DELETE … RETURNING id로 지운 줄이 있었는지 알아봐요")
a6, b6 = fn_range(NOFK, "def delete_product")
ed_ = PYED(96, 196, 1728, NOFK, a6, b6, 28)
o.append(ed_.html())
o.append(ed_.under(1, 2, "RETURNING id", DB))
o.append(tag(ed_.end(2) + 30, ed_.cy(2), "지운 줄의 id만 돌려받아요", lt(DB), 1, 24))
o.append(ed_.boxw(2, 4, "if row is None:", RED, 4))
rows = crows("fk500", "curl -i -X DELETE localhost:8000/products/5", 0) + crows("fk500", "curl -i -X DELETE localhost:8000/products/5", 1)
tc = T(96, ed_.top + ed_.h + 30, 1728, rows, 26, "터미널 · 고객", fade(3))
o.append(tc.html())
o.append(tc.box(3, 1, "204 No Content", RESP))
o.append(tc.box(4, tc.find("404"), "404 Not Found", RED))
o.append(caption(tc.top + tc.h + 24, "같은 DELETE를 두 번 보내면 처음은 204, 두 번째는 404예요 (2강과 같아요)", 5, SUB, 28))
W("delete", o, "지우기는 DELETE에 RETURNING id를 붙여요. 지운 줄이 있으면 그 id가 돌아오고, 없으면 None이에요. 돌려줄 본문이 없는 204라서 함수 끝에 return이 없어요. 지우개 5번을 지우면 204, 같은 요청을 한 번 더 보내면 이미 없어서 404예요. 2강에서 연습 서버로 본 것과 같아요. 이 코드는 아직 try가 없는 중간 모양이고, 이 장의 출력도 이 코드로 받았어요. 주문이 있는 상품을 지우면 어떻게 되는지는 6파트에서 봐요. 헤더 네 줄은 줄였어요." + REALN)

# orders
o = [sec("orders")] + head(P5, "주문 두 함수도 같은 방법이에요. 상품을 SELECT로 찾고 주문을 INSERT해요")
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
tc = T(1236, 196, 588, rows, 20, "터미널 · 고객", fade(4), min_fs=20)
o.append(tc.html())
o.append(tag(1236, eo2.cy(k_so) - 14, 'AS "soldOut" 덕분에 7강의 product["soldOut"]을 그대로 써요', SRV, 2, 26, lead=False, w=588))
o.append(tag(1236, eo2.cy(k_so + 3), "주문의 status는 표의 DEFAULT '접수'가 채워요", DB, 3, 26, lead=False, w=588))
W("orders", o, "주문 쪽도 같은 방법이에요. 주문 목록은 ORDER_COLS로 SELECT해요. 주문을 받을 때는 먼저 상품을 SELECT로 찾고, 없으면 400, 품절이면 400을 보내요. 여기서 product[\"soldOut\"]은 7강 코드 그대로예요. PRODUCT_COLS가 sold_out을 soldOut으로 꺼내 주기 때문이에요. 그다음 INSERT로 주문을 넣는데, product_id와 qty만 넣어요. id는 IDENTITY가, status는 표의 DEFAULT '접수'가 채워요. RETURNING으로 받은 줄이 곧 응답이에요." + REALN)

# %s vs f-string
o = [sec("inject")] + head(P5, "고객이 보낸 값을 f-string으로 끼우면, 따옴표 하나에 SQL이 깨져요")
k0 = ln(FSTR, "def create_product") - 1
ef = PYED(96, 196, 1728, FSTR, k0, k0 + 6, 22)
o.append(ef.html())
o.append(ef.boxw(1, 3, "'{body.name}', {body.price}, {body.soldOut}", RED, 4))
o.append(tag(ef.end(3) + 26, ef.cy(3), "값을 글자 그대로 SQL에 붙여요", lt(RED), 1, 22))
cf, of_, sf = cmdout("fstring", "curl -i -X POST localhost:8000/products", 1)
tc = T(96, ef.top + ef.h + 24, 1728, no_headers([("cmd", cf)] + kinds(of_)), 22, "터미널 · 고객 (JSON의 \\u0027은 작은따옴표 ')", fade(2))
o.append(tc.html())
o.append(tc.mark(2, 0, "\\u0027", OR))
lines, cut = tb(sf, 3)
ts = S_(96, tc.top + tc.h + 18, 1728, lines[-3:], 20, attrs=fade(3))
o.append(ts.html())
o.append(ts.box(3, ts.find("'유자'차'"), "'유자'차'", RED))
cp, op, _ = cmdout("percent", "curl -i -X POST localhost:8000/products")
body_ok = kinds(op)[-1][1]
o.append(p(f"position:absolute;left:96px;top:{ts.top + ts.h + 26}px;width:1728px;font-size:28px;font-weight:700;color:{INK}", "%s로 넘기면 같은 값이 그대로 들어가요 → " + f'<span style="font-family:{MONO};font-size:26px;color:{SRV}">{e(body_ok)}</span>', rise(4)))
W("inject", o, "값을 넣을 때 %s 대신 f-string으로 끼우면 어떻게 될까요? 상품 이름 '{body.name}'처럼 따옴표로 감싸 붙인 코드예요. 평범한 지우개는 잘 들어가요. 그런데 이름에 작은따옴표가 든 유자'차를 보내면 SQL이 '유자'에서 끝나 버려서 문법 오류 500이 나요. 셸에서 작은따옴표 안에 작은따옴표를 쓰기 어려워서, JSON의 \\u0027로 작은따옴표를 보냈어요. 이 틈으로 고객이 SQL 문장을 끼워 넣어 데이터를 지우거나 훔치는 공격을 SQL 인젝션이라고 해요. SQL 9강에서 본 그 공격이에요. %s로 넘기면 psycopg가 값을 SQL과 따로 보내서, 같은 유자'차가 이름 그대로 저장돼요. 고객이 보낸 값은 반드시 %s로 넣어요. PRODUCT_COLS처럼 우리가 정한 글자만 f-string으로 끼워요. 서버 기록은 마지막 세 줄만 옮겼어요." + REALN)

# =====================================================================================================================
# Part 6: transactions and the foreign key
# =====================================================================================================================
P6 = "6. 트랜잭션과 오류 잡기"
o = [sec("tx")] + head(P6, "요청 하나 = with 블록 하나 = 트랜잭션 하나예요")
TXL = [("BEGIN;", "첫 SQL을 보내면 시작", CONN), ("INSERT INTO orders …;", "conn.execute(sql, …)", DB), ("COMMIT;", "블록이 무사히 끝나면", SRV), ("ROLLBACK;", "블록 안에서 오류가 나면", RED)]
o.append(p(f"position:absolute;left:96px;top:200px;font-size:30px;font-weight:900;color:{GRAY}", "SQL 8강 psql에서 친 것"))
o.append(p(f"position:absolute;left:984px;top:200px;font-size:30px;font-weight:900;color:{CONN}", "오늘 psycopg가 대신 하는 것"))
for k, (s_, py_, c) in enumerate(TXL):
    y = 270 + k * 128
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:760px;height:96px;box-sizing:border-box;padding:0 30px;border-radius:14px;background:#FFFFFF;border:3px solid {LINE};font-family:{MONO};font-size:32px;line-height:90px;font-weight:700;color:{c}", e(s_), rise(1 + k)))
    o.append(arrow(870, y + 48, 970, y + 48, c, 1 + k, 4, 16))
    o.append(p(f"position:absolute;left:984px;top:{y}px;width:840px;height:96px;box-sizing:border-box;padding:0 30px;border-radius:14px;background:#FFFFFF;border:3px solid {c};font-size:30px;line-height:90px;font-weight:700;color:{c}", e(py_), rise(1 + k)))
eg2 = PYED(984, 790, 840, S136, 14, 16, 24, attrs=fade(5))
o.append(eg2.html())
o.append(p(f"position:absolute;left:96px;top:810px;width:820px;font-size:28px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", "요청 함수가 오류로 멈추면<br>그 요청에서 보낸 SQL은 모두 없던 일이 돼요", rise(5)))
W("tx", o, "SQL 8강에서 psql로 BEGIN, COMMIT, ROLLBACK을 직접 쳤어요. 오늘은 psycopg의 with 블록이 그 일을 대신해요. 첫 SQL을 보내면 트랜잭션이 시작되고, with 블록이 무사히 끝나면 COMMIT, 블록 안에서 오류가 나면 ROLLBACK이에요. get_conn의 with 블록은 요청 하나 동안 열려 있으니까, 요청 하나가 트랜잭션 하나예요. 경로 함수에서 오류가 나면 FastAPI가 그 오류를 get_conn의 yield 자리로 돌려보내서, with 블록이 오류로 끝나고 ROLLBACK돼요. SQL 8강의 \"모두 되거나 모두 안 되거나\"가 요청 하나 단위로 지켜져요. 다음 장에서 실제로 확인해요.")

# tx demo
o = [sec("tx_demo")] + head(P6, "INSERT 다음 줄에서 오류가 나면, 주문은 표에 남지 않아요")
k1 = ln(TXC, "    sql = f\"\"\"") if False else ln(TXC, "    INSERT INTO orders") - 1
et = PYED(96, 196, 1728, TXC, k1, k1 + 6, 24)
o.append(et.html())
o.append(et.lsp(1, 4, 1, DB))
o.append(et.boxw(2, 5, 'new["product_id"]', RED, 4))
o.append(tag(et.end(5) + 30, et.cy(5), 'RETURNING의 키는 "productId"예요', lt(RED), 2, 24))
o.append(lspot_off(3))
cc, co, cs = cmdout("tx", "curl -i -X POST localhost:8000/orders")
tc = T(96, et.top + et.h + 24, 840, no_headers([("cmd", cc)] + kinds(co)), 20, "터미널 · 고객", fade(3))
lines, cut = tb(cs, 3)
ts = S_(984, et.top + et.h + 24, 840, lines[-3:], 20, attrs=fade(3))
tc.h = ts.h = max(tc.h, ts.h)   # drawn below: the pair shares one height
o.append(tc.html())
o.append(ts.html())
o.append(ts.box(3, len(ts.lines) - 1, "KeyError: 'product_id'", RED))
pq = row_of("tx", "docker exec")
tq = T(96, max(tc.top + tc.h, ts.top + ts.h) + 24, 1000, [("cmd", pq["cmd"])] + kinds(clean(pq["out"])), 22, "터미널 · shop-api", fade(4))
cf2, of2, _ = cmdout("tx_fixed", "curl -X POST localhost:8000/orders")
tf = T(1140, tq.top, 684, [("cmd", cf2), ("out", of2)], 20, "그 줄을 지우고 다시 보내면", fade(5))
tq.h = tf.h = max(tq.h, tf.h)
o.append(tq.html())
o.append(tq.box(4, len(tq.lines) - 1, "(0 rows)", SRV))
o.append(tf.html())
o.append(tf.box(5, len(tf.lines) - 1, '"id":2', OR, pad=4))
W("tx_demo", o, "일부러 INSERT 다음 줄에 실수를 넣었어요. 받은 줄의 키는 RETURNING에서 바꾼 productId인데 SQL 이름 product_id로 꺼내서 KeyError가 나요. 고객은 500을 받아요. 그럼 INSERT는 이미 실행됐는데 주문이 표에 남았을까요? psql로 보면 0줄이에요. 오류가 get_conn의 with 블록까지 올라가서 ROLLBACK됐어요. 그 줄을 지우고 같은 주문을 보내면 이번에는 들어가는데, id가 1이 아니라 2예요. SQL 2강에서 본 것처럼 실패한 INSERT도 IDENTITY 번호를 하나 써요. 번호가 건너뛰어도 괜찮아요. 서버 기록은 마지막 세 줄, 헤더는 줄였어요." + REALN + PSQLN)

# FK -> 500
o = [sec("fk500")] + head(P6, "주문이 있는 상품을 지우면 외래 키에 막혀 500이 나요")
ek = PYED(96, 196, 1728, NOFK, a6, b6, 26)
o.append(ek.html())
o.append(ek.tint(1, 3, 1, RED, 0.22))
rows = crows("fk500", "curl -X POST localhost:8000/orders") + crows("fk500", "curl -i -X DELETE localhost:8000/products/1")
tc = T(96, ek.top + ek.h + 24, 1728, rows, 22, "터미널 · 고객", fade(2))
o.append(tc.html())
o.append(tc.box(2, tc.find("500"), "500 Internal Server Error", RED))
_, _, sk = cmdout("fk500", "curl -i -X DELETE localhost:8000/products/1")
lines, cut = tb(sk, 2)
ts = S_(96, tc.top + tc.h + 20, 1728, lines[-2:], 21, attrs=fade(3))
o.append(ts.html())
o.append(ts.under(3, 0, "psycopg.errors.ForeignKeyViolation", RED))
o.append(ts.box(4, 1 if len(ts.lines) > 1 else 0, 'Key (id)=(1) is still referenced from table "orders".', RED) if any("Key (id)" in t for _, t in ts.lines) else "")
W("fk500", o, "스프링노트를 두 개 주문한 뒤 스프링노트 상품을 지워 봐요. 고객은 500을 받아요. 서버 기록 맨 아래가 psycopg.errors.ForeignKeyViolation이에요. 주문 표가 1번 상품을 가리키고 있어서 지울 수 없다는 뜻이에요. 3파트에서 본 REFERENCES가 지켜 준 거예요. 데이터베이스는 할 일을 했지만, 고객은 무엇이 잘못됐는지 모르는 500을 받아요. 500은 서버 문제라는 번호인데, 이번 일은 고객이 고칠 수 있는 요청이라 4xx가 맞아요. 서버 기록은 마지막 두 줄만 옮겼어요." + REALN)

# FK -> 400 with try/except
o = [sec("fk400")] + head(P6, "1강의 try와 except로 잡아서, 400과 할 일을 알려 줘요")
a8, b8 = fn_range(S136, "def delete_product")
ex = PYED(96, 196, 1728, S136, a8, b8, 25)
o.append(ex.html())
o.append(ex.tint(1, 3, 6, SRV, 0.18))
o.append(ex.under(2, 5, "except psycopg.errors.ForeignKeyViolation:", RED))
o.append(tag(ex.end(5) + 30, ex.cy(5), "이 오류만 잡아요", lt(RED), 2, 24))
rows = crows("fk400", "curl -i -X DELETE localhost:8000/products/1") + crows("fk400", "curl -X PUT localhost:8000/products/1")
tc = T(96, ex.top + ex.h + 24, 1728, rows, 22, "터미널 · 고객", fade(3))
o.append(tc.html())
o.append(tc.box(3, 1, "400 Bad Request", RED))
o.append(tc.mark(4, len(tc.lines) - 1, '"soldOut":true', SRV))
W("fk400", o, "1강에서 배운 try와 except를 써요. DELETE를 보내는 줄을 try로 감싸고, except에는 받을 오류 이름 psycopg.errors.ForeignKeyViolation을 적어요. 그 안에서 6강의 HTTPException으로 400과 할 일을 담은 detail을 보내요. 1강에서처럼 적은 오류만 잡아요. 다른 오류는 그대로 500이 돼서 서버 기록에 남아요. 이제 같은 요청에 400과 품절로 바꿔 달라는 말이 와요. 그 말대로 PUT으로 soldOut을 true로 보내면 스프링노트가 품절이 되고, 지난 주문은 표에 그대로 남아요. 헤더 네 줄은 줄였어요." + REALN)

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
    tc = T(96, ee.top + ee.h + 28, 1728, no_headers([("cmd", cc)] + kinds(co)), 28, "터미널 · 고객", fade(2))
    o.append(tc.html())
    ts = S_(96, tc.top + tc.h + 28, 1728, err_tail(cs, tail), 28, attrs=fade(3))
    o.append(ts.html())
    i_r = ts.find(ring_text)
    o.append(ts.box(4, i_r, ring_text, RED))
    if extra:
        o += extra(ts)
    o.append(p(f"position:absolute;left:96px;top:{ts.top + ts.h + 32:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", e("고치기: " + fix), rise(5)))
    W(sid, o, notes)


err_slide("e_conn", "데이터베이스가 꺼져 있거나 포트가 다르면 Connection refused", [S136[5].replace("port=5432", "port=5433")], 6, (0, "port=5433"), "e_port", 2,
          "Connection refused", "docker start my-pg로 켜고, DSN의 port를 docker run의 -p와 맞춰요",
          "my-pg가 꺼져 있으면 서버는 켜지지만 요청마다 500이에요. 연결은 요청이 올 때 여니까요. 서버 기록 끝에 Connection refused와, 서버가 그 주소에서 받고 있느냐는 물음이 찍혀요. localhost는 ::1과 127.0.0.1 두 주소라서, 그 아래에 주소마다 실패한 까닭이 더 붙어요. psycopg.로 시작하는 줄을 찾으면 돼요. 이 장은 데이터베이스를 끄지 않고, DSN의 포트를 아무도 받지 않는 5433으로 바꿔서 같은 문구를 얻었어요. 포트를 잘못 적어도 똑같이 나요. docker ps로 my-pg가 켜져 있는지, DSN의 port가 docker run의 -p와 같은지 봐요." + REALN)
err_slide("e_pw", "비밀번호가 다르면 password authentication failed", [S136[5].replace("password=cafe1234", "password=shop")], 6, (0, "password=shop"), "e_pw", 1,
          "password authentication failed", "DSN의 password를 docker run의 POSTGRES_PASSWORD와 같게 적어요",
          "DSN의 비밀번호가 컨테이너를 만들 때 적은 POSTGRES_PASSWORD와 다르면, 데이터베이스가 연결을 거절해요. 문구는 password authentication failed for user postgres예요. 이번에도 연결은 요청마다 여니까 서버는 켜지고 요청이 500이에요. docker run 명령의 -e POSTGRES_PASSWORD 값을 DSN에 그대로 적어요. 볼륨에 이미 데이터가 있는 컨테이너는 처음 만들 때의 비밀번호를 계속 써요. 주소마다 실패한 까닭을 적은 아래 줄은 줄였어요." + REALN)


def _dt(ts):
    pq = row_of("e_table", "docker exec")
    tq = T(1140, ts.top - 230, 684, [("cmd", pq["cmd"]), ("err", clean(pq["out"]))], 20, "터미널 · shop-api", fade(4))
    return [tq.html()]


err_slide("e_table", "shop.sql을 넣지 않으면 relation \"products\" does not exist", [S136[51]], 52, None, "e_table", 3,
          'relation "products" does not exist', "shop.sql을 docker exec -i … < shop.sql로 넣어요. DSN의 dbname도 shop_demo인지 봐요",
          "서버도 켜지고 데이터베이스에 연결도 되는데, SELECT에서 500이 나요. 문구는 UndefinedTable, products라는 표가 없다는 뜻이에요. psql로 표 목록을 보면 하나도 없어요. shop.sql을 넣지 않았거나, DSN의 dbname이 shop.sql을 넣은 데이터베이스와 다를 때 나요. 3파트의 docker exec -i 명령으로 shop.sql을 넣으면 고쳐져요. 이 장면은 표 두 개를 지운 뒤 같은 요청을 보내 얻었어요." + REALN + PSQLN, extra=None)
o = [sec("e_quote")] + head(P7, '큰따옴표를 빼면 soldout이 돼서 응답 검사에서 500이에요')
eq = PYED(96, 196, 1728, S136, 8, 8, 34, lines=[S136[7].replace('AS "soldOut"', "AS soldOut")])
o.append(eq.html())
o.append(eq.boxw(1, 0, "AS soldOut", RED, 4))
cc, co, cs = cmdout("noquote", "curl -i localhost:8000/products")
tc = T(96, eq.top + eq.h + 28, 1728, no_headers([("cmd", cc)] + kinds(co)), 28, "터미널 · 고객", fade(2))
o.append(tc.html())
i_v = next(k for k, l in enumerate(cs) if l.startswith("fastapi.exceptions.ResponseValidationError"))
ts = S_(96, tc.top + tc.h + 28, 1728, cs[i_v:i_v + 3], 20, attrs=fade(3))
o.append(ts.html())
o.append(ts.box(4, 0, "ResponseValidationError", RED))
o.append(ts.mark(4, 1, "'soldOut'", OR))
o.append(ts.mark(4, 1, "'soldout': False", RED))
o.append(p(f"position:absolute;left:96px;top:{ts.top + ts.h + 32:.0f}px;width:1728px;font-size:32px;line-height:1.45;font-weight:700;color:{SRV};word-break:keep-all", e('고치기: AS "soldOut"처럼 큰따옴표로 감싸요. 바깥은 작은따옴표 문자열이에요'), rise(5)))
W("e_quote", o, "PRODUCT_COLS에서 soldOut의 큰따옴표를 빼면 데이터베이스는 오류 없이 soldout이라는 이름으로 줄을 줘요. 문제는 그다음이에요. 응답 모델 Product는 soldOut 칸을 기다리는데 딕셔너리에는 soldout밖에 없어서, FastAPI가 응답을 검사하다가 ResponseValidationError를 내요. 고객이 아니라 서버가 잘못 만든 응답이라 500이에요. 오류 문구의 loc가 soldOut 칸, input에 soldout: False가 보여요. 상품 네 개 모두 걸려서 4 validation errors예요. 화면에는 첫 줄만 옮겼어요. 이름이 하나라도 어긋나면 이 오류가 나니, PRODUCT_COLS와 응답 모델의 칸 이름을 나란히 놓고 비교해요." + REALN)

# =====================================================================================================================
# Part 8: real situations
# =====================================================================================================================
P8 = "8. 실제 상황"
o = [sec("x_restart")] + head(P8, "지우개를 등록하고 서버를 껐다 켜도, 그대로 남아요")
RS = SC["restart"]
cmds = [r for r in RS if "cmd" in r]
rows = [("cmd", cmds[0]["cmd"]), ("out", clean(cmds[0]["out"])), ("cmd", cmds[1]["cmd"]), ("out", clean(cmds[1]["out"]))]
t1 = T(96, 196, 1728, rows, 22, "터미널 · 고객")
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
t2 = T(96, ts.top + ts.h + 20, 1728, rows, 22, "터미널 · 고객", fade(3))
o.append(t2.html())
o.append(t2.box(4, t2.find("지우개"), '{"id":5,"name":"지우개","price":5200,"soldOut":false}', SRV))
o.append(t2.box(4, len(t2.lines) - 1, '{"id":1,"productId":5,"qty":1,"status":"접수"}', SRV))
W("x_restart", o, "첫 장면을 다시 해 봐요. 지우개를 등록하고 한 개 주문한 뒤, 서버 터미널에서 Ctrl+C로 서버를 끄고 uv run fastapi dev로 다시 켜요. 상품 목록에 지우개가 5번으로 그대로 있고, 주문도 남아 있어요. 이제 상품과 주문은 서버 프로세스가 아니라 my-pg 컨테이너 안 데이터베이스에 있어요. main.py를 저장해서 서버가 다시 켜져도, 컴퓨터를 다시 켜도 컨테이너만 다시 켜면 남아 있어요. 서버 터미널의 시작 안내 줄은 줄였어요." + REALN)

o = [sec("x_psql")] + head(P8, "psql로 보면, API가 돌려준 줄이 표에 그대로 있어요")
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
o.append(caption(t2.top + t2.h + 30, "API로 넣은 줄을 psql에서, psql로 고친 줄을 API에서 볼 수 있어요. 같은 표를 보고 있으니까요", 5, SUB, 28))
W("x_psql", o, "다른 터미널에서 psql로 같은 표를 열어 봐요. API로 등록한 지우개가 5번 줄에 있고, 주문 표에는 5번 상품을 한 개 주문한 줄이 있어요. 이름만 SQL 이름 product_id와 sold_out이에요. 반대로 psql에서 UPDATE로 값을 바꾸면 API로 받을 때도 바뀐 값이 와요. 서버와 psql이 같은 데이터베이스를 보고 있어서예요. 데이터가 이상할 때 psql로 표를 직접 보는 습관을 들여요." + PSQLN)

# 2강's curl, unchanged
o = [sec("x_lesson2")] + head(P8, "2강에서 연습 서버에 보낸 curl을 그대로 보내 봐요")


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
o.append(caption(920, "주소와 메서드는 같아요. 오류 본문 키가 error에서 detail로, 형식 오류가 400·415에서 422로 바뀌었어요", 2, SUB, 26))
W("x_lesson2", o, "2강에서 연습 서버에 보낸 curl을 우리 서버에 그대로 보내 봤어요. 주소와 메서드, 성공했을 때의 본문 모양은 같아요. 다른 점은 세 가지예요. 오류 본문의 키가 연습 서버는 error, FastAPI는 detail이에요. maxPrice에 글자를 보내거나 Content-Type 없이 본문을 보내면, 연습 서버는 직접 정한 400과 415를 보냈고 FastAPI는 검사에 걸렸다는 422를 보내요. 그리고 연습 서버는 2강에서 Location 헤더로 새 주문의 주소를 알려 줬는데, 우리 서버는 그 헤더를 넣지 않았어요. 성공한 응답의 JSON은 연습 서버가 띄어 쓴 모양이고 FastAPI는 붙여 쓴 모양이라 글자 사이 빈칸만 달라요. 왼쪽 칸은 2강 덱을 만들 때 실제로 받은 응답이고, 길어서 뒤를 줄였어요." + REALN)

# =====================================================================================================================
# wrap-up
# =====================================================================================================================
PW = "정리"
o = [sec("trouble")] + head(PW, "막힐 때 보는 표")
cols = [("서버 기록의 오류 줄", 700), ("원인", 520), ("해결", 508)]
TRB = [("OperationalError … Connection refused", "my-pg가 꺼졌거나 포트가 달라요", "docker start my-pg, DSN의 port"),
       ("password authentication failed", "DSN 비밀번호가 달라요", "POSTGRES_PASSWORD와 같게"),
       ('UndefinedTable: relation "products" …', "shop.sql을 안 넣었어요", "docker exec -i … < shop.sql"),
       ("ResponseValidationError … 'soldout'", "AS soldOut에 큰따옴표가 없어요", 'AS "soldOut"'),
       ("OperationalError: the connection is closed", "get_conn에서 yield 대신 return", "yield conn"),
       ("ForeignKeyViolation", "주문이 있는 상품을 지웠어요", "try/except로 400, 품절로 바꾸기"),
       ("SyntaxError at or near …", "값을 f-string으로 끼웠어요", "%s와 튜플로 넘기기")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in TRB], 23, 92, colors={(r, 0): RED for r in range(len(TRB))}, mono_cols=(0, 2)))
W("trouble", o, "오늘 만난 오류를 한 표에 모았어요. 고객 쪽에는 500만 보이니, 서버 터미널에서 psycopg.나 fastapi.로 시작하는 줄로 찾아요. 위 세 줄은 데이터베이스 준비 문제, 가운데 두 줄은 코드의 이름과 yield 문제, 아래 두 줄은 데이터베이스 규칙과 값을 넣는 방법 문제예요.")

o = [sec("recap")] + head(PW, "7강의 리스트 자리에 SQL이 들어갔어요")
cols = [("할 일", 300), ("7강: 파이썬 리스트", 640), ("8강: PostgreSQL", 788)]
RCP = [("목록", "return products", "SELECT … fetchall()"), ("하나", "find_product() → None", "SELECT … WHERE id = %s → fetchone()"),
       ("만들기", "next_product_id(), append", "INSERT … RETURNING (IDENTITY)"), ("바꾸기", "product.update(…)", "UPDATE … RETURNING"),
       ("지우기", "products.remove(product)", "DELETE … RETURNING id"), ("연결", "없음", "conn=Depends(get_conn)")]
o.append(table(96, 196, 1728, cols, [[e(c) for c in r] for r in RCP], 25, 76, attrs=STAGGER(1, 80), colors={(r, 2): DB for r in range(len(RCP))}, mono_cols=(1, 2)))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:790px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 36px">'
         + p(f"font-size:28px;font-weight:700;color:{RC};white-space:nowrap", "다음 강의")
         + p(f"font-size:28px;line-height:1.45;color:{INK}", "9강에서는 이 API를 React와 Next.js 화면에 붙여요. React 13강의 products.json 자리에 우리 서버가 들어가요.") + '</div>')
W("recap", o, "오늘 바뀐 곳을 7강 코드와 나란히 놓았어요. 함수 이름, 주소, 응답 모델, 오류 처리는 그대로이고, 리스트를 다루던 줄만 SQL로 바뀌었어요. 목록은 fetchall, 하나는 fetchone과 None, 만들기와 바꾸기와 지우기는 RETURNING으로 결과를 바로 받아요. find_product와 next_product_id는 데이터베이스가 대신해서 지웠어요. 연결은 get_conn과 Depends로 요청마다 빌려요. 다음 9강에서는 이 API를 React와 Next.js 화면에 붙여요. React 13강에서 products.json을 받던 자리에 오늘 만든 서버가 들어가요.")

# ---------- order and toc ----------
PARTS = [("Lightbulb", RED, "왜 데이터베이스에 저장하나요", "why", "file_db"), ("Search", SRV, "큰 그림", "big", "borrow"),
         ("Settings", DB, "데이터베이스 준비하기", "prep", "dsn"), ("Link", CONN, "연결을 빌려주는 get_conn", "get_conn", "ret"),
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
t.append(f'<p style="position:absolute;left:96px;top:{210 + 4 * 150 + 40}px;width:1728px;font-size:28px;line-height:1.5;color:{SUB}">{page.get("trouble", 0)}–{page.get("recap", 0)}쪽은 막힐 때 보는 표와 정리예요.</p>')
with open(os.path.join(OUT, "toc.html"), "w") as f:
    f.write("\n".join(t) + "\n<aside>" + e("1파트는 7강 서버가 다시 켜지며 지우개와 주문을 잊는 장면에서 시작해서, 파일 대신 데이터베이스를 쓰는 이유를 봐요. 2파트는 FastAPI와 PostgreSQL 사이의 큰 그림, 3파트는 my-pg와 shop.sql, psycopg, DSN을 준비해요. 4파트는 연결을 빌려주는 get_conn과 Depends, 5파트는 경로 함수를 하나씩 SQL로 바꿔요. 6파트는 트랜잭션과 외래 키 오류 잡기, 7파트는 자주 나는 오류, 8파트는 실제 상황이에요.") + "</aside>\n</section>\n")
deck = {"v": 4, "createdOnFiles": {"v": 1, "at": "2026-12-21T06:00:00Z"}, "lists": "js", "title": "PostgreSQL에 저장하기", "order": ORDER, "sections": SECTIONS,
        "faces": {"noto-sans-kr": {"family": "Noto Sans KR", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap"},
                  "jetbrains-mono": {"family": "JetBrains Mono", "href": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"}},
        "designSystems": []}
with open(os.path.join(OUT, "deck.json"), "w") as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(ORDER), "slides")
