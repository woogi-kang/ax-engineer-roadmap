"""Generates every slide of "워크플로와 에이전트" (AI 에이전트와 하네스 1강) and slides/deck.json.

Story: a shop wants replies to reviews. The steps are always the same, so code can fix the order and call the model once a
step. Part 1 sets workflow and agent side by side, the order to try them in (one prompt, a workflow, an agent) and ask(),
the one function every example calls. Parts 2 to 5 build four workflows (chain, route, parallel, evaluate and fix), each
with what it caught and what slipped: a promise the model made up, the free delivery the small model passed, the formal
ending that stayed through three rounds. Part 6 is the choice and the move to a LangGraph graph, part 7 three jobs and one
pipeline.

Every terminal line is real: tools/gen_responses.py (165-01..04) ran src/*.py with Ollama 0.40.25 and
qwen3:4b-instruct-2507-q4_K_M (temperature 0, seed 7) on a 4-CPU Linux runner (2027-01-02). The second timing (12.5 s
and 12.5 s) is parallel.py run once more right after. Page 12 reads tools/out/165-05.txt (tools/variants.py): the same
messages sent to a router with the names of the kinds only and to the router of route.py. Page 18 quotes 165-06 and 165-07.

Colors (the same role on all five decks of AI 에이전트와 하네스): the user's request or input orange OR, the agent or
model teal TEAL, tool calls purple PUR, rules (CLAUDE.md, a code check) blue BL, hooks, permissions and limits magenta
MAG, results green GR, errors and blocks red RED.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the code, the terminal or one diagram; input strips and chips are satellites
2. terms sit on the thing as leader tags, tints and pen rings, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. the heaviest mark goes on what the story is about (the miss, the catch), never on filler
5. a comparison changes one thing (the router with and without definitions, one by one and all at once)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "워크플로와 에이전트", subject="AI 에이전트와 하네스", n=1)
O = lambda k: read_out(HERE, k)  # noqa: E731
USER, AG, TOOL, RULE, LIM, RES, ERR = OR, TEAL, PUR, BL, MAG, GR, RED
RUNN = " 강의에 나오는 출력은 Ollama 0.40.25에서 qwen3 4B 모델로 실제로 받은 결과예요. 같은 컴퓨터에서 다시 실행해도 답이 조금씩 달라져요."


def wrap_words(rows, fs, w):
    """Breaks long output rows at spaces, so no Korean word or phone number is cut in half (Term breaks by characters)."""
    out = []
    for kind, text in rows:
        cur = ""
        for k, word in enumerate(text.split(" ")):
            nxt = word if k == 0 else cur + " " + word
            if k and tw(nxt, fs) > w - 52:
                out.append((kind, cur))
                nxt = word
            cur = nxt
        out.append((kind, cur))
    return out


def strip(x, y, w, h, head, body, color, order, fs=28, attrs=""):
    """A light input strip: a small colored head and one line of body text (HTML)."""
    return (f'<div{rise(order)}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:0 32px;'
            f'border-radius:16px;background:#FFFFFF;border:3px solid {color};display:flex;flex-direction:column;justify-content:center;gap:6px">'
            + p(f"font-size:22px;font-weight:700;color:{color}", e(head))
            + p(f"font-size:{fs}px;font-weight:700;color:{INK};white-space:nowrap", body) + '</div>')


def curve(d_, color, order, dash=False, width=5, head=None):
    """A drawn curve (SVG path) with an optional arrow head (x, y, angle in degrees)."""
    da = ' stroke-dasharray="12 10"' if dash else ""
    hd = ""
    if head:
        import math as _m
        x, y, a = head
        r = _m.radians(a)
        hx1, hy1 = x - 18 * _m.cos(r - 0.45), y - 18 * _m.sin(r - 0.45)
        hx2, hy2 = x - 18 * _m.cos(r + 0.45), y - 18 * _m.sin(r + 0.45)
        hd = f'<path d="M{hx1:.0f},{hy1:.0f} L{x},{y} L{hx2:.0f},{hy2:.0f}"/>'
    return (f'<svg{fade(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path{da} d="{d_}"/>{hd}</g></svg>')


# =====================================================================================================================
# cover
# =====================================================================================================================
DK = "#252C3A"
art = [p(f"position:absolute;left:1120px;top:250px;font-size:26px;font-weight:700;color:#BFC6D4", "워크플로", fade(1))]
for k, (t, x, c) in enumerate((("ask()", 1120, AG), ("if", 1330, RULE), ("ask()", 1484, AG))):
    art.append(chip(x, 310, t, lt(c), rise(1) + DELAY(k * 120), fs=30, bg=DK))
art.append(arrow(1262, 341, 1316, 341, "#BFC6D4", 1, 4, 14))
art.append(arrow(1418, 341, 1472, 341, "#BFC6D4", 1, 4, 14))
art.append(p(f"position:absolute;left:1120px;top:500px;font-size:26px;font-weight:700;color:#BFC6D4", "에이전트", fade(2)))
art.append(chip(1120, 560, "모델", lt(AG), rise(2), fs=30, bg=DK))
art.append(chip(1400, 560, "도구", lt(TOOL), rise(2) + DELAY(120), fs=30, bg=DK))
art.append(arrow(1232, 590, 1388, 590, "#BFC6D4", 2, 4, 14))
art.append(curve("M1440,630 C1440,720 1180,720 1170,640", lt(AG), 3, dash=True, width=4, head=(1170, 640, -95)))
art.append(p(f"position:absolute;left:1210px;top:712px;font-size:24px;color:#BFC6D4;white-space:nowrap", "반복 횟수를 모델이 정해요", fade(3)))
d.cover(["워크플로와", "에이전트"], ["다음에 할 일을 코드가 정할지,", "모델이 정할지 골라요"], art,
        "AI 에이전트와 하네스 과목의 첫 강의예요. 앞의 두 과목에서는 모델이 도구를 고르고 다음에 할 일을 정하는 에이전트를 만들었어요. 그런데 회사에서 하는 일은 순서가 이미 정해진 경우가 많아요. 오른쪽 위처럼 순서를 코드에 적어 두고 필요한 단계에서만 모델을 호출하는 방식을 워크플로라고 해요. 아래는 도구를 더 쓸지 모델이 정하는 에이전트예요. 오늘은 쇼핑몰의 리뷰 답글과 문의를 처리하는 워크플로 네 가지를 만들고, 어떤 일에 에이전트가 필요한지 골라 볼게요.")

# =====================================================================================================================
# part 1: 워크플로와 에이전트
# =====================================================================================================================
P1 = "1. 워크플로와 에이전트"
o = d.page("agent_loop", P1, "에이전트는 모델이, 워크플로는 코드가 다음 단계를 정해요")
o.append(p(f"position:absolute;left:96px;top:226px;font-size:28px;font-weight:900;color:{AG}", "에이전트", fade(1)))
o.append(nbox(96, 300, 240, 130, "질문", USER, "스프링노트 재고 있어요?", order=1, fs=30, mono=False))
o.append(arrow(344, 365, 412, 365, GRAY, 1, 4, 14))
o.append(nbox(420, 300, 300, 130, "모델", AG, "다음 할 일 고르기", order=1, fs=30, mono=False))
o.append(arrow(728, 365, 892, 365, TOOL, 1, 4, 14))
o.append(nbox(900, 300, 300, 130, "도구", TOOL, "재고 조회, 계산", order=1, fs=30, mono=False))
o.append(nbox(1460, 300, 260, 130, "답", RES, order=1, fs=30, mono=False))
o.append(curve("M1050,438 C1050,520 570,520 570,446", AG, 2, dash=True, head=(570, 446, -90)))
o.append(label(810, 500, "한 번 더 쓸지 모델이 정해요", AG, 2, size=24, mono=False))
o.append(curve("M720,318 C900,230 1300,230 1452,330", RES, 2, head=(1452, 330, 35)))
o.append(label(1310, 276, "충분하면 답하기", RES, 2, size=24, mono=False))
o.append(p(f"position:absolute;left:96px;top:596px;font-size:28px;font-weight:900;color:{RULE}", "워크플로", fade(3)))
WF = [("리뷰", USER, None, 96, 220, False), ("ask()", AG, "불만 뽑기", 380, 280, True), ("if", RULE, "불만이 있나요?", 724, 240, True),
      ("ask()", AG, "답글 쓰기", 1028, 280, True), ("답글", RES, None, 1372, 220, False)]
for k, (h_, c, s_, x, w, mono) in enumerate(WF):
    o.append(nbox(x, 670, w, 130, h_, c, s_, order=3, fs=30, mono=mono, attrs=DELAY(k * 90)))
    if k < len(WF) - 1:
        o.append(arrow(x + w + 8, 735, WF[k + 1][3] - 8, 735, GRAY, 3, 4, 14))
o.append(caption(860, "에이전트의 호출 횟수는 실행해 봐야 알고, 워크플로는 코드만 읽어도 알아요.", 4))
d.save("agent_loop", o, "쇼핑몰 고객센터가 불만이 적힌 리뷰마다 사과 답글을 단다고 해 볼게요. 에이전트에게 맡기면 위 그림처럼 움직여요. 모델이 도구를 쓸지 고르고, 결과를 보고 한 번 더 쓸지 답할지 다시 골라요. 도구 호출과 MCP 1강에서 만든 반복문이 이렇게 움직였어요. 그런데 답글 쓰기는 순서가 늘 같아요. 불만을 찾고, 있으면 답글을 써요. 아래처럼 이 순서를 코드에 적으면 모델을 두 번만 호출하면 되고, 불만이 없는 리뷰는 한 번으로 끝나요. 위쪽의 재고 질문은 그림을 설명하려고 만든 예시예요.", part=("p1", "워크플로와 에이전트"))

o = d.page("compare", P1, "호출 횟수와 틀린 곳을 찾는 방법이 달라요")
rows_ = [["다음 단계를 정하는 쪽", "내가 쓴 코드", "모델"],
         ["모델 호출 횟수", "코드를 읽으면 최대 횟수를 알아요", "실행할 때마다 달라요"],
         ["비용과 시간", "실행하기 전에 예상할 수 있어요", "한도를 정해야 해요<br>(LangChain과 LangGraph 4강)"],
         ["맞는 일", "단계가 정해진 일, 빠뜨리면 안 되는 검사가 있는 일", "무엇을 몇 번 찾아볼지 시작할 때 모르는 일"],
         ["답이 틀렸을 때", "단계별 출력을 보고 찾아요", "실행 기록을 차례로 읽으며 찾아요<br>(LangChain과 LangGraph 7강)"]]
o.append(table(96, 210, 1728, [("", 400), ("워크플로", 620), ("에이전트", 708)], rows_, fs=28, rowh=116,
               colors={(0, 1): RULE, (0, 2): AG, (2, 2): LIM}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 116) + 44, "리뷰 100개 가운데 30개에 불만이 있으면, 답글 워크플로의 호출은 130번이에요.", 2))
d.save("compare", o, "표의 첫 줄이 두 방식의 가장 큰 차이예요. 다음 단계를 내 코드가 정하면 워크플로, 모델이 정하면 에이전트예요. 워크플로는 호출 횟수를 미리 계산할 수 있어요. 리뷰 100개 가운데 30개에 불만이 있으면 불만 뽑기 100번에 답글 쓰기 30번, 모두 130번이에요. 에이전트는 같은 질문에도 도구를 두 번 쓸 때가 있고 다섯 번 쓸 때가 있어서 한도를 정해야 해요. 답이 틀렸을 때 워크플로는 단계별 출력만 보면 되지만, 에이전트는 실행 기록을 처음부터 읽어야 해요. 그래도 무엇을 몇 번 찾아볼지 미리 모르는 일은 순서를 코드에 적을 수 없으니 에이전트를 써요.")

o = d.page("ladder", P1, "프롬프트 한 번으로 되면 단계를 나누지 않아요")
STEPS = [("프롬프트 한 번", GRAY, "ask() 한 번", 96, 660), ("워크플로", RULE, "단계를 코드로 나눠요", 700, 480), ("에이전트", AG, "순서를 미리 적지 못할 때", 1304, 300)]
for k, (h_, c, s_, x, y) in enumerate(STEPS):
    o.append(nbox(x, y, 480, 170, h_, c, s_, order=1 + k, fs=40, mono=False))
    if k < 2:
        nx, ny = STEPS[k + 1][3], STEPS[k + 1][4]
        o.append(arrow(x + 488, y + 85, nx - 8, ny + 85, STEPS[k + 1][1], 2 + k, 5, 18))
        o.append(label(x + 480, y - 40, "부족하면", STEPS[k + 1][1], 2 + k, size=26, mono=False))
o.append(caption(880, "오른쪽으로 갈수록 호출이 늘고, 시간과 비용을 예상하기 어려워요.", 4))
d.save("ladder", o, "가장 단순한 방법부터 시도해요. 프롬프트 한 번으로 원하는 답이 나오면 더 만들 것이 없어요. 모델이 지시를 자꾸 빠뜨리거나 중간 결과를 검사해야 하면 단계를 나눠 워크플로로 만들어요. 입력마다 순서가 달라서 코드에 적을 수 없을 때 에이전트를 써요. Anthropic의 에이전트 안내 글도 단순한 방법에서 시작하고 필요할 때만 복잡하게 만들라고 권해요. 실무에서는 단계를 늘리기 전과 후를 같은 평가 문제로 비교해 보고, 점수가 그대로면 단순한 쪽으로 되돌려요.")

LLM = open(os.path.join(HERE, "..", "src", "llm.py"), encoding="utf-8").read()
o = d.page("ask", P1, "모든 예제가 ask()로 모델을 한 번씩 호출해요")
c = Code(96, 200, 1728, LLM, title="llm.py", lang="py", fs=24, sid="ask")
o.append(c.html())
o.append(c.mark(1, c.find("OPTIONS ="), '"temperature": 0, "seed": 7', LIM))
o.append(c.tag(1, c.find("OPTIONS ="), "답이 크게 바뀌지 않게 정한 값", LIM))
o.append(c.mark(2, c.find("format="), "format=schema.model_json_schema()", AG))
o.append(c.tag(2, c.find("format="), "schema를 주면 JSON으로 받아요", AG))
o.append(caption(200 + c.h + 40, "system에는 할 일을, user에는 리뷰나 메시지를 넣어요.", 3))
d.save("ask", o, "src 폴더의 llm.py예요. ask 함수에 system과 user를 넘기면 모델을 한 번 호출하고 답을 글자로 반환해요. LLM API와 프롬프팅 2강에서 쓴 ollama.chat을 함수로 감쌌어요. 실행할 때마다 답이 크게 달라지지 않게 temperature는 0, seed는 7로 정했어요. 그래도 답이 늘 똑같지는 않아서, 같은 서버에서 두 번 실행했을 때 답글의 문장 몇 개가 달랐어요. schema를 넘기면 5강에서 배운 format으로 정해진 모양의 JSON을 받아요. 메시지를 분류하거나 검사 결과를 받을 때 써요.")

# =====================================================================================================================
# part 2: 이어 붙이기
# =====================================================================================================================
CHAIN_ALL = open(os.path.join(HERE, "..", "src", "chain.py"), encoding="utf-8").read()
CHAIN = CHAIN_ALL.split("\n", 2)[2]
o = d.page("chain_code", "2. 이어 붙이기", "1단계의 답을 2단계의 입력으로 넘겨요")
c = Code(96, 200, 1728, CHAIN, title="chain.py", lang="py", fs=22, sid="chain_code")
o.append(c.html())
o.append(c.band(1, c.find("# 1단계"), c.find('print("1단계'), AG))
o.append(c.band(2, c.find("# 중간 검사"), c.find("else:"), RULE))
o.append(c.tag(2, c.find("if complaint"), "답글을 쓸지 코드가 정해요", RULE))
o.append(c.band(3, c.find("# 2단계"), c.find('print("2단계'), AG))
o.append(c.mark(3, c.find("f\"고객의 불만"), "{complaint}", USER))
o.append(why("프롬프트 하나로 끝내면 불만을 제대로 뽑았는지 검사할 수 없어요", 4))
d.save("chain_code", o, "첫 번째 방식은 이어 붙이기이고, 프롬프트 체이닝이라고도 해요. 1단계에서는 리뷰에서 불만만 한 줄로 뽑고, 불만이 없으면 '없음'이라고만 쓰게 했어요. 그 답이 '없음'이면 가운데 if에서 멈추고, 아니면 2단계로 가요. 2단계는 리뷰 전체 대신 1단계가 뽑은 한 줄만 받아서 답글을 써요. 칠해 둔 complaint가 두 단계를 잇는 값이에요. 2단계 프롬프트에는 예시 답글도 한 줄 넣었어요. 화면에서는 맨 위의 import 줄을 뺐어요.", part=("p2", "이어 붙이기"))

REVIEW = CHAIN_ALL.split('review = "', 1)[1].split('"', 1)[0]
OUT1 = O("165-01")
o = d.page("chain_run", "2. 이어 붙이기", "칭찬은 섞이지 않았지만, 없던 약속이 생겼어요")
t = Term(96, 200, 1728, [("cmd", "uv run chain.py")] + wrap_words(out_rows(OUT1, "ai"), 28, 1728), fs=28, title="터미널", sid="chain_run")
o.append(t.html())
sy = 200 + t.h + 44
cut_ = REVIEW.index("스프링노트")
o.append(strip(96, sy, 1728, 120, "1단계가 받은 글: 리뷰 전체", e(REVIEW[:cut_]) + f'<span{MARK(1)} style="color:{GRAY};text-decoration:line-through">{e(REVIEW[cut_:])}</span>', USER, 1))
o.append(strip(96, sy + 150, 1728, 120, "2단계가 받은 글", e("고객의 불만: " + OUT1.split("\n")[0].split(": ", 1)[1]), AG, 2))
o.append(t.ring(3, t.find("24시간 전에"), "24시간 전에", ERR))
o.append(caption(sy + 320, "\"24시간 전에\" 알린다는 약속은 리뷰에도 프롬프트에도 없어요. 모델이 지어냈어요.", 3))
d.save("chain_run", o, "1단계는 택배가 늦었다는 불만만 뽑았고, 리뷰 끝에 있던 스프링노트 칭찬은 빠졌어요. 2단계는 칭찬을 받은 적이 없으니 답글에도 칭찬 이야기가 없어요. 그런데 답글의 둘째 문장을 보세요. 예상 배송일을 24시간 전에 안내하겠다고 해요. 리뷰에도 프롬프트에도 없는 약속이에요. 꼭 필요한 글만 넘겨도 모델이 내용을 지어내는 일은 막지 못해요. 고객에게 보내기 전에 검사하거나 관리자가 확인해야 해요." + RUNN)

o = d.page("chain_gate", "2. 이어 붙이기", "불만이 없으면 한 번만 호출하고 멈춰요")
GT = [("리뷰", USER, None, 96, 200, False), ("ask()", AG, "불만 뽑기", 396, 280, True), ("if", RULE, "== \"없음\"", 776, 240, True),
      ("ask()", AG, "답글 쓰기", 1244, 280, True), ("답글", RES, None, 1624, 200, False)]
for k, (h_, cc, s_, x, w, mono) in enumerate(GT):
    o.append(nbox(x, 330, w, 150, h_, cc, s_, order=1, fs=34, mono=mono, attrs=DELAY(k * 90)))
    if k < len(GT) - 1:
        o.append(arrow(x + w + 8, 405, GT[k + 1][3] - 8, 405, GRAY, 1, 5, 16))
o.append(label(1130, 370, "불만 있음", AG, 1, size=22, mono=False))
o.append(arrow(896, 490, 896, 652, RULE, 2, 5, 18))
o.append(label(896, 570, "불만 없음", RULE, 2, size=24, mono=False))
o.append(nbox(736, 660, 320, 130, "여기서 멈춰요", GRAY, "답글을 쓰지 않아요", order=2, fs=30, mono=False))
o.append(badge(1760, 250, "2", AG, 3, 64))
o.append(tag(1624, 282, "모델 호출", AG, 3, 26, lead=False))
o.append(badge(1080, 693, "1", GRAY, 3, 64))
o.append(caption(870, "칭찬만 적힌 리뷰에 사과하는 답글도 나가지 않아요.", 4))
d.save("chain_gate", o, "방금 코드를 그림으로 옮겼어요. 칭찬만 있는 리뷰가 오면 1단계가 '없음'이라고 답하고 if에서 멈춰요. 두 번째 호출이 없으니 비용이 줄고, 칭찬에 죄송하다고 답하는 일도 없어요. 불만이 있으면 두 번, 없으면 한 번이라서 호출 횟수를 코드만 보고 알 수 있어요. 한 가지 조심할 점이 있어요. 모델이 '없음' 뒤에 마침표를 붙이면 if의 비교가 거짓이 돼요. 실제 서비스에서는 format으로 답의 모양을 정하는 편이 안전해요. 오늘 실행한 리뷰에는 불만이 있어서 아래 갈래로는 가지 않았어요.")

# =====================================================================================================================
# part 3: 나눠 보내기
# =====================================================================================================================
ROUTE = open(os.path.join(HERE, "..", "src", "route.py"), encoding="utf-8").read()
ROUTE = ROUTE[ROUTE.index("class Route"):].replace("\n\n\n", "\n\n")
ROUTE = "\n".join(l if "예:" not in l else l[:l.index("예:") + 2] + ' …",' for l in ROUTE.rstrip().split("\n")[:-2])
o = d.page("route_code", "3. 나눠 보내기", "종류를 나눈 다음, 담당 프롬프트로 답을 받아요")
c = Code(96, 200, 1728, ROUTE, title="route.py", lang="py", fs=22, sid="route_code")
o.append(c.html())
o.append(c.mark(1, c.find("Literal"), 'Literal["주문", "불만", "기타"]', AG))
o.append(c.tag(1, c.find("Literal"), "셋 중 하나로만 답하게 해요", AG))
o.append(c.band(2, c.find("- 주문"), c.find("- 기타"), RULE))
o.append(c.tag(2, c.find("- 불만"), "종류마다 뜻을 한 줄씩", RULE))
o.append(c.band(3, c.find("route = Route"), c.find("reply = ask"), AG))
o.append(why("불만 답변을 고칠 때 주문 답변의 프롬프트는 건드리지 않아도 돼요", 4))
d.save("route_code", o, "두 번째 방식은 나눠 보내기이고, 라우팅이라고도 해요. 고객 메시지를 주문, 불만, 기타로 나눈 다음 종류마다 다른 프롬프트로 답을 받아요. Route의 kind를 Literal로 적으면 모델은 이 세 낱말 가운데 하나로만 답해요. ROUTER 프롬프트에는 종류마다 뜻을 한 줄씩 적었어요. 모델은 맨 아래 두 줄에서 호출해요. 첫 호출로 종류를 받고, HANDLERS에서 그 종류의 프롬프트를 꺼내 두 번째 호출을 해요. 불만 담당의 예시 문장은 화면에서 줄였어요.", part=("p3", "나눠 보내기"))

o = d.page("route_run", "3. 나눠 보내기", "세 메시지가 모두 맞는 담당에게 갔어요")
t = Term(96, 200, 1728, [("cmd", "uv run route.py")] + out_rows(O("165-02"), "ai"), fs=42, title="터미널", sid="route_run")
o.append(t.html())
for k, w in enumerate(("[주문]", "[불만]", "[기타]")):
    o.append(t.mark(1, t.find(w), w, AG))
o.append(t.ring(2, t.find("고객센터 전화번호로"), "전화번호로", LIM))
o.append(caption(200 + t.h + 50, "안내 담당의 프롬프트에 번호를 적지 않아서 답에도 번호가 없어요. 전화번호는 직접 넣어요.", 3))
d.save("route_run", o, "주문은 상품과 개수를 다시 확인했고, 불만은 사과하고 담당자가 연락한다고 했어요. 선물 포장 질문은 기타로 가서 고객센터로 문의해 달라고 답했어요. 세 메시지 모두 맞는 담당에게 갔어요. 그런데 마지막 답을 받은 고객은 전화번호를 알 수 없어요. 안내 담당의 프롬프트에 번호를 적지 않았기 때문이에요. 전화번호나 운영 시간처럼 정해진 값은 프롬프트나 코드에 직접 넣어요. 이런 질문이 많으면 안내 담당만 RAG로 바꿔도 돼요. 주문과 불만 쪽은 고칠 필요가 없어요.")

# the first message whose kind changed, or the first message when none changed
L = O("165-05").rstrip("\n").split("\n")
CASES = [(L[i], *(re.match(r"\s+\S+ \[(.+?)\] (.*)", L[i + k]).groups() for k in (1, 2))) for i in range(0, len(L), 3)]
MSG, (K0, A0), (K1, A1) = next((c_ for c_ in CASES if c_[1][0] != c_[2][0]), CASES[0])
o = d.page("route_vague", "3. 나눠 보내기", "종류의 뜻을 적으니 맞는 담당에게 갔어요")
o.append(strip(96, 200, 1728, 110, "같은 고객 메시지", e(MSG), USER, 0, fs=32))
cl = Code(96, 350, 840, "고객 메시지를 주문, 불만, 기타 중 하나로\n나눠요.", title="이름만 적은 프롬프트", lang="txt", fs=24, sid="route_vague")
ROUTER_TXT = ROUTE[ROUTE.index('"""') + 3:ROUTE.index('"""', ROUTE.index('"""') + 3)]
cr = Code(984, 350, 840, ROUTER_TXT, title="뜻까지 적은 프롬프트", lang="txt", fs=24, sid="route_vague")
o += [f'<div{rise(1)}>' + cl.html() + '</div>', f'<div{rise(2)}>' + cr.html() + '</div>']
o.append(cr.band(2, cr.find("- 주문"), cr.find("- 기타"), RULE))
ry = 350 + cr.h + 40
BAD = ERR if K0 != K1 else RES
o.append(chip(96, ry, f"[{K0}]", BAD, rise(1), fs=28))
b1, h1 = bubble(96, ry + 70, 840, A0, who=f"{K0} 담당의 답", color=BAD, order=1, fs=28)
o.append(chip(984, ry, f"[{K1}]", RES, rise(2), fs=28))
b2, h2 = bubble(984, ry + 70, 840, A1, who=f"{K1} 담당의 답", color=RES, order=2, fs=28)
o += [b1, b2]
o.append(caption(ry + 70 + max(h1, h2) + 36, "분류 프롬프트만 다르고 담당 프롬프트와 모델은 같아요.", 3))
d.save("route_vague", o, "왼쪽은 종류의 이름만 적은 프롬프트이고, 오른쪽은 지금 route.py에 있는 프롬프트예요. 선물 포장 질문을 두 프롬프트로 보냈더니, 이름만 적었을 때는 주문 담당에게 가서 상품과 개수를 물었고, 뜻까지 적었을 때는 기타로 갔어요. 이런 질문 다섯 개를 보내 보니 기타로 맞게 간 것이 한 개에서 세 개로 늘었어요. 만년필을 파는지 묻는 질문은 뜻을 적어도 주문으로 갔으니, 잘못 간 메시지를 보고 뜻을 더 고쳐야 해요. 오른쪽 답도 내용까지 맞는 것은 아니에요. 선물 포장을 하는지는 어느 프롬프트에도 없어서 왼쪽은 해 준다고, 오른쪽은 안 한다고 지어냈어요. 이런 내용은 매뉴얼에서 찾아 넣어야 해요.")

