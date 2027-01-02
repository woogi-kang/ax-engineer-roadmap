"""Generates every slide of "문서 나누기" (RAG 3강) and slides/deck.json.

Story: one vector for a whole file puts hours.md (0.248) above shipping.md (0.226) for the tracking number question, the
right paragraph alone scores 0.336. Part 1 shows that and why (three topics in one vector). Part 2 cuts by character
count: split_fixed(), "보내 드리는" | "문자 아래쪽에", a 15-character overlap that still does not keep the sentence whole,
and what overlap costs. Part 3 cuts by paragraph: split_paragraphs(), 18 chunks, and the two cuts drawn on the same
shipping.md. Part 4 is the tags (source, title, no): reading where a found chunk came from and keeping only allergy.md.
Part 5 runs compare.py and pastes each first chunk into the chat model (the cut one answers "모릅니다"). Part 6 tries sizes
20 to 300 (20 characters scores highest, 0.614, with no answer in it) and the shapes to look at before cutting (tables,
lists, PDF). Part 7 is the unit to cut by for other documents.

Every terminal line is real: tools/gen_responses.py (README answer, 147-01) and tools/gen_slides_extra.py
(147-02..06; 147-07 is not used) ran Ollama 0.40.25 with qwen3-embedding:0.6b and qwen3:4b-instruct-2507-q4_K_M (temperature 0, seed 7)
and Python 3.13. The chunk counts on the overlap slide and the cut positions on the shipping.md slide are computed here
with src/chunks.py's own split_fixed() and split_paragraphs() (no model).

Colors, one a role in all four RAG decks (145~148): the question orange, the manual and a found chunk blue, the model's
answer teal, distance and similarity purple, made-up answers, errors and broken cuts red, token counts slate, vectors
magenta, the database and the chunk tags that become its columns green.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the code or one figure (shipping.md with its cut marks)
2. terms sit on the thing as leader tags and pen marks, not in cards (the four tag keys carry their own labels)
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above)
5. a comparison changes one thing: the same shipping.md cut two ways, the same question on two chunk sets, sizes 20 to 300
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from llmdeck import *  # noqa: E402,F403
from chunks import MANUAL, split_fixed, split_paragraphs  # noqa: E402

d = Deck(sys.argv[1], "문서 나누기", subject="RAG", n=3)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, DOC, A, DIST, ERR, TOK, VEC, DB = OR, BL, TEAL, PUR, RED, SLATE, MAG, GR
TAGC = DB
SRC = lambda f: open(os.path.join(HERE, "..", "src", f), encoding="utf-8").read().rstrip()  # noqa: E731
SHIP = (MANUAL / "shipping.md").read_text(encoding="utf-8")
FILES = sorted(MANUAL.glob("*.md"))
PARAS = [c for f in FILES for c in split_paragraphs(f)]


def blocks(case):
    """Splits '== name ==' sections of an out file."""
    out, name = {}, None
    for l in O(case).split("\n"):
        if l.startswith("== ") and l.endswith(" =="):
            name = l[3:-3]
            out[name] = []
        elif name is not None:
            out[name].append(l)
    return {k: [x for x in v if x.strip()] for k, v in out.items()}


B2 = blocks("147-02")
K_FIX, K_OVL, K_PAR = list(B2)

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
segs = [(a, min(a + 60, len(SHIP))) for a in range(0, len(SHIP), 60)]
x0, wpx = 1120, 600
scale = wpx / len(SHIP)
art.append(p(f"position:absolute;left:{x0}px;top:335px;font-family:{MONO};font-size:26px;font-weight:700;color:#8FB3FF", "shipping.md", fade(1)))
for k, (a, b) in enumerate(segs):
    art.append(f'<div{rise(1)}{DELAY(k * 70)} style="position:absolute;left:{x0 + a * scale + 3:.0f}px;top:395px;width:{(b - a) * scale - 6:.0f}px;height:70px;border-radius:8px;background:#3A4358;border:3px solid #FF8A80"></div>')
art.append(p(f"position:absolute;left:{x0}px;top:480px;font-size:26px;font-weight:700;color:#FF8A80", "60자씩: \"보내 드리는\" | \"문자 아래쪽에\"", fade(1)))
for k, blk in enumerate(SHIP.split("\n\n")[1:]):
    a = SHIP.index(blk)
    b = a + len(blk)
    art.append(f'<div{rise(2)}{DELAY(k * 90)} style="position:absolute;left:{x0 + a * scale + 3:.0f}px;top:605px;width:{(b - a) * scale - 6:.0f}px;height:70px;border-radius:8px;background:#3A4358;border:3px solid #8FB3FF"></div>')
art.append(p(f"position:absolute;left:{x0}px;top:690px;font-size:26px;font-weight:700;color:#8FB3FF", "문단으로: 조각마다 안내 한 가지", fade(2)))
d.cover(["문서를 어디서", "자를까요"], ["글자 수로 자르면 문장이 끊기고,", "문단으로 자르면 문장이 그대로 남아요"], art,
        "RAG 3강이에요. 오른쪽은 우리 문구 매뉴얼의 배송 안내 파일 하나를 두 가지로 자른 그림이에요. 위쪽은 60자마다 잘랐더니 송장 번호를 어디서 보는지 알려 주는 문장이 '보내 드리는'과 '문자 아래쪽에' 사이에서 갈라졌어요. 아래쪽은 빈 줄이 있는 자리에서 문단마다 잘라서 끊긴 문장이 없어요. 오늘은 이렇게 자른 조각을 같은 질문으로 검색해 보고, 모델의 답이 어떻게 달라지는지 비교해요. 조각마다 어느 문서에서 나온 글인지도 적어 둬요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
B3 = O("147-03").split("\n")
o = d.page("whole", "1. 들어가기", "파일 하나를 벡터 하나로 만들었더니 다른 파일이 1등이에요")
rows = [("you" if l.startswith("질문") else ("dim" if l.startswith("==") else "out"), l) for l in B3]
t = Term(96, 200, 1728, rows, fs=32, title="파이썬", sid="whole")
o.append(t.html())
i_h, i_s, i_p = t.find("hours.md"), t.find("  0.226  shipping.md"), t.find("0.336")
o.append(t.mark(1, i_h, "0.248  hours.md", ERR))
o.append(t.tag(1, i_h, "운영 시간 안내가 1등", ERR))
o.append(t.mark(2, i_s, "0.226  shipping.md", DIST))
o.append(t.tag(2, i_s, "답이 든 파일은 2등", DIST))
o.append(t.mark(3, i_p, "0.336  shipping.md 1", DOC))
o.append(t.tag(3, i_p, "답이 든 문단만 따로", DOC))
o.append(caption(200 + t.h + 46, "답이 든 문단만 떼어 임베딩하면 어느 파일보다 점수가 높아요.", 4))
d.save("whole", o, "2강에서는 문장 여섯 개를 직접 골라서 임베딩했어요. 매뉴얼 전체를 검색하려면 글을 얼마만큼씩 묶어 벡터로 만들지 먼저 정해야 해요. 우선 파일 하나를 벡터 하나로 만들고, 송장 번호를 어디서 보는지 물었어요. 1등은 운영 시간을 적은 hours.md이고, 답이 들어 있는 shipping.md는 0.226으로 2등이에요. 이번에는 shipping.md를 문단 셋으로 나눠 따로 임베딩했더니 송장 번호가 적힌 문단이 0.336으로 나왔어요. 같은 글도 다른 안내와 함께 묶으면 점수가 내려가요. 오늘 화면에 나오는 출력은 Ollama 0.40.25와 qwen3-embedding:0.6b로 실제로 받은 결과예요. 점수의 끝자리는 컴퓨터에 따라 조금 달라요.", part=("p1", "들어가기"))

o = d.page("mixed", "1. 들어가기", "배송비, 출고일, 섬 지역 안내가 벡터 하나에 섞여요")
c = Code(96, 200, 1240, SHIP, title="shipping.md", lang="md", fs=19, sid="mixed", lh=1.9)
o.append(c.html())
for k, needle in enumerate(("송장 번호", "그날 출고해요", "섬 지역")):
    o.append(c.mark(1, c.find(needle), needle, DOC))
cy = 200 + c.h / 2
o.append(arrow(1350, cy - 40, 1420, cy - 40, VEC, 1, 5, 16))
o.append(chip(1432, cy - 70, "[벡터 1개]", VEC, rise(1), fs=34))
o.append(tag(1432, cy + 36, "안내 세 가지가 섞인 벡터", VEC, 1, size=30, lead=False))
for k, lab in enumerate(("배송비와 송장 번호 문단", "출고일 문단", "편의점과 섬 지역 문단")):
    yy = 200 + c.h + 70 + k * 100
    o.append(chip(96, yy, lab, DOC, rise(2) + DELAY(k * 90), fs=34, mono=False))
    o.append(arrow(530, yy + 34, 640, yy + 34, VEC, 2, 4, 14))
    o.append(chip(660, yy, "[벡터]", VEC, rise(2) + DELAY(k * 90), fs=34))
o.append(tag(880, 200 + c.h + 70 + 100 + 34, "문단마다 벡터를 따로 만들어요", VEC, 3, size=34, lead=False))
d.save("mixed", o, "shipping.md에는 배송비와 송장 번호, 출고하는 날, 편의점 택배와 섬 지역 배송비까지 안내 세 가지가 들어 있어요. 파일 전체로 벡터 하나를 만들면 세 내용이 한 벡터에 섞여서, 송장 번호만 묻는 질문과는 유사도가 낮게 나와요. 그래서 문서를 작게 나누고, 나눈 글마다 벡터를 만들어요. 나눈 글 하나를 조각, 영어로는 청크라고 해요. 이번 강의에서는 어디서 자를지, 조각에 어떤 정보를 붙일지 정해요. 오른쪽의 벡터는 설명하려고 그린 그림이에요.")

# =====================================================================================================================
# part 2: 글자 수로 자르기
# =====================================================================================================================
CH = SRC("chunks.py")
FIX = CH[CH.index("def split_fixed"):CH.index("def split_paragraphs")].rstrip()
o = d.page("fixed_code", "2. 글자 수로 자르기", "size글자씩 자르고 overlap글자를 겹치는 split_fixed()")
c = Code(96, 200, 1728, FIX, title="chunks.py", fs=42, sid="fixed_code", lh=1.7)
o.append(c.html())
i_w, i_a, i_s = c.find("while"), c.find("pieces.append"), c.find("start +=")
o.append(c.lsp(1, i_w))
o.append(c.tag(1, i_w, "글 끝까지 되풀이", DOC))
o.append(c.lsp(2, i_a))
o.append(c.tag(2, i_a, "size글자를 잘라 담기", DOC))
o.append(c.lsp(3, i_s))
o.append(c.tag(3, i_s, "다음에 자를 위치", DOC))
o.append(lspot_off(4))
o.append(why("문단이나 제목이 없는 글도 같은 크기로 자를 수 있어요", 4))
d.save("fixed_code", o, "가장 간단한 방법은 글자 수로 자르는 거예요. start를 0에서 시작하고, 파이썬 프로그래밍 2강에서 배운 슬라이싱으로 size글자를 잘라 리스트에 담아요. 그다음 start를 size에서 overlap을 뺀 만큼 옮겨요. overlap이 0이면 앞 조각이 끝난 자리에서 바로 이어지고, 15면 앞 조각의 마지막 15글자를 다음 조각에도 넣어요. 이걸 겹침이라고 해요. start가 글의 길이에 닿으면 while이 끝나요. 글자 수만 세면 되니 녹취록처럼 문단 구분이 없는 글에도 쓸 수 있어요.", part=("p2", "글자 수로 자르기"))

o = d.page("fixed_out", "2. 글자 수로 자르기", "60자씩 자르면 송장 번호 안내가 두 조각으로 갈라져요")
rows = [("cmd", "uv run src/chunks.py"), ("dim", f"== {K_FIX} ==")] + [("out", l) for l in B2[K_FIX]]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 32), title="터미널 · 앞부분", sid="fixed_out")
o.append(t.html())
o.append(t.box(1, 2, "보내 드리는 '", ERR))
o.append(t.box(1, 3, "'문자 아래쪽에", ERR))
o.append(t.box(2, 3, "월요'", ERR))
o.append(t.box(2, 4, "'일에", ERR))
o.append(t.box(3, 4, "2,00'", ERR))
o.append(t.box(3, 5, "'0원이에요", ERR))
p0, p1_ = split_fixed(SHIP, 60, 0)[:2]
zy = 200 + t.h + 80
zl, zr = "…" + p0[-11:].rstrip(), p1_.split("\n")[0] + " …"
o.append(p(f"position:absolute;left:96px;top:{zy}px;font-family:{MONO};font-size:52px;font-weight:700;color:{DOC};white-space:pre", e(zl), rise(4)))
zx = 96 + tw(zl, 52) + 30
o.append(f'<div{rise(4)} style="position:absolute;left:{zx:.0f}px;top:{zy - 10}px;width:8px;height:96px;border-radius:4px;background:{ERR}"></div>')
o.append(p(f"position:absolute;left:{zx + 38:.0f}px;top:{zy}px;font-family:{MONO};font-size:52px;font-weight:700;color:{DOC};white-space:pre", e(zr), rise(4)))
o.append(tag(zx - 140, zy + 140, "1번 조각 끝 | 2번 조각 시작", ERR, 4, lead=False))
o.append(caption(zy + 210, "1번 조각만 찾으면 송장 번호가 어디에 적혀 있는지 알 수 없어요.", 4))
d.save("fixed_out", o, "shipping.md를 겹침 없이 60자씩 자른 결과예요. repr로 출력해서 줄바꿈이 \\n으로 보여요. 첫 조각은 '송장 번호는 출고할 때 보내 드리는'에서 끝나고, '문자 아래쪽에 적혀 있어요'는 둘째 조각으로 넘어갔어요. 둘째와 셋째 조각 사이에서는 월요일이라는 단어가, 셋째와 넷째 사이에서는 2,000원이라는 숫자가 잘렸어요. 검색은 조각마다 점수를 매기니까, 첫 조각만 찾으면 송장 번호가 문자 아래쪽에 있다는 내용은 모델에게 전달되지 않아요. chunks.py에서는 모델을 쓰지 않아서, 직접 실행해도 화면과 똑같이 나와요.")

ov = B2[K_OVL]
o = d.page("fixed_overlap", "2. 글자 수로 자르기", "15자를 겹쳐도 송장 번호 문장은 통째로 남지 않아요")
rows = [("dim", f"== {K_OVL} ==")] + [("out", l) for l in ov]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 32), title="터미널 · 이어서", sid="fixed_overlap", lh=1.8)
o.append(t.html())
p1, p2 = split_fixed(SHIP, 60, 15)[:2]
o1 = p1[-15:]
o2 = p2[-15:]
o.append(t.mark(1, 1, o1, DIST))
o.append(t.mark(1, 2, o1, DIST))
o.append(t.box(2, 1, "송장 번호", LT[A], width=4))
o.append(t.box(2, 2, "문자 아래쪽에", LT[A], width=4))
o.append(t.mark(3, 2, o2, DIST, alpha=0.25))
o.append(t.mark(3, 3, o2, DIST, alpha=0.25))
zy = 200 + t.h + 80
r1, r2 = "…" + p1[-20:], p2.split("\n")[0] + " …"
x1 = 96 + tw("…" + p1[-20:-15], 50)
o.append(p(f"position:absolute;left:96px;top:{zy}px;font-family:{MONO};font-size:50px;font-weight:700;color:{DOC};white-space:pre", e(r1), rise(4)))
o.append(p(f"position:absolute;left:{x1:.0f}px;top:{zy + 100}px;font-family:{MONO};font-size:50px;font-weight:700;color:{DOC};white-space:pre", e(r2), rise(4)))
o.append(tint(4, x1 - 6, zy - 4, tw(o1, 50) + 12, 178, DIST, 0.22, 10))
o.append(tag(x1, zy + 215, "두 조각에 모두 들어간 15자", DIST, 4, lead=False))
o.append(caption(zy + 285, '둘째 조각에는 "송장 번호"가 없어요. 35자 문장을 통째로 남기려면 겹침도 35자쯤 필요해요.', 4))
d.save("fixed_overlap", o, "이번에는 15자를 겹쳤어요. 첫 조각의 마지막 15자인 '는 출고할 때 보내 드리는'이 둘째 조각의 앞에도 들어갔어요. 끊겼던 자리는 이어졌지만 문장 전체가 들어간 조각은 없어요. 첫 조각에는 송장 번호가 어디에 적혀 있는지가 없고, 둘째 조각에는 문자 아래쪽이라고만 나오고 송장 번호라는 말이 빠졌어요. 이 문장은 35자예요. 어디서 잘리든 이 문장이 한 조각에 통째로 들어가게 하려면 겹침도 35자쯤 되어야 해요. 화면에는 조각을 앞의 세 개만 출력했어요.")

CNT = {lab: (sum(len(x) for x in parts), sum(len(y) for x in parts for y in x)) for lab, parts in (
    ("60자, 겹침 없이", [split_fixed(f.read_text(encoding="utf-8"), 60, 0) for f in FILES]),
    ("60자, 15자 겹치기", [split_fixed(f.read_text(encoding="utf-8"), 60, 15) for f in FILES]),
    ("문단", [[c["content"] for c in PARAS]]))}
n40 = sum(len(split_fixed(f.read_text(encoding="utf-8"), 60, 40)) for f in FILES)
o = d.page("overlap_cost", "2. 글자 수로 자르기", "겹칠수록 조각 수와 저장할 글자가 늘어요")
o.append(p(f"position:absolute;left:96px;top:215px;font-size:28px;font-weight:700;color:{SUB}", "매뉴얼 여섯 파일을 자른 조각 수", fade(1)))
for k, (lab, (n, chars)) in enumerate(CNT.items()):
    y = 290 + k * 110
    o.append(bar(560, y, n * 38, 70, DOC if lab == "문단" else (ERR if "겹치기" in lab else GRAY), 1 + (k == 1), label_=lab, value=f"{n}개", fs=32))
o.append(p(f"position:absolute;left:96px;top:{290 + 3 * 110 + 40}px;font-size:28px;font-weight:700;color:{SUB}", "임베딩하고 저장할 글자 수", fade(3)))
for k, (lab, (n, chars)) in enumerate(CNT.items()):
    y = 290 + 3 * 110 + 110 + k * 90
    o.append(bar(560, y, chars * 0.7, 56, DOC if lab == "문단" else (ERR if "겹치기" in lab else GRAY), 3, label_=lab, value=f"{chars:,}자", fs=28))
d.save("overlap_cost", o, f"매뉴얼 여섯 파일을 60자씩 겹침 없이 자르면 조각이 {CNT['60자, 겹침 없이'][0]}개이고, 15자씩 겹치면 {CNT['60자, 15자 겹치기'][0]}개예요. 겹친 글은 두 조각에 모두 들어가니까, 임베딩하고 저장할 글자도 {CNT['60자, 겹침 없이'][1]:,}자에서 {CNT['60자, 15자 겹치기'][1]:,}자로 늘어요. 겹침을 40자로 늘리면 조각이 {n40}개까지 늘어요. 매뉴얼이 작을 때는 상관없지만 문서가 수천 개면 임베딩하는 시간과 요금, 저장 공간이 함께 늘어요. 검색할 때도 같은 내용이 든 조각 둘이 나란히 나올 수 있어요. 마지막 막대는 다음 파트에서 할 문단 자르기예요. 조각이 18개로 가장 적고 겹친 글도 없어요.")

# =====================================================================================================================
# part 3: 문단으로 자르기
# =====================================================================================================================
PAR = CH[CH.index("def split_paragraphs"):CH.index('if __name__')].rstrip()
o = d.page("para_code", "3. 문단으로 자르기", "빈 줄로 문단을 나누고 첫 줄은 제목으로 써요")
c = Code(96, 200, 1728, PAR, title="chunks.py", fs=31, sid="para_code", lh=1.8)
o.append(c.html())
i_sp, i_t, i_e, i_d = c.find('split("\\n\\n")'), c.find("title ="), c.find("enumerate("), c.find("chunks.append")
o.append(c.lsp(1, i_sp))
o.append(c.mark(1, i_sp, 'text.split("\\n\\n")', DOC))
o.append(c.lsp(2, i_t))
o.append(c.tag(2, i_t, "# 배송 안내 → 배송 안내", TAGC))
o.append(c.lsp(3, i_e))
o.append(c.mark(3, i_e, "blocks[1:], start=1", TAGC))
o.append(c.lsp(4, i_d))
o.append(lspot_off(5))
o.append(caption(200 + c.h + 46, "빈 줄에는 줄바꿈 두 개(\\n\\n)가 이어져 있어요. 이 매뉴얼에는 안내가 바뀔 때마다 빈 줄이 있어요.", 5))
d.save("para_code", o, "이번에는 문단으로 잘라요. 파일을 읽어서 빈 줄, 그러니까 줄바꿈 두 개가 이어진 곳에서 나눠요. strip으로 앞뒤 공백을 지우고, 남은 글자가 없는 것은 빼요. 맨 앞은 샵으로 시작하는 제목 줄이라서 샵을 떼고 title에 담아요. 나머지 문단에는 enumerate로 1번부터 번호를 붙여서 조각 딕셔너리를 만들어요. 제목을 뺀 blocks[1:]로 반복해야 제목 한 줄만 든 조각이 생기지 않아요.", part=("p3", "문단으로 자르기"))

pr = B2[K_PAR]
o = d.page("para_out", "3. 문단으로 자르기", "문단으로 자르면 조각 18개, 끊긴 문장은 없어요")
rows = [("dim", f"== {K_PAR} ==")] + [("out", l) for l in pr]
t = Term(96, 200, 1728, rows, fs=29, title="터미널 · 마지막 부분", sid="para_out", lh=1.7)
o.append(t.html())
o.append(t.mark(1, 1, "'source': 'allergy.md'", TAGC))
o.append(t.mark(1, 1, "'title': '소재와 알레르기 안내'", TAGC))
o.append(t.mark(1, 1, "'no': 1", TAGC))
o.append(t.mark(2, 1, "'content'", DOC))
o.append(t.box(3, t.find("조각 수"), "조각 수: 18", DOC))
o.append(caption(200 + t.h + 50, "앞의 세 조각은 알레르기, 넷째는 대량 주문 안내예요. 조각 하나에 안내가 하나씩 들어 있어요.", 4))
d.save("para_out", o, "여섯 파일을 문단으로 자르고 앞의 네 조각만 출력했어요. 조각 하나가 딕셔너리 하나이고 source, title, no, content가 들어 있어요. content에는 문단 하나가 끊기지 않고 들어가요. 파일 이름 순서라서 allergy.md의 세 조각이 먼저 나오고 groups.md의 첫 조각이 이어져요. 여섯 파일에 문단이 세 개씩 있어서 조각은 모두 18개예요. 매뉴얼에는 문장이 33개 있는데, 60자씩 자르면 통째로 남는 문장이 17개이고 문단으로 자르면 33개가 모두 남아요.")


def line_col(text, idx):
    before = text[:idx]
    return before.count("\n"), len(before) - (before.rfind("\n") + 1)


o = d.page("para_view", "3. 문단으로 자르기", "shipping.md에서 두 방법이 자른 자리")
c = Code(96, 200, 1728, SHIP, title="shipping.md", lang="md", fs=25, sid="para_view", lh=2.3)
o.append(c.html())
for k, ch in enumerate(split_paragraphs(MANUAL / "shipping.md")):
    li = c.find(ch["content"][:10])
    o.append(c.band(1, li, li, DOC, 0.26))
    o.append(tag(1735, c.y(li), f"no {ch['no']}", lt(TAGC), 1, size=26, lead=False))
for k, cut in enumerate(range(60, len(SHIP), 60)):
    li, col = line_col(SHIP, cut)
    x = c.xs(li, c.lines[li][:col])
    o.append(f'<div{fade(2)}{DELAY(k * 120)} style="position:absolute;left:{x - 3:.0f}px;top:{c.ly(li) - 6:.0f}px;width:6px;height:{c.fs * c.lh + 12:.0f}px;border-radius:3px;background:{ERR}"></div>')
o.append(p(f"position:absolute;left:96px;top:{200 + c.h + 40}px;font-size:30px;font-weight:700;color:{DOC}", "파란 띠: 문단 조각 셋", fade(1)))
o.append(p(f"position:absolute;left:600px;top:{200 + c.h + 40}px;font-size:30px;font-weight:700;color:{ERR}", "빨간 막대: 60자마다 자른 자리", fade(2)))
o.append(caption(200 + c.h + 110, "빨간 막대 셋은 모두 문장 중간에 있어요. 파란 띠에는 안내가 한 가지씩 온전히 들어가요.", 3))
d.save("para_view", o, "같은 shipping.md에서 두 방법이 자른 자리를 함께 그렸어요. 파란 띠는 문단으로 자른 조각 셋이에요. 배송비와 송장 번호, 출고일, 편의점과 섬 지역 안내가 조각 하나씩이 돼요. 빨간 막대는 60자마다 자른 자리예요. 첫째 막대는 '드리는'과 '문자' 사이, 둘째는 월요일의 가운데, 셋째는 2,000원의 가운데에 있어요. 이 매뉴얼처럼 안내마다 빈 줄을 넣은 문서는 문단으로 자르면 돼요.")

# =====================================================================================================================
# part 4: 꼬리표 붙이기
# =====================================================================================================================
s1 = next(x for x in PARAS if x["source"] == "shipping.md" and x["no"] == 1)
DICT = "{\n" + "\n".join(f'    "{k}": {repr(v) if not isinstance(v, str) else chr(34) + v + chr(34)},' for k, v in s1.items()) + "\n}"
o = d.page("tags", "4. 꼬리표 붙이기", "조각마다 파일 이름, 제목, 순서를 함께 적어요")
c = Code(96, 200, 1728, DICT, title="조각 하나 (shipping.md의 첫 문단)", lang="py", fs=25, sid="tags", lh=1.85)
o.append(c.html())
for k, (key, txt, col) in enumerate((("source", "답에 출처로 적을 파일 이름", TAGC), ("title", "모델에게 함께 보낼 문서 제목", TAGC), ("no", "파일에서 몇째 문단인지", TAGC))):
    li = c.find(f'"{key}"')
    o.append(c.mark(1 + k, li, f'"{key}"', col))
    o.append(c.tag(1 + k, li, txt, col))
li = c.find('"content"')
o.append(c.mark(4, li, '"content"', DOC))
fy = 200 + c.h + 70
o.append(chip(96, fy, '"content"', DOC, rise(4), fs=34))
o.append(arrow(340, fy + 34, 440, fy + 34, VEC, 4, 4, 14))
o.append(chip(460, fy, "embed()", VEC, rise(4), fs=34))
o.append(arrow(662, fy + 34, 762, fy + 34, VEC, 4, 4, 14))
o.append(chip(782, fy, "[숫자 1,024개]", VEC, rise(4), fs=34))
o.append(chip(96, fy + 120, '"source" "title" "no"', TAGC, rise(4), fs=34))
o.append(arrow(585, fy + 154, 685, fy + 154, TAGC, 4, 4, 14))
o.append(tag(705, fy + 154, "그대로 저장 (4강에서 테이블의 열)", TAGC, 4, size=34, lead=False))
o.append(why("찾은 조각이 어느 문서의 것인지 알아야 답에 출처를 적을 수 있어요", 4))
d.save("tags", o, "조각 하나를 줄마다 나눠서 펼쳤어요. 임베딩하는 글은 content 하나예요. 나머지 세 가지는 이 글이 어디서 나왔는지 적은 정보이고, 이 과목에서는 꼬리표라고 해요. 개발 문서에는 보통 메타데이터라고 나와요. source는 파일 이름이고 답에 출처로 적어요. title은 문서 제목이에요. 문단만 읽어서는 무슨 문서인지 알기 어려울 때 모델에게 함께 보내요. no는 파일에서 몇째 문단인지 적은 번호예요. 찾은 조각의 바로 앞이나 뒤 문단을 더 가져올 때 써요. 4강에서는 꼬리표마다 데이터베이스 테이블에 열을 하나씩 만들어요.", part=("p4", "꼬리표 붙이기"))

B5 = O("147-05").split("\n\n")
o = d.page("tags_use", "4. 꼬리표 붙이기", "찾은 조각이 어느 문서의 몇째 문단인지 바로 알아요")
rows = [("you" if l.startswith("질문") else "out", l) for l in B5[0].split("\n")]
t = Term(96, 200, 1728, [("cmd", "# 문단 조각 18개에서 점수가 높은 세 개를 꼬리표와 함께 출력하기")] + rows, fs=36, title="파이썬", sid="tags_use", lh=1.7)
o.append(t.html())
i1 = t.find("refund.md")
o.append(t.mark(1, i1, "[refund.md · 환불과 교환 · 1]", TAGC))
o.append(t.mark(2, i1, "0.349", DIST))
by = 200 + t.h + 70
o.append(stack(96, by, 1728, [bubble_flow("이름을 새긴 상품은 반품할 수 없어요. (출처: refund.md, 환불과 교환 1번 문단)", who="5강에서 만들 답의 모양", color=A, order=3, fs=39)]))
d.save("tags_use", o, "각인한 것도 반품되는지 물어서 문단 조각 18개를 검색했어요. 1등은 이름을 새긴 상품을 설명하는 문단이에요. 매뉴얼에는 각인이라는 말이 없는데 뜻이 가까워서 찾았어요. 꼬리표를 보면 refund.md의 환불과 교환 문서, 1번 문단이에요. 2등은 일반 반품 기한을 적은 문단이고 점수가 0.345로 거의 같아요. 이 정보로 아래처럼 답 끝에 출처를 적으면, 답을 받은 사람이 매뉴얼에서 직접 확인할 수 있어요. 아래 말풍선은 5강에서 만들 답을 미리 적어 본 예시이고, 모델이 쓴 답은 아니에요.")

o = d.page("tags_filter", "4. 꼬리표 붙이기", "allergy.md에서만 찾으면 다른 안내가 섞이지 않아요")
rows = []
for l in B5[1].split("\n"):
    rows.append(("you" if l.startswith("질문") else ("dim" if l.startswith("==") else "out"), l))
t = Term(96, 200, 1728, [("cmd", "# 니켈 질문: 전체에서 찾기와 allergy.md에서만 찾기")] + rows, fs=36, title="파이썬", sid="tags_filter")
o.append(t.html())
o.append(t.box(1, t.find("hours.md"), t.rows[t.find("hours.md")][1].split("  ")[-1], ERR, pad=6))
o.append(t.rows_band(2, t.find("source가"), len(t.rows) - 1, TAGC, 0.20))
o.append(t.tag(2, t.find("source가"), "꼬리표로 먼저 거르기", TAGC))
o.append(caption(200 + t.h + 50, "어느 문서를 찾아야 하는지 알면 먼저 거르고 그 안에서 찾아요. 6강에서는 SQL의 WHERE로 걸러요.", 3))
d.save("tags_filter", o, "니켈이 안 들어간 상품이 있는지 물었어요. 전체에서 찾으면 1등과 2등은 알레르기 안내인데 3등에 수령 시간 안내가 나와요. 니켈과 상관없는 문단이지만, 세 개를 가져오게 했으니 그다음으로 점수가 높은 조각이 들어왔어요. source가 allergy.md인 조각만 남기고 찾으면 세 개가 모두 알레르기 안내예요. 고객이 상품 페이지의 알레르기 문의 버튼을 눌렀다면 알레르기 안내에서만 찾으면 돼요. 지금은 파이썬 리스트에서 걸렀고, 6강에서는 SQL의 WHERE로 걸러요.")

# =====================================================================================================================
# part 5: 검색 결과 비교
# =====================================================================================================================
CMP = SRC("compare.py")
CMP = CMP[CMP.index("def top1"):].rstrip()
o = d.page("cmp_code", "5. 검색 결과 비교", "질문은 같고 자르는 방법만 다른 compare.py")
c = Code(96, 200, 1728, CMP, title="compare.py", fs=22, sid="cmp_code")
o.append(c.html())
i_f, i_p, i_m = c.find("fixed += "), c.find("paragraphs += "), c.find("return max")
o.append(c.mark(1, i_f, "split_fixed(path.read_text(encoding=\"utf-8\"), SIZE, 0)", ERR))
o.append(c.mark(2, i_p, 'c["content"] for c in split_paragraphs(path)', DOC))
o.append(c.under(3, i_m, "max(scored)", DIST))
o.append(c.tag(3, i_m, "점수가 가장 높은 조각 하나", DIST))
d.save("cmp_code", o, "compare.py는 질문 하나로 두 가지 조각을 각각 검색해요. 하나는 여섯 파일을 split_fixed로 60자씩 자른 조각이고, 다른 하나는 split_paragraphs로 만든 문단 18개예요. top1 함수가 조각과 질문을 임베딩하고, 2강에서 만든 cosine으로 점수를 계산한 다음, max로 점수가 가장 높은 조각 하나를 골라요. max는 튜플의 첫 값부터 비교하니까 점수가 기준이 돼요. 자르는 방법 말고는 모두 같으니, 결과가 다르다면 자르는 방법 때문이에요. 글자 수는 파일 위쪽의 SIZE에 60으로 적혀 있어요. 이 숫자를 바꾸면 6파트의 표를 직접 만들어 볼 수 있어요.", part=("p5", "검색 결과 비교"))

o = d.page("cmp_out", "5. 검색 결과 비교", "같은 자리를 찾았지만 60자 조각은 문장이 끊겨 있어요")
rows = [("cmd", "uv run src/compare.py")] + [("you" if l.startswith("질문") else "out", l) for l in O("147-01").split("\n")]
t = Term(96, 200, 1728, rows, fs=33, title="터미널", sid="cmp_out", lh=2.0)
o.append(t.html())
o.append(t.mark(1, t.find("60자 조각"), "(0.325)", DIST))
o.append(t.box(1, t.find("보내 드리는"), "보내 드리는", ERR))
o.append(t.box(2, t.find("# 배송"), "# 배송 안내", ERR))
o.append(t.mark(3, t.find("문단 조각"), "(0.336)", DIST))
o.append(t.mark(3, t.find("적혀 있어요"), "적혀 있어요", DOC))
o.append(caption(200 + t.h + 50, "점수는 0.325와 0.336으로 비슷해요. 답이 들어 있는 조각은 문단 쪽이에요.", 4))
d.save("cmp_out", o, "두 방법 모두 shipping.md의 첫 부분을 1등으로 찾았어요. 점수도 0.325와 0.336으로 거의 같아요. 그런데 60자 조각에는 제목 줄이 들어 있고, 문장이 '보내 드리는'에서 끊겼어요. 문단 조각에는 문자 아래쪽에 적혀 있다는 내용까지 모두 들어 있어요. 점수만 봐서는 이 차이를 알 수 없어요. RAG에서는 찾은 조각을 모델에게 보내니까, 다음 장에서 두 조각을 실제로 보내 볼게요.")

B6 = O("147-06").split("\n\n")
o = d.page("cmp_answer", "5. 검색 결과 비교", "끊긴 조각을 받은 모델은 모른다고 답해요")
items = []
for k, blk in enumerate(B6):
    head, ans = blk.split("\n", 1)
    items.append(bubble_flow(ans.replace("답: ", "", 1), who=head.strip("= ").strip(), color=ERR if k == 0 else A, order=1 + k, fs=48))
items.append(para("검색에서 맞는 문서를 찾아도, 모델에게 보낸 문장이 끊겨 있으면 답을 얻지 못해요.", 3, size=34))
o.append(stack(96, 220, 1728, items, 60))
d.save("cmp_answer", o, "앞 장에서 찾은 두 조각을 각각 프롬프트에 넣고, 자료에 없으면 모른다고 답하라고 지시한 다음 송장 번호를 어디서 보는지 물었어요. 위는 60자 조각을 받은 답이에요. 출고할 때 보내 준다는 말까지만 있어서 어디서 보는지는 모른다고 답했어요. 지시대로 답했지만 고객은 원하는 정보를 얻지 못했어요. 아래는 문단 조각을 받은 답이고, 문자 아래쪽에 적혀 있다고 정확하게 안내했어요. 질문과 지시는 같고 넣은 조각만 달라요. 대화 모델은 qwen3:4b-instruct-2507-q4_K_M이고 temperature는 0, seed는 7이에요.")

# =====================================================================================================================
# part 6: 크기 정하기
# =====================================================================================================================
B4 = O("147-04").split("\n")[1:]
HAS = ["없음", "없음", "있음 (중간에)", "없음 (다른 문서)", "있음"]
rows_ = []
for l, has in zip(B4, HAS):
    head, rest = l.split(": ", 1)
    n = rest.split("조각 ")[1].split("개")[0]
    sc = rest.split("(")[1].split(")")[0]
    piece = rest.split(") ", 1)[1].strip("'").replace("\\n\\n", " / ").replace("\\n", " ").strip()
    assert ("문자 아래쪽" in piece) == has.startswith("있음"), l
    if len(piece) > 30:  # where the piece ends is the point: its first words and its last three
        first = piece.split(" / ")[0] if piece.startswith("# ") else " ".join(piece.split()[:2])
        long, short = (first + " … " + " ".join(piece.split()[-k:]) for k in (4, 3))
        piece = long if sw(long, 28) < 780 else short
    rows_.append([e(head), n, sc, e(piece), has])
o = d.page("size_table", "6. 조각 크기 정하기", "점수가 가장 높은 20자 조각에는 답이 없어요")
cols = {(0, 2): DIST, (0, 4): ERR, (1, 4): ERR, (3, 4): ERR, (2, 4): DOC, (4, 4): DOC, (4, 0): DOC}
o.append(table(96, 210, 1728, [("자르는 방법", 220), ("조각 수", 160), ("1등 점수", 190), ("1등 조각의 처음과 끝", 838), ("조각에 든 답", 320)], rows_, fs=28, rowh=108, colors=cols, mono_cols=(2,), attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 108) + 40, "점수는 질문과 얼마나 비슷한지만 나타내요. 답이 들어 있는지는 1등 조각을 읽어 봐야 해요.", 2))
d.save("size_table", o, "글자 수를 20자부터 300자까지 바꾸면서 같은 질문으로 1등 조각을 찾았어요. 점수는 20자 조각이 0.614로 가장 높아요. 짧은 조각에 송장 번호 이야기만 있으니 질문과 비슷하게 나온 거예요. 하지만 '보내 드리는'에서 끝나서 답은 없어요. 120자 조각에는 답이 있지만 출고일 안내가 섞여서 점수가 0.289로 내려갔어요. 300자로 자르면 여섯 파일이 모두 300자보다 짧아서 파일 하나가 조각 하나가 되고, 처음에 본 것처럼 운영 시간 안내가 1등이 돼요. 크기는 점수로만 고르지 말고, 1등 조각을 직접 읽어 보면서 안내 한 가지가 온전히 들어가는 크기로 정하세요.", part=("p6", "조각 크기 정하기"))

o = d.page("traps", "6. 조각 크기 정하기", "표, 목록, PDF는 자르기 전에 모양부터 확인해요")
rows_ = [["표", "행 중간에서 잘리면 열 이름과 값이 떨어져요", "행마다 표의 머리글도 함께 넣기"],
         ["번호 목록", "1, 2, 3단계가 여러 조각으로 흩어져요", "목록 전체를 한 조각에 담기"],
         ["PDF, 스캔 문서", "글자를 꺼낼 때 줄의 순서가 뒤섞여요", "꺼낸 글을 먼저 읽어 보고 자르기"],
         ["제목 줄", "제목 한 줄만 든 조각이 생겨요", "제목을 뺀 blocks[1:]로 조각 만들기"]]
o.append(table(96, 210, 1728, [("문서에 든 것", 300), ("그대로 자르면", 680), ("자르는 방법", 748)], rows_, fs=30, rowh=135, colors={(i, 1): ERR for i in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 135) + 40, "회사 문서는 자르기 전에 먼저 열어서, 표나 목록이 섞여 있는지 확인해요.", 2))
d.save("traps", o, "오늘 쓴 매뉴얼은 짧은 문단뿐이라 빈 줄로 나누면 됐어요. 회사 문서에는 다른 모양도 섞여 있어요. 표를 행 중간에서 자르면 숫자만 남아서, 가격인지 수량인지 알 수 없어요. 그래서 행마다 머리글도 함께 넣어요. 순서가 있는 목록은 나누지 않고 한 조각에 담아요. PDF는 글자를 꺼내는 단계에서 줄 순서가 뒤섞이기도 해서, 꺼낸 글을 먼저 읽어 봐야 해요. PDF에서 글자를 꺼내는 방법은 이 과목에서 다루지 않아요.")

# =====================================================================================================================
# part 7: 문서마다 다른 단위
# =====================================================================================================================
o = d.page("x_units", "7. 문서마다 다른 단위", "내용 한 가지가 온전히 들어가는 단위로 잘라요")
rows_ = [["사내 규정", "조항 하나 (예: 제12조 연차)", "source, 장 제목, 조항 번호"], ["회의록", "안건 하나", "회의 날짜, 안건 제목"],
         ["상품 설명", "항목 하나 (예: 종이 두께)", "상품 이름, 항목 이름"], ["우리 문구 매뉴얼", "문단 하나", "source, title, no"]]
o.append(table(96, 210, 1728, [("문서", 360), ("조각 하나", 640), ("꼬리표", 728)], rows_, fs=32, rowh=135, colors={(3, 1): DOC, (3, 2): TAGC}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 135) + 40, "자르는 방법을 바꾸면 모든 문서를 다시 나눠 임베딩하고, 같은 질문들로 바꾸기 전과 비교해요.", 2))
d.save("x_units", o, "다른 문서도 내용 한 가지가 온전히 들어가게 잘라요. 사내 규정은 조항마다 다루는 내용이 하나라서 조항으로 자르고, 장 제목과 조항 번호를 꼬리표로 붙여요. 회의록은 안건마다, 상품 설명은 크기나 종이 두께 같은 항목마다 잘라요. 상담 녹취록처럼 나눌 단위가 없는 긴 글은 글자 수로 자르고 겹침을 둬요. 서비스에서 자르는 방법을 바꿀 때는 문서를 모두 다시 나눠서 임베딩해야 해요. 그때 고친 문서만 새 방법으로 나누면 두 가지 크기의 조각이 섞여요. 바꾼 뒤에는 실제 문의에서 모은 질문들로 바꾸기 전과 결과를 비교해요. 비교하는 방법은 7강에서 배워요.", part=("p7", "문서마다 다른 단위"))

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["split_fixed()가 끝나지 않아요", "overlap이 size와 같거나 더 커서 start가 늘지 않아요", "overlap을 size보다 작게 정하기"],
           ["제목 한 줄만 든 조각이 생겨요", "제목 줄까지 문단으로 세었어요", "제목을 뺀 blocks[1:]로 조각 만들기"],
           ["찾은 조각에서 답이 잘려 있어요", "글자 수로 잘라서 문장이 끊겼어요", "문단으로 자르거나 겹침을 문장 길이만큼 늘리기"],
           ["상관없는 문서의 조각이 섞여요", "모든 문서에서 점수 순서대로 가져왔어요", "source로 먼저 거르고 찾기"]],
          "오늘 나온 문제를 모았어요. 네 가지 모두 오류 메시지가 나오지 않아요. 그래서 문서를 자른 다음에는 조각 수를 확인하고, 앞의 몇 개를 repr로 출력해서 읽어 봐야 해요.", fs=28, rowh=150)
d.recap([("문단 구분이 없는 긴 글", "split_fixed()", "split_fixed(text, 60, 15)", ERR),
         ("안내마다 빈 줄이 있는 문서", "split_paragraphs()", 'text.split("\\n\\n")', DOC),
         ("답에 출처를 적을 때", "source, title, no", '{"source": path.name, "no": i}', TAGC),
         ("한 문서 안에서만 찾을 때", "꼬리표로 거르기", 'c["source"] == "allergy.md"', TAGC),
         ("자른 결과를 확인할 때", "조각 수, repr()", 'print(len(chunks)); print(repr(p))', GRAY)],
        "RAG 4강에서는 조각 18개와 벡터를 PostgreSQL에 저장하고, 가까운 조각을 SQL로 찾아요.",
        "오늘 쓴 방법을 상황별로 모았어요. 문단 구분이 없는 긴 글은 글자 수로 자르고 겹침을 둬요. 안내마다 빈 줄이 있는 문서는 문단으로 자르고요. 조각에 source, title, no를 붙여 두면 답에 출처를 적을 수 있고, 한 문서 안에서만 찾을 수도 있어요. 자른 뒤에는 조각을 읽으면서 끊긴 문장이 없는지 확인해요. 지금은 프로그램을 실행할 때마다 조각을 모두 다시 임베딩하는데, 다음 강의에서는 한 번 만든 벡터를 데이터베이스에 저장해요.")
d.cheatsheet("문서 나누기",
             ("코드", DOC, [("split_fixed(t, 60, 0)", "60자씩, 겹침 없이"), ("split_fixed(t, 60, 15)", "60자씩, 15자 겹치기"), ('split("\\n\\n")', "빈 줄로 문단 나누기"),
                          ("blocks[1:]", "제목 줄을 뺀 문단"), ("enumerate(…, start=1)", "1번부터 번호 붙이기"), ("repr(piece)", "끊긴 자리와 \\n까지 출력하기")]),
             ("용어", TAGC, [("조각 (청크)", "검색하기 좋은 크기로 나눈 글"), ("겹침 (overlap)", "앞 조각의 끝을 다음 조각에도 넣기"), ("꼬리표 (메타데이터)", "source, title, no"),
                           ("너무 작은 조각", "점수가 높아도 답이 빠져요"), ("너무 큰 조각", "여러 내용이 섞여요"), ("알맞은 조각", "내용 한 가지가 온전히 들어가요")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 오늘 나온 용어예요. 문단으로 자른 조각 18개는 다음 강의부터 계속 써요. 4강에서 chunks.py를 새 파일로 바꾸니, 글자 수로 자르는 실습은 그 전에 마쳐 두세요.", kw=(330, 290))

PARTS = [("Lightbulb", Q, "들어가기", "whole", "mixed"), ("Code", ERR, "글자 수로 자르기", "fixed_code", "overlap_cost"), ("Book", DOC, "문단으로 자르기", "para_code", "para_view"),
         ("Key", TAGC, "꼬리표 붙이기", "tags", "tags_filter"), ("Search", DIST, "검색 결과 비교", "cmp_code", "cmp_answer"), ("Warning", ERR, "조각 크기 정하기", "size_table", "traps"),
         ("Star", A, "문서마다 다른 단위", "x_units", "x_units")]
WANT = ["cover", "toc", "whole", "mixed", "fixed_code", "fixed_out", "fixed_overlap", "overlap_cost", "para_code", "para_out", "para_view",
        "tags", "tags_use", "tags_filter", "cmp_code", "cmp_out", "cmp_answer", "size_table", "traps", "x_units", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 파일 하나를 벡터 하나로 만들면 어떤 문제가 생기는지 봐요. 2파트에서는 글자 수로 자르고, 3파트에서는 문단으로 잘라요. 4파트에서는 조각에 파일 이름과 제목을 붙여요. 5파트에서는 두 방법으로 찾은 조각을 모델에게 보내서 답을 비교해요. 6파트에서는 조각 크기를 바꿔 보고, 표나 PDF는 자르기 전에 무엇을 확인하는지 봐요. 마지막으로 회사의 다른 문서는 어떤 단위로 자를지 정해요.")
