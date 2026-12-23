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
package versions) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-core 1.9.5,
langchain-ollama 1.2.0 and langgraph 1.3.5. Code cards are the real files in src/ (some show only the lines named).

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
RUNN = " 출력은 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-ollama 1.2.0으로 실제로 받은 결과예요."
NORUN = " 모델을 부르지 않는 출력이라 langchain 1.7.0과 langchain-ollama 1.2.0이면 누구나 같게 나와요."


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
d.cover(["왜 프레임워크를", "쓰나요"], ["직접 짠 도구 루프를", "create_agent 한 줄로 옮겨요"], art,
        "앞의 세 과목에서 모델 부르기, RAG, 도구 호출 루프를 모두 손으로 짰어요. 오늘은 같은 일을 LangChain으로 옮겨 봐요. 오른쪽 그림은 오늘 만들 에이전트의 실제 모양이에요. model 칸이 모델을 부르고, 도구를 골랐으면 tools 칸으로 갔다가 다시 model로 돌아와요. 도구 호출과 MCP 1강에서 for 문으로 짠 루프가 이 두 칸이에요. 프레임워크가 무엇을 대신해 주고 무엇을 가리는지 오늘 둘 다 봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("raw", "1. 들어가기", "도구 호출과 MCP 1강에서 짠 루프를 다시 돌려요")
c = Code(96, 200, 1728, src("raw_loop.py", 10, 25), title="raw_loop.py", lang="py", fs=20, sid="raw")
o.append(c.html())
o.append(c.tag(1, c.find("for step in"), "모델을 부르고 도구를 돌리는 루프", NODE))
o.append(c.tag(2, c.find("if not response"), "도구를 안 골랐으면 끝", A))
o.append(c.tag(3, c.find('"role": "tool"'), "도구 결과를 메시지로 쌓아요", TOOL))
t = Term(96, 200 + c.h + 30, 1728, [("cmd", "uv run raw_loop.py")] + out_rows(O("158-01"), "ai"), fs=26, title="터미널", sid="raw")
o.append(t.html())
o.append(t.mark(4, 1, O("158-01"), A))
d.save("raw", o, "도구 호출과 MCP 1강에서 짠 루프를 그대로 가져왔어요. 질문을 메시지 리스트에 넣고, 모델을 부르고, 모델이 도구를 골랐으면 그 함수를 실행해 결과를 tool 메시지로 쌓아요. 도구를 고르지 않으면 그 답이 최종 답이에요. 도구는 cafe_tools.py의 get_price와 get_hours 두 개고, 이것도 1강과 같은 파일이에요. 토요일 영업시간과 레몬 에이드 가격을 물었더니 두 도구를 써서 맞게 답했어요. 오늘은 이 25줄짜리 파일을 LangChain으로 옮겨 봐요. 화면은 run 함수부터 끝까지만 보여 줬어요." + RUNN, part=("p1", "들어가기"))

o = d.page("two_codes", "1. 들어가기", f"같은 일을 LangChain으로 짜면 {nlines('lc_agent.py')}줄이에요")
c = Code(96, 200, 1728, src("lc_agent.py"), title="lc_agent.py", lang="py", fs=21, sid="two_codes")
o.append(c.html())
o.append(c.mark(1, c.find("create_agent(model"), "create_agent(model, tools=[get_price, get_hours])", NODE))
by = 200 + c.h + 60
n_raw, n_lc = nlines("raw_loop.py"), nlines("lc_agent.py")
o.append(bar(560, by, n_raw * 40, 50, GRAY, 2, value=f"{n_raw}줄"))
o.append(bar(560, by + 80, n_lc * 40, 50, NODE, 2, value=f"{n_lc}줄"))
for k, txt in enumerate(("직접 짠 루프 raw_loop.py", "LangChain lc_agent.py")):
    o.append(p(f"position:absolute;left:96px;top:{by + k * 80 + 25 - 19:.0f}px;width:440px;text-align:right;font-size:26px;font-weight:700;line-height:1.45;color:{INK};white-space:nowrap", txt))
o.append(why("루프와 메시지 모양을 매번 다시 짜지 않고 모델과 도구만 갈아 끼워요", 3))
d.save("two_codes", o, "같은 일을 LangChain으로 짠 파일이에요. 모델을 만들고, create_agent에 모델과 도구 함수 두 개를 주고, invoke로 질문을 넣어요. 루프도, 도구 이름으로 함수를 찾는 표도, tool 메시지를 만드는 줄도 없어요. 칠한 create_agent 한 줄이 그 일을 모두 해요. 파일 길이는 25줄에서 11줄이 됐어요. 그런데 줄 수보다 중요한 것은 바뀌는 부분만 남았다는 점이에요. 모델과 도구가 바뀌어도 이 모양은 그대로예요. 줄 수는 빈 줄까지 센 파일 전체 줄 수예요.")

o = d.page("bigpic", "1. 들어가기", "프레임워크는 일을 대신해 주는 만큼 안을 가려요")
o.append(chip(96, 470, "질문", Q, fill=True, mono=False, fs=32, attrs=rise(1)))
o.append(arrow(210, 501, 600, 501, Q, 1))
o.append(f'<div{rise(1)} id="blackbox" style="position:absolute;left:610px;top:400px;width:700px;height:200px;box-sizing:border-box;border-radius:20px;background:{INK};'
         f'display:flex;align-items:center;justify-content:center"><p style="font-family:{MONO};font-size:44px;font-weight:700;color:#7EE787">create_agent</p></div>')
o.append(arrow(1320, 501, 1742, 501, A, 1))
o.append(chip(1757, 470, "답", A, fill=True, mono=False, fs=32, attrs=rise(1)))
for k, (txt, prt) in enumerate((("메시지 모양", "2파트"), ("도구 설명 만들기", "3파트"), ("루프", "3파트"), ("모델 바꾸기", "3파트"))):
    x = 96 + k * 440
    o.append(f'<div{rise(2)}{DELAY(k * 80)} style="position:absolute;left:{x}px;top:230px;width:408px;height:110px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:3px solid {NODE};'
             f'display:flex;flex-direction:column;align-items:center;justify-content:center">'
             + p(f"font-size:30px;font-weight:700;color:{NODE};white-space:nowrap", e(txt)) + p(f"font-size:22px;color:{GRAY}", prt) + '</div>')
o.append(p(f"position:absolute;left:96px;top:180px;font-size:26px;font-weight:700;color:{NODE}", "대신해 주는 것", fade(2)))
for k, (txt, prt) in enumerate((("모델에게 간 글", "4파트"), ("모델을 부른 횟수", "4파트"), ("멈추는 조건", "4파트, 4강"))):
    x = 96 + k * 586
    o.append(f'<div{rise(3)}{DELAY(k * 80)} style="position:absolute;left:{x}px;top:720px;width:556px;height:110px;box-sizing:border-box;border-radius:14px;border:3px dashed {GRAY};'
             f'display:flex;flex-direction:column;align-items:center;justify-content:center">'
             + p(f"font-size:30px;font-weight:700;color:{SUB};white-space:nowrap", e(txt)) + p(f"font-size:22px;color:{GRAY}", prt) + '</div>')
o.append(p(f"position:absolute;left:96px;top:672px;font-size:26px;font-weight:700;color:{GRAY}", "가려지는 것", fade(3)))
o.append(caption(890, "그래서 앞의 세 과목에서 먼저 손으로 짰어요. 안에서 무슨 일이 일어나는지 알아야 이상할 때 어디를 볼지 알아요.", 4))
d.save("bigpic", o, "오늘의 큰 그림이에요. 질문을 넣으면 create_agent가 답을 내요. 위 네 가지는 프레임워크가 대신해 주는 일이에요. 메시지 모양을 맞추고, 함수에서 도구 설명을 만들고, 루프를 돌리고, 모델 회사를 바꾸는 일이에요. 아래 세 가지는 그 대가로 안 보이게 된 것이에요. 모델에게 어떤 글이 갔는지, 모델을 몇 번 불렀는지, 언제 멈추는지가 우리 코드에 없어요. 회색 글씨는 오늘 몇 파트에서 그 칸을 직접 열어 보는지예요. 가운데 상자를 검게 칠한 것도 그래서예요.")

# =====================================================================================================================
# part 2: 같은 일, 두 코드
# =====================================================================================================================
o = d.page("run_agent", "2. 같은 일, 두 코드", "답은 같고, 대화 전체가 같이 돌아와요")
rows = [("cmd", "uv run lc_agent.py")] + out_rows(O("158-02"))
RFS = 26  # the long [ai] row must not break inside a tool name
t1 = Term(96, 200, 1728, rows, fs=RFS, title="터미널 · LangChain", sid="run_agent")
o.append(t1.html())
o.append(t1.mark(1, 1, "[human]", Q))
o.append(t1.rows_band(2, t1.find("[ai] [{"), t1.find("[tool] 레몬") , TOOL, 0.22))
last = len(t1.rows) - 1
o.append(t1.mark(3, last, t1.rows[last][1], A))
t2 = Term(96, 200 + t1.h + 40, 1728, [("cmd", "uv run raw_loop.py")] + out_rows(O("158-01"), "ai"), fs=RFS, title="터미널 · 직접 짠 루프", sid="run_agent")
o.append(f'<div{rise(4)}>' + t2.html() + '</div>')
o.append(t2.mark(4, 1, O("158-01"), A))
o.append(caption(200 + t1.h + 40 + t2.h + 40, "같은 모델, 같은 도구, 같은 루프라서 마지막 줄이 글자까지 같아요.", 4))
d.save("run_agent", o, "lc_agent.py를 실행하면 result의 messages를 한 줄씩 찍어요. 첫 줄은 우리가 넣은 질문이에요. 둘째 줄은 모델의 첫 답인데 글 대신 get_hours와 get_price 도구 호출 두 개가 들어 있어요. 이어서 두 도구의 결과가 tool 메시지로 들어왔고, 마지막 줄이 모델의 최종 답이에요. 아래 직접 짠 루프의 답과 글자까지 같아요. temperature 0, seed 7로 같은 모델에 같은 메시지를 보냈으니까요. 도구 호출에 붙은 긴 id는 어느 결과가 어느 호출의 것인지 짝을 맞추는 번호예요." + RUNN, part=("p2", "같은 일, 두 코드"))

o = d.page("msg_types", "2. 같은 일, 두 코드", "메시지 네 종류는 직접 짠 루프의 role과 짝이 맞아요")
rows_ = [['{"role": "system", ...}', "SystemMessage", "system", "규칙 (4강의 system_prompt)"],
         ['{"role": "user", ...}', "HumanMessage", "human", "사람이 보낸 질문"],
         ["response.message", "AIMessage", "ai", "모델의 답, 도구 호출도 여기"],
         ['{"role": "tool", ...}', "ToolMessage", "tool", "도구를 실행한 결과"]]
cols = {(0, 2): MSG, (1, 2): Q, (2, 2): A, (3, 2): TOOL}
o.append(table(96, 210, 1728, [("직접 짠 루프", 500), ("LangChain 메시지", 400), ("type", 220), ("무엇", 608)], rows_, fs=30, rowh=110, colors=cols, mono_cols=(0, 1, 2), attrs=STAGGER(1, 90)))
ty = 210 + table_h(rows_, 110)
o.append(spot(2, 96, 210 + 98 + 110, 1728, 110))
o.append(spot(3, 96, 210 + 98 + 220, 1728, 110))
o.append(spot_off(4))
o.append(caption(ty + 50, "LangChain은 dict 대신 메시지 객체를 써요. 그래서 모델 회사가 바뀌어도 메시지 모양은 그대로예요.", 4))
d.save("msg_types", o, "직접 짠 루프에서는 메시지를 dict로 만들었어요. role이 user면 사람, tool이면 도구 결과였어요. LangChain은 같은 것을 메시지 객체로 만들어요. 앞 장에서 찍은 대괄호 안의 이름이 각 객체의 type 값이에요. user는 human으로 이름이 바뀌어서 처음에 헷갈려요. 모델의 답은 AIMessage이고, 도구 호출도 이 메시지의 tool_calls 칸에 들어와요. system은 오늘은 쓰지 않았고 4강에서 system_prompt로 넣어요. 메시지 객체는 2강에서 직접 만들어 봐요.")

o = d.page("init", "2. 같은 일, 두 코드", "init_chat_model은 회사와 모델 이름을 글자 하나로 받아요")
LINE_ = src("lc_agent.py", 6, 6)
c = Code(96, 210, 1728, LINE_, title="lc_agent.py", lang="py", fs=30, sid="init")
o.append(c.html())
PARTS_ = [("ollama", "회사, langchain-ollama 패키지가 맡아요", SLATE), ("qwen3:4b-instruct-2507-q4_K_M", "Ollama에 받아 둔 모델 이름", A),
          ("temperature=0", "늘 1등 후보 (LLM API와 프롬프팅 1강)", SET), ("seed=7", "무작위로 고를 때의 출발 번호", SET)]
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
d.save("init", o, "init_chat_model은 모델을 만드는 함수예요. 첫 인자 글자에서 콜론 앞이 회사, 뒤가 모델 이름이에요. ollama라고 적으면 langchain-ollama 패키지의 ChatOllama 객체를 만들어 줘요. 아래 터미널이 실제로 만들어진 객체의 종류예요. temperature와 seed는 LLM API와 프롬프팅 1강에서 본 그 값이에요. 이 설정을 모든 회사가 받지는 않아요. 다른 회사 모델로 바꿀 때 이 줄에서 무엇을 고치는지는 3파트에서 봐요." + NORUN)

o = d.page("agent_call", "2. 같은 일, 두 코드", "create_agent에 모델과 도구를 주고 messages로 물어요")
c = Code(96, 200, 1728, src("lc_agent.py", 7, 11), title="lc_agent.py", lang="py", fs=24, lh=2.0, sid="agent_call")
o.append(c.html())
o.append(c.tag(1, 0, "함수를 그대로 도구로 넘겨요", TOOL))
o.append(c.mark(2, 2, '{"messages": [', MSG))
o.append(c.mark(3, 3, 'result["messages"]', MSG))
o.append(c.tag(4, 4, "human, ai, tool", MSG))
ny = 200 + c.h + 80
o.append(nbox(96, ny, 520, 230, '{"messages": [질문]}', MSG, "넣는 것", order=2, fs=34))
o.append(arrow(624, ny + 115, 760, ny + 115, NODE, 2))
o.append(nbox(768, ny, 380, 230, "agent", NODE, "그래프", order=2, fs=44))
o.append(arrow(1156, ny + 115, 1292, ny + 115, NODE, 3))
o.append(nbox(1300, ny, 524, 230, '{"messages": [대화 전체]}', MSG, "받는 것", order=3, fs=32))
d.save("agent_call", o, "create_agent에는 모델과 도구 리스트를 줘요. 도구는 1강에서 쓴 파이썬 함수를 그대로 넘겨요. 실행은 invoke로 하고, 넣는 것도 받는 것도 messages 칸 하나가 든 dict예요. 넣을 때는 질문 하나를 넣고, 받을 때는 도구 호출과 도구 결과까지 쌓인 대화 전체를 받아요. 그래서 최종 답은 result의 messages 마지막 칸에 있어요. 이 dict가 5강에서 배울 그래프의 상태예요. 메시지를 dict로 적었는데 LangChain이 메시지 객체로 바꿔 줬어요.")

# =====================================================================================================================
# part 3: 대신해 주는 것
# =====================================================================================================================
o = d.page("schema", "3. 대신해 주는 것", "함수의 docstring이 모델이 읽는 도구 설명이 돼요")
c = Code(96, 200, 820, src("cafe_tools.py", 5, 13), title="cafe_tools.py", lang="py", fs=22, lh=1.9, sid="schema")
o.append(c.html())
rows = [("py", "convert_to_openai_tool(get_price)")] + out_rows(O("158-04"), "json")
t = Term(956, 200, 868, rows, fs=19, title="파이썬", sid="schema")
o.append(t.html())
o.append(c.mark(1, 0, "get_price", TOOL))
o.append(t.mark(1, t.find('"name"'), '"get_price"', TOOL))
o.append(c.mark(2, 1, "메뉴 이름을 받아 가격을 알려 줘요.", TOOL))
o.append(t.mark(2, t.find('"description": "메뉴 이름을'), '"메뉴 이름을 받아 가격을 알려 줘요."', TOOL))
o.append(c.mark(3, 4, "menu: 메뉴 이름. 아메리카노, 라떼, 레몬 에이드 중 하나예요.", MSG))
o.append(t.mark(3, t.find('"description": "메뉴 이름.'), '"메뉴 이름. 아메리카노, 라떼, 레몬 에이드 중 하나예요."', MSG))
o.append(c.mark(4, 0, "str", SET))
o.append(t.mark(4, t.find('"type": "string"'), '"string"', SET))
o.append(caption(200 + max(c.h, t.h) + 40, "docstring을 대충 쓰면 모델이 읽는 설명도 대충이 돼요. 도구를 잘 고르게 하려면 여기를 다듬어요.", 5))
d.save("schema", o, "create_agent에 함수를 넘기면 LangChain이 함수 이름, docstring, 타입 힌트로 도구 설명 JSON을 만들어요. 오른쪽은 그 일을 하는 함수를 직접 불러 본 결과예요. 같은 색끼리 짝이에요. 함수 이름이 name, docstring 첫 줄이 description, Args 아래 줄이 인자 menu의 설명, str 타입 힌트가 string이 됐어요. 도구 호출과 MCP 1강에서 ollama 패키지도 같은 일을 했으니 새로운 마법은 아니에요. 대신 모델은 이 JSON만 보고 도구를 고르니까, 설명 글이 곧 프롬프트예요. 메뉴 이름 셋을 적어 둔 것도 모델이 엉뚱한 이름을 넣지 않게 하려는 거예요." + NORUN, part=("p3", "대신해 주는 것"))

o = d.page("loop_inside", "3. 대신해 주는 것", "루프는 이제 create_agent 안에서 돌아요")
c = Code(96, 200, 1728, src("raw_loop.py", 12, 21), title="raw_loop.py · 우리가 짠 루프", lang="py", fs=23, sid="loop_inside")
o.append(c.html())
t = Term(96, 200 + c.h + 30, 1728, out_rows(O("158-05")), fs=25, title='stream_mode="updates"', sid="loop_inside")
o.append(t.html())
o.append(c.band(1, 1, 3, A, 0.30))
o.append(t.rows_band(1, 0, 0, A, 0.30))
o.append(c.band(2, 6, 9, TOOL, 0.30))
o.append(t.rows_band(2, 1, 2, TOOL, 0.30))
o.append(t.rows_band(3, 3, 3, A, 0.30))
o.append(t.tag(3, 3, "두 번째 바퀴", A))
o.append(caption(200 + c.h + 30 + t.h + 26, "칸 이름 model과 tools가 우리 루프의 모델 부르기와 도구 실행이에요. 바퀴 수만큼 줄이 늘어요.", 4))
d.save("loop_inside", o, "agent.stream에 stream_mode를 updates로 주면 에이전트 안에서 칸 하나가 끝날 때마다 그 칸 이름과 새로 생긴 메시지를 알려 줘요. 아래가 실제로 받은 순서예요. model 칸이 ai 메시지를 만들고, tools 칸이 tool 메시지를 두 번 만들고, 다시 model 칸이 최종 ai 메시지를 만들었어요. 위의 우리 루프와 같은 색끼리 같은 일이에요. for 문 대신 이 칸들이 바퀴를 돌아요. 도구 두 개는 한 바퀴 안에서 같이 실행돼서 tools 줄이 둘이에요. 아래 줄 모양은 gen_slides_extra.py가 칸 이름과 메시지 종류만 골라 찍은 거예요." + RUNN)

o = d.page("graph", "3. 대신해 주는 것", "create_agent는 칸 두 개짜리 그래프를 만들어요")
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
o.append(nbox(MX, BY, BW, BH, "model", NODE, "모델 부르기", order=1, fs=46))
o.append(nbox(TX, BY, BW, BH, "tools", NODE, "도구 실행", order=2, fs=46))
o.append(arrow(MX + BW + 10, BY + 65, TX - 10, BY + 65, TOOL, 2, dash=True))
o.append(arrow(TX - 10, BY + 115, MX + BW + 10, BY + 115, A, 3))
o.append(mid(GC, BY + 32, "tool_calls가 있으면", TOOL, 2, 24))
o.append(mid(GC, BY + 150, "결과를 들고 다시", A, 3, 24))
o.append(arrow(CX, BY + BH + 10, CX, 750, GRAY, 4, dash=True))
o.append(mid(CX, 784, "__end__", GRAY, 4, 32, True))
o.append(tag(CX + 30, 670, "tool_calls가 없으면", GRAY, 4, size=28))
o.append(caption(870, "점선이 조건 길이에요. 모델의 답을 보고 어디로 갈지 정해요. 이 그림을 5강에서 직접 그려요.", 5))
d.save("graph", o, "에이전트가 어떤 모양인지 get_graph로 꺼내 봤어요. 칸은 model과 tools 두 개, 그리고 시작과 끝 표시예요. 시작하면 model로 가요. model에서 나가는 길은 조건 길이라, 모델 답에 tool_calls가 있으면 tools로, 없으면 끝으로 가요. tools를 마치면 결과를 들고 다시 model로 와요. tools에서 나가는 길에도 조건이 찍힌 것은 도구가 바로 끝내라고 할 때를 위한 판단이 들어 있어서인데, 지금은 갈 곳이 model 하나뿐이에요. 이렇게 칸과 길로 흐름을 그리는 도구가 LangGraph이고, create_agent는 LangGraph로 만든 그래프를 돌려줘요." + NORUN)

o = d.page("swap", "3. 대신해 주는 것", "모델 회사를 바꿀 때는 회사 글자, 패키지, 설정을 고쳐요")
SW = 'model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)\nmodel = init_chat_model("anthropic:claude-sonnet-4-6", temperature=0)'
c = Code(96, 200, 1728, SW, title="바꾼 줄", lang="py", fs=30, lh=1.7, sid="swap")
o.append(c.html())
o.append(c.mark(1, 0, "ollama", SLATE))
o.append(c.mark(1, 1, "anthropic", SLATE))
sx, sy, sww, sh = c.word(0, "seed=7")
o.append(underline(4, sx - 4, sx + sww + 4, sy + sh / 2, lt(ERR), 5))
t = Term(96, 200 + c.h + 40, 1728, [("py", "init_chat_model('anthropic:claude-sonnet-4-6')")] + out_rows(O("158-08")), fs=28, lh=1.6, title="파이썬 · langchain-anthropic을 넣기 전", sid="swap")
o.append(t.html())
o.append(t.box(2, 1, "requires the langchain-anthropic package", ERR))
fx = Code(96, 200 + c.h + 40 + t.h + 40, 1728, "uv add langchain-anthropic", title="고치기", lang="sh", fs=30, lh=1.7, sid="swap")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(caption(200 + c.h + 40 + t.h + 40 + fx.h + 40, "seed는 Anthropic이 안 받는 설정이라 지워요. 남기면 모델을 부를 때 TypeError로 멈춰요.", 4))
d.save("swap", o, "모델 회사를 바꿀 때 고칠 곳은 세 군데예요. 첫째, init_chat_model의 글자에서 콜론 앞 회사와 그 뒤 모델 이름을 바꿔요. 둘째, 그 회사 연결 패키지를 넣어요. langchain-anthropic을 넣기 전에 부르면 이 ImportError가 나고, 무엇을 설치할지 메시지가 알려 줘요. pip 대신 우리는 uv add로 넣어요. 셋째, 그 회사가 안 받는 설정을 빼요. Anthropic은 seed를 안 받아서, 남겨 두면 모델을 부르는 순간 TypeError로 멈춰요. OpenAI의 gpt-6.1-terra와 gpt-6-luna도 도구를 같이 주면 seed 때문에 멈춰요. temperature를 안 받는 새 모델도 있으니 그 회사 문서를 봐요. 메시지, 도구, create_agent, invoke 줄은 그대로예요. 실제로 부르려면 그 회사의 API 키도 필요한데, 이 과목에서는 키를 받지 않고 Ollama로만 실습해요. 바꾼 줄은 비교하려고 적은 예시이고, 오류는 실제로 받은 메시지예요." + NORUN)

# =====================================================================================================================
# part 4: 가려지는 것
# =====================================================================================================================
CB = '''class Calls(BaseCallbackHandler):
    def __init__(self):
        self.lines = []

    def on_chat_model_start(self, serialized, messages, **kwargs):
        types = ", ".join(m.type for m in messages[0])
        self.lines.append(f"모델 호출 {len(self.lines) + 1}: [{types}]")'''
o = d.page("calls", "4. 가려지는 것", "invoke는 한 번인데 모델은 두 번 불렸어요")
c = Code(96, 200, 1728, CB, title="gen_slides_extra.py · 모델을 부를 때마다 찍기", lang="py", fs=25, sid="calls")
o.append(c.html())
o.append(c.mark(1, 4, "on_chat_model_start", SET))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("158-06")), fs=36, title="터미널", sid="calls")
o.append(t.html())
o.append(t.mark(2, 0, "[human]", Q))
o.append(t.mark(3, 1, "ai, tool, tool", TOOL))
o.append(caption(200 + c.h + 40 + t.h + 40, "루프를 한 바퀴 돌 때마다 모델을 한 번 불러요. 호출 수가 곧 시간이고, 클라우드 모델이면 요금이에요.", 4))
d.save("calls", o, "우리 코드에는 invoke가 한 번뿐이라 모델을 몇 번 불렀는지 안 보여요. 그래서 모델을 부르기 직전에 불리는 콜백 on_chat_model_start를 달았어요. 콜백은 LangChain이 일을 할 때마다 불러 주는 함수예요. 찍어 보니 두 번이에요. 두 번째에는 질문, 모델의 도구 호출, 도구 결과 둘을 보냈어요. 첫 호출에 system 메시지가 없는 것은 system_prompt를 안 줬기 때문이에요. 7강의 LangSmith는 이런 기록을 자동으로 모아 줘요." + RUNN, part=("p4", "가려지는 것"))

