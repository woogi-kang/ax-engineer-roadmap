"""Generates every slide of "도구 호출 직접 짜기" (도구 호출과 MCP 1강) and slides/deck.json.

Story: asked without tools, the model says a latte costs 4,000 won; our menu says 4,500. Part 1 shows that and the big
picture (the model asks, my code runs). Part 2 hands it two Python functions: the schema ollama builds from the name,
type hints and docstring, what never reaches the model (the body), and a function with no docstring that gets called
with '카페 라떼'. Part 3 asks once: an empty answer and tool_calls, and the TOOLS table with **args. Part 4 is the loop:
the code read line by line, the four messages one question leaves, the four answers, two tools in one step, a question
that needs no tool. Part 5 guards it: max_steps, a tool name not in the table, a wrong argument name. Part 6 adds a
sum tool that the model passes over (it calls get_price twice and multiplies), says when tools pay off, and asks how
other apps could use the same tools (lesson 2, MCP).

Every output is real: tools/gen_responses.py (README, 153-01..03) and tools/gen_slides_extra.py (153-04..12) ran
Ollama 0.40.25, the ollama Python package 0.6.5 and qwen3:4b-instruct-2507-q4_K_M with temperature 0 and seed 7.
153-10 calls get_price(**{"name": "라떼"}) in Python without the model, and the notes say so.

Colors, the same in all five decks of 도구 호출과 MCP: user question orange (OR), model and its answer teal (TEAL),
tool call purple (PUR), tool result green (GR), tool description and schema slate (SLATE), JSON-RPC messages blue (BL),
errors red (RED), settings and permissions magenta (MAG).

Stageshow principles (SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the code or one diagram; side notes are small leader tags
2. say it once: the notes explain, the slide keeps a caption line; marks sit on the real words of the output
3. same-color pairs tie a code line to what it became (docstring to description, name to tool_calls)
4. a comparison changes one thing (with and without a docstring, with and without the name check)
5. the loop is read one step at a time with a line spotlight, not drawn as boxes beside the code
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "도구 호출 직접 짜기", subject="도구 호출과 MCP", n=1)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, CALL, RES, DESC, ERR, SET = OR, TEAL, PUR, GR, SLATE, RED, MAG
RUNN = " 출력은 Ollama 0.40.25, ollama 파이썬 패키지 0.6.5, qwen3:4b-instruct-2507-q4_K_M으로 temperature 0, seed 7을 주고 실제로 받은 결과예요."
RUNP = " 출력은 모델을 부르지 않고 ollama 파이썬 패키지 0.6.5로 실제로 실행한 결과예요."


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


def lines_of(text, a, b):
    """Lines a..b (1-based, inclusive) of a file's text."""
    return "\n".join(text.split("\n")[a - 1:b])


def side(c, order, i, text, color, x=None, w=None, size=26):
    """A leader tag outside a code card or terminal, on the ground, level with row i."""
    return tag(x or (c.x + c.w + 28), c.y(i), e(text), color, order, size, w=w)


def big(html_, size=28):
    """nbox writes its small line at 22px; on a roomy diagram it reads better larger."""
    return html_.replace("font-size:22px", f"font-size:{size}px")


TOOLS_PY = src("cafe_tools.py")
LOOP_PY = src("agent_loop.py")
ONE_PY = src("one_step.py")

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
art.append(p(f"position:absolute;left:1120px;top:250px;padding:12px 22px;border-radius:14px;background:#252C3A;border:3px solid #5FD3D9;"
             f"font-family:{MONO};font-size:30px;font-weight:700;color:#DCE6FF;white-space:pre", e("모델"), rise(1)))
art.append(p(f"position:absolute;left:1120px;top:380px;padding:12px 22px;border-radius:14px;background:#252C3A;border:3px solid #C4B2FF;"
             f"font-family:{MONO};font-size:28px;font-weight:700;color:#C4B2FF;white-space:pre", e("get_price {'menu': '라떼'}"), rise(2)))
art.append(arrow(1170, 330, 1170, 372, "#C4B2FF", 2, 4, 14))
art.append(p(f"position:absolute;left:1120px;top:520px;padding:12px 22px;border-radius:14px;background:#252C3A;border:3px solid #7EE787;"
             f"font-family:{MONO};font-size:28px;font-weight:700;color:#7EE787;white-space:pre", e("라떼은(는) 4500원이에요."), rise(3)))
