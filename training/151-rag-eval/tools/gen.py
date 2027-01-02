"""Generates every slide of "RAG 평가하기" (RAG 7강) and slides/deck.json.

Story: 5강과 6강은 질문 몇 개를 넣어 보고 눈으로 확인했어요. Part 1 shows the four numbers of a 20-question run and splits
the score in two (검색, 답). Part 2 builds the eval set: customer wording, the distance to the gold chunk in customer and manual
wording, and gold chunks a person picks. Part 3 counts 1등 and 3등 안 for the vector and the mixed search (14/17 and 13/17) and
opens the questions only one of them missed. Part 4 counts sources, "없음" and grounding with an LLM judge, reads the judge's
reasons for two hand-written answers and lays the 20 results out as tiles. Part 5 re-reads the judge's four "아니요", counts
correctness apart from grounding (src/runs.py), then two questions that got the right chunk and still went wrong, and the two
answers with "sources" inside. Part 6 changes one line of the prompt and measures again: the mixed-in text is gone, one right answer
is lost, one verdict flips. Part 7 grows the eval set from real misses and runs it before every release.

Every terminal line is real: tools/gen_responses.py (151-01..03), tools/gen_slides_extra.py (151-04: customer and manual wording
against the gold chunk, 151-05: the judge's reasons for two hand-written answers) and tools/gen_runs.py (151-06) ran Ollama 0.40.25
with qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b and pgvector on a 4-CPU Linux runner on 2027-01-02. The human verdicts on
the judge's four "아니요" are the README's table, written by a person after reading 151-02. The repeated runs quoted on slides 20 and 23
(same answers twice, 13/16 and 3/20) ran the unchanged code twice on another 4-CPU Linux runner on 2027-01-03 and are not in tools/out.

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
NF = "매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요."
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
for k, (lab, val, col) in enumerate((("3등 안에 정답", "17/17", "#8FB3FF"), ("출처", nums(S2)[0], "#8FB3FF"), ("근거", nums(S2)[2], "#5FD3D9"), ("확인 필요", nums(S2)[3], "#FF8A80"))):
    y = 230 + k * 120
    art.append(p(f"position:absolute;left:1120px;top:{y}px;width:300px;font-size:30px;font-weight:700;color:#BFC6D4;white-space:nowrap", e(lab), rise(1 + k // 2) + DELAY(k * 80)))
    art.append(p(f"position:absolute;left:1440px;top:{y - 10}px;font-family:{MONO};font-size:52px;font-weight:700;color:{col};white-space:nowrap", e(val), rise(1 + k // 2) + DELAY(k * 80)))
d.cover(["질문 20개로", "RAG 평가하기"], ["검색과 답을 따로 채점하고,", "한 줄 고친 뒤 다시 재요"], art,
        "5강과 6강에서는 질문 몇 개를 넣어 보고 봇이 잘 답하는지 눈으로 확인했어요. 오늘은 정답을 적어 둔 질문 20개로 채점해요. 오른쪽 숫자 네 개가 그 결과예요. 정답이 있는 질문 17개는 모두 맞는 조각이 3등 안에 들었고, 그중 16개는 정답 조각을 출처로 적었어요. 모델에게 채점을 맡겼더니 답 16개 중 12개에 근거가 있다고 했고, 20개 중 2개는 코드로 검사할 때 걸렸어요. 이 숫자를 직접 구해 보고, 프롬프트 한 줄을 고친 다음 다시 채점해요.")

# =====================================================================================================================
# part 1: 숫자로 보는 봇
# =====================================================================================================================
P1 = "1. 숫자로 보는 봇"
o = d.page("few", P1, "질문 20개를 채점한 네 숫자")
LAB = [("정답 조각을 출처로 적은 답", SRC), ("없는 질문에 '없음'", A), ("심판이 근거 있다고 본 답", A), ("check()에 걸린 답", ERR)]
for k, ((lab, col), line) in enumerate(zip(LAB, S2)):
    x = 96 + k * 440
    val = line.rsplit(": ", 1)[1]
    o.append(p(f"position:absolute;left:{x}px;top:300px;width:400px;font-family:{MONO};font-size:96px;font-weight:700;color:{col};white-space:nowrap", e(val), COUNT(1) if k == 0 else rise(1) + DELAY(k * 120)))
    o.append(p(f"position:absolute;left:{x}px;top:440px;width:400px;font-size:28px;font-weight:700;line-height:1.4;color:{INK};word-break:keep-all", e(lab), rise(1) + DELAY(k * 120 + 60)))
o.append(p(f"position:absolute;left:96px;top:620px;width:1728px;font-size:30px;line-height:1.5;color:{SUB};word-break:keep-all",
           "5강의 rag.py로 질문 20개에 답했어요. 매뉴얼에 있는데 없다고 한 답이 하나, sources라는 글자가 섞인 답이 두 개 나왔어요.", rise(2)))
d.save("few", o, "5강의 rag.py를 고치지 않고 질문만 20개로 늘려서 실행했어요. 정답 조각이 있는 17개 중 16개가 그 조각을 출처로 적었어요. 매뉴얼에 없는 질문 세 개에는 모두 없다고 답했어요. 세 번째 숫자는 모델에게 채점을 맡긴 결과예요. 없다고 한 답을 뺀 16개 중 12개가 자료에 근거했다고 나왔어요. 나머지 네 개가 모두 틀린 것은 아니라서 5파트에서 하나씩 읽어 볼게요. check()에 걸린 두 답에는 출처 이름이 글자로 섞여 있어요. 오늘 보는 출력은 CPU 4개인 리눅스 컴퓨터에서 실행한 결과예요. 여러분 컴퓨터에서는 답과 점수가 조금 다를 수 있어요.", part=("p1", "숫자로 보는 봇"))

o = d.page("split", P1, "검색과 답을 따로 재는 이유")
o.append(nbox(96, 330, 300, 150, "질문", Q, "평가셋 20개", order=1, fs=34, mono=False))
o.append(arrow(402, 405, 470, 405, Q, 1, 4, 14))
o.append(nbox(476, 330, 380, 150, "search()", SRC, "조각 3개", order=1, fs=32))
o.append(arrow(862, 405, 930, 405, SRC, 2, 4, 14))
o.append(nbox(936, 330, 380, 150, "answer()", A, "답과 출처", order=2, fs=32))
o.append(f'<div{rise(3)} style="position:absolute;left:476px;top:560px;width:380px;box-sizing:border-box;padding:20px 24px;border-radius:14px;border:3px dashed {SC}">'
         + p(f"font-size:28px;font-weight:700;color:{SC}", "검색 재기") + p(f"margin-top:6px;font-size:24px;line-height:1.45;color:{INK};word-break:keep-all", "정답 조각이 1등인지, 3등 안인지") + '</div>')
o.append(f'<div{rise(4)} style="position:absolute;left:936px;top:560px;width:888px;box-sizing:border-box;padding:20px 24px;border-radius:14px;border:3px dashed {SC}">'
         + p(f"font-size:28px;font-weight:700;color:{SC}", "답 재기") + p(f"margin-top:6px;font-size:24px;line-height:1.45;color:{INK};word-break:keep-all", "출처가 맞는지, 없는 질문에 없다고 했는지, 자료에 근거했는지, 질문의 정답인지") + '</div>')
o.append(arrow(666, 486, 666, 552, SC, 3, 4, 14, dash=True))
o.append(arrow(1126, 486, 1126, 552, SC, 4, 4, 14, dash=True))
o.append(caption(800, "맞는 조각을 못 찾았으면 검색을, 찾고도 틀리게 답했으면 프롬프트를 고쳐요.", 5))
d.save("split", o, "RAG는 조각을 찾고, 그 조각으로 답을 써요. 두 단계 가운데 어디서 틀렸는지 알아야 고칠 수 있어서 점수도 따로 매겨요. 검색을 잴 때는 search()로 찾은 조각 3개에 사람이 정한 정답 조각이 있는지 세요. 답을 잴 때는 네 가지를 확인해요. 정답 조각을 출처로 적었는지, 매뉴얼에 없는 질문에 없다고 했는지, 답의 내용이 자료에 있는지, 그리고 질문의 정답인지예요. 검색 점수가 낮으면 6강에서 배운 방법으로 검색을 고치고, 검색은 맞았는데 답이 틀렸으면 5강의 프롬프트를 고쳐요.")

# =====================================================================================================================
# part 2: 평가셋 만들기
# =====================================================================================================================
P2 = "2. 평가셋 만들기"
SET_CODE = src_lines("eval_set.py", "EVAL_SET = [", "]")
o = d.page("set_code", P2, "평가셋은 질문과 정답 조각을 묶은 리스트예요")
c = Code(96, 190, 1728, SET_CODE, title="eval_set.py", fs=20, sid="set_code")
o.append(c.html())
o.append(c.mark(1, c.find("택배 조회 번호"), "택배 조회 번호", Q))
o.append(c.mark(1, c.find("포인트"), "포인트", Q))
o.append(c.tag(1, c.find("택배 조회 번호"), "매뉴얼에는 \"송장 번호\"", Q))
o.append(c.tag(1, c.find("포인트"), "매뉴얼에는 \"적립금\"", Q))
o.append(c.band(2, c.find('"선물 포장도'), c.find('"만년필'), A, 0.22))
o.append(c.tag(2, c.find('"해외로도'), "매뉴얼에 없는 질문은 정답을 \"\"로", A))
o.append(c.mark(3, c.find('"제주도도'), '"shipping.md#3"', SRC))
o.append(c.mark(3, c.find('"편의점'), '"shipping.md#3"', SRC))
o.append(c.tag(3, c.find('"편의점'), "정답 조각이 같아도 돼요", SRC))
d.save("set_code", o, "평가셋은 파이썬 리스트 하나예요. 묶음마다 고객의 질문과, 그 답이 적힌 조각의 이름을 적었어요. 매뉴얼에는 송장 번호, 적립금이라고 적혀 있지만 질문은 택배 조회 번호, 포인트라고 썼어요. 고객이 실제로 쓸 만한 말로 물어야 점수를 믿을 수 있어요. 마지막 세 개는 매뉴얼에 답이 없는 질문이라 정답을 빈 글자로 뒀어요. 봇이 내용을 지어내지 않고 없다고 하는지 보려고 넣은 질문이에요. 제주도 질문과 편의점 택배 질문은 정답 조각이 같아요. 두 내용이 한 문단에 적혀 있으니 정답이 겹쳐도 괜찮아요.", part=("p2", "평가셋 만들기"))

o = d.page("phrasing", P2, "매뉴얼의 말로 물으면 더 쉬운 문제가 돼요")
r4 = O("151-04").split("\n")
rows_ = [[l.split(" | ")[0].replace("고객 말투", "고객의 말").replace("매뉴얼 말투", "매뉴얼의 말"), l.split(" | ")[1], l.split(" | ")[2].replace("정답까지 ", ""), l.split(" | ")[3].replace("1등 ", "")] for l in r4]
assert [r[2] for r in rows_] == ["0.640", "0.654", "0.583", "0.354", "0.422", "0.285"]
assert all(rows_[i][3] == g for i, g in enumerate(["shipping.md#1"] * 2 + ["points.md#1"] * 2 + ["points.md#3"] * 2))
cols = {}
for i, r in enumerate(rows_):
    cols[(i, 0)] = Q if r[0].startswith("고객") else GRAY
    cols[(i, 2)] = SC
    cols[(i, 3)] = SRC
o.append(table(96, 200, 1728, [("질문에 쓴 말", 220), ("질문", 820), ("정답까지 거리", 340), ("1등", 348)], rows_, fs=26, rowh=86, colors=cols, mono_cols=(2, 3), attrs=STAGGER(1, 80)))
ty = 200 + table_h(rows_, 86)
o.append(f'<div{fade(2)} style="position:absolute;left:78px;top:{200 + 74 + 2 * 86}px;width:1764px;height:{2 * 86}px;box-sizing:border-box;border:4px solid {Q};border-radius:10px"></div>')
o.append(caption(ty + 40, "\"포인트\"를 \"적립금\"으로 바꾸자 거리가 0.583에서 0.354로 줄었어요. 고객은 매뉴얼의 말을 모르고 물어요.", 3))
d.save("phrasing", o, "같은 뜻을 고객이 쓸 만한 말과 매뉴얼의 말로 물어서, 정답 조각까지의 거리를 비교했어요. 거리는 작을수록 가까워요. 적립금 질문은 0.583에서 0.354로, 생일 질문은 0.422에서 0.285로 가까워졌어요. 송장 번호 질문은 두 거리가 거의 같아요. 여섯 질문 모두 정답 조각이 1등이었어요. 하지만 비슷한 조각이 더 많은 매뉴얼이라면 거리가 먼 질문부터 순위가 밀릴 수 있어요. 평가셋을 매뉴얼 문장으로 만들면 실제 고객의 질문보다 쉬운 문제로 채점하게 돼요. 그러면 점수가 높아도 고객의 질문에 잘 답할지 알 수 없어요.")

o = d.page("gold", P2, "정답 조각은 사람이 매뉴얼을 읽고 정해요")
items = [flow_card('("편의점 택배는 얼마예요?", "shipping.md#3")', MAN["shipping.md#3"], SRC, 1, word="배송비가 2,000원", word_order=1),
         flow_card('("예약금 얼마예요?", "groups.md#3")', MAN["groups.md#3"], SC, 2, word="예약금 2만 원을 돌려드리지 않아요", word_order=2),
         para("둘째 문단은 취소 안내예요. 2만 원을 예약금의 정답으로 볼지는 담당자에게 확인해요.", 3, color=SUB, size=30)]
o.append(stack(96, 210, 1728, items, 44))
d.save("gold", o, "정답 조각은 사람이 매뉴얼을 읽고 정해요. 편의점 택배 질문은 쉬워요. 배송비가 2,000원이라고 적힌 배송 안내 3번 문단이 정답이에요. 예약금 질문은 조금 어려워요. 문단에는 제작이 시작된 뒤에 취소하면 예약금 2만 원을 돌려주지 않는다고만 적혀 있어요. 예약금이 2만 원이라고 읽을 수도 있지만, 모든 제작의 예약금이 같은 금액인지는 나와 있지 않아요. 이럴 때는 혼자 정하지 말고 매뉴얼을 쓴 담당자에게 물어봐요. 봇이 이 질문에 뭐라고 답했는지는 5파트에서 볼게요.")

# =====================================================================================================================
# part 3: 검색 재기
# =====================================================================================================================
P3 = "3. 검색 재기"
EV = src_lines("eval_search.py", "def evaluate", "    print()")
o = d.page("search_code", P3, "정답 조각이 1등인지, 3등 안인지 세는 함수")
c = Code(96, 190, 1728, EV, title="eval_search.py", fs=22, lh=1.4, sid="search_code")
o.append(c.html())
o.append(c.lsp(1, c.find("if not gold:"), 2))
o.append(c.tag(1, c.find("if not gold:"), "없는 질문은 빼요", A))
o.append(c.lsp(2, c.find("found = "), 1))
o.append(c.lsp(3, c.find("if found[0] == gold"), 4))
o.append(c.tag(3, c.find("if gold in found"), "3등 안에 있는지", SC))
o.append(c.lsp(4, c.find("misses.append") - 1, 2))
o.append(c.tag(4, c.find("misses.append") - 1, "틀린 질문은 따로 모아요", ERR))
o.append(lspot_off(5))
d.save("search_code", o, "검색을 채점하는 함수예요. 매뉴얼에 없는 질문 세 개는 정답 조각이 없으니 건너뛰고 17개만 세요. find 함수에 질문을 넘기고, 찾은 조각 3개의 이름을 found 리스트에 담아요. found의 첫 번째가 정답이면 1등이고, found 안에 정답이 있으면 3등 안이에요. 1등이 아닌 질문은 misses에 모았다가 마지막에 출력해요. 점수만 출력하면 어떤 질문을 틀렸는지 알 수 없기 때문이에요. find에는 벡터 검색과 6강의 섞은 검색을 차례로 넣어요.", part=("p3", "검색 재기"))

o = d.page("search_run", P3, "1등은 14개와 13개, 3등 안은 모두 17개예요")
t = Term(96, 196, 1728, [("cmd", "uv run src/eval_search.py")] + out_rows(O("151-01")), fs=22, lh=1.72, title="터미널", sid="search_run")
o.append(t.html())
for k, first in enumerate(("14/17", "13/17")):
    i = t.find("1등이 정답", k)
    o.append(t.mark(1, i, first, SC))
    o.append(t.mark(1, i, "17/17", SC))
i1, i2 = t.find("예약금 얼마예요?"), t.find("생일 혜택 있어요?")
o.append(t.rows_band(2, i1, i1, SRC, 0.25))
o.append(t.rows_band(3, t.find("니켈이 안 맞는데"), i2, SC, 0.25))
o.append(caption(196 + t.h + 36, "색을 칠한 줄은 한쪽 검색만 틀린 질문이에요.", 3))
d.save("search_run", o, "eval_search.py를 실행했어요. 답을 쓰는 모델은 호출하지 않고 임베딩과 SQL만 쓰니 금방 끝나요. 뜻으로 찾기가 벡터 검색이고, 섞어 찾기가 6강의 섞은 검색이에요. 1등이 정답인 질문은 벡터 검색이 14개, 섞은 검색이 13개예요. 3등 안에 정답이 있는 질문은 둘 다 17개 모두예요. 아래에는 틀린 질문이 나와요. 수령 마감과 저녁 주문 질문은 두 방법이 모두 틀렸어요. 색을 칠한 세 줄은 한쪽만 틀린 질문이에요. 예약금 질문은 벡터 검색이, 니켈과 생일 질문은 섞은 검색이 틀렸어요.")

o = d.page("search_diff", P3, "점수는 하나 차이인데 틀린 질문은 세 개가 달라요")
items = [flow_card("벡터 검색만 틀린 질문 · 예약금 얼마예요?", "1등 points.md#1: " + MAN["points.md#1"], SRC, 1, fs=34),
         flow_card("섞은 검색만 틀린 질문 · 생일 혜택 있어요?", "1등 points.md#1: " + MAN["points.md#1"], SC, 2, fs=34),
         flow_card("섞은 검색만 틀린 질문 · 니켈이 안 맞는데 스프링노트 쓸 수 있어요?", "1등 points.md#1, 정답 allergy.md#1은 2등 · \"쓸 수 있어요\"가 적립금 안내에도 있어요", SC, 2, fs=34, word="쓸 수 있어요", word_order=3, word_color=ERR),
         para("세 번 모두 적립금 안내가 1등이었어요. 점수만 보면 이 공통점을 놓쳐요.", 3)]
o.append(stack(96, 200, 1728, items, 32))
d.save("search_diff", o, "한쪽 방법만 틀린 질문 세 개예요. 벡터 검색은 예약금을 물었을 때 적립금 안내를 1등으로 가져왔어요. 섞은 검색은 이 질문을 맞혔지만, 대신 생일 혜택과 니켈 질문에서 적립금 안내가 1등이 됐어요. 니켈 질문에는 쓸 수 있어요라는 말이 있는데, 적립금 안내에도 똑같은 말이 있어요. 글자 검색에서는 뜻과 상관없는 흔한 말도 비교하니, 그 말이 겹쳐서 점수가 올라간 것으로 보여요. 그렇다면 6강에서 본 것처럼 글자 검색에는 문장 전체 대신 찾을 낱말만 넘겨 볼 수 있어요. 점수만 봤다면 벡터 검색이 하나 더 맞혔다는 것밖에 몰랐을 거예요. 틀린 질문을 읽으면 다음에 무엇을 고쳐 볼지 정할 수 있어요.")

o = d.page("recall3", P3, "정답이 2등이어도 모델은 그 조각을 읽어요")
miss = next(l for l in O("151-01").split("\n") if "수령 마감" in l)
found = miss.split("찾은 것 ")[1].split(", ")
assert found == ["hours.md#1", "hours.md#2", "shipping.md#2"]
o.append(p(f"position:absolute;left:96px;top:206px;font-size:38px;font-weight:700;color:{Q}", "수령 마감은 언제예요?"))
for k, nm in enumerate(found):
    col = SRC if nm == "hours.md#2" else GRAY
    o.append(chip((96, 787, 1478)[k], 310, f"{k + 1}  {nm}", col, rise(1) + DELAY(k * 90), fs=34))
o.append(arrow(960, 398, 960, 490, A, 2, 5, 16))
row = [r for r in R2 if r[0].startswith("수령 마감")][0]
o.append(p(f"position:absolute;left:96px;top:506px;width:1728px;box-sizing:border-box;padding:32px 36px;border-radius:14px;background:#FFFFFF;border:3px solid {A};font-size:36px;line-height:1.5;color:{INK}",
           e("answer(): " + row[1] + "  ·  " + row[2]), rise(2)))
o.append(caption(700, "answer()가 조각 3개를 모두 넘기니, 이 봇에서는 3등 안에 드는지가 더 중요해요.", 3))
d.save("recall3", o, "두 방법이 모두 1등을 놓친 수령 마감 질문이에요. 1등은 여는 시간 안내이고, 정답인 hours.md 2번은 2등이었어요. 5강의 answer()에서는 조각 3개를 모두 프롬프트에 넣으니 모델이 정답 조각도 읽어요. 그래서 문 닫기 30분 전까지라고 맞게 답했고 출처도 맞았어요. 이 봇에서는 1등인지보다, 모델에게 넘기는 3개 안에 있는지가 더 중요해요. 3등 안에서 정답을 찾은 비율을 recall@3이라고 해요. 질문마다 정답 조각이 하나면 들어 있는지만 보면 돼요. 정답 조각이 둘인데 하나만 찾았으면 0.5예요.")

# =====================================================================================================================
# part 4: 답 재기
# =====================================================================================================================
P4 = "4. 답 재기"
LOOP = src_lines("eval_answer.py", "    for question, gold in EVAL_SET:", "        print(f\"{question}")
o = d.page("ans_code", P4, "질문마다 출처, 없음, 근거를 따로 표시해요")
c = Code(96, 190, 1728, LOOP, title="eval_answer.py", fs=19, lh=1.36, sid="ans_code")
o.append(c.html())
o.append(c.band(1, c.find("if gold:"), c.find('marks.append(f"출처 X'), SRC, 0.22))
o.append(c.tag(1, c.find("if gold in result.sources"), "정답 조각을 출처로 적었는지", SRC))
o.append(c.band(2, c.find("else:", 1), c.find('marks.append("없음 X")'), A, 0.22))
o.append(c.tag(2, c.find("if result.answer == NOT_FOUND"), "없는 질문에 없다고 했는지", A))
o.append(c.band(3, c.find("if result.answer != NOT_FOUND"), c.find('marks.append(f"근거'), SC, 0.22))
o.append(c.tag(3, c.find("verdict = judge("), "모델에게 판정을 맡겨요", SC))
d.save("ans_code", o, "답을 채점하는 반복문이에요. 질문마다 5강의 answer()로 답을 받고 세 가지를 확인해서 표시를 붙여요. 정답 조각이 있는 질문은 그 이름이 result.sources에 있는지 확인해요. 매뉴얼에 없는 질문은 답이 NOT_FOUND와 글자까지 같은지 확인해요. 5강에서 문장을 정해 둔 덕분에 비교 한 번이면 돼요. 없다고 한 답이 아니면 judge()에 조각과 답을 넘겨서 근거가 있는지 판정을 받아요. 질문 하나에 모델을 두 번까지 호출하니 시간이 꽤 걸려요. CPU 4개인 리눅스 컴퓨터에서는 20개를 채점하는 데 8분에서 11분쯤 걸렸어요.", part=("p4", "답 재기"))

JUDGE = src_lines("eval_answer.py", "class Grounded", "    return Grounded")
JUDGE = "\n".join(l for l in JUDGE.split("\n") if '"""답의 내용이' not in l)
o = d.page("judge_code", P4, "답에 근거가 있는지는 모델이 판정해요")
c = Code(96, 190, 1728, JUDGE, title="eval_answer.py", fs=19, lh=1.4, sid="judge_code")
o.append(c.html())
o.append(c.mark(1, 1, 'Literal["예", "아니요"]', SC))
o.append(c.tag(1, 2, "판정한 이유도 함께 받아요", SC))
o.append(c.mark(2, c.find("아래 [답]의 내용이"), "자료에 없는 내용이 하나라도 있으면 아니요", ERR))
o.append(c.mark(3, c.find("말투나 표현이"), "말투나 표현이 달라도 뜻이 같으면", A))
o.append(c.tag(3, c.find("말투나 표현이"), "표현 차이는 허용해요", A))
o.append(why("글자를 비교해서는 뜻이 같은지 알 수 없고, 사람이 매번 20개를 읽기도 어려워요", 4))
d.save("judge_code", o, "답의 내용이 자료에 있는지는 글의 뜻을 비교해야 알 수 있어서 check() 같은 코드로 짜기 어려워요. 그래서 모델에게 판정을 맡기고, 이 모델을 LLM 심판이라고 해요. 프롬프트에는 찾은 조각 3개와 답을 넣고, 자료에 없는 내용이 하나라도 있으면 아니요로 판정하라고 적었어요. 그다음 줄은 표현만 다른 답까지 아니요가 되지 않게 넣었어요. 판정은 Literal로 예와 아니요 가운데 하나만 받고, 그 이유를 reason으로 받아요. 판정이 500토큰에서 잘리면 아니요로 남겨서 사람이 읽게 해요. judge()에는 질문을 넘기지 않는다는 것도 기억해 두세요. 자료에 있는 내용인지만 판정하고, 질문에 맞는 답인지는 확인하지 않아요. 여기서는 모델을 하나만 받으려고 답을 쓴 모델에게 심판도 맡겼어요.")