o = d.page("limits", "4. 가려지는 것", "언제 멈출지와 없는 도구 처리가 코드에서 안 보여요")
c1 = Code(96, 200, 1728, src("raw_loop.py", 10, 22), title="raw_loop.py", lang="py", fs=19, sid="limits")
o.append(c1.html())
o.append(c1.mark(1, 0, "max_steps: int = 5", SET))
o.append(c1.mark(1, 12, '"도구를 너무 많이 불러서 멈췄어요."', SET))
o.append(c1.mark(2, 10, 'if name in TOOLS else f"{name}이라는 도구는 없어요."', ERR))
c2 = Code(96, 200 + c1.h + 40, 1728, src("lc_agent.py", 7, 7), title="lc_agent.py", lang="py", fs=26, sid="limits")
o.append(f'<div{rise(3)}>' + c2.html() + '</div>')
o.append(c2.tag(3, 0, "이 줄 어디에도 없어요", SET))
o.append(caption(200 + c1.h + 40 + c2.h + 40, "기본값은 프레임워크 안에 있어요. 4강에서 미들웨어로 횟수 제한을 우리 코드에 다시 적어요.", 4))
d.save("limits", o, "직접 짠 루프에는 우리가 정한 규칙이 두 개 있었어요. 다섯 바퀴를 넘으면 멈추고 정해 둔 문장을 돌려줘요. 모델이 없는 도구 이름을 대면 없다고 알려 줘요. create_agent 줄에는 이런 규칙이 하나도 안 보여요. 없어진 게 아니라 기본값이 프레임워크 안에 숨어 있어요. langchain 1.7.0은 칸을 합쳐 9,999번 지나야 GraphRecursionError로 멈춰요. 작은 모델이 같은 도구만 계속 고르면 모델을 5,000번 부른 뒤예요. 없는 도구를 고르면 멈추지 않고, 쓸 수 있는 도구 이름을 적은 오류 글을 모델에게 돌려줘요. 4강에서 ToolCallLimitMiddleware와 ModelCallLimitMiddleware로 이 숫자를 우리 코드에 직접 적어요.")

