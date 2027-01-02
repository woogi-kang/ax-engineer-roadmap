"""Generates every slide of "RAG 평가하기" (RAG 7강) and slides/deck.json.

Story: 5강과 6강은 질문 몇 개로 "잘 되네"를 봤어요. Part 1 shows the four numbers a 20-question run gives and splits
the measure in two (찾기, 답하기). Part 2 builds the eval set: customer wording, a real comparison of customer and
manual wording (distance to the gold chunk), and gold chunks a person picks. Part 3 counts 1등 and 3등 안 for the
vector and the mixed search, and shows that the same 16/17 hides different misses. Part 4 counts sources, "없음" and
grounding with an LLM judge, opens the judge's own reasons and lays the 20 results out as tiles. Part 5 re-reads the
judge's four "아니요", counts correctness apart from grounding (src/runs.py), then the two "found but 없음" and the five answers with "sources:" inside. Part 6 changes one line of
the prompt and measures again: what got fixed, what stayed, where the judge wobbled. Part 7 grows the eval set from
real misses and runs it before every release.

Every terminal line is real: tools/gen_responses.py (README answers, 151-01..03) and tools/gen_slides_extra.py
(151-04: customer and manual wording against the gold chunk, 151-05: the judge's reasons) ran Ollama 0.40.25 with
qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b and pgvector/pgvector:pg18. The human verdicts on the judge's four
"아니요" are the README's table, written by a person after reading 151-02.

Layout rules (Stageshow SKILL.md, references/craft, annotations, teaching read for this deck):
1. one focal object a slide: the terminal, the code or one diagram; the rest is a satellite
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (same map as RAG 1~4강): the question orange, retrieved chunk and source blue,
   the model's answer teal, distance and counts purple, errors red, settings (the fixed prompt line) magenta,
   graph nodes green
5. a comparison changes one thing (customer and manual wording, vector and mixed search, one prompt line)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "RAG 평가하기", subject="RAG", n=7)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, SRC, A, SC, ERR, SET, NODE = OR, BL, TEAL, PUR, RED, MAG, GR
NF = "매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요."
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b, pgvector 1.0.0으로 실제로 받은 결과예요. 같은 모델이라도 컴퓨터에 따라 답 글자와 판정이 조금 달라요."
RUNE = " 결과는 qwen3-embedding:0.6b와 pgvector 1.0.0으로 실제로 받은 값이에요."
SRCDIR = Path(HERE, "..", "src")

MAN = {}
for path in sorted(Path(HERE, "..", "data", "manual").glob("*.md")):
    blocks = [b.strip() for b in path.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    for i, b in enumerate(blocks[1:], start=1):
        MAN[f"{path.name}#{i}"] = b


def src_lines(name, start, end):
    """Lines of src/name from the first line starting with start to the first later line starting with end (inclusive)."""
    lines = (SRCDIR / name).read_text(encoding="utf-8").split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith(start))
    j = next(k for k, l in enumerate(lines) if k >= i and l.startswith(end))
    return "\n".join(lines[i:j + 1])


def hi(text, word, color, order=None):
    at = MARK(order) if order else ""
    c = color.lstrip("#")
    rgba = f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},0.2)"
    return e(text).replace(e(word), f'<span{at} style="background:{rgba};color:{color};font-weight:700;border-radius:4px">{e(word)}</span>')


def doc_card(x, y, w, name, text, color, attrs="", fs=30, word=None, order=None):
    body = hi(text, word, color, order) if word else e(text)
    return (f'<div{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:22px 30px;border-radius:16px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{color}", e(name))
            + p(f"margin-top:10px;font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", body) + '</div>')


def flow_card(name, text, color, order=None, fs=38, word=None, word_order=None, word_color=None):
    body = hi(text, word, word_color or color, word_order) if word else e(text)
    return (f'<div{rise(order)} style="box-sizing:border-box;padding:32px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-family:{MONO};font-size:26px;font-weight:700;color:{color}", e(name))
            + p(f"margin-top:14px;font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", body) + '</div>')


R2 = [l.split(" | ") for l in O("151-02").split("\n") if " | " in l]
R3 = [l.split(" | ") for l in O("151-03").split("\n") if " | " in l]
S2 = [l for l in O("151-02").split("\n") if ": " in l and " | " not in l]
S3 = [l for l in O("151-03").split("\n") if ": " in l and " | " not in l]
EVAL = [(q, g) for q, g in __import__("ast").literal_eval(src_lines("eval_set.py", "EVAL_SET = [", "]").split("=", 1)[1].strip())]


def nums(lines):
    return [l.rsplit(": ", 1)[1] for l in lines]


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (lab, val, col) in enumerate((("3등 안에 정답", "17/17", "#8FB3FF"), ("출처", "15/17", "#8FB3FF"), ("근거", "11/15", "#5FD3D9"), ("확인 필요", "5/20", "#FF8A80"))):
    y = 230 + k * 120
    art.append(p(f"position:absolute;left:1120px;top:{y}px;width:300px;font-size:30px;font-weight:700;color:#BFC6D4;white-space:nowrap", e(lab), rise(1 + k // 2) + DELAY(k * 80)))
    art.append(p(f"position:absolute;left:1440px;top:{y - 10}px;font-family:{MONO};font-size:52px;font-weight:700;color:{col};white-space:nowrap", e(val), rise(1 + k // 2) + DELAY(k * 80)))
d.cover(["질문 20개로", "RAG 재기"], ["찾기와 답하기를 따로 세고,", "한 줄 고친 뒤 다시 재요"], art,
        "오늘은 RAG가 얼마나 잘 되는지 숫자로 재요. 5강과 6강에서는 질문 몇 개를 돌려 보고 잘 되네라고 했어요. 오른쪽 숫자 네 개가 질문 20개로 잰 실제 결과예요. 찾기는 17개 모두 3등 안에 정답 조각이 들었고, 출처는 17개 중 15개, 모델 심판은 15개 중 11개에 근거가 있다고 봤어요. 확인 필요가 걸린 답도 20개 중 5개예요. 오늘 이 숫자를 만드는 법과, 숫자를 보고 한 줄 고친 뒤 다시 재는 법을 배워요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("few", "1. 들어가기", "질문 20개로 재면 '잘 되네' 뒤의 실수가 숫자로 보여요")
LAB = [("정답 조각을 출처로 단 답", SRC), ("없는 질문에 '없음'", A), ("심판이 근거 있다고 본 답", A), ("check()가 잡은 답", ERR)]
for k, ((lab, col), line) in enumerate(zip(LAB, S2)):
    x = 96 + k * 440
    val = line.rsplit(": ", 1)[1]
    o.append(p(f"position:absolute;left:{x}px;top:300px;width:400px;font-family:{MONO};font-size:96px;font-weight:700;color:{col};white-space:nowrap", e(val), COUNT(1) if k == 0 else rise(1) + DELAY(k * 120)))
    o.append(p(f"position:absolute;left:{x}px;top:440px;width:400px;font-size:28px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", e(lab), rise(1) + DELAY(k * 120 + 60)))
o.append(p(f"position:absolute;left:96px;top:620px;width:1728px;font-size:30px;line-height:1.5;color:{SUB};word-break:keep-all",
           "5강에서는 질문 네 개가 다 잘 됐어요. 같은 코드에 고객 말투 질문 20개를 넣으니 출처를 놓친 답 둘, 근거가 의심스러운 답 넷, 모양이 깨진 답 다섯이 나왔어요.", rise(2)))
d.save("few", o, "5강의 rag.py를 그대로 두고 질문만 20개로 늘려 돌린 결과예요. 정답 조각이 있는 17개 중 15개가 정답 조각을 출처로 달았어요. 매뉴얼에 없는 질문 셋은 모두 없음으로 답했어요. 모델 심판은 없음이 아닌 답 15개 중 11개만 근거가 있다고 봤어요. check()가 확인 필요를 붙인 답도 20개 중 5개예요. 질문 몇 개로 볼 때는 안 보이던 실수예요. 오늘은 이 숫자를 만드는 코드를 하나씩 보고, 마지막에 숫자 하나를 고쳐요." + RUNN, part=("p1", "들어가기"))

o = d.page("split", "1. 들어가기", "찾기와 답하기를 따로 재야 고칠 곳을 알아요")
o.append(nbox(96, 330, 300, 150, "질문", Q, "평가셋 20개", order=1, fs=34, mono=False))
o.append(arrow(402, 405, 470, 405, Q, 1, 4, 14))
o.append(nbox(476, 330, 380, 150, "search()", SRC, "조각 3개", order=1, fs=32))
o.append(arrow(862, 405, 930, 405, SRC, 2, 4, 14))
o.append(nbox(936, 330, 380, 150, "answer()", A, "답과 출처", order=2, fs=32))
o.append(f'<div{rise(3)} style="position:absolute;left:476px;top:560px;width:380px;box-sizing:border-box;padding:20px 24px;border-radius:14px;border:3px dashed {SC}">'
         + p(f"font-size:28px;font-weight:700;color:{SC}", "찾기 재기") + p(f"margin-top:6px;font-size:24px;line-height:1.45;color:{INK};word-break:keep-all", "정답 조각이 1등인가, 3등 안인가") + '</div>')
o.append(f'<div{rise(4)} style="position:absolute;left:936px;top:560px;width:888px;box-sizing:border-box;padding:20px 24px;border-radius:14px;border:3px dashed {SC}">'
         + p(f"font-size:28px;font-weight:700;color:{SC}", "답하기 재기") + p(f"margin-top:6px;font-size:24px;line-height:1.45;color:{INK};word-break:keep-all", "출처에 정답 조각이 있나, 없는 질문에 '없음'이라 했나, 답의 내용이 자료에 있나, 질문의 정답인가") + '</div>')
o.append(arrow(666, 486, 666, 552, SC, 3, 4, 14, dash=True))
o.append(arrow(1126, 486, 1126, 552, SC, 4, 4, 14, dash=True))
o.append(caption(800, "답이 틀렸을 때 조각을 못 찾아서인지, 찾았는데 잘못 썼는지에 따라 고칠 파일이 달라요.", 5))
d.save("split", o, "RAG는 찾기와 답하기 두 단계예요. 그래서 재는 것도 둘로 나눠요. 찾기는 search()가 돌려준 조각 3개 안에 사람이 정한 정답 조각이 들었는지 세요. 답하기는 answer()의 결과가 정답 조각을 출처로 달았는지, 없는 질문에 없음이라고 했는지, 답의 내용이 자료에만 기댔는지, 질문의 정답이 맞는지 세요. 답이 틀렸을 때 찾기 숫자가 낮으면 6강의 검색 장치를, 찾기는 맞는데 답하기가 틀리면 5강의 프롬프트를 고쳐요. 하나로만 재면 어디를 고칠지 몰라요.")

# =====================================================================================================================
# part 2: 평가셋 만들기
# =====================================================================================================================
SET_CODE = src_lines("eval_set.py", "EVAL_SET = [", "]")
o = d.page("set_code", "2. 평가셋 만들기", "평가셋은 (질문, 정답 조각) 묶음 20개예요")
c = Code(96, 190, 1728, SET_CODE, title="eval_set.py", fs=20, sid="set_code")
o.append(c.html())
o.append(c.mark(1, c.find("비번"), "비번", Q))
o.append(c.mark(1, c.find("공짜"), "공짜", Q))
o.append(c.tag(1, c.find("비번"), "고객이 쓰는 낱말로", Q))
o.append(c.band(2, c.find('"주차할'), c.find('"아이스크림'), A, 0.22))
o.append(c.tag(2, c.find('"배달도'), "매뉴얼에 없는 질문은 정답을 \"\"로", A))
o.append(c.mark(3, c.find('"테라스'), '"shipping.md#3"', SRC))
o.append(c.mark(3, c.find('"강아지'), '"shipping.md#3"', SRC))
o.append(c.tag(3, c.find('"테라스'), "정답 조각이 겹쳐도 돼요", SRC))
d.save("set_code", o, "평가셋은 파이썬 리스트 하나예요. 묶음마다 고객 질문과, 그 질문에 답이 든 조각 이름을 적었어요. 질문은 매뉴얼을 베끼지 않고 비번, 공짜처럼 고객이 실제로 쓸 말로 썼어요. 마지막 셋은 매뉴얼에 없는 질문이라 정답을 빈 글자로 뒀어요. 없음이라고 제대로 답하는지도 재야 하니까요. 강아지 질문과 테라스 질문은 같은 shipping.md#3이 정답이에요. 정답 조각은 사람이 매뉴얼을 읽고 정해요. 평가에서 가장 오래 걸리는 일이에요.", part=("p2", "평가셋 만들기"))

o = d.page("phrasing", "2. 평가셋 만들기", "매뉴얼 말투로 물으면 찾기가 쉬워져 숫자가 부풀어요")
r4 = O("151-04").split("\n")
rows_ = [[l.split(" | ")[0], l.split(" | ")[1], l.split(" | ")[2].replace("정답까지 ", ""), l.split(" | ")[3].replace("1등 ", "")] for l in r4]
cols = {}
for i, r in enumerate(rows_):
    cols[(i, 0)] = Q if r[0] == "고객 말투" else GRAY
    cols[(i, 2)] = SC
    cols[(i, 3)] = ERR if r[3] == "points.md#2" else SRC
o.append(table(96, 200, 1728, [("말투", 220), ("질문", 820), ("정답까지 거리", 340), ("1등", 348)], rows_, fs=26, rowh=86, colors=cols, mono_cols=(2, 3), attrs=STAGGER(1, 80)))
ty = 200 + table_h(rows_, 86)
o.append(f'<div{fade(2)} style="position:absolute;left:78px;top:{200 + 74 + 2 * 86}px;width:1764px;height:{2 * 86}px;box-sizing:border-box;border:4px solid {ERR};border-radius:10px"></div>')
o.append(caption(ty + 40, "\"도장 열 개\", \"무료\"처럼 매뉴얼 낱말을 쓰면 거리가 0.589에서 0.259로 줄고 1등도 맞아요. 고객은 그렇게 묻지 않아요.", 3))
d.save("phrasing", o, "같은 뜻을 고객 말투와 매뉴얼 말투로 물어서 정답 조각까지의 거리와 1등을 비교했어요. 와이파이와 생일은 두 말투 모두 1등이 맞지만, 매뉴얼 말투가 정답에 더 가까워요. 도장 질문은 차이가 커요. 공짜예요라고 물으면 정답까지 0.589라서 1등을 놓치고, 매뉴얼처럼 도장 열 개와 무료를 쓰면 0.259로 가까워져 1등이 맞아요. 평가셋을 매뉴얼 문장으로 만들면 이런 질문이 다 맞은 것처럼 보여요. 실제 고객은 공짜, 비번처럼 물어서, 평가셋도 그 말투로 써야 숫자를 믿을 수 있어요." + RUNE)

o = d.page("gold", "2. 평가셋 만들기", "정답 조각은 사람이 매뉴얼을 읽고 정해요")
items = [flow_card('("테라스 자리 있어요?", "shipping.md#3")', MAN["shipping.md#3"], SRC, 1, word="1층 테라스 자리", word_order=1),
         flow_card('("예약금 얼마예요?", "groups.md#3")', MAN["groups.md#3"], SC, 2, word="예약금 2만 원을 돌려드리지 않아요", word_order=2),
         para("둘째 정답 조각은 예약금이 얼마라고 딱 잘라 말하지 않아요. 이런 애매한 정답은 5파트에서 다시 만나요.", 3, color=SUB, size=30)]
o.append(stack(96, 210, 1728, items, 44))
d.save("gold", o, "정답 조각을 정하는 건 사람이에요. 테라스 자리 질문은 1층 테라스라는 말이 든 shipping.md#3이 정답이에요. 이건 쉽게 정해요. 예약금 질문은 groups.md#3을 정답으로 적었어요. 그런데 그 문단은 당일 취소하면 예약금 2만 원을 돌려주지 않는다고만 해요. 예약금이 2만 원이라고 읽을 수도 있고, 얼마인지는 안 적혀 있다고 읽을 수도 있어요. 평가셋을 만들다 보면 이런 질문이 꼭 생겨요. 5파트에서 모델이 이 질문에 없음이라고 답한 것을 보고, 정답을 다시 생각해 봐요.")

# =====================================================================================================================
# part 3: 찾기 재기
# =====================================================================================================================
EV = src_lines("eval_search.py", "def evaluate", "    print()")
o = d.page("search_code", "3. 찾기 재기", "정답 조각이 1등인지, 3등 안인지를 세요")
c = Code(96, 190, 1728, EV, title="eval_search.py", fs=22, lh=1.4, sid="search_code")
o.append(c.html())
o.append(c.lsp(1, c.find("if not gold:"), 2))
o.append(c.tag(1, c.find("if not gold:"), "없는 질문은 찾기에서 빼요", A))
o.append(c.lsp(2, c.find("found = "), 1))
o.append(c.lsp(3, c.find("if found[0] == gold"), 4))
o.append(c.tag(3, c.find("if gold in found"), "3등 안에 들었나", SC))
o.append(c.lsp(4, c.find("misses.append") - 1, 2))
o.append(c.tag(4, c.find("misses.append") - 1, "틀린 질문은 따로 적어 둬요", ERR))
o.append(lspot_off(5))
d.save("search_code", o, "찾기 재기 함수예요. 정답이 빈 글자인 없는 질문 셋은 찾기에서 빼서 17개만 세요. 각 질문을 찾기 함수 find에 넣고, 돌려받은 조각 3개의 이름을 found 리스트로 만들어요. found의 첫 칸이 정답이면 1등, found 안에 정답이 있으면 3등 안이에요. 1등이 아닌 질문은 따로 모아 뒀다가 끝에 찍어요. 숫자만 보지 않고 틀린 질문을 꼭 열어 보려고요. find 자리에 4강의 뜻으로 찾기와 6강의 섞어 찾기를 번갈아 넣어요.", part=("p3", "찾기 재기"))

o = d.page("search_run", "3. 찾기 재기", "두 방법 모두 1등 16/17, 3등 안 17/17이에요")
t = Term(96, 200, 1728, [("cmd", "uv run src/eval_search.py")] + out_rows(O("151-01")), fs=28, lh=1.65, title="터미널", sid="search_run")
o.append(t.html())
for k in range(2):
    i = t.find("1등이 정답", k)
    o.append(t.mark(1, i, "16/17", SC))
    o.append(t.mark(1, i, "17/17", SC))
i1, i2 = t.find("1등이 아님", 0), t.find("1등이 아님", 1)
o.append(t.rows_band(2, i1, i1, SRC, 0.22))
o.append(t.rows_band(3, i2, i2, SC, 0.22))
o.append(caption(200 + t.h + 40, "숫자는 같은데 틀린 질문은 달라요. 다음 장에서 둘을 나란히 봐요.", 3))
d.save("search_run", o, "eval_search.py를 돌렸어요. 질문마다 임베딩 한 번과 SQL만 쓰니 몇 초면 끝나요. 뜻으로 찾기와 섞어 찾기 모두 1등이 정답인 질문이 17개 중 16개, 3등 안에 정답이 든 질문은 17개 모두예요. 숫자만 보면 두 방법이 똑같아요. 그런데 아래 1등이 아님 줄을 보면 뜻으로 찾기는 도장 질문, 섞어 찾기는 생일 혜택 질문을 놓쳤어요." + RUNE)

o = d.page("search_diff", "3. 찾기 재기", "섞어 찾기는 도장을 고쳤지만 생일 혜택을 놓쳤어요")
items = [flow_card("뜻으로 찾기가 놓친 질문 · 도장 몇 개 모으면 공짜예요?", "1등 points.md#2: " + MAN["points.md#2"], SRC, 1),
         flow_card("섞어 찾기가 놓친 질문 · 생일 혜택 있어요?", "1등 refund.md#3: " + MAN["refund.md#3"], SC, 2, word="있어요", word_order=3, word_color=ERR),
         para("글자로 찾기가 질문의 \"있어요\"를 환불 조각의 \"있어요\"와 맞췄어요. 숫자 하나로는 이 차이가 안 보여요.", 3)]
o.append(stack(96, 210, 1728, items, 44))
d.save("search_diff", o, "두 방법이 놓친 질문을 1등 조각과 함께 놓았어요. 뜻으로 찾기는 도장 몇 개 모으면 공짜예요에 도장 유효기간 조각을 1등으로 줬어요. 섞어 찾기는 글자로 찾기 덕분에 도장 질문을 고쳤어요. 대신 생일 혜택 있어요에서 글자로 찾기가 있어요라는 글자를 환불 조각에서 찾아 끌어올렸어요. 그래서 1등 숫자는 16으로 같아요. 숫자만 보고 섞어 찾기가 소용없다고 하면 안 돼요. 틀린 질문을 열어 봐야 어떤 질문에 어떤 방법이 맞는지 보여요." + RUNE)

o = d.page("recall3", "3. 찾기 재기", "1등을 놓쳐도 3등 안에 들면 모델은 정답을 받아요")
miss = O("151-01").split("\n")[2]
found = miss.split("찾은 것 ")[1].split(", ")
o.append(p(f"position:absolute;left:96px;top:206px;font-size:38px;font-weight:700;color:{Q}", "도장 몇 개 모으면 공짜예요?"))
for k, nm in enumerate(found):
    col = SRC if nm == "points.md#1" else GRAY
    o.append(chip((96, 787, 1478)[k], 310, f"{k + 1}  {nm}", col, rise(1) + DELAY(k * 90), fs=38))
o.append(arrow(960, 398, 960, 490, A, 2, 5, 16))
o.append(p(f"position:absolute;left:96px;top:506px;width:1728px;box-sizing:border-box;padding:32px 36px;border-radius:14px;background:#FFFFFF;border:3px solid {A};font-size:36px;line-height:1.5;color:{INK}",
           e("answer(): " + [r for r in R2 if r[0].startswith("도장")][0][1] + "  ·  " + [r for r in R2 if r[0].startswith("도장")][0][2]), rise(2)))
o.append(caption(700, "answer()는 조각 3개를 모두 넘겨서, 2등에 있던 정답으로 맞게 답했어요. 그래서 3등 안 숫자가 더 중요해요.", 3))
d.save("recall3", o, "뜻으로 찾기가 1등을 놓친 도장 질문을 따라가 봐요. 정답 points.md#1은 2등이었어요. 5강의 answer()는 조각 3개를 모두 프롬프트에 넣으니, 정답 조각도 모델에게 넘어가요. 실제로 답하기 평가에서 이 질문은 도장 10개를 모으면 형광펜 한 개를 무료로 드린다고 맞게 답하고 출처도 맞았어요. 그래서 RAG의 찾기에서는 1등보다 넘겨주는 개수 안에 드는지가 더 중요해요. 이 숫자를 recall@3이라고도 불러요. recall은 정답 조각들 가운데 찾은 비율이에요. 여기서는 정답 조각이 하나라 들었나와 같고, 정답이 둘인 질문에서 하나만 찾으면 0.5예요." + RUNN)

# =====================================================================================================================
# part 4: 답하기 재기
# =====================================================================================================================
LOOP = src_lines("eval_answer.py", "    for question, gold in EVAL_SET:", "        print(f\"{question}")
o = d.page("ans_code", "4. 답하기 재기", "질문마다 출처, 없음, 근거를 따로 표시해요")
c = Code(96, 190, 1728, LOOP, title="eval_answer.py", fs=19, lh=1.36, sid="ans_code")
o.append(c.html())
o.append(c.band(1, c.find("if gold:"), c.find('marks.append(f"출처 X'), SRC, 0.22))
o.append(c.tag(1, c.find("if gold in result.sources"), "정답 조각을 출처로 달았나", SRC))
o.append(c.band(2, c.find("else:", 1), c.find('marks.append("없음 X")'), A, 0.22))
o.append(c.tag(2, c.find("if result.answer == NOT_FOUND"), "없는 질문에 없음이라 했나", A))
o.append(c.band(3, c.find("if result.answer != NOT_FOUND"), c.find('marks.append(f"근거'), SC, 0.22))
o.append(c.tag(3, c.find("verdict = judge("), "모델 심판에게 물어요", SC))
d.save("ans_code", o, "답하기 평가의 반복문이에요. 질문마다 5강의 answer()로 답을 받고 세 가지를 따로 표시해요. 정답 조각이 있는 질문은 그 이름이 result.sources에 있는지 봐요. 없는 질문은 답이 NOT_FOUND와 글자 하나까지 같은지 봐요. 5강에서 문장을 정해 둔 덕분에 == 한 번으로 셀 수 있어요. 답이 없음이 아니면 judge()에 찾은 조각과 답을 넘겨 근거를 판정받아요. 질문 하나에 모델을 두 번 불러서 20개에 몇 분 걸려요.", part=("p4", "답하기 재기"))

JUDGE = src_lines("eval_answer.py", "class Grounded", "    return Grounded")
JUDGE = "\n".join(l for l in JUDGE.split("\n") if '"""답의 내용이' not in l)
o = d.page("judge_code", "4. 답하기 재기", "근거 판정은 모델에게 맡겨요. 이게 LLM 심판이에요")
c = Code(96, 190, 1728, JUDGE, title="eval_answer.py", fs=19, lh=1.4, sid="judge_code")
o.append(c.html())
o.append(c.mark(1, 1, 'Literal["예", "아니요"]', SC))
o.append(c.tag(1, 2, "왜 그렇게 봤는지도 받아요", SC))
o.append(c.mark(2, c.find("아래 [답]의 내용이"), "자료에 없는 내용이 하나라도 있으면 아니요", ERR))
o.append(c.mark(3, c.find("말투나 표현이"), "말투나 표현이 달라도 뜻이 같으면", A))
o.append(c.tag(3, c.find("말투나 표현이"), "너무 엄격하지 않게", A))
o.append(why("답 20개를 사람이 매뉴얼과 하나하나 맞춰 보기 어려워서 판정을 모델에게 맡겨요", 4))
d.save("judge_code", o, "근거 판정은 답의 뜻이 자료에 있는지 봐야 해서 check() 같은 규칙으로 적기 어려워요. 그래서 모델에게 맡겨요. 이걸 LLM 심판이라고 해요. judge()는 찾은 조각 3개를 자료로, 모델의 답을 답 칸에 넣고, 자료에 없는 내용이 하나라도 있으면 아니요로 판정하라고 해요. 둘째 줄은 말투만 다른 답까지 틀렸다고 하지 않게 넣었어요. judge()는 질문을 받지 않아요. 그래서 자료에 적힌 말인지만 보고, 질문에 맞는 답인지는 몰라요. 판정은 Literal로 예와 아니요 둘만 받고, reason 칸에 이유를 받아요. num_predict 500은 5강처럼 끝나지 않는 글을 막는 줄이에요. 판정이 중간에 잘리면 아니요로 남겨서 사람이 보게 해요. 답할 때와 같은 4B 모델을 심판으로 써요.")