# =====================================================================================================================
# part 4: 동시에 보내기
# =====================================================================================================================
PAR = open(os.path.join(HERE, "..", "src", "parallel.py"), encoding="utf-8").read()
PL = PAR.split("\n")
par_code = "\n".join(PL[PL.index("CHECKS = {"):PL.index("CHECKS = {") + 6] + [""] + [l.strip() for l in PL if "# 하나씩" in l or l.strip() == "await check(name, rule)"]
                     + [""] + [l.strip() for l in PL if "asyncio.gather" in l] + [""] + [l.strip() for l in PL if "낱말로 잡을" in l or l.strip().startswith("banned =")])
par_code = par_code.replace("await check(name, rule)", "    await check(name, rule)")
o = d.page("par_code", "4. 동시에 보내기", "서로 기다릴 필요 없는 검사 셋을 함께 보내요")
c = Code(96, 200, 1728, par_code, title="parallel.py (일부)", lang="py", fs=22, sid="par_code")
o.append(c.html())
o.append(c.lsp(1, c.find("하나씩"), 2))
o.append(c.lsp(2, c.find("asyncio.gather"), 1))
o.append(c.lsp(3, c.find("낱말로 잡을"), 2, RULE))
o.append(lspot_off(4))
o.append(c.mark(3, c.find("banned ="), '["무료", "환불"]', RULE))
o.append(caption(200 + c.h + 40, "asyncio.gather()는 모두 끝날 때까지 기다리고, 결과를 넘긴 순서대로 반환해요.", 4))
o.append(why("하나씩 보내면 세 검사에 걸린 시간을 모두 더한 만큼 기다려야 해요", 4))
d.save("par_code", o, "세 번째 방식은 동시에 보내기이고, 병렬 처리라고도 해요. 답글 하나에 욕설, 개인정보, 돈이 드는 약속이 있는지 따로따로 검사해요. 개인정보를 검사하는 데 욕설 검사의 결과는 필요 없으니 셋을 함께 보내도 돼요. 위의 for는 하나씩 기다리고, 아래 asyncio.gather는 셋을 모두 시작한 다음 끝나기를 기다려요. FastAPI 15강에서 쓴 방법과 같아요. 맨 아래 줄은 모델을 쓰지 않고 낱말을 찾는 검사예요. 왜 이 줄을 넣었는지는 다음 장의 결과를 보면서 이야기할게요. 화면에는 main 함수의 일부만 옮겼어요.", part=("p4", "동시에 보내기"))

