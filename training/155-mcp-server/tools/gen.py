"""Generates every slide of "MCP 서버 만들기" (도구 호출과 MCP 3강) and slides/deck.json.

Story: lesson 2's ten-line server grows into a cafe server with four tools. Part 1 maps the four tools and runs the test
client over the whole server once. Part 2 is the read tools: ToolError, a Literal that turns into an enum and rejects
'토요일' before the function runs, and the read-only hint. Part 3 is the write tool: the Order model, Field ranges in the
inputSchema, the outputSchema and structuredContent, orders.json after two orders, find_order. Part 4 is failure: a
menu not on the list, qty 0, a missing order, set against lesson 1's KeyError that stopped the program. Part 5 reads
the Inspector command and picks between the test client and Inspector. Part 6 registers the server in Claude Code,
local and project scope. Part 7 is a relative path that puts orders.json in the wrong folder, and which tools a
company should open.

Every output is real: tools/gen_responses.py (README, 155-01..05) and tools/gen_slides_extra.py (155-06..13) ran mcp
2.4.0, MCP Inspector 2.20.0 (npx, Node.js 22) and Claude Code 2.1.353. No model is called. Schemas shown on one or a
few lines are the same JSON as 155-06, re-indented with json; the notes say so. The page about lesson 1 reads
153-tool-calling/tools/out/153-09.txt.

Colors, the same in all five decks of 도구 호출과 MCP: user question orange (OR), model teal (TEAL), tool call purple
(PUR), tool result and the server green (GR), tool description and schema slate (SLATE), JSON-RPC messages and the
client blue (BL), errors red (RED), settings, permissions and hints magenta (MAG).

Stageshow principles (SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the code, the Inspector output or one table; labels are leader tags on the real words
2. same-color pairs tie a line of Python to the JSON it became (Literal to enum, Field to minimum and maximum)
3. say it once: the caption carries the one thing the picture does not, the notes carry the rest
4. a comparison changes one thing (ToolError and KeyError, local and project scope, an absolute and a relative path)
5. real strings only where the story is; long Inspector output is cut to the lines the slide is about, and says so
Usage: python3 tools/gen.py slides
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403


_out_rows = out_rows


def out_rows(text, kind="out", keep=None):
    """llmdeck.out_rows, but a line that says "isError": false is a success, so it keeps its color instead of red."""
    return [(kind if k == "err" and ('"isError": false' in t or '"isError":false' in t) else k, t) for k, t in _out_rows(text, kind, keep)]

d = Deck(sys.argv[1], "MCP 서버 만들기", subject="도구 호출과 MCP", n=3)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, CALL, RES, DESC, RPC, ERR, SET = OR, TEAL, PUR, GR, SLATE, BL, RED, MAG
SRV = GR
RUNM = " 출력은 모델 없이 mcp 2.4.0과 MCP Inspector 2.20.0으로 실제로 실행한 결과예요."
INS = "npx -y @modelcontextprotocol/inspector --cli uv run cafe_server.py \\"


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


SV = src("cafe_server.py").split("\n")


def L(a, b):
    """Lines a..b (1-based) of cafe_server.py."""
    return "\n".join(SV[a - 1:b])


def pj(o, ind=0, width=60):
    one = json.dumps(o, ensure_ascii=False, separators=(", ", ": "))
    if not isinstance(o, (dict, list)) or len(one) + ind <= width:
        return [one]
    items = list(o.items()) if isinstance(o, dict) else [(None, v) for v in o]
    out = ["{" if isinstance(o, dict) else "["]
    for k, (key, v) in enumerate(items):
        sub = pj(v, ind + 2, width)
        sub[0] = (json.dumps(key, ensure_ascii=False) + ": " if key is not None else "") + sub[0]
        if k < len(items) - 1:
            sub[-1] += ","
        out += ["  " + l for l in sub]
    out.append("}" if isinstance(o, dict) else "]")
    return out


def side(c, order, i, text, color, x=None, w=None, size=26):
    return tag(x or (c.x + c.w + 28), c.y(i), e(text), color, order, size, w=w)


def unwrap_n(rows):
    """Breaks a JSON string row at its written \\n escapes (the escapes stay visible), so a long error text reads as lines."""
    out = []
    for k, t in rows:
        if "\\n" not in t:
            out.append((k, t))
            continue
        pad = " " * (len(t) - len(t.lstrip()) + 10)
        parts = t.split("\\n")
        for j, part in enumerate(parts):
            out.append((k, (part if j == 0 else pad + part) + ("\\n" if j < len(parts) - 1 else "")))
    return out


TOOLS6 = {t["name"]: t for t in json.loads(O("155-06"))["tools"]}

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (n_, ro) in enumerate((("get_price", True), ("get_hours", True), ("place_order", False), ("find_order", True))):
    y = 240 + k * 100
    art.append(p(f"position:absolute;left:1120px;top:{y}px;padding:10px 20px;border-radius:12px;background:#252C3A;border:3px solid {'#7EE787' if ro else '#F29AC6'};"
                 f"font-family:{MONO};font-size:30px;font-weight:700;color:#DCE6FF;white-space:pre", e(n_), rise(1) + DELAY(k * 90)))
    art.append(p(f"position:absolute;left:1440px;top:{y + 12}px;font-size:26px;font-weight:700;color:{'#7EE787' if ro else '#F29AC6'};white-space:nowrap",
                 "읽기만" if ro else "쓰기", fade(2) + DELAY(k * 90)))
d.cover(["MCP 서버", "만들기"], ["주문을 받고, 범위를 막고,", "실패를 알리는 카페 서버"], art,
        "2강의 열 줄짜리 서버를 쓸 만한 카페 서버로 키워요. 오른쪽이 오늘 만들 도구 네 개예요. 셋은 무언가를 읽기만 하고, place_order 하나만 주문을 저장해요. 오늘은 인자를 받을 때 범위 밖 값을 막는 법, 결과를 프로그램이 바로 쓸 모양으로 돌려주는 법, 실패를 알리는 법을 배워요. 다 만든 서버는 MCP Inspector로 하나씩 불러 보고, Claude Code에 등록해서 연결까지 확인해요. 오늘도 모델은 부르지 않아요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("from_ten", "1. 들어가기", "도구 네 개 중 place_order 하나만 무언가를 바꿔요")
rows4 = [("get_price(menu)", "읽기만", '"라떼은(는) 4500원이에요."'), ("get_hours(day)", "읽기만", '"오전 10시부터 오후 8시까지"'),
         ("place_order(menu, qty)", "쓰기", "Order → orders.json에 저장"), ("find_order(order_id)", "읽기만", "Order 또는 실패")]
for k, (sig, kind, res_) in enumerate(rows4):
    y = 230 + k * 150
    col = SET if kind == "쓰기" else RES
    o.append(chip(96, y, sig, CALL, rise(1) + DELAY(k * 90), fs=32))
    o.append(p(f"position:absolute;left:700px;top:{y + 8}px;font-size:30px;font-weight:700;color:{col};white-space:nowrap", kind, rise(1) + DELAY(k * 90)))
    o.append(arrow(840, y + 32, 960, y + 32, col, 2, 4, 14, wipe=True))
    o.append(p(f"position:absolute;left:980px;top:{y + 11}px;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:nowrap", e(res_), fade(2)))
o.append(outline(3, 80, 214 + 2 * 150, 1744, 100, SET, 4, 14))
o.append(caption(860, "쓰기 도구는 모델이 잘못 부르면 진짜 주문이 생겨요. 그래서 인자를 더 꼼꼼히 막아요.", 3))
d.save("from_ten", o, "오늘 만들 카페 서버의 지도예요. get_price와 get_hours는 1강부터 써 온 가격과 영업시간 도구예요. place_order는 메뉴와 잔 수를 받아 주문을 저장하고 주문 번호와 합계를 돌려줘요. find_order는 주문 번호로 저장된 주문을 찾아요. 넷 중 셋은 읽기만 하고, place_order 하나만 서버 밖에 흔적을 남겨요. 쓰기 도구는 모델이 잘못 부르면 진짜 주문이 생기니까, 오늘 배우는 범위 막기와 실패 알리기를 특히 꼼꼼히 붙여요. 오른쪽 결과 글자는 이 서버 코드가 돌려주는 모양이에요.", part=("p1", "들어가기"))

o = d.page("run_client", "1. 들어가기", "시험 클라이언트로 서버 전체를 한 번 훑어봐요")
rows = [("cmd", "uv run test_client.py")] + out_rows(O("155-01"))
t = Term(96, 196, 1728, rows, fs=28, title="터미널", sid="run_client")
o.append(t.html())
o.append(t.rows_band(1, t.find("- get_price"), t.find("- get_hours"), RES, 0.22))
o.append(t.rows_band(1, t.find("- find_order"), t.find("- find_order"), RES, 0.22))
o.append(t.tag(1, t.find("- place_order"), "쓰기 도구만 힌트가 없어요", SET, size=24))
o.append(t.mark(2, t.find("place_order 인자"), '"enum"', DESC))
o.append(t.mark(2, t.find('"maximum"'), '"maximum": 20, "minimum": 1', DESC))
o.append(t.mark(3, t.find('"title": "Order"'), '"title": "Order"', RES))
o.append(t.mark(4, t.find("주문:"), "'total': 9000", RES))
o.append(t.mark(5, t.find("없는 주문"), "True", ERR))
o.append(caption(196 + t.h + 40, "2강의 Client로 목록, 스키마, 주문, 실패까지 다 봐요. 하나씩은 다음 파트부터 읽어요.", 5))
d.save("run_client", o, "src/test_client.py는 2강의 Client로 서버를 켜고 한 번에 여러 가지를 확인해요. 서버 안내문과 도구 네 개, 각 도구가 읽기만 하는지 찍어요. place_order의 인자 모양과 결과 모양도 JSON으로 찍어요. 그다음 라떼 두 잔을 주문하고, 없는 주문 A9를 찾아봐요. 클릭할 때마다 하나씩 칠할게요. 읽기만 힌트, 인자의 고를 값과 범위, 결과 모양 Order, 서버가 계산한 합계 9000, 실패를 뜻하는 True예요. 마지막 줄은 서버가 표준 오류에 남긴 기록이에요." + RUNM)

# =====================================================================================================================
# part 2: 읽기 도구
# =====================================================================================================================
o = d.page("read_code", "2. 읽기 도구", "없는 메뉴는 ToolError로 실패를 알리고, 요일은 Literal로 막아요")
c = Code(96, 196, 1728, L(36, 47), title="cafe_server.py", fs=26, sid="read_code")
o.append(c.html())
o.append(c.mark(1, 0, "read_only_hint=True", SET))
o.append(c.tag(1, 0, "아무것도 바꾸지 않는다는 힌트", SET))
o.append(c.mark(2, 4, "raise ToolError", ERR))
o.append(c.tag(2, 4, "1강은 안내 문장을 return했어요", ERR))
o.append(c.mark(3, 9, 'Literal["평일", "주말"]', DESC))
o.append(c.tag(3, 9, "고를 수 있는 값은 둘뿐", DESC))
o.append(caption(196 + c.h + 40, "모양은 1강의 함수 그대로예요. 함수 위 한 줄과 인자 타입 하나가 서버의 행동을 바꿔요.", 4))
o.append(why("모델이 '토요일'처럼 엉뚱한 값을 보내도 함수가 실행되기 전에 서버가 막아요", 4))
d.save("read_code", o, "src/cafe_server.py의 읽기 도구 두 개예요. 데코레이터에 annotations로 read_only_hint를 달았어요. 이 도구는 아무것도 바꾸지 않는다고 호스트에 알리는 힌트예요. get_price는 없는 메뉴일 때 1강처럼 안내 문장을 돌려주지 않고 ToolError를 던져요. 그래야 받는 쪽이 이게 실패한 결과라는 걸 분명히 알아요. get_hours는 인자 타입을 str 대신 Literal로 적었어요. LLM API와 프롬프팅 5강에서 Pydantic과 함께 쓴 그 Literal이에요. 평일과 주말 말고는 받지 않아요.", part=("p2", "읽기 도구"))

gh = TOOLS6["get_hours"]["inputSchema"]
o = d.page("literal", "2. 읽기 도구", "Literal은 enum이 되고, 목록 밖 값은 실행 전에 막혀요")
t1 = Term(96, 196, 560, out_rows("\n".join(pj(gh, width=40)), "json"), fs=26, title="get_hours의 inputSchema", sid="literal")
o.append(t1.html())
o.append(t1.mark(1, t1.find('"enum"'), '"enum"', DESC))
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name get_hours --tool-arg day=토요일")] + unwrap_n(out_rows(O("155-10")))
t2 = Term(696, 196, 1128, rows, fs=fit_fs(rows, 1128, 22), title="터미널", sid="literal", lh=1.7)
o.append(t2.html())
o.append(t2.mark(2, t2.find("day=토요일"), "day=토요일", Q))
i = t2.find("Input should be")
o.append(t2.box(3, i, "Input should be '평일' or '주말'", ERR))
o.append(t2.mark(4, t2.find("rejected arguments"), "rejected arguments: ['day']", GRAY))
o.append(caption(196 + max(t1.h, t2.h) + 40, "1강에서는 설명 한 줄로 부탁했어요. 이제는 스키마가 강제해요.", 4))
d.save("literal", o, "왼쪽은 get_hours의 인자 모양이에요. Literal에 적은 두 값이 enum, 즉 고를 수 있는 값 목록이 됐어요. 모델은 이 목록을 보고 둘 중에 골라요. 오른쪽은 MCP Inspector로 일부러 토요일을 보내 본 결과예요. Inspector는 오늘 5파트에서 자세히 봐요. 서버는 함수를 실행하기 전에 인자를 검사해서 평일이나 주말이어야 한다고 돌려보냈어요. 1강에서는 docstring에 평일 또는 주말이라고 적어 부탁만 했는데, 이제는 서버가 지켜요. 왼쪽 JSON은 Inspector의 tools/list 출력에서 이 칸만 꺼내 줄을 다시 나눴어요." + RUNM)

o = d.page("read_only", "2. 읽기 도구", "readOnlyHint는 쓰기 도구에만 확인을 붙이라는 힌트예요")
rows = [("cmd", "npx -y @modelcontextprotocol/inspector --cli uv run cafe_server.py --method tools/list |"), ("cmd2", "  grep -E '\"name\"|readOnlyHint'")] + out_rows(O("155-12"), "json")
t = Term(96, 200, 1728, rows, fs=30, title="터미널", sid="read_only", lh=1.65)
o.append(t.html())
for k, nm in enumerate(("get_price", "get_hours", "find_order")):
    o.append(t.mark(1, t.find(f'"{nm}"'), f'"{nm}"', RES))
o.append(t.mark(2, t.find('"place_order"'), '"place_order"', SET))
o.append(t.tag(2, t.find('"place_order"'), "아래에 readOnlyHint 줄이 없어요", SET))
o.append(caption(200 + t.h + 50, "힌트는 서버가 스스로 하는 말이라, 믿을 만한 서버일 때만 믿어요. 5강에서 다시 봐요.", 3))
d.save("read_only", o, "Inspector로 도구 목록을 받아 이름 줄과 힌트 줄만 grep으로 골라 봤어요. 파이썬의 read_only_hint가 JSON에서는 readOnlyHint가 돼요. 세 읽기 도구에는 true가 붙었고, place_order 아래에는 힌트 줄이 없어요. 호스트는 이걸 보고 읽기 도구는 바로 부르고, 쓰기 도구에만 사람 확인을 붙일 수 있어요. 다만 힌트는 서버가 자기 도구에 대해 하는 말일 뿐이에요. 나쁜 서버는 지우기 도구에도 true를 붙일 수 있어요. 그래서 믿을 만한 서버의 힌트만 믿어요." + RUNM)

# =====================================================================================================================
# part 3: 쓰기 도구
# =====================================================================================================================
o = d.page("order_code", "3. 쓰기 도구", "place_order는 합계를 직접 계산해 Order로 돌려줘요")
c = Code(96, 196, 1728, L(16, 16) + "\n\n" + L(19, 23) + "\n\n" + L(50, 57), title="cafe_server.py", fs=22, sid="order_code")
o.append(c.html())
o.append(c.band(1, 2, 6, RES, 0.18))
o.append(c.tag(1, 3, "결과의 모양", RES))
i51 = c.find("def place_order")
o.append(c.mark(2, i51, "menu: Menu", DESC))
o.append(c.mark(2, i51, "Field(ge=1, le=20", DESC))
o.append(c.mark(3, c.find("total=PRICES"), "total=PRICES[menu] * qty", RES))
o.append(c.tag(3, c.find("total=PRICES"), "합계는 서버가", RES))
o.append(c.mark(4, c.find("save_orders(orders)"), "save_orders(orders)", SET))
o.append(c.tag(4, c.find("save_orders(orders)"), "파일에 저장", SET))
o.append(caption(196 + c.h + 40, "모델은 메뉴와 잔 수만 정해요. 번호, 합계, 저장은 모두 서버 코드가 해요.", 5))
d.save("order_code", o, "쓰기 도구예요. 위에는 결과의 모양을 정한 Pydantic 모델 Order가 있어요. 주문 번호, 메뉴, 잔 수, 합계 네 칸이에요. place_order의 menu는 메뉴 세 개짜리 Literal인 Menu이고, qty는 Annotated와 Field로 1 이상 20 이하라고 적었어요. 이 줄이 어떤 스키마가 되는지는 다음 장에서 봐요. 몸통에서는 저장된 주문 수로 번호를 짓고, 합계를 가격 곱하기 잔 수로 계산하고, 파일에 저장한 뒤 Order를 돌려줘요. 1강 6파트에서 합계를 도구로 뺐던 것과 같은 생각이에요.", part=("p3", "쓰기 도구"))

po = TOOLS6["place_order"]
o = d.page("field_schema", "3. 쓰기 도구", "Field의 범위가 inputSchema의 minimum과 maximum이 돼요")
c = Code(96, 196, 1728, "Menu = " + SV[15].split(" = ", 1)[1] + "\nqty: Annotated[int, Field(ge=1, le=20, description=\"잔 수\")]", title="파이썬", fs=28, sid="field_schema")
o.append(c.html())
t = Term(96, 196 + c.h + 30, 1728, out_rows("\n".join(pj(po["inputSchema"], width=90)), "json"), fs=26, title="place_order의 inputSchema", sid="field_schema")
o.append(t.html())
o.append(c.mark(1, 0, '["아메리카노", "라떼", "레몬 에이드"]', DESC))
o.append(t.mark(1, t.find('"enum"'), '"enum"', DESC))
o.append(c.mark(2, 1, "ge=1", SET))
o.append(t.mark(2, t.find('"minimum"'), '"minimum": 1', SET))
o.append(c.mark(3, 1, "le=20", SET))
o.append(t.mark(3, t.find('"maximum"'), '"maximum": 20', SET))
o.append(c.mark(4, 1, 'description="잔 수"', DESC))
o.append(t.mark(4, t.find('"description"'), '"잔 수"', DESC))
o.append(caption(196 + c.h + 30 + t.h + 40, "ge는 greater or equal(이상), le는 less or equal(이하)이에요.", 4))
d.save("field_schema", o, "같은 색끼리 짝이에요. Menu의 세 값은 enum이 됐고, Field의 ge=1과 le=20은 minimum 1, maximum 20이 됐어요. description의 잔 수는 인자 설명이 됐어요. 1강에서는 docstring의 Args 줄로 인자 설명을 적었는데, MCP 서버에서는 Field의 description으로 적어요. 모델은 이 JSON을 보고 0잔이나 100잔을 보내면 안 된다는 걸 알고, 그래도 보내면 서버가 막아요. 그 장면은 4파트에서 봐요. 아래 JSON은 Inspector의 tools/list 출력에서 이 칸만 꺼내 줄을 다시 나눴어요." + RUNM)

o = d.page("output_schema", "3. 쓰기 도구", "Order를 돌려주면 결과가 글자와 JSON 두 가지로 가요")
t1 = Term(96, 196, 700, out_rows("\n".join(pj(po["outputSchema"], width=44)), "json"), fs=21, lh=1.7, title="place_order의 outputSchema", sid="output_schema")
o.append(t1.html())
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name place_order \\"), ("cmd2", "  --tool-arg \"menu=레몬 에이드\" --tool-arg qty=3")] + out_rows(O("155-02"), "json")
t2 = Term(836, 196, 988, rows, fs=fit_fs(rows, 988, 20), title="터미널", sid="output_schema", lh=1.7)
o.append(t2.html())
o.append(t1.mark(1, t1.find('"title"'), '"Order"', RES))
o.append(t2.mark(2, t2.find('"text": '), '"text"', A))
o.append(t2.tag(2, t2.find('"content"'), "사람과 모델이 읽는 글자", A, size=22))
o.append(t2.rows_band(3, t2.find('"structuredContent"'), t2.find('"structuredContent"') + 5, RES, 0.25))
o.append(t2.tag(3, t2.find('"structuredContent"'), "프로그램이 바로 쓰는 JSON", RES, size=22))
o.append(caption(196 + max(t1.h, t2.h) + 40, "2강의 글자 도구는 result 칸 하나였어요. Order를 돌려주니 네 칸이 생겼어요.", 4))
d.save("output_schema", o, "왼쪽은 place_order의 outputSchema예요. Order 모델의 네 칸이 그대로 들어갔어요. 오른쪽은 Inspector로 레몬 에이드 세 잔을 주문한 결과예요. 앞에서 test_client.py가 A1을 저장해 둬서 번호가 A2예요. 같은 결과가 두 번 들어 있어요. content의 text는 JSON을 글자로 만든 것이라 사람과 모델이 읽기 좋아요. structuredContent는 같은 값을 JSON 그대로 준 것이라, 받는 쪽 프로그램이 글자를 다시 읽지 않고 total 15000을 바로 꺼내 써요. 합계 15000도 서버가 계산했어요. 왼쪽 JSON은 Inspector의 tools/list 출력에서 이 칸만 꺼내 줄을 다시 나눴어요." + RUNM)

o7 = O("155-07").split("\n\n")
o = d.page("orders_json", "3. 쓰기 도구", "주문은 서버 파일 옆 orders.json에 쌓이고 번호가 늘어요")
sc = [json.loads(x)["structuredContent"] for x in o7]
t1 = Term(96, 196, 1000, out_rows("\n".join(json.dumps(x, ensure_ascii=False) for x in sc), "json"), fs=24, title="place_order 두 번 · structuredContent만", sid="orders_json")
o.append(t1.html())
o.append(t1.mark(1, 0, '"A1"', SET))
o.append(t1.mark(1, 1, '"A2"', SET))
t2 = Term(1136, 196, 688, out_rows(O("155-09"), "json"), fs=26, title="orders.json", sid="orders_json")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, t2.find('"A1": {'), '"A1"', SET))
o.append(t2.mark(3, t2.find('"A2": {'), '"A2"', SET))
o.append(tag(96, 196 + t1.h + 60, "번호는 저장된 주문 수 + 1", SET, 3, w=1000, lead=False))
o.append(caption(196 + t2.h + 40, "서버를 껐다 켜도 파일은 남아요. 그래서 다음 주문은 A3이에요.", 4))
d.save("orders_json", o, "Inspector로 라떼 두 잔과 아메리카노 한 잔을 차례로 주문했어요. Inspector는 부를 때마다 서버를 새로 켜고 끄는데도 번호가 A1, A2로 늘었어요. 주문이 서버 파일 옆의 orders.json에 저장되기 때문이에요. 오른쪽이 두 번 주문한 뒤 파일 내용이에요. 주문 번호를 열쇠로 Order의 네 칸이 들어 있어요. 번호는 파일에 든 주문 수에 1을 더해 지어요. 이 출력은 주문이 하나도 없는 임시 폴더에 서버를 복사해서 받았기 때문에 A1부터예요. 여러분 폴더에서는 이미 넣은 주문 다음 번호가 나와요. 왼쪽은 두 결과의 structuredContent만 한 줄씩 옮겼어요." + RUNM)

o = d.page("find_order", "3. 쓰기 도구", "find_order는 저장된 주문을 번호로 찾아 Order로 돌려줘요")
c = Code(96, 196, 780, L(60, 66), title="cafe_server.py", fs=20, lh=1.8, sid="find_order")
o.append(c.html())
o.append(c.mark(1, 1, "-> Order", RES))
o.append(c.mark(2, 5, "raise ToolError", ERR))
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name find_order --tool-arg order_id=A1")] + out_rows(O("155-08"), "json")
t = Term(904, 196, 920, rows, fs=fit_fs(rows, 920, 20), title="터미널", sid="find_order", lh=1.8)
o.append(t.html())
o.append(t.rows_band(3, t.find('"structuredContent"'), t.find('"structuredContent"') + 5, RES, 0.25))
o.append(c.mark(4, 0, "read_only_hint=True", SET))
o.append(tag(96, 196 + c.h + 50, "찾기만 하니 읽기만 힌트를 달았어요", SET, 4, w=780, lead=False))
d.save("find_order", o, "find_order는 주문 번호를 받아 orders.json에서 찾아요. 결과 모양은 place_order와 같은 Order라서 outputSchema도 같아요. 앞 장에서 저장한 A1을 찾으니 라떼 두 잔 9000원이 그대로 나왔어요. 없는 번호면 ToolError를 던지는데, 그 장면은 4파트에서 봐요. 파일을 읽기만 하니 read_only_hint를 달았어요. 같은 파일을 다루는 도구라도 바꾸는지, 읽기만 하는지로 힌트가 갈려요." + RUNM)

# =====================================================================================================================
# part 4: 실패 알리기
# =====================================================================================================================
o = d.page("tool_error", "4. 실패 알리기", "ToolError를 던지면 서버는 멈추지 않고 isError: true를 돌려줘요")
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name get_price --tool-arg \"menu=녹차 라떼\"")] + out_rows(O("155-04"), "json")
t = Term(96, 196, 1728, rows, fs=27, title="터미널", sid="tool_error")
o.append(t.html())
o.append(t.mark(1, t.find("메뉴에 없어요."), "메뉴에 없어요.", ERR))
o.append(t.mark(2, t.find('"isError"'), '"isError": true', ERR))
o.append(t.mark(3, t.find("Tool 'get_price' failed"), "Tool 'get_price' failed", GRAY))
o.append(t.mark(4, t.find('{"error"'), '"tool_is_error"', GRAY))
o.append(caption(196 + t.h + 40, "끝 두 줄은 서버 기록과 Inspector가 덧붙인 줄이에요. 모델에게 가는 건 위의 결과예요.", 4))
d.save("tool_error", o, "없는 메뉴 녹차 라떼로 get_price를 불렀어요. 서버는 ToolError를 던졌지만 꺼지지 않고, isError가 true인 결과를 돌려줬어요. content의 글은 ToolError에 적은 문장이에요. ValueError 같은 다른 오류를 던지면 isError는 true지만 SDK가 까닭을 가려서, 모델은 도구가 실패했다는 것만 알아요. 호스트는 이 결과를 1강의 role tool 메시지처럼 모델에게 넘기고, 모델은 이 글을 읽고 다른 메뉴를 묻거나 사과할 수 있어요. 아래 두 줄은 결과가 아니에요. Tool 'get_price' failed는 서버가 표준 오류에 남긴 기록이고, 맨 끝 error 줄은 Inspector가 도구가 실패했다고 덧붙인 거예요." + RUNM, part=("p4", "실패 알리기"))

o = d.page("qty0", "4. 실패 알리기", "범위 밖 잔 수는 함수가 실행되기 전에 막혀요")
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name place_order --tool-arg menu=라떼 --tool-arg qty=0")] + unwrap_n(out_rows(O("155-03"), "json"))
t = Term(96, 196, 1728, rows, fs=23, title="터미널", sid="qty0")
o.append(t.html())
o.append(t.mark(1, 1, "qty=0", Q))
i = t.find("Input should be")
o.append(t.box(2, i, "Input should be greater than or equal to 1", ERR))
o.append(t.mark(3, t.find("rejected arguments"), "rejected arguments: ['qty']", GRAY))
o.append(caption(196 + t.h + 40, "검사에 걸리면 place_order 몸통은 한 줄도 돌지 않아요. 0잔짜리 주문은 파일에 생기지 않아요.", 4))
d.save("qty0", o, "이번에는 라떼 0잔을 주문해 봤어요. Field에 1 이상이라고 적었으니, 서버는 함수를 부르기 전에 인자를 검사해서 1보다 크거나 같아야 한다고 돌려보냈어요. 오류 글은 Pydantic의 검증 메시지 그대로예요. LLM API와 프롬프팅 5강에서 본 그 모양이에요. 검사에 걸렸으니 place_order 몸통은 실행되지 않았고, 0잔짜리 주문이 파일에 저장될 일도 없어요. 쓰기 도구일수록 이렇게 함수 안이 아니라 인자 타입에서 막아 두는 게 안전해요." + RUNM)

e153 = read_out(os.path.join(HERE, "..", "..", "153-tool-calling", "tools"), "153-09").split("\n\n")[1].split("\n")[1]
o = d.page("no_order", "4. 실패 알리기", "1강의 KeyError는 프로그램을 멈췄고, ToolError는 결과로 돌아와요")
t1 = Term(96, 210, 1728, out_rows(e153), fs=44, lh=1.7, title="1강 · 확인 없이 표에서 찾았을 때", sid="no_order")
o.append(t1.html())
o.append(t1.box(1, 0, e153, ERR))
last = O("155-01").split("\n")[-2:]
t2 = Term(96, 210 + t1.h + 56, 1728, out_rows("\n".join(last)), fs=36, lh=1.8, title="3강 · find_order로 A9를 찾았을 때 (test_client.py)", sid="no_order")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 0, "True", ERR))
o.append(t2.mark(3, 0, "A9 주문이 없어요.", ERR))
o.append(caption(210 + t1.h + 56 + t2.h + 50, "test_client.py는 실패를 받고도 끝까지 돌았어요. 실패도 하나의 결과예요.", 4))
d.save("no_order", o, "두 실패를 나란히 봐요. 위는 1강에서 표에 없는 도구 이름을 확인 없이 찾다가 난 KeyError예요. 프로그램이 통째로 멈췄어요. 아래는 오늘 test_client.py가 없는 주문 A9를 찾은 결과예요. is_error가 True인 결과와 오류 글을 받고, 클라이언트는 다음 줄로 넘어갔어요. 서버도 꺼지지 않았어요. 실패를 결과로 돌려주면 모델은 그 글을 읽고 번호를 다시 묻는 것처럼 다음 행동을 정할 수 있어요. 위 칸은 1강의 tools/out/153-09.txt에서 그대로 가져왔어요." + RUNM)

# =====================================================================================================================
# part 5: Inspector로 불러 보기
# =====================================================================================================================
CMD = ["npx -y @modelcontextprotocol/inspector --cli \\", "  uv run cafe_server.py \\", "  --method tools/call --tool-name place_order \\", '  --tool-arg "menu=레몬 에이드" --tool-arg qty=3']
o = d.page("inspector_cli", "5. Inspector로 불러 보기", "Inspector 명령은 세 덩어리예요: 도구, 서버 켜는 명령, 보낼 요청")
c = Code(96, 210, 1240, "\n".join(CMD), title="터미널에 칠 명령 (\\를 빼고 한 줄로 이어 쳐도 돼요)", lang="sh", fs=40, lh=1.9, sid="inspector_cli")
o.append(c.html())
o.append(c.band(1, 0, 0, RPC, 0.30))
o.append(side(c, 1, 0, "Inspector를 받아 터미널 모드로", RPC, w=460, size=26))
o.append(c.band(2, 1, 1, SRV, 0.30))
o.append(side(c, 2, 1, "서버를 켜는 명령", SRV, w=460, size=26))
o.append(c.band(3, 2, 3, CALL, 0.30))
o.append(side(c, 3, 2, "보낼 요청과 인자", CALL, w=460, size=26))
o.append(caption(210 + c.h + 50, "--cli를 빼면 브라우저에 같은 일을 버튼으로 하는 화면이 열려요.", 4))
o.append(why("클라이언트 코드를 짜기 전에 서버만 따로 확인할 수 있어요", 4))
d.save("inspector_cli", o, "MCP Inspector는 MCP 서버를 시험하는 공식 도구예요. 첫 줄은 npx로 Inspector를 받아 실행하고, --cli로 터미널 모드를 골라요. -y는 처음 받을 때 묻지 말라는 뜻이에요. 둘째 줄은 Inspector가 서버를 켤 때 쓸 명령이에요. 2강에서 Client에 준 것과 같은 자리예요. 나머지는 보낼 요청이에요. --method에 tools/call, --tool-name에 도구 이름, --tool-arg에 인자를 이름=값으로 적어요. 메뉴처럼 띄어쓰기가 있으면 따옴표로 감싸요. 줄 끝의 역슬래시는 명령이 다음 줄로 이어진다는 표시라, 그 뒤에 빈칸을 두지 않아요.", part=("p5", "Inspector로 불러 보기"))

rr = [["test_client.py (2강의 Client)", "여러 단계를 한 번에, 매번 같은 순서로", "코드를 짜야 해요"],
      ["Inspector --cli", "요청 한 번을 빠르게, 오류 글 확인", "부를 때마다 서버를 새로 켜요"],
      ["Inspector 화면 (--cli 없이)", "도구 목록을 눈으로 보고 버튼으로", "브라우저가 필요해요"],
      ["Claude Code 같은 호스트", "모델이 실제로 고르는지 보기", "모델이 끼어 결과가 매번 달라요"]]
o = d.page("vs_client", "5. Inspector로 불러 보기", "확인할 것에 따라 시험하는 도구를 골라요")
o.append(table(96, 210, 1728, [("도구", 600), ("이럴 때 좋아요", 640), ("아쉬운 점", 488)], rr, fs=30, rowh=120,
               colors={(1, 0): RPC, (2, 0): RPC}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "서버를 고치면 Inspector로 먼저, 다 되면 호스트에서 모델과 함께 확인해요.", 2))
d.save("vs_client", o, "서버를 시험하는 방법을 정리해요. 2강에서 짠 것 같은 시험 클라이언트는 여러 단계를 매번 같은 순서로 돌려 볼 때 좋아요. Inspector의 터미널 모드는 요청 하나를 빠르게 보내고 오류 글을 확인할 때 좋아요. --cli 없이 켜면 브라우저에 화면이 열려서 도구 목록을 눈으로 보며 버튼으로 불러요. 이 강의 자료는 브라우저 화면 대신 터미널 모드 출력만 실었어요. 마지막으로 Claude Code 같은 호스트에 붙이면 모델이 실제로 도구를 잘 고르는지 볼 수 있어요. 순서는 위에서 아래로예요.")

# =====================================================================================================================
# part 6: Claude Code에 붙이기
# =====================================================================================================================
o = d.page("mcp_add", "6. Claude Code에 붙이기", "claude mcp add로 등록하고 list로 연결을 확인해요")
o5 = O("155-05")
rows = [("cmd", "claude mcp add cafe -- uv run cafe_server.py")] + out_rows(o5.split("\n\n")[0]) + [("out", ""), ("cmd", "claude mcp list")] + out_rows(o5.split("\n\n", 1)[1])
t = Term(96, 200, 1728, rows, fs=34, title="터미널 · ~/cafe-mcp", sid="mcp_add", lh=1.65)
o.append(t.html())
o.append(t.mark(1, 0, "--", SET))
o.append(t.tag(1, 0, "-- 뒤가 서버를 켜는 명령", SET, size=28))
o.append(t.mark(2, 1, "local config", SET))
o.append(t.mark(3, t.find("Connected"), "√ Connected", RES))
o.append(caption(200 + t.h + 50, "Claude Code도 MCP 도구를 부르기 전에 허락을 물어요. 무엇을 실행할지 마지막으로 정하는 건 사람이에요.", 4))
d.save("mcp_add", o, "이제 진짜 호스트에 붙여요. 프로젝트 폴더에서 claude mcp add 뒤에 서버 이름을 적고, 두 줄표 뒤에 서버를 켜는 명령을 적어요. 범위를 안 적으면 local이에요. 이 폴더에서 나만 쓰는 등록이고, 내 홈 폴더의 .claude.json에 적혀요. claude mcp list로 확인하면 Claude Code가 서버를 켜 보고 Connected를 보여 줘요. 출력의 python cafe_server.py는 강사 컴퓨터에서 등록한 모양이라, 여러분 화면에는 uv run이 보여요. 이제 claude를 켜고 라떼 두 잔 주문해 줘라고 해 봐요. 다 쓰면 claude mcp remove cafe로 지워요. 출력은 Claude Code 2.1.353으로 받았어요.", part=("p6", "Claude Code에 붙이기"))

o11 = O("155-11").split("\n\n")
o = d.page("scope_project", "6. Claude Code에 붙이기", "--scope project로 등록하면 .mcp.json이 생겨 팀과 나눠요")
rows = [("cmd", "claude mcp add --scope project cafe -- uv run cafe_server.py")] + out_rows(o11[0])
t1 = Term(96, 196, 1728, rows, fs=22, title="터미널", sid="scope_project")
o.append(t1.html())
o.append(t1.mark(1, 0, "--scope project", SET))
o.append(t1.mark(1, 2, ".mcp.json", SET))
c = Code(96, 196 + t1.h + 24, 560, o11[1], title=".mcp.json", lang="json", fs=20, sid="scope_project")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
rows = [("cmd", "claude mcp list")] + out_rows(o11[2] + "\n\n" + o11[3] if len(o11) > 3 else o11[2])
t2 = Term(696, 196 + t1.h + 24, 1128, rows, fs=fit_fs(rows, 1128, 22), title="터미널", sid="scope_project", lh=1.7)
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, t2.find("Pending"), "⏸ Pending approval", SET))
o.append(caption(196 + t1.h + 24 + max(c.h, t2.h) + 36, "Git으로 받은 서버는 처음 쓸 때 허락을 물어요. 남이 넣은 서버가 몰래 켜지지 않게요.", 4))
d.save("scope_project", o, "팀원과 같은 서버를 쓰고 싶으면 --scope project로 등록해요. 그러면 프로젝트 폴더에 .mcp.json이 생기고, 서버 이름과 켜는 명령이 적혀요. 이 파일을 Git에 올리면 팀원도 같은 설정을 받아요. 그런데 claude mcp list를 보면 Connected가 아니라 Pending approval이에요. 폴더에 들어 있던 서버는 claude를 켜서 허락하기 전까지 켜지지 않아요. 남이 올린 .mcp.json에 이상한 명령이 들어 있을 수 있으니까요. 허락할지는 5강에서 배우는 것처럼 명령과 도구를 읽어 보고 정해요. 출력은 임시 폴더에서 등록했다가 지우며 받았어요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("x_path", "7. 실제 상황", "상대 경로로 저장하면 서버를 켠 폴더에 파일이 생겨요")
c = Code(96, 196, 1728, 'ORDERS_FILE = Path("orders.json")                              # 고치기 전\nORDERS_FILE = Path(__file__).resolve().parent / "orders.json"  # 지금 코드',
         title="cafe_server.py의 한 줄", fs=30, sid="x_path", hl={0: ERR, 1: RES})
o.append(c.html())
rows = [("cmd", "npx -y @modelcontextprotocol/inspector --cli python app/cafe_server.py \\"), ("cmd2", "  --method tools/call --tool-name place_order --tool-arg menu=라떼 --tool-arg qty=1"),
        ("cmd", "find . -type f | sort")] + out_rows(O("155-13"))
t = Term(96, 196 + c.h + 30, 1728, rows, fs=30, lh=1.65, title="터미널 · 고치기 전 사본을 바깥 폴더에서 켰을 때", sid="x_path")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.mark(2, t.find("app/cafe_server.py", 1), "./app/cafe_server.py", SRV))
o.append(t.mark(3, t.find("./orders.json"), "./orders.json", ERR))
o.append(t.tag(3, t.find("./orders.json"), "서버 옆(app/)이 아니라 켠 폴더에", ERR))
o.append(caption(196 + c.h + 30 + t.h + 40, "호스트는 서버를 어느 폴더에서 켤지 몰라요. 파일 경로는 서버 파일을 기준으로 적어요.", 4))
d.save("x_path", o, "실제로 자주 겪는 일이에요. 저장 경로를 Path('orders.json')처럼 상대 경로로 적으면, 파이썬은 서버 파일이 있는 곳이 아니라 서버를 켠 폴더를 기준으로 파일을 만들어요. 그 사본을 app 폴더에 두고 바깥 폴더에서 켰더니 orders.json이 app이 아니라 바깥에 생겼어요. Claude Code 같은 호스트는 서버를 어느 폴더에서 켤지 우리가 정할 수 없어서, 이러면 주문이 엉뚱한 곳에 쌓이거나 매번 다른 파일을 읽어요. 지금 코드처럼 __file__로 서버 파일 위치를 구해서 그 옆에 둬요. 이 출력은 임시 폴더에서 고치기 전 사본으로 받았어요." + RUNM, part=("p7", "실제 상황"))

rr = [["주문 찾기, 오늘 주문 목록", "읽기만", "열어요. read_only_hint"],
      ["메뉴 가격, 재고 보기", "읽기만", "열어요"],
      ["주문 넣기", "쓰기", "잔 수 범위, 메뉴 enum, 사람 확인"],
      ["주문 취소", "쓰기", "실행 전에 되물어요 (5강)"],
      ["메뉴 지우기, 가격 바꾸기", "쓰기", "열지 않아요. 관리 화면에서 사람이"]]
o = d.page("x_writes", "7. 실제 상황", "사내 시스템을 열 때 읽기 도구는 넉넉히, 쓰기 도구는 적게")
o.append(table(96, 210, 1728, [("도구 후보", 620), ("종류", 240), ("어떻게", 868)], rr, fs=30, rowh=110,
               colors={(0, 1): RES, (1, 1): RES, (2, 1): SET, (3, 1): SET, (4, 1): ERR}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 110) + 40, "모델은 열어 준 도구만 부를 수 있어요. 무엇을 열지가 곧 무엇을 맡길지예요.", 2))
d.save("x_writes", o, "회사 주문 시스템을 MCP 서버로 연다고 해 봐요. 무엇을 도구로 만들지가 가장 큰 결정이에요. 찾기와 보기는 틀려도 아무것도 바뀌지 않으니 넉넉히 열고 읽기만 힌트를 달아요. 주문 넣기는 오늘처럼 메뉴는 enum으로, 잔 수는 범위로 막고, 호스트에서 사람이 확인하게 둬요. 취소는 실행 전에 서버가 다시 묻게 만드는데, 5강에서 만들어요. 메뉴 지우기나 가격 바꾸기처럼 되돌리기 어려운 일은 도구로 열지 않고 사람이 관리 화면에서 해요. 모델은 열어 준 도구만 부를 수 있으니까요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Input should be '평일' or '주말'", "Literal 목록 밖 값이에요", "enum 안의 값으로 보내요"],
           ["Input should be greater than or equal to 1", "Field 범위 밖 값이에요", "ge, le 범위 안으로"],
           ["\"isError\": true", "도구가 ToolError를 던졌어요", "content의 글을 읽고 인자를 고쳐요"],
           ["claude mcp list에 ✗ Failed to connect", "다른 폴더에서 등록했거나 서버가 혼자 안 켜져요", "uv run cafe_server.py가 혼자 켜지는지 먼저"],
           ["⏸ Pending approval", "--scope project 서버는 허락이 필요해요", "claude를 켜고 묻는 창에서 허락"],
           ["orders.json이 엉뚱한 폴더에 생겨요", "상대 경로를 썼어요", "Path(__file__).resolve().parent 옆에"]],
          "오늘 만난 메시지와 증상을 모았어요. 다섯 번째까지는 출력에 그대로 나오는 글이라 찾기 쉬워요. Failed to connect는 오늘 직접 받지는 않았지만, 서버가 혼자 켜지지 않을 때 claude mcp list가 보여 주는 표시예요. 마지막 줄은 오류 없이 조용히 생기는 문제라 더 조심해요.",
          cols=(("메시지·증상", 720), ("원인", 500), ("해결", 508)), fs=22, rowh=100)
d.recap([("읽기만 하는 도구", "read_only_hint", "@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))", SET),
         ("고를 값만 받아요", "Literal", 'day: Literal["평일", "주말"]', DESC),
         ("범위를 막아요", "Field", "qty: Annotated[int, Field(ge=1, le=20)]", DESC),
         ("결과를 JSON으로도", "BaseModel", "def place_order(...) -> Order:", RES),
         ("실패를 알려요", "ToolError", 'raise ToolError("A9 주문이 없어요.")', ERR),
         ("호스트에 붙여요", "claude mcp add", "claude mcp add cafe -- uv run cafe_server.py", RPC)],
        "4강에서는 메뉴판을 리소스로, 리뷰 답장 요청문을 프롬프트로 열고, 서버를 HTTP로 띄워요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 읽기만 하는 도구에는 read_only_hint를 달아요. 고를 값은 Literal, 범위는 Field로 막아요. 결과를 Pydantic 모델로 돌려주면 글자와 JSON이 함께 가요. 실패는 ToolError로 알려요. 다 만든 서버는 Inspector로 확인하고 claude mcp add로 호스트에 붙여요. 다음 강의에서는 도구 말고 나머지 두 가지, 리소스와 프롬프트를 열어요.")
d.cheatsheet("카페 서버에 쓴 것",
             ("서버 코드", SRV, [("read_only_hint=True", "읽기만 한다는 힌트"), ("Literal[...]", "inputSchema의 enum"), ("Field(ge=1, le=20)", "minimum, maximum"),
                               ("-> Order", "outputSchema, structuredContent"), ("raise ToolError", "isError: true 결과"), ("Path(__file__)", "서버 파일 옆에 저장")]),
             ("확인하고 붙이기", RPC, [("inspector --cli", "터미널에서 요청 한 번"), ("--method tools/list", "도구 목록과 스키마"), ("--tool-arg 이름=값", "인자 하나씩"),
                                   ("claude mcp add", "Claude Code에 등록 (local)"), ("--scope project", ".mcp.json으로 팀과 나눠요"), ("claude mcp remove", "등록 지우기")]),
             "왼쪽은 서버 코드에 쓴 것, 오른쪽은 서버를 확인하고 호스트에 붙일 때 쓴 명령이에요. 서버를 고칠 때마다 오른쪽 위의 Inspector로 먼저 확인하는 버릇을 들여요. 4강에서는 같은 서버에 리소스와 프롬프트를 더하고, 서버를 HTTP로 띄워 curl로도 불러 봐요.", kw=(330, 330))

PARTS = [("Lightbulb", Q, "들어가기", "from_ten", "run_client"), ("Search", RES, "읽기 도구", "read_code", "read_only"), ("Database", SET, "쓰기 도구", "order_code", "find_order"),
         ("Warning", ERR, "실패 알리기", "tool_error", "no_order"), ("Tool", RPC, "Inspector로 불러 보기", "inspector_cli", "vs_client"),
         ("Link", A, "Claude Code에 붙이기", "mcp_add", "scope_project"), ("Star", SRV, "실제 상황", "x_path", "x_writes")]
WANT = ["cover", "toc", "from_ten", "run_client", "read_code", "literal", "read_only", "order_code", "field_schema", "output_schema", "orders_json", "find_order",
        "tool_error", "qty0", "no_order", "inspector_cli", "vs_client", "mcp_add", "scope_project", "x_path", "x_writes", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 도구 네 개 지도와 시험 클라이언트로 한 번 훑어보기예요. 2파트는 읽기 도구와 Literal, 읽기만 힌트예요. 3파트는 주문을 받는 쓰기 도구와 Field, 결과 모양, orders.json이에요. 4파트는 실패를 결과로 알리는 법이에요. 5파트는 Inspector 명령 읽기, 6파트는 Claude Code에 등록하기, 7파트는 경로 함정과 어떤 도구를 열지예요.")
