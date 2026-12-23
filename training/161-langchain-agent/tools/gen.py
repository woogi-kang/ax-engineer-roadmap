"""Generates every slide of "에이전트와 도구" (LangChain과 LangGraph 4강) and slides/deck.json.

Story: the create_agent of 1강 gets what it needs to be used for real. Part 1 names the three gaps (making tools, tools
from another server, limits and approval). Part 2 makes tools with @tool and looks inside the tool object. Part 3 gives
the agent a system_prompt and reads the message log of two tool calls in one turn. Part 4 loads the cafe MCP server's
four tools with MCPAdapter (langchain.mcp, beta), reads the schemas that came along, and shows how to read old examples that
use MultiServerMCPClient. Part 5 is middleware: ToolCallLimitMiddleware with end and continue. Part 6 is HumanInTheLoopMiddleware: where
it stops, what __interrupt__ holds, approve and reject, and orders.json holding only the approved order. Part 7 is the
errors (resuming without a checkpointer) and choosing which tools need approval.

Every terminal line is real: tools/gen_responses.py (161-01..06, README answers) and tools/gen_slides_extra.py (161-07..12:
the StructuredTool type and its not-callable error, the MCP tool schemas, resuming without a checkpointer, the decisions
interrupt_on allows, the __interrupt__ value, the langchain.mcp beta warning) ran Ollama 0.40.25 with
qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-ollama 1.2.0, langgraph 1.3.5 and the cafe server on
mcp 2.4.0. The model answers came through langchain-mcp-adapters 0.3.2; on 2026-12-22 the MCPAdapter code sent the model the
same six requests, character for character. Code cards are the real files in src/.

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
RUNN = " 출력은 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-ollama 1.2.0으로 실제로 받은 결과예요."
RUNM = " 출력은 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, mcp 2.4.0 카페 서버로 실제로 받은 결과예요. 받을 때는 옛 어댑터로 이었고, MCPAdapter로 바꿔도 모델에게 가는 글은 똑같아요."
NORUN = " 모델을 부르지 않는 출력이라 langchain 1.7.0이면 누구나 같게 나와요."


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

# =====================================================================================================================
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
             e("place_order {'menu': '라떼', 'qty': 2}"), fade(3)))
d.cover(["에이전트에", "도구와 고삐를"], ["@tool, MCP 도구, 횟수 제한,", "사람 승인까지 달아요"], art,
        "1강에서 create_agent로 도구 고르기 반복을 한 줄로 줄였어요. 오늘은 그 에이전트를 실제로 쓸 만하게 만들어요. 도구를 직접 만들고, 도구 호출과 MCP 과목의 카페 서버 도구를 불러오고, 횟수를 막고, 주문 앞에서 사람이 승인하게 해요. 오른쪽 그림의 분홍 점선이 오늘 끼워 넣을 미들웨어예요. 아래 줄은 에이전트가 실제로 멈춰서 사람에게 물어본 주문이에요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("gaps", "1. 들어가기", "1강의 에이전트를 실제로 쓰려면 세 가지가 빠졌어요")
o.append(p(f"position:absolute;left:96px;top:210px;font-family:{MONO};font-size:30px;color:{SUB};white-space:nowrap", e("agent = create_agent(model, tools=[get_price, get_hours])"), fade(1)))
o.append(nbox(560, 330, 340, 140, "model", NODE, "모델 부르기", order=1, fs=40))
o.append(nbox(1020, 330, 340, 140, "tools", NODE, "도구 실행", order=1, fs=40))
o.append(arrow(908, 375, 1012, 375, TOOL, 1))
o.append(arrow(1012, 428, 908, 428, A, 1))
GAP = [("도구를 직접 만들기", "@tool, 2~3파트", TOOL, 96), ("다른 서버의 도구 쓰기", "MCP, 4파트", TOOL, 680), ("멈추고 막기", "횟수 제한과 승인, 5~6파트", SET, 1264)]
for k, (h, s, c, x) in enumerate(GAP):
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{x}px;top:600px;width:560px;height:170px;box-sizing:border-box;border-radius:16px;border:4px dashed {c};'
             f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px">'
             + p(f"font-size:34px;font-weight:700;color:{c};white-space:nowrap", e(h)) + p(f"font-size:24px;color:{GRAY}", e(s)) + '</div>')
o.append(caption(830, "1강의 에이전트는 모델을 5,000번 부르고서야 멈출 수도 있었어요. 오늘 이 셋을 채워요.", 4))
d.save("gaps", o, "1강의 에이전트를 다시 봐요. 모델과 도구 두 칸이 도는 그래프였어요. 실제로 쓰려면 세 가지가 빠졌어요. 첫째, 도구는 그냥 함수였는데 이름과 설명을 우리가 확인할 길이 없었어요. 둘째, 도구 호출과 MCP 과목에서 만든 카페 서버의 도구를 쓸 수 없었어요. 셋째, 몇 번까지 돌지, 주문 같은 쓰기 도구를 그냥 실행해도 되는지 정하지 않았어요. 도구 호출과 MCP 5강에서 쓰기 도구는 사람이 확인한다고 말로 정한 규칙이 오늘 코드가 돼요.", part=("p1", "들어가기"))

# =====================================================================================================================
# part 2: @tool
# =====================================================================================================================
o = d.page("tool_deco", "2. @tool", "함수 위에 @tool을 붙이면 도구 객체가 돼요")
c = Code(96, 200, 1728, src("cafe_tools.py", 7, 16), title="cafe_tools.py", lang="py", fs=38, sid="tool_deco")
o.append(c.html())
o.append(c.ring(1, 0, "@tool", TOOL))
o.append(c.tag(1, 0, "1강과 다른 곳은 이 한 줄", TOOL, size=34))
o.append(c.mark(2, 1, "get_price", TOOL))
o.append(c.mark(3, 2, "메뉴 이름을 받아 가격을 알려 줘요.", MSG))
o.append(c.mark(4, 1, "menu: str", SET))
o.append(why("도구 이름과 설명을 코드에서 바로 꺼내 보고, 모델이 받을 모양을 미리 확인해요", 5))
d.save("tool_deco", o, "1강의 cafe_tools.py와 같은 함수에 @tool 한 줄만 붙였어요. 데코레이터는 도구 호출과 MCP 2강에서 본 문법이에요. @tool은 함수를 감싸서 이름, 설명, 입력 모양을 가진 도구 객체로 바꿔요. 이름은 함수 이름, 설명은 docstring, 입력 모양은 타입 힌트에서 와요. 1강에서는 create_agent가 안에서 몰래 하던 일을 이제 우리가 손에 쥐고 볼 수 있어요. 다음 장에서 실제로 꺼내 봐요.", part=("p2", "@tool"))

o = d.page("show_tools", "2. @tool", "도구 객체의 name, description, args를 꺼내 봐요")
c = Code(96, 200, 1728, src("show_tools.py", 5, 11), title="show_tools.py", lang="py", fs=21, sid="show_tools")
o.append(c.html())
t = Term(96, 200 + c.h + 30, 1728, [("cmd", "uv run show_tools.py")] + out_rows(O("161-01")), fs=22, title="터미널", sid="show_tools")
o.append(t.html())
o.append(t.mark(1, 1, "get_price", TOOL))
o.append(t.mark(2, 2, "메뉴 이름을 받아 가격을 알려 줘요.", MSG))
o.append(t.mark(3, 3, '{"menu": {"title": "Menu", "type": "string"}}', SET))
o.append(t.mark(4, t.find("직접 불러 보기"), "라떼은(는) 4500원이에요.", A))
d.save("show_tools", o, "show_tools.py는 두 도구 객체의 칸을 찍어요. name은 함수 이름 그대로 get_price, description은 docstring인데, 화면에는 첫 줄만 찍었어요. args는 입력 칸 이름과 종류를 담은 JSON이에요. 타입 힌트 str이 string이 됐어요. 1강에서 convert_to_openai_tool로 본 모양과 같은 정보예요. 맨 아래 줄은 도구 객체를 invoke로 직접 불러 본 결과예요. 모델 없이도 도구가 맞게 도는지 먼저 확인할 수 있어요." + NORUN)

o = d.page("not_callable", "2. @tool", "도구 객체는 함수처럼 부르지 않고 invoke에 dict를 넘겨요")
# the saved output already has the >>> prompts: Term draws them for kind "py", so take them off here
repl = [("py", l[4:]) if l.startswith(">>> ") else out_rows(l)[0] for l in O("161-07").split("\n")]
t = Term(96, 220, 1728, repl, fs=42, title="파이썬", sid="not_callable")
o.append(t.html())
o.append(t.mark(1, 1, "'StructuredTool'", TOOL))
o.append(t.box(2, 3, "'StructuredTool' object is not callable", ERR))
fx = Code(96, 220 + t.h + 50, 1728, 'get_price.invoke({"menu": "라떼"})', title="고치기", lang="py", fs=42, sid="not_callable")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(fx.mark(3, 0, '{"menu": "라떼"}', TOOL))
o.append(caption(220 + t.h + 50 + fx.h + 40, "모델이 고른 인자가 dict로 오니까, 도구도 dict 하나를 받아요.", 4))
d.save("not_callable", o, "@tool을 붙인 get_price는 이제 함수가 아니라 StructuredTool 객체예요. 그래서 예전처럼 괄호에 글자를 넣어 부르면 TypeError가 나요. 부르지 못하는 객체라는 뜻이에요. 도구는 invoke에 인자 이름과 값을 담은 dict를 넘겨 불러요. 1강 결과에서 모델의 도구 호출이 args 칸에 dict로 왔던 것을 떠올려 봐요. 에이전트는 그 dict를 그대로 invoke에 넘겨요." + NORUN)

# =====================================================================================================================
# part 3: 에이전트
# =====================================================================================================================
o = d.page("system_prompt", "3. 에이전트", "create_agent에 system_prompt로 규칙을 넣어요")
c = Code(96, 210, 1728, src("agent.py", 7, 13), title="agent.py", lang="py", fs=27, lh=1.9, sid="system_prompt")
o.append(c.html())
o.append(c.mark(1, 2, "tools=[get_price, get_hours]", TOOL))
o.append(c.mark(2, 3, "system_prompt=", MSG))
o.append(c.under(2, 3, "도구로 확인한 내용만 해요체로 답해요.", MSG))
o.append(c.mark(3, 6, "라떼랑 레몬 에이드 하나씩이면 얼마예요?", Q))
o.append(caption(210 + c.h + 50, "1강에서 모델이 받은 첫 메시지는 human 하나였어요. 이제 맨 앞에 이 규칙이 system 메시지로 붙어요.", 4))
d.save("system_prompt", o, "create_agent의 tools에는 이번에 만든 도구 객체를 넘겨요. system_prompt에는 에이전트 전체에 걸 규칙을 적어요. 모델을 부를 때마다 이 글이 system 메시지로 맨 앞에 붙어요. 1강에서 콜백으로 찍었을 때 첫 호출이 human 하나뿐이었던 것과 달라지는 부분이에요. 규칙은 도구로 확인한 내용만, 해요체로 답하라는 두 가지예요. 질문은 메뉴 두 개의 합계예요.", part=("p3", "에이전트"))

o = d.page("agent_run", "3. 에이전트", "모델이 get_price를 한 번에 두 번 골랐어요")
t = Term(96, 200, 1728, [("cmd", "uv run agent.py")] + out_rows(O("161-02")), fs=32, title="터미널", sid="agent_run")
o.append(t.html())
i_ai = t.find("[ai] [{")
o.append(t.mark(1, i_ai, "'menu': '라떼'", TOOL))
o.append(t.mark(1, t.find("'menu': '레몬 에이드'"), "'menu': '레몬 에이드'", TOOL))
o.append(t.rows_band(2, t.find("[tool] 라떼"), t.find("[tool] 레몬"), TOOL, 0.22))
o.append(t.mark(3, t.find("9500"), "4500 + 5000 = 9500원", A))
o.append(caption(200 + t.h + 40, "도구 결과 두 개를 받은 뒤 마지막 답에서 모델이 더했어요. 더하기는 도구가 아니라 모델이 했어요.", 4))
d.save("agent_run", o, "실행하면 1강처럼 메시지 기록이 찍혀요. 첫 ai 메시지에 get_price 호출이 두 개 들어 있어요. 라떼와 레몬 에이드를 한 번에 고른 거예요. 그 아래 tool 메시지 두 줄이 두 도구의 결과예요. 마지막 ai 메시지에서 모델이 4500과 5000을 더해 9500원이라고 답했어요. 이번에는 맞았지만 더하기는 모델이 한 일이라, LLM API와 프롬프팅 1강에서 본 것처럼 틀릴 수도 있어요. 정확해야 하는 합계라면 계산하는 도구를 하나 더 주는 편이 안전해요." + RUNN)

o = d.page("read_log", "3. 에이전트", "메시지 기록을 위에서 아래로 읽으면 그래프가 돈 순서예요")
LOG = [("human", "라떼랑 레몬 에이드 하나씩이면 얼마예요?", Q, None), ("ai", "get_price(라떼), get_price(레몬 에이드)", TOOL, "model"),
       ("tool", "라떼은(는) 4500원이에요.", TOOL, "tools"), ("tool", "레몬 에이드은(는) 5000원이에요.", TOOL, "tools"), ("ai", "… 총 금액은 4500 + 5000 = 9500원이에요.", A, "model")]
for k, (typ, txt, col, node) in enumerate(LOG):
    y = 210 + k * 140
    o.append(f'<div{rise(1 + (k > 0) + (k > 1) + (k > 3))} style="position:absolute;left:96px;top:{y}px;width:1300px;height:112px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;'
             f'border:3px solid {col};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 28px">'
             + p(f"width:110px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;color:{col}", e(typ))
             + p(f"font-size:30px;color:{INK};white-space:nowrap", e(txt)) + '</div>')
    if node:
        o.append(p(f"position:absolute;left:1440px;top:{y + 30}px;font-family:{MONO};font-size:32px;font-weight:700;color:{NODE};white-space:nowrap", "← " + node, fade(1 + (k > 0) + (k > 1) + (k > 3))))
o.append(caption(930, "model 칸이 두 번, tools 칸이 한 번 돌았어요. tools 칸 한 번에 도구 두 개가 실행됐어요.", 5))
d.save("read_log", o, "앞 장의 기록을 칸으로 다시 그렸어요. 오른쪽 초록 글씨는 그 메시지를 만든 그래프 칸이에요. 사람의 질문으로 시작해서, model 칸이 도구 호출 두 개를 담은 ai 메시지를 만들어요. tools 칸이 두 도구를 실행해 tool 메시지 두 개를 만들고, 다시 model 칸이 최종 답을 써요. 1강에서 본 model과 tools 두 칸의 그래프가 이 순서로 돈 거예요. 에이전트가 이상한 답을 하면 이 기록을 위에서부터 읽어서 어느 칸에서 틀렸는지 찾아요. 두 번째 줄은 도구 호출을 짧게 줄여 적었어요.")

# =====================================================================================================================
# part 4: MCP 도구 불러오기
# =====================================================================================================================
o = d.page("mcp_code", "4. MCP 도구 불러오기", "MCPAdapter가 서버의 도구를 LangChain 도구로 바꿔요")
c = Code(96, 196, 1728, src("mcp_agent.py", 8, 21), title="mcp_agent.py", lang="py", fs=21, sid="mcp_code")
o.append(c.html())
o.append(c.mark(1, 1, 'Path("cafe_server.py")', SET))
o.append(c.tag(1, 1, "띄울 서버 파일", SET))
o.append(c.mark(2, 6, "MCPAdapter(SERVER)", TOOL))
o.append(c.mark(2, 7, "await adapter.list_tools()", TOOL))
o.append(c.mark(3, 11, "await agent.ainvoke(", NODE))
o.append(c.tag(3, 11, "MCP 도구는 await로 불러요", NODE))
o.append(caption(196 + c.h + 30, "이 코드는 서버를 만들지 않아요. 도구 호출과 MCP 3강의 cafe_server.py를 따로 띄워서 붙어요.", 4))
d.save("mcp_code", o, "도구 호출과 MCP 3강에서 만든 카페 서버를 써요. 주문 번호 짓는 법만 그 과목 5강처럼 바꿨어요. MCPAdapter에 서버 파일의 Path를 주면, 이 프로젝트의 파이썬으로 서버를 띄우고 표준 입출력으로 이야기해요. list_tools는 서버에 도구 목록을 물어서 LangChain 도구 객체 리스트로 바꿔 줘요. async with가 끝난 뒤에도 이 도구들은 쓸 수 있어요. 도구 호출과 MCP 4강에서 Client로 list_tools를 부르고 모양을 바꾸던 일을 한 줄로 해요. MCP 도구는 await로 부르는 함수라서 에이전트도 invoke 대신 ainvoke로 불러요. 그래서 전체를 async 함수에 넣고 asyncio.run으로 돌려요.", part=("p4", "MCP 도구 불러오기"))

o = d.page("mcp_run", "4. MCP 도구 불러오기", "서버의 도구 네 개가 그대로 에이전트의 도구가 됐어요")
t = Term(96, 210, 1728, [("cmd", "uv run mcp_agent.py")] + out_rows(O("161-03")), fs=36, title="터미널", sid="mcp_run")
o.append(t.html())
o.append(t.mark(1, 1, "['get_price', 'get_hours', 'place_order', 'find_order']", TOOL))
o.append(t.mark(2, t.find("'day': '주말'"), "'day': '주말'", TOOL))
o.append(t.mark(3, len(t.rows) - 1, "주말에는 오전 10시부터 오후 8시까지 열어요!", A))
o.append(t.box(4, len(t.rows) - 1, "!", ERR, pad=-1, width=3))
o.append(caption(210 + t.h + 50, "도구를 쓰는 쪽 코드는 1강과 같아요. 도구가 어디서 왔는지만 달라졌어요.", 4))
d.save("mcp_run", o, "실행하면 베타라는 경고 두 줄이 먼저 나오는데 오류는 아니에요. 화면에서는 뺐어요. 그다음 불러온 도구 이름 네 개가 찍혀요. 카페 서버의 get_price, get_hours, place_order, find_order예요. 주말 영업시간을 물었더니 모델이 get_hours를 골랐고, 인자로 주말을 넣었어요. 서버가 돌려준 결과로 답했어요. 다만 끝에 느낌표가 붙었어요. 해요체로 답하라는 규칙은 지켰지만, 말투 규칙을 더 세게 걸려면 LLM 운영 과목의 검사가 필요해요. 이 질문에서는 쓰기 도구인 place_order를 고르지 않았어요." + RUNM)

o = d.page("mcp_schema", "4. MCP 도구 불러오기", "서버의 Literal과 Field도 도구 스키마에 따라와요")
c = Code(96, 200, 1728, src("cafe_server.py", 51, 51) + "\n" + src("cafe_server.py", 57, 57), title="cafe_server.py · 도구 호출과 MCP 3강", lang="py", fs=28, sid="mcp_schema")
o.append(c.html())
o.append(c.mark(1, 0, 'Literal["평일", "주말"]', SET))
o.append(c.mark(2, 1, "Field(ge=1, le=20", SET))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("161-08")), fs=31, lh=1.9, title="파이썬 · 불러온 도구의 args", sid="mcp_schema")
o.append(t.html())
o.append(t.mark(1, 0, '"enum": ["평일", "주말"]', SET))
o.append(t.mark(2, None, '"maximum": 20, "minimum": 1', SET))
o.append(caption(200 + c.h + 40 + t.h + 40, "모델은 이 스키마를 보고 인자를 골라요. 서버에서 정한 제약이 모델 앞까지 와요.", 3))
d.save("mcp_schema", o, "불러온 도구의 args를 찍어 서버 코드와 나란히 놓았어요. get_hours의 Literal은 enum이 되어 평일과 주말 두 값만 고를 수 있어요. place_order의 qty는 Field의 ge, le가 minimum 1, maximum 20이 됐어요. 서버에서 정한 제약이 어댑터를 거쳐도 그대로 모델에게 가요. 모델은 이 목록을 보고 두 값 중 하나를 골라요. 도구 설명도 같이 오니, 도구 호출과 MCP 5강처럼 믿는 서버만 붙여요." + NORUN)

OLD = '''from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "cafe": {"transport": "stdio", "command": "python", "args": ["cafe_server.py"]}
})
tools = await client.get_tools()'''
NEW = src("mcp_agent.py", 6, 6) + "\n\n" + src("mcp_agent.py", 14, 15).replace("    async", "async").replace("        tools", "    tools").replace("(SERVER)", '(Path("cafe_server.py"))')
o = d.page("old_client", "4. MCP 도구 불러오기", "옛 예제의 MultiServerMCPClient는 MCPAdapter로 바꿔 읽어요")
c = Code(96, 196, 1728, OLD, title="옛 예제 · langchain-mcp-adapters", lang="py", fs=25, sid="old_client")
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
o.append(caption(196 + c.h + 28 + c2.h + 28 + t.h + 26, "옛 패키지는 더 관리하지 않아요. 새 이름은 아직 베타라서 설치할 때 버전을 적어요.", 4))
d.save("old_client", o, "인터넷에서 LangChain과 MCP를 찾으면 위쪽 코드가 많이 나와요. langchain-mcp-adapters라는 옛 패키지예요. 이 저장소의 첫머리에는 더는 관리하지 않는다고 적혀 있고, 공식 문서는 langchain 안의 langchain.mcp로 옮기라고 안내해요. 바꿔 읽을 곳은 두 군데예요. MultiServerMCPClient를 만들던 줄은 async with MCPAdapter로, get_tools는 list_tools로 바꿔요. 돌려받는 것은 똑같이 LangChain 도구 목록이라 그 아래 에이전트 코드는 그대로예요. 새 이름을 불러오면 베타라는 경고가 나와요. 오류는 아니지만 이름이 바뀔 수 있다는 뜻이니, pyproject.toml에 버전을 적어 둬요. 관리 중단과 베타 안내는 2026년 12월 22일에 확인했어요.")

# =====================================================================================================================
# part 5: 횟수 제한
# =====================================================================================================================
o = d.page("middleware", "5. 횟수 제한", "미들웨어는 에이전트 반복의 길목에 끼워 넣는 부품이에요")
o.append(nbox(470, 400, 440, 200, "model", NODE, "모델 부르기", order=1, fs=48))
o.append(nbox(1250, 400, 440, 200, "tools", NODE, "도구 실행", order=1, fs=48))
o.append(arrow(918, 465, 1242, 465, TOOL, 1))
o.append(arrow(1242, 535, 918, 535, A, 1))
o.append(p(f"position:absolute;left:96px;top:478px;font-family:{MONO};font-size:32px;font-weight:700;line-height:1.4;color:{GRAY}", "__start__", fade(1)))
o.append(arrow(284, 500, 462, 500, GRAY, 1))
for k, (x, y, w, txt, sub) in enumerate(((470, 216, 440, "모델을 부르기 전", "ModelCallLimitMiddleware"), (800, 684, 780, "모델이 답한 뒤", "ToolCallLimitMiddleware, HumanInTheLoopMiddleware"))):
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:112px;box-sizing:border-box;border-radius:14px;border:3px dashed {SET};'
             f'display:flex;flex-direction:column;justify-content:center;align-items:center;gap:4px">'
             + p(f"font-size:32px;font-weight:700;color:{SET};white-space:nowrap", e(txt)) + p(f"font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap", e(sub)) + '</div>')
o.append(arrow(690, 336, 690, 392, SET, 2))
o.append(arrow(855, 676, 855, 608, SET, 3))
o.append(caption(850, "에이전트 코드는 그대로 두고 middleware=[…] 목록에 넣기만 해요. 길목에서 검사하고, 막고, 멈춰요.", 4))
d.save("middleware", o, "미들웨어는 에이전트 반복의 길목에 끼워 넣는 부품이에요. 모델을 부르기 전에 끼면 몇 번째 호출인지 세어 막을 수 있어요. 모델이 답한 뒤에 끼면 모델이 고른 도구 호출을 보고, 실행하기 전에 막거나 멈출 수 있어요. 오늘 쓰는 세 미들웨어가 이 두 자리에 들어가요. create_agent의 middleware 목록에 넣기만 하면 되고, 에이전트 코드는 고치지 않아요. 1강에서 루프 안에 숨어 있던 멈추는 조건을 이렇게 우리 코드에 다시 적어요. 그림의 자리는 이 강의에서 쓰는 세 미들웨어만 나눠 그린 거예요.", part=("p5", "횟수 제한"))

o = d.page("limits_code", "5. 횟수 제한", "도구는 두 번, 모델은 다섯 번까지로 막아요")
c = Code(96, 200, 1728, src("limits.py", 8, 19), title="limits.py", lang="py", fs=28, lh=1.7, sid="limits_code")
o.append(c.html())
o.append(c.mark(1, 0, "아메리카노, 라떼, 레몬 에이드 가격을 모두 알려 주세요.", Q))
o.append(c.mark(2, 8, "ToolCallLimitMiddleware(run_limit=2, exit_behavior=behavior)", SET))
o.append(c.mark(3, 9, "ModelCallLimitMiddleware(run_limit=5)", SET))
o.append(c.mark(4, 2, '["end", "continue"]', SET))
o.append(c.tag(4, 2, "넘으면 어떻게 할지", SET, size=30))
o.append(why("모델이 같은 도구를 끝없이 부르면 시간과 비용이 끝없이 들어요", 5))
d.save("limits_code", o, "limits.py는 메뉴 세 개의 가격을 한꺼번에 물어요. 도구가 세 번 불려야 답할 수 있는 질문이에요. 그런데 ToolCallLimitMiddleware로 한 번 실행에 도구 호출을 두 번까지로 막았어요. run_limit이 한 번 invoke 안에서 세는 횟수예요. ModelCallLimitMiddleware는 모델 호출을 다섯 번까지로 막아요. 넘었을 때 어떻게 할지를 exit_behavior로 정하는데, end와 continue 두 가지로 같은 질문을 돌려 봐요.")

o = d.page("limit_end", "5. 횟수 제한", "end는 한도를 넘는 순간 나머지 호출까지 멈춰요")
t = Term(96, 210, 1728, out_rows(block(L4, "== exit_behavior=end")), fs=36, title="터미널 · uv run limits.py 앞부분", sid="limit_end")
o.append(t.html())
o.append(t.box(1, 1, "Tool call limit exceeded.", ERR))
o.append(t.rows_band(2, 2, t.find("[ai]") - 1, GRAY, 0.26))
o.append(t.mark(3, t.find("[ai]"), "Tool call limit reached: run limit exceeded (3/2 calls).", SET))
o.append(caption(210 + t.h + 50, "회색 두 줄은 같이 고른 나머지 호출이에요. 마지막 줄은 모델이 아니라 미들웨어가 쓴 안내예요.", 4))
d.save("limit_end", o, "exit_behavior를 end로 두면 이렇게 돼요. 모델이 세 메뉴의 get_price를 한꺼번에 골랐어요. 세 번째가 한도 2를 넘자 그 호출에 한도 초과 메시지가 갔고, 같이 고른 나머지 두 호출도 실행하지 않았어요. 그리고 그 자리에서 실행을 끝냈어요. 마지막 ai 줄은 모델이 쓴 답이 아니라 미들웨어가 넣은 안내예요. 손님에게는 아무 가격도 알려 주지 못했지만, 비용은 확실히 막았어요. 화면은 질문과 도구 요청 줄을 건너뛰고 찍었어요." + RUNN)

o = d.page("limit_continue", "5. 횟수 제한", "continue는 한도 안의 호출은 실행하고 넘은 것만 막아요")
t = Term(96, 210, 1728, out_rows(block(L4, "== exit_behavior=continue")), fs=38, title="터미널 · uv run limits.py 뒷부분", sid="limit_continue")
o.append(t.html())
o.append(t.box(1, 1, "Tool call limit exceeded.", ERR))
o.append(t.rows_band(2, 2, 3, TOOL, 0.24))
o.append(t.mark(3, len(t.rows) - 1, "레몬 에이드: 가격을 확인할 수 없습니다.", A))
o.append(caption(210 + t.h + 50, "같은 질문에 end는 안내 한 줄, continue는 가격 두 개와 모른다는 말이에요. 서비스에 맞게 골라요.", 4))
d.save("limit_continue", o, "continue로 바꿔 같은 질문을 보냈어요. 이번에도 세 번째 호출이 한도를 넘었지만, 한도 안의 두 호출은 실행돼서 아메리카노와 라떼 가격을 받았어요. 넘은 호출에만 한도 초과 메시지가 가고, 모델이 한 번 더 불려서 받은 두 가격으로 답했어요. 레몬 에이드는 확인할 수 없다고 했어요. 모르는 것을 지어내지 않은 건 좋지만, 끝 문장이 습니다체예요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 받은 두 가격을 빼고 레몬 에이드를 확인할 수 없다고만 답했어요. 비용을 막는 게 먼저면 end, 할 수 있는 만큼 답하는 게 먼저면 continue예요." + RUNN)

# =====================================================================================================================
# part 6: 사람 승인
# =====================================================================================================================
o = d.page("hitl_code", "6. 사람 승인", "interrupt_on에 적은 도구 앞에서 에이전트가 멈춰요")
c = Code(96, 200, 1728, src("approval.py", 19, 39), title="approval.py", lang="py", fs=21, sid="hitl_code")
o.append(c.html())
o.append(c.mark(1, 6, 'HumanInTheLoopMiddleware(interrupt_on={"place_order": True})', SET))
o.append(c.mark(2, 7, "checkpointer=InMemorySaver()", NODE))
o.append(c.mark(3, 11, '{"thread_id": f"order-{n}"}', NODE))
o.append(c.mark(4, 15, 'result["__interrupt__"]', SET))
o.append(c.mark(5, 20, 'Command(resume={"decisions": [decision]})', SET))
d.save("hitl_code", o, "approval.py는 카페 서버의 도구 네 개를 받되, place_order만 사람 승인을 거치게 해요. interrupt_on에 적지 않은 도구는 묻지 않고 실행해요. 멈춘 자리를 기억해 두려면 체크포인터가 필요해서 InMemorySaver를 줬어요. thread_id는 어느 대화를 이어 가는지 가리키는 이름이라, 멈출 때와 이어 갈 때 같은 config를 넘겨요. 멈추면 결과에 __interrupt__가 담겨 오고, 사람의 결정을 Command의 resume에 담아 다시 ainvoke해요. 결정은 멈춘 도구 수만큼 같은 순서로 넣어요. 모델이 주문 둘을 한꺼번에 골랐는데 하나만 보내면 ValueError로 멈춰요. 체크포인터와 Command는 6강에서 직접 써 봐요.", part=("p6", "사람 승인"))

iv = json.loads(O("161-11"))
o = d.page("interrupt_value", "6. 사람 승인", "__interrupt__에는 무엇을 실행하려는지와 고를 수 있는 결정이 와요")
t = Term(96, 196, 1728, out_rows(O("161-11"), "json"), fs=fit_fs(out_rows(O("161-11"), "json"), 1728, 18), title='파이썬 · result["__interrupt__"][0].value', sid="interrupt_value")
o.append(t.html())
o.append(t.mark(1, t.find('"name"'), '"place_order"', TOOL))
o.append(t.rows_band(1, t.find('"args"'), t.find('"qty"'), TOOL, 0.22))
o.append(t.rows_band(2, t.find('"allowed_decisions"'), t.find('"allowed_decisions"') + 5, SET, 0.22))
o.append(caption(196 + t.h + 30, "승인 화면은 이 값으로 만들어요. 무엇을, 어떤 인자로 하려는지 보여 주고 버튼을 고르게 해요.", 3))
d.save("interrupt_value", o, "주문을 부탁하면 에이전트가 place_order를 실행하기 직전에 멈춰요. 그때 돌아온 __interrupt__ 값을 그대로 찍었어요. action_requests에는 실행하려던 도구 이름과 인자, 그리고 사람에게 보여 줄 설명이 있어요. 라떼 두 잔이에요. review_configs에는 이 도구에 고를 수 있는 결정 목록이 있어요. 실제 서비스의 승인 화면은 이 값으로 그려요. 이 출력은 멈춘 상태에서 이어 가지 않고 찍어서, 주문은 저장되지 않았어요." + RUNM)

o = d.page("decisions", "6. 사람 승인", "결정은 승인, 고쳐서 승인, 거절, 대신 답하기 네 가지예요")
t = Term(96, 210, 900, [("py", 'HumanInTheLoopMiddleware(interrupt_on={"place_order": True,'), ("cmd2", '...     "get_hours": False}).interrupt_on')] + out_rows(O("161-10"), "json"), fs=22, title="파이썬", sid="decisions")
o.append(t.html())
DEC = [("approve", "그대로 실행", NODE), ("edit", "인자를 고쳐서 실행", SET), ("reject", "실행하지 않고 이유를 모델에", ERR), ("respond", "도구 대신 사람이 결과를 줘요", MSG)]
for k, (w, txt, col) in enumerate(DEC):
    y = 230 + k * 130
    o.append(p(f"position:absolute;left:1060px;top:{y}px;font-family:{MONO};font-size:32px;font-weight:700;color:{col};white-space:nowrap", e(w), rise(1 + (k > 1))))
    o.append(p(f"position:absolute;left:1260px;top:{y + 4}px;width:564px;font-size:26px;line-height:1.4;color:{INK};word-break:keep-all", e(txt), rise(1 + (k > 1))))
c = Code(96, 760, 1728, src("approval.py", 15, 15), title="approval.py", lang="py", fs=28, sid="decisions")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, 0, '"approve"', NODE))
o.append(c.mark(3, 0, '"reject"', ERR))
d.save("decisions", o, "interrupt_on에 True를 주면 미들웨어가 그 도구에 고를 수 있는 결정 네 가지를 붙여요. False를 준 get_hours는 목록에서 빠졌어요. approve는 그대로 실행, edit는 인자를 고쳐서 실행해요. 손님은 세 잔이라고 했는데 모델이 두 잔을 골랐다면 고쳐서 승인하는 식이에요. reject는 실행하지 않고 이유를 모델에게 돌려줘요. respond는 도구 대신 사람이 결과 글을 주는 것이에요. 오늘 예제는 아래 줄처럼 첫 주문은 승인, 둘째는 거절로 미리 적어 뒀어요." + NORUN)

o = d.page("approve_run", "6. 사람 승인", "승인한 주문은 서버가 실행하고 주문 번호를 돌려줘요")
t = Term(96, 210, 1728, [("cmd", "uv run approval.py")] + out_rows(block(L5, "== 주문 1")), fs=34, title="터미널 · 앞부분", sid="approve_run")
o.append(t.html())
o.append(t.mark(1, 2, "place_order {'menu': '라떼', 'qty': 2}", TOOL))
o.append(t.mark(2, 3, "approve", NODE))
o.append(t.mark(3, 4, '"order_id":"A1"', TOOL))
o.append(t.box(4, t.find("완료되었습니다!"), "완료되었습니다!", ERR, width=4))
d.save("approve_run", o, "첫 주문에서 라떼 두 잔을 부탁하자 에이전트가 place_order 앞에서 멈췄어요. 멈춤 줄이 그때 받은 도구 이름과 인자예요. 사장님 결정을 approve로 넘기자 서버가 주문을 실행하고 A1이라는 주문 번호와 합계 9000원을 JSON으로 돌려줬어요. 모델은 그 JSON을 읽고 손님에게 답했어요. 그런데 완료되었습니다로 해요체를 벗어나고 이모지까지 붙었어요. JSON을 읽고 답을 만들면서 말투가 흔들린 거예요. LLM 운영 과목에서 이런 답을 자동으로 잡는 검사를 만들어요." + RUNM)

o = d.page("reject_run", "6. 사람 승인", "거절하면 도구는 돌지 않고 이유가 모델에게 가요")
t = Term(96, 210, 1728, out_rows(block(L5, "== 주문 2")), fs=30, lh=2.0, title="터미널 · 뒷부분", sid="reject_run")
o.append(t.html())
o.append(t.mark(1, 2, "reject", ERR))
o.append(t.mark(2, 3, "지금은 재료가 떨어졌어요.", ERR))
o.append(t.mark(3, len(t.rows) - 1, "아메리카노나 레몬 에이드", A))
o.append(caption(210 + t.h + 50, "모델은 거절 이유를 도구 결과처럼 받아서, 손님에게 다른 메뉴를 권했어요.", 4))
d.save("reject_run", o, "둘째 주문은 같은 부탁인데 사장님이 거절했어요. 결정에 reject와 이유를 담아 넘겼어요. place_order는 실행되지 않았고, 그 자리에 사용자가 거절했다는 tool 메시지와 우리가 적은 이유가 들어갔어요. 모델은 이 메시지를 도구 결과처럼 읽고 손님에게 재료가 부족하다고 알리고 다른 메뉴를 권했어요. 거절 이유를 구체적으로 적을수록 모델이 손님에게 할 말도 구체적이에요." + RUNM)

o = d.page("orders_json", "6. 사람 승인", "orders.json에는 승인한 주문 A1만 저장됐어요")
t = Term(96, 220, 1728, [("cmd", "cat orders.json")] + out_rows(O("161-06"), "json"), fs=36, title="터미널", sid="orders_json")
o.append(t.html())
o.append(t.mark(1, t.find('"A1": {'), '"A1"', TOOL))
o.append(t.tag(2, t.find('"A1": {'), "A2는 없어요", ERR, size=34))
o.append(caption(220 + t.h + 50, "말로 정한 규칙은 모델이 어길 수 있어요. 미들웨어는 승인 없이는 도구를 실행하지 않아요.", 3))
d.save("orders_json", o, "서버가 쓰는 orders.json을 열었어요. 승인한 A1 주문 하나만 있어요. 전에 돌린 주문이 남아 있으면 번호가 그다음부터 붙으니, 돌리기 전에 이 파일을 지우고 시작해요. 거절한 둘째 주문은 서버까지 가지 않았어요. 도구 호출과 MCP 5강에서는 쓰기 도구는 사람이 확인한다고 규칙으로만 정했어요. 프롬프트에 적은 규칙은 모델이 지킬 수도 어길 수도 있어요. 미들웨어는 모델이 뭐라고 하든 승인 없이는 place_order를 실행하지 않아요. 부탁이 아니라 강제예요." + RUNM)

# =====================================================================================================================
# part 7: 오류와 실제 상황
# =====================================================================================================================
o = d.page("e_checkpointer", "7. 오류와 실제 상황", "체크포인터 없이 이어 가면 RuntimeError가 나요")
c = Code(96, 210, 1728, src("approval.py", 21, 27).replace("        checkpointer=InMemorySaver(),  # 멈춘 자리를 기억해 두는 곳이에요.\n", ""), title="checkpointer 줄을 뺀 코드", lang="py", fs=22, sid="e_checkpointer")
o.append(c.html())
t = Term(96, 210 + c.h + 40, 1728, out_rows(O("161-09")), fs=28, title="터미널", sid="e_checkpointer")
o.append(t.html())
o.append(t.box(1, 0, "without checkpointer", ERR))
fx = Code(96, 210 + c.h + 40 + t.h + 40, 1728, "        checkpointer=InMemorySaver(),  # 멈춘 자리를 기억해 두는 곳이에요.", title="고치기", lang="py", fs=24, sid="e_checkpointer")
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
o.append(fx.mark(2, 0, "checkpointer=InMemorySaver()", NODE))
o.append(caption(210 + c.h + 40 + t.h + 40 + fx.h + 40, "thread_id가 멈출 때와 다르면 주문은 안 되고 엉뚱한 답이 와요. 같은 config를 넘겨요.", 3))
d.save("e_checkpointer", o, "체크포인터 줄을 빼고 Command로 이어 가려고 하면 이 RuntimeError가 나요. 멈춘 자리를 적어 둔 곳이 없으니 이어 갈 수가 없다는 뜻이에요. InMemorySaver를 다시 넣으면 돼요. 이름처럼 메모리에만 적어 두니까 프로그램을 끄면 사라져요. 오래 기다리는 승인은 6강에서 PostgresSaver로 데이터베이스에 적어요. thread_id가 다르면 이어 갈 대화가 없는 새 대화가 돼요. 모델은 손님 질문도 없이 답을 쓰고 주문은 실행되지 않아요. 에이전트는 오류를 안 내고, approval.py는 도구 결과를 꺼내다가 IndexError로 멈춰요. 이 오류는 모델을 부르기 전에 나서, 모델 호출 없이 받은 메시지예요." + NORUN, part=("p7", "오류와 실제 상황"))

o = d.page("x_readonly", "7. 오류와 실제 상황", "read_only_hint가 없는 도구가 승인을 걸 후보예요")
c = Code(96, 200, 1728, "\n".join([src("cafe_server.py", 42, 43), src("cafe_server.py", 50, 51), src("cafe_server.py", 56, 57), src("cafe_server.py", 66, 67)]),
         title="cafe_server.py · 도구 네 개의 첫 두 줄", lang="py", fs=20, sid="x_readonly")
o.append(c.html())
for k, i in enumerate((0, 2, 6)):
    o.append(c.mark(1, i, "read_only_hint=True", NODE))
o.append(c.mark(2, 4, "@mcp.tool()", ERR))
o.append(c.tag(2, 5, "쓰기 도구", ERR))
rows_ = [["get_price, get_hours, find_order", "읽기만 해요", "묻지 않고 실행"], ["place_order", "orders.json에 써요", 'interrupt_on={"place_order": True}'],
         ["결제, 환불, 주문 취소 (가상)", "돈과 기록이 바뀌어요", "승인에 더해 횟수 제한도"]]
ty = 200 + c.h + 40
o.append(table(96, ty, 1728, [("도구", 620), ("하는 일", 460), ("이 강의의 방법", 648)], rows_, fs=24, rowh=80, colors={(1, 2): SET, (2, 2): SET}, mono_cols=(0, 2), attrs=STAGGER(3, 80)))
o.append(caption(ty + table_h(rows_, 80) + 30, "서버가 붙인 표시는 힌트일 뿐이에요. 무엇을 멈출지는 클라이언트인 우리가 정해요.", 4))
d.save("x_readonly", o, "카페 서버의 도구 네 개를 다시 보면, 세 개에는 read_only_hint가 붙었고 place_order에는 없어요. 도구 호출과 MCP 3강에서 서버가 읽기만 하는 도구라고 알려 주려고 붙인 표시예요. 표시가 없는 쓰기 도구가 승인을 걸 첫 후보예요. 실제 서비스라면 결제, 환불, 주문 취소 같은 도구가 더 생길 텐데, 돈과 기록이 바뀌니 승인에 더해 횟수 제한도 걸어요. 표의 마지막 줄은 이 카페 서버에 없는 도구를 예로 든 거예요. 서버의 표시는 힌트라서, 멈출지 말지는 클라이언트 코드가 정해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["FileNotFoundError: Script not found: …/cafe_server.py", "다른 폴더에서 쳤어요", "langchain-agent 폴더에서 다시"],
           ["TypeError: 'StructuredTool' object is not callable", "도구 객체를 함수처럼 불렀어요", "도구.invoke({\"menu\": \"라떼\"})"],
           ["RuntimeError: Cannot use Command(resume=...) without checkpointer", "체크포인터가 없어요", "create_agent(…, checkpointer=InMemorySaver())"],
           ["승인했는데 주문이 안 되고 엉뚱한 답이 와요", "thread_id가 달라요", "멈출 때와 같은 config"],
           ["승인 없이 주문이 실행돼요", "interrupt_on 이름이 도구 이름과 달라요", "[t.name for t in tools]로 확인"]],
          "오늘 만난 오류와 증상을 모았어요. 위 세 줄은 실제 메시지예요. 아래 두 줄은 오류 없이 이상하게 도는 경우라 더 찾기 어려워요. 특히 마지막 줄은 승인 미들웨어를 걸었다고 믿었는데 이름이 달라 아무것도 막지 않는 경우라서, 도구 이름을 꼭 찍어서 맞춰요. README에는 서버가 뜨자마자 꺼질 때의 Connection closed도 있어요.", fs=26, rowh=116, cols=(("메시지·증상", 664), ("원인", 500), ("해결", 564)))
d.recap([("함수를 도구로", "@tool", "@tool\ndef get_price(menu: str) -> str:".replace("\n", " "), TOOL),
         ("규칙을 걸어요", "system_prompt", 'create_agent(model, tools=[…], system_prompt="…")', MSG),
         ("MCP 서버 도구를 써요", "MCPAdapter", "tools = await adapter.list_tools()", TOOL),
         ("끝없이 도는 걸 막아요", "CallLimit", "ToolCallLimitMiddleware(run_limit=2)", SET),
         ("쓰기 도구 앞에서 멈춰요", "HumanInTheLoop", 'interrupt_on={"place_order": True}', SET),
         ("결정을 넘겨 이어 가요", "Command", 'Command(resume={"decisions": [...]})', NODE)],
        "다음 강의에서는 create_agent 안에 있던 그래프를 StateGraph로 직접 그려요. 상태, 칸, 조건 길을 우리가 정해요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 함수는 @tool로 도구 객체로 만들고, 에이전트 전체 규칙은 system_prompt에 적어요. 다른 서버의 도구는 MCPAdapter로 불러와요. 끝없이 도는 것은 호출 제한 미들웨어로, 쓰기 도구는 사람 승인 미들웨어로 막아요. 멈춘 에이전트는 Command로 결정을 넘겨 이어 가요. 다음 강의는 그 에이전트의 그래프를 직접 그려요.")
d.cheatsheet("에이전트 부품과 미들웨어",
             ("도구와 에이전트", TOOL, [("@tool", "함수를 도구 객체로"), ("도구.invoke({…})", "도구 직접 부르기"), ("create_agent(…, system_prompt=)", "규칙을 건 에이전트"),
                                    ("MCPAdapter(Path(…))", "MCP 서버 도구 불러오기"), ("await agent.ainvoke(…)", "MCP 도구가 있으면"), ("message.type", "human, ai, tool로 기록 읽기")]),
             ("미들웨어와 이어 가기", SET, [("ToolCallLimitMiddleware", "run_limit, end 또는 continue"), ("ModelCallLimitMiddleware", "모델 호출 횟수"), ("HumanInTheLoopMiddleware", "interrupt_on={이름: True}"),
                                      ("checkpointer=", "InMemorySaver(), 멈춘 자리 기억"), ("__interrupt__", "action_requests, 고를 결정"), ("Command(resume=)", "approve, edit, reject, respond")]),
             "왼쪽은 도구와 에이전트, 오른쪽은 미들웨어와 이어 가기예요. 오른쪽 아래 세 줄은 5강과 6강에서 그래프를 직접 그릴 때 다시 만나요.", kw=(440, 400))

PARTS = [("Lightbulb", Q, "들어가기", "gaps", "gaps"), ("Tool", TOOL, "@tool", "tool_deco", "not_callable"), ("Chat", MSG, "에이전트", "system_prompt", "read_log"),
         ("Link", TOOL, "MCP 도구 불러오기", "mcp_code", "old_client"), ("Settings", SET, "횟수 제한", "middleware", "limit_continue"), ("Lock", SET, "사람 승인", "hitl_code", "orders_json"),
         ("Warning", ERR, "오류와 실제 상황", "e_checkpointer", "x_readonly")]
WANT = ["cover", "toc", "gaps", "tool_deco", "show_tools", "not_callable", "system_prompt", "agent_run", "read_log", "mcp_code", "mcp_run", "mcp_schema", "old_client",
        "middleware", "limits_code", "limit_end", "limit_continue", "hitl_code", "interrupt_value", "decisions", "approve_run", "reject_run", "orders_json",
        "e_checkpointer", "x_readonly", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 1강 에이전트에 빠진 세 가지예요. 2파트는 @tool로 도구 객체를 만들고, 3파트는 system_prompt를 건 에이전트의 기록을 읽어요. 4파트는 카페 MCP 서버의 도구를 불러와요. 5파트는 미들웨어로 횟수를 막고, 6파트는 주문 앞에서 사람 승인을 받아요. 7파트는 오류와 어떤 도구에 승인을 걸지예요.")
