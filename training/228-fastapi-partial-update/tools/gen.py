"""Generates every slide of "보낸 필드만 고치기" (FastAPI 28강) and slides/deck.json.

Story: a clerk raises the price of the pen with PUT and the sold-out flag and the restock memo are gone, so customers order a pen the shop
does not have. Part 2 makes PATCH: model_dump() alone writes NULL, exclude_unset keeps only what was sent, and UPDATE names only those columns.
Part 3 tells a missing value from null (exclude_none cannot clear a memo, a null price is a 500, MISSING fixes both). Part 4 is model_copy:
a sale preview that shows -500원 until the copy is checked again. Part 5 is why the next customer gets another customer's setting: a shallow
copy. Part 6 compares PUT, PATCH and an address per action.

Real output: tools/demo.py (tools/out/*.txt). Code is read from start/ and project/. Lines cut from an output are drawn as one dim "…" row.
Roles: what was sent blue, kept green, lost or wrong red, null orange, copies purple.
Usage: python3 tools/gen.py slides
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa: E402,F403
import llmdeck  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
llmdeck.RC = "#3F5873"
d = Deck(sys.argv[1], "보낸 필드만 고치기", subject="FastAPI", n=28, created="2026-12-31T02:00:00Z")
SENT, KEEP, LOST, NUL, CP = BL, GR, RED, OR, PUR
FOLDER = "shop-format"
ORDER = ["cover", "toc", "put", "order_pen", "whole", "model", "plain", "options", "unset", "patch", "sql", "three", "none", "null500", "missing", "after", "jsonmode",
         "sale", "minus", "check", "which", "leak", "copies", "trycopy", "deep", "time", "nested", "nestfix", "ways", "traps", "trouble", "recap", "cheatsheet"]


def P(name, *spec):
    return pick(HERE, name, *spec)


def S(path, start=None, n=None, dedent=0):
    return src(HERE, path, start, n, dedent)


def body(name):
    return out_lines(HERE, name)[-1]


CURL = """curl -X PATCH localhost:8000/products/2 -H "Authorization: Bearer $BOSS" --json '%s'"""
PEN = [("name", "볼펜"), ("price", "5000"), ("soldOut", "true"), ("memo", "1월 8일 입고")]

# =====================================================================================================================
art = [T(1010, 250, "가격만 고치려고 보낸 요청", 34, "#DDE2EC", attrs=rise(1)),
       cells(1010, 304, [("price", "5300", SENT, "on")], 300, 100),
       T(1010, 470, "저장된 볼펜", 34, "#DDE2EC", attrs=rise(2)),
       cells(1010, 524, [("price", "5300", SENT, "on"), ("soldOut", "true", KEEP, "on")], 300, 100, attrs=rise(2)),
       cells(1010, 638, [("name", "볼펜", KEEP, "on"), ("memo", "1월 8일 입고", KEEP, "on")], 300, 100, attrs=rise(2))]
d.cover(["보낸 필드만", "고치기"], ["PATCH, model_dump, model_copy,", "얕은 복사와 깊은 복사"], art,
        "쇼핑몰에서 상품 가격 하나만 고치는 요청을 만들어요. 7강에서 만든 PUT은 상품을 통째로 바꾸기 때문에, 가격만 보내면 나머지 값이 기본값으로 돌아가요. PATCH는 보낸 값만 고쳐요. PATCH를 만들 때는 Pydantic 모델을 딕셔너리로 꺼내는 model_dump를 쓰고, 고친 결과를 저장하지 않고 미리 볼 때는 사본을 만드는 model_copy를 써요. 사본의 안쪽 값을 고치려면 얕은 복사와 깊은 복사의 차이도 알아야 해요. 28강부터 31강까지 네 편에서는 실무에서 요청과 응답을 다룰 때 자주 쓰는 방법을 차례로 배워요. 7강, 8강, 12강, 13강을 들었으면 따라 할 수 있어요.")

# =====================================================================================================================
E1 = "1. PUT으로 가격만 고치기"
o = d.page("put", E1, "가격만 고쳤는데 볼펜의 품절이 풀렸어요")
t = Term(96, 200, 1728, [("cmd", "curl localhost:8000/products/2"), ("out", body("pen_before")), ("", ""),
                         ("cmd", """curl -X PUT localhost:8000/products/2 -H "Authorization: Bearer $BOSS" --json '{"name": "볼펜", "price": 5300}'"""), ("out", body("put_price"))], 27, "터미널 · " + FOLDER, sid="put")
o += [t.html(), t.box(1, 1, '"soldOut":true', KEEP), t.box(2, t.find('"soldOut":false'), '"soldOut":false', LOST), t.box(2, t.find('"memo":null'), '"memo":null', LOST)]
o.append(sides(96, 200 + t.h + 50, 1728, [("품절과 입고 안내가 사라졌어요", "보내지 않은 soldOut과 memo에 ProductIn의 기본값 False와 None이 들어갔고, UPDATE 문이 네 열을 모두 바꿨어요.", LOST, 2),
                                          ("응답은 200이에요", "담당자가 응답 본문을 읽지 않으면 품절이 풀린 것을 알 수 없어요.", INK, 3)], 40, 34))
d.save("put", o, "상품 담당자가 볼펜 가격을 5000원에서 5300원으로 올리려고 해요. 이름과 새 가격만 적어서 PUT으로 보냈더니 200이 왔고 가격도 바뀌었어요. 그런데 품절이 false로 바뀌고, 1월 8일 입고라는 안내도 사라졌어요. ProductIn 모델에는 soldOut의 기본값이 False, memo의 기본값이 None이라고 적혀 있어요. 보내지 않은 필드에는 이 기본값이 들어가고, UPDATE 문은 네 열을 모두 바꿔요. 슬라이드에 나오는 출력은 파이썬 3.15.3, FastAPI 0.168.3, Pydantic 2.14.4로 실제로 실행한 결과예요.", part=("p1", "PUT으로 가격만 고치기"))

o = d.page("order_pen", E1, "창고에 없는 볼펜이 주문돼요")
t = Term(96, 200, 1728, [("cmd", """curl -i localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 2}'""")] + P("order_pen", ("ok", "HTTP/1.1"), ("dim", "…"), ("out", '{"id"')), 29, "터미널 · 고객 haneul의 주문", sid="order_pen")
o += [t.html(), t.box(1, 1, "201 Created", LOST)]
y = 200 + t.h + 60
for k, (h, b_, col) in enumerate((("고객", "주문 접수 안내를 받았지만 상품은 오지 않아요.", LOST), ("상담 직원", "주문을 하나씩 취소하고 사과 문자를 보내요.", LOST), ("개발자", "서버에 오류 기록이 없어서 원인을 찾기 어려워요.", LOST))):
    s_, _ = side(96 + k * 588, y, 552, h, b_, col, 2 + k, 34)
    o.append(s_)
o.append(caption(880, "가격을 고친 요청과 잘못 받은 주문이 모두 성공으로 기록돼서, 고객이 문의할 때까지 아무도 몰라요.", 5))
d.save("order_pen", o, "품절이 풀린 볼펜을 고객이 주문했어요. 원래는 409로 막혀야 하는데 201이 왔어요. 고객은 주문이 접수됐다고 알고 기다리고, 상담 직원은 나중에 주문을 취소해야 해요. 서버 기록에는 가격을 고친 PUT도 200, 주문도 201로 남아서 오류가 없어요. 오류 없이 값만 지워지는 문제는 테스트로 미리 찾아야 해요. 그 테스트는 실습 마지막에 실행해요.")

o = d.page("whole", E1, "PUT은 통째로 바꾸고 PATCH는 보낸 값만 고쳐요")
for r, (m, sent, after, note_, col) in enumerate((("PUT", [("name", "볼펜", SENT, "on"), ("price", "5300", SENT, "on"), ("soldOut", "안 보냄", GRAY, "off"), ("memo", "안 보냄", GRAY, "off")],
                                                   [("name", "볼펜", SENT, "on"), ("price", "5300", SENT, "on"), ("soldOut", "false", LOST, "on"), ("memo", "null", LOST, "on")], "빠진 값은 기본값으로 저장", LOST),
                                                  ("PATCH", [("name", "안 보냄", GRAY, "off"), ("price", "5300", SENT, "on"), ("soldOut", "안 보냄", GRAY, "off"), ("memo", "안 보냄", GRAY, "off")],
                                                   [("name", "볼펜", KEEP, None), ("price", "5300", SENT, "on"), ("soldOut", "true", KEEP, None), ("memo", "1월 8일 입고", KEEP, None)], "빠진 값은 저장된 그대로", KEEP))):
    y = 216 + r * 330
    a_ = rise(1 + r)
    o += [T(96, y + 26, m, 52, SENT, mono=True, attrs=a_), T(360, y - 2, "보낸 값", 26, SUB, attrs=a_), cells(520, y - 20, sent, 310, attrs=a_),
          T(360, y + 122, "저장된 값", 26, SUB, attrs=a_), cells(520, y + 104, after, 310, attrs=a_), T(520, y + 216, note_, 32, col, attrs=a_)]
o.append(caption(890, "PUT을 쓰려면 네 값을 모두 보내야 해요. 가격만 고치는 요청에는 PATCH를 써요.", 3))
d.save("whole", o, "두 메서드를 나란히 비교했어요. 위의 PUT은 보낸 내용으로 상품을 통째로 바꾸는 메서드예요. 서버 코드가 틀린 것은 아니고, 값을 모두 보내지 않은 요청이 문제였어요. 아래의 PATCH는 보낸 값만 고치고 나머지는 저장된 그대로 둬요. 7강에서 PATCH를 이름만 봤고, 16강에서는 주문 상태 하나를 바꿀 때 썼어요. 그때는 필드가 하나뿐이라 빠진 값을 신경 쓰지 않아도 됐어요. 상품은 필드가 네 개라서 어떤 값을 보냈는지 서버가 구분해야 해요.")

# =====================================================================================================================
E2 = "2. 보낸 값만 저장하기"
NONE_MODEL = "class ProductPatch(BaseModel):\n    name: str | None = None\n    price: int | None = Field(default=None, gt=0)\n    soldOut: bool | None = None\n    memo: str | None = None"
o = d.page("model", E2, "고칠 필드만 보내도 되는 모델 만들기")
c0 = Code(96, 200, 844, S("project/models.py", "class ProductIn", 5), "models.py · 지금 있는 모델", "py", 27)
c1 = Code(980, 200, 844, NONE_MODEL, "models.py · 새로 만들 모델", "py", 27, attrs=rise(1))
o += [c0.html(), c1.html(), c1.box(1, 1, "| None = None", SENT), c0.box(2, 1, "name: str", LOST), c0.box(2, 2, "Field(gt=0)", LOST)]
o.append(sides(96, 540, 1728, [("ProductIn", "이름과 가격이 꼭 있어야 해요. 가격만 보내면 422가 와요.", INK, 2), ("ProductPatch", "모든 필드에 기본값이 있어서 고칠 필드만 골라 보내면 돼요. 0원보다 커야 한다는 가격 규칙은 그대로 적어요.", SENT, 1)], 40, 34))
o.append(caption(850, "None은 임시로 넣은 기본값이에요. 3파트에서 더 정확한 기본값으로 바꿔요.", 3))
d.save("model", o, "수정 요청에 쓸 모델을 따로 만들어요. ProductIn은 새 상품을 등록할 때 쓰는 모델이라 이름과 가격이 꼭 있어야 해요. ProductPatch는 모든 필드에 기본값 None을 넣어서, 가격만 보내도 되고 품절만 보내도 돼요. 가격이 0원보다 커야 한다는 규칙은 수정할 때도 필요하니 그대로 적어요. 다른 API 코드에서도 모든 필드가 None인 수정 모델을 자주 볼 거예요. 이 모델에는 문제가 하나 남아 있고, 3파트에서 고쳐요.", part=("p2", "보낸 값만 저장하기"))

o = d.page("plain", E2, "model_dump()를 그대로 저장하면 500이 와요")
c = Code(96, 200, 1728, 'changes = body.model_dump()          # {"name": None, "price": 5300, "soldOut": None, "memo": None}', "products.py", "py", 28)
t = Term(96, 200 + c.h + 26, 1728, [("cmd", CURL % '{"price": 5300}')] + [("out", body("plain_500"))], 27, "터미널 · 요청을 보낸 쪽", sid="plain")
t2 = Term(96, 200 + c.h + t.h + 52, 1728, [("dim", "…"), ("err", out_lines(HERE, "plain_log")[0])], 24, "터미널 · 서버의 오류 기록", sid="plain", attrs=rise(1))
o += [c.html(), t.html(), t2.html(), c.box(2, 0, '"name": None', LOST), t2.box(2, 1, 'null value in column "name"', LOST)]
o.append(caption(850, "보내지 않은 이름까지 None으로 나와서 이름을 NULL로 바꾸려고 했어요. 데이터베이스가 막지 않았으면 이름이 지워졌을 거예요.", 3))
d.save("plain", o, "model_dump는 7강에서 상품을 저장할 때 쓴 메서드예요. Pydantic 모델을 딕셔너리로 바꿔요. 가격만 보냈는데 딕셔너리에는 필드 네 개가 모두 나와요. 보내지 않은 세 필드에는 기본값 None이 들어 있어요. 이 딕셔너리로 UPDATE 문을 만들었더니 이름을 NULL로 바꾸려다가 데이터베이스의 NOT NULL 제약에 걸려서 500이 왔어요. 이름 열에 NOT NULL이 없었다면 이름이 지워진 채 200이 왔을 거예요. 아래 오류 기록은 서버를 켠 터미널에 나온 마지막 줄이에요.")

o = d.page("options", E2, "model_dump() 옵션에 따라 남는 값이 달라요")
TD = out_lines(HERE, "try_dump")
import ast  # noqa: E402
D3 = [ast.literal_eval(l[l.index("{"):]) for l in TD[1:4]]
assert D3 == [{"name": None, "price": 5300, "memo": None}, {"price": 5300, "memo": None}, {"price": 5300}]
o.append(T(96, 206, "보낸 값", 30, SUB))
o.append(T(560, 198, e('{"price": 5300, "memo": null}'), 40, SENT, mono=True))
for r, (h, sub, dd, col) in enumerate((("model_dump()", "모든 필드", D3[0], LOST), ("exclude_unset=True", "보낸 필드만", D3[1], KEEP), ("exclude_none=True", "None이 아닌 필드만", D3[2], NUL))):
    y = 300 + r * 176
    o += [line(96, y, 1728), T(96, y + 32, h, 34, col, mono=True, attrs=rise(1 + r)), T(96, y + 88, sub, 30, SUB, attrs=rise(1 + r), weight=400)]
    its = [(n, "None" if dd[n] is None else str(dd[n]), col, "on") if n in dd else (n, "없음", GRAY, "off") for n in ("name", "price", "memo")]
    o.append(cells(560, y + 28, its, 400, 118, 32, 32, rise(1 + r)))
o.append(caption(860, "수정 요청에는 exclude_unset=True를 써요. memo에 보낸 null이 남아 있어야 안내 문구를 지울 수 있어요.", 4))
d.save("options", o, "try_dump.py를 실행한 결과를 그림으로 옮겼어요. 가격에는 5300을, memo에는 null을 보내고 name은 보내지 않았어요. 옵션 없이 model_dump를 호출하면 필드가 모두 나와요. exclude_unset을 True로 주면 보내지 않은 필드가 빠져요. unset은 값을 정하지 않았다는 뜻이에요. exclude_none은 값이 None인 필드를 모두 빼요. 보내지 않은 name과 일부러 null로 보낸 memo가 함께 사라져서 둘을 구분하지 못해요. 그래서 수정 요청에는 exclude_unset을 써요.")

o = d.page("unset", E2, "보낸 필드 이름은 model_fields_set에 남아요")
c = Code(96, 200, 1728, 'body = ProductPatch.model_validate_json(\'{"price": 5300}\')\n\nprint(body.model_fields_set)                   # {\'price\'}\nprint(body.model_dump(exclude_unset=True))     # {\'price\': 5300}', "보낸 필드 확인하기", "py", 30)
assert out_lines(HERE, "fields_set")[1] == "{'price'}"
o += [c.html(), c.box(1, 2, "model_fields_set", SENT), c.box(2, 3, "exclude_unset=True", KEEP)]
o.append(sides(96, 200 + c.h + 60, 1728, [("기본값과 같은 값을 보내도 남아요", "memo에 null을 보내면 기본값 None과 같지만, 보낸 필드로 기록돼서 딕셔너리에 나와요.", SENT, 3),
                                          ("비슷한 옵션 exclude_defaults", "기본값과 같은 필드를 빼요. null로 보낸 memo도 함께 빠지니 수정 요청에는 쓰지 않아요.", NUL, 4)], 44, 34))
o.append(why("FastAPI가 요청 본문으로 모델을 만들 때 어떤 필드가 있었는지 Pydantic이 함께 기록해요", 4))
d.save("unset", o, "Pydantic 모델에는 값과 별도로 어떤 필드를 받았는지도 기록돼요. model_fields_set을 출력하면 보낸 필드 이름이 나와요. exclude_unset은 이 목록에 있는 필드만 딕셔너리에 담아요. memo의 기본값도 None이고 보낸 값도 null이면 값은 같지만, 보냈다는 기록이 남아서 구분할 수 있어요. 이름이 비슷한 exclude_defaults는 기본값과 같은 값을 모두 빼요. 안내 문구를 지우려고 보낸 null도 빠져 버려요.")

o = d.page("patch", E2, "PATCH 요청을 처리하는 함수")
code = S("project/products.py", "SET = {", 6) + "\n\n" + S("project/products.py", '@router.patch("/{product_id}"', 11).replace("conn=Depends(get_conn, scope=\"function\")", "conn=…")
c = Code(96, 196, 1180, code, "products.py", "py", 24, FOLDER, lh=1.45)
o.append(c.html())
i1, i2, i3, i4 = c.find("changes = body"), c.find("if not changes"), c.find("columns ="), c.find("*changes.values()")
o += [c.band(1, i1, i1, SENT), c.band(2, i2, i2 + 1, NUL), c.band(3, i3, i3 + 1, KEEP), c.band(3, 0, 5, KEEP), c.band(4, i4, i4, SENT)]
o.append(sides(1320, 214, 504, [("SET", "필드 이름과 열 이름을 짝지어요. 목록에 있는 열만 고쳐요.", KEEP, 3), ("보낸 값만 꺼내기", "changes에는 price만 있어요.", SENT, 1),
                                ("빈 요청은 400", "고칠 값이 없으면 UPDATE 문을 만들 수 없어요.", NUL, 2), ("값은 %s로", "보낸 값을 SQL 문장에 직접 이어 붙이지 않아요.", SENT, 4)], 34, 32))
d.save("patch", o, "상품의 일부를 고치는 함수예요. 첫 줄에서 보낸 값만 딕셔너리로 꺼내요. 비어 있으면 고칠 값이 없으니 400으로 응답해요. 그다음 SET에서 보낸 필드에 해당하는 조각만 골라 쉼표로 이어요. 가격만 보냈으면 price = %s 하나만 남아요. SQL 문장에 들어가는 글자는 모두 우리가 SET에 적어 둔 것이고, 고객이 보낸 값은 %s 자리로 따로 전달돼요. 8강에서 배운 대로 SQL 인젝션을 막는 방법이에요. *changes.values()는 딕셔너리의 값을 차례로 펼쳐요. 없는 상품이면 404를 보내는 코드는 PUT과 같아서 뺐고, conn의 긴 설정도 점으로 줄였어요.")

o = d.page("sql", E2, "UPDATE 문에도 보낸 값만 들어가요")
import re as _re  # noqa: E402
Q = [_re.search(r"(UPDATE .*?) RETURNING", l)[1] for l in out_lines(HERE, "sql_price")]
for k, (h, q, col, order) in enumerate((("model_dump()로 만든 문장", Q[0], LOST, 1), ("exclude_unset=True로 만든 문장", Q[1], KEEP, 2))):
    y = 206 + k * 230
    o.append(T(96, y, h, 32, col, attrs=rise(order)))
    c = Code(96, y + 52, 1728, q, "데이터베이스가 받은 SQL", "sql", 28, attrs=rise(order))
    o.append(c.html())
o.append(sides(96, 690, 1728, [("다른 사람이 고친 값을 덮어쓰지 않아요", "담당자가 가격을 고치는 사이 창고 직원이 품절을 바꿔도, 서로 다른 열이라 둘 다 남아요.", KEEP, 3)], 40, 34))
o.append(caption(850, "두 사람이 같은 가격을 동시에 고치면 나중에 저장한 값만 남아요. 이 경우는 여기서 다루지 않아요.", 4))
d.save("sql", o, "PostgreSQL이 실제로 받은 SQL을 기록에서 가져왔어요. 뒤에 붙는 RETURNING은 잘랐어요. 위는 옵션 없이 만든 문장이라 네 열을 모두 바꾸려고 하고, 아래는 price 열 하나만 바꿔요. 달러 기호와 숫자는 값이 들어갈 자리예요. 보낸 열만 바꾸면 다른 사람이 동시에 고친 값을 덮어쓰지 않아요. 담당자가 가격을, 창고 직원이 품절을 거의 동시에 고쳐도 서로 다른 열이라 둘 다 저장돼요. 같은 열을 동시에 고칠 때는 버전 번호로 확인하는 방법이 따로 있는데, 여기서는 다루지 않아요.")

# =====================================================================================================================
E3 = "3. null과 빠진 값 구분하기"
o = d.page("three", E3, "필드를 빼는 것과 null을 보내는 것은 뜻이 달라요")
for k, (req, h, b_, col, kind) in enumerate((('{"price": 5300}', "memo를 뺐어요", "안내 문구를 그대로 둬요", KEEP, "off"), ('{"memo": null}', "memo에 null을 보냈어요", "안내 문구를 지워요", NUL, "on"), ('{"memo": "품절 임박"}', "memo에 글을 보냈어요", "새 안내 문구로 바꿔요", SENT, "on"))):
    x = 96 + k * 588
    o += [plate(x, 220, 552, 130, "#FFFFFF", col, 14, rise(1 + k), cell(e(req), 32, col, True), 4, kind == "off"),
          T(x, 384, h, 34, INK, attrs=rise(1 + k)), arrow(x + 40, 446, x + 40, 506, col, 1 + k, 5, 18), T(x, 524, b_, 40, col, attrs=rise(1 + k))]
o.append(T(96, 660, "지울 수 없는 필드도 있어요. 상품에는 이름과 가격이 꼭 있어야 하니, null이 오면 422로 거절해야 해요.", 34, INK, 1728, attrs=rise(4)))
o.append(caption(850, "JSON의 null은 파이썬에서 None이 돼요. 기본값도 None이면 값만 보고는 둘을 구분할 수 없어요.", 5))
d.save("three", o, "수정 요청에서 필드는 빠져 있거나, null이거나, 값이 들어 있어요. 빠져 있으면 그대로 두고, null이면 지우고, 값이 있으면 그 값으로 바꾸라는 뜻이에요. 볼펜이 입고되면 1월 8일 입고라는 안내를 지워야 하니 null을 보낼 일이 실제로 있어요. 반대로 이름과 가격은 지울 수 없어요. null을 지우라는 뜻으로 쓰는 약속은 RFC 7396 JSON Merge Patch라는 표준에도 나와요.", part=("p3", "null과 빠진 값 구분하기"))

o = d.page("none", E3, "exclude_none을 쓰면 안내 문구를 지울 수 없어요")
c = Code(96, 200, 1728, "changes = body.model_dump(exclude_none=True)", "products.py · 잘못 고친 예", "py", 28)
t = Term(96, 200 + c.h + 26, 1728, [("cmd", CURL % '{"memo": null, "soldOut": false}'), ("out", body("none_memo"))], 27, "터미널 · " + FOLDER, sid="none")
o += [c.html(), c.box(1, 0, "exclude_none=True", LOST), t.html(), t.box(2, t.find('"memo":"1월'), '"memo":"1월 8일 입고"', LOST)]
o.append(sides(96, 200 + c.h + t.h + 76, 1728, [("200이 왔지만 memo는 그대로예요", "품절은 풀렸는데 “1월 8일 입고”가 남아서, 고객은 아직 살 수 없는 상품으로 알아요.", LOST, 2),
                                                ("NULL 오류를 피하려다 생기는 실수예요", "앞의 500을 없애려고 None을 모두 빼면 지우려고 보낸 null도 사라져요.", INK, 3)], 40, 34))
d.save("none", o, "앞에서 본 500을 없애려고 None을 모두 빼는 exclude_none을 쓰는 경우가 많아요. 오류는 사라지지만 다른 문제가 생겨요. 볼펜이 입고돼서 품절을 풀고 안내 문구를 지우려고 했는데, 응답을 보면 안내 문구가 그대로 있어요. memo에 보낸 null이 저장하기 전에 빠졌기 때문이에요. 200이 왔으니 담당자는 지워졌다고 생각해요.")

o = d.page("null500", E3, "가격에 null을 보내면 여전히 500이에요")
t = Term(96, 200, 1728, [("cmd", CURL % '{"price": null}'), ("out", body("unset_null"))], 27, "터미널 · exclude_unset=True로 고친 뒤", sid="null500")
t2 = Term(96, 200 + t.h + 26, 1728, [("dim", "…"), ("err", out_lines(HERE, "unset_log")[0])], 24, "터미널 · 서버의 오류 기록", sid="null500")
o += [t.html(), t2.html(), t2.box(1, 1, 'null value in column "price"', LOST)]
y = 200 + t.h + t2.h + 70
c = Code(96, y, 1000, "price: int | None = Field(default=None, gt=0)", "models.py", "py", 28, attrs=rise(2))
o += [c.html(), c.box(2, 0, "| None", LOST)]
s_, _ = side(1150, y + 10, 674, "None을 허용한 것이 원인이에요", "필드를 빼도 된다고 적으려다 null까지 허용했어요. 검사를 통과한 null이 데이터베이스까지 갔어요.", LOST, 2, 32)
o.append(s_)
o.append(caption(886, "요청이 틀렸으니 500 대신 422가 와야 해요. 빠져도 되지만 null은 안 된다고 적을 방법이 필요해요.", 3))
d.save("null500", o, "exclude_unset으로 고친 코드에 가격을 null로 보내 봤어요. 보낸 필드라서 딕셔너리에 남고, 가격 열을 NULL로 바꾸려다가 데이터베이스에서 막혔어요. 고객이나 화면 개발자가 잘못 보낸 요청이니 422로 알려 줘야 하는데 500이 왔어요. 원인은 모델에 적은 int | None이에요. 필드를 빼도 된다고 하려면 기본값이 필요했고, 기본값으로 None을 고르다 보니 null까지 허용하게 됐어요.")

o = d.page("missing", E3, "기본값을 MISSING으로 바꾸기")
c = Code(96, 200, 1160, S("project/models.py", "from pydantic import MISSING", 1) + "\n\n\n" + S("project/models.py", "class ProductPatch", 5), "models.py", "py", 27, FOLDER)
o += [c.html(), c.box(1, 0, "MISSING", SENT), c.box(2, c.find("price: int"), "int | MISSING", KEEP), c.box(3, c.find("memo: str"), "str | None | MISSING", NUL)]
o.append(sides(1300, 214, 524, [("MISSING", "값이 오지 않았다는 뜻의 특별한 값이에요.", SENT, 1), ("price", "빠져도 되지만 null은 422예요.", KEEP, 2), ("memo", "빠져도 되고, null이면 지워요.", NUL, 3)], 36, 34))
o.append(T(96, 200 + c.h + 50, "Pydantic 2.14부터 " + code_("from pydantic import MISSING", SENT) + "으로 써요. 회사 프로젝트의 버전이 더 낮으면", 32, INK, 1728, attrs=rise(4)))
o.append(T(96, 200 + c.h + 98, code_("None", LOST) + "을 기본값으로 두고, 지울 수 없는 필드에 null이 왔는지 함수에서 직접 확인해요.", 32, INK, 1728, attrs=rise(4)))
o.append(caption(880, "products.py는 그대로 둬요. MISSING인 필드는 model_dump()에서도 빠져요.", 5))
d.save("missing", o, "Pydantic 2.14에 정식으로 들어온 MISSING을 써요. 기본값을 MISSING으로 두면 필드가 빠져도 되고, 타입에 None을 적지 않았으니 null을 보내면 422가 와요. 지울 수 있는 memo에만 None을 함께 적어요. 모델의 타입만 읽어도 어떤 필드를 지울 수 있는지 알 수 있어요. products.py는 고치지 않아도 돼요. MISSING인 필드는 model_dump에서 옵션 없이도 빠지는데, 예전 방식의 코드와 헷갈리지 않게 exclude_unset을 그대로 뒀어요. 회사 프로젝트의 Pydantic이 2.14보다 낮으면 이 import에서 오류가 나요. 그때는 None을 기본값으로 두고 이름과 가격에 null이 왔는지 직접 확인해요.")

o = d.page("after", E3, "고친 뒤 요청 네 가지를 다시 보냈어요")
for k, (req, nm, n, t_) in enumerate((('{"price": 5300}', "ok_price", 200, "가격만 바뀌고 품절과 안내는 그대로예요"), ('{"price": null}', "ok_null", 422, "데이터베이스까지 가지 않고 거절했어요"), ('{"memo": null, "soldOut": false}', "ok_memo", 200, "안내 문구가 지워지고 품절도 풀렸어요"), ("{}", "ok_empty", 400, "고칠 값이 하나도 없어요"))):
    y = 214 + k * 160
    ls = out_lines(HERE, nm)
    assert f" {n} " in ls[1], (nm, ls[1])
    b_ = ls[-1] if len(ls[-1]) < 66 else ls[-1][:50] + "…"
    o += [T(96, y + 8, e(req), 32, SENT, mono=True), num(760, y, n, 42, rise(1 + k), 120), T(920, y - 4, t_, 34, INK, attrs=rise(1 + k)), T(920, y + 52, e(b_), 23, SUB, mono=True, attrs=rise(1 + k), weight=400), line(96, y + 124, 1728)]
o.append(caption(880, "네 경우를 test_patch.py에 적어 두면, 나중에 모델을 고치다가 품절이 다시 풀려도 바로 알 수 있어요.", 5))
d.save("after", o, "모델을 고친 뒤 네 가지 요청을 다시 보냈어요. 가격만 보내면 품절과 안내 문구가 그대로 남아요. 가격에 null을 보내면 422가 오고, Pydantic이 정수가 와야 한다고 알려 줘요. 입고된 볼펜은 품절을 풀면서 안내 문구도 지웠어요. 빈 요청은 우리가 적은 대로 400이에요. 눌러 보기 전에 상태 코드를 먼저 맞혀 봐요. 완성 파일의 test_patch.py에서는 이런 요청을 포함해 열두 가지를 확인해요.")

o = d.page("jsonmode", E3, 'JSON 문자열로 바꿀 때는 mode="json"을 써요')
c = Code(96, 200, 1728, S("project/try_dump.py", "class Restock", 8), "try_dump.py · 재입고 알림", "py", 23, FOLDER)
rows = [("cmd", "uv run try_dump.py"), ("dim", "…"), ("ok", next(l for l in TD if l.startswith('{"product"'))), ("dim", "…"), ("err", next(l for l in TD if l.startswith("TypeError")))]
t = Term(96, 200 + c.h + 20, 1728, rows, 25, "터미널 · " + FOLDER, sid="jsonmode")
o += [c.html(), c.box(1, c.find('mode="json"'), 'mode="json"', KEEP), t.html(), t.box(1, 2, '"2027-01-08T09:00:00Z"', KEEP), t.box(2, 4, "datetime is not JSON serializable", LOST)]
o.append(caption(880, "17강의 캐시처럼 json.dumps()로 저장하는 곳에 날짜가 들어오면 이 오류가 나요. API 응답은 FastAPI가 알아서 바꿔요.", 3))
d.save("jsonmode", o, 'model_dump의 옵션 하나를 더 봐요. 옵션 없이 꺼내면 날짜가 파이썬의 datetime 그대로 나와요. 파이썬 코드에서 계속 쓸 때는 이대로가 편해요. 하지만 json.dumps로 문자열을 만들면 datetime을 바꾸지 못해서 TypeError가 나요. mode="json"을 주면 날짜가 문자열로 바뀌어서 나와요. 17강에서 상품 목록을 Redis에 저장할 때 json.dumps를 썼어요. 상품에 재입고 날짜가 추가되면 바로 이 오류가 나요. 함수에서 반환한 값은 FastAPI가 JSON으로 바꿔 주니 신경 쓰지 않아도 돼요. 바로 문자열이 필요하면 model_dump_json을 써요.')

# =====================================================================================================================
E4 = "4. model_copy로 고친 사본 만들기"
SALE = S("project/products.py", "def preview_sale", 8)
o = d.page("sale", E4, "저장하지 않고 할인가만 미리 보기")
c = Code(96, 200, 1728, S("project/products.py", '@router.get("/{product_id}/sale"', 4).replace("conn=Depends(get_conn, scope=\"function\")", "conn=…") + "\n    return sale", "products.py · 처음 만든 코드", "py", 28, FOLDER)
t = Term(96, 200 + c.h + 26, 1728, [("cmd", 'curl "localhost:8000/products/1/sale?off=500" -H "Authorization: Bearer $BOSS"'), ("out", body("sale_ok"))], 27, "터미널 · " + FOLDER, sid="sale")
o += [c.html(), c.box(1, 3, 'model_copy(update={"price": product.price - off})', CP), t.html(), t.box(2, 1, '"price":4000', KEEP)]
o.append(sides(96, 200 + c.h + t.h + 76, 1728, [("원래 상품은 바뀌지 않아요", "model_copy는 새 모델을 만들고, update에 적은 필드만 다른 값으로 바꿔요. product.price는 여전히 4500이에요.", CP, 3)], 40, 34))
o.append(why("관리자가 할인을 적용하기 전에 고객 화면에 나올 상품을 미리 확인하는 기능이에요", 3))
d.save("sale", o, "model_copy는 모델의 사본을 만드는 메서드예요. update에 딕셔너리를 주면 그 필드만 바뀐 사본이 나와요. 관리자가 할인액을 넣으면 할인한 뒤의 상품이 어떻게 보일지 미리 보여 주는 기능에 썼어요. 스프링노트 4500원에서 500원을 빼서 4000원이 나왔고, 데이터베이스에는 저장하지 않았어요. 원래 모델 product도 그대로예요. read_product를 직접 호출하면 딕셔너리가 나와서 Product.model_validate로 모델을 만든 다음 사본을 만들었어요. conn의 설정은 점으로 줄였어요.", part=("p4", "model_copy로 고친 사본 만들기"))

o = d.page("minus", E4, "할인액을 5000원으로 넣으면 -500원이 나와요")
t = Term(96, 200, 1728, [("cmd", 'curl -i "localhost:8000/products/1/sale?off=5000" -H "Authorization: Bearer $BOSS"')] + P("sale_minus", ("ok", "HTTP/1.1"), ("dim", "…"), ("out", '{"id"')), 29, "터미널 · 처음 만든 코드", sid="minus")
o += [t.html(), t.box(1, t.find('"price":-500'), '"price":-500', LOST), t.box(1, 1, "200 OK", LOST)]
o.append(sides(96, 200 + t.h + 60, 1728, [("model_copy는 update의 값을 검사하지 않아요", "가격에 음수를 넣어도, 글자를 넣어도 오류 없이 사본이 만들어져요. Pydantic 문서에도 검사하지 않는다고 적혀 있어요.", LOST, 2),
                                          ("요청 검사도 통과했어요", "off=5000은 올바른 정수예요. 틀린 가격은 서버에서 계산하면서 생겼어요.", INK, 3)], 44, 34))
o.append(caption(850, "상품 가격은 0원보다 커야 한다고 ProductIn에 이미 적어 뒀는데, 사본을 만들 때는 그 규칙을 확인하지 않아요.", 4))
d.save("minus", o, "4500원짜리 스프링노트에 할인액 5000원을 넣었더니 가격이 -500원인 상품이 200으로 왔어요. model_copy는 사본을 만들기만 하고 update에 넣은 값을 다시 검사하지 않아요. 요청에 담긴 5000은 문제없는 정수라서 FastAPI의 검사도 통과했어요. 서버에서 계산한 값도 틀릴 수 있으니 저장하거나 응답하기 전에 확인해야 해요.")

o = d.page("check", E4, "사본을 ProductIn으로 다시 검사하기")
c = Code(96, 200, 1728, "\n".join(l[4:] for l in SALE.split("\n")[2:8]), "products.py", "py", 27, FOLDER)
t = Term(96, 200 + c.h + 26, 1728, [("cmd", 'curl -i "localhost:8000/products/1/sale?off=5000" -H "Authorization: Bearer $BOSS"')] + P("sale_400", ("err", "HTTP/1.1"), ("dim", "…"), ("out", "detail")), 27, "터미널 · " + FOLDER, sid="check")
o += [c.html(), c.lsp(1, c.find("ProductIn.model_validate")), lspot_off(2), c.box(2, c.find("ValidationError"), "ValidationError", NUL), t.html(), t.box(3, 1, "400 Bad Request", NUL)]
o.append(sides(96, 200 + c.h + t.h + 70, 1728, [("ProductIn에 적은 규칙을 다시 써요", "나중에 “가격은 100원 단위”라는 규칙을 추가하면 상품 등록과 할인가 미리 보기에 함께 적용돼요.", KEEP, 4)], 40, 34))
d.save("check", o, "사본을 딕셔너리로 바꾼 다음 ProductIn.model_validate에 넣어서 다시 검사해요. ProductIn에는 id가 없으니 exclude로 빼요. 규칙에 맞지 않으면 ValidationError가 나고, 그대로 두면 500이 되니 400으로 바꿔 응답해요. if로 가격이 0보다 큰지 확인해도 되지만, 그러면 같은 규칙을 여기에 또 적어야 해요. ProductIn으로 검사하면 나중에 추가한 규칙도 상품 등록과 할인가 미리 보기에 함께 적용돼요.")

o = d.page("which", E4, "수정한 값을 저장하는 두 가지 순서")
for k, (h, steps, good, bad, col) in enumerate((("보낸 열만 UPDATE", ["body.model_dump(exclude_unset=True)", "UPDATE products SET price = %s"], "SQL 한 번으로 끝나고 다른 열을 건드리지 않아요", "저장된 값과 보낸 값을 함께 봐야 하는 규칙은 확인하지 못해요", SENT),
                                               ("읽고, 사본을 만들고, 검사", ["저장된 상품 읽기", "model_copy(update=changes)", "ProductIn.model_validate(…)", "저장하기"], "고친 뒤의 전체 모습을 저장하기 전에 확인해요", "읽고 저장하는 사이에 다른 사람이 고친 값을 덮어쓸 수 있어요", CP))):
    x = 96 + k * 884
    o.append(T(x, 206, h, 38, col))
    for j, st in enumerate(steps):
        o.append(plate(x, 270 + j * 88, 844, 68, "#FFFFFF", col, 12, rise(1 + k), cell(e(st), 27, INK, True), 3))
        if j:
            o.append(arrow(x + 422, 270 + j * 88 - 20, x + 422, 270 + j * 88 - 1, col, 1 + k, 4, 10))
    o += [T(x, 650, "장점", 26, KEEP, attrs=rise(3)), T(x + 90, 646, good, 30, INK, 754, attrs=rise(3), weight=400), T(x, 740, "단점", 26, LOST, attrs=rise(3)), T(x + 90, 736, bad, 30, INK, 754, attrs=rise(3), weight=400)]
o.append(caption(870, "상품 수정은 왼쪽으로 만들었어요. “할인가는 정가보다 낮아야 한다”처럼 필드 둘을 비교하는 규칙이 있으면 오른쪽을 써요.", 4))
d.save("which", o, "왼쪽은 이번에 만든 방법이에요. 보낸 열만 바로 UPDATE 해서 간단하고 빨라요. 오른쪽은 저장된 상품을 읽어 모델을 만들고, 보낸 값으로 사본을 만들어 저장하는 방법이에요. FastAPI 공식 문서에도 이렇게 나오는데, model_copy가 검사를 하지 않으니 저장하기 전에 검사를 한 번 더 넣었어요. 정가와 할인가를 비교하는 규칙이 있다고 생각해 봐요. 할인가만 보낸 요청에는 정가가 없으니 저장된 정가를 읽어야 비교할 수 있어요. 오른쪽 방법은 읽고 저장하는 사이에 다른 사람이 고칠 수 있어서, 저장할 때도 보낸 열만 UPDATE 하는 편이 안전해요.")

# =====================================================================================================================
E5 = "5. 얕은 복사와 깊은 복사"
o = d.page("leak", E5, "동의하지 않은 고객에게 할인 소식이 켜져요")
c = Code(96, 200, 1000, S("project/alerts.py", "BASE = ", 1).replace(", night=Night(start=21, end=8)", ", …") + "\n\n\n" + S("project/alerts.py", '@router.get("/alerts")', 6).replace("deep=True", ""), "alerts.py · 처음 만든 코드", "py", 23, FOLDER)
rows = []
for nm, lab_ in (("alerts_0", "첫 고객"), ("alerts_1", "동의한 고객"), ("alerts_2", "다음 고객")):
    ls = out_lines(HERE, nm)
    rows += [("cmd", ls[0][2:]), ("out", ls[1].split(',"night"')[0] + ", …")]
t = Term(96, 200 + c.h + 26, 1728, rows, 25, "터미널 · 고객 세 명이 차례로 알림 설정을 열었어요", sid="leak")
o += [c.html(), c.box(3, c.find("model_copy()"), "BASE.model_copy()", LOST), t.html(), t.box(1, 3, '"할인 소식"', KEEP), t.box(2, 5, '"할인 소식"', LOST)]
o.append(sides(1140, 214, 684, [("동의한 고객에게만 추가했는데", "세 번째 요청에는 sale=true가 없는데도 할인 소식이 있어요.", LOST, 2), ("원본 BASE가 바뀌었어요", "사본을 고쳤는데 서버에 하나뿐인 기본 설정까지 함께 바뀌었어요.", LOST, 3)], 40, 32))
d.save("leak", o, "새 고객의 알림 설정을 만드는 기능이에요. BASE에 기본 설정을 적어 두고, 고객마다 사본을 만들어 고쳐요. 할인 소식을 받겠다고 동의한 고객이면 kinds에 할인 소식을 추가해요. 첫 고객의 결과는 정상이고, 두 번째 고객은 동의해서 할인 소식이 있어요. 그런데 동의하지 않은 세 번째 고객에게도 할인 소식이 켜졌어요. 광고는 동의한 사람에게만 보내야 하니 심각한 사고예요. 서버를 다시 시작하면 사라져서 원인을 찾기도 어려워요. BASE는 서버가 켜져 있는 동안 계속 남아 있는 값이라 한 번 바뀌면 다음 요청에도 이어져요. night 부분은 길어서 점으로 줄였어요.", part=("p5", "얕은 복사와 깊은 복사"))

o = d.page("copies", E5, "대입, 얕은 복사, 깊은 복사의 차이")
for k, (h, code_line, col, outer, inner, text_) in enumerate((("대입", "same = base", LOST, False, False, "이름만 하나 더 생겨요. 무엇을 고쳐도 원본이 바뀌어요."), ("얕은 복사", "shallow = copy(base)", NUL, True, False, "바깥 딕셔너리만 새로 만들고, 안쪽 리스트는 원본과 같이 써요."), ("깊은 복사", "deep = deepcopy(base)", KEEP, True, True, "안쪽 리스트까지 모두 새로 만들어요."))):
    x = 96 + k * 588
    a_ = rise(1 + k)
    o += [T(x, 206, h, 40, col, attrs=a_), T(x, 266, code_line, 28, INK, mono=True, attrs=a_)]
    name2 = code_line.split(" ")[0]
    o += [T(x, 344, "base", 26, SUB, mono=True, attrs=a_), T(x + 300, 344, name2, 26, col, mono=True, attrs=a_)]
    bx = [(x, SUB)] + ([(x + 300, col)] if outer else [])
    if not outer:
        o.append(plate(x, 390, 552, 100, "#FFFFFF", SUB, 12, a_, cell("mail: True, kinds: ●", 24, INK, True), 3))
        o.append(plate(x, 580, 552, 90, "#FFFFFF", LOST, 12, a_, cell("['주문 접수']", 26, INK, True), 4))
        o.append(arrow(x + 276, 494, x + 276, 572, LOST, 1 + k, 5, 16))
    else:
        for xx, cc in bx:
            o.append(plate(xx, 390, 252, 100, "#FFFFFF", cc, 12, a_, cell("mail: True", 24, INK, True) + cell("kinds: ●", 24, INK, True), 3))
        if inner:
            for xx, cc in bx:
                o.append(plate(xx, 580, 252, 90, "#FFFFFF", cc, 12, a_, cell("['주문 접수']", 24, INK, True), 4))
                o.append(arrow(xx + 126, 494, xx + 126, 572, cc, 1 + k, 5, 16))
        else:
            o.append(plate(x + 100, 580, 352, 90, "#FFFFFF", LOST, 12, a_, cell("['주문 접수']", 26, INK, True), 4))
            o += [arrow(x + 126, 494, x + 210, 572, LOST, 1 + k, 5, 16), arrow(x + 426, 494, x + 342, 572, LOST, 1 + k, 5, 16)]
    o.append(T(x, 706, text_, 30, INK, 540, attrs=a_, weight=400))
o.append(caption(880, "model_copy()는 얕은 복사예요. 안쪽에 리스트, 딕셔너리, 다른 모델이 있으면 원본과 같이 써요.", 4))
d.save("copies", o, "사본을 만드는 세 가지 방법을 그림으로 비교했어요. 대입은 사본을 만들지 않아요. base와 same이 같은 딕셔너리를 가리켜요. 얕은 복사는 바깥 딕셔너리를 새로 만들지만, 그 안의 kinds는 원본과 같은 리스트를 가리켜요. 그래서 mail을 바꾸면 사본만 바뀌고, 리스트에 추가하면 원본에도 보여요. 깊은 복사는 안쪽 리스트까지 새로 만들어서 서로 영향을 주지 않아요. Pydantic의 model_copy는 따로 적지 않으면 얕은 복사예요. 딕셔너리의 copy 메서드와 리스트의 [:]도 얕은 복사예요.")

o = d.page("trycopy", E5, "사본 하나를 고치고 네 값을 모두 출력했어요")
c = Code(96, 200, 1728, S("project/try_copy.py", "base = {", 8), "try_copy.py", "py", 23, FOLDER)
TC_ = out_lines(HERE, "try_copy")
t = Term(96, 200 + c.h + 20, 1728, [("cmd", "uv run try_copy.py")] + [("out", l) for l in TC_[1:5]], 25, "터미널 · " + FOLDER, sid="trycopy")
o += [c.html(), c.box(1, 6, 'shallow["mail"] = False', KEEP), c.box(2, 7, '.append("할인 소식")', LOST), t.html(), t.box(1, 3, "'mail': False", KEEP), t.box(2, 1, "'할인 소식'", LOST), t.box(2, 2, "'할인 소식'", LOST)]
o.append(caption(890, "mail은 사본만 바뀌었고, 할인 소식은 base와 same에도 추가됐어요. 깊은 복사로 만든 deep만 처음 그대로예요.", 3))
d.save("trycopy", o, "그림으로 본 내용을 코드로 확인해요. 얕은 복사로 만든 shallow의 mail을 False로 바꾸고, kinds에는 할인 소식을 추가했어요. 출력을 보면 base의 mail은 True 그대로인데 kinds에는 할인 소식이 들어갔어요. mail은 바깥 딕셔너리에 있는 값이고 kinds는 안쪽 리스트라서 결과가 달라요. 사본의 키에 새 값을 대입하면 사본만 바뀌고, append처럼 안에 있던 리스트를 직접 고치면 원본도 바뀌어요. 실행하기 전에 네 줄이 어떻게 나올지 먼저 적어 봐요.")

o = d.page("deep", E5, "deep=True를 적으면 다음 고객의 설정이 그대로예요")
c = Code(96, 200, 1728, S("project/alerts.py", "    mine = ", 4, 4), "alerts.py", "py", 30, FOLDER)
rows = []
for nm in ("alerts_deep_1", "alerts_deep_2"):
    ls = out_lines(HERE, nm)
    rows += [("cmd", ls[0][2:]), ("out", ls[1].split(',"night"')[0] + ", …")]
t = Term(96, 200 + c.h + 26, 1728, rows, 27, "터미널 · 서버를 다시 시작한 뒤", sid="deep")
o += [c.html(), c.box(1, 0, "deep=True", KEEP), t.html(), t.box(2, 1, '"할인 소식"', KEEP), t.box(2, 3, '["주문 접수","배송 시작"]', KEEP)]
o.append(sides(96, 200 + c.h + t.h + 76, 1728, [("새 리스트를 만들어 넣어도 돼요", "고칠 곳이 kinds뿐이면 update={\"kinds\": [*BASE.kinds, \"할인 소식\"]}처럼 새 리스트로 바꿔요. 원본 리스트를 고치지 않아서 깊은 복사가 필요 없어요.", CP, 3)], 40, 34))
d.save("deep", o, "model_copy에 deep=True를 적으면 안쪽 리스트와 모델까지 복사해요. 동의한 고객 다음에 온 고객의 설정에 할인 소식이 없어요. append를 쓰지 않고, 원본 리스트를 별표로 펼쳐 새 리스트를 만든 다음 update에 넣는 방법도 있어요. 원본을 고치는 줄이 없으니 얕은 복사로도 안전해요. 바꿀 곳이 한두 군데면 새 리스트를 만드는 편이 빠르고, 안쪽을 여러 곳 고칠 때는 deep=True를 쓰는 편이 실수가 적어요.")

o = d.page("time", E5, "깊은 복사는 데이터가 많을수록 오래 걸려요")
tc = float(_re.search(r"best of 5: ([\d.]+) usec", out_lines(HERE, "time_copy")[1])[1])
td = float(_re.search(r"best of 5: ([\d.]+) usec", out_lines(HERE, "time_deepcopy")[1])[1])
o.append(T(96, 206, "딕셔너리 1,000개가 든 리스트를 한 번 복사한 시간", 32, SUB))
o += [T(96, 300, "얕은 복사", 38, NUL), bar(420, 296, 6, 56, NUL, 1), T(456, 296, f"{tc:.1f}마이크로초", 38, INK, attrs=rise(1))]
o += [T(96, 400, "깊은 복사", 38, KEEP), bar(420, 396, 1040, 56, KEEP, 1), T(1490, 396, f"{td:.0f}마이크로초", 38, INK, attrs=rise(1))]
o.append(T(96, 490, f"약 {round(td / tc, -1):.0f}배예요. 1마이크로초는 100만분의 1초예요.", 32, SUB, attrs=rise(1), weight=400))
o.append(sides(96, 580, 1728, [("설정 하나를 복사할 때", "차이를 느낄 수 없어요. 안전한 deep=True를 써요.", KEEP, 2), ("상품 수천 개를 요청마다 복사할 때", "복사하지 않고 필요한 값만 새로 만들어요. 읽기만 한다면 사본도 필요 없어요.", LOST, 3)], 40, 34))
o.append(caption(880, "Linux 서버에서 한 번 잰 값이에요. 컴퓨터마다 값은 다르지만 깊은 복사가 훨씬 오래 걸리는 것은 같아요.", 3))
d.save("time", o, f"깊은 복사는 안전한 대신 시간이 더 걸려요. 딕셔너리 1000개가 든 리스트로 재 보니 얕은 복사는 {tc:.1f}마이크로초, 깊은 복사는 {td:.0f}마이크로초가 걸렸어요. 안쪽 딕셔너리와 리스트를 하나씩 새로 만들어야 하니 데이터가 많을수록 차이가 커져요. 알림 설정처럼 작은 값은 걱정하지 않아도 돼요. 요청마다 상품 수천 개를 깊은 복사하면 응답이 느려질 수 있으니, 고칠 값만 새로 만드는 방법을 먼저 생각해요.")

o = d.page("nested", E5, "안쪽 모델에 일부만 넣으면 나머지가 사라져요")
c = Code(96, 200, 1728, 'BASE.night                                                     # start=21 end=8\n\nwrong = BASE.model_copy(update={"night": {"start": 22}})\nprint(wrong.night)', "try_nested.py · 알림을 보내지 않는 시간을 밤 10시부터로 바꾸기", "py", 27, FOLDER)
TN = out_lines(HERE, "try_nested")
assert TN[1:3] == ["{'start': 22}", "start=22 end=8"]
t = Term(96, 200 + c.h + 26, 1728, [("cmd", "uv run try_nested.py"), ("err", TN[1])], 30, "터미널 · " + FOLDER, sid="nested")
o += [c.html(), c.box(1, 2, '{"start": 22}', LOST), t.html(), t.box(1, 1, "{'start': 22}", LOST)]
o.append(sides(96, 200 + c.h + t.h + 76, 1728, [("끝나는 시각이 없어졌어요", "update는 안쪽 모델을 합치지 않고, night를 우리가 준 딕셔너리로 통째로 바꿔요.", LOST, 2),
                                                ("모델도 딕셔너리로 바뀌었어요", "나중에 wrong.night.end를 읽으면 AttributeError가 나요. 검사를 하지 않아서 사본을 만들 때는 오류가 없어요.", LOST, 3)], 40, 34))
d.save("nested", o, "알림 설정 안에는 알림을 보내지 않는 시간 night가 들어 있어요. 밤 9시부터 아침 8시까지예요. 시작 시각만 밤 10시로 바꾸려고 update에 start만 든 딕셔너리를 넣었더니, 끝나는 시각 8이 사라졌어요. update는 night 필드를 통째로 바꾸고, 안쪽 필드끼리 합치지 않기 때문이에요. night가 Night 모델이 아니라 그냥 딕셔너리로 바뀐 것도 문제예요. PATCH 요청에서 안쪽 필드를 일부만 받을 때 자주 생기는 실수예요.")

o = d.page("nestfix", E5, "안쪽 모델부터 사본을 만들어요")
c = Code(96, 200, 1728, S("project/try_nested.py", "night = BASE", 3), "try_nested.py", "py", 30, FOLDER)
t = Term(96, 200 + c.h + 26, 1728, [("cmd", "uv run try_nested.py"), ("dim", "…"), ("ok", TN[2])], 30, "터미널 · " + FOLDER, sid="nestfix")
o += [c.html(), c.lsp(1, 0), c.lsp(2, 1), lspot_off(3), t.html(), t.box(3, 2, "end=8", KEEP)]
o.append(sides(96, 200 + c.h + t.h + 70, 1728, [("사본을 두 번 만들어요", "Night의 사본을 먼저 만들고, 그 사본을 Alerts의 night에 넣어요.", CP, 2),
                                                ("안쪽 단계가 많으면 주소를 나눠요", "PATCH /alerts/night처럼 안쪽만 고치는 주소를 만들면 필드가 한 단계라서 앞에서 만든 방법을 그대로 써요.", SENT, 4)], 40, 34))
d.save("nestfix", o, "안쪽부터 고치면 돼요. BASE.night의 사본을 만들면서 start만 22로 바꾸고, 그 결과를 바깥 사본의 night에 넣어요. 끝나는 시각 8이 그대로 남아요. 안쪽 모델이 세 단계, 네 단계로 깊어지면 코드가 길어지고 헷갈려요. 그럴 때는 요청 주소를 나누는 방법을 먼저 생각해요. 알림 시간만 고치는 주소를 따로 만들면 그 요청의 모델은 start와 end 두 필드뿐이라 상품을 고칠 때와 같은 방법으로 처리해요.")

# =====================================================================================================================
E6 = "6. 실무에서 고르는 기준"
o = d.page("ways", E6, "수정 요청을 만드는 세 가지 방법")
WY = [("PUT /products/2", "통째로 바꾸기", "규칙이 단순하고, 몇 번을 보내도 결과가 같아요", "값을 모두 보내야 하고, 빠뜨리면 지워져요", "값이 두세 개뿐인 설정 화면", INK),
      ("PATCH /products/2", "보낸 값만 고치기", "고칠 값만 보내고, 요청 하나로 여러 필드를 고쳐요", "빠진 값과 null을 구분하는 코드가 필요해요", "필드가 많은 상품, 회원 정보", SENT),
      ("POST /products/2/restock", "동작마다 주소 만들기", "무엇을 했는지 기록에 남고, 권한과 규칙을 따로 정해요", "동작이 늘어날 때마다 주소도 늘어나요", "재입고, 환불처럼 여러 값을 함께 바꾸는 일", CP)]
o += [T(620, 206, "장점", 28, KEEP), T(1040, 206, "단점", 28, LOST), T(1440, 206, "쓰는 곳", 28, SUB)]
for k, (m, h, good, bad, use, col) in enumerate(WY):
    y = 262 + k * 200
    a_ = rise(1 + k)
    o += [line(96, y, 1728), T(96, y + 30, m, 30, col, mono=True, attrs=a_), T(96, y + 84, h, 32, INK, attrs=a_),
          T(620, y + 30, good, 28, INK, 380, attrs=a_, weight=400), T(1040, y + 30, bad, 28, INK, 360, attrs=a_, weight=400), T(1440, y + 30, use, 28, INK, 384, attrs=a_, weight=400)]
o.append(caption(886, "한 서비스에서 섞어 써도 돼요. 상품 정보는 PATCH, 환불은 POST /orders/3/refund처럼 하는 일에 맞춰 골라요.", 4))
d.save("ways", o, "PUT은 값을 모두 보내야 하지만 규칙이 단순해요. PATCH는 고칠 값만 보내서 필드가 많을 때 편하고, 대신 빠진 값과 null을 구분해야 해요. 세 번째는 동작마다 주소를 만드는 방법이에요. 재입고라면 품절을 풀고, 안내 문구를 지우고, 알림을 신청한 고객에게 문자를 보내는 일을 함께 해요. 재입고를 PATCH로 처리하면 어떤 값이 바뀌었는지 보고 재입고인지 추측해야 해요. restock이라는 주소로 나누면 무엇을 하려는 요청인지 바로 알 수 있고 기록에도 남아요.", part=("p6", "실무에서 고르는 기준"))

o = d.page("traps", E6, "자주 하는 실수와 확인 방법")
TR = [("수정 모델에 가격 규칙을 빠뜨려요", "ProductIn의 gt=0을 ProductPatch에도 적고, 0원을 보내는 테스트를 둬요."), ("보낸 필드 이름을 그대로 SQL에 넣어요", "SET처럼 고칠 수 있는 열을 코드에 적어 두고, 거기에 있는 것만 써요."),
      ("캐시를 지우지 않아요", "가격을 고친 뒤에는 상품 목록 캐시도 지워요. 여기서는 clear_products가 지워요."), ("파일 맨 위에 둔 기본값을 바로 고쳐요", "BASE처럼 서버가 켜져 있는 동안 남는 값에는 append나 대입을 하지 않아요.")]
for k, (h, b_) in enumerate(TR):
    y = 214 + k * 164
    o += [T(96, y, str(k + 1), 44, LOST, mono=True, attrs=rise(1 + k)), T(170, y, h, 38, INK, attrs=rise(1 + k)), T(170, y + 58, b_, 32, KEEP, 1650, attrs=rise(1 + k), weight=400), line(96, y + 136, 1728)]
d.save("traps", o, "실무에서 자주 보는 실수 네 가지예요. 수정 모델을 따로 만들면서 가격 규칙을 옮겨 적지 않으면, 등록할 때 막히는 0원이 수정할 때는 저장돼요. 필드 이름을 SQL에 바로 넣으면 고치면 안 되는 열까지 바뀔 수 있어요. 캐시는 17강에서 다뤘어요. 가격을 고쳤는데 목록에 예전 가격이 나오면 캐시부터 확인해요. 마지막은 알림 설정에서 본 문제예요. 파일 맨 위에 적어 둔 값은 모든 요청이 함께 써요.")

d.trouble([("null value in column \"name\"", "보내지 않은 필드까지 저장하려고 했어요", "model_dump(exclude_unset=True)로 바꿔요"), ("null을 보냈는데 값이 그대로예요", "exclude_none=True가 null을 뺐어요", "exclude_unset=True를 써요"),
           ("cannot import name 'MISSING'", "Pydantic이 2.14보다 낮아요", "uv.lock이 있는 시작 파일로 uv sync를 실행해요"), ("datetime is not JSON serializable", "날짜를 그대로 json.dumps에 넣었어요", "model_dump(mode=\"json\")을 써요"),
           ("'dict' object has no attribute 'end'", "안쪽 모델이 딕셔너리로 바뀌었어요", "안쪽 모델부터 model_copy로 고쳐요"), ("다른 고객의 값이 섞여요", "얕은 복사로 만든 사본의 리스트를 고쳤어요", "deep=True를 쓰거나 새 리스트를 넣어요"),
           ("401 다시 로그인해 주세요", "토큰이 30분 지났거나 비어 있어요", "BOSS=$(uv run login.py boss)를 다시 실행해요")],
          "막힐 때 보는 표예요. 왼쪽에서 메시지나 증상을 찾고 오른쪽대로 고쳐요. NotNullViolation은 서버를 켠 터미널에 나와요. 요청을 보낸 쪽에는 500과 문의 번호만 보여요. 다른 고객의 값이 섞이는 문제는 오류 메시지가 없으니, 서버를 다시 시작하면 잠깐 괜찮아지는지 확인해 봐요.")
d.recap([("가격 하나만 고칠 때", "PATCH", "ProductPatch와 exclude_unset=True", SENT), ("빠진 값과 null을 구분할 때", "MISSING", "price: int | MISSING = MISSING", KEEP), ("날짜가 든 모델을 JSON으로 저장할 때", 'mode="json"', 'json.dumps(m.model_dump(mode="json"))', NUL),
         ("저장 전에 고친 모습을 볼 때", "model_copy", "만든 뒤 model_validate로 다시 검사", CP), ("안쪽 리스트까지 따로 고칠 때", "deep=True", "BASE.model_copy(deep=True)", LOST)],
        "29강에서는 목록과 성공 응답의 형식을 정해요. 주문이 정확히 20건인 고객에게 “더 보기”가 잘못 나오는 문제를 고치고, 응답을 감싸는 방법을 비교해요.",
        "오늘 배운 것을 언제 쓰는지 정리한 표예요. 가격 하나를 고칠 때는 PATCH와 exclude_unset, 빠진 값과 null을 구분할 때는 MISSING을 써요. 날짜가 든 모델을 JSON으로 저장할 때는 mode에 json을 적어요. 고친 모습을 미리 볼 때는 model_copy로 사본을 만들고 다시 검사해요. 사본의 안쪽 리스트를 고칠 거라면 깊은 복사를 써요. 다음 강의에서는 응답의 모양을 정해요.")
d.cheatsheet("수정 요청과 사본 만들기", ("model_dump", SENT, [("model_dump()", "모든 필드를 딕셔너리로 꺼내요"), ("exclude_unset=True", "보내지 않은 필드를 빼요. 수정 요청에 써요"), ("exclude_none=True", "None을 모두 빼요. 지우려고 보낸 null도 빠져요"), ('exclude={"id"}', "이름을 적은 필드를 빼요"), ('mode="json"', "날짜를 문자열로 바꿔요"), ("model_fields_set", "보낸 필드의 이름이에요"), ("MISSING", "빠져도 되지만 null은 안 되는 필드에 써요")]),
             ("복사", CP, [("a = b", "사본을 만들지 않아요"), ("copy(b), b.copy()", "얕은 복사. 안쪽은 같이 써요"), ("deepcopy(b)", "깊은 복사. 안쪽까지 새로 만들어요"), ("m.model_copy()", "모델의 얕은 복사예요"), ("model_copy(deep=True)", "모델의 깊은 복사예요"), ("model_copy(update=…)", "일부 필드를 바꾼 사본. 검사하지 않아요"), ("model_validate(…)", "값을 검사해서 모델을 만들어요")]),
             "한 장 요약이에요. 왼쪽은 모델을 딕셔너리로 꺼낼 때 쓰는 옵션이고, 오른쪽은 사본을 만드는 방법이에요. 수정 요청에는 exclude_unset, 모델 안의 리스트를 고칠 때는 deep=True를 기억하면 돼요.", kw=(330, 370))
d.finish(ORDER, [("trash-2", LOST, "PUT으로 가격만 고치기", "put", "whole"), ("pencil", SENT, "보낸 값만 저장하기", "model", "sql"), ("circle-help", NUL, "null과 빠진 값 구분하기", "three", "jsonmode"),
                 ("copy", CP, "model_copy로 고친 사본 만들기", "sale", "which"), ("layers", KEEP, "얕은 복사와 깊은 복사", "leak", "nestfix"), ("scale", INK, "실무에서 고르는 기준", "ways", "traps")],
         "오늘은 여섯 파트로 진행해요. 먼저 PUT으로 가격만 고쳤을 때 품절이 풀리는 문제를 확인해요. 그다음 보낸 값만 저장하는 PATCH를 만들고, 빠진 값과 null을 구분하게 고쳐요. 네 번째 파트에서는 model_copy로 저장하지 않은 사본을 만들고, 다섯 번째 파트에서는 사본을 고쳤는데 원본까지 바뀌는 이유를 찾아요. 마지막에는 PUT, PATCH, 동작마다 주소를 만드는 방법 가운데 무엇을 고를지 비교해요.")
