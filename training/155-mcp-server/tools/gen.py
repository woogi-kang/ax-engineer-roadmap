"""Generates every slide of "MCP 서버 만들기" (도구 호출과 MCP 3강) and slides/deck.json.

Story: lesson 2's ten-line server grows into a shop server with four tools. Part 1 maps the four tools and runs the test
client over the whole server once. Part 2 is the read tools: ToolError, a Literal that turns into an enum and rejects
'토요일' before the function runs, and the read-only hint. Part 3 is the write tool: the Order model, Field ranges in the
inputSchema, the outputSchema and structuredContent, orders.json after two orders, find_order. Part 4 is failure: a
product not on the list, qty 0, a missing order, set against lesson 1's KeyError that stopped the program. Part 5 reads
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
INS = "npx -y @modelcontextprotocol/inspector --cli uv run shop_server.py \\"


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


SV = src("shop_server.py").split("\n")


def L(a, b):
    """Lines a..b (1-based) of shop_server.py."""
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
                 "읽기" if ro else "쓰기", fade(2) + DELAY(k * 90)))
d.cover(["MCP 서버", "만들기"], ["여러 AI 앱이 함께 쓸", "쇼핑몰 주문 서버"], art,
        "2강에서는 가격만 알려 주는 짧은 서버를 만들었어요. 오늘은 주문까지 받는 서버로 늘려요. 오른쪽이 오늘 만들 도구 네 개예요. 세 개는 조회만 하고, place_order는 주문을 저장해요. 여러 앱이 함께 쓰면 어떤 모델이 어떤 값을 보낼지 알 수 없어요. 그래서 틀린 값은 서버에서 거절하고, 모델이 고쳐서 다시 보낼 수 있게 이유를 적어 보내요. 다 만든 서버는 MCP Inspector로 시험하고 Claude Code에 등록해요. 오늘도 모델은 실행하지 않아요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("from_ten", "1. 들어가기", "도구 네 개 가운데 place_order만 데이터를 바꿔요")
rows4 = [("get_price(product)", "읽기", '"스프링노트은(는) 4500원이에요."'), ("get_hours(day)", "읽기", '"오전 10시부터 오후 8시까지"'),
         ("place_order(product, qty)", "쓰기", "Order → orders.json에 저장"), ("find_order(order_id)", "읽기", "Order 또는 오류")]
for k, (sig, kind, res_) in enumerate(rows4):
    y = 230 + k * 150
    col = SET if kind == "쓰기" else RES
    o.append(chip(96, y, sig, CALL, rise(1) + DELAY(k * 90), fs=32))
    o.append(p(f"position:absolute;left:716px;top:{y + 8}px;font-size:30px;font-weight:700;color:{col};white-space:nowrap", kind, rise(1) + DELAY(k * 90)))
    o.append(arrow(840, y + 32, 960, y + 32, col, 2, 4, 14, wipe=True))
    o.append(p(f"position:absolute;left:980px;top:{y + 11}px;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:nowrap", e(res_), fade(2)))
o.append(outline(3, 80, 214 + 2 * 150, 1744, 100, SET, 4, 14))
o.append(caption(860, "place_order는 잘못 호출해도 실제 주문이 생기니, 받을 값을 더 엄격하게 정해요.", 3))
d.save("from_ten", o, "상담 챗봇에만 있던 주문 기능을 개발팀의 Claude Code와 물류팀의 앱에서도 쓰기로 했다고 해 볼게요. 그래서 MCP 서버로 옮겨요. get_price와 get_hours는 1강에서도 만든 도구예요. 운영 시간은 주문한 상품을 찾아가는 수령 창구의 시간이에요. place_order는 상품과 개수를 받아 주문을 저장하고, find_order는 주문 번호로 저장한 주문을 찾아요. 조회는 잘못 호출해도 데이터가 바뀌지 않지만, place_order를 잘못 호출하면 실제 주문이 생겨요. 오늘 배우는 값 제한이 가장 필요한 도구예요.", part=("p1", "들어가기"))

o = d.page("run_client", "1. 들어가기", "시험 클라이언트로 서버 전체 확인하기")
rows = [("cmd", "uv run test_client.py")]
for k, s_ in out_rows(O("155-01")):  # break the two long schema lines after ", " only, so no key is cut in the middle
    cur = ""
    for part in s_.replace(", ", ", \0").split("\0"):
        if cur and s_.startswith("place_order") and tw(cur + part, 28) > 1660:
            rows.append((k, cur.rstrip()))
            cur = "  " + part
        else:
            cur += part
    rows.append((k, cur))
t = Term(96, 196, 1728, rows, fs=28, title="터미널", sid="run_client")
o.append(t.html())
o.append(t.rows_band(1, t.find("- get_price"), t.find("- get_hours"), RES, 0.22))
o.append(t.rows_band(1, t.find("- find_order"), t.find("- find_order"), RES, 0.22))
o.append(t.tag(1, t.find("- place_order"), "쓰기 도구에는 힌트가 없어요", SET, size=24))
o.append(t.mark(2, t.find("place_order 인자"), '"enum"', DESC))
o.append(t.mark(2, t.find('"maximum"'), '"maximum": 20, "minimum": 1', DESC))
o.append(t.mark(3, t.find('"title": "Order"'), '"title": "Order"', RES))
o.append(t.mark(4, t.find("주문:"), "'total': 9000", RES))
o.append(t.mark(5, t.find("없는 주문"), "True", ERR))
o.append(caption(196 + t.h + 40, "도구 목록, 인자의 범위, 주문 결과, 오류가 한 번에 나와요.", 5))
d.save("run_client", o, "완성한 서버를 먼저 실행해 봐요. src/test_client.py는 2강에서 쓴 Client로 서버를 켜고 결과를 차례로 출력해요. 클릭할 때마다 한 곳씩 표시할게요. 읽기 도구 세 개에는 읽기 전용이라는 힌트가 붙어 있어요. place_order의 인자에는 고를 수 있는 상품 목록과 개수의 범위가 있고, 결과의 모양에는 Order라는 이름이 있어요. 스프링노트 두 개를 주문해서 합계 9000원을 받았고, 없는 주문 A9를 찾았을 때는 오류라는 뜻의 True가 나왔어요. 맨 아래 줄은 서버가 표준 오류에 남긴 기록이에요. 하나씩 다음 파트부터 봐요. 이 강의의 출력은 mcp 2.4.0과 MCP Inspector 2.20.0으로 실행한 결과예요.")

# =====================================================================================================================
# part 2: 읽기 도구
# =====================================================================================================================
o = d.page("read_code", "2. 읽기 도구", "없는 상품은 ToolError로 알리고, 요일은 Literal로 제한해요")
c = Code(96, 196, 1728, L(36, 47), title="shop_server.py", fs=26, sid="read_code")
o.append(c.html())
o.append(c.mark(1, 0, "read_only_hint=True", SET))
o.append(c.tag(1, 0, "데이터를 바꾸지 않는다는 표시", SET))
o.append(c.mark(2, 4, "raise ToolError", ERR))
o.append(c.tag(2, 4, "1강은 안내 문장을 return했어요", ERR))
o.append(c.mark(3, 9, 'Literal["평일", "주말"]', DESC))
o.append(c.tag(3, 9, "두 값만 받아요", DESC))
o.append(caption(196 + c.h + 40, "함수 안의 코드는 1강과 거의 같고, 힌트와 인자의 타입이 달라졌어요.", 4))
o.append(why("모델이 '토요일'처럼 정하지 않은 값을 보내면 함수를 실행하기 전에 거절해요", 4))
d.save("read_code", o, "src/shop_server.py에 있는 읽기 도구 두 개예요. 데코레이터의 annotations에 read_only_hint를 넣으면, 데이터를 바꾸지 않는 도구라고 호스트에 알려요. 호스트는 Claude Code처럼 사람이 쓰는 앱이에요. 1강의 get_price는 없는 상품이 오면 안내 문장을 return해서, 받는 쪽에서 성공한 결과와 구분할 수 없었어요. 여기서는 ToolError를 내서 실패한 결과로 보내요. get_hours는 인자의 타입을 str 대신 Literal로 적었어요. LLM API와 프롬프팅 5강에서 Pydantic과 함께 쓴 Literal이에요. 그래서 평일과 주말 말고 다른 값은 받지 않아요.", part=("p2", "읽기 도구"))

gh = TOOLS6["get_hours"]["inputSchema"]
o = d.page("literal", "2. 읽기 도구", "Literal에 적은 값은 enum이 되고, 다른 값은 거절돼요")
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
o.append(caption(196 + max(t1.h, t2.h) + 40, "1강에서는 설명에만 적어 둬서, 다른 값이 와도 함수가 실행됐어요.", 4))
d.save("literal", o, "왼쪽은 모델이 받는 get_hours의 인자 설명이에요. Literal에 적은 두 값이 고를 수 있는 값의 목록인 enum에 들어 있고, 모델은 이 목록을 보고 값을 골라요. 그래도 다른 값이 올 수 있으니 오른쪽처럼 토요일을 보내 봤어요. 명령에 쓴 MCP Inspector는 5파트에서 배워요. 서버는 함수를 실행하지 않고, 평일이나 주말이어야 한다는 오류를 보냈어요. 1강처럼 도구 설명에만 적었다면 토요일이 와도 함수가 실행돼요. 왼쪽 JSON은 도구 목록에서 이 도구의 것만 옮기고 줄을 다시 나눴어요. 뒤에 나오는 스키마도 같은 방법으로 옮겼어요.")

o = d.page("read_only", "2. 읽기 도구", "readOnlyHint는 데이터를 바꾸지 않는 도구라는 표시예요")
rows = [("cmd", "npx -y @modelcontextprotocol/inspector --cli uv run shop_server.py --method tools/list |"), ("cmd2", "  grep -E '\"name\"|readOnlyHint'")] + out_rows(O("155-12"), "json")
t = Term(96, 200, 1728, rows, fs=30, title="터미널", sid="read_only", lh=1.65)
o.append(t.html())
for k, nm in enumerate(("get_price", "get_hours", "find_order")):
    o.append(t.mark(1, t.find(f'"{nm}"'), f'"{nm}"', RES))
o.append(t.mark(2, t.find('"place_order"'), '"place_order"', SET))
o.append(t.tag(2, t.find('"place_order"'), "아래에 readOnlyHint 줄이 없어요", SET))
o.append(caption(200 + t.h + 50, "힌트는 서버를 만든 사람이 직접 적는 값이라, 실제 동작과 다를 수 있어요.", 3))
d.save("read_only", o, "도구 목록에서 이름과 힌트 줄만 grep으로 골랐어요. 파이썬의 read_only_hint가 JSON에서는 readOnlyHint로 적혀요. 읽기 도구 세 개에는 true가 있고, place_order 아래에는 힌트 줄이 없어요. 이 힌트가 있으면 호스트에서 조회는 바로 실행하고 주문은 사람에게 확인받게 할 수 있어요. 실제로 어떻게 할지는 호스트마다 달라요. 힌트는 서버를 만든 사람이 직접 적는 값이라, 데이터를 지우는 도구에 true라고 적어도 막을 방법이 없어요. 그래서 MCP 명세에는 믿을 수 있는 서버가 아니면 힌트를 믿지 말라고 적혀 있어요. 남이 만든 서버를 살펴보는 방법은 5강에서 배워요.")

# =====================================================================================================================
# part 3: 쓰기 도구
# =====================================================================================================================
o = d.page("order_code", "3. 쓰기 도구", "주문 번호와 합계는 서버에서 만들어 Order로 반환해요")
c = Code(96, 196, 1728, L(16, 16) + "\n\n" + L(19, 23) + "\n\n" + L(50, 57), title="shop_server.py", fs=22, sid="order_code")
o.append(c.html())
o.append(c.band(1, 2, 6, RES, 0.18))
o.append(c.tag(1, 3, "결과의 모양", RES))
i51 = c.find("def place_order")
o.append(c.mark(2, i51, "product: Product", DESC))
o.append(c.mark(2, i51, "Field(ge=1, le=20", DESC))
o.append(c.mark(3, c.find("total=PRICES"), "total=PRICES[product] * qty", RES))
o.append(c.tag(3, c.find("total=PRICES"), "합계 계산", RES))
o.append(c.mark(4, c.find("save_orders(orders)"), "save_orders(orders)", SET))
o.append(c.tag(4, c.find("save_orders(orders)"), "파일에 저장", SET))
o.append(caption(196 + c.h + 40, "모델은 상품과 개수만 정하고, 주문 번호와 합계는 서버 코드에서 만들어요.", 5))
d.save("order_code", o, "주문을 저장하는 쓰기 도구예요. 위쪽의 Order는 결과의 모양을 정한 Pydantic 모델이고, 주문 번호, 상품, 개수, 합계가 들어 있어요. place_order의 product는 상품 세 개만 받는 Product이고, qty는 1 이상 20 이하인 정수예요. 이 범위가 스키마에 어떻게 적히는지는 다음 장에서 봐요. 함수 안에서는 저장된 주문 수에 1을 더해 번호를 만들고, 가격에 개수를 곱해 합계를 계산한 다음 파일에 저장해요. 모델에게 합계를 맡기면 틀릴 수 있어서, 1강에서처럼 계산은 코드에서 해요.", part=("p3", "쓰기 도구"))

po = TOOLS6["place_order"]
o = d.page("field_schema", "3. 쓰기 도구", "Field에 적은 범위는 스키마의 minimum과 maximum이 돼요")
c = Code(96, 196, 1728, "Product = " + SV[15].split(" = ", 1)[1] + "\nqty: Annotated[int, Field(ge=1, le=20, description=\"개수\")]", title="파이썬", fs=28, sid="field_schema")
o.append(c.html())
t = Term(96, 196 + c.h + 30, 1728, out_rows("\n".join(pj(po["inputSchema"], width=90)), "json"), fs=26, title="place_order의 inputSchema", sid="field_schema")
o.append(t.html())
o.append(c.mark(1, 0, '["형광펜", "스프링노트", "볼펜"]', DESC))
o.append(t.mark(1, t.find('"enum"'), '"enum"', DESC))
o.append(c.mark(2, 1, "ge=1", SET))
o.append(t.mark(2, t.find('"minimum"'), '"minimum": 1', SET))
o.append(c.mark(3, 1, "le=20", SET))
o.append(t.mark(3, t.find('"maximum"'), '"maximum": 20', SET))
o.append(c.mark(4, 1, 'description="개수"', DESC))
o.append(t.mark(4, t.find('"description"'), '"개수"', DESC))
o.append(caption(196 + c.h + 30 + t.h + 40, "ge는 greater or equal(이상), le는 less or equal(이하)이에요.", 4))
d.save("field_schema", o, "위의 파이썬 코드가 아래 JSON으로 바뀌어요. 클릭할 때마다 짝이 되는 곳을 표시할게요. Product에 적은 상품 세 개는 enum이 되고, ge=1과 le=20은 minimum 1과 maximum 20이 돼요. description에 적은 개수는 인자의 설명이 돼요. 1강에서는 이 설명을 docstring의 Args에 적었는데, MCP 서버에서는 Field의 description에 적어요. 모델은 이 JSON을 읽고 1개에서 20개 사이로 정해요. 그래도 0개가 오면 어떻게 되는지는 4파트에서 봐요.")

o = d.page("output_schema", "3. 쓰기 도구", "Order를 반환하면 결과가 글과 JSON으로 함께 가요")
t1 = Term(96, 196, 700, out_rows("\n".join(pj(po["outputSchema"], width=38)), "json"), fs=21, lh=1.7, title="place_order의 outputSchema", sid="output_schema")
o.append(t1.html())
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name place_order \\"), ("cmd2", "  --tool-arg \"product=볼펜\" --tool-arg qty=3")] + out_rows(O("155-02"), "json")
t2 = Term(836, 196, 988, rows, fs=fit_fs(rows, 988, 20), title="터미널", sid="output_schema", lh=1.7)
o.append(t2.html())
o.append(t1.mark(1, t1.find('"title"'), '"Order"', RES))
o.append(t2.mark(2, t2.find('"text": '), '"text"', A))
o.append(t2.tag(2, t2.find('"content"'), "사람과 모델이 읽는 글", A, size=22))
o.append(t2.rows_band(3, t2.find('"structuredContent"'), t2.find('"structuredContent"') + 5, RES, 0.25))
o.append(t2.tag(3, t2.find('"structuredContent"'), "프로그램이 읽는 JSON", RES, size=22))
o.append(caption(196 + max(t1.h, t2.h) + 40, "글만 반환한 2강의 도구는 JSON에도 result 하나뿐이었는데, 지금은 네 항목으로 나뉘어요.", 4))
d.save("output_schema", o, "왼쪽의 outputSchema에는 Order의 네 항목과 타입이 적혀 있어요. 오른쪽은 Inspector로 볼펜 세 개를 주문한 결과예요. 앞에서 시험 클라이언트가 A1을 저장해 둬서 이번 번호는 A2예요. 결과를 보면 같은 주문이 두 번 들어 있어요. content의 text는 사람과 모델이 읽을 글이고, structuredContent는 프로그램이 읽을 JSON이에요. 물류팀 앱이라면 글에서 숫자를 찾지 않고 total에서 15000을 바로 꺼내면 돼요.")

o7 = O("155-07").split("\n\n")
o = d.page("orders_json", "3. 쓰기 도구", "서버를 새로 켜도 주문 번호는 이어져요")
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
o.append(caption(196 + t2.h + 40, "주문은 서버 파일 옆의 orders.json에 남아 있어서, 다음 주문은 A3이 돼요.", 4))
d.save("orders_json", o, "스프링노트 두 개와 형광펜 한 개를 차례로 주문했어요. Inspector는 요청을 보낼 때마다 서버를 켜고 끄는데도 번호가 A1에서 A2로 이어졌어요. 주문을 서버 파일 옆의 orders.json에 저장하기 때문이에요. 오른쪽이 두 번 주문한 뒤의 파일이에요. 주문 번호를 키로 쓰고, 그 안에 Order의 네 항목이 들어 있어요. 새 번호는 파일에 있는 주문 수에 1을 더해서 만들어요. 그래서 주문이 없는 폴더에서는 A1부터 시작하고, 여러분의 폴더에 주문이 남아 있으면 그다음 번호가 나와요.")

o = d.page("find_order", "3. 쓰기 도구", "find_order로 저장한 주문 찾기")
c = Code(96, 196, 780, L(60, 66), title="shop_server.py", fs=20, lh=1.8, sid="find_order")
o.append(c.html())
o.append(c.mark(1, 1, "-> Order", RES))
o.append(c.mark(2, 5, "raise ToolError", ERR))
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name find_order --tool-arg order_id=A1")] + out_rows(O("155-08"), "json")
t = Term(904, 196, 920, rows, fs=fit_fs(rows, 920, 20), title="터미널", sid="find_order", lh=1.8)
o.append(t.html())
o.append(t.rows_band(3, t.find('"structuredContent"'), t.find('"structuredContent"') + 5, RES, 0.25))
o.append(c.mark(4, 0, "read_only_hint=True", SET))
o.append(tag(96, 196 + c.h + 50, "파일을 읽기만 해서 힌트를 붙였어요", SET, 4, w=780, lead=False))
d.save("find_order", o, "find_order는 주문 번호를 받아 orders.json에서 주문을 찾아요. place_order처럼 Order를 반환해서 결과의 모양도 같아요. 앞 장에서 저장한 A1을 찾았더니 스프링노트 두 개, 9000원이 나왔어요. 없는 번호를 넣으면 ToolError를 내는데, 그 결과는 4파트에서 봐요. 같은 파일을 쓰지만 읽기만 하는 도구라서 read_only_hint를 붙였어요.")

# =====================================================================================================================
# part 4: 실패 알리기
# =====================================================================================================================
o = d.page("tool_error", "4. 실패 알리기", "ToolError를 내면 isError가 true인 결과가 가요")
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name get_price --tool-arg \"product=미니 스프링노트\"")] + out_rows(O("155-04"), "json")
t = Term(96, 196, 1728, rows, fs=27, title="터미널", sid="tool_error")
o.append(t.html())
o.append(t.mark(1, t.find("상품 목록에 없어요."), "상품 목록에 없어요.", ERR))
o.append(t.mark(2, t.find('"isError"'), '"isError": true', ERR))
o.append(t.mark(3, t.find("Tool 'get_price' failed"), "Tool 'get_price' failed", GRAY))
o.append(t.mark(4, t.find('{"error"'), '"tool_is_error"', GRAY))
o.append(caption(196 + t.h + 40, "끝의 두 줄은 서버 기록과 Inspector의 안내라서 모델에게 가지 않아요.", 4))
d.save("tool_error", o, "상품 목록에 없는 미니 스프링노트의 가격을 물어봤어요. 도구에서 ToolError를 냈지만 서버는 멈추지 않고, isError가 true인 결과를 보냈어요. content에는 ToolError에 적은 문장이 들어 있어요. 모델은 이 글을 읽고 다른 상품을 찾거나 고객에게 되물을 수 있어요. ToolError 대신 ValueError를 내도 isError는 true지만, SDK가 예상하지 못한 오류의 내용을 가려서 이유가 빠져요. 끝의 두 줄 가운데 첫 줄은 서버의 기록이고, 둘째 줄은 Inspector가 도구에서 오류가 났다고 덧붙인 글이에요.", part=("p4", "실패 알리기"))

o = d.page("qty0", "4. 실패 알리기", "0개 주문은 함수를 실행하기 전에 거절돼요")
rows = [("cmd", INS), ("cmd2", "  --method tools/call --tool-name place_order --tool-arg product=스프링노트 --tool-arg qty=0")] + unwrap_n(out_rows(O("155-03"), "json"))
t = Term(96, 196, 1728, rows, fs=23, title="터미널", sid="qty0")
o.append(t.html())
o.append(t.mark(1, 1, "qty=0", Q))
i = t.find("Input should be")
o.append(t.box(2, i, "Input should be greater than or equal to 1", ERR))
o.append(t.mark(3, t.find("rejected arguments"), "rejected arguments: ['qty']", GRAY))
o.append(caption(196 + t.h + 40, "place_order가 실행되지 않아서 orders.json에도 저장되지 않아요.", 4))
d.save("qty0", o, "이번에는 스프링노트를 0개 주문했어요. Field에 1 이상이라고 적었으니, 서버는 place_order를 실행하기 전에 인자를 검사하고 1보다 크거나 같아야 한다는 오류를 보냈어요. LLM API와 프롬프팅 5강에서 본 Pydantic의 오류 메시지예요. 함수가 실행되지 않았으니 0원짜리 주문이 파일에 남지도 않아요. 함수 안에서 if로 검사해도 되지만, 타입에 적으면 모델이 읽는 스키마에도 범위가 들어가요. 그러면 모델이 처음부터 맞는 값을 보낼 가능성이 커져요.")

e153 = read_out(os.path.join(HERE, "..", "..", "153-tool-calling", "tools"), "153-09").split("\n\n")[1].split("\n")[1]
o = d.page("no_order", "4. 실패 알리기", "프로그램이 멈춘 KeyError, 결과로 돌아온 ToolError")
t1 = Term(96, 210, 1728, out_rows(e153), fs=44, lh=1.7, title="1강 · 없는 도구 이름을 확인하지 않고 찾았을 때", sid="no_order")
o.append(t1.html())
o.append(t1.box(1, 0, e153, ERR))
last = O("155-01").split("\n")[-2:]
t2 = Term(96, 210 + t1.h + 56, 1728, out_rows("\n".join(last)), fs=36, lh=1.8, title="3강 · find_order로 A9를 찾았을 때 (test_client.py)", sid="no_order")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 0, "True", ERR))
o.append(t2.mark(3, 0, "A9 주문이 없어요.", ERR))
o.append(caption(210 + t1.h + 56 + t2.h + 50, "위에서는 프로그램이 멈췄고, 아래에서는 클라이언트와 서버가 모두 계속 실행됐어요.", 4))
d.save("no_order", o, "위쪽은 1강에서 없는 도구 이름을 확인하지 않고 찾다가 난 KeyError예요. 이 오류로 프로그램이 멈췄어요. 아래쪽은 오늘 만든 서버에서 없는 주문 A9를 찾은 결과예요. 클라이언트는 is_error가 True라는 것과 이유를 받고 끝까지 실행됐고, 서버도 꺼지지 않았어요. 모델을 연결했다면 이 글을 읽고 고객에게 주문 번호를 다시 물을 수 있어요.")

# =====================================================================================================================
# part 5: Inspector로 시험하기
# =====================================================================================================================
CMD = ["npx -y @modelcontextprotocol/inspector --cli \\", "  uv run shop_server.py \\", "  --method tools/call --tool-name place_order \\", '  --tool-arg "product=볼펜" --tool-arg qty=3']
o = d.page("inspector_cli", "5. Inspector로 시험하기", "Inspector 명령은 세 부분으로 나뉘어요")
c = Code(96, 210, 1240, "\n".join(CMD), title="터미널에 입력할 명령 (\\를 빼고 한 줄로 이어 써도 돼요)", lang="sh", fs=40, lh=1.9, sid="inspector_cli")
o.append(c.html())
o.append(c.band(1, 0, 0, RPC, 0.30))
o.append(side(c, 1, 0, "Inspector를 터미널에서 실행", RPC, w=460, size=26))
o.append(c.band(2, 1, 1, SRV, 0.30))
o.append(side(c, 2, 1, "서버를 실행하는 명령", SRV, w=460, size=26))
o.append(c.band(3, 2, 3, CALL, 0.30))
o.append(side(c, 3, 2, "보낼 요청과 인자", CALL, w=460, size=26))
o.append(caption(210 + c.h + 50, "--cli를 빼면 브라우저에 화면이 열려서 버튼으로 시험해요.", 4))
o.append(why("클라이언트 코드를 짜기 전에 서버만 따로 확인할 수 있어요", 4))
d.save("inspector_cli", o, "MCP Inspector는 MCP 서버를 시험하는 공식 도구예요. 첫째 줄에서는 npx로 Inspector를 받아 터미널에서 실행해요. -y를 붙이면 처음 받을 때 설치할지 묻지 않아요. 둘째 줄에는 우리 서버를 켜는 명령을 적고, 나머지 두 줄에는 보낼 요청을 적어요. --method에는 tools/call을, --tool-name에는 도구 이름을 적고, --tool-arg에는 인자를 이름=값으로 하나씩 적어요. 값에 띄어쓰기가 있으면 따옴표로 묶어요. 줄 끝의 역슬래시는 명령이 다음 줄로 이어진다는 표시라서, 그 뒤에 빈칸이 있으면 오류가 나요.", part=("p5", "Inspector로 시험하기"))

rr = [["test_client.py (2강의 Client)", "여러 단계를 같은 순서로 되풀이할 때", "시험 코드를 직접 짜야 해요"],
      ["Inspector --cli", "요청 하나와 오류 글을 빨리 확인할 때", "호출할 때마다 서버를 새로 켜요"],
      ["Inspector 화면 (--cli 없이)", "도구 목록을 보며 버튼으로 시험할 때", "브라우저가 필요해요"],
      ["Claude Code 같은 호스트", "모델이 도구를 맞게 고르는지 볼 때", "실행할 때마다 결과가 달라져요"]]
o = d.page("vs_client", "5. Inspector로 시험하기", "확인하려는 내용에 따라 시험 방법을 골라요")
o.append(table(96, 210, 1728, [("도구", 580), ("알맞은 때", 640), ("불편한 점", 508)], rr, fs=30, rowh=120,
               colors={(1, 0): RPC, (2, 0): RPC}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "서버를 고치면 Inspector로 먼저 확인하고, 그다음에 모델을 연결해 봐요.", 2))
d.save("vs_client", o, "서버를 시험하는 방법 네 가지예요. test_client.py 같은 시험 코드는 주문하고 찾는 순서를 매번 똑같이 되풀이할 때 좋아요. Inspector의 터미널 모드는 코드를 짜지 않고 요청 하나를 보낼 때 편해요. --cli를 빼면 브라우저에서 도구 목록을 보며 시험할 수 있어요. 모델이 질문을 읽고 도구를 맞게 고르는지는 Claude Code 같은 호스트에 등록해야 볼 수 있어요. 다만 모델을 연결하면 결과가 매번 달라져서, 잘못됐을 때 서버 문제인지 모델 문제인지 알기 어려워요. 그래서 서버만 먼저 확인해요.")

# =====================================================================================================================
# part 6: Claude Code에 등록하기
# =====================================================================================================================
o = d.page("mcp_add", "6. Claude Code에 등록하기", "claude mcp add로 등록하고 list로 연결 확인하기")
o5 = O("155-05")
rows = [("cmd", "claude mcp add shop -- uv run shop_server.py")] + out_rows(o5.split("\n\n")[0]) + [("out", ""), ("cmd", "claude mcp list")] + out_rows(o5.split("\n\n", 1)[1])
t = Term(96, 200, 1728, rows, fs=34, title="터미널 · ~/shop-mcp", sid="mcp_add", lh=1.65)
o.append(t.html())
o.append(t.mark(1, 0, "--", SET))
o.append(t.tag(1, 0, "-- 뒤에 서버를 실행하는 명령", SET, size=28))
o.append(t.mark(2, 1, "local config", SET))
o.append(t.mark(3, t.find("Connected"), "✔ Connected", RES))
o.append(t.tag(3, t.find("Connected"), "위 명령대로 등록하면 uv run shop_server.py로 나와요", GRAY, size=24))
o.append(caption(200 + t.h + 50, "Claude Code는 도구를 실행하기 전에 도구 이름과 인자를 보여 주고 허용할지 물어요.", 4))
d.save("mcp_add", o, "이제 Claude Code에서 이 서버를 써요. 프로젝트 폴더에서 claude mcp add 뒤에 서버 이름을 적고, 빼기 기호 두 개 뒤에 서버를 실행하는 명령을 적어요. 범위를 적지 않으면 local로 등록돼서 이 폴더에서 나만 쓰고, 설정은 홈 폴더의 .claude.json에 저장돼요. claude mcp list를 실행하면 서버를 켜 보고 연결됐는지 보여 줘요. 화면에는 python shop_server.py라고 나왔지만, 위 명령대로 등록하면 uv run으로 시작해요. 연결됐으면 claude를 켜고 스프링노트 두 개 주문해 줘라고 입력해 보세요. 다 쓴 다음에는 claude mcp remove shop으로 지워요. Claude Code는 2.1.353을 썼어요.", part=("p6", "Claude Code에 등록하기"))

o11 = O("155-11").split("\n\n")
o = d.page("scope_project", "6. Claude Code에 등록하기", "--scope project로 팀과 함께 쓰기")
rows = [("cmd", "claude mcp add --scope project shop -- uv run shop_server.py")] + out_rows(o11[0])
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
o.append(caption(196 + t1.h + 24 + max(c.h, t2.h) + 36, "Git으로 받은 서버는 명령을 읽어 보고 허용해야 켜져요.", 4))
d.save("scope_project", o, "팀원과 같은 서버를 쓰려면 --scope project를 붙여 등록해요. 그러면 프로젝트 폴더에 .mcp.json이 생기고, 서버 이름과 실행할 명령이 적혀요. 이 파일을 Git에 올리면 팀원도 같은 설정을 받아요. 그런데 목록에는 Connected가 아니라 Pending approval이 나와요. 이 파일에는 내 컴퓨터에서 실행할 명령이 들어 있어서, claude를 켜고 직접 허용해야 서버가 켜져요. 다만 대화 화면 없이 claude -p로 실행하면 묻지 않고 켠다고 공식 문서에 적혀 있어요. 자동화 작업에 쓰는 저장소라면 .mcp.json이 바뀔 때 더 꼼꼼히 검토해야 해요. 남이 만든 서버를 확인하는 순서는 5강에서 배워요.")

# =====================================================================================================================
# part 7: 업무에 적용하기
# =====================================================================================================================
o = d.page("x_path", "7. 업무에 적용하기", "상대 경로로 저장하면 서버를 실행한 폴더에 파일이 생겨요")
c = Code(96, 196, 1728, 'ORDERS_FILE = Path("orders.json")                              # 상대 경로\nORDERS_FILE = Path(__file__).resolve().parent / "orders.json"  # 지금 코드',
         title="shop_server.py의 한 줄", fs=30, sid="x_path", hl={0: ERR, 1: RES})
o.append(c.html())
rows = [("cmd", "npx -y @modelcontextprotocol/inspector --cli python app/shop_server.py \\"), ("cmd2", "  --method tools/call --tool-name place_order --tool-arg product=스프링노트 --tool-arg qty=1"),
        ("cmd", "find . -type f | sort")] + out_rows(O("155-13"))
t = Term(96, 196 + c.h + 30, 1728, rows, fs=30, lh=1.65, title="터미널 · 상대 경로로 바꾼 서버를 바깥 폴더에서 실행", sid="x_path")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.mark(2, t.find("app/shop_server.py", 1), "./app/shop_server.py", SRV))
o.append(t.mark(3, t.find("./orders.json"), "./orders.json", ERR))
o.append(t.tag(3, t.find("./orders.json"), "app 폴더가 아니라 실행한 폴더에", ERR))
o.append(caption(196 + c.h + 30 + t.h + 40, "어느 폴더에서 실행할지는 호스트마다 달라서, 경로는 서버 파일을 기준으로 적어요.", 4))
d.save("x_path", o, "경로를 Path('orders.json')처럼 상대 경로로 적으면 서버를 실행한 폴더에 파일이 생겨요. 서버를 app 폴더에 두고 바깥 폴더에서 실행해 봤더니 orders.json이 app 바깥에 생겼어요. 호스트가 다음 날 다른 폴더에서 서버를 켜면 어제 저장한 주문이 사라진 것처럼 보여요. 지금 코드처럼 __file__로 서버 파일의 위치를 구해서 그 옆에 저장하면, 어디서 실행해도 같은 파일을 써요.", part=("p7", "업무에 적용하기"))

rr = [["주문 찾기, 오늘 주문 목록", "읽기", "만들어요. read_only_hint를 붙여요"],
      ["상품 가격, 재고 조회", "읽기", "만들어요"],
      ["주문 넣기", "쓰기", "값을 제한하고, 호스트에서 사람이 확인해요"],
      ["주문 취소", "쓰기", "실행하기 전에 서버가 되물어요 (5강)"],
      ["상품 삭제, 가격 변경", "쓰기", "만들지 않아요. 관리 화면에서 처리해요"]]
o = d.page("x_writes", "7. 업무에 적용하기", "도구로 만들 일과 사람이 직접 할 일 나누기")
o.append(table(96, 210, 1728, [("하는 일", 620), ("종류", 240), ("MCP 서버에서", 868)], rr, fs=30, rowh=110,
               colors={(0, 1): RES, (1, 1): RES, (2, 1): SET, (3, 1): SET, (4, 1): ERR}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 110) + 40, "도구로 만들지 않은 일은 모델이 호출할 수 없어요.", 2))
d.save("x_writes", o, "회사의 주문 시스템을 MCP 서버로 만든다면 어떤 일을 도구로 만들지부터 정해요. 조회는 잘못 호출해도 데이터가 바뀌지 않으니 넉넉히 만들어요. 주문 넣기는 상품과 개수를 제한하고, 호스트에서 사람이 확인하게 해요. 취소는 5강에서 서버가 실행하기 전에 한 번 더 묻게 만들어요. 상품 삭제나 가격 변경은 되돌리기 어려우니 도구를 만들지 않고 담당자가 관리 화면에서 해요. 여러 앱이 이 서버를 쓰기 시작하면 도구 설명을 고칠 때도 조심해야 해요. 설명 한 줄만 바뀌어도 모델이 다른 도구를 고를 수 있으니, 실습 6번처럼 도구 목록을 저장해 두고 바뀐 곳을 검토받아요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Input should be '평일' or '주말'", "Literal에 없는 값을 보냈어요", "inputSchema의 enum에서 골라요"],
           ["Input should be greater than or equal to 1", "Field의 범위를 벗어났어요", "minimum과 maximum 사이로 보내요"],
           ["\"isError\": true", "도구에서 오류가 났어요", "content에 적힌 이유를 읽어요"],
           ["claude mcp list에 Failed to connect", "등록한 명령으로 서버가 켜지지 않아요", "uv run shop_server.py를 먼저 실행해 봐요"],
           ["⏸ Pending approval", ".mcp.json의 서버를 아직 허용하지 않았어요", "명령을 읽고 claude에서 허용해요"],
           ["orders.json이 다른 폴더에 생겨요", "상대 경로로 저장했어요", "Path(__file__).resolve().parent를 써요"]],
          "위의 두 줄은 모델이나 사람이 틀린 값을 보냈을 때 나와요. isError가 true면 content에 적힌 이유부터 읽어요. Failed to connect는 오늘 보지 않은 메시지인데, 등록한 명령으로 서버가 켜지지 않을 때 나와요. 그 명령을 터미널에서 직접 실행해 보면 원인을 찾기 쉬워요. 마지막 줄은 오류가 나지 않아서 늦게 발견돼요. 저장한 주문이 안 보이면 다른 폴더에 orders.json이 생겼는지 찾아보세요.",
          cols=(("메시지·증상", 680), ("원인", 520), ("해결", 528)), fs=22, rowh=100)
d.recap([("데이터를 바꾸지 않는 도구", "read_only_hint", "@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))", SET),
         ("정해 둔 값만 받을 때", "Literal", 'day: Literal["평일", "주말"]', DESC),
         ("숫자의 범위를 정할 때", "Field", "qty: Annotated[int, Field(ge=1, le=20)]", DESC),
         ("결과를 JSON으로도 보낼 때", "BaseModel", "def place_order(...) -> Order:", RES),
         ("실패한 이유를 알릴 때", "ToolError", 'raise ToolError("A9 주문이 없어요.")', ERR),
         ("Claude Code에서 쓸 때", "claude mcp add", "claude mcp add shop -- uv run shop_server.py", RPC)],
        "4강에서는 같은 서버에 상품 목록과 답글 요청문을 추가하고, 팀이 주소로 접속하게 열어요.",
        "읽기 도구에는 read_only_hint를 붙이고, 받을 값은 Literal과 Field로 제한해요. 결과를 Pydantic 모델로 반환하면 다른 프로그램에서 JSON으로 읽고, 실패한 이유를 ToolError에 적으면 모델이 읽어요. 아직은 내 컴퓨터에서만 쓸 수 있는 서버예요. 다음 강의에서는 같은 서버를 HTTP로 열어 팀이 함께 쓰게 해요.")
d.cheatsheet("쇼핑몰 MCP 서버의 코드와 명령",
             ("서버 코드", SRV, [("read_only_hint=True", "데이터를 바꾸지 않는다는 표시"), ("Literal[...]", "고를 수 있는 값 (enum)"), ("Field(ge=1, le=20)", "1 이상 20 이하"),
                               ("-> Order", "결과를 글과 JSON으로 보내기"), ("raise ToolError", "실패한 이유 알리기"), ("Path(__file__)", "서버 파일의 위치")]),
             ("시험하고 등록하기", RPC, [("inspector --cli", "터미널에서 요청 하나 보내기"), ("--method tools/list", "도구 목록과 스키마 보기"), ("--tool-arg 이름=값", "인자 하나 넣기"),
                                   ("claude mcp add", "이 폴더에서 나만 쓰게 등록하기"), ("--scope project", ".mcp.json으로 팀과 함께 쓰기"), ("claude mcp remove", "등록 지우기")]),
             "왼쪽은 서버 코드, 오른쪽은 서버를 시험하고 등록할 때 쓴 명령이에요. 서버를 고칠 때마다 Inspector로 도구 목록과 요청 하나를 확인한 다음 Claude Code에서 써 보세요. 4강에서도 이 서버를 그대로 이어서 써요.", kw=(330, 330))

PARTS = [("Lightbulb", Q, "들어가기", "from_ten", "run_client"), ("Search", RES, "읽기 도구", "read_code", "read_only"), ("Database", SET, "쓰기 도구", "order_code", "find_order"),
         ("Warning", ERR, "실패 알리기", "tool_error", "no_order"), ("Tool", RPC, "Inspector로 시험하기", "inspector_cli", "vs_client"),
         ("Link", A, "Claude Code에 등록하기", "mcp_add", "scope_project"), ("Star", SRV, "업무에 적용하기", "x_path", "x_writes")]
WANT = ["cover", "toc", "from_ten", "run_client", "read_code", "literal", "read_only", "order_code", "field_schema", "output_schema", "orders_json", "find_order",
        "tool_error", "qty0", "no_order", "inspector_cli", "vs_client", "mcp_add", "scope_project", "x_path", "x_writes", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 도구 네 개가 하는 일을 보고, 시험 클라이언트로 완성한 서버를 실행해요. 2파트에서는 읽기 도구에서 받을 값을 정하고, 3파트에서는 주문을 저장하는 도구를 만들어요. 4파트에서는 틀린 값을 보내고 어떤 오류를 받는지 확인해요. 5파트와 6파트에서는 Inspector로 시험하고 Claude Code에 등록해요. 마지막으로 파일이 다른 폴더에 생기는 문제를 고치고, 회사 시스템에서 어떤 일을 도구로 만들지 정해 봐요.")