o = d.page("judge_reason", P4, "이유를 읽으면 판정을 믿어도 되는지 알 수 있어요")
t = Term(96, 196, 1728, out_rows(O("151-05")), fs=26, lh=1.6, title="출력 · 시험하려고 직접 쓴 두 답을 judge()에 넘겼어요", sid="judge_reason")
o.append(t.html())
i = t.find("판정:", 0)
assert t.rows[i][1] == "판정: 예"
o.append(t.mark(1, i, "예", ERR))
o.append(t.tag(1, i, "평일을 물었으니 틀린 답이에요", ERR))
o.append(t.mark(2, t.find("뜻이 같습니다"), "뜻이 같습니다", ERR))
i = t.find("판정:", 1)
assert t.rows[i][1] == "판정: 아니요"
o.append(t.mark(3, i, "아니요", SC))
o.append(t.mark(4, t.find("정답은 '예'가"), "정답은 '예'가", ERR))
o.append(caption(196 + t.h + 36, "첫 번째는 틀린 답인데 '예'가 나왔고, 두 번째는 판정과 이유가 서로 달라요.", 5))
d.save("judge_reason", o, "심판을 시험하려고 답 두 개를 직접 써서 judge()에 넘겼어요. 첫 번째는 아침 10시에 연다고 쓴 답이에요. 평일은 8시에 여니 틀린 답인데 예가 나왔어요. 이유를 보면 자료에 주말 10시가 있어서 뜻이 같다고 했어요. judge()에는 질문을 넘기지 않으니 평일을 물었다는 것은 판정에 들어가지 않아요. 그래서 질문의 정답인지는 다음 파트에서 따로 세요. 두 번째는 첫째 월요일이 휴무라고 맞게 쓰고, 끝에 sources를 섞은 답이에요. 판정은 아니요인데 이유의 끝에는 정답이 예가 되어야 한다고 적혀 있어요. 점수에는 아니요만 들어가니, 이유를 읽지 않으면 판정이 엇갈린 것을 알 수 없어요. 심판의 점수를 쓰기 전에 이유를 몇 개 읽어 보세요.")

