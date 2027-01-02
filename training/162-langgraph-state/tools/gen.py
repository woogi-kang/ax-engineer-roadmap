"""Generates every slide of "LangGraph 1: 상태와 분기" (LangChain과 LangGraph 5강) and slides/deck.json.

Story: the 4강 agent is a loop whose next step the model picks. A review reply has a fixed route (classify, then a set
thank-you or a model-written apology), so we draw that route ourselves. Part 1 shows the agent's own graph and the state
dict that travels through nodes. Part 2 is the TypedDict state and nodes that return only the keys they change. Part 3
wires edges, the routing function and add_conditional_edges, runs three reviews and prints the Mermaid text. Part 4 watches
one node at a time with stream (updates and values). Part 5 is MessagesState, InMemorySaver and thread_id. Part 6 compares
create_agent with StateGraph and shows three errors and one silent mistake. Part 7 routes customer questions to desks.
In part 3 one review gets the wrong label but still takes the right route, so only the label shows the mistake.

Every terminal line is real: tools/gen_responses.py (README answers, 162-01..04) and tools/gen_slides_extra.py
(162-05..15) ran on 2027-01-02 on a 4-CPU GitHub Actions Linux server with Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M,
langchain 1.7.0, langchain-ollama 1.2.0 and langgraph 1.3.5. The error cases (162-08..11, 162-15) and the agent graph (162-05) do not call the model.

Layout rules (Stageshow SKILL.md, references/craft, framing, annotations, teaching, read for this deck):
1. one focal object a slide: the code, the terminal or one graph drawing; a small diagram on the side is a satellite
2. terms sit on the code as leader tags and tints, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (shared with 1~4강): user input orange, model answer teal, messages and prompts blue,
   tools purple, graph state and nodes green, errors red, settings (checkpointer, stream_mode) magenta
5. a comparison changes one thing (updates and values on the same review, chat-1 and chat-2 with the same question)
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
d.cover(["처리 순서를", "그래프로 정해요"], ["리뷰를 분류하고,", "결과에 따라 다음 단계를 나눠요"], art,
        "4강의 에이전트는 다음에 무엇을 할지 모델이 골랐어요. 그런데 회사에서 하는 일은 순서가 정해져 있을 때가 많아요. 오늘은 LangGraph로 처리 순서를 직접 정해요. 오른쪽이 오늘 만들 리뷰 답글 그래프예요. 리뷰를 분류해서 좋은 리뷰에는 정해 둔 인사를 달고, 불만이 있는 리뷰에는 모델이 사과하는 답글을 써요. 뒤에서는 고객마다 대화를 따로 저장하는 주문 도우미도 만들어요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("agent_loop", "1. 순서가 정해진 일", "4강의 에이전트는 모델이 다음 단계를 골라요")
rows = [("py", "print(agent.get_graph().draw_mermaid())")] + out_rows(O("162-05"))
t = Term(96, 200, 1000, rows, fs=20, title="파이썬 · 4강의 안내 에이전트", sid="agent_loop")
o.append(t.html())
o.append(t.rows_band(1, t.find("model -.-> tools"), t.find("tools -.-> model"), TOOL, 0.32))
o.append(t.rows_band(2, t.find("model -.-> __end__"), t.find("model -.-> __end__"), A, 0.32))
o.append(pill(1460, 236, "START", SLATE, 1))
o.append(arrow(1460, 258, 1460, 330, SLATE, 1, 4, 14))
o.append(nbox(1310, 336, 300, 120, "model", A, "다음 단계를 골라요", order=1, fs=32))
o.append(nbox(1310, 620, 300, 120, "tools", TOOL, "get_price, get_hours", order=1, fs=32))
o.append(svg_line(1, 1420, 462, 1420, 612, TOOL))
o.append(svg_line(1, 1500, 612, 1500, 464, TOOL))
o.append(pill(1760, 396, "END", SLATE, 2))
o.append(svg_line(2, 1618, 396, 1710, 396, A))
o.append(caption(t.top + t.h + 44, "도구를 실행할지, 답하고 끝낼지를 모델이 호출될 때마다 골라요.", 3))
d.save("agent_loop", o, "4강에서 create_agent로 만든 안내 에이전트예요. draw_mermaid를 실행하면 에이전트 안의 구조가 글로 출력돼요. 점선 세 개가 보이죠. 실행할 때 정해지는 경로예요. 모델이 도구를 고르면 tools로 갔다가 돌아오고, 도구가 필요 없으면 답하고 끝나요. 어느 쪽으로 갈지는 모델이 매번 정해요. 질문에 따라 할 일이 달라지는 챗봇에는 이 방식이 맞아요. 오늘 나오는 터미널 출력은 모두 실제로 실행한 결과이고, 모델이 쓴 문장은 여러분 화면에서 조금 다를 수 있어요.", part=("p1", "순서가 정해진 일"))

o = d.page("want", "1. 순서가 정해진 일", "리뷰 답글은 처리 순서가 정해져 있어요")
o.append(nbox(96, 440, 320, 180, "리뷰", Q, "고객이 쓴 글", order=1, fs=42, mono=False))
o.append(arrow(424, 530, 532, 530, ST, 1))
o.append(nbox(540, 440, 360, 180, "분류", ST, "좋음, 나쁨, 섞임", order=1, fs=42, mono=False))
o.append(tag(540, 406, "모델 1번", A, 1, size=28, lead=False))
o.append(arrow(908, 490, 1256, 330, ST, 2, 5, 18))
o.append(nbox(1264, 230, 560, 180, "정해 둔 인사", ST, "모델을 호출하지 않아요", order=2, fs=42, mono=False))
o.append(label(1070, 415, "좋음", ST, 2, size=30, mono=False))
o.append(arrow(908, 570, 1256, 730, A, 3, 5, 18))
o.append(nbox(1264, 650, 560, 180, "사과 답글", A, "모델을 한 번 더 호출해요", order=3, fs=42, mono=False))
o.append(label(1070, 645, "나쁨, 섞임", A, 3, size=30, mono=False))
o.append(caption(886, "리뷰 100건 중 70건이 좋은 리뷰라면 모델을 130번 호출해요. 모든 답글을 모델이 쓰면 200번이에요.", 4))
d.save("want", o, "쇼핑몰 리뷰에 답글을 달 때는 먼저 리뷰를 좋음, 나쁨, 섞임으로 분류해요. 좋은 리뷰에는 관리자가 정해 둔 인사를 달고, 나쁘거나 섞인 리뷰에는 모델이 내용에 맞춰 사과하는 답글을 써요. 리뷰가 바뀌어도 이 순서는 같아요. 에이전트에 맡기면 분류를 건너뛰거나 좋은 리뷰에도 답글을 새로 쓸 수 있어요. 순서를 코드로 정해 두면 모델을 몇 번 호출할지도 미리 계산할 수 있어요. 100건 중 70건이 좋은 리뷰라면 분류에 100번, 사과에 30번, 모두 130번이에요.")

o = d.page("big", "1. 순서가 정해진 일", "상태 딕셔너리에 노드가 값을 하나씩 채워요")
vals = O("162-07").split("\n")
o.append(pill(356, 250, "START", SLATE, 1))
o.append(arrow(418, 250, 812, 250, ST, 2))
o.append(nbox(820, 205, 280, 90, "classify", ST, order=2, fs=30))
o.append(arrow(1108, 250, 1416, 250, ST, 3))
o.append(nbox(1424, 205, 280, 90, "thank", ST, order=3, fs=30))
R = "좋은 리뷰 감사해요! 다음에도 예쁜 문구로 보답할게요."
assert R in vals[2] and "'label': '좋음'" in vals[1]
o.append(state_card(96, 340, 520, 460, "처음 넣은 상태", [("review", "상담원이 친절해요!"), ("label", None), ("reply", None)], "review", 1))
o.append(state_card(700, 340, 520, 460, "classify가 끝난 뒤", [("review", "상담원이 친절해요!"), ("label", "좋음"), ("reply", None)], "label", 2))
o.append(state_card(1304, 340, 520, 460, "thank가 끝난 뒤", [("review", "상담원이 친절해요!"), ("label", "좋음"), ("reply", R)], "reply", 3))
o.append(caption(850, "노드에서 바꿀 값만 반환하면 그래프가 그 값을 상태에 합쳐요.", 4))
d.save("big", o, "그래프를 실행하면 상태라는 딕셔너리가 노드에서 노드로 전달돼요. 처음에는 우리가 넣은 리뷰만 있어요. classify 노드가 끝나면 label이 채워지고, thank 노드가 끝나면 reply가 채워져요. 초록색 부분이 방금 채워진 값이에요. 노드끼리는 서로 호출하지 않고 상태로만 값을 주고받아요. 그래서 분류 노드를 고쳐도 답글 노드는 그대로 둘 수 있어요.")

# =====================================================================================================================
# part 2: 상태와 노드
# =====================================================================================================================
TYPED = '''from typing import TypedDict


class ReviewState(TypedDict):
    review: str
    label: str
    reply: str'''
o = d.page("typed", "2. 상태와 노드", "TypedDict로 상태에 들어갈 키를 정해요")
c = Code(96, 200, 1728, TYPED, title="review_graph.py", fs=40, sid="typed")
o.append(c.html())
o.append(c.mark(1, 3, "ReviewState", ST))
o.append(c.tag(2, 4, "처음에 넣는 리뷰", Q, size=30))
o.append(c.tag(3, 5, "classify가 채워요", ST, size=30))
o.append(c.tag(3, 6, "thank나 apologize가 채워요", ST, size=30))
o.append(caption(c.top + c.h + 50, "키와 타입을 적어 두는 클래스예요. 2강의 Pydantic 모델과 달리 값을 검사하지 않아요.", 4))
o.append(why("노드가 늘어도 어떤 값을 주고받는지 이 클래스에서 확인할 수 있어요", 4))
o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 116}px;width:1728px;font-size:30px;color:{GRAY}", "전체 코드는 src/review_graph.py에 있어요. 7쪽부터는 필요한 부분만 옮겼어요."))
d.save("typed", o, "그래프를 만들 때는 상태부터 정해요. TypedDict는 딕셔너리에 어떤 키가 있고 값의 타입이 무엇인지 적어 두는 파이썬 클래스예요. review는 처음에 우리가 넣고, label은 분류 노드가, reply는 답글 노드가 채워요. 2강의 Pydantic 모델과 비슷하게 생겼지만 값을 검사하지 않아서 숫자를 넣어도 오류가 나지 않아요. 상태에는 여러 노드가 함께 쓰는 값만 넣으면 돼요. 프롬프트 문장은 노드 안에서 만들어요.", part=("p2", "상태와 노드"))

NODE = '''class Label(BaseModel):
    label: Literal["좋음", "나쁨", "섞임"]


classifier = model.with_structured_output(Label)


def classify(state: ReviewState) -> dict:
    result = classifier.invoke(
        "쇼핑몰 리뷰를 좋음, 나쁨, 섞임 중 하나로 분류해요. 칭찬과 불만이 같이 있으면 섞임이에요.\\n\\n"
        f"<review>\\n{state['review']}\\n</review>"
    )
    return {"label": result.label}'''
o = d.page("node", "2. 상태와 노드", "노드는 상태를 받아서 바꿀 값만 반환해요")
c = Code(96, 200, 1728, NODE, title="review_graph.py", fs=27, sid="node")
o.append(c.html())
o.append(c.lsp(1, 7))
o.append(c.tag(1, 7, "상태 전체를 받아요", ST))
o.append(c.mark(2, 10, "state['review']", Q))
o.append(c.lsp(3, 12))
o.append(c.tag(3, 12, "바꿀 값만 반환해요", ST))
o.append(lspot_off(4))
o.append(caption(c.top + c.h + 46, "review를 반환하지 않아도 상태에 그대로 남아요. 반환한 키만 바뀌어요.", 4))
d.save("node", o, "리뷰를 분류하는 노드예요. 노드는 평범한 파이썬 함수이고, 상태 딕셔너리 전체를 인자로 받아요. 여기서 리뷰를 꺼내 모델에게 보내요. with_structured_output을 썼으니 결과는 좋음, 나쁨, 섞임 중 하나예요. 마지막 줄에서는 상태 전체가 아니라 label만 담은 딕셔너리를 반환해요. 그래프가 이 값을 원래 상태에 합치기 때문에 review는 그대로 남아요.")

THANK = '''def thank(state: ReviewState) -> dict:
    return {"reply": "좋은 리뷰 감사해요! 다음에도 예쁜 문구로 보답할게요."}


def apologize(state: ReviewState) -> dict:
    reply = model.invoke([...])  # 해요체 두 문장 사과 답글
    return {"reply": reply.content}'''
o = d.page("thank_apo", "2. 상태와 노드", "좋은 리뷰에는 모델을 호출하지 않고 답해요")
c = Code(96, 200, 1728, THANK, title="review_graph.py", fs=34, sid="thank_apo")
o.append(c.html())
o.append(c.tag(1, 0, "정해 둔 문장이에요", ST, size=28))
o.append(c.mark(2, 5, "model.invoke([...])", A))
o.append(c.tag(2, 4, "모델이 리뷰를 읽고 써요", A, size=28))
SYS_AP = "당신은 '우리 문구' 관리자예요. 답글은 해요체로, 두 문장만 써요. 예: 오래 기다리게 해서 죄송해요. 출고가 늦어질 때는 문자로 바로 알려 드릴게요."
o.append(stack(96, c.top + c.h + 40, 1728, [bubble_flow(SYS_AP, who="[...]에 들어 있는 시스템 프롬프트", color=MSG, order=3, fs=30)]))
d.save("thank_apo", o, "답글을 쓰는 노드 두 개예요. 둘 다 reply만 반환해요. thank는 관리자가 정해 둔 문장을 반환하니 모델을 호출하지 않아요. 좋은 리뷰가 많을수록 시간과 요금을 아껴요. apologize는 모델을 호출해 리뷰에 맞춰 사과하는 답글을 써요. 메시지 목록은 길어서 줄였고, 그 안에 있는 시스템 프롬프트를 아래에 옮겼어요. LLM API와 프롬프팅 4강에서처럼 답글 예시를 하나 넣어서 길이와 말투를 맞췄어요.")

o = d.page("final", "2. 상태와 노드", "invoke는 실행이 끝난 뒤의 상태를 반환해요")
t = Term(96, 200, 1728, [("py", 'graph.invoke({"review": "상담원이 친절해요!"})')] + out_rows(O("162-06")), fs=27, lh=1.9, title="파이썬", sid="final")
o.append(t.html())
o.append(t.mark(1, 1, "'review': '상담원이 친절해요!'", Q))
o.append(t.mark(2, 1, "'label': '좋음'", ST))
o.append(t.mark(3, None, "'reply'", ST))
fy = t.top + t.h + 100
items = [("처음 넣은 값", "{'review': …}", Q), ("classify", "{'label': '좋음'}", ST), ("thank", "{'reply': …}", ST)]
row = ""
for k, (who, val, col) in enumerate(items):
    if k:
        row += p(f"position:relative;top:-20px;font-size:60px;font-weight:700;color:{GRAY}", "+")
    row += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px">' + p(f"font-size:32px;font-weight:700;color:{SUB}", e(who))
            + p(f"padding:26px 28px;border-radius:14px;background:#FFFFFF;border:3px solid {col};font-family:{MONO};font-size:44px;font-weight:700;color:{col};white-space:nowrap", e(val)) + '</div>')
o.append(f'<div{STAGGER(4, 120)} style="position:absolute;left:96px;top:{fy}px;width:1728px;display:flex;flex-direction:row;align-items:flex-end;gap:28px">{row}</div>')
o.append(caption(fy + 250, "처음 넣은 값에 노드가 반환한 값을 차례로 합친 결과예요.", 5))
d.save("final", o, "그래프도 4강의 에이전트처럼 invoke로 실행해요. review만 넣었는데 결과에는 label과 reply도 있어요. label은 classify가, reply는 thank가 반환한 값이에요. 아래 그림처럼 처음 넣은 값에 노드가 반환한 딕셔너리를 하나씩 합친 거예요. invoke로 실행하면 마지막 노드가 끝난 다음에 이 상태를 한 번에 받아요.")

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
o = d.page("edges", "3. 엣지와 분기", "노드를 추가하고 실행 순서대로 이어요")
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
o.append(c.tag(5, 8, "실행할 수 있는 그래프로 묶어요", ST))
o.append(caption(c.top + c.h + 50, "START는 시작, END는 끝을 나타내요. 실선은 항상 가는 경로예요.", 5, size=28, w=1140))
d.save("edges", o, "그래프를 조립하는 코드예요. StateGraph에 상태 클래스를 넘기고, add_node로 이름과 함수를 짝지어 노드 세 개를 추가해요. START에서 classify로 이었으니 분류가 첫 단계예요. 그다음 줄의 조건부 엣지에서는 분류 결과에 따라 두 노드 중 하나로 가요. 이 줄은 다음 장에서 자세히 볼게요. 답글을 쓴 다음에는 END로 가서 끝나요. 마지막에 compile을 호출하면 지금까지 적은 노드와 엣지가 실행할 수 있는 그래프로 묶여요.", part=("p3", "엣지와 분기"))

ROUTE = '''def route(state: ReviewState) -> str:
    if state["label"] == "좋음":
        return "thank"
    return "apologize"


builder.add_conditional_edges("classify", route, ["thank", "apologize"])'''
o = d.page("route", "3. 엣지와 분기", "route가 반환한 이름이 다음 노드가 돼요")
c = Code(96, 200, 1728, ROUTE, title="review_graph.py", fs=30, sid="route")
o.append(c.html())
o.append(c.mark(1, 2, '"thank"', ST))
o.append(c.mark(1, 6, '"thank"', ST))
o.append(c.mark(2, 3, '"apologize"', A))
o.append(c.mark(2, 6, '"apologize"', A))
o.append(c.under(3, 6, '["thank", "apologize"]', SET))
rows_ = [["좋음", '"thank"', "thank"], ["나쁨", '"apologize"', "apologize"], ["섞임", '"apologize"', "apologize"]]
o.append(table(96, c.top + c.h + 36, 1728, [("label", 420), ("route()가 반환한 값", 560), ("다음 노드", 748)], rows_, fs=28, rowh=66,
               colors={(0, 2): ST, (1, 2): A, (2, 2): A}, mono_cols=(1, 2), attrs=STAGGER(4, 80)))
o.append(why("분기를 노드 밖에 적어 두면 그래프 그림에 모든 경로가 나와요", 4))
d.save("route", o, "route는 상태를 보고 다음 노드의 이름을 반환하는 함수예요. label이 좋음이면 thank를, 아니면 apologize를 반환해요. add_conditional_edges에는 어느 노드 다음에 고를지, 고르는 함수, 갈 수 있는 노드의 목록을 차례로 넘겨요. 밑줄 친 목록에 없는 이름을 반환하면 KeyError가 나요. 노드를 만들어 두었어도 마찬가지예요. 그래서 노드를 추가할 때는 add_node와 이 목록에 같은 이름을 적어요. 나쁨과 섞임이 같은 노드로 간다는 점은 다음 장의 결과를 볼 때 다시 얘기할게요.")

o = d.page("run3", "3. 엣지와 분기", "분류 하나가 틀렸지만 답글은 모두 달렸어요")
t = Term(96, 200, 1728, [("cmd", "uv run review_graph.py")] + out_rows(O("162-01"), "ai"), fs=26, title="터미널", sid="run3")
o.append(t.html())
o.append(t.tag(1, t.find("분류: 좋음"), "모델 1번 (분류)", ST))
o.append(t.tag(3, t.find("분류: 섞임"), "칭찬이 없으니 나쁨이어야 해요", ERR))
o.append(t.tag(2, t.find("분류: 섞임", 1), "모델 2번 (분류, 답글)", A))
o.append(t.mark(4, t.find("24시간 내에"), "24시간 내에 바로 문자로 안내드릴게요.", ERR))
o.append(caption(t.top + t.h + 40, "24시간 안에 알려 주겠다는 약속은 모델이 지어냈어요. 게시하기 전에 사람이 확인해야 해요.", 4))
d.save("run3", o, "리뷰 세 개를 실행한 결과예요. 첫 번째 리뷰는 좋음으로 분류돼 정해 둔 인사가 달렸어요. 모델은 분류할 때 한 번만 호출했어요. 두 번째 리뷰에는 칭찬이 없으니 나쁨이어야 하는데 섞임으로 분류했어요. 그래도 나쁨과 섞임은 같은 노드로 가기 때문에 답글만 보면 틀린 줄 몰라요. 나중에 label로 나쁨 리뷰를 세면 실제보다 적게 나와요. 답글도 읽어 보세요. 24시간 안에 문자로 안내하겠다는 약속은 쇼핑몰이 정한 적이 없어요. 이대로 게시하면 회사가 지켜야 할 약속이 돼요. 6강에서는 게시하기 전에 관리자가 확인하는 단계를 넣어요.")

o = d.page("mermaid", "3. 엣지와 분기", "draw_mermaid로 그래프의 모양을 확인해요")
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
o.append(p(f"position:absolute;left:1173px;top:800px;width:634px;font-size:22px;color:{GRAY};text-align:center", "mermaid.live에 붙여 넣으면 이런 그림이 나와요", fade(1)))
o.append(caption(t.top + t.h + 40, "실선(-->)은 항상 가는 경로, 점선(-.->)은 route가 고르는 경로예요.", 3))
d.save("mermaid", o, "그래프를 의도한 대로 연결했는지 그림으로 확인해 볼게요. get_graph().draw_mermaid()를 실행하면 그래프의 모양이 Mermaid 문법으로 나와요. 이 글을 mermaid.live에 붙여 넣으면 오른쪽 같은 그림이 나와요. 실선은 항상 가는 경로이고, 점선은 실행할 때 고르는 경로예요. 점선은 add_conditional_edges에 넘긴 목록의 이름마다 하나씩 그려져서 두 개예요. 그림을 그릴 때는 모델을 호출하지 않으니 노드를 추가할 때마다 이 그림부터 확인해 보세요.")

# =====================================================================================================================
# part 4: 한 걸음씩 보기
# =====================================================================================================================
STEPS = '''from review_graph import graph

for update in graph.stream({"review": "주문하고 일주일을 기다렸어요."}, stream_mode="updates"):
    for node, change in update.items():
        print(f"[{node}]", change)'''
o = d.page("updates", "4. 한 걸음씩 보기", "노드가 끝날 때마다 바뀐 값을 받아요")
c = Code(96, 200, 1728, STEPS, title="steps.py", fs=28, sid="updates")
o.append(c.html())
o.append(c.mark(1, 2, 'stream_mode="updates"', SET))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run steps.py")] + out_rows(O("162-03"), "ai"), fs=28, title="터미널", sid="updates")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(3, 1, "[classify]", ST))
o.append(t.mark(3, 2, "[apologize]", ST))
o.append(t.tag(3, 1, "classify가 반환한 값이에요", ST))
o.append(caption(t.top + t.h + 44, "같은 리뷰인데 이번에는 24시간 안에 배송을 마치겠다고 약속했어요.", 4))
d.save("updates", o, "invoke로 실행하면 그래프가 모두 끝나야 결과를 받아요. 불만 리뷰는 모델을 두 번 호출하니 몇 초를 기다려야 하죠. stream으로 실행하면 노드가 하나 끝날 때마다 값을 받아요. stream_mode를 updates로 정하면 방금 끝난 노드의 이름과 그 노드가 반환한 값이 와요. 분류하는 중, 답글 쓰는 중이라고 화면에 보여 줄 때 쓰기 좋아요. 결과가 이상할 때는 위에서부터 읽어서 어느 노드부터 틀렸는지 찾아요. 앞에서 실행한 리뷰와 같은데 답글의 약속이 달라졌어요. 모델이 쓴 글은 한 번 괜찮았더라도 다음 실행에서 다른 약속이 나올 수 있어요.", part=("p4", "한 걸음씩 보기"))

o = d.page("values", "4. 한 걸음씩 보기", "values로 바꾸면 매번 상태 전체가 와요")
tu = Term(96, 200, 1728, out_rows(O("162-14"), "ai"), fs=26, title='stream_mode="updates" · 상담원이 친절해요!', sid="values")
tv = Term(96, 200 + tu.h + 30, 1728, out_rows(O("162-07"), "ai"), fs=26, title='stream_mode="values" · 상담원이 친절해요!', sid="values")
o += [tu.html(), tv.html()]
o.append(tu.mark(1, 0, "'classify'", ST))
o.append(tu.mark(1, 1, "'thank'", ST))
o.append(tv.mark(2, 1, "'label': '좋음'", ST))
o.append(tv.mark(3, 2, "'reply'", ST))
rows_ = [["invoke", "마지막 상태 한 번", "결과만 필요할 때"], ['stream "updates"', "노드가 바꾼 값", "진행 상황을 보여 줄 때"], ['stream "values"', "그때까지의 상태 전체", "단계마다 전체 값을 확인할 때"]]
o.append(table(96, tv.top + tv.h + 34, 1728, [("실행 방법", 520), ("받는 값", 560), ("쓰는 경우", 648)], rows_, fs=28, rowh=74, mono_cols=(0,),
               colors={(1, 0): SET, (2, 0): SET}, attrs=STAGGER(4, 80)))
d.save("values", o, "같은 리뷰를 stream_mode만 바꿔서 두 번 실행했어요. updates에서는 노드 이름과 그 노드가 반환한 값이 두 번 와요. values에서는 상태 전체가 세 번 와요. 처음 넣은 상태가 먼저 오고, 노드가 끝날 때마다 값이 하나씩 늘어난 상태가 와요. 5쪽에서 본 카드 세 장이 바로 이 출력이에요. 진행 상황을 보여 줄 때는 updates를, 단계마다 전체 값을 확인할 때는 values를 쓰고, 결과만 필요하면 invoke를 쓰면 돼요.")

# =====================================================================================================================
# part 5: 대화 기억
# =====================================================================================================================
CHAT = '''def chat(state: MessagesState) -> dict:
    reply = model.invoke([SYSTEM] + state["messages"])
    return {"messages": [reply]}  # 앞의 메시지를 덮어쓰지 않고 뒤에 붙여요.


builder = StateGraph(MessagesState)
builder.add_node("chat", chat)
builder.add_edge(START, "chat")
graph = builder.compile(checkpointer=InMemorySaver())'''
o = d.page("msgstate", "5. 대화 기억", "MessagesState에는 대화가 차례로 쌓여요")
c = Code(96, 200, 1728, CHAT, title="memory_chat.py", fs=34, sid="msgstate")
o.append(c.html())
o.append(c.mark(1, 0, "MessagesState", ST))
o.append(c.mark(1, 5, "MessagesState", ST))
o.append(c.mark(2, 1, '[SYSTEM] + state["messages"]', MSG))
o.append(c.mark(3, 8, "checkpointer=InMemorySaver()", SET))
o.append(caption(c.top + c.h + 50, "SYSTEM은 상태에 저장하지 않고, 모델을 호출할 때마다 맨 앞에 붙여요.", 4))
d.save("msgstate", o, "이번에는 앞의 대화를 이어 가는 주문 도우미를 만들어요. 상태 클래스를 직접 만들지 않고 LangGraph에 있는 MessagesState를 써요. messages라는 키에 대화 메시지가 목록으로 들어 있어요. chat 노드는 시스템 프롬프트 뒤에 지금까지의 메시지를 붙여 모델을 호출하고, 답 하나를 반환해요. 앞에서 본 label에는 마지막 값만 남지만, messages에는 반환한 메시지가 목록 끝에 추가돼요. 마지막 줄의 checkpointer에는 대화를 저장할 객체를 넘겨요.", part=("p5", "대화 기억"))

o = d.page("saver", "5. 대화 기억", "체크포인터는 thread_id마다 상태를 저장해요")
CFG = '''config = {"configurable": {"thread_id": thread_id}}
result = graph.invoke({"messages": [{"role": "user", "content": text}]}, config)'''
c = Code(96, 200, 1728, CFG, title="memory_chat.py", fs=30, sid="saver")
o.append(c.html())
o.append(c.mark(1, 0, '"thread_id": thread_id', SET))
gy = c.top + c.h + 80
o.append(nbox(96, gy + 105, 320, 190, "고객 메시지", Q, "chat-1의 두 번째 질문", order=2, fs=36, mono=False))
o.append(arrow(424, gy + 200, 472, gy + 200, Q, 2))
o.append(nbox(480, gy + 105, 270, 190, "chat 노드", ST, "모델을 호출해요", order=2, fs=36, mono=False))
o.append(f'<div{rise(1)} style="position:absolute;left:1060px;top:{gy}px;width:764px;height:400px;box-sizing:border-box;border-radius:16px;border:4px solid {SET};background:#FFFFFF;'
         f'display:flex;flex-direction:column;justify-content:center;gap:24px;padding:22px 30px">'
         + p(f"font-family:{MONO};font-size:34px;font-weight:700;color:{SET}", "InMemorySaver")
         + "".join(f'<div style="display:flex;flex-direction:row;align-items:center;gap:24px;padding:24px 24px;border-radius:10px;background:{GROUND}">'
                   + p(f"width:170px;flex:none;font-family:{MONO};font-size:34px;font-weight:700;color:{INK}", k) + p(f"font-size:34px;color:{INK}", v) + '</div>'
                   for k, v in (("chat-1", "메시지 2개 → 4개"), ("chat-2", "메시지 2개"))) + '</div>')
o.append(svg_line(3, 1050, gy + 165, 758, gy + 165, SET))
o.append(label(904, gy + 126, "앞의 대화 불러오기", SET, 3, size=26, mono=False))
o.append(arrow(758, gy + 235, 1050, gy + 235, SET, 4))
o.append(label(904, gy + 276, "새 대화 저장하기", SET, 4, size=26, mono=False))
o.append(why("새 메시지만 넘겨도 저장된 대화에 이어서 답할 수 있어요", 4))
d.save("saver", o, "compile에 checkpointer를 넘기면 노드가 끝날 때마다 상태를 저장해요. 어느 대화에 저장할지는 실행할 때 넘기는 thread_id로 정해요. 같은 thread_id로 다시 실행하면 저장된 메시지를 불러와 새 메시지 앞에 붙여요. 여기서는 읽기 쉽게 chat-1, chat-2라고 적었지만, 회사에서는 추측하기 어려운 값을 서버에서 만들고 로그인한 고객의 대화인지도 확인해요. 그러지 않으면 번호만 바꿔서 다른 고객의 대화를 읽을 수 있어요. InMemorySaver는 메모리에 저장하니 프로그램을 끄면 기록이 사라져요. 6강에서는 PostgreSQL에 저장해요.")

o = d.page("tables", "5. 대화 기억", "chat-2에서는 같은 질문에 앞의 주문이 나오지 않아요")
t = Term(96, 200, 1728, [("cmd", "uv run memory_chat.py")] + out_rows(O("162-04"), "ai"), fs=32, title="터미널", sid="tables")
o.append(t.html())
o.append(t.mark(1, 2, "(기록 2개)", SET))
o.append(t.mark(1, 4, "(기록 4개)", SET))
o.append(t.mark(2, 4, "스프링노트 하나와 지우개 하나예요.", A))
o.append(t.mark(3, 6, "(기록 2개)", SET))
o.append(t.mark(3, 6, "아직 주문하신 내용이 없어요.", A))
cy = t.top + t.h + 60


def chips(y, name, kinds, order):
    s = p(f"position:absolute;left:96px;top:{y}px;width:200px;font-family:{MONO};font-size:34px;font-weight:700;line-height:76px;color:{INK}", name)
    for k, kind in enumerate(kinds):
        col = Q if kind == "고객" else A
        s += p(f"position:absolute;left:{300 + k * 250}px;top:{y}px;width:226px;height:76px;box-sizing:border-box;border-radius:38px;border:3px solid {col};background:#FFFFFF;"
               f"font-size:32px;font-weight:700;line-height:70px;text-align:center;color:{col}", kind, rise(order) + DELAY(k * 80))
    return s


o.append(chips(cy, "chat-1", ["고객", "도우미", "고객", "도우미"], 4))
o.append(chips(cy + 104, "chat-2", ["고객", "도우미"], 4))
d.save("tables", o, "chat-1에서 스프링노트와 지우개를 주문한 다음 방금 무엇을 주문했는지 물었어요. 매번 새 메시지 하나만 넘겼는데 기록이 2개에서 4개로 늘었고, 주문한 상품도 맞게 답했어요. chat-2에서 같은 질문을 하면 기록이 2개예요. 저장된 대화가 없으니 아직 주문한 내용이 없다고 답했어요. 이 답은 시스템 프롬프트에 미리 적어 둔 문장이에요. 이 문장을 빼고 시험했더니 모델이 하지 않은 주문을 지어냈어요. 그래서 기록이 없을 때 할 말도 프롬프트에 적어 둬요.")

o = d.page("log", "5. 대화 기억", "chat-1에 고객과 도우미의 메시지가 쌓였어요")
t = Term(96, 200, 1728, [("py", 'for n, m in enumerate(result["messages"], start=1): print(f"{n}. [{m.type}] {m.content}")')] + out_rows(O("162-13"), "ai"),
         fs=30, title="파이썬 · chat-1에서 두 번 대화한 뒤", sid="log")
o.append(t.html())
o.append(t.mark(1, 1, "[human]", Q))
o.append(t.mark(1, 3, "[human]", Q))
o.append(t.mark(2, 2, "[ai]", A))
o.append(t.mark(2, 4, "[ai]", A))
ly = t.top + t.h + 70
o.append(p(f"position:absolute;left:96px;top:{ly}px;width:820px;font-size:36px;font-weight:700;color:{INK}", "ReviewState의 label", rise(3)))
o.append(p(f"position:absolute;left:96px;top:{ly + 76}px;width:820px;font-family:{MONO};font-size:34px;color:{ST};white-space:nowrap",
           "'좋음' → 새 값으로 바뀌어요", rise(3)))
o.append(p(f"position:absolute;left:1004px;top:{ly}px;width:820px;font-size:36px;font-weight:700;color:{INK}", "MessagesState의 messages", rise(3)))
o.append(p(f"position:absolute;left:1004px;top:{ly + 76}px;width:820px;font-family:{MONO};font-size:34px;color:{ST};white-space:nowrap",
           "[1, 2, 3] + [4] → [1, 2, 3, 4]", rise(3)))
o.append(caption(ly + 190, "모델을 호출할 때마다 이 목록을 모두 보내요. 대화가 길어지면 토큰도 늘어요.", 4))
d.save("log", o, "chat-1에서 두 번 대화한 뒤 messages를 하나씩 출력했어요. human과 ai가 번갈아 네 개 있어요. 우리가 넘긴 것은 고객의 메시지 두 개이고, 도우미의 메시지는 chat 노드가 반환한 값이 추가된 거예요. 아래에서 두 상태의 차이를 비교해 보세요. label은 새 값으로 바뀌고, messages에는 새 메시지가 끝에 추가돼요. 대화가 길어지면 모델에 보내는 토큰도 늘어요. 오래된 대화를 줄이는 방법은 LLM 운영 1강에서 배워요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "다음 단계를 누가 정할지에 따라 골라요")
rows_ = [["다음 단계를 정하는 쪽", "모델이 실행할 때마다 골라요", "개발자가 엣지로 적어 둬요"],
         ["모델을 호출하는 횟수", "실행해 봐야 알 수 있어요", "경로마다 정해져 있어요 (좋은 리뷰는 1번)"],
         ["잘 맞는 일", "질문마다 필요한 도구가 다른 일", "확인, 계산, 기록처럼 순서가 정해진 일"],
         ["직접 만든 예", "4강의 안내 에이전트", "리뷰 답글, 주문 도우미"]]
o.append(table(96, 210, 1728, [("", 440), ("create_agent()", 600), ("StateGraph", 688)], rows_, fs=30, rowh=124,
               colors={(0, 1): A, (0, 2): ST}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 124) + 44, "두세 단계이고 상태를 저장할 필요가 없으면 파이썬 함수만으로 충분해요.", 2))
d.save("compare", o, "4강의 create_agent와 오늘 만든 그래프를 비교했어요. create_agent에서는 모델이 다음 단계를 골라요. 질문마다 필요한 도구가 다를 때 잘 맞지만, 모델을 몇 번 호출할지는 실행해 봐야 알아요. StateGraph에서는 개발자가 순서와 분기를 정해요. 환불처럼 확인, 계산, 기록을 차례로 해야 하는 일에 맞아요. 대신 정해 두지 않은 경우는 처리하지 못하고, 분류가 틀리면 그다음 단계도 틀려요. 일의 순서를 먼저 글로 적어 보세요. 늘 같은 순서로 적을 수 있으면 그래프로 만들면 돼요.", part=("p6", "비교와 오류"))

TYPO = '''def classify(state: ReviewState) -> dict:
    return {"lable": "좋음"}'''
o = d.page("e_typo", "6. 비교와 오류", "키 이름을 잘못 적으면 오류 없이 값이 사라져요")
c = Code(96, 196, 1728, TYPO, title="키 이름을 잘못 적은 노드", fs=36, sid="e_typo")
o.append(c.html())
o.append(c.box(1, 1, '"lable"', ERR, pad=-1, width=4))
t = Term(96, c.top + c.h + 32, 1728, [("py", 'graph.invoke({"review": "상담원이 친절해요!"})')] + out_rows(O("162-08")), fs=34, title="파이썬 · 이 노드만 있는 그래프", sid="e_typo")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.tag(3, 1, "label이 없는데 오류가 나지 않아요", ERR, size=32))
t2 = Term(96, t.top + t.h + 32, 1728, [("cmd", "uv run review_graph.py")] + out_rows(O("162-15")), fs=30, title="터미널 · 분기가 있는 그래프에서 실행한 결과의 마지막 두 줄", sid="e_typo", tid="etypo_t")
o.append(f'<div{rise(4)}>' + t2.html() + '</div>')
o.append(t2.box(5, t2.find("KeyError"), "KeyError: 'label'", ERR))
o.append(t2.tag(5, t2.find("KeyError"), 'route에서 state["label"]을 읽을 때', ERR, size=30))
o.append(caption(t2.top + t2.h + 40, "두 경우 모두 노드가 반환한 키를 상태 클래스의 키와 비교하면 원인이 나와요.", 5))
d.save("e_typo", o, "classify가 label 대신 lable을 반환하도록 일부러 틀리게 적었어요. 모델을 호출하지 않고 좋음을 바로 반환하게 줄인 코드예요. 가운데는 이 노드만 있는 그래프를 실행한 결과인데, 오류가 나지 않고 label만 빠졌어요. 상태에 없는 키를 반환하면 아무 알림 없이 버려져요. 아래는 분기가 있는 그래프에 같은 실수를 넣은 결과예요. route가 label을 읽으려다 KeyError로 멈췄어요. 오류는 route에서 났지만 고칠 곳은 그 앞의 classify예요. 값이 빠졌거나 KeyError에 상태의 키가 나오면, 앞 노드가 반환한 키를 상태 클래스와 비교해 보세요.")

RT = '''def route(state: ReviewState) -> str:
    if state["label"] == "좋음":
        return "thanks"
    return "apologize"'''
o = d.page("e_name", "6. 비교와 오류", "목록에 없는 노드 이름을 반환하면 KeyError가 나요")
c = Code(96, 200, 1728, RT, title="노드 이름을 잘못 적은 route", fs=36, sid="e_name")
o.append(c.html())
o.append(c.ring(1, 2, '"thanks"', ERR))
t = Term(96, c.top + c.h + 40, 1728, [("cmd", "uv run review_graph.py")] + out_rows(O("162-09")), fs=30, title="터미널 · 마지막 두 줄", sid="e_name", tid="ename_t")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(shake(2, "ename_t"))
o.append(t.box(3, t.find("KeyError"), "KeyError: 'thanks'", ERR))
o.append(t.mark(4, t.find("During task"), "'classify'", ST))
o.append(caption(t.top + t.h + 50, "route는 classify가 끝난 직후 실행돼서 오류에 classify라고 나와요.", 4))
d.save("e_name", o, "이번에는 route가 thank 대신 thanks를 반환했어요. add_conditional_edges의 목록에는 thank와 apologize만 있어서 KeyError가 나요. 아래 줄에는 classify를 실행하는 중에 오류가 났다고 나와요. route가 classify에 이어서 실행되기 때문이에요. 그래서 classify 함수만 살펴보면 원인을 찾지 못해요. KeyError에 나온 이름을 route, 목록, add_node에 적은 이름과 비교하세요. 목록을 생략하면 이름이 틀려도 경고만 나오고 답글 없이 끝나니, 목록은 항상 적는 편이 좋아요. 화면에는 오류의 마지막 두 줄만 옮겼어요.")

o = d.page("e_two", "6. 비교와 오류", "START 엣지나 thread_id가 없으면 ValueError가 나요")
NOSTART = '''builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_edge("classify", END)
builder.compile()'''
c1 = Code(96, 200, 1728, NOSTART, title="START 엣지가 없는 그래프", fs=26, sid="e_two")
t1 = Term(96, c1.top + c1.h + 12, 1728, out_rows(O("162-10")), fs=22, title="터미널 · 마지막 줄", sid="e_two")
NOTID = 'graph.invoke({"messages": [{"role": "user", "content": "스프링노트 한 개 주세요."}]})'
c2 = Code(96, t1.top + t1.h + 44, 1728, NOTID, title="thread_id 없이 실행한 주문 도우미", fs=26, sid="e_two")
t2 = Term(96, c2.top + c2.h + 12, 1728, out_rows(O("162-11")), fs=22, title="터미널 · 마지막 줄", sid="e_two")
o += [c1.html(), t1.html(), f'<div{rise(2)}>' + c2.html() + '</div>', f'<div{rise(2)}>' + t2.html() + '</div>']
o.append(t1.under(1, 0, "add at least one edge from START", ERR))
o.append(t2.under(3, 0, "thread_id", ERR))
d.save("e_two", o, "위는 START에서 나가는 엣지를 빠뜨린 그래프예요. 어디서 시작할지 알 수 없어서 compile할 때 바로 오류가 나요. 아래는 체크포인터를 붙인 주문 도우미를 thread_id 없이 실행한 결과예요. 어느 대화에 저장할지 정할 수 없어서 멈췄어요. 두 오류는 메시지에 무엇이 필요한지 적혀 있어서 고치기 쉬워요. thread_id를 넣었지만 실행할 때마다 값이 다른 경우가 더 찾기 어려워요. 오류 없이 매번 새 대화가 시작되거든요.")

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
o = d.page("desk_code", "7. 실제 상황", "문의를 분류해 주문, 환불, 기타 담당에게 보내요")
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
o.append(caption(c.top + c.h + 46, "담당 노드는 정해 둔 문장으로 답해요. 모델은 분류할 때만 호출해요.", 4, w=1160))
d.save("desk_code", o, "같은 방법으로 고객 문의를 나눠 볼게요. sort_question 노드가 문의를 주문, 환불, 기타 중 하나로 분류해요. pick_desk는 분류 결과를 보고 담당 노드의 이름을 반환하고, 조건부 엣지가 그 노드로 보내요. 담당 노드는 정해 둔 안내 문장을 반환하니 모델은 한 번만 호출해요. pick_desk의 마지막 줄을 보세요. 주문도 환불도 아니면 모두 기타로 가요. 새 담당을 추가하면서 if를 빠뜨려도 오류 없이 기타로 가니 조심하세요. 전체 코드는 src/desk_graph.py에 있어요.", part=("p7", "실제 상황"))

o = d.page("desk_run", "7. 실제 상황", "문의 세 개가 모두 맞는 담당으로 갔어요")
t = Term(96, 200, 1728, out_rows(O("162-12"), "ai"), fs=29, title="터미널 · 문의 세 개를 stream으로", sid="desk_run")
o.append(t.html())
o.append(t.mark(1, t.find("'topic': '주문'"), "'topic': '주문'", ST))
o.append(t.mark(1, t.find("'topic': '환불'"), "'topic': '환불'", ST))
pk = t.find("주차")
o.append(t.mark(1, pk + 1, "'topic': '기타'", ST))
o.append(t.tag(2, pk + 1, "답이 이상하면 이 줄부터 확인해요", SET))
o.append(caption(t.top + t.h + 44, "문의 세 개만으로는 얼마나 자주 틀리는지 알 수 없어요. 7강에서 여러 예를 모아 채점해요.", 3))
d.save("desk_run", o, "문의 세 개를 updates로 실행했어요. 스프링노트를 살 수 있는지 묻는 문의는 주문, 깨진 스탬프 문의는 환불, 주차 문의는 기타로 갔어요. 이번에는 모두 맞았지만, 앞에서 일주일을 기다렸다는 리뷰를 잘못 분류한 것처럼 다른 문의에서는 틀릴 수 있어요. 담당이 틀렸다면 sort_question 줄부터 보세요. topic이 틀렸으면 분류 프롬프트를 고치고, topic은 맞는데 담당이 다르면 pick_desk를 고쳐요. 여러 예를 모아 점수를 매기는 방법은 7강에서 배워요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["노드가 값을 반환했는데 상태에 없어요", "상태에 없는 키 이름(lable)을 반환했어요", "상태 클래스의 키 이름과 맞추기"],
           ["KeyError: 'label'", "앞 노드가 키 이름을 잘못 적어 label이 없어요", "앞 노드가 반환한 키 확인하기"],
           ["KeyError: 'thanks'", "route가 목록에 없는 이름을 반환했어요", "route, 목록, add_node의 이름 맞추기"],
           ["ValueError: Graph must have an entrypoint", "START에서 나가는 엣지가 없어요", 'builder.add_edge(START, "첫 노드")'],
           ["ValueError: Checkpointer requires … thread_id", "체크포인터가 있는데 thread_id가 없어요", '{"configurable": {"thread_id": …}}'],
           ["앞의 대화를 기억하지 못해요", "실행할 때마다 thread_id가 달라요", "같은 대화에는 같은 값 넘기기"],
           ["다른 담당 노드로 가요", "분류 결과가 틀렸어요", "stream으로 분류 값을 확인하고 프롬프트 고치기"]],
          "오늘 만난 오류와 증상이에요. KeyError와 ValueError 줄에는 오류 메시지의 앞부분을 적었으니 터미널에 나온 글과 비교하면 돼요. 첫 번째 줄과 마지막 두 줄은 오류가 나지 않아서 찾기 더 어려워요. 결과가 이상하면 stream으로 노드마다 반환한 값을 출력하고, 처음으로 틀린 줄을 찾으세요.", fs=25, rowh=96, cols=(("메시지·증상", 640), ("원인", 484), ("해결", 604)))
d.recap([("상태에 들어갈 값을 정할 때", "TypedDict", "class ReviewState(TypedDict): ...", ST),
         ("항상 같은 노드로 갈 때", "add_edge", 'builder.add_edge(START, "classify")', ST),
         ("상태에 따라 나눌 때", "조건부 엣지", 'add_conditional_edges("classify", route, [...])', ST),
         ("어느 단계가 틀렸는지 볼 때", "stream", 'graph.stream(입력, stream_mode="updates")', SET),
         ("대화를 이어 갈 때", "checkpointer", "builder.compile(checkpointer=InMemorySaver())", SET),
         ("고객마다 대화를 나눌 때", "thread_id", '{"configurable": {"thread_id": "chat-1"}}', SET)],
        "6강에서는 답글을 게시하기 전에 그래프를 멈추고 관리자에게 승인받아요. 멈춘 상태는 PostgreSQL에 저장해요.",
        "오늘 쓴 기능을 상황별로 모았어요. 상태는 TypedDict로 정하고, 노드를 엣지로 이어요. 상태에 따라 다음 단계가 달라지면 조건부 엣지를 써요. 결과가 이상할 때는 stream으로 노드마다 확인하고, 대화를 이어 가려면 체크포인터와 thread_id를 써요. 오늘 만든 답글은 모델이 쓴 약속이 그대로 나왔죠. 다음 강의에서는 게시하기 전에 그래프를 멈추고 사람이 확인하게 만들어요.")
d.cheatsheet("LangGraph로 순서를 정하고 실행하기",
             ("그래프 만들기", ST, [("TypedDict", "상태의 키와 타입 정하기"), ("StateGraph(상태)", "그래프 만들기 시작하기"), ("add_node", "이름과 함수 짝짓기"),
                                ("add_edge", "항상 가는 경로 (START, END)"), ("add_conditional_edges", "함수가 반환한 이름으로 가기"), ("compile()", "실행할 수 있게 묶기")]),
             ("실행하고 저장하기", SET, [("invoke", "마지막 상태 받기"), ('"updates"', "노드가 바꾼 값 받기"), ('"values"', "매번 상태 전체 받기"),
                               ("draw_mermaid()", "그래프 모양 확인하기"), ("MessagesState", "메시지를 목록 끝에 추가하기"), ("thread_id", "이어 갈 대화 정하기")]),
             "왼쪽은 그래프를 만드는 코드, 오른쪽은 실행하고 저장하는 코드예요. 노드는 바꿀 값을 반환하고, 조건부 엣지의 함수는 다음 노드의 이름을 반환해요. 처음에는 이 둘이 헷갈리기 쉬워요. 실습 코드에서 classify와 route가 무엇을 반환하는지 비교해 보세요.", kw=(330, 270))

PARTS = [("Lightbulb", Q, "순서가 정해진 일", "agent_loop", "big"), ("Database", ST, "상태와 노드", "typed", "final"), ("Link", ST, "엣지와 분기", "edges", "mermaid"),
         ("Activity", SET, "한 걸음씩 보기", "updates", "values"), ("Chat", MSG, "대화 기억", "msgstate", "log"), ("Warning", ERR, "비교와 오류", "compare", "e_two"),
         ("Star", A, "실제 상황", "desk_code", "desk_run")]
WANT = ["cover", "toc", "agent_loop", "want", "big", "typed", "node", "thank_apo", "final", "edges", "route", "run3", "mermaid", "updates", "values",
        "msgstate", "saver", "tables", "log", "compare", "e_typo", "e_name", "e_two", "desk_code", "desk_run", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 모델이 순서를 정하는 에이전트와 순서가 정해진 리뷰 답글을 비교해요. 2파트와 3파트에서 상태, 노드, 엣지로 그래프를 만들고 리뷰 세 개를 실행해요. 4파트에서는 노드마다 바뀐 값을 확인하고, 5파트에서는 고객마다 대화를 저장해요. 6파트에서는 에이전트와 그래프를 고르는 기준과 자주 나는 오류를 봐요. 7파트에서는 고객 문의를 담당별로 나눠요.")