art.append(arrow(1170, 460, 1170, 512, "#7EE787", 3, 4, 14))
d.cover(["도구 호출", "직접 짜기"], ["모델은 부탁하고,", "실행은 내 코드가 해요"], art,
        "오늘은 모델에게 파이썬 함수를 도구로 쥐여 줘요. 오른쪽 그림이 오늘 볼 일의 전부예요. 모델은 가격을 몰라서 get_price를 라떼로 불러 달라고 부탁만 하고, 함수를 실제로 실행해 4500원을 돌려주는 건 우리 코드예요. 이 부탁과 실행을 몇 번 되풀이할지는 모델이 정하고, 끝없이 돌지 않게 막는 건 우리 몫이에요. 오늘 끝에는 이 루프를 직접 짜서 두 도구를 한 번에 부르는 것까지 봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
ASK0 = '''response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user",
               "content": "우리 카페 라떼 한 잔 얼마예요? 한 문장으로 답해 주세요."}],
    options={"temperature": 0, "seed": 7},
)
print(response.message.content)'''
o = d.page("made_up", "1. 들어가기", "도구 없이 물으면 라떼 값을 지어내요")
c = Code(96, 200, 1728, ASK0, title="도구 없이 묻기", fs=32, sid="made_up")
o.append(c.html())
ty = 200 + c.h + 30
t = Term(96, ty, 820, out_rows(O("153-04"), "ai"), fs=36, title="출력", sid="made_up")
o.append(t.html())
o.append(t.box(1, 0, "4,000원", lt(ERR), 1))
m = Code(956, ty, 868, lines_of(TOOLS_PY, 1, 1).replace(', "레몬 에이드": 5000', ", ..."), title="cafe_tools.py", fs=30, lh=1.8, sid="made_up")
o.append(f'<div{rise(2)}>' + m.html() + '</div>')
o.append(m.mark(2, 0, '"라떼": 4500', RES))
o.append(caption(ty + max(t.h, m.h) + 40, "모델은 우리 메뉴판을 본 적이 없어요. 그래도 그럴듯한 숫자 하나를 골라 써요.", 3, size=34))
d.save("made_up", o, "LLM API와 프롬프팅 2강에서 쓴 ollama.chat으로 우리 카페 라떼 값을 물었어요. 모델은 4,000원이라고 자신 있게 답해요. 그런데 우리 메뉴판인 cafe_tools.py에는 라떼가 4500원이에요. LLM API와 프롬프팅 1강에서 본 환각이에요. 모델이 학습한 글에 우리 메뉴판은 없으니까요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 4,500원이라고 답했어요. 숫자는 맞았지만 메뉴판을 본 답이 아니라 짐작이 맞은 거예요. 오늘은 모델에게 메뉴판을 통째로 외우게 하는 대신, 가격을 찾는 함수를 쥐여 줘요. 위 코드는 tools/gen_slides_extra.py에서 이 장면을 받은 부분이에요." + RUNN, part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "모델은 도구를 부탁하고, 실행은 내 코드가 해요")
o.append(big(nbox(96, 240, 330, 200, "질문", Q, "라떼 두 잔이면 얼마예요?", order=1, fs=40, mono=False), 26))
o.append(arrow(434, 340, 508, 340, Q, 1, 5, 16))
o.append(big(nbox(516, 240, 300, 200, "모델", A, "ollama.chat()", order=1, fs=40, mono=False)))
o.append(big(nbox(1364, 240, 460, 200, "내 코드", RES, 'get_price("라떼") 실행', order=3, fs=40, mono=False)))
o.append(arrow(824, 305, 1356, 305, CALL, 2, 5, 16))
o.append(label(1090, 266, "tool_calls: get_price {menu: 라떼}", CALL, 2, size=24))
o.append(arrow(1356, 375, 824, 375, RES, 4, 5, 16))
o.append(label(1090, 414, 'role: tool "라떼은(는) 4500원이에요."', RES, 4, size=24))
o.append(tag(842, 490, "↑ 이 왕복을 몇 번 할지는 모델이 정해요", A, 5, size=30, lead=False))
o.append(arrow(666, 448, 666, 592, A, 5, 5, 16))
o.append(big(nbox(516, 600, 840, 180, "답", A, "도구를 더 부르지 않으면 그 답이 끝이에요", order=5, fs=40, mono=False)))
o.append(caption(850, "모델에게 가는 것은 함수의 이름과 설명뿐이에요. 함수를 실행할 수 있는 건 내 코드뿐이에요.", 5, size=32))
d.save("big", o, "오늘의 큰 그림이에요. 질문이 들어오면 모델은 바로 답하지 않고, 필요하면 get_price를 라떼로 불러 달라는 부탁을 돌려줘요. 이 부탁을 tool_calls라고 불러요. 내 코드가 그 부탁대로 진짜 함수를 실행하고, 결과를 role이 tool인 메시지로 모델에게 돌려줘요. 모델은 결과를 보고 도구를 더 부를지, 답을 쓸지 정해요. 더 부르지 않으면 그 답이 최종 답이에요. 부탁과 실행이 나뉘어 있어서, 무엇을 실제로 실행할지는 마지막까지 내 코드가 정해요. 그림의 글자는 오늘 받은 실제 출력에서 옮겼어요.")

# =====================================================================================================================
# part 2: 도구 알려 주기
# =====================================================================================================================
o = d.page("code_tools", "2. 도구 알려 주기", "타입 힌트와 docstring을 단 보통 함수가 도구예요")
c = Code(96, 200, 1180, lines_of(TOOLS_PY, 1, 1) + "\n\n" + lines_of(TOOLS_PY, 5, 13), title="cafe_tools.py", fs=28, lh=1.75, sid="code_tools")
o.append(c.html())
o.append(c.mark(1, 2, "get_price", CALL))
o.append(c.mark(1, 2, "menu: str", DESC))
o.append(side(c, 1, 2, "이름이 도구 이름, 타입 힌트가 인자 모양", CALL, w=560))
o.append(c.band(2, 3, 3, DESC, 0.30))
o.append(side(c, 2, 3, "첫 줄이 도구 설명", DESC))
o.append(c.band(3, 5, 6, DESC, 0.30))
o.append(side(c, 3, 6, "Args: 아래가 인자 설명", DESC))
o.append(caption(200 + c.h + 40, "모델에게 줄 설명을 따로 쓰지 않아요. 함수에 적어 둔 것이 그대로 설명이 돼요.", 4, size=32))
d.save("code_tools", o, "src/cafe_tools.py의 get_price예요. FastAPI 1강에서 배운 타입 힌트와, 함수 첫 줄의 따옴표 세 개짜리 설명인 docstring이 달려 있을 뿐 보통 함수예요. 메뉴판 딕셔너리에서 가격을 찾아 문장으로 돌려줘요. 메뉴에 없으면 없다는 문장을 돌려줘요. 도구로 쓸 때는 함수 이름이 도구 이름, 타입 힌트가 인자 모양, docstring 첫 줄이 도구 설명, Args 아래 줄이 인자 설명이 돼요. 영업시간을 찾는 get_hours도 같은 모양으로 아래에 있어요. 돌려주는 값을 숫자가 아니라 문장으로 한 건 모델이 그대로 읽기 쉬워서예요.", part=("p2", "도구 알려 주기"))

o = d.page("schema", "2. 도구 알려 주기", "tools=로 넘기면 함수가 이런 JSON 설명이 돼요")
c = Code(96, 200, 790, lines_of(TOOLS_PY, 5, 10), title="cafe_tools.py", fs=21, lh=2.2, sid="schema")
o.append(c.html())
SP = src("schema.py").split("\n")
s = Code(96, 200 + c.h + 30, 790, SP[4] + "\n\n" + SP[8], title="schema.py (출력 줄은 뺐어요)", fs=21, lh=2.2, sid="schema")
o.append(s.html())
rows = [("cmd", "uv run schema.py")] + out_rows(O("153-01"), "json")
t = Term(914, 200, 910, rows, fs=20, lh=1.65, title="터미널", sid="schema")
o.append(t.html())
o.append(c.mark(1, 0, "get_price", CALL))
o.append(t.mark(1, t.find('"name"'), '"get_price"', CALL))
o.append(c.mark(2, 1, "메뉴 이름을 받아 가격을 알려 줘요.", DESC))
o.append(t.mark(2, t.find('"description"'), '"메뉴 이름을 받아 가격을 알려 줘요."', DESC))
o.append(c.mark(3, 0, "str", DESC))
o.append(t.mark(3, t.find('"string"'), '"string"', DESC))
o.append(t.mark(4, t.find('"required"') + 1, '"menu"', Q))
o.append(t.tag(4, t.find('"required"') + 1, "꼭 넣어야 하는 인자", Q))
o.append(why("JSON 스키마를 손으로 쓰지 않아도, 함수를 고치면 설명도 같이 바뀌어요", 5))
d.save("schema", o, "ollama.chat에 tools=[get_price]처럼 함수를 넘기면 ollama 패키지가 함수를 읽어 오른쪽 같은 JSON 설명을 만들어요. 이 모양을 JSON 스키마라고 불러요. schema.py는 패키지가 안에서 쓰는 convert_function_to_tool로 그 JSON을 꺼내 찍어요. 같은 색끼리 짝이에요. 함수 이름이 name, docstring 첫 줄이 description, 타입 힌트 str이 string이 됐어요. required에는 매개변수 이름이 모두 들어가요. ollama 0.6.5는 기본값이 있는 매개변수도 여기에 넣어요. 이름 앞에 밑줄이 붙은 함수는 패키지 안쪽 것이라 버전이 바뀌면 이름이 달라질 수 있어요." + RUNP)

o = d.page("body", "2. 도구 알려 주기", "함수 몸통은 모델에게 가지 않아요")
c = Code(96, 200, 930, lines_of(TOOLS_PY, 2, 2) + "\n\n" + lines_of(TOOLS_PY, 16, 22), title="cafe_tools.py", fs=20, lh=2.3, sid="body")
o.append(c.html())
rows = out_rows(O("153-05"), "json")
t = Term(1056, 200, 768, rows, fs=22, lh=1.45, title="모델이 받는 설명 · get_hours", sid="body")
o.append(t.html())
o.append(c.band(1, 0, 0, GRAY, 0.40))
o.append(c.band(1, 8, 8, GRAY, 0.40))
o.append(c.tag(1, 8, "모델에게 안 가요", INK, gap=18, size=24))
o.append(c.mark(2, 6, "평일 또는 주말", DESC))
o.append(t.mark(2, t.find("평일 또는 주말"), "평일 또는 주말", DESC))
o.append(caption(200 + max(c.h, t.h) + 30, "HOURS에 무엇이 있는지 모델은 몰라요. '평일 또는 주말'이라는 설명 한 줄만 보고 인자를 지어요.", 3))
d.save("body", o, "왼쪽은 영업시간 도구 get_hours와 메뉴판 딕셔너리예요. 오른쪽은 같은 방법으로 꺼낸 get_hours의 설명이에요. 회색으로 칠한 메뉴판 딕셔너리와 함수 몸통의 return 줄은 오른쪽 어디에도 없어요. 모델은 함수 안을 들여다볼 수 없고, 이름과 설명과 인자 모양만 받아요. 그래서 인자에 무엇을 넣을지도 설명을 보고 정해요. day 설명에 평일 또는 주말이라고 적었으니, 4파트에서 토요일을 물으면 모델이 주말로 바꿔 넣는 걸 보게 돼요. 반대로 설명을 안 쓰면 어떻게 되는지 다음 장에서 봐요." + RUNP)

nodoc = O("153-11").split("\n")
NODOC_PY = 'def price(x: str) -> str:\n    ...  # 몸통은 get_price와 같아요. docstring만 없어요.'
o = d.page("nodoc", "2. 도구 알려 주기", "설명이 없으면 모델이 인자를 대충 지어요")
c = Code(96, 200, 1728, NODOC_PY, title="price 도구", fs=36, lh=1.8, sid="nodoc")
o.append(c.html())
ty = 200 + c.h + 40
rows = out_rows(nodoc[0], "json") + [("ai", nodoc[1]), ("ai", nodoc[2])]
t = Term(96, ty, 1728, rows, fs=27, lh=2.1, title="스키마와 \"우리 카페 라떼 한 잔 얼마예요?\"의 답", sid="nodoc")
o.append(t.html())
hits = [(i, n) for i, (_, row) in enumerate(t.rows) for n in range(row.count('"description": ""'))]
assert len(hits) == 2, hits
for i, n in hits:
    o.append(t.box(1, i, '"description": ""', lt(ERR), 2, nth=n))
o.append(t.box(2, t.find("카페 라떼"), "'카페 라떼'", lt(ERR), 1))
o.append(caption(ty + t.h + 40, "메뉴판의 이름은 '라떼'예요. 설명에 메뉴 이름 세 개를 적어 두면 모델이 그중에서 골라요.", 3, size=34))
d.save("nodoc", o, "같은 몸통에 이름만 price, 인자만 x로 바꾸고 docstring을 뺀 함수를 도구로 줬어요. 설명 칸이 둘 다 빈 글자예요. 모델은 이 도구를 부르긴 했지만, x에 라떼가 아니라 카페 라떼를 넣었어요. 메뉴판 딕셔너리에는 카페 라떼가 없으니, 이대로 실행하면 메뉴에 없다는 문장이 돌아와요. get_price는 docstring에 메뉴 이름 세 개를 적어 둬서 라떼를 그대로 넣었어요. 도구 설명은 모델이 읽는 사용 설명서라서, 함수 이름과 인자 이름도 뜻이 보이게 짓고 설명을 꼭 써요." + RUNN)

# =====================================================================================================================
# part 3: 한 번 묻기
# =====================================================================================================================
o = d.page("one_step", "3. 한 번 묻기", "도구를 알려 주고 한 번 물으면 답 글자가 비어요")
c = Code(96, 200, 1060, ONE_PY, title="one_step.py", fs=23, lh=1.75, sid="one_step")
o.append(c.html())
o.append(c.mark(1, c.find("tools="), "tools=list(TOOLS.values())", CALL))
rows = [("cmd", "uv run one_step.py")] + out_rows(O("153-02"), "ai")
t = Term(1196, 200, 628, rows, fs=24, lh=1.9, title="터미널", sid="one_step")
o.append(t.html())
o.append(t.box(2, 1, "''", lt(ERR)))
o.append(t.mark(3, 2, "get_price {'menu': '라떼'}", CALL))
o.append(tag(1196, 200 + t.h + 56, "↑ 가격은 아직 어디에도 없어요", CALL, 3, size=32, lead=False, w=628))
d.save("one_step", o, "one_step.py는 두 도구를 알려 주고 라떼 얼마예요를 딱 한 번 물어요. 달라진 건 ollama.chat에 tools= 한 칸이 생긴 것뿐이에요. TOOLS.values()는 표에 든 함수 두 개예요. 결과를 보면 답 글자가 빈 따옴표예요. 대신 get_price를 menu 라떼로 불러 달라는 부탁이 들어 있어요. 모델은 4500원을 몰라요. 부탁만 했어요. 이 부탁을 실행할지는 우리 코드가 정해요." + RUNN, part=("p3", "한 번 묻기"))

o = d.page("message", "3. 한 번 묻기", "모델의 답에는 도구 이름과 인자만 들어 있어요")
rows = out_rows(O("153-06"), "json")
t = Term(96, 200, 1000, rows, fs=30, title="response.message", sid="message")
o.append(t.html())
o.append(t.mark(1, t.find('"role"'), '"assistant"', A))
o.append(t.box(2, t.find('"content"'), '""', lt(ERR)))
o.append(t.rows_band(3, t.find('"tool_calls"'), t.find('"tool_calls"') + 9, CALL, 0.22))
o.append(t.mark(4, t.find('"name"'), '"get_price"', CALL))
o.append(t.mark(4, t.find('"menu"'), '"라떼"', CALL))
o.append(side(t, 1, t.find('"role"'), "모델이 쓴 메시지", A, size=30))
o.append(side(t, 2, t.find('"content"'), "답 글자는 비어 있어요", ERR, size=30))
o.append(side(t, 3, t.find('"tool_calls"'), "부르고 싶은 도구 목록", CALL, size=30))
o.append(side(t, 4, t.find('"name"'), "call.function.name", CALL, size=30))
o.append(side(t, 4, t.find('"menu"'), "call.function.arguments", CALL, size=30))
d.save("message", o, "앞 장의 응답 메시지를 통째로 JSON으로 찍었어요. role은 assistant, 즉 모델이 쓴 메시지예요. content는 비어 있고, tool_calls 안에 function이 하나 있어요. 그 안의 name이 도구 이름, arguments가 인자 딕셔너리예요. 코드에서는 call.function.name과 call.function.arguments로 꺼내요. tool_calls가 리스트인 건 모델이 한 번에 도구를 여러 개 부탁할 수 있어서예요. 4파트에서 두 개를 한 번에 부탁하는 걸 봐요." + RUNN)

TABLE_PY = '''TOOLS = {"get_price": get_price, "get_hours": get_hours}

name = call.function.name        # 'get_price'
args = call.function.arguments   # {'menu': '라떼'}
result = TOOLS[name](**args)     # get_price(menu='라떼')'''
o = d.page("table", "3. 한 번 묻기", "이름으로 함수를 찾고 **로 인자를 풀어 넣어요")
c = Code(96, 200, 1728, TABLE_PY, title="agent_loop.py에서 쓰는 모양", fs=38, lh=1.6, sid="table")
o.append(c.html())
o.append(c.mark(1, 0, '"get_price": get_price', CALL))
o.append(c.mark(2, 4, "TOOLS[name]", CALL))
o.append(c.mark(3, 4, "**args", RES))
ry = 200 + c.h + 140
CH = [("{'menu': '라떼'}", CALL), ("get_price(menu='라떼')", RES), ("'라떼은(는) 4500원이에요.'", RES)]
cw = [tw(t_, 34) + 38 for t_, _ in CH]
gap = (1728 - sum(cw)) / 2
x1 = 96 + cw[0] + gap
x2 = x1 + cw[1] + gap
o.append(chip(96, ry, *CH[0], rise(3), fs=34))
o.append(arrow(96 + cw[0] + 16, ry + 34, x1 - 16, ry + 34, RES, 3, 5, 18, wipe=True))
o.append(label(96 + cw[0] + gap / 2, ry - 8, "**", RES, 3, size=34))
o.append(chip(x1, ry, *CH[1], rise(3), fs=34))
o.append(arrow(x1 + cw[1] + 16, ry + 34, x2 - 16, ry + 34, RES, 4, 5, 18, wipe=True))
o.append(chip(x2, ry, *CH[2], rise(4), fs=34))
o.append(why("모델이 보낸 건 글자 이름이라, 표가 없으면 도구마다 if를 하나씩 써야 해요", 5))
d.save("table", o, "모델이 보낸 도구 이름은 'get_price'라는 글자예요. 글자로는 함수를 부를 수 없으니, 이름을 키로 진짜 함수를 값으로 둔 딕셔너리 TOOLS를 만들어 둬요. TOOLS[name]이 함수를 꺼내요. 인자는 딕셔너리로 오는데, 함수를 부를 때 앞에 별표 두 개를 붙이면 키와 값을 menu='라떼'처럼 풀어서 넣어 줘요. 그래서 TOOLS[name](**args)는 get_price(menu='라떼')와 같아요. 도구가 열 개로 늘어도 이 한 줄은 그대로예요. 주석의 값은 앞 장에서 실제로 받은 이름과 인자예요.")

# =====================================================================================================================
# part 4: 루프 짜기
# =====================================================================================================================
LOOP = lines_of(LOOP_PY, 8, 29)
o = d.page("loop_code", "4. 루프 짜기", "도구를 더 부르지 않을 때까지 묻고, 실행하고, 붙여요")
c = Code(96, 196, 1160, LOOP, title="agent_loop.py", fs=20, sid="loop_code")
o.append(c.html())
TW = 520
steps = [(1, c.find("messages = ["), 2, "대화는 질문 하나로 시작해요", Q),
         (2, c.find("response = ollama.chat"), 6, "도구 목록과 함께 물어요", A),
         (3, c.find("messages.append(response.message)"), 3, "모델의 답을 붙이고, 부탁이 없으면 끝", A),
         (4, c.find("for call in"), 9, "부탁마다 실행하고 role: tool로 붙여요", RES)]
for od, i, n, txt, col in steps:
    o.append(c.lsp(od, i, n))
    o.append(tag(c.x + c.w + 32, c.y(i) + (n - 1) * c.fs * c.lh / 2, e(txt), col, od, 26, w=TW))
o.append(lspot_off(5))
o.append(c.mark(5, c.find('return "도구를'), 'return "도구를 너무 많이 불러서 멈췄어요."', SET))
o.append(tag(c.x + c.w + 32, c.y(c.find('return "도구를')), "max_steps번 안에 안 끝나면 멈춰요", SET, 5, 26, w=TW))
d.save("loop_code", o, "src/agent_loop.py의 run 함수를 한 줄씩 읽어요. 대화 리스트는 사용자 질문 하나로 시작해요. for 안에서 도구 목록과 함께 ollama.chat으로 물어요. 모델의 답은 tool_calls가 있든 없든 대화에 그대로 붙여요. 모델이 다음 차례에 자기가 무엇을 부탁했는지 알아야 하니까요. tool_calls가 없으면 그 글이 최종 답이라 돌려주고 끝내요. 있으면 부탁마다 표에서 함수를 찾아 실행하고, 결과를 role이 tool인 메시지로 붙인 뒤 다시 물어요. max_steps번을 다 돌아도 안 끝나면 멈춘다는 문장을 돌려줘요. 다섯 번째 클릭에서 불을 켜며 그 줄을 칠해요.", part=("p4", "루프 짜기"))

conv = [l.split(" | ") for l in O("153-07").split("\n")]
o = d.page("conv", "4. 루프 짜기", "한 질문이 끝나면 대화에 메시지 네 개가 쌓여요")
ROLEC = {"user": Q, "assistant": A, "tool": RES}
rr, calls = [], 0
for k, (role, mid, content) in enumerate(conv):
    role, mid = role.strip(), mid.strip()
    sub = ""
    if role == "assistant":
        calls += 1
        sub = f'<br><span style="font-family:{SANS};font-size:22px;font-weight:400;color:{SUB}">모델을 부른 {calls}번째</span>'
    rr.append([f'<span style="font-family:{MONO};font-weight:700;color:{ROLEC[role]}">{e(role)}</span>{sub}',
               f'<span style="font-family:{MONO};font-weight:700;color:{CALL if role == "assistant" else RES}">{e(mid)}</span>',
               e(content).replace(" × 2 = ", "&#160;×&#160;2&#160;=&#160;")])
o.append(table(96, 210, 1728, [("role", 300), ("부탁한 도구 · 도구 이름", 560), ("content", 868)], rr, fs=28, rowh=120, attrs=STAGGER(1, 120)))
o.append(caption(210 + table_h(rr, 120) + 50, "두 번째로 부를 때는 4500원이 대화에 들어 있어서 모델이 글로 답할 수 있었어요.", 2))
d.save("conv", o, "라떼 두 잔이면 얼마예요를 run에 넣고, 끝난 뒤의 대화 리스트를 한 줄씩 찍었어요. 사용자 질문, 모델의 부탁, 도구 결과, 모델의 최종 답 네 개예요. 모델은 두 번 불렸어요. 첫 번째에는 질문만 보고 get_price를 부탁했어요. 두 번째에는 도구 결과까지 보고 글로 답했어요. 모델이 앞 대화를 기억하는 게 아니라, LLM API와 프롬프팅 3강에서처럼 우리가 리스트를 통째로 다시 보내서 아는 거예요. 그래서 도구 결과를 붙이는 줄을 빠뜨리면 모델은 같은 도구를 또 부탁해요." + RUNN)

out3 = O("153-03")
o = d.page("run_out", "4. 루프 짜기", "질문 네 개를 넣으니 도구를 부른 횟수가 다 달라요")
rows = [("cmd", "uv run agent_loop.py")] + out_rows(out3, "ai")
rows = [(("dim" if k == "ai" and s.startswith("  [") else k), s) for k, s in rows]
rows = [(k if not s.startswith("질문") else "you", s) for k, s in rows]
t = Term(96, 196, 1728, rows, fs=23, lh=1.68, title="터미널", sid="run_out")
o.append(t.html())
i1 = t.find("[1단계] get_price({'menu': '라떼'})")
o.append(t.mark(1, i1, "get_price({'menu': '라떼'})", CALL, alpha=0.26))
o.append(t.mark(1, t.find("4500원 × 2"), "4500원 × 2 = 9000원", A))
o.append(t.tag(1, t.find("4500원 × 2"), "곱하기는 모델이 했어요", A, gap=24, size=24))
o.append(t.rows_band(2, t.find("get_hours"), t.find("get_hours") + 1, CALL, 0.20))
o.append(t.tag(2, t.find("get_hours"), "한 단계에 도구 두 개", CALL, size=24))
o.append(t.rows_band(3, t.find("녹차 라떼 있어요"), t.find("안녕하세요!", 1), GRAY, 0.30))
o.append(t.tag(3, t.find("녹차 라떼 있어요"), "도구 없이 바로 답", A, size=24))
o.append(caption(196 + t.h + 32, "코드는 네 질문 모두 같아요. 몇 번 부를지는 질문을 본 모델이 정했어요.", 4))
d.save("run_out", o, "agent_loop.py를 실행하면 질문 네 개를 차례로 run에 넣어요. 회색 줄은 도구를 실행할 때마다 찍은 기록이에요. 라떼 두 잔은 가격 도구를 한 번 부르고, 두 잔 값은 모델이 곱했어요. 이번에는 맞았지만 LLM API와 프롬프팅 3강에서 모델이 합계를 틀린 적이 있어요. 두 번째 질문은 한 단계에서 도구 두 개를 같이 불렀어요. 아래 두 질문은 도구를 한 번도 부르지 않았어요. 몇 번 부를지는 우리 코드가 아니라 모델이 정했어요. 마지막 답의 이모지는 모델이 쓴 그대로예요." + RUNN)

o = d.page("two_tools", "4. 루프 짜기", "한 번에 도구 두 개를 부르고, 토요일은 주말로 바꿔 넣어요")
blk = out3.split("\n\n")[1]
rows = out_rows(blk, "ai")
rows = [(("dim" if s.startswith("  [") else "you" if s.startswith("질문") else k), s) for k, s in rows]
t = Term(96, 200, 1728, rows, fs=34, lh=1.6, title="터미널 · 두 번째 질문", sid="two_tools")
o.append(t.html())
o.append(t.mark(1, 0, "토요일", Q))
o.append(t.mark(2, 1, "{'day': '주말'}", CALL, alpha=0.26))
o.append(t.mark(3, 2, "{'menu': '레몬 에이드'}", CALL, alpha=0.26))
o.append(t.tag(3, 2, "같은 [1단계]", CALL, gap=24, size=28))
hy = 200 + t.h + 40
H5 = O("153-05").split("\n")
k5 = [i for i, l in enumerate(H5) if '"day": {' in l][0]
s = Term(96, hy, 900, out_rows("\n".join(l[8:] for l in H5[k5:k5 + 4]), "json"), fs=30, title="get_hours 설명에서", sid="two_tools")
o.append(f'<div{rise(2)}>' + s.html() + '</div>')
o.append(s.mark(2, 2, "평일 또는 주말", DESC))
o.append(tag(1028, s.y(2), "모델은 이 줄을 보고 토요일을 주말로 바꿨어요", DESC, 2, size=30, w=796))
o.append(caption(hy + s.h + 40, "도구 두 개를 다 실행한 뒤에 한 번만 다시 물어요. 그래서 둘 다 [1단계]예요.", 4, size=34))
d.save("two_tools", o, "두 번째 질문을 크게 봐요. 질문 하나에 영업시간과 가격 두 가지를 물었더니, 모델은 한 번의 답에 tool_calls 두 개를 넣었어요. run의 안쪽 for가 둘 다 실행하고 결과 두 개를 붙인 뒤에야 다시 물어서, 기록에 둘 다 1단계로 찍혔어요. 또 하나 볼 곳은 인자예요. 사용자는 토요일이라고 했는데 모델은 주말로 바꿔 넣었어요. 2파트에서 본 get_hours 설명의 평일 또는 주말 한 줄을 읽었기 때문이에요. 아래 칸은 153-05 출력의 일부를 줄여 옮겼어요." + RUNN)

blk3 = out3.split("\n\n")[2].split("\n")
o = d.page("no_tool", "4. 루프 짜기", "도구가 필요 없으면 부르지 않고 바로 답해요")
items = [bubble_flow(blk3[0].split(": ", 1)[1], who="질문", color=Q, order=1, fs=40),
         bubble_flow(blk3[1].split(": ", 1)[1], who="답 · 도구를 부르지 않았어요", color=A, order=2, fs=40)]
o.append(stack(96, 200, 1728, items, 24))
D1 = [l.strip() for l in O("153-01").split("\n") if "아메리카노" in l][0]
s = Term(96, 634, 1728, out_rows(D1, "json"), fs=44, lh=1.7, title="get_price 설명에서", sid="no_tool")
o.append(f'<div{rise(3)}>' + s.html() + '</div>')
o.append(tag(96, 634 + s.h + 50, "↑ 메뉴 세 개를 여기서 읽었어요", DESC, 3, size=34, lead=False))
d.save("no_tool", o, "녹차 라떼 있어요라는 질문에는 도구를 한 번도 부르지 않고 바로 답했어요. 모델은 get_price 설명의 인자 설명에 적힌 메뉴 세 개를 보고 녹차 라떼가 없다고 판단했어요. 설명에 적은 글도 모델이 답에 쓰는 정보라는 뜻이에요. 그러니 설명에 사실을 적을 때는 메뉴판과 어긋나지 않게 같이 고쳐야 해요. 안녕하세요처럼 도구가 필요 없는 인사도 바로 답했어요. 아래 칸은 153-01 출력의 인자 설명 한 줄이에요." + RUNN)

# =====================================================================================================================
# part 5: 막아 두기
# =====================================================================================================================
o = d.page("max_steps", "5. 막아 두기", "max_steps가 바닥나면 답 대신 멈춘다는 문장이 나와요")
c = Code(96, 200, 1728, 'print("답:", run("라떼 두 잔이면 얼마예요?", max_steps=1))', title="max_steps를 1로", fs=44, lh=1.8, sid="max_steps")
o.append(c.html())
o.append(c.mark(1, 0, "max_steps=1", SET))
t = Term(96, 200 + c.h + 40, 1728, out_rows(O("153-08"), "ai"), fs=44, lh=1.9, title="출력", sid="max_steps")
o.append(t.html())
o.append(t.mark(2, 0, "get_price({'menu': '라떼'})", CALL))
o.append(t.box(3, 1, "도구를 너무 많이 불러서 멈췄어요.", lt(SET), 4))
o.append(caption(200 + c.h + 40 + t.h + 56, "도구 결과는 받았지만 다시 물을 차례가 남지 않았어요. 보통은 5처럼 넉넉히 두고, 거기 닿으면 무언가 잘못된 거예요.", 4, size=34))
o.append(why("모델이 같은 도구를 계속 부탁해도 요금과 시간이 끝없이 늘지 않아요", 5))
d.save("max_steps", o, "run의 max_steps는 모델을 몇 번까지 부를지예요. 일부러 1로 줘 봤어요. 1단계에서 가격 도구를 부르고 결과까지 붙였지만, for가 한 번 돌고 끝나서 다시 물어보지 못했어요. 그래서 마지막 줄의 멈췄다는 문장이 나왔어요. 이 상한이 없으면 모델이 같은 도구를 계속 부탁할 때 프로그램이 끝나지 않아요. 클라우드 모델이라면 부를 때마다 요금도 나가요. 기본값 5는 이 강의의 질문들에 넉넉한 값이고, 거기 닿으면 도구 설명이나 결과 문장이 이상한지 봐요. 이 출력은 agent_loop.py의 run과 같은 코드에 max_steps만 1로 줘서 받았어요." + RUNN, part=("p5", "막아 두기"))

e9 = O("153-09").split("\n\n")
o = d.page("no_such", "5. 막아 두기", "표에 없는 도구 이름이 오면 오류 대신 안내 문장을 돌려줘요")
CHK = lines_of(LOOP_PY, 23, 26)
c = Code(96, 200, 1728, "\n".join(l[12:] for l in CHK.split("\n")), title="agent_loop.py", fs=32, lh=1.6, sid="no_such")
o.append(c.html())
o.append(c.band(1, 0, 1, RES, 0.25))
ty = 200 + c.h + 30
t1 = Term(96, ty, 1728, out_rows(e9[0].split("\n", 1)[1], "ai"), fs=32, lh=1.6, title="모델에게 두 도구를 알렸는데, 표에는 get_price만 있을 때", sid="no_such")
o.append(t1.html())
o.append(t1.mark(2, 0, "get_hours이라는 도구는 없어요.", RES))
t2 = Term(96, ty + t1.h + 24, 1728, out_rows(e9[1].split("\n", 1)[1], "ai"), fs=32, lh=1.6, title="확인하는 if를 뺐을 때", sid="no_such")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.box(4, 0, "KeyError: 'get_hours'", lt(ERR)))
d.save("no_such", o, "모델이 부탁한 이름이 표에 없으면 어떻게 될까요. 모델에게는 두 도구를 알려 주고, 내 표에는 get_price만 넣어서 토요일 영업시간을 물었어요. 위 칸은 run처럼 이름을 먼저 확인할 때예요. 없는 도구라는 문장을 도구 결과로 돌려줬더니, 모델이 그 문장을 읽고 알려 줄 수 없다고 답했어요. 아래 칸은 확인하는 if를 뺐을 때예요. TOOLS[name]에서 KeyError가 나서 프로그램이 통째로 멈췄어요. 모델이 이름을 잘못 짓는 일은 실제로 일어나요. 오류로 멈추지 말고 문장으로 알려 주면 모델이 스스로 다른 길을 찾아요." + RUNN)

