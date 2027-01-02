"""Generates every slide of "LangSmith로 추적하고 평가하기" (LangChain과 LangGraph 7강) and slides/deck.json.

Story: a customer reports a wrong reply, but the 5강 graph hands back only its last state, so nobody can tell which step
went wrong, how many model calls ran or where the time went. LangSmith collects that record and scores a graph against a
dataset, but it needs an account, so this deck does the same work on the instructor's computer first. Part 1 sets up the
problem and the callback picture. Part 2 builds LocalTracer on BaseTracer, prints the run tree for a good and a bad review,
and opens one model run. Part 3 is the four environment variables that send the same record to LangSmith. Part 4 is the
dataset, two evaluators and a local scoring loop with three wrong examples. Part 5 hands the same dataset and evaluators to
client.evaluate. Part 6 finds a phone number in three places of a trace and hides it with create_anonymizer. Part 7 adds
one example line to the classify prompt and scores again, then decides what may leave the company.

Every terminal line is real: tools/gen_responses.py (README answers, 164-01..04) and tools/gen_slides_extra.py
(164-07..10) ran on GitHub Actions (Linux, 4 CPUs, 2027-01-02) with Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M and
langchain 1.7.0. The opening slide reuses 5강's real output (162-01). Nothing was sent to a real LangSmith account,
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
TREE = [("LangGraph", 0, 9166, "#7EE787"), ("classify", 1, 2139, "#7EE787"), ("ChatOllama", 2, 2138, "#5FD3D9"), ("apologize", 1, 7025, "#7EE787"), ("ChatOllama", 2, 7025, "#5FD3D9")]
SCALE = 676 / 9166  # px per ms
for k, (name, depth, ms, col) in enumerate(TREE):
    y = 250 + k * 92
    x0 = 1140 + depth * 36
    st = 0 if k < 3 else 2139
    art.append(p(f"position:absolute;left:{x0}px;top:{y}px;font-family:{MONO};font-size:26px;font-weight:700;color:{col};white-space:nowrap", e(name), fade(1 if k < 3 else 2)))
    art.append(f'<div{WIPE(1 if k < 3 else 2)} style="position:absolute;left:{1140 + st * SCALE:.0f}px;top:{y + 40}px;width:{ms * SCALE:.0f}px;height:20px;border-radius:6px;background:{col};opacity:.85"></div>')
art.append(p(f"position:absolute;left:1140px;top:720px;font-family:{MONO};font-size:24px;color:#BFC6D4;white-space:nowrap", "0ms", fade(3)))
art.append(p(f"position:absolute;left:1616px;top:720px;width:200px;text-align:right;font-family:{MONO};font-size:24px;color:#BFC6D4;white-space:nowrap", "9166ms", fade(3)))
d.cover(["실행 기록을", "보고 채점해요"], ["그래프 안에서 일어난 일을 기록하고", "정답을 붙인 리뷰로 점수를 재요"], art,
        "5강의 리뷰 답글 그래프는 마지막 결과만 반환해서, 모델을 몇 번 호출했는지, 어디에서 오래 걸렸는지 알 수 없었어요. 오늘은 그래프가 안에서 한 일을 기록하고, 정답을 붙인 리뷰로 채점해요. 오른쪽 막대는 나쁜 리뷰 하나를 처리할 때 단계마다 실제로 걸린 시간이에요. LangSmith는 이런 기록을 모아서 보여 주고 채점 결과도 비교해 주는 서비스예요. 계정과 API 키가 필요해서, 같은 일을 내 컴퓨터에서 먼저 해 봐요. 계정이 있으면 환경 변수를 추가해 LangSmith로도 보내요.")

# =====================================================================================================================
# part 1: 결과만 보고 알 수 없는 것
# =====================================================================================================================
o = d.page("blind", "1. 결과만 보고 알 수 없는 것", "답글이 이상해도 어느 단계가 잘못됐는지 몰라요")
r5 = O5("162-01").split("\n")[4:7]
t = Term(96, 200, 1728, [("cmd", "uv run review_graph.py")] + out_rows("\n".join(r5), "ai"), fs=32, title="터미널 · 5강, 두 번째 리뷰", sid="blind")
o.append(t.html())
qy = t.top + t.h + 80
for k, q_ in enumerate(("모델은 무엇을 읽었나요?", "모델을 몇 번 호출했나요?", "어디에서 오래 걸렸나요?")):
    o.append(p(f"position:absolute;left:{96 + k * 590}px;top:{qy}px;width:548px;height:120px;box-sizing:border-box;border-radius:16px;border:3px dashed {Q};background:#FFFFFF;"
               f"display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:700;color:{Q}", e(q_), rise(1 + k)))
o.append(caption(qy + 170, "출력에는 리뷰, 분류, 답글만 있어요. 세 질문의 답은 실행 기록에서 찾아요.", 4))
d.save("blind", o, "답글이 이상하다는 신고가 오면 어느 단계가 잘못됐는지부터 찾아야 해요. 이 답글에는 출고 후 24시간 안에 문자로 안내하겠다고 적혀 있는데, 쇼핑몰에서 정한 적 없는 약속이에요. 일주일을 기다렸다는 리뷰를 섞임으로 분류한 것도 이상해요. 그런데 이 출력에는 마지막 결과만 있어요. 분류가 잘못됐는지, 답글을 쓰는 프롬프트가 잘못됐는지, 모델을 몇 번 호출했는지 알 수 없어요. 오늘은 단계마다 실행 기록을 남겨서 답을 찾아요. 이 덱의 출력은 모두 실제로 실행한 결과이고, Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받았어요. 시간과 답은 컴퓨터에 따라 달라요.", part=("p1", "결과만 보고 알 수 없는 것"))

o = d.page("three", "1. 결과만 보고 알 수 없는 것", "LangSmith가 하는 일과 오늘 내 컴퓨터에서 할 일")
rows_ = [["실행 기록 보기", "LocalTracer로 모아서 출력", "환경 변수를 켜고 웹 화면에서 확인"],
         ["리뷰 여덟 개로 채점", "local_eval.py의 for 반복문", "client.evaluate(…)"],
         ["고치기 전과 비교", "두 번 실행한 출력을 직접 비교", "두 실험을 한 화면에서 비교"],
         ["개인정보 가리기", "create_anonymizer로 가리고 파일에 저장", "Client(anonymizer=…)로 가리고 보내기"]]
o.append(table(96, 210, 1728, [("하는 일", 380), ("내 컴퓨터 (오늘)", 640), ("LangSmith (계정 필요)", 708)], rows_, fs=28, rowh=118,
               colors={(i, 1): SET for i in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 118) + 44, "데이터셋과 평가 함수는 LangSmith에서도 그대로 써요.", 2))
d.save("three", o, "LangSmith는 LangChain을 만든 회사의 서비스예요. 실행 기록을 모아 보여 주고, 정답을 붙인 데이터로 채점한 점수를 고치기 전과 비교해 줘요. 기록을 보내기 전에 개인정보를 가리는 기능도 있어요. 쓰려면 계정과 API 키가 필요해요. 그래서 오늘은 가운데 열처럼 내 컴퓨터에서 같은 일을 먼저 해요. 데이터셋과 평가 함수를 LangSmith와 같은 모양으로 만들기 때문에, 계정이 생기면 그대로 옮겨 쓸 수 있어요. 가입 조건과 요금은 자주 바뀌니 공식 페이지에서 확인하세요.")

o = d.page("big", "1. 결과만 보고 알 수 없는 것", "시작과 끝을 기록기에 알리는 콜백")
comps = [("LangGraph", ST, 0), ("classify", ST, 1), ("ChatOllama", A, 2), ("PydanticOutputParser", MSG, 2)]
for k, (name, col, depth) in enumerate(comps):
    y = 230 + k * 140
    o.append(nbox(96 + depth * 60, y, 520 - depth * 60, 100, name, col, order=1, fs=28))
    o.append(arrow(624, y + 50, 812, 470 + k * 40, SET, 2, 4, 14))
o.append(label(748, 326, "시작, 끝", SET, 2, size=22, mono=False))
o.append(nbox(820, 440, 420, 180, "기록기 (콜백)", SET, "노드와 그 안의 호출을 묶어요", order=2, fs=32, mono=False))
o.append(arrow(1248, 500, 1380, 380, SET, 3, 5, 16))
o.append(nbox(1388, 300, 436, 150, "터미널에 출력", ST, "LocalTracer, 오늘", order=3, fs=30, mono=False))
o.append(arrow(1248, 560, 1380, 680, SET, 4, 5, 16, dash=True))
o.append(nbox(1388, 620, 436, 150, "LangSmith 화면", GRAY, "LangChainTracer, 계정이 있을 때", order=4, fs=30, mono=False))
o.append(caption(850, "그래프 코드는 고치지 않고 기록기만 넘겨요.", 5))
d.save("big", o, "LangChain과 LangGraph는 노드나 모델 호출이 시작하고 끝날 때마다 정해 둔 함수를 호출해요. 이런 함수를 콜백이라고 해요. 기록기는 콜백으로 시작한 시각과 끝난 시각, 입력과 출력을 받아요. 어떤 노드 안에서 모델을 호출했는지도 알 수 있게 트리 모양으로 묶어요. 오늘 만드는 LocalTracer는 이 트리를 모으고, 우리는 그것을 터미널에 출력해요. LangSmith가 쓰는 LangChainTracer는 같은 내용을 LangSmith 서버로 보내요. 둘 다 그래프 코드는 고치지 않고 기록기만 넘기면 돼요.")

# =====================================================================================================================
# part 2: 실행 기록 모으기
# =====================================================================================================================
TRACER = '''class LocalTracer(BaseTracer):
    """LangSmith가 화면에 보여 주는 실행 기록을 내 컴퓨터에 모아요."""

    def __init__(self, anonymizer=None) -> None:
        super().__init__()
        self.traces = []
        self.anonymizer = anonymizer

    def _persist_run(self, run) -> None:  # 맨 바깥 실행 하나가 끝날 때마다 호출돼요.
        self.traces.append(run)'''
o = d.page("tracer", "2. 실행 기록 모으기", "BaseTracer를 상속해 기록기를 만들어요")
c = Code(96, 200, 1728, TRACER, title="tracing.py", fs=28, sid="tracer")
o.append(c.html())
o.append(c.mark(1, 0, "BaseTracer", SET))
o.append(c.lsp(2, 8, 2))
o.append(c.mark(3, 6, "self.anonymizer = anonymizer", SET))
o.append(lspot_off(4))
o.append(caption(c.top + c.h + 50, "기록을 트리로 묶는 코드는 BaseTracer에 있어요. _persist_run에서 완성된 기록을 받아요.", 4))
o.append(why("노드, 모델, 파서의 콜백을 하나씩 직접 만들지 않아도 돼요", 4))
d.save("tracer", o, "기록기는 LangChain의 BaseTracer를 상속해서 만들어요. 상속은 파이썬 15강에서 배웠어요. 콜백을 받아 트리로 묶는 코드는 BaseTracer에 이미 있으니, 우리는 _persist_run 함수만 만들면 돼요. graph.invoke가 한 번 끝날 때마다 완성된 기록이 이 함수로 들어오고, 그 기록을 traces 목록에 추가해요. anonymizer는 6파트에서 전화번호를 가릴 때 써요. LangSmith의 기록기도 BaseTracer를 상속해서 만들었어요.", part=("p2", "실행 기록 모으기"))

USE = '''tracer = LocalTracer()
for review in ["상담원이 친절해요!", "주문하고 일주일을 기다렸어요."]:
    graph.invoke({"review": review}, {"callbacks": [tracer]})'''
SHOW = '''def show(run, depth: int = 0) -> None:
    ms = (run.end_time - run.start_time).total_seconds() * 1000
    extra = tokens(run) if run.run_type == "llm" else ""
    print("  " * depth + f"{run.name} [{run.run_type}] {ms:.0f}ms{extra}")
    for child in run.child_runs:
        show(child, depth + 1)'''
o = d.page("use", "2. 실행 기록 모으기", "config의 callbacks로 기록기 넘기기")
c1 = Code(96, 200, 1728, USE, title="trace_graph.py", fs=34, sid="use")
o.append(c1.html())
o.append(c1.mark(1, 2, '{"callbacks": [tracer]}', SET))
c2 = Code(96, c1.top + c1.h + 36, 1728, SHOW, title="tracing.py", fs=32, sid="use")
o.append(f'<div{rise(2)}>' + c2.html() + '</div>')
o.append(c2.mark(3, 3, "run.name", ST))
o.append(c2.mark(3, 3, "run.run_type", ST))
o.append(c2.mark(3, 1, "run.end_time - run.start_time", SET))
o.append(c2.mark(4, 4, "run.child_runs", ST))
o.append(c2.tag(4, 5, "안쪽 실행도 같은 함수로 출력해요", ST))
d.save("use", o, "기록기는 invoke의 두 번째 인자인 config에 callbacks 목록으로 넘겨요. 이렇게 넘기면 그래프 안의 노드와 노드 안의 모델 호출까지 같은 기록기에 남아요. 아래 show 함수는 모은 기록을 출력해요. 이름과 종류, 걸린 시간을 적고 모델 호출이면 토큰 수도 붙여요. child_runs에는 그 안에서 실행한 것들이 들어 있어요. show 함수는 안쪽 실행마다 자신을 다시 호출하면서 한 단계씩 들여 써요. 그래서 출력에서 더 들여 쓴 줄이 안쪽에서 실행된 단계예요.")

o = d.page("tree1", "2. 실행 기록 모으기", "좋은 리뷰를 처리할 때는 모델을 한 번 호출했어요")
r = O("164-01").split("\n")
t = Term(96, 200, 1728, [("cmd", "uv run trace_graph.py")] + out_rows("\n".join(r[:8])), fs=36, title="터미널 · 실행 기록 1", sid="tree1")
o.append(t.html())
o += kind_tags(t, 1)
o.append(t.tag(2, t.find("ChatOllama"), "분류할 때 한 번", A))
o.append(t.tag(2, t.find("thank"), "정해 둔 인사말이라 0ms", ST))
o.append(t.tag(3, t.find("route"), "다음 노드를 고르는 함수", ST))
o.append(caption(t.top + t.h + 44, "with_structured_output은 모델을 호출한 다음, 파서로 답을 읽어요.", 4))
d.save("tree1", o, "좋은 리뷰를 처리할 때는 모델을 한 번만 호출했어요. 맨 위의 LangGraph는 invoke를 한 번 호출해서 끝날 때까지의 전체 실행이에요. 그 안에서 classify와 thank 노드를 실행했고, 들여 쓴 줄은 위 줄 안에서 실행됐다는 뜻이에요. 대괄호 안은 종류예요. chain은 노드나 여러 단계를 묶은 것, llm은 모델 호출, parser는 모델의 답을 읽어 객체로 바꾸는 단계예요. classify 안을 보면 2강에서 쓴 with_structured_output이 모델 호출과 파서로 나뉘어 있어요. thank는 정해 둔 인사말을 반환해서 모델을 호출하지 않아요.")

o = d.page("tree2", "2. 실행 기록 모으기", "나쁜 리뷰는 답글을 쓰는 데 가장 오래 걸렸어요")
t = Term(96, 200, 1100, out_rows("\n".join(r[9:])), fs=36, title="터미널 · 실행 기록 2", sid="tree2")
o.append(t.html())
o += kind_tags(t, 1)
o.append(t.mark(2, t.find("apologize"), "7025ms", A))
o.append(t.mark(2, t.find("126+41"), "126+41", A))
SC = 560 / 9166
for k, (name, st_, ms, col) in enumerate((("LangGraph", 0, 9166, ST), ("classify", 0, 2139, ST), ("apologize", 2139, 7025, A))):
    y = 250 + k * 150
    o.append(p(f"position:absolute;left:1240px;top:{y}px;font-family:{MONO};font-size:24px;font-weight:700;color:{col}", f"{name} {ms}ms", fade(3)))
    o.append(f'<div{WIPE(3)}{DELAY(k * 150)} style="position:absolute;left:{1240 + st_ * SC:.0f}px;top:{y + 44}px;width:{ms * SC:.0f}px;height:34px;border-radius:8px;background:{col}"></div>')
o.append(p(f"position:absolute;left:1240px;top:700px;width:584px;font-size:22px;line-height:1.45;color:{GRAY}", "같은 기록을 막대로 그렸어요", fade(3)))
o.append(caption(t.top + t.h + 44, "전체 9.2초 가운데 7.0초를 답글을 쓰는 모델 호출에 썼어요.", 4))
d.save("tree2", o, "나쁜 리뷰를 처리할 때는 모델을 두 번 호출했어요. 분류할 때 한 번, 사과 답글을 쓸 때 한 번이에요. 전체 9.2초 가운데 7.0초가 답글을 쓰는 데 걸렸어요. 출력 토큰을 보면 분류는 14개인데 답글은 41개예요. 모델은 출력 토큰을 차례로 하나씩 만들기 때문에 답이 길수록 오래 걸려요. 이 그래프를 빠르게 하려면 분류보다 답글 쓰기를 먼저 줄여야 해요.")

o = d.page("run_fields", "2. 실행 기록 모으기", "모델 호출 하나에 남은 입력, 출력, 시간, 토큰")
rows = wrap_words(out_rows(O("164-07")), 36, 1728)
t = Term(96, 200, 1728, rows, fs=36, title="파이썬 · 같은 리뷰를 다시 실행한 기록의 ChatOllama", sid="run_fields")
o.append(t.html())
o.append(t.mark(1, t.find("inputs:"), "inputs:", Q))
o.append(t.mark(1, t.find("outputs"), "outputs 글자:", A))
o.append(t.ring(2, t.find("걸린 시간"), "2082ms", SET))
o.append(t.mark(3, t.find("usage_metadata"), "'input_tokens': 63", A))
o.append(t.mark(3, t.find("usage_metadata"), "'output_tokens': 13", A))
o.append(caption(t.top + t.h + 44, "같은 리뷰인데 처음에는 5083ms, 다시 실행하니 2082ms가 걸렸어요. 토큰 수는 같아요.", 4))
d.save("run_fields", o, "모델 호출 하나에는 입력, 출력, 걸린 시간, 토큰 수가 모두 남아요. inputs에는 모델에 보낸 프롬프트가, outputs에는 모델이 쓴 답이 그대로 있어요. 답이 이상할 때는 여기에서 모델이 무엇을 읽고 답했는지부터 확인해요. 고객이 쓴 글도 그대로 남기 때문에 6파트에서 개인정보를 가려요. 시간은 앞에서 본 기록과 달라요. 같은 리뷰를 보냈고 토큰 수도 같은데, 처음에는 5초가 넘게 걸렸고 다시 실행하니 2초가 걸렸어요. 기록의 시간에는 답을 만드는 시간 말고도 모델을 준비하거나 다른 요청이 끝나기를 기다린 시간이 들어가요. 그래서 한 번만 재고 판단하지 않아요.")

# =====================================================================================================================
# part 3: LangSmith로 보내기
# =====================================================================================================================
ENV = '''LANGSMITH_TRACING=true
LANGSMITH_API_KEY=발급받은_키
LANGSMITH_PROJECT=shop-review
LANGSMITH_ENDPOINT=https://api.smith.langchain.com'''
o = d.page("env", "3. LangSmith로 보내기", "LangSmith로 보낼 때 쓰는 환경 변수 네 개")
c = Code(96, 200, 1100, ENV, title=".env", lang="sh", fs=33, sid="env")
o.append(c.html())
o.append(c.mark(1, 0, "LANGSMITH_TRACING=true", SET))
o.append(c.mark(2, 1, "발급받은_키", ERR))
o.append(c.mark(3, 2, "shop-review", SET))
cmd = Code(96, c.top + c.h + 36, 1100, "uv run --env-file .env trace_graph.py", title="터미널", lang="sh", fs=33, sid="env")
o.append(f'<div{rise(3)}>' + cmd.html() + '</div>')
o.append(nbox(1300, 220, 524, 140, "trace_graph.py", ST, "코드는 고치지 않아요", order=3, fs=28))
o.append(arrow(1562, 368, 1562, 424, SET, 3))
o.append(nbox(1300, 432, 524, 140, "LangChainTracer", SET, "환경 변수가 있으면 자동으로 추가돼요", order=3, fs=28))
o.append(arrow(1562, 580, 1562, 636, SET, 4, dash=True))
o.append(nbox(1300, 644, 524, 140, "shop-review 프로젝트", GRAY, "smith.langchain.com", order=4, fs=28, mono=False))
o.append(caption(cmd.top + cmd.h + 50, "키를 적기 전에 .gitignore에 .env부터 추가해요.", 4, w=1100))
d.save("env", o, "코드를 고치지 않고 환경 변수 네 개를 추가하면 실행 기록이 LangSmith로 가요. 먼저 .gitignore에 .env를 적어요. uv init이 만든 .gitignore에는 .env가 없어서, 그대로 커밋하면 키가 저장소에 올라가요. 그다음 LangSmith 화면에서 API 키를 만들어 .env에 적어요. LANGSMITH_TRACING이 true이면 LangChain이 LangChainTracer를 자동으로 추가해요. PROJECT는 기록을 모아 둘 프로젝트의 이름이에요. 적지 않으면 기본 프로젝트에 쌓여요. 키 없이 켜도 그래프는 끝까지 실행되고, 기록을 보내지 못했다는 LangSmithAuthError만 나와요. 문서에 나오는 LANGSMITH_AGENT_ID는 PROJECT와 함께 적지 마세요. 보낼 곳이 둘이 되어 LangSmith에 기록이 남지 않아요.", part=("p3", "LangSmith로 보내기"))

# =====================================================================================================================
# part 4: 데이터셋으로 채점하기
# =====================================================================================================================
DS = open(os.path.join(HERE, "..", "src", "dataset.py"), encoding="utf-8").read().rstrip("\n")
o = d.page("dataset", "4. 데이터셋으로 채점하기", "데이터셋에는 리뷰와 정답을 함께 적어요")
c = Code(96, 200, 1728, DS, title="dataset.py", fs=26, sid="dataset")
o.append(c.html())
o.append(c.mark(1, 2, '"inputs": {"review": "상담원이 친절해요!"}', Q))
o.append(c.mark(2, 2, '"outputs": {"label": "좋음"}', MSG))
o.append(c.band(3, 9, 9, Q, 0.2))
o.append(c.tag(3, 9, "칭찬과 불만이 함께 있어요", Q, size=24))
o.append(caption(c.top + c.h + 44, "inputs와 outputs라는 이름은 LangSmith의 데이터셋과 똑같이 맞췄어요.", 4))
d.save("dataset", o, "채점하려면 먼저 리뷰마다 정답을 붙여 둬야 해요. 데이터셋은 inputs와 outputs를 한 쌍으로 묶은 목록이에요. inputs에는 그래프에 넣을 리뷰를, outputs에는 사람이 정한 분류를 적어요. 리뷰 여덟 개 가운데 좋음이 둘, 나쁨이 셋, 섞임이 셋이에요. 잉크가 번진다는 리뷰처럼 칭찬과 불만이 함께 있는 것도 넣었어요. 쉬운 리뷰만 넣으면 모두 맞혀서 프롬프트를 고쳐도 점수가 달라지지 않아요. RAG 7강에서 만든 평가 질문 모음과 같은 역할이에요.", part=("p4", "데이터셋으로 채점하기"))

EV = open(os.path.join(HERE, "..", "src", "evaluators.py"), encoding="utf-8").read().rstrip("\n")
o = d.page("evaluators", "4. 데이터셋으로 채점하기", "평가 함수는 맞으면 True를 반환해요")
c = Code(96, 200, 1728, EV, title="evaluators.py", fs=26, sid="evaluators")
o.append(c.html())
o.append(c.mark(1, 3, "outputs: dict", A))
o.append(c.mark(1, 3, "reference_outputs: dict", MSG))
o.append(c.lsp(2, 8, 6))
o.append(c.mark(2, 11, 'endswith("니다")', ERR))
o.append(lspot_off(3))
o.append(why("프롬프트를 고칠 때마다 같은 기준으로 채점해요", 4))
d.save("evaluators", o, "평가 함수는 그래프의 출력과 정답을 비교해서 맞으면 True를 반환해요. label_match는 분류가 정답과 같은지 확인해요. polite_reply는 답글을 문장으로 나누고, 니다로 끝나는 문장이 있으면 False를 반환해요. 답글은 해요체로 쓰기로 정했기 때문이에요. 인자 이름은 바꾸지 마세요. LangSmith에서는 이름을 보고 outputs에 그래프의 출력을, reference_outputs에 데이터셋의 정답을 넣어요. polite_reply는 말투만 확인하니, 답글에 지키지 못할 약속이 있어도 해요체로 썼으면 통과해요.")

o = d.page("local_run", "4. 데이터셋으로 채점하기", "분류 두 개와 말투 하나가 틀렸어요")
t = Term(96, 200, 1728, [("cmd", "uv run local_eval.py")] + out_rows(O("164-02"), "ai"), fs=30, title="터미널", sid="local_run")
o.append(t.html())
lab1, lab2, tone = t.find("X O", 0), t.find("X O", 1), t.find("O X")
for k in (lab1, lab2):
    o.append(t.box(1, k, "X O", ERR))
o.append(t.mark(2, lab1, "→ 섞임", ERR))
o.append(t.mark(2, lab2, "→ 나쁨", ERR))
o.append(t.box(3, tone, "O X", ERR))
o.append(t.mark(3, tone + 1, "조정해 드리겠습니다.", ERR))
o.append(t.tag(4, t.find("label_match"), "고친 뒤 이 점수와 비교해요", SET))
d.save("local_run", o, "분류는 여덟 개 가운데 여섯 개, 말투는 일곱 개가 맞았어요. 줄마다 첫 번째 O나 X는 분류, 두 번째는 말투를 채점한 결과예요. 일주일을 기다렸다는 리뷰는 불만만 있는데 섞임으로 분류했어요. 반대로 색은 예쁜데 잉크가 번진다는 리뷰는 나쁨으로 분류했어요. 가격이 비싸다는 리뷰의 답글은 드리겠습니다로 끝나서 말투에서 틀렸어요. 답글에는 가격을 조정하겠다는 약속도 있는데, 이 평가 함수로는 찾지 못해요. 약속까지 확인하려면 평가 함수를 하나 더 만들어야 해요.")

o = d.page("wrong", "4. 데이터셋으로 채점하기", "틀린 리뷰 세 개와 고칠 곳")
rows_ = [["주문하고 일주일을 기다렸어요.", "나쁨", "섞임", "분류 프롬프트에 섞임 예시 넣기"],
         ["색은 예쁜데 잉크가 너무 번져요.", "섞임", "나쁨", "분류 프롬프트에 섞임 예시 넣기"],
         ["가격이 좀 비싸네요.", "해요체", "…드리겠습니다.", "답글 프롬프트에 예시 더 넣기"]]
o.append(table(96, 220, 1728, [("리뷰", 600), ("정답", 220), ("결과", 300), ("고칠 곳", 608)], rows_, fs=28, rowh=110,
               colors={(k, c_): (MSG, ERR)[c_ - 1] for k in range(3) for c_ in (1, 2)}, attrs=STAGGER(1, 120)))
ly = 220 + table_h(rows_, 110) + 60
steps = ["프롬프트에서 한 곳만 고쳐요", "같은 데이터셋으로 다시 채점해요", "맞던 리뷰가 새로 틀리지 않았는지 확인해요"]
for k, s_ in enumerate(steps):
    o.append(p(f"position:absolute;left:96px;top:{ly + k * 76}px;width:1728px;font-size:32px;font-weight:700;color:{INK}", f'<span style="color:{SET}">{k + 1}</span>  {e(s_)}', rise(2 + k)))
d.save("wrong", o, "틀린 리뷰를 모아 보면 어떤 프롬프트를 고칠지 정할 수 있어요. 위의 두 리뷰는 나쁨과 섞임을 서로 바꿔 분류했어요. 분류 프롬프트에 섞임을 설명하는 문장은 있지만 예시가 없어요. 세 번째는 말투가 틀렸으니 답글을 쓰는 프롬프트를 고쳐요. 두 프롬프트를 한꺼번에 고치면 무엇 때문에 점수가 바뀌었는지 알기 어려워요. 그래서 한 곳만 고치고 같은 데이터셋으로 다시 채점해요. 점수가 올랐는지와 함께, 맞던 리뷰가 새로 틀리지 않았는지도 확인해요. 분류 프롬프트는 7파트에서 직접 고쳐요.")

# =====================================================================================================================
# part 5: LangSmith로 평가하기
# =====================================================================================================================
LS = open(os.path.join(HERE, "..", "src", "ls_eval.py"), encoding="utf-8").read().rstrip("\n").split("\n", 1)[1]
o = d.page("ls_eval", "5. LangSmith로 평가하기", "같은 데이터셋과 함수를 client.evaluate에 넘겨요")
c = Code(96, 200, 1728, LS, title="ls_eval.py · 계정이 있을 때만 실행해요", fs=20, sid="ls_eval")
o.append(c.html())
o.append(c.mark(1, c.find("from dataset"), "DATASET", Q))
o.append(c.mark(1, c.find("from evaluators"), "label_match, polite_reply", A))
o.append(c.lsp(2, c.find("if not client.has_dataset"), 3))
o.append(c.lsp(3, c.find("results = client.evaluate"), 1))
o.append(lspot_off(4))
d.save("ls_eval", o, "내 컴퓨터에서 쓴 데이터셋과 평가 함수를 LangSmith에 그대로 넘겨요. 데이터셋이 없으면 create_dataset으로 만들고, create_examples로 리뷰 여덟 개를 올려요. target은 리뷰 하나를 받아 그래프를 실행하는 함수예요. client.evaluate를 호출하면 그래프는 내 컴퓨터에서 실행되고, 점수와 실행 기록이 LangSmith에 저장돼요. 한 번 채점한 결과를 LangSmith에서는 실험이라고 해요. 계정이 있어야 실행되는 코드라서 오늘은 읽어 보기만 해요.", part=("p5", "LangSmith로 평가하기"))

o = d.page("compare", "5. LangSmith로 평가하기", "고칠 때마다 실험이 하나씩 쌓여요")
o.append(nbox(96, 240, 500, 140, "실험 1: 지금 프롬프트", SET, "label_match 6/8, polite_reply 7/8", order=1, fs=30, mono=False))
o.append(arrow(604, 310, 712, 310, SET, 2))
o.append(nbox(720, 240, 500, 140, "프롬프트 고치기", Q, "섞임 예시 한 줄 추가", order=2, fs=30, mono=False))
o.append(arrow(1228, 310, 1336, 310, SET, 3))
o.append(nbox(1344, 240, 480, 140, "실험 2", SET, "같은 데이터셋, 같은 평가 함수", order=3, fs=30, mono=False))
rows_ = [["점수를 남기는 곳", "터미널에 출력하고 끝나요", "실험마다 저장돼요"],
         ["두 실험 비교", "출력 두 개를 직접 비교해요", "리뷰마다 바뀐 점수를 표로 보여 줘요"],
         ["틀린 이유 찾기", "답글을 함께 출력해요", "리뷰마다 실행 기록을 열어요"]]
o.append(table(96, 460, 1728, [("", 420), ("내 컴퓨터", 600), ("LangSmith", 708)], rows_, fs=28, rowh=100, colors={(i, 2): SET for i in range(3)}, attrs=STAGGER(4, 90)))
d.save("compare", o, "프롬프트를 고치고 다시 채점할 때마다 LangSmith에 실험이 하나씩 쌓여요. 데이터셋과 평가 함수는 그대로 두고 프롬프트만 바꿔야 점수를 비교할 수 있어요. 내 컴퓨터에서는 두 번 실행한 출력을 직접 비교해야 해요. LangSmith에서는 리뷰마다 점수가 어떻게 바뀌었는지 표로 보고, 틀린 리뷰의 실행 기록도 바로 열어요. 여러 사람이 프롬프트를 함께 고치면 지난 점수를 찾아볼 일이 많아서 이 화면이 더 쓸모 있어요. 오늘은 실험 2에 해당하는 채점을 7파트에서, 내 컴퓨터로 해요.")

# =====================================================================================================================
# part 6: 개인정보 가리기
# =====================================================================================================================
o = d.page("pii_where", "6. 개인정보 가리기", "실행 기록 세 곳에 전화번호가 남았어요")
rows = wrap_words(out_rows(O("164-09"), "ai"), 40, 1728)
t = Term(96, 200, 1728, rows, fs=40, title="파이썬 · 방문 수령 예약 기록에서 전화번호가 있는 곳", sid="pii_where")
o.append(t.html())
for k, (_, row) in enumerate(t.rows):
    if "010-1234-5678" in row:
        o.append(t.mark(1 if "Human" in row else 2, k, "010-1234-5678", Q, alpha=0.39))
o.append(t.mark(1, t.find("inputs.prompts"), "inputs.prompts[0]", MSG))
o.append(t.mark(2, t.find("outputs.generations[0][0].text"), "outputs.generations[0][0].text", A))
o.append(t.mark(2, t.find("message.kwargs.content"), "outputs.generations[0][0].message.kwargs.content", A))
o.append(caption(t.top + t.h + 44, "고객의 글에 한 번, 모델의 답에 두 번 남았어요.", 3))
d.save("pii_where", o, "실행 기록에는 고객의 글과 모델의 답이 그대로 남아요. 방문 수령을 예약하려는 고객이 전화번호를 적었어요. 기록을 저장하고 번호를 찾아보니 세 곳에 있었어요. 모델에 보낸 프롬프트에 한 번 있고, 모델이 답에 다시 적은 번호가 text와 message 두 곳에 저장돼서 두 번 더 나와요. 이 기록을 LangSmith로 보내면 고객의 전화번호가 회사 밖 서비스에 저장돼요. 그래서 보내기 전에 가려요.", part=("p6", "개인정보 가리기"))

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
o.append(caption(t.top + t.h + 44, "딕셔너리 안쪽의 글까지 찾아서 세 곳을 모두 바꿨어요.", 4))
d.save("anonymizer", o, "create_anonymizer는 정규식에 맞는 글을 찾아 바꾸는 함수를 만들어요. langsmith 패키지에 들어 있고 계정이 없어도 써요. 여기서는 010 다음에 하이픈과 숫자 네 자리가 두 번 이어지는 글을 찾아서, 전화번호라는 글자로 바꿔요. 같은 문의를 모델에 두 번 보내고, 한 번은 그대로, 한 번은 가려서 파일에 저장했어요. 가린 파일에는 번호가 하나도 없어요. 지금 가린 것은 내 컴퓨터의 파일이에요. 환경 변수로 추가되는 LangSmith 기록기는 번호를 가리지 않아요. LangSmith로 보낼 때 가리는 방법은 7파트에 나와요.")

o = d.page("hidden", "6. 개인정보 가리기", "정규식에 맞지 않는 번호는 그대로 남아요")
c = Code(96, 200, 1728, O("164-04"), title="traces_hidden.jsonl · 첫 줄의 inputs", lang="json", fs=19, sid="hidden")
o.append(c.html())
o.append(c.mark(1, 2, "<전화번호>", SET))
rows_ = [["010-1234-5678", "<전화번호>", ST], ["010 1234 5678", "그대로 남아요", ERR], ["공일공 일이삼사 오육칠팔", "그대로 남아요", ERR], ["이름, 주소", "그대로 남아요", ERR]]
o.append(table(96, c.top + c.h + 40, 1728, [("고객이 쓴 글", 760), ("hide_phone으로 가린 결과", 968)], [r_[:2] for r_ in rows_], fs=28, rowh=70,
               colors={(i, 1): r_[2] for i, r_ in enumerate(rows_)}, mono_cols=(0,), attrs=STAGGER(2, 90)))
o.append(caption(c.top + c.h + 40 + table_h(rows_, 70) + 40, "가린 파일을 직접 열어 확인해요. 답에 필요 없는 개인정보는 모델에도 보내지 않아요.", 3))
d.save("hidden", o, "위의 파일에서는 번호가 잘 가려졌어요. 하지만 정규식은 적어 둔 모양만 찾아요. 번호를 띄어 쓰거나 한글로 적으면 정규식에 맞지 않아서 그대로 남아요. 이름과 주소도 마찬가지예요. 고객이 번호를 어떤 모양으로 적는지 모아서 정규식을 고치고, 가린 파일을 직접 열어 확인해요. 모델이 답하는 데 필요 없는 정보라면 처음부터 보내지 않는 편이 안전해요. 그 방법은 LLM 운영 4강에서 배워요.")

# =====================================================================================================================
# part 7: 고치고 다시 재기
# =====================================================================================================================
o = d.page("again", "7. 고치고 다시 재기", "섞임 예시 한 줄을 넣고 다시 채점해요")
NEWP = '''"쇼핑몰 리뷰를 좋음, 나쁨, 섞임 중 하나로 분류해요. 칭찬과 불만이 같이 있으면 섞임이에요.\\n"
"예: 배송은 빠른데 상담원이 불친절해요. → 섞임\\n\\n"'''
c = Code(96, 200, 1728, NEWP, title="review_graph.py · classify의 프롬프트", fs=24, sid="again")
o.append(c.html())
o.append(c.band(1, 1, 1, Q, 0.26))
t = Term(96, c.top + c.h + 30, 1728, out_rows(O("164-08"), "ai"), fs=24, title="터미널 · 분류만 다시 채점", sid="again")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
for name, want in (("주문하고 일주일을", "→ 나쁨"), ("색은 예쁜데", "→ 섞임")):
    cf = t.find(name)
    o.append(t.rows_band(3, cf, cf, ST, 0.26))
    o.append(t.mark(3, cf, want, ST))
o.append(t.mark(4, t.find("label_match"), "label_match: 8/8", SET))
o.append(caption(t.top + t.h + 44, "틀렸던 두 리뷰를 맞혔고, 나머지 여섯 개도 그대로 맞았어요. 실제 리뷰도 데이터셋에 추가해요.", 5))
d.save("again", o, "분류 프롬프트에 섞임 예시 한 줄을 넣었더니 맞힌 리뷰가 여섯 개에서 여덟 개로 늘었어요. 기다렸다는 리뷰는 나쁨으로, 잉크가 번진다는 리뷰는 섞임으로 바뀌었어요. 맞던 여섯 개도 그대로 맞았어요. 데이터셋에 있는 리뷰를 프롬프트 예시로 쓰면 정답을 미리 알려 주는 셈이에요. 그래서 배송과 상담원이 나오는 다른 문장을 썼어요. 여덟 개를 모두 맞혔다고 실제 리뷰도 모두 맞히는 것은 아니에요. 고객이 신고한 리뷰를 데이터셋에 추가해 두면, 다음에 프롬프트를 고쳤을 때 같은 리뷰를 또 틀리는지 알 수 있어요. 화면에는 분류를 채점한 결과만 있어요.", part=("p7", "고치고 다시 재기"))

o = d.page("outside", "7. 고치고 다시 재기", "회사 밖으로 보낼 기록 정하기")
o.append(nbox(96, 420, 420, 150, "실행 기록", ST, "프롬프트, 답, 시간, 토큰", order=1, fs=32, mono=False))
opts = [("가려서 보내기", "Client(anonymizer=hide_phone)", SET), ("입력과 출력은 빼고 보내기", "LANGSMITH_HIDE_INPUTS=true, LANGSMITH_HIDE_OUTPUTS=true", SET), ("보내지 않기", "LocalTracer로 내 컴퓨터에만 저장", ST)]
for k, (h_, code_, col) in enumerate(opts):
    y = 220 + k * 200
    o.append(arrow(524, 495, 700, y + 75, col, 2 + k, 4, 16))
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:708px;top:{y}px;width:1116px;height:150px;box-sizing:border-box;border-radius:16px;border:3px solid {col};background:#FFFFFF;'
             f'display:flex;flex-direction:column;justify-content:center;gap:10px;padding:0 32px">'
             + p(f"font-size:32px;font-weight:700;color:{col}", e(h_)) + p(f"font-family:{MONO};font-size:26px;color:{INK};white-space:nowrap", e(code_)) + '</div>')
o.append(caption(860, "고객 정보를 회사 밖 서비스에 보내도 되는지 담당자에게 먼저 확인해요.", 5))
d.save("outside", o, "LangSmith로 보내기 전에 가려서 보낼지, 입력과 출력을 뺄지, 아예 보내지 않을지 정해요. 가려서 보내려면 가리기 함수를 넣은 Client로 LangChainTracer를 만들고 콜백으로 넘겨요. 코드는 pii_langsmith.py에 있어요. 입력과 출력을 모두 빼려면 LANGSMITH_HIDE_INPUTS와 LANGSMITH_HIDE_OUTPUTS를 true로 정해요. 이때도 시간, 모델 이름, 토큰 수는 보내요. 회사 밖으로 보낼 수 없는 데이터면 내 컴퓨터에만 저장해요. pii_check.py를 실행하면 기록을 LangSmith 대신 내 컴퓨터로 보내서 번호가 몇 번 들어 있는지 확인해요. 환경 변수만 켰을 때는 번호가 세 번 나갔고, 가리는 Client를 썼을 때는 한 번도 나가지 않았어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Failed to multipart ingest runs: Connection error …", "방화벽이 LangSmith 주소를 막았어요", "네트워크 담당자에게 요청하고, 그동안은 LocalTracer 쓰기"],
           ["LangSmithAuthError: Authentication failed for …", "API 키가 없거나 틀렸어요", ".env의 키 확인, 안 보내면 LANGSMITH_TRACING=false"],
           ["LangSmith 화면에 기록이 없어요", "환경 변수를 읽지 않았어요", "uv run --env-file .env …"],
           ["다른 프로젝트에 기록이 쌓여요", "LANGSMITH_PROJECT가 없어요", ".env에 프로젝트 이름 적기"],
           [O("164-10"), "그래프 출력에 평가 함수가 찾는 키가 없어요", "target()이 반환하는 키 확인하기"],
           ["전화번호가 그대로 남아요", "정규식에 맞지 않는 모양이에요 <span style=\"white-space:nowrap\">(010 1234 5678)</span>", "정규식을 고치고 가린 파일 열어 보기"]], fs=26, rowh=108, notes=
          "LangSmith로 보내다 실패해도 그래프는 끝까지 실행돼요. 첫 줄은 회사 방화벽이 LangSmith 주소를 막았을 때, 둘째 줄은 키가 없거나 틀렸을 때 나와요. 다섯째 줄의 KeyError는 평가 함수에 reply가 없는 출력을 넣어서 낸 오류예요. 마지막 줄은 오류가 나지 않으니 가린 파일을 직접 열어 확인해야 해요.")
d.recap([("느리거나 틀린 단계를 찾을 때", "실행 기록", 'graph.invoke(입력, {"callbacks": [tracer]})', SET),
         ("기록기를 직접 만들 때", "BaseTracer", "def _persist_run(self, run): …", SET),
         ("기록을 팀과 함께 볼 때", "환경 변수", "LANGSMITH_TRACING=true", SET),
         ("프롬프트를 고쳤을 때", "데이터셋", '{"inputs": {...}, "outputs": {...}}', Q),
         ("정한 규칙으로 채점할 때", "평가 함수", "def f(outputs, reference_outputs)", A),
         ("회사 밖으로 보내기 전에", "create_anonymizer", '[{"pattern": …, "replace": …}]', SET)],
        "AI 에이전트와 하네스 과목에서는 순서가 정해진 일과 에이전트에게 맡길 일을 나눠요. 자동 채점, 비용, 로그, 보안은 LLM 운영 과목에서 이어서 배워요.",
        "답이 이상하거나 느리면 실행 기록에서 어느 단계인지 찾아요. 프롬프트를 고친 뒤에는 같은 데이터셋으로 다시 채점해요. 기록을 회사 밖으로 보내기 전에는 개인정보를 가려요. 요청이 많은 서비스에서는 LANGSMITH_TRACING_SAMPLING_RATE를 정해 일부 요청의 기록만 보내기도 해요. 자세한 내용은 README의 실무에서 쓰는 방식에 있어요. 이 강의로 LangChain과 LangGraph 과목이 끝나요.")
d.cheatsheet("실행 기록과 평가",
             ("실행 기록", SET, [("callbacks", "config에 기록기 넣기"), ("BaseTracer", "상속해서 기록기 만들기"), ("run.child_runs", "안에서 실행한 것들"),
                              ("[chain] [llm]", "노드나 묶음, 모델 호출"), ("usage_metadata", "입력과 출력 토큰 수"), ("LANGSMITH_*", "TRACING, API_KEY, PROJECT, ENDPOINT")]),
             ("평가와 가리기", A, [("DATASET", "inputs와 outputs를 묶은 목록"), ("outputs", "평가 함수가 받는 그래프 출력"), ("reference_outputs", "데이터셋에 적은 정답"),
                              ("client.evaluate", "target, data, evaluators"), ("create_anonymizer", "정규식으로 찾아 바꾸기"), ("HIDE_INPUTS", "입력을 모두 빼고 보내기")]),
             "왼쪽은 실행 기록, 오른쪽은 평가와 가리기에 쓰는 이름이에요. outputs라는 이름은 두 곳에서 뜻이 달라요. 데이터셋의 outputs에는 정답을 적고, 평가 함수의 outputs에는 그래프의 출력이 들어와요. 평가 함수에서 정답은 reference_outputs로 받아요.", kw=(300, 300))

PARTS = [("Lightbulb", Q, "결과만 보고 알 수 없는 것", "blind", "big"), ("Activity", SET, "실행 기록 모으기", "tracer", "run_fields"), ("Cloud", SET, "LangSmith로 보내기", "env", "env"),
         ("Star", A, "데이터셋으로 채점하기", "dataset", "wrong"), ("Database", SET, "LangSmith로 평가하기", "ls_eval", "compare"), ("Lock", Q, "개인정보 가리기", "pii_where", "hidden"),
         ("Search", A, "고치고 다시 재기", "again", "outside")]
WANT = ["cover", "toc", "blind", "three", "big", "tracer", "use", "tree1", "tree2", "run_fields", "env", "dataset", "evaluators", "local_run", "wrong",
        "ls_eval", "compare", "pii_where", "anonymizer", "hidden", "again", "outside", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 신고받은 답글을 보고, 결과만으로는 알 수 없는 것이 무엇인지 확인해요. 2파트에서는 기록기를 만들어 단계마다 걸린 시간과 토큰을 확인하고, 3파트에서는 같은 기록을 LangSmith로 보내요. 4파트에서는 정답을 붙인 리뷰 여덟 개로 채점하고, 5파트에서는 같은 채점을 LangSmith에서 하는 코드를 읽어요. 6파트에서는 기록에 남은 전화번호를 가려요. 7파트에서는 프롬프트를 고쳐 다시 채점하고, 회사 밖으로 무엇을 보낼지 정해요.")