REPLY = PAR.split('reply = "', 1)[1].split('"', 1)[0]
o = d.page("par_run", "4. 동시에 보내기", "모델은 무료 배송을 통과시켰고, 낱말 검사는 찾았어요")
o.append(strip(96, 200, 1728, 110, "검사한 답글", e(REPLY), USER, 0, fs=30))
t = Term(96, 340, 1728, [("cmd", "uv run parallel.py")] + wrap_words(out_rows(O("165-03"), "ai"), 24, 1728), fs=24, title="터미널", sid="par_run")
o.append(t.html())
o.append(t.ring(1, t.find("약속: 통과"), "약속: 통과", ERR))
WHY_ = next(w_ for w_ in ("돈이 드는 약속이 아니므로", "약속이 아니므로") if any(w_ in r_[1] for r_ in t.rows))
o.append(t.mark(2, t.find(WHY_), WHY_, ERR))
i_code = t.find("코드 검사")
o.append(t.mark(3, i_code, "걸림 ['무료']", RES))
o.append(t.tag(3, i_code, "답글에 '무료'가 있는지 확인", RULE))
o.append(caption(340 + t.h + 40, "낱말이나 숫자로 확인할 수 있는 규칙은 코드로 검사해요.", 4))
d.save("par_run", o, "검사한 답글에는 다음 주문을 무료로 배송해 주겠다는 말이 있어요. 약속 검사의 규칙에 무료 배송이 예로 적혀 있는데도 모델은 통과시켰어요. 이유를 읽어 보면 고객에게 돈이 드는 약속이 아니라고 적혀 있어요. 규칙의 '돈이 드는 약속'을 고객이 돈을 내는 약속으로 해석했어요. 누가 비용을 내는지 규칙에 적지 않은 탓도 있어요. 반면 맨 아래 코드 검사에서는 '무료'라는 낱말이 있는지만 찾으니 바로 걸렸어요. 프롬프트도 고치되, 낱말로 찾을 수 있는 규칙은 코드 검사를 함께 둬요.")

