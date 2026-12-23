"""Generates every slide of "문서 나누기" (RAG 3강) and slides/deck.json.

Story: one vector for a whole file scores the wifi question at 0.338, the wifi paragraph alone at 0.490. Part 1 shows
that and why (three topics in one vector). Part 2 cuts by character count: split_fixed(), "영수증 아" | "래쪽에", a
15-character overlap that keeps the sentence whole, and what overlap costs. Part 3 cuts by paragraph: split_paragraphs(),
18 chunks, and the two cuts drawn on the same seats.md. Part 4 is the tags (source, title, no): reading where a found
chunk came from and keeping only allergy.md. Part 5 runs compare.py and pastes each first chunk into the chat model.
Part 6 tries sizes 20 to 300 and the shapes to look at before cutting (tables, lists, PDF). Part 7 is the unit to cut by at work.

Every terminal line is real: tools/gen_responses.py (README answer, 147-01) and tools/gen_slides_extra.py
(147-02..06; 147-07 is not used) ran Ollama 0.40.25 with qwen3-embedding:0.6b and qwen3:4b-instruct-2507-q4_K_M (temperature 0, seed 7)
and Python 3.13. The chunk counts on the overlap slide and the cut positions on the seats.md slide are computed here
with src/chunks.py's own split_fixed() and split_paragraphs() (no model).

Colors, one a role in all four RAG decks (145~148): the question orange, the manual and a found chunk blue, the model's
answer teal, distance and similarity purple, made-up answers, errors and broken cuts red, token counts slate, vectors
magenta, the database and the chunk tags that become its columns green.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the code or one figure (seats.md with its cut marks)
2. terms sit on the thing as leader tags and pen marks, not in cards (the four tag keys carry their own labels)
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above)
5. a comparison changes one thing: the same seats.md cut two ways, the same question on two chunk sets, sizes 20 to 300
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
RUNN = " 출력은 Ollama 0.40.25와 qwen3-embedding:0.6b로 실제로 받은 결과예요. 모델 파일에 따라 점수의 끝자리는 조금 달라요."
PYRUN = " 출력은 Python 3.13에서 실제로 실행한 결과예요. 모델을 부르지 않아서 누가 돌려도 같아요."
SRC = lambda f: open(os.path.join(HERE, "..", "src", f), encoding="utf-8").read().rstrip()  # noqa: E731
SEATS = (MANUAL / "seats.md").read_text(encoding="utf-8")
FILES = sorted(MANUAL.glob("*.md"))
PARAS = [c for f in FILES for c in split_paragraphs(f)]
QW = "와이파이 비밀번호는 어디서 봐요?"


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
segs = [(0, 60), (60, 120), (120, 180), (180, len(SEATS))]
x0, wpx = 1120, 600
scale = wpx / len(SEATS)
art.append(p(f"position:absolute;left:{x0}px;top:335px;font-family:{MONO};font-size:26px;font-weight:700;color:#8FB3FF", "seats.md", fade(1)))
for k, (a, b) in enumerate(segs):
    art.append(f'<div{rise(1)}{DELAY(k * 70)} style="position:absolute;left:{x0 + a * scale + 3:.0f}px;top:395px;width:{(b - a) * scale - 6:.0f}px;height:70px;border-radius:8px;background:#3A4358;border:3px solid #FF8A80"></div>')
art.append(p(f"position:absolute;left:{x0}px;top:480px;font-size:26px;font-weight:700;color:#FF8A80", "60자씩: \"영수증 아\" | \"래쪽에\"", fade(1)))
pos = 0
for k, blk in enumerate(SEATS.split("\n\n")[1:]):
    a = SEATS.index(blk)
    b = a + len(blk)
    art.append(f'<div{rise(2)}{DELAY(k * 90)} style="position:absolute;left:{x0 + a * scale + 3:.0f}px;top:605px;width:{(b - a) * scale - 6:.0f}px;height:70px;border-radius:8px;background:#3A4358;border:3px solid #8FB3FF"></div>')
art.append(p(f"position:absolute;left:{x0}px;top:690px;font-size:26px;font-weight:700;color:#8FB3FF", "문단으로: 하나에 주제 하나", fade(2)))
d.cover(["문서를 어디서", "자를까요"], ["글자 수로 자르면 문장이 끊기고,", "문단으로 자르면 뜻이 남아요"], art,
        "RAG 3강이에요. 오른쪽은 매뉴얼 seats.md 한 파일을 두 방법으로 자른 그림이에요. 위는 60자마다 자른 것이라 영수증 아래쪽이라는 말이 두 조각으로 갈라져요. 아래는 빈 줄 기준 문단으로 자른 것이라 조각마다 주제가 하나예요. 오늘은 문서를 어떤 조각으로 나눌지에 따라 찾는 결과와 답이 어떻게 달라지는지 직접 비교해요. 그리고 조각마다 어디서 왔는지 꼬리표를 붙여요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
B3 = O("147-03").split("\n")
o = d.page("whole", "1. 들어가기", "파일 하나를 벡터 하나로 만들면 점수가 흐려져요")
rows = [("you" if l.startswith("질문") else ("dim" if l.startswith("==") else "out"), l) for l in B3]
t = Term(96, 200, 1728, rows, fs=32, title="파이썬", sid="whole")
o.append(t.html())
o.append(t.mark(1, t.find("seats.md"), "0.338  seats.md", DIST))
o.append(t.tag(1, t.find("seats.md"), "와이파이, 노트북, 반려동물이 한 벡터에", DIST))
o.append(t.mark(2, t.find("0.490"), "0.490  seats.md 1", DOC))
o.append(t.tag(2, t.find("0.490"), "와이파이 문단만", DOC))
o.append(caption(200 + t.h + 46, "같은 글이 들어 있는데, 다른 주제와 섞이면 점수가 0.338로 떨어져요.", 3))
d.save("whole", o, "2강에서는 문장 여섯 개를 손으로 골라 임베딩했어요. 진짜 매뉴얼을 쓰려면 먼저 무엇을 벡터 하나로 만들지 정해야 해요. 가장 쉬운 건 파일 하나에 벡터 하나예요. 와이파이 비밀번호를 물으면 seats.md가 1등이긴 한데 점수가 0.338이에요. 같은 seats.md를 문단 셋으로 나눠 따로 임베딩하면 와이파이 문단이 0.490이에요. 같은 글이 들어 있는데 점수가 이만큼 차이 나요." + RUNN, part=("p1", "들어가기"))

o = d.page("mixed", "1. 들어가기", "한 벡터에 와이파이, 노트북, 반려동물이 섞여요")
c = Code(96, 200, 1240, SEATS, title="seats.md", lang="md", fs=21, sid="mixed", lh=1.8)
o.append(c.html())
for k, needle in enumerate(("와이파이", "노트북", "반려동물")):
    o.append(c.mark(1, c.find(needle), needle, DOC))
cy = 200 + c.h / 2
o.append(arrow(1350, cy - 40, 1420, cy - 40, VEC, 1, 5, 16))
o.append(chip(1432, cy - 70, "[벡터 1개]", VEC, rise(1), fs=34))
o.append(tag(1432, cy + 36, "세 주제의 평균 같은 방향", VEC, 1, size=30, lead=False))
for k, lab in enumerate(("와이파이 문단", "노트북 문단", "반려동물 문단")):
    yy = 200 + c.h + 70 + k * 100
    o.append(chip(96, yy, lab, DOC, rise(2) + DELAY(k * 90), fs=34, mono=False))
    o.append(arrow(370, yy + 34, 480, yy + 34, VEC, 2, 4, 14))
    o.append(chip(500, yy, "[벡터]", VEC, rise(2) + DELAY(k * 90), fs=34))
o.append(tag(720, 200 + c.h + 70 + 100 + 34, "조각마다 벡터 하나, 주제마다 방향 하나", VEC, 3, size=34, lead=False))
d.save("mixed", o, "왜 점수가 떨어지는지 그림으로 봐요. seats.md에는 와이파이, 노트북 작업, 반려동물이라는 주제 세 개가 들어 있어요. 파일 전체를 벡터 하나로 만들면 그 벡터는 세 주제를 다 조금씩 닮은 방향을 가리켜요. 그래서 와이파이만 묻는 질문과는 방향이 덜 맞아요. 문서를 작은 조각으로 나눠 조각마다 벡터를 만들면, 와이파이 조각은 와이파이 쪽을 똑바로 가리켜요. 이 조각을 청크라고도 불러요. 오늘은 어디서 자를지, 조각에 무엇을 붙일지를 봐요. 오른쪽 벡터 그림은 설명하려고 그린 그림이에요.")

# =====================================================================================================================
# part 2: 글자 수로 자르기
# =====================================================================================================================
CH = SRC("chunks.py")
FIX = CH[CH.index("def split_fixed"):CH.index("def split_paragraphs")].rstrip()
o = d.page("fixed_code", "2. 글자 수로 자르기", "split_fixed()는 size글자씩 자르고 overlap만큼 뒤로 물러나요")
c = Code(96, 200, 1728, FIX, title="chunks.py", fs=42, sid="fixed_code", lh=1.7)
o.append(c.html())
i_w, i_a, i_s = c.find("while"), c.find("pieces.append"), c.find("start +=")
o.append(c.lsp(1, i_w))
o.append(c.tag(1, i_w, "글 끝까지 되풀이", DOC))
o.append(c.lsp(2, i_a))
o.append(c.tag(2, i_a, "슬라이싱으로 size글자", DOC))
o.append(c.lsp(3, i_s))
o.append(c.tag(3, i_s, "다음 시작 자리", DOC))
o.append(lspot_off(4))
o.append(why("문서 모양을 몰라도 어떤 글이든 같은 크기로 자를 수 있어요", 4))
d.save("fixed_code", o, "먼저 가장 단순한 방법, 글자 수로 자르기예요. start를 0에서 시작해서 text[start:start + size]로 size글자를 잘라 담아요. 파이썬 프로그래밍 2강의 슬라이싱이에요. 그다음 start를 size에서 overlap을 뺀 만큼 옮겨요. overlap이 0이면 딱 붙여서, 15면 앞 조각의 끝 15글자를 다음 조각이 다시 가져가요. while은 start가 글 길이를 넘으면 멈춰요. 문서 모양을 몰라도 되니 PDF에서 꺼낸 글처럼 문단이 없는 글에도 쓸 수 있어요.", part=("p2", "글자 수로 자르기"))

o = d.page("fixed_out", "2. 글자 수로 자르기", "60자씩 자르면 \"영수증 아\"에서 문장이 끊겨요")
rows = [("cmd", "uv run src/chunks.py"), ("dim", f"== {K_FIX} ==")] + [("out", l) for l in B2[K_FIX]]
t = Term(96, 200, 1728, rows, fs=fit_fs(rows, 1728, 32), title="터미널 · 앞부분", sid="fixed_out")
o.append(t.html())
o.append(t.box(1, 2, "영수증 아'", ERR))
o.append(t.box(1, 3, "'래쪽에", ERR))
o.append(t.box(2, 3, "자'", ERR))
o.append(t.box(2, 4, "'리가", ERR))
o.append(t.box(3, 4, "1층'", ERR))
o.append(t.box(3, 5, "' 어디든", ERR))
p0, p1_ = split_fixed(SEATS, 60, 0)[:2]
zy = 200 + t.h + 80
zl, zr = "…" + p0[-11:], p1_.split("\n")[0] + " …"
o.append(p(f"position:absolute;left:96px;top:{zy}px;font-family:{MONO};font-size:52px;font-weight:700;color:{DOC};white-space:pre", e(zl), rise(4)))
zx = 96 + tw(zl, 52) + 30
o.append(f'<div{rise(4)} style="position:absolute;left:{zx:.0f}px;top:{zy - 10}px;width:8px;height:96px;border-radius:4px;background:{ERR}"></div>')
o.append(p(f"position:absolute;left:{zx + 38:.0f}px;top:{zy}px;font-family:{MONO};font-size:52px;font-weight:700;color:{DOC};white-space:pre", e(zr), rise(4)))
o.append(tag(zx - 140, zy + 140, "1번 조각 끝 | 2번 조각 시작", ERR, 4, lead=False))
o.append(caption(zy + 210, "자른 자리가 문장과 상관없어서, 1번 조각만 찾으면 비밀번호가 어디 있는지 알 수 없어요.", 4))
d.save("fixed_out", o, "seats.md를 60자씩 겹침 없이 자른 결과예요. repr로 찍어서 줄바꿈이 \\n으로 보여요. 첫 조각은 비밀번호는 영수증 아에서 끝나고, 둘째 조각이 래쪽에 적혀 있어요로 시작해요. 둘째와 셋째 사이에서는 주말 낮에는 자, 리가 붐벼서로 낱말이 쪼개졌어요. 셋째와 넷째 사이에서는 1층, 어디든이 갈라졌어요. 글자 수만 보고 자르니까 문장이 어디서 끝나는지 상관하지 않아요. 검색은 조각 단위로 하니까, 첫 조각만 찾으면 비밀번호가 영수증 어디에 있는지 끝내 알 수 없어요." + PYRUN)

ov = B2[K_OVL]
o = d.page("fixed_overlap", "2. 글자 수로 자르기", "15자 겹치면 끊긴 낱말은 이어지지만 문장은 여전히 끊겨요")
rows = [("dim", f"== {K_OVL} ==")] + [("out", l) for l in ov]
t = Term(96, 200, 1728, rows, fs=32, title="터미널 · 이어서", sid="fixed_overlap")
o.append(t.html())
p1, p2 = split_fixed(SEATS, 60, 15)[:2]
o1 = p1[-15:]
o2 = p2[-15:]
o.append(t.mark(1, 1, o1, DIST))
o.append(t.mark(1, 2, o1, DIST))
o.append(t.box(2, 2, "영수증 아래쪽에", LT[A], width=4))
o.append(t.mark(3, 2, o2, DIST, alpha=0.25))
o.append(t.mark(3, 3, o2, DIST, alpha=0.25))
zy = 200 + t.h + 80
r1, r2 = "…" + p1[-26:], p2.split("\n")[0] + " …"
x1 = 96 + tw("…" + p1[-26:-15], 50)
o.append(p(f"position:absolute;left:96px;top:{zy}px;font-family:{MONO};font-size:50px;font-weight:700;color:{DOC};white-space:pre", e(r1), rise(4)))
o.append(p(f"position:absolute;left:{x1:.0f}px;top:{zy + 100}px;font-family:{MONO};font-size:50px;font-weight:700;color:{DOC};white-space:pre", e(r2), rise(4)))
o.append(tint(4, x1 - 6, zy - 4, tw(o1, 50) + 12, 178, DIST, 0.22, 10))
o.append(tag(x1, zy + 215, "겹친 15자는 두 조각에 다 들어가요", DIST, 4, lead=False))
o.append(caption(zy + 285, '둘째 조각에 "와이파이 이름은 우리"가 없어요. 문장 전체가 남으려면 겹침이 문장 길이만큼 필요해요.', 4))
d.save("fixed_overlap", o, "15자를 겹치면 끊긴 낱말은 이어지지만 문장 전체가 남지는 않아요. 첫 조각의 끝 15자, 카페, 비밀번호는 영수증 아가 둘째 조각의 앞에 다시 들어가요. 그래서 영수증 아와 래쪽에로 갈라졌던 자리가 둘째 조각에서는 영수증 아래쪽에로 이어져요. 하지만 둘째 조각은 카페부터 시작해서 와이파이 이름은 우리가 빠졌어요. 노트북 문장도 둘째 조각에서는 하실에서 끊기고, 셋째 조각에는 뒷부분만 있어요. 와이파이 문장은 37자예요. 어디서 잘려도 이 문장이 통째로 남게 하려면 겹침도 37자쯤 필요해요. 출력은 앞 세 조각만 찍었어요." + PYRUN)

cnt = {"60자, 겹침 없이": (sum(len(split_fixed(f.read_text(encoding="utf-8"), 60, 0)) for f in FILES), sum(len(x) for f in FILES for x in split_fixed(f.read_text(encoding="utf-8"), 60, 0))),
       "60자, 15자 겹치기": (sum(len(split_fixed(f.read_text(encoding="utf-8"), 60, 15)) for f in FILES), sum(len(x) for f in FILES for x in split_fixed(f.read_text(encoding="utf-8"), 60, 15))),
       "문단": (len(PARAS), sum(len(c["content"]) for c in PARAS))}
o = d.page("overlap_cost", "2. 글자 수로 자르기", "겹치면 조각 수와 저장할 글자가 늘어요")
o.append(p(f"position:absolute;left:96px;top:215px;font-size:28px;font-weight:700;color:{SUB}", "매뉴얼 여섯 파일을 자른 조각 수", fade(1)))
for k, (lab, (n, chars)) in enumerate(cnt.items()):
    y = 290 + k * 110
    o.append(bar(560, y, n * 40, 70, DOC if lab == "문단" else (ERR if "겹치기" in lab else GRAY), 1 + (k == 1), label_=lab, value=f"{n}개", fs=32))
o.append(p(f"position:absolute;left:96px;top:{290 + 3 * 110 + 40}px;font-size:28px;font-weight:700;color:{SUB}", "임베딩하고 저장할 글자 수", fade(3)))
for k, (lab, (n, chars)) in enumerate(cnt.items()):
    y = 290 + 3 * 110 + 110 + k * 90
    o.append(bar(560, y, chars * 0.8, 56, DOC if lab == "문단" else (ERR if "겹치기" in lab else GRAY), 3, label_=lab, value=f"{chars:,}자", fs=28))
d.save("overlap_cost", o, f"겹치기에는 값이 있어요. 매뉴얼 여섯 파일을 60자씩 겹침 없이 자르면 조각이 {cnt['60자, 겹침 없이'][0]}개, 15자씩 겹치면 {cnt['60자, 15자 겹치기'][0]}개예요. 같은 글을 두 번씩 넣으니 임베딩하고 저장할 글자도 {cnt['60자, 겹침 없이'][1]:,}자에서 {cnt['60자, 15자 겹치기'][1]:,}자로 늘어요. 우리 매뉴얼은 작아서 괜찮지만, 문서가 수천 개면 임베딩 시간과 저장 공간이 그만큼 늘어요. 겹침을 40자로 늘리면 조각은 55개까지 늘어요. 그리고 겹친 글이 두 조각에 다 들어가니 찾을 때 비슷한 조각 둘이 함께 올라올 수 있어요. 비교를 위해 다음 파트의 문단 자르기도 같이 그렸어요. 숫자는 chunks.py의 함수로 직접 센 값이에요.")

# =====================================================================================================================
# part 3: 문단으로 자르기
# =====================================================================================================================
PAR = CH[CH.index("def split_paragraphs"):CH.index('if __name__')].rstrip()
o = d.page("para_code", "3. 문단으로 자르기", "빈 줄로 문단을 나누고, 첫 줄은 제목으로 꺼내요")
c = Code(96, 200, 1728, PAR, title="chunks.py", fs=31, sid="para_code", lh=1.8)
o.append(c.html())
i_sp, i_t, i_e, i_d = c.find('split("\\n\\n")'), c.find("title ="), c.find("enumerate("), c.find("chunks.append")
o.append(c.lsp(1, i_sp))
o.append(c.mark(1, i_sp, 'text.split("\\n\\n")', DOC))
o.append(c.lsp(2, i_t))
o.append(c.tag(2, i_t, "# 자리와 편의 시설 → 자리와 편의 시설", TAGC))
o.append(c.lsp(3, i_e))
o.append(c.mark(3, i_e, "blocks[1:], start=1", TAGC))
o.append(c.lsp(4, i_d))
o.append(lspot_off(5))
o.append(caption(200 + c.h + 46, "줄바꿈 두 개(\\n\\n), 곧 빈 줄이 문단의 경계예요. 마크다운 매뉴얼은 사람이 이미 주제마다 빈 줄을 넣어 뒀어요.", 5))
d.save("para_code", o, "두 번째 방법은 문단으로 자르기예요. 파일을 읽고 빈 줄, 곧 줄바꿈 두 개로 나눠요. strip으로 앞뒤 공백을 지우고, 빈 덩어리는 빼요. 첫 덩어리는 샵으로 시작하는 제목 줄이라 샵을 떼서 title로 꺼내요. 나머지 덩어리를 enumerate로 1번부터 세면서 조각 딕셔너리를 만들어요. blocks[1:]로 제목 뒤부터 세지 않으면 제목 한 줄만 든 조각이 생겨요. 매뉴얼을 쓴 사람이 이미 주제마다 빈 줄을 넣어 뒀으니 그 자리를 그대로 쓰는 거예요.", part=("p3", "문단으로 자르기"))

pr = B2[K_PAR]
o = d.page("para_out", "3. 문단으로 자르기", "문단으로 자르면 조각 18개, 하나에 주제 하나예요")
rows = [("dim", f"== {K_PAR} ==")] + [("out", l) for l in pr]
t = Term(96, 200, 1728, rows, fs=30, title="터미널 · 마지막 부분", sid="para_out", lh=1.7)
o.append(t.html())
o.append(t.mark(1, 1, "'source': 'allergy.md'", TAGC))
o.append(t.mark(1, 1, "'title': '알레르기 안내'", TAGC))
o.append(t.mark(1, 1, "'no': 1", TAGC))
o.append(t.mark(2, 1, "'content'", DOC))
o.append(t.box(3, t.find("조각 수"), "조각 수: 18", DOC))
o.append(caption(200 + t.h + 50, "문장이 하나도 안 끊겼어요. 앞 세 개는 알레르기, 넷째는 단체 주문이라 주제가 바뀌는 자리에서 조각도 바뀌어요.", 4))
d.save("para_out", o, "여섯 파일을 문단으로 자른 결과의 앞 네 개예요. 조각마다 딕셔너리이고 source, title, no, content 네 칸이 있어요. content는 문장이 끊기지 않은 문단 하나예요. 파일 이름 순서라 allergy.md가 먼저 나오고, 알레르기 조각 세 개 다음에 groups.md의 첫 조각이 와요. 조각은 모두 18개예요. 1강에서 센 문단 18개와 같아요." + PYRUN)


def line_col(text, idx):
    before = text[:idx]
    return before.count("\n"), len(before) - (before.rfind("\n") + 1)


o = d.page("para_view", "3. 문단으로 자르기", "같은 seats.md를 두 방법으로 자른 자리예요")
c = Code(96, 200, 1728, SEATS, title="seats.md", lang="md", fs=28, sid="para_view", lh=2.1)
o.append(c.html())
for k, ch in enumerate(split_paragraphs(MANUAL / "seats.md")):
    li = c.find(ch["content"][:10])
    o.append(c.band(1, li, li, DOC, 0.26))
    o.append(tag(1700, c.y(li), f"no {ch['no']}", lt(TAGC), 1, size=26))
for k, cut in enumerate(range(60, len(SEATS), 60)):
    li, col = line_col(SEATS, cut)
    x = c.xs(li, c.lines[li][:col])
    o.append(f'<div{fade(2)}{DELAY(k * 120)} style="position:absolute;left:{x - 3:.0f}px;top:{c.ly(li) - 6:.0f}px;width:6px;height:{c.fs * c.lh + 12:.0f}px;border-radius:3px;background:{ERR}"></div>')
o.append(p(f"position:absolute;left:96px;top:{200 + c.h + 40}px;font-size:30px;font-weight:700;color:{DOC}", "파란 띠: 문단 조각 셋", fade(1)))
o.append(p(f"position:absolute;left:600px;top:{200 + c.h + 40}px;font-size:30px;font-weight:700;color:{ERR}", "빨간 막대: 60자마다 자른 자리", fade(2)))
o.append(caption(200 + c.h + 110, "빨간 막대는 문장 한가운데에 떨어지고, 파란 띠는 주제 하나를 통째로 감싸요.", 3))
d.save("para_view", o, "같은 seats.md 위에 두 방법의 자른 자리를 같이 그렸어요. 파란 띠는 문단 조각 셋이에요. 와이파이, 노트북, 반려동물 문단이 하나씩 조각이 돼요. 빨간 막대는 60자마다 자른 자리예요. 첫 막대는 영수증 아와 래쪽 사이, 둘째는 자와 리가 사이, 셋째는 1층 뒤에 떨어져요. 우리 매뉴얼처럼 사람이 주제마다 빈 줄을 넣어 둔 문서라면 문단이 가장 자연스러운 조각이에요. 막대 자리는 chunks.py의 split_fixed가 실제로 자른 위치예요.")

# =====================================================================================================================
# part 4: 꼬리표 붙이기
# =====================================================================================================================
s1 = next(x for x in PARAS if x["source"] == "seats.md" and x["no"] == 1)
DICT = "{\n" + "\n".join(f'    "{k}": {repr(v) if not isinstance(v, str) else chr(34) + v + chr(34)},' for k, v in s1.items()) + "\n}"
o = d.page("tags", "4. 꼬리표 붙이기", "조각마다 파일 이름, 제목, 순서를 꼬리표로 붙여요")
c = Code(96, 200, 1728, DICT, title="조각 하나 (seats.md의 첫 문단)", lang="py", fs=28, sid="tags", lh=1.7)
o.append(c.html())
for k, (key, txt, col) in enumerate((("source", "답에 출처로 보여 줄 파일 이름", TAGC), ("title", "모델에게 같이 넘길 문서 제목", TAGC), ("no", "몇째 문단인지, 앞뒤 조각 찾기", TAGC))):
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
o.append(tag(705, fy + 154, "그대로 같이 저장 (4강에서 표의 칸)", TAGC, 4, size=34, lead=False))
o.append(why("찾은 조각이 어디서 왔는지 모르면 답에 출처를 달 수 없어요", 4))
d.save("tags", o, "문단 조각 하나를 줄을 나눠 펼쳤어요. content가 임베딩할 글이고, 나머지 세 칸이 꼬리표, 곧 메타데이터예요. source는 파일 이름이라서 답에 출처로 보여 줄 수 있어요. title은 문서 제목이에요. 문단만 떼어 놓으면 무슨 문서인지 모를 때 모델에게 같이 넘겨요. no는 파일 안에서 몇째 문단인지예요. 찾은 조각의 바로 앞뒤 문단을 더 가져오고 싶을 때 써요. 4강에서는 이 꼬리표가 데이터베이스 표의 칸이 돼요.", part=("p4", "꼬리표 붙이기"))

B5 = O("147-05").split("\n\n")
o = d.page("tags_use", "4. 꼬리표 붙이기", "꼬리표가 있으면 찾은 조각이 어디서 왔는지 말할 수 있어요")
rows = [("you" if l.startswith("질문") else "out", l) for l in B5[0].split("\n")]
t = Term(96, 200, 1728, [("cmd", "# 문단 조각 18개에서 위에서 세 개를 꼬리표와 같이 찍기")] + rows, fs=36, title="파이썬", sid="tags_use", lh=1.7)
o.append(t.html())
i1 = t.find("seats.md")  # noqa
o.append(t.mark(1, i1, "[seats.md · 자리와 편의 시설 · 3]", TAGC))
o.append(t.mark(2, i1, "0.454", DIST))
by = 200 + t.h + 70
o.append(stack(96, by, 1728, [bubble_flow("반려동물은 1층 테라스 자리에서만 함께할 수 있어요. (출처: seats.md, 자리와 편의 시설 3번 문단)", who="5강에서 만들 답의 모양", color=A, order=3, fs=39)]))
d.save("tags_use", o, "강아지랑 같이 가도 되느냐는 질문으로 문단 조각 18개를 찾았어요. 1등은 0.454로 반려동물 문단이고, 꼬리표를 보면 seats.md의 자리와 편의 시설 문서, 3번 문단이에요. 2등과 3등은 알레르기 문단인데 점수가 0.281과 0.255로 많이 낮아요. 꼬리표가 있으니 아래처럼 답 끝에 출처를 달 수 있어요. 아래 말풍선은 5강에서 만들 답의 모양을 보여 주려고 쓴 예시이고, 모델이 쓴 답은 아니에요. 손님이나 직원이 출처를 보고 매뉴얼을 직접 확인할 수 있어요." + RUNN)

o = d.page("tags_filter", "4. 꼬리표 붙이기", "source로 거르면 알레르기 문서 안에서만 찾아요")
rows = []
for l in B5[1].split("\n"):
    rows.append(("you" if l.startswith("질문") else ("dim" if l.startswith("==") else "out"), l))
t = Term(96, 200, 1728, [("cmd", "# 우유 질문: 전체에서 찾기와 allergy.md만 남기고 찾기")] + rows, fs=36, title="파이썬", sid="tags_filter")
o.append(t.html())
o.append(t.box(1, t.find("points.md"), t.rows[t.find("points.md")][1].split("  ")[-1], ERR, pad=6))
o.append(t.rows_band(2, t.find("source가"), len(t.rows) - 1, TAGC, 0.20))
o.append(t.tag(2, t.find("source가"), "꼬리표로 먼저 거르기", TAGC))
o.append(caption(200 + t.h + 50, "질문이 어느 문서 이야기인지 알 때는 꼬리표로 먼저 거르고 그 안에서 찾아요. 6강에서 SQL의 WHERE로 해요.", 3))
d.save("tags_filter", o, "우유 안 들어간 음료가 있느냐고 물었어요. 전체 조각에서 찾으면 1등은 알레르기 문단이지만, 2등에 도장 적립 문단이 0.428로 끼어들어요. 음료라는 말이 겹쳐서예요. source가 allergy.md인 조각만 남기고 찾으면 알레르기 문단 셋만 줄을 서요. 알레르기 질문 버튼을 따로 두는 앱처럼 질문의 범위를 알 때 꼬리표로 먼저 거르면 엉뚱한 조각이 끼지 않아요. 지금은 파이썬 리스트에서 걸렀고, 6강에서는 데이터베이스의 WHERE로 걸러요." + RUNN)

# =====================================================================================================================
# part 5: 검색 결과 비교
# =====================================================================================================================
CMP = SRC("compare.py")
CMP = CMP[CMP.index("def top1"):].rstrip()
o = d.page("cmp_code", "5. 검색 결과 비교", "같은 질문으로 두 조각 묶음에서 1등을 찾아요")
c = Code(96, 200, 1728, CMP, title="compare.py", fs=22, sid="cmp_code")
o.append(c.html())
i_f, i_p, i_m = c.find("fixed += "), c.find("paragraphs += "), c.find("return max")
o.append(c.mark(1, i_f, "split_fixed(path.read_text(encoding=\"utf-8\"), SIZE, 0)", ERR))
o.append(c.mark(2, i_p, 'c["content"] for c in split_paragraphs(path)', DOC))
o.append(c.under(3, i_m, "max(scored)", DIST))
o.append(c.tag(3, i_m, "점수가 가장 높은 조각 하나", DIST))
d.save("cmp_code", o, "compare.py는 같은 질문 하나로 두 조각 묶음을 각각 찾아요. 여섯 파일을 split_fixed로 60자씩 자른 묶음과, split_paragraphs로 자른 문단 18개의 content 묶음이에요. top1 함수는 조각들을 한 번에 임베딩하고, 질문도 임베딩해서, 2강의 cosine으로 점수를 매긴 뒤 max로 1등 하나를 돌려줘요. 1강의 max처럼 튜플의 첫 칸, 점수로 비교해요. 바꾼 것은 조각 묶음 하나뿐이라, 결과가 다르면 자른 방법 때문이에요. 자르는 글자 수는 파일 위쪽의 SIZE에 60으로 적어 뒀어요. 이 숫자를 바꿔 6파트의 표를 직접 만들어 볼 수 있어요.", part=("p5", "검색 결과 비교"))

o = d.page("cmp_out", "5. 검색 결과 비교", "60자 조각은 끊긴 문장을, 문단 조각은 온전한 문장을 찾아요")
rows = [("cmd", "uv run src/compare.py")] + [("you" if l.startswith("질문") else "out", l) for l in O("147-01").split("\n")]
t = Term(96, 200, 1728, rows, fs=33, title="터미널", sid="cmp_out", lh=2.0)
o.append(t.html())
o.append(t.mark(1, t.find("60자 조각"), "(0.445)", DIST))
o.append(t.box(1, t.find("2층 창가"), "영수증 아", ERR))
o.append(t.box(2, t.find("# 자리와"), "# 자리와 편의 시설", ERR))
o.append(t.mark(3, t.find("문단 조각"), "(0.490)", DIST))
o.append(t.mark(3, t.find("아래쪽", 0), "아래쪽", DOC))
o.append(caption(200 + t.h + 50, "둘 다 seats.md의 같은 자리를 찾았지만, 모델에게 넘길 글은 문단 쪽만 온전해요.", 4))
d.save("cmp_out", o, "돌려 보면 두 방법 모두 seats.md의 첫 부분을 1등으로 찾았어요. 60자 조각은 0.445이고, 제목 줄이 섞여 있고 영수증 아에서 끊겼어요. 문단 조각은 0.490으로 점수도 더 높고 문장이 온전해요. 찾기는 둘 다 성공했어요. 문제는 다음 단계예요. RAG는 찾은 조각을 그대로 모델에게 넘기니까, 조각이 끊겨 있으면 모델이 읽는 글도 끊겨 있어요. 다음 장에서 두 조각을 실제로 넘겨 봐요." + RUNN)

B6 = O("147-06").split("\n\n")
o = d.page("cmp_answer", "5. 검색 결과 비교", "끊긴 조각을 받으면 \"아래쪽\"이 빠진 답이 나와요")
items = []
for k, blk in enumerate(B6):
    head, ans = blk.split("\n", 1)
    items.append(bubble_flow(ans.replace("답: ", "", 1), who=head.strip("= ").strip(), color=ERR if k == 0 else A, order=1 + k, fs=64))
items.append(para("모델은 받은 조각만 보고 답해요. 찾기가 성공해도 조각이 끊겨 있으면 답에서 그만큼 빠져요.", 3, size=34))
o.append(stack(96, 220, 1728, items, 70))
d.save("cmp_answer", o, "앞 장에서 찾은 두 조각을 각각 context 태그에 넣고 와이파이 비밀번호가 어디 있느냐고 대화 모델에게 물었어요. 위가 60자 조각을 받았을 때, 아래가 문단 조각을 받았을 때의 답이에요. 60자 조각을 받은 모델은 영수증에 적혀 있다고만 해요. 조각이 영수증 아에서 끊겨 있으니 영수증의 어디인지는 말하지 못해요. 문단 조각을 받은 모델은 영수증 아래쪽이라고 정확히 답해요. 찾기 점수보다 넘겨준 글이 온전한지가 답을 정해요. 질문과 지시는 같고 붙인 조각만 달라요." + RUNN.replace("qwen3-embedding:0.6b로", "qwen3:4b-instruct-2507-q4_K_M으로 temperature 0, seed 7을 주고"))

# =====================================================================================================================
# part 6: 크기 정하기와 함정
# =====================================================================================================================
B4 = O("147-04").split("\n")[1:]
rows_ = []
for l in B4:
    head, rest = l.split(": ", 1)
    n = rest.split("조각 ")[1].split("개")[0]
    sc = rest.split("(")[1].split(")")[0]
    piece = rest.split(") ", 1)[1].strip("'").replace("\\n", " ").strip()
    piece = piece[:26] + "…" if len(piece) > 26 else piece
    rows_.append([e(head), n, sc, e(piece)])
o = d.page("size_table", "6. 크기 정하기와 함정", "조각이 너무 작거나 크면 점수와 쓸모가 떨어져요")
cols = {(4, 2): DIST, (4, 0): DOC, (4, 3): DOC, (0, 3): ERR, (3, 2): ERR, (3, 3): ERR}
o.append(table(96, 210, 1728, [("자르는 법", 260), ("조각 수", 200), ("1등 점수", 220), ("와이파이 질문의 1등 조각", 1048)], rows_, fs=28, rowh=108, colors=cols, mono_cols=(2,), attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 108) + 40, "20자는 답이 없는 토막이고, 300자는 파일 하나와 같아요. 이 매뉴얼에서는 문단이 0.490으로 가장 높아요.", 2))
d.save("size_table", o, "글자 수를 20자부터 300자까지 바꿔 가며 같은 와이파이 질문으로 1등 조각을 찾았어요. 20자로 자르면 조각이 55개나 되고, 1등 조각은 콘센트가 있어요, 와이파이 이까지라 답이 들어 있지 않아요. 120자는 와이파이 문단에 노트북 문단의 앞부분까지 섞였어요. 300자는 파일 하나가 통째로 들어가서 처음 장의 0.338과 같아요. 문단으로 자르면 0.490으로 가장 높아요. 너무 작으면 앞뒤 맥락이 없고, 너무 크면 주제가 섞여요. 크기는 숫자로 정하기보다 문서에서 주제 하나가 얼마나 긴지를 보고 정해요." + RUNN, part=("p6", "크기 정하기와 함정"))

o = d.page("traps", "6. 크기 정하기와 함정", "표, 목록, PDF는 자르기 전에 모양부터 봐요")
rows_ = [["표", "행 중간에서 잘리면 칸 이름과 값이 떨어져요", "표 하나를 조각 하나로, 행마다 머리글을 같이 붙이기"],
         ["번호 목록", "1, 2, 3 단계가 다른 조각으로 흩어져요", "목록 전체를 한 조각으로"],
         ["PDF, 스캔 문서", "글자를 꺼내는 단계에서 줄이 뒤섞여요", "꺼낸 글을 먼저 눈으로 확인하고 자르기"],
         ["제목만 든 조각", "제목 줄 하나가 조각이 돼요", "제목은 꼬리표로 빼기 (blocks[1:])"]]
o.append(table(96, 210, 1728, [("모양", 300), ("그냥 자르면", 680), ("이렇게", 748)], rows_, fs=30, rowh=135, colors={(i, 1): ERR for i in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 135) + 40, "우리 매뉴얼은 평범한 문단뿐이라 쉬웠어요. 실제 문서는 자르기 전에 한 번 열어 봐요.", 2))
d.save("traps", o, "우리 매뉴얼은 짧은 문단뿐이라 빈 줄로 자르면 끝났어요. 실제 문서에는 다른 모양도 섞여 있어요. 표는 행 중간에서 잘리면 숫자만 남고 그 숫자가 무슨 칸인지 사라져요. 번호 목록은 단계가 흩어지면 순서를 잃어요. PDF는 자르기 전에 글자를 꺼내는 단계부터 따로 문제가 생기고, 이 과목에서는 다루지 않아요. 제목만 든 조각은 오늘 코드처럼 제목을 꼬리표로 빼면 막을 수 있어요. 어떤 문서든 자르기 전에 한 번 열어서 모양부터 보는 게 먼저예요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("x_units", "7. 실제 상황", "문서마다 주제 하나가 담긴 단위로 잘라요")
rows_ = [["사내 규정", "조항 하나 (제12조 연차)", "source, 장 제목, 조항 번호"], ["회의록", "안건 하나", "회의 날짜, 안건 제목"],
         ["상품 설명", "항목 하나 (크기, 세탁 방법)", "상품 이름, 항목 이름"], ["우리 카페 매뉴얼", "문단 하나", "source, title, no"]]
o.append(table(96, 210, 1728, [("문서", 360), ("조각 하나", 640), ("꼬리표", 728)], rows_, fs=32, rowh=135, colors={(3, 1): DOC, (3, 2): TAGC}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 135) + 40, "글자 수 자르기는 이런 단위가 없는 글에 써요. 그때는 겹치기를 같이 둬요.", 2))
d.save("x_units", o, "회사 문서도 같은 원칙으로 잘라요. 사내 규정은 조항 하나가 주제 하나라서 조항 단위로 자르고, 장 제목과 조항 번호를 꼬리표로 붙여요. 회의록은 안건마다, 상품 설명은 크기나 세탁 방법 같은 항목마다 잘라요. 꼬리표가 있으면 4파트처럼 출처를 달고, 특정 상품의 조각만 걸러 찾을 수 있어요. 이런 단위가 없는 긴 글, 예를 들어 상담 녹취록 같은 글에는 글자 수로 자르고 겹치기를 둬요.", part=("p7", "실제 상황"))

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["split_fixed()가 끝나지 않아요", "overlap이 size보다 크거나 같아서 start가 앞으로 안 가요", "overlap을 size보다 작게"],
           ["제목 한 줄만 든 조각이 생겨요", "제목 줄을 첫 문단으로 셌어요", "blocks[1:]로 제목 뒤부터"],
           ["찾은 조각에 답이 반쯤 잘려 있어요", "글자 수로 잘라 문장이 끊겼어요", "문단으로 자르거나 겹침을 문장 길이만큼 늘리기"],
           ["엉뚱한 문서의 조각이 끼어요", "다른 문서에 비슷한 낱말이 있어요", "source 꼬리표로 먼저 거르기"]],
          "오늘 만난 문제를 모았어요. 첫 줄 말고는 오류 메시지가 나지 않아서 알아차리기 어려워요. 자른 다음에는 조각 수와 앞 몇 개를 repr로 꼭 찍어 봐요.", fs=28, rowh=150)
d.recap([("문서 모양을 모르는 긴 글", "split_fixed()", "split_fixed(text, 60, 15)", ERR),
         ("주제마다 빈 줄이 있는 문서", "split_paragraphs()", 'text.split("\\n\\n")', DOC),
         ("출처를 달고 싶어요", "source, title, no", '{"source": path.name, "no": i}', TAGC),
         ("한 문서 안에서만 찾기", "꼬리표로 거르기", 'c["source"] == "allergy.md"', TAGC),
         ("자른 결과 확인", "조각 수, repr()", 'print(len(chunks)); print(repr(p))', GRAY)],
        "RAG 4강에서는 이 조각 18개와 벡터를 Postgres의 pgvector에 저장하고, 가까운 조각을 SQL로 찾아요.",
        "오늘 한 것을 언제 쓰는지로 정리해요. 모양을 모르는 긴 글은 글자 수로 자르고 겹치기를 둬요. 주제마다 빈 줄이 있는 문서는 문단으로 잘라요. 조각마다 source, title, no를 붙이면 출처를 달고 거를 수 있어요. 자른 뒤에는 조각 수와 repr로 끊긴 데가 없는지 확인해요. 다음 강의에서는 이 조각들을 데이터베이스에 저장해요.")
d.cheatsheet("문서 나누기",
             ("코드", DOC, [("split_fixed(t, 60, 0)", "60자씩, 겹침 없이"), ("split_fixed(t, 60, 15)", "60자씩, 15자 겹치기"), ('split("\\n\\n")', "빈 줄로 문단 나누기"),
                          ("blocks[1:]", "제목 줄 빼고 문단만"), ("enumerate(…, start=1)", "1번부터 번호 붙이기"), ("repr(piece)", "끊긴 데와 \\n까지 보이게")]),
             ("낱말", TAGC, [("조각 (청크)", "찾아서 붙일 단위"), ("겹침 (overlap)", "앞 조각 끝을 다음 조각에 다시"), ("꼬리표 (메타데이터)", "source, title, no"),
                           ("주제 하나", "조각 하나에 담을 양"), ("너무 작으면", "앞뒤 맥락이 없어요"), ("너무 크면", "주제가 섞여 점수가 흐려져요")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 오늘 배운 낱말이에요. 자를 때는 문서 모양부터 보고, 자른 뒤에는 조각 수와 앞 몇 개를 찍어 봐요. 다음 강의부터는 이 조각 18개를 계속 써요.", kw=(330, 290))

PARTS = [("Lightbulb", Q, "들어가기", "whole", "mixed"), ("Code", ERR, "글자 수로 자르기", "fixed_code", "overlap_cost"), ("Book", DOC, "문단으로 자르기", "para_code", "para_view"),
         ("Key", TAGC, "꼬리표 붙이기", "tags", "tags_filter"), ("Search", DIST, "검색 결과 비교", "cmp_code", "cmp_answer"), ("Warning", ERR, "크기 정하기와 함정", "size_table", "traps"),
         ("Star", A, "실제 상황", "x_units", "x_units")]
WANT = ["cover", "toc", "whole", "mixed", "fixed_code", "fixed_out", "fixed_overlap", "overlap_cost", "para_code", "para_out", "para_view",
        "tags", "tags_use", "tags_filter", "cmp_code", "cmp_out", "cmp_answer", "size_table", "traps", "x_units", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 파일 하나를 벡터 하나로 만들 때 생기는 일이에요. 2파트는 글자 수로 자르고 겹치기를 해 봐요. 3파트는 문단으로 자르고, 4파트는 조각에 꼬리표를 붙여 출처와 거르기에 써요. 5파트는 두 방법으로 찾은 조각을 모델에게 넘겨 비교해요. 6파트는 크기와 함정, 7파트는 회사 문서를 자르는 단위예요.")
