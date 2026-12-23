"""Generates every slide of "리소스, 프롬프트, HTTP" (도구 호출과 MCP 4강) and slides/deck.json.

Story: lesson 3's server only had tools, which the model picks. Part 1 sets the three things a server offers beside
who picks each, and the picture of today: one server, three kinds, two ways to reach it. Part 2 adds two resources
(menu://today and the template orders://{order_id}), reads them, fails on A9 and draws what "the app picks" means.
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
RUNM = " 출력은 모델 없이 mcp 2.4.0(uvicorn 0.58.0)으로 실제로 실행한 결과예요."


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


SV = src("cafe_server.py").split("\n")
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
d.cover(["리소스, 프롬프트,", "HTTP"], ["모델이 고르는 도구 말고,", "앱과 사람이 고르는 것"], art,
        "3강의 카페 서버에는 도구만 있었어요. 도구는 모델이 부를지 정해요. 오늘은 서버가 줄 수 있는 나머지 두 가지를 더해요. 앱이 골라 대화에 넣는 자료인 리소스, 사람이 메뉴에서 골라 쓰는 요청문인 프롬프트예요. 그다음 같은 서버를 내 컴퓨터 안의 stdio가 아니라 주소로 붙는 HTTP로 열고, 서버 두 대를 켜서 세션이 없다는 게 무슨 뜻인지 직접 확인해요. 오늘도 모델은 부르지 않아요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
rr = [[f'<b style="color:{CALL}">도구</b>', "모델", "place_order, find_order", "tools/list, tools/call"],
      [f'<b style="color:{RES}">리소스</b>', "앱", "menu://today, orders://A1", "resources/list, resources/read"],
      [f'<b style="color:{PR}">프롬프트</b>', "사람", "review_reply", "prompts/list, prompts/get"]]
o = d.page("three", "1. 들어가기", "같은 서버라도 언제 쓸지 정하는 쪽이 셋으로 나뉘어요")
o.append(table(96, 220, 1728, [("서버가 주는 것", 360), ("누가 고르나", 300), ("카페 서버에서", 520), ("클라이언트가 쓰는 말", 548)], rr, fs=34, rowh=150,
               colors={(0, 1): A, (1, 1): SRV, (2, 1): PR}, mono_cols=(2, 3), attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rr, 150) + 60, "주문 화면을 연 손님에게 주문 내용을 보여 주는 건 모델이 정할 일이 아니에요. 앱이 정해요.", 2))
d.save("three", o, "2강에서 이름만 본 표를 다시 꺼냈어요. 3강까지 만든 도구는 모델이 질문을 보고 부를지 정해요. 그런데 손님이 주문 화면을 열었을 때 그 주문 내용을 모델에게 보여 줄지는 모델이 정할 일이 아니에요. 화면을 연 앱이 이미 아는 이런 자료가 리소스예요. 리뷰 답글처럼 자주 쓰는 요청문은 사람이 메뉴에서 골라 쓰게 해요. 그게 프롬프트예요. 오른쪽 칸은 클라이언트가 각각을 다룰 때 보내는 메시지 이름이에요. 도구처럼 목록을 받고, 읽거나 받아요.", part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "오늘은 카페 서버에 두 가지를 더하고 HTTP로도 열어요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:300px;width:560px;height:420px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:4px solid {SRV}"></div>')
o.append(p(f"position:absolute;left:136px;top:322px;font-family:{MONO};font-size:34px;font-weight:700;color:{SRV}", "cafe_server.py", rise(1)))
for k, (t_, s_, c_) in enumerate((("도구 4개", "3강 그대로", CALL), ("리소스 2개", "menu://today, orders://{order_id}", RES), ("프롬프트 1개", "review_reply", PR))):
    o.append(p(f"position:absolute;left:136px;top:{410 + k * 100}px;width:480px;font-size:30px;font-weight:700;line-height:1.3;color:{c_}",
               e(t_) + f'<br><span style="font-family:{MONO};font-size:22px;font-weight:400;color:{SUB}">{e(s_)}</span>', rise(2 if k else 1) + DELAY(k * 90)))
o.append(nbox(1264, 260, 560, 170, "stdio", RPC, "호스트가 서버를 켜고 끄는 방식 (2·3강)", order=3, fs=34))
o.append(nbox(1264, 590, 560, 170, "Streamable HTTP", RPC, "켜 둔 서버에 주소로 붙는 방식", order=4, fs=34))
o.append(arrow(664, 420, 1256, 345, RPC, 3, 4, 14))
o.append(arrow(664, 600, 1256, 675, RPC, 4, 4, 14))
o.append(label(960, 706, "http://127.0.0.1:8000/mcp", RPC, 4, size=24))
o.append(caption(820, "서버 코드는 하나예요. 실행할 때 --http를 붙이면 HTTP로 열려요.", 5))
d.save("big", o, "오늘의 큰 그림이에요. src/cafe_server.py는 3강 서버에 리소스 둘과 프롬프트 하나, HTTP로 여는 몇 줄을 더한 파일이에요. 도구 네 개는 3강 그대로예요. 지금까지는 호스트가 서버를 하위 프로그램으로 켜는 stdio로만 썼어요. 오늘은 같은 파일을 --http를 붙여 켜 두고, 클라이언트가 주소로 붙는 Streamable HTTP도 써요. 서버를 한 번 켜 두면 여러 클라이언트가 같은 주소로 붙을 수 있어요. 2파트와 3파트는 stdio와 HTTP 어느 쪽으로 해도 결과가 같아요.")

# =====================================================================================================================
# part 2: 리소스
# =====================================================================================================================
o = d.page("res_code", "2. 리소스", "@mcp.resource에 주소를 적으면 그 주소로 읽는 자료가 돼요")
c = Code(96, 196, 1728, L(SV, 70, 82), title="cafe_server.py", fs=26, sid="res_code")
o.append(c.html())
o.append(c.mark(1, 0, '"menu://today"', RES))
o.append(c.tag(1, 0, "고정 주소", RES))
o.append(c.mark(2, 6, '"orders://{order_id}"', RES))
o.append(c.mark(2, 7, "order_id: str", RES))
o.append(c.tag(2, 6, "빈칸이 있는 주소 틀", RES))
o.append(c.mark(3, 11, "raise ResourceNotFoundError", ERR))
o.append(c.mark(4, 0, 'mime_type="application/json"', SET))
o.append(caption(196 + c.h + 40, "menu://, orders://는 우리가 지은 이름이에요. 웹 주소처럼 보여도 인터넷에 나가지 않아요.", 5))
o.append(why("모델이 부를지 말지 고민하지 않고, 앱이 필요한 자료를 확실히 넣을 수 있어요", 5))
d.save("res_code", o, "리소스는 도구처럼 함수 위에 데코레이터를 얹어 만들어요. 다른 점은 이름 대신 주소를 적는다는 거예요. menu://today는 늘 같은 주소의 고정 리소스로, 오늘 메뉴와 가격을 JSON 글자로 돌려줘요. orders://{order_id}는 중괄호 빈칸이 있는 주소 틀이에요. 빈칸에 들어온 값이 함수의 order_id 인자로 들어가요. 없는 주문이면 ResourceNotFoundError를 던져요. 3강의 ToolError처럼 서버는 멈추지 않아요. mime_type은 내용이 JSON이라고 알려 주는 칸이에요. 리소스는 읽기만 하고 아무것도 바꾸지 않아요.", part=("p2", "리소스"))

o = d.page("res_list", "2. 리소스", "고정 리소스와 주소 틀은 목록을 따로 받아요")
code = L(HC, 14, 19)
c = Code(96, 196, 1728, code, title="http_client.py", fs=26, sid="res_list")
o.append(c.html())
o.append(c.mark(1, 0, "list_resources()", RES))
o.append(c.mark(2, 2, "list_resource_templates()", RES))
o.append(c.mark(3, 4, 'read_resource("menu://today")', RES))
rows = out_rows("\n".join(O1[1:5]))
t = Term(96, 196 + c.h + 30, 1728, rows, fs=28, title="출력에서", sid="res_list")
o.append(t.html())
o.append(t.mark(1, 1, "menu://today", RES))
o.append(t.mark(2, 2, "orders://{order_id}", RES))
o.append(t.mark(3, 3, '{"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}', RES))
o.append(caption(196 + c.h + 30 + t.h + 40, "읽은 결과는 글자예요. 앱은 이 글자를 모델에게 보낼 메시지에 붙여요.", 4))
d.save("res_list", o, "src/http_client.py에서 리소스를 다루는 부분이에요. list_resources는 고정 리소스 목록, list_resource_templates는 빈칸이 있는 주소 틀 목록이에요. 둘을 따로 받아요. 주소 틀은 빈칸을 채우기 전에는 읽을 수 없으니까요. 목록에는 주소와 함께 docstring에서 온 설명이 붙어 있어요. read_resource에 주소를 넣으면 내용을 받아요. menu://today는 메뉴 세 개와 가격이 든 JSON 글자예요. 이 출력은 서버를 HTTP로 켜 두고 받았는데, stdio로 붙어도 같아요." + RUNM)

o = d.page("template", "2. 리소스", "주소 틀의 빈칸에 A1을 넣으면 주문 하나를 읽어요")
y0 = 260
o.append(chip(96, y0, "orders://{order_id}", RES, rise(1), fs=40))
o.append(arrow(640, y0 + 40, 800, y0 + 40, RES, 2, 5, 16, wipe=True))
o.append(chip(820, y0, "orders://A1", RES, rise(2), fs=40))
o.append(label(720, y0 - 20, "A1을 넣어요", RES, 2, size=24))
o.append(arrow(971, y0 + 84, 971, y0 + 190, RES, 3, 5, 16, wipe=True))
o.append(chip(820, y0 + 200, 'order_detail(order_id="A1")', CALL, rise(3), fs=34))
rows = [("out", O1[5]), ("ai", O1[6])]
t = Term(96, y0 + 360, 1728, rows, fs=34, title="출력에서 · 주문한 뒤 받은 번호로 읽었어요", sid="template")
o.append(t.html())
o.append(t.mark(4, 1, "orders://A1", RES))
o.append(t.mark(4, 1, '"total": 9000', RES))
d.save("template", o, "주소 틀이 어떻게 함수로 이어지는지 봐요. 틀 orders://{order_id}의 빈칸에 A1을 넣어 orders://A1을 읽으면, 서버는 주소에서 A1을 떼어 order_detail의 order_id 인자로 넣어요. 그래서 함수 하나로 주문 수만큼의 주소를 만들 수 있어요. http_client.py는 먼저 place_order로 라떼 두 잔을 주문해 번호 A1을 받고, 그 번호로 이 주소를 읽었어요. 결과는 3강의 orders.json에 저장된 주문 그대로예요. 위의 화살표 그림은 출력에 나온 이름으로 그렸어요." + RUNM)

o5 = O("156-05").split("\n")
o = d.page("res_missing", "2. 리소스", "없는 주문을 읽으면 오류가 와요. 서버는 그대로 있어요")
c = Code(96, 196, 1728, "await client.read_resource(\"orders://A9\")", title="stdio로 붙은 클라이언트에서", fs=30, sid="res_missing")
o.append(c.html())
t = Term(96, 196 + c.h + 30, 1728, out_rows(o5[0]), fs=30, title="출력", sid="res_missing")
o.append(t.html())
o.append(t.box(1, 0, "MCPError", ERR))
o.append(t.mark(2, 0, "A9 주문이 없어요.", ERR))
cy = 196 + c.h + 30 + t.h + 60
rr = [["도구가 실패하면", "isError: true인 결과 (3강)", "모델이 글을 읽고 다시 시도해요"],
      ["리소스가 없으면", "JSON-RPC 오류, 파이썬에서는 MCPError", "앱이 받아서 처리해요"]]
o.append(table(96, cy, 1728, [("", 380), ("받는 것", 700), ("누가 다뤄요", 648)], rr, fs=30, rowh=110, colors={(1, 1): ERR}, attrs=rise(3)))
d.save("res_missing", o, "없는 주문 A9를 읽어 봤어요. 클라이언트에서 MCPError가 나고, ResourceNotFoundError에 적은 문장이 그대로 와요. 3강의 도구 실패와 받는 모양이 달라요. 도구는 실패해도 isError가 true인 결과로 와서 모델이 읽고 다시 시도할 수 있었어요. 리소스는 앱이 고른 자료라서, 없으면 JSON-RPC 오류로 와요. 그래서 파이썬 Client는 예외로 올려요. 받은 앱이 try로 잡아서 화면에 주문이 없다고 띄우면 돼요. 이 출력은 임시 폴더의 서버 사본에 stdio로 붙어서 받았어요." + RUNM)

o = d.page("app_picks", "2. 리소스", "리소스는 앱이 읽어서 모델에게 보낼 메시지에 붙여요")
o.append(nbox(96, 240, 440, 200, "손님이 주문 화면을 열어요", Q, "A1", order=1, fs=28, mono=False))
o.append(arrow(544, 340, 712, 340, A, 2, 5, 16))
o.append(nbox(720, 240, 480, 200, "호스트 (앱)", A, 'read_resource("orders://A1")', order=2, fs=32, mono=False))
o.append(arrow(1208, 300, 1376, 300, RPC, 2, 5, 16))
o.append(nbox(1384, 240, 440, 200, "카페 서버", SRV, "orders.json에서 읽어요", order=2, fs=32, mono=False))
o.append(arrow(1376, 400, 1208, 400, RES, 3, 5, 16))
o.append(f'<div{rise(4)} style="position:absolute;left:720px;top:560px;width:1104px;box-sizing:border-box;padding:24px 32px;border-radius:16px;background:#FFFFFF;border:3px solid {A}">'
         + p(f"font-size:22px;font-weight:700;color:{A}", "모델에게 보내는 메시지")
         + p(f"margin-top:10px;font-family:{MONO};font-size:24px;line-height:1.5;color:{INK};white-space:pre-wrap",
             e('[자료] {"order_id": "A1", "menu": "라떼", "qty": 2, "total": 9000}\n[질문] 이 주문 언제 나와요?')) + '</div>')
o.append(arrow(960, 448, 960, 552, A, 4, 5, 16))
o.append(tag(204, 640, "모델은 이 자료를 부탁하지 않았어요 →", GRAY, 4, lead=False))
o.append(caption(880, "도구라면 모델이 find_order를 부를지 말지 정했을 거예요. 리소스는 앱이 처음부터 넣어요.", 5))
d.save("app_picks", o, "리소스가 실제로 쓰이는 모습을 그림으로 봐요. 손님이 앱에서 주문 화면 A1을 열어요. 앱은 손님이 무슨 주문을 보고 있는지 이미 알아요. 그래서 서버에서 orders://A1을 읽어, 모델에게 보낼 메시지에 자료로 붙여요. 모델은 이 주문 언제 나와요라는 질문과 주문 내용을 함께 받아요. 도구였다면 모델이 find_order를 부를지 말지부터 정해야 했을 거예요. 리소스는 그 고민을 앱이 대신해요. 아래 메시지의 모양은 이해를 돕는 그림이고, 실제로 어떻게 붙일지는 호스트마다 달라요.")

# =====================================================================================================================
# part 3: 프롬프트
# =====================================================================================================================
o = d.page("prompt_code", "3. 프롬프트", "@mcp.prompt()는 인자를 받아 요청문을 돌려주는 함수예요")
c = Code(96, 196, 1728, L(SV, 85, 97), title="cafe_server.py", fs=26, sid="prompt_code")
o.append(c.html())
o.append(c.mark(1, 0, "@mcp.prompt()", PR))
o.append(c.mark(2, 1, "review: str", PR))
o.append(c.mark(3, 1, 'tone: str = "친절하게"', PR))
o.append(c.band(4, 3, 12, PR, 0.16))
o.append(caption(196 + c.h + 40, "LLM API와 프롬프팅 4강의 네 칸 프롬프트예요. 서버에 두면 팀 모두가 같은 요청문을 써요.", 4))
d.save("prompt_code", o, "프롬프트는 미리 써 둔 요청문이에요. 함수 위에 @mcp.prompt()를 얹고, 요청문 글자를 돌려줘요. 인자 review는 기본값이 없어서 꼭 채워야 하고, tone은 기본값이 친절하게라서 안 채워도 돼요. 돌려주는 글은 LLM API와 프롬프팅 4강의 네 칸 프롬프트 모양이에요. 역할, 지시, 자료가 있고, 리뷰는 review 태그로 감쌌어요. 지시에 메뉴 가격은 menu://today 자료만 보고 말하라고 적어서, 앞에서 만든 리소스와 함께 쓰게 했어요. 이 요청문을 서버에 두면 팀원 누구나 같은 글을 메뉴에서 골라 써요.", part=("p3", "프롬프트"))

o = d.page("prompt_get", "3. 프롬프트", "get_prompt에 인자를 채우면 user 메시지 하나가 와요")
c = Code(96, 196, 1728, L(HC, 27, 31), title="http_client.py", fs=22, sid="prompt_get")
o.append(c.html())
rows = out_rows("\n".join(O1[8:]))
t = Term(96, 196 + c.h + 24, 1728, rows, fs=22, title="출력에서", sid="prompt_get")
o.append(t.html())
o.append(t.mark(1, 0, "('review', True)", PR))
o.append(t.mark(1, 0, "('tone', False)", GRAY))
o.append(t.mark(2, 1, "user", Q))
o.append(t.mark(3, t.find("친절하게"), "친절하게", PR))
o.append(t.mark(3, t.find("라떼가 고소해요!"), "라떼가 고소해요!", PR))
d.save("prompt_get", o, "http_client.py는 프롬프트 목록을 받아 인자마다 꼭 채워야 하는지 찍고, review만 채워서 프롬프트를 받아요. review는 True, tone은 False예요. 받은 결과는 역할이 user인 메시지 하나예요. tone을 안 채웠으니 기본값 친절하게가 들어갔고, 자료 칸에 우리가 넣은 리뷰가 들어갔어요. 서버는 요청문을 만들어 줄 뿐이고 모델을 부르지 않아요. 호스트가 이 메시지를 대화에 넣고 모델에게 보내면 그때 답글이 나와요." + RUNM)

o = d.page("prompt_args", "3. 프롬프트", "필수 인자를 빼면 거절하고, 선택 인자는 채운 대로 바뀌어요")
t = Term(96, 210, 1728, out_rows("\n".join(o5[1:])), fs=30, lh=1.7, title="stdio로 붙은 클라이언트에서", sid="prompt_args")
o.append(t.html())
o.append(t.box(1, 0, "Missing required arguments: {'review'}", ERR))
o.append(t.mark(2, 2, "정중하게 사과하며", PR))
c = Code(96, 210 + t.h + 40, 1728, 'await client.get_prompt("review_reply", {})\nawait client.get_prompt("review_reply", {"review": "자리가 좁아요.", "tone": "정중하게 사과하며"})', title="보낸 것", fs=30, lh=1.7, sid="prompt_args")
o.append(f'<div{rise(1)}>' + c.html() + '</div>')
o.append(caption(210 + t.h + 40 + c.h + 40, "프롬프트의 인자는 사람이 채우는 칸이에요. 호스트는 필수 칸을 비우면 묻게 할 수 있어요.", 3))
d.save("prompt_args", o, "인자를 하나도 안 넣고 review_reply를 받으려 하자, 서버가 review가 없다고 거절했어요. 기본값 없는 인자는 꼭 채워야 해요. 두 번째는 tone까지 채운 경우예요. 지시 칸의 친절하게 자리가 정중하게 사과하며로 바뀌었어요. 출력은 바뀐 지시 줄 하나만 찍었어요. 프롬프트 인자는 모델이 아니라 사람이 채우는 칸이에요. 그래서 호스트는 메뉴에서 프롬프트를 고르면 필수 칸을 입력하는 창을 띄울 수 있어요. 이 출력은 임시 폴더의 서버 사본에 stdio로 붙어서 받았어요." + RUNM)

o = d.page("human_picks", "3. 프롬프트", "프롬프트는 사람이 메뉴에서 골라 대화를 시작해요")
steps = [("사람", "메뉴에서 review_reply를 골라요", Q), ("사람", "review 칸에 리뷰를 붙여 넣어요", Q), ("호스트", "prompts/get으로 요청문을 받아요", RPC), ("호스트", "user 메시지로 모델에게 보내요", A), ("모델", "사장님 답글 두 문장을 써요", A)]
for k, (who, what, col) in enumerate(steps):
    y = 220 + k * 130
    o.append(f'<div{rise(1 + k)}{DIM("hp")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:110px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 36px">'
             + p(f"width:60px;flex:none;font-size:40px;font-weight:900;color:{col}", str(k + 1))
             + p(f"width:200px;flex:none;font-size:32px;font-weight:700;color:{col}", e(who))
             + p(f"flex:1;font-size:32px;color:{INK}", e(what)) + '</div>')
d.save("human_picks", o, "프롬프트가 쓰이는 순서를 그림으로 봐요. 사람이 호스트 메뉴에서 리뷰 답글 쓰기를 골라요. Claude Code라면 슬래시 명령 목록에 서버의 프롬프트가 나와요. 리뷰를 붙여 넣으면 호스트가 서버에 prompts/get을 보내 요청문을 받아요. 그 요청문을 user 메시지로 대화에 넣고 모델에게 보내요. 모델이 답글을 써요. 언제 이 요청문을 쓸지는 처음부터 사람이 정했어요. 도구는 모델이, 리소스는 앱이, 프롬프트는 사람이 고른다는 1파트 표의 마지막 줄이에요. 이 장은 흐름을 보여 주려고 그린 그림이에요.")

# =====================================================================================================================
# part 4: HTTP로 열기
# =====================================================================================================================
o = d.page("http_code", "4. HTTP로 열기", "--http를 붙여 켜면 8000번 주소에서 기다려요")
c = Code(96, 196, 1728, L(SV, 100, 106), title="cafe_server.py", fs=22, sid="http_code")
o.append(c.html())
o.append(c.mark(1, 4, '"streamable-http"', RPC))
o.append(c.mark(2, 4, 'host="127.0.0.1"', SET))
rows = [("cmd", "uv run cafe_server.py --http")] + out_rows(O("156-06"))
t = Term(96, 196 + c.h + 30, 1728, rows, fs=24, title="터미널 1 · 켜 두는 서버", sid="http_code")
o.append(t.html())
o.append(t.mark(3, t.find("Uvicorn running"), "http://127.0.0.1:8000", RPC))
o.append(t.tag(3, t.find("Uvicorn running"), "주소 끝에 /mcp를 붙여 써요", RPC, size=22))
o.append(caption(196 + c.h + 30 + t.h + 40, "이 터미널은 켜 둔 채로, 다른 터미널에서 클라이언트를 실행해요.", 4))
d.save("http_code", o, "파일 맨 아래에서 실행할 때 --http가 붙었는지 봐요. 붙었으면 mcp.run에 streamable-http를 주고, host와 port를 적어요. host 127.0.0.1은 이 컴퓨터 안에서만 받겠다는 뜻이에요. 켜면 Docker와 데이터베이스 과목에서 본 것 같은 웹 서버 기록이 찍혀요. 파이썬 웹 서버 uvicorn이 8000번에서 기다린다는 줄이 보여요. MCP 주소는 여기에 /mcp를 붙인 http://127.0.0.1:8000/mcp예요. stdio와 달리 이 서버는 클라이언트가 켜고 끄지 않아요. 터미널을 켜 둔 채로 다른 터미널에서 붙어요." + RUNM, part=("p4", "HTTP로 열기"))

o = d.page("http_client", "4. HTTP로 열기", "HTTP 서버에는 Client에 주소만 넘겨요")
c1 = Code(96, 210, 1728, 'server = StdioServerParameters(command=sys.executable, args=["cafe_server.py"])\nasync with Client(server) as client:', title="stdio (2·3강)", fs=32, lh=1.8, sid="http_client")
o.append(c1.html())
c2 = Code(96, 210 + c1.h + 40, 1728, L(HC, 6, 6) + "\n\nasync with Client(URL) as client:", title="HTTP (http_client.py)", fs=32, lh=1.8, sid="http_client")
o.append(f'<div{rise(1)}>' + c2.html() + '</div>')
o.append(c2.mark(2, 0, '"http://127.0.0.1:8000/mcp"', RPC))
o.append(c2.mark(2, 2, "Client(URL)", RPC))
o.append(caption(210 + c1.h + 40 + c2.h + 50, "그 뒤의 read_resource, call_tool, get_prompt는 두 방식이 똑같아요.", 3))
d.save("http_client", o, "stdio와 HTTP 클라이언트의 차이는 Client를 만드는 한 줄뿐이에요. stdio에서는 서버를 켜는 명령을 줬어요. HTTP에서는 이미 켜져 있는 서버의 주소를 줘요. 그다음 쓰는 함수는 같아요. 2파트와 3파트의 http_client.py 출력이 바로 이 HTTP 클라이언트로 받은 거예요. 주소로 붙으니 같은 서버에 여러 클라이언트가 동시에 붙을 수도 있어요. 다음 장에서 이 클라이언트가 실제로 보내는 HTTP 요청을 curl로 직접 보내 봐요.")

CURL = ['curl -s -i -X POST http://127.0.0.1:8000/mcp \\', '  -H "content-type: application/json" \\', '  -H "accept: application/json, text/event-stream" \\',
        '  -H "mcp-protocol-version: 2026-07-28" \\', '  -H "mcp-method: resources/read" -H "mcp-name: menu://today" \\',
        '''  -d '{"jsonrpc":"2.0","id":1,"method":"resources/read","params":{"uri":"menu://today",...}}\'''']
o = d.page("curl", "4. HTTP로 열기", "클라이언트가 보내는 것도 결국 HTTP POST 한 번이에요")
c = Code(96, 196, 1728, "\n".join(CURL), title="터미널 2 (본문의 _meta는 줄였어요)", lang="sh", fs=25, sid="curl")
o.append(c.html())
o.append(c.mark(1, 4, "mcp-method: resources/read", SET))
o.append(c.mark(1, 4, "mcp-name: menu://today", SET))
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
o.append(t.mark(3, t.find("\\uc544"), "\\uc544\\uba54\\ub9ac\\uce74\\ub178", GRAY))
o.append(caption(196 + c.h + 24 + t.h + 36, "\\uc544…는 '아메리카노'예요. JSON은 한글을 이렇게 적기도 해요.", 3))
d.save("curl", o, "파이썬 클라이언트가 보내는 것도 결국 /mcp 주소로 가는 HTTP POST 한 번이에요. FastAPI 과목에서 본 curl로 직접 보냈어요. 본문은 2강에서 본 JSON-RPC 한 줄이고, 지면 때문에 _meta 부분은 줄여 적었어요. 헤더의 mcp-method와 mcp-name은 본문의 method와 이름을 겉에 한 번 더 적은 거예요. 앞단의 서버가 본문을 열지 않고도 요청을 나눠 보내거나 막을 수 있게 해요. 응답은 200 OK에 JSON 한 줄이에요. 옛 판에서는 응답 헤더로 mcp-session-id를 받아 다음 요청마다 붙였는데, 지금은 없어요. 한글이 역슬래시 u로 보이는 건 JSON이 글자를 번호로 적은 것이라 같은 글자예요." + RUNM)

o = d.page("header_mismatch", "4. HTTP로 열기", "헤더와 본문의 method가 다르면 400으로 거절해요")
c = Code(96, 210, 1728, '  -H "mcp-method: tools/call" -H "mcp-name: find_order" \\\n  -d \'{"jsonrpc":"2.0","id":1,"method":"resources/read",...}\'', title="앞 장 명령에서 헤더만 바꿨어요", lang="sh", fs=32, lh=1.7, sid="header_mismatch")
o.append(c.html())
o.append(c.mark(1, 0, "mcp-method: tools/call", ERR))
o.append(c.mark(1, 1, '"method":"resources/read"', RPC))
t = Term(96, 210 + c.h + 30, 1728, out_rows(O("156-04"), "json"), fs=23, lh=1.9, title="응답", sid="header_mismatch")
o.append(t.html())
o.append(t.box(2, 0, "400 Bad Request", ERR))
o.append(t.mark(3, t.find("does not match"), "mcp-method header does not match the request body's method", ERR))
o.append(caption(210 + c.h + 30 + t.h + 40, "겉과 속이 다르면 앞단이 잘못 나눠 보낼 수 있어서 서버가 막아요. SDK의 Client는 둘을 늘 같게 적어요.", 4))
d.save("header_mismatch", o, "앞 장의 curl에서 본문은 그대로 두고 mcp-method 헤더만 tools/call로 바꿔 보냈어요. 서버가 400 Bad Request로 거절했어요. 헤더의 method가 본문의 method와 맞지 않는다고 해요. 헤더는 앞단에서 보고 판단하는 겉봉투인데, 겉봉투와 내용이 다르면 읽기 요청인 척 쓰기 요청을 통과시키는 일이 생길 수 있어요. 그래서 서버가 둘을 맞춰 봐요. -32020은 MCP가 정한 오류 번호예요. 직접 curl로 보낼 때만 겪는 일이고, SDK의 Client를 쓰면 둘을 늘 같게 적어 줘요." + RUNM)

# =====================================================================================================================
# part 5: 세션이 없다는 것
# =====================================================================================================================
o = d.page("two", "5. 세션이 없다는 것", "8000번에서 주문하고 8001번에서 찾아도 찾아져요")
o.append(nbox(96, 285, 420, 150, "two_servers.py", RPC, order=1, fs=30))
o.append(nbox(760, 200, 400, 120, "서버 :8000", SRV, order=1, fs=30))
o.append(nbox(760, 400, 400, 120, "서버 :8001", SRV, order=1, fs=30))
o.append(nbox(1404, 300, 420, 120, "orders.json", SET, "두 서버가 같이 써요", order=1, fs=30))
o.append(arrow(524, 330, 752, 262, CALL, 2, 5, 16))
o.append(label(620, 244, "place_order", CALL, 2, size=22))
o.append(arrow(524, 390, 752, 458, CALL, 3, 5, 16))
o.append(label(620, 480, "find_order A2", CALL, 3, size=22))
o.append(line(1, 1168, 260, 1396, 340, SET, 3, dash=True))
o.append(line(1, 1168, 460, 1396, 380, SET, 3, dash=True))
rows = [("cmd", "uv run two_servers.py")] + out_rows(O("156-02"))
t = Term(96, 610, 1728, rows, fs=32, title="터미널 3 · 서버 두 대를 켜 둔 채로", sid="two")
o.append(t.html())
o.append(t.mark(2, 1, "8000번 서버에서 주문", CALL))
o.append(t.mark(3, 2, "8001번 서버에서 찾기", CALL))
o.append(t.mark(3, 2, "'A2'", RES))
d.save("two", o, "같은 cafe_server.py를 8000번과 8001번에 하나씩 켰어요. src/two_servers.py는 8000번 서버에 레몬 에이드 한 잔을 주문하고, 받은 번호 A2로 8001번 서버에서 주문을 찾아요. 앞에서 http_client.py가 A1을 저장해 둬서 A2예요. 주문을 받은 서버와 찾은 서버가 다른데도 찾았어요. 주문 번호는 도구 인자로 오갔고, 주문 내용은 두 서버가 같이 쓰는 orders.json에 있었으니까요. 어느 서버도 이 손님이 아까 무엇을 했는지 기억할 필요가 없었어요. 2강에서 그림으로 본 2026-07-28판의 모습을 직접 확인한 거예요." + RUNM, part=("p5", "세션이 없다는 것"))

o = d.page("memory", "5. 세션이 없다는 것", "주문을 서버 메모리에 두면 다른 서버는 찾지 못해요")
c = Code(96, 196, 1728, "MEMORY: dict = {}          # 파일 대신 서버 안의 변수\n\ndef load_orders() -> dict:\n    return MEMORY", title="임시 폴더에서 고쳐 본 사본", fs=30, sid="memory", hl={0: ERR})
o.append(c.html())
rows = out_rows(O("156-09"))
t = Term(96, 196 + c.h + 30, 1728, rows, fs=32, lh=1.6, title="출력 · 사본을 8000번과 8001번에 켜 두고 주문하고 찾았어요", sid="memory")
o.append(t.html())
o.append(t.mark(1, 0, "8000번 서버에서 주문", CALL))
o.append(t.box(2, 1, "A1 주문이 없어요.", ERR))
o.append(t.mark(3, 2, "8000번 서버에서 찾기", RES))
o.append(caption(196 + c.h + 30 + t.h + 40, "이어지는 상태는 서버 변수가 아니라 도구 인자와 파일, 데이터베이스에 둬요.", 4))
d.save("memory", o, "같은 실험을 이번에는 주문을 파일 대신 서버 안의 변수에 두는 사본으로 해 봤어요. 8000번에서 주문한 A1을 8001번에서 찾으니 주문이 없다고 해요. 두 서버는 따로 켜진 프로그램이라 변수를 나눠 쓰지 않아요. 주문을 받은 8000번에서 찾으면 나와요. 손님이 늘어 서버를 여러 대 두면 다음 요청이 어느 서버로 갈지 몰라요. 그래서 이어지는 상태는 도구 인자와 파일, 데이터베이스에 둬요. 이 출력은 tools/gen_slides_extra.py가 임시 폴더의 사본으로 two_servers.py와 같은 순서로 부르고, 8000번에 한 번 더 물어 받았어요." + RUNM)

rr = [["주문 번호, 고른 메뉴", "도구 인자로 매번 보내요", "order_id=\"A1\""],
      ["주문 내용", "파일이나 데이터베이스", "orders.json (3강)"],
      ["오늘 메뉴", "리소스로 읽어요", "menu://today"],
      ["누가 보냈는지", "요청마다 인증 정보 (5강 그림)", "로그인 토큰"]]
o = d.page("where_state", "5. 세션이 없다는 것", "이어지는 정보는 서버가 기억하지 않고 요청과 저장소에 둬요")
o.append(table(96, 210, 1728, [("이어지는 정보", 520), ("어디에 둘까", 680), ("카페 서버에서", 528)], rr, fs=30, rowh=120,
               mono_cols=(2,), colors={(0, 1): CALL, (1, 1): SET, (2, 1): RES, (3, 1): SET}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "서버를 껐다 켜도, 몇 대로 늘려도 같은 답이 나와요.", 2))
d.save("where_state", o, "그럼 대화가 이어지면서 필요한 정보는 어디에 둘까요. 주문 번호나 고른 메뉴처럼 짧은 값은 도구 인자로 매번 보내요. 모델은 대화 안에서 번호를 기억하고 있다가 다시 넣어 줘요. 주문 내용처럼 남겨야 하는 것은 파일이나 데이터베이스에 둬요. 오늘 메뉴처럼 앱이 넣을 자료는 리소스로 읽어요. 누가 보낸 요청인지는 요청마다 인증 정보를 붙여서 알아요. 인증은 5강에서 그림으로 봐요. 이렇게 하면 서버는 요청 하나만 보고 답할 수 있어요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
rr = [["켜는 쪽", "호스트가 서버를 하위 프로그램으로", "서버를 먼저 켜 두고 주소로 붙어요"],
      ["주소", "없어요 (명령으로 켜요)", "http://127.0.0.1:8000/mcp"],
      ["붙는 클라이언트", "켠 호스트 하나", "여러 클라이언트"],
      ["어디서", "내 컴퓨터 안", "같은 컴퓨터, 사내망, 인터넷"],
      ["조심할 것", "stdout에 print 금지 (2강)", "열 주소(host)와 인증 (5강)"]]
o = d.page("compare", "6. 비교와 오류", "stdio는 내 컴퓨터 안에서, HTTP는 여럿이 주소로 붙을 때 써요")
o.append(table(96, 210, 1728, [("", 380), ("stdio", 640), ("Streamable HTTP", 708)], rr, fs=28, rowh=110, attrs=STAGGER(1, 80)))
o.append(caption(210 + table_h(rr, 110) + 40, "Claude Code에 내 서버를 붙일 땐 stdio, 팀이 같이 쓰는 서버는 HTTP가 흔해요.", 2))
d.save("compare", o, "두 방식을 나란히 봐요. stdio는 호스트가 서버를 켜고 끄고, 표준 입출력으로 말해요. 주소가 없고 그 호스트 하나만 붙어요. 그래서 내 컴퓨터의 파일을 다루는 서버나 혼자 쓰는 서버에 맞아요. HTTP는 서버를 먼저 켜 두고 여러 클라이언트가 주소로 붙어요. 팀이 같이 쓰는 서버, 회사 시스템 앞에 세우는 서버에 맞아요. 대신 누가 붙을 수 있는지 신경 써야 해요. 오늘은 127.0.0.1로만 열어서 내 컴퓨터 안에서만 붙어요.", part=("p6", "비교와 오류"))

o = d.page("port_busy", "6. 비교와 오류", "8000번을 이미 쓰고 있으면 address already in use가 나요")
rows = [("cmd", "uv run cafe_server.py --http")] + out_rows(O("156-07"))
t = Term(96, 200, 1728, rows, fs=23, lh=1.7, title="터미널 · 8000번 서버를 하나 더 켰을 때", sid="port_busy")
o.append(t.html())
o.append(t.box(1, t.find("[Errno 98]"), "address already in use", ERR))
o.append(t.rows_band(2, t.find("Waiting for application shutdown"), t.find("Application shutdown complete"), GRAY, 0.25))
fx = Code(96, 200 + t.h + 40, 1728, "uv run cafe_server.py --http --port 8002", title="고치기 · 켜 둔 서버를 끄거나 다른 포트로", lang="sh", fs=36, sid="port_busy")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
d.save("port_busy", o, "서버를 켜 둔 걸 잊고 같은 명령을 한 번 더 쳤어요. 시작 줄이 몇 개 찍히다가 address already in use가 나고, 스스로 정리하고 꺼져요. 앞의 번호는 리눅스에서 98, 맥에서 48이에요. 번호가 달라도 뒤의 글로 알아봐요. 한 포트는 프로그램 하나만 쓸 수 있어요. Docker와 데이터베이스 과목에서 컨테이너 포트가 겹쳤을 때와 같은 일이에요. 켜 둔 서버 터미널에서 Ctrl+C로 끄거나, --port로 다른 번호를 줘요. 다른 번호로 켜면 클라이언트 주소의 포트도 같이 바꿔요." + RUNM)

o = d.page("no_mcp_path", "6. 비교와 오류", "주소 끝 /mcp를 빠뜨리면 Not Found가 와요")
c = Code(96, 210, 1728, 'async with Client("http://127.0.0.1:8000") as client:   # /mcp가 없어요', title="find_order를 부르려다", fs=34, sid="no_mcp_path", hl={0: ERR})
o.append(c.html())
t = Term(96, 210 + c.h + 30, 1728, out_rows(O("156-08")), fs=38, title="출력 (예외 묶음 안의 마지막 예외)", sid="no_mcp_path")
o.append(t.html())
o.append(t.box(1, 0, "Not Found", ERR))
fx = Code(96, 210 + c.h + 30 + t.h + 40, 1728, 'URL = "http://127.0.0.1:8000/mcp"', title="고치기", fs=36, sid="no_mcp_path", hl={0: RES})
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
o.append(caption(210 + c.h + 30 + t.h + 40 + fx.h + 40, "서버는 켜져 있어요. 문을 잘못 두드렸을 뿐이에요. 서버가 꺼져 있으면 연결 자체가 안 돼요.", 3))
d.save("no_mcp_path", o, "서버를 켜 두고 주소에서 /mcp만 빠뜨려 붙어 봤어요. 파이썬 오류는 여러 예외를 묶은 ExceptionGroup으로 나오는데, 그 안쪽 마지막 예외가 MCPError Not Found예요. 서버는 켜져 있지만 / 주소에는 MCP가 없어서 404를 돌려준 거예요. FastAPI 과목에서 본 그 404예요. 서버가 아예 꺼져 있을 때는 연결하지 못했다는 다른 오류가 나요. 두 메시지를 구분하면 서버를 켤지 주소를 고칠지 바로 알 수 있어요." + RUNM)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
rr = [["사내 문서", "리소스", "docs://규정/휴가처럼 주소로. 앱이 화면에 맞는 문서를 넣어요"],
      ["팀 공용 요청문", "프롬프트", "회의록 정리, 장애 보고처럼 늘 같은 모양으로 쓰는 글"],
      ["사내 시스템 조회와 처리", "도구", "읽기는 넉넉히, 쓰기는 적게 (3강)"],
      ["팀이 같이 쓰는 서버", "HTTP", "사내망에서만 열고 인증을 붙여요 (5강)"]]
o = d.page("x_shared", "7. 실제 상황", "회사에서는 문서는 리소스로, 정해진 글은 프롬프트로 열어요")
o.append(table(96, 210, 1728, [("무엇을", 460), ("무엇으로", 260), ("어떻게", 1008)], rr, fs=28, rowh=120,
               colors={(0, 1): RES, (1, 1): PR, (2, 1): CALL, (3, 1): RPC}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "같은 서버에서 셋을 같이 열 수 있어요. 오늘의 카페 서버처럼요.", 2))
d.save("x_shared", o, "회사에서 MCP 서버를 열 때 셋을 어떻게 나누는지 예를 들어 봐요. 사내 규정 같은 문서는 리소스로 열어요. 휴가 신청 화면을 연 직원에게는 앱이 휴가 규정을 넣어 주면 돼요. 회의록 정리나 장애 보고처럼 팀이 늘 같은 모양으로 쓰는 글은 프롬프트로 열어서 누구나 메뉴에서 골라요. 사내 시스템을 조회하고 처리하는 일은 3강처럼 도구로 열어요. 팀이 같이 쓰려면 HTTP로 띄우는데, 이때는 누가 붙을 수 있는지가 가장 중요해요. 표의 주소와 글은 예시예요.", part=("p7", "실제 상황"))

o = d.page("x_lan", "7. 실제 상황", "연습 서버는 127.0.0.1로만 열어요. 0.0.0.0은 모두에게 열려요")
o.append(nbox(96, 260, 560, 170, 'host="127.0.0.1"', RES, "이 컴퓨터 안에서만 붙어요", order=1, fs=32))
o.append(nbox(96, 560, 560, 170, 'host="0.0.0.0"', ERR, "같은 와이파이의 누구나 붙어요", order=2, fs=32))
o.append(nbox(1100, 260, 724, 170, "내 클라이언트", RPC, "http://127.0.0.1:8000/mcp", order=1, fs=32, mono=False))
o.append(arrow(1092, 345, 664, 345, RES, 1, 5, 16))
for k, y in enumerate((520, 620, 720)):
    o.append(nbox(1100, y, 724, 90, ("옆자리 노트북", "카페 손님 휴대폰", "모르는 기기")[k], ERR, order=2, fs=26, mono=False))
    o.append(arrow(1092, y + 45, 664, 645, ERR, 2, 4, 14, dash=True))
o.append(caption(860, "place_order가 열린 서버를 모두에게 열면, 누구나 주문을 넣을 수 있어요. 밖에 열 때는 5강의 인증이 먼저예요.", 3))
d.save("x_lan", o, "HTTP로 열 때 host 값이 무엇을 뜻하는지 봐요. 127.0.0.1은 이 컴퓨터 자신이라서 내 컴퓨터 안의 클라이언트만 붙어요. 0.0.0.0으로 열면 이 컴퓨터의 모든 네트워크에 열려서, 같은 와이파이에 있는 옆자리 노트북이나 카페 손님 휴대폰도 주소만 알면 붙어요. 우리 서버에는 주문을 넣는 place_order가 있으니, 누구나 주문을 넣을 수 있게 돼요. 그래서 연습은 127.0.0.1로만 열어요. 밖에 열어야 하면 누가 보낸 요청인지 확인하는 인증을 먼저 붙여요. 5강에서 그림으로 봐요. 이 장은 그린 그림이에요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["address already in use (번호는 맥 48, 리눅스 98)", "8000번을 다른 프로그램이 써요", "켜 둔 서버를 끄거나 --port 8002"],
           ["MCPError: Not Found", "주소 끝 /mcp를 빠뜨렸어요", "http://127.0.0.1:8000/mcp"],
           ["HTTP/1.1 400 Bad Request", "헤더 mcp-method와 본문 method가 달라요", "둘을 같게, 아니면 SDK Client"],
           ["MCPError: Missing required arguments", "프롬프트의 필수 인자를 안 채웠어요", "기본값 없는 인자는 꼭 채워요"],
           ["MCPError: A9 주문이 없어요.", "없는 주소의 리소스를 읽었어요", "앱에서 try로 잡아 안내해요"],
           ["다른 서버에서 주문이 없어요", "주문을 서버 변수에 뒀어요", "파일이나 데이터베이스에 둬요"]],
          "오늘 만난 메시지와 증상을 모았어요. 위 다섯 줄은 실제로 받은 메시지예요. 마지막 줄은 오류 없이 조용히 틀리는 경우라 서버를 여러 대 둘 때 꼭 떠올려요. 서버가 아예 꺼져 있으면 연결 자체가 안 된다는 오류가 나요.",
          cols=(("메시지·증상", 680), ("원인", 540), ("해결", 508)), fs=22, rowh=100)
d.recap([("앱이 넣을 자료", "@mcp.resource", '@mcp.resource("menu://today")', RES),
         ("주소에 빈칸이 있는 자료", "주소 틀", '@mcp.resource("orders://{order_id}")', RES),
         ("사람이 고를 요청문", "@mcp.prompt", "def review_reply(review: str, tone: str = \"친절하게\")", PR),
         ("여럿이 주소로 붙게", "streamable-http", 'mcp.run("streamable-http", host="127.0.0.1", port=8000)', RPC),
         ("주소로 붙어요", "Client(URL)", 'Client("http://127.0.0.1:8000/mcp")', RPC),
         ("이어지는 상태", "인자와 저장소", "order_id 인자, orders.json", SET)],
        "5강에서는 실행 전에 되묻는 도구, MCP 도구를 모델 루프에 잇기, 나쁜 서버의 숨은 지시를 봐요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 앱이 골라 넣을 자료는 리소스, 주소에 번호가 들어가면 주소 틀로 만들어요. 사람이 메뉴에서 고를 요청문은 프롬프트예요. 여럿이 같이 쓸 서버는 streamable-http로 켜 두고 Client에 주소를 넘겨요. 이어지는 상태는 서버 변수가 아니라 인자와 저장소에 둬요. 다음 강의에서는 이 서버를 모델과 다시 잇고, 안전하게 쓰는 법을 배워요.")
d.cheatsheet("리소스, 프롬프트, HTTP",
             ("서버 코드", SRV, [("@mcp.resource(주소)", "앱이 읽는 자료"), ("{order_id}", "주소 틀의 빈칸 = 함수 인자"), ("ResourceNotFoundError", "없는 리소스 알리기"),
                               ("@mcp.prompt()", "인자를 받는 요청문"), ("streamable-http", "HTTP로 열기, 주소 끝 /mcp"), ("127.0.0.1", "이 컴퓨터 안에서만")]),
             ("클라이언트", RPC, [("list_resources()", "고정 리소스 목록"), ("list_resource_templates()", "주소 틀 목록"), ("read_resource(주소)", "리소스 읽기"),
                               ("get_prompt(이름, 인자)", "요청문 받기 (user 메시지)"), ("Client(URL)", "HTTP 서버에 붙기"), ("mcp-method 헤더", "본문 method와 같아야 해요")]),
             "왼쪽은 서버에 더한 것, 오른쪽은 클라이언트에서 쓴 함수와 헤더예요. 맨 아래 두 줄, 127.0.0.1과 mcp-method 헤더는 HTTP로 열 때만 신경 쓰면 돼요. 5강에서는 이 클라이언트를 모델 루프에 이어서, 모델이 MCP 서버의 도구를 직접 고르게 해요.", kw=(370, 400))

PARTS = [("Lightbulb", Q, "들어가기", "three", "big"), ("Book", RES, "리소스", "res_code", "app_picks"), ("Chat", PR, "프롬프트", "prompt_code", "human_picks"),
         ("Link", RPC, "HTTP로 열기", "http_code", "header_mismatch"), ("Database", SET, "세션이 없다는 것", "two", "where_state"),
         ("Warning", ERR, "비교와 오류", "compare", "no_mcp_path"), ("Star", SRV, "실제 상황", "x_shared", "x_lan")]
WANT = ["cover", "toc", "three", "big", "res_code", "res_list", "template", "res_missing", "app_picks", "prompt_code", "prompt_get", "prompt_args", "human_picks",
        "http_code", "http_client", "curl", "header_mismatch", "two", "memory", "where_state", "compare", "port_busy", "no_mcp_path", "x_shared", "x_lan",
        "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 서버가 주는 세 가지를 누가 고르는지와 오늘의 그림이에요. 2파트는 리소스와 주소 틀, 3파트는 프롬프트예요. 4파트는 같은 서버를 HTTP로 열고 curl로 한 줄 보내요. 5파트는 서버 두 대로 세션이 없다는 걸 확인하고, 6파트는 stdio와 HTTP 비교와 오류, 7파트는 회사에서 쓰는 모습이에요.")
