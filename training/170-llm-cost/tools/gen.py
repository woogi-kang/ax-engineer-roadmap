"""Generates every slide of "비용과 토큰" (LLM 운영 1강) and slides/deck.json.

Story: the same batch (five reviews sorted, one reply written) costs 1.45 dollars a day on one model and 57.92 on another.
Part 1 shows that bill and what a cloud model charges for (input and output tokens). Part 2 logs every call (usage.py),
reads the log and turns tokens into dollars with the price table. Part 3 shortens the answer (two sentences, num_predict).
Part 4 is the cache: the same prefix is read once, and the cloud price of a cached read. Part 5 sends easy work to a
small model. Part 6 is a month estimate, the hidden tokens of tools and history, and where to put limits.

Real output: tools/gen_responses.py (README answers, 170-01..03) and tools/gen_slides_extra.py (170-04, input tokens
with tool definitions and history), Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M on 2026-12-21. Prices are the
Anthropic price table checked 2026-12-21 (README). Dollar figures not printed by a script (the 78% split, routing,
the month) are arithmetic on those outputs and prices, and the notes say so.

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
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 시간은 컴퓨터마다 크게 달라요."
PRICE = " 단가는 2026-12-21에 확인한 Anthropic 가격표 값이에요."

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


def ctag(cx, y, text, color, order=None, size=28):
    """A label without an arrow, centered on cx."""
    return p(f"position:absolute;left:{cx - 400:.0f}px;top:{y - size * 0.72:.0f}px;width:800px;text-align:center;font-size:{size}px;font-weight:700;line-height:1.45;color:{color};white-space:nowrap",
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
art = [chip(1120, 300, "입력 303", "#8FB3FF", rise(1), fs=34, bg="#252C3A"),
       chip(1120, 400, "출력 229", "#5FD3D9", rise(1) + DELAY(120), fs=34, bg="#252C3A"),
       p(f"position:absolute;left:1400px;top:352px;font-family:{MONO};font-size:34px;font-weight:700;color:#BFC6D4", "× 단가", fade(2)),
       arrow(1430, 470, 1430, 560, "#8FB3FF", 2, 4, 16),
       p(f"position:absolute;left:1300px;top:590px;font-family:{MONO};font-size:72px;font-weight:900;color:#F6F5F1", "$28.96", rise(3)),
       p(f"position:absolute;left:1300px;top:690px;font-size:28px;color:#BFC6D4", "Sonnet 5.5, 하루 1만 번", fade(3))]
d.cover(["LLM 호출의", "비용과 토큰"], ["호출마다 토큰과 시간을 남기고,", "단가표로 바꿔 줄여요"], art,
        "앞 과목들에서 리뷰 나누기, 답글 쓰기, 매뉴얼 답하기를 만들었어요. 손님이 많아지면 이 호출이 하루에 수천, 수만 번 일어나요. 오늘은 호출 한 번마다 토큰 수와 시간을 남기고, 그 숫자를 클라우드 모델 단가로 바꿔 하루 비용을 어림해요. 오른쪽 숫자는 오늘 실제로 센 토큰 수와 Sonnet 5.5 단가로 셈한 하루 값이에요. 그다음 답 길이, 캐시, 모델 고르기로 이 숫자를 줄여요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
L01 = O("170-01").split("\n")
o = d.page("bill", "1. 들어가기", "같은 일인데 모델에 따라 하루 1.45달러와 57.92달러예요")
o.append(p(f"position:absolute;left:96px;top:220px;width:1728px;font-size:30px;font-weight:700;color:{Q}",
           "리뷰 5개 나누기 + 답글 1개, 이 묶음을 하루 1만 번 돌리면", rise(1)))
BILL = [("Haiku 5.5", 1.45), ("Sonnet 5.5", 28.96), ("Opus 5.5", 57.92)]
for k, (m, v) in enumerate(BILL):
    y = 340 + k * 150
    o.append(bar(420, y, v * 20.8, 80, TOK if k < 2 else ERR, 2, tid=f"b{k}", label_=m, value=f"{v:.2f}달러", fs=36))
o.append(p(f"position:absolute;left:420px;top:738px;width:{57.92 * 20.8:.0f}px;text-align:right;font-size:32px;font-weight:700;color:{ERR}", "Haiku의 40배", fade(3)))
o.append(caption(860, "세 줄 모두 토큰 수는 똑같아요. 고른 모델의 단가만 달라요.", 3))
d.save("bill", o, "앞 과목에서 만든 리뷰 나누기와 답글 쓰기를 한 묶음으로 보고, 이 묶음이 하루 1만 번 돈다고 쳤어요. 같은 묶음을 Haiku 5.5로 돌리면 하루 1.45달러, Sonnet 5.5는 28.96달러, Opus 5.5는 57.92달러예요. 토큰 수는 세 줄 모두 같아요. 고른 모델의 단가만 다른데 40배 차이가 나요. 한 달이면 이 차이가 서른 배로 커져요. 오늘은 이 숫자가 어디서 나오는지 직접 셈하고, 같은 일을 덜 쓰는 방법을 봐요. 막대의 값은 log_costs.py가 찍은 마지막 세 줄이에요." + PRICE + RUNN, part=("p1", "들어가기"))

o = d.page("what", "1. 들어가기", "클라우드 모델은 읽은 토큰과 쓴 토큰에 따로 값을 매겨요")
IN_PARTS = [("규칙", 170, SLATE, "#FFFFFF"), ("앞 대화", 190, GRAY, "#FFFFFF"), ("자료", 190, TOK, "#FFFFFF"), ("도구 설명", 230, TOOL, "#FFFFFF"), ("질문", 130, Q, "#FFFFFF")]
o.append(strip(96, 290, 160, IN_PARTS, 1, fs=32))
o.append(p(f"position:absolute;left:96px;top:234px;font-size:30px;font-weight:700;color:{TOK}", "입력 토큰 (모델이 읽은 것 전부)", fade(1)))
o.append(arrow(1020, 370, 1176, 370, INK, 2))
o.append(nbox(1184, 290, 220, 160, "모델", INK, order=2, fs=38, mono=False))
o.append(arrow(1412, 370, 1500, 370, A, 2))
o.append(strip(1508, 290, 160, [("답", 316, A, "#FFFFFF")], 2, fs=32))
o.append(p(f"position:absolute;left:1508px;top:234px;font-size:30px;font-weight:700;color:{A}", "출력 토큰", fade(2)))
o.append(p(f"position:absolute;left:96px;top:590px;width:1728px;font-size:60px;font-weight:700;color:{INK};white-space:nowrap",
           f'<span style="color:{TOK}">입력 토큰 × 입력 단가</span>  +  <span style="color:{A}">출력 토큰 × 출력 단가</span>', rise(3)))
o.append(p(f"position:absolute;left:96px;top:700px;font-size:36px;color:{SUB}", "÷ 1,000,000 (단가는 100만 토큰당 달러)", rise(3)))
o.append(ctag(941, 486, "손님이 친 것은 이것뿐", Q, 4, size=30))
o.append(caption(860, "질문이 몇 토큰이어도, 같이 보내는 규칙과 자료와 도구 설명이 모두 입력이에요.", 4))
d.save("what", o, "클라우드 모델은 한 번 부를 때마다 두 가지 토큰 수로 값을 매겨요. 모델이 읽은 토큰이 입력이고, 모델이 쓴 토큰이 출력이에요. 입력에는 손님이 친 질문만 들어가는 게 아니에요. 시스템 프롬프트의 규칙, 앞 대화, RAG로 붙인 자료, 에이전트라면 도구 설명까지 매번 같이 가요. 그래서 질문은 몇 토큰인데 입력은 수백, 수천 토큰이 돼요. 값은 입력 토큰에 입력 단가를, 출력 토큰에 출력 단가를 곱해 더하고, 단가가 100만 토큰당 값이라 100만으로 나눠요. 로컬 모델은 돈 대신 시간과 컴퓨터를 쓰고, 그 시간도 오늘 같이 재요. 띠의 칸 크기는 비율을 보여 주려고 그린 그림이에요.")

o = d.page("big", "1. 들어가기", "호출마다 남기고, 단가로 셈하고, 세 가지로 줄여요")
FLOW = [("호출", "ollama.chat()", Q, 96), ("기록 한 줄", "토큰 수, 걸린 시간", TOK, 538), ("단가표", "100만 토큰당 달러", TOK, 980), ("어림", "하루, 한 달", TOK, 1422)]
for k, (h, s, c, x) in enumerate(FLOW):
    o.append(nbox(x, 260, 402, 150, h, c, s, order=1 + k, fs=34, mono=False))
    if k < 3:
        o.append(arrow(x + 410, 335, x + 434, 335, c, 2 + k, 5, 14))
CUTS = [("답 짧게", "출력이 다섯 배 비싸요", A, "3파트"), ("캐시", "같은 앞부분은 한 번만", TIME, "4파트"), ("모델 나눠 쓰기", "쉬운 일은 싼 모델로", OK, "5파트")]
for k, (h, s, c, part_) in enumerate(CUTS):
    x = 96 + k * 584
    o.append(nbox(x, 560, 560, 150, h, c, s, order=5, fs=34, mono=False, attrs=DELAY(k * 120)))
    o.append(p(f"position:absolute;left:{x}px;top:722px;width:560px;text-align:center;font-size:22px;font-weight:700;color:{GRAY}", part_, fade(5)))
o.append(arrow(1623, 418, 1623, 548, TOK, 5, 4, 14))
o.append(label(1623, 474, "줄일 곳 찾기", TOK, 5, size=24, mono=False))
o.append(caption(820, "재지 않으면 줄일 곳도 몰라요. 2파트가 기록, 3~5파트가 줄이기예요.", 5))
d.save("big", o, "오늘의 큰 그림이에요. 모델을 부를 때마다 응답에 든 토큰 수와 걸린 시간을 기록에 한 줄 남겨요. 그 기록을 단가표로 바꾸면 하루, 한 달 비용이 어림돼요. 어디서 돈이 나가는지 보이면 줄일 곳이 보여요. 줄이는 방법은 세 가지예요. 출력이 입력보다 다섯 배 비싸서 답을 짧게 받는 것, 앞부분이 같은 프롬프트를 다시 읽지 않는 캐시, 쉬운 일을 작고 싼 모델로 보내는 것이에요. 2파트에서 기록과 셈을 하고, 3파트부터 하나씩 해 봐요.")

# =====================================================================================================================
# part 2: 기록하기
# =====================================================================================================================
o = d.page("ask_code", "2. 기록하기", "응답에 든 토큰 수를 호출마다 한 줄씩 남겨요")
c = Code(96, 200, 1728, src("usage.py", 17, 35), title="usage.py", lang="py", fs=21, sid="ask_code")
o.append(c.html())
i_in, i_out = c.find('"input"'), c.find('"output"')
o.append(c.mark(1, i_in, "response.prompt_eval_count", TOK))
o.append(c.tag(1, i_in, "읽은 토큰 (입력)", TOK))
o.append(c.mark(2, i_out, "response.eval_count", A))
o.append(c.tag(2, i_out, "쓴 토큰 (출력)", A))
i_s = c.find('"seconds"')
o.append(c.mark(3, i_s, "time.perf_counter() - start", TIME))
o.append(c.tag(3, i_s, "걸린 시간", TIME))
o.append(c.mark(3, c.find('"prompt_seconds"'), "response.prompt_eval_duration / 1e9", TIME))
o.append(why("기록이 없으면 청구서가 와도 어느 일이 돈을 썼는지 몰라요", 4))
d.save("ask_code", o, "usage.py의 ask 함수예요. LLM API와 프롬프팅 2강에서 본 응답 칸 이름을 그대로 써요. prompt_eval_count가 모델이 읽은 토큰 수, eval_count가 모델이 쓴 토큰 수예요. 부르기 전에 time.perf_counter로 시작 시각을 잡고, 끝난 뒤 빼서 걸린 초를 구해요. prompt_eval_duration은 입력을 읽는 데 걸린 시간이고 나노초라서 1e9로 나눠 초로 바꿔요. 이 값은 4파트 캐시에서 다시 봐요. 이렇게 모은 한 줄 한 줄이 LOG 목록에 쌓여요. label에 무슨 일이었는지 적어 두면, 나중에 분류와 답글 중 어디서 돈이 나갔는지 나눠 볼 수 있어요. 클라우드 API도 응답에 usage 칸으로 같은 숫자를 줘요.", part=("p2", "기록하기"))

o = d.page("log_out", "2. 기록하기", "답글 하나가 분류 다섯 번보다 토큰도 시간도 더 써요")
rows = [("cmd", "uv run src/log_costs.py")] + out_rows("\n".join(L01[:8]))
t = Term(96, 200, 1728, rows, fs=38, title="터미널", sid="log_out")
o.append(t.html())
o.append(t.rows_band(1, 2, 6, TOK, 0.20))
o.append(t.tag(1, 4, "분류는 출력 3토큰, 0.5초 안팎", TOK, size=32))
o.append(t.rows_band(2, 7, 7, A, 0.30))
o.append(t.tag(2, 7, "출력 214토큰, 20.5초", A, size=32))
o.append(t.mark(3, 8, "303토큰", TOK))
o.append(t.mark(3, 8, "229토큰", A))
o.append(caption(200 + t.h + 50, "분류 다섯 번의 출력을 다 더해도 15토큰이에요. 답글 한 번이 그 열네 배를 써요.", 4))
d.save("log_out", o, "log_costs.py는 리뷰 다섯 개를 분류하고 답글 하나를 써요. 분류는 한 번에 입력 50토큰 안팎, 출력은 좋음이나 나쁨 같은 낱말 하나라 3토큰이에요. 0.5초면 끝나요. 답글은 입력이 54토큰으로 분류와 비슷한데, 출력이 214토큰이고 20.5초 걸렸어요. 시간이 출력 토큰 수를 따라가요. 모델은 토큰을 하나씩 이어 쓰니까요. 합계는 입력 303토큰, 출력 229토큰이에요. 이 토큰 수는 이 로컬 모델이 센 값이라, Claude 모델로 보내면 같은 글도 토큰 수가 조금 달라요. 어림에만 쓰고, 실제 청구는 콘솔의 사용량으로 확인해요." + RUNN)

o = d.page("prices", "2. 기록하기", "같은 표에서 출력 단가는 입력의 다섯 배예요")
PR = [["Haiku 5.5", "0.10", "0.50", "0.125", "0.01"], ["Sonnet 5.5", "2.00", "10.00", "2.50", "0.10"], ["Opus 5.5", "4.00", "20.00", "5.00", "0.20"]]
COLS = [("모델 (100만 토큰당 달러)", 560), ("입력", 260), ("출력", 260), ("캐시 쓰기 5분", 340), ("캐시 읽기", 300)]
o.append(table(96, 230, 1720, COLS, PR, fs=40, rowh=130, mono_cols=(1, 2, 3, 4), colors={(r, 2): A for r in range(3)} | {(r, 1): TOK for r in range(3)}, attrs=STAGGER(1, 80)))
o.append(outline(2, 96 + 560 + 260 - 16, 222, 232, table_h(PR, 130) + 18, A, 5))
o.append(tag(916, 230 + table_h(PR, 130) + 46, "입력의 5배", A, 2, size=32, lead=False))
o.append(caption(860, "단가는 자주 바뀌어요. 쓰기 전에 가격 페이지를 다시 확인해요. (2026-12-21 확인)", 3))
d.save("prices", o, "Anthropic 가격 페이지에서 2026-12-21에 옮긴 단가예요. 단위는 100만 토큰당 달러예요. 어느 모델이든 출력 단가가 입력의 다섯 배예요. 모델이 글을 읽는 것보다 한 토큰씩 써 나가는 일이 훨씬 비싸서 그래요. 그래서 3파트에서 답 길이부터 줄여요. 오른쪽 두 칸은 4파트의 캐시 값이에요. 캐시 읽기는 Sonnet과 Opus에서 입력의 20분의 1, Haiku는 10분의 1이에요. Haiku는 프롬프트가 10만 토큰을 넘으면 더 비싼 단가가 붙어요. 급하지 않은 일을 모아 보내는 배치 API는 입력과 출력 모두 절반이에요. 원화 환율은 바뀌어서 달러로만 적었어요." + PRICE)

o = d.page("cost_calc", "2. 기록하기", "28.96달러는 토큰 수에 단가를 곱해 나온 값이에요")
c = Code(96, 200, 1728, src("usage.py", 38, 41), title="usage.py", lang="py", fs=30, sid="cost_calc")
o.append(c.html())
o.append(c.lsp(1, c.find("return"), 1))
y0 = 200 + c.h + 96
L1 = (f'( <span style="color:{TOK}">303</span> × 2.00 + <span style="color:{A}">229</span> × 10.00 ) ÷ 1,000,000'
      f' = <span style="color:{TOK}">0.002896</span>')
o.append(p(f"position:absolute;left:96px;top:{y0}px;width:1728px;font-family:{MONO};font-size:52px;font-weight:700;color:{INK};white-space:nowrap", L1, rise(2)))
o.append(p(f"position:absolute;left:96px;top:{y0 + 124}px;width:1728px;font-family:{MONO};font-size:52px;font-weight:700;color:{INK};white-space:nowrap",
           f'0.002896 × 10,000번 = <span id="sum" style="color:{TOK}">28.96</span> 달러', rise(3)))
o.append(tag(96, y0 - 26, "합계 토큰 (7쪽 출력)", GRAY, 2, size=28, lead=False))
xs_ = 96 + tw("0.002896 × 10,000번 = ", 52)
o.append(ring(4, xs_ + 14, y0 + 134, tw("28.96", 52) - 28, 56, TOK))
o.append(lspot_off(4))
o.append(caption(y0 + 270, "Sonnet 5.5 단가로 셈했어요. Haiku 5.5면 같은 토큰이 1.45달러예요.", 4))
d.save("cost_calc", o, "cost 함수는 앞 장의 셈을 그대로 코드로 옮긴 거예요. PRICES에서 모델의 단가를 꺼내, 입력 토큰에 입력 단가를, 출력 토큰에 출력 단가를 곱해 더하고 100만으로 나눠요. 아래는 Sonnet 5.5로 직접 넣어 본 값이에요. 합계 입력 303토큰에 2달러, 출력 229토큰에 10달러를 곱하면 묶음 한 번에 0.002896달러예요. 1센트도 안 되는 돈이에요. 그런데 하루 1만 번이면 28.96달러가 돼요. 한 번은 작아도 횟수가 곱해져서 커지는 게 LLM 비용이에요. 1파트 첫 장의 막대가 이 셈으로 나왔어요." + PRICE)

o = d.page("split", "2. 기록하기", "Sonnet으로 셈하면 비용의 78%가 답글 하나에서 나와요")
W = 1728
part_cls, part_rep = 648, 2248
w1 = round(W * part_cls / (part_cls + part_rep))
o.append(strip(96, 300, 130, [("분류 5번  22%", w1, TOK, "#FFFFFF"), ("답글 1번  78%", W - w1, A, "#FFFFFF")], 1, fs=34, attrs=f' id="split"'))
o.append(p(f"position:absolute;left:96px;top:250px;font-size:28px;font-weight:700;color:{INK}", "묶음 한 번의 Sonnet 5.5 값 0.002896달러", fade(1)))
SPL = [["분류 5번", "입력 249", "출력 15", "0.000648달러"], ["답글 1번", "입력 54", "출력 214", "0.002248달러"]]
o.append(table(96, 500, 1728, [("일", 380), ("입력 토큰", 400), ("출력 토큰", 400), ("값", 548)], SPL, fs=34, rowh=100,
               colors={(0, 1): TOK, (1, 2): A, (1, 3): A}, mono_cols=(3,), attrs=STAGGER(2, 90)))
o.append(outline(3, 72, 500 + 88 + 100 - 4, 1776, 108, A, 4))
o.append(caption(860, "줄일 곳은 토큰이 많고 단가가 비싼 출력 쪽이에요. 다음 파트에서 답 길이를 줄여요.", 3))
d.save("split", o, "기록에 label을 남겨 둔 덕분에 묶음을 일별로 나눠 셈할 수 있어요. 분류 다섯 번은 입력 249토큰, 출력 15토큰으로 0.000648달러예요. 답글 한 번은 입력 54토큰에 출력 214토큰으로 0.002248달러예요. 묶음 값의 78%가 답글 하나예요. 출력 214토큰에 비싼 출력 단가 10달러가 곱해진 게 거의 전부예요. 그러니 분류 프롬프트를 아무리 다듬어도 크게 줄지 않고, 답글의 길이를 줄이는 쪽이 효과가 커요. 이 장의 값은 앞 장의 기록을 Sonnet 5.5 단가로 셈한 거예요." + PRICE)

# =====================================================================================================================
# part 3: 답 짧게 받기
# =====================================================================================================================
o = d.page("short_code", "3. 답 짧게 받기", "같은 리뷰에 세 가지로 답글을 받아 비교해요")
c = Code(96, 200, 1728, src("shorter.py", 1, 7), title="shorter.py", lang="py", fs=24, sid="short_code")
o.append(c.html())
o.append(c.under(1, c.find('"그냥"'), "리뷰에 답글을 써요.", GRAY))
o.append(c.mark(2, c.find('"두 문장"'), "해요체 두 문장으로", Q))
o.append(c.mark(3, c.find('"상한 30"'), "num_predict=30", SET))
ly = 200 + c.h + 60
EXPL = [("그냥", "길이를 정하지 않아요", GRAY), ("두 문장", "프롬프트로 길이를 정해요", Q), ("상한 30", "같은 프롬프트에 출력 토큰 상한 30", SET)]
for k, (a_, b_, col) in enumerate(EXPL):
    o.append(p(f"position:absolute;left:96px;top:{ly + k * 92}px;white-space:nowrap;font-size:38px;font-weight:700;line-height:1.45;color:{col}",
               f'<span style="font-family:{MONO};display:inline-block;width:240px">{e(a_)}</span>{e(b_)}', fade(1 + k)))
o.append(why("출력 단가가 다섯 배라, 같은 일이면 답 길이가 비용을 가장 크게 바꿔요", 4))
d.save("short_code", o, "shorter.py는 주문하고 20분 기다렸다는 리뷰 하나에 답글을 세 번 받아요. 첫 번째는 길이를 정하지 않았어요. 두 번째는 시스템 프롬프트에 해요체 두 문장으로라고 길이를 정했어요. 세 번째는 같은 프롬프트에 num_predict 30을 더 줬어요. num_predict는 Ollama의 옵션 이름이고, 모델이 쓸 수 있는 출력 토큰 수의 상한이에요. 클라우드 API에서는 max_tokens가 같은 일을 해요. 세 줄 모두 usage.py의 ask를 거쳐서 토큰 수가 LOG에 남아요. 아래 표는 각 줄이 무엇을 바꿨는지예요.", part=("p3", "답 짧게 받기"))

L02 = O("170-02").split("\n")
o = d.page("short_out", "3. 답 짧게 받기", "두 문장으로 정하니 출력이 214토큰에서 39토큰이 됐어요")
rows = [("cmd", "uv run src/shorter.py")] + out_rows("\n".join(L02), "ai")
fs_ = fit_fs(rows, 1728, 26)
t = Term(96, 200, 1728, rows, fs=fs_, title="터미널", sid="short_out")
o.append(t.html())
o.append(t.mark(1, 1, "출력 214", A))
o.append(t.mark(2, 3, "출력  39", A))
o.append(t.mark(3, 5, "출력  30", SET))
o.append(t.box(4, 3, "5.12달러", lt(TOK), pad=6))
by = 200 + t.h + 90
for k, (lab, v, col) in enumerate((("그냥", 22.48, A), ("두 문장", 5.12, A), ("상한 30", 4.22, SET))):
    o.append(bar(330, by + k * 88, v * 54, 62, col, 4, label_=lab, value=f"{v:.2f}달러", fs=34))
o.append(tag(330, by - 36, "1만 번이면 Sonnet 5.5", GRAY, 4, size=28, lead=False))
d.save("short_out", o, "길이를 정하지 않은 답글은 출력이 214토큰이에요. 이모지까지 붙여서 길게 썼고, 70글자에서 잘라 찍었어요. 두 문장으로 정하니 39토큰이 됐어요. 1만 번이면 Sonnet 5.5로 22.48달러가 5.12달러, 4분의 1 아래로 줄었어요. 프롬프트 한 줄을 바꿨을 뿐이에요. 입력은 길이 지시 몇 토큰만큼 54에서 61로 늘었지만, 입력 단가가 싸서 거의 영향이 없어요. 상한 30은 4.22달러로 더 싸지만, 다음 장에서 보듯 답이 잘려요. 아래 막대는 각 줄 끝의 달러 값이에요." + PRICE + RUNN)

o = d.page("cut", "3. 답 짧게 받기", "num_predict는 30토큰에서 말을 끊어요")
a2 = L02[3].split("답: ", 1)[1]
a3 = L02[5].split("답: ", 1)[1]
cut_at = "다음엔 더 빠르"
b2 = e(a2[:a2.index("이해합니다")]) + hl("이해합니다", Q, 2) + e(a2[a2.index("이해합니다") + 5:a2.index("노력하겠습니다")]) + hl("노력하겠습니다", Q, 2) + e(a2[a2.index("노력하겠습니다") + 7:])
b3 = e(a3[:a3.index(cut_at)]) + hl(cut_at, ERR, 1, 0.32)
o.append(stack(96, 210, 1728, [fbubble("두 문장 · 출력 39토큰", b2, A, 1, 46), fbubble("두 문장 + num_predict 30 · 출력 30토큰", b3, SET, 1, 46),
                               para(f'<span style="color:{SET}">상한</span>은 넘치지 않게 막는 안전장치, <span style="color:{Q}">길이</span>는 프롬프트로 정해요.', 3, size=44)], 34))
o.append(caption(860, "두 문장이라 했는데 세 문장에 \"~습니다\"가 섞였어요. 이런 답을 자동으로 잡는 일은 3강에서 해요.", 3))
d.save("cut", o, "아래 말풍선이 num_predict 30을 준 답이에요. 30토큰째에서 다음엔 더 빠르까지 쓰고 끊겼어요. 모델은 상한이 있는지 모르고 쓰다가 잘려요. 그래서 상한을 길이 조절에 쓰면 손님은 끊긴 문장을 받아요. 상한은 모델이 길게 늘어놓아 비용이 넘치는 것을 막는 안전장치로 넉넉하게 두고, 길이는 프롬프트로 정해요. 위의 두 문장 답도 완벽하지 않아요. 두 문장이라 했는데 세 문장이고, 해요체라 했는데 이해합니다, 노력하겠습니다가 섞였어요. 작은 모델은 이런 지시를 자주 놓쳐요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 두 문장 해요체로 맞게 나왔어요. 맞을 때도 있고 틀릴 때도 있어서 검사가 필요해요. 이런 답을 사람이 매번 보지 않고 잡는 방법은 3강 평가에서 해요." + RUNN)

# =====================================================================================================================
# part 4: 캐시
# =====================================================================================================================
L03 = O("170-03").split("\n")
o = d.page("cache_idea", "4. 캐시", "앞부분이 같으면 두 번째부터는 질문만 새로 읽어요")
QS = ["와이파이 비밀번호는 어디서 봐요?", "생일 할인 있어요?", "포인트는 언제 사라져요?"]
for k, q in enumerate(QS):
    y = 260 + k * 200
    first = k == 0
    o.append(p(f"position:absolute;left:96px;top:{y - 44}px;font-size:26px;font-weight:700;color:{INK}", f"{k + 1}번째 요청", fade(1 + (k > 0))))
    o.append(strip(96, y, 100, [("규칙 + 매뉴얼 6개 파일  약 820토큰", 1180, TOK if first else "#C9D3E8", "#FFFFFF" if first else TOK),
                                (q, 548, Q, "#FFFFFF")], 1 + (k > 0), fs=26))
    o.append(ctag(96 + 1180 / 2, y + 125, "처음부터 읽어요" if first else "기억해 둔 것을 꺼내 써요", TOK, 1 + (k > 0), size=26))
o.append(ctag(96 + 1180 + 274, 260 + 200 + 125, "새로 읽는 건 이 부분뿐", Q, 3, size=26))
o.append(caption(880, "Ollama는 이 일을 저절로 해요. 클라우드 API는 캐시 표시를 붙여 켜요.", 3))
d.save("cache_idea", o, "RAG 과목처럼 매뉴얼을 통째로 시스템 프롬프트에 넣고 질문만 바꿔 세 번 묻는 장면이에요. 세 요청의 앞부분, 규칙과 매뉴얼 6개 파일 약 820토큰은 글자 하나까지 같아요. 바뀌는 건 끝의 질문 몇 토큰뿐이에요. 모델은 첫 요청에서 앞부분을 다 읽고, 읽은 결과를 메모리에 남겨 둬요. 두 번째 요청이 같은 앞부분으로 시작하면 그 결과를 꺼내 쓰고 질문만 새로 읽어요. 이걸 프롬프트 캐시라고 해요. 로컬에서는 시간이 줄고, 클라우드에서는 값이 줄어요. 띠의 길이는 비율을 보여 주려고 그린 그림이에요.", part=("p4", "캐시"))

o = d.page("cache_out", "4. 캐시", "입력은 그대로 830토큰인데 읽는 시간은 7.55초에서 0.40초예요")
CC = 'ollama.generate(model=MODEL, prompt="", keep_alive=0)  # 모델 내리기\n\nfor question in ["와이파이 비밀번호는 어디서 봐요?", "생일 할인 있어요?", "포인트는 언제 사라져요?"]:\n    ask(SYSTEM, question, question)'
c = Code(96, 200, 1728, CC, title="cache_demo.py", lang="py", fs=22, sid="cache_out")
o.append(c.html())
o.append(c.mark(1, 0, "keep_alive=0", SET))
rows = [("cmd", "uv run src/cache_demo.py")] + out_rows("\n".join(L03[:3]))
t = Term(96, 200 + c.h + 24, 1728, rows, fs=26, title="터미널", sid="cache_out")
o.append(t.html())
for k, s_ in ((1, "입력 832토큰"), (2, "입력 824토큰"), (3, "입력 827토큰")):
    o.append(t.under(2, k, s_, lt(TOK), width=4))
o.append(t.box(3, 1, "입력 읽기 7.55초", lt(TIME), pad=2))
o.append(t.mark(4, 2, "입력 읽기 0.40초", TIME))
o.append(t.mark(4, 3, "입력 읽기 0.43초", TIME))
by = 200 + c.h + 24 + t.h + 40
for k, v in enumerate((7.55, 0.40, 0.43)):
    o.append(bar(330, by + k * 52, v * 150, 36, TIME, 4, label_=f"{k + 1}번째 입력 읽기", value=f"{v:.2f}초", fs=24))
d.save("cache_out", o, "cache_demo.py는 먼저 keep_alive 0으로 모델을 메모리에서 내려요. 앞서 읽어 둔 게 하나도 없는 상태에서 시작하려는 거예요. 그다음 같은 시스템 프롬프트로 질문 세 개를 차례로 보내요. 입력 토큰은 세 번 모두 830개 안팎으로 거의 같아요. 그런데 입력을 읽는 시간은 첫 번째가 7.55초, 두 번째와 세 번째는 0.4초 남짓이에요. 두 번째부터는 앞부분을 다시 읽지 않고 질문만 읽었으니까요. 첫 번째 전체 12.8초에는 모델을 메모리에 다시 올리는 시간도 들어 있어요. 응답의 prompt_eval_count는 꺼내 쓴 부분까지 세어서 숫자로는 차이가 안 보이고, 시간에서 보여요." + RUNN)

o = d.page("cache_cloud", "4. 캐시", "클라우드에서는 캐시로 읽은 입력을 20분의 1 값에 받아요")
REQ = '"system": [{"type": "text", "text": "규칙과 매뉴얼 …",\n            "cache_control": {"type": "ephemeral"}}],\n"messages": [{"role": "user", "content": "생일 할인 있어요?"}]'
c = Code(96, 200, 1728, REQ, title="Anthropic API 요청 본문 (참고, 읽기만)", lang="json", fs=24, sid="cache_cloud")
o.append(c.html())
o.append(c.mark(1, 1, '"cache_control": {"type": "ephemeral"}', SET))
o.append(c.tag(1, 1, "여기까지 캐시에 넣어요", SET))
y0 = 200 + c.h + 60
CR = [["캐시 없이", "2,483토큰 × 2.00", "0.00497달러"], ["캐시를 쓰면", "832 × 2.50 (쓰기)  +  1,651 × 0.10 (읽기)", "약 0.00225달러"]]
o.append(table(96, y0, 1728, [("Sonnet 5.5, 세 번", 330), ("셈", 960), ("입력 값", 438)], CR, fs=30, rowh=96, mono_cols=(1, 2),
               colors={(0, 2): TOK, (1, 2): OK}, attrs=STAGGER(2, 100)))
o.append(tag(96 + 330, y0 + 84 + 2 * 96 + 40, "첫 번째는 캐시에 쓰느라 입력보다 25% 비싸고, 다음부터 20분의 1이에요", GRAY, 3, size=26, lead=False))
o.append(caption(y0 + 84 + 2 * 96 + 120, "앞 장의 토큰 수로 셈하면, 5분 안에 이어 물을 때 세 번 만에 입력 값이 절반 아래로 줄어요.", 3))
d.save("cache_cloud", o, "Anthropic API에서는 요청의 한 덩어리에 cache_control 표시를 붙여 캐시를 켜요. 표시를 붙인 곳까지가 캐시에 들어가요. 첫 요청은 그 부분을 캐시에 쓰면서 입력 단가보다 25% 비싼 쓰기 단가를 내요. 다음 요청부터 같은 앞부분은 캐시 읽기 단가 0.1달러, 입력의 20분의 1로 받아요. 캐시는 5분 동안 남고, 읽을 때마다 다시 5분으로 늘어나요. 질문이 그보다 뜸하면 매번 새로 써서 캐시를 안 쓸 때보다 25% 더 내요. 아래 표는 앞 장의 실제 토큰 수를 이 단가로 셈한 값이에요. 캐시 없이 0.00497달러, 캐시를 쓰면 약 0.00225달러예요. 질문 몇 토큰까지 캐시로 셈한 어림이고, cache_demo.py가 찍은 마지막 줄이에요. 위 코드는 API 키가 필요해서 이 강의에서는 돌리지 않고 모양만 봐요. 실제 응답의 usage에는 cache_creation_input_tokens와 cache_read_input_tokens 칸이 따로 와서 캐시가 됐는지 확인할 수 있어요. 앞부분이 너무 짧으면 표시를 붙여도 캐시되지 않으니, 최소 길이는 공식 문서에서 확인해요." + PRICE)

o = d.page("cache_order", "4. 캐시", "바뀌지 않는 것을 앞에, 바뀌는 것을 뒤에 둬요")
o.append(p(f"position:absolute;left:96px;top:226px;font-size:30px;font-weight:700;color:{OK}", "캐시가 되는 순서", fade(1)))
o.append(strip(96, 280, 110, [("규칙", 300, SLATE, "#FFFFFF"), ("도구 설명", 360, TOOL, "#FFFFFF"), ("매뉴얼", 620, TOK, "#FFFFFF"), ("질문", 448, Q, "#FFFFFF")], 1))
o.append(tag(96, 430, "질문 앞까지는 요청마다 같아요", OK, 1, size=26, lead=False))
o.append(p(f"position:absolute;left:96px;top:530px;font-size:30px;font-weight:700;color:{ERR}", "캐시가 안 되는 순서", fade(2)))
o.append(strip(96, 584, 110, [("오늘 12-21 14:03", 300, ERR, "#FFFFFF"), ("규칙", 230, "#E8B4B4", ERR), ("도구 설명", 276, "#E8B4B4", ERR), ("매뉴얼", 474, "#E8B4B4", ERR), ("질문", 448, Q, "#FFFFFF")], 2, attrs=' id="bad"'))
o.append(tag(96, 734, "맨 앞 한 글자가 바뀌면 뒤는 전부 처음부터 다시 읽어요", ERR, 2, size=26, lead=False))
o.append(shake(3, "bad"))
o.append(caption(840, "날짜, 손님 이름, 무작위 순서 목록처럼 바뀌는 값은 질문 쪽으로 옮겨요.", 3))
d.save("cache_order", o, "캐시는 앞에서부터 글자가 같은 데까지만 꺼내 써요. 그래서 순서가 중요해요. 위처럼 규칙, 도구 설명, 매뉴얼처럼 요청마다 같은 것을 앞에 두고, 바뀌는 질문을 맨 뒤에 두면 앞부분 전체가 캐시돼요. 아래처럼 시스템 프롬프트 첫 줄에 지금 시각을 넣으면, 요청마다 맨 앞이 달라져서 뒤의 매뉴얼까지 매번 처음부터 읽어요. 한 글자라도 다르면 거기서부터는 새 글이니까요. 손님 이름, 무작위로 섞은 목록, 요청 번호도 같은 문제를 만들어요. 이런 값이 꼭 필요하면 질문 쪽으로 옮겨요. 띠는 순서를 보여 주려고 그린 그림이에요.")

# =====================================================================================================================
# part 5: 모델 나눠 쓰기
# =====================================================================================================================
o = d.page("route", "5. 모델 나눠 쓰기", "쉬운 일은 작은 모델, 어려운 일은 큰 모델로 보내요")
o.append(nbox(96, 440, 340, 160, "들어온 일", Q, "종류를 보고 나눠요", order=1, fs=34, mono=False))
ROUTE = [("리뷰 분류, 낱말 뽑기, 형식 바꾸기", "Haiku · 로컬", "출력이 짧고 정답이 분명해요", OK),
         ("답글, 요약, 매뉴얼 답", "Sonnet", "글의 질이 중요해요", TOK),
         ("계획, 코드 고치기, 에이전트", "Opus", "틀리면 다시 하는 값이 더 커요", SET)]
for k, (job, m, why_, col) in enumerate(ROUTE):
    y = 230 + k * 210
    o.append(arrow(444, 520, 600, y + 80, col, 2 + k, 4, 16))
    o.append(f'<div{rise(2 + k)} style="position:absolute;left:610px;top:{y}px;width:1214px;height:160px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {col};display:flex;flex-direction:row;align-items:center;gap:28px;padding:0 32px">'
             + p(f"width:300px;flex:none;font-family:{MONO};font-size:34px;font-weight:700;color:{col};white-space:nowrap", e(m))
             + '<div style="flex:1;display:flex;flex-direction:column;gap:6px">'
             + p(f"font-size:30px;font-weight:700;color:{INK};word-break:keep-all", e(job))
             + p(f"font-size:24px;color:{SUB};word-break:keep-all", e(why_)) + '</div></div>')
o.append(caption(890, "에이전트와 하네스 1강의 나눠 보내기와 같은 모양이에요. 나누는 기준이 비용과 난이도예요.", 4))
d.save("route", o, "모든 일을 가장 좋은 모델에 보낼 필요는 없어요. 리뷰를 좋음, 나쁨, 섞임으로 나누는 일은 출력이 낱말 하나고 정답이 분명해서 작고 싼 모델로 충분해요. 오늘 쓴 로컬 모델도 이 일을 해요. 답글, 요약, 매뉴얼 답처럼 글의 질이 손님에게 보이는 일은 중간 모델에 보내요. 계획을 세우거나 코드를 고치는 에이전트는 큰 모델에 보내요. 작은 모델이 틀려서 여러 번 다시 돌면 결국 더 비싸지니까요. 에이전트와 하네스 1강에서 종류마다 다른 프롬프트로 나눠 보냈던 것처럼, 여기서는 종류마다 다른 모델로 나눠 보내요.", part=("p5", "모델 나눠 쓰기"))

o = d.page("route_cost", "5. 모델 나눠 쓰기", "분류만 Haiku로 보내면 하루 28.96달러가 22.80달러가 돼요")
RC_ = [("모두 Sonnet 5.5", 28.96, TOK), ("분류는 Haiku 5.5, 답글은 Sonnet 5.5", 22.80, OK), ("모두 Haiku 5.5", 1.45, GRAY)]
for k, (lab, v, col) in enumerate(RC_):
    y = 260 + k * 170
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:30px;font-weight:700;color:{INK}", e(lab), fade(1 + k)))
    o.append(bar(96, y + 56, v * 46, 56, col, 1 + k, value=f"{v:.2f}달러", fs=32))
o.append(tag(96 + 22.80 * 46 + 220, 260 + 170 + 84, "21% 줄어요", OK, 2, size=30))
o.append(caption(820, "답글이 비용 대부분이라 분류만 옮기면 이만큼이에요. 답글을 옮기려면 두 모델의 평가 점수부터 재요.", 3))
d.save("route_cost", o, "2파트의 기록으로 나눠 보내기를 셈해 봤어요. 모두 Sonnet 5.5면 하루 28.96달러예요. 분류 다섯 번만 Haiku 5.5로 보내고 답글은 Sonnet 5.5에 두면 22.80달러로 21% 줄어요. 생각보다 덜 줄죠. 앞에서 본 것처럼 비용의 78%가 답글이라서 그래요. 모두 Haiku로 보내면 1.45달러까지 떨어지지만, 그건 작은 모델의 답글이 손님에게 내보낼 만할 때 얘기예요. 그래서 모델을 바꾸기 전에 RAG 7강이나 LangChain과 LangGraph 7강처럼 같은 평가 질문으로 두 모델의 점수를 재고, 점수가 거의 같을 때만 싼 모델로 바꿔요. 평가를 자동으로 돌리는 방법은 3강에서 해요. 가운데 줄 값은 기록의 토큰 수로 셈한 거예요." + PRICE)

# =====================================================================================================================
# part 6: 실제 상황
# =====================================================================================================================
o = d.page("month", "6. 실제 상황", "하루 어림에 30을 곱해 한 달 예산을 잡아요")
MO = [["Haiku 5.5", "1.45", "43.44"], ["Sonnet 5.5", "28.96", "868.80"], ["Opus 5.5", "57.92", "1,737.60"]]
o.append(table(96, 220, 1728, [("모델", 560), ("하루 (달러)", 520), ("한 달, ×30 (달러)", 648)], MO, fs=40, rowh=120, mono_cols=(1, 2),
               colors={(r, 2): TOK for r in range(3)}, attrs=STAGGER(1, 90)))
ty = 220 + table_h(MO, 120) + 50
o.append(p(f"position:absolute;left:96px;top:{ty}px;font-size:30px;font-weight:700;color:{ERR}", "이 셈에 빠진 것", rise(2)))
o.append(p(f"position:absolute;left:96px;top:{ty + 56}px;width:1728px;font-size:30px;line-height:1.5;color:{INK};word-break:keep-all",
           "실패해서 다시 보낸 요청 · 에이전트가 도구를 여러 번 부른 반복 · 평가를 돌린 호출 · 손님 수가 느는 것", rise(2)))
o.append(caption(ty + 180, "어림은 시작점이에요. 실제 값은 매일 기록을 합쳐 확인해요.", 3))
d.save("month", o, "하루 값에 30을 곱하면 한 달 예산이 나와요. 같은 묶음을 Sonnet 5.5로 하루 1만 번 돌리면 한 달 868.80달러, Opus 5.5면 1,737.60달러예요. 한 달 값은 하루 값을 반올림하기 전 숫자로 셈했어요. 그런데 이 셈은 늘 실제보다 작게 나와요. 실패해서 다시 보낸 요청, 에이전트가 도구를 부르며 여러 번 돈 반복, 평가를 돌린 호출이 빠졌으니까요. 그래서 어림으로 예산을 잡고, 서비스가 돌기 시작하면 2파트처럼 남긴 기록을 매일 합쳐서 어림과 비교해요. 클라우드라면 응답의 usage 칸 값을 그대로 기록해요." + PRICE)

L04 = O("170-04").split("\n")
o = d.page("agent_tokens", "6. 실제 상황", "도구 설명과 앞 대화는 요청마다 입력으로 다시 가요")
rows = [("cmd", "uv run --with ollama tools/gen_slides_extra.py")] + out_rows("\n".join(L04))
t = Term(96, 200, 1728, rows, fs=36, title="터미널 · 같은 질문 \"라떼 얼마예요?\"", sid="agent_tokens")
o.append(t.html())
o.append(t.mark(1, 1, "36토큰", TOK))
o.append(t.mark(2, 2, "272토큰", TOK))
o.append(t.mark(3, 3, "386토큰", TOK))
by = 200 + t.h + 60
for k, (lab, v) in enumerate((("규칙 + 질문", 36), ("+ 도구 설명 2개", 272), ("+ 앞 대화 6줄", 386))):
    o.append(bar(420, by + k * 90, v * 3.2, 62, TOK, 1 + k, label_=lab, value=f"{v}토큰", fs=34))
o.append(caption(by + 3 * 90 + 24, "질문은 그대로인데 같이 가는 것만 늘었어요.", 4))
d.save("agent_tokens", o, "같은 질문 라떼 얼마예요를 세 번 보냈어요. 규칙과 질문만 보내면 입력 36토큰이에요. 가격 찾기와 주문 찾기 도구 설명 두 개를 붙이니 272토큰이 됐어요. 앞 대화 여섯 줄까지 붙이면 386토큰이에요. 에이전트는 이걸 매 단계 다시 보내요. 도구가 열 개, 대화가 길어지고, 도구를 세 번 부르면 질문 하나에 수천 토큰이 돼요. 에이전트와 하네스 2강에서 규칙 파일과 도구 설명이 대화 창을 차지했던 것과 같은 이야기예요. 그래서 에이전트 비용은 어림 대신 실제 기록으로 재요. 이 출력은 슬라이드용으로 tools/gen_slides_extra.py에서 따로 받았고, 답은 한 토큰만 받았어요." + RUNN)

o = d.page("limit", "6. 실제 상황", "청구 한도는 콘솔에서, 호출 한도는 코드에서 걸어요")
LIM = [("콘솔", "한 달 사용 한도", "넘으면 API가 요청을 받지 않아요", TOK),
       ("코드", "호출 횟수, 토큰 수 한도", "LangChain과 LangGraph 4강의 호출 횟수 제한", SET),
       ("호출 하나", "출력 토큰 상한", "num_predict, 클라우드는 max_tokens", SET),
       ("기록", "날마다 합쳐 보기", "어림과 실제가 벌어지면 바로 알아요", OK)]
for k, (where, what, how, col) in enumerate(LIM):
    y = 220 + k * 150
    o.append(f'<div{rise(1 + k)}{DIM("lim")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;box-sizing:border-box;border-top:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:32px">'
             + p(f"width:240px;flex:none;font-size:34px;font-weight:900;color:{col};white-space:nowrap", e(where))
             + p(f"width:560px;flex:none;font-size:34px;font-weight:700;color:{INK};white-space:nowrap", e(what))
             + p(f"flex:1;font-size:28px;color:{SUB};word-break:keep-all", e(how)) + '</div>')
o.append(caption(850, "한 겹만 두면 코드 실수 하나로 밤새 같은 요청이 돌 수 있어요.", 4))
d.save("limit", o, "비용이 넘치지 않게 여러 겹으로 막아요. 맨 바깥은 클라우드 콘솔의 월 사용 한도예요. 넘으면 API가 요청을 받지 않아서 청구서가 끝없이 커지지 않아요. 그 안쪽은 코드예요. LangChain과 LangGraph 4강에서 에이전트가 모델과 도구를 부르는 횟수를 제한했던 것처럼, 요청 하나가 쓸 수 있는 호출 수와 토큰 수에 한도를 둬요. 호출 하나에는 오늘 본 출력 토큰 상한을 걸어요. 마지막으로 2파트의 기록을 날마다 합쳐 봐요. 반복문 실수 하나로 같은 요청이 밤새 돌면 콘솔 한도에 걸리기 전까지 돈이 나가니까요. 기록을 모아 보는 방법은 다음 강의에서 더 해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["첫 호출만 몇 초 더 걸려요", "모델을 메모리에 올리고, 앞부분을 처음 읽어요", "정상이에요. 시간을 잴 때 첫 호출은 따로 봐요"],
           ["두 번째도 빨라지지 않아요", "앞부분이 매번 달라요 (날짜, 무작위 순서)", "바뀌는 값은 프롬프트 뒤로 옮겨요"],
           ["답이 중간에 잘려요", "num_predict 상한에 걸렸어요", "길이는 프롬프트로 정하고 상한은 넉넉하게"],
           ["어림한 값과 청구서가 달라요", "토큰 세는 방법이 다르고, 재시도와 반복이 빠졌어요", "실제 응답의 usage 값을 기록해 합쳐요"]],
          "오늘 만날 수 있는 증상을 한 표에 모았어요. 오늘은 오류 메시지가 나는 일이 없어서 모두 증상이에요. 시간을 잴 때 첫 호출이 느린 건 모델을 메모리에 올리는 시간 때문이라 늘 따로 봐요. 캐시가 안 되면 프롬프트 앞부분에 바뀌는 값이 있는지부터 찾아요.",
          cols=(("메시지·증상", 520), ("원인", 640), ("해결", 568)), fs=28, rowh=136)
d.recap([("호출마다 토큰을 남겨요", "eval_count", "response.prompt_eval_count, eval_count", TOK),
         ("걸린 시간을 재요", "perf_counter", "time.perf_counter() - start", TIME),
         ("달러로 바꿔요", "cost()", "(입력 × 입력 단가 + 출력 × 출력 단가) / 1e6", TOK),
         ("답 길이를 정해요", "프롬프트", '"해요체 두 문장으로"', Q),
         ("넘치지 않게 막아요", "num_predict", 'options={"num_predict": 30}', SET),
         ("앞부분을 다시 쓰게 해요", "캐시", "바뀌지 않는 것을 앞에, 질문을 뒤에", TIME)],
        "다음 강의에서는 요청 한 번을 단계로 나눠 어디서 시간이 드는지 재고, 요청마다 JSON 기록을 남겨요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 호출마다 응답의 토큰 수와 걸린 시간을 남기고, cost 함수로 단가를 곱해 달러로 바꿔요. 줄일 때는 답 길이를 프롬프트로 정하고, 넘치지 않게 num_predict로 상한을 걸어요. 캐시가 되도록 바뀌지 않는 것을 앞에 두고, 쉬운 일은 작은 모델로 보내요. 다음 강의에서는 요청 하나를 임베딩, 찾기, 모델, 검사 단계로 나눠 재는 추적과, 요청마다 남기는 기록을 만들어요.")
d.cheatsheet("LLM 비용을 재고 줄이는 법",
             ("코드와 셈", TOK, [("prompt_eval_count", "입력 토큰 수"), ("eval_count", "출력 토큰 수"), ("prompt_eval_duration", "입력 읽는 시간 (나노초)"),
                              ("num_predict", "출력 토큰 상한"), ("keep_alive=0", "모델을 메모리에서 내리기"), ("÷ 1,000,000", "단가는 100만 토큰당")]),
             ("낱말", A, [("입력 토큰", "모델이 읽은 것 전부"), ("출력 토큰", "모델이 쓴 것, 입력의 5배 값"), ("프롬프트 캐시", "같은 앞부분은 다시 안 읽어요"),
                         ("캐시 쓰기, 읽기", "입력의 1.25배, 20분의 1 (Sonnet)"), ("나눠 쓰기", "쉬운 일은 작은 모델로"), ("배치 API", "급하지 않은 일, 절반 값")]),
             "왼쪽은 오늘 쓴 코드 이름, 오른쪽은 오늘 배운 낱말이에요. 단가 숫자는 바뀌니 표 대신 가격 페이지를 다시 봐요.", kw=(370, 300))

PARTS = [("Lightbulb", Q, "들어가기", "bill", "big"), ("Code", TOK, "기록하기", "ask_code", "split"), ("Chat", A, "답 짧게 받기", "short_code", "cut"),
         ("Database", TIME, "캐시", "cache_idea", "cache_order"), ("Link", OK, "모델 나눠 쓰기", "route", "route_cost"), ("Star", SET, "실제 상황", "month", "limit")]
WANT = ["cover", "toc", "bill", "what", "big", "ask_code", "log_out", "prices", "cost_calc", "split", "short_code", "short_out", "cut",
        "cache_idea", "cache_out", "cache_cloud", "cache_order", "route", "route_cost", "month", "agent_tokens", "limit", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 같은 묶음이 모델에 따라 40배 차이 나는 청구서에서 시작해, 무엇에 값을 매기는지 봐요. 2파트는 호출마다 토큰과 시간을 남기고 단가로 셈해요. 3파트는 답을 짧게 받고, 4파트는 같은 앞부분을 다시 읽지 않는 캐시를 봐요. 5파트는 일에 맞게 모델을 나눠 쓰고, 6파트는 한 달 예산, 도구 설명의 숨은 토큰, 한도 걸기예요.")