FIX = '''try:
    result = TOOLS[name](**args)
except TypeError as e:
    result = f"인자가 잘못됐어요: {e}"'''
o = d.page("bad_args", "5. 막아 두기", "인자 이름이 틀리면 TypeError가 나요. 이것도 글로 돌려줘요")
t = Term(96, 200, 1728, [("py", "get_price(**{'name': '라떼'})")] + out_rows(O("153-10")), fs=36, lh=1.6, title="파이썬", sid="bad_args")
o.append(t.html())
o.append(t.mark(1, 0, "'name'", ERR))
o.append(t.box(2, 1, "unexpected keyword argument 'name'", lt(ERR)))
fx = Code(96, 200 + t.h + 40, 1728, FIX, title="고치기", fs=36, lh=1.7, sid="bad_args")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(fx.mark(4, 3, 'f"인자가 잘못됐어요: {e}"', RES))
o.append(caption(200 + t.h + 40 + fx.h + 40, "오류 글을 도구 결과로 받은 모델은 menu로 고쳐 다시 부탁할 수 있어요.", 4, size=34))
d.save("bad_args", o, "모델이 인자 이름을 menu가 아니라 name으로 지어 보냈다고 쳐 볼게요. 위 칸은 그 인자로 get_price를 파이썬에서 직접 불러 받은 실제 오류예요. 모델이 보낸 출력은 아니에요. get_price에는 name이라는 매개변수가 없어서 TypeError가 나요. 앞 장의 KeyError처럼 루프 전체가 멈춰요. 아래처럼 실행을 try로 감싸고 오류 글을 도구 결과로 돌려주면, 모델이 그 글을 읽고 menu로 고쳐 다시 부탁할 기회가 생겨요. try와 except는 FastAPI 1강에서 배웠어요. 오류를 아예 줄이려면 docstring의 Args 설명을 분명히 쓰는 게 먼저예요." + RUNP)

