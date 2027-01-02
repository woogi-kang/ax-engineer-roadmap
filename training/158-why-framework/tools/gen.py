"""Generates every slide of "왜 프레임워크인가" (LangChain과 LangGraph 1강) and slides/deck.json.

Story: the tool-calling loop we wrote by hand in 도구 호출과 MCP 1강 runs again, then the same job is written with
LangChain in 11 lines and gives the same answer. Part 1 sets the two codes side by side and draws the big picture (what the
framework does for us, what it hides). Part 2 reads the LangChain code: the conversation it returns, the four message
types, init_chat_model and create_agent. Part 3 opens what it does for us: the tool description made from a docstring,
the loop that now runs inside, the two-node graph and swapping the model company. Part 4 shows what it hides: two model
calls behind one invoke, no visible stop rule, a traceback that walks through the framework. Part 5 maps LangChain,
LangGraph and LangSmith. Part 6 is the 1.0 break (old imports, where they went, how to spot old examples). Part 7 is when
to use which, and pinning versions.

Every terminal line is real: tools/gen_responses.py (158-01..03, README answers) and tools/gen_slides_extra.py (158-04..13:
the tool JSON, stream updates, model calls seen by a callback, the graph edges, the missing-package and connection errors,
package versions) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-core 1.9.8,
langchain-ollama 1.2.0 and langgraph 1.3.6. Code cards are the real files in src/ (some show only the lines named).

Colors (shared with LangChain과 LangGraph 2~7강): user input orange OR, model answer teal TEAL, messages and prompt template
blue BL, tools and tool calls purple PUR, graph state and nodes green GR, errors red RED, settings and middleware magenta MAG.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching read for this deck):
1. one focal object a slide: the terminal, the code or one diagram; a second terminal is a smaller satellite
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above), and pairs that belong together share a color (docstring and tool JSON)
5. a comparison changes one thing (the same question through the hand loop and through create_agent)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "왜 프레임워크인가", subject="LangChain과 LangGraph", n=1)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, MSG, TOOL, NODE, ERR, SET = OR, TEAL, BL, PUR, GR, RED, MAG


def src(name, a=None, b=None):
    """Lines a..b (1-based, inclusive) of a real file in src/."""
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")
    return "\n".join(lines[(a or 1) - 1:b or len(lines)])


def nlines(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return len(f.read().rstrip("\n").split("\n"))


def leader(order, x1, y1, x2, y2, color):
    """A thin straight leader from a marked word down to its label."""
    return (f'<svg{fade(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}" stroke="{color}" stroke-width="3" fill="none"/></svg>')


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
LGR = "#7EE787"
for k, (t, x, y, w) in enumerate((("model", 1160, 400, 230), ("tools", 1520, 400, 230))):
    art.append(p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:96px;box-sizing:border-box;border-radius:16px;border:4px solid {LGR};background:#252C3A;"
                 f"display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:36px;font-weight:700;color:#DCE6FF", e(t), rise(2) + DELAY(k * 120)))
art.append(p(f"position:absolute;left:1190px;top:250px;font-family:{MONO};font-size:28px;font-weight:700;color:#BFC6D4", "__start__", fade(2)))
art.append(p(f"position:absolute;left:1206px;top:620px;font-family:{MONO};font-size:28px;font-weight:700;color:#BFC6D4", "__end__", fade(2)))
art.append(arrow(1275, 300, 1275, 390, "#BFC6D4", 3, 4, 16))
art.append(arrow(1398, 430, 1512, 430, "#C4B2FF", 3, 4, 16))
art.append(arrow(1512, 468, 1398, 468, "#5FD3D9", 3, 4, 16))
art.append(arrow(1275, 504, 1275, 610, "#BFC6D4", 3, 4, 16, dash=True))
d.cover(["왜 프레임워크를", "쓰나요"], ["직접 만든 반복문을", "create_agent로 바꿔서 비교해요"], art,
        "지금까지는 모델을 호출하고 도구를 실행하는 코드를 직접 만들었어요. 오늘은 같은 일을 LangChain으로 바꿔 봐요. 오른쪽 그림은 create_agent가 만드는 에이전트의 순서예요. model에서 모델을 호출하고, 모델이 도구를 고르면 tools에서 실행한 다음 다시 model로 돌아가요. 직접 만든 반복문과 같은 순서예요. 코드가 얼마나 줄어드는지 보고, 줄어든 대신 코드만 봐서는 알 수 없게 된 내용도 찾아봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("raw", "1. 들어가기", "도구 호출과 MCP 1강에서 만든 반복문")
c = Code(96, 200, 1728, src("raw_loop.py", 10, 25), title="raw_loop.py", lang="py", fs=20, sid="raw")
o.append(c.html())
o.append(c.tag(1, c.find("for step in"), "모델 호출과 도구 실행 반복하기", NODE))
o.append(c.tag(2, c.find("if not response"), "도구를 고르지 않았으면 답을 반환해요", A))
o.append(c.tag(3, c.find('"role": "tool"'), "도구 결과를 대화에 추가해요", TOOL))
t = Term(96, 200 + c.h + 30, 1728, [("cmd", "uv run raw_loop.py")] + out_rows(O("158-01"), "ai"), fs=26, title="터미널", sid="raw")
o.append(t.html())
o.append(t.mark(4, 1, O("158-01"), A))
d.save("raw", o, "도구 호출과 MCP 1강에서 만든 반복문이에요. 질문을 보내고, 모델이 도구를 고르면 함수를 실행해서 결과를 대화에 추가해요. 도구를 고르지 않으면 그 글을 최종 답으로 반환하고요. 토요일 운영 시간과 볼펜 가격을 물었더니 도구 두 개를 써서 맞게 답했어요. 파일 전체는 25줄이고 화면에는 run 함수부터 보여 드려요. 오늘 보는 모델의 답은 Ollama 0.40.25의 qwen3:4b-instruct-2507-q4_K_M 모델과 langchain 1.7.0, langchain-ollama 1.2.0으로 실제로 받은 결과예요.", part=("p1", "들어가기"))

o = d.page("two_codes", "1. 들어가기", f"LangChain으로 바꾸면 {nlines('lc_agent.py')}줄이에요")
c = Code(96, 200, 1728, src("lc_agent.py"), title="lc_agent.py", lang="py", fs=21, sid="two_codes")
o.append(c.html())
o.append(c.mark(1, c.find("create_agent(model"), "create_agent(model, tools=[get_price, get_hours])", NODE))
by = 200 + c.h + 60
n_raw, n_lc = nlines("raw_loop.py"), nlines("lc_agent.py")
o.append(bar(560, by, n_raw * 40, 50, GRAY, 2, value=f"{n_raw}줄"))
o.append(bar(560, by + 80, n_lc * 40, 50, NODE, 2, value=f"{n_lc}줄"))
for k, txt in enumerate(("직접 만든 raw_loop.py", "LangChain lc_agent.py")):
    o.append(p(f"position:absolute;left:96px;top:{by + k * 80 + 25 - 19:.0f}px;width:440px;text-align:right;font-size:26px;font-weight:700;line-height:1.45;color:{INK};white-space:nowrap", txt))
o.append(why("반복문과 메시지를 만드는 코드 없이 모델과 도구만 넘겨요", 3))
d.save("two_codes", o, "같은 일을 LangChain으로 만들었어요. 모델을 만들고, create_agent에 모델과 도구 함수 두 개를 넘기고, invoke로 질문을 보내요. 반복문도 없고 도구 결과를 메시지로 만드는 코드도 없어요. 모두 create_agent가 해요. 빈 줄까지 세면 25줄에서 11줄로 줄었어요. 그래도 도구 함수와 그 설명은 여전히 우리가 써요. 답이 맞는지 확인하는 일도 그대로 남아요.")

o = d.page("bigpic", "1. 들어가기", "create_agent가 대신하는 일과 보이지 않게 되는 것")
o.append(chip(96, 470, "질문", Q, fill=True, mono=False, fs=32, attrs=rise(1)))
o.append(arrow(210, 501, 600, 501, Q, 1))
o.append(f'<div{rise(1)} id="blackbox" style="position:absolute;left:610px;top:400px;width:700px;height:200px;box-sizing:border-box;border-radius:20px;background:{INK};'
         f'display:flex;align-items:center;justify-content:center"><p style="font-family:{MONO};font-size:44px;font-weight:700;color:#7EE787">create_agent</p></div>')
o.append(arrow(1320, 501, 1742, 501, A, 1))
o.append(chip(1757, 470, "답", A, fill=True, mono=False, fs=32, attrs=rise(1)))
for k, (txt, prt) in enumerate((("메시지 만들기", "2파트"), ("도구 설명 만들기", "3파트"), ("반복 실행", "3파트"), ("회사별 모델 연결", "3파트"))):
    x = 96 + k * 440
    o.append(f'<div{rise(2)}{DELAY(k * 80)} style="position:absolute;left:{x}px;top:230px;width:408px;height:110px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {NODE};'
             f'display:flex;flex-direction:column;align-items:center;justify-content:center">'
             + p(f"font-size:30px;font-weight:700;color:{NODE};white-space:nowrap", e(txt)) + p(f"font-size:22px;color:{GRAY}", prt) + '</div>')
o.append(p(f"position:absolute;left:96px;top:180px;font-size:26px;font-weight:700;color:{NODE}", "create_agent가 대신하는 일", fade(2)))
for k, (txt, prt) in enumerate((("모델에게 보낸 메시지", "4파트"), ("모델 호출 횟수", "4파트"), ("멈추는 기준", "4파트, 4강"))):
    x = 96 + k * 586
    o.append(f'<div{rise(3)}{DELAY(k * 80)} style="position:absolute;left:{x}px;top:720px;width:556px;height:110px;box-sizing:border-box;border-radius:14px;border:3px dashed {GRAY};'
             f'display:flex;flex-direction:column;align-items:center;justify-content:center">'
             + p(f"font-size:30px;font-weight:700;color:{SUB};white-space:nowrap", e(txt)) + p(f"font-size:22px;color:{GRAY}", prt) + '</div>')
o.append(p(f"position:absolute;left:96px;top:672px;font-size:26px;font-weight:700;color:{GRAY}", "코드에 보이지 않는 것", fade(3)))
o.append(caption(890, "직접 만들어 본 순서를 알면, 답이 이상할 때 어느 단계를 확인할지 찾을 수 있어요.", 4))
d.save("bigpic", o, "질문을 넣으면 create_agent가 답을 만들어요. 위에 있는 네 가지는 create_agent와 LangChain이 대신해요. 아래 세 가지는 우리 코드만 읽어서는 알 수 없는 내용이에요. 모델에게 어떤 메시지를 보냈는지, 몇 번 호출했는지, 언제 멈추는지가 보이지 않아요. 4파트에서 하나씩 출력해서 확인해요. 앞 과목에서 만든 반복문을 떠올리면서 보면 create_agent 안의 순서를 이해하기 쉬워요.")

# =====================================================================================================================
# part 2: 같은 일, 두 코드
# =====================================================================================================================
o = d.page("run_agent", "2. 두 코드 비교하기", "답은 글자까지 같고, 대화 전체를 함께 받아요")
rows = [("cmd", "uv run lc_agent.py")] + out_rows(O("158-02"))
RFS = 26  # the long [ai] row must not break inside a tool name
t1 = Term(96, 200, 1728, rows, fs=RFS, title="터미널 · LangChain", sid="run_agent")
o.append(t1.html())
o.append(t1.mark(1, 1, "[human]", Q))
o.append(t1.rows_band(2, t1.find("[ai] [{"), t1.find("[tool] 볼펜") , TOOL, 0.22))
last = len(t1.rows) - 1
o.append(t1.mark(3, last, t1.rows[last][1], A))
t2 = Term(96, 200 + t1.h + 40, 1728, [("cmd", "uv run raw_loop.py")] + out_rows(O("158-01"), "ai"), fs=RFS, title="터미널 · 직접 만든 반복문", sid="run_agent")
o.append(f'<div{rise(4)}>' + t2.html() + '</div>')
o.append(t2.mark(4, 1, O("158-01"), A))
o.append(caption(200 + t1.h + 40 + t2.h + 40, "같은 모델에 같은 질문과 도구를 보내서 마지막 답이 글자까지 같아요.", 4))
d.save("run_agent", o, "lc_agent.py를 실행하면 대화 전체를 출력해요. 첫 줄은 사람의 질문이고, 둘째 줄은 모델의 첫 번째 답이에요. 글 대신 get_hours와 get_price를 골랐어요. 도구 결과가 두 줄 이어지고 마지막에 최종 답이 나와요. 아래는 직접 만든 반복문의 답이에요. 두 답이 글자까지 같죠. 같은 모델에 같은 질문과 도구를 보냈고, temperature 0과 seed 7도 같아요. 도구 호출에 있는 긴 id는 어떤 결과가 어떤 호출의 것인지 구분하는 값이에요.", part=("p2", "두 코드 비교하기"))

o = d.page("msg_types", "2. 두 코드 비교하기", "role과 LangChain 메시지의 이름 비교")
rows_ = [['{"role": "system", ...}', "SystemMessage", "system", "모델이 지킬 규칙"],
         ['{"role": "user", ...}', "HumanMessage", "human", "사람이 보낸 질문"],
         ["response.message", "AIMessage", "ai", "모델의 답이나 도구 호출"],
         ['{"role": "tool", ...}', "ToolMessage", "tool", "도구를 실행한 결과"]]
cols = {(0, 2): MSG, (1, 2): Q, (2, 2): A, (3, 2): TOOL}
o.append(table(96, 210, 1728, [("직접 만든 코드", 500), ("LangChain 메시지", 400), ("type", 220), ("내용", 608)], rows_, fs=30, rowh=110, colors=cols, mono_cols=(0, 1, 2), attrs=STAGGER(1, 90)))
ty = 210 + table_h(rows_, 110)
o.append(spot(2, 96, 210 + 98 + 110, 1728, 110))
o.append(spot(3, 96, 210 + 98 + 220, 1728, 110))
o.append(spot_off(4))
o.append(caption(ty + 50, "user는 human, assistant는 ai라는 이름으로 나와요.", 4))
d.save("msg_types", o, "직접 만든 코드에서는 메시지를 딕셔너리로 썼고 role에 user나 tool을 적었어요. LangChain은 메시지 종류마다 객체가 따로 있어요. 앞 화면의 대괄호 안에 나온 human, ai, tool이 이 객체의 type이에요. user가 human으로 바뀐 점을 주의하세요. 모델이 고른 도구는 AIMessage의 tool_calls에 들어 있어요. system은 오늘 쓰지 않고, 4강에서 system_prompt로 모델의 규칙을 적을 때 나와요.")

o = d.page("init", "2. 두 코드 비교하기", "init_chat_model에 회사와 모델 이름을 함께 적어요")
LINE_ = src("lc_agent.py", 6, 6)
c = Code(96, 210, 1728, LINE_, title="lc_agent.py", lang="py", fs=30, sid="init")
o.append(c.html())
PARTS_ = [("ollama", "회사. langchain-ollama 패키지를 써요", SLATE), ("qwen3:4b-instruct-2507-q4_K_M", "Ollama에 받아 둔 모델 이름", A),
          ("temperature=0", "확률이 가장 높은 단어만 골라요", SET), ("seed=7", "무작위로 고를 때 시작하는 번호", SET)]
ly = 210 + c.h + 60
for k, (w, txt, col) in enumerate(reversed(PARTS_)):
    x, y, ww, h = c.word(0, w)
    lw = tw(w, 28) + sw("  " + txt, 28, True) + 20
    lx = min(x, RIGHT - lw)
    o.append(underline(1 + k, x, x + ww, y + h - 1, lt(col), 5))
    o.append(leader(1 + k, x + 12, y + h + 6, x + 12, ly + k * 70 + 4, col))
    o.append(p(f"position:absolute;left:{lx:.0f}px;top:{ly + k * 70}px;white-space:nowrap;font-size:28px;font-weight:700;line-height:1.45;color:{col}",
               f'<span style="font-family:{MONO}">{e(w)}</span>  {e(txt)}', fade(1 + k)))
t = Term(96, ly + 4 * 70 + 50, 860, [("py", l[4:]) if l.startswith(">>> ") else ("out", l) for l in O("158-13").split("\n")], fs=28, title="파이썬", sid="init")
o.append(f'<div{rise(5)}>' + t.html() + '</div>')
d.save("init", o, "init_chat_model은 모델 객체를 만드는 함수예요. 첫 번째 콜론 앞이 회사이고 뒤가 모델 이름이에요. 모델 이름에도 콜론이 있으니 첫 번째 콜론만 보세요. ollama라고 적으면 langchain-ollama 패키지의 ChatOllama 객체가 만들어져요. 아래에서 만들어진 객체의 종류를 확인했어요. temperature와 seed는 모델을 직접 호출할 때 쓰던 설정과 같아요. 모든 회사가 이 설정을 받지는 않아서, 회사를 바꿀 때 어떤 설정을 지워야 하는지 13쪽에서 봐요.")

o = d.page("agent_call", "2. 두 코드 비교하기", "모델과 도구를 넘기고 messages로 질문해요")
c = Code(96, 200, 1728, src("lc_agent.py", 7, 11), title="lc_agent.py", lang="py", fs=23, lh=2.05, sid="agent_call")
o.append(c.html())
o.append(c.tag(1, 0, "함수를 그대로 넘겨요", TOOL))
o.append(c.mark(2, 2, '{"messages": [', MSG))
o.append(c.mark(3, 3, 'result["messages"]', MSG))
o.append(c.tag(4, 4, "human, ai, tool", MSG))
ny = 200 + c.h + 80
o.append(nbox(96, ny, 520, 230, '{"messages": [질문]}', MSG, "보내는 값", order=2, fs=34))
o.append(arrow(624, ny + 115, 760, ny + 115, NODE, 2))
o.append(nbox(768, ny, 380, 230, "agent", NODE, "그래프", order=2, fs=44))
o.append(arrow(1156, ny + 115, 1292, ny + 115, NODE, 3))
o.append(nbox(1300, ny, 524, 230, '{"messages": [대화 전체]}', MSG, "받는 값", order=3, fs=32))
d.save("agent_call", o, "create_agent에 모델과 도구 함수를 넘겨요. shop_tools.py의 파이썬 함수를 그대로 넣으면 돼요. invoke로 질문을 보낼 때도, 결과를 받을 때도 messages가 든 딕셔너리를 써요. 보낼 때는 질문 하나지만 받을 때는 도구 호출과 결과, 최종 답까지 모두 들어 있어요. 고객에게 최종 답만 보여 주려면 마지막 메시지의 content를 꺼내요. 이 딕셔너리를 LangGraph에서는 상태라고 불러요. 5강에서 직접 만들어 봐요.")

# =====================================================================================================================
# part 3: 대신해 주는 것
# =====================================================================================================================
o = d.page("schema", "3. create_agent가 하는 일", "docstring이 모델이 읽는 도구 설명으로 바뀌어요")
c = Code(96, 200, 820, src("shop_tools.py", 5, 13), title="shop_tools.py", lang="py", fs=22, lh=1.9, sid="schema")
o.append(c.html())
rows = [("py", "convert_to_openai_tool(get_price)")] + out_rows(O("158-04"), "json")
t = Term(956, 200, 868, rows, fs=19, title="파이썬", sid="schema")
o.append(t.html())
o.append(c.mark(1, 0, "get_price", TOOL))
o.append(t.mark(1, t.find('"name"'), '"get_price"', TOOL))
o.append(c.mark(2, 1, "상품 이름을 받아 가격을 알려 줘요.", TOOL))
o.append(t.mark(2, t.find('"description": "상품 이름을'), '"상품 이름을 받아 가격을 알려 줘요."', TOOL))
o.append(c.mark(3, 4, "product: 상품 이름. 형광펜, 스프링노트, 볼펜 중 하나예요.", MSG))
o.append(t.mark(3, t.find('"description": "상품 이름.'), '"상품 이름. 형광펜, 스프링노트, 볼펜 중 하나예요."', MSG))
o.append(c.mark(4, 0, "str", SET))
o.append(t.mark(4, t.find('"type": "string"'), '"string"', SET))
o.append(caption(200 + max(c.h, t.h) + 40, "모델은 이 설명만 보고 도구를 골라요. 하는 일과 넣을 수 있는 값을 docstring에 적어요.", 5))
d.save("schema", o, "왼쪽은 우리가 쓴 함수이고, 오른쪽은 LangChain이 이 함수로 만든 도구 설명이에요. 같은 색끼리 비교해 보세요. 함수 이름은 name이 되고, docstring의 첫 줄은 description이 됐어요. Args 아래에 적은 글은 product의 설명이 됐고, 타입 힌트 str은 string으로 바뀌었어요. 모델은 함수의 코드를 보지 못하고 오른쪽 JSON만 읽어요. 넣을 수 있는 상품 이름을 docstring에 적어 둬야 모델이 팔지 않는 상품의 이름을 넣는 일이 줄어요.", part=("p3", "create_agent가 하는 일"))

o = d.page("loop_inside", "3. create_agent가 하는 일", "create_agent 안에서도 같은 순서로 반복해요")
c = Code(96, 200, 1728, src("raw_loop.py", 12, 21), title="raw_loop.py · 직접 만든 반복문", lang="py", fs=23, sid="loop_inside")
o.append(c.html())
t = Term(96, 200 + c.h + 30, 1728, out_rows(O("158-05")), fs=25, title='stream_mode="updates"', sid="loop_inside")
o.append(t.html())
o.append(c.band(1, 1, 3, A, 0.30))
o.append(t.rows_band(1, 0, 0, A, 0.30))
o.append(c.band(2, 6, 9, TOOL, 0.30))
o.append(t.rows_band(2, 1, 2, TOOL, 0.30))
o.append(t.rows_band(3, 3, 3, A, 0.30))
o.append(t.tag(3, 3, "두 번째 모델 호출", A))
o.append(caption(200 + c.h + 30 + t.h + 26, "model은 모델 호출, tools는 도구 실행이에요. 도구를 더 쓰면 줄도 늘어요.", 4))
d.save("loop_inside", o, "stream_mode를 updates로 정하면 단계가 하나 끝날 때마다 이름과 결과를 받을 수 있어요. 아래 출력을 위의 코드와 비교해 보세요. 모델을 호출해서 도구를 고르고, 도구 두 개를 실행하고, 다시 모델을 호출해 답을 만들었어요. 우리가 for 문으로 쓴 순서와 같아요. 도구 두 개를 한꺼번에 골랐기 때문에 tools가 두 줄 나온 다음 모델을 한 번만 더 호출했어요. 출력 형식은 읽기 편하게 이름과 메시지 종류만 골라서 만들었어요.")

o = d.page("graph", "3. create_agent가 하는 일", "create_agent가 만드는 노드 두 개짜리 그래프")
t = Term(96, 210, 740, [("py", "agent.get_graph().edges")] + out_rows(O("158-07")), fs=32, lh=2.0, title="파이썬", sid="graph")
o.append(t.html())
o.append(t.mark(1, t.find("model → __end__"), "(조건)", NODE))
o.append(t.mark(1, t.find("model → tools"), "(조건)", NODE))
MX, TX, BW, BY, BH = 940, 1504, 320, 400, 180   # model box, tools box: the 244px gap holds both labels
CX, GC = MX + BW / 2, (MX + BW + TX) / 2


def mid(x, y, text, color, order, size=30, mono=False):
    """Text centred on (x, y)."""
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;color:{color};white-space:nowrap", text, fade(order))


o.append(mid(CX, 236, "__start__", GRAY, 1, 32, True))
o.append(arrow(CX, 272, CX, BY - 10, GRAY, 1))
o.append(nbox(MX, BY, BW, BH, "model", NODE, "모델 호출", order=1, fs=46))
o.append(nbox(TX, BY, BW, BH, "tools", NODE, "도구 실행", order=2, fs=46))
o.append(arrow(MX + BW + 10, BY + 65, TX - 10, BY + 65, TOOL, 2, dash=True))
o.append(arrow(TX - 10, BY + 115, MX + BW + 10, BY + 115, A, 3))
o.append(mid(GC, BY + 32, "tool_calls가 있으면", TOOL, 2, 24))
o.append(mid(GC, BY + 150, "도구 결과를 전달", A, 3, 24))
o.append(arrow(CX, BY + BH + 10, CX, 750, GRAY, 4, dash=True))
o.append(mid(CX, 784, "__end__", GRAY, 4, 32, True))
o.append(tag(CX + 30, 670, "tool_calls가 없으면", GRAY, 4, size=28))
o.append(caption(870, "네모는 노드, 화살표는 엣지예요. 점선은 모델의 답에 따라 갈라지는 엣지예요.", 5))
d.save("graph", o, "create_agent가 만든 그래프를 출력했어요. 그래프에서 일을 하나 맡은 단계를 노드라고 하고, 다음에 실행할 노드를 정하는 연결을 엣지라고 해요. 노드는 model과 tools 두 개예요. 모델이 도구를 골랐으면 tools로 가고, 고르지 않았으면 끝나요. 도구를 실행하면 결과를 가지고 model로 돌아와요. 왼쪽 출력에서 tools의 엣지에도 조건이라고 나오는데, 도구를 실행하자마자 끝내는 설정도 있어서 그래요. 지금은 늘 model로 돌아가요. 이런 그래프를 만드는 패키지가 LangGraph예요. 5강에서 직접 만들어요.")

o = d.page("swap", "3. create_agent가 하는 일", "모델 회사를 바꿀 때 고칠 세 곳")
SW = 'model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)\nmodel = init_chat_model("anthropic:claude-sonnet-4-6")'
c = Code(96, 200, 1728, SW, title="바꾼 줄", lang="py", fs=30, lh=1.7, sid="swap")
o.append(c.html())
o.append(c.mark(1, 0, "ollama", SLATE))
o.append(c.mark(1, 1, "anthropic", SLATE))
sx, sy, sww, sh = c.word(0, "seed=7")
o.append(underline(4, sx - 4, sx + sww + 4, sy + sh / 2, lt(ERR), 5))
t = Term(96, 200 + c.h + 40, 1728, [("py", "init_chat_model('anthropic:claude-sonnet-4-6')")] + out_rows(O("158-08")), fs=28, lh=1.6, title="파이썬 · langchain-anthropic을 설치하기 전", sid="swap")
o.append(t.html())
o.append(t.box(2, 1, "requires the langchain-anthropic package", ERR))
fx = Code(96, 200 + c.h + 40 + t.h + 40, 1728, "uv add langchain-anthropic", title="고치기", lang="sh", fs=30, lh=1.7, sid="swap")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(caption(200 + c.h + 40 + t.h + 40 + fx.h + 40, "그 회사가 받지 않는 설정은 지워요. seed를 남기면 호출할 때 TypeError가 나요.", 4))
d.save("swap", o, "모델 회사를 바꿀 때는 세 곳을 확인해요. 먼저 init_chat_model에 적은 회사와 모델 이름을 바꿔요. 그 회사의 패키지가 없으면 화면처럼 설치할 패키지 이름이 오류에 나와요. 메시지에는 pip이라고 나오지만 우리는 uv add로 설치해요. 마지막으로 그 회사가 받지 않는 설정을 지워요. seed를 남기면 Anthropic 모델을 호출할 때 TypeError가 나요. 새로 나온 Claude API는 temperature도 받지 않아서 함께 지웠어요. 실제로 호출하려면 API 키도 필요해요. 이 과목에서는 오류만 확인하고 Ollama로 실습해요. 회사를 바꾸면 답도 달라질 수 있으니 같은 질문으로 비교해 보세요.")

# =====================================================================================================================
# part 4: 가려지는 것
# =====================================================================================================================
CB = '''class Calls(BaseCallbackHandler):
    def __init__(self):
        self.lines = []

    def on_chat_model_start(self, serialized, messages, **kwargs):
        types = ", ".join(m.type for m in messages[0])
        self.lines.append(f"모델 호출 {len(self.lines) + 1}: [{types}]")'''
o = d.page("calls", "4. 코드에 보이지 않는 것", "invoke 한 번에 모델을 두 번 호출했어요")
c = Code(96, 200, 1728, CB, title="gen_slides_extra.py · 모델을 호출할 때마다 기록하기", lang="py", fs=25, sid="calls")
o.append(c.html())
o.append(c.mark(1, 4, "on_chat_model_start", SET))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("158-06")), fs=36, title="터미널", sid="calls")
o.append(t.html())
o.append(t.mark(2, 0, "[human]", Q))
o.append(t.mark(3, 1, "ai, tool, tool", TOOL))
o.append(caption(200 + c.h + 40 + t.h + 40, "모델을 호출할 때마다 시간이 걸리고, 클라우드 모델은 요금도 늘어요.", 4))
d.save("calls", o, "우리 코드에는 invoke가 한 번만 적혀 있어요. 모델을 실제로 몇 번 호출했는지 보려고 콜백을 달았어요. 콜백은 정해진 순간에 LangChain이 대신 호출하는 함수예요. on_chat_model_start는 모델을 호출하기 직전에 실행돼요. 첫 번째 호출에는 질문만 보냈고, 두 번째에는 모델의 첫 답과 도구 결과 두 개도 함께 보냈어요. 호출할 때마다 보내는 글이 길어지니 시간과 요금도 함께 늘어요. 7강에서는 이런 기록을 자동으로 모아서 봐요.", part=("p4", "코드에 보이지 않는 것"))

o = d.page("limits", "4. 코드에 보이지 않는 것", "멈추는 기준이 코드에 보이지 않아요")
c1 = Code(96, 200, 1728, src("raw_loop.py", 10, 22), title="raw_loop.py", lang="py", fs=19, sid="limits")
o.append(c1.html())
o.append(c1.mark(1, 0, "max_steps: int = 5", SET))
o.append(c1.mark(1, 12, '"도구를 너무 많이 호출해서 멈췄어요."', SET))
o.append(c1.mark(2, 10, 'if name in TOOLS else f"{name}이라는 도구는 없어요."', ERR))
c2 = Code(96, 200 + c1.h + 40, 1728, src("lc_agent.py", 7, 7), title="lc_agent.py", lang="py", fs=26, sid="limits")
o.append(f'<div{rise(3)}>' + c2.html() + '</div>')
o.append(c2.tag(3, 0, "횟수와 오류 처리가 보이지 않아요", SET))
o.append(caption(200 + c1.h + 40 + c2.h + 40, "langchain 1.7.0의 기본값은 노드 9,999번이에요. 4강에서 횟수를 직접 정해요.", 4))
d.save("limits", o, "위의 반복문에는 우리가 정한 기준이 두 개 있어요. 모델을 다섯 번 호출하면 멈추고, 모델이 목록에 없는 도구를 고르면 없다고 알려 줘요. 아래 create_agent 줄에는 둘 다 보이지 않아요. langchain 1.7.0은 노드를 9,999번 실행해야 멈춰요. 도구만 계속 고르는 가짜 모델로 실행했더니 모델을 5,000번 호출한 뒤에 GraphRecursionError가 났어요. 클라우드 모델이었다면 질문 하나에 요금이 크게 나왔을 거예요. 없는 도구를 골랐을 때는 쓸 수 있는 도구 이름을 모델에게 알려 주고 계속해요. 4강에서 호출 횟수를 우리 코드에 적어요.")

o = d.page("deep_error", "4. 코드에 보이지 않는 것", "길어진 오류 메시지는 아래에서부터 읽어요")
rows = [("py", "init_chat_model('ollama:qwen3:4b-instruct-2507-q4_K_M', base_url='http://localhost:11999').invoke('안녕')")] + out_rows(O("158-12"))
t = Term(96, 196, 1728, rows, fs=19, title="파이썬 · Ollama가 없는 포트", sid="deep_error")
o.append(t.html())
i_us = t.find("<string>")
i_core = t.find("langchain_core")
i_oll = t.find("langchain_ollama")
i_http = t.find("httpx/_client.py")
o.append(t.rows_band(1, i_us, i_us, Q, 0.32))
o.append(t.tag(1, i_us, "우리 코드는 한 줄이에요", Q, size=22))
o.append(t.rows_band(2, i_core, i_core + 3, MSG, 0.22))
o.append(t.tag(2, i_core + 1, "langchain_core", MSG, size=22))
o.append(t.rows_band(2, i_oll, i_oll + 3, MSG, 0.14))
o.append(t.tag(2, i_oll + 1, "langchain_ollama", MSG, size=22))
o.append(t.rows_band(3, i_http, i_http + 4, GRAY, 0.20))
o.append(t.box(4, len(t.rows) - 1, "httpx.ConnectError: [Errno 111] Connection refused", ERR))
o.append(caption(196 + t.h + 18, "맨 아래 줄이 원인이에요. Ollama가 꺼져 있으면 Connection refused가 나와요.", 4))
o.append(p(f"position:absolute;left:96px;top:{196 + t.h + 74}px;width:1728px;font-size:28px;color:{GRAY}", "에이전트로 실행하면 그 아래에 During task with name … 줄이 더 나와요. 바로 윗줄을 읽어요."))
d.save("deep_error", o, "Ollama가 꺼져 있을 때 나오는 오류예요. 우리 코드는 맨 위의 한 줄이고, 나머지는 LangChain과 ollama 패키지, httpx 안에서 나온 줄이에요. 길어 보여도 맨 아래 줄부터 읽으면 돼요. Connection refused는 그 주소에서 응답하는 프로그램이 없다는 뜻이니 Ollama를 켜요. lc_agent.py처럼 에이전트로 실행하면 그 아래에 During task with name으로 시작하는 줄이 더 나와요. 그때는 바로 윗줄을 읽으세요. 앞의 번호는 맥에서 61, 리눅스에서 111이에요. 화면에는 파일 경로의 앞부분과 코드 줄을 빼고 옮겼어요.")

# =====================================================================================================================
# part 5: 세 도구의 지도
# =====================================================================================================================
o = d.page("map", "5. 이름이 비슷한 세 가지", "LangChain, LangGraph, LangSmith가 하는 일")
LC = ["모델", "메시지", "프롬프트", "검색기", "도구", "create_agent"]
o.append(p(f"position:absolute;left:96px;top:220px;font-size:34px;font-weight:900;color:{MSG}", "LangChain", rise(1)))
o.append(p(f"position:absolute;left:330px;top:228px;font-size:26px;font-weight:700;color:{GRAY}", "2~4강", fade(1)))
o.append(f'<div{STAGGER(1, 70)} style="position:absolute;left:96px;top:290px;width:1300px;display:flex;flex-direction:row;gap:16px">'
         + "".join(f'<p style="flex:1;height:140px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {NODE if w_ == "create_agent" else MSG};'
                   f'display:flex;align-items:center;justify-content:center;font-family:{MONO if w_ == "create_agent" else SANS};font-size:{24 if w_ == "create_agent" else 28}px;'
                   f'font-weight:700;color:{NODE if w_ == "create_agent" else MSG};white-space:nowrap">{e(w_)}</p>' for w_ in LC) + '</div>')
o.append(arrow(1295, 440, 1295, 570, NODE, 2))
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:580px;width:1300px;height:210px;box-sizing:border-box;border-radius:16px;background:{NODE};'
         f'display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 36px">'
         + p("font-size:34px;font-weight:900;color:#FFFFFF;white-space:nowrap", "LangGraph") + p("font-size:26px;font-weight:700;color:#E8F7EE;white-space:nowrap", "5~6강")
         + p("font-size:32px;color:#FFFFFF;white-space:nowrap", "상태, 노드, 엣지, 멈췄다 이어 하기, 대화 저장") + '</div>')
o.append(f'<div{rise(3)} style="position:absolute;left:1480px;top:220px;width:344px;height:570px;box-sizing:border-box;border-radius:16px;border:4px dashed {SLATE};'
         f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:0 20px">'
         + p(f"font-size:34px;font-weight:900;color:{SLATE}", "LangSmith") + p(f"font-size:26px;font-weight:700;color:{GRAY}", "7강")
         + p(f"font-size:26px;line-height:1.45;color:{INK};text-align:center;word-break:keep-all", "실행 기록을 모아서 보고 답을 평가해요") + '</div>')
o.append(arrow(1404, 505, 1470, 505, SLATE, 3, dash=True))
o.append(caption(860, "create_agent는 LangChain에 있고, 실행은 LangGraph가 해요.", 4))
d.save("map", o, "이름이 비슷해서 처음에 헷갈리기 쉬워요. LangChain에는 모델, 메시지, 프롬프트, 검색기, 도구와 create_agent가 있어요. 2강부터 4강까지 하나씩 써 봐요. 검색기는 3강에서 리트리버라는 이름으로 나와요. LangGraph는 어떤 순서로 실행할지 그래프로 만들고, 중간에 멈췄다가 이어서 실행해요. 환불 승인을 기다리는 기능은 LangGraph로 만들어요. create_agent도 안에서는 LangGraph로 실행돼요. 오른쪽의 LangSmith는 실행 기록을 모아서 보고 답을 평가하는 서비스예요. 7강에서 배우고, 계정 없이 할 수 있는 방법부터 해 봐요.", part=("p5", "이름이 비슷한 세 가지"))

o = d.page("deps", "5. 이름이 비슷한 세 가지", "langchain과 함께 설치되는 패키지")
rows = [("dim", "# importlib.metadata.requires(\"langchain\")")] + out_rows(O("158-11"))
t = Term(96, 210, 1728, rows, fs=46, lh=2.0, title="파이썬", sid="deps")
o.append(t.html())
o.append(t.mark(1, t.find("langchain-core"), "langchain-core", MSG))
o.append(t.mark(2, t.find("langgraph"), "langgraph", NODE))
o.append(t.tag(2, t.find("langgraph"), "create_agent를 실행해요", NODE, size=34))
o.append(t.mark(3, t.find("pydantic"), "pydantic", SET))
o.append(t.tag(3, t.find("pydantic"), "LLM API와 프롬프팅 5강", SET, size=34))
o.append(caption(210 + t.h + 50, "langgraph를 따로 설치하지 않아도 함께 설치돼요.", 4))
d.save("deps", o, "langchain을 설치할 때 반드시 함께 설치되는 패키지를 출력했어요. langchain-core에는 메시지와 도구처럼 여러 패키지가 함께 쓰는 코드가 있어요. langgraph는 create_agent를 실행하는 데 필요해요. pydantic은 LLM API와 프롬프팅 과목의 구조화 출력에서 썼죠. 이름 옆의 숫자는 함께 쓸 수 있는 버전의 범위예요. langgraph는 1.3.2 이상, 1.4.0 미만이면 돼요. 설치하는 날에 따라 이 범위 안의 다른 버전이 올 수 있어요. 선택해서 설치하는 패키지는 목록에서 뺐어요.")

# =====================================================================================================================
# part 6: 1.0에서 바뀐 것
# =====================================================================================================================
o = d.page("old", "6. 1.0에서 바뀐 것", "1.0 이전 예제는 import부터 오류가 나요")
rows = [("py" if l.startswith(">>> ") else "err", l[4:] if l.startswith(">>> ") else l) for l in O("158-03").split("\n")]
t = Term(96, 210, 1728, rows, fs=38, lh=1.95, title="파이썬 · langchain 1.7.0", sid="old")
o.append(t.html())
for k, w in enumerate(("langchain.chains", "AgentExecutor", "langchain.llms")):
    o.append(t.ring(1 + k, t.find(w, 1), "'" + w + "'", ERR))
o.append(caption(210 + t.h + 50, "1.0은 2025년 10월에 나왔어요. 예제를 쓴 날짜부터 확인해요.", 4))
d.save("old", o, "인터넷에 있는 LangChain 예제를 그대로 붙여 넣으면 첫 줄부터 이런 오류가 자주 나요. 2025년 10월에 나온 1.0에서 패키지를 크게 정리했기 때문이에요. langchain.chains와 langchain.llms는 없어졌고, AgentExecutor도 이 위치에서 가져올 수 없어요. 세 오류 모두 langchain 1.7.0에서 실제로 받은 메시지예요. 이름이 아예 빠진 것이라서 버전을 올리거나 다시 설치해도 똑같은 오류가 나요. 예제가 1.0 이전의 코드인지부터 확인하세요.", part=("p6", "1.0에서 바뀐 것"))

o = d.page("moved", "6. 1.0에서 바뀐 것", "옛 이름 대신 지금 쓰는 것")
rows_ = [["RetrievalQA, LLMChain", "langchain-classic 패키지로 옮겨졌어요", "검색기와 프롬프트를 연결해요 (3강)"],
         ["AgentExecutor", "langchain-classic 패키지로 옮겨졌어요", "create_agent를 써요 (1강, 4강)"],
         ["langchain.llms.Ollama", "회사별 패키지로 나뉘었어요", 'langchain-ollama, init_chat_model("ollama:…")'],
         ["블로그와 책의 예제", "1.0 이전 코드가 섞여 있어요", "docs.langchain.com에서 확인해요"]]
o.append(table(96, 210, 1728, [("옛 코드", 520), ("바뀐 점", 560), ("지금 쓰는 것", 648)], rows_, fs=28, rowh=120,
               colors={(0, 2): NODE, (1, 2): NODE, (2, 2): MSG, (3, 2): MSG}, mono_cols=(0,), attrs=STAGGER(1, 90)))
ty = 210 + table_h(rows_, 120)
o.append(spot(2, 96, 210 + 108 + 120, 1728, 120))
o.append(spot_off(3))
o.append(caption(ty + 50, "langchain-classic은 옛 코드를 당장 실행해야 할 때만 설치해요.", 3))
d.save("moved", o, "옛 이름마다 지금 무엇을 쓰는지 정리한 표예요. RetrievalQA와 LLMChain, AgentExecutor는 langchain-classic이라는 패키지로 옮겨졌어요. 회사의 옛 코드를 당장 실행해야 하면 이 패키지를 설치해서 가져와요. 새로 만들 때는 오른쪽에 적은 것을 써요. 모델을 연결하는 코드는 langchain-ollama처럼 회사마다 다른 패키지로 나뉘었어요. 표에 없는 이름을 만나면 공식 문서의 1.0 전환 안내에서 찾아보세요.")

o = d.page("spot_old", "6. 1.0에서 바뀐 것", "날짜와 import 줄로 옛 예제 구분하기")
LX0, LX1, LY = 96, 1824, 320
o.append(f'<div{WIPE(1)} style="position:absolute;left:{LX0}px;top:{LY - 4}px;width:{LX1 - LX0}px;height:8px;border-radius:4px;background:{LINE}"></div>')
x10 = 860
o.append(f'<div{WIPE(1)} style="position:absolute;left:{LX0}px;top:{LY - 60}px;width:{x10 - LX0}px;height:60px;border-radius:12px 0 0 0;background:rgba(163,49,49,0.10)"></div>')
o.append(p(f"position:absolute;left:{LX0 + 20}px;top:{LY - 52}px;font-size:28px;font-weight:700;line-height:1.4;color:{ERR}", "1.0 이전", fade(1)))
for x, top, bot, col in ((x10, "2025년 10월", "langchain 1.0", NODE), (1660, "2026년 12월", "langchain 1.7.0 (이 강의)", MSG)):
    o.append(f'<div{rise(2)} style="position:absolute;left:{x - 12}px;top:{LY - 12}px;width:24px;height:24px;border-radius:50%;background:{col}"></div>')
    o.append(p(f"position:absolute;left:{x - sw(top, 28, True) / 2:.0f}px;top:{LY - 110}px;font-size:28px;font-weight:700;color:{col};white-space:nowrap", top, fade(2)))
    o.append(p(f"position:absolute;left:{min(x - tw(bot, 26) / 2, RIGHT - tw(bot, 26)):.0f}px;top:{LY + 34}px;font-family:{MONO};font-size:26px;font-weight:700;color:{col};white-space:nowrap", e(bot), fade(2)))
CHK = [("from langchain.chains", "옛 체인"), ("AgentExecutor", "옛 에이전트"), ("from langchain.llms", "옛 모델 연결"), ("LLMChain, RetrievalQA", "옛 체인 이름")]
items = "".join(f'<div style="height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                + p(f"width:640px;flex:none;font-family:{MONO};font-size:32px;font-weight:700;color:{ERR};white-space:nowrap", e(a_))
                + p(f"font-size:32px;color:{INK}", e(b_)) + '</div>' for a_, b_ in CHK)
o.append(p(f"position:absolute;left:96px;top:464px;font-size:28px;font-weight:700;color:{SUB}", "이 이름이 보이면 1.0 이전 예제예요", fade(3)))
o.append(f'<div{STAGGER(3, 80)} style="position:absolute;left:96px;top:520px;width:1728px;display:flex;flex-direction:column">' + items + '</div>')
d.save("spot_old", o, "예제를 찾으면 먼저 언제 쓴 글인지 봐요. 2025년 10월보다 오래됐으면 1.0 이전 코드일 가능성이 커요. 날짜가 없으면 아래의 이름이 있는지 확인하세요. 하나라도 있으면 그대로 붙여 넣지 말고, 무엇을 하려는 코드인지만 읽은 다음 지금 방식으로 다시 만들어요. 이 과목은 2026년 12월에 나온 langchain 1.7.0을 기준으로 해요. 선의 길이는 실제 기간의 비율과 맞지 않아요.")

# =====================================================================================================================
# part 7: 언제 무엇을
# =====================================================================================================================
o = d.page("when", "7. 선택과 버전 고정", "모델을 한 번만 호출한다면 직접 만들어요")
rows_ = [["모델을 한 번 호출하고 끝나는 기능", "여러 회사의 모델을 바꿔 가며 쓰는 기능"],
         ["모델에 보내는 메시지를 모두 직접 정할 때", "승인을 기다렸다가 이어서 실행해야 할 때"],
         ["설치할 패키지를 줄여야 할 때", "팀에 LangChain으로 만든 코드가 이미 있을 때"]]
o.append(table(96, 210, 1728, [("직접 만들기", 864), ("프레임워크 쓰기", 864)], rows_, fs=34, rowh=160, head_color=INK, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 160) + 50, "한 서비스 안에서도 기능마다 다르게 골라도 돼요.", 2))
d.save("when", o, "기능마다 어느 쪽이 나은지 정해 봐요. 리뷰를 한 줄로 요약하는 기능은 모델을 한 번 호출하면 끝나니 ollama.chat을 직접 쓰는 편이 간단해요. 모델에 보내는 메시지를 하나하나 정해야 하거나 패키지를 적게 써야 할 때도 직접 만들어요. 반대로 환불 승인을 하루 넘게 기다렸다가 이어서 처리하려면 상태를 저장해야 해요. 이런 기능은 LangGraph에 이미 있어요. 팀에 LangChain으로 만든 코드가 이미 있다면 같은 방식을 따르는 편이 관리하기 쉬워요.", part=("p7", "선택과 버전 고정"))

o = d.page("pin", "7. 선택과 버전 고정", "버전을 적어 설치하고 uv.lock도 저장해요")
c = Code(96, 200, 1728, 'uv add ollama "langchain==1.7.0" "langchain-ollama==1.2.0"', title="설치", lang="sh", fs=34, lh=1.7, sid="pin")
o.append(c.html())
o.append(c.mark(1, 0, '"langchain==1.7.0"', MSG))
o.append(c.mark(1, 0, '"langchain-ollama==1.2.0"', MSG))
t = Term(96, 200 + c.h + 40, 1728, [("dim", "# importlib.metadata.version()")] + out_rows(O("158-10")), fs=40, lh=1.7, title="설치된 버전", sid="pin")
o.append(t.html())
o.append(t.mark(2, t.find("langchain-core"), "1.9.8", NODE))
o.append(t.mark(2, t.find("langgraph"), "1.3.6", NODE))
o.append(t.tag(2, t.find("langgraph"), "적지 않아도 함께 설치돼요", NODE, size=32))
o.append(caption(200 + c.h + 40 + t.h + 40, "uv.lock에는 함께 설치된 패키지의 버전도 적혀요. 저장소에 같이 넣어요.", 3))
d.save("pin", o, "등호 두 개로 버전을 적으면 그 패키지는 나중에 설치해도 같은 버전이 와요. 우리는 langchain과 langchain-ollama만 적었어요. 함께 설치되는 langchain-core는 2026년 12월 21일에는 1.9.5였는데, 2027년 1월 2일에는 같은 명령으로 1.9.8이 설치됐어요. 이런 패키지까지 똑같이 맞추려면 uv.lock을 저장소에 넣고, 서버에서는 uv sync --locked로 설치해요. 버전을 올릴 때는 한 패키지씩 올리고 평가 질문을 다시 실행해서 답이 달라졌는지 봐요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ModuleNotFoundError: No module named 'langchain.chains'", "1.0 이전의 예제예요", "create_agent로 다시 만들어요. 옛 코드는 langchain-classic"],
           ["ImportError: cannot import name 'AgentExecutor'", "1.0에서 다른 패키지로 옮겨졌어요", "create_agent로 다시 만들어요"],
           ["ImportError: Initializing ChatAnthropic requires the langchain-anthropic package", "그 회사의 패키지가 없어요", "uv add langchain-anthropic"],
           ["httpx.ConnectError: [Errno 111] Connection refused", "Ollama가 꺼져 있어요", "Ollama 앱을 켜거나 ollama serve 실행"],
           ["모델을 몇 번 호출했는지 모르겠어요", "반복문이 create_agent 안에 있어요", "stream_mode=\"updates\"나 콜백으로 출력해요"]],
          "위의 네 줄은 실제 오류 메시지예요. 앞의 두 개는 옛 예제를 붙여 넣었을 때, 세 번째는 모델 회사를 바꿨을 때 나와요. 네 번째가 나오면 Ollama가 켜져 있는지 확인하세요. 맥에서는 111 대신 61이 나와요. 마지막 줄은 오류가 나지 않지만, 답이 느리거나 요금이 많이 나왔을 때 호출 횟수부터 확인하세요.", fs=25, rowh=120)
d.recap([("모델 만들기", "init_chat_model", 'init_chat_model("ollama:모델", temperature=0)', SLATE),
         ("도구를 쓰는 에이전트 만들기", "create_agent", "create_agent(model, tools=[함수, …])", NODE),
         ("질문하고 대화 받기", "invoke", 'agent.invoke({"messages": [...]})', MSG),
         ("실행된 순서 보기", "stream", 'agent.stream(..., stream_mode="updates")', NODE),
         ("모델 호출 횟수 세기", "콜백", "on_chat_model_start", SET),
         ("옛 예제 알아보기", "import 줄", "langchain.chains, AgentExecutor", ERR)],
        "메시지 객체, 프롬프트 템플릿, 구조화 출력을 하나씩 써 보고, 모델 이름을 환경 변수로 바꿔요.",
        "왼쪽에서 하고 싶은 일을 찾고 오른쪽 코드를 보세요. 모델과 도구를 create_agent에 넘기고 invoke로 질문하는 것이 기본이에요. 답이 이상하거나 느리면 stream의 updates로 어떤 순서로 실행됐는지 봐요. 인터넷 예제에서 아래 이름이 보이면 1.0 이전 코드예요. 다음 강의에서는 create_agent를 잠시 내려놓고, 모델과 메시지, 프롬프트 템플릿을 하나씩 써 봐요.")
d.cheatsheet("LangChain 코드와 이름",
             ("코드", NODE, [("init_chat_model(\"ollama:…\")", "회사와 이름으로 모델 만들기"), ("create_agent(model, tools=)", "도구를 쓰는 에이전트 만들기"),
                            ("agent.invoke({\"messages\"})", "질문하고 대화 전체 받기"), ("message.type", "human, ai, tool, system"),
                            ("stream_mode=\"updates\"", "노드가 끝날 때마다 결과 받기"), ("uv add \"langchain==1.7.0\"", "버전을 적어 설치하기")]),
             ("이름", MSG, [("LangChain", "모델, 메시지, 도구, create_agent (2~4강)"), ("LangGraph", "노드와 엣지로 실행 순서 만들기 (5~6강)"), ("LangSmith", "실행 기록과 평가 (7강)"),
                          ("langchain-ollama", "Ollama 연결 패키지"), ("langchain-classic", "1.0 이전의 체인과 AgentExecutor"), ("docs.langchain.com", "지금 버전을 확인할 공식 문서")]),
             "왼쪽은 오늘 쓴 코드이고 오른쪽은 처음 나온 이름이에요. langchain으로 시작하는 이름이 많으니 맡은 일과 함께 기억해 두세요. 실습할 때는 왼쪽 코드를 위에서부터 차례로 쓰면 돼요. 예제마다 설명이 다르면 오른쪽 맨 아래의 공식 문서를 확인하세요.", kw=(420, 330))

PARTS = [("Lightbulb", Q, "들어가기", "raw", "bigpic"), ("Code", MSG, "두 코드 비교하기", "run_agent", "agent_call"), ("Tool", TOOL, "create_agent가 하는 일", "schema", "swap"),
         ("Search", SET, "코드에 보이지 않는 것", "calls", "deep_error"), ("Link", NODE, "이름이 비슷한 세 가지", "map", "deps"), ("Warning", ERR, "1.0에서 바뀐 것", "old", "spot_old"),
         ("Star", A, "선택과 버전 고정", "when", "pin")]
WANT = ["cover", "toc", "raw", "two_codes", "bigpic", "run_agent", "msg_types", "init", "agent_call", "schema", "loop_inside", "graph", "swap",
        "calls", "limits", "deep_error", "map", "deps", "old", "moved", "spot_old", "when", "pin", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 직접 만든 반복문과 LangChain 코드를 나란히 봐요. 2파트에서 두 코드의 결과를 비교하고, 3파트에서는 create_agent가 도구 설명을 만들고 모델과 도구를 반복해서 실행하는 순서를 봐요. 4파트에서는 호출 횟수와 멈추는 기준처럼 코드에 보이지 않는 내용을 확인해요. 그다음 LangChain, LangGraph, LangSmith를 구분하고, 1.0 이전 예제를 알아보는 방법을 배워요. 마지막에는 언제 직접 만들지 정하고 버전을 고정해요.")
