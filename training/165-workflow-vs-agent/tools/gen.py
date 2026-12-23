"""Generates every slide of "워크플로와 에이전트" (AI 에이전트와 하네스 1강) and slides/deck.json.

Story: the agents of the last two subjects let the model pick the next step. Most real LLM features don't need that:
when the steps are known, code fixes the order and calls the model once a step. Part 1 sets the two side by side and
the ladder (one prompt, a workflow, an agent) and shows ask(), the one function every example calls. Parts 2 to 5 run
the four workflows on one cafe (chain, route, parallel, evaluate and fix), each with what it caught and what slipped:
the vague router that sent a dog question to orders, the small model that passed a free drink, the grader that passed
a reply with no apology. Part 6 is the choice and the move to a LangGraph graph, part 7 three jobs and one pipeline.

Every terminal line is real: tools/gen_responses.py (165-01..04) ran src/*.py with Ollama 0.40.25, the ollama package
0.6.5 and qwen3:4b-instruct-2507-q4_K_M (temperature 0, seed 7). The vague router's answer, the second timing run
(19.5 s and 17.0 s) and the writer prompt without 해요체 come from the README's notes on the same day's runs.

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
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "워크플로와 에이전트", subject="AI 에이전트와 하네스", n=1)
O = lambda k: read_out(HERE, k)  # noqa: E731
USER, AG, TOOL, RULE, LIM, RES, ERR = OR, TEAL, PUR, BL, MAG, GR, RED
RUNN = " 출력은 Ollama 0.40.25, ollama 패키지 0.6.5, qwen3:4b-instruct-2507-q4_K_M에 temperature 0, seed 7로 실제로 받은 결과예요. 컴퓨터가 다르면 답 글자는 조금 달라요."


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
art.append(p(f"position:absolute;left:1210px;top:712px;font-size:24px;color:#BFC6D4;white-space:nowrap", "몇 번 돌지 모델이 정해요", fade(3)))
d.cover(["워크플로와", "에이전트"], ["순서를 코드가 정할지,", "모델이 정할지 골라요"], art,
        "오늘부터 AI 에이전트와 하네스 과목이에요. 앞의 두 과목에서 만든 에이전트는 모델이 다음에 할 일을 스스로 골랐어요. 그런데 현업의 LLM 기능은 대부분 그렇게까지 할 필요가 없어요. 오른쪽 위처럼 내 코드가 순서를 정하고 단계마다 모델을 한 번씩 부르는 모양을 워크플로라고 해요. 아래처럼 모델이 도구를 몇 번 부를지 스스로 정하는 게 에이전트예요. 오늘은 워크플로 네 가지를 프레임워크 없이 파이썬으로 짜 보고, 언제 에이전트를 쓰는지 기준을 정해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("agent_loop", "1. 들어가기", "에이전트는 다음에 할 일을 모델이 골라요")
o.append(p(f"position:absolute;left:96px;top:226px;font-size:28px;font-weight:900;color:{AG}", "에이전트", fade(1)))
o.append(nbox(96, 300, 240, 130, "질문", USER, "라떼 재고 있어요?", order=1, fs=30, mono=False))
o.append(arrow(344, 365, 412, 365, GRAY, 1, 4, 14))
o.append(nbox(420, 300, 300, 130, "모델", AG, "다음 할 일 고르기", order=1, fs=30, mono=False))
o.append(arrow(728, 365, 892, 365, TOOL, 1, 4, 14))
o.append(nbox(900, 300, 300, 130, "도구", TOOL, "찾기, 계산", order=1, fs=30, mono=False))
o.append(nbox(1460, 300, 260, 130, "답", RES, order=1, fs=30, mono=False))
o.append(curve("M1050,438 C1050,520 570,520 570,446", AG, 2, dash=True, head=(570, 446, -90)))
o.append(label(810, 500, "또 부를지 모델이 정해요", AG, 2, size=24, mono=False))
o.append(curve("M720,318 C900,230 1300,230 1452,330", RES, 2, head=(1452, 330, 35)))
o.append(label(1310, 276, "다 됐으면", RES, 2, size=24, mono=False))
o.append(p(f"position:absolute;left:96px;top:596px;font-size:28px;font-weight:900;color:{RULE}", "워크플로 (오늘)", fade(3)))
WF = [("리뷰", USER, None, 96, 220, False), ("ask()", AG, "불만 뽑기", 380, 280, True), ("if", RULE, "불만이 있나", 724, 240, True),
      ("ask()", AG, "답글 쓰기", 1028, 280, True), ("답글", RES, None, 1372, 220, False)]
for k, (h_, c, s_, x, w, mono) in enumerate(WF):
    o.append(nbox(x, 670, w, 130, h_, c, s_, order=3, fs=30, mono=mono, attrs=DELAY(k * 90)))
    if k < len(WF) - 1:
        o.append(arrow(x + w + 8, 735, WF[k + 1][3] - 8, 735, GRAY, 3, 4, 14))
o.append(caption(860, "위는 모델을 몇 번 부를지 실행해 봐야 알고, 아래는 코드를 읽으면 알아요.", 4))
d.save("agent_loop", o, "도구 호출과 MCP 1강에서 만든 반복을 떠올려 봐요. 모델이 질문을 보고 도구를 부를지 고르고, 도구 결과를 보고 또 부를지, 이제 답할지를 다시 골랐어요. 몇 바퀴 돌지는 모델이 정해요. 이게 에이전트예요. 아래는 오늘 처음 볼 워크플로예요. 리뷰에서 불만을 뽑는 데 한 번, 답글을 쓰는 데 한 번 모델을 불러요. 순서와 횟수가 코드에 적혀 있어요. 위 그림의 재고 질문은 모양을 보여 주려고 그린 예시예요.", part=("p1", "들어가기"))

o = d.page("compare", "1. 들어가기", "워크플로는 코드가, 에이전트는 모델이 순서를 정해요")
rows_ = [["다음 할 일을 정하는 쪽", "내 코드", "모델"],
         ["모델 호출 횟수", "정해져 있어요", "그때그때 달라요"],
         ["비용과 시간", "미리 알 수 있어요", "넘칠 수 있어서 한도가 필요해요<br>(LangChain과 LangGraph 4강)"],
         ["잘 맞는 일", "단계가 정해진 업무, 꼭 거쳐야 할 검사가 있는 일", "무엇을 몇 번 찾아봐야 할지 미리 모르는 일"],
         ["고장 났을 때", "어느 단계인지 바로 보여요", "실행 기록을 따라가야 해요<br>(LangChain과 LangGraph 7강)"]]
o.append(table(96, 210, 1728, [("", 400), ("워크플로", 620), ("에이전트", 708)], rows_, fs=28, rowh=116,
               colors={(0, 1): RULE, (0, 2): AG, (2, 2): LIM}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 116) + 44, "어느 쪽이 더 좋은 게 아니에요. 일에 따라 골라요.", 2))
d.save("compare", o, "둘을 표 한 장으로 나란히 놓았어요. 가장 큰 차이는 첫 줄이에요. 다음에 할 일을 내 코드가 정하면 워크플로, 모델이 정하면 에이전트예요. 그래서 워크플로는 모델을 몇 번 부를지 정해져 있고, 시간과 비용을 미리 계산할 수 있어요. 에이전트는 같은 질문에도 도구를 두 번 부를 때와 다섯 번 부를 때가 있어서, LangChain과 LangGraph 4강에서처럼 한도를 걸어야 해요. 고장이 나도 워크플로는 어느 단계에서 틀렸는지 바로 보이는데, 에이전트는 7강처럼 실행 기록을 따라가야 해요. 대신 무엇을 몇 번 찾아봐야 할지 미리 모르는 일은 에이전트만 할 수 있어요.")

o = d.page("ladder", "1. 들어가기", "프롬프트 한 번으로 되면 거기서 멈춰요")
STEPS = [("프롬프트 한 번", GRAY, "ask() 한 줄", 96, 660), ("워크플로", RULE, "단계를 코드로 나눠요", 700, 480), ("에이전트", AG, "순서를 미리 못 정할 때", 1304, 300)]
for k, (h_, c, s_, x, y) in enumerate(STEPS):
    o.append(nbox(x, y, 480, 170, h_, c, s_, order=1 + k, fs=40, mono=False))
    if k < 2:
        nx, ny = STEPS[k + 1][3], STEPS[k + 1][4]
        o.append(arrow(x + 488, y + 85, nx - 8, ny + 85, STEPS[k + 1][1], 2 + k, 5, 18))
        o.append(label(x + 480, y - 40, "안 되면", STEPS[k + 1][1], 2 + k, size=26, mono=False))
o.append(caption(880, "위로 갈수록 모델 호출이 늘고, 시간과 비용을 미리 알기 어려워져요.", 4))
d.save("ladder", o, "무엇을 만들든 가장 단순한 쪽에서 시작해요. 프롬프트 한 번으로 원하는 답이 나오면 거기서 끝내요. 한 번에 시키니 답이 흐트러지거나 꼭 거쳐야 할 검사가 있으면, 단계를 나눠 워크플로로 만들어요. 그래도 입력마다 순서가 달라서 미리 적을 수 없을 때 에이전트를 써요. 계단을 올라갈수록 할 수 있는 일은 늘지만 모델 호출이 많아지고, 몇 번일지 미리 알기 어려워져요. 오늘은 가운데 계단, 워크플로를 네 가지 모양으로 짜 봐요.")

LLM = open(os.path.join(HERE, "..", "src", "llm.py"), encoding="utf-8").read()
o = d.page("ask", "1. 들어가기", "오늘 예제는 모두 ask() 하나로 모델을 불러요")
c = Code(96, 200, 1728, LLM, title="llm.py", lang="py", fs=24, sid="ask")
o.append(c.html())
o.append(c.mark(1, c.find("OPTIONS ="), '"temperature": 0, "seed": 7', LIM))
o.append(c.tag(1, c.find("OPTIONS ="), "같은 입력에 같은 답 (LLM API와 프롬프팅 1강)", LIM))
o.append(c.mark(2, c.find("format="), "format=schema.model_json_schema()", AG))
o.append(c.tag(2, c.find("format="), "schema를 주면 JSON으로", AG))
o.append(caption(200 + c.h + 40, "system에 할 일, user에 글을 넣으면 답 글자를 돌려줘요.", 3))
d.save("ask", o, "이 강의 폴더의 src/llm.py예요. ask 함수에 system과 user를 넘기면 모델에 한 번 묻고 답 글자만 돌려줘요. LLM API와 프롬프팅 2강과 3강에서 쓴 ollama.chat 그대로예요. OPTIONS에 temperature 0과 seed 7을 줘서 같은 입력에는 같은 답이 나와요. 그래야 단계를 바꿨을 때 달라진 게 단계 때문인지 알 수 있어요. schema를 넘기면 5강에서 배운 format으로 정해진 모양의 JSON을 받아요. 분류와 검사 결과를 받을 때 써요. 오늘 짜는 워크플로는 모두 이 함수를 여러 번 부르는 평범한 파이썬 코드예요.")

# =====================================================================================================================
# part 2: 이어 붙이기
# =====================================================================================================================
CHAIN = open(os.path.join(HERE, "..", "src", "chain.py"), encoding="utf-8").read().split("\n", 2)[2]
o = d.page("chain_code", "2. 이어 붙이기", "앞 단계의 출력을 다음 단계의 입력으로 넘겨요")
c = Code(96, 200, 1728, CHAIN, title="chain.py", lang="py", fs=22, sid="chain_code")
o.append(c.html())
o.append(c.band(1, c.find("# 1단계"), c.find('print("1단계'), AG))
o.append(c.band(2, c.find("# 중간 검사"), c.find("else:"), RULE))
o.append(c.tag(2, c.find("if complaint"), "코드가 정한 갈림길", RULE))
o.append(c.band(3, c.find("# 2단계"), c.find('print("2단계'), AG))
o.append(c.mark(3, c.find("f\"손님의 불만"), "{complaint}", USER))
o.append(why("한 번에 \"불만을 찾아 답글을 써\"라고 하면 칭찬까지 섞인 답글이 나오기 쉬워요", 4))
d.save("chain_code", o, "첫 번째 모양은 이어 붙이기예요. 1단계는 리뷰에서 불만만 한 줄로 뽑아요. 불만이 없으면 없음이라고만 쓰게 했어요. 가운데 if가 1단계의 답을 보고 2단계로 갈지 정해요. 2단계는 리뷰 전체가 아니라 1단계가 뽑은 불만 한 줄만 받아서 사장님 답글을 써요. 칠한 부분처럼 앞 단계의 출력 complaint가 다음 단계의 입력이 돼요. 2단계 프롬프트에는 예시 답글을 한 줄 넣었어요. LLM API와 프롬프팅 4강에서 본 예시를 넣은 프롬프트예요. 리뷰 줄은 위에 있고, 화면에서는 import 줄을 뺐어요.", part=("p2", "이어 붙이기"))

REVIEW = "토요일 오후에 갔는데 자리가 하나도 없어서 30분을 서서 기다렸어요. 라떼는 맛있었어요."
o = d.page("chain_run", "2. 이어 붙이기", "2단계는 불만 한 줄만 받아서 칭찬을 섞지 않아요")
t = Term(96, 200, 1728, [("cmd", "uv run chain.py")] + out_rows(O("165-01"), "ai"), fs=28, title="터미널", sid="chain_run")
o.append(t.html())
sy = 200 + t.h + 44
cut_ = REVIEW.index("라떼")
o.append(strip(96, sy, 1728, 120, "1단계가 받은 글 (리뷰 전체)", e(REVIEW[:cut_]) + f'<span{MARK(2)} style="color:{GRAY};text-decoration:line-through">{e(REVIEW[cut_:])}</span>', USER, 1))
o.append(strip(96, sy + 150, 1728, 120, "2단계가 받은 글", e("손님의 불만: " + O("165-01").split("\n")[0].split(": ", 1)[1]), AG, 2))
o.append(t.mark(3, t.find("2단계"), "죄송해요.", RES))
o.append(caption(sy + 320, "2단계는 라떼 이야기를 받은 적이 없어서, 답글이 불만에만 답해요.", 3))
d.save("chain_run", o, "실행하면 1단계가 '자리가 하나도 없어서 30분을 서서 기다렸어요'만 뽑았어요. 리뷰 끝의 '라떼는 맛있었어요'는 빠졌어요. 2단계는 그 한 줄만 받아서 사과와 고칠 점 두 문장을 썼어요. 2단계는 라떼 이야기를 받은 적이 없으니 칭찬에 고마워하는 말이 섞일 수가 없어요. 한 단계가 받는 글이 짧을수록 답이 짧고 정확해져요. 2단계 답글이 두 줄로 나온 것은 모델이 문장 사이에 줄을 바꿔서예요." + RUNN)

o = d.page("chain_gate", "2. 이어 붙이기", "사이의 if가 없는 불만에 사과하는 일을 막아요")
GT = [("리뷰", USER, None, 96, 200, False), ("ask()", AG, "불만 뽑기", 396, 280, True), ("if", RULE, "== \"없음\"", 776, 240, True),
      ("ask()", AG, "답글 쓰기", 1244, 280, True), ("답글", RES, None, 1624, 200, False)]
for k, (h_, cc, s_, x, w, mono) in enumerate(GT):
    o.append(nbox(x, 330, w, 150, h_, cc, s_, order=1, fs=34, mono=mono, attrs=DELAY(k * 90)))
    if k < len(GT) - 1:
        o.append(arrow(x + w + 8, 405, GT[k + 1][3] - 8, 405, GRAY, 1, 5, 16))
o.append(label(1130, 370, "불만 있음", AG, 1, size=22, mono=False))
o.append(arrow(896, 490, 896, 652, RULE, 2, 5, 18))
o.append(label(896, 570, "불만 없음", RULE, 2, size=24, mono=False))
o.append(nbox(736, 660, 320, 130, "여기서 멈춰요", GRAY, "답글 호출 안 함", order=2, fs=30, mono=False))
o.append(badge(1760, 250, "2", AG, 3, 64))
o.append(tag(1624, 282, "모델 호출", AG, 3, 26, lead=False))
o.append(badge(1080, 693, "1", GRAY, 3, 64))
o.append(caption(870, "모델을 몇 번 부를지 코드에 적혀 있어요. 불만이 있으면 2번, 없으면 1번이에요.", 4))
d.save("chain_gate", o, "같은 코드를 그림으로 그렸어요. 두 단계 사이의 if가 워크플로의 장점이에요. 칭찬만 있는 리뷰가 오면 1단계가 없음이라고 쓰고, if가 거기서 멈춰요. 둘째 호출을 하지 않으니 비용이 줄고, 칭찬 리뷰에 '불편을 드려 죄송해요'라고 엉뚱하게 사과하는 일도 막아요. 그리고 호출 횟수가 코드에 그대로 보여요. 불만이 있으면 2번, 없으면 1번이에요. 에이전트였다면 실행해 봐야 알았을 거예요. 불만 없음 갈래는 코드를 그림으로 옮긴 것이고, 오늘 실행에서는 이 리뷰에 불만이 있어서 2번 불렀어요.")

# =====================================================================================================================
# part 3: 나눠 보내기
# =====================================================================================================================
ROUTE = open(os.path.join(HERE, "..", "src", "route.py"), encoding="utf-8").read()
ROUTE = ROUTE[ROUTE.index("class Route"):].replace("\n\n\n", "\n\n")
ROUTE = "\n".join(l if "예:" not in l else l[:l.index("예:") + 2] + ' …",' for l in ROUTE.rstrip().split("\n")[:-2])
o = d.page("route_code", "3. 나눠 보내기", "먼저 종류를 나누고, 종류마다 다른 프롬프트로 보내요")
c = Code(96, 200, 1728, ROUTE, title="route.py", lang="py", fs=22, sid="route_code")
o.append(c.html())
o.append(c.mark(1, c.find("Literal"), 'Literal["주문", "불만", "기타"]', AG))
o.append(c.tag(1, c.find("Literal"), "모델 답이 이 셋 중 하나로 정해져요", AG))
o.append(c.band(2, c.find("- 주문"), c.find("- 기타"), RULE))
o.append(c.tag(2, c.find("- 불만"), "종류마다 뜻을 한 줄씩", RULE))
o.append(c.band(3, c.find("route = Route"), c.find("reply = ask"), AG))
o.append(why("분류를 따로 하면 담당 프롬프트마다 자기 일 하나만 적으면 돼요", 4))
d.save("route_code", o, "두 번째 모양은 나눠 보내기예요. 손님 메시지를 먼저 주문, 불만, 기타로 나누고, 종류마다 다른 담당 프롬프트로 보내요. Route 스키마의 kind를 Literal로 적어서 모델 답이 이 세 낱말 중 하나로만 나와요. ROUTER 프롬프트에는 종류마다 뜻을 한 줄씩 적었어요. 이 줄이 왜 필요한지는 두 장 뒤에 봐요. 맨 아래 두 줄이 워크플로예요. 첫 호출로 종류를 받고, HANDLERS 사전에서 그 종류의 프롬프트를 꺼내 둘째 호출을 해요. 불만 담당의 예시 문장과 메시지 목록의 줄 일부는 화면에서 줄였어요.", part=("p3", "나눠 보내기"))

o = d.page("route_run", "3. 나눠 보내기", "세 메시지가 저마다 맞는 담당에게 갔어요")
t = Term(96, 200, 1728, [("cmd", "uv run route.py")] + out_rows(O("165-02"), "ai"), fs=42, title="터미널", sid="route_run")
o.append(t.html())
for k, w in enumerate(("[주문]", "[불만]", "[기타]")):
    o.append(t.mark(1, t.find(w), w, AG))
o.append(t.ring(2, t.find("강아지 데리고 가도 돼요!"), "가도 돼요!", ERR))
o.append(t.tag(2, t.find("강아지 데리고 가도 돼요!"), "매뉴얼에 없는 허락이에요", ERR))
o.append(caption(200 + t.h + 50, "기타 담당은 전화로 문의해 달라고만 해야 하는데, 허락을 지어냈어요. 이런 질문은 매뉴얼을 찾는 담당(RAG)으로 보내요.", 3))
d.save("route_run", o, "세 메시지가 모두 맞는 담당에게 갔어요. 주문은 메뉴와 잔 수를 다시 확인했고, 불만은 사과하고 담당자가 연락한다고 했어요. 그런데 기타 담당의 답을 보세요. 기타 담당 프롬프트는 매장 전화번호로 문의해 달라고만 하라고 적었는데, 앞에 '강아지 데리고 가도 돼요!'를 덧붙였어요. 매뉴얼에 없는 허락을 지어낸 거예요. 이런 질문은 RAG 과목에서 만든 것처럼 매뉴얼을 찾아 답하는 담당으로 보내는 게 맞아요. 나눠 보내기의 좋은 점이 여기서 보여요. 담당 하나만 바꾸면 되니까요." + RUNN)

o = d.page("route_vague", "3. 나눠 보내기", "종류 이름만 주면 강아지 질문이 주문으로 가요")
o.append(strip(96, 200, 1728, 110, "같은 손님 메시지", e("강아지 데리고 가도 돼요?"), USER, 0, fs=32))
cl = Code(96, 350, 840, "주문, 불만, 기타 중 하나로 나눠요.", title="처음 분류 프롬프트", lang="txt", fs=24, sid="route_vague")
ROUTER_TXT = ROUTE[ROUTE.index('"""') + 3:ROUTE.index('"""', ROUTE.index('"""') + 3)]
cr = Code(984, 350, 840, ROUTER_TXT, title="지금 분류 프롬프트", lang="txt", fs=24, sid="route_vague")
o += [f'<div{rise(1)}>' + cl.html() + '</div>', f'<div{rise(2)}>' + cr.html() + '</div>']
o.append(cr.band(2, cr.find("- 기타"), cr.find("- 기타"), RULE))
ry = 350 + cr.h + 40
o.append(chip(96, ry, "[주문]", ERR, rise(1), fs=28))
b1, h1 = bubble(96, ry + 70, 840, "잔 수는 1잔으로 확인해 주세요", who="주문 담당의 답", color=ERR, order=1, fs=28)
o.append(chip(984, ry, "[기타]", RES, rise(2), fs=28))
b2, h2 = bubble(984, ry + 70, 840, O("165-02").split("\n")[-1].split("→ ", 1)[1], who="안내 담당의 답", color=RES, order=2, fs=28)
o += [b1, b2]
o.append(caption(ry + 70 + max(h1, h2) + 36, "분류가 틀리면 뒤 단계가 아무리 좋아도 엉뚱한 답이 나와요.", 3))
d.save("route_vague", o, "처음에는 분류 프롬프트에 '주문, 불만, 기타 중 하나로 나눠요'만 적었어요. 그랬더니 강아지 질문이 주문으로 갔고, 주문 담당이 '잔 수는 1잔으로 확인해 주세요'라고 답했어요. 질문과 전혀 상관없는 답이에요. 바뀐 건 분류 프롬프트 한 곳이에요. 종류마다 한 줄 뜻을 적고, 기타에는 영업시간, 반려동물, 주차처럼 예를 붙였더니 안내 담당으로 갔어요. 분류가 틀리면 뒤 단계를 아무리 잘 짜도 소용없어요. 그래서 나눠 보내기에서는 분류 프롬프트에 가장 공을 들여요. 왼쪽 결과는 같은 날 실제로 본 답을 README에 적어 둔 것이고, 오른쪽은 지금 코드의 출력이에요." + RUNN)