o = d.page("par_time", "4. 동시에 보내기", "다시 재니 시간 차이가 없었어요")
T1 = [float(v) for v in re.search(r"하나씩 ([\d.]+)초, 한꺼번에 ([\d.]+)초", O("165-03")).groups()]
SC = 55
for k, (head, a_, b_) in enumerate((("첫 번째 실행", *T1), ("바로 한 번 더 실행", 12.5, 12.5))):
    y = 220 + k * 250
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:26px;font-weight:700;color:{GRAY}", e(head), fade(1 + k)))
    o.append(bar(360, y + 60, a_ * SC, 52, GRAY, 1 + k, label_="하나씩", value=f"{a_}초", fs=28))
    o.append(bar(360, y + 140, b_ * SC, 52, AG, 1 + k, label_="동시에", value=f"{b_}초", fs=28))
for k, w in enumerate(("욕설", "개인정보", "약속")):
    o.append(chip((96, 232, 416)[k], 788, w, TOOL, rise(3) + DELAY(k * 80), fs=26, mono=False))
o.append(arrow(530, 815, 760, 815, GRAY, 3, 5, 16))
o.append(nbox(770, 750, 440, 130, "Ollama 서버", AG, "기본값은 한 번에 한 요청", order=3, fs=30, mono=False))
o.append(tag(1240, 815, "나머지는 차례를 기다려요", AG, 3, 28))
d.save("par_time", o, "첫 번째 실행에서는 20.2초가 12.4초로 줄어서 동시에 보낸 덕분이라고 생각하기 쉬워요. 그런데 바로 한 번 더 실행하니 둘 다 12.5초였어요. Ollama는 모델 하나가 동시에 처리하는 요청 수의 기본값이 1이에요. 세 검사를 함께 보내도 서버 안에서는 차례를 기다려요. 코드가 하나씩 보내는 쪽을 항상 먼저 재기 때문에 첫 번째 실행에서 그쪽이 불리했을 수 있지만, 정확한 원인은 확인하지 못했어요. 시간을 비교할 때는 두 번 이상 재야 해요. OLLAMA_NUM_PARALLEL을 늘리면 동시에 처리하지만 메모리도 그만큼 더 써요. 요청을 동시에 처리하는 서버라면 가장 오래 걸린 검사의 시간만큼만 기다려요.")