# =====================================================================================================================
# part 6: 실제 상황
# =====================================================================================================================
TOTAL = '''def get_total(menu: str, count: int) -> str:
    """메뉴 이름과 잔 수를 받아 합계 금액을 계산해요. 여러 잔의 값을 물으면 이 도구를 써요.'''
o = d.page("x_total", "6. 실제 상황", "합계 도구를 더해 줘도 모델은 get_price를 골라 직접 곱했어요")
c = Code(96, 200, 1728, TOTAL, title="get_total 도구 (몸통은 가격 곱하기 잔 수)", fs=32, lh=1.7, sid="x_total")
o.append(c.html())
o.append(c.mark(1, 1, "여러 잔의 값을 물으면 이 도구를 써요.", DESC))
rows = [("you", "질문: 라떼 3잔이랑 아메리카노 2잔이면 각각 얼마예요?")] + [(("dim" if s.startswith("  [") else "ai"), s) for s in O("153-12").split("\n")]
t = Term(96, 200 + c.h + 30, 1728, rows, fs=29, lh=1.6, title="출력 · 표에 get_price, get_hours, get_total을 넣고", sid="x_total")
o.append(t.html())
for i in [j for j, (_, s) in enumerate(t.rows) if "get_price(" in s]:
    o.append(t.mark(2, i, t.rows[i][1].split("] ")[1].split(" →")[0], CALL, alpha=0.26))