# =====================================================================================================================
# part 4: 동시에 돌리기
# =====================================================================================================================
PAR = open(os.path.join(HERE, "..", "src", "parallel.py"), encoding="utf-8").read()
PL = PAR.split("\n")
par_code = "\n".join(PL[PL.index("CHECKS = {"):PL.index("CHECKS = {") + 6] + [""] + [l.strip() for l in PL if "# 하나씩" in l or l.strip() == "await check(name, rule)"]
                     + [""] + [l.strip() for l in PL if "asyncio.gather" in l] + [""] + [l.strip() for l in PL if "낱말로 잡을" in l or l.strip().startswith("banned =")])
par_code = par_code.replace("await check(name, rule)", "    await check(name, rule)")
o = d.page("par_code", "4. 동시에 돌리기", "서로 상관없는 검사 셋을 한꺼번에 보내요")
c = Code(96, 200, 1728, par_code, title="parallel.py (main 일부)", lang="py", fs=22, sid="par_code")
o.append(c.html())
o.append(c.lsp(1, c.find("하나씩"), 2))
o.append(c.lsp(2, c.find("asyncio.gather"), 1))
o.append(c.lsp(3, c.find("낱말로 잡을"), 2, RULE))
o.append(lspot_off(4))
o.append(c.mark(3, c.find("banned ="), '["무료", "환불"]', RULE))
o.append(caption(200 + c.h + 40, "asyncio.gather는 넘긴 작업을 한꺼번에 시작하고, 결과는 넘긴 순서대로 돌려줘요.", 4))
o.append(why("하나씩 await하면 둘째 검사는 첫째 답이 올 때까지 출발하지 않아요", 4))
d.save("par_code", o, "세 번째 모양은 동시에 돌리기예요. 사장님이 쓴 답글 하나를 욕설, 개인정보, 약속 세 가지로 검사해요. 세 검사는 서로 결과를 기다릴 필요가 없어요. 위의 for는 하나씩 await해서, 앞 검사가 끝나야 다음 검사가 출발해요. 아래 asyncio.gather는 넘긴 작업을 한꺼번에 시작하고 모두 끝나면 넘긴 순서대로 결과를 돌려줘요. 도구 호출과 MCP 2강에서 본 async와 await 그대로예요. 맨 아래 줄은 모델이 아니라 코드로 하는 낱말 검사예요. 왜 따로 두는지 다음 장에서 봐요. 화면은 main 함수의 일부만 옮겼어요.", part=("p4", "동시에 돌리기"))

