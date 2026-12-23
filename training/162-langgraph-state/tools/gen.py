"""Generates every slide of "LangGraph 1: 상태와 분기" (LangChain과 LangGraph 5강) and slides/deck.json.

Story: the 4강 agent is a loop whose next step the model picks. A review reply has a fixed route (classify, then a set
thank-you or a model-written apology), so we draw that route ourselves. Part 1 shows the agent's own graph and the state
dict that travels through nodes. Part 2 is the TypedDict state and nodes that return only the keys they change. Part 3
wires edges, the routing function and add_conditional_edges, runs three reviews and prints the Mermaid text. Part 4 watches
one node at a time with stream (updates and values). Part 5 is MessagesState, InMemorySaver and thread_id. Part 6 compares
create_agent with StateGraph and shows three errors and one silent mistake. Part 7 routes customer questions to desks,
and one question goes to the wrong desk because the classification was wrong.

Every terminal line is real: tools/gen_responses.py (README answers, 162-01..04) and tools/gen_slides_extra.py
(162-05..15) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langchain-ollama 1.2.0 and
langgraph 1.3.5. The error cases (162-08..11, 162-15) and the agent graph (162-05) do not call the model.

Layout rules (Stageshow SKILL.md, references/craft, framing, annotations, teaching, read for this deck):
1. one focal object a slide: the code, the terminal or one graph drawing; a small diagram on the side is a satellite
2. terms sit on the code as leader tags and tints, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (shared with 1~4강): user input orange, model answer teal, messages and prompts blue,
   tools purple, graph state and nodes green, errors red, settings (checkpointer, stream_mode) magenta
5. a comparison changes one thing (updates and values on the same review, table-1 and table-2 with the same question)
Highlights come from tools/HIGHLIGHT.md: lspot with a diagram that grows, MARK pairs, WIPE, STAGGER, ring, box, shake.
No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "LangGraph 1: 상태와 분기", subject="LangChain과 LangGraph", n=5)
O = lambda k: read_out(HERE, k).replace("\t", "    ")  # noqa: E731
Q, A, MSG, TOOL, ST, ERR, SET = OR, TEAL, BL, PUR, GR, RED, MAG
RUNN = " 출력은 Ollama 0.40.25, langchain 1.7.0, langgraph 1.3.5와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 같은 모델이라도 답 글자는 컴퓨터에 따라 조금 달라요."
RUN0 = " 출력은 langgraph 1.3.5로 실제로 받은 결과예요. 이 장의 코드는 모델을 부르지 않아요."


def svg_line(order, x1, y1, x2, y2, color, dash=True, width=4, head=16):
    """An arrow, dashed by default (a route the code picks at run time)."""
    return arrow(x1, y1, x2, y2, color, order, width, head, dash=dash)


def pill(x, y, text, color, order=None, fs=24):
    """START and END: a filled pill centred on (x, y)."""
    return dot(x, y, text, color, fade(order) if order else "", fs=fs)


def state_card(x, y, w, h, head, rows, new, order):
    """One state dict drawn as a card: rows = [(key, value or None)]. The key in new gets a green band."""
    body = ""
    for k, v in rows:
        bg = "background:rgba(31,138,76,.14);" if k == new else ""
        val = (p(f"flex:1;font-size:30px;line-height:1.4;color:{INK};word-break:keep-all", e(v)) if v is not None
               else p(f"flex:1;font-size:30px;line-height:1.4;color:{GRAY}", "아직 없음"))
        body += (f'<div style="display:flex;flex-direction:row;gap:18px;padding:16px 16px;border-radius:8px;{bg}">'
                 + p(f"width:112px;flex:none;font-family:{MONO};font-size:30px;font-weight:700;line-height:1.4;color:{ST if v is not None else GRAY}", e(k)) + val + '</div>')
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:20px 20px;border-radius:16px;'
            f'background:#FFFFFF;border:3px solid {ST};display:flex;flex-direction:column;gap:6px">'
            + p(f"font-size:28px;font-weight:700;color:{SUB};margin-bottom:6px", e(head)) + body + '</div>')


# =====================================================================================================================
# cover
# =====================================================================================================================
LG = "#7EE787"
art = [pill(1460, 250, "START", "#5A6478", 1),
       f'<div{rise(1)} style="position:absolute;left:1330px;top:320px;width:260px;height:90px;box-sizing:border-box;border-radius:14px;border:3px solid {LG};background:#252C3A;'
       f'display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{LG}", "classify") + '</div>',
       arrow(1460, 272, 1460, 314, "#8B949E", 1, 4, 14)]
for k, (x, name) in enumerate(((1130, "thank"), (1490, "apologize"))):
    art.append(f'<div{rise(2)}{DELAY(k * 120)} style="position:absolute;left:{x}px;top:560px;width:300px;height:90px;box-sizing:border-box;border-radius:14px;border:3px solid {LG};background:#252C3A;'
               f'display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{LG}", name) + '</div>')
art.append(arrow(1410, 416, 1300, 552, LG, 2, 4, 16, dash=True))
art.append(arrow(1510, 416, 1620, 552, LG, 2, 4, 16, dash=True))
art.append(p(f"position:absolute;left:1282px;top:452px;font-size:26px;font-weight:700;color:#BFC6D4", "좋음", fade(3)))
art.append(p(f"position:absolute;left:1600px;top:452px;font-size:26px;font-weight:700;color:#BFC6D4;white-space:nowrap", "나쁨, 섞임", fade(3)))
d.cover(["LangGraph로", "흐름을 그려요"], ["상태를 들고 노드를 지나고,", "조건에 따라 길을 골라요"], art,
        "4강에서는 create_agent 한 줄로 에이전트를 만들었어요. 모델이 도구를 고르고, 다시 묻는 반복이었죠. 오늘은 그 반복 대신 일의 순서를 내가 직접 그려요. 오른쪽 그림이 오늘 만들 리뷰 답글 그래프예요. 리뷰를 분류하고, 좋은 리뷰면 정해 둔 인사를, 나쁘거나 섞인 리뷰면 모델이 쓴 사과를 달아요. 뒤에서는 손님 자리마다 대화를 따로 기억하는 주문 도우미도 만들어요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("agent_loop", "1. 들어가기", "4강 에이전트도 안에서는 모델과 도구가 오가는 그래프예요")
rows = [("py", "print(agent.get_graph().draw_mermaid())")] + out_rows(O("162-05"))
t = Term(96, 200, 1000, rows, fs=20, title="파이썬 · 4강 카페 안내 에이전트", sid="agent_loop")
o.append(t.html())
o.append(t.rows_band(1, t.find("model -.-> tools"), t.find("tools -.-> model"), TOOL, 0.32))
o.append(t.rows_band(2, t.find("model -.-> __end__"), t.find("model -.-> __end__"), A, 0.32))
o.append(pill(1460, 236, "START", SLATE, 1))
o.append(arrow(1460, 258, 1460, 330, SLATE, 1, 4, 14))
o.append(nbox(1310, 336, 300, 120, "model", A, "다음 할 일을 골라요", order=1, fs=32))
o.append(nbox(1310, 620, 300, 120, "tools", TOOL, "get_price, get_hours", order=1, fs=32))
o.append(svg_line(1, 1420, 462, 1420, 612, TOOL))
o.append(svg_line(1, 1500, 612, 1500, 464, TOOL))
o.append(pill(1760, 396, "END", SLATE, 2))
o.append(svg_line(2, 1618, 396, 1710, 396, A))
o.append(caption(t.top + t.h + 44, "model에서 나가는 점선 둘은 모델이 골라요. 도구를 부를지, 끝낼지를 매번 정해요.", 3))
d.save("agent_loop", o, "4강에서 create_agent로 만든 카페 안내 에이전트를 기억하죠. 그 에이전트에 get_graph().draw_mermaid()를 부르면 안의 모양을 글자로 찍어 줘요. model 노드와 tools 노드가 있고, 점선 세 개로 이어져 있어요. 점선은 실행할 때 골라 가는 길이에요. 모델이 도구를 부르면 tools로 갔다가 다시 model로 오고, 답을 다 썼으면 끝으로 가요. 어느 길로 갈지는 모델이 매번 정해요. 오늘은 이런 그림을 내가 직접 그려요." + RUN0, part=("p1", "들어가기"))

o = d.page("want", "1. 들어가기", "리뷰 답글은 갈 길이 정해진 일이에요")
o.append(nbox(96, 440, 320, 180, "리뷰", Q, "손님이 쓴 글", order=1, fs=42, mono=False))
o.append(arrow(424, 530, 532, 530, ST, 1))
o.append(nbox(540, 440, 360, 180, "분류", ST, "좋음, 나쁨, 섞임", order=1, fs=42, mono=False))
o.append(tag(540, 406, "모델 1번", A, 1, size=28, lead=False))
o.append(arrow(908, 490, 1256, 330, ST, 2, 5, 18))
o.append(nbox(1264, 230, 560, 180, "정해 둔 인사", ST, "모델을 부르지 않아요", order=2, fs=42, mono=False))
o.append(label(1070, 415, "좋음", ST, 2, size=30, mono=False))
o.append(arrow(908, 570, 1256, 730, A, 3, 5, 18))
o.append(nbox(1264, 650, 560, 180, "사과 답글", A, "모델이 한 번 더 써요", order=3, fs=42, mono=False))
o.append(label(1070, 645, "나쁨, 섞임", A, 3, size=30, mono=False))
o.append(caption(886, "이 순서는 리뷰가 몇 개든 늘 같아요. 모델에게 맡기지 않고 코드로 정해 두고 싶어요.", 4))
d.save("want", o, "오늘 만들 일은 카페 리뷰에 답글 달기예요. 순서가 늘 같아요. 먼저 리뷰를 좋음, 나쁨, 섞임으로 분류해요. 좋은 리뷰에는 사장님이 정해 둔 인사 한 줄을 달아서 모델을 부르지 않아요. 나쁘거나 섞인 리뷰에는 모델이 리뷰에 맞는 사과 답글을 써요. 이걸 4강 에이전트에 맡기면 모델이 분류를 건너뛰거나 좋은 리뷰에도 답글을 새로 쓸 수 있어요. 순서가 정해진 일은 순서를 코드로 적어 두는 편이 결과를 예측하기 쉬워요.")

o = d.page("big", "1. 들어가기", "상태 딕셔너리 하나가 노드를 차례로 지나가요")
vals = O("162-07").split("\n")
o.append(pill(356, 250, "START", SLATE, 1))
o.append(arrow(418, 250, 812, 250, ST, 2))
o.append(nbox(820, 205, 280, 90, "classify", ST, order=2, fs=30))
o.append(arrow(1108, 250, 1416, 250, ST, 3))
o.append(nbox(1424, 205, 280, 90, "thank", ST, order=3, fs=30))
R = "좋은 리뷰 감사해요! 다음에도 맛있는 커피로 보답할게요."
assert R in vals[2] and "'label': '좋음'" in vals[1]
o.append(state_card(96, 340, 520, 460, "처음 넣은 상태", [("review", "직원분이 친절해요!"), ("label", None), ("reply", None)], "review", 1))
o.append(state_card(700, 340, 520, 460, "classify가 끝난 뒤", [("review", "직원분이 친절해요!"), ("label", "좋음"), ("reply", None)], "label", 2))
o.append(state_card(1304, 340, 520, 460, "thank가 끝난 뒤", [("review", "직원분이 친절해요!"), ("label", "좋음"), ("reply", R)], "reply", 3))
o.append(caption(850, "노드는 자기 칸만 채워서 돌려주고, 그래프가 그 칸을 상태에 합쳐요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 그래프는 상태라는 딕셔너리 하나를 들고 노드를 차례로 지나가요. 처음에는 우리가 넣은 리뷰만 있어요. classify 노드가 끝나면 label 칸이 채워지고, thank 노드가 끝나면 reply 칸이 채워져요. 초록 띠가 그 노드가 새로 채운 칸이에요. 세 카드의 값은 좋은 리뷰 하나를 넣고 노드마다 상태를 찍어 본 실제 결과예요. 찍는 방법은 4파트에서 배워요. 노드는 서로를 부르지 않고, 상태를 통해서만 값을 주고받는다는 점을 기억해 두세요." + RUNN)

# =====================================================================================================================
# part 2: 상태와 노드
# =====================================================================================================================
TYPED = '''from typing import TypedDict


class ReviewState(TypedDict):
    review: str
    label: str
    reply: str'''
o = d.page("typed", "2. 상태와 노드", "상태에 들어갈 키를 TypedDict로 적어 둬요")
c = Code(96, 200, 1728, TYPED, title="review_graph.py", fs=40, sid="typed")
o.append(c.html())
o.append(c.mark(1, 3, "ReviewState", ST))
o.append(c.tag(2, 4, "처음에 넣는 리뷰", Q, size=30))
o.append(c.tag(3, 5, "classify가 채워요", ST, size=30))
o.append(c.tag(3, 6, "thank나 apologize가 채워요", ST, size=30))
o.append(caption(c.top + c.h + 50, "키 이름과 타입만 적는 클래스예요. 2강의 Pydantic 모델과 달리 값을 검사하지는 않아요.", 4))
o.append(why("노드가 여러 개여도 상태에 어떤 키가 있는지 이 다섯 줄만 보면 알아요", 4))
o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 116}px;width:1728px;font-size:30px;color:{GRAY}", "전체 코드는 이 강의 폴더의 src/review_graph.py예요. 7쪽부터는 볼 부분만 옮겼어요."))
d.save("typed", o, "그래프를 만들 때 제일 먼저 상태의 모양을 정해요. TypedDict는 이 강의에서 처음 쓰는 도구예요. 이 딕셔너리에는 review, label, reply 세 키가 있고 셋 다 글자라고 적어 두는 클래스예요. review는 처음에 우리가 넣고, label은 분류 노드가, reply는 답글 노드가 채워요. 2강의 Pydantic 모델과 모양이 비슷하지만, TypedDict는 값을 검사하지 않아요. 숫자를 넣어도 오류가 나지 않는다는 뜻이에요. 대신 편집기가 키 이름을 알려 줘서 오타를 줄여 줘요.", part=("p2", "상태와 노드"))

NODE = '''class Label(BaseModel):
    label: Literal["좋음", "나쁨", "섞임"]


classifier = model.with_structured_output(Label)


def classify(state: ReviewState) -> dict:
    result = classifier.invoke(
        "카페 리뷰를 좋음, 나쁨, 섞임 중 하나로 분류해요. 칭찬과 불만이 같이 있으면 섞임이에요.\\n\\n"
        f"<review>\\n{state['review']}\\n</review>"
    )
    return {"label": result.label}'''
o = d.page("node", "2. 상태와 노드", "노드는 상태를 받아 바꿀 키만 돌려주는 함수예요")
c = Code(96, 200, 1728, NODE, title="review_graph.py", fs=27, sid="node")
o.append(c.html())
o.append(c.lsp(1, 7))
o.append(c.tag(1, 7, "상태 전체를 받아요", ST))
o.append(c.mark(2, 10, "state['review']", Q))
o.append(c.lsp(3, 12))
o.append(c.tag(3, 12, "바꿀 키 하나만 돌려줘요", ST))
o.append(lspot_off(4))
o.append(caption(c.top + c.h + 46, "review는 돌려주지 않았지만 상태에서 지워지지 않아요. 돌려준 키만 바뀌어요.", 4))
d.save("node", o, "분류 노드예요. 노드는 평범한 파이썬 함수예요. 인자로 상태 딕셔너리 전체를 받아요. 리뷰 글자는 state['review']로 꺼내서 2강에서 배운 with_structured_output으로 분류해요. 그래서 결과가 좋음, 나쁨, 섞임 중 하나로만 와요. 마지막 줄이 중요해요. 상태 전체를 돌려주지 않고 바꿀 키 label 하나만 딕셔너리로 돌려줘요. 그래프가 이 값을 원래 상태에 합쳐 줘서, review는 그대로 남아요.")

THANK = '''def thank(state: ReviewState) -> dict:
    return {"reply": "좋은 리뷰 감사해요! 다음에도 맛있는 커피로 보답할게요."}


def apologize(state: ReviewState) -> dict:
    reply = model.invoke([...])  # 해요체 두 문장 사과 답글
    return {"reply": reply.content}'''
o = d.page("thank_apo", "2. 상태와 노드", "좋은 리뷰 노드는 모델을 부르지 않아요")
c = Code(96, 200, 1728, THANK, title="review_graph.py", fs=34, sid="thank_apo")
o.append(c.html())
o.append(c.tag(1, 0, "정해 둔 한 줄, 모델 0번", ST, size=28))
o.append(c.mark(2, 5, "model.invoke([...])", A))
o.append(c.tag(2, 4, "모델이 리뷰에 맞춰 써요", A, size=28))
SYS_AP = "당신은 '우리 카페' 사장님이에요. 답글은 해요체로, 두 문장만 써요. 예: 오래 기다리게 해서 죄송해요. 주문이 몰릴 때는 진동벨로 바로 알려 드릴게요."
o.append(stack(96, c.top + c.h + 40, 1728, [bubble_flow(SYS_AP, who="[...] 안의 시스템 프롬프트 (src/review_graph.py)", color=MSG, order=3, fs=30)]))
d.save("thank_apo", o, "답글 노드 둘이에요. 두 함수 모두 reply 키 하나만 돌려줘요. thank는 사장님이 정해 둔 문장을 돌려줘서 모델을 부르지 않아요. 좋은 리뷰가 많을수록 시간과 요금이 줄어요. apologize는 모델을 불러 리뷰에 맞는 사과 답글을 써요. 코드에서는 메시지 목록을 줄였어요. 아래가 그 안의 시스템 프롬프트로, LLM API와 프롬프팅 4강처럼 예시 답글을 하나 넣었어요. 예시가 없을 때는 세 문장짜리 습니다체 답글이 나왔어요.")

o = d.page("final", "2. 상태와 노드", "invoke는 다 끝난 뒤의 상태 전체를 돌려줘요")
t = Term(96, 200, 1728, [("py", 'graph.invoke({"review": "직원분이 친절해요!"})')] + out_rows(O("162-06")), fs=27, lh=1.9, title="파이썬", sid="final")
o.append(t.html())
o.append(t.mark(1, 1, "'review': '직원분이 친절해요!'", Q))
o.append(t.mark(2, 1, "'label': '좋음'", ST))
o.append(t.mark(3, None, "'reply'", ST))
fy = t.top + t.h + 100
items = [("넣은 값", "{'review': …}", Q), ("classify", "{'label': '좋음'}", ST), ("thank", "{'reply': …}", ST)]
row = ""
for k, (who, val, col) in enumerate(items):
    if k:
        row += p(f"position:relative;top:-20px;font-size:60px;font-weight:700;color:{GRAY}", "+")
    row += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px">' + p(f"font-size:32px;font-weight:700;color:{SUB}", e(who))
            + p(f"padding:26px 28px;border-radius:14px;background:#FFFFFF;border:3px solid {col};font-family:{MONO};font-size:44px;font-weight:700;color:{col};white-space:nowrap", e(val)) + '</div>')
o.append(f'<div{STAGGER(4, 120)} style="position:absolute;left:96px;top:{fy}px;width:1728px;display:flex;flex-direction:row;align-items:flex-end;gap:28px">{row}</div>')
o.append(caption(fy + 250, "넣은 값에 노드가 돌려준 딕셔너리가 차례로 합쳐진 결과예요.", 5))
d.save("final", o, "그래프를 실행하는 방법은 4강 에이전트와 같은 invoke예요. 처음 상태로 review 하나만 넣었어요. 돌려받은 값에는 review, label, reply가 다 있어요. review는 우리가 넣은 값, label은 classify가, reply는 thank가 돌려준 값이에요. 아래 그림처럼 넣은 값에 노드가 돌려준 딕셔너리가 하나씩 합쳐진 거예요. invoke는 마지막 노드가 끝날 때까지 기다렸다가 이 결과를 한 번에 줘요." + RUNN)

# =====================================================================================================================
# part 3: 엣지와 분기
# =====================================================================================================================
BUILD = '''builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_node("thank", thank)
builder.add_node("apologize", apologize)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route, ["thank", "apologize"])
builder.add_edge("thank", END)
builder.add_edge("apologize", END)
graph = builder.compile()'''
o = d.page("edges", "3. 엣지와 분기", "add_node로 노드를 넣고 add_edge로 이어요")
c = Code(96, 200, 1120, BUILD, title="review_graph.py", fs=24, lh=2.1, sid="edges")
o.append(c.html())
o.append(c.lsp(1, 1, 3))
o.append(nbox(1394, 320, 290, 100, "classify", ST, order=1, fs=30))
o.append(nbox(1250, 580, 250, 100, "thank", ST, order=1, fs=30))
o.append(nbox(1560, 580, 264, 100, "apologize", A, order=1, fs=30))
o.append(c.lsp(2, 4))
o.append(pill(1539, 228, "START", SLATE, 2))
o.append(arrow(1539, 254, 1539, 312, SLATE, 2, 4, 14))
o.append(c.lsp(3, 5))
o.append(svg_line(3, 1480, 428, 1390, 572, ST))
o.append(svg_line(3, 1600, 428, 1680, 572, A))
o.append(c.lsp(4, 6, 2))
o.append(pill(1539, 850, "END", SLATE, 4))
o.append(arrow(1375, 688, 1498, 822, SLATE, 4, 4, 14))
o.append(arrow(1692, 688, 1580, 822, SLATE, 4, 4, 14))
o.append(lspot_off(5))
o.append(c.tag(5, 8, "그린 그림을 실행할 수 있게 묶어요", ST))
o.append(caption(c.top + c.h + 50, "START와 END는 LangGraph에 미리 있는 시작점과 끝점이에요. 실선은 늘 가는 길이에요.", 5, size=28, w=1140))
d.save("edges", o, "그래프를 조립하는 아홉 줄이에요. StateGraph에 상태 클래스를 넘겨 시작해요. add_node로 이름과 함수를 짝지어 노드 셋을 넣어요. add_edge(START, \"classify\")는 시작하면 classify부터 간다는 뜻이에요. 다음 줄의 조건부 엣지는 classify 뒤에 둘 중 하나를 고른다는 뜻이고 다음 장에서 자세히 봐요. 답글 노드 둘은 끝나면 END로 가요. 마지막 compile()이 이 그림을 invoke로 실행할 수 있는 그래프로 묶어요.", part=("p3", "엣지와 분기"))

ROUTE = '''def route(state: ReviewState) -> str:
    if state["label"] == "좋음":
        return "thank"
    return "apologize"


builder.add_conditional_edges("classify", route, ["thank", "apologize"])'''
o = d.page("route", "3. 엣지와 분기", "고르는 함수가 돌려준 이름이 다음 노드가 돼요")
c = Code(96, 200, 1728, ROUTE, title="review_graph.py", fs=30, sid="route")
o.append(c.html())
o.append(c.mark(1, 2, '"thank"', ST))
o.append(c.mark(1, 6, '"thank"', ST))
o.append(c.mark(2, 3, '"apologize"', A))
o.append(c.mark(2, 6, '"apologize"', A))
o.append(c.under(3, 6, '["thank", "apologize"]', SET))
rows_ = [["좋음", '"thank"', "thank"], ["나쁨", '"apologize"', "apologize"], ["섞임", '"apologize"', "apologize"]]
o.append(table(96, c.top + c.h + 36, 1728, [("label", 420), ("route()가 돌려준 값", 560), ("다음 노드", 748)], rows_, fs=28, rowh=66,
               colors={(0, 2): ST, (1, 2): A, (2, 2): A}, mono_cols=(1, 2), attrs=STAGGER(4, 80)))
o.append(why("갈림길을 노드 안의 if로 숨기지 않고 그래프에 적어 두면 그림에서 바로 보여요", 4))
d.save("route", o, "조건부 엣지예요. route는 상태를 받아 다음에 갈 노드의 이름을 글자로 돌려주는 함수예요. label이 좋음이면 \"thank\", 아니면 \"apologize\"를 돌려줘요. add_conditional_edges에는 어느 노드 뒤에서 고를지, 고르는 함수, 갈 수 있는 노드 목록을 넘겨요. 같은 색끼리 짝이에요. 세 번째 칸의 목록은 고르는 함수가 돌려줘도 되는 이름을 정해요. 여기에 없는 이름을 돌려주면, 노드를 만들어 뒀어도 KeyError가 나요. 그래서 노드를 새로 넣을 때는 add_node와 이 목록에 같은 이름을 적어요. 그래프 그림의 점선도 이 목록으로 그려요.")

o = d.page("run3", "3. 엣지와 분기", "세 리뷰가 각자 맞는 길로 갔어요")
t = Term(96, 200, 1728, [("cmd", "uv run review_graph.py")] + out_rows(O("162-01"), "ai"), fs=26, title="터미널", sid="run3")
o.append(t.html())
o.append(t.tag(1, t.find("분류: 좋음"), "모델 1번 (분류)", ST))
o.append(t.tag(2, t.find("분류: 나쁨"), "모델 2번 (분류, 답글)", A))
o.append(t.tag(2, t.find("분류: 섞임"), "모델 2번 (분류, 답글)", A))
o.append(t.ring(3, t.find("하겠습니다"), "하겠습니다.", ERR))
o.append(caption(t.top + t.h + 40, "둘째 답글 끝은 \"하겠습니다\"예요. 모델이 쓴 답글은 그대로 올리기 전에 볼 단계가 필요해요.", 4))
d.save("run3", o, "리뷰 세 개를 넣고 돌렸어요. 친절하다는 리뷰는 좋음으로 분류돼 정해 둔 인사가 달렸어요. 모델은 분류할 때 한 번만 불렸어요. 20분을 기다렸다는 리뷰는 나쁨, 라떼는 좋은데 자리가 좁다는 리뷰는 섞임으로 가서 모델이 사과 답글을 썼어요. 그런데 둘째 답글의 끝 문장은 하겠습니다로, 해요체 규칙을 벗어났어요. 같은 설정으로 다시 돌리면 해요체로 나올 때도 있어요. 이런 흔들림 때문에 6강에서는 게시 전에 사장님이 보는 단계를, 7강에서는 말투를 채점하는 함수를 붙여요." + RUNN)

o = d.page("mermaid", "3. 엣지와 분기", "draw_mermaid()로 그래프 그림을 글자로 받아요")
t = Term(96, 200, 1000, [("cmd", "uv run draw.py")] + out_rows(O("162-02")), fs=20, title="터미널", sid="mermaid")
o.append(t.html())
o.append(t.rows_band(1, t.find("__start__ --> classify"), t.find("__start__ --> classify"), SLATE, 0.34))
o.append(t.rows_band(2, t.find("classify -.-> apologize"), t.find("classify -.-> thank"), ST, 0.34))
MF, MB = "#F2F0FF", "#9370DB"


def mnode(x, y, w, text, order, round_=False):
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:70px;box-sizing:border-box;border-radius:{35 if round_ else 6}px;'
            f'background:{"#FFFFFF" if round_ else MF};border:2px solid {MB};display:flex;align-items:center;justify-content:center">'
            + p(f"font-family:{MONO};font-size:24px;color:{INK}", e(text)) + '</div>')


o += [mnode(1390, 240, 200, "__start__", 1, True), mnode(1400, 380, 180, "classify", 1), mnode(1190, 540, 220, "apologize", 1), mnode(1580, 540, 160, "thank", 1),
      mnode(1390, 700, 200, "__end__", 1, True)]
o.append(arrow(1490, 312, 1490, 374, INK, 1, 3, 12))
o.append(svg_line(2, 1450, 452, 1330, 534, ST, width=3, head=12))
o.append(svg_line(2, 1530, 452, 1640, 534, ST, width=3, head=12))
o.append(arrow(1330, 612, 1450, 694, INK, 1, 3, 12))
o.append(arrow(1660, 612, 1530, 694, INK, 1, 3, 12))
o.append(p(f"position:absolute;left:1173px;top:800px;width:634px;font-size:22px;color:{GRAY};text-align:center", "mermaid.live에 붙였을 때의 모양 (그림)", fade(1)))
o.append(caption(t.top + t.h + 40, "실선(-->)은 늘 가는 길, 점선(-.->)은 고르는 함수가 정하는 길이에요.", 3))
d.save("mermaid", o, "만든 그래프가 생각한 모양인지 그림으로 확인할 수 있어요. graph.get_graph().draw_mermaid()는 Mermaid라는 그림 문법의 글자를 돌려줘요. 이 글자를 mermaid.live에 붙이면 오른쪽 같은 그림이 돼요. 오른쪽은 그 모양을 옮겨 그린 그림이에요. 실선 화살표는 늘 가는 길이고, 점선 화살표는 조건부 엣지라 실행할 때 고르는 길이에요. 점선 두 개는 add_conditional_edges에 넘긴 목록으로 그렸어요. PNG로 바로 뽑는 draw_mermaid_png()는 바깥 서비스에 그림을 요청해서 이 수업에서는 쓰지 않아요." + RUN0)

# =====================================================================================================================
# part 4: 한 걸음씩 보기
# =====================================================================================================================
STEPS = '''from review_graph import graph

for update in graph.stream({"review": "주문하고 20분을 기다렸어요."}, stream_mode="updates"):
    for node, change in update.items():
        print(f"[{node}]", change)'''
o = d.page("updates", "4. 한 걸음씩 보기", "stream은 노드 하나가 끝날 때마다 한 줄씩 줘요")
c = Code(96, 200, 1728, STEPS, title="steps.py", fs=28, sid="updates")
o.append(c.html())
o.append(c.mark(1, 2, 'stream_mode="updates"', SET))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run steps.py")] + out_rows(O("162-03"), "ai"), fs=28, title="터미널", sid="updates")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(3, 1, "[classify]", ST))
o.append(t.mark(3, 2, "[apologize]", ST))
o.append(t.tag(3, 1, "classify가 돌려준 딕셔너리 그대로", ST))
o.append(caption(t.top + t.h + 44, "\"분류 중… 답글 쓰는 중…\"처럼 진행을 보여 주는 화면에 이 줄을 써요.", 4))
d.save("updates", o, "invoke는 그래프가 다 끝나야 결과를 줘요. 나쁜 리뷰는 모델을 두 번 불러서 몇 초를 기다려야 해요. stream을 쓰면 노드 하나가 끝날 때마다 한 번씩 값을 받아요. stream_mode=\"updates\"는 방금 끝난 노드 이름과 그 노드가 돌려준 딕셔너리를 줘요. 출력의 둘째 줄은 apologize가 돌려준 reply예요. 답글 안의 줄바꿈이 \\n으로 보이는 건 딕셔너리를 그대로 찍어서 그래요. 4강에서 본 stream과 이름은 같지만, 여기서는 글자 조각이 아니라 노드 단위로 와요." + RUNN, part=("p4", "한 걸음씩 보기"))

o = d.page("values", "4. 한 걸음씩 보기", "\"values\"로 바꾸면 매번 상태 전체가 와요")
tu = Term(96, 200, 1728, out_rows(O("162-14"), "ai"), fs=26, title='stream_mode="updates" · 직원분이 친절해요!', sid="values")
tv = Term(96, 200 + tu.h + 30, 1728, out_rows(O("162-07"), "ai"), fs=26, title='stream_mode="values" · 직원분이 친절해요!', sid="values")
o += [tu.html(), tv.html()]
o.append(tu.mark(1, 0, "'classify'", ST))
o.append(tu.mark(1, 1, "'thank'", ST))
o.append(tv.mark(2, 1, "'label': '좋음'", ST))
o.append(tv.mark(3, 2, "'reply'", ST))
rows_ = [["invoke", "마지막 상태 한 번", "결과만 필요할 때"], ['stream "updates"', "노드가 바꾼 값만", "진행 표시"], ['stream "values"', "매번 상태 전체", "화면을 늘 새 상태로 다시 그릴 때"]]
o.append(table(96, tv.top + tv.h + 34, 1728, [("부르는 법", 520), ("받는 것", 560), ("언제", 648)], rows_, fs=28, rowh=74, mono_cols=(0,),
               colors={(1, 0): SET, (2, 0): SET}, attrs=STAGGER(4, 80)))
d.save("values", o, "같은 좋은 리뷰를 stream_mode만 바꿔 두 번 돌렸어요. updates는 노드 이름을 키로, 그 노드가 돌려준 값을 담은 딕셔너리가 두 번 와요. values는 상태 전체가 세 번 와요. 처음 넣은 상태부터 오고, 노드가 끝날 때마다 칸이 하나씩 늘어난 상태가 와요. 1파트 큰 그림의 카드 세 장이 바로 이 values 출력이에요. 진행 표시에는 updates를, 늘 전체를 다시 그리는 화면에는 values를 써요. 결과만 필요하면 invoke로 충분해요." + RUNN)

# =====================================================================================================================
# part 5: 대화 기억
# =====================================================================================================================
CHAT = '''def chat(state: MessagesState) -> dict:
    reply = model.invoke([SYSTEM] + state["messages"])
    return {"messages": [reply]}  # 덮어쓰지 않고 목록 끝에 붙어요.


builder = StateGraph(MessagesState)
builder.add_node("chat", chat)
builder.add_edge(START, "chat")
graph = builder.compile(checkpointer=InMemorySaver())'''
o = d.page("msgstate", "5. 대화 기억", "MessagesState는 메시지 목록 하나를 상태로 들고 다녀요")
c = Code(96, 200, 1728, CHAT, title="memory_chat.py", fs=34, sid="msgstate")
o.append(c.html())
o.append(c.mark(1, 0, "MessagesState", ST))
o.append(c.mark(1, 5, "MessagesState", ST))
o.append(c.mark(2, 1, '[SYSTEM] + state["messages"]', MSG))
o.append(c.mark(3, 8, "checkpointer=InMemorySaver()", SET))
o.append(caption(c.top + c.h + 50, "SYSTEM은 상태에 넣지 않고 부를 때마다 앞에 붙여요. 기록에는 손님과 도우미 말만 쌓여요.", 4))
d.save("msgstate", o, "이번에는 대화를 기억하는 주문 도우미예요. 상태 클래스를 직접 만들지 않고 LangGraph에 있는 MessagesState를 써요. messages라는 키 하나에 메시지 목록이 들어 있어요. chat 노드는 시스템 프롬프트 뒤에 지금까지의 메시지를 붙여 모델을 부르고, 답 하나를 목록에 담아 돌려줘요. 앞 그래프의 label은 돌려준 값으로 덮어썼는데, messages는 끝에 붙도록 정해져 있어요. 마지막 줄의 checkpointer가 오늘 새로 넣는 부품이에요. 다음 장에서 봐요.", part=("p5", "대화 기억"))

o = d.page("saver", "5. 대화 기억", "체크포인터는 thread_id마다 상태를 따로 저장해요")
CFG = '''config = {"configurable": {"thread_id": thread_id}}
result = graph.invoke({"messages": [{"role": "user", "content": text}]}, config)'''
c = Code(96, 200, 1728, CFG, title="memory_chat.py", fs=30, sid="saver")
o.append(c.html())
o.append(c.mark(1, 0, '"thread_id": thread_id', SET))
gy = c.top + c.h + 80
o.append(nbox(96, gy + 105, 320, 190, "손님 메시지", Q, "table-1의 두 번째 질문", order=2, fs=36, mono=False))
o.append(arrow(424, gy + 200, 472, gy + 200, Q, 2))
o.append(nbox(480, gy + 105, 270, 190, "chat 노드", ST, "모델을 불러요", order=2, fs=36, mono=False))
o.append(f'<div{rise(1)} style="position:absolute;left:1060px;top:{gy}px;width:764px;height:400px;box-sizing:border-box;border-radius:16px;border:4px solid {SET};background:#FFFFFF;'
         f'display:flex;flex-direction:column;justify-content:center;gap:24px;padding:22px 30px">'
         + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{SET}", "InMemorySaver")
         + "".join(f'<div style="display:flex;flex-direction:row;align-items:center;gap:24px;padding:24px 24px;border-radius:10px;background:{GROUND}">'
                   + p(f"width:170px;flex:none;font-family:{MONO};font-size:34px;font-weight:700;color:{INK}", k) + p(f"font-size:34px;color:{INK}", v) + '</div>'
                   for k, v in (("table-1", "메시지 2개 → 4개"), ("table-2", "메시지 2개"))) + '</div>')
o.append(svg_line(3, 1050, gy + 165, 758, gy + 165, SET))
o.append(label(904, gy + 126, "앞 기록을 꺼내 붙여요", SET, 3, size=26, mono=False))
o.append(arrow(758, gy + 235, 1050, gy + 235, SET, 4))
o.append(label(904, gy + 276, "끝나면 저장", SET, 4, size=26, mono=False))
o.append(why("대화 기록을 내 변수로 들고 다니지 않아도 같은 thread_id면 앞 대화가 이어져요", 4))
d.save("saver", o, "compile에 checkpointer를 넘기면 노드가 끝날 때마다 상태를 저장해요. InMemorySaver는 파이썬 메모리에 저장하는 체크포인터예요. 어느 칸에 저장할지는 부를 때 넘기는 config의 thread_id가 정해요. 이 예제는 손님 자리 이름 table-1, table-2를 thread_id로 써요. 같은 thread_id로 다시 부르면 저장해 둔 메시지를 꺼내 새 메시지 앞에 붙인 뒤 노드를 실행해요. 그림의 메시지 수는 다음 장의 실제 출력과 같아요. InMemorySaver는 프로그램이 끝나면 사라져요. 6강에서 PostgreSQL에 저장해요.")

o = d.page("tables", "5. 대화 기억", "같은 질문에 table-1은 기억하고 table-2는 몰라요")
t = Term(96, 200, 1728, [("cmd", "uv run memory_chat.py")] + out_rows(O("162-04"), "ai"), fs=32, title="터미널", sid="tables")
o.append(t.html())
o.append(t.mark(1, 2, "(기록 2개)", SET))
o.append(t.mark(1, 4, "(기록 4개)", SET))
o.append(t.mark(2, 4, "방금 라떼 한 잔과 스콘 하나 시켰어요.", A))
o.append(t.mark(3, 6, "(기록 2개)", SET))
o.append(t.mark(3, 6, "아직 주문하신 내용이 없어요.", A))
cy = t.top + t.h + 60


def chips(y, name, kinds, order):
    s = p(f"position:absolute;left:96px;top:{y}px;width:200px;font-family:{MONO};font-size:34px;font-weight:700;line-height:76px;color:{INK}", name)
    for k, kind in enumerate(kinds):
        col = Q if kind == "손님" else A
        s += p(f"position:absolute;left:{300 + k * 250}px;top:{y}px;width:226px;height:76px;box-sizing:border-box;border-radius:38px;border:3px solid {col};background:#FFFFFF;"
               f"font-size:32px;font-weight:700;line-height:70px;text-align:center;color:{col}", kind, rise(order) + DELAY(k * 80))
    return s


o.append(chips(cy, "table-1", ["손님", "도우미", "손님", "도우미"], 4))
o.append(chips(cy + 104, "table-2", ["손님", "도우미"], 4))
d.save("tables", o, "table-1에서 라떼와 스콘을 주문하고, 같은 자리에서 방금 뭐 시켰는지 물었어요. 매번 새 메시지 하나만 넘겼는데 기록이 2개에서 4개로 늘었고, 앞의 주문을 기억해서 답했어요. 체크포인터가 앞 대화를 붙여 준 거예요. table-2에서 같은 질문을 하면 기록이 2개뿐이에요. 다른 대화라서 table-1의 주문을 모르고, 시스템 프롬프트에 정해 둔 문장으로 답했어요. 처음에는 시스템 프롬프트에 이 문장이 없었는데, 그때 table-2는 방금 라떼를 시켰다고 지어냈어요. 기록이 비어 있어도 모델은 그럴듯하게 답하니, 없을 때 할 말을 정해 둬요." + RUNN)

o = d.page("log", "5. 대화 기억", "table-1에는 손님 말과 도우미 말이 번갈아 쌓여요")
t = Term(96, 200, 1728, [("py", 'for n, m in enumerate(result["messages"], start=1): print(f"{n}. [{m.type}] {m.content}")')] + out_rows(O("162-13"), "ai"),
         fs=30, title="파이썬 · table-1에 두 번 물은 뒤", sid="log")
o.append(t.html())
o.append(t.mark(1, 1, "[human]", Q))
o.append(t.mark(1, 3, "[human]", Q))
o.append(t.mark(2, 2, "[ai]", A))
o.append(t.mark(2, 4, "[ai]", A))
ly = t.top + t.h + 70
o.append(p(f"position:absolute;left:96px;top:{ly}px;width:820px;font-size:36px;font-weight:700;color:{INK}", "ReviewState의 label", rise(3)))
o.append(p(f"position:absolute;left:96px;top:{ly + 76}px;width:820px;font-family:{MONO};font-size:34px;color:{ST};white-space:nowrap",
           "'좋음' → 새 값이 오면 바꿔 써요", rise(3)))
o.append(p(f"position:absolute;left:1004px;top:{ly}px;width:820px;font-size:36px;font-weight:700;color:{INK}", "MessagesState의 messages", rise(3)))
o.append(p(f"position:absolute;left:1004px;top:{ly + 76}px;width:820px;font-family:{MONO};font-size:34px;color:{ST};white-space:nowrap",
           "[1, 2, 3] + [4] → [1, 2, 3, 4]", rise(3)))
o.append(caption(ly + 190, "모델에는 SYSTEM 뒤에 이 목록이 통째로 들어가요. 대화가 길어지면 토큰도 늘어요.", 4))
d.save("log", o, "table-1에 두 번 물은 뒤 상태의 messages를 하나씩 찍었어요. human과 ai가 번갈아 네 개 있어요. 우리가 넘긴 건 손님 말 두 개뿐이고, 도우미 말 두 개는 chat 노드가 돌려준 값이 끝에 붙은 거예요. 아래는 두 상태의 차이예요. 리뷰 그래프의 label은 새 값이 오면 바꿔 쓰고, messages는 목록 끝에 붙여요. 대화가 길어질수록 모델에 들어가는 토큰도 늘어나니, 오래된 기록을 줄이는 방법은 LLM 운영 1강에서 다뤄요. 기록 1번과 2번 줄은 앞 장의 출력과 같은 대화를 다시 돌린 결과예요." + RUNN)

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "순서를 모델이 정할지 내가 정할지로 골라요")
rows_ = [["다음 할 일은 누가 정해요?", "모델이 매번 골라요", "내가 엣지로 적어요"],
         ["모델을 부르는 횟수", "모델이 고른 만큼", "노드에 적은 만큼 (좋은 리뷰는 1번)"],
         ["잘 맞는 일", "도구가 많고 순서가 그때그때 다른 일", "순서가 정해진 업무, 꼭 거칠 단계가 있는 일"],
         ["오늘까지 만든 것", "4강 카페 안내 에이전트", "리뷰 답글, 주문 도우미"]]
o.append(table(96, 210, 1728, [("", 440), ("create_agent()", 600), ("StateGraph 직접 그리기", 688)], rows_, fs=30, rowh=124,
               colors={(0, 1): A, (0, 2): ST}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 124) + 44, "망설여지면 일의 순서를 말로 먼저 적어 봐요. 늘 같은 순서면 그래프로 그려요.", 2))
d.save("compare", o, "오늘 배운 그래프와 4강의 create_agent를 나란히 놓았어요. create_agent는 모델이 다음 할 일을 매번 골라요. 도구가 많고 손님 질문에 따라 순서가 달라지는 일에 맞아요. StateGraph는 순서와 갈림길을 내가 적어요. 리뷰 답글처럼 꼭 분류부터 해야 하는 일, 좋은 리뷰에는 모델을 부르지 않는 것처럼 횟수를 줄이고 싶은 일에 맞아요. 첫 장에서 봤듯이 create_agent도 안은 StateGraph로 만든 그래프예요. 그래서 둘은 다른 도구라기보다 누가 길을 고르느냐의 차이예요.", part=("p6", "비교와 오류"))

TYPO = '''def classify(state: ReviewState) -> dict:
    return {"lable": "좋음"}'''
o = d.page("e_typo", "6. 비교와 오류", "상태에 없는 키를 돌려주면 오류 없이 버려져요")
c = Code(96, 196, 1728, TYPO, title="오타가 있는 노드", fs=36, sid="e_typo")
o.append(c.html())
o.append(c.box(1, 1, '"lable"', ERR, pad=-1, width=4))
t = Term(96, c.top + c.h + 32, 1728, [("py", 'graph.invoke({"review": "직원분이 친절해요!"})')] + out_rows(O("162-08")), fs=34, title="파이썬 · 이 노드 하나뿐인 그래프", sid="e_typo")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.tag(3, 1, "label이 없는데 오류도 없어요", ERR, size=32))
t2 = Term(96, t.top + t.h + 32, 1728, [("cmd", "uv run review_graph.py")] + out_rows(O("162-15")), fs=30, title="터미널 · 갈림길이 있는 수업 그래프에 같은 오타가 있을 때, 마지막 두 줄", sid="e_typo", tid="etypo_t")
o.append(f'<div{rise(4)}>' + t2.html() + '</div>')
o.append(t2.box(5, t2.find("KeyError"), "KeyError: 'label'", ERR))
o.append(t2.tag(5, t2.find("KeyError"), 'route가 state["label"]을 읽다가 멈춰요', ERR, size=30))
o.append(caption(t2.top + t2.h + 40, "둘 다 노드가 돌려준 키 이름을 상태 클래스와 맞춰 봐요.", 5))
d.save("e_typo", o, "제일 찾기 어려운 실수부터 봐요. classify가 label 대신 lable이라고 오타를 낸 키를 돌려줬어요. 이 장은 모델을 부르지 않고 좋음을 바로 돌려주게 줄였어요. 가운데 화면은 이 노드 하나만 있는 그래프예요. 오류가 나지 않아요. 그래프는 상태에 없는 키를 조용히 버리고, 결과에는 review만 남아요. TypedDict가 값을 검사하지 않는다고 했던 게 이런 뜻이에요. 아래 화면은 우리 수업 그래프처럼 뒤에 갈림길이 있을 때예요. route가 state에서 label을 꺼내려는데 없으니 KeyError: 'label'로 멈춰요. 틀린 곳은 route가 아니라 앞의 classify예요. 결과에서 키가 빠졌거나 KeyError에 상태의 키 이름이 찍혔으면, 노드가 돌려준 딕셔너리의 키 이름과 상태 클래스를 나란히 놓고 비교해요." + RUN0)

RT = '''def route(state: ReviewState) -> str:
    if state["label"] == "좋음":
        return "thanks"
    return "apologize"'''
o = d.page("e_name", "6. 비교와 오류", "목록에 없는 이름을 돌려주면 KeyError가 나요")
c = Code(96, 200, 1728, RT, title="오타가 있는 고르는 함수", fs=36, sid="e_name")
o.append(c.html())
o.append(c.ring(1, 2, '"thanks"', ERR))
t = Term(96, c.top + c.h + 40, 1728, [("cmd", "uv run review_graph.py")] + out_rows(O("162-09")), fs=30, title="터미널 · 마지막 두 줄", sid="e_name", tid="ename_t")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(shake(2, "ename_t"))
o.append(t.box(3, t.find("KeyError"), "KeyError: 'thanks'", ERR))
o.append(t.mark(4, t.find("During task"), "'classify'", ST))
o.append(caption(t.top + t.h + 50, "고르는 함수는 classify 노드 뒤에 돌아서, 오류 메모에 classify가 찍혀요.", 4))
d.save("e_name", o, "이번에는 route가 thank 대신 thanks를 돌려줬어요. add_conditional_edges에 넘긴 목록에는 thank와 apologize만 있어서 KeyError: 'thanks'가 나요. 아래 줄은 LangGraph가 붙인 메모로, classify 작업을 하는 동안 났다는 뜻이에요. 고르는 함수는 classify가 끝난 직후에 classify 차례로 돌기 때문이에요. 그래서 classify 함수만 들여다봐서는 원인을 못 찾아요. KeyError에 찍힌 글자를 그 목록, 그리고 add_node에 적은 이름과 맞춰 봐요. 노드는 넣었는데 목록에 빠뜨려도 같은 오류가 나요. 목록을 아예 빼면 경고 한 줄만 찍히고 답글 없이 끝나서 더 찾기 어려워요. 이 장도 모델을 부르지 않게 줄였고, 위에는 오류의 마지막 두 줄만 옮겼어요." + RUN0)

o = d.page("e_two", "6. 비교와 오류", "START 엣지나 thread_id가 빠지면 ValueError가 나요")
NOSTART = '''builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_edge("classify", END)
builder.compile()'''
c1 = Code(96, 200, 1728, NOSTART, title="START 엣지가 없는 그래프", fs=26, sid="e_two")
t1 = Term(96, c1.top + c1.h + 12, 1728, out_rows(O("162-10")), fs=22, title="터미널 · 마지막 줄", sid="e_two")
NOTID = 'graph.invoke({"messages": [{"role": "user", "content": "라떼 한 잔 주세요."}]})'
c2 = Code(96, t1.top + t1.h + 44, 1728, NOTID, title="memory_chat.py의 그래프를 config 없이", fs=26, sid="e_two")
t2 = Term(96, c2.top + c2.h + 12, 1728, out_rows(O("162-11")), fs=22, title="터미널 · 마지막 줄", sid="e_two")
o += [c1.html(), t1.html(), f'<div{rise(2)}>' + c2.html() + '</div>', f'<div{rise(2)}>' + t2.html() + '</div>']
o.append(t1.under(1, 0, "add at least one edge from START", ERR))
o.append(t2.under(3, 0, "thread_id", ERR))
d.save("e_two", o, "ValueError 두 개예요. 위는 START에서 나가는 엣지를 빼먹은 그래프예요. 어디서 시작할지 몰라서 compile할 때 바로 멈추고, START에서 나가는 엣지를 하나 더하라고 알려 줘요. 아래는 체크포인터를 붙인 주문 도우미를 config 없이 부른 경우예요. 어느 대화에 저장할지 몰라서 thread_id가 필요하다고 해요. 두 오류 모두 메시지에 고칠 방법이 그대로 적혀 있어요. 반대로 thread_id를 넣었는데 부를 때마다 값이 다르면 오류 없이 대화를 잊어요. 막힐 때 표에 같이 적어 뒀어요." + RUN0)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
DESK = '''class Topic(BaseModel):
    topic: Literal["주문", "환불", "기타"]


def pick_desk(state: AskState) -> str:
    if state["topic"] == "주문":
        return "order_desk"
    if state["topic"] == "환불":
        return "refund_desk"
    return "other_desk"


builder.add_conditional_edges("sort_question", pick_desk,
                              ["order_desk", "refund_desk", "other_desk"])'''
o = d.page("desk_code", "7. 실제 상황", "문의를 주문, 환불, 기타로 나눠 담당 노드로 보내요")
c = Code(96, 200, 1160, DESK, title="desk_graph.py", fs=24, sid="desk_code")
o.append(c.html())
o.append(c.lsp(1, 0, 2))
o.append(c.lsp(2, 4, 6))
o.append(c.lsp(3, 12, 2))
o.append(lspot_off(4))
o.append(nbox(1300, 230, 524, 116, "sort_question", ST, "모델 1번", order=1, fs=34))
ys = [470, 640, 810]
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
         f'<path d="M1350,354 L1350,{ys[-1]}" fill="none" stroke="{ST}" stroke-width="4" stroke-dasharray="12 10" stroke-linecap="round"/></svg>')
for y, name, lab in zip(ys, ("order_desk", "refund_desk", "other_desk"), ("주문", "환불", "기타")):
    o.append(nbox(1510, y - 55, 314, 110, name, ST, order=3, fs=32))
    o.append(svg_line(3, 1350, y, 1500, y, ST))
    o.append(label(1424, y - 32, lab, ST, 3, size=28, mono=False))
o.append(caption(c.top + c.h + 46, "담당 노드의 답은 정해 둔 문장이에요. 모델은 분류에서만 한 번 불러요.", 4, w=1160))
d.save("desk_code", o, "배운 것을 섞어서 카페 문의 창구를 만들어요. 손님 문의를 주문, 환불, 기타 셋으로 분류하는 노드 sort_question이 있고, 담당 노드 셋이 있어요. 분류는 리뷰 그래프처럼 with_structured_output과 Literal로 셋 중 하나만 나오게 해요. pick_desk가 분류 결과를 보고 담당 노드 이름을 돌려주고, 조건부 엣지가 그 노드로 보내요. 담당 노드는 정해 둔 안내 문장을 돌려줘서 모델을 부르지 않아요. 전체 코드는 이 강의 폴더의 src/desk_graph.py에 있어요.", part=("p7", "실제 상황"))

o = d.page("desk_run", "7. 실제 상황", "주차 문의가 주문 담당으로 갔어요. 분류가 틀렸어요")
t = Term(96, 200, 1728, out_rows(O("162-12"), "ai"), fs=29, title="터미널 · 문의 세 개를 stream으로", sid="desk_run")
o.append(t.html())
o.append(t.mark(1, t.find("'topic': '주문'"), "'topic': '주문'", ST))
o.append(t.mark(1, t.find("'topic': '환불'"), "'topic': '환불'", ST))
pk = t.find("주차")
o.append(t.box(2, pk + 1, "'topic': '주문'", ERR, pad=-1, width=3))
o.append(t.tag(2, pk + 1, "기타여야 해요", ERR))
o.append(caption(t.top + t.h + 44, "길은 코드대로 갔어요. 틀린 건 분류예요. 7강에서 이런 예를 모아 채점해요.", 3))
d.save("desk_run", o, "문의 세 개를 stream의 updates로 넣었어요. 아이스 라떼 포장 문의는 주문, 상한 케이크 환불 문의는 환불로 가서 맞는 담당이 답했어요. 그런데 주차 문의도 주문으로 분류돼서 주문 담당이 답했어요. 그래프의 길은 코드대로 정확히 갔어요. 틀린 건 모델의 분류예요. 분류 프롬프트에는 셋을 나누는 기준도 예시도 없어요. 예시를 더하면 나아지는지는 다시 재 봐야 알아요. 내 컴퓨터에서는 기타로 맞게 나오기도 해요. M1 Max에서 2026년 12월 23일에 돌렸을 때 그랬어요. 이렇게 틀리는 문의를 모아 두고 프롬프트를 고칠 때마다 점수를 매기는 방법을 7강에서 배워요." + RUNN)

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["노드가 값을 돌려줬는데 상태에 없어요", "돌려준 키가 상태에 없는 이름(lable)이에요", "상태 클래스의 키 이름과 맞추기"],
           ["KeyError: 'label'", "앞 노드가 돌려준 키 이름이 틀려서 상태에 label이 없어요", "앞 노드의 키 이름을 상태 클래스와 맞추기"],
           ["KeyError: 'thanks'", "고르는 함수가 add_conditional_edges 목록에 없는 이름을 돌려줬어요", "그 목록과 add_node에 적은 이름을 둘 다 맞추기"],
           ["ValueError: Graph must have an entrypoint", "START에서 나가는 엣지가 없어요", 'builder.add_edge(START, "첫 노드")'],
           ["ValueError: Checkpointer requires … thread_id", "체크포인터가 있는데 config 없이 불렀어요", '{"configurable": {"thread_id": …}}'],
           ["대화를 기억하지 못해요", "부를 때마다 thread_id가 달라요", "같은 대화는 같은 thread_id"],
           ["엉뚱한 노드로 가요", "고르는 함수가 아니라 분류가 틀렸어요", "stream으로 분류 값을 찍어 보고 프롬프트에 예시 더하기"]],
          "오늘 만난 오류와 증상을 한 표에 모았어요. KeyError와 ValueError로 시작하는 네 줄은 실제 오류 메시지의 앞부분이라 그대로 검색하면 돼요. 첫 줄과 마지막 두 줄은 오류가 나지 않아서 더 찾기 어려운 증상이에요. 엉뚱한 노드로 가면 stream으로 분류 노드가 돌려준 값을 먼저 찍어 봐요.", fs=25, rowh=96, cols=(("메시지·증상", 640), ("원인", 484), ("해결", 604)))
d.recap([("상태 모양 정하기", "TypedDict", "class ReviewState(TypedDict): ...", ST),
         ("노드를 넣고 잇기", "add_edge", 'builder.add_edge(START, "classify")', ST),
         ("조건에 따라 가기", "조건부 엣지", 'add_conditional_edges("classify", route, [...])', ST),
         ("노드마다 보기", "stream", 'graph.stream(입력, stream_mode="updates")', SET),
         ("대화 기억하기", "checkpointer", "builder.compile(checkpointer=InMemorySaver())", SET),
         ("대화 나누기", "thread_id", '{"configurable": {"thread_id": "table-1"}}', SET)],
        "6강에서는 답글을 게시하기 전에 그래프를 멈추고 사장님 승인을 받아요. 멈춘 상태는 PostgreSQL에 저장해요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 상태 모양은 TypedDict로 정하고, 노드는 add_node로 넣고 add_edge로 이어요. 갈림길은 고르는 함수와 add_conditional_edges로 그려요. 노드마다 무엇이 바뀌는지 보고 싶으면 stream, 대화를 기억하려면 체크포인터와 thread_id를 써요. 다음 강의에서는 이 그래프를 중간에 멈추고 사람의 결정을 받아 이어 가요.")
d.cheatsheet("LangGraph 그래프 만들기와 실행",
             ("그래프 만들기", ST, [("TypedDict", "상태 키와 타입 적기"), ("StateGraph(상태)", "그래프 만들기 시작"), ("add_node", "이름과 함수 짝짓기"),
                                ("add_edge", "늘 가는 길 (START, END)"), ("add_conditional_edges", "고르는 함수가 돌려준 이름으로"), ("compile()", "실행할 수 있게 묶기")]),
             ("실행과 기억", SET, [("invoke", "끝난 뒤 상태 전체"), ('"updates"', "노드가 바꾼 값만"), ('"values"', "매번 상태 전체"),
                               ("draw_mermaid()", "그래프 그림 글자"), ("MessagesState", "메시지는 끝에 붙어요"), ("thread_id", "같으면 이어지고 다르면 새 대화")]),
             "왼쪽은 그래프를 만드는 코드, 오른쪽은 실행하고 기억하는 코드예요. 노드는 바꿀 키만 돌려준다는 것과 고르는 함수는 노드 이름을 돌려준다는 것, 이 두 가지만 기억하면 나머지는 이 표를 보며 쓸 수 있어요.", kw=(330, 270))

PARTS = [("Lightbulb", Q, "들어가기", "agent_loop", "big"), ("Database", ST, "상태와 노드", "typed", "final"), ("Link", ST, "엣지와 분기", "edges", "mermaid"),
         ("Activity", SET, "한 걸음씩 보기", "updates", "values"), ("Chat", MSG, "대화 기억", "msgstate", "log"), ("Warning", ERR, "비교와 오류", "compare", "e_two"),
         ("Star", A, "실제 상황", "desk_code", "desk_run")]
WANT = ["cover", "toc", "agent_loop", "want", "big", "typed", "node", "thank_apo", "final", "edges", "route", "run3", "mermaid", "updates", "values",
        "msgstate", "saver", "tables", "log", "compare", "e_typo", "e_name", "e_two", "desk_code", "desk_run", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 4강 에이전트의 속 그래프와 오늘 만들 리뷰 답글의 흐름을 봐요. 2파트는 상태와 노드, 3파트는 엣지와 갈림길을 그리고 리뷰 세 개를 돌려요. 4파트는 stream으로 노드마다 바뀌는 값을 보고, 5파트는 체크포인터로 대화를 기억해요. 6파트는 4강과 비교하고 오류를 보고, 7파트는 문의 창구를 만들어요.")
