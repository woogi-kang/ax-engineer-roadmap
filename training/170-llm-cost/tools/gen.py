"""Generates every slide of "비용과 토큰" (LLM 운영 1강) and slides/deck.json.

Story: the same batch (five reviews sorted, one reply written) costs 0.84 dollars a day on one model and 33.72 on another.
Part 1 shows that bill and what a cloud model charges for (input and output tokens). Part 2 logs every call (usage.py),
reads the log and turns tokens into dollars with the price table. Part 3 shortens the answer (two sentences, num_predict).
Part 4 is the cache: the same prefix is read once, and the cloud price of a cached read. Part 5 sends easy work to a
small model. Part 6 is a month estimate, the hidden tokens of tools and history, and where to put limits.

Real output: tools/gen_responses.py (README answers, 170-01..03) and tools/gen_slides_extra.py (170-04, input tokens
with tool definitions and history), Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M on a 4-CPU Linux server, 2027-01-02.
170-02 is the second run of shorter.py that day: in the first run the capped answer ended by itself at 25 tokens.
Prices are the Anthropic price table checked 2026-12-22 (README). Dollar figures not printed by a script (the 61% split,
routing, the month) are arithmetic on those outputs and prices, and the notes say so.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the code, the bar chart or one strip diagram
2. labels sit on the thing (leader tags, pen marks on the number), not in cards
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on every slide of LLM 운영 1~5: request and question orange (OR), model answer and output tokens
   teal (TEAL), input tokens and money blue (BL), time purple (PUR), pass green (GR), errors and waste red (RED),
   settings and versions magenta (MAG)
5. a comparison changes one thing (the same batch on three models, the same reply with and without a length rule,
   the same question with and without tools)
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "비용과 토큰", subject="LLM 운영", n=1)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, A, TOK, TIME, OK, ERR, SET = OR, TEAL, BL, PUR, GR, RED, MAG
TOOL = "#4A78D6"  # tool definitions in a strip: a lighter blue that still carries white text

SRC = os.path.join(HERE, "..", "src")


def src(name, a, b):
    """Lines a..b (1-based, inclusive) of src/name, exactly as in the file."""
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return "\n".join(f.read().split("\n")[a - 1:b])


def bar(x, y, w, h, color, order=None, tid=None, label_=None, value=None, fs=26):
    """llmdeck's bar(), with the label right-aligned by the browser, so all labels of a chart end on one line."""
    idt = f' id="{tid}"' if tid else ""
    out = f'<div{idt}{WIPE(order) if order else ""} style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{max(w, 4):.0f}px;height:{h}px;border-radius:8px;background:{color}"></div>'
    if label_:
        out += p(f"position:absolute;left:96px;top:{y + h / 2 - fs * 0.72:.0f}px;width:{x - 24 - 96:.0f}px;text-align:right;font-size:{fs}px;font-weight:700;line-height:1.45;color:{INK};white-space:nowrap", e(label_))
    if value is not None:
        out += p(f"position:absolute;left:{x + w + 18:.0f}px;top:{y + h / 2 - fs * 0.72:.0f}px;font-family:{MONO};font-size:{fs}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap", e(value), fade(order))
    return out


def ctag(cx, y, text, color, order=None, size=28, w=800):
    """A label without an arrow, centered on cx."""
    return p(f"position:absolute;left:{cx - w / 2:.0f}px;top:{y - size * 0.72:.0f}px;width:{w}px;text-align:center;font-size:{size}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap",
             text, fade(order) if order else "")


def strip(x, y, h, parts, order=None, fs=26, attrs=""):
    """A horizontal strip of segments: parts = [(label, width, background, text color)]."""
    cells = "".join(f'<div style="width:{w}px;flex:none;height:100%;background:{bg};display:flex;align-items:center;justify-content:center;{"" if i == len(parts) - 1 else "border-right:3px solid #FFFFFF;"}box-sizing:border-box">'
                    f'<p style="font-size:{fs}px;font-weight:700;color:{fg};white-space:nowrap">{e(t)}</p></div>' for i, (t, w, bg, fg) in enumerate(parts))
    w = sum(p_[1] for p_ in parts)
    return f'<div{rise(order) if order else ""}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;display:flex;flex-direction:row;overflow:hidden">{cells}</div>'


def fbubble(who, body_html, color, order=None, fs=30):
    """bubble_flow with HTML in the body (for marked spans)."""
    return (f'<div{rise(order)} style="box-sizing:border-box;padding:16px 32px 26px 32px;border-radius:20px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-size:22px;font-weight:700;color:{color};line-height:1.4", e(who))
            + p(f"margin-top:8px;font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", body_html) + '</div>')


def hl(text, color, order, alpha=0.3):
    c = color.lstrip("#")
    return f'<span{MARK(order)} style="background:rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{alpha});border-radius:6px">{e(text)}</span>'


# =====================================================================================================================
# cover
# =====================================================================================================================
art = [chip(1120, 300, "입력 308", "#8FB3FF", rise(1), fs=34, bg="#252C3A"),
       chip(1120, 400, "출력 107", "#5FD3D9", rise(1) + DELAY(120), fs=34, bg="#252C3A"),
       p(f"position:absolute;left:1400px;top:352px;font-family:{MONO};font-size:34px;font-weight:700;color:#BFC6D4", "× 단가", fade(2)),
       arrow(1430, 470, 1430, 560, "#8FB3FF", 2, 4, 16),
       p(f"position:absolute;left:1300px;top:590px;font-family:{MONO};font-size:72px;font-weight:900;color:#F6F5F1", "$16.86", rise(3)),
       p(f"position:absolute;left:1300px;top:690px;font-size:28px;color:#BFC6D4", "Sonnet 5.5, 하루 1만 번", fade(3))]