o.append(t.mark(3, t.find("4500 \\times 3"), "4500 \\times 3 = 13500", A))
o.append(t.mark(3, t.find("4000 \\times 2"), "4000 \\times 2 = 8000", A))
o.append(caption(200 + c.h + 30 + t.h + 40, "이번 곱하기는 맞았지만, 어느 도구를 쓸지는 모델이 골라요. 계산이 꼭 맞아야 하면 3강처럼 서버 코드에 둬요.", 4, size=32))
d.save("x_total", o, "4파트에서 두 잔 값을 모델이 곱했던 게 마음에 걸려서, 메뉴와 잔 수를 받아 합계를 내는 get_total 도구를 표에 더했어요. docstring에 여러 잔의 값을 물으면 이 도구를 쓰라고까지 적었어요. 그런데 모델은 get_total 대신 get_price를 두 번 부르고, 곱하기와 더하기를 직접 했어요. 이번 답은 맞았어요. 하지만 도구를 줬다고 해서 모델이 그 도구를 쓴다는 보장은 없어요. 고르는 건 모델이니까요. 주문 금액처럼 꼭 맞아야 하는 값은 3강에서 주문 도구가 합계까지 서버 코드에서 계산하게 만들어요. 답의 역슬래시 괄호는 모델이 수식 표기로 쓴 그대로예요. get_total 코드는 tools/gen_slides_extra.py에 있어요." + RUNN, part=("p6", "실제 상황"))

