"""Generates every slide of "요청 모델에 규칙 적기" (FastAPI 31강) and slides/deck.json.

Story: an app sends "Qty": 5 and one item is stored, with a 201. Nothing failed, so nobody noticed.
Part 2 refuses unknown names (extra="forbid") and says where not to (another company's webhook). Part 3 gives repeated rules a name with
Annotated (Name, Conn, CurrentUser) and puts a query in one model. Part 4 cleans one value and compares two with validators, and keeps
checks that need the database in the function. Part 5 is snake_case in Python and camelCase outside (and by_alias), time zones, money.
Part 6 splits request and response models: a response that inherits the request's rules breaks on old rows.

Real output: tools/demo.py (tools/out/*.txt). Code is read from start/ and project/.
Roles: rule blue, right green, Python side purple, outside orange, wrong red.
Usage: python3 tools/gen.py slides
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa: E402,F403
import llmdeck  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
llmdeck.RC = "#3F5873"
d = Deck(sys.argv[1], "요청 모델에 규칙 적기", subject="FastAPI", n=31, created="2026-12-31T05:00:00Z")
RULE, OK, PYT, OUT, BAD = BL, GR, PUR, OR, RED
FOLDER = "shop-format"
ORDER = ["cover", "toc", "lost", "quiet", "places", "forbid", "inmodel", "webhook", "name", "conn", "user", "filter", "clean", "period", "indb", "camel", "snake", "stream",
         "zone", "money", "split", "heir", "tests", "cost", "trouble", "recap", "cheatsheet"]
ME, BOSS = '-H "Authorization: Bearer $TOKEN"', '-H "Authorization: Bearer $BOSS"'


def S(path, start=None, n=None, dedent=0):
    return src(HERE, path, start, n, dedent)


def cmd(name):
    return out_lines(HERE, name)[0].removeprefix("$ ").replace("curl -i ", "curl ")


def body(name):
    return out_lines(HERE, name)[-1]


def fields(name):
    return json.loads(body(name))["fields"]


def short(name):
    """The fields part of a long 422 body, so that it stays on one line."""
    return '…"fields":' + json.dumps(fields(name), ensure_ascii=False, separators=(",", ":")) + "}"


# =====================================================================================================================
art = [T(1010, 230, "요청이 지나는 순서", 34, "#DDE2EC", attrs=rise(1))]
for k, (nm, t_, col) in enumerate((("이름", "모르는 이름을 거절해요", RULE), ("값", "공백을 정리하고 범위를 확인해요", PYT), ("관계", "시작과 끝을 서로 비교해요", OUT), ("데이터베이스", "함수 안에서 확인해요", OK))):
    art += [plate(1010, 300 + k * 118, 270, 86, col, None, 14, rise(2) + DELAY(k * 70), cell(nm, 32, "#FFFFFF")), T(1310, 320 + k * 118, t_, 33, "#F6F5F1", attrs=rise(2) + DELAY(k * 70))]
d.cover(["요청 모델에", "규칙 적기"], ["잘못 보낸 값을 저장하기 전에", "거절해요"], art,
        "요청으로 들어오는 값의 규칙을 모델에 적어요. 지금 서버는 모르는 이름이 오면 버리고 성공으로 응답해요. 그래서 앱이 수량의 이름을 잘못 적으면 고객이 다섯 개를 주문해도 한 개만 받게 돼요. 모르는 이름을 거절하는 설정부터 값을 정리하는 함수, 두 값을 비교하는 함수, 되풀이되는 규칙에 이름을 붙이는 방법까지 차례로 다뤄요. 파이썬 이름과 화면 이름을 다르게 쓰는 방법과 날짜, 금액에서 자주 하는 실수도 봐요.")

# =====================================================================================================================
E1 = "1. 조용히 사라지는 값"
o = d.page("lost", E1, "5개를 주문했는데 1개만 저장됐어요")
t = Term(96, 200, 1728, [("cmd", cmd("old_qty")), ("out", body("old_qty"))], 28, "터미널 · 앱이 보낸 요청", sid="lost")
o += [t.html(), t.box(1, 0, '"Qty": 5', BAD), t.box(2, 1, '"qty":1', BAD)]
y = 200 + t.h + 60
for k, (h, v, b_, col) in enumerate((("고객이 고른 수량", "5개", "앱 화면에는 5개로 보여요", INK), ("저장된 수량", "1개", "qty의 기본값이 들어갔어요", BAD), ("서버가 보낸 상태 코드", "201", "성공이라 앱은 완료 화면을 보여 줘요", BAD))):
    x = 96 + k * 588
    o += [T(x, y, h, 32, SUB, attrs=rise(3)), T(x, y + 48, v, 76, col, attrs=rise(3)), T(x, y + 160, b_, 31, INK, 540, attrs=rise(3), weight=400)]
o.append(caption(850, "오류 기록이 남지 않아서, 고객이 상품을 받고 나서야 수량이 틀린 것을 알게 돼요.", 4))
d.save("lost", o, "앱을 새로 만든 개발자가 수량의 이름을 대문자로 시작하는 Qty로 적었어요. 서버의 모델에는 qty만 있어서, FastAPI는 모르는 이름인 Qty를 버리고 qty에 기본값 1을 넣어요. 다섯 개를 주문한 고객의 주문이 한 개로 저장됐는데도 상태 코드는 201이에요. 앱은 201을 받았으니 주문 완료 화면을 보여 줘요. 5강에서 모델에 없는 필드가 무시되는 것을 봤는데, 실제 서비스에서는 이렇게 수량이 틀린 주문으로 이어져요. 출력은 파이썬 3.15.3, FastAPI 0.168.3으로 실행한 결과예요.", part=("p1", "조용히 사라지는 값"))

o = d.page("quiet", E1, "목록의 개수와 상품 이름에서도 같은 일이 생겨요")
t = Term(96, 200, 1728, [("cmd", f'curl "localhost:8000/orders?Limit=5" {ME} | …'), ("err", body("old_limit"))], 28, "터미널 · 받은 주문의 개수 세기", sid="quiet")
t2 = Term(96, 200 + t.h + 26, 1728, [("cmd", cmd("old_blank")), ("err", body("old_blank"))], 28, "터미널 · 이름에 공백만 적은 상품", sid="quiet", attrs=rise(2))
o += [t.html(), t.box(1, 0, "Limit=5", BAD), t2.html(), t2.box(3, t2.find('"name":"   "'), '"name":"   "', BAD)]
o.append(sides(96, 200 + t.h + t2.h + 80, 1728, [("주소 뒤에 붙인 이름도 버려요", "limit을 Limit으로 적었더니 5건 대신 기본값 20건이 왔어요.", BAD, 1), ("타입만 맞으면 저장해요", "공백 세 칸도 str이라 저장돼요. 고객 화면에는 이름 없는 상품이 나와요.", BAD, 3)], 40, 34))
o.append(caption(945, "세 요청 모두 성공했어요. 틀렸다고 서버가 알려 줘야 보내는 쪽에서 고칠 수 있어요.", 4))
d.save("quiet", o, "주문 목록과 상품 등록에서도 같은 문제가 생겨요. 주문을 다섯 건만 달라고 하면서 이름을 Limit으로 적으면, 서버는 모르는 이름을 버리고 기본값인 스무 건을 보내요. 상품 이름에 공백만 세 칸 적어도 문자열이라서 그대로 저장되고, 고객 화면에는 이름이 빈 상품이 나와요. 두 요청 모두 성공 응답을 받으니, 보내는 쪽은 틀린 줄 모르고 같은 요청을 계속 보내요. 개수를 세는 명령은 길어서 점으로 줄였어요.")

o = d.page("places", E1, "필요한 정보에 따라 규칙을 적는 곳이 달라요")
PL = [("이름과 타입", "모델의 필드와 설정", "모르는 이름, 숫자의 범위, 글자 수", RULE), ("값 하나", "@field_validator", "공백 지우기, 대문자로 바꾸기, 쓸 수 있는 글자", PYT), ("값 여러 개", "@model_validator", "끝나는 날짜가 시작보다 늦은지", OUT), ("데이터베이스", "함수 안의 if와 except", "이미 있는 쿠폰인지, 품절인지", OK)]
o += [T(96, 216, "필요한 정보", 28, SUB), T(480, 216, "적는 곳", 28, SUB), T(1010, 216, "예", 28, SUB), line(96, 264, 1728)]
for k, (a_, b_, c_, col) in enumerate(PL):
    y = 292 + k * 124
    o += [T(96, y, a_, 38, col, attrs=rise(1 + k)), T(480, y + 4, b_, 32, INK, mono=b_.startswith("@"), attrs=rise(1 + k)), T(1010, y + 4, c_, 31, INK, 814, attrs=rise(1 + k), weight=400), line(96, y + 92, 1728)]
o.append(caption(850, "모델에서 거절하면 함수의 코드가 짧아지고, 어느 칸이 틀렸는지 422로 알려 줄 수 있어요.", 5))
d.save("places", o, "규칙을 어디에 적을지 정하는 기준이에요. 이름과 타입, 숫자의 범위처럼 요청에 적힌 값만 보면 아는 것은 모델의 필드와 설정에 적어요. 값을 정리하거나 직접 코드로 확인해야 하면 field_validator를, 두 값을 비교해야 하면 model_validator를 써요. 이미 있는 쿠폰인지처럼 데이터베이스를 봐야 아는 것은 지금처럼 함수 안에서 확인해요. 모델에서 확인을 마친 값만 함수에 들어오니, 함수에는 같은 검사를 다시 적지 않아도 돼요. 어느 칸이 틀렸는지는 30강에서 만든 처리기가 응답에 담아 보내요.")

# =====================================================================================================================
E2 = "2. 모르는 이름 거절하기"
o = d.page("forbid", E2, "모르는 이름이 오면 422로 알려 줘요")
c = Code(96, 200, 1728, 'class OrderIn(BaseModel):\n    model_config = ConfigDict(extra="forbid")\n\n    product_id: int\n    qty: int = Field(default=1, ge=1, le=10)', "models.py · 규칙만 먼저 보기", "py", 30, FOLDER)
t = Term(96, 200 + c.h + 28, 1728, [("cmd", cmd("new_qty")), ("out", short("new_qty"))], 28, "터미널 · 고친 서버", sid="forbid", attrs=rise(2))
o += [c.html(), c.box(1, 1, 'extra="forbid"', RULE), t.html(), t.box(3, t.find('"name":"Qty"'), '"name":"Qty"', RULE)]
o.append(sides(96, 200 + c.h + t.h + 80, 1728, [("틀린 이름이 응답에 나와요", "앱 개발자는 첫 요청에서 Qty가 틀렸다는 것을 알고 qty로 고쳐요.", OK, 4)], 40, 34))
o.append(caption(915, "기본값은 모르는 이름을 버리는 ignore예요. 함께 보관하는 allow는 요청 모델에 거의 쓰지 않아요.", 5))
d.save("forbid", o, "모델의 model_config에 extra를 forbid로 적으면, 모델에 없는 이름이 왔을 때 422를 보내요. model_config는 모델 전체에 적용하는 설정이고, 11강의 설정 파일에서도 썼어요. 같은 요청을 다시 보내면 Qty는 모르는 이름이라는 안내가 와요. 앱 개발자는 앱을 만드는 동안 바로 알게 되고, 잘못된 주문은 저장되지 않아요. extra에 적을 수 있는 값은 세 가지예요. forbid는 모르는 이름을 거절하고, ignore는 버리고, allow는 모르는 값도 함께 보관해요. 적지 않으면 ignore예요. “모르는 이름이에요”라는 문구는 30강에서 만든 MESSAGES에 한 줄 추가했어요.", part=("p2", "모르는 이름 거절하기"))

o = d.page("inmodel", E2, "요청 모델의 부모에 한 번만 적어요")
c = Code(96, 200, 1090, S("project/models.py", "class ShopModel", 2) + "\n\n\n" + S("project/models.py", "class InModel", 2) + "\n\n\n" + "class OrderIn(InModel):\n    …\n\n\nclass Product(ShopModel):\n    …", "models.py", "py", 23, FOLDER, lh=1.5)
o += [c.html(), c.box(1, c.find("class InModel"), "InModel", RULE), c.box(2, c.find("class OrderIn"), "InModel", RULE), c.box(3, c.find("class Product"), "ShopModel", OK)]
o.append(sides(1240, 214, 584, [("받는 모델은 InModel", "주문, 상품, 회원 가입의 요청 모델이 상속해요. 새 모델에서 빠뜨릴 일이 줄어요.", RULE, 2), ("보내는 모델은 ShopModel", "응답은 우리가 만들어서 모르는 이름을 거절할 필요가 없어요.", OK, 3)], 44, 32))
d.save("inmodel", o, "모델마다 같은 설정을 적으면 새 모델을 만들 때 빠뜨리기 쉬워요. 부모 클래스에 한 번 적으면 상속한 모델에도 같은 설정이 적용돼요. 요청을 받는 모델은 InModel을 상속하고, 응답을 보내는 모델은 ShopModel을 상속해요. ShopModel의 alias_generator는 이름을 바꾸는 설정이고 다섯 번째 파트에서 다뤄요. 자식 모델에 model_config를 또 적어도 부모의 설정은 없어지지 않고 합쳐져요. 그래서 InModel에는 이름을 바꾸는 설정과 forbid가 모두 적용돼요.")

o = d.page("webhook", E2, "다른 회사가 보내는 요청은 거절하지 않아요")
c = Code(96, 200, 820, 'today = {\n  "orderId": 3,\n  "state": "배송 완료"\n}\nnext_month = {\n  "orderId": 3,\n  "state": "배송 완료",\n  "driver": "7호차"\n}', "택배사가 보내는 배송 알림", "py", 26)
W = out_lines(HERE, "try_webhook")
t = Term(960, 200, 864, [("cmd", "uv run try_webhook.py"), ("out", W[1]), ("err", W[2]), ("ok", W[3]), ("ok", W[4])], 25, "터미널 · " + FOLDER, sid="webhook", attrs=rise(1))
o += [c.html(), c.box(1, 7, '"driver": "7호차"', OUT), t.html(), t.box(2, t.find("extra_forbidden"), "extra_forbidden", BAD)]
y = 200 + max(c.h, t.h) + 50
o.append(sides(96, y, 1728, [("보내는 회사는 필드 추가를 안전한 변경으로 봐요", "29강에서 우리도 그렇게 정했어요. 택배사가 알리지 않고 driver를 추가하면, 그날부터 배송 알림을 모두 422로 거절해요.", BAD, 2),
                             ("우리가 고칠 수 있는지에 따라 정해요", "우리 앱과 화면이 보내면 forbid, 결제사나 택배사가 보내면 기본값 ignore를 써요.", OK, 3)], 40, 34))
d.save("webhook", o, "모르는 이름을 거절하면 안 되는 경우도 있어요. 배송이 끝나면 택배사의 서버가 우리 서버로 알려 준다고 해 볼게요. 이렇게 다른 회사의 서버가 우리 서버로 보내는 알림을 웹훅이라고 해요. 어느 날 택배사가 기사님 정보를 추가하면, Strict 모델은 모르는 이름이라며 거절하고 Loose 모델은 그대로 받아요. 29강에서 응답에 필드를 추가하는 변경은 안전하다고 했어요. 택배사도 같은 이유로 우리에게 묻지 않고 필드를 추가할 수 있어요. 그래서 보내는 쪽에 고쳐 달라고 할 수 있는지를 보고 정해요. 웹훅은 모르는 이름을 무시하고 필요한 필드만 읽어요.")

# =====================================================================================================================
E3 = "3. 자주 쓰는 규칙에 이름 붙이기"
o = d.page("name", E3, "Annotated로 규칙이 붙은 타입 만들기")
c = Code(96, 200, 1728, S("project/models.py", "Name = Annotated", 1) + "\n\n\nclass ProductIn(InModel):\n    name: Name\n\n\nclass UserIn(InModel):\n    name: Name", "models.py", "py", 28, FOLDER)
o += [c.html(), c.box(1, 0, "str", PYT), c.box(1, 0, "StringConstraints(strip_whitespace=True, min_length=1)", RULE), c.box(2, 4, "Name", OK), c.box(2, 8, "Name", OK)]
y = 200 + c.h + 26
t = Term(96, y, 1728, [("cmd", cmd("new_blank")), ("out", short("new_blank")), ("cmd", cmd("new_strip")), ("ok", body("new_strip"))], 24, "터미널 · 고친 서버", sid="name", attrs=rise(3))
o += [t.html(), t.box(4, t.find('"name":"지우개"'), '"name":"지우개"', OK)]
o.append(caption(y + t.h + 22, "앞뒤 공백을 먼저 지우고 글자 수를 세기 때문에 공백 세 칸은 0글자예요.", 4))
d.save("name", o, "상품 이름과 회원 이름에는 같은 규칙이 필요해요. Annotated는 타입에 추가 정보를 붙이는 파이썬 문법이에요. 앞에는 원래 타입 str을, 뒤에는 규칙을 적어요. 이 타입에 Name이라는 이름을 붙여 두면 필드에는 Name만 적으면 돼요. 서버는 앞뒤 공백을 지운 다음 한 글자 이상인지 확인해요. 그래서 공백만 보낸 이름은 거절하고, 지우개는 앞뒤 공백을 지워서 저장해요. 규칙을 바꿀 때도 한 곳만 고치면 돼요. 위 응답은 길어서 앞을 점으로 줄였어요.", part=("p3", "자주 쓰는 규칙에 이름 붙이기"))

o = d.page("conn", E3, "15번 되풀이한 Depends에 이름 붙이기")
assert body("count_conn") == "15"
t = Term(96, 200, 1728, [("cmd", cmd("count_conn")), ("err", "15")], 28, "터미널 · 시작 파일에서 세기", sid="conn")
c = Code(96, 200 + t.h + 24, 1728, S("project/db.py", "Conn = Annotated", 1), "db.py", "py", 28, FOLDER, attrs=rise(1))
c1 = Code(96, 200 + t.h + c.h + 48, 1728, S("start/products.py", "def read_product(", 1), "products.py · 고치기 전", "py", 28, FOLDER, attrs=rise(2))
c2 = Code(96, 200 + t.h + c.h + c1.h + 72, 1728, S("project/products.py", "def read_product(", 1), "products.py · 고친 뒤", "py", 28, FOLDER, attrs=rise(3))
o += [t.html(), c.html(), c1.html(), c2.html(), c1.box(2, 0, 'conn=Depends(get_conn, scope="function")', BAD), c2.box(3, 0, "conn: Conn", OK)]
o.append(caption(200 + t.h + c.h + c1.h + c2.h + 96, "한 곳에서만 scope를 빠뜨리는 실수를 막아요. 편집기에서 conn을 쓰면 psycopg Connection의 메서드도 추천돼요.", 4))
d.save("conn", o, "Annotated는 모델 밖에서도 써요. 시작 파일을 세어 보면 데이터베이스 연결을 받는 코드가 열다섯 번 되풀이돼요. scope까지 똑같이 적어야 해서 한 곳만 빠뜨려도 동작이 달라져요. Conn이라는 이름에 타입과 Depends를 함께 담아 두면 매개변수에는 conn: Conn만 적으면 돼요. 앞에 적은 Connection은 psycopg의 연결 타입이라서, VS Code가 execute 같은 메서드를 추천해 줘요. FastAPI 문서도 지금은 이 방법을 먼저 권해요.")

o = d.page("user", E3, "로그인한 사용자도 CurrentUser로 받아요")
c = Code(96, 200, 1728, S("project/auth.py", "CurrentUser = Annotated", 7), "auth.py", "py", 24, FOLDER)
c2 = Code(96, 200 + c.h + 26, 1728, S("project/orders.py", "def read_order(", 2), "orders.py", "py", 24, FOLDER, attrs=rise(2))
o += [c.html(), c.box(1, 0, "CurrentUser", RULE), c.box(1, c.find("def get_admin"), "CurrentUser", RULE), c2.html(), c2.box(2, 0, "CurrentUser", RULE), c2.box(2, 0, "Conn", RULE)]
o.append(sides(96, 200 + c.h + c2.h + 70, 1728, [("필요한 값이 매개변수에 나와요", "이 주소에는 주문 번호, 로그인한 사용자, 데이터베이스 연결이 필요해요.", RULE, 2), ("기본값이 없는 매개변수가 됐어요", "Depends(…)는 기본값 자리에 있어서 순서를 신경 써야 했어요. 이제 기본값이 있는 매개변수만 뒤에 적어요.", INK, 3)], 32, 32))
d.save("user", o, "로그인한 사용자를 받는 부분도 같은 방법으로 바꿔요. CurrentUser라는 이름에 get_user를 담았어요. read_order의 매개변수만 읽어도 이 주소에 주문 번호와 로그인한 사용자, 데이터베이스 연결이 필요하다는 것을 알 수 있어요. 파이썬에서는 기본값이 있는 매개변수 뒤에 기본값이 없는 매개변수를 적을 수 없어요. 전에는 Depends를 기본값 자리에 적어서 순서를 신경 써야 했는데, 이제 Depends가 타입으로 옮겨 가서 원래 기본값이 있는 매개변수만 뒤에 적으면 돼요. 13강에서 만든 get_user 함수는 그대로 써요.")

o = d.page("filter", E3, "주소 뒤의 조건을 모델 하나로 받기")
c = Code(96, 200, 1728, S("project/models.py", "class OrderFilter", 4) + "\n\n\ndef read_orders(\n    filters: Annotated[OrderFilter, Query()], user: CurrentUser, conn: Conn\n) -> Page[OrderLine]:", "models.py와 orders.py", "py", 26, FOLDER)
y = 200 + c.h + 26
t = Term(96, y, 1728, [("cmd", f'curl "localhost:8000/orders?Limit=5" {ME}'), ("err", short("new_limit")), ("cmd", cmd("status_done")), ("ok", body("status_done"))], 24, "터미널 · 고친 서버", sid="filter", attrs=rise(3))
o += [c.html(), c.box(1, c.find("Annotated[OrderFilter"), "Annotated[OrderFilter, Query()]", RULE), t.html(), t.box(3, 1, '"name":"Limit"', BAD), t.box(4, t.find('"status":"완료"'), '"status":"완료"', OK)]
o.append(caption(y + t.h + 20, "InModel을 상속해서 틀린 이름도 거절해요. 조건이 늘어도 함수의 매개변수는 그대로예요.", 4))
d.save("filter", o, "주문 목록에 상태 조건을 하나 추가하면서, 주소의 물음표 뒤에 붙는 조건들을 모델 하나에 모았어요. Annotated 안에 모델과 Query를 함께 적으면 FastAPI가 주소에서 값을 꺼내 모델로 만들어요. OrderFilter도 InModel을 상속해서 Limit처럼 틀린 이름을 거절해요. 완료된 주문만 보는 요청에는 한글이 들어 있어요. 주소에 한글을 그대로 적으면 curl이 잘못된 요청을 보내니, data-urlencode로 바꿔서 보내요. 대문자 G는 데이터를 본문 대신 주소 뒤에 붙이는 옵션이에요. 브라우저에서 fetch로 보낼 때는 URLSearchParams로 바꿔요.")

# =====================================================================================================================
E4 = "4. 값을 정리하고 서로 비교하기"
o = d.page("clean", E4, "쿠폰 코드를 정리해서 저장하기")
c = Code(96, 200, 1728, S("project/models.py", '    @field_validator("code")', 7, 4), "models.py · CouponIn 안", "py", 28, FOLDER)
o += [c.html(), c.box(1, 0, '"code"', RULE), c.box(2, 3, "value.strip().upper()", OK), c.box(3, 5, "ValueError", BAD), c.box(4, 6, "return value", OK)]
y = 200 + c.h + 28
t = Term(96, y, 1728, [("dim", 'POST /coupons  "code": " new2027 "'), ("ok", body("coupon_201")), ("dim", 'POST /coupons  "code": "새해!"'), ("err", '…"fields":' + json.dumps(fields("coupon_two")[:1], ensure_ascii=False, separators=(",", ":"))[:-1] + ",…]}")], 25, "터미널 · 고친 서버", sid="clean", attrs=rise(4))
o += [t.html(), t.box(4, 1, '"code":"NEW2027"', OK)]
o.append(caption(y + t.h + 24, "return한 값이 필드에 들어가요. 빠뜨리면 값이 None이 돼서 500이 나요.", 5))
d.save("clean", o, "담당자가 새해 쿠폰을 만들면서 코드 앞뒤에 공백을 넣고 소문자로 적었어요. 그대로 저장하면 고객이 대문자로 입력했을 때 찾지 못해요. field_validator는 필드 하나의 값을 받아 정리하거나 확인하는 함수에 붙여요. 여기서는 공백을 지우고 대문자로 바꾼 다음, 글자와 숫자만 있는지 확인해요. 틀렸으면 ValueError를 내고, 이 문구가 30강에서 만든 fields에 그대로 들어가요. 객체를 만들기 전에 실행되는 함수라서 classmethod도 붙여요. 마지막 return을 빠뜨리면 값이 None이 되니 조심해요. 요청의 나머지 필드는 줄였어요.", part=("p4", "값을 정리하고 서로 비교하기"))

o = d.page("period", E4, "끝나는 시각이 시작보다 늦은지 확인하기")
c = Code(96, 200, 1728, S("project/models.py", '    @model_validator(mode="after")', 5, 4), "models.py · CouponIn 안", "py", 28, FOLDER)
o += [c.html(), c.box(1, 0, 'mode="after"', RULE), c.box(2, 2, "self.ends_at <= self.starts_at", OUT), c.box(3, 4, "return self", OK)]
y = 200 + c.h + 28
t = Term(96, y, 1728, [("dim", '"startsAt": "2027-01-01T00:00:00+09:00", "endsAt": "2026-12-01T00:00:00+09:00"'), ("err", short("coupon_period"))], 26, "터미널 · 시작보다 먼저 끝나는 쿠폰", sid="period", attrs=rise(3))
o += [t.html(), t.box(4, t.find('"name":"body"'), '"name":"body"', OUT)]
o.append(sides(96, y + t.h + 46, 1728, [("필드 검사가 모두 끝난 뒤에 실행돼요", "두 값이 모두 올바른 날짜일 때만 비교해요. 날짜 하나가 틀렸으면 그 칸의 안내만 나가요.", RULE, 1), ("칸 이름 대신 body를 보내요", "두 값의 관계가 틀려서 loc에 칸 이름이 없어요. 화면은 이 안내를 폼의 맨 위에 보여 줘요.", OUT, 4)], 36, 33))
d.save("period", o, "값 두 개를 비교해야 하는 규칙은 model_validator에 적어요. mode를 after로 적으면 필드가 모두 채워진 뒤에 실행되니 self에서 값을 바로 꺼내 비교할 수 있어요. 끝나는 시각이 시작보다 늦지 않으면 ValueError를 내요. 이때는 어느 한 칸이 틀렸다고 할 수 없어서 Pydantic이 칸 이름을 알려 주지 않아요. 그래서 30강에서 만든 처리기의 한 줄을 고쳐서, 이름이 비어 있으면 body라고 보내게 했어요. 화면에서는 body라는 이름이 오면 폼의 맨 위에 안내를 보여 줘요.")

o = d.page("indb", E4, "이미 있는 쿠폰인지는 함수에서 확인해요")
c = Code(96, 200, 1728, S("project/coupons.py", "    try:", 4, 4), "coupons.py", "py", 28, FOLDER)
t = Term(96, 200 + c.h + 26, 1728, [("dim", "같은 쿠폰을 한 번 더 만들었을 때"), ("out", body("coupon_409"))], 28, "터미널 · 고친 서버", sid="indb", attrs=rise(2))
o += [c.html(), c.box(1, 1, "body.model_dump()", PYT), c.box(1, 2, "UniqueViolation", OK), t.html()]
o.append(sides(96, 200 + c.h + t.h + 76, 1728, [("validator 안에서 데이터베이스를 조회하지 않아요", "모델을 만들 때마다 조회하게 되고, 테스트에서도 데이터베이스가 있어야 모델을 만들 수 있어요.", BAD, 3), ("먼저 조회해도 겹칠 수 있어요", "두 요청이 동시에 확인하면 둘 다 없다고 나와요. 마지막에는 데이터베이스의 UNIQUE가 막고, 그때 난 오류를 409로 바꿔요.", INK, 4)], 40, 34))
d.save("indb", o, "이미 있는 쿠폰인지는 요청만 보고는 알 수 없어요. 13강에서 회원 이름이 겹칠 때처럼, 먼저 저장해 보고 데이터베이스가 UniqueViolation을 내면 409로 바꿔요. validator 안에서 조회하는 코드도 쓸 수는 있지만 권하지 않아요. 모델을 만드는 곳마다 데이터베이스가 필요해지고, 두 요청이 동시에 오면 둘 다 없다고 판단해서 겹치는 것을 막지도 못해요. 27강에서 정한 기준대로, 값만 보고 아는 규칙에는 422를 보내고 저장된 데이터와 맞지 않으면 409를 보내요.")

# =====================================================================================================================
E5 = "5. 이름, 날짜, 금액의 규칙"
o = d.page("camel", E5, "파이썬은 snake_case, 화면은 camelCase")
for k, (h, w_, col, ls) in enumerate((("화면과 앱", 430, OUT, ("productId", "soldOut", "startsAt")), ("모델", 430, RULE, ("alias_generator", "=to_camel", "")), ("파이썬과 SQL", 430, PYT, ("product_id", "sold_out", "starts_at")))):
    x = 96 + k * 649
    o += [T(x, 214, h, 32, SUB, 430, align="center", attrs=rise(1) if k else ""), plate(x, 268, 430, 236, "#FFFFFF", col, 14, rise(1) if k else "", "")]
    for j, l in enumerate(ls):
        o.append(T(x, (292 if ls[2] else 330) + j * 66, l, 34, col, 430, mono=True, align="center", attrs=rise(1) if k else ""))
    if k:
        o += [arrow(x - 205, 360, x - 16, 360, SUB, 1), arrow(x - 16, 412, x - 205, 412, SUB, 1)]
c = Code(96, 550, 1728, S("project/models.py", "class ShopModel", 2), "models.py", "py", 28, FOLDER, attrs=rise(2))
o += [c.html(), c.box(3, 1, "alias_generator=to_camel", RULE), c.box(4, 1, "validate_by_name=True", PYT)]
o.append(sides(96, 550 + c.h + 40, 1728, [("이름은 모델에서 바꿔요", "지금까지는 SQL마다 sold_out AS \"soldOut\"을 적었어요. 이제 SQL과 파이썬에는 sold_out만 적어요.", RULE, 5)], 40, 34))
d.save("camel", o, "파이썬에서는 sold_out처럼 단어 사이에 밑줄을 넣고, 자바스크립트에서는 soldOut처럼 다음 단어를 대문자로 시작해요. 지금까지는 SQL에서 AS로 이름을 바꿨는데, 테이블이 늘어날 때마다 같은 코드를 또 적어야 했어요. alias_generator에 to_camel을 적으면 모델에서 화면이 쓸 이름을 자동으로 만들어요. 요청을 받을 때는 productId를 product_id에 넣고, 응답을 보낼 때는 다시 productId로 바꿔요. validate_by_name은 파이썬 이름으로도 모델을 만들 수 있게 해요. SQL 결과의 이름이 파이썬 이름이라서 필요해요.", part=("p5", "이름, 날짜, 금액의 규칙"))

o = d.page("snake", E5, "화면이 받는 응답은 바뀌지 않았어요")
c1 = Code(96, 200, 1728, S("start/db.py", "PRODUCT_COLS =", 2), "db.py · 고치기 전", "py", 27, FOLDER)
c2 = Code(96, 200 + c1.h + 22, 1728, S("project/db.py", "PRODUCT_COLS =", 2), "db.py · 고친 뒤", "py", 27, FOLDER, attrs=rise(1))
y = 200 + c1.h + c2.h + 48
t = Term(96, y, 1728, [("cmd", cmd("camel_product")), ("out", body("camel_product")), ("cmd", cmd("camel_order")), ("out", body("camel_order"))], 25, "터미널 · 고친 서버", sid="snake", attrs=rise(2))
o += [c1.html(), c2.html(), c1.box(1, 0, 'sold_out AS "soldOut"', BAD), c2.box(2, 0, "sold_out", PYT), t.html(), t.box(3, 1, '"soldOut"', OUT), t.box(3, 3, '"productId"', OUT)]
o.append(caption(y + t.h + 26, "Token만 예외예요. access_token은 13강에서 본 OAuth2 표준의 이름이라 그대로 보내요.", 4))
d.save("snake", o, "SQL에서 AS로 이름을 바꾸던 부분을 모두 지우고, 파이썬 코드에서도 order.product_id처럼 써요. 그래도 화면이 받는 응답은 전과 똑같아요. 28강부터 써 온 테스트가 그대로 통과하는 것으로 확인했어요. 이름을 바꾸지 않은 모델도 있어요. 로그인 응답의 access_token과 token_type은 OAuth2 표준에 정해진 이름이라, Token 모델은 ShopModel을 상속하지 않아요. 이 이름을 바꾸면 docs의 자물쇠 버튼이 동작하지 않아요.")

o = d.page("stream", E5, "직접 만든 JSON에는 파이썬 이름이 나가요")
t = Term(96, 200, 1728, [("dim", "model_dump()로 보냈을 때"), ("err", out_lines(HERE, "stream_snake")[1]), ("dim", "model_dump(by_alias=True)로 고친 뒤"), ("ok", out_lines(HERE, "stream_ok")[1])], 27, "터미널 · 새 주문을 알려 주는 /packing/orders", sid="stream")
c = Code(96, 200 + t.h + 26, 1728, S("project/packing.py", "body = Order.model_validate", 2, 12), "packing.py", "py", 28, FOLDER, attrs=rise(3))
o += [t.html(), t.box(1, 1, '"product_id"', BAD), t.box(2, 3, '"productId"', OK), c.html(), c.box(3, 0, "by_alias=True", RULE)]
o.append(sides(96, 200 + t.h + c.h + 76, 1728, [("반환 타입을 거치면 FastAPI가 바꿔 줘요", "read_order처럼 데이터를 반환하는 함수는 고칠 것이 없어요.", OK, 1), ("직접 보내는 곳을 찾아 확인해요", "SSE, 웹소켓, JSONResponse, 다른 서버로 보내는 요청에서는 by_alias=True를 적어야 해요.", BAD, 4)], 40, 34))
d.save("stream", o, "이름을 바꾸는 설정을 넣을 때 놓치기 쉬운 곳이 있어요. model_dump는 기본으로 파이썬 이름을 써요. 16강에서 만든 출고 화면은 새 주문을 SSE로 받는데, 이 데이터는 FastAPI의 반환 타입을 거치지 않고 우리 코드에서 직접 만들어 보내요. 그래서 product_id라는 이름이 나갔고, 출고 화면에서 상품 번호를 읽지 못해요. by_alias를 True로 적으면 화면에서 쓰는 이름으로 나가요. 주문 상태가 역슬래시로 보이는 것은 JSON에서 한글을 적는 다른 방법이라, 화면에서는 한글로 보여요. 이 설정을 넣을 때는 JSON을 직접 만드는 곳을 모두 찾아서 확인해야 해요.")

o = d.page("zone", E5, "날짜는 시간대까지 받아요")
t = Term(96, 200, 1728, [("dim", '"startsAt": "2027-01-01T00:00:00"'), ("err", short("coupon_naive"))], 28, "터미널 · 시간대 없이 보낸 쿠폰", sid="zone")
o += [t.html(), t.box(1, 1, '"startsAt"', BAD)]
y = 200 + t.h + 56
for k, (h, v, b_, col) in enumerate((("서울에서 보낸 시각", "2027-01-01T00:00:00+09:00", "+09:00은 한국 시간이라는 뜻이에요", OUT), ("응답에 나온 시각", "2026-12-31T15:00:00Z", "Z는 UTC예요. 위와 같은 순간이에요", PYT))):
    x = 96 + k * 884
    o += [T(x, y, h, 32, SUB, attrs=rise(2)), T(x, y + 50, v, 38, col, mono=True, attrs=rise(2)), T(x, y + 112, b_, 31, INK, attrs=rise(2), weight=400)]
c = Code(96, y + 186, 1728, "starts_at: AwareDatetime", "models.py", "py", 28, FOLDER, attrs=rise(3))
o += [c.html(), c.box(3, 0, "AwareDatetime", RULE)]
o.append(sides(96, y + 186 + c.h + 36, 1728, [("시간대가 없으면 언제인지 정할 수 없어요", "서버의 시간대가 UTC면 새해 쿠폰이 한국 시간 오전 9시에 열려요.", BAD, 4)], 40, 34))
d.save("zone", o, "쿠폰의 시작 시각을 시간대 없이 받으면 어느 나라의 0시인지 알 수 없어요. 클라우드 서버의 시간대는 대부분 세계 공통 기준인 UTC라서, 새해 0시에 열려야 할 쿠폰이 한국 시간 오전 9시에 열려요. 타입을 datetime 대신 AwareDatetime으로 적으면 시간대가 없는 값을 거절해요. 응답은 UTC로 나와요. 12월 31일 15시와 1월 1일 0시는 글자는 달라도 같은 순간이에요. 화면에서는 자바스크립트의 Date가 고객의 시간대로 바꿔서 보여 줘요. 데이터베이스의 컬럼도 시간대를 다루는 timestamptz 타입으로 만들었어요.")

o = d.page("money", E5, "금액은 정수로 계산해요")
M = out_lines(HERE, "try_money")
c = Code(96, 200, 900, S("project/try_money.py"), "try_money.py · 1,300원의 30% 할인", "py", 27, FOLDER)
t = Term(1030, 200, 794, [("cmd", "uv run try_money.py"), ("err", M[1]), ("err", M[2]), ("ok", M[3]), ("ok", M[4]), ("err", M[5])], 27, "터미널 · " + FOLDER, sid="money", attrs=rise(1))
o += [c.html(), c.box(2, 4, "int(price * 0.7)", BAD), t.html(), t.box(2, 2, "909", BAD), c.box(3, 5, "price * 70 // 100", OK), t.box(3, 3, "910", OK)]
o.append(sides(96, 200 + max(c.h, t.h) + 50, 1728, [("원 단위는 int면 충분해요", "퍼센트를 정수로 곱한 다음 100으로 나누면 909원 대신 910원이 나와요.", OK, 3), ("소수가 필요하면 Decimal", "달러의 센트나 환율은 Decimal로 받아요. Decimal(0.7) 대신 Decimal(\"0.7\")처럼 글자로 넣어요.", PYT, 4)], 40, 34))
o.append(caption(960, "컴퓨터는 0.7을 정확히 저장하지 못해요. float은 측정값에 쓰고 금액에는 쓰지 않아요.", 5))
d.save("money", o, "1,300원짜리 상품을 30% 할인하면 910원이에요. 그런데 0.7을 곱하면 909.999로 시작하는 값이 나오고, 정수로 바꾸면 909원이 돼요. 컴퓨터가 소수를 이진수로 저장하면서 아주 작은 차이가 생기기 때문이에요. 원 단위만 쓰는 서비스라면 가격을 int로 두고 퍼센트도 정수로 계산해요. 센트처럼 소수가 필요하면 Decimal을 쓰고, 데이터베이스의 컬럼은 numeric 타입으로 만들어요. 할인 금액의 끝자리를 올릴지 버릴지는 회사의 규칙을 확인해요.")

# =====================================================================================================================
E6 = "6. 요청과 응답의 모델 나누기"
o = d.page("split", E6, "쓰는 곳마다 필요한 필드가 달라요")
COLS = [("ProductIn", "등록과 전체 수정", RULE), ("ProductPatch", "일부 수정", OUT), ("Product", "응답", OK)]
RW = [("id", "없어요", "없어요", "있어요"), ("name", "꼭 필요", "보낼 때만", "있어요"), ("price", "꼭 필요", "보낼 때만", "있어요"), ("sold_out", "기본값 false", "보낼 때만", "있어요"), ("값의 규칙", "확인해요", "보낸 값만 확인", "확인하지 않아요"), ("모르는 이름", "거절", "거절", "오지 않아요")]
for j, (h, s_, col) in enumerate(COLS):
    x = 440 + j * 470
    o += [T(x, 210, h, 36, col, 440, mono=True, align="center", attrs=rise(1 + j)), T(x, 262, s_, 28, SUB, 440, align="center", attrs=rise(1 + j), weight=400)]
o.append(line(96, 318, 1728))
for i, r in enumerate(RW):
    y = 340 + i * 80
    o.append(T(96, y, r[0], 32, INK, mono=r[0].isascii()))
    o += [T(440 + j * 470, y, r[1 + j], 31, INK, 440, align="center", attrs=rise(1 + j), weight=400) for j in range(3)]
    o.append(line(96, y + 62, 1728))
o.append(caption(850, "하나로 합치면 고객이 id를 보내도 되고, 응답에서 필드가 빠져도 되는 모델이 돼요.", 4))
d.save("split", o, "상품을 다루는 모델은 세 개예요. 등록할 때는 id를 서버가 정하니 받지 않아요. 일부만 고칠 때는 모든 필드를 보내지 않아도 되고, 응답에는 모든 필드가 있어야 해요. 하나로 합치면 모든 필드를 비워도 되는 모델이 되고, 문서를 보는 사람은 무엇을 꼭 보내야 하는지 알 수 없어요. 값의 규칙을 확인할지도 달라요. 들어오는 값은 확인하지만, 이미 저장된 값을 보낼 때는 다시 확인하지 않아요. 응답에서도 확인하면 어떤 문제가 생기는지는 다음 장에 나와요.", part=("p6", "요청과 응답의 모델 나누기"))

o = d.page("heir", E6, "응답 모델이 요청 모델을 상속하면 조회가 실패해요")
t = Term(96, 200, 1728, [("cmd", cmd("heir_500")), ("err", body("heir_500")), ("dim", "Coupon이 CouponFields를 상속하게 고친 뒤"), ("ok", body("heir_200"))], 26, "터미널 · 예전에 만든 “봄맞이 할인” 쿠폰 조회하기", sid="heir")
c1 = Code(96, 200 + t.h + 26, 852, "class CouponIn(CouponFields):  # 규칙\n    …\n\n\nclass Coupon(CouponIn):\n    id: int", "좋지 않은 예", "py", 26, attrs=rise(2))
c2 = Code(972, 200 + t.h + 26, 852, "class CouponIn(CouponFields):  # 규칙\n    …\n\n\nclass Coupon(CouponFields):\n    id: int", "models.py", "py", 26, FOLDER, attrs=rise(3))
o += [t.html(), t.box(1, 1, '"code":"SERVER_ERROR"', BAD), c1.html(), c2.html(), c1.box(2, 4, "CouponIn", BAD), c2.box(3, 4, "CouponFields", OK)]
o.append(sides(96, 200 + t.h + c1.h + 66, 1728, [("새 규칙이 예전 데이터에도 적용됐어요", "공백이 있는 코드는 규칙을 만들기 전에 저장됐어요. 응답을 만들 때 다시 확인하면서 ResponseValidationError가 났어요.", BAD, 4)], 40, 34))
o.append(caption(972, "필드 목록만 부모에 두고, 규칙은 요청 모델에만 적어요.", 5))
d.save("heir", o, "쿠폰의 응답 모델은 요청 모델에 id만 더하면 되니 상속해서 만들기 쉬워요. 그런데 상속하면 규칙도 함께 물려받아요. 올봄에 만든 봄맞이 할인 쿠폰은 코드에 공백이 있고, 코드에 글자와 숫자만 쓰는 규칙은 그 뒤에 생겼어요. 이 쿠폰을 조회하면 응답을 만들면서 규칙을 다시 확인하고, 맞지 않으니 500이 나와요. 고객은 잘못한 것이 없는데 이미 받은 쿠폰을 볼 수 없게 돼요. 그래서 필드의 이름과 타입만 CouponFields에 두고, 규칙은 CouponIn에만 적었어요. 예전 쿠폰은 연습하려고 데이터베이스에 직접 넣었어요.")

o = d.page("tests", E6, "규칙마다 틀린 값을 하나씩 보내 봐요")
c = Code(96, 200, 1728, S("project/test_rules.py", "    \"change, name, message\"", 12, 0).replace('    "change', '@pytest.mark.parametrize(\n    "change', 1), "test_rules.py", "py", 23, FOLDER)
o += [c.html(), c.box(1, c.find("COUPON | change"), "COUPON | change", RULE)]
ok = next(l for l in out_lines(HERE, "test_project") if " passed" in l).strip("= ").split(" in ")[0]
o.append(sides(96, 200 + c.h + 34, 1728, [("올바른 요청에서 하나만 바꿔요", "두 딕셔너리를 |로 합치면 뒤의 값으로 바뀐 새 딕셔너리가 돼요. 다른 이유로 실패하는 일이 없어요.", RULE, 1), ("경계에 있는 값을 골라요", "0원, 공백 세 칸, 시작과 같은 시각처럼 통과와 거절이 갈리는 값에서 실수가 잦아요. " + f"새 테스트까지 {ok}예요.", OK, 2)], 36, 33))
d.save("tests", o, f"규칙을 확인하는 테스트예요. 올바른 쿠폰 요청을 하나 만들어 두고, 한 번에 한 가지만 틀리게 바꿔서 보내요. 세로 막대는 두 딕셔너리를 합치는 연산자이고, 이름이 같으면 뒤의 값을 써요. 기대하는 칸의 이름과 문구까지 확인하니, 규칙이나 문구가 바뀌면 테스트가 실패해서 바로 알 수 있어요. 규칙은 경계에서 틀리기 쉬워요. 0보다 커야 하는 값에는 0을, 시작보다 늦어야 하는 값에는 같은 시각을 보내 봐요. 전체 테스트는 {ok}예요.")

o = d.page("cost", E6, "규칙을 추가할 때의 장단점")
for k, (h, ls, col) in enumerate((("좋은 점", ["잘못된 값이 저장되기 전에 알아요", "함수 안의 if가 줄어요", "/docs에 규칙이 함께 나와요"], OK), ("어려운 점", ["모델과 클래스가 늘어요", "쓰고 있는 앱의 요청이 거절될 수 있어요", "이름을 바꾸는 설정을 모르면 헷갈려요"], BAD))):
    x = 96 + k * 884
    o.append(T(x, 216, h, 40, col, attrs=rise(1 + k) if k else ""))
    for j, l in enumerate(ls):
        o += [T(x, 306 + j * 92, l, 33, INK, attrs=rise(1 + k) if k else "", weight=400), f'<div style="position:absolute;left:{x}px;top:{376 + j * 92}px;width:844px;height:2px;background:{LINE}"></div>']
o.append(sides(96, 630, 1728, [("쓰고 있는 API에 forbid를 켤 때", "먼저 모르는 이름을 기록만 하면서 며칠 동안 어떤 앱이 보내는지 확인하고, 앱을 고친 다음에 켜요.", RULE, 3)], 40, 34))
o.append(caption(810, "검사를 엄격하게 바꾸는 것도 29강에서 본 “예전 화면이 멈추는 변경”이에요.", 4))
d.save("cost", o, "규칙을 모델에 적을 때의 좋은 점과 어려운 점을 비교했어요. 잘못된 값이 저장된 뒤에 고치려면 데이터를 하나씩 찾아야 하니, 들어올 때 막는 편이 훨씬 쉬워요. 숫자의 범위 같은 규칙은 docs에도 나와서 앱 개발자가 미리 볼 수 있어요. 대신 이미 쓰고 있는 API에 갑자기 켜면 문제가 돼요. 그동안 틀린 이름을 보내면서도 잘 동작하던 앱이 하루아침에 422를 받아요. 어떤 앱이 무엇을 보내는지 먼저 기록해 보고, 앱을 고친 것까지 확인한 다음에 켜요. 새로 만드는 주소에는 처음부터 켜요.")

d.trouble([("모르는 이름이에요", "모델에 없는 이름을 보냈어요", "/docs에서 이름을 확인해요"), ("KeyError: 'soldOut'", "SQL 결과의 이름이 sold_out으로 바뀌었어요", "파이썬 코드에서는 sold_out을 써요"), ("화면에 undefined가 나와요", "직접 만든 JSON에 파이썬 이름이 나갔어요", "model_dump(by_alias=True)를 써요"),
           ("can't compare offset-naive …", "시간대가 있는 값과 없는 값을 비교했어요", "datetime.now(timezone.utc)를 써요"), ("값이 None이 돼요", "validator에서 return을 빠뜨렸어요", "return value, return self를 적어요"), ("ResponseValidationError", "응답 모델이 규칙까지 상속했어요", "필드만 있는 부모를 상속해요"), ("Invalid HTTP request received", "주소에 한글을 그대로 적었어요", "curl -G --data-urlencode를 써요")],
          "막힐 때 보는 표예요. 이름을 바꾸는 설정을 넣은 뒤에는 KeyError와 undefined가 자주 나와요. 파이썬 코드에서는 sold_out처럼 밑줄이 있는 이름을, 화면에서는 soldOut처럼 대문자가 섞인 이름을 썼는지부터 확인하면 틀린 곳을 찾기 쉬워요.")
d.recap([("모르는 이름을 거절할 때", 'extra="forbid"', "우리 앱이 보내는 요청에만", RULE), ("같은 규칙을 다시 쓸 때", "Annotated", "Name, Conn, CurrentUser", PYT), ("값을 정리할 때", "@field_validator", "return value", OK), ("값끼리 비교할 때", "@model_validator", 'mode="after", return self', OUT), ("화면 이름을 바꿀 때", "alias_generator", "model_dump(by_alias=True)", INK)],
        "28강부터 만든 shop-format을 내 프로젝트의 시작 코드로 써 보세요. 네 강의의 규칙이 모두 들어 있어요.",
        "오늘 배운 것을 언제 쓰는지 정리한 표예요. 28강부터 네 강의에 걸쳐 요청과 응답의 규칙을 정했어요. 보낸 필드만 고치고, 목록의 모양과 오류의 모양을 맞추고, 틀린 요청은 저장하기 전에 거절해요. 새 프로젝트를 시작할 때 이 네 가지를 먼저 정해 두면 화면과 서버를 함께 만들기 쉬워요.", head="해 볼 일")
d.cheatsheet("요청 모델의 규칙", ("모델에 적기", RULE, [('extra="forbid"', "모르는 이름 거절"), ("StringConstraints", "공백 지우기, 글자 수"), ("@field_validator", "값 하나 정리하고 확인"), ("@model_validator", "여러 값 비교"), ("AwareDatetime", "시간대가 있는 날짜만"), ("alias_generator=to_camel", "화면 이름을 camelCase로")]),
             ("정하는 기준", OK, [("우리 앱이 보내면", "forbid로 거절해요"), ("다른 회사가 보내면", "모르는 이름을 무시해요"), ("데이터베이스를 봐야 알면", "함수 안에서 409로 거절해요"), ("금액", "int 또는 Decimal"), ("응답 모델", "필드만 상속하고 규칙은 빼요"), ("직접 만든 JSON", "by_alias=True를 확인해요")]),
             "왼쪽은 모델에 적는 규칙이고, 오른쪽은 어디에 어떤 규칙을 쓸지 정하는 기준이에요. 새 요청 모델을 만들 때 오른쪽을 먼저 보고 왼쪽에서 골라요.", kw=(380, 370))
d.finish(ORDER, [("eye-off", BAD, "조용히 사라지는 값", "lost", "places"), ("shield-check", RULE, "모르는 이름 거절하기", "forbid", "webhook"), ("tag", PYT, "자주 쓰는 규칙에 이름 붙이기", "name", "filter"),
                 ("scale", OUT, "값을 정리하고 서로 비교하기", "clean", "indb"), ("calendar-clock", INK, "이름, 날짜, 금액의 규칙", "camel", "money"), ("copy", OK, "요청과 응답의 모델 나누기", "split", "cost")],
         "여섯 파트로 진행해요. 먼저 잘못 보낸 값이 성공으로 처리되는 문제를 확인하고, 두 번째와 세 번째 파트에서 모르는 이름을 거절하고 되풀이되는 규칙에 이름을 붙여요. 네 번째 파트에서는 값을 정리하고 두 값을 비교하는 함수를 만들어요. 다섯 번째 파트에서는 이름과 날짜, 금액에서 자주 하는 실수를 다루고, 마지막 파트에서는 요청과 응답의 모델을 나누지 않았을 때 나는 오류를 확인해요.")
