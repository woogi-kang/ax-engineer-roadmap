"""Generates every slide of "추적과 로그" (LLM 운영 2강) and slides/deck.json.

Story: a customer says the answer was slow, and the one line we kept says 4,143ms and nothing more. Part 1 sets up
that scene, tells a trace (one request in detail) from a log (many requests counted) and draws the big picture.
Part 2 measures RAG 5강's answer() in spans with OpenTelemetry: setup, the four child spans, attributes, two requests,
a failed span, and what happens without try/except. Part 3 is the JSON line per request: the code, the three lines,
what never goes into it, and the ids that join a line to its trace. Part 4 reads the lines (failure rate, slowest,
median) and why the mean misleads. Part 5 sends spans to a real screen and compares OpenTelemetry with LangSmith.

Real output: tools/gen_responses.py (README answers, 171-01..02) and tools/gen_slides_extra.py (171-03, a request
without try/except), Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b, pgvector pg18 and
opentelemetry-sdk 1.46.2 on 2026-12-21. The waterfall bars and the mean on the median slide are drawn or computed from
those numbers, and the notes say so.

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
RUNN = (" 출력은 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b, pgvector, opentelemetry-sdk 1.46.2로"
        " 실제로 받은 결과예요. 시간은 컴퓨터마다 크게 달라요.")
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
TREE = [("rag.answer", 4143, 0, 0), ("embed", 35, 1, 0), ("db.search", 5, 1, 35), ("llm.generate", 4103, 1, 40), ("validate", 0, 1, 4143)]
for k, (name, ms, depth, start) in enumerate(TREE):
    y = 290 + k * 92
    art.append(p(f"position:absolute;left:{1120 + depth * 30}px;top:{y}px;font-family:{MONO};font-size:28px;font-weight:700;color:#DCE6FF;white-space:pre",
                 e(name), rise(1) + DELAY(k * 80)))
    w = max(6, ms * 0.13)
    art.append(f'<div{WIPE(2)}{DELAY(k * 90)} style="position:absolute;left:{1120 + start * 0.13:.0f}px;top:{y + 44}px;width:{w:.0f}px;height:20px;border-radius:6px;'
               f'background:{"#C4B2FF" if name in ("rag.answer", "llm.generate") else "#8B949E"}"></div>')
art.append(p(f"position:absolute;left:1120px;top:770px;font-family:{MONO};font-size:30px;font-weight:700;color:#C4B2FF", "4,143ms 중 4,103ms", fade(3)))
d.cover(["추적과 로그"], ["요청 하나는 구간으로 나눠 재고,", "모든 요청은 한 줄씩 남겨요"], art,
        "손님이 답이 너무 늦다고 하거나 엉뚱한 답이 나왔다고 하면, 그 요청 한 번에 무슨 일이 있었는지 다시 볼 수 있어야 해요. 오늘은 RAG 5강에서 만든 답하기를 임베딩, 찾기, 모델, 검사 네 단계로 나눠 시간을 재요. 오른쪽 막대가 오늘 실제로 잰 요청 하나예요. 4초 남짓 중 거의 전부가 모델 부르기였어요. 그리고 요청마다 JSON 한 줄을 남겨서 실패율과 느린 요청을 셈하고, 그 기록에 손님 글을 남기지 않는 방법도 봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("slow", "1. 들어가기", "전체 시간만 남기면 4초가 어디서 걸렸는지 몰라요")
o.append(chip(96, 220, "손님 문의 · 와이파이를 물어봤는데 답이 너무 늦어요", Q, rise(1), fs=30, mono=False))
rows = out_rows(L[6], "json")
t = Term(96, 330, 1728, rows, fs=32, title="requests.jsonl · 그 요청의 기록 한 줄", sid="slow")
o.append(t.html())
o.append(t.box(2, None, '"latency_ms": 4143', lt(TIME), pad=2))
by = 330 + t.h + 70
for k, (name, col) in enumerate((("embed", GRAY), ("db.search", GRAY), ("llm.generate", GRAY), ("validate", GRAY))):
    o.append(chip(96 + k * 440, by, name + " ?", col, rise(3) + DELAY(k * 80), fs=38))
o.append(caption(by + 130, "임베딩, 찾기, 모델, 검사 중 어디가 느렸는지 이 줄로는 알 수 없어요.", 3))
d.save("slow", o, "손님이 와이파이 비밀번호를 물어봤는데 답이 너무 늦었다고 해요. 1강에서처럼 요청마다 걸린 시간을 남겨 뒀다면, 그 요청의 기록에는 4143ms라고 적혀 있어요. 4초가 넘었으니 늦은 건 맞아요. 그런데 왜 늦었는지는 몰라요. RAG 5강의 답하기는 질문을 임베딩하고, DB에서 조각을 찾고, 모델에 보내고, 답을 검사하는 네 단계예요. 이 중 어디를 고쳐야 할지 정하려면 단계마다 시간을 따로 재야 해요. 이 기록 한 줄은 3파트에서 만드는 바로 그 줄이에요. 위의 손님 문의는 장면을 만들려고 쓴 예시예요." + RUNN, part=("p1", "들어가기"))

o = d.page("trace_vs_log", "1. 들어가기", "추적은 요청 하나를 자세히, 로그는 많은 요청을 모아 봐요")
inner = mono("rag.answer 4,143ms", 42, TIME) + "".join(mono("  " + n, 36, INK, 400) for n in ("embed 35ms", "db.search 5ms", "llm.generate 4,103ms", "validate 0ms"))
o.append(card(96, 260, 820, 380, TIME, inner, 1))
o.append(p(f"position:absolute;left:96px;top:210px;font-size:30px;font-weight:900;color:{TIME}", "추적 (trace)", fade(1)))
LOGS = [("a83d2069", "ok", "4143"), ("0e067b43", "ok", "3676"), ("75cc7de0", "error", "174")]
inner = "".join(p(f"font-family:{MONO};font-size:36px;font-weight:700;color:{ERR if s == 'error' else INK};white-space:pre", e(f"{r}  {s:<5}  {ms:>4}ms")) for r, s, ms in LOGS)
inner += p(f"font-family:{MONO};font-size:36px;color:{GRAY}", "…")
o.append(card(1004, 260, 820, 380, OK, inner, 2))
o.append(p(f"position:absolute;left:1004px;top:210px;font-size:30px;font-weight:900;color:{OK}", "로그 (log)", fade(2)))
o.append(p(f"position:absolute;left:96px;top:670px;width:820px;font-size:32px;line-height:1.45;color:{INK};word-break:keep-all", "이 요청은 어느 단계에서 느렸나, 어디서 실패했나", fade(1)))
o.append(p(f"position:absolute;left:1004px;top:670px;width:820px;font-size:32px;line-height:1.45;color:{INK};word-break:keep-all", "몇 개가 실패했나, 가장 느린 요청은 얼마인가", fade(2)))
o.append(arrow(996, 450, 924, 450, SET, 3, 5, 18))
o.append(ctag(960, 830, "기록 한 줄에 trace_id를 적어 둘을 이어요", SET, 3, size=36))
d.save("trace_vs_log", o, "오늘 남길 기록은 두 가지예요. 추적은 요청 하나를 단계로 나눠 나무처럼 보여 줘요. 맨 위 구간 아래에 단계 구간이 매달리고, 구간마다 걸린 시간이 있어요. 이 요청이 어디서 느렸는지, 어디서 실패했는지를 볼 때 써요. 로그는 요청이 끝날 때 남기는 한 줄이에요. 이런 줄이 쌓이면 몇 개가 실패했는지, 가장 느린 요청은 얼마인지를 셈해요. 로그 줄에 추적 번호를 적어 두면, 실패한 줄 하나에서 그 요청의 나무로 바로 갈 수 있어요. LangChain과 LangGraph 7강의 실행 기록 나무가 추적과 같은 생각이에요. 두 카드의 숫자는 오늘 실제로 받은 세 요청이에요." + RUNN)

o = d.page("big", "1. 들어가기", "요청 하나가 구간 다섯 개와 기록 한 줄을 남겨요")
o.append(nbox(96, 245, 300, 130, "손님 질문", Q, "와이파이 비밀번호는?", order=1, fs=30, mono=False))
o.append(arrow(404, 310, 470, 310, Q, 1, 4, 14))
o.append(f'<div{rise(2)} style="position:absolute;left:478px;top:210px;width:1346px;height:200px;box-sizing:border-box;border:4px solid {TIME};border-radius:16px"></div>')
o.append(p(f"position:absolute;left:500px;top:222px;font-family:{MONO};font-size:26px;font-weight:700;color:{TIME}", "rag.answer", fade(2)))
for k, n in enumerate(("embed", "db.search", "llm.generate", "validate")):
    o.append(nbox(500 + k * 330, 268, 312, 118, n, TIME, order=2, fs=28, attrs=DELAY(k * 90)))
o.append(arrow(800, 418, 800, 520, TIME, 3, 4, 14))
o.append(nbox(560, 530, 480, 130, "구간 → 내보내기", TIME, "오늘은 목록, 실무는 Jaeger·Grafana", order=3, fs=30, mono=False))
o.append(arrow(1450, 418, 1450, 520, SET, 4, 4, 14))
o.append(nbox(1210, 530, 480, 130, "JSON 한 줄", SET, "requests.jsonl에 덧붙여요", order=4, fs=30, mono=False))
o.append(arrow(1450, 668, 1450, 740, OK, 5, 4, 14))
o.append(nbox(1210, 748, 480, 120, "analyze.py", OK, "실패율, 느린 요청", order=5, fs=30))
o.append(label(800, 474, "2파트", GRAY, 3, size=22, mono=False))
o.append(label(1450, 474, "3파트", GRAY, 4, size=22, mono=False))
o.append(label(1450, 704, "4파트", GRAY, 5, size=22, mono=False))
d.save("big", o, "오늘의 큰 그림이에요. 손님 질문이 들어오면 rag.answer라는 맨 위 구간이 열리고, 그 안에서 임베딩, 찾기, 모델 부르기, 검사가 각각 자기 구간을 열고 닫아요. 끝난 구간은 내보내기 부품으로 가요. 수업에서는 파이썬 목록에 모으고, 실무에서는 Jaeger나 Grafana 같은 화면으로 보내요. 요청이 끝나면 JSON 한 줄을 requests.jsonl 파일에 덧붙여요. 그 파일을 analyze.py가 읽어서 실패율과 느린 요청을 셈해요. 2파트가 구간, 3파트가 기록 한 줄, 4파트가 기록 읽기예요.")

# =====================================================================================================================
# part 2: 구간 재기
# =====================================================================================================================
o = d.page("setup", "2. 구간 재기", "준비는 한 번, 끝난 구간은 내보내기 부품이 받아요")
c = Code(96, 200, 1728, src("telemetry.py", 1, 21), title="telemetry.py", lang="py", fs=20, sid="setup")
o.append(c.html())
o.append(c.band(1, 5, 13, OK, 0.14))
o.append(c.tag(1, 5, "끝난 구간을 목록에 모아요", OK))
o.append(c.lsp(2, 16, 4))
o.append(c.tag(2, 18, "구간이 끝날 때마다 exporter로 보내요", TIME))
o.append(c.tag(3, 20, "구간을 만드는 도구, 이름은 서비스 이름", TIME))
o.append(lspot_off(3))
o.append(why("구간을 어디로 보낼지는 내보내기 부품이 정해요. 화면으로 보낼 때는 하나 더 붙여요", 4))
d.save("setup", o, "telemetry.py는 OpenTelemetry를 한 번 준비해요. OpenTelemetry는 구간과 추적을 만드는 표준 도구예요. 위의 MemoryExporter는 우리가 만든 내보내기 부품이에요. 끝난 구간을 받아 spans 목록에 모아 둬요. 아래 네 줄이 준비예요. TracerProvider를 만들고, 구간이 끝날 때마다 바로 exporter로 넘기는 SimpleSpanProcessor를 붙이고, 이 provider를 전체에 등록해요. 마지막 줄의 get_tracer로 구간을 열 도구를 받아요. 실무에서는 Jaeger나 Grafana로 보내는 부품을 하나 더 붙여요. 구간을 여는 코드는 그대로 둬요. MemoryExporter를 지우고 그 자리에 넣으면, 구간 나무를 찍는 show_trace가 spans 목록을 못 찾아서 멈춰요.", part=("p2", "구간 재기"))

o = d.page("span_code", "2. 구간 재기", "with 블록 안에서 연 구간은 바깥 구간의 자식이 돼요")
c = Code(96, 200, 1728, src("traced_rag.py", 24, 50), title="traced_rag.py", lang="py", fs=17, sid="span_code")
o.append(c.html())
o.append(c.mark(1, 0, 'tracer.start_as_current_span("rag.answer")', TIME))
o.append(c.tag(1, 0, "부모 구간", TIME))
for k, n in enumerate(('"embed"', '"db.search"', '"llm.generate"', '"validate"')):
    i = c.find(n)
    o.append(c.mark(2, i, f"tracer.start_as_current_span({n})", TIME, alpha=0.25))
o.append(c.tag(2, c.find('"embed"'), "자식 구간 넷", TIME))
for n in ('"rows"', '"tokens.input"', '"tokens.output"', '"problems"'):
    i = c.find(n)
    o.append(c.under(3, i, c.lines[i].strip(), lt(TOK), width=3))
d.save("span_code", o, "traced_rag.py의 answer는 RAG 5강의 answer를 그대로 두고 단계마다 with 블록으로 감쌌어요. 맨 바깥 with가 rag.answer 구간을 열어요. 그 안에서 연 embed, db.search, llm.generate, validate 구간은 저절로 rag.answer의 자식이 돼요. with 블록에 들어갈 때 구간이 시작하고, 나올 때 끝나요. 그래서 시간을 직접 빼서 셈할 필요가 없어요. validate의 if는 5강에도 있는 줄이에요. 모델이 같은 글자를 되풀이하면 num_predict 500에서 잘리는데, 그 답은 읽지 않고 없음 문장으로 바꿔요. parse는 답을 읽는 함수인데, 깨진 답의 오류 문장에서 답 글자를 빼요. 파란 밑줄은 구간에 값을 붙이는 set_attribute예요. 찾은 조각 수, 입력과 출력 토큰 수, 검사에서 나온 문제 수를 붙였어요. 오류 처리는 조금 뒤에 따로 봐요.")

o = d.page("tree", "2. 구간 재기", "모델 부르기가 4,143ms 중 4,103ms예요")
rows = [("cmd", "uv run traced_rag.py")] + out_rows("\n".join(L[0:6]))
t = Term(96, 200, 1728, rows, fs=30, title="터미널 · 첫 번째 질문", sid="tree")
o.append(t.html())
o.append(t.tag(1, 2, "부모", TIME))
o.append(t.mark(2, 3, "35ms", TIME))
o.append(t.mark(2, 4, "5ms", TIME))
o.append(t.mark(3, 5, "4,103ms", TIME))
by = 200 + t.h + 60
SC = 1494 / 4143
WF = [("rag.answer", 0, 4143), ("embed", 0, 35), ("db.search", 35, 5), ("llm.generate", 40, 4103), ("validate", 4143, 0)]
for k, (n, s_, ms) in enumerate(WF):
    y = by + k * 54
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:220px;font-family:{MONO};font-size:25px;line-height:36px;font-weight:700;color:{SUB};white-space:pre", e(n), fade(4)))
    o.append(f'<div{WIPE(4)}{DELAY(k * 80)} style="position:absolute;left:{324 + s_ * SC:.0f}px;top:{y}px;width:{max(5, ms * SC):.0f}px;height:36px;border-radius:6px;background:{TIME if n in ("rag.answer", "llm.generate") else GRAY}"></div>')
d.save("tree", o, "traced_rag.py를 돌리면 요청마다 구간 나무가 찍혀요. 맨 위 rag.answer가 4143ms, 그 아래 들여 쓴 줄이 자식 구간이에요. 임베딩 35ms, DB 찾기 5ms, 검사는 1ms도 안 걸렸어요. 모델 부르기가 4103ms로 거의 전부예요. 그러니 늦다는 문의를 받으면 DB 인덱스가 아니라 모델 쪽을 봐야 해요. 답 길이를 줄이거나, 더 작은 모델을 쓰거나, 1강의 캐시를 쓰는 쪽이에요. 아래 막대는 이 숫자를 단계 순서대로 이어 붙여 그린 그림이에요. 이 그림이 Jaeger 같은 화면이 보여 주는 모양이에요." + RUNN)

o = d.page("attrs", "2. 구간 재기", "set_attribute로 붙인 값이 구간 옆에 함께 찍혀요")
c = Code(96, 200, 1728, src("traced_rag.py", 35, 43), title="traced_rag.py", lang="py", fs=22, sid="attrs")
o.append(c.html())
rows = out_rows("\n".join(L[3:5]))
ty = 200 + c.h + 90
t = Term(96, ty, 1728, rows, fs=30, title="터미널", sid="attrs")
o.append(t.html())
xi, yi, wi, hi = c.word(c.find('"tokens.input"'), 'span.set_attribute("tokens.input", response.prompt_eval_count)')
xo, yo, wo, ho = t.word(1, "tokens.input=305, tokens.output=33")
o.append(c.mark(1, c.find('"tokens.input"'), 'span.set_attribute("tokens.input", response.prompt_eval_count)', TOK))
o.append(c.mark(1, c.find('"tokens.output"'), 'span.set_attribute("tokens.output", response.eval_count)', TOK))
o.append(t.mark(1, 1, "tokens.input=305, tokens.output=33", TOK))
x0_, y0_, x1_, y1_ = xi + wi + 14, yi + hi / 2, xo + wo + 14, yo + ho / 2  # down the free space right of both lines
o.append(f'<svg{fade(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{lt(TOK)}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
         f'<path d="M{x0_:.0f},{y0_:.0f} C{x0_ + 170:.0f},{y0_ + 20:.0f} {x1_ + 170:.0f},{y1_ - 20:.0f} {x1_:.0f},{y1_:.0f}"/><path d="M{x1_ + 20:.0f},{y1_ - 13:.0f} L{x1_:.0f},{y1_:.0f} L{x1_ + 22:.0f},{y1_ + 8:.0f}"/></g></svg>')
o.append(t.tag(3, 0, "앞 장 db.search 구간의 값", GRAY))
o.append(caption(ty + t.h + 40, "속성은 키와 값이에요. 구간을 찾을 때 \"토큰이 1,000개 넘는 요청\"처럼 거를 수 있어요.", 3))
d.save("attrs", o, "llm.generate 구간 블록만 키워 봤어요. 모델을 부른 뒤 응답의 prompt_eval_count와 eval_count를 set_attribute로 구간에 붙였어요. 그 값이 아래처럼 구간 줄 옆에 tokens.input=305, tokens.output=33으로 찍혀요. 바로 위 db.search 줄의 rows=3도 같은 방법으로 붙인 값이에요. 시간만 보면 4초가 걸렸다는 것만 알지만, 토큰 수를 같이 보면 왜 4초인지가 보여요. 실무 화면에서는 이 속성으로 구간을 거를 수 있어서, 출력 토큰이 많은 요청만 모아 보는 것도 돼요." + RUNN)

o = d.page("two_req", "2. 구간 재기", "두 질문 모두 시간 대부분이 llm.generate예요")
t1 = Term(96, 200, 1728, out_rows("\n".join(L[0:6])), fs=24, title="터미널 · 첫 번째", sid="two_req")
t2 = Term(96, 200 + t1.h + 30, 1728, out_rows("\n".join(L[8:14])), fs=24, title="터미널 · 두 번째", sid="two_req")
o += [t1.html(), t2.html()]
o.append(t1.rows_band(1, 4, 4, TIME, 0.25))
o.append(t2.rows_band(1, 4, 4, TIME, 0.25))
o.append(t1.box(2, 2, "35ms", lt(TIME), pad=6))
o.append(t2.box(2, 2, "179ms", lt(TIME), pad=6))
o.append(caption(200 + t1.h + 30 + t2.h + 40, "임베딩은 35ms와 179ms로 들쭉날쭉해도, 모델 3~4초에 비하면 작아요.", 3))
d.save("two_req", o, "두 번째 질문 주차할 곳 있어요도 같은 모양이에요. 전체 3676ms 중 모델 부르기가 3496ms예요. 임베딩은 첫 번째 35ms, 두 번째 179ms로 다섯 배 차이가 나요. 같은 컴퓨터에서 같은 모델을 불러도 그때그때 달라요. 그래서 요청 하나만 보고 판단하지 않고, 4파트에서 여러 요청을 모아 셈해요. 두 번째 질문은 매뉴얼에 주차 이야기가 없어서 RAG 5강처럼 모른다는 답을 냈고, 기록의 sources가 비어 있어요. 응답 시간과는 상관없지만 3파트 기록에서 다시 봐요." + RUNN)

o = d.page("error_span", "2. 구간 재기", "실패한 구간에는 [오류]와 그 까닭이 붙어요")
rows = out_rows("\n".join(L[16:21]))
t = Term(96, 200, 1728, rows, fs=28, title="터미널 · 받지 않은 모델로 보낸 요청", sid="error_span", tid="errterm")
o.append(t.html())
o.append(t.box(1, 4, "[오류] ResponseError: model 'qwen3:14b' not found (status code: 404)", lt(ERR), pad=6))
o.append(shake(1, "errterm"))
o.append(t.mark(2, 1, "[오류] ResponseError", ERR))
o.append(t.mark(3, 2, "168ms", TIME))
o.append(t.mark(3, 3, "1ms", TIME))
c = Code(96, 200 + t.h + 40, 1728, src("traced_rag.py", 53, 56), title="traced_rag.py", lang="py", fs=28, sid="error_span")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
o.append(c.mark(2, 1, "root.record_exception(error)", ERR))
o.append(c.mark(2, 2, "trace.StatusCode.ERROR", ERR))
o.append(caption(200 + t.h + 40 + c.h + 40, "실패한 요청도 임베딩과 찾기는 이미 돌았어요. 그 비용은 이미 썼다는 뜻이에요.", 3))
d.save("error_span", o, "세 번째 요청은 일부러 받지 않은 모델 이름 qwen3:14b로 보냈어요. llm.generate 구간이 4ms 만에 404 오류로 끝났고, 그 줄과 맨 위 rag.answer 줄에 오류 표시가 붙었어요. 아래 except 블록이 한 일이에요. record_exception으로 오류 내용을 구간에 적고, set_status로 이 구간이 실패했다고 표시해요. llm.generate 구간의 오류 문장은 OpenTelemetry가 with 블록을 빠져나가는 오류를 보고 저절로 붙였어요. 실패한 요청에서도 임베딩 168ms와 DB 찾기는 이미 돌았어요. 클라우드 임베딩이라면 그 값은 이미 나갔어요." + RUNN)

NO_TRY = re.search(r"NO_TRY = '''(.*?)'''", open(os.path.join(HERE, "gen_slides_extra.py"), encoding="utf-8").read(), re.S).group(1).replace("\\\\n", "\\n")
o = d.page("no_try", "2. 구간 재기", "try/except가 없으면 프로그램이 멈추고 기록도 안 남아요")
c = Code(96, 200, 1728, NO_TRY, title="no_try.py", lang="py", fs=21, sid="no_try")
o.append(c.html())
o.append(c.mark(1, c.find("ollama.chat"), 'model="qwen3:14b"', ERR))
o.append(c.band(2, c.find("with open"), c.find("f.write"), GRAY, 0.3))
o.append(c.tag(2, c.find("with open"), "여기까지 오지 못해요", GRAY))
rows = [("cmd", "uv run no_try.py")] + out_rows(O("171-03"))
rows = [(("cmd" if r[1].startswith("$ ") else r[0]), r[1][2:] if r[1].startswith("$ ") else r[1]) for r in rows]
ty = 200 + c.h + 24
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 24), title="터미널 (빈 폴더에서)", sid="no_try")
o.append(t.html())
o.append(t.mark(3, t.find("No such file"), "No such file or directory", ERR))
o.append(why("실패한 요청이야말로 기록이 필요해서, try로 감싸고 기록은 except 뒤에서 남겨요", 4))
d.save("no_try", o, "try/except가 없으면 어떻게 되는지 짧은 파일로 확인했어요. 받지 않은 모델을 부르는 줄에서 ResponseError가 나면 파이썬은 거기서 프로그램을 멈춰요. 그 아래 기록을 남기는 줄까지 가지 못해서 requests.jsonl 파일이 아예 생기지 않았어요. 정작 문제가 된 요청의 기록이 없는 거예요. 서버라면 이 요청 하나가 실패해도 다음 요청은 받아야 하니, 더더욱 감싸서 처리해야 해요. traced_rag.py는 try 안에서 단계를 돌리고, 성공이든 실패든 with 블록이 끝난 뒤에 한 줄을 남겨요. 화면은 빈 폴더에서 돌린 거예요. 앞에서 traced_rag.py를 돌린 폴더라면 ls가 파일 이름을 찍어요. 그때는 줄 수를 세는 wc -l requests.jsonl을 앞뒤로 쳐서 숫자가 그대로인지 봐요. 트레이스백 가운데 줄은 줄였고, ls 오류 문장은 리눅스 것이라 Mac에서는 조금 달라요. 이 출력은 슬라이드용으로 tools/gen_slides_extra.py에서 받았어요." + RUNN)

# =====================================================================================================================
# part 3: 요청 기록
# =====================================================================================================================
o = d.page("record_code", "3. 요청 기록", "요청이 끝나면 JSON 한 줄을 파일 끝에 덧붙여요")
c1 = Code(96, 200, 1728, src("traced_rag.py", 19, 23), title="traced_rag.py", lang="py", fs=20, sid="record_code")
c2 = Code(96, 200 + c1.h + 20, 1728, src("traced_rag.py", 51, 62), title="traced_rag.py", lang="py", fs=20, sid="record_code")
o += [c1.html(), c2.html()]
o.append(c1.mark(1, 3, '"question_chars": len(question)', Q))
o.append(c1.mark(1, 2, "uuid.uuid4().hex[:8]", SET))
o.append(c2.mark(2, c2.find('"latency_ms"'), 'record["latency_ms"]', TIME))
o.append(c2.mark(2, c2.find('"trace_id"'), 'record["trace_id"]', SET))
i = c2.find("with open")
o.append(c2.mark(3, i, '"a"', OK))
o.append(c2.tag(3, i, "a는 덧붙이기", OK))
o.append(c2.mark(3, i + 1, "json.dumps(record, ensure_ascii=False)", OK))
d.save("record_code", o, "기록 한 줄은 요청이 시작할 때 사전으로 만들어 채워 나가요. 맨 처음에 uuid4로 겹치지 않는 요청 번호를 만들고, 질문은 글자 대신 len으로 길이만 넣어요. 성공하면 update로 상태, 출처, 토큰 수를 더하고, 실패하면 except에서 상태 error와 오류 종류를 더해요. 어느 쪽이든 마지막에 걸린 시간과 추적 번호를 넣어요. 그리고 파일을 a, 덧붙이기로 열어 JSON 한 줄을 끝에 써요. ensure_ascii=False는 한글을 그대로 쓰라는 뜻이에요. 한 줄에 요청 하나라서 이런 파일을 JSON Lines, 확장자 jsonl이라고 불러요. 파일을 덧붙여 쓰는 방법은 FastAPI 1강에서 봤어요.", part=("p3", "요청 기록"))

o = d.page("jsonl", "3. 요청 기록", "세 요청이 세 줄로 남았고, 실패한 요청도 한 줄이에요")
rows = out_rows("\n".join([L[6], L[14], L[21]]), "json")
t = Term(96, 200, 1728, rows, fs=27, lh=1.8, title="requests.jsonl", sid="jsonl")
o.append(t.html())
o.append(t.mark(1, None, '"question_chars": 18', Q))
o.append(t.mark(1, None, '"question_chars": 10', Q))
o.append(t.mark(1, None, '"question_chars": 15', Q))
o.append(t.mark(2, None, '"latency_ms": 4143', TIME))
o.append(t.mark(2, None, '"latency_ms": 3676', TIME))
o.append(t.mark(3, None, '"status": "error"', ERR))
o.append(t.mark(3, None, '"sources": []', GRAY))
o.append(caption(200 + t.h + 50, "질문 글자는 어디에도 없어요. 18, 10, 15라는 길이만 남았어요.", 4))
d.save("jsonl", o, "세 요청이 끝난 뒤 requests.jsonl에는 세 줄이 있어요. 줄마다 요청 번호, 질문 길이, 모델, 상태, 걸린 시간, 추적 번호가 있어요. 성공한 줄에는 출처, 검사 문제, 토큰 수가 더 있고, 실패한 줄에는 오류 종류와 문장이 있어요. 두 번째 줄의 sources가 빈 목록인 건 주차 이야기가 매뉴얼에 없어서 모른다고 답했기 때문이에요. 이런 줄을 모아 보면 매뉴얼에 없는 질문이 얼마나 오는지도 셈할 수 있어요. 질문 글자 대신 18, 10, 15라는 길이만 남겼어요. 다음 장에서 그 까닭을 봐요. 이 세 줄은 traced_rag.py가 파일에 쓰면서 화면에도 찍은 내용이에요." + RUNN)

o = d.page("keep_out", "3. 요청 기록", "기록에는 손님을 알아볼 수 있는 값을 남기지 않아요")
KO = [["요청 번호, 추적 번호, 모델 이름", "질문 글자, 답 글자"], ["걸린 시간, 단계별 시간, 토큰 수", "전화번호, 이름, 주소"],
      ["상태, 실패 까닭 (오류 종류와 짧은 문장)", "API 키, 비밀번호"], ["출처 id, 검사에서 나온 문제", "손님을 알아볼 수 있는 값"]]
o.append(table(96, 220, 1728, [("남겨요", 900), ("남기지 않아요", 828)], KO, fs=32, rowh=120,
               colors={(r, 1): ERR for r in range(4)} | {(r, 0): OK for r in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(220 + table_h(KO, 120) + 50, "기록은 여러 사람이 오래 봐요. 손님 글은 그 사람들 모두에게 보여도 되는 값이 아니에요.", 2))
d.save("keep_out", o, "기록에 무엇을 남기고 무엇을 남기지 않을지 정해요. 왼쪽은 문제를 찾는 데 필요한 값이에요. 오른쪽은 남기지 않아요. 질문과 답 글자에는 손님이 쓴 전화번호나 이름이 섞여 있을 수 있어요. 기록은 개발자, 운영하는 사람, 화면 서비스 회사까지 여러 사람이 오래 보는데, 손님은 거기에 자기 글이 남는 데 동의한 적이 없어요. API 키와 비밀번호가 기록에 들어가면 그 자체로 사고예요. 그래서 오늘 코드는 질문을 len으로 길이만 남겼어요. 꼭 글자가 필요하면 4강처럼 개인정보를 가린 뒤에 남기고, 보관 기간과 볼 수 있는 사람을 정해요. LangChain과 LangGraph 7강에서 실행 기록의 전화번호를 가렸던 것과 같은 까닭이에요.")

o = d.page("ids", "3. 요청 기록", "요청 번호로 기록 한 줄과 그 요청의 추적을 이어요")
inner = (mono('"request_id": "75cc7de0",', 34, SET) + mono('"status": "error",', 34, ERR) + mono('"latency_ms": 174,', 34, INK, 400) + mono('"trace_id": "ec1e64547ac0"', 34, SET))
o.append(card(96, 260, 780, 300, OK, inner, 1, ' id="logcard"'))
o.append(p(f"position:absolute;left:96px;top:210px;font-size:28px;font-weight:900;color:{OK}", "로그 한 줄 (requests.jsonl)", fade(1)))
inner = (mono("rag.answer 174ms", 34, ERR) + mono("  request.id=75cc7de0", 34, SET) + mono("  embed 168ms", 34, INK, 400) + mono("  llm.generate 4ms [오류]", 34, ERR))
o.append(card(1044, 260, 780, 300, TIME, inner, 2))
o.append(p(f"position:absolute;left:1044px;top:210px;font-size:28px;font-weight:900;color:{TIME}", "추적 (구간 나무)", fade(2)))
o.append(arrow(884, 308, 1036, 364, SET, 2, 4, 16))
c = Code(96, 620, 1728, "request_id = uuid.uuid4().hex[:8]\nroot.set_attribute(\"request.id\", request_id)\nrecord[\"trace_id\"] = format(root.get_span_context().trace_id, \"032x\")[:12]",
         title="traced_rag.py에서 세 줄", lang="py", fs=30, sid="ids")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
d.save("ids", o, "로그와 추적은 번호로 이어요. 요청 번호는 uuid4로 만든 무작위 글자 앞 8자리예요. 이 번호를 기록 한 줄에도 넣고, 맨 위 구간에도 request.id 속성으로 붙였어요. 그래서 실패한 줄에서 75cc7de0을 보고 그 요청의 구간 나무를 찾을 수 있어요. trace_id는 OpenTelemetry가 요청마다 만드는 추적 번호예요. 원래 32자리 16진수인데, 기록에는 앞 12자리만 남겼어요. 추적 화면은 32자리가 모두 있어야 찾으니, 그 화면을 쓸 때는 자르지 않고 남겨요. 손님 문의를 받으면 손님 화면이나 서버 응답에 요청 번호를 보여 주고, 그 번호로 찾아가는 방법도 많이 써요. 두 카드의 값은 세 번째 요청의 실제 출력이에요. 아래 세 줄은 traced_rag.py에서 떨어진 줄을 모은 거예요." + RUNN)

# =====================================================================================================================
# part 4: 기록 읽기
# =====================================================================================================================
o = d.page("analyze_code", "4. 기록 읽기", "기록 파일을 한 줄씩 읽어 실패율과 느린 요청을 셈해요")
c = Code(96, 200, 1728, src("analyze.py", 1, 15), title="analyze.py", lang="py", fs=22, lh=1.8, sid="analyze_code")
o.append(c.html())
o.append(c.lsp(1, 2, 1))
o.append(c.tag(1, 2, "한 줄이 사전 하나", OK))
o.append(c.lsp(2, 5, 1))
o.append(c.tag(2, 5, "빠른 순으로 늘어놓기", TIME))
o.append(c.lsp(3, 8, 2))
o.append(c.tag(3, 8, "맨 끝이 가장 느린 값, 가운데가 가운데 값", TIME))
o.append(lspot_off(4))
o.append(c.band(4, 12, 14, ERR, 0.18))
d.save("analyze_code", o, "analyze.py는 requests.jsonl을 한 줄씩 읽어 json.loads로 사전으로 바꿔요. 상태가 ok인 것과 error인 것을 나누고, 걸린 시간을 sorted로 빠른 순으로 늘어놓아요. 늘어놓은 목록의 맨 끝이 가장 느린 요청, 가운데 자리가 가운데 값이에요. 실패한 요청은 요청 번호, 추적 번호와 까닭을 찍고, 성공했지만 검사에서 문제가 나온 요청은 확인 필요로 찍어요. 실무에서는 이 일을 Grafana 같은 화면이 해 주지만, 하는 셈은 이 파일과 같아요.", part=("p4", "기록 읽기"))

o = d.page("analyze_out", "4. 기록 읽기", "세 요청 중 하나가 실패했고, 그 추적 번호가 같이 찍혀요")
rows = [("cmd", "uv run analyze.py")] + out_rows(O("171-02"))
t = Term(96, 200, 1728, rows, fs=41, lh=1.7, title="터미널", sid="analyze_out")
o.append(t.html())
o.append(t.mark(1, 1, "실패 1개 (33%)", ERR))
o.append(t.mark(2, 2, "4,143ms", TIME))
o.append(t.mark(2, 2, "3,676ms", TIME))
o.append(t.mark(3, 4, "trace ec1e64547ac0", SET))
o.append(t.tag(3, len(t.rows) - 1, "확인 필요 줄은 이번엔 없어요", GRAY, size=32))
o.append(caption(200 + t.h + 50, "로그로 몇 개가 왜 실패했는지 보고, 요청 번호로 그 하나를 자세히 봐요.", 4))
d.save("analyze_out", o, "analyze.py를 돌리면 요청 3개 중 1개가 실패해서 실패율 33%예요. 가장 느린 요청은 4143ms, 가운데 값은 3676ms예요. 출력 토큰은 성공한 두 요청을 합쳐 63개예요. 실패한 요청은 요청 번호, 추적 번호, 까닭이 한 줄에 나와요. 2파트의 구간 나무 첫 줄에 같은 요청 번호가 찍혀 있으니 그 번호로 찾아가요. 추적 번호는 Jaeger 같은 추적 화면에서 찾을 때 써요. 검사에서 문제가 나온 요청이 있었다면 확인 필요 줄이 찍혔을 텐데, 이번에는 없었어요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 와이파이 답에 sources라는 글자가 섞여서 확인 필요 줄이 하나 나왔어요. 그런 요청은 RAG 7강처럼 평가 질문으로 옮기고, 다음 강의에서 그 평가를 자동으로 돌려요." + RUNN)

o = d.page("median", "4. 기록 읽기", "평균 2,664ms는 실제 손님이 기다린 시간과 멀어요")
X0, SCL = 140, 1600 / 4500
o.append(f'<div{WIPE(1)} style="position:absolute;left:{X0}px;top:500px;width:1600px;height:4px;background:{LINE}"></div>')
for v in (0, 1000, 2000, 3000, 4000):
    o.append(p(f"position:absolute;left:{X0 + v * SCL - 40:.0f}px;top:540px;width:80px;text-align:center;font-family:{MONO};font-size:22px;color:{GRAY}", f"{v:,}", fade(1)))
for v, col, lab in ((174, ERR, "실패 174"), (3676, TIME, "3,676"), (4143, TIME, "4,143")):
    o.append(dot(X0 + v * SCL, 500, lab, col, rise(1), fs=26))
o.append(f'<div{fade(2)} style="position:absolute;left:{X0 + 2664 * SCL - 2:.0f}px;top:300px;width:4px;height:202px;background:{GRAY}"></div>')
o.append(label(X0 + 2664 * SCL, 280, "평균 2,664ms", GRAY, 2, size=30))
o.append(f'<div{fade(3)} style="position:absolute;left:{X0 + 3676 * SCL - 2:.0f}px;top:526px;width:4px;height:174px;background:{TIME}"></div>')
o.append(label(X0 + 3676 * SCL, 720, "가운데 3,676ms", TIME, 3, size=30))
o.append(caption(820, "실패한 174ms가 평균을 끌어내렸어요. 가운데 값과 가장 느린 쪽 값을 같이 봐요.", 3))
d.save("median", o, "세 요청의 시간을 줄에 찍었어요. 평균을 내면 2664ms예요. 그런데 성공한 손님은 둘 다 3.7초, 4.1초를 기다렸어요. 평균이 낮게 나온 건 금방 실패한 174ms 요청이 끌어내려서예요. 반대로 아주 느린 요청 몇 개가 있으면 평균이 위로 끌려가요. 그래서 운영에서는 평균 대신 가운데 값과, 느린 쪽 값을 같이 봐요. 느린 쪽 값은 요청이 많을 때 빠른 순으로 늘어놓고 95번째 자리 같은 값을 써요. 이 장의 평균은 세 숫자로 셈한 값이고, 실패한 요청은 시간 셈에서 따로 빼기도 해요." + RUNN)

# =====================================================================================================================
# part 5: 실제 상황
# =====================================================================================================================
o = d.page("exporters", "5. 실제 상황", "내보내기를 하나 더 붙이면 Jaeger나 Grafana 화면으로도 보내요")
o.append(nbox(96, 415, 420, 160, "같은 구간", TIME, "traced_rag.py 그대로", order=1, fs=34, mono=False))
EXP = [("MemoryExporter", "오늘 수업, 파이썬 목록", GRAY), ("OTLP 내보내기", "Jaeger, Grafana Tempo 화면", TIME), ("LLM 전용 도구", "LangSmith 등, OpenTelemetry를 받는 곳", A)]
for k, (h, s, col) in enumerate(EXP):
    y = 230 + k * 190
    o.append(arrow(524, 495, 760, y + 75, col, 2 + k, 4, 16))
    o.append(nbox(770, y, 1054, 150, h, col, s, order=2 + k, fs=34))
o.append(caption(820, "구간을 여는 코드와 MemoryExporter는 그대로 두고, telemetry.py에 내보내기를 하나 더 붙여요.", 5))
o.append(p(f"position:absolute;left:96px;top:884px;font-family:{MONO};font-size:28px;font-weight:700;color:{TIME};white-space:nowrap", "provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))", fade(5)))
d.save("exporters", o, "오늘은 끝난 구간을 파이썬 목록에 모아 직접 찍었어요. 실무에서는 OTLP 내보내기를 하나 더 붙여서, Jaeger나 Grafana Tempo 같은 추적 화면으로도 보내요. 그 화면에서 요청마다 2파트에서 그린 막대 그림을 보고, 추적 번호나 속성으로 찾아요. OpenTelemetry를 받는 LLM 전용 도구로 보낼 수도 있어요. 어느 쪽이든 traced_rag.py의 with 블록은 하나도 안 바뀌고, telemetry.py에 맨 아래 한 줄을 더해요. MemoryExporter는 지우지 않아요. show_trace가 그 안의 spans 목록을 읽어서, 지우면 첫 요청에서 멈춰요. SimpleSpanProcessor는 구간마다 바로 보내고, BatchSpanProcessor는 모았다가 한꺼번에 보내요. 밖으로 보낼 때는 모아 보내는 쪽을 써요. 표준을 쓰는 이유가 이거예요. 화면 회사를 바꿔도 재는 코드는 그대로예요. Jaeger 이미지를 띄우는 실습은 이 강의에서 하지 않아요.", part=("p5", "실제 상황"))

o = d.page("tools_cmp", "5. 실제 상황", "LangSmith는 LLM 단계를, OpenTelemetry는 서비스 전체를 재요")
TC_ = [["무엇을 재요", "모델, 도구, 체인 단계", "웹 서버, DB, 모델, 무엇이든", "요청 하나의 결과"],
       ["어디서 봐요", "LangSmith 화면", "Jaeger, Grafana 등", "파일, 로그 수집기"],
       ["잘하는 것", "프롬프트와 답 글자 보기", "단계별 시간, 서비스 사이 추적", "실패율, 느린 요청 셈"],
       ["조심할 것", "손님 글이 남아요", "속성에 개인정보 넣지 않기", "남기지 않을 값"]]
o.append(table(96, 220, 1728, [("", 300), ("LangSmith", 460), ("OpenTelemetry", 520), ("JSON 기록", 448)], TC_, fs=28, rowh=120,
               colors={(3, 1): ERR, (3, 2): ERR, (3, 3): ERR}, attrs=STAGGER(1, 90)))
o.append(caption(220 + table_h(TC_, 120) + 40, "LangChain과 LangGraph 7강의 LangSmith와 오늘 것은 겹치지 않고 같이 써요.", 2))
d.save("tools_cmp", o, "LangChain과 LangGraph 7강에서 쓴 LangSmith와 오늘 쓴 것을 비교해요. LangSmith는 LLM에 맞춘 화면이라 프롬프트와 답 글자, 도구 호출을 단계별로 잘 보여 줘요. 그만큼 손님 글이 거기 남아서, 7강에서 전화번호를 가렸어요. OpenTelemetry는 LLM만이 아니라 웹 서버, DB까지 서비스 전체를 같은 방식으로 재요. 웹 서버에서 요청을 받는 함수가 맨 바깥 구간을 열고 그 안에서 answer()를 부르면, 웹 요청부터 모델 부르기까지 한 추적으로 이어져요. JSON 기록 한 줄은 많은 요청을 모아 셈하는 데 써요. 셋 다 보관 기간을 정해 지우고, 볼 수 있는 사람을 정해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ResponseError: model 'qwen3:14b' not found (status code: 404)", "받지 않은 모델 이름이에요", "ollama list로 이름 확인, 운영에서는 5강처럼 다른 모델로"],
           ["구간이 하나도 안 찍혀요", "set_tracer_provider 전에 구간을 열었거나 내보내기가 없어요", "telemetry.py처럼 준비를 먼저 해요"],
           ["자식 구간이 맨 위로 따로 나와요", "with 블록 밖에서 구간을 열었어요", "단계 구간을 rag.answer 블록 안에서 열어요"],
           ["실패한 요청의 기록이 없어요", "예외로 기록 줄까지 가지 못했어요", "try/except로 감싸고 기록은 그 뒤에서"],
           ["psycopg.OperationalError: … Connection refused", "vdb 컨테이너가 꺼져 있어요", "docker start vdb"]],
          "오늘 만날 수 있는 오류와 증상이에요. 첫 줄과 마지막 줄은 실제 오류 메시지라 그대로 찾으면 돼요. 가운데 세 줄은 오류 없이 결과가 이상한 경우예요. 구간이 자식으로 안 붙으면 with 블록의 들여쓰기부터 봐요.", rowh=112)
d.recap([("요청 하나를 단계로 재요", "구간", 'with tracer.start_as_current_span("embed"):', TIME),
         ("구간에 값을 붙여요", "set_attribute", 'span.set_attribute("rows", len(rows))', TOK),
         ("실패를 구간에 적어요", "record_exception", "root.record_exception(error)", ERR),
         ("요청마다 한 줄 남겨요", "jsonl", 'open(LOG_FILE, "a") + json.dumps(record)', OK),
         ("기록과 추적을 이어요", "trace_id", "root.get_span_context().trace_id", SET),
         ("모아서 셈해요", "analyze.py", "실패율, 가장 느린 값, 가운데 값", OK)],
        "다음 강의에서는 프롬프트를 고칠 때마다 평가셋 점수를 자동으로 재고, 점수가 내려가면 실패로 막아요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 요청 하나를 단계로 나눠 재고 싶으면 with 블록으로 구간을 열고, 토큰 수 같은 값은 set_attribute로 붙여요. 실패는 record_exception과 set_status로 구간에 적어요. 요청이 끝나면 JSON 한 줄을 덧붙이고, 그 줄에 요청 번호와 추적 번호를 넣어 나무로 찾아가요. 줄이 쌓이면 실패율과 가운데 값을 셈해요. 오늘 기록에서 확인 필요로 모은 요청은 다음 강의의 평가셋으로 가요.")
d.cheatsheet("추적과 로그 코드와 낱말",
             ("코드", TIME, [("TracerProvider()", "추적 준비"), ("get_tracer(\"이름\")", "구간을 만들 도구"), ("start_as_current_span", "with로 구간 열기"),
                           ("set_attribute(키, 값)", "구간에 값 붙이기"), ("record_exception", "구간에 오류 적기"), ("uuid4().hex[:8]", "요청 번호")]),
             ("낱말", SET, [("구간 (span)", "일 하나의 시작과 끝, 이름과 속성"), ("추적 (trace)", "요청 하나의 구간 나무"), ("로그 (log)", "요청이 끝날 때 남기는 한 줄"),
                           ("exporter", "끝난 구간을 보내는 부품"), ("가운데 값", "빠른 순으로 늘어놓은 가운데"), ("JSON Lines", "한 줄에 JSON 하나, .jsonl")]),
             "왼쪽은 오늘 쓴 OpenTelemetry 코드, 오른쪽은 오늘 배운 낱말이에요. 구간과 추적은 실무 화면에서도 같은 이름으로 불러요.", kw=(370, 300))

PARTS = [("Lightbulb", Q, "들어가기", "slow", "big"), ("Activity", TIME, "구간 재기", "setup", "no_try"), ("Database", OK, "요청 기록", "record_code", "ids"),
         ("Search", TOK, "기록 읽기", "analyze_code", "median"), ("Star", SET, "실제 상황", "exporters", "tools_cmp")]
WANT = ["cover", "toc", "slow", "trace_vs_log", "big", "setup", "span_code", "tree", "attrs", "two_req", "error_span", "no_try",
        "record_code", "jsonl", "keep_out", "ids", "analyze_code", "analyze_out", "median", "exporters", "tools_cmp", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 늦다는 문의를 받은 날, 기록 한 줄만으로는 모르는 장면에서 시작해요. 2파트는 OpenTelemetry로 단계마다 구간을 재고, 실패도 구간에 적어요. 3파트는 요청마다 JSON 한 줄을 남기고, 남기지 않을 값을 정해요. 4파트는 그 기록을 모아 실패율과 가운데 값을 셈하고, 5파트는 실무 화면과 LangSmith와 비교해요.")