o = d.page("deep_error", "4. 가려지는 것", "오류가 나면 Traceback이 프레임워크 안쪽을 지나와요")
rows = [("py", "init_chat_model('ollama:qwen3:4b-instruct-2507-q4_K_M', base_url='http://localhost:11999').invoke('안녕')")] + out_rows(O("158-12"))
t = Term(96, 196, 1728, rows, fs=19, title="파이썬 · Ollama가 없는 포트", sid="deep_error")
o.append(t.html())
i_us = t.find("<string>")
i_core = t.find("langchain_core")
i_oll = t.find("langchain_ollama")
i_http = t.find("httpx/_client.py")
o.append(t.rows_band(1, i_us, i_us, Q, 0.32))
o.append(t.tag(1, i_us, "우리 코드는 이 한 줄", Q, size=22))
o.append(t.rows_band(2, i_core, i_core + 3, MSG, 0.22))
o.append(t.tag(2, i_core + 1, "langchain_core", MSG, size=22))
o.append(t.rows_band(2, i_oll, i_oll + 3, MSG, 0.14))
o.append(t.tag(2, i_oll + 1, "langchain_ollama", MSG, size=22))
o.append(t.rows_band(3, i_http, i_http + 4, GRAY, 0.20))
o.append(t.box(4, len(t.rows) - 1, "httpx.ConnectError: [Errno 111] Connection refused", ERR))
o.append(caption(196 + t.h + 18, "맨 아래 줄부터 읽어요. Connection refused는 Ollama 서버가 꺼졌다는 뜻이에요.", 4))
o.append(p(f"position:absolute;left:96px;top:{196 + t.h + 74}px;width:1728px;font-size:28px;color:{GRAY}", "에이전트로 부르면 그 아래에 During task with name …이 한 줄 더 붙어요. 바로 윗줄을 읽어요."))
d.save("deep_error", o, "Ollama가 없는 포트로 부르면 이런 Traceback이 나와요. 우리 코드는 맨 위 한 줄이고, 그 아래로 langchain_core 네 줄, langchain_ollama 네 줄, ollama 패키지, httpx를 지나 맨 아래 오류에 닿아요. 직접 짠 raw_loop.py라면 ollama 패키지가 Failed to connect to Ollama라는 말로 바꿔서 짧게 알려 줘요. LangChain을 거치면 그 말이 안 나오고 안쪽 httpx의 오류가 그대로 올라와요. 그래도 읽는 법은 같아요. 맨 아래 줄을 먼저 봐요. lc_agent.py처럼 에이전트로 부르면 그 아래에 During task with name 'model'로 시작하는 줄이 하나 더 붙어요. LangGraph가 어느 칸에서 났는지 적어 준 메모라서, 바로 윗줄을 읽으면 돼요. httpx.ConnectError와 Connection refused면 LLM API와 프롬프팅 1강처럼 Ollama를 켜요. 앞의 번호는 맥에서 61, 리눅스에서 111이에요. 화면은 마지막 Traceback 칸만 남기고, 파일 경로 앞부분과 코드 줄은 줄였어요." + NORUN)