o = d.page("ans_grid", P4, "20개의 결과를 한 화면에 놓고 틀린 곳을 찾아요")
for k, r in enumerate(R2):
    x, y = 96 + (k % 4) * 436, 196 + (k // 4) * 152
    marks_ = r[2].split(" · ")
    bad = any(("X" in m) or ("아니요" in m) or ("확인 필요" in m) for m in marks_)
    border = ERR if bad else LINE
    chips_ = "".join(f'<span style="display:inline-block;margin:12px 7px 0 0;padding:3px 9px;border-radius:8px;background:{"rgba(163,49,49,0.12)" if (("X" in m) or ("아니요" in m) or ("확인" in m)) else "rgba(15,124,134,0.12)"};'
                     f'font-size:22px;font-weight:700;color:{ERR if (("X" in m) or ("아니요" in m) or ("확인" in m)) else A};white-space:nowrap">{e(m.split("(")[0])}</span>' for m in marks_)
    o.append(f'<div{fade(1)}{DELAY(k * 30)} style="position:absolute;left:{x}px;top:{y}px;width:412px;height:136px;box-sizing:border-box;padding:0 14px;display:flex;flex-direction:column;justify-content:center;border-radius:12px;background:#FFFFFF;border:{3 if bad else 2}px solid {border}">'
             + p(f"font-size:{21 if len(r[0]) > 22 else 23}px;font-weight:700;line-height:1.35;color:{INK};white-space:nowrap", e(r[0])) + f'<div>{chips_}</div></div>')
assert sum(any(("X" in m) or ("아니요" in m) or ("확인 필요" in m) for m in r[2].split(" · ")) for r in R2) == 7
d.save("ans_grid", o, "고치기 전 평가의 결과 20개를 질문 순서대로 놓았어요. 빨간 테두리를 두른 일곱 개가 확인할 답이에요. 출처 X는 하나이고, 발송된 주문을 취소할 수 있는지 묻는 질문이에요. 고무, 저녁 주문, 제주도, 예약금 질문은 근거 아니요를 받았어요. 택배 조회 번호와 니켈 질문은 답에 sources가 섞여서 확인 필요가 붙었어요. 매뉴얼에 없는 마지막 세 질문은 모두 없다고 맞게 답했어요. 다음 파트에서 빨간 테두리의 답을 하나씩 읽어요.")

# =====================================================================================================================
# part 5: 심판의 판정 확인하기
# =====================================================================================================================
P5 = "5. 심판의 판정 확인하기"
o = d.page("judge_four", P5, "'아니요'를 받은 답 넷 중 고칠 답은 하나예요")
NO = [r for r in R2 if "근거 아니요" in r[2]]
assert [r[0][:2] for r in NO] == ["고무", "저녁", "제주", "예약"]
rows_ = [[NO[0][0], NO[0][1], "맞는 답이에요. 매뉴얼에 같은 내용이 있어요"],
         [NO[1][0], "… 따라서 저녁에 주문해도 오늘 보내 주지 않아요.", "맞는 답이에요. 마지막 문장은 모델이 내린 결론이에요"],
         [NO[2][0], "… 배송비가 3,000원 더 붙고 두 날 더 걸릴 수 있어요.", "맞는 답이에요. \"이틀\"을 \"두 날\"로 바꿔 적었어요"],
         [NO[3][0], NO[3][1], "고쳐야 해요. 금액을 답하고는 자료에 없다고 했어요"]]
o.append(table(96, 200, 1728, [("질문", 440), ("답", 640), ("사람이 확인한 결과", 648)], rows_, fs=26, rowh=118,
               colors={(0, 2): A, (1, 2): A, (2, 2): A, (3, 2): ERR}, attrs=STAGGER(1, 100)))
o.append(caption(200 + table_h(rows_, 118) + 40, "'아니요'는 모두 읽어요. 틀린 답이 '예'를 받기도 하니 '예'도 몇 개 골라 읽어요.", 2))
d.save("judge_four", o, "심판이 근거 아니요라고 한 답 네 개를 사람이 매뉴얼과 비교했어요. 고무 질문의 답은 매뉴얼과 내용이 같으니 심판이 틀렸어요. 저녁 주문 질문은 오후 2시 전에 결제해야 그날 출고한다고 맞게 답했어요. 마지막 문장은 매뉴얼에 그대로 있지 않고, 모델이 앞의 내용에서 이끌어 낸 결론이에요. 제주도 답은 이틀을 두 날로 바꿔 적었을 뿐이에요. 예약금 답은 2만 원이라고 말한 다음 자료에 없다고 덧붙여서 고객이 헷갈려요. 네 개 가운데 고쳐야 할 답은 이것 하나예요. 12/16이라는 점수만 봤다면 네 개가 모두 틀렸다고 생각했을 거예요. 오른쪽 열은 사람이 읽고 적은 내용이에요.", part=("p5", "심판의 판정 확인하기"))

o = d.page("right", P5, "근거가 있어도 질문의 정답이 아닐 수 있어요")
ANS = [l for l in src_lines("eval_set.py", "ANSWERS = {", "}").split("\n")[1:4]]
c = Code(96, 196, 1728, "ANSWERS = {   # 사람이 적은 짧은 정답\n" + "\n".join(ANS) + "\n    ...", title="eval_set.py", fs=26, lh=1.6, sid="right")
o.append(c.html())
o.append(c.mark(1, 2, '"오전 8시", "아침 8시"', A))
o.append(c.tag(1, 2, "\"8시\"만 적으면 \"오후 8시\"도 맞아요", ERR))
R6 = O("151-06").split("\n")
cell = lambda label, kind: next(l for l in R6 if l.startswith(f"근거 {label}")).split(f"정답 {kind} ")[1].split(",")[0]  # noqa: E731
assert [cell(a_, b_) for a_ in ("예", "아니요") for b_ in "OX"] == ["12", "0", "4", "0"]
top = 196 + c.h + 56
for k, (lab, col) in enumerate((("정답 O", A), ("정답 X", ERR))):
    o.append(p(f"position:absolute;left:{560 + k * 420}px;top:{top}px;width:380px;text-align:center;font-size:32px;font-weight:700;color:{col}", e(lab)))
for j, label_ in enumerate(("예", "아니요")):
    y = top + 60 + j * 150
    o.append(p(f"position:absolute;left:96px;top:{y + 42}px;width:430px;font-size:32px;font-weight:700;color:{INK}", e(f"심판이 근거 {label_}")))
    for k, kind in enumerate(("O", "X")):
        danger = label_ == "예" and kind == "X"
        o.append(f'<div{rise(2 if not danger else 3)} style="position:absolute;left:{560 + k * 420}px;top:{y}px;width:380px;height:130px;box-sizing:border-box;border-radius:14px;background:#FFFFFF;border:{4 if danger else 2}px solid {ERR if danger else LINE};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:56px;font-weight:700;color:{ERR if kind == "X" else A}">{e(cell(label_, kind))}</div>')
o.append(p(f"position:absolute;left:1400px;top:{top + 70}px;width:424px;font-size:28px;line-height:1.5;font-weight:700;color:{ERR};word-break:keep-all", "틀렸는데 '예'를 받은 답의 수예요. 0이 아니면 '예'를 받은 답부터 읽어요.", rise(3)))
d.save("right", o, "14쪽에서 본 아침 10시는 자료에 있는 내용이지만, 평일에 몇 시에 여는지 묻는 질문의 정답은 아니에요. 그래서 질문마다 짧은 정답을 적어 두고, 답에 그 말이 있는지 runs.py로 따로 세요. 8시라고만 적으면 오후 8시가 들어간 틀린 답도 맞은 것으로 세니 오전 8시라고 적었어요. 아래 표에서는 심판의 판정과 짧은 정답을 함께 셌어요. 답 16개 중 12개는 두 결과가 같아요. 빨간 테두리에는 심판이 예라고 했는데 정답은 아닌 답을 세요. 지금은 0개지만, 아침 10시에 연다는 답이 나왔다면 여기에 들어가요. 심판의 점수만 보면 찾을 수 없는 답이에요.")

o = d.page("found_none", P5, "맞는 조각을 받고도 답을 잘못한 두 질문")
ship = [r for r in R2 if r[0].startswith("벌써 발송")][0]
dep = [r for r in R2 if r[0].startswith("예약금 얼마")][0]
items = [flow_card(f"{ship[0]}  →  {ship[1]}", "refund.md#2: " + MAN["refund.md#2"], SRC, 1, fs=34, word="출고 전에 한해 취소", word_order=1),
         flow_card(f"{dep[0]}  →  {dep[1]}", "groups.md#3: " + MAN["groups.md#3"], SRC, 2, fs=34, word="예약금 2만 원", word_order=2),
         para("두 정답 조각 모두 3등 안에 있었으니 검색 대신 프롬프트나 매뉴얼을 고쳐요.", 3)]
o.append(stack(96, 210, 1728, items, 44))
d.save("found_none", o, "검색은 맞았는데 답이 잘못된 두 질문이에요. 17개 질문 모두 정답 조각이 3등 안에 있었으니, 이 두 질문도 정답 조각은 모델에게 넘어갔어요. 첫 번째는 벌써 발송된 주문을 취소할 수 있는지 묻는 질문이에요. 자료에는 출고 전에 한해 취소해 준다고만 적혀 있는데, 봇은 매뉴얼에 없다고 답했어요. 출고된 뒤에는 안 된다는 뜻을 모델이 이끌어 내지 못한 것으로 보여요. 출고된 주문은 어떻게 하면 되는지 매뉴얼에 적어 두는 것도 방법이에요. 두 번째 예약금 질문은 2만 원이라고 답한 다음 자료에 없다고 덧붙였어요. 2파트에서 본 것처럼 매뉴얼에 예약금이 얼마인지 분명하게 적혀 있지 않아요. 검색을 바꿔도 두 답은 나아지지 않아요.")

o = d.page("mixed", P5, "sources라는 글자가 섞인 답 두 개")
mix = [f"{r[0]} | {r[1]}" for r in R2 if "확인 필요" in r[2]]
assert len(mix) == 2
t = Term(96, 220, 1728, out_rows("\n".join(mix)), fs=29, lh=2.2, title="check()에 걸린 두 답", sid="mixed")
o.append(t.html())
for i in range(len(t.rows)):
    if "sources:" in t.rows[i][1]:
        o.append(t.mark(1, i, t.rows[i][1][t.rows[i][1].index("sources:"):], ERR))
o.append(caption(220 + t.h + 50, "내용은 맞지만 고객 화면에 파일 이름이 나와요. 이 글자부터 없애 봐요.", 2))
d.save("mixed", o, "check()가 확인 필요를 붙인 답 두 개예요. 택배 조회 번호와 니켈 질문의 답 끝에 sources와 파일 이름이 들어갔어요. 5강에서도 본 문제예요. 답의 내용은 맞지만, 고객은 이 글자가 무슨 뜻인지 알 수 없어요. 다음 파트에서 지시를 한 줄 고쳐서 없애 봐요. 고친 뒤에는 sources가 없어졌는지만 보지 않고, 평가셋 20개를 모두 다시 채점해요.")

# =====================================================================================================================
# part 6: 고치고 다시 재기
# =====================================================================================================================
P6 = "6. 고치고 다시 재기"
FIX = "- 답에 쓴 자료의 id를 sources에 모두 적어요.\n- 답에 쓴 자료의 id를 sources에 모두 적어요. answer에는 고객에게 할 말만 쓰고 id는 적지 않아요."
o = d.page("fix", P6, "지시에서 바꾸는 한 줄")
c = Code(96, 230, 1728, FIX, title="rag.py [지시] · 바꾸기 전과 후", lang="txt", fs=32, lh=2.3, sid="fix", hl={0: ERR, 1: GR})
o.append(c.html())
o.append(c.mark(1, 1, "answer에는 고객에게 할 말만 쓰고 id는 적지 않아요.", SET))
o.append(c.tag(1, 0, "전", ERR, size=30))
o.append(c.tag(1, 1, "후", GR, size=30, gap=24))
o.append(caption(230 + c.h + 60, "고치기 전 코드부터 같은 컴퓨터에서 두 번 실행해요. 두 번의 답 20개가 글자까지 같았어요.", 2))
o.append(why("여러 줄을 함께 바꾸면 점수가 달라져도 어느 줄 때문인지 알 수 없어요", 3))
d.save("fix", o, "rag.py의 지시에서 출처를 적는 줄 하나만 바꿔요. 원래는 답에 쓴 자료의 id를 sources에 적으라고만 했는데, answer에도 id가 섞여 나왔어요. 그래서 answer에는 고객에게 할 말만 쓰고 id는 적지 말라는 문장을 추가했어요. 다른 줄은 그대로 뒀어요. 고치기 전 코드는 두 번 실행해 둬요. temperature를 0으로 두고 seed를 고정한 이 코드는 같은 컴퓨터에서 두 번 이어서 실행했을 때 답 20개와 네 점수가 글자까지 같았어요. 그래서 한 컴퓨터에서 전과 후를 재면 달라진 점수는 고친 줄 때문이라고 볼 수 있어요. 컴퓨터를 바꾸면 이야기가 달라져요. 다른 컴퓨터에서는 프롬프트를 그대로 뒀는데도 답 두 개가 달라졌고, 근거가 있다는 답이 12개가 아니라 13개였어요. 여러분이 고친 결과는 강의의 숫자 말고 여러분이 먼저 재 둔 숫자와 비교하세요.", part=("p6", "고치고 다시 재기"))

o = d.page("rerun", P6, "섞인 글자는 없어졌고, 맞는 출처도 하나 줄었어요")
LAB2 = [("정답 조각을 출처로 적은 답", SRC, "나빠진 질문을 찾아요"), ("없는 질문에 '없음'", A, ""), ("심판이 근거 있다고 본 답", A, "판정받은 질문이 달라요"), ("check()에 걸린 답", ERR, "고치려던 문제")]
assert nums(S2) == ["16/17", "3/3", "12/16", "2/20"] and nums(S3) == ["15/17", "3/3", "13/16", "0/20"]
for k, ((lab, col, why_), b_, a_) in enumerate(zip(LAB2, nums(S2), nums(S3))):
    y = 220 + k * 150
    o.append(p(f"position:absolute;left:96px;top:{y + 20}px;width:560px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", e(lab)))
    o.append(p(f"position:absolute;left:700px;top:{y}px;width:260px;font-family:{MONO};font-size:60px;font-weight:700;color:{GRAY};white-space:nowrap", e(b_)))
    o.append(arrow(980, y + 42, 1080, y + 42, GRAY, 1, 4, 14))
    changed = b_ != a_
    o.append(p(f"position:absolute;left:1110px;top:{y}px;width:300px;font-family:{MONO};font-size:60px;font-weight:700;color:{col if changed else GRAY};white-space:nowrap", e(a_), (COUNT(1) if k == 3 else rise(1))))
    if changed:
        o.append(tag(1440, y + 42, why_, col, 2))
d.save("rerun", o, "같은 평가셋으로 다시 채점했어요. 왼쪽이 고치기 전, 오른쪽이 고친 뒤예요. check()에 걸린 답이 2개에서 0개가 됐으니 고치려던 문제는 없어졌어요. 그런데 정답 조각을 출처로 적은 답은 16개에서 15개로 줄었어요. 맞던 질문 하나가 나빠졌다는 뜻이니 그 질문을 찾아서 읽어야 해요. 심판이 근거가 있다고 본 답은 하나 늘었지만, 고치기 전과 후에 판정받은 질문이 서로 달라서 나아졌다고 말하기 어려워요. 출처가 줄어든 이유와 판정이 바뀐 질문을 다음 두 장에서 차례로 봐요.")

o = d.page("stayed", P6, "맞던 저녁 주문 답이 '없음'으로 바뀌었어요")
pick = lambda R, q_: [r for r in R if r[0].startswith(q_)][0]  # noqa: E731
n2, n3, s3 = pick(R2, "저녁에 주문"), pick(R3, "저녁에 주문"), pick(R3, "벌써 발송")
assert n3[1] == NF and s3[1].startswith("제작이 시작된")
items = [flow_card(f"{n2[0]} · 고치기 전 · {n2[2].split(' · ')[0]}", n2[1], A, 1, fs=30, word="평일 오후 2시 전", word_order=1),
         flow_card(f"{n3[0]} · 고친 뒤 · 출처 X", n3[1], ERR, 2, fs=30),
         flow_card(f"{s3[0]} · 고친 뒤 · 출처 X", s3[1], ERR, 3, fs=30, word="예약금 2만 원", word_order=3),
         para("그래서 이 줄을 바로 배포하지 않아요. 표현을 바꾸고 20개를 다시 재요.", 4)]
o.append(stack(96, 200, 1728, items, 30))
d.save("stayed", o, "출처 점수는 저녁에 주문해도 오늘 보내 주는지 묻는 질문에서 줄었어요. 고치기 전에는 오후 2시 전에 결제해야 그날 출고한다고 맞게 답했는데, 고친 뒤에는 매뉴얼에 없다고 해요. 추가한 문장은 이 질문과 관련이 없어 보이지만, 지시가 한 줄만 달라져도 다른 질문의 답까지 달라질 수 있어요. 발송된 주문을 취소할 수 있는지 묻는 질문도 답이 바뀌었어요. 취소가 안 된다는 결론은 맞지만, 이유로 단체 제작의 예약금을 말했어요. 글자가 섞였던 두 답은 보기에 나빠도 내용은 맞았는데, 저녁 주문 질문은 고객이 답을 아예 받지 못해요. 그래서 이 수정은 그대로 배포하지 않아요. 지시의 표현을 바꿔 보고, 바꿀 때마다 같은 평가셋으로 다시 재요.")

o = d.page("wobble", P6, "낱말 몇 개가 달라지자 판정이 바뀌었어요")
j2, j3, g2, g3 = pick(R2, "제주도도"), pick(R3, "제주도도"), pick(R2, "고무 들어간"), pick(R3, "고무 들어간")
rows_ = [["제주도 · 전", j2[1], j2[2].split(" · ")[1]], ["제주도 · 후", j3[1], j3[2].split(" · ")[1]],
         ["고무 · 전", g2[1], g2[2].split(" · ")[1]], ["고무 · 후", g3[1], g3[2].split(" · ")[1]]]
assert [r[2] for r in rows_] == ["근거 아니요", "근거 예", "근거 아니요", "근거 아니요"]
cols = {(i, 2): (ERR if "아니요" in r[2] else A) for i, r in enumerate(rows_)}
o.append(table(96, 200, 1728, [("질문", 260), ("답", 1140), ("심판", 328)], rows_, fs=26, rowh=104, colors=cols, attrs=STAGGER(1, 100)))
o.append(caption(200 + table_h(rows_, 104) + 50, "컴퓨터만 바꿔도 12개가 13개가 됐어요. 점수 하나보다 질문마다 달라진 답을 읽어요.", 2))
d.save("wobble", o, "판정이 바뀐 질문을 찾아 답을 비교했어요. 제주도 답은 전과 후의 뜻이 같아요. 걸릴 수 있어요가 걸리고로 바뀌고 순서가 달라졌을 뿐인데 아니요에서 예가 됐어요. 고무 답은 맞는 내용인데도 두 번 모두 아니요를 받았어요. 저녁 주문 질문은 없음으로 바뀌어 판정을 받지 않았고, 발송된 주문 질문은 새로 판정을 받았어요. 그래서 12/16과 13/16은 분모가 같아도 서로 다른 질문을 센 값이에요. 20쪽에서 말했듯이 다른 컴퓨터에서는 프롬프트를 고치지 않아도 제주도 답이 예를 받아 13개가 됐어요. 심판의 점수가 하나 늘었다고 나아졌다고 말하지 말고, runs.py로 판정이 바뀐 질문을 찾아 답을 읽어요.")

# =====================================================================================================================
# part 7: 실무에서 쓰기
# =====================================================================================================================
P7 = "7. 실무에서 쓰기"
o = d.page("x_grow", P7, "봇이 틀린 질문을 평가셋에 추가해요")
steps = [("봇이 틀린 고객 문의", Q), ("개인정보 지우고 정답 적기", SRC), ("EVAL_SET에 추가하기", SET), ("고치고 다시 재기", A)]
cx, cy, rr = 960, 560, 270
pos = [(cx, cy - rr), (cx + rr * 1.6, cy), (cx, cy + rr), (cx - rr * 1.6, cy)]
for k, ((txt, col), (x, y)) in enumerate(zip(steps, pos)):
    o.append(nbox(x - 230, y - 65, 460, 130, txt, col, None, order=1 + k, fs=30, mono=False))
(tx, ty_), (rx, ry), (bx, by_), (lx, ly) = pos
for k, (x1, y1, x2, y2) in enumerate(((tx + 236, ty_, rx, ry - 72), (rx, ry + 72, bx + 236, by_), (bx - 236, by_, lx, ly + 72), (lx, ly - 72, tx - 236, ty_))):
    o.append(arrow(x1, y1, x2, y2, GRAY, 2 + k if k < 3 else 4, 4, 14))
d.save("x_grow", o, "봇을 공개하면 고객은 우리가 생각하지 못한 말로 물어요. 그래서 평가셋은 공개한 뒤에도 계속 늘려요. 봇이 틀린 문의를 찾으면 이름, 연락처, 주문 번호 같은 개인정보를 지우고, 담당자가 정답 조각과 짧은 정답을 적어서 평가셋에 추가해요. 그다음 고치고 다시 재요. 틀린 질문을 계속 추가하면 평가셋이 실제 고객의 질문과 점점 비슷해지고, 한 번 고친 문제가 다시 생겨도 바로 알 수 있어요. 5강에서 상담원에게 넘긴 질문부터 모아 보세요.", part=("p7", "실무에서 쓰기"))

o = d.page("x_deploy", P7, "프롬프트나 검색을 바꾸면 배포 전에 할 일")
rows_ = [["1", "검색 평가", "eval_search.py", "임베딩과 SQL만 써서 금방 끝나요"],
         ["2", "답 평가", "eval_answer.py", "질문마다 모델을 두 번까지 호출해요"],
         ["3", "바뀐 질문 읽기", "runs.py와 사람", "\"아니요\"는 모두, \"예\"는 몇 개만 읽어요"],
         ["4", "결과 저장하기", "프롬프트 버전, 모델, 날짜와 함께", "점수가 떨어지면 무엇을 바꿨는지 찾아요"]]
o.append(table(96, 210, 1728, [("", 80), ("할 일", 440), ("무엇으로", 560), ("참고", 648)], rows_, fs=28, rowh=110,
               colors={(0, 1): SC, (1, 1): SC, (2, 1): A, (3, 1): SET}, mono_cols=(), attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "회사에서는 넘어야 할 점수를 정하고 PR마다 자동으로 실행해요. LLM 운영 3강에서 만들어요.", 2))
d.save("x_deploy", o, "프롬프트나 모델, 검색 방법을 바꿨으면 배포하기 전에 이 순서로 확인해요. 금방 끝나는 검색 평가부터 해서 점수가 떨어졌으면 거기서 멈추고 검색을 고쳐요. 그다음 답 평가를 하고, runs.py로 판정이 바뀐 질문을 찾아 사람이 읽어요. 결과는 프롬프트 버전, 모델 이름, 날짜와 함께 저장해요. 나중에 점수가 떨어졌을 때 무엇을 바꿨는지 찾으려면 이 기록이 필요해요. 회사에서는 넘어야 할 점수를 정해 두고, 프롬프트를 바꾼 PR마다 이 평가를 자동으로 실행해요. LLM 운영 3강에서 GitHub Actions로 만들어 봐요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["검색 점수가 처음부터 거의 만점이에요", "질문을 매뉴얼 문장처럼 썼어요", "고객 문의에 나온 말로 바꿔요"],
           ["고치지 않았는데 점수가 달라요", "컴퓨터나 temperature, seed가 달라요", "한 컴퓨터에서 같은 옵션으로 전과 후를 재요"],
           ["심판이 거의 모두 \"아니요\"예요", "표현만 바꾼 답도 \"아니요\"로 판정해요", "뜻이 같은 예를 지시에 넣고 몇 개는 직접 읽어요"],
           ["조각은 맞는데 \"없음\"이라고 해요", "프롬프트나 매뉴얼의 문제예요", "지시를 고치거나 매뉴얼에 그 경우를 적어요"],
           ["답 평가가 너무 오래 걸려요", "질문마다 모델을 두 번까지 호출해요", "검색 평가를 먼저 하고, 통과했을 때만 해요"]],
          "평가에서는 오류 메시지가 나오지 않고 점수만 이상하게 나올 때가 많아요. 점수가 이상하면 틀린 질문부터 읽고, 검색, 프롬프트, 평가셋, 심판 가운데 어디가 문제인지 나눠서 확인해요. 한 컴퓨터에서 같은 코드를 실행해도 점수가 달라진다면, 고치기 전 점수를 두세 번 재서 바뀌는 폭을 적어 두세요.", fs=26, rowh=112)
