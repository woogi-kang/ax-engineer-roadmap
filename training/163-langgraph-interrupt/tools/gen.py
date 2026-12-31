"""Generates every slide of "LangGraph 2: 멈추고 이어 가기" (LangChain과 LangGraph 6강) and slides/deck.json.

Story: the 5강 reply graph posted a model-written reply whose tone slipped. Part 1 puts an owner's check between writing and
posting, and shows the big picture: the first run stops and saves, a later run takes the saved state and goes on. Part 2
builds the three-node graph, stops it with interrupt(), reads __interrupt__ and get_state().next. Part 3 resumes with
Command(resume=…): approve, edit, reject, and posted.json. Part 4 shows that a memory checkpointer is empty in a new
program, then PostgresSaver: one program stops, another resumes, and the four tables in vdb. Part 5 is the trap: the
stopped node runs again from its first line, so the notice text goes twice, and the fix is to split the node. Part 6
compares with 4강 HumanInTheLoopMiddleware and shows two errors. Part 7 is a refund inbox across two programs.

Every terminal line is real: tools/gen_responses.py (README answers, 163-01..06) and tools/gen_slides_extra.py
(163-07..13) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langgraph 1.3.5,
langgraph-checkpoint-postgres 3.3.0 and the vdb container (pgvector/pgvector:pg18, PostgreSQL 18.7). The opening slide
reuses 5강's real output (162-01).

Layout rules (Stageshow SKILL.md, references/craft, framing, annotations, teaching, read for this deck):
1. one focal object a slide: the code, the terminal or one timeline drawing; the rest is a satellite
2. terms sit on the thing as leader tags and tints, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (shared with 1~5강): the owner's input orange, model text teal, messages and prompts
   blue, side effects (a notice text) purple, graph state and nodes green, errors red, checkpointers and interrupt magenta
5. a comparison changes one thing (the same graph with one node or two, InMemorySaver in a new program and PostgresSaver)
Highlights come from tools/HIGHLIGHT.md: lspot, rows_band, MARK, STAGGER, DIM, WIPE, ring, box, pulse, zoom. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "LangGraph 2: 멈추고 이어 가기", subject="LangChain과 LangGraph", n=6)
O = lambda k: read_out(HERE, k).replace("\t", "    ")  # noqa: E731
O5 = lambda k: read_out(os.path.join(HERE, "..", "..", "162-langgraph-state", "tools"), k)  # noqa: E731
Q, A, MSG, FX, ST, ERR, SET = OR, TEAL, BL, PUR, GR, RED, MAG
RUNN = " 출력은 Ollama 0.40.25, langchain 1.7.0, langgraph 1.3.5와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 같은 모델이라도 답 글자는 컴퓨터에 따라 조금 달라요."
RUNDB = " 출력은 langgraph 1.3.5, langgraph-checkpoint-postgres 3.3.0, Ollama 0.40.25의 qwen3:4b-instruct-2507-q4_K_M과 vdb 컨테이너(PostgreSQL 18.7)로 실제로 받은 결과예요."
RUN0 = " 출력은 langgraph 1.3.5로 실제로 받은 결과예요. 이 장의 코드는 모델을 부르지 않아요."


def pill(x, y, text, color, order=None, fs=24):
    return dot(x, y, text, color, fade(order) if order else "", fs=fs)


def dash(order, x1, y1, x2, y2, color, width=4, head=16):
    return arrow(x1, y1, x2, y2, color, order, width, head, dash=True)


def trace_col(x, y, w, head, steps, order, group):
    """One run of a node drawn as the lines it executes: steps = [(line no, text, color, note)]."""
    out = [p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:30px;font-weight:700;color:{INK}", e(head), rise(order))]
    for k, (no, text, col, note_) in enumerate(steps):
        yy = y + 64 + k * 96
        out.append(f'<div{rise(order)}{DELAY(k * 160)} style="position:absolute;left:{x}px;top:{yy}px;width:{w}px;height:82px;box-sizing:border-box;border-radius:12px;'
                   f'background:#FFFFFF;border:3px solid {col};display:flex;flex-direction:row;align-items:center;gap:18px;padding:0 20px">'
                   + p(f"flex:none;font-family:{MONO};font-size:28px;font-weight:700;color:{GRAY}", f"{no}줄")
                   + p(f"flex:1;font-family:{MONO};font-size:28px;font-weight:700;color:{col};white-space:nowrap", e(text))
                   + p(f"flex:none;font-size:27px;font-weight:700;color:{col};white-space:nowrap", e(note_)) + '</div>')
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
LG, LA, LO = "#7EE787", "#5FD3D9", "#F2B66D"
art = []
for k, (name, x, col, order) in enumerate((("draft", 1120, LA, 1), ("review_by_owner", 1120, LO, 2), ("post", 1120, LG, 3))):
    y = 250 + k * 190
    art.append(f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:420px;height:96px;box-sizing:border-box;border-radius:14px;border:3px solid {col};background:#252C3A;'
               f'display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{col}", name) + '</div>')
    if k:
        art.append(arrow(1330, y - 88, 1330, y - 8, "#8B949E", order, 4, 14))
art.append(f'<div{rise(2)} style="position:absolute;left:1580px;top:466px;display:flex;flex-direction:row;gap:12px">'
           + "".join(f'<div style="width:16px;height:60px;border-radius:4px;background:{LO}"></div>' for _ in range(2)) + '</div>')
art.append(p(f"position:absolute;left:1640px;top:474px;font-size:30px;font-weight:700;color:#BFC6D4;white-space:nowrap", "사장님 차례", fade(2)))
d.cover(["사람이 고를 때까지", "멈추고 이어 가요"], ["interrupt()로 멈추고,", "Command(resume=…)로 이어 가요"], art,
        "5강의 리뷰 답글 그래프는 모델이 쓴 답글을 그대로 내보냈어요. 오늘은 게시하기 전에 그래프를 멈추고 사장님이 승인, 고치기, 거절 중 하나를 고르게 해요. 오른쪽 그림처럼 답글 쓰기와 게시 사이에 사장님 차례가 생겨요. 멈춘 상태는 PostgreSQL에 저장해서, 프로그램을 끝냈다가 나중에 다른 프로그램에서 이어 가요. 마지막에는 이어 갈 때 생기는 함정 하나를 직접 겪어 봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("tone", "1. 들어가기", "5강 그래프는 말투가 흔들린 답글도 바로 내보냈어요")
r5 = O5("162-01").split("\n")[4:8]
t = Term(96, 200, 1728, [("cmd", "uv run review_graph.py")] + out_rows("\n".join(r5), "ai"), fs=40, title="터미널 · 5강, 둘째 리뷰", sid="tone")
o.append(t.html())
o.append(t.box(1, t.find("하겠습니다"), "하겠습니다.", ERR))
fy = t.top + t.h + 90
o.append(nbox(96, fy, 330, 170, "classify", ST, order=2, fs=36))
o.append(arrow(434, fy + 85, 522, fy + 85, ST, 2))
o.append(nbox(530, fy, 330, 170, "apologize", A, "모델이 답글을 써요", order=2, fs=36))
o.append(arrow(868, fy + 85, 1376, fy + 85, ERR, 2))
o.append(nbox(1384, fy, 440, 170, "바로 게시", ERR, "사장님은 보지 못해요", order=2, fs=36, mono=False))
o.append(outline(3, 940, fy - 20, 360, 210, Q, 4, 14, dash=True))
o.append(p(f"position:absolute;left:940px;top:{fy + 10}px;width:360px;text-align:center;font-size:34px;font-weight:700;color:{Q}", "사장님 확인?", fade(3)))
d.save("tone", o, "5강에서 받은 실제 출력이에요. 20분을 기다렸다는 리뷰에 모델이 쓴 사과 답글은 둘째 문장이 하겠습니다로 끝나서 해요체 규칙을 벗어났어요. 5강 그래프는 답글을 쓰자마자 끝나니까, 실제 가게라면 이 답글이 사장님 이름으로 바로 올라가요. 모델이 쓴 글은 같은 설정에서도 가끔 흔들려요. 그래서 게시 바로 앞에 사람이 보는 자리를 두고 싶어요. 오늘은 그래프를 그 자리에서 멈추는 방법을 배워요. 출력은 5강과 같은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받았어요.", part=("p1", "들어가기"))

o = d.page("where", "1. 들어가기", "게시 직전에 사장님이 고르는 노드를 하나 넣어요")
o.append(nbox(96, 400, 380, 150, "draft", A, "모델이 답글 초안을 써요", order=1, fs=34))
o.append(arrow(484, 475, 592, 475, ST, 1))
o.append(nbox(600, 400, 480, 150, "review_by_owner", Q, "사장님이 고를 때까지 멈춰요", order=2, fs=34))
for k, (w_, col) in enumerate((("승인", ST), ("고치기", ST), ("거절", ERR))):
    o.append(p(f"position:absolute;left:{620 + k * 156}px;top:590px;width:136px;height:60px;box-sizing:border-box;border-radius:30px;border:3px solid {col};background:#FFFFFF;"
               f"font-size:26px;font-weight:700;line-height:54px;text-align:center;color:{col}", w_, rise(3) + DELAY(k * 90)))
o.append(arrow(1088, 440, 1436, 335, ST, 4, 5, 18))
o.append(nbox(1444, 260, 380, 140, "post", ST, "posted.json에 한 줄 더해요", order=4, fs=34))
o.append(label(1220, 345, "승인, 고치기", ST, 4, size=28, mono=False))
o.append(dash(4, 1088, 520, 1580, 700, ERR))
o.append(pill(1634, 720, "END", SLATE, 4, fs=30))
o.append(label(1290, 660, "거절", ERR, 4, size=28, mono=False))
o.append(caption(850, "모델을 부르는 노드와 멈추는 노드를 나눠 둔 까닭은 5파트에서 봐요.", 5))
d.save("where", o, "새 그래프는 노드 셋이에요. draft가 모델로 답글 초안을 쓰고, review_by_owner에서 그래프가 멈춰요. 사장님은 초안을 보고 승인, 고치기, 거절 중 하나를 골라요. 승인하거나 고치면 post 노드가 답글을 게시하고, 거절하면 그대로 끝나요. 게시는 진짜 사이트 대신 posted.json 파일에 한 줄 더하는 것으로 대신해요. 쓰는 노드와 멈추는 노드를 굳이 나눈 데는 까닭이 있어요. 5파트에서 직접 겪어 봐요.")

o = d.page("big", "1. 들어가기", "멈출 때 상태를 저장하고, 이어 갈 때 꺼내요")
o.append(p(f"position:absolute;left:96px;top:226px;width:420px;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.4;color:{INK}", "invoke(리뷰)<br><span style=\"font-family:" + SANS + ";font-size:22px;color:#4A5262\">첫 실행</span>", rise(1)))
o.append(nbox(540, 210, 300, 100, "draft", A, order=1, fs=30))
o.append(arrow(848, 260, 936, 260, ST, 1))
o.append(nbox(944, 210, 420, 100, "review_by_owner", Q, order=1, fs=30))
o.append(p(f"position:absolute;left:1390px;top:236px;font-size:30px;font-weight:700;color:{Q};white-space:nowrap", "멈춤", fade(1)))
o.append(f'<div{rise(2)} style="position:absolute;left:540px;top:420px;width:1284px;height:150px;box-sizing:border-box;border-radius:16px;border:4px solid {SET};background:#FFFFFF;'
         f'display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 36px">'
         + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{SET};white-space:nowrap", "체크포인터")
         + p(f"font-family:{MONO};font-size:26px;line-height:1.5;color:{INK}", "review · reply(초안)<br>다음 노드: review_by_owner") + '</div>')
o.append(arrow(1154, 318, 1154, 412, SET, 2))
o.append(p(f"position:absolute;left:96px;top:472px;width:420px;font-size:26px;font-weight:700;color:{GRAY}", "몇 시간 뒤", fade(3)))
o.append(p(f"position:absolute;left:96px;top:686px;width:420px;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.4;color:{INK}", "invoke(Command(<br>resume=승인))<br><span style=\"font-family:" + SANS + ";font-size:22px;color:#4A5262\">같은 thread_id</span>", rise(3)))
o.append(arrow(1154, 578, 1154, 664, SET, 3))
o.append(nbox(944, 670, 420, 100, "review_by_owner", Q, order=3, fs=30))
o.append(arrow(1372, 720, 1460, 720, ST, 4))
o.append(nbox(1468, 670, 240, 100, "post", ST, order=4, fs=30))
o.append(caption(850, "draft는 다시 돌지 않아요. 멈춘 노드부터 이어 가요.", 5))
d.save("big", o, "오늘의 큰 그림이에요. 첫 실행에서 draft가 초안을 쓰고 review_by_owner에서 멈춰요. 멈출 때 체크포인터가 그때까지의 상태와 다음에 실행할 노드를 저장해요. 그러고 나서 프로그램은 끝나도 돼요. 몇 시간 뒤 사장님이 승인하면 같은 thread_id로 Command(resume=…)를 보내요. 그러면 체크포인터가 저장해 둔 상태를 꺼내 review_by_owner부터 다시 실행하고, 승인이니 post로 가요. 이미 끝난 draft는 다시 돌지 않아서 모델을 또 부르지 않아요.")

# =====================================================================================================================
# part 2: 멈추기
# =====================================================================================================================
BUILD = '''def build(checkpointer):
    builder = StateGraph(ReplyState)
    builder.add_node("draft", draft)
    builder.add_node("review_by_owner", review_by_owner)
    builder.add_node("post", post)
    builder.add_edge(START, "draft")
    builder.add_edge("draft", "review_by_owner")
    builder.add_conditional_edges("review_by_owner", after_review, ["post", END])
    builder.add_edge("post", END)
    return builder.compile(checkpointer=checkpointer)'''
o = d.page("build", "2. 멈추기", "그래프는 쓰기, 확인, 게시 세 노드예요")
c = Code(96, 200, 1728, BUILD, title="reply_graph.py", fs=28, sid="build")
o.append(c.html())
o.append(c.lsp(1, 2, 3))
o.append(c.lsp(2, 7))
o.append(c.lsp(3, 9))
o.append(c.tag(3, 9, "메모리든 DB든 밖에서 받아요", SET))
o.append(lspot_off(4))
dy = c.top + c.h + 60
o.append(nbox(96, dy, 340, 100, "draft", A, order=1, fs=32))
o.append(arrow(444, dy + 50, 552, dy + 50, ST, 1))
o.append(nbox(560, dy, 440, 100, "review_by_owner", Q, order=1, fs=32))
o.append(arrow(1008, dy + 50, 1226, dy + 50, ST, 2))
o.append(label(1112, dy + 18, "approved", ST, 2, size=26))
o.append(nbox(1234, dy, 300, 100, "post", ST, order=1, fs=32))
o.append(arrow(1542, dy + 50, 1706, dy + 50, ST, 2))
o.append(pill(1766, dy + 50, "END", SLATE, 2, fs=28))
o.append(p(f"position:absolute;left:96px;top:{dy + 140}px;width:1728px;font-size:30px;color:{GRAY}", "전체 코드는 이 강의 폴더의 src/reply_graph.py예요. 화면은 볼 부분만 옮겼어요."))
d.save("build", o, "5강처럼 노드를 넣고 엣지로 이어요. draft, review_by_owner, post 순서이고, review_by_owner 뒤에는 조건부 엣지가 있어요. after_review가 승인이면 post로, 아니면 END로 보내요. 갈 곳 목록에 END를 그대로 넣을 수 있어요. 오늘 새로운 건 체크포인터를 함수 인자로 받는 것뿐이에요. 같은 그래프를 2절에서는 메모리 체크포인터로, 4파트에서는 DB 체크포인터로 만들려고 함수로 감쌌어요.", part=("p2", "멈추기"))

REVIEW = '''def review_by_owner(state: ReplyState) -> dict:
    # 여기서 그래프가 멈춰요. 넘긴 딕셔너리가 사장님 화면에 보일 내용이에요.
    decision = interrupt({"review": state["review"], "draft": state["reply"]})
    # 이어 갈 때 Command(resume=…)로 넘긴 값이 decision이 돼요.
    if decision["action"] == "edit":
        return {"reply": decision["reply"], "approved": True}
    return {"approved": decision["action"] == "approve"}'''
o = d.page("interrupt", "2. 멈추기", "interrupt()를 부른 줄에서 그래프가 멈춰요")
c = Code(96, 200, 1728, REVIEW, title="reply_graph.py", fs=34, lh=1.9, sid="interrupt")
o.append(c.html())
o.append(c.lsp(1, 2))
o.append(c.mark(1, 2, "interrupt", SET))
o.append(c.mark(2, 2, '{"review": state["review"], "draft": state["reply"]}', ST))
o.append(c.lsp(3, 4, 3))
o.append(c.mark(3, 2, "decision", Q))
o.append(lspot_off(4))
o.append(caption(c.top + c.h + 50, "처음에는 interrupt() 줄에서 멈추고, 이어 갈 때는 같은 줄이 사장님의 결정을 돌려줘요.", 4))
o.append(why("사장님을 기다리는 동안 프로그램을 켜 둘 필요 없이 멈춘 자리만 저장하고 끝내요", 4))
d.save("interrupt", o, "멈추는 노드예요. interrupt()에 딕셔너리를 넘기면 그래프가 바로 그 줄에서 멈춰요. 넘긴 딕셔너리에는 리뷰와 초안을 담았어요. 사장님 화면에 보여 줄 내용이에요. 멈출 때 체크포인터가 상태를 저장하고 invoke가 돌아와요. 나중에 이어 가면 같은 interrupt() 줄이 이번에는 멈추지 않고 사장님이 보낸 값을 돌려줘서 decision에 들어가요. 고치기면 사장님 글로 reply를 바꾸고, 아니면 승인인지만 기록해요. 4강의 HumanInTheLoopMiddleware도 안에서는 이 interrupt()를 써요.")

o = d.page("raw", "2. 멈추기", "멈춘 결과의 __interrupt__에 넘긴 값이 담겨 와요")
rows = [("py", "from langgraph.checkpoint.memory import InMemorySaver"), ("py", "from reply_graph import build"), ("py", "graph = build(InMemorySaver())"), ("py", 'config = {"configurable": {"thread_id": "review-1"}}'),
        ("py", 'result = graph.invoke({"review": "주문하고 20분을 기다렸어요."}, config)'), ("py", 'print(result["__interrupt__"])')] + out_rows(O("163-07"), "ai")
t = Term(96, 196, 1728, rows, fs=28, title="파이썬 · reply_graph.py가 있는 폴더에서 uv run python", sid="raw")
o.append(t.html())
i_out = t.find("[Interrupt(")
o.append(t.mark(1, i_out, "Interrupt(value=", SET))
o.append(t.mark(2, i_out, "'review': '주문하고 20분을 기다렸어요.'", Q))
o.append(t.mark(2, t.find("'draft'"), "'draft'", A))
my = t.top + t.h + 36
card = (f'<div{rise(3)} style="position:absolute;left:96px;top:{my}px;width:1100px;box-sizing:border-box;padding:26px 34px;border-radius:16px;background:#FFFFFF;border:3px solid {LINE}">'
        + p(f"font-size:26px;font-weight:700;color:{GRAY}", "사장님 화면 (그림)")
        + p(f"margin-top:10px;font-size:33px;color:{Q};font-weight:700", "리뷰: 주문하고 20분을 기다렸어요.")
        + p(f"margin-top:8px;font-size:33px;line-height:1.5;color:{INK}", "초안: 20분을 기다리게 해서 죄송해요. 다음엔 빠르게 준비해 드릴게요.")
        + '<div style="margin-top:24px;display:flex;flex-direction:row;gap:16px">'
        + "".join(p(f"padding:8px 26px;border-radius:32px;border:3px solid {c_};font-size:30px;font-weight:700;color:{c_}", w_) for w_, c_ in (("승인", ST), ("고치기", ST), ("거절", ERR)))
        + '</div></div>')
o.append(card)
o.append(tag(1230, my + 150, "value를 꺼내 화면에 그려요", ST, 3, size=34))
d.save("raw", o, "멈춘 뒤 invoke가 돌려준 결과에는 __interrupt__라는 키가 생겨요. 안에는 Interrupt 객체가 목록으로 들어 있고, value가 interrupt()에 넘긴 딕셔너리 그대로예요. 리뷰와 모델이 쓴 초안이 보여요. id는 멈춘 자리를 구별하는 값인데 오늘은 쓰지 않아요. 실제 서비스에서는 이 value를 꺼내 아래 그림 같은 승인 화면을 그려요. 이 화면은 FastAPI 과목 뒤 미니 프로젝트에서 붙이고, 오늘은 코드로 결정을 넘겨요. README에서는 result[\"__interrupt__\"][0].value[\"draft\"]로 초안만 꺼내 찍었어요." + RUNN)

o = d.page("next", "2. 멈추기", "get_state()로 저장된 상태와 다음 노드를 봐요")
rows = [("py", "saved = graph.get_state(config)"), ("py", 'print("values:", saved.values)'), ("py", 'print("next:", saved.next)')] + out_rows(O("163-08"), "ai")
t = Term(96, 200, 1728, rows, fs=33, title="파이썬 · 앞 장과 같은 대화", sid="next")
o.append(t.html())
o.append(t.mark(1, t.find("values:", 1), "'reply'", A))
o.append(t.mark(2, t.find("next: ("), "('review_by_owner',)", SET))
ny = t.top + t.h + 50
rows_ = [["draft", "끝났어요", "reply가 저장됐어요"], ["review_by_owner", "멈춘 채 기다려요", "next에 남아요"], ["post", "아직이에요", "승인해야 가요"]]
o.append(table(96, ny, 1728, [("노드", 520), ("지금", 520), ("저장된 것", 688)], rows_, fs=30, rowh=78, mono_cols=(0,),
               colors={(1, 0): Q, (1, 1): Q}, attrs=STAGGER(3, 90)))
d.save("next", o, "멈춘 대화의 저장된 모습은 get_state(config)로 봐요. values는 지금까지의 상태예요. review와 draft가 쓴 reply가 있어요. next는 다음에 실행할 노드 이름의 튜플이에요. review_by_owner가 끝나지 않고 멈췄으니 그 노드가 남아 있어요. 그래프가 끝까지 가면 next는 빈 튜플이 돼요. 승인 화면에서 이 대화가 아직 기다리는 중인지 확인할 때 next를 봐요." + RUNN)

# =====================================================================================================================
# part 3: 이어 가기
# =====================================================================================================================
RES = '''result = graph.invoke({"review": review}, config)
print("멈춤:", result["__interrupt__"][0].value["draft"])
print("다음 노드:", graph.get_state(config).next)

result = graph.invoke(Command(resume=decision), config)'''
o = d.page("resume", "3. 이어 가기", "Command(resume=값)으로 넘긴 값이 interrupt()의 결과가 돼요")
c = Code(96, 200, 1728, RES, title="run_memory.py", fs=34, sid="resume")
o.append(c.html())
o.append(c.lsp(1, 4))
o.append(c.mark(1, 4, "Command(resume=decision)", SET))
o.append(c.mark(2, 4, "config", SET))
o.append(c.mark(2, 0, "config", SET))
rows_ = [['{"action": "approve"}', '{"approved": True}', "post"],
         ['{"action": "edit", "reply": 고친 글}', '{"reply": 고친 글, "approved": True}', "post"],
         ['{"action": "reject"}', '{"approved": False}', "END"]]
o.append(table(96, c.top + c.h + 40, 1728, [("resume에 넘긴 값", 680), ("review_by_owner가 돌려준 값", 740), ("다음", 308)], rows_, fs=28, rowh=84,
               mono_cols=(0, 1, 2), colors={(0, 0): Q, (1, 0): Q, (2, 0): Q, (2, 2): ERR}, attrs=STAGGER(3, 90)))
o.append(lspot_off(3))
d.save("resume", o, "이어 갈 때는 invoke에 Command(resume=…)를 넘겨요. 처음 실행과 같은 config, 곧 같은 thread_id를 넘기는 게 중요해요. 체크포인터가 그 thread_id의 상태를 꺼내 review_by_owner를 다시 실행하고, interrupt()가 resume 값을 돌려줘요. 아래 표는 결정마다 review_by_owner가 돌려주는 값과 다음 노드예요. 넘기는 값의 모양은 우리가 정해요. 4강 미들웨어는 decisions 목록 모양이 정해져 있었는데, 직접 쓸 때는 action 하나로 충분해요.", part=("p3", "이어 가기"))

o = d.page("run12", "3. 이어 가기", "승인하면 초안이, 고치면 사장님 글이 게시돼요")
r1 = O("163-01").split("\n")
t = Term(96, 200, 1728, [("cmd", "uv run run_memory.py")] + out_rows("\n".join(r1[:13]), "ai"), fs=26, title="터미널 · 리뷰 1, 2", sid="run12")
o.append(t.html())
o.append(t.mark(1, t.find("결정: approve"), "approve", Q))
o.append(t.rows_band(1, t.find("최종 답글", 0), t.find("최종 답글", 0) + 1, A, 0.22))
o.append(t.mark(2, t.find("멈춤: 고소한"), "고소한 라떼가 정말 기분 좋네요.", ERR))
o.append(t.mark(3, t.find("결정: edit"), "edit", Q))
o.append(t.rows_band(3, t.find("최종 답글", 1), t.find("최종 답글", 1), Q, 0.22))
o.append(caption(t.top + t.h + 40, "둘째 초안은 리뷰를 따라 라떼 칭찬부터 해서, 사장님이 고친 답글로 바꿨어요.", 4))
d.save("run12", o, "리뷰 세 개를 차례로 멈췄다 이어 갔어요. 첫 리뷰는 초안을 그대로 승인해서 최종 답글이 초안과 같아요. 둘째 리뷰의 초안은 손님 리뷰를 따라 하듯 고소한 라떼가 기분 좋다는 말로 시작했어요. 사과 답글로는 어색해서 사장님이 edit로 직접 쓴 문장을 보냈고, 최종 답글이 그 문장으로 바뀌었어요. 고친 문장의 2층 자리 이야기는 예제로 지어낸 문장이에요. 세 번 모두 다음 노드는 review_by_owner였어요." + RUNN)

o = d.page("run3", "3. 이어 가기", "거절한 답글은 posted.json에 남지 않아요")
t = Term(96, 200, 1728, out_rows("\n".join(r1[14:]), "ai"), fs=26, title="터미널 · 리뷰 3", sid="run3")
o.append(t.html())
o.append(t.mark(1, t.find("멈춤:"), "화장실이 지저분했어요. 죄송해요.", ERR))
o.append(t.mark(2, t.find("결정:"), "reject → 게시 안 함", Q))
pj = Code(96, t.top + t.h + 36, 1728, O("163-02"), title="posted.json", lang="json", fs=22, sid="run3")
o.append(f'<div{rise(3)}>' + pj.html() + '</div>')
o.append(pj.band(3, 2, 3, ST))
o.append(pj.band(3, 6, 7, ST))
d.save("run3", o, "셋째 리뷰의 초안은 리뷰 문장을 거의 그대로 되풀이해서 사장님이 거절했어요. 거절이면 after_review가 END로 보내서 post가 실행되지 않아요. 최종 답글 줄은 상태에 남은 초안을 찍은 것일 뿐 게시된 건 아니에요. 아래 posted.json을 보면 승인한 첫 답글과 고친 둘째 답글 두 개만 있어요. 첫 답글의 \\n은 초안 안의 줄바꿈이 JSON 글자로 저장된 모양이에요." + RUNN)

# =====================================================================================================================
# part 4: DB에 저장
# =====================================================================================================================
FORGET = '''graph = build(InMemorySaver())
saved = graph.get_state({"configurable": {"thread_id": "review-1"}})
print("values:", saved.values)
print("next:", saved.next)'''
o = d.page("forget", "4. DB에 저장", "새 프로그램에서는 메모리 체크포인터가 비어 있어요")
c = Code(96, 200, 1728, FORGET, title="forget.py", fs=34, lh=1.7, sid="forget")
o.append(c.html())
o.append(c.mark(1, 0, "InMemorySaver()", SET))
o.append(c.mark(1, 1, '"review-1"', SET))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run forget.py")] + out_rows(O("163-09")), fs=36, title="터미널 · 새 프로그램", sid="forget")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(3, 1, "{}", ERR))
o.append(t.box(3, 2, "()", ERR))
o.append(caption(t.top + t.h + 46, "2파트에서 멈춰 둔 review-1은 그 프로그램이 끝날 때 메모리와 함께 사라졌어요.", 4))
d.save("forget", o, "2파트에서 review-1 대화를 멈춰 두었어요. 그 프로그램이 끝난 뒤 새 프로그램을 띄워 같은 thread_id로 get_state를 불렀어요. values는 빈 딕셔너리, next는 빈 튜플이에요. InMemorySaver는 파이썬 프로그램의 메모리에 저장하니 프로그램이 끝나면 같이 사라져요. 사장님이 몇 시간 뒤에 승인하는 일에는 쓸 수 없어요. 그래서 상태를 PostgreSQL에 저장하는 체크포인터로 바꿔요." + RUN0, part=("p4", "DB에 저장"))

PGS = '''DB = "postgresql://postgres:cafe1234@localhost:5432/postgres"
config = {"configurable": {"thread_id": "review-42"}}

with PostgresSaver.from_conn_string(DB) as saver:
    saver.setup()  # 처음 한 번 저장용 표를 만들어요. 이미 있으면 그냥 지나가요.
    graph = build(saver)
    result = graph.invoke({"review": "주문하고 20분을 기다렸어요."}, config)'''
o = d.page("pg_start", "4. DB에 저장", "PostgresSaver로 바꾸고 멈출 때까지만 실행해요")
c = Code(96, 200, 1728, PGS, title="pg_start.py", fs=26, sid="pg_start")
o.append(c.html())
o.append(c.mark(1, 3, "PostgresSaver.from_conn_string(DB)", SET))
o.append(c.mark(2, 4, "saver.setup()", SET))
o.append(c.mark(3, 5, "build(saver)", ST))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run pg_start.py")] + out_rows(O("163-04"), "ai"), fs=26, title="터미널 · 첫째 프로그램", sid="pg_start")
o.append(f'<div{rise(4)}>' + t.html() + '</div>')
o.append(why("사장님이 몇 시간 뒤에 승인해도, 서버를 다시 켜도 멈춘 대화가 DB에 남아요", 4))
d.save("pg_start", o, "체크포인터만 PostgresSaver로 바꿔요. RAG 4강부터 쓴 vdb 컨테이너의 PostgreSQL에 저장해요. from_conn_string은 with 문으로 써서, 블록이 끝나면 DB 연결을 닫아요. setup()은 처음 한 번 저장용 표를 만들고, 이미 있으면 그냥 지나가요. 그래프는 2파트와 같은 build 함수에 saver만 넘겨서 만들어요. 실행하면 review_by_owner에서 멈추고 프로그램이 끝나요." + RUNDB)

PGR = '''with PostgresSaver.from_conn_string(DB) as saver:
    graph = build(saver)
    saved = graph.get_state(config)
    print("DB에서 꺼낸 상태:", saved.values["review"], "/", saved.next)

    result = graph.invoke(Command(resume={"action": "approve"}), config)'''
o = d.page("pg_resume", "4. DB에 저장", "새 프로그램이 같은 thread_id로 꺼내 이어 가요")
c = Code(96, 200, 1728, PGR, title="pg_resume.py", fs=26, sid="pg_resume")
o.append(c.html())
o.append(c.mark(1, 2, "graph.get_state(config)", SET))
o.append(c.mark(2, 5, 'Command(resume={"action": "approve"})', Q))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run pg_resume.py")] + out_rows(O("163-05"), "ai"), fs=26, title="터미널 · 둘째 프로그램", sid="pg_resume")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.mark(1, 1, "('review_by_owner',)", SET))
o.append(t.mark(2, 2, "()", SET))
o.append(t.tag(2, 2, "그래프가 끝났어요", ST))
o.append(caption(t.top + t.h + 44, "같은 프로그램 안이 아니어도 thread_id만 같으면 이어 가요.", 3))
d.save("pg_resume", o, "이번에는 완전히 새 프로그램이에요. 같은 DB 주소와 같은 thread_id review-42로 그래프를 만들고 get_state부터 불렀어요. 앞 프로그램이 저장한 리뷰와 다음 노드 review_by_owner가 DB에서 나왔어요. 승인을 보내니 post가 실행되고 next가 빈 튜플이 됐어요. 게시한 답글은 첫째 프로그램의 초안 그대로예요. draft는 다시 돌지 않았으니 모델을 또 부르지 않았어요." + RUNDB)

o = d.page("db_tables", "4. DB에 저장", "setup()이 만든 표 네 개에 상태가 쌓여요")
PSQL = "docker exec -it vdb psql -U postgres -c '\\dt checkpoint*' -c 'SELECT thread_id, count(*) FROM checkpoints GROUP BY thread_id;'"
rows = [("cmd", PSQL)] + out_rows(O("163-06"))
t = Term(96, 200, 1728, rows, fs=fit_fs(rows[1:], 1728, 24), title="터미널", sid="db_tables")
o.append(t.html())
o.append(t.rows_band(1, t.find("checkpoint_blobs"), t.find("| checkpoints "), SET, 0.28))
o.append(t.mark(2, t.find("review-42"), "5", SET))
o.append(caption(t.top + t.h + 40, "한 대화에 저장이 다섯 번이에요. 대화가 쌓이면 오래된 기록을 지우는 일도 필요해요.", 3))
d.save("db_tables", o, "DB를 열어 봤어요. setup()이 checkpoint로 시작하는 표 네 개를 만들었어요. checkpoints에는 상태가, checkpoint_writes와 checkpoint_blobs에는 노드가 쓴 값이 들어가요. migrations는 표의 버전을 적어 두는 표예요. review-42 한 대화에 상태가 다섯 번 저장됐어요. 멈추기 전과 이어 간 뒤를 합친 수예요. RAG 과목의 chunks 표와 같은 DB에 표만 더 생겼는데, 실제 서비스에서는 저장용 DB나 스키마를 따로 둬요." + " 출력은 vdb 컨테이너(PostgreSQL 18.7)에서 실제로 받은 결과예요. gen_responses.py가 시작할 때 review-42 기록을 지워서 늘 5가 나와요.")

# =====================================================================================================================
# part 5: 다시 실행 함정
# =====================================================================================================================
PIT = '''def notify_and_wait(state: State) -> dict:
    print("  사장님께 알림 문자를 보냈어요.")  # 멈추기 전에 한 일
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}'''
o = d.page("pit_code", "5. 다시 실행 함정", "이어 가면 멈춘 노드를 첫 줄부터 다시 실행해요")
c = Code(96, 200, 1728, PIT, title="pitfall.py", fs=34, sid="pit_code")
o.append(c.html())
o.append(c.mark(1, 1, 'print("  사장님께 알림 문자를 보냈어요.")', FX))
o.append(c.mark(1, 2, "interrupt", SET))
ty = c.top + c.h + 50
o += trace_col(96, ty, 820, "처음 실행", [(2, "print(알림)", FX, "문자 1통"), (3, "interrupt()", SET, "멈춤")], 2, "first")
o += trace_col(1004, ty, 820, "이어 가기", [(2, "print(알림)", ERR, "문자 또 1통"), (3, "interrupt()", SET, "결정을 돌려줘요"), (4, "return", ST, "")], 3, "again")
d.save("pit_code", o, "이번 파트는 꼭 알아야 할 함정이에요. 사장님께 알림 문자를 보내고 기다리는 노드를 만들었어요. 문자 대신 print로 대신했고 모델은 쓰지 않아요. 처음 실행하면 알림을 보내고 interrupt() 줄에서 멈춰요. 이어 갈 때 LangGraph는 멈춘 줄부터가 아니라 멈춘 노드의 첫 줄부터 다시 실행해요. 그래서 알림 print가 한 번 더 돌고, interrupt() 줄에 와서야 결정을 돌려받아요. 아래 그림은 코드 줄 순서를 그린 그림이고, 다음 장에서 실제 출력으로 확인해요.", part=("p5", "다시 실행 함정"))

o = d.page("pit_run", "5. 다시 실행 함정", "한 노드에 두면 알림 문자가 두 번 가요")
t = Term(96, 200, 1728, [("cmd", "uv run pitfall.py")] + out_rows(O("163-03")), fs=32, title="터미널", sid="pit_run")
o.append(t.html())
first = t.find("알림과 멈춤을 한 노드에")
o.append(t.rows_band(1, first, first + 4, ERR, 0.16))
o.append(t.box(1, first + 4, "사장님께 알림 문자를 보냈어요.", ERR))
second = t.find("알림 노드를 따로")
o.append(t.rows_band(2, second, second + 3, ST, 0.16))
o.append(t.tag(2, second + 3, "알림 줄이 없어요", ST, size=30))
o.append(caption(t.top + t.h + 40, "끝난 노드는 다시 실행하지 않아요. 알림을 앞 노드로 떼어 내면 한 번만 가요.", 3))
d.save("pit_run", o, "pitfall.py는 같은 일을 두 그래프로 돌려요. 위는 알림과 멈춤을 한 노드에 둔 그래프예요. 처음 실행과 이어 가기에 알림이 한 번씩, 모두 두 번 갔어요. 아래는 알림 노드와 기다리는 노드를 나눈 그래프예요. 이어 갈 때 알림 줄이 없어요. 알림 노드는 이미 끝났으니 다시 실행하지 않고, 멈춘 wait 노드만 다시 실행했어요. 실제 문자였다면 사장님은 같은 문자를 두 번 받았을 거예요." + RUN0)

FIX = '''def notify(state: State) -> dict:
    print("  사장님께 알림 문자를 보냈어요.")
    return {}


def wait(state: State) -> dict:
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}'''
o = d.page("pit_fix", "5. 다시 실행 함정", "두 번 하면 안 되는 일은 interrupt() 앞 노드로 떼어 내요")
c = Code(96, 200, 1100, FIX, title="pitfall.py", fs=28, lh=1.9, sid="pit_fix")
o.append(c.html())
o.append(c.band(1, 0, 2, FX, 0.24))
o.append(c.band(2, 5, 7, SET, 0.24))
o.append(nbox(1300, 200, 524, 124, "notify", FX, "끝나면 다시 안 돌아요", order=1, fs=34))
o.append(arrow(1562, 332, 1562, 402, ST, 2))
o.append(nbox(1300, 410, 524, 124, "wait", SET, "이어 갈 때 이것만 다시", order=2, fs=34))
rows_ = [["문자, 메일 보내기", "앞 노드에서 끝내요"], ["결제, 주문 저장", "승인 뒤 노드 + 멱등 키"], ["모델로 초안 쓰기", "앞 노드 (draft)"]]
o.append(table(1300, 580, 524, [("두 번 하면 안 되는 일", 280), ("둘 곳", 244)], rows_, fs=24, rowh=84, attrs=STAGGER(3, 90)))
o.append(caption(c.top + c.h + 50, "노드를 나눠도 결제한 직후 저장하기 전에 꺼지면 그 노드를 다시 실행해요. 결제와 메일에는 멱등 키를 함께 보내요.", 4, w=1100))
d.save("pit_fix", o, "고치는 법은 노드를 나누는 거예요. notify는 알림만 보내고 빈 딕셔너리를 돌려줘요. wait는 interrupt()로 멈추기만 해요. 이어 갈 때는 멈춘 wait만 다시 실행하니 알림은 한 번이에요. 문자, 결제, 주문 저장처럼 두 번 하면 안 되는 일은 interrupt() 앞에 두지 말고, 앞 노드에서 끝내거나 승인 뒤 노드로 옮겨요. 1파트 답글 그래프에서 draft와 review_by_owner를 나눈 것도 같은 까닭이에요. 둘을 합치면 이어 갈 때 모델이 답글을 새로 써서, 사장님이 본 초안과 다른 답글이 게시될 수 있어요. 다만 노드를 나눈다고 결제가 반드시 한 번만 되는 것은 아니에요. 노드가 결제를 마치고 상태를 저장하기 전에 프로그램이 꺼지면, 이어 갈 때 그 노드를 다시 실행해요. 그래서 결제나 메일처럼 밖에 영향을 주는 일에는 FastAPI 10강에서 배운 멱등 키를 함께 보내요. README 실습 6의 crash_refund.py를 실행해 보면 환불이 키가 없을 때 2건, 있을 때 1건 기록돼요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("hitl", "6. 비교와 오류", "4강 미들웨어는 도구 앞에서, interrupt()는 내가 정한 줄에서 멈춰요")
rows_ = [["어디서 멈춰요?", "에이전트가 도구를 실행하기 직전", "내가 정한 노드의 정한 줄"],
         ["멈추며 넘기는 값", "action_requests (도구 이름과 인자)", "내가 정한 딕셔너리"],
         ["이어 갈 때 넘기는 값", '{"decisions": [{"type": …}]}', '내가 정한 값 ({"action": …})'],
         ["안에서는", "interrupt()를 써요", "직접 써요"]]
o.append(table(96, 210, 1728, [("", 400), ("4강 HumanInTheLoopMiddleware", 640), ("이번 강의 interrupt()", 688)], rows_, fs=28, rowh=116,
               colors={(0, 2): SET, (1, 2): SET, (2, 2): SET}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 116) + 44, "도구 승인만 필요하면 미들웨어 한 줄, 업무 단계마다 사람이 보면 그래프에 interrupt()를 써요.", 2))
d.save("hitl", o, "4강에서 쓴 HumanInTheLoopMiddleware와 비교해요. 미들웨어는 에이전트가 쓰기 도구를 실행하기 직전에만 멈추고, 결정의 모양도 decisions 목록으로 정해져 있어요. interrupt()는 그래프의 어느 노드, 어느 줄에서든 멈출 수 있고 주고받는 값도 우리가 정해요. 사실 미들웨어도 안에서는 interrupt()를 불러요. 그래서 둘 다 체크포인터와 thread_id가 있어야 이어 갈 수 있어요. 에이전트의 도구 승인이면 미들웨어로, 정해진 업무 흐름에 사람 차례가 있으면 그래프에 직접 써요.", part=("p6", "비교와 오류"))

o = d.page("e_thread", "6. 비교와 오류", "멈춘 적 없는 thread_id로 이어 가면 KeyError가 나요")
WRONG = 'graph.invoke(Command(resume={"action": "approve"}), {"configurable": {"thread_id": "review-99"}})'
c = Code(96, 200, 1728, WRONG, title="오타 난 thread_id", fs=28, lh=2.0, sid="e_thread")
o.append(c.html())
o.append(c.box(1, 0, '"review-99"', ERR, pad=-1))
t = Term(96, c.top + c.h + 40, 1728, out_rows(O("163-10")), fs=36, lh=1.9, title="터미널 · 마지막 두 줄", sid="e_thread", tid="eth_t")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(2, 0, "KeyError: 'review'", ERR))
o.append(t.mark(3, 1, "'draft'", ST))
o.append(caption(t.top + t.h + 50, "저장된 상태가 없어서 그래프가 빈 상태로 START부터 돌고, draft가 리뷰를 못 찾았어요.", 4))
d.save("e_thread", o, "이어 갈 때 thread_id를 잘못 적으면 어떻게 될까요. review-99로는 멈춘 적이 없어서 저장된 상태가 없어요. 그러면 그래프는 이어 가지 않고 빈 상태로 START부터 다시 시작해요. 첫 노드 draft가 state['review']를 읽다가 KeyError: 'review'가 나요. 메모에도 draft 작업 중이라고 나와요. 이어 가기인데 draft에서 오류가 나면 thread_id부터 의심해요. 이어 가기 전에 get_state(config).next로 기다리는 대화인지 먼저 확인하면 막을 수 있어요." + RUN0)

o = d.page("e_db", "6. 비교와 오류", "DB에 닿지 않으면 OperationalError가 나요")
rows = [("cmd", "uv run pg_start.py")] + out_rows(O("163-11"))
t = Term(96, 200, 1728, rows, fs=34, lh=1.9, title="터미널 · 마지막 두 줄", sid="e_db")
o.append(t.html())
o.append(t.box(1, t.find("Connection refused"), "Connection refused", ERR))
o.append(t.mark(2, t.find("Is the server running"), "Is the server running", ERR))
fx = Code(96, t.top + t.h + 50, 1728, "docker start vdb\ndocker ps", title="고치기", lang="sh", fs=36, lh=1.9, sid="e_db")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
d.save("e_db", o, "vdb 컨테이너가 꺼져 있으면 PostgresSaver가 연결하지 못하고 psycopg.OperationalError가 나요. Connection refused는 그 주소에서 아무도 연결을 받지 않는다는 뜻이에요. 메시지도 서버가 켜져 있는지 물어요. docker start vdb로 컨테이너를 켜고 docker ps로 Up인지 확인해요. 이 출력은 다른 수강생이 쓰는 vdb를 끄지 않으려고, 아무 서버도 없는 5433번 포트로 연결해서 받았어요. 그래서 포트 번호만 5432가 아니라 5433으로 찍혔어요." + RUN0)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
REF = '''def ask_owner(state: RefundState) -> dict:
    decision = interrupt({"order": state["order"], "amount": state["amount"]})
    return {"approved": decision["action"] == "approve"}


def refund(state: RefundState) -> dict:
    print(f"  환불 처리: {state['order']} {state['amount']:,}원")
    return {}


def show_waiting(graph) -> None:
    for thread_id in REQUESTS:
        saved = graph.get_state({"configurable": {"thread_id": thread_id}})
        if saved.next:
            print(f"대기 {thread_id}: {saved.values['order']} {saved.values['amount']:,}원 {saved.next}")'''
o = d.page("refund_code", "7. 실제 상황", "환불 요청마다 thread_id를 따로 주고 사장님 승인을 기다려요")
c = Code(96, 200, 1728, REF, title="refund_start.py · refund_inbox.py", fs=24, sid="refund_code")
o.append(c.html())
o.append(c.lsp(1, 0, 3))
o.append(c.lsp(2, 5, 3))
o.append(c.lsp(3, 10, 5))
o.append(c.mark(3, 13, "if saved.next:", SET))
o.append(lspot_off(4))
o.append(caption(c.top + c.h + 46, "next가 비어 있지 않은 대화가 아직 사장님을 기다리는 환불이에요.", 4))
d.save("refund_code", o, "배운 것을 모아 환불 승인함을 만들어요. 환불 요청 하나가 대화 하나라서 refund-1, refund-2, refund-3처럼 thread_id를 따로 줘요. ask_owner가 주문과 금액을 넘기며 멈추고, 승인이면 refund 노드가 환불을 처리해요. 실제 환불 대신 print로 대신했어요. 환불처럼 돈이 오가는 일은 5파트에서 배운 대로 interrupt() 앞이 아니라 승인 뒤 노드에 뒀어요. 실제 결제 서버에 보낼 때는 refund-2 같은 thread_id를 멱등 키로 함께 보내서, 이 노드가 다시 실행돼도 환불이 한 번만 되게 해요. show_waiting은 요청마다 get_state를 불러 next가 남은 것만 대기 중으로 찍어요. 위 두 함수는 refund_start.py에, show_waiting은 refund_inbox.py에 있어요. 모델은 쓰지 않아요.", part=("p7", "실제 상황"))

o = d.page("refund_run", "7. 실제 상황", "다른 프로그램이 대기 중인 환불을 찾아 하나만 승인해요")
t1 = Term(96, 200, 1728, [("cmd", "uv run refund_start.py")] + out_rows(O("163-12")), fs=24, title="터미널 · 첫째 프로그램, 요청 받기", sid="refund_run")
t2 = Term(96, t1.top + t1.h + 28, 1728, [("cmd", "uv run refund_inbox.py")] + out_rows(O("163-13")), fs=24, title="터미널 · 둘째 프로그램, 나중에 승인함 열기", sid="refund_run")
o += [t1.html(), f'<div{rise(1)}>' + t2.html() + '</div>']
o.append(t2.rows_band(2, t2.find("refund-2 승인"), t2.find("환불 처리"), ST, 0.26))
o.append(t2.rows_band(3, t2.find("남은 환불"), len(t2.rows) - 1, SET, 0.2))
d.save("refund_run", o, "첫째 프로그램이 환불 요청 세 건을 받고 모두 사장님 확인에서 멈춘 뒤 끝났어요. 상태는 vdb에 저장돼 있어요. 둘째 프로그램은 나중에 따로 띄운 승인함이에요. 대기 중인 환불 세 건을 DB에서 꺼내 보여 주고, 사장님이 refund-2만 승인했어요. 그러자 refund 노드가 라떼 2잔 9,000원을 처리했고, 남은 대기 목록에는 두 건만 남았어요. 며칠 뒤에 열어도 DB에 남아 있는 한 똑같이 이어 가요. 이 장의 기록은 다른 출력의 숫자가 바뀌지 않게 받은 뒤 지웠어요." + " 출력은 langgraph 1.3.5, langgraph-checkpoint-postgres 3.3.0과 vdb 컨테이너(PostgreSQL 18.7)로 실제로 받은 결과예요. 이 예제는 모델을 부르지 않아요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["이어 갔더니 KeyError: 'review'", "멈춘 적 없는 thread_id라 START부터 돌았어요", "멈출 때의 thread_id 그대로, get_state().next 먼저 확인"],
           ["psycopg.OperationalError: … Connection refused", "vdb 컨테이너가 꺼져 있어요", "docker start vdb"],
           ["이어 갈 때 문자, 결제가 두 번 돼요", "interrupt() 앞의 코드가 다시 돌거나, 저장 전에 꺼졌어요", "노드를 나누고 멱등 키를 함께 보내기"],
           ["새 프로그램에서 get_state가 비어 있어요", "InMemorySaver는 프로그램과 함께 사라져요", "PostgresSaver로 바꾸기"],
           ["기다리던 리뷰가 승인 대기에서 사라졌어요", "같은 thread_id로 다른 리뷰를 넣었어요", "리뷰마다 다른 thread_id"]],
          "오늘 만난 오류와 증상을 모았어요. 위 두 줄은 실제 오류 메시지라 그대로 찾으면 돼요. 셋째 줄은 오류 없이 일이 두 번 되는 증상이라 더 조심해요. 마지막 줄도 오류가 나지 않아요. 기다리는 리뷰가 있는 thread_id로 다른 리뷰를 넣으면 앞 리뷰의 자리를 덮어서, 사장님은 앞 리뷰를 승인할 수 없어요. thread_id를 리뷰마다 따로 주면 생기지 않아요.",
          cols=(("메시지·증상", 620), ("원인", 550), ("해결", 558)), fs=25, rowh=112)
d.recap([("노드 안에서 멈추기", "interrupt", 'interrupt({"review": …, "draft": …})', SET),
         ("멈춘 값 보기", "__interrupt__", 'result["__interrupt__"][0].value', ST),
         ("기다리는지 확인", "get_state", "graph.get_state(config).next", ST),
         ("이어 가기", "Command(resume)", 'graph.invoke(Command(resume=값), config)', Q),
         ("DB에 저장", "PostgresSaver", "PostgresSaver.from_conn_string(DB)", SET),
         ("두 번 하면 안 되는 일", "노드 나누기, 멱등 키", "notify → wait, 결제에는 thread_id", FX)],
        "7강에서는 그래프 안에서 모델을 몇 번 부르고 어디서 시간이 걸리는지 실행 기록으로 보고, 데이터셋으로 채점해요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 사람 차례가 필요한 줄에서 interrupt()로 멈추고, __interrupt__의 value로 화면을 그려요. get_state의 next로 기다리는 대화인지 확인하고, Command(resume=…)로 같은 thread_id에 결정을 보내요. 며칠 뒤에도 이어 가려면 PostgresSaver로 저장해요. 두 번 하면 안 되는 일은 멈추는 노드와 나눠 두고, 결제나 메일에는 thread_id처럼 바뀌지 않는 값을 멱등 키로 함께 보내요.")
d.cheatsheet("멈추고 이어 가기",
             ("코드", SET, [("interrupt(값)", "이 줄에서 멈추고 값 넘기기"), ("__interrupt__", "멈춘 결과에 담긴 값"), ("get_state(config)", ".values 상태, .next 다음 노드"),
                          ("Command(resume=값)", "멈춘 노드부터 이어 가기"), ("PostgresSaver", "from_conn_string, setup()"), ("thread_id", "멈출 때와 이어 갈 때 같게")]),
             ("기억할 것", ST, [("다시 실행", "멈춘 노드는 첫 줄부터 다시 돌아요"), ("끝난 노드", "저장됐으면 다시 돌지 않아요"), ("InMemorySaver", "프로그램이 끝나면 사라져요"),
                            ("next == ()", "그래프가 끝났어요"), ("표 네 개", "checkpoints, writes, blobs, migrations"), ("4강 미들웨어", "안에서 interrupt()를 써요")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 이어 갈 때 기억할 규칙이에요. 특히 멈춘 노드는 첫 줄부터 다시 돈다는 것을 기억해 두세요.", kw=(330, 260))

PARTS = [("Lightbulb", Q, "들어가기", "tone", "big"), ("Lock", SET, "멈추기", "build", "next"), ("Activity", Q, "이어 가기", "resume", "run3"),
         ("Database", SET, "DB에 저장", "forget", "db_tables"), ("Warning", FX, "다시 실행 함정", "pit_code", "pit_fix"), ("Search", ERR, "비교와 오류", "hitl", "e_db"),
         ("Star", A, "실제 상황", "refund_code", "refund_run")]
WANT = ["cover", "toc", "tone", "where", "big", "build", "interrupt", "raw", "next", "resume", "run12", "run3", "forget", "pg_start", "pg_resume", "db_tables",
        "pit_code", "pit_run", "pit_fix", "hitl", "e_thread", "e_db", "refund_code", "refund_run", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 5강 답글의 말투 문제에서 시작해 사람이 끼어들 자리와 큰 그림을 봐요. 2파트는 interrupt()로 멈추고, 3파트는 Command로 승인, 고치기, 거절을 해요. 4파트는 상태를 PostgreSQL에 저장해 다른 프로그램에서 이어 가요. 5파트는 이어 갈 때 노드가 다시 도는 함정, 6파트는 4강과 비교하고 오류를 봐요. 7파트는 환불 승인함을 만들어요.")
