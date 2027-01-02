"""Generates every slide of "추적과 로그" (LLM 운영 2강) and slides/deck.json.

Story: a customer says the answer was slow, and the one line we kept says 10,546ms and nothing more. Part 1 sets up
that scene, tells a trace (one request in detail) from a log (many requests counted) and draws the big picture.
Part 2 measures RAG 5강's answer() in spans with OpenTelemetry: setup, the four child spans, attributes, two requests,
a failed span, and what happens without try/except. Part 3 is the JSON line per request: the code, the three lines,
what never goes into it, and the ids that join a line to its trace. Part 4 reads the lines (failure rate, slowest,
median) and why the mean misleads. Part 5 sends spans to a real screen and compares OpenTelemetry with LangSmith.

Real output: tools/gen_responses.py (README answers, 171-01..02) and tools/gen_slides_extra.py (171-03, a request
without try/except), Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b, pgvector pg18 and
opentelemetry-sdk 1.46.2 on a 4-CPU Linux server, 2027-01-02. The first request also loads the model (the same question
took 2,214ms in a later run). The waterfall bars and the means on the median slide are drawn or computed from those
numbers, and the notes say so.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal with the trace, the code, or one diagram
2. labels sit on the thing (leader tags on span rows, a link from set_attribute to its printed value)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on every slide of LLM 운영 1~5: request and question orange (OR), model answer teal (TEAL), tokens
   blue (BL), time purple (PUR), pass green (GR), errors red (RED), ids and settings magenta (MAG)
5. a comparison changes one thing (two questions through the same code, the same failure with and without try)
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "추적과 로그", subject="LLM 운영", n=2)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, A, TOK, TIME, OK, ERR, SET = OR, TEAL, BL, PUR, GR, RED, MAG
SRC = os.path.join(HERE, "..", "src")
L = O("171-01").split("\n")


def src(name, a, b):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return "\n".join(f.read().split("\n")[a - 1:b])


def card(x, y, w, h, color, inner, order=None, attrs=""):
    return (f'<div{rise(order) if order else ""}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;'
            f'border-radius:16px;background:#FFFFFF;border:3px solid {color};padding:22px 28px;display:flex;flex-direction:column;gap:10px">{inner}</div>')


def ctag(cx, y, text, color, order=None, size=28):
    """A label without an arrow, centered on cx."""
    return p(f"position:absolute;left:{cx - 500:.0f}px;top:{y - size * 0.72:.0f}px;width:1000px;text-align:center;font-size:{size}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap",
             text, fade(order) if order else "")


def mono(text, size, color, weight=700):
    return p(f"font-family:{MONO};font-size:{size}px;font-weight:{weight};color:{color};white-space:pre", e(text))


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
TREE = [("rag.answer", 10546, 0, 0), ("embed", 94, 1, 0), ("db.search", 2, 1, 94), ("llm.generate", 10449, 1, 97), ("validate", 0, 1, 10546)]
for k, (name, ms, depth, start) in enumerate(TREE):
    y = 290 + k * 92
    art.append(p(f"position:absolute;left:{1120 + depth * 30}px;top:{y}px;font-family:{MONO};font-size:28px;font-weight:700;color:#DCE6FF;white-space:pre",
                 e(name), rise(1) + DELAY(k * 80)))
    w = max(6, ms * 0.051)
    art.append(f'<div{WIPE(2)}{DELAY(k * 90)} style="position:absolute;left:{1120 + start * 0.051:.0f}px;top:{y + 44}px;width:{w:.0f}px;height:20px;border-radius:6px;'
               f'background:{"#C4B2FF" if name in ("rag.answer", "llm.generate") else "#8B949E"}"></div>')
art.append(p(f"position:absolute;left:1120px;top:770px;font-family:{MONO};font-size:30px;font-weight:700;color:#C4B2FF", "10,546ms 중 10,449ms", fade(3)))
d.cover(["추적과 로그"], ["요청 하나를 구간으로 나눠 재고,", "모든 요청을 한 줄씩 기록해요"], art,
        "고객이 답이 너무 늦다고 하거나 엉뚱한 답을 받았다고 하면, 그 요청을 처리하는 동안 무슨 일이 있었는지 확인해야 해요. 오늘은 RAG 5강에서 만든 안내 봇의 요청을 임베딩, 검색, 모델 호출, 답 검사로 나눠서 시간을 재요. 오른쪽 막대가 실제로 잰 요청 하나예요. 10.5초 가운데 거의 전부가 모델을 호출한 시간이었어요. 그리고 요청마다 JSON 한 줄을 남겨서 실패율과 느린 요청을 찾아요. 이 기록에 고객의 개인정보가 들어가지 않게 하는 방법도 함께 배워요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("slow", "1. 들어가기", "전체 시간만 남기면 10초가 어디서 걸렸는지 몰라요")
o.append(chip(96, 220, "고객 문의 · 송장 번호를 물어봤는데 답이 너무 늦어요", Q, rise(1), fs=30, mono=False))
rows = out_rows(L[6], "json")
t = Term(96, 330, 1728, rows, fs=32, title="requests.jsonl · 그 요청의 기록 한 줄", sid="slow")
o.append(t.html())
o.append(t.box(2, None, '"latency_ms": 10546', lt(TIME), pad=2))
by = 330 + t.h + 70
for k, (name, col) in enumerate((("embed", GRAY), ("db.search", GRAY), ("llm.generate", GRAY), ("validate", GRAY))):
    o.append(chip(96 + k * 440, by, name + " ?", col, rise(3) + DELAY(k * 80), fs=38))
o.append(caption(by + 130, "임베딩, 검색, 모델 호출, 답 검사 가운데 느린 단계를 찾을 수 없어요.", 3))
d.save("slow", o, "고객이 송장 번호를 물었는데 답이 너무 늦었다고 해요. 그 요청의 기록에는 latency_ms가 10546, 그러니까 10초가 넘게 걸렸다고 적혀 있어요. 늦은 것은 맞는데 이 줄만 봐서는 이유를 알 수 없어요. RAG 5강에서 만든 안내 봇은 질문을 임베딩하고, 데이터베이스에서 조각을 찾고, 모델을 호출하고, 답을 검사하는 네 단계를 거쳐요. 어디를 고칠지 정하려면 단계마다 시간을 재야 해요. 화면의 기록은 3파트에서 직접 만들 거예요. 위쪽의 고객 문의는 상황을 설명하려고 만든 예시예요. 오늘 화면의 출력은 CPU 4개짜리 리눅스 서버에서 Ollama 0.40.25와 Qwen3 4B로 받은 실제 결과이고, 시간은 컴퓨터마다 달라요.", part=("p1", "들어가기"))

o = d.page("trace_vs_log", "1. 들어가기", "추적은 요청 하나를 자세히, 로그는 여러 요청을 모아서 봐요")
inner = mono("rag.answer 10,546ms", 42, TIME) + "".join(mono("  " + n, 36, INK, 400) for n in ("embed 94ms", "db.search 2ms", "llm.generate 10,449ms", "validate 0ms"))
o.append(card(96, 260, 820, 380, TIME, inner, 1))
o.append(p(f"position:absolute;left:96px;top:210px;font-size:30px;font-weight:900;color:{TIME}", "추적 (trace)", fade(1)))
LOGS = [("90ce5399", "ok", "10546"), ("a7c2fd01", "ok", "5700"), ("54639cf9", "error", "107")]
inner = "".join(p(f"font-family:{MONO};font-size:36px;font-weight:700;color:{ERR if s == 'error' else INK};white-space:pre", e(f"{r}  {s:<5}  {ms:>5}ms")) for r, s, ms in LOGS)
inner += p(f"font-family:{MONO};font-size:36px;color:{GRAY}", "…")
o.append(card(1004, 260, 820, 380, OK, inner, 2))
o.append(p(f"position:absolute;left:1004px;top:210px;font-size:30px;font-weight:900;color:{OK}", "로그 (log)", fade(2)))
o.append(p(f"position:absolute;left:96px;top:670px;width:820px;font-size:32px;line-height:1.45;color:{INK};word-break:keep-all", "이 요청은 어느 단계에서 느렸나, 어디서 실패했나", fade(1)))
o.append(p(f"position:absolute;left:1004px;top:670px;width:820px;font-size:32px;line-height:1.45;color:{INK};word-break:keep-all", "몇 건이 실패했나, 가장 느린 요청은 얼마나 걸렸나", fade(2)))
o.append(arrow(996, 450, 924, 450, SET, 3, 5, 18))
o.append(ctag(960, 830, "로그에 trace_id를 적어 두면 그 요청의 추적을 찾아요", SET, 3, size=36))
d.save("trace_vs_log", o, "오늘은 두 가지 기록을 남겨요. 추적은 요청 하나를 여러 단계로 나눈 기록이에요. 맨 위에 요청 전체의 구간이 있고, 그 아래에 단계마다 잰 구간이 들어가요. 어느 단계가 느렸는지, 어디서 실패했는지 볼 때 써요. 로그는 요청이 끝날 때 남기는 한 줄이에요. 이 줄이 쌓이면 몇 건이 실패했는지, 가장 느린 요청은 얼마나 걸렸는지 계산해요. 로그에 추적 번호를 함께 적어 두면, 실패한 줄을 보고 그 요청의 추적을 찾을 수 있어요. LangChain과 LangGraph 7강에서 본 실행 기록도 추적의 한 종류예요. 화면의 숫자는 오늘 실제로 보낸 세 요청에서 나왔어요.")

o = d.page("big", "1. 들어가기", "요청 하나가 남기는 구간 다섯 개와 기록 한 줄")
o.append(nbox(96, 245, 300, 130, "고객 질문", Q, "송장 번호는?", order=1, fs=30, mono=False))
o.append(arrow(404, 310, 470, 310, Q, 1, 4, 14))
o.append(f'<div{rise(2)} style="position:absolute;left:478px;top:210px;width:1346px;height:200px;box-sizing:border-box;border:4px solid {TIME};border-radius:16px"></div>')
o.append(p(f"position:absolute;left:500px;top:222px;font-family:{MONO};font-size:26px;font-weight:700;color:{TIME}", "rag.answer", fade(2)))
for k, n in enumerate(("embed", "db.search", "llm.generate", "validate")):
    o.append(nbox(500 + k * 330, 268, 312, 118, n, TIME, order=2, fs=28, attrs=DELAY(k * 90)))
o.append(arrow(800, 418, 800, 520, TIME, 3, 4, 14))
o.append(nbox(560, 530, 480, 130, "구간 → 내보내기", TIME, "실습은 리스트, 실무는 Jaeger·Grafana", order=3, fs=30, mono=False))
o.append(arrow(1450, 418, 1450, 520, SET, 4, 4, 14))
o.append(nbox(1210, 530, 480, 130, "JSON 한 줄", SET, "requests.jsonl에 추가해요", order=4, fs=30, mono=False))
o.append(arrow(1450, 668, 1450, 740, OK, 5, 4, 14))
o.append(nbox(1210, 748, 480, 120, "analyze.py", OK, "실패율, 느린 요청", order=5, fs=30))
o.append(label(800, 474, "2파트", GRAY, 3, size=22, mono=False))
o.append(label(1450, 474, "3파트", GRAY, 4, size=22, mono=False))
o.append(label(1450, 704, "4파트", GRAY, 5, size=22, mono=False))
d.save("big", o, "오늘 만들 기록의 전체 순서예요. 고객의 질문이 들어오면 rag.answer라는 구간을 시작하고, 그 안에서 임베딩, 검색, 모델 호출, 답 검사를 각각 하나의 구간으로 재요. 끝난 구간은 exporter라는 내보내기 클래스가 받아요. 실습에서는 파이썬 리스트에 모으고, 실무에서는 Jaeger나 Grafana 같은 화면으로 보내요. 요청이 끝나면 JSON 한 줄을 requests.jsonl 파일에 추가하고, analyze.py가 이 파일을 읽어서 실패율과 느린 요청을 계산해요. 2파트에서 구간을 재고, 3파트에서 한 줄 기록을 남기고, 4파트에서 그 기록을 읽어요.")

# =====================================================================================================================
# part 2: 구간 재기
# =====================================================================================================================
o = d.page("setup", "2. 구간 재기", "끝난 구간을 받을 exporter를 한 번 등록해요")
c = Code(96, 200, 1728, src("telemetry.py", 1, 21), title="telemetry.py", lang="py", fs=20, sid="setup")
o.append(c.html())
o.append(c.band(1, 5, 13, OK, 0.14))
o.append(c.tag(1, 5, "끝난 구간을 리스트에 모아요", OK))
o.append(c.lsp(2, 16, 4))
o.append(c.tag(2, 18, "구간이 끝날 때마다 exporter로 보내요", TIME))
o.append(c.tag(3, 20, "구간을 만드는 객체, 이름은 서비스 이름", TIME))
o.append(lspot_off(3))
o.append(why("재는 코드와 보내는 코드를 나눠 두면, 추적 화면을 바꿔도 재는 코드는 고치지 않아요", 4))
d.save("setup", o, "telemetry.py는 OpenTelemetry를 쓸 준비를 하는 파일이에요. OpenTelemetry는 언어나 서비스가 달라도 추적과 로그를 같은 방식으로 남기려고 만든 오픈 소스 표준이에요. 위쪽의 MemoryExporter는 끝난 구간을 받아서 spans 리스트에 모으는 클래스예요. 아래쪽에서는 TracerProvider를 만들고, 구간이 끝날 때마다 exporter에 바로 넘기는 SimpleSpanProcessor를 추가한 다음, 이 provider를 프로그램 전체에서 쓰도록 등록해요. 마지막 줄의 get_tracer로 구간을 만드는 객체를 받아요. 실무에서는 여기에 Jaeger나 Grafana로 보내는 exporter를 하나 더 추가해요. 화면을 다른 제품으로 바꿔도 구간을 재는 코드는 고치지 않아도 돼요.", part=("p2", "구간 재기"))

o = d.page("span_code", "2. 구간 재기", "with 블록 안에서 시작한 구간은 바깥 구간의 자식이에요")
c = Code(96, 200, 1728, src("traced_rag.py", 24, 50), title="traced_rag.py", lang="py", fs=17, sid="span_code")
o.append(c.html())
o.append(c.mark(1, 0, 'tracer.start_as_current_span("rag.answer")', TIME))
o.append(c.tag(1, 0, "부모 구간", TIME))
for k, n in enumerate(('"embed"', '"db.search"', '"llm.generate"', '"validate"')):
    i = c.find(n)
    o.append(c.mark(2, i, f"tracer.start_as_current_span({n})", TIME, alpha=0.25))
o.append(c.tag(2, c.find('"embed"'), "자식 구간 네 개", TIME))
for n in ('"rows"', '"tokens.input"', '"tokens.output"', '"problems"'):
    i = c.find(n)
    o.append(c.under(3, i, c.lines[i].strip(), lt(TOK), width=3))
d.save("span_code", o, "traced_rag.py의 answer 함수예요. RAG 5강에서 만든 코드의 순서는 그대로 두고 단계마다 with 블록으로 감쌌어요. 맨 바깥 with에서 rag.answer 구간을 시작하고, 그 안에서 시작한 embed, db.search, llm.generate, validate는 자동으로 rag.answer의 자식이 돼요. with 블록에 들어갈 때 시간을 재기 시작해서 나올 때 끝내니까, 시작 시각을 저장해 두고 빼는 코드를 쓰지 않아도 돼요. 파란 밑줄의 set_attribute는 구간에 값을 기록해요. 찾은 조각 수와 입력, 출력 토큰 수, 검사에서 찾은 문제 수를 남겼어요. validate 안의 if는 5강에서도 봤던 코드예요. 답이 500토큰에서 잘렸으면 읽지 않고, 매뉴얼에 없다는 안내로 바꿔요. 오류를 처리하는 부분은 11쪽에서 따로 볼게요.")

o = d.page("tree", "2. 구간 재기", "10,546ms 가운데 10,449ms를 쓴 모델 호출")
rows = [("cmd", "uv run traced_rag.py")] + out_rows("\n".join(L[0:6]))
t = Term(96, 200, 1728, rows, fs=30, title="터미널 · 첫 번째 질문", sid="tree")
o.append(t.html())
o.append(t.tag(1, 2, "부모", TIME))
o.append(t.mark(2, 3, "94ms", TIME))
o.append(t.mark(2, 4, "2ms", TIME))
o.append(t.mark(3, 5, "10,449ms", TIME))
by = 200 + t.h + 60
SC = 1494 / 10546
WF = [("rag.answer", 0, 10546), ("embed", 0, 94), ("db.search", 94, 2), ("llm.generate", 97, 10449), ("validate", 10546, 0)]
for k, (n, s_, ms) in enumerate(WF):
    y = by + k * 54
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:220px;font-family:{MONO};font-size:25px;line-height:36px;font-weight:700;color:{SUB};white-space:pre", e(n), fade(4)))
    o.append(f'<div{WIPE(4)}{DELAY(k * 80)} style="position:absolute;left:{324 + s_ * SC:.0f}px;top:{y}px;width:{max(5, ms * SC):.0f}px;height:36px;border-radius:6px;background:{TIME if n in ("rag.answer", "llm.generate") else GRAY}"></div>')
d.save("tree", o, "traced_rag.py를 실행하면 요청마다 구간이 이렇게 출력돼요. 맨 위의 rag.answer가 요청 전체이고 10546ms가 걸렸어요. 그 아래 들여 쓴 줄이 자식 구간이에요. 임베딩은 94ms, 검색은 2ms이고 답 검사는 1ms도 걸리지 않았어요. 모델 호출이 10449ms로 거의 전부예요. 그러니 늦다는 문의를 받았을 때 데이터베이스부터 고치면 달라지는 것이 거의 없어요. 답을 짧게 받거나, 더 작은 모델을 쓰거나, 1강에서 배운 캐시를 쓰는 방법을 먼저 봐야 해요. 처음 보낸 요청이라 모델을 메모리에 올리는 시간도 들어 있어요. 모델을 올려 둔 채 같은 질문을 다시 보내니 2214ms에 끝났는데, 모델을 올리는 시간이 빠졌고 이미 읽은 입력도 캐시에서 다시 썼기 때문이에요. 아래 막대는 이 숫자를 시간 순서대로 그린 것이고, Jaeger 같은 추적 화면에서도 이런 모양으로 보여요.")

o = d.page("attrs", "2. 구간 재기", "set_attribute로 기록한 값이 구간 옆에 나와요")
c = Code(96, 200, 1728, src("traced_rag.py", 35, 43), title="traced_rag.py", lang="py", fs=22, sid="attrs")
o.append(c.html())
rows = out_rows("\n".join(L[3:5]))
ty = 200 + c.h + 90
t = Term(96, ty, 1728, rows, fs=30, title="터미널", sid="attrs")
o.append(t.html())
xi, yi, wi, hi = c.word(c.find('"tokens.input"'), 'span.set_attribute("tokens.input", response.prompt_eval_count)')
xo, yo, wo, ho = t.word(1, "tokens.input=319, tokens.output=28")
o.append(c.mark(1, c.find('"tokens.input"'), 'span.set_attribute("tokens.input", response.prompt_eval_count)', TOK))
o.append(c.mark(1, c.find('"tokens.output"'), 'span.set_attribute("tokens.output", response.eval_count)', TOK))
o.append(t.mark(1, 1, "tokens.input=319, tokens.output=28", TOK))
x0_, y0_, x1_, y1_ = xi + wi + 14, yi + hi / 2, xo + wo + 14, yo + ho / 2  # down the free space right of both lines
o.append(f'<svg{fade(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{lt(TOK)}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
         f'<path d="M{x0_:.0f},{y0_:.0f} C{x0_ + 170:.0f},{y0_ + 20:.0f} {x1_ + 170:.0f},{y1_ - 20:.0f} {x1_:.0f},{y1_:.0f}"/><path d="M{x1_ + 20:.0f},{y1_ - 13:.0f} L{x1_:.0f},{y1_:.0f} L{x1_ + 22:.0f},{y1_ + 8:.0f}"/></g></svg>')
o.append(t.tag(3, 0, "찾은 조각 수도 같은 방법으로 기록했어요", GRAY))
o.append(caption(ty + t.h + 40, "추적 화면에서는 이 값으로 \"출력이 300토큰을 넘은 요청\"만 골라 볼 수 있어요.", 3))
d.save("attrs", o, "llm.generate 구간의 코드를 크게 봤어요. 모델을 호출한 다음 응답의 prompt_eval_count와 eval_count를 set_attribute로 구간에 기록해요. 이렇게 구간에 이름을 정해서 남긴 값을 속성이라고 해요. 아래 출력에 tokens.input=319, tokens.output=28로 나와 있죠. 바로 위 db.search의 rows=3도 같은 방법으로 남긴 값이에요. 시간만 남기면 느리다는 것까지만 알 수 있어요. 토큰 수도 함께 남기면 답이 길어서 느린지, 다른 이유가 있는지 구분할 수 있어요. 이 요청은 출력이 28토큰뿐인데 10초가 걸렸으니, 답이 길어서 느린 것은 아니에요. 추적 화면에서는 이 속성을 조건으로 요청을 골라 봐요.")

o = d.page("two_req", "2. 구간 재기", "두 질문 모두 대부분의 시간이 모델 호출이에요")
t1 = Term(96, 200, 1728, out_rows("\n".join(L[0:6])), fs=24, title="터미널 · 첫 번째", sid="two_req")
t2 = Term(96, 200 + t1.h + 30, 1728, out_rows("\n".join(L[8:14])), fs=24, title="터미널 · 두 번째", sid="two_req")
o += [t1.html(), t2.html()]
o.append(t1.rows_band(1, 4, 4, TIME, 0.25))
o.append(t2.rows_band(1, 4, 4, TIME, 0.25))
o.append(t1.box(2, 4, "tokens.output=28", lt(TOK), pad=6))
o.append(t2.box(2, 4, "tokens.output=30", lt(TOK), pad=6))
o.append(caption(200 + t1.h + 30 + t2.h + 40, "출력 토큰 수는 비슷해요. 첫 번째에는 모델을 메모리에 올리는 시간이 더 들어 있어요.", 3))
d.save("two_req", o, "두 번째 질문은 선물 포장도 해 주는지 묻는 거였어요. 전체 5700ms 가운데 모델 호출이 5573ms라서, 이번에도 대부분이 모델을 호출한 시간이에요. 출력은 28토큰과 30토큰으로 비슷한데 첫 번째 요청이 두 배 가까이 걸렸어요. 첫 번째 요청에는 모델을 메모리에 올리는 시간이 더 들어 있어요. 이렇게 같은 코드라도 요청마다 시간이 달라지니, 하나만 보고 판단하지 말고 4파트에서 여러 요청을 모아서 봐요. 두 번째 질문은 매뉴얼에 선물 포장 이야기가 없어서 RAG 5강에서 정한 대로 매뉴얼에 없는 내용이라고 답했어요. 이 요청의 기록은 3파트에서 다시 볼게요.")

o = d.page("error_span", "2. 구간 재기", "실패한 구간에는 [오류]와 오류 내용이 남아요")
rows = out_rows("\n".join(L[16:21]))
t = Term(96, 200, 1728, rows, fs=28, title="터미널 · 받지 않은 모델로 보낸 요청", sid="error_span", tid="errterm")
o.append(t.html())
o.append(t.box(1, 4, "[오류] ResponseError: model 'qwen3:14b' not found (status code: 404)", lt(ERR), pad=6))
o.append(shake(1, "errterm"))
o.append(t.mark(2, 1, "[오류] ResponseError", ERR))
o.append(t.mark(3, 2, "101ms", TIME))
o.append(t.mark(3, 3, "1ms", TIME))
c = Code(96, 200 + t.h + 40, 1728, src("traced_rag.py", 53, 56), title="traced_rag.py", lang="py", fs=28, sid="error_span")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
o.append(c.mark(2, 1, "root.record_exception(error)", ERR))
o.append(c.mark(2, 2, "trace.StatusCode.ERROR", ERR))
o.append(caption(200 + t.h + 40 + c.h + 40, "모델 호출은 실패했지만 그 앞의 임베딩과 검색은 이미 실행됐어요.", 3))
d.save("error_span", o, "세 번째 요청은 내려받지 않은 모델 이름인 qwen3:14b로 일부러 보냈어요. llm.generate 구간이 4ms 만에 404 오류로 끝났고, 이 줄과 맨 위 rag.answer 줄에 오류 표시가 붙었어요. 아래 except 블록에서 record_exception으로 오류 내용을 구간에 적고, set_status로 이 구간이 실패했다고 표시했어요. llm.generate 구간의 오류 문장은 우리가 적지 않았어요. 오류가 with 블록을 빠져나갈 때 OpenTelemetry가 자동으로 남긴 거예요. 편리하지만 오류 문장에 고객의 글이 들어 있으면 그것까지 남는다는 뜻이기도 해서, 3파트에서 다시 다뤄요. 그리고 앞의 임베딩과 검색은 이미 실행됐어요. 클라우드 임베딩을 썼다면 실패한 요청에도 임베딩 요금이 나와요.")

NO_TRY = re.search(r"NO_TRY = '''(.*?)'''", open(os.path.join(HERE, "gen_slides_extra.py"), encoding="utf-8").read(), re.S).group(1).replace("\\\\n", "\\n")
o = d.page("no_try", "2. 구간 재기", "오류를 처리하지 않으면 기록을 남기기 전에 멈춰요")
c = Code(96, 200, 1728, NO_TRY, title="no_try.py", lang="py", fs=21, sid="no_try")
o.append(c.html())
o.append(c.mark(1, c.find("ollama.chat"), 'model="qwen3:14b"', ERR))
o.append(c.band(2, c.find("with open"), c.find("f.write"), GRAY, 0.3))
o.append(c.tag(2, c.find("with open"), "이 줄은 실행되지 않아요", GRAY))
rows = [("cmd", "uv run no_try.py")] + out_rows(O("171-03"))
rows = [(("cmd" if r[1].startswith("$ ") else r[0]), r[1][2:] if r[1].startswith("$ ") else r[1]) for r in rows]
ty = 200 + c.h + 24
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 24), title="터미널 (빈 폴더에서)", sid="no_try")
o.append(t.html())
o.append(t.mark(3, t.find("No such file"), "No such file or directory", ERR))
o.append(why("실패한 요청도 나중에 찾아야 하니, try로 감싸고 기록은 except 뒤에서 남겨요", 4))
d.save("no_try", o, "try와 except가 없으면 어떻게 되는지 짧은 파일로 확인해 봤어요. 내려받지 않은 모델을 호출하는 줄에서 ResponseError가 나면 파이썬은 거기서 프로그램을 멈춰요. 그 아래의 기록을 남기는 줄이 실행되지 않아서 requests.jsonl 파일도 생기지 않았어요. 정작 문제가 생긴 요청은 기록이 없어서 찾지 못하게 돼요. traced_rag.py는 try 안에서 단계를 실행하고, 성공하든 실패하든 with 블록이 끝난 다음에 한 줄을 남겨요. 직접 해 볼 때 앞에서 traced_rag.py를 실행한 폴더라면 requests.jsonl이 이미 있어서 ls가 파일 이름을 출력해요. 이때는 실행하기 전과 후에 wc -l requests.jsonl로 줄 수를 세어서 그대로인지 확인해요. 화면의 트레이스백은 가운데를 줄였고, ls의 오류 문장은 리눅스에서 나온 것이라 Mac에서는 조금 달라요.")

# =====================================================================================================================
# part 3: 요청 기록
# =====================================================================================================================
o = d.page("record_code", "3. 요청 기록", "요청이 끝나면 JSON 한 줄을 파일 끝에 추가해요")
c1 = Code(96, 200, 1728, src("traced_rag.py", 19, 23), title="traced_rag.py", lang="py", fs=20, sid="record_code")
c2 = Code(96, 200 + c1.h + 20, 1728, src("traced_rag.py", 51, 62), title="traced_rag.py", lang="py", fs=20, sid="record_code")
o += [c1.html(), c2.html()]
o.append(c1.mark(1, 3, '"question_chars": len(question)', Q))
o.append(c1.mark(1, 2, "uuid.uuid4().hex[:8]", SET))
o.append(c2.mark(2, c2.find('"latency_ms"'), 'record["latency_ms"]', TIME))
o.append(c2.mark(2, c2.find('"trace_id"'), 'record["trace_id"]', SET))
i = c2.find("with open")
o.append(c2.mark(3, i, '"a"', OK))
o.append(c2.tag(3, i, "파일 끝에 추가하기", OK))
o.append(c2.mark(3, i + 1, "json.dumps(record, ensure_ascii=False)", OK))
d.save("record_code", o, "요청을 시작할 때 딕셔너리를 만들고, 처리하면서 값을 하나씩 추가해요. 먼저 uuid4로 무작위 요청 번호를 만들고, 질문은 내용 대신 글자 수만 넣어요. 성공하면 상태와 출처, 토큰 수를 추가하고, 실패하면 except에서 상태를 error로 적고 오류 내용을 넣어요. 어느 쪽이든 마지막에 걸린 시간과 추적 번호를 적어요. 그다음 파일을 a로 열어서 JSON 한 줄을 끝에 추가해요. a는 기존 내용을 지우지 않고 뒤에 이어서 쓰는 방식이에요. ensure_ascii=False를 넣으면 한글을 코드로 바꾸지 않고 그대로 저장해요. 이렇게 한 줄에 JSON 하나씩 적은 파일을 JSON Lines라고 하고, 확장자로 jsonl을 써요.", part=("p3", "요청 기록"))

o = d.page("jsonl", "3. 요청 기록", "성공한 요청도 실패한 요청도 한 줄씩 남았어요")
rows = out_rows("\n".join([L[6], L[14], L[21]]), "json")
t = Term(96, 200, 1728, rows, fs=26, lh=1.8, title="requests.jsonl", sid="jsonl")
o.append(t.html())
o.append(t.mark(1, None, '"question_chars": 14', Q))
o.append(t.mark(1, None, '"question_chars": 13', Q))
o.append(t.mark(1, None, '"question_chars": 15', Q))
o.append(t.mark(2, None, '"latency_ms": 10546', TIME))
o.append(t.mark(2, None, '"latency_ms": 5700', TIME))
o.append(t.mark(3, None, '"status": "error"', ERR))
o.append(t.mark(3, None, '"sources": []', GRAY))
o.append(caption(200 + t.h + 50, "질문 내용은 없고 14, 13, 15라는 글자 수만 있어요.", 4))
d.save("jsonl", o, "세 요청을 보낸 다음의 requests.jsonl이에요. 줄마다 요청 번호, 질문의 글자 수, 모델, 상태, 걸린 시간, 추적 번호가 있어요. 성공한 줄에는 출처와 검사에서 찾은 문제, 토큰 수가 더 있고, 실패한 줄에는 오류의 종류와 문장이 있어요. 두 번째 줄의 sources가 비어 있는 것은 매뉴얼에 선물 포장 이야기가 없어서 모른다고 답했기 때문이에요. 이런 줄을 세어 보면 매뉴얼에 없는 질문이 얼마나 들어오는지도 알 수 있어요. 질문은 내용 대신 글자 수만 남겼어요. 왜 그렇게 했는지 다음 장에서 볼게요.")

o = d.page("keep_out", "3. 요청 기록", "기록할 값과 기록하지 않을 값")
KO = [["요청 번호, 추적 번호, 모델 이름", "질문과 답의 내용"], ["걸린 시간, 단계별 시간, 토큰 수", "전화번호, 이름, 주소"],
      ["상태, 오류의 종류와 짧은 문장", "API 키, 비밀번호"], ["출처 id, 검사에서 찾은 문제", "고객의 글이 섞인 오류 문장"]]
o.append(table(96, 220, 1728, [("기록해요", 900), ("기록하지 않아요", 828)], KO, fs=32, rowh=120,
               colors={(r, 1): ERR for r in range(4)} | {(r, 0): OK for r in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(220 + table_h(KO, 120) + 50, "로그는 여러 사람이 오래 보니까 문제를 찾는 데 필요한 값만 남겨요.", 2))
d.save("keep_out", o, "무엇을 기록하고 무엇을 기록하지 않을지 정해요. 왼쪽은 문제를 찾을 때 필요한 값이에요. 오른쪽은 기록하지 않아요. 고객의 질문에는 전화번호나 이름이 들어 있을 수 있고, 로그는 개발자와 운영 담당자, 때로는 로그를 저장해 주는 외부 회사까지 여러 사람이 오래 보게 돼요. 마지막 줄의 오류 문장도 조심해야 해요. Pydantic은 모델의 답이 약속한 모양과 다르면 오류 문장에 그 답을 옮겨 적어요. 답에 고객의 전화번호가 있으면 질문을 기록하지 않았어도 오류 문장으로 남게 돼요. broken_answer.py로 직접 확인하는 실습이 있어요. 질문의 내용이 꼭 필요하면 4강에서 배우는 방법으로 개인정보를 가리고, 볼 수 있는 사람과 지울 날짜를 정한 곳에 따로 저장해요.")

o = d.page("ids", "3. 요청 기록", "로그와 추적을 잇는 요청 번호와 추적 번호")
inner = (mono('"request_id": "54639cf9",', 34, SET) + mono('"status": "error",', 34, ERR) + mono('"latency_ms": 107,', 34, INK, 400) + mono('"trace_id": "ed18c8e1d395"', 34, SET))
o.append(card(96, 260, 780, 300, OK, inner, 1, ' id="logcard"'))
o.append(p(f"position:absolute;left:96px;top:210px;font-size:28px;font-weight:900;color:{OK}", "로그 한 줄 (requests.jsonl)", fade(1)))
inner = (mono("rag.answer 107ms", 34, ERR) + mono("  request.id=54639cf9", 34, SET) + mono("  embed 101ms", 34, INK, 400) + mono("  llm.generate 4ms [오류]", 34, ERR))
o.append(card(1044, 260, 780, 300, TIME, inner, 2))
o.append(p(f"position:absolute;left:1044px;top:210px;font-size:28px;font-weight:900;color:{TIME}", "추적 (구간)", fade(2)))
o.append(arrow(884, 308, 1036, 364, SET, 2, 4, 16))
c = Code(96, 620, 1728, "request_id = uuid.uuid4().hex[:8]\nroot.set_attribute(\"request.id\", request_id)\nrecord[\"trace_id\"] = format(root.get_span_context().trace_id, \"032x\")[:12]",
         title="traced_rag.py에서 세 줄", lang="py", fs=30, sid="ids")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
d.save("ids", o, "로그에서 문제가 있는 줄을 찾았으면 번호로 그 요청의 추적을 찾아가요. 요청 번호는 uuid4로 만든 무작위 글자의 앞 여덟 자리예요. 로그에도 적고, 맨 위 구간에도 request.id라는 속성으로 남겼어요. 그래서 실패한 줄의 54639cf9를 보고 같은 번호가 적힌 구간을 찾을 수 있어요. trace_id는 OpenTelemetry가 요청마다 만드는 추적 번호예요. 원래 32자리인데 여기서는 보기 쉽게 앞의 열두 자리만 남겼어요. Jaeger 같은 추적 화면에서 찾으려면 32자리가 모두 필요하니, 실무에서는 자르지 않고 기록해요. 고객에게 오류 안내를 보여 줄 때 요청 번호를 함께 보여 주면, 고객이 알려 준 번호로 바로 찾을 수 있어요. 위의 두 값은 세 번째 요청의 실제 출력이고, 아래 코드는 traced_rag.py의 여러 곳에 있는 세 줄을 모은 거예요.")

# =====================================================================================================================
# part 4: 기록 읽기
# =====================================================================================================================
o = d.page("analyze_code", "4. 기록 읽기", "기록 파일로 실패율과 느린 요청 찾기")
c = Code(96, 200, 1728, src("analyze.py", 1, 15), title="analyze.py", lang="py", fs=22, lh=1.8, sid="analyze_code")
o.append(c.html())
o.append(c.lsp(1, 2, 1))
o.append(c.tag(1, 2, "한 줄이 딕셔너리 하나", OK))
o.append(c.lsp(2, 5, 1))
o.append(c.tag(2, 5, "빠른 순서로 정렬하기", TIME))
o.append(c.lsp(3, 8, 2))
o.append(c.tag(3, 8, "마지막이 가장 느린 값, 중간이 가운데 값", TIME))
o.append(lspot_off(4))
o.append(c.band(4, 12, 14, ERR, 0.18))
d.save("analyze_code", o, "analyze.py는 requests.jsonl을 한 줄씩 읽고 json.loads로 딕셔너리로 바꿔요. 상태가 ok인 것과 error인 것을 나누고, 걸린 시간을 sorted로 빠른 순서대로 정렬해요. 정렬한 리스트의 마지막 값이 가장 느린 요청이고, 중간에 있는 값을 가운데 값이라고 해요. 실패한 요청은 요청 번호와 추적 번호, 오류 내용을 출력해요. 성공했더라도 답 검사에서 문제를 찾은 요청은 확인 필요라고 출력해요. 실무에서는 Grafana 같은 화면에서 같은 계산을 자동으로 해서 그래프로 보여 줘요.", part=("p4", "기록 읽기"))

o = d.page("analyze_out", "4. 기록 읽기", "세 요청 가운데 하나가 실패했고, 그 번호가 함께 나와요")
rows = [("cmd", "uv run analyze.py")] + out_rows(O("171-02"))
t = Term(96, 200, 1728, rows, fs=41, lh=1.7, title="터미널", sid="analyze_out")
o.append(t.html())
o.append(t.mark(1, 1, "실패 1개 (33%)", ERR))
o.append(t.mark(2, 2, "10,546ms", TIME))
o.append(t.mark(2, 2, "5,700ms", TIME))
o.append(t.mark(3, 4, "trace ed18c8e1d395", SET))
o.append(t.tag(3, len(t.rows) - 1, "이번에는 확인 필요 줄이 없어요", GRAY, size=32))
o.append(caption(200 + t.h + 50, "몇 건이 왜 실패했는지 로그로 보고, 그중 하나를 골라 추적으로 자세히 봐요.", 4))
d.save("analyze_out", o, "analyze.py를 실행하면 요청 3개 가운데 1개가 실패해서 실패율이 33%로 나와요. 가장 느린 요청은 10546ms, 가운데 값은 5700ms예요. 성공한 두 요청의 출력 토큰을 더하면 58개고요. 실패한 요청은 요청 번호와 추적 번호, 오류 내용이 한 줄에 나와요. 11쪽에서 본 구간의 첫 줄에도 같은 요청 번호가 있으니, 이 번호로 어느 단계에서 실패했는지 찾아가요. 답 검사에서 문제를 찾은 요청이 있었다면 확인 필요라는 줄이 나왔을 텐데 이번에는 없었어요. 그런 요청은 RAG 7강에서 한 것처럼 평가 질문에 추가해요. 다음 강의에서는 그 평가를 자동으로 실행해요.")

o = d.page("median", "4. 기록 읽기", "107ms 만에 실패한 요청이 평균을 2.7초 낮췄어요")
X0, SCL = 140, 1600 / 11000
o.append(f'<div{WIPE(1)} style="position:absolute;left:{X0}px;top:500px;width:1600px;height:4px;background:{LINE}"></div>')
for v in (0, 2000, 4000, 6000, 8000, 10000):
    o.append(p(f"position:absolute;left:{X0 + v * SCL - 50:.0f}px;top:540px;width:100px;text-align:center;font-family:{MONO};font-size:22px;color:{GRAY}", f"{v:,}", fade(1)))
for v, col, lab in ((107, ERR, "실패 107"), (5700, TIME, "5,700"), (10546, TIME, "10,546")):
    o.append(dot(X0 + v * SCL, 500, lab, col, rise(1), fs=26))
o.append(f'<div{fade(2)} style="position:absolute;left:{X0 + 8123 * SCL - 2:.0f}px;top:300px;width:4px;height:202px;background:{OK}"></div>')
o.append(label(X0 + 8123 * SCL, 280, "성공한 두 요청의 평균 8,123ms", OK, 2, size=30))
o.append(f'<div{fade(3)} style="position:absolute;left:{X0 + 5451 * SCL - 2:.0f}px;top:590px;width:4px;height:110px;background:{GRAY}"></div>')
o.append(label(X0 + 5451 * SCL, 720, "세 요청의 평균 5,451ms", GRAY, 3, size=30))
o.append(caption(820, "실패한 요청은 따로 세고, 시간은 가운데 값과 느린 쪽 값을 함께 봐요.", 3))
d.save("median", o, "세 요청의 시간을 선 위에 표시했어요. 성공한 두 요청만 평균을 내면 8123ms예요. 그런데 107ms 만에 실패한 요청까지 넣으면 평균이 5451ms로 내려가요. 실패가 늘수록 서비스가 빨라진 것처럼 보일 수 있다는 뜻이에요. 그래서 실패한 요청은 실패율로 따로 세고, 시간은 성공한 요청만으로 계산해요. 평균은 아주 느린 요청 하나에도 크게 달라져요. 요청이 충분히 쌓이면 평균 대신 가운데 값과, 빠른 순서로 정렬했을 때 95% 위치에 있는 값을 함께 봐요. 이 값을 p95라고 하고, FastAPI 과목의 부하 테스트에서도 써요. 여기서는 요청이 세 개뿐이라 계산하는 방법만 익혀요. 평균은 화면에 있는 세 숫자로 계산한 값이에요.")

# =====================================================================================================================
# part 5: 실제 상황
# =====================================================================================================================
o = d.page("exporters", "5. 실제 상황", "추적 화면으로 보내는 exporter 추가하기")
o.append(nbox(96, 415, 420, 160, "같은 구간", TIME, "traced_rag.py 그대로", order=1, fs=34, mono=False))
EXP = [("MemoryExporter", "실습에서 쓰는 파이썬 리스트", GRAY), ("OTLPSpanExporter", "Jaeger, Grafana Tempo의 추적 화면", TIME), ("LLM 전용 도구", "LangSmith처럼 OpenTelemetry를 받는 곳", A)]
for k, (h, s, col) in enumerate(EXP):
    y = 230 + k * 190
    o.append(arrow(524, 495, 760, y + 75, col, 2 + k, 4, 16))
    o.append(nbox(770, y, 1054, 150, h, col, s, order=2 + k, fs=34))
o.append(caption(820, "요청이 많으면 오류와 느린 요청은 모두, 정상 요청은 일부만 남기기도 해요.", 5))
o.append(p(f"position:absolute;left:96px;top:884px;font-family:{MONO};font-size:28px;font-weight:700;color:{TIME};white-space:nowrap", "provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))", fade(5)))
d.save("exporters", o, "실습에서는 끝난 구간을 파이썬 리스트에 모아서 직접 출력했어요. 프로그램이 끝나면 사라지니까 실무에서는 Jaeger나 Grafana Tempo처럼 추적을 저장하고 보여 주는 서비스로 보내요. telemetry.py에 import 두 줄과 화면 맨 아래의 한 줄을 추가하면 되고, traced_rag.py는 고치지 않아요. 이름에 있는 OTLP는 OpenTelemetry의 기록을 네트워크로 보낼 때 쓰는 규칙이에요. MemoryExporter는 지우지 말고 그대로 둬요. show_trace가 그 안의 spans 리스트를 읽어서, 지우면 첫 요청에서 멈춰요. SimpleSpanProcessor는 구간이 끝날 때마다 하나씩 보내고, BatchSpanProcessor는 모아 두었다가 한꺼번에 보내요. 네트워크로 보낼 때는 요청이 기다리지 않게 모아서 보내는 쪽을 써요. 요청이 아주 많아지면 저장 비용도 커져서, 오류가 난 추적과 느린 추적은 모두 남기고 정상 추적은 일부만 남기기도 해요. 이것을 샘플링이라고 해요.", part=("p5", "실제 상황"))

o = d.page("tools_cmp", "5. 실제 상황", "LangSmith는 LLM 단계를, OpenTelemetry는 서비스 전체를 재요")
TC_ = [["재는 것", "모델, 도구, 체인의 단계", "웹 서버, DB, 모델을 모두", "요청 하나의 결과"],
       ["보는 곳", "LangSmith 화면", "Jaeger, Grafana 등", "파일, 로그 저장소"],
       ["잘하는 것", "프롬프트와 답을 단계별로 보기", "서비스를 오간 시간 이어 보기", "실패율, 느린 요청 계산"],
       ["조심할 것", "고객의 글이 저장돼요", "속성에 개인정보 넣지 않기", "보관 기간 정하기"]]
o.append(table(96, 220, 1728, [("", 300), ("LangSmith", 460), ("OpenTelemetry", 520), ("JSON 기록", 448)], TC_, fs=28, rowh=120,
               colors={(3, 1): ERR, (3, 2): ERR, (3, 3): ERR}, attrs=STAGGER(1, 90)))
o.append(caption(220 + table_h(TC_, 120) + 40, "셋은 보는 범위가 달라서 함께 쓰기도 해요.", 2))
d.save("tools_cmp", o, "LangChain과 LangGraph 7강에서 쓴 LangSmith와 오늘 만든 기록을 비교해요. LangSmith는 LLM을 쓰는 프로그램에 맞춘 도구라서 프롬프트와 답, 도구 호출을 단계별로 보기 좋아요. 대신 고객의 글이 저장될 수 있어서 7강에서 전화번호를 가리고 보냈어요. OpenTelemetry는 모델뿐 아니라 웹 서버와 데이터베이스까지 같은 방식으로 재요. 웹 서버에서 요청을 받는 함수가 맨 바깥 구간을 시작하고 그 안에서 answer를 호출하면, 웹 요청부터 모델 호출까지 하나의 추적으로 이어져요. JSON 한 줄 기록은 많은 요청을 모아서 실패율과 시간을 계산할 때 써요. 세 가지 모두 얼마나 오래 보관할지와 누가 볼 수 있는지를 정해 둬야 해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ResponseError: model 'qwen3:14b' not found (status code: 404)", "내려받지 않은 모델 이름이에요", "ollama list로 이름을 확인해요. 운영에서는 5강처럼 다른 모델로 넘겨요"],
           ["구간이 하나도 나오지 않아요", "set_tracer_provider보다 먼저 구간을 시작했거나 exporter가 없어요", "telemetry.py처럼 등록부터 해요"],
           ["자식 구간이 맨 위에 따로 나와요", "with 블록 밖에서 구간을 시작했어요", "rag.answer 블록 안으로 들여 써요"],
           ["실패한 요청의 기록이 없어요", "오류가 나서 기록하는 줄까지 가지 못했어요", "try/except로 감싸고 기록은 그 뒤에서 남겨요"],
           ["psycopg.OperationalError: … Connection refused", "vdb 컨테이너가 꺼져 있어요", "docker start vdb"]],
          "실습하면서 만날 수 있는 오류와 증상이에요. 첫 줄과 마지막 줄은 실제 오류 메시지이고, 가운데 세 줄은 오류 없이 결과만 이상하게 나오는 경우예요. 자식 구간이 부모 아래로 들어가지 않으면 with 블록의 들여쓰기부터 확인해요.", rowh=112)
d.recap([("느린 단계를 찾을 때", "구간", 'with tracer.start_as_current_span("embed"):', TIME),
         ("토큰 수를 함께 남길 때", "set_attribute", 'span.set_attribute("tokens.output", 28)', TOK),
         ("실패한 단계를 표시할 때", "record_exception", "root.record_exception(error)", ERR),
         ("모든 요청을 한 줄씩 남길 때", "jsonl", 'open(LOG_FILE, "a") + json.dumps(record)', OK),
         ("로그에서 추적을 찾을 때", "trace_id", "root.get_span_context().trace_id", SET),
         ("실패율과 시간을 계산할 때", "analyze.py", "실패율, 가장 느린 값, 가운데 값", OK)],
        "다음 강의에서는 프롬프트를 고칠 때마다 평가 점수를 자동으로 재고, 점수가 내려가면 검사를 실패로 끝내요.",
        "오늘 배운 것을 언제 쓰는지 정리할게요. 느린 단계를 찾으려면 with 블록으로 구간을 나눠서 시간을 재고, 토큰 수 같은 값은 set_attribute로 함께 남겨요. 실패는 record_exception과 set_status로 구간에 표시해요. 요청이 끝나면 JSON 한 줄을 남기고, 요청 번호와 추적 번호를 적어서 나중에 추적을 찾아가요. 기록이 쌓이면 실패율과 가운데 값을 계산해요. 답 검사에서 문제가 나온 요청은 평가 질문에 추가하고, 다음 강의에서 그 평가를 자동으로 실행해요.")
d.cheatsheet("추적과 로그의 코드와 용어",
             ("코드", TIME, [("TracerProvider()", "추적 준비하기"), ("get_tracer(\"이름\")", "구간을 만드는 객체"), ("start_as_current_span", "with로 구간 시작하기"),
                           ("set_attribute(키, 값)", "구간에 값 기록하기"), ("record_exception", "구간에 오류 기록하기"), ("uuid4().hex[:8]", "요청 번호 만들기")]),
             ("용어", SET, [("구간 (span)", "작업 하나의 이름과 걸린 시간, 속성"), ("추적 (trace)", "요청 하나에 속한 구간 전체"), ("로그 (log)", "요청이 끝날 때 남기는 한 줄"),
                           ("exporter", "끝난 구간을 보내는 클래스"), ("가운데 값", "순서대로 놓았을 때 중간에 있는 값"), ("JSON Lines", "한 줄에 JSON 하나, .jsonl")]),
             "왼쪽은 오늘 쓴 코드이고, 오른쪽은 오늘 나온 용어예요. 추적 화면에서는 구간을 span, 추적을 trace라고 영어로 적는 경우가 많으니 함께 기억해 두세요.", kw=(370, 300))

PARTS = [("Lightbulb", Q, "들어가기", "slow", "big"), ("Activity", TIME, "구간 재기", "setup", "no_try"), ("Database", OK, "요청 기록", "record_code", "ids"),
         ("Search", TOK, "기록 읽기", "analyze_code", "median"), ("Star", SET, "실제 상황", "exporters", "tools_cmp")]
WANT = ["cover", "toc", "slow", "trace_vs_log", "big", "setup", "span_code", "tree", "attrs", "two_req", "error_span", "no_try",
        "record_code", "jsonl", "keep_out", "ids", "analyze_code", "analyze_out", "median", "exporters", "tools_cmp", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 답이 늦다는 문의를 받았는데 전체 시간만 남아 있어서 원인을 찾지 못하는 상황을 봐요. 2파트에서 OpenTelemetry로 단계마다 시간을 재고, 실패한 단계도 표시해요. 3파트에서는 요청마다 JSON 한 줄을 남기면서 기록하지 않을 값을 정하고, 4파트에서 그 기록으로 실패율과 가운데 값을 계산해요. 5파트에서는 추적을 실제 화면으로 보내는 방법과 LangSmith와의 차이를 알아봐요.")