d.cover(["LLM 호출의", "비용과 토큰"], ["호출마다 토큰과 시간을 기록하고,", "단가를 곱해 줄일 곳을 찾아요"], art,
        "지금까지 리뷰를 분류하고, 답글을 쓰고, 매뉴얼에서 답을 찾는 기능을 만들었어요. 고객이 늘면 이 호출이 하루에 수천 번, 수만 번 일어나고 요금도 그만큼 쌓여요. 오늘은 호출할 때마다 토큰 수와 시간을 기록하고, 클라우드 모델의 단가를 곱해서 하루 비용을 계산해요. 오른쪽 숫자가 오늘 실제로 센 토큰 수와, 그걸 Sonnet 5.5 단가로 계산한 하루 비용이에요. 그다음에 답 길이, 캐시, 모델 고르기로 이 금액을 줄여 볼게요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
L01 = O("170-01").split("\n")
o = d.page("bill", "1. 들어가기", "같은 일을 해도 모델에 따라 하루 0.84달러에서 33.72달러예요")
o.append(p(f"position:absolute;left:96px;top:220px;width:1728px;font-size:30px;font-weight:700;color:{Q}",
           "리뷰 5개 분류 + 답글 1개를 한 묶음으로, 하루 1만 번 실행하면", rise(1)))
BILL = [("Haiku 5.5", 0.84), ("Sonnet 5.5", 16.86), ("Opus 5.5", 33.72)]
for k, (m, v) in enumerate(BILL):
    assert f"{v:.2f}" in L01[10 + k], L01[10 + k]
    y = 340 + k * 150
    o.append(bar(420, y, v * 35.7, 80, TOK if k < 2 else ERR, 2, tid=f"b{k}", label_=m, value=f"{v:.2f}달러", fs=36))
o.append(p(f"position:absolute;left:420px;top:738px;width:{33.72 * 35.7:.0f}px;text-align:right;font-size:32px;font-weight:700;color:{ERR}", "Haiku의 40배", fade(3)))
o.append(caption(860, "토큰 수는 세 줄이 모두 같고, 모델의 단가만 달라요.", 3))
d.save("bill", o, "리뷰 다섯 개를 분류하고 답글 하나를 쓰는 일을 한 묶음으로 잡고, 이 묶음을 하루에 1만 번 실행한다고 가정했어요. Haiku 5.5로 하면 하루 0.84달러, Sonnet 5.5는 16.86달러, Opus 5.5는 33.72달러예요. 세 줄 모두 같은 토큰 수로 계산했는데, 단가 때문에 40배까지 벌어져요. 한 달이면 이 금액의 서른 배가 되고요. 이 숫자가 어떻게 나오는지 직접 계산해 보고, 같은 일을 더 적은 비용으로 하는 방법을 찾아볼게요. 막대의 값은 잠시 뒤에 실행할 log_costs.py의 마지막 세 줄이에요. 오늘 화면의 출력은 CPU 4개짜리 리눅스 서버에서 Ollama 0.40.25와 Qwen3 4B로 받은 실제 결과이고, 시간은 컴퓨터마다 달라요. 단가는 2026년 12월 22일에 확인한 Anthropic 가격이에요.", part=("p1", "들어가기"))

o = d.page("what", "1. 들어가기", "입력 토큰과 출력 토큰은 단가가 따로 있어요")
IN_PARTS = [("규칙", 170, SLATE, "#FFFFFF"), ("앞 대화", 190, GRAY, "#FFFFFF"), ("자료", 190, TOK, "#FFFFFF"), ("도구 설명", 230, TOOL, "#FFFFFF"), ("질문", 130, Q, "#FFFFFF")]
o.append(strip(96, 290, 160, IN_PARTS, 1, fs=32))
o.append(p(f"position:absolute;left:96px;top:234px;font-size:30px;font-weight:700;color:{TOK}", "입력 토큰 (모델에 보낸 글 전체)", fade(1)))
o.append(arrow(1020, 370, 1176, 370, INK, 2))
o.append(nbox(1184, 290, 220, 160, "모델", INK, order=2, fs=38, mono=False))
o.append(arrow(1412, 370, 1500, 370, A, 2))
o.append(strip(1508, 290, 160, [("답", 316, A, "#FFFFFF")], 2, fs=32))
o.append(p(f"position:absolute;left:1508px;top:234px;font-size:30px;font-weight:700;color:{A}", "출력 토큰", fade(2)))
o.append(p(f"position:absolute;left:96px;top:590px;width:1728px;font-size:60px;font-weight:700;color:{INK};white-space:nowrap",
           f'<span style="color:{TOK}">입력 토큰 × 입력 단가</span>  +  <span style="color:{A}">출력 토큰 × 출력 단가</span>', rise(3)))
o.append(p(f"position:absolute;left:96px;top:700px;font-size:36px;color:{SUB}", "÷ 1,000,000 (단가는 100만 토큰당 달러)", rise(3)))
o.append(ctag(941, 486, "고객이 쓴 글은 이만큼", Q, 4, size=30))
o.append(caption(860, "질문이 짧아도 함께 보내는 규칙, 자료, 도구 설명이 모두 입력으로 계산돼요.", 4))
d.save("what", o, "클라우드 모델은 호출할 때마다 토큰 수를 두 가지로 나눠서 요금을 매겨요. 모델에 보낸 글이 입력 토큰이고, 모델이 만든 답이 출력 토큰이에요. 그런데 입력에는 고객의 질문만 들어가지 않아요. 시스템 프롬프트의 규칙과 앞 대화, RAG로 찾은 자료, 에이전트라면 도구 설명까지 요청할 때마다 함께 보내요. 그래서 질문은 몇 토큰인데 입력은 수백, 수천 토큰이 되기도 해요. 입력 토큰에 입력 단가를 곱하고, 출력 토큰에 출력 단가를 곱해서 더한 다음, 단가가 100만 토큰당 금액이니 100만으로 나눠요. 로컬 모델은 토큰마다 요금을 내지 않는 대신 내 컴퓨터를 오래 쓰니까 시간도 함께 잴 거예요. 띠의 길이는 이해를 돕기 위해 그린 것이고 실제 비율은 아니에요.")

o = d.page("big", "1. 들어가기", "호출을 기록해 요금을 계산하고, 세 가지 방법으로 줄여요")
FLOW = [("호출", "ollama.chat()", Q, 96), ("기록 한 줄", "토큰 수, 걸린 시간", TOK, 538), ("단가표", "100만 토큰당 달러", TOK, 980), ("예상 비용", "하루, 한 달", TOK, 1422)]
for k, (h, s, c, x) in enumerate(FLOW):
    o.append(nbox(x, 260, 402, 150, h, c, s, order=1 + k, fs=34, mono=False))
    if k < 3:
        o.append(arrow(x + 410, 335, x + 434, 335, c, 2 + k, 5, 14))
CUTS = [("답 짧게", "출력 단가가 다섯 배", A, "3파트"), ("캐시", "같은 앞부분 재사용", TIME, "4파트"), ("모델 나눠 쓰기", "쉬운 일은 싼 모델로", OK, "5파트")]
for k, (h, s, c, part_) in enumerate(CUTS):
    x = 96 + k * 584
    o.append(nbox(x, 560, 560, 150, h, c, s, order=5, fs=34, mono=False, attrs=DELAY(k * 120)))
    o.append(p(f"position:absolute;left:{x}px;top:722px;width:560px;text-align:center;font-size:22px;font-weight:700;color:{GRAY}", part_, fade(5)))
o.append(arrow(1623, 418, 1623, 548, TOK, 5, 4, 14))
o.append(label(1623, 474, "줄일 곳 찾기", TOK, 5, size=24, mono=False))
o.append(caption(820, "2파트에서 기록하고 계산한 다음, 3~5파트에서 하나씩 줄여 봐요.", 5))
d.save("big", o, "오늘 할 일의 순서예요. 모델을 호출할 때마다 응답에 들어 있는 토큰 수와 걸린 시간을 한 줄씩 기록해요. 이 기록에 단가를 곱하면 하루 비용과 한 달 비용을 예상할 수 있고, 어느 일에서 요금이 많이 나가는지도 보여요. 줄이는 방법은 세 가지를 해 볼게요. 출력 단가가 입력의 다섯 배니까 답을 짧게 받고, 프롬프트의 앞부분이 같으면 캐시로 다시 쓰고, 쉬운 일은 작고 싼 모델에 보내요. 2파트에서 기록하고 계산한 다음, 3파트부터 하나씩 적용해요.")

# =====================================================================================================================
# part 2: 기록하기
# =====================================================================================================================
o = d.page("ask_code", "2. 기록하기", "호출할 때마다 토큰 수와 시간을 한 줄씩 기록해요")
c = Code(96, 200, 1728, src("usage.py", 17, 35), title="usage.py", lang="py", fs=21, sid="ask_code")
o.append(c.html())
i_in, i_out = c.find('"input"'), c.find('"output"')
o.append(c.mark(1, i_in, "response.prompt_eval_count", TOK))
o.append(c.tag(1, i_in, "입력 토큰 수", TOK))
o.append(c.mark(2, i_out, "response.eval_count", A))
o.append(c.tag(2, i_out, "출력 토큰 수", A))
i_s = c.find('"seconds"')
o.append(c.mark(3, i_s, "time.perf_counter() - start", TIME))
o.append(c.tag(3, i_s, "걸린 시간", TIME))
o.append(c.mark(3, c.find('"prompt_seconds"'), "response.prompt_eval_duration / 1e9", TIME))
o.append(why("호출마다 기록해야 청구서를 받았을 때 어느 일에서 요금이 늘었는지 찾아요", 4))
d.save("ask_code", o, "usage.py에 있는 ask 함수예요. LLM API와 프롬프팅 2강에서 본 응답 값을 그대로 써요. prompt_eval_count는 입력 토큰 수, eval_count는 출력 토큰 수예요. 호출하기 전에 time.perf_counter로 시작 시각을 저장하고, 답을 받은 뒤의 시각에서 빼면 걸린 시간이 나와요. prompt_eval_duration은 모델이 입력을 읽는 데 걸린 시간인데, 나노초라서 1e9로 나눠 초로 바꿔요. 이 값은 4파트에서 캐시를 확인할 때 써요. 이렇게 모은 값을 LOG 리스트에 한 줄씩 추가해요. label에 분류인지 답글인지 적어 두었기 때문에 나중에 일마다 비용을 나눠 볼 수 있어요. 클라우드 API의 응답에도 usage라는 이름으로 토큰 수가 들어 있어요.", part=("p2", "기록하기"))

o = d.page("log_out", "2. 기록하기", "답글 한 번의 출력이 분류 다섯 번을 합친 것의 여섯 배예요")
rows = [("cmd", "uv run src/log_costs.py")] + out_rows("\n".join(L01[:8]))
t = Term(96, 200, 1728, rows, fs=38, title="터미널", sid="log_out")
o.append(t.html())
o.append(t.rows_band(1, 2, 6, TOK, 0.20))
o.append(t.tag(1, 4, "분류는 출력 3토큰, 1초 안팎", TOK, size=32))
o.append(t.tag(1, 2, "첫 호출은 모델을 메모리에 올려요", GRAY, size=32))
o.append(t.rows_band(2, 7, 7, A, 0.30))
o.append(t.tag(2, 7, "출력 92토큰, 11.3초", A, size=32))
o.append(t.mark(3, 8, "308토큰", TOK))
o.append(t.mark(3, 8, "107토큰", A))
o.append(caption(200 + t.h + 50, "분류는 다섯 번을 더해도 출력이 15토큰인데, 답글은 한 번에 92토큰을 썼어요.", 4))
d.save("log_out", o, "log_costs.py는 리뷰 다섯 개를 분류하고 답글 하나를 써요. 분류는 입력이 50토큰 안팎이고, 출력은 좋음이나 나쁨 같은 낱말 하나라서 3토큰이에요. 첫 줄만 5.5초인데, 처음 호출할 때는 모델을 메모리에 올리는 시간이 들어가서 그래요. 나머지는 1초 안팎이에요. 답글은 입력이 51토큰으로 분류와 비슷한데 출력이 92토큰이고 11.3초가 걸렸어요. 모델은 답을 토큰 하나씩 이어서 만들기 때문에, 출력이 길수록 시간도 오래 걸려요. 모두 더하면 입력 308토큰, 출력 107토큰이에요. 이 토큰 수는 로컬 모델이 센 값이에요. Claude는 글을 토큰으로 나누는 방법이 달라서 같은 글이라도 토큰 수가 달라져요. 그래서 예상할 때만 쓰고, 실제 요금은 콘솔의 사용량에서 확인해요.")

o = d.page("prices", "2. 기록하기", "세 모델 모두 출력 단가가 입력의 다섯 배예요")
PR = [["Haiku 5.5", "0.10", "0.50", "0.125", "0.01"], ["Sonnet 5.5", "2.00", "10.00", "2.50", "0.10"], ["Opus 5.5", "4.00", "20.00", "5.00", "0.20"]]
COLS = [("모델 (100만 토큰당 달러)", 560), ("입력", 260), ("출력", 260), ("캐시 쓰기 5분", 340), ("캐시 읽기", 300)]
o.append(table(96, 230, 1720, COLS, PR, fs=40, rowh=130, mono_cols=(1, 2, 3, 4), colors={(r, 2): A for r in range(3)} | {(r, 1): TOK for r in range(3)}, attrs=STAGGER(1, 80)))
o.append(outline(2, 96 + 560 + 260 - 16, 222, 232, table_h(PR, 130) + 18, A, 5))
o.append(tag(916, 230 + table_h(PR, 130) + 46, "입력의 5배", A, 2, size=32, lead=False))
o.append(caption(860, "단가는 바뀔 수 있으니 쓰기 전에 가격 페이지를 다시 확인해요. (2026-12-22 확인)", 3))
d.save("prices", o, "Anthropic 가격 페이지에서 확인한 단가이고, 단위는 100만 토큰당 달러예요. 세 모델 모두 출력 단가가 입력의 다섯 배예요. 그래서 3파트에서 답 길이부터 줄여 봐요. 오른쪽 두 열은 4파트에서 쓸 캐시 단가예요. 캐시 읽기는 Sonnet과 Opus에서 입력 단가의 20분의 1, Haiku에서 10분의 1이에요. Haiku는 프롬프트가 10만 토큰을 넘으면 더 비싼 단가를 적용해요. 급하지 않은 요청을 모아서 보내는 배치 API는 입력과 출력이 모두 절반 가격이에요. 환율은 매일 바뀌니까 달러로만 적었어요.")

o = d.page("cost_calc", "2. 기록하기", "토큰 수에 단가를 곱하면 하루 16.86달러가 나와요")
c = Code(96, 200, 1728, src("usage.py", 38, 41), title="usage.py", lang="py", fs=30, sid="cost_calc")
o.append(c.html())
o.append(c.lsp(1, c.find("return"), 1))
y0 = 200 + c.h + 96
L1 = (f'( <span style="color:{TOK}">308</span> × 2.00 + <span style="color:{A}">107</span> × 10.00 ) ÷ 1,000,000'
      f' = <span style="color:{TOK}">0.001686</span>')
o.append(p(f"position:absolute;left:96px;top:{y0}px;width:1728px;font-family:{MONO};font-size:52px;font-weight:700;color:{INK};white-space:nowrap", L1, rise(2)))
o.append(p(f"position:absolute;left:96px;top:{y0 + 124}px;width:1728px;font-family:{MONO};font-size:52px;font-weight:700;color:{INK};white-space:nowrap",
           f'0.001686 × 10,000번 = <span id="sum" style="color:{TOK}">16.86</span> 달러', rise(3)))
o.append(tag(96, y0 - 26, "합계 토큰 (7쪽 출력)", GRAY, 2, size=28, lead=False))
xs_ = 96 + tw("0.001686 × 10,000번 = ", 52)
o.append(ring(4, xs_ + 14, y0 + 134, tw("16.86", 52) - 28, 56, TOK))
o.append(lspot_off(4))
o.append(caption(y0 + 270, "Sonnet 5.5 단가로 계산했어요. Haiku 5.5라면 같은 토큰이 0.84달러예요.", 4))
d.save("cost_calc", o, "cost 함수는 4쪽의 계산식을 그대로 코드로 옮긴 거예요. PRICES에서 모델의 단가를 꺼내고, 입력 토큰에 입력 단가를, 출력 토큰에 출력 단가를 곱해서 더한 다음 100만으로 나눠요. 아래는 Sonnet 5.5의 단가를 넣어서 직접 계산한 값이에요. 입력 308토큰에 2달러, 출력 107토큰에 10달러를 곱하면 묶음 한 번에 0.001686달러가 나와요. 1센트도 되지 않는 금액이라 테스트할 때는 신경 쓰지 않게 돼요. 하루에 1만 번 실행하면 16.86달러이고, 첫 장에서 본 막대가 바로 이 값이에요.")

o = d.page("split", "2. 기록하기", "Sonnet으로 계산하면 비용의 61%가 답글 하나에서 나와요")
W = 1728
part_cls, part_rep = 664, 1022
w1 = round(W * part_cls / (part_cls + part_rep))
o.append(strip(96, 300, 130, [("분류 5번  39%", w1, TOK, "#FFFFFF"), ("답글 1번  61%", W - w1, A, "#FFFFFF")], 1, fs=34, attrs=f' id="split"'))
o.append(p(f"position:absolute;left:96px;top:250px;font-size:28px;font-weight:700;color:{INK}", "묶음 한 번의 Sonnet 5.5 비용 0.001686달러", fade(1)))
SPL = [["분류 5번", "입력 257", "출력 15", "0.000664달러"], ["답글 1번", "입력 51", "출력 92", "0.001022달러"]]
o.append(table(96, 500, 1728, [("일", 380), ("입력 토큰", 400), ("출력 토큰", 400), ("비용", 548)], SPL, fs=34, rowh=100,
               colors={(0, 1): TOK, (1, 2): A, (1, 3): A}, mono_cols=(3,), attrs=STAGGER(2, 90)))
o.append(outline(3, 72, 500 + 88 + 100 - 4, 1776, 108, A, 4))
o.append(caption(860, "가장 큰 몫이 답글의 출력이니 다음 파트에서 답 길이부터 줄여요.", 3))
d.save("split", o, "기록에 label을 남겨 두었으니 일마다 비용을 나눠서 볼 수 있어요. 분류 다섯 번은 입력 257토큰, 출력 15토큰이라 0.000664달러예요. 답글 한 번은 입력 51토큰, 출력 92토큰으로 0.001022달러이고, 묶음 전체의 61%를 차지해요. 그중에서도 대부분은 출력 92토큰에 단가 10달러를 곱한 금액이에요. 답글의 길이를 줄이면 가장 크게 줄어들겠죠. 이 장의 금액은 7쪽의 기록을 Sonnet 5.5 단가로 계산한 값이에요.")

# =====================================================================================================================
# part 3: 답 짧게 받기
# =====================================================================================================================
o = d.page("short_code", "3. 답 짧게 받기", "같은 리뷰에 답글을 세 가지 방법으로 받아요")
c = Code(96, 200, 1728, src("shorter.py", 1, 7), title="shorter.py", lang="py", fs=24, sid="short_code")
o.append(c.html())
o.append(c.under(1, c.find('"그냥"'), "리뷰에 답글을 써요.", GRAY))
o.append(c.mark(2, c.find('"두 문장"'), "해요체 두 문장으로", Q))
o.append(c.mark(3, c.find('"상한 30"'), "num_predict=30", SET))
ly = 200 + c.h + 60
EXPL = [("그냥", "길이를 정하지 않아요", GRAY), ("두 문장", "프롬프트에 길이를 적어요", Q), ("상한 30", "같은 프롬프트에 출력 토큰 상한을 더해요", SET)]
for k, (a_, b_, col) in enumerate(EXPL):
    o.append(p(f"position:absolute;left:96px;top:{ly + k * 92}px;white-space:nowrap;font-size:38px;font-weight:700;line-height:1.45;color:{col}",
               f'<span style="font-family:{MONO};display:inline-block;width:240px">{e(a_)}</span>{e(b_)}', fade(1 + k)))
o.append(why("답글처럼 입력이 짧은 일은 비용 대부분이 출력이라서 답 길이부터 줄여요", 4))
d.save("short_code", o, "shorter.py는 주문하고 일주일을 기다렸다는 리뷰 하나에 답글을 세 번 받아요. 첫 번째는 길이를 정하지 않았어요. 두 번째는 시스템 프롬프트에 해요체 두 문장으로 쓰라고 적었어요. 세 번째는 같은 프롬프트에 num_predict 30을 더했어요. num_predict는 Ollama의 옵션이고, 모델이 만들 출력 토큰 수의 상한이에요. 클라우드 API에도 max_tokens처럼 같은 일을 하는 값이 있어요. 세 번 모두 usage.py의 ask를 거치니까 토큰 수가 LOG에 남아요. 아래에 세 줄이 서로 무엇이 다른지 적었어요.", part=("p3", "답 짧게 받기"))

L02 = O("170-02").split("\n")
o = d.page("short_out", "3. 답 짧게 받기", "두 문장으로 정하니 출력이 104토큰에서 40토큰으로 줄었어요")
rows = [("cmd", "uv run src/shorter.py")] + out_rows("\n".join(L02), "ai")
fs_ = fit_fs(rows, 1728, 26)
t = Term(96, 200, 1728, rows, fs=fs_, title="터미널", sid="short_out")
o.append(t.html())
o.append(t.mark(1, 1, "출력 104", A))
o.append(t.mark(2, 3, "출력  40", A))
o.append(t.mark(3, 5, "출력  30", SET))
o.append(t.box(4, 3, "5.16달러", lt(TOK), pad=6))
by = 200 + t.h + 90
for k, (lab, v, col) in enumerate((("그냥", 11.42, A), ("두 문장", 5.16, A), ("상한 30", 4.16, SET))):
    assert f"{v:.2f}달러" in L02[k * 2], L02[k * 2]
    o.append(bar(330, by + k * 88, v * 106, 62, col, 4, label_=lab, value=f"{v:.2f}달러", fs=34))
o.append(tag(330, by - 36, "1만 번이면 Sonnet 5.5", GRAY, 4, size=28, lead=False))
d.save("short_out", o, "길이를 정하지 않은 답글은 출력이 104토큰이에요. 답이 길어서 화면에는 앞의 70글자만 출력했어요. 두 문장으로 쓰라고 적으니 40토큰으로 줄었고, 1만 번 비용은 Sonnet 5.5로 11.42달러에서 5.16달러가 됐어요. 절반도 안 되죠. 길이를 적느라 입력은 51토큰에서 58토큰으로 늘었지만, 입력 단가가 싸서 금액에는 거의 영향이 없어요. 상한을 30으로 정한 마지막 줄은 4.16달러로 더 싸지만, 답이 중간에 잘렸어요. 다음 장에서 확인할게요. 첫 번째 프롬프트는 7쪽의 답글과 똑같은데 그때는 92토큰이었어요. 이렇게 같은 요청도 실행할 때마다 조금씩 달라질 수 있어서, 비용은 여러 번 잰 기록으로 봐야 해요.")

o = d.page("cut", "3. 답 짧게 받기", "num_predict는 30토큰에서 답을 잘라요")
a2 = L02[3].split("답: ", 1)[1]
a3 = L02[5].split("답: ", 1)[1]
cut_at = "고객님의 만족"
b2 = e(a2[:a2.index("감사합니다")]) + hl("감사합니다", Q, 2) + e(a2[a2.index("감사합니다") + 5:a2.index("있습니다")]) + hl("있습니다", Q, 2) + e(a2[a2.index("있습니다") + 4:])
b3 = e(a3[:a3.index(cut_at)]) + hl(cut_at, ERR, 1, 0.32)
o.append(stack(96, 210, 1728, [fbubble("두 문장 · 출력 40토큰", b2, A, 1, 46), fbubble("두 문장 + num_predict 30 · 출력 30토큰", b3, SET, 1, 46),
                               para(f'<span style="color:{Q}">길이</span>는 프롬프트에 적고, <span style="color:{SET}">상한</span>은 답이 너무 길어질 때만 걸리게 넉넉히 정해요.', 3, size=44)], 34))
o.append(caption(860, "늦은 주문에 감사하다고 답했고, 해요체도 지키지 않았어요. 이런 답을 찾는 방법은 3강에서 배워요.", 3))
d.save("cut", o, "아래 말풍선이 num_predict를 30으로 정하고 받은 답이에요. 우리 문구가 고객님의 만족까지 쓰고 30토큰이 되어 잘렸어요. 모델은 상한에 맞춰 문장을 줄여 쓰지 않아요. 그래서 상한으로 길이를 조절하면 고객이 끊긴 문장을 받게 돼요. 원하는 길이는 프롬프트에 적고, 상한은 답이 예상보다 훨씬 길어질 때를 막도록 넉넉하게 정해요. 위쪽의 끝까지 쓴 답도 그대로 보내기는 어려워요. 두 문장이라는 길이는 지켰지만 해요체로 쓰라고 했는데 감사합니다, 있습니다로 끝났어요. 더 큰 문제는 일주일을 기다렸다는 불만에 감사하다고 답한 거예요. 프롬프트를 적는 것만으로는 부족해서 답을 검사해야 하고, 3강에서 평가를 자동으로 실행하는 방법을 배워요. 이 강의의 예제를 다시 실행하면 답이 30토큰보다 짧게 끝나서 잘리지 않을 수도 있어요.")

# =====================================================================================================================
# part 4: 캐시
# =====================================================================================================================
L03 = O("170-03").split("\n")
o = d.page("cache_idea", "4. 캐시", "앞부분이 같으면 두 번째부터는 질문만 새로 읽어요")
QS = ["송장 번호는 어디서 봐요?", "생일인 달에 할인이 있나요?", "적립금은 언제 사라져요?"]
for k, q in enumerate(QS):
    assert q in L03[k], L03[k]
    y = 260 + k * 200
    first = k == 0
    o.append(p(f"position:absolute;left:96px;top:{y - 44}px;font-size:26px;font-weight:700;color:{INK}", f"{k + 1}번째 요청", fade(1 + (k > 0))))
    o.append(strip(96, y, 100, [("규칙 + 매뉴얼 6개 파일  약 900토큰", 1180, TOK if first else "#C9D3E8", "#FFFFFF" if first else TOK),
                                (q, 548, Q, "#FFFFFF")], 1 + (k > 0), fs=26))
    o.append(ctag(96 + 1180 / 2, y + 125, "처음부터 읽어요" if first else "저장해 둔 결과를 써요", TOK, 1 + (k > 0), size=26))
o.append(ctag(96 + 1180 + 274, 260 + 200 + 125, "여기만 새로 읽어요", Q, 3, size=26, w=548))
o.append(caption(880, "Ollama에서는 따로 설정하지 않아도 되고, Anthropic API에서는 캐시 표시를 붙여요.", 3))
d.save("cache_idea", o, "매뉴얼 전체를 시스템 프롬프트에 넣고 질문만 바꿔서 세 번 물어볼게요. 규칙과 매뉴얼 여섯 파일을 합친 앞부분은 세 요청에서 글자 하나까지 똑같고, 마지막의 질문만 달라요. 모델은 첫 요청에서 앞부분을 모두 읽고, 계산한 결과를 메모리에 저장해요. 다음 요청이 같은 앞부분으로 시작하면 저장해 둔 결과를 쓰고 질문만 새로 읽어요. 이걸 프롬프트 캐시라고 해요. 로컬 모델에서는 기다리는 시간이 줄고, 클라우드 모델에서는 입력 요금이 줄어요. 띠의 길이는 이해를 돕기 위해 그린 것이고 실제 비율은 아니에요.", part=("p4", "캐시"))

o = d.page("cache_out", "4. 캐시", "입력을 읽는 시간이 39.23초에서 1.25초로 줄었어요")
c = Code(96, 200, 1728, src("cache_demo.py", 16, 20), title="cache_demo.py", lang="py", fs=22, sid="cache_out")
o.append(c.html())
o.append(c.mark(1, c.find("keep_alive"), "keep_alive=0", SET))
rows = [("cmd", "uv run src/cache_demo.py")] + out_rows("\n".join(L03[:3]))
t = Term(96, 200 + c.h + 24, 1728, rows, fs=26, title="터미널", sid="cache_out")
o.append(t.html())
for k, s_ in ((1, "입력 922토큰"), (2, "입력 922토큰"), (3, "입력 920토큰")):
    o.append(t.under(2, k, s_, lt(TOK), width=4))
o.append(t.box(3, 1, "입력 읽기 39.23초", lt(TIME), pad=2))
o.append(t.mark(4, 2, "입력 읽기 1.25초", TIME))
o.append(t.mark(4, 3, "입력 읽기 1.22초", TIME))
by = 200 + c.h + 24 + t.h + 40
for k, v in enumerate((39.23, 1.25, 1.22)):
    o.append(bar(330, by + k * 52, v * 29, 36, TIME, 4, label_=f"{k + 1}번째 입력 읽기", value=f"{v:.2f}초", fs=24))
d.save("cache_out", o, "cache_demo.py는 먼저 keep_alive를 0으로 보내서 모델을 메모리에서 내려요. 앞에서 읽어 둔 내용이 없는 상태로 시작하려고요. 그다음 같은 시스템 프롬프트로 질문 세 개를 차례로 보내요. 입력은 922토큰, 922토큰, 920토큰으로 거의 같은데, 입력을 읽는 시간은 첫 번째가 39.23초이고 두 번째와 세 번째는 1.2초 정도예요. 두 번째부터는 저장해 둔 앞부분을 쓰고 질문만 새로 읽었기 때문이에요. 첫 번째 줄의 전체 45.4초에는 모델을 메모리에 다시 올리는 시간도 들어 있어요. prompt_eval_count는 캐시에서 읽은 토큰까지 세기 때문에 토큰 수로는 캐시를 썼는지 알 수 없고, 입력을 읽은 시간을 봐야 해요.")

o = d.page("cache_cloud", "4. 캐시", "클라우드에서는 캐시로 읽은 입력이 20분의 1 가격이에요")
REQ = '"system": [{"type": "text", "text": "규칙과 매뉴얼 …",\n            "cache_control": {"type": "ephemeral"}}],\n"messages": [{"role": "user", "content": "생일인 달에 할인이 있나요?"}]'
c = Code(96, 200, 1728, REQ, title="Anthropic API 요청 본문 (실행하지 않아요)", lang="json", fs=24, sid="cache_cloud")
o.append(c.html())
o.append(c.mark(1, 1, '"cache_control": {"type": "ephemeral"}', SET))
o.append(c.tag(1, 1, "여기까지 캐시에 저장해요", SET))
y0 = 200 + c.h + 60
CR = [["캐시 없이", "2,764토큰 × 2.00", "0.00553달러"], ["캐시를 쓰면", "922 × 2.50 (쓰기)  +  1,842 × 0.10 (읽기)", "약 0.00249달러"]]
assert "0.00553" in L03[3] and "0.00249" in L03[3], L03[3]
o.append(table(96, y0, 1728, [("Sonnet 5.5, 세 번", 330), ("계산", 960), ("입력 비용", 438)], CR, fs=30, rowh=96, mono_cols=(1, 2),
               colors={(0, 2): TOK, (1, 2): OK}, attrs=STAGGER(2, 100)))
o.append(tag(96 + 330, y0 + 84 + 2 * 96 + 40, "첫 요청은 캐시에 쓰느라 25% 비싸고, 다음부터 20분의 1이에요", GRAY, 3, size=26, lead=False))
o.append(caption(y0 + 84 + 2 * 96 + 120, "5분 안에 이어서 물으면 세 번 만에 입력 비용이 절반 아래로 줄어요.", 3))
d.save("cache_cloud", o, "Anthropic API에서는 요청에 cache_control 표시를 붙여서 캐시를 켜고, 표시를 붙인 곳까지 캐시에 저장해요. 첫 요청은 캐시에 쓰는 단가를 적용해서 보통 입력보다 25% 비싸요. 그다음부터 같은 앞부분은 캐시를 읽는 단가로 계산하고, Sonnet 5.5에서는 입력 단가의 20분의 1이에요. 캐시는 5분 동안 남고, 읽을 때마다 다시 5분으로 늘어나요. 질문이 그보다 뜸하게 오면 매번 새로 써서, 캐시를 쓰지 않을 때보다 25%를 더 내게 돼요. 표는 앞 장의 토큰 수를 이 단가로 계산한 값이에요. 캐시가 없으면 0.00553달러, 캐시를 쓰면 약 0.00249달러예요. 질문까지 모두 캐시에 들어간다고 보고 계산했으니 실제와는 조금 달라요. 위의 요청은 API 키가 필요해서 여기서는 모양만 봐요. 실제 응답의 usage에는 캐시에 쓴 토큰 수와 읽은 토큰 수가 cache_creation_input_tokens, cache_read_input_tokens로 따로 들어 있어요. 앞부분이 너무 짧으면 표시를 붙여도 오류 없이 캐시만 되지 않으니 이 값을 확인해요.")

o = d.page("cache_order", "4. 캐시", "바뀌지 않는 글을 앞에, 바뀌는 글을 뒤에 둬요")
o.append(p(f"position:absolute;left:96px;top:226px;font-size:30px;font-weight:700;color:{OK}", "캐시를 쓰는 순서", fade(1)))
o.append(strip(96, 280, 110, [("도구 설명", 360, TOOL, "#FFFFFF"), ("규칙", 300, SLATE, "#FFFFFF"), ("매뉴얼", 620, TOK, "#FFFFFF"), ("질문", 448, Q, "#FFFFFF")], 1))
o.append(tag(96, 430, "질문 앞까지는 요청마다 같아요", OK, 1, size=26, lead=False))
o.append(p(f"position:absolute;left:96px;top:530px;font-size:30px;font-weight:700;color:{ERR}", "캐시를 쓰지 못하는 순서", fade(2)))
o.append(strip(96, 584, 110, [("지금 12-21 14:03", 300, ERR, "#FFFFFF"), ("도구 설명", 276, "#E8B4B4", ERR), ("규칙", 230, "#E8B4B4", ERR), ("매뉴얼", 474, "#E8B4B4", ERR), ("질문", 448, Q, "#FFFFFF")], 2, attrs=' id="bad"'))
o.append(tag(96, 734, "맨 앞의 시각이 바뀌면 그 뒤를 모두 다시 읽어요", ERR, 2, size=26, lead=False))
o.append(shake(3, "bad"))
o.append(caption(840, "시각, 고객 이름, 순서가 바뀌는 목록처럼 요청마다 달라지는 값은 질문 옆에 둬요.", 3))
d.save("cache_order", o, "캐시는 맨 앞에서부터 글자가 같은 곳까지만 쓸 수 있어서 순서가 중요해요. 위쪽처럼 도구 설명, 규칙, 매뉴얼을 앞에 두고 질문을 맨 뒤에 두면 질문 앞까지 모두 캐시를 써요. 아래쪽처럼 프롬프트의 첫 줄에 지금 시각을 넣으면 요청마다 맨 앞이 달라져요. 그러면 뒤에 있는 매뉴얼이 그대로여도 매번 처음부터 다시 읽어요. 고객 이름이나 요청 번호, 순서가 매번 바뀌는 목록도 마찬가지예요. 이런 값이 필요하면 질문과 함께 뒤에 넣어요. 띠는 순서를 보여 주려고 그린 그림이에요.")

# =====================================================================================================================
# part 5: 모델 나눠 쓰기
# =====================================================================================================================
o = d.page("route", "5. 모델 나눠 쓰기", "일의 난이도에 맞는 모델로 보내요")
o.append(nbox(96, 440, 340, 160, "들어온 일", Q, "종류를 보고 나눠요", order=1, fs=34, mono=False))
ROUTE = [("리뷰 분류, 낱말 추출, 형식 바꾸기", "Haiku · 로컬", "출력이 짧고 정답이 분명해요", OK),
         ("답글, 요약, 매뉴얼 답변", "Sonnet", "고객이 읽는 글이라 질이 중요해요", TOK),
         ("계획, 코드 수정, 에이전트", "Opus", "틀려서 다시 하는 비용이 더 커요", SET)]
for k, (job, m, why_, col) in enumerate(ROUTE):
    y = 230 + k * 210
    o.append(arrow(444, 520, 600, y + 80, col, 2 + k, 4, 16))
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:610px;top:{y}px;width:1214px;height:160px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {col};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 32px">'
             + p(f"width:300px;flex:none;font-family:{MONO};font-size:34px;font-weight:700;color:{col};white-space:nowrap", e(m))
             + '<div style="flex:1;display:flex;flex-direction:column;gap:6px">'
             + p(f"font-size:30px;font-weight:700;color:{INK};word-break:keep-all", e(job))
             + p(f"font-size:24px;color:{SUB};word-break:keep-all", e(why_)) + '</div></div>')
