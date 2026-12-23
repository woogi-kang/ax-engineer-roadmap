"""Generates every slide of "LangSmith로 추적하고 평가하기" (LangChain과 LangGraph 7강) and slides/deck.json.

Story: the 5강 reply graph hands back only its last state; how many model calls, where the time went and how many tokens
were spent stay hidden. LangSmith collects that record and scores a graph against a dataset, but it needs an account,
so this deck does the same work on the instructor's computer first. Part 1 sets up the problem and the callback picture.
Part 2 builds LocalTracer on BaseTracer, prints the run tree for a good and a bad review, and opens one model run. Part 3
is the four environment variables that send the same record to LangSmith. Part 4 is the dataset, two evaluators and a
local scoring loop with two wrong examples. Part 5 hands the same dataset and evaluators to client.evaluate. Part 6 finds
a phone number in three places of a trace and hides it with create_anonymizer. Part 7 adds one example line to the
classify prompt and scores again, then decides what may leave the company.

Every terminal line is real: tools/gen_responses.py (README answers, 164-01..04) and tools/gen_slides_extra.py
(164-07..10) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M, langchain 1.7.0, langgraph 1.3.5 and langsmith 0.18.0.
The opening slide reuses 5강's real output (162-01). Nothing was sent to a real LangSmith account,
so no slide shows a LangSmith screen or a LangSmith result; the slides show the code and the local run.

Layout rules (Stageshow SKILL.md, references/craft, framing, annotations, teaching, read for this deck):
1. one focal object a slide: the run tree, the code or one flow drawing; the rest is a satellite
2. terms sit on the tree as leader tags and tints, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (shared with 1~6강): user input and personal data orange, model calls and answers teal,
   messages, prompts and parsers blue, tools purple, graph nodes and chains green, errors and failed scores red,
   settings (environment variables, the tracer, hiding) magenta
5. a comparison changes one thing (the same dataset before and after one prompt line, the same call plain and hidden)
Highlights come from tools/HIGHLIGHT.md: rows_band, MARK, WIPE bars, STAGGER, DIM, ring, box, zoom, pulse. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "LangSmith로 추적하고 평가하기", subject="LangChain과 LangGraph", n=7)
O = lambda k: read_out(HERE, k)  # noqa: E731
O5 = lambda k: read_out(os.path.join(HERE, "..", "..", "162-langgraph-state", "tools"), k)  # noqa: E731
Q, A, MSG, ST, ERR, SET = OR, TEAL, BL, GR, RED, MAG
RUNN = " 출력은 Ollama 0.40.25, langchain 1.7.0, langgraph 1.3.5, langsmith 0.18.0과 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 시간과 답 글자는 컴퓨터에 따라 달라요."
NOACC = " LangSmith 화면은 계정이 생기면 이 자리에 캡처로 넣어요. 지금 장의 그림은 흐름을 보여 주는 그림이에요."


def pill(x, y, text, color, order=None, fs=24):
    return dot(x, y, text, color, fade(order) if order else "", fs=fs)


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


def kind_tags(t, order):
    """Tints [chain], [llm], [parser] on a run tree terminal with their role colors."""
    out = []
    for i, (_, row) in enumerate(t.rows):
        for w, col in (("[chain]", ST), ("[llm]", A), ("[parser]", MSG)):
            if w in row:
                out.append(t.mark(order, i, w, col, alpha=0.34))
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
TREE = [("LangGraph", 0, 5201, "#7EE787"), ("classify", 1, 1590, "#7EE787"), ("ChatOllama", 2, 1588, "#5FD3D9"), ("apologize", 1, 3611, "#7EE787"), ("ChatOllama", 2, 3610, "#5FD3D9")]
start = {"LangGraph": 0, "classify": 0, "apologize": 1590}
for k, (name, depth, ms, col) in enumerate(TREE):
    y = 250 + k * 92
    x0 = 1140 + depth * 36
    st = 0 if k < 3 else 1590
    art.append(p(f"position:absolute;left:{x0}px;top:{y}px;font-family:{MONO};font-size:26px;font-weight:700;color:{col};white-space:nowrap", e(name), fade(1 if k < 3 else 2)))
    art.append(f'<div{WIPE(1 if k < 3 else 2)} style="position:absolute;left:{1140 + st * 0.13:.0f}px;top:{y + 40}px;width:{ms * 0.13:.0f}px;height:20px;border-radius:6px;background:{col};opacity:.85"></div>')
art.append(p(f"position:absolute;left:1140px;top:720px;font-family:{MONO};font-size:24px;color:#BFC6D4;white-space:nowrap", "0ms", fade(3)))
art.append(p(f"position:absolute;left:1616px;top:720px;width:200px;text-align:right;font-family:{MONO};font-size:24px;color:#BFC6D4;white-space:nowrap", "5201ms", fade(3)))
d.cover(["실행 기록을", "보고 채점해요"], ["안이 안 보이는 그래프를", "나무로 펼치고 데이터셋으로 재요"], art,
        "5강의 리뷰 답글 그래프는 결과만 돌려줘서, 안에서 모델을 몇 번 불렀는지 어디서 오래 걸렸는지 보이지 않아요. 오른쪽 막대는 나쁜 리뷰 하나를 처리할 때 실제로 걸린 시간을 부품별로 그린 거예요. LangSmith는 이런 실행 기록을 모아 보여 주고, 질문 모음으로 채점까지 해 주는 서비스예요. 계정과 API 키가 있어야 해서 오늘은 같은 일을 먼저 내 컴퓨터에서 해요. 계정이 있으면 같은 코드에 환경 변수만 더하면 돼요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("blind", "1. 들어가기", "invoke 결과만으로는 안에서 무슨 일이 있었는지 몰라요")
r5 = O5("162-01").split("\n")[4:8]
t = Term(96, 200, 1728, [("cmd", "uv run review_graph.py")] + out_rows("\n".join(r5), "ai"), fs=32, title="터미널 · 5강, 둘째 리뷰", sid="blind")
o.append(t.html())
qy = t.top + t.h + 80
for k, q_ in enumerate(("모델을 몇 번 불렀나요?", "어느 노드가 오래 걸렸나요?", "토큰을 얼마나 썼나요?")):
    o.append(p(f"position:absolute;left:{96 + k * 590}px;top:{qy}px;width:548px;height:120px;box-sizing:border-box;border-radius:16px;border:3px dashed {Q};background:#FFFFFF;"
               f"display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:700;color:{Q}", e(q_), rise(1 + k)))
o.append(caption(qy + 170, "출력에는 리뷰, 분류, 답글뿐이에요. 세 질문의 답은 실행 기록에 있어요.", 4))
d.save("blind", o, "5강의 리뷰 답글 그래프를 다시 돌린 출력이에요. 리뷰와 분류, 답글이 보여요. 그런데 이 결과만 봐서는 모델을 몇 번 불렀는지, 어느 노드에서 시간이 걸렸는지, 토큰을 얼마나 썼는지 알 수 없어요. 그래프가 빨라야 할 때, 요금이 갑자기 늘었을 때 바로 이게 궁금해져요. 오늘은 그래프 안의 부품이 하나씩 남긴 실행 기록을 모아서 이 세 질문에 답해요. 출력은 5강에서 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 결과예요.", part=("p1", "들어가기"))

o = d.page("three", "1. 들어가기", "LangSmith가 하는 일을 오늘은 내 컴퓨터에서 먼저 해요")
rows_ = [["실행 기록 보기", "LocalTracer로 모아 나무로 찍기", "환경 변수만 켜면 화면에 나무로 보여요"],
         ["데이터셋으로 채점", "local_eval.py의 for 반복", "client.evaluate(…)"],
         ["두 실험 비교", "점수를 터미널에서 나란히 읽기", "실험마다 점수가 쌓이고 나란히 비교"],
         ["개인정보 가리기", "create_anonymizer로 가린 뒤 파일에 저장", "Client(anonymizer=…)로 가린 뒤 보내기"]]
o.append(table(96, 210, 1728, [("하는 일", 380), ("내 컴퓨터 (오늘)", 640), ("LangSmith (계정이 있을 때)", 708)], rows_, fs=28, rowh=118,
               colors={(i, 1): SET for i in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 118) + 44, "LangSmith는 계정과 API 키가 있어야 해요. 같은 코드를 내 컴퓨터에서 먼저 돌려 봐요.", 2))
d.save("three", o, "LangSmith는 LangChain을 만든 회사의 서비스예요. 실행 기록을 모아 보여 주고, 질문 모음으로 채점하고, 두 번의 채점을 나란히 비교해 줘요. 기록을 보내기 전에 개인정보를 가리는 기능도 있어요. 다만 계정과 API 키가 있어야 해요. 그래서 오늘은 왼쪽 칸처럼 같은 일을 내 컴퓨터에서 먼저 해요. 기록 모으기도, 채점 함수도 LangSmith와 같은 모양으로 만들어서, 계정이 생기면 오른쪽 칸으로 그대로 옮길 수 있어요. 가입과 요금 조건은 자주 바뀌니 가입할 때 공식 페이지에서 확인해요.")

o = d.page("big", "1. 들어가기", "부품마다 시작하고 끝날 때 기록기에 알려요")
comps = [("LangGraph", ST, 0), ("classify", ST, 1), ("ChatOllama", A, 2), ("PydanticOutputParser", MSG, 2)]
for k, (name, col, depth) in enumerate(comps):
    y = 230 + k * 140
    o.append(nbox(96 + depth * 60, y, 520 - depth * 60, 100, name, col, order=1, fs=28))
    o.append(arrow(624, y + 50, 812, 470 + k * 40, SET, 2, 4, 14))
o.append(label(748, 326, "시작, 끝", SET, 2, size=22, mono=False))
o.append(nbox(820, 440, 420, 180, "기록기 (콜백)", SET, "부품이 알려 준 순서로 나무를 만들어요", order=2, fs=32, mono=False))
o.append(arrow(1248, 500, 1380, 380, SET, 3, 5, 16))
o.append(nbox(1388, 300, 436, 150, "터미널에 나무로", ST, "LocalTracer, 오늘", order=3, fs=30, mono=False))
o.append(arrow(1248, 560, 1380, 680, SET, 4, 5, 16, dash=True))
o.append(nbox(1388, 620, 436, 150, "LangSmith 화면", GRAY, "LangChainTracer, 계정이 있을 때", order=4, fs=30, mono=False))
o.append(caption(850, "그래프 코드는 하나도 바꾸지 않아요. 기록기만 넘겨요.", 5))
d.save("big", o, "오늘의 큰 그림이에요. LangChain과 LangGraph의 부품은 시작할 때와 끝날 때마다 콜백이라는 함수 모음을 불러요. 그래프, 노드, 모델 호출, 파서가 모두 그래요. 기록기는 이 알림을 받아 누가 누구 안에서 실행됐는지 나무 모양으로 묶어요. 오늘 만드는 LocalTracer는 그 나무를 터미널에 찍고, LangSmith가 쓰는 LangChainTracer는 같은 나무를 LangSmith 서버로 보내요. 그래프 코드는 그대로 두고 기록기만 넘긴다는 점을 기억해 두세요." + NOACC)

# =====================================================================================================================
# part 2: 실행 기록
# =====================================================================================================================
TRACER = '''class LocalTracer(BaseTracer):
    """LangSmith가 화면에 보여 주는 실행 기록을 내 컴퓨터에 모아요."""

    def __init__(self, anonymizer=None) -> None:
        super().__init__()
        self.traces = []
        self.anonymizer = anonymizer

    def _persist_run(self, run) -> None:  # 맨 바깥 실행 하나가 끝날 때마다 불려요.
        self.traces.append(run)'''
o = d.page("tracer", "2. 실행 기록", "BaseTracer를 상속하면 끝난 실행 기록이 _persist_run으로 와요")
c = Code(96, 200, 1728, TRACER, title="tracing.py", fs=28, sid="tracer")
o.append(c.html())
o.append(c.mark(1, 0, "BaseTracer", SET))
o.append(c.lsp(2, 8, 2))
o.append(c.mark(3, 6, "self.anonymizer = anonymizer", SET))
o.append(lspot_off(4))
o.append(caption(c.top + c.h + 50, "시작과 끝을 묶어 나무를 만드는 일은 BaseTracer가 해요. 우리는 다 만든 나무만 받아요.", 4))
o.append(why("콜백 수십 개를 직접 짜지 않고, 다 묶인 나무 하나를 받아 쓰기만 해요", 4))
d.save("tracer", o, "기록기를 직접 만들어요. 파이썬 15강에서 배운 상속을 써요. LangChain에 있는 BaseTracer는 부품이 시작하고 끝날 때 오는 알림을 받아 실행 나무를 만들어 줘요. 우리는 _persist_run 하나만 채워요. 맨 바깥 실행 하나, 곧 invoke 한 번이 끝날 때마다 다 묶인 나무가 이 함수로 와요. 받은 나무를 traces 목록에 모아 둬요. anonymizer는 6파트에서 개인정보를 가릴 때 써요. LangSmith가 쓰는 기록기도 같은 BaseTracer를 상속해서 만들어져 있어요.", part=("p2", "실행 기록"))

USE = '''tracer = LocalTracer()
for review in ["직원분이 친절해요!", "주문하고 20분을 기다렸어요."]:
    graph.invoke({"review": review}, {"callbacks": [tracer]})'''
SHOW = '''def show(run, depth: int = 0) -> None:
    ms = (run.end_time - run.start_time).total_seconds() * 1000
    extra = tokens(run) if run.run_type == "llm" else ""
    print("  " * depth + f"{run.name} [{run.run_type}] {ms:.0f}ms{extra}")
    for child in run.child_runs:
        show(child, depth + 1)'''
o = d.page("use", "2. 실행 기록", "config의 callbacks로 넘기면 안쪽 부품까지 따라가요")
c1 = Code(96, 200, 1728, USE, title="trace_graph.py", fs=34, sid="use")
o.append(c1.html())
o.append(c1.mark(1, 2, '{"callbacks": [tracer]}', SET))
c2 = Code(96, c1.top + c1.h + 36, 1728, SHOW, title="tracing.py", fs=32, sid="use")
o.append(f'<div{rise(2)}>' + c2.html() + '</div>')
o.append(c2.mark(3, 3, "run.name", ST))
o.append(c2.mark(3, 3, "run.run_type", ST))
o.append(c2.mark(3, 1, "run.end_time - run.start_time", SET))
o.append(c2.mark(4, 4, "run.child_runs", ST))
o.append(c2.tag(4, 5, "자기 자신을 다시 불러 한 칸씩 들여 써요", ST))
d.save("use", o, "만든 기록기는 invoke의 두 번째 인자 config에 callbacks 목록으로 넘겨요. 이렇게 넘기면 그래프 안의 노드, 노드 안의 모델 호출까지 같은 기록기를 거쳐요. 아래 show 함수는 받은 나무를 찍어요. 실행 하나마다 이름, 종류, 걸린 시간을 찍고, 모델 호출이면 토큰 수를 붙여요. child_runs는 그 실행 안에서 돈 실행들이에요. show가 자기 자신을 다시 부르면서 한 칸씩 들여 써서 나무 모양이 돼요.")

o = d.page("tree1", "2. 실행 기록", "좋은 리뷰는 모델 호출이 한 번이에요")
r = O("164-01").split("\n")
t = Term(96, 200, 1728, [("cmd", "uv run trace_graph.py")] + out_rows("\n".join(r[:8])), fs=36, title="터미널 · 실행 기록 1", sid="tree1")
o.append(t.html())
o += kind_tags(t, 1)
o.append(t.tag(2, t.find("ChatOllama"), "분류할 때 한 번", A))
o.append(t.tag(2, t.find("thank"), "정해 둔 인사라 0ms", ST))
o.append(t.tag(3, t.find("route"), "조건부 엣지의 고르는 함수", ST))
o.append(caption(t.top + t.h + 44, "2강의 with_structured_output은 모델 호출과 파서 두 단계였어요.", 4))
d.save("tree1", o, "좋은 리뷰 하나의 실행 기록이에요. 맨 위 LangGraph가 invoke 한 번, 곧 실행 기록 하나예요. 그 아래 노드 classify와 thank가 있고, 들여쓰기가 누가 누구 안에서 실행됐는지를 보여 줘요. 색은 종류예요. 초록 chain은 노드와 묶음, 청록 llm은 모델 호출, 파랑 parser는 출력 해석이에요. classify 안을 보면 2강에서 쓴 with_structured_output이 모델 호출과 PydanticOutputParser 두 단계로 되어 있어요. route는 5강에서 만든 고르는 함수이고, thank는 모델을 부르지 않아 0ms예요." + RUNN)

o = d.page("tree2", "2. 실행 기록", "나쁜 리뷰는 시간 대부분을 답글 쓰는 모델 호출에서 썼어요")
t = Term(96, 200, 1100, out_rows("\n".join(r[9:])), fs=36, title="터미널 · 실행 기록 2", sid="tree2")
o.append(t.html())
o += kind_tags(t, 1)
o.append(t.mark(2, t.find("apologize"), "3611ms", A))
o.append(t.mark(2, t.find("129+32"), "129+32", A))
SC = 560 / 5201
for k, (name, st_, ms, col) in enumerate((("LangGraph", 0, 5201, ST), ("classify", 0, 1590, ST), ("apologize", 1590, 3611, A))):
    y = 250 + k * 150
    o.append(p(f"position:absolute;left:1240px;top:{y}px;font-family:{MONO};font-size:24px;font-weight:700;color:{col}", f"{name} {ms}ms", fade(3)))
    o.append(f'<div{WIPE(3)}{DELAY(k * 150)} style="position:absolute;left:{1240 + st_ * SC:.0f}px;top:{y + 44}px;width:{ms * SC:.0f}px;height:34px;border-radius:8px;background:{col}"></div>')
o.append(p(f"position:absolute;left:1240px;top:700px;width:584px;font-size:22px;line-height:1.45;color:{GRAY}", "같은 기록의 시작과 길이를 막대로 옮겼어요", fade(3)))
o.append(caption(t.top + t.h + 44, "느린 곳을 찾을 때는 이 나무에서 가장 긴 막대부터 봐요.", 4))
d.save("tree2", o, "나쁜 리뷰의 실행 기록이에요. classify는 앞 장과 같고, thank 대신 apologize 노드가 모델을 한 번 더 불렀어요. 모델 호출이 두 번이에요. 오른쪽 막대는 같은 기록의 시간을 옮겨 그린 거예요. 전체 5.2초 중 3.6초를 답글 쓰기에서 썼어요. 토큰을 보면 답글 호출이 입력 129, 출력 32로 분류보다 많아요. 모델은 출력 토큰을 하나씩 쓰니 출력이 길수록 느려요. 느린 곳을 찾을 때, 토큰을 줄일 곳을 찾을 때 이 나무부터 봐요." + RUNN)

o = d.page("run_fields", "2. 실행 기록", "실행 하나에는 입력, 출력, 시간, 토큰이 남아요")
rows = wrap_words(out_rows(O("164-07")), 36, 1728)
t = Term(96, 200, 1728, rows, fs=36, title="파이썬 · 실행 기록 1의 ChatOllama 실행", sid="run_fields")
o.append(t.html())
o.append(t.mark(1, t.find("inputs:"), "inputs:", Q))
o.append(t.mark(1, t.find("outputs"), "outputs 글자:", A))
o.append(t.ring(2, t.find("걸린 시간"), "405672ms", ERR))
o.append(t.mark(3, t.find("usage_metadata"), "'input_tokens': 63", A))
o.append(t.mark(3, t.find("usage_metadata"), "'output_tokens': 14", A))
o.append(caption(t.top + t.h + 44, "이 실행은 다른 요청이 몰린 서버에서 차례를 기다린 시간까지 405초가 찍혔어요. 토큰 수는 실행 기록 1과 같아요.", 4))
d.save("run_fields", o, "나무의 실행 하나를 열어 봤어요. 좋은 리뷰를 다시 돌려 ChatOllama 실행의 칸을 찍었어요. inputs에는 모델에 들어간 프롬프트 글자가 그대로, outputs에는 모델이 쓴 글자가 그대로 있어요. 6파트에서 개인정보를 가리는 까닭이 여기 있어요. usage_metadata에는 입력 63, 출력 14토큰이 있어서 실행 기록 1과 같아요. 그런데 걸린 시간은 405초예요. 이 출력을 받을 때 같은 모델 서버에 다른 사람의 긴 요청이 몰려서 차례를 기다린 시간까지 들어갔어요. 실행 기록의 시간은 모델이 계산한 시간만이 아니라 기다린 시간까지라는 걸 보여 주는 실제 예예요." + RUNN)

# =====================================================================================================================
# part 3: LangSmith로 보내기
# =====================================================================================================================
ENV = '''LANGSMITH_TRACING=true
LANGSMITH_API_KEY=발급받은_키
LANGSMITH_PROJECT=cafe-review
LANGSMITH_ENDPOINT=https://api.smith.langchain.com'''
o = d.page("env", "3. LangSmith로 보내기", "환경 변수 네 개를 켜면 같은 기록이 LangSmith로 가요")
c = Code(96, 200, 1100, ENV, title=".env", lang="sh", fs=33, sid="env")
o.append(c.html())
o.append(c.mark(1, 0, "LANGSMITH_TRACING=true", SET))
o.append(c.mark(2, 1, "발급받은_키", ERR))
o.append(c.mark(3, 2, "cafe-review", SET))
cmd = Code(96, c.top + c.h + 36, 1100, "uv run --env-file .env trace_graph.py", title="터미널", lang="sh", fs=33, sid="env")
o.append(f'<div{rise(3)}>' + cmd.html() + '</div>')
o.append(nbox(1300, 220, 524, 140, "trace_graph.py", ST, "코드는 그대로", order=3, fs=28))
o.append(arrow(1562, 368, 1562, 424, SET, 3))
o.append(nbox(1300, 432, 524, 140, "LangChainTracer", SET, "환경 변수를 보고 저절로 붙어요", order=3, fs=28))
o.append(arrow(1562, 580, 1562, 636, SET, 4, dash=True))
o.append(nbox(1300, 644, 524, 140, "cafe-review 프로젝트", GRAY, "smith.langchain.com", order=4, fs=28, mono=False))
o.append(caption(cmd.top + cmd.h + 50, ".gitignore에 .env를 먼저 적고, 키는 .env에만 둬요.", 4, w=1100))
d.save("env", o, "계정이 있으면 LangSmith 화면에서 API 키를 만들고, 환경 변수 넷을 .env에 적어요. uv init이 만든 .gitignore에는 .env가 없으니, 터미널과 Git 5강에서 한 것처럼 .env를 먼저 적어요. LANGSMITH_TRACING이 켜져 있으면 LangChain이 LangChainTracer를 콜백으로 저절로 붙여서, 코드는 한 줄도 바꾸지 않아요. PROJECT는 기록을 모아 둘 프로젝트 이름이에요. 없으면 기본 프로젝트에 쌓여서 찾기 어려워요. uv run --env-file .env로 .env를 읽어 실행하면 cafe-review 프로젝트에 2파트와 같은 나무가 두 개 생기고, 실행을 누르면 프롬프트와 답, 토큰, 시간이 보여요. 키 없이 켜면 나무는 그대로 찍히고, 뒤에 LangSmithAuthError로 기록을 못 보냈다는 메시지가 붙어요. 공식 문서에 나오는 LANGSMITH_AGENT_ID는 LANGSMITH_PROJECT와 같이 켜지 않아요. 같이 켜면 기록이 하나도 안 가요." + NOACC, part=("p3", "LangSmith로 보내기"))

# =====================================================================================================================
# part 4: 평가
# =====================================================================================================================
DS = open(os.path.join(HERE, "..", "src", "dataset.py"), encoding="utf-8").read().rstrip("\n")
o = d.page("dataset", "4. 평가", "데이터셋은 넣을 값과 기대하는 답의 쌍이에요")
c = Code(96, 200, 1728, DS, title="dataset.py", fs=26, sid="dataset")
o.append(c.html())
o.append(c.mark(1, 2, '"inputs": {"review": "직원분이 친절해요!"}', Q))
o.append(c.mark(2, 2, '"outputs": {"label": "좋음"}', MSG))
o.append(c.band(3, 9, 9, Q, 0.2))
o.append(c.tag(3, 9, "칭찬과 불만이 같이 있는 예", Q, size=24))
o.append(caption(c.top + c.h + 44, "RAG 7강의 평가 질문 모음을 LangSmith가 받는 모양으로 바꾼 거예요.", 4))
d.save("dataset", o, "채점하려면 먼저 문제와 답이 있어야 해요. 데이터셋은 inputs와 outputs 쌍의 목록이에요. inputs는 그래프에 넣을 값이고, outputs는 우리가 기대하는 답이에요. 리뷰 여덟 개에 사람이 정한 분류를 붙였어요. 칭찬과 불만이 같이 있는 섞임 예도 셋 넣었어요. 처음에는 다섯 개로 만들었는데 모두 통과해서, 틀리는 예가 나오도록 세 개를 더했어요. 통과만 하는 데이터셋은 프롬프트를 고칠 때 아무것도 알려 주지 않아요.", part=("p4", "평가"))

EV = open(os.path.join(HERE, "..", "src", "evaluators.py"), encoding="utf-8").read().rstrip("\n")
o = d.page("evaluators", "4. 평가", "평가 함수는 출력과 기대하는 답을 받아 맞으면 True를 돌려줘요")
c = Code(96, 200, 1728, EV, title="evaluators.py", fs=26, sid="evaluators")
o.append(c.html())
o.append(c.mark(1, 3, "outputs: dict", A))
o.append(c.mark(1, 3, "reference_outputs: dict", MSG))
o.append(c.lsp(2, 8, 6))
o.append(c.mark(2, 11, 'endswith("니다")', ERR))
o.append(lspot_off(3))
o.append(why("사람이 눈으로 보던 말투 검사를 함수로 적어 두면 프롬프트를 고칠 때마다 같은 기준으로 재요", 4))
d.save("evaluators", o, "평가 함수 둘이에요. label_match는 그래프가 낸 분류와 데이터셋의 기대하는 답이 같은지 봐요. polite_reply는 답글을 문장으로 잘라 니다로 끝나는 문장이 있으면 실패로 봐요. 5강에서 눈으로 본 말투 문제를 함수로 적은 거예요. 인자 이름이 중요해요. LangSmith는 이름을 보고 outputs에는 그래프의 출력을, reference_outputs에는 데이터셋의 기대하는 답을 넣어 줘요. 그래서 이름을 바꾸면 LangSmith에서 쓸 수 없어요. RAG 7강의 규칙 검사와 같은 생각이에요.")

o = d.page("local_run", "4. 평가", "여덟 개 중 분류 하나, 말투 하나가 틀렸어요")
t = Term(96, 200, 1728, [("cmd", "uv run local_eval.py")] + out_rows(O("164-02"), "ai"), fs=30, title="터미널", sid="local_run")
o.append(t.html())
o.append(t.rows_band(1, 1, 6, ST, 0.12))
wrong1 = t.find("O X")
wrong2 = t.find("X O")
o.append(t.box(2, wrong1, "O X", ERR))
o.append(t.box(2, wrong2, "X O", ERR))
o.append(t.mark(3, wrong1 + 1, "하겠습니다.", ERR))
o.append(t.mark(3, wrong2, "→ 나쁨", ERR))
o.append(t.tag(4, t.find("label_match"), "점수는 숫자로 남아요", SET))
d.save("local_run", o, "local_eval.py가 데이터셋을 하나씩 그래프에 넣고 두 함수로 채점했어요. 앞의 O, X가 분류, 뒤가 말투예요. 여섯 개는 둘 다 맞았어요. 음악 소리 리뷰는 분류는 맞았는데 답글 끝이 하겠습니다로 끝나 말투에서 떨어졌어요. 말투가 틀린 예는 답글을 같이 찍어서 무엇이 틀렸는지 바로 보여요. 뷰는 예쁜데 커피가 쓰다는 리뷰는 섞임이어야 하는데 나쁨으로 분류했어요. 둘 다 7/8이에요. 이제 5강에서 눈으로 본 문제가 숫자로 남았어요." + RUNN)

o = d.page("wrong", "4. 평가", "틀린 예 두 개가 고칠 곳을 알려 줘요")
rows_ = [["뷰는 예쁜데 커피가 너무 써요.", "섞임", "나쁨", "분류 프롬프트에 섞임 예시 더하기"],
         ["음악 소리가 너무 커서 대화가 힘들었어요.", "해요체", "…하겠습니다.", "답글 프롬프트에 말투 규칙과 예시 보강"]]
o.append(table(96, 220, 1728, [("리뷰", 600), ("기대", 220), ("실제", 300), ("고칠 곳", 608)], rows_, fs=28, rowh=130,
               colors={(0, 2): ERR, (1, 2): ERR, (0, 1): MSG, (1, 1): MSG}, attrs=STAGGER(1, 120)))
ly = 220 + table_h(rows_, 130) + 60
steps = ["프롬프트를 고쳐요", "같은 데이터셋으로 다시 돌려요", "점수가 오르고, 다른 예가 떨어지지 않았는지 봐요"]
for k, s_ in enumerate(steps):
    o.append(p(f"position:absolute;left:96px;top:{ly + k * 76}px;width:1728px;font-size:32px;font-weight:700;color:{INK}", f'<span style="color:{SET}">{k + 1}</span>  {e(s_)}', rise(2 + k)))
d.save("wrong", o, "틀린 예 둘을 표로 옮겼어요. 커피가 쓰다는 리뷰는 칭찬과 불만이 같이 있는데 나쁨으로 갔어요. 분류 프롬프트에 섞임의 예시가 하나도 없었어요. 음악 리뷰는 분류는 맞았지만 답글 끝 문장이 습니다체예요. 프롬프트를 고칠 때는 아래 세 단계를 지켜요. 고치고, 같은 데이터셋으로 다시 돌리고, 오른 점수와 함께 다른 예가 떨어지지 않았는지 봐요. 7파트에서 첫째 예를 실제로 고쳐 다시 재요." + RUNN)

# =====================================================================================================================
# part 5: LangSmith로 평가
# =====================================================================================================================
LS = open(os.path.join(HERE, "..", "src", "ls_eval.py"), encoding="utf-8").read().rstrip("\n").split("\n", 1)[1]
o = d.page("ls_eval", "5. LangSmith로 평가", "같은 데이터셋과 평가 함수를 client.evaluate에 넘겨요")
c = Code(96, 200, 1728, LS, title="ls_eval.py · 계정이 있을 때만 실행해요", fs=20, sid="ls_eval")
o.append(c.html())
o.append(c.mark(1, c.find("from dataset"), "DATASET", Q))
o.append(c.mark(1, c.find("from evaluators"), "label_match, polite_reply", A))
o.append(c.lsp(2, c.find("if not client.has_dataset"), 3))
o.append(c.lsp(3, c.find("results = client.evaluate"), 1))
o.append(lspot_off(4))
d.save("ls_eval", o, "LangSmith로 채점하는 코드예요. 4파트의 DATASET과 평가 함수 두 개를 그대로 불러와요. 데이터셋이 아직 없으면 create_dataset으로 만들고 create_examples로 여덟 개를 올려요. target은 데이터셋의 inputs를 받아 그래프를 돌리는 함수예요. client.evaluate에 target, 데이터셋 이름, 평가 함수 목록을 넘기면 LangSmith가 예마다 그래프를 돌리고 점수를 매겨요. 결과는 데이터셋 페이지의 실험 하나로 쌓이고, 예마다 두 점수와 실행 기록이 붙어요. 계정이 없어서 이 코드의 출력과 화면은 아직 받지 않았어요." + NOACC, part=("p5", "LangSmith로 평가"))

o = d.page("compare", "5. LangSmith로 평가", "프롬프트를 고칠 때마다 실험이 하나씩 쌓여요")
o.append(nbox(96, 240, 500, 140, "실험 1: 지금 프롬프트", SET, "label_match 7/8, polite_reply 7/8", order=1, fs=30, mono=False))
o.append(arrow(604, 310, 712, 310, SET, 2))
o.append(nbox(720, 240, 500, 140, "프롬프트 고치기", Q, "섞임 예시 한 줄", order=2, fs=30, mono=False))
o.append(arrow(1228, 310, 1336, 310, SET, 3))
o.append(nbox(1344, 240, 480, 140, "실험 2", SET, "같은 데이터셋, 같은 평가 함수", order=3, fs=30, mono=False))
rows_ = [["점수가 쌓이는 곳", "터미널에 찍고 끝", "데이터셋 페이지에 실험마다"],
         ["두 실험 비교", "두 출력을 나란히 놓고 눈으로", "예마다 좋아진 것과 나빠진 것을 표로"],
         ["틀린 예의 원인", "답글을 같이 찍기", "예마다 실행 기록이 붙어요"]]
o.append(table(96, 460, 1728, [("", 420), ("내 컴퓨터", 600), ("LangSmith", 708)], rows_, fs=28, rowh=100, colors={(i, 2): SET for i in range(3)}, attrs=STAGGER(4, 90)))
d.save("compare", o, "평가는 한 번으로 끝나지 않아요. 지금 프롬프트로 한 번 재고, 고친 뒤 같은 데이터셋과 같은 평가 함수로 또 재요. 이 한 번 한 번을 LangSmith는 실험이라고 불러요. 내 컴퓨터에서는 두 출력을 나란히 놓고 눈으로 비교해야 하지만, LangSmith는 실험을 쌓아 두고 예마다 좋아진 것과 나빠진 것을 표로 보여 줘요. 틀린 예를 누르면 그때의 실행 기록도 바로 열려요. 7파트에서 실험 2를 내 컴퓨터에서 직접 돌려요." + NOACC)

# =====================================================================================================================
# part 6: 개인정보 가리기
# =====================================================================================================================
o = d.page("pii_where", "6. 개인정보 가리기", "가리지 않은 기록에는 전화번호가 세 군데 남아요")
rows = wrap_words(out_rows(O("164-09"), "ai"), 40, 1728)
t = Term(96, 200, 1728, rows, fs=40, title="파이썬 · 예약 문의 기록에서 010-1234-5678이 있는 칸", sid="pii_where")
o.append(t.html())
for k, (_, row) in enumerate(t.rows):
    if "010-1234-5678" in row:
        o.append(t.mark(1 if "Human" in row else 2, k, "010-1234-5678", Q, alpha=0.39))
o.append(t.mark(1, t.find("inputs.prompts"), "inputs.prompts[0]", MSG))
o.append(t.mark(2, t.find("outputs.generations[0][0].text"), "outputs.generations[0][0].text", A))
o.append(t.mark(2, t.find("message.kwargs.content"), "outputs.generations[0][0].message.kwargs.content", A))
o.append(caption(t.top + t.h + 44, "질문에 한 번, 모델이 답에서 되풀이해 답 글자와 메시지 안에 두 번이에요.", 3))
d.save("pii_where", o, "실행 기록에는 모델에 들어간 글자와 답이 그대로 남는다고 했죠. 전화번호가 든 예약 문의를 한 번 보내고, 기록에서 번호가 든 칸을 모두 찾았어요. 입력의 프롬프트에 한 번, 모델이 답에서 번호를 되풀이해서 출력의 답 글자와 메시지 내용에 한 번씩, 모두 세 군데예요. 이 기록을 LangSmith로 보내면 손님 전화번호가 회사 밖 서비스에 저장돼요. 개인정보는 보내기 전에 가려야 해요. README의 '전화번호 3번'이 바로 이 세 칸이에요." + RUNN, part=("p6", "개인정보 가리기"))

PII = '''hide_phone = create_anonymizer([{"pattern": r"010-\\d{4}-\\d{4}", "replace": "<전화번호>"}])

for name, anonymizer in [("plain", None), ("hidden", hide_phone)]:
    tracer = LocalTracer(anonymizer=anonymizer)
    model.invoke([...], {"callbacks": [tracer]})
    save(tracer, Path(f"traces_{name}.jsonl"))'''
o = d.page("anonymizer", "6. 개인정보 가리기", "create_anonymizer로 저장하기 전에 가려요")
c = Code(96, 200, 1728, PII, title="pii_trace.py", fs=26, sid="anonymizer")
o.append(c.html())
o.append(c.mark(1, 0, 'r"010-\\d{4}-\\d{4}"', Q))
o.append(c.mark(1, 0, '"<전화번호>"', SET))
o.append(c.mark(2, 3, "LocalTracer(anonymizer=anonymizer)", SET))
t = Term(96, c.top + c.h + 36, 1728, [("cmd", "uv run pii_trace.py")] + out_rows(O("164-03")), fs=30, title="터미널", sid="anonymizer")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(t.mark(4, 1, "전화번호 3번", Q))
o.append(t.mark(4, 2, "<전화번호> 3번", SET))
o.append(caption(t.top + t.h + 44, "가리기 함수는 딕셔너리 안쪽 글자까지 찾아 바꿔서, 세 칸이 모두 가려졌어요.", 4))
d.save("anonymizer", o, "create_anonymizer는 langsmith 패키지에 들어 있는 함수예요. 정규식과 바꿀 글자를 넘기면 가리기 함수를 만들어 줘요. 010 다음에 숫자 넷, 숫자 넷이 오는 모양을 찾아 <전화번호>로 바꿔요. 같은 문의를 두 번 보내고 한 번은 그대로, 한 번은 가리기 함수를 거쳐 파일에 저장했어요. tracing.py의 save가 저장하기 전에 anonymizer를 불러요. 가린 파일에는 전화번호가 0번, <전화번호>가 3번이에요. 딕셔너리 안쪽 글자까지 찾아 바꿔 줘서 앞 장의 세 칸이 모두 가려졌어요. 이 함수는 계정이 없어도 내 컴퓨터에서 그대로 써요. 다만 여기서 가린 것은 내 파일뿐이에요. 환경 변수로 저절로 붙는 LangSmith 기록기는 가리지 않아요. LangSmith로 보낼 때 가리는 방법은 7파트에서 봐요." + RUNN)

o = d.page("hidden", "6. 개인정보 가리기", "정규식은 정해 둔 모양만 가려요")
c = Code(96, 200, 1728, O("164-04"), title="traces_hidden.jsonl · 첫 줄의 inputs", lang="json", fs=21, sid="hidden")
o.append(c.html())
o.append(c.mark(1, 2, "<전화번호>", SET))
rows_ = [["010-1234-5678", "<전화번호>", ST], ["010 1234 5678", "그대로 남아요", ERR], ["공일공 일이삼사 오육칠팔", "그대로 남아요", ERR], ["이름, 주소", "그대로 남아요", ERR]]
o.append(table(96, c.top + c.h + 40, 1728, [("손님이 쓴 글", 760), ("hide_phone을 거치면", 968)], [r_[:2] for r_ in rows_], fs=28, rowh=70,
               colors={(i, 1): r_[2] for i, r_ in enumerate(rows_)}, mono_cols=(0,), attrs=STAGGER(2, 90)))
o.append(caption(c.top + c.h + 40 + table_h(rows_, 70) + 40, "가린 결과 파일을 직접 열어 확인하고, 개인정보는 처음부터 모델에 넣지 않는 편이 안전해요.", 3))
d.save("hidden", o, "가린 기록의 입력 칸은 위처럼 저장됐어요. 시스템 프롬프트와 질문은 그대로고 번호 자리만 <전화번호>로 바뀌었어요. 다만 정규식은 정해 둔 모양만 찾아요. 띄어 쓴 번호, 한글로 읽어 쓴 번호, 이름이나 주소는 이 함수로 못 가려요. 아래 표의 아래 세 줄은 정규식의 모양으로 판단한 것이고 따로 실행하지는 않았어요. 가릴 모양을 더했으면 가린 파일을 직접 열어 확인해요. 개인정보를 처음부터 모델에 넣지 않는 방법은 LLM 운영 4강에서 다뤄요." + RUNN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("again", "7. 실제 상황", "섞임 예시 한 줄을 더하고 같은 데이터셋으로 다시 재요")
NEWP = '''"카페 리뷰를 좋음, 나쁨, 섞임 중 하나로 분류해요. 칭찬과 불만이 같이 있으면 섞임이에요.\\n"
"예: 빵은 맛있는데 직원이 불친절해요. → 섞임\\n\\n"'''
c = Code(96, 200, 1728, NEWP, title="review_graph.py · classify의 프롬프트", fs=24, sid="again")
o.append(c.html())
o.append(c.band(1, 1, 1, Q, 0.26))
t = Term(96, c.top + c.h + 30, 1728, out_rows(O("164-08"), "ai"), fs=24, title="터미널 · 분류만 다시 채점", sid="again")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
cf = t.find("뷰는 예쁜데")
o.append(t.rows_band(3, cf, cf, ST, 0.26))
o.append(t.mark(3, cf, "→ 섞임", ST))
o.append(t.mark(4, t.find("label_match"), "label_match: 8/8", SET))
o.append(caption(t.top + t.h + 44, "커피 리뷰가 섞임으로 바뀌고 나머지 일곱 개는 그대로예요. 여덟 개로는 아직 좁으니 예를 더 모아요.", 5))
d.save("again", o, "4파트에서 찾은 첫째 문제를 고쳐 봐요. 분류 프롬프트에 섞임 예시 한 줄을 더했어요. 데이터셋의 커피 리뷰를 그대로 넣으면 시험 문제를 알려 주는 셈이라, 빵과 직원이라는 다른 예를 골랐어요. 같은 데이터셋 여덟 개로 분류만 다시 채점했더니 label_match가 7/8에서 8/8이 됐어요. 커피 리뷰가 섞임으로 바뀌었고, 원래 맞던 일곱 개도 그대로 맞았어요. 다만 여덟 개 만점이 이 프롬프트가 늘 맞는다는 뜻은 아니에요. 틀리는 리뷰를 만날 때마다 데이터셋에 더해 두면 다음 수정 때 같은 실수를 바로 잡아내요. 이 실험은 답글 노드를 돌리지 않아서 polite_reply는 재지 않았어요." + RUNN, part=("p7", "실제 상황"))

o = d.page("outside", "7. 실제 상황", "기록을 보내기 전에 무엇이 회사 밖으로 나가는지 정해요")
o.append(nbox(96, 420, 420, 150, "실행 기록", ST, "프롬프트, 답, 시간, 토큰", order=1, fs=32, mono=False))
opts = [("가려서 보내기", "Client(anonymizer=hide_phone)", SET), ("입력, 출력은 빼고 보내기", "LANGSMITH_HIDE_INPUTS=true, LANGSMITH_HIDE_OUTPUTS=true", SET), ("보내지 않기", "LocalTracer로 내 컴퓨터에만", ST)]
for k, (h_, code_, col) in enumerate(opts):
    y = 220 + k * 200
    o.append(arrow(524, 495, 700, y + 75, col, 2 + k, 4, 16))
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:708px;top:{y}px;width:1116px;height:150px;box-sizing:border-box;border-radius:16px;border:3px solid {col};background:#FFFFFF;'
             f'display:flex;flex-direction:column;justify-content:center;gap:10px;padding:0 32px">'
             + p(f"font-size:32px;font-weight:700;color:{col}", e(h_)) + p(f"font-family:{MONO};font-size:26px;color:{INK};white-space:nowrap", e(code_)) + '</div>')
o.append(caption(860, "회사 데이터를 바깥 서비스에 보내도 되는지는 먼저 회사 규칙을 확인해요.", 5))
d.save("outside", o, "실행 기록을 LangSmith로 보내면 프롬프트와 답이 회사 밖 서버에 저장돼요. 그래서 보내기 전에 셋 중 하나를 정해요. 첫째는 가려서 보내기예요. 6파트의 가리기 함수를 Client(anonymizer=hide_phone)에 넣고, 그 클라이언트를 LangChainTracer(client=client)에 넣어 콜백으로 넘겨요. pii_langsmith.py에 이 코드가 있어요. 환경 변수만 켜면 저절로 붙는 기록기는 가리지 않아서 번호가 그대로 나가요. 둘째는 LANGSMITH_HIDE_INPUTS와 LANGSMITH_HIDE_OUTPUTS를 켜는 거예요. 입력과 출력 글자는 빼고 시간, 모델 이름, 토큰 수 같은 정보만 보내요. 셋째는 오늘처럼 내 컴퓨터의 기록기만 쓰는 거예요. 고객 정보나 사내 문서가 프롬프트에 들어간다면 보내도 되는지 회사 규칙부터 확인해요. 실제 LangSmith로 보내 보지는 않았어요. 대신 내 컴퓨터가 기록을 받는 pii_check.py로 나가는 글자를 세어 봤더니, 환경 변수만 켰을 때는 번호가 세 번, 가리는 클라이언트를 쓰면 0번이었어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Failed to multipart ingest runs: Connection error …", "방화벽이나 프록시가 LangSmith 주소를 막았어요", "네트워크 담당자에게 주소 열기 요청, 그동안은 LocalTracer"],
           ["LangSmithAuthError: Authentication failed for …", "LANGSMITH_API_KEY가 없거나 틀렸어요", ".env의 키 확인, 안 보낼 거면 LANGSMITH_TRACING=false"],
           ["화면에 기록이 안 생겨요", "LANGSMITH_TRACING이 꺼졌거나 .env를 안 읽었어요", "uv run --env-file .env …"],
           ["엉뚱한 프로젝트에 쌓여요", "LANGSMITH_PROJECT가 없어요", "프로젝트 이름 정해 두기"],
           [O("164-10"), "그래프 출력에 평가 함수가 찾는 키가 없어요", "target()이 돌려주는 키 확인"],
           ["전화번호가 가려지지 않아요", "정규식과 글자 모양이 달라요 <span style=\"white-space:nowrap\">(010 1234 5678)</span>", "모양 더하고 가린 파일 직접 열기"]], fs=26, rowh=108, notes=
          "LangSmith를 쓸 때 자주 만나는 문제를 모았어요. 첫 줄은 이 작업 컴퓨터처럼 LangSmith 주소로 나가는 연결이 막혔을 때 실제로 찍힌 메시지의 앞부분이에요. 둘째 줄은 키가 없을 때 나오는 오류예요. 프로그램은 끝까지 돌고 기록만 못 보내요. 다섯째 줄의 KeyError는 평가 함수에 reply 없는 출력을 넣어 실제로 낸 오류예요. 나머지는 README 문제 해결에 적은 증상이에요.")
d.recap([("느린 곳, 토큰 찾기", "실행 기록", 'graph.invoke(입력, {"callbacks": [tracer]})', SET),
         ("기록기 직접 만들기", "BaseTracer", "def _persist_run(self, run): …", SET),
         ("LangSmith로 보내기", "환경 변수", "LANGSMITH_TRACING=true", SET),
         ("프롬프트 고친 뒤 확인", "데이터셋", '{"inputs": {...}, "outputs": {...}}', Q),
         ("규칙으로 채점", "평가 함수", "def f(outputs, reference_outputs)", A),
         ("보내기 전에 가리기", "create_anonymizer", '[{"pattern": …, "replace": …}]', SET)],
        "AI 에이전트와 하네스 과목에서는 LLM 기능을 워크플로로 짤지 에이전트로 짤지 골라요. 이 채점을 GitHub Actions로 자동으로 돌리는 일과 비용, 로그, 가드레일은 LLM 운영 과목에서 다뤄요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 느린 곳이나 토큰이 궁금하면 콜백으로 실행 기록을 모아요. 계정이 있으면 환경 변수만 켜서 LangSmith로 보내요. 프롬프트를 고칠 때마다 데이터셋과 평가 함수로 점수를 재고, 기록을 밖으로 보내기 전에는 개인정보를 가려요. 이번 강의로 LangChain과 LangGraph 과목이 끝나요.")
d.cheatsheet("실행 기록과 평가",
             ("실행 기록", SET, [("callbacks", "config에 기록기 넘기기"), ("BaseTracer", "_persist_run으로 나무 받기"), ("run.child_runs", "안에서 돈 실행들"),
                              ("[chain] [llm]", "노드와 묶음, 모델 호출"), ("usage_metadata", "입력, 출력 토큰 수"), ("LANGSMITH_*", "TRACING, API_KEY, PROJECT, ENDPOINT")]),
             ("평가와 가리기", A, [("DATASET", "inputs와 outputs 쌍"), ("outputs", "평가 함수가 받는 그래프 출력"), ("reference_outputs", "데이터셋의 기대하는 답"),
                              ("client.evaluate", "target, data, evaluators"), ("create_anonymizer", "정규식으로 찾아 바꾸기"), ("HIDE_INPUTS", "입력을 통째로 빼고 보내기")]),
             "왼쪽은 실행 기록, 오른쪽은 평가와 가리기예요. 환경 변수 이름은 LANGSMITH로 시작하는 네 개만 기억하면, 나머지 코드는 내 컴퓨터에서 한 그대로예요.", kw=(300, 300))

PARTS = [("Lightbulb", Q, "들어가기", "blind", "big"), ("Activity", SET, "실행 기록", "tracer", "run_fields"), ("Cloud", SET, "LangSmith로 보내기", "env", "env"),
         ("Star", A, "평가", "dataset", "wrong"), ("Database", SET, "LangSmith로 평가", "ls_eval", "compare"), ("Lock", Q, "개인정보 가리기", "pii_where", "hidden"),
         ("Search", A, "실제 상황", "again", "outside")]
WANT = ["cover", "toc", "blind", "three", "big", "tracer", "use", "tree1", "tree2", "run_fields", "env", "dataset", "evaluators", "local_run", "wrong",
        "ls_eval", "compare", "pii_where", "anonymizer", "hidden", "again", "outside", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 결과만 보이는 그래프에서 시작해 LangSmith가 하는 일과 콜백 그림을 봐요. 2파트는 기록기를 만들어 실행 나무를 읽고, 3파트는 같은 기록을 LangSmith로 보내는 환경 변수예요. 4파트는 데이터셋과 평가 함수로 채점하고, 5파트는 같은 것을 LangSmith에 넘기는 코드예요. 6파트는 기록에서 개인정보를 가리고, 7파트는 프롬프트를 고쳐 다시 재고 무엇을 밖으로 보낼지 정해요.")