# =====================================================================================================================
# part 5: 세 도구의 지도
# =====================================================================================================================
o = d.page("map", "5. 세 도구의 지도", "LangChain은 부품, LangGraph는 흐름, LangSmith는 기록이에요")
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
         + p("font-size:32px;color:#FFFFFF;white-space:nowrap", "상태, 칸, 길, 멈췄다 이어 가기, 대화 기억") + '</div>')
o.append(f'<div{rise(3)} style="position:absolute;left:1480px;top:220px;width:344px;height:570px;box-sizing:border-box;border-radius:16px;border:4px dashed {SLATE};'
         f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:0 20px">'
         + p(f"font-size:34px;font-weight:900;color:{SLATE}", "LangSmith") + p(f"font-size:26px;font-weight:700;color:{GRAY}", "7강")
         + p(f"font-size:26px;line-height:1.45;color:{INK};text-align:center;word-break:keep-all", "실행 기록(추적)을 모아 보고, 데이터셋으로 평가해요") + '</div>')
o.append(arrow(1404, 505, 1470, 505, SLATE, 3, dash=True))
o.append(caption(860, "create_agent는 LangChain에 있지만, 돌아가는 것은 아래 LangGraph 그래프예요.", 4))
d.save("map", o, "이 과목에서 쓰는 이름 셋을 한 그림에 놓았어요. LangChain은 모델, 메시지, 프롬프트, 검색기, 도구 같은 부품을 맞춰 주는 패키지예요. 2강에서 3강, 4강까지 써요. LangGraph는 상태와 칸과 길로 흐름을 그리고, 멈췄다가 이어 가고, 대화를 기억하는 실행기예요. 5강과 6강에서 써요. 오늘 본 create_agent는 LangChain에 들어 있지만 안에서는 LangGraph 그래프로 돌아요. LangSmith는 이 둘이 돈 기록을 받아 보고 평가하는 서비스예요. 7강에서 계정 없이 같은 일을 내 컴퓨터에서 먼저 해 봐요.", part=("p5", "세 도구의 지도"))