o.append(caption(890, "표는 출발점이에요. 옮기기 전에 같은 평가 질문으로 두 모델의 점수를 비교해요.", 4))
d.save("route", o, "모든 일을 가장 비싼 모델에 보낼 필요는 없어요. 리뷰를 좋음, 나쁨, 섞임으로 분류하는 일은 출력이 낱말 하나이고 정답이 분명해서 작은 모델부터 써 볼 만해요. 답글이나 요약, 매뉴얼을 보고 쓰는 답은 고객이 직접 읽는 글이니 중간 모델에서 시작해요. 계획을 세우거나 코드를 고치는 에이전트는 중간에 한 번 틀리면 여러 단계를 다시 실행하게 돼서, 큰 모델이 오히려 쌀 수 있어요. AI 에이전트와 하네스 1강에서는 종류에 따라 프롬프트를 나눠서 보냈는데, 여기서는 종류에 따라 모델을 나눠서 보내는 거예요. 이 표는 시작할 때 쓰는 기준이고, 실제로 옮길지는 평가 점수를 보고 정해요.", part=("p5", "모델 나눠 쓰기"))

o = d.page("route_cost", "5. 모델 나눠 쓰기", "분류만 Haiku로 옮겨도 하루 16.86달러가 10.55달러로 줄어요")
RC_ = [("모두 Sonnet 5.5", 16.86, TOK), ("분류는 Haiku 5.5, 답글은 Sonnet 5.5", 10.55, OK), ("모두 Haiku 5.5", 0.84, GRAY)]
for k, (lab, v, col) in enumerate(RC_):
    y = 260 + k * 170
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:30px;font-weight:700;color:{INK}", e(lab), fade(1 + k)))
    o.append(bar(96, y + 56, v * 79, 56, col, 1 + k, value=f"{v:.2f}달러", fs=32))
