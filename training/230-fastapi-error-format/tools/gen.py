"""Generates every slide of "오류 응답의 형식" (FastAPI 30강) and slides/deck.json.

Story: a customer types 0 as the count and the page says "[object Object]", because detail is a sentence for most errors and a list for 422.
Part 2 fixes one body: code for programs, detail for people, fields for the boxes to correct, requestId for support, and compares it with
RFC 9457. Part 3 collects the errors we raise in ShopError and catches the ones FastAPI sends (the handler must be on Starlette's
HTTPException). Part 4 turns 422 into Korean sentences per field and stops sending the password back. Part 5 follows one number from the
screen to the log. Part 6 is the reader: the page, /docs and the tests.

Real output: tools/demo.py (tools/out/*.txt; the page is run in jsdom by tools/shop.js). Code is read from start/ and project/.
Roles: code blue, detail green, fields orange, requestId purple, wrong red.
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
d = Deck(sys.argv[1], "오류 응답의 형식", subject="FastAPI", n=30, created="2026-12-31T04:00:00Z")
CODE, DET, FLD, NUM, BAD = BL, GR, OR, PUR, RED
FOLDER = "shop-format"
ORDER = ["cover", "toc", "objobj", "shapes", "phrase", "password", "body", "keep", "rfc", "codes", "shoperror", "raised", "handler", "starlette", "ours",
         "wrong", "messages", "noecho", "number", "trace", "front", "after", "docs", "tests", "traps", "trouble", "recap", "cheatsheet"]


def P(name, *spec):
    return pick(HERE, name, *spec)


def S(path, start=None, n=None, dedent=0):
    return src(HERE, path, start, n, dedent)


def body(name):
    return out_lines(HERE, name)[-1]


def shots(name):
    return {r["step"]: r for r in (json.loads(l) for l in out_lines(HERE, name) if l.startswith("{"))}


SS, SP = shots("shop_start"), shots("shop_project")


def screen(x, y, w, product, qty, says, color, attrs="", h=300):
    """shop.html redrawn: the two fields, the button and the line that tells the customer what to do."""
    f = f"box-sizing:border-box;height:56px;border:2px solid #B9BCC4;border-radius:8px;padding:0 16px;font-size:26px;line-height:52px;color:{INK};white-space:nowrap;background:#FFFFFF"
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:14px;overflow:hidden;background:#FFFFFF;box-shadow:0 0 0 2px {LINE},0 10px 30px rgba(29,35,48,.10)">'
            f'<div style="height:44px;background:#E3E5EA;display:flex;align-items:center;gap:9px;padding:0 18px">'
            + "".join(f'<div style="width:13px;height:13px;border-radius:50%;background:{c}"></div>' for c in ("#FF5F57", "#FEBC2E", "#28C840"))
            + p(f"margin-left:12px;font-size:20px;color:{SUB};white-space:nowrap", "localhost:8000/shop") + '</div>'
            f'<div style="padding:26px 28px;display:flex;flex-direction:column;gap:24px"><div style="display:flex;gap:12px">'
            + p(f + ";flex:1", e(product)) + p(f + ";width:84px", e(qty)) + p(f + ";background:#EFEFEF", "주문하기") + '</div>'
            f'<div style="background:#F3F3F0;border-left:8px solid {color};padding:20px 22px">' + p(f"font-size:30px;font-weight:700;line-height:1.4;color:{color};word-break:keep-all", e(says)) + '</div></div></div>')


# =====================================================================================================================
art = [T(1010, 220, "오류 응답 하나에 담을 것", 34, "#DDE2EC", attrs=rise(1))]
for k, (nm, t_, col) in enumerate((("code", "프로그램이 읽는 이름", CODE), ("detail", "사람이 읽는 안내", DET), ("fields", "고쳐야 할 칸", FLD), ("requestId", "기록을 찾는 문의 번호", NUM))):
    art += [plate(1010, 290 + k * 120, 290, 88, col, None, 14, rise(2) + DELAY(k * 70), cell(nm, 34, "#FFFFFF", True)), T(1330, 310 + k * 120, t_, 34, "#F6F5F1", attrs=rise(2) + DELAY(k * 70))]
d.cover(["오류 응답의 형식"], ["모든 오류를 같은 모양으로 보내", "고객에게 고칠 곳을 알려 줘요"], art,
        "실패했을 때 보내는 응답의 모양을 하나로 맞춰요. 27강에서는 상황에 맞는 상태 코드를 골랐고, 이번에는 그 상태 코드와 함께 보내는 본문을 정해요. 지금은 오류마다 본문의 모양이 달라서, 고객이 안내 대신 뜻을 알 수 없는 글자를 볼 때가 있어요. 앞으로는 프로그램이 읽는 이름, 사람이 읽는 안내, 고쳐야 할 칸, 문의 번호를 응답 하나에 담고, 모든 오류 응답을 예외 처리기에서 만들어요. 6강의 HTTPException과 13강의 로그인을 들었으면 따라 할 수 있어요.")

# =====================================================================================================================
E1 = "1. 오류마다 모양이 다른 응답"
o = d.page("objobj", E1, "수량을 잘못 적은 고객에게 [object Object]가 보여요")
o.append(screen(96, 210, 840, "필통 5500원", "1", SS["sold_out"]["says"][0], OR))
o.append(screen(984, 210, 840, "스프링노트 4500원", "0", SS["qty"]["says"][0], BAD, rise(1)))
assert SS["qty"]["says"][0] == "[object Object]"
o += [T(96, 540, "품절된 상품을 주문했을 때", 34, INK), T(984, 540, "수량에 0을 적었을 때", 34, INK, attrs=rise(1))]
c = Code(96, 630, 1728, "    say(problem.detail);".replace("problem.detail", "detail").strip(), "shop.html · 두 경우 모두 같은 줄이 실행돼요", "js", 30)
o += [c.html(), c.box(2, 0, "detail", BAD)]
o.append(caption(850, "화면 코드는 같은데 서버가 보낸 detail의 모양이 달라요.", 2))
d.save("objobj", o, "27강에서 만든 주문 화면이에요. 품절된 상품을 주문하면 안내가 제대로 나오는데, 수량에 0을 적으면 대괄호 안에 object Object라는 글자만 보여요. 자바스크립트가 객체를 글자로 바꿀 때 나오는 표시라서, 고객은 이 글자를 봐도 무엇을 고쳐야 하는지 알 수 없어요. 화면은 두 경우 모두 응답의 detail을 그대로 보여 줘요. 27강에서는 422일 때 보여 줄 문구를 화면에 따로 적었는데, 그렇게 하면 칸이 늘어날 때마다 화면을 고쳐야 해요. 그래서 이번 시작 파일에서는 그 줄을 뺐어요. 그림은 실제 화면에 나온 문구로 다시 그렸고, 출력은 파이썬 3.15.3, FastAPI 0.168.3으로 실행한 결과예요.", part=("p1", "오류마다 모양이 다른 응답"))

o = d.page("shapes", E1, "detail이 문장일 때도, 리스트일 때도 있어요")
SH = [(409, "품절", "old_sold", "우리가 적은 문장"), (404, "없는 주소", "old_address", "프레임워크가 보낸 영어"), (401, "토큰 없음", "old_login", "프레임워크가 보낸 영어"), (422, "수량 0", "old_qty", "객체가 든 리스트")]
for k, (n, h, nm, t_) in enumerate(SH):
    y = 214 + k * 150
    a_ = rise(1 + k)
    b_ = body(nm)
    b_ = b_ if len(b_) < 76 else b_[:74] + "…"
    col = BAD if n == 422 else INK
    o += [num(96, y, n, 42, "", 120), T(250, y + 8, h, 34, INK), T(500, y - 4, e(b_), 27, col, mono=True, attrs=a_), T(500, y + 46, t_, 28, SUB, attrs=a_, weight=400), line(96, y + 112, 1728)]
o.append(caption(850, "이대로 두면 화면마다 detail이 글자인지 리스트인지 확인하고, 영어 안내도 걸러야 해요.", 5))
d.save("shapes", o, "서버가 보내는 오류 응답을 모았어요. 품절은 우리가 적은 한국어 문장이에요. 없는 주소와 토큰이 없는 요청에는 FastAPI가 대신 응답해서 안내가 영어로 나와요. 수량이 틀렸을 때는 detail이 문장 대신 리스트로 와요. 틀린 칸이 여러 개일 수 있어서, 칸마다 객체를 하나씩 담아 보내기 때문이에요. 화면에서 이 리스트를 그대로 글자로 바꾸니 object Object가 나왔어요. 한국어 문장, 영어 문장, 리스트를 구분하는 코드를 화면마다 넣는 대신, 서버에서 모양을 하나로 맞춰요. 422의 본문은 길어서 뒤를 잘랐어요.")

o = d.page("phrase", E1, "화면 코드가 문구를 비교할 때 생기는 문제")
c = Code(96, 200, 1728, 'if (res.status === 401) {\n  if (body.detail === "이름이나 비밀번호가 달라요") return say("다시 입력해 주세요");\n  if (body.detail === "다시 로그인해 주세요") return showLogin();\n}', "좋지 않은 예", "js", 28)
o += [c.html(), c.box(1, 1, '"이름이나 비밀번호가 달라요"', BAD), c.box(1, 2, '"다시 로그인해 주세요"', BAD)]
o.append(sides(96, 200 + c.h + 50, 1728, [("같은 401인데 할 일이 달라요", "비밀번호가 틀렸으면 다시 입력하고, 로그인이 만료됐으면 로그인 화면으로 가야 해요. 상태 코드만으로는 구분할 수 없어요.", INK, 2),
                                          ("문구는 자주 바뀌어요", "기획자가 “비밀번호를 다시 확인해 주세요”로 바꾸면 이 조건이 동작하지 않아요. 영어 안내를 추가해도 마찬가지예요.", BAD, 3)], 44, 34))
o.append(caption(850, "사람이 읽는 문구와 별도로, 바뀌지 않는 이름이 필요해요.", 4))
d.save("phrase", o, "27강에서는 상태 코드로 할 일을 나눴어요. 그런데 상태 코드가 같아도 할 일이 다른 경우가 있어요. 401은 비밀번호가 틀렸을 때도, 로그인이 만료됐을 때도 와요. 둘을 구분하려고 detail의 문구를 비교하면, 누군가 문구를 다듬는 순간 조건이 맞지 않게 돼요. 문구는 기획자나 상담팀의 의견에 따라 자주 바뀌고, 다른 언어로 옮기기도 해요. 그래서 오류마다 바뀌지 않는 이름을 하나씩 붙이고, 화면에서는 그 이름을 비교해요.")

o = d.page("password", E1, "고객이 적은 비밀번호가 422 응답에 들어 있어요")
t = Term(96, 200, 1728, [("cmd", """curl localhost:8000/users --json '{"name": "bada", "password": "sea-1"}'"""), ("out", body("old_password"))], 28, "터미널 · 짧은 비밀번호로 가입하기", sid="password")
o += [t.html(), t.box(1, t.find('"input":"sea-1"'), '"input":"sea-1"', BAD)]
o.append(sides(96, 200 + t.h + 56, 1728, [("input에 보낸 값이 그대로 들어 있어요", "FastAPI의 기본 422는 틀린 값을 찾기 쉽도록 받은 값을 함께 보내요. 비밀번호도 똑같이 보내요.", BAD, 2),
                                          ("응답은 여러 곳에 남아요", "화면의 오류를 모으는 서비스, 중간 서버의 기록, 상담 화면의 캡처에 비밀번호가 남을 수 있어요.", BAD, 3)], 44, 34))
o.append(caption(850, "개발할 때는 편하지만, 고객이 쓰는 서비스에서는 받은 값을 응답에 넣지 않아요.", 4))
d.save("password", o, "422 응답에는 문제가 하나 더 있어요. 여덟 글자보다 짧은 비밀번호로 가입하면, 응답의 input에 고객이 적은 비밀번호가 그대로 들어 있어요. 고객이 방금 보낸 값이니 괜찮아 보이지만, 오류 응답은 여러 곳에 저장돼요. 화면의 오류를 모으는 서비스나 중간 서버의 기록에 남으면, 비밀번호를 볼 필요가 없는 사람도 보게 돼요. 거절된 비밀번호라도 고객이 실제로 쓰는 비밀번호와 한두 글자만 다를 수 있어서 위험해요. 오류 응답을 우리가 직접 만들면서 이 값도 빼요.")

# =====================================================================================================================
E2 = "2. 오류 응답의 형식 정하기"
o = d.page("body", E2, "모든 오류 응답에 함께 쓸 네 필드 정하기")
txt = '{\n  "code": "WRONG_INPUT",\n  "detail": "입력한 값을 확인해 주세요",\n  "requestId": "45f723d9",\n  "fields": [\n    {"name": "qty", "message": "1 이상으로 적어 주세요"}\n  ]\n}'
c = Code(96, 200, 960, txt, "수량에 0을 적었을 때의 새 응답", "json", 28)
assert json.loads(body("new_qty")) == json.loads(txt)
o += [c.html(), c.box(1, 1, '"code"', CODE), c.box(2, 2, '"detail"', DET), c.box(3, 3, '"requestId"', NUM), c.box(4, 4, '"fields"', FLD)]
o.append(sides(1120, 206, 704, [("code", "프로그램이 비교하는 이름이에요. 한번 정하면 바꾸지 않아요.", CODE, 1), ("detail", "고객에게 보여 줄 문장이에요. 언제든 다듬어도 돼요.", DET, 2), ("requestId", "서버 기록을 찾을 번호예요. 고객이 문의할 때 알려 줘요.", NUM, 3), ("fields", "틀린 칸과 고칠 방법이에요. 입력이 틀렸을 때만 보내요.", FLD, 4)], 30, 32))
o.append(caption(850, "상태 코드는 그대로 보내요. 본문의 code는 상태 코드보다 자세한 이유를 알려 줘요.", 5))
d.save("body", o, "오류 응답의 모양을 정했어요. code는 화면과 프로그램이 비교하는 이름이에요. SOLD_OUT이나 WRONG_INPUT처럼 영어 대문자로 적고, 한번 정하면 바꾸지 않아요. detail은 고객이 읽는 문장이라 언제든 고쳐도 돼요. requestId는 19강에서 만든 문의 번호예요. 지금은 500일 때만 본문에 들어 있는데, 앞으로는 모든 오류에 넣어요. fields는 입력이 틀렸을 때만 보내요. 어느 칸이 왜 틀렸는지 담겨 있어서, 화면에서 그 칸 옆에 안내를 보여 줄 수 있어요. 왼쪽은 고친 서버가 실제로 보낸 응답이에요.", part=("p2", "오류 응답의 형식 정하기"))

o = d.page("keep", E2, "detail이라는 이름은 바꾸지 않았어요")
for k, (h, ls, col) in enumerate((("detail을 읽고 있는 곳", ["shop.html, packing.html, chat.html", "9강과 13강의 React 화면", "문구를 확인하는 테스트"], INK), ("이름을 message로 바꾸면", ["화면마다 고치고 함께 배포해야 해요", "예전 앱에는 빈 안내가 나와요", "테스트도 실패해요"], BAD), ("detail을 남기고 필드를 추가하면", ["예전 화면이 그대로 동작해요", "새 화면만 code와 fields를 써요", "FastAPI의 기본 응답과도 이름이 같아요"], DET))):
    x = 96 + k * 588
    o.append(T(x, 216, h, 34, col, attrs=rise(1 + k) if k else ""))
    for j, l in enumerate(ls):
        o += [T(x, 296 + j * 96, l, 29, INK, 540, attrs=rise(1 + k) if k else "", weight=400), f'<div style="position:absolute;left:{x}px;top:{372 + j * 96}px;width:540px;height:2px;background:{LINE}"></div>']
o.append(sides(96, 630, 1728, [("새로 시작하는 서비스라면 message로 정해도 돼요", "국내외 공개 API에는 code와 message를 쓰는 곳이 많아요. 토스페이먼츠의 오류 응답도 두 이름을 써요.", CODE, 4)], 40, 34))
o.append(caption(850, "29강에서 본 것처럼 필드를 추가하면 예전 화면이 그대로 동작하지만, 이름을 바꾸면 고장 나요.", 5))
d.save("keep", o, "사람이 읽는 문장은 지금처럼 detail에 담아요. 화면과 테스트가 모두 detail을 읽고 있기 때문이에요. message라는 이름이 더 흔하지만, 이름을 바꾸면 화면과 앱을 모두 고쳐서 동시에 배포해야 해요. 29강에서 배운 대로 필드를 추가하기만 하면 예전 화면은 그대로 동작해요. 그래서 detail은 남기고 code, requestId, fields를 추가했어요. 422의 detail만 리스트에서 문장으로 바뀌는데, 이 리스트를 제대로 쓰는 화면이 없어서 바로 바꿨어요. 여러 팀이 쓰는 서비스라면 422를 읽는 곳이 있는지 먼저 확인해야 해요.")

o = d.page("rfc", E2, "오류 본문의 표준 RFC 9457과 비교하기")
R9 = '{\n  "type": "https://shop.example/errors/sold-out",\n  "title": "품절된 상품이에요",\n  "status": 409,\n  "detail": "볼펜 상품은 품절이에요",\n  "instance": "/orders"\n}'
OUR = json.dumps(json.loads(body("new_sold")), ensure_ascii=False, indent=2)
c1, c2 = Code(96, 206, 900, R9, "RFC 9457 · application/problem+json", "json", 26), Code(1040, 206, 784, OUR, "쇼핑몰 API", "json", 26, attrs=rise(1))
o += [c1.html(), c2.html(), c1.box(2, 1, '"type"', CODE), c2.box(2, 1, '"code"', CODE), c1.box(3, 4, '"detail"', DET), c2.box(3, 2, '"detail"', DET)]
o.append(sides(96, 640, 1728, [("표준은 오류의 종류를 주소로 구분해요", "type에 주소를 적고, 그 주소에 설명 문서를 둬도 돼요. 우리는 짧은 이름 code를 써요.", CODE, 2), ("여러 회사가 함께 쓰는 API라면 표준을 따라요", "표준을 아는 개발자에게는 설명할 것이 적어요. 표준에도 fields 같은 필드를 추가할 수 있어요.", INK, 4)], 34, 33))
o.append(caption(910, "회사 안의 화면만 쓰는 API라면 우리 형식으로도 충분해요. 둘 중 하나를 골라 모든 오류에 똑같이 써요.", 5))
d.save("rfc", o, "오류 본문의 모양을 정해 둔 표준도 있어요. 이름은 RFC 9457이고, 응답의 종류를 application/problem+json으로 보내요. type은 오류의 종류를 가리키는 주소이고, title은 짧은 제목, detail은 이번 요청에 대한 설명이에요. 우리 형식에서는 code가 type의 역할을 하고, detail은 이름까지 같아요. 외부 회사에 공개하는 API나 여러 언어로 만든 서비스가 섞인 회사라면 표준을 따르는 편이 좋아요. 우리 쇼핑몰 API는 회사 안의 화면에서만 써서 더 짧은 형식을 골랐어요. 왼쪽은 표준에 맞춰 적어 본 예시이고, 오른쪽은 서버가 실제로 보낸 응답이에요.")

o = d.page("codes", E2, "code는 화면이 할 일이 달라질 때만 나눠요")
CS = [(401, [("LOGIN_REQUIRED", "로그인하지 않았어요"), ("LOGIN_AGAIN", "로그인이 만료됐어요"), ("WRONG_LOGIN", "비밀번호가 달라요")]), (404, [("NO_PRODUCT", "없는 상품이에요"), ("NO_ORDER", "없는 주문이에요"), ("NO_ADDRESS", "주소를 잘못 적었어요")]), (409, [("SOLD_OUT", "품절이에요"), ("NAME_TAKEN", "이미 있는 이름이에요"), ("ORDER_DONE", "이미 완료된 주문이에요")])]
for k, (n, ls) in enumerate(CS):
    y = 214 + k * 190
    o.append(num(96, y + 20, n, 48, "", 140))
    for j, (nm, t_) in enumerate(ls):
        x = 290 + j * 516
        o += [T(x, y + 6, nm, 34, CODE, mono=True, attrs=rise(1 + k)), T(x, y + 62, t_, 29, INK, attrs=rise(1 + k), weight=400)]
    o.append(line(96, y + 146, 1728))
o.append(caption(810, "이름에는 원인을 적어요. ERROR_17 같은 번호는 표를 찾아봐야 뜻을 알아요.", 4))
o.append(T(96, 870, "“볼펜 상품은 품절이에요”처럼 상품마다 달라지는 내용은 code에 넣지 않고 detail에 적어요.", 30, SUB, attrs=rise(4), weight=400))
d.save("codes", o, "code를 정하는 기준이에요. 401은 세 가지로 나눴어요. 로그인하지 않았으면 로그인 화면을 보여 주고, 만료됐으면 다시 로그인하라고 안내하고, 비밀번호가 틀렸으면 입력 칸에 표시해요. 404 가운데 NO_ADDRESS는 화면 개발자가 주소를 잘못 적었을 때 나와서, 상품이나 주문이 없는 경우와 따로 구분했어요. 이름은 원인을 바로 알 수 있게 적어요. 번호로 적으면 매번 표를 찾아봐야 해요. 화면이 할 일이 같으면 나누지 않아도 돼요. 너무 잘게 나누면 이름이 계속 늘어나서 관리하기 어려워요.")

# =====================================================================================================================
E3 = "3. 오류를 한곳에서 응답으로 바꾸기"
o = d.page("shoperror", E3, "code를 담는 예외 ShopError 만들기")
c = Code(96, 200, 1728, S("project/errors.py", "class ShopError", 4), "errors.py", "py", 30, FOLDER)
o += [c.html(), c.box(1, 0, "HTTPException", INK), c.box(2, 1, " code,", CODE), c.box(2, 3, "self.code = code", CODE)]
o.append(sides(96, 200 + c.h + 56, 1728, [("HTTPException을 상속했어요", "상태 코드, detail, 헤더를 다루는 기능을 그대로 쓰고 code만 추가해요. except HTTPException을 쓴 16강의 채팅 코드도 그대로 동작해요.", INK, 1),
                                          ("쓰는 방법은 HTTPException과 같아요", "raise하면 함수가 끝나요. 응답은 예외 처리기라는 함수에서 만들어요.", CODE, 3)], 44, 34))
o.append(why("super().__init__()을 호출해야 부모 클래스가 상태 코드, detail, 헤더를 저장해요", 3))
d.save("shoperror", o, "오류를 낼 때 code를 함께 적을 수 있게 예외 클래스를 만들어요. 파이썬 과목에서 배운 상속을 써서 HTTPException에 code만 더했어요. 상태 코드와 detail, 헤더를 저장하는 일은 부모 클래스가 해요. 16강의 채팅 코드에는 HTTPException을 except로 받아서 detail을 읽는 부분이 있어요. ShopError는 HTTPException을 상속했기 때문에 이 코드도 고치지 않고 그대로 써요.", part=("p3", "오류를 한곳에서 응답으로 바꾸기"))

o = d.page("raised", E3, "HTTPException을 ShopError로 바꾸기")
c1 = Code(96, 206, 1728, S("start/orders.py", 'if product["soldOut"]', 2, 4), "orders.py · 고치기 전", "py", 28, FOLDER)
c2 = Code(96, 206 + c1.h + 24, 1728, S("project/orders.py", 'if product["soldOut"]', 2, 4), "orders.py · 고친 뒤", "py", 28, FOLDER, attrs=rise(1))
o += [c1.html(), c2.html(), c2.box(2, 1, '"SOLD_OUT"', CODE)]
y = 206 + c1.h + c2.h + 70
t = Term(96, y, 1728, [("cmd", """curl localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": 2}'"""), ("out", body("new_sold"))], 28, "터미널 · 처리기까지 만든 뒤", sid="raised", attrs=rise(3))
n_ = sum(S(f"project/{f}.py").count("ShopError(") for f in ("auth", "products", "orders", "report", "health"))
o += [t.html(), t.box(4, 1, '"code":"SOLD_OUT"', CODE)]
o.append(caption(850, f"다섯 파일에서 {n_}곳을 같은 방법으로 바꿔요. 이름만 정하면 되고 상태 코드와 문구는 그대로예요.", 4))
d.save("raised", o, f"지금까지 HTTPException을 쓰던 곳을 ShopError로 바꿔요. status_code=와 detail=은 지우고, 상태 코드와 문구 사이에 code를 하나 적어요. 상품, 주문, 로그인, 보고서, 상태 확인 파일에서 모두 {n_}곳이에요. 바꾸는 방법은 모두 같고, 오류마다 이름만 정하면 돼요. 원인이 같은 오류에는 같은 이름을 써요. 예를 들어 상품을 찾지 못한 곳은 모두 NO_PRODUCT예요. 아래 응답은 처리기까지 만든 뒤의 결과예요.")