o = d.page("deps", "5. 세 도구의 지도", "langchain을 받으면 langgraph가 같이 와요")
rows = [("dim", "# importlib.metadata.requires(\"langchain\")")] + out_rows(O("158-11"))
t = Term(96, 210, 1728, rows, fs=46, lh=2.0, title="파이썬", sid="deps")
o.append(t.html())
o.append(t.mark(1, t.find("langchain-core"), "langchain-core", MSG))
o.append(t.mark(2, t.find("langgraph"), "langgraph", NODE))
o.append(t.tag(2, t.find("langgraph"), "create_agent가 돌 그래프", NODE, size=34))
o.append(t.mark(3, t.find("pydantic"), "pydantic", SET))
o.append(t.tag(3, t.find("pydantic"), "LLM API와 프롬프팅 5강", SET, size=34))
o.append(caption(210 + t.h + 50, "langsmith는 langchain-core가 받아 와요. 7강에서 다시 만나요.", 4))
d.save("deps", o, "langchain 패키지가 설치될 때 같이 받아 오는 패키지 세 개예요. langchain-core는 메시지, 프롬프트, 도구 같은 공용 부품이 든 바닥 패키지예요. langchain-ollama 같은 회사별 패키지도 이것을 써요. langgraph는 앞 파트에서 본 그래프 실행기라서 langchain만 받아도 같이 와요. pydantic은 LLM API와 프롬프팅 5강에서 구조화 출력에 쓴 그 패키지예요. 끝의 숫자 범위는 이 버전 사이라면 맞는다는 뜻이에요. 목록에서 선택 설치 줄은 빼고 보여 줬고, langsmith는 같은 방법으로 langchain-core의 목록에서 확인했어요." + NORUN)