# =====================================================================================================================
# part 5: 평가하고 고치기
# =====================================================================================================================
EV_ALL = open(os.path.join(HERE, "..", "src", "evaluate_fix.py"), encoding="utf-8").read()
EV = EV_ALL[EV_ALL.index("draft = ask(WRITER, review)"):].rstrip()
o = d.page("ef_code", "5. 평가하고 고치기", "걸린 이유를 붙여 다시 쓰고, 최대 세 번 검사해요")
c = Code(96, 200, 1728, EV, title="evaluate_fix.py", lang="py", fs=20, sid="ef_code")
o.append(c.html())
o.append(c.band(1, c.find("rule_check(draft)"), c.find("rule_check(draft)"), RULE))
o.append(c.tag(1, c.find("rule_check(draft)"), "문장 수와 '~습니다'는 코드로", RULE))
o.append(c.band(2, c.find("judged = Review"), c.find("schema=Review"), AG))
o.append(c.band(3, c.find("if round_no < 3"), c.find("draft = ask(WRITER, f"), USER))
o.append(c.mark(4, c.find("range(1, 4)"), "range(1, 4)", LIM))
o.append(c.band(4, c.find("if not passed"), c.find("사람에게"), LIM))
d.save("ef_code", o, "네 번째 방식은 평가하고 고치기이고, 영어로는 evaluator-optimizer라고 해요. 먼저 답글을 쓰고 반복에 들어가요. 문장 수와 '~습니다'처럼 코드로 확인할 수 있는 규칙은 rule_check에서 먼저 검사해요. 여기를 통과한 답글만 모델에게 보내서 사과와 고칠 점이 모두 있는지 평가하게 해요. 걸리면 지난 답글과 고칠 점을 붙여서 다시 쓰게 해요. 검사는 최대 세 번이고, 그래도 통과하지 못하면 사람에게 넘겨요. 마지막 검사 뒤에 다시 쓴 답글은 검사할 기회가 없으니, round_no가 3보다 작을 때만 다시 써요.", part=("p5", "평가하고 고치기"))