o = d.page("handler", E3, "HTTP 오류의 본문을 예외 처리기 한 곳에서 만들기")
c = Code(96, 196, 1200, S("project/errors.py", "def answer", 5) + "\n\n\n" + S("project/errors.py", "def on_http_error", 6), "errors.py", "py", 24, FOLDER, lh=1.5)
o += [c.html(), c.lsp(1, c.find("def answer"), 5), c.lsp(2, c.find("isinstance"), 2), c.lsp(3, c.find("    else:"), 2), lspot_off(4), c.box(4, c.find("error.headers"), "error.headers", FLD)]
o.append(sides(1340, 206, 484, [("answer", "네 필드를 담아 응답을 만들어요. 모든 처리기에서 불러요.", CODE, 1), ("우리가 낸 오류", "ShopError에 적은 code와 문구를 써요.", CODE, 2), ("FastAPI가 낸 오류", "OURS에서 한국어 문구를 찾아요.", DET, 3), ("헤더도 함께", "빼면 Retry-After가 사라져요.", FLD, 4)], 30, 30))
c3 = Code(96, 196 + c.h + 22, 1200, "app.add_exception_handler(HTTPException, on_http_error)", "main.py", "py", 26, FOLDER)
o.append(c3.html())
d.save("handler", o, "예외 처리기는 정해 둔 종류의 예외가 났을 때 FastAPI가 호출하는 함수예요. 27강에서는 데이터베이스가 꺼졌을 때 503을 보내려고 처리기를 하나 만들었고, 이번에는 HTTP 오류 전체를 처리해요. answer는 네 필드를 담은 본문을 만드는 함수예요. on_http_error에서는 우리가 낸 ShopError면 적어 둔 code를 쓰고, FastAPI가 낸 오류면 상태 코드로 문구를 찾아요. 마지막에 error.headers도 넘겨야 해요. 429의 Retry-After나 401의 WWW-Authenticate가 여기에 들어 있어요. Retry-After가 빠지면 요청을 다시 보내는 프로그램이 얼마나 기다려야 하는지 알 수 없어요. main.py에서는 어떤 예외를 어떤 함수로 처리할지 연결해요.")