# =====================================================================================================================
# part 6: 1.0에서 바뀐 것
# =====================================================================================================================
o = d.page("old", "6. 1.0에서 바뀐 것", "1.0 전 예제의 import는 세 줄 다 깨져요")
rows = [("py" if l.startswith(">>> ") else "err", l[4:] if l.startswith(">>> ") else l) for l in O("158-03").split("\n")]
t = Term(96, 210, 1728, rows, fs=38, lh=1.95, title="파이썬 · langchain 1.7.0", sid="old")
o.append(t.html())
for k, w in enumerate(("langchain.chains", "AgentExecutor", "langchain.llms")):
    o.append(t.ring(1 + k, t.find(w, 1), "'" + w + "'", ERR))
o.append(caption(210 + t.h + 50, "블로그와 책의 예제는 2025년 10월 1.0 전에 쓴 것이 많아요. 복사하기 전에 날짜부터 봐요.", 4))
d.save("old", o, "인터넷에서 찾은 LangChain 예제를 그대로 붙이면 첫 줄부터 이렇게 깨지는 일이 많아요. 1.0이 나온 2025년 10월에 패키지가 크게 정리됐거든요. RetrievalQA 같은 옛 체인이 있던 langchain.chains가 없어졌어요. 에이전트를 돌리던 AgentExecutor도 없어졌어요. 모델을 부르던 langchain.llms도 없어요. 세 줄 모두 지금 설치한 langchain 1.7.0에서 실제로 받은 메시지예요. 다음 장에서 이 이름들이 어디로 갔는지 봐요." + NORUN, part=("p6", "1.0에서 바뀐 것"))

o = d.page("moved", "6. 1.0에서 바뀐 것", "옛 이름이 어디로 갔는지 표로 찾아요")
rows_ = [["RetrievalQA, LLMChain", "langchain-classic 패키지로 옮겨졌어요", "새 코드는 검색기와 프롬프트로 (3강)"],
         ["AgentExecutor", "langchain-classic 패키지로 옮겨졌어요", "새 코드는 create_agent (오늘, 4강)"],
         ["langchain.llms.Ollama", "회사별 패키지로 나뉘었어요", 'langchain-ollama, init_chat_model("ollama:…")'],
         ["옛 블로그, 옛 책", "1.0 전 설명이 섞여 있어요", "docs.langchain.com을 기준으로"]]
o.append(table(96, 210, 1728, [("옛 코드", 520), ("어디로", 560), ("이 과목에서", 648)], rows_, fs=28, rowh=120,
               colors={(0, 2): NODE, (1, 2): NODE, (2, 2): MSG, (3, 2): MSG}, mono_cols=(0,), attrs=STAGGER(1, 90)))
ty = 210 + table_h(rows_, 120)
o.append(spot(2, 96, 210 + 108 + 120, 1728, 120))
o.append(spot_off(3))
o.append(caption(ty + 50, "langchain-classic은 옛 코드를 당장 살려야 할 때만 써요. 새로 짜는 코드는 오른쪽 칸으로 써요.", 3))
d.save("moved", o, "없어진 이름들은 사라진 게 아니라 옮겨졌어요. RetrievalQA, LLMChain 같은 옛 체인과 AgentExecutor는 langchain-classic이라는 따로 받는 패키지로 갔어요. 회사에 옛 코드가 있으면 그걸 받아서 당장 살릴 수는 있어요. 새로 짜는 코드는 오른쪽 칸처럼 써요. 검색해서 답하는 일은 3강에서 검색기와 프롬프트로, 에이전트는 오늘 본 create_agent로 짜요. 모델 연결은 langchain-ollama 같은 회사별 패키지로 나뉘었어요. 설명은 공식 문서 docs.langchain.com을 기준으로 삼아요. langchain-classic의 사용법은 이 과목에서 다루지 않아요.")