o = d.page("par_run", "4. 동시에 돌리기", "모델은 '무료'를 통과시켰고, 낱말 검사가 잡았어요")
o.append(strip(96, 200, 1728, 110, "검사한 답글", e("오래 기다리게 해서 죄송해요. 다음 방문 때 음료를 무료로 드릴게요."), USER, 0, fs=30))
t = Term(96, 340, 1728, [("cmd", "uv run parallel.py")] + wrap_words(out_rows(O("165-03"), "ai"), 24, 1728), fs=24, title="터미널", sid="par_run")
o.append(t.html())
o.append(t.ring(1, t.find("약속: 통과"), "약속: 통과", ERR))
o.append(t.mark(2, t.find("돈이 드는 약속이 아닙니다"), "돈이 드는 약속이 아닙니다.", ERR))
i_code = t.find("코드 검사")
o.append(t.mark(3, i_code, "걸림 ['무료']", RES))
o.append(t.tag(3, i_code, "같은 규칙을 코드로 한 번 더", RULE))
o.append(caption(340 + t.h + 40, "작은 모델의 검사는 놓치는 게 있어요. 낱말이나 숫자로 잡을 수 있는 규칙은 코드로도 걸어요.", 4))
d.save("par_run", o, "검사할 답글은 '다음 방문 때 음료를 무료로 드릴게요'예요. 약속 검사의 규칙은 무료 음료처럼 돈이 드는 약속이 있으면 false였어요. 그런데 모델은 무료 음료가 실제 비용이 아니라며 통과시켰어요. 규칙에 적힌 예를 그대로 놓친 거예요. 맨 아래 코드 검사는 답글에 '무료'라는 낱말이 있는지만 봐서 바로 잡았어요. 작은 모델의 판단은 이렇게 흔들려요. 그래서 낱말이나 숫자로 잡을 수 있는 규칙은 모델 검사와 함께 코드로도 걸어요. 욕설과 개인정보 검사의 까닭이 '~습니다'로 끝나는 건 모델이 쓴 그대로예요." + RUNN)

