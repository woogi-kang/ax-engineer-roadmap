"""Generates every slide of "목록과 성공 응답의 형식" (FastAPI 29강) and slides/deck.json.

Story: a customer with exactly 20 orders sees a "더 보기" button that brings nothing, because GET /orders answers a bare list and the page has to
guess from its length. Part 2 turns the list into an object with items and nextBefore and asks the database for one row more. Part 3 compares the
cursor with page numbers (a row seen twice, the time in a million rows). Part 4 builds the same answer unwrapped, list-only and fully wrapped,
looks at four public APIs and picks a rule. Part 5 is the response model: what a direct JSONResponse leaks. Part 6 changes an answer that a page
already uses.

Real output: tools/demo.py (tools/out/*.txt; the page is run in jsdom by tools/orders.js). Code is read from start/ and project/.
Roles: the items blue, next page and safe green, broken red, wrapper purple, numbers orange.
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
d = Deck(sys.argv[1], "목록과 성공 응답의 형식", subject="FastAPI", n=29, created="2026-12-31T03:00:00Z")
ITEM, NEXT, BAD, WRAP, NUMC = BL, GR, RED, PUR, OR
FOLDER = "shop-format"
ORDER = ["cover", "toc", "twenty", "empty", "bare", "object", "plus_one", "generic", "run", "screen", "numbered", "drift", "speed", "choose",
         "three", "wrapcode", "always200", "real", "pick", "cost_safe", "cost_leak", "respmodel", "nulls", "breaks", "add", "v2", "tests", "trouble", "recap", "cheatsheet"]


def P(name, *spec):
    return pick(HERE, name, *spec)


def S(path, start=None, n=None, dedent=0):
    return src(HERE, path, start, n, dedent)


def body(name):
    return out_lines(HERE, name)[-1]


def shots(name):
    return {r["step"]: r for r in (json.loads(l) for l in out_lines(HERE, name) if l.startswith("{"))}


def page_(x, y, w, h, state, rows, more, attrs="", color=INK):
    """orders.html redrawn with the texts the real page showed."""
    li = "".join(p(f"font-size:26px;line-height:1.3;padding:9px 0;border-bottom:1px solid #DDDDDD;color:{INK};white-space:nowrap", e(r)) for r in rows)
    btn = p(f"font-size:26px;line-height:1;padding:12px 20px;border:2px solid #B9BCC4;border-radius:8px;background:#EFEFEF;color:{INK};align-self:flex-start", "더 보기") if more else ""
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 0 0 2px {LINE},0 10px 30px rgba(29,35,48,.10)">'
            f'<div style="height:44px;background:#E3E5EA;display:flex;align-items:center;gap:9px;padding:0 18px">'
            + "".join(f'<div style="width:13px;height:13px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:12px;font-size:20px;color:{SUB};white-space:nowrap", "localhost:8000/my-orders") + '</div>'
            f'<div style="padding:20px 28px;display:flex;flex-direction:column;gap:14px">' + p(f"font-size:28px;font-weight:700;line-height:1.3;background:#F3F3F0;padding:12px 18px;color:{color}", e(state))
            + f'<div style="display:flex;flex-direction:column">{li}</div>{btn}</div></div>')


def short(name, n=1):
    """The answer of a list with only the first item, cut with …"""
    return body(name)


def jcode(x, y, w, text, title, fs=24, attrs="", tid=None):
    return Code(x, y, w, text, title, "json", fs, attrs=attrs, tid=tid)


SS, SP = shots("screen_start"), shots("screen_project")
assert SS["login"]["more"] and SS["more"]["state"] == "더 볼 주문이 없어요" and not SP["login"]["more"]

# =====================================================================================================================
art = [T(1010, 250, "주문 목록 응답에 담을 것", 34, "#DDE2EC", attrs=rise(1))]
for k, (nm, t_, col) in enumerate((("items", "이번에 보낸 주문", ITEM), ("nextBefore", "다음 요청에 넣을 번호", NEXT))):
    art += [plate(1010, 320 + k * 170, 330, 110, col, None, 14, rise(2 + k), cell(nm, 38, "#FFFFFF", True)), T(1370, 350 + k * 170, t_, 34, "#F6F5F1", attrs=rise(2 + k))]
d.cover(["목록과 성공 응답의", "형식"], ["페이징, 감싸기, 응답 모델"], art,
        "주문 목록 응답의 모양을 정해요. 지금은 주문 리스트만 보내서, 화면이 뒤에 주문이 더 있는지 알 수 없어요. 리스트를 객체에 넣어 다음 페이지 정보를 함께 보내고, 페이지 번호를 쓰는 방법과 비교해요. 그다음에는 응답 전체를 감쌀지도 정해요. 회사마다 형식이 달라서 세 가지 방법을 모두 만들어 보고 장단점을 비교해요. 5강의 응답 모델과 20강의 주문 목록을 이어서 쓰는데, 20강을 듣지 않았어도 필요한 코드는 시작 파일에 들어 있어요.")

# =====================================================================================================================
E1 = "1. 목록을 리스트로만 보낼 때"
LAST = SS["login"]["last"]
o = d.page("twenty", E1, "주문이 20건인데 “더 보기”가 나와요")
o.append(page_(96, 210, 780, 520, SS["login"]["state"], ["20번 · 필통 1개 · 접수", "19번 · 스프링노트 1개 · 접수", "⋮", LAST], True))
o.append(arrow(900, 470, 1010, 470, BAD, 1, 6, 22))
o.append(T(890, 410, "누르면", 28, BAD, attrs=rise(1)))
o.append(page_(1044, 210, 780, 520, SS["more"]["state"], ["20번 · 필통 1개 · 접수", "19번 · 스프링노트 1개 · 접수", "⋮", LAST], False, rise(1), BAD))
o.append(T(96, 770, "haneul의 주문은 정확히 20건이에요. 버튼을 눌러도 새로 나오는 주문이 없어요.", 36, INK, 1728, attrs=rise(2)))
o.append(caption(850, "주문이 40건, 60건인 고객도 마지막 페이지에서 같은 일을 겪어요.", 3))
d.save("twenty", o, "고객이 자기 주문을 보는 화면이에요. 한 번에 20건씩 보여 주고, 더 있으면 더 보기 버튼이 나와요. haneul의 주문은 정확히 20건이라 첫 화면에 모두 나왔는데도 버튼이 있어요. 눌러도 새 주문은 없고 더 볼 주문이 없다는 안내만 나와요. 주문 건수가 20의 배수인 고객은 모두 이 일을 겪어요. 화면은 실제 서버에 연결했을 때 나온 문구로 다시 그렸고, 가운데 주문은 점으로 줄였어요. 슬라이드의 출력은 파이썬 3.15.3, FastAPI 0.168.3으로 실행한 결과예요.", part=("p1", "목록을 리스트로만 보낼 때"))

o = d.page("empty", E1, "빈 목록을 받아야 끝인지 알 수 있어요")
t = Term(96, 200, 1728, [("cmd", 'curl "localhost:8000/orders?limit=2&before=3" -H "Authorization: Bearer $TOKEN"'), ("out", body("list_last")), ("", ""), ("cmd", 'curl "localhost:8000/orders?limit=2&before=1" -H "Authorization: Bearer $TOKEN"'), ("out", body("list_empty"))], 26, "터미널 · 두 건씩 받을 때의 마지막 두 요청", sid="empty")
c = Code(96, 200 + t.h + 26, 1728, S("start/orders.html", "more.hidden = orders.length", 1, 4), "orders.html", "js", 28, FOLDER)
o += [t.html(), t.box(1, t.find("[]"), "[]", BAD), c.html(), c.box(2, 0, "orders.length < 20", BAD)]
o.append(sides(96, 200 + t.h + c.h + 80, 1728, [("화면은 받은 개수로 판단해요", "20건보다 적게 받으면 끝이라고 봐요. 딱 20건을 받으면 뒤에 더 있는지 알 수 없어서 한 번 더 요청해요.", BAD, 2)], 40, 34))
d.save("empty", o, "서버가 보낸 응답을 보면 이유를 알 수 있어요. 보기 쉽게 주문을 두 건씩 받았어요. before는 이 번호보다 작은 주문을 조회하라는 뜻이고, 20강에서 만든 매개변수예요. 첫 요청에서 마지막 두 건을 받았지만, 응답에는 여기가 끝이라는 표시가 없어요. 한 번 더 요청해서 빈 리스트를 받은 뒤에야 끝인 것을 알 수 있어요. 화면 코드도 받은 개수가 20보다 적은지 보고 판단해요. 그래서 고객은 버튼을 한 번 더 누르고, 서버는 필요 없는 요청을 처리해요.")

o = d.page("bare", E1, "리스트에는 다른 정보를 넣을 자리가 없어요")
c1 = jcode(96, 210, 800, '[\n  {"id": 20, "productName": "필통"},\n  {"id": 19, "productName": "스프링노트"}\n]', "지금 응답", 30)
c2 = jcode(1024, 210, 800, '{\n  "items": [\n    {"id": 20, "productName": "필통"},\n    {"id": 19, "productName": "스프링노트"}\n  ],\n  "nextBefore": 19\n}', "바꿀 응답", 30, rise(1))
o += [c1.html(), c2.html(), c2.box(2, 5, '"nextBefore": 19', NEXT), c2.box(1, 1, '"items"', ITEM)]
o.append(T(96, 500, "주문이 아닌 정보를 넣으려면<br>모양을 바꿔야 해요.", 34, BAD, 800, attrs=rise(1)))
o.append(sides(96, 660, 1728, [("나중에 정보를 추가해도 화면이 멈추지 않아요", "전체 개수나 안내 문구가 필요해지면 items 옆에 필드를 추가해요. items만 읽는 화면은 고치지 않아도 돼요.", NEXT, 3)], 40, 34))
o.append(caption(850, "목록 응답은 처음부터 객체로 만들어요. 나중에 리스트를 객체로 바꾸면 예전 화면이 멈춰요.", 4))
d.save("bare", o, "지금 응답은 주문만 든 리스트라서, 다음 페이지가 있는지 알려 주고 싶어도 넣을 자리가 없어요. 주문 목록을 객체의 items에 넣으면 옆에 다른 정보를 함께 보낼 수 있어요. 여기서는 다음 요청에 쓸 번호를 nextBefore로 보내요. 나중에 전체 개수가 필요해지면 필드를 하나 추가하고, items만 읽던 화면은 고치지 않아도 돼요. 반대로 리스트로 시작했다가 객체로 바꾸면 그 응답을 쓰는 화면을 모두 고쳐야 해요. 이 문제는 6파트에서 직접 확인해요. 슬라이드의 응답은 필드를 줄여서 옮겼어요.")

# =====================================================================================================================
E2 = "2. 목록에 다음 페이지 담기"
o = d.page("object", E2, "nextBefore가 번호면 더 있고, null이면 끝이에요")
for k, (h, val, t_, col) in enumerate((("다음 페이지가 있을 때", '"nextBefore": 19', "before=19로 다음 페이지를 요청해요", NEXT), ("마지막 페이지일 때", '"nextBefore": null', "“더 보기” 버튼을 숨겨요", SUB))):
    x = 96 + k * 884
    a_ = rise(1 + k)
    o += [T(x, 216, h, 36, col, attrs=a_), plate(x, 280, 844, 150, "#FFFFFF", col, 16, a_, cell(e(val), 46, col, True), 4), arrow(x + 422, 440, x + 422, 520, col, 1 + k, 6, 20), T(x, 540, t_, 40, INK, 844, "center", attrs=a_)]
o.append(sides(96, 670, 1728, [("화면은 페이지 크기를 몰라도 돼요", "서버에서 20건을 30건으로 바꿔도 화면 코드는 고치지 않아요. 마지막 페이지인지는 서버가 알려 줘요.", ITEM, 3)], 40, 34))
o.append(caption(850, "필드 이름은 회사마다 달라요. next_cursor, next_page_token, has_more도 다음 페이지가 있는지 알려 줘요.", 4))
d.save("object", o, "응답에 추가할 필드는 nextBefore 하나예요. 다음 페이지가 있으면 다음 요청에 쓸 번호가 들어 있고, 마지막 페이지면 null이에요. 화면은 이 번호를 그대로 before에 넣어 요청하고, null이면 버튼을 숨겨요. 한 페이지가 몇 건인지는 화면 코드에 적지 않아도 돼요. 다른 회사 API에도 다음 페이지가 있는지 알려 주는 필드가 있어요. 구글은 next_page_token, 슬랙은 next_cursor, 스트라이프는 has_more라는 이름을 써요.", part=("p2", "목록에 다음 페이지 담기"))

o = d.page("plus_one", E2, "한 건을 더 조회해서 다음 페이지 확인하기")
c = Code(96, 200, 1728, S("project/orders.py", '        sql = f"{LINES} WHERE orders.user_id', 5, 0).replace("        sql", "sql", 1).replace("        rows", "rows", 1).replace("\n    ", "\n"), "orders.py", "py", 25, FOLDER)
o += [c.html(), c.box(1, 1, "limit + 1", NUMC), c.box(2, 2, "rows[:limit]", ITEM), c.box(3, 3, "len(rows) > limit", NEXT)]
y = 200 + c.h + 40
o.append(T(96, y, "limit이 2이고 주문이 3건 남았을 때", 30, SUB, attrs=rise(1)))
for k, (t_, col, kind) in enumerate((("20번", ITEM, True), ("19번", ITEM, True), ("18번", NUMC, False))):
    o.append(plate(96 + k * 230, y + 54, 210, 90, "#FFFFFF" if not kind else col, col, 12, rise(1 if kind else 2), cell(t_, 34, "#FFFFFF" if kind else col), 4, not kind))
o.append(T(810, y + 60, "18번은 확인에만 쓰고 보내지 않아요.<br>nextBefore에는 19를 넣어요.", 32, INK, 1000, attrs=rise(3), weight=400))
o.append(sides(96, y + 190, 1728, [("전체 개수를 세지 않아도 돼요", "한 행만 더 읽기 때문에 주문이 100만 건이어도 걸리는 시간이 거의 같아요.", NEXT, 4)], 40, 34))
d.save("plus_one", o, "다음 페이지가 있는지 확인하는 방법이에요. 두 건을 보여 줄 때 세 건을 조회해요. 세 번째 행이 나오면 다음 페이지가 있고, 나오지 않으면 마지막 페이지예요. 세 번째 행은 확인에만 쓰고, 보내기 전에 rows[:limit]으로 잘라 내요. nextBefore에는 보낸 주문 가운데 마지막 번호를 넣어요. before는 이 번호보다 작은 주문을 찾는 조건이라서, 18번을 넣으면 다음 페이지에서 18번이 빠져요. 전체 개수를 세는 방법도 있지만 훨씬 느려요. 걸리는 시간은 3파트에서 비교해요.")

o = d.page("generic", E2, "Page[T]로 목록 모델을 한 번만 만들기")
c = Code(96, 200, 1728, S("project/models.py", "class Page[T]", 3) + "\n\n\n" + S("project/orders.py", ") -> Page[OrderLine]:", 1), "models.py와 orders.py", "py", 30, FOLDER)
o += [c.html(), c.box(1, 0, "[T]", WRAP), c.box(1, 1, "list[T]", WRAP), c.box(2, c.find("-> Page"), "Page[OrderLine]", ITEM)]
o.append(sides(96, 200 + c.h + 50, 1728, [("T는 나중에 정할 타입이에요", "Page[OrderLine]이라고 쓰면 items가 list[OrderLine]인 모델이 돼요. 상품 목록에는 Page[Product]라고 써요.", WRAP, 2),
                                          ("목록마다 모델을 만들지 않아요", "OrderPage, ProductPage, CouponPage를 따로 만들면 필드를 하나 추가할 때 세 곳을 고쳐야 해요.", BAD, 3)], 40, 34))
o.append(caption(880, "/docs에는 Page_OrderLine_이라는 이름으로 나와요. 화면 개발자도 items에 어떤 필드가 있는지 볼 수 있어요.", 4))
assert "Page_OrderLine_" in out_lines(HERE, "docs")[1]
d.save("generic", o, "목록 응답의 모델을 만들어요. 클래스 이름 뒤 대괄호 안의 T는 타입이 들어갈 자리예요. list[int]에서 대괄호 안에 타입을 적는 것과 같은 방식이에요. 이렇게 안에 담을 타입을 쓸 때 정하는 클래스를 제네릭이라고 불러요. 주문 목록은 Page[OrderLine], 쿠폰 목록은 Page[Coupon]처럼 모델 하나를 여러 목록에 써요. 파이썬 3.12부터 쓸 수 있는 문법이라, 예전 코드에는 같은 뜻을 TypeVar와 Generic으로 적은 경우가 있어요. /docs에도 items에 든 타입까지 나와요.")

o = d.page("run", E2, "마지막 페이지에서 바로 null이 와요")
t = Term(96, 200, 1728, [("cmd", 'curl "localhost:8000/orders?limit=2" -H "Authorization: Bearer $TOKEN"'), ("out", body("page_first")), ("", ""), ("cmd", 'curl "localhost:8000/orders?limit=2&before=3" -H "Authorization: Bearer $TOKEN"'), ("out", body("page_last"))], 27, "터미널 · " + FOLDER, sid="run")
o += [t.html(), t.box(1, t.find('"nextBefore":19'), '"nextBefore":19', NEXT), t.box(2, t.find('"nextBefore":null'), '"nextBefore":null', NEXT)]
o.append(sides(96, 200 + t.h + 56, 1728, [("빈 목록을 받으려고 한 번 더 요청하지 않아요", "2번과 1번 주문을 받을 때 마지막 페이지라는 것도 함께 알 수 있어요.", NEXT, 3),
                                          ("주문이 없는 고객에게도 같은 모양으로 보내요", '{"items": [], "nextBefore": null}이 와요. 화면에서 주문이 없는 경우를 따로 처리하지 않아도 돼요.', ITEM, 4)], 44, 34))
d.save("run", o, "주문 목록을 고친 뒤에 같은 요청을 보냈어요. 첫 번째 응답은 nextBefore가 19라서, before에 19를 넣어 이어서 요청해요. 마지막 두 건이 온 응답은 nextBefore가 null이에요. 고치기 전에는 여기서 한 번 더 요청해 빈 목록을 받아야 했어요. 주문이 하나도 없는 고객에게는 items가 빈 리스트인 객체를 보내요. null이나 404를 보내지 않고 항상 같은 모양으로 보내야 화면 코드에서 for 문을 그대로 쓸 수 있어요.")

o = d.page("screen", E2, "화면은 nextBefore만 보고 버튼을 숨겨요")
c = Code(96, 200, 1060, S("project/orders.html", "const page = await", 9, 4), "orders.html", "js", 25, FOLDER)
o += [c.html(), c.box(1, 1, "page.items", ITEM), c.box(2, c.find("nextBefore = page"), "page.nextBefore", NEXT), c.box(2, c.find("more.hidden"), "nextBefore === null", NEXT)]
o.append(page_(1200, 200, 624, 420, SP["login"]["state"], ["20번 · 필통 1개 · 접수", "⋮", SP["login"]["last"]], False, rise(3)))
o.append(T(1200, 650, "버튼이 없어요", 34, NEXT, attrs=rise(3)))
o.append(sides(96, 700, 1060, [("화면 코드에서 숫자 20을 지웠어요", "한 페이지에 몇 건을 보낼지는 이제 서버에서만 정해요.", NEXT, 4)], 40, 34))
o.append(caption(880, "응답의 모양이 바뀌면 화면도 함께 고쳐야 해요. 여기서는 orders 대신 page.items를 읽게 고쳤어요.", 5))
d.save("screen", o, "화면 코드도 새 응답에 맞게 고쳐요. 주문은 page.items에서 꺼내고, 다음 요청에 쓸 번호는 page.nextBefore에서 읽어요. 이 값이 null이면 버튼을 숨겨요. 고친 화면을 실제 서버에 연결했더니 주문 20건이 나오고 더 보기 버튼은 나오지 않았어요. 고치기 전에는 화면 코드에 20이라는 숫자가 있어서, 서버에서 페이지 크기를 바꾸면 화면도 고쳐야 했어요. 이제는 서버만 고치면 돼요.")

# =====================================================================================================================
E3 = "3. 페이지 번호와 커서 비교하기"
o = d.page("numbered", E3, "관리 화면에는 페이지 번호와 전체 개수가 필요해요")
c = Code(96, 200, 1728, S("project/products.py", '@router_v2.get("")', 11).replace("conn=Depends(get_conn, scope=\"function\")", "conn=…"), "products.py", "py", 23.5, FOLDER, lh=1.45)
t = Term(96, 200 + c.h + 22, 1728, [("cmd", 'curl "localhost:8000/v2/products?page=2&size=3"'), ("out", body("v2_2"))], 26, "터미널 · " + FOLDER, sid="numbered")
o += [c.html(), c.box(1, c.find("LIMIT %s OFFSET %s"), "OFFSET %s", NUMC), c.box(2, c.find("count(*)"), "count(*)", NUMC), t.html(), t.box(3, 1, '"page":2,"size":3,"total":4', NUMC)]
o.append(T(96, 200 + c.h + t.h + 56, "total이 4이고 size가 3이니 모두 두 페이지예요. 담당자는 원하는 페이지로 바로 이동해요.", 34, INK, 1728, attrs=rise(4)))
d.save("numbered", o, "상품 담당자는 관리 화면에서 상품이 모두 몇 개인지 보고 3페이지로 바로 이동하고 싶어 해요. 이런 화면에는 페이지 번호를 받고 전체 개수를 함께 보내요. OFFSET에는 앞에서부터 몇 행을 건너뛸지 적어요. 한 페이지가 세 개일 때 2페이지를 보려면 앞의 세 행을 건너뛰어요. 전체 개수는 count로 한 번 더 조회해요. 응답 모델은 Page와 필드가 달라서 NumberedPage라는 이름으로 따로 만들었어요. 주소에 v2를 붙인 이유는 6파트에서 설명해요. 코드에서 conn의 설정은 점으로 줄였어요.", part=("p3", "페이지 번호와 커서 비교하기"))

ids = lambda n: [l.strip() for l in out_lines(HERE, n) if l.strip().isdigit()]
D1, D2, D3_ = ids("drift_1"), ids("drift_2"), ids("drift_3")
assert (D1, D2, D3_) == (["20", "19", "18"], ["18", "17", "16"], ["17", "16", "15"])
o = d.page("drift", E3, "보는 사이 새 주문이 들어오면 같은 주문이 또 나와요")
def rowof(x, y, nums, col, attrs="", mark=None):
    return "".join(plate(x + k * 130, y, 116, 84, BAD if n == mark else col, None, 12, attrs, cell(n, 38, "#FFFFFF", True)) for k, n in enumerate(nums))
o += [T(96, 214, "첫 페이지", 32, SUB), rowof(420, 200, D1, ITEM), T(850, 214, "첫 페이지를 보는 사이 21번 주문이 들어왔어요", 32, INK, attrs=rise(1))]
o += [line(96, 320, 1728), T(96, 356, "페이지 번호", 40, NUMC, attrs=rise(2)), T(96, 414, "OFFSET 3", 28, SUB, mono=True, attrs=rise(2)), rowof(420, 360, D2, ITEM, rise(2), "18"), T(850, 362, "맨 앞에 한 건이 늘어 한 자리씩 밀렸어요.<br>18번이 두 번 나와요.", 32, BAD, attrs=rise(2))]
o += [line(96, 490, 1728), T(96, 526, "커서", 40, NEXT, attrs=rise(3)), T(96, 584, "id < 18", 28, SUB, mono=True, attrs=rise(3)), rowof(420, 530, D3_, ITEM, rise(3)), T(850, 532, "18번보다 작은 번호를 찾으니<br>새 주문이 들어와도 17번부터 나와요.", 32, NEXT, attrs=rise(3))]
o.append(line(96, 660, 1728))
o.append(sides(96, 700, 1728, [("커서는 “어디까지 봤는지”를 가리키는 값이에요", "nextBefore로 받은 번호가 커서예요. 화면은 이 번호를 다음 요청에 그대로 넣어요.", NEXT, 4)], 40, 34))
o.append(caption(880, "반대로 보는 사이 주문이 지워지면, 페이지 번호로 볼 때는 한 건이 빠져요.", 5))
d.save("drift", o, "주문 목록에 페이지 번호를 쓰면 생기는 문제예요. 첫 페이지에서 20번, 19번, 18번을 보는 사이 21번 주문이 들어왔어요. 두 번째 페이지를 요청하면 앞의 세 건을 건너뛰는데, 맨 앞에 21번이 생겨서 나머지가 한 자리씩 밀렸어요. 그래서 18번이 다시 나와요. 커서를 쓰면 건너뛸 개수 대신 마지막으로 본 번호를 보내요. 18번보다 작은 번호를 찾기 때문에 새 주문이 들어와도 결과가 같아요. 네모 안의 번호는 실제 데이터베이스에서 조회한 결과예요. 새 글이 계속 올라오는 목록이나 스크롤로 이어 보는 목록에는 커서를 써요.")

SPD = json.loads(out_lines(HERE, "speed")[0])
o = d.page("speed", E3, "페이지 번호는 뒤쪽 페이지일수록 느려져요")
o.append(T(96, 206, "주문 100만 건이 든 테이블에서 20건을 조회한 시간", 32, SUB))
mx = max(SPD["page_far"], 1)
for k, (h, sub, key, col) in enumerate((("1페이지", "OFFSET 0", "page_1", NUMC), ("45,001페이지", "OFFSET 900000", "page_far", BAD), ("같은 위치를 커서로", "id < 100001", "cursor_far", NEXT), ("전체 개수 세기", "count(*)", "count", BAD))):
    y = 280 + k * 128
    w = max(6, round(SPD[key] / mx * 900))
    v = f"{SPD[key]:.0f}ms" if SPD[key] >= 1 else f"{SPD[key]:.2f}ms"
    o += [T(96, y, h, 36, INK, attrs=rise(1 + k)), T(96, y + 50, sub, 26, SUB, mono=True, attrs=rise(1 + k)), bar(520, y + 8, w, 60, col, 1 + k), T(520 + w + 24, y + 12, v, 38, col, attrs=rise(1 + k))]
o.append(caption(830, "OFFSET은 건너뛸 90만 행도 읽어요. 커서는 인덱스에서 그 번호를 바로 찾아요.", 5))
o.append(T(96, 890, f"고객 한 명의 주문 200건만 세면 {SPD['count_mine']:.2f}ms예요. 세는 범위가 넓을 때만 느려요.", 30, SUB, attrs=rise(5), weight=400))
d.save("speed", o, f"주문이 100만 건 든 연습용 테이블에서 시간을 쟀어요. 첫 페이지는 어느 방법이든 빨라요. 90만 건을 건너뛰는 뒤쪽 페이지는 {SPD['page_far']:.0f}밀리초가 걸렸어요. OFFSET이 건너뛸 행도 하나씩 읽으면서 세기 때문이에요. 같은 위치를 커서로 찾으면 {SPD['cursor_far']:.2f}밀리초예요. 인덱스는 어떤 값이 어느 행에 있는지 미리 정리해 둔 것이라, 여기서 주문 번호를 바로 찾아요. 전체 개수를 세는 데도 {SPD['count']:.0f}밀리초가 걸려요. 고객 한 명의 주문만 세면 빨라요. 상품이 수천 개인 관리 화면에서도 이런 차이를 느끼기 어려우니 페이지 번호를 써도 괜찮아요. PostgreSQL 18.7에서 열한 번씩 실행한 중앙값이에요.")

o = d.page("choose", E3, "화면에 맞춰 커서와 페이지 번호 고르기")
o += [T(560, 206, "커서", 40, NEXT, 600, "center"), T(1210, 206, "페이지 번호", 40, NUMC, 600, "center")]
for k, (h, a_, b_) in enumerate((("화면", "더 보기 버튼, 스크롤", "1 2 3 페이지 이동"), ("전체 개수", "보통 보내지 않아요", "함께 보내요"), ("보는 사이 바뀔 때", "빠지거나 겹치지 않아요", "겹치거나 건너뛰어요"), ("데이터가 많을 때", "뒤쪽도 빨라요", "뒤쪽일수록 느려요"), ("할 수 없는 것", "10페이지로 바로 가기", "많은 데이터의 뒤쪽 빠르게 보기"))):
    y = 290 + k * 104
    o += [line(96, y - 14, 1728), T(96, y + 14, h, 32, SUB, attrs=rise(1 + k)), T(560, y + 14, a_, 32, INK, 600, "center", attrs=rise(1 + k)), T(1210, y + 14, b_, 32, INK, 600, "center", attrs=rise(1 + k))]
o.append(caption(850, "고객의 주문 목록은 커서, 담당자의 상품 관리는 페이지 번호로 만들었어요.", 6))
d.save("choose", o, "두 방법을 비교한 표예요. 고객이 스크롤하면서 이어 보는 목록에는 커서를 써요. 새 데이터가 들어와도 겹치지 않고 뒤쪽도 빨라요. 담당자가 표에서 페이지를 옮겨 다니는 화면에는 페이지 번호를 써요. 대신 보는 사이 데이터가 추가되거나 지워지면 겹치거나 빠질 수 있고, 데이터가 아주 많으면 뒤쪽이 느려요. 한 서비스에서 두 방법을 함께 써도 돼요. 쇼핑몰 API도 주문 목록에는 커서를, 상품 관리에는 페이지 번호를 써요.")

# =====================================================================================================================
E4 = "4. 응답을 감싸는 세 가지 방법"
o = d.page("three", E4, "같은 내용을 세 가지 모양으로 보낼 수 있어요")
WAY = [("감싸지 않기", ITEM, '{"id": 1, "name": "스프링노트"}', '[{"id": 20}, {"id": 19}]', "주소마다 데이터를 그대로 보내요"), ("목록만 객체로", NEXT, '{"id": 1, "name": "스프링노트"}', '{"items": [{"id": 20}, {"id": 19}],\n "nextBefore": 19}', "하나는 그대로, 목록에는 페이지 정보를 붙여요"),
       ("모두 감싸기", WRAP, '{"success": true,\n "data": {"id": 1, "name": "스프링노트"},\n "error": null}', '{"success": true,\n "data": {"items": […], "nextBefore": 19},\n "error": null}', "모든 응답의 바깥 모양이 같아요")]
o += [T(470, 200, "상품 하나", 28, SUB), T(1160, 200, "주문 목록", 28, SUB)]
for k, (h, col, one, many, t_) in enumerate(WAY):
    y = 248 + k * 206
    a_ = rise(1 + k)
    o += [line(96, y, 1728), T(96, y + 28, h, 36, col, attrs=a_), T(96, y + 82, t_, 25, SUB, 340, attrs=a_, weight=400)]
    for x, txt in ((470, one), (1160, many)):
        o.append(p(f"position:absolute;left:{x}px;top:{y + 28}px;width:664px;font-family:{MONO};font-size:24px;line-height:1.5;color:{INK};white-space:pre", e(txt), a_))
o.append(caption(890, "성공 여부를 상태 코드로 볼지, 본문의 success로 볼지가 가장 큰 차이예요.", 4))
d.save("three", o, "응답의 바깥 모양을 정하는 방법은 크게 세 가지예요. 첫 번째는 데이터를 그대로 보내는 방법으로, 지금까지 쓴 방식이에요. 두 번째는 상품 하나는 그대로 보내고 목록만 객체에 넣는 방법이에요. 2파트에서 주문 목록을 이렇게 바꿨어요. 세 번째는 모든 응답을 success, data, error 같은 필드로 감싸는 방법이고, 국내 회사의 API와 사내 규칙에서 자주 볼 수 있어요. 하나로 정해진 정답은 없어서, 세 번째 방법도 직접 만들어 보고 비교해요. 슬라이드의 응답은 필드를 줄여서 옮겼어요.", part=("p4", "응답을 감싸는 세 가지 방법"))

o = d.page("wrapcode", E4, "ApiResponse[T]로 모든 응답 감싸기")
W = S("project/wrapped.py", "class ApiResponse", 4) + "\n\n\n" + S("project/wrapped.py", "    try:", 5, 4)
c = Code(96, 200, 1100, W, "wrapped.py", "py", 24, FOLDER)
o += [c.html(), c.box(1, c.find("class ApiResponse"), "ApiResponse[T]", WRAP), c.box(3, c.find("response.status_code"), "response.status_code = error.status_code", NEXT)]
o.append(sides(1240, 214, 584, [("성공하면 data", "error는 null이에요.", WRAP, 1), ("실패하면 error", "data는 null이에요.", BAD, 2), ("상태 코드도 함께", "감싸더라도 404는 404로 보내요.", NEXT, 3)], 34, 32))
t = Term(96, 200 + c.h + 60, 1728, [("cmd", "curl localhost:8000/wrapped/products/1"), ("out", body("wrap_one")), ("cmd", "curl localhost:8000/wrapped/products/99"), ("out", body("wrap_404"))], 25, "터미널 · " + FOLDER, sid="wrapcode")
o += [t.html()]
d.save("wrapcode", o, "모든 응답을 감싸는 코드예요. ApiResponse도 Page처럼 제네릭으로 만들어요. T 자리에 data에 들어갈 타입을 적기 때문에 /docs에도 그 타입이 나와요. 성공하면 success가 true이고 data에 상품이 있어요. 실패하면 HTTPException을 잡아서 success를 false로 바꾸고 error에 이유를 넣어요. 이때 응답의 상태 코드도 404로 맞춰요. 상태 코드를 맞추는 줄을 빠뜨리면 어떻게 되는지 다음 쪽에서 확인해요. 여러 주소에 적용할 때는 30강에서 만들 예외 처리기에서 한 번에 감싸요.")

o = d.page("always200", E4, "실패에 200을 보내면 화면은 성공으로 처리해요")
t = Term(96, 200, 1728, [("cmd", "node -e 'fetch(\"http://localhost:8000/wrapped/products/99\").then(async (res) => console.log(…))'"), ("err", body("ok_200")), ("", ""), ("cmd", "node -e 'fetch(\"http://localhost:8000/wrapped/products/99\").then(async (res) => console.log(…))'"), ("ok", body("ok_404"))], 27, "터미널 · 위는 200, 아래는 404로 보냈을 때", sid="always200")
o += [t.html(), t.box(1, t.find("200 res.ok"), "res.ok = true", BAD), t.box(2, t.find("404 res.ok"), "res.ok = false", NEXT)]
o.append(sides(96, 200 + t.h + 50, 1728, [("본문에는 실패, 상태 코드에는 성공", "if (!res.ok) 안의 코드가 실행되지 않아서, 빈 상품 화면이 나오거나 data를 읽다가 멈춰요.", BAD, 3),
                                          ("다른 프로그램도 실패를 성공으로 처리해요", "10강의 재시도 프로그램, 25강의 E2E 테스트, 26강의 부하 테스트, 서버 상태를 보는 도구도 상태 코드를 보고 판단해요.", BAD, 4)], 44, 34))
o.append(caption(880, "감싸더라도 상태 코드는 27강에서 정한 대로 보내요.", 5))
d.save("always200", o, "감싸는 방식에서 자주 생기는 실수예요. 본문에 success가 있으니 상태 코드는 항상 200으로 보내도 된다고 생각하기 쉬워요. 없는 상품을 요청하고 자바스크립트의 res.ok를 출력해 봤어요. 200으로 보내면 res.ok가 true라서 화면은 성공으로 처리해요. 그러면 모든 화면에서 res.ok 대신 success를 확인해야 하고, 한 곳이라도 빠뜨리면 실패한 요청을 오류 없이 성공으로 처리해요. 재시도 프로그램이나 부하 테스트 도구도 상태 코드를 보기 때문에 같은 문제가 생겨요. 명령에서 점으로 줄인 부분은 상태 코드와 본문을 함께 출력하는 코드예요.")

o = d.page("real", E4, "공개 API 네 곳의 응답 모양")
API = [("Stripe", "목록만 객체로", NEXT, '{"object": "list", "data": […], "has_more": false}', "하나를 조회하면 감싸지 않고 바로 보내요"), ("카카오 로컬", "목록만 객체로", NEXT, '{"meta": {"total_count": 14, "is_end": true}, "documents": […]}', "페이지 정보는 meta에 있어요"),
       ("GitHub", "감싸지 않기", ITEM, "[…]", "다음 페이지 주소는 Link 헤더에 있어요"), ("Slack", "모두 감싸기", WRAP, '{"ok": false, "error": "channel_not_found"}', "실패해도 200인 경우가 많아서 ok를 꼭 확인해야 해요")]
for k, (n, kind, col, ex, t_) in enumerate(API):
    y = 214 + k * 162
    a_ = rise(1 + k)
    o += [T(96, y + 4, n, 38, INK, attrs=a_), T(96, y + 60, kind, 28, col, attrs=a_), T(470, y + 4, e(ex), 29, INK, mono=True, attrs=a_), T(470, y + 60, t_, 30, SUB, attrs=a_, weight=400), line(96, y + 128, 1728)]
o.append(caption(880, "큰 회사도 방식이 서로 달라요. 한 서비스 안에서는 모든 주소가 같은 규칙을 따라요.", 5))
d.save("real", o, "많이 쓰는 API 네 곳의 응답을 공식 문서에서 확인했어요. 스트라이프는 목록을 data에 넣고, 뒤에 더 있는지 has_more로 알려 줘요. 결제 하나를 조회하면 감싸지 않고 바로 보내요. 카카오 로컬은 검색 결과를 documents에, 페이지 정보를 meta에 넣어요. 깃허브는 리스트를 그대로 보내고, 다음 페이지 주소를 응답 헤더에 넣어요. 슬랙은 모든 응답에 ok가 있어요. 실패해도 상태 코드가 200인 경우가 많아서, 슬랙 API를 쓸 때는 본문의 ok를 꼭 확인해야 해요. 다른 회사 API를 연결할 때는 우리 규칙과 같을 거라고 짐작하지 말고 문서부터 확인해요. 예시는 문서의 응답에서 필드를 줄여 옮겼어요.")

o = d.page("pick", E4, "응답을 감쌀지 정하는 기준")
PK = [("이미 정한 규칙이 있을 때", "회사나 팀의 규칙을 그대로 따라요. 새 주소만 모양이 다르면 화면 개발자가 그 주소만 따로 처리해야 해요.", INK), ("새로 시작할 때", "목록만 객체로 만들어요. 성공과 실패는 상태 코드로 알리고, 상품 하나를 보낼 때는 감싸지 않아요.", NEXT),
      ("모든 응답에 같은 정보를 붙여야 할 때", "서버 시각이나 화면에 띄울 안내처럼 항상 함께 보낼 정보가 있으면 모두 감싸요. 상태 코드도 함께 맞춰요.", WRAP)]
for k, (h, b_, col) in enumerate(PK):
    s_, _ = side(96, 220 + k * 176, 1728, h, b_, col, 1 + k, 38)
    o.append(s_)
o.append(T(96, 770, "이 과목의 쇼핑몰 API는 목록만 객체로 보내요.", 38, NEXT, attrs=rise(4)))
o.append(caption(850, "한 서비스에서 섞어 쓰지 않도록, 정한 규칙을 문서에 적고 새 주소를 만들 때마다 확인해요.", 5))
d.save("pick", o, "세 방법 가운데 하나를 고르는 기준이에요. 회사에 이미 규칙이 있으면 그 규칙을 따라요. 감싸는 방식을 좋아하지 않더라도, 주소마다 모양이 다른 것보다는 나아요. 규칙이 없는 새 서비스라면 목록만 객체로 만드는 방법을 추천해요. FastAPI의 반환 타입과 문서를 그대로 쓸 수 있고 코드도 짧아요. 모든 응답에 같은 정보를 붙여야 하면 모두 감싸는 방식이 편해요. 면접이나 회의에서 질문을 받으면 하나를 정답으로 말하기보다 이 기준으로 설명해 보세요. 이 과목에서는 두 번째 방법을 쓰고, 오류 응답의 모양은 30강에서 정해요.")

# =====================================================================================================================
E5 = "5. 응답 모델로 보낼 값 정하기"
o = d.page("cost_safe", E5, "반환 타입에 없는 필드는 응답에서 빠져요")
c = Code(96, 200, 1728, '@router.get("/{product_id}")\ndef read_product(product_id: int, conn=…) -> Product:\n    sql = f"SELECT {PRODUCT_COLS}, cost FROM products WHERE id = %s"\n    …\n    return product', "products.py · 원가 열까지 조회한 코드", "py", 28)
t = Term(96, 200 + c.h + 26, 1728, [("cmd", "curl localhost:8000/products/1"), ("out", body("cost_safe"))], 28, "터미널 · " + FOLDER, sid="cost_safe")
assert "cost" not in body("cost_safe") and '"cost":2100' in body("cost_leak")
o += [c.html(), c.box(1, 2, "cost", BAD), c.box(2, 1, "-> Product", NEXT), t.html()]
o.append(sides(96, 200 + c.h + t.h + 76, 1728, [("Product에 적은 필드만 나가요", "딕셔너리에는 원가 2,100원이 들어 있지만, FastAPI가 Product 모델에 맞춰 응답을 만들면서 cost를 뺐어요.", NEXT, 3)], 40, 34))
d.save("cost_safe", o, "상품 테이블에는 원가 cost 열이 있어요. 고객에게 보이면 안 되는 값이에요. 누군가 다른 기능을 만들다가 SQL에 cost를 추가했다고 가정해요. 함수가 반환하는 딕셔너리에는 원가가 들어 있지만 응답에는 없어요. 반환 타입에 Product라고 적으면 FastAPI가 반환한 값을 Product 모델에 맞춰 검사하고, 모델에 없는 필드는 빼고 보내기 때문이에요. 5강에서 배운 응답 모델이 하는 일이에요.", part=("p5", "응답 모델로 보낼 값 정하기"))

o = d.page("cost_leak", E5, "JSONResponse를 직접 반환하면 원가가 나가요")
c = Code(96, 200, 1728, "def read_product(product_id: int, conn=…) -> Product:\n    …\n    return JSONResponse(product)", "products.py · 마지막 줄만 바꿨어요", "py", 28)
t = Term(96, 200 + c.h + 26, 1728, [("cmd", "curl localhost:8000/products/1"), ("err", body("cost_leak"))], 28, "터미널 · " + FOLDER, sid="cost_leak")
o += [c.html(), c.box(1, 2, "JSONResponse(product)", BAD), t.html(), t.box(2, 1, '"cost":2100', BAD)]
o.append(sides(96, 200 + c.h + t.h + 76, 1728, [("반환 타입은 그대로인데 검사를 건너뛰었어요", "완성된 응답을 반환하면 FastAPI는 고치지 않고 보내요. /docs에는 여전히 Product라고 나와서 문서로는 알 수 없어요.", BAD, 3),
                                                ("헤더를 추가하거나 상태 코드를 바꾸려면", "Response를 매개변수로 받아 response.headers에 적고, 데이터는 평소처럼 반환해요.", NEXT, 4)], 40, 34))
d.save("cost_leak", o, "마지막 줄만 JSONResponse로 바꿨더니 고객이 받는 응답에 원가 2,100원이 나와요. JSONResponse는 완성된 응답이라, FastAPI가 모델에 맞추는 단계를 거치지 않고 그대로 보내요. 헤더를 추가하거나 조금 더 빠르게 하려고 이렇게 고치는 경우가 있어요. 헤더가 필요하면 18강에서 한 것처럼 Response를 매개변수로 받아서 헤더만 적고, 데이터는 평소처럼 반환해요. JSONResponse를 꼭 써야 하면 Product.model_validate로 모델을 만든 다음, model_dump의 mode를 json으로 적어 꺼낸 값을 넣어요. 고객이 받는 응답에 원가가 없는지 확인하는 테스트도 만들어 둬요.")

o = d.page("respmodel", E5, "반환 타입과 response_model= 가운데 고르기")
c1 = Code(96, 210, 844, '@router.get("/{product_id}")\ndef read_product(…) -> Product:\n    …\n    return product', "반환 타입", "py", 27)
c2 = Code(980, 210, 844, '@router.get("/{product_id}",\n            response_model=Product)\ndef read_product(…) -> dict:\n    …\n    return product', "response_model=", "py", 27, attrs=rise(1))
o += [c1.html(), c1.box(1, 1, "-> Product", ITEM), c2.html(), c2.box(1, 1, "response_model=Product", WRAP), c2.box(2, 2, "-> dict", WRAP)]
o.append(sides(96, 560, 1728, [("먼저 반환 타입을 써요", "코드가 짧고, 응답과 문서에 똑같이 적용돼요. 지금까지 모두 이 방식을 썼어요.", ITEM, 1), ("실제로 반환하는 타입이 다르면 response_model을 써요", "딕셔너리나 14강의 SQLAlchemy 객체를 반환해서 타입 검사 도구가 오류로 표시하면, 응답 모델을 따로 적어요.", WRAP, 2)], 44, 34))
o.append(caption(880, "둘 다 적으면 응답은 response_model을 따라요.", 3))
d.save("respmodel", o, "응답 모델을 적는 방법은 두 가지예요. 반환 타입에 적으면 짧고 문서에도 나와요. 지금 함수는 딕셔너리를 반환하면서 반환 타입에는 Product라고 적었어요. FastAPI에서는 문제가 없지만 mypy 같은 타입 검사 도구는 딕셔너리와 Product가 다르다고 알려 줘요. 이런 도구를 쓰는 회사에서는 데코레이터에 response_model을 적고, 반환 타입에는 실제로 반환하는 타입을 적어요. 두 곳에 다 적으면 response_model이 우선이에요. 다른 사람의 코드에 response_model이 있으면, 실제로 나가는 응답의 모양은 그 모델을 보고 확인해요.")

o = d.page("nulls", E5, "null인 필드를 빼고 보내는 옵션")
c = Code(96, 200, 1728, '@router.get("/{product_id}", response_model_exclude_none=True)', "products.py", "py", 28)
t = Term(96, 200 + c.h + 26, 1728, [("cmd", "curl localhost:8000/products/1"), ("out", body("no_null_1")), ("cmd", "curl localhost:8000/products/2"), ("out", body("no_null_2"))], 28, "터미널 · 안내 문구가 없는 상품과 있는 상품", sid="nulls")
o += [c.html(), c.box(1, 0, "response_model_exclude_none=True", NUMC), t.html(), t.box(2, 3, '"memo":"1월 8일 입고"', NUMC)]
o.append(sides(96, 200 + c.h + t.h + 76, 1728, [("쓸 때", "필드가 수십 개이고 대부분 null이라 응답이 클 때 써요.", NEXT, 3), ("쓰지 않을 때", "상품마다 memo가 있는지 화면에서 먼저 확인해야 해요. 필드가 몇 개뿐이면 null을 그대로 보내는 편이 단순해요.", BAD, 4)], 40, 34))
o.append(why("필드가 없으면 값이 비어 있는지, 서버가 보내지 않은 것인지 구분하기 어려워요", 4))
d.save("nulls", o, "28강에서 본 exclude_none을 응답에도 쓸 수 있어요. 데코레이터에 response_model_exclude_none을 적으면 값이 null인 필드를 빼고 보내요. 스프링노트에는 안내 문구가 없어서 memo가 빠졌고, 볼펜 응답에는 memo가 그대로 있어요. 응답은 작아지지만 같은 주소인데도 상품마다 필드가 달라져요. 자바스크립트에서는 빠진 product.memo가 null 대신 undefined가 되니 조건문을 확인해야 해요. 쇼핑몰 API는 필드가 많지 않아서 null을 그대로 보내요.")

# =====================================================================================================================
E6 = "6. 쓰고 있는 응답 바꾸기"
o = d.page("breaks", E6, "리스트를 객체로 바꾸면 상품 화면이 멈춰요")
t = Term(96, 200, 1728, [("cmd", "node -e 'fetch(\"http://localhost:8000/products\").then((res) => res.json()).then((products) => …)'"), ("ok", body("front_ok")), ("", ""), ("dim", "GET /products를 {\"items\": […]}로 바꾼 뒤"), ("cmd", "node -e 'fetch(\"http://localhost:8000/products\").then((res) => res.json()).then((products) => …)'"), ("err", body("front_broken"))], 27, "터미널 · React 상품 화면에서 쓰는 코드와 같은 순서", sid="breaks")
o += [t.html(), t.box(1, t.find("filter is not"), "products.filter is not a function", BAD)]
o.append(sides(96, 200 + t.h + 50, 1728, [("상품 목록은 주문 목록처럼 바로 바꿀 수 없어요", "주문 목록을 쓰는 화면은 우리가 함께 고친 orders.html뿐이에요. 상품 목록은 React 화면과 고객 휴대폰의 예전 앱도 써요.", INK, 2),
                                          ("서버와 앱은 동시에 바뀌지 않아요", "앱을 업데이트하지 않은 고객은 며칠, 몇 달 동안 예전 앱을 계속 써요.", BAD, 3)], 44, 34))
d.save("breaks", o, "규칙을 맞추려고 상품 목록도 객체로 바꿨더니 화면 코드에서 바로 오류가 났어요. 화면 코드는 받은 값을 리스트로 보고 filter를 호출하는데, 객체에는 filter가 없어요. 주문 목록은 우리가 만든 화면 하나에서만 써서 서버와 함께 고칠 수 있었어요. 상품 목록은 9강의 React 화면과 고객 휴대폰에 설치된 앱에서도 써요. 앱은 고객이 업데이트해야 바뀌니, 서버만 먼저 바꾸면 예전 앱이 모두 멈춰요. 명령에서 점으로 줄인 부분은 품절이 아닌 상품을 세는 코드예요.", part=("p6", "쓰고 있는 응답 바꾸기"))

o = d.page("add", E6, "바로 바꿔도 되는 것과 안 되는 것")
o += [T(96, 206, "그대로 배포해요", 40, NEXT), T(980, 206, "예전 화면이 멈춰요", 40, BAD, attrs=rise(1))]
for k, (a_, b_) in enumerate((("응답에 새 필드 추가하기", "필드 이름 바꾸기"), ("새 주소 만들기", "필드 지우기"), ("요청에 기본값이 있는 필드 추가하기", "리스트를 객체로 바꾸기"), ("", "숫자를 문자열로 바꾸기"), ("", "요청에 꼭 필요한 필드 추가하기"))):
    y = 290 + k * 92
    if a_:
        o += [T(96, y, a_, 34, INK), line(96, y + 62, 800)]
    o += [T(980, y, b_, 34, INK, attrs=rise(1)), f'<div{rise(1)} style="position:absolute;left:980px;top:{y + 62}px;width:844px;height:2px;background:{LINE}"></div>']
o.append(caption(790, "받는 쪽이 모르는 필드를 무시해야 새 필드를 추가해도 문제가 없어요. 자바스크립트 화면은 보통 무시해요.", 2))
o.append(T(96, 850, "31강에서 다른 회사가 보내는 요청에 새 필드가 추가되는 경우를 다뤄요.", 30, SUB, attrs=rise(2), weight=400))
d.save("add", o, "이미 쓰고 있는 API를 바꿀 때 확인하는 표예요. 왼쪽처럼 바꾸면 예전 화면이 그대로 동작해요. 새 필드를 추가해도 예전 화면은 그 필드를 읽지 않아서 문제가 없어요. 오른쪽처럼 바꾸면 예전 화면이 멈추거나 요청이 422로 거절돼요. 이런 변경을 호환되지 않는 변경, 영어로 breaking change라고 불러요. 꼭 필요하면 다음 쪽처럼 단계를 나눠서 진행해요.")

o = d.page("v2", E6, "새 주소를 만들고 예전 주소는 남겨 둬요")
c = Code(96, 200, 1728, S("project/products.py", 'router_v2 = APIRouter', 1) + "\n\n" + S("project/products.py", '@router.get("", deprecated=True', 2), "products.py", "py", 26, FOLDER)
o += [c.html(), c.box(1, 0, "/v2/products", NEXT), c.box(2, 2, "deprecated=True", NUMC)]
y = 200 + c.h + 50
ST = [("1", "새 주소 추가", "/v2/products를 배포해요"), ("2", "화면 옮기기", "React 화면과 앱을 새 주소로 고쳐요"), ("3", "기다리기", "기록에서 예전 주소의 요청 수를 봐요"), ("4", "예전 주소 삭제", "요청이 없으면 지워요")]
for k, (n, h, b_) in enumerate(ST):
    x = 96 + k * 440
    o += [badge(x, y, n, NEXT, 3 + k), T(x + 70, y + 4, h, 32, INK, attrs=rise(3 + k)), T(x, y + 76, b_, 28, SUB, 400, attrs=rise(3 + k), weight=400)]
o.append(sides(96, y + 220, 1728, [("deprecated=True는 문서에만 표시해요", "/docs에서 예전 주소에 줄이 그어져요. 주소는 계속 동작하니, 쓰고 있는 팀에는 언제 없앨지 따로 알려야 해요.", NUMC, 2)], 40, 34))
assert out_lines(HERE, "docs")[2] == "True"
d.save("v2", o, "모양을 바꿔야 할 때는 새 주소를 먼저 만들어요. 여기서는 v2를 붙인 주소에서 새 응답을 보내고, 예전 주소는 그대로 뒀어요. 그다음 화면과 앱을 하나씩 새 주소로 옮겨요. 서버 기록에서 예전 주소로 오는 요청이 줄어드는지 보고, 아무도 쓰지 않을 때 지워요. deprecated를 True로 적으면 문서에서 이 주소에 줄이 그어져서, 새로 개발하는 사람은 없어질 주소라는 것을 알 수 있어요. 문서에만 나오는 표시라서 이미 쓰고 있는 팀에는 언제 없앨지 직접 알려야 해요. 앱을 업데이트하지 않는 고객도 있어서 예전 주소를 몇 달씩 남겨 두기도 해요.")

o = d.page("tests", E6, "응답의 모양을 바꾸면 테스트 여섯 개가 실패해요")
FL = [l for l in out_lines(HERE, "test_changed") if l.startswith("FAILED") or " failed, " in l]
assert len(FL) == 7 and "6 failed, 66 passed" in FL[-1], FL
t = Term(96, 200, 1728, [("cmd", "uv run pytest"), ("dim", "…")] + [("err", l.strip("= ") if " failed, " in l else l) for l in FL], 24, "터미널 · 주문 목록만 객체로 바꾼 직후", sid="tests")
c = Code(96, 200 + t.h + 24, 1728, S("project/test_format.py", "@pytest.mark.parametrize", 6), "test_format.py", "py", 25, FOLDER, attrs=rise(2))
o += [t.html(), t.box(1, t.find("6 failed"), "6 failed", BAD), c.html(), c.box(3, 0, "(2, False)", NEXT)]
o.append(caption(200 + t.h + 24 + c.h + 16, "주문이 딱 두 건일 때 다음 페이지가 없는지 확인해요. 20건일 때의 문제를 두 건으로 줄인 테스트예요.", 3))
d.save("tests", o, "주문 목록의 모양을 바꾸고 테스트를 실행하면 여섯 개가 실패해요. 실패한 테스트는 아직 주문 목록을 리스트로 읽고 있어요. 실패한 이름을 보면 이 응답을 쓰는 테스트가 어디에 있는지 알 수 있어요. items를 꺼내도록 고친 다음, 이번에 겪은 문제도 테스트로 남겨요. 한 페이지가 두 건일 때 주문이 한 건, 두 건, 세 건인 경우를 확인해요. 딱 두 건이면 다음 페이지가 없어야 해요. 주문 20건을 만들지 않아도 같은 문제를 확인할 수 있어요.")

d.trouble([("products.filter is not a function", "응답을 리스트로 읽는 화면에 객체를 보냈어요", "items를 읽게 고치거나 예전 주소를 남겨요"), ("string indices must be integers", "테스트가 아직 응답을 리스트로 읽어요", '.json()["items"]로 고쳐요'),
           ("ResponseValidationError", "반환한 값이 반환 타입과 달라요", "딕셔너리에 items와 nextBefore가 있는지 봐요"), ("같은 주문이 두 번 나와요", "OFFSET을 쓰는데 새 주문이 들어왔어요", "커서로 바꾸거나 화면에서 같은 id를 빼요"),
           ("다음 페이지에서 한 건이 빠져요", "nextBefore에 보내지 않은 행의 번호를 넣었어요", "보낸 주문의 마지막 번호를 넣어요"), ("응답에 원가가 보여요", "JSONResponse를 직접 반환했어요", "데이터를 그대로 반환해요"), ("실패했는데 res.ok가 true예요", "감싸면서 상태 코드를 200으로 보냈어요", "response.status_code를 맞춰요")],
          "막힐 때 보는 표예요. filter is not a function은 브라우저의 개발자 도구에 나오고, ResponseValidationError는 서버를 켠 터미널에 나와요. 뒤의 네 줄은 오류 메시지가 없는 문제라서 증상을 보고 찾아야 해요.")
d.recap([("더 보기, 스크롤 목록", "커서", "limit + 1, nextBefore", NEXT), ("번호로 이동하는 표", "페이지 번호", "OFFSET, total", NUMC), ("목록 모델을 다시 쓸 때", "Page[T]", "-> Page[OrderLine]", ITEM), ("모든 응답의 바깥을 맞출 때", "ApiResponse[T]", "상태 코드도 함께", WRAP), ("쓰고 있는 응답을 바꿀 때", "새 주소", "/v2, deprecated=True", BAD)],
        "30강에서는 오류 응답의 형식을 정해요. 수량을 잘못 적은 고객의 화면에 [object Object]가 나오는 문제를 고쳐요.",
        "오늘 배운 것을 언제 쓰는지 정리한 표예요. 이어 보는 목록은 커서, 번호로 이동하는 표는 페이지 번호를 써요. 목록 모델은 Page로 한 번만 만들고, 모두 감싸더라도 상태 코드는 상황에 맞게 보내요. 이미 쓰는 응답의 모양을 바꿀 때는 새 주소를 만들어요. 다음 강의에서는 실패했을 때의 응답을 정해요.")
d.cheatsheet("목록과 성공 응답 정하기", ("코드", ITEM, [("class Page[T](BaseModel)", "items의 타입을 나중에 정하는 모델"), ("-> Page[OrderLine]", "주문 목록을 담은 페이지"), ("limit + 1", "다음 페이지가 있는지 한 건 더 조회"), ("rows[:limit]", "더 조회한 행은 보내지 않기"), ("response_model=Product", "반환 타입과 응답 모델 나누기"), ("deprecated=True", "문서에 없앨 주소라고 표시하기")]),
             ("규칙", NEXT, [("목록", "처음부터 객체에 담아요"), ("빈 목록", "같은 모양으로 items만 비워요"), ("감싸기", "팀 규칙이 먼저, 없으면 목록만"), ("상태 코드", "감싸도 실패는 4나 5로 시작해요"), ("숨길 값", "응답 모델에 적지 않아요"), ("모양 바꾸기", "새 주소로 옮긴 뒤 예전 주소를 지워요")]),
             "한 장 요약이에요. 왼쪽은 오늘 쓴 코드, 오른쪽은 응답의 모양을 정할 때 지킬 규칙이에요. 새 주소를 만들기 전에 오른쪽 규칙을 먼저 확인해요.", kw=(370, 200))
d.finish(ORDER, [("list", BAD, "목록을 리스트로만 보낼 때", "twenty", "bare"), ("braces", ITEM, "목록에 다음 페이지 담기", "object", "screen"), ("arrow-left-right", NUMC, "페이지 번호와 커서 비교하기", "numbered", "choose"),
                 ("package", WRAP, "응답을 감싸는 세 가지 방법", "three", "pick"), ("shield", NEXT, "응답 모델로 보낼 값 정하기", "cost_safe", "nulls"), ("git-branch", INK, "쓰고 있는 응답 바꾸기", "breaks", "tests")],
         "오늘은 여섯 파트로 진행해요. 먼저 주문이 20건인 고객의 화면에서 문제를 확인하고, 목록 응답에 다음 페이지 정보를 넣어 고쳐요. 세 번째 파트에서는 커서와 페이지 번호를 비교해요. 네 번째 파트에서는 응답 전체를 감쌀지 정하고, 다섯 번째 파트에서는 고객에게 보이면 안 되는 값이 응답에 나가는 경우를 확인해요. 마지막에는 이미 쓰고 있는 응답의 모양을 예전 화면이 멈추지 않게 바꾸는 순서를 배워요.")