o = d.page("x_when", "6. 실제 상황", "모델이 모르는 사실과 정확한 계산에 도구를 써요")
rr = [["우리 가게의 사실", "가격, 영업시간, 재고", "모델은 본 적이 없어요"],
      ["지금 바뀌는 값", "주문 상태, 오늘 날씨", "학습한 뒤에 생긴 값이에요"],
      ["틀리면 안 되는 계산", "합계, 할인, 날짜 계산", "파이썬은 늘 맞아요"],
      ["무언가 바꾸는 일", "주문 넣기, 예약 잡기", "실행 전에 사람 확인이 필요해요 (5강)"],
      ["도구가 필요 없는 일", "인사, 글 다듬기, 요약", "도구를 줘도 안 불러요"]]
o.append(table(96, 210, 1728, [("이런 일", 440), ("예", 560), ("까닭", 728)], rr, fs=30, rowh=110,
               colors={(0, 0): RES, (1, 0): RES, (2, 0): RES, (3, 0): SET, (4, 0): GRAY}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 110) + 40, "도구 설명은 질문마다 토큰으로 같이 가요. 쓰지도 않을 도구를 잔뜩 알려 주지 않아요.", 2))
d.save("x_when", o, "도구를 언제 만들지 정리해요. 우리 가게의 사실처럼 모델이 본 적 없는 것, 주문 상태처럼 지금 바뀌는 값, 합계처럼 틀리면 안 되는 계산이 도구 자리예요. 주문 넣기처럼 무언가 바꾸는 도구도 만들 수 있지만, 모델이 잘못 부르면 진짜 주문이 들어가요. 그래서 실행 전에 사람에게 묻는 방법을 5강에서 배워요. 인사나 글 다듬기는 도구가 필요 없고, 모델도 알아서 안 불러요. 도구 설명은 질문할 때마다 모델이 읽는 글이라 토큰이 들어요. 쓰지 않을 도구는 빼 둬요.")