o = d.page("starlette", E3, "없는 주소의 404만 바뀌지 않는다면")
t = Term(96, 200, 1728, [("cmd", "curl localhost:8000/products/99"), ("ok", body("half_none")), ("cmd", "curl localhost:8000/product"), ("err", body("half_address"))], 27, "터미널 · from fastapi import HTTPException으로 연결했을 때", sid="starlette")
c = Code(96, 200 + t.h + 26, 1728, "from starlette.exceptions import HTTPException", "main.py · 이 이름으로 바꿔요", "py", 30, FOLDER, attrs=rise(2))
t2 = Term(96, 200 + t.h + c.h + 52, 1728, [("cmd", "curl localhost:8000/product"), ("ok", body("new_address"))], 27, "터미널 · 고친 뒤", sid="starlette", attrs=rise(3))
o += [t.html(), t.box(1, 3, '{"detail":"Not Found"}', BAD), c.html(), c.box(2, 0, "starlette.exceptions", CODE), t2.html(), t2.box(3, 1, '"code":"NO_ADDRESS"', CODE)]
o.append(caption(886, "FastAPI의 HTTPException은 Starlette의 것을 상속했어요. 부모에 연결해야 둘 다 처리돼요.", 4))
d.save("starlette", o, "처리기를 만들 때 자주 겪는 문제예요. 없는 상품은 새 모양으로 바뀌었는데, 없는 주소는 예전 모양 그대로예요. 두 404가 나는 곳이 다르기 때문이에요. 없는 상품의 404는 우리 함수에서 낸 ShopError이고, ShopError는 FastAPI의 HTTPException을 상속했어요. 없는 주소를 요청하면 우리 함수는 실행되지 않고, FastAPI가 바탕으로 쓰는 프레임워크인 Starlette에서 HTTPException이 나요. FastAPI의 HTTPException은 Starlette의 HTTPException을 상속했기 때문에, 부모인 Starlette 쪽에 처리기를 연결하면 둘 다 처리돼요. main.py에서 HTTPException을 가져오는 줄만 바꾸면 되고, errors.py의 ShopError는 그대로 둬요.")

