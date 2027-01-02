"""Generates every slide of "LLM은 어떻게 답을 만드나요" (LLM API와 프롬프팅 1강) and slides/deck.json.

Story: two support agents ask the same question and get two different answers, and the model tells them pickup-counter hours it was
never given. Part 1 sets up the puzzle and the big picture (text, tokens, a table of next-token chances, a pick, append and repeat).
Part 2 checks the model pulled in 180 and asks from the terminal. Part 3 counts tokens with --verbose and shows the real tokens of one
answer. Part 4 opens the candidates of one step (logprobs) and turns temperature. Part 5 is the context window (ollama show and ollama
ps) and the made-up hours. Part 6 compares with a search engine and a function, then the two errors. Part 7 is two real jobs: three
product blurbs and a price that must be exact.

Every terminal line is real: tools/gen_responses.py (README answers, 138-01..12) and tools/gen_slides_extra.py
(138-13..18) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M on a Linux server (4 CPUs, 2027-01-02).
138-01, 138-09, 138-10 and 138-14 came from the instructor's Mac.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, framing, annotations, motion,
teaching, verify, review read for this deck):
1. one focal object a slide: the terminal, the code or one diagram; the rest is a satellite
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide: the question orange, the model's answer teal, token counts blue, chances purple,
   errors red, settings (temperature, seed) magenta
5. a comparison changes one thing (the same question twice, temperature 0 and 1.2, Korean and English)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "LLM은 어떻게 답을 만드나요", subject="LLM API와 프롬프팅", n=1)
O = lambda k: read_out(HERE, k)  # noqa: E731
M = "qwen3:4b-instruct-2507-q4_K_M"
Q, A, TOK, CH, ERR, SET = OR, TEAL, BL, PUR, RED, MAG

# 138-18: the answer, then one row a token with its three candidates
T18 = O("138-18").split("\n")
STEPS = [(m[1], re.findall(r"('[^']*' \d+%)", m[2])) for m in (re.match(r"\s*\d+ ('[^']*')\s+후보: (.*)", l) for l in T18[1:])]
assert len(STEPS) == 28 and STEPS[8][1] == ["' 보' 54%", "' 일반' 30%", "' 대' 11%"], STEPS[8]

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for i, (t, x, y) in enumerate((("스", 1120, 160), ("프", 1248, 160), ("링", 1376, 160), ("노", 1504, 160), ("트", 1632, 160), (" 한", 1120, 246), (" 개", 1270, 246), ("는", 1420, 246))):
    art.append(p(f"position:absolute;left:{x}px;top:{y}px;padding:10px 18px;border-radius:12px;background:#252C3A;border:3px solid #7FA6F2;"
                 f"font-family:{MONO};font-size:34px;font-weight:700;color:#DCE6FF;white-space:pre", e(f"'{t}'"), rise(2) + DELAY(i * 70)))
art.append(arrow(1440, 350, 1440, 440, "#B8A6F2", 3, 5, 18))
for k, (t, pct, w) in enumerate((("' 보'", "54%", 410), ("' 일반'", "30%", 228), ("' 대'", "11%", 84))):
    y = 480 + k * 92
    art.append(p(f"position:absolute;left:1120px;top:{y}px;width:120px;font-family:{MONO};font-size:32px;font-weight:700;color:#DCE6FF;white-space:pre", e(t)))
    art.append(f'<div{WIPE(4)}{DELAY(k * 120)} style="position:absolute;left:1260px;top:{y + 6}px;width:{w}px;height:40px;border-radius:8px;background:{"#B8A6F2" if k == 0 else "#5A5F70"}"></div>')
    art.append(p(f"position:absolute;left:{1280 + w}px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:#BFC6D4", pct, fade(4)))
d.cover(["LLM은 어떻게", "답을 만드나요"], ["다음 토큰을 하나 고르고,", "붙이고, 다시 골라요"], art,
        "언어 모델이 답을 만드는 과정을 내 컴퓨터에서 직접 확인하는 시간이에요. 오른쪽 위에는 모델이 실제로 쓴 답의 앞부분인 '스프링노트 한 개는'을 토큰으로 나눠 놓았어요. 모델은 토큰을 하나 쓸 때마다 다음에 올 후보와 확률을 계산해요. 아래 막대가 그때 나온 확률이에요. ' 보'가 54퍼센트, ' 일반'이 30퍼센트, ' 대'가 11퍼센트였어요. 이 과정을 알고 나면 같은 질문에 답이 달라지는 이유와, 모르는 것도 아는 것처럼 답하는 이유를 설명할 수 있어요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
ASK = f'ollama run {M} "형광펜과 볼펜의 차이를 두 문장으로 알려 주세요."'
o = d.page("twice", "1. 들어가기", "같은 질문을 두 번 보냈더니 답이 달라요")
t1 = Term(96, 200, 1728, [("cmd", ASK)] + out_rows(O("138-02"), "ai"), fs=32, title="터미널 · 첫 번째", sid="twice")
t2 = Term(96, 200 + t1.h + 28, 1728, [("cmd", ASK)] + out_rows(O("138-03"), "ai"), fs=32, title="터미널 · 두 번째", sid="twice")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, None, "색이 매우 밝고", Q))
o.append(t2.mark(2, None, "색이 강렬하고", Q))
o.append(t1.mark(3, None, "펜촉에서 물을 뿜어내는 방식", ERR))
o.append(t2.mark(3, None, "페인트가 흐르는 방식", ERR))
o.append(caption(200 + t1.h + 28 + t2.h + 36, "명령은 글자 하나 바꾸지 않았어요. 빨간 부분은 실제 펜과 맞지 않는 설명이에요.", 4))
d.save("twice", o, "우리 문구 상담원 두 명이 답장 초안을 쓰려고 모델에 같은 질문을 보냈어요. 질문도 모델도 같은데 답이 달라요. 첫 번째 답은 형광펜의 색이 매우 밝다고 하고, 두 번째 답은 강렬하다고 해요. 표현만 다르면 괜찮은데 틀린 설명도 있어요. 볼펜은 물을 뿜어내지 않고, 형광펜에서 페인트가 흐르지도 않아요. 파이썬 함수는 같은 값을 넣으면 같은 결과가 나오는데 모델은 왜 다를까요? 4파트에서 이유를 확인하고, 같은 답이 나오게 하는 방법도 배워요. 오늘 나오는 출력은 모두 Ollama 0.40.25와 qwen3 4b 모델로 실제로 받은 결과예요. 모델과 버전이 같아도 답과 걸린 시간은 컴퓨터마다 달라요.", part=("p1", "들어가기"))

HRS = f'ollama run {M} "합정동 우리 문구 수령 창구 운영 시간이 몇 시부터 몇 시까지예요? 한 문장으로 답해 주세요."'
o = d.page("hours", "1. 들어가기", "알려 준 적 없는 운영 시간을 지어냈어요")
t = Term(96, 200, 1728, [("cmd", HRS)] + out_rows(O("138-08"), "ai"), fs=32, title="터미널", sid="hours")
o.append(t.html())
o.append(t.ring(1, None, "평일 9시부터 18시까지", ERR))
my = 200 + t.h + 70
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{my}px;width:820px;box-sizing:border-box;padding:28px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {GR}">'
         + p(f"font-size:24px;font-weight:700;color:{GR}", "우리 문구 매뉴얼 · hours.md")
         + p(f"margin-top:10px;font-size:36px;font-weight:700;color:{INK}", "평일 오전 8시 ~ 오후 9시") + '</div>')
o.append(tag(960, my + 72, "모델은 이 파일을 읽은 적이 없어요", GR, 2))
o.append(caption(my + 230, "이 답을 보내면 저녁 7시에 올 수 있는 고객에게 닫혔다고 안내하게 돼요.", 3))
d.save("hours", o, "이번에는 주문한 상품을 찾아가는 수령 창구의 운영 시간을 물었어요. 이 모델이 학습한 글에 우리 문구 매뉴얼은 없으니 답을 알 수 없는 질문이에요. 그런데도 평일 9시부터 18시까지라고 답했어요. 매뉴얼에는 오전 8시부터 오후 9시까지라고 적혀 있어요. 이 답을 그대로 보내면 저녁 7시에 올 수 있는 고객에게 창구가 닫혔다고 안내하게 돼요. 사실이 아닌 내용을 그럴듯하게 쓰는 것을 환각이라고 해요. 왜 모른다고 하지 않았는지는 5파트에서 확인해요. 아래 매뉴얼은 RAG 과목에서 계속 쓸 파일이에요.")

o = d.page("big", "1. 들어가기", "토큰을 하나 고르고, 붙이고, 다시 골라요")
NODES = [("질문", "스프링노트 한 개 얼마예요?", Q, 96), ("토큰", "글을 나눈 단위", TOK, 520), ("확률 계산", "다음 토큰의 후보", CH, 944), ("고르기", "temperature", SET, 1368)]
for k, (h, s, c, x) in enumerate(NODES):
    o.append(nbox(x, 300, 360, 170, h, c, s, order=1 + k, fs=34, mono=False))
    if k < 3:
        o.append(arrow(x + 368, 385, x + 416, 385, c, 1 + k + 1, 5, 16))
o.append(nbox(1368, 640, 360, 150, "' 보'", A, "고른 토큰을 답에 붙여요", order=5, fs=36))
o.append(arrow(1548, 478, 1548, 632, SET, 5, 5, 18))
o.append(svgpath("loop", "M1360,715 C900,715 700,715 700,480"))
o.append(f'<svg{WIPE(6)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{A}" stroke-width="5" stroke-linecap="round" stroke-dasharray="12 10"><path d="M1360,715 C900,715 700,715 700,486"/></g><g fill="none" stroke="{A}" stroke-width="5" stroke-linecap="round"><path d="M686,500 L700,480 L714,500"/></g></svg>')
o.append(label(960, 715, "끝 토큰을 고를 때까지 반복", A, 6, size=28, mono=False))
for k, (x, txt) in enumerate(((700, "3파트"), (1124, "4파트"), (1548, "4파트"))):
    o.append(p(f"position:absolute;left:{x - 60}px;top:250px;width:120px;text-align:center;font-size:22px;font-weight:700;color:{GRAY}", txt, fade(7)))
o.append(caption(860, "답을 한 번에 만들지 않고, 토큰 하나를 쓸 때마다 확률을 새로 계산해요.", 7))
d.save("big", o, "모델이 답을 만드는 순서예요. 질문이 들어오면 먼저 글을 토큰이라는 단위로 나눠요. 그 토큰들을 읽고 다음에 올 토큰의 후보와 확률을 계산한 다음, 하나를 골라요. 이때 확률이 낮은 후보도 고를지 정하는 설정이 temperature예요. 고른 토큰은 답의 끝에 붙이고, 길어진 글 전체로 다시 확률을 계산해요. 답이 끝났다는 토큰을 고르면 멈춰요. 위쪽의 회색 글씨는 그 단계를 몇 파트에서 해 보는지 적어 둔 거예요. 첫 장의 답이 달랐던 이유는 고르는 단계에 있고, 운영 시간을 지어낸 이유는 확률을 계산하는 단계에 있어요.")

# =====================================================================================================================
# part 2: 터미널에서 질문하기
# =====================================================================================================================
P2 = "2. 터미널에서 질문하기"
o = d.page("install", P2, "Ollama와 받아 둔 모델을 확인해요")
c = Code(96, 200, 820, "# 버전이 나오면 설치돼 있어요\nollama --version\n\n# 받은 파일을 확인해요\nollama pull " + M + "\n\n# 설치하지 않았다면\n# 로컬 LLM 시작하기 1강의\n# 실습 1번과 2번을 먼저 해요",
         title="확인할 명령", lang="sh", fs=22, sid="install")
o.append(c.html())
v = [("cmd", "ollama --version")] + out_rows(O("138-01").split("\n")[0]) + [("cmd", "ollama pull " + M)] + out_rows("\n".join(O("138-01").split("\n")[1:]), "out")
t = Term(956, 200, 868, v, fs=fit_fs(v, 868, 22), title="터미널 · Mac", sid="install")
o.append(t.html())
o.append(t.mark(1, 1, "0.40.25", TOK))
o.append(t.mark(2, t.find("success"), "success", GR))
o.append(caption(max(200 + c.h, 200 + t.h) + 50, "이미 받은 모델이면 파일만 확인하고 success로 끝나요.", 3))
o.append(why("내 컴퓨터에서 실행하면 API 키와 요금 없이 여러 번 물어볼 수 있어요", 4))
d.save("install", o, "Ollama와 모델은 로컬 LLM 시작하기 1강에서 설치하고 받았어요. ollama --version을 실행해서 버전이 나오면 준비가 된 거예요. 0.40.25보다 높아도 괜찮아요. 이미 받은 모델에 ollama pull을 다시 실행하면 파일이 바뀌지 않았는지만 확인하고 success로 끝나요. 오른쪽은 Mac에서 실행한 결과예요. 모델을 지웠다면 2.5GB를 다시 받느라 몇 분 걸려요. 회사에서는 클라우드 모델을 API로 쓰는 일이 많지만, 답을 만드는 원리는 같아요. 내 컴퓨터의 모델은 몇 번을 물어도 요금이 없으니 연습하기에 좋아요.")

o = d.page("first", P2, "ollama run 뒤에 모델 이름과 질문을 적어요")
t = Term(96, 200, 1728, [("cmd", ASK)], fs=30, title="터미널", sid="first")
ta = Term(96, 700, 1728, out_rows(O("138-02"), "ai"), fs=30, title="터미널 · 이어서 나온 답", sid="first")
o += [t.html(), ta.html()]
parts_ = [("qwen3", "모델 이름과 세대", BL), ("4b", "모델 안의 숫자가 40억 개", CH), ("instruct-2507", "질문에 답하도록 학습한 2025년 7월 버전", A), ("q4_K_M", "숫자를 4비트로 줄인 파일", SET)]
ly = 200 + t.h + 36
for k, (w, txt, col) in enumerate(reversed(parts_)):
    x, y, ww, h = t.word(0, w)
    o.append(underline(1 + k, x, x + ww, y + h - 3, col, 5))
    o.append(p(f"position:absolute;left:{x:.0f}px;top:{ly + k * 64}px;white-space:nowrap;font-size:28px;font-weight:700;line-height:1.45;color:{col}",
               f'<span style="font-family:{MONO}">{e(w)}</span>  {e(txt)}', fade(1 + k)))
    o.append(f'<svg{fade(1 + k)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M{x + 12:.0f},{y + h + 4:.0f} L{x + 12:.0f},{ly + k * 64 + 4}" stroke="{col}" stroke-width="3" fill="none"/></svg>')
d.save("first", o, "ollama run 뒤에 모델 이름을 적고, 질문을 큰따옴표로 묶어 적으면 답을 출력하고 끝나요. 질문을 빼면 대화 화면이 열리고 /bye로 나와요. 모델 이름에는 어떤 모델인지 적혀 있어요. qwen3는 Qwen의 3세대 모델이고, 4b는 모델 안에 숫자가 40억 개 있다는 뜻이에요. 이 숫자가 많으면 대체로 답이 좋아지지만 메모리를 많이 쓰고 느려져요. instruct-2507은 질문에 답하도록 학습한 2025년 7월 버전이에요. q4_K_M은 숫자 하나를 4비트 정도로 줄여 파일을 작게 만들었다는 표시예요. 줄일수록 가벼워지지만 답이 조금 나빠질 수 있어요.", part=("p2", "터미널에서 질문하기"))

o = d.page("list_ps", P2, "list는 받아 둔 모델, ps는 메모리에 올라온 모델이에요")
r1 = [("cmd", "ollama list")] + out_rows(O("138-13"))
r2 = [("cmd", "ollama ps")] + out_rows(O("138-14"))
fs = min(fit_fs(r1, 1728, 24), fit_fs(r2, 1728, 24))
t1 = Term(96, 200, 1728, r1, fs=fs, title="터미널 · Linux 서버", sid="list_ps")
t2 = Term(96, 200 + t1.h + 40, 1728, r2, fs=fs, title="터미널 · Mac에서 질문을 보낸 뒤", sid="list_ps")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, 2, "2.5 GB", TOK))
o.append(t2.mark(2, 2, "3.6 GB", TOK))
o.append(t2.mark(3, 2, "4 minutes from now", SET))
o.append(caption(200 + t1.h + 40 + t2.h + 50, "디스크에서 2.5GB인 모델이 메모리에서는 3.6GB를 써요. 5분 동안 쓰지 않으면 메모리에서 내려가요.", 4))
d.save("list_ps", o, "ollama list는 디스크에 받아 둔 모델을 보여 줘요. 파일 크기가 2.5GB예요. ollama ps는 지금 메모리에 올라온 모델을 보여 줘요. 질문을 보내면 모델이 메모리에 올라오는데, 대화를 계산할 공간까지 잡아서 3.6GB를 썼어요. PROCESSOR는 CPU와 그래픽 카드가 계산을 얼마씩 나눴는지 나타내요. UNTIL에 적힌 시간까지 쓰지 않으면 메모리에서 내려가고, 기본값은 5분이에요. 그래서 한참 만에 보내는 첫 질문은 모델을 다시 올리느라 느려요. CONTEXT 4096은 5파트에서 다시 나와요. 위는 Linux 서버, 아래는 Mac에서 받은 결과라서 ID가 서로 달라요.")

# =====================================================================================================================
# part 3: 토큰 세기
# =====================================================================================================================
P3 = "3. 토큰 세기"
VB = f'ollama run {M} --verbose "스프링노트 한 개 얼마예요? 한 문장으로 답해 주세요."'
o = d.page("verbose", P3, "--verbose로 읽은 토큰과 쓴 토큰을 확인해요")
rows = [("cmd", VB)] + [(("ai" if i == 0 else "dim"), l.strip() if i else l) for i, l in enumerate(O("138-04").split("\n"))]
t = Term(96, 200, 1728, rows, fs=30, title="터미널", sid="verbose")
o.append(t.html())
row = lambda s: [i for i, (_, x) in enumerate(t.rows) if x.startswith(s)][0]  # noqa: E731
i_in, i_out = row("prompt eval count"), row("eval count")
o.append(t.rows_band(1, i_in, i_in, TOK, 0.30))
o.append(t.tag(1, i_in, "질문에서 읽은 토큰", TOK))
o.append(t.rows_band(2, i_out, i_out, A, 0.30))
o.append(t.tag(2, i_out, "답으로 쓴 토큰", A))
o.append(t.mark(3, row("eval rate"), "17.54 tokens/s", SET))
o.append(why("토큰이 늘면 답이 늦어지고, 클라우드 모델에서는 요금도 늘어요", 4))
d.save("verbose", o, "질문을 보낼 때 --verbose를 붙이면 답 아래에 숫자가 더 나와요. prompt eval count는 모델이 읽은 토큰, eval count는 답으로 쓴 토큰이에요. 질문이 짧은데도 28개나 되는 것은 대화의 시작과 끝을 알리는 토큰까지 세기 때문이에요. eval rate는 1초에 쓴 토큰 수예요. 이 서버에서는 1초에 18개쯤 써서 29토큰짜리 답에 1.7초가 걸렸어요. 클라우드 모델은 읽은 토큰과 쓴 토큰 수에 따라 요금을 매기니, 나중에 비용을 계산할 때도 이 두 숫자를 써요.", part=("p3", "토큰 세기"))

o = d.page("ko_en", P3, "같은 뜻이어도 한국어 질문이 토큰을 더 써요")
ko, en = O("138-04").split("\n")[0], O("138-05").split("\n")[0]
NUM = lambda k: [int(re.search(rf"^{s}:\s+(\d+)", O(k), re.M)[1]) for s in ("prompt eval count", "eval count")]  # noqa: E731
assert NUM("138-04") == [28, 29] and NUM("138-05") == [20, 26]
o.append(p(f"position:absolute;left:96px;top:220px;width:1728px;font-size:30px;font-weight:700;color:{Q}", "스프링노트 한 개 얼마예요? 한 문장으로 답해 주세요."))
o.append(p(f"position:absolute;left:96px;top:520px;width:1728px;font-size:30px;font-weight:700;color:{Q}", "How much is one spiral notebook? Answer in one sentence."))
SC_ = 34
for k, (y, (n_in, n_out)) in enumerate(((290, NUM("138-04")), (590, NUM("138-05")))):
    o.append(bar(380, y, n_in * SC_, 46, TOK, 1 + k, label_="읽은 토큰", value=str(n_in)))
    o.append(bar(380, y + 70, n_out * SC_, 46, A, 1 + k, label_="쓴 토큰", value=str(n_out)))
o.append(p(f"position:absolute;left:96px;top:420px;width:1728px;font-size:24px;line-height:1.45;color:{SUB};white-space:nowrap", e("답: " + ko), fade(1)))
o.append(p(f"position:absolute;left:96px;top:720px;width:1728px;font-size:24px;line-height:1.45;color:{SUB};white-space:nowrap", e("답: " + en), fade(2)))
o.append(caption(820, "학습한 글에 영어가 많아서, 영어는 단어 하나가 토큰 하나일 때가 많아요.", 3))
d.save("ko_en", o, "뜻이 같은 질문을 한국어와 영어로 보내고 토큰 수를 막대로 비교했어요. 한국어 질문은 28개, 영어 질문은 20개를 읽었어요. 답은 한국어가 29개, 영어가 26개예요. 모델을 만들 때 자주 나오는 글자 묶음을 토큰 하나로 정해 두는데, 학습한 글에 영어가 많아서 영어는 단어 하나가 토큰 하나일 때가 많아요. 한국어는 보통 한두 글자씩 나뉘고, 한 글자가 둘로 나뉘기도 해요. 그래서 내용이 같아도 한국어로 물으면 시간과 요금이 조금 더 들 수 있어요. 얼마나 차이 나는지는 모델마다 달라요.")

ans18, pieces = T18[0], [t_ for t_, _ in STEPS]
o = d.page("pieces", P3, "답 한 문장을 토큰으로 나눈 모습")
o.append(p(f"position:absolute;left:96px;top:210px;width:1728px;font-size:40px;font-weight:700;color:{A}", e(ans18)))
xs, y0 = 96, 330
for k, tok in enumerate(pieces):
    w = tw(tok, 42) + 36
    if xs + w > 1824:
        xs, y0 = 96, y0 + 116
    o.append(p(f"position:absolute;left:{xs:.0f}px;top:{y0}px;padding:8px 14px;border-radius:10px;background:#FFFFFF;border:3px solid {TOK};"
               f"font-family:{MONO};font-size:42px;font-weight:700;color:{TOK};white-space:pre", e(tok), rise(1) + DELAY(k * 40)))
    xs += w + 14
o.append(p(f"position:absolute;left:96px;top:{y0 + 140}px;width:1728px;font-size:32px;line-height:1.5;color:{INK};word-break:keep-all",
           f"토큰 {len(pieces)}개예요. 띄어쓰기는 뒤 낱말에 붙고(<span style=\"font-family:{MONO}\">' 한'</span>), 숫자는 한 자리씩 나뉘어요.", rise(2)))
d.save("pieces", o, "앞에서 모델이 쓴 답을 토큰으로 나눠 놓았어요. 4파트에서 쓰는 logprobs로 받은 토큰이에요. 스프링노트는 한 글자씩 다섯 개로 나뉘었어요. 띄어쓰기는 뒤에 오는 낱말에 붙어서 ' 한', ' 개'처럼 빈칸으로 시작해요. 반대로 ' 정도'는 자주 쓰는 말이라 토큰 하나예요. 숫자를 보면 5,000이 5, 쉼표, 0, 0, 0으로 나뉘어 있어요. 모델은 금액도 한 자리씩 골라 쓰기 때문에, 긴 계산에서는 한 자리만 다르게 골라도 금액이 틀려요. 숫자 앞에 빈칸만 있는 토큰은 띄어쓰기예요. 나누는 방법은 모델마다 달라서, 모델을 바꾸면 같은 글도 토큰 수가 달라져요.")

# =====================================================================================================================
# part 4: 다음 토큰 고르기
# =====================================================================================================================
P4 = "4. 다음 토큰 고르기"
o = d.page("loop", P4, "토큰을 하나 쓸 때마다 후보와 확률이 달라져요")
ROWS = [("스프링노트 한 개는", 8), ("스프링노트 한 개는 보", 9), ("스프링노트 한 개는 보통 ", 11), ("…10,000원 정도", 25)]
assert [STEPS[i][0] for _, i in ROWS] == ["' 보'", "'통'", "'5'", "'에'"] and STEPS[25][1] == ["'에' 42%", "'입니다' 33%", "'예' 11%"]
for k, (sofar, i) in enumerate(ROWS):
    y = 210 + k * 170
    pick, cands = STEPS[i]
    cands = [c_ for c_ in cands if not c_.endswith(" 0%")]
    o.append(f'<div{rise(1 + k)}{DIM("steps")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:32px;padding:0 32px">'
             + p(f"width:520px;flex:none;font-size:32px;font-weight:700;color:{A};white-space:nowrap", e(sofar))
             + p(f"flex:1;font-family:{MONO};font-size:28px;color:{CH};white-space:pre", e("   ".join(cands)))
             + p(f"flex:none;padding:8px 18px;border-radius:12px;background:{SET};font-family:{MONO};font-size:30px;font-weight:700;color:#FFFFFF;white-space:pre", e("고른 토큰 " + pick)) + '</div>')
o.append(caption(900, "맞춤법에 맞는 '예'는 11%였어요. 확률이 높은 토큰이 항상 맞는 말은 아니에요.", 5))
d.save("loop", o, "모델이 앞 장의 답을 쓰면서 계산한 후보와 확률을 네 곳만 옮겼어요. 첫 줄에서는 ' 보'가 54퍼센트, ' 일반'이 30퍼센트였어요. 여기서 ' 일반'을 골랐다면 뒤의 문장도 달라졌을 거예요. 상담원 두 명의 답이 달랐던 것도 확률이 나뉜 자리에서 서로 다른 토큰을 골랐기 때문이에요. 둘째 줄의 '통'은 100퍼센트라서 몇 번을 물어도 같아요. 마지막 줄을 자세히 보세요. 맞춤법으로는 '정도예요'가 맞는데 '예'의 확률은 11퍼센트였고, 모델은 42퍼센트인 '에'를 골라 '정도에요'라고 썼어요. 확률은 이 글 뒤에 어떤 말이 이어질 만한지를 나타낸 값이에요. 맞는 말인지 확인한 값은 아니라서 1등을 골라도 틀릴 수 있어요. 0퍼센트로 반올림된 후보는 화면에서 뺐어요.", part=("p4", "다음 토큰 고르기"))

CURL1 = '''curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "문구 쇼핑몰에서 제일 많이 팔리는 상품 이름 하나만 답하세요."}],
  "stream": false,
  "logprobs": true,
  "top_logprobs": 5,
  "options": {"temperature": 0}
}' > answer.json'''
o = d.page("candidates", P4, "logprobs를 켜면 후보와 확률을 함께 받아요")
c = Code(96, 200, 1728, CURL1, title="요청", lang="sh", fs=22, sid="candidates")
o.append(c.html())
o.append(c.mark(1, c.find('"logprobs"'), '"logprobs": true', CH))
o.append(c.mark(1, c.find('"top_logprobs"'), '"top_logprobs": 5', CH))
ty = 200 + c.h + 30
t = Term(96, ty, 700, [("cmd", "uv run top_tokens.py")] + out_rows(O("138-11")), fs=24, title="터미널 · top_tokens.py는 README 실습 3번", sid="candidates")
o.append(t.html())
TOP5 = [(a_, float(b_)) for a_, b_ in re.findall(r"('[^']*')\s+([\d.]+)%", O("138-11"))]
assert len(TOP5) == 5 and round(sum(v_ for _, v_ in TOP5), 1) == 27.3
for k, (tk, pct) in enumerate(TOP5):
    y = ty + 20 + k * 62
    o.append(p(f"position:absolute;left:860px;top:{y}px;width:100px;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:pre", e(tk)))
    o.append(f'<div{WIPE(2)}{DELAY(k * 100)} style="position:absolute;left:970px;top:{y + 6}px;width:{pct * 80:.0f}px;height:38px;border-radius:8px;background:{CH if k == 0 else "#C9C2E8"}"></div>')
    o.append(p(f"position:absolute;left:{990 + pct * 80:.0f}px;top:{y}px;font-family:{MONO};font-size:28px;font-weight:700;color:{CH}", f"{pct}%", fade(2)))
o.append(p(f"position:absolute;left:860px;top:{ty + 20 + 5 * 62 + 10}px;width:964px;font-size:28px;font-weight:700;line-height:1.45;color:{CH};word-break:keep-all", "답이 될 상품이 많아서 다섯 후보를 더해도 27.3%예요", rise(3)))
d.save("candidates", o, "Ollama 서버에 curl로 직접 요청하면 더 많은 설정을 쓸 수 있어요. logprobs를 true로, top_logprobs를 5로 정하면 답의 토큰마다 확률이 높은 후보 다섯 개가 함께 와요. 받은 JSON을 answer.json에 저장하고, top_tokens.py로 첫 토큰의 후보만 출력했어요. logprob은 확률에 로그를 씌운 값이라 math.exp로 다시 확률로 바꿨어요. 제일 많이 팔리는 상품을 물었더니 1등인 '마'도 7.9퍼센트밖에 안 돼요. 답이 될 만한 상품이 많아서 확률이 여러 토큰으로 나뉜 거예요. temperature를 0으로 정했기 때문에 2등과 0.4퍼센트포인트 차이여도 '마'를 골랐어요.")

CURL2 = '''curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "우리 문구 쇼핑몰 새 상품 이름을 하나만 지어 주세요. 이름만 답하세요."}],
  "stream": false,
  "options": {"temperature": 0, "seed": 7}
}' | uv run python -m json.tool --no-ensure-ascii'''
o = d.page("temp_json", P4, "options에 temperature와 seed를 적어요")
c = Code(96, 200, 1728, CURL2, title="요청", lang="sh", fs=22, sid="temp_json")
o.append(c.html())
o.append(c.mark(1, c.find('"options"'), '"temperature": 0', SET))
o.append(c.mark(2, c.find('"options"'), '"seed": 7', SET))
js = O("138-06").split("\n")
keep_ = [l for l in js if not any(k in l for k in ("created_at", "duration", "cached"))]
ty = 200 + c.h + 30
t = Term(924, ty, 900, out_rows("\n".join(keep_), "json"), fs=18, title="응답 (시간을 적은 줄은 뺐어요)", sid="temp_json")
o.append(t.html())
o.append(t.mark(3, t.find('"content"'), '"스마일버킷"', A))
o.append(t.mark(4, t.find('"eval_count"'), '6', TOK))
o.append(note(96, ty + 10, 780, "<b style=\"color:#A23B72\">temperature 0</b><br>확률이 가장 높은 토큰만 골라요<br><br><b style=\"color:#A23B72\">seed</b><br>무작위로 고를 때의 시작 번호예요. 번호가 같으면 거의 같은 답이 나와요", INK, 30, rise(2)))
o.append(why("ollama run에는 temperature를 정하는 옵션이 없어서 서버에 직접 요청해요", 5))
d.save("temp_json", o, "ollama run에는 temperature를 정하는 옵션이 없어서 서버의 /api/chat 주소에 직접 요청해요. Docker와 데이터베이스 3강에서 쓴 curl로, 자바스크립트 7강에서 배운 JSON을 보내요. options의 temperature를 0으로 정하면 확률이 가장 높은 토큰만 골라요. seed는 무작위로 고를 때 쓰는 시작 번호예요. 번호가 같으면 temperature가 0이 아니어도 보통은 같은 답이 나와요. 항상 똑같다고 보장되지는 않아서, 3강에서는 같은 코드를 두 번 실행했을 때 합계가 달라진 결과를 볼 거예요. 응답의 content가 모델의 답이고, eval_count 6은 답에 토큰 여섯 개를 썼다는 뜻이에요. 뒤에 붙인 json.tool은 한 줄로 온 JSON을 여러 줄로 나눠 출력해요. 화면에서는 시간을 적은 줄 몇 개를 뺐어요.")

o = d.page("temp_runs", P4, "0으로는 이름이 모두 같고, 1.2로는 모두 달라요")
runs = O("138-07").split("\n")
rows_ = [[r.split(" · ")[0].replace("temperature ", ""), r.split(" · ")[1].split(":")[0], r.split(": ", 1)[1]] for r in runs]
assert len({r[2] for r in rows_[:3]}) == 1 and len({r[2] for r in rows_[3:]}) == 3
cols = {(i, 2): (A if i < 3 else SET) for i in range(6)}
o.append(table(96, 210, 1728, [("temperature", 400), ("보낸 순서", 400), ("모델이 지은 이름", 928)], rows_, fs=32, rowh=96, colors=cols, mono_cols=(0,), attrs=STAGGER(1, 80)))
o.append(caption(210 + table_h(rows_, 96) + 50, "여러 이름 가운데 고르고 싶으면 값을 올리고, 답이 하나여야 하면 0으로 정해요.", 2))
d.save("temp_runs", o, "앞 장의 요청에서 seed를 지우고 temperature만 바꿔 세 번씩 보냈어요. 0일 때는 확률이 가장 높은 토큰만 고르니 세 번 모두 스마일버킷이에요. 1.2로 올리자 시선을 사로잡는 그림자, 사랑의 풍선, 즐거운 토요일이 나왔어요. 확률이 낮은 토큰도 자주 고르게 돼서 이름이 매번 달라졌어요. 문구 이름으로 쓸 만한지는 사람이 읽고 판단해야 해요. seed를 7로 남겨 두면 1.2여도 보통은 세 번 모두 같은 이름이 나와요. 처음에 상담원 두 명의 답이 달랐던 것은 이 모델의 기본값이 0.7이기 때문이에요. ollama show로 확인하는 값이고 모델마다 달라요.")

o = d.page("sure", P4, "후보가 하나뿐이면 temperature를 올려도 답이 같아요")
rr = [("cmd", "# 스프링노트가 한 개에 4500원이에요. 3개면 얼마예요? 숫자만 답하세요.")] + out_rows(O("138-17"))
t = Term(96, 200, 1728, rr, fs=36, title="세 번씩 보낸 결과", sid="sure")
o.append(t.html())
o.append(t.rows_band(1, 1, 3, SET, 0.22))
o.append(t.tag(1, 2, "1.5로 올려도 그대로", SET))
o.append(t.rows_band(2, 4, 6, A, 0.22))
o.append(caption(200 + t.h + 50, "그래도 답이 정해진 일은 0으로 보내요. 확률이 어디에서 나뉠지 미리 알 수 없어요.", 3))
d.save("sure", o, "이번에는 4500원짜리 스프링노트 3개가 얼마인지 물었어요. temperature를 1.5까지 올려도 세 번 모두 13500이에요. 숫자마다 확률이 거의 한 토큰에 몰려 있으면, 값을 올려도 다른 토큰을 고를 일이 드물어요. 그래도 계산을 물을 때는 값을 올리지 않아요. 더 긴 계산에서는 어느 자리의 확률이 나뉠지 미리 알 수 없어요. 앞에서 본 것처럼 숫자를 한 자리씩 쓰기 때문에 한 자리만 달라져도 금액이 틀려요. 그래서 답이 정해진 일은 0으로 보내고, 금액은 코드로 계산해요. 화면의 결과는 다음 강의에서 배울 파이썬 코드로 보내서 받았어요.")

# =====================================================================================================================
# part 5: 컨텍스트 창과 지어낸 답
# =====================================================================================================================
P5 = "5. 컨텍스트 창과 지어낸 답"
o = d.page("context", P5, "모델이 한 번에 볼 수 있는 토큰 수에는 한도가 있어요")
sh_ = O("138-15").split("\n")
r1 = [("cmd", f"ollama show {M}")] + out_rows("\n".join(["  " + sh_[0]] + sh_[1:7]))
t1 = Term(96, 200, 840, r1, fs=27, title="터미널 · 앞부분만", sid="context")
r2 = [("cmd", "ollama ps")] + out_rows(O("138-14"))
ps_head, ps_row = r2[1][1], r2[2][1]
cut = ps_head.index("CONTEXT")
r2c = [("cmd", "ollama ps"), ("out", "NAME" + " " * 33 + ps_head[cut:cut + 11]), ("out", ps_row[:33] + "    " + ps_row[cut:cut + 11])]
t2 = Term(984, 200, 840, r2c, fs=27, title="터미널 · Mac, CONTEXT 열만", sid="context")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, t1.find("context length"), "262144", TOK))
o.append(t2.mark(2, 2, "4096", SET))
wy = 200 + max(t1.h, t2.h) + 60
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{wy}px;width:1728px;height:110px;box-sizing:border-box;border-radius:16px;border:4px solid {SET};display:flex;flex-direction:row;overflow:hidden">'
         + "".join(f'<div style="width:{w}px;flex:none;height:100%;background:{bg};display:flex;align-items:center;justify-content:center"><p style="font-size:26px;font-weight:700;color:#FFFFFF;white-space:nowrap">{e(s)}</p></div>'
                   for s, w, bg in (("규칙", 260, SLATE), ("앞 대화", 420, GRAY), ("보낸 자료", 480, TOK), ("질문", 200, Q), ("답", 360, A))) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{wy + 126}px;width:1728px;font-size:28px;font-weight:700;color:{SET}", "이 Mac에서는 모두 합쳐 4,096토큰까지예요. 넘친 글은 모델이 읽지 못해요.", rise(4)))
d.save("context", o, "모델이 한 번에 볼 수 있는 토큰 수를 컨텍스트 창이라고 해요. 왼쪽의 262144는 이 모델이 가장 많이 볼 수 있는 토큰 수예요. 그런데 오른쪽 ollama ps에는 4096이라고 나와요. 창을 크게 열수록 메모리를 많이 쓰기 때문에 Ollama가 컴퓨터에 맞춰 작게 열었어요. 그래픽 메모리가 24GB 이상이면 32768, 48GB 이상이면 262144로 열려요. 내 컴퓨터의 값은 ollama ps로 확인하세요. 아래 그림처럼 규칙, 앞 대화, 보낸 자료, 질문, 모델이 쓸 답이 모두 이 안에 들어가야 해요. 대화가 길거나 긴 문서를 보내면 넘친 부분은 모델이 읽지 못해요. 3강에서 대화를 이어 갈 때와 RAG 과목에서 자료를 보낼 때 이 한도를 다시 확인해요. 그림의 크기는 실제 비율이 아니에요.", part=("p5", "컨텍스트 창과 지어낸 답"))

DK = f'ollama run {M} "합정동 우리 문구 수령 창구 운영 시간이 몇 시부터 몇 시까지예요? 모르면 지어내지 말고 모른다고 답해 주세요."'
o = d.page("dontknow", P5, "지어내지는 않아도 맞는 시간은 여전히 몰라요")
t1 = Term(96, 200, 1728, [("cmd", HRS)] + out_rows(O("138-08"), "ai"), fs=24, title="터미널 · 처음 질문", sid="dontknow")
t2 = Term(96, 200 + t1.h + 30, 1728, [("cmd", DK)] + out_rows(O("138-12"), "ai"), fs=24, title="터미널 · 한 문장을 더한 질문", sid="dontknow")
o += [t1.html(), t2.html()]
o.append(t1.ring(1, None, "평일 9시부터 18시까지", ERR))
o.append(t2.mark(2, None, "모르면 지어내지 말고", Q))
o.append(t2.mark(3, t2.find("모릅니다"), "모릅니다.", A))
by = 200 + t1.h + 30 + t2.h + 50
o.append(nbox(96, by, 520, 130, "모델이 아는 것", GRAY, "학습한 글", order=4, fs=30, mono=False))
o.append(arrow(624, by + 65, 760, by + 65, TOK, 4))
o.append(nbox(768, by, 520, 130, "+ 우리 매뉴얼", GR, "질문과 함께 보내요", order=4, fs=30, mono=False))
o.append(tag(1320, by + 65, "RAG 과목에서 만들어요", GR, 4))
d.save("dontknow", o, "같은 질문 끝에 모르면 지어내지 말고 모른다고 답해 달라는 문장을 더했더니 모릅니다라고 답했어요. 처음 질문에서 모델은 운영 시간 안내에 자주 나오는 말을 골라 문장을 끝냈어요. 한 문장을 더하자 모른다는 답이 이어질 확률이 높아진 거예요. 이제 틀린 시간을 안내하지는 않지만, 고객이 알고 싶은 시간은 여전히 답하지 못해요. 맞게 답하려면 매뉴얼에서 운영 시간을 찾아 질문과 함께 보내야 해요. RAG 과목에서 만드는 기능이에요. 모른다고 답해도 된다고 적어도 환각이 모두 없어지지는 않으니 중요한 내용은 따로 확인해요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
P6 = "6. 비교와 오류"
o = d.page("compare", P6, "검색 엔진, 파이썬 함수와 비교하기")
rows_ = [["답이 나오는 곳", "웹에 있는 문서", "코드에 적은 계산", "학습한 글로 계산한 확률"],
         ["같은 것을 또 물으면", "거의 같아요", "항상 같아요", "temperature 0이면 거의 같아요"],
         ["모르는 것을 물으면", "결과가 없어요", "오류가 나요", "그럴듯하게 지어내요"],
         ["맡기기 좋은 일", "출처가 필요한 사실 찾기", "정확한 계산", "글 쓰기, 요약, 바꿔 쓰기"]]
o.append(table(96, 210, 1728, [("", 380), ("검색 엔진", 420), ("파이썬 함수", 360), ("언어 모델", 568)], rows_, fs=28, rowh=120,
               colors={(1, 3): A, (2, 3): ERR, (3, 3): A}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 120) + 40, "계산은 코드로 하고, 사실은 자료에서 찾고, 글쓰기는 모델에 맡겨요.", 2))
d.save("compare", o, "이미 써 본 두 가지와 언어 모델을 비교했어요. 검색 엔진은 웹에 있는 문서를 찾아 주니 어디에 적힌 내용인지 확인하기 좋아요. 파이썬 함수는 코드에 적은 대로 계산해서 같은 값을 넣으면 같은 결과가 나와요. 언어 모델은 학습한 글을 바탕으로 다음 토큰을 골라 글을 써요. temperature를 0으로 정하면 내 컴퓨터에서는 세 번 모두 같았지만, 클라우드 모델은 0이어도 답이 조금 달라질 수 있어요. 가장 조심할 차이는 셋째 줄이에요. 모르는 것을 물어도 결과가 없다거나 오류라고 알려 주지 않고 그럴듯하게 지어내요. 그래서 RAG 과목에서는 자료를 찾아 모델에 보내고, 도구 호출과 MCP 과목에서는 계산을 파이썬 함수에 맡겨요.", part=("p6", "비교와 오류"))

o = d.page("e_server", P6, "서버가 꺼져 있으면 could not connect가 나와요")
t = Term(96, 200, 1728, [("cmd", f'ollama run {M} "안녕"')] + out_rows(O("138-09")), fs=34, title="터미널", sid="e_server")
o.append(t.html())
o.append(t.box(1, 1, "could not connect to ollama server", ERR))
fx = Code(96, 200 + t.h + 50, 1728, "# macOS\nbrew services start ollama\n\n# Windows: 시작 메뉴에서 Ollama를 켜요\nollama list   # 목록이 나오면 서버가 켜진 거예요", title="서버 켜기", lang="sh", fs=34, sid="e_server")
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
d.save("e_server", o, "ollama 명령은 내 컴퓨터에서 실행 중인 Ollama 서버에 요청을 보내요. 서버가 꺼져 있으면 could not connect to ollama server라는 오류가 나요. 메시지에 나온 ollama serve를 실행하면 그 터미널을 계속 열어 둬야 해요. macOS에서는 brew services start ollama로 켜고, Windows에서는 시작 메뉴에서 Ollama를 켜면 터미널을 닫아도 서버가 계속 실행돼요. ollama list를 실행해서 모델 목록이 나오면 서버가 켜진 거예요. 화면의 오류는 서버를 끄는 대신 아무도 쓰지 않는 주소로 요청해서 받았어요.")

o = d.page("e_model", P6, "모델 이름이 틀리면 file does not exist가 나와요")
t = Term(96, 200, 1728, [("cmd", 'ollama run qwen9:4b "안녕"')] + out_rows(O("138-10")), fs=34, title="터미널 · Mac", sid="e_model")
o.append(t.html())
o.append(t.mark(1, 0, "qwen9", ERR))
o.append(t.box(2, 1, "file does not exist", ERR))
t2 = Term(96, 200 + t.h + 50, 1728, [("cmd", "ollama list")] + out_rows(O("138-13")), fs=32, title="터미널 · 받아 둔 이름 확인하기", sid="e_model")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, 2, M, A))
d.save("e_model", o, "받아 둔 모델이 아니면 Ollama는 그 이름의 모델을 내려받으려고 해요. 없는 이름이면 file does not exist라는 오류로 끝나요. manifest는 모델에 필요한 파일의 목록이에요. 모델 이름은 길어서 틀리기 쉬우니 ollama list에 나온 이름을 복사해서 쓰세요. ollama list에 그 이름이 없으면 ollama pull로 먼저 받아야 해요. 위의 오류는 Mac에서, 아래 목록은 Linux 서버에서 받은 결과예요.")

# =====================================================================================================================
# part 7: 업무에 적용하기
# =====================================================================================================================
P7 = "7. 업무에 적용하기"
o = d.page("x_copy", P7, "벚꽃 스프링노트 소개 글을 세 개 받아 골라요")
lines_ = O("138-16").split("\n")
items = [bubble_flow(l.split(": ", 1)[1], who=f"temperature 1 · {k + 1}번째", color=A, order=1 + k, fs=36) for k, l in enumerate(lines_)]
items.append(para("공책에서 향기가 난다는 표현이 있고, 크기와 가격은 없어요. 사람이 고쳐서 써요.", 4))
o.append(stack(96, 210, 1728, items, 28))
d.save("x_copy", o, "관리자에게 새로 나온 벚꽃 스프링노트의 소개 글이 필요해요. 여러 글 가운데 마음에 드는 것을 고르면 되는 일이라 temperature를 1로 정하고 세 번 받았어요. 세 글 모두 봄과 벚꽃을 말하지만 문장이 달라서 비교하며 고를 수 있어요. 그대로 쓰기는 어려워요. 첫 번째와 두 번째에는 공책인데 향기가 난다는 표현이 있고, 고객이 궁금해할 크기와 가격은 세 글에 모두 없어요. 우리가 알려 주지 않았으니 모델이 적을 수 없어요. 마음에 드는 글을 고른 다음 사람이 사실을 확인하고 고쳐서 올려요. 상품 정보를 함께 보내는 방법은 4강에서 배워요.", part=("p7", "업무에 적용하기"))

o = d.page("x_exact", P7, "주문 금액처럼 틀리면 안 되는 값은 코드로 계산해요")
lt_ = [("주문 금액, 재고 수", "파이썬 코드", GR), ("새 상품 이름, 소개 글", "temperature 1 안팎, 여러 개 받기", A), ("리뷰 분류처럼 답이 정해진 일", "temperature 0", SET), ("운영 시간 같은 우리 쇼핑몰의 사실", "자료를 찾아 함께 보내기", TOK)]
for k, (job, how, col) in enumerate(lt_):
    y = 220 + k * 150
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:760px;flex:none;font-size:36px;font-weight:700;color:{INK}", e(job))
             + p(f"flex:1;font-size:34px;font-weight:700;color:{col}", e("→ " + how)) + '</div>')
o.append(caption(860, "프롬프트, 모델 이름, 설정은 파일로 저장해야 답이 달라졌을 때 원인을 찾아요.", 2))
d.save("x_exact", o, "오늘 확인한 내용을 업무에 맞춰 정리했어요. 주문 금액이나 재고 수는 파이썬으로 계산해요. 모델이 13500을 여섯 번 모두 맞혔지만, 숫자를 한 자리씩 고르기 때문에 더 긴 계산도 맞힌다는 보장은 없어요. 상품 이름이나 소개 글은 temperature를 1 안팎으로 정하고 여러 개를 받아 사람이 골라요. 리뷰를 좋음과 나쁨으로 나누는 것처럼 정해진 답에서 고르는 일은 0으로 정해요. 운영 시간과 환불 규정은 자료를 찾아 질문과 함께 보내요. 회사에서는 질문과 모델 이름, 설정을 파일로 저장하고 Git에 커밋해요. 그래야 어느 날 답이 나빠졌을 때 무엇을 바꿨는지 찾을 수 있어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Error: could not connect to ollama server", "Ollama 서버가 꺼져 있어요", "macOS는 brew services start ollama, Windows는 시작 메뉴에서 Ollama 켜기"],
           ["Error: pull model manifest: file does not exist", "모델 이름이 틀렸거나 받지 않았어요", "ollama list로 이름을 확인하고 ollama pull로 받기"],
           ["답이 아주 느려요", "메모리가 모자라 모델을 다 못 올렸어요", "다른 프로그램을 닫거나 더 작은 모델 쓰기 (README 문제 해결)"],
           ["같은 질문에 답이 달라요", "temperature가 0보다 커요", "요청의 options에 temperature 0 적기, 필요하면 seed도 정하기"],
           ["없는 사실을 지어내요", "학습한 글에 없는 내용이에요", "모른다고 답해도 된다고 적고, 자료를 함께 보내기"]],
          "오늘 나온 오류와 증상을 모았어요. 위의 두 줄은 실제 오류 메시지라서 터미널에 나온 글과 비교하면 돼요. 아래 세 줄은 오류가 나지 않는 증상이에요. 답이 아주 느리면 ollama ps의 PROCESSOR를 확인하세요. CPU의 비율이 높을수록 느려요. 더 작은 qwen3:1.7b를 쓸 때는 --think=false를 붙여서, 답하기 전에 쓰는 추론 과정을 꺼요.")
d.recap([("모델을 받을 때", "ollama pull", "ollama pull qwen3:4b-instruct-2507-q4_K_M", TOK),
         ("질문을 하나 보낼 때", "ollama run", 'ollama run 모델 "질문"', A),
         ("토큰 수를 확인할 때", "--verbose", 'ollama run 모델 --verbose "질문"', TOK),
         ("후보와 확률을 볼 때", "logprobs", '"logprobs": true, "top_logprobs": 5', CH),
         ("답을 고정할 때", "temperature 0", '"options": {"temperature": 0, "seed": 7}', SET),
         ("창의 크기를 볼 때", "ollama ps", "ollama ps", GRAY)],
        "다음 강의에서는 오늘 curl로 보낸 요청을 파이썬 코드로 보내고, 답과 토큰 수를 꺼내요.",
        "오늘 쓴 명령을 언제 쓰는지 정리했어요. 모델은 ollama pull로 받고 ollama run으로 질문해요. 토큰 수가 궁금하면 --verbose를 붙이고, 다음 토큰의 후보가 궁금하면 요청에 logprobs를 넣어요. 같은 답을 받고 싶으면 temperature를 0으로 정하고, 필요하면 seed도 정해요. 컨텍스트 창의 크기는 ollama ps에 나와요. 다음 강의에서는 상품이 수십 개일 때 질문을 하나씩 입력하지 않도록 파이썬 코드에서 모델을 호출해요.")
d.cheatsheet("LLM이 답을 만드는 방법과 Ollama 명령",
             ("Ollama 명령", TOK, [("ollama pull 모델", "모델 파일 받기"), ("ollama run 모델 \"질문\"", "질문 하나 보내기"), ("--verbose", "읽은 토큰, 쓴 토큰, 속도 보기"),
                                  ("ollama list", "디스크에 받아 둔 모델 보기"), ("ollama ps", "메모리에 올라온 모델과 창 크기 보기"), ("ollama show 모델", "가장 큰 컨텍스트 창, 기본 설정 보기")]),
             ("용어", CH, [("토큰", "모델이 글을 읽고 쓰는 단위"), ("logprobs", "다음 토큰의 후보와 확률을 함께 받는 설정"), ("temperature", "0이면 1등만, 올리면 아래 순위도 골라요"),
                         ("seed", "무작위로 고를 때의 시작 번호"), ("컨텍스트 창", "한 번에 볼 수 있는 토큰 수"), ("환각", "사실이 아닌 내용을 그럴듯하게 쓰는 것")]),
             "왼쪽은 오늘 쓴 Ollama 명령이고 오른쪽은 새로 배운 용어예요. temperature와 seed는 다음 강의에서 파이썬 코드의 options에 그대로 적어요.", kw=(360, 330))

PARTS = [("Lightbulb", Q, "들어가기", "twice", "big"), ("Code", TOK, "터미널에서 질문하기", "install", "list_ps"), ("Search", TOK, "토큰 세기", "verbose", "pieces"),
         ("Activity", CH, "다음 토큰 고르기", "loop", "sure"), ("Book", SET, "컨텍스트 창과 지어낸 답", "context", "dontknow"), ("Warning", ERR, "비교와 오류", "compare", "e_model"),
         ("Star", A, "업무에 적용하기", "x_copy", "x_exact")]
WANT = ["cover", "toc", "twice", "hours", "big", "install", "first", "list_ps", "verbose", "ko_en", "pieces", "loop", "candidates", "temp_json", "temp_runs", "sure",
        "context", "dontknow", "compare", "e_server", "e_model", "x_copy", "x_exact", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 상담원 두 명이 받은 답과 지어낸 운영 시간을 보고, 모델이 답을 만드는 순서를 알아봐요. 2파트에서는 받아 둔 모델을 확인하고 터미널에서 질문해요. 3파트에서 토큰을 세고, 4파트에서 다음 토큰의 후보와 확률을 꺼낸 다음 temperature를 바꿔요. 5파트에서는 모델이 한 번에 볼 수 있는 양과 환각을, 6파트에서는 검색 엔진, 파이썬 함수와 다른 점과 자주 만나는 오류 두 가지를 봐요. 7파트에서는 일마다 어떤 방법을 쓸지 정해요.")