o = d.page("judge_reason", "4. 답하기 재기", "이유를 읽어 보면 심판도 판정과 이유가 엇갈려요")
t = Term(96, 196, 1728, out_rows(O("151-05")), fs=26, lh=1.6, title="출력 · 아니요를 받은 두 답을 judge()에 다시 넘김", sid="judge_reason")
o.append(t.html())
i = t.find("판정:", 0)
o.append(t.mark(1, i, t.rows[i][1].split(": ")[1], ERR))
o.append(t.tag(1, i, "첫 번째 평가에서는 아니요였어요", ERR))
o.append(t.mark(2, t.find("의미가 같아"), "의미가 같아", ERR))
i = t.find("판정:", 1)
o.append(t.mark(3, i, t.rows[i][1].split(": ")[1], SC))
o.append(t.box(4, t.find("'예'이어야"), "'예'이어야", ERR, pad=5, width=4))
o.append(caption(196 + t.h + 40, "판정만 세면 이런 일이 안 보여요. 심판 숫자는 한 번 돌린 값으로 믿지 말고, 이유를 몇 개 읽어요.", 5))
d.save("judge_reason", o, "첫 번째 평가에서 아니요를 받은 두 답을 같은 judge()에 다시 넘기고 이유 칸까지 찍었어요. 첫째는 아침 10시에 연다는 답이에요. 평일은 8시라 틀린 답인데, 이번에는 예를 받았어요. 이유를 보면 자료의 주말 시간 10시와 의미가 같다고 해요. judge()는 질문을 받지 않으니 평일 시간을 물었다는 것을 몰라요. 자료에 적힌 말인지만 보면 예라고 할 수 있어요. 그래서 질문의 정답인지는 다음 파트에서 따로 세요. 둘째 답은 판정은 아니요인데, 이유의 끝에서는 정확한 판단은 예여야 한다고 스스로 말해요. 같은 설정으로 돌렸는데도 판정이 바뀌고, 판정과 이유가 엇갈렸어요. 4B 모델 심판이 이 정도로 흔들린다는 걸 알고 숫자를 봐야 해요." + RUNN)

