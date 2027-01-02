"""Generates every slide of "도구 호출 직접 짜기" (도구 호출과 MCP 1강) and slides/deck.json.

Story: asked without tools, the model says a 4,500 won note costs 3,000 won. Part 1 shows that and the order of work
(the model requests, my code runs). Part 2 hands it two Python functions: the schema ollama builds from the name, type
hints and docstring, what never reaches the model (the body), and a function with no docstring that gets called with
'우리 문구 스프링노트'. Part 3 asks once: an empty answer and tool_calls, and the TOOLS table with **args. Part 4 is the
loop: the code read line by line, the four messages one question leaves, the four answers (one of them miscopies 4500 as
450), two tools in one step, a greeting that needs no tool. Part 5 handles bad requests: max_steps, a tool name not in the
table, a wrong argument name. Part 6 adds a sum tool that the model picks this time, says when to make a tool, and asks
how other apps could use the same tools (lesson 2, MCP).

Every output is real: tools/gen_responses.py (README, 153-01..03) and tools/gen_slides_extra.py (153-04..12) ran
Ollama 0.40.25 and qwen3:4b-instruct-2507-q4_K_M with temperature 0 and seed 7 on a 4-CPU Linux server (2027-01-02).
153-10 calls get_price(**{"name": "스프링노트"}) in Python without the model, and the notes say so.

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
RUNN = " 오늘 나오는 모델의 답은 모두 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M에 temperature 0, seed 7을 주고 실제로 받은 결과예요."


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


TOOLS_PY = src("shop_tools.py")
LOOP_PY = src("agent_loop.py")
ONE_PY = src("one_step.py")

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
art.append(p(f"position:absolute;left:1120px;top:250px;padding:12px 22px;border-radius:14px;background:#252C3A;border:3px solid #5FD3D9;"
             f"font-family:{MONO};font-size:30px;font-weight:700;color:#DCE6FF;white-space:pre", e("모델"), rise(1)))
art.append(p(f"position:absolute;left:1120px;top:380px;padding:12px 22px;border-radius:14px;background:#252C3A;border:3px solid #C4B2FF;"
             f"font-family:{MONO};font-size:28px;font-weight:700;color:#C4B2FF;white-space:pre", e("get_price {'product': '스프링노트'}"), rise(2)))
art.append(arrow(1170, 330, 1170, 372, "#C4B2FF", 2, 4, 14))
art.append(p(f"position:absolute;left:1120px;top:520px;padding:12px 22px;border-radius:14px;background:#252C3A;border:3px solid #7EE787;"
             f"font-family:{MONO};font-size:28px;font-weight:700;color:#7EE787;white-space:pre", e("스프링노트은(는) 4500원이에요."), rise(3)))
art.append(arrow(1170, 460, 1170, 512, "#7EE787", 3, 4, 14))
d.cover(["도구 호출", "직접 짜기"], ["모델은 요청하고,", "실행은 내 코드가 해요"], art,
        "오늘은 모델이 파이썬 함수를 쓰게 만들어요. 오른쪽 그림을 위에서부터 볼게요. 모델은 스프링노트 가격을 모르니까 get_price를 스프링노트로 실행해 달라고 요청해요. 함수를 실행해서 4500원을 찾는 일은 우리 코드가 해요. 이 과정을 몇 번 반복할지는 모델이 정하고, 너무 많이 반복하지 않게 막는 일은 우리가 해요. 강의가 끝나면 도구 두 개를 한 번에 쓰는 챗봇까지 직접 만들게 돼요.")

# =====================================================================================================================
# part 1: 가격을 지어낸 챗봇
# =====================================================================================================================
ASK0 = '''response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user",
               "content": "우리 문구 스프링노트 한 개 얼마예요? 한 문장으로 답해 주세요."}],
    options={"temperature": 0, "seed": 7},
)
print(response.message.content)'''
o = d.page("made_up", "1. 가격을 지어낸 챗봇", "4,500원인 상품을 3,000원이라고 답했어요")
c = Code(96, 200, 1728, ASK0, title="도구 없이 묻기", fs=32, sid="made_up")
o.append(c.html())
ty = 200 + c.h + 30
t = Term(96, ty, 820, out_rows(O("153-04"), "ai"), fs=36, title="출력", sid="made_up")
o.append(t.html())
o.append(t.box(1, 0, "3,000원", lt(ERR), 1))
m = Code(956, ty, 868, lines_of(TOOLS_PY, 1, 1).replace(', "볼펜": 5000', ", ..."), title="shop_tools.py", fs=28, lh=1.8, sid="made_up")
o.append(f'<div{rise(2)}>' + m.html() + '</div>')
o.append(m.mark(2, 0, '"스프링노트": 4500', RES))
o.append(caption(ty + max(t.h, m.h) + 40, "모델은 우리 상품 목록을 본 적이 없어서, 있을 법한 가격을 지어냈어요.", 3, size=34))
d.save("made_up", o, "LLM API와 프롬프팅 2강에서 쓴 ollama.chat으로 우리 문구의 스프링노트가 얼마인지 물었어요. 모델은 3,000원이라고 답했는데, 오른쪽 shop_tools.py의 가격은 4500원이에요. 고객이 이 답을 보고 주문하면 상담원이 결제 금액이 왜 1,500원 더 많은지 설명해야 해요. 모델이 학습한 글에는 우리 상품 목록이 없어요. 그런데도 모른다고 하지 않고 숫자를 지어냈어요. 가격표를 프롬프트에 모두 붙이는 방법도 있지만, 상품이 많거나 가격이 자주 바뀌면 매번 긴 표를 보내야 해요. 그래서 오늘은 필요한 가격만 찾아 주는 함수를 모델에게 알려 줘요." + RUNN, part=("p1", "가격을 지어낸 챗봇"))

o = d.page("big", "1. 가격을 지어낸 챗봇", "모델은 도구를 요청하고, 내 코드가 실행해요")
o.append(big(nbox(96, 240, 330, 200, "질문", Q, "스프링노트 두 개면 얼마예요?", order=1, fs=40, mono=False), 26))
o.append(arrow(434, 340, 508, 340, Q, 1, 5, 16))
o.append(big(nbox(516, 240, 300, 200, "모델", A, "ollama.chat()", order=1, fs=40, mono=False)))
o.append(big(nbox(1364, 240, 460, 200, "내 코드", RES, 'get_price("스프링노트") 실행', order=3, fs=40, mono=False)))
o.append(arrow(824, 305, 1356, 305, CALL, 2, 5, 16))
o.append(label(1090, 266, "tool_calls: get_price {product: 스프링노트}", CALL, 2, size=24))
o.append(arrow(1356, 375, 824, 375, RES, 4, 5, 16))
o.append(label(1090, 414, 'role: tool "스프링노트은(는) 4500원이에요."', RES, 4, size=24))
o.append(tag(842, 490, "↑ 몇 번 반복할지는 모델이 정해요", A, 5, size=30, lead=False))
o.append(arrow(666, 448, 666, 592, A, 5, 5, 16))
o.append(big(nbox(516, 600, 840, 180, "답", A, "도구를 더 요청하지 않으면 이 글이 답이에요", order=5, fs=40, mono=False)))
o.append(caption(850, "모델은 함수의 이름과 설명만 받아요. 함수를 실행할지는 내 코드가 결정해요.", 5, size=32))
d.save("big", o, "질문 하나가 처리되는 순서예요. 모델은 가격이 필요하면 바로 답하지 않고, get_price를 스프링노트로 실행해 달라고 요청해요. 이 요청은 답의 tool_calls에 들어 있어요. 우리 코드는 요청받은 함수를 실행하고, 결과를 role이 tool인 메시지로 대화에 붙여 다시 보내요. 모델은 결과를 읽고 도구를 더 요청할지, 답을 쓸지 정해요. 도구를 더 요청하지 않으면 그때 쓴 글이 최종 답이에요. 모델이 무엇을 요청하든 실행은 우리 코드가 하니까, 위험한 요청은 실행하기 전에 막을 수 있어요.")

# =====================================================================================================================
# part 2: 도구 알려 주기
# =====================================================================================================================
o = d.page("code_tools", "2. 도구 알려 주기", "타입 힌트와 docstring을 적은 함수가 도구가 돼요")
c = Code(96, 200, 1180, lines_of(TOOLS_PY, 1, 1) + "\n\n" + lines_of(TOOLS_PY, 5, 13), title="shop_tools.py", fs=28, lh=1.75, sid="code_tools")
o.append(c.html())
o.append(c.mark(1, 2, "get_price", CALL))
o.append(c.mark(1, 2, "product: str", DESC))
o.append(side(c, 1, 2, "함수 이름은 도구 이름, 타입 힌트는 인자의 종류", CALL, w=560))
o.append(c.band(2, 3, 3, DESC, 0.30))
o.append(side(c, 2, 3, "첫 줄이 도구 설명", DESC))
o.append(c.band(3, 5, 6, DESC, 0.30))
o.append(side(c, 3, 6, "Args: 아래가 인자 설명", DESC))
o.append(caption(200 + c.h + 40, "모델에게 보낼 설명을 따로 쓰지 않아도 돼요. 함수에 적은 내용으로 만들어져요.", 4, size=32))
d.save("code_tools", o, "shop_tools.py의 get_price예요. 타입 힌트와 docstring을 적은 보통 함수예요. 상품 이름을 받으면 딕셔너리에서 가격을 찾아 문장으로 반환하고, 목록에 없는 상품이면 없다는 문장을 반환해요. 이 함수를 도구로 쓰면 함수 이름이 도구 이름이 되고, docstring의 첫 줄은 도구 설명, Args 아래의 줄은 인자 설명이 돼요. 결과를 숫자 대신 문장으로 반환한 이유는 모델이 읽을 때 어떤 상품의 가격인지 함께 알 수 있어서예요. 운영 시간을 찾는 get_hours도 같은 방법으로 만들었어요.", part=("p2", "도구 알려 주기"))

o = d.page("schema", "2. 도구 알려 주기", "함수를 tools=로 넘기면 이런 JSON 설명이 만들어져요")
c = Code(96, 200, 790, lines_of(TOOLS_PY, 5, 10), title="shop_tools.py", fs=21, lh=2.2, sid="schema")
o.append(c.html())
SP = src("schema.py").split("\n")
s = Code(96, 200 + c.h + 30, 790, SP[4] + "\n\n" + SP[8], title="schema.py (출력하는 줄은 생략)", fs=21, lh=2.2, sid="schema")
o.append(s.html())
rows = [("cmd", "uv run schema.py")] + out_rows(O("153-01"), "json")
t = Term(914, 200, 910, rows, fs=20, lh=1.65, title="터미널", sid="schema")
o.append(t.html())
o.append(c.mark(1, 0, "get_price", CALL))
o.append(t.mark(1, t.find('"name"'), '"get_price"', CALL))
o.append(c.mark(2, 1, "상품 이름을 받아 가격을 알려 줘요.", DESC))
o.append(t.mark(2, t.find('"description"'), '"상품 이름을 받아 가격을 알려 줘요."', DESC))
o.append(c.mark(3, 0, "str", DESC))
o.append(t.mark(3, t.find('"string"'), '"string"', DESC))
o.append(t.mark(4, t.find('"required"') + 1, '"product"', Q))
o.append(t.tag(4, t.find('"required"') + 1, "필수 인자", Q))
o.append(why("함수를 고치면 모델이 받는 설명도 함께 바뀌어요", 5))
d.save("schema", o, "ollama.chat에 함수를 넘기면 ollama 패키지가 오른쪽과 같은 JSON을 만들어 모델에게 보내요. 인자의 이름과 종류를 정해진 형식으로 적은 이 JSON을 JSON 스키마라고 해요. 왼쪽과 오른쪽에서 같은 색으로 칠한 곳이 서로 짝이에요. 함수 이름은 name, docstring 첫 줄은 description, 타입 힌트 str은 string이 됐어요. required에는 필수 인자가 들어가요. ollama 패키지 0.6.5는 기본값이 있는 인자도 required에 넣으니, 안 넣어도 되는 인자라면 설명에 적어 두세요. schema.py가 쓰는 convert_function_to_tool은 이름 앞에 밑줄이 붙은 안쪽 모듈에 있어서, 패키지 버전이 바뀌면 위치가 달라질 수 있어요.")

o = d.page("body", "2. 도구 알려 주기", "함수 안의 코드와 값은 모델에게 가지 않아요")
c = Code(96, 200, 930, lines_of(TOOLS_PY, 2, 2) + "\n\n" + lines_of(TOOLS_PY, 16, 22), title="shop_tools.py", fs=20, lh=2.3, sid="body")
o.append(c.html())
rows = out_rows(O("153-05"), "json")
t = Term(1056, 200, 768, rows, fs=fit_fs(rows, 768, 22), lh=1.5, title="모델이 받는 설명 · get_hours", sid="body")
o.append(t.html())
o.append(c.band(1, 0, 0, GRAY, 0.40))
o.append(c.band(1, 8, 8, GRAY, 0.40))
o.append(c.tag(1, 8, "모델은 못 봐요", INK, gap=18, size=24))
o.append(c.mark(2, 6, "평일 또는 주말", DESC))
o.append(t.mark(2, t.find("평일 또는 주말"), "평일 또는 주말", DESC))
o.append(caption(200 + max(c.h, t.h) + 30, "모델은 HOURS의 내용을 몰라요. '평일 또는 주말'이라는 설명을 읽고 인자를 정해요.", 3))
d.save("body", o, "왼쪽은 get_hours 함수이고, 오른쪽은 모델이 받는 설명이에요. 회색으로 칠한 운영 시간 딕셔너리와 return 줄은 오른쪽에 없어요. 모델은 이름, 설명, 인자의 종류만 읽고 어떤 값을 넣을지 정해요. day 설명에 평일 또는 주말이라고 적어 뒀으니, 4파트에서 토요일을 물으면 모델이 주말로 바꿔 넣어요. 설명을 적지 않으면 어떤 값을 넣는지 다음 장에서 확인해요.")

nodoc = O("153-11").split("\n")
NODOC_PY = 'def price(x: str) -> str:\n    ...  # 안의 코드는 get_price와 같고 docstring이 없어요.'
o = d.page("nodoc", "2. 도구 알려 주기", "설명이 없으면 인자에 엉뚱한 값을 넣어요")
c = Code(96, 200, 1728, NODOC_PY, title="price 도구", fs=36, lh=1.8, sid="nodoc")
o.append(c.html())
ty = 200 + c.h + 40
rows = out_rows(nodoc[0], "json") + [("ai", nodoc[1]), ("ai", nodoc[2])]
t = Term(96, ty, 1728, rows, fs=27, lh=2.1, title="스키마와 \"우리 문구 스프링노트 한 개 얼마예요?\"의 답", sid="nodoc")
o.append(t.html())
hits = [(i, n) for i, (_, row) in enumerate(t.rows) for n in range(row.count('"description": ""'))]
assert len(hits) == 2, hits
for i, n in hits:
    o.append(t.box(1, i, '"description": ""', lt(ERR), 2, nth=n))
o.append(t.box(2, t.find("스프링노트"), "'우리 문구 스프링노트'", lt(ERR), 1))
o.append(caption(ty + t.h + 40, "목록에 있는 이름은 '스프링노트'예요. 설명에 상품 이름 세 개를 적어 두면 그중에서 골라요.", 3, size=34))
d.save("nodoc", o, "안의 코드는 그대로 두고 함수 이름을 price, 인자 이름을 x로 바꾸고 docstring을 뺐어요. 스키마를 보면 설명 두 곳이 모두 비어 있어요. 모델은 이 도구를 요청하면서 x에 질문에 적힌 대로 우리 문구 스프링노트를 넣었어요. 상품 목록에는 스프링노트라고만 있으니, 이 값으로 실행하면 목록에 없다는 문장이 나와요. get_price에는 상품 이름 세 개가 적혀 있어서 모델이 스프링노트를 골라 넣었어요. 도구를 만들 때는 함수와 인자의 이름을 뜻이 보이게 짓고, 어떤 값을 넣는지 설명에 적어 둬요.")

# =====================================================================================================================
# part 3: 모델의 요청 읽기
# =====================================================================================================================
o = d.page("one_step", "3. 모델의 요청 읽기", "도구를 알려 주고 물으면 답 글자가 비어 있어요")
c = Code(96, 200, 1060, ONE_PY, title="one_step.py", fs=23, lh=1.75, sid="one_step")
o.append(c.html())
o.append(c.mark(1, c.find("tools="), "tools=list(TOOLS.values())", CALL))
rows = [("cmd", "uv run one_step.py")] + out_rows(O("153-02"), "ai")
t = Term(1196, 200, 628, rows, fs=fit_fs(rows, 628, 24), lh=1.9, title="터미널", sid="one_step")
o.append(t.html())
o.append(t.box(2, 1, "''", lt(ERR)))
o.append(t.mark(3, 2, "get_price {'product': '스프링노트'}", CALL))
o.append(tag(1196, 200 + t.h + 56, "↑ 가격은 아직 조회하지 않았어요", CALL, 3, size=32, lead=False, w=628))
d.save("one_step", o, "one_step.py는 도구 두 개를 알려 주고 스프링노트 얼마예요를 한 번만 물어요. LLM API와 프롬프팅 2강의 코드에 tools= 한 줄만 추가했어요. TOOLS.values()는 TOOLS에 든 함수 두 개예요. 결과를 보면 답 글자는 빈 따옴표이고, get_price를 product 스프링노트로 실행해 달라는 요청이 왔어요. 이 파일에는 함수를 실행하는 줄이 없어서 가격은 아직 나오지 않아요.", part=("p3", "모델의 요청 읽기"))

o = d.page("message", "3. 모델의 요청 읽기", "모델의 답에는 도구 이름과 인자만 들어 있어요")
rows = out_rows(O("153-06"), "json")
t = Term(96, 200, 1000, rows, fs=30, title="response.message", sid="message")
o.append(t.html())
o.append(t.mark(1, t.find('"role"'), '"assistant"', A))
o.append(t.box(2, t.find('"content"'), '""', lt(ERR)))
o.append(t.rows_band(3, t.find('"tool_calls"'), t.find('"tool_calls"') + 9, CALL, 0.22))
o.append(t.mark(4, t.find('"name"'), '"get_price"', CALL))
o.append(t.mark(4, t.find('"product"'), '"스프링노트"', CALL))
o.append(side(t, 1, t.find('"role"'), "모델이 쓴 메시지", A, size=30))
o.append(side(t, 2, t.find('"content"'), "답 글자는 비어 있어요", ERR, size=30))
o.append(side(t, 3, t.find('"tool_calls"'), "모델이 요청한 도구 목록", CALL, size=30))
o.append(side(t, 4, t.find('"name"'), "call.function.name", CALL, size=30))
o.append(side(t, 4, t.find('"product"'), "call.function.arguments", CALL, size=30))
d.save("message", o, "앞 장에서 받은 응답 메시지를 JSON으로 모두 출력했어요. role이 assistant이니 모델이 쓴 메시지예요. content는 비어 있고 tool_calls 안에 function이 하나 있어요. name이 도구 이름, arguments가 인자 딕셔너리이고, 코드에서는 call.function.name과 call.function.arguments로 꺼내요. tool_calls가 리스트인 이유는 모델이 한 번에 여러 도구를 요청할 때도 있어서예요. 4파트에서 도구 두 개를 함께 요청하는 답을 볼 거예요.")

TABLE_PY = '''TOOLS = {"get_price": get_price, "get_hours": get_hours}

name = call.function.name        # 'get_price'
args = call.function.arguments   # {'product': '스프링노트'}
result = TOOLS[name](**args)     # get_price(product='스프링노트')'''
o = d.page("table", "3. 모델의 요청 읽기", "이름으로 함수를 찾고 **로 인자를 넣어요")
c = Code(96, 200, 1728, TABLE_PY, title="agent_loop.py에서 쓰는 방법", fs=38, lh=1.6, sid="table")
o.append(c.html())
o.append(c.mark(1, 0, '"get_price": get_price', CALL))
o.append(c.mark(2, 4, "TOOLS[name]", CALL))
o.append(c.mark(3, 4, "**args", RES))
ry = 200 + c.h + 140
CH = [("{'product': '스프링노트'}", CALL), ("get_price(product='스프링노트')", RES), ("'스프링노트은(는) 4500원이에요.'", RES)]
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
o.append(why("도구가 늘어도 TOOLS에만 추가하면 되고, 실행하는 줄은 고치지 않아요", 5))
d.save("table", o, "모델이 보낸 도구 이름 get_price는 글자예요. 글자를 함수처럼 호출할 수는 없으니, 이름과 함수를 짝지은 딕셔너리 TOOLS를 만들어 둬요. TOOLS[name]을 쓰면 이름에 맞는 함수가 나와요. 인자는 딕셔너리로 오는데, 앞에 별표 두 개를 붙이면 키와 값을 product='스프링노트'처럼 풀어서 넣어요. 그래서 마지막 줄은 get_price(product='스프링노트')를 실행한 것과 같아요. 주석에 적은 값은 앞 장에서 받은 이름과 인자예요.")

# =====================================================================================================================
# part 4: 반복문 만들기
# =====================================================================================================================
LOOP = lines_of(LOOP_PY, 8, 29)
o = d.page("loop_code", "4. 반복문 만들기", "도구 요청이 없을 때까지 묻고, 실행하고, 결과를 붙여요")
c = Code(96, 196, 1160, LOOP, title="agent_loop.py", fs=20, sid="loop_code")
o.append(c.html())
TW = 520
steps = [(1, c.find("messages = ["), 2, "대화는 질문 하나로 시작해요", Q),
         (2, c.find("response = ollama.chat"), 6, "대화와 도구 목록을 보내요", A),
         (3, c.find("messages.append(response.message)"), 3, "답을 붙이고, 도구 요청이 없으면 끝내요", A),
         (4, c.find("for call in"), 9, "도구를 실행하고 결과를 붙여요", RES)]
for od, i, n, txt, col in steps:
    o.append(c.lsp(od, i, n))
    o.append(tag(c.x + c.w + 32, c.y(i) + (n - 1) * c.fs * c.lh / 2, e(txt), col, od, 26, w=TW))
o.append(lspot_off(5))
o.append(c.mark(5, c.find('return "도구를'), 'return "도구를 너무 많이 불러서 멈췄어요."', SET))
o.append(tag(c.x + c.w + 32, c.y(c.find('return "도구를')), "max_steps번 안에 끝나지 않으면 멈춰요", SET, 5, 26, w=TW))
d.save("loop_code", o, "agent_loop.py의 run 함수를 위에서부터 읽어 볼게요. messages에는 고객의 질문 하나만 들어 있어요. 반복문 안에서 이 대화와 도구 목록을 모델에게 보내요. 모델의 답은 도구 요청이 있든 없든 대화에 붙여요. 다음 번에 모델이 자기가 무엇을 요청했는지 읽어야 하기 때문이에요. 도구 요청이 없으면 그 글을 반환하고 끝내요. 요청이 있으면 TOOLS에서 함수를 찾아 실행하고, 결과를 role이 tool인 메시지로 붙인 다음 다시 물어요. max_steps번을 모두 써도 답이 나오지 않으면 마지막 줄의 안내 문장을 반환해요.", part=("p4", "반복문 만들기"))

conv = [l.split(" | ") for l in O("153-07").split("\n")]
o = d.page("conv", "4. 반복문 만들기", "질문 하나를 처리하는 동안 메시지 네 개가 쌓여요")
ROLEC = {"user": Q, "assistant": A, "tool": RES}
rr, calls = [], 0
for k, (role, mid, content) in enumerate(conv):
    role, mid = role.strip(), mid.strip()
    sub = ""
    if role == "assistant":
        calls += 1
        sub = f'<br><span style="font-family:{SANS};font-size:22px;font-weight:400;color:{SUB}">{["첫", "두"][calls - 1]} 번째 호출</span>'
    rr.append([f'<span style="font-family:{MONO};font-weight:700;color:{ROLEC[role]}">{e(role)}</span>{sub}',
               f'<span style="font-family:{MONO};font-weight:700;color:{CALL if role == "assistant" else RES}">{e(mid)}</span>',
               e(content).replace(" × 2 = ", "&#160;×&#160;2&#160;=&#160;")])
o.append(table(96, 210, 1728, [("role", 300), ("요청한 도구, 실행한 도구", 560), ("content", 868)], rr, fs=28, rowh=120, attrs=STAGGER(1, 120)))
o.append(caption(210 + table_h(rr, 120) + 50, "두 번째로 호출할 때는 대화에 4500원이 있어서 모델이 글로 답했어요.", 2))
d.save("conv", o, "스프링노트 두 개면 얼마예요를 run에 넣고, 끝난 뒤에 대화 리스트를 한 줄씩 출력했어요. 고객의 질문, 모델의 도구 요청, 도구 결과, 모델의 답으로 네 개예요. 모델은 두 번 호출했어요. 첫 번째에는 질문만 읽고 get_price를 요청했고, 두 번째에는 앞의 세 개를 모두 읽고 답을 썼어요. 모델이 앞 대화를 저장해 두지 않으니까 LLM API와 프롬프팅 3강처럼 리스트를 처음부터 다시 보내요. 도구 결과를 붙이는 줄을 빠뜨리면 모델은 가격을 알 수 없어서 같은 도구를 또 요청할 수 있어요.")

out3 = O("153-03")
o = d.page("run_out", "4. 반복문 만들기", "질문마다 모델이 요청한 도구의 수가 달라요")
rows = [("cmd", "uv run agent_loop.py")] + out_rows(out3, "ai")
rows = [(("dim" if k == "ai" and s.startswith("  [") else k), s) for k, s in rows]
rows = [(k if not s.startswith("질문") else "you", s) for k, s in rows]
t = Term(96, 196, 1728, rows, fs=23, lh=1.68, title="터미널", sid="run_out")
o.append(t.html())
i1 = t.find("[1단계] get_price({'product': '스프링노트'})")
o.append(t.mark(1, i1, "get_price({'product': '스프링노트'})", CALL, alpha=0.26))
o.append(t.box(1, t.find("450이나요"), "450이나요", lt(ERR)))
o.append(t.tag(1, t.find("450이나요"), "4500원을 잘못 옮겨 적었어요", ERR, gap=24, size=24))
o.append(t.rows_band(2, t.find("get_hours"), t.find("get_hours") + 1, CALL, 0.20))
o.append(t.tag(2, t.find("get_hours"), "한 번에 도구 두 개", CALL, size=24))
o.append(t.rows_band(3, t.find("질문: 안녕하세요!"), t.find("답: 안녕하세요!"), GRAY, 0.30))
o.append(t.tag(3, t.find("질문: 안녕하세요!"), "도구 없이 바로 답", A, size=24))
o.append(caption(196 + t.h + 32, "코드는 모두 같아요. 어떤 도구를 몇 번 쓸지는 모델이 질문을 읽고 정했어요.", 4))
d.save("run_out", o, "agent_loop.py를 실행하면 질문 네 개를 차례로 처리해요. 회색 줄은 도구를 실행할 때마다 남긴 기록이에요. 첫 번째 답을 자세히 보세요. 도구는 4500원이라고 정확히 알려 줬는데, 모델은 한 개 가격을 450이나요라고 적었어요. 합계 9000원은 맞아요. 같은 설정으로 두 번 더 실행했을 때는 4500원이라고 바르게 적었어요. 도구가 맞는 값을 줘도 마지막 글은 모델이 쓰니까, 결제 금액은 모델의 글에서 읽지 말고 도구가 반환한 값을 따로 보여 줘요. 두 번째 질문에는 도구 두 개를 함께 요청했고, 인사에는 도구를 쓰지 않았어요. 답 끝의 이모지도 모델이 쓴 그대로예요.")

o = d.page("two_tools", "4. 반복문 만들기", "도구 두 개를 함께 요청하고, 토요일은 주말로 바꿔 넣었어요")
blk = out3.split("\n\n")[1]
rows = out_rows(blk, "ai")
rows = [(("dim" if s.startswith("  [") else "you" if s.startswith("질문") else k), s) for k, s in rows]
t = Term(96, 200, 1728, rows, fs=34, lh=1.6, title="터미널 · 두 번째 질문", sid="two_tools")
o.append(t.html())
o.append(t.mark(1, 0, "토요일", Q))
o.append(t.mark(2, 1, "{'day': '주말'}", CALL, alpha=0.26))
o.append(t.mark(3, 2, "{'product': '볼펜'}", CALL, alpha=0.26))
o.append(t.tag(3, 2, "같은 [1단계]", CALL, gap=24, size=28))
hy = 200 + t.h + 40
H5 = O("153-05").split("\n")
k5 = [i for i, l in enumerate(H5) if '"day": {' in l][0]
s = Term(96, hy, 900, out_rows("\n".join(l[8:] for l in H5[k5:k5 + 4]), "json"), fs=30, title="get_hours 설명에서", sid="two_tools")
o.append(f'<div{rise(2)}>' + s.html() + '</div>')
o.append(s.mark(2, 2, "평일 또는 주말", DESC))
o.append(tag(1028, s.y(2), "이 설명을 읽고 토요일을 주말로 바꿨어요", DESC, 2, size=30, w=796))
o.append(caption(hy + s.h + 40, "도구 두 개를 모두 실행하고 나서 다시 묻기 때문에 둘 다 [1단계]예요.", 4, size=34))
d.save("two_tools", o, "두 번째 질문만 크게 볼게요. 질문 하나로 수령 창구 운영 시간과 볼펜 가격을 물었더니, 모델이 답 하나에 도구 요청 두 개를 넣었어요. 안쪽 반복문이 둘을 차례로 실행하고 결과를 모두 붙인 다음에 다시 물어서, 기록에는 둘 다 1단계로 나와요. 인자도 확인해 보세요. 고객은 토요일이라고 했는데 모델은 주말을 넣었어요. 아래에 있는 day 설명에 평일 또는 주말이라고 적혀 있어서예요. 설명에 이 말이 없었다면 토요일을 그대로 넣었을 수도 있고, 그러면 get_hours는 운영 시간을 찾지 못해요.")

blk4 = out3.split("\n\n")[3].split("\n")
blk3 = out3.split("\n\n")[2].split("\n")
assert "get_price({'product': '미니 스프링노트'})" in blk3[1] and not blk4[1].startswith("  [")
o = d.page("no_tool", "4. 반복문 만들기", "인사에는 도구를 쓰지 않고, 없는 상품은 도구로 확인했어요")
items = [bubble_flow(blk4[0].split(": ", 1)[1] + "  →  " + blk4[1].split(": ", 1)[1], who="인사 · 도구를 요청하지 않았어요", color=A, order=1, fs=34)]
o.append(stack(96, 200, 1728, items, 24))
rows = [("you", blk3[0]), ("dim", blk3[1]), ("ai", blk3[2])]
t = Term(96, 372, 1728, rows, fs=29, lh=1.6, title="터미널 · 세 번째 질문", sid="no_tool")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(2, t.find("상품 목록에 없어요"), "상품 목록에 없어요.", RES))
o.append(t.mark(3, t.find("형광펜, 스프링노트, 볼펜"), "형광펜, 스프링노트, 볼펜", DESC))
D1 = [l.strip() for l in O("153-01").split("\n") if "형광펜" in l][0]
sy = 372 + t.h + 30
s = Term(96, sy, 1728, out_rows(D1, "json"), fs=36, lh=1.6, title="get_price 설명에서", sid="no_tool")
o.append(f'<div{rise(3)}>' + s.html() + '</div>')
o.append(s.mark(3, 0, "형광펜, 스프링노트, 볼펜", DESC))
o.append(tag(96, sy + s.h + 44, "↑ 답에 나온 상품 세 개는 이 설명에서 읽은 것이에요", DESC, 3, size=32, lead=False))
d.save("no_tool", o, "안녕하세요라고 인사하면 모델은 도구를 요청하지 않고 바로 답해요. 아래는 미니 스프링노트가 있는지 물은 질문이에요. 이번에는 get_price를 요청했고, 도구는 목록에 없다는 문장만 반환했어요. 그런데 답에는 형광펜, 스프링노트, 볼펜이 적혀 있어요. 도구 결과에 없던 이름이에요. 맨 아래의 인자 설명에 상품 세 개를 적어 둔 것을 모델이 읽고 답에 썼어요. 도구 설명도 모델에게는 답에 쓸 수 있는 정보예요. 그래서 상품을 추가하거나 빼면 도구 설명도 함께 고쳐야 해요.")

# =====================================================================================================================
# part 5: 잘못된 요청 처리하기
# =====================================================================================================================
o = d.page("max_steps", "5. 잘못된 요청 처리하기", "max_steps를 다 쓰면 답 대신 안내 문장이 나와요")
c = Code(96, 200, 1728, 'print("답:", run("스프링노트 두 개면 얼마예요?", max_steps=1))', title="max_steps를 1로", fs=44, lh=1.8, sid="max_steps")
o.append(c.html())
o.append(c.mark(1, 0, "max_steps=1", SET))
rows = out_rows(O("153-08"), "ai")
t = Term(96, 200 + c.h + 40, 1728, rows, fs=fit_fs(rows, 1728, 44), lh=1.9, title="출력", sid="max_steps")
o.append(t.html())
o.append(t.mark(2, 0, "get_price({'product': '스프링노트'})", CALL))
o.append(t.box(3, 1, "도구를 너무 많이 불러서 멈췄어요.", lt(SET), 4))
o.append(caption(200 + c.h + 40 + t.h + 56, "도구 결과는 받았지만 모델을 한 번만 호출하게 해서 다시 묻지 못했어요.", 4, size=34))
o.append(why("모델이 같은 도구를 계속 요청해도 요금과 시간이 끝없이 늘지 않아요", 5))
d.save("max_steps", o, "max_steps는 질문 하나에 모델을 몇 번까지 호출할지 정하는 값이에요. 일부러 1로 실행해 봤어요. 도구를 실행하고 결과도 붙였는데, 모델을 호출할 횟수가 남지 않아서 결과를 모델에게 보내지 못했어요. 그래서 안내 문장이 나왔어요. 이 제한이 없으면 모델이 같은 도구를 계속 요청할 때 프로그램이 끝나지 않고, 유료 API라면 호출할 때마다 요금이 나와요. 기본값 5는 오늘 질문에 넉넉하게 고른 값이에요. 회사에서는 실제 질문이 몇 번 만에 끝나는지 기록을 보고 정하고, 제한에 걸린 질문은 상담원에게 넘겨요.", part=("p5", "잘못된 요청 처리하기"))

e9 = O("153-09").split("\n\n")
o = d.page("no_such", "5. 잘못된 요청 처리하기", "없는 도구를 요청하면 오류 대신 안내 문장을 보내요")
CHK = lines_of(LOOP_PY, 23, 26)
c = Code(96, 200, 1728, "\n".join(l[12:] for l in CHK.split("\n")), title="agent_loop.py", fs=32, lh=1.6, sid="no_such")
o.append(c.html())
o.append(c.band(1, 0, 1, RES, 0.25))
ty = 200 + c.h + 30
t1 = Term(96, ty, 1728, out_rows(e9[0].split("\n", 1)[1], "ai"), fs=32, lh=1.6, title="모델에게 도구 두 개를 알렸는데 TOOLS에는 get_price만 있을 때", sid="no_such")
o.append(t1.html())
o.append(t1.mark(2, 0, "get_hours이라는 도구는 없어요.", RES))
t2 = Term(96, ty + t1.h + 24, 1728, out_rows(e9[1].split("\n", 1)[1], "ai"), fs=32, lh=1.6, title="이름을 확인하는 if를 뺐을 때", sid="no_such")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.box(4, 0, "KeyError: 'get_hours'", lt(ERR)))
d.save("no_such", o, "모델이 요청한 도구가 TOOLS에 없는 경우예요. 모델에게는 도구 두 개를 알려 주고 TOOLS에는 get_price만 넣은 다음, 토요일 운영 시간을 물었어요. 위쪽은 run처럼 이름을 먼저 확인한 결과예요. 도구가 없다는 문장을 결과로 보냈더니, 모델이 그 글을 읽고 안내할 수 없다고 답했어요. 아래쪽은 확인하는 if를 뺀 결과예요. TOOLS[name]에서 KeyError가 나서 프로그램이 멈췄어요. 새 도구를 만들고 TOOLS에 추가하는 것을 잊었거나, 모델이 알려 주지 않은 이름을 적었을 때 이런 오류가 나요.")

FIX = '''try:
    result = TOOLS[name](**args)
except TypeError as e:
    result = f"인자가 잘못됐어요: {e}"'''
o = d.page("bad_args", "5. 잘못된 요청 처리하기", "인자 이름이 틀리면 오류 글을 결과로 보내요")
t = Term(96, 200, 1728, [("py", "get_price(**{'name': '스프링노트'})")] + out_rows(O("153-10")), fs=36, lh=1.6, title="파이썬", sid="bad_args")
o.append(t.html())
o.append(t.mark(1, 0, "'name'", ERR))
o.append(t.box(2, 1, "unexpected keyword argument 'name'", lt(ERR)))
fx = Code(96, 200 + t.h + 40, 1728, FIX, title="고치기", fs=36, lh=1.7, sid="bad_args")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(fx.mark(4, 3, 'f"인자가 잘못됐어요: {e}"', RES))
o.append(caption(200 + t.h + 40 + fx.h + 40, "모델이 오류 글을 읽으면 인자를 product로 고쳐 다시 요청할 수 있어요.", 4, size=34))
d.save("bad_args", o, "이번에는 모델이 인자 이름을 product가 아니라 name으로 보낸 경우를 가정했어요. 모델을 호출하지 않고 파이썬에서 get_price에 name을 직접 넣어 받은 오류예요. get_price에는 name이라는 인자가 없어서 TypeError가 나고 프로그램이 멈춰요. 아래처럼 실행하는 줄을 try로 감싸고 오류 글을 도구 결과로 보내면, 모델이 읽고 인자를 고쳐 다시 요청할 수 있어요. 실습 4번에서 앞 장의 이름 확인과 이 try를 합쳐 run_tool 함수로 만들어요.")

# =====================================================================================================================
# part 6: 실무에서 쓰기
# =====================================================================================================================
TOTAL = '''def get_total(product: str, count: int) -> str:
    """상품 이름과 개수를 받아 합계 금액을 계산해요. 여러 개의 값을 물으면 이 도구를 써요.'''
o = d.page("x_total", "6. 실무에서 쓰기", "합계 도구를 추가하니 모델이 이 도구를 골랐어요")
c = Code(96, 200, 1728, TOTAL, title="get_total 도구 (안에서 가격과 개수를 곱해요)", fs=32, lh=1.7, sid="x_total")
o.append(c.html())
o.append(c.mark(1, 1, "여러 개의 값을 물으면 이 도구를 써요.", DESC))
rows = [("you", "질문: 스프링노트 3개랑 형광펜 2개면 각각 얼마예요?")] + [(("dim" if s.startswith("  [") else "ai"), s) for s in O("153-12").split("\n")]
t = Term(96, 200 + c.h + 30, 1728, rows, fs=29, lh=1.6, title="출력 · TOOLS에 도구 세 개를 넣었을 때", sid="x_total")
o.append(t.html())
for i in [j for j, (_, s) in enumerate(t.rows) if "get_total(" in s]:
    o.append(t.mark(2, i, t.rows[i][1].split("] ")[1].split(" →")[0], CALL, alpha=0.26))
o.append(t.mark(3, t.find("답:"), "13500원", RES))
o.append(t.mark(3, t.find("답:"), "8000원", RES))
o.append(caption(200 + c.h + 30 + t.h + 40, "합계는 코드가 계산했어요. 하지만 이 도구를 고를지는 모델이 정하니, 주문 금액은 서버에서 다시 계산해요.", 4, size=32))
d.save("x_total", o, "앞에서는 두 개 가격을 모델이 직접 곱했어요. 이번에는 상품과 개수를 받아 합계를 계산하는 get_total을 TOOLS에 추가하고, 설명에 여러 개의 값을 물으면 이 도구를 쓰라고 적었어요. 모델은 get_total을 상품마다 한 번씩 요청했고, 답에 있는 13500원과 8000원은 모두 코드가 계산한 값이에요. 그래도 모델이 늘 이 도구를 고르는 것은 아니에요. 설명을 적어 둬도 get_price를 요청해서 직접 곱할 수 있어요. 주문을 저장할 때 내는 금액은 모델의 답을 쓰지 않고 서버 코드에서 계산해요. 3강의 주문 도구를 그렇게 만들어요.", part=("p6", "실무에서 쓰기"))

o = d.page("x_when", "6. 실무에서 쓰기", "모르는 값을 조회하고 정확히 계산할 때 도구를 만들어요")
rr = [["우리 쇼핑몰의 정보", "가격, 운영 시간, 재고", "모델이 학습한 글에 없어요"],
      ["계속 바뀌는 값", "주문 상태, 배송 위치", "질문을 받았을 때 조회해야 해요"],
      ["틀리면 안 되는 계산", "합계, 할인, 날짜", "코드로 계산해야 결과가 늘 같아요"],
      ["데이터를 바꾸는 일", "주문, 취소, 환불", "실행하기 전에 사람이 확인해요 (5강)"],
      ["만들지 않는 일", "인사, 글 다듬기, 요약", "대화에 있는 글만으로 할 수 있어요"]]
o.append(table(96, 210, 1728, [("하려는 일", 440), ("예", 560), ("이유", 728)], rr, fs=30, rowh=110,
               colors={(0, 0): RES, (1, 0): RES, (2, 0): RES, (3, 0): SET, (4, 0): GRAY}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 110) + 40, "모델이 넣은 인자는 실행하기 전에 범위를 검사하고, 고객 번호는 로그인 정보에서 가져와요.", 2))
d.save("x_when", o, "어떤 일을 도구로 만들지 정리한 표예요. 우리 쇼핑몰의 정보나 계속 바뀌는 값은 도구로 조회하고, 합계처럼 틀리면 안 되는 계산은 도구 안에서 해요. 주문이나 환불처럼 데이터를 바꾸는 도구도 만들 수 있는데, 모델이 잘못 요청하면 실제 주문이 들어가요. 그래서 실행하기 전에 사람이 확인하는 방법을 5강에서 배워요. 회사에서는 모델이 넣은 인자도 검사해요. 개수에 음수가 들어오면 막고, 고객 번호는 모델에게 묻지 않고 로그인 정보에서 가져와요. 도구 설명은 질문할 때마다 입력 토큰으로 계산되니 쓰지 않는 도구는 목록에서 빼 둬요.")

o = d.page("x_next", "6. 실무에서 쓰기", "지금은 이 파이썬 파일에서만 도구를 쓸 수 있어요")
o.append(big(nbox(96, 250, 520, 170, "shop_tools.py", RES, "get_price, get_hours", order=1, fs=38)))
apps = [("agent_loop.py", "TOOLS와 반복문", A, 300), ("Claude Code", "연결 코드 없음", GRAY, 500), ("회사 챗봇", "연결 코드 없음", GRAY, 700)]
for k, (h, s_, col, y) in enumerate(apps):
    o.append(big(nbox(1100, y - 40, 724, 150, h, col, s_, order=1 + (k > 0) * 2, fs=38, mono=k == 0)))
    o.append(arrow(624, 335, 1092, y + 35, col, 1 + (k > 0) * 2, 5, 16, dash=k > 0))
o.append(tag(1100, 846, "↑ 앱마다 연결 코드를 또 만들어야 해요", ERR, 3, size=30, lead=False, w=724))
o.append(caption(900, "도구를 한 번 만들어 여러 앱에서 쓰는 방법은 2강의 MCP에서 배워요.", 4, size=32, w=1100))
d.save("x_next", o, "오늘 만든 도구는 agent_loop.py의 TOOLS에 등록해서 썼어요. 같은 가격 조회를 Claude Code나 회사 챗봇에서도 쓰려면, 앱마다 도구 설명을 만들고 함수를 찾아 실행하고 결과를 보내는 코드를 또 만들어야 해요. 앱이 세 개면 같은 일을 세 번 하게 돼요. 다음 강의에서는 도구를 가진 쪽과 모델을 쓰는 쪽이 메시지를 주고받는 규칙인 MCP를 배우고, 오늘의 get_price를 MCP 서버로 바꿔요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["KeyError: 'get_hours'", "TOOLS에 없는 도구 이름이 왔어요", "if name not in TOOLS로 먼저 확인하고, 빠진 도구를 등록해요"],
           ["TypeError: get_price() got an unexpected keyword argument 'name'", "인자 이름이 달라요", "try로 실행해 오류 글을 보내고, Args 설명을 적어요"],
           ["도구를 요청하지 않고 가격을 지어내요", "도구 설명이 질문과 맞지 않거나 비었어요", "docstring 첫 줄에 언제 쓰는 도구인지 적어요"],
           ["인자에 '우리 문구 스프링노트'처럼 없는 이름이 들어와요", "인자 설명이 없어요", "Args에 넣을 수 있는 값을 적어요"],
           ["같은 도구를 계속 요청해요", "도구 결과를 대화에 붙이지 않았어요", "role이 tool인 메시지를 붙이는 줄을 확인해요"],
           ["도구를 너무 많이 불러서 멈췄어요.", "max_steps번 안에 답이 나오지 않았어요", "도구 설명과 결과 문장을 확인해요"]],
          "오늘 나온 오류와 증상을 모은 표예요. 위의 두 줄은 파이썬이 낸 오류 메시지라서 화면에 나온 글자로 찾으면 돼요. 아래 네 줄은 오류 없이 답이 이상하거나 끝나지 않는 경우예요. 이때는 도구 설명을 먼저 읽어 보고, 도구 결과가 대화에 붙었는지 확인해요.",
          cols=(("메시지·증상", 700), ("원인", 480), ("해결", 548)), fs=25, rowh=112)
d.recap([("함수를 도구로 알려 줄 때", "tools=", "ollama.chat(..., tools=[get_price, get_hours])", CALL),
         ("모델의 요청을 꺼낼 때", "tool_calls", "call.function.name, call.function.arguments", CALL),
         ("요청한 함수를 실행할 때", "TOOLS[name]", 'result = TOOLS[name](**args)', RES),
         ("결과를 모델에게 보낼 때", "role: tool", '{"role": "tool", "tool_name": name, "content": result}', RES),
         ("호출 횟수를 제한할 때", "max_steps", "for step in range(1, max_steps + 1):", SET),
         ("요청이 잘못됐을 때", "if, try", "if name not in TOOLS: / except TypeError as e:", ERR)],
        "2강에서는 오늘의 가격 도구를 MCP 서버로 바꾸고, 클라이언트와 서버가 주고받는 JSON을 읽어요.",
        "오늘 쓴 코드를 상황별로 정리했어요. 함수는 tools=로 알려 주고, 모델의 요청은 tool_calls에서 꺼내요. TOOLS에서 이름으로 함수를 찾아 실행하고, 결과는 role이 tool인 메시지로 붙여요. 모델을 호출하는 횟수는 max_steps로 제한해요. 없는 이름이나 틀린 인자가 오면 이유를 글로 적어 모델에게 보내요. 다음 강의에서는 이 도구를 다른 앱에서도 쓰게 MCP 서버로 만들어요.")
d.cheatsheet("도구 호출 한 장 요약",
             ("코드", CALL, [("tools=[함수, …]", "함수를 도구로 알려 줘요"), ("message.tool_calls", "모델이 요청한 도구 목록이에요"), ("call.function.name", "도구 이름이고 종류는 글자예요"),
                           ("call.function.arguments", "인자가 든 딕셔너리예요"), ("TOOLS[name](**args)", "이름으로 함수를 찾아 실행해요"), ("role: tool", "도구 결과를 담은 메시지예요")]),
             ("용어", DESC, [("도구", "모델이 쓸 수 있게 알려 준 함수"), ("도구 호출", "도구 이름과 인자를 적은 모델의 요청"), ("JSON 스키마", "이름, 설명, 인자의 종류를 적은 JSON"),
                           ("docstring", "첫 줄은 도구 설명, Args는 인자 설명"), ("반복", "도구 요청이 없을 때까지 다시 묻기"), ("max_steps", "모델을 호출하는 횟수의 제한")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 오늘 나온 용어예요. 2강의 MCP 메시지에도 비슷한 이름이 나와요. tool_calls에 적힌 요청은 tools/call이라는 메시지로 보내고, 인자의 종류는 inputSchema에 적어요. 오늘 만든 반복문은 5강에서 MCP 서버를 연결할 때 다시 써요.", kw=(360, 260))

PARTS = [("Lightbulb", Q, "가격을 지어낸 챗봇", "made_up", "big"), ("Code", DESC, "도구 알려 주기", "code_tools", "nodoc"), ("Chat", CALL, "모델의 요청 읽기", "one_step", "table"),
         ("Activity", A, "반복문 만들기", "loop_code", "no_tool"), ("Warning", ERR, "잘못된 요청 처리하기", "max_steps", "bad_args"), ("Star", RES, "실무에서 쓰기", "x_total", "x_next")]
WANT = ["cover", "toc", "made_up", "big", "code_tools", "schema", "body", "nodoc", "one_step", "message", "table", "loop_code", "conv", "run_out", "two_tools",
        "no_tool", "max_steps", "no_such", "bad_args", "x_total", "x_when", "x_next", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 가격을 지어낸 챗봇을 보고, 도구를 쓰면 무엇이 달라지는지 확인해요. 2파트에서는 함수가 어떤 설명으로 바뀌어 모델에게 가는지 보고, 3파트에서는 한 번만 물어서 모델의 요청을 꺼내요. 4파트에서는 답이 나올 때까지 반복하는 코드를 만들어 질문 네 개를 넣어 봐요. 5파트에서는 호출 횟수를 제한하고 없는 도구와 틀린 인자를 처리해요. 6파트에서는 합계 도구를 추가하고, 어떤 일을 도구로 만들지 정해요.")