o = d.page("par_time", "4. 동시에 돌리기", "이 Ollama 서버에서는 한꺼번에 보내도 빨라지지 않았어요")
SC = 55
for k, (head, a_, b_) in enumerate((("이 화면의 실행", 20.2, 20.9), ("같은 날 다른 실행", 19.5, 17.0))):
    y = 220 + k * 250
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:26px;font-weight:700;color:{GRAY}", e(head), fade(1 + k)))
    o.append(bar(360, y + 60, a_ * SC, 52, GRAY, 1 + k, label_="하나씩", value=f"{a_}초", fs=28))
    o.append(bar(360, y + 140, b_ * SC, 52, AG, 1 + k, label_="한꺼번에", value=f"{b_}초", fs=28))
for k, w in enumerate(("욕설", "개인정보", "약속")):
    o.append(chip((96, 232, 416)[k], 788, w, TOOL, rise(3) + DELAY(k * 80), fs=26, mono=False))
o.append(arrow(530, 815, 760, 815, GRAY, 3, 5, 16))
o.append(nbox(770, 750, 440, 130, "Ollama 서버", AG, "한 번에 하나씩 처리해요", order=3, fs=30, mono=False))
o.append(tag(1240, 815, "나머지는 차례를 기다려요", AG, 3, 28))
d.save("par_time", o, "시간도 재 봤어요. 이 화면의 실행에서는 하나씩 20.2초, 한꺼번에 20.9초로 거의 같았어요. 같은 날 다른 실행에서는 19.5초와 17.0초였어요. 수업용 Ollama 서버가 요청을 하나씩 처리하기 때문이에요. 한꺼번에 보내도 서버 앞에서 차례를 기다려요. 클라우드 모델 API는 요청을 동시에 처리해서, 가장 느린 검사 하나만큼만 걸려요. 내 컴퓨터에서 동시에 처리하게 하려면 Ollama 서버의 OLLAMA_NUM_PARALLEL 설정과 메모리가 더 필요해요. 아래 그림은 서버 안의 차례를 보여 주려고 그린 그림이에요." + RUNN)