o.append(tag(96 + 10.55 * 79 + 220, 260 + 170 + 84, "37% 줄어요", OK, 2, size=30))
o.append(caption(820, "남은 비용은 대부분 답글이에요. 답글도 옮기려면 두 모델의 평가 점수를 먼저 비교해요.", 3))
d.save("route_cost", o, "2파트의 기록으로 모델을 나눠 쓸 때의 비용을 계산했어요. 모두 Sonnet 5.5로 보내면 하루 16.86달러예요. 분류 다섯 번만 Haiku 5.5로 옮기고 답글은 Sonnet 5.5에 두면 10.55달러로 37%가 줄어요. 이때 남은 금액은 대부분 답글의 비용이에요. 모두 Haiku로 보내면 0.84달러까지 내려가지만, 작은 모델이 쓴 답글을 고객에게 그대로 보내도 될 때의 이야기예요. 그래서 옮기기 전에 RAG 7강이나 LangChain과 LangGraph 7강에서 한 것처럼 같은 평가 질문으로 두 모델의 점수를 재고, 점수가 거의 같을 때 옮겨요. 가운데 막대의 값은 기록한 토큰 수로 계산한 거예요.")

# =====================================================================================================================
# part 6: 실제 상황
# =====================================================================================================================
o = d.page("month", "6. 실제 상황", "하루 비용에 30을 곱해 한 달 예산을 잡아요")
MO = [["Haiku 5.5", "0.84", "25.29"], ["Sonnet 5.5", "16.86", "505.80"], ["Opus 5.5", "33.72", "1,011.60"]]
o.append(table(96, 220, 1728, [("모델", 560), ("하루 (달러)", 520), ("한 달, ×30 (달러)", 648)], MO, fs=40, rowh=120, mono_cols=(1, 2),
               colors={(r, 2): TOK for r in range(3)}, attrs=STAGGER(1, 90)))