o = d.page("ours", E3, "FastAPI의 영어 안내를 한국어로 바꾸기")
c = Code(96, 200, 1728, S("project/errors.py", "OURS = {", 6), "errors.py", "py", 26, FOLDER)
o += [c.html()]
y = 200 + c.h + 40
o += [T(96, y, "고치기 전", 28, SUB), T(720, y, "고친 뒤", 28, SUB, attrs=rise(1))]
for k, (a_, b_) in enumerate((("old_login", "new_login"), ("old_address", "new_address"), (None, "new_method"))):
    yy = y + 50 + k * 78
    old = body(a_) if a_ else '{"detail":"Method Not Allowed"}'
    j = json.loads(body(b_))
    o += [T(96, yy, e(old), 26, BAD, mono=True), T(720, yy, e(f'"code":"{j["code"]}"  "detail":"{j["detail"]}"'), 26, DET, mono=True, attrs=rise(1)), line(96, yy + 54, 1728)]
o.append(caption(880, "OURS에 없는 상태 코드에는 ERROR라는 이름을 붙이고, 원래 문구를 그대로 보내요.", 2))
d.save("ours", o, "우리가 raise하지 않아도 FastAPI가 보내는 오류가 있어요. 토큰이 없으면 401, 없는 주소면 404, 지원하지 않는 메서드면 405예요. 27강에서 여섯 가지를 봤어요. 이 오류에는 code가 없으니 상태 코드로 우리 문구를 찾아요. OURS에 적어 두면 화면에 영어 안내가 나오지 않아요. OURS에 없는 상태 코드가 오면 ERROR라는 이름과 원래 문구를 보내요. 처리기 안에서 또 오류가 나면 원인을 찾기가 훨씬 어려워지니, 적어 두지 않은 상태 코드가 와도 오류가 나지 않게 했어요.")