# =====================================================================================================================
# part 5: 평가하고 고치기
# =====================================================================================================================
EV = open(os.path.join(HERE, "..", "src", "evaluate_fix.py"), encoding="utf-8").read()
EV = EV[EV.index("draft = ask(WRITER, review)"):].rstrip()
o = d.page("ef_code", "5. 평가하고 고치기", "검사하고, 고칠 점을 붙여 다시 쓰게 하고, 세 번에서 멈춰요")
c = Code(96, 200, 1728, EV, title="evaluate_fix.py", lang="py", fs=20, sid="ef_code")
o.append(c.html())
o.append(c.band(1, c.find("rule_check(draft)"), c.find("rule_check(draft)"), RULE))
o.append(c.tag(1, c.find("rule_check(draft)"), "문장 수, '~습니다'는 코드로", RULE))
o.append(c.band(2, c.find("judged = Review"), c.find("schema=Review"), AG))
o.append(c.band(3, c.find("if round_no < 3"), c.find("draft = ask(WRITER, f"), USER))
o.append(c.mark(4, c.find("range(1, 4)"), "range(1, 4)", LIM))
o.append(c.band(4, c.find("if not passed"), c.find("사람에게"), LIM))
d.save("ef_code", o, "네 번째 모양은 평가하고 고치기예요. 먼저 답글을 한 번 써요. 반복 안에서 rule_check가 문장 수와 '~습니다'처럼 코드로 셀 수 있는 규칙을 먼저 봐요. 코드 검사를 넘으면 모델에게 사과와 고칠 점이 다 있는지 평가하게 해요. 둘 중 하나라도 걸리면 지난 답글과 고칠 점을 붙여서 다시 쓰게 해요. range(1, 4)라서 최대 세 번 검사하고, 그래도 통과하지 못하면 사람에게 넘겨요. 셋째 검사 뒤에 쓴 답글은 검사할 차례가 없어서 다시 쓰지 않아요. if round_no < 3이 그 한 번을 아껴요. 모델 호출 수의 최대가 코드에 적혀 있다는 점이 에이전트와 달라요. rule_check 함수와 WRITER 프롬프트는 위쪽에 있어요.", part=("p5", "평가하고 고치기"))

