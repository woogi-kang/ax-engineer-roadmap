"""Generates every slide of "상황에 맞는 상태 코드 고르기" (FastAPI 27강) and slides/deck.json.

Story: the order page of the shop says "주문을 고쳐 주세요" whether the pen is sold out, the count is 0 or the login is too old, because
all it sees is "not ok". Four different things answer 400. Part 2 sorts every number met up to 19강 with four questions (moved? done?
is it the customer's turn? will waiting help?) and picks five cards. Part 3 is success and moving: 201, 202, 204, and an order that
disappears behind a 302. Part 4 is the customer's side: 400, 422 and 409, then 401, 403 and 404, and a cancel endpoint. Part 5 is ours:
500 becomes 503 with Retry-After. Part 6 is the reader of the number: next_step in Python and the same page, now different per number.

Real output: tools/demo.py (tools/out/*.txt, and *.json for the page run in jsdom). Code is read from start/ and project/.
Lines cut from an output are drawn as one dim "…" row. The order page is redrawn from the texts the real page showed.

Stageshow principles used: one focal object a slide; labels sit on the line they explain; notes explain and the slide keeps one caption;
a comparison changes one thing (302 and 308, before and after).
Roles: 2xx green, 3xx purple, 4xx orange, 5xx red, our own code and the reader of the number blue.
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
d = Deck(sys.argv[1], "상황에 맞는 상태 코드 고르기", subject="FastAPI", n=27, created="2026-12-30T06:00:00Z")
C2, C3, C4, C5, ME = GR, PUR, OR, RED, BL
REAL = " 슬라이드에 나오는 출력은 파이썬 3.15.3과 FastAPI 0.168.3으로 실제로 보낸 결과예요."


def hue(n):
    return {"2": C2, "3": C3, "4": C4, "5": C5}[str(n)[0]]


ORDER = ["cover", "toc", "same", "four", "readers", "known", "ask", "auto", "cards1", "first_run", "name", "done", "lost", "gone", "why302", "keep", "moves",
         "three", "edit", "tests", "again", "who", "cancel", "six", "docs", "down", "handler", "five", "next", "page", "after", "cards2", "all", "promise", "traps",
         "trouble", "recap", "cheatsheet"]


def PG(sid):
    return ORDER.index(sid) + 1


def src(path, a=None, b=None):
    with open(os.path.join(HERE, "..", path), encoding="utf-8") as f:
        ls = f.read().rstrip("\n").split("\n")
    return "\n".join(ls[(a or 1) - 1:b])


def lines(path, start, n):
    """n lines from the one that holds start."""
    ls = src(path).split("\n")
    i = next(k for k, l in enumerate(ls) if start in l)
    return "\n".join(ls[i:i + n])


def P(name, *spec):
    return pick(HERE, name, *spec)


def shop(name):
    with open(os.path.join(HERE, "out", name + ".json"), encoding="utf-8") as f:
        return {r["step"]: r for r in json.load(f)}


def num(x, y, n, size=44, attrs="", w=None, fill=True):
    """A status code in its color: a filled badge."""
    w = w or round(size * 2.3)
    return plate(x, y, w, round(size * 1.55), hue(n) if fill else "#FFFFFF", None if fill else hue(n), 12, attrs, cell(str(n), size, "#FFFFFF" if fill else hue(n), True))


def screen(x, y, w, product, qty, says, color, attrs="", h=330):
    """shop.html redrawn: the two fields, the button and the line that tells the customer what to do."""
    f = f"box-sizing:border-box;height:56px;border:2px solid #B9BCC4;border-radius:8px;padding:0 16px;font-size:26px;line-height:52px;color:{INK};white-space:nowrap;background:#FFFFFF"
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 0 0 2px {LINE},0 10px 30px rgba(29,35,48,.10)">'
            f'<div style="height:44px;background:#E3E5EA;display:flex;align-items:center;gap:9px;padding:0 18px">'
            + "".join(f'<div style="width:13px;height:13px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:12px;font-size:20px;color:{SUB};white-space:nowrap", "localhost:8000/shop") + '</div>'
            f'<div style="padding:26px 28px;display:flex;flex-direction:column;gap:24px">'
            + (f'<div style="display:flex;gap:12px">' + p(f + ";flex:1", e(product)) + p(f + ";width:84px", e(qty)) + p(f + ";background:#EFEFEF", "주문하기") + '</div>' if product else
               f'<div style="display:flex;gap:12px">' + p(f + ";flex:1", "haneul") + p(f + f";flex:1;color:{GRAY}", "비밀번호") + p(f + ";background:#EFEFEF", "로그인") + '</div>')
            + f'<div style="background:#F3F3F0;border-left:8px solid {color};padding:20px 22px">' + p(f"font-size:30px;font-weight:700;line-height:1.4;color:{color};word-break:keep-all", e(says)) + '</div></div></div>')


def situation(k, x, y, w, text, n, reason, order, h=104):
    """A card row: number, situation, then (on click) the code and why."""
    return (f'<div style="position:absolute;left:{x}px;top:{y + h - 2}px;width:{w}px;height:2px;background:{LINE}"></div>'
            + T(x, y + 26, str(k), 34, GRAY, mono=True) + T(x + 64, y + 26, e(text), 34, INK)
            + num(x + 760, y + 18, n, 40, rise(order)) + T(x + 890, y + 28, reason, 30, INK, attrs=rise(order), weight=400))


A0, B0 = shop("shop_start"), shop("shop_project")

# =====================================================================================================================
art = []
for k, (t_, n) in enumerate((("없는 99번 상품을 주문", 400), ("품절된 볼펜을 주문", 409), ("수량을 0으로 주문", 422), ("기한이 지난 토큰으로 주문", 401), ("데이터베이스가 꺼졌을 때 주문", 503))):
    y = 300 + k * 104
    art.append(T(1010, y, t_, 36, "#DDE2EC", attrs=rise(1) + DELAY(k * 70)))
    art.append(num(1650, y - 6, n, 42, rise(2) + DELAY(k * 70)))
d.cover(["상황에 맞는", "상태 코드 고르기"], ["19강까지 나온 상태 코드를 모아", "상황에 맞게 골라요"], art,
        "FastAPI 과목의 마지막 강의예요. 2강부터 19강까지 상태 코드가 조금씩 나왔는데, 오늘은 모두 모아 놓고 상황에 맞는 것을 골라 봐요. 오른쪽 다섯 가지는 모두 주문이 실패한 경우인데 상태 코드가 서로 달라요. 강의가 끝날 때 왜 다른지 한 문장씩 설명할 수 있으면 돼요. 19강 완성 코드에서 시작하고, 20강부터 26강까지는 듣지 않았어도 괜찮아요.")

# =====================================================================================================================
E1 = "1. 400 하나로는 부족한 이유"
o = d.page("same", E1, "실패한 이유가 달라도 화면에는 같은 안내가 나와요")
for k, (step, product, q, why_, col) in enumerate((("sold_out", "필통 5500원", "1", "고르는 사이 필통이 품절됐어요", C4), ("qty", "스프링노트 4500원", "0", "수량에 0을 적었어요", C4), ("old_token", "스프링노트 4500원", "1", "로그인한 지 30분이 지났어요", C4))):
    x = 96 + k * 588
    says = A0[step]["says"][0]
    o.append(screen(x, 300, 552, product, q, says, RED, h=270))
    o.append(T(x, 226, why_, 32, INK))
    o.append(T(x, 620, "필요한 안내", 26, SUB, attrs=rise(1) + DELAY(k * 80)))
    o.append(T(x, 660, ["상품 목록을 새로 받았어요. 다른 상품을 골라 주세요", "수량을 1에서 10 사이로 적어 주세요", "다시 로그인해 주세요"][k], 32, GR, 540, attrs=rise(1) + DELAY(k * 80)))
o.append(caption(820, "첫 고객은 주문을 고쳐도 필통을 살 수 없고, 셋째 고객은 주문에서 고칠 것이 없어요.", 2))
d.save("same", o, "쇼핑몰 API에 연결한 주문 화면이고, 오늘 받는 시작 파일에 들어 있어요. 세 고객이 주문에 실패했는데 화면에는 모두 주문을 고쳐 주세요라고 나와요. 첫 고객은 상품을 고르는 사이에 필통이 품절됐고, 둘째 고객은 수량에 0을 적었어요. 셋째 고객은 로그인한 지 30분이 지나 토큰 기한이 끝났어요. 첫 고객은 상품 목록을 다시 받아야 하고, 둘째는 수량을 고쳐야 하고, 셋째는 다시 로그인해야 해요. 시작 파일의 화면은 응답이 실패했는지만 확인하고 상태 코드는 보지 않아서 이 셋을 구분하지 못해요. 화면은 실제로 나온 문구를 옮겨 다시 그렸어요." + REAL, part=("p1", "400 하나로는 부족한 이유"))

o = d.page("four", E1, "실습 앱은 네 가지 상황에 모두 400을 보내요")
for k, (nm, h, key) in enumerate((("none_400", "없는 상품을 주문했을 때", "productId"), ("sold_400", "품절된 상품을 주문했을 때", "productId"), ("name_400", "이미 있는 이름으로 가입했을 때", "users"), ("product_400", "주문이 있는 상품을 삭제했을 때", "DELETE"))):
    x, y = 96 + (k % 2) * 884, 250 + (k // 2) * 330
    t = Term(x, y, 844, P(nm, ("err", "HTTP/1.1"), ("dim", "…"), ("out", "detail")), 25, "응답", sid="four")
    o += [T(x, y - 52, h, 32, INK), t.html(), t.box(1, 0, "400", C4)]
o.append(caption(886, "사람은 detail을 읽고 구분하지만, 프로그램이 확인하는 상태 코드는 모두 같아요.", 2))
d.save("four", o, "서버의 응답을 모았어요. 없는 상품을 주문할 때, 품절된 상품을 주문할 때, 이미 있는 이름으로 가입할 때, 주문이 있는 상품을 삭제할 때인데 상태 코드가 모두 400이에요. detail에 적은 한국어는 서로 달라서 사람은 읽고 구분해요. 화면 코드에서 detail의 문구를 비교하면 될 것 같지만, 누군가 품절이에요를 다 팔렸어요로 바꾸면 품절 처리가 동작하지 않아요. 그래서 문구는 사람에게 보여 주고, 프로그램은 상태 코드를 보고 판단하게 해요. 6강에서 400으로 정한 것이 틀렸던 것은 아니에요. 그때는 화면에 안내 문구를 보여 주기만 했어요.")

o = d.page("readers", E1, "상태 코드를 읽고 다르게 동작하는 프로그램")
READ = [("화면", "shop.html", "무엇을 보여 줄지 정해요", "로그인 화면을 보여 줄지, 상품 목록을 다시 받을지"), ("재시도 프로그램", "10강 send_order.py", "다시 보낼지 멈출지 정해요", "기다렸다 다시 보낼지, 그만둘지"),
        ("클라우드와 nginx", "19강 /health", "이 서버로 요청을 보낼지 정해요", "이 서버로 보낼지, 다른 서버로 보낼지")]
o.append(plate(96, 360, 330, 300, "#FFFFFF", ME, 18, "", cell("쇼핑몰 API", 40, ME) + '<div style="height:14px"></div>' + cell("상태 코드 하나", 30, SUB), 4))
for k, (h, who_, does, ask_) in enumerate(READ):
    y = 214 + k * 226
    o.append(arrow(440, 510, 566, y + 84, SUB, 1 + k, 5, 20))
    o.append(T(600, y, h, 42, ME, attrs=rise(1 + k)))
    o.append(T(600 + sw(h, 42, True) + 26, y + 14, who_, 26, SUB, attrs=rise(1 + k), weight=400))
    o.append(T(600, y + 66, does, 34, INK, attrs=rise(1 + k)))
    o.append(T(600, y + 118, ask_, 30, SUB, attrs=rise(1 + k), weight=400))
o.append(caption(890, "셋 다 한국어 안내는 읽지 않아요. 상태 코드를 잘못 고르면 셋 다 잘못 동작해요.", 4))
d.save("readers", o, "사람은 detail을 읽으면 되지만, 상태 코드를 읽는 프로그램은 적어도 세 가지예요. 화면은 상태 코드를 보고 무엇을 보여 줄지 정해요. 10강에서 만든 재시도 프로그램은 다시 보낼지 멈출지 정하고, 클라우드와 nginx는 이 서버로 요청을 더 보낼지 정해요. 서버 문제인데 400을 보내면, 다시 보내면 성공했을 주문을 재시도 프로그램이 포기해요. 반대로 요청이 틀렸는데 500을 보내면 틀린 주문을 네 번까지 되풀이해서 보내요.")

o = d.page("known", E1, "19강까지 나온 코드와 오늘 처음 쓰는 코드 세 개")
KN = [(C2, "성공", [(200, "2강"), (201, "2강"), (204, "2강"), (202, "18강")]), (C3, "주소 이동", [(307, "4강"), (302, "오늘"), (308, "오늘")]),
      (C4, "보낸 쪽 문제", [(400, "2강"), (404, "2강"), (405, "2강"), (415, "2강"), (422, "4강"), (429, "10강"), (401, "13강"), (403, "13강"), (409, "오늘")]), (C5, "서버 문제", [(500, "2강"), (503, "10강"), (502, "Docker"), (504, "Docker")])]
y = 214
for k, (col, h, ns) in enumerate(KN):
    o.append(T(96, y + 24, h, 38, col))
    for j, (n, where) in enumerate(ns):
        x = 340 + j * 164
        new = where == "오늘"
        o.append(plate(x, y, 144, 76, col if new else "#FFFFFF", col, 12, rise(1) if new else "", cell(str(n), 42, "#FFFFFF" if new else col, True), 3))
        o.append(T(x, y + 84, where, 26, col if new else SUB, 144, "center", 700 if new else 400, attrs=rise(1) if new else ""))
    y += 166
o.append(caption(890, "모두 외울 필요는 없어요. 다음 쪽의 질문 네 개로 확인하면 한두 개로 좁혀져요.", 2))
d.save("known", o, "지금까지 나온 상태 코드를 앞자리로 모았어요. 아래 글씨는 처음 나온 강의예요. 502와 504는 Docker와 데이터베이스 과목의 nginx 강의에서 봤어요. 색을 칠한 세 개를 오늘 처음 써요. 302와 308은 주소를 옮길 때, 409는 요청이 지금 상태와 맞지 않을 때 써요. 이 표를 통째로 외우지 않아도 돼요. 모르는 상태 코드를 만나면 2강에서 배운 대로 앞자리부터 읽어요. 오늘은 반대로, 상황을 보고 상태 코드를 고르는 연습을 해요.")

# =====================================================================================================================
E2 = "2. 질문 네 개로 고르기"
o = d.page("ask", E2, "질문 네 개를 차례로 확인해요")
QS = [("주소를 옮겼나요?", [(308, "완전히"), (307, "잠깐")], C3, 1), ("요청한 일을 처리했나요?", [(201, "새로 만듦"), (202, "접수만 함"), (204, "본문 없음"), (200, "그 밖")], C2, 1),
      ("보낸 쪽이 할 일이 있나요?", [(401, "로그인"), (403, "권한 없음"), (404, "대상 없음"), (422, "형식·범위"), (400, "값"), (409, "지금 상태와 충돌"), (429, "요청이 너무 많음")], C4, 2), ("기다리면 해결되나요?", [(503, "잠깐 처리 못 함"), (502, "nginx 연결 실패"), (504, "응답이 늦음")], C5, 1)]
y = 204
for k, (q, ans, col, rows_) in enumerate(QS):
    h = 118 if rows_ == 1 else 208
    o.append(plate(96, y, 500, h, "#FFFFFF", ME, 14, rise(1 + k), cell(q, 34, ME), 4))
    o.append(arrow(604, y + h / 2, 706, y + h / 2, col, 1 + k, 5, 18))
    o.append(T(630, y + h / 2 - 48, "네", 26, col, attrs=fade(1 + k)))
    x, yy = 730, y + (h - rows_ * 82 - (rows_ - 1) * 14) / 2
    for j, (n, t_) in enumerate(ans):
        wd = 118 + 14 + sw(t_, 28) + 30
        if x + wd - 30 > 1836:
            x, yy = 730, yy + 96
        o.append(num(x, yy + 8, n, 42, rise(1 + k), 112))
        o.append(T(x + 126, yy + 20, t_, 28, INK, attrs=rise(1 + k), weight=400))
        x += wd
    if k < 3:
        o.append(arrow(346, y + h + 3, 346, y + h + 47, SUB, 1 + k, 5, 16))
        o.append(T(366, y + h + 6, "아니요", 24, SUB, attrs=fade(1 + k)))
    y += h + 50
o.append(arrow(346, y - 47, 346, y - 3, SUB, 5, 5, 16))
o.append(T(366, y - 44, "아니요", 24, SUB, attrs=fade(5)))
o.append(num(270, y + 2, 500, 42, rise(5), 152))
o.append(T(450, y + 14, "코드를 고쳐야 해결돼요. 처리하지 못한 오류가 나면 FastAPI가 보내요.", 28, INK, attrs=rise(5), weight=400))
d.save("ask", o, "오늘 계속 다시 볼 그림이에요. 위에서부터 차례로 확인하다가 “네”라고 답하는 질문에서 멈춰요. 첫째, 주소를 옮겼으면 3으로 시작하는 코드예요. 둘째, 요청한 일을 처리했으면 2로 시작하고, 새로 만들었는지 접수만 했는지로 나눠요. 셋째, 보낸 쪽이 할 일이 있는지 확인해요. 다시 로그인하거나, 요청을 고치거나, 상품 목록을 새로 받아야 하면 4로 시작해요. 404의 대상 없음은 주소가 가리키는 데이터가 없다는 뜻이에요. 넷째, 기다리면 해결되면 503이고, FastAPI 앞에 둔 nginx가 보냈다면 502나 504예요. 네 질문이 모두 아니라면 우리 코드가 틀린 거라 500이에요. 500은 우리가 고르지 않아도 처리하지 못한 오류가 나면 FastAPI가 보내요.", part=("p2", "질문 네 개로 고르기"))

o = d.page("auto", E2, "FastAPI가 대신 보내는 상태 코드")
AUTO = [(404, "없는 주소", "GET /product"), (405, "지원하지 않는 메서드", "PATCH /products/1"), (422, "형식이나 범위가 틀린 값", '"qty": 0'), (401, "토큰이 없는 요청", "OAuth2PasswordBearer"), (307, "주소 끝의 /", "GET /products/"), (500, "처리하지 못한 오류", "raise ValueError")]
o.append(T(96, 208, "FastAPI가 보내요", 38, SUB))
for k, (n, t_, ex) in enumerate(AUTO):
    y = 280 + k * 96
    o += [num(96, y, n, 38, "", 108), T(232, y - 2, t_, 30, INK), T(232, y + 38, e(ex), 23, SUB, mono=True, weight=400)]
o.append(f'<div style="position:absolute;left:930px;top:210px;width:2px;height:640px;background:{LINE}"></div>')
o.append(T(990, 208, "우리가 골라요", 38, ME, attrs=rise(1)))
c = Code(990, 280, 834, 'raise HTTPException(status_code=409, detail="…")', "실패", "py", 26, attrs=rise(1))
c2 = Code(990, 280 + c.h + 28, 834, '@router.post("", status_code=201)', "성공", "py", 26, attrs=rise(1))
o += [c.html(), c.box(2, 0, "409", C4), c2.html(), c2.box(2, 0, "201", C2)]
o.append(T(990, 280 + c.h + 28 + c2.h + 34, "상품이 있는지, 품절인지, 누구 주문인지는<br>함수 안에서 조회해야 알 수 있어요.", 32, INK, 834, attrs=rise(2)))
o.append(caption(890, "FastAPI는 주소와 형식까지만 확인해요. 데이터베이스를 조회해야 아는 일은 우리가 상태 코드를 골라요.", 3))
d.save("auto", o, "모든 상태 코드를 우리가 고르지는 않아요. 왼쪽의 여섯 가지는 FastAPI가 알아서 보내요. 없는 주소, 지원하지 않는 메서드, 형식이 틀린 값, 토큰이 없는 요청, 주소 끝에 붙은 빗금, 우리 함수가 처리하지 못한 오류까지예요. 500을 빼면 모두 우리 함수가 실행되기 전에 나와요. 오른쪽은 우리가 골라요. 6강에서 배운 대로 실패는 raise HTTPException에, 성공은 데코레이터의 status_code에 적어요. FastAPI는 데이터베이스를 조회하지 않아서 상품이 있는지, 품절인지, 이 주문이 누구 것인지 몰라요.")

o = d.page("cards1", E2, "상태 코드를 가리고 다섯 장 먼저 골라 보기")
CARD1 = [("새 상품을 등록했어요", 201, "새로 만들었다고 알려요. 200도 성공이긴 해요"), ("수량에 0을 적었어요", 422, "범위가 틀려서 함수가 실행되기 전에 막혀요"), ("주소에 적힌 99번 상품이 없어요", 404, "주소가 가리키는 상품이 없어요"),
         ("토큰 기한이 지났어요", 401, "다시 로그인하면 해결돼요"), ("고객이 상품을 지우려 해요", 403, "누구인지 알지만 권한이 없어요")]
for k, (t_, n, why_) in enumerate(CARD1):
    o.append(situation(k + 1, 96, 214 + k * 128, 1728, t_, n, why_, 1 + k, 128))
o.append(caption(890, "답을 보기 전에 상태 코드와 이유 한 문장을 먼저 적어요. 이유가 떠오르지 않으면 7쪽 그림을 다시 봐요.", 0))
d.save("cards1", o, "앞에서 배운 것만으로 풀 수 있는 다섯 장이에요. 상황을 보고 상태 코드와 고른 이유를 한 문장으로 적은 다음, 하나씩 눌러 답을 확인해요. 새 상품을 등록하면 201이에요. 수량 0은 모델에 적은 범위를 벗어나서 422이고, 우리 함수는 실행되지 않아요. 주소에 적힌 99번 상품이 없으면 404예요. 토큰 기한이 지났으면 401이고, 다시 로그인하면 해결돼요. 고객이 상품을 지우려고 하면 403이에요. 누구인지는 알지만 권한이 없어요. 401과 403이 헷갈리면 다시 로그인해서 해결되는지 생각해 봐요.")
assert PG("ask") == 7

o = d.page("first_run", E2, "실제로 보내 보니 다섯 줄을 고쳐야 해요")
CS, CE = [[l for l in out_lines(HERE, n)[1:] if l] for n in ("cards_start", "cards_project")]
assert [l[5:] for l in CS] == [l[5:] for l in CE] and len(CS) == 13
diff = [i for i in range(13) if CS[i][:3] != CE[i][:3]]
assert len(diff) == 5, diff
t = Term(96, 200, 1010, [("cmd", "uv run cards.py")] + [("err" if i in diff else "out", l) for i, l in enumerate(CS)], 27, "터미널 · shop-codes", sid="first_run")
o.append(t.html())
SY_ = [(214, t.find("고르는 사이"), "품절이 400이에요", "없는 상품을 주문했을 때와 구분되지 않아요. 4파트에서 고쳐요."), (412, t.find("이미 완료된"), "405가 세 번이에요", "주문 하나를 조회하거나 취소하는 기능이 아직 없어요. 4파트에서 만들어요."), (640, t.find("/order를"), "예전 주소가 404예요", "예전 앱이 보낸 주문을 받지 못해요. 3파트에서 새 주소로 연결해요.")]
for k, (y, i, h, b_) in enumerate(SY_):
    s_, _ = side(1160, y, 664, h, b_, C4, 1 + k, 32)
    o.append(s_)
    o.append(t.box(1 + k, i, CS[i - 1][:3], C4))
o.append(caption(880, "cards.py는 테이블을 처음 상태로 되돌리고 상황 열세 가지를 한 번씩 보내요. 다 고친 뒤에 다시 실행해요.", 3))
d.save("first_run", o, "시작 파일에 있는 cards.py는 상황 열세 가지를 쇼핑몰 API에 실제로 보내고, 서버가 보낸 상태 코드를 출력해요. 빨간 다섯 줄을 오늘 고쳐요. 품절은 400이라 없는 상품과 구분되지 않아요. 405가 세 줄 나온 것은 주문을 취소하거나 하나만 조회하는 기능이 아직 없어서예요. 주소는 있는데 그 메서드를 지원하지 않는다는 뜻이에요. 마지막 줄은 예전 주소로 보낸 주문에 404가 온 거예요. 데이터베이스가 꺼졌을 때는 5파트에서 직접 꺼 보면서 확인해요. cards.py는 데이터베이스 codes_demo를 매번 처음 상태로 되돌리기 때문에, 다른 데이터베이스에 연결되어 있으면 실행하지 않고 멈추게 했어요.")

o = d.page("name", E2, "숫자 대신 이름으로 적어도 돼요")
c = Code(96, 204, 1728, 'from fastapi import HTTPException, status\n\nraise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="볼펜 상품은 품절이에요")', "이름으로 적기", "py", 29)
o += [c.html(), c.box(1, 2, "status.HTTP_409_CONFLICT", C4)]
y = 204 + c.h + 30
t = Term(96, y, 1728, [("cmd", 'uv run python -c "from fastapi import status; print(status.HTTP_409_CONFLICT)"'), ("ok", out_lines(HERE, "name")[1]), ("", ""), ("cmd", 'uv run python -c "from fastapi import status; print(status.HTTP_422_UNPROCESSABLE_ENTITY)"')] + [("out", out_lines(HERE, "old_name")[1])] + [("warn", l) for l in out_lines(HERE, "old_name")[2:]], 24, "터미널 · shop-codes", sid="name")
o += [t.html(), t.box(2, t.find("is deprecated"), "is deprecated", RED)]
o.append(caption(886, "이름에 들어 있는 값이 숫자 409라서 서버는 똑같이 동작해요. 이 강의의 코드는 앞 강의처럼 숫자로 적어요.", 3))
o.append(why("409를 처음 보는 동료도 CONFLICT라는 이름을 보면 뜻을 짐작할 수 있어요", 3))
d.save("name", o, "상태 코드를 이름으로 적는 방법이에요. fastapi의 status에는 상태 코드마다 이름이 있고, HTTP_409_CONFLICT의 값은 숫자 409예요. 편집기에서 status 다음에 점을 입력하면 목록이 나와서 고르기 쉬워요. 422는 이름이 바뀌었으니 주의해요. 예전 자료에 나오는 UNPROCESSABLE_ENTITY도 아직 동작하지만 쓰지 말라는 경고가 나와요. 새 이름은 UNPROCESSABLE_CONTENT예요. 숫자와 이름 가운데 무엇을 쓸지는 팀에서 하나로 정해요.")

# =====================================================================================================================
E3 = "3. 성공 응답과 주소 옮기기"
o = d.page("done", E3, "성공 코드는 응답에 담는 내용으로 구분해요")
SUC = [(200, "처리했고, 결과를 보내요", "GET /orders/3", "주문 한 건"), (201, "새로 만들었어요", "POST /orders", "새로 생긴 주문과 번호"), (202, "접수만 하고 큐에 넣었어요", "POST /reports", "작업 번호와 지금 상태"), (204, "처리했고, 보낼 내용이 없어요", "DELETE /orders/3", "없음")]
for k, (n, h, req, body) in enumerate(SUC):
    y = 214 + k * 150
    o += [num(96, y, n, 50, rise(1 + k), 140), T(280, y - 4, h, 38, INK, attrs=rise(1 + k)), T(280, y + 52, e(req), 28, SUB, mono=True, attrs=rise(1 + k), weight=400), T(900, y + 14, "본문: " + body, 32, C2, attrs=rise(1 + k))]
    o.append(f'<div style="position:absolute;left:96px;top:{y + 118}px;width:1728px;height:2px;background:{LINE}"></div>')
rows = P("report_202", ("ok", "HTTP/1.1"), ("out", "location"))
o.append(T(96, 828, "202 응답에는 진행 상태를 확인할 주소가 " + code_("location: /jobs/…", C2) + "로 함께 와요.", 32, INK, attrs=rise(5)))
o.append(caption(890, "201과 202가 헷갈리면, 응답을 받은 지금 새 데이터가 이미 있는지 생각해요.", 5))
assert any(l.startswith("location: /jobs/") for l in out_lines(HERE, "report_202"))
d.save("done", o, "성공했을 때 200만 보내도 되지만, 나눠 보내면 받는 쪽이 다음에 할 일을 알 수 있어요. 200은 결과를 본문에 담아 보내요. 201은 새로 만들었다는 뜻이라 새 주문의 번호가 본문에 있어요. 202는 18강의 보고서처럼 접수해서 큐에 넣었고 아직 처리하지 않았다는 뜻이에요. 그래서 끝났는지 확인할 주소를 location 헤더로 함께 보내요. 204는 처리했지만 보낼 내용이 없다는 뜻이라 본문이 비어 있어요. 응답을 받았을 때 주문은 이미 저장돼 있으니 201이고, 보고서는 아직 없으니 202예요. 주문 하나를 조회하고 취소하는 기능은 4파트에서 만드니 지금은 상태 코드만 봐요.", part=("p3", "성공 응답과 주소 옮기기"))

o = d.page("lost", E3, "204로 정하면 함수가 반환한 값이 빠져요")
c = Code(96, 204, 1000, '@router.delete("/{order_id}", status_code=204)\ndef cancel_order(…):\n    …\n    return {"message": "취소했어요"}', "orders.py", "py", 29, "shop-codes")
t = Term(96, 204 + c.h + 30, 1000, [("cmd", 'curl -i -X DELETE localhost:8000/orders/3 -H "Authorization: Bearer $TOKEN"')] + P("lost_204", ("ok", "HTTP/1.1"), ("dim", "…"), ("out", "x-request-id"), ("out", "vary"), ""), 24, "터미널 · 본문이 없어요", sid="lost")
o += [c.html(), c.box(1, 0, "204", C2), c.under(1, 3, '{"message": "취소했어요"}', RED), t.html(), t.box(2, t.find("204"), "204 No Content", C2)]
o.append(sides(1150, 250, 674, [("오류도 경고도 없어요", "204라서 FastAPI가 본문을 빼고 보내요.", RED, 2), ("안내를 보내려면 200", "데코레이터의 status_code를 지우면 message가 나가요.", C2, 3), ("화면 코드도 주의해요", "204 응답에 res.json()을 호출하면 읽을 본문이 없어서 오류가 나요.", C4, 4)], 46, 32))
o.append(why("본문이 없다고 미리 알려 주면 받는 쪽이 본문을 읽으려고 하지 않아요", 4))
d.save("lost", o, "204를 쓸 때 자주 하는 실수예요. 취소했어요라는 안내를 반환하도록 적었지만 응답에는 본문이 없어요. 204는 본문이 없다는 뜻이라 FastAPI가 반환한 값을 빼고 보내요. 오류도 경고도 나오지 않으니, 본문이 비어 있으면 데코레이터의 status_code부터 확인해요. 안내를 보내고 싶으면 200으로 둬요. 응답을 받는 화면에서도 204를 받고 res.json을 호출하면 읽을 본문이 없어서 오류가 나요. 7강에서 상품 삭제를 204로 정했으니 이미 겪었을 수도 있어요. 주문 취소는 4파트에서 만들기 때문에 지금 따라 하면 405가 와요.")

o = d.page("gone", E3, "302로 옮기면 200이 오지만 주문은 없어요")
c = Code(96, 200, 1728, src("project/main.py")[src("project/main.py").index('@app.post("/order"'):].split("\n\n")[0].replace("308", "302"), "main.py", "py", 28, "예전 앱은 아직 /order로 주문을 보내요")
o += [c.html(), c.box(1, 2, "302", C3)]
t = Term(96, 200 + c.h + 26, 1728, [("cmd", """curl -i -L localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'""")] + P("moved_302", ("hdr", "302 Found"), ("dim", "…"), ("hdr", "location"), ("dim", "…"), ("ok", "200 OK"), ("dim", "…"), ("out", '[{"id"')), 27, "터미널 · -L은 옮긴 주소로 이어서 요청하는 옵션이에요", sid="gone")
o += [t.html(), t.box(1, t.find("302 Found"), "302 Found", C3), t.box(2, t.find("200 OK"), "200 OK", C2), t.box(3, t.find('[{"id"'), "[", RED), t.tag(3, t.find("200 OK"), "새로 만들었으면 201이 와야 해요", RED)]
o.append(caption(906, "본문에 온 것은 지금까지의 주문 목록이에요. 상태 코드만 보면 주문에 성공한 것 같아요.", 3))
assert out_lines(HERE, "before_302")[1] == out_lines(HERE, "after_302")[1]
d.save("gone", o, "쇼핑몰의 예전 앱은 아직 슬래시 order로 주문을 보내는데, 지금 주소는 orders예요. 새 주소로 안내하려고 302를 붙였어요. RedirectResponse는 다른 주소로 다시 요청하라고 알리는 응답이고, fastapi.responses에서 가져와요. curl에 -L을 붙이면 서버가 알려 준 주소로 이어서 요청해요. 결과를 보면 처음에 302, 그다음에 200이 왔어요. 주문을 새로 만들었으면 201이 와야 하는데, 본문에는 새 주문 대신 주문 목록이 있어요. 목록을 다시 조회해도 주문이 늘지 않았어요. 오류가 하나도 나지 않았는데 주문이 저장되지 않은 거예요.")

o = d.page("why302", E3, "302를 받으면 POST가 GET으로 바뀌어요")
V2 = out_lines(HERE, "moved_302_v")
rows = [(k, v) for k, v in P("moved_302_v", ("hdr", "> POST /order"), ("dim", "…"), ("out", "< HTTP/1.1 302"), ("dim", "…"), ("warn", "Switch from POST to GET"), ("dim", "…"), ("hdr", "> GET /orders"), ("dim", "…"), ("out", "< HTTP/1.1 200"))]
t = Term(96, 200, 840, rows, 29, "curl -L -v로 본 요청과 응답", sid="why302")
o += [t.html(), t.box(1, t.find("Switch"), "Switch from POST to GET", C4), t.box(2, t.find("GET /orders"), "GET", RED)]
for k, (y, a_, b_, lab, col) in enumerate(((250, "POST /order", "302", "처음 보낸 요청", C3), (470, "GET /orders", "200", "302를 받고 보낸 요청", RED))):
    o.append(T(1000, y, lab, 28, SUB, attrs=rise(1 + k)))
    o.append(T(1000, y + 40, a_, 42, ME if k == 0 else RED, mono=True, attrs=rise(1 + k)))
    o.append(arrow(1372, y + 70, 1600, y + 70, col, 1 + k, 6, 22))
    o.append(num(1630, y + 38, b_, 42, rise(1 + k)))
    o.append(T(1000, y + 108, "본문 " + ('{"productId": 1}' if k == 0 else "없음"), 30, INK if k == 0 else RED, mono=True, attrs=rise(1 + k), weight=400))
o.append(T(96, 200 + t.h + 40, "예전 브라우저들이 이렇게 동작해서 HTTP 표준도 허용해요. 301도 같아요.<br>curl과 Node.js의 fetch로 보내 보니 둘 다 GET으로 바꿨어요.", 32, INK, 1728, attrs=rise(3)))
o.append(caption(890, "GET 요청을 옮길 때는 302를 써도 괜찮아요. 주문처럼 본문이 있는 요청에서 문제가 생겨요.", 3))
d.save("why302", o, "curl에 -v를 붙여 주고받은 내용을 자세히 봤어요. 처음에는 POST로 보냈는데, 302를 받은 다음 Switch from POST to GET이라는 줄이 나와요. curl이 메서드를 GET으로 바꾸고 본문도 버렸어요. 새 주소에는 GET orders로 도착했으니 서버는 주문 목록을 보냈어요. curl의 버그는 아니에요. HTTP 표준은 예전 브라우저들의 동작을 고려해서 301과 302를 받으면 POST를 GET으로 바꿔도 된다고 허용해요. Node.js의 fetch도 똑같이 바꿨어요. 파이썬의 httpx2는 따로 설정하지 않으면 새 주소로 요청하지 않아요. 중간의 다른 줄은 점으로 줄였어요.")

o = d.page("keep", E3, "308로 바꾸면 주문이 그대로 전달돼요")
c = Code(96, 200, 1728, src("project/main.py")[src("project/main.py").index('@app.post("/order"'):].split("\n\n")[0], "main.py", "py", 28, "숫자 하나만 달라요")
o += [c.html(), c.box(1, 2, "308", GR)]
t = Term(96, 200 + c.h + 26, 1728, [("cmd", """curl -i -L localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'""")] + P("moved_308", ("hdr", "308 Permanent"), ("dim", "…"), ("hdr", "location"), ("dim", "…"), ("ok", "201 Created"), ("dim", "…"), ("out", '{"id"')), 27, "터미널 · shop-codes", sid="keep")
o += [t.html(), t.box(1, t.find("308"), "308 Permanent Redirect", C3), t.box(2, t.find("201"), "201 Created", C2), t.tag(2, t.find('{"id"'), "새 주문이 생겼어요", C2)]
o.append(caption(906, "308은 메서드와 본문을 바꾸지 말고 새 주소로 보내라는 뜻이에요. 예전 앱을 고치지 않아도 주문이 들어와요.", 3))
d.save("keep", o, "302를 308로 바꿨어요. 이번에는 308 다음에 201이 왔고, 본문에 새 주문이 있어요. 308을 받으면 메서드와 본문을 그대로 새 주소로 보내요. Node.js의 fetch로 보내도 결과가 같았어요. include_in_schema=False를 적으면 API 문서에 예전 주소가 나오지 않아요. 새로 개발하는 사람은 orders만 알면 되니까요. 예전 앱을 모두 업데이트한 뒤에는 이 함수를 지워요. 308은 완전히 옮겼다는 뜻이라 브라우저가 저장해 둘 수 있어요. 되돌릴 가능성이 있으면 다음 쪽의 307을 써요.")

o = d.page("moves", E3, "주소를 옮기는 코드는 301, 302, 307, 308이에요")
o.append(T(620, 214, "POST가 GET으로 바뀔 수 있어요", 32, RED, 560, "center"))
o.append(T(1240, 214, "메서드와 본문을 유지해요", 32, GR, 560, "center"))
for r, (lab, sub, ns) in enumerate((("완전히 옮겼어요", "앞으로 새 주소로 요청하라는 뜻", (301, 308)), ("잠깐 옮겼어요", "앞으로도 이 주소로 요청하라는 뜻", (302, 307)))):
    y = 300 + r * 230
    o += [T(96, y + 44, lab, 40, INK), T(96, y + 104, sub, 28, SUB, weight=400)]
    for c_, n in enumerate(ns):
        good = c_ == 1
        o.append(plate(620 + c_ * 620, y, 560, 190, "#FFFFFF", GR if good else "#C9CCD3", 16, rise(1 + c_), cell(str(n), 76, GR if good else GRAY, True), 5 if good else 3))
o.append(T(96, 776, "API에서는 오른쪽 둘만 써요. FastAPI도 주소 끝에 붙은 " + code_("/") + "를 뺀 주소로 안내할 때 307을 보내요.", 34, INK, 1728, attrs=rise(3)))
o.append(T(96, 830, "303은 일부러 GET으로 바꾸게 하는 코드예요. 폼을 보낸 뒤 결과 화면으로 이동할 때 써요.", 30, SUB, 1728, attrs=rise(3), weight=400))
o.append(caption(900, "되돌릴 가능성이 있으면 307부터 써요. 308은 브라우저가 저장해 둘 수 있어서 되돌리기 어려워요.", 3))
d.save("moves", o, "주소를 옮기는 코드는 메서드를 유지하는지, 완전히 옮겼는지 두 가지로 구분해요. 오른쪽 열의 308과 307이 메서드를 유지하니 API에서는 이 둘만 써요. 4강과 11강에서 주소 끝에 빗금을 붙였을 때 FastAPI가 307을 보낸 것도 메서드를 유지하기 위해서예요. 303은 반대로 GET으로 바꾸라는 뜻이에요. 화면에서 폼을 보낸 다음 결과 화면으로 이동할 때 쓰고, Next.js 과목에서 나와요. 처음에는 307을 쓰다가 되돌릴 일이 없다고 확인한 뒤 308로 바꾸면 안전해요.")

# =====================================================================================================================
E4 = "4. 400번대 구분하기"
o = d.page("three", E4, "422, 400, 409는 무엇을 확인해야 아는지가 달라요")
TH = [(422, "요청만 봐도 알아요", '"qty": 0', "형식이나 범위가 틀렸어요", "값을 고쳐 보내기"), (400, "테이블을 조회해야 알아요", '"productId": 99', "그런 상품이 없어요", "다른 값으로 고쳐 보내기"), (409, "요청에는 틀린 값이 없어요", '"productId": 2', "지금 재고 상태와 맞지 않아요", "최신 목록을 다시 받기")]
for k, (n, h, ex, what, do) in enumerate(TH):
    x = 96 + k * 588
    o.append(num(x, 214, n, 72, rise(1 + k), 552))
    o.append(T(x, 356, h, 38, INK, attrs=rise(1 + k)))
    o.append(T(x, 430, e(ex), 40, ME, mono=True, attrs=rise(1 + k)))
    o.append(T(x, 500, what, 32, INK, attrs=rise(1 + k), weight=400))
    o.append(T(x, 596, "보낸 쪽이 할 일", 26, SUB, attrs=rise(1 + k)))
    o.append(T(x, 634, do, 36, GR, attrs=rise(1 + k)))
o.append(T(96, 752, "헷갈릴 때 확인할 것: 똑같은 주문을 어제 보냈다면 성공했을까요?", 40, ME, attrs=rise(4)))
o.append(T(96, 816, "성공했을 주문이면 409예요. 볼펜은 어제 살 수 있었고, 99번과 수량 0은 어제도 실패했을 거예요. 주소가 가리키는 데이터가 없으면 404예요.", 32, INK, 1728, attrs=rise(4), weight=400))
d.save("three", o, "오늘 가장 헷갈리는 세 가지예요. 422는 요청에 적힌 값만 봐도 틀린 것을 알 수 있어요. 수량이 0인지는 데이터베이스를 조회하지 않아도 알아요. 400은 테이블을 조회해서 99번 상품이 없다는 것을 확인한 다음에 보내요. 409는 요청에는 틀린 값이 없는데 지금 상태와 맞지 않을 때 써요. 2번 볼펜 주문은 형식도 맞고 상품도 있지만 지금 품절이에요. 헷갈리면 똑같은 주문을 어제 보냈다면 성공했을지 생각해 봐요. HTTP 표준에 품절은 409라고 적혀 있지는 않아요. 표준은 요청이 지금 상태와 맞지 않고 보낸 쪽이 해결할 수 있을 때 409를 쓰라고 하고, 이 앱에서는 품절이 여기에 해당한다고 정했어요.", part=("p4", "400번대 구분하기"))

o = d.page("edit", E4, "400을 409로 바꿀 세 곳")
y = 200
for k, (f, s_, n, why_) in enumerate((("orders.py", "is_sold", 2, "품절된 상품을 주문했어요"), ("auth.py", "이미 있는 이름", 1, "이미 있는 이름으로 가입했어요"), ("products.py", "status_code=409", 1, "주문이 있는 상품을 지우려 해요"))):
    if f == "orders.py":
        code = lines("project/orders.py", 'if product["soldOut"]', 2)
    elif f == "auth.py":
        code = lines("project/auth.py", "except UniqueViolation", 2)
    else:
        code = lines("project/products.py", "except psycopg.errors.ForeignKeyViolation", 4)
    code = "\n".join(l[4:] for l in code.split("\n"))
    c = Code(96, y, 1180, code, f, "py", 25, "shop-codes")
    i = c.find("409")
    o += [c.html(), c.box(1 + k, i, "409", C4)]
    s2, _ = side(1320, y + 60, 504, why_, "", C4, 1 + k, 32)
    o.append(s2)
    y += c.h + 22
o.append(T(1320, 700, "없는 99번 상품은<br>400으로 둬요. 어제도<br>실패했을 주문이에요.", 32, INK, 504, attrs=rise(4)))
d.save("edit", o, "세 파일에서 한 줄씩 고쳐요. orders.py에서는 품절된 상품을 주문했을 때, auth.py에서는 이미 있는 이름으로 가입했을 때, products.py에서는 주문이 있는 상품을 지우려고 할 때의 400을 409로 바꿔요. 셋 다 요청의 형식은 맞지만 지금 데이터와 맞지 않는 경우예요. products.py의 detail에는 품절로 바꿔 주세요처럼 해결 방법도 적혀 있어요. 없는 상품을 주문했을 때 보내는 400은 그대로 둬요. 언제 보내도 실패하는 주문이라 상태가 바뀌기를 기다릴 필요가 없어요.")

o = d.page("tests", E4, "상태 코드를 바꾸면 테스트 세 개가 실패해요")
FL = [l for l in out_lines(HERE, "test_409") if l.startswith("FAILED") or " failed, " in l]
assert len(FL) == 4, FL
t = Term(96, 200, 1728, [("cmd", "uv run pytest"), ("dim", "…")] + [("err", l) for l in FL], 27, "터미널 · 409로 바꾼 직후", sid="tests")
o += [t.html(), t.box(1, t.find("3 failed"), "3 failed, 45 passed", RED)]
code = lines("project/test_orders.py", "def test_sold_out_is_409", 5)
c = Code(96, 200 + t.h + 26, 1130, code, "test_orders.py", "py", 25, "이름과 숫자를 함께 고쳐요", attrs=rise(2))
o += [c.html(), c.box(3, 0, "409", GR), c.box(3, 2, "409", GR)]
ok = next(l for l in out_lines(HERE, "test_fixed") if " passed" in l).strip("= ")
o.append(sides(1270, 200 + t.h + 70, 554, [("테스트도 고칠 차례예요", "실패한 세 테스트는 아직 400이 오는지 확인하고 있어요.", RED, 2), ("셋을 고치면 " + ok.split(" in ")[0], "이름에 적힌 400도 409로 바꿔요.", GR, 3)], 40, 32))
o.append(why("화면도 이 상태 코드를 보고 동작해서, 테스트가 실패하면 화면에서도 고칠 곳을 찾아요", 3))
d.save("tests", o, "코드를 바꾸고 테스트를 실행하면 세 개가 실패해요. 코드를 잘못 고친 것은 아니고, 세 테스트가 아직 400이 오는지 확인하기 때문이에요. 12강에서 만들어 둔 테스트가 응답이 바뀐 곳을 모두 찾아 줬어요. 숫자를 409로 바꾸고, 이름에 들어 있는 400도 함께 바꿔요. 이름을 그대로 두면 나중에 테스트가 실패했을 때 헷갈려요. 다시 실행하면 48개가 모두 통과해요. 회사에서는 화면 개발자에게도 알려야 해요. 품절일 때 400이 오는 것을 기준으로 만든 화면이 있을 수 있어요. 출력이 길어서 실패한 테스트 이름만 남겼어요.")

o = d.page("again", E4, "409를 받고 그대로 다시 보내면 또 409예요")
rows = [("cmd", """curl -i localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 2}'""")] + P("sold_409", ("err", "HTTP/1.1"), ("dim", "…"), ("out", "detail"))
rows += [("", ""), ("cmd", """curl -i localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 2}'""")] + P("sold_409_again", ("err", "HTTP/1.1"), ("dim", "…"), ("out", "detail"))
t = Term(96, 200, 1728, rows, 27, "터미널 · 같은 주문 두 번", sid="again")
o += [t.html(), t.box(1, 1, "409 Conflict", C4), t.box(1, t.find("HTTP", 1), "409 Conflict", C4)]
y = 200 + t.h + 46
for k, (h, b_, col) in enumerate((("재시도로는 해결되지 않아요", "볼펜이 다시 입고될 때까지 계속 409예요.", RED), ("상품 목록을 새로 받아요", "새 목록에는 볼펜 옆에 품절이 표시돼요.", GR), ("detail에 이유를 적어요", "무엇이 문제인지 알아야 고객이 다음 할 일을 정해요.", ME))):
    s_, _ = side(96 + k * 588, y, 552, h, b_, col, 2 + k, 32)
    o.append(s_)
o.append(caption(890, "10강의 재시도 프로그램도 409를 받으면 멈춰요. 408, 429, 500번대일 때만 다시 보내요.", 4))
d.save("again", o, "409를 받고 같은 주문을 또 보내 봤어요. 볼펜이 여전히 품절이라 이번에도 409예요. 상품 목록을 다시 받으면 볼펜에 품절 표시가 있으니 다른 상품을 골라 주문하면 돼요. 가입할 때 이름이 겹쳤다면 다른 이름을 입력해야 해요. 그래서 detail에 무엇이 문제인지 적어 둬요. 10강에서 만든 worth_retry도 409에는 False를 반환해요. 408, 429, 500번대이거나 응답이 없을 때만 다시 보내요.")

o = d.page("who", E4, "401, 403, 404는 무엇을 알려 줄지가 달라요")
WH = [(401, "누구인지 확인하지 못했어요", "토큰이 없거나 기한이 지났어요", "다시 로그인하면 해결돼요"), (403, "누구인지 알지만 권한이 없어요", "고객이 상품을 지우려 해요", "다시 로그인해도 결과가 같아요"), (404, "있는지 없는지 알려 주지 않아요", "다른 고객의 3번 주문을 열었어요", "없는 주문과 응답이 똑같아요")]
for k, (n, h, ex, do) in enumerate(WH):
    y = 214 + k * 164
    o += [num(96, y + 10, n, 60, rise(1 + k), 190), T(330, y, h, 40, INK, attrs=rise(1 + k)), T(330, y + 62, ex, 30, SUB, attrs=rise(1 + k), weight=400), T(1080, y + 26, do, 34, C4, attrs=rise(1 + k))]
    o.append(f'<div style="position:absolute;left:96px;top:{y + 138}px;width:1728px;height:2px;background:{LINE}"></div>')
o.append(T(96, 730, "다른 고객의 주문에 403을 보내면", 34, INK, attrs=rise(4)))
o.append(T(96, 784, "1번은 403, 2번은 403, 3번은 404가 와요. 번호를 하나씩 넣어 보면 주문이 몇 건인지 알 수 있어요.", 32, RED, 1728, attrs=rise(4), weight=400))
o.append(caption(886, "상품처럼 누구나 볼 수 있으면 403, 다른 고객의 주문처럼 숨겨야 하면 404로 응답해요.", 5))
d.save("who", o, "로그인과 관련된 세 가지예요. 401은 누구인지 확인하지 못했다는 뜻이라 다시 로그인하면 해결돼요. 403은 누구인지는 알지만 권한이 없다는 뜻이라 다시 로그인해도 결과가 같아요. 다른 고객의 주문 번호를 열었을 때도 403을 보낼 수 있지만, 그러면 그 번호의 주문이 있다는 사실이 드러나요. 번호를 1부터 넣어 보면 주문이 몇 건인지 셀 수 있어요. 그래서 없는 주문과 똑같이 404로 응답해요. HTTP 표준에도 데이터가 있다는 사실을 숨기고 싶으면 404로 응답해도 된다고 적혀 있어요. 상품은 누구나 볼 수 있어서 고객이 지우려고 하면 403을 보내요.")

o = d.page("cancel", E4, "주문 취소는 404, 204, 409로 응답해요")
code = lines("project/orders.py", "def find_mine", 6) + "\n\n" + lines("project/orders.py", '@router.delete("/{order_id}"', 8)
c = Code(96, 196, 1240, code, "orders.py", "py", 23.5, "shop-codes", lh=1.5)
o.append(c.html())
i1, i2, i3 = c.find("if order is None or"), c.find("status_code=204"), c.find("AND status = '접수'")
o += [c.band(1, i1, i1 + 1, C4), c.band(2, i3, i3, ME), c.band(2, i3 + 1, i3 + 2, C4), c.box(3, i2, "204", C2)]
o.append(sides(1380, c.ly(i1) - 40, 444, [("404", "주문이 없을 때와 다른 고객의 주문일 때 똑같이 보내요. 관리자는 모두 볼 수 있어요.", C4, 1)], 20, 30))
o.append(sides(1380, c.ly(i2) + 4, 444, [("204", "취소했고, 보낼 내용이 없어요.", C2, 3), ("409", "이미 완료된 주문이에요. 접수일 때만 지우니 지워진 행이 없어요.", C4, 2)], 30, 30))
o.append(why("확인과 삭제를 SQL 한 문장에 넣으면, 그사이 완료로 바뀐 주문을 지우지 않아요", 3))
d.save("cancel", o, "주문 취소 기능이에요. find_mine은 내 주문을 찾는 함수이고, 주문 하나를 조회할 때도 같이 써요. 주문이 없거나 다른 고객의 주문이면 404를 보내요. 두 경우를 한 if에서 처리해서 응답이 완전히 같아요. 관리자는 모든 주문을 볼 수 있어요. 그다음 접수 상태일 때만 주문을 지워요. 지워진 행이 없으면 이미 완료된 주문이라 409를 보내요. 지웠으면 아무것도 반환하지 않고 204로 끝나요. 상태를 먼저 조회하고 나중에 지우면 그사이에 관리자가 완료를 누를 수 있어서, 상태를 확인하는 조건을 DELETE 문 안에 넣었어요. 주문을 조회하는 함수는 find_mine만 호출하면 되고, 코드는 실습 5번에 있어요.")

o = d.page("six", E4, "주문을 조회하고 취소할 때 오는 여섯 가지 응답")
SIX = [("get_200", "GET /orders/3", "내 주문이에요", 200), ("get_401", "GET /orders/3", "토큰이 없어요", 401), ("get_422", "GET /orders/abc", "숫자가 아니에요", 422), ("cancel_204", "DELETE /orders/3", "취소했어요", 204), ("cancel_404", "DELETE /orders/3", "방금 취소해서 없어요", 404), ("cancel_409", "DELETE /orders/2", "이미 완료됐어요", 409)]
for k, (nm, req, t_, n) in enumerate(SIX):
    ls = out_lines(HERE, nm)
    assert f" {n} " in ls[1], (nm, ls[1])
    y = 210 + k * 108
    body = ls[-1] if ls[-1].startswith("{") else ""
    body = body if len(body) < 60 else body[:36] + "…"
    o += [T(96, y + 14, e(req), 34, ME, mono=True, attrs=""), T(560, y + 16, t_, 32, INK, weight=400), num(930, y + 6, n, 42, rise(1 + k), 120), T(1090, y + 20, e(body) if body else "본문 없음", 27, INK if body else SUB, mono=True, attrs=rise(1 + k), weight=400)]
    o.append(f'<div style="position:absolute;left:96px;top:{y + 94}px;width:1728px;height:2px;background:{LINE}"></div>')
o.append(caption(890, "401과 422는 FastAPI와 13강 코드가 이미 보내고 있었어요. 새로 고른 것은 204, 404, 409예요.", 6))
d.save("six", o, "서버를 실행하고 하나씩 보내 본 결과예요. 눌러서 확인하기 전에 상태 코드를 먼저 맞혀 봐요. 내 주문을 조회하면 200이고, 토큰을 빼면 401이에요. 번호 자리에 abc를 적으면 422예요. 3번을 취소하면 204이고 본문이 없어요. 같은 요청을 한 번 더 보내면 방금 지웠으니 404예요. 2번은 이미 완료된 주문이라 409예요. 이 가운데 401과 422는 새 코드를 쓰지 않아도 나왔어요. 404의 detail은 다른 고객의 주문을 열었을 때와 형식이 똑같아요.")

o = d.page("docs", E4, "raise로 보내는 상태 코드는 /docs에 직접 적어요")
code = lines("project/orders.py", '@router.post(""', 2)
c = Code(96, 204, 1728, code, "orders.py", "py", 27, "shop-codes")
o += [c.html(), c.box(1, 0, 'responses={409: {"description": "그사이 품절된 상품"}}', C4)]
b0, b1 = (json.loads(out_lines(HERE, n)[1].replace("'", '"')) for n in ("docs_start", "docs_409"))
assert b0 == ["201", "422"] and b1 == ["201", "409", "422"]
for k, (h, ns) in enumerate((("적기 전", b0), ("적은 뒤", b1))):
    x = 96 + k * 880
    y = 204 + c.h + 50
    o.append(T(x, y, h + " · /docs의 POST /orders", 32, SUB, attrs=rise(1 + k)))
    for j, n in enumerate(ns):
        yy = y + 62 + j * 92
        txt = {"201": "Successful Response", "422": "Validation Error", "409": "그사이 품절된 상품"}[n]
        o += [num(x, yy, n, 36, rise(1 + k), 110), T(x + 140, yy + 6, txt, 30, INK, attrs=rise(1 + k), weight=700 if n == "409" else 400)]
o.append(caption(880, "화면 개발자는 코드 대신 /docs를 봐요. 문서에 없으면 409가 온다는 것을 알 수 없어요.", 3))
o.append(why("responses는 문서에 설명만 추가해요. 409를 보내는 코드는 여전히 raise예요", 3))
d.save("docs", o, "FastAPI는 문서에 성공했을 때의 상태 코드와 422만 자동으로 적어요. 함수 안에서 raise로 보내는 것은 함수를 실행해야 알 수 있어서 문서에 나오지 않아요. 그래서 데코레이터의 responses에 409와 409가 나오는 상황을 적어요. 아래는 적기 전과 적은 뒤의 문서를 비교한 거예요. 모든 상태 코드를 적을 필요는 없고, 화면에서 따로 처리해야 하는 것부터 적어요. responses에 적었다고 서버가 409를 보내지는 않아요. 그림은 실제 openapi.json의 내용을 옮겨 그렸어요.")

# =====================================================================================================================
E5 = "5. 500번대 구분하기"
o = d.page("down", E5, "데이터베이스를 끄면 500이 와요")
t = Term(96, 200, 1728, [("cmd", "docker stop my-pg"), ("cmd", "curl -i localhost:8000/products/1")] + P("down_500", ("err", "HTTP/1.1"), ("dim", "…"), ("out", "detail")), 30, "터미널 · shop-codes", sid="down")
sec5 = out_lines(HERE, "down_500")[-1]
o += [t.html(), t.box(1, t.find("500"), "500 Internal Server Error", C5)]
o.append(T(96, 200 + t.h + 40, f"응답이 오기까지 {float(sec5[:-1]):.1f}초 걸렸어요. 19강의 연결 풀이 연결을 5초 동안 기다려요.", 32, INK, attrs=rise(1)))
y = 200 + t.h + 130
for k, (n, h, b_) in enumerate(((500, "우리 코드가 틀렸어요", "기다려도 해결되지 않아요. 개발자가 고쳐야 해요."), (503, "지금은 잠깐 처리하지 못해요", "기다리면 해결돼요. 코드는 고칠 것이 없어요."))):
    x = 96 + k * 884
    o += [num(x, y, n, 56, rise(2 + k), 170), T(x + 206, y - 6, h, 38, INK, attrs=rise(2 + k)), T(x + 206, y + 50, b_, 30, SUB, attrs=rise(2 + k), weight=400)]
o.append(caption(850, "지금은 데이터베이스가 꺼졌으니 503이 맞아요. 500을 보내면 담당자가 코드에서 버그를 찾게 돼요.", 3))
d.save("down", o, "19강처럼 데이터베이스를 꺼 봐요. 5초쯤 기다리면 500이 와요. 500은 처리하지 못한 오류가 났다는 뜻이라, 담당자는 코드에 버그가 있다고 생각해요. 지금은 코드에 문제가 없고 데이터베이스만 잠깐 꺼졌어요. 이럴 때는 지금 처리하지 못하니 조금 뒤에 다시 요청하라는 뜻의 503을 보내요. 19강에서는 health 주소만 503을 보내게 했고, 다른 주소는 그대로 500이었어요. 7쪽의 네 번째 질문으로 확인하면 데이터베이스가 켜질 때까지 기다리면 해결되니 503이에요.", part=("p5", "500번대 구분하기"))

o = d.page("handler", E5, "PoolTimeout이 나면 503으로 응답하기")
M = src("project/main.py")
c = Code(96, 200, 1130, "from fastapi.responses import JSONResponse\nfrom psycopg_pool import PoolTimeout\n\n" + M[M.index("@app.exception_handler"):].split("\n\n\n")[0], "main.py", "py", 26, "shop-codes")
o += [c.html(), c.lsp(1, c.find("@app.exception")), c.lsp(2, c.find("status_code=503")), lspot_off(3), c.box(3, c.find("Retry-After"), '"Retry-After": "10"', C5)]
o.append(sides(1270, 214, 554, [("이 오류가 나면 이 함수로", "어느 주소에서 나든 여기서 응답해요.", ME, 1), ("503과 안내 한 줄", "고칠 코드가 없으니 문의 번호는 빼요.", C5, 2), ("10초 뒤에 다시 요청하기", "17강의 429에 붙인 헤더와 같아요.", C5, 3)], 14, 28))
t = Term(96, 200 + max(c.h, 330) + 26, 1728, [("cmd", "curl -i localhost:8000/products/1")] + P("down_503", ("err", "HTTP/1.1"), ("dim", "…"), ("hdr", "retry-after"), ("dim", "…"), ("out", "detail")), 26, "터미널 · 데이터베이스는 아직 꺼져 있어요", sid="handler", attrs=rise(4))
o += [t.html(), t.box(5, t.find("503"), "503 Service Unavailable", C5), t.box(5, t.find("retry-after"), "retry-after: 10", C5)]
o.append(caption(906, "응답은 여전히 5초 뒤에 와요. 연결 풀이 기다리는 시간은 바뀌지 않았어요.", 5))
d.save("handler", o, "예외 처리기를 하나 추가해요. PoolTimeout은 19강에서 본 오류이고, 연결 풀에서 5초 안에 연결을 얻지 못했을 때 나요. exception_handler에 오류 이름을 적으면 어느 주소에서 오류가 나든 이 함수가 응답을 만들어요. 상품, 주문, 로그인 함수를 하나씩 고치지 않아도 돼요. 응답은 503과 안내 문구, 그리고 10초 뒤에 다시 요청하라는 Retry-After 헤더예요. 데이터베이스가 꺼진 상태에서 다시 요청하면 503이 와요. 연결 풀이 기다리는 시간은 그대로라 응답은 여전히 5초 뒤에 와요. 나머지 오류는 그대로 500으로 둬야 버그를 찾을 수 있어요.")

o = d.page("five", E5, "500번대를 보낸 서버부터 확인해요")
for k, (x, w_, h, s_) in enumerate(((96, 260, "브라우저", "화면, 앱"), (560, 300, "nginx", "앞에 둔 서버"), (1080, 300, "FastAPI", "우리 코드"), (1580, 244, "DB", "PostgreSQL"))):
    o.append(plate(x, 230, w_, 150, "#FFFFFF", [SUB, PUR, ME, TEAL][k], 16, "", cell(h, 38, [SUB, PUR, ME, TEAL][k]) + cell(s_, 26, SUB), 4))
for a_, b_ in ((366, 550), (870, 1070), (1390, 1570)):
    o.append(arrow(a_, 305, b_, 305, SUB, None, 5, 18))
FV = [(500, "FastAPI", "우리 함수에서 처리하지 못한 오류가 났어요", "서버 로그에서 문의 번호로 찾아요", ME), (503, "FastAPI", "데이터베이스에 연결하지 못했어요", "데이터베이스가 켜져 있는지 봐요", ME), (502, "nginx", "FastAPI에 연결하지 못했거나 연결이 끊겼어요", "FastAPI가 실행 중인지 봐요", PUR), (504, "nginx", "FastAPI가 정해 둔 시간 안에 응답하지 않았어요", "느린 요청이나 멈춘 서버를 찾아요", PUR)]
for k, (n, by, what, do, col) in enumerate(FV):
    y = 440 + k * 104
    o += [num(96, y, n, 42, rise(1 + k), 120), T(246, y + 10, by, 32, col, mono=True, attrs=rise(1 + k)), T(440, y + 10, what, 31, INK, attrs=rise(1 + k), weight=400), T(1210, y + 10, do, 31, GR, attrs=rise(1 + k))]
    o.append(f'<div style="position:absolute;left:96px;top:{y + 84}px;width:1728px;height:2px;background:{LINE}"></div>')
o.append(caption(890, "502와 504일 때는 FastAPI에 로그가 없을 수 있어요. nginx 로그를 먼저 확인해요.", 4))
d.save("five", o, "500번대를 받으면 어느 서버가 보냈는지부터 확인해요. 배포할 때는 보통 FastAPI 앞에 nginx 같은 서버를 둬요. 500과 503은 우리 FastAPI가 보내요. 500은 함수에서 처리하지 못한 오류가 났다는 뜻이고, 503은 데이터베이스에 연결하지 못했을 때 보내도록 방금 만들었어요. 502와 504는 nginx가 보내요. 502는 FastAPI에 연결하지 못했거나 연결이 끊긴 것이고, 504는 정해 둔 시간 안에 응답이 오지 않은 거예요. 요청이 우리 코드까지 오지 못했을 수 있어서 FastAPI 로그에 아무것도 없을 때가 많아요. 두 화면은 Docker와 데이터베이스 과목의 nginx 강의에서 직접 봤어요. 502나 504를 우리 코드에서 raise로 보낼 일은 거의 없어요.")

# =====================================================================================================================
E6 = "6. 상태 코드를 받는 쪽 고치기"
o = d.page("next", E6, "받은 상태 코드로 할 일을 정하는 함수")
c = Code(96, 200, 1010, src("project/next_step.py"), "next_step.py", "py", 29, "shop-codes")
o.append(c.html())
STEPS = [("status is None", "응답이 아예 오지 않았을 때도 포함해요.", C5, 1), ("status == 401", "토큰을 새로 받아야 해요.", C4, 2), ("status == 409", "상품 목록을 다시 받고 고객에게 알려요.", C4, 3), ("status >= 400:", "나머지는 그대로 다시 보내도 또 실패해요.", C4, 4)]
for n_, (need, b_, col, k) in enumerate(STEPS):
    i = c.find(need)
    o.append(c.lsp(k, i, 2))
    s_, _ = side(1150, 206 + n_ * 150, 674, c.lines[i + 1].split('"')[1], b_, col, k, 32)
    o.append(s_)
o.append(lspot_off(5))
o.append(caption(880, "조건의 순서를 지켜야 해요. 401과 409를 400번대 전체보다 먼저 확인해요.", 5))
o.append(why("처음 보는 상태 코드가 와도 앞자리만으로 할 일을 정할 수 있어요", 5))
d.save("next", o, "이제 상태 코드를 받는 쪽을 만들어요. next_step은 상태 코드를 넣으면 할 일을 반환하는 함수예요. 첫 번째 조건은 10강에서 만든 worth_retry와 같아요. 응답이 오지 않았거나 408, 429, 500번대면 기다렸다 다시 보내요. 401이면 다시 로그인하고, 409면 최신 내용을 다시 받아요. 나머지 400번대는 요청을 고쳐야 해결돼요. 409를 400번대 전체보다 아래에 적으면 그 줄은 실행되지 않아요. 300번대를 받으면 새 주소로 요청한 다음 마지막에 받은 상태 코드를 넣어요. 처음 보는 418이 와도 앞자리가 4라서 멈추고 요청 고치기가 나와요. 주문처럼 새로 만드는 요청을 자동으로 다시 보내려면 10강의 Idempotency-Key가 있어야 두 번 주문되지 않아요. 지금 쇼핑몰 API에는 그 키가 없어서, 화면에서는 고객이 버튼을 직접 다시 누르게 해요.", part=("p6", "상태 코드를 받는 쪽 고치기"))

o = d.page("page", E6, "화면의 failed 함수도 상태 코드에 따라 처리해요")
H = src("project/shop.html").split("\n")
i = next(k for k, l in enumerate(H) if "async function failed" in l)
j = next(k for k in range(i, len(H)) if H[k] == "  }")
full = [l[2:] for l in H[i:j + 1]]
a_, b_ = next(k for k, l in enumerate(full) if "send.disabled = true" in l), next(k for k, l in enumerate(full) if "return say(\"이제" in l)
code = "\n".join(full[:a_ + 1] + ["    // Retry-After에 적힌 초를 1씩 줄이며 보여 줘요"] + full[b_ - 1:])
c = Code(96, 190, 1130, code, "shop.html", "js", 23, "script 안", lh=1.44)
o.append(c.html())
for need, h, b_, col, k in (("401", "로그인 화면을 다시 보여 줘요", "", C4, 1), ("503", "Retry-After만큼 버튼을 잠가요", "", C5, 2), ("409", "상품 목록을 새로 받아요", "", C4, 3), ("say(detail)", "나머지는 안내만 보여 줘요", "", C4, 4)):
    q = c.find(need)
    o.append(c.box(k, q, need.replace("=== ", ""), col))
    s_, _ = side(1280, c.ly(q) - 8, 544, h, b_, col, k, 32)
    o.append(s_)
d.save("page", o, "주문이 실패했을 때 실행되는 함수예요. 시작 파일에서는 주문을 고쳐 주세요만 보여 줬어요. 이제 401이면 로그인 화면을 다시 보여 주고, 503이면 Retry-After에 적힌 시간만큼 버튼을 잠그고 남은 시간을 보여 줘요. 409면 상품 목록을 새로 받아요. 400은 서버가 적은 안내를 그대로 보여 줘요. 422는 detail이 문장이 아닌 목록이라 화면에서 정한 안내를 보여 줘요. detail은 500번대를 먼저 처리한 다음에 읽어요. nginx가 보낸 502는 본문이 JSON이 아니라서 먼저 읽으면 오류가 나요. 한국어 detail은 보여 주기만 하고 조건에는 쓰지 않아서, 안내 문구를 바꿔도 화면이 똑같이 동작해요. 남은 시간을 세는 코드는 슬라이드에서 줄였고, 전체 코드는 실습 7번에 있어요.")

o = d.page("after", E6, "이제 실패한 이유마다 다른 안내가 나와요")
AF = [("sold_out", "스프링노트 4500원", "1", "품절된 필통을 주문", C4), ("old_token", None, "", "기한이 지난 토큰", C4), ("db_off", "스프링노트 4500원", "1", "데이터베이스가 꺼졌을 때", C5)]
for k, (step, product, q, h, col) in enumerate(AF):
    x = 96 + k * 588
    r = B0[step]
    o += [num(x, 212, r["status"], 40, rise(1 + k)), T(x + 116, 222, h, 32, INK), screen(x, 300, 552, product, q, r["says"][0], col, rise(1 + k), 350)]
    o.append(T(x, 672, "고치기 전: " + A0["sold_out"]["says"][0], 28, SUB, weight=400))
assert "필통 (품절) [못 골라요]" in B0["sold_out"]["product"] and B0["old_token"]["login"] and B0["db_off"]["says"][-1].startswith("이제")
o.append(T(96, 756, "필통 옆에는 (품절)이 붙어서 다시 고를 수 없고, 10초가 지나면 주문하기 버튼을 다시 누를 수 있어요.", 32, INK, 1728, attrs=rise(4)))
o.append(caption(886, "서버의 안내 문구는 거의 그대로예요. 화면은 나눠 보낸 상태 코드를 보고 할 일을 정해요.", 4))
d.save("after", o, "3쪽의 품절과 만료된 토큰을 다시 해 보고, 데이터베이스가 꺼졌을 때를 추가했어요. 품절이면 상품 목록을 새로 받아서 필통 옆에 품절이 붙고, 고를 수 없게 돼요. 토큰 기한이 지났으면 로그인 화면이 다시 나와요. 데이터베이스가 꺼졌으면 10초부터 1초씩 줄어들고, 그동안 버튼이 잠겨요. 10초는 서버가 Retry-After로 알려 준 숫자예요. 화면의 문구는 shop.html을 실제 서버에 연결하고 브라우저를 흉내 내는 도구에서 실행해 얻었고, 그림은 다시 그렸어요.")

o = d.page("cards2", E6, "헷갈리는 상황 여덟 장 골라 보기")
CARD2 = [("매출 보고서 요청을 큐에 넣었어요", 202, "보고서가 아직 없으니 201이 아니에요"), ("주문을 취소했고 보낼 내용이 없어요", 204, "본문을 보낸다면 200이에요"), ("본문에 적힌 99번 상품이 없어요", 400, "주소에 적힌 상품이 없을 때는 404예요"),
         ("고르는 사이 볼펜이 품절됐어요", 409, "어제 보냈다면 성공했을 주문이에요"), ("다른 고객의 주문을 열었어요", 404, "403을 보내면 주문이 있다는 것이 드러나요"), ("1분에 여섯 번째로 로그인해요", 429, "Retry-After로 다시 요청할 시간을 알려요"),
         ("데이터베이스가 잠깐 꺼졌어요", 503, "기다리면 해결되니 500이 아니에요"), ("/order를 /orders로 완전히 옮겼어요", 308, "302를 쓰면 POST가 GET으로 바뀌어요")]
for k, (t_, n, why_) in enumerate(CARD2):
    o.append(situation(k + 1, 96, 196 + k * 88, 1728, t_, n, why_, 1 + k, 88).replace(f"font-size:34px", "font-size:32px"))
o.append(caption(912, "답을 확인하기 전에 상태 코드와 이유를 한 문장으로 적어요.", 0))
d.save("cards2", o, "헷갈리는 상황만 모은 여덟 장이에요. 하나씩 골라 적고 눌러서 확인해요. 보고서는 아직 만들지 않았으니 202예요. 취소는 보낼 내용이 없어서 204예요. 본문에 적힌 99번 상품이 없으면 400이에요. 404는 주소가 가리키는 데이터가 없을 때 쓰기로 6강에서 정했어요. 품절은 409예요. 다른 고객의 주문은 404로 숨겨요. 여섯 번째 로그인은 429이고 Retry-After를 붙여요. 데이터베이스가 꺼졌으면 503, 주소를 완전히 옮겼으면 308이에요. 이유를 쓰지 못한 카드가 있으면 그 상태 코드가 나온 쪽을 다시 봐요. 확인 문제에는 헬스장이나 도서관처럼 쇼핑몰이 아닌 서비스의 상황이 나와요.")

o = d.page("all", E6, "고친 뒤 cards.py를 다시 실행하면 다섯 줄이 바뀌어요")
rows = [("cmd", "uv run cards.py")] + [("ok" if i in diff else "out", l) for i, l in enumerate(CE)]
t = Term(96, 200, 1010, rows, 27, "터미널 · shop-codes", sid="all")
o.append(t.html())
for n_, i in enumerate(diff):
    o.append(t.box(1, i + 1, CE[i][:3], GR))
    o.append(T(1010 - 40, t.y(i + 1) - 18, CS[i][:3], 25, lt(RED), mono=True, attrs=fade(1), lh=1.4))
res = next(l for l in out_lines(HERE, "test_project") if " passed" in l).strip("= ")
npass = res.split(" ")[0]
o.append(T(930, 212, "처음", 20, "#BBBBBB", lh=1.4))
o.append(sides(1160, 230, 664, [("바뀐 다섯 줄", "주문 조회와 취소를 만들어서 405가 없어졌고, 품절은 409, 예전 주소는 308이 됐어요.", GR, 1), (f"테스트도 {npass}개로 늘어요", "새 기능과 상태 코드를 확인하는 테스트 13개를 추가해요. 완성 파일에 있어요.", ME, 2), ("나머지 여덟 줄은 그대로예요", "앞 강의에서 고른 상태 코드는 바꿀 필요가 없었어요.", SUB, 3)], 50, 32))
assert npass == "61"
o.append(caption(880, "상태 코드를 가리고, 열세 가지 상황에 무엇을 보낼지 이유와 함께 말해 봐요.", 3))
d.save("all", o, "시작할 때 실행한 cards.py를 다시 실행했어요. 왼쪽이 지금 받은 상태 코드이고, 오른쪽 끝의 빨간 숫자가 처음에 받은 거예요. 다섯 줄이 바뀌고 나머지 여덟 줄은 그대로예요. 테스트는 48개에서 61개로 늘어요. 추가한 테스트는 주문 취소, 다른 고객의 주문, 예전 주소, 꺼진 데이터베이스, next_step을 확인해요. 완성 파일에서 test_codes.py를 가져와 실행해요. 마지막으로 상태 코드를 가리고 상황만 보면서 다시 말해 봐요.")

o = d.page("promise", E6, "둘 다 쓸 수 있는 상태 코드는 팀에서 하나로 정해요")
PR_ = [("품절된 상품 주문", "400", "409", "재고 상태가 바뀐 것이니 409"), ("본문에 적힌 없는 상품", "400", "422", "테이블을 조회해야 알면 400"), ("다른 고객의 주문", "403", "404", "있다는 사실도 숨기려면 404"), ("이미 취소한 주문을 또 취소", "204", "404", "없는 주문에는 언제나 404")]
o += [T(96, 212, "상황", 28, SUB), T(720, 212, "둘 다 쓸 수 있어요", 28, SUB), T(1180, 212, "이 앱에서 정한 규칙", 28, SUB)]
for k, (h, a_, b_, rule) in enumerate(PR_):
    y = 268 + k * 118
    pickd = rule.split()[-1]
    o.append(T(96, y + 18, h, 36, INK))
    for j, n in enumerate((a_, b_)):
        o.append(num(720 + j * 180, y + 8, n, 40, "", 130, fill=False))
        if n == pickd:
            o.append(num(720 + j * 180, y + 8, n, 40, rise(1 + k), 130))
    o.append(T(1180, y + 20, rule, 33, GR, attrs=rise(1 + k)))
    o.append(f'<div style="position:absolute;left:96px;top:{y + 100}px;width:1728px;height:2px;background:{LINE}"></div>')
o.append(plate(96, 768, 1728, 92, "#ECEAE3", None, 14, rise(5), cell("같은 상황에는 항상 같은 상태 코드를 보내고, 자세한 이유는 detail에 적어요", 36, INK)))
o.append(caption(890, "다른 회사의 API가 품절에 400을 보내도 틀린 것은 아니에요. 그 API의 문서대로 처리해요.", 5))
d.save("promise", o, "표준을 읽어도 상태 코드가 하나로 정해지지 않을 때가 있어요. 표에 있는 네 가지는 두 코드를 모두 쓸 수 있고, 실제로 회사마다 달라요. 그래서 팀에서 하나로 정해요. 오른쪽이 이 앱에서 정한 규칙이에요. 품절일 때 어떤 주소는 400을, 다른 주소는 409를 보내면 화면에서 두 경우를 모두 처리해야 해요. 다른 회사의 API를 쓸 때는 그 회사의 문서를 보고 맞춰요. 이런 표를 README에 적어 두면 새로 온 동료나 AI에게 코드를 맡길 때도 같은 기준을 쓸 수 있어요.")

o = d.page("traps", E6, "상태 코드를 쓸 때 자주 하는 실수 다섯 가지")
TR = [('return {"error": "품절"}', "실패했는데 200이 나가서 화면이 성공으로 처리해요", "raise HTTPException(409, …)"), ('if (detail === "볼펜 상품은 품절이에요")', "문구를 고치면 품절 처리가 동작하지 않아요", "if (res.status === 409)"), ("except Exception: 400", "우리 버그인데 요청이 틀렸다고 응답하고, 오류 로그도 안 남아요", "예상한 오류만 처리하기"),
      ("모든 실패를 500으로", "재시도 프로그램이 틀린 주문을 되풀이해서 보내요", "요청이 틀렸으면 400번대"), ("503에 Retry-After 없이", "언제 다시 보낼지 몰라서 바로 재시도해요", '"Retry-After": "10"')]
o += [T(96, 208, "실수", 28, RED), T(760, 208, "생기는 문제", 28, SUB), T(1290, 208, "고치는 방법", 28, GR)]
for k, (bad, what, fix) in enumerate(TR):
    y = 262 + k * 122
    mono_ = all(ord(ch) < 128 for ch in bad.replace("품절", "").replace("볼펜 상품은", "").replace("이에요", ""))
    o += [T(96, y + 22, e(bad), 27 if mono_ else 32, RED, mono=mono_), T(760, y + (4 if sw(what, 29) > 490 else 24), what, 29, INK, 500, weight=400, attrs=rise(1 + k)), T(1290, y + 22, e(fix), 27 if ord(fix[0]) < 128 else 32, GR, mono=ord(fix[0]) < 128, attrs=rise(1 + k))]
    o.append(f'<div style="position:absolute;left:96px;top:{y + 106}px;width:1728px;height:2px;background:{LINE}"></div>')
o.append(caption(900, "다섯 가지 모두 서버는 정상으로 실행돼요. 상태 코드를 확인하는 테스트가 있어야 찾을 수 있어요.", 5))
d.save("traps", o, "자주 보는 실수 다섯 가지예요. 첫째, 실패했을 때 return으로 끝내면 200이 나가요. 6강 처음에 본 문제예요. 둘째, 한국어 detail을 비교하면 문구를 고쳤을 때 품절 처리가 동작하지 않아요. 셋째, 모든 오류를 400으로 바꾸면 우리 코드의 버그인데도 요청이 틀렸다고 응답하고 오류 로그도 남지 않아요. 예상한 오류만 이름을 적어 처리해요. 넷째, 모든 실패를 500으로 보내면 10강의 재시도 프로그램이 틀린 주문을 네 번까지 보내요. 다섯째, 503에 Retry-After가 없으면 클라이언트가 언제 다시 보내야 하는지 알 수 없어요. AI에게 코드를 맡겼을 때도 이 다섯 가지를 확인해 보세요.")

# =====================================================================================================================
d.trouble([
    [e("405 Method Not Allowed"), "그 메서드를 처리하는 함수가 없어요", code_('@router.delete("/{order_id}")') + "를 적고 저장했는지 확인해요"],
    [e("401 다시 로그인해 주세요"), "토큰이 비었거나 30분이 지났어요", code_("echo $TOKEN") + "으로 확인하고 다시 로그인해요"],
    [e(".env의 DSN이 codes_demo를 …"), "다른 데이터베이스에 연결했어요", code_("DSN") + "의 " + code_("dbname=codes_demo") + "를 확인해요"],
    [e("httpx2.ConnectError"), "서버가 꺼져 있어요", "다른 터미널에서 " + code_("uv run fastapi dev")],
    [e("400을 409로 바꿨는데 3 failed"), "테스트가 아직 400인지 확인해요", "테스트 이름과 숫자를 409로 바꿔요"],
    ["취소했는데 본문이 비어 있어요", "204는 본문을 보내지 않아요", "안내를 보내려면 " + code_("status_code=204") + "를 지워요"],
    ["503이 5초 뒤에야 와요", "연결 풀이 5초 동안 기다려요", "그대로 둬요. 줄이려면 " + code_("timeout=5") + "를 고쳐요"],
], "405가 나오면 주소는 맞으니 메서드를 확인하고, 파일을 저장했는지 봐요. cards.py는 테이블을 지우고 다시 만들기 때문에 실습용 데이터베이스에서만 실행해야 해요. 그래서 다른 데이터베이스에 연결되어 있으면 DSN을 확인하라는 안내를 출력하고 멈춰요. 여기에 없는 오류는 앞 강의의 문제 해결 표에서 찾아요.", rowh=92)

d.recap([
    ("새로 만들었어요", "201", '@router.post("", status_code=201)', C2),
    ("접수만 했어요", "202", "location으로 상태를 확인할 주소를 알려요", C2),
    ("주소를 옮겼어요", "308 · 307", 'RedirectResponse("/orders", status_code=308)', C3),
    ("보낸 값이 틀렸어요", "422 · 400", "요청만 봐도 알면 422, 테이블을 조회해야 알면 400", C4),
    ("지금 상태와 맞지 않아요", "409", "최신 데이터를 다시 받아야 해결돼요", C4),
    ("로그인이나 권한 문제예요", "401 · 403 · 404", "다른 고객의 주문은 404로 숨겨요", C4),
    ("잠깐 처리하지 못해요", "503", 'headers={"Retry-After": "10"}', C5),
], "쇼핑몰 API가 보내는 상태 코드를 상황, 상태 코드, 이유로 나눠 표로 적어 봐요. 팀에서 규칙으로 쓸 수 있어요.", "오늘 고른 상태 코드를 언제 쓰는지 모았어요. 헷갈리면 네 가지를 차례로 확인해요. 주소를 옮겼는지, 요청한 일을 처리했는지, 보낸 쪽이 할 일이 있는지, 기다리면 해결되는지예요. FastAPI 과목은 여기까지예요. 마지막으로 내 API가 어떤 상황에 어떤 상태 코드를 보내는지 표로 만들어 봐요. 미니 프로젝트나 앞으로 만들 서버에도 쓸 수 있어요.", head="해 볼 일")

d.cheatsheet("상태 코드 고르기 한 장 요약", ("서버에서 보낼 때", ME, [
    ("200 201 202 204", "결과 보냄, 새로 만듦, 접수만 함, 본문 없음"), ("308 307", "완전히 옮김, 잠깐 옮김. POST를 유지해요"), ("422 400 409", "형식·범위, 없는 값, 지금 상태와 충돌"), ("401 403 404", "로그인 필요, 권한 없음, 데이터 없음"),
    ("429 503", "Retry-After로 다시 요청할 시간을 알려요"), ("500", "고르지 않아요. 처리하지 못한 오류가 나면 FastAPI가 보내요"), ("responses={409: …}", "/docs에 실패할 때의 상태 코드 적기"), ("@app.exception_handler", "어느 주소에서든 한 오류에 같은 응답 보내기")]),
    ("응답을 받을 때", GR, [
        ("200번대", "그대로 써요. 204는 본문을 읽지 않아요"), ("300번대", "새 주소로 다시 요청해요. curl은 -L을 붙여요"), ("401", "다시 로그인해요"), ("409", "최신 내용을 다시 받아요"),
        ("408 429 500번대", "기다렸다 다시 보내요"), ("나머지 400번대", "멈추고 요청을 고쳐요"), ("502 504", "앞에 둔 nginx가 보냈어요"), ("res.status", "조건은 상태 코드로 정하고 detail은 보여 주기만 해요")]),
    "왼쪽은 서버를 만들 때, 오른쪽은 응답을 받을 때 봐요. 상태 코드를 고를 때는 7쪽의 질문 네 개로 좁힌 다음 왼쪽 표에서 뜻을 확인해요. 처음 보는 상태 코드를 받으면 앞자리만 보고도 할 일을 정할 수 있어요.", kw=(330, 250))

pg = d.finish(ORDER, [("Search", RED, "400 하나로는 부족한 이유", "same", "known"), ("Lightbulb", BL, "질문 네 개로 고르기", "ask", "name"), ("Link", PUR, "성공 응답과 주소 옮기기", "done", "moves"),
                      ("Key", OR, "400번대 구분하기", "three", "docs"), ("Database", RED, "500번대 구분하기", "down", "five"), ("Star", GR, "상태 코드를 받는 쪽 고치기", "next", "traps")],
              "1파트에서는 실패할 때마다 400을 보내면 생기는 문제를 확인하고, 2파트에서는 질문 네 개로 상태 코드를 고르는 연습을 해요. 3파트부터 5파트까지는 성공 응답과 주소 이동, 400번대, 500번대를 차례로 쇼핑몰 API에 적용해요. 6파트에서는 응답을 받는 화면과 프로그램이 상태 코드를 보고 할 일을 정하게 고치고, 남은 카드를 풀어요.")
if "-p" in sys.argv:
    print(pg)
