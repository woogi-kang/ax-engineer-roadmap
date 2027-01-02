"""Generates every slide of "LangGraph 2: 멈추고 이어 가기" (LangChain과 LangGraph 6강) and slides/deck.json.

Story: the 5강 reply graph finishes as soon as the model has written a reply, even one that promises something the shop never
decided. Part 1 puts an admin's check between writing and posting, and shows the big picture: the first run stops and
saves, a later run takes the saved state and goes on. Part 2 builds the three-node graph, stops it with interrupt(),
reads __interrupt__ and get_state().next. Part 3 resumes with Command(resume=…): approve, edit, reject, and posted.json.
Part 4 shows that a memory checkpointer is empty in a new program, then PostgresSaver: one program stops, another resumes,
and the four tables in vdb. Part 5: the stopped node runs again from its first line, so the notice text goes twice, and the
fix is to split the node. Part 6 compares with 4강 HumanInTheLoopMiddleware and shows two errors. Part 7 is a refund inbox
across two programs.

Every terminal line is real: tools/gen_responses.py (README answers, 163-01..06) and tools/gen_slides_extra.py
(163-07..13) ran on GitHub Actions (Linux, 4 CPUs, 2027-01-02) with Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M,
langchain 1.7.0, langgraph-checkpoint-postgres 3.3.0 and the vdb container (pgvector/pgvector:pg18). 163-11 (no DB) is from
2026-12-21. The opening slide reuses 5강's real output (162-01).

Layout rules (Stageshow SKILL.md, references/craft, framing, annotations, teaching, read for this deck):
1. one focal object a slide: the code, the terminal or one timeline drawing; the rest is a satellite
2. terms sit on the thing as leader tags and tints, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (shared with 1~5강): the admin's input orange, model text teal, messages and prompts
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
for k, (name, x, col, order) in enumerate((("draft", 1120, LA, 1), ("review_by_admin", 1120, LO, 2), ("post", 1120, LG, 3))):
    y = 250 + k * 190
    art.append(f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:420px;height:96px;box-sizing:border-box;border-radius:14px;border:3px solid {col};background:#252C3A;'
               f'display:flex;align-items:center;justify-content:center">' + p(f"font-family:{MONO};font-size:32px;font-weight:700;color:{col}", name) + '</div>')
    if k:
        art.append(arrow(1330, y - 88, 1330, y - 8, "#8B949E", order, 4, 14))
art.append(f'<div{rise(2)} style="position:absolute;left:1580px;top:466px;display:flex;flex-direction:row;gap:12px">'
           + "".join(f'<div style="width:16px;height:60px;border-radius:4px;background:{LO}"></div>' for _ in range(2)) + '</div>')
art.append(p(f"position:absolute;left:1640px;top:474px;font-size:30px;font-weight:700;color:#BFC6D4;white-space:nowrap", "관리자 확인", fade(2)))
d.cover(["사람이 고를 때까지", "멈추고 이어 가요"], ["interrupt()로 멈추고,", "Command(resume=…)로 이어서 실행해요"], art,
        "그래프를 중간에 멈추고, 사람이 결정하면 멈춘 노드부터 이어서 실행해요. 5강의 리뷰 답글 그래프는 모델이 답글을 쓰면 바로 끝나서, 잘못 쓴 답글을 걸러 낼 수 없었어요. 오늘은 답글 쓰기와 게시 사이에 관리자가 확인하는 노드를 넣어요. 관리자는 승인, 고치기, 거절 가운데 하나를 골라요. 멈춘 상태는 PostgreSQL에 저장해서, 프로그램을 끝냈다가 나중에 다른 프로그램에서 이어서 실행해요. 멈췄던 노드는 처음부터 다시 실행돼서 알림이 두 번 가거나 환불이 두 번 될 수 있어요. 이 문제도 직접 겪어 보고 고쳐요.")

# =====================================================================================================================
# part 1: 게시 전에 확인하기
# =====================================================================================================================
o = d.page("tone", "1. 게시 전에 확인하기", "모델이 쇼핑몰에서 정하지 않은 약속을 답글에 썼어요")
r5 = O5("162-01").split("\n")[4:7]
t = Term(96, 200, 1728, [("cmd", "uv run review_graph.py")] + out_rows("\n".join(r5), "ai"), fs=40, title="터미널 · 5강, 두 번째 리뷰", sid="tone")
o.append(t.html())
o.append(t.box(1, t.find("24시간 내에"), "출고 후 24시간 내에 바로 문자로 안내드릴게요.", ERR))
fy = t.top + t.h + 90
o.append(nbox(96, fy, 330, 170, "classify", ST, order=2, fs=36))
o.append(arrow(434, fy + 85, 522, fy + 85, ST, 2))
o.append(nbox(530, fy, 330, 170, "apologize", A, "모델이 답글을 써요", order=2, fs=36))
o.append(arrow(868, fy + 85, 1376, fy + 85, ERR, 2))
o.append(nbox(1384, fy, 440, 170, "확인 없이 끝", ERR, "관리자는 보지 못해요", order=2, fs=36, mono=False))
o.append(outline(3, 940, fy - 20, 360, 210, Q, 4, 14, dash=True))
o.append(p(f"position:absolute;left:940px;top:{fy + 10}px;width:360px;text-align:center;font-size:34px;font-weight:700;color:{Q}", "관리자 확인?", fade(3)))
d.save("tone", o, "화면의 답글을 보세요. 일주일을 기다렸다는 리뷰에 모델은 출고 후 24시간 안에 문자로 안내하겠다고 썼어요. 5강의 프롬프트에 고칠 점 하나를 약속하라고 적었더니, 쇼핑몰에서 정한 적 없는 24시간을 지어낸 거예요. 5강 그래프는 답글을 쓰고 바로 끝나요. 여기에 게시 기능을 붙이면 이 답글이 관리자 이름으로 그대로 올라가요. 그래서 게시하기 전에 사람이 확인하는 단계를 넣어요. 이 덱의 출력은 모두 실제로 실행한 결과이고, Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받았어요. 같은 모델이라도 답은 컴퓨터에 따라 조금 달라져요.", part=("p1", "게시 전에 확인하기"))

o = d.page("where", "1. 게시 전에 확인하기", "답글 쓰기와 게시 사이에 넣는 확인 노드")
o.append(nbox(96, 400, 380, 150, "draft", A, "모델이 답글 초안을 써요", order=1, fs=34))
o.append(arrow(484, 475, 592, 475, ST, 1))
o.append(nbox(600, 400, 480, 150, "review_by_admin", Q, "관리자가 결정할 때까지 멈춰요", order=2, fs=34))
for k, (w_, col) in enumerate((("승인", ST), ("고치기", ST), ("거절", ERR))):
    o.append(p(f"position:absolute;left:{620 + k * 156}px;top:590px;width:136px;height:60px;box-sizing:border-box;border-radius:30px;border:3px solid {col};background:#FFFFFF;"
               f"font-size:26px;font-weight:700;line-height:54px;text-align:center;color:{col}", w_, rise(3) + DELAY(k * 90)))
o.append(arrow(1088, 440, 1436, 335, ST, 4, 5, 18))
o.append(nbox(1444, 260, 380, 140, "post", ST, "posted.json에 추가해요", order=4, fs=34))
o.append(label(1220, 345, "승인, 고치기", ST, 4, size=28, mono=False))
o.append(dash(4, 1088, 520, 1580, 700, ERR))
o.append(pill(1634, 720, "END", SLATE, 4, fs=30))
o.append(label(1290, 660, "거절", ERR, 4, size=28, mono=False))
o.append(caption(850, "답글을 쓰는 노드와 멈추는 노드를 나눈 이유는 5파트에서 확인해요.", 5))
d.save("where", o, "새 그래프에는 노드가 세 개 있어요. draft에서 모델이 답글 초안을 쓰고, review_by_admin에서 그래프가 멈춰요. 관리자는 초안을 보고 승인, 고치기, 거절 가운데 하나를 골라요. 승인하거나 고치면 post 노드가 답글을 게시하고, 거절하면 게시하지 않고 끝나요. 실습에서는 실제 사이트에 올리는 대신 posted.json 파일에 답글을 추가해요. 답글을 쓰는 노드와 멈추는 노드를 왜 나눴는지는 5파트에서 직접 실행하며 확인해요.")

o = d.page("big", "1. 게시 전에 확인하기", "멈출 때 저장한 상태로 나중에 이어서 실행해요")
o.append(p(f"position:absolute;left:96px;top:226px;width:420px;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.4;color:{INK}", "invoke(리뷰)<br><span style=\"font-family:" + SANS + ";font-size:22px;color:#4A5262\">첫 실행</span>", rise(1)))
o.append(nbox(540, 210, 300, 100, "draft", A, order=1, fs=30))
o.append(arrow(848, 260, 936, 260, ST, 1))
o.append(nbox(944, 210, 420, 100, "review_by_admin", Q, order=1, fs=30))
o.append(p(f"position:absolute;left:1390px;top:236px;font-size:30px;font-weight:700;color:{Q};white-space:nowrap", "멈춤", fade(1)))
o.append(f'<div{rise(2)} style="position:absolute;left:540px;top:420px;width:1284px;height:150px;box-sizing:border-box;border-radius:16px;border:4px solid {SET};background:#FFFFFF;'
         f'display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 36px">'
         + p(f"font-family:{MONO};font-size:30px;font-weight:700;color:{SET};white-space:nowrap", "체크포인터")
         + p(f"font-family:{MONO};font-size:26px;line-height:1.5;color:{INK}", "review · reply(초안)<br>다음 노드: review_by_admin") + '</div>')
o.append(arrow(1154, 318, 1154, 412, SET, 2))
o.append(p(f"position:absolute;left:96px;top:472px;width:420px;font-size:26px;font-weight:700;color:{GRAY}", "몇 시간 뒤", fade(3)))
o.append(p(f"position:absolute;left:96px;top:686px;width:420px;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.4;color:{INK}", "invoke(Command(<br>resume=승인))<br><span style=\"font-family:" + SANS + ";font-size:22px;color:#4A5262\">같은 thread_id</span>", rise(3)))
o.append(arrow(1154, 578, 1154, 664, SET, 3))
o.append(nbox(944, 670, 420, 100, "review_by_admin", Q, order=3, fs=30))
o.append(arrow(1372, 720, 1460, 720, ST, 4))
o.append(nbox(1468, 670, 240, 100, "post", ST, order=4, fs=30))
o.append(caption(850, "draft는 다시 실행하지 않고, 멈춘 노드부터 실행해요.", 5))
d.save("big", o, "첫 실행에서는 멈춘 상태를 저장하고, 나중에 그 상태를 읽어서 이어서 실행해요. draft에서 초안을 쓰고 review_by_admin에서 멈춰요. 이때 체크포인터가 리뷰와 초안, 다음에 실행할 노드 이름을 저장해요. 저장이 끝났으니 프로그램을 꺼도 돼요. 몇 시간 뒤 관리자가 승인하면 같은 thread_id로 Command(resume=…)를 보내요. 그러면 저장한 상태를 읽어 review_by_admin부터 다시 실행하고, 승인했으니 post로 넘어가요. draft는 이미 끝난 노드라 다시 실행하지 않고, 모델도 다시 호출하지 않아요.")

# =====================================================================================================================
# part 2: 노드에서 멈추기
# =====================================================================================================================
BUILD = '''def build(checkpointer):
    builder = StateGraph(ReplyState)
    builder.add_node("draft", draft)
    builder.add_node("review_by_admin", review_by_admin)
    builder.add_node("post", post)
    builder.add_edge(START, "draft")
    builder.add_edge("draft", "review_by_admin")
    builder.add_conditional_edges("review_by_admin", after_review, ["post", END])
    builder.add_edge("post", END)
    return builder.compile(checkpointer=checkpointer)'''
o = d.page("build", "2. 노드에서 멈추기", "쓰기, 확인, 게시를 맡은 노드 세 개")
c = Code(96, 200, 1728, BUILD, title="reply_graph.py", fs=28, sid="build")
o.append(c.html())
o.append(c.lsp(1, 2, 3))
o.append(c.lsp(2, 7))
o.append(c.lsp(3, 9))
o.append(c.tag(3, 9, "메모리와 DB 가운데 골라서 넘겨요", SET))
o.append(lspot_off(4))
dy = c.top + c.h + 60
o.append(nbox(96, dy, 340, 100, "draft", A, order=1, fs=32))
o.append(arrow(444, dy + 50, 552, dy + 50, ST, 1))
o.append(nbox(560, dy, 440, 100, "review_by_admin", Q, order=1, fs=32))
o.append(arrow(1008, dy + 50, 1226, dy + 50, ST, 2))
o.append(label(1112, dy + 18, "approved", ST, 2, size=26))
o.append(nbox(1234, dy, 300, 100, "post", ST, order=1, fs=32))
o.append(arrow(1542, dy + 50, 1706, dy + 50, ST, 2))
o.append(pill(1766, dy + 50, "END", SLATE, 2, fs=28))
o.append(p(f"position:absolute;left:96px;top:{dy + 140}px;width:1728px;font-size:30px;color:{GRAY}", "전체 코드는 src/reply_graph.py에 있어요."))
d.save("build", o, "5강처럼 노드를 추가하고 엣지로 연결해요. draft, review_by_admin, post 순서이고, review_by_admin 다음에는 조건부 엣지가 있어요. after_review 함수가 승인이면 post를, 아니면 END를 반환해요. 조건부 엣지에는 갈 수 있는 곳의 목록도 적는데, 여기에 END도 넣어요. 5강과 달리 체크포인터는 함수의 인자로 받아요. 2파트와 3파트에서는 메모리에 저장하는 것을, 4파트에서는 DB에 저장하는 것을 넘겨서 같은 그래프를 만들어요.", part=("p2", "노드에서 멈추기"))

REVIEW = '''def review_by_admin(state: ReplyState) -> dict:
    # 그래프가 여기서 멈춰요. 관리자 화면에는 이 딕셔너리의 내용을 보여 줘요.
    decision = interrupt({"review": state["review"], "draft": state["reply"]})
    # 이어서 실행할 때 Command(resume=…)에 넣은 값이 decision에 들어와요.
    if decision["action"] == "edit":
        return {"reply": decision["reply"], "approved": True}
    return {"approved": decision["action"] == "approve"}'''
o = d.page("interrupt", "2. 노드에서 멈추기", "interrupt()를 호출한 줄에서 그래프가 멈춰요")
c = Code(96, 200, 1728, REVIEW, title="reply_graph.py", fs=34, lh=1.9, sid="interrupt")
o.append(c.html())
o.append(c.lsp(1, 2))
o.append(c.mark(1, 2, "interrupt", SET))
o.append(c.mark(2, 2, '{"review": state["review"], "draft": state["reply"]}', ST))
o.append(c.lsp(3, 4, 3))
o.append(c.mark(3, 2, "decision", Q))
o.append(lspot_off(4))
o.append(caption(c.top + c.h + 50, "첫 실행에서는 이 줄에서 멈추고, 이어서 실행하면 같은 줄이 관리자의 결정을 반환해요.", 4))
o.append(why("관리자를 기다리는 동안 프로그램을 계속 켜 두지 않아도 돼요", 4))
d.save("interrupt", o, "interrupt()를 호출하면 그래프가 그 줄에서 멈춰요. 괄호 안에는 관리자 화면에 보여 줄 내용을 넣어요. 여기서는 리뷰와 초안을 딕셔너리로 넘겼어요. 그래프가 멈추면 체크포인터가 상태를 저장하고 invoke도 끝나요. 나중에 이어서 실행하면 같은 줄이 이번에는 멈추지 않고 관리자가 보낸 값을 반환해요. 그 값이 decision에 들어와요. 고치기를 골랐으면 관리자가 쓴 글로 reply를 바꾸고, 승인이나 거절이면 승인했는지만 기록해요. 4강의 HumanInTheLoopMiddleware도 안에서는 interrupt()를 써요.")

o = d.page("raw", "2. 노드에서 멈추기", "결과의 __interrupt__에서 넘긴 값을 꺼내요")
rows = [("py", "from langgraph.checkpoint.memory import InMemorySaver"), ("py", "from reply_graph import build"), ("py", "graph = build(InMemorySaver())"), ("py", 'config = {"configurable": {"thread_id": "review-1"}}'),
        ("py", 'result = graph.invoke({"review": "주문하고 일주일을 기다렸어요."}, config)'), ("py", 'print(result["__interrupt__"])')] + out_rows(O("163-07"), "ai")
t = Term(96, 196, 1728, rows, fs=28, title="파이썬 · reply_graph.py가 있는 폴더에서 uv run python", sid="raw")
o.append(t.html())
i_out = t.find("[Interrupt(")
o.append(t.mark(1, i_out, "Interrupt(value=", SET))
o.append(t.mark(2, i_out, "'review': '주문하고 일주일을 기다렸어요.'", Q))
o.append(t.mark(2, t.find("'draft'"), "'draft'", A))
my = t.top + t.h + 36
card = (f'<div{rise(3)} style="position:absolute;left:96px;top:{my}px;width:1100px;box-sizing:border-box;padding:26px 34px;border-radius:16px;background:#FFFFFF;border:3px solid {LINE}">'
        + p(f"font-size:26px;font-weight:700;color:{GRAY}", "관리자 화면의 예")
        + p(f"margin-top:10px;font-size:33px;color:{Q};font-weight:700", "리뷰: 주문하고 일주일을 기다렸어요.")
        + p(f"margin-top:8px;font-size:33px;line-height:1.5;color:{INK}", "초안: 일주일을 기다리게 해서 죄송해요. 빠르게 배송해드릴 수 있도록 노력하고 있어요.")
        + '<div style="margin-top:24px;display:flex;flex-direction:row;gap:16px">'
        + "".join(p(f"padding:8px 26px;border-radius:32px;border:3px solid {c_};font-size:30px;font-weight:700;color:{c_}", w_) for w_, c_ in (("승인", ST), ("고치기", ST), ("거절", ERR)))
        + '</div></div>')
o.append(card)
o.append(tag(1230, my + 150, "value를 화면에 보여 줘요", ST, 3, size=34))
d.save("raw", o, "그래프가 멈추면 invoke의 결과에 __interrupt__라는 키가 생겨요. 안에는 Interrupt 객체의 목록이 있고, value에 interrupt()로 넘긴 딕셔너리가 그대로 들어 있어요. 리뷰와 모델이 쓴 초안이 보이죠. id는 멈춘 위치를 구별하는 값인데 오늘은 쓰지 않아요. 실제 서비스에서는 이 value를 아래와 같은 승인 화면에 보여 줘요. 오늘은 화면을 만들지 않고 결정을 코드로 넘겨요. 초안만 필요하면 README처럼 result[\"__interrupt__\"][0].value[\"draft\"]로 꺼내요.")

o = d.page("next", "2. 노드에서 멈추기", "get_state()로 저장된 상태와 다음 노드를 확인해요")
rows = [("py", "saved = graph.get_state(config)"), ("py", 'print("values:", saved.values)'), ("py", 'print("next:", saved.next)')] + out_rows(O("163-08"), "ai")
rows = [(k, x) for k, t_ in rows for x in re.split(r"(?<=\\n)", t_)]  # wrap after the printed "\n" mark, not inside it
t = Term(96, 200, 1728, rows, fs=32, title="파이썬 · 앞 장에서 이어서", sid="next")
o.append(t.html())
o.append(t.mark(1, t.find("values:", 1), "'reply'", A))
o.append(t.mark(2, t.find("next: ("), "('review_by_admin',)", SET))
ny = t.top + t.h + 50
rows_ = [["draft", "끝났어요", "values에 reply가 있어요"], ["review_by_admin", "관리자를 기다려요", "next에 이름이 있어요"], ["post", "실행하기 전이에요", "승인해야 실행돼요"]]
o.append(table(96, ny, 1728, [("노드", 520), ("지금", 520), ("확인하는 방법", 688)], rows_, fs=30, rowh=78, mono_cols=(0,),
               colors={(1, 0): Q, (1, 1): Q}, attrs=STAGGER(3, 90)))
d.save("next", o, "저장된 상태는 get_state(config)로 확인해요. values에는 지금까지의 상태가 있어요. 입력한 review와 draft가 쓴 reply가 보여요. next는 다음에 실행할 노드의 이름을 담은 튜플이에요. review_by_admin은 끝나지 않고 멈췄으니 이름이 남아 있어요. 그래프가 끝까지 실행되면 next는 빈 튜플이 돼요. 승인 화면에서는 next가 비어 있지 않은 요청만 골라 보여 주면 돼요.")

# =====================================================================================================================
# part 3: 이어서 실행하기
# =====================================================================================================================
RES = '''result = graph.invoke({"review": review}, config)
print("멈춤:", result["__interrupt__"][0].value["draft"])
print("다음 노드:", graph.get_state(config).next)

result = graph.invoke(Command(resume=decision), config)'''
o = d.page("resume", "3. 이어서 실행하기", "resume에 넣은 값과 다음에 실행하는 노드")
c = Code(96, 200, 1728, RES, title="run_memory.py", fs=34, sid="resume")
o.append(c.html())
o.append(c.lsp(1, 4))
o.append(c.mark(1, 4, "Command(resume=decision)", SET))
o.append(c.mark(2, 4, "config", SET))
o.append(c.mark(2, 0, "config", SET))
rows_ = [['{"action": "approve"}', '{"approved": True}', "post"],
         ['{"action": "edit", "reply": 고친 글}', '{"reply": 고친 글, "approved": True}', "post"],
         ['{"action": "reject"}', '{"approved": False}', "END"]]
o.append(table(96, c.top + c.h + 40, 1728, [("resume에 넘긴 값", 680), ("review_by_admin이 반환하는 값", 740), ("다음", 308)], rows_, fs=28, rowh=84,
               mono_cols=(0, 1, 2), colors={(0, 0): Q, (1, 0): Q, (2, 0): Q, (2, 2): ERR}, attrs=STAGGER(3, 90)))
o.append(lspot_off(3))
d.save("resume", o, "이어서 실행할 때는 invoke에 Command(resume=…)를 넘겨요. 이때 config에는 처음 실행할 때와 같은 thread_id가 있어야 해요. 체크포인터가 그 thread_id로 저장한 상태를 읽어 review_by_admin을 다시 실행하고, interrupt()는 resume에 넣은 값을 반환해요. 아래 표는 결정마다 이 노드가 반환하는 값과 다음에 실행할 노드예요. 4강의 미들웨어에서는 decisions 목록의 모양이 정해져 있었어요. interrupt()를 직접 쓰면 값의 모양도 우리가 정하니까, 승인과 거절은 action 하나만 보내면 돼요.", part=("p3", "이어서 실행하기"))

o = d.page("run12", "3. 이어서 실행하기", "승인하면 초안을, 고치면 관리자가 쓴 글을 게시해요")
r1 = O("163-01").split("\n")
t = Term(96, 200, 1728, [("cmd", "uv run run_memory.py")] + out_rows("\n".join(r1[:13]), "ai"), fs=26, title="터미널 · 리뷰 1, 2", sid="run12")
o.append(t.html())
o.append(t.mark(1, t.find("결정: approve"), "approve", Q))
o.append(t.rows_band(1, t.find("최종 답글", 0), t.find("최종 답글", 0) + 1, A, 0.22))
o.append(t.mark(2, t.find("멈춤: 배송 지연"), "다음엔 빠르게 출고해서 보답드릴게요.", ERR))
o.append(t.mark(3, t.find("결정: edit"), "edit", Q))
o.append(t.rows_band(3, t.find("최종 답글", 1), t.find("최종 답글", 1), Q, 0.22))
o.append(caption(t.top + t.h + 40, "두 번째 초안에는 무엇을 바꿀지가 없어서, 관리자가 실제 계획을 적은 답글로 고쳤어요.", 4))
d.save("run12", o, "리뷰마다 그래프를 멈춘 다음 관리자의 결정을 보냈어요. 첫 번째 리뷰는 초안을 그대로 승인해서 최종 답글이 초안과 같아요. 두 번째 초안은 다음엔 빠르게 출고하겠다고만 적었고, 어떻게 빨라지는지는 말하지 않았어요. 관리자는 edit를 골라 다음 달부터 출고를 하루 두 번으로 늘린다는 문장을 보냈어요. 최종 답글도 그 문장으로 바뀌었어요. 출고 횟수를 늘린다는 계획은 예제로 지어낸 내용이에요. 멈췄을 때의 다음 노드는 두 번 모두 review_by_admin이었어요.")

o = d.page("run3", "3. 이어서 실행하기", "거절한 답글은 posted.json에 저장되지 않아요")
t = Term(96, 200, 1728, out_rows("\n".join(r1[14:]), "ai"), fs=26, title="터미널 · 리뷰 3", sid="run3")
o.append(t.html())
o.append(t.mark(1, t.find("멈춤:"), "재발 방지를 위해 개선해 드릴게요.", ERR))
o.append(t.mark(2, t.find("결정:"), "reject → 게시 안 함", Q))
pj = Code(96, t.top + t.h + 36, 1728, O("163-02"), title="posted.json", lang="json", fs=22, sid="run3")
o.append(f'<div{rise(3)}>' + pj.html() + '</div>')
o.append(pj.band(3, 2, 3, ST))
o.append(pj.band(3, 6, 7, ST))
d.save("run3", o, "관리자가 거절한 답글은 파일에 저장하지 않아요. 상자가 찌그러져 왔다는 리뷰에 모델은 개선하겠다고만 쓰고, 교환이나 반품 방법은 안내하지 않았어요. 관리자가 거절하면 after_review가 END를 반환해서 post 노드가 실행되지 않아요. 최종 답글 줄은 상태에 남아 있는 초안을 출력한 거예요. 아래 posted.json에는 승인한 첫 번째 답글과 고친 두 번째 답글만 있어요. 첫 번째 답글의 \\n은 초안의 줄바꿈이 JSON에 저장된 모양이에요.")

# =====================================================================================================================
# part 4: 상태를 DB에 저장하기
# =====================================================================================================================
FORGET = '''graph = build(InMemorySaver())
saved = graph.get_state({"configurable": {"thread_id": "review-1"}})
print("values:", saved.values)
print("next:", saved.next)'''
o = d.page("forget", "4. 상태를 DB에 저장하기", "프로그램을 다시 실행하면 메모리에 저장한 상태가 없어요")
c = Code(96, 200, 1728, FORGET, title="forget.py", fs=34, lh=1.7, sid="forget")
o.append(c.html())
o.append(c.mark(1, 0, "InMemorySaver()", SET))
o.append(c.mark(1, 1, '"review-1"', SET))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run forget.py")] + out_rows(O("163-09")), fs=36, title="터미널 · 새 프로그램", sid="forget")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(3, 1, "{}", ERR))
o.append(t.box(3, 2, "()", ERR))
o.append(caption(t.top + t.h + 46, "InMemorySaver에 저장한 상태는 프로그램이 끝나면 사라져요.", 4))
d.save("forget", o, "InMemorySaver는 실행 중인 파이썬 프로그램의 메모리에 상태를 저장해요. 앞에서 review-1이라는 thread_id를 썼는데, 그 프로그램이 끝난 뒤 새 프로그램에서 같은 이름으로 찾으니 values와 next가 모두 비어 있어요. 관리자가 몇 시간 뒤에 승인할 수도 있고, 그사이 서버를 다시 시작할 수도 있어요. 그래서 상태를 PostgreSQL에 저장하는 체크포인터로 바꿔요.", part=("p4", "상태를 DB에 저장하기"))

PGS = '''DB = "postgresql://postgres:shop1234@localhost:5432/postgres"
config = {"configurable": {"thread_id": "review-42"}}

with PostgresSaver.from_conn_string(DB) as saver:
    saver.setup()  # 저장용 테이블을 처음 한 번 만들어요. 이미 있으면 그대로 둬요.
    graph = build(saver)
    result = graph.invoke({"review": "주문하고 일주일을 기다렸어요."}, config)'''
o = d.page("pg_start", "4. 상태를 DB에 저장하기", "PostgresSaver로 바꾸면 멈춘 상태가 DB에 남아요")
c = Code(96, 200, 1728, PGS, title="pg_start.py", fs=26, sid="pg_start")
o.append(c.html())
o.append(c.mark(1, 3, "PostgresSaver.from_conn_string(DB)", SET))
o.append(c.mark(2, 4, "saver.setup()", SET))
o.append(c.mark(3, 5, "build(saver)", ST))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run pg_start.py")] + out_rows(O("163-04"), "ai"), fs=26, title="터미널 · 첫 번째 프로그램", sid="pg_start")
o.append(f'<div{rise(4)}>' + t.html() + '</div>')
o.append(why("승인이 몇 시간 뒤에 오거나 서버를 다시 시작해도 이어서 실행해요", 4))
d.save("pg_start", o, "체크포인터를 PostgresSaver로 바꾸면 상태가 PostgreSQL에 저장돼요. DB는 RAG 4강부터 쓴 vdb 컨테이너를 그대로 써요. from_conn_string은 with 문과 함께 써서, 블록이 끝나면 연결을 닫아요. setup()은 상태를 저장할 테이블을 만들어요. 처음에 한 번 필요하고, 이미 테이블이 있으면 그대로 둬요. 그래프는 앞에서 쓴 build 함수에 saver를 넘겨서 만들어요. 실행하면 review_by_admin에서 멈추고 프로그램이 끝나요.")

PGR = '''with PostgresSaver.from_conn_string(DB) as saver:
    graph = build(saver)
    saved = graph.get_state(config)
    print("DB에서 꺼낸 상태:", saved.values["review"], "/", saved.next)

    result = graph.invoke(Command(resume={"action": "approve"}), config)'''
o = d.page("pg_resume", "4. 상태를 DB에 저장하기", "다른 프로그램에서 같은 thread_id로 이어서 실행해요")
c = Code(96, 200, 1728, PGR, title="pg_resume.py", fs=26, sid="pg_resume")
o.append(c.html())
o.append(c.mark(1, 2, "graph.get_state(config)", SET))
o.append(c.mark(2, 5, 'Command(resume={"action": "approve"})', Q))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run pg_resume.py")] + out_rows(O("163-05"), "ai"), fs=26, title="터미널 · 두 번째 프로그램", sid="pg_resume")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.mark(1, 1, "('review_by_admin',)", SET))
o.append(t.mark(2, 2, "()", SET))
o.append(t.tag(2, 2, "그래프가 끝났어요", ST))
o.append(caption(t.top + t.h + 44, "리뷰를 다시 넣지 않아도 DB에 저장한 상태부터 실행해요.", 3))
d.save("pg_resume", o, "다른 프로그램에서도 DB 주소와 thread_id가 같으면 이어서 실행해요. 먼저 get_state로 review-42의 상태를 읽었더니, 첫 번째 프로그램이 저장한 리뷰와 다음 노드가 나왔어요. 승인을 보내자 post가 실행되고 next가 빈 튜플이 됐어요. 게시한 답글은 첫 번째 프로그램에서 쓴 초안 그대로예요. draft를 다시 실행하지 않았으니 모델도 다시 호출하지 않았어요.")

o = d.page("db_tables", "4. 상태를 DB에 저장하기", "setup()이 만든 테이블 네 개에 상태가 쌓여요")
PSQL = "docker exec -it vdb psql -U postgres -c '\\dt checkpoint*' -c 'SELECT thread_id, count(*) FROM checkpoints GROUP BY thread_id;'"
rows = [("cmd", PSQL)] + out_rows(O("163-06"))
t = Term(96, 200, 1728, rows, fs=fit_fs(rows[1:], 1728, 24), title="터미널", sid="db_tables")
o.append(t.html())
o.append(t.rows_band(1, t.find("checkpoint_blobs"), t.find("| checkpoints "), SET, 0.28))
o.append(t.mark(2, t.find("review-42"), "5", SET))
o.append(caption(t.top + t.h + 40, "thread_id 하나에 상태가 다섯 번 저장됐어요. 끝난 기록은 기간을 정해 지워요.", 3))
d.save("db_tables", o, "setup()은 이름이 checkpoint로 시작하는 테이블 네 개를 만들어요. checkpoints에는 상태가, checkpoint_writes와 checkpoint_blobs에는 노드가 쓴 값이 들어가요. checkpoint_migrations에는 테이블 구조의 버전이 들어가요. review-42의 상태는 멈추기 전과 이어서 실행한 뒤를 합쳐 다섯 번 저장됐어요. pg_start.py를 여러 번 실행하면 이 숫자가 더 커져요. 요청이 늘수록 기록도 쌓이니, 실제 서비스에서는 보관 기간을 정하고 끝난 기록을 지워요. 업무 데이터와 섞이지 않게 DB나 스키마도 따로 둬요.")

# =====================================================================================================================
# part 5: 다시 실행되는 노드
# =====================================================================================================================
PIT = '''def notify_and_wait(state: State) -> dict:
    print("  관리자에게 알림 문자를 보냈어요.")  # 멈추기 전에 한 일
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}'''
o = d.page("pit_code", "5. 다시 실행되는 노드", "멈춘 노드는 첫 줄부터 다시 실행돼요")
c = Code(96, 200, 1728, PIT, title="pitfall.py", fs=34, sid="pit_code")
o.append(c.html())
o.append(c.mark(1, 1, 'print("  관리자에게 알림 문자를 보냈어요.")', FX))
o.append(c.mark(1, 2, "interrupt", SET))
ty = c.top + c.h + 50
o += trace_col(96, ty, 820, "처음 실행", [(2, "print(알림)", FX, "문자 1통"), (3, "interrupt()", SET, "멈춤")], 2, "first")
o += trace_col(1004, ty, 820, "이어서 실행", [(2, "print(알림)", ERR, "문자 1통 더"), (3, "interrupt()", SET, "결정을 반환해요"), (4, "return", ST, "")], 3, "again")
d.save("pit_code", o, "이어서 실행할 때 LangGraph는 멈춘 노드를 첫 줄부터 다시 실행해요. 이 노드는 관리자에게 알림 문자를 보내고 결정을 기다려요. 문자는 print로 대신했어요. 첫 실행에서는 알림을 보내고 interrupt()에서 멈춰요. 이어서 실행하면 interrupt() 줄이 아니라 노드의 첫 줄에서 시작하니, 알림을 한 번 더 보낸 다음 결정을 받아요. 그림의 번호는 화면에 보이는 코드의 줄 번호예요. 다음 장에서 실제 출력으로 확인해요.", part=("p5", "다시 실행되는 노드"))

o = d.page("pit_run", "5. 다시 실행되는 노드", "알림과 interrupt()가 한 노드에 있으면 문자가 두 번 가요")
t = Term(96, 200, 1728, [("cmd", "uv run pitfall.py")] + out_rows(O("163-03")), fs=32, title="터미널", sid="pit_run")
o.append(t.html())
first = t.find("알림과 멈춤을 한 노드에")
o.append(t.rows_band(1, first, first + 4, ERR, 0.16))
o.append(t.box(1, first + 4, "관리자에게 알림 문자를 보냈어요.", ERR))
second = t.find("알림 노드를 따로")
o.append(t.rows_band(2, second, second + 3, ST, 0.16))
o.append(t.tag(2, second + 3, "다시 보내지 않았어요", ST, size=30))
o.append(caption(t.top + t.h + 40, "알림을 앞 노드로 옮기면, 끝난 노드는 다시 실행하지 않아서 한 번만 가요.", 3))
d.save("pit_run", o, "같은 일을 하는 그래프 두 개를 비교했어요. 위는 알림과 interrupt()가 한 노드에 있는 그래프예요. 처음 실행할 때 한 번, 이어서 실행할 때 또 한 번, 모두 두 번 알림이 갔어요. 아래는 알림을 보내는 노드와 기다리는 노드를 나눈 그래프예요. 이어서 실행할 때는 알림이 없어요. 알림 노드는 이미 끝나서 상태까지 저장됐고, 멈춘 wait 노드만 다시 실행했기 때문이에요.")

FIX = '''def notify(state: State) -> dict:
    print("  관리자에게 알림 문자를 보냈어요.")
    return {}


def wait(state: State) -> dict:
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}'''
o = d.page("pit_fix", "5. 다시 실행되는 노드", "두 번 하면 안 되는 일은 다른 노드로 나눠요")
c = Code(96, 200, 1100, FIX, title="pitfall.py", fs=28, lh=1.9, sid="pit_fix")
o.append(c.html())
o.append(c.band(1, 0, 2, FX, 0.24))
o.append(c.band(2, 5, 7, SET, 0.24))
o.append(nbox(1300, 200, 524, 124, "notify", FX, "끝나면 다시 실행 안 해요", order=1, fs=34))
o.append(arrow(1562, 332, 1562, 402, ST, 2))
o.append(nbox(1300, 410, 524, 124, "wait", SET, "이 노드만 다시 실행해요", order=2, fs=34))
rows_ = [["문자, 메일 보내기", "멈추기 전 노드"], ["결제, 환불", "승인 다음 노드, 멱등 키"], ["모델로 초안 쓰기", "멈추기 전 노드"]]
o.append(table(1300, 580, 524, [("두 번 하면 안 되는 일", 280), ("옮길 곳", 244)], rows_, fs=24, rowh=84, attrs=STAGGER(3, 90)))
o.append(caption(c.top + c.h + 50, "환불한 직후, 상태를 저장하기 전에 꺼지면 나눈 노드도 다시 실행돼요. 결제와 환불에는 멱등 키를 함께 보내요.", 4, w=1100))
d.save("pit_fix", o, "노드를 둘로 나누면 알림이 한 번만 가요. notify는 알림만 보내고, wait는 결정을 기다리기만 해요. 이어서 실행할 때는 멈춘 wait만 다시 실행해요. 1파트에서 draft와 review_by_admin을 나눈 이유도 같아요. 둘이 한 노드에 있으면 이어서 실행할 때 모델이 답글을 새로 써서, 관리자가 본 초안과 다른 글이 게시될 수 있어요. 그런데 노드를 나눠도 환불한 직후, 끝났다고 저장하기 전에 프로그램이 꺼지면 그 노드를 다시 실행해요. 그래서 결제와 환불에는 FastAPI 10강에서 배운 멱등 키를 함께 보내요. README 실습 6에서 crash_refund.py를 실행해 보면, 환불 기록이 키가 없을 때는 2건이고 키를 보냈을 때는 1건이에요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("hitl", "6. 비교와 오류", "4강의 미들웨어와 interrupt()의 차이")
rows_ = [["멈추는 곳", "에이전트가 도구를 실행하기 직전", "노드에서 interrupt()를 적은 줄"],
         ["관리자에게 보여 줄 값", "action_requests (도구 이름과 인자)", "직접 정한 딕셔너리"],
         ["관리자가 보내는 값", '{"decisions": [{"type": …}]}', '직접 정한 값 ({"action": …})'],
         ["추가할 코드", "미들웨어 목록에 한 줄", "노드, 조건부 엣지, 결정 처리"]]
o.append(table(96, 210, 1728, [("", 400), ("4강 HumanInTheLoopMiddleware", 640), ("이번 강의 interrupt()", 688)], rows_, fs=28, rowh=116,
               colors={(0, 2): SET, (1, 2): SET, (2, 2): SET}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 116) + 44, "에이전트의 도구만 승인하면 미들웨어를, 업무 중간에 사람이 확인하면 interrupt()를 써요.", 2))
d.save("hitl", o, "4강의 HumanInTheLoopMiddleware는 에이전트가 도구를 실행하기 직전에 멈춰요. 관리자가 보내는 값도 decisions 목록으로 정해져 있어요. interrupt()는 그래프의 어느 노드에서든 멈출 수 있고, 주고받는 값도 직접 정해요. 대신 노드와 조건부 엣지, 결정을 처리하는 코드를 모두 써야 해요. 미들웨어도 안에서는 interrupt()를 쓰기 때문에, 둘 다 체크포인터와 thread_id가 있어야 이어서 실행해요. 그래서 에이전트가 고른 도구를 승인할 때는 미들웨어가 간단하고, 순서가 정해진 업무 중간에 사람이 확인할 때는 interrupt()를 써요.", part=("p6", "비교와 오류"))

o = d.page("e_thread", "6. 비교와 오류", "thread_id를 잘못 적으면 KeyError가 나요")
WRONG = 'graph.invoke(Command(resume={"action": "approve"}), {"configurable": {"thread_id": "review-99"}})'
c = Code(96, 200, 1728, WRONG, title="저장된 적 없는 thread_id", fs=28, lh=2.0, sid="e_thread")
o.append(c.html())
o.append(c.box(1, 0, '"review-99"', ERR, pad=-1))
t = Term(96, c.top + c.h + 40, 1728, out_rows(O("163-10")), fs=36, lh=1.9, title="터미널 · 마지막 두 줄", sid="e_thread", tid="eth_t")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(2, 0, "KeyError: 'review'", ERR))
o.append(t.mark(3, 1, "'draft'", ST))
o.append(caption(t.top + t.h + 50, "저장된 상태가 없어서 첫 노드 draft부터 실행했고, 리뷰가 없어서 오류가 났어요.", 4))
d.save("e_thread", o, "저장된 적이 없는 thread_id로 이어서 실행하면 KeyError가 나요. review-99로는 그래프를 실행한 적이 없어서 상태가 비어 있어요. 그래프는 첫 노드인 draft부터 실행하는데, state에서 review를 읽다가 오류가 나요. 마지막 줄에도 draft를 실행하다가 오류가 났다고 나와요. 이어서 실행했는데 첫 노드에서 오류가 나면 thread_id부터 확인하세요. 결정을 보내기 전에 get_state(config).next가 비어 있는지 보면 이 오류를 피할 수 있어요.")

o = d.page("e_db", "6. 비교와 오류", "DB에 연결하지 못할 때 나는 OperationalError")
rows = [("cmd", "uv run pg_start.py")] + out_rows(O("163-11"))
t = Term(96, 200, 1728, rows, fs=34, lh=1.9, title="터미널 · 오류 메시지의 앞부분", sid="e_db")
o.append(t.html())
o.append(t.box(1, t.find("Connection refused"), "Connection refused", ERR))
o.append(t.mark(2, t.find("Is the server running"), "Is the server running", ERR))
fx = Code(96, t.top + t.h + 50, 1728, "docker start vdb\ndocker ps", title="고치기", lang="sh", fs=36, lh=1.9, sid="e_db")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
d.save("e_db", o, "vdb 컨테이너가 꺼져 있으면 PostgresSaver가 DB에 연결하지 못해요. Connection refused는 그 주소에서 연결을 받는 프로그램이 없다는 뜻이에요. docker start vdb로 컨테이너를 켜고, docker ps에서 STATUS가 Up인지 확인해요. 이 출력은 DB를 끄는 대신 서버가 없는 5433번 포트로 연결해서 받았어요. 여러분의 컴퓨터에서는 포트가 5432로 나오고, 주소를 여러 개 시도하면 메시지가 더 길어져요.")

# =====================================================================================================================
# part 7: 환불 승인함
# =====================================================================================================================
REF = '''def ask_admin(state: RefundState) -> dict:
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
o = d.page("refund_code", "7. 환불 승인함", "환불 요청마다 thread_id를 따로 정해요")
c = Code(96, 200, 1728, REF, title="refund_start.py · refund_inbox.py", fs=24, sid="refund_code")
o.append(c.html())
o.append(c.lsp(1, 0, 3))
o.append(c.lsp(2, 5, 3))
o.append(c.lsp(3, 10, 5))
o.append(c.mark(3, 13, "if saved.next:", SET))
o.append(lspot_off(4))
o.append(caption(c.top + c.h + 46, "next가 비어 있지 않으면 아직 관리자의 결정을 기다리는 환불이에요.", 4))
d.save("refund_code", o, "환불 요청이 여러 건이면 thread_id도 요청마다 따로 정해요. refund-1, refund-2, refund-3처럼요. ask_admin이 주문과 금액을 넘기면서 멈추고, 승인하면 refund 노드가 환불을 처리해요. 실습에서는 환불 대신 print로 출력해요. 환불은 두 번 하면 안 되는 일이라, 승인한 다음에 실행하는 노드로 나눴어요. 실제 결제 서버에 보낼 때는 thread_id를 멱등 키로 함께 보내요. show_waiting은 요청마다 상태를 읽어서 next가 남아 있는 것만 출력해요. 위의 두 함수는 refund_start.py에, show_waiting은 refund_inbox.py에 있어요.", part=("p7", "환불 승인함"))

o = d.page("refund_run", "7. 환불 승인함", "승인함에서 refund-2만 승인한 결과")
t1 = Term(96, 200, 1728, [("cmd", "uv run refund_start.py")] + out_rows(O("163-12")), fs=24, title="터미널 · 환불 요청 받기", sid="refund_run")
t2 = Term(96, t1.top + t1.h + 28, 1728, [("cmd", "uv run refund_inbox.py")] + out_rows(O("163-13")), fs=24, title="터미널 · 나중에 승인함 열기", sid="refund_run")
o += [t1.html(), f'<div{rise(1)}>' + t2.html() + '</div>']
o.append(t2.rows_band(2, t2.find("refund-2 승인"), t2.find("환불 처리"), ST, 0.26))
o.append(t2.rows_band(3, t2.find("남은 환불"), len(t2.rows) - 1, SET, 0.2))
d.save("refund_run", o, "첫 번째 프로그램은 환불 요청 세 건을 받고 모두 ask_admin에서 멈춘 뒤 끝났어요. 나중에 실행한 승인함은 DB에서 상태를 읽어 기다리는 환불 세 건을 보여 줘요. refund-2를 승인하자 스프링노트 2개 9,000원이 환불됐고, 나머지 두 건은 그대로 기다리고 있어요. 상태가 DB에 있으니 스탬프와 지우개의 환불은 며칠 뒤에 승인해도 돼요. 모델을 쓰지 않는 예제라 실행하면 바로 끝나요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["이어서 실행했는데 KeyError: 'review'", "저장된 적 없는 thread_id라 첫 노드부터 실행했어요", "get_state(config).next를 먼저 보고 thread_id 고치기"],
           ["psycopg.OperationalError: … Connection refused", "vdb 컨테이너가 꺼져 있어요", "docker start vdb"],
           ["문자나 환불이 두 번 돼요", "노드를 다시 실행했어요", "노드를 나누고 멱등 키를 함께 보내기"],
           ["다시 실행하면 get_state가 비어 있어요", "InMemorySaver는 메모리에만 저장해요", "PostgresSaver로 바꾸기"],
           ["기다리던 리뷰가 사라졌어요", "같은 thread_id로 다른 리뷰를 넣었어요", "리뷰마다 다른 thread_id 쓰기"]],
          "오류 메시지가 나오는 것은 위의 두 줄뿐이고, 나머지 세 줄은 오류 없이 결과만 달라져서 늦게 발견하기 쉬워요. 마지막 줄은 결정을 기다리는 thread_id로 다른 리뷰를 넣어서 앞 리뷰의 상태를 덮어쓴 경우예요. 앞 리뷰는 이제 승인할 수 없으니, 처음부터 리뷰마다 thread_id를 다르게 정해요.",
          cols=(("메시지·증상", 620), ("원인", 550), ("해결", 558)), fs=25, rowh=112)
d.recap([("노드에서 멈출 때", "interrupt", 'interrupt({"review": …, "draft": …})', SET),
         ("관리자에게 보여 줄 때", "__interrupt__", 'result["__interrupt__"][0].value', ST),
         ("기다리는 요청인지 확인할 때", "get_state", "graph.get_state(config).next", ST),
         ("결정을 보낼 때", "Command(resume)", 'graph.invoke(Command(resume=값), config)', Q),
         ("서버를 다시 시작해도 남길 때", "PostgresSaver", "PostgresSaver.from_conn_string(DB)", SET),
         ("두 번 하면 안 될 때", "노드 나누기, 멱등 키", "notify → wait, 환불에는 thread_id", FX)],
        "7강에서는 그래프가 모델을 몇 번 호출했고 어디에서 시간이 걸렸는지 기록하고, 정답을 붙인 리뷰로 채점해요.",
        "사람이 확인할 곳에 interrupt()를 넣고, 멈춘 결과의 value로 승인 화면을 만들어요. 결정을 받기 전에 get_state의 next로 아직 기다리는 요청인지 확인하고, 같은 thread_id로 Command(resume=…)를 보내요. 서버를 다시 시작해도 기록이 남아야 하면 PostgresSaver를 써요. 실제 서비스에서는 세 가지를 더해요. 승인한 사람의 권한을 확인하고, 오래 기다린 요청을 알리고, 보관 기간이 지난 기록을 지워요. 자세한 내용은 README의 실무에서 쓰는 방식에 있어요.")
d.cheatsheet("멈추고 이어서 실행하기",
             ("코드", SET, [("interrupt(값)", "이 줄에서 멈추고 값 넘기기"), ("__interrupt__", "멈춘 결과에서 넘긴 값 꺼내기"), ("get_state(config)", "values는 상태, next는 다음 노드"),
                          ("Command(resume=값)", "멈춘 노드부터 실행하기"), ("PostgresSaver", "from_conn_string(), setup()"), ("thread_id", "멈출 때와 같은 값 쓰기")]),
             ("확인할 것", ST, [("멈춘 노드", "첫 줄부터 다시 실행해요"), ("끝난 노드", "저장됐으면 다시 실행하지 않아요"), ("InMemorySaver", "프로그램이 끝나면 사라져요"),
                            ("next == ()", "기다리는 노드가 없어요"), ("환불과 결제", "멱등 키를 함께 보내요"), ("끝난 기록", "보관 기간을 정해 지워요")]),
             "왼쪽은 오늘 쓴 코드이고, 오른쪽은 승인 기능을 만들 때 확인할 내용이에요. 특히 멈춘 노드는 첫 줄부터 다시 실행되니, interrupt() 앞에 문자를 보내거나 결제하는 코드가 있는지 먼저 확인하세요. 있으면 두 번 실행돼요.", kw=(330, 260))

PARTS = [("Lightbulb", Q, "게시 전에 확인하기", "tone", "big"), ("Lock", SET, "노드에서 멈추기", "build", "next"), ("Activity", Q, "이어서 실행하기", "resume", "run3"),
         ("Database", SET, "상태를 DB에 저장하기", "forget", "db_tables"), ("Warning", FX, "다시 실행되는 노드", "pit_code", "pit_fix"), ("Search", ERR, "비교와 오류", "hitl", "e_db"),
         ("Star", A, "환불 승인함", "refund_code", "refund_run")]
WANT = ["cover", "toc", "tone", "where", "big", "build", "interrupt", "raw", "next", "resume", "run12", "run3", "forget", "pg_start", "pg_resume", "db_tables",
        "pit_code", "pit_run", "pit_fix", "hitl", "e_thread", "e_db", "refund_code", "refund_run", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 모델이 쓴 답글의 문제를 보고, 그래프의 어디에서 관리자가 확인할지 정해요. 2파트와 3파트에서는 그래프를 멈추고 승인, 고치기, 거절을 보내요. 4파트에서는 상태를 PostgreSQL에 저장하고 다른 프로그램에서 이어서 실행해요. 5파트에서는 노드가 다시 실행돼서 알림이 두 번 가는 문제를 고쳐요. 6파트에서는 4강의 미들웨어와 비교하고, 자주 나는 오류 두 가지를 살펴봐요. 7파트에서는 환불 요청 세 건을 처리하는 승인함을 만들어요.")