o = d.page("x_next", "6. 실제 상황", "이 도구는 지금 이 파이썬 루프 안에서만 써요")
o.append(big(nbox(96, 250, 520, 170, "cafe_tools.py", RES, "get_price, get_hours, get_total", order=1, fs=38)))
apps = [("agent_loop.py", "TOOLS 표와 루프", A, 300), ("Claude Code", "?", GRAY, 500), ("회사 챗봇", "?", GRAY, 700)]
for k, (h, s_, col, y) in enumerate(apps):
    o.append(big(nbox(1100, y - 40, 724, 150, h, col, s_, order=1 + (k > 0) * 2, fs=38, mono=k == 0)))
    o.append(arrow(624, 335, 1092, y + 35, col, 1 + (k > 0) * 2, 5, 16, dash=k > 0))
o.append(tag(1100, 846, "↑ 앱마다 연결 코드를 또 짜야 해요", ERR, 3, size=30, lead=False, w=724))
o.append(caption(900, "도구를 한 번 만들어 여러 앱이 같이 쓰는 약속이 MCP예요. 2강에서 봐요.", 4, size=32, w=1100))
d.save("x_next", o, "오늘 만든 도구는 agent_loop.py 안의 TOOLS 표에 묶여 있어요. 같은 가격 도구를 Claude Code에서도, 회사 챗봇에서도 쓰고 싶으면 어떻게 할까요. 지금은 앱마다 도구 설명을 만들고, 이름으로 함수를 찾고, 결과를 돌려주는 코드를 또 짜야 해요. 앱이 세 개면 세 번, 도구 묶음이 늘면 그만큼 곱으로 늘어요. 다음 강의는 도구를 가진 쪽과 모델을 쓰는 쪽이 주고받는 말을 하나로 정한 약속, MCP예요. 오늘의 get_price를 열 줄짜리 MCP 서버로 바꿔요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["KeyError: 'get_hours'", "모델이 표에 없는 도구 이름을 보냈어요", "실행 전에 if name not in TOOLS로 확인하고 안내 문장을 돌려줘요"],
           ["TypeError: get_price() got an unexpected keyword argument 'name'", "인자 이름이 달라요", "Args 설명을 분명히, 실행을 try로 감싸 오류 글을 돌려줘요"],
           ["도구를 안 부르고 가격을 지어내요", "도구 설명이 질문과 안 맞거나 비었어요", "docstring 첫 줄에 언제 쓰는 도구인지 적어요"],
           ["인자에 '카페 라떼'처럼 엉뚱한 값", "인자 설명이 없어요", "Args에 고를 수 있는 값을 적어요"],
           ["같은 도구를 계속 불러요", "도구 결과를 대화에 안 붙였어요", "role: tool 메시지를 붙이고 max_steps를 둬요"],
           ["도구를 너무 많이 불러서 멈췄어요.", "max_steps에 닿았어요", "도구 설명과 결과 문장을 확인해요"]],
          "오늘 만난 오류와 이상한 동작을 한 표에 모았어요. 위 두 줄은 파이썬이 실제로 낸 오류 메시지라 그대로 찾으면 돼요. 아래 네 줄은 오류 없이 답이 이상한 경우예요. 대부분은 도구 설명을 고치거나, 결과를 대화에 제대로 붙이면 풀려요.",
          cols=(("메시지·증상", 700), ("원인", 480), ("해결", 548)), fs=25, rowh=112)