d.recap([("정답을 적은 질문 모음", "EVAL_SET", "[(\"포인트 얼마부터 쓸 수 있어요?\", \"points.md#1\"), …]", SC),
         ("검색이 맞았는지", "3등 안", "gold in found[:3]", SRC),
         ("출처가 맞는지", "출처", "gold in result.sources", SRC),
         ("없는 질문에 없다고 했는지", "없음", "result.answer == NOT_FOUND", A),
         ("내용이 자료에 있는지", "judge()", "judge(rows, reply).label", SC),
         ("질문의 정답인지", "runs.py", "ANSWERS의 짧은 정답이 답에 있는지", A),
         ("고치기 전과 비교할 때", "다시 재기", "uv run src/runs.py before1.json after.json", SET)],
        "8강에서는 \"모두 알려 주세요\"에 답하려고 상품과 소재의 관계를 그래프에 저장해요.",
        "오늘 쓴 코드를 상황별로 모았어요. 평가셋에는 고객이 쓸 만한 질문과 사람이 정한 정답을 적어요. 검색은 정답 조각이 3등 안에 있는지 세고, 답은 출처와 없음, 근거, 정답을 따로 세요. 심판도 틀리니 판정의 일부는 사람이 읽어요. 지시를 한 줄 고칠 때마다 20개를 모두 다시 채점하고, 답이 바뀐 질문을 읽어요. 다음 강의에서는 알레르기 소재가 든 상품을 모두 찾는 질문을 그래프로 풀어요.")