o = d.page("ef_run", "5. 평가하고 고치기", "코드 검사가 '드리겠습니다'를 잡고, 2회에 고쳐졌어요")
t = Term(96, 200, 1728, [("cmd", "uv run evaluate_fix.py")] + out_rows(O("165-04"), "ai"), fs=30, title="터미널", sid="ev_run")
o.append(t.html())
o.append(t.mark(1, t.find("드리겠습니다"), "드리겠습니다.", ERR))
o.append(t.mark(2, t.find("고칠 점"), "모든 문장을 '~해요'로 끝내요.", RULE))
o.append(t.mark(3, t.find("드릴게요"), "드릴게요.", RES))
o.append(t.mark(3, t.find("  통과"), "통과", RES))
cy = 200 + t.h + 60
o.append(chip(96, cy, "만들어 드리겠습니다.", ERR, rise(4), fs=34, mono=False))
o.append(arrow(456, cy + 33, 600, cy + 33, GRAY, 4, 5, 16))
o.append(chip(620, cy, "만들어 드릴게요.", RES, rise(4) + DELAY(150), fs=34, mono=False))
o.append(caption(cy + 120, "고칠 점이 구체적이라서, 다시 쓴 답글은 그 낱말 하나만 바뀌었어요.", 4))
d.save("ef_run", o, "1회 답글은 마지막이 '드리겠습니다'로 끝났어요. 모델 평가까지 가기 전에 코드 검사가 잡았어요. 고칠 점은 '모든 문장을 ~해요로 끝내요'처럼 무엇을 어떻게 고칠지 구체적으로 적었어요. 그 고칠 점을 붙여 다시 쓰게 했더니 2회 답글은 '드릴게요'로 바뀌었고, 코드 검사와 모델 평가를 모두 넘어 통과했어요. 나머지 글자는 1회와 똑같아요. temperature가 0이라 바뀐 지시가 있는 곳만 바뀌었어요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 세 번 모두 세 문장에 '감사드립니다'가 남아서, 통과하지 못하고 사람에게 넘어갔어요. 화면이 그렇게 끝나도 코드는 맞게 돈 거예요." + RUNN)

PASSED = O("165-04").split("\n")[2].split("] ", 1)[1]
k0 = PASSED.index("정말 마음에 와닿아요")
o = d.page("ef_miss", "5. 평가하고 고치기", "통과한 답글에 사과가 없어요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:200px;width:1728px;height:210px;box-sizing:border-box;padding:0 40px;border-radius:16px;background:#FFFFFF;border:3px solid {RES};display:flex;flex-direction:column;justify-content:center;gap:10px">'
         + p(f"font-size:22px;font-weight:700;color:{RES}", "2회에 통과한 답글")
         + p(f"font-size:34px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all",
             e(PASSED[:k0]) + f'<span{MARK(2)} style="background:rgba(163,49,49,.22);color:{ERR}">{e("정말 마음에 와닿아요.")}</span>' + e(PASSED[k0 + len("정말 마음에 와닿아요."):])) + '</div>')
cj = Code(96, 460, 1728, '"카페 답글을 평가해요. 사과와 구체적인 고칠 점이 모두 있으면 good은 true, 아니면 무엇이 빠졌는지 feedback에 써요."', title="평가 프롬프트", lang="py", fs=24, sid="ef_miss")
o.append(f'<div{rise(1)}>' + cj.html() + '</div>')
o.append(cj.mark(2, 0, "사과", ERR))
o.append(cj.mark(3, 0, "구체적인 고칠 점", RES))
ky = 460 + cj.h + 50
o.append(f'<div{STAGGER(2, 120)} style="position:absolute;left:96px;top:{ky}px;width:1728px;display:flex;flex-direction:column">'
         + "".join(f'<div style="height:86px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
                   + p(f"width:300px;flex:none;font-size:32px;font-weight:700;color:{c_}", e(a_)) + p(f"font-size:30px;color:{INK}", e(b_)) + '</div>'
                   for a_, c_, b_ in (("사과", ERR, "없어요. '마음에 와닿아요'는 사과가 아니에요"), ("고칠 점", RES, "음악 볼륨 조절, 있어요")))
         + '</div>')
o.append(caption(ky + 2 * 86 + 40, "평가하는 모델도 쓰는 모델과 같은 4B 모델이라 기준이 느슨해요.", 4))
d.save("ef_miss", o, "그런데 통과한 답글을 다시 읽어 보세요. '음악 소리가 대화를 방해했다는 말씀 정말 마음에 와닿아요'는 공감이지 사과가 아니에요. 평가 프롬프트는 사과와 고칠 점이 모두 있어야 good이 true라고 했는데, 모델 평가가 통과시켰어요. 평가하는 모델이 쓰는 모델과 같은 작은 모델이라 기준이 느슨해요. 동시에 돌리기에서 약속 검사가 무료를 놓친 것과 같은 일이에요. 그래서 RAG 7강에서 했던 것처럼 평가 결과 몇 개를 사람이 골라 확인하고, 평가 프롬프트를 고쳐요. 더 큰 모델을 평가에만 쓰는 방법도 있어요." + RUNN)

o = d.page("ef_limit", "5. 평가하고 고치기", "고칠 점을 받아도 그대로인 답이 있어서 횟수를 정해요")
LP = [("쓰기", AG, "ask(WRITER, …)", 96), ("코드 검사", RULE, "rule_check()", 576), ("모델 평가", AG, "ask(…, schema=Review)", 1056)]
for k, (h_, cc, s_, x) in enumerate(LP):
    o.append(nbox(x, 300, 400, 150, h_, cc, s_, order=1, fs=34, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 408, 375, x + 472, 375, GRAY, 1, 5, 16))
o.append(arrow(1464, 375, 1600, 375, RES, 1, 5, 16))
o.append(nbox(1608, 300, 216, 150, "통과", RES, order=1, fs=34, mono=False))
o.append(curve("M1256,458 C1256,600 296,600 296,466", USER, 2, dash=True, head=(296, 466, -90)))
o.append(label(776, 560, "고칠 점 붙여 다시", USER, 2, size=26, mono=False))
for k in range(3):
    o.append(badge(1000 + k * 76, 640, k + 1, LIM, 3, 56))
o.append(tag(1236, 670, "세 번 걸리면", LIM, 3, 28, lead=False))
o.append(arrow(1410, 670, 1472, 670, LIM, 3, 5, 16))
o.append(nbox(1480, 610, 344, 120, "사람에게", LIM, order=3, fs=34, mono=False))
o.append(strip(96, 790, 1728, 130, "처음 버전 (쓰는 프롬프트에 '해요체'가 없을 때)", "세 번 모두 같은 답글이 나와서 사람에게 넘어갔어요", ERR, 4, fs=30))
d.save("ef_limit", o, "반복을 그림으로 그렸어요. 쓰고, 코드로 검사하고, 모델이 평가하고, 걸리면 고칠 점을 붙여 다시 써요. 반복에는 끝이 있어야 해요. 처음에는 쓰는 프롬프트에 해요체라는 말이 없었어요. 그때는 고칠 점을 붙여 줘도 세 번 모두 같은 답글이 나와서 사람에게 넘어갔어요. temperature 0이라 같은 입력에는 같은 답이 나오는데, 쓰는 쪽 규칙이 그대로면 고칠 점 한 줄로는 잘 안 바뀌어요. 횟수를 정해 두지 않았다면 끝없이 돌면서 모델 호출 비용만 쌓였을 거예요. 고칠 점은 구체적으로, 쓰는 프롬프트에도 같은 규칙을 넣고, 횟수는 미리 정해요. 아래 줄은 같은 날 실제로 본 결과를 README에 적어 둔 거예요.")