d.recap([("함수를 도구로 알려요", "tools=", "ollama.chat(..., tools=[get_price, get_hours])", CALL),
         ("부탁을 꺼내요", "tool_calls", "call.function.name, call.function.arguments", CALL),
         ("이름으로 실행해요", "TOOLS[name]", 'result = TOOLS[name](**args)', RES),
         ("결과를 돌려줘요", "role: tool", '{"role": "tool", "tool_name": name, "content": result}', RES),
         ("끝없이 돌지 않게", "max_steps", "for step in range(1, max_steps + 1):", SET),
         ("없는 이름, 틀린 인자", "if, try", "if name not in TOOLS: / except TypeError", ERR)],
        "2강에서는 오늘의 가격 도구를 MCP 서버로 바꾸고, 클라이언트와 서버 사이에 오가는 JSON을 한 줄씩 읽어요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 함수는 tools=로 알려 주고, 모델의 부탁은 tool_calls에서 꺼내요. 이름으로 함수를 찾는 표와 별표 두 개로 실행하고, 결과는 role이 tool인 메시지로 돌려줘요. 루프에는 max_steps를 두고, 없는 이름과 틀린 인자는 오류 대신 문장으로 돌려줘요. 다음 강의에서는 이 도구를 다른 앱에서도 쓸 수 있게 MCP 서버로 열어요.")
d.cheatsheet("도구 호출 루프 한 장",
             ("코드", CALL, [("tools=[함수, …]", "함수를 도구로 알려요"), ("message.tool_calls", "모델이 부르고 싶은 도구 목록"), ("call.function.name", "도구 이름 (글자)"),
                           ("call.function.arguments", "인자 딕셔너리"), ("TOOLS[name](**args)", "이름으로 찾아 풀어 넣어 실행"), ("role: tool", "도구 결과를 돌려주는 메시지")]),
             ("낱말", DESC, [("도구", "모델이 부를 수 있게 알려 준 함수"), ("JSON 스키마", "이름, 설명, 인자 모양을 적은 JSON"), ("docstring", "첫 줄은 도구 설명, Args는 인자 설명"),
                           ("도구 호출", "모델의 부탁. 실행은 내 코드가"), ("루프", "부탁이 없을 때까지 묻고 실행하고 붙이기"), ("max_steps", "모델을 부르는 횟수 상한")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 오늘 배운 낱말이에요. 2강부터는 이 낱말이 MCP 메시지의 칸 이름으로 다시 나와요. tool_calls는 tools/call, 스키마는 inputSchema가 돼요. 루프 모양은 5강에서 MCP 서버를 붙일 때 그대로 다시 써요.", kw=(360, 260))

PARTS = [("Lightbulb", Q, "들어가기", "made_up", "big"), ("Code", DESC, "도구 알려 주기", "code_tools", "nodoc"), ("Chat", CALL, "한 번 묻기", "one_step", "table"),
         ("Activity", A, "루프 짜기", "loop_code", "no_tool"), ("Warning", ERR, "막아 두기", "max_steps", "bad_args"), ("Star", RES, "실제 상황", "x_total", "x_next")]
WANT = ["cover", "toc", "made_up", "big", "code_tools", "schema", "body", "nodoc", "one_step", "message", "table", "loop_code", "conv", "run_out", "two_tools",
        "no_tool", "max_steps", "no_such", "bad_args", "x_total", "x_when", "x_next", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 라떼 값을 지어내는 모델과 오늘의 큰 그림이에요. 2파트는 함수가 어떤 설명으로 바뀌어 모델에게 가는지 봐요. 3파트는 한 번 물어서 tool_calls를 꺼내요. 4파트는 루프를 짜고 질문 네 개를 넣어 봐요. 5파트는 횟수 상한, 없는 도구, 틀린 인자를 막아요. 6파트는 합계 도구를 더하고, 도구를 언제 쓸지와 다음 강의로 가는 질문이에요.")