d.cheatsheet("RAG 평가하기 한 장 요약",
             ("재는 것", SC, [("1등이 정답", "found[0] == gold"), ("3등 안에 정답", "gold in found"), ("출처", "gold in result.sources"),
                            ("없음", "answer == NOT_FOUND"), ("근거", "judge()의 예, 아니요"), ("정답", "짧은 정답이 답에 있는지"), ("확인 필요", "check()가 찾은 문제 수")]),
             ("지킬 것", A, [("고객의 말로 묻기", "매뉴얼을 베끼지 않아요"), ("없는 질문 넣기", "정답은 빈 글자"), ("검색과 답 나누기", "고칠 곳을 찾아요"),
                           ("틀린 질문 읽기", "점수만 보지 않아요"), ("심판 확인하기", "\"예\"도 몇 개 읽어요"), ("한 컴퓨터에서 재기", "전과 후를 이어서"), ("한 줄씩 고치기", "20개를 모두 다시")]),
             "왼쪽에는 오늘 센 일곱 가지를, 오른쪽에는 평가할 때 지킬 것을 적었어요. 3등 안에 정답은 정답 조각이 하나일 때 recall@3과 값이 같아요. 평가셋을 처음 만들 때 오른쪽 목록을 보며 하나씩 확인해 보세요.", kw=(320, 300))