ty = 220 + table_h(MO, 120) + 50
o.append(p(f"position:absolute;left:96px;top:{ty}px;font-size:30px;font-weight:700;color:{ERR}", "이 계산에 빠진 것", rise(2)))
o.append(p(f"position:absolute;left:96px;top:{ty + 56}px;width:1728px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all",
           "실패해서 다시 보낸 요청 · 에이전트가 도구를 쓰며 반복한 호출 · 평가를 실행한 호출 · 늘어나는 고객", rise(2)))
o.append(caption(ty + 180, "서비스를 시작하면 날마다 기록을 합쳐서 예상과 비교해요.", 3))
d.save("month", o, "하루 비용에 30을 곱해서 한 달 예산을 잡아 볼게요. 같은 묶음을 하루에 1만 번 실행하면 한 달에 Sonnet 5.5는 505.80달러, Opus 5.5는 1,011.60달러예요. 한 달 금액은 반올림하기 전의 하루 금액으로 계산했어요. 실제 요금은 이보다 많이 나올 때가 많아요. 실패해서 다시 보낸 요청, 에이전트가 도구를 쓰면서 여러 번 호출한 것, 평가를 실행하느라 호출한 것이 여기에는 들어 있지 않거든요. 그래서 이 금액은 처음 예산을 잡을 때 쓰고, 서비스를 시작한 다음에는 2파트처럼 남긴 기록을 날마다 합쳐서 비교해요. 클라우드 모델이라면 응답의 usage에 있는 토큰 수를 그대로 기록하면 돼요.")