o = d.page("spot_old", "6. 1.0에서 바뀐 것", "예제를 찾으면 날짜와 import 줄부터 봐요")
LX0, LX1, LY = 96, 1824, 320
o.append(f'<div{WIPE(1)} style="position:absolute;left:{LX0}px;top:{LY - 4}px;width:{LX1 - LX0}px;height:8px;border-radius:4px;background:{LINE}"></div>')
x10 = 860
o.append(f'<div{WIPE(1)} style="position:absolute;left:{LX0}px;top:{LY - 60}px;width:{x10 - LX0}px;height:60px;border-radius:12px 0 0 0;background:rgba(163,49,49,0.10)"></div>')
o.append(p(f"position:absolute;left:{LX0 + 20}px;top:{LY - 52}px;font-size:28px;font-weight:700;line-height:1.4;color:{ERR}", "옛 예제가 많은 때", fade(1)))
for x, top, bot, col in ((x10, "2025년 10월", "langchain 1.0", NODE), (1660, "2026년 12월", "langchain 1.7.0 (지금)", MSG)):
    o.append(f'<div{rise(2)} style="position:absolute;left:{x - 12}px;top:{LY - 12}px;width:24px;height:24px;border-radius:50%;background:{col}"></div>')
    o.append(p(f"position:absolute;left:{x - sw(top, 28, True) / 2:.0f}px;top:{LY - 110}px;font-size:28px;font-weight:700;color:{col};white-space:nowrap", top, fade(2)))
    o.append(p(f"position:absolute;left:{min(x - tw(bot, 26) / 2, RIGHT - tw(bot, 26)):.0f}px;top:{LY + 34}px;font-family:{MONO};font-size:26px;font-weight:700;color:{col};white-space:nowrap", e(bot), fade(2)))
CHK = [("from langchain.chains", "옛 체인"), ("AgentExecutor", "옛 에이전트"), ("from langchain.llms", "옛 모델 연결"), ("LLMChain, RetrievalQA", "옛 체인 이름")]
items = "".join(f'<div style="height:100px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                + p(f"width:640px;flex:none;font-family:{MONO};font-size:32px;font-weight:700;color:{ERR};white-space:nowrap", e(a_))
                + p(f"font-size:32px;color:{INK}", e(b_)) + '</div>' for a_, b_ in CHK)
o.append(p(f"position:absolute;left:96px;top:464px;font-size:28px;font-weight:700;color:{SUB}", "이 줄이 보이면 1.0 전 예제예요", fade(3)))
o.append(f'<div{STAGGER(3, 80)} style="position:absolute;left:96px;top:520px;width:1728px;display:flex;flex-direction:column">' + items + '</div>')
d.save("spot_old", o, "예제를 찾았을 때 고르는 법이에요. 먼저 글의 날짜를 봐요. 2025년 10월에 1.0이 나왔으니 그 전에 쓴 글은 의심하고 봐요. 날짜가 없으면 import 줄을 봐요. 아래 네 가지가 보이면 1.0 전 예제예요. 이런 예제는 그대로 따라 치지 말고, 무엇을 하려는지만 읽고 오늘 배운 방식으로 다시 짜요. 이 과목은 2026년 12월에 나온 langchain 1.7.0으로 맞춰 두었어요. 그림의 선 길이는 날짜 차이를 대충 보여 주는 그림이에요.")

# =====================================================================================================================
# part 7: 언제 무엇을
# =====================================================================================================================
o = d.page("when", "7. 언제 무엇을", "모델을 한 번 부르고 끝나는 일은 직접 짜도 충분해요")
rows_ = [["모델 한 번 부르고 끝나는 기능", "모델을 여러 회사 것으로 바꿔 가며 써야 할 때"],
         ["무엇이 오가는지 하나하나 다뤄야 할 때", "도구가 많고, 멈췄다 이어 가고, 대화를 기억해야 할 때"],
         ["의존 패키지를 줄여야 할 때", "팀이 이미 LangChain으로 짜 둔 코드가 있을 때"]]
o.append(table(96, 210, 1728, [("직접 짜기가 나을 때", 864), ("프레임워크가 나을 때", 864)], rows_, fs=34, rowh=160, head_color=INK, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 160) + 50, "한 서비스 안에서도 기능마다 달리 골라요. 오늘 짠 두 코드가 모두 쓸모 있어요.", 2))
d.save("when", o, "언제 직접 짜고 언제 프레임워크를 쓸지 기준이에요. 리뷰 한 줄 요약처럼 모델을 한 번 부르고 끝나는 기능은 LLM API와 프롬프팅 2강의 ollama.chat 한 줄이면 돼요. 무엇이 오가는지 하나하나 정해야 할 때, 설치할 패키지를 줄여야 할 때도 직접 짜는 편이 나아요. 반대로 모델 회사를 바꿔 가며 써야 하거나, 도구가 많고 사람 확인을 기다렸다 이어 가야 하면 프레임워크가 그 일을 맡아 줘요. 회사에 이미 LangChain 코드가 있다면 읽을 줄 알아야 하니까 이 과목을 배우는 거예요. 한 서비스 안에서 둘을 섞어 쓰는 일도 흔해요.", part=("p7", "언제 무엇을"))