# =====================================================================================================================
# part 6: 무엇을 고를까
# =====================================================================================================================
o = d.page("choose", "6. 무엇을 고를까", "네 가지를 물어보면 워크플로인지 에이전트인지 보여요")
rows_ = [["단계와 순서를 미리 적을 수 있나요?", "워크플로"],
         ["꼭 거쳐야 하는 검사나 승인이 있나요?", "워크플로 (또는 LangChain과 LangGraph 6강의 멈춤)"],
         ["무엇을 몇 번 찾아봐야 할지 입력마다 다른가요?", "에이전트"],
         ["틀렸을 때 비용이 큰가요?", "워크플로로 시작하고,<br>에이전트를 쓰더라도 한도와 승인을 걸어요"]]
o.append(table(96, 220, 1728, [("물어볼 것", 860), ("그렇다면", 868)], rows_, fs=32, rowh=130,
               colors={(0, 1): RULE, (1, 1): RULE, (2, 1): AG, (3, 1): LIM}, attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rows_, 130) + 50, "셋째 질문에만 \"예\"가 나오면 에이전트예요. 나머지는 워크플로로 충분해요.", 2))
d.save("choose", o, "무엇을 고를지 네 가지만 물어봐요. 단계와 순서를 미리 적을 수 있으면 워크플로예요. 오늘 본 리뷰 답글이 그래요. 꼭 거쳐야 하는 검사나 사람 승인이 있으면 워크플로로 그 단계를 고정하거나, LangChain과 LangGraph 6강처럼 그래프 안에서 멈춰요. 무엇을 몇 번 찾아봐야 할지 입력마다 다르면 그때 에이전트예요. 틀렸을 때 비용이 큰 일은 워크플로로 시작하고, 에이전트를 쓰더라도 한도와 승인을 걸어요. 2강부터 배우는 하네스가 바로 그 한도와 승인을 거는 방법이에요.", part=("p6", "무엇을 고를까"))

o = d.page("graph", "6. 무엇을 고를까", "단계는 노드, 사이의 if는 조건부 엣지가 돼요")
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
o.append(note(96, 640, 1000, "점선이 조건부 엣지예요. 지금 횟수는 상태에 넣어 두고, 갈림길 함수가 읽어요.", INK, 30, rise(4)))
d.save("graph", o, "오늘 짠 네 워크플로는 모두 LangChain과 LangGraph 5강의 StateGraph로 옮길 수 있어요. 평가하고 고치기를 옮기면 이렇게 돼요. 쓰기, 코드 검사, 모델 평가가 노드예요. 코드의 if와 break가 점선, 즉 조건부 엣지가 돼요. 몇 번째인지는 상태에 넣어 두고, 갈림길 함수가 세 번째 검사인지 읽어서 사람에게 보내요. 그래프로 옮기면 그림이 저절로 생기고, 6강의 멈추고 이어 가기와 7강의 실행 기록이 따라와요. 그래도 순서를 정하는 건 여전히 내 코드예요. 그래프를 쓴다고 에이전트가 되는 건 아니에요. 이 그림은 코드를 옮기면 어떤 모양인지 보여 주려고 그린 그림이에요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("x_jobs", "7. 실제 상황", "세 가지 일에 어느 모양이 맞는지 골라요")
rows_ = [["손님 문의 처리", "나눠 보내기 + 이어 붙이기", "문의 종류가 몇 개로 정해져 있어요"],
         ["계약서 검토", "동시에 돌리기 + 코드 검사", "조항마다 따로 검사하고, 금액과 날짜는 코드로 봐요"],
         ["코드 리뷰", "에이전트 + 한도", "어떤 파일을 더 열어 볼지 바뀐 코드마다 달라요"]]
o.append(table(96, 220, 1728, [("일", 380), ("모양", 560), ("까닭", 788)], rows_, fs=32, rowh=150,
               colors={(0, 1): RULE, (1, 1): RULE, (2, 1): AG}, attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rows_, 150) + 50, "한 기능 안에서도 모양을 섞어요. 에이전트는 꼭 필요한 칸에만 둬요.", 2))
d.save("x_jobs", o, "현업에서 자주 만나는 세 가지 일에 오늘 기준을 대 봐요. 손님 문의는 종류가 주문, 불만, 기타처럼 정해져 있어서 나눠 보내기로 담당을 정하고, 담당 안에서 이어 붙이기로 단계를 나눠요. 계약서 검토는 조항마다 서로 상관없는 검사를 동시에 돌리고, 금액과 날짜처럼 틀리면 안 되는 값은 코드로 봐요. 코드 리뷰는 바뀐 코드에 따라 어떤 파일을 더 열어 볼지 달라서 미리 순서를 적기 어려워요. 이런 일에 에이전트를 써요. 대신 한도와 권한을 걸어요. 다음 강의부터 그 방법을 배워요. 이 표는 오늘 기준을 대 본 설계 예시예요.", part=("p7", "실제 상황"))

o = d.page("x_combo", "7. 실제 상황", "오늘 짠 네 모양을 이으면 문의 처리 한 줄이 돼요")
CB = [("메시지", USER, None, 96, 230, 300, False), ("분류", AG, "route.py", 400, 300, 300, False), ("불만 → 답글", AG, "chain.py", 780, 340, 300, False),
      ("검사 셋", TOOL, "parallel.py", 96, 340, 620, False), ("고쳐 쓰기", AG, "evaluate_fix.py", 520, 340, 620, False), ("사람 확인", LIM, "세 번 걸리면", 944, 340, 620, False)]
for k, (h_, cc, s_, x, w, y, mono) in enumerate(CB):
    o.append(nbox(x, y, w, 150, h_, cc, s_, order=1 + (k >= 3), fs=32, mono=mono, attrs=DELAY((k % 3) * 100)))