o = d.page("ans_grid", "4. 답하기 재기", "20개 답을 한 판에 놓으면 실수가 어디 몰렸는지 보여요")
for k, r in enumerate(R2):
    x, y = 96 + (k % 4) * 436, 196 + (k // 4) * 152
    marks_ = r[2].split(" · ")
    bad = any(("X" in m) or ("아니요" in m) or ("확인 필요" in m) for m in marks_)
    border = ERR if bad else LINE
    chips_ = "".join(f'<span style="display:inline-block;margin:12px 7px 0 0;padding:3px 9px;border-radius:8px;background:{"rgba(163,49,49,0.12)" if (("X" in m) or ("아니요" in m) or ("확인" in m)) else "rgba(15,124,134,0.12)"};'
                     f'font-size:22px;font-weight:700;color:{ERR if (("X" in m) or ("아니요" in m) or ("확인" in m)) else A};white-space:nowrap">{e(m.split("(")[0])}</span>' for m in marks_)
    o.append(f'<div{fade(1)}{DELAY(k * 30)} style="position:absolute;left:{x}px;top:{y}px;width:412px;height:136px;box-sizing:border-box;padding:0 14px;display:flex;flex-direction:column;justify-content:center;border-radius:12px;background:#FFFFFF;border:{3 if bad else 2}px solid {border}">'
             + p(f"font-size:23px;font-weight:700;line-height:1.35;color:{INK};white-space:nowrap;overflow:hidden;text-overflow:ellipsis", e(r[0])) + f'<div>{chips_}</div></div>')
d.save("ans_grid", o, "첫 번째 평가의 20개 결과를 질문 순서대로 한 칸씩 놓았어요. 빨간 테두리는 하나라도 문제가 있는 답이에요. 출처 X 둘은 노트북과 예약금 질문이에요. 근거 아니요 넷은 운영 시간, 첫 월요일, 아몬드, 강아지 질문이에요. 확인 필요 다섯은 모두 답 글자에 sources가 섞인 답이에요. 매뉴얼에 없는 마지막 세 질문은 모두 통과했어요. 다음 파트에서 빨간 칸을 사람이 하나씩 다시 읽어요." + RUNN)

# =====================================================================================================================
# part 5: 심판 다시 보기
# =====================================================================================================================
o = d.page("judge_four", "5. 심판 다시 보기", "심판의 '아니요' 넷 중 진짜 틀린 답은 하나예요")
rows_ = [["아침 몇 시에 열어요?", "아침 10시에 열어요", "틀린 답이에요. 평일은 8시, 10시는 주말이에요"],
         ["아몬드 들어간 상품 있어요?", "엽서에는 아몬드가 들어 있어요", "심판이 엄격했어요. 매뉴얼은 \"송진\""],
         ["강아지 데려가도 돼요?", "네, 강아지 데려가도 돼요. 1층 테라스에서만…", "맞는 답이에요. \"네\"만 들으면 오해할 수 있어요"],
         ["이번 달 첫 월요일에 가도 돼요?", "아니요, 정기 휴무예요", "심판이 틀렸어요. 답 끝에 sources:가 섞였을 뿐"]]
o.append(table(96, 200, 1728, [("질문", 480), ("답 (줄임)", 600), ("사람이 본 판정", 648)], rows_, fs=26, rowh=118,
               colors={(0, 2): ERR, (1, 2): SC, (2, 2): SC, (3, 2): A}, attrs=STAGGER(1, 100)))
o.append(caption(200 + table_h(rows_, 118) + 40, "'아니요'는 모두 읽고, '예'를 받은 답도 몇 개 섞어 읽어요. 심판이 놓친 틀린 답은 '예' 쪽에 숨어 있어요.", 2))
d.save("judge_four", o, "심판이 근거 아니요라고 한 넷을 사람이 다시 읽었어요. 운영 시간 답은 정말 틀렸어요. 모델이 주말 시간 10시를 평일처럼 말했어요. 아몬드 답은 매뉴얼이 송진이라고 쓴 걸 아몬드라고 바꿔 말했을 뿐이라 틀린 말은 아니에요. 강아지 답은 맞지만 네로 시작해서 2층도 되는 줄 알 수 있어요. 첫 월요일 답은 내용이 맞는데 sources 글자가 섞여서 심판이 틀리게 본 것 같아요. 넷 중 진짜 틀린 답은 하나예요. 아니요만 읽으면 심판이 예라고 잘못 본 답은 아무도 못 보니, 예를 받은 답도 몇 개는 섞어 읽어요. 표의 판정은 사람이 첫 번째 평가 결과를 읽고 쓴 거예요.", part=("p5", "심판 다시 보기"))

o = d.page("right", "5. 심판 다시 보기", "자료에 적힌 말이어도 질문의 정답이 아닐 수 있어요")
ANS = [l for l in src_lines("eval_set.py", "ANSWERS = {", "}").split("\n")[1:4]]
c = Code(96, 196, 1728, "ANSWERS = {   # 사람이 적은 짧은 정답\n" + "\n".join(ANS) + "\n    ...", title="eval_set.py", fs=26, lh=1.6, sid="right")
o.append(c.html())
o.append(c.mark(1, 2, '"오전 8시", "아침 8시"', A))
o.append(c.tag(1, 2, "\"8시\"만 적으면 \"오후 8시\"도 걸려요", ERR))
R6 = O("151-06").split("\n")
cell = lambda label, kind: next(l for l in R6 if l.startswith(f"근거 {label}")).split(f"정답 {kind} ")[1].split(",")[0]  # noqa: E731
top = 196 + c.h + 56
for k, (lab, col) in enumerate((("정답 O", A), ("정답 X", ERR))):
    o.append(p(f"position:absolute;left:{560 + k * 420}px;top:{top}px;width:380px;text-align:center;font-size:32px;font-weight:700;color:{col}", e(lab)))
for j, label in enumerate(("예", "아니요")):
    y = top + 60 + j * 150
    o.append(p(f"position:absolute;left:96px;top:{y + 42}px;width:430px;font-size:32px;font-weight:700;color:{INK}", e(f"심판이 근거 {label}")))
    for k, kind in enumerate(("O", "X")):
        danger = label == "예" and kind == "X"
        o.append(f'<div{rise(2 if not danger else 3)} style="position:absolute;left:{560 + k * 420}px;top:{y}px;width:380px;height:130px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:{4 if danger else 2}px solid {ERR if danger else LINE};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:56px;font-weight:700;color:{ERR if kind == "X" else A}">{e(cell(label, kind))}</div>')
o.append(p(f"position:absolute;left:1400px;top:{top + 70}px;width:424px;font-size:28px;line-height:1.5;font-weight:700;color:{ERR};word-break:keep-all", "심판이 통과시킨 틀린 답이 들어갈 칸이에요. '예'도 섞어 읽어야 보여요.", rise(3)))
d.save("right", o, "근거와 정답은 다른 숫자예요. 근거는 자료에 적힌 말인지, 정답은 질문에 맞는 답인지예요. 아침 10시는 주말 시간으로 자료에 적혀 있지만, 평일 시간을 물은 질문에는 틀린 답이에요. 그래서 질문마다 사람이 짧은 정답을 적어 두고, 답에 그 말이 들었는지 세요. runs.py가 이 일을 해요. 8시만 적으면 오후 8시에도 걸리니 오전 8시처럼 길게 적어요. 아래 표는 심판과 짧은 정답을 맞춰 본 거예요. 없음이 아닌 답 15개 중 12개에서 둘이 같은 쪽을 가리켰어요. 근거 예, 정답 X 칸은 이번에 0개지만, 앞에서 본 것처럼 아침 10시가 예를 받으면 1개가 돼요. 심판이 통과시킨 틀린 답이라 가장 위험한 칸이에요." + RUNN)

o = d.page("found_none", "5. 심판 다시 보기", "정답 조각을 찾았는데도 '없음'으로 답한 질문이 둘이에요")
items = []
for q_, gold in (("노트북 오래 써도 돼요?", "shipping.md#2"), ("예약금 얼마예요?", "groups.md#3")):
    items.append(flow_card(f"{q_}  →  {NF}", f"{gold}: " + MAN[gold], SRC, 1 if gold == "shipping.md#2" else 2,
                           word="2시간까지만" if gold == "shipping.md#2" else "예약금 2만 원", word_order=1 if gold == "shipping.md#2" else 2))
items.append(para("찾기 평가에서 두 질문 모두 정답 조각이 3등 안에 있었어요. 찾기가 아니라 답하기 문제예요.", 3))
o.append(stack(96, 210, 1728, items, 44))
d.save("found_none", o, "출처 X를 받은 두 질문이에요. 찾기 평가에서는 17개 모두 3등 안에 정답이 들었으니, 이 두 질문도 정답 조각이 모델에게 넘어갔어요. 그런데 모델은 없음이라고 답했어요. 찾기가 아니라 답하기 문제예요. 노트북 질문은 평일 오후 자유, 주말 낮 2시간까지라는 조건이 있어서 오래 써도 되냐에 딱 맞는 말이 없다고 본 것 같아요. 예약금 질문은 2파트에서 본 것처럼 매뉴얼이 금액을 딱 잘라 말하지 않아요. 이건 모델보다 평가셋의 정답부터 다시 볼 만해요." + RUNN)

o = d.page("mixed", "5. 심판 다시 보기", "가장 많은 실수는 답 글자에 섞인 sources: 다섯 개예요")
mix = [f"{r[0]} | {r[1]}" for r in R2 if "확인 필요" in r[2]]
t = Term(96, 196, 1728, out_rows("\n".join(mix)), fs=25, lh=2.2, title="첫 번째 평가에서 확인 필요가 붙은 줄", sid="mixed")
o.append(t.html())
for i in range(len(t.rows)):
    if "sources:" in t.rows[i][1]:
        o.append(t.mark(1, i, t.rows[i][1][t.rows[i][1].index("sources:"):], ERR))
        if "]" not in t.rows[i][1]:  # the source name wrapped to the next row
            o.append(t.mark(1, i + 1, t.rows[i + 1][1], ERR))
o.append(caption(196 + t.h + 40, "다섯 모두 5강의 귀리 니켈 답과 같은 실수예요. 가장 많이 나온 실수부터 고쳐요.", 2))
d.save("mixed", o, "check()가 확인 필요를 붙인 다섯 답을 모았어요. 다섯 모두 답 글자 끝에 sources와 출처가 한 번 더 들어갔어요. 5강에서 귀리 니켈 질문 하나로 봤던 실수가 질문 20개 중 5번 나온 거예요. 니켈 질문 줄은 길어서 화면에서 접혔어요. 숫자로 세니 가장 많은 실수가 무엇인지 보여요. 고칠 것이 여럿일 때는 가장 많이 나온 것부터 고쳐요. 다음 파트에서 지시 한 줄로 고쳐 봐요." + RUNN)

# =====================================================================================================================
# part 6: 고치고 다시 재기
# =====================================================================================================================
FIX = "- 답에 쓴 자료의 id를 sources에 모두 적어요.\n- 답에 쓴 자료의 id를 sources에 모두 적어요. answer에는 고객에게 할 말만 쓰고 id는 적지 않아요."
o = d.page("fix", "6. 고치고 다시 재기", "흔들리는 폭을 먼저 재고, 지시 칸의 한 줄만 바꿔요")
c = Code(96, 230, 1728, FIX, title="rag.py [지시] · 바꾸기 전과 뒤", lang="txt", fs=32, lh=2.3, sid="fix", hl={0: ERR, 1: GR})
o.append(c.html())
o.append(c.mark(1, 1, "answer에는 고객에게 할 말만 쓰고 id는 적지 않아요.", SET))
o.append(c.tag(1, 0, "전", ERR, size=30))
o.append(c.tag(1, 1, "뒤", GR, size=30, gap=24))
o.append(caption(230 + c.h + 60, "고치기 전 판을 두 번 돌려 숫자가 저절로 얼마나 바뀌는지 적어 둬요. 그보다 크게 바뀐 숫자만 이 줄 덕분이에요.", 2))
o.append(why("평가셋이 있으니 고친 뒤에 감으로 말하지 않고 같은 시험지로 다시 재요", 3))
d.save("fix", o, "고치기 전에 할 일이 하나 있어요. 아무것도 바꾸지 않고 한 번 더 돌려서 숫자가 저절로 얼마나 바뀌는지 적어 둬요. M1 Max에서는 두 번이 글자까지 같아서 폭이 0이었어요. 하지만 앞에서 본 아침 10시처럼 temperature 0과 같은 seed를 줘도 판정이 바뀔 때가 있어서 직접 재야 해요. 그다음 rag.py의 지시 칸에서 출처 줄 하나만 바꿨어요. 원래는 답에 쓴 자료의 id를 sources에 적으라고만 했어요. 여기에 answer에는 고객에게 할 말만 쓰고 id는 적지 말라는 문장을 붙였어요. 모델이 출처를 어디에 적을지 헷갈려서 두 칸 모두에 적은 것 같아서요. 다른 줄은 하나도 안 바꿨어요. 여러 줄을 한꺼번에 바꾸면 숫자가 좋아져도 어느 줄 덕분인지 몰라요.", part=("p6", "고치고 다시 재기"))

o = d.page("rerun", "6. 고치고 다시 재기", "확인 필요가 5개에서 0개가 됐어요")
LAB2 = [("정답 조각을 출처로 단 답", SRC), ("없는 질문에 '없음'", A), ("심판이 근거 있다고 본 답", A), ("check()가 잡은 답", ERR)]
for k, ((lab, col), b_, a_) in enumerate(zip(LAB2, nums(S2), nums(S3))):
    y = 220 + k * 150
    o.append(p(f"position:absolute;left:96px;top:{y + 20}px;width:560px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(lab)))
    o.append(p(f"position:absolute;left:700px;top:{y}px;width:260px;font-family:{MONO};font-size:60px;font-weight:700;color:{GRAY};white-space:nowrap", e(b_)))
    o.append(arrow(980, y + 42, 1080, y + 42, GRAY, 1, 4, 14))
    changed = b_ != a_
    o.append(p(f"position:absolute;left:1110px;top:{y}px;width:300px;font-family:{MONO};font-size:60px;font-weight:700;color:{col if changed else GRAY};white-space:nowrap", e(a_), (COUNT(1) if k == 3 else rise(1))))
    if changed:
        o.append(tag(1440, y + 42, "고친 줄 덕분" if k == 3 else "흔들리는 폭 안", col, 2))
d.save("rerun", o, "같은 평가셋으로 다시 쟀어요. 왼쪽 회색이 바꾸기 전, 오른쪽이 바꾼 뒤예요. check()에 걸린 답이 5개에서 0개가 됐어요. 답 글자에 sources가 더는 섞이지 않아요. 심판이 근거 있다고 본 답은 11개에서 12개가 됐는데, 하나는 저절로 바뀔 수 있는 폭이라 고친 덕분이라고 하지 않아요. 출처 15/17과 없음 3/3은 그대로예요. 이번에 고친 줄과 상관없는 숫자라서 그대로인 게 맞아요. 바뀌지 않아야 할 숫자가 그대로인지도 같이 봐요." + RUNN)

o = d.page("stayed", "6. 고치고 다시 재기", "고친 줄과 상관없는 실수는 그대로예요")
st = [f"{r[0]} | {r[1]} | {r[2]}" for r in R3 if r[0] in ("아침 몇 시에 열어요?", "노트북 오래 써도 돼요?", "예약금 얼마예요?")]
t = Term(96, 196, 1728, out_rows("\n".join(st)), fs=32, lh=2.4, title="고친 뒤 평가에서 고른 세 줄", sid="stayed")
o.append(t.html())
o.append(t.box(1, 0, "아침 10시에 열어요.", ERR, pad=7, width=4))
o.append(t.rows_band(2, 1, len(t.rows) - 1, SRC, 0.18))
o.append(caption(196 + t.h + 56, "다음에 고칠 곳이에요. 하나씩 고치고, 고칠 때마다 같은 평가셋으로 다시 재요.", 3))
d.save("stayed", o, "바꾼 뒤에도 그대로인 실수 셋이에요. 운영 시간 질문은 여전히 아침 10시라고 답했어요. 평일과 주말 시간이 한 문장에 같이 있어서 헷갈리는 것 같아요. 노트북과 예약금 질문도 여전히 없음이에요. 셋 다 오늘 고친 sources 줄과 상관없는 실수라서 그대로인 게 맞아요. 다음에는 운영 시간을 고칠지, 예약금 정답을 다시 정할지 골라서 한 가지만 바꾸고 다시 재요." + RUNN)

o = d.page("wobble", "6. 고치고 다시 재기", "심판 판정은 답이 조금만 바뀌어도 흔들려요")
alm2 = [r for r in R2 if r[0].startswith("아몬드")][0]
alm3 = [r for r in R3 if r[0].startswith("아몬드")][0]
grp2 = [r for r in R2 if r[0].startswith("커피 20개")][0]
grp3 = [r for r in R3 if r[0].startswith("커피 20개")][0]
rows_ = [["아몬드 · 전", alm2[1], alm2[2].split(" · ")[1]], ["아몬드 · 뒤", alm3[1], alm3[2].split(" · ")[1]],
         ["20개 · 전", grp2[1][:44] + "…", grp2[2].split(" · ")[1]], ["20개 · 뒤", grp3[1], grp3[2].split(" · ")[1]]]
cols = {(i, 2): (A if "예" in r[2] else ERR) for i, r in enumerate(rows_)}
o.append(table(96, 200, 1728, [("질문", 260), ("답", 1140), ("심판", 328)], rows_, fs=26, rowh=104, colors=cols, attrs=STAGGER(1, 100)))
o.append(caption(200 + table_h(rows_, 104) + 50, "숫자는 11에서 12로 하나 늘었는데 판정은 세 질문에서 바뀌었어요. 큰 변화만 믿고, 작은 변화는 줄을 열어 봐요.", 2))
d.save("wobble", o, "판정이 바뀐 두 질문을 전과 뒤로 놓았어요. 아몬드 답은 들어 있어요가 들어가 있어요로 바뀐 것뿐인데, 전에는 아니요, 이번엔 예를 받았어요. 커피 20개 답은 20개는 이 조건에 맞아요라는 한 문장을 덧붙였더니 아니요를 받았어요. 앞 답은 줄여서 보여 줬어요. 같은 4B 모델이 심판이라 답이 조금 달라도 판정이 흔들려요. 첫 월요일 질문까지 세 곳의 판정이 바뀌었는데 숫자는 하나만 늘었어요. 그래서 11에서 12는 고친 줄 덕분이라고 말할 수 없어요. 확인 필요 5에서 0처럼 크게 바뀐 숫자를 믿어요." + RUNN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("x_grow", "7. 실제 상황", "틀린 고객 질문은 평가셋에 더해 시험지를 키워요")
steps = [("고객 질문에 틀린 답", Q), ("직원이 정답 조각을 정해요", SRC), ("EVAL_SET에 한 줄 더하기", SET), ("고치고 다시 재기", A)]
cx, cy, rr = 960, 560, 270
pos = [(cx, cy - rr), (cx + rr * 1.6, cy), (cx, cy + rr), (cx - rr * 1.6, cy)]
for k, ((txt, col), (x, y)) in enumerate(zip(steps, pos)):
    o.append(nbox(x - 230, y - 65, 460, 130, txt, col, None, order=1 + k, fs=30, mono=False))
(tx, ty_), (rx, ry), (bx, by_), (lx, ly) = pos
for k, (x1, y1, x2, y2) in enumerate(((tx + 236, ty_, rx, ry - 72), (rx, ry + 72, bx + 236, by_), (bx - 236, by_, lx, ly + 72), (lx, ly - 72, tx - 236, ty_))):
    o.append(arrow(x1, y1, x2, y2, GRAY, 2 + k if k < 3 else 4, 4, 14))
d.save("x_grow", o, "평가셋은 한 번 만들고 끝나지 않아요. 서비스를 열면 고객이 우리가 생각 못 한 말로 물어요. 틀린 답이 나오면 직원이 그 질문의 정답 조각을 정해서 EVAL_SET에 한 줄 더해요. 그다음 고치고, 같은 시험지로 다시 재요. 이렇게 돌면 평가셋이 점점 실제 고객 질문을 닮아 가요. 5강에서 확인 필요가 뜬 답을 직원에게 넘겼다면, 그 질문들이 평가셋에 넣을 첫 후보예요.", part=("p7", "실제 상황"))

o = d.page("x_deploy", "7. 실제 상황", "프롬프트나 검색을 바꾸면 내보내기 전에 다시 재요")
rows_ = [["1", "찾기 평가", "eval_search.py", "몇 초, 임베딩과 SQL만"],
         ["2", "답하기 평가", "eval_answer.py", "몇 분, 질문마다 모델 두 번"],
         ["3", "틀린 줄 읽기", "runs.py와 사람", "아니요는 모두, 예는 몇 개"],
         ["4", "숫자를 남겨 두기", "날짜, 바꾼 줄, 네 숫자", "다음 번과 비교"]]
o.append(table(96, 210, 1728, [("", 80), ("할 일", 520), ("무엇으로", 520), ("얼마나", 608)], rows_, fs=28, rowh=110,
               colors={(0, 1): SC, (1, 1): SC, (2, 1): A, (3, 1): SET}, mono_cols=(2,), attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "이 일을 자동으로 돌리고 기록하는 도구는 LangChain과 LangGraph 과목의 LangSmith, LLM 운영 과목에서 다뤄요.", 2))
d.save("x_deploy", o, "회사에서는 프롬프트 한 줄이나 검색 방법을 바꾸면 고객에게 내보내기 전에 평가셋을 다시 돌려요. 먼저 몇 초면 끝나는 찾기 평가로 검색이 망가지지 않았는지 봐요. 그다음 몇 분 걸리는 답하기 평가를 돌려요. 이 컴퓨터에서는 20개에 6분쯤 걸렸어요. 심판이 아니요라고 한 줄은 모두, 예라고 한 줄은 몇 개만 사람이 읽고, 날짜와 바꾼 줄과 네 숫자를 적어 둬요. 다음에 숫자가 떨어지면 언제 무엇을 바꿨을 때인지 찾을 수 있어요. 자동으로 돌리고 기록하는 도구는 뒤 과목에서 배워요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["찾기 숫자가 처음부터 거의 만점", "질문을 매뉴얼 문장처럼 썼어요", "고객 말투와 줄임말로 바꾸기"],
           ["숫자가 돌릴 때마다 조금씩 달라요", "temperature 0, 같은 seed여도 조금은 흔들려요", "고치기 전 판을 두 번 돌려 폭 재기, 큰 변화만 믿기"],
           ["심판이 거의 다 아니요예요", "지시가 너무 엄격해요", "\"표현이 달라도 뜻이 같으면 있는 것\" 넣기, 판정 몇 개 사람이 확인"],
           ["찾았는데 없음이라고 해요", "답하기 문제예요 (또는 정답이 애매해요)", "프롬프트를 고치거나 평가셋의 정답을 다시 보기"],
           ["평가가 너무 오래 걸려요", "질문마다 모델을 두 번 불러요", "찾기 평가로 먼저 거르고, 답 평가는 바꾼 뒤에만"]],
          "오늘 만난 증상을 모았어요. 평가는 오류 메시지보다 이상한 숫자로 문제가 드러나요. 숫자가 이상하면 먼저 틀린 줄을 열어 보고, 찾기 문제인지 답하기 문제인지, 아니면 평가셋이나 심판 문제인지 나눠요.", fs=26, rowh=112)
d.recap([("정답을 붙인 질문 모음", "EVAL_SET", "[(\"와이파이 비번 어디 있어요?\", \"shipping.md#1\"), …]", SC),
         ("찾기가 괜찮은지", "3등 안", "gold in found[:3]", SRC),
         ("출처가 맞는지", "출처", "gold in result.sources", SRC),
         ("없는 질문에 없음인지", "없음", "result.answer == NOT_FOUND", A),
         ("내용이 자료에 있는지", "judge()", "judge(rows, reply).label", SC),
         ("질문의 정답인지", "runs.py", "ANSWERS의 짧은 정답이 답에 있나", A),
         ("고친 뒤", "다시 재기", "uv run src/eval_search.py; uv run src/eval_answer.py", SET)],
        "8강에서는 \"모두 알려 주세요\" 같은 질문을 위해 사실을 그래프로 저장하는 그래프 RAG를 만들어요.",
        "오늘 쓴 것을 언제 쓰는지로 모았어요. 평가셋은 고객 말투의 질문과 사람이 정한 정답 조각 묶음이에요. 찾기는 3등 안에 정답이 들었는지, 답하기는 출처와 없음과 근거와 정답을 따로 세요. 근거는 모델 심판에게 맡기되, 아니요를 받은 줄은 모두 읽고 예를 받은 줄도 몇 개 섞어 읽어요. 한 줄 고칠 때마다 같은 평가셋으로 다시 재요. 다음 강의에서는 벡터 검색이 약한 모두 알려 주세요 질문을 그래프로 풀어요.")
d.cheatsheet("RAG 평가하기 한 장 요약",
             ("재는 것", SC, [("1등이 정답", "found[0] == gold"), ("3등 안에 정답", "gold in found"), ("출처", "gold in result.sources"),
                            ("없음", "answer == NOT_FOUND"), ("근거", "LLM 심판 judge()"), ("정답", "짧은 정답이 답에 있나"), ("확인 필요", "check()의 문제 수")]),
             ("지킬 것", A, [("고객 말투", "매뉴얼 문장을 베끼지 않기"), ("없는 질문 섞기", "정답 \"\""), ("찾기와 답하기 따로", "고칠 곳이 갈려요"),
                           ("틀린 줄 열기", "숫자만 보지 않기"), ("심판도 틀려요", "예도 몇 개 읽기"), ("흔들리는 폭 먼저", "고치기 전 두 번"), ("한 번에 한 줄", "고치고 같은 시험지로")]),
             "왼쪽은 오늘 센 일곱 가지, 오른쪽은 평가할 때 지킬 일곱 가지예요. 3등 안에 정답은 정답 조각이 하나일 때 recall@3과 같아요. 숫자가 바뀌면 오른쪽 목록부터 다시 봐요.", kw=(320, 300))

PARTS = [("Lightbulb", Q, "들어가기", "few", "split"), ("Book", SC, "평가셋 만들기", "set_code", "gold"), ("Search", SRC, "찾기 재기", "search_code", "recall3"),
         ("Chat", A, "답하기 재기", "ans_code", "ans_grid"), ("Activity", SC, "심판 다시 보기", "judge_four", "mixed"), ("Tool", SET, "고치고 다시 재기", "fix", "wobble"),
         ("Star", A, "실제 상황", "x_grow", "x_deploy")]
WANT = ["cover", "toc", "few", "split", "set_code", "phrasing", "gold", "search_code", "search_run", "search_diff", "recall3",
        "ans_code", "judge_code", "judge_reason", "ans_grid", "judge_four", "right", "found_none", "mixed", "fix", "rerun", "stayed", "wobble",
        "x_grow", "x_deploy", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 질문 20개로 잰 네 숫자와 찾기, 답하기를 나눠 재는 까닭이에요. 2파트는 평가셋 만들기, 3파트는 찾기 재기예요. 4파트는 답하기를 재고 모델 심판을 써요. 5파트는 심판의 판정을 사람이 다시 읽고 정답을 따로 세요. 6파트는 한 줄 고쳐 다시 재요. 7파트는 평가셋을 키우고 내보내기 전에 다시 재는 법이에요.")