OUT4 = O("165-04")
DRAFTS = [l.split("] ", 1)[1] for l in OUT4.split("\n") if re.match(r"\[\d회\]", l)]
assert len(DRAFTS) == 3 and "사람에게 넘겨요" in OUT4 and all("사과드립니다." in x for x in DRAFTS)
o = d.page("ef_run", "5. 평가하고 고치기", "세 번 모두 코드 검사에 걸려서 사람에게 넘겼어요")
t = Term(96, 200, 1728, [("cmd", "uv run evaluate_fix.py")] + wrap_words(out_rows(OUT4, "ai"), 26, 1728), fs=26, title="터미널", sid="ev_run")
o.append(t.html())
for k in range(3):
    o.append(t.mark(1 + k, t.find(f"[{k + 1}회]"), "사과드립니다.", ERR))
    i_fix = t.find("고칠 점:", k)
    o.append(t.mark(1 + k, i_fix, "고칠 점:", RULE))
o.append(t.mark(4, t.find("사람에게"), "사람에게 넘겨요.", LIM))
o.append(caption(200 + t.h + 46, "3회에는 문장 수를 맞췄지만 '사과드립니다'가 남아서 걸렸어요.", 4))
d.save("ef_run", o, "1회 답글은 세 문장이고 모두 '니다'로 끝나서 두 가지 이유로 걸렸어요. 고칠 점을 붙여 다시 쓰게 했더니 2회는 첫 문장을 뺀 나머지가 해요체로 바뀌었지만 여전히 세 문장이에요. 3회에는 두 문장으로 줄었는데 '사과드립니다'가 그대로 남았어요. 세 번 모두 통과하지 못해서 마지막 줄처럼 사람에게 넘겼어요. 여러분 컴퓨터에서는 2회나 3회에 통과할 수도 있어요. 통과하지 못했다고 코드가 틀린 것은 아니에요. 정한 횟수에서 멈추고 사람에게 넘기도록 만든 프로그램이에요.")

o = d.page("ef_miss", "5. 평가하고 고치기", "문장 수는 줄었지만 '사과드립니다'는 그대로예요")
yy = 200
for k, x in enumerate(DRAFTS):
    ss = [s_ + "." for s_ in x.split(".") if s_.strip()]
    bad = [s_ for s_ in ss if s_.strip(" .").endswith("니다")]
    hh = (210, 170, 130)[k]
    txt = "".join(f'<span style="background:rgba(163,49,49,.22);color:{ERR}">{e(s_)}</span>' if s_ in bad else e(s_) for s_ in ss)
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:96px;top:{yy}px;width:1728px;height:{hh}px;box-sizing:border-box;padding:0 36px;border-radius:16px;background:#FFFFFF;border:3px solid {LINE};display:flex;flex-direction:column;justify-content:center;gap:8px">'
             + p(f"font-size:24px;font-weight:700;color:{RULE}", f"{k + 1}회 · {len(ss)}문장 · '니다'로 끝난 문장 {len(bad)}개")
             + p(f"font-size:28px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", txt) + '</div>')
    yy += hh + 24
o.append(note(96, yy + 20, 1728, "\"진심으로 양해드립니다\"는 잘못 쓴 말인데, 말끝만 보는 코드는 찾지 못해요.", INK, 30, rise(4)))
o.append(caption(yy + 90, "고칠 점에 걸린 문장을 그대로 적으니, 2회에 '니다'가 모두 사라졌어요(실습 4).", 5))
d.save("ef_miss", o, "빨갛게 칠한 문장을 보세요. 니다로 끝난 문장이 세 개에서 한 개로 줄었는데, '사과드립니다'는 끝까지 남았어요. 고칠 점에 '~습니다'가 있다고만 적혀 있어서 어느 문장을 고쳐야 하는지 분명하지 않아요. 걸린 문장을 그대로 적으면 2회에 니다가 모두 사라져요. 다만 그때도 모델 평가에 걸려서 통과하지는 못했어요. 실습 4번에서 그 과정을 봐요. 1회의 '진심으로 양해드립니다'는 사과한다는 말을 잘못 쓴 문장인데, 말끝만 보는 코드로는 찾지 못해요. 이런 문장은 모델에게 평가를 맡겨야 해요. 그런데 모델 평가도 틀려요. 사과와 고칠 점이 모두 있는 답글을 따로 평가하게 했더니 그것도 걸렸어요. 그래서 평가 결과 가운데 몇 개는 사람이 직접 확인해야 해요.")

o = d.page("ef_limit", "5. 평가하고 고치기", "반복에는 끝내는 횟수를 정해요")
LP = [("쓰기", AG, "ask(WRITER, …)", 96), ("코드 검사", RULE, "rule_check()", 576), ("모델 평가", AG, "ask(…, schema=Review)", 1056)]
for k, (h_, cc, s_, x) in enumerate(LP):
    o.append(nbox(x, 300, 400, 150, h_, cc, s_, order=1, fs=34, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 408, 375, x + 472, 375, GRAY, 1, 5, 16))
o.append(arrow(1464, 375, 1600, 375, RES, 1, 5, 16))
o.append(nbox(1608, 300, 216, 150, "통과", RES, order=1, fs=34, mono=False))
o.append(curve("M1256,458 C1256,600 296,600 296,466", USER, 2, dash=True, head=(296, 466, -90)))
o.append(label(776, 560, "고칠 점을 붙여 다시 쓰기", USER, 2, size=26, mono=False))
for k in range(3):
    o.append(badge(1000 + k * 76, 640, k + 1, LIM, 3, 56))
o.append(tag(1236, 670, "세 번 걸리면", LIM, 3, 28, lead=False))
o.append(arrow(1410, 670, 1472, 670, LIM, 3, 5, 16))
o.append(nbox(1480, 610, 344, 120, "사람에게", LIM, order=3, fs=34, mono=False))
o.append(strip(96, 790, 1728, 130, "17쪽에서 모델을 호출한 횟수", "쓰기 3번, 모델 평가 0번. 세 번 모두 모델 평가까지 가면 6번이에요", LIM, 4, fs=30))
d.save("ef_limit", o, "앞의 반복문을 그림으로 옮겼어요. 답글을 쓰고, 코드로 검사하고, 통과하면 모델이 평가해요. 어느 쪽에서든 걸리면 고칠 점을 붙여 다시 써요. 앞에서 본 결과는 세 번 모두 코드 검사에서 걸렸으니 모델은 답글 쓰기에만 세 번 호출했어요. 코드 검사를 앞에 두면 평가하는 호출을 아낄 수 있어요. 코드 검사를 매번 통과하고 모델 평가에서 걸린다면 최대 여섯 번이에요. 횟수를 정하지 않으면 통과할 때까지 요금이 계속 나가요. 같은 이유로 계속 걸릴 때는 횟수를 늘리기 전에 프롬프트를 고쳐요. 회사에서는 넘긴 답글을 대기 목록에 저장하고 담당자에게 알림도 보내요.")