L04 = O("170-04").split("\n")
o = d.page("agent_tokens", "6. 실제 상황", "같은 질문인데 도구 설명과 앞 대화를 붙이면 열 배예요")
rows = [("cmd", "uv run --with ollama tools/gen_slides_extra.py")] + out_rows("\n".join(L04))
t = Term(96, 200, 1728, rows, fs=36, title="터미널 · 같은 질문 \"스프링노트 얼마예요?\"", sid="agent_tokens")
o.append(t.html())
o.append(t.mark(1, 1, "40토큰", TOK))
o.append(t.mark(2, 2, "278토큰", TOK))
o.append(t.mark(3, 3, "408토큰", TOK))
by = 200 + t.h + 60
for k, (lab, v) in enumerate((("규칙 + 질문", 40), ("+ 도구 설명 2개", 278), ("+ 앞 대화 6줄", 408))):
    o.append(bar(420, by + k * 90, v * 3, 62, TOK, 1 + k, label_=lab, value=f"{v}토큰", fs=34))
o.append(caption(by + 3 * 90 + 24, "질문은 그대로이고, 함께 보내는 글만 늘었어요.", 4))
d.save("agent_tokens", o, "스프링노트 얼마예요라는 같은 질문을 세 번 보냈어요. 규칙과 질문만 보내면 입력이 40토큰이에요. 가격 조회와 주문 조회 도구의 설명을 붙이면 278토큰이 되고, 앞 대화 여섯 줄까지 붙이면 408토큰이에요. 질문만 보고 비용을 예상했다면 실제 입력은 열 배가 넘어요. 에이전트는 도구를 쓸 때마다 이 입력을 처음부터 다시 보내요. 도구가 열 개로 늘고 대화가 길어지면 질문 하나에 수천 토큰을 쓰게 돼요. AI 에이전트와 하네스 2강에서 규칙 파일과 도구 설명이 입력 토큰의 대부분을 차지했던 것도 같은 이유예요. 그래서 에이전트의 비용은 질문 길이로 짐작하지 말고 실제 기록으로 확인해요. 이 출력은 tools 폴더의 gen_slides_extra.py로 따로 받았고, 입력만 비교하려고 답은 한 토큰만 받았어요.")