# =====================================================================================================================
E4 = "4. 422를 칸마다 한국어로 알려 주기"
o = d.page("wrong", E4, "Pydantic의 오류를 fields로 바꾸기")
c = Code(96, 200, 1728, S("project/errors.py", "def on_wrong_input", 7), "errors.py", "py", 25, FOLDER)
o += [c.html(), c.box(1, c.find("error.errors()"), "error.errors()", INK), c.box(2, c.find('MESSAGES.get'), 'MESSAGES.get(problem["type"]', DET), c.box(3, c.find('problem["loc"][1:]'), 'problem["loc"][1:]', FLD)]
y = 200 + c.h + 36
o += [T(96, y, "받은 오류", 28, SUB), T(96, y + 44, e('"type": "greater_than_equal", "loc": ["body", "qty"], "input": 0, "ctx": {"ge": 1}'), 27, INK, mono=True, weight=400),
      T(96, y + 110, "보낼 오류", 28, SUB, attrs=rise(4)), T(96, y + 154, e('"name": "qty", "message": "1 이상으로 적어 주세요"'), 27, FLD, mono=True, attrs=rise(4))]
o.append(caption(850, "고객이 적은 비밀번호나 주소가 응답에 남지 않도록 input은 옮기지 않아요.", 5))
d.save("wrong", o, "요청의 값이 틀리면 FastAPI가 RequestValidationError라는 예외를 내요. 이 예외의 errors 메서드에는 틀린 칸이 하나씩 들어 있어요. type에는 어긴 규칙의 이름, loc에는 칸의 위치, ctx에는 규칙에 적은 숫자가 있어요. loc의 첫 값은 본문인지 주소인지를 뜻해서 빼고, 나머지를 점으로 이어 칸의 이름을 만들어요. 문구는 type으로 찾고, 문구 안의 중괄호 자리에 ctx의 숫자를 넣어요. 고객이 보낸 값인 input은 일부러 옮기지 않았어요. main.py에서 RequestValidationError에 이 함수를 연결해요.", part=("p4", "422를 칸마다 한국어로 알려 주기"))

o = d.page("messages", E4, "규칙 이름마다 문구를 하나씩 적어 둬요")
c = Code(96, 200, 960, S("project/errors.py", "MESSAGES = {", 8), "errors.py", "py", 26, FOLDER)
o += [c.html(), c.box(2, c.find('"{ge} 이상'), "{ge}", FLD)]
o.append(sides(1110, 214, 714, [("규칙이 같으면 문구도 같아요", "수량과 페이지 크기가 모두 “1 이상으로 적어 주세요”를 써요. 칸이 늘어도 문구를 새로 쓰지 않아요.", DET, 1), ("숫자는 모델에서 가져와요", "모델의 ge=1을 ge=5로 바꾸면 안내도 “5 이상”으로 바뀌어요.", FLD, 2)], 40, 32))
t = Term(96, 200 + c.h + 30, 1728, [("cmd", """curl localhost:8000/products -H "Authorization: Bearer $BOSS" --json '{"price": 0}'"""), ("out", body("new_two"))], 26, "터미널 · 두 칸이 틀렸을 때", sid="messages", attrs=rise(3))
o += [t.html(), t.box(4, t.find('"name":"name"'), '"name":"name"', FLD)]
o.append(caption(890, "틀린 칸을 한꺼번에 알려 줘서, 고객이 하나 고치고 또 거절당하는 일이 줄어요.", 5))
d.save("messages", o, "문구는 규칙의 이름으로 찾아요. 규칙이 같으면 어느 칸이든 같은 문구를 써서, 칸이 늘어날 때마다 문구를 새로 쓰지 않아도 돼요. 중괄호 안의 ge는 모델에 적은 숫자로 바뀌어요. 모델에서 최소 수량을 5로 바꾸면 안내도 5 이상으로 바뀌어요. 아래는 상품 이름을 빼고 가격을 0으로 보낸 요청이고, 틀린 칸 두 개가 응답 하나에 모두 들어 있어요. MESSAGES에 없는 규칙이면 “값을 확인해 주세요”라는 문구가 나와요. 규칙의 이름은 Pydantic 문서의 오류 목록에 있으니, 필요한 것부터 찾아서 추가해요.")