# =====================================================================================================================
# part 6: 선택 기준
# =====================================================================================================================
o = d.page("choose", "6. 선택 기준", "네 가지 질문으로 방식을 골라요")
rows_ = [["단계와 순서를 미리 적을 수 있나요?", "워크플로"],
         ["빠뜨리면 안 되는 검사나 승인이 있나요?", "워크플로에 그 단계를 고정해요"],
         ["무엇을 몇 번 찾아봐야 할지 입력마다 다른가요?", "에이전트"],
         ["틀렸을 때 손해가 큰가요?", "워크플로로 시작하고,<br>에이전트를 쓰더라도 한도와 승인을 둬요"]]
o.append(table(96, 220, 1728, [("질문", 860), ("\"예\"일 때", 868)], rows_, fs=32, rowh=130,
               colors={(0, 1): RULE, (1, 1): RULE, (2, 1): AG, (3, 1): LIM}, attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rows_, 130) + 50, "셋째 질문에만 \"예\"라고 답한 일이 에이전트에 맞아요.", 2))
d.save("choose", o, "새로 맡은 일을 어떤 방식으로 만들지 정할 때 이 네 가지를 물어보세요. 리뷰 답글처럼 단계와 순서를 미리 적을 수 있으면 워크플로로 만들어요. 환불 승인처럼 빠뜨리면 안 되는 단계가 있으면 그 단계를 코드에 고정해요. LangChain과 LangGraph 6강의 interrupt로 멈추고 승인을 받을 수도 있어요. 무엇을 몇 번 찾아봐야 할지 입력마다 다르면 에이전트가 맞아요. 마지막으로 틀렸을 때 손해가 큰 일은 워크플로로 시작하고, 에이전트를 쓰게 되더라도 한도와 승인을 둬요. 다음 강의부터 그 한도와 승인을 만드는 방법을 배워요.", part=("p6", "선택 기준"))

o = d.page("graph", "6. 선택 기준", "StateGraph로 옮겨도 순서는 코드가 정해요")
G = {"start": (96, 420, 200, "START", GRAY), "write": (400, 420, 300, "쓰기", AG), "check": (820, 420, 300, "코드 검사", RULE),
     "judge": (1240, 420, 300, "모델 평가", AG), "end": (1624, 420, 200, "END", RES), "human": (1240, 740, 300, "사람에게", LIM)}
for k, (key, (x, y, w, h_, cc)) in enumerate(G.items()):
    o.append(nbox(x, y, w, 130, h_, cc, order=1, fs=32, mono=key in ("start", "end"), attrs=DELAY(k * 70)))
o.append(arrow(304, 485, 392, 485, GRAY, 1, 5, 16))
o.append(arrow(708, 485, 812, 485, GRAY, 1, 5, 16))
o.append(arrow(1128, 485, 1232, 485, RULE, 2, 5, 16, dash=True))
o.append(label(1180, 450, "통과", RULE, 2, size=22, mono=False))
o.append(arrow(1548, 485, 1616, 485, RES, 2, 5, 16, dash=True))
o.append(curve("M970,412 C970,300 620,300 620,412", USER, 2, dash=True, head=(620, 412, 90)))
o.append(label(795, 328, "걸림", USER, 2, size=22, mono=False))
o.append(curve("M1390,412 C1390,170 480,170 480,412", USER, 2, dash=True, head=(480, 412, 90)))
o.append(label(935, 230, "고칠 점", USER, 2, size=22, mono=False))
o.append(arrow(1390, 558, 1390, 732, LIM, 3, 5, 16, dash=True))
o.append(label(1390, 646, "세 번 걸리면", LIM, 3, size=22, mono=False))
o.append(curve("M970,558 C970,720 1080,805 1228,805", LIM, 3, dash=True, head=(1228, 805, 0)))
o.append(note(96, 920, 1728, "점선이 조건부 엣지예요. 몇 번째 검사인지는 상태에 저장해요.", INK, 30, rise(4)))
d.save("graph", o, "오늘 만든 네 가지는 모두 LangChain과 LangGraph 5강의 StateGraph로 옮길 수 있어요. 이 그림은 평가하고 고치기를 옮긴 모양이에요. 쓰기, 코드 검사, 모델 평가가 노드이고, if와 break가 점선으로 그린 조건부 엣지예요. 몇 번째 검사인지는 상태에 저장하고, 갈 곳을 정하는 함수가 그 값을 읽어요. 코드 검사와 모델 평가 어느 쪽에서든 세 번째에 걸리면 사람에게 넘어가요. 그래프로 옮기면 중간에 멈추고 이어 가기와 실행 기록을 쓸 수 있어요. 그래도 갈 곳을 내 코드가 정하니 여전히 워크플로예요. 이 그래프는 그림으로만 옮겼고 실제로 실행하지는 않았어요.")

# =====================================================================================================================
# part 7: 업무에 적용하기
# =====================================================================================================================
o = d.page("x_jobs", "7. 업무에 적용하기", "업무 세 가지에 맞는 방식")
rows_ = [["고객 문의 처리", "나눠 보내기 + 이어 붙이기", "문의 종류가 몇 가지로 정해져 있어요"],
         ["계약서 검토", "동시에 보내기 + 코드 검사", "조항마다 따로 검사하고, 금액과 날짜는 코드로 비교해요"],
         ["코드 리뷰", "에이전트 + 한도", "어떤 파일을 더 열어 볼지 바뀐 코드마다 달라요"]]
o.append(table(96, 220, 1728, [("일", 380), ("방식", 560), ("이유", 788)], rows_, fs=32, rowh=150,
               colors={(0, 1): RULE, (1, 1): RULE, (2, 1): AG}, attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rows_, 150) + 50, "기능 하나에 여러 방식을 함께 써도 돼요. 에이전트는 순서를 적지 못하는 단계에만 써요.", 2))
d.save("x_jobs", o, "앞의 네 가지 질문으로 업무 세 개에 맞는 방식을 골라 봤어요. 고객 문의는 종류가 정해져 있으니 먼저 나누고, 불만처럼 단계가 있는 것은 이어 붙여요. 계약서는 조항마다 검사를 따로 할 수 있어서 동시에 보내고, 금액과 날짜처럼 틀리면 안 되는 값은 모델이 꺼내고 코드가 비교해요. 코드 리뷰는 바뀐 내용에 따라 열어 볼 파일이 달라서 순서를 미리 적기 어려워요. 이런 일은 에이전트에 맡기고 호출 한도와 권한을 정해요. 이 표는 기준을 설명하려고 만든 설계 예시예요.", part=("p7", "업무에 적용하기"))

o = d.page("x_combo", "7. 업무에 적용하기", "네 방식을 이어서 문의를 처리하는 흐름")
CB = [("메시지", USER, None, 96, 230, 300, False), ("분류", AG, "route.py", 400, 300, 300, False), ("불만 → 답글", AG, "chain.py", 780, 340, 300, False),
      ("검사 셋", TOOL, "parallel.py", 96, 340, 620, False), ("고쳐 쓰기", AG, "evaluate_fix.py", 520, 340, 620, False), ("사람 확인", LIM, "게시하기 전", 944, 340, 620, False)]
