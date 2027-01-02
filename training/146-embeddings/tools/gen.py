"""Generates every slide of "임베딩과 유사도" (RAG 2강) and slides/deck.json.

Story: RAG 1강's word search found no file for "울릉도까지 배달되나요?". Part 1 shows that miss on six sentences and the big
picture (sentence, embedding model, 1,024 numbers, cosine). Part 2 reads the embedding model with ollama show, turns one
sentence into a vector with ollama.embed() and compares the model with the chat model. Part 3 builds cosine from four
small 2D pairs, reads cosine() line by line, shows that Ollama returns vectors of length 1, and puts the real scores on a
-1..1 line. Part 4 runs similarity.py: every question against six sentences, sorted, the top three. Part 5 puts word search
and embeddings side by side and looks at 각인 and 이름을 새긴. Part 6 is the trap (the 휴무 sentence scores 0.445 on the birthday
question, more than the right sentence of the other two questions) and the two embed() errors. Part 7 is where the same
tool is used at work and what RAG 3·4강 add.

Every terminal line is real: tools/gen_responses.py (README answers, 146-01..04) and tools/gen_slides_extra.py
(146-05..10) ran Ollama 0.40.25 with qwen3-embedding:0.6b and Python 3.13 on 2027-01-02.

Colors, one a role in all four RAG decks (145~148): the question orange, the manual and a found chunk blue, the model's
answer teal, distance and similarity purple, made-up answers and errors red, token counts slate, vectors magenta,
the database green.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the code or one diagram (the 2D panels, the score line, the ranked bars)
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above); the question's arrow is always orange, the sentence's blue
5. a comparison changes one thing: four 2D pairs that only change direction, one question set through two searches
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "임베딩과 유사도", subject="RAG", n=2)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, DOC, A, DIST, ERR, TOK, VEC, DB = OR, BL, TEAL, PUR, RED, SLATE, MAG, GR
EM = "qwen3-embedding:0.6b"
RUNN = " 화면의 숫자는 Ollama 0.40.25와 qwen3-embedding:0.6b로 실제로 받은 거예요. 컴퓨터나 모델 파일에 따라 끝자리는 조금 다를 수 있어요."
SRC = lambda f: open(os.path.join(HERE, "..", "src", f), encoding="utf-8").read().rstrip()  # noqa: E731


def scores(case):
    """{question: [(score, sentence), ...]} from a similarity output."""
    out, q = {}, None
    for l in O(case).split("\n"):
        if l.startswith("질문: "):
            q = l[4:]
            out[q] = []
        elif l.strip() and q:
            sc, s = l.strip().split("  ", 1)
            out[q].append((float(sc), s))
    return out


ALL = scores("146-08")
TOP = scores("146-02")
QS = list(TOP)
ISL, BDAY, NAME = QS
ISLE = TOP[ISL][0][1]
V1, V2 = TOP[ISL][0][0], TOP[ISL][1][0]
assert ISLE.startswith("제주와 섬") and TOP[BDAY][1][1].startswith("매달") and TOP[BDAY][1][0] > TOP[NAME][0][0] > V1
CLOSED = TOP[BDAY][1]

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
import math as _m
ox, oy = 1110, 770
ends = []
# the drawn angle is the real one: acos(0.356) is about 69 degrees
A0, AD = 12, _m.degrees(_m.acos(V1))
for k, (deg, ln, col, lab, lx, ly) in enumerate(((A0, 400, "#F2B66D", ISL, 18, -24), (A0 + AD, 440, "#8FB3FF", "제주와 섬 지역은…", 22, -24))):
    ang = _m.radians(deg)
    dx, dy = ln * _m.cos(ang), -ln * _m.sin(ang)
    art.append(arrow(ox, oy, ox + dx, oy + dy, col, 1 + k, 6, 22))
    art.append(p(f"position:absolute;left:{ox + dx + lx:.0f}px;top:{oy + dy + ly:.0f}px;font-size:28px;font-weight:700;color:{col};white-space:nowrap", e(lab), fade(1 + k)))
    ends.append((ox + 180 * _m.cos(ang), oy - 180 * _m.sin(ang)))
art.append(f'<div style="position:absolute;left:{ox - 10}px;top:{oy - 10}px;width:20px;height:20px;border-radius:50%;background:#8E97A8"></div>')
(ax_, ay_), (bx_, by_) = ends
art.append(f'<svg{WIPE(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M{ax_:.0f},{ay_:.0f} A180,180 0 0 0 {bx_:.0f},{by_:.0f}" fill="none" stroke="#C4B2FF" stroke-width="6"/></svg>')
mid = _m.radians(A0 + AD / 2)
art.append(p(f"position:absolute;left:{ox + 205 * _m.cos(mid):.0f}px;top:{oy - 205 * _m.sin(mid) - 46:.0f}px;font-family:{MONO};font-size:40px;font-weight:700;color:#C4B2FF", f"{V1:.3f}", fade(3)))
d.cover(["글자가 달라도", "뜻으로 찾아요"], ["문장을 숫자 1,024개로 바꾸고", "두 문장이 얼마나 가까운지 계산해요"], art,
        f"RAG 2강이에요. 1강의 낱말 검색은 울릉도까지 배달되나요라는 질문에 맞는 파일을 찾지 못했어요. 매뉴얼에는 섬 지역이라고 적혀 있었거든요. 오늘은 문장을 숫자 목록으로 바꾸는 임베딩 모델을 써요. 숫자 목록은 화살표로 그릴 수 있고, 두 화살표의 방향이 얼마나 비슷한지를 점수로 계산해요. 그림의 두 문장은 {V1:.3f}이 나왔어요. 이 점수가 높은 편인지 낮은 편인지 알아보는 방법도 오늘 배워요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("miss", "1. 들어가기", "낱말 검색으로는 세 질문 가운데 두 개를 못 찾았어요")
rows = [("you" if l.startswith("질문") else ("err" if "없어요" in l else "out"), l) for l in O("146-09").split("\n")]
t = Term(96, 200, 1728, [("cmd", "# 1강의 낱말 세기를 문장 여섯 개에 써 보기")] + rows, fs=40, title="1강의 방법 · w in 문장", sid="miss")
o.append(t.html())
o.append(t.box(1, t.find("없어요"), "겹친 낱말이 있는 문장이 없어요.", ERR))
o.append(t.mark(2, t.find("['달에']"), "['달에']", Q))
o.append(t.box(3, t.find("없어요", 1), "겹친 낱말이 있는 문장이 없어요.", ERR))
o.append(caption(200 + t.h + 46, "매뉴얼에 답이 있어도 고객이 다른 말로 물으면 찾지 못해요.", 4))
d.save("miss", o, "1강에서 만든 낱말 검색으로 오늘 쓸 문장 여섯 개를 찾아봤어요. 울릉도 질문은 겹친 낱말이 없어요. 생일 질문은 달에 하나가 겹쳐서 쿠폰 문장을 찾았어요. 각인한 것도 반품돼요라는 질문도 찾지 못했어요. 이름을 새긴 상품은 반품할 수 없다는 문장이 있는데, 고객은 각인이라고 물었고 매뉴얼에는 새긴이라고 적혀 있어요. 오늘은 같은 질문 세 개를 뜻으로 다시 찾아봐요." , part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "두 문장을 숫자 목록으로 바꿔서 방향을 비교해요")
for k, (txt, col, y) in enumerate(((ISL, Q, 260), (ISLE, DOC, 470))):
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:600px;font-size:32px;font-weight:700;line-height:1.4;color:{col};word-break:keep-all", e(txt), rise(1)))
    o.append(arrow(720, y + 28, 820, y + 28, GRAY, 1, 4, 14))
    o.append(nbox(830, y - 20, 330, 100, EM, VEC, None, order=1, fs=24))
    o.append(arrow(1170, y + 28, 1250, y + 28, VEC, 2, 4, 14))
    o.append(chip(1260, y + 4, "[숫자 1,024개]", VEC, fade(2), fs=26))
o.append(arrow(1506, 290, 1690, 652, DIST, 3, 4, 14))
o.append(arrow(1506, 500, 1570, 652, DIST, 3, 4, 14))
o.append(nbox(1180, 660, 600, 120, "코사인 유사도", DIST, "두 숫자 목록의 방향이 비슷한 정도", order=3, fs=32, mono=False))
o.append(chip(1350, 830, f"{V1:.3f}", DIST, rise(4), fs=40))
o.append(tag(1532, 860, "다른 문장의 점수와 비교해요", DIST, 4, w=280))
o.append(caption(900, "질문과 매뉴얼 문장은 같은 임베딩 모델로 바꿔야 비교할 수 있어요.", 4, x=96, w=1000))
d.save("big", o, f"오늘 할 일의 순서예요. 질문과 매뉴얼의 문장을 각각 임베딩 모델에 넣으면 문장마다 숫자 1,024개가 나와요. 이 숫자 목록을 벡터라고 해요. 임베딩 모델은 뜻이 비슷한 문장을 비슷한 벡터로 바꾸도록 학습했어요. 두 벡터의 방향이 얼마나 비슷한지 계산한 값이 코사인 유사도예요. 울릉도 질문과 섬 지역 문장은 {V1:.3f}이 나왔어요. 이 숫자 하나만 봐서는 가까운 편인지 알 수 없어요. 그래서 다른 문장의 점수와 비교해 순위를 정해요." + RUNN)

# =====================================================================================================================
# part 2: 임베딩 만들기
# =====================================================================================================================
show = [l.rstrip() for l in O("146-05").split("\n")]
show = show[:show.index("") if "" in show else len(show)]
o = d.page("show", "2. 임베딩 만들기", "임베딩 모델은 문장마다 숫자 1,024개를 만들어요")
c = Code(96, 200, 1728, f"ollama pull {EM}\nollama show {EM}", title="터미널에 입력할 명령", lang="sh", fs=30, sid="show")
o.append(c.html())
t = Term(96, 200 + c.h + 30, 1728, [("cmd", f"ollama show {EM}")] + out_rows("\n".join(show)), fs=30, title="터미널", sid="show")
o.append(t.html())
o.append(t.mark(1, t.find("embedding length"), "1024", VEC))
o.append(t.tag(1, t.find("embedding length"), "벡터 하나의 숫자 개수", VEC))
o.append(t.mark(2, t.find("parameters"), "595.78M", TOK))
o.append(t.mark(3, t.find("context length"), "32768", TOK))
o.append(caption(t.top + t.h + 44, "파일 크기는 639MB예요. 답을 쓰지 않고 문장을 숫자로 바꾸는 일만 해요.", 4))
d.save("show", o, "임베딩 모델도 대화 모델처럼 ollama pull로 받아요. 이름은 qwen3-embedding:0.6b예요. ollama show로 모델 정보를 보면 embedding length가 1024예요. 문장이 짧든 길든 숫자 1,024개로 바꾼다는 뜻이에요. parameters 595.78M은 모델 안에 숫자가 약 6억 개 있다는 뜻이고, 40억 개인 대화 모델보다 작아요. context length 32768은 한 번에 넣을 수 있는 글의 길이를 토큰으로 적은 값이에요. 그 아래에 나오는 Capabilities는 모델 파일에 따라 다르게 나올 수 있어서 화면에서 뺐어요.", part=("p2", "임베딩 만들기"))

EMB = SRC("embed.py")
o = d.page("embed_code", "2. 임베딩 만들기", "ollama.embed()는 문장 리스트를 받아 벡터 리스트를 반환해요")
c = Code(96, 200, 1728, EMB, title="embed.py", fs=27, sid="embed_code", lh=1.9)
o.append(c.html())
i_e, i_v = c.find("ollama.embed("), c.find("embeddings[0]")
o.append(c.mark(1, i_e, "model=EMBED_MODEL", VEC))
o.append(c.mark(2, i_e, f'input=["{ISLE}"]', DOC))
o.append(c.under(3, i_v, ".embeddings[0]", VEC))
o.append(c.tag(3, i_v, "첫 번째 문장의 벡터", VEC))
o.append(caption(200 + c.h + 44, "문장을 여러 개 보내면 벡터도 같은 순서로 와요.", 4))
o.append(why("문장을 숫자로 바꿔야 두 문장이 얼마나 가까운지 계산할 수 있어요", 4))
d.save("embed_code", o, "embed.py에서는 ollama.chat 대신 ollama.embed를 호출해요. model에는 임베딩 모델의 이름을 넣고, input에는 문장을 리스트로 넣어요. 지금은 문장이 하나지만 여러 개를 넣으면 한 번에 모두 바꿔 줘요. 결과는 response.embeddings라는 리스트로 받아요. 넣은 순서대로 문장마다 벡터가 하나씩 들어 있어서, 첫 번째 문장의 벡터는 embeddings[0]으로 꺼내요. 그다음 숫자가 몇 개인지 세고, 앞의 다섯 개를 출력해요.")

E1 = O("146-01").split("\n")
nums = [float(x) for x in E1[1].split("[")[1].rstrip("]").split(",")]
o = d.page("embed_out", "2. 임베딩 만들기", "문장 하나가 숫자 1,024개짜리 리스트가 됐어요")
t = Term(96, 200, 1728, [("cmd", "uv run src/embed.py")] + out_rows(O("146-01")), fs=34, title="터미널", sid="embed_out")
o.append(t.html())
o.append(t.mark(1, 1, "1024", VEC))
o.append(t.mark(2, 2, E1[1].split(": ", 1)[1], VEC, alpha=0.25))
ay = 200 + t.h + 220  # the zero line
o.append(f'<div{fade(3)} style="position:absolute;left:96px;top:{ay}px;width:1728px;height:2px;background:{LINE}"></div>')
for k, v in enumerate(nums):
    h_ = abs(v) * 4600
    x = 120 + k * 120
    top = ay - h_ if v > 0 else ay
    o.append(f'<div{WIPE(3)}{DELAY(k * 80)} style="position:absolute;left:{x}px;top:{top:.0f}px;width:70px;height:{max(h_, 3):.0f}px;border-radius:4px;background:{VEC}"></div>')
for k in range(5, 60):
    x = 120 + k * 28 + 480
    if x > 1780:
        break
    o.append(f'<div{fade(3)} style="position:absolute;left:{x}px;top:{ay - 4}px;width:16px;height:8px;border-radius:4px;background:#E6C6D7"></div>')
o.append(tag(1160, ay - 50, "… 1,019개 더", VEC, 3, size=32, lead=False))
o.append(p(f"position:absolute;left:120px;top:{ay + 190}px;font-size:28px;color:{SUB};white-space:nowrap", "앞의 다섯 개를 막대로 그렸어요. 아래로 그린 막대는 음수예요.", fade(3)))
d.save("embed_out", o, "실행하면 숫자 개수 1024와 앞의 다섯 개가 나와요. 모두 0에 가까운 소수이고 음수도 있어요. 아래 막대는 앞의 다섯 개를 크게 그린 거예요. 숫자 하나만 봐서는 무엇을 뜻하는지 알 수 없어요. 그래서 두 문장을 비교할 때는 1,024개를 모두 써서 계산해요. 이 코드를 두 번 실행했을 때 같은 숫자가 나왔어요. 같은 문장을 다시 임베딩할 필요가 없으니, 한 번 만든 벡터는 저장해 두고 계속 써요.")

LS = O("146-10").split("\n")
ls_rows = [("cmd", "ollama list"), ("out", LS[0].rstrip())] + [("out", l.rstrip()) for l in LS[1:] if l.startswith(("qwen3-embedding", "qwen3:4b"))]
o = d.page("two_models", "2. 임베딩 만들기", "찾을 때는 임베딩 모델, 답할 때는 대화 모델")
t = Term(96, 200, 1728, ls_rows, fs=fit_fs(ls_rows, 1728, 28), title="터미널", sid="two_models")
o.append(t.html())
o.append(t.mark(1, t.find("qwen3-embedding"), "639 MB", VEC))
o.append(t.mark(1, t.find("qwen3:4b"), "2.5 GB", A))
ty = 200 + t.h + 60
rows_ = [["qwen3:4b-instruct-2507-q4_K_M", "ollama.chat()", "글로 쓴 답"], [EM, "ollama.embed()", "숫자 1,024개"]]
o.append(table(96, ty, 1728, [("모델", 700), ("호출하는 함수", 480), ("결과", 548)], rows_, fs=30, rowh=100, mono_cols=(0, 1),
               colors={(0, 2): A, (1, 2): VEC}, attrs=STAGGER(2, 90)))
o.append(caption(ty + table_h(rows_, 100) + 40, "임베딩 모델에 질문을 보내면 답 대신 숫자를 받아요.", 3))
d.save("two_models", o, "RAG에는 모델을 두 개 써요. ollama list를 보면 대화 모델은 2.5GB이고 임베딩 모델은 639MB예요. 대화 모델은 ollama.chat으로 호출하고 글로 쓴 답을 받아요. 임베딩 모델은 ollama.embed로 호출하고 숫자를 받아요. 임베딩 모델에 운영 시간을 물어보면 시간을 알려 주지 않고, 그 질문을 바꾼 숫자만 나와요. 그래서 질문에 맞는 조각은 임베딩 모델로 찾고, 찾은 조각을 읽고 답하는 일은 대화 모델에 맡겨요.")

# =====================================================================================================================
# part 3: 가까운 정도 계산하기
# =====================================================================================================================
TOY = O("146-06").split("\n")
PAIRS = [((3, 4), (6, 8), 18), ((3, 4), (4, 3), 30), ((1, 0), (0, 1), 140), ((1, 0), (-1, 0), 140)]
o = d.page("arrows2d", "3. 가까운 정도 계산하기", "방향이 같으면 1, 직각이면 0, 반대면 -1")
for k, ((a, b, s), line) in enumerate(zip(PAIRS, TOY)):
    x0, y0 = 96 + k * 439, 210
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x0}px;top:{y0}px;width:411px;height:430px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE}"></div>')
    cx, cy = x0 + 205, y0 + 270
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x0 + 30}px;top:{cy}px;width:351px;height:2px;background:{LINE}"></div>')
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{cx}px;top:{y0 + 66}px;width:2px;height:234px;background:{LINE}"></div>')
    for v, col in ((b, DOC), (a, Q)):
        o.append(arrow(cx, cy, cx + v[0] * s, cy - v[1] * s, col, 1 + k, 6, 18))
    o.append(p(f"position:absolute;left:{x0 + 24}px;top:{y0 + 18}px;font-family:{MONO};font-size:24px;font-weight:700;color:{SUB};white-space:nowrap",
               f'<span style="color:{Q}">{e(list(a))}</span> <span style="color:{DOC}">{e(list(b))}</span>', fade(1 + k)))
    o.append(p(f"position:absolute;left:{x0}px;top:{y0 + 330}px;width:411px;text-align:center;font-family:{MONO};font-size:56px;font-weight:700;color:{DIST}",
               e(line.split(" = ")[1]), fade(1 + k)))
rows = [("out", l) for l in TOY]
t = Term(96, 680, 1728, [("cmd", "# similarity.py의 cosine()에 숫자 두 개짜리 벡터 넣어 보기")] + rows, fs=24, title="파이썬", sid="arrows2d")
o.append(t.html())
d.save("arrows2d", o, "숫자 1,024개는 그림으로 그릴 수 없으니 숫자 두 개짜리 벡터로 먼저 봐요. 숫자 두 개는 가로와 세로로 움직인 거리라서 평면에 화살표로 그릴 수 있어요. 첫 번째 그림에서 3, 4와 6, 8은 길이가 두 배 차이지만 방향이 같아서 1이에요. 두 번째는 방향이 조금 벌어져서 0.96이에요. 세 번째처럼 직각이면 0, 네 번째처럼 반대 방향이면 -1이에요. 코사인 유사도는 길이와 상관없이 방향만 비교한 점수예요. 아래 터미널의 값은 오늘 쓸 cosine 함수로 계산했어요. 숫자가 1,024개인 임베딩도 같은 방법으로 비교해요.", part=("p3", "가까운 정도 계산하기"))

COS = SRC("similarity.py")
COS = COS[COS.index("def cosine"):COS.index("SENTENCES")].rstrip()
o = d.page("cosine_code", "3. 가까운 정도 계산하기", "같은 자리끼리 곱해서 더하고, 두 길이의 곱으로 나눠요")
c = Code(96, 200, 1728, COS, title="similarity.py", fs=40, sid="cosine_code")
o.append(c.html())
i_dot, i_sa, i_ret = c.find("for i in range"), c.find("size_a ="), c.find("return")
o.append(c.lsp(1, i_dot, 2))
o.append(c.tag(1, i_dot, "같은 자리끼리 곱해서 더하기", DIST))
o.append(c.lsp(2, i_sa, 2))
o.append(c.tag(2, i_sa, "벡터의 길이", DIST))
o.append(c.lsp(3, i_ret))
o.append(c.tag(3, i_ret, "길이의 영향 빼기", DIST))
o.append(lspot_off(4))
o.append(caption(200 + c.h + 50, "이 함수는 두 벡터의 숫자 개수가 같다고 보고 계산해요.", 4))
d.save("cosine_code", o, "코사인 유사도를 계산하는 함수예요. 먼저 for로 같은 자리의 숫자끼리 곱해서 dot에 더해요. 이 값을 내적이라고 해요. 다음으로 두 벡터의 길이를 구해요. 숫자를 제곱해서 모두 더하고 math.sqrt로 제곱근을 구하면 길이가 나와요. 마지막으로 내적을 두 길이의 곱으로 나누면 길이의 영향이 빠지고 방향만 비교한 값이 남아요. 앞 장의 1, 0.96, 0, -1이 이렇게 나왔어요. 실제 서비스에서는 numpy나 데이터베이스가 이 계산을 대신하지만, 오늘은 점수가 어떻게 나오는지 보려고 직접 만들었어요.")

E7 = O("146-07").split("\n")
o = d.page("dot_steps", "3. 가까운 정도 계산하기", "Ollama가 준 벡터는 길이가 1이라 내적이 곧 점수예요")
t = Term(96, 200, 1728, [("cmd", "# 울릉도 질문과 섬 지역 문장으로 cosine()의 중간값 출력하기")] + [("you" if l.startswith("질문:") else "out", l) for l in E7], fs=34, title="파이썬", sid="dot_steps")
o.append(t.html())
v_dot, v_a, v_b, v_c = (l.split(": ")[1] for l in E7[2:6])
o.append(t.mark(1, t.find("곱해서 더한 값"), v_dot, DIST))
o.append(t.mark(2, t.find("질문 길이"), v_a, TOK))
o.append(t.mark(2, t.find("문장 길이"), v_b, TOK))
o.append(t.mark(3, t.find("코사인"), v_c, DIST))
fy = 200 + t.h + 70
o.append(p(f"position:absolute;left:96px;top:{fy}px;width:1728px;font-family:{MONO};font-size:56px;font-weight:700;color:{INK};white-space:nowrap",
           f'<span style="color:{DIST}">{v_dot}</span> ÷ (<span style="color:{TOK}">{v_a}</span> × <span style="color:{TOK}">{v_b}</span>) = <span style="color:{DIST}">{v_c}</span>', rise(4)))
o.append(caption(fy + 130, "길이가 1이 아닌 벡터를 주는 도구도 있어서 나누는 코드는 남겨 둬요.", 4))
d.save("dot_steps", o, f"실제 벡터로 cosine의 중간값을 출력했어요. 울릉도 질문과 섬 지역 문장을 같은 자리끼리 곱해서 더하면 {v_dot}예요. 두 벡터의 길이는 모두 {v_a}이에요. Ollama에서는 길이를 1로 맞춘 벡터를 보내 주거든요. 1로 나눠도 값이 그대로라서 코사인도 {v_c}예요. 그렇다고 나누는 코드를 지우면, 길이를 맞추지 않는 다른 도구로 바꿨을 때 긴 벡터의 점수가 커져요. 그래서 함수는 그대로 둬요.")

o = d.page("scale", "3. 가까운 정도 계산하기", "실제 점수는 0과 1 사이에 모여 있어요")
L0, L1, LY = 160, 1760, 480
X = lambda v: L0 + (v + 1) / 2 * (L1 - L0)  # noqa: E731
o.append(f'<div{WIPE(1)} style="position:absolute;left:{L0}px;top:{LY}px;width:{L1 - L0}px;height:4px;background:{INK}"></div>')
for v, lab, lx, al in ((-1, "-1 반대 방향", L0 - 2, "left"), (0, "0 직각", X(0) - 260, "right"), (1, "1 같은 방향", L1 - 298, "right")):
    o.append(f'<div{fade(1)} style="position:absolute;left:{X(v) - 2:.0f}px;top:{LY - 20}px;width:4px;height:44px;background:{INK}"></div>')
    o.append(p(f"position:absolute;left:{lx:.0f}px;top:{LY + 40}px;width:300px;text-align:{al};font-size:32px;font-weight:700;color:{SUB}", lab, fade(1)))
bs = ALL[BDAY]
for k, (v, s) in enumerate(bs):
    o.append(f'<div{rise(2)}{DELAY(k * 60)} style="position:absolute;left:{X(v) - 13:.0f}px;top:{LY - 11}px;width:26px;height:26px;box-sizing:border-box;border-radius:50%;border:3px solid {GROUND};background:{DIST if k else DOC}"></div>')
lo, hi = min(v for v, _ in bs), max(v for v, _ in bs)
o.append(outline(3, X(lo) - 20, LY - 100, X(hi) - X(lo) + 40, 200, DIST, 3, 16, dash=True))
o.append(tag(X(lo) - 20, LY - 140, e(f"생일 질문과 여섯 문장: {lo:.3f} ~ {hi:.3f}"), DIST, 3, size=36, lead=False))
o.append(arrow(X(hi), LY + 200, X(hi), LY + 26, DOC, 4, 4, 16))
o.append(tag(X(hi) - 155, LY + 230, e(f"{hi:.3f} 생일 쿠폰 문장"), DOC, 4, size=36, lead=False))
o.append(caption(830, "상관없는 문장도 0보다 큰 점수를 받아요. 그래서 같은 질문 안에서 순위를 비교해요.", 4))
d.save("scale", o, f"점수는 -1부터 1까지 나올 수 있어요. 생일 질문과 여섯 문장의 실제 점수를 이 선 위에 표시했더니 {lo:.3f}에서 {hi:.3f} 사이에 모였어요. 생일과 상관없는 다섯 문장도 모두 0보다 커요. 그래서 0보다 크다고 관련이 있다고 보거나, 0.5보다 낮다고 관련이 없다고 보면 안 돼요. 점수가 모이는 범위도 모델마다 달라요. 그래서 같은 질문으로 받은 점수끼리 순위를 정하고 위에서부터 골라요.")

# =====================================================================================================================
# part 4: 가까운 문장 찾기
# =====================================================================================================================
SIM = SRC("similarity.py")
SIM = SIM[SIM.index("SENTENCES = ["):]
o = d.page("sim_code", "4. 가까운 문장 찾기", "여섯 문장의 점수를 계산하고 높은 순서로 정렬해요")
c = Code(96, 200, 1728, SIM, title="similarity.py", fs=20, sid="sim_code")
o.append(c.html())
i_b, i_q, i_s, i_top = c.find("sentence_vectors ="), c.find("q_vector ="), c.find("sorted("), c.find("[:3]")
o.append(c.lsp(1, i_b))
o.append(c.tag(1, i_b, "문장 여섯 개를 한 번에", VEC))
o.append(c.lsp(2, i_q))
o.append(c.tag(2, i_q, "질문도 같은 모델로", Q))
o.append(c.lsp(3, i_s))
o.append(c.tag(3, i_s, "점수가 높은 순서로 정렬", DIST))
o.append(c.lsp(4, i_top))
o.append(c.tag(4, i_top, "앞의 세 개만", DIST))
o.append(lspot_off(5))
d.save("sim_code", o, "similarity.py의 뒷부분이에요. 매뉴얼에서 고른 문장 여섯 개와 질문 세 개가 있어요. 문장은 리스트로 embed에 넣어서 한 번에 벡터로 바꾸고, 질문은 하나씩 같은 모델로 바꿔요. 질문 벡터와 문장 벡터로 cosine을 계산해서 점수와 문장을 튜플로 모아요. 튜플은 첫 번째 값부터 비교하니 sorted에 reverse=True를 주면 점수가 높은 순서가 돼요. 그중 앞의 세 개만 출력해요. 이 코드는 if __name__ == \"__main__\" 아래에 있어서, 다른 파일에서 cosine만 가져올 때는 실행되지 않아요.", part=("p4", "가까운 문장 찾기"))

o = d.page("sim_out", "4. 가까운 문장 찾기", "세 질문 모두 맞는 문장이 1등이에요")
rows = [("cmd", "uv run src/similarity.py")] + [("you" if l.startswith("질문") else "out", l) for l in O("146-02").split("\n")]
t = Term(96, 200, 1728, rows, fs=27, title="터미널", sid="sim_out")
o.append(t.html())
for k, q_ in enumerate(QS):
    v, s = TOP[q_][0]
    o.append(t.mark(1 + k, t.find(f"{v:.3f}  {s}"), f"{v:.3f}  {s}", DOC))
d.save("sim_out", o, f"질문마다 점수가 높은 문장을 세 개씩 출력했어요. 울릉도 질문에서는 섬 지역 배송 문장이 {V1:.3f}으로 1등이에요. 낱말 검색이 찾지 못한 질문이에요. 생일 질문은 쿠폰 문장이 {TOP[BDAY][0][0]:.3f}로 1등이고, 각인 질문은 이름을 새긴 상품 문장이 {TOP[NAME][0][0]:.3f}로 1등이에요. 세 질문 모두 맞는 문장을 찾았어요. 그런데 1등이라도 점수는 {V1:.3f}부터 {TOP[BDAY][0][0]:.3f}까지 질문마다 많이 달라요. 왜 조심해야 하는지는 6파트에서 확인해요.")

o = d.page("rank_all", "4. 가까운 문장 찾기", "앞의 세 개에는 답과 상관없는 문장도 들어 있어요")
rk = ALL[ISL]
SCb = 1700
for k, (v, s) in enumerate(rk):
    y = 220 + k * 96 + (40 if k >= 3 else 0)
    hot = s == ISLE
    o.append(p(f"position:absolute;left:96px;top:{y + 6}px;width:820px;font-size:26px;font-weight:{700 if hot else 400};color:{DOC if hot else (INK if k < 3 else GRAY)};white-space:nowrap", e(s), fade(1)))
    o.append(f'<div{WIPE(1)}{DELAY(k * 70)} style="position:absolute;left:940px;top:{y}px;width:{v * SCb:.0f}px;height:52px;border-radius:8px;background:{DOC if hot else (DIST if k < 3 else "#CFC6EA")}"></div>')
    o.append(p(f"position:absolute;left:{940 + v * SCb + 16:.0f}px;top:{y + 6}px;font-family:{MONO};font-size:28px;font-weight:700;color:{DIST}", f"{v:.3f}", fade(1)))
o.append(tag(940 + rk[0][0] * SCb + 130, 246, "필요한 문장", DOC, 2))
cut = 220 + 3 * 96 + 8
o.append(f'<div{fade(3)} style="position:absolute;left:96px;top:{cut}px;width:1728px;height:0;border-top:4px dashed {DIST}"></div>')
o.append(label(1700, cut, "scored[:3]", DIST, 3, size=26))
o.append(caption(220 + 6 * 96 + 70, "1등이 틀릴 때를 대비해 몇 개를 함께 고르고, 대화 모델이 읽고 답하게 해요.", 4))
d.save("rank_all", o, f"울릉도 질문과 여섯 문장의 점수를 모두 막대로 그렸어요. 1등인 섬 지역 문장이 {rk[0][0]:.3f}, 2등인 적립금 문장이 {rk[1][0]:.3f}라서 {rk[0][0] - rk[1][0]:.3f} 차이예요. 점선 위의 세 개 가운데 답에 필요한 문장은 하나뿐이고, 적립금과 반품 문장은 상관이 없어요. 그래도 1등만 쓰지 않는 이유가 있어요. 오늘은 세 질문 모두 1등이 맞았어요. 하지만 같은 모델로 질문 12개를 검색한 9강에서는 정답이 1등인 질문이 10개, 3등 안에 든 질문이 11개였어요. 그래서 문장을 여러 개 골라 대화 모델에 넘기고, 모델이 읽고 필요한 문장으로 답하게 해요. 이 코드는 5강에서 만들어요.")

# =====================================================================================================================
# part 5: 낱말 검색과 비교
# =====================================================================================================================
kw = {}
cur = None
for l in O("146-09").split("\n"):
    if l.startswith("질문: "):
        cur = l[4:]
    elif l.strip() and cur:
        kw[cur] = "찾지 못함" if "없어요" in l else "\"달에\"로 " + l.strip().split("  ", 1)[1][:8] + "…"
o = d.page("vs_table", "5. 낱말 검색과 비교", "같은 질문을 두 방법으로 찾은 결과")
rows_ = []
for q in QS:
    v, s = TOP[q][0]
    rows_.append([e(q), e(kw[q]), e(f"{v:.3f} {s[:14]}…")])
o.append(table(96, 210, 1728, [("질문", 560), ("낱말 검색 1등", 520), ("임베딩 1등", 648)], rows_, fs=30, rowh=150,
               colors={(0, 0): Q, (1, 0): Q, (2, 0): Q, (0, 1): ERR, (2, 1): ERR, (0, 2): DOC, (1, 2): DOC, (2, 2): DOC}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 150) + 50, "쿠폰 코드처럼 글자가 정확히 같아야 하는 값은 낱말 검색이 더 정확해요.", 2))
d.save("vs_table", o, "1강의 낱말 검색과 오늘의 임베딩을 같은 질문으로 비교했어요. 낱말 검색으로는 울릉도와 각인 질문에서 아무것도 찾지 못했고, 생일 질문은 달에라는 글자가 겹쳐서 찾았어요. 임베딩으로는 세 질문 모두 맞는 문장이 1등이었어요. 그래도 낱말 검색이 더 맞는 때가 있어요. 쿠폰 코드나 상품 번호는 비슷한 것이 아니라 똑같은 것을 찾아야 해요. 이런 값은 글자로 찾는 편이 정확해요. 6강에서 두 방법을 함께 쓰는 법을 배워요.", part=("p5", "낱말 검색과 비교"))

o = d.page("dog", "5. 낱말 검색과 비교", "\"각인\"으로 물어도 \"이름을 새긴\" 문장을 찾았어요")
words = NAME.replace("?", "").split()
pet = TOP[NAME][0][1]
assert not any(w in pet for w in words)
o.append(p(f"position:absolute;left:96px;top:205px;font-size:26px;font-weight:700;color:{SUB}", "질문 낱말"))
xs = 96
for k, w in enumerate(words):
    cw = sw(w, 34, True) + 46
    o.append(p(f"position:absolute;left:{xs:.0f}px;top:250px;padding:8px 20px;border-radius:12px;background:#FFFFFF;border:3px solid {Q};font-size:34px;font-weight:700;color:{Q};white-space:nowrap",
               e(w), rise(1) + DELAY(k * 70)))
    o.append(p(f"position:absolute;left:{xs:.0f}px;top:330px;width:{cw:.0f}px;display:flex;justify-content:center;white-space:nowrap;font-size:24px;font-weight:700;color:{ERR}", "없음", fade(1)))
    xs += cw + 28
o.append(p(f"position:absolute;left:96px;top:420px;width:1728px;font-size:40px;font-weight:700;line-height:1.4;color:{DOC};word-break:keep-all", e(pet), rise(2)))
dg = ALL[NAME]
for k, (v, s) in enumerate(dg[:3]):
    y = 560 + k * 100
    o.append(p(f"position:absolute;left:96px;top:{y + 6}px;width:820px;font-size:26px;font-weight:{700 if k == 0 else 400};color:{DOC if k == 0 else SUB};white-space:nowrap", e(s), fade(3)))
    o.append(f'<div{WIPE(3)}{DELAY(k * 80)} style="position:absolute;left:940px;top:{y}px;width:{v * SCb:.0f}px;height:52px;border-radius:8px;background:{DOC if k == 0 else "#CFC6EA"}"></div>')
    o.append(p(f"position:absolute;left:{940 + v * SCb + 16:.0f}px;top:{y + 6}px;font-family:{MONO};font-size:28px;font-weight:700;color:{DIST}", f"{v:.3f}", fade(3)))
o.append(caption(890, f"1등과 2등의 차이는 {dg[0][0] - dg[1][0]:.3f}이에요. 울릉도 질문의 {rk[0][0] - rk[1][0]:.3f}보다 크게 벌어졌어요.", 4))
d.save("dog", o, f"각인한 것도 반품돼요의 낱말 세 개는 매뉴얼 문장에 그대로 들어 있지 않아요. 반품돼요와 반품할은 앞 두 글자가 같지만 낱말 전체가 같지는 않아서, 낱말 검색으로는 찾지 못해요. 임베딩으로 찾으면 {dg[0][0]:.3f}로 1등이고 2등과 {dg[0][0] - dg[1][0]:.3f} 차이가 나요. 임베딩 모델은 많은 글을 학습해서 뜻이 비슷한 말을 가까운 벡터로 바꿔요. 그래서 각인과 이름을 새긴처럼 글자가 다른 말도 가까운 것으로 나와요. 반대로 1등과 2등의 차이가 작을 때는 둘 중 무엇이 맞는지 한 번 더 확인해요.")

# =====================================================================================================================
# part 6: 점수와 오류
# =====================================================================================================================
o = d.page("trap", "6. 점수와 오류", "상관없는 휴무 문장이 다른 질문의 정답보다 점수가 높아요")
rows = [("cmd", "# 생일 질문과 여섯 문장의 점수")] + [("you" if l.startswith("질문") else "out", l) for l in O("146-08").split("\n\n")[1].split("\n")]
t = Term(96, 200, 1728, rows, fs=32, title="파이썬", sid="trap")
o.append(t.html())
o.append(t.mark(1, t.find(f"{TOP[BDAY][0][0]:.3f}"), f"{TOP[BDAY][0][0]:.3f}", DOC))
o.append(t.box(2, t.find(f"{CLOSED[0]:.3f}"), f"{CLOSED[0]:.3f}  {CLOSED[1]}", ERR, pad=8))
o.append(t.tag(2, t.find(f"{CLOSED[0]:.3f}"), "생일과 상관없는 문장", ERR))
ry = 200 + t.h + 50
rows_ = [[e(ISL), e(f"{V1:.3f}"), e("정답 문장")], [e(NAME), e(f"{TOP[NAME][0][0]:.3f}"), e("정답 문장")]]
o.append(table(96, ry, 1728, [("다른 질문의 1등", 760), ("점수", 300), ("", 668)], rows_, fs=30, rowh=80, mono_cols=(1,), colors={(0, 1): DOC, (1, 1): DOC}, attrs=rise(3)))
o.append(caption(ry + table_h(rows_, 80) + 36, "그래서 \"0.4점 이상만 쓰기\"처럼 기준 하나를 모든 질문에 쓰면 울릉도의 정답이 빠져요.", 4))
d.save("trap", o, f"생일 질문의 점수를 모두 출력했어요. 1등은 쿠폰 문장으로 맞아요. 그런데 2등은 매달 첫째 월요일에 쉰다는 문장이고 점수가 {CLOSED[0]:.3f}나 돼요. 생일과는 상관없지만 질문의 달에와 문장의 매달이 비슷하고, 둘 다 날짜를 말하고 있어요. 이 점수는 울릉도 질문의 정답 {V1:.3f}이나 각인 질문의 정답 {TOP[NAME][0][0]:.3f}보다 높아요. 만약 0.4점 이상인 문장만 쓰기로 정하면 울릉도의 정답은 빠지고 휴무 문장은 남아요. 그래서 질문이 다르면 점수를 서로 비교하지 않아요. 기준 점수를 꼭 쓰고 싶다면 실제 질문으로 먼저 시험해 봐야 해요. 5강에서 매뉴얼 전체로 다시 확인해요.", part=("p6", "점수와 오류"))

o = d.page("e_models", "6. 점수와 오류", "모델 이름이 틀렸을 때 embed()에서 나는 오류 두 가지")
e3, e4 = O("146-03").strip("`").strip(), O("146-04").strip("`").strip()
t1 = Term(96, 200, 1728, [("cmd", '# ollama.embed(model="qwen9-embedding:0.6b", input=["안녕"])'), ("err", e3)], fs=23, title="이름 오타", sid="e_models", lh=1.9)
t2 = Term(96, 200 + t1.h + 40, 1728, [("cmd", '# ollama.embed(model="qwen3:4b-instruct-2507-q4_K_M", input=["안녕"])'), ("err", e4)], fs=23, title="대화 모델의 이름", sid="e_models", lh=1.9)
o += [t1.html(), t2.html()]
o.append(t1.box(1, 1, "not found (status code: 404)", ERR))
o.append(t1.mark(1, 0, "qwen9", ERR))
o.append(t2.box(2, 1, "does not support embeddings", ERR))
o.append(t2.mark(2, 0, "qwen3:4b-instruct-2507-q4_K_M", ERR))
fx = Code(96, 200 + t1.h + 40 + t2.h + 40, 1728, 'ollama.embed(model="qwen3-embedding:0.6b", input=["안녕"])', title="고치기", lang="py", fs=32, sid="e_models")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(caption(fx.top + fx.h + 44, "다른 임베딩 모델의 벡터가 섞이면 오류 없이 순위만 틀려요. 벡터와 함께 모델 이름을 저장해요.", 3))
d.save("e_models", o, "embed를 호출할 때 자주 만나는 오류예요. 첫 번째는 모델 이름을 잘못 적은 경우예요. 404 not found가 나오면 ollama list에 있는 이름과 비교하고, 목록에 없으면 pull로 받아요. 두 번째는 대화 모델의 이름을 넣은 경우예요. 이 모델은 임베딩을 지원하지 않는다는 501 오류가 와요. 오류가 나지 않아서 더 찾기 어려운 경우도 있어요. 저장한 벡터와 질문 벡터를 서로 다른 임베딩 모델로 만든 경우예요. 숫자 개수가 같으면 오류 없이 계산되고 순위만 엉뚱하게 나와요. 그래서 벡터를 저장할 때 모델 이름과 숫자 개수를 함께 적어 두고, 모델을 바꾸면 저장한 글을 모두 다시 임베딩해요. 화면에는 오류의 마지막 줄만 적었어요.")

# =====================================================================================================================
# part 7: 회사에서 쓰기
# =====================================================================================================================
o = d.page("x_cases", "7. 회사에서 쓰기", "임베딩만으로 만드는 기능 세 가지")
rows_ = [["자주 묻는 질문 연결", "고객의 질문", "저장한 질문 목록에서 가장 가까운 것을 찾아 정해 둔 답을 보여 주기"],
         ["비슷한 리뷰 묶기", "리뷰 문장", "서로 가까운 리뷰끼리 모아서 어떤 불만이 많은지 세기"],
         ["중복 문의 찾기", "새 문의", "가까운 지난 문의를 찾아 담당자에게 함께 보여 주기"]]
o.append(table(96, 210, 1728, [("기능", 400), ("임베딩할 글", 300), ("하는 일", 1028)], rows_, fs=30, rowh=150, colors={(0, 1): Q, (1, 1): Q, (2, 1): Q}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 150) + 50, "대화 모델로 답을 쓰지 않으니, 없는 내용을 지어낼 일도 없어요.", 2))
d.save("x_cases", o, "임베딩은 RAG 말고도 여러 기능에 쓰여요. 자주 묻는 질문과 답을 미리 적어 두고, 고객의 질문과 가장 가까운 것을 찾아 답을 보여 줄 수 있어요. 리뷰를 임베딩해서 가까운 것끼리 모으면 어떤 불만이 많은지 셀 수 있어요. 새 문의가 들어왔을 때 비슷한 지난 문의를 찾아 담당자에게 보여 주면 같은 문제를 다시 조사하지 않아도 돼요. 세 기능 모두 오늘 쓴 embed와 cosine, 정렬만 있으면 만들기 시작할 수 있어요.", part=("p7", "회사에서 쓰기"))

o = d.page("x_next", "7. 회사에서 쓰기", "문서가 많으면 미리 나누고 저장해 둬요")
STEPS = [("조각", DOC, "3강 · 문서 나누기"), ("임베딩", VEC, "오늘 · embed()"), ("벡터 저장소", DB, "4강 · pgvector")]
for k, (h, col, s) in enumerate(STEPS):
    x = 96 + k * 604
    done = "오늘" in s
    o.append(nbox(x, 290, 520, 170, h, col, s, order=1, fs=38, mono=False, fill="#FFFFFF" if done else GROUND, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 528, 375, x + 596, 375, col, 1, 5, 16))
LANE = [("질문", Q, "질문 하나만 embed()"), ("가까운 조각 찾기", DB, "4강 · SQL로 찾기"), ("앞의 세 개", DIST, "5강 · 대화 모델에 넘기기")]
o.append(p(f"position:absolute;left:96px;top:544px;font-size:30px;font-weight:700;color:{SUB}", "질문이 올 때마다", fade(2)))
for k, (h, col, s_) in enumerate(LANE):
    x = 96 + k * 604
    o.append(nbox(x, 600, 520, 170, h, col, s_, order=2, fs=38, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 528, 685, x + 596, 685, col, 2, 5, 16))
o.append(p(f"position:absolute;left:96px;top:234px;font-size:30px;font-weight:700;color:{SUB}", "미리 저장해 두기", fade(1)))
o.append(caption(840, "오늘 코드는 실행할 때마다 문장 여섯 개를 다시 임베딩해요. 저장해 두면 질문 하나만 임베딩하면 돼요.", 2))
d.save("x_next", o, "RAG 전체에서 오늘 만든 부분은 임베딩하기와 가까운 문장 찾기예요. 매뉴얼에서 문장 여섯 개를 직접 골라 코드에 적었고, 실행할 때마다 여섯 개를 모두 다시 임베딩했어요. 실제 매뉴얼은 문단이 18개이고 회사 문서는 조각이 수천 개일 수 있어요. 3강에서는 문서를 어디에서 나눌지 정하고, 4강에서는 조각과 벡터를 PostgreSQL에 저장해요. 그러면 질문이 올 때 질문 하나만 임베딩하고, 가까운 조각은 SQL로 찾아요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
NW = lambda t: f'<span style="white-space:nowrap">{t}</span>'  # noqa: E731  (hyphenated names stay on one line)
d.trouble([[e(e3).replace("'qwen9-embedding:0.6b'", NW("'qwen9-embedding:0.6b'")), "임베딩 모델의 이름이 틀렸거나 받지 않았어요", "ollama list로 이름 확인, " + NW("ollama pull qwen3-embedding:0.6b")],
           [e(e4).replace("`--embeddings`", NW("`--embeddings`")), "대화 모델로 embed()를 호출했어요", "model=\"qwen3-embedding:0.6b\""],
           ["오류는 없는데 순위가 엉뚱해요", "저장한 벡터와 질문 벡터의 모델이 달라요", "같은 임베딩 모델로 모두 다시 만들기"],
           ["상관없는 문장이 함께 나와요", "sorted()로 고르면 항상 세 개가 나와요", "대화 모델이 읽고 고르기 (5강), " + NW("순위 다시 정하기 (6강)")]],
          "위의 두 줄은 모델 이름이 틀렸을 때 나는 오류예요. 아래 두 줄은 오류가 나지 않아서 결과를 보고 알아내야 해요. 특히 임베딩 모델을 바꾼 뒤에 순위가 이상해졌다면, 저장한 벡터를 새 모델로 모두 다시 만들었는지 확인해요. 상관없는 문장이 함께 나오는 것은 고장이 아니에요. 점수가 낮아도 앞의 세 개를 고르게 짰기 때문이에요.", fs=24, rowh=150)
d.recap([("임베딩 모델 받기", "ollama pull", f"ollama pull {EM}", VEC),
         ("문장을 벡터로 바꾸기", "ollama.embed()", 'ollama.embed(model=EM, input=[문장, …])', VEC),
         ("첫 번째 문장의 벡터 꺼내기", "embeddings[0]", "response.embeddings[0]", VEC),
         ("두 문장이 가까운지 계산하기", "cosine(a, b)", "dot / (size_a * size_b)", DIST),
         ("가까운 문장 세 개 고르기", "sorted()", "sorted(scored, reverse=True)[:3]", DIST)],
        "RAG 3강에서는 매뉴얼을 글자 수로 나눌 때와 문단으로 나눌 때 찾은 결과가 어떻게 달라지는지 비교해요.",
        "오늘 쓴 코드를 하는 일별로 정리했어요. 임베딩 모델을 받고, 문장 리스트를 embed에 넣어 벡터 리스트를 받아요. 두 벡터의 방향이 비슷한 정도는 cosine으로 계산해요. 질문마다 점수가 높은 순서로 정렬해서 앞의 몇 개를 골라요. 점수는 같은 질문 안에서만 비교해요. 다음 강의에서는 매뉴얼을 조각으로 나눠요.")
d.cheatsheet("임베딩과 코사인 유사도",
             ("코드", VEC, [("ollama.embed()", "문장 리스트를 벡터 리스트로 바꾸기"), ("embeddings[0]", "첫 번째 문장의 벡터"), ("len(vector)", "벡터의 숫자 개수 (1024)"),
                          ("dot += a[i] * b[i]", "같은 자리끼리 곱해서 더하기 (내적)"), ("math.sqrt(...)", "벡터의 길이 구하기"), ("sorted(reverse=True)", "점수가 높은 순서로 정렬하기")]),
             ("용어", DIST, [("벡터", "숫자 목록 (오늘은 1,024개)"), ("임베딩", "글을 뜻이 담긴 벡터로 바꾸기"), ("코사인 유사도", "방향이 같으면 1, 직각이면 0, 반대면 -1"),
                           ("임베딩 모델", "글을 벡터로 바꾸는 모델"), ("같은 모델", "저장할 때와 질문할 때 모두"), ("점수 비교", "같은 질문 안에서만")]),
             "왼쪽은 오늘 쓴 코드이고 오른쪽은 용어예요. cosine 함수는 3강에서도 그대로 써요. 4강부터는 데이터베이스가 이 계산을 대신해요.", kw=(300, 290))

PARTS = [("Lightbulb", Q, "들어가기", "miss", "big"), ("Code", VEC, "임베딩 만들기", "show", "two_models"), ("Activity", DIST, "가까운 정도 계산하기", "arrows2d", "scale"),
         ("Search", DIST, "가까운 문장 찾기", "sim_code", "rank_all"), ("Link", DOC, "낱말 검색과 비교", "vs_table", "dog"), ("Warning", ERR, "점수와 오류", "trap", "e_models"),
         ("Star", A, "회사에서 쓰기", "x_cases", "x_next")]
WANT = ["cover", "toc", "miss", "big", "show", "embed_code", "embed_out", "two_models", "arrows2d", "cosine_code", "dot_steps", "scale",
        "sim_code", "sim_out", "rank_all", "vs_table", "dog", "trap", "e_models", "x_cases", "x_next", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 낱말 검색이 놓친 질문을 보고 오늘 할 일의 순서를 확인해요. 2파트에서는 임베딩 모델로 문장 하나를 벡터로 바꿔요. 3파트에서는 코사인 유사도를 그림으로 먼저 보고 함수로 계산해요. 4파트에서는 질문 세 개로 가까운 문장을 찾고, 5파트에서 낱말 검색과 비교해요. 6파트는 점수를 읽을 때 조심할 점과 오류, 7파트는 회사에서 쓰는 예예요.")