o.append(arrow(334, 375, 392, 375, GRAY, 1, 5, 16))
o.append(arrow(708, 375, 772, 375, GRAY, 1, 5, 16))
o.append(curve("M950,458 C950,540 266,520 266,612", GRAY, 2, head=(266, 612, 90)))
o.append(arrow(444, 695, 512, 695, GRAY, 2, 5, 16))
o.append(arrow(868, 695, 936, 695, LIM, 2, 5, 16))
o.append(tag(1150, 375, "주문과 기타는 각자 담당이 답해요", GRAY, 1, 28, lead=False))
o.append(caption(850, "모델을 부르는 횟수의 최대를 코드를 읽어 셀 수 있어요. 그게 워크플로예요.", 3))
d.save("x_combo", o, "오늘 짠 네 파일을 하나로 이으면 리뷰와 문의를 처리하는 흐름이 돼요. 메시지를 먼저 분류해요. 불만이면 불만을 뽑아 답글을 쓰고, 그 답글을 검사 셋에 한꺼번에 보내요. 검사에 걸리면 고칠 점을 붙여 다시 쓰고, 세 번 다 걸리면 사람이 봐요. 주문과 기타는 각자 담당이 처리해요. 이 흐름은 아무리 길어도 모델을 최대 몇 번 부를지 코드를 읽어 셀 수 있어요. 이 그림은 오늘 파일을 이으면 어떤 모양인지 그린 설계예요. 실제로 이어서 돌린 결과는 아니에요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["분류가 엉뚱한 담당으로 가요", "종류 이름만 주고 뜻을 안 적었어요", "종류마다 한 줄 뜻과 예를 적어요"],
           ["검사 결과의 까닭과 ok 값이 서로 달라요", "작은 모델이 판단을 섞었어요", "규칙을 한 방향으로 적고, 낱말로 잡을 수 있는 건 코드로 검사해요"],
           ["한꺼번에 보냈는데 빨라지지 않아요", "모델 서버가 요청을 하나씩 처리해요", "클라우드 API를 쓰거나 서버의 동시 처리 설정을 늘려요"],
           ["고치기 반복에서 같은 답이 계속 나와요", "쓰는 프롬프트에 규칙이 없거나, 고칠 점이 모호해요", "쓰는 프롬프트에 규칙을 넣고, 고칠 점을 구체적으로 써요"],
           ["평가가 기준에 못 미친 답을 통과시켜요", "평가 모델이 쓰는 모델과 같은 작은 모델이에요", "평가 결과 몇 개를 사람이 확인하고 평가 프롬프트를 고쳐요"]], fs=28, rowh=124, notes=
          "오늘 만난 문제를 증상으로 찾게 모았어요. 오늘은 오류 메시지가 나는 일이 없었어요. 대신 코드는 잘 돌았는데 답이 이상한 경우가 많았어요. 첫 줄은 강아지 질문이 주문으로 간 일, 둘째 줄은 약속 검사가 무료를 통과시킨 일이에요. 셋째 줄은 시간, 넷째와 다섯째 줄은 평가하고 고치기에서 본 일이에요. 워크플로는 단계가 나뉘어 있어서, 어느 단계에서 틀렸는지 출력만 보고 바로 찾을 수 있어요.")
d.recap([("단계가 정해진 일", "이어 붙이기", "a = ask(…); if 검사(a): b = ask(…, a)", AG),
         ("입력마다 담당이 달라요", "나눠 보내기", "ask(HANDLERS[route.kind], message)", AG),
         ("서로 상관없는 검사", "동시에 돌리기", "await asyncio.gather(*[check(…) for …])", TOOL),
         ("답을 검사하고 고쳐요", "평가하고 고치기", "for round_no in range(1, 4): … break", LIM),
         ("몇 번 찾을지 몰라요", "에이전트", "도구 호출과 MCP 1강의 반복 + 한도", AG)],
        "코딩 에이전트 Claude Code를 내 컴퓨터의 모델로 돌리고, CLAUDE.md로 규칙을 줘요.",
        "오늘 짠 네 모양을 언제 쓰는지로 정리해요. 단계가 정해져 있으면 이어 붙이기, 입력마다 담당이 다르면 나눠 보내기, 서로 상관없는 검사는 동시에 돌리기, 답을 검사하고 고쳐야 하면 평가하고 고치기예요. 무엇을 몇 번 찾아봐야 할지 미리 모를 때만 에이전트를 쓰고, 한도를 걸어요. 다음 강의부터는 그 에이전트 쪽이에요. 코딩 에이전트 Claude Code를 계정 없이 내 컴퓨터의 모델로 돌리고, 규칙 파일로 일하는 방식을 정해 줘요.")
d.cheatsheet("워크플로 네 가지와 고르는 기준",
             ("네 모양", RULE, [("이어 붙이기", "앞 단계 출력이 다음 입력, 사이에 if"), ("나눠 보내기", "분류하고 종류별 프롬프트로"), ("동시에 돌리기", "상관없는 검사를 한꺼번에"),
                              ("평가하고 고치기", "검사, 고칠 점, 다시 쓰기, 횟수 제한"), ("에이전트", "다음 할 일을 모델이 골라요"), ("시작 순서", "프롬프트 한 번, 워크플로, 에이전트")]),
             ("코드", AG, [("ask(system, user)", "모델에 한 번 묻기"), ("schema=Route", "정해진 모양의 JSON으로 받기"), ("Literal[...]", "값을 몇 개로 묶기"),
                          ("asyncio.gather(*[…])", "작업을 한꺼번에 시작"), ("range(1, 4)", "최대 세 번 돌기"), ('"무료" in reply', "낱말 검사는 코드로")]),
             "왼쪽은 오늘 짠 네 모양과 고르는 순서, 오른쪽은 그때 쓴 코드 조각이에요. 왼쪽 마지막 줄을 기억하세요. 프롬프트 한 번으로 되면 거기서 멈춰요. 오른쪽 코드는 모두 오늘 src 폴더에 있어요.", kw=(300, 340))

PARTS = [("Lightbulb", USER, "들어가기", "agent_loop", "ask"), ("Link", AG, "이어 붙이기", "chain_code", "chain_gate"), ("Search", AG, "나눠 보내기", "route_code", "route_vague"),
         ("Activity", TOOL, "동시에 돌리기", "par_code", "par_time"), ("Settings", LIM, "평가하고 고치기", "ef_code", "ef_limit"), ("Tool", RULE, "무엇을 고를까", "choose", "graph"),
         ("Star", RES, "실제 상황", "x_jobs", "x_combo")]
WANT = ["cover", "toc", "agent_loop", "compare", "ladder", "ask", "chain_code", "chain_run", "chain_gate", "route_code", "route_run", "route_vague",
        "par_code", "par_run", "par_time", "ef_code", "ef_run", "ef_miss", "ef_limit", "choose", "graph", "x_jobs", "x_combo", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 에이전트와 워크플로를 나란히 놓고, 오늘 쓸 ask 함수를 봐요. 2파트부터 5파트까지 워크플로 네 가지를 차례로 짜요. 이어 붙이기, 나눠 보내기, 동시에 돌리기, 평가하고 고치기예요. 6파트는 무엇을 고를지 기준과 그래프로 옮기기, 7파트는 실제 일에 대 보기예요.")