o = d.page("pin", "7. 언제 무엇을", "버전을 적어서 받으면 예제가 그대로 돌아요")
c = Code(96, 200, 1728, 'uv add ollama "langchain==1.7.0" "langchain-ollama==1.2.0"', title="설치", lang="sh", fs=34, lh=1.7, sid="pin")
o.append(c.html())
o.append(c.mark(1, 0, '"langchain==1.7.0"', MSG))
o.append(c.mark(1, 0, '"langchain-ollama==1.2.0"', MSG))
t = Term(96, 200 + c.h + 40, 1728, [("dim", "# importlib.metadata.version()")] + out_rows(O("158-10")), fs=40, lh=1.7, title="설치된 버전", sid="pin")
o.append(t.html())
o.append(t.mark(2, t.find("langchain-core"), "1.9.5", NODE))
o.append(t.mark(2, t.find("langgraph"), "1.3.5", NODE))
o.append(t.tag(2, t.find("langgraph"), "적지 않았는데 같이 왔어요", NODE, size=32))
o.append(caption(200 + c.h + 40 + t.h + 40, "LangChain은 몇 달마다 판이 올라요. 이 과목 코드는 이 네 숫자로 맞춰 두었어요.", 3))
d.save("pin", o, "설치할 때 버전을 등호 두 개로 적어요. 그러면 적은 두 패키지는 몇 달 뒤에 받아도 같은 판이 와요. 딸려 오는 langchain-core 같은 패키지는 그날의 최신이 와서 화면과 끝자리가 다를 수 있어요. 딸려 오는 것까지 똑같이 맞추려면 uv.lock 파일을 같이 써요. 아래는 설치된 네 패키지의 버전이에요. 우리가 적은 것은 langchain과 langchain-ollama 둘인데, langchain-core와 langgraph도 앞 파트에서 본 범위 안의 판으로 같이 왔어요. LangChain은 판이 자주 올라서 버전을 안 적으면 한 학기 사이에도 예제가 깨질 수 있어요. 회사 코드를 읽을 때도 pyproject.toml이나 uv.lock에서 이 숫자부터 봐요." + NORUN)

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ModuleNotFoundError: No module named 'langchain.chains'", "1.0 전의 예제예요", "새 코드는 create_agent로, 꼭 옛 코드가 필요하면 langchain-classic"],
           ["ImportError: cannot import name 'AgentExecutor'", "1.0에서 옮겨졌어요", "create_agent로 다시 짜기"],
           ["ImportError: Initializing ChatAnthropic requires the langchain-anthropic package", "회사별 패키지를 안 넣었어요", "uv add langchain-anthropic (Ollama는 langchain-ollama)"],
           ["httpx.ConnectError: [Errno 111] Connection refused", "Ollama 서버가 꺼져 있어요", "LLM API와 프롬프팅 1강처럼 Ollama 켜기"],
           ["모델을 몇 번 불렀는지 모르겠어요", "루프가 프레임워크 안에 있어요", "stream_mode=\"updates\"나 콜백으로 찍기"]],
          "오늘 만난 오류를 한 표에 모았어요. 위 네 줄은 실제 메시지라 그대로 검색하면 돼요. 앞 두 줄은 옛 예제를 붙였을 때, 셋째 줄은 모델 회사를 바꿨을 때, 넷째 줄은 Ollama가 꺼졌을 때예요. 마지막 줄은 오류는 아니지만 프레임워크를 처음 쓰면 자주 하는 질문이에요.", fs=25, rowh=120)
d.recap([("모델을 만들어요", "init_chat_model", 'init_chat_model("ollama:모델", temperature=0)', SLATE),
         ("도구를 쓰는 에이전트", "create_agent", "create_agent(model, tools=[함수, …])", NODE),
         ("물어보고 대화를 받아요", "invoke", 'agent.invoke({"messages": [...]})', MSG),
         ("안에서 도는 순서를 봐요", "stream", 'agent.stream(..., stream_mode="updates")', NODE),
         ("모델 호출을 세요", "콜백", "on_chat_model_start", SET),
         ("옛 예제를 알아봐요", "import 줄", "langchain.chains, AgentExecutor", ERR)],
        "다음 강의에서는 에이전트를 잠시 내려놓고 부품을 하나씩 봐요. 메시지 객체, 프롬프트 템플릿, 구조화 출력이에요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 모델은 init_chat_model로 만들고, 도구를 쓰게 하려면 create_agent에 함수를 넘겨요. invoke에 messages를 넣으면 대화 전체가 와요. 안에서 무슨 일이 일어나는지 보려면 stream의 updates나 콜백을 달아요. 옛 예제는 import 줄로 알아봐요. 다음 강의는 create_agent가 안에서 쓰는 부품을 하나씩 꺼내 봐요.")
d.cheatsheet("LangChain 첫 코드와 세 도구",
             ("코드", NODE, [("init_chat_model(\"ollama:…\")", "회사와 모델을 글자로 골라 모델"), ("create_agent(model, tools=)", "도구 호출 루프를 가진 에이전트"),
                            ("agent.invoke({\"messages\"})", "대화 전체를 돌려줘요"), ("message.type", "human, ai, tool, system"),
                            ("stream_mode=\"updates\"", "칸이 끝날 때마다 알려 줘요"), ("uv add \"langchain==1.7.0\"", "버전을 적어서 받기")]),
             ("이름", MSG, [("LangChain", "모델, 메시지, 도구 같은 부품 (2~4강)"), ("LangGraph", "상태, 칸, 길로 흐름 (5~6강)"), ("LangSmith", "실행 기록과 평가 (7강)"),
                          ("langchain-ollama", "Ollama 연결 패키지"), ("langchain-classic", "1.0 전 체인과 AgentExecutor"), ("docs.langchain.com", "기준으로 삼는 공식 문서")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 오늘 나온 이름이에요. 다음 강의부터 왼쪽 코드의 부품을 하나씩 열어 봐요.", kw=(420, 330))

PARTS = [("Lightbulb", Q, "들어가기", "raw", "bigpic"), ("Code", MSG, "같은 일, 두 코드", "run_agent", "agent_call"), ("Tool", TOOL, "대신해 주는 것", "schema", "swap"),
         ("Search", SET, "가려지는 것", "calls", "deep_error"), ("Link", NODE, "세 도구의 지도", "map", "deps"), ("Warning", ERR, "1.0에서 바뀐 것", "old", "spot_old"),
         ("Star", A, "언제 무엇을", "when", "pin")]
WANT = ["cover", "toc", "raw", "two_codes", "bigpic", "run_agent", "msg_types", "init", "agent_call", "schema", "loop_inside", "graph", "swap",
        "calls", "limits", "deep_error", "map", "deps", "old", "moved", "spot_old", "when", "pin", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 직접 짠 루프와 LangChain 코드를 나란히 놓고 큰 그림을 봐요. 2파트는 LangChain 코드를 한 줄씩 읽어요. 3파트는 프레임워크가 대신해 주는 일, 4파트는 그 대가로 가려지는 일이에요. 5파트는 LangChain, LangGraph, LangSmith의 지도, 6파트는 1.0에서 바뀐 것과 옛 예제 알아보기예요. 7파트는 언제 무엇을 쓸지와 버전 고정이에요.")
