"""Generates every slide of "리소스, 프롬프트, HTTP" (도구 호출과 MCP 4강) and slides/deck.json.

Story: lesson 3's server only had tools, which the model picks. Part 1 sets the three things a server offers beside
who picks each, and the picture of today: one server, three kinds, two ways to reach it. Part 2 adds two resources
(products://today and the template orders://{order_id}), reads them, fails on A9 and draws what "the app picks" means.
Part 3 adds the review_reply prompt, gets it with and without its required argument, and draws "a person picks".
Part 4 opens the same server over Streamable HTTP: the start log, a client that takes a URL, one curl POST and a header
that disagrees with the body. Part 5 runs two servers: an order placed on 8000 is found on 8001, and the same test
fails when orders live in memory. Part 6 compares stdio and HTTP and reads two errors. Part 7 is company use.

Every output is real: tools/gen_responses.py (README, 156-01..04) and tools/gen_slides_extra.py (156-05..09) ran mcp
2.4.0 with uvicorn on 127.0.0.1:8000 and 8001 and stopped the servers afterwards. 156-09 runs a copy of the server that
keeps orders in a variable, in a temporary folder. No model is called. Pages that are drawings say so in the notes.

Colors, the same in all five decks of 도구 호출과 MCP: user question and prompts orange (OR), model teal (TEAL), tool
call purple (PUR), tool result, resources and the server green (GR), description and schema slate (SLATE), JSON-RPC
messages, HTTP and the client blue (BL), errors red (RED), settings, headers and permissions magenta (MAG).

Stageshow principles (SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the code, the terminal or one diagram; labels are leader tags on the real words
2. who picks is shown by where the arrow starts (the model, the app, a person), one relationship per drawing
3. a comparison changes one thing (a file and a variable behind the same two servers, a header that matches and not)
4. say it once: the caption carries what the picture does not, the notes carry the rest
5. real strings only where the story is; the long curl answer keeps its escapes and the notes explain them
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403


_out_rows = out_rows


def out_rows(text, kind="out", keep=None):
    """llmdeck.out_rows, but a line that says "isError": false is a success, so it keeps its color instead of red."""
    return [(kind if k == "err" and ('"isError": false' in t or '"isError":false' in t) else k, t) for k, t in _out_rows(text, kind, keep)]

d = Deck(sys.argv[1], "리소스, 프롬프트, HTTP", subject="도구 호출과 MCP", n=4)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, CALL, RES, DESC, RPC, ERR, SET = OR, TEAL, PUR, GR, SLATE, BL, RED, MAG
SRV, PR = GR, OR


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


SV = src("shop_server.py").split("\n")
HC = src("http_client.py").split("\n")


def L(lines, a, b):
    return "\n".join(lines[a - 1:b])


def side(c, order, i, text, color, x=None, w=None, size=26):
    return tag(x or (c.x + c.w + 28), c.y(i), e(text), color, order, size, w=w)


def line(order, x1, y1, x2, y2, color, width=4, dash=False):
    da = ' stroke-dasharray="10 8"' if dash else ""
    return (f'<svg{fade(order) if order else ""} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<path{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linecap="round"/></svg>')


O1 = O("156-01").split("\n")

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (t_, c_) in enumerate((("도구", "#C4B2FF"), ("리소스", "#7EE787"), ("프롬프트", "#F2B66D"))):
    art.append(p(f"position:absolute;left:1120px;top:{250 + k * 96}px;width:240px;padding:10px 0;text-align:center;border-radius:12px;background:#252C3A;border:3px solid {c_};"
                 f"font-size:30px;font-weight:700;color:{c_}", t_, rise(1) + DELAY(k * 100)))
art.append(p(f"position:absolute;left:1440px;top:298px;padding:10px 20px;border-radius:12px;background:#252C3A;border:3px solid #8FB3FF;"
             f"font-family:{MONO};font-size:26px;font-weight:700;color:#8FB3FF;white-space:nowrap", "stdio", rise(2)))
art.append(p(f"position:absolute;left:1440px;top:394px;padding:10px 20px;border-radius:12px;background:#252C3A;border:3px solid #8FB3FF;"
             f"font-family:{MONO};font-size:26px;font-weight:700;color:#8FB3FF;white-space:nowrap", "http://…/mcp", rise(3)))
d.cover(["리소스, 프롬프트,", "HTTP"], ["혼자 쓰던 MCP 서버를", "팀이 함께 쓰게 바꾸기"], art,
        "3강에서 만든 서버는 내 컴퓨터에서만 쓸 수 있고, 제공하는 것도 도구뿐이었어요. 상담팀이 함께 쓰려면 컴퓨터마다 설치해야 하고 주문도 따로 저장돼요. 오늘은 앱이 골라 읽는 리소스와 사람이 골라 쓰는 프롬프트를 추가하고, 서버를 HTTP로 열어 주소로 접속하게 바꿔요. 마지막에는 서버를 두 대 켜서, 주문을 받지 않은 서버에서도 그 주문을 찾을 수 있는지 확인해요. 오늘도 모델은 실행하지 않아요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
rr = [[f'<b style="color:{CALL}">도구</b>', "모델", "place_order, find_order", "tools/list, tools/call"],
      [f'<b style="color:{RES}">리소스</b>', "앱", "products://today, orders://A1", "resources/list, resources/read"],
      [f'<b style="color:{PR}">프롬프트</b>', "사람", "review_reply", "prompts/list, prompts/get"]]
o = d.page("three", "1. 들어가기", "도구는 모델이, 리소스는 앱이, 프롬프트는 사람이 골라요")
o.append(table(96, 220, 1728, [("서버가 제공하는 것", 340), ("고르는 쪽", 200), ("쇼핑몰 서버에서", 590), ("클라이언트가 보내는 요청", 598)], rr, fs=30, rowh=150,
               colors={(0, 1): A, (1, 1): SRV, (2, 1): PR}, mono_cols=(2, 3), attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rr, 150) + 60, "주문 화면을 연 앱은 어떤 주문인지 이미 알아서, 모델이 고를 필요가 없어요.", 2))
d.save("three", o, "MCP 서버가 제공하는 것은 세 가지이고, 언제 쓸지를 정하는 쪽이 서로 달라요. 3강까지 만든 도구는 모델이 질문을 읽고 호출할지 정해요. 리소스는 앱이 골라요. 상담원이 주문 화면을 열었다면 앱은 어떤 주문인지 이미 알고 있으니, 모델이 고르기를 기다리지 않고 주문 내용을 바로 보내면 돼요. 프롬프트는 사람이 골라요. 리뷰 답글처럼 자주 쓰는 요청문을 등록해 두고 필요할 때 골라 써요. 표의 마지막 열은 클라이언트가 보내는 요청의 이름이에요. 셋 다 목록을 먼저 받고, 그중 하나를 골라 사용해요.", part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "리소스와 프롬프트를 추가하고 HTTP로도 열어요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:300px;width:560px;height:420px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {SRV}"></div>')
o.append(p(f"position:absolute;left:136px;top:322px;font-family:{MONO};font-size:34px;font-weight:700;color:{SRV}", "shop_server.py", rise(1)))
for k, (t_, s_, c_) in enumerate((("도구 4개", "3강 그대로", CALL), ("리소스 2개", "products://today, orders://{order_id}", RES), ("프롬프트 1개", "review_reply", PR))):
    o.append(p(f"position:absolute;left:136px;top:{410 + k * 100}px;width:500px;font-size:30px;font-weight:700;line-height:1.3;color:{c_}",
               e(t_) + f'<br><span style="font-family:{MONO};font-size:21px;font-weight:400;color:{SUB}">{e(s_)}</span>', rise(2 if k else 1) + DELAY(k * 90)))
o.append(nbox(1264, 260, 560, 170, "stdio", RPC, "호스트가 서버를 켜고 꺼요 (2·3강)", order=3, fs=34))
o.append(nbox(1264, 590, 560, 170, "Streamable HTTP", RPC, "켜 둔 서버에 주소로 접속해요", order=4, fs=34))
o.append(arrow(664, 420, 1256, 345, RPC, 3, 4, 14))
o.append(arrow(664, 600, 1256, 675, RPC, 4, 4, 14))
o.append(label(960, 706, "http://127.0.0.1:8000/mcp", RPC, 4, size=24))
o.append(caption(820, "같은 파일을 쓰고, 실행할 때 --http를 붙이면 HTTP로 열려요.", 5))
d.save("big", o, "오늘 만들 서버예요. src/shop_server.py는 3강의 서버에 리소스 두 개와 프롬프트 한 개, HTTP로 여는 코드를 추가한 파일이에요. 도구 네 개는 그대로예요. 지금까지는 호스트가 서버를 직접 켜는 stdio로 썼어요. 이 방식에서는 서버를 켠 호스트 하나만 접속해요. 오늘은 같은 파일을 --http를 붙여 켜 두고, 클라이언트가 주소로 접속하게 해요. 그러면 여러 사람이 서버 하나를 함께 쓸 수 있어요. 2파트와 3파트의 내용은 어느 방식으로 접속해도 똑같이 동작해요.")

# =====================================================================================================================
# part 2: 리소스
# =====================================================================================================================
o = d.page("res_code", "2. 리소스", "@mcp.resource에 적은 주소로 자료를 읽어요")
c = Code(96, 196, 1728, L(SV, 70, 82), title="shop_server.py", fs=26, sid="res_code")
o.append(c.html())
o.append(c.mark(1, 0, '"products://today"', RES))
o.append(c.tag(1, 0, "정해진 주소", RES))
o.append(c.mark(2, 6, '"orders://{order_id}"', RES))
o.append(c.mark(2, 7, "order_id: str", RES))
o.append(c.tag(2, 6, "빈자리가 있는 주소", RES))
o.append(c.mark(3, 11, "raise ResourceNotFoundError", ERR))
o.append(c.mark(4, 0, 'mime_type="application/json"', SET))
o.append(caption(196 + c.h + 40, "products://와 orders://는 우리가 지은 이름이라서 인터넷에 접속하지 않아요.", 5))
o.append(why("모델이 도구를 호출하지 않아도, 앱이 필요한 자료를 빠짐없이 보낼 수 있어요", 5))
d.save("res_code", o, "리소스도 함수 위에 데코레이터를 붙여 만들어요. 도구와 달리 주소를 적어요. products://today는 주소가 정해진 리소스이고, 읽으면 오늘 파는 상품과 가격을 JSON으로 반환해요. orders://{order_id}에는 빈자리가 있어요. 이 자리에 들어온 값이 함수의 order_id 인자로 들어가요. 이렇게 빈자리가 있는 주소를 리소스 템플릿이라고 해요. 없는 주문이면 ResourceNotFoundError를 내고, 서버는 계속 실행돼요. mime_type에는 내용이 JSON이라고 적어요. 리소스는 읽기만 하고 데이터를 바꾸지 않아요.", part=("p2", "리소스"))

o = d.page("res_list", "2. 리소스", "리소스와 템플릿은 목록을 따로 받아요")
code = L(HC, 14, 19)
c = Code(96, 196, 1728, code, title="http_client.py", fs=26, sid="res_list")
o.append(c.html())
o.append(c.mark(1, 0, "list_resources()", RES))
o.append(c.mark(2, 2, "list_resource_templates()", RES))
o.append(c.mark(3, 4, 'read_resource("products://today")', RES))
rows = out_rows("\n".join(O1[1:5]))
t = Term(96, 196 + c.h + 30, 1728, rows, fs=28, title="출력에서", sid="res_list")
o.append(t.html())
o.append(t.mark(1, 1, "products://today", RES))
o.append(t.mark(2, 2, "orders://{order_id}", RES))
o.append(t.mark(3, 3, '{"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}', RES))
o.append(caption(196 + c.h + 30 + t.h + 40, "앱은 읽은 글을 모델에게 보낼 메시지에 붙여요.", 4))
d.save("res_list", o, "src/http_client.py에서 리소스를 읽는 부분이에요. list_resources는 주소가 정해진 리소스의 목록을, list_resource_templates는 템플릿의 목록을 받아요. 템플릿은 빈자리를 채우기 전에는 읽을 수 없어서 목록이 나뉘어 있어요. 주소 옆의 설명은 함수의 docstring에서 왔어요. read_resource에 주소를 넣으면 내용을 받아요. products://today에는 상품 세 개와 가격이 들어 있어요. 이 강의의 출력은 mcp 2.4.0으로 실행한 결과예요.")

o = d.page("template", "2. 리소스", "빈자리에 A1을 넣으면 A1 주문을 읽어요")
y0 = 260
o.append(chip(96, y0, "orders://{order_id}", RES, rise(1), fs=40))
o.append(arrow(640, y0 + 40, 800, y0 + 40, RES, 2, 5, 16, wipe=True))
o.append(chip(820, y0, "orders://A1", RES, rise(2), fs=40))
o.append(label(720, y0 - 20, "A1 넣기", RES, 2, size=24))
o.append(arrow(971, y0 + 84, 971, y0 + 190, RES, 3, 5, 16, wipe=True))
o.append(chip(820, y0 + 200, 'order_detail(order_id="A1")', CALL, rise(3), fs=34))
rows = [("out", O1[5]), ("ai", O1[6])]
t = Term(96, y0 + 360, 1728, rows, fs=34, title="출력에서 · 주문하고 받은 번호로 읽었어요", sid="template")
o.append(t.html())
o.append(t.mark(4, 1, "orders://A1", RES))
o.append(t.mark(4, 1, '"total": 9000', RES))
d.save("template", o, "템플릿이 함수의 인자로 이어지는 순서를 봐요. 빈자리에 A1을 넣어 orders://A1을 읽으면, 서버는 주소에서 A1을 꺼내 order_detail의 order_id 인자에 넣고 함수를 실행해요. 함수를 하나만 만들어도 주문마다 주소가 생겨요. http_client.py는 먼저 스프링노트 두 개를 주문해서 A1을 받고, 그 번호로 주소를 만들어 읽었어요. 결과는 orders.json에 저장된 주문과 같아요.")

o5 = O("156-05").split("\n")
o = d.page("res_missing", "2. 리소스", "없는 주문을 읽으면 앱이 MCPError를 받아요")
c = Code(96, 196, 1728, "await client.read_resource(\"orders://A9\")", title="클라이언트 코드", fs=30, sid="res_missing")
o.append(c.html())
t = Term(96, 196 + c.h + 30, 1728, out_rows(o5[0]), fs=30, title="출력", sid="res_missing")
o.append(t.html())
o.append(t.box(1, 0, "MCPError", ERR))
o.append(t.mark(2, 0, "A9 주문이 없어요.", ERR))
cy = 196 + c.h + 30 + t.h + 60
rr = [["도구가 실패했을 때", "isError가 true인 결과 (3강)", "모델이 이유를 읽고 다시 요청해요"],
      ["없는 리소스를 읽었을 때", "JSON-RPC 오류, 파이썬에서는 MCPError", "앱이 try로 처리해요"]]
o.append(table(96, cy, 1728, [("", 420), ("클라이언트가 받는 것", 680), ("그다음 할 일", 628)], rr, fs=30, rowh=110, colors={(1, 1): ERR}, attrs=rise(3)))
d.save("res_missing", o, "저장된 적이 없는 주문 A9를 읽어 봤어요. 클라이언트에서 MCPError가 났고, 서버에서 ResourceNotFoundError에 적은 문장이 함께 왔어요. 도구가 실패했을 때와 받는 모양이 달라요. 도구는 isError가 true인 결과를 보내서 모델이 이유를 읽게 해요. 리소스는 앱이 읽는 자료라서 오류로 답하고, 파이썬 클라이언트에서는 예외가 나요. 앱에서 try로 처리하고, 화면에 주문이 없다고 안내하면 돼요. 서버는 꺼지지 않아서 다음 요청을 그대로 받아요.")

o = d.page("app_picks", "2. 리소스", "앱이 리소스를 읽어 질문과 함께 모델에게 보내요")
o.append(nbox(96, 240, 440, 200, "상담원이 주문 화면을 열어요", Q, "A1", order=1, fs=28, mono=False))
o.append(arrow(544, 340, 712, 340, A, 2, 5, 16))
o.append(nbox(720, 240, 480, 200, "호스트 (앱)", A, 'read_resource("orders://A1")', order=2, fs=32, mono=False))
o.append(arrow(1208, 300, 1376, 300, RPC, 2, 5, 16))
o.append(nbox(1384, 240, 440, 200, "쇼핑몰 서버", SRV, "orders.json에서 읽어요", order=2, fs=32, mono=False))
o.append(arrow(1376, 400, 1208, 400, RES, 3, 5, 16))
o.append(f'<div{rise(4)} style="position:absolute;left:720px;top:560px;width:1104px;box-sizing:border-box;padding:24px 32px;border-radius:16px;background:#FFFFFF;border:3px solid {A}">'
         + p(f"font-size:22px;font-weight:700;color:{A}", "모델에게 보내는 메시지")
         + p(f"margin-top:10px;font-family:{MONO};font-size:24px;line-height:1.5;color:{INK};white-space:pre-wrap",
             e('[자료] {"order_id": "A1", "product": "스프링노트", "qty": 2, "total": 9000}\n[질문] 이 주문 언제 와요?')) + '</div>')
o.append(arrow(960, 448, 960, 552, A, 4, 5, 16))
o.append(tag(232, 640, "모델이 요청하지 않은 자료예요 →", GRAY, 4, lead=False))
o.append(caption(880, "도구만 있다면 모델이 find_order를 호출해야 주문 내용을 알 수 있어요.", 5))
d.save("app_picks", o, "리소스가 쓰이는 순서를 그림으로 봐요. 상담원이 앱에서 A1 주문 화면을 열면, 앱은 지금 보는 주문이 A1이라는 것을 알아요. 그래서 서버에서 orders://A1을 읽어 모델에게 보낼 메시지에 붙여요. 모델은 이 주문 언제 와요라는 질문과 주문 내용을 함께 받아서, 어느 주문인지 되묻지 않아도 돼요. 도구만 있었다면 모델이 find_order를 호출해야 하고, 호출하지 않으면 주문 내용을 모른 채 답해요. 아래 메시지는 이해를 돕는 예시예요. 자료를 붙이는 모양은 호스트마다 달라요.")

# =====================================================================================================================
# part 3: 프롬프트
# =====================================================================================================================
o = d.page("prompt_code", "3. 프롬프트", "@mcp.prompt()로 답글 요청문 등록하기")
c = Code(96, 196, 1728, L(SV, 85, 97), title="shop_server.py", fs=26, sid="prompt_code")
o.append(c.html())
o.append(c.mark(1, 0, "@mcp.prompt()", PR))
o.append(c.mark(2, 1, "review: str", PR))
o.append(c.mark(3, 1, 'tone: str = "친절하게"', PR))
o.append(c.band(4, 3, 12, PR, 0.16))
o.append(caption(196 + c.h + 40, "요청문을 고칠 때 서버 한 곳만 바꾸면 모두가 새 요청문을 써요.", 4))
d.save("prompt_code", o, "프롬프트는 미리 써 둔 요청문이에요. 함수 위에 @mcp.prompt()를 붙이고 요청문을 반환해요. review는 기본값이 없어서 꼭 넣어야 하고, tone은 넣지 않으면 기본값인 친절하게가 들어가요. 요청문은 LLM API와 프롬프팅 4강에서 배운 모양대로 역할, 지시, 자료로 나눴고, 리뷰는 review 태그로 감쌌어요. 가격은 products://today 자료만 보고 말하라고도 적었어요. 상담원마다 요청문을 따로 쓰면 답글의 길이와 말투가 달라지지만, 서버에 등록해 두면 모두 같은 글을 써요.", part=("p3", "프롬프트"))

o = d.page("prompt_get", "3. 프롬프트", "get_prompt로 받은 요청문은 user 메시지예요")
c = Code(96, 196, 1728, L(HC, 27, 31), title="http_client.py", fs=22, sid="prompt_get")
o.append(c.html())
rows = out_rows("\n".join(O1[8:]))
t = Term(96, 196 + c.h + 24, 1728, rows, fs=22, title="출력에서", sid="prompt_get")
o.append(t.html())
o.append(t.mark(1, 0, "('review', True)", PR))
o.append(t.mark(1, 0, "('tone', False)", GRAY))
o.append(t.mark(2, 1, "user", Q))
o.append(t.mark(3, t.find("친절하게"), "친절하게", PR))
o.append(t.mark(3, t.find("스프링노트가 튼튼해요!"), "스프링노트가 튼튼해요!", PR))
d.save("prompt_get", o, "http_client.py는 프롬프트의 목록을 받아 인자마다 꼭 넣어야 하는지 출력하고, review만 넣어서 요청문을 받아요. review는 True, tone은 False예요. 받은 요청문은 역할이 user인 메시지 하나예요. tone을 넣지 않아서 기본값인 친절하게가 들어갔고, 자료 부분에는 우리가 넣은 리뷰가 들어갔어요. 서버는 요청문을 만들기만 하고 모델을 호출하지 않아요. 호스트가 이 메시지를 모델에게 보내야 답글이 나와요.")

o = d.page("prompt_args", "3. 프롬프트", "review를 빠뜨리면 오류가 나고, tone을 넣으면 지시가 바뀌어요")
t = Term(96, 210, 1728, out_rows("\n".join(o5[1:])), fs=30, lh=1.7, title="출력", sid="prompt_args")
o.append(t.html())
o.append(t.box(1, 0, "Missing required arguments: {'review'}", ERR))
o.append(t.mark(2, 2, "정중하게 사과하며", PR))
c = Code(96, 210 + t.h + 40, 1728, 'await client.get_prompt("review_reply", {})\nawait client.get_prompt("review_reply", {"review": "포장이 뜯겼어요.", "tone": "정중하게 사과하며"})', title="보낸 요청", fs=29, lh=1.7, sid="prompt_args")
o.append(f'<div{rise(1)}>' + c.html() + '</div>')
o.append(caption(210 + t.h + 40 + c.h + 40, "인자는 사람이 입력해요. 호스트는 목록에서 어떤 인자가 꼭 필요한지 미리 알 수 있어요.", 3))
d.save("prompt_args", o, "인자를 하나도 넣지 않고 review_reply를 요청했더니, 서버가 review를 빠뜨렸다는 오류를 보냈어요. 두 번째 요청에서는 포장이 뜯겼다는 리뷰와 함께 tone에 정중하게 사과하며를 넣었어요. 그러자 지시에서 친절하게가 있던 자리가 바뀌었어요. 출력에는 바뀐 지시 한 줄만 옮겼어요. 프롬프트의 인자는 모델이 아니라 사람이 입력해요. 호스트는 프롬프트 목록을 보고, 꼭 필요한 인자가 비어 있으면 입력하라고 안내할 수 있어요.")

o = d.page("human_picks", "3. 프롬프트", "상담원이 프롬프트를 고르고 답글을 받기까지")
steps = [("사람", "명령 목록에서 review_reply를 골라요", Q), ("사람", "review에 고객 리뷰를 붙여 넣어요", Q), ("호스트", "prompts/get으로 요청문을 받아요", RPC), ("호스트", "user 메시지로 모델에게 보내요", A), ("모델", "관리자 답글 두 문장을 써요", A)]
for k, (who, what, col) in enumerate(steps):
    y = 220 + k * 130
    o.append(f'<div{rise(1 + k)}{DIM("hp")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:110px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 36px">'
             + p(f"width:60px;flex:none;font-size:40px;font-weight:900;color:{col}", str(k + 1))
             + p(f"width:200px;flex:none;font-size:32px;font-weight:700;color:{col}", e(who))
             + p(f"flex:1;font-size:32px;color:{INK}", e(what)) + '</div>')
d.save("human_picks", o, "프롬프트가 쓰이는 순서를 그림으로 봐요. 먼저 상담원이 앱에서 리뷰 답글 요청문을 골라요. Claude Code에서는 슬래시를 입력하면 나오는 명령 목록에 서버의 프롬프트가 들어 있어요. 리뷰를 붙여 넣으면 호스트가 서버에 prompts/get을 보내 완성된 요청문을 받고, user 메시지로 모델에게 보내요. 답글은 마지막에 모델이 써요. 도구는 모델이 호출할지 정하지만, 이 요청문은 처음부터 사람이 골라서 시작했어요.")

# =====================================================================================================================
# part 4: HTTP로 열기
# =====================================================================================================================
o = d.page("http_code", "4. HTTP로 열기", "--http를 붙이면 8000번 포트에서 요청을 기다려요")
c = Code(96, 196, 1728, L(SV, 100, 106), title="shop_server.py", fs=22, sid="http_code")
o.append(c.html())
o.append(c.mark(1, 4, '"streamable-http"', RPC))
o.append(c.mark(2, 4, 'host="127.0.0.1"', SET))
rows = [("cmd", "uv run shop_server.py --http")] + out_rows(O("156-06"))
t = Term(96, 196 + c.h + 30, 1728, rows, fs=24, title="터미널 1 · 켜 둔 서버", sid="http_code")
o.append(t.html())
o.append(t.mark(3, t.find("Uvicorn running"), "http://127.0.0.1:8000", RPC))
o.append(t.tag(3, t.find("Uvicorn running"), "접속할 때는 끝에 /mcp를 붙여요", RPC, size=22))
o.append(caption(196 + c.h + 30 + t.h + 40, "이 터미널은 켜 두고, 다른 터미널에서 클라이언트를 실행해요.", 4))
d.save("http_code", o, "파일 맨 아래에서는 실행할 때 --http를 붙였는지 확인해요. 붙였으면 mcp.run에 streamable-http와 host, port를 넘겨요. host를 127.0.0.1로 적으면 이 컴퓨터 안에서만 접속할 수 있어요. 서버를 켜면 FastAPI에서도 본 uvicorn의 시작 기록이 나오고, 마지막 줄에 8000번 포트에서 실행 중이라고 적혀 있어요. 접속할 주소는 여기에 /mcp를 붙인 http://127.0.0.1:8000/mcp예요. 중간에 나온 session manager는 예전 판으로 접속하는 클라이언트를 위한 기능이라 오늘은 쓰지 않아요. stdio와 달리 클라이언트가 서버를 켜 주지 않으니 이 터미널을 그대로 켜 둬요.", part=("p4", "HTTP로 열기"))

o = d.page("http_client", "4. HTTP로 열기", "Client에 명령 대신 주소를 넘겨요")
c1 = Code(96, 210, 1728, 'server = StdioServerParameters(command=sys.executable, args=["shop_server.py"])\nasync with Client(server) as client:', title="stdio (2·3강)", fs=32, lh=1.8, sid="http_client")
o.append(c1.html())
c2 = Code(96, 210 + c1.h + 40, 1728, L(HC, 6, 6) + "\n\nasync with Client(URL) as client:", title="HTTP (http_client.py)", fs=32, lh=1.8, sid="http_client")
o.append(f'<div{rise(1)}>' + c2.html() + '</div>')
o.append(c2.mark(2, 0, '"http://127.0.0.1:8000/mcp"', RPC))
o.append(c2.mark(2, 2, "Client(URL)", RPC))
o.append(caption(210 + c1.h + 40 + c2.h + 50, "접속한 다음에 쓰는 read_resource, call_tool, get_prompt는 똑같아요.", 3))
d.save("http_client", o, "클라이언트에서 달라지는 것은 Client에 넘기는 값뿐이에요. stdio에서는 서버를 켜는 명령을 넘겼고, HTTP에서는 켜져 있는 서버의 주소를 넘겨요. 그다음에 쓰는 함수는 같아요. 2파트와 3파트에서 본 http_client.py의 출력도 HTTP로 접속해서 받은 결과예요. 주소로 접속하니 여러 클라이언트가 같은 서버를 동시에 쓸 수 있어요. 이 클라이언트가 실제로 어떤 HTTP 요청을 보내는지 다음 장에서 curl로 확인해요.")

CURL = ['curl -s -i -X POST http://127.0.0.1:8000/mcp \\', '  -H "content-type: application/json" \\', '  -H "accept: application/json, text/event-stream" \\',
        '  -H "mcp-protocol-version: 2026-07-28" \\', '  -H "mcp-method: resources/read" -H "mcp-name: products://today" \\',
        '''  -d '{"jsonrpc":"2.0","id":1,"method":"resources/read","params":{"uri":"products://today",...}}\'''']
o = d.page("curl", "4. HTTP로 열기", "클라이언트가 보내는 요청을 curl로 보내기")
c = Code(96, 196, 1728, "\n".join(CURL), title="터미널 2 (본문의 _meta는 줄였어요)", lang="sh", fs=25, sid="curl")
o.append(c.html())
o.append(c.mark(1, 4, "mcp-method: resources/read", SET))
o.append(c.mark(1, 4, "mcp-name: products://today", SET))
o.append(c.mark(1, 5, '"method":"resources/read"', RPC))
rows = []
for k, s_ in out_rows(O("156-03"), "json"):  # break the one-line JSON after commas only, so no number or name is cut
    cur = ""
    for part in s_.replace(",", ",\0").split("\0"):
        if cur and tw(cur + part, 21) > 1670:
            rows.append((k, cur))
            cur = part.lstrip()
        else:
            cur += part
    rows.append((k, cur))
t = Term(96, 196 + c.h + 24, 1728, rows, fs=21, lh=1.6, title="응답", sid="curl")
o.append(t.html())
o.append(t.mark(2, 0, "200 OK", RES))
o.append(t.tag(2, 2, "mcp-session-id 헤더가 없어요", SET, size=22))
o.append(t.mark(3, t.find("\\ud615"), "\\ud615\\uad11\\ud39c", GRAY))
o.append(caption(196 + c.h + 24 + t.h + 36, "\\ud615\\uad11\\ud39c는 '형광펜'을 유니코드 번호로 적은 거예요.", 3))
d.save("curl", o, "파이썬 클라이언트는 /mcp 주소로 HTTP POST를 보내요. 같은 요청을 curl로 직접 보내 봤어요. 본문은 2강에서 본 JSON-RPC 메시지이고, 화면에는 _meta를 줄여 적었어요. mcp-method와 mcp-name 헤더에는 본문의 메서드와 이름을 한 번 더 적어요. 서버 앞의 리버스 프록시가 본문을 열지 않고도 어떤 요청인지 알 수 있게 하려는 거예요. 응답은 200 OK이고 본문에 상품 목록이 들어 있어요. 예전 판에서는 응답 헤더로 mcp-session-id를 받아서 다음 요청마다 붙였는데, 2026-07-28판에서는 없어졌어요. 역슬래시 u로 시작하는 글자는 한글을 유니코드 번호로 적은 것이라 내용은 같아요.")

o = d.page("header_mismatch", "4. HTTP로 열기", "헤더가 본문과 다르면 400으로 거절해요")
c = Code(96, 210, 1728, '  -H "mcp-method: tools/call" -H "mcp-name: find_order" \\\n  -d \'{"jsonrpc":"2.0","id":1,"method":"resources/read",...}\'', title="앞 장의 명령에서 헤더만 바꿨어요", lang="sh", fs=32, lh=1.7, sid="header_mismatch")
o.append(c.html())
o.append(c.mark(1, 0, "mcp-method: tools/call", ERR))
o.append(c.mark(1, 1, '"method":"resources/read"', RPC))
t = Term(96, 210 + c.h + 30, 1728, out_rows(O("156-04"), "json"), fs=23, lh=1.9, title="응답", sid="header_mismatch")
o.append(t.html())
o.append(t.box(2, 0, "400 Bad Request", ERR))
o.append(t.mark(3, t.find("does not match"), "mcp-method header does not match the request body's method", ERR))
o.append(caption(210 + c.h + 30 + t.h + 40, "SDK의 Client는 헤더와 본문을 똑같이 적어서, 직접 만든 요청에서나 볼 오류예요.", 4))
d.save("header_mismatch", o, "앞 장의 명령에서 본문은 그대로 두고 헤더만 바꿔 보냈어요. 헤더에는 도구를 호출한다고 적었는데 본문은 리소스를 읽는 요청이에요. 서버는 헤더가 본문의 메서드와 다르다고 알리고 400으로 거절했어요. 두 값이 다른데도 받아 주면 위험한 경우가 생겨요. 예를 들어 리버스 프록시는 헤더만 보고 조회 요청이라고 통과시켰는데, 서버는 본문을 보고 주문을 실행할 수 있어요. -32020은 MCP 명세에서 이 오류에 정한 번호예요. SDK의 Client를 쓰면 두 값을 맞춰 주니 직접 겪을 일은 드물어요.")

# =====================================================================================================================
# part 5: 서버 두 대로 나누기
# =====================================================================================================================
o = d.page("two", "5. 서버 두 대로 나누기", "8000번에서 받은 주문을 8001번에서 찾았어요")
o.append(nbox(96, 285, 420, 150, "two_servers.py", RPC, order=1, fs=30))
o.append(nbox(760, 200, 400, 120, "서버 :8000", SRV, order=1, fs=30))
o.append(nbox(760, 400, 400, 120, "서버 :8001", SRV, order=1, fs=30))
o.append(nbox(1404, 300, 420, 120, "orders.json", SET, "두 서버가 함께 써요", order=1, fs=30))
o.append(arrow(524, 330, 752, 262, CALL, 2, 5, 16))
o.append(label(620, 244, "place_order", CALL, 2, size=22))
o.append(arrow(524, 390, 752, 458, CALL, 3, 5, 16))
o.append(label(620, 480, "find_order A2", CALL, 3, size=22))
o.append(line(1, 1168, 260, 1396, 340, SET, 3, dash=True))
o.append(line(1, 1168, 460, 1396, 380, SET, 3, dash=True))
rows = [("cmd", "uv run two_servers.py")] + out_rows(O("156-02"))
t = Term(96, 610, 1728, rows, fs=32, title="서버 두 대를 켜 둔 채 새 터미널에서", sid="two")
o.append(t.html())
o.append(t.mark(2, 1, "8000번 서버에서 주문", CALL))
o.append(t.mark(3, 2, "8001번 서버에서 찾기", CALL))
o.append(t.mark(3, 2, "'A2'", RES))
d.save("two", o, "접속이 늘면 같은 서버를 여러 대 켜고 요청을 나눠 받아요. 그 상황을 만들려고 shop_server.py를 8000번과 8001번에 하나씩 켰어요. two_servers.py는 8000번 서버에 볼펜 한 개를 주문하고, 받은 번호 A2로 8001번 서버에서 찾아요. 앞에서 A1을 저장해 둬서 이번에는 A2예요. 주문을 받지 않은 8001번 서버도 주문을 찾았어요. 번호는 도구의 인자로 보냈고, 주문은 두 서버가 함께 쓰는 orders.json에 있기 때문이에요.", part=("p5", "서버 두 대로 나누기"))

o = d.page("memory", "5. 서버 두 대로 나누기", "주문을 변수에 저장하면 다른 서버는 찾지 못해요")
c = Code(96, 196, 1728, "MEMORY: dict = {}          # 파일 대신 서버 안의 변수\n\ndef load_orders() -> dict:\n    return MEMORY", title="실험하려고 고친 서버", fs=30, sid="memory", hl={0: ERR})
o.append(c.html())
rows = out_rows(O("156-09"))
t = Term(96, 196 + c.h + 30, 1728, rows, fs=32, lh=1.6, title="출력 · 고친 서버를 8000번과 8001번에 켜고 주문했어요", sid="memory")
o.append(t.html())
o.append(t.mark(1, 0, "8000번 서버에서 주문", CALL))
o.append(t.box(2, 1, "A1 주문이 없어요.", ERR))
o.append(t.mark(3, 2, "8000번 서버에서 찾기", RES))
o.append(caption(196 + c.h + 30 + t.h + 40, "서버마다 변수가 따로 있어서, 주문을 받은 8000번에서만 찾았어요.", 4))
d.save("memory", o, "이번에는 주문을 파일에 저장하지 않고 서버 안의 변수에 저장하게 고쳐서 똑같이 실험했어요. 8000번에서 주문한 A1을 8001번에서 찾으니 주문이 없다고 나와요. 두 서버는 따로 실행되는 프로그램이라 변수를 함께 쓰지 못해요. 주문을 받은 8000번에서 찾으면 나와요. 실제로 요청을 나눠 받으면 다음 요청이 어느 서버로 갈지 정해져 있지 않아서, 어떤 때는 찾고 어떤 때는 못 찾는 일이 생겨요. 서버를 다시 켜도 변수는 사라지니, 남겨야 할 데이터는 파일이나 데이터베이스에 저장해요.")

rr = [["주문 번호, 고른 상품", "도구의 인자로 요청마다 보내요", "order_id=\"A1\""],
      ["주문 내용", "파일이나 데이터베이스에 저장해요", "orders.json"],
      ["오늘의 상품", "리소스로 읽어요", "products://today"],
      ["누가 보낸 요청인지", "요청마다 인증 정보를 붙여요 (5강)", "로그인 토큰"]]
o = d.page("where_state", "5. 서버 두 대로 나누기", "다음 요청에서도 쓸 정보를 두는 곳")
o.append(table(96, 210, 1728, [("필요한 정보", 480), ("두는 곳", 720), ("쇼핑몰 서버에서", 528)], rr, fs=30, rowh=120,
               mono_cols=(2,), colors={(0, 1): CALL, (1, 1): SET, (2, 1): RES, (3, 1): SET}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "회사에서는 파일 대신 데이터베이스를 써서, 동시에 주문해도 번호가 겹치지 않게 해요.", 2))
d.save("where_state", o, "예전 MCP에는 서버가 접속한 클라이언트마다 번호를 주고 기억해 두는 세션이 있었어요. 2026-07-28판에서는 세션이 없어졌으니, 다음 요청에서 쓸 정보를 어디에 둘지 우리가 정해야 해요. 주문 번호처럼 짧은 값은 도구의 인자로 보내요. 대화에 나온 번호를 모델이 다시 넣어 줘요. 주문 내용처럼 오래 남길 것은 파일이나 데이터베이스에 저장해요. 누가 보낸 요청인지는 요청마다 붙은 인증 정보로 확인해요. 이 내용은 5강에서 봐요. 그리고 여러 서버가 파일 하나에 동시에 저장하면 번호가 겹치거나 주문이 사라질 수 있어요. 실습 6번에서 직접 확인해 보세요. 그래서 회사에서는 데이터베이스를 써요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
rr = [["서버를 켜는 쪽", "호스트가 필요할 때 켜고 꺼요", "먼저 켜 두고 계속 실행해요"],
      ["접속하는 방법", "서버를 켜는 명령", "http://127.0.0.1:8000/mcp"],
      ["함께 쓰는 사람", "서버를 켠 사람 혼자", "주소로 접속하는 여러 사람"],
      ["서버가 있는 곳", "내 컴퓨터", "내 컴퓨터, 사내 서버, 인터넷"],
      ["주의할 점", "print()로 기록을 남기지 않기 (2강)", "접속할 범위와 인증 정하기 (5강)"]]
o = d.page("compare", "6. 비교와 오류", "혼자 쓰면 stdio, 여럿이 쓰면 HTTP")
o.append(table(96, 210, 1728, [("", 380), ("stdio", 640), ("Streamable HTTP", 708)], rr, fs=28, rowh=110, attrs=STAGGER(1, 80)))
o.append(caption(210 + table_h(rr, 110) + 40, "내 컴퓨터의 파일을 다루면 stdio, 팀이 같은 주문을 보려면 HTTP를 골라요.", 2))
d.save("compare", o, "두 방식을 비교해요. stdio는 호스트가 서버를 켜고 끄고, 서버를 켠 사람만 써요. 관리할 것이 적어서 내 컴퓨터의 파일을 다루거나 혼자 쓰는 도구에 맞아요. HTTP는 서버를 계속 켜 두고 여러 사람이 주소로 접속해요. 팀이 같은 주문을 보거나 회사 시스템에 연결할 때 맞아요. 대신 누가 접속할 수 있는지 정하고, 서버가 꺼지지 않게 관리해야 해요. 오늘은 127.0.0.1로만 열어서 내 컴퓨터에서만 접속할 수 있어요.", part=("p6", "비교와 오류"))

o = d.page("port_busy", "6. 비교와 오류", "address already in use는 포트가 겹쳤다는 오류예요")
rows = [("cmd", "uv run shop_server.py --http")] + out_rows(O("156-07"))
t = Term(96, 200, 1728, rows, fs=23, lh=1.7, title="터미널 · 8000번 서버를 하나 더 켰을 때", sid="port_busy")
o.append(t.html())
o.append(t.box(1, t.find("[Errno 98]"), "address already in use", ERR))
o.append(t.rows_band(2, t.find("Waiting for application shutdown"), t.find("Application shutdown complete"), GRAY, 0.25))
fx = Code(96, 200 + t.h + 40, 1728, "uv run shop_server.py --http --port 8002", title="고치기 · 켜 둔 서버를 끄거나 다른 포트 쓰기", lang="sh", fs=36, sid="port_busy")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
d.save("port_busy", o, "서버를 켜 둔 것을 잊고 같은 명령을 한 번 더 실행했어요. 시작 기록이 나오다가 address already in use라는 오류가 나고 새 서버가 꺼져요. 먼저 켠 서버는 그대로 실행돼요. 앞의 번호는 리눅스에서 98, Mac에서 48이라 번호보다 영어 문장을 보고 알아보는 편이 쉬워요. 한 포트는 프로그램 하나만 쓸 수 있어요. 켜 둔 서버의 터미널에서 Ctrl과 C를 눌러 끄거나, --port로 다른 번호를 적어요. 포트를 바꿨으면 클라이언트의 주소도 함께 바꿔요.")

o = d.page("no_mcp_path", "6. 비교와 오류", "주소에서 /mcp를 빠뜨리면 Not Found가 나요")
c = Code(96, 210, 1728, 'async with Client("http://127.0.0.1:8000") as client:   # /mcp가 없어요', title="클라이언트 코드", fs=34, sid="no_mcp_path", hl={0: ERR})
o.append(c.html())
t = Term(96, 210 + c.h + 30, 1728, out_rows(O("156-08")), fs=38, title="출력 (여러 오류 가운데 가장 안쪽의 오류)", sid="no_mcp_path")
o.append(t.html())
o.append(t.box(1, 0, "Not Found", ERR))
fx = Code(96, 210 + c.h + 30 + t.h + 40, 1728, 'URL = "http://127.0.0.1:8000/mcp"', title="고치기", fs=36, sid="no_mcp_path", hl={0: RES})
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
o.append(caption(210 + c.h + 30 + t.h + 40 + fx.h + 40, "Not Found는 서버가 보낸 답이에요. 서버가 꺼져 있으면 ConnectError가 나요.", 3))
d.save("no_mcp_path", o, "서버를 켜 두고 주소에서 /mcp만 빼고 접속해 봤어요. 화면에는 여러 오류를 묶은 ExceptionGroup이 길게 나오는데, 가장 안쪽에 MCPError Not Found가 있어요. 서버까지는 접속했지만 그 경로에 MCP가 없어서 404로 답한 거예요. 서버가 꺼져 있거나 포트가 틀리면 ConnectError가 나요. 그러니 Not Found가 나오면 주소의 경로를, ConnectError가 나오면 서버와 포트를 먼저 확인하세요.")

# =====================================================================================================================
# part 7: 업무에 적용하기
# =====================================================================================================================
rr = [["사내 규정 문서", "리소스", "휴가 신청 화면을 열면 앱이 docs://규정/휴가를 읽어요"],
      ["팀이 함께 쓰는 요청문", "프롬프트", "회의록 정리, 장애 보고처럼 형식이 정해진 글에 써요"],
      ["사내 시스템 조회와 처리", "도구", "조회는 넉넉히, 데이터를 바꾸는 도구는 적게 만들어요"],
      ["팀이 함께 쓰는 서버", "HTTP", "사내망에서만 열고 로그인한 직원만 받아요"]]
o = d.page("x_shared", "7. 업무에 적용하기", "사내 자료를 리소스, 프롬프트, 도구로 나누기")
o.append(table(96, 210, 1728, [("필요한 것", 460), ("만드는 방법", 260), ("쓰는 모습", 1008)], rr, fs=28, rowh=120,
               colors={(0, 1): RES, (1, 1): PR, (2, 1): CALL, (3, 1): RPC}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "한 서버에 세 가지를 함께 넣어도 돼요. 쓰는 앱이 지원하는지 먼저 확인해요.", 2))
d.save("x_shared", o, "회사에서 MCP 서버를 만들 때 세 가지를 나누는 예예요. 사내 규정처럼 어느 화면에서 필요한지 정해진 문서는 리소스로 만들어요. 휴가 신청 화면을 열면 앱이 휴가 규정을 읽어 모델에게 보내요. 회의록 정리나 장애 보고처럼 형식이 정해진 글은 프롬프트로 만들어 누구나 골라 쓰게 해요. 사내 시스템을 조회하거나 처리하는 일은 3강처럼 도구로 만들어요. 호스트마다 지원하는 범위가 다르니, 리소스와 프롬프트를 만들기 전에 팀이 쓰는 앱에서 쓸 수 있는지 확인하세요. 표의 주소는 예시예요.", part=("p7", "업무에 적용하기"))

o = d.page("x_lan", "7. 업무에 적용하기", "0.0.0.0으로 열면 다른 기기에서도 접속돼요")
o.append(nbox(96, 260, 560, 170, 'host="127.0.0.1"', RES, "이 컴퓨터에서만 접속돼요", order=1, fs=32))
o.append(nbox(96, 560, 560, 170, 'host="0.0.0.0"', ERR, "같은 네트워크에서 접속돼요", order=2, fs=32))
o.append(nbox(1100, 260, 724, 170, "내 클라이언트", RPC, "http://127.0.0.1:8000/mcp", order=1, fs=32, mono=False))
o.append(arrow(1092, 345, 664, 345, RES, 1, 5, 16))
for k, y in enumerate((520, 620, 720)):
    o.append(nbox(1100, y, 724, 90, ("옆자리 노트북", "방문한 사람의 휴대폰", "모르는 기기")[k], ERR, order=2, fs=26, mono=False))
    o.append(arrow(1092, y + 45, 664, 645, ERR, 2, 4, 14, dash=True))
o.append(caption(860, "지금 서버에는 인증이 없어서, 접속한 사람은 누구나 place_order로 주문할 수 있어요.", 3))
d.save("x_lan", o, "host에 적은 값에 따라 접속할 수 있는 범위가 달라져요. 127.0.0.1은 이 컴퓨터를 가리켜서 내 컴퓨터의 프로그램만 접속해요. 0.0.0.0으로 열면 컴퓨터에 연결된 모든 네트워크에서 요청을 받아요. 같은 와이파이에 있는 사람이 주소를 알면 접속할 수 있고, 지금 서버에는 인증이 없으니 주문까지 넣을 수 있어요. MCP 명세도 내 컴퓨터에서 실행할 때는 127.0.0.1에만 열고, 모든 접속에 인증을 붙이라고 권해요. 회사에서 팀이 함께 쓰려면 사내망에만 열고 로그인한 직원의 요청만 받아요. 다른 사람의 주문 번호를 넣었을 때 보여 줘도 되는지도 요청마다 확인해야 해요. 인증의 흐름은 5강에서 봐요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["address already in use", "8000번 포트를 다른 프로그램이 써요", "켜 둔 서버를 끄거나 --port 8002"],
           ["MCPError: Not Found", "주소 끝의 /mcp를 빠뜨렸어요", "http://127.0.0.1:8000/mcp"],
           ["HTTP/1.1 400 Bad Request", "헤더와 본문의 메서드나 이름이 달라요", "두 값을 맞추거나 SDK의 Client를 써요"],
           ["Missing required arguments: {'review'}", "프롬프트의 필수 인자를 빠뜨렸어요", "기본값이 없는 인자를 넣어요"],
           ["MCPError: A9 주문이 없어요.", "없는 주문의 리소스를 읽었어요", "앱에서 try로 처리하고 안내해요"],
           ["다른 서버에서 주문을 못 찾아요", "주문을 서버의 변수에 저장했어요", "파일이나 데이터베이스에 저장해요"]],
          "오늘 만난 메시지와 증상이에요. 위의 다섯 줄은 실습에서 실제로 받은 메시지예요. 표에는 없지만 서버가 꺼져 있으면 ConnectError가 나요. 마지막 줄은 서버가 한 대일 때는 드러나지 않다가 여러 대로 늘리면 나타나요. 서버를 늘리기 전에 데이터를 어디에 저장하는지부터 확인하세요.",
          cols=(("메시지·증상", 640), ("원인", 560), ("해결", 528)), fs=22, rowh=100)
d.recap([("화면에 맞는 자료를 보낼 때", "@mcp.resource", '@mcp.resource("products://today")', RES),
         ("번호마다 주소가 다를 때", "리소스 템플릿", '@mcp.resource("orders://{order_id}")', RES),
         ("같은 요청문을 함께 쓸 때", "@mcp.prompt", "def review_reply(review: str, tone: str = \"친절하게\")", PR),
         ("여러 사람이 함께 쓸 때", "streamable-http", 'mcp.run("streamable-http", host="127.0.0.1", port=8000)', RPC),
         ("켜 둔 서버에 접속할 때", "Client(URL)", 'Client("http://127.0.0.1:8000/mcp")', RPC),
         ("서버를 여러 대로 늘릴 때", "인자와 저장소", "order_id 인자, orders.json", SET)],
        "5강에서는 이 서버를 모델과 연결하고, 주문을 취소하기 전에 사람에게 확인받게 해요.",
        "오늘 쓴 것을 언제 쓰는지 정리했어요. 앱이 화면에 맞춰 보낼 자료는 리소스로, 사람이 골라 쓸 요청문은 프롬프트로 만들어요. 여러 사람이 함께 쓰려면 streamable-http로 켜 두고 Client에 주소를 넘겨요. 서버를 여러 대로 늘릴 때는 다음 요청에서 쓸 정보를 도구의 인자와 저장소에 둬요. 다음 강의에서는 이 서버를 모델과 연결하고, 남이 만든 서버를 안전하게 쓰는 방법을 배워요.")
d.cheatsheet("리소스, 프롬프트, HTTP의 코드",
             ("서버 코드", SRV, [("@mcp.resource(주소)", "앱이 읽는 자료 만들기"), ("{order_id}", "주소의 값을 함수 인자로 받기"), ("ResourceNotFoundError", "없는 리소스라고 알리기"),
                               ("@mcp.prompt()", "인자를 받는 요청문 만들기"), ("streamable-http", "HTTP로 열기 (주소 끝은 /mcp)"), ("127.0.0.1", "이 컴퓨터에서만 접속하기")]),
             ("클라이언트", RPC, [("list_resources()", "리소스 목록 받기"), ("list_resource_templates()", "템플릿 목록 받기"), ("read_resource(주소)", "리소스 읽기"),
                               ("get_prompt(이름, 인자)", "완성된 요청문 받기"), ("Client(URL)", "HTTP 서버에 접속하기"), ("mcp-method 헤더", "본문의 method와 같은 값")]),
             "왼쪽은 서버에 추가한 코드이고, 오른쪽은 클라이언트에서 쓴 함수와 헤더예요. 127.0.0.1과 mcp-method 헤더는 HTTP로 열었을 때만 필요해요. 5강에서는 이 클라이언트를 모델과 연결해서, 모델이 서버의 도구를 직접 고르게 해요.", kw=(370, 400))

PARTS = [("Lightbulb", Q, "들어가기", "three", "big"), ("Book", RES, "리소스", "res_code", "app_picks"), ("Chat", PR, "프롬프트", "prompt_code", "human_picks"),
         ("Link", RPC, "HTTP로 열기", "http_code", "header_mismatch"), ("Database", SET, "서버 두 대로 나누기", "two", "where_state"),
         ("Warning", ERR, "비교와 오류", "compare", "no_mcp_path"), ("Star", SRV, "업무에 적용하기", "x_shared", "x_lan")]
WANT = ["cover", "toc", "three", "big", "res_code", "res_list", "template", "res_missing", "app_picks", "prompt_code", "prompt_get", "prompt_args", "human_picks",
        "http_code", "http_client", "curl", "header_mismatch", "two", "memory", "where_state", "compare", "port_busy", "no_mcp_path", "x_shared", "x_lan",
        "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 도구, 리소스, 프롬프트를 누가 고르는지 비교해요. 2파트에서는 상품 목록과 주문을 리소스로 만들고, 3파트에서는 리뷰 답글 요청문을 프롬프트로 만들어요. 4파트에서는 서버를 HTTP로 열고 curl로 요청을 직접 보내 봐요. 5파트에서는 서버를 두 대 켜서 주문을 어디에 저장해야 하는지 확인해요. 6파트에서는 stdio와 비교하고 자주 나는 오류를 고쳐요. 마지막으로 회사의 자료를 세 가지로 나누는 예와 접속 범위를 봐요.")