o = d.page("noecho", E4, "고친 응답에는 비밀번호가 없어요")
t = Term(96, 200, 1728, [("cmd", """curl localhost:8000/users --json '{"name": "bada", "password": "sea-1"}'"""), ("out", body("new_password"))], 28, "터미널 · " + FOLDER, sid="noecho")
assert "sea-1" not in body("new_password")
c = Code(96, 200 + t.h + 26, 1728, S("project/test_errors.py", "def test_password_does_not_come_back", 4), "test_errors.py", "py", 27, FOLDER, attrs=rise(2))
o += [t.html(), t.box(1, t.find('"message":'), '"message":', FLD), c.html(), c.box(3, 3, '"sea-1" not in res.text', DET)]
o.append(sides(96, 200 + t.h + c.h + 76, 1728, [("테스트에서는 응답 전체를 확인해요", "input이라는 이름만 확인하면 다른 필드에 담긴 비밀번호를 놓쳐요. 보낸 값이 응답 어디에도 없어야 해요.", DET, 4)], 40, 34))
d.save("noecho", o, "응답에 비밀번호가 들어 있던 요청을 다시 보냈어요. password 칸에 여덟 글자 이상 적으라는 안내만 있고, 고객이 적은 값은 없어요. 나중에 누군가 처리기를 고치다가 받은 값을 다시 넣을 수 있으니 테스트를 추가해요. 테스트에서는 input 필드가 있는지 보는 대신, 보낸 비밀번호가 응답 전체에 없는지 확인해요. 그러면 이름이 다른 필드에 비밀번호가 들어가도 테스트가 실패해요.")

# =====================================================================================================================
E5 = "5. 문의 번호로 기록 찾기"
o = d.page("number", E5, "모든 오류에 같은 문의 번호 넣기")
c = Code(96, 200, 1728, S("project/logs.py", "async def write_log", 11), "logs.py", "py", 26, FOLDER)
o += [c.html(), c.box(1, 2, "request.state.number = number", NUM), c.box(2, c.find("answer(request, 500"), 'answer(request, 500, "SERVER_ERROR", detail)', CODE)]
o.append(sides(96, 200 + c.h + 40, 1728, [("request.state에는 요청 하나를 처리하는 동안 쓸 값을 넣어요", "미들웨어에서 번호를 넣어 두면 answer에서 같은 번호를 꺼내 써요. 다른 요청의 번호와 섞이지 않아요.", NUM, 1),
                                          ("예상하지 못한 오류도 모양이 같아요", "코드의 버그로 난 500도 answer로 만들어요. 고객에게는 이유 대신 번호만 알려 줘요.", CODE, 2)], 36, 33))
d.save("number", o, "문의 번호는 19강의 미들웨어에서 요청마다 하나씩 만들었어요. 지금까지는 500일 때 문구 안에만 넣었고, 이제 모든 오류의 requestId에 넣어요. 번호는 미들웨어에서 만들고 예외 처리기에서 쓰기 때문에, 두 함수 사이에 값을 전할 방법이 필요해요. request.state에 넣어 두면 같은 요청을 처리하는 코드 어디서든 꺼내 쓸 수 있어요. 28강에서 본 BASE는 모든 요청이 함께 썼지만, request.state는 요청마다 따로 있어서 다른 고객의 번호와 섞이지 않아요. 코드의 버그로 난 오류도 같은 answer 함수로 응답을 만들어요.", part=("p5", "문의 번호로 기록 찾기"))

o = d.page("trace", E5, "고객이 알려 준 번호로 원인을 찾아요")
nb = json.loads(body("new_bug"))["requestId"]
LG = out_lines(HERE, "bug_log")
assert nb in LG[0] and nb in LG[1]
o += [T(96, 206, "고객이 받은 응답", 30, SUB)]
t = Term(96, 252, 1728, [("out", body("new_bug"))], 27, "터미널 · 일부러 버그를 넣은 서버", sid="trace")
o += [t.html(), t.box(1, 0, f'"requestId":"{nb}"', NUM)]
y = 252 + t.h + 40
o.append(T(96, y, "서버의 기록", 30, SUB, attrs=rise(2)))
t2 = Term(96, y + 46, 1728, [("err", LG[0]), ("dim", "…"), ("err", out_lines(HERE, "bug_error")[0]), ("out", LG[1])], 27, "터미널 · 서버를 켠 창", sid="trace", attrs=rise(2))
o += [t2.html(), t2.box(3, 0, nb, NUM), t2.box(3, 3, nb, NUM), t2.box(4, 2, "ZeroDivisionError", BAD)]
o.append(sides(96, y + 46 + t2.h + 50, 1728, [("고객에게 보내는 응답에는 원인을 적지 않아요", "ZeroDivisionError나 SQL 문장은 고객에게 도움이 되지 않고, 공격하려는 사람에게는 단서가 돼요.", BAD, 5)], 40, 34))
d.save("trace", o, "상품 조회 함수에 일부러 0으로 나누는 버그를 넣고 요청을 보냈어요. 고객은 잠시 뒤에 다시 해 달라는 안내와 문의 번호를 받아요. 고객이 이 번호를 상담 직원에게 알려 주면, 개발자는 서버 기록에서 같은 번호를 검색해요. 번호가 있는 줄 아래에 오류가 난 위치와 ZeroDivisionError가 나오고, 어느 주소에서 몇 밀리초 만에 났는지도 적혀 있어요. 응답에는 이런 원인을 적지 않아요. 어떤 데이터베이스를 쓰는지, 테이블 이름이 무엇인지 드러나면 공격에 쓰일 수 있어요. 그림에서는 기록의 가운데를 점으로 줄였어요.")