o = d.page("limit", "6. 실제 상황", "지출은 콘솔에서, 호출 횟수는 코드에서 제한해요")
LIM = [("콘솔", "한 달 지출 한도", "한도에 닿으면 요청이 400 오류로 실패해요", TOK),
       ("코드", "호출 횟수, 토큰 수 한도", "LangChain과 LangGraph 4강의 호출 횟수 제한", SET),
       ("호출 하나", "출력 토큰 상한", "Ollama는 num_predict, Anthropic은 max_tokens", SET),
       ("기록", "하루 합계와 알림", "한도에 닿기 전에 담당자에게 알려요", OK)]
for k, (where, what, how, col) in enumerate(LIM):
    y = 220 + k * 150
    o.append(f'<div{rise(1 + k)}{DIM("lim")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:32px">'
             + p(f"width:240px;flex:none;font-size:34px;font-weight:900;color:{col};white-space:nowrap", e(where))
             + p(f"width:560px;flex:none;font-size:34px;font-weight:700;color:{INK};white-space:nowrap", e(what))
             + p(f"flex:1;font-size:28px;color:{SUB};word-break:keep-all", e(how)) + '</div>')
o.append(caption(850, "지출 한도에 닿으면 서비스도 멈추니, 알림은 그보다 낮은 금액에서 보내요.", 4))
d.save("limit", o, "요금이 예산을 넘지 않게 네 군데에서 막아요. 먼저 클라우드 콘솔에서 한 달 지출 한도를 정해요. Anthropic은 직접 정한 한도에 닿으면 요청을 400 오류로 거절해요. 요금은 더 나가지 않지만 고객도 답을 받지 못하게 돼요. 그래서 기록을 날마다 합쳐 보고, 한도보다 낮은 금액에서 먼저 알림을 보내요. 코드에도 한도를 둬요. LangChain과 LangGraph 4강에서 에이전트의 모델 호출 횟수를 제한한 것처럼, 요청 하나가 쓸 수 있는 호출 수와 토큰 수를 정해요. 반복문을 잘못 짜서 같은 요청이 계속 나가면 이 한도가 가장 먼저 멈춰요. 호출 하나에는 3파트에서 본 출력 토큰 상한을 넉넉하게 정해요. 고객마다 하루 한도를 두는 방법은 LLM API와 프롬프팅 7강에서 배웠어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["첫 호출만 몇 초 더 걸려요", "모델을 메모리에 올리고, 앞부분을 처음 읽어요", "정상이에요. 시간을 비교할 때 첫 호출은 빼요"],
           ["두 번째도 빨라지지 않아요", "앞부분이 요청마다 달라요 (시각, 바뀌는 순서)", "바뀌는 값을 프롬프트의 뒤로 옮겨요"],
           ["답이 중간에 잘려요", "num_predict 상한에 걸렸어요", "길이는 프롬프트에 적고 상한을 늘려요"],
           ["예상보다 요금이 많이 나와요", "토큰을 세는 방법이 다르고, 재시도와 반복이 빠졌어요", "응답의 usage 값을 기록해서 합쳐요"]],
          "실습하면서 만날 수 있는 증상이에요. 오늘은 오류 메시지가 나오는 경우가 거의 없어서 증상으로 정리했어요. 시간을 잴 때 첫 호출이 느린 것은 모델을 메모리에 올리기 때문이니 비교할 때 빼고 봐요. 캐시를 써도 빨라지지 않으면 프롬프트의 맨 앞에 바뀌는 값이 있는지 먼저 확인해요.",
          cols=(("메시지·증상", 520), ("원인", 640), ("해결", 568)), fs=28, rowh=136)