for k, (h_, cc, s_, x, w, y, mono) in enumerate(CB):
    o.append(nbox(x, y, w, 150, h_, cc, s_, order=1 + (k >= 3), fs=32, mono=mono, attrs=DELAY((k % 3) * 100)))
o.append(arrow(334, 375, 392, 375, GRAY, 1, 5, 16))
o.append(arrow(708, 375, 772, 375, GRAY, 1, 5, 16))
o.append(curve("M950,458 C950,540 266,520 266,612", GRAY, 2, head=(266, 612, 90)))
o.append(arrow(444, 695, 512, 695, GRAY, 2, 5, 16))
o.append(arrow(868, 695, 936, 695, LIM, 2, 5, 16))
o.append(tag(1150, 375, "주문과 기타는 각 담당이 답해요", GRAY, 1, 28, lead=False))
o.append(caption(850, "모델이 지어낸 약속이 공개되지 않게, 게시하기 전에 사람이 확인해요.", 3))
d.save("x_combo", o, "오늘 만든 파일 네 개를 이으면 이런 흐름이 돼요. 메시지를 분류하고, 불만이면 불만을 뽑아 답글을 쓰고, 답글을 세 가지로 동시에 검사하고, 걸리면 고쳐 써요. 마지막에 사람이 확인하고 게시해요. 앞에서 24시간 전에 안내하겠다는 지어낸 약속을 봤기 때문에 이 단계를 넣었어요. 회사에서는 단계마다 제한 시간을 두고, 입력과 답과 걸린 시간을 기록해요. 그래야 답글이 이상하다는 신고가 왔을 때 어느 단계가 틀렸는지 찾아요. 이 그림은 설계 예시이고, 네 파일을 실제로 이어서 실행한 결과는 아니에요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["메시지가 다른 담당에게 가요", "종류의 이름만 적었거나 뜻이 겹쳐요", "종류마다 뜻과 예를 한 줄씩 적어요"],
           ["검사 이유와 ok 값이 서로 맞지 않아요", "규칙을 두 가지로 읽을 수 있어요", "무엇이 있으면 false인지 적고, 낱말은 코드로도 검사해요"],
           ["동시에 보냈는데 시간이 줄지 않아요", "모델 서버가 요청을 하나씩 처리해요", "OLLAMA_NUM_PARALLEL과 메모리를 확인해요"],
           ["다시 써도 같은 이유로 걸려요", "고칠 점에 어느 문장인지 없어요", "걸린 문장을 그대로 적고, 평가 기준도 맞춰요"],
           ["답글에 없던 약속이 생겨요", "모델이 내용을 지어냈어요", "게시하기 전에 검사하고 사람이 확인해요"]], fs=28, rowh=124, notes=
          "오늘 본 문제는 모두 오류 메시지 없이 프로그램이 끝까지 실행됐는데 답이 이상한 경우였어요. 그래서 오류 메시지 대신 증상을 적어 뒀어요. 첫 줄은 분류, 둘째 줄은 무료 배송을 통과시킨 약속 검사, 셋째 줄은 시간을 잰 결과, 넷째 줄은 세 번 모두 걸린 답글이에요. 마지막 줄은 첫 번째 예제에서 본 24시간 전 안내예요. 단계가 나뉘어 있으니 단계별 출력을 보면 어디를 고쳐야 할지 찾을 수 있어요.")
d.recap([("단계가 정해진 일", "이어 붙이기", 'if complaint.strip() == "없음": …', AG),
         ("종류마다 답이 다른 일", "나눠 보내기", "ask(HANDLERS[route.kind], message)", AG),
         ("서로 기다릴 필요 없는 검사", "동시에 보내기", "await asyncio.gather(*[check(…) for …])", TOOL),
         ("기준에 맞을 때까지 고칠 글", "평가하고 고치기", "for round_no in range(1, 4): … break", LIM),
         ("몇 번 찾아볼지 모르는 일", "에이전트", "도구 호출 반복 + 한도", AG)],
        "코딩 에이전트 Claude Code를 내 컴퓨터의 모델로 실행하고, CLAUDE.md에 규칙을 적어요.",
        "오늘 만든 방식을 언제 쓰는지 다시 볼게요. 단계가 정해져 있으면 이어 붙이고, 종류마다 답이 다르면 나눠 보내요. 서로 기다릴 필요가 없는 검사는 동시에 보내고, 기준에 맞게 고쳐야 하는 글은 횟수를 정해 평가하고 고쳐요. 무엇을 몇 번 찾아볼지 모르는 일에만 에이전트를 쓰고 한도를 정해요. 다음 강의에서는 코딩 에이전트인 Claude Code를 내 컴퓨터의 모델로 실행하고, 규칙 파일로 일하는 방식을 정해 볼게요.")
d.cheatsheet("워크플로 네 가지와 고르는 기준",
             ("방식", RULE, [("이어 붙이기", "앞 단계의 답을 다음 입력으로, 사이에 if"), ("나눠 보내기", "종류를 나누고 담당 프롬프트로"), ("동시에 보내기", "서로 기다리지 않는 검사를 함께"),
                            ("평가하고 고치기", "검사하고 다시 쓰기, 횟수 제한"), ("에이전트", "다음 단계를 모델이 정해요"), ("시도하는 순서", "프롬프트 한 번, 워크플로, 에이전트")]),
             ("코드", AG, [("ask(system, user)", "모델을 한 번 호출하기"), ("schema=Route", "정해진 모양의 JSON으로 받기"), ("Literal[...]", "답을 몇 가지로 제한하기"),
                          ("asyncio.gather(*[…])", "여러 작업을 함께 시작하기"), ("range(1, 4)", "최대 세 번 반복하기"), ('"무료" in reply', "낱말은 코드로 검사하기")]),
             "왼쪽은 오늘 만든 네 방식과 시도하는 순서이고, 오른쪽은 그때 쓴 코드예요. 일을 맡았을 때 왼쪽 마지막 줄의 순서대로 시도해 보세요. 프롬프트 한 번으로 충분하면 나머지는 만들지 않아도 돼요. 오른쪽 코드는 모두 src 폴더에 있어요.", kw=(300, 340))

PARTS = [("Lightbulb", USER, "워크플로와 에이전트", "agent_loop", "ask"), ("Link", AG, "이어 붙이기", "chain_code", "chain_gate"), ("Search", AG, "나눠 보내기", "route_code", "route_vague"),
         ("Activity", TOOL, "동시에 보내기", "par_code", "par_time"), ("Settings", LIM, "평가하고 고치기", "ef_code", "ef_limit"), ("Tool", RULE, "선택 기준", "choose", "graph"),
         ("Star", RES, "업무에 적용하기", "x_jobs", "x_combo")]
WANT = ["cover", "toc", "agent_loop", "compare", "ladder", "ask", "chain_code", "chain_run", "chain_gate", "route_code", "route_run", "route_vague",
        "par_code", "par_run", "par_time", "ef_code", "ef_run", "ef_miss", "ef_limit", "choose", "graph", "x_jobs", "x_combo", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 워크플로와 에이전트를 비교하고, 모든 예제에서 쓸 ask 함수를 봐요. 2파트부터 5파트까지는 리뷰 답글과 고객 문의를 처리하는 워크플로를 하나씩 만들어요. 6파트에서는 어떤 일에 어느 방식을 쓸지 고르고, 7파트에서는 실제 업무에 적용해요.")