# =====================================================================================================================
E6 = "6. 화면과 문서 맞추기"
o = d.page("front", E6, "화면은 code를 보고 할 일을 정해요")
H = S("project/shop.html").split("\n")
i0 = next(k for k, l in enumerate(H) if 'if (problem.code === "NO_BODY")' in l)
FR = "\n".join(l[4:] for l in H[i0:i0 + 10])
c = Code(96, 200, 1140, H[next(k for k, l in enumerate(H) if "const problem = await" in l)][4:] + "\n…\n" + FR, "shop.html · failed 함수", "js", 23.5, FOLDER, lh=1.5)
o += [c.html(), c.box(1, c.find('"SOLD_OUT"'), '"SOLD_OUT"', CODE), c.box(2, c.find("problem.fields.find"), "problem.fields.find", FLD), c.box(3, 0, ".catch", BAD)]
o.append(sides(1290, 214, 534, [("SOLD_OUT", "상품 목록을 새로 받아요.", CODE, 1), ("WRONG_INPUT", "틀린 칸이 수량이면 안내를 이어 붙여요.", FLD, 2), ("본문이 JSON이 아닐 때", "nginx가 보낸 502는 HTML이에요. 안내를 따로 보여 줘요.", BAD, 3)], 36, 31))
o.append(caption(886, "처음 보는 code면 마지막 줄에서 detail을 보여 줘요. 서버에 code를 추가해도 안내가 나와요.", 4))
d.save("front", o, "화면 코드를 새 형식에 맞게 고쳐요. 응답 본문을 problem으로 받아서 code를 비교해요. SOLD_OUT이면 상품 목록을 새로 받고, WRONG_INPUT이면 fields에서 수량 칸을 찾아 안내를 만들어요. 안내 앞에 “수량을”을 붙이면 “수량을 1 이상으로 적어 주세요”가 돼요. 맨 위의 catch는 본문이 JSON이 아닐 때 실행돼요. FastAPI 앞에 둔 nginx가 502를 보내면 본문이 HTML이라 json 메서드에서 오류가 나요. 이때는 code를 NO_BODY로 정하고, 잠시 뒤에 다시 해 달라고 안내해요. 401과 503은 27강에서 만든 그대로 상태 코드로 처리해서 가운데를 점으로 줄였어요.", part=("p6", "화면과 문서 맞추기"))

o = d.page("after", E6, "고친 뒤에는 고칠 칸을 알려 줘요")
o.append(screen(96, 210, 840, "스프링노트 4500원", "0", SS["qty"]["says"][0], BAD))
o.append(screen(984, 210, 840, "스프링노트 4500원", "0", SP["qty"]["says"][0], DET, rise(1)))
o += [T(96, 540, "고치기 전", 34, SUB), T(984, 540, "고친 뒤", 34, DET, attrs=rise(1))]
assert SP["qty"]["says"][0] == "수량을 1 이상으로 적어 주세요" and SP["sold_out"]["says"] == SS["sold_out"]["says"]
o.append(sides(96, 640, 1728, [("품절 안내는 그대로예요", "“" + SP["sold_out"]["says"][0] + "”가 고치기 전과 똑같이 나와요. 이제 상태 코드 409 대신 code로 품절을 구분해요.", CODE, 2)], 40, 34))
o.append(caption(850, "출고 화면과 채팅 화면은 고치지 않았어요. 두 화면이 읽는 detail이 그대로 있어서 안내가 전과 같이 나와요.", 3))
d.save("after", o, "고친 화면에서 같은 주문을 다시 보냈어요. 수량에 0을 적으면 이제 수량을 1 이상으로 적어 달라는 안내가 나와요. 문구의 1은 서버의 모델에서 온 숫자라서, 나중에 최소 수량을 바꿔도 화면을 고치지 않아도 돼요. 품절 안내는 고치기 전과 똑같아요. 출고 화면과 채팅 화면은 고치지 않았는데, 둘 다 detail만 읽기 때문에 전과 똑같이 동작해요. 그림의 문구는 shop.html을 실제 서버에 연결하고 jsdom으로 실행해서 확인했어요.")

o = d.page("docs", E6, "/docs에 남아 있는 예전 422 바꾸기")
c = Code(96, 200, 1728, S("project/main.py", "app = FastAPI(", 4), "main.py", "py", 28, FOLDER)
o += [c.html(), c.box(2, 2, '"4XX": {"model": ErrorBody', CODE)]
y = 200 + c.h + 46
import ast  # noqa: E402
B0, B1 = (ast.literal_eval(out_lines(HERE, n)[1]) for n in ("docs_half", "docs_new"))
assert B0 == ["201", "409", "422"] and B1 == ["201", "4XX", "409"]
for k, (h, rows_, col) in enumerate((("적기 전", [("201", "Order"), ("409", "그사이 품절된 상품"), ("422", "HTTPValidationError · 예전 모양")], BAD), ("적은 뒤", [("201", "Order"), ("409", "그사이 품절된 상품"), ("4XX", "ErrorBody · code, detail, requestId, fields")], DET))):
    x = 96 + k * 884
    o.append(T(x, y, h + " · POST /orders", 32, SUB, attrs=rise(1 + k)))
    for j, (n, t_) in enumerate(rows_):
        yy = y + 62 + j * 88
        hot = j == 2
        o += [plate(x, yy, 120, 60, HUE[n[0]], None, 10, rise(1 + k), cell(n, 34, "#FFFFFF", True)), T(x + 146, yy + 10, t_, 28, col if hot else INK, attrs=rise(1 + k), weight=700 if hot else 400)]
o.append(caption(850, "처리기는 실제 응답에만 적용돼요. 문서의 모양은 responses에 적은 모델로 정해요.", 3))
o.append(why("4XX라고 적으면 4로 시작하는 모든 상태 코드에 적용되고, FastAPI가 422를 따로 추가하지 않아요", 3))
d.save("docs", o, "응답은 바뀌었는데 문서에는 예전 422가 그대로 나와요. 화면 개발자는 문서를 보고 코드를 쓰니, 문서가 틀리면 새로 만드는 화면에 object Object가 다시 나올 수 있어요. 처리기가 무엇을 보내는지 FastAPI는 알 수 없어서, FastAPI를 만들 때 responses에 직접 적어요. 4XX는 4로 시작하는 모든 상태 코드라는 뜻이에요. 이 한 줄을 적으면 모든 주소의 문서에 ErrorBody 모델이 나오고, 기본 422는 빠져요. 27강에서 적은 409의 설명은 그대로 남아요. 그림은 실제 openapi.json의 내용을 옮겨 그렸어요.")

o = d.page("tests", E6, "오류 다섯 가지의 모양을 한 테스트로 확인해요")
c = Code(96, 200, 1728, S("project/test_errors.py", "@pytest.mark.parametrize", 19), "test_errors.py", "py", 22.5, FOLDER, lh=1.45)
o += [c.html(), c.band(1, 3, 7, CODE), c.band(2, 14, 16, NUM)]
ok = next(l for l in out_lines(HERE, "test_project") if " passed" in l).strip("= ").split(" in ")[0]
o.append(caption(200 + c.h + 30, f"새 테스트까지 모두 {ok}예요. 새 주소를 만들면 이 목록에 한 줄을 추가해요.", 3))
d.save("tests", o, f"오류의 모양을 확인하는 테스트예요. 없는 상품, 없는 주소, 지원하지 않는 메서드, 로그인하지 않은 요청, 숫자가 아닌 상품 번호까지 다섯 가지 요청을 보내요. 서로 다른 곳에서 나는 오류를 골랐어요. 모두 code가 있고, detail이 글자이고, requestId가 응답 헤더의 번호와 같은지 확인해요. 처리기를 연결할 때 Starlette 대신 FastAPI의 HTTPException을 쓰면 둘째 줄과 셋째 줄이 실패해요. 전체 테스트는 {ok}예요.")