d.recap([("호출마다 토큰을 기록할 때", "eval_count", "response.prompt_eval_count, eval_count", TOK),
         ("걸린 시간을 잴 때", "perf_counter", "time.perf_counter() - start", TIME),
         ("토큰을 요금으로 바꿀 때", "cost()", "(입력 × 입력 단가 + 출력 × 출력 단가) / 1e6", TOK),
         ("답이 길어서 비쌀 때", "프롬프트", '"해요체 두 문장으로"', Q),
         ("답이 끝없이 길어질 때", "num_predict", 'options={"num_predict": 30}', SET),
         ("같은 매뉴얼을 계속 보낼 때", "캐시", "바뀌지 않는 글을 앞에, 질문을 뒤에", TIME)],
        "다음 강의에서는 요청 하나를 단계로 나눠 느린 곳을 찾고, 요청마다 JSON 기록을 남겨요.",
        "오늘 배운 것을 언제 쓰는지 정리할게요. 먼저 호출할 때마다 응답의 토큰 수와 걸린 시간을 기록하고, cost 함수로 단가를 곱해서 요금으로 바꿔요. 답이 길어서 비싸면 프롬프트에 길이를 적고, 끝없이 길어지는 답은 num_predict로 막아요. 같은 매뉴얼을 계속 보낸다면 바뀌지 않는 글을 앞에 둬서 캐시를 써요. 쉬운 일은 평가 점수를 확인한 다음 작은 모델로 옮겨요. 다음 강의에서는 요청 하나를 임베딩, 검색, 모델 호출, 답 검사로 나눠 시간을 재고, 요청마다 기록을 남기는 방법을 배워요.")
d.cheatsheet("LLM 비용을 계산하고 줄이는 방법",
             ("코드와 계산", TOK, [("prompt_eval_count", "입력 토큰 수"), ("eval_count", "출력 토큰 수"), ("prompt_eval_duration", "입력을 읽은 시간 (나노초)"),
                              ("num_predict", "출력 토큰 상한"), ("keep_alive=0", "모델을 메모리에서 내리기"), ("÷ 1,000,000", "단가는 100만 토큰당 금액")]),
             ("용어", A, [("입력 토큰", "모델에 보낸 글 전체"), ("출력 토큰", "모델이 만든 답, 입력 단가의 5배"), ("프롬프트 캐시", "같은 앞부분을 다시 읽지 않기"),
                         ("캐시 쓰기, 읽기", "입력의 1.25배, 20분의 1 (Sonnet)"), ("모델 나눠 쓰기", "쉬운 일은 작은 모델로"), ("배치 API", "급하지 않은 요청, 절반 가격")]),
             "왼쪽은 오늘 쓴 코드와 계산식이고, 오른쪽은 오늘 나온 용어예요. 단가는 바뀔 수 있으니 실제로 계산할 때는 가격 페이지를 다시 확인해요.", kw=(370, 300))

PARTS = [("Lightbulb", Q, "들어가기", "bill", "big"), ("Code", TOK, "기록하기", "ask_code", "split"), ("Chat", A, "답 짧게 받기", "short_code", "cut"),
         ("Database", TIME, "캐시", "cache_idea", "cache_order"), ("Link", OK, "모델 나눠 쓰기", "route", "route_cost"), ("Star", SET, "실제 상황", "month", "limit")]
WANT = ["cover", "toc", "bill", "what", "big", "ask_code", "log_out", "prices", "cost_calc", "split", "short_code", "short_out", "cut",
        "cache_idea", "cache_out", "cache_cloud", "cache_order", "route", "route_cost", "month", "agent_tokens", "limit", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 같은 일이 모델에 따라 40배까지 차이 나는 요금을 보고, 무엇에 요금을 매기는지 알아봐요. 2파트에서 호출마다 토큰과 시간을 기록해 요금으로 계산하고, 3파트에서 답을 짧게 받아요. 4파트에서는 같은 앞부분을 다시 읽지 않는 캐시를 쓰고, 5파트에서는 일에 맞는 모델로 나눠 보내요. 6파트에서는 한 달 예산을 잡고, 도구 설명과 앞 대화가 늘리는 입력을 확인한 다음, 한도를 정해요.")
