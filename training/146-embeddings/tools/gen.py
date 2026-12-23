"""Generates every slide of "임베딩과 유사도" (RAG 2강) and slides/deck.json.

Story: RAG 1강's word search came back empty for "애기 데리고 가도 되나요?". Part 1 shows that miss on six sentences
and the big picture (sentence, embedding model, 1,024 numbers, cosine). Part 2 reads the embedding model with
ollama show, turns one sentence into a vector with ollama.embed() and compares the model with the chat model. Part 3
builds cosine from four small 2D pairs, reads cosine() line by line, shows that qwen3 vectors already have length 1,
and puts the real scores on a -1..1 line. Part 4 runs similarity.py: every question against six sentences, sorted,
the top three. Part 5 puts word search and embeddings side by side and looks at 강아지 and 반려동물. Part 6 is the traps
(a sentence that only shares "달", the wrong first place for 애기) and the two embed() errors. Part 7 is where the
same tool is used at work and what RAG 3·4강 add.

Every terminal line is real: tools/gen_responses.py (README answers, 146-01..04) and tools/gen_slides_extra.py
(146-05..10) ran Ollama 0.40.25 with qwen3-embedding:0.6b (Docker Hub ai/qwen3-embedding:0.6b-q8_0 GGUF) and Python 3.13.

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
RUNN = " 출력은 Ollama 0.40.25와 qwen3-embedding:0.6b로 실제로 받은 결과예요. 모델 파일에 따라 숫자의 끝자리는 조금 달라요."
PYRUN = " 출력은 Python 3.13에서 실제로 실행한 결과예요. 모델을 부르지 않아서 누가 돌려도 같아요."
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
BABY, BDAY, DOG = QS
STROLLER = "유모차는 1층 어디든 들어올 수 있어요."

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
import math as _m
ox, oy = 1110, 770
ends = []
# the drawn angle is the real one: acos(0.306) is about 72 degrees
A0 = 12
for k, (deg, ln, col, lab, lx, ly) in enumerate(((A0, 400, "#F2B66D", "애기 데리고 가도 되나요?", 18, -24), (A0 + _m.degrees(_m.acos(0.306)), 440, "#8FB3FF", "유모차는 1층 어디든…", 22, -24))):
    ang = _m.radians(deg)
    dx, dy = ln * _m.cos(ang), -ln * _m.sin(ang)
    art.append(arrow(ox, oy, ox + dx, oy + dy, col, 1 + k, 6, 22))
    art.append(p(f"position:absolute;left:{ox + dx + lx:.0f}px;top:{oy + dy + ly:.0f}px;font-size:28px;font-weight:700;color:{col};white-space:nowrap", e(lab), fade(1 + k)))
    ends.append((ox + 180 * _m.cos(ang), oy - 180 * _m.sin(ang)))
art.append(f'<div style="position:absolute;left:{ox - 10}px;top:{oy - 10}px;width:20px;height:20px;border-radius:50%;background:#8E97A8"></div>')
(ax_, ay_), (bx_, by_) = ends
art.append(f'<svg{WIPE(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M{ax_:.0f},{ay_:.0f} A180,180 0 0 0 {bx_:.0f},{by_:.0f}" fill="none" stroke="#C4B2FF" stroke-width="6"/></svg>')
mid = _m.radians(A0 + 36)
art.append(p(f"position:absolute;left:{ox + 205 * _m.cos(mid):.0f}px;top:{oy - 205 * _m.sin(mid) - 46:.0f}px;font-family:{MONO};font-size:40px;font-weight:700;color:#C4B2FF", "0.306", fade(3)))
d.cover(["글자 대신", "뜻으로 찾아요"], ["문장을 숫자 1,024개로 바꾸고", "얼마나 같은 쪽인지 재요"], art,
        "RAG 2강이에요. 1강에서 낱말 검색은 애기 데리고 가도 되나요라는 질문에 아무 파일도 못 찾았어요. 오늘은 문장을 숫자 목록으로 바꾸는 임베딩 모델을 써요. 오른쪽 그림처럼 문장 하나가 화살표 하나가 되고, 두 화살표가 얼마나 같은 쪽을 가리키는지를 점수로 재요. 애기 질문과 유모차 문장은 실제로 0.306이 나왔어요. 이 점수가 높은지 낮은지, 다른 문장과 비교하면 어떤지도 오늘 봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("miss", "1. 들어가기", "낱말 검색은 애기와 강아지 질문에서 빈손이에요")
rows = [("you" if l.startswith("질문") else ("err" if "없어요" in l else "out"), l) for l in O("146-09").split("\n")]
t = Term(96, 200, 1728, [("cmd", "# 1강의 낱말 세기를 오늘의 문장 여섯 개에 써 보기")] + rows, fs=44, title="1강 방식 · w in 문장", sid="miss")
o.append(t.html())
o.append(t.box(1, t.find("없어요"), "겹친 낱말이 있는 문장이 없어요.", ERR))
o.append(t.mark(2, t.find("['달에']"), "['달에']", Q))
o.append(t.box(3, t.find("없어요", 1), "겹친 낱말이 있는 문장이 없어요.", ERR))
o.append(caption(200 + t.h + 46, "글자가 같아야만 찾아서, 같은 뜻을 다른 말로 물으면 놓쳐요.", 4))
d.save("miss", o, "1강의 낱말 세기를 오늘 쓸 문장 여섯 개에 그대로 써 봤어요. 애기 데리고 가도 되나요는 겹친 낱말이 없어요. 생일 질문은 달에 하나로 생일 할인 문장을 겨우 찾았어요. 강아지랑 같이 가도 돼요도 빈손이에요. 문장 중에 반려동물이라는 말이 있는데, 강아지와는 글자가 하나도 같지 않으니까요. 오늘은 글자 대신 뜻으로 찾는 방법을 만들고, 같은 질문 세 개로 다시 해 봐요." + PYRUN, part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "문장을 숫자 목록으로 바꾸고, 두 목록이 얼마나 같은 쪽인지 재요")
for k, (txt, col, y) in enumerate(((BABY, Q, 260), (STROLLER, DOC, 470))):
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:600px;font-size:32px;font-weight:700;line-height:1.4;color:{col};word-break:keep-all", e(txt), rise(1)))
    o.append(arrow(720, y + 28, 820, y + 28, GRAY, 1, 4, 14))
    o.append(nbox(830, y - 20, 330, 100, EM, VEC, None, order=1, fs=24))
    o.append(arrow(1170, y + 28, 1250, y + 28, VEC, 2, 4, 14))
    o.append(chip(1260, y + 4, "[숫자 1,024개]", VEC, fade(2), fs=26))
o.append(arrow(1506, 290, 1690, 652, DIST, 3, 4, 14))
o.append(arrow(1506, 500, 1570, 652, DIST, 3, 4, 14))
o.append(nbox(1180, 660, 600, 120, "코사인 유사도", DIST, "같은 자리끼리 곱해 더하고, 두 길이의 곱으로 나눠요", order=3, fs=32, mono=False))
o.append(chip(1350, 830, "0.306", DIST, rise(4), fs=40))
o.append(tag(1532, 860, "다른 문장보다 높으면 뜻이 가까워요", DIST, 4, w=280))
o.append(caption(900, "질문과 문장은 같은 임베딩 모델에 넣어야 숫자끼리 비교할 수 있어요.", 4, x=96, w=1000))
d.save("big", o, "오늘의 큰 그림이에요. 질문 문장과 매뉴얼 문장을 각각 임베딩 모델 qwen3-embedding에 넣어요. 그러면 문장마다 숫자 1,024개짜리 목록이 나와요. 이 목록을 벡터라고 불러요. 뜻이 비슷한 문장은 비슷한 숫자 목록이 나오도록 학습된 모델이에요. 두 목록이 얼마나 같은 쪽을 가리키는지를 코사인 유사도라는 계산으로 재면 점수 하나가 나와요. 애기 질문과 유모차 문장은 0.306이었어요. 이 점수만으로는 높은지 낮은지 몰라서, 다른 문장들의 점수와 비교해 순위를 매겨요.")

# =====================================================================================================================
# part 2: 임베딩 만들기
# =====================================================================================================================
show = [l.rstrip() for l in O("146-05").split("\n")]
show = show[:show.index("") if "" in show else len(show)]
o = d.page("show", "2. 임베딩 만들기", "임베딩 모델을 받으면 숫자 1,024개를 만든다고 적혀 있어요")
c = Code(96, 200, 1728, f"ollama pull {EM}\nollama show {EM}", title="터미널에 칠 것", lang="sh", fs=30, sid="show")
o.append(c.html())
t = Term(96, 200 + c.h + 30, 1728, [("cmd", f"ollama show {EM}")] + out_rows("\n".join(show)), fs=30, title="터미널", sid="show")
o.append(t.html())
o.append(t.mark(1, t.find("embedding length"), "1024", VEC))
o.append(t.tag(1, t.find("embedding length"), "숫자 개수", VEC))
o.append(t.mark(2, t.find("parameters"), "595.78M", TOK))
o.append(t.mark(3, t.find("context length"), "32768", TOK))
o.append(caption(t.top + t.h + 44, "파일은 약 640MB예요. 대화 모델처럼 Qwen3 집안이지만 문장을 숫자로 바꾸는 일만 해요.", 4))
d.save("show", o, "먼저 임베딩 모델을 받아요. ollama pull qwen3-embedding:0.6b예요. 대화 모델을 받을 때와 같은 명령이에요. ollama show로 받은 모델을 보면 embedding length가 1024예요. 문장 하나를 숫자 1,024개로 바꾼다는 뜻이에요. parameters 595.78M은 모델 안의 숫자가 6억 개쯤이라는 뜻이고, 대화 모델 40억 개보다 훨씬 작아요. context length 32768은 한 번에 숫자로 바꿀 수 있는 글의 길이예요. 화면 아래쪽 Capabilities 줄은 이 컴퓨터에서 만든 모델 파일 때문에 다르게 나올 수 있어서 뺐어요." + RUNN, part=("p2", "임베딩 만들기"))

EMB = SRC("embed.py")
o = d.page("embed_code", "2. 임베딩 만들기", "ollama.embed()에 문장 리스트를 주면 벡터 리스트가 와요")
c = Code(96, 200, 1728, EMB, title="embed.py", fs=33, sid="embed_code", lh=1.75)
o.append(c.html())
i_e, i_v = c.find("ollama.embed("), c.find("embeddings[0]")
o.append(c.mark(1, i_e, "model=EMBED_MODEL", VEC))
o.append(c.mark(2, i_e, 'input=["유모차는 1층 어디든 들어올 수 있어요."]', DOC))
o.append(c.under(3, i_v, ".embeddings[0]", VEC))
o.append(c.tag(3, i_v, "문장 하나에 벡터 하나, 그중 첫 번째", VEC))
o.append(caption(200 + c.h + 44, "문장을 여러 개 보내면 벡터도 같은 순서로 여러 개 와요.", 4))
o.append(why("숫자 목록이 있어야 두 문장이 얼마나 가까운지 계산할 수 있어요", 4))
d.save("embed_code", o, "embed.py예요. ollama.chat 대신 ollama.embed를 불러요. model에는 대화 모델이 아니라 임베딩 모델 이름을 줘요. input에는 문장을 리스트로 줘요. 문장 하나여도 대괄호로 감싸요. 여러 문장을 한 리스트로 보내면 한 번에 다 바꿔 줘요. 돌아온 response.embeddings는 문장마다 벡터 하나씩 든 리스트라서, 첫 문장의 벡터는 embeddings[0]이에요.")

E1 = O("146-01").split("\n")
nums = [float(x) for x in E1[1].split("[")[1].rstrip("]").split(",")]
o = d.page("embed_out", "2. 임베딩 만들기", "문장 하나가 소수 1,024개짜리 리스트가 돼요")
t = Term(96, 200, 1728, [("cmd", "uv run src/embed.py")] + out_rows(O("146-01")), fs=34, title="터미널", sid="embed_out")
o.append(t.html())
o.append(t.mark(1, 1, "1024", VEC))
o.append(t.mark(2, 2, E1[1].split(": ", 1)[1], VEC, alpha=0.25))
ay = 200 + t.h + 130  # the zero line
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
o.append(p(f"position:absolute;left:120px;top:{ay + 300}px;font-size:28px;color:{SUB};white-space:nowrap", "앞 다섯 개의 크기를 막대로 그렸어요 (아래로 간 막대는 음수)", fade(3)))
d.save("embed_out", o, "돌려 보면 숫자 개수 1024와 앞 다섯 개가 나와요. 0.001, 0.0057처럼 아주 작은 소수이고, 네 번째처럼 음수도 있어요. 아래 막대는 앞 다섯 개의 크기를 그대로 키워 그린 그림이에요. 숫자 하나하나에 사람이 읽을 뜻이 있지는 않아요. 1,024개가 모여서 문장의 뜻을 나타내요. 그래서 숫자 하나를 보지 않고 두 리스트 전체를 비교해요. 같은 모델에 같은 문장을 넣으면 늘 같은 숫자가 나와요." + RUNN)

LS = O("146-10").split("\n")
ls_rows = [("cmd", "ollama list"), ("out", LS[0].rstrip())] + [("out", l.rstrip()) for l in LS[1:] if l.startswith(("qwen3-embedding", "qwen3:4b"))]
o = d.page("two_models", "2. 임베딩 만들기", "임베딩 모델은 답을 쓰지 않고 숫자만 돌려줘요")
t = Term(96, 200, 1728, ls_rows, fs=fit_fs(ls_rows, 1728, 28), title="터미널 · 오늘 쓰는 두 모델만", sid="two_models")
o.append(t.html())
o.append(t.mark(1, t.find("qwen3-embedding"), "639 MB", VEC))
o.append(t.mark(1, t.find("qwen3:4b"), "2.5 GB", A))
ty = 200 + t.h + 60
rows_ = [["qwen3:4b-instruct-2507-q4_K_M", "ollama.chat()", "글 (모델의 답)"], [EM, "ollama.embed()", "숫자 1,024개"]]
o.append(table(96, ty, 1728, [("모델", 700), ("부르는 함수", 480), ("돌려주는 것", 548)], rows_, fs=30, rowh=100, mono_cols=(0, 1),
               colors={(0, 2): A, (1, 2): VEC}, attrs=STAGGER(2, 90)))
o.append(caption(ty + table_h(rows_, 100) + 40, "RAG에서는 찾을 때 임베딩 모델, 답할 때 대화 모델, 둘 다 써요.", 3))
d.save("two_models", o, "오늘부터 모델 두 개를 같이 써요. ollama list로 보면 대화 모델은 2.5GB, 임베딩 모델은 639MB예요. 대화 모델은 ollama.chat으로 불러서 글로 된 답을 받아요. 임베딩 모델은 ollama.embed로 불러서 숫자 목록을 받아요. 임베딩 모델에게 질문을 보내도 답을 써 주지 않아요. RAG에서는 맞는 조각을 찾을 때 임베딩 모델을, 찾은 조각으로 답을 쓸 때 대화 모델을 써요. 강사 컴퓨터에 받아 둔 다른 모델 줄은 빼고 보여 줬어요." + RUNN)

# =====================================================================================================================
# part 3: 가깝다는 뜻
# =====================================================================================================================
TOY = O("146-06").split("\n")
PAIRS = [((3, 4), (6, 8), 18), ((3, 4), (4, 3), 30), ((1, 0), (0, 1), 140), ((1, 0), (-1, 0), 140)]
o = d.page("arrows2d", "3. 가깝다는 뜻", "같은 쪽이면 1, 직각이면 0, 반대쪽이면 -1이에요")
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
t = Term(96, 680, 1728, [("cmd", "# similarity.py의 cosine()에 작은 벡터를 넣어 봤어요")] + rows, fs=24, title="파이썬", sid="arrows2d")
o.append(t.html())
d.save("arrows2d", o, "숫자 1,024개는 그림으로 못 그리니까 숫자 두 개짜리 벡터로 먼저 봐요. 숫자 두 개는 평면의 화살표 하나예요. 첫 칸의 3, 4와 6, 8은 길이는 두 배 차이지만 같은 쪽을 가리켜서 1이에요. 둘째 칸은 조금 벌어져서 0.96이에요. 셋째 칸처럼 직각이면 0, 넷째 칸처럼 반대쪽이면 -1이에요. 이렇게 길이는 빼고 방향만 비교하는 점수가 코사인 유사도예요. 아래 터미널은 오늘 쓸 cosine 함수에 이 벡터들을 넣어 실제로 계산한 값이에요. 임베딩도 똑같이 1,024개짜리 화살표의 방향을 비교해요." + PYRUN, part=("p3", "가깝다는 뜻"))

COS = SRC("similarity.py")
COS = COS[COS.index("def cosine"):COS.index("SENTENCES")].rstrip()
o = d.page("cosine_code", "3. 가깝다는 뜻", "같은 자리끼리 곱해 더하고, 두 길이의 곱으로 나눠요")
c = Code(96, 200, 1728, COS, title="similarity.py", fs=44, sid="cosine_code")
o.append(c.html())
i_dot, i_sa, i_ret = c.find("for i in range"), c.find("size_a ="), c.find("return")
o.append(c.lsp(1, i_dot, 2))
o.append(c.tag(1, i_dot, "같은 자리끼리 곱해서 더해요", DIST))
o.append(c.lsp(2, i_sa, 2))
o.append(c.tag(2, i_sa, "화살표의 길이", DIST))
o.append(c.lsp(3, i_ret))
o.append(c.tag(3, i_ret, "길이를 나눠서 방향만 남겨요", DIST))
o.append(lspot_off(4))
o.append(caption(200 + c.h + 50, "파이썬 프로그래밍 7강의 for와 합 쌓기, 12강의 컴프리헨션만으로 만들어요.", 4))
d.save("cosine_code", o, "코사인 유사도를 함수로 직접 만들어요. 먼저 dot에 0.0을 넣고, for와 range로 같은 자리의 숫자끼리 곱해서 더해요. 이 값을 내적이라고 불러요. 다음으로 각 벡터의 길이를 구해요. 숫자를 제곱해 모두 더하고 math.sqrt로 제곱근을 구해요. 마지막에 내적을 두 길이의 곱으로 나누면 길이의 영향이 빠지고 방향만 남아요. 그게 앞 장의 1, 0.96, 0, -1이에요. numpy 같은 패키지를 쓰면 한 줄이지만, 오늘은 무슨 계산인지 보려고 직접 써요.")

E7 = O("146-07").split("\n")
o = d.page("dot_steps", "3. 가깝다는 뜻", "qwen3 임베딩은 길이가 1이라 곱해 더한 값이 곧 점수예요")
t = Term(96, 200, 1728, [("cmd", "# 애기 질문과 유모차 문장으로 cosine()의 중간값 찍기")] + [("you" if l.startswith("질문:") else "out", l) for l in E7], fs=34, title="파이썬", sid="dot_steps")
o.append(t.html())
v_dot, v_a, v_b, v_c = (l.split(": ")[1] for l in E7[2:6])
o.append(t.mark(1, t.find("곱해서 더한 값"), v_dot, DIST))
o.append(t.mark(2, t.find("질문 길이"), v_a, TOK))
o.append(t.mark(2, t.find("문장 길이"), v_b, TOK))
o.append(t.mark(3, t.find("코사인"), v_c, DIST))
fy = 200 + t.h + 70
o.append(p(f"position:absolute;left:96px;top:{fy}px;width:1728px;font-family:{MONO};font-size:56px;font-weight:700;color:{INK};white-space:nowrap",
           f'<span style="color:{DIST}">{v_dot}</span> ÷ (<span style="color:{TOK}">{v_a}</span> × <span style="color:{TOK}">{v_b}</span>) = <span style="color:{DIST}">{v_c}</span>', rise(4)))
o.append(caption(fy + 130, "다른 임베딩 모델은 길이가 1이 아닐 수 있어서, 함수의 나누기는 그대로 둬요.", 4))
d.save("dot_steps", o, f"실제 벡터로 cosine 안의 값을 하나씩 찍었어요. 애기 질문과 유모차 문장을 같은 자리끼리 곱해서 더하면 {v_dot}이에요. 그런데 두 벡터의 길이가 모두 {v_a}이에요. qwen3-embedding은 벡터의 길이를 1로 맞춰서 돌려줘요. 그래서 1 곱하기 1로 나눠도 그대로 {v_c}이에요. 길이가 1로 맞춰진 벡터는 곱해서 더하기만 해도 코사인과 같아요. 다른 임베딩 모델은 길이가 1이 아닐 수 있으니, 함수는 나누기까지 그대로 둬요." + RUNN)

o = d.page("scale", "3. 가깝다는 뜻", "실제 문장 점수는 0과 1 사이 좁은 곳에 몰려요")
L0, L1, LY = 160, 1760, 480
X = lambda v: L0 + (v + 1) / 2 * (L1 - L0)  # noqa: E731
o.append(f'<div{WIPE(1)} style="position:absolute;left:{L0}px;top:{LY}px;width:{L1 - L0}px;height:4px;background:{INK}"></div>')
for v, lab, lx, al in ((-1, "-1 반대쪽", L0 - 2, "left"), (0, "0 상관없음", X(0) - 260, "right"), (1, "1 같은 쪽", L1 - 298, "right")):
    o.append(f'<div{fade(1)} style="position:absolute;left:{X(v) - 2:.0f}px;top:{LY - 20}px;width:4px;height:44px;background:{INK}"></div>')
    o.append(p(f"position:absolute;left:{lx:.0f}px;top:{LY + 40}px;width:300px;text-align:{al};font-size:32px;font-weight:700;color:{SUB}", lab, fade(1)))
bs = ALL[BDAY]
for k, (v, s) in enumerate(bs):
    o.append(f'<div{rise(2)}{DELAY(k * 60)} style="position:absolute;left:{X(v) - 13:.0f}px;top:{LY - 11}px;width:26px;height:26px;box-sizing:border-box;border-radius:50%;border:3px solid {GROUND};background:{DIST if k else DOC}"></div>')
lo, hi = min(v for v, _ in bs), max(v for v, _ in bs)
o.append(outline(3, X(lo) - 20, LY - 100, X(hi) - X(lo) + 40, 200, DIST, 3, 16, dash=True))
o.append(tag(X(lo) - 20, LY - 140, e(f"생일 질문과 여섯 문장: {lo:.3f} ~ {hi:.3f}"), DIST, 3, size=36, lead=False))
o.append(arrow(X(hi), LY + 200, X(hi), LY + 26, DOC, 4, 4, 16))
o.append(tag(X(hi) - 155, LY + 230, e(f"{hi:.3f} 생일 할인 문장"), DOC, 4, size=36, lead=False))
o.append(caption(830, "점수 하나만 보고 높다, 낮다를 정하지 않아요. 같은 질문의 다른 문장들과 순위를 비교해요.", 4))
d.save("scale", o, f"점수가 가질 수 있는 범위는 -1부터 1까지예요. 생일 질문과 여섯 문장의 실제 점수를 이 선 위에 찍었어요. 모두 {lo:.3f}에서 {hi:.3f} 사이, 0과 1 사이의 좁은 곳에 몰려 있어요. 실제 문장끼리는 반대쪽을 가리키는 일이 거의 없어요. 그래서 0.3이면 낮다, 0.6이면 높다처럼 점수만 보고 판단하지 않아요. 모델마다 점수가 몰리는 곳도 달라요. 같은 질문에 대한 여러 문장의 점수를 줄 세워서, 위에서부터 고르는 게 다음 파트예요." + RUNN)

# =====================================================================================================================
# part 4: 문장 찾기
# =====================================================================================================================
SIM = SRC("similarity.py")
SIM = SIM[SIM.index("SENTENCES = ["):]
o = d.page("sim_code", "4. 문장 찾기", "질문마다 여섯 문장과 점수를 매기고 높은 순으로 세워요")
c = Code(96, 200, 1728, SIM, title="similarity.py", fs=20, sid="sim_code")
o.append(c.html())
i_b, i_q, i_s, i_top = c.find("sentence_vectors ="), c.find("q_vector ="), c.find("sorted("), c.find("[:3]")
o.append(c.lsp(1, i_b))
o.append(c.tag(1, i_b, "문장 여섯 개를 한 번에", VEC))
o.append(c.lsp(2, i_q))
o.append(c.tag(2, i_q, "질문도 같은 모델로", Q))
o.append(c.lsp(3, i_s))
o.append(c.tag(3, i_s, "튜플의 첫 칸, 점수로 줄 세우기", DIST))
o.append(c.lsp(4, i_top))
o.append(c.tag(4, i_top, "위에서 세 개만", DIST))
o.append(lspot_off(5))
d.save("sim_code", o, "similarity.py의 뒷부분이에요. 매뉴얼에서 고른 문장 여섯 개와 질문 세 개가 있어요. 문장 여섯 개는 리스트째 embed에 넘겨서 한 번에 벡터로 바꿔요. 질문은 하나씩 같은 임베딩 모델로 바꿔요. 질문 벡터와 문장 벡터마다 cosine을 계산해서 점수와 문장을 튜플로 모아요. 1강의 max처럼 튜플은 첫 칸부터 비교하니, sorted에 reverse=True를 주면 점수가 높은 순으로 서요. 그중 위에서 세 개만 찍어요. 이 부분은 모두 if __name__ == \"__main__\" 아래에 있어요. 다른 파일에서 cosine만 불러다 쓸 때는 모델을 부르지 않아요.", part=("p4", "문장 찾기"))

o = d.page("sim_out", "4. 문장 찾기", "생일과 강아지는 1등이 맞고, 애기는 2등에 있어요")
rows = [("cmd", "uv run src/similarity.py")] + [("you" if l.startswith("질문") else "out", l) for l in O("146-02").split("\n")]
t = Term(96, 200, 1728, rows, fs=27, title="터미널", sid="sim_out")
o.append(t.html())
o.append(t.mark(1, t.find("0.623"), "0.623  " + TOP[BDAY][0][1], DOC))
o.append(t.mark(2, t.find("0.449"), "0.449  " + TOP[DOG][0][1], DOC))
o.append(t.box(3, t.find("0.319"), "0.319  " + TOP[BABY][0][1], ERR, pad=6))
o.append(t.mark(4, t.find("0.306"), "0.306  " + STROLLER, DOC))
o.append(t.tag(4, t.find("0.306"), "정답은 2등", DOC))
d.save("sim_out", o, "돌려 보면 질문마다 점수가 높은 문장 세 개가 나와요. 생일 질문은 생일 할인 문장이 0.623으로 크게 앞서요. 생일인과 생일이는 글자가 달라도 찾았어요. 강아지 질문은 반려동물 문장이 0.449로 1등이에요. 낱말 검색이 못 찾은 질문이에요. 애기 질문은 아쉽게도 도장 문장이 0.319로 1등이고, 맞는 유모차 문장은 0.306으로 2등이에요. 다음 장에서 이 차이를 자세히 봐요." + RUNN)

o = d.page("rank_all", "4. 문장 찾기", "애기 질문은 1등과 2등이 0.013 차이예요")
rk = ALL[BABY]
SCb = 1700
for k, (v, s) in enumerate(rk):
    y = 220 + k * 96 + (40 if k >= 3 else 0)
    hot = s == STROLLER
    o.append(p(f"position:absolute;left:96px;top:{y + 6}px;width:820px;font-size:26px;font-weight:{700 if hot or k == 0 else 400};color:{DOC if hot else (INK if k < 3 else GRAY)};white-space:nowrap", e(s), fade(1)))
    o.append(f'<div{WIPE(1)}{DELAY(k * 70)} style="position:absolute;left:940px;top:{y}px;width:{v * SCb:.0f}px;height:52px;border-radius:8px;background:{DOC if hot else (DIST if k < 3 else "#CFC6EA")}"></div>')
    o.append(p(f"position:absolute;left:{940 + v * SCb + 16:.0f}px;top:{y + 6}px;font-family:{MONO};font-size:28px;font-weight:700;color:{DIST}", f"{v:.3f}", fade(1)))
o.append(box(2, 82, 218, sw(rk[0][1], 26, True) + 28, 56, ERR, 4, 10))
cut = 220 + 3 * 96 + 8
o.append(f'<div{fade(3)} style="position:absolute;left:96px;top:{cut}px;width:1728px;height:0;border-top:4px dashed {DIST}"></div>')
o.append(label(1700, cut, "scored[:3]", DIST, 3, size=26))
o.append(caption(220 + 6 * 96 + 70, "1등 하나만 쓰면 틀려요. 위에서 몇 개를 같이 모델에게 넘기면 정답 문장도 들어가요.", 4))
d.save("rank_all", o, f"애기 질문의 여섯 점수를 모두 줄 세웠어요. 1등 도장 문장은 {rk[0][0]:.3f}, 2등 유모차 문장은 {rk[1][0]:.3f}이에요. 0.013 차이라서 사실상 비긴 거예요. 임베딩도 틀릴 수 있어요. 애기라는 말이 매뉴얼 문장과 덜 닮았고, 짧은 질문이라 뜻을 잡을 단서가 적어요. 그래서 1등 하나만 쓰지 않고 점선 위의 세 개를 가져와 모델에게 넘겨요. 세 개 안에는 유모차 문장도, 반려동물 문장도 들어 있어서 모델이 읽고 맞는 것을 골라 답해요. 이 방법은 5강에서 만들어요." + RUNN)

# =====================================================================================================================
# part 5: 낱말 검색과 비교
# =====================================================================================================================
kw = {}
cur = None
for l in O("146-09").split("\n"):
    if l.startswith("질문: "):
        cur = l[4:]
    elif l.strip() and cur:
        kw[cur] = "없음" if "없어요" in l else "'달에' 1개로 " + l.strip().split("  ", 1)[1][:8] + "…"
o = d.page("vs_table", "5. 낱말 검색과 비교", "같은 질문 세 개를 두 방법으로 찾아 비교해요")
rows_ = []
for q in QS:
    v, s = TOP[q][0]
    rows_.append([e(q), e(kw[q]), e(f"{v:.3f} {s[:14]}…")])
o.append(table(96, 210, 1728, [("질문", 560), ("낱말 검색 1등", 520), ("임베딩 1등", 648)], rows_, fs=30, rowh=150,
               colors={(0, 0): Q, (1, 0): Q, (2, 0): Q, (0, 1): ERR, (2, 1): ERR, (0, 2): ERR, (1, 2): DOC, (2, 2): DOC}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 150) + 50, "임베딩은 셋 중 둘을 1등으로, 애기도 2등으로 찾았어요. 낱말 검색은 하나를 겨우 찾았어요.", 2))
d.save("vs_table", o, "같은 질문 세 개를 1강의 낱말 검색과 오늘의 임베딩으로 찾은 결과를 한 표에 모았어요. 낱말 검색은 애기와 강아지에서 빈손이고, 생일은 달에라는 글자 하나로 찾았어요. 임베딩은 생일과 강아지에서 맞는 문장이 1등이에요. 애기는 1등이 틀렸지만 맞는 문장이 2등에 있어요. 낱말 검색은 아예 후보가 없었으니, 위에서 세 개를 가져오는 방법이면 임베딩만 정답을 넘겨줄 수 있어요. 낱말 검색이 더 나은 경우도 있어요. 상품 코드처럼 글자가 딱 맞아야 하는 값이에요. 6강에서 두 방법을 섞어요.", part=("p5", "낱말 검색과 비교"))

o = d.page("dog", "5. 낱말 검색과 비교", "강아지와 반려동물은 한 글자도 안 겹쳐도 1등이에요")
words = DOG.replace("?", "").split()
pet = TOP[DOG][0][1]
o.append(p(f"position:absolute;left:96px;top:205px;font-size:26px;font-weight:700;color:{SUB}", "질문 낱말"))
xs = 96
for k, w in enumerate(words):
    cw = sw(w, 34, True) + 46
    o.append(p(f"position:absolute;left:{xs:.0f}px;top:250px;padding:8px 20px;border-radius:12px;background:#FFFFFF;border:3px solid {Q};font-size:34px;font-weight:700;color:{Q};white-space:nowrap",
               e(w), rise(1) + DELAY(k * 70)))
    o.append(p(f"position:absolute;left:{xs:.0f}px;top:330px;width:{cw:.0f}px;display:flex;justify-content:center;white-space:nowrap;font-size:24px;font-weight:700;color:{ERR}", "문장에 없음" if w not in pet else "있음", fade(1)))
    xs += cw + 28
o.append(p(f"position:absolute;left:96px;top:420px;width:1728px;font-size:40px;font-weight:700;line-height:1.4;color:{DOC};word-break:keep-all", e(pet), rise(2)))
dg = ALL[DOG]
for k, (v, s) in enumerate(dg[:3]):
    y = 560 + k * 100
    o.append(p(f"position:absolute;left:96px;top:{y + 6}px;width:820px;font-size:26px;font-weight:{700 if k == 0 else 400};color:{DOC if k == 0 else SUB};white-space:nowrap", e(s), fade(3)))
    o.append(f'<div{WIPE(3)}{DELAY(k * 80)} style="position:absolute;left:940px;top:{y}px;width:{v * SCb:.0f}px;height:52px;border-radius:8px;background:{DOC if k == 0 else "#CFC6EA"}"></div>')
    o.append(p(f"position:absolute;left:{940 + v * SCb + 16:.0f}px;top:{y + 6}px;font-family:{MONO};font-size:28px;font-weight:700;color:{DIST}", f"{v:.3f}", fade(3)))
o.append(caption(890, f"1등과 2등이 {dg[0][0] - dg[1][0]:.3f} 차이로 벌어졌어요. 애기 질문의 0.013과 비교해 보세요.", 4))
d.save("dog", o, f"강아지랑 같이 가도 돼요의 낱말 네 개는 반려동물 문장에 하나도 없어요. 그런데도 임베딩 점수는 {dg[0][0]:.3f}로 1등이고, 2등인 치즈 케이크 문장보다 {dg[0][0] - dg[1][0]:.3f}나 높아요. 임베딩 모델이 많은 글을 학습하면서 강아지가 반려동물의 한 종류라는 것을 숫자에 담았기 때문이에요. 애기 질문에서는 1등과 2등이 0.013 차이였던 것과 비교해 보세요. 차이가 크면 모델이 자신 있게 고른 것이고, 작으면 헷갈린 거예요. 그래서 7강에서는 점수 차이도 같이 봐요." + RUNN)

# =====================================================================================================================
# part 6: 함정과 오류
# =====================================================================================================================
o = d.page("trap", "6. 함정과 오류", "\"달\"이 겹친 휴무 문장이 0.446으로 2등이에요")
rows = [("cmd", "# 생일 질문과 여섯 문장의 점수 전부")] + [("you" if l.startswith("질문") else "out", l) for l in O("146-08").split("\n\n")[1].split("\n")]
t = Term(96, 200, 1728, rows, fs=44, title="파이썬", sid="trap")
o.append(t.html())
o.append(t.mark(1, t.find("0.623"), "0.623", DOC))
o.append(t.box(2, t.find("0.446"), "매달 첫째 월요일은 정기 휴무예요.", ERR, pad=8))
o.append(t.tag(2, t.find("0.446"), "생일과 상관없어요", ERR))
o.append(caption(200 + t.h + 50, "임베딩은 주제나 낱말이 조금 닮은 문장에도 점수를 줘요. 그래서 찾은 조각을 모델이 한 번 더 읽고 골라요.", 3))
d.save("trap", o, "생일 질문의 점수를 여섯 개 다 찍었어요. 1등은 생일 할인 문장으로 맞아요. 그런데 2등이 매달 첫째 월요일은 정기 휴무예요이고 0.446이에요. 생일과는 상관없는 문장인데, 질문의 달에와 문장의 매달이 닮았고 날짜 이야기라는 점도 비슷해요. 임베딩은 뜻을 숫자로 담지만, 주제가 비슷하거나 낱말이 조금 겹치면 점수를 꽤 줘요. 이런 문장이 위에서 세 개 안에 들어오면 모델에게 함께 넘어가요. 5강에서 모델이 맞는 조각만 골라 쓰게 하고, 6강에서 다시 순위를 매기는 방법을 배워요." + RUNN, part=("p6", "함정과 오류"))

o = d.page("e_models", "6. 함정과 오류", "이름이 틀리거나 대화 모델이면 embed()가 거절해요")
e3, e4 = O("146-03").strip("`").strip(), O("146-04").strip("`").strip()
t1 = Term(96, 200, 1728, [("cmd", '# ollama.embed(model="qwen9-embedding:0.6b", input=["안녕"])'), ("err", e3)], fs=23, title="이름 오타", sid="e_models", lh=1.9)
t2 = Term(96, 200 + t1.h + 40, 1728, [("cmd", '# ollama.embed(model="qwen3:4b-instruct-2507-q4_K_M", input=["안녕"])'), ("err", e4)], fs=23, title="대화 모델에 embed()", sid="e_models", lh=1.9)
o += [t1.html(), t2.html()]
o.append(t1.box(1, 1, "not found (status code: 404)", ERR))
o.append(t1.mark(1, 0, "qwen9", ERR))
o.append(t2.box(2, 1, "does not support embeddings", ERR))
o.append(t2.mark(2, 0, "qwen3:4b-instruct-2507-q4_K_M", ERR))
fx = Code(96, 200 + t1.h + 40 + t2.h + 40, 1728, 'ollama.embed(model="qwen3-embedding:0.6b", input=["안녕"])', title="고치기", lang="py", fs=32, sid="e_models")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(caption(fx.top + fx.h + 44, "저장할 때와 찾을 때 같은 임베딩 모델을 써요. 모델을 바꾸면 저장한 벡터를 모두 다시 만들어요.", 3))
d.save("e_models", o, "embed를 부를 때 자주 만나는 오류 두 개예요. 위는 모델 이름에 오타가 있을 때예요. 404 not found가 나오면 ollama list로 받아 둔 이름을 확인하고, 없으면 pull로 받아요. 아래는 임베딩 모델 대신 대화 모델 이름을 넣었을 때예요. 이 대화 모델 파일은 임베딩을 지원하지 않는다고 501을 돌려줘요. 그리고 저장해 둔 벡터와 질문 벡터는 꼭 같은 임베딩 모델로 만들어요. 다른 모델의 숫자끼리는 자리마다 뜻이 달라서 비교할 수 없어요. 두 화면 모두 Traceback의 마지막 줄만 보여 줬어요." + RUNN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("x_cases", "7. 실제 상황", "답을 쓰지 않아도 임베딩만으로 하는 일이 많아요")
rows_ = [["자주 묻는 질문 연결", "손님 질문", "FAQ 질문 목록과 비교해 가장 가까운 답 보여 주기"],
         ["비슷한 리뷰 묶기", "리뷰 문장", "서로 점수가 높은 리뷰끼리 모아 어떤 불만이 많은지 보기"],
         ["중복 문의 찾기", "새 문의", "지난 문의와 비교해 같은 문제인지 담당자에게 알려 주기"]]
o.append(table(96, 210, 1728, [("하는 일", 400), ("임베딩할 것", 300), ("어떻게", 1028)], rows_, fs=30, rowh=150, colors={(0, 1): Q, (1, 1): Q, (2, 1): Q}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 150) + 50, "셋 다 대화 모델을 부르지 않아서 빠르고, 같은 입력에 늘 같은 결과가 나와요.", 2))
d.save("x_cases", o, "임베딩은 RAG의 찾기 칸 말고도 혼자 많이 쓰여요. 손님 질문을 자주 묻는 질문 목록과 비교해서 가장 가까운 질문의 답을 바로 보여 줄 수 있어요. 리뷰를 모두 임베딩해서 서로 점수가 높은 것끼리 묶으면 어떤 불만이 많은지 한눈에 보여요. 새 문의가 들어오면 지난 문의와 비교해서 이미 처리한 문제인지 담당자에게 알려 줄 수도 있어요. 셋 다 오늘 만든 embed와 cosine, 줄 세우기면 돼요. 대화 모델을 부르지 않으니 빠르고, 같은 입력에 늘 같은 결과가 나와요.", part=("p7", "실제 상황"))

o = d.page("x_next", "7. 실제 상황", "매뉴얼 전체를 찾으려면 나누고 저장해 둬야 해요")
STEPS = [("조각", DOC, "3강 · 어디서 자를까"), ("숫자로", VEC, "오늘 · embed()"), ("벡터 저장소", DB, "4강 · pgvector")]
for k, (h, col, s) in enumerate(STEPS):
    x = 96 + k * 604
    done = "오늘" in s
    o.append(nbox(x, 290, 520, 170, h, col, s, order=1, fs=38, mono=False, fill="#FFFFFF" if done else GROUND, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 528, 375, x + 596, 375, col, 1, 5, 16))
LANE = [("질문", Q, "질문 하나만 embed()"), ("가까운 조각 찾기", DB, "4강 · SQL이 찾아요"), ("위에서 세 개", DIST, "5강 · 모델에게 넘겨요")]
o.append(p(f"position:absolute;left:96px;top:544px;font-size:30px;font-weight:700;color:{SUB}", "4강부터 질문이 올 때", fade(2)))
for k, (h, col, s_) in enumerate(LANE):
    x = 96 + k * 604
    o.append(nbox(x, 600, 520, 170, h, col, s_, order=2, fs=38, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 528, 685, x + 596, 685, col, 2, 5, 16))
o.append(p(f"position:absolute;left:96px;top:234px;font-size:30px;font-weight:700;color:{SUB}", "미리 한 번", fade(1)))
o.append(caption(840, "오늘은 고른 문장 여섯 개를 실행할 때마다 임베딩했어요. 매뉴얼이 크면 조각으로 나눠 미리 저장해 두고 질문만 임베딩해요.", 2))
d.save("x_next", o, "1강에서 본 RAG 그림에서 오늘 만든 칸은 숫자로 바꾸기와 가까운 것 찾기예요. 오늘은 매뉴얼에서 문장 여섯 개를 골라 손으로 리스트에 적었고, 실행할 때마다 다시 임베딩했어요. 진짜 매뉴얼은 문단이 18개이고, 회사 문서라면 수천 개예요. 그래서 3강에서 문서를 어디서 자를지 정하고, 4강에서 조각과 벡터를 pgvector에 저장해 둬요. 그러면 질문이 올 때는 질문 하나만 임베딩하고, 가까운 조각은 데이터베이스가 SQL로 찾아 줘요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
NW = lambda t: f'<span style="white-space:nowrap">{t}</span>'  # noqa: E731  (hyphenated names stay on one line)
d.trouble([[e(e3).replace("'qwen9-embedding:0.6b'", NW("'qwen9-embedding:0.6b'")), "임베딩 모델 이름이 틀렸거나 받지 않았어요", "ollama list로 이름 확인, " + NW("ollama pull qwen3-embedding:0.6b")],
           [e(e4).replace("`--embeddings`", NW("`--embeddings`")), "대화 모델에 embed()를 불렀어요", "model=\"qwen3-embedding:0.6b\""],
           ["점수가 모두 낮고 순위가 이상해요", "저장한 벡터와 질문 벡터의 모델이 달라요", "같은 임베딩 모델로 모두 다시 만들기"],
           ["1등이 엉뚱한 문장이에요", "주제만 비슷한 문장이 앞섰어요", "위에서 몇 개를 같이 넘기기 (5강), " + NW("다시 순위 매기기 (6강)")]],
          "오늘 만난 오류와 이상한 결과예요. 위 두 줄은 실제 오류 메시지라 그대로 찾으면 돼요. 아래 두 줄은 오류는 없지만 결과가 이상할 때예요. 특히 모델을 바꿨다면 저장해 둔 벡터를 모두 다시 만들어야 해요.", fs=24, rowh=150)
d.recap([("임베딩 모델 받기", "ollama pull", f"ollama pull {EM}", VEC),
         ("문장을 벡터로", "ollama.embed()", 'ollama.embed(model=EM, input=[문장, …])', VEC),
         ("첫 문장의 벡터", "embeddings[0]", "response.embeddings[0]", VEC),
         ("두 문장이 가까운지", "cosine(a, b)", "dot / (size_a * size_b)", DIST),
         ("가까운 문장 고르기", "sorted()", "sorted(scored, reverse=True)[:3]", DIST)],
        "RAG 3강에서는 매뉴얼을 어디서 자를지 정해요. 글자 수로 자를 때와 문단으로 자를 때 찾기 결과가 어떻게 달라지는지 봐요.",
        "오늘 한 것을 언제 쓰는지로 정리해요. 임베딩 모델을 pull로 받고, ollama.embed에 문장 리스트를 주면 벡터 리스트가 와요. 두 벡터가 얼마나 같은 쪽인지는 cosine으로 재요. 질문마다 점수를 매겨 높은 순으로 세우고 위에서 몇 개를 골라요. 다음 강의에서는 매뉴얼을 조각으로 나누는 방법을 봐요.")
d.cheatsheet("임베딩과 코사인 유사도",
             ("코드", VEC, [("ollama.embed()", "문장 리스트를 벡터 리스트로"), ("embeddings[0]", "첫 문장의 벡터"), ("len(vector)", "숫자 개수 (1024)"),
                          ("dot += a[i] * b[i]", "같은 자리끼리 곱해서 더하기"), ("math.sqrt(...)", "벡터의 길이"), ("sorted(reverse=True)", "점수가 높은 순")]),
             ("낱말", DIST, [("임베딩", "문장의 뜻을 숫자 목록으로"), ("벡터", "숫자 목록 (오늘은 1,024개)"), ("코사인 유사도", "1 같은 쪽, 0 상관없음, -1 반대"),
                           ("임베딩 모델", "숫자만 돌려줘요, 답은 안 써요"), ("같은 모델", "저장과 질문은 같은 모델로"), ("위에서 몇 개", "1등이 틀릴 수 있어서")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 오늘 배운 낱말이에요. 코사인 함수는 다음 강의에서도 그대로 가져다 써요. 4강부터는 이 계산을 데이터베이스가 대신 해 줘요.", kw=(300, 290))

PARTS = [("Lightbulb", Q, "들어가기", "miss", "big"), ("Code", VEC, "임베딩 만들기", "show", "two_models"), ("Activity", DIST, "가깝다는 뜻", "arrows2d", "scale"),
         ("Search", DIST, "문장 찾기", "sim_code", "rank_all"), ("Link", DOC, "낱말 검색과 비교", "vs_table", "dog"), ("Warning", ERR, "함정과 오류", "trap", "e_models"),
         ("Star", A, "실제 상황", "x_cases", "x_next")]
WANT = ["cover", "toc", "miss", "big", "show", "embed_code", "embed_out", "two_models", "arrows2d", "cosine_code", "dot_steps", "scale",
        "sim_code", "sim_out", "rank_all", "vs_table", "dog", "trap", "e_models", "x_cases", "x_next", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 낱말 검색이 놓친 질문과 오늘의 큰 그림이에요. 2파트는 임베딩 모델을 받아 문장 하나를 벡터로 바꿔요. 3파트는 화살표 두 개로 코사인 유사도를 이해하고 직접 계산해요. 4파트는 질문마다 문장 여섯 개를 줄 세워요. 5파트는 낱말 검색과 비교하고, 6파트는 함정과 오류, 7파트는 실제로 쓰는 곳과 다음 강의로 가는 길이에요.")