o = d.page("traps", E6, "오류 응답을 만들 때 자주 하는 실수")
TR = [("실패에 200을 보내요", "본문에 code가 있어도 상태 코드는 상황에 맞게 보내요. 재시도 프로그램은 상태 코드만 봐요."), ("오류 이름을 그대로 보여 줘요", "SOLD_OUT은 프로그램이 읽는 이름이에요. 고객에게는 detail을 보여 줘요."),
      ("error.headers를 빠뜨려요", "빠뜨리면 로그인 제한 429의 Retry-After가 사라져요. answer에 함께 넘겨요."), ("except Exception으로 모두 잡아요", "버그까지 400으로 바꾸면 원인을 찾을 수 없어요. 모르는 오류는 500으로 보내고 기록을 남겨요.")]
for k, (h, b_) in enumerate(TR):
    y = 214 + k * 164
    o += [T(96, y, str(k + 1), 44, BAD, mono=True, attrs=rise(1 + k)), T(170, y, h, 38, INK, attrs=rise(1 + k)), T(170, y + 58, b_, 32, DET, 1650, attrs=rise(1 + k), weight=400), line(96, y + 136, 1728)]
d.save("traps", o, "오류 응답을 만들 때 자주 하는 실수를 네 가지 모았어요. 본문에 code가 있으니 상태 코드는 200이어도 된다고 생각하기 쉬운데, 그러면 29강에서 본 것처럼 다른 프로그램이 성공으로 처리해요. code를 화면에 그대로 보여 주면 고객이 이해하지 못해요. 처리기에서 헤더를 넘기지 않으면 Retry-After가 사라져요. 모든 예외를 잡아 400으로 바꾸면 우리 코드의 버그가 고객의 실수처럼 보여요. 예상하지 못한 오류는 500으로 보내고 기록을 남겨야 원인을 찾아 고칠 수 있어요.")

d.trouble([("[object Object]", "화면이 객체나 리스트를 글자로 보여 줬어요", "detail이 문장인지, 처리기를 연결했는지 확인해요"), ('{"detail":"Not Found"}', "FastAPI의 HTTPException에 연결했어요", "starlette.exceptions에서 가져와요"),
           ("'State' object has no attribute 'number'", "번호를 넣기 전에 answer를 불렀어요", "write_log 첫머리에서 request.state에 넣어요"), ("KeyError: 'ge'", "ctx에 없는 이름을 문구에 적었어요", "오류의 ctx를 출력해서 이름을 확인해요"),
           ("circular import", "errors.py에서 logs.py를 가져왔어요", "logs.py가 errors.py를 가져오게 해요"), ("/docs에 HTTPValidationError가 나와요", "responses에 4XX를 적지 않았어요", "FastAPI(…)에 responses를 적어요"), ("Retry-After가 없어요", "headers를 넘기지 않았어요", "answer에 error.headers를 넘겨요")],
          "막힐 때 보는 표예요. 처리기 안에서 난 오류는 서버를 켠 터미널에 나와요. 처리기를 고친 뒤에는 정상 요청과 틀린 요청, 없는 주소를 하나씩 보내서 모양이 같은지 확인해요. circular import 오류는 두 파일이 서로를 import할 때 나요.")
d.recap([("오류에 이름을 붙일 때", "ShopError", '409, "SOLD_OUT", "…"', CODE), ("HTTP 오류를 한곳에서 바꿀 때", "on_http_error", "Starlette의 HTTPException에 연결", INK), ("틀린 칸을 알려 줄 때", "on_wrong_input", "RequestValidationError, fields", FLD), ("기록을 찾을 때", "request.state", "requestId와 X-Request-ID", NUM), ("문서를 맞출 때", '"4XX"', 'responses={"4XX": {"model": ErrorBody}}', DET)],
        "31강에서는 요청 모델에 규칙을 적어요. qty를 Qty로 잘못 적으면 5개를 주문해도 1개로 저장되는 문제를 막아요.",
        "오늘 배운 것을 언제 쓰는지 정리한 표예요. 오류를 낼 때는 ShopError에 이름을 적고, 응답은 처리기에서 만들어요. 문의 번호는 request.state로 전하고, 문서에는 4XX로 새 모양을 적어요. 다음 강의에서는 요청 모델에 규칙을 더 적어서 틀린 요청을 막아요. 이때도 오늘 만든 fields에 안내를 담아 보내요.")
d.cheatsheet("오류 응답의 모양을 하나로 맞추기", ("응답의 필드", CODE, [("code", "프로그램이 비교하는 이름. 바꾸지 않아요"), ("detail", "고객이 읽는 문장. 다듬어도 돼요"), ("requestId", "서버 기록에서 요청을 찾는 번호"), ("fields", "틀린 칸과 고칠 방법. 422에만 있어요"), ("상태 코드", "27강에서 정한 대로 본문과 함께 보내요")]),
             ("코드", DET, [("class ShopError(HTTPException)", "code를 담는 예외"), ("add_exception_handler", "예외에 처리기 연결하기"), ("starlette.exceptions", "없는 주소의 404까지 처리"), ("RequestValidationError", "틀린 요청에서 나는 예외"), ("request.state", "한 요청 안에서 값 전하기"), ('responses={"4XX": …}', "문서에 새 모양 적기")]),
             "한 장 요약이에요. 왼쪽은 오류 응답에 담는 필드이고, 오른쪽은 그 응답을 만드는 코드예요. 새 오류를 추가할 때는 왼쪽의 필드가 빠짐없이 들어가는지 확인해요. fields는 입력이 틀렸을 때만 있어요.", kw=(230, 440))
d.finish(ORDER, [("shapes", BAD, "오류마다 모양이 다른 응답", "objobj", "password"), ("braces", CODE, "오류 응답의 형식 정하기", "body", "codes"), ("funnel", INK, "오류를 한곳에서 응답으로 바꾸기", "shoperror", "ours"),
                 ("list-checks", FLD, "422를 칸마다 한국어로 알려 주기", "wrong", "noecho"), ("hash", NUM, "문의 번호로 기록 찾기", "number", "trace"), ("monitor-check", DET, "화면과 문서 맞추기", "front", "traps")],
         "오늘은 여섯 파트로 진행해요. 먼저 오류마다 응답의 모양이 달라서 화면에 object Object라는 글자가 나오는 문제를 확인해요. 그다음 응답에 담을 네 필드를 정하고, 예외 처리기에서 모든 오류를 그 모양으로 바꿔요. 네 번째 파트에서는 틀린 칸마다 한국어 안내를 만들고, 다섯 번째 파트에서는 문의 번호로 서버 기록을 찾아요. 마지막에는 화면과 문서, 테스트를 새 형식에 맞춰요.")