PARTS = [("Lightbulb", Q, "숫자로 보는 봇", "few", "split"), ("Book", SC, "평가셋 만들기", "set_code", "gold"), ("Search", SRC, "검색 재기", "search_code", "recall3"),
         ("Chat", A, "답 재기", "ans_code", "ans_grid"), ("Activity", SC, "심판의 판정 확인하기", "judge_four", "mixed"), ("Tool", SET, "고치고 다시 재기", "fix", "wobble"),
         ("Star", A, "실무에서 쓰기", "x_grow", "x_deploy")]
WANT = ["cover", "toc", "few", "split", "set_code", "phrasing", "gold", "search_code", "search_run", "search_diff", "recall3",
        "ans_code", "judge_code", "judge_reason", "ans_grid", "judge_four", "right", "found_none", "mixed", "fix", "rerun", "stayed", "wobble",
        "x_grow", "x_deploy", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 질문 20개로 봇을 채점한 네 숫자를 보고, 검색과 답을 왜 따로 재는지 이야기해요. 2파트에서 평가셋을 만들고, 3파트에서 검색을, 4파트에서 답을 채점해요. 답에 근거가 있는지는 모델에게 판정을 맡기고, 5파트에서 그 판정을 사람이 다시 읽어요. 6파트에서는 지시 한 줄을 고치고 전과 후를 비교해요. 마지막 7파트에서는 회사에서 평가셋을 늘리는 방법과 배포하기 전에 할 일을 봐요.")
