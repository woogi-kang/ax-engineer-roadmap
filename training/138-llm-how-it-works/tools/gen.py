"""Generates every slide of "LLM은 어떻게 답을 만드나요" (LLM API와 프롬프팅 1강) and slides/deck.json.

Story: the same question asked twice gets two different answers, and the model tells us opening hours of a cafe it has
never heard of. Part 1 sets up the puzzle and the big picture (text, tokens, a table of next-token chances, a pick, append
and repeat). Part 2 installs Ollama and asks from the terminal. Part 3 counts tokens with --verbose and shows the real
pieces of one answer. Part 4 opens the candidates of one step (logprobs) and turns temperature. Part 5 is the context
window (ollama show and ollama ps) and the made-up hours. Part 6 compares with a search engine and a function, then the
two errors. Part 7 is two real jobs: three ad lines and a price that must be exact.

Every terminal line is real: tools/gen_responses.py (README answers, 138-01..12) and tools/gen_slides_extra.py
(138-13..18) ran Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M. 138-01 and 138-10 came from the instructor's Mac.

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
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "LLM은 어떻게 답을 만드나요", subject="LLM API와 프롬프팅", n=1)
O = lambda k: read_out(HERE, k)  # noqa: E731
M = "qwen3:4b-instruct-2507-q4_K_M"
Q, A, TOK, CH, ERR, SET = OR, TEAL, BL, PUR, RED, MAG
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 같은 모델이라도 컴퓨터에 따라 답 글자는 조금 달라요."

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
toks = [("라", 1120), ("떼", 1232), (" 한", 1344), (" 잔", 1476), ("은", 1608)]
for i, (t, x) in enumerate(toks):
    art.append(p(f"position:absolute;left:{x}px;top:250px;padding:10px 18px;border-radius:12px;background:#252C3A;border:3px solid #7FA6F2;"
                 f"font-family:{MONO};font-size:34px;font-weight:700;color:#DCE6FF;white-space:pre", e(f"'{t}'"), rise(2) + DELAY(i * 90)))
art.append(arrow(1440, 350, 1440, 440, "#B8A6F2", 3, 5, 18))
for k, (t, pct, w) in enumerate((("' 보'", "50%", 380), ("' 대'", "26%", 198), ("' '", "11%", 84))):
    y = 480 + k * 92
    art.append(p(f"position:absolute;left:1120px;top:{y}px;width:120px;font-family:{MONO};font-size:32px;font-weight:700;color:#DCE6FF;white-space:pre", e(t)))
    art.append(f'<div{WIPE(4)}{DELAY(k * 120)} style="position:absolute;left:1260px;top:{y + 6}px;width:{w}px;height:40px;border-radius:8px;background:{"#B8A6F2" if k == 0 else "#5A5F70"}"></div>')
    art.append(p(f"position:absolute;left:{1280 + w}px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:#BFC6D4", pct, fade(4)))
d.cover(["LLM은 어떻게", "답을 만드나요"], ["다음 토큰 하나를 고르고,", "붙이고, 다시 골라요"], art,
        "오늘은 대화형 AI가 답을 만드는 방법을 내 컴퓨터에서 직접 봐요. 오른쪽 위 조각들은 모델이 실제로 쓴 답 '라떼 한 잔은 보통…'의 앞부분이에요. 모델은 이렇게 조각 하나를 쓸 때마다 다음 조각의 후보와 확률표를 만들어요. 아래 막대가 그 실제 확률이에요. ' 보'가 50퍼센트, ' 대'가 26퍼센트였어요. 오늘 이 두 가지, 조각과 확률표만 알면 같은 질문에 답이 달라지는 까닭과 모르는 것도 그럴듯하게 답하는 까닭이 풀려요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
ASK = f'ollama run {M} "아메리카노와 라떼의 차이를 두 문장으로 알려 주세요."'
o = d.page("twice", "1. 들어가기", "같은 명령을 두 번 쳤는데 답이 달라요")
t1 = Term(96, 200, 1728, [("cmd", ASK)] + out_rows(O("138-02"), "ai"), fs=32, title="터미널 · 1번째", sid="twice")
t2 = Term(96, 200 + t1.h + 28, 1728, [("cmd", ASK)] + out_rows(O("138-03"), "ai"), fs=32, title="터미널 · 2번째", sid="twice")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, None, "강조한 단순한 블랙 커피로", Q))
o.append(t2.mark(2, None, "살린 단순한 커피 음료로", Q))
o.append(t1.mark(3, None, "부드러운 풍미를 제공하며", Q))
o.append(t2.mark(3, None, "부드러운 텍스처를", Q))
o.append(caption(200 + t1.h + 28 + t2.h + 36, "글자 하나 안 바꾼 명령인데 뜻은 같고 문장은 달라요. 왜 그런지가 오늘의 첫 질문이에요.", 4))
d.save("twice", o, "터미널에 같은 명령을 두 번 쳤어요. 질문도 모델도 같아요. 두 답 모두 아메리카노는 우유를 거의 넣지 않고 라떼는 우유를 넣는다는 같은 뜻인데, 칠한 부분처럼 낱말이 달라요. 계산기나 파이썬 함수는 같은 입력에 늘 같은 답을 주는데, 모델은 왜 다를까요. 오늘 4파트에서 그 까닭을 직접 보고, 같은 답이 나오게 하는 방법도 배워요. 2번째 답은 한 줄로 이어 나왔어요. 줄을 나눌지도 그때그때 달라요." + RUNN, part=("p1", "들어가기"))

HRS = f'ollama run {M} "합정동 우리 카페 영업시간이 몇 시부터 몇 시까지예요? 한 문장으로 답해 주세요."'
o = d.page("hours", "1. 들어가기", "처음 듣는 카페의 영업시간을 그럴듯하게 답해요")
t = Term(96, 200, 1728, [("cmd", HRS)] + out_rows(O("138-08"), "ai"), fs=32, title="터미널", sid="hours")
o.append(t.html())
o.append(t.ring(1, t.find("11:00"), "평일 11:00~21:00", ERR))
my = 200 + t.h + 70
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{my}px;width:820px;box-sizing:border-box;padding:28px 36px;border-radius:16px;background:#FFFFFF;border:3px solid {GR}">'
         + p(f"font-size:24px;font-weight:700;color:{GR}", "우리 카페 매뉴얼 · hours.md")
         + p(f"margin-top:10px;font-size:36px;font-weight:700;color:{INK}", "평일 오전 8시 ~ 오후 9시") + '</div>')
o.append(tag(960, my + 72, "모델은 이 파일을 본 적이 없어요", GR, 2))
o.append(caption(my + 230, "모르는 것을 물어도 \"모른다\"보다 있어 보이는 답이 먼저 나와요. 5파트에서 까닭을 봐요.", 3))
d.save("hours", o, "이번에는 우리 카페 영업시간을 물어봤어요. 모델은 합정동 우리 카페를 알 수가 없어요. 이 모델이 학습한 글에 우리 카페 매뉴얼은 없으니까요. 그런데도 평일 11시부터 21시까지라고 자신 있게 답해요. 진짜 매뉴얼에는 오전 8시부터 오후 9시까지라고 적혀 있어요. 이 매뉴얼은 2과목 RAG에서 계속 써요. 이렇게 사실이 아닌 것을 그럴듯하게 지어내는 것을 환각이라고 불러요. 왜 이런 일이 생기는지도 답을 만드는 방법을 알면 풀려요." + RUNN)

o = d.page("big", "1. 들어가기", "모델은 다음 토큰 하나를 고르고, 붙이고, 다시 골라요")
NODES = [("질문 글", "라떼 한 잔 얼마예요?", Q, 96), ("토큰", "글을 자른 조각", TOK, 520), ("확률표", "다음 조각 후보와 확률", CH, 944), ("고르기", "temperature", SET, 1368)]
for k, (h, s, c, x) in enumerate(NODES):
    o.append(nbox(x, 300, 360, 170, h, c, s, order=1 + k, fs=34, mono=False))
    if k < 3:
        o.append(arrow(x + 368, 385, x + 416, 385, c, 1 + k + 1, 5, 16))
o.append(nbox(1368, 640, 360, 150, "' 보'", A, "고른 조각을 답에 붙여요", order=5, fs=36))
o.append(arrow(1548, 478, 1548, 632, SET, 5, 5, 18))
o.append(svgpath("loop", "M1360,715 C900,715 700,715 700,480"))
o.append(f'<svg{WIPE(6)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{A}" stroke-width="5" stroke-linecap="round" stroke-dasharray="12 10"><path d="M1360,715 C900,715 700,715 700,486"/></g><g fill="none" stroke="{A}" stroke-width="5" stroke-linecap="round"><path d="M686,500 L700,480 L714,500"/></g></svg>')
o.append(label(960, 715, "끝 토큰이 나올 때까지 반복", A, 6, size=28, mono=False))
for k, (x, txt) in enumerate(((700, "3파트"), (1124, "4파트"), (1548, "4파트"))):
    o.append(p(f"position:absolute;left:{x - 60}px;top:250px;width:120px;text-align:center;font-size:22px;font-weight:700;color:{GRAY}", txt, fade(7)))
o.append(caption(860, "답 전체를 한 번에 만들지 않아요. 같은 일을 조각 수만큼 되풀이해요.", 7))
d.save("big", o, "오늘의 큰 그림이에요. 질문 글이 들어오면 모델은 먼저 글을 토큰이라는 조각으로 잘라요. 그 조각들을 보고 다음에 올 조각의 후보와 확률표를 만들어요. 그중 하나를 골라요. 얼마나 모험해서 고를지를 정하는 값이 temperature예요. 고른 조각을 답 끝에 붙이고, 붙인 글 전체로 다시 확률표를 만들어요. 끝을 뜻하는 토큰이 나올 때까지 이걸 되풀이해요. 위의 회색 글씨는 각 칸을 오늘 몇 파트에서 직접 보는지예요. 고르기에서 매번 같은 걸 고르지 않으니 첫 장처럼 답이 달라지고, 확률표는 사실이 아니라 그럴듯함을 따르니 둘째 장처럼 지어내요.")

# =====================================================================================================================
# part 2: 내 컴퓨터에서 묻기
# =====================================================================================================================
o = d.page("install", "2. 내 컴퓨터에서 묻기", "Ollama를 설치하고 모델 파일을 받아요")
c = Code(96, 200, 820, "# macOS\nbrew install ollama\nbrew services start ollama\n\n# Windows (PowerShell)\nwinget install --id Ollama.Ollama -e\n\n# 둘 다\nollama --version\nollama pull " + M,
         title="설치", lang="sh", fs=22, sid="install")
o.append(c.html())
v = [("cmd", "ollama --version")] + out_rows(O("138-01").split("\n")[0]) + [("cmd", "ollama pull " + M)] + out_rows("\n".join(O("138-01").split("\n")[1:]), "out")
t = Term(956, 200, 868, v, fs=fit_fs(v, 868, 22), title="터미널 · Mac", sid="install")
o.append(t.html())
o.append(t.mark(1, 1, "0.40.25", TOK))
o.append(t.mark(2, t.find("success"), "success", GR))
o.append(caption(max(200 + c.h, 200 + t.h) + 50, "모델 파일은 약 2.5GB예요. 한 번 받아 두면 인터넷 없이도 물어볼 수 있어요.", 3))
o.append(why("내 컴퓨터에서 돌리면 API 키도 사용료도 없이 몇 번이든 실험해요", 4))
d.save("install", o, "macOS는 Homebrew로 설치하고 brew services start로 Ollama 서버를 켜 둬요. Windows는 PowerShell에서 winget으로 설치하면 시작 메뉴에서 켜져요. ollama --version으로 0.40.25가 나오면 설치된 거예요. 그다음 ollama pull로 이 과목에서 쓸 모델을 받아요. 처음에는 2.5GB를 받느라 몇 분 걸리고, 이미 받았으면 오른쪽처럼 확인만 하고 success로 끝나요. 이 화면은 이미 받아 둔 Mac에서 다시 친 결과예요. 이 모델은 메모리 8GB 노트북에서도 돌아가는 작은 모델이에요. 회사에서는 클라우드 모델을 키로 부르는 일이 많은데, 원리는 같아서 이 과목은 내 컴퓨터에서 배워요." + RUNN)

o = d.page("first", "2. 내 컴퓨터에서 묻기", "ollama run 뒤에 모델 이름과 질문을 적어요")
t = Term(96, 200, 1728, [("cmd", ASK)], fs=30, title="터미널", sid="first")
ta = Term(96, 700, 1728, out_rows(O("138-02"), "ai"), fs=30, title="터미널 · 이어서 나온 답", sid="first")
o += [t.html(), ta.html()]
parts_ = [("qwen3", "모델 가족 (Qwen 3세대)", BL), ("4b", "숫자 40억 개짜리 크기", CH), ("instruct-2507", "대화에 맞게 다듬은 판, 2025년 7월", A), ("q4_K_M", "숫자를 4비트로 줄인 파일", SET)]
ly = 200 + t.h + 36
for k, (w, txt, col) in enumerate(reversed(parts_)):
    x, y, ww, h = t.word(0, w)
    o.append(underline(1 + k, x, x + ww, y + h - 3, col, 5))
    o.append(p(f"position:absolute;left:{x:.0f}px;top:{ly + k * 64}px;white-space:nowrap;font-size:28px;font-weight:700;line-height:1.45;color:{col}",
               f'<span style="font-family:{MONO}">{e(w)}</span>  {e(txt)}', fade(1 + k)))
    o.append(f'<svg{fade(1 + k)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M{x + 12:.0f},{y + h + 4:.0f} L{x + 12:.0f},{ly + k * 64 + 4}" stroke="{col}" stroke-width="3" fill="none"/></svg>')
d.save("first", o, "ollama run 뒤에 모델 이름, 그 뒤에 큰따옴표로 질문을 적으면 답을 찍고 끝나요. 질문을 빼고 ollama run 모델 이름만 치면 대화 창이 열리고, /bye로 나와요. 모델 이름은 조각마다 뜻이 있어요. qwen3는 Qwen이라는 모델 가족의 3세대, 4b는 모델 안의 숫자가 40억 개라는 뜻이에요. 숫자가 많을수록 똑똑하지만 무겁고 느려요. instruct-2507은 질문에 답하도록 다듬은 판이고 2025년 7월에 나왔어요. q4_K_M은 숫자 하나를 4비트로 줄여서 파일을 작게 만든 방식이에요. 줄일수록 가볍고 조금 덜 정확해요." + RUNN, part=("p2", "내 컴퓨터에서 묻기"))

o = d.page("list_ps", "2. 내 컴퓨터에서 묻기", "list는 받아 둔 모델, ps는 지금 메모리에 올라온 모델이에요")
r1 = [("cmd", "ollama list")] + out_rows(O("138-13"))
r2 = [("cmd", "ollama ps")] + out_rows(O("138-14"))
fs = min(fit_fs(r1, 1728, 24), fit_fs(r2, 1728, 24))
t1 = Term(96, 200, 1728, r1, fs=fs, title="터미널", sid="list_ps")
t2 = Term(96, 200 + t1.h + 40, 1728, r2, fs=fs, title="터미널 · 한 번 물어본 뒤", sid="list_ps")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, 2, "2.5 GB", TOK))
o.append(t2.mark(2, 2, "3.6 GB", TOK))
o.append(t2.mark(3, 2, "4 minutes from now", SET))
o.append(caption(200 + t1.h + 40 + t2.h + 50, "디스크의 2.5GB 파일이 메모리에서는 3.6GB가 돼요. 몇 분 동안 안 쓰면 메모리에서 내려가요.", 4))
d.save("list_ps", o, "ollama list는 디스크에 받아 둔 모델 목록이에요. 파일 크기가 2.5GB예요. ollama ps는 지금 메모리에 올라와 있는 모델이에요. 질문을 하면 모델을 메모리에 올리는데, 계산할 자리까지 잡아서 3.6GB가 됐어요. PROCESSOR 칸은 계산을 CPU와 그래픽 카드에 얼마씩 나눴는지예요. UNTIL은 이 시간까지 다시 안 쓰면 메모리에서 내린다는 뜻이에요. 그래서 처음 묻는 질문은 올리는 시간 때문에 느리고, 바로 다음 질문은 빨라요. CONTEXT 4096은 5파트에서 다시 봐요. 강사 컴퓨터에 받아 둔 다른 모델 줄은 빼고 보여 줬어요." + RUNN)

# =====================================================================================================================
# part 3: 토큰
# =====================================================================================================================
VB = f'ollama run {M} --verbose "라떼 한 잔 얼마예요? 한 문장으로 답해 주세요."'
o = d.page("verbose", "3. 토큰", "--verbose를 붙이면 읽은 토큰과 쓴 토큰 수가 나와요")
rows = [("cmd", VB)] + [(("ai" if i == 0 else "dim"), l.strip() if i else l) for i, l in enumerate(O("138-04").split("\n"))]
t = Term(96, 200, 1728, rows, fs=30, title="터미널", sid="verbose")
o.append(t.html())
i_in, i_out = t.find("prompt eval count"), t.find("eval count:", 0) if False else [i for i, (_, s) in enumerate(t.rows) if s.startswith("eval count")][0]
o.append(t.rows_band(1, i_in, i_in, TOK, 0.30))
o.append(t.tag(1, i_in, "질문을 읽은 토큰 수", TOK))
o.append(t.rows_band(2, i_out, i_out, A, 0.30))
o.append(t.tag(2, i_out, "답을 쓴 토큰 수", A))
o.append(t.mark(3, [i for i, (_, s) in enumerate(t.rows) if s.startswith("eval rate")][0], "10.43 tokens/s", SET))
o.append(why("토큰 수가 곧 걸리는 시간이고, 클라우드 모델에서는 곧 요금이에요", 4))
d.save("verbose", o, "--verbose를 붙이면 답 아래에 숫자 몇 줄이 더 나와요. prompt eval count는 모델이 읽은 토큰 수, eval count는 답으로 쓴 토큰 수예요. 짧은 질문인데 26토큰이에요. 우리가 친 글 앞뒤에 대화라는 표시가 붙어서 그래요. eval rate는 1초에 쓴 토큰 수예요. 이 컴퓨터에서는 1초에 10토큰쯤 써서, 26토큰 답에 2.5초 걸렸어요. 토큰 수가 늘면 그만큼 느려지고, 6과목에서 볼 클라우드 모델은 토큰 수로 요금을 매겨요. 그래서 토큰을 세는 습관이 필요해요. 줄 맞춤이 들쭉날쭉한 것은 Ollama가 찍은 그대로예요." + RUNN, part=("p3", "토큰"))

o = d.page("ko_en", "3. 토큰", "같은 뜻이면 한국어 질문이 영어보다 토큰이 조금 더 많아요")
ko, en = O("138-04").split("\n")[0], O("138-05").split("\n")[0]
o.append(p(f"position:absolute;left:96px;top:220px;width:1728px;font-size:30px;font-weight:700;color:{Q}", "라떼 한 잔 얼마예요? 한 문장으로 답해 주세요."))
o.append(p(f"position:absolute;left:96px;top:520px;width:1728px;font-size:30px;font-weight:700;color:{Q}", "How much is a cup of latte? Answer in one sentence."))
SC_ = 34
for k, (y, n_in, n_out) in enumerate(((290, 26, 26), (590, 22, 22))):
    o.append(bar(380, y, n_in * SC_, 46, TOK, 1 + k, label_="읽은 토큰", value=str(n_in)))
    o.append(bar(380, y + 70, n_out * SC_, 46, A, 1 + k, label_="쓴 토큰", value=str(n_out)))
o.append(p(f"position:absolute;left:96px;top:420px;width:1728px;font-size:24px;line-height:1.45;color:{SUB};white-space:nowrap", e("답: " + ko), fade(1)))
o.append(p(f"position:absolute;left:96px;top:720px;width:1728px;font-size:24px;line-height:1.45;color:{SUB};white-space:nowrap", e("답: " + en), fade(2)))
o.append(caption(820, "모델은 영어 글을 더 많이 보고 배워서, 영어는 한 조각에 더 많은 글자를 담아요.", 3))
d.save("ko_en", o, "같은 뜻의 질문을 한국어와 영어로 보내고 --verbose의 숫자를 막대로 옮겼어요. 한국어 질문은 26토큰, 영어 질문은 22토큰이에요. 답도 한국어가 26토큰, 영어가 22토큰이에요. 모델을 만들 때 자주 보는 글자 묶음을 한 조각으로 정해 두는데, 학습한 글에 영어가 훨씬 많아서 영어 낱말은 통째로 한 조각인 경우가 많아요. 한국어는 한 글자, 때로는 한 글자의 반쪽이 한 조각이에요. 질문이 짧아서 차이가 작은데, 긴 글일수록 벌어져요. 같은 일도 한국어가 조금 더 느리고 비쌀 수 있다는 정도로 기억해 두면 돼요." + RUNN)

T18 = O("138-18").split("\n")
ans18, pieces = T18[0], [l.split("후보:")[0].strip() for l in T18[1:]]
o = d.page("pieces", "3. 토큰", "모델이 쓴 답을 조각으로 나눠 보면 이렇게 생겼어요")
o.append(p(f"position:absolute;left:96px;top:210px;width:1728px;font-size:40px;font-weight:700;color:{A}", e(ans18)))
xs, y0 = 96, 330
row_w = 0
for k, pc in enumerate(pieces):
    tok = pc.split(" ", 1)[1].strip()
    w = tw(tok, 42) + 36
    if xs + w > 1824:
        xs, y0 = 96, y0 + 116
    o.append(p(f"position:absolute;left:{xs:.0f}px;top:{y0}px;padding:8px 14px;border-radius:10px;background:#FFFFFF;border:3px solid {TOK};"
               f"font-family:{MONO};font-size:42px;font-weight:700;color:{TOK};white-space:pre", e(tok), (STAGGER(1, 40) if False else rise(1)) + DELAY(k * 40)))
    xs += w + 14
o.append(p(f"position:absolute;left:96px;top:{y0 + 140}px;width:1728px;font-size:32px;line-height:1.5;color:{INK};word-break:keep-all",
           f"{len(pieces)}조각이에요. 띄어쓰기는 뒤 낱말에 붙고(<span style=\"font-family:{MONO}\">' 한'</span>), 숫자는 한 자리씩, \"정도\"는 한 조각이에요.", rise(2)))
d.save("pieces", o, "모델이 답을 쓸 때 고른 조각을 그대로 늘어놓았어요. 4파트에서 쓰는 logprobs 옵션으로 받은 실제 조각이에요. 라떼는 '라'와 '떼' 두 조각이고, 띄어쓰기는 다음 낱말 앞에 붙어서 ' 한', ' 잔'처럼 돼요. 3,000은 3, 쉼표, 0, 0, 0 다섯 조각이에요. 그래서 모델은 숫자 계산이 서툴러요. 자리 하나씩 따로 쓰니까요. 반대로 ' 정도'는 자주 나오는 말이라 한 조각이에요. 조각을 나누는 방법은 모델마다 달라서, 다른 모델에서는 같은 글도 토큰 수가 달라요. 처음 숫자 앞에 빈칸처럼 보이는 조각은 띄어쓰기 한 칸이에요." + RUNN)

# =====================================================================================================================
# part 4: 다음 토큰 고르기
# =====================================================================================================================
o = d.page("loop", "4. 다음 토큰 고르기", "조각 하나를 고를 때마다 후보표가 새로 생겨요")
steps = [("라떼 한 잔은", "' 보' 50%   ' 대' 26%   ' ' 11%", "' 보'"), ("라떼 한 잔은 보", "'통' 100%", "'통'"),
         ("라떼 한 잔은 보통 ", "'3' 86%   '4' 13%   '5' 1%", "'3'"), ("…3,000~5,000원", "' 정도' 81%   ' 사이' 18%", "' 정도'")]
for k, (sofar, cands, pick) in enumerate(steps):
    y = 210 + k * 170
    o.append(f'<div{rise(1 + k)}{DIM("steps")} style="position:absolute;left:96px;top:{y}px;width:1728px;height:150px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};display:flex;flex-direction:row;align-items:center;gap:32px;padding:0 32px">'
             + p(f"width:520px;flex:none;font-size:32px;font-weight:700;color:{A};white-space:nowrap", e(sofar))
             + p(f"flex:1;font-family:{MONO};font-size:28px;color:{CH};white-space:pre", e(cands))
             + p(f"flex:none;padding:8px 18px;border-radius:12px;background:{SET};font-family:{MONO};font-size:30px;font-weight:700;color:#FFFFFF;white-space:pre", e("고름 " + pick)) + '</div>')
o.append(caption(900, "후보가 하나로 몰린 자리도, 여러 개로 갈린 자리도 있어요. 갈린 자리에서 답이 달라져요.", 5))
d.save("loop", o, "앞 장의 답을 쓸 때 몇 자리에서 후보표를 열어 봤어요. 라떼 한 잔은 다음에는 ' 보'가 50퍼센트, ' 대'가 26퍼센트였어요. 여기서 ' 대'를 골랐다면 '대체로'로 이어졌을 거예요. 첫 장의 두 답이 달랐던 게 이런 자리 때문이에요. 반대로 '보' 다음의 '통'은 100퍼센트라 누가 골라도 같아요. 숫자 자리도 3이 86퍼센트, 4가 13퍼센트로 갈려요. 그래서 같은 질문에 3,000원이 나오기도 4,000원이 나오기도 해요. 모델 안에서는 이 표를 매 조각마다 새로 만들어요. 숫자는 모두 앞 장과 같은 실행의 logprobs 값이에요." + RUNN, part=("p4", "다음 토큰 고르기"))

CURL1 = '''curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "카페에서 제일 많이 팔리는 음료 이름 하나만 답하세요."}],
  "stream": false,
  "logprobs": true,
  "top_logprobs": 5,
  "options": {"temperature": 0}
}' > answer.json'''
o = d.page("candidates", "4. 다음 토큰 고르기", "logprobs를 켜면 후보 다섯 개와 확률이 같이 와요")
c = Code(96, 200, 1728, CURL1, title="요청", lang="sh", fs=22, sid="candidates")
o.append(c.html())
o.append(c.mark(1, c.find('"logprobs"'), '"logprobs": true', CH))
o.append(c.mark(1, c.find('"top_logprobs"'), '"top_logprobs": 5', CH))
ty = 200 + c.h + 30
t = Term(96, ty, 700, [("cmd", "uv run top_tokens.py")] + out_rows(O("138-11")), fs=24, title="터미널 · top_tokens.py 코드는 README 실습 3", sid="candidates")
o.append(t.html())
for k, (tk, pct) in enumerate((("'아'", 28.8), ("'라'", 28.7), ("'카'", 21.5), ("''", 8.2), ("'코'", 4.6))):
    y = ty + 20 + k * 62
    o.append(p(f"position:absolute;left:860px;top:{y}px;width:100px;font-family:{MONO};font-size:28px;font-weight:700;color:{INK};white-space:pre", e(tk)))
    o.append(f'<div{WIPE(2)}{DELAY(k * 100)} style="position:absolute;left:970px;top:{y + 6}px;width:{pct * 24:.0f}px;height:38px;border-radius:8px;background:{CH if k < 3 else "#C9C2E8"}"></div>')
    o.append(p(f"position:absolute;left:{990 + pct * 24:.0f}px;top:{y}px;font-family:{MONO};font-size:28px;font-weight:700;color:{CH}", f"{pct}%", fade(2)))
o.append(p(f"position:absolute;left:860px;top:{ty + 20 + 5 * 62 + 10}px;width:964px;font-size:28px;font-weight:700;line-height:1.45;color:{CH};word-break:keep-all", "아메리카노, 라떼, 카페라떼의 첫 조각이 모두 20%대예요", rise(3)))
d.save("candidates", o, "Ollama 서버에 curl로 직접 요청을 보내면 옵션을 더 줄 수 있어요. logprobs를 true로, top_logprobs를 5로 주면 답의 조각마다 후보 다섯 개와 그 확률을 같이 돌려줘요. 받은 JSON은 answer.json에 저장하고, top_tokens.py가 첫 조각의 후보만 뽑아 찍어요. logprob은 확률에 로그를 씌운 값이라 math.exp로 되돌려 퍼센트로 바꿨어요. 제일 많이 팔리는 음료를 물었더니 '아'와 '라'가 28.8퍼센트와 28.7퍼센트로 거의 같아요. '카'도 21.5퍼센트예요. 이번에는 temperature를 0으로 줘서 제일 높은 '아'를 골라 아메리카노가 됐어요. 빈 따옴표 후보는 한글 한 글자의 앞 반쪽이라 혼자서는 글자로 안 보여요." + RUNN)

CURL2 = '''curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "우리 카페 새 메뉴 이름을 하나만 지어 주세요. 이름만 답하세요."}],
  "stream": false,
  "options": {"temperature": 0, "seed": 7}
}' | uv run python -m json.tool --no-ensure-ascii'''
o = d.page("temp_json", "4. 다음 토큰 고르기", "options에 temperature를 적어 고르는 방법을 정해요")
c = Code(96, 200, 1728, CURL2, title="요청", lang="sh", fs=22, sid="temp_json")
o.append(c.html())
o.append(c.mark(1, c.find('"options"'), '"temperature": 0', SET))
o.append(c.mark(2, c.find('"options"'), '"seed": 7', SET))
js = O("138-06").split("\n")
keep_ = [l for l in js if not any(k in l for k in ("created_at", "duration", "cached"))]
ty = 200 + c.h + 30
t = Term(924, ty, 900, out_rows("\n".join(keep_), "json"), fs=18, title="응답 (시간 줄은 뺐어요)", sid="temp_json")
o.append(t.html())
o.append(t.mark(3, t.find('"content"'), '"바닐리아"', A))
o.append(t.mark(4, t.find('"eval_count"'), '5', TOK))
o.append(note(96, ty + 10, 780, "<b style=\"color:#A23B72\">temperature 0</b><br>제일 높은 후보만 골라요<br><br><b style=\"color:#A23B72\">seed</b><br>무작위로 고를 때의 출발 번호예요. 같은 seed면 같은 순서로 골라요", INK, 30, rise(2)))
o.append(why("ollama run에는 temperature를 바꾸는 옵션이 없어서 서버에 직접 보내요", 5))
d.save("temp_json", o, "ollama run 명령에는 temperature를 바꾸는 옵션이 없어요. 그래서 Ollama 서버의 /api/chat 주소에 직접 보내요. Docker와 데이터베이스 3강에서 쓴 curl이고, 본문은 자바스크립트 7강에서 본 JSON이에요. options 안에 temperature를 0으로 주면 늘 제일 높은 후보를 골라요. seed는 무작위로 고를 때 쓰는 출발 번호예요. 같은 seed면 같은 순서로 골라서 temperature가 0이 아니어도 답이 같아져요. 응답의 content가 모델의 답 바닐리아, eval_count 5는 답이 5토큰이라는 뜻이에요. uv run python -m json.tool은 한 줄로 온 JSON을 줄을 나눠 보여 줘요. 오른쪽은 시간 줄 몇 개를 줄였어요." + RUNN)

o = d.page("temp_runs", "4. 다음 토큰 고르기", "temperature 0은 세 번 다 같고, 1.2는 세 번 다 달라요")
runs = O("138-07").split("\n")
rows_ = [[r.split(" · ")[0].replace("temperature ", ""), r.split(" · ")[1].split(":")[0], r.split(": ", 1)[1]] for r in runs]
cols = {(i, 2): (A if i < 3 else SET) for i in range(6)}
o.append(table(96, 210, 1728, [("temperature", 400), ("몇 번째", 400), ("모델이 지은 이름", 928)], rows_, fs=32, rowh=96, colors=cols, mono_cols=(0,), attrs=STAGGER(1, 80)))
o.append(caption(210 + table_h(rows_, 96) + 50, "새 메뉴 이름처럼 여러 답이 다 괜찮은 일에는 높게, 정답이 하나인 일에는 0으로 둬요.", 2))
d.save("temp_runs", o, "앞 장의 요청에서 seed를 지우고, temperature만 바꿔 세 번씩 보냈어요. 0으로 보내면 세 번 다 바닐리아예요. 매번 제일 높은 후보만 고르니까요. 1.2로 올리면 자몽시원, 바나나 브라운지, 라벤더 민트로 매번 달라요. 확률이 낮은 후보도 자주 고르게 되거든요. seed 7을 남겨 두면 1.2여도 고르는 순서가 같아서 같은 이름이 나와요. 첫 장에서 같은 명령의 답이 달랐던 것도 ollama run이 temperature를 0보다 큰 기본값으로 쓰기 때문이에요. 새 메뉴 이름이나 광고 문구처럼 여러 답 중에 고르고 싶은 일은 높게, 가격 계산처럼 답이 하나인 일은 0으로 둬요. 1.2보다 더 올리면 말이 안 되는 글이 나오기 시작해요." + RUNN)

o = d.page("sure", "4. 다음 토큰 고르기", "후보가 하나로 몰린 질문은 흔들어도 답이 같아요")
rr = [("cmd", "# 라떼가 한 잔에 4500원이에요. 3잔이면 얼마예요? 숫자만 답하세요.")] + out_rows(O("138-17"))
t = Term(96, 200, 1728, rr, fs=36, title="세 번씩 보낸 결과", sid="sure")
o.append(t.html())
o.append(t.rows_band(1, 1, 3, SET, 0.22))
o.append(t.tag(1, 2, "1.5로 크게 흔들어도", SET))
o.append(t.rows_band(2, 4, 6, A, 0.22))
o.append(caption(200 + t.h + 50, "그래도 정답이 있는 일은 temperature 0으로 둬요. 몰려 있지 않은 자리가 어디인지 미리 알 수 없으니까요.", 3))
d.save("sure", o, "이번에는 정답이 하나인 계산을 물었어요. 4500원짜리 라떼 3잔이에요. temperature를 1.5로 크게 올려도 세 번 다 13500이에요. 이 질문은 조각마다 후보가 거의 100퍼센트로 몰려 있어서, 흔들어도 고를 게 하나뿐이에요. 그렇다고 높게 둬도 되는 건 아니에요. 더 긴 계산이나 복잡한 질문에서는 어느 자리에서 후보가 갈릴지 미리 알 수 없어요. 3파트에서 본 것처럼 숫자를 한 자리씩 쓰니까, 한 자리만 다르게 골라도 틀린 값이 돼요. 정답이 있는 일은 0으로 두는 게 안전해요." + RUNN.replace("받은 결과예요.", "ollama 파이썬 패키지로 보낸 결과예요."))

# =====================================================================================================================
# part 5: 컨텍스트 창과 환각
# =====================================================================================================================
o = d.page("context", "5. 컨텍스트 창과 환각", "모델이 한 번에 볼 수 있는 토큰 수에는 끝이 있어요")
sh_ = O("138-15").split("\n")
r1 = [("cmd", f"ollama show {M}")] + out_rows("\n".join(["  " + sh_[0]] + sh_[1:7]))
t1 = Term(96, 200, 840, r1, fs=27, title="터미널", sid="context")
r2 = [("cmd", "ollama ps")] + out_rows(O("138-14"))
ps_head, ps_row = r2[1][1], r2[2][1]
cut = ps_head.index("CONTEXT")
r2c = [("cmd", "ollama ps"), ("out", "NAME" + " " * 33 + ps_head[cut:cut + 11]), ("out", ps_row[:33] + "    " + ps_row[cut:cut + 11])]
t2 = Term(984, 200, 840, r2c, fs=27, title="터미널 · CONTEXT 칸만", sid="context")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, t1.find("context length"), "262144", TOK))
o.append(t2.mark(2, 2, "4096", SET))
wy = 200 + max(t1.h, t2.h) + 60
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{wy}px;width:1728px;height:110px;box-sizing:border-box;border-radius:16px;border:4px solid {SET};display:flex;flex-direction:row;overflow:hidden">'
         + "".join(f'<div style="width:{w}px;flex:none;height:100%;background:{bg};display:flex;align-items:center;justify-content:center"><p style="font-size:26px;font-weight:700;color:#FFFFFF;white-space:nowrap">{e(s)}</p></div>'
                   for s, w, bg in (("규칙", 260, SLATE), ("앞 대화", 420, GRAY), ("붙인 자료", 480, TOK), ("질문", 200, Q), ("답", 360, A))) + '</div>')
o.append(p(f"position:absolute;left:96px;top:{wy + 126}px;width:1728px;font-size:28px;font-weight:700;color:{SET}", "이 컴퓨터에서는 모두 합쳐 4096토큰까지예요. 넘치는 만큼은 모델이 보지 못해요.", rise(4)))
d.save("context", o, "모델이 한 번에 볼 수 있는 토큰 수를 컨텍스트 창이라고 해요. ollama show의 context length 262144는 이 모델이 최대로 볼 수 있는 양이에요. 그런데 ollama ps의 CONTEXT 칸은 4096이에요. Ollama가 이 컴퓨터의 그래픽 메모리에 맞춰 4096토큰만 열어 둔 거예요. 그래픽 메모리가 24GB 이상이면 32768, 48GB 이상이면 262144로 더 크게 열려요. 내 값은 ollama ps로 봐요. 아래 띠처럼 규칙, 앞 대화, 붙인 자료, 질문, 그리고 모델이 쓸 답까지 모두 이 창 안에 들어가야 해요. 대화가 길어지거나 긴 문서를 붙이면 넘치는 만큼은 모델이 못 봐요. 3강에서 대화를 이어 갈 때, 2과목에서 자료를 붙일 때 이 한계를 다시 만나요. 아래 띠의 칸 크기는 비율을 보여 주려고 그린 그림이에요." + RUNN, part=("p5", "컨텍스트 창과 환각"))

DK = f'ollama run {M} "합정동 우리 카페 영업시간이 몇 시부터 몇 시까지예요? 모르면 지어내지 말고 모른다고 답해 주세요."'
o = d.page("dontknow", "5. 컨텍스트 창과 환각", "한 줄 덧붙이면 모른다고 답해요. 그래도 답을 알게 되지는 않아요")
t1 = Term(96, 200, 1728, [("cmd", HRS)] + out_rows(O("138-08"), "ai"), fs=24, title="터미널 · 그대로", sid="dontknow")
t2 = Term(96, 200 + t1.h + 30, 1728, [("cmd", DK)] + out_rows(O("138-12"), "ai"), fs=24, title="터미널 · 한 줄 덧붙임", sid="dontknow")
o += [t1.html(), t2.html()]
o.append(t1.ring(1, t1.find("11:00"), "평일 11:00~21:00", ERR))
o.append(t2.mark(2, None, "모르면 지어내지 말고", Q))
o.append(t2.mark(3, t2.find("모릅니다"), "모릅니다.", A))
by = 200 + t1.h + 30 + t2.h + 50
o.append(nbox(96, by, 520, 130, "모델이 아는 것", GRAY, "학습한 글", order=4, fs=30, mono=False))
o.append(arrow(624, by + 65, 760, by + 65, TOK, 4))
o.append(nbox(768, by, 520, 130, "+ 우리 매뉴얼", GR, "질문과 같이 넣어 줘요", order=4, fs=30, mono=False))
o.append(tag(1320, by + 65, "2과목 RAG가 이 일을 해요", GR, 4))
d.save("dontknow", o, "같은 질문 끝에 모르면 지어내지 말고 모른다고 답해 주세요를 붙였더니 모릅니다라고 답해요. 모델은 확률표에서 그럴듯한 다음 조각을 고를 뿐이라서, 우리 카페 영업시간처럼 학습한 글에 없는 사실도 영업시간 문장의 모양대로 이어 써요. 그게 환각이에요. 규칙 한 줄이 그 모양을 모른다는 쪽으로 바꿨어요. 하지만 그렇다고 맞는 답을 알게 되지는 않아요. 맞게 답하게 하려면 아래처럼 우리 매뉴얼을 찾아서 질문과 같이 넣어 줘야 해요. 2과목 RAG가 바로 그 방법이에요. 이런 규칙 줄은 4강에서 프롬프트의 한 칸으로 다시 배워요." + RUNN)

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "검색 엔진, 파이썬 함수와 무엇이 다른가요")
rows_ = [["답은 어디서 와요?", "있는 웹 문서를 찾아 보여 줘요", "코드에 적은 계산", "학습한 글에서 배운 다음 조각 확률"],
         ["같은 입력에 같은 답?", "거의 같아요", "늘 같아요", "0이면 거의 같아요"],
         ["모르는 것을 물으면?", "결과 없음", "오류", "그럴듯하게 지어내요"],
         ["잘하는 일", "출처가 있는 사실 찾기", "정확한 계산", "글 쓰기, 바꿔 말하기, 요약"]]
o.append(table(96, 210, 1728, [("", 380), ("검색 엔진", 420), ("파이썬 함수", 360), ("LLM", 568)], rows_, fs=28, rowh=120,
               colors={(1, 3): A, (2, 3): ERR, (3, 3): A}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 120) + 40, "정확해야 하는 계산과 사실 확인은 코드와 검색에, 글은 모델에 맡겨요. 이 과목은 셋을 같이 써요.", 2))
d.save("compare", o, "오늘 본 것을 이미 아는 두 가지와 비교해요. 검색 엔진은 있는 문서를 찾아서 보여 줘요. 그래서 출처가 있어요. 파이썬 함수는 코드에 적은 대로 계산해서 같은 입력에 늘 같은 답을 줘요. 모델은 학습한 글에서 배운 다음 조각의 확률로 글을 써요. temperature를 0으로 두면 거의 같은 답이 나와요. 내 컴퓨터에서는 세 번 다 같았는데, 클라우드 모델은 0이어도 조금 달라질 수 있어요. 그리고 모르는 것을 물으면 검색처럼 결과 없음이나 함수처럼 오류를 내지 않고 그럴듯하게 지어내요. 대신 글을 쓰고, 바꿔 말하고, 요약하는 일은 셋 중에 모델만 잘해요. 그래서 2과목에서는 검색으로 찾은 자료를 모델에 넣고, 3과목에서는 계산을 파이썬 함수에 맡기는 방법을 배워요.", part=("p6", "비교와 오류"))

o = d.page("e_server", "6. 비교와 오류", "서버가 꺼져 있으면 could not connect가 나와요")
t = Term(96, 200, 1728, [("cmd", f'ollama run {M} "안녕"')] + out_rows(O("138-09")), fs=34, title="터미널", sid="e_server")
o.append(t.html())
o.append(t.box(1, 1, "could not connect to ollama server", ERR))
fx = Code(96, 200 + t.h + 50, 1728, "# macOS\nbrew services start ollama\n\n# Windows: 시작 메뉴에서 Ollama를 켜요\nollama list   # 목록이 나오면 서버가 켜진 거예요", title="고치기", lang="sh", fs=34, sid="e_server")
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
d.save("e_server", o, "ollama 명령은 뒤에서 도는 Ollama 서버에 부탁을 보내는 프로그램이에요. 서버가 꺼져 있으면 could not connect to ollama server가 나와요. 메시지가 run ollama serve를 권하는데, 그러면 그 터미널을 계속 켜 둬야 해요. macOS는 brew services start ollama로 뒤에서 켜 두고, Windows는 시작 메뉴에서 Ollama를 켜요. ollama list가 목록을 찍으면 서버가 켜진 거예요. 이 화면은 서버가 없는 주소로 보내서 받은 실제 메시지예요. Docker와 데이터베이스 3강에서 컨테이너가 꺼져 있을 때 curl이 연결하지 못한 것과 같은 상황이에요." + RUNN)

o = d.page("e_model", "6. 비교와 오류", "이름이 틀리면 file does not exist가 나와요")
t = Term(96, 200, 1728, [("cmd", 'ollama run qwen9:4b "안녕"')] + out_rows(O("138-10")), fs=34, title="터미널 · Mac", sid="e_model")
o.append(t.html())
o.append(t.mark(1, 0, "qwen9", ERR))
o.append(t.box(2, 1, "file does not exist", ERR))
t2 = Term(96, 200 + t.h + 50, 1728, [("cmd", "ollama list")] + out_rows(O("138-13")), fs=32, title="터미널 · 받아 둔 이름 확인", sid="e_model")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, 2, M, A))
d.save("e_model", o, "모델 이름에 오타가 있으면 Ollama는 그 이름의 모델을 받으려고 하다가 file does not exist를 내요. 받을 파일 목록인 manifest가 없다는 뜻이에요. 이름은 길어서 틀리기 쉬우니 ollama list로 받아 둔 이름을 보고 그대로 복사해 써요. 이름을 맞게 적었는데 같은 메시지가 나오면 아직 받지 않은 모델이니 ollama pull로 받아요. 위 화면은 Mac에서, 아래 화면은 수업 준비 컴퓨터에서 실제로 받은 결과예요." + RUNN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("x_copy", "7. 실제 상황", "딸기라떼 소개 문구 세 벌을 받아 사람이 골라요")
lines_ = O("138-16").split("\n")
items = [bubble_flow(l.split(": ", 1)[1], who=f"temperature 1 · {k + 1}번째", color=A, order=1 + k, fs=36) for k, l in enumerate(lines_)]
items.append(para("세 번째의 이모지처럼 가게 말투에 안 맞는 것은 사람이 골라 내요.", 4))
o.append(stack(96, 210, 1728, items, 28))
d.save("x_copy", o, "카페 사장님이 딸기라떼 소개 문구가 필요하다고 해요. 정답이 없는 일이라 temperature를 1로 두고 세 번 받았어요. 세 문구 모두 딸기의 향과 라떼의 조화를 말하지만 문장이 달라요. 이렇게 여러 벌을 받아 사람이 고르는 게 모델을 쓰는 흔한 방법이에요. 세 번째 문구에는 이모지가 붙었고, 머리에 페인팅처럼 떨어진다는 어색한 표현도 있어요. 작은 모델은 이런 실수를 자주 해요. 그대로 내보내지 말고 꼭 사람이 읽고 골라요. 이 세 문구는 ollama 파이썬 패키지로 temperature 1을 주고 실제로 받은 결과예요." + RUNN, part=("p7", "실제 상황"))

o = d.page("x_exact", "7. 실제 상황", "주문 금액처럼 틀리면 안 되는 값은 모델에게 맡기지 않아요")
lt_ = [("가격 계산, 재고 수", "파이썬 코드", GR), ("새 메뉴 이름, 소개 문구", "temperature 1 안팎, 여러 벌", A), ("메뉴 분류, 정해진 답 고르기", "temperature 0", SET), ("우리 가게의 사실 (영업시간 등)", "자료를 찾아 같이 넣기", TOK)]
for k, (job, how, col) in enumerate(lt_):
    y = 220 + k * 150
    o.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:130px;display:flex;flex-direction:row;align-items:center;border-top:2px solid {LINE}">'
             + p(f"width:760px;flex:none;font-size:36px;font-weight:700;color:{INK}", e(job))
             + p(f"flex:1;font-size:34px;font-weight:700;color:{col}", e("→ " + how)) + '</div>')
o.append(caption(860, "13500을 세 번 다 맞혔어도, 계산은 2줄짜리 파이썬이 늘 맞아요.", 2))
d.save("x_exact", o, "오늘 본 것을 일에 맞춰 정리해요. 주문 금액이나 재고 수처럼 틀리면 안 되는 값은 모델에게 묻지 않고 파이썬으로 계산해요. 앞에서 13500을 세 번 다 맞혔지만, 숫자를 한 자리씩 고르는 모델은 긴 계산에서 언제든 한 자리를 틀릴 수 있어요. 새 메뉴 이름이나 소개 문구처럼 여러 답이 괜찮은 일은 temperature를 1 안팎으로 두고 여러 벌 받아요. 리뷰를 좋음과 나쁨으로 나누는 것처럼 정해진 답 중에 고르는 일은 0으로 둬요. 영업시간처럼 우리 가게의 사실은 모델이 모르니 자료를 찾아 같이 넣어요. 3과목에서는 모델이 계산을 파이썬 함수에 맡기게 하는 방법도 배워요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Error: could not connect to ollama server", "Ollama 서버가 꺼져 있어요", "macOS brew services start ollama, Windows 시작 메뉴에서 Ollama"],
           ["Error: pull model manifest: file does not exist", "모델 이름이 틀렸거나 받지 않았어요", "ollama list로 이름 확인, ollama pull로 받기"],
           ["답이 아주 느려요", "메모리가 모자라 디스크를 같이 써요", "다른 프로그램 닫기, 더 작은 모델 받기 (README 문제 해결 표)"],
           ["같은 질문에 답이 매번 달라요", "temperature가 0보다 커요", "curl의 options에 temperature 0, 필요하면 seed"],
           ["없는 사실을 자신 있게 답해요", "학습한 글에 없는 내용이에요", "\"모르면 모른다고\" 한 줄, 맞는 답은 자료를 같이 넣기 (RAG)"]],
          "오늘 만난 오류와 이상한 답을 한 표에 모았어요. 위 두 줄은 실제 오류 메시지라 그대로 찾으면 돼요. 아래 세 줄은 오류는 아니지만 처음 쓰면 자주 묻는 증상이에요. 답이 아주 느리면 ollama ps의 PROCESSOR 칸을 보세요. CPU 비율이 높을수록 느려요. 더 작은 qwen3:1.7b는 답하기 전에 생각 글을 쓰는 판이라 --think=false를 붙여 꺼요.")
d.recap([("모델을 받아요", "ollama pull", "ollama pull qwen3:4b-instruct-2507-q4_K_M", TOK),
         ("한 번 물어봐요", "ollama run", 'ollama run 모델 "질문"', A),
         ("토큰 수를 봐요", "--verbose", 'ollama run 모델 --verbose "질문"', TOK),
         ("후보를 봐요", "logprobs", '"logprobs": true, "top_logprobs": 5', CH),
         ("답을 고정해요", "temperature 0", '"options": {"temperature": 0, "seed": 7}', SET),
         ("메모리에 뭐가 있나", "ollama ps", "ollama ps", GRAY)],
        "다음 강의에서는 터미널 대신 파이썬 코드에서 모델을 불러요. 오늘 curl로 보낸 요청을 ollama 패키지로 보내요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 모델은 ollama pull로 받고 ollama run으로 물어봐요. 토큰 수가 궁금하면 --verbose, 후보와 확률이 궁금하면 서버에 logprobs를 켜서 보내요. 같은 답이 필요하면 temperature를 0으로, 필요하면 seed도 줘요. ollama ps로 지금 메모리에 올라온 모델과 컨텍스트 창 크기를 봐요. 다음 강의에서는 파이썬에서 모델을 불러서, 오늘 터미널로 한 일을 코드로 해요.")
d.cheatsheet("LLM이 답을 만드는 방법과 Ollama 명령",
             ("Ollama 명령", TOK, [("ollama pull 모델", "모델 파일 받기"), ("ollama run 모델 \"질문\"", "한 번 묻기 (빼면 대화 창, /bye)"), ("--verbose", "읽은 토큰, 쓴 토큰, 속도"),
                                  ("ollama list", "받아 둔 모델"), ("ollama ps", "메모리에 올라온 모델, CONTEXT"), ("ollama show 모델", "모델 크기, 최대 컨텍스트")]),
             ("낱말", CH, [("토큰", "모델이 글을 자르는 조각"), ("다음 토큰 확률표", "다음 조각 후보와 확률"), ("temperature", "0이면 늘 1등, 높을수록 모험"),
                         ("seed", "같은 seed면 같은 순서로 골라요"), ("컨텍스트 창", "한 번에 보는 토큰 수 (ollama ps로 봐요)"), ("환각", "모르는 사실을 그럴듯하게 지어냄")]),
             "왼쪽은 오늘 쓴 Ollama 명령, 오른쪽은 오늘 배운 낱말이에요. 다음 강의부터는 이 낱말들을 파이썬 코드의 옵션 이름으로 다시 만나요.", kw=(360, 330))

PARTS = [("Lightbulb", Q, "들어가기", "twice", "big"), ("Code", TOK, "내 컴퓨터에서 묻기", "install", "list_ps"), ("Search", TOK, "토큰", "verbose", "pieces"),
         ("Activity", CH, "다음 토큰 고르기", "loop", "sure"), ("Book", SET, "컨텍스트 창과 환각", "context", "dontknow"), ("Warning", ERR, "비교와 오류", "compare", "e_model"),
         ("Star", A, "실제 상황", "x_copy", "x_exact")]
WANT = ["cover", "toc", "twice", "hours", "big", "install", "first", "list_ps", "verbose", "ko_en", "pieces", "loop", "candidates", "temp_json", "temp_runs", "sure",
        "context", "dontknow", "compare", "e_server", "e_model", "x_copy", "x_exact", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 같은 질문에 다른 답, 모르는 카페의 영업시간에서 시작해 큰 그림을 봐요. 2파트는 Ollama를 설치하고 터미널에서 물어봐요. 3파트는 토큰을 세고 실제 조각을 봐요. 4파트는 다음 조각의 후보표를 열고 temperature를 바꿔 봐요. 5파트는 컨텍스트 창과 환각, 6파트는 검색 엔진과 함수와의 비교, 자주 나는 오류예요. 7파트는 실제 일에 맞춰 어떻게 쓸지예요.")
