"""Generates every slide of "에이전트와 도구" (LangChain과 LangGraph 4강) and slides/deck.json.

Story: the create_agent of 1강 gets what it needs to be used for real. Part 1 names the three gaps (making tools, tools
from another server, limits and approval). Part 2 makes tools with @tool and looks inside the tool object. Part 3 gives
the agent a system_prompt and reads the message log of two tool calls in one turn. Part 4 loads the shop MCP server's
four tools with MCPAdapter (langchain.mcp, beta), reads the schemas that came along, and shows how to read old examples that
use MultiServerMCPClient. Part 5 is middleware: ToolCallLimitMiddleware with end and continue. Part 6 is HumanInTheLoopMiddleware: where
it stops, what __interrupt__ holds, approve and reject, and orders.json holding only the approved order. Part 7 is the
errors (resuming without a checkpointer) and choosing which tools need approval.

Every terminal line is real: tools/gen_responses.py (161-01..06, README answers) and tools/gen_slides_extra.py (161-07..12:
the StructuredTool type and its not-callable error, the MCP tool schemas, resuming without a checkpointer, the decisions
interrupt_on allows, the __interrupt__ value, the langchain.mcp beta warning) ran on 2027-01-02 on a 4-CPU GitHub Actions
Linux server with Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-ollama 1.2.0 and mcp 2.4.0.
Code cards are the real files in src/.

Colors (shared with LangChain과 LangGraph 1~3·5~7강): user input orange OR, model answer teal TEAL, messages and prompt template
blue BL, tools and tool calls purple PUR, graph state and nodes green GR, errors red RED, settings and middleware magenta MAG.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching read for this deck):
1. one focal object a slide: the terminal, the code or one diagram; a second panel is a smaller satellite
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above); middleware is always magenta, wherever it sits
5. a comparison changes one thing (end and continue on the same question, approve and reject on the same order)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "에이전트와 도구", subject="LangChain과 LangGraph", n=4)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, MSG, TOOL, NODE, ERR, SET = OR, TEAL, BL, PUR, GR, RED, MAG


def src(name, a=None, b=None):
    """Lines a..b (1-based, inclusive) of a real file in src/."""
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")
    return "\n".join(lines[(a or 1) - 1:b or len(lines)])


def block(text, head):
    for b in text.split("\n\n== "):
        b = b if b.startswith("== ") else "== " + b
        if b.startswith(head):
            return b.rstrip()
    raise ValueError(head)


L4, L5 = O("161-04"), O("161-05")

# cover
# =====================================================================================================================
art = []
art.append(p(f"position:absolute;left:1140px;top:300px;width:280px;height:96px;box-sizing:border-box;border-radius:16px;border:4px solid #7EE787;background:#252C3A;"
             f"display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:34px;font-weight:700;color:#DCE6FF", "model", rise(2)))
art.append(p(f"position:absolute;left:1500px;top:300px;width:280px;height:96px;box-sizing:border-box;border-radius:16px;border:4px solid #7EE787;background:#252C3A;"
             f"display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:34px;font-weight:700;color:#DCE6FF", "tools", rise(2)))
art.append(arrow(1428, 348, 1492, 348, "#C4B2FF", 2, 4, 14))
art.append(p(f"position:absolute;left:1300px;top:470px;width:320px;height:80px;box-sizing:border-box;border-radius:14px;border:3px dashed #F29AC6;"
             f"display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:700;color:#F29AC6", "사람 승인", rise(3)))
art.append(arrow(1460, 462, 1460, 404, "#F29AC6", 3, 4, 14))
art.append(p(f"position:absolute;left:1140px;top:620px;width:640px;font-family:{MONO};font-size:26px;font-weight:700;color:#BFC6D4;white-space:nowrap",
             e("place_order {'product': '스프링노트', 'qty': 2}"), fade(3)))
d.cover(["주문은", "승인받고 실행해요"], ["도구를 연결하고, 횟수를 제한하고,", "사람이 승인한 주문만 저장해요"], art,
        "1강에서는 create_agent로 가격과 운영 시간을 조회하는 에이전트를 만들었어요. 오늘은 이 에이전트에 주문을 저장하는 도구를 연결해요. 가격 조회는 틀려도 다시 물어보면 되지만, 주문은 도구를 실행하는 순간 저장돼요. 그래서 호출 횟수를 제한하고, 주문은 사람이 승인한 다음에 실행하게 만들어요. 오른쪽 그림의 분홍 점선이 그 승인 단계이고, 아래 줄은 에이전트가 승인을 기다리며 보여 준 실제 주문이에요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("gaps", "1. 주문을 맡기기 전에", "주문을 저장하려면 1강의 에이전트에 세 가지가 더 필요해요")
o.append(p(f"position:absolute;left:96px;top:210px;font-family:{MONO};font-size:30px;color:{SUB};white-space:nowrap", e("agent = create_agent(model, tools=[get_price, get_hours])"), fade(1)))
o.append(nbox(560, 330, 340, 140, "model", NODE, "모델 호출", order=1, fs=40))
o.append(nbox(1020, 330, 340, 140, "tools", NODE, "도구 실행", order=1, fs=40))
o.append(arrow(908, 375, 1012, 375, TOOL, 1))
o.append(arrow(1012, 428, 908, 428, A, 1))
GAP = [("도구를 직접 만들기", "@tool, 2~3파트", TOOL, 96), ("다른 서버의 도구 연결하기", "MCP, 4파트", TOOL, 680), ("실행하기 전에 막기", "횟수 제한과 승인, 5~6파트", SET, 1264)]
for k, (h, s, c, x) in enumerate(GAP):
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{x}px;top:600px;width:560px;height:170px;box-sizing:border-box;border-radius:16px;border:4px dashed {c};'
             f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px">'
             + p(f"font-size:34px;font-weight:700;color:{c};white-space:nowrap", e(h)) + p(f"font-size:24px;color:{GRAY}", e(s)) + '</div>')
o.append(caption(830, "1강의 기본 설정으로는 모델을 5,000번 호출한 뒤에야 멈췄어요.", 4))
d.save("gaps", o, "1강의 에이전트예요. 모델이 도구를 고르면 실행하고, 결과를 다시 모델에게 보내는 일을 반복했죠. 주문까지 맡기려면 세 가지가 더 필요해요. 먼저 도구를 직접 만들고, 모델에게 어떤 이름과 설명이 전달되는지 확인해요. 그다음 도구 호출과 MCP 과목에서 만든 쇼핑몰 서버의 도구를 연결해요. 마지막으로 몇 번까지 호출할지, 주문을 바로 실행해도 되는지 정해요. 아래 5,000번은 1강에서 도구만 계속 고르는 가짜 모델로 확인한 값이에요. 오늘 나오는 터미널 출력은 모두 실제로 실행한 결과이고, 모델이 쓴 문장은 여러분 화면에서 조금 다를 수 있어요.", part=("p1", "주문을 맡기기 전에"))

# =====================================================================================================================
# part 2: @tool
# =====================================================================================================================
o = d.page("tool_deco", "2. @tool", "함수 위에 @tool을 붙이면 도구 객체가 돼요")
c = Code(96, 200, 1728, src("shop_tools.py", 7, 16), title="shop_tools.py", lang="py", fs=38, sid="tool_deco")
o.append(c.html())
o.append(c.ring(1, 0, "@tool", TOOL))
o.append(c.tag(1, 0, "1강 코드에 추가한 한 줄", TOOL, size=34))
o.append(c.mark(2, 1, "get_price", TOOL))
o.append(c.mark(3, 2, "상품 이름을 받아 가격을 알려 줘요.", MSG))
o.append(c.mark(4, 1, "product: str", SET))
o.append(why("모델에게 전달될 이름, 설명, 인자를 연결하기 전에 확인할 수 있어요", 5))
d.save("tool_deco", o, "1강의 get_price 함수에 @tool 한 줄만 추가했어요. @tool은 함수를 도구 객체로 바꾸는 데코레이터예요. 도구 이름은 함수 이름에서, 설명은 docstring에서, 인자의 이름과 타입은 타입 힌트에서 가져와요. 모델은 이 정보만 보고 도구를 고르니까, docstring에는 언제 쓰는 도구인지와 인자에 무엇을 넣는지를 적어요. 샵 기호로 적은 주석은 모델에게 전달되지 않아요.", part=("p2", "@tool"))

o = d.page("show_tools", "2. @tool", "모델에게 전달될 이름, 설명, 인자를 출력해요")
c = Code(96, 200, 1728, src("show_tools.py", 5, 11), title="show_tools.py", lang="py", fs=21, sid="show_tools")
o.append(c.html())
t = Term(96, 200 + c.h + 30, 1728, [("cmd", "uv run show_tools.py")] + out_rows(O("161-01")), fs=22, title="터미널", sid="show_tools")
o.append(t.html())
o.append(t.mark(1, 1, "get_price", TOOL))
o.append(t.mark(2, 2, "상품 이름을 받아 가격을 알려 줘요.", MSG))
o.append(t.mark(3, 3, '{"product": {"title": "Product", "type": "string"}}', SET))
o.append(t.mark(4, t.find("직접 호출해 보기"), "스프링노트은(는) 4500원이에요.", A))
d.save("show_tools", o, "show_tools.py는 두 도구의 name, description, args를 출력해요. 설명은 길어서 첫 줄만 출력했어요. args를 보면 인자 이름과 타입이 JSON으로 나오는데, 타입 힌트에 적은 str이 string으로 바뀌었어요. 마지막 줄은 도구를 invoke로 직접 실행한 결과예요. 이렇게 모델 없이 먼저 실행해 두면, 나중에 답이 이상할 때 도구와 모델 중 어느 쪽이 틀렸는지 구분하기 쉬워요.")

o = d.page("not_callable", "2. @tool", "도구 객체는 invoke에 딕셔너리를 넘겨 실행해요")
# the saved output already has the >>> prompts: Term draws them for kind "py", so take them off here
repl = [("py", l[4:]) if l.startswith(">>> ") else out_rows(l)[0] for l in O("161-07").split("\n")]
t = Term(96, 220, 1728, repl, fs=42, title="파이썬", sid="not_callable")
o.append(t.html())
o.append(t.mark(1, 1, "'StructuredTool'", TOOL))
o.append(t.box(2, 3, "'StructuredTool' object is not callable", ERR))
fx = Code(96, 220 + t.h + 50, 1728, 'get_price.invoke({"product": "스프링노트"})', title="고친 코드", lang="py", fs=42, sid="not_callable")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(fx.mark(3, 0, '{"product": "스프링노트"}', TOOL))
o.append(caption(220 + t.h + 50 + fx.h + 40, "모델이 고른 인자도 딕셔너리라서, 에이전트는 그대로 invoke에 넘겨요.", 4))
d.save("not_callable", o, "@tool을 붙인 get_price는 함수가 아니라 StructuredTool 객체예요. 함수일 때처럼 괄호 안에 상품 이름을 넣으면, 호출할 수 없는 객체라는 TypeError가 나요. 도구는 invoke에 인자 이름과 값을 담은 딕셔너리를 넘겨서 실행해요. 1강에서 본 모델의 도구 호출에도 args가 딕셔너리로 들어 있었죠. 에이전트는 그 값을 그대로 invoke에 넘겨요.")

# =====================================================================================================================
# part 3: 에이전트
# =====================================================================================================================
o = d.page("system_prompt", "3. 에이전트", "system_prompt는 모델을 호출할 때마다 맨 앞에 붙어요")
c = Code(96, 210, 1728, src("agent.py", 7, 13), title="agent.py", lang="py", fs=27, lh=1.9, sid="system_prompt")
o.append(c.html())
o.append(c.mark(1, 2, "tools=[get_price, get_hours]", TOOL))
o.append(c.mark(2, 3, "system_prompt=", MSG))
o.append(c.under(2, 3, "도구로 확인한 내용만 해요체로 답해요.", MSG))
o.append(c.mark(3, 6, "스프링노트랑 볼펜 하나씩이면 얼마예요?", Q))
o.append(caption(210 + c.h + 50, "도구로 확인한 내용만, 해요체로 답하라는 규칙을 정했어요.", 4))
d.save("system_prompt", o, "tools에는 앞에서 만든 도구 객체 두 개를 넘겨요. system_prompt에는 모든 질문에 적용할 규칙을 적어요. 모델을 호출할 때마다 이 글이 system 메시지로 맨 앞에 붙어요. 여기서는 도구로 확인한 내용만 답하고, 해요체를 쓰라고 정했어요. 질문은 상품 두 개의 합계예요. 다만 프롬프트에 적은 규칙은 모델이 지키지 않을 때도 있어요. 6파트에서 승인한 주문의 답을 보면 해요체 규칙을 어겨요.", part=("p3", "에이전트"))

o = d.page("agent_run", "3. 에이전트", "모델이 get_price를 한꺼번에 두 번 골랐어요")
t = Term(96, 200, 1728, [("cmd", "uv run agent.py")] + out_rows(O("161-02")), fs=30, title="터미널", sid="agent_run")
o.append(t.html())
i_ai = t.find("[ai] [{")
o.append(t.mark(1, i_ai, "'product': '스프링노트'", TOOL))
o.append(t.mark(1, t.find("'product': '볼펜'"), "'product': '볼펜'", TOOL))
o.append(t.rows_band(2, t.find("[tool] 스프링노트"), t.find("[tool] 볼펜"), TOOL, 0.22))
o.append(t.mark(3, t.find("9500"), "총 9500원", A))
o.append(caption(200 + t.h + 40, "두 가격은 모델이 더했어요. 고객에게 청구할 금액이라면 도구에서 계산해요.", 4))
d.save("agent_run", o, "첫 번째 ai 메시지에 get_price 호출이 두 개 들어 있어요. 스프링노트와 볼펜의 가격을 한꺼번에 조회한 거예요. 그 아래 tool 메시지 두 줄이 각각의 결과예요. 마지막 ai 메시지에서는 모델이 두 가격을 더해 9,500원이라고 답했어요. 이번에는 맞았지만 모델의 계산은 틀릴 수 있어요. 고객에게 청구할 금액이라면 쇼핑몰 서버의 place_order처럼 도구 안에서 계산하는 편이 안전해요.")

o = d.page("read_log", "3. 에이전트", "메시지 기록으로 실행 순서를 확인해요")
LOG = [("human", "스프링노트랑 볼펜 하나씩이면 얼마예요?", Q, None), ("ai", "get_price(스프링노트), get_price(볼펜)", TOOL, "model"),
       ("tool", "스프링노트은(는) 4500원이에요.", TOOL, "tools"), ("tool", "볼펜은(는) 5000원이에요.", TOOL, "tools"), ("ai", "… 함께 구매하면 총 9500원이에요.", A, "model")]
for k, (typ, txt, col, node) in enumerate(LOG):
    y = 210 + k * 140
    o.append(f'<div{rise(1 + (k > 0) + (k > 1) + (k > 3))} style="position:absolute;left:96px;top:{y}px;width:1300px;height:112px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;'
             f'border:3px solid {col};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 28px">'
             + p(f"width:110px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{col}", e(typ))
             + p(f"font-size:30px;color:{INK};white-space:nowrap", e(txt)) + '</div>')
    if node:
        o.append(p(f"position:absolute;left:1440px;top:{y + 30}px;font-family:{MONO};font-size:32px;font-weight:700;color:{NODE};white-space:nowrap", "← " + node, fade(1 + (k > 0) + (k > 1) + (k > 3))))
o.append(caption(930, "ai 메시지가 두 개이니 모델을 두 번 호출했고, tool 메시지가 두 개이니 도구를 두 번 실행했어요.", 5))
d.save("read_log", o, "앞 장의 기록을 메시지마다 한 줄씩 옮겼어요. 도구 호출과 마지막 답은 짧게 줄였고, 오른쪽 초록 글씨는 그 메시지를 만든 단계예요. 고객의 질문이 들어오면 model 단계가 도구 호출 두 개를 담은 ai 메시지를 만들어요. tools 단계가 두 도구를 실행해 tool 메시지를 두 개 만들고, 다시 model 단계가 답을 써요. 에이전트가 이상한 답을 하면 이 기록을 위에서부터 읽어 보세요. 모델이 도구를 잘못 골랐는지, 도구에서 틀린 값이 나왔는지 구분할 수 있어요.")

# =====================================================================================================================
# part 4: MCP 도구 불러오기
# =====================================================================================================================
o = d.page("mcp_code", "4. MCP 도구 불러오기", "MCPAdapter로 쇼핑몰 서버의 도구를 불러와요")
c = Code(96, 196, 1728, src("mcp_agent.py", 9, 21), title="mcp_agent.py", lang="py", fs=21, sid="mcp_code")
o.append(c.html())
o.append(c.mark(1, 0, 'Path("shop_server.py")', SET))
o.append(c.tag(1, 0, "실행할 서버 파일", SET))
o.append(c.mark(2, 5, "MCPAdapter(SERVER)", TOOL))
o.append(c.mark(2, 6, "await adapter.list_tools()", TOOL))
o.append(c.mark(3, 10, "await agent.ainvoke(", NODE))
o.append(c.tag(3, 10, "비동기로 실행해요", NODE))
o.append(caption(196 + c.h + 30, "도구 호출과 MCP 3강에서 만든 shop_server.py를 따로 실행해서 연결해요.", 4))
d.save("mcp_code", o, "도구 호출과 MCP 3강에서 만든 쇼핑몰 서버를 써요. 주문 번호를 정하는 방법만 바꿨어요. MCPAdapter에 서버 파일의 Path를 넘기면 그 파일을 따로 실행하고 표준 입출력으로 연결해요. list_tools를 실행하면 서버의 도구가 LangChain 도구로 바뀌어 목록으로 나와요. 도구를 실행할 때마다 서버에 다시 연결하기 때문에 async with가 끝난 뒤에도 쓸 수 있어요. MCP 도구는 비동기 함수라서 에이전트도 invoke 대신 ainvoke로 실행하고, 전체를 async 함수에 넣었어요.", part=("p4", "MCP 도구 불러오기"))

o = d.page("mcp_run", "4. MCP 도구 불러오기", "불러온 도구 네 개 중에서 모델이 get_hours를 골랐어요")
t = Term(96, 210, 1728, [("cmd", "uv run mcp_agent.py")] + out_rows(O("161-03")), fs=36, title="터미널", sid="mcp_run")
o.append(t.html())
o.append(t.mark(1, 1, "['get_price', 'get_hours', 'place_order', 'find_order']", TOOL))
o.append(t.mark(2, t.find("'day': '주말'"), "'day': '주말'", TOOL))
o.append(t.mark(3, len(t.rows) - 1, "오전 10시부터 오후 8시까지 운영이에요!", A))
o.append(caption(210 + t.h + 50, "place_order도 불러왔지만, 이 질문에서는 고르지 않았어요.", 4))
d.save("mcp_run", o, "실행하면 베타 기능이라는 경고가 먼저 나와요. 오류가 아니라서 화면에서는 뺐어요. 첫 줄에 쇼핑몰 서버에서 불러온 도구 이름 네 개가 있어요. 수령 창구가 주말에 몇 시에 여는지 물었더니 모델이 get_hours를 고르고 인자로 주말을 넣었어요. 에이전트를 만드는 코드는 1강과 같고, 도구를 가져온 곳만 달라요. 그런데 주문을 저장하는 place_order도 함께 연결됐어요. 지금은 고객이 주문해 달라고 하면 바로 실행돼요. 6파트에서 승인을 받은 뒤에 실행하도록 바꿔요.")

o = d.page("mcp_schema", "4. MCP 도구 불러오기", "서버 코드에서 정한 인자의 조건도 함께 불러와요")
c = Code(96, 200, 1728, src("shop_server.py", 51, 51) + "\n" + src("shop_server.py", 57, 57), title="shop_server.py", lang="py", fs=26, sid="mcp_schema")
o.append(c.html())
o.append(c.mark(1, 0, 'Literal["평일", "주말"]', SET))
o.append(c.mark(2, 1, "Field(ge=1, le=20", SET))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("161-08")), fs=31, lh=1.9, title="파이썬 · 불러온 도구의 args", sid="mcp_schema")
o.append(t.html())
o.append(t.mark(1, 0, '"enum": ["평일", "주말"]', SET))
o.append(t.mark(2, None, '"maximum": 20, "minimum": 1', SET))
o.append(caption(200 + c.h + 40 + t.h + 40, "모델은 이 조건을 보고 인자를 골라요. 조건을 벗어난 값을 보내면 서버가 거절해요.", 3))
d.save("mcp_schema", o, "위는 서버 코드이고, 아래는 불러온 도구의 args예요. get_hours의 Literal은 enum으로 바뀌어서 평일과 주말 중에서만 고를 수 있어요. place_order의 수량은 1 이상 20 이하라는 조건이 minimum과 maximum으로 들어 있어요. 그래서 에이전트 코드에 같은 조건을 다시 적지 않아도 돼요. 도구의 설명도 모델에게 그대로 전달돼요. 도구 호출과 MCP 5강에서 설명에 지시를 숨긴 서버를 봤죠. 출처를 아는 서버만 연결하세요.")

OLD = '''from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "shop": {"transport": "stdio", "command": "python", "args": ["shop_server.py"]}
})
tools = await client.get_tools()'''
NEW = src("mcp_agent.py", 6, 6) + "\n\n" + src("mcp_agent.py", 14, 15).replace("    async", "async").replace("        tools", "    tools").replace("(SERVER)", '(Path("shop_server.py"))')
o = d.page("old_client", "4. MCP 도구 불러오기", "옛 예제의 MultiServerMCPClient는 MCPAdapter로 바꿔요")
c = Code(96, 196, 1728, OLD, title="옛 예제 · langchain-mcp-adapters 패키지", lang="py", fs=25, sid="old_client")
o.append(c.html())
o.append(c.mark(1, 2, "MultiServerMCPClient(", GRAY))
o.append(c.mark(2, 5, "client.get_tools()", GRAY))
c2 = Code(96, 196 + c.h + 28, 1728, NEW, title="이 강의 · langchain[mcp]", lang="py", fs=25, sid="old_client")
o.append(f'<div{rise(1)}>' + c2.html() + '</div>')
o.append(c2.mark(1, 2, "MCPAdapter(", TOOL))
o.append(c2.mark(2, 3, "adapter.list_tools()", TOOL))
t = Term(96, 196 + c.h + 28 + c2.h + 28, 1728, out_rows(O("161-12")), fs=24, title="터미널 · 불러올 때 나오는 경고", sid="old_client")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(3, t.find("is in beta"), "is in beta", ERR))
o.append(caption(196 + c.h + 28 + c2.h + 28 + t.h + 26, "옛 패키지는 관리가 끝났고, 새 기능은 아직 베타라서 설치할 때 버전을 고정해요.", 4))
d.save("old_client", o, "인터넷에서 LangChain과 MCP를 검색하면 위쪽 코드가 많이 나와요. langchain-mcp-adapters라는 옛 패키지인데, 저장소에 더는 관리하지 않는다고 적혀 있어요. 공식 문서도 langchain 안에 있는 langchain.mcp로 옮기라고 안내해요. 바꿀 곳은 두 군데예요. MultiServerMCPClient는 MCPAdapter로, get_tools는 list_tools로 바꿔요. 어느 쪽이든 LangChain 도구 목록이 나오니 그 아래 에이전트 코드는 그대로 써요. 새 기능은 아직 베타라서 이름이 바뀔 수 있어요. 그래서 pyproject.toml에 버전을 고정해 둬요. 관리가 끝났다는 안내는 2026년 12월 22일에 확인했어요.")

# =====================================================================================================================
# part 5: 횟수 제한
# =====================================================================================================================
o = d.page("middleware", "5. 횟수 제한", "미들웨어는 에이전트의 정해진 단계에 끼워 넣는 코드예요")
o.append(nbox(470, 400, 440, 200, "model", NODE, "모델 호출", order=1, fs=48))
o.append(nbox(1250, 400, 440, 200, "tools", NODE, "도구 실행", order=1, fs=48))
o.append(arrow(918, 465, 1242, 465, TOOL, 1))
o.append(arrow(1242, 535, 918, 535, A, 1))
o.append(p(f"position:absolute;left:96px;top:478px;font-family:{MONO};font-size:32px;font-weight:700;line-height:1.4;color:{GRAY}", "__start__", fade(1)))
o.append(arrow(284, 500, 462, 500, GRAY, 1))
for k, (x, y, w, txt, sub) in enumerate(((470, 216, 440, "모델을 호출하기 전", "ModelCallLimitMiddleware"), (800, 684, 780, "모델이 답한 뒤", "ToolCallLimitMiddleware, HumanInTheLoopMiddleware"))):
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:112px;box-sizing:border-box;border-radius:14px;border:3px dashed {SET};'
             f'display:flex;flex-direction:column;justify-content:center;align-items:center;gap:4px">'
             + p(f"font-size:32px;font-weight:700;color:{SET};white-space:nowrap", e(txt)) + p(f"font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap", e(sub)) + '</div>')
o.append(arrow(690, 336, 690, 392, SET, 2))
o.append(arrow(855, 676, 855, 608, SET, 3))
o.append(caption(850, "도구와 프롬프트는 그대로 두고 create_agent의 middleware=[…] 목록에만 추가해요.", 4))
d.save("middleware", o, "미들웨어는 에이전트가 모델을 호출하고 도구를 실행하는 사이에 끼워 넣는 코드예요. 모델을 호출하기 전에는 지금까지 몇 번 호출했는지 세고, 한도에 닿았으면 더 호출하지 않아요. 모델이 답한 뒤에는 어떤 도구를 골랐는지 보고, 도구를 실행하기 전에 막거나 승인을 기다려요. 오늘 쓰는 미들웨어 세 개가 이 두 단계에 들어가요. create_agent의 middleware 목록에 추가하면 되고, 도구나 프롬프트는 고치지 않아요.", part=("p5", "횟수 제한"))

o = d.page("limits_code", "5. 횟수 제한", "도구는 두 번, 모델은 다섯 번까지만 허용해요")
c = Code(96, 200, 1728, src("limits.py", 8, 19), title="limits.py", lang="py", fs=27, lh=1.7, sid="limits_code")
o.append(c.html())
o.append(c.mark(1, 0, "형광펜, 스프링노트, 볼펜 가격을 모두 알려 주세요.", Q))
o.append(c.mark(2, 8, "ToolCallLimitMiddleware(run_limit=2, exit_behavior=behavior)", SET))
o.append(c.mark(3, 9, "ModelCallLimitMiddleware(run_limit=5)", SET))
o.append(c.mark(4, 2, '["end", "continue"]', SET))
o.append(c.tag(4, 2, "한도를 넘었을 때의 동작", SET, size=30))
o.append(why("모델이 도구를 계속 고르면 답이 끝나지 않고 요금도 계속 늘어요", 5))
d.save("limits_code", o, "limits.py는 상품 세 개의 가격을 한꺼번에 물어요. 답하려면 도구를 세 번 실행해야 하는데, ToolCallLimitMiddleware로 두 번까지만 허용했어요. run_limit은 질문 하나를 처리하는 동안, 그러니까 invoke를 한 번 실행하는 동안 세는 횟수예요. 한도를 넘었을 때의 동작은 exit_behavior로 정해요. continue로 정하면 도구가 막힌 뒤에도 모델이 도구를 또 고를 수 있어서, 모델 호출도 다섯 번으로 제한했어요. 같은 질문을 end와 continue로 한 번씩 실행해 볼게요.")

o = d.page("limit_end", "5. 횟수 제한", "end는 한도를 넘으면 함께 고른 호출도 실행하지 않아요")
t = Term(96, 210, 1728, out_rows(block(L4, "== exit_behavior=end")), fs=36, title="터미널 · uv run limits.py 앞부분", sid="limit_end")
o.append(t.html())
o.append(t.box(1, 1, "Tool call limit exceeded.", ERR))
o.append(t.rows_band(2, 2, t.find("[ai]") - 1, GRAY, 0.26))
o.append(t.mark(3, t.find("[ai]"), "Tool call limit reached: run limit exceeded (3/2 calls).", SET))
o.append(caption(210 + t.h + 50, "회색은 함께 고른 나머지 호출 두 개이고, 마지막 줄은 미들웨어가 넣은 안내예요.", 4))
d.save("limit_end", o, "exit_behavior가 end일 때의 결과예요. 모델이 세 상품의 get_price를 한꺼번에 골랐고, 세 번째 호출이 한도를 넘었어요. 그러자 한도 안에 있던 나머지 두 호출도 실행하지 않고 끝냈어요. 마지막 ai 줄은 모델이 쓴 답처럼 보이지만 미들웨어가 넣은 영어 안내예요. 비용은 더 들지 않지만 고객은 가격을 하나도 받지 못했어요. end를 쓴다면 고객에게 보여 줄 한국어 안내를 따로 준비하세요. 질문과 도구 요청은 결과를 비교하기 쉽게 출력에서 뺐어요.")

o = d.page("limit_continue", "5. 횟수 제한", "continue는 한도 안의 호출까지 실행하고 답해요")
t = Term(96, 210, 1728, out_rows(block(L4, "== exit_behavior=continue")), fs=38, title="터미널 · uv run limits.py 뒷부분", sid="limit_continue")
o.append(t.html())
o.append(t.box(1, 1, "Tool call limit exceeded.", ERR))
o.append(t.rows_band(2, 2, 3, TOOL, 0.24))
o.append(t.mark(3, len(t.rows) - 1, "(도구 호출 제한 발생)", A))
o.append(caption(210 + t.h + 50, "가격 두 개는 답했지만, 고객이 알 필요 없는 말도 들어갔어요.", 4))
d.save("limit_continue", o, "같은 질문을 continue로 실행했어요. 세 번째 호출만 막고 나머지 두 개는 실행해서 형광펜과 스프링노트의 가격을 받았어요. 그다음 모델이 한 번 더 호출돼 답을 썼어요. 확인하지 못한 볼펜 가격은 지어내지 않았지만, 도구 호출 제한이 발생했다는 내부 사정까지 답에 적었어요. 비용을 막는 일이 더 중요하면 end를, 확인한 데까지라도 답해야 하면 continue를 골라요. continue를 쓸 때는 답을 내보내기 전에 이런 문구를 걸러야 해요.")

# =====================================================================================================================
# part 6: 사람 승인
# =====================================================================================================================
o = d.page("hitl_code", "6. 사람 승인", "interrupt_on에 적은 도구는 승인받은 뒤에 실행해요")
c = Code(96, 200, 1728, src("approval.py", 19, 39), title="approval.py", lang="py", fs=21, sid="hitl_code")
o.append(c.html())
o.append(c.mark(1, 6, 'HumanInTheLoopMiddleware(interrupt_on={"place_order": True})', SET))
o.append(c.mark(2, 7, "checkpointer=InMemorySaver()", NODE))
o.append(c.mark(3, 11, '{"thread_id": f"order-{n}"}', NODE))
o.append(c.mark(4, 15, 'result["__interrupt__"]', SET))
o.append(c.mark(5, 20, 'Command(resume={"decisions": [decision]})', SET))
d.save("hitl_code", o, "approval.py는 쇼핑몰 서버의 도구 네 개 중에서 place_order만 승인을 받게 해요. interrupt_on에 적지 않은 도구는 묻지 않고 실행해요. 에이전트가 멈추면 결과에 __interrupt__가 들어 있어요. 관리자가 승인이나 거절을 고르면 Command의 resume에 그 결정을 담아 다시 실행해요. 멈춘 상태는 checkpointer에 저장되고, 어느 대화인지는 thread_id로 찾아요. 그래서 멈출 때와 이어 갈 때 같은 config를 넘겨야 해요. 결정은 멈춘 도구와 같은 개수를 같은 순서로 보내요. 모델이 주문 두 개를 골랐는데 결정을 하나만 보내면 ValueError가 나고, 두 주문 모두 실행되지 않아요.", part=("p6", "사람 승인"))

iv = json.loads(O("161-11"))
o = d.page("interrupt_value", "6. 사람 승인", "__interrupt__에는 실행하려던 도구와 인자가 들어 있어요")
t = Term(96, 196, 1728, out_rows(O("161-11"), "json"), fs=fit_fs(out_rows(O("161-11"), "json"), 1728, 18), title='파이썬 · result["__interrupt__"][0].value', sid="interrupt_value")
o.append(t.html())
o.append(t.mark(1, t.find('"name"'), '"place_order"', TOOL))
o.append(t.rows_band(1, t.find('"args"'), t.find('"qty"'), TOOL, 0.22))
o.append(t.rows_band(2, t.find('"allowed_decisions"'), t.find('"allowed_decisions"') + 5, SET, 0.22))
o.append(caption(196 + t.h + 30, "이 값으로 승인 화면을 만들어요. 주문 내용을 보여 주고, 고를 수 있는 결정은 버튼으로 둬요.", 3))
d.save("interrupt_value", o, "스프링노트 두 개를 주문해 달라고 했을 때 받은 __interrupt__의 값이에요. action_requests에는 실행하려던 도구의 이름과 인자, 사람에게 보여 줄 설명이 들어 있어요. review_configs에는 이 도구에 고를 수 있는 결정이 있어요. 실제 서비스라면 상품과 수량을 화면에 보여 주고 승인과 거절 버튼을 두면 돼요. 여기서는 멈춘 상태에서 값만 출력했으니 주문은 아직 저장되지 않았어요.")

o = d.page("decisions", "6. 사람 승인", "관리자는 네 가지 결정 중에서 골라요")
t = Term(96, 210, 900, [("py", 'HumanInTheLoopMiddleware(interrupt_on={"place_order": True,'), ("cmd2", '...     "get_hours": False}).interrupt_on')] + out_rows(O("161-10"), "json"), fs=22, title="파이썬", sid="decisions")
o.append(t.html())
DEC = [("approve", "그대로 실행하기", NODE), ("edit", "인자를 고쳐서 실행하기", SET), ("reject", "실행하지 않고 이유 알리기", ERR), ("respond", "사람이 쓴 글을 결과로 넘기기", MSG)]
for k, (w, txt, col) in enumerate(DEC):
    y = 230 + k * 130
    o.append(p(f"position:absolute;left:1060px;top:{y}px;font-family:{MONO};font-size:32px;font-weight:700;color:{col};white-space:nowrap", e(w), rise(1 + (k > 1))))
    o.append(p(f"position:absolute;left:1260px;top:{y + 4}px;width:564px;font-size:26px;line-height:1.4;color:{INK};word-break:keep-all", e(txt), rise(1 + (k > 1))))
c = Code(96, 760, 1728, src("approval.py", 15, 15), title="approval.py", lang="py", fs=28, sid="decisions")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, 0, '"approve"', NODE))
o.append(c.mark(3, 0, '"reject"', ERR))
d.save("decisions", o, "interrupt_on에 True를 적으면 그 도구에서 결정 네 가지를 고를 수 있어요. False로 적은 get_hours는 목록에서 빠졌어요. approve는 모델이 고른 인자로 실행하고, edit는 인자를 고쳐서 실행해요. 고객은 세 개라고 했는데 모델이 두 개로 골랐다면 edit를 쓰면 돼요. reject는 실행하지 않고 이유를 모델에게 알려요. respond는 사람이 쓴 글을 도구 결과로 넘겨요. 공식 문서에서는 사람에게 질문하는 도구에 respond를 쓰고, 실행을 막을 때는 reject를 쓰라고 안내해요. 아래 코드에서는 첫 번째 주문을 승인하고 두 번째 주문은 거절해요.")

o = d.page("approve_run", "6. 사람 승인", "승인하자 서버가 주문을 저장하고 번호를 보냈어요")
t = Term(96, 210, 1728, [("cmd", "uv run approval.py")] + out_rows(block(L5, "== 주문 1")), fs=34, title="터미널 · 앞부분", sid="approve_run")
o.append(t.html())
o.append(t.mark(1, 2, "place_order {'product': '스프링노트', 'qty': 2}", TOOL))
o.append(t.mark(2, 3, "approve", NODE))
o.append(t.mark(3, 4, '"order_id":"A1"', TOOL))
o.append(t.box(4, t.find("완료되었습니다!"), "완료되었습니다!", ERR, width=4))
d.save("approve_run", o, "스프링노트 두 개를 주문해 달라고 하자 에이전트가 place_order를 실행하기 전에 멈췄어요. 멈춤 줄에 도구 이름과 인자가 있어요. 승인을 넘기자 서버가 주문을 저장하고 번호 A1과 합계 9,000원을 JSON으로 보냈어요. 모델은 이 값을 읽고 고객에게 답했어요. 그런데 system_prompt에서 해요체를 쓰라고 했는데도 완료되었습니다라고 답했어요. 프롬프트에 적은 규칙을 모델이 어긴 거예요. 말투를 자동으로 검사하는 함수는 7강에서 만들어요.")

o = d.page("reject_run", "6. 사람 승인", "거절하면 주문을 저장하지 않고 이유만 모델에게 전달해요")
t = Term(96, 210, 1728, out_rows(block(L5, "== 주문 2")), fs=30, lh=2.0, title="터미널 · 뒷부분", sid="reject_run")
o.append(t.html())
o.append(t.mark(1, 2, "reject", ERR))
o.append(t.mark(2, 3, "지금은 재고가 떨어졌어요.", ERR))
o.append(t.mark(3, len(t.rows) - 1, "다른 상품이나 개수를 확인해 보시겠어요?", A))
o.append(caption(210 + t.h + 50, "모델은 거절한 이유를 읽고 재고가 부족하다고 안내했어요.", 4))
d.save("reject_run", o, "같은 주문을 이번에는 관리자가 거절했어요. 결정에 reject와 함께 재고가 떨어졌다는 이유를 적었어요. place_order는 실행되지 않았고, 도구 결과가 들어갈 자리에 거절했다는 메시지와 이유가 들어갔어요. 모델은 이 이유를 읽고 고객에게 재고가 부족하다고 안내했어요. 재고가 아예 없는데도 개수를 확인해 보라고 한 부분은 조금 어색하죠. 이유를 재입고 날짜까지 구체적으로 적으면 모델이 안내할 내용도 정확해져요.")

o = d.page("orders_json", "6. 사람 승인", "저장된 주문은 승인한 A1 하나예요")
t = Term(96, 220, 1728, [("cmd", "cat orders.json")] + out_rows(O("161-06"), "json"), fs=36, title="터미널", sid="orders_json")
o.append(t.html())
o.append(t.mark(1, t.find('"A1": {'), '"A1"', TOOL))
o.append(t.tag(2, t.find('"A1": {'), "거절한 주문은 없어요", ERR, size=34))
o.append(caption(220 + t.h + 50, "모델이 무엇을 고르든, 승인 전에는 place_order가 실행되지 않아요.", 3))
d.save("orders_json", o, "서버가 주문을 저장하는 orders.json이에요. 승인한 A1만 있고, 거절한 주문은 서버까지 전달되지도 않았어요. 프롬프트의 규칙은 모델이 어길 수 있지만, 미들웨어는 모델이 도구를 골라도 승인 전에는 실행하지 않아요. 이 파일을 지우지 않고 프로그램을 한 번 더 실행하면 똑같은 주문이 A2로 또 저장돼요. 응답이 끊겨 같은 요청을 다시 보내는 경우에도 이런 중복이 생겨요. 이 문제를 막는 멱등 키는 6강에서 환불에 적용해요.")

# =====================================================================================================================
# part 7: 오류와 실제 상황
# =====================================================================================================================
o = d.page("e_checkpointer", "7. 오류와 실제 상황", "체크포인터가 없으면 이어서 실행하지 못해요")
c = Code(96, 210, 1728, src("approval.py", 21, 27).replace("        checkpointer=InMemorySaver(),  # 어디서 멈췄는지 여기에 저장해요.\n", ""), title="checkpointer 줄을 뺀 코드", lang="py", fs=22, sid="e_checkpointer")
o.append(c.html())
t = Term(96, 210 + c.h + 40, 1728, out_rows(O("161-09")), fs=28, title="터미널", sid="e_checkpointer")
o.append(t.html())
o.append(t.box(1, 0, "without checkpointer", ERR))
fx = Code(96, 210 + c.h + 40 + t.h + 40, 1728, "        checkpointer=InMemorySaver(),  # 어디서 멈췄는지 여기에 저장해요.", title="고친 코드", lang="py", fs=24, sid="e_checkpointer")
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
o.append(fx.mark(2, 0, "checkpointer=InMemorySaver()", NODE))
o.append(caption(210 + c.h + 40 + t.h + 40 + fx.h + 40, "thread_id가 다르면 새 대화가 시작돼 주문이 저장되지 않아요. 같은 config를 넘겨요.", 3))
d.save("e_checkpointer", o, "checkpointer 줄을 빼고 Command로 이어 가면 이 RuntimeError가 나요. 어디서 멈췄는지 저장한 곳이 없기 때문이에요. InMemorySaver를 넣으면 해결돼요. 다만 메모리에만 저장하니 서버를 다시 켜면 승인을 기다리던 주문이 모두 사라져요. 회사에서는 PostgreSQL 같은 데이터베이스에 저장하고, 6강에서 PostgresSaver로 직접 해 봐요. 체크포인터가 있어도 thread_id가 다르면 새 대화가 시작돼요. 이때는 에이전트가 오류를 내지 않고, approval.py가 도구 결과를 꺼내다가 IndexError로 멈춰요.", part=("p7", "오류와 실제 상황"))

o = d.page("x_readonly", "7. 오류와 실제 상황", "데이터나 돈이 바뀌는 도구에 승인을 붙여요")
c = Code(96, 200, 1728, "\n".join([src("shop_server.py", 42, 43), src("shop_server.py", 50, 51), src("shop_server.py", 56, 57), src("shop_server.py", 66, 67)]),
         title="shop_server.py · 도구 네 개의 첫 두 줄", lang="py", fs=20, sid="x_readonly")
o.append(c.html())
for k, i in enumerate((0, 2, 6)):
    o.append(c.mark(1, i, "read_only_hint=True", NODE))
o.append(c.mark(2, 4, "@mcp.tool()", ERR))
o.append(c.tag(2, 5, "주문을 저장해요", ERR))
rows_ = [["get_price, get_hours, find_order", "값을 조회해요", "묻지 않고 실행"], ["place_order", "주문을 저장해요", 'interrupt_on={"place_order": True}'],
         ["결제, 환불, 주문 취소 (예시)", "돈과 기록이 바뀌어요", "승인과 횟수 제한을 함께"]]
ty = 200 + c.h + 40
o.append(table(96, ty, 1728, [("도구", 620), ("하는 일", 460), ("막는 방법", 648)], rows_, fs=24, rowh=80, colors={(1, 2): SET, (2, 2): SET}, mono_cols=(0, 2), attrs=STAGGER(3, 80)))
o.append(caption(ty + table_h(rows_, 80) + 30, "read_only_hint는 서버에서 붙인 참고 표시예요. 승인이 필요한지는 도구가 하는 일을 보고 정해요.", 4))
d.save("x_readonly", o, "쇼핑몰 서버의 도구 네 개 중 세 개에는 read_only_hint가 있고, 주문을 저장하는 place_order에는 없어요. 이 표시가 없는 도구부터 승인이 필요한지 확인하면 돼요. 표시는 서버를 만든 사람이 붙이는 참고 정보라서 틀릴 수도 있어요. 그러니 실제로 하는 일을 보고 정하세요. 결제나 환불처럼 돈이 바뀌는 도구에는 승인과 횟수 제한을 함께 걸어요. 표의 마지막 줄은 이 서버에 없는 도구를 예로 든 거예요. 승인할 주문이 많아지면 내용을 읽지 않고 승인 버튼을 누르기 쉬워요. 그래서 회사에서는 금액이 큰 주문만 승인받게 하고, 누가 언제 승인했는지도 기록해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["FileNotFoundError: Script not found: …/shop_server.py", "다른 폴더에서 실행했어요", "langchain-agent 폴더에서 실행"],
           ["TypeError: 'StructuredTool' object is not callable", "도구 객체를 함수처럼 호출했어요", "도구.invoke({\"product\": \"스프링노트\"})"],
           ["RuntimeError: Cannot use Command(resume=...) without checkpointer", "체크포인터가 없어요", "create_agent(…, checkpointer=InMemorySaver())"],
           ["승인했는데 주문이 저장되지 않아요", "이어 갈 때 thread_id가 달라요", "멈출 때와 같은 config 넘기기"],
           ["승인 없이 주문이 저장돼요", "interrupt_on과 도구의 이름이 달라요", "[t.name for t in tools]로 확인"]],
          "오늘 만난 오류와 증상이에요. 위의 세 줄은 터미널에 나온 오류 메시지예요. 아래 두 줄은 에이전트에서 오류가 나지 않아 찾기 더 어려워요. 마지막 줄을 특히 조심하세요. 승인을 걸었다고 생각했는데 이름이 달라서 아무것도 막지 않는 경우예요. 도구 이름을 출력해서 interrupt_on에 적은 이름과 맞는지 확인해 보세요. 서버가 바로 종료될 때 나오는 Connection closed 오류는 README에 있어요.", fs=26, rowh=116, cols=(("메시지·증상", 664), ("원인", 500), ("해결", 564)))
d.recap([("함수를 도구로 바꿀 때", "@tool", "@tool\ndef get_price(product: str) -> str:".replace("\n", " "), TOOL),
         ("모든 답에 규칙을 정할 때", "system_prompt", 'create_agent(model, tools=[…], system_prompt="…")', MSG),
         ("MCP 서버의 도구를 쓸 때", "MCPAdapter", "tools = await adapter.list_tools()", TOOL),
         ("반복 호출을 막을 때", "CallLimit", "ToolCallLimitMiddleware(run_limit=2)", SET),
         ("실행 전에 승인받을 때", "HumanInTheLoop", 'interrupt_on={"place_order": True}', SET),
         ("결정을 넘겨 이어 갈 때", "Command", 'Command(resume={"decisions": [...]})', NODE)],
        "5강에서는 create_agent가 안에서 쓰는 그래프를 직접 만들어요. 분류 결과에 따라 다음에 할 일을 코드로 정해요.",
        "오늘 쓴 기능을 상황별로 모았어요. 직접 만든 함수는 @tool로, 다른 서버의 도구는 MCPAdapter로 연결해요. 반복 호출은 횟수 제한 미들웨어로 막고, 주문처럼 데이터가 바뀌는 도구는 사람이 승인한 뒤에 실행해요. 멈춘 에이전트에는 Command로 결정을 넘겨요. 오늘은 다음에 할 일을 모델이 골랐죠. 다음 강의에서는 그 순서를 우리가 코드로 정해요.")
d.cheatsheet("에이전트에 도구, 제한, 승인 붙이기",
             ("도구와 에이전트", TOOL, [("@tool", "함수를 도구 객체로 바꾸기"), ("도구.invoke({…})", "모델 없이 도구 실행하기"), ("create_agent(…, system_prompt=)", "규칙을 정한 에이전트"),
                                    ("MCPAdapter(Path(…))", "MCP 서버에 연결하기"), ("await agent.ainvoke(…)", "MCP 도구가 있을 때 실행하기"), ("message.type", "human, ai, tool 구분하기")]),
             ("제한과 승인", SET, [("ToolCallLimitMiddleware", "도구 횟수, end나 continue"), ("ModelCallLimitMiddleware", "모델 호출 횟수"), ("HumanInTheLoopMiddleware", "interrupt_on={이름: True}"),
                                      ("checkpointer=", "멈춘 상태를 저장할 곳"), ("__interrupt__", "도구 이름, 인자, 고를 결정"), ("Command(resume=)", "approve, edit, reject, respond")]),
             "왼쪽은 도구를 만들고 에이전트를 실행하는 코드, 오른쪽은 횟수를 제한하고 승인을 받는 코드예요. checkpointer와 thread_id는 5강에서, __interrupt__와 Command는 6강에서 직접 만든 그래프에 다시 써요.", kw=(440, 400))

PARTS = [("Lightbulb", Q, "주문을 맡기기 전에", "gaps", "gaps"), ("Tool", TOOL, "@tool", "tool_deco", "not_callable"), ("Chat", MSG, "에이전트", "system_prompt", "read_log"),
         ("Link", TOOL, "MCP 도구 불러오기", "mcp_code", "old_client"), ("Settings", SET, "횟수 제한", "middleware", "limit_continue"), ("Lock", SET, "사람 승인", "hitl_code", "orders_json"),
         ("Warning", ERR, "오류와 실제 상황", "e_checkpointer", "x_readonly")]
WANT = ["cover", "toc", "gaps", "tool_deco", "show_tools", "not_callable", "system_prompt", "agent_run", "read_log", "mcp_code", "mcp_run", "mcp_schema", "old_client",
        "middleware", "limits_code", "limit_end", "limit_continue", "hitl_code", "interrupt_value", "decisions", "approve_run", "reject_run", "orders_json",
        "e_checkpointer", "x_readonly", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 주문을 맡기기 전에 필요한 세 가지를 확인해요. 2파트와 3파트에서 도구를 만들고 에이전트의 메시지 기록을 읽어요. 4파트에서는 쇼핑몰 MCP 서버의 도구를 불러오고, 5파트에서는 호출 횟수를 제한해요. 6파트가 오늘 수업의 중심이에요. 주문을 실행하기 전에 멈추고 관리자의 승인을 받아요. 7파트에서는 자주 나는 오류와 승인을 붙일 도구를 고르는 기준을 봐요.")
